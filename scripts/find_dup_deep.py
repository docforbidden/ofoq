#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص شامل لكل أشكال التكرار في بيانات المكتبة:
1) دروس/مشاريع/مسارات/تمارين مكررة داخل كل تخصص
2) تخصصات فرعية مكررة في DOMAIN_SUBS
3) تكرار عناوين بين الدروس والمسارات داخل التخصص الواحد
"""
import re
from collections import defaultdict

BASE = "/home/z/my-project/src/components/ofoq/"
FILES = ["data-technical.ts", "data-sports.ts", "data-creative.ts"]

spec_re = re.compile(r'^  \{$')
id_re = re.compile(r'^    id: "([^"]+)"')
name_re = re.compile(r'^    name: "([^"]+)"')
lesson_re = re.compile(r'^      \{ id: "[^"]+", title: "([^"]+)"')
project_re = re.compile(r'^      \{ title: "([^"]+)"')
path_re = re.compile(r'^      \{ title: "([^"]+)", duration')
level_id_re = re.compile(r'^      \{ id: "(beginner|intermediate|advanced)"')

for f in FILES:
    lines = open(BASE + f, encoding="utf-8").read().splitlines()
    cur_id = cur_name = None
    section = None  # levels/paths/lessons/projects/exercises
    dup_report = defaultdict(lambda: defaultdict(list))
    for ln in lines:
        if spec_re.match(ln):
            cur_id, cur_name, section = None, None, "top"
            continue
        if cur_id is None:
            m = id_re.match(ln)
            if m: cur_id = m.group(1); continue
        if cur_name is None:
            m = name_re.match(ln)
            if m: cur_name = m.group(1); continue
        # أقسام المصفوفات الداخلية
        m_sec = re.match(r'^    (levels|paths|lessons|projects|exercises|quizzes|evaluation|milestones|safety):', ln)
        if m_sec:
            section = m_sec.group(1); continue
        if ln.startswith("  },") or ln == "  },":  # نهاية التخصص
            cur_id, cur_name = None, None
        m = lesson_re.match(ln)
        if m and cur_id:
            dup_report[cur_id][f"lesson:{section}"].append(m.group(1))
        m = path_re.match(ln)
        if m and cur_id and section == "paths":
            dup_report[cur_id]["path"].append(m.group(1))
    # طباعة المكررات
    found = False
    for sid, cats in dup_report.items():
        for cat, titles in cats.items():
            seen = {}
            for t in titles:
                seen.setdefault(t, 0)
                seen[t] += 1
            dups = {t: c for t, c in seen.items() if c > 1}
            if dups:
                found = True
                print(f"{f} [{sid}] {cat}: " + " | ".join(f"«{t}»×{c}" for t, c in dups.items()))
    if not found:
        print(f"{f}: لا تكرار داخل التخصصات")

# DOMAIN_SUBS عبر الفئات
lib = open(BASE + "library.tsx", encoding="utf-8").read()
m = re.search(r"const DOMAIN_SUBS: Record<string, string\[\]> = \{(.*?)\n\};", lib, re.S)
if m:
    body = m.group(1)
    cats = re.findall(r'(\w+): \[(.*?)\]', body, re.S)
    seen = {}
    for cat, arr in cats:
        for sub in re.findall(r'"([^"]+)"', arr):
            seen.setdefault(sub, []).append(cat)
    print("\n=== تخصص فرعي ظاهر في أكثر من مجال أصلي ===")
    for sub, cs in seen.items():
        if len(cs) > 1:
            print(f"  «{sub}» في: {cs}")
    rest = [s for s, cs in seen.items() if len(cs) == 1]
    print(f"  (إجمالي الفريدة: {len(rest)}، المكررة بين المجالات: {sum(1 for cs in seen.values() if len(cs)>1)})")

# data.ts قوائم المهارات
dt = open(BASE + "data.ts", encoding="utf-8").read()
for arr_name in ["learningSkills", "skills"]:
    m2 = re.search(rf"export const {arr_name} = \[(.*?)\n\];", dt, re.S)
    if m2:
        names = re.findall(r'name: "([^"]+)"', m2.group(1)) + re.findall(r'title: "([^"]+)"', m2.group(1))
        d = defaultdict(int)
        for n in names: d[n] += 1
        dups = {k: v for k, v in d.items() if v > 1}
        print(f"\n=== data.ts {arr_name}: {len(names)} عنصراً، مكرر={len(dups)} ===")
        for k, v in dups.items(): print(f"  «{k}»×{v}")
