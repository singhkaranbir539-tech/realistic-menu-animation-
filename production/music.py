"""Original procedural score: D minor, 62 BPM, 62 bars (= 240 s).

Written from scratch for this film: chord-tone arpeggios over i-VI-iv-V style
progressions plus an original stepwise motif. It intentionally avoids
alternating two-note organ ostinatos and any existing soundtrack melody.
Rendered with FluidSynth + FluidR3_GM (MIT licensed soundfont), then a long
synthetic convolution reverb is added in Python.
"""
import os, subprocess, sys
import numpy as np, soundfile as sf, mido
from scipy.signal import fftconvolve, butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
BPM = 62
BEAT = 60 / BPM
BAR = 4 * BEAT
SR = 48000
rng = np.random.default_rng(7)

PIANO, ORGAN, CELLO, STRINGS, BASS, PAD, HIGHSTR = range(7)
PROGRAMS = {PIANO: 0, ORGAN: 19, CELLO: 42, STRINGS: 49, BASS: 43, PAD: 89, HIGHSTR: 48}

events = []  # (time_s, kind, channel, a, b)


def note(ch, pitch, t, dur, vel):
    vel = int(np.clip(vel + rng.integers(-4, 5), 1, 127))
    t += rng.uniform(0, 0.012) if ch == PIANO else 0
    events.append((t, 1, ch, pitch, vel))
    events.append((t + dur, 0, ch, pitch, 0))


def cc(ch, num, t, val):
    events.append((t, 2, ch, num, int(np.clip(val, 0, 127))))


def ramp(ch, t0, t1, v0, v1, num=11, steps=24):
    for i in range(steps + 1):
        cc(ch, num, t0 + (t1 - t0) * i / steps, v0 + (v1 - v0) * i / steps)


def bt(bar, beat=0.0):
    return bar * BAR + beat * BEAT


# chords as (bass root, upper triad) in MIDI numbers
CH = {
    "Dm": (38, [62, 65, 69]), "Bb": (34, [58, 62, 65]), "Gm": (31, [55, 58, 62]),
    "A": (33, [57, 61, 64]), "Asus": (33, [57, 62, 64]), "F": (29, [57, 60, 65]),
    "C": (36, [55, 60, 64]), "Am": (33, [57, 60, 64]), "Dmadd9": (38, [62, 64, 65, 69]),
    "Eb": (39, [58, 63, 67]), "D": (38, [62, 66, 69]), "Gm6": (31, [55, 58, 64]),
    "Fc": (36, [57, 60, 65]),
}
PROG_A = ["Dm", "Bb", "Gm", "Asus"]
PROG_B = ["Dm", "Fc", "Bb", "Gm", "Eb", "Bb", "Gm6", "A"]
PROG_HOPE = ["Bb", "F", "C", "Dm", "Bb", "F", "Gm", "A"]


def arpeggio(bar, chord, vel, octave=0, pattern=(0, 1, 2, 3, 2, 1, 2, 3), sub=2):
    root, tri = CH[chord]
    tones = [root + 12 + octave] + [p + octave for p in tri] + [tri[0] + 12 + octave]
    step = BEAT / sub
    for i, idx in enumerate(pattern):
        note(PIANO, tones[min(idx, len(tones) - 1)], bt(bar) + i * step, step * 3.2, vel - (6 if i % 2 else 0))


def pad_chord(ch, bar, chord, bars=1, vel=60, octave=0, bass=True):
    root, tri = CH[chord]
    for p in tri:
        note(ch, p + octave, bt(bar), bars * BAR * 0.98, vel)
    if bass:
        note(BASS, root, bt(bar), bars * BAR * 0.98, vel)


# original motif (scale degrees in D minor, beat durations); stepwise rising, falling answer
MOTIF = [(69, 2), (74, 1), (72, 1), (74, 3), (65, 1), (67, 2), (70, 1), (69, 1), (64, 3), (61, 1)]
ANSWER = [(69, 1.5), (70, 0.5), (69, 1), (65, 1), (67, 2), (62, 2), (65, 1.5), (64, 0.5), (62, 2), (61, 2)]


def melody(ch, bar, seq, vel, octave=0, legato=0.95):
    t = bt(bar)
    for p, d in seq:
        note(ch, p + octave, t, d * BEAT * legato, vel)
        t += d * BEAT


