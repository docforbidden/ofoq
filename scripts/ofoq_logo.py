#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OFOQ Logo Generator — علامة أفق
الفكرة: قوس مِيم (وعاء المعرفة) + درجات صاعدة (التقدم) + نقطة ذهبية (الإنجاز)
بنية هندسية قابلة لإعادة البناء في Figma باستخدام Boolean Ops
"""
import math, os, json

OUT = "/home/z/my-project/download/OFOQ-package/identity"
os.makedirs(OUT, exist_ok=True)

# --- Geometry constants (viewBox 240x240) ---
CX, CY = 120.0, 118.0   # ring center
R = 72.0                # ring radius (centerline)
STROKE = 26.0           # stroke width
GAP_HALF = 20.0         # half-angle of top gap (degrees)
DOT_R = 15.0            # gold dot radius

NAVY = "#0A2540"
NAVY_DARKBG = "#E8EEF4"
TEAL_300, TEAL_500, TEAL_600 = "#5EEAD4", "#14B8A6", "#0E9384"
GOLD_500, GOLD_400 = "#C9A45C", "#D8B87E"

def pt(angle_deg, radius=R):
    """point on ring; angle 0=east, 90=south (y-down), 270=north"""
    a = math.radians(angle_deg)
    return (CX + radius * math.cos(a), CY + radius * math.sin(a))

def arc_path(a0, a1, sweep):
    """arc from a0 to a1 (degrees), sweep=1 clockwise (y-down), sweep=0 counter"""
    x0, y0 = pt(a0); x1, y1 = pt(a1)
    delta = (a1 - a0) % 360 if sweep == 1 else (a0 - a1) % 360
    large = 1 if delta > 180 else 0
    return f"M {x0:.2f} {y0:.2f} A {R} {R} 0 {large} {sweep} {x1:.2f} {y1:.2f}"

def ring_arc(light=False):
    """bowl: gap centered at top (-90°). arc from -90+GAP to -90-GAP going clockwise through east/south/west"""
    a0 = -90 + GAP_HALF      # top-right end
    a1 = -90 - GAP_HALF      # top-left end  (=270-20=250)
    return arc_path(a0, a1, sweep=1)

def steps(horizontal=True):
    """3 ascending bars inside bowl, ascending toward the LEFT (RTL progression), standing on inner bottom edge"""
    bw = 18.0
    base_y = 172.0
    hs = [32, 50, 68]
    xs = [134, 106, 78]  # right→left ascending
    colors = [TEAL_300, TEAL_500, TEAL_600]
    out = []
    for x, h, c in zip(xs, hs, colors):
        out.append(f'<rect x="{x}" y="{base_y - h}" width="{bw}" height="{h}" rx="9" fill="{c}"/>')
    return "\n  ".join(out)

def dot(color=GOLD_500):
    x, y = pt(270)  # top center
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{DOT_R}" fill="{color}"/>'

def tail(color=NAVY):
    """م tail: descends from bottom-right of bowl (variant B)"""
    a = 45.0
    x, _ = pt(a)
    return f'<path d="M {x:.2f} 186 L {x:.2f} 208" stroke="{color}" stroke-width="{STROKE}" stroke-linecap="round" fill="none"/>'

def build(variant="light", tail_on=False):
    if variant == "light":
        ring_c, steps_c, dot_c = NAVY, None, GOLD_500
    elif variant == "dark":
        ring_c, steps_c, dot_c = NAVY_DARKBG, None, GOLD_400
    elif variant == "mono":
        ring_c, steps_c, dot_c = "#12283D", None, "#12283D"
    s = steps()
    if variant == "mono":
        # mono: bars solid dark
        s = s.replace(TEAL_300, "#12283D").replace(TEAL_500, "#12283D").replace(TEAL_600, "#12283D")
    if variant == "dark":
        s = s.replace(TEAL_300, TEAL_300).replace(TEAL_500, "#2DD4BF").replace(TEAL_600, "#14B8A6")
    t = tail(ring_c) if tail_on else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" width="240" height="240">
  <g fill="none">
    <path d="{ring_arc()}" stroke="{ring_c}" stroke-width="{STROKE}" stroke-linecap="round"/>
    {t}
  </g>
  <g>
  {s}
  </g>
  {dot(dot_c)}
</svg>'''

files = {
    "ofoq-mark.svg":            dict(variant="light", tail_on=False),
    "ofoq-mark-dark.svg":       dict(variant="dark",  tail_on=False),
    "ofoq-mark-mono.svg":       dict(variant="mono",  tail_on=False),
}
for name, kw in files.items():
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(build(**kw))
    print("wrote", name)

# favicon simplified: ring + dot only
fav = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" width="240" height="240">
  <path d="{ring_arc()}" stroke="{NAVY}" stroke-width="{STROKE}" stroke-linecap="round" fill="none"/>
  <circle cx="{pt(270)[0]:.2f}" cy="{pt(270)[1]:.2f}" r="{DOT_R}" fill="{GOLD_500}"/>
</svg>'''
with open(os.path.join(OUT, "ofoq-favicon.svg"), "w", encoding="utf-8") as f:
    f.write(fav)
print("wrote ofoq-favicon.svg")

# construction spec (for Figma rebuild documentation)
spec = {
    "canvas": "240x240",
    "rationale": "قوس الأفق (القوس المفتوح نحو القمة — أفق المعرفة المفتوح) + النقطة الذهبية (شمس الأفق وهدف الإنجاز) + ثلاث درجات صاعدة (رحلة اكتساب المهارة باتجاه القراءة العربية)",
    "ring": {"center": [120, 118], "radius": 72, "stroke": 26, "cap": "round", "color": NAVY},
    "gap": {"centerAngle": "270° (top)", "halfAngle": "20°"},
    "dot": {"position": "top center on ring centerline", "r": 15, "color": GOLD_500, "meaning": "شمس الأفق + هدف الإنجاز"},
    "steps": {"width": 18, "rx": 9, "bottomY": 172, "heights": [32, 50, 68], "xPositions": [134, 106, 78],
              "colors": [TEAL_300, TEAL_500, TEAL_600], "meaning": "تدرج المهارة — صعود نحو اليسار باتجاه القراءة RTL"},
    "gridNote": "كل القيم على شبكة 2px — قابل لإعادة البناء بدقة في Figma"
}
with open(os.path.join(OUT, "logo-construction-spec.json"), "w", encoding="utf-8") as f:
    json.dump(spec, f, ensure_ascii=False, indent=2)
print("wrote logo-construction-spec.json")
