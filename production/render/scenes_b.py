"""Scenes 8-14."""
import math, functools
import numpy as np, cv2
from .core import (F32, finish, title_card, tag, note_text, draw_text, smooth, ease_io, ease_out, ease_in, lerp, clamp01,
                   fade_window, star_bg, sample_sky, rot_z, rot_x, polyline, lines_batch, glow_point, disc, GOLD, WHITE,
                   camera_rays, look_at, normalize)
from .blackhole import render_bh, orbit_table, B_CRIT, project_point
from .stills import still, dust, fog
from .geo import Cam, orbit_eye, draw3d, well_grid, shaded_sphere
from .scenes_a import overlays, xfade, tiny_ship

PX = lambda ctx, a=18, b=22: (a if not ctx.portrait else b) * ctx.s


def dashed_circle(img, cx, cy, r, color, width, alpha, n=48):
    segs = []
    for i in range(n):
        a0 = 2 * np.pi * i / n; a1 = a0 + np.pi / n
        th = np.linspace(a0, a1, 6)
        segs.append(np.stack([cx + r * np.cos(th), cy + r * np.sin(th)], -1))
    lines_batch(img, segs, color, width, alpha)


def callout(img, ctx, p_from, p_to, text, alpha, color=(0.92, 0.88, 0.8), px=None, anchor="l"):
    if alpha <= 0:
        return
    px = px or PX(ctx, 17, 21)
    polyline(img, [p_from, p_to], color, max(1, 1.2 * ctx.s), alpha * 0.8)
    disc(img, p_from[0], p_from[1], 2.5 * ctx.s, color, alpha)
    draw_text(img, ctx, text, p_to[0] + (8 if anchor == "l" else -8) * ctx.s, p_to[1], px, color, alpha, "Medium", 0.08, anchor=anchor)


# ============================================================ 8  anatomy
def s08(ctx, t, fi):
    W, H = ctx.W, ctx.H
    out = None
    cam_r, incl, vfov = 60.0, 81.0, 26.0
    if t < 7.4:
        az = 0.1 * t
        img = render_bh(ctx, t + 40, cam_r=cam_r, incl_deg=incl, azim=az, vfov=vfov, r_in=6.0, r_out=24, doppler=1.0,
                        disk_gain=1.1, scale=0.85)
        out = finish(img, ctx, fi, "hole", exposure=1.05, bloom_amt=0.4)
        # apparent angular radius of the shadow: b_crit at distance cam_r
        k = math.tan(math.radians(vfov) / 2) * (H / W * 0.62 if ctx.portrait else 1)
        ang = math.asin(B_CRIT * math.sqrt(1 - 2 / cam_r) / cam_r)
        r_sh = math.tan(ang) / k * H / 2
        r_hz = r_sh * 2.0 / B_CRIT
        cx, cy = W / 2, H / 2
        a1 = fade_window(t, 1.0, 7.2, 0.6, 0.5)
        dashed_circle(out, cx, cy, r_hz, (0.55, 0.8, 1.0), max(1, 1.5 * ctx.s), a1)
        dashed_circle(out, cx, cy, r_sh, (0.95, 0.95, 0.95), max(1, 1.0 * ctx.s), fade_window(t, 2.0, 7.2) * 0.8, n=72)
        sgn = 1 if not ctx.portrait else 0.6
        callout(out, ctx, (cx + r_hz * 0.7, cy - r_hz * 0.7), (cx + r_sh * 1.9 * sgn, cy - r_sh * 1.55),
                "EVENT HORIZON  r = 2GM/c²  (unlensed size)", a1, (0.6, 0.82, 1.0))
        callout(out, ctx, (cx - r_sh * 0.71, cy + r_sh * 0.71), (cx - r_sh * 1.9 * sgn, cy + r_sh * 1.7),
                "SHADOW  ≈ 2.6× horizon radius", fade_window(t, 2.0, 7.2), anchor="r")
        callout(out, ctx, (cx + r_sh * 2.6 * sgn, cy + r_sh * 0.18), (cx + r_sh * 2.9 * sgn, cy + r_sh * 1.2),
                "ACCRETION DISK", fade_window(t, 3.0, 7.2), (1.0, 0.8, 0.55))
        callout(out, ctx, (cx, cy - r_sh * 1.6), (cx - r_sh * 1.6 * sgn, cy - r_sh * 2.4),
                "LENSED FAR SIDE OF THE DISK", fade_window(t, 4.0, 7.2), (1.0, 0.8, 0.55), anchor="r")
        note_text(out, ctx, t, "Brighter side: disk gas moving toward us (Doppler beaming)", 4.6, 7.2, px=PX(ctx),
                  y=ctx.H * (0.93 if not ctx.portrait else 0.785))
    if t > 6.6:
        # photon trajectories computed from the same geodesic table (equatorial plane, top view)
        img = star_bg(ctx, t, yaw=3.0, pitch=0.3, vfov=60) * 0.3
        cx, cy = W * (0.5 if ctx.portrait else 0.56), H * (0.52 if not ctx.portrait else 0.48)
        sc = H / 34 if not ctx.portrait else W / 24
        r0 = 22.0
        btab, U, end, fate, h = orbit_table(22.0, 12.0)
        bs = [2.0, 3.5, 4.6, 5.10, 5.18, 5.22, 5.35, 6.0, 7.0, 8.5, 10.5]
        prog = clamp01((t - 6.9) / 3.4)
        segs_cap, segs_esc = [], []
        for b in bs:
            i = int(np.searchsorted(btab, b))
            n = int(min(end[i] / h, U.shape[1] - 1))
            m = max(2, int(n * prog))
            phi = np.arange(m) * h
            u = U[i, :m]
            rr = 1 / np.maximum(u, 1e-4)
            ok = rr < 30
            x = cx - rr * np.cos(phi) * sc; y = cy - rr * np.sin(phi) * sc
            pts = np.stack([x, y], -1)[ok]
            (segs_cap if fate[i] == 1 else segs_esc).append(pts)
        lines_batch(img, segs_esc, (1.0, 0.82, 0.5), 1.6 * ctx.s, 0.9, glow=2.5 * ctx.s, add=True)
        lines_batch(img, segs_cap, (0.55, 0.75, 1.0), 1.6 * ctx.s, 0.9, glow=2.5 * ctx.s, add=True)
        disc(img, cx, cy, 2 * sc, (0, 0, 0))
        th = np.linspace(0, 2 * np.pi, 120)
        lines_batch(img, [np.stack([cx + 3 * sc * np.cos(th), cy + 3 * sc * np.sin(th)], -1)], (0.9, 0.9, 0.9), 1.0 * ctx.s, 0.5)
        s2 = finish(img, ctx, fi, "space", bloom_amt=0.35)
        px = PX(ctx, 17, 21)
        draw_text(s2, ctx, "horizon  r = 2GM/c²", cx, cy + 2 * sc + px * 1.3, px, (0.8, 0.8, 0.8), fade_window(t, 7.4, 12.2))
        draw_text(s2, ctx, "photon sphere  r = 3GM/c²", cx, cy - 3 * sc - px * 1.1, px, (0.9, 0.9, 0.9), fade_window(t, 7.8, 12.2))
        lx = ctx.safe[0] + 6 * ctx.s
        ly = ctx.H * (0.30 if not ctx.portrait else 0.74)
        draw_text(s2, ctx, "● escaping light (bent)", lx, ly, px, (1.0, 0.82, 0.5), fade_window(t, 7.6, 12.2), anchor="l")
        draw_text(s2, ctx, "● captured light", lx, ly + px * 1.6, px, (0.55, 0.75, 1.0), fade_window(t, 7.6, 12.2), anchor="l")
        draw_text(s2, ctx, "computed light paths (Schwarzschild geodesics)", lx, ly + px * 3.2, px * 0.9, (0.7, 0.7, 0.7), fade_window(t, 7.6, 12.2), anchor="l")
        a = smooth((t - 6.6) / 0.8)
        out = s2 if out is None else xfade(out, s2, a)
    return overlays(out, ctx, t, 8, title_t=(0.8, 6.6))


