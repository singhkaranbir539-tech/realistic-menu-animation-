"""Animate the user-supplied stills: foreground/background separation (GrabCut),
depth parallax, accretion swirl (two-phase flow), inpainting of wrong labels,
volumetric dust/particles. Every still shot carries >= 3 independent motion layers:
camera move, foreground parallax, flow/particles/light."""
import os, math, functools
import numpy as np, cv2
from .core import F32, ASSETS, WORK, plate, load_image, smooth, clamp01, lerp, ease_io

# GrabCut init rectangles (x0, y0, x1, y1) in source pixels for the foreground subject
FG_RECTS = {
    "astronaut_falling.png": (0, 140, 930, 941),
    "tesseract_bedrooms.png": (10, 360, 820, 941),
    "astronaut_reaching_dishes.png": (60, 260, 780, 941),
    "ringship_blackhole.png": (250, 400, 640, 780),
    "millers_planet_clean.png": (480, 420, 590, 680),
    "astronaut_spacetime_grid.png": (0, 580, 350, 941),
}

# regions with wrong / cluttering embedded text -> inpainted (x0,y0,x1,y1)
INPAINT = {
    "millers_planet_labeled.png": [(735, 35, 1045, 130), (690, 400, 1045, 505), (640, 470, 815, 520)],
}


@functools.lru_cache(maxsize=8)
def cleaned(name):
    """Return linear float image; inpaint known label regions (result cached on disk)."""
    if name == "millers_planet_clean.png":
        out = f"{WORK}/millers_planet_clean.png"
        if not os.path.exists(out):
            im = cv2.imread(f"{ASSETS}/millers_planet_labeled.png")
            mask = np.zeros(im.shape[:2], np.uint8)
            for x0, y0, x1, y1 in INPAINT["millers_planet_labeled.png"]:
                mask[y0:y1, x0:x1] = 255
            im = cv2.inpaint(im, mask, 9, cv2.INPAINT_TELEA)
            # re-texture the inpainted patches with nearby detail so they don't look smeared
            noise = cv2.GaussianBlur(np.random.default_rng(1).standard_normal(im.shape[:2]).astype(F32), (0, 0), 1.2)
            m = cv2.GaussianBlur(mask.astype(F32) / 255, (0, 0), 6)[..., None]
            im = np.clip(im.astype(F32) + m * noise[..., None] * 10, 0, 255).astype(np.uint8)
            cv2.imwrite(out, im)
        im = cv2.imread(out)[:, :, ::-1]
        return (im.astype(F32) / 255.0) ** 2.2
    return load_image(name)


@functools.lru_cache(maxsize=8)
def fg_mask(name):
    path = f"{WORK}/mask_{name}.npy"
    if os.path.exists(path):
        return np.load(path)
    src = f"{WORK}/{name}" if name == "millers_planet_clean.png" else f"{ASSETS}/{name}"
    cleaned(name)
    im = cv2.imread(src)
    mask = np.zeros(im.shape[:2], np.uint8)
    bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    x0, y0, x1, y1 = FG_RECTS[name]
    cv2.grabCut(im, mask, (x0, y0, x1 - x0, y1 - y0), bgd, fgd, 4, cv2.GC_INIT_WITH_RECT)
    m = np.where((mask == 1) | (mask == 3), 1.0, 0.0).astype(F32)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), 6)
    np.save(path, m)
    return m


