# Gym short, 9:16 (HTML5 Canvas + headless Chromium + ffmpeg)

This pipeline renders `video_1_gym_9x16.mp4`: 1080×1920, 60 fps, 28.0 s (1680 frames), H.264 video with AAC audio.

## Files

- **`index.html`** holds the canvas page, styled with CSS. It loads the Outfit Bold font from `fonts/`.
- **`engine.js`** is a deterministic canvas renderer. It exposes:
  - `window.renderAtTime(t)` — a fixed 60 Hz simulation that is replayed from 0 if you seek backwards.
  - `window.getAudioEvents()`
  - `window.rigStats()`

  It contains:
  - a 3D skeleton with orthographic projection;
  - two-bone IK for the elbows and knees (elbows ≤ 115°, knees always bend forward);
  - barbell flex and plates;
  - particles, rope ribbons and paper-ball physics.
- **`audio.js`** builds the Web Audio foley in an `OfflineAudioContext` and returns a WAV.
- **`render.js`** is the Playwright driver. It runs these steps in order:
  1. render the audio, then normalise it to −14 LUFS with ffmpeg (two-pass `loudnorm`);
  2. step through every frame and pipe it as PNG to `ffmpeg -f image2pipe -vcodec png -r 60 -i -`;
  3. mux the video and audio;
  4. run the checks: ffprobe, loudness, black safe zones on the stills, rig limits, and `ls -lh`.
- **`probe.js`** renders a few chosen times to PNG for quick checks.

## Commands

```
node scripts/gym9x16/render.js research_output/gym9x16
node scripts/gym9x16/probe.js /tmp/x 1,16,26.2
```

## Outputs

The render writes these files to `research_output/gym9x16/`:

- `video_1_gym_9x16.mp4`
- `frame_01_hook.png` (1.0 s)
- `frame_16_blood_250kg.png` (16.0 s)
- `frame_26_apathy.png` (26.2 s)
