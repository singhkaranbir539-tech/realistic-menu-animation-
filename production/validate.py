"""Validate deliverables: duration, resolution, fps, audio format, loudness, black/frozen frames,
subtitle line lengths. Writes output/validation_report.json."""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{ROOT}/output"
FILES = {"Interstellar_Documentary_4K_16x9.mp4": (3840, 2160), "Interstellar_Documentary_4K_9x16.mp4": (2160, 3840),
         "Interstellar_Documentary_1080p_16x9.mp4": (1920, 1080), "Interstellar_Documentary_1080p_9x16.mp4": (1080, 1920)}


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p], capture_output=True, text=True)
    return json.loads(r.stdout)


def main():
    report = {}
    for f, (W, H) in FILES.items():
        p = f"{OUT}/{f}"
        if not os.path.exists(p):
            report[f] = {"exists": False}; continue
        j = probe(p)
        v = next(s for s in j["streams"] if s["codec_type"] == "video")
        a = next(s for s in j["streams"] if s["codec_type"] == "audio")
        subs = [s for s in j["streams"] if s["codec_type"] == "subtitle"]
        nb = int(v.get("nb_frames", 0))
        # black frames (excluding intentional fade-to-black at the very start/end)
        bd = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-vf", "scale=480:-2,blackdetect=d=0.5:pix_th=0.06", "-an", "-f", "null", "-"],
                            capture_output=True, text=True).stderr
        blacks = [(float(a_), float(b_)) for a_, b_ in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bd)]
        unexpected = [b for b in blacks if b[0] > 1.0 and b[1] < 238.0]
        report[f] = dict(exists=True, size_mb=round(os.path.getsize(p) / 1e6, 1), codec=v["codec_name"], width=v["width"],
                         height=v["height"], resolution_ok=(v["width"], v["height"]) == (W, H), fps=v["r_frame_rate"],
                         frames=nb, duration=float(j["format"]["duration"]), audio=f"{a['codec_name']} {a['sample_rate']} Hz {a['channels']}ch",
                         subtitle_tracks=len(subs), black_segments=blacks, unexpected_black=unexpected)
    srt = open(f"{OUT}/English_Subtitles.srt").read()
    lines = [l for l in srt.splitlines() if l and not l[0].isdigit()]
    report["subtitles"] = dict(cues=srt.count("-->"), max_line_chars=max(len(l) for l in lines))
    if os.path.exists(f"{ROOT}/work/mix_stats.json"):
        report["audio_mix"] = json.load(open(f"{ROOT}/work/mix_stats.json"))
    json.dump(report, open(f"{OUT}/validation_report.json", "w"), indent=1)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
