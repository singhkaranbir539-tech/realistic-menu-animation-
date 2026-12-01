#!/usr/bin/env bash
# Mux SFX beds into rendered scenes, assemble with narration, burn captions, normalise loudness.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; PROJ="$(dirname "$HERE")"
for n in 1 2 3 4 5 6; do
  ffmpeg -v error -y -i "$HERE/renders/block0$n.mp4" -i "$HERE/sfx/block0$n.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t 10 "$PROJ/clips/block0$n.mp4"
done
bash "$PROJ/../../assemble.sh" "$PROJ"
cd "$PROJ"
ffmpeg -v error -y -i final.mp4 -vf "ass=captions.ass" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:a aac -b:a 192k -ar 48000 -movflags +faststart final_tmp.mp4
mv final_tmp.mp4 final.mp4
ls -la final.mp4
