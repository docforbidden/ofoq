#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بناء المسار الصوتي (تعليق عربي عند نقاطه الدقيقة) ودمج الفيديو النهائي"""
import subprocess, os, json

W = "/home/z/my-project/video-work"
TMP = f"{W}/assemble"
OUT = "/home/z/my-project/download/OFOQ-package"
LB, RB = chr(91), chr(93)

SCENES = [("s1",15.0,0.30),("s2",20.0,0.90),("s3",20.0,0.90),("s4",25.0,0.90),
          ("s5",40.0,0.90),("s6",45.0,0.90),("s7",35.0,0.70),("s8",30.0,0.90),("s9",10.0,0.35)]

def run(cmd, label):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"[{label}] FAIL:\n{r.stderr[-700:]}")
        raise SystemExit(1)
    print(f"[{label}] OK")

# 1) المسار الصوتي
inputs, lines, labels, offset = [], [], [], 0.0
for key, dur, lead in SCENES:
    start = round(offset + lead, 3)
    inputs += ["-i", f"{W}/audio/vo-{key}.mp3"]
    ms = int(start * 1000)
    idx = len(labels)
    lines.append(f"{LB}{idx}:a{RB}aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}{LB}a{idx}{RB}")
    labels.append(f"{LB}a{idx}{RB}")
    offset += dur
mixl = LB + "mix" + RB
graph = (";".join(lines) + ";" + "".join(labels)
         + f"amix=inputs={len(labels)}:duration=longest:normalize=0{mixl}"
         + f";{mixl}alimiter=limit=0.95{LB}out{RB}")
open(f"{TMP}/audio-graph.txt", "w").write(graph)

run(["ffmpeg", "-y", "-v", "error", *inputs,
     "-filter_complex_script", f"{TMP}/audio-graph.txt",
     "-map", f"{LB}out{RB}", "-t", "240", "-ar", "48000", "-ac", "2",
     f"{TMP}/audio-240.m4a"], "audio-mix")

# 2) الدمج النهائي
final = f"{OUT}/OFOQ-App-Demo-4min.mp4"
run(["ffmpeg", "-y", "-v", "error",
     "-i", f"{TMP}/video-240.mp4", "-i", f"{TMP}/audio-240.m4a",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
     "-metadata", "title=OFOQ | " + "أفق" + " — محاكاة التطبيق الكاملة (4 دقائق)",
     "-metadata", "artist=OFOQ Design Team", final], "final-mux")

r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                    "format=duration,size", "-of", "json", final], capture_output=True, text=True)
info = json.loads(r.stdout)["format"]
print(f"FINAL duration={float(info['duration']):.2f}s size={int(info['size'])/1e6:.1f}MB")
print("DONE")
