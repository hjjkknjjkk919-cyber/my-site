# Stick-race engine (1920×1080, 60 FPS)

This folder holds a Python engine that renders three "who wins" stick-race shorts. The shorts are 16:9 with three lanes.

- `engine.py` is the core. It contains:
  - A skeletal rig with nested joints: hip, neck, head, shoulder, elbow, hand, knee, foot and toe.
  - Elbows bend 0–115° (forward only) and knees bend 0–155°.
  - Gaits driven by phase, with foot planting.
  - Segments that use easing curves, Hermite curves and parabolas.
  - Ragdoll, roll and lie poses.
  - A particle system, 12-frame motion trails, and camera shake (`amp *= 0.86` per frame).
  - A skia renderer.
- `props.py` contains the animated obstacles: pistons, flamethrowers, sawblades, lasers, portals, mines and walls.
- `v1_iq.py`, `v2_hp.py` and `v3_luck.py` are the storyboards, one per short.
- `audio.py` synthesizes the event-synced sound effects with numpy and writes them out with `wave`.
- `run.py` renders all three shorts in parallel, muxes in AAC audio, then runs `verify.py`.
- `verify.py` checks the output:
  - MSE between consecutive frame pairs.
  - The right safety margin and the timing of finish-line crossings.
  - ffprobe results and file sizes.

```
python3 scripts/stickrace/run.py research_output/stickrace          # all three videos
python3 scripts/stickrace/preview.py v2_hp sheet.jpg 1.0,9.5,24.8 2  # light contact sheet
```

## Requirements

You need these installed: `skia-python` (which needs `libegl1` and `libgl1`), `numpy`, `scipy` and `ffmpeg`.

## Fonts

The fonts live in `fonts/`:

- Big Shoulders and Outfit, both under the SIL OFL.
- DejaVu Sans Bold.
