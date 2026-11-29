"""Generate English narration with Kokoro (Apache-2.0, offline ONNX) and fit it to the timeline.

Outputs: output/English_Narration.wav (48 kHz stereo), output/English_Subtitles.srt,
work/narration_timing.json (per-line start/end used by the renderer and the mixer).
"""
import json, os, re, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, os.path.dirname(__file__))
from timeline import SCENES, DURATION

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.environ.get("KOKORO_MODEL", "/opt/kokoro/kokoro-v1.0.onnx")
VOICES = os.environ.get("KOKORO_VOICES", "/opt/kokoro/voices-v1.0.bin")
VOICE_MIX = {"am_michael": 0.7, "am_onyx": 0.3}   # calm, deep US-English blend
SR = 48000


def trim(x, thr=0.004):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    return x[max(0, idx[0] - 240): idx[-1] + 2400]


def synth(k, style, text, speed):
    a, sr = k.create(text, voice=style, speed=speed, lang="en-us")
    a = trim(a.astype(np.float32))
    return resample_poly(a, SR, sr).astype(np.float32)


def fmt(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def wrap2(text, width=42):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


def main():
    from kokoro_onnx import Kokoro
    k = Kokoro(MODEL, VOICES)
    style = sum(w * k.get_voice_style(v) for v, w in VOICE_MIX.items())
    track = np.zeros(int(DURATION * SR), np.float32)
    timing, prev_end = [], 0.0
    os.makedirs(f"{ROOT}/work/vo", exist_ok=True)
    for s in SCENES:
        # target: line fits inside the scene, leaving a small head and tail
        budget = s["end"] - s["start"] - 0.55
        speed = 0.92
        a = synth(k, style, s["vo"], speed)
        while len(a) / SR > budget and speed < 1.2:
            speed = round(speed + 0.03, 3)
            a = synth(k, style, s["vo"], speed)
        start = max(s["start"] + 0.3, prev_end + 0.25)
        if s["n"] == 1:
            start = 1.2            # let the opening breathe in darkness first
        dur = len(a) / SR
        if start + dur > s["end"] + 0.35:   # allow a small L-cut, never more
            start = max(prev_end + 0.15, s["end"] + 0.35 - dur)
        i0 = int(start * SR)
        track[i0:i0 + len(a)] += a[: len(track) - i0]
        sf.write(f"{ROOT}/work/vo/scene{s['n']:02d}.wav", a, SR)
        prev_end = start + dur
        timing.append(dict(scene=s["n"], start=round(start, 3), end=round(prev_end, 3),
                           speed=speed, words=len(s["vo"].split()),
                           wpm=round(len(s["vo"].split()) / dur * 60, 1), text=s["vo"]))
        print(f"scene {s['n']:2d}  speed {speed:.2f}  {dur:5.2f}s  {timing[-1]['wpm']} wpm  start {start:6.2f}")
    peak = np.max(np.abs(track))
    track *= 0.89 / peak
    sf.write(f"{ROOT}/output/English_Narration.wav", np.stack([track, track], 1), SR, subtype="PCM_24")
    json.dump(timing, open(f"{ROOT}/work/narration_timing.json", "w"), indent=1)

    # subtitles: split each line into sentence chunks, time proportional to characters
    cues = []
    for t in timing:
        chunks = [c.strip() for c in re.split(r"(?<=[.?!])\s+", t["text"]) if c.strip()]
        split = []
        for c in chunks:   # break long sentences at a comma to respect the 2-line limit
            if len(c) > 84 and "," in c:
                p = c.find(",", len(c) // 3)
                split += [c[: p + 1], c[p + 1:].strip()]
            else:
                split.append(c)
        total = sum(len(c) for c in split)
        cur = t["start"]
        for c in split:
            d = (t["end"] - t["start"]) * len(c) / total
            cues.append((cur, cur + d, wrap2(c)[:2]))
            cur += d
    with open(f"{ROOT}/output/English_Subtitles.srt", "w") as f:
        for i, (a, b, lines) in enumerate(cues, 1):
            f.write(f"{i}\n{fmt(a)} --> {fmt(b)}\n" + "\n".join(lines) + "\n\n")
    print("cues", len(cues))


if __name__ == "__main__":
    main()
