#!/usr/bin/env python3
"""Hi-res collage cutouts from real NASA/ESA imagery (studio/nasa/*) -> scenes/assets.

Overrides the procedural space art from make_assets.py with real photography,
generated larger than display size so nothing is upscaled on screen.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import make_assets as M

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "nasa")
OUT = M.OUT


def load(name):
    for ext in (".jpg", ".png"):
        p = os.path.join(SRC, name + ext)
        if os.path.exists(p):
            return Image.open(p).convert("RGB")
    raise FileNotFoundError(name)


def crop_box(im, cx, cy, w, h):
    """Crop around a centre given as fractions, size in fractions of width."""
    W, H = im.size
    pw, ph = int(w * W), int(h * W)
    x0 = int(cx * W - pw / 2)
    y0 = int(cy * H - ph / 2)
    x0 = max(0, min(W - pw, x0))
    y0 = max(0, min(H - ph, y0))
    return im.crop((x0, y0, x0 + pw, y0 + ph))


def grade(im, sat=1.18, con=1.08, bright=1.03):
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Contrast(im).enhance(con)
    return ImageEnhance.Brightness(im).enhance(bright)


def print_texture(arr, rng, amt=0.06):
    """Subtle printed-photo feel: fine grain + faint halftone, so photos sit in the paper world."""
    h, w = arr.shape[:2]
    g = M.fbm(h, w, 2, 1, rng)
    dots = M.halftone(h, w, 7, math.radians(45), np.clip(arr.mean(axis=2), 0, 1) * 0.9)
    arr = arr * (1 - amt + 2 * amt * g[..., None])
    arr = arr * (1 - 0.07 * (1 - dots[..., None]))
    return np.clip(arr, 0, 1)


def photo_cutout(im, size, name, seed, border=None, circle=False):
    im = grade(im).resize(size, Image.LANCZOS)
    arr = np.asarray(im, np.float32) / 255
    rng = np.random.default_rng(seed)
    arr = print_texture(arr, rng)
    b = border or max(14, int(min(size) * 0.045))
    if circle:
        h, w = arr.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt((xx - w / 2) ** 2 + (yy - h / 2) ** 2)
        a = np.clip((w / 2 - 3 - r) / 1.5, 0, 1)
        M.cutout(arr, name, seed, border=b, round_alpha=a, pad_shape="circle")
    else:
        M.cutout(arr, name, seed, border=b)


def soft_galaxy(im, size, name, gain=1.5):
    """Borderless galaxy with luminance alpha (for confetti / small sprites)."""
    im = grade(im, 1.3, 1.15).resize((size, size), Image.LANCZOS)
    rgb = np.asarray(im, np.float32) / 255
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    fall = np.clip(1 - np.sqrt((xx - size / 2) ** 2 + (yy - size / 2) ** 2) / (size / 2), 0, 1) ** 0.5
    a = np.clip(rgb.max(axis=2) * gain - 0.05, 0, 1) * fall
    col = np.clip(rgb / np.maximum(rgb.max(axis=2, keepdims=True), 1e-3) * 0.55 + rgb * 0.6, 0, 1)
    M.save(M.to_img(col, a), name)


def main():
    print("photo assets ->", OUT)
    barred, m51, sun, whirl, somb = load("barred"), load("m51"), load("sunflower"), load("whirlpool"), load("sombrero")
    carina, udf, xdf, legion = load("carina"), load("deep_udf"), load("deep_xdf"), load("deep_legion")
    earth, moon = load("earth"), load("moon")

    # hero galaxies / nebulae (square cutouts)
    photo_cutout(crop_box(barred, 0.5, 0.5, 0.55, 0.55), (900, 900), "galaxy_a.png", 42)
    photo_cutout(crop_box(m51, 0.5, 0.55, 0.92, 0.92), (820, 820), "galaxy_b.png", 44)
    photo_cutout(crop_box(somb, 0.5, 0.5, 0.56, 0.56), (640, 640), "galaxy_c.png", 46)
    photo_cutout(crop_box(carina, 0.42, 0.55, 0.46, 0.56), (900, 1090), "nebula_a.png", 48)
    photo_cutout(crop_box(carina, 0.62, 0.55, 0.55, 0.55), (820, 820), "nebula_b.png", 50)
    photo_cutout(crop_box(legion, 0.5, 0.5, 0.75, 0.98), (760, 1000), "starfield.png", 58)
    # Earth and Moon (circles)
    photo_cutout(crop_box(earth, 0.5, 0.5, 0.86, 0.86), (720, 720), "earth.png", 54, circle=True)
    photo_cutout(crop_box(moon, 0.5, 0.5, 0.82, 0.82), (720, 720), "moon.png", 52, circle=True)

    # galaxy sprites for the bubble confetti
    sprites = [crop_box(barred, 0.5, 0.5, 0.5, 0.5), crop_box(m51, 0.5, 0.6, 0.9, 0.9), crop_box(sun, 0.5, 0.5, 1.0, 1.0),
               crop_box(whirl, 0.5, 0.5, 1.0, 1.0), crop_box(somb, 0.5, 0.5, 0.5, 0.5), crop_box(whirl, 0.5, 0.5, 1.0, 1.0).transpose(Image.FLIP_LEFT_RIGHT).rotate(70)]
    for i, s in enumerate(sprites):
        soft_galaxy(s, 160, f"mini_galaxy_{i}.png")

    # the observable-universe bubble: a disc of the Hubble Ultra Deep Field
    rng = np.random.default_rng(61)
    S = 1600
    field = grade(crop_box(udf, 0.5, 0.5, 0.88, 0.88), 1.25, 1.1, 1.1).resize((S, S), Image.LANCZOS)
    f = np.asarray(field, np.float32) / 255
    f = np.clip(f * 0.85 + M.NAVY * 0.35, 0, 1)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    rr = np.sqrt((xx - S / 2) ** 2 + (yy - S / 2) ** 2)
    n = M.fbm(S, S, 60, 4, rng) * 28
    alpha = np.clip((S / 2 - 6 - rr - n) / 1.5, 0, 1)
    inner = np.clip((S / 2 - 52 - rr - n) / 1.5, 0, 1)
    tex = M.paper_texture(S, S, rng, 0.6)
    rgb = M.WHITE * tex[..., None] * (1 - inner[..., None]) + f * inner[..., None]
    M.save(M.to_img(rgb, alpha), "bubble.png")

    # pages of universe: torn sheets of real deep fields
    for i, (src, cx, cy) in enumerate([(xdf, 0.5, 0.5), (udf, 0.3, 0.35), (legion, 0.5, 0.5)]):
        rng = np.random.default_rng(70 + i)
        page = grade(crop_box(src, cx, cy, 0.62 if src is not legion else 0.9, 0.8 if src is not legion else 1.0), 1.3, 1.1, 1.15)
        page = page.resize((900, 1160), Image.LANCZOS)
        arr = np.asarray(page, np.float32) / 255
        arr = np.clip(arr * 0.9 + M.NAVY * 0.3, 0, 1)
        arr = print_texture(arr, rng, 0.05)
        h, w = arr.shape[:2]
        a = M.torn_mask(h, w, 20, rng)
        rim = np.clip(a * (1 - M.torn_mask(h, w, 32, np.random.default_rng(80 + i))), 0, 1)
        arr = arr * (1 - rim[..., None]) + M.WHITE * rim[..., None]
        M.save(M.to_img(arr, a), f"universe_page_{i}.png")

    make_tape()


def make_tape():
    """2x-resolution tape measure with printed numerals, horizontal + vertical."""
    rng = np.random.default_rng(7)
    w, h = 7200, 240
    tex = M.paper_texture(h, w, rng, 0.6)
    rgb = np.ones((h, w, 3)) * np.array([0.98, 0.93, 0.78]) * tex[..., None]
    img = M.to_img(rgb)
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(find_font("Inter-Black") or find_font("Inter"), 64)
    small = ImageFont.truetype(find_font("Inter-Bold") or find_font("Inter"), 34)
    ink, red = (38, 32, 24), (226, 62, 44)
    step = 36
    for i, x in enumerate(range(150, w, step)):
        if i % 10 == 0:
            L, wd = 92, 7
        elif i % 5 == 0:
            L, wd = 62, 4
        else:
            L, wd = 38, 3
        d.line([x, 10, x, 10 + L], fill=ink, width=wd)
        d.line([x, h - 10, x, h - 10 - L * 0.55], fill=ink, width=max(2, wd - 2))
        if i % 10 == 0 and i > 0:
            num = str(i // 10)
            col = red if (i // 10) % 10 == 0 else ink
            d.text((x + 10, 104), num, font=font, fill=col)
        elif i % 5 == 0 and i > 0:
            d.text((x + 6, 112), "|", font=small, fill=(120, 110, 90))
    d.rectangle([0, 0, w, 6], fill=(196, 172, 120))
    d.rectangle([0, h - 6, w, h], fill=(196, 172, 120))
    # brushed-metal hook
    hook = np.linspace(0.45, 0.85, 110)[None, :, None] * np.ones((h, 1, 3))
    hook += M.fbm(h, 110, 3, 1, rng)[..., None] * 0.08
    img.paste(M.to_img(np.clip(hook, 0, 1) * np.array([0.92, 0.94, 1.0])), (0, 0))
    d.rectangle([100, 0, 110, h], fill=(70, 72, 80))
    arr = np.asarray(img, np.float32) / 255
    alpha = np.ones((h, w))
    alpha[:, -60:] = M.torn_mask(h, 120, 22, rng)[:, -60:]
    full = M.to_img(arr, alpha)
    M.save(full, "tape_measure.png")
    M.save(full.rotate(90, expand=True), "tape_measure_v.png")


def find_font(name):
    import subprocess
    out = subprocess.run(["fc-list", ":", "file"], capture_output=True, text=True).stdout
    for line in out.splitlines():
        p = line.strip().rstrip(":")
        if os.path.basename(p).lower().startswith(name.lower()):
            return p
    return None


if __name__ == "__main__":
    main()
