#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فتح المجالين الإبداعي والرياضي من بطاقات الشبكة مباشرة."""
import time
from playwright.sync_api import sync_playwright

OUT = "/tmp/libqa"
APP = "http://localhost:3000"


def dismiss_tour(page):
    end = time.time() + 8
    while time.time() < end:
        try:
            loc = page.locator('[aria-label="إخفاء المطالبة"]')
            if loc.first.is_visible():
                loc.first.click()
                time.sleep(0.3)
                return
        except Exception:
            pass
        time.sleep(0.4)


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_context(viewport={"width": 1440, "height": 1100}, locale="ar").new_page()
    pg.goto(f"{APP}/?sky=morning", wait_until="networkidle")
    dismiss_tour(pg)
    time.sleep(1.0)
    pg.locator('nav button:has-text("مكتبة المهارات")').first.click()
    time.sleep(1.5)

    # المجال الإبداعي من بطاقة الشبكة
    pg.locator("button.mh-card", has_text="المهارات الإبداعية والإعلامية").first.click()
    time.sleep(1.6)
    pg.screenshot(path=f"{OUT}/creative.png", full_page=True)
    print("creative ✓")

    # المجال الرياضي
    pg.locator('nav button:has-text("مكتبة المهارات")').first.click()
    time.sleep(1.2)
    pg.locator("button.mh-card", has_text="المهارات الرياضية والبدنية").first.click()
    time.sleep(1.6)
    pg.screenshot(path=f"{OUT}/sports.png", full_page=True)
    print("sports ✓")

    b.close()
print("done")
