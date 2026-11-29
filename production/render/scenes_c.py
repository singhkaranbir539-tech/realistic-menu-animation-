"""Scenes 15-20 and the shared wristwatch renderer."""
import math, functools
import numpy as np, cv2
from .core import (F32, finish, title_card, tag, note_text, draw_text, smooth, ease_io, ease_out, ease_in, lerp, clamp01,
                   fade_window, star_bg, sample_sky, rot_z, rot_x, polyline, lines_batch, glow_point, disc, GOLD, WHITE,
                   camera_rays, look_at, normalize, plate, load_image)
from .blackhole import render_bh
from .stills import still, dust, fog, fg_mask
from .geo import Cam, orbit_eye, draw3d, well_grid, cube_edges, tesseract_lines, shaded_sphere
from .scenes_a import overlays, xfade

PX = lambda ctx, a=18, b=22: (a if not ctx.portrait else b) * ctx.s


# ============================================================ 15  inside the horizon
def s15(ctx, t, fi):
    W, H = ctx.W, ctx.H
    u = clamp01(t / 12)
    cx, cy, z = (lerp(0.52, 0.62, u), lerp(0.48, 0.42, u), lerp(0.90, 0.55, ease_in(u))) if not ctx.portrait else \
        (lerp(0.50, 0.62, u), 0.45, lerp(0.92, 0.6, ease_in(u)))
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    # optical distortion grows during the descent (radial pinch toward the shadow)
    sx, sy = W * (0.68 if not ctx.portrait else 0.6), H * 0.42
    dx, dy = xx - sx, yy - sy
    r = np.sqrt(dx * dx + dy * dy) + 1
    k = 0.12 * smooth(t / 8) * H
    pinch = k * np.exp(-r / (H * 0.5))
    flow = np.stack([-dx / r * pinch, -dy / r * pinch], -1).astype(F32)
    img = still(ctx, t, "astronaut_falling.png", cx, cy, z, parallax=(lerp(0, 30, u) * ctx.s, lerp(0, -12, u) * ctx.s),
                swirl=dict(cx=0.78, cy=0.42, omega=0.16, r0=0.35, period=2.2, squash=0.8), extra_flow=flow)
    img *= lerp(1.0, 0.45, smooth((t - 5) / 6))
    img = dust(img, ctx, t, 220, seed=51, color=(1, 0.8, 0.55), intensity=0.4, speed=(-14, 6))
    out = finish(img, ctx, fi, "hole", bloom_amt=0.3)
    # light-cone diagram: cones tip toward the singularity as r decreases (schematic, Eddington-Finkelstein)
    a = fade_window(t, 3.0, 11.6, 0.8, 0.6)
    if a > 0:
        if ctx.portrait:
            ox, oy, w, h = W * 0.12, H * 0.60, W * 0.76, H * 0.14
        else:
            ox, oy, w, h = W * 0.06, H * 0.56, W * 0.34, H * 0.24
        x0p, y0p, x1p, y1p = int(ox - 16 * ctx.s), int(oy - h * 0.25), int(ox + w + 16 * ctx.s), int(oy + h * 1.35)
        out[y0p:y1p, x0p:x1p] *= (1 - 0.6 * a)
        hx = ox + w * 0.30
        lines_batch(out, [np.array([[ox, oy + h], [ox + w, oy + h]])], (0.7, 0.7, 0.7), 1.2 * ctx.s, a)
        lines_batch(out, [np.array([[hx, oy - h * 0.1], [hx, oy + h]])], (0.55, 0.8, 1.0), 1.6 * ctx.s, a)
        lines_batch(out, [np.array([[ox + 2, oy - h * 0.1], [ox + 2, oy + h]])], (0.9, 0.4, 0.3), 2.0 * ctx.s, a)
        px = PX(ctx, 15, 19)
        for q in (0.12, 0.30, 0.50, 0.70, 0.90):
            x = ox + w * q; yb = oy + h * 0.92
            tilt = clamp01((0.62 - q) / 0.62) * 0.95          # outside: upright; at horizon: one edge vertical; inside: both inward
            L = h * 0.62
            aL = math.pi / 4 + tilt * math.pi / 4; aR = math.pi / 4 - tilt * math.pi / 4
            pl = (x - math.sin(aL) * L, yb - math.cos(aL) * L); pr = (x + math.sin(aR) * L, yb - math.cos(aR) * L)
            tri = np.array([[x, yb], pl, pr], F32)
            m = np.zeros(out.shape[:2], np.uint8)
            cv2.fillPoly(m, [np.round(tri * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
            mm = m.astype(F32)[..., None] / 255 * 0.35 * a
            out[:] = out * (1 - mm) + np.array([1.0, 0.8, 0.5], F32) * mm
            lines_batch(out, [np.array([pl, (x, yb), pr])], (1.0, 0.82, 0.55), 1.6 * ctx.s, a)
        draw_text(out, ctx, "horizon", hx, oy - h * 0.18, px, (0.55, 0.8, 1.0), a)
        draw_text(out, ctx, "centre", ox + 2, oy - h * 0.18, px, (0.95, 0.5, 0.4), a)
        draw_text(out, ctx, "inside the horizon every future path leads inward", ox + w / 2, oy + h + px * 1.3, px, (0.85, 0.85, 0.85), a,
                  max_w=w * 1.05)
        # tidal stretching of a test object (non-graphic)
        tx, ty = (ox + w * 0.86, oy - h * 0.62) if not ctx.portrait else (W * 0.80, H * 0.53)
        st = 1 + 1.6 * smooth((t - 5) / 5)
        cv2.ellipse(out, (int(tx * 16), int(ty * 16)), (int(9 * ctx.s / math.sqrt(st) * 16), int(9 * ctx.s * st * 16)), 0, 0, 360,
                    (0.9 * a, 0.9 * a, 0.95 * a), -1, cv2.LINE_AA, shift=4)
        draw_text(out, ctx, "tidal stretch (test object)", tx, ty + 9 * ctx.s * st + px, px * 0.9, (0.8, 0.8, 0.8), a)
    note_text(out, ctx, t, "Classical general relativity: nothing escapes from inside the horizon", 1.0, 6.0, px=PX(ctx, 17, 20),
              y=ctx.H * (0.93 if not ctx.portrait else 0.785), color=(0.75, 0.75, 0.75))
    return overlays(out, ctx, t, 15, title_t=(6.2, 11.6))


# ============================================================ 16  tesseract (infinite recursive zoom)
VP = (152 / 1672, 278 / 941)   # corridor vanishing point in the still
VP = (VP[0], 0.55 - (0.55 - 0.5) * (0.6 - VP[0]) / (0.6 - 0.5))  # tiny y-adjust so x and y share one exponent


def s16(ctx, t, fi):
    W, H = ctx.W, ctx.H
    img_src = load_image("tesseract_bedrooms.png")
    ih, iw = img_src.shape[:2]
    # exponential zoom toward the vanishing point with a Droste copy of the image nested there
    S = 0.12           # nested copy scale
    period = 7.5
    ph = (t / period)
    z = S ** (ph % 1.0)  # 1 -> S
    loop = int(ph)
    # c(z) = VP + (C - VP) z^p with C, p chosen so that the camera at z = S equals the camera at z = 1 expressed
    # in the nested copy's coordinates -> the zoom loops seamlessly forever
    C = (0.6, 0.55)
    p_ = 1 + math.log((C[0] - 0.5) / (C[0] - VP[0])) / math.log(S)
    cx = VP[0] + (C[0] - VP[0]) * z ** p_
    cy = VP[1] + (C[1] - VP[1]) * z ** p_
    base_zoom = 0.98 if not ctx.portrait else 0.9
    par = (8 + 30 * (1 - z)) * ctx.s
    def layer(zz, cxx, cyy, with_par):
        return still(ctx, t, "tesseract_bedrooms.png", cxx, cyy, zz, parallax=(par, 0) if with_par else (0.0, 0.0))
    outer = layer(base_zoom * z, cx, cy, True)
    # nested copy: same camera expressed in the nested image's coordinates
    nz = base_zoom * z / S
    ncx = 0.5 + (cx - VP[0]) / S
    ncy = 0.5 + (cy - VP[1]) / S
    inner = layer(nz, ncx, ncy, False)
    # soft mask around the vanishing point in output space
    cover = max(W / iw, H / ih); scale = cover / (base_zoom * z)
    vx = W / 2 + (VP[0] - cx) * iw * scale; vy = H / 2 + (VP[1] - cy) * ih * scale
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    rad = S * min(iw, ih) * scale * 0.42
    m = clamp01(1 - (np.sqrt((xx - vx) ** 2 + (yy - vy) ** 2) - rad * 0.55) / (rad * 0.45))[..., None]
    img = outer * (1 - m) + inner * m
    # light beams streaming past (forward motion) radiating from the vanishing point
    rng = np.random.default_rng(61)
    n = 70
    ang = rng.uniform(0, 2 * np.pi, n); spd = rng.uniform(0.5, 1.4, n); off = rng.uniform(0, 1, n)
    q = (off + t * 0.22 * spd) % 1.0
    r0 = (q ** 2.2) * H * 1.3; r1 = r0 + (q ** 2) * H * 0.18 + 2
    segs = [np.array([[vx + math.cos(a) * a0, vy + math.sin(a) * a0], [vx + math.cos(a) * a1, vy + math.sin(a) * a1]])
            for a, a0, a1 in zip(ang, r0, r1)]
    beams = np.zeros_like(img)
    lines_batch(beams, segs, (1.0, 0.85, 0.65), 1.2 * ctx.s, 0.5, glow=2 * ctx.s, add=True)
    img = img + beams
    img = dust(img, ctx, t, 260, seed=63, color=(1, 0.85, 0.6), intensity=0.45, speed=(-4, -2))
    out = finish(img, ctx, fi, "tess", bloom_amt=0.4, exposure=1.05)
    note_text(out, ctx, t, "In the film, Murph's bedroom repeats across time — one room, many moments", 2.0, 8.0,
              px=PX(ctx, 17, 20), y=ctx.H * (0.93 if not ctx.portrait else 0.785))
    return overlays(out, ctx, t, 16)


# ============================================================ 17  4D vs 5D
def s17(ctx, t, fi):
    W, H = ctx.W, ctx.H
    img = star_bg(ctx, t, yaw=2.0, pitch=-0.3, vfov=55) * 0.35
    gold, blue, pale = (0.98, 0.76, 0.42), (0.55, 0.78, 1.0), (0.85, 0.85, 0.9)
    split = 1 - smooth((t - 6.4) / 1.2)
    px = PX(ctx, 17, 21)
    labels = []
    if split > 0:
        # three panels: cube | spacetime worldline | tesseract projection
        if not ctx.portrait:
            centers = [(W * 0.2, H * 0.47), (W * 0.5, H * 0.47), (W * 0.8, H * 0.47)]
            sz = H * 0.16
        else:
            centers = [(W * 0.5, H * 0.24), (W * 0.5, H * 0.44), (W * 0.5, H * 0.64)]
            sz = W * 0.17
        def project_simple(P, c, s, rot):
            R = rot_x(0.5) @ rot_z(rot)
            Q = P @ R.T
            k = 4.0 / (4.0 + Q[:, 1])
            return np.stack([c[0] + Q[:, 0] * k * s, c[1] - Q[:, 2] * k * s], -1)
        rot = 0.35 * t
        segs = [project_simple(e, centers[0], sz, rot) for e in cube_edges(1.6)]
        lines_batch(img, segs, gold, 1.8 * ctx.s, split, glow=2.5 * ctx.s, add=True)
        # worldline: x-t diagram
        c = centers[1]
        ax = [np.array([[c[0] - sz, c[1] + sz], [c[0] + sz, c[1] + sz]]), np.array([[c[0] - sz, c[1] + sz], [c[0] - sz, c[1] - sz * 1.1]])]
        lines_batch(img, ax, pale, 1.2 * ctx.s, split * 0.7)
        tt = np.linspace(0, 1, 60)
        wl = np.stack([c[0] - sz + sz * (0.6 + 0.5 * np.sin(tt * 4 + 0.3 * t) * tt), c[1] + sz - tt * 2 * sz], -1)
        lines_batch(img, [wl], blue, 2.0 * ctx.s, split, glow=3 * ctx.s, add=True)
        cone = [np.array([[c[0] - sz * 0.3, c[1] - sz * 0.3], [c[0], c[1]], [c[0] + sz * 0.3, c[1] - sz * 0.3]])]
        lines_batch(img, cone, (0.8, 0.8, 0.5), 1.0 * ctx.s, split * 0.6)
        # tesseract
        lines, kk = tesseract_lines(0.5 * t, 0.3 * t, 0.0, size=1.5, w_dist=3.0)
        segs = [project_simple(l, centers[2], sz * 0.75, 0.2 * t) for l in lines]
        lines_batch(img, segs, (0.85, 0.7, 1.0), 1.5 * ctx.s, split, glow=2.5 * ctx.s, add=True)
        labels = [("3D CUBE", centers[0]), ("4D SPACETIME (3 space + time)", centers[1]), ("TESSERACT (4 space dimensions)", centers[2])]
    k2 = smooth((t - 6.4) / 1.4)
    if k2 > 0:
        # speculative: our 4D spacetime as a sheet ('brane') in a higher-dimensional bulk
        cam = Cam(ctx, orbit_eye(lerp(14, 11, k2), 0.7 + 0.06 * t, math.radians(26)), (0, 0, 0), vfov=46)
        Ls = 5
        for i, zoff in enumerate((-2.6, 0.0, 2.6)):
            s = np.linspace(-Ls, Ls, 40, dtype=F32)
            sheet = []
            for v in np.linspace(-Ls, Ls, 11, dtype=F32):
                ripple = 0.25 * np.sin(s * 0.8 + t * 0.9 + i) * (i == 1)
                sheet.append(np.stack([s, np.full_like(s, v), np.full_like(s, zoff) + ripple], -1))
                sheet.append(np.stack([np.full_like(s, v), s, np.full_like(s, zoff) + ripple], -1))
            draw3d(img, cam, sheet, gold if i == 1 else blue, 1.1 * ctx.s, k2 * (0.85 if i == 1 else 0.35), glow=2 * ctx.s, add=True)
        lines, _ = tesseract_lines(0.5 * t, 0.3 * t, 0.2 * t, size=1.7)
        draw3d(img, cam, [l + np.array([0, 0, 0.0], F32) for l in lines], (0.85, 0.7, 1.0), 1.4 * ctx.s, k2 * 0.9, glow=2.5 * ctx.s, add=True)
        axis = np.linspace(np.array([Ls + 0.8, -Ls, -3.4]), np.array([Ls + 0.8, -Ls, 3.4]), 10)
        draw3d(img, cam, [axis], pale, 1.2 * ctx.s, k2 * 0.7)
        lab, _ = cam.project(np.array([[Ls + 0.8, -Ls, 3.9]], F32))
    out = finish(img, ctx, fi, "space", bloom_amt=0.4)
    for text, c in labels:
        draw_text(out, ctx, text, c[0], c[1] + (H * 0.16 if not ctx.portrait else W * 0.2) * 1.15, px, (0.85, 0.85, 0.85), split * fade_window(t, 0.5, 12.2), "Medium", 0.08)
    if k2 > 0:
        draw_text(out, ctx, "EXTRA DIMENSION? (speculative)", lab[0, 0], lab[0, 1], px, (0.85, 0.85, 0.9), k2 * fade_window(t, 7.0, 12.2), "Medium", 0.1)
        note_text(out, ctx, t, "Some theories place our spacetime inside a higher-dimensional 'bulk' — unconfirmed", 7.6, 11.6,
                  px=PX(ctx, 17, 20), y=ctx.H * (0.93 if not ctx.portrait else 0.785))
    return overlays(out, ctx, t, 17, title_t=(1.0, 6.4))


# ============================================================ 18  the watch
def watch_closeup(ctx, t, fi, warm=True, morse=True, dial_scale=1.0):
    """Macro wristwatch: brushed-steel case, domed crystal highlight, bokeh background. Returns display image."""
    W, H = ctx.W, ctx.H
    # bokeh background from the warm bedroom region of the tesseract still, heavily defocused
    bg = plate(ctx, load_image("tesseract_bedrooms.png"), 0.70, 0.50, 0.45 + 0.02 * math.sin(t * 0.3))
    bg = cv2.GaussianBlur(cv2.resize(bg, (W // 4, H // 4)), (0, 0), 6)
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LINEAR) * (0.55 if warm else 0.35)
    img = bg.copy()
    cx, cy = W * 0.5 + 6 * ctx.s * math.sin(t * 0.4), H * (0.47 if not ctx.portrait else 0.45)
    R = min(W, H) * 0.26 * dial_scale
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    dx, dy = xx - cx, yy - cy
    r = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    # leather strap with stitching, tapering away from the case
    sw = R * (0.58 - 0.04 * np.clip((np.abs(dy) - R) / R, 0, 2))
    strap = (np.abs(dx) < sw) & (np.abs(dy) > R * 0.95)
    leather = np.array([0.075, 0.045, 0.028], F32) * (0.75 + 0.25 * np.sin(dy * 0.03 + dx * 0.01)[..., None])
    stitch = strap & (np.abs(np.abs(dx) - sw * 0.85) < 1.2 * ctx.s) & (np.sin(dy * 0.35 / ctx.s) > 0.2)
    img = np.where(strap[..., None], leather, img)
    img = np.where(stitch[..., None], np.array([0.35, 0.30, 0.22], F32), img)
    # lugs + crown
    for sy in (-1, 1):
        for sx in (-1, 1):
            lug = (np.abs(dx - sx * R * 0.48) < R * 0.10) & (np.abs(dy - sy * R * 1.05) < R * 0.17)
            img = np.where(lug[..., None], np.array([0.5, 0.49, 0.47], F32) * (0.6 + 0.4 * (dx * -0.5 + dy * -0.5 > 0))[..., None], img)
    crown = (np.abs(dx - R * 1.22) < R * 0.07) & (np.abs(dy) < R * 0.11)
    img = np.where(crown[..., None], np.array([0.55, 0.53, 0.5], F32) * (0.7 + 0.3 * np.sin(dy * 1.5 / ctx.s))[..., None], img)
    # case and bevelled bezel (brushed steel)
    case = (r < R * 1.17) & (r >= R * 1.0)
    brushed = 0.30 + 0.30 * np.cos(ang * 2 - 0.6) + 0.04 * np.sin(r * 1.7) + 0.25 * np.exp(-((r - R * 1.09) / (R * 0.03)) ** 2)
    img = np.where(case[..., None], np.array([0.62, 0.61, 0.60], F32) * brushed[..., None], img)
    # dial: deep blue-black sunburst
    dial = r < R
    sun = 0.75 + 0.25 * np.cos(ang * 2 + 0.8) ** 2
    dial_col = np.array([0.020, 0.026, 0.040], F32) * sun[..., None] * 2.0
    img = np.where(dial[..., None], dial_col, img)
    # ring shadow inside the case
    img *= (1 - 0.45 * np.exp(-((r - R) / (R * 0.03)) ** 2))[..., None] * 1.0
    ticks = []
    for i in range(60):
        a = i / 60 * 2 * np.pi
        l = 0.12 if i % 5 == 0 else 0.04
        ticks.append(np.array([[cx + R * 0.92 * math.sin(a), cy - R * 0.92 * math.cos(a)], [cx + R * (0.92 - l) * math.sin(a), cy - R * (0.92 - l) * math.cos(a)]]))
    lines_batch(img, ticks, (0.85, 0.83, 0.78), 3.0 * ctx.s, 0.95)
    # hands; second hand twitches in an irregular coded rhythm when 'morse'
    if morse:
        pattern = [0.25, 0.25, 0.75, 0.25, 0.75, 0.75, 0.25, 0.25, 0.25]
        cyc = sum(pattern) + 1.0
        tm = t % cyc
        acc = 0; tw = 0.0
        for i, p in enumerate(pattern):
            if acc <= tm < acc + p:
                tw = 1.0 if i % 2 == 0 else 0.0
            acc += p
        sec = math.floor(t) + 0.15 * tw
    else:
        sec = math.floor(t) + smooth((t % 1) / 0.12)
    for a_, L, w_, col in (((10.2 + t / 3600) / 12 * 2 * np.pi, 0.5, 7.0, (0.86, 0.84, 0.8)),
                           ((8.5 + t / 60) / 60 * 2 * np.pi, 0.80, 4.5, (0.86, 0.84, 0.8)),
                           (sec / 60 * 2 * np.pi, 0.88, 1.8, (0.95, 0.45, 0.15))):
        polyline(img, [(cx - R * 0.12 * math.sin(a_), cy + R * 0.12 * math.cos(a_)), (cx + R * L * math.sin(a_), cy - R * L * math.cos(a_))], col, w_ * ctx.s, 1.0)
    disc(img, cx, cy, 6 * ctx.s, (0.7, 0.68, 0.65))
    # crystal highlight
    hl = np.exp(-(((xx - cx + R * 0.35) / (R * 0.5)) ** 2 + ((yy - cy + R * 0.45) / (R * 0.18)) ** 2)) * dial
    img = img + hl[..., None] * 0.25
    # warm key light
    img *= (0.6 + 0.6 * np.exp(-((xx - W * 0.3) ** 2 + (yy - H * 0.2) ** 2) / (H * 0.9) ** 2))[..., None]
    img = dust(img, ctx, t, 200, seed=71, color=(1, 0.85, 0.6), intensity=0.5, speed=(3, -2), size=1.8)
    # shallow depth of field: blur outside the dial focus plane
    blur = cv2.GaussianBlur(img, (0, 0), 3 * ctx.s)
    f = clamp01((r - R * 1.25) / (R * 0.6))[..., None]
    img = img * (1 - f) + blur * f
    return finish(img, ctx, fi, "tess" if warm else "space", bloom_amt=0.3)


def s18(ctx, t, fi):
    W, H = ctx.W, ctx.H
    out = None
    if t < 4.6:
        u = clamp01(t / 4.6)
        # bedroom moment inside the tesseract: push in on the lit room; books shift (small local displacement)
        yy, xx = np.mgrid[0:H, 0:W].astype(F32)
        shelf = np.exp(-(((xx - W * 0.66) / (W * 0.06)) ** 2 + ((yy - H * 0.45) / (H * 0.12)) ** 2))
        flow = np.stack([shelf * 6 * ctx.s * smooth((t - 1.5) / 0.3) * (1 - smooth((t - 2.4) / 0.6)), shelf * 0], -1).astype(F32)
        img = still(ctx, t, "tesseract_bedrooms.png", lerp(0.70, 0.71, u), lerp(0.50, 0.52, u), lerp(0.48, 0.36, ease_io(u)),
                    extra_flow=flow, parallax=(0.0, 0.0))
        img = dust(img, ctx, t, 200, seed=73, color=(1, 0.85, 0.6), intensity=0.5, speed=(-3, -1))
        out = finish(img, ctx, fi, "tess", bloom_amt=0.35)
    if t > 3.8:
        w = watch_closeup(ctx, t, fi, warm=True, morse=True)
        # match cut: the watch circle becomes the habitat end cap -> darkening rim at the end
        a = smooth((t - 3.8) / 0.8)
        out = w if out is None else xfade(out, w, a)
    note_text(out, ctx, t, "In the film the message is quantum data, tapped out on the second hand", 5.4, 10.8, px=PX(ctx, 17, 20),
              y=ctx.H * (0.93 if not ctx.portrait else 0.785))
    return overlays(out, ctx, t, 18, title_t=(1.0, 10.6))


# ============================================================ 19  O'Neill-style habitat
def habitat_interior(ctx, t):
    W, H = ctx.W, ctx.H
    # camera on the axis of a cylinder (radius 1), looking along +x, slowly rolling with the rotation
    eye = np.array([t * 0.08, 0.0, 0.25], F32)
    f, r, u = look_at(eye, eye + np.array([1, 0.0, -0.05], F32))
    d = camera_rays(ctx, f, r, u, 70)
    ry, rz = d[..., 1], d[..., 2]
    oy, oz = eye[1], eye[2]
    a = ry ** 2 + rz ** 2; b = 2 * (oy * ry + oz * rz); c = oy ** 2 + oz ** 2 - 1
    tt = (-b + np.sqrt(np.maximum(b * b - 4 * a * c, 0))) / (2 * a + 1e-9)
    P = eye + d * tt[..., None]
    phi = np.arctan2(P[..., 2], P[..., 1]) + t * 0.05
    x = P[..., 0]
    # three land strips alternating with three window strips
    sec = np.mod(phi / (2 * np.pi) * 6, 2.0)
    land = sec < 1.0
    fx = (x * 6) % 1.0; fp = (np.mod(phi * 9, 1.0))
    fieldcol = np.where(((np.floor(x * 6) + np.floor(phi * 9)) % 3 == 0)[..., None], np.array([0.45, 0.42, 0.18], F32),
                        np.where(((np.floor(x * 6) + np.floor(phi * 9)) % 3 == 1)[..., None], np.array([0.20, 0.32, 0.12], F32), np.array([0.30, 0.38, 0.16], F32)))
    house = ((fx > 0.42) & (fx < 0.5) & (fp > 0.4) & (fp < 0.5))
    fieldcol = np.where(house[..., None], np.array([0.85, 0.8, 0.7], F32), fieldcol)
    sun = np.array([0.95, 0.9, 0.8], F32)
    sky_grad = np.clip(np.cos(np.mod(phi / (2 * np.pi) * 6, 2.0) * np.pi), -1, 1)
    window = np.array([0.10, 0.18, 0.40], F32) + 0.12 * np.abs(sky_grad)[..., None] * np.array([0.3, 0.4, 0.6], F32)
    mull = (np.mod(x * 3, 1.0) < 0.04)
    window = np.where(mull[..., None], np.array([0.05, 0.05, 0.06], F32), window)
    fl = fieldcol.mean(-1, keepdims=True)
    col = np.where(land[..., None], (fl + (fieldcol - fl) * 0.55) * 0.75, window * 0.8)
    haze = 1 - np.exp(-np.abs(x - eye[0]) * 0.28)
    col = col * (1 - haze[..., None] * 0.7) + haze[..., None] * np.array([0.52, 0.55, 0.60], F32)
    # central light line along the axis
    ax_d = np.sqrt((P[..., 1] * 0) ** 2)
    return col * 1.1


def s19(ctx, t, fi):
    W, H = ctx.W, ctx.H
    out = None
    if t < 5.6:
        img = habitat_interior(ctx, t)
        f = fog(ctx, t, seed=81, scale=0.6, speed=(0.01, 0.0))
        img = img * (1 - 0.12 * f[..., None]) + 0.12 * f[..., None]
        img = dust(img, ctx, t, 150, seed=83, color=(1, 0.95, 0.8), intensity=0.3)
        out = finish(img ** 1.6, ctx, fi, "neutral", bloom_amt=0.35, exposure=1.0)
        note_text(out, ctx, t, "Rotating habitat concept — spin creates artificial gravity (G. K. O'Neill, 1970s)", 1.0, 5.4,
                  px=PX(ctx, 17, 20), y=ctx.H * (0.93 if not ctx.portrait else 0.785))
    if 4.8 < t < 9.4:
        img = star_bg(ctx, t, yaw=0.4, pitch=0.2, vfov=50) * 0.8
        cx, cy = W * 0.5, H * (0.48 if not ctx.portrait else 0.45)
        R = min(W, H) * 0.30
        # cylinder seen end-on (matches the watch circle), rotating window strips on the end cap
        yy, xx = np.mgrid[0:H, 0:W].astype(F32)
        dx, dy = xx - cx, yy - cy; r = np.sqrt(dx * dx + dy * dy); ang = np.arctan2(dy, dx) + t * 0.35
        cap = r < R
        spokes = (np.cos(ang * 3) > 0.92) & (r > R * 0.2)
        tex = 0.12 + 0.05 * np.sin(r * 0.3) + 0.25 * spokes + 0.08 * (np.cos(ang * 24) > 0.7)
        lit = np.clip(0.4 + 0.6 * (dx / R * -0.5 + dy / R * -0.3), 0.1, 1)
        img = np.where(cap[..., None], (tex * lit)[..., None] * np.array([0.8, 0.8, 0.85], F32), img)
        ring = np.exp(-((r - R) / (R * 0.015)) ** 2)
        img += ring[..., None] * 0.4
        lights = cap & (np.cos(ang * 48) > 0.97) & (np.abs(r - R * 0.86) < R * 0.02)
        img += lights[..., None] * np.array([1.0, 0.85, 0.6], F32) * 2
        s2 = finish(img, ctx, fi, "space", bloom_amt=0.4)
        a = smooth((t - 4.8) / 0.8)
        out = s2 if out is None else xfade(out, s2, a)
    if t > 8.6:
        u = clamp01((t - 8.6) / 3.8)
        y = np.linspace(0, 1, H, dtype=F32)[:, None, None]
        sky = (1 - y) * np.array([0.10, 0.14, 0.28], F32) + y * np.array([0.85, 0.52, 0.30], F32)
        img = sky + star_bg(ctx, t, yaw=2.6, pitch=0.6, vfov=50) * (1 - y) ** 2
        rng = np.random.default_rng(91)
        for li, (base, amp, col) in enumerate([(0.62, 0.08, (0.22, 0.14, 0.12)), (0.70, 0.06, (0.12, 0.08, 0.07)), (0.80, 0.05, (0.04, 0.03, 0.03))]):
            xs = np.arange(W, dtype=F32)
            off = t * (3 + 8 * li) * ctx.s
            ridge = H * (base + amp * (np.sin((xs + off) / (W * 0.13)) * 0.6 + np.sin((xs + off) / (W * 0.047) + li) * 0.3 + np.sin((xs + off) / (W * 0.017)) * 0.1))
            mask = (np.arange(H)[:, None] > ridge[None, :]).astype(F32)[..., None]
            img = img * (1 - mask) + mask * np.asarray(col, F32)
        # small explorer silhouette with a glowing camp (original figure, not a character likeness)
        fx, fy = W * (0.58 if not ctx.portrait else 0.6), H * 0.80
        disc(img, fx, fy - 30 * ctx.s, 4.5 * ctx.s, (0.02, 0.02, 0.02))
        cv2.rectangle(img, (int(fx - 5 * ctx.s), int(fy - 26 * ctx.s)), (int(fx + 5 * ctx.s), int(fy)), (0.02, 0.02, 0.02), -1)
        glow_point(img, W * 0.42, H * 0.805, 5 * ctx.s, (1.0, 0.7, 0.4), 2.0)
        planet2 = shaded_sphere(img, W * 0.78, H * 0.22, min(W, H) * 0.06, light=(-0.7, 0.2, 0.6), base=(0.6, 0.65, 0.75), rim=(0.6, 0.7, 1.0), alpha=0.9)
        s3 = finish(img * lerp(0.9, 1.05, u), ctx, fi, "earth", bloom_amt=0.3)
        a = smooth((t - 8.6) / 0.8)
        out = s3 if out is None else xfade(out, s3, a)
    return overlays(out, ctx, t, 19)


# ============================================================ 20  finale
@functools.lru_cache(maxsize=2)
def galaxy_points(n=220000, seed=101):
    rng = np.random.default_rng(seed)
    arms = 2
    r = rng.gamma(2.0, 0.22, n)
    th = rng.uniform(0, 2 * np.pi, n)
    arm = rng.integers(0, arms, n)
    spiral = arm * (2 * np.pi / arms) + np.log(r + 0.05) * 2.6
    on_arm = rng.uniform(0, 1, n) < 0.7
    th = np.where(on_arm, spiral + rng.normal(0, 0.35, n), th)
    x, y = r * np.cos(th), r * np.sin(th)
    z = rng.normal(0, 0.02, n)
    col = np.where(on_arm[:, None], np.array([0.7, 0.8, 1.0]), np.array([1.0, 0.85, 0.65]))
    b = rng.uniform(0.3, 1.0, n) * (1 + 3 * np.exp(-r / 0.15))
    return np.stack([x, y, z], -1).astype(F32), (col * b[:, None]).astype(F32)


def s20(ctx, t, fi):
    W, H = ctx.W, ctx.H
    out = None
    if t < 4.2:
        u = clamp01(t / 4.2)
        img = render_bh(ctx, t + 80, cam_r=lerp(60, 260, ease_in(u)), incl_deg=84, vfov=lerp(26, 22, u), r_in=4.6, r_out=24,
                        doppler=0.6, scale=0.75)
        out = finish(img, ctx, fi, "hole", bloom_amt=0.45)
    if t > 3.4:
        u = clamp01((t - 3.4) / 8.6)
        img = np.zeros((H, W, 3), F32)
        img += star_bg(ctx, t, yaw=5.5, pitch=-0.4, vfov=lerp(30, 70, u)) * lerp(0.4, 1.0, u)
        P, C = galaxy_points()
        scale = lerp(4.0, 0.22, ease_io(u)) * min(W, H)
        rot = rot_x(math.radians(58)) @ rot_z(0.08 * t)
        Q = P @ rot.T
        x = W / 2 + Q[:, 0] * scale; y = H * 0.47 - Q[:, 1] * scale
        ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
        buf = np.zeros((H, W, 3), F32)
        np.add.at(buf, (y[ok].astype(int), x[ok].astype(int)), C[ok] * 0.10 * (lerp(3.0, 1.0, u)))
        bs = max(1.0, scale / min(W, H) * 1.5)
        buf = (cv2.GaussianBlur(buf, (0, 0), bs) * 1.4 + cv2.GaussianBlur(buf, (0, 0), 6 * ctx.s) * 0.9) * 0.4
        img += buf
        # deep field of distant galaxies appears as we keep pulling back
        g = smooth((u - 0.45) / 0.4)
        if g > 0:
            rng = np.random.default_rng(103)
            for i in range(140 if not ctx.portrait else 110):
                gx, gy = rng.uniform(0, W), rng.uniform(0, H)
                if abs(gx - W / 2) < W * 0.15 and abs(gy - H * 0.47) < H * 0.12:
                    continue
                rr = rng.uniform(1.5, 6) * ctx.s * lerp(1.5, 1.0, u)
                col = (1.0, 0.85, 0.7) if rng.uniform() < 0.6 else (0.7, 0.8, 1.0)
                cv2.ellipse(img, (int(gx * 16), int(gy * 16)), (int(rr * 16), int(rr * rng.uniform(0.3, 1) * 16)), rng.uniform(0, 180), 0, 360,
                            tuple(float(c * 0.35 * g) for c in col), -1, cv2.LINE_AA, shift=4)
        s2 = finish(img, ctx, fi, "space", bloom_amt=0.45)
        a = smooth((t - 3.4) / 1.0)
        out = s2 if out is None else xfade(out, s2, a)
    # final fade to black
    out = out * (1 - smooth((t - 10.4) / 1.5))
    s = ctx.s
    a = fade_window(t, 4.6, 9.6, 1.0, 1.0)
    y = ctx.H * (0.5 if not ctx.portrait else 0.46)
    draw_text(out, ctx, "THE UNKNOWN IS STILL WAITING", W / 2, y, (46 if not ctx.portrait else 52) * s, WHITE, a, "ExtraLight", 0.3,
              display=True, max_w=ctx.safe[2] - ctx.safe[0])
    a2 = fade_window(t, 9.0, 11.7, 0.6, 0.5)
    draw_text(out, ctx, "INTERSTELLAR: BEYOND SPACE AND TIME", W / 2, y - 10 * s, 26 * s, GOLD, a2, "Light", 0.3, max_w=ctx.safe[2] - ctx.safe[0])
    draw_text(out, ctx, "Original visuals, narration (Kokoro TTS) and score.  Interstellar © its rights holders; this is an independent", W / 2, y + 34 * s, 15 * s,
              (0.65, 0.65, 0.65), a2, max_w=ctx.safe[2] - ctx.safe[0])
    draw_text(out, ctx, "science commentary. Sources: Einstein 1915 · Einstein & Rosen 1935 · Hafele & Keating 1972 · LIGO 2016 · EHT 2019/2022", W / 2, y + 56 * s, 15 * s,
              (0.65, 0.65, 0.65), a2, max_w=ctx.safe[2] - ctx.safe[0])
    tag(out, ctx, t, "OBSERVED SCIENCE", 0.5, 4.2)
    return out