# ============================================================ 9  Miller's planet
def s09(ctx, t, fi):
    H, W = ctx.H, ctx.W
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    low = clamp01((yy / H - 0.55) / 0.3)
    fx = np.sin(yy * 0.09 / ctx.s + t * 2.2) * 1.6 * ctx.s * low
    fy = np.sin(xx * 0.05 / ctx.s + t * 1.4) * 1.0 * ctx.s * low
    def shot(cx, cy, z, par, rise_amt, wave_y):
        rise = rise_amt * ctx.s * np.exp(-((yy / H - wave_y) / 0.22) ** 2)
        flow = np.stack([fx, fy + rise], -1).astype(F32)
        img = still(ctx, t, "millers_planet_clean.png", cx / 1672, cy / 941, z, parallax=par, extra_flow=flow)
        f = fog(ctx, t, seed=31, scale=0.45, speed=(0.035, 0.0), contrast=1.4)
        img = img * (1 - 0.35 * f[..., None]) + 0.35 * f[..., None] * np.array([0.30, 0.36, 0.40], F32)
        return dust(img, ctx, t, 500, seed=33, color=(0.8, 0.85, 0.9), size=1.0, intensity=0.35, speed=(-20, 30), depth_spread=4)
    out = None
    # A: water level behind the astronaut (framing keeps the AI 'archival' collage and the label boxes out of frame)
    if t < 6.2:
        u = clamp01(t / 6.2)
        if not ctx.portrait:
            img = shot(lerp(560, 585, u), lerp(575, 560, u), lerp(0.34, 0.31, u), (lerp(0, 16, u) * ctx.s, 0), 0, 0.4)
        else:
            img = shot(lerp(560, 570, u), lerp(565, 558, u), lerp(0.37, 0.34, u), (lerp(0, 12, u) * ctx.s, 0), 0, 0.4)
        out = finish(img, ctx, fi, "space", exposure=1.1, bloom_amt=0.3, grain=0.03)
    # B: tilt up the wall of water to Gargantua in the sky
    if t > 5.4:
        u = clamp01((t - 5.4) / 6.8)
        rise = 22 * smooth(u)
        if not ctx.portrait:
            img = shot(lerp(1000, 1010, u), lerp(335, 250, ease_io(u)), lerp(0.40, 0.38, u), (0, 0), rise, 0.55)
        else:
            img = shot(lerp(1000, 1010, u), lerp(300, 275, ease_io(u)), lerp(0.50, 0.47, u), (0, 0), rise, 0.6)
        b = finish(img, ctx, fi, "space", exposure=1.1, bloom_amt=0.3, grain=0.03)
        a = smooth((t - 5.4) / 0.8)
        out = b if out is None else xfade(out, b, a)
    note_text(out, ctx, t, "In the film \u2014 a deliberately extreme scenario", 6.4, 11.6, px=PX(ctx),
              y=ctx.H * (0.93 if not ctx.portrait else 0.785))
    return overlays(out, ctx, t, 9, title_t=(6.2, 11.6))


