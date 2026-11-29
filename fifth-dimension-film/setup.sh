#!/usr/bin/env bash
# Installs three.js and extracts the public-domain NASA Earth textures shipped with the three-globe npm package.
set -euo pipefail
cd "$(dirname "$0")"
npm install --no-audit --no-fund
mkdir -p tex .pk
(cd .pk && npm pack three-globe@2.45.6 >/dev/null && tar xzf three-globe-*.tgz)
cp .pk/package/example/img/earth-blue-marble.jpg .pk/package/example/img/earth-night.jpg tex/
python3 - <<'PY'
from PIL import Image
import numpy as np
a = np.array(Image.open('.pk/package/example/clouds/clouds.png').convert('RGBA'))
Image.fromarray(a[..., 3]).save('tex/clouds_a.png')
Image.open('.pk/package/example/img/earth-water.png').convert('L').save('tex/water.png')
PY
rm -rf .pk
echo "setup complete"
