"""Vertical Short (~45 s): hook-first edit of the documentary's strongest scenes.

  NO_TEXT=1 python3 production/short/make_short.py render   # clean 9:16 plates per clip (parallel)
  python3 production/short/make_short.py edit                # captions, punch-ins, flashes, audio, mux

Visuals come from the documentary's own 9:16 scene renderer (re-rendered without its
small labels so the Short's big captions stay readable). Music = segments of our own
original score; SFX synthesized here (impacts, risers, ticks) + documentary SFX slices.
"""
import json, os, subprocess, sys
import numpy as np, cv2, soundfile as sf
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfilt, fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORK = f"{ROOT}/work/short"
W, H, FPS, SR = 1080, 1920, 30, 48000

# line -> visual clips (scene, local start time, share of the line's slot)
CLIPS = {
    "hook": [(9, 6.6, 1.0)],
    "real": [(9, 0.8, 1.0)],
    "bh":   [(7, 0.9, 0.55), (7, 8.4, 0.45)],
    "time": [(10, 3.2, 1.0)],
    "gps":  [(11, 7.8, 1.0)],
    "ligo": [(12, 2.6, 1.0)],
    "eht":  [(13, 4.8, 1.0)],
    "fall": [(14, 2.2, 0.5), (14, 8.8, 0.5)],
    "tess": [(16, 0.8, 1.0)],
    "end":  [(15, 5.6, 1.0)],
}
OUTRO = (20, 3.6, 3.0)                 # galaxy pull-back under the end card
GAP_AFTER = {"hook": 0.35, "real": 0.45, "bh": 0.3, "time": 0.2, "gps": 0.45, "ligo": 0.3, "eht": 0.65, "fall": 0.4, "tess": 0.55, "end": 0.0}
HITS = {"hook", "bh", "ligo", "fall", "tess"}          # impact + flash + punch-in on these cuts
MUSIC = {"hook": 166.8, "bh": 72.2, "time": 98.0, "ligo": 133.2, "fall": 155.6, "tess": 189.5, "outro": 229.0}


def plan():
    vo = {v["key"]: v for v in json.load(open(f"{WORK}/vo.json"))}
    t, rows = 0.15, []
    for key in CLIPS:
        d = vo[key]["dur"]
        slot = d + GAP_AFTER[key]
        rows.append(dict(key=key, text=vo[key]["text"], vo_start=round(t, 3), vo_dur=d, start=round(t - (0.15 if key == "hook" else 0.0), 3),
                         end=round(t + slot, 3)))
        t += slot
    rows[0]["start"] = 0.0
    for i in range(len(rows) - 1):
        rows[i]["end"] = rows[i + 1]["start"]
    outro = dict(key="outro", start=rows[-1]["end"], end=rows[-1]["end"] + OUTRO[2])
    rows[-1]["end"] = outro["start"]
    shots = []
    for r in rows:
        cur = r["start"]
        for sc, t0, share in CLIPS[r["key"]]:
            dur = (r["end"] - r["start"]) * share
            shots.append(dict(line=r["key"], scene=sc, t0=t0, start=round(cur, 3), dur=round(dur, 3)))
            cur += dur
    shots.append(dict(line="outro", scene=OUTRO[0], t0=OUTRO[1], start=round(outro["start"], 3), dur=OUTRO[2]))
    total = outro["end"]
    return rows, shots, total