# ============================================================ 10  time is relative
def clock_face(img, ctx, cx, cy, R, hours, label, sub, alpha, accent=(0.86, 0.68, 0.38)):
    """Analog clock (hand angles from elapsed hours)."""
    disc(img, cx, cy, R * 1.08, (0.03, 0.03, 0.035), alpha)
    th = np.linspace(0, 2 * np.pi, 160)
    lines_batch(img, [np.stack([cx + R * 1.06 * np.cos(th), cy + R * 1.06 * np.sin(th)], -1)], (0.75, 0.72, 0.68), 2.2 * ctx.s, alpha, glow=2 * ctx.s)
    ticks = []
    for i in range(60):
        a = i / 60 * 2 * np.pi
        l = 0.13 if i % 5 == 0 else 0.05
        ticks.append(np.array([[cx + R * 0.95 * math.sin(a), cy - R * 0.95 * math.cos(a)],
                               [cx + R * (0.95 - l) * math.sin(a), cy - R * (0.95 - l) * math.cos(a)]]))
    lines_batch(img, ticks, (0.85, 0.83, 0.8), 1.4 * ctx.s, alpha)
    mins = (hours * 60) % 60; hrs = hours % 12
    for ang, L, wdt, col in ((hrs / 12 * 2 * np.pi, 0.5, 4.0, (0.9, 0.9, 0.88)), (mins / 60 * 2 * np.pi, 0.78, 2.6, (0.9, 0.9, 0.88)),
                             ((hours * 3600 % 60) / 60 * 2 * np.pi, 0.85, 1.2, accent)):
        polyline(img, [(cx, cy), (cx + R * L * math.sin(ang), cy - R * L * math.cos(ang))], col, wdt * ctx.s, alpha)
    disc(img, cx, cy, 4 * ctx.s, accent, alpha)


def s10(ctx, t, fi):
    W, H = ctx.W, ctx.H
    img = star_bg(ctx, t, yaw=4.0, pitch=0.1, vfov=60) * 0.35
    cam = Cam(ctx, orbit_eye(15, 0.4 + 0.03 * t, math.radians(24)), (0, 0, -1), vfov=50)
    draw3d(img, cam, well_grid(L=12, n=25, depth=4.5, soft=1.2), (0.45, 0.6, 0.9), 1.0 * ctx.s, 0.45, glow=1.5 * ctx.s, depth_fade=(13, 20))
    p, z = cam.project(np.array([[0, 0, -3.6]], F32))
    disc(img, p[0, 0], p[0, 1], 22 * ctx.s, (0, 0, 0))
    th = np.linspace(0, 2 * np.pi, 100)
    lines_batch(img, [np.stack([p[0, 0] + 30 * ctx.s * np.cos(th), p[0, 1] + 9 * ctx.s * np.sin(th)], -1)], (1.0, 0.7, 0.4), 3 * ctx.s, 0.9, glow=5 * ctx.s, add=True)
    out = finish(img, ctx, fi, "space", bloom_amt=0.4)
    # two clocks: start synchronized, then separate
    sep = ease_io(clamp01((t - 0.8) / 1.8))
    prog = clamp01((t - 2.4) / 7.0)
    yrs = 7.0 * ease_io(prog)
    hrs_near = 1.0 * ease_io(prog)
    hrs_far = yrs * 365.25 * 24
    R = (150 if not ctx.portrait else 150) * ctx.s
    if not ctx.portrait:
        c1 = (W * lerp(0.5, 0.25, sep), H * 0.40); c2 = (W * lerp(0.5, 0.75, sep), H * 0.40)
    else:
        c1 = (W * 0.5, H * lerp(0.42, 0.30, sep)); c2 = (W * 0.5, H * lerp(0.42, 0.58, sep))
    a = fade_window(t, 0.3, 11.6)
    clock_face(out, ctx, c1[0], c1[1], R, hrs_far * min(1, 0.02 + prog) if prog < 1 else hrs_far, "", "", a, (0.55, 0.8, 1.0))
    clock_face(out, ctx, c2[0], c2[1], R, hrs_near, "", "", a)
    px = PX(ctx, 19, 23)
    draw_text(out, ctx, "FAR FROM THE BLACK HOLE", c1[0], c1[1] + R * 1.35, px, (0.6, 0.82, 1.0), a, "Medium", 0.14)
    draw_text(out, ctx, "CLOSE ORBIT (FILM SCENARIO)", c2[0], c2[1] + R * 1.35, px, GOLD, a, "Medium", 0.14)
    big = px * 1.6
    draw_text(out, ctx, f"{yrs:4.2f} years", c1[0], c1[1] + R * 1.35 + big * 1.1, big, (0.92, 0.92, 0.92), a * smooth((t - 2.2) / 0.5), "Light")
    draw_text(out, ctx, f"{hrs_near * 60:4.1f} minutes" if hrs_near < 0.999 else "1 hour", c2[0], c2[1] + R * 1.35 + big * 1.1, big,
              (0.92, 0.92, 0.92), a * smooth((t - 2.2) / 0.5), "Light")
    note_text(out, ctx, t, "7 years ÷ 1 hour ≈ 61,000 ×  slower — not 7×", 8.0, 11.6, px=px * 1.05,
              y=ctx.H * (0.12 if not ctx.portrait else 0.70), color=(0.95, 0.85, 0.6))
    return overlays(out, ctx, t, 10, title_t=(0.8, 7.6))


