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
R = np.random.default_rng(1935)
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


# one entry per 2 s bar: (chord tones, bass root, level 0-3)
Dm, Gm, A7, F, Bb, C_, D_, G_, Em = ([62, 65, 69], 38), ([62, 67, 70], 43), ([61, 64, 67, 69], 45), ([60, 65, 69], 41), ([62, 65, 70], 46), ([60, 64, 67], 36), ([62, 66, 69], 38), ([62, 67, 71], 43), ([64, 67, 71], 40)
B = [(Dm, 0), (Dm, 2), (Bb, 3), (Gm, 3), (A7, 3),  (Dm, 2), (Gm, 2), (Bb, 2), (A7, 2),  (Dm, 1), (Bb, 1), (F, 1), (C_, 1), (A7, 3),
     (Dm, 1), (Gm, 1), (Bb, 0), (F, 1), (C_, 2),  (Dm, 2), (Bb, 2), (F, 3), (C_, 3), (G_, 3),  (Dm, 2), (Gm, 2), (Bb, 3), (A7, 3), (A7, 0),
     (D_, 3), (G_, 2), (D_, 2), (A7, 2),  (Dm, 2), (Bb, 2), (Gm, 0), (F, 3), (C_, 3), (D_, 3), (D_, 0)]
assert len(B) * 2 == TOTAL
ARP = [0, 1, 2, 3, 2, 1, 2, 1, 0, 2, 1, 3, 2, 3, 1, 2]
for b, ((ch, root), lv) in enumerate(B):
    t0 = b * 2.0; x = harmonium([c for c in ch] + [root + 12], 2.25); i = int(t0 * SR); mus[i:i + len(x)] += x * (.75 + .12 * lv)
    if lv >= 1:
        for q, r_, l in ((0, 0, .5), (.75, 0, .25), (1.0, 7, .45), (1.5, 12 if lv > 2 else 0, .4)): M(bass(root + r_ - (12 if root + r_ > 52 else 0), l + .15), t0 + q, 0, .42)
        nt = sorted(ch) + [min(ch) + 12]
        for s_ in range(16):
            if lv == 1 and s_ % 4 not in (0, 3): continue
            if lv == 2 and s_ % 2 and R.random() < .5: continue
            M(santoor(nt[ARP[(s_ + (b % 2) * 5) % 16] % len(nt)] + 12), t0 + s_ * .125 + (.018 if s_ % 2 else 0), -.5 + (s_ % 5) * .25, .20 if s_ % 4 else .30)
    if lv >= 2:                                                         # keherwa-style tabla loop
        for s_, st in enumerate("G.n.te n.G.n.teN".replace(" ", ".")):
            tt = t0 + s_ * .125 + (.015 if s_ % 2 else 0)
            if st == "G": M(ge(.62), tt, 0); M(na(.22), tt, .15)
            elif st in "nN": M(na(.34 if st == "n" else .26), tt, .2)
            elif st in "te": M(te(.42), tt, -.15)
    if lv >= 3:
        for s_ in range(8): M(shaker(.55 if s_ % 2 else .3), t0 + s_ * .25, .45)
        for q in (.5, 1.5): n = int(.14 * SR); tt = np.arange(n) / SR; M(bandnoise(n, 1100, 6500, R) * (np.exp(-tt * 40) + .6 * np.exp(-np.abs(tt - .012) * 260)), t0 + q, -.1, .22)
x = harmonium([50, 62, 66, 69, 74], 3.2, .02); i = int((TOTAL - 1.9) * SR); mus[i:i + len(x)] += x * 1.1
for k, m in enumerate((62, 66, 69, 74, 78, 81, 86)): M(santoor(m + 0, 2.2), TOTAL - 2.0 + k * .07, -.4 + k * .13, .4)
M(ge(1.0), TOTAL - 2.0); M(ge(.9), TOTAL - 1.75)
mus *= np.interp(np.arange(len(mus)) / SR, [0, .3, TOTAL - .5, TOTAL - .02], [0, 1, 1, 0])[:, None]


# ---------------------------------------------------------------- effects
def P(scene, sig, t, pan=0., g=1.): place(fx, sig, START[scene - 1] + t, pan, g)


