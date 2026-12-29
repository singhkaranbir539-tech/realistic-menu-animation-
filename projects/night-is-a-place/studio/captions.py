#!/usr/bin/env python3
"""Build captions.ass: word-synced subtitles, timed from voice/words_tight.json."""
import json
import os

from timing import DELAY, DUR, START
from voice import LINES

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = json.load(open(os.path.join(PROJ, "voice", "words_tight.json")))

INK, PAPER, ORANGE = "&H00FFFFFF", "&H00400A14", "&H002AB6FF"



def ts(t):
    t = max(0.0, t)
    h, m = int(t // 3600), int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def chunks(tokens):
    """Group words into short caption phrases (max 3 words, break after punctuation)."""
    out, cur = [], []
    for i, tok in enumerate(tokens):
        cur.append(i)
        if len(cur) == 3 or tok[-1] in ".,?!" or (len(cur) == 2 and len(tok) > 9):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def main():
    ev = []
    for n in range(1, len(DUR) + 1):
        base = START[n - 1] + DELAY[n - 1]
        words = WORDS[str(n)]["words"]
        words = [dict(w=p, t=w["t"] + w["d"] * i / len(w["w"].split()), d=w["d"] / len(w["w"].split())) for w in words for i, p in enumerate(w["w"].split())]   # the voice service sometimes merges two words
        tokens = LINES[n - 1].split()
        if len(tokens) != len(words):
            tokens = [w["w"] for w in words]
        end_of_line = base + words[-1]["t"] + words[-1]["d"] + 0.35
        for grp in chunks(tokens):
            for k, wi in enumerate(grp):
                t0 = base + words[wi]["t"]
                t1 = base + words[grp[k + 1]]["t"] if k + 1 < len(grp) else None
                if t1 is None:
                    nxt = [g for g in chunks(tokens) if g[0] == grp[-1] + 1]
                    t1 = base + words[nxt[0][0]]["t"] if nxt else min(end_of_line, START[n - 1] + DUR[n - 1] - 0.05)
                parts = []
                for wj in grp:
                    col = ORANGE if wj == wi else INK
                    parts.append(f"{{\\c{col}}}{tokens[wj]}")
                pop = "{\\fscx104\\fscy104\\t(0,90,\\fscx100\\fscy100)}" if k == 0 else ""
                ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},Cap,,0,0,0,,{pop}" + " ".join(parts))
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Black,94,{INK},{INK},{PAPER},&H90200008,0,0,0,0,100,100,-1,0,1,9,5,2,60,60,356,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    path = os.path.join(PROJ, "captions.ass")
    open(path, "w").write(head + "\n".join(ev) + "\n")
    print(path, len(ev), "events")


if __name__ == "__main__":
    main()
