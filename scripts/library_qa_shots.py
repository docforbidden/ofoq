#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""جولة بصرية على المكتبة: الشبكة الرئيسية + المجالات الثلاثة + بنىها أفق — لالتقاط أي تكرار مرئي."""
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
    dismiss_tour(page=pg)
    time.sleep(1.2)

    # الشبكة الرئيسية للمكتبة
    pg.locator('nav button:has-text("مكتبة المهارات")').first.click()
    time.sleep(1.5)
    pg.screenshot(path=f"{OUT}/grid.png", full_page=True)
    print("grid ✓")

    # مجال تقني
    pg.locator('nav button:has-text("المهارات التقنية")').first.click()
    time.sleep(1.5)
    pg.screenshot(path=f"{OUT}/technical.png", full_page=True)
    print("technical ✓")

    # مجال إبداعي (من القائمة الجانبية الفرعية إن وجدت وإلا فتح عبر الزر)
    try:
        pg.locator('nav button:has-text("مكتبة المهارات")').first.click()
        time.sleep(1.0)
        pg.get_by_text("المهارات الإبداعية والإعلامية", exact=False).first.click()
        time.sleep(1.5)
        pg.screenshot(path=f"{OUT}/creative.png", full_page=True)
        print("creative ✓")
    except Exception as e:
        print("creative skip:", e)

    # بنىها أفق
    pg.locator('nav button:has-text("مكتبة المهارات")').first.click()
    time.sleep(1.0)
    pg.get_by_text("مهارات بنىها أفق", exact=False).first.click()
    time.sleep(1.5)
    pg.screenshot(path=f"{OUT}/generated.png", full_page=True)
    print("generated ✓")

    b.close()
print("done")
