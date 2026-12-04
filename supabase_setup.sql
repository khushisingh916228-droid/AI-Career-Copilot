-- AI Career Copilot: database setup for Supabase.
-- Run this whole file once in the Supabase SQL Editor.

-- 1) Saved results (one row per result a user chose to save)
create table if not exists public.saved_results (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid()
    references auth.users(id) on delete cascade,
  kind text not null check (kind in ('resume', 'skillgap', 'interview')),
  title text,
  data jsonb not null,
  created_at timestamptz not null default now()
);

alter table public.saved_results enable row level security;

drop policy if exists "users read own results" on public.saved_results;
create policy "users read own results"
  on public.saved_results for select to authenticated
  using (user_id = (select auth.uid()));

drop policy if exists "users insert own results" on public.saved_results;
create policy "users insert own results"
  on public.saved_results for insert to authenticated
  with check (user_id = (select auth.uid()));

drop policy if exists "users update own results" on public.saved_results;
create policy "users update own results"
  on public.saved_results for update to authenticated
  using (user_id = (select auth.uid()))
  with check (user_id = (select auth.uid()));

drop policy if exists "users delete own results" on public.saved_results;
create policy "users delete own results"
  on public.saved_results for delete to authenticated
  using (user_id = (select auth.uid()));

grant select, insert, update, delete on public.saved_results to authenticated;

-- 2) Let a logged-in user delete their own account (saved results go with it)
create or replace function public.delete_my_account()
returns void
language plpgsql
security definer
set search_path = ''
as $$
begin
  if auth.uid() is null then
    raise exception 'Not logged in';
  end if;
  delete from auth.users where id = auth.uid();
end;
$$;

revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;

-- 3) Admin: private list of admin emails (no policies on purpose, so the API cannot read it)
create table if not exists public.app_admins (
  email text primary key
);
alter table public.app_admins enable row level security;

create or replace function public.is_admin()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (
    select 1 from public.app_admins a
    where lower(a.email) = lower(coalesce((select auth.jwt() ->> 'email'), ''))
  );
$$;

drop function if exists public.admin_user_stats();

create function public.admin_user_stats()
 returns table(id uuid, email text, created_at timestamptz, last_sign_in_at timestamptz)
 language plpgsql
 security definer
 set search_path to ''
as $function$
begin
  if not public.is_admin() then
    raise exception 'Not allowed';
  end if;
  return query
    select u.id, u.email::text, u.created_at, u.last_sign_in_at
    from auth.users u
    order by u.created_at desc;
end;
$function$;

revoke all on function public.admin_user_stats() from public, anon;
grant execute on function public.is_admin() to authenticated;
grant execute on function public.admin_user_stats() to authenticated;

-- 4) Make yourself the admin (use your own login email):
-- insert into public.app_admins (email) values ('your-email@example.com');

-- 5) Daily AI limit per user (Mock Interview AI calls).
-- The limit lives inside these two functions (daily_limit). Change it here if you want another number.
create table if not exists public.ai_usage (
  user_id uuid not null references auth.users(id) on delete cascade,
  day date not null,
  calls integer not null default 0,
  primary key (user_id, day)
);
alter table public.ai_usage enable row level security;
-- no policies on purpose: only the functions below can read or write this table

create or replace function public.use_ai_call()
returns boolean
language plpgsql
security definer
set search_path = ''
as $$
declare
  daily_limit constant integer := 40;
  today date := (now() at time zone 'utc')::date;
  new_count integer;
begin
  if auth.uid() is null then
    return false;
  end if;

  insert into public.ai_usage (user_id, day, calls)
  values (auth.uid(), today, 0)
  on conflict (user_id, day) do nothing;

  update public.ai_usage
     set calls = calls + 1
   where user_id = auth.uid() and day = today and calls < daily_limit
  returning calls into new_count;

  return new_count is not null;
end;
$$;

create or replace function public.ai_calls_left()
returns integer
language plpgsql
stable
security definer
set search_path = ''
as $$
declare
  daily_limit constant integer := 40;
  used integer;
begin
  if auth.uid() is null then
    return 0;
  end if;

  select calls into used
    from public.ai_usage
   where user_id = auth.uid() and day = (now() at time zone 'utc')::date;

  return greatest(daily_limit - coalesce(used, 0), 0);
end;
$$;

revoke all on function public.use_ai_call() from public, anon;
revoke all on function public.ai_calls_left() from public, anon;
grant execute on function public.use_ai_call() to authenticated;
grant execute on function public.ai_calls_left() to authenticated;

-- 6) Question bank: stored interview questions per skill and level.
-- Every logged-in user can read. Only the admin can add or delete.
create table if not exists public.question_bank (
  id uuid primary key default gen_random_uuid(),
  skill text not null,
  level text not null check (level in ('easy', 'medium', 'hard')),
  question text not null,
  created_at timestamptz not null default now(),
  unique (skill, level, question)
);
alter table public.question_bank enable row level security;

drop policy if exists "logged in users read questions" on public.question_bank;
create policy "logged in users read questions"
  on public.question_bank for select to authenticated
  using (true);

drop policy if exists "admin adds questions" on public.question_bank;
create policy "admin adds questions"
  on public.question_bank for insert to authenticated
  with check (public.is_admin());

drop policy if exists "admin deletes questions" on public.question_bank;
create policy "admin deletes questions"
  on public.question_bank for delete to authenticated
  using (public.is_admin());

grant select, insert, delete on public.question_bank to authenticated;


-- 7) App events: short error and usage events per user, readable only by the admin.
create table if not exists public.app_events (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  kind text not null check (kind in ('error', 'event')),
  module text,
  detail text check (char_length(detail) <= 300),
  created_at timestamptz not null default now()
);
alter table public.app_events enable row level security;

drop policy if exists "users add own events" on public.app_events;
create policy "users add own events"
  on public.app_events for insert to authenticated
  with check (user_id = auth.uid());

drop policy if exists "admin reads events" on public.app_events;
create policy "admin reads events"
  on public.app_events for select to authenticated
  using (public.is_admin());

grant select, insert on public.app_events to authenticated;

-- 8) Admin password reset: lets the admin set a temporary password for a user who forgot it.
create or replace function public.admin_reset_password(target_email text, new_password text)
returns boolean
language plpgsql
security definer
set search_path to ''
as $$
begin
  if not public.is_admin() then
    raise exception 'Not allowed';
  end if;
  if char_length(new_password) < 8 then
    raise exception 'Password too short';
  end if;
  update auth.users
     set encrypted_password = extensions.crypt(new_password, extensions.gen_salt('bf')),
         updated_at = now()
   where lower(email) = lower(target_email);
  return found;
end;
$$;

revoke all on function public.admin_reset_password(text, text) from public, anon;
grant execute on function public.admin_reset_password(text, text) to authenticated;
