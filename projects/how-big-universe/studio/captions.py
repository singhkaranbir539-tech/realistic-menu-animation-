#!/usr/bin/env python3
"""Build captions.ass: word-synced subtitles + Vox-style number callouts, timed from voice/words.json."""
import json
import os

from voice import LINES

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = json.load(open(os.path.join(PROJ, "voice", "words.json")))
BLOCK, DELAY = 10.0, 0.25  # assemble.sh delays each take by 250 ms

NAVY, CREAM, SUN, CORAL, INK = "&H005C2216", "&H00D4EEF8", "&H0034CDFF", "&H00455AFF", "&H001B1B1B"

CALLOUTS = {
    1: [("thirteen", "13.8 BILLION\\NYEARS OLD"), ("forty-six", "46 BILLION\\NLIGHT-YEARS AWAY")],
    2: [("Nothing", "NOTHING OUTRUNS\\NLIGHT"), ("speed", "SPEED LIMIT\\NBROKEN?"), ("distance", "OR IS DISTANCE\\NWRONG?")],
    3: [("space", "SPACE\\NSTRETCHES"), ("road", "THE ROAD\\NGROWS LONGER")],
    4: [("ninety-three", "93 BILLION\\NLIGHT-YEARS WIDE"), ("one", "100 BILLION TO\\N2 TRILLION GALAXIES")],
    5: [("only", "ONLY WHAT\\NWE CAN SEE"), ("keeps", "AND IT\\NKEEPS GOING")],
    6: [("two", "250× BIGGER?"), ("infinite", "OR INFINITE"), ("horizon", "JUST OUR\\NHORIZON")],
}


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
    for n in range(1, 7):
        base = (n - 1) * BLOCK + DELAY
        words = WORDS[str(n)]["words"]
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
                    t1 = base + words[nxt[0][0]]["t"] if nxt else min(end_of_line, n * BLOCK - 0.05)
                parts = []
                for wj in grp:
                    col = SUN if wj == wi else CREAM
                    parts.append(f"{{\\c{col}}}{tokens[wj]}")
                pop = "{\\fscx104\\fscy104\\t(0,90,\\fscx100\\fscy100)}" if k == 0 else ""
                ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},Cap,,0,0,0,,{pop}" + " ".join(parts))
        # callouts
        calls = CALLOUTS[n]
        for ci, (anchor, text) in enumerate(calls):
            idx = next(i for i, w in enumerate(words) if w["w"].lower().startswith(anchor.lower()))
            t0 = base + words[idx]["t"] - 0.05
            if ci + 1 < len(calls):
                a2 = calls[ci + 1][0]
                j = next(i for i, w in enumerate(words) if w["w"].lower().startswith(a2.lower()) and i > idx)
                t1 = base + words[j]["t"] - 0.12
            else:
                t1 = n * BLOCK - 0.45
            rot = -3 if (n + ci) % 2 else 2.5
            anim = f"{{\\frz{rot}\\fscx20\\fscy20\\t(0,140,\\fscx112\\fscy112)\\t(140,240,\\fscx100\\fscy100)\\fad(0,120)}}"
            ev.append(f"Dialogue: 2,{ts(t0)},{ts(t1)},Call,,0,0,0,,{anim}{text}")
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Black,80,{CREAM},{CREAM},{NAVY},&H64000000,0,0,0,0,100,100,0,0,3,18,7,2,80,80,330,1
Style: Call,Inter Black,92,{CREAM},{CREAM},{CORAL},&H5A1B1B1B,0,0,0,0,100,100,1,0,3,24,10,8,70,70,200,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    path = os.path.join(PROJ, "captions.ass")
    open(path, "w").write(head + "\n".join(ev) + "\n")
    print(path, len(ev), "events")


if __name__ == "__main__":
    main()
