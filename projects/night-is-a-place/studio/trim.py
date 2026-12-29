#!/usr/bin/env python3
"""Tighten the pauses: shorten every gap between words to MAXGAP -> voice/tightNN.wav + voice/words_tight.json."""
import json, os, subprocess
import numpy as np
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "voice"); SR = 48000; MAXGAP = .40; LEAD = .04
W = json.load(open(f"{P}/words.json")); out = {}
for k, v in W.items():
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{P}/block{int(k):02d}.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    ws = v["words"]; keep = []; cur = max(0, ws[0]["t"] - LEAD); shift = cur; nw = [dict(ws[0], t=ws[0]["t"] - shift)]
    for p, q in zip(ws, ws[1:]):
        end = p["t"] + p["d"]; gap = q["t"] - end
        if gap > MAXGAP:                                        # cut the quietest stretch: keep a tail after p and a short lead before q
            tail = MAXGAP - .10; keep.append((cur, end + tail)); cur = q["t"] - .10; shift += gap - MAXGAP
        nw.append(dict(q, t=q["t"] - shift))
    end = ws[-1]["t"] + ws[-1]["d"]; keep.append((cur, min(len(a) / SR, end + .30))); f = int(.012 * SR); segs = []
    for s, e in keep:
        x = a[int(s * SR):int(e * SR)].copy(); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); segs.append(x)
    x = np.concatenate(segs); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{P}/tight{int(k):02d}.wav"], input=x.tobytes())
    out[k] = {"dur": len(x) / SR, "words": nw}; print(k, "end %.2f" % (nw[-1]["t"] + nw[-1]["d"]), " ".join("%s@%.2f" % (w["w"], w["t"]) for w in nw))
json.dump(out, open(f"{P}/words_tight.json", "w"), indent=1)
