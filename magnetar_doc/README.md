# The Magnetic Monsters: 20-minute documentary pipeline

Local assembly pipeline (FFmpeg + Pillow + NumPy). It makes **no AI/API calls** and costs no tokens or credits to run.

## Files
| File | Purpose |
|---|---|
| `shot_list.json` | Source of truth: 5 acts, 36 shots, 131 sub-shots (5-10 s each), HUD text, global style lock + negative prompt |
| `build_documentary.py` | Validates the timeline, exports the generation queue + EDL, renders the master |
| `generation_queue.csv` | One row per clip to generate: file name, slot length, length to generate (5/10 s), full prompt |
| `timeline.edl` | CMX 3600 EDL (131 events) for DaVinci Resolve / Premiere |

## Workflow
```bash
python build_documentary.py plan              # validate + write queue/EDL
python build_documentary.py render --preview  # 640x360 check of the full 20 min
python build_documentary.py render            # 1080p master (slow preset; ~45-60 min on 4 cores)
python build_documentary.py render --only shot_01 shot_02
```

1. Generate each row of `generation_queue.csv` at 16:9 and save it as `assets/<file_name>` (e.g. `assets/shot_01_b.mp4`).
   Clips are trimmed to their slot; a clip shorter than its slot holds its last frame (no visible loop jump).
2. Missing clips get a starfield placeholder in `build_temp/` (never written to `assets/`), so renders always complete.
3. Optional audio: `assets/voiceover.wav|mp3` and `assets/ambient_music.wav|mp3`. Music is sidechain-ducked under
   the voice, fades out over the last 6 s, and the mix is normalized to -14 LUFS (YouTube target).

Fades to black happen only at act boundaries; inside an act, shots hard-cut. HUD text fades in/out per shot.
