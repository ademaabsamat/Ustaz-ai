# -*- coding: utf-8 -*-
"""Battery test for the reading section + AI work analysis."""
import sys, io, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, ".")
import app as A

c = A.app.test_client()
with c.session_transaction() as s:
    s["user_id"] = 1; s["role"] = "teacher"; s["name"] = "Test"

passed = failed = 0
def check(name, ok, extra=""):
    global passed, failed
    passed += ok; failed += not ok
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {extra}" if extra else ""))

# 1. reading index
r = c.get("/reading")
html = r.get_data(as_text=True)
check("GET /reading 200 + 5 сынып", r.status_code == 200 and "5-сынып" in html and "9-сынып" in html)

# 2. grade list
r = c.get("/reading/8")
html = r.get_data(as_text=True)
check("GET /reading/8: 12 шығарма", r.status_code == 200 and html.count("topic-card") >= 12)

# 3. work page (short work: Балаларыма өсиет)
db = A.sqlite3.connect(A.DB_PATH); db.row_factory = A.sqlite3.Row
w = db.execute("SELECT * FROM works WHERE title LIKE '%Балаларыма өсиет%'").fetchone()
r = c.get(f"/work/{w['id']}")
html = r.get_data(as_text=True)
check("GET /work (қысқа): толық мәтін", r.status_code == 200 and "Ақтамберді" in html and "AI талдау" in html)

# 4. work page (long work)
w_long = db.execute("SELECT * FROM works WHERE title LIKE '%Шұғаның белгісі%'").fetchone()
r = c.get(f"/work/{w_long['id']}")
html = r.get_data(as_text=True)
check("GET /work (ұзын): бет ашылады", r.status_code == 200 and len(html) > 30000)

# 5. test link on matched work (Қыз Жібек)
w_zhibek = db.execute("SELECT * FROM works WHERE title LIKE '%Қыз Жібек%'").fetchone()
r = c.get(f"/work/{w_zhibek['id']}")
html = r.get_data(as_text=True)
check("Қыз Жібек: тест сілтемесі бар", "бойынша тест" in html)

# 6. AI analysis (short work)
t0 = time.time()
r = c.post(f"/work/{w['id']}/analyze")
d = r.get_json()
t1 = time.time()
ok = bool(r.status_code == 200 and d and d.get("devices") and d.get("summary"))
check("AI талдау (қысқа шығарма)", ok, f"{t1-t0:.1f}с, {len(d.get('devices', [])) if d else 0} құрал, provider={d.get('provider') if d else '-'}")
if ok:
    for dev in d["devices"][:4]:
        print(f"      • {dev.get('name')}: «{dev.get('quote', '')[:60]}»")
    print(f"      summary: {d['summary'][:150]}")

# 7. cache: second call is instant and identical
t0 = time.time()
r2 = c.post(f"/work/{w['id']}/analyze")
t1 = time.time()
d2 = r2.get_json()
check("Кэш: 2-шығару <2с және бірдей", (t1-t0) < 2 and d2.get("devices") == (d or {}).get("devices"), f"{t1-t0:.2f}с")

# 8. AI analysis (poem with clear devices — Айналайын, Ақ Жайық)
w_p = db.execute("SELECT * FROM works WHERE title LIKE '%Ақ Жайық%'").fetchone()
r = c.post(f"/work/{w_p['id']}/analyze")
d3 = r.get_json()
ok = bool(r.status_code == 200 and d3 and len(d3.get("devices", [])) >= 3)
check("AI талдау (өлең, ≥3 құрал)", ok, f"{len(d3.get('devices', [])) if d3 else 0} құрал")
if ok:
    names = [x.get("name") for x in d3["devices"]]
    print(f"      табылған құралдар: {', '.join(str(n) for n in names)}")

# 9. 404 for missing work
r = c.get("/work/99999")
check("Жоқ шығарма → 404", r.status_code == 404)

# 10. login required
c2 = A.app.test_client()
r = c2.get("/reading")
check("Логинсіз /reading → redirect", r.status_code in (302, 401))

# 11. support bot knows about reading
r = c.post("/support/ask", json={"question": "Шығармаларды сайтта оқуға болады ма?"})
ans = r.get_json()["answer"]
check("Қолдау чаты: оқу залы туралы", "қатысты сұрақтарға жауап беремін" not in ans and len(ans) > 30, ans[:120])

print(f"\n=== ИТОГ: {passed}/{passed+failed} өтті ===")
db.close()