def roar(d, rng, lo=60, hi=1400):                                       # rocket burn
    n = int(d * SR); x = bandnoise(n, lo, hi, rng) + .35 * bandnoise(n, 1400, 6000, rng); t = np.arange(n) / SR; fl = 1 + .35 * np.interp(t, np.arange(0, d + .1, .04), rng.random(int(d / .04) + 4)[:len(np.arange(0, d + .1, .04))]); return x * fl * env(d, .08, min(.5, d * .4), 1.3)


def fuse(d, rng):
    n = int(d * SR); x = bandnoise(n, 3000, 12000, rng) * .25; k = rng.random(n) > .9988; x += np.convolve(k * rng.standard_normal(n) * 1.5, np.exp(-np.arange(200) / 30), "same"); return x * env(d, .05, .1, 1)


def fall(d, f0=1900, f1=420):                                           # firework whistle
    t = t_axis(d); f = f0 * (f1 / f0) ** (t / d) + 22 * np.sin(2 * np.pi * 9 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .05, .1, 1) * .35


def cluck(p=1., crow=False):                                            # synthetic chicken: buzzy source through two formants
    d = .62 if crow else .13; t = t_axis(d); f = (430 + 330 * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7 if crow else 520 * np.exp(-t * 4) + 160 * np.exp(-((t - .03) / .02) ** 2)) * p
    ph = np.cumsum(f) / SR; src = 2 * (ph % 1) - 1 + .15 * R.standard_normal(len(t)); y = sum(sosfilt(butter(2, [c * .8, c * 1.25], "band", fs=SR, output="sos"), src) * a for c, a in ((1150 * p, 1.2), (2500 * p, .9), (3800 * p, .3))); return y * env(d, .008, .05 if not crow else .15, 1) * 1.3


def cackle(s, t, n, p, pan): [P(s, cluck(p * (.95 + .1 * R.random())), t + i * .17, pan, .5) for i in range(n)]


def water(d, rng): n = int(d * SR); t = np.arange(n) / SR; return bandnoise(n, 250, 1800, rng) * (.5 + .3 * np.sin(2 * np.pi * .43 * t) + .2 * np.sin(2 * np.pi * 1.1 * t)) * env(d, .5, .5, 1)


