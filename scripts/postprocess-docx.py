# ============================================================
# معالجة لاحقة لوثيقة أفق: مفاتيح تنسيق أرقام الصفحات في التذييلات
# (روماني للقسم الثاني / عربي للمتن) + إزالة pgNumType الفارغ من
# قسم الغلاف — متطلبات توافق WPS وفق references/toc.md.
# تشغيل: python3 scripts/postprocess-docx.py
# ============================================================
import re, shutil, zipfile

SRC = "/home/z/my-project/download/وصف-مشروع-تطبيق-أفق.docx"
TMP = "/tmp/ofoq-docx-post"

shutil.rmtree(TMP, ignore_errors=True)
with zipfile.ZipFile(SRC) as z:
    z.extractall(TMP)

# 1) إزالة pgNumType الفارغ (من قسم الغلاف)
doc_path = f"{TMP}/word/document.xml"
doc = open(doc_path, encoding="utf-8").read()
before = doc.count("<w:pgNumType/>")
doc = doc.replace("<w:pgNumType/>", "")
open(doc_path, "w", encoding="utf-8").write(doc)
print(f"removed empty pgNumType: {before}")

# 2) تحديد التذييلات: footer2 (روماني) و footer3 (عربي) بحسب ترتيب الأقسام —
#    نفحص document.xml لمعرفة أي تذييل مقيّد بأي قسم ثم نعدّل ملف التذييل المقابل.
sect_footers = re.findall(r'w:footerReference[^>]*r:id="(rId\d+)"', doc)
rels = open(f"{TMP}/word/_rels/document.xml.rels", encoding="utf-8").read()
def rid_to_file(rid):
    m = re.search(rf'Id="{rid}"[^>]*Target="(footer\d+\.xml)"', rels)
    return m.group(1) if m else None

# القسم الروماني يسبق العربي في document.xml (ترتيب sectPr)
fmt_for_footer = {}
fmts = ["ROMAN", "arabic"]
for i, rid in enumerate(sect_footers[:2]):
    f = rid_to_file(rid)
    if f:
        fmt_for_footer[f] = fmts[i]
print("footer formats:", fmt_for_footer)

for fname, fmt in fmt_for_footer.items():
    fpath = f"{TMP}/word/{fname}"
    xml = open(fpath, encoding="utf-8").read()
    xml2 = re.sub(
        r"(<w:instrText[^>]*>)\s*PAGE\s*(</w:instrText>)",
        rf"\1 PAGE \\* {fmt} \\* MERGEFORMAT \2",
        xml,
    )
    changed = xml2 != xml
    open(fpath, "w", encoding="utf-8").write(xml2)
    print(f"{fname}: fmt={fmt} patched={changed}")

# 3) إعادة الضغط
out = SRC
shutil.make_archive("/tmp/ofoq-docx-new", "zip", TMP)
shutil.move("/tmp/ofoq-docx-new.zip", out)
print("REPACKED:", out)
