"""YouTube thumbnail (1280x720): own ray-traced black hole + user's astronaut cutout + bold title."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render.core import Ctx, finish, font_path, ROOT
from render.blackhole import render_bh
from render.stills import fg_mask, cleaned

W, H = 2560, 1440
ctx = Ctx(W, H)
bh = render_bh(ctx, 3.0, cam_r=58, incl_deg=84.5, azim=0.1, vfov=24, r_in=4.4, r_out=26, disk_gain=1.25, doppler=0.6, yaw=-0.13)
bg = finish(bh, ctx, 0, "hole", exposure=1.25, bloom_amt=0.6, grain=0.0)
img = Image.fromarray((bg * 255).astype(np.uint8))

# astronaut from the supplied still, full height, soft-faded into the black hole on the right
src = cleaned("astronaut_falling.png")
x0, x1 = 0, 1000
a = (np.clip(src[:, x0:x1], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
s_ = H / a.shape[0]
a = cv2.resize(a, (int(a.shape[1] * s_), H), interpolation=cv2.INTER_LANCZOS4)
fade = np.clip((a.shape[1] * 0.97 - np.arange(a.shape[1])) / (a.shape[1] * 0.35), 0, 1) ** 1.5
alpha = (np.tile(fade[None, :], (H, 1)) * 255).astype(np.uint8)
astro = Image.fromarray(a).convert("RGBA"); astro.putalpha(Image.fromarray(alpha))
img = img.convert("RGBA")
img.alpha_composite(astro, (0, 0))

# darken behind text for readability
grad = np.zeros((H, W, 4), np.uint8)
xs = np.linspace(0, 1, W)[None, :]
grad[..., 3] = (np.clip((xs - 0.45) / 0.3, 0, 1) * 150).astype(np.uint8)
img.alpha_composite(Image.fromarray(grad))

d = ImageDraw.Draw(img)
def txt(text, xy, size, fill, weight="Black", stroke=10, anchor="ra"):
    f = ImageFont.truetype(font_path(weight, True), size)
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
R = W - 90
txt("1 HOUR", (R, 150), 250, (255, 255, 255))
txt("= 7 YEARS?", (R, 420), 230, (255, 196, 64))
txt("THE REAL SCIENCE OF", (R, 1110), 96, (230, 230, 230), "Bold", 7)
txt("INTERSTELLAR", (R, 1215), 150, (255, 255, 255), "Black", 9)
out = img.convert("RGB").resize((1280, 720), Image.LANCZOS)
os.makedirs(f"{ROOT}/output", exist_ok=True)
out.save(f"{ROOT}/output/YouTube_Thumbnail_1280x720.jpg", quality=93)
print("saved")
