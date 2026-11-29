"""Scenes 1-7. Each scene: fn(ctx, t, fi) -> display float image (H,W,3) in 0..1.
All spacecraft, figures and environments drawn here are original designs."""
import math, functools
import numpy as np, cv2
from matplotlib import mathtext, font_manager
from .core import (F32, Ctx, finish, title_card, tag, note_text, draw_text, smooth, ease_io, ease_out, ease_in,
                   lerp, clamp01, fade_window, star_bg, sample_sky, rot_z, rot_x, polyline, lines_batch, glow_point,
                   disc, GOLD, WHITE, camera_rays, look_at, font_path, bloom, normalize)
from .blackhole import render_bh, project_point
from .stills import still, dust, fog, key
from .geo import Cam, orbit_eye, draw3d, well_grid, cube_edges, shaded_sphere
from timeline import SCENES

SC = {s["n"]: s for s in SCENES}


def overlays(img, ctx, t, n, title_t=(1.0, 10.8), y=None):
    s = SC[n]
    tag(img, ctx, t, s["tag"])
    title_card(img, ctx, t, s["overlay"], title_t[0], title_t[1], y=y)
    return img


def xfade(a, b, w):
    return a * (1 - w) + b * w


def time_echo(img, strength, scales=(1.025, 1.05, 1.08)):
    """Temporal-layer look: faint scaled echoes of the frame (stars split into 'moments')."""
    H, W = img.shape[:2]
    acc = img.copy()
    for i, s in enumerate(scales):
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0.4 * (i + 1), s)
        acc += cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR) * strength * (0.6 ** i) * np.array([0.8, 0.9, 1.1], F32)
    return acc


# ============================================================ 1  opening hook
def s01(ctx, t, fi):
    if t < 7.6:
        p = clamp01((t - 0.0) / 7.6)
        cam_r = lerp(150, 46, ease_in(p) * 0.85 + p * 0.15)
        img = render_bh(ctx, t, cam_r=cam_r, incl_deg=86.5, azim=0.25 * p, vfov=lerp(16, 30, p), r_in=4.6, r_out=24,
                        disk_gain=1.05, doppler=0.6, scale=0.8)
        img *= smooth((t - 0.3) / 2.6) ** 1.5
        img = time_echo(img, 0.16 * smooth((t - 3.6) / 1.5) * smooth((7.4 - t) / 0.8), scales=(1.012, 1.026, 1.042))
        out = finish(img, ctx, fi, "hole", exposure=1.15, bloom_amt=0.45)
    else:
        out = None
    if 6.8 < t < 9.8:
        u = (t - 6.8) / 3.0
        a = still(ctx, t, "astronaut_falling.png", lerp(0.50, 0.55, u), lerp(0.50, 0.47, u), lerp(0.98, 0.80, ease_io(u)),
                  parallax=(lerp(0, 26, u) * ctx.s, lerp(0, -8, u) * ctx.s),
                  swirl=dict(cx=0.78, cy=0.42, omega=0.10, r0=0.32, period=2.6, squash=0.75))
        a = dust(a, ctx, t, 160, seed=4, color=(1, 0.8, 0.6), intensity=0.5, speed=(-8, 3))
        a = finish(a, ctx, fi, "hole", exposure=1.0, bloom_amt=0.3)
        w = smooth((t - 6.8) / 0.8)
        out = a if out is None else xfade(out, a, w)
    if t >= 9.3:
        u = clamp01((t - 9.3) / 1.6)
        b = still(ctx, t, "tesseract_bedrooms.png", lerp(0.30, 0.16, u), lerp(0.42, 0.31, u), lerp(0.85, 0.35, ease_in(u)),
                  parallax=(lerp(0, 30, u) * ctx.s, 0))
        b = finish(b, ctx, fi, "tess", exposure=1.0, bloom_amt=0.35)
        w = smooth((t - 9.3) / 0.5)
        out = b if out is None else xfade(out, b, w)
        if t > 10.6:   # back to the shadow: darkness swallows the frame (dissolve into scene 2)
            k = smooth((t - 10.6) / 1.2)
            out = out * (1 - k)
    # opening title
    a = fade_window(t, 2.4, 8.6, 1.4, 1.0)
    if a > 0:
        px = (62 if not ctx.portrait else 70) * ctx.s
        y = ctx.H * (0.82 if not ctx.portrait else 0.70)
        draw_text(out, ctx, "BEYOND SPACE AND TIME", ctx.W / 2, y + (1 - ease_out((t - 2.4) / 2)) * 10 * ctx.s, px,
                  WHITE, a, "ExtraLight", 0.32, display=True, max_w=ctx.safe[2] - ctx.safe[0])
        draw_text(out, ctx, "INTERSTELLAR  ·  THE REAL SCIENCE BEHIND THE IMPOSSIBLE", ctx.W / 2, y + px * 1.05,
                  px * 0.27, GOLD, a * 0.9, "Regular", 0.22, max_w=ctx.safe[2] - ctx.safe[0])
    return out


