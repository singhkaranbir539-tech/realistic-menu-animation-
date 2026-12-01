#!/usr/bin/env python3
"""Synthesize the ambient bed + sound effects for each 10s scene, timed to the animation cues."""
import math
import os
import wave

import numpy as np

SR = 48000
DUR = 10.0
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")
os.makedirs(OUT, exist_ok=True)


def t_axis(d):
    return np.arange(int(d * SR)) / SR


def place(buf, sig, t, pan=0.0, gain=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i] * gain
    l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    buf[i : i + len(sig), 0] += sig * l * 1.414
    buf[i : i + len(sig), 1] += sig * r * 1.414


def onepole_lp(x, fc):
    a = math.exp(-2 * math.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def bandnoise(n, lo, hi, rng):
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    spec[(f < lo) | (f > hi)] = 0
    x = np.fft.irfft(spec, n)
    return x / (np.abs(x).max() + 1e-9)


def sweep_noise(d, f0, f1, rng, q=0.35):
    """Noise through a moving band (STFT-ish by chunks)."""
    n = int(d * SR)
    out = np.zeros(n)
    chunk = 1024
    base = rng.standard_normal(n + chunk)
    win = np.hanning(chunk * 2)
    for k, s in enumerate(range(0, n, chunk)):
        fc = f0 * (f1 / f0) ** (s / max(1, n))
        seg = base[s : s + chunk * 2]
        if len(seg) < chunk * 2:
            break
        spec = np.fft.rfft(seg * win)
        f = np.fft.rfftfreq(chunk * 2, 1 / SR)
        spec *= np.exp(-((np.log(f + 1) - math.log(fc)) ** 2) / (2 * q * q))
        y = np.fft.irfft(spec)
        e = min(n, s + chunk * 2)
        out[s:e] += y[: e - s]
    return out / (np.abs(out).max() + 1e-9)


def env(d, a, r, shape=2.0):
    t = t_axis(d)
    e = np.minimum(1, t / max(a, 1e-4)) * np.clip((d - t) / max(r, 1e-4), 0, 1) ** shape
    return e


# ---------------------------------------------------------------- voices
def whoosh(d, rng, up=True):
    f0, f1 = (300, 4000) if up else (4000, 300)
    x = sweep_noise(d, f0, f1, rng, 0.5)
    t = t_axis(d)
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    return x * e


def pop(rng, pitch=1.0):
    d = 0.12
    t = t_axis(d)
    thump = np.sin(2 * np.pi * (180 * pitch) * t * (1 - t * 3)) * np.exp(-t * 40)
    click = bandnoise(len(t), 1500, 7000, rng) * np.exp(-t * 90)
    return 0.8 * thump + 0.5 * click


def zip_(d, rng, rate0=35, rate1=70):
    out = np.zeros(int(d * SR))
    t = 0.0
    while t < d:
        rate = rate0 + (rate1 - rate0) * (t / d)
        c = bandnoise(240, 2500, 9000, rng) * np.exp(-np.arange(240) / 40)
        i = int(t * SR)
        out[i : i + 240] += c[: len(out) - i] * (0.6 + 0.4 * rng.random())
        t += 1 / rate
    tone = np.sin(2 * np.pi * 900 * t_axis(d)) * 0.05
    return (out + tone) * env(d, 0.02, 0.08, 1)


def squeak(d, rng):
    t = t_axis(d)
    f = 2600 + 500 * np.sin(2 * np.pi * 7 * t) + 200 * rng.standard_normal(len(t)).cumsum() / np.sqrt(len(t)) * 0
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) * 0.25
    scratch = bandnoise(len(t), 1800, 5000, rng) * 0.6
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 13 * t)
    return (tone + scratch) * am * env(d, 0.03, 0.06, 1) * 0.5


def tear(d, rng):
    n = int(d * SR)
    x = bandnoise(n, 800, 8000, rng)
    crack = (rng.random(n) > 0.995) * rng.standard_normal(n) * 4
    return (x * 0.6 + crack) * env(d, 0.01, d * 0.6, 1.5) * 0.6


