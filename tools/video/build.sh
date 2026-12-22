#!/bin/bash
# Home page video: bash tools/video/build.sh  -> assets/video/home-wide.mp4 (16:9) + home-tall.mp4 (9:16) + posters + thumb.jpg.
# Needs node + playwright (npm i playwright), python3 + numpy + scipy, ffmpeg. Narrator lines are in vo/*.wav.
set -e
cd "$(dirname "$0")"; S=${TMPDIR:-/tmp}/calles-home; mkdir -p $S; A=../../assets/video
N=$(python3 -c "import json,re;print(int(json.loads(re.sub(r'^\s*window\.TL\s*=','',open('timeline.js').read()).strip().rstrip(';'))['DUR']*30))")
python3 sound.py $S/raw.wav vo
ffmpeg -y -loglevel error -i $S/raw.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.8:level=false" -ar 48000 $S/mix.wav
for F in wide tall; do
  [ -n "$SKIPVIDEO" ] && [ -f $S/$F.mp4 ] || FMT=$F node render.js $S/$F.mp4 $N
  ffmpeg -y -loglevel error -i $S/$F.mp4 -i $S/mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 23 -maxrate 3M -bufsize 6M -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart $A/home-$F.mp4
  ffmpeg -y -loglevel error -ss 2.8 -i $A/home-$F.mp4 -frames:v 1 -q:v 3 $A/home-$F.jpg
done
node render.js $S/thumb.png thumb && ffmpeg -y -loglevel error -i $S/thumb.png -vf scale=456:-2 -q:v 4 $A/thumb.jpg  # the picture on the "Watch the video" button
