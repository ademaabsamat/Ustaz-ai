# -*- coding: utf-8 -*-
"""Full project smoke test: GET every page as teacher and as student,
plus role-security checks."""
import sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import requests

BASE = "http://127.0.0.1:" + os.environ.get("PORT", "5050")

def login(email, pw):
    s = requests.Session()
    s.post(BASE + "/login", data={"email": email, "password": pw})
    return s

for _ in range(30):
    try:
        requests.get(BASE + "/login", timeout=2)
        break
    except requests.ConnectionError:
        time.sleep(1)

t = login("erkeayim@ustaz.kz", "teacher123")
st = login("student1@ustaz.kz", "student123")

PAGES = [
    "/", "/dashboard", "/subjects", "/subject/qt/5", "/subject/adb/7",
    "/subject/adb/10", "/kmzh", "/tasks", "/grading", "/submissions",
    "/materials", "/devices", "/test", "/test/qt/5", "/test/adb/7",
    "/reading", "/reading/9", "/work/1", "/support", "/study/qt/5/1",
]
print("=== МҰҒАЛІМ ===")
bad = 0
for p in PAGES:
    r = t.get(BASE + p, timeout=60)
    flag = "OK " if r.status_code == 200 else "!!!"
    if r.status_code != 200:
        bad += 1
    print(f"  [{flag}] {p}: {r.status_code}")
print("мұғалім қателері:", bad)

print("\n=== ОҚУШЫ ===")
bad = 0
for p in PAGES:
    r = st.get(BASE + p, timeout=60)
    flag = "OK " if r.status_code in (200, 302) else "!!!"
    if r.status_code not in (200, 302):
        bad += 1
    print(f"  [{flag}] {p}: {r.status_code}")
print("оқушы қателері:", bad)

print("\n=== РӨЛ ҚАУІПСІЗДІГІ ===")
# student grade restriction via Пәндер
r = st.get(BASE + "/subject/qt/11", allow_redirects=False)
print("  оқушы /subject/qt/11 ->", r.status_code,
      r.headers.get("Location", "")[:40], "(redirect = өз сыныбына)")
# BUT via /test?
r = st.get(BASE + "/test/qt/11", allow_redirects=False)
print("  оқушы /test/qt/11 ->", r.status_code,
      "(200 = ШЕКТЕУ ЖОҚ — бөтен сынып тестін көре алады!)")
# student opening another student's submission
r = st.get(BASE + "/submission/1", allow_redirects=False)
print("  оқушы бөтен /submission/1 ->", r.status_code, "(403 күтіледі)")
# student deleting a submission
r = st.post(BASE + "/submission/1/delete", allow_redirects=False)
print("  оқушы өшіру әрекеті ->", r.status_code, "(403 күтіледі)")
# student on teacher-only pages
r = st.get(BASE + "/kmzh", allow_redirects=False)
print("  оқушы /kmzh ->", r.status_code)
# anonymous access
anon = requests.Session()
r = anon.get(BASE + "/dashboard", allow_redirects=False)
print("  аноним /dashboard ->", r.status_code,
      r.headers.get("Location", "")[:30])
