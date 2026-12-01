#!/usr/bin/env bash
# stage.sh N  -> builds build/sN as a standalone HyperFrames project for scene N
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
n=$1; B="$HERE/build/s$n"
mkdir -p "$B"
cp "$HERE/scenes/scene$n.html" "$B/index.html"
cp "$HERE/scenes/hyperframes.json" "$B/"
echo "{\"id\":\"s$n\",\"name\":\"scene$n\"}" > "$B/meta.json"
rm -rf "$B/assets"; cp -r "$HERE/scenes/assets" "$B/assets"
echo "$B"
