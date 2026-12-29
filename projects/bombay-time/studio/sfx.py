#!/usr/bin/env python3
"""Synthesize the soundtrack: 120 BPM harmonium / santoor / tabla score + effects on the animation cues -> sfx/{music,fx}.wav"""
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
R = np.random.default_rng(1906)
mus, fx = np.zeros((int((TOTAL + 4) * SR), 2)), np.zeros((int((TOTAL + 4) * SR), 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
M = lambda s, t, pan=0., g=1.: place(mus, s, t, pan, g)


def santoor(m, d=1.1):                                                  # hammered string, two slightly detuned courses
    t = t_axis(d); x = sum(np.sin(2 * np.pi * hz(m) * k * dt * t) * np.exp(-t * (3.2 + 2.6 * k)) / k ** 1.15 for k in range(1, 8) for dt in (.9992, 1.0011))
    return x * np.minimum(1, t / .002) * .30


def bass(m, d=.55):                                                     # plucked upright
    t = t_axis(d); f = hz(m); return np.tanh((np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) + .22 * np.sin(6 * np.pi * f * t)) * 1.2) * np.exp(-t * 4.2) * np.minimum(1, t / .005) * np.clip((d - t) / .06, 0, 1)


def harmonium(ms, d, a=.22):
    t = t_axis(d); x = np.zeros((len(t), 2)); trem = 1 + .10 * np.sin(2 * np.pi * 5.1 * t)
    for m in ms:
        for k, det in enumerate((-.05, .05)):
            f = hz(m + det); y = sum(np.sin(2 * np.pi * f * h * t + R.random() * 6) / h ** 1.15 * (1.3 if h in (3, 5) else 1) for h in range(1, 10)); x[:, k] += y; x[:, 1 - k] += y * .5
    return x * (trem * np.minimum(1, t / a) * np.clip((d - t) / .25, 0, 1))[:, None] / len(ms) * .13


def ge(g=1.):                                                           # tabla: bass drum with palm slide
    t = t_axis(.5); f = 74 + 38 * np.exp(-((t - .10) / .07) ** 2) + 40 * np.exp(-t * 90); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5) * g


def na(g=1.):                                                           # tabla: ringing rim stroke
    t = t_axis(.35); return (sum(np.sin(2 * np.pi * 392 * r * t) * q * np.exp(-t * dd) for r, q, dd in ((1, .35, 16), (2, .5, 13), (3, .3, 17), (4.02, .15, 24))) + bandnoise(len(t), 2000, 8000, R) * np.exp(-t * 160) * .5) * g


def te(g=1.):
    t = t_axis(.07); return bandnoise(len(t), 700, 4200, R) * np.exp(-t * 75) * g * .6


def shaker(g=1.):
    n = int(.07 * SR); return bandnoise(n, 6000, 14000, R) * np.exp(-np.arange(n) / SR * 55) * g * .3


def tock(k=0):                                                          # escapement: two wooden/metal ticks
    t = t_axis(.09); return (bandnoise(len(t), 1800, 7000, R) * np.exp(-t * 170) + .55 * np.sin(2 * np.pi * (1750 if k else 2300) * t) * np.exp(-t * 75))


# one entry per 2 s bar: (chord tones, bass root, level 0-3)
Dm, Gm, A7, F, Bb, C_, D_, G_, Em, Am, B7 = ([62, 65, 69], 38), ([62, 67, 70], 43), ([61, 64, 67, 69], 45), ([60, 65, 69], 41), ([62, 65, 70], 46), ([60, 64, 67], 36), ([62, 66, 69], 38), ([62, 67, 71], 43), ([64, 67, 71], 40), ([60, 64, 69], 45), ([63, 66, 69, 71], 47)
B = [(Em, 0), (Em, 1), (C_, 2), (G_, 2), (B7, 2),  (Em, 2), (G_, 2), (C_, 1), (Am, 1), (B7, 2),  (Am, 0), (Am, 1), (Em, 2), (C_, 2), (B7, 2),
     (Em, 1), (Am, 1), (C_, 2), (B7, 2),  (G_, 3), (D_, 1), (Em, 1), (C_, 2), (G_, 2),  (Em, 2), (C_, 2), (Am, 3), (Em, 3), (B7, 3),
     (G_, 2), (D_, 2), (Em, 1), (C_, 2), (D_, 3),  (Em, 1), (C_, 1), (Am, 2), (D_, 2), (G_, 3), (G_, 3), (G_, 0)]
