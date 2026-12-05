# استكمال اللقطات: فتح الدرس المثري من «بنىها أفق» + الملف الشخصي
# يفتح دروس المسارات المولدة تباعاً حتى يجد الدرس المثري بالفيديوهات
# (نص التحقق الدلالي ظاهر) ثم يلتقط محتواه وفيديوهاته واختباره.
from playwright.sync_api import sync_playwright
import os, time

OUT = "/home/z/my-project/scripts/video-assets/stills"
os.makedirs(OUT, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=2)
    page = ctx.new_page()
    page.goto("http://localhost:3000", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2500)

    def shot(name, full=False, delay=1.4):
        page.wait_for_timeout(delay * 1000)
        page.screenshot(path=f"{OUT}/{name}.png", full_page=full)
        print("✓", name)

    # مكتبة المهارات → بنىها أفق
    page.locator("aside button, nav button").filter(has_text="مكتبة المهارات").first.click(force=True)
    time.sleep(1.5)
    page.locator("button").filter(has_text="بنىها أفق").first.click(force=True)
    time.sleep(1.8)
    shot("11-generated-tracks")

    # فتح أول مسار مولد (الشعر وأوزانه أو ما يشبهه)
    opened_skill = False
    for cand in ["الشعر وأوزانه", "الشعر", "البرمجة"]:
        try:
            page.locator("h2, h3, button, a, div.cursor-pointer").filter(has_text=cand).first.click(force=True, timeout=4000)
            time.sleep(1.8)
            opened_skill = True
            print("skill via:", cand)
            break
        except Exception as e:
            print(cand, "not found")
    shot("11b-generated-detail")

    # فتح جميع كتل المستويات ثم كل درس حتى العثور على الدرس المثري
    try:
        expanders = page.locator("generated-detail button:has(svg), button:has(span.text-right)").count()
    except Exception:
        expanders = 0
    # توسيع المستويات: الأزرار الأولى داخل كل LevelBlock — نجرب نصياً
    try:
        btns = page.locator("button").filter(has_text="المستوى")
        for i in range(min(btns.count(), 5)):
            btns.nth(i).click(force=True, timeout=3000)
            time.sleep(0.6)
    except Exception as e:
        print("expand err:", e)

    open_btns = page.locator("button").filter(has_text="افتح الدرس الكامل")
    n = min(open_btns.count(), 8)
    print("lesson buttons:", n)
    found = False
    for i in range(n):
        try:
            open_btns.nth(i).click(force=True, timeout=4000)
            time.sleep(2.2)
            txt = page.evaluate("() => document.body.innerText.includes('التحقق الدلالي')")
            shot(f"12-lesson-try{i}", delay=0.4)
            if txt:
                print(f"ENRICHED LESSON FOUND at button {i}")
                # تمرير على المحتوى
                page.mouse.wheel(0, 700); time.sleep(1.0); shot("12b-lesson-body")
                page.mouse.wheel(0, 700); time.sleep(1.0); shot("12c-lesson-more")
                # قسم الفيديو
                try:
                    page.locator("text=الفيديو التعليمي").first.scroll_into_view_if_needed(timeout=4000)
                except Exception:
                    page.mouse.wheel(0, 1000)
                time.sleep(1.3); shot("13-lesson-videos")
                try:
                    page.locator("text=كلمة معنوية").first.scroll_into_view_if_needed(timeout=3000)
                    time.sleep(0.6); shot("13b-video-badges")
                except Exception:
                    pass
                # تبويب الاختبار إن وجد
                try:
                    page.locator("button, [role=\"tab\"]").filter(has_text="اختبار").first.click(force=True, timeout=3500)
                    shot("14-quiz")
                except Exception:
                    print("quiz not found")
                found = True
            # إغلاق اللوحة
            try:
                page.locator("button[aria-label=\"إغلاق الدرس\"]").first.click(force=True, timeout=3000)
                time.sleep(1.0)
            except Exception:
                pass
            if found:
                break
        except Exception as e:
            print("btn", i, "err:", str(e)[:80])
            try:
                page.locator("button[aria-label=\"إغلاق الدرس\"]").first.click(force=True, timeout=2000)
                time.sleep(0.8)
            except Exception:
                pass
    print("enriched found:", found)

    # الملف الشخصي
    try:
        page.locator("button").filter(has_text="الملف الشخصي").first.click(force=True, timeout=6000)
        shot("10-profile")
    except Exception as e:
        print("profile err:", str(e)[:100])

    browser.close()
    print("DONE")
