import getpass
import importlib.util
import os
import sys
import time

from dotenv import load_dotenv

load_dotenv()
import auth_client

PER_COMBO = 3          # questions to store for every skill and level
LEVELS = ["easy", "medium", "hard"]
FOCUS = ["core concepts", "real-world use case", "common mistakes", "tools and best practices", "trade-offs and edge cases"]
import re
PAUSE = 6              # seconds between AI calls, to stay under the free per-minute token limit


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sg = load_module("sg_main", os.path.join("skill_gap", "main.py"))
mib = load_module("mib_main", os.path.join("mock_interview_bot", "main.py"))

skills = set()
for value in sg.ROLE_SKILLS.values():
    items = value.keys() if isinstance(value, dict) else value
    for s in items:
        if isinstance(s, str):
            skills.add(s.strip().lower())
skills = sorted(skills)
print("skills found:", len(skills))
print("sample:", skills[:12])
input("Does this look like a list of skills? Press Enter to continue, or Ctrl+C to stop. ")

email = input("Admin email: ").strip()
password = getpass.getpass("Admin password (typing is hidden): ")


def login():
    ok, msg, c = auth_client.sign_in(email, password)
    if not ok:
        print("Login failed:", msg)
        sys.exit(1)
    return c


client = login()

have = {}
rows = client.table("question_bank").select("skill,level,question").limit(2000).execute().data or []
for r in rows:
    key = (r["skill"], r["level"])
    have[key] = have.get(key, 0) + 1
print("questions already stored:", len(rows))
seen = {}
for r in rows:
    seen.setdefault((r["skill"], r["level"]), set()).add(re.sub(r"[^a-z0-9]", "", r["question"].lower())[:30])

made = 0
for skill in skills:
    for level in LEVELS:
        need = PER_COMBO - have.get((skill, level), 0)
        for _ in range(max(need, 0)):
            q = None
            for attempt in range(3):
                focus = FOCUS[have.get((skill, level), 0) % len(FOCUS)]
                candidate = mib.generate_skill_based_question(skill + " (focus: " + focus + ")", "", level)
                if candidate and "\u26a0" not in candidate[:4] and 15 < len(candidate) < 1200:
                    q = candidate.strip().replace("\u202f", " ").replace("\u2011", "-")
                    break
                print("  rejected, length", len(candidate or ""), "->", repr((candidate or "")[:200]))
                print("  AI busy or failed, waiting 60 seconds...")
                time.sleep(60)
            if q is None:
                print("Stopped: the AI is not available right now. Run this script again later, it continues where it stopped.")
                sys.exit(0)
            key = re.sub(r"[^a-z0-9]", "", q.lower())[:30]
            if key in seen.setdefault((skill, level), set()):
                print("  duplicate, skipped:", q[:50])
                continue
            seen[(skill, level)].add(key)
            row = {"skill": skill, "level": level, "question": q}
            try:
                client.table("question_bank").insert(row).execute()
            except Exception as e:
                if "jwt" in str(e).lower() or "expired" in str(e).lower():
                    client = login()
                    try:
                        client.table("question_bank").insert(row).execute()
                    except Exception as e2:
                        print("  could not save:", str(e2)[:100])
                        continue
                else:
                    print("  could not save:", str(e)[:100])
                    continue
            have[(skill, level)] = have.get((skill, level), 0) + 1
            made += 1
            print(f"[{made}] {skill} / {level}: {q[:70]}")
            time.sleep(PAUSE)

print("finished, new questions:", made)
