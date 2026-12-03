#!/usr/bin/env python3
"""
THE MAGNETIC MONSTERS: 20-minute documentary assembly pipeline.

Runs locally with FFmpeg + Pillow + NumPy. It makes no AI/API calls.

    python build_documentary.py plan              # validate, write generation_queue.csv + timeline.edl
    python build_documentary.py render            # full 1080p master
    python build_documentary.py render --preview  # fast 640x360 check render
    python build_documentary.py render --only shot_01 shot_02   # render just some shots

Footage lookup for every sub-shot (first match wins):
    assets/<sub_id>.mp4   e.g. assets/shot_01_b.mp4  (one generated 5-10 s clip)
    assets/<shot_id>.mp4  e.g. assets/shot_01.mp4    (one clip covering the whole shot)
    otherwise a starfield placeholder is generated in build_temp/ (never in assets/)

Audio (optional): assets/voiceover.(wav|mp3), assets/ambient_music.(wav|mp3)
"""
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SHOT_LIST = os.path.join(HERE, "shot_list.json")
ASSETS_DIR = os.path.join(HERE, "assets")
BUILD_DIR = os.path.join(HERE, "build_temp")
OUTPUT_VIDEO = os.path.join(HERE, "magnetar_documentary_20min.mp4")
OUTPUT_PREVIEW = os.path.join(HERE, "magnetar_documentary_preview.mp4")
OUTPUT_EDL = os.path.join(HERE, "timeline.edl")
OUTPUT_QUEUE = os.path.join(HERE, "generation_queue.csv")

MIN_CLIP, MAX_CLIP = 5, 10   # what current video models can generate in one pass
ACT_FADE = 1.0               # fade to/from black only at act boundaries
HUD_FADE = 0.6


# ==============================================================================
# 1. SHOT LIST
# ==============================================================================
def split_duration(total, parts):
    """Split integer seconds into near-equal integer parts, longest first."""
    base, extra = divmod(total, parts)
    return [base + 1 if i < extra else base for i in range(parts)]


def load_project():
    with open(SHOT_LIST, encoding="utf-8") as f:
        project = json.load(f)

    shots, cursor, errors = [], 0, []
    for act_idx, act in enumerate(project["acts"]):
        for pos, shot in enumerate(act["shots"]):
            sid, dur = shot["id"], shot["end"] - shot["start"]
            if shot["start"] != cursor:
                errors.append(f"{sid}: starts at {shot['start']}s, expected {cursor}s (gap/overlap)")
            cursor = shot["end"]
            pieces = split_duration(dur, len(shot["sub_shots"]))
            for p in pieces:
                if not MIN_CLIP <= p <= MAX_CLIP:
                    errors.append(f"{sid}: sub-shot length {p}s outside {MIN_CLIP}-{MAX_CLIP}s; "
                                  f"add or remove sub_shots")
            t = shot["start"]
            subs = []
            for i, (prompt, p) in enumerate(zip(shot["sub_shots"], pieces)):
                subs.append({"id": f"{sid}_{chr(97 + i)}", "start": t, "duration": p, "prompt": prompt})
                t += p
            shots.append({**shot, "act": act_idx, "act_name": act["name"], "duration": dur,
                          "first_in_act": pos == 0, "last_in_act": pos == len(act["shots"]) - 1,
                          "subs": subs})

    if cursor != project["runtime_seconds"]:
        errors.append(f"timeline ends at {cursor}s, expected {project['runtime_seconds']}s")
    if errors:
        sys.exit("Shot list errors:\n  " + "\n  ".join(errors))
    return project, shots


# ==============================================================================
# 2. PLAN OUTPUTS: generation queue + EDL
# ==============================================================================
def export_queue(project, shots):
    gen = project["generation"]
    with open(OUTPUT_QUEUE, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["order", "file_name", "shot", "act", "timeline_in", "slot_seconds",
                    "generate_seconds", "aspect_ratio", "prompt", "negative_prompt"])
        n = 0
        for shot in shots:
            for sub in shot["subs"]:
                n += 1
                gen_len = MIN_CLIP if sub["duration"] <= MIN_CLIP else MAX_CLIP
                w.writerow([n, f"{sub['id']}.mp4", shot["id"], shot["act_name"], tc(sub["start"], 24),
                            sub["duration"], gen_len, gen["aspect_ratio"],
                            f"{sub['prompt']}. {gen['style_lock']}", gen["negative_prompt"]])
    print(f"[plan] {n} clips to generate -> {os.path.relpath(OUTPUT_QUEUE)}")