# ============================================================ 2  Einstein 1915
@functools.lru_cache(maxsize=2)
def paper_texture(W, H):
    rng = np.random.default_rng(21)
    base = np.ones((H, W), F32) * 0.78
    for s, a in ((3, 0.018), (14, 0.02), (60, 0.028), (200, 0.035)):
        n = cv2.resize(rng.standard_normal((max(2, H // s), max(2, W // s))).astype(F32), (W, H), interpolation=cv2.INTER_CUBIC)
        base += n * a
    fib = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(F32), (0, 0), sigmaX=6, sigmaY=0.6) * 0.05
    base += fib
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    stain = np.exp(-(((xx - W * 0.78) / (W * 0.18)) ** 2 + ((yy - H * 0.25) / (H * 0.2)) ** 2)) * 0.07
    base -= stain
    fold = np.exp(-((xx - W * 0.52) / 3) ** 2) * 0.05
    base -= fold
    return np.clip(base, 0.3, 1)


@functools.lru_cache(maxsize=4)
def equation_img(px):
    """Rendered with matplotlib mathtext (no LaTeX needed)."""
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    fig = Figure(figsize=(12, 2.0), dpi=px)
    fig.patch.set_alpha(0)
    fig.text(0.5, 0.5, r"$R_{\mu\nu}\;-\;\frac{1}{2}\,R\,g_{\mu\nu}\;=\;\frac{8\pi G}{c^{4}}\,T_{\mu\nu}$",
             ha="center", va="center", fontsize=40, color="black", math_fontfamily="cm")
    cv = FigureCanvasAgg(fig); cv.draw()
    a = np.asarray(cv.buffer_rgba())[..., 3].astype(F32) / 255
    ys, xs = np.where(a > 0.02)
    return a[ys.min() - 4: ys.max() + 5, xs.min() - 4: xs.max() + 5]


def _paste_alpha(dst, a, cx, cy, color, opacity=1.0):
    H, W = dst.shape[:2]; h, w = a.shape
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb:
        return
    sub = a[ya - y0: yb - y0, xa - x0: xb - x0][..., None] * opacity
    dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - sub) + np.asarray(color, F32) * sub


def paper_page(ctx, t):
    """Typeset reconstruction of a 1915 page header + field equations (not an original document)."""
    W, H = ctx.W, ctx.H
    PW, PH = int(W * 1.6), int(H * 1.6)
    pg = np.repeat(paper_texture(PW, PH)[..., None], 3, 2) * np.array([1.0, 0.93, 0.80], F32)
    s = PH / 1700
    from PIL import Image, ImageDraw, ImageFont
    serif = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    import glob
    for c in glob.glob("/usr/share/fonts/**/Caladea-Regular.ttf", recursive=True) + glob.glob("/usr/share/fonts/**/FreeSerif.ttf", recursive=True):
        serif = c; break
    im = Image.new("L", (PW, PH), 0); d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(serif, int(64 * s)); f2 = ImageFont.truetype(serif, int(36 * s))
    d.text((PW * 0.5, PH * 0.20), "Die Feldgleichungen der Gravitation.", font=f1, fill=230, anchor="mm")
    d.text((PW * 0.5, PH * 0.27), "Von A. Einstein.", font=f2, fill=200, anchor="mm")
    rng = np.random.default_rng(5)
    for row in range(8):   # body text as soft illegible lines (no fake quotations)
        y = PH * (0.35 + row * 0.03)
        x = PW * 0.18
        while x < PW * 0.82:
            w = rng.uniform(30, 120) * s
            d.line([(x, y), (min(x + w, PW * 0.82), y)], fill=110, width=max(2, int(9 * s)))
            x += w + 18 * s
    a = np.asarray(im, F32) / 255
    a = cv2.GaussianBlur(a, (0, 0), 0.8)
    pg = pg * (1 - a[..., None] * 0.85) + np.array([0.12, 0.10, 0.08], F32) * a[..., None] * 0.85
    eq = equation_img(int(130 * s))
    _paste_alpha(pg, eq, PW * 0.5, PH * 0.66, (0.07, 0.06, 0.05), 0.92)
    return pg


@functools.lru_cache(maxsize=2)
def _paper_cache(W, H):
    class C: pass
    c = C(); c.W, c.H = W, H
    return paper_page(c, 0)


def s02(ctx, t, fi):
    W, H = ctx.W, ctx.H
    pg = _paper_cache(W, H)
    PH, PW = pg.shape[:2]
    # macro tracking across the equation, then pull out
    u = clamp01(t / 6.5)
    zoom = lerp(0.42, 0.70, ease_io(u))
    cx = lerp(0.36, 0.55, ease_io(u)); cy = lerp(0.66, 0.55, ease_io(u))
    scale = zoom * PH / H
    M = np.array([[scale, 0, cx * PW - W / 2 * scale], [0, scale, cy * PH - H / 2 * scale]], F32)
    view = cv2.warpAffine(pg, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    # selective focus band (macro lens depth of field)
    blur = cv2.GaussianBlur(view, (0, 0), 7 * ctx.s)
    yy = np.linspace(-1, 1, H, dtype=F32)[:, None, None]
    focus = np.exp(-((yy - lerp(0.25, 0.0, u)) / 0.55) ** 2)
    view = view * focus + blur * (1 - focus)
    lit = 0.55 + 0.45 * np.exp(-((np.linspace(-1, 1, W, dtype=F32)[None, :, None] - lerp(-0.4, 0.3, u)) / 1.1) ** 2)
    paper = (view ** 2.2) * lit * 0.85
    paper = finish(paper, ctx, fi, "archive", exposure=1.0, bloom_amt=0.1, grain=0.04)
    # spacetime grid emerging from the equation
    k = smooth((t - 5.2) / 2.2)
    out = paper
    if k > 0:
        g = star_bg(ctx, t, yaw=1.2, pitch=0.1, vfov=50) * 0.7
        az = 0.6 + 0.05 * t
        cam = Cam(ctx, orbit_eye(lerp(16, 13, smooth((t - 5) / 7)), az, math.radians(lerp(28, 22, k))), (0, 0, -1.0), vfov=48)
        depth = lerp(0.2, 3.4, smooth((t - 6.0) / 2.5))
        grid = well_grid(L=11, n=23, depth=depth, soft=1.4)
        draw3d(g, cam, grid, (0.95, 0.72, 0.38), 1.3 * ctx.s, 0.75, glow=2.2 * ctx.s, depth_fade=(12, 18))
        p2, z = cam.project(np.array([[0, 0, -depth + 0.9]], F32))
        R = 0.9 / max(z[0], 1) / cam.k * H / 2
        shaded_sphere(g, p2[0, 0], p2[0, 1], R, light=(0.6, 0.5, 0.6), base=(0.20, 0.35, 0.65), rim=(0.5, 0.7, 1.0))
        # orbiting test body bends around the mass
        th = np.linspace(0, 2 * np.pi, 120); rr = 4.5
        orbit = np.stack([rr * np.cos(th), rr * np.sin(th) * 0.95, -depth / np.sqrt(1 + (rr / 1.4) ** 2) + 0.15 + 0 * th], -1)
        draw3d(g, cam, [orbit], (0.6, 0.8, 1.0), 1.0 * ctx.s, 0.35 * k)
        ang = 0.9 * t
        pb, _ = cam.project(np.array([[rr * math.cos(ang), rr * math.sin(ang) * 0.95, -depth / math.sqrt(1 + (rr / 1.4) ** 2) + 0.15]], F32))
        glow_point(g, pb[0, 0], pb[0, 1], 3 * ctx.s, (0.8, 0.9, 1.0), 2.0 * k)
        gfin = finish(g, ctx, fi, "space", bloom_amt=0.4)
        out = xfade(paper, gfin, k)
    note_text(out, ctx, t, "Typeset reconstruction of Einstein's 1915 field equations (modern notation)", 1.0, 5.6,
              px=(18 if not ctx.portrait else 22) * ctx.s, color=(0.30, 0.27, 0.22) if t < 5 else (0.7, 0.7, 0.7))
    note_text(out, ctx, t, "Mass and energy tell spacetime how to curve", 7.6, 11.6, px=(22 if not ctx.portrait else 26) * ctx.s,
              y=ctx.H * (0.75 if not ctx.portrait else 0.66))
    return overlays(out, ctx, t, 2)


# ============================================================ 3  dimensions
def s03(ctx, t, fi):
    W, H = ctx.W, ctx.H
    img = star_bg(ctx, t, yaw=2.4, pitch=0.2, vfov=55) * 0.45
    az = 0.5 + 0.12 * t
    cam = Cam(ctx, orbit_eye(7.5, az, math.radians(22)), (0, 0, 0), vfov=40)
    gold = (0.98, 0.76, 0.42); blue = (0.55, 0.78, 1.0)
    # phase 1: point -> line -> square -> cube
    grow = [clamp01((t - a) / 1.0) for a in (0.3, 1.4, 2.6, 3.8)]
    s = 2.0
    if t < 7.5:
        fade1 = smooth((7.4 - t) / 1.2)
        P0 = np.array([-s / 2, -s / 2, -s / 2], F32)
        segs = []
        e = ease_io(grow[1]) * s
        segs.append(np.stack([P0, P0 + [e, 0, 0]]))
        if grow[2] > 0:
            e2 = ease_io(grow[2]) * s
            segs += [np.stack([P0, P0 + [0, e2, 0]]), np.stack([P0 + [s, 0, 0], P0 + [s, e2, 0]]),
                     np.stack([P0 + [0, e2, 0], P0 + [s, e2, 0]])]
        if grow[3] > 0:
            e3 = ease_io(grow[3]) * s
            base = [P0, P0 + [s, 0, 0], P0 + [s, s, 0], P0 + [0, s, 0]]
            segs += [np.stack([b, b + [0, 0, e3]]) for b in base]
            top = [b + [0, 0, e3] for b in base]
            segs += [np.stack([top[i], top[(i + 1) % 4]]) for i in range(4)]
        draw3d(img, cam, [np.linspace(a, b, 8) for a, b in segs], gold, 2.0 * ctx.s, fade1, glow=3 * ctx.s)
        p, _ = cam.project(P0[None])
        glow_point(img, p[0, 0], p[0, 1], 7 * ctx.s, gold, 4.0 * smooth(t / 0.6) * fade1)
        labels = [("LENGTH", 1.4, P0 + [s / 2, -0.55, -0.35]), ("WIDTH", 2.6, P0 + [s + 0.55, s / 2, -0.35]), ("HEIGHT", 3.8, P0 + [-0.55, -0.3, s / 2])]
    else:
        labels = []
    # phase 2: the cube at successive moments along a time axis + a worldline
    k = smooth((t - 5.6) / 1.6)
    if k > 0:
        tcam = Cam(ctx, orbit_eye(lerp(9, 12, k), 0.9 + 0.05 * t, math.radians(18)), (0, 0, 1.5 * k), vfov=44)
        n = 6
        for i in range(n):
            a = k * smooth((t - 5.8 - i * 0.35) / 0.8) * (0.25 + 0.75 * (i == n - 1 or True)) * (1 - 0.1 * i)
            if a <= 0:
                continue
            zc = i * 1.05 * k
            draw3d(img, tcam, [np.linspace(*e, 8) for e in cube_edges(0.8, (0.9 * math.sin(i * 0.7), 0.6 * math.cos(i * 0.5), zc))],
                   blue if i < n - 1 else gold, 1.3 * ctx.s, a * 0.7, glow=2 * ctx.s)
        # worldline through the slices
        wl_t = np.linspace(0, (n - 1) * 1.05, 80)
        prog = clamp01((t - 7.4) / 3.0)
        m = max(2, int(80 * prog))
        wl = np.stack([0.9 * np.sin(wl_t / 1.05 * 0.7), 0.6 * np.cos(wl_t / 1.05 * 0.5), wl_t * k], -1)[:m]
        draw3d(img, tcam, [wl], (1.0, 0.85, 0.55), 2.2 * ctx.s, k, glow=4 * ctx.s)
        tip, _ = tcam.project(wl[-1:])
        glow_point(img, tip[0, 0], tip[0, 1], 5 * ctx.s, (1, 0.85, 0.6), 2.5 * k)
        axis = np.stack([np.array([1.9, -1.4, -0.4]), np.array([1.9, -1.4, 5.4])])
        draw3d(img, tcam, [np.linspace(*axis, 10)], (0.8, 0.8, 0.8), 1.2 * ctx.s, 0.6 * k)
        ap, _ = tcam.project(np.array([[1.9, -1.4, 5.75]], F32))
        lab_t = ap[0]
    out = finish(img, ctx, fi, "space", bloom_amt=0.45)
    px = (18 if not ctx.portrait else 22) * ctx.s
    for txt, t0, P in labels:
        p, _ = cam.project(np.asarray(P, F32)[None])
        draw_text(out, ctx, txt, p[0, 0], p[0, 1], px, (0.9, 0.8, 0.6), fade_window(t, t0 + 0.3, 7.0, 0.6, 0.8), "Medium", 0.2)
    if k > 0:
        draw_text(out, ctx, "TIME", lab_t[0], lab_t[1], px, (0.85, 0.85, 0.85), k * fade_window(t, 6, 12.2), "Medium", 0.25)
        note_text(out, ctx, t, "Worldline: an object's path through space and time", 8.2, 11.5, px=px * 1.1,
                  y=ctx.H * (0.75 if not ctx.portrait else 0.68))
    return overlays(out, ctx, t, 3)


# ============================================================ 4  Earth is dying (original reconstruction)
@functools.lru_cache(maxsize=2)
def _corn_layers(W, H, seed=8):
    """Pre-drawn cornfield layers (RGBA float) at 3 depths: stalks with filled, curved leaf blades and tassels."""
    rng = np.random.default_rng(seed)
    layers = []
    specs = [(420, 0.08, 0.14, 1.6, (0.42, 0.38, 0.22)),
             (170, 0.22, 0.36, 3.2, (0.27, 0.27, 0.13)),
             (46, 0.65, 1.10, 7.5, (0.11, 0.11, 0.05))]
    sc = W / 1920
    for li, (n, hmin, hmax, wid, col) in enumerate(specs):
        TW = W * 2
        mask = np.zeros((H, TW), np.uint8)
        light = np.zeros((H, TW), np.uint8)
        ground = H * (0.70 + 0.09 * li)
        for i in range(n):
            x = rng.uniform(0, TW); h = rng.uniform(hmin, hmax) * H
            lean = rng.normal(0, 0.03) * h
            yb = ground + rng.uniform(0, 0.04) * H
            top = (x + lean, yb - h)
            pts = np.array([[x, yb], [x + lean * 0.4, yb - h * 0.5], top])
            cv2.polylines(mask, [np.round(pts * 4).astype(np.int32).reshape(-1, 1, 2)], False, 255, max(1, int(wid * sc)), cv2.LINE_AA, shift=2)
            for j in range(7):   # leaf blades: tapered arcs that droop
                q = rng.uniform(0.2, 0.92)
                sx, sy = x + lean * q, yb - h * q
                d = 1 if j % 2 == 0 else -1
                L = h * rng.uniform(0.16, 0.30)
                tt = np.linspace(0, 1, 9)
                cx_ = sx + d * L * tt
                cy_ = sy - L * 0.35 * np.sin(tt * np.pi * 0.8) + L * 0.45 * tt ** 2
                wdt = wid * sc * 2.4 * (1 - tt) + 0.6
                upper = np.stack([cx_, cy_ - wdt], -1); lower = np.stack([cx_, cy_ + wdt], -1)[::-1]
                poly = np.round(np.concatenate([upper, lower]) * 4).astype(np.int32)
                cv2.fillPoly(mask, [poly], 255, cv2.LINE_AA, shift=2)
                if d > 0:
                    cv2.fillPoly(light, [poly], 255, cv2.LINE_AA, shift=2)
            for k in range(5):  # tassel
                a = -math.pi / 2 + rng.uniform(-0.6, 0.6)
                e = (top[0] + math.cos(a) * h * 0.06, top[1] + math.sin(a) * h * 0.06)
                cv2.line(mask, (int(top[0] * 4), int(top[1] * 4)), (int(e[0] * 4), int(e[1] * 4)), 255, max(1, int(wid * sc * 0.5)), cv2.LINE_AA, shift=2)
        mask[int(ground + 0.03 * H):] = 255
        a = mask.astype(F32) / 255
        lt = light.astype(F32) / 255
        canvas = np.zeros((H, TW, 4), F32)
        canvas[..., :3] = np.asarray(col, F32) * (1 + 0.35 * lt[..., None])
        canvas[..., 3] = a
        layers.append(canvas)
    return layers


def dust_sky(ctx, t, storm=0.5):
    W, H = ctx.W, ctx.H
    y = np.linspace(0, 1, H, dtype=F32)[:, None, None]
    sky = (1 - y) * np.array([0.55, 0.42, 0.28], F32) + y * np.array([0.85, 0.66, 0.42], F32)
    sun_x, sun_y = W * 0.72, H * 0.30
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    d = np.sqrt((xx - sun_x) ** 2 + (yy - sun_y) ** 2) / H
    sky = sky + (np.exp(-d * 9) * 0.9 + np.exp(-d * 2.5) * 0.25)[..., None] * np.array([1.0, 0.8, 0.5], F32)
    # dust storm wall on the horizon
    f = fog(ctx, t, seed=9, scale=0.5, speed=(0.012, 0.0), contrast=1.6)
    wall_top = H * (0.62 - 0.30 * storm) + (f - 0.5) * H * 0.18
    wall = clamp01((yy - wall_top) / (H * 0.12))
    sky = sky * (1 - wall[..., None] * 0.75) + wall[..., None] * np.array([0.30, 0.20, 0.12], F32) * (0.6 + 0.6 * f[..., None])
    return sky


def s04(ctx, t, fi):
    W, H = ctx.W, ctx.H
    out = None
    if t < 6.0:   # low tracking shot across the field toward the farmhouse
        img = dust_sky(ctx, t, storm=0.25 + 0.03 * t) * 0.9
        # farmhouse silhouette on horizon
        hx = W * (0.30 if not ctx.portrait else 0.42) - t * 6 * ctx.s; hy = H * 0.72
        sc = H / 1080
        house = np.array([[0, 0], [0, -60], [45, -95], [90, -60], [90, 0]]) * sc + [hx, hy]
        barn = np.array([[110, 0], [110, -45], [150, -70], [190, -45], [190, 0]]) * sc + [hx, hy]
        poly = np.zeros((H, W), np.uint8)
        cv2.fillPoly(poly, [np.round(house * 4).astype(np.int32), np.round(barn * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
        cv2.line(poly, (int(hx + 230 * sc), int(hy)), (int(hx + 230 * sc), int(hy - 120 * sc)), 255, max(1, int(3 * sc)), cv2.LINE_AA)
        for k in range(6):   # wind pump blades
            a = t * 2.4 + k * math.pi / 3
            cv2.line(poly, (int(hx + 230 * sc), int(hy - 120 * sc)),
                     (int(hx + 230 * sc + 22 * sc * math.cos(a)), int(hy - 120 * sc + 22 * sc * math.sin(a))), 255, max(1, int(2 * sc)), cv2.LINE_AA)
        pm = poly.astype(F32)[..., None] / 255 * 0.85
        img = img * (1 - pm) + np.array([0.12, 0.09, 0.06], F32) * pm
        win = disc(np.zeros_like(img), hx + 30 * sc, hy - 30 * sc, 6 * sc, (1.0, 0.7, 0.35))
        img += win * 1.5
        # two small original silhouettes at the field edge (parent and child), not character likenesses
        for (px_, h_) in ((0.56, 1.0), (0.585, 0.62)):
            fx = W * px_ - t * 9 * ctx.s; fy = H * 0.80
            disc(img, fx, fy - 70 * sc * h_, 7 * sc * h_, (0.07, 0.05, 0.04))
            cv2.fillPoly(img, [np.round(np.array([[fx - 9 * h_ * sc, fy], [fx - 7 * h_ * sc, fy - 60 * h_ * sc],
                                                  [fx + 7 * h_ * sc, fy - 60 * h_ * sc], [fx + 9 * h_ * sc, fy]]) * 4).astype(np.int32)],
                         (0.07, 0.05, 0.04), cv2.LINE_AA, shift=2)
        # corn layers with parallax + sway
        for li, L in enumerate(_corn_layers(W, H)):
            spd = (12, 40, 140)[li] * ctx.s
            off = (t * spd) % L.shape[1]
            sway = math.sin(t * 1.3 + li) * (2 + 3 * li) * ctx.s
            M = np.array([[1, 0.015 * math.sin(t * 1.1 + li), -off + sway], [0, 1, 0]], F32)
            lay = cv2.warpAffine(L, M, (W, H), borderMode=cv2.BORDER_WRAP)
            a = lay[..., 3:4]
            shade = lay[..., :3] * (0.7 + 0.5 * img.mean(axis=2, keepdims=True))
            img = img * (1 - a) + shade * a
        f = fog(ctx, t, seed=12, scale=0.6, speed=(0.03, 0.0))
        img = img * (1 - 0.25 * f[..., None]) + 0.25 * f[..., None] * np.array([0.7, 0.55, 0.38], F32)
        img = dust(img, ctx, t, 300, seed=7, color=(0.9, 0.75, 0.5), intensity=0.25, speed=(14, -1))
        out = finish(img ** 2.2 * 1.3, ctx, fi, "earth", bloom_amt=0.25, grain=0.035)
    if 5.2 < t < 9.0:   # wristwatch close-up (shared watch renderer)
        from .scenes_c import watch_closeup
        w = watch_closeup(ctx, t + 40, fi, warm=True, morse=False, dial_scale=0.9)
        a = smooth((t - 5.2) / 0.8)
        out = w if out is None else xfade(out, w, a)
    if t >= 8.4:  # wide launch
        u = t - 8.4
        img = dust_sky(ctx, t, storm=0.4) * lerp(0.9, 0.55, smooth(u / 3))
        lx = W * (0.5 if ctx.portrait else 0.58)
        h = H * (0.74 - 0.45 * ease_in(clamp01(u / 3.6)))
        trail = np.zeros((H, W), F32)
        cv2.line(trail, (int(lx), int(H * 0.74)), (int(lx), int(h)), 1.0, max(2, int(5 * ctx.s)), cv2.LINE_AA)
        smoke = cv2.GaussianBlur(trail, (0, 0), 16 * ctx.s) * 1.6
        img = img * (1 - 0.6 * smoke[..., None]) + smoke[..., None] * np.array([0.55, 0.48, 0.40], F32)
        img += cv2.GaussianBlur(trail, (0, 0), 3 * ctx.s)[..., None] * np.array([0.6, 0.5, 0.4], F32)
        glow_point(img, lx, h, 10 * ctx.s, (1.0, 0.75, 0.4), 3.5)
        glow_point(img, lx, h, 60 * ctx.s, (1.0, 0.6, 0.3), 0.6)
        ground = np.zeros((H, W, 1), F32); ground[int(H * 0.76):] = 1
        img = img * (1 - ground * 0.9) + ground * 0.9 * np.array([0.08, 0.06, 0.04], F32)
        launch = finish(img ** 2.2 * 1.2, ctx, fi, "earth", bloom_amt=0.5, grain=0.035)
        a = smooth((t - 8.4) / 0.7)
        out = launch if out is None else xfade(out, launch, a)
    return overlays(out, ctx, t, 4)


# ============================================================ 5  Saturn + wormhole
def saturn_render(ctx, t, eye, target, vfov, sun=(-0.6, -0.55, 0.35), sky_rot=None):
    """Ray-cast Saturn (oblate spheroid) with ring system, ring shadows and planet shadow."""
    W, H = ctx.W, ctx.H
    f, r, u = look_at(eye, target)
    d = camera_rays(ctx, f, r, u, vfov)
    img = sample_sky(d, rot=sky_rot) * 0.6
    O = np.asarray(eye, F32); S = np.asarray(sun, F32); S /= np.linalg.norm(S)
    a, c = 1.0, 0.90   # equatorial / polar radius
    # ellipsoid intersection
    dd = d / np.array([a, a, c], F32); oo = O / np.array([a, a, c], F32)
    A = (dd * dd).sum(-1); B = 2 * (dd @ oo); C = float(oo @ oo) - 1
    disc_ = B * B - 4 * A * C
    hitp = disc_ > 0
    tp = np.where(hitp, (-B - np.sqrt(np.maximum(disc_, 0))) / (2 * A), np.inf)
    hitp &= tp > 0
    P = O + d * np.where(hitp, tp, 0)[..., None]
    N = normalize(P / np.array([a * a, a * a, c * c], F32))
    lat = np.arcsin(np.clip(P[..., 2] / c, -1, 1))
    lam = np.clip(N @ S, 0, 1)
    band = 0.5 + 0.5 * np.sin(lat * 22 + 1.3 * np.sin(lat * 7)) * 0.35 + 0.15 * np.sin(lat * 61)
    pcol = np.stack([0.80 * band + 0.12, 0.68 * band + 0.10, 0.48 * band + 0.06], -1)
    # ring shadow on planet: ray from P toward sun crossing z=0 within ring radii
    ts = -P[..., 2] / np.where(np.abs(S[2]) > 1e-4, S[2], 1e-4)
    Q = P + S * ts[..., None]
    rq = np.sqrt(Q[..., 0] ** 2 + Q[..., 1] ** 2)
    ring_op = ring_opacity(rq)
    shadow = np.where(ts > 0, 1 - 0.85 * ring_op, 1)
    planet = pcol * (0.02 + lam[..., None] * shadow[..., None])
    # rings: plane z=0
    tr = -O[2] / np.where(np.abs(d[..., 2]) > 1e-6, d[..., 2], 1e-6)
    R = O + d * tr[..., None]
    rr = np.sqrt(R[..., 0] ** 2 + R[..., 1] ** 2)
    rop = np.where(tr > 0, ring_opacity(rr), 0)
    # planet shadow on rings: ray from ring point toward sun hits the planet?
    oo2 = R / np.array([a, a, c], F32); dd2 = S / np.array([a, a, c], F32)
    A2 = float(dd2 @ dd2); B2 = 2 * (oo2 @ dd2); C2 = (oo2 * oo2).sum(-1) - 1
    insh = (B2 * B2 - 4 * A2 * C2 > 0) & (-B2 > 0)
    ring_lit = 0.12 + 0.88 * (~insh)
    ring_col = ring_color(rr) * 0.55 * ring_lit[..., None]
    front = tr < tp
    img = np.where(hitp[..., None], planet, img)
    rop3 = rop[..., None]
    behind = (~front) & hitp
    img = np.where(behind[..., None], img, img * (1 - rop3) + ring_col * rop3)
    return img.astype(F32)


def ring_opacity(r):
    # radii in planet equatorial radii: C ring 1.24-1.53, B 1.53-1.95, Cassini 1.95-2.03, A 2.03-2.27 (Encke ~2.21)
    o = np.zeros_like(r)
    o = np.where((r > 1.24) & (r < 1.53), 0.12 + 0.05 * np.sin(r * 40), o)
    o = np.where((r >= 1.53) & (r < 1.95), 0.78 + 0.10 * np.sin(r * 60) + 0.06 * np.sin(r * 23), o)
    o = np.where((r >= 1.95) & (r < 2.03), 0.05, o)
    o = np.where((r >= 2.03) & (r < 2.27), 0.55 + 0.08 * np.sin(r * 45), o)
    o = np.where((r > 2.205) & (r < 2.215), 0.05, o)
    return np.clip(o, 0, 1)


def ring_color(r):
    t = np.clip((r - 1.24) / (2.27 - 1.24), 0, 1)[..., None]
    return (1 - t) * np.array([0.55, 0.50, 0.44], F32) + t * np.array([0.85, 0.76, 0.62], F32)


def wormhole_lens(img_lin, ctx, cx, cy, R, t, other_sky_rot):
    """Spherical wormhole: Einstein-ring lensing of the local view outside, another sky inside."""
    H, W = img_lin.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    dx, dy = xx - cx, yy - cy
    rr = np.sqrt(dx * dx + dy * dy) + 1e-3
    thE = R * 1.25
    beta = rr - thE * thE / rr               # point-lens mapping (outside the throat)
    sx = cx + dx / rr * beta; sy = cy + dy / rr * beta
    lensed = cv2.remap(img_lin, sx.astype(F32), sy.astype(F32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    w = clamp01((rr - R) / (R * 0.06))[..., None]
    far = clamp01((rr - R * 4) / (R * 2))[..., None]
    outside = lensed * (1 - far) + img_lin * far
    # inside: fisheye view of a different region of the universe (rotated sky + warm galaxy glow)
    q = np.clip(rr / R, 0, 1)
    th = q * math.pi * 0.62
    phi = np.arctan2(dy, dx)
    dirs = np.stack([np.cos(th), np.sin(th) * np.cos(phi), np.sin(th) * np.sin(phi)], -1).astype(F32)
    inside = sample_sky(dirs, rot=other_sky_rot) * 1.6
    gal = np.exp(-((dx / R + 0.25) ** 2 * 6 + (dy / R - 0.1) ** 2 * 30))[..., None] * np.array([1.0, 0.85, 0.6], F32) * 0.9
    inside = inside + gal
    ring = np.exp(-((rr - R) / (R * 0.025)) ** 2)[..., None] * np.array([0.9, 0.85, 1.0], F32) * 0.8
    return inside * (1 - w) + outside * w + ring


def s05(ctx, t, fi):
    W, H = ctx.W, ctx.H
    u = clamp01(t / 12)
    az = lerp(-0.9, -0.35, ease_io(u))
    dist = lerp(9.0, 7.5, ease_io(u))
    eye = orbit_eye(dist, az, math.radians(lerp(14, 9, u)))
    tgt = np.array([0, 0, 0] if not ctx.portrait else [0, 0, 0.25], F32)
    f_, r_, u_ = look_at(eye, tgt)
    shift = 6.5 * ease_io(clamp01((t - 4.6) / 4.2))    # camera pans toward the wormhole; Saturn leaves frame
    tgt = tgt + (r_ * shift if not ctx.portrait else u_ * -shift)
    img = saturn_render(ctx, t, eye, tuple(tgt), vfov=31 if not ctx.portrait else 40)
    k = smooth((t - 2.6) / 2.0)
    if k > 0:
        v = ease_io(clamp01((t - 4.6) / 6.5))
        if not ctx.portrait:
            cx, cy = W * lerp(0.84, 0.64, v), H * lerp(0.36, 0.44, v)
            R = H * lerp(0.035, 0.20, ease_in(clamp01((t - 2.6) / 9.4)))
        else:
            cx, cy = W * lerp(0.75, 0.5, v), H * lerp(0.18, 0.30, v)
            R = W * lerp(0.05, 0.25, ease_in(clamp01((t - 2.6) / 9.4)))
        R *= k
        if R > 2:
            img = wormhole_lens(img, ctx, cx, cy, R, t, rot_z(2.1) @ rot_x(0.7))
    out = finish(img, ctx, fi, "space", bloom_amt=0.35, exposure=1.1)
    # Einstein-Rosen bridge embedding diagram (Flamm's paraboloid) as a golden inset
    a = fade_window(t, 7.0, 11.7, 0.9, 0.6)
    if a > 0:
        if ctx.portrait:
            ox, oy, sc = W * 0.5, H * 0.58, W * 0.13
        else:
            ox, oy, sc = W * 0.22, H * 0.46, H * 0.10
        segs = []
        rs = 1.0
        rad = np.linspace(rs, 3.2, 26)
        z = 2 * np.sqrt(rs * (rad - rs))     # Flamm: z = 2 sqrt(rs (r - rs))
        tilt = 0.32
        for sgn in (1, -1):
            for rk, zk in zip(rad[::3], z[::3]):
                th = np.linspace(0, 2 * np.pi, 60)
                segs.append(np.stack([ox + sc * rk * np.cos(th), oy - sgn * sc * zk * 0.55 + sc * rk * np.sin(th) * tilt], -1))
            for ph in np.linspace(0, 2 * np.pi, 16, endpoint=False):
                segs.append(np.stack([ox + sc * rad * np.cos(ph), oy - sgn * sc * z * 0.55 + sc * rad * np.sin(ph) * tilt], -1))
        draw_lines = out.copy()
        lines_batch(draw_lines, segs, (0.95, 0.75, 0.42), 1.2 * ctx.s, 0.85, glow=1.5 * ctx.s)
        out = out * (1 - a) + draw_lines * a
        px = (17 if not ctx.portrait else 21) * ctx.s
        draw_text(out, ctx, "EINSTEIN–ROSEN BRIDGE  (embedding diagram)", ox, oy + sc * 2.6, px, (0.9, 0.78, 0.55), a, "Medium", 0.12)
        draw_text(out, ctx, "a mathematical solution — not traversable", ox, oy + sc * 2.6 + px * 1.5, px * 0.9, (0.75, 0.74, 0.7), a)
    note_text(out, ctx, t, "Illustration: no wormhole has ever been observed", 7.5, 11.6,
              px=(18 if not ctx.portrait else 22) * ctx.s, y=ctx.H * (0.93 if not ctx.portrait else 0.785))
    return overlays(out, ctx, t, 5, title_t=(1.2, 6.6))


# ============================================================ 6  shortcut through spacetime
def s06(ctx, t, fi):
    W, H = ctx.W, ctx.H
    out = None
    if t < 5.6:
        img = star_bg(ctx, t, yaw=0.3, pitch=-0.1, vfov=55) * 0.5
        fold = ease_io(clamp01((t - 0.8) / 2.6))
        cam = Cam(ctx, orbit_eye(lerp(13, 11, t / 6), 0.35 + 0.05 * t, math.radians(lerp(20, 12, fold))), (0, 0, 1.6 * fold), vfov=50)
        L = 6.0
        s = np.linspace(-L, L, 70, dtype=F32)
        def sheet(xs, ys):
            # fold the sheet around the y axis into a U (A and B end up facing each other)
            ang = xs / L * math.pi / 2 * fold
            Rf = L / (math.pi / 2) if fold > 1e-3 else 1e9
            X = np.where(fold > 1e-3, Rf * np.sin(ang) / max(fold, 1e-3) * fold, xs) if False else xs
            if fold > 1e-3:
                Rb = 2 * L / (math.pi * fold)
                X = Rb * np.sin(xs / Rb)
                Z = Rb * (1 - np.cos(xs / Rb))
            else:
                X, Z = xs, np.zeros_like(xs)
            return np.stack([X, ys, Z], -1)
        lines = []
        for v in np.linspace(-L * 0.6, L * 0.6, 11, dtype=F32):
            lines.append(sheet(s, np.full_like(s, v)))
        for v in np.linspace(-L, L, 19, dtype=F32):
            lines.append(sheet(np.full_like(s[:40], v), np.linspace(-L * 0.6, L * 0.6, 40, dtype=F32)))
        draw3d(img, cam, lines, (0.5, 0.72, 1.0), 1.2 * ctx.s, 0.7, glow=2 * ctx.s, depth_fade=(10, 15))
        A = sheet(np.array([-L * 0.8], F32), np.array([0], F32))[0]
        B = sheet(np.array([L * 0.8], F32), np.array([0], F32))[0]
        pa, _ = cam.project(A[None]); pb, _ = cam.project(B[None])
        glow_point(img, pa[0, 0], pa[0, 1], 5 * ctx.s, (1, 0.8, 0.5), 3)
        glow_point(img, pb[0, 0], pb[0, 1], 5 * ctx.s, (1, 0.8, 0.5), 3)
        # long path along the sheet vs the bridge
        tube = smooth((t - 3.2) / 1.4)
        if tube > 0:
            th = np.linspace(0, 2 * np.pi, 40)
            rings = []
            for q in np.linspace(0, 1, 9):
                P = A * (1 - q) + B * q
                rad = 0.35 + 0.9 * (2 * q - 1) ** 2
                ax = normalize(B - A)
                e1 = normalize(np.cross(ax, [0, 1, 0])); e2 = np.cross(ax, e1)
                rings.append(P + rad * (np.outer(np.cos(th), e1) + np.outer(np.sin(th), e2)))
            draw3d(img, cam, rings, (1.0, 0.78, 0.45), 1.2 * ctx.s, tube * 0.9, glow=2.5 * ctx.s)
        out = finish(img, ctx, fi, "space", bloom_amt=0.4)
        px = (18 if not ctx.portrait else 22) * ctx.s
        draw_text(out, ctx, "A", pa[0, 0], pa[0, 1] - 22 * ctx.s, px * 1.3, GOLD, fade_window(t, 0.6, 5.4), "SemiBold")
        draw_text(out, ctx, "B", pb[0, 0], pb[0, 1] - 22 * ctx.s, px * 1.3, GOLD, fade_window(t, 0.6, 5.4), "SemiBold")
    if 4.8 < t < 8.8:
        u = clamp01((t - 4.8) / 4.0)
        # user still: the ship entering the wormhole (crop avoids all embedded labels)
        cx, cy = (1060 / 1672, 455 / 941)
        img = still(ctx, t, "wormhole_infographic.png", lerp(cx - 0.02, cx + 0.02, u), cy, lerp(0.42, 0.22, ease_in(u)),
                    swirl=dict(cx=1250 / 1672, cy=420 / 941, omega=0.12, r0=0.35, period=2.4))
        img = dust(img, ctx, t, 200, seed=17, color=(0.7, 0.75, 1.0), intensity=0.6, speed=(-30, 0))
        s2 = finish(img, ctx, fi, "space", bloom_amt=0.35)
        a = smooth((t - 4.8) / 0.8)
        out = s2 if out is None else xfade(out, s2, a)
    if t >= 8.2:  # procedural tunnel flight
        u = t - 8.2
        yy, xx = np.mgrid[0:H, 0:W].astype(F32)
        cx, cy = W / 2 + 30 * math.sin(u * 0.8) * ctx.s, H / 2 + 20 * math.cos(u * 0.6) * ctx.s
        dx, dy = (xx - cx) / H, (yy - cy) / H
        r = np.sqrt(dx * dx + dy * dy) + 1e-4
        ang = np.arctan2(dy, dx)
        depth = 0.25 / r + u * 3.2
        from .blackhole import disk_texture
        tex = disk_texture()
        mx = ((ang / (2 * np.pi) + 0.5 + 0.05 * depth) % 1.0 * tex.shape[1]).astype(F32)
        my = ((depth * 30) % tex.shape[0]).astype(F32)
        n = cv2.remap(tex, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        streak = np.clip(0.5 + 0.5 * np.tanh(1.4 * n), 0, 1) ** 4
        fall = np.clip(r * 3.2, 0, 1) ** 1.2
        col = (np.array([0.45, 0.5, 1.0], F32) * (1 - fall[..., None]) + np.array([0.9, 0.6, 1.0], F32) * fall[..., None])
        img = streak[..., None] * col * fall[..., None] * 1.1 + np.exp(-r * 22)[..., None] * 1.6
        flash = smooth((t - 11.2) / 0.6)
        img = img * (1 + 5 * flash)
        s3 = finish(img, ctx, fi, "space", bloom_amt=0.6)
        a = smooth((t - 8.2) / 0.7)
        out = s3 if out is None else xfade(out, s3, a)
    note_text(out, ctx, t, "Folding the sheet is only a picture: real spacetime has no outside to fold into", 1.6, 5.2,
              px=(18 if not ctx.portrait else 21) * ctx.s, y=ctx.H * (0.93 if not ctx.portrait else 0.785))
    return overlays(out, ctx, t, 6)


# ============================================================ 7  Gargantua
def tiny_ship(img, x, y, s, ang=0.0, light=1.0):
    """Original-design spacecraft (seen tiny): a long spine with a forward sensor ring and a lit engine block."""
    c, sn = math.cos(ang), math.sin(ang)
    def P(px, py):
        return (int((x + (c * px - sn * py) * s) * 16), int((y + (sn * px + c * py) * s) * 16))
    col = (0.62 * light, 0.62 * light, 0.66 * light)
    cv2.line(img, P(-14, 0), P(14, 0), col, max(1, int(s * 1.6)), cv2.LINE_AA, shift=4)
    cv2.ellipse(img, P(10, 0), (int(s * 3 * 16), int(s * 6 * 16)), math.degrees(ang), 0, 360, col, max(1, int(s * 0.9)), cv2.LINE_AA, shift=4)
    cv2.rectangle(img, P(-15, -3), P(-9, 3), col, -1, cv2.LINE_AA, shift=4)
    ex, ey = x - c * 16 * s, y - sn * 16 * s
    glow_point(img, ex, ey, 1.6 * s, (0.6, 0.8, 1.0), 2.5 * light)


def s07(ctx, t, fi):
    W, H = ctx.W, ctx.H
    out = None
    if t < 8.2:
        u = clamp01(t / 8.2)
        flash = 1 - smooth(t / 0.9)
        img = render_bh(ctx, t + 20, cam_r=lerp(78, 64, ease_io(u)), incl_deg=lerp(83.5, 85.5, u), azim=lerp(-0.25, 0.15, u),
                        vfov=lerp(26, 24, u), r_in=4.4, r_out=27, disk_gain=1.1, doppler=0.55, scale=0.85,
                        pitch=(0.0 if not ctx.portrait else -0.05))
        img = img * (1 + 5 * flash) + flash * 0.5
        sx = W * lerp(0.18, 0.26, u) if not ctx.portrait else W * lerp(0.2, 0.3, u)
        sy = H * lerp(0.30, 0.33, u) if not ctx.portrait else H * 0.28
        tiny_ship(img, sx, sy, 0.75 * ctx.s, ang=0.15, light=1.0)
        out = finish(img, ctx, fi, "hole", exposure=1.1, bloom_amt=0.5)
        px = (17 if not ctx.portrait else 21) * ctx.s
        draw_text(out, ctx, "spacecraft (to scale: tiny)", sx, sy + 26 * ctx.s, px, (0.8, 0.8, 0.8), fade_window(t, 2.0, 6.0) * 0.8)
    if t > 7.4:
        u = clamp01((t - 7.4) / 5.0)
        if not ctx.portrait:
            cx, cy, z = lerp(0.52, 0.56, u), lerp(0.47, 0.45, u), lerp(0.92, 0.78, ease_io(u))
        else:
            cx, cy, z = lerp(0.42, 0.50, u), 0.5, lerp(0.95, 0.82, ease_io(u))
        img = still(ctx, t, "ringship_blackhole.png", cx, cy, z, parallax=(lerp(0, 22, u) * ctx.s, lerp(0, 6, u) * ctx.s),
                    swirl=dict(cx=1290 / 1672, cy=330 / 941, omega=0.07, r0=0.42, period=3.4, squash=0.55))
        img = dust(img, ctx, t, 120, seed=23, color=(1, 0.8, 0.6), intensity=0.35, speed=(-6, 1))
        s2 = finish(img, ctx, fi, "hole", exposure=1.0, bloom_amt=0.35)
        a = smooth((t - 7.4) / 0.8)
        out = s2 if out is None else xfade(out, s2, a)
    note_text(out, ctx, t, "Ray-traced model (non-spinning approximation, illustrative)", 1.4, 7.2,
              px=(17 if not ctx.portrait else 21) * ctx.s, y=ctx.H * (0.93 if not ctx.portrait else 0.785))
    return overlays(out, ctx, t, 7)
