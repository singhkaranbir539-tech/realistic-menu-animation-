#!/usr/bin/env python3
"""Voice every scene line with edge-tts (Christopher) and report durations."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
VOICE = "en-US-ChristopherNeural"
LINES = [
    "The universe is thirteen point eight billion years old. So how can we see things forty-six billion light-years away?",
    "Nothing outruns light. So either the universe broke its own speed limit, or our idea of distance is wrong.",
    "The trick is that space itself stretches. While the light traveled toward us, the road beneath it kept growing longer.",
    "That stretch gives us a bubble ninety-three billion light-years wide, holding somewhere between one hundred billion and two trillion galaxies.",
    "But that bubble only marks how far light has had time to reach us. The universe itself keeps going, far beyond it.",
    "It may be two hundred fifty times bigger, or infinite. That oldest light was never the edge, just our horizon.",
]
def main():
    env = dict(os.environ, SSL_CERT_FILE="/root/.ccr/ca-bundle.crt")
    proxy = os.environ.get("HTTPS_PROXY", "")
    only = [int(a) for a in sys.argv[1:]] or range(1, 7)
    rate = os.environ.get("RATE", "+0%")
    for i in only:
        out = os.path.join(PROJ, "voice", f"block{i:02d}.mp3")
        for attempt in range(4):
            cmd = ["edge-tts", "--voice", VOICE, f"--rate={rate}", "--text", LINES[i - 1], "--write-media", out]
            if proxy:
                cmd[1:1] = ["--proxy", proxy]
            r = subprocess.run(cmd, env=env, capture_output=True)
            if r.returncode == 0 and os.path.getsize(out) > 0:
                break
        d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
        print(f"block{i:02d} {d}s")


if __name__ == "__main__":
    main()
