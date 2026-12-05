#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تسجيل مشاهد فيديو محاكاة OFOQ — شاشة حقيقية بمؤشر مرئي وتفاعلات فعلية"""
import time, os, sys
from playwright.sync_api import sync_playwright

ROOT = "/home/z/my-project/video-work"
REC = os.path.join(ROOT, "recordings")
APP = "http://localhost:3000"
CLEAN = "&clean=1" + (f"&sky={os.environ['OFOQ_SKY']}" if os.environ.get("OFOQ_SKY") else "")
os.makedirs(REC, exist_ok=True)

TARGETS = {  # الهدف بالثواني لكل مشهد
    "s1": 15.0, "s2": 20.0, "s3": 20.0, "s4": 25.0,
    "s5": 40.0, "s6": 45.0, "s7": 35.0, "s8": 30.0, "s9": 10.0,
}
ONLY = sys.argv[1:] if len(sys.argv) > 1 else []
if ONLY and ONLY[0] == "-clean": ONLY = ONLY[1:]

CURSOR_JS = """
(() => {
  const mk = () => {
    const c = document.createElement('div');
    c.id = 'demo-cursor';
    c.style.cssText = `position:fixed;top:0;left:0;width:22px;height:22px;border-radius:50%;
      border:2.5px solid #14B8A6;background:rgba(20,184,166,0.22);
      box-shadow:0 0 12px rgba(20,184,166,0.55),0 2px 8px rgba(0,0,0,0.25);
      z-index:2147483647;pointer-events:none;transition:transform 0.5s cubic-bezier(0.3,0.8,0.3,1);
      margin:-11px 0 0 -11px;opacity:0;`;
    document.body.appendChild(c);
    c.style.opacity = '1';
    window.__cursorTo = (x, y) => { c.style.transform = `translate(${x}px, ${y}px)`; };
    window.__cursorPulse = () => {
      const a = document.createElement('div');
      a.style.cssText = `position:fixed;top:0;left:0;width:22px;height:22px;margin:-11px 0 0 -11px;
        border-radius:50%;border:2.5px solid #2DD4BF;z-index:2147483646;pointer-events:none;
        transform:${c.style.transform};transition:all 0.5s ease-out;opacity:1;`;
      document.body.appendChild(a);
      requestAnimationFrame(() => { a.style.transform = c.style.transform + ' scale(2.4)'; a.style.opacity = '0'; });
      setTimeout(() => a.remove(), 520);
    };
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mk);
  else mk();
})();
"""

def move(page, x, y, wait=0.5):
    page.evaluate("__cursorTo({}, {})".format(int(x), int(y)))
    time.sleep(wait)

def center(page, selector):
    el = page.locator(selector).first
    try:
        el.wait_for(state="visible", timeout=8000)
    except Exception as e:
        raise RuntimeError(f"SELECTOR FAILED: {selector}") from e
    b = el.bounding_box()
    if not b:
        el.scroll_into_view_if_needed()
        time.sleep(0.3)
        b = el.bounding_box()
    return b["x"] + b["width"] / 2, b["y"] + b["height"] / 2, b

def go_to(page, selector, wait=0.6, scroll=True):
    cx, cy, b = center(page, selector)
    if scroll: page.evaluate(f"window.scrollTo({{top: {max(0, b['y'] + b['height']/2 - 450)}, behavior:'smooth'}})")
    time.sleep(0.35)
    cx, cy, b = center(page, selector)
    move(page, cx, cy, wait)
    return cx, cy, b

def click(page, selector, wait=0.55):
    cx, cy, _ = go_to(page, selector, wait=wait)
    page.evaluate("__cursorPulse()")
    time.sleep(0.12)
    page.locator(selector).first.click()
    time.sleep(0.25)

def type_in(page, selector, text, delay=26):
    cx, cy, _ = go_to(page, selector, wait=0.5)
    page.locator(selector).first.click()
    time.sleep(0.15)
    page.locator(selector).first.press("Control+a")
    page.keyboard.type(text, delay=delay)
    time.sleep(0.3)

def settle(page, url, t=1.8):
    page.goto(url)
    page.wait_for_load_state("networkidle")
    time.sleep(t)

