#!/usr/bin/env python3
"""Build every collage asset (backgrounds, cut-paper scenery, map, 3D prop cut-outs). usage: make_assets.py [job ...]"""
import json, math, os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi
from paper import *  # noqa: F403
from voice import LINES
HERE = os.path.dirname(os.path.abspath(__file__)); F = lambda n, s: ImageFont.truetype(os.path.expanduser(f"~/.fonts/{n}.ttf"), s)
C = lambda *c: np.array(c) / 255
KRAFT, KDEEP, ORANGE, ODEEP, INK, TEAL, TDEEP, SEP, IVORY = C(232, 212, 172), C(176, 134, 82), C(222, 92, 34), C(158, 48, 16), C(38, 28, 24), C(36, 98, 96), C(14, 48, 54), C(172, 122, 70), C(246, 233, 204)


def bg(name, col, deep, dot, seed, print_=0, w=2600, h=1700):
    rng = np.random.default_rng(seed); tex = paper_texture(h, w, rng, .8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); v = np.clip(((xx / w - .5) * 1.4) ** 2 + ((yy / h - .5) * 1.5) ** 2, 0, 1)[..., None]
    rgb = np.ones((h, w, 3)) * col * (1 - v * .7) + deep * v * .7
    if print_:                                                          # faint newspaper columns (set in the film's own script)
        im = Image.new("L", (w, h)); d = ImageDraw.Draw(im); f, fh = F("special-elite", 19), F("alfa-slab-one", 54); words = " ".join(LINES).split(); k = 0
        for c in range(7):
            x0 = 30 + c * 368; y = 20 + (c % 3) * 40
            while y < h:
                if (y // 24 + c * 9) % 31 < 1: d.text((x0, y + 8), max(words[k % len(words)], words[(k + 1) % len(words)], key=len).strip(".,").upper(), font=fh if fh.getlength(max(words[k % len(words)], words[(k + 1) % len(words)], key=len).upper()) < 330 else F("alfa-slab-one", 36), fill=255); y += 84
                s = ""
                while f.getlength(s) < 320: s += words[k % len(words)] + " "; k += 1
                d.text((x0, y), s.strip()[:34], font=f, fill=210); y += 25
            d.line([x0 - 16, 0, x0 - 16, h], fill=150, width=2)
        im = im.rotate(-4, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(.8)); rgb *= 1 - (np.asarray(im, np.float32) / 255 * print_ * (.5 + .7 * fbm(h, w, 300, 3, rng)))[..., None]
    d = halftone(h, w, 16, math.radians(15), np.clip(fbm(h, w, 420, 3, rng) * 1.3 - .35, 0, 1))[..., None]; rgb = rgb * (1 - .2 * d) + dot * .2 * d
    Image.fromarray((np.clip(rgb * tex[..., None], 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name), quality=92)


def paperize(al, col, name, seed, rim=7, dots=None, shade=None, extra=None):
    """Alpha shape -> torn cut paper with an ivory fibre rim."""
    h, w = al.shape; rng = np.random.default_rng(seed); tex = paper_texture(h, w, rng, .8)[..., None]
    rgb = np.ones((h, w, 3)) * col
    if shade is not None: rgb = rgb * shade[..., None]
    if dots is not None: d = halftone(h, w, 13, .5, np.clip(fbm(h, w, 260, 3, rng) * 1.2 - .15, 0, 1))[..., None]; rgb = rgb * (1 - .28 * d) + dots * .28 * d
    if extra is not None: rgb = extra(rgb, rng)
    if rim:
        pad = np.pad(al, 1, mode="edge"); dist = ndi.distance_transform_edt(pad > .5)[1:-1, 1:-1]; e = rim * (.5 + 1.0 * fbm(h, w, 22, 4, rng)); r = np.clip(e - dist + .5, 0, 1)[..., None]; rgb = rgb * (1 - r) + IVORY * r
    save(to_img(rgb * tex, al), name)


def strip(name, col, dots, seed, h, amp, cell, w=4200, wave=None, snow=False):
    rng = np.random.default_rng(seed); n = lambda c, o: fbm(4, w, c, o, rng)[0]
    if snow:
        xs = np.arange(w); top = np.full(w, h * .8)
        px = np.cumsum(rng.integers(210, 430, 20)); py = h * (.06 + .36 * rng.random(20))
        for a, b in zip(px, py): top = np.minimum(top, b + np.abs(xs - a) * (.62 + .3 * rng.random()))
        top = top + (n(60, 4) - .5) * 60
    else: top = 14 + amp * n(cell, 3) + 7 * n(9, 2)
    yy = np.arange(h)[:, None]; al = np.clip(yy - top[None], 0, 1).astype(np.float32)
    def extra(rgb, rng):
        if wave is not None:
            for k in range(1, int(h / 46)):
                y = top.min() + k * 46 + 9 * np.sin(np.arange(w) / (52 + 7 * (k % 3)) * 1.0 + k * 1.9); gap = np.sin(np.arange(w) / 171 + k * 2.3) + .5 * np.sin(np.arange(w) / 67 + k)
                m = np.clip(3.4 * np.clip(gap, 0, 1) - np.abs(yy - y[None]) + .5, 0, 1)[..., None]; rgb = rgb * (1 - .75 * m) + wave * .75 * m
        if snow:
            line = top + 120 + 90 * (n(70, 3) - .5) * 2 + 40 * np.sin(np.arange(w) / 31); m = np.clip(np.clip(line, None, h * .62)[None] - yy, 0, 1)[..., None]; rgb = rgb * (1 - m) + IVORY * m
            g = np.gradient(ndi.gaussian_filter(top, 25)); rgb = rgb * (1 - .26 * np.clip(g * 3, 0, 1))[None, :, None]
        return rgb
    paperize(al, col, name, seed, 8, dots, 1 - .28 * (yy / h) * np.ones((1, w)), extra)


def poly(pts, w, h, s=3):
    im = Image.new("L", (w * s, h * s)); ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in pts], fill=255); return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255


