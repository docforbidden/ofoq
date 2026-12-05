#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبار الهاتف (390×844): شعار + لوحة الدرس + السبورة بلا تمدد أفقي،
واختبار API الفيديو عند الطلب مع البديل الموثوق."""
import json, shutil
from playwright.sync_api import sync_playwright

APP = "http://localhost:3000"
DL = "/home/z/my-project/download"

results = []
def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("✓" if cond else "✗"), name, ("— " + str(detail)[:120] if detail and not cond else ""))

# ---------- API الفيديو عند الطلب: نصفر videos الدرس ثم نطلب ----------
STORE = "/home/z/my-project/.data/lesson-content.json"
backup = open(STORE, encoding="utf-8").read()
data = json.loads(backup)
lesson = data["lessons"]["spec:programming:p-l1"]
saved_videos = lesson.get("videos", [])
lesson["videos"] = []
lesson["videoNote"] = "فُرغت للاختبار"
json.dump(data, open(STORE, "w", encoding="utf-8"), ensure_ascii=False)
print("— صُفّرت فيديوهات الدرس مؤقتاً لاختبار البحث عند الطلب")

import urllib.request
def http_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "t"}), timeout=120) as r:
        return json.loads(r.read())

try:
    out = http_json(f"{APP}/api/lessons/videos?key=spec%3Aprogramming%3Ap-l1")
    check(f"API البحث عند الطلب أعاد فيديوهات ({len(out.get('videos', []))}) وخرجن source={out.get('source')}", len(out.get("videos", [])) >= 1 and out.get("source") == "searched")
    stored = json.load(open(STORE, encoding="utf-8"))["lessons"]["spec:programming:p-l1"]
    check("النتائج خُزنت في الدرس (لا بحث تكرار لكل فتح)", len(stored.get("videos", [])) >= 1)
    for v in out["videos"][:2]:
        check(f"فيديو مُتحقق: {v['title'][:40]}… ({v['channel']})", v.get("verified") is True and v.get("url", "").startswith("https://www.youtube.com/watch?v="))
except Exception as e:
    check("API البحث عند الطلب", False, str(e)[:150])
finally:
    open(STORE, "w", encoding="utf-8").write(backup)  # نعيد الحالة الأصلية
    print("— أعيدت الحالة الأصلية")

# ---------- الهاتف 390×844 ----------
with sync_playwright() as p:
    browser = p.chromium.launch()
    pg = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(f"{APP}/?tour=1", wait_until="networkidle")
    pg.wait_for_timeout(1800)
    tour_logo = pg.locator('[role="dialog"] img[src*="/brand/"]')
    check("هاتف: الجولة تعرض الشعار الجديد", tour_logo.count() >= 1)
    for _ in range(4):
        if pg.locator('[role="dialog"]').count() == 0: break
        pg.keyboard.press("Escape"); pg.wait_for_timeout(400)
    if pg.locator('[role="dialog"]').count():
        pg.get_by_text("تخطي").first.click(force=True)
        pg.wait_for_timeout(400)

    hscroll = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check(f"هاتف: الرئيسية بلا تمرير أفقي (فائض {hscroll}px)", hscroll <= 2)

    # فتح درس
    pg.evaluate("() => window.__ofoqVoice.handle('افتح البرمجة')")
    pg.wait_for_timeout(2000)
    pg.get_by_text("البرمجة وتطوير البرمجيات").first.click()
    pg.wait_for_timeout(800)
    pg.get_by_role("button", name="الدروس").first.click()
    pg.wait_for_timeout(600)
    pg.get_by_role("button", name="افتح الدرس").first.click()
    pg.wait_for_timeout(2400)
    panel = pg.locator('[role="dialog"][aria-label^="لوحة الدرس"]').first
    check("هاتف: لوحة الدرس تفتح", panel.is_visible())
    hscroll = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check(f"هاتف: اللوحة بلا تمرير أفقي (فائض {hscroll}px)", hscroll <= 2)

    # السبورة على الهاتف + الرسم باللمس
    board_btn = panel.get_by_role("button", name="افتح السبورة التعليمية")
    board_btn.first.click(force=True)
    pg.wait_for_timeout(1200)
    board = pg.locator('[role="dialog"][aria-label="السبورة التعليمية"]')
    check("هاتف: السبورة تفتح", board.is_visible())
    canvas = board.locator("canvas").first
    box = canvas.bounding_box()
    pg.touchscreen.tap(box["x"] + 100, box["y"] + 100)
    # سحب لمسي: نستخدم mouse كبديل داخلي للـpointer events (تعمل بنفس مسار pointerdown)
    pg.mouse.move(box["x"] + 60, box["y"] + 80); pg.mouse.down()
    for t in range(1, 7):
        pg.mouse.move(box["x"] + 60 + t * 18, box["y"] + 80 + t * 8); pg.wait_for_timeout(20)
    pg.mouse.up()
    drawn = canvas.evaluate("cv => { const c = cv.getContext('2d'); const d = c.getImageData(0, 0, cv.width, cv.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++; return n; }")
    check(f"هاتف: الرسم يعمل على السبورة ({drawn}px)", drawn > 200)
    hscroll = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check(f"هاتف: السبورة بلا تمرير أفقي (فائض {hscroll}px)", hscroll <= 2)
    pg.screenshot(path=f"{DL}/id-6-phone-board.png")

    board.get_by_role("button", name="إغلاق السبورة").click()
    pg.wait_for_timeout(500)
    check("هاتف: إغلاق السبورة يعود للدرس", panel.is_visible())
    check("هاتف: لا أخطاء صفحة", len(errors) == 0, "; ".join(errors[:2]))
    browser.close()

print(f"\n==== الهاتف والفيديو عند الطلب: {sum(1 for _, c in results if c)} نجاح / {sum(1 for _, c in results if not c)} فشل ====")
exit(0 if all(c for _, c in results) else 1)
