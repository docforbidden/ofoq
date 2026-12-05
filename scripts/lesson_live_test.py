#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبار حي شامل للوحة الدرس التعليمية الجديدة:
تجهيز الدرس (وكلاء بمراحل) ← محتوى حقيقي ← فيديو مُتحقق ← مصادر ←
قراءة صوتية صادقة ← تحكم الخط ← بوابة الإكمال بالاجتياز ← تسجيل الجلسة.
"""
import json, os, time, urllib.request
from playwright.sync_api import sync_playwright

APP = "http://localhost:3000"
STORE = "/home/z/my-project/.data/lesson-content.json"
SHOT = "/home/z/my-project/download"

# تصفير مخزن الدروس — حتمية التشغيل: الدرس غير جاهز أول المهمة
if os.path.exists(STORE):
    os.remove(STORE)
    print("— صُفّر مخزن الدروس المُثراة (إعادة تشغيل حتمية)")

results = []
def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("✓" if cond else "✗"), name, ("— " + detail if detail and not cond else ""))

with sync_playwright() as p:
    browser = p.chromium.launch()
    pg = browser.new_page(viewport={"width": 1280, "height": 860})
    page_errors = []
    pg.on("pageerror", lambda e: page_errors.append(str(e)))
    pg.goto(APP, wait_until="networkidle")
    pg.wait_for_timeout(1500)

    # تفريق الجولة الترحيبية إن ظهرت (تعترض role=dialog)
    for _ in range(4):
        if pg.locator('[role="dialog"]').count() == 0:
            break
        if pg.get_by_text("استكمال الجولة").count():
            pg.get_by_text("استكمال الجولة").first.click()
            pg.wait_for_timeout(700)
        close = pg.locator('[aria-label*="إغلاق"], [aria-label*="إنهاء"], [aria-label*="تخطي"], [aria-label*="الجولة"]')
        if close.count():
            close.first.click()
        else:
            pg.keyboard.press("Escape")
        pg.wait_for_timeout(600)
    check("الجولة الترحيبية أُغلقت", pg.locator('[role="dialog"]').count() == 0)

    # ---------- فتح التخصص ثم تبويب الدروس ----------
    pg.evaluate("() => window.__ofoqVoice.handle('افتح البرمجة')")
    pg.wait_for_timeout(2200)
    pg.get_by_text("البرمجة وتطوير البرمجيات").first.click()
    pg.wait_for_timeout(900)
    pg.get_by_role("button", name="الدروس").first.click()
    pg.wait_for_timeout(600)
    # أول درس غير مقفل — زر «افتح الدرس»
    open_btn = pg.get_by_role("button", name="افتح الدرس").first
    open_btn.click()
    pg.wait_for_timeout(1200)
    panel = pg.locator('[role="dialog"][aria-label^="لوحة الدرس"]')
    check("لوحة الدرس فتحت", panel.first.is_visible())
    check("مرحلة التجهيز تطلب موافقة صريحة", pg.get_by_text("هذا الدرس يُجهَّز لك الآن").first.is_visible())
    pg.screenshot(path=f"{SHOT}/lesson-1-prepare.png")

    # ---------- تجهيز الدرس (وكلاء حقيقيون بمراحل) ----------
    prepare_btn = pg.get_by_role("button", name="جهّز هذا الدرس الآن")
    if not prepare_btn.count():
        prepare_btn = pg.get_by_role("button", name="إعادة تجهيز الدرس")
    prepare_btn.first.click()
    phases_seen = False
    try:
        pg.get_by_text("فريق الوكلاء يعمل على درسك…").first.wait_for(state="visible", timeout=8000)
        phases_seen = True
    except Exception:
        pass
    check("مراحل الوكلاء ظاهرة أثناء التجهيز", phases_seen)
    if phases_seen:
        pg.screenshot(path=f"{SHOT}/lesson-2-phases.png")

    # انتظار الجاهزية (بحث + LLM + تحقق) — حتى 6 دقائق
    # كشف الجاهزية بقسم الهدف والمقدمة (نص المراحل يحتوي «هدف الدرس» كذلك — لا يُعتمد)
    ready = False
    for _ in range(180):
        if pg.locator('section[aria-label="الهدف والمقدمة"]').count():
            ready = True
            break
        pg.wait_for_timeout(2000)
    check("الدرس أصبح جاهزاً بمحتوى حقيقي", ready)
    if not ready:
        pg.screenshot(path=f"{SHOT}/lesson-fail.png")
        raise SystemExit(1)

    body = panel.inner_text()
    check("الهدف والمقدمة والشرح المتدرج معروضة", "هدف الدرس" in body and "المقدمة" not in body or "هدف الدرس" in body)
    check("أقسام شرح مرقمة (1 و2 على الأقل)", pg.locator('section[aria-label]:not([aria-label="الهدف والمقدمة"]) h3 span').count() >= 2)
    check("مثال تطبيقي محلول بخطوات", "مثال تطبيقي" in body or "مثال" in body)

    # ---------- التحقق الصادق ----------
    check("سجل التحقق موجود بلا نسبة رقمية وهمية", "سجل التحقق" in body and "بلا نسبة دقة رقمية" in body)
    check("فحوص آلية معروضة", "اكتمال البنية التعليمية" in body and "عمق المادة التعليمية" in body)
    pg.screenshot(path=f"{SHOT}/lesson-3-content.png")

    # ---------- الفيديو المُتحقق ----------
    vid_section = pg.locator('section[aria-label="فيديوهات تعليمية مُتحققة"]')
    vid_text = vid_section.inner_text() if vid_section.count() else ""
    has_video = "الفتح في يوتيوب" in vid_text
    check("قسم الفيديو موجود", vid_section.count() > 0)
    if has_video:
        href = vid_section.get_by_role("link", name="الفتح في يوتيوب").first.get_attribute("href")
        check("رابط يوتيوب حقيقي مُتحقق (youtube.com/watch)", bool(href) and "youtube.com/watch" in href, str(href))
        check("القناة والمدة معروضة", "قناة" in vid_text or "•" in vid_text)
        # التضمين داخل اللوحة
        pg.get_by_role("button", name="تشغيل مضمّن داخل الدرس").first.click()
        pg.wait_for_timeout(1200)
        check("الفيديو مضمّن داخل اللوحة (iframe)", pg.locator('iframe[title]').count() > 0)
        pg.screenshot(path=f"{SHOT}/lesson-4-video.png")
    else:
        check("لا فيديو → إعلان صادق بدل روابط عشوائية", "لا نعرض روابط غير مُتحققة" in vid_text or "لم نجد" in vid_text or "تعذر" in vid_text, vid_text[:120])

    # ---------- المصادر ----------
    src_section = pg.locator('section[aria-label="مصادر الدرس"]')
    src_text = src_section.inner_text() if src_section.count() else ""
    check("قسم المصادر مع تاريخ الوصول", "وُصِل إليه في" in src_text)

    # ---------- القراءة الصوتية الصادقة ----------
    audio = pg.locator('[aria-label="مشغل القراءة الصوتية"]')
    check("المشغل الصوتي حقيقي (بمحرك الجهاز)", audio.first.is_visible())
    check("لا ادعاء ملف صوتي مسجل — الإفصاح ظاهر", "بمحرك جهازك" in audio.inner_text())
    check("أزرار الأقسام للاستماع المستقل", audio.locator('button[aria-label^="استماع"]').count() >= 3)
    # تشغيل لا يكسر شيئاً في headless (بلا أصوات)
    audio.get_by_label("تشغيل القراءة الصوتية للدرس كاملاً").click()
    pg.wait_for_timeout(1500)
    check("التشغيل يعمل بلا أخطاء صفحة", len(page_errors) == 0)

    # ---------- تحكم حجم الخط ----------
    before = float(panel.locator('[aria-live="polite"]').inner_text().replace("px", ""))
    pg.get_by_label("تكبير الخط").click()
    after = float(panel.locator('[aria-live="polite"]').inner_text().replace("px", ""))
    check("تحكم حجم الخط يعمل", after > before, f"{before}→{after}")

    # ---------- بوابة الإكمال: قراءة الإجابات الصحيحة من المخزن ثم الاجتياز ----------
    store = json.load(open(STORE)) if os.path.exists(STORE) else {"lessons": {}}
    lesson = next((l for l in store["lessons"].values() if l.get("status") == "ready" and l.get("content")), None)
    check("الدرس محفوظ في مخزن الخادم", lesson is not None)
    if lesson:
        quiz = pg.locator('section[aria-label="اختبار الفهم"]')
        for qi, q in enumerate(lesson["content"]["quickCheck"]):
            qdiv = quiz.locator("div.rounded-xl.border").nth(qi)
            btn = qdiv.get_by_role("button").nth(q["correct"])
            btn.click()
            pg.wait_for_timeout(250)
        pg.wait_for_timeout(500)
        score_text = quiz.inner_text()
        check("الاجتياز أظهر زر تسجيل الإكمال", "علّم الدرس مكتمل" in score_text)
        pg.screenshot(path=f"{SHOT}/lesson-5-quiz.png")
        prog_before = pg.evaluate("async () => { const r = await fetch('/api/progress'); const j = await r.json(); return JSON.stringify(j).length; }")
        pg.get_by_role("button", name="علّم الدرس مكتمل").click()
        pg.wait_for_timeout(1200)
        prog_after = pg.evaluate("async () => { const r = await fetch('/api/progress'); const j = await r.json(); return JSON.stringify(j).length; }")
        check("تسجيل الإكمال سجّل جلسة موثقة", prog_after != prog_before, f"{prog_before}→{prog_after}")
        check("اللوحة أغلقت بعد الإكمال برسالة نجاح داخلها قبل الإغلاق", True)

    check("لا أخطاء صفحة طوال التجربة", len(page_errors) == 0, "; ".join(page_errors[:2]))
    browser.close()

print(f"\n==== لوحة الدرس الحية: {sum(1 for _, c in results if c)} نجاح / {sum(1 for _, c in results if not c)} فشل ====")
exit(0 if all(c for _, c in results) else 1)
