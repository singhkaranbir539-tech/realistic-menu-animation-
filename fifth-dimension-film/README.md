# Can We Actually See the Fifth Dimension?

A 60-second, 9:16 (1080×1920, 30 fps) science documentary rendered procedurally with three.js in headless Chromium.

| Time | Scene |
|------|-------|
| 0–10 s | Macro eye → 4D polytope projections → single glowing point |
| 10–20 s | 0D point → 1D line → 2D square → 3D cube → miniature room with clock |
| 20–30 s | Worldline through successive moments → Earth (NASA Blue Marble), curved spacetime grid, orbiting satellite |
| 30–40 s | Kaluza (1921) & Klein (1926), KK metric ansatz, compact circle at every point, line × circle = cylinder |
| 40–50 s | Cable from far away → macro ant (IK tripod gait) walking around it → transparent mathematical cylinder |
| 50–60 s | Accelerator tunnel → detector collision (conceptual) → torsion-balance gravity test → micro-to-galaxy zoom-out |

## Build

```bash
./setup.sh                                  # three.js + Earth textures (from the three-globe npm package)
node render.mjs frames 0 1800 frames        # render all frames (split the range across processes to parallelise)
python3 audio.py                            # score, sound design, ducking -> mix_raw.wav
# then loudness-normalise to -14 LUFS / -1.5 dBTP and mux with ffmpeg (see commit message)
```

- Narration: ElevenLabs "Brian" voice (`tts.py`), word timestamps drive the subtitles (`subs.py`).
- Score: original, synthesised in `audio.py` (pads, plucks, FM bells, sub drone, convolution reverb).
- SFX: synthesised plus four ElevenLabs sound-generation clips in `sfx/`.
- Scientific framing: extra dimensions are presented as hypothetical; on-screen notes mark visualisations as simplified/analogies.
