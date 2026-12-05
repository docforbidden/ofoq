#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تجميع فيديو OFOQ النهائي — 240.0 ثانية بالضبط"""
import subprocess, os, json

W = "/home/z/my-project/video-work"
OUT = "/home/z/my-project/download/OFOQ-package"
TMP = f"{W}/assemble"
os.makedirs(TMP, exist_ok=True)
FADE = 0.4
NAVY = "0x0A1622"

SCENES = [  # (المفتاح، المدة، بداية التعليق داخل المشهد)
    ("s1", 15.0, 0.30), ("s2", 20.0, 0.90), ("s3", 20.0, 0.90), ("s4", 25.0, 0.90),
    ("s5", 40.0, 0.90), ("s6", 45.0, 0.90), ("s7", 35.0, 0.70), ("s8", 30.0, 0.90), ("s9", 10.0, 0.35),
]

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-1200:])
    return r

# 1) مقاطع بالمدة الدقيقة مع تلاشٍ
for key, dur, lead in SCENES:
    fade_out_st = max(0, dur - FADE)
    vf = (f"fps=30,scale=1600:900:flags=lanczos,setsar=1,"
          f"fade=t=in:st=0:d={FADE}:color={NAVY},"
          f"fade=t=out:st={fade_out_st:.3f}:d={FADE}:color={NAVY},"
          f"tpad=stop_mode=clone:stop_duration=60")
    run(["ffmpeg","-y","-v","error","-i",f"{W}/recordings/{key}.webm",
         "-vf", vf, "-t", f"{dur:.3f}",
         "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-an",
         f"{TMP}/{key}.mp4"])
    print(f"[{key}] segment {dur}s ✓")

# 2) دمج الفيديو
with open(f"{TMP}/list.txt","w") as f:
    for key,_,_ in SCENES:
        f.write(f"file '{TMP}/{key}.mp4'\n")
run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",f"{TMP}/list.txt",
     "-c","copy",f"{TMP}/video-240.mp4"])
print("video concat ✓")

# 3) المسار الصوتي: تعليقات في نقاطها الدقيقة — الرسم يُكتب في ملف (الفلتر المضمّن يفشل عند 9 مدخلات)
inputs, filters, labels = [], [], []
offset = 0.0
for key, dur, lead in SCENES:
    start = round(offset + lead, 3)
    inputs += ["-i", f"{W}/audio/vo-{key}.mp3"]
    ms = int(start * 1000)
    idx = len(labels)
    filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a{idx}]")
    labels.append(f"[a{idx}]")
    offset += dur
fc = ";".join(filters) + ";" + "".join(labels) + f"amix=inputs={len(labels)}:duration=longest:normalize=0[mix];[mix]alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=11[out]"
with open(f"{TMP}/audio-graph.txt","w") as f:
    f.write(fc)
run(["ffmpeg","-y","-v","error",*inputs,
     "-filter_complex_script", f"{TMP}/audio-graph.txt", "-map","[out]","-t","240",
     "-ar","48000","-ac","2", f"{TMP}/audio-240.m4a"])
print("audio mix ✓")

# 4) الدمج النهائي
final = f"{OUT}/OFOQ-App-Demo-4min.mp4"
run(["ffmpeg","-y","-v","error","-i",f"{TMP}/video-240.mp4","-i",f"{TMP}/audio-240.m4a",
     "-c:v","copy","-c:a","aac","-b:a","192k","-shortest",
     "-metadata","title=OFOQ | أفق — محاكاة التطبيق الكاملة (4 دقائق)",
     "-metadata","artist=OFOQ Design Team", final])

r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,size","-of","json",final],
                   capture_output=True, text=True)
info = json.loads(r.stdout)["format"]
print(f"FINAL: {final}")
print(f"duration={float(info['duration']):.2f}s size={int(info['size'])/1e6:.1f}MB")