def record(browser, key, script, url):
    ctx = browser.new_context(viewport={"width": 1600, "height": 900},
                              record_video_dir=REC, record_video_size={"width": 1600, "height": 900})
    page = ctx.new_page()
    page.add_init_script(CURSOR_JS)
    t0 = time.time()
    try:
        script(page, url)
    except Exception as e:
        print(f"[{key}] interaction error: {e}")
    # padding إلى المدة المستهدفة
    elapsed = time.time() - t0
    remain = TARGETS[key] - elapsed - 0.55  # هامش إغلاق السياق
    if remain > 0: time.sleep(remain)
    print(f"[{key}] actions {elapsed:.1f}s, target {TARGETS[key]}s")
    path = page.video.path()
    ctx.close()
    return path

# ============ سيناريوهات المشاهد ============

def sc1(page, url):
    # مشهد سينمائي: مجرد الانتظار حتى اكتمال الحركات
    page.goto(f"file://{ROOT}/scenes/scene1-open.html")
    page.wait_for_timeout(15600)

def sc2(page, url):
    settle(page, f"{APP}/?view=register&clean=1", 1.1)
    type_in(page, "#reg-name", "سارة الأحمد", delay=13)
    type_in(page, "#reg-email", "sara@example.com", delay=13)
    type_in(page, "#reg-pass", "Demo@2026", delay=13)
    click(page, "#reg-next", wait=0.55)
    time.sleep(0.55)
    click(page, "text=متوسطة", wait=0.7)
    time.sleep(0.3)
    click(page, "#reg-next2", wait=0.55)
    time.sleep(0.55)
    click(page, "text=التصوير الفوتوغرافي", wait=0.55)
    click(page, "text=الإلقاء والخطابة", wait=0.55)
    time.sleep(0.35)
    click(page, "#reg-done", wait=0.7)
    time.sleep(1.9)

def sc3(page, url):
    settle(page, f"{APP}/?clean=1", 2.0)
    go_to(page, "text=ابدأ مشروعاً جديداً", wait=1.0)
    go_to(page, "text=مشاريع قيد التنفيذ", wait=1.1, scroll=False)
    page.evaluate("window.scrollTo({top: 430, behavior:'smooth'})")
    time.sleep(1.1)
    go_to(page, "text=رف خشبي معلّق بحبال", wait=1.4)
    go_to(page, "text=مستشار التعلم — الوكيل 01", wait=1.3)
    time.sleep(0.6)
    page.evaluate("window.scrollTo({top: 0, behavior:'smooth'})")
    time.sleep(1.0)
    go_to(page, "text=سلسلة التوثيق", wait=1.2)
    time.sleep(2.8)

def sc4(page, url):
    settle(page, f"{APP}/?view=library&clean=1", 1.2)
    click(page, "text=الميكانيكا والصيانة", wait=0.75)
    click(page, "text=الهندسة والتصميم", wait=0.75)
    click(page, "text=الأدب واللغة والشعر", wait=0.75)
    click(page, "span:has-text('الشعر وأوزانه')", wait=0.8)
    time.sleep(0.7)
    click(page, "text=الحرف اليدوية", wait=0.75)
    click(page, "span:has-text('النجارة وصناعة الأثاث')", wait=0.85)
    time.sleep(1.1)
    click(page, "#lib-start", wait=0.7)
    time.sleep(2.4)

def sc5(page, url):
    settle(page, f"{APP}/?view=create&clean=1", 1.8)
    go_to(page, "text=معالج ثماني الخطوات" if False else "text=1. اختر مجال المهارة", wait=1.0)
    go_to(page, "text=2. اختر التخصص الفرعي", wait=1.0)
    page.evaluate("window.scrollTo({top: 0, behavior:'smooth'})")
    time.sleep(0.8)
    go_to(page, "text=مجال المهارة", wait=0.9)
    go_to(page, "text=التخصص الفرعي", wait=0.9)
    go_to(page, "text=اسم المشروع", wait=0.9)
    go_to(page, "text=الأدوات المتوفرة", wait=0.9)
    time.sleep(0.5)
    click(page, "text=طريقة التعلم المفضلة", wait=0.9)
    time.sleep(0.6)
    page.evaluate("window.scrollTo({top: 0, behavior:'smooth'})")
    time.sleep(0.8)
    go_to(page, "text=مساحة العمل الجديدة", wait=1.3)
    time.sleep(0.6)
    click(page, "text=أنشئ مساحة العمل", wait=0.9)
    time.sleep(2.8)

