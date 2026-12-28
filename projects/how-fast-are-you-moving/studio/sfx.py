#!/usr/bin/env python3
"""Synthesize the 60 s soundtrack: 120 BPM score + effects placed on the animation cues -> sfx/{music,fx}.wav"""
import math
import os
import wave

import numpy as np
from scipy.signal import lfilter, butter, sosfilt, fftconvolve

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
    return lfilter([1 - a], [1, -a], x)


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



# ---------------------------------------------------------------- score
TOTAL = 60.0
R = np.random.default_rng(4242)
mus, fx = np.zeros((int((TOTAL + 3) * SR), 2)), np.zeros((int((TOTAL + 3) * SR), 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def pluck(m, d=.5, bright=1.0):
    t = t_axis(d); f = hz(m)
    x = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (7 + 5 * k / bright)) / k ** 1.25 for k in range(1, 8))
    return x * np.minimum(1, t / .003) * .5


def bass(m, d=.42):
    t = t_axis(d); f = hz(m)
    return np.tanh((np.sin(2 * np.pi * f * t) + .45 * np.sin(4 * np.pi * f * t) + .2 * np.sin(6 * np.pi * f * t)) * 1.3) * np.exp(-t * 4) * np.minimum(1, t / .004) * np.clip((d - t) / .05, 0, 1)


def pad(ms, d):
    t = t_axis(d); x = np.zeros((len(t), 2))
    for m in ms:
        for k, det in enumerate((-.07, .06, .0)):
            f = hz(m + det); y = sum(np.sin(2 * np.pi * f * h * t + R.random() * 6) / h ** 1.7 for h in range(1, 6))
            x[:, k % 2] += y; x[:, (k + 1) % 2] += y * .45
    e = np.minimum(1, t / .5) * np.clip((d - t) / .6, 0, 1); return x * e[:, None] / len(ms) * .22


def kick():
    t = t_axis(.32); return np.sin(2 * np.pi * (48 * t + 5.5 * (1 - np.exp(-t * 34)))) * np.exp(-t * 11)


def snap():
    n = int(.16 * SR); t = np.arange(n) / SR
    return bandnoise(n, 1100, 6500, R) * (np.exp(-t * 38) + .7 * np.exp(-np.abs(t - .012) * 260))


def hat(open_=False):
    n = int((.16 if open_ else .05) * SR); return bandnoise(n, 7000, 15000, R) * np.exp(-np.arange(n) / SR * (22 if open_ else 75))


def ping(m, d=2.2):
    t = t_axis(d); f = hz(m)
    return sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * q) for r, a, q in [(1, .6, 2), (2.0, .25, 3), (3.01, .15, 5), (5.4, .06, 9)]) * np.minimum(1, t / .003)


M = lambda s, t, pan=0., g=1.: place(mus, s, t, pan, g)
P = lambda s, t, pan=0., g=1.: place(fx, s, t, pan, g)
# (chord, bass) per 2 s bar in A minor / dorian
Am, F, C, G, Dm, Em = ([57, 60, 64, 69], 33), ([57, 60, 65, 69], 29), ([55, 60, 64, 67], 36), ([55, 59, 62, 67], 31), ([57, 62, 65, 69], 38), ([55, 59, 64, 67], 28)
BARS = [Am, Am, F, G, Am,  Am, F, C, G, Am,  F, C, G, Am, F,  Dm, Am, F, G, Em,  Am, F, Dm, Am, F,  F, G, Am, Am, Am]
LEVEL = [1, 2, 2, 1, 2, 0]     # rhythmic density per scene
for b, (ch, bs) in enumerate(BARS):
    t0 = b * 2.0; sc = b // 5; loc = t0 - sc * 10; lv = LEVEL[sc]
    silent = (sc == 0 and loc >= 6) or (sc == 4 and loc < 2)        # the "dead stop" beats
    intro = sc == 0 and loc < 2; end = sc == 5 and loc >= 6
    pd = pad(ch, 2.5); i = int(t0 * SR); mus[i:i + len(pd)] += pd * (.55 if silent or intro or end else .9)
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    for k in range(8):
        if end and b > 28: break
        acc = 1 if k % 4 == 0 else .62
        if silent and k % 4: continue
        n = ch[pat[k]] + 12; M(pluck(n, .5, 1 + .25 * sc), t0 + k * .25, .5 * (-1) ** k, .34 * acc)
        if lv >= 2 and not silent: M(pluck(n + 12, .3, 2), t0 + k * .25 + .125, -.5 * (-1) ** k, .12)
    if silent or intro: continue
    if end:
        if b == 28: M(bass(bs, 1.4), t0, 0, .5)
        continue
    for k in ([0, .75, 1.0, 1.5] if lv >= 2 else [0, 1.0, 1.5]): M(bass(bs + (12 if k == 1.5 else 0)), t0 + k, 0, .5)
    for k in ([0, .5, 1.0, 1.5] if lv >= 2 else [0, 1.0]): M(kick(), t0 + k, 0, .75)
    if lv >= 1:
        for k in (.5, 1.5): M(snap(), t0 + k, .1, .32)
        for k in range(8): M(hat(k == 7), t0 + k * .25 + (.125 if k % 2 and lv >= 2 else 0), .35, .10 if k % 2 else .06)

