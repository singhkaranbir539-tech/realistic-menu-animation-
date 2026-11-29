import numpy as np, json, subprocess, os
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile

SR = 48000; T = 60.6; N = int(SR * T)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def mf(m): return 440.0 * 2 ** ((m - 69) / 12)
def stereo(x, pan=0.0):
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    return np.stack([x * l, x * r], 1)
def place(bus, sig, t0):
    i = int(t0 * SR)
    if i < 0: sig = sig[-i:]; i = 0
    if i >= len(bus): return
    j = min(len(bus), i + len(sig)); bus[i:j] += sig[: j - i]
def env_adsr(n, a, r, sus=1.0):
    e = np.ones(n) * sus; na = int(a * SR); nr = int(r * SR)
    if na > 0: e[:na] = np.linspace(0, 1, na) ** 1.5 * sus
    if nr > 0: e[-nr:] *= np.linspace(1, 0, nr) ** 1.6
    return e
def lp(x, fc, order=2):
    sos = butter(order, fc / (SR / 2), 'low', output='sos'); return sosfilt(sos, x, axis=0)
def hp(x, fc, order=2):
    sos = butter(order, fc / (SR / 2), 'high', output='sos'); return sosfilt(sos, x, axis=0)
def bp(x, lo, hi, order=2):
    sos = butter(order, [lo / (SR / 2), hi / (SR / 2)], 'band', output='sos'); return sosfilt(sos, x, axis=0)

dry = np.zeros((N, 2)); send = np.zeros((N, 2)); sfx = np.zeros((N, 2)); amb = np.zeros((N, 2))

# ---------- pads ----------
def pad_note(m, dur, amp, bright=4.0, vib=0.0, pan=0.0, a=1.2, r=1.5):
    n = int(dur * SR); tt = np.arange(n) / SR; out = np.zeros(n)
    for det in (-0.07, 0.0, 0.07):
        f = mf(m + det)
        ph = 2 * np.pi * f * tt + (vib * np.sin(2 * np.pi * 5.1 * tt + det * 30) / 5.1 if vib else 0)
        for h in range(1, 11):
            if f * h > 9000: break
            out += np.sin(h * ph + det * h) / h * np.exp(-h / bright)
    out *= env_adsr(n, a, r) * amp / 3
    return stereo(out, pan)

def chord(notes, t0, dur, amp, bright, vib=0.0, rev=0.45):
    for k, m in enumerate(notes):
        s = pad_note(m, dur, amp, bright, vib, pan=(k / max(1, len(notes) - 1) - 0.5) * 0.8)
        place(dry, s * (1 - rev), t0); place(send, s * rev, t0)

D2, A2, D3, F3, A3, C4, E4, D4, F4, A4, C5, E5, G3, Bb2, Bb3, C3, F2, G2, E3 = 38, 45, 50, 53, 57, 60, 64, 62, 65, 69, 72, 76, 55, 46, 58, 48, 41, 43, 52
# 0-10 suspense
chord([D3, A3, E4], -0.5, 6.0, 0.05, 2.0); chord([D3, F3, A3, E4], 5.0, 5.8, 0.055, 2.6)
# 10-20 precise
chord([D3, A3, C4, F4], 10.0, 4.3, 0.045, 3.0); chord([Bb2, F3, A3, D4], 14.0, 3.3, 0.045, 3.0); chord([G2, D3, Bb3, D4], 17.0, 3.4, 0.05, 3.2)
# 20-30 expanding (wider, brighter, with octave)
for i, ch in enumerate([[Bb2, F3, D4, F4, Bb3 + 12], [F2, C4, F4, A4, C5], [C3, G3, E4, G3 + 12, C5], [D2 + 12, A3, F4, A4, D4 + 12]]):
    chord(ch, 20.0 + i * 2.5 - 0.1, 2.9, 0.045, 4.5 + i * 0.4, vib=0.004)
# 30-40 mysterious
chord([D3, A3, 63, F4], 30.0, 5.2, 0.04, 2.2, rev=0.6); chord([G2, D3, Bb3, A4], 34.8, 5.4, 0.04, 2.4, rev=0.6)
# 40-50 accessible, warm
for i, ch in enumerate([[F2 + 12, C4, F4, A4], [C3, G3, E4, G3 + 12], [D3, A3, F4, A4], [Bb2, F3, D4, F4]]):
    chord(ch, 40.0 + i * 2.5 - 0.1, 2.9, 0.042, 3.2, vib=0.003)
