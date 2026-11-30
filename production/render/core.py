"""Shared rendering utilities: canvas context, sky, text, bloom, grading, grain."""
import os, functools, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORK = f"{ROOT}/work"
ASSETS = f"{ROOT}/assets/images"
FONT_DIR = "/usr/share/fonts/opentype/inter"
F32 = np.float32
NO_TEXT = bool(os.environ.get("NO_TEXT"))   # clean plates (e.g. for the Short, which gets its own captions)


def font_path(weight="Regular", display=False):
    name = f"Inter{'Display' if display else ''}-{weight}.otf"
    for d in (FONT_DIR, "/usr/share/fonts/truetype/inter", "/usr/share/fonts"):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    import glob
    hits = glob.glob(f"/usr/share/fonts/**/{name}", recursive=True)
    return hits[0] if hits else glob.glob("/usr/share/fonts/**/DejaVuSans.ttf", recursive=True)[0]


class Ctx:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.portrait = H > W
        self.s = min(W, H) / 1080.0       # ui scale
        self.aspect = W / H
        # safe zones (fractions) — vertical edition per brief: top 12 %, bottom 20 %, sides 8 %
        if self.portrait:
            self.safe = (0.08 * W, 0.12 * H, 0.92 * W, 0.80 * H)
        else:
            self.safe = (0.05 * W, 0.07 * H, 0.95 * W, 0.90 * H)


# ---------------------------------------------------------------- easing / math
def clamp01(x):
    return np.clip(x, 0.0, 1.0)


