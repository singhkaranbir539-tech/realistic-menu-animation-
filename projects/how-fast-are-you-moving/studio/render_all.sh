#!/usr/bin/env bash
# render_all.sh 1 2 3 ... -> renders/block0N.mp4 (1080x1920, 30 fps)
cd "$(dirname "$0")"; mkdir -p renders
export HYPERFRAMES_BROWSER_PATH="${HYPERFRAMES_BROWSER_PATH:-/opt/pw-browsers/chromium}" PRODUCER_HEADLESS_SHELL_PATH="${PRODUCER_HEADLESS_SHELL_PATH:-/opt/pw-browsers/chromium}"
for n in "$@"; do
  python3 stage.py "$n"
  (cd build/s$n && ../../node_modules/.bin/hyperframes render -o ../../renders/block0$n.mp4 -f 30 -w 4 -q delivery --crf 14 --quiet > ../../renders/log$n.txt 2>&1); echo "scene $n exit $?"
done