def slam(rng):
    d = 0.7
    t = t_axis(d)
    body = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 7)
    hit = bandnoise(len(t), 100, 3000, rng) * np.exp(-t * 25)
    return body * 1.2 + hit * 0.8


def chime(d=2.5):
    t = t_axis(d)
    x = sum(np.sin(2 * np.pi * f * t) * a for f, a in [(880, 0.5), (1318.5, 0.35), (1760, 0.25), (2637, 0.12)])
    return x * np.exp(-t * 1.8) * env(d, 0.005, 0.3, 1) * 0.5


def creak(d, rng, f0=70, f1=140):
    t = t_axis(d)
    f = f0 + (f1 - f0) * t / d
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    grit = bandnoise(len(t), 200, 1500, rng) * 0.3
    return onepole_lp(saw * 0.5 + grit, 900) * env(d, 0.3, 0.5, 1) * 1.6


def riser(d, rng):
    t = t_axis(d)
    x = sweep_noise(d, 200, 6000, rng, 0.6) * (t / d) ** 2
    tone = np.sin(2 * np.pi * (110 + 330 * (t / d) ** 2) * t) * 0.25 * (t / d)
    return (x + tone) * env(d, 0.1, 0.3, 1)


def boom(rng):
    d = 2.5
    t = t_axis(d)
    return (np.sin(2 * np.pi * 42 * t) * np.exp(-t * 1.6) + bandnoise(len(t), 30, 300, rng) * np.exp(-t * 3) * 0.5) * 1.2


def bed(rng, root=55.0, bright=0.0):
    t = t_axis(DUR)
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t)
    pad = sum(np.sin(2 * np.pi * f * t + p) * a for f, a, p in [(root, 0.5, 0), (root * 1.5, 0.3, 1), (root * 2, 0.25, 2), (root * 3.01, 0.08 + bright, 0.5)])
    air = bandnoise(len(t), 2000, 9000, rng) * 0.05
    sparkle = np.zeros(len(t))
    for _ in range(18):
        i = int(rng.random() * (len(t) - SR))
        f = rng.choice([1760, 2093, 2637, 3136])
        tt = t_axis(0.8)
        sparkle[i : i + len(tt)] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 6) * 0.05
    x = (pad * lfo + air + sparkle) * env(DUR, 0.4, 0.6, 1)
    return np.stack([x, np.roll(x, 300)], axis=1) * 0.35


