#!/usr/bin/env python3
"""Procedural paper-collage assets for the 'How big is the universe?' video.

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


# --------------------------------------------------------------- backgrounds
def make_background():
    rng = np.random.default_rng(1)
    h, w = 3840, 2240  # oversized for camera moves (hi-res)
    tex = paper_texture(h, w, rng, 1.0)
    base = np.ones((h, w, 3)) * SUN
    # warm deeper corners + golden light leak
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.25, h * 0.15
    leak = np.exp(-(((xx - cx) / (w * 0.7)) ** 2 + ((yy - cy) / (h * 0.45)) ** 2))
    vign = np.clip(
        1 - 0.35 * (((xx / w - 0.5) * 1.6) ** 2 + ((yy / h - 0.5) * 1.3) ** 2), 0, 1
    )
    rgb = base * (0.82 + 0.18 * vign)[..., None]
    rgb = rgb * (1 - 0.25 * (1 - vign))[..., None] + SUN_DEEP * 0.25 * (1 - vign)[..., None]
    rgb += np.array([1.0, 0.85, 0.55]) * 0.22 * leak[..., None]
    rgb *= tex[..., None]
    # risograph halftone: deep yellow dots + misregistered coral layer, fading
    tone = 0.25 + 0.55 * fbm(h, w, 500, 3, rng)
    dots = halftone(h, w, 24, math.radians(15), tone)
    rgb = rgb * (1 - 0.22 * dots[..., None]) + SUN_DEEP * 0.22 * dots[..., None]
    tone2 = np.clip(fbm(h, w, 420, 3, rng) * 1.4 - 0.55, 0, 1)
    dots2 = halftone(h, w, 24, math.radians(15), tone2, offset=(4, 3))
    rgb = rgb * (1 - 0.18 * dots2[..., None]) + CORAL * 0.18 * dots2[..., None]
    # a couple of soft fold lines
    for fx in (0.38, 0.71):
        x0 = int(w * fx)
        band = np.exp(-((xx - x0 - (yy * 0.02)) ** 2) / 30)
        rgb *= (1 - 0.07 * band)[..., None]
        rgb += 0.05 * np.exp(-((xx - x0 - 5 - (yy * 0.02)) ** 2) / 20)[..., None]
    save(to_img(rgb), "bg_paper.png")


def make_sheet(name, color, w, h, seed, dots=None):
    rng = np.random.default_rng(seed)
    tex = paper_texture(h, w, rng, 0.8)
    rgb = np.ones((h, w, 3)) * color * tex[..., None]
    if dots is not None:
        tone = 0.3 + 0.5 * fbm(h, w, 300, 3, rng)
        dm = halftone(h, w, 14, math.radians(30), tone)
        rgb = rgb * (1 - 0.25 * dm[..., None]) + dots * 0.25 * dm[..., None]
    alpha = torn_mask(h, w, 18, rng)
    # lighter fibrous rim where the paper tore
    rim = np.clip(alpha * (1 - torn_mask(h, w, 30, np.random.default_rng(seed + 9))), 0, 1)
    rgb = rgb * (1 - 0.6 * rim[..., None]) + WHITE * 0.6 * rim[..., None]
    save(to_img(rgb, alpha), name)


# ------------------------------------------------------------- space photos
def spiral_galaxy(size, seed, tilt=0.55, arms=2, wind=3.2, hue="warm", zoom=1.0, gain=1.9):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    x = (xx - size / 2) / (size / 2) / zoom
    y = (yy - size / 2) / (size / 2) / tilt / zoom
    r = np.sqrt(x * x + y * y) + 1e-4
    th = np.arctan2(y, x)
    n = fbm(size, size, 40, 4, rng)
    arm = (0.5 + 0.5 * np.cos(arms * (th - wind * np.log(r)) + n * 2.2)) ** 3
    disk = np.exp(-r / 0.36)
    core = np.exp(-(r / 0.09) ** 2)
    lum = disk * (0.25 + 1.6 * arm) + 1.8 * core
    dust = np.clip((0.5 + 0.5 * np.cos(arms * (th - wind * np.log(r)) + 0.9 + n * 2.2)) ** 6, 0, 1)
    lum *= 1 - 0.55 * dust * np.exp(-r / 0.5) * (r > 0.08)
    if hue == "warm":
        inner, outer = np.array([1.0, 0.86, 0.6]), np.array([0.45, 0.6, 1.0])
    else:
        inner, outer = np.array([1.0, 0.75, 0.85]), np.array([0.35, 0.85, 1.0])
    t = np.clip(r / 0.6, 0, 1)[..., None]
    col = inner * (1 - t) + outer * t
    # HII regions: pink knots along the arms
    knots = (rng.random((size, size)) > 0.9985).astype(np.float32)
    knots = np.asarray(Image.fromarray((knots * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255 * 8
    rgb = col * lum[..., None] + np.array([1.0, 0.4, 0.6]) * (knots * arm * disk * 3)[..., None]
    rgb = 1 - np.exp(-rgb * gain)  # tonemap
    return add_stars(rgb, rng, 0.0015)


def elliptical_galaxy(size, seed):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    x = (xx - size / 2) / (size / 2)
    y = (yy - size / 2) / (size / 2) / 0.7
    r = np.sqrt(x * x + y * y)
    lum = np.exp(-(r / 0.25) ** 0.6 * 3) * 3
    rgb = np.array([1.0, 0.82, 0.62]) * lum[..., None]
    rgb = 1 - np.exp(-rgb * 1.5)
    return add_stars(rgb, rng, 0.002)


def add_stars(rgb, rng, density):
    h, w = rgb.shape[:2]
    s = (rng.random((h, w)) < density) * rng.random((h, w))
    s = np.asarray(Image.fromarray((s * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255 * 3
    return np.clip(rgb + s[..., None], 0, 1)


def nebula(w, h, seed, palette):
    rng = np.random.default_rng(seed)
    a = fbm(h, w, 160, 6, rng)
    b = fbm(h, w, 120, 6, rng)
    c = fbm(h, w, 60, 5, rng)
    gas = np.clip((a - 0.35) * 2.2, 0, 1) ** 1.5
    p0, p1, p2 = [np.array(p) for p in palette]
    rgb = p0 * (gas * b)[..., None] * 1.8 + p1 * (gas * (1 - b))[..., None] * 1.8
    rgb += p2 * (np.clip((c - 0.55) * 3, 0, 1) * gas)[..., None] * 1.5
    dark = np.clip((fbm(h, w, 90, 4, rng) - 0.55) * 4, 0, 1)
    rgb *= (1 - 0.8 * dark)[..., None]
    rgb = 1 - np.exp(-rgb * 1.6)
    return add_stars(rgb, rng, 0.004)


def sphere(size, seed, kind):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    x = (xx - size / 2) / (size / 2 - 2)
    y = (yy - size / 2) / (size / 2 - 2)
    r2 = x * x + y * y
    inside = np.clip((1 - r2) * size / 3, 0, 1)
    z = np.sqrt(np.clip(1 - r2, 0, 1))
    L = np.array([-0.55, -0.45, 0.7])
    L /= np.linalg.norm(L)
    shade = np.clip(x * L[0] + y * L[1] + z * L[2], 0, 1)
    if kind == "moon":
        n = fbm(size, size, 60, 5, rng)
        maria = fbm(size, size, 140, 3, rng)
        base = 0.62 + 0.25 * n - 0.22 * np.clip((maria - 0.5) * 3, 0, 1)
        img = Image.new("L", (size, size), 128)
        d = ImageDraw.Draw(img)
        for _ in range(140):
            cr = rng.random() ** 3 * size * 0.07 + 2
            cx, cy = rng.random() * size, rng.random() * size
            d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=95)
            d.arc([cx - cr, cy - cr, cx + cr, cy + cr], 180, 360, fill=175, width=max(1, int(cr / 5)))
        cr_m = np.asarray(img.filter(ImageFilter.GaussianBlur(1)), np.float32) / 128
        lum = base * cr_m * (0.12 + 0.95 * shade)
        rgb = np.dstack([lum * 1.02, lum, lum * 0.96])
    else:  # earth
        n = fbm(size, size, 90, 6, rng)
        land = np.clip((n - 0.53) * 12, 0, 1)
        clouds = np.clip((fbm(size, size, 50, 5, rng) - 0.5) * 3.5, 0, 1)
        ocean = np.array([0.08, 0.3, 0.62])
        ground = np.array([0.25, 0.52, 0.22]) * (1 - n[..., None] * 0.3) + np.array([0.6, 0.5, 0.3]) * (n[..., None] - 0.5)
        rgb = ocean * (1 - land[..., None]) + ground * land[..., None]
        rgb = rgb * (1 - clouds[..., None] * 0.85) + 0.95 * clouds[..., None] * 0.85
        rgb *= (0.1 + 1.0 * shade)[..., None]
        atm = np.clip(r2 ** 4, 0, 1) * inside
        rgb += np.array([0.35, 0.6, 1.0]) * atm[..., None] * 0.6
    return np.clip(rgb, 0, 1), inside


def cutout(rgb, name, seed, border=26, round_alpha=None, pad_shape="rect"):
    """Paste photo into a rough white torn border."""
    rng = np.random.default_rng(seed)
    h, w = rgb.shape[:2]
    H, W = h + border * 2, w + border * 2
    tex = paper_texture(H, W, rng, 0.5)
    out = np.ones((H, W, 3)) * WHITE * tex[..., None]
    if pad_shape == "circle":
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rr = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2)
        n = fbm(H, W, 30, 4, rng) * border * 0.8
        alpha = np.clip((W / 2 - 2 - rr - n) / 1.5, 0, 1)
    else:
        alpha = torn_mask(H, W, border * 0.75, rng)
    photo_a = np.ones((h, w)) if round_alpha is None else round_alpha
    region = out[border:border + h, border:border + w]
    out[border:border + h, border:border + w] = region * (1 - photo_a[..., None]) + rgb * photo_a[..., None]
    # slight print grain on the photo
    g = fbm(H, W, 3, 1, rng)
    out *= (0.96 + 0.08 * g)[..., None]
    save(to_img(out, alpha), name)


# ----------------------------------------------------------------- props
def make_tape_measure():
    rng = np.random.default_rng(7)
    w, h = 3600, 120
    tex = paper_texture(h, w, rng, 0.6)
    rgb = np.ones((h, w, 3)) * CREAM * tex[..., None]
    img = to_img(rgb)
    d = ImageDraw.Draw(img)
    ink = (52, 44, 32)
    for i, x in enumerate(range(90, w, 18)):
        L = 46 if i % 10 == 0 else (32 if i % 5 == 0 else 20)
        wd = 4 if i % 10 == 0 else 2
        d.line([x, 6, x, 6 + L], fill=ink, width=wd)
        d.line([x, h - 6, x, h - 6 - L * 0.6], fill=ink, width=max(1, wd - 1))
    d.rectangle([0, 0, w, 4], fill=(200, 180, 140))
    d.rectangle([0, h - 4, w, h], fill=(200, 180, 140))
    # coral accent bands every 10 big ticks
    for x in range(90, w, 1800):
        d.rectangle([x - 2, 60, x + 6, 70], fill=tuple(int(c * 255) for c in CORAL))
    # metal hook at the start
    d.rectangle([0, 0, 54, h], fill=(150, 152, 158))
    d.rectangle([0, 0, 10, h], fill=(95, 96, 102))
    d.rectangle([44, 0, 54, h], fill=(190, 192, 198))
    arr = np.asarray(img, np.float32) / 255
    alpha = np.ones((h, w))
    alpha[:, -40:] = torn_mask(h, 80, 14, rng)[:, -40:]
    save(to_img(arr, alpha), "tape_measure.png")


def make_tape_strip():
    rng = np.random.default_rng(11)
    w, h = 260, 80
    n = fbm(h, w, 20, 3, rng)
    rgb = np.ones((h, w, 3)) * np.array([1.0, 0.98, 0.9]) * (0.9 + 0.15 * n)[..., None]
    alpha = torn_mask(h, w, 6, rng, 0.6) * (0.52 + 0.15 * n)
    # glossy highlight streak
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    streak = np.exp(-((yy - h * 0.3 - xx * 0.05) ** 2) / 30)
    rgb += streak[..., None] * 0.3
    alpha = np.clip(alpha + streak * 0.2 * (alpha > 0), 0, 1)
    save(to_img(rgb, alpha), "tape_strip.png")


def make_beam():
    rng = np.random.default_rng(13)
    w, h = 220, 1500
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    core = torn_mask(h, 90, 10, rng)
    alpha = np.zeros((h, w))
    alpha[:, 65:155] = core
    glow = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(28)), np.float32) / 255
    rgb = np.ones((h, w, 3)) * np.array([1.0, 0.86, 0.3])
    rgb = rgb * (1 - alpha[..., None]) + np.array([1.0, 0.97, 0.75]) * alpha[..., None]
    tex = paper_texture(h, w, rng, 0.5)
    rgb *= tex[..., None]
    a = np.clip(alpha + glow * 0.9, 0, 1)
    # fade the tail
    a *= np.clip(yy / (h * 0.5), 0, 1)
    save(to_img(rgb, a), "beam.png")


def make_grain():
    for i in range(3):
        rng = np.random.default_rng(100 + i)
        h, w = 960, 540
        g = rng.random((h, w))
        a = np.abs(g - 0.5) * 0.22
        rgb = np.dstack([g, g * 0.95, g * 0.85])
        save(to_img(rgb, a), f"grain_{i}.png")


def make_space_grid():
    """Rubbery 'fabric of space' sheet: cream paper with an even navy dot grid."""
    rng = np.random.default_rng(21)
    h, w = 2550, 1950
    tex = paper_texture(h, w, rng, 0.7)
    rgb = np.ones((h, w, 3)) * CREAM * tex[..., None]
    dots = halftone(h, w, 78, 0, np.full((h, w), 0.28))
    rgb = rgb * (1 - 0.85 * dots[..., None]) + NAVY * 0.85 * dots[..., None]
    alpha = torn_mask(h, w, 24, rng)
    save(to_img(rgb, alpha), "space_grid.png")


def make_mini_galaxies(n=6):
    for i in range(n):
        s = 140
        if i % 3 == 2:
            rgb = elliptical_galaxy(s, 300 + i)
        else:
            rgb = spiral_galaxy(s, 300 + i, tilt=0.45 + 0.1 * (i % 4), hue="warm" if i % 2 else "cool", zoom=1.5, gain=2.6)
        yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
        fall = np.clip(1 - np.sqrt((xx - s / 2) ** 2 + (yy - s / 2) ** 2) / (s / 2), 0, 1) ** 0.6
        a = np.clip(rgb.max(axis=2) * 1.6, 0, 1) * fall
        col = np.clip(rgb / np.maximum(rgb.max(axis=2, keepdims=True), 1e-3), 0, 1)
        col = col * 0.6 + rgb * 0.4 + 0.15
        save(to_img(col, a), f"mini_galaxy_{i}.png")


def make_universe_page():
    """A torn cream page densely packed with tiny galaxies (for the endless-pages reveal)."""
    rng = np.random.default_rng(55)
    h, w = 900, 700
    tex = paper_texture(h, w, rng, 0.7)
    rgb = np.ones((h, w, 3)) * NAVY * tex[..., None]
    rgb = add_stars(rgb * 0.9, rng, 0.004)
    img = to_img(rgb)
    base = np.asarray(img, np.float32) / 255
    for k in range(90):
        sz = int(30 + rng.random() ** 2 * 70)
        if k % 4 == 3:
            g = elliptical_galaxy(sz, 900 + k)
        else:
            g = spiral_galaxy(sz, 900 + k, tilt=0.3 + rng.random() * 0.7, hue="warm" if k % 2 else "cool", zoom=1.6, gain=3.0)
        x0, y0 = int(rng.random() * (w - sz)), int(rng.random() * (h - sz))
        reg = base[y0:y0 + sz, x0:x0 + sz]
        base[y0:y0 + sz, x0:x0 + sz] = 1 - (1 - reg) * (1 - g)
    img = to_img(base)
    arr = np.asarray(img, np.float32) / 255
    alpha = torn_mask(h, w, 16, rng)
    rim = np.clip(alpha * (1 - torn_mask(h, w, 26, np.random.default_rng(56))), 0, 1)
    arr = arr * (1 - rim[..., None]) + WHITE * rim[..., None]
    save(to_img(arr, alpha), "universe_page.png")


def make_bubble():
    """The observable-universe bubble: a navy disc of space torn from paper, with a cream rim."""
    rng = np.random.default_rng(61)
    s = 1000
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    rr = np.sqrt((xx - s / 2) ** 2 + (yy - s / 2) ** 2)
    n = fbm(s, s, 40, 4, rng) * 18
    alpha = np.clip((s / 2 - 4 - rr - n) / 1.5, 0, 1)
    inner = np.clip((s / 2 - 34 - rr - n) / 1.5, 0, 1)
    tex = paper_texture(s, s, rng, 0.6)
    space = NAVY * 0.75 * tex[..., None]
    neb = nebula(s, s, 62, [(0.9, 0.35, 0.45), (0.2, 0.45, 0.9), (1.0, 0.75, 0.3)])
    space = np.clip(space + neb * 0.45, 0, 1)
    rgb = WHITE * tex[..., None] * (1 - inner[..., None]) + space * inner[..., None]
    save(to_img(rgb, alpha), "bubble.png")


def make_rocket():
    w, h = 300, 560
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cream = (246, 236, 210, 255); coral = (255, 104, 84, 255); navy = (22, 34, 92, 255)
    d.polygon([(150, 10), (215, 150), (215, 400), (85, 400), (85, 150)], fill=cream)
    d.polygon([(150, 10), (215, 150), (85, 150)], fill=coral)
    d.polygon([(85, 300), (20, 440), (85, 410)], fill=coral)
    d.polygon([(215, 300), (280, 440), (215, 410)], fill=coral)
    d.ellipse([110, 190, 190, 270], fill=navy)
    d.ellipse([124, 204, 176, 256], fill=(90, 140, 230, 255))
    d.polygon([(100, 400), (200, 400), (150, 550)], fill=(255, 196, 40, 255))
    d.polygon([(122, 400), (178, 400), (150, 500)], fill=(255, 246, 200, 255))
    arr = np.asarray(img, np.float32) / 255
    rng = np.random.default_rng(81)
    tex = paper_texture(h, w, rng, 0.7)
    rgb = arr[..., :3] * tex[..., None]
    a = arr[..., 3]
    # white sticker border around the silhouette
    big = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(25)), np.float32) / 255
    n = fbm(h, w, 12, 3, rng)
    border = np.clip(big - 0.15 * n, 0, 1) > 0.5
    out_rgb = WHITE * tex[..., None] * (1 - a[..., None]) + rgb * a[..., None]
    save(to_img(out_rgb, np.maximum(a, border.astype(np.float32))), "rocket.png")


def make_marker_texture():
    """Not needed for SVG strokes; ink texture overlay pattern."""
    rng = np.random.default_rng(71)
    h, w = 256, 256
    n = fbm(h, w, 8, 3, rng)
    a = np.clip((n - 0.45) * 2, 0, 1) * 0.35
    save(to_img(np.ones((h, w, 3)), a), "ink_texture.png")


def main():
    print("generating assets ->", OUT)
    make_background()
    make_sheet("sheet_navy.png", NAVY, 1240, 1640, 31, dots=np.array([0.1, 0.15, 0.4]))
    make_sheet("sheet_coral.png", CORAL, 1280, 1040, 32, dots=np.array([0.9, 0.3, 0.25]))
    make_sheet("sheet_cream.png", CREAM, 1400, 1800, 33)
    cutout(spiral_galaxy(620, 41, 0.55, 2, 3.0, "warm"), "galaxy_a.png", 42)
    cutout(spiral_galaxy(560, 43, 0.85, 3, 2.4, "cool"), "galaxy_b.png", 44)
    cutout(elliptical_galaxy(420, 45), "galaxy_c.png", 46)
    cutout(nebula(620, 760, 47, [(1.0, 0.35, 0.55), (0.15, 0.75, 0.85), (1.0, 0.7, 0.3)]), "nebula_a.png", 48)
    cutout(nebula(560, 560, 49, [(0.95, 0.5, 0.2), (0.6, 0.25, 0.9), (0.3, 0.9, 0.9)]), "nebula_b.png", 50)
    rgb, a = sphere(520, 51, "moon")
    cutout(rgb, "moon.png", 52, border=22, round_alpha=a, pad_shape="circle")
    rgb, a = sphere(520, 53, "earth")
    cutout(rgb, "earth.png", 54, border=22, round_alpha=a, pad_shape="circle")
    rng = np.random.default_rng(57)
    stars = add_stars(np.zeros((700, 520, 3)) + np.array([0.02, 0.03, 0.08]), rng, 0.006)
    cutout(stars, "starfield.png", 58)
    make_tape_measure()
    make_tape_strip()
    make_beam()
    make_grain()
    make_space_grid()
    make_mini_galaxies()
    make_universe_page()
    make_bubble()
    make_marker_texture()
    make_rocket()


if __name__ == "__main__":
    main()