def compose():
    # ---- 0-3: opening, sparse isolated notes in darkness
    for t, p, v in [(0.6, 62, 52), (3.4, 69, 46), (5.9, 65, 48), (8.3, 74, 42), (10.1, 64, 40)]:
        note(PIANO, p, t, 5.0, v)
    note(PAD, 38, 0.0, 12.0, 46); note(PAD, 50, 2.0, 10.0, 36)
    ramp(PAD, 0, 6, 30, 100)

    # ---- 3-12: historical / dimensions / earth: gentle repeating motif
    for i, b in enumerate(range(3, 12)):
        c = PROG_A[i % 4]
        arpeggio(b, c, 50 + min(i, 5) * 2, octave=-12)
        if b >= 5:
            note(BASS, CH[c][0], bt(b), BAR * 0.95, 48)
    melody(PIANO, 5, MOTIF, 62)
    melody(PIANO, 9, ANSWER, 60)                       # earth: restrained emotion
    pad_chord(CELLO, 9, "Dm", 1, 44, -12, bass=False); pad_chord(CELLO, 10, "Bb", 1, 46, -12, bass=False)
    pad_chord(CELLO, 11, "Gm", 1, 48, -12, bass=False)

    # ---- 12-18: wormhole: harmonic expansion, strings enter, organ rising
    for i, b in enumerate(range(12, 18)):
        c = PROG_B[i % 8]
        arpeggio(b, c, 54 + i * 2, octave=-12 if i < 3 else 0, pattern=(0, 1, 2, 3, 4, 3, 2, 1))
        pad_chord(STRINGS, b, c, 1, 50 + i * 4, -12 if i % 2 else 0)
    ramp(STRINGS, bt(12), bt(18), 40, 105)
    for b in (15, 16, 17):
        pad_chord(ORGAN, b, PROG_B[(b - 12) % 8], 1, 40 + (b - 15) * 10, -12, bass=False)
    ramp(ORGAN, bt(15), bt(18), 30, 90)
    melody(HIGHSTR, 14, MOTIF[:5], 56, 0, 1.0)

    # ---- 18-22: Gargantua: slow organ crescendo, grand
    for i, (b, c) in enumerate(zip(range(18, 22), ["Dm", "Bb", "Eb", "A"])):
        pad_chord(ORGAN, b, c, 1, 70 + i * 8, 0)
        pad_chord(ORGAN, b, c, 1, 62 + i * 8, -12, bass=False)
        note(ORGAN, CH[c][0], bt(b), BAR, 80)
        pad_chord(STRINGS, b, c, 1, 70 + i * 8, 12, bass=False)
        arpeggio(b, c, 66 + i * 4, octave=0, pattern=(0, 2, 3, 4, 3, 2, 4, 3))
    ramp(ORGAN, bt(18), bt(21, 3), 70, 127); ramp(STRINGS, bt(18), bt(22), 80, 120)
    melody(PIANO, 18, [(74, 2), (77, 1), (76, 1), (74, 4), (70, 2), (72, 1), (74, 1), (73, 4)], 84, 12)

    # ---- 22-25: anatomy: low atmospheric piano, organ released
    ramp(ORGAN, bt(22), bt(22, 2), 90, 0)
    for i, b in enumerate(range(22, 25)):
        c = ["Dm", "Gm", "Asus"][i]
        note(PIANO, CH[c][0] + 12, bt(b), BAR, 50)
        note(PIANO, CH[c][1][1] - 12, bt(b, 1.5), 3 * BEAT, 40)
        note(PIANO, CH[c][1][2], bt(b, 2.5), 3 * BEAT, 38)
        note(PAD, CH[c][0] + 12, bt(b), BAR, 50)

    # ---- 25-31: Miller / time dilation: emotional piano (ticks are in the SFX layer)
    for i, b in enumerate(range(25, 31)):
        c = ["Dm", "Bb", "F", "C", "Gm", "A"][i]
        arpeggio(b, c, 52, octave=-12, pattern=(0, 1, 2, 1, 3, 1, 2, 1))
        pad_chord(CELLO, b, c, 1, 50, -12, bass=False)
    melody(PIANO, 25, [(69, 3), (65, 1), (67, 2), (69, 1), (70, 1), (69, 4), (67, 2), (65, 1), (64, 1),
                       (65, 3), (62, 1), (64, 2), (65, 2), (64, 4), (61, 4)], 66)
    ramp(CELLO, bt(25), bt(31), 60, 100)

    # ---- 31-34: evidence: investigative piano
    for i, b in enumerate(range(31, 34)):
        c = ["Dm", "Am", "Bb"][i]
        arpeggio(b, c, 50, octave=0, pattern=(0, 2, 1, 3, 2, 4, 3, 2))
        note(BASS, CH[c][0], bt(b), BAR, 44)

    # ---- 34-37: merger: deep organ pulse + rising strings
    for i, b in enumerate(range(34, 37)):
        c = ["Gm", "Eb", "Asus"][i]
        for k in range(4):
            note(ORGAN, CH[c][0] + 12, bt(b, k), BEAT * 0.8, 70 + i * 6)
        pad_chord(STRINGS, b, c, 1, 60 + i * 10, 0, bass=False)
        note(BASS, CH[c][0], bt(b), BAR, 70)
    ramp(ORGAN, bt(34), bt(37), 60, 100); ramp(STRINGS, bt(34), bt(37), 50, 110)
    ramp(ORGAN, bt(37), bt(37, 2), 100, 0)

    # ---- 37-40: EHT image: wonder, high register piano
    for i, b in enumerate(range(37, 40)):
        c = ["D", "Bb", "F"][i] if i else "Dm"
        arpeggio(b, c, 54, octave=12, pattern=(0, 2, 3, 4, 3, 2, 3, 4))
        pad_chord(PAD, b, c, 1, 50, 0, bass=False)
    melody(PIANO, 38, [(81, 2), (79, 1), (77, 1), (76, 4)], 60)

    # ---- 40-43: Cooper's sacrifice: emotional crescendo peak
    for i, b in enumerate(range(40, 43)):
        c = ["Bb", "Gm", "A"][i]
        arpeggio(b, c, 76 + i * 4, octave=0, pattern=(0, 1, 2, 3, 4, 3, 2, 1), sub=2)
        pad_chord(STRINGS, b, c, 1, 90 + i * 6, 12, bass=True)
        pad_chord(CELLO, b, c, 1, 86, -12, bass=False)
        pad_chord(ORGAN, b, c, 1, 70 + i * 8, -12, bass=False)
    ramp(STRINGS, bt(40), bt(42, 3), 90, 127); ramp(ORGAN, bt(40), bt(42, 3), 50, 110)
    melody(PIANO, 40, [(77, 2), (79, 1), (81, 1), (82, 3), (81, 1), (79, 2), (77, 1), (76, 1), (76, 4)], 92, 0)
    ramp(STRINGS, bt(42, 3), bt(43), 127, 10); ramp(ORGAN, bt(42, 3), bt(43), 110, 0)

    # ---- 43-46: event horizon: near silence, distant notes
    note(PAD, 26, bt(43), 3 * BAR, 40)
    ramp(PAD, bt(43), bt(46), 70, 30)
    note(PIANO, 86, bt(44, 1), 6, 30); note(PIANO, 81, bt(45, 2), 6, 26)

    # ---- 46-52: tesseract: layered arpeggios, strings, organ, building to a peak
    for i, b in enumerate(range(46, 52)):
        c = PROG_B[i % 8]
        arpeggio(b, c, 56 + i * 5, octave=-12, pattern=(0, 1, 2, 3, 4, 3, 2, 1))
        if i >= 1:
            arpeggio(b, c, 48 + i * 5, octave=12, pattern=(4, 3, 2, 3, 4, 3, 2, 3), sub=4) if False else \
                [note(PIANO, CH[c][1][j % 3] + 12, bt(b) + j * BEAT / 3, BEAT / 3 * 2.5, 44 + i * 5) for j in range(12)]
        pad_chord(STRINGS, b, c, 1, 60 + i * 8, 0, bass=True)
        if i >= 2:
            pad_chord(ORGAN, b, c, 1, 56 + i * 8, -12, bass=False)
    ramp(STRINGS, bt(46), bt(51, 3), 50, 127); ramp(ORGAN, bt(48), bt(51, 3), 40, 120)
    melody(CELLO, 48, MOTIF, 80, -12, 1.0)
    ramp(STRINGS, bt(51, 3), bt(52, 2), 127, 30); ramp(ORGAN, bt(51, 3), bt(52), 120, 0)

    # ---- 52-55: watch: emotional solo piano
    melody(PIANO, 52, [(69, 2), (74, 1), (72, 1), (74, 3), (77, 1), (76, 2), (74, 1), (72, 1), (73, 4)], 64)
    for b, c in zip(range(52, 55), ["Dm", "Bb", "A"]):
        note(PIANO, CH[c][0] + 12, bt(b), BAR, 46)
        note(PIANO, CH[c][1][0] - 12, bt(b, 1), 3 * BEAT, 38)

    # ---- 55-59: hope: strings + piano in relative major colours
    for i, b in enumerate(range(55, 59)):
        c = PROG_HOPE[i]
        arpeggio(b, c, 58 + i * 3, octave=0, pattern=(0, 2, 3, 4, 3, 2, 1, 2))
        pad_chord(STRINGS, b, c, 1, 70 + i * 5, 0, bass=True)
        pad_chord(HIGHSTR, b, c, 1, 50 + i * 5, 12, bass=False)
    ramp(STRINGS, bt(55), bt(58, 3), 60, 112)
    melody(PIANO, 55, [(74, 2), (77, 1), (76, 1), (72, 4), (74, 2), (76, 1), (77, 1), (81, 4),
                       (79, 2), (77, 1), (76, 1), (77, 4)], 72)

    # ---- 59-62: resolution: Picardy D major, long ring-out
    melody(PIANO, 59, [(70, 2), (69, 1), (67, 1), (66, 4)], 60)
    pad_chord(STRINGS, 59, "Gm", 1, 70, 0); pad_chord(STRINGS, 60, "D", 2, 64, 0)
    ramp(STRINGS, bt(60), 239.5, 100, 0)
    for p, d in [(50, 0), (57, 0.15), (62, 0.3), (66, 0.45), (69, 0.6), (74, 0.8)]:
        note(PIANO, p, bt(60) + d, 9.0, 52)
    note(PIANO, 78, bt(61, 1), 5.5, 36)