def burst(name, col, dots, seed, n=1000, k=17, inner=.55):
    rng = np.random.default_rng(seed); pts = [(n / 2 + math.cos(i * math.pi / k) * n * .48 * (.78 + .22 * rng.random() if i % 2 == 0 else inner * (.85 + .2 * rng.random())), n / 2 + math.sin(i * math.pi / k) * n * .48 * (.78 + .22 * rng.random() if i % 2 == 0 else inner * (.85 + .2 * rng.random()))) for i in range(2 * k)]
    paperize(poly(pts, n, n), col, name, seed, 9, dots)


def puff(k, col, w=620, h=560):
    rng = np.random.default_rng(80 + k); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); f = np.clip(w * .25 - np.hypot(xx - w / 2, yy - h / 2), 0, 1); sh = np.zeros((h, w), np.float32)
    for i in range(9):
        a = i * 2 * math.pi / 9 + rng.random() * .4; r = w * (.13 + .07 * rng.random()); cx, cy = w / 2 + math.cos(a) * w * .25, h / 2 + math.sin(a) * h * .25; d = np.hypot(xx - cx, yy - cy)
        f = np.maximum(f, np.clip(r - d, 0, 1)); sh = np.maximum(sh, np.exp(-((d - r) / 6) ** 2) * np.clip((yy - cy) / r, 0, 1) * .8)
    paperize(f, col, f"puff_{k}.png", 80 + k, 6, SEP, 1 - .22 * sh - .2 * np.clip((yy / h - .45), 0, 1))


def sheet(name, col, dots, seed, w=1300, h=800):
    rng = np.random.default_rng(seed); al = torn_mask(h, w, 24, rng); paperize(al, col, name, seed, 11, dots)


def disc_(name, col, dots, seed, n=900):
    yy, xx = np.mgrid[0:n, 0:n]; paperize(np.clip(n * .48 - np.hypot(xx - n / 2, yy - n / 2), 0, 1).astype(np.float32), col, name, seed, 8, dots, 1 - .15 * yy / n)


