#!/usr/bin/env python3
"""Paper-collage texture toolkit (noise, crumple, torn edges, halftone).

Everything is generated from seeded noise, so re-running gives identical files.
Output: scenes/assets/*.png
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenes", "assets")
os.makedirs(OUT, exist_ok=True)

# Sunrise palette
SUN = np.array([255, 205, 52]) / 255
SUN_DEEP = np.array([246, 170, 28]) / 255
CREAM = np.array([248, 238, 212]) / 255
NAVY = np.array([22, 34, 92]) / 255
CORAL = np.array([255, 104, 84]) / 255
WHITE = np.array([252, 250, 244]) / 255


# ---------------------------------------------------------------- noise utils
def value_noise(h, w, cell, rng):
    gh, gw = h // cell + 3, w // cell + 3
    g = rng.random((gh, gw)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize(
        (gw * cell, gh * cell), Image.BICUBIC
    )
    a = np.asarray(im, dtype=np.float32)[:h, :w] / 255
    return a


def fbm(h, w, base, octaves, rng, gain=0.5):
    total = np.zeros((h, w), np.float32)
    amp, norm, cell = 1.0, 0.0, base
    for _ in range(octaves):
        total += amp * value_noise(h, w, max(2, int(cell)), rng)
        norm += amp
        amp *= gain
        cell /= 2
    return total / norm


def to_img(rgb, alpha=None):
    rgb = np.clip(rgb, 0, 1)
    arr = (rgb * 255).astype(np.uint8)
    if alpha is None:
        return Image.fromarray(arr, "RGB")
    a = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(np.dstack([arr, a]), "RGBA")


def save(img, name):
    img.save(os.path.join(OUT, name), optimize=True)
    print("  ", name, img.size)


def paper_texture(h, w, rng, strength=1.0):
    """Multiplicative paper shading: crumples, fibers, grain. ~1.0 mean."""
    crumple = fbm(h, w, 260, 5, rng)
    # fake emboss lighting from the crumple height field
    gy, gx = np.gradient(crumple)
    light = 1 + (-gx * 0.7 - gy * 0.7) * 38
    grain = fbm(h, w, 6, 2, rng)
    tex = light * (0.93 + 0.14 * crumple) * (0.95 + 0.1 * grain)
    # fibers: short thin strokes
    fib = Image.new("L", (w, h), 128)
    d = ImageDraw.Draw(fib)
    for _ in range(int(w * h / 900)):
        x, y = rng.random() * w, rng.random() * h
        ang = rng.random() * math.pi
        ln = 6 + rng.random() * 26
        c = 128 + int((rng.random() - 0.5) * 70)
        d.line(
            [x, y, x + math.cos(ang) * ln, y + math.sin(ang) * ln], fill=c, width=1
        )
    fib = np.asarray(fib.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 128
    tex *= 0.92 + 0.08 * fib
    return 1 + (tex - 1) * strength


def torn_mask(h, w, margin, rng, rough=1.0):
    """Alpha mask of a rectangle with torn, fibrous edges."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.minimum.reduce([xx, w - 1 - xx, yy, h - 1 - yy])
    edge_noise = fbm(h, w, 40, 4, rng) * margin * 0.9 * rough + fbm(
        h, w, 5, 2, rng
    ) * margin * 0.25 * rough
    m = np.clip((d - edge_noise) / 1.5, 0, 1)
    return m


def halftone(h, w, spacing, angle, radius_map, offset=(0, 0)):
    """Halftone dot mask; radius_map in 0..1 (fraction of max radius)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xx += offset[0]
    yy += offset[1]
    ca, sa = math.cos(angle), math.sin(angle)
    u = (xx * ca + yy * sa) / spacing
    v = (-xx * sa + yy * ca) / spacing
    du = u - np.round(u)
    dv = v - np.round(v)
    dist = np.sqrt(du * du + dv * dv) * spacing
    r = radius_map * spacing * 0.5
    return np.clip(r - dist + 0.8, 0, 1)