def smooth(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ease_io(x):  # cubic bezier-like ease in/out
    x = clamp01(x)
    return np.where(x < 0.5, 4 * x ** 3, 1 - (-2 * x + 2) ** 3 / 2) if isinstance(x, np.ndarray) else (
        4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2)


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = clamp01(x)
    return x ** 3


def lerp(a, b, t):
    return a + (b - a) * t


def fade_window(t, t0, t1, fin=0.6, fout=0.6):
    """0..1 opacity: fades in at t0, out at t1."""
    return float(smooth((t - t0) / fin) * smooth((t1 - t) / fout))


def normalize(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def look_at(eye, target, up=(0, 0, 1)):
    f = np.asarray(target, F32) - np.asarray(eye, F32); f /= np.linalg.norm(f)
    r = np.cross(f, np.asarray(up, F32)); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return f.astype(F32), r.astype(F32), u.astype(F32)


@functools.lru_cache(maxsize=8)
def _pix_grid(W, H):
    x = (np.arange(W, dtype=F32) + 0.5 - W / 2) / (H / 2)
    y = (H / 2 - np.arange(H, dtype=F32) - 0.5) / (H / 2)
    return np.meshgrid(x, y)


def camera_rays(ctx, fwd, right, up, vfov_deg):
    """Unit ray directions (H,W,3). vfov refers to the landscape height; portrait keeps
    the same horizontal coverage-equivalent by using the short side."""
    X, Y = _pix_grid(ctx.W, ctx.H)
    # field of view defined on the short image side so both editions frame the subject alike
    k = math.tan(math.radians(vfov_deg) / 2)
    if ctx.portrait:
        k *= ctx.H / ctx.W * 0.62   # portrait: wider vertical coverage, subject stays large
    d = fwd[None, None] + (X[..., None] * right[None, None] + Y[..., None] * up[None, None]) * k
    return normalize(d).astype(F32)


# ---------------------------------------------------------------- sky
def _make_sky(Wsky=4096, Hsky=2048, seed=11):
    rng = np.random.default_rng(seed)
    img = np.zeros((Hsky, Wsky, 3), F32)
    lon = (np.arange(Wsky) + 0.5) / Wsky * 2 * np.pi - np.pi
    lat = np.pi / 2 - (np.arange(Hsky) + 0.5) / Hsky * np.pi
    LON, LAT = np.meshgrid(lon, lat)
    # galactic band along a tilted great circle
    dirs = np.stack([np.cos(LAT) * np.cos(LON), np.cos(LAT) * np.sin(LON), np.sin(LAT)], -1)
    gal_n = normalize(np.array([0.25, -0.35, 0.9], F32))
    gb = np.arcsin(np.clip(dirs @ gal_n, -1, 1))
    # fbm noise in equirect (wrap-around via tiling blur)
    def fbm(oct_=6, base=8):
        acc = np.zeros((Hsky, Wsky), F32); amp = 1.0
        for o in range(oct_):
            n = rng.standard_normal((base * 2 ** o // 2 + 2, base * 2 ** o)).astype(F32)
            n3 = np.tile(n, (1, 3))   # periodic in longitude -> no seam behind the black hole
            acc += amp * cv2.resize(n3, (3 * Wsky, Hsky), interpolation=cv2.INTER_CUBIC)[:, Wsky:2 * Wsky]
            amp *= 0.55
        return acc
    n1, n2 = fbm(), fbm()
    band = np.exp(-(gb / 0.20) ** 2) * (0.55 + 0.45 * np.tanh(n1 * 0.9))
    dust = np.exp(-(gb / 0.06) ** 2) * clamp01(0.5 + 0.6 * n2)
    glow = band * (1 - 0.85 * dust)
    core_dir = normalize(np.array([0.9, 0.3, 0.0], F32))
    core_dir = normalize(core_dir - gal_n * (core_dir @ gal_n))
    core = np.exp(-((1 - dirs @ core_dir) / 0.35)) * band
    img += glow[..., None] * np.array([0.030, 0.028, 0.029], F32)
    img += core[..., None] * np.array([0.11, 0.085, 0.06], F32)
    neb = clamp01(fbm(5, 4) * 0.6 - 0.2) ** 2 * 0.012
    img += neb[..., None] * np.array([0.45, 0.55, 1.0], F32)
    # stars: uniform on the sphere, extra density in the band
    def add_stars(N, mag_scale, band_bias):
        z = rng.uniform(-1, 1, N); phi = rng.uniform(-np.pi, np.pi, N)
        if band_bias:
            # resample some stars near the band
            keep = rng.uniform(0, 1, N) < 0.5
            v = rng.standard_normal((N, 3)); v -= np.outer(v @ gal_n, gal_n); v /= np.linalg.norm(v, axis=1)[:, None]
            v += gal_n * rng.normal(0, 0.12, N)[:, None]; v /= np.linalg.norm(v, axis=1)[:, None]
            z = np.where(keep, v[:, 2], z); phi = np.where(keep, np.arctan2(v[:, 1], v[:, 0]), phi)
        la = np.arcsin(z)
        px = ((phi + np.pi) / (2 * np.pi) * Wsky).astype(int) % Wsky
        py = np.clip(((np.pi / 2 - la) / np.pi * Hsky).astype(int), 0, Hsky - 1)
        b = (rng.pareto(1.6, N) + 1) * mag_scale
        temp = rng.choice([0, 1, 2, 3, 4], N, p=[0.08, 0.17, 0.35, 0.28, 0.12])
        cols = np.array([[0.7, 0.8, 1.0], [0.85, 0.9, 1.0], [1.0, 0.97, 0.92], [1.0, 0.86, 0.68], [1.0, 0.72, 0.5]], F32)
        stars = np.zeros((Hsky, Wsky, 3), F32)
        np.add.at(stars, (py, px), cols[temp] * b[:, None])
        return stars
    s_small = add_stars(90000, 0.05, True)
    s_big = add_stars(2500, 0.6, False)
    s_big = cv2.GaussianBlur(s_big, (0, 0), 0.9) * 3.0
    img += s_small + s_big
    return img


def sky():
    path = f"{WORK}/sky.npy"
    if not hasattr(sky, "_c"):
        if os.path.exists(path):
            sky._c = np.load(path).astype(F32)
        else:
            os.makedirs(WORK, exist_ok=True)
            sky._c = _make_sky(); np.save(path, sky._c.astype(np.float16))
    return sky._c


def sample_sky(d, img=None, rot=None):
    """Sample equirect sky for direction array (...,3)."""
    img = sky() if img is None else img
    if rot is not None:
        d = d @ rot.T
    Hs, Ws = img.shape[:2]
    lon = np.arctan2(d[..., 1], d[..., 0]); lat = np.arcsin(np.clip(d[..., 2], -1, 1))
    mx = ((lon + np.pi) / (2 * np.pi) * Ws - 0.5).astype(F32)
    my = ((np.pi / 2 - lat) / np.pi * Hs - 0.5).astype(F32)
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], F32)


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], F32)


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], F32)


