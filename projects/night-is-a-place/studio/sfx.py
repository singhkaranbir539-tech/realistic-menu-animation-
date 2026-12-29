#!/usr/bin/env python3
"""Synthesize the soundtrack: 120 BPM night-synth score, tails wrapped so it loops, + effects on the animation cues -> sfx/{music,fx}.wav"""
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
from timing import START, TOTAL  # noqa: E402
R = np.random.default_rng(1670)
mus, fx = np.zeros((int((TOTAL + 5) * SR), 2)), np.zeros((int((TOTAL + 5) * SR), 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
M = lambda s, t, pan=0., g=1.: place(mus, s, t, pan, g)


def saw(f, t, ph=0.): return 2 * ((f * t + ph) % 1) - 1


def bass(m, d=.42):                                                     # round analog bass, filter closes on each note
    t = t_axis(d); f = hz(m); k = 1 + 7 * np.exp(-t * 11); x = sum(np.sin(2 * np.pi * f * h * t) / h * np.exp(-np.maximum(0, h - k) * .9) for h in range(1, 10)); return np.tanh(x * 1.5) * np.minimum(1, t / .004) * np.clip((d - t) / .05, 0, 1) * .7


def pluck(m, d=.9, br=1.):                                              # glassy night arpeggio
    t = t_axis(d); f = hz(m); return (np.sin(2 * np.pi * f * t + 2.2 * br * np.exp(-t * 9) * np.sin(2 * np.pi * f * 3 * t)) + .35 * np.sin(2 * np.pi * f * 2.003 * t) * np.exp(-t * 6)) * np.exp(-t * 5.2) * np.minimum(1, t / .003) * .34


def pad(ms, d, a=.35):
    t = t_axis(d + .8); x = np.zeros((len(t), 2)); e = np.minimum(1, t / a) * np.clip((d + .8 - t) / .9, 0, 1)
    for m in ms:
        for det, c in ((-.09, 0), (.08, 1), (.01, 0), (-.02, 1)): x[:, c] += saw(hz(m + det), t, R.random())
    return np.stack([sosfilt(butter(2, 1500, fs=SR, output="sos"), x[:, c]) for c in range(2)], 1) * (e * (1 + .12 * np.sin(2 * np.pi * .7 * t)))[:, None] / len(ms) * .20


def kick(g=1.): t = t_axis(.32); return np.sin(2 * np.pi * (46 * t + 5.2 * (1 - np.exp(-t * 32)))) * np.exp(-t * 10) * g
def clap(g=1.): t = t_axis(.22); return bandnoise(len(t), 900, 6500, R) * (np.exp(-t * 26) + .7 * np.exp(-np.abs(t - .014) * 300)) * g * .5
def hat(g=1., k=70): t = t_axis(.12); return bandnoise(len(t), 7000, 15000, R) * np.exp(-t * k) * g * .3


# chords in half bars (1 s): voicing, root. Each scene starts on a beat because all lengths are multiples of 0.5 s.
CH = {"Am": ([64, 67, 71, 72], 33), "F": ([64, 65, 69, 72], 29), "C": ([64, 67, 71, 74], 36), "G": ([62, 67, 71, 74], 31), "Dm": ([65, 69, 72, 76], 38), "E": ([64, 68, 71, 74], 28), "Em": ([62, 64, 67, 71], 28), "Bb": ([62, 65, 69, 74], 34)}
PROG = ["Am Am F G E", "Am Am F F E", "F F C C G G Dm Dm E", "Am Am F F C C G E", "Am F C G Dm Dm F G", "Am F Dm E E", "F F C C G G Am Am F F G", "Am F C G E E"]
LV = [3, 2, 2, 3, 3, 2, 1, 2]                                            # energy per scene
PAT = [0, 2, 1, 3, 2, 0, 3, 1]
for sc, pr in enumerate(PROG):
    pr = pr.split(); end = START[sc + 1] if sc + 1 < 8 else TOTAL; lv = LV[sc]
    for i, c in enumerate(pr):
        t0 = START[sc] + i; d = (end - t0) if i == len(pr) - 1 else 1.; ch, root = CH[c]
        x = pad([m - 12 for m in ch[:2]] + ch, d); j = int(t0 * SR); mus[j:j + len(x)] += x * (1.25 if lv == 1 else .95)
        n16 = int(round(d * 8))
        rest = sc == 7 and t0 >= START[7] + 5.0                           # breath before the loop
        for s_ in range(n16):
            tt = t0 + s_ * .125
            if lv > 1 or s_ % 2 == 0: M(pluck(ch[PAT[(s_ + i * 3) % 8]] + (12 if s_ % 3 == 0 else 0), br=.6 + .25 * lv), tt, -.55 + .16 * (s_ % 8), .30 if s_ % 4 == 0 else .19)
            if rest: continue
            if lv > 1 and s_ in ((0, 3, 6) if lv == 3 else (0, 5)): M(bass(root + (12 if s_ == 6 else 0), .34), tt, 0, .52)
            if lv == 1 and s_ == 0: M(bass(root, .95), tt, 0, .4)
            if lv > 1 and s_ % 4 == 0: M(kick(.85 if lv == 3 else .6), tt)
            if lv > 1 and s_ % 8 == 4: M(clap(.5 if lv == 3 else .3), tt, .06)
            if lv > 1: M(hat(.55 if s_ % 4 == 2 else .22, 34 if s_ % 4 == 2 and lv == 3 else 75), tt, .35)
MEL = {0: [(1.5, 76), (1.75, 79), (2.0, 83), (3.5, 81), (4.0, 79), (4.5, 80)], 6: [(.5, 76), (1.0, 79), (1.5, 84), (3.5, 83), (4.0, 79), (5.5, 74), (6.5, 76), (7.0, 79), (7.5, 83), (8.25, 84), (9.0, 88), (9.5, 86), (10.0, 84), (10.5, 83)], 7: [(2.5, 79), (3.0, 76), (4.0, 83), (4.5, 81), (5.0, 80), (5.25, 83), (5.5, 86), (5.75, 88), (6.0, 92)]}
for sc, ns in MEL.items():
    for t, m in ns: [M(pluck(m, 1.5, .4), START[sc] + t + e * .25, p, .42 * .42 ** e) for e, p in ((0, 0.), (1, -.5), (2, .5))]


# ---------------------------------------------------------------- effects
def P(scene, sig, t, pan=0., g=1.): place(fx, sig, START[scene - 1] + t, pan, g)


def bell(m=57, d=3.5):                                                  # tower bell, inharmonic partials
    t = t_axis(d); f = hz(m); return sum(np.sin(2 * np.pi * f * r * t) * q * np.exp(-t * dd) for r, q, dd in ((.5, .5, .9), (1, .9, 1.3), (1.19, .55, 1.7), (1.5, .4, 2.2), (2, .5, 2.4), (2.74, .25, 4), (3.76, .15, 6))) * np.minimum(1, t / .003) * .35


def tock(k=0):                                                          # escapement: two wooden/metal ticks
    t = t_axis(.09); return (bandnoise(len(t), 1800, 7000, R) * np.exp(-t * 170) + .55 * np.sin(2 * np.pi * (1750 if k else 2300) * t) * np.exp(-t * 75))


def ratchet(d, r0=26, r1=26):                                           # clock hands being wound
    o = np.zeros(int((d + .1) * SR)); t = 0.
    while t < d: c = tock(int(t * 50) % 2); i = int(t * SR); c = c[:len(o) - i]; o[i:i + len(c)] += c; t += 1 / (r0 + (r1 - r0) * t / d)
    return o


def fall(d, f0=1900, f1=420): t = t_axis(d); f = f0 * (f1 / f0) ** (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .05, .1, 1) * .35


def crickets(d): t = t_axis(d); return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 27 * t) > 0) * (np.sin(2 * np.pi * 1.6 * t) > .1) * env(d, .5, .6, 1) * .1