def sc6(page, url):
    settle(page, f"{APP}/?view=workspace&clean=1", 1.9)
    go_to(page, "text=الهدف النهائي:", wait=1.1, scroll=False)
    page.evaluate("window.scrollTo({top: 400, behavior:'smooth'})")
    time.sleep(1.0)
    go_to(page, "text=1. قياس وتحديد الأبعاد على اللوح", wait=1.0)
    go_to(page, "text=4. حفر ثقوب التثبيت الأربعة", wait=1.2)
    time.sleep(0.6)
    click(page, "text=صوّر / ارفع صوراً", wait=0.85)
    click(page, "text=صوّر / ارفع صوراً", wait=0.85)
    time.sleep(0.7)
    click(page, "text=سجّل شرحك الصوتي", wait=0.6)
    time.sleep(4.6)  # نبض التسجيل ثم الكتابة الآلية للنص
    time.sleep(1.2)
    click(page, "text=اطلب تحليل الفريق الذكي", wait=0.9)
    time.sleep(3.0)

def sc7(page, url):
    settle(page, f"{APP}/?view=analysis&clean=1", 1.9)
    go_to(page, "text=ما أنجزته بنجاح", wait=1.2, scroll=False)
    go_to(page, "text=ما يحتاج إلى تعديل", wait=1.2)
    go_to(page, "text=الخطوة التالية المقترحة", wait=1.2)
    page.evaluate("window.scrollTo({top: 700, behavior:'smooth'})")
    time.sleep(1.0)
    go_to(page, "text=إرشاد السلامة قبل إعادة الحفر", wait=1.2)
    time.sleep(0.6)
    page.evaluate("window.scrollTo({top: 1250, behavior:'smooth'})")
    time.sleep(1.0)
    go_to(page, "text=الوكلاء المشاركون في هذا التحليل", wait=1.2)
    time.sleep(0.8)
    click(page, "nav >> text=الفريق الذكي", wait=1.0)
    time.sleep(1.8)
    go_to(page, "text=OFOQ ORCHESTRATOR", wait=1.4, scroll=False)
    page.evaluate("window.scrollTo({top: 520, behavior:'smooth'})")
    time.sleep(1.1)
    go_to(page, "text=حل المشكلات", wait=1.2)
    time.sleep(2.6)

def sc8(page, url):
    settle(page, f"{APP}/?view=achievements&clean=1", 1.9)
    go_to(page, "text=شهادة إتمام مسار", wait=1.5, scroll=False)
    time.sleep(0.8)
    page.evaluate("window.scrollTo({top: 360, behavior:'smooth'})")
    time.sleep(1.0)
    go_to(page, "text=شارات الإنجاز — 5 من 6", wait=1.2)
    go_to(page, "text=رف خشبي معلّق بحبال", wait=1.3)
    page.evaluate("window.scrollTo({top: 780, behavior:'smooth'})")
    time.sleep(1.0)
    go_to(page, "text=تقييم تطور الأداء", wait=1.2)
    go_to(page, "text=دقة القياس والقص", wait=1.2)
    time.sleep(0.6)
    go_to(page, "text=تحميل الشهادة", wait=1.1, scroll=False)
    time.sleep(3.0)

def sc9(page, url):
    page.goto(f"file://{ROOT}/scenes/scene9-close.html")
    page.wait_for_timeout(10600)

SCRIPTS = {"s1": (sc1, None), "s2": (sc2, None), "s3": (sc3, None), "s4": (sc4, None),
           "s5": (sc5, None), "s6": (sc6, None), "s7": (sc7, None), "s8": (sc8, None), "s9": (sc9, None)}

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    todo = ONLY if ONLY else list(SCRIPTS.keys())
    for key in todo:
        fn, _ = SCRIPTS[key]
        if key in ("s1", "s9"):
            # مشاهد سينمائية: بدون مؤشر اصطناعي
            ctx = browser.new_context(viewport={"width": 1600, "height": 900},
                                      record_video_dir=REC, record_video_size={"width": 1600, "height": 900})
            page = ctx.new_page()
            t0 = time.time()
            fn(page, None)
            remain = TARGETS[key] - (time.time() - t0) - 0.4
            if remain > 0: time.sleep(remain)
            path = page.video.path()
            ctx.close()
        else:
            path = record(browser, key, fn, None)
        # إعادة تسمية ملف webm المسجل
        time.sleep(0.5)
        videos = [f for f in os.listdir(REC) if f.endswith(".webm")]
        newest = os.path.join(REC, max(videos, key=lambda f: os.path.getctime(os.path.join(REC, f))))
        dest = os.path.join(REC, f"{key}.webm")
        if newest != dest:
            os.rename(newest, dest)
        print(f"[{key}] saved -> {dest}")
    browser.close()
print("ALL SCENES RECORDED")
