#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تشخيص درج الهاتف: ماذا يظهر بعد توسيع قسم الإنجازات؟"""
import time
import sys

sys.path.insert(0, "/home/z/my-project/scripts")
from voice_accept import dismiss_tour, body_has  # noqa: E402

from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as p:
    b = p.chromium.launch()
    mp = b.new_context(viewport={"width": 375, "height": 812}, locale="ar", is_mobile=True, has_touch=True).new_page()
    mp.goto("http://localhost:3000/", wait_until="networkidle")
    time.sleep(1.5)
    dismiss_tour(mp)

    mp.locator('nav[aria-label="التنقل السفلي"] >> text=الأقسام').click()
    time.sleep(0.7)
    print("drawer open:", body_has(mp, "الأقسام الثمانية"))

    # عناصر القسم قبل التوسيع
    before = mp.locator('[role=dialog] button').all_inner_texts()
    print("buttons before:", [x.strip() for x in before if x.strip()][:16])

    mp.locator('[role=dialog] button:has-text("الإنجازات")').first.click()
    time.sleep(0.9)

    after = mp.locator('[role=dialog] button').all_inner_texts()
    print("buttons after:", [x.strip() for x in after if x.strip()][:24])
    print("جواز مرئي:", body_has(mp, "جواز مهاراتي"))

    # حالة openSection عبر تسلسل aria-expanded
    expanded = mp.locator('[role=dialog] button[aria-expanded="true"]').all_inner_texts()
    print("expanded sections:", [x.strip() for x in expanded])

    b.close()