# ============================================================ 11  Hafele-Keating + GPS (schematic reconstruction)
TILT = math.radians(24)


def sph(x, y, z):
    """tilt the globe toward the viewer (rotation about the screen x axis)"""
    c, s_ = math.cos(TILT), math.sin(TILT)
    return x, y * c - z * s_, y * s_ + z * c


def front_segments(p, z):
    vis = z > 0
    out, cur = [], []
    for k in range(len(p)):
        if vis[k]:
            cur.append(p[k])
        elif len(cur) > 1:
            out.append(np.array(cur)); cur = []
        else:
            cur = []
    if len(cur) > 1:
        out.append(np.array(cur))
    return out


def globe(img, ctx, cx, cy, R, rot, alpha=1.0):
    shaded_sphere(img, cx, cy, R, light=(-0.6, 0.3, 0.7), base=(0.05, 0.09, 0.16), rim=(0.35, 0.6, 1.0), alpha=alpha, rim_amt=1.0)
    segs = []
    for lat in np.radians(np.arange(-60, 61, 30)):
        lon = np.linspace(-np.pi, np.pi, 120)
        x, y, z = sph(np.cos(lat) * np.sin(lon + rot), np.full_like(lon, np.sin(lat)), np.cos(lat) * np.cos(lon + rot))
        segs += front_segments(np.stack([cx + R * x, cy - R * y], -1), z)
    for lon0 in np.radians(np.arange(0, 360, 30)):
        lat = np.linspace(-np.pi / 2, np.pi / 2, 60)
        x, y, z = sph(np.cos(lat) * np.sin(lon0 + rot), np.sin(lat), np.cos(lat) * np.cos(lon0 + rot))
        segs += front_segments(np.stack([cx + R * x, cy - R * y], -1), z)
    lines_batch(img, segs, (0.35, 0.55, 0.85), 1.0 * ctx.s, 0.35 * alpha)


