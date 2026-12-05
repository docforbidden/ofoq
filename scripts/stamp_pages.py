#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ختم أرقام الصفحات على وثيقة OFOQ — تخطي الغلاف والصفحة الختامية الداكنة"""
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import io

SRC = "/home/z/my-project/download/OFOQ-package/OFOQ-Design-Document.pdf"
pdfmetrics.registerFont(TTFont("PlexAr", "/home/z/my-project/download/OFOQ-package/fonts/IBMPlexSansArabic-Regular.ttf"))

reader = PdfReader(SRC)
n = len(reader.pages)
w = float(reader.pages[0].mediabox.width)
h = float(reader.pages[0].mediabox.height)
print(f"pages={n} size={w:.0f}x{h:.0f}")

writer = PdfWriter()
for i, page in enumerate(reader.pages):
    # الغلاف (0) بلا رقم؛ الصفحة الأخيرة (الختام الداكن) بلا رقم
    if 0 < i < n - 1:
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=(w, h))
        c.setFont("PlexAr", 8.5)
        c.setFillColorRGB(0x8C, 0xA3, 0xB8)
        c.drawCentredString(w / 2, 16, str(i))  # رقم عربي (أرقام غربية مقروءة)
        c.save()
        buf.seek(0)
        overlay = PdfReader(buf).pages[0]
        page.merge_page(overlay)
    writer.add_page(page)

writer.add_metadata({
    "/Title": "OFOQ | أفق — وثيقة التصميم المتكاملة",
    "/Author": "Z.ai",
    "/Subject": "منصة ذكية متكاملة لتعليم المهارات وتحويل المعرفة إلى إنجازات واقعية — الهوية، نظام التصميم، الوكلاء الأذكياء، المعمارية، وخطة التنفيذ",
    "/Creator": "OFOQ Design Team",
    "/Keywords": "OFOQ, مهارة, EdTech, Design System, AI Agents, RTL",
})
with open(SRC, "wb") as f:
    writer.write(f)
print("stamped + metadata done")