# 50-58 building
for i, ch in enumerate([[Bb2, F3, D4, F4], [C3, G3, E4, G3 + 12], [D3, A3, F4, A4], [Bb2, F3, D4, Bb3 + 12], [C3, G3, E4, C5]]):
    chord(ch, 50.0 + i * 1.66 - 0.1, 2.0, 0.04 + i * 0.008, 3.0 + i * 0.6, vib=0.004)
# final: open D with high shimmer, long decay
fin = [D2, A2, D3, A3, D4, A4, 74]
for k, m in enumerate(fin):
    n = int(2.6 * SR); tt = np.arange(n) / SR; f = mf(m)
    s = sum(np.sin(2 * np.pi * f * h * tt * (1 + 0.0007 * k)) / h * np.exp(-h / 3.5) for h in range(1, 8)) * np.exp(-tt * 1.1) * 0.07
    s *= np.minimum(1, tt / 0.03)
    st = stereo(s, (k / 6 - 0.5) * 0.9); place(dry, st * 0.6, 58.3); place(send, st * 0.5, 58.3)

# ---------- sub drone ----------
sub_env = np.interp(t_all, [0, 1, 9, 10, 20, 30, 38, 40, 48, 50, 56, 58.2, 58.3, 60.6], [0.0, 0.11, 0.13, 0.08, 0.07, 0.10, 0.12, 0.06, 0.06, 0.09, 0.12, 0.15, 0.0, 0.0])
sub = (np.sin(2 * np.pi * mf(26) * t_all) + 0.35 * np.sin(2 * np.pi * mf(38) * t_all)) * sub_env
dry += stereo(sub)
fn = int(2.3 * SR); tt = np.arange(fn) / SR
finalsub = (np.sin(2 * np.pi * mf(26) * tt) + 0.5 * np.sin(2 * np.pi * mf(38) * tt)) * np.exp(-tt * 1.3) * 0.38 * np.minimum(1, tt / 0.02)
place(dry, stereo(finalsub), 58.3)

# ---------- plucks 10-20 and 40-50 ----------
def pluck(m, amp, dec=8.0, dur=0.9):
    n = int(dur * SR); tt = np.arange(n) / SR; f = mf(m)
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) + 0.1 * np.sin(6 * np.pi * f * tt)) * np.exp(-tt * dec) * amp * np.minimum(1, tt / 0.003)
arp = [D4, A4, F4, C5, D4, A4, E5, C5]
for i in range(int((19.9 - 10.1) / 0.25)):
    t0 = 10.1 + i * 0.25; m = arp[i % 8] - (4 if 14.0 <= t0 < 17 else 0) * 0
    s = stereo(pluck(m, 0.035 + 0.01 * (i % 4 == 0)), 0.35 if i % 2 else -0.35); place(dry, s * 0.7, t0); place(send, s * 0.4, t0)
arp2 = [F4, A4, C5, A4, E4, G3 + 12, C5, G3 + 12, D4, F4, A4, F4, D4, F4, Bb3 + 12, F4]
for i in range(16):
    t0 = 40.1 + i * 0.5; s = stereo(pluck(arp2[i] + 12, 0.022, 5.0, 1.4), 0.3 if i % 2 else -0.3); place(dry, s * 0.5, t0); place(send, s * 0.6, t0)
# ---------- bells 30-40 ----------
def bell(m, amp, dur=3.0):
    n = int(dur * SR); tt = np.arange(n) / SR; f = mf(m)
    idx = 2.2 * np.exp(-tt * 2.5)
    return np.sin(2 * np.pi * f * tt + idx * np.sin(2 * np.pi * f * 3.5 * tt)) * np.exp(-tt * 1.5) * amp * np.minimum(1, tt / 0.002)
for i, m in enumerate([81, 76, 86, 77, 84, 81, 74]):
    t0 = 30.6 + i * 1.3; s = stereo(bell(m, 0.03), [-0.5, 0.4, -0.2, 0.5, -0.4, 0.2, 0][i]); place(dry, s * 0.4, t0); place(send, s * 0.8, t0)
# ---------- suspense pulses 0-10 ----------
def tom(f0, f1, amp, dec=6.0, dur=0.6):
    n = int(dur * SR); tt = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-tt * 18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * dec) * amp
