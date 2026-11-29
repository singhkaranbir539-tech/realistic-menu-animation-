"""Ray-traced Schwarzschild black hole with a thin accretion disk.

Physics (G = c = M = 1):
  * photon orbits integrated from the Binet equation u'' = -u + 3u^2 (u = 1/r), RK4,
    one table per camera distance, then looked up per pixel by impact parameter b;
  * thin equatorial disk, all lensed images (direct, secondary 'over the top' arc,
    photon-ring orders) via exact plane crossings of each photon orbit;
  * redshift g = sqrt(1 - 3/r) / (1 - Omega * L_z) for circular Keplerian emitters
    (gravitational + Doppler), intensity scaled by g^3 (illustrative, softened);
  * escaped rays sample the procedural sky in their asymptotic direction.

This is a validated *approximation*: a non-spinning (Schwarzschild) metric. The film's
Gargantua is a rapidly spinning (Kerr) hole; spin effects (frame dragging, asymmetric
shadow) are not simulated. On-screen labels call the renders illustrative.
"""
import math, functools
import numpy as np, cv2
from .core import F32, sample_sky, look_at, camera_rays, normalize, sky

B_CRIT = math.sqrt(27.0)


@functools.lru_cache(maxsize=64)
def orbit_table(r0, b_max, nb=2400, nphi=1400, phi_max=3.2 * math.pi):
    r0 = float(r0)
    # b grid denser near the critical impact parameter (photon sphere)
    x = np.linspace(-1, 1, nb)
    b = B_CRIT + np.sign(x) * (np.abs(x) ** 1.6) * np.where(x < 0, B_CRIT - 1e-3, b_max - B_CRIT)
    b = np.clip(b, 1e-3, None)
    h = phi_max / (nphi - 1)
    u = np.full(nb, 1.0 / r0); up = np.sqrt(np.maximum(1 / b ** 2 - u ** 2 + 2 * u ** 3, 0))  # inbound
    U = np.full((nb, nphi), np.nan, np.float64)
    end = np.full(nb, phi_max)          # phi where the ray is captured or escapes
    fate = np.zeros(nb, np.int8)        # 0 still flying, 1 captured, 2 escaped
    alive = np.ones(nb, bool)

    def f(u, up):
        return up, -u + 3 * u * u
    _err = np.seterr(over='ignore', invalid='ignore')
    for i in range(nphi):
        U[alive, i] = u[alive]
        k1u, k1v = f(u, up)
        k2u, k2v = f(u + h / 2 * k1u, up + h / 2 * k1v)
        k3u, k3v = f(u + h / 2 * k2u, up + h / 2 * k2v)
        k4u, k4v = f(u + h * k3u, up + h * k3v)
        un = u + h / 6 * (k1u + 2 * k2u + 2 * k3u + k4u)
        upn = up + h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        cap = alive & (un >= 0.5)
        esc = alive & (un <= 0)
        # sub-step end estimate by linear interpolation
        end[cap] = (i + (0.5 - u[cap]) / np.maximum(un[cap] - u[cap], 1e-9)) * h
        end[esc] = (i + u[esc] / np.maximum(u[esc] - un[esc], 1e-9)) * h
        fate[cap] = 1; fate[esc] = 2
        alive &= ~(cap | esc)
        u, up = un, upn
        if not alive.any():
            break
    np.seterr(**_err)
    U = np.nan_to_num(U, nan=0.0)  # beyond end: u=0 (only used after validity check)
    return b.astype(F32), U.astype(F32), end.astype(F32), fate, h


def _b_index(btab, bq):
    idx = np.searchsorted(btab, bq).clip(1, len(btab) - 1)
    b0, b1 = btab[idx - 1], btab[idx]
    w = ((bq - b0) / np.maximum(b1 - b0, 1e-9)).clip(0, 1)
    return idx - 1, w.astype(F32)


@functools.lru_cache(maxsize=2)
def disk_texture(seed=5, nr=512, na=2048):
    """Polar plasma texture: streaky turbulent bands, periodic in angle."""
    rng = np.random.default_rng(seed)
    tex = np.zeros((nr, na), F32)
    amp = 1.0
    for o in range(6):
        cr, ca = 6 * 2 ** o, 3 * 2 ** o
        n = rng.standard_normal((cr, ca)).astype(F32)
        n = np.concatenate([n, n[:, :3]], 1)                    # wrap
        up = cv2.resize(n, (na + int(na * 3 / ca), nr), interpolation=cv2.INTER_CUBIC)[:, :na]
        tex += amp * up
        amp *= 0.62
    tex = (tex - tex.mean()) / tex.std()
    # thin bright filaments along the flow
    fil = rng.standard_normal((nr, 64)).astype(F32)
    fil = cv2.resize(np.concatenate([fil, fil[:, :1]], 1), (na + 32, nr), interpolation=cv2.INTER_CUBIC)[:, :na]
    tex = 0.75 * tex + 0.55 * cv2.GaussianBlur(fil, (0, 0), 1.2)
    return tex


