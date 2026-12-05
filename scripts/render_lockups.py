#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render OFOQ lockups + mark PNGs via Playwright"""
import re, os
from playwright.sync_api import sync_playwright

IDENT = "/home/z/my-project/download/OFOQ-package/identity"
SRC_HTML = "/home/z/my-project/scripts/logo_lockups.html"

mark_light = open(f"{IDENT}/ofoq-mark.svg", encoding="utf-8").read().replace(
    'width="240" height="240"', 'class="mark"')
mark_dark = open(f"{IDENT}/ofoq-mark-dark.svg", encoding="utf-8").read().replace(
    'width="240" height="240"', 'class="mark"')

html = open(SRC_HTML, encoding="utf-8").read()
# replace each inline <svg class="mark" ...>...</svg> with the canonical file content (light/dark per lockup)
blocks = re.findall(r'<div class="lockup ([^"]+)" id="([^"]+)">(.*?)</div>\n</div>', html, re.S)
count = 0
def repl_dark(m):
    global count
    inner = m.group(0)
    if "dark" in m.group(1):
        inner = re.sub(r'<svg class="mark".*?</svg>', mark_dark, inner, flags=re.S)
    else:
        inner = re.sub(r'<svg class="mark".*?</svg>', mark_light, inner, flags=re.S)
    count += 1
    return inner
html = re.sub(r'<div class="lockup ([^"]+)" id="([^"]+)">.*?</div>\s*</div>', lambda m: m.group(0), html, flags=re.S)

# simpler robust approach: replace ALL light svg blocks then ALL dark blocks by section split
parts = html.split('<div class="lockup ')
out_parts = [parts[0]]
for p in parts[1:]:
    if p.startswith('stacked dark') or p.startswith('horizontal dark'):
        p = re.sub(r'<svg class="mark".*?</svg>', mark_dark, p, count=1, flags=re.S)
    else:
        p = re.sub(r'<svg class="mark".*?</svg>', mark_light, p, count=1, flags=re.S)
    out_parts.append(p)
html = '<div class="lockup '.join(out_parts)

tmp = "/tmp/lockups.html"
open(tmp, "w", encoding="utf-8").write(html)

jobs = {
    "lp-stacked-light":  f"{IDENT}/logo-lockup-stacked-light.png",
    "lp-h-light":        f"{IDENT}/logo-lockup-horizontal-light.png",
    "lp-stacked-dark":   f"{IDENT}/logo-lockup-stacked-dark.png",
    "lp-h-dark":         f"{IDENT}/logo-lockup-horizontal-dark.png",
}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width":1280,"height":900}, device_scale_factor=2)
    pg.goto(f"file://{tmp}")
    pg.wait_for_timeout(600)  # font load
    for lid, path in jobs.items():
        el = pg.locator(f"#{lid}")
        el.screenshot(path=path)
        print("shot", path)
    # mark renders at multiple sizes, transparent background
    small = f"""<html><body style="margin:0;background:transparent">
      <div id="m512" style="width:512px;height:512px">{mark_light}</div></body></html>"""
    open("/tmp/mark512.html","w").write(small)
    pg2 = b.new_page(viewport={"width":520,"height":520})
    pg2.goto("file:///tmp/mark512.html")
    pg2.locator("#m512").screenshot(path=f"{IDENT}/logo-mark-512.png", omit_background=True)
    print("shot mark512")
    b.close()
print("ALL DONE")