assert len(B) * 2 == TOTAL
ARP = [0, 2, 1, 3, 0, 2, 3, 2, 1, 3, 2, 0, 1, 2, 3, 1]
for b, ((ch, root), lv) in enumerate(B):
    t0 = b * 2.0; x = harmonium([c for c in ch] + [root + 12], 2.25); i = int(t0 * SR); mus[i:i + len(x)] += x * (.75 + .12 * lv)
    if lv >= 1:
        for q, r_, l in ((0, 0, .5), (.75, 0, .25), (1.0, 7, .45), (1.5, 12 if lv > 2 else 0, .4)): M(bass(root + r_ - (12 if root + r_ > 52 else 0), l + .15), t0 + q, 0, .42)
        nt = sorted(ch) + [min(ch) + 12]
        for s_ in range(16):
            if lv == 1 and s_ % 4 not in (0, 3): continue
            if lv == 2 and s_ % 2 and R.random() < .5: continue
            M(santoor(nt[ARP[(s_ + (b % 2) * 5) % 16] % len(nt)] + 12), t0 + s_ * .125 + (.018 if s_ % 2 else 0), -.5 + (s_ % 5) * .25, .20 if s_ % 4 else .30)
    for s_ in range(4): M(tock(s_ % 2), t0 + s_ * .5, (-.25, .25)[s_ % 2], .30 if lv else .5)
    if lv >= 2:                                                         # keherwa-style tabla loop
        for s_, st in enumerate("G.n.te n.G.n.teN".replace(" ", ".")):
            tt = t0 + s_ * .125 + (.015 if s_ % 2 else 0)
            if st == "G": M(ge(.62), tt, 0); M(na(.22), tt, .15)
            elif st in "nN": M(na(.34 if st == "n" else .26), tt, .2)
            elif st in "te": M(te(.42), tt, -.15)
    if lv >= 3:
        for s_ in range(8): M(shaker(.55 if s_ % 2 else .3), t0 + s_ * .25, .45)
        for q in (.5, 1.5): n = int(.14 * SR); tt = np.arange(n) / SR; M(bandnoise(n, 1100, 6500, R) * (np.exp(-tt * 40) + .6 * np.exp(-np.abs(tt - .012) * 260)), t0 + q, -.1, .22)
x = harmonium([43, 59, 62, 67, 71], 3.2, .02); i = int((TOTAL - 1.9) * SR); mus[i:i + len(x)] += x * 1.1
for k, m in enumerate((59, 62, 67, 71, 74, 79, 83)): M(santoor(m + 0, 2.2), TOTAL - 2.0 + k * .07, -.4 + k * .13, .4)
M(ge(1.0), TOTAL - 2.0); M(ge(.9), TOTAL - 1.75)
mus *= np.interp(np.arange(len(mus)) / SR, [0, .3, TOTAL - .5, TOTAL - .02], [0, 1, 1, 0])[:, None]


# ---------------------------------------------------------------- effects
def P(scene, sig, t, pan=0., g=1.): place(fx, sig, START[scene - 1] + t, pan, g)


def fall(d, f0=1900, f1=420):                                           # firework whistle
    t = t_axis(d); f = f0 * (f1 / f0) ** (t / d) + 22 * np.sin(2 * np.pi * 9 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .05, .1, 1) * .35


def bell(m=57, d=3.5):                                                  # tower bell, inharmonic partials
    t = t_axis(d); f = hz(m); return sum(np.sin(2 * np.pi * f * r * t) * q * np.exp(-t * dd) for r, q, dd in ((.5, .5, .9), (1, .9, 1.3), (1.19, .55, 1.7), (1.5, .4, 2.2), (2, .5, 2.4), (2.74, .25, 4), (3.76, .15, 6))) * np.minimum(1, t / .003) * .35


def ratchet(d, r0=26, r1=26):                                           # clock hands being wound
    o = np.zeros(int((d + .1) * SR)); t = 0.
    while t < d: c = tock(int(t * 50) % 2); i = int(t * SR); c = c[:len(o) - i]; o[i:i + len(c)] += c; t += 1 / (r0 + (r1 - r0) * t / d)
    return o