for i, t0 in enumerate(np.arange(4.0, 9.6, 0.5)):
    place(dry, stereo(tom(90, 52, 0.05 + 0.012 * i)), t0)
# ---------- build 55.5-58.3: ostinato + toms ----------
for i, t0 in enumerate(np.arange(55.5, 58.25, 0.125)):
    a = 0.012 + 0.035 * ((t0 - 55.5) / 2.75) ** 1.5
    s = stereo(pluck(D3 if i % 4 else D2 + 12, a, 14, 0.3), 0.25 if i % 2 else -0.25); place(dry, s, t0); place(send, s * 0.3, t0)
for t0, a in [(50.0, 0.18), (53.05, 0.12), (55.5, 0.14), (56.6, 0.14), (57.3, 0.17), (57.75, 0.2), (58.0, 0.24)]:
    place(dry, stereo(tom(110, 45, a, 4.0, 1.0)), t0)

# ---------- reverb ----------
irn = int(3.2 * SR); itt = np.arange(irn) / SR
ir = np.stack([rng.standard_normal(irn), rng.standard_normal(irn)], 1) * np.exp(-itt * 2.2)[:, None]
ir = lp(ir, 6000); ir[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))[:, None]
ir /= np.sqrt((ir ** 2).sum(0)) * 1.2
wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:N] for c in range(2)], 1)
music = dry + wet

# ---------- SFX synth ----------
def noise(d): return rng.standard_normal(int(d * SR))
def whoosh(d, f0, f1, amp, shape=1.0, rev=False):
    n = int(d * SR); x = noise(d); tt = np.linspace(0, 1, n)
    # crossfade between a low band and a high band to emulate a filter sweep
    lo = lp(x, max(f0, f1) if not rev else f0); hi = hp(x, min(f0, f1))
    mix = lo * (1 - tt) + hi * tt if f1 > f0 else hi * (1 - tt) + lo * tt
    e = np.sin(np.pi * tt) ** shape if not rev else tt ** 2.5 * (1 - np.maximum(0, (tt - 0.92) / 0.08))
    return mix * e * amp
def blip(f0, f1, amp, d=0.35):
    n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** np.minimum(1, tt / 0.08)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 12) * amp
    s += np.sin(2 * np.pi * 2 * f1 * tt + 1.5 * np.exp(-tt * 20) * np.sin(2 * np.pi * 5.2 * f1 * tt)) * np.exp(-tt * 9) * amp * 0.35
    return s
for t0, f0, f1 in [(10.05, 500, 760), (11.5, 520, 1040), (13.5, 600, 1200), (16.0, 700, 1400)]:
    s = stereo(blip(f0, f1, 0.09)); place(sfx, s, t0); place(send, s * 0.5, t0)
place(sfx, stereo(whoosh(1.3, 300, 6000, 0.05)), 18.4)
for t0 in [18.5, 19.5, 20.5, 21.5]:
    n = int(0.06 * SR); tt = np.arange(n) / SR
    c = (np.sin(2 * np.pi * 3100 * tt) * 0.6 + np.sin(2 * np.pi * 1250 * tt)) * np.exp(-tt * 140) * (0.11 if t0 < 21 else 0.05)
    place(sfx, stereo(c, 0.1), t0)
for t0, d, f0, f1, a in [(1.7, 1.4, 200, 5000, 0.10), (19.2, 1.3, 300, 4000, 0.08), (21.55, 0.9, 4000, 200, 0.06), (28.6, 1.5, 150, 3000, 0.07), (38.2, 1.8, 3000, 150, 0.07), (42.0, 2.4, 200, 6000, 0.06), (47.6, 2.4, 5000, 150, 0.07), (55.3, 0.6, 300, 3000, 0.06)]:
    place(sfx, stereo(whoosh(d, f0, f1, a), 0.15), t0)