def temp_color(T):
    """Approximate blackbody tint for normalised temperature T (~0.2..2)."""
    T = np.clip(T, 0.05, 4.0)
    r = np.ones_like(T)
    g = np.clip(0.10 + 0.70 * np.tanh(1.1 * T ** 1.2), 0, 1.1)
    bl = np.clip(-0.22 + 0.95 * np.tanh(0.75 * T ** 1.8), 0, 1.3)
    return np.stack([r, g, bl], -1)


def render_bh(ctx, t, cam_r=26.0, incl_deg=84.0, azim=0.0, vfov=38.0, yaw=0.0, pitch=0.0, roll=0.0,
              r_in=6.0, r_out=22.0, disk_gain=1.0, doppler=0.65, spin_speed=1.0, sky_gain=1.0,
              center_offset=(0.0, 0.0, 0.0), scale=1.0, sky_rot=None, disk_alpha=0.92, return_masks=False):
    """Render a frame (linear float32 HxWx3). Camera orbits at radius cam_r, inclination from the
    disk axis incl_deg (90 = edge-on). yaw/pitch rotate the look direction (radians)."""
    W, H = ctx.W, ctx.H
    if scale != 1.0:
        class _C: pass
        c2 = _C(); c2.W, c2.H, c2.portrait = int(W * scale), int(H * scale), ctx.portrait
        out = render_bh(c2, t, cam_r, incl_deg, azim, vfov, yaw, pitch, roll, r_in, r_out, disk_gain,
                        doppler, spin_speed, sky_gain, center_offset, 1.0, sky_rot, disk_alpha, return_masks)
        if return_masks:
            img, m = out
            return cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC), m
        return cv2.resize(out, (W, H), interpolation=cv2.INTER_CUBIC)
    th = math.radians(incl_deg)
    n = np.array([0, 0, 1], F32)                     # disk axis
    eye = cam_r * np.array([math.sin(th) * math.cos(azim), math.sin(th) * math.sin(azim), math.cos(th)], F32)
    target = np.asarray(center_offset, F32)
    f, r, u = look_at(eye, target, up=(0, 0, 1))
    # yaw/pitch/roll adjustments
    if yaw or pitch:
        f2 = normalize(f + r * math.tan(yaw) + u * math.tan(pitch))
        r = normalize(np.cross(f2, u)); u = np.cross(r, f2); f = f2
    if roll:
        c, s = math.cos(roll), math.sin(roll)
        r, u = c * r + s * u, -s * r + c * u
    d = camera_rays(ctx, f, r, u, vfov)                       # (H,W,3)
    e1 = eye / np.linalg.norm(eye)                            # radial outward at camera
    dr = d @ e1                                               # cos of angle to outward radial
    perp = d - dr[..., None] * e1
    pn = np.linalg.norm(perp, axis=-1)
    e2 = perp / np.maximum(pn, 1e-9)[..., None]
    sin_a = pn                                                # sin of angle from radial
    b = cam_r * sin_a / math.sqrt(1 - 2 / cam_r)
    inbound = dr < 0
    b_max = float(min(cam_r / math.sqrt(1 - 2 / cam_r), np.max(np.where(inbound, b, 0)) * 1.02 + 0.5))
    btab, U, end, fate, h = orbit_table(round(cam_r, 2), round(b_max, 1))
    bi, bw = _b_index(btab, b)
    end_p = end[bi] * (1 - bw) + end[bi + 1] * bw
    fate_p = np.where(bw < 0.5, fate[bi], fate[bi + 1])
    captured = inbound & (fate_p == 1)

    # ---- escaped direction (inbound rays): direction at phi_end in the (e1,e2) plane
    pe = end_p
    out_dir = np.cos(pe)[..., None] * e1 + np.sin(pe)[..., None] * e2
    out_dir = np.where(inbound[..., None], out_dir, d)
    col = sample_sky(out_dir, rot=sky_rot) * sky_gain
    col = np.where(captured[..., None], 0.0, col)
    trans = np.where(captured, 0.0, 1.0).astype(F32)[..., None] * 0 + 1.0  # transmittance for disk

    # ---- disk crossings: n·(cos φ e1 + sin φ e2) = 0
    ne1 = float(n @ e1); ne2 = e2 @ n
    phi0 = np.mod(np.arctan2(-ne1, ne2), math.pi)
    Lz = -(b * (np.cross(np.broadcast_to(e1, e2.shape), e2) @ n))   # photon angular momentum about axis
    acc = np.zeros_like(col)
    T = np.ones(col.shape[:2], F32)
    tex = disk_texture()
    nr, na = tex.shape
    nphi = U.shape[1]
    lr_in, lr_out = math.log(r_in), math.log(r_out)
    x_axis = np.array([1, 0, 0], F32); y_axis = np.array([0, 1, 0], F32)
    for k in range(4):
        ph = phi0 + k * math.pi
        valid = inbound & (ph < end_p)
        if not valid.any():
            break
        fi = ph / h
        i0 = np.clip(fi.astype(np.int32), 0, nphi - 2); fw = (fi - i0).astype(F32)
        uu = (U[bi, i0] * (1 - fw) + U[bi, i0 + 1] * fw) * (1 - bw) + (U[bi + 1, i0] * (1 - fw) + U[bi + 1, i0 + 1] * fw) * bw
        rr = 1.0 / np.maximum(uu, 1e-6)
        hit = valid & (rr >= r_in) & (rr <= r_out)
        if not hit.any():
            continue
        P = np.cos(ph)[..., None] * e1 + np.sin(ph)[..., None] * e2
        psi = np.arctan2(P @ y_axis, P @ x_axis)
        Om = rr ** -1.5
        # texture coordinates (differential rotation)
        s = (np.log(rr) - lr_in) / (lr_out - lr_in)
        ang = (psi - Om * t * 9.0 * spin_speed) / (2 * math.pi)
        mx = (np.mod(ang, 1.0) * na).astype(F32); my = (s * (nr - 1)).astype(F32)
        nz = cv2.remap(tex, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        # emissivity profile (Novikov–Thorne-like) with soft inner/outer edges
        x = np.clip(rr / r_in, 1.0, None)
        prof = x ** -3 * np.clip(1 - np.sqrt(1 / x), 0, 1) * 25.0
        edge = np.clip((rr - r_in) / 0.6, 0, 1) * np.clip((r_out - rr) / (0.35 * r_out), 0, 1) ** 1.5
        dens = np.clip(0.55 + 0.45 * np.tanh(nz * 0.9), 0, 1) * edge
        g = np.sqrt(np.clip(1 - 3 / rr, 0.02, 1)) / np.maximum(1 - Om * Lz, 0.05)
        g = 1 + (g - 1) * doppler
        Tn = (rr / r_in) ** -0.75 * 1.55 * g
        inten = prof * (0.35 + 0.9 * dens) * g ** 3 * disk_gain
        emit = temp_color(Tn) * inten[..., None]
        a = np.where(hit, dens * disk_alpha * np.clip(1.6 * (r_in / rr) ** 0.9, 0, 1), 0)[..., None].astype(F32)
        acc += T[..., None] * a * emit
        T = T * (1 - a[..., 0])
    img = col * T[..., None] + acc
    img = np.where(captured[..., None], acc, img)
    if return_masks:
        return img.astype(F32), dict(captured=captured)
    return img.astype(F32)


def project_point(ctx, P, cam_r, incl_deg, azim=0.0, vfov=38.0, yaw=0.0, pitch=0.0, center_offset=(0, 0, 0)):
    """Pinhole projection of a 3D point (no lensing) with the same camera as render_bh."""
    import math as m
    th = m.radians(incl_deg)
    eye = cam_r * np.array([m.sin(th) * m.cos(azim), m.sin(th) * m.sin(azim), m.cos(th)], F32)
    f, r, u = look_at(eye, np.asarray(center_offset, F32), up=(0, 0, 1))
    if yaw or pitch:
        f2 = normalize(f + r * m.tan(yaw) + u * m.tan(pitch)); r = normalize(np.cross(f2, u)); u = np.cross(r, f2); f = f2
    v = np.asarray(P, F32) - eye
    z = v @ f
    k = m.tan(m.radians(vfov) / 2)
    if ctx.portrait:
        k *= ctx.H / ctx.W * 0.62
    x = (v @ r) / z / k; y = (v @ u) / z / k
    return ctx.W / 2 + x * ctx.H / 2, ctx.H / 2 - y * ctx.H / 2, z
