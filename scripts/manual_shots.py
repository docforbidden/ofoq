#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""لقطات نظيفة لكتيب استخدام أُفُق — سطح مكتب + موبايل، بجولة توجيهية مخفاة وحالة أول استخدام."""
import time
from playwright.sync_api import sync_playwright

OUT = "/home/z/my-project/download/OFOQ-package/manual/assets"
APP = "http://localhost:3000"


def dismiss_tour(page):
    end = time.time() + 9
    while time.time() < end:
        try:
            loc = page.locator('[aria-label="إخفاء المطالبة"]')
            if loc.first.is_visible():
                loc.first.click()
                time.sleep(0.4)
                return
        except Exception:
            pass
        time.sleep(0.5)


def shot(page, name):
    dismiss_tour(page)
    time.sleep(1.4)
    page.screenshot(path=f"{OUT}/{name}.png")
    print("shot:", name)


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="ar", device_scale_factor=2)
    pg = ctx.new_page()

    # 1) الرئيسية — ثيم الصباح
    pg.goto(f"{APP}/?sky=morning", wait_until="networkidle")
    pg.evaluate("() => localStorage.clear()")
    pg.reload(wait_until="networkidle")
    shot(pg, "m1-home")

    # 2) مكتبة المهارات
    pg.locator('nav button:has-text("مكتبة المهارات")').first.click()
    shot(pg, "m2-library")

    # 3) معالج إنشاء مشروع
    pg.locator('nav button:has-text("مشاريعي")').first.click()
    pg.locator('nav button:has-text("إنشاء مشروع جديد")').first.click()
    shot(pg, "m3-create")

    # 4) مركز التعلم — مسارات التعلم
    pg.locator('nav button:has-text("مركز التعلم")').first.click()
    shot(pg, "m4-learn")

    # 5) الإعدادات — قسم السماء والثيمات
    pg.locator('nav button:has-text("الإعدادات")').first.click()
    time.sleep(1.0)
    loc = pg.locator('button[aria-label="الوضع الهادئ"]')
    if not loc.first.is_visible():
        pg.locator("text=السماء والثيمات").first.scroll_into_view_if_needed()
    shot(pg, "m5-settings-sky")

    # إغلاق نافذة الإعدادات قبل التنقل
    pg.keyboard.press("Escape")
    time.sleep(0.6)
    try:
        pg.locator('[role="dialog"][aria-label="الإعدادات"] button').first.click(timeout=2000)
        time.sleep(0.5)
    except Exception:
        pass

    # 6) المساعد الذكي
    pg.locator('nav button:has-text("المساعد الذكي")').first.click()
    shot(pg, "m6-assistant")

    # 7) الرئيسية بثيم المساء والليل
    pg.goto(f"{APP}/?sky=evening", wait_until="networkidle")
    shot(pg, "m7-evening")

    # 8) موبايل — الرئيسية
    mp = b.new_context(viewport={"width": 375, "height": 812}, locale="ar", device_scale_factor=2).new_page()
    mp.goto(f"{APP}/?sky=morning", wait_until="networkidle")
    shot(mp, "m8-mobile")

    b.close()
print("done")
