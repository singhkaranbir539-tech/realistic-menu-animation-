#!/usr/bin/env python3
"""Build every collage asset (backgrounds, NASA cut-outs, 3D prop cut-outs, map, gauge)."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi
from paper import *  # noqa: F403
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__)); N = lambda f: os.path.join(HERE, "nasa", f)
TEAL = np.array([24, 128, 132]) / 255


def bg(name, col, deep, dot, seed, w=1500, h=2600):
    rng = np.random.default_rng(seed); tex = paper_texture(h, w, rng, .85)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = np.clip(((xx / w - .5) * 1.5) ** 2 + ((yy / h - .5) * 1.4) ** 2, 0, 1)[..., None]
    rgb = np.ones((h, w, 3)) * col * (1 - v * .55) + deep * v * .55
    d = halftone(h, w, 20, math.radians(15), .2 + .6 * fbm(h, w, 420, 3, rng))[..., None]
    rgb = rgb * (1 - .16 * d) + dot * .16 * d
    d2 = halftone(h, w, 20, math.radians(15), np.clip(fbm(h, w, 380, 3, rng) * 1.5 - .6, 0, 1), offset=(4, 3))[..., None]
    rgb = rgb * (1 - .14 * d2) + CORAL * .14 * d2
    Image.fromarray((np.clip(rgb * tex[..., None], 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name), quality=93); print("  ", name)


def cutout(im, name, border=13, seed=1, size=None, grade=1.0, tone=.10, dot=7):
    """Photo -> scissor/torn cut-out with a white paper rim and a light print screen."""
    im = im.convert("RGBA")
    if size: im.thumbnail((size, size), Image.LANCZOS)
    p = border * 2 + 8; c = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p)); c.paste(im, (p, p))
    a = np.asarray(c, np.float32) / 255; al = a[..., 3]; h, w = al.shape; rng = np.random.default_rng(seed)
    dist = ndi.distance_transform_edt(al < .5)
    edge = border * (.72 + .6 * fbm(h, w, 34, 4, rng))
    m = np.clip(edge - dist + .5, 0, 1); m = ndi.gaussian_filter(m, .7)
    # fill little holes so the backing paper is one solid piece
    m = np.maximum(m, ndi.binary_fill_holes(m > .5) * 1.0)
    rgb = np.clip((a[..., :3] - .5) * (1 + .1 * grade) + .5, 0, 1)
    lum = rgb.mean(-1); scr = halftone(h, w, dot, math.radians(45), 1 - lum)
    rgb = rgb * (1 - tone * scr[..., None])
    rgb *= (.97 + .06 * fbm(h, w, 3, 1, rng))[..., None]
    paper = np.ones_like(rgb) * WHITE * (.94 + .1 * fbm(h, w, 8, 2, rng))[..., None]
    save(to_img(paper * (1 - al[..., None]) + rgb * al[..., None], m), name)


def disc(im, r=None, c=None):
    w, h = im.size; r = r or w / 2; c = c or (w / 2, h / 2); im = im.convert("RGBA")
    yy, xx = np.mgrid[0:h, 0:w]; d = np.hypot(xx - c[0], yy - c[1]); a = np.asarray(im).copy()
    a[..., 3] = (np.clip(r - d, 0, 1) * 255).astype(np.uint8)
    b = [int(max(0, c[0] - r)), int(max(0, c[1] - r)), int(min(w, c[0] + r)), int(min(h, c[1] + r))]
    return Image.fromarray(a).crop(b)


def earth_pole(n=1700):
    """Orthographic Earth looking down on the North Pole: the rim is the equator."""
    t = np.asarray(Image.open(N("earth_equirect.jpg")).convert("RGB"), np.float32) / 255; H, W = t.shape[:2]
    yy, xx = np.mgrid[0:n, 0:n]; x = (xx - n / 2) / (n / 2); y = (yy - n / 2) / (n / 2); r = np.hypot(x, y)
    lat = np.arccos(np.clip(r, 0, 1)); lon = np.arctan2(x, y)
    co = [(.5 - lat / np.pi) * (H - 1), ((lon / (2 * np.pi)) % 1) * (W - 1)]
    rgb = np.stack([ndi.map_coordinates(t[..., k], co, order=1, mode="nearest") for k in range(3)], -1)
    rgb = np.clip(rgb * 1.35 + .03, 0, 1) ** .82
    z = np.sqrt(np.clip(1 - r * r, 0, 1)); rgb *= (.62 + .38 * z)[..., None]
    rgb += np.array([.25, .5, .9]) * (np.clip(r - .8, 0, 1) ** 1.5 * 2.2)[..., None]
    return disc(to_img(rgb).convert("RGBA"), n / 2 - 1)


DAY, DAYD = np.array([1., .70, .16]), np.array([.96, .42, .08]); NIGHT, NIGHTD = np.array([.16, .13, .50]), np.array([.05, .035, .22])
PINK, PINKD = np.array([1., .50, .60]), np.array([.88, .24, .42]); BLUE, PLUM = np.array([.20, .27, .62]), np.array([.22, .07, .30])


def moon(red):
    im = Image.open(N("PIA14011.jpg")).convert("L"); a = np.asarray(im, np.float32) / 255; m = ndi.binary_fill_holes(ndi.gaussian_filter(a, 3) > .10); y, x = np.where(m)
    a = np.clip((a - .12) * 1.35, 0, 1) ** .8; lo, hi = (np.array([.16, .0, .04]), np.array([1., .36, .14])) if red else (np.array([.16, .16, .30]), np.array([1., .97, .88]))
    rgb = lo + (hi - lo) * a[..., None]; r = min(np.ptp(x), np.ptp(y)) / 2 - 5; return disc(to_img(rgb).convert("RGBA"), r, ((x.min() + x.max()) / 2, (y.min() + y.max()) / 2))


def sheet(name, col, deep, seed, w=1500, h=2300, dot=None):
    """Big sheet of paper with torn, white-cored edges."""
    rng = np.random.default_rng(seed); tex = paper_texture(h, w, rng, .8)[..., None]; g = fbm(h, w, 420, 3, rng)[..., None]
    rgb = col * (1 - .6 * g) + deep * .6 * g; d = halftone(h, w, 20, .26, .15 + .7 * fbm(h, w, 380, 3, rng))[..., None]; rgb = rgb * (1 - .16 * d) + (dot if dot is not None else deep) * .16 * d
    al = torn_mask(h, w, 26, rng); core = torn_mask(h, w, 46, np.random.default_rng(seed + 1))[..., None]; save(to_img(np.clip((rgb * core + WHITE * (1 - core)) * tex, 0, 1), al), name)


def ridge(name, prof, col, deep, seed, w=2200, h=760):
    """Strip of torn paper whose top edge follows prof(x01) in 0..1 of the height."""
    rng = np.random.default_rng(seed); x = np.arange(w) / w; top = prof(x) * h + (fbm(4, w, 26, 4, rng)[0] - .5) * 16; yy = np.arange(h)[:, None]; al = np.clip(yy - top[None], 0, 1).astype(np.float32); core = np.clip((yy - top[None] - 11 - 7 * fbm(h, w, 22, 2, rng)) / 1.5, 0, 1)[..., None]
    g = np.clip((yy - top[None]) / (h * .8), 0, 1)[..., None]; rgb = col * (1 - g) + deep * g; d = halftone(h, w, 17, .4, g[..., 0] * .8)[..., None]; rgb = rgb * (1 - .2 * d) + deep * .2 * d
    save(to_img(np.clip((rgb * core + WHITE * (1 - core)) * paper_texture(h, w, rng, .8)[..., None], 0, 1), al), name)


def cone(w=760, h=3000):
    """Earth's shadow: a long tapering strip of night paper, wide end up."""
    rng = np.random.default_rng(77); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); half = (w / 2 - 24) * (1 - yy / (h - 30)); n = (fbm(h, w, 30, 4, rng) - .5) * 16; d = half - np.abs(xx - w / 2) + n
    al = np.clip(d, 0, 1); core = np.clip((d - 9) / 1.5, 0, 1)[..., None]; g = (yy / h)[..., None]; rgb = np.array([.045, .03, .17]) * (1 - g) + np.array([.10, .07, .34]) * g
    dd = halftone(h, w, 20, .3, .2 + .6 * fbm(h, w, 300, 3, rng))[..., None]; rgb = rgb * (1 - .25 * dd) + np.array([.25, .22, .72]) * .25 * dd
    save(to_img(np.clip((rgb * core + np.array([.62, .58, .95]) * (1 - core)) * paper_texture(h, w, rng, .8)[..., None], 0, 1), al), "cone.png")


