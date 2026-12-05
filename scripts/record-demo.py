# ============================================================
# تسجيل فيديو توضيحي لاستخدام التطبيق — Playwright screen recording
# 9 مشاهد متسلسلة على التطبيق الحي، إيقاع كل مشهد = مدة فقرة السرد + 4s.
# يخرج: webm تسجيل + scenes.json (بداية كل مشهد) لمونتاج الصوت.
# تشغيل: python3 scripts/record-demo.py
# ============================================================
from playwright.sync_api import sync_playwright
import json, os, time

OUT = "/home/z/my-project/scripts/video-assets"
os.makedirs(OUT, exist_ok=True)

DUR = json.load(open(f"{OUT}/narration/durations.json", encoding="utf-8"))["segments"]
def seg(i):
    return DUR[f"seg{i}"]["dur"]

# مدة كل مشهد = السرد + مخزن انتقال
SCENE_WAIT = [seg(f"{i}") + 4.0 for i in range(1, 10)]
print("scene waits:", [round(w, 1) for w in SCENE_WAIT], "total:", round(sum(SCENE_WAIT), 1))

def js_click(page, text):
    """نقرة JavaScript دائماً تعمل — تتجاوز حجب الطبقات"""
    ok = page.evaluate("""(txt) => {
      const els = [...document.querySelectorAll('button, a, [role="button"]')];
      const el = els.find(b => (b.textContent || '').includes(txt));
      if (el) { el.click(); return true; }
      return false;
    }""", text)
    if not ok:
        raise RuntimeError(f"js_click no match: {text}")
    return ok

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(
        viewport={"width": 1280, "height": 720},
        record_video_dir=f"{OUT}/recording",
        record_video_size={"width": 1280, "height": 720},
    )
    page = ctx.new_page()
    t0 = time.monotonic()
    scenes = []

    def scene(i, name):
        scenes.append({"scene": i, "name": name, "start": round(time.monotonic() - t0, 2)})

    def hold(i, actions=None):
        """انتظار مدة المشهد مع تمرير ناعم لحيوية الإطار"""
        remain = SCENE_WAIT[i - 1]
        steps = max(4, int(remain / 2.5))
        for s in range(steps):
            if actions and s == 1 and actions:
                actions()
            page.wait_for_timeout(int(remain * 1000 / steps))
            if s % 3 == 1:
                page.mouse.wheel(0, 260)
            elif s % 3 == 2:
                page.mouse.wheel(0, -180)

    # S1 — الرئيسية
    page.goto("http://localhost:3000", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2000)
    scene(1, "home")
    hold(1)

    # S2 — مكتبة المهارات
    js_click(page, "مكتبة المهارات")
    page.wait_for_timeout(1600)
    scene(2, "library")
    hold(2)

    # S3 — مركز التعلم (مسارات التعلم)
    js_click(page, "مركز التعلم")
    page.wait_for_timeout(1600)
    scene(3, "learn")
    hold(3)

    # S4 — الدرس المثري: المهارات التقنية → البرمجة → تبويب الدروس → فتح الدرس
    js_click(page, "مكتبة المهارات")
    page.wait_for_timeout(1400)
    js_click(page, "المهارات التقنية")
    page.wait_for_timeout(1600)
    try:
        page.locator("h2, h3, button, a, div.cursor-pointer").filter(has_text="البرمجة وتطوير البرمجي").first.click(force=True, timeout=5000)
    except Exception:
        js_click(page, "البرمجة")
    page.wait_for_timeout(1800)
    try:
        page.locator("button[aria-pressed]").filter(has_text="الدروس").first.click(force=True, timeout=5000)
    except Exception:
        js_click(page, "الدروس")
    page.wait_for_timeout(1500)
    try:
        page.locator("button").filter(has_text="افتح الدرس").first.click(force=True, timeout=5000)
    except Exception:
        js_click(page, "افتح الدرس")
    page.wait_for_timeout(2200)
    scene(4, "lesson")
    hold(4)

    # S5 — قسم الفيديوهات بالتحقق الدلالي (تمرير بطيء حتى الشارات)
    try:
        page.locator("text=الفيديو التعليمي").first.scroll_into_view_if_needed(timeout=6000)
    except Exception:
        pass
    scene(5, "videos")
    # تمرير بطيء متدرج داخل قسم الفيديو
    for _ in range(int(SCENE_WAIT[4] / 3)):
        page.mouse.wheel(0, 200)
        page.wait_for_timeout(3000)

    # S6 — الاختبار داخل الدرس
    try:
        page.locator("button, [role=\"tab\"]").filter(has_text="اختبار").first.click(force=True, timeout=4000)
    except Exception:
        js_click(page, "اختبار")
    page.wait_for_timeout(1500)
    scene(6, "quiz")
    hold(6)
    try:
        page.locator("button[aria-label=\"إغلاق الدرس\"]").first.click(force=True, timeout=3000)
        page.wait_for_timeout(800)
    except Exception:
        pass

    # S7 — المساعد الذكي
    js_click(page, "المساعد الذكي")
    page.wait_for_timeout(1600)
    try:
        js_click(page, "فتح المساعد الذكي")
        page.wait_for_timeout(1500)
    except Exception:
        pass
    scene(7, "assistant")
    hold(7)

    # S8 — الإنجازات
    js_click(page, "الإنجازات")
    page.wait_for_timeout(1600)
    scene(8, "achievements")
    hold(8)

    # S9 — الملف الشخصي ثم الختام
    js_click(page, "ملفي الشخصي")
    page.wait_for_timeout(1600)
    scene(9, "profile")
    hold(9)

    video = page.video
    ctx.close()
    path = video.path()
    browser.close()

    with open(f"{OUT}/scenes.json", "w", encoding="utf-8") as f:
        json.dump({"scenes": scenes, "scene_waits": SCENE_WAIT, "video": path}, f, ensure_ascii=False, indent=2)
    print("VIDEO:", path)
    print("SCENES:", json.dumps(scenes, ensure_ascii=False))
    print("RECORDER DONE —", round(time.monotonic() - t0, 1), "s")
