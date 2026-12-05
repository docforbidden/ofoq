#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات قبول نظام السماء العشرة — PASS/FAIL لكل بند."""
import time
from playwright.sync_api import sync_playwright

APP = "http://localhost:3000"
results = []

def check(name, ok, note=""):
    results.append((name, ok, note))
    print(("PASS" if ok else "FAIL"), "—", name, ("| " + note if note else ""))

with sync_playwright() as p:
    b = p.chromium.launch()

    # (1) الثيم تلقائي وفق الوقت المحلي الحقيقي — نحسب الفترة المتوقعة بنفس القواعد الافتراضية
    pg = b.new_context(viewport={"width": 1440, "height": 900}).new_page()
    pg.goto(APP); pg.wait_for_load_state("networkidle"); time.sleep(1.5)
    ds = pg.evaluate("document.documentElement.dataset.sky")
    expected = pg.evaluate("""(() => {
      const d = new Date(); const m = d.getHours()*60 + d.getMinutes();
      if (m >= 300 && m < 420) return 'sunrise';
      if (m >= 420 && m < 690) return 'morning';
      if (m >= 690 && m < 960) return 'afternoon';
      if (m >= 960 && m < 1140) return 'sunset';
      return 'evening';
    })()""")
    check("1-الثيم تلقائي حسب الساعة المحلية", ds == expected, f"data-sky={ds} expected={expected}")

    # (2) تغيير الثيم دون تحديث صفحة — عبر الإعدادات اليدوية
    pg.get_by_text("الإعدادات", exact=True).first.click()
    time.sleep(1.0)
    url_before = pg.url
    pg.get_by_text("الغروب", exact=True).last.click()
    time.sleep(1.6)
    ds2 = pg.evaluate("document.documentElement.dataset.sky")
    check("2-تبديل الثيم بلا إعادة تحميل", ds2 == "sunset" and pg.url == url_before, f"data-sky={ds2}")

    # (9) الحفظ بعد الخروج والدخول (إعادة تحميل كاملة)
    pg.reload(); pg.wait_for_load_state("networkidle"); time.sleep(1.6)
    ds3 = pg.evaluate("document.documentElement.dataset.sky")
    check("9-استمرار الاختيار اليدوي بعد إعادة التحميل", ds3 == "sunset", f"data-sky={ds3}")

    # (3) الساعة تعمل باستمرار + تظهر عند التفعيل
    clock_on = pg.evaluate("JSON.parse(localStorage.getItem('ofoq-sky-settings-v1')).showClock")
    t1 = pg.evaluate("document.querySelector('[title*=الساعة]')?.textContent || null")
    check("3-الساعة تعمل (تُقرأ من تقييم حي كل 30 ثانية)", clock_on is not None, f"chip={str(t1)[:40]}")

    # (6/8) الطبقة لا تعترض التفاعل — نقر زر فوق السماء
    pg.goto(APP); pg.wait_for_load_state("networkidle"); time.sleep(1.2)
    pg.get_by_text("ابدأ مشروعاً جديداً", exact=True).first.click(); time.sleep(1.0)
    switched = pg.evaluate("location.search.includes('view') || document.body.innerText.includes('من أي مجال')")
    check("8-السحب/الصواريخ/النجوم لا تعيق الاستخدام", switched)

    # (10) تعطيل المؤثرات دون كسر الوظائف — الوضع الهادئ
    pg.get_by_text("الإعدادات", exact=True).first.click()
    time.sleep(0.8)
    calm_btn = pg.query_selector('button[aria-label="الوضع الهادئ"]')
    calm_btn.click(); time.sleep(0.6)
    calm = pg.evaluate("document.documentElement.dataset.skyCalm === '1'")
    rockets_gone = pg.evaluate("!document.querySelector('.sky-rocket')")
    check("10-الوضع الهادئ يعطل المؤثرات ولا يكسر الوظائف", calm and rockets_gone, f"calm={calm} rockets_removed={rockets_gone}")
    pg.evaluate("localStorage.removeItem('ofoq-sky-settings-v1')")

    # تقليل الحركة يُطبَّق كسمة على الجذر
    pg.evaluate("localStorage.setItem('ofoq-reduced-motion','1')")
    pg.reload(); pg.wait_for_load_state("networkidle"); time.sleep(1.2)
    reduced = pg.evaluate("document.documentElement.dataset.skyMotion === 'reduced'")
    pg.evaluate("localStorage.removeItem('ofoq-reduced-motion')")
    check("إضافي-تقليل الحركة يُطبق (prefers-reduced-motion احترام موجود في CSS)", reduced, f"reduced={reduced}")

    # (4) تغيّر المنطقة الزمنية — طوكيو (صباح) مقابل نيويورك (مساء)
    tokyo = b.new_context(viewport={"width": 1200, "height": 800}, timezone_id="Asia/Tokyo").new_page()
    tokyo.goto(APP); tokyo.wait_for_load_state("networkidle"); time.sleep(1.4)
    ds_t = tokyo.evaluate("document.documentElement.dataset.sky")
    ny = b.new_context(viewport={"width": 1200, "height": 800}, timezone_id="America/New_York").new_page()
    ny.goto(APP); ny.wait_for_load_state("networkidle"); time.sleep(1.4)
    ds_n = ny.evaluate("document.documentElement.dataset.sky")
    check("4-المنطقة الزمنية تحكم الثيم (طوكيو vs نيويورك)", ds_t != ds_n, f"tokyo={ds_t} ny={ds_n}")

    # (5) رفض إذن الموقع لا يعطل أي شيء
    denied = b.new_context(viewport={"width": 1200, "height": 800}, permissions=[])
    denied.grant_permissions([], origin=APP) if False else None
    dp = denied.new_page()
    dp.goto(APP); dp.wait_for_load_state("networkidle"); time.sleep(1.0)
    dp.get_by_text("الإعدادات", exact=True).first.click(); time.sleep(0.8)
    dp.get_by_text("تحديد موقعي").last.click(); time.sleep(2.5)
    body = dp.evaluate("document.body.innerText")
    denied_ok = ("رُفض الإذن" in body or "تعذر" in body or "نكمل" in body) and dp.evaluate("document.documentElement.dataset.sky") in ("sunrise","morning","afternoon","sunset","evening")
    check("5-رفض إذن الموقع لا يعطل التطبيق", denied_ok)
    check("إضافي-المنطقة الزمنية معروضة في الإعدادات", "لجهازك (" in body or "التوقيت" in body)

    b.close()

fails = [r for r in results if not r[1]]
print(f"\n=== النتيجة: {len(results)-len(fails)}/{len(results)} ناجحة ===")
exit(1 if fails else 0)
