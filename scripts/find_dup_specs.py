#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""كشف المهارات المكررة في مصفوفات SPECS الثلاث (بالـ id وبالاسم العربي المنظّم)."""
import re
import unicodedata
from collections import defaultdict

BASE = "/home/z/my-project/src/components/ofoq/"
FILES = ["data-technical.ts", "data-sports.ts", "data-creative.ts"]


def normalize(s):
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"[\u064B-\u0652\u0670]", "", s)  # إزالة التشكيل
    s = re.sub(r"\s+", " ", s).strip()
    return s


def extract(path):
    """يستخرج المواصفات العليا: كل كائن يبدأ بـ '  {' ثم '    id:' ثم '    name:'."""
    specs = []
    lines = open(path, encoding="utf-8").read().splitlines()
    cur = None
    for i, ln in enumerate(lines):
        if ln.strip() == "{" and ln.startswith("  {"):
            cur = {"file": path.split("/")[-1], "line": i + 1, "id": None, "name": None}
        elif cur is not None:
            m_id = re.match(r'^    id: "([^"]+)"', ln)
            m_name = re.match(r'^    name: "([^"]+)"', ln)
            if m_id and cur["id"] is None:
                cur["id"] = m_id.group(1)
            if m_name and cur["name"] is None:
                cur["name"] = m_name.group(1)
                specs.append(cur)
                cur = None
            if ln.strip() == "}," or ln.strip() == "}":
                if cur and cur["id"]:
                    specs.append(cur)
                cur = None
    return specs


all_specs = []
for f in FILES:
    all_specs.extend(extract(BASE + f))

print(f"إجمالي المواصفات المستخرجة: {len(all_specs)}")
for s in all_specs:
    print(f"  {s['file']}:{s['line']}  id={s['id']:<28} name={s['name']}")

# تكرار الـ id
by_id = defaultdict(list)
for s in all_specs:
    if s["id"]:
        by_id[s["id"]].append(s)
dup_ids = {k: v for k, v in by_id.items() if len(v) > 1}

# تكرار الاسم المنظّم
by_name = defaultdict(list)
for s in all_specs:
    if s["name"]:
        by_name[normalize(s["name"])].append(s)
dup_names = {k: v for k, v in by_name.items() if len(v) > 1}

print("\n=== تكرار بالـ id ===")
for k, v in dup_ids.items():
    print(f"  id={k}: " + " | ".join(f"{x['file']}:{x['line']} ({x['name']})" for x in v))

print("\n=== تكرار بالاسم ===")
for k, v in dup_names.items():
    print(f"  name={v[0]['name']}: " + " | ".join(f"{x['file']}:{x['line']} id={x['id']}" for x in v))

print(f"\nملخص: تكرار id={len(dup_ids)} | تكرار اسم={len(dup_names)}")
