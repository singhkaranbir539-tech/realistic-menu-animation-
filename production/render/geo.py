"""Small 3D helpers for wireframe/diagram scenes: perspective camera, grids, wells, cubes, tesseracts."""
import math, functools
import numpy as np, cv2
from .core import F32, look_at, normalize, lines_batch, clamp01


class Cam:
    def __init__(self, ctx, eye, target, vfov=40, up=(0, 0, 1)):
        self.ctx = ctx
        self.eye = np.asarray(eye, F32)
        self.f, self.r, self.u = look_at(eye, target, up)
        k = math.tan(math.radians(vfov) / 2)
        if ctx.portrait:
            k *= ctx.H / ctx.W * 0.62
        self.k = k

    def project(self, P):
        P = np.asarray(P, F32)
        v = P - self.eye
        z = v @ self.f
        zz = np.maximum(z, 1e-3)
        x = (v @ self.r) / zz / self.k
        y = (v @ self.u) / zz / self.k
        H, W = self.ctx.H, self.ctx.W
        return np.stack([W / 2 + x * H / 2, H / 2 - y * H / 2], -1), z


def orbit_eye(radius, azim, elev, target=(0, 0, 0)):
    return (target[0] + radius * math.cos(elev) * math.cos(azim),
            target[1] + radius * math.cos(elev) * math.sin(azim),
            target[2] + radius * math.sin(elev))


def draw3d(img, cam, polylines3d, color, width, alpha=1.0, glow=0.0, add=True, depth_fade=None):
    """Project and draw 3D polylines. depth_fade=(near,far) splits lines into 3 alpha bands."""
    segs_by_band = [[], [], []]
    for pl in polylines3d:
        p2, z = cam.project(pl)
        if (z <= 0.05).any():
            ok = z > 0.05
            if ok.sum() < 2:
                continue
            p2 = p2[ok]; z = z[ok]
        band = 0
        if depth_fade:
            zm = float(np.median(z))
            band = 0 if zm < depth_fade[0] else (1 if zm < depth_fade[1] else 2)
        segs_by_band[band].append(p2)
    for b, a in zip(range(3), (1.0, 0.55, 0.25)):
        if segs_by_band[b]:
            lines_batch(img, segs_by_band[b], color, width, alpha * a, glow, add=add)
    return img


def well_grid(L=10, n=21, samples=90, depth=3.0, soft=1.2, center=(0, 0), wave=None, t=0.0):
    """Rubber-sheet gravity well: list of (N,3) polylines."""
    lines = []
    s = np.linspace(-L, L, samples, dtype=F32)
    for v in np.linspace(-L, L, n, dtype=F32):
        for axis in (0, 1):
            x = s if axis == 0 else np.full_like(s, v)
            y = np.full_like(s, v) if axis == 0 else s
            r = np.sqrt((x - center[0]) ** 2 + (y - center[1]) ** 2)
            z = -depth / np.sqrt(1 + (r / soft) ** 2)
            if wave is not None:
                z = z + wave(x, y, r, t)
            lines.append(np.stack([x, y, z], -1))
    return lines


def cube_edges(size=1.0, center=(0, 0, 0)):
    c = np.array(center, F32)
    v = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], F32) * size / 2 + c
    E = [(i, j) for i in range(8) for j in range(i + 1, 8) if np.sum(np.abs(v[i] - v[j]) > 1e-6) == 1]
    return [np.stack([v[i], v[j]]) for i, j in E]


def tesseract_lines(angle_xw, angle_yz, angle_zw=0.0, size=1.0, w_dist=3.0):
    """Perspective projection of a hypercube from 4D to 3D."""
    V = np.array([[x, y, z, w] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for w in (-1, 1)], F32) * size / 2
    def rot(a, i, j):
        R = np.eye(4, dtype=F32); c, s = math.cos(a), math.sin(a)
        R[i, i], R[i, j], R[j, i], R[j, j] = c, -s, s, c
        return R
    V = V @ rot(angle_xw, 0, 3).T @ rot(angle_yz, 1, 2).T @ rot(angle_zw, 2, 3).T
    k = w_dist / (w_dist - V[:, 3])
    P = V[:, :3] * k[:, None]
    E = [(i, j) for i in range(16) for j in range(i + 1, 16)
         if np.sum(np.abs(np.array([[x, y, z, w] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for w in (-1, 1)])[i]
                         - np.array([[x, y, z, w] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for w in (-1, 1)])[j]) > 0) == 1]
    out = []
    for i, j in E:
        out.append(np.linspace(P[i], P[j], 12))
    return out, k


def shaded_sphere(img, cx, cy, R, light=(-0.5, 0.4, 0.75), base=(0.2, 0.4, 0.8), rim=(0.4, 0.6, 1.0), tex=None,
                  alpha=1.0, ambient=0.03, rim_amt=0.6):
    """Analytic lit sphere (Lambert + atmosphere rim)."""
    H, W = img.shape[:2]
    R = max(R, 1.0)
    x0, x1, y0, y1 = int(max(0, cx - R * 1.2)), int(min(W, cx + R * 1.2 + 1)), int(max(0, cy - R * 1.2)), int(min(H, cy + R * 1.2 + 1))
    if x0 >= x1 or y0 >= y1:
        return img
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(F32)
    nx = (xx - cx) / R; ny = -(yy - cy) / R
    d2 = nx ** 2 + ny ** 2
    inside = d2 <= 1
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    L = np.asarray(light, F32); L = L / np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    col = np.asarray(base, F32)
    if tex is not None:
        col = tex(nx, ny, nz)
    shade = (ambient + lam[..., None] * col)
    rimv = (1 - nz) ** 3 * np.clip(lam + 0.25, 0, 1) * rim_amt
    shade += rimv[..., None] * np.asarray(rim, F32)
    a = clamp01((1 - np.sqrt(d2)) * R + 0.5)[..., None] * alpha
    halo = np.exp(-np.clip(np.sqrt(d2) - 1, 0, None) * 14) * (~inside) * 0.35 * np.clip(lam + 0.4, 0, 1)
    reg = img[y0:y1, x0:x1]
    img[y0:y1, x0:x1] = reg * (1 - a) + shade * a + halo[..., None] * np.asarray(rim, F32) * alpha
    return img
