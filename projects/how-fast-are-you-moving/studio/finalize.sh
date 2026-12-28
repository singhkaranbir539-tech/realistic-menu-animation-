#!/usr/bin/env bash
# Join scenes, burn captions, mix narration over side-chained music + effects, master to -14 LUFS.
set -euo pipefail
H="$(cd "$(dirname "$0")" && pwd)"; P="$(dirname "$H")"; cd "$P"; W="$H/renders"
for n in 1 2 3 4 5 6; do echo "file 'block0$n.mp4'"; done > "$W/list.txt"
vin=(); f=""; for n in 1 2 3 4 5 6; do vin+=(-i "voice/block0$n.mp3"); d=$(( (n-1)*10000+250 )); f+="[$((n-1)):a]aresample=48000,adelay=$d:all=1[v$n];"; done
ffmpeg -v error -y "${vin[@]}" -i "$H/sfx/music.wav" -i "$H/sfx/fx.wav" -filter_complex "$f[v1][v2][v3][v4][v5][v6]amix=6:normalize=0:duration=longest,highpass=f=70,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3800:t=q:w=1:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2,aformat=channel_layouts=stereo,apad,atrim=0:60,asplit=3[vo][k1][k2];
[6:a][k1]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350[mu];[7:a][k2]sidechaincompress=threshold=0.04:ratio=2.5:attack=8:release=200[fx];
[vo]volume=1.5[vv];[mu]volume=0.62[mm];[fx]volume=0.75[ff];[vv][mm][ff]amix=3:normalize=0[out]" -map "[out]" -t 60 "$W/mix.wav"
J=$(ffmpeg -hide_banner -i "$W/mix.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -i "$W/mix.wav" -map 0:v -map 1:a -vf "ass=captions.ass" -c:v libx264 -preset slow -crf 17 -maxrate 11M -bufsize 22M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 -c:a aac -b:a 256k -t 60 -movflags +faststart final.mp4
ls -la final.mp4
