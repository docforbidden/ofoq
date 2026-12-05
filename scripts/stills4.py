# فتح الدرس المثري عبر المسار التخصصي: مكتبة → المهارات التقنية
# → «البرمجة وتطوير البرمجي» → «افتح الدرس» حتى شارة «درجة الملاءمة»
# → لقطات المحتوى والفيديوهات والاختبار، ثم الملف الشخصي.
from playwright.sync_api import sync_playwright
import os, time

OUT = "/home/z/my-project/scripts/video-assets/stills"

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
    page.locator("button").filter(has_text="المهارات التقنية").first.click(force=True)
    time.sleep(1.8)
    shot("15-technical-domain")

    # فتح مسار البرمجة التخصصي
    opened = False
    for cand in ["البرمجة وتطوير البرمجي", "البرمجة وتطوير البرمجيات", "البرمجة"]:
        try:
            page.locator("h2, h3, button, a, div.cursor-pointer").filter(has_text=cand).first.click(force=True, timeout=4000)
            time.sleep(2.0)
            opened = True
            print("spec via:", cand)
            break
        except Exception:
            pass
    shot("15b-spec-detail")
    print("spec opened:", opened)

    # تمرير لقسم الدروس + توسيع المستويات
    for _ in range(5):
        page.mouse.wheel(0, 700); time.sleep(0.4)
    try:
        lvls = page.locator("button").filter(has_text="المستوى")
        for i in range(min(lvls.count(), 4)):
            lvls.nth(i).click(force=True, timeout=2500)
            time.sleep(0.5)
    except Exception as e:
        print("expand err:", str(e)[:60])

    btns = page.locator("button").filter(has_text="افتح الدرس")
    n = min(btns.count(), 8)
    print("lesson buttons:", n)
    found = False
    for i in range(n):
        try:
            btns.nth(i).click(force=True, timeout=4000)
            time.sleep(2.4)
            has_sem = page.evaluate("() => document.body.innerText.includes('درجة الملاءمة')")
            print(f"try{i}: semantic={has_sem}")
            if has_sem:
                found = True
                shot("12-lesson-open", delay=0.5)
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
                break
            try:
                page.locator("button[aria-label=\"إغلاق الدرس\"]").first.click(force=True, timeout=2500)
                time.sleep(0.9)
            except Exception:
                pass
        except Exception as e:
            print("btn", i, "err:", str(e)[:70])
            try:
                page.locator("button[aria-label=\"إغلاق الدرس\"]").first.click(force=True, timeout=2000)
            except Exception:
                pass
    print("ENRICHED FOUND:", found)

    try:
        page.locator("button").filter(has_text="الملف الشخصي").first.click(force=True, timeout=6000)
        shot("10-profile")
    except Exception as e:
        print("profile err:", str(e)[:90])

    browser.close()
    print("DONE")