def chuff(d):                                                           # steam engine
    o = np.zeros(int((d + .3) * SR)); n = int(.2 * SR); e = np.exp(-np.arange(n) / SR * 16)
    for i in range(int(d / .16)): j = int(i * .16 * SR); o[j:j + n] += bandnoise(n, 250, 3200, R) * e * (1 if i % 4 == 0 else .6)
    return o


def whistle(d=.9): t = t_axis(d); return sum(np.sin(2 * np.pi * f * (1 + .004 * np.sin(2 * np.pi * 6 * t)) * t) for f in (587, 740, 880)) * env(d, .06, .2, 1) * .16


def crowd(d):                                                           # many detuned vowel voices, no words
    t = t_axis(d); x = np.zeros(len(t))
    for i in range(26): f = 120 * 2 ** (R.random() * 1.3) * (1 + .06 * np.sin(2 * np.pi * (1.2 + 2 * R.random()) * t + R.random() * 6)); x += (2 * ((np.cumsum(f) / SR + R.random()) % 1) - 1) * (.5 + .5 * np.sin(2 * np.pi * (.8 + 1.8 * R.random()) * t + R.random() * 6))
    y = sum(sosfilt(butter(2, [c * .82, c * 1.2], "band", fs=SR, output="sos"), x) * a for c, a in ((620, 1), (1150, .7), (2500, .25))); return y / np.abs(y).max() * np.clip(t / (d * .75), 0, 1) ** 1.3 * np.clip((d - t) / .5, 0, 1)


def coin(p=1.): t = t_axis(.5); return sum(np.sin(2 * np.pi * f * p * t) * a * np.exp(-t * dd) for f, a, dd in ((3100, .5, 12), (4730, .4, 16), (6900, .25, 22))) * .5


def crash(d=1.3): t = t_axis(d); x = bandnoise(len(t), 150, 5000, R) * np.exp(-t * 5); return x + sum(np.pad(bandnoise(2400, 300, 3500, R) * np.exp(-np.arange(2400) / 500), (int(q * SR), len(t)))[:len(t)] * .7 for q in R.random(14) * .8)


def water(d, rng): n = int(d * SR); t = np.arange(n) / SR; return bandnoise(n, 250, 1800, rng) * (.5 + .3 * np.sin(2 * np.pi * .43 * t) + .2 * np.sin(2 * np.pi * 1.1 * t)) * env(d, .5, .5, 1)


