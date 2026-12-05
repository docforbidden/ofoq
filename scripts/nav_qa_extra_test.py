#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبار مكمّل: دورات فتح/إغلاق لكل قائمة فرعية + الأجهزة اللوحية."""
import time
from playwright.sync_api import sync_playwright

APP = "http://localhost:3000"
results = []
errors = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("✓" if cond else "✗"), name, ("— " + detail if detail and not cond else ""))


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


def cycle(pg, base_id, label, n, via="title"):
    """دورات فتح/إغلاق متكررة عبر العنوان أو السهم — تتحقق من الحالة في كل دورة."""
    ok = True
    for i in range(n):
        if via == "title":
            pg.locator(f"button[data-tour='nav-{base_id}'], [role='dialog'] button", has_text=label).first.click()
        else:
            pg.locator(f"button[aria-controls='nav-subs-{base_id}']").first.click()
        time.sleep(0.4)
        ok = ok and pg.locator(f"#nav-subs-{base_id}[aria-hidden='false']").count() == 1
        if via == "title":
            pg.locator(f"button[data-tour='nav-{base_id}'], [role='dialog'] button", has_text=label).first.click()
        else:
            pg.locator(f"button[aria-controls='nav-subs-{base_id}']").first.click()
        time.sleep(0.4)
        ok = ok and pg.locator(f"#nav-subs-{base_id}[aria-hidden='true']").count() == 1
    return ok


with sync_playwright() as p:
    b = p.chromium.launch()

    # ============ سطح المكتب: دورات لكل قائمة فرعية (عنوان + سهم) ============
    pg = b.new_context(viewport={"width": 1440, "height": 1000}, locale="ar").new_page()
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(APP, wait_until="networkidle")
    dismiss_tour(pg)
    time.sleep(1.0)

    check("المكتبة: 3 دورات بالعنوان", cycle(pg, "library", "مكتبة المهارات", 3, "title"))
    check("مركز التعلم: 3 دورات بالعنوان", cycle(pg, "learn", "مركز التعلم", 3, "title"))
    check("الإنجازات: 3 دورات بالسهم", cycle(pg, "achievements", "الإنجازات", 3, "arrow"))
    check("المكتبة: دورتان بالسهم بعد العنوان", cycle(pg, "library", "مكتبة المهارات", 2, "arrow"))

    # فتح سريع متتابع بلا انتظار كامل — لا تعليق ولا خلل في الحالة
    for _ in range(5):
        pg.locator("button[data-tour='nav-achievements']").first.click()
        time.sleep(0.08)
    time.sleep(0.8)
    state_ok = pg.locator("#nav-subs-achievements[aria-hidden='true']").count() + pg.locator("#nav-subs-achievements[aria-hidden='false']").count() == 1
    check("نقرات سريعة متتابعة (5×0.08s): الحالة سليمة حتماً", state_ok)
    pg.close()

    # ============ لوحي أفقي 1180×820 (≥lg: شريط جانبي) ============
    t1 = b.new_context(viewport={"width": 1180, "height": 820}, locale="ar").new_page()
    t1.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    t1.on("pageerror", lambda e: errors.append(str(e)))
    t1.goto(APP, wait_until="networkidle")
    dismiss_tour(t1)
    time.sleep(1.0)
    check("لوحي أفقي: الشريط الجانبي ظاهر", t1.locator("aside").is_visible())
    check("لوحي أفقي: لا قائمة مفتوحة عند التحميل", t1.locator(".nav-collapse[aria-hidden='false']").count() == 0)
    check("لوحي أفقي: دورات الإنجازات بالعنوان", cycle(t1, "achievements", "الإنجازات", 2, "title"))
    t1.locator("button[data-tour='nav-settings']").first.click()
    time.sleep(0.5)
    t1.locator("#nav-subs-settings button", has_text="إعدادات الواجهة").first.click()
    time.sleep(0.7)
    check("لوحي أفقي: الإعدادات تفتح من الفرعي", t1.locator("[role='dialog']", has_text="الوضع البصري").count() == 1)
    t1.locator("[aria-label='إغلاق الإعدادات']").click()
    time.sleep(0.4)
    ovf = t1.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("لوحي أفقي: لا تمرير أفقي", ovf <= 1, f"{ovf}px")
    t1.close()

    # ============ لوحي عمودي 820×1180 (<lg: درج مثل الهاتف) ============
    t2 = b.new_context(viewport={"width": 820, "height": 1180}, locale="ar").new_page()
    t2.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    t2.on("pageerror", lambda e: errors.append(str(e)))
    t2.goto(APP, wait_until="networkidle")
    dismiss_tour(t2)
    time.sleep(1.0)
    t2.locator("nav[aria-label='التنقل السفلي'] button[aria-label='كل الأقسام']").click()
    time.sleep(0.7)
    check("لوحي عمودي: الدرج يفتح ولا قائمة مفتوحة", t2.locator("[role='dialog'][aria-label='كل الأقسام'] .nav-collapse[aria-hidden='false']").count() == 0)
    # دورات لكل قائمة داخل الدرج
    ok_all = True
    for sid, lbl in [("m-library", "مكتبة المهارات"), ("m-learn", "مركز التعلم"), ("m-achievements", "الإنجازات")]:
        for i in range(2):
            t2.locator("[role='dialog'] button", has_text=lbl).first.click()
            time.sleep(0.4)
            ok_all = ok_all and t2.locator(f"#nav-subs-{sid}[aria-hidden='false']").count() == 1
            t2.locator("[role='dialog'] button", has_text=lbl).first.click()
            time.sleep(0.4)
            ok_all = ok_all and t2.locator(f"#nav-subs-{sid}[aria-hidden='true']").count() == 1
    check("لوحي عمودي: دورات كل القوائم الثلاث في الدرج", ok_all)
    # فرعي من الدرج يغلق الدرج وينتقل
    t2.locator("[role='dialog'] button", has_text="مكتبة المهارات").first.click()
    time.sleep(0.4)
    t2.locator("#nav-subs-m-library button", has_text="الفنون").first.click()
    time.sleep(1.2)
    check("لوحي عمودي: الفرعي يغلق الدرج وينتقل للمجال", t2.locator("[role='dialog'][aria-label='كل الأقسام']").count() == 0)
    ovf2 = t2.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("لوحي عمودي: لا تمرير أفقي", ovf2 <= 1, f"{ovf2}px")
    t2.close()
    b.close()

print()
fails = [r for r in results if not r[1]]
print(f"النتيجة: {len(results) - len(fails)}/{len(results)} نجح")
app_errors = [e for e in errors if "favicon" not in e and "404" not in e and "Failed to load resource" not in e]
print("أخطاء وحدة:", app_errors if app_errors else "لا شيء")
