#!/usr/bin/env python3
"""Voice every scene line with edge-tts (Christopher) and report durations."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
VOICE = "en-US-ChristopherNeural"
LINES = [
    "Sit perfectly still. Right now, you are moving faster than any bullet ever fired. You just can't feel it.",
    "Start small. At the equator, Earth's spin carries you at sixteen hundred seventy kilometers an hour. Faster than sound.",
    "Meanwhile, Earth races around the Sun at one hundred seven thousand kilometers an hour. That's New York to London in three minutes.",
    "And the Sun isn't parked either. It drags us around the Milky Way at roughly eight hundred thousand kilometers an hour.",
    "So why don't you feel it? Because your body only notices changes in speed. And this ride is almost perfectly smooth.",
    "Measured against the oldest light in the universe, you've traveled twenty thousand kilometers since this video began. Still sitting still?",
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