def s11(ctx, t, fi):
    W, H = ctx.W, ctx.H
    img = star_bg(ctx, t, yaw=5.0, pitch=-0.2, vfov=55) * 0.6
    cx, cy = W * 0.5, H * (0.47 if not ctx.portrait else 0.42)
    R = H * 0.27 if not ctx.portrait else W * 0.36
    rot = 0.08 * t
    globe(img, ctx, cx, cy, R, rot)
    k = smooth((t - 0.8) / 1.0)
    lat = math.radians(36)
    phase = clamp01((t - 1.0) / 5.5)
    for sgn, col, alt in ((1, (1.0, 0.75, 0.45), 1.05), (-1, (0.55, 0.8, 1.0), 1.08)):
        lon = np.linspace(0, 2 * np.pi * phase, 160) * sgn
        x, y, z = sph(np.cos(lat) * np.sin(lon + rot), np.full_like(lon, math.sin(lat)), np.cos(lat) * np.cos(lon + rot))
        p = np.stack([cx + R * alt * x, cy - R * alt * y], -1)
        segs = front_segments(p, z + 0.05)
        if segs:
            lines_batch(img, segs, col, 2.0 * ctx.s, 0.9 * k, glow=3 * ctx.s, add=True)
        if z[-1] > -0.05:
            glow_point(img, p[-1, 0], p[-1, 1], 4 * ctx.s, col, 3 * k)
    g = smooth((t - 6.6) / 1.2)
    if g > 0:
        for plane in range(6):
            inc = math.radians(55); raan = plane * math.pi / 3 + rot
            th = np.linspace(0, 2 * np.pi, 160)
            Ro = 2.0
            X = np.cos(th); Y = np.sin(th) * math.sin(inc); Zp = np.sin(th) * math.cos(inc)
            x0 = X * math.cos(raan) - Zp * math.sin(raan); z0 = X * math.sin(raan) + Zp * math.cos(raan)
            x, y, z = sph(x0, Y, z0)
            p = np.stack([cx + R * Ro * x, cy - R * Ro * y], -1)
            behind = (z < 0) & (x ** 2 + y ** 2 < 1 / Ro ** 2)
            lines_batch(img, front_segments(p, (~behind).astype(F32) - 0.5), (0.6, 0.65, 0.8), 1.0 * ctx.s, 0.25 * g)
            for s_ in range(4):
                a = 2 * np.pi * s_ / 4 + t * 0.25 + plane
                X = math.cos(a); Y = math.sin(a) * math.sin(inc); Zp = math.sin(a) * math.cos(inc)
                x0 = X * math.cos(raan) - Zp * math.sin(raan); z0 = X * math.sin(raan) + Zp * math.cos(raan)
                x, y, z = sph(x0, Y, z0)
                if z < 0 and x * x + y * y < 1 / Ro ** 2:
                    continue
                glow_point(img, cx + R * Ro * x, cy - R * Ro * y, 2.5 * ctx.s, (0.9, 0.95, 1.0), 2.5 * g)
    out = finish(img, ctx, fi, "space", bloom_amt=0.35)
    px = PX(ctx, 19, 23)
    a = fade_window(t, 2.0, 7.2)
    if ctx.portrait:
        y1, y2, xa = H * 0.66, H * 0.70, W / 2
        anc = "c"
    else:
        y1, y2, xa = H * 0.34, H * 0.40, W * 0.06
        anc = "l"
    draw_text(out, ctx, "EASTWARD FLIGHTS   \u221259 \u00b1 10 ns", xa, y1, px, (1.0, 0.78, 0.5), a, "Medium", 0.08, anchor=anc)
    draw_text(out, ctx, "WESTWARD FLIGHTS   +273 \u00b1 7 ns", xa, y2, px, (0.6, 0.82, 1.0), a, "Medium", 0.08, anchor=anc)
    draw_text(out, ctx, "measured vs. ground clocks (Hafele & Keating, Science 1972)", xa, y2 + px * 1.8, px * 0.85, (0.72, 0.72, 0.72), a, anchor=anc)
    a2 = fade_window(t, 7.6, 11.6)
    draw_text(out, ctx, "GPS CLOCKS GAIN \u2248 38 \u00b5s PER DAY", xa, y1, px, (0.9, 0.9, 0.95), a2, "Medium", 0.08, anchor=anc)
    draw_text(out, ctx, "+45 \u00b5s weaker gravity   \u22127 \u00b5s orbital speed  \u2192  corrected", xa, y2, px * 0.9, (0.75, 0.75, 0.8), a2, anchor=anc)
    note_text(out, ctx, t, "Schematic reconstruction \u2014 not archival footage", 1.0, 11.6, px=PX(ctx, 16, 20),
              y=ctx.H * (0.93 if not ctx.portrait else 0.785), color=(0.6, 0.6, 0.6))
    return overlays(out, ctx, t, 11)


# ============================================================ 12  merger + chirp
def chirp(tt, tc=0.0):
    """Illustrative inspiral-merger-ringdown waveform (Newtonian chirp + damped ringdown)."""
    tau = np.clip(tc - tt, 1e-4, None)
    f = np.clip(35 * (tau / 0.2) ** (-3 / 8), 30, 250)
    phase = -2 * np.pi * (8 / 5) * 35 * 0.2 ** (3 / 8) * tau ** (5 / 8) / 1.0
    amp = (f / 250) ** (2 / 3)
    h = np.where(tt < tc, amp * np.cos(phase * 1.0), np.exp(-(tt - tc) / 0.004) * np.cos(2 * np.pi * 250 * (tt - tc)))
    return h