def cutout(name, src=None, border=11, seed=1, box=None, tone=.07, dot=6):
    """3D render -> scissor-cut print with an ivory rim and light halftone screen. box = fixed crop, so layers register."""
    im = Image.open(os.path.join(HERE, "renders/props", (src or name) + ".png")).convert("RGBA"); bb = box or im.getbbox(); im = im.crop(bb)
    p = border * 2 + 6; c = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p)); c.paste(im, (p, p)); a = np.asarray(c, np.float32) / 255; al = a[..., 3]; h, w = al.shape; rng = np.random.default_rng(seed)
    m = np.clip(border * (.72 + .6 * fbm(h, w, 34, 4, rng)) - ndi.distance_transform_edt(al < .5) + .5, 0, 1); m = ndi.gaussian_filter(m, .7)
    lab, n = ndi.label(m < .5)                                          # keep big openings, fill pinholes
    if n: sz = ndi.sum(np.ones_like(lab), lab, range(n + 1)); m = np.where((lab > 0) & (sz[lab] < 700), 1, m)
    rgb = np.clip((a[..., :3] - .5) * 1.12 + .5, 0, 1); g = rgb.mean(-1, keepdims=True); rgb = np.clip(g + (rgb - g) * 1.12, 0, 1); rgb *= 1 - tone * halftone(h, w, dot, math.radians(45), 1 - rgb.mean(-1))[..., None]; rgb *= C(255, 248, 232)
    paper = np.ones_like(rgb) * IVORY * (.94 + .1 * fbm(h, w, 8, 2, rng))[..., None]; save(to_img(paper * (1 - al[..., None]) + rgb * al[..., None], m), name + ".png")
    ja = os.path.join(HERE, "renders/props", name + ".json"); an = json.load(open(ja)) if os.path.exists(ja) else []
    if an: x, y, r = an[0]; json.dump([(x - bb[0] + p) / w, (y - bb[1] + p) / h, r / w], open(os.path.join(HERE, "geo", name + ".anchor.json"), "w"))   # dial centre + radius, for the hands