def skyline(x):
    rng = np.random.default_rng(12); y = np.full_like(x, .62); e = 0.
    while e < 1: q = .02 + rng.random() * .035; y[(x >= e) & (x < e + q)] = .46 + rng.random() * .2; e += q
    for c, r, t in ((.36, .016, .16), (.36, .021, .24)): y[np.abs(x - c) < r] = np.minimum(y[np.abs(x - c) < r], t)          # clock tower
    k = np.abs(x - .36) < .016; y[k] = np.minimum(y[k], .03 + np.abs(x[k] - .36) / .016 * .13); k = np.abs(x - .62) < .055; y[k] = np.minimum(y[k], .50 - .20 * np.sqrt(1 - ((x[k] - .62) / .055) ** 2)); k = np.abs(x - .62) < .004; y[k] = .22   # dome
    return y


tall = lambda f: lambda x: f(x) * 760 / 1300
hill = lambda c, a: lambda x: c - a * np.sin(np.pi * x) ** 1.5 - .03 * np.sin(9 * x)


def sun(n=1100):
    im = Image.open(N("GSFC_20171208_Archive_e002035.jpg")).convert("L"); w = im.width
    im = im.crop((int(w * .085), int(w * .075), int(w * .92), int(w * .91))).resize((n, n), Image.LANCZOS)
    l = np.asarray(im, np.float32) / 255; l = ndi.gaussian_filter(l, 1); l = np.clip(l * 1.7, 0, 1) ** .7
    yy, xx = np.mgrid[0:n, 0:n]; r = np.hypot(xx - n / 2, yy - n / 2) / (n / 2); z = np.sqrt(np.clip(1 - r * r, 0, 1))
    v = np.clip(.34 + .75 * l + .12 * z, 0, 1.2)
    stops = np.array([0, .3, .55, .8, 1.2]); cols = np.array([[.45, .05, 0], [.86, .2, .02], [1, .5, .06], [1, .8, .25], [1, .98, .8]])
    return disc(to_img(np.stack([np.interp(v, stops, cols[:, k]) for k in range(3)], -1)).convert("RGBA"), n / 2 - 2)


