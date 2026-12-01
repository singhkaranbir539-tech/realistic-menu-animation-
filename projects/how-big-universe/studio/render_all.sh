#!/usr/bin/env bash
cd "$(dirname "$0")"
for n in "$@"; do
  B=$(./stage.sh $n)
  (cd "$B" && npx hyperframes render -o ../../renders/block0$n.mp4 -f 30 -w 4 -q delivery --crf 14 --quiet > ../../renders/log$n.txt 2>&1)
  echo "scene $n exit $?"
done
