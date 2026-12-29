#!/usr/bin/env bash
# snapall.sh scene "t1 t2 ..." -> snaps/sheetN.jpg
cd "$(dirname "$0")"; n=$1; shift; rm -f snaps/s${n}_*.jpg; python3 stage.py $n && NODE_PATH=$(npm root -g) node snap.js $n $@
python3 - $n $@ <<'P'
import sys
from PIL import Image
n,ts=sys.argv[1],sys.argv[2:];c=6;r=-(-len(ts)//c);b=Image.new("RGB",(c*270,r*480))
for i,t in enumerate(ts): b.paste(Image.open(f"snaps/s{n}_{float(t):.2f}.jpg").resize((266,473)),(i%c*270,i//c*480))
b.save(f"snaps/sheet{n}.jpg",quality=88)
P