def render_shot(args):
    i, sh = args
    from render.core import Ctx
    import render_video as rv
    ctx = Ctx(W, H)
    out = f"{WORK}/shot{i:02d}.npy"
    n = int(round(sh["dur"] * FPS)) + 1
    path = f"{WORK}/shot{i:02d}.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "fast", "-crf", "10", "-pix_fmt", "yuv420p", "-threads", "1", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(n):
        img = rv.render_scene_frame(sh["scene"], ctx, sh["t0"] + f / FPS, f)
        p.stdin.write((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    print("shot", i, sh["line"], "scene", sh["scene"], n, "frames", flush=True)
    return i


def render_all():
    assert os.environ.get("NO_TEXT"), "run with NO_TEXT=1 for clean plates"
    rows, shots, total = plan()
    os.makedirs(WORK, exist_ok=True)
    json.dump(dict(rows=rows, shots=shots, total=total), open(f"{WORK}/plan.json", "w"), indent=1)
    heavy = {7, 14, 20, 12}
    order = sorted(enumerate(shots), key=lambda x: (x[1]["scene"] not in heavy, x[0]))
    with Pool(4) as pool:
        for _ in pool.imap_unordered(render_shot, order):
            pass


# ------------------------------------------------------------------ captions
FONT = None


def font(size, weight="Black"):
    from render.core import font_path
    return ImageFont.truetype(font_path(weight, True), size)


def caption_groups(rows):
    """2-3 word chunks timed proportionally to characters within each spoken line."""
    out = []
    for r in rows:
        words = r["text"].replace("...", "…").split()
        groups, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) == 3 or w.endswith((".", ",", "?", "…")) or (len(cur) == 2 and len(" ".join(cur)) > 12):
                groups.append(" ".join(cur)); cur = []
        if cur:
            groups.append(" ".join(cur))
        tot = sum(len(g) + 2 for g in groups)
        t = r["vo_start"]
        for g in groups:
            d = r["vo_dur"] * (len(g) + 2) / tot
            out.append((t, t + d, g))
            t += d
    return out


KEYWORDS = {"seven", "years", "real.", "black", "hole.", "light", "time", "GPS", "2015,", "colliding,", "2019,", "photographed", "inside…",
            "never", "Interstellar", "Nobody", "knows.", "Yet.", "back", "slows", "ripples"}


def draw_caption(img, text, age):
    """Big bold Shorts caption with a pop-in scale animation; keywords in gold."""
    pop = 1.0 + 0.18 * max(0.0, 1 - age / 0.12)
    size = int(92 * pop)
    f = font(size)
    words = text.upper().split()
    widths = [f.getlength(w + " ") for w in words]
    total = sum(widths)
    max_w = W * 0.84
    lines, cur, cw = [], [], 0
    for w, ww in zip(words, widths):
        if cw + ww > max_w and cur:
            lines.append(cur); cur, cw = [], 0
        cur.append((w, ww)); cw += ww
    lines.append(cur)
    d = ImageDraw.Draw(img)
    y = H * 0.66 - (len(lines) - 1) * size * 0.6
    for ln in lines:
        lw = sum(ww for _, ww in ln)
        x = (W - lw) / 2
        for w, ww in ln:
            col = (255, 198, 60) if w.lower() in {k.lower() for k in KEYWORDS} else (255, 255, 255)
            d.text((x, y), w, font=f, fill=col, stroke_width=9, stroke_fill=(0, 0, 0), anchor="lm")
            x += ww
        y += size * 1.2


def edit():
    meta = json.load(open(f"{WORK}/plan.json"))
    rows, shots, total = meta["rows"], meta["shots"], meta["total"]
    caps = caption_groups(rows)
    hit_times = [r["start"] for r in rows if r["key"] in HITS]
    nfr = int(round(total * FPS))
    out_mp4 = f"{WORK}/short_picture.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", out_mp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    caps_open = {}
    readers = {}
    for fi in range(nfr):
        t = fi / FPS
        k = max(i for i, s in enumerate(shots) if s["start"] <= t + 1e-6)
        sh = shots[k]
        if k not in readers:
            for old in list(readers):
                readers[old].release(); del readers[old]
            readers[k] = cv2.VideoCapture(f"{WORK}/shot{k:02d}.mp4")
        ok, fr = readers[k].read()
        if not ok:
            fr = last
        last = fr
        img = fr[:, :, ::-1].astype(np.float32) / 255
        local = t - sh["start"]
        # punch-in on hard hits, gentle push elsewhere
        hit = any(abs(sh["start"] - h) < 1e-3 for h in hit_times)
        z = 1.0 + (0.10 * np.exp(-local / 0.22) if hit else 0.0) + 0.02 * local / max(sh["dur"], 0.1)
        if z > 1.001:
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
            img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if hit:   # white flash
            img = img + (1 - img) * 0.85 * np.exp(-local / 0.07)
        # quick dip to black before the outro and at the very end
        if sh["line"] == "outro":
            img *= np.clip((total - t) / 0.6, 0, 1)
        pil = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
        # hook title (first beat): the question that keeps people watching
        if t < 3.7:
            d = ImageDraw.Draw(pil)
            a = min(1, t / 0.15)
            d.text((W / 2, H * 0.185), "1 HOUR", font=font(150), fill=(255, 255, 255, int(255 * a)), stroke_width=12,
                   stroke_fill=(0, 0, 0), anchor="mm")
            d.text((W / 2, H * 0.265), "= 7 YEARS?", font=font(130), fill=(255, 198, 60, int(255 * a)), stroke_width=12,
                   stroke_fill=(0, 0, 0), anchor="mm")
        for (c0, c1, g) in caps:
            if c0 <= t < c1:
                draw_caption(pil, g, t - c0)
        if sh["line"] == "outro":
            d = ImageDraw.Draw(pil)
            a = int(255 * min(1, (t - sh["start"]) / 0.3))
            d.text((W / 2, H * 0.44), "THE REAL SCIENCE OF", font=font(64, "Bold"), fill=(235, 235, 235, a), stroke_width=6, stroke_fill=(0, 0, 0), anchor="mm")
            d.text((W / 2, H * 0.50), "INTERSTELLAR", font=font(120), fill=(255, 255, 255, a), stroke_width=10, stroke_fill=(0, 0, 0), anchor="mm")
            d.text((W / 2, H * 0.58), "FULL VIDEO ON THE CHANNEL", font=font(52, "Bold"), fill=(255, 198, 60, a), stroke_width=6, stroke_fill=(0, 0, 0), anchor="mm")
        p.stdin.write(np.asarray(pil.convert("RGB")).tobytes())
    p.stdin.close(); p.wait()
    audio(rows, shots, total)
    final = f"{ROOT}/output/Interstellar_Short_1080x1920.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out_mp4, "-i", f"{WORK}/short_mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", final], check=True)
    final4k = f"{ROOT}/output/Interstellar_Short_4K_2160x3840.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out_mp4, "-i", f"{WORK}/short_mix.wav", "-map", "0:v", "-map", "1:a",
                    "-vf", "scale=2160:3840:flags=lanczos,unsharp=5:5:0.3", "-c:v", "libx264", "-preset", "medium", "-b:v", "16M",
                    "-maxrate", "22M", "-bufsize", "32M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
                    "-shortest", final4k], check=True)
    print("done", final, final4k, "duration", total)


