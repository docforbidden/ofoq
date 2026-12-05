#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات قبول المواصفة — 12 سيناريو: صوت + بناء ذاتي + سياسات + أجهزة."""
import json
import os
import time
import urllib.request
from playwright.sync_api import sync_playwright

APP = "http://localhost:3000"

# تصفير مكتبة المهارات المولدة — بلا ذاكرة مؤقتة في الخادم، فالتصفير فوري
# ويجعل السيناريوهات حتمية: «صناعة الشموع» غير موجودة أول المهمة ثم تُبنى.
STORE = "/home/z/my-project/.data/generated-skills.json"
if os.path.exists(STORE):
    os.remove(STORE)
    print("— صُفّرت مكتبة المهارات المولدة (إعادة تشغيل حتمية)")

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("✓" if cond else "✗"), name, ("— " + detail if detail and not cond else ""))


def api_post(path, body):
    req = urllib.request.Request(APP + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def api_get(path):
    with urllib.request.urlopen(APP + path, timeout=30) as r:
        return r.status, json.loads(r.read())


def open_voice(pg):
    """فتح لوحة الصوت: زر الترويسة على الحاسوب، وزر الشريط السفلي على الهاتف."""
    mic = pg.locator('[data-tour="voice-mic"]')
    if not (mic.count() and mic.first.is_visible()):
        mic = pg.locator('[aria-label="التحكم الصوتي"]')
    mic.first.click()
    panel = pg.locator('[aria-label="التحكم الصوتي — MIHARA VOICE"]')
    try:
        panel.first.wait_for(state="visible", timeout=6000)
    except Exception:
        mic.first.click()  # النقر الأول وقع قبل الترطيب — أعده
        panel.first.wait_for(state="visible", timeout=8000)
    time.sleep(0.4)


def type_command(pg, text):
    """إرسال أمر عبر مدخل الكتابة في اللوحة — نفس خط الأنابيب الذي تمر به النصوص المنطوقة."""
    open_voice(pg)
    inp = pg.locator('[aria-label="اكتب أمر التنقل نصاً"]')
    if not inp.first.is_visible():
        pg.locator("text=أو اكتب الأمر نصاً").first.click(timeout=5000)
    inp.first.fill(text)
    pg.locator("button", has_text="تنفيذ").first.click()
    time.sleep(0.6)


def bubble_text(pg):
    """نص رد Buddy: توست role=status إذا اللوحة مغلقة، وإلا نص اللوحة نفسها."""
    loc = pg.locator('div[role="status"]')
    if loc.count():
        return loc.first.inner_text()
    panel = pg.locator('[aria-label="التحكم الصوتي — MIHARA VOICE"]')
    return panel.first.inner_text() if panel.count() else ""


def wait_for_text(pg, needles, timeout=6.0):
    """انتظار ظهور أي من النصوص في جسم الصفحة (لوحة/توست/نافذة) — بلا سباقات توقيت."""
    end = time.time() + timeout
    while time.time() < end:
        try:
            blob = pg.locator("body").inner_text()
        except Exception:
            blob = ""
        for n in needles:
            if n in blob:
                return n
        time.sleep(0.3)
    return None


def dismiss_tour(pg):
    end = time.time() + 8
    while time.time() < end:
        try:
            loc = pg.locator('[aria-label="إخفاء المطالبة"]')
            if loc.first.is_visible():
                loc.first.click()
                time.sleep(0.3)
                return
        except Exception:
            pass
        time.sleep(0.4)


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_context(viewport={"width": 1440, "height": 1000}, locale="ar").new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(APP, wait_until="networkidle")
    dismiss_tour(pg)

    # أمر تسخين — يمتص أي تأخير تهيئة أولي (ترطيب/تحميل الفهرس) قبل السيناريوهات
    type_command(pg, "الرئيسية")
    time.sleep(2.0)

    # ---------- 1) «افتح البرمجة» — يفتح قسم البرمجة ----------
    type_command(pg, "افتح البرمجة")
    found = wait_for_text(pg, ["لنبدأ تعلم البرمجة"])
    hdr = pg.locator("header").first.inner_text()
    check("1) «افتح البرمجة» → تأكيد Buddy + الانتقال إلى المكتبة",
          bool(found) and ("مكتبة" in hdr), (bubble_text(pg))[:60])

    # ---------- 2) «أريد تعلم صناعة الروبوتات» — مسار موجود ----------
    type_command(pg, "أريد تعلم صناعة الروبوتات")
    bub = bubble_text(pg)
    check("2) الروبوتات → مسار الإلكترونيات والروبوتات الموجود", ("الروبوت" in bub) or ("روبوت" in bub), bub[:60])

    # ---------- 9) أمر غامض → يطلب توضيحاً بدل فتح خاطئ ----------
    clarified = False
    for u in ["الادب", "التصميم", "الرياضية"]:
        type_command(pg, u)
        if wait_for_text(pg, ["أكثر من خيار"], timeout=4) and pg.locator("button", has_text="لا شيء من هذه").count():
            clarified = True
            pg.locator("button", has_text="لا شيء من هذه").first.click()
            break
    check("9) أمر غامض → يتوقف ويطلب توضيحاً بخيارات", clarified)

    # ---------- 3) مهارة غير موجودة → التعرف عليها ونافذة البناء ----------
    SKILL = "صناعة الشموع"
    type_command(pg, f"أريد تعلم {SKILL}")
    found3 = wait_for_text(pg, ["غير موجودة في مكتبتنا"], timeout=8)
    check("3) مهارة غير موجودة → نافذة «غير موجودة + ابدأ بناء المهارة»",
          bool(found3) and ("ابدأ بناء المهارة" in pg.content()))
    pg.locator('[aria-label="إغلاق"]').first.click() if pg.locator('[aria-label="إغلاق"]').count() else None
    time.sleep(0.4)

    # ---------- 10) طلب مخالف → الرفض مع بديل آمن (الواجهة) ----------
    type_command(pg, "أريد تعلم التجسس على الجيران")
    time.sleep(0.8)
    if "ابدأ بناء المهارة" in pg.content():
        pg.locator("button", has_text="ابدأ بناء المهارة").first.click()
        time.sleep(3)
    deny_ui = any(k in pg.content() for k in ["الخصوصية", "السلامة", "الملكية", "دون موافقتهم", "مساراً تعليمياً آمناً"])
    check("10) طلب مخالف (تجسس) → رفض مع بديل آمن في الواجهة", deny_ui)
    pg.keyboard.press("Escape")
    time.sleep(0.4)

    # ---------- 4-7) البناء الذاتي عبر الخادم (بحث/مستويات/مراجعة/بلا تكرار) ----------
    st, r = api_post("/api/skills/build", {"query": SKILL, "goal": "صناعة شموع معطرة بأمان في المنزل"})
    check("4) POST البناء يقبل الطلب ويبدأ مهمة خلفية", st == 200 and r.get("jobId"), f"st={st}")

    job_id = r["jobId"]
    job = None
    for _ in range(60):
        time.sleep(2)
        _, job = api_get(f"/api/skills/build?job={job_id}")
        if job["status"] in ("done", "failed", "denied"):
            break
    phases = {ph["key"]: ph for ph in job["phases"]}
    research_detail = phases.get("research", {}).get("detail") or ""
    dedup_detail = phases.get("dedup", {}).get("detail") or ""
    check("4ب) البحث الذاتي عبر الإنترنت نُفّذ بمصادر موثوقة (أو المسار القائم أُعيد فتحه)",
          job["status"] == "done" and ("مصدراً" in research_detail or "مماثل" in dedup_detail), job.get("error") or "")
    check("6) مراجعة السياسات والمحتوى والمخاطر قبل النشر", phases.get("policy", {}).get("state") == "done" and phases.get("review", {}).get("state") == "done")

    st2, gen = api_get("/api/skills/generated")
    skills = gen if isinstance(gen, list) else gen.get("skills", [])
    mine = [s for s in skills if SKILL in s.get("name", "")]
    check("5) مسار متدرج من الصفر: 5 مستويات بدروس وتقييمات ومشاريع",
          len(mine) == 1 and len(mine[0].get("levels", [])) == 5
          and all(len(l.get("lessons", [])) > 0 and ("project" in json.dumps(l)[:2000] or l.get("project")) for l in mine[0]["levels"]),
          f"levels={len(mine[0].get('levels', [])) if mine else 0}")
    check("5ب) المصادر والتاريخ محفوظان مع المسار",
          len(mine[0].get("sources", [])) >= 1 and bool(mine[0].get("updatedAt")),
          f"sources={len(mine[0].get('sources', []))}")

    # ---------- 7) بلا تكرار: إعادة البناء نفسه → المسار القائم ----------
    count_before = len(skills)
    st3, r3 = api_post("/api/skills/build", {"query": SKILL})
    time.sleep(2.5)
    _, j3 = api_get(f"/api/skills/build?job={r3['jobId']}")
    _, gen2 = api_get("/api/skills/generated")
    skills2 = gen2 if isinstance(gen2, list) else gen2.get("skills", [])
    dup_msg = " ".join(ph.get("detail") or "" for ph in j3["phases"])
    check("7) إعادة البناء → لا تكرار (المسار القائم يُعاد فتحه)", j3["status"] == "done" and len(skills2) == count_before and ("مماثلة" in dup_msg or "مماثل" in dup_msg))

    # ---------- 8) فتح المسار المولّد بالصوت لاحقاً ----------
    pg.reload(wait_until="networkidle")
    dismiss_tour(pg)
    time.sleep(1)
    type_command(pg, f"افتح مهارة {SKILL}")
    found8 = wait_for_text(pg, ["الشموع"], timeout=6)
    check("8) المسار المولّد يُفتح بالصوت لاحقاً", bool(found8), bubble_text(pg)[:70])

    # ---------- 11) بلا صوت: الوضع الافتراضي يدوي كامل ----------
    pg.reload(wait_until="networkidle")
    dismiss_tour(pg)
    time.sleep(1)
    cont_checked = pg.locator("input[type='checkbox']").nth(1).is_checked() if pg.locator("input[type='checkbox']").count() > 1 else False
    pg.locator("aside button", has_text="الإنجازات").first.click()
    time.sleep(0.8)
    manual_ok = "الإنجازات" in pg.locator("main").inner_text()
    check("11) بلا صوت: الاستماع المستمر معطل افتراضياً + التنقل اليدوي يعمل", (not cont_checked) and manual_ok)

    # ---------- 12) الهاتف ----------
    m = b.new_context(viewport={"width": 375, "height": 812}, locale="ar").new_page()
    m.goto(APP, wait_until="networkidle")
    dismiss_tour(m)
    time.sleep(1)
    m.locator('[aria-label="التحكم الصوتي"]').first.click()
    time.sleep(0.6)
    m.locator("text=أو اكتب الأمر نصاً").first.click()
    m.locator('[aria-label="اكتب أمر التنقل نصاً"]').fill("افتح البرمجة")
    m.locator("button", has_text="تنفيذ").first.click()
    time.sleep(0.9)
    phone_ok = "البرمجة" in bubble_text(m)
    ovf = m.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("12) الهاتف 375px: الصوت النصي يعمل ولا تمرير أفقي", phone_ok and ovf <= 1, f"ovf={ovf}")

    b.close()

print()
fails = [r for r in results if not r[1]]
print(f"النتيجة: {len(results) - len(fails)}/{len(results)} نجح")
print("أخطاء صفحة:", errors if errors else "لا شيء")
