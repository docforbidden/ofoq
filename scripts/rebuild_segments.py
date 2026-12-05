#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إعادة بناء المقاطع مع تخطي وميض SSR الافتتاحي (2.4 ثانية) ثم الدمج"""
import subprocess, os, json

W = "/home/z/my-project/video-work"
TMP = f"{W}/assemble"
OUT = "/home/z/my-project/download/OFOQ-package"
FADE = 0.4
NAVY = "0x0A1622"
SKIP = 2.4

SCENES = [("s1", 15.0), ("s2", 20.0), ("s3", 20.0), ("s4", 25.0),
          ("s5", 40.0), ("s6", 45.0), ("s7", 35.0), ("s8", 30.0), ("s9", 10.0)]

def run(cmd, label):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"[{label}] FAIL: {r.stderr[-400:]}")
        raise SystemExit(1)
    print(f"[{label}] OK")

for key, dur in SCENES:
    skip = 0.0 if key in ("s1", "s9") else SKIP
    fade_out_st = max(0.0, dur - FADE)
    vf = (f"fps=30,scale=1600:900:flags=lanczos,setsar=1,"
          f"fade=t=in:st=0:d={FADE}:color={NAVY},"
          f"fade=t=out:st={fade_out_st:.3f}:d={FADE}:color={NAVY},"
          f"tpad=stop_mode=clone:stop_duration=120")
    run(["ffmpeg", "-y", "-v", "error", "-nostdin",
         "-ss", f"{skip}", "-i", f"{W}/recordings/{key}.webm",
         "-vf", vf, "-t", f"{dur:.3f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-an",
         f"{TMP}/{key}.mp4"], key)

with open(f"{TMP}/list.txt", "w") as f:
    for key, _ in SCENES:
        f.write(f"file '{TMP}/{key}.mp4'\n")
run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-f", "concat", "-safe", "0",
     "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/video-240.mp4"], "concat")

final = f"{OUT}/OFOQ-App-Demo-4min.mp4"
run(["ffmpeg", "-y", "-v", "error", "-nostdin",
     "-i", f"{TMP}/video-240.mp4", "-i", f"{TMP}/audio-240.m4a",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
     "-metadata", "title=OFOQ | محاكاة التطبيق الكاملة (4 دقائق)",
     "-metadata", "artist=OFOQ Design Team", final], "mux")

r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size",
                    "-of", "json", final], capture_output=True, text=True)
info = json.loads(r.stdout)["format"]
print(f"FINAL: {float(info['duration']):.2f}s  {int(info['size'])/1e6:.1f}MB")
