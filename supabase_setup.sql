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

create or replace function public.admin_user_stats()
returns table (email text, created_at timestamptz, last_sign_in_at timestamptz)
language plpgsql
security definer
set search_path = ''
as $$
begin
  if not public.is_admin() then
    raise exception 'Not allowed';
  end if;
  return query
    select u.email::text, u.created_at, u.last_sign_in_at
    from auth.users u
    order by u.created_at desc;
end;
$$;

revoke all on function public.is_admin() from public, anon;
revoke all on function public.admin_user_stats() from public, anon;
grant execute on function public.is_admin() to authenticated;
grant execute on function public.admin_user_stats() to authenticated;

-- 4) Make yourself the admin (use your own login email):
-- insert into public.app_admins (email) values ('your-email@example.com');
