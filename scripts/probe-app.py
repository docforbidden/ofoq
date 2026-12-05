# ============================================================
# استكشاف واجهة تطبيق أفق الحية: بنية التنقل + لقطات تحقق أولية
# يشغّل الخادم الحي على localhost:3000 ويلتقط DOM التنقل ولقطتين.
# ============================================================
from playwright.sync_api import sync_playwright
import json, os

OUT = "/home/z/my-project/scripts/shot-probe"
os.makedirs(OUT, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 720})
    page.goto("http://localhost:3000", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2500)

    # بنية التنقل: الأزرار/الروابط في الشريط الجانبي أو السفلي
    nav_dump = page.evaluate("""() => {
      const items = [];
      document.querySelectorAll('nav button, nav a, aside button, aside a').forEach(el => {
        const t = (el.textContent || '').trim();
        if (t && t.length < 40) items.push({text: t.slice(0, 40), tag: el.tagName});
      });
      return items.slice(0, 40);
    }""")
    print("NAV_ITEMS:", json.dumps(nav_dump, ensure_ascii=False))

    # عناوين رئيسية ظاهرة
    headings = page.evaluate("""() => {
      const out = [];
      document.querySelectorAll('h1, h2, h3').forEach(el => {
        const t = (el.textContent || '').trim();
        if (t) out.push(t.slice(0, 60));
      });
      return out.slice(0, 20);
    }""")
    print("HEADINGS:", json.dumps(headings, ensure_ascii=False))

    page.screenshot(path=f"{OUT}/probe-home.png")
    page.screenshot(path=f"{OUT}/probe-home-full.png", full_page=True)
    print("TITLE:", page.title())
    print("OK probe saved")
    browser.close()
