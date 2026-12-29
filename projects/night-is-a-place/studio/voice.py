#!/usr/bin/env python3
"""Voice every scene line with edge-tts (Christopher) and report durations."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
VOICE = "en-US-ChristopherNeural"
RATE = "+8%"
LINES = [
    "Night isn't a time. It's a place. And every evening, you get dragged straight into it.",
    "Because night is just a shadow. Earth's shadow. And it's way bigger than you think.",
    "It stretches one point four million kilometers into space. More than three times farther than the Moon. And when the whole Moon flies into it, it turns red.",
    "So, can you outrun the night? At the equator, its edge races at sixteen hundred seventy kilometers an hour. Faster than sound.",
    "But Concorde was faster. Some flights left London after sunset, and passengers watched the sun come back up. In the west.",
    "Astronauts have it worse. The space station crashes through night about sixteen times a day.",
    "Now the best part. You can watch the shadow coming. Right after sunset, turn your back to the sun. See that dark blue band? That's Earth's shadow, climbing into the sky.",
    "Look tonight, and tell me if you catch it. It was never getting late. You were just moving. Because",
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
