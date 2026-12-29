#!/usr/bin/env python3
"""Voice every scene line with edge-tts (Ryan) and report durations."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
VOICE = "en-GB-RyanNeural"
LINES = [
    'For half a century, two clocks stared at each other across one Bombay square. And they never agreed. They were thirty-nine minutes apart.',
    'The British wanted one time for all of India, set by a line through the middle. But the sun reaches Bombay thirty-nine minutes later.',
    "They had tried this before. In eighteen eighty-one, the governor put Bombay's offices on Madras time, half an hour ahead of its own sun.",
    'Then came the fight over the university clock tower. The government would pay for its lights, but only if it showed Madras time.',
    'The university voted for Bombay time. So the government pulled its lamp money. But by eighteen eighty-three, the governor had backed down.',
    "In nineteen oh six, they tried again, across India. At one Bombay mill, two thousand workers gathered, and the timekeeper's office was wrecked.",
    "The city's own clocks held out for decades. Only in nineteen fifty-five were their hands finally pushed forward, thirty-nine minutes.",
    "But Bombay time never quite died. The city's Parsi fire temples still keep it for their rituals. After all, nobody ever convinced the sun.",
]
def main():
    env = dict(os.environ, SSL_CERT_FILE="/root/.ccr/ca-bundle.crt")
    proxy = os.environ.get("HTTPS_PROXY", "")
    only = [int(a) for a in sys.argv[1:]] or range(1, len(LINES) + 1)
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
