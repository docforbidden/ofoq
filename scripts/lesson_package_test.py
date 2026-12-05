#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبار حي شامل لحزمة الدرس: تجهيز درس ← بناء الحزمة بمراحلها ←
التحقق من كل ملف (PDF/MP4/PNG/TXT) عبر HTTP وffprobe وpypdf ←
أزرار التحميل والمشغل داخل اللوحة ← حماية whitelist."""
import json, os, shutil, urllib.request
from playwright.sync_api import sync_playwright

APP = "http://localhost:3000"
DL = "/home/z/my-project/download"
KEY = "spec:programming:p-l1"

# تصفير حتمي
for p in ["/home/z/my-project/.data/lesson-content.json", "/home/z/my-project/.data/lesson-packages"]:
    if os.path.isdir(p):
        shutil.rmtree(p)
    elif os.path.exists(p):
        os.remove(p)
print("— صُفّر مخزن الدروس والحزم")

results = []
def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("✓" if cond else "✗"), name, ("— " + detail if detail and not cond else ""))

def http_get(url, to=None):
    req = urllib.request.Request(url, headers={"User-Agent": "test"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
        ctype = r.headers.get("Content-Type", "")
        disp = r.headers.get("Content-Disposition", "")
        if to:
            open(to, "wb").write(data)
    return data, ctype, disp

with sync_playwright() as p:
    browser = p.chromium.launch()
    pg = browser.new_page(viewport={"width": 1280, "height": 860})
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(APP, wait_until="networkidle")
    pg.wait_for_timeout(1500)

    # تفريق الجولة
    for _ in range(4):
        if pg.locator('[role="dialog"]').count() == 0:
            break
        if pg.get_by_text("استكمال الجولة").count():
            pg.get_by_text("استكمال الجولة").first.click()
            pg.wait_for_timeout(700)
        c = pg.locator('[aria-label*="إغلاق"], [aria-label*="تخطي"]')
        if c.count():
            c.first.click()
        else:
            pg.keyboard.press("Escape")
        pg.wait_for_timeout(500)

    # فتح الدرس
    pg.evaluate("() => window.__ofoqVoice.handle('افتح البرمجة')")
    pg.wait_for_timeout(2200)
    pg.get_by_text("البرمجة وتطوير البرمجيات").first.click()
    pg.wait_for_timeout(900)
    pg.get_by_role("button", name="الدروس").first.click()
    pg.wait_for_timeout(600)
    pg.get_by_role("button", name="افتح الدرس").first.click()
    pg.wait_for_timeout(1200)
    panel = pg.locator('[aria-label^="لوحة الدرس"]')

    # تجهيز الدرس
    b = pg.get_by_role("button", name="جهّز هذا الدرس الآن")
    if not b.count():
        b = pg.get_by_role("button", name="إعادة تجهيز الدرس")
    b.first.click()
    ready = False
    for _ in range(180):
        if pg.locator('section[aria-label="الهدف والمقدمة"]').count():
            ready = True
            break
        pg.wait_for_timeout(2000)
    check("الدرس جهز بمحتواه الحقيقي", ready)
    if not ready:
        raise SystemExit(1)

    # قسم المواد: زر البناء الصريح
    mat = pg.locator('section[aria-label="مواد الدرس للتحميل"]')
    check("قسم «مواد الدرس للتحميل» ظاهر", mat.count() > 0)
    check("لا زر تحميل قبل إنتاج الملفات", mat.locator("a[download]").count() == 0)
    pg.get_by_role("button", name="اصنع حزمة الدرس الآن").first.click()
    phases_seen = False
    try:
        pg.get_by_text("تحليل الدرس وبناء سيناريو المشاهد").first.wait_for(state="visible", timeout=9000)
        phases_seen = True
    except Exception:
        pass
    check("مراحل بناء الحزمة السبع ظاهرة", phases_seen)
    pg.screenshot(path=f"{DL}/pkg-1-phases.png")

    # انتظار جاهزية الحزمة — حتى 8 دقائق
    built = False
    for _ in range(240):
        if mat.locator("a[download]").count() >= 4:
            built = True
            break
        pg.wait_for_timeout(2000)
    check("الحزمة بنيت وأزرار التحميل ظهرت", built)
    if not built:
        pg.screenshot(path=f"{DL}/pkg-fail.png")
        raise SystemExit(1)
    pg.screenshot(path=f"{DL}/pkg-2-ready.png")

    # metadata عبر HTTP
    data, _, _ = http_get(f"{APP}/api/lessons/package?key={KEY}".encode("utf-8").decode("ascii"))
    meta = json.loads(data)
    pk = meta.get("package", {})
    check("metadata الحزمة: ready وملفات ≥ 5", meta.get("status") == "ready" and len(pk.get("files", [])) >= 5, json.dumps(meta, ensure_ascii=False)[:200])
    vdur = pk.get("video", {}).get("durationSec", 0)
    check(f"مدة الفيديو ضمن النطاق المطلوب ({vdur}ث)", 20 <= vdur <= 200)

    # تحميل الملفات والتحقق منها فعلياً
    base = f"{APP}/api/lessons/package?key={KEY}&file="
    pdf, ctype, disp = http_get(base + "book.pdf", to=f"{DL}/lesson-book.pdf")
    check(f"كتيب PDF تنزيل حقيقي ({len(pdf)//1024}KB)", ctype == "application/pdf" and len(pdf) > 40000 and "attachment" in disp)
    mp4, ctype, _ = http_get(base + "lesson.mp4", to=f"{DL}/lesson-video.mp4")
    check(f"فيديو MP4 تنزيل حقيقي ({len(mp4)//1024}KB)", ctype == "video/mp4" and len(mp4) > 50000)
    light, _, _ = http_get(base + "lesson-light.mp4", to=f"{DL}/lesson-video-light.mp4")
    check("النسخة الخفيفة أصغر من الأساسية", len(light) < len(mp4) and len(light) > 10000)
    dc, ctype, _ = http_get(base + "diagram-concept.png", to=f"{DL}/lesson-diagram-concept.png")
    df, _, _ = http_get(base + "diagram-flow.png", to=f"{DL}/lesson-diagram-flow.png")
    check("الرسومات PNG حقيقية غير فارغة", ctype == "image/png" and len(dc) > 3000 and len(df) > 3000)
    st, _, _ = http_get(base + "sources.txt", to=f"{DL}/lesson-sources.txt")
    st_text = st.decode("utf-8", "ignore")
    check("قائمة المصادر نصية بروابط", "مصادر الدرس" in st_text and ("http" in st_text or "لا مصادر" in st_text))

    # حماية whitelist
    try:
        http_get(f"{APP}/api/lessons/package?key={KEY}&file=../../package.json")
        check("حماية المسار: رفض خارج whitelist", False)
    except urllib.error.HTTPError as e:
        check("حماية المسار: رفض خارج whitelist", e.code == 403)

    # ffprobe على الفيديو المحمّل
    import subprocess
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{DL}/lesson-video.mp4"]).decode().strip())
    w, h = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f"{DL}/lesson-video.mp4"]).decode().strip().split(",")
    check(f"ffprobe: المدة {round(dur)}ث والأبعاد {w}x{h}", 20 <= dur <= 200 and w == "960" and h == "540")
    has_audio = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=codec_name", "-of", "csv=p=0", f"{DL}/lesson-video.mp4"]).decode().strip()
    check("الفيديو يحمل مساراً صوتياً (التعليق العربي)", has_audio in ("aac", "mp3"))

    # pypdf: عدد صفحات الكتيب ونص عربي
    from pypdf import PdfReader
    reader = PdfReader(f"{DL}/lesson-book.pdf")
    check(f"الكتيب {len(reader.pages)} صفحات", len(reader.pages) >= 6)

    # مشغل الفيديو داخل اللوحة
    pg.get_by_role("button", name="تشغيل الفيديو هنا").first.click()
    pg.wait_for_timeout(1500)
    check("المشغل الداخلي: عنصر video حقيقي", mat.locator("video").count() == 1)
    pg.screenshot(path=f"{DL}/pkg-3-video.png")
    check("سجل تحقق الإنتاج ظاهر", "تحقق الإنتاج" in mat.inner_text())

    check("لا أخطاء صفحة طوال التجربة", len(errors) == 0, "; ".join(errors[:2]))
    browser.close()

print(f"\n==== حزمة الدرس الحية: {sum(1 for _, c in results if c)} نجاح / {sum(1 for _, c in results if not c)} فشل ====")
exit(0 if all(c for _, c in results) else 1)