def write_midi(path):
    mid = mido.MidiFile(ticks_per_beat=480)
    tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM)))
    for ch, prog in PROGRAMS.items():
        tr.append(mido.Message("program_change", channel=ch, program=prog, time=0))
        tr.append(mido.Message("control_change", channel=ch, control=91, value=70, time=0))
        tr.append(mido.Message("control_change", channel=ch, control=11, value=100, time=0))
    pans = {PIANO: 64, ORGAN: 64, CELLO: 44, STRINGS: 84, BASS: 64, PAD: 64, HIGHSTR: 92}
    vols = {PIANO: 104, ORGAN: 74, CELLO: 86, STRINGS: 82, BASS: 84, PAD: 70, HIGHSTR: 64}
    for ch in PROGRAMS:
        tr.append(mido.Message("control_change", channel=ch, control=10, value=pans[ch], time=0))
        tr.append(mido.Message("control_change", channel=ch, control=7, value=vols[ch], time=0))
    tr.append(mido.Message("control_change", channel=PIANO, control=64, value=0, time=0))
    ev = sorted(events, key=lambda e: (e[0], e[1]))
    last = 0
    for t, kind, ch, a, b in ev:
        tick = int(round(t / BEAT * 480)); dt = max(0, tick - last); last += dt
        if kind == 1:
            tr.append(mido.Message("note_on", channel=ch, note=a, velocity=b, time=dt))
        elif kind == 0:
            tr.append(mido.Message("note_off", channel=ch, note=a, velocity=0, time=dt))
        else:
            tr.append(mido.Message("control_change", channel=ch, control=a, value=b, time=dt))
    mid.save(path)