def chart(w=3000, h=1960):
    """South Asia, Mercator, from Natural Earth 1:10m land. Coastlines only: no political borders are drawn."""
    tp = json.load(open(os.path.join(HERE, "geo/land-10m.json"))); sc, tr = tp["transform"]["scale"], tp["transform"]["translate"]; arcs = [np.cumsum(np.array(a, float), 0) * sc + tr for a in tp["arcs"]]
    Y = lambda la: np.degrees(np.log(np.tan(np.pi / 4 + np.radians(la) / 2))); k = 78.; lo0, y0 = 80.0, Y(20.0); proj = lambda ll: np.stack([w / 2 + (ll[:, 0] - lo0) * k, h / 2 - (Y(np.clip(ll[:, 1], -80, 80)) - y0) * k], 1)
    s = 2; im = Image.new("L", (w * s, h * s))
    for g in tp["objects"]["land"]["geometries"]:
        for pl in g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]:
            for j, ring in enumerate(pl): ImageDraw.Draw(im).polygon([tuple(p) for p in proj(np.concatenate([arcs[i] if i >= 0 else arcs[~i][::-1] for i in ring])) * s], fill=0 if j else 255)
    m = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255; g = Image.new("L", (w, h)); d = ImageDraw.Draw(g)
    for q in range(55, 110, 5): x = w / 2 + (q - lo0) * k; d.line([x, 0, x, h], fill=255, width=2)
    for q in range(-10, 50, 5): y = h / 2 - (Y(q) - y0) * k; d.line([0, y, w, y], fill=255, width=2)
    g = np.asarray(g, np.float32)[..., None] / 255; rng = np.random.default_rng(8); sh = ndi.gaussian_filter(np.roll(m, (12, 8), (0, 1)), 9)[..., None]
    sea = np.ones((h, w, 3)) * TEAL * (1 - .45 * sh); land = np.ones((h, w, 3)) * KRAFT; dt = halftone(h, w, 13, .5, np.clip(fbm(h, w, 260, 3, rng) * 1.3 - .3, 0, 1))[..., None]; land = land * (1 - .3 * dt) + SEP * .3 * dt
    e = np.clip(5 - ndi.distance_transform_edt(m > .5) + .5, 0, 1)[..., None]; land = land * (1 - e) + IVORY * e
    rgb = sea * (1 - m[..., None]) + land * m[..., None]; rgb = rgb * (1 - .2 * g) + INK * .2 * g
    Image.fromarray((np.clip(rgb * paper_texture(h, w, rng, .8)[..., None], 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "map.jpg"), quality=91)
    q = 1960 / 2; print("   frac", {n: [round(float(v), 4) for v in proj(np.array([ll]))[0] / [w, h]] for n, ll in dict(BOMBAY=[72.83, 18.95], LINE=[82.5, 25.15], MADRAS=[80.28, 13.08]).items()})


def hands():                                                            # pivot at 80 % of the height
    for n, wd, L_ in (("hand_h", 74, 520), ("hand_m", 52, 770)):
        c = 80; y0 = 800 - L_; q = wd / 2; paperize(poly([(c, y0), (c + q * 1.15, y0 + 95), (c + q * .62, y0 + 130), (c + q * .8, 960), (c - q * .8, 960), (c - q * .62, y0 + 130), (c - q * 1.15, y0 + 95)], 160, 1000), INK, n + ".png", 60, 7)


def night(w=3000, h=1700):                                              # torn night sheet; its right edge is the dawn line
    rng = np.random.default_rng(66); e = w - 60 + 34 * (fbm(4, h, 180, 4, rng)[0] - .5) + 10 * fbm(4, h, 12, 2, rng)[0]; xx = np.arange(w)[None]; paperize(np.clip(e[:, None] - xx, 0, 1).astype(np.float32) * np.ones((h, 1)), C(40, 34, 48), "night.png", 66, 9, C(80, 70, 90))


JOBS = dict(
    bg_kraft=lambda: bg("bg_kraft.jpg", KRAFT, KDEEP, SEP, 1, .34), bg_orange=lambda: bg("bg_orange.jpg", ORANGE, ODEEP, C(246, 168, 48), 2), bg_ink=lambda: bg("bg_ink.jpg", C(52, 40, 36), C(22, 16, 16), SEP, 3, .3), bg_teal=lambda: bg("bg_teal.jpg", C(58, 130, 122), TDEEP, C(150, 190, 160), 4),
    water_a=lambda: strip("water_a.png", TEAL, C(90, 160, 146), 11, 620, 46, 210, wave=IVORY),
    land_a=lambda: strip("land_a.png", SEP, KDEEP * .8, 13, 520, 60, 420), land_b=lambda: strip("land_b.png", C(112, 112, 66), C(66, 78, 50), 14, 560, 170, 620), land_c=lambda: strip("land_c.png", C(60, 50, 48), C(30, 24, 26), 19, 520, 50, 420),
    burst_o=lambda: burst("burst_o.png", ORANGE, C(246, 168, 48), 5), burst_i=lambda: burst("burst_i.png", IVORY, C(246, 168, 48), 6, k=14, inner=.5), burst_k=lambda: burst("burst_k.png", INK, SEP, 7, k=19, inner=.66),
    sheets=lambda: [sheet("sheet_cream.png", IVORY, KRAFT, 41), sheet("sheet_teal.png", TEAL, C(90, 160, 146), 44)],
    sun=lambda: disc_("sun.png", ORANGE, C(246, 168, 48), 45), moon=lambda: disc_("moon.png", IVORY, SEP, 46), chart=chart, hands=hands, night=night,
    **{n: (lambda n=n, i=i: cutout(n, seed=100 + i)) for i, n in enumerate("dial_a dial_b watch tower station hall loco gov lamp coins ballot mill work_a work_b work_c office temple".split())})


def go(j): JOBS[j]()


if __name__ == "__main__":
    with Pool(int(os.environ.get("J", 3))) as p: p.map(go, sys.argv[1:] or list(JOBS), chunksize=1)
