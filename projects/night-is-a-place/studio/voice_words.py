#!/usr/bin/env python3
"""Re-voice each line with edge-tts and record word timings (voice/blockNN.mp3 + voice/words.json)."""
import asyncio, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edge_tts
from voice import LINES, VOICE, RATE  # noqa  (voice.py runs on import only under __main__? see guard below)

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

async def one(i, text):
    out = os.path.join(PROJ, "voice", f"block{i:02d}.mp3")
    words = []
    for attempt in range(4):
        try:
            c = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary", proxy=os.environ.get("HTTPS_PROXY") or None)
            words = []
            with open(out, "wb") as f:
                async for ch in c.stream():
                    if ch["type"] == "audio":
                        f.write(ch["data"])
                    elif ch["type"] == "WordBoundary":
                        words.append({"w": ch["text"], "t": ch["offset"] / 1e7, "d": ch["duration"] / 1e7})
            break
        except Exception as e:
            print("retry", i, e)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
    print(f"block{i:02d} {dur:.2f}s {len(words)} words")
    return {"dur": dur, "words": words}

async def main():
    res = {}
    for i, t in enumerate(LINES, 1):
        res[i] = await one(i, t)
    json.dump(res, open(os.path.join(PROJ, "voice", "words.json"), "w"), indent=1)

asyncio.run(main())