def hall_ir(seconds=4.8):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)).astype(np.float32)
    env = np.exp(-t * 6.9 / seconds)[:, None]
    ir *= env
    sos = butter(2, 5000, "low", fs=SR, output="sos")   # darker tail
    ir = sosfilt(sos, ir, axis=0)
    ir[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None]
    return ir / np.sqrt(np.sum(ir ** 2))


def main():
    compose()
    os.makedirs(f"{ROOT}/work", exist_ok=True)
    mid = f"{ROOT}/work/score.mid"; raw = f"{ROOT}/work/score_dry.wav"
    write_midi(mid)
    subprocess.run(["fluidsynth", "-ni", "-q", "-r", str(SR), "-g", "0.5", "-F", raw, SF2, mid], check=True)
    x, sr = sf.read(raw, dtype="float32")
    assert sr == SR
    n = int(240 * SR)
    x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    ir = hall_ir()
    wet = np.stack([fftconvolve(x[:, c], ir[:, c])[:n] for c in range(2)], 1)
    y = 0.72 * x + 0.55 * wet
    fade = int(3 * SR); y[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 2
    y *= 0.89 / np.max(np.abs(y))
    sf.write(f"{ROOT}/output/Original_Cinematic_Piano.wav", y, SR, subtype="PCM_24")
    print("music written", y.shape, "events", len(events))


if __name__ == "__main__":
    main()
