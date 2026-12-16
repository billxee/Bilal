#!/bin/bash
# Render the v2 short: build page + audio, capture in parallel, join, mux.  Output: out/EP001-short-v2-1080p.mp4
set -e
cd "$(dirname "$0")/.."
python3 src/motion_build.py
[ -f render/motion/mix.wav ] || python3 src/motion_audio.py
TOTAL=$(python3 -c "import json;print(json.load(open('render/motion/timeline.json'))['total'])")
N=$(python3 -c "import math;print(math.ceil($TOTAL*30))")
W=${WORKERS:-4}; STEP=$(( (N + W - 1) / W ))
rm -f render/motion/seg_*.mp4
for i in $(seq 0 $((W-1))); do
  A=$((i*STEP)); B=$(( (i+1)*STEP )); [ $B -gt $N ] && B=$N
  node src/motion_capture.js render/motion/index.html render/motion/seg_$i.mp4 $A $B > render/motion/seg_$i.log 2>&1 &
done
wait
: > render/motion/segs.txt
for i in $(seq 0 $((W-1))); do echo "file 'seg_$i.mp4'" >> render/motion/segs.txt; done
ffmpeg -y -v error -f concat -safe 0 -i render/motion/segs.txt -i render/motion/mix.wav -map 0:v -map 1:a -c:v copy \
  -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart render/motion/master.mp4
# delivery encode (CRF 21 slow: ~120 MB, visually identical to the CRF 17 capture)
ffmpeg -y -v error -i render/motion/master.mp4 -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart out/EP001-short-v2-1080p.mp4
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact out/EP001-short-v2-1080p.mp4
