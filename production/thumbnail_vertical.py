"""Vertical Shorts thumbnail (1080x1920): own ray-traced black hole (top) + user's astronaut (bottom) + bold title."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render.core import Ctx, finish, font_path, ROOT
from render.stills import cleaned
from render.blackhole import render_bh

W, H = 2160, 3840
ctx = Ctx(W, H)
bh = render_bh(ctx, 3.0, cam_r=58, incl_deg=84.5, azim=0.1, vfov=30, r_in=4.4, r_out=26, disk_gain=1.25, doppler=0.6, pitch=-0.24)
img = Image.fromarray((finish(bh, ctx, 0, "hole", exposure=1.25, bloom_amt=0.6, grain=0.0) * 255).astype(np.uint8)).convert("RGBA")

# astronaut still in the lower half, faded upward into the black hole
src = cleaned("astronaut_falling.png")
a = (np.clip(src[:, 0:1100], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
s = W / a.shape[1]
a = cv2.resize(a, (W, int(a.shape[0] * s)), interpolation=cv2.INTER_LANCZOS4)
h = a.shape[0]
fade = np.clip(np.arange(h) / (h * 0.45), 0, 1) ** 1.4
alpha = (np.tile(fade[:, None], (1, W)) * 255).astype(np.uint8)
astro = Image.fromarray(a).convert("RGBA"); astro.putalpha(Image.fromarray(alpha))
img.alpha_composite(astro, (0, H - h))

# subtle dark band behind the title for legibility
band = np.zeros((H, W, 4), np.uint8)
ys = np.arange(H)[:, None]
band[..., 3] = (np.exp(-((ys - H * 0.50) / (H * 0.11)) ** 2) * 130).astype(np.uint8)
img.alpha_composite(Image.fromarray(band))

d = ImageDraw.Draw(img)
def txt(text, y, size, fill, weight="Black", stroke=14):
    f = ImageFont.truetype(font_path(weight, True), size)
    d.text((W / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor="mm")
# keep text inside the Shorts safe area (avoid top 12% and bottom 20%)
txt("1 HOUR", H * 0.425, 330, (255, 255, 255))
txt("= 7 YEARS?", H * 0.505, 290, (255, 196, 64))
txt("THE REAL SCIENCE OF", H * 0.585, 120, (235, 235, 235), "Bold", 9)
txt("INTERSTELLAR", H * 0.63, 190, (255, 255, 255), "Black", 12)
img.convert("RGB").resize((1080, 1920), Image.LANCZOS).save(f"{ROOT}/output/Shorts_Thumbnail_1080x1920.jpg", quality=93)
print("saved")
