#!/usr/bin/env python3
"""Voice every scene line with edge-tts (Ryan) and report durations."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
VOICE = "en-GB-RyanNeural"
LINES = [
    'In June nineteen thirty-five, a rocket lifted off from a riverbank in India. Its passengers were a rooster, and a hen.',
    'The man behind it was Stephen Smith of Calcutta. He had been a policeman, a customs officer, and a dentist.',
    "But his real obsession was the mail. Where there was no bridge, letters crossed rivers by boat. Smith wanted them to cross by rocket.",
    'His first attempt flew from a ship toward a lighthouse. It exploded in midair. Somehow, almost every letter survived.',
    'So he kept going. In the Himalayan kingdom of Sikkim, his rockets carried tea, sugar, and cigarettes across a river.',
    'Then came Adam and Eve. Loaded in with one hundred eighty-nine letters, the two birds were fired across the Damodar River.',
    'And both of them survived. The birds reportedly lived out their days in a private zoo in Calcutta, safely on the ground.',
    'Smith launched around two hundred seventy rockets. Rocket mail never caught on. But rockets do carry passengers now. The chickens just went first.',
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
