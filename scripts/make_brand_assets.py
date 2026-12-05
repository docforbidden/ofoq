#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توليد نسخ الشعار الجديد لـ«أفق» من الملف المرفوع الشفاف:
أحجام UI + favicon PNG + favicon.ico + apple-touch، بلا قص أو تمدد.
الصورة المصدر RGBA شفافة (42% شفاف) — resize فقط."""
from PIL import Image

SRC = "/home/z/my-project/upload/أفق_ Globe doré et savoir.png"
OUT = "/home/z/my-project/public/brand"
import os
os.makedirs(OUT, exist_ok=True)

im = Image.open(SRC).convert("RGBA")
# قص مربع مركزي بالحد الأدنى (المصدر 1254×1254 مربع أصلاً؛ حماية عامة)
w, h = im.size
side = min(w, h)
im = im.crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2))

# أحجام العرض في الواجهة (logo mark)
for s in (512, 256, 192, 128, 96, 64, 48, 34):
    im.resize((s, s), Image.LANCZOS).save(f"{OUT}/ofoq-logo-{s}.png", optimize=True)

# أيقونات PWA والمتصفح
for name, s in [("icon-192", 192), ("icon-512", 512), ("apple-touch-icon", 180), ("favicon-32", 32), ("favicon-16", 16)]:
    im.resize((s, s), Image.LANCZOS).save(f"{OUT}/{name}.png", optimize=True)

# favicon.ico متعدد الأحجام
im.resize((48, 48), Image.LANCZOS).save("/home/z/my-project/public/favicon.ico",
                                        sizes=[(16, 16), (32, 32), (48, 48)], append_images=[
    im.resize((16, 16), Image.LANCZOS), im.resize((32, 32), Image.LANCZOS)])

# التحقق: كل ملف موجود وحجمه صحيح وشفافيته محفوظة
import glob
for f in sorted(glob.glob(f"{OUT}/*.png")) + ["/home/z/my-project/public/favicon.ico"]:
    t = Image.open(f)
    alpha = "شفاف" if t.mode == "RGBA" else t.mode
    print(f"{os.path.basename(f):24s} {t.size} {alpha} {os.path.getsize(f)//1024}KB")
print("OK — كل الأحجام وُلدت")