def cloud(k, w=760, h=380):
    """Cut-paper cloud with a blue-grey print shadow."""
    rng = np.random.default_rng(60 + k); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); f = np.zeros((h, w), np.float32); base = h * .8
    for i in range(9):
        u = (i + .5) / 9; r = h * (.17 + .24 * math.sin(math.pi * u) * (.7 + .5 * rng.random())); cx = w * (.12 + .76 * u); cy = base - r * .95
        f = np.maximum(f, np.clip(r - np.hypot(xx - cx, yy - cy), 0, 1))
    f *= yy < base; sh = np.clip((yy - h * .42) / (h * .5), 0, 1) ** 1.3
    rgb = np.ones((h, w, 3)) * WHITE * (1 - .16 * sh[..., None]); d = halftone(h, w, 11, .6, sh * 1.1)[..., None]
    rgb = rgb * (1 - .45 * d) + np.array([.42, .62, .8]) * .45 * d
    cutout(to_img(rgb, f), f"cloud_{k}.png", 10, 70 + k, tone=0)


JOBS = {
    "bg_day": lambda: bg("bg_day.jpg", DAY, DAYD, np.array([.95, .35, .1]), 121), "bg_night": lambda: bg("bg_night.jpg", NIGHT, NIGHTD, np.array([.42, .36, .95]), 122), "bg_dusk": lambda: bg("bg_dusk.jpg", np.array([.55, .66, .90]), np.array([.98, .62, .66]), np.array([.9, .45, .6]), 124),
    "sh_night": lambda: sheet("sh_night.png", NIGHT, NIGHTD, 131, dot=np.array([.42, .36, .95])), "cone": cone,
    "pink": lambda: ridge("band_pink.png", lambda x: .05 + .01 * np.sin(5 * x), PINK, PINKD, 141), "blue": lambda: ridge("band_blue.png", lambda x: .03 + .007 * np.sin(4 * x + 1), BLUE, NIGHTD, 142, h=1900),
    "hill_d": lambda: ridge("hill_day.png", tall(hill(.36, .22)), np.array([.10, .52, .48]), np.array([.03, .26, .30]), 143, h=1300), "hill_n": lambda: ridge("hill_dark.png", tall(hill(.34, .2)), PLUM, PLUM * .5, 144, h=1300), "city": lambda: ridge("city.png", tall(skyline), np.array([.13, .09, .36]), NIGHTD * .7, 145, h=1300),
    "moon": lambda: cutout(moon(False), "moon.png", 14, 31, 800, tone=.08), "moon_r": lambda: cutout(moon(True), "moon_red.png", 14, 31, 800, tone=.08),
    **{p: (lambda p=p, k=k: cutout((lambda i: i.crop(i.getbbox()))(Image.open(os.path.join(HERE, "renders/props", p + ".png"))), p + ".png", k, 11, tone=.13, dot=6)) for p, k in [("bed", 13), ("clock", 13), ("concorde", 12), ("iss", 9)]},
}
if __name__ == "__main__":
    for j in sys.argv[1:] or JOBS: JOBS[j]()
