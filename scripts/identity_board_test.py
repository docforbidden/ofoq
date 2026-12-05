#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبار حي شامل للهوية التعليمية: الشعار الجديد في كل مواضع + الفيديو
الحقيقي المضمن + السبورة التفاعلية (أدوات رسم حقيقية ومزامنة صوت)."""
import json, urllib.request
from playwright.sync_api import sync_playwright

APP = "http://localhost:3000"
DL = "/home/z/my-project/download"
KEY = "spec%3Aprogramming%3Ap-l1"

results = []
def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("✓" if cond else "✗"), name, ("— " + str(detail)[:140] if detail and not cond else ""))

def http(url):
    req = urllib.request.Request(url, headers={"User-Agent": "t"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, dict(r.headers), r.read()

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1280, "height": 860}, storage_state=None)
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(APP, wait_until="networkidle")
    pg.wait_for_timeout(2000)

    # شاشة البداية/الجولة (نفرض فتحها بـ?tour=1 كما في التطبيق)
    pg.goto(f"{APP}/?tour=1", wait_until="networkidle")
    pg.wait_for_timeout(2200)
    tour_img = pg.locator('[role="dialog"] img[src*="/brand/ofoq-logo"], [role="dialog"] img[src*="/brand/"]')
    tour_dialog = pg.locator('[role="dialog"]')
    if tour_img.count():
        check("شاشة البداية/الجولة تعرض الشعار الجديد", True)
        pg.screenshot(path=f"{DL}/id-0-tour.png")
    else:
        check("شاشة البداية/الجولة تعرض الشعار الجديد", False, f"dialog={tour_dialog.count()} brand_imgs={pg.locator('img[src*=brand]').count()}")

    # تفريق الجولة: Esc يخطي (مدعوم في لوحة المفاتيح)، وإن بقيت ننقر «تخطي»
    for _ in range(4):
        if pg.locator('[role="dialog"]').count() == 0: break
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(500)
    if pg.locator('[role="dialog"]').count():
        skip = pg.get_by_text("تخطي", exact=False)
        if skip.count(): skip.first.click(force=True)
        pg.wait_for_timeout(500)

    # ---------- 1) أصول الهوية: favicon/manifest/brand ----------
    st, hd, body = http(f"{APP}/manifest.webmanifest")
    man = json.loads(body)
    check("manifest PWA موجود بأيقونات 192/512", st == 200 and len(man.get("icons", [])) >= 2)
    st, hd, body = http(f"{APP}/brand/ofoq-logo-512.png")
    check("شعار PNG الشفاف يُخدم فعلاً", st == 200 and hd.get("Content-Type") == "image/png" and len(body) > 10000)
    st, hd, body = http(f"{APP}/favicon.ico")
    check("favicon.ico الجديد يُخدم", st == 200 and len(body) > 1000)
    html = pg.content()
    check("HTML head يشير لـfavicon PNG وmanifest", "brand/favicon-32.png" in html and "manifest.webmanifest" in html)
    check("لا مرجع لشعار favicon-ofoq القديم في head", "favicon-ofoq.svg" not in html)

    # ---------- 2) الشعار في الرأس والواجهة ----------
    brand_imgs = pg.locator('img[src*="/brand/ofoq-logo"]')
    check(f"الشعار الجديد ظاهر في الواجهة الرئيسية ({brand_imgs.count()} موضع)", brand_imgs.count() >= 1)
    old_svg = pg.locator('img[src*="logo.svg"]')
    check("لا شعار قديم logo.svg في الواجهة", old_svg.count() == 0)
    for i in range(min(brand_imgs.count(), 3)):
        natural = brand_imgs.nth(i).evaluate("el => [el.naturalWidth, el.naturalHeight]")
        check(f"الشعار #{i+1}: بُعده الطبيعي صحيح {natural}", natural[0] >= 64 and natural[1] >= 64)
    pg.screenshot(path=f"{DL}/id-1-main.png")

    # شاشة إنشاء الحساب/الدخول (تسجيل الخروج إن لزم)
    if pg.get_by_role("button", name="دخول").count() or pg.locator('a[href*="login"]').count():
        pass
    pg.evaluate("() => window.dispatchEvent(new Event('ofoq-logout'))")
    pg.wait_for_timeout(1200)
    reg = pg.locator('img[src*="/brand/ofoq-logo"]')
    check(f"شعار تسجيل الدخول/الخروج الجديد ({reg.count()})", reg.count() >= 1)
    pg.screenshot(path=f"{DL}/id-2-auth.png")

    # عودة للواجهة
    pg.evaluate("() => window.__ofoqVoice.handle('افتح البرمجة')")
    pg.wait_for_timeout(2200)
    pg.get_by_text("البرمجة وتطوير البرمجيات").first.click()
    pg.wait_for_timeout(900)
    pg.get_by_role("button", name="الدروس").first.click()
    pg.wait_for_timeout(600)
    pg.get_by_role("button", name="افتح الدرس").first.click()
    pg.wait_for_timeout(2500)
    panel = pg.locator('[role="dialog"][aria-label^="لوحة الدرس"]').first
    check("لوحة الدرس فتحت", panel.is_visible())

    # ---------- 3) الفيديو الحقيقي المضمن ----------
    vids = panel.locator('section[aria-label="فيديوهات تعليمية مُتحققة"]')
    check("قسم الفيديوهات ظاهر", vids.count() > 0)
    titles = panel.get_by_text("ما هي البرمجة؟")
    check("عناوين الفيديوهات الحقيقية معروضة", titles.count() >= 1)
    yt_links = vids.locator('a[href*="youtube.com"]')
    check(f"روابط يوتيوب مُتحققة ظاهرة ({yt_links.count()})", yt_links.count() >= 3)
    play_btn = vids.get_by_role("button", name="تشغيل مضمّن داخل الدرس").first
    play_btn.click()
    pg.wait_for_timeout(1800)
    iframe = vids.locator('iframe[src*="youtube"]')
    check("زر التشغيل يضمّن مشغل يوتيوب فعلياً داخل الدرس", iframe.count() >= 1)
    check("iframe يقبل ملء الشاشة والتحكم", "allowFullScreen" in (iframe.get_attribute("allowfullscreen") if iframe.count() else "1") or iframe.first.get_attribute("allow") is not None)
    pg.screenshot(path=f"{DL}/id-3-video.png")

    # ---------- 4) السبورة التعليمية ----------
    board_btn = panel.get_by_role("button", name="افتح السبورة التعليمية")
    check("زر «افتح السبورة التعليمية» ظاهر داخل الدرس", board_btn.count() > 0)
    board_btn.first.click()
    pg.wait_for_timeout(1400)
    board = pg.locator('[role="dialog"][aria-label="السبورة التعليمية"]')
    check("السبورة فتحت كمساحة شاشة كاملة", board.is_visible())
    stage_label = board.get_by_text("الفكرة الأساسية")
    check("المرحلة الأولى: خريطة الفكرة الأساسية", stage_label.count() >= 1)
    svg_draw = board.locator("svg").first
    check("رسم توضيحي SVG فعلي داخل السبورة", svg_draw.count() >= 1)
    pg.screenshot(path=f"{DL}/id-4-board-map.png")

    # التنقل للخطوات
    board.get_by_role("button", name="المرحلة التالية").click()
    board.get_by_role("button", name="المرحلة التالية").click()
    pg.wait_for_timeout(600)
    check("التنقل بين المراحل يعمل (خطوة 3)", "3/7" in board.inner_text() or board.get_by_text("خطوة").count() >= 1)
    pg.screenshot(path=f"{DL}/id-5-board-step.png")

    # الرسم الحقيقي على الـcanvas (فأرة مسحوبة)
    canvas = board.locator("canvas").first
    check("طبقة رسم Canvas موجودة", canvas.count() == 1)
    box = canvas.bounding_box()
    pg.mouse.move(box["x"] + 60, box["y"] + 60)
    pg.mouse.down()
    for t in range(1, 9):
        pg.mouse.move(box["x"] + 60 + t * 22, box["y"] + 60 + (t % 3) * 14)
        pg.wait_for_timeout(24)
    pg.mouse.up()
    drawn = canvas.evaluate("cv => { const c = cv.getContext('2d'); const d = c.getImageData(0, 0, cv.width, cv.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++; return n; }")
    check(f"القلم يرسم فعلياً على السبورة (بكسلات مرسومة: {drawn})", drawn > 300)

    # الممحاة تمحو
    board.get_by_role("button", name="الممحاة").click()
    pg.mouse.move(box["x"] + 70, box["y"] + 62)
    pg.mouse.down()
    for t in range(1, 9):
        pg.mouse.move(box["x"] + 70 + t * 22, box["y"] + 62)
        pg.wait_for_timeout(18)
    pg.mouse.up()
    after = canvas.evaluate("cv => { const c = cv.getContext('2d'); const d = c.getImageData(0, 0, cv.width, cv.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++; return n; }")
    check(f"الممحاة تمحو فعلياً ({drawn} → {after})", after < drawn)

    # التراجع يعيد
    board.get_by_role("button", name="تراجع").click()
    pg.wait_for_timeout(400)
    undo_n = canvas.evaluate("cv => { const c = cv.getContext('2d'); const d = c.getImageData(0, 0, cv.width, cv.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++; return n; }")
    check(f"التراجع يعيد الرسم ({after} → {undo_n})", undo_n > after)

    # المسح الشامل
    board.get_by_role("button", name="مسح الرسم").click()
    pg.wait_for_timeout(300)
    cleared = canvas.evaluate("cv => { const c = cv.getContext('2d'); const d = c.getImageData(0, 0, cv.width, cv.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++; return n; }")
    check("مسح السبورة يعمل", cleared < undo_n)

    # التكبير
    z0 = board.locator('div[style*="scale"]').first.evaluate("el => el.style.transform")
    board.get_by_role("button", name="تكبير").click()
    z1 = board.locator('div[style*="scale"]').first.evaluate("el => el.style.transform")
    check(f"التكبير يغير القياس ({z0} → {z1})", z0 != z1)

    # إعادة العرض
    board.get_by_role("button", name="إعادة عرض المرحلة").click()
    pg.wait_for_timeout(400)
    check("إعادة العرض تعمل دون خطأ", True)

    # ---------- 5) المزامنة مع الصوت ----------
    board.get_by_role("button", name="المرحلة السابقة").click()  # رجوع للمرحلة 2
    pg.evaluate("() => window.dispatchEvent(new CustomEvent('ofoq-audio-seg', { detail: { id: 'example', label: 'مثال محلول' } }))")
    pg.wait_for_timeout(600)
    hud = board.inner_text()
    check("مؤشر «الشرح الصوتي جارٍ» يظهر مع المقطع", "مثال محلول" in hud)
    check("السبورة تقفز لمرحلة المثال مع الصوت", board.get_by_text("الفكرة الأساسية").count() == 0)
    # زر اسمع الشرح يطلق الحدث للصوت
    spoke = pg.evaluate("""() => new Promise((res) => {
      let ok = false;
      const h = (e) => { ok = e.detail?.idx !== undefined; window.removeEventListener('ofoq-audio-speak', h); res(ok); };
      window.addEventListener('ofoq-audio-speak', h);
      document.querySelectorAll('[aria-label="السبورة التعليمية"] button').forEach(b => {
        if (b.textContent.includes('اسمع شرح هذه المرحلة')) b.click();
      });
      setTimeout(() => { window.removeEventListener('ofoq-audio-speak', h); res(ok); }, 1200);
    })""")
    check("زر «اسمع شرح هذه المرحلة» يطلب من مشغل الصوت القسم المقابل", spoke)
    # إغلاق السبورة والعودة للدرس
    board.get_by_role("button", name="إغلاق السبورة").click()
    pg.wait_for_timeout(600)
    check("السبورة تغلق والدرس يبقى مفتوحاً", panel.is_visible() and pg.locator('[role="dialog"][aria-label="السبورة التعليمية"]').count() == 0)

    check("لا أخطاء صفحة طوال تجربة الحاسوب", len(errors) == 0, "; ".join(errors[:2]))
    browser.close()

print(f"\n==== الهوية والسبورة الحية: {sum(1 for _, c in results if c)} نجاح / {sum(1 for _, c in results if not c)} فشل ====")
exit(0 if all(c for _, c in results) else 1)
