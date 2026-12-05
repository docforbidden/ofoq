#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""لقطات للفحص البصري النهائي للقائمة والإعدادات."""
import time
from playwright.sync_api import sync_playwright

APP = "http://localhost:3000"
OUT = "/tmp/navshots"

with sync_playwright() as p:
    b = p.chromium.launch()

    def dismiss(pg):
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

    # 1) سطح المكتب: التحميل بلا قوائم مفتوحة
    pg = b.new_context(viewport={"width": 1440, "height": 1000}, locale="ar").new_page()
    pg.goto(APP, wait_until="networkidle")
    dismiss(pg)
    time.sleep(1.0)
    pg.screenshot(path=f"{OUT}/1-desktop-closed.png")

    # 2) سطح المكتب: قسم مكتبة المهارات مفتوح (فرعيات قصيرة)
    pg.locator("button[data-tour='nav-library']").first.click()
    time.sleep(0.6)
    pg.screenshot(path=f"{OUT}/2-desktop-open.png")
    pg.close()

    # 3) الهاتف: الدرج مع قسم مفتوح
    m = b.new_context(viewport={"width": 375, "height": 812}, locale="ar").new_page()
    m.goto(APP, wait_until="networkidle")
    dismiss(m)
    time.sleep(1.0)
    m.locator("nav[aria-label='التنقل السفلي'] button[aria-label='كل الأقسام']").click()
    time.sleep(0.6)
    m.locator("[role='dialog'] button", has_text="التعلم والمشاريع").first.click()
    time.sleep(0.6)
    m.screenshot(path=f"{OUT}/3-mobile-drawer.png")
    m.close()

    # 4) الإعدادات: المظهر والوضع البصري واللغة
    s = b.new_context(viewport={"width": 1440, "height": 1000}, locale="ar").new_page()
    s.goto(APP, wait_until="networkidle")
    dismiss(s)
    time.sleep(1.0)
    s.locator("button[data-tour='nav-settings']").first.click()
    time.sleep(0.8)
    s.screenshot(path=f"{OUT}/4-settings.png")
    s.close()
    b.close()

print("shots done")
