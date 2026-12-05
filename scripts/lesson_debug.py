#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تشخيص: فتح لوحة الدرس الجاهزة وطباعة أخطاء الكونسول وبنية DOM"""
import time
from playwright.sync_api import sync_playwright

APP = "http://localhost:3000"

with sync_playwright() as p:
    browser = p.chromium.launch()
    pg = browser.new_page(viewport={"width": 1280, "height": 860})
    errors = []
    pg.on("pageerror", lambda e: errors.append("PAGEERROR: " + str(e)))
    pg.on("console", lambda m: errors.append("CONSOLE-" + m.type + ": " + m.text) if m.type in ("error", "warning") else None)
    pg.goto(APP, wait_until="networkidle")
    pg.wait_for_timeout(1500)

    pg.evaluate("() => window.__ofoqVoice.handle('افتح البرمجة')")
    pg.wait_for_timeout(2200)
    pg.get_by_text("البرمجة وتطوير البرمجيات").first.click()
    pg.wait_for_timeout(900)
    pg.get_by_role("button", name="الدروس").first.click()
    pg.wait_for_timeout(600)
    pg.get_by_role("button", name="افتح الدرس").first.click()
    pg.wait_for_timeout(3000)

    panel = pg.locator('[role="dialog"]').first
    print("dialog visible:", panel.is_visible())
    html = panel.evaluate("el => el.innerHTML")
    print("dialog html length:", len(html))
    for probe in ["مشغل القراءة الصوتية", "هدف الدرس", "اختبار الفهم", "سجل التحقق", "مصادر الدرس", "فيديوهات تعليمية"]:
        print(f"  contains «{probe}»:", probe in html)
    # آخر 800 حرف من اللوحة
    txt = panel.evaluate("el => el.innerText")
    print("---- آخر 600 حرف ----")
    print(txt[-600:])
    print("---- الأخطاء ----")
    for e in errors[:12]:
        print(e[:300])
    browser.close()
