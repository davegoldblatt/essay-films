#!/bin/bash
# event logs -> foley -> music -> concat -> mux -> checks. Run from src/ after every scene has rendered.
set -e -o pipefail
cd "$(dirname "$0")"
python3 render.py order > /dev/null
python3 render.py events > /dev/null
python3 sound.py | tail -1
python3 music.py | tail -1
cd ../out
for n in $(python3 -c "import json;print(' '.join(json.load(open('order.json'))))"); do [ -f $n.mp4 ] || { echo "missing $n.mp4"; exit 1; }; done
ffmpeg -nostdin -y -loglevel error -f concat -safe 0 -i list.txt -c copy silent.mp4
ffmpeg -nostdin -y -loglevel error -i silent.mp4 -i final.wav -map 0:v -map 1:a -c:v copy \
  -af "volume=3dB,alimiter=limit=0.84:level=disabled:attack=2:release=60" -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart master.part.mp4
mv master.part.mp4 aeon_master_v2.mp4
ffmpeg -nostdin -v error -xerror -i aeon_master_v2.mp4 -f null - 2>&1 | tail -2
ffprobe -v error -show_entries format=duration,size -of default=nw=1 aeon_master_v2.mp4 | tr '\n' ' '; echo
ffmpeg -nostdin -hide_banner -nostats -i aeon_master_v2.mp4 -af ebur128=peak=true -vn -f null - 2>&1 | tail -12 | grep -E '^ +(I|LRA|Peak):' | tr -s ' ' | tr '\n' ' '; echo