def star_bg(ctx, t, yaw=0.0, pitch=0.0, vfov=50, drift=0.004, gain=1.0):
    """Cheap pinhole view of the sky with slow drift (used behind non-raytraced scenes)."""
    f, r, u = look_at((0, 0, 0), (math.cos(yaw + drift * t) * math.cos(pitch), math.sin(yaw + drift * t) * math.cos(pitch), math.sin(pitch)))
    return sample_sky(camera_rays(ctx, f, r, u, vfov)) * gain


# ---------------------------------------------------------------- images
@functools.lru_cache(maxsize=32)
def load_image(name):
    im = cv2.imread(f"{ASSETS}/{name}", cv2.IMREAD_COLOR)[:, :, ::-1]
    im = (im.astype(F32) / 255.0) ** 2.2   # to linear
    return im


def plate(ctx, img, cx, cy, zoom, rot=0.0, out_w=None, out_h=None, flow=None):
    """Sample a still into the frame. (cx,cy) normalized focus in image, zoom = fraction of
    the image short side covered by the frame short side (smaller = closer). Supports an
    optional displacement field 'flow' (H,W,2) in output pixels for parallax/swirl."""
    W, H = (out_w or ctx.W), (out_h or ctx.H)
    ih, iw = img.shape[:2]
    # scale: how many image px per output px; ensure frame always fully covered
    cover = max(W / iw, H / ih)
    scale = 1.0 / (cover / zoom)
    xs = (np.arange(W, dtype=F32) - W / 2) * scale
    ys = (np.arange(H, dtype=F32) - H / 2) * scale
    X, Y = np.meshgrid(xs, ys)
    if rot:
        c, s = math.cos(rot), math.sin(rot)
        X, Y = c * X - s * Y, s * X + c * Y
    mx = X + cx * iw; my = Y + cy * ih
    if flow is not None:
        mx = mx + flow[..., 0] * scale; my = my + flow[..., 1] * scale
    return cv2.remap(img, mx.astype(F32), my.astype(F32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- text
@functools.lru_cache(maxsize=256)
def _text_img(text, px, weight, tracking, display):
    font = ImageFont.truetype(font_path(weight, display), px)
    # measure with tracking
    widths = [font.getlength(ch) for ch in text]
    total = int(sum(widths) + tracking * px * max(0, len(text) - 1)) + px
    asc, desc = font.getmetrics()
    im = Image.new("L", (total + 4, asc + desc + 8), 0)
    d = ImageDraw.Draw(im)
    x = px // 2
    for ch, w in zip(text, widths):
        d.text((x, 4), ch, font=font, fill=255)
        x += w + tracking * px
    a = np.asarray(im, F32) / 255.0
    cols = np.where(a.max(0) > 0)[0]
    if len(cols):
        a = a[:, max(0, cols[0] - 2): cols[-1] + 3]
    return a


def draw_text(frame, ctx, text, x, y, px, color=(0.92, 0.91, 0.88), alpha=1.0, weight="Regular",
              tracking=0.0, anchor="c", display=False, shadow=True, max_w=None):
    """x,y in pixels; anchor 'c' centre, 'l' left-centre, 'r' right-centre."""
    if alpha <= 0.003 or not text or NO_TEXT:
        return frame
    px = int(px)
    a = _text_img(text, px, weight, tracking, display)
    if max_w and a.shape[1] > max_w:
        px = int(px * max_w / a.shape[1]); a = _text_img(text, px, weight, tracking, display)
    h, w = a.shape
    x0 = int(x - (w / 2 if anchor == "c" else (0 if anchor == "l" else w)))
    y0 = int(y - h / 2)
    H, W = frame.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb:
        return frame
    sub = a[ya - y0: yb - y0, xa - x0: xb - x0][..., None] * alpha
    reg = frame[ya:yb, xa:xb]
    if shadow:
        sh = cv2.GaussianBlur(sub[..., 0], (0, 0), max(1.0, px / 14))[..., None]
        reg *= (1 - 0.55 * sh)
    col = np.asarray(color, F32)
    frame[ya:yb, xa:xb] = reg * (1 - sub) + col * sub
    return frame


def text_w(text, px, weight="Regular", tracking=0.0, display=False):
    return _text_img(text, int(px), weight, tracking, display).shape[1]


GOLD = (0.86, 0.68, 0.38)
WHITE = (0.93, 0.92, 0.89)


def title_card(frame, ctx, t, text, t0=0.9, t1=10.8, sub=None, y=None, px=None):
    """Main overlay title: soft white, tracked caps, gentle rise + fade."""
    if NO_TEXT:
        return frame
    a = fade_window(t, t0, t1, 0.9, 0.8)
    if a <= 0:
        return frame
    s = ctx.s
    px = px or (40 if not ctx.portrait else 46) * s
    rise = (1 - ease_out((t - t0) / 1.4)) * 14 * s
    if y is None:
        y = ctx.H * (0.845 if not ctx.portrait else 0.735)
    maxw = (ctx.safe[2] - ctx.safe[0])
    # long titles wrap onto two lines in portrait
    parts = [text]
    if text_w(text, px, "Light", 0.18) > maxw and "|" in text:
        parts = [p.strip() for p in text.split("|")]
    elif text_w(text, px, "Light", 0.18) > maxw and "  " in text:
        parts = [p.strip() for p in text.split("  ") if p.strip()]
    lh = px * 1.45
    for i, p in enumerate(parts):
        yy = y + rise + (i - (len(parts) - 1) / 2) * lh
        draw_text(frame, ctx, p, ctx.W / 2, yy, px, WHITE, a, "Light", 0.18, max_w=maxw)
    # thin gold rule
    ry = int(y + rise - (len(parts) / 2) * lh - px * 0.55)
    w = int(min(maxw * 0.5, 160 * s) * ease_out((t - t0) / 1.6))
    if w > 2:
        frame[ry:ry + max(1, int(2 * s)), ctx.W // 2 - w // 2: ctx.W // 2 + w // 2] = \
            frame[ry:ry + max(1, int(2 * s)), ctx.W // 2 - w // 2: ctx.W // 2 + w // 2] * (1 - a) + np.asarray(GOLD, F32) * a
    if sub:
        draw_text(frame, ctx, sub, ctx.W / 2, y + rise + (len(parts) / 2) * lh + px * 0.35, px * 0.42, (0.75, 0.74, 0.72), a * 0.9, "Regular", 0.12, max_w=maxw)
    return frame


def tag(frame, ctx, t, label, t0=0.5, t1=11.4):
    """Small category chip in the top-left safe area."""
    if not label or NO_TEXT:
        return frame
    a = fade_window(t, t0, t1, 0.7, 0.6) * 0.92
    s = ctx.s
    px = 17 * s if not ctx.portrait else 21 * s
    x = ctx.safe[0]; y = ctx.safe[1] + px
    col = {"OBSERVED SCIENCE": (0.55, 0.78, 0.95), "THEORETICAL PHYSICS": (0.86, 0.68, 0.38),
           "MOVIE RECONSTRUCTION": (0.80, 0.80, 0.80), "SPECULATIVE / FICTION": (0.85, 0.55, 0.50)}.get(label, WHITE)
    r = int(4 * s)
    cv2.circle(frame, (int(x + r), int(y)), r, tuple(float(c * a) for c in col), -1, cv2.LINE_AA) if a > 0.01 else None
    draw_text(frame, ctx, label, x + 3 * r, y, px, col, a, "Medium", 0.16, anchor="l")
    return frame


def note_text(frame, ctx, t, text, t0, t1, y=None, px=None, color=(0.78, 0.77, 0.74), anchor="c", x=None):
    a = fade_window(t, t0, t1, 0.6, 0.5)
    px = px or (22 if not ctx.portrait else 26) * ctx.s
    y = y if y is not None else ctx.safe[3] - px
    x = x if x is not None else ctx.W / 2
    return draw_text(frame, ctx, text, x, y, px, color, a, "Regular", 0.06, anchor=anchor,
                     max_w=ctx.safe[2] - ctx.safe[0])


# ---------------------------------------------------------------- drawing helpers (anti-aliased on float images)
def polyline(frame, pts, color, width, alpha=1.0, glow=0.0, closed=False):
    """Draw AA polyline onto a float frame via an 8-bit mask (with optional glow)."""
    if alpha <= 0.003 or len(pts) < 2:
        return frame
    H, W = frame.shape[:2]
    mask = np.zeros((H, W), np.uint8)
    p = np.round(np.asarray(pts) * 16).astype(np.int32).reshape(-1, 1, 2)
    cv2.polylines(mask, [p], closed, 255, max(1, int(round(width))), cv2.LINE_AA, shift=4)
    m = mask.astype(F32) / 255.0 * alpha
    col = np.asarray(color, F32)
    if glow > 0:
        g = cv2.GaussianBlur(m, (0, 0), glow) * 1.4
        frame += g[..., None] * col * 0.6
    frame[:] = frame * (1 - m[..., None]) + col * m[..., None]
    return frame


def lines_batch(frame, segs, color, width, alpha=1.0, glow=0.0, add=False):
    """Many polylines in one mask. segs: list of (N,2) arrays."""
    if alpha <= 0.003 or not segs:
        return frame
    H, W = frame.shape[:2]
    mask = np.zeros((H, W), np.uint8)
    ps = [np.round(np.asarray(s) * 16).astype(np.int32).reshape(-1, 1, 2) for s in segs if len(s) > 1]
    cv2.polylines(mask, ps, False, 255, max(1, int(round(width))), cv2.LINE_AA, shift=4)
    m = mask.astype(F32) / 255.0 * alpha
    col = np.asarray(color, F32)
    if glow > 0:
        frame += cv2.GaussianBlur(m, (0, 0), glow)[..., None] * col * 0.9
    if add:
        frame += m[..., None] * col
    else:
        frame[:] = frame * (1 - m[..., None]) + col * m[..., None]
    return frame


def disc(frame, cx, cy, r, color, alpha=1.0, soft=1.0):
    H, W = frame.shape[:2]
    x0, x1 = int(max(0, cx - r - 3 * soft - 2)), int(min(W, cx + r + 3 * soft + 2))
    y0, y1 = int(max(0, cy - r - 3 * soft - 2)), int(min(H, cy + r + 3 * soft + 2))
    if x0 >= x1 or y0 >= y1:
        return frame
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(F32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    m = clamp01((r - d) / max(soft, 1e-3) + 0.5)[..., None] * alpha
    frame[y0:y1, x0:x1] = frame[y0:y1, x0:x1] * (1 - m) + np.asarray(color, F32) * m
    return frame


def glow_point(frame, cx, cy, radius, color, intensity=1.0):
    H, W = frame.shape[:2]
    R = int(radius * 4) + 2
    x0, x1, y0, y1 = max(0, int(cx) - R), min(W, int(cx) + R), max(0, int(cy) - R), min(H, int(cy) + R)
    if x0 >= x1 or y0 >= y1:
        return frame
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(F32)
    d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (radius ** 2)
    frame[y0:y1, x0:x1] += (np.exp(-d2) + 0.08 / (1 + d2 * 4))[..., None] * np.asarray(color, F32) * intensity
    return frame


# ---------------------------------------------------------------- post
def bloom(img, strength=0.35, threshold=0.75, radii=(4, 12, 32)):
    H, W = img.shape[:2]
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    br = np.maximum(small - threshold, 0)
    acc = np.zeros_like(br)
    for r in radii:
        acc += cv2.GaussianBlur(br, (0, 0), r / 4)
    return img + cv2.resize(acc, (W, H), interpolation=cv2.INTER_LINEAR) * (strength / len(radii))


def tonemap(x):
    # ACES fitted (Narkowicz) — soft highlight roll-off
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    x = np.maximum(x, 0)
    return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)


GRADES = {
    "space": dict(lift=(0.0, 0.002, 0.006), gain=(0.97, 1.0, 1.04), sat=0.92),
    "hole": dict(lift=(0.002, 0.001, 0.0), gain=(1.04, 1.0, 0.93), sat=1.0),
    "earth": dict(lift=(0.01, 0.008, 0.004), gain=(1.05, 0.98, 0.86), sat=0.72),
    "archive": dict(lift=(0.012, 0.011, 0.01), gain=(1.0, 0.98, 0.93), sat=0.0),
    "tess": dict(lift=(0.002, 0.002, 0.004), gain=(1.03, 1.0, 0.95), sat=0.95),
    "neutral": dict(lift=(0, 0, 0), gain=(1, 1, 1), sat=1.0),
}


@functools.lru_cache(maxsize=4)
def _vignette(W, H):
    X, Y = _pix_grid(W, H)
    r2 = (X / (W / H)) ** 2 * 0.6 + Y ** 2 * 0.55 if W > H else X ** 2 * 0.55 + (Y * W / H) ** 2 * 0.6
    return (1 - 0.32 * smooth(r2 * 0.9)).astype(F32)[..., None]


@functools.lru_cache(maxsize=4)
def _grain_bank(W, H, n=8):
    rng = np.random.default_rng(3)
    bank = []
    for _ in range(n):
        g = rng.standard_normal((H // 2 + 1, W // 2 + 1)).astype(F32)
        g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 0.6), (W, H), interpolation=cv2.INTER_LINEAR)
        bank.append(g[..., None])
    return bank


def finish(img, ctx, frame_idx, grade="space", exposure=1.0, bloom_amt=0.35, grain=0.022, vignette=True, as_float=True):
    """Linear HDR float -> display RGB (float 0..1 by default, else uint8)."""
    img = img * exposure
    if bloom_amt > 0:
        img = bloom(img, bloom_amt)
    g = GRADES.get(grade, GRADES["neutral"])
    img = tonemap(img)
    lum = (img @ np.array([0.2126, 0.7152, 0.0722], F32))[..., None]
    img = lum + (img - lum) * g["sat"]
    img = np.asarray(g["lift"], F32) + img * (np.asarray(g["gain"], F32) - np.asarray(g["lift"], F32))
    if vignette:
        img = img * _vignette(ctx.W, ctx.H)
    img = np.clip(img, 0, 1) ** (1 / 2.2)
    if grain:
        gb = _grain_bank(ctx.W, ctx.H)[frame_idx % 8]
        img = img + gb * grain * (0.35 + 0.65 * (1 - img)) * img ** 0.5
    img = np.clip(img, 0, 1).astype(F32)
    return img if as_float else (img * 255 + 0.5).astype(np.uint8)


def to_linear_u8(u8):
    return (u8.astype(F32) / 255.0) ** 2.2
