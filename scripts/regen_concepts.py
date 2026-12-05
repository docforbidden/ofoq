#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إعادة توليد لوحات المفاهيم الثلاث بهوية أفق (OFOQ) الحالية."""
import time
from playwright.sync_api import sync_playwright

OUT = "/home/z/my-project/download/OFOQ-package/ai-concepts"
MARK = "/home/z/my-project/download/OFOQ-package/identity/ofoq-mark.svg"

BOARDS = [
    ("concept-1-horizon-ring.png", "المفهوم 1 — قوس الأفق والنقطة الذهبية", """قوس مفتوح نحو القمة (أفق المعرفة المفتوح) تعلوه نقطة ذهبية (شمس الهدف). ثلاث درجات صاعدة باتجاه القراءة العربية تمثل رحلة اكتساب المهارة: درس، ثم مشروع موثق، ثم إنجاز معتمد. اللون الأساسي كحلي عميق والصاعد تركوازي — ثبات بصري عبر المنصة."""),
    ("concept-2-workshop-geometry.png", "المفهوم 2 — هندسة الورشة والشبكة", """شبكة 2px صارمة تقود كل القياسات: سماكة القوس 26، أنصاف أقطار الدرجات 9، ومسافات متساوية. شبكة الورشة نفسها تحكم بطاقات الواجهة وحدودها الداخلية، فيبقى الإحساس «اليدوي الصناعي» موحداً من الشعار إلى مساحة العمل."""),
    ("concept-3-wordmark.png", "المفهوم 3 — الشعار اللفظي ثنائي اللغة", """«أفق» بخط Cairo عريض بوزن 800، وتحتها OFOQ بمسار أحرف واسع (tracking 0.25em) بلون خافت. التوليفة تسمح بثلاث حبسات: أفقي، مكدس، وعلامة مجردة — جميعها من نفس العلامة الهندسية دون إعادة رسم."""),
]

HTML = """<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<style>
@font-face {{ font-family:"Cairo"; src:url("/home/z/my-project/download/OFOQ-package/fonts/Cairo-VF.ttf") format("truetype"); font-weight:200 1000; }}
@font-face {{ font-family:"IBM Plex Sans Arabic"; src:url("/home/z/my-project/download/OFOQ-package/fonts/IBMPlexSansArabic-Regular.ttf") format("truetype"); font-weight:400; }}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1200px;height:800px;background:#0A1622;color:#fff;font-family:"IBM Plex Sans Arabic",sans-serif;display:flex;align-items:center;justify-content:center}}
.board{{width:1040px;background:#0E2030;border:1px solid rgba(45,212,191,.18);border-radius:20px;padding:56px 64px;display:flex;gap:48px;align-items:center}}
.img{{width:280px;height:280px;flex-shrink:0;background:#fff;border-radius:16px;display:grid;place-items:center}}
.img img{{width:220px;height:220px}}
.txt{{flex:1}}
.kicker{{font-family:"Cairo";font-size:13px;font-weight:700;color:#2DD4BF;letter-spacing:.1em;margin-bottom:10px}}
h1{{font-family:"Cairo";font-size:34px;font-weight:800;line-height:1.35;margin-bottom:18px}}
p{{font-size:15.5px;line-height:2;color:rgba(255,255,255,.72)}}
.foot{{margin-top:26px;font-family:"Cairo";font-size:12px;color:rgba(255,255,255,.4);letter-spacing:.25em;direction:ltr;text-align:left}}
</style></head><body>
<div class="board">
  <div class="img"><img src="file://{mark}"></div>
  <div class="txt">
    <div class="kicker">أفق — OFOQ · لوحات المفاهيم</div>
    <h1>{title}</h1>
    <p>{body}</p>
    <div class="foot">OFOQ · أفق — IDENTITY CONCEPT BOARD</div>
  </div>
</div>
</body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1200, "height": 800}, device_scale_factor=2)
    for fname, title, body in BOARDS:
        html = HTML.format(mark=MARK, title=title, body=body)
        tmp = f"/tmp/{fname}.html"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(html)
        pg.goto(f"file://{tmp}")
        time.sleep(0.8)
        pg.screenshot(path=f"{OUT}/{fname}")
        print("saved", fname)
    b.close()
print("CONCEPTS DONE")