def swirl_flow(H, W, cx, cy, t, omega=0.08, r0=300.0, period=3.0, squash=1.0, falloff=1.4):
    """Two-phase angular flow around (cx,cy) in output px. Returns two flows + weights
    for seamless perpetual motion (classic flow-map technique)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    dx = xx - cx; dy = (yy - cy) / squash
    r = np.sqrt(dx * dx + dy * dy) + 1e-3
    w_r = (r0 / np.maximum(r, r0 * 0.55)) ** falloff * smooth(r / (r0 * 0.5))   # strongest near ring
    flows, weights = [], []
    for ph in (0.0, 0.5):
        tau = ((t / period + ph) % 1.0)
        ang = omega * w_r * (tau - 0.5) * period
        c, s = np.cos(ang), np.sin(ang)
        fx = (c * dx - s * dy) - dx
        fy = ((s * dx + c * dy) - dy) * squash
        flows.append(np.stack([fx, fy], -1))
        weights.append(1 - abs(2 * tau - 1))
    return flows, weights


def still(ctx, t, name, cx, cy, zoom, rot=0.0, parallax=(0.0, 0.0), swirl=None, extra_flow=None):
    """Sample a still with camera params and layered motion.
    parallax: output-px shift applied to the foreground subject only.
    swirl: dict(cx,cy in *image normalized* coords, omega, r0 (frac of short side), period, squash)."""
    img = cleaned(name)
    H, W = ctx.H, ctx.W
    flow = None
    if parallax != (0.0, 0.0) and name in FG_RECTS:
        m = plate(ctx, fg_mask(name)[..., None], cx, cy, zoom)
        if m.ndim == 3:
            m = m[..., 0]
        flow = np.stack([-m * parallax[0], -m * parallax[1]], -1).astype(F32)
    if extra_flow is not None:
        flow = extra_flow if flow is None else flow + extra_flow
    if swirl:
        ih, iw = img.shape[:2]
        cover = max(W / iw, H / ih); scale = cover / zoom          # output px per image px
        scx = W / 2 + (swirl["cx"] * iw - cx * iw) * scale
        scy = H / 2 + (swirl["cy"] * ih - cy * ih) * scale
        flows, ws = swirl_flow(H, W, scx, scy, t, swirl.get("omega", 0.08), swirl.get("r0", 0.3) * min(W, H),
                               swirl.get("period", 3.0), swirl.get("squash", 1.0))
        out = 0
        for fl, w in zip(flows, ws):
            out = out + w * plate(ctx, img, cx, cy, zoom, rot, flow=fl if flow is None else fl + flow)
        return out
    return plate(ctx, img, cx, cy, zoom, rot, flow=flow)


def key(t, keys):
    """Piecewise eased interpolation of tuples: keys = [(time, (a,b,c...)), ...]"""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease_io((t - t0) / (t1 - t0))
            return tuple(lerp(a, b, u) for a, b in zip(v0, v1))
    return keys[-1][1]


def dust(img, ctx, t, n=260, seed=1, color=(1.0, 0.85, 0.6), size=1.6, speed=(6, -3), depth_spread=3.0,
         intensity=0.6, swirl=0.0):
    """Floating motes with depth-dependent size/speed (parallax) and twinkle."""
    rng = np.random.default_rng(seed)
    H, W = ctx.H, ctx.W
    z = rng.uniform(1.0, depth_spread, n)
    x0 = rng.uniform(0, W, n); y0 = rng.uniform(0, H, n)
    ph = rng.uniform(0, 2 * np.pi, n)
    x = (x0 + speed[0] * t * ctx.s * 4 / z + 6 * np.sin(0.4 * t + ph) * ctx.s) % W
    y = (y0 + speed[1] * t * ctx.s * 4 / z + 5 * np.cos(0.33 * t + ph * 1.3) * ctx.s) % H
    b = intensity * (0.5 + 0.5 * np.sin(1.7 * t + ph * 3)) / z
    buf = np.zeros((H, W), F32)
    xi, yi = np.clip(x.astype(int), 0, W - 1), np.clip(y.astype(int), 0, H - 1)
    np.add.at(buf, (yi, xi), b)
    buf = cv2.GaussianBlur(buf, (0, 0), size * ctx.s) * (size * ctx.s) ** 2 * 6
    img += buf[..., None] * np.asarray(color, F32)
    return img


def fog(ctx, t, seed=3, scale=0.35, speed=(0.02, 0.0), contrast=1.0):
    """Animated fbm fog layer (H,W) in 0..1 (cheap: low-res noise, upscaled, scrolled)."""
    rng = np.random.default_rng(seed)
    H, W = ctx.H, ctx.W
    if not hasattr(fog, "_c"):
        fog._c = {}
    k = (seed,)
    if k not in fog._c:
        acc = np.zeros((256, 256), F32); amp = 1.0
        for o in range(5):
            n = rng.standard_normal((4 * 2 ** o, 4 * 2 ** o)).astype(F32)
            n = np.tile(n, (2, 2))
            sz = 512
            up = cv2.resize(n, (sz, sz), interpolation=cv2.INTER_CUBIC)[128:384, 128:384]
            acc += amp * up; amp *= 0.55
        fog._c[k] = (acc - acc.min()) / (acc.max() - acc.min())
    tex = fog._c[k]
    ox, oy = (t * speed[0]) % 1.0, (t * speed[1]) % 1.0
    xs = ((np.arange(W, dtype=F32) / (W * scale) * 0.5 + ox) % 1.0) * 255
    ys = ((np.arange(H, dtype=F32) / (H * scale) * 0.5 * H / W + oy) % 1.0) * 255
    X, Y = np.meshgrid(xs, ys)
    f = cv2.remap(tex, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    return np.clip((f - 0.5) * contrast + 0.5, 0, 1)
