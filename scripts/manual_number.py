#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ترقيم صفحات كتيب أُفُق وفق المخطط القياسي:
الغلاف = صفحة 1 داخلياً بلا رقم | الفهرس = روماني i | المحتوى = أرقام عربية تبدأ من 1
(لا يُسمح بصيغة «X من Y» — الرقم وحده في التذييل)
"""
import io

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

SRC = "/home/z/my-project/download/OFOQ-package/manual/ofoq-user-guide.pdf"
OUT = SRC  # كتابة في المكان نفسه بعد القياس

W_PT, H_PT = 595.92, 841.92  # A4 الدقيق في المخرَج
MUTED = HexColor("#5a7a96")

reader = PdfReader(SRC)
n = len(reader.pages)
print("pages:", n)

writer = PdfWriter()
for idx, page in enumerate(reader.pages):
    if idx == 0 or idx == n - 1:
        writer.add_page(page)  # الغلاف وصفحة الختام بلا رقم
        continue
    label = "i" if idx == 1 else str(idx - 1)  # الفهرس روماني، ثم 1..N
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(W_PT, H_PT))
    c.setFont("Helvetica", 9)
    c.setFillColor(MUTED)
    c.drawCentredString(W_PT / 2, 24, label)
    c.save()
    buf.seek(0)
    overlay = PdfReader(buf).pages[0]
    page.merge_page(overlay)
    writer.add_page(page)

writer.add_metadata({
    "/Title": "كتيب استخدام منصة أُفُق — الإصدار 1.0",
    "/Author": "Z.ai",
    "/Subject": "دليل الاستخدام الرسمي لمنصة أُفُق: الأقسام، المشاريع، المساعد الصوتي، الثيمات السماوية، الخصوصية",
    "/Creator": "OFOQ User Guide Pipeline (Playwright + Chromium)",
})
with open(OUT, "wb") as f:
    writer.write(f)
print("numbered + metadata OK")
