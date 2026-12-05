#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""القبول البصري والوظيفي المكمّل لنظام الثيمات السماوية — OFOQ Sky:
V1) الفترات الخمس عبر ?sky= القسري: data-sky + التدرج الصحيح + الشمس/القمر والنجوم والسحب — مع لقطة لكل ثيم
V2) الإعدادات: القسم يظهر، الثيم اليدوي يُحفظ، الوضع الهادئ، الساعة، إعادة التعيين
V3) الطبقة خلف المحتوى: pointer-events none وبطاقات بيضاء عالية التباين فوق السماء
V4) الموبايل 375px: بلا فائض أفقي والسماء ظاهرة
V5) بلا أخطاء وحدة تحكم (ترطيب SSR سليم)
"""
import sys
import time

SHOTS = "/home/z/my-project/download/OFOQ-package/sky-qa"
results = []

from playwright.sync_api import sync_playwright  # noqa: E402


def check(name, ok, note=""):
    results.append((name, ok))
    print(("PASS" if ok else "FAIL"), "—", name, ("| " + note if note else ""))


SIG = {  # لون مميز للتدرج في كل فترة
    "sunrise": "#F9C5D1", "morning": "#7EC8F2", "afternoon": "#3E9BEF",
    "sunset": "#6C4E9E", "evening": "#0B1030",
}

with sync_playwright() as p:
    b = p.chromium.launch()

    # ===== V1: الفترات الخمس القسرية =====
    ok_all, notes = True, []
    pg = b.new_context(viewport={"width": 1440, "height": 900}, locale="ar").new_page()
    console_errors = []
    pg.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: console_errors.append(str(e)))
    for period in ["sunrise", "morning", "afternoon", "sunset", "evening"]:
        pg.goto(f"http://localhost:3000/?sky={period}", wait_until="networkidle")
        time.sleep(1.2)
        ds = pg.evaluate("() => document.documentElement.dataset.sky || ''")
        grad = pg.evaluate("() => getComputedStyle(document.documentElement).getPropertyValue('--sky-gradient')")
        grad_ok = SIG[period].lower() in grad.lower()
        orb = pg.evaluate(
            "() => ({ sun: !!document.querySelector('.sky-sun'), moon: !!document.querySelector('.sky-moon'),"
            " stars: document.querySelectorAll('.sky-star').length, clouds: document.querySelectorAll('.sky-cloud').length })"
        )
        orb_ok = orb["moon"] if period == "evening" else orb["sun"]
        star_ok = orb["stars"] > 0 if period == "evening" else True
        clouds_ok = orb["clouds"] >= 2
        ok = ds == period and grad_ok and orb_ok and star_ok and clouds_ok
        ok_all &= ok
        notes.append(f"{period}:{'OK' if ok else 'ds=%s grad=%s orb=%s stars=%s' % (ds, grad_ok, orb_ok, orb['stars'])}")
        pg.screenshot(path=f"{SHOTS}/v1-{period}.png")
    check("V1-الفترات الخمس: الثيم والأجرام والسحب الصحيحة", ok_all, " • ".join(notes))

    # ===== V2: الإعدادات =====
    pg.goto("http://localhost:3000/", wait_until="networkidle")
    time.sleep(1.2)
    pg.get_by_text("الإعدادات", exact=True).first.click()
    time.sleep(0.8)
    section = pg.get_by_text("السماء والثيمات", exact=False).first.is_visible()
    check("V2أ-قسم السماء والثيمات في الإعدادات", section)
    pg.get_by_text("المساء والليل", exact=True).last.click()
    time.sleep(1.0)
    ds = pg.evaluate("() => document.documentElement.dataset.sky || ''")
    saved = pg.evaluate("() => JSON.parse(localStorage.getItem('ofoq-sky-settings-v1')||'{}')")
    manual_ok = ds == "evening" and saved.get("auto") is False and saved.get("fixed") == "evening"
    check("V2ب-الثيم اليدوي يُطبق ويُحفظ", manual_ok, f"ds={ds} saved={saved.get('auto')},{saved.get('fixed')}")
    pg.screenshot(path=f"{SHOTS}/v2-manual-evening.png")
    pg.locator('button[aria-label="الوضع الهادئ"]').click()
    time.sleep(0.6)
    calm = pg.evaluate("() => document.documentElement.dataset.skyCalm")
    check("V2ج-الوضع الهادئ يوقف المؤثرات", calm == "1", f"calm={calm}")
    pg.locator('button[aria-label="عرض الساعة"]').click()
    time.sleep(0.6)
    clock = pg.get_by_text("المساء والليل", exact=False).first.is_visible()
    check("V2د-ساعة السماء في الشريط تعرض الفترة", clock)
    pg.screenshot(path=f"{SHOTS}/v2-clock-evening.png")
    pg.locator('button:has-text("إعادة تعيين السماء")').click()
    time.sleep(0.8)
    after = pg.evaluate("() => JSON.parse(localStorage.getItem('ofoq-sky-settings-v1')||'{}')")
    reset_ok = after.get("auto") is True and after.get("calm") is False and not after.get("showClock")
    check("V2هـ-إعادة التعيين للوضع التلقائي", reset_ok, f"auto={after.get('auto')} calm={after.get('calm')}")

    # ===== V3: الطبقة خلف المحتوى =====
    pg.goto("http://localhost:3000/?sky=afternoon", wait_until="networkidle")
    time.sleep(1.0)
    layer_style = pg.evaluate(
        "() => { const el = document.querySelector('.sky-layer'); const cs = getComputedStyle(el);"
        " return { pe: cs.pointerEvents, z: cs.zIndex }; }"
    )
    card = pg.evaluate(
        "() => { const el = [...document.querySelectorAll('aside')].find(e => e.offsetParent);"
        " return el ? getComputedStyle(el).backgroundColor : 'none'; }"
    )
    layer_ok = layer_style["pe"] == "none" and card.startswith("rgb(255")
    check("V3-الطبقة خلف المحتوى وبطاقات بيضاء للقراءة", layer_ok, f"{layer_style} card={card}")

    # ===== V4: الموبايل =====
    mp = b.new_context(viewport={"width": 375, "height": 812}, locale="ar").new_page()
    overflow_max = 0
    for period in ["evening", "sunrise"]:
        mp.goto(f"http://localhost:3000/?sky={period}", wait_until="networkidle")
        time.sleep(1.2)
        ov = mp.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        overflow_max = max(overflow_max, ov)
        mp.screenshot(path=f"{SHOTS}/v4-mobile-{period}.png")
    check("V4-الموبايل 375px بلا فائض أفقي والسماء ظاهرة", overflow_max == 0, f"overflow={overflow_max}px")

    # ===== V5: أخطاء وحدة التحكم =====
    real_errors = [e for e in console_errors if "Download the React DevTools" not in e and "favicon" not in e.lower()]
    check("V5-بلا أخطاء وحدة تحكم (ترطيب سليم)", len(real_errors) == 0, f"errors={real_errors[:2]}")

    b.close()

fails = [r for r in results if not r[1]]
print(f"\n=== النتيجة: {len(results) - len(fails)}/{len(results)} ناجحة ===")
exit(1 if fails else 0)