# ------------------------------------------------------------------ audio
def lp(x, f):
    return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x, axis=0)


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)


def impact(rng):
    n = int(3.0 * SR); t = np.arange(n) / SR
    f = 30 + 70 * np.exp(-t * 7)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    crack = lp(rng.standard_normal(n), 2500) * np.exp(-t * 14) * 0.9
    tail = lp(rng.standard_normal(n), 600) * np.exp(-t * 2.2) * 0.35
    s = boom * 1.0 + crack + tail
    return np.stack([s, s * 0.97], 1).astype(np.float32)


def riser(rng, dur=0.9):
    n = int(dur * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    out = np.zeros(n)
    for k in range(8):   # stepped filter sweep
        a, b = int(k * n / 8), int((k + 1) * n / 8)
        lo = 200 + 600 * k; out[a:b] = bp(noise, lo, lo * 3)[a:b]
    s = out * (t / dur) ** 2.2 * 0.8
    return np.stack([s, s], 1).astype(np.float32)


def tick(rng):
    n = int(0.03 * SR); t = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 2000, 6000) * np.exp(-t * 300) * 2.5
    return np.stack([s, s], 1).astype(np.float32)


def place(buf, sig, t0, g=1.0):
    i = int(t0 * SR)
    if i < 0:
        sig = sig[-i:]; i = 0
    n = min(len(sig), len(buf) - i)
    if n > 0:
        buf[i:i + n] += sig[:n] * g


