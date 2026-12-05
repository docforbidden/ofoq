#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""لقطات الفحص البصري للبنية الجديدة: 8 أقسام + لوحة الصوت + نافذة البناء."""
import os
import time
from playwright.sync_api import sync_playwright

APP = "http://localhost:3000"
OUT = "/tmp/navshots"

# تصفير المكتبة ليظهر «غير موجودة» في لقطة نافذة البناء
STORE = "/home/z/my-project/.data/generated-skills.json"
if os.path.exists(STORE):
    os.remove(STORE)

with sync_playwright() as p:
    b = p.chromium.launch()

    def setup(pg):
        pg.goto(APP, wait_until="networkidle")
        try:
            pg.locator('[aria-label="إخفاء المطالبة"]').first.click(timeout=4000)
        except Exception:
            pass
        time.sleep(1.0)

    # 1) سطح المكتب: 8 أقسام مغلقة
    pg = b.new_context(viewport={"width": 1440, "height": 1000}, locale="ar").new_page()
    setup(pg)
    pg.screenshot(path=f"{OUT}/n1-desktop-8.png")

    # 2) مكتبة المهارات مفتوحة: المجالات التسعة
    pg.locator("button[data-tour='nav-library']").first.click()
    time.sleep(0.6)
    pg.screenshot(path=f"{OUT}/n2-library-9.png")
    pg.close()

    # 3) لوحة الصوت مفتوحة على سطح المكتب
    v = b.new_context(viewport={"width": 1440, "height": 1000}, locale="ar").new_page()
    setup(v)
    v.locator('[data-tour="voice-mic"]').first.click()
    time.sleep(1.0)
    v.locator('[aria-label="اكتب أمر التنقل نصاً"]').or_(v.locator("text=أو اكتب الأمر نصاً")).first.click() if not v.locator('[aria-label="اكتب أمر التنقل نصاً"]').first.is_visible() else None
    v.screenshot(path=f"{OUT}/n3-voice-panel.png")
    v.close()

    # 4) نافذة بناء المهارة غير الموجودة
    m = b.new_context(viewport={"width": 1440, "height": 1000}, locale="ar").new_page()
    setup(m)
    m.locator('[data-tour="voice-mic"]').first.click()
    time.sleep(1.0)
    if not m.locator('[aria-label="اكتب أمر التنقل نصاً"]').first.is_visible():
        m.locator("text=أو اكتب الأمر نصاً").first.click()
    m.locator('[aria-label="اكتب أمر التنقل نصاً"]').fill("أريد تعلم صناعة الشموع")
    m.locator("button", has_text="تنفيذ").first.click()
    time.sleep(2.0)
    m.screenshot(path=f"{OUT}/n4-builder-modal.png")
    m.close()
    b.close()

print("done")