def alarm(d): t = t_axis(d); return sum(np.sin(2 * np.pi * f * t) * a for f, a in ((2050, .5), (2730, .4), (4100, .2))) * (.35 + .65 * (np.sin(2 * np.pi * 22 * t) > 0)) * env(d, .004, .05, 1) * .5


def jet(d, pk=.5): t = t_axis(d); x = bandnoise(len(t), 70, 1400, R) + .5 * sweep_noise(d, 2600, 600, R, .3); return x * np.exp(-((t - d * pk) / (d * .22)) ** 2)


W = lambda s, t, d=.55, g=.5, up=True, pan=0.: P(s, whoosh(d, R, up), t, pan, g)
tagp = lambda s, *ts: [(P(s, pop(R, 1 + .12 * (i % 3)), t, (-.3, .3)[i % 2], .5), P(s, tear(.12, R), t, 0, .16)) for i, t in enumerate(ts)]
hit = lambda s, t, g=.6: P(s, slam(R), t, 0, g)
P(1, alarm(1.36), 0, 0, .42); [P(1, squeak(.16, R), t, p, .5) for t, p in ((.4, -.2), (.6, .2))]; W(1, 1.3, .6, .6); P(1, fall(.5, 1500, 300), 1.4, -.5, .4); hit(1, 1.72, .7); P(1, tear(.4, R), 1.42, .3, .5); tagp(1, 1.85); W(1, 2.4, .6, .35); [P(1, pop(R, .6), 2.5 + .28 * i, -.4 + .2 * i, .4) for i in range(3)]; P(1, squeak(.3, R), 3.55, .3, .35); P(1, riser(1.2, R), 4.1, 0, .35); [P(1, pop(R, .55), 4.1 + .24 * i, -.4 + .16 * i, .4) for i in range(6)]; W(1, 4.9, .7, .6)
tagp(2, 1.12); W(2, 1.6, .7, .5); P(2, boom(R), 2.5, 0, .55); hit(2, 2.5, .6); W(2, 3.3, 1., .6, False); tagp(2, 4.02); hit(2, 4.02, .4); W(2, 5.0, .7, .5)
W(3, .4, 2.3, .4); P(3, ratchet(2.1, 45, 14), .45, 0, .25); hit(3, 2.6, .55); tagp(3, .25); [(W(3, t, .45, .4), P(3, bell(m, 1.6), t + .35, 0, .3)) for t, m in ((3.6, 57), (4.2, 60), (4.85, 64))]; tagp(3, 4.05, 4.85); W(3, 6.0, .8, .4); P(3, riser(1.7, R), 6.55, 0, .4); P(3, boom(R), 8.25, 0, .7); hit(3, 8.25, .5); P(3, chime(2.), 8.25, 0, .3); W(3, 9.1, .6, .5)
[P(4, pop(R, .6 + .1 * (i % 2)), .13 * i, -.2, .3) for i in range(17)]; W(4, 0, 2.2, .3); tagp(4, .72, 1.02); W(4, 1.5, .8, .7); hit(4, 2.2, .5); tagp(4, 2.5); P(4, ratchet(1.2, 20, 50), 4.05, 0, .3); hit(4, 4.0, .45); hit(4, 5.25, .4); P(4, riser(1.4, R), 5.4, 0, .35); P(4, boom(R), 6.8, 0, .7); tagp(4, 6.7); W(4, 7.5, .6, .6)
P(5, jet(2.4, .35), 0, .1, .7); tagp(5, .32, .98); hit(5, .32, .5); W(5, 1.5, .6, .6, False); tagp(5, 2.85, 3.35); P(5, bell(52, 3.), 2.3, -.3, .4); P(5, jet(3., .6), 2.6, .3, .35); W(5, 4.1, .8, .5); P(5, riser(1.7, R), 4.95, 0, .3); P(5, chime(2.5), 5.65, -.3, .5); tagp(5, 5.7, 6.85); hit(5, 6.85, .6); W(5, 7.5, .6, .5, False)
tagp(6, .2, .95); W(6, 1.6, .8, .5); [(W(6, t, .5, .45, i % 2 == 0, (-.4, .4)[i % 2]), P(6, pop(R, .5), t + .25, 0, .4)) for i, t in enumerate((2.7, 3.3, 3.9, 4.25, 4.55, 4.85))]; hit(6, 3.0, .5); tagp(6, 3.9); P(6, ratchet(.75, 24, 30), 3.95, 0, .35); hit(6, 4.7, .6); P(6, bell(69, 1.2), 4.7, 0, .3); W(6, 5.0, .6, .5)
P(7, chime(2.5), .3, 0, .4); tagp(7, .45, 1.6, 3.75, 4.85); P(7, fall(1.2, 700, 220), 3.5, 0, .25); W(7, 4.85, .8, .6); P(7, crickets(6.2), 4.8, .3, .5); P(7, tear(.5, R), 5.35, 0, .3); P(7, tear(.5, R), 6.25, 0, .3); tagp(7, 6.85); P(7, squeak(.4, R), 7.0, .3, .25); hit(7, 8.5, .5); P(7, chime(2.5), 8.5, 0, .4); tagp(7, 8.5, 9.5); P(7, riser(1.6, R), 9.4, 0, .4); W(7, 10.5, .6, .4)
tagp(8, .1, .36, 1.0); P(8, crickets(2.3), 0, .3, .4); P(8, pop(R, 1.7), 1.65, .3, .5); W(8, 2.15, .5, .5, False); hit(8, 2.62, .5); P(8, bell(76, 1.2), 2.62, 0, .3); [P(8, tock(i % 2), 2.75 + i * .25, 0, .5) for i in range(5)]; tagp(8, 2.75, 3.3, 4.42); P(8, squeak(.2, R), 3.6, 0, .5); W(8, 3.95, .6, .6); W(8, 5.45, .5, .6); hit(8, 5.75, .45); tagp(8, 5.95)

for name, b_, pk in (("music", mus, .75), ("fx", fx, .85)):
    ir = np.stack([R.standard_normal(int(1.6 * SR)) * np.exp(-t_axis(1.6) * 4.2) for _ in range(2)], 1); wet = np.stack([fftconvolve(b_[:, c], ir[:, c])[:len(b_)] for c in range(2)], 1); b_ = b_ + wet / (np.abs(wet).max() + 1e-9) * np.abs(b_).max() * (.24 if name == "music" else .12)
    n = int(TOTAL * SR); tail = b_[n:].copy(); b_ = b_[:n]; b_[:len(tail)] += tail                                     # wrap tails: the last frame flows into the first
    b_ = np.tanh(b_ / (np.percentile(np.abs(b_), 99.9) + 1e-9) * .8) * pk
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((b_ * 32767).astype("<i2").tobytes())
    print(name, len(b_) / SR, "s  peak", round(float(np.abs(b_).max()), 2))
