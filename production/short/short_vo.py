"""Punchy narration for the vertical Short (Kokoro, same voice blend as the documentary)."""
import json, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from narration import synth, VOICE_MIX, MODEL, VOICES, SR

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LINES = [
    ("hook",  "One hour on this planet... costs you seven years on Earth.", 0.98),
    ("real",  "Sounds like movie magic. But the physics is real.", 1.02),
    ("bh",    "This is a black hole. It bends light so hard, you can see the back of its own disk.", 1.05),
    ("time",  "And near it, time itself slows down.", 0.98),
    ("gps",   "That's not theory. GPS satellites correct for it every single day.", 1.05),
    ("ligo",  "In 2015, we detected two black holes colliding, as ripples in spacetime.", 1.05),
    ("eht",   "In 2019, we finally photographed one.", 1.0),
    ("fall",  "But fall inside... and no signal can ever come back out.", 0.98),
    ("tess",  "Interstellar imagined what's in there.", 1.0),
    ("end",   "The truth? Nobody knows. Yet.", 0.95),
]

def main():
    from kokoro_onnx import Kokoro
    k = Kokoro(MODEL, VOICES)
    style = sum(w * k.get_voice_style(v) for v, w in VOICE_MIX.items())
    os.makedirs(f"{ROOT}/work/short", exist_ok=True)
    out = []
    for key, text, sp in LINES:
        a = synth(k, style, text, sp)
        sf.write(f"{ROOT}/work/short/vo_{key}.wav", a, SR)
        out.append(dict(key=key, text=text, dur=round(len(a) / SR, 3)))
        print(key, out[-1]["dur"])
    json.dump(out, open(f"{ROOT}/work/short/vo.json", "w"), indent=1)

if __name__ == "__main__":
    main()