# ---------------------------------------------------------------- effects on picture cues (scene, local time)
def at(s, t): return (s - 1) * 10 + t
def stamp(s, t, pan=0., g=.8): P(pop(R, .8), at(s, t), pan, g); P(tear(.12, R), at(s, t), pan, .22 * g)
def trans(t, g=.8): P(whoosh(.9, R, True), t - .55, 0, g)
for s in range(1, 6): trans(s * 10)
# 1: tape, stamp, launch, bullet, dead stop
P(tear(.22, R), at(1, .6), -.4, .7); P(tear(.22, R), at(1, .84), .4, .7); stamp(1, 1.2, 0, 1); P(slam(R), at(1, 1.22), 0, .55)
P(riser(4.2, R), at(1, 2.6), 0, .75); stamp(1, 2.62)
for i in range(17): P(whoosh(.38, R, i % 2 == 0), at(1, 2.8 + i * .235), .7 * (-1) ** i, .14 + .014 * i)
P(whoosh(1.0, R, False), at(1, 3.95), .5, .8); stamp(1, 4.75, .3, .6); P(whoosh(.7, R, False), at(1, 5.75), -.6, .8)
P(slam(R), at(1, 6.84), 0, 1.15); P(ping(81), at(1, 6.9), 0, .28); stamp(1, 7.15, 0, .6); P(squeak(.7, R), at(1, 8.0), .4, .5)
# 2
P(whoosh(2.4, R, True), at(2, .3), 0, .35); stamp(2, .3, .4); P(squeak(1.0, R), at(2, 2.1), 0, .45); stamp(2, 2.55); P(squeak(.55, R), at(2, 3.4), 0, .4); stamp(2, 4.1)
P(zip_(1.6, R, 60, 14), at(2, 4.4), 0, .32); P(ping(76), at(2, 6.1), 0, .3); stamp(2, 6.4, 0, .5); P(slam(R), at(2, 7.6), 0, .8); P(boom(R), at(2, 7.62), .3, .7); stamp(2, 7.85, 0, .9); stamp(2, 8.5, .4, .5)
# 3
P(whoosh(1.8, R, False), at(3, .3), 0, .4); stamp(3, 2.2); P(zip_(1.5, R, 70, 14), at(3, 2.8), 0, .32); P(ping(79), at(3, 4.4), 0, .3); stamp(3, 4.8, 0, .5)
for k in range(5): P(whoosh(.7, R, k % 2 == 0), at(3, 1.6 + k * .85), .7 * (-1) ** k, .26)
P(slam(R), at(3, 5.98), 0, .95); P(tear(.3, R), at(3, 5.95), 0, .5); stamp(3, 6.45, -.6, .7); stamp(3, 7.06, .6, .7); P(whoosh(.95, R, True), at(3, 7.3), 0, 1.0); stamp(3, 7.7, .2, 1.1); P(ping(84), at(3, 8.22), .5, .3); stamp(3, 8.35, -.5, .5)
# 4
stamp(4, .05, 0, .9)
for i in range(3): P(squeak(.28, R), at(4, .25 + i * .22), 0, .5)
stamp(4, .95, .5); P(creak(1.0, R, 45, 85), at(4, 1.6), 0, .8); P(riser(1.5, R), at(4, 2.2), 0, .55); P(boom(R), at(4, 3.45), 0, .85); P(ping(72, 3), at(4, 3.6), 0, .25)
stamp(4, 4.1, 0, .8); stamp(4, 4.35, -.3, .5); stamp(4, 4.6); P(zip_(1.4, R, 80, 20), at(4, 5.35), 0, .35); P(slam(R), at(4, 6.7), 0, .7)
for k, t in enumerate((6.72, 6.82, 6.86)): P(tear(.18, R), at(4, t), .2, .9); P(ping(96 + 3 * k, .6), at(4, t), .3, .2)
stamp(4, 7.1, 0, .5); stamp(4, 7.95, 0, .9)
# 5: brakes + splash
stamp(5, .95); P(whoosh(.45, R, False), at(5, 2.35), 0, .6); P(squeak(1.2, R), at(5, 2.8), .1, .22)
t = t_axis(.55); sk = np.sin(2 * np.pi * np.cumsum(1500 - 500 * t / .55 + 60 * np.sin(2 * np.pi * 31 * t)) / SR) * .3 + bandnoise(len(t), 1200, 3800, R) * .4
P(sk * env(.55, .02, .2, 1), at(5, 3.98), 0, .55); P(slam(R), at(5, 4.15), 0, 1.0)
for k in range(42):                                                   # liquid: falling-pitch blips under wet noise
    d = .05 + R.random() * .07; tt = t_axis(d); f0 = 500 + R.random() * 1500
    P(np.sin(2 * np.pi * (f0 * tt + f0 * 3 * tt ** 2)) * np.exp(-tt * 38), at(5, 4.2 + R.random() ** 1.7 * .9), .2 + R.random() * .7, .22)