def tc(seconds, fps):
    frames = int(round(seconds * fps))
    s, fr = divmod(frames, fps)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}:{fr:02d}"


def export_edl(project, shots):
    fps = project["fps"]
    with open(OUTPUT_EDL, "w", encoding="utf-8") as f:
        f.write("TITLE: THE_MAGNETIC_MONSTERS_20MIN\nFCM: NON-DROP FRAME\n\n")
        n = 0
        for shot in shots:
            for sub in shot["subs"]:
                n += 1
                d = sub["duration"]
                f.write(f"{n:03d}  AX       V     C        {tc(0, fps)} {tc(d, fps)} "
                        f"{tc(sub['start'], fps)} {tc(sub['start'] + d, fps)}\n")
                f.write(f"* FROM CLIP NAME: {sub['id']}.mp4\n")
                if shot["hud"] or shot["title"]:
                    f.write(f"* COMMENT: GFX {shot['title'] or shot['hud']}\n")
                f.write("\n")
    print(f"[plan] EDL with {n} events -> {os.path.relpath(OUTPUT_EDL)}")


# ==============================================================================
# 3. GRAPHICS
# ==============================================================================
def load_font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_tracked(draw, xy, text, font, fill, tracking):
    """Draw text with letter spacing (tracking in px)."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking


def tracked_width(draw, text, font, tracking):
    return sum(draw.textlength(ch, font=font) for ch in text) + tracking * (len(text) - 1)


def create_hud_overlay(shot, out_png, w, h):
    """Transparent PNG: centred title card or lower-left telemetry HUD."""
    s = w / 1920
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    if shot["title"]:
        font = load_font(int(70 * s))
        track = int(18 * s)
        tw = tracked_width(draw, shot["title"], font, track)
        asc, desc = font.getmetrics()
        x, y = (w - tw) / 2, (h - asc) / 2
        # soft shadow for legibility over bright footage
        shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw_tracked(ImageDraw.Draw(shadow), (x, y), shot["title"], font, (0, 0, 0, 200), track)
        img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(10 * s)))
        draw = ImageDraw.Draw(img)
        draw_tracked(draw, (x, y), shot["title"], font, (240, 248, 255, 250), track)
        line_y = y + asc + desc + int(22 * s)
        draw.line([(w / 2 - 120 * s, line_y), (w / 2 + 120 * s, line_y)],
                  fill=(29, 155, 240, 200), width=max(1, int(2 * s)))

    if shot["hud"]:
        font = load_font(int(24 * s), bold=False)
        track = int(3 * s)
        x, y = int(80 * s), h - int(105 * s)
        tw = tracked_width(draw, shot["hud"], font, track)
        pad = int(14 * s)
        panel = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(panel).rectangle([x - pad, y - pad - 14 * s, x + tw + pad, y + 34 * s],
                                        fill=(3, 6, 12, 120))
        img = Image.alpha_composite(img, panel.filter(ImageFilter.GaussianBlur(6 * s)))
        draw = ImageDraw.Draw(img)
        draw.line([(x, y - 12 * s), (x + min(tw, 360 * s), y - 12 * s)],
                  fill=(29, 155, 240, 220), width=max(1, int(2 * s)))
        draw_tracked(draw, (x, y), shot["hud"], font, (186, 230, 253, 235), track)

    img.save(out_png)


def create_placeholder(sub_id, duration, out_mp4, w, h, fps, preset):
    """Deterministic soft starfield with a slow, jitter-free push-in."""
    rng = np.random.default_rng(zlib.crc32(sub_id.encode()))
    W, H = w * 2, h * 2                                   # oversample to avoid zoom jitter
    canvas = np.zeros((H, W, 3), dtype=np.float32)
    canvas[:] = (4, 6, 11)
    yy, xx = np.mgrid[0:H, 0:W]
    # faint nebula haze
    for _ in range(3):
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(0.25, 0.6) * W
        tint = rng.choice([(20, 40, 80), (50, 20, 70), (10, 50, 60)])
        g = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))[..., None]
        canvas += g * np.array(tint, dtype=np.float32) * 0.12
    canvas += rng.normal(0, 0.8, canvas.shape)           # dither: prevents banding in the haze
    img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(img)
    for _ in range(int(900 * w / 1920)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        b = rng.uniform(0.35, 1.0) ** 2.2
        rad = 0.9 + 2.4 * b
        col = tuple(int(c * (0.4 + 0.6 * b)) for c in rng.choice([(255, 244, 230), (210, 225, 255), (255, 255, 255)]))
        draw.ellipse([x - rad, y - rad, x + rad, y + rad], fill=col)
    img = img.filter(ImageFilter.GaussianBlur(0.8))
    bg = os.path.join(BUILD_DIR, "placeholders", f"{sub_id}.png")
    img.save(bg)

    frames = int(round(duration * fps))
    vf = (f"zoompan=z='1+0.06*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
          f":d={frames}:s={w}x{h}:fps={fps},format=yuv420p")
    run(["ffmpeg", "-y", "-i", bg, "-vf", vf, "-frames:v", str(frames),
         "-c:v", "libx264", "-preset", preset, "-crf", "18", out_mp4])


# ==============================================================================
# 4. RENDER
# ==============================================================================
def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        sys.exit(f"FFmpeg failed:\n{' '.join(cmd)}\n\n{r.stderr[-2000:]}")


def stale(out, *sources):
    return not os.path.exists(out) or any(os.path.getmtime(s) > os.path.getmtime(out) for s in sources)


def encode_args(preset):
    return ["-c:v", "libx264", "-preset", preset, "-crf", "17", "-pix_fmt", "yuv420p",
            "-x264-params", "aq-mode=3", "-an"]     # aq-mode 3 limits banding in dark gradients


def normalize_clip(src, start, duration, out, w, h, fps, preset):
    """Fit any source clip to the timeline slot: scale/crop, conform fps, hold last frame if short."""
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1,"
          f"fps={fps},tpad=stop_mode=clone:stop_duration={duration},setpts=PTS-STARTPTS")
    run(["ffmpeg", "-y", "-ss", f"{start}", "-i", src, "-vf", vf, "-frames:v", str(int(round(duration * fps))),
         *encode_args(preset), out])


def render_shot(shot, w, h, fps, preset, tag):
    shot_dir = os.path.join(BUILD_DIR, tag, shot["id"])
    os.makedirs(shot_dir, exist_ok=True)
    whole = os.path.join(ASSETS_DIR, f"{shot['id']}.mp4")
    parts = []
    for sub in shot["subs"]:
        own = os.path.join(ASSETS_DIR, f"{sub['id']}.mp4")
        norm = os.path.join(shot_dir, f"{sub['id']}.mp4")
        if os.path.exists(own):
            src, offset, label = own, 0, "asset"
        elif os.path.exists(whole):
            src, offset, label = whole, sub["start"] - shot["start"], "shot asset"
        else:
            src = os.path.join(BUILD_DIR, "placeholders", f"{sub['id']}_{w}x{h}.mp4")
            if not os.path.exists(src):
                create_placeholder(sub["id"], sub["duration"], src, w, h, fps, preset)
            offset, label = 0, "placeholder"
        if stale(norm, src):
            normalize_clip(src, offset, sub["duration"], norm, w, h, fps, preset)
        parts.append(norm)
        print(f"    {sub['id']}  {sub['duration']:>2}s  {label}")

    concat = os.path.join(shot_dir, "parts.txt")
    with open(concat, "w", encoding="utf-8") as f:
        f.writelines(f"file '{p}'\n" for p in parts)

    hud = os.path.join(shot_dir, "hud.png")
    create_hud_overlay(shot, hud, w, h)

    d = shot["duration"]
    gfx = (f"[1:v]format=rgba,fade=t=in:st=0.4:d={HUD_FADE}:alpha=1,"
           f"fade=t=out:st={d - 0.4 - HUD_FADE}:d={HUD_FADE}:alpha=1[g];"
           f"[0:v][g]overlay=0:0:format=auto")
    if shot["first_in_act"]:
        gfx += f",fade=t=in:st=0:d={ACT_FADE}"
    if shot["last_in_act"]:
        gfx += f",fade=t=out:st={d - ACT_FADE}:d={ACT_FADE}"
    gfx += ",format=yuv420p[out]"

    out = os.path.join(BUILD_DIR, tag, f"{shot['id']}_final.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat,
         "-loop", "1", "-framerate", str(fps), "-t", str(d), "-i", hud,
         "-filter_complex", gfx, "-map", "[out]", "-frames:v", str(d * fps),
         *encode_args(preset), out])
    return out


def find_audio(name):
    for ext in ("wav", "flac", "mp3", "m4a"):
        p = os.path.join(ASSETS_DIR, f"{name}.{ext}")
        if os.path.exists(p):
            return p
    return None


def assemble_master(segments, total, out):
    concat = os.path.join(os.path.dirname(segments[0]), "master.txt")
    with open(concat, "w", encoding="utf-8") as f:
        f.writelines(f"file '{s}'\n" for s in segments)

    vo, music = find_audio("voiceover"), find_audio("ambient_music")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat]
    fade_st = total - 6
    if vo and music:
        print("[master] voiceover + music (sidechain-ducked), loudness -14 LUFS")
        cmd += ["-i", vo, "-stream_loop", "-1", "-i", music, "-filter_complex",
                f"[1:a]aresample=48000,apad,asplit=2[vo][key];"
                f"[2:a]aresample=48000,volume=0.5,afade=t=out:st={fade_st}:d=6[m];"
                f"[m][key]sidechaincompress=threshold=0.03:ratio=8:attack=25:release=500[duck];"
                f"[vo][duck]amix=inputs=2:duration=longest:normalize=0,"
                f"loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                "-map", "0:v", "-map", "[a]"]
    elif vo or music:
        src = vo or music
        print(f"[master] single audio track: {os.path.basename(src)}")
        loop = [] if vo else ["-stream_loop", "-1"]
        cmd += [*loop, "-i", src, "-filter_complex",
                f"[1:a]aresample=48000,apad,afade=t=out:st={fade_st}:d=6,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                "-map", "0:v", "-map", "[a]"]
    else:
        print("[master] silent picture master (add assets/voiceover.wav to mix audio)")
        cmd += ["-map", "0:v"]
    cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", str(total),
            "-movflags", "+faststart", out]
    run(cmd)


# ==============================================================================
# 5. CLI
# ==============================================================================
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["plan", "render"])
    ap.add_argument("--preview", action="store_true", help="fast 640x360 render")
    ap.add_argument("--only", nargs="+", metavar="SHOT_ID", help="render only these shots (no master)")
    args = ap.parse_args()

    if not shutil.which("ffmpeg") and args.command == "render":
        sys.exit("FFmpeg not found on PATH.")

    project, shots = load_project()
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(os.path.join(BUILD_DIR, "placeholders"), exist_ok=True)
    export_queue(project, shots)
    export_edl(project, shots)
    if args.command == "plan":
        return

    fps = project["fps"]
    if args.preview:
        w, h, preset, tag, out = 640, 360, "veryfast", "preview", OUTPUT_PREVIEW
    else:
        (w, h), preset, tag, out = project["resolution"], "slow", "full", OUTPUT_VIDEO

    todo = [s for s in shots if not args.only or s["id"] in args.only]
    if args.only and len(todo) != len(args.only):
        sys.exit(f"Unknown shot id in --only: {set(args.only) - {s['id'] for s in todo}}")

    segments = []
    for shot in todo:
        print(f"[render] {shot['id']} ({shot['duration']}s) {shot['title'] or shot['hud']}")
        segments.append(render_shot(shot, w, h, fps, preset, tag))

    if args.only:
        print("Rendered shots:\n  " + "\n  ".join(os.path.relpath(s) for s in segments))
        return
    assemble_master(segments, project["runtime_seconds"], out)
    print(f"Done -> {os.path.relpath(out)}")


if __name__ == "__main__":
    main()
