# Gym short, 9:16 (HTML5 Canvas + headless Chromium + ffmpeg)

This pipeline renders `video_1_gym_9x16_v2.mp4`: 1080×1920, 60 fps, 37.0 s (2220 frames), H.264 video with AAC audio.

The story has three columns:

- **AGGRESSION:** two jocks laugh at him. He racks the bar and pants with his head down, then screams with the camera pushed in. He adds weight, grows muscle on every rep, finishes first, flexes, and gets the WIN.
- **DISCIPLINE:** he finishes 100 KG at a steady pace, racks the bar and walks away.
- **EGO:** he is hit with paper balls, throws the bar down and screams at the bullies. A third guy walks up and kicks his shin, and he falls. He rises again with wings and does ten reps with 250 KG plates. His shin cracks at 95 %, and everyone laughs.

## Files

The page loads its scripts as classic scripts that share one global scope, in this order:

1. **`core.js`**: constants, math, colours, characters, and the 3D rig. The rig uses an orthographic projection and two-bone IK. Elbows are limited to ≤ 115° and knees always bend forward. `P.rot` handles whole-body falls.
2. **`story.js`**: rep schedules, percentage counters, and the poses of the three lifters. It also holds the free-bar physics for the thrown and dropped bar.
3. **`cast.js`**: the background cast (jocks, hoodie bullies, the third guy), per-column camera keyframes, plates, bar sag, and shake.
4. **`draw.js`**: the set with depth (wall, perspective floor, platform, light cone), the rack, the barbell, faces, and the lifters.
5. **`fx.js`**: effects (rage, halo, wings, shin crack), cast drawing, particles, the HUD, and punch text.
6. **`main.js`**: the 60 Hz simulation, frame composition, the end card, the public API, and the audio events.
7. **`audio.js`**: Web Audio foley in an `OfflineAudioContext`. It also plays the ElevenLabs one-shots in `sfx/` (screams, laughs, crack, wheeze, rebirth, victory), which `render.js` passes to it as base64.

Other files:

- **`render.js`**: the Playwright driver. It renders the audio, normalises it with two-pass `loudnorm` to −14 LUFS, pipes the frames to ffmpeg, muxes, and then runs the checks:
  - ffprobe;
  - loudness;
  - black safe zones on the stills;
  - rig limits.
- **`probe.js`**: renders chosen times to PNG.
- **`rigcheck.js`**: checks the rig limits over the whole timeline for every character.

## Commands

```
node scripts/gym9x16/render.js research_output/gym9x16
node scripts/gym9x16/probe.js /tmp/x 3,12.6,29.5
node scripts/gym9x16/rigcheck.js
```

## Outputs

The render writes these files to `research_output/gym9x16/`:

- `video_1_gym_9x16_v2.mp4`
- `v2_frame_12_scream.png`
- `v2_frame_15_rebirth.png`
- `v2_frame_29_win.png`