P(sosfilt(butter(2, [500, 4500], "band", fs=SR, output="sos"), R.standard_normal(int(.6 * SR))) * env(.6, .03, .5, 2), at(5, 4.18), .4, .35)
stamp(5, 4.55, .2, .9); P(whoosh(.45, R, True), at(5, 5.55), 0, .6); P(whoosh(.45, R, False), at(5, 5.8), .3, .5); P(squeak(.7, R), at(5, 7.3), 0, .35); stamp(5, 7.9, 0, .8)
# 6
P(boom(R), at(6, .1), 0, .55); P(ping(69, 3), at(6, .15), 0, .3); stamp(6, 1.2, 0, .8); stamp(6, 2.5, -.6, .8); stamp(6, 2.7); P(zip_(1.9, R, 70, 14), at(6, 3.0), 0, .32); P(whoosh(2.6, R, True), at(6, 3.0), .2, .4)
stamp(6, 4.85, 0, .8); P(ping(76), at(6, 4.9), 0, .3); P(whoosh(.5, R, False), at(6, 6.08), 0, .8); P(slam(R), at(6, 6.52), 0, 1.15); stamp(6, 7.35, 0, .8); P(squeak(.85, R), at(6, 7.8), 0, .5); P(ping(81, 2), at(6, 8.7), 0, .25)

# room: short plate on the score, touch on the effects
n = int(1.3 * SR); ir = np.stack([bandnoise(n, 250, 7000, R) * np.exp(-np.arange(n) / SR * 5) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0))
wet = lambda x, g: x + g * np.stack([fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in range(2)], 1)
mus, fx = wet(mus, .22)[: int(TOTAL * SR)], wet(fx, .10)[: int(TOTAL * SR)]
fade = np.minimum(1, (TOTAL - np.arange(len(mus)) / SR) / .25)[:, None]
for name, x, db in (("music", mus, -21), ("fx", fx, -22)):
    x = x * fade; x *= 10 ** (db / 20) / np.sqrt((x ** 2).mean()); x = np.tanh(x * 1.1) / 1.1
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    print(name, "peak", round(float(np.abs(x).max()), 2))
