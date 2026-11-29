"""Procedural sound design + final mix.

SFX are synthesized from noise and oscillators (no samples). External 'space sounds'
are cinematic sonification, not literal sound in vacuum.
Mix: music ducked under narration (side-chain envelope), loudness normalised to
-14 LUFS integrated with -1 dBTP true-peak ceiling (ffmpeg loudnorm, two-pass).
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
N = 240 * SR
rng = np.random.default_rng(99)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def env(t0, t1, a=0.5, r=0.8):
    e = np.zeros(N, np.float32)
    i0, i1 = int(t0 * SR), int(t1 * SR)
    seg = np.arange(i1 - i0) / SR
    d = t1 - t0
    e[i0:i1] = np.clip(seg / a, 0, 1) * np.clip((d - seg) / r, 0, 1)
    return e


def place(track, sig, t0, gain=1.0):
    i0 = int(t0 * SR)
    n = min(len(sig), N - i0)
    track[i0:i0 + n] += sig[:n] * gain


def sfx():
    L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)
    t = np.arange(N) / SR
    noise = rng.standard_normal(N).astype(np.float32)
    # sub-bass swells under black hole reveals
    sub = np.sin(2 * np.pi * 32 * t + 0.6 * np.sin(2 * np.pi * 0.11 * t)).astype(np.float32)
    for t0, t1, g in [(0.5, 8.5, 0.30), (71.5, 81, 0.32), (84, 90, 0.15), (155.5, 167.5, 0.30), (228, 232.5, 0.18)]:
        e = env(t0, t1, 2.5, 3.0); L += sub * e * g; R += sub * e * g
    # spacecraft mechanical vibration (hum + harmonics + filtered rumble) during the tunnel and the descent
    hum = (np.sin(2 * np.pi * 55 * t) * 0.5 + np.sin(2 * np.pi * 110.7 * t) * 0.25 + np.sin(2 * np.pi * 166 * t) * 0.1).astype(np.float32)
    rum = lp(noise, 180) * 3
    for t0, t1, g in [(66, 72.5, 0.12), (156, 164, 0.08)]:
        e = env(t0, t1, 1.5, 1.2); L += (hum + rum) * e * g; R += (hum * 0.9 + rum) * e * g
    # tunnel whoosh rising
    wh = bp(noise, 300, 3000) * env(68.5, 72.4, 3.0, 0.4) * np.clip((t - 68.5) / 3.9, 0, 1)
    L += wh * 0.25; R += wh * 0.25
    # ocean: low rumble + breaking-wave impacts (Miller's planet)
    ocean = lp(noise, 400) * 2.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.12 * t))
    e = env(95.6, 108.6, 1.0, 1.5); L += ocean * e * 0.25; R += np.roll(ocean, 900) * e * 0.25
    for ti in (99.0, 103.5, 107.2):
        n = int(2.5 * SR); k = np.arange(n) / SR
        imp = (lp(rng.standard_normal(n).astype(np.float32), 900) * 3 * np.exp(-k * 1.6) * np.clip(k / 0.05, 0, 1)
               + np.sin(2 * np.pi * 40 * k) * np.exp(-k * 3) * 0.6)
        place(L, imp, ti, 0.35); place(R, imp, ti + 0.01, 0.35)
    # clock ticks (time dilation, watch)
    tick = np.zeros(int(0.03 * SR), np.float32); kk = np.arange(len(tick)) / SR
    tick[:] = bp(rng.standard_normal(len(tick)).astype(np.float32), 2000, 6000) * np.exp(-kk * 300) * 3
    for ts in np.arange(97.0, 120.0, 1.0):
        place(L, tick, ts, 0.10 if ts < 108 else 0.16); place(R, tick, ts, 0.10 if ts < 108 else 0.16)
    for ts in np.arange(108.6, 118.8, 0.125):                    # far clock racing
        place(R, tick, ts, 0.05)
    morse = [0.25, 0.25, 0.75, 0.25, 0.75, 0.75, 0.25, 0.25, 0.25]
    tt = 208.0
    while tt < 215.5:
        acc = 0
        for i, p in enumerate(morse):
            if i % 2 == 0:
                place(L, tick, tt + acc, 0.14); place(R, tick, tt + acc, 0.14)
            acc += p
        tt += sum(morse) + 1.0
    # radio interference (atomic clocks / GPS, telescopes)
    for t0, t1 in [(127.0, 131.0), (144.2, 148.0)]:
        e = env(t0, t1, 0.4, 0.8)
        hiss = bp(noise, 1500, 5000) * 0.6
        crackle = (rng.uniform(0, 1, N) > 0.9993).astype(np.float32) * rng.standard_normal(N).astype(np.float32) * 2
        tone = np.sin(2 * np.pi * (900 + 60 * np.sin(2 * np.pi * 0.7 * t)) * t) * 0.15
        L += (hiss + crackle + tone) * e * 0.10; R += (hiss + np.roll(crackle, 300) + tone) * e * 0.10
    # gravitational-wave chirp sonification (illustrative): 35 -> 250 Hz, merger at 138.2 s
    tm = 132.0 + 6.2
    seg = (t > tm - 4.0) & (t < tm + 0.3)
    tau = np.clip(tm - t, 1e-3, None)
    f = np.clip(35 * (tau / 0.6) ** (-3 / 8), 35, 250)
    ph = np.cumsum(2 * np.pi * f / SR)
    ch = np.sin(ph) * (f / 250) ** 0.66 * seg * np.where(t < tm, 1, np.exp(-(t - tm) * 20))
    L += ch.astype(np.float32) * 0.22; R += ch.astype(np.float32) * 0.22
    # spacesuit breathing (event horizon) — filtered noise in a slow rhythm
    br_env = np.clip(np.sin(2 * np.pi * 0.23 * (t - 168)), 0, 1) ** 2 * env(168.4, 179.5, 1.0, 1.5)
    br = bp(noise, 250, 1800) * br_env
    L += br * 0.16; R += br * 0.16
    # soft gravitational 'whoosh' under the tesseract reveal and the final pullback
    for t0, t1 in [(180, 184.5), (231, 236)]:
        e = env(t0, t1, 1.5, 2.0)
        w = bp(noise, 80, 600) * 2
        L += w * e * 0.08; R += np.roll(w, 2000) * e * 0.08
    return np.stack([L, R], 1)


def duck_envelope(vo_mono, depth_db=-9.0):
    a = np.abs(vo_mono)
    sm = sosfiltfilt(butter(1, 3.0, "low", fs=SR, output="sos"), a)
    on = np.clip(sm / (np.percentile(sm[sm > 1e-4], 40) + 1e-9), 0, 1)
    # attack/release smoothing (J/L-cut friendly)
    on = sosfiltfilt(butter(1, 0.8, "low", fs=SR, output="sos"), on)
    return 10 ** (depth_db * np.clip(on, 0, 1) / 20)


def main():
    music, sr = sf.read(f"{ROOT}/output/Original_Cinematic_Piano.wav", dtype="float32"); assert sr == SR
    vo, sr = sf.read(f"{ROOT}/output/English_Narration.wav", dtype="float32"); assert sr == SR
    music = music[:N]; vo = vo[:N]
    fx = sfx()
    g = duck_envelope(vo[:, 0])[:, None]
    mix = music * 0.55 * g + vo * 1.0 + fx * 0.6
    fade = int(0.05 * SR); mix[:fade] *= np.linspace(0, 1, fade)[:, None]
    fade = int(2.0 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.5
    mix /= max(1e-9, np.max(np.abs(mix))) / 0.7
    raw = f"{ROOT}/work/mix_raw.wav"
    sf.write(raw, mix, SR, subtype="FLOAT")
    sf.write(f"{ROOT}/work/sfx.wav", fx, SR, subtype="PCM_24")
    # two-pass loudnorm
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = json.loads(p.stderr[p.stderr.rindex("{"): p.stderr.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    out = f"{ROOT}/output/Final_Mix.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af + ",aresample=48000", "-ar", "48000", "-c:a", "pcm_s24le", out], check=True)
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-af", "loudnorm=I=-14:TP=-1:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js2 = json.loads(p.stderr[p.stderr.rindex("{"): p.stderr.rindex("}") + 1])
    print("final mix: integrated", js2["input_i"], "LUFS  true peak", js2["input_tp"], "dBTP")
    json.dump({"integrated_lufs": float(js2["input_i"]), "true_peak_dbtp": float(js2["input_tp"])}, open(f"{ROOT}/work/mix_stats.json", "w"))


if __name__ == "__main__":
    main()
