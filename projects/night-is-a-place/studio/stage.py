#!/usr/bin/env python3
"""stage.py N -> build/sN : wrap scenes/sceneN.js into a standalone HyperFrames project."""
import json, os, shutil, sys
from PIL import Image
from timing import DUR
H = os.path.dirname(os.path.abspath(__file__)); n = sys.argv[1]; D = DUR[int(n) - 1]; B = f"{H}/build/s{n}"; os.makedirs(B, exist_ok=True)
js = open(f"{H}/scenes/scene{n}.js").read()
open(f"{B}/index.html", "w").write(f"""<!doctype html>
<html lang="en" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script><script src="sizes.js"></script><script src="assets/kit.js"></script><link rel="stylesheet" href="assets/kit.css" /></head>
<body><div id="root" data-composition-id="s{n}" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
<div class="frame clip" data-start="0" data-duration="{D}"><div class="grade"><div id="cam" style="width:1080px;height:1920px"></div></div>
<div class="overlay leak"></div><div class="overlay vignette"></div>
<img class="overlay grain" src="assets/grain_0.png" /><img class="overlay grain" src="assets/grain_1.png" /><img class="overlay grain" src="assets/grain_2.png" />
</div></div><script>
const tl = gsap.timeline({{ paused: true }});
const set0 = tl.set.bind(tl); tl.set = function (e, v, t) {{ if (t === 0) {{ gsap.set(e, v); return tl; }} return set0(e, v, t); }};
{js}
K.centre();
K.boil(tl, ".boil", {{ seed: {n}, to: {D} }});
K.finish("s{n}", tl, {D});
</script></body></html>""")
shutil.copy(f"{H}/scenes/hyperframes.json", B); json.dump({"id": f"s{n}", "name": f"scene{n}"}, open(f"{B}/meta.json", "w"))
S = f"{H}/scenes/assets"; open(f"{B}/sizes.js", "w").write("window.SIZES=" + json.dumps({f: Image.open(f"{S}/{f}").size for f in sorted(os.listdir(S)) if f.endswith(".png")}))
A = f"{B}/assets"
if os.path.islink(A): os.unlink(A)
shutil.rmtree(A, ignore_errors=True); shutil.copytree(f"{H}/scenes/assets", A, copy_function=os.link)  # hard links: the renderer does not follow symlinks
