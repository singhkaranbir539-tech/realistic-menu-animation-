"""Render the picture track.

  python3 render_video.py preview  --w 960 --h 540          # contact sheet stills per scene
  python3 render_video.py segments --w 1920 --h 1080 --jobs 4 [--scenes 1,2]
  python3 render_video.py concat   --w 1920 --h 1080

Each scene renders to its own lossless-ish segment (x264 CRF 12) so scenes can be
re-rendered independently. Transitions: 0.8 s crossfades centred on each scene cut
(the first 0.4 s of a segment blends in the previous scene, the last 0.4 s the next).
"""
import argparse, os, sys, subprocess, time, traceback
import numpy as np, cv2
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timeline import SCENES, FPS, SCENE_LEN, XFADE
from render.core import Ctx, ROOT

FUNCS = None


def funcs():
    global FUNCS
    if FUNCS is None:
        from render import scenes_a as A, scenes_b as B, scenes_c as C
        FUNCS = {1: A.s01, 2: A.s02, 3: A.s03, 4: A.s04, 5: A.s05, 6: A.s06, 7: A.s07, 8: B.s08, 9: B.s09,
                 10: B.s10, 11: B.s11, 12: B.s12, 13: B.s13, 14: B.s14, 15: C.s15, 16: C.s16, 17: C.s17,
                 18: C.s18, 19: C.s19, 20: C.s20}
    return FUNCS


def render_scene_frame(n, ctx, t, fi):
    img = funcs()[n](ctx, t, fi)
    return np.clip(img, 0, 1)


def frame_at(n, ctx, fi_local):
    """Frame fi_local of scene n's segment, including half-crossfades with neighbours."""
    t = fi_local / FPS
    half = XFADE / 2
    img = render_scene_frame(n, ctx, t, fi_local)
    if t < half and n > 1:                                      # blend in the end of the previous scene
        w = 0.5 - 0.5 * (t / half)                               # 0.5 at the cut -> 0
        w = w * w * (3 - 2 * w) if False else w
        prev = render_scene_frame(n - 1, ctx, SCENE_LEN + t, fi_local)
        img = img * (1 - w) + prev * w
    if t > SCENE_LEN - half and n < len(SCENES):
        w = 0.5 * (t - (SCENE_LEN - half)) / half                # 0 -> 0.5 at the cut
        nxt = render_scene_frame(n + 1, ctx, t - SCENE_LEN, fi_local)
        img = img * (1 - w) + nxt * w
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


def seg_path(n, W, H):
    return f"{ROOT}/work/seg_{W}x{H}/scene{n:02d}.mp4"


def render_segment(args):
    n, W, H = args
    os.makedirs(os.path.dirname(seg_path(n, W, H)), exist_ok=True)
    ctx = Ctx(W, H)
    nf = int(round(SCENE_LEN * FPS))
    tmp = seg_path(n, W, H) + ".part.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", "-threads", "1", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    try:
        for fi in range(nf):
            p.stdin.write(frame_at(n, ctx, fi).tobytes())
    except Exception:
        traceback.print_exc(); p.stdin.close(); p.wait(); return n, -1
    p.stdin.close(); p.wait()
    os.replace(tmp, seg_path(n, W, H))
    dt = time.time() - t0
    print(f"scene {n:2d} {W}x{H} done in {dt:6.1f}s ({dt / nf:.2f}s/frame)", flush=True)
    return n, dt


def preview(W, H, times=(0.5, 3.0, 6.0, 9.0, 11.5), scenes=None):
    ctx = Ctx(W, H)
    out = f"{ROOT}/work/preview_{W}x{H}"
    os.makedirs(out, exist_ok=True)
    for s in SCENES:
        n = s["n"]
        if scenes and n not in scenes:
            continue
        tiles = []
        for t in times:
            t0 = time.time()
            fr = frame_at(n, ctx, int(t * FPS))
            tiles.append(fr)
            print(f"scene {n} t={t} {time.time() - t0:.2f}s", flush=True)
        sheet = np.concatenate(tiles, 1 if H < W else 1)
        cv2.imwrite(f"{out}/scene{n:02d}.jpg", sheet[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])


def concat(W, H):
    lst = f"{ROOT}/work/seg_{W}x{H}/list.txt"
    with open(lst, "w") as f:
        for s in SCENES:
            f.write(f"file '{seg_path(s['n'], W, H)}'\n")
    out = f"{ROOT}/work/picture_{W}x{H}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    print("picture:", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode")
    ap.add_argument("--w", type=int, default=1920); ap.add_argument("--h", type=int, default=1080)
    ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--scenes", default="")
    ap.add_argument("--times", default="")
    a = ap.parse_args()
    sc = [int(x) for x in a.scenes.split(",") if x]
    if a.mode == "preview":
        preview(a.w, a.h, tuple(float(x) for x in a.times.split(",")) if a.times else (0.5, 3.0, 6.0, 9.0, 11.5), sc or None)
    elif a.mode == "segments":
        todo = [(s["n"], a.w, a.h) for s in SCENES if (not sc or s["n"] in sc)]
        # heavy ray-traced scenes first for better load balancing
        heavy = {1, 7, 8, 14, 20, 5, 12}
        todo.sort(key=lambda x: (x[0] not in heavy, x[0]))
        with Pool(a.jobs) as pool:
            for n, dt in pool.imap_unordered(render_segment, todo):
                if dt < 0:
                    print("FAILED scene", n, flush=True)
    elif a.mode == "concat":
        concat(a.w, a.h)
