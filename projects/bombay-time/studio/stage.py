#!/usr/bin/env python3
"""stage.py N -> build/sN : wrap scenes/sceneN.js into a standalone HyperFrames project."""
import json, os, shutil, sys
from PIL import Image
from timing import DUR
H = os.path.dirname(os.path.abspath(__file__)); n = sys.argv[1]; D = DUR[int(n) - 1]; B = f"{H}/build/s{n}"; os.makedirs(B, exist_ok=True)
js = open(f"{H}/scenes/scene{n}.js").read()
open(f"{B}/index.html", "w").write(f"""<!doctype html>
<html lang="en" data-resolution="landscape"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1920, height=1080" />
<script src="assets/gsap.min.js"></script><script src="assets/sizes.js"></script><script src="assets/kit.js"></script><script src="assets/night.js"></script><link rel="stylesheet" href="assets/kit.css" /></head>
<body><div id="root" data-composition-id="s{n}" data-start="0" data-duration="{D}" data-width="1920" data-height="1080">
<div class="frame clip" data-start="0" data-duration="{D}"><div class="grade"><div id="cam" style="width:1920px;height:1080px"></div></div>
<div class="overlay leak"></div><div class="overlay vignette"></div>
<img class="overlay grain" src="assets/grain_0.png" /><img class="overlay grain" src="assets/grain_1.png" /><img class="overlay grain" src="assets/grain_2.png" />
</div></div><script>
const tl = gsap.timeline({{ paused: true }});
{js}
K.boil(tl, ".boil", {{ seed: {n}, to: {D} }});
K.finish("s{n}", tl, {D});
</script></body></html>""")
shutil.copy(f"{H}/scenes/hyperframes.json", B); json.dump({"id": f"s{n}", "name": f"scene{n}"}, open(f"{B}/meta.json", "w"))
S = f"{H}/scenes/assets"; tmp = f"{S}/.sizes{n}"; open(tmp, "w").write("window.SIZES=" + json.dumps({f: Image.open(f"{S}/{f}").size for f in sorted(os.listdir(S)) if f.endswith(".png")}) + ";window.ANCH=" + json.dumps({f[:-12]: json.load(open(f"{H}/geo/{f}")) for f in sorted(os.listdir(f"{H}/geo")) if f.endswith(".anchor.json")})); os.replace(tmp, f"{S}/sizes.js")
A = f"{B}/assets"
if os.path.islink(A): os.unlink(A)
shutil.rmtree(A, ignore_errors=True); shutil.copytree(f"{H}/scenes/assets", A, copy_function=os.link, ignore=shutil.ignore_patterns(".sizes*"))  # hard links: the renderer does not follow symlinks
