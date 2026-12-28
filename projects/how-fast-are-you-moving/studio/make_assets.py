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


def sun(n=1100):
    im = Image.open(N("GSFC_20171208_Archive_e002035.jpg")).convert("L"); w = im.width
    im = im.crop((int(w * .085), int(w * .075), int(w * .92), int(w * .91))).resize((n, n), Image.LANCZOS)
    l = np.asarray(im, np.float32) / 255; l = ndi.gaussian_filter(l, 1); l = np.clip(l * 1.7, 0, 1) ** .7
    yy, xx = np.mgrid[0:n, 0:n]; r = np.hypot(xx - n / 2, yy - n / 2) / (n / 2); z = np.sqrt(np.clip(1 - r * r, 0, 1))
    v = np.clip(.34 + .75 * l + .12 * z, 0, 1.2)
    stops = np.array([0, .3, .55, .8, 1.2]); cols = np.array([[.45, .05, 0], [.86, .2, .02], [1, .5, .06], [1, .8, .25], [1, .98, .8]])
    return disc(to_img(np.stack([np.interp(v, stops, cols[:, k]) for k in range(3)], -1)).convert("RGBA"), n / 2 - 2)


def galaxy():
    im = Image.open(N("PIA10748.jpg")).convert("RGB"); w = im.width; k = int(w * .02)
    im = im.crop((k, k, w - k, w - k)).resize((2000, 2000), Image.LANCZOS); a = np.asarray(im, np.float32) / 255
    a = np.clip(a * 1.35, 0, 1) ** .85; g = a.mean(-1, keepdims=True); a = np.clip(g + (a - g) * 1.7, 0, 1)
    a = a * .93 + np.array([.03, .045, .13]) * .9
    return disc(to_img(a).convert("RGBA"), 965)


def cmb():
    im = Image.open(N("PIA16873.jpg")).convert("RGB"); w, h = im.size; yy, xx = np.mgrid[0:h, 0:w]
    a = np.clip(1.0 - ((xx - w / 2) / (w / 2 - 34)) ** 2 - ((yy - h / 2) / (h / 2 - 24)) ** 2, 0, 1)
    o = np.dstack([np.asarray(im), ((a > 0) * 255).astype(np.uint8)]); return Image.fromarray(o)


def atlantic(w=1500, h=1300):
    """Orthographic chart centred between New York and London; returns city pixels for the route."""
    tp = json.load(open(N("land-50m.json"))); sc, tr = tp["transform"]["scale"], tp["transform"]["translate"]; arcs = []
    for a in tp["arcs"]:
        q = np.cumsum(np.array(a, float), 0) * sc + tr; arcs.append(q)
    la0, lo0 = math.radians(47), math.radians(-37); R = 1330
    def proj(ll):
        lo, la = np.radians(ll[:, 0]) - lo0, np.radians(ll[:, 1])
        c = math.sin(la0) * np.sin(la) + math.cos(la0) * np.cos(la) * np.cos(lo)
        x = np.cos(la) * np.sin(lo); y = math.cos(la0) * np.sin(la) - math.sin(la0) * np.cos(la) * np.cos(lo)
        k = np.where(c < 0, 1 / np.maximum(np.hypot(x, y), 1e-6), 1)
        return np.stack([w / 2 + x * k * R, h / 2 - y * k * R], 1)
    s = 2; m = Image.new("L", (w * s, h * s), 0)
    for g in tp["objects"]["land"]["geometries"]:
        for poly in g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]:
            for k, ring in enumerate(poly):
                ll = np.concatenate([arcs[i] if i >= 0 else arcs[~i][::-1] for i in ring])
                ImageDraw.Draw(m).polygon([tuple(p) for p in proj(ll) * s], fill=0 if k else 255)
    m = np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255
    g = Image.new("L", (w * s, h * s), 0); d = ImageDraw.Draw(g)
    for lo in range(-120, 60, 15): d.line([tuple(p) for p in proj(np.array([[lo, la] for la in np.arange(5, 85, 1.)])) * s], fill=255, width=3)
    for la in range(10, 85, 10): d.line([tuple(p) for p in proj(np.array([[lo, la] for lo in np.arange(-120, 50, 1.)])) * s], fill=255, width=3)
    g = np.asarray(g.resize((w, h), Image.LANCZOS), np.float32) / 255
    rng = np.random.default_rng(8); tex = paper_texture(h, w, rng, .8)[..., None]
    sea = np.ones((h, w, 3)) * np.array([.12, .47, .52]); sea = sea * (1 - .3 * g[..., None]) + WHITE * .3 * g[..., None]
    sh = ndi.gaussian_filter(np.roll(m, (9, 6), (0, 1)), 7)[..., None]; sea *= 1 - .45 * sh
    dots = halftone(h, w, 11, .5, .25 + .5 * fbm(h, w, 260, 3, rng))[..., None]
    land = np.ones((h, w, 3)) * CREAM; land = land * (1 - .3 * dots) + np.array([.95, .68, .25]) * .3 * dots
    rim = np.clip(m - ndi.gaussian_filter(m, 3), 0, 1)[..., None] * 1.6
    rgb = sea * (1 - m[..., None]) + land * m[..., None]; rgb = np.clip(rgb * tex + rim * .5, 0, 1)
    al = torn_mask(h, w, 20, rng); save(to_img(rgb, al), "map_atlantic.png")
    ny, ld = proj(np.array([[-74.0, 40.7], [-0.13, 51.5]])); print("   NYC", ny, "LON", ld)
    from numpy import linspace
    a = [np.radians(p) for p in ([-74.0, 40.7], [-0.13, 51.5])]; v = [np.array([math.cos(q[1]) * math.cos(q[0]), math.cos(q[1]) * math.sin(q[0]), math.sin(q[1])]) for q in a]
    om = math.acos(v[0] @ v[1]); print("   great circle km", om * 6371)
    pts = [(math.sin((1 - t) * om) * v[0] + math.sin(t * om) * v[1]) / math.sin(om) for t in linspace(0, 1, 13)]
    print("   route", [[round(float(z)) for z in p] for p in proj(np.array([[math.degrees(math.atan2(q[1], q[0])), math.degrees(math.asin(q[2]))] for q in pts]))])