def audio(rows, shots, total):
    rng = np.random.default_rng(5)
    N = int((total + 0.5) * SR)
    score, _ = sf.read(f"{ROOT}/output/Original_Cinematic_Piano.wav", dtype="float32")
    sfx, _ = sf.read(f"{ROOT}/work/sfx.wav", dtype="float32")
    music = np.zeros((N, 2), np.float32)
    marks = [(r["start"], MUSIC[r["key"]]) for r in rows if r["key"] in MUSIC] + [(shots[-1]["start"], MUSIC["outro"])]
    marks.sort()
    xf = int(0.25 * SR)
    for i, (t0, src) in enumerate(marks):
        t1 = marks[i + 1][0] if i + 1 < len(marks) else total + 0.5
        n = int((t1 - t0) * SR) + xf
        seg = score[int(src * SR): int(src * SR) + n].copy()
        if len(seg) < n:
            seg = np.pad(seg, ((0, n - len(seg)), (0, 0)))
        ramp = np.linspace(0, 1, xf)[:, None]
        seg[:xf] *= ramp; seg[-xf:] *= ramp[::-1]
        place(music, seg, t0 - 0.125)
    music /= max(1e-6, np.percentile(np.abs(music), 99.5)) / 0.5
    # narration
    vo = np.zeros((N, 2), np.float32)
    for r in rows:
        a, _ = sf.read(f"{WORK}/vo_{r['key']}.wav", dtype="float32")
        place(vo, np.stack([a, a], 1), r["vo_start"])
    vo /= max(1e-6, np.max(np.abs(vo))) / 0.9
    # sidechain duck
    env = np.abs(vo[:, 0])
    env = sosfilt(butter(1, 4, "low", fs=SR, output="sos"), env)
    env = np.clip(env / (np.percentile(env[env > 1e-4], 50) + 1e-9), 0, 1)
    env = sosfilt(butter(1, 1.2, "low", fs=SR, output="sos"), env)
    duck = 10 ** (-7 * env / 20)
    fx = np.zeros((N, 2), np.float32)
    for r in rows:
        if r["key"] in HITS:
            place(fx, impact(rng), r["start"], 0.55)
            if r["start"] > 1:
                place(fx, riser(rng), r["start"] - 0.9, 0.35)
    place(fx, impact(rng), shots[-1]["start"], 0.45)
    # hook: ocean wave impact under the first line, ticking clock under the 'time' line
    place(fx, sfx[int(98.6 * SR): int(102.6 * SR)], 0.0, 1.4)
    trow = next(r for r in rows if r["key"] == "time")
    for k in range(int((trow["end"] - trow["start"]) / 0.5) + 1):
        place(fx, tick(rng), trow["start"] + k * 0.5, 0.25 if k % 2 == 0 else 0.15)
    # gravitational-wave chirp sonification aligned with the merger flash in the ligo shot (merger at scene t=6.2)
    lrow = next(s for s in shots if s["line"] == "ligo")
    merge_t = lrow["start"] + (6.2 - lrow["t0"])
    place(fx, sfx[int(134.2 * SR): int(138.5 * SR)], merge_t - (138.2 - 134.2), 1.6)
    # silence beat before 'fall' for drama
    frow = next(r for r in rows if r["key"] == "fall")
    i0, i1 = int((frow["start"] - 0.35) * SR), int(frow["start"] * SR)
    music[i0:i1] *= np.linspace(1, 0.05, i1 - i0)[:, None]
    mix = music * 0.6 * duck[:, None] + vo + fx * 0.8
    mix[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))[:, None]
    raw = f"{WORK}/short_raw.wav"
    sf.write(raw, mix / np.max(np.abs(mix)) * 0.7, SR, subtype="FLOAT")
    pp = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-2.5:LRA=9:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True)
    js = json.loads(pp.stderr[pp.stderr.rindex("{"): pp.stderr.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-2.5:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample=192000,"
          "alimiter=limit=0.70:attack=1:release=60:level=disabled,aresample=48000")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ar", "48000", "-c:a", "pcm_s24le", f"{WORK}/short_mix.wav"], check=True)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "plan"
    if mode == "plan":
        r, s, tot = plan(); print(json.dumps(s, indent=1)); print("total", tot)
    elif mode == "render":
        render_all()
    elif mode == "edit":
        edit()
