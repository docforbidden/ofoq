#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""لقطات التحقق لثيمات السماء الخمسة — مكتبي وجوال، وتجميعها في لوحتين للمراجعة."""
import time
from playwright.sync_api import sync_playwright
from PIL import Image

TMP = "/tmp/skyshots"
import os
os.makedirs(TMP, exist_ok=True)

THEMES = ["sunrise", "morning", "afternoon", "sunset", "evening"]

with sync_playwright() as p:
    b = p.chromium.launch()
    # مكتبي
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    pg = ctx.new_page()
    for t in THEMES:
        pg.goto(f"http://localhost:3000/?sky={t}")
        pg.wait_for_load_state("networkidle")
        time.sleep(2.2)  # اكتمال التلاشي المتقاطع والوميض
        ds = pg.evaluate("document.documentElement.dataset.sky")
        assert ds == t, f"expected {t} got {ds}"
        pg.screenshot(path=f"{TMP}/desktop-{t}.png")
        print("desktop", t, "data-sky=", ds)
    # جوال — المساء والإشراق
    mctx = b.new_context(viewport={"width": 375, "height": 812}, device_scale_factor=1)
    mp = mctx.new_page()
    for t in ["evening", "sunrise"]:
        mp.goto(f"http://localhost:3000/?sky={t}")
        mp.wait_for_load_state("networkidle")
        time.sleep(2.2)
        mp.screenshot(path=f"{TMP}/mobile-{t}.png")
        print("mobile", t)
    b.close()

# لوحات مجمعة للمراجعة البصرية
def montage(files, out, cols, w=720):
    ims = [Image.open(f) for f in files]
    ims = [im.resize((w, int(im.height * w / im.width))) for im in ims]
    h = ims[0].height
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w + (cols + 1) * 8, rows * h + (rows + 1) * 8), "#222")
    for i, im in enumerate(ims):
        x = 8 + (i % cols) * (w + 8)
        y = 8 + (i // cols) * (h + 8)
        sheet.paste(im, (x, y))
    sheet.save(out, quality=80)
    print("sheet", out, sheet.size)

montage([f"{TMP}/desktop-{t}.png" for t in THEMES], f"{TMP}/sheet-desktop.jpg", cols=2)
montage([f"{TMP}/mobile-evening.png", f"{TMP}/mobile-sunrise.png"], f"{TMP}/sheet-mobile.jpg", cols=2)
print("SHOTS DONE")