def s12(ctx, t, fi):
    W, H = ctx.W, ctx.H
    out = None
    if t < 8.0:
        base = star_bg(ctx, t, yaw=0.8, pitch=0.35, vfov=40) * 1.1
        cx, cy = W / 2, H * (0.47 if not ctx.portrait else 0.42)
        tm = 6.2       # merger time
        tau = max(tm - t, 0.0)
        sep = (H * 0.20 if not ctx.portrait else W * 0.28) * (tau / tm) ** 0.25 if t < tm else 0
        ang = 1.6 * (1 - (tau / tm) ** (5 / 8)) * 14 if t < tm else 0
        yy, xx = np.mgrid[0:H, 0:W].astype(F32)
        thE = (62 if not ctx.portrait else 70) * ctx.s
        lenses = [(cx + sep * math.cos(ang), cy + sep * math.sin(ang) * 0.45, thE),
                  (cx - sep * math.cos(ang), cy - sep * math.sin(ang) * 0.45, thE * 0.85)] if t < tm else [(cx, cy, thE * 1.4)]
        ax = np.zeros_like(xx); ay = np.zeros_like(yy); dark = np.zeros_like(xx)
        for lx, ly, e in lenses:
            dx, dy = xx - lx, yy - ly; r2 = dx * dx + dy * dy + 1
            ax += e * e * dx / r2; ay += e * e * dy / r2
            dark = np.maximum(dark, clamp01((e * 0.55 - np.sqrt(r2)) / 2 + 0.5))
        img = cv2.remap(base, (xx - ax).astype(F32), (yy - ay).astype(F32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        img *= (1 - dark[..., None])
        for lx, ly, e in lenses:   # thin hot rings of infalling gas
            r = np.sqrt((xx - lx) ** 2 + (yy - ly) ** 2)
            img += np.exp(-((r - e * 0.62) / (3.5 * ctx.s)) ** 2)[..., None] * np.array([1.0, 0.7, 0.4], F32) * 1.4 + np.exp(-((r - e * 0.62) / (14 * ctx.s)) ** 2)[..., None] * np.array([1.0, 0.6, 0.3], F32) * 0.25
        # gravitational-wave ripples (illustrative, exaggerated)
        if t > 1.0:
            r = np.sqrt((xx - cx) ** 2 + ((yy - cy) * 1.6) ** 2)
            wave_k = 0.035 / ctx.s * (1 + 2 * clamp01((t - 3) / 3.2))
            amp = np.exp(-r / (H * 0.5)) * clamp01((t - 1) / 2) * (1 + 1.5 * np.exp(-max(t - tm, 0) * 1.2) * (t > tm))
            ripple = np.sin(r * wave_k - t * 9 - 2 * np.arctan2(yy - cy, xx - cx)) * amp
            img += (ripple[..., None] * 0.05) * np.array([0.5, 0.7, 1.0], F32)
        if t > tm:
            img += np.exp(-max(t - tm, 0) * 3)[..., None] * 0.0 + np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (80 * ctx.s) ** 2)[..., None] * np.exp(-(t - tm) * 2.5) * 3
        out = finish(img, ctx, fi, "space", bloom_amt=0.45)
        note_text(out, ctx, t, "Illustration: ripples exaggerated ~10²¹ times", 1.6, 7.6, px=PX(ctx, 16, 20),
                  y=ctx.H * (0.93 if not ctx.portrait else 0.785), color=(0.65, 0.65, 0.65))
    if t > 7.3:
        img = np.zeros((H, W, 3), F32) + np.array([0.008, 0.01, 0.016], F32)
        x0, x1 = ctx.safe[0] + 20 * ctx.s, ctx.safe[2] - 20 * ctx.s
        yc = H * (0.46 if not ctx.portrait else 0.43)
        amp = H * (0.13 if not ctx.portrait else 0.08)
        tt = np.linspace(-0.25, 0.05, 1600)
        h = chirp(tt)
        prog = clamp01((t - 7.6) / 2.6)
        m = max(2, int(len(tt) * prog))
        pts = np.stack([x0 + (tt[:m] + 0.25) / 0.30 * (x1 - x0), yc - h[:m] * amp], -1)
        grid = [np.array([[x0, yc + k * amp * 0.5], [x1, yc + k * amp * 0.5]]) for k in (-2, -1, 0, 1, 2)]
        lines_batch(img, grid, (0.3, 0.32, 0.38), 1.0 * ctx.s, 0.6)
        lines_batch(img, [pts], (0.98, 0.78, 0.45), 2.0 * ctx.s, 1.0, glow=3 * ctx.s, add=True)
        s2 = finish(img, ctx, fi, "space", bloom_amt=0.3)
        px = PX(ctx, 17, 20)
        draw_text(s2, ctx, "strain (relative stretch ~10⁻²¹)", x0, yc - amp * 1.35, px, (0.75, 0.75, 0.75), fade_window(t, 7.8, 12.2), anchor="l")
        draw_text(s2, ctx, "inspiral → merger → ringdown   (0.2 s, 35 → 250 Hz)", x0, yc + amp * 1.35, px, (0.75, 0.75, 0.75), fade_window(t, 8.2, 12.2), anchor="l")
        draw_text(s2, ctx, "Illustrative chirp modeled on GW150914 — not the measured strain.  Real data: LIGO/Virgo via GWOSC.",
                  W / 2, ctx.H * (0.93 if not ctx.portrait else 0.785), PX(ctx, 15, 18), (0.6, 0.6, 0.6), fade_window(t, 8.0, 12.2),
                  max_w=ctx.safe[2] - ctx.safe[0])
        draw_text(s2, ctx, "detected 14 Sep 2015  ·  announced 11 Feb 2016", W / 2, ctx.H * (0.20 if not ctx.portrait else 0.22), px,
                  (0.85, 0.85, 0.85), fade_window(t, 8.2, 12.2), "Medium", 0.08)
        a = smooth((t - 7.3) / 0.7)
        out = s2 if out is None else xfade(out, s2, a)
    return overlays(out, ctx, t, 12)


# ============================================================ 13  EHT
def dishes(img, ctx, t, horizon):
    W, H = img.shape[1], img.shape[0]
    rng = np.random.default_rng(4)
    mask = np.zeros((H, W), np.uint8)
    n = 5 if ctx.portrait else 7
    for i in range(n):
        x = W * (0.1 + 0.8 * i / (n - 1)) + rng.uniform(-30, 30) * ctx.s
        s = (0.55 + 0.45 * rng.uniform()) * (1.3 if i == n // 2 else 0.8) * H / 1080 * (1.4 if ctx.portrait else 1)
        y = horizon + 6 * s
        tilt = 25 + rng.uniform(-10, 10)
        cv2.line(mask, (int(x), int(y)), (int(x), int(y - 60 * s)), 255, max(1, int(6 * s)), cv2.LINE_AA)
        cv2.ellipse(mask, (int(x), int(y - 95 * s)), (int(55 * s), int(22 * s)), -tilt, 180, 360, 255, -1, cv2.LINE_AA)
        cv2.ellipse(mask, (int(x), int(y - 95 * s)), (int(55 * s), int(22 * s)), -tilt, 0, 180, 255, max(1, int(3 * s)), cv2.LINE_AA)
        cv2.line(mask, (int(x), int(y - 95 * s)), (int(x + 30 * s * math.sin(math.radians(tilt))), int(y - 135 * s)), 255, max(1, int(2 * s)), cv2.LINE_AA)
    m = mask.astype(F32)[..., None] / 255
    return img * (1 - m) + m * np.array([0.015, 0.012, 0.01], F32)


@functools.lru_cache(maxsize=4)
def eht_sim(W, H, portrait, incl):
    """Our ray-traced model seen nearly face-on, blurred to ~EHT resolution (simulation)."""
    class C: pass
    c = C(); c.W, c.H, c.portrait = 640, 640, False
    img = render_bh(c, 3.0, cam_r=400, incl_deg=incl, vfov=3.2, r_in=6.0, r_out=14, doppler=1.0, disk_gain=1.0, sky_gain=0.0)
    lum = img.mean(-1)
    lum = cv2.GaussianBlur(lum, (0, 0), 640 * 0.075)
    lum /= lum.max()
    # afmhot-like colormap
    col = np.stack([np.clip(lum * 2.0, 0, 1), np.clip(lum * 2.0 - 0.5, 0, 1), np.clip(lum * 2.0 - 1.0, 0, 1)], -1)
    return (col ** 2.2).astype(F32)


def s13(ctx, t, fi):
    W, H = ctx.W, ctx.H
    out = None
    if t < 4.2:
        y = np.linspace(0, 1, H, dtype=F32)[:, None, None]
        horizon = H * (0.70 if not ctx.portrait else 0.72)
        sky = (1 - y) * np.array([0.02, 0.025, 0.06], F32) + y * np.array([0.35, 0.18, 0.10], F32)
        img = sky + star_bg(ctx, t, yaw=1.1, pitch=0.5, vfov=50) * (1 - y) * 0.9
        img = dishes(img, ctx, t, horizon)
        ground = (np.arange(H) > horizon + 4 * ctx.s).astype(F32)[:, None, None]
        img = img * (1 - ground) + ground * np.array([0.012, 0.01, 0.008], F32)
        img = img * (1 + 0.02 * t)
        out = finish(img, ctx, fi, "earth", bloom_amt=0.2, exposure=1.2)
        note_text(out, ctx, t, "Illustration of a radio telescope array (EHT links dishes worldwide)", 0.6, 4.0,
                  px=PX(ctx, 16, 20), y=ctx.H * (0.93 if not ctx.portrait else 0.785), color=(0.7, 0.7, 0.7))
    if t > 3.5:
        img = np.zeros((H, W, 3), F32)
        m87 = eht_sim(W, H, ctx.portrait, 17.0)
        side = smooth((t - 7.4) / 1.4)
        size = int((H * 0.46 if not ctx.portrait else W * 0.66) * lerp(1.0, 0.82, side))
        tile = cv2.resize(m87, (size, size), interpolation=cv2.INTER_CUBIC)
        if not ctx.portrait:
            c1 = (int(lerp(W / 2, W * 0.29, side)), int(H * 0.46))
            c2 = (int(W * 0.71), int(H * 0.46))
        else:
            c1 = (int(W / 2), int(lerp(H * 0.40, H * 0.29, side)))
            c2 = (int(W / 2), int(H * 0.58))
        def paste(im, tl, c, a):
            h, w = tl.shape[:2]; x0, y0 = c[0] - w // 2, c[1] - h // 2
            yy_, xx_ = np.mgrid[0:h, 0:w].astype(F32)
            rr_ = np.sqrt((xx_ - w / 2) ** 2 + (yy_ - h / 2) ** 2) / (w / 2)
            a = a * clamp01((1 - rr_) / 0.18)[..., None]
            im[y0:y0 + h, x0:x0 + w] = im[y0:y0 + h, x0:x0 + w] * (1 - a) + tl * a
        a1 = smooth((t - 3.6) / 1.2)
        paste(img, tile, c1, a1)
        if side > 0:
            class C: pass
            g = gargantua_still(ctx.portrait)
            gt = cv2.resize(g, (size, size), interpolation=cv2.INTER_AREA)
            paste(img, gt, c2, side)
        s2 = finish(img, ctx, fi, "hole", bloom_amt=0.25, vignette=False)
        px = PX(ctx, 17, 20)
        draw_text(s2, ctx, "OUR MODEL AT EHT RESOLUTION (simulation)", c1[0], c1[1] + size * 0.58, px, (0.9, 0.8, 0.6), a1 * fade_window(t, 3.8, 12.2), "Medium", 0.1)
        draw_text(s2, ctx, "real M87* image: EHT Collaboration 2019 (CC BY 4.0)", c1[0], c1[1] + size * 0.58 + px * 1.4, px * 0.85, (0.65, 0.65, 0.65), a1 * fade_window(t, 3.8, 12.2))
        draw_text(s2, ctx, "FILM-STYLE VIEW (same model, close up)", c2[0], c2[1] + size * 0.58, px, (0.9, 0.8, 0.6), side * fade_window(t, 7.4, 12.2), "Medium", 0.1)
        draw_text(s2, ctx, "M87*: 6.5 billion solar masses  ·  Sgr A*: 4 million (imaged 2022)", W / 2,
                  ctx.H * (0.17 if not ctx.portrait else 0.165), px, (0.85, 0.85, 0.85), fade_window(t, 8.6, 12.2), max_w=ctx.safe[2] - ctx.safe[0])
        a = smooth((t - 3.5) / 0.8)
        out = s2 if out is None else xfade(out, s2, a)
    return overlays(out, ctx, t, 13, title_t=(4.4, 11.0))


@functools.lru_cache(maxsize=2)
def gargantua_still(portrait):
    class C: pass
    c = C(); c.W, c.H, c.portrait = 720, 720, False
    return render_bh(c, 5.0, cam_r=60, incl_deg=84, vfov=34, r_in=4.6, r_out=24, doppler=0.6) * 0.9


# ============================================================ 14  Cooper's sacrifice
def s14(ctx, t, fi):
    W, H = ctx.W, ctx.H
    out = None
    if t < 8.4:
        u = clamp01(t / 8.4)
        img = render_bh(ctx, t + 60, cam_r=lerp(52, 38, ease_in(u)), incl_deg=lerp(86, 84, u), azim=lerp(0.4, 0.1, u), vfov=34,
                        r_in=4.4, r_out=24, doppler=0.55, scale=0.85, yaw=lerp(0.06, 0.0, u))
        # mother ship receding (top-left), lander descending toward the hole
        mx = W * lerp(0.30, 0.22, u); my = H * lerp(0.28, 0.20, u)
        tiny_ship(img, mx, my, lerp(1.2, 0.5, u) * ctx.s, ang=-0.25, light=0.9)
        lx = W * lerp(0.62, 0.53, ease_in(u)); ly = H * lerp(0.36, 0.47, ease_in(u))
        glow_point(img, lx, ly, 2.2 * ctx.s, (0.9, 0.95, 1.0), 3 * (1 - smooth((t - 7.4) / 1)))
        trail = [np.array([[W * lerp(0.62, 0.53, ease_in(v)), H * lerp(0.36, 0.47, ease_in(v))] for v in np.linspace(max(0, u - 0.25), u, 20)])]
        lines_batch(img, trail, (0.5, 0.7, 1.0), 1.5 * ctx.s, 0.5, glow=2 * ctx.s, add=True)
        out = finish(img, ctx, fi, "hole", exposure=1.05, bloom_amt=0.5)
        px = PX(ctx, 16, 20)
        draw_text(out, ctx, "lander", lx, ly - 18 * ctx.s, px, (0.8, 0.85, 0.9), fade_window(t, 1.0, 5.0) * 0.8)
        draw_text(out, ctx, "mothership", mx, my - 20 * ctx.s, px, (0.8, 0.8, 0.8), fade_window(t, 1.0, 5.0) * 0.8)
    if t > 7.6:
        u = clamp01((t - 7.6) / 4.8)
        if not ctx.portrait:
            cx, cy, z = lerp(0.40, 0.46, u), lerp(0.36, 0.34, u), lerp(0.70, 0.52, ease_io(u))
        else:
            cx, cy, z = lerp(0.38, 0.47, u), 0.36, lerp(0.70, 0.55, ease_io(u))
        img = still(ctx, t, "astronaut_reaching_dishes.png", cx, cy, z, parallax=(lerp(0, 24, u) * ctx.s, lerp(0, 8, u) * ctx.s),
                    swirl=dict(cx=1150 / 1672, cy=290 / 941, omega=0.1, r0=0.4, period=3.0, squash=0.6))
        img = dust(img, ctx, t, 160, seed=41, color=(1, 0.75, 0.5), intensity=0.45, speed=(10, 4))
        dark = smooth((t - 10.8) / 1.4)
        img = img * (1 - dark)
        s2 = finish(img, ctx, fi, "hole", bloom_amt=0.35)
        a = smooth((t - 7.6) / 0.8)
        out = s2 if out is None else xfade(out, s2, a)
    return overlays(out, ctx, t, 14, title_t=(1.0, 10.4))
