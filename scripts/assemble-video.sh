#!/bin/bash
# ============================================================
# مونتاج الفيديو التوضيحي النهائي:
# 1) تحويل تسجيل webm إلى mp4 (h264 30fps)
# 2) إلحاق بطاقة الختام (8 ثوانٍ)
# 3) مزج فقرات السرد التسع عند بداية مشاهد الموجّهة من scenes.json
# الناتج: download/فيديو-توضيحي-تطبيق-أفق.mp4 (≈3:45)
# تشغيل: bash scripts/assemble-video.sh
# ============================================================
set -e
A="/home/z/my-project/scripts/video-assets"
D="/home/z/my-project/download"
WEBM=$(ls "$A"/recording/*.webm | head -1)
OUT="$D/فيديو-توضيحي-تطبيق-أفق.mp4"

echo "== 1) تحويل التسجيل =="
ffmpeg -y -v error -i "$WEBM" -vf "fps=30,scale=1280:720" -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p "$A/rec.mp4"

echo "== 2) بطاقة الختام + مزج السرد =="
# بدايات المشاهد (ms): s1 3500 s2 31520 s3 56400 s4 86980 s5 108440 s6 137740 s7 160980 s8 180030 s9 198090
# إزاحة +1200ms لكل فقرة بعد انتقال المشهد
ffmpeg -y -v error \
  -i "$A/rec.mp4" \
  -loop 1 -t 8 -i "$A/endcard.png" \
  -i "$A/narration/seg1.mp3" -i "$A/narration/seg2.mp3" -i "$A/narration/seg3.mp3" \
  -i "$A/narration/seg4.mp3" -i "$A/narration/seg5.mp3" -i "$A/narration/seg6.mp3" \
  -i "$A/narration/seg7.mp3" -i "$A/narration/seg8.mp3" -i "$A/narration/seg9.mp3" \
  -filter_complex "\
[1:v]scale=1280:720,fps=30,format=yuv420p,fade=in:st=0:d=0.8,fade=out:st=7.2:d=0.8[ec];\
[0:v][ec]concat=n=2:v=1:a=0[vout];\
[2:a]adelay=4700:all=1[a1];[3:a]adelay=32720:all=1[a2];[4:a]adelay=57600:all=1[a3];\
[5:a]adelay=88180:all=1[a4];[6:a]adelay=109640:all=1[a5];[7:a]adelay=138940:all=1[a6];\
[8:a]adelay=162180:all=1[a7];[9:a]adelay=181230:all=1[a8];[10:a]adelay=199290:all=1[a9];\
[a1][a2][a3][a4][a5][a6][a7][a8][a9]amix=inputs=9:normalize=0,apad,afade=out:st=220:d=3[aout]" \
  -map "[vout]" -map "[aout]" \
  -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p \
  -c:a aac -b:a 160k \
  -shortest "$OUT"

echo "== 3) النتيجة =="
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$OUT"
echo "DONE: $OUT"