W = lambda s, t, d=.55, g=.5, up=True, pan=0.: P(s, whoosh(d, R, up), t, pan, g)
tagp = lambda s, *ts: [(P(s, pop(R, 1 + .12 * (i % 3)), t, (-.3, .3)[i % 2], .55), P(s, tear(.12, R), t, 0, .18)) for i, t in enumerate(ts)]
hit = lambda s, t, g=.6: P(s, slam(R), t, 0, g)
# 1 lift-off
P(1, water(4.2, R), 0, .2, .16); P(1, fuse(2.4, R), .15, -.2, .55); tagp(1, .86, 3.1); P(1, boom(R), 2.55, 0, .55); P(1, roar(2.0, R), 2.45, 0, .8); W(1, 3.9, .6, .7); P(1, roar(5.4, R), 4.4, 0, .16); tagp(1, 6.45, 7.2); P(1, cluck(1.0, True), 6.42, .1, .55); cackle(1, 7.25, 3, 1.25, .4); W(1, 9.4, .6, .6)
# 2 hats
W(2, .3); tagp(2, 1.42, 2.2, 4.22, 5.0, 6.18); P(2, squeak(.55, R), .95, 0, .35); [(W(2, t - .28, .3, .3, False), hit(2, t + .2, .45)) for t in (4.1, 4.88, 6.06)]; W(2, 7.4, .6, .6)
# 3 mail, boat, rocket
[P(3, tear(.16, R), .2 + i * .13, R.random() * 1.4 - .7, .28) for i in range(11)]; hit(3, .95, .4); tagp(3, 1.7); W(3, 2.35, .8, .6, False); P(3, water(7, R), 2.8, 0, .28); P(3, squeak(.16, R), 3.5, 0, .5); P(3, squeak(.16, R), 3.68, 0, .5); tagp(3, 3.62, 5.6); [P(3, creak(.7, R, 60, 95), t, -.3, .10) for t in (4.6, 6.2)]; P(3, roar(1.9, R), 7.7, 0, .7); P(3, fall(1.3, 900, 1700), 7.85, .2, .22); tagp(3, 8.36); W(3, 9.4)
# 4 the explosion
P(4, water(10, R), 0, 0, .22); tagp(4, .6); P(4, roar(3.1, R), 1.22, -.1, .5); P(4, fall(3.0, 700, 1900), 1.3, .1, .22); P(4, boom(R), 4.32, 0, 1.0); hit(4, 4.32, 1.0); P(4, bandnoise(int(1.2 * SR), 200, 5000, R) * np.exp(-t_axis(1.2) * 5), 4.32, 0, .6); [P(4, tear(.14, R), 4.8 + i * .16, R.random() * 1.6 - .8, .2) for i in range(12)]; tagp(4, 5.3, 6.95); P(4, zip_(.9, R), 6.95, 0, .22); P(4, chime(1.8), 7.92, 0, .35); W(4, 9.4)
# 5 Sikkim
tagp(5, .55, 3.4); P(5, squeak(1.8, R), 1.05, 0, .22); W(5, 3.95, .6, .7); P(5, roar(5.0, R), 4.45, 0, .24); tagp(5, 4.6, 5.14, 5.64, 6.30); [P(5, pop(R, 1.6), t, 0, .5) for t in (5.05, 5.55, 6.2)]; P(5, roar(1.1, R), 8.95, .2, .7); W(5, 9.3)
# 6 Adam and Eve
W(6, .25, .4, .4); W(6, .55, .4, .4); tagp(6, .9, 1.28); cackle(6, 1.0, 2, 1.0, -.4); cackle(6, 1.4, 2, 1.3, .4); cackle(6, 1.85, 2, 1.1, 0); W(6, 2.2); hit(6, 2.98, .3); hit(6, 3.18, .3); tagp(6, 3.2); [P(6, tear(.09, R), 3.45 + i * .075, 0, .22) for i in range(24)]; P(6, zip_(1.0, R), 3.25, 0, .18); W(6, 4.95); P(6, fuse(.6, R), 5.3, -.4, .5); P(6, boom(R), 5.8, 0, .5); P(6, roar(2.4, R), 5.65, 0, .8); P(6, cluck(1.1, True), 6.2, 0, .45); tagp(6, 6.6); P(6, fall(1.1), 6.95, .3, .45); hit(6, 7.98, 1.0); P(6, tear(.5, R), 8.0, .3, .4); tagp(6, 8.45)
# 7 survivors
cackle(7, .55, 3, 1.0, -.2); cackle(7, .95, 4, 1.25, .3); hit(7, 1.05, .5); P(7, chime(2.2), 1.1, 0, .4); W(7, 2.75, 1.0, .5); tagp(7, 4.82, 5.72); cackle(7, 6.75, 2, 1.0, -.3); cackle(7, 7.1, 2, 1.25, .3); W(7, 7.4)
# 8 from 270 to first class
[P(8, pop(R, 1.2 + .8 * i / 40), .35 + i * .047, R.random() * 1.6 - .8, .13) for i in range(40)]; tagp(8, 1.0, 2.38, 4.5); hit(8, 4.5, .6); P(8, zip_(1.0, R, 60, 20), 4.7, 0, .3); W(8, 5.7, .6, .6); P(8, boom(R), 6.85, 0, .8); P(8, roar(5.0, R, 40, 1100), 6.75, .2, .75); cackle(8, 9.05, 3, 1.0, -.4); cackle(8, 9.3, 3, 1.25, -.1); hit(8, 10.3, .5); tagp(8, 10.3); P(8, cluck(1.0, True), 11.5, -.2, .6)

for name, b_, pk in (("music", mus, .75), ("fx", fx, .85)):
    ir = np.stack([R.standard_normal(int(1.1 * SR)) * np.exp(-t_axis(1.1) * 6.5) for _ in range(2)], 1); wet = np.stack([fftconvolve(b_[:, c], ir[:, c])[:len(b_)] for c in range(2)], 1); b_ = b_ + wet / (np.abs(wet).max() + 1e-9) * np.abs(b_).max() * (.16 if name == "music" else .10)
    b_ = np.tanh(b_ / (np.percentile(np.abs(b_), 99.9) + 1e-9) * .8) * pk; b_ = b_[:int(TOTAL * SR)]
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((b_ * 32767).astype("<i2").tobytes())
    print(name, len(b_) / SR, "s  peak", round(float(np.abs(b_).max()), 2))