# ---------------------------------------------------------------- scenes
def scene(n):
    rng = np.random.default_rng(1000 + n)
    buf = np.zeros((int(DUR * SR), 2))
    roots = {1: 55.0, 2: 61.74, 3: 55.0, 4: 65.41, 5: 49.0, 6: 55.0}
    buf += bed(rng, roots[n], 0.05 * (n == 6))
    P = lambda sig, t, pan=0.0, g=1.0: place(buf, sig, t, pan, g)
    P(whoosh(0.5, rng, False), 0.0, 0, 0.5)
    if n == 1:
        P(pop(rng), 0.1, -0.2); P(pop(rng, 0.8), 0.3, 0.3)
        P(zip_(1.9, rng, 30, 60), 0.75, 0, 0.8)
        for t in (0.9, 1.1, 1.4):
            P(pop(rng, 1.2), t, (t - 1.1) * 2, 0.7)
        P(squeak(0.65, rng), 2.7, 0.2)
        P(zip_(3.0, rng, 25, 45), 3.8, 0, 0.6)
        P(squeak(1.5, rng), 4.3, 0.3, 0.8)
        P(chime(), 6.4, 0, 0.8)
        P(whoosh(0.7, rng, True), 9.3, 0, 0.9)
    elif n == 2:
        P(whoosh(1.3, rng, True), 0.25, 0, 1.0)
        P(slam(rng), 1.95, 0, 1.0); P(pop(rng, 0.7), 2.2, -0.5); P(pop(rng, 0.7), 2.25, 0.5)
        P(whoosh(0.8, rng, True), 2.4, 0, 0.8)
        for k in range(6):
            P(pop(rng, 0.5), 3.15 + k * 0.1, 0, 0.5)
        P(tear(0.6, rng), 4.3, 0, 1.0)
        P(whoosh(0.9, rng, True), 4.35, 0, 0.8)
        P(zip_(0.8, rng, 50, 30), 5.3, -0.3, 0.8)
        P(squeak(0.35, rng), 6.5, -0.2); P(squeak(0.35, rng), 6.9, 0.2)
        for k in range(6):
            P(pop(rng, 1.5), 7.4 + k * 0.12, 0, 0.3)
        P(whoosh(0.7, rng, True), 9.3, -0.4, 0.9)
    elif n == 3:
        P(creak(3.2, rng, 60, 120), 0.3, 0, 0.7)
        for i in range(4):
            P(squeak(0.55, rng), 1.2 + i * 0.18, [-0.6, 0.6, -0.4, 0.4][i], 0.6)
        P(pop(rng), 3.4); P(pop(rng, 1.3), 3.6, -0.5); P(pop(rng, 0.9), 4.2, 0.5)
        P(zip_(0.7, rng, 50, 30), 3.7, 0, 0.8)
        P(creak(4.0, rng, 50, 90), 4.6, 0, 0.6)
        t = 4.6
        while t < 8.6:  # ticks drifting apart as the tape stretches
            P(pop(rng, 2.0), t, 0.3, 0.25)
            t += 0.18 + 0.25 * (t - 4.6) / 4
        P(whoosh(0.7, rng, True), 9.3, -0.4, 0.9)
    elif n == 4:
        P(riser(1.1, rng), 0.05, 0, 0.6)
        P(pop(rng, 0.7), 0.5); P(pop(rng, 1.4), 0.6)
        P(zip_(0.55, rng, 60, 40), 1.6, 0, 0.9)
        P(squeak(0.9, rng), 2.4, 0.2)
        N = 240
        for i in range(N):
            t = 4.2 + 4.4 * math.sqrt(i / N)
            P(pop(rng, 1.4 + rng.random() * 1.5), t, rng.random() * 1.6 - 0.8, 0.12 + 0.1 * rng.random())
        P(whoosh(0.7, rng, False), 9.3, 0, 0.9)
    elif n == 5:
        P(squeak(1.1, rng), 0.6, 0)
        P(zip_(1.2, rng, 40, 25), 1.4, 0.2, 0.8)
        P(zip_(2.6, rng, 25, 90), 3.6, 0.4, 0.8)
        P(boom(rng), 4.8, 0, 0.9)
        for i in range(8):
            P(tear(0.5, rng), 4.6 + i * 0.42 + 0.15, [-0.6, 0.6, -0.3, 0.3, -0.8, 0.8, 0, 0.5][i], 0.6)
        P(whoosh(0.7, rng, True), 9.25, 0.5, 0.9)
    elif n == 6:
        P(riser(6.0, rng), 0.2, 0, 0.7)
        for k in range(40):
            t = 0.6 + 4.6 * (k / 40) ** 0.8
            P(tear(0.15, rng), t, rng.random() * 1.6 - 0.8, 0.2)
        P(zip_(5.5, rng, 20, 80), 0.6, 0.5, 0.5)
        P(boom(rng), 6.0, 0, 0.9)
        P(chime(3.5), 6.0, 0, 1.0)
        P(squeak(1.0, rng), 6.4, 0, 0.7)
    rms = np.sqrt((buf ** 2).mean())
    buf = buf * (10 ** (-19 / 20) / rms)
    buf = np.tanh(buf * 1.2) / 1.2 * 0.95  # soft limiter
    path = os.path.join(OUT, f"block{n:02d}.wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype("<i2").tobytes())
    print("  ", path)


if __name__ == "__main__":
    for n in range(1, 7):
        scene(n)
