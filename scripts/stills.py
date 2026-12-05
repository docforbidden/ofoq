# ============================================================
# لقطات شاشة عالية الجودة (device_scale_factor=2) لكل أقسام التطبيق
# تستخدم في شرائح العرض التقديمي PDF.
# تشغيل: python3 scripts/stills.py
# ============================================================
from playwright.sync_api import sync_playwright
import os, time

OUT = "/home/z/my-project/scripts/video-assets/stills"
os.makedirs(OUT, exist_ok=True)

def nav_click(page, text):
    loc = page.locator("aside button, nav button").filter(has_text=text).first
    loc.click(force=True, timeout=8000)

def any_click(page, text, exact=False):
    loc = page.locator("button, a, [role=\"button\"]").filter(has_text=text)
    if exact:
        loc = loc.filter(has_text=text)
    loc.first.click(force=True, timeout=6000)

def shot(page, name, full=False):
    page.wait_for_timeout(1400)
    page.screenshot(path=f"{OUT}/{name}.png", full_page=full)
    print(f"✓ {name}")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=2)
    page = ctx.new_page()
    page.goto("http://localhost:3000", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2500)

    # 1 الرئيسية
    shot(page, "01-home")
    page.mouse.wheel(0, 500); time.sleep(1.2); shot(page, "01b-home-projects")

    # 2 مكتبة المهارات
    nav_click(page, "مكتبة المهارات")
    shot(page, "02-library")
    page.mouse.wheel(0, 700); time.sleep(1.0)
    page.mouse.wheel(0, 700); time.sleep(1.0); shot(page, "02b-library-domains")

    # 3 مركز التعلم — مسارات
    nav_click(page, "مركز التعلم")
    shot(page, "03-learn-tracks")

    # 4 تفاصيل مسار (نجارة عينة أو مسار مولد)
    opened = False
    for cand in ["النجارة وصناعة الأثاث", "النخارة", "النجارة"]:
        try:
            page.locator("h2, h3, button, a, [role=\"button\"], div.cursor-pointer").filter(has_text=cand).first.click(force=True, timeout=5000)
            shot(page, "04-track-detail")
            opened = True
            break
        except Exception:
            pass
    print("track opened:", opened)

    # 5 الدرس المثري — محاولة الوصول للدرس الجاهز (الشعر أو البرمجة)
    lesson_opened = False
    for cand in ["بدء الدرس", "متابعة الدرس", "استعراض الدرس", "افتح الدرس", "مفهوم الوزن", "ما هي البرمجة"]:
        try:
            page.locator("button, a, [role=\"button\"], div.cursor-pointer").filter(has_text=cand).first.click(force=True, timeout=5000)
            page.wait_for_timeout(2000)
            lesson_opened = True
            print("lesson via:", cand)
            break
        except Exception:
            pass
    shot(page, "05-lesson")
    print("lesson opened:", lesson_opened)

    # تمرير داخل الدرس إن فتح
    if lesson_opened:
        for i, nm in enumerate(["05b-lesson-scroll1", "05c-lesson-scroll2"], 1):
            page.mouse.wheel(0, 600); time.sleep(1.1); shot(page, nm)
        # قسم الفيديوهات — البحث بالنص
        try:
            page.locator("text=الفيديو التعليمي").first.scroll_into_view_if_needed(timeout=4000)
        except Exception:
            page.mouse.wheel(0, 900)
        time.sleep(1.2); shot(page, "06-lesson-videos")
        try:
            page.locator("text=كلمات تخصصية").first.scroll_into_view_if_needed(timeout=3000)
        except Exception:
            pass
        time.sleep(0.8); shot(page, "06b-video-badges")
        # الاختبار
        try:
            page.locator("button, [role=\"tab\"]").filter(has_text="اختبار").first.click(force=True, timeout=4000)
            shot(page, "07-quiz")
        except Exception:
            print("quiz tab not found")

    # 7 المساعد الذكي
    nav_click(page, "المساعد الذكي")
    shot(page, "08-assistant")
    try:
        any_click(page, "فتح المساعد الذكي")
        shot(page, "08b-assistant-open")
    except Exception:
        pass

    # 8 الإنجازات
    nav_click(page, "الإنجازات")
    shot(page, "09-achievements")
    page.mouse.wheel(0, 500); time.sleep(1.0); shot(page, "09b-achievements2")

    # 9 الملف الشخصي
    nav_click(page, "الملف الشخصي")
    shot(page, "10-profile")

    browser.close()
    print("STILLS DONE")
