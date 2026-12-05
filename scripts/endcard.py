# بطاقة ختام الفيديو: HTML بأسلوب غلاف العرض ← لقطة 1280×720
from playwright.sync_api import sync_playwright
import os

OUT = "/home/z/my-project/scripts/video-assets"
os.makedirs(OUT, exist_ok=True)

HTML = """<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@700;900&family=Noto+Sans+Arabic:wght@300;400;700&display=swap" rel="stylesheet">
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; width: 1280px; height: 720px; background: #0a1628; }
  .frame { position: absolute; top: 80px; bottom: 80px; right: 60px; left: 60px; border: 2px solid #4da8da; border-radius: 2px; }
  .glow1 { position: absolute; top: 0; right: 0; width: 55%; height: 45%; background: radial-gradient(ellipse at top right, rgba(77,168,218,0.09), rgba(77,168,218,0)); }
  .glow2 { position: absolute; bottom: 0; left: 0; width: 55%; height: 45%; background: radial-gradient(ellipse at bottom left, rgba(77,168,218,0.08), rgba(77,168,218,0)); }
  .kick { position: absolute; top: 130px; right: 110px; font-size: 14px; letter-spacing: 6px; color: #4da8da; font-weight: 300; font-family: 'Noto Sans Arabic', sans-serif; }
  .hero { position: absolute; top: 195px; right: 110px; font-family: 'Noto Kufi Arabic', sans-serif; font-weight: 900; font-size: 100px; color: #e8f0f8; text-shadow: 0 0 36px rgba(77,168,218,0.4); line-height: 1.1; }
  .tag { position: absolute; top: 350px; right: 110px; font-size: 30px; font-weight: 700; color: #4da8da; font-family: 'Noto Kufi Arabic', sans-serif; }
  .sum { position: absolute; top: 440px; right: 110px; max-width: 700px; font-size: 17px; line-height: 1.9; color: #7a9bb8; font-family: 'Noto Sans Arabic', sans-serif; }
  .org { position: absolute; top: 545px; right: 110px; font-size: 21px; font-weight: 700; color: #e8f0f8; font-family: 'Noto Sans Arabic', sans-serif; white-space: nowrap; }
  .org span { color: #4da8da; }
  .date { position: absolute; bottom: 108px; right: 110px; font-size: 13px; letter-spacing: 3px; color: #7a9bb8; font-family: 'Noto Sans Arabic', sans-serif; }
</style></head><body>
  <div class="glow1"></div><div class="glow2"></div><div class="frame"></div>
  <div class="kick">شكراً لمشاهدتكم · THANK YOU</div>
  <div class="hero">أُفق</div>
  <div class="tag">من المعرفة إلى المهارة، ومن المهارة إلى الإنجاز</div>
  <div class="sum">مشروع تطبيق «أفق» التعليمي — التصميم والتطوير والتحسين والاختبار، وإنتاج مواد العرض والفيديو التوضيحي.</div>
  <div class="org">إعداد وتقديم: <span>شمعة محمد علي ناصر</span></div>
  <div class="date">ديسمبر 2026 · OFOQ</div>
</body></html>"""

p_html = f"{OUT}/endcard.html"
open(p_html, "w", encoding="utf-8").write(HTML)

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 720})
    pg.goto(f"file://{p_html}", wait_until="networkidle")
    pg.wait_for_timeout(1200)
    pg.screenshot(path=f"{OUT}/endcard.png")
    b.close()
print("endcard OK")
