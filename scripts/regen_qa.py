#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إعادة توليد صور فحص القبول للعلامة الجديدة (أفق / OFOQ)
onboarding-qa (11) + orchestrator-qa (2) + reference-boards (7) — نفس أسماء الملفات."""
import os, json, time
from playwright.sync_api import sync_playwright

PKG = "/home/z/my-project/download/OFOQ-package"
APP = "http://localhost:3000"

def shot(page, path, settle=1.0):
    time.sleep(settle)
    page.screenshot(path=path)
    print("saved", os.path.basename(path))

def next_step(page, n=1):
    # لوحة المفاتيح RTL: السهم الأيسر = التالي
    for _ in range(n):
        page.keyboard.press("ArrowLeft")
        time.sleep(0.55)

def get_uid(page):
    return page.evaluate("fetch('/api/auth/me').then(r=>r.json()).then(d=>d.user&&d.user.id)")

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
    page = ctx.new_page()
    page.set_default_timeout(20000)

    # ===== reference-boards — لوحات الواجهات السبع =====
    rb = f"{PKG}/reference-boards"
    for key, view, name in [
        ("d", "dashboard", "01-dashboard.png"),
        ("w", "workspace", "02-workspace.png"),
        ("a", "analysis", "03-analysis.png"),
        ("c", "create", "05-create-project.png"),
    ]:
        page.goto(f"{APP}/?view={view}")
        page.wait_for_load_state("networkidle")
        shot(page, f"{rb}/{name}", 1.4)
    # لوحة الوكلاء — عبر لوحة الإدارة (تسجيل دخول بكلمة المرور الجديدة)
    pw = open("/tmp/admin-pw.txt").read().strip()
    page.goto(f"{APP}/admin")
    page.wait_for_load_state("networkidle")
    page.fill('input[aria-label="كلمة المرور"]', pw)
    page.keyboard.press("Enter")
    page.wait_for_load_state("networkidle"); time.sleep(1.5)
    shot(page, f"{PKG}/onboarding-qa/final-admin-overview.png", 1.0)
    page.get_by_text("الوكلاء الذكيون", exact=True).first.click()
    shot(page, f"{rb}/04-agent-board.png", 1.5)
    # الجوال
    mob = b.new_context(viewport={"width": 375, "height": 812}, device_scale_factor=2)
    mp = mob.new_page()
    for view, name in [("dashboard", "06-mobile-dashboard.png"), ("workspace", "07-mobile-workspace.png")]:
        mp.goto(f"{APP}/?view={view}")
        mp.wait_for_load_state("networkidle")
        shot(mp, f"{rb}/{name}", 1.4)

    # ===== onboarding-qa — الجولة التعريفية =====
    ob = f"{PKG}/onboarding-qa"
    # 01: ترحيب الجولة (سطح المكتب)
    page.goto(APP)
    page.wait_for_load_state("networkidle")
    page.evaluate("window.dispatchEvent(new CustomEvent('ofoq-restart-tour'))")
    shot(page, f"{ob}/tour-01-welcome.png", 1.6)
    # 10: بقعة الضوء على لوحة التحكم (الخطوة التالية بعد الترحيب)
    next_step(page, 1)
    shot(page, f"{ob}/final-spotlight-desktop.png", 1.4)
    # 04: توثيق المرحلة 6 (تقدم حتى خطوة مساحة العمل/التوثيق)
    for _ in range(6):
        next_step(page, 1)
        t = page.evaluate("document.querySelector('.mh-tour-card h3, .mh-tour-card h2, [class*=tour] h3')?.textContent || ''")
        if "توثيق" in t or "وثق" in t:
            break
    shot(page, f"{ob}/tour-04-doc-step6.png", 1.4)
    # 05: مساعد الخطوة 7
    next_step(page, 1)
    shot(page, f"{ob}/tour-05-assistant-step7.png", 1.4)
    page.keyboard.press("Escape"); time.sleep(0.8)
    # 09: مستخدم جديد — ?tour=1
    page.goto(f"{APP}/?tour=1")
    page.wait_for_load_state("networkidle")
    shot(page, f"{ob}/tour-09-newuser-welcome.png", 1.8)
    page.keyboard.press("Escape"); time.sleep(0.6)
    # 07: استكمال جولة محفوظة (مرآة in_progress)
    uid = get_uid(page)
    page.evaluate(f"localStorage.setItem('ofoq-tour-{uid}', JSON.stringify({{status:'in_progress', currentStep:3}}))")
    page.goto(APP)
    page.wait_for_load_state("networkidle")
    shot(page, f"{ob}/tour-07-resume.png", 2.0)
    page.keyboard.press("Escape"); time.sleep(0.5)
    # 12/13: الجوال — ترحيب ثم خطوة 2
    mp.goto(APP)
    mp.wait_for_load_state("networkidle")
    mp.evaluate("window.dispatchEvent(new CustomEvent('ofoq-restart-tour'))")
    shot(mp, f"{ob}/tour-12-mobile.png", 1.6)
    mp.keyboard.press("ArrowLeft"); time.sleep(0.8)
    shot(mp, f"{ob}/tour-13-mobile-step2.png", 1.2)
    # 15: اللوحي
    tab = b.new_context(viewport={"width": 768, "height": 1024}, device_scale_factor=2)
    tp = tab.new_page()
    tp.goto(APP)
    tp.wait_for_load_state("networkidle")
    tp.evaluate("window.dispatchEvent(new CustomEvent('ofoq-restart-tour'))")
    shot(tp, f"{ob}/tour-15-tablet.png", 1.6)

    # ===== orchestrator-qa — نافذة الانتظار والنتيجة الموحدة =====
    oq = f"{PKG}/orchestrator-qa"
    page.goto(f"{APP}/?view=dashboard")
    page.wait_for_load_state("networkidle")
    btn = page.query_selector('button[aria-label="افتح مساعد أفق"]')
    if btn: btn.click()
    else: page.evaluate("window.dispatchEvent(new CustomEvent('ofoq-open-assistant'))")
    time.sleep(1.2)
    page.fill('textarea[aria-label="رسالتك إلى مساعد أفق"]', "تحليل صور المرحلة الثالثة واقتراح الخطوة التالية")
    page.keyboard.press("Enter")
    time.sleep(1.0)
    shot(page, f"{oq}/01-waiting-modal.png", 0.6)
    # انتظار النتيجة الموحدة
    ok = False
    for _ in range(30):
        if page.query_selector('text=مستوى الثقة') or page.query_selector('[class*=result]'):
            ok = True; break
        time.sleep(1)
    shot(page, f"{oq}/02-unified-result.png", 0.8)

    b.close()
print("QA REGEN DONE")
