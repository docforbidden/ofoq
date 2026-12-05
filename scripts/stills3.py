# فتح الدرس المثري من المسار المولد «الشعر وأوزانه»: تمرير + توسيع المستويات
# + تجربة كل درس حتى ظهور شارة «درجة الملاءمة» (الفيديوهات المثريّة)،
# ثم لقطات المحتوى والفيديوهات والاختبار + الملف الشخصي.
from playwright.sync_api import sync_playwright
import os, time

OUT = "/home/z/my-project/scripts/video-assets/stills"
os.makedirs(OUT, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=2)
    page = ctx.new_page()
    page.goto("http://localhost:3000", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2200)

    def shot(name, delay=1.3, full=False):
        page.wait_for_timeout(delay * 1000)
        page.screenshot(path=f"{OUT}/{name}.png", full_page=full)
        print("✓", name)

    page.locator("aside button, nav button").filter(has_text="مكتبة المهارات").first.click(force=True)
    time.sleep(1.4)
    page.locator("button").filter(has_text="بنىها أفق").first.click(force=True)
    time.sleep(1.7)
    page.locator("h2, h3, button, a, div.cursor-pointer").filter(has_text="الشعر وأوزانه").first.click(force=True)
    time.sleep(2.0)

    # تمرير لمنطقة المستويات ثم توسيع كل كتل المستويات
    for _ in range(6):
        page.mouse.wheel(0, 700)
        time.sleep(0.5)
    time.sleep(1.0)

    lvl_btns = page.locator("button").filter(has_text="المستوى")
    cnt = min(lvl_btns.count(), 6)
    print("level buttons:", cnt)
    for i in range(cnt):
        try:
            lvl_btns.nth(i).click(force=True, timeout=3000)
            time.sleep(0.7)
            print(f"expanded level {i}: {(lvl_btns.nth(i).text_content() or '').strip()[:40]}")
        except Exception as e:
            print("lvl", i, "err:", str(e)[:60])

    btns = page.locator("button").filter(has_text="افتح الدرس الكامل")
    n = min(btns.count(), 10)
    print("lesson buttons:", n)

    found = False
    for i in range(n):
        try:
            btns.nth(i).click(force=True, timeout=4000)
            time.sleep(2.4)
            has_semantic = page.evaluate("() => document.body.innerText.includes('درجة الملاءمة')")
            title = page.evaluate("() => (document.querySelector('h1, h2')?.textContent || '').trim().slice(0, 60)")
            print(f"try{i}: semantic={has_semantic} title={title}")
            if has_semantic:
                found = True
                shot("12-lesson-open")
                page.mouse.wheel(0, 650); time.sleep(1.0); shot("12b-lesson-body")
                page.mouse.wheel(0, 650); time.sleep(1.0); shot("12c-lesson-more")
                try:
                    page.locator("text=الفيديو التعليمي").first.scroll_into_view_if_needed(timeout=4000)
                except Exception:
                    page.mouse.wheel(0, 1100)
                time.sleep(1.3); shot("13-lesson-videos")
                try:
                    page.locator("text=كلمة معنوية").first.scroll_into_view_if_needed(timeout=3000)
                    time.sleep(0.6); shot("13b-video-badges")
                except Exception:
                    pass
                try:
                    page.locator("button, [role=\"tab\"]").filter(has_text="اختبار").first.click(force=True, timeout=3500)
                    shot("14-quiz")
                except Exception:
                    print("quiz not found")
            try:
                page.locator("button[aria-label=\"إغلاق الدرس\"]").first.click(force=True, timeout=3000)
                time.sleep(1.0)
            except Exception:
                pass
            if found:
                break
        except Exception as e:
            print("btn", i, "err:", str(e)[:70])
            try:
                page.locator("button[aria-label=\"إغلاق الدرس\"]").first.click(force=True, timeout=2000)
            except Exception:
                pass

    print("ENRICHED FOUND:", found)

    # الملف الشخصي
    try:
        page.locator("button").filter(has_text="الملف الشخصي").first.click(force=True, timeout=6000)
        shot("10-profile")
    except Exception as e:
        print("profile err:", str(e)[:90])

    browser.close()
    print("DONE")
