#!/usr/bin/env bash
# Join scenes, burn captions, mix narration over side-chained music + effects, master to -14 LUFS.
set -euo pipefail
H="$(cd "$(dirname "$0")" && pwd)"; P="$(dirname "$H")"; cd "$P"; W="$H/renders"; N=8; T=$(cd "$H" && python3 -c "import timing;print(timing.TOTAL)")
: > "$W/list.txt"; vin=(); f=""; m=""
for n in $(seq $N); do echo "file 'block0$n.mp4'" >> "$W/list.txt"; vin+=(-i "voice/tight0$n.wav"); d=$(cd "$H" && python3 -c "import timing;print(int((timing.START[$n-1]+timing.DELAY[$n-1])*1000))"); f+="[$((n-1)):a]aresample=48000,adelay=$d:all=1[v$n];"; m+="[v$n]"; done
ffmpeg -v error -y "${vin[@]}" -i "$H/sfx/music.wav" -i "$H/sfx/fx.wav" -filter_complex "$f${m}amix=$N:normalize=0:duration=longest,highpass=f=75,equalizer=f=240:t=q:w=1:g=-1.5,equalizer=f=3600:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2,aformat=channel_layouts=stereo,apad,atrim=0:$T,asplit=3[vo][k1][k2];
[$N:a][k1]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350[mu];[$((N+1)):a][k2]sidechaincompress=threshold=0.04:ratio=2.5:attack=8:release=200[fx];
[vo]volume=1.5[vv];[mu]volume=0.50[mm];[fx]volume=0.60[ff];[vv]asplit[vv1][vs];[mm][ff]amix=2:normalize=0,asplit[bed][bs];[vv1][bed]amix=2:normalize=0[out]" -map "[out]" -t $T "$W/mix.wav" -map "[vs]" -t $T "$W/stem_voice.wav" -map "[bs]" -t $T "$W/stem_bed.wav"
J=$(ffmpeg -hide_banner -i "$W/mix.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -i "$W/mix.wav" -map 0:v -map 1:a -vf "ass=captions.ass" -c:v libx264 -preset medium -crf 18 -maxrate 9M -bufsize 18M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 -c:a aac -b:a 256k -t $T -movflags +faststart final.mp4
ls -la final.mp4