# cosmic riser
n = int(2.9 * SR); tt = np.arange(n) / SR; x = noise(2.9)
r1 = hp(x, 800) * (tt / 2.9) ** 2.2 * 0.07
f = 110 * 2 ** (tt / 2.9 * 1.0); r2 = np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / 2.9) ** 2 * 0.05
place(sfx, stereo(r1 + r2), 55.4)
# Earth / space air 22-30, tunnel hum, lab hum
n = int(8.2 * SR); x = lp(noise(8.2), 500); tt = np.arange(n) / SR
place(amb, stereo(x * 0.05 * np.minimum(1, tt / 0.8) * np.minimum(1, (8.2 - tt) / 0.6)), 22.0)
n = int(1.9 * SR); tt = np.arange(n) / SR
place(amb, stereo((np.sin(2 * np.pi * 50 * tt) * 0.05 + np.sin(2 * np.pi * 100 * tt) * 0.02 + lp(noise(1.9), 900) * 0.04) * np.minimum(1, tt / 0.2)), 50.0)
n = int(2.5 * SR); tt = np.arange(n) / SR
place(amb, stereo((np.sin(2 * np.pi * 120 * tt) * 0.012 + np.sin(2 * np.pi * 31 * tt) * 0.06 * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * tt)) + hp(noise(2.5), 4000) * 0.006) * np.minimum(1, tt / 0.2) * np.minimum(1, (2.5 - tt) / 0.2)), 53.0)

# ---------- ElevenLabs SFX ----------
def load(path, tempo=1.0):
    af = f"atempo={tempo}," if abs(tempo - 1) > 1e-4 else ""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', f"{af}aresample=48000", '-ac', '2', '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
def fadeio(x, a=0.05, r=0.3):
    n = len(x); e = np.ones(n); na, nr = int(a * SR), int(r * SR); e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return x * e[:, None]
imp = load('sfx/impact.mp3'); col = load('sfx/collision.mp3'); out = load('sfx/outdoor.mp3'); tun = load('sfx/tunnel.mp3')
def norm(x, peak): return x / (np.abs(x).max() + 1e-9) * peak
place(sfx, norm(imp, 0.32), 0.0)
place(sfx, norm(imp, 0.18), 30.0)
place(sfx, norm(imp, 0.3), 58.28)
place(sfx, norm(col, 0.22), 52.1)
place(sfx, norm(tun, 0.22), 49.95)
o = fadeio(norm(out, 0.11), 0.6, 1.2)[: int(8.8 * SR)]; o = fadeio(o, 0.6, 1.2); place(amb, o, 40.0)

# ---------- voice ----------
timing = json.load(open('timing.json'))
vo = np.zeros((N, 2))
for tm in timing:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f"vo{tm['i']}.mp3", '-af',
        (f"atempo={tm['tempo']:.5f}," if tm['tempo'] > 1.0001 else "") + "highpass=f=70,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=2,deesser=i=0.35,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,aresample=48000",
        '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    place(vo, stereo(x / (np.abs(x).max() + 1e-9) * 0.7), tm['offset'])

# ducking envelope
mono = np.abs(vo[:, 0]); win = int(0.03 * SR)
envv = np.convolve(mono, np.ones(win) / win, 'same')
att, rel = np.exp(-1 / (0.03 * SR)), np.exp(-1 / (0.35 * SR))
e = np.zeros_like(envv); acc = 0.0
step = 64
ds = envv[::step]; es = np.zeros_like(ds)
a2, r2 = np.exp(-step / (0.03 * SR)), np.exp(-step / (0.35 * SR))
for i, v in enumerate(ds):
    acc = a2 * acc + (1 - a2) * v if v > acc else r2 * acc + (1 - r2) * v; es[i] = acc
e = np.repeat(es, step)[:N]
duck = 1 - 0.55 * np.clip(e / 0.06, 0, 1)

mix = vo * 1.0 + (music * 0.62 + amb * 0.8) * duck[:, None] + sfx * (0.55 + 0.45 * duck[:, None])
tail = np.ones(N); tail[int(60.0 * SR):] = np.linspace(1, 0, N - int(60.0 * SR)); mix *= tail[:, None]
mix = hp(mix, 25)
mix /= np.abs(mix).max() * 1.12
wavfile.write('mix_raw.wav', SR, mix.astype(np.float32))
wavfile.write('music_only.wav', SR, (music * duck[:, None]).astype(np.float32) / max(1e-9, np.abs(music).max()))
print('peak ok', N / SR)
def db(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-12)
for a,b in [(0,10),(10,20),(20,30),(30,40),(40,50),(50,60)]:
    i,j=int(a*SR),int(b*SR)
    print(a,b,'vo %.1f'%db(vo[i:j]),'music %.1f'%db((music*0.62*duck[:,None])[i:j]),'sfx %.1f'%db(sfx[i:j]*0.75),'amb %.1f'%db(amb[i:j]))