W = lambda s, t, d=.55, g=.5, up=True, pan=0.: P(s, whoosh(d, R, up), t, pan, g)
tagp = lambda s, *ts: [(P(s, pop(R, 1 + .12 * (i % 3)), t, (-.3, .3)[i % 2], .55), P(s, tear(.12, R), t, 0, .18)) for i, t in enumerate(ts)]
hit = lambda s, t, g=.6: P(s, slam(R), t, 0, g)
# 1 two clocks
W(1, .0, .5, .5); hit(1, .5, .45); hit(1, 1.7, .5); P(1, bell(57), .5, -.4, .4); P(1, bell(60), 1.7, .4, .4); W(1, 2.85, .7, .7); hit(1, 3.45, .4); tagp(1, 3.7, 5.55, 6.1); W(1, 7.1, .5, .5); hit(1, 7.8, .6); tagp(1, 7.75); P(1, squeak(.6, R), 8.35, 0, .25); W(1, 9.4)
# 2 one line, one sun
P(2, chuff(2.9), .1, 0, .5); P(2, whistle(), .35, -.2, .45); tagp(2, 1.18, 3.95); P(2, squeak(.9, R), 2.95, .1, .4); hit(2, 3.85, .4); W(2, 4.6, .7, .4); P(2, riser(2.3, R), 5.2, 0, .22); tagp(2, 6.05, 7.5); P(2, ratchet(1.9, 20, 20), 5.55, 0, .25); P(2, chime(2.), 7.45, -.3, .45); W(2, 9.4)
# 3 back to 1881
P(3, ratchet(2.3, 55, 12), .25, 0, .4); W(3, .2, .9, .4, False); W(3, 1.4, .9, .4, False); hit(3, 2.85, .7); tagp(3, 2.85); W(3, 3.65, .5, .5); hit(3, 4.05, .4); tagp(3, 4.2, 5.7, 7.0); P(3, ratchet(.9, 34, 18), 5.55, .4, .5); P(3, bell(62), 6.5, .3, .3); W(3, 9.4)
# 4 the tower
P(4, bell(52, 4.5), .1, 0, .7); W(4, .5, 1.1, .35, False); tagp(4, 1.6); W(4, 3.75, .5, .5); hit(4, 4.1, .4); [P(4, coin(.9 + .2 * R.random()), 4.5 + i * .07, -.4 + .1 * i, .35) for i in range(7)]; [P(4, pop(R, 1.6), t, p, .5) for t, p in ((5.08, -.3), (5.26, .3), (5.44, 0))]; P(4, chime(1.8), 5.1, 0, .3); hit(4, 6.3, .6); tagp(4, 6.3); P(4, ratchet(.6, 34, 20), 6.55, 0, .45); W(4, 7.4)
# 5 the vote
[(P(5, tear(.14, R), .35 + i * .19, -.3, .3), P(5, pop(R, .8), .62 + i * .19, 0, .3)) for i in range(7)]; hit(5, 1.7, .6); tagp(5, 1.7); P(5, bell(64), 1.72, 0, .35); W(5, 2.95, .6, .6); W(5, 4.2, .6, .6, False); [P(5, coin(.8 + .2 * R.random()), 4.3 + i * .06, -.5, .35) for i in range(9)]; [P(5, pop(R, .6), t, 0, .6) for t in (4.66, 4.86, 5.06)]; W(5, 5.6, .7, .6); hit(5, 6.55, .5); tagp(5, 6.55); P(5, fall(1.3, 900, 220), 8.35, .2, .4); W(5, 9.4)
# 6 the mill
hit(6, .62, .6); tagp(6, .62, 1.8); [P(6, bell(69, 1.2), t, .1, .16) for t in (2.7, 3.1, 3.5)]; W(6, 3.75, .7, .7); P(6, chuff(5.), 4.3, -.5, .14); tagp(6, 4.95, 5.75); P(6, crowd(4.6), 4.95, 0, .32); [P(6, pop(R, .9 + .4 * R.random()), 5.6 + i * .055, R.random() * 1.6 - .8, .16) for i in range(24)]; [hit(6, t, .3) for t in (7.4, 7.75, 8.1)]; P(6, crash(), 8.42, .4, .2); P(6, boom(R), 8.42, .3, .2); P(6, bell(73, 1.5), 8.95, .5, .2); W(6, 9.4)
# 7 the last hands
P(7, ratchet(3.6, 14, 40), .5, 0, .35); [W(7, t, .5, .16, i % 2 == 0) for i, t in enumerate((.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5))]; hit(7, 4.3, .8); tagp(7, .9, 4.3); P(7, bell(52, 4.), 4.3, 0, .5); W(7, 5.0, .6, .5); P(7, ratchet(1.5, 14, 30), 5.85, 0, .6); hit(7, 7.3, .6); P(7, bell(57), 7.3, 0, .5); tagp(7, 7.3); W(7, 9.4)
# 8 the sun
W(8, .1, .6, .4); P(8, bell(64, 3), .4, 0, .3); tagp(8, .95, 3.85, 5.45); P(8, chime(2.4), 5.1, 0, .3); W(8, 6.95, 1.1, .5); P(8, water(6.2, R), 7.7, 0, .16); P(8, riser(1.8, R), 7.7, 0, .22); hit(8, 9.5, .55); P(8, chime(2.5), 9.5, 0, .5); tagp(8, 10.3); hit(8, 10.3, .4); tagp(8, 12.0); P(8, bell(55, 2.), 12.0, 0, .5)

for name, b_, pk in (("music", mus, .75), ("fx", fx, .85)):
    ir = np.stack([R.standard_normal(int(1.1 * SR)) * np.exp(-t_axis(1.1) * 6.5) for _ in range(2)], 1); wet = np.stack([fftconvolve(b_[:, c], ir[:, c])[:len(b_)] for c in range(2)], 1); b_ = b_ + wet / (np.abs(wet).max() + 1e-9) * np.abs(b_).max() * (.16 if name == "music" else .10)
    b_ = np.tanh(b_ / (np.percentile(np.abs(b_), 99.9) + 1e-9) * .8) * pk; b_ = b_[:int(TOTAL * SR)]
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((b_ * 32767).astype("<i2").tobytes())
    print(name, len(b_) / SR, "s  peak", round(float(np.abs(b_).max()), 2))
