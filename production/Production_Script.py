"""End-to-end, reproducible production pipeline for 'INTERSTELLAR: Beyond Space and Time'.

    python3 production/Production_Script.py            # everything
    python3 production/Production_Script.py --skip-audio

Steps: narration (Kokoro) -> score (FluidSynth) -> SFX + mix (-14 LUFS) ->
picture segments 16:9 and 9:16 (procedural renderer, 1080p) -> concat ->
4K upscale + mux + embedded subtitles -> validation.
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = f"{ROOT}/output"
PY = sys.executable


def run(*a):
    print("+", " ".join(a), flush=True)
    subprocess.run(list(a), check=True, cwd=HERE)


def assemble(W, H, out_name, upscale_to=None):
    pic = f"{ROOT}/work/picture_{W}x{H}.mp4"
    vf = []
    if upscale_to:
        vf = ["-vf", f"scale={upscale_to[0]}:{upscale_to[1]}:flags=lanczos,unsharp=5:5:0.35"]
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", pic, "-i", f"{OUT}/Final_Mix.wav", "-i", f"{OUT}/English_Subtitles.srt",
           "-map", "0:v", "-map", "1:a", "-map", "2:s", *vf,
           "-c:v", "libx264", "-preset", "medium", "-crf", "18" if upscale_to else "17", "-profile:v", "high",
           "-pix_fmt", "yuv420p", "-r", "30", "-movflags", "+faststart",
           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
           "-t", "240", f"{OUT}/{out_name}"]
    print("+ assemble", out_name, flush=True)
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-audio", action="store_true")
    ap.add_argument("--skip-render", action="store_true")
    ap.add_argument("--jobs", default="4")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if not a.skip_audio:
        run(PY, "narration.py"); run(PY, "music.py"); run(PY, "mix.py")
    for W, H in ((1920, 1080), (1080, 1920)):
        if not a.skip_render:
            run(PY, "render_video.py", "segments", "--w", str(W), "--h", str(H), "--jobs", a.jobs)
        run(PY, "render_video.py", "concat", "--w", str(W), "--h", str(H))
    assemble(1920, 1080, "Interstellar_Documentary_1080p_16x9.mp4")
    assemble(1080, 1920, "Interstellar_Documentary_1080p_9x16.mp4")
    assemble(1920, 1080, "Interstellar_Documentary_4K_16x9.mp4", (3840, 2160))
    assemble(1080, 1920, "Interstellar_Documentary_4K_9x16.mp4", (2160, 3840))
    run(PY, "validate.py")


if __name__ == "__main__":
    main()