def gauge(n=900):
    """Half-dial speedometer face, unlabeled ticks, redline in coral."""
    s = 2; W = n * s; im = Image.new("RGBA", (W, W)); d = ImageDraw.Draw(im); c = W / 2
    col = lambda a: tuple(int(v * 255) for v in a) + (255,)
    d.ellipse([20, 20, W - 20, W - 20], fill=col(NAVY * .8)); d.ellipse([56, 56, W - 56, W - 56], fill=col(CREAM))
    d.arc([130, 130, W - 130, W - 130], 180, 285, fill=col(TEAL), width=64); d.arc([130, 130, W - 130, W - 130], 285, 325, fill=col(SUN), width=64)
    d.arc([130, 130, W - 130, W - 130], 325, 360, fill=col(CORAL), width=64)
    for i in range(41):
        a = math.pi + math.pi * i / 40; r0 = c - 215; r1 = r0 - (90 if i % 5 == 0 else 46)
        d.line([c + r0 * math.cos(a), c + r0 * math.sin(a), c + r1 * math.cos(a), c + r1 * math.sin(a)], fill=col(NAVY * .7), width=18 if i % 5 == 0 else 8)
    im = im.resize((n, n), Image.LANCZOS).crop((0, 0, n, int(n * .56))); a = np.asarray(im, np.float32) / 255
    rng = np.random.default_rng(3); t = paper_texture(a.shape[0], n, rng, .6)[..., None]
    save(to_img(a[..., :3] * t, a[..., 3]), "gauge.png")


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
    "clouds": lambda: [cloud(k) for k in range(3)],
    "bg1": lambda: bg("bg_teal.jpg", np.array([.20, .62, .62]), np.array([.05, .33, .38]), NAVY, 21),
    "bg2": lambda: bg("bg_navy.jpg", np.array([.10, .15, .42]), np.array([.03, .04, .17]), np.array([.35, .5, .95]), 22),
    "bg3": lambda: bg("bg_coral.jpg", np.array([1., .43, .33]), np.array([.78, .2, .16]), np.array([.7, .1, .12]), 23),
    "bg4": lambda: bg("bg_cream.jpg", CREAM, np.array([.93, .8, .56]), np.array([.9, .6, .3]), 24),
    "pole": lambda: cutout(earth_pole(), "earth_pole.png", 18, 3, tone=.12),
    "earth": lambda: cutout(disc(Image.open(N("earth.jpg")).resize((1600, 1600), Image.LANCZOS), 697, (803, 772)), "earth.png", 14, 4, 900, tone=.1),
    "sun": lambda: cutout(sun(), "sun.png", 16, 5, tone=.12),
    "galaxy": lambda: cutout(galaxy(), "galaxy.png", 20, 6, tone=.06),
    "cmb": lambda: cutout(cmb(), "cmb.png", 16, 7, 1900, tone=.08),
    "map": atlantic, "gauge": gauge,
    **{p: (lambda p=p, k=k: cutout(Image.open(os.path.join(HERE, "renders/props", p + ".png")).crop(
        Image.open(os.path.join(HERE, "renders/props", p + ".png")).getbbox()), p + ".png", k, 11, tone=.13, dot=6))
       for p, k in [("chair", 13), ("mug", 13), ("splash", 12), ("bullet", 11), ("jet", 11)]},
}
if __name__ == "__main__":
    for j in sys.argv[1:] or JOBS: JOBS[j]()
