# INTERSTELLAR: Beyond Space and Time

*The Real Science Behind the Impossible.* This is a 240-second science documentary that uses the film *Interstellar* (2014) as a way into real physics: curved spacetime, wormholes, black holes, time dilation, gravitational waves, the Event Horizon Telescope, and higher dimensions.

It is an independent commentary. It uses **no film footage, stills or soundtrack**. Every 3D element is an original procedural render, and the narration and score are generated from scratch.

## Deliverables (`output/`)

| File | Notes |
|---|---|
| `Interstellar_Documentary_4K_16x9.mp4` | 3840×2160, 30 fps, H.264 + AAC 48 kHz, embedded English subtitle track. **Upscaled (Lanczos) from the 1920×1080 render.** |
| `Interstellar_Documentary_4K_9x16.mp4` | 2160×3840, composed separately for vertical viewing. **Upscaled from 1080×1920.** |
| `Interstellar_Documentary_1080p_16x9.mp4` / `_9x16.mp4` | The native-resolution renders. |
| `Original_Cinematic_Piano.wav` | Original score (D minor, 62 BPM), 48 kHz / 24-bit |
| `English_Narration.wav` | Kokoro TTS narration, placed on the timeline |
| `Final_Mix.wav` | Narration, ducked music and SFX at −14 LUFS integrated, true peak ≤ −1 dBTP |
| `English_Subtitles.srt` | 2 lines max per cue |
| `Source_Attribution.json` | Citations, licences, and the asset use and exclusion log |
| `validation_report.json` | Automated checks: duration, resolution, black frames, audio |

Large video and audio files are git-ignored and delivered alongside the repo.

## Reproduce

```bash
pip install numpy scipy opencv-python-headless pillow matplotlib mido soundfile kokoro-onnx
apt-get install fluidsynth fluid-soundfont-gm fonts-inter
# Kokoro model files -> /opt/kokoro (kokoro-v1.0.onnx, voices-v1.0.bin from the kokoro-onnx GitHub releases)
python3 production/Production_Script.py
```

`production/render_video.py preview` renders contact-sheet stills. `segments --scenes 7` re-renders a single scene.

## How it's made

- **Black holes** (`render/blackhole.py`): per-pixel ray tracing in the Schwarzschild metric. Photon orbits are integrated from u″ = −u + 3u² using RK4. The renderer computes exact thin-disk crossings, including the lensed far side and photon-ring orders. Gravitational redshift and Doppler use g = √(1−3/r)/(1−ΩL_z), and lensed starlight comes from a procedural sky. It is a **non-spinning approximation**: the film's Gargantua spins rapidly (Kerr metric), and the renders are labelled "illustrative" on screen.
- **Diagrams**: the Einstein–Rosen embedding uses Flamm's paraboloid. Photon paths in scene 8 come from the same geodesic table. The tesseract is a real 4D rotation plus perspective projection. The chirp is a Newtonian inspiral with a ringdown.
- **Still-image animation** (user-supplied AI images): each shot has at least 3 motion layers:
  - GrabCut foreground/background separation, for parallax
  - two-phase flow-map swirl on accretion disks
  - fog, dust, water shimmer and light streaks

  The tesseract shot is a mathematically seamless infinite (Droste) zoom.
- **Audio**:
  - Narration: Kokoro-82M, a US-English blend of the `am_michael` and `am_onyx` voices.
  - Score: written procedurally to MIDI and rendered with FluidSynth (FluidR3_GM), plus a synthetic hall reverb.
  - SFX: synthesized from noise and oscillators.
  - Mix: side-chain ducking, then two-pass loudnorm.

## Scientific corrections applied

- "1 hour = 7 years" is a ~61,000× ratio, not "7× slower" (an error in a supplied image). The wrong labels were inpainted out, and the correct ratio appears on screen.
- The shadow is distinguished from the event horizon: the shadow is about 2.6× the horizon radius.
- The Einstein–Rosen bridge is shown as non-traversable, and wormholes, extra dimensions and messages to the past are flagged as unproven.
- GW150914 was detected in 2015 and announced in 2016. Hafele–Keating values come from the 1972 paper.

## Honest limitations

- **4K is upscaled.** The machine had 4 CPU cores and no GPU, so 2 × 7,200 frames were rendered at 1080p and upscaled to 4K with Lanczos and mild sharpening.
- **Blender was not used.** It is not installed and its download host is blocked. The scenes are rendered by a custom Python/NumPy/OpenCV renderer instead, so there is no `.blend` file.
- **No authentic archival media.** Downloads from the EHT, LIGO/GWOSC, Wikimedia and NASA were blocked. As the brief allows, scenes use clearly labelled reconstructions and simulations instead: a typeset 1915 equation page, a schematic Hafele–Keating globe, our model blurred to EHT resolution, and an illustrative chirp. Nothing is presented as an original historical photograph or measured data.
- **Narration pace.** It averages ~140 wpm rather than the requested 125, because the script's ~30-word lines must fit 12-second scenes.
