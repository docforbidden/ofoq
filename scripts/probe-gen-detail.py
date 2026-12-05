# فحص DOM لتفاصيل المسار المولد: عناوين المستويات وحالة الأزرار
from playwright.sync_api import sync_playwright
import json, time

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 720})
    page.goto("http://localhost:3000", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2200)
    page.locator("aside button, nav button").filter(has_text="مكتبة المهارات").first.click(force=True)
    time.sleep(1.5)
    page.locator("button").filter(has_text="بنىها أفق").first.click(force=True)
    time.sleep(1.8)
    page.locator("h2, h3, button, a, div.cursor-pointer").filter(has_text="الشعر وأوزانه").first.click(force=True)
    time.sleep(2.0)

    info = page.evaluate("""() => {
      const txt = document.body.innerText.slice(0, 1800);
      const btns = [...document.querySelectorAll('button')].map(b => (b.textContent||'').trim().slice(0,50)).filter(t => t && t.length < 50);
      const hasLock = document.body.innerHTML.includes('lock') || document.body.innerText.includes('مقفل') || document.body.innerText.includes('مغلق');
      return {txt, btns: [...new Set(btns)].slice(0, 25), hasLock};
    }""")
    print("TEXT:", info["txt"][:1200])
    print("BUTTONS:", json.dumps(info["btns"], ensure_ascii=False))
    print("LOCK:", info["hasLock"])
    browser.close()
