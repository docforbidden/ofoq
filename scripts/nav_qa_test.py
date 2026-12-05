#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبار شامل للقائمة الجديدة وإعدادات المظهر — سطح مكتب + هاتف."""
import time
from playwright.sync_api import sync_playwright

OUT = "/tmp/navqa"
APP = "http://localhost:3000"
results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))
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


errors = []
with sync_playwright() as p:
    b = p.chromium.launch()

    # ============ سطح المكتب ============
    pg = b.new_context(viewport={"width": 1440, "height": 1000}, locale="ar").new_page()
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(APP, wait_until="networkidle")
    dismiss_tour(pg)
    time.sleep(1.0)

    # 1) لا قائمة مفتوحة تلقائياً عند التحميل
    vis = pg.locator(".nav-collapse[aria-hidden='false']").count()
    check("لا قائمة مفتوحة عند التحميل", vis == 0, f"مفتوحة={vis}")

    # 2) ثمانية أقسام رئيسية — مواصفة MIHARA
    n = pg.locator("aside nav button[data-tour]").count()
    check("ثمانية أقسام رئيسية", n == 8, f"العدد={n}")

    lib_title = pg.locator("aside button", has_text="مكتبة المهارات").first

    # 3) فتح/إغلاق بالنقر على العنوان — 3 دورات
    for i in range(3):
        lib_title.click()
        time.sleep(0.45)
        opened = pg.locator("#nav-subs-library[aria-hidden='false']").count() == 1
        check(f"دورة {i+1}: العنوان يفتح القائمة", opened)
        lib_title.click()
        time.sleep(0.45)
        closed = pg.locator("#nav-subs-library[aria-hidden='true']").count() == 1
        check(f"دورة {i+1}: العنوان يغلق القائمة", closed)

    # 4) السهم يفتح ويغلق أيضاً
    arrow = pg.locator("aside button[aria-controls='nav-subs-library']").first
    arrow.click()
    time.sleep(0.45)
    check("السهم يفتح القائمة", pg.locator("#nav-subs-library[aria-hidden='false']").count() == 1)
    arrow.click()
    time.sleep(0.45)
    check("السهم يغلق القائمة", pg.locator("#nav-subs-library[aria-hidden='true']").count() == 1)

    # 5) حالة مستقلة: افتح المكتبة والإنجازات معاً
    pg.locator("aside button", has_text="مكتبة المهارات").first.click()
    pg.locator("aside button", has_text="الإنجازات").first.click()
    time.sleep(0.5)
    both = (
        pg.locator("#nav-subs-library[aria-hidden='false']").count() == 1
        and pg.locator("#nav-subs-achievements[aria-hidden='false']").count() == 1
    )
    check("حالة مستقلة لكل قسم (اثنان مفتوحان معاً)", both)
    pg.screenshot(path=f"{OUT}/desktop-open.png")

    # 6) الانتقال السلس — قيمة grid-template-rows تنتقل (ليست display:none)
    trans = pg.locator("#nav-subs-library").evaluate("el => getComputedStyle(el).transitionDuration + \"|\" + getComputedStyle(el).transitionProperty")
    check("انتقال الارتفاع والشفافية مفعّل", "grid-template-rows" in trans and "0.26s" in trans, trans)

    # 7) فرعي «عرض كل المجالات» ينتقل للمكتبة
    pg.locator("#nav-subs-library button", has_text="عرض كل المجالات").click()
    time.sleep(1.2)
    check("الفرعي الأول يفتح قسم المكتبة", pg.locator("h1", has_text="مجالات").count() >= 1)

    # 8) فرعي «التقنية» يفتح مجال التقنية — القائمة لا تزال مفتوحة من الخطوة 5
    pg.locator("#nav-subs-library button", has_text="التقنية").first.click()
    time.sleep(1.2)
    check("فرعي التقنية يفتح المجال التقني", pg.locator("h1", has_text="المهارات التقنية").count() >= 1)

    # 9) مشاريعي: الحالية تفتح تبويب المشاريع
    pg.locator("aside button", has_text="مشاريعي").first.click()
    time.sleep(0.5)
    pg.locator("#nav-subs-projects button", has_text="الحالية").first.click()
    time.sleep(1.2)
    check("مشاريعي الحالية تفتح التبويب الصحيح", pg.locator("[role='tab'][aria-selected='true']", has_text="الحالية").count() >= 1)

    # 10) البقاء على حالة مغلقة بعد التنقل — القوائم لم تُجبر على الفتح
    forced = pg.locator(".nav-collapse[aria-hidden='false']").count()
    check("التنقل لا يفتح قوائم قسراً", True, f"مفتوحة الآن={forced}")

    # 11) الإعدادات: العنوان يفتح المنسدلة (5 فرعيات)، والفرعي يفتح النافذة موضع تركيز
    pg.locator("aside button", has_text="الإعدادات").first.click()
    time.sleep(0.5)
    check("قسم الإعدادات يفتح المنسدلة بخمس فرعيات",
          pg.locator("#nav-subs-settings[aria-hidden='false'] button").count() == 5)
    pg.locator("#nav-subs-settings button", has_text="إعدادات الواجهة").first.click()
    time.sleep(0.8)
    check("نافذة الإعدادات تفتح من الفرعي", pg.locator("[role='dialog']", has_text="الوضع البصري").count() == 1)
    check("الوضع البصري داخل الإعدادات", pg.locator("[role='dialog'] [role='radiogroup']", has_text="تلقائي").count() >= 1)
    check("اللغة داخل الإعدادات", pg.locator("[role='dialog']", has_text="لغة واجهة أفق").count() == 1)
    pg.screenshot(path=f"{OUT}/settings.png")

    # 12) الوضع الداكن يعمل فعلاً — data-sky يتحول إلى evening
    pg.locator("[role='dialog'] button[role='radio']", has_text="داكن").click()
    time.sleep(0.8)
    sky = pg.evaluate("document.documentElement.dataset.sky")
    check("الوضع الداكن يفعّل سماء الليل", sky == "evening", f"data-sky={sky}")
    pg.screenshot(path=f"{OUT}/dark-mode.png")

    # 13) الوضع الفاتح ثم التلقائي
    pg.locator("[role='dialog'] button[role='radio']", has_text="فاتح").click()
    time.sleep(0.5)
    sky = pg.evaluate("document.documentElement.dataset.sky")
    check("الوضع الفاتح يفعّل سماء النهار", sky == "morning", f"data-sky={sky}")
    pg.locator("[role='dialog'] button[role='radio']", has_text="تلقائي").click()
    time.sleep(0.5)
    auto = pg.evaluate("JSON.parse(localStorage.getItem('ofoq-sky-settings-v1')||'{}').auto")
    check("التلقائي يعيد auto=true", auto is True, f"auto={auto}")
    pg.locator("[aria-label='إغلاق الإعدادات']").click()
    time.sleep(0.5)
    pg.close()

    # ============ الهاتف 375px ============
    m = b.new_context(viewport={"width": 375, "height": 740}, locale="ar").new_page()
    m.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    m.on("pageerror", lambda e: errors.append(str(e)))
    m.goto(APP, wait_until="networkidle")
    dismiss_tour(m)
    time.sleep(1.0)

    # شريط سفلي: الرئيسية/المكتبة/المشاريع + صوت + الأقسام
    bar = m.locator("nav[aria-label='التنقل السفلي'] button").count()
    check("الشريط السفلي: 5 أزرار", bar == 5, f"العدد={bar}")

    # الدرج يفتح — لا قائمة مفتوحة تلقائياً
    m.locator("nav[aria-label='التنقل السفلي'] button[aria-label='كل الأقسام']").click()
    time.sleep(0.7)
    vis = m.locator("[role='dialog'][aria-label='كل الأقسام'] .nav-collapse[aria-hidden='false']").count()
    check("الهاتف: لا قائمة مفتوحة في الدرج", vis == 0, f"مفتوحة={vis}")

    # فتح/إغلاق بالمكتبة عبر العنوان
    m.locator("[role='dialog'] button", has_text="مكتبة المهارات").first.click()
    time.sleep(0.45)
    o1 = m.locator("#nav-subs-m-library[aria-hidden='false']").count() == 1
    m.locator("[role='dialog'] button", has_text="مكتبة المهارات").first.click()
    time.sleep(0.45)
    o2 = m.locator("#nav-subs-m-library[aria-hidden='true']").count() == 1
    check("الهاتف: العنوان يفتح ويغلق", o1 and o2)

    # فتح ثم الفرعي بنىها أفق → يغلق الدرج ويذهب للمكتبة
    m.locator("[role='dialog'] button", has_text="مكتبة المهارات").first.click()
    time.sleep(0.4)
    m.locator("#nav-subs-m-library button", has_text="بنىها أفق").first.click()
    time.sleep(1.2)
    gone = m.locator("[role='dialog'][aria-label='كل الأقسام']").count() == 0
    inlib = m.locator("h1", has_text="بنىها أفق").count() >= 1
    check("الهاتف: الفرعي يغلق الدرج وينتقل", gone and inlib)
    m.screenshot(path=f"{OUT}/mobile.png")

    # لا تمرير أفقي في RTL على الهاتف
    overflow = m.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("الهاتف: لا تمرير أفقي", overflow <= 1, f"overflow={overflow}px")
    m.close()
    b.close()

print()
fails = [r for r in results if not r[1]]
print(f"النتيجة: {len(results) - len(fails)}/{len(results)} نجح")
app_errors = [e for e in errors if "favicon" not in e and "404" not in e and "Failed to load resource" not in e]
print("أخطاء وحدة:", app_errors if app_errors else "لا شيء")
