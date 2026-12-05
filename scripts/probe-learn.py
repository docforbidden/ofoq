# استكشاف مركز التعلم والدروس: ما هو قابل للنقر وما يظهر بعد كل نقرة
from playwright.sync_api import sync_playwright
import json

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 720})
    page.goto("http://localhost:3000", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2000)

    def dump(label, n=25):
        items = page.evaluate("""() => {
          const out = [];
          document.querySelectorAll('button, a, [role="button"], [role="tab"], h2, h3').forEach(el => {
            const t = (el.textContent || '').trim();
            const r = el.getBoundingClientRect();
            if (t && t.length < 70 && r.width > 0 && r.height > 0) out.push(t.slice(0, 70));
          });
          return [...new Set(out)].slice(0, 30);
        }""")
        print(f"--- {label} ---")
        print(json.dumps(items, ensure_ascii=False))

    # 1) مركز التعلم
    page.locator("aside button, nav button").filter(has_text="مركز التعلم").first.click()
    page.wait_for_timeout(1800)
    dump("LEARN CENTER")
    page.screenshot(path="/home/z/my-project/scripts/shot-probe/probe-learn.png")

    # 2) مسارات التعلم
    try:
        page.locator("aside button, nav button").filter(has_text="مسارات التعلم").first.click()
        page.wait_for_timeout(1800)
        dump("TRACKS")
        page.screenshot(path="/home/z/my-project/scripts/shot-probe/probe-tracks.png")
    except Exception as e:
        print("tracks err:", e)

    # 3) محاولة فتح مسار الشعر (الدرس الجاهز فيه)
    for cand in ["الشعر وأوزانه", "الشعر", "الأدب"]:
        try:
            loc = page.locator("button, a, [role=\"button\"]").filter(has_text=cand).first
            if loc.count() > 0:
                loc.click()
                page.wait_for_timeout(1800)
                dump(f"TRACK DETAIL ({cand})")
                page.screenshot(path="/home/z/my-project/scripts/shot-probe/probe-track.png")
                break
        except Exception as e:
            print(cand, "err:", e)

    # 4) فتح الدرس إن وجد زر درس
    for cand in ["مفهوم الوزن", "بدء الدرس", "استعراض", "فتح"]:
        try:
            loc = page.locator("button, a, [role=\"button\"]").filter(has_text=cand).first
            if loc.count() > 0:
                loc.click()
                page.wait_for_timeout(2200)
                dump("LESSON", 35)
                page.screenshot(path="/home/z/my-project/scripts/shot-probe/probe-lesson.png")
                break
        except Exception as e:
            print(cand, "err:", e)

    browser.close()
    print("DONE")
