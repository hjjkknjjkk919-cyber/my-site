---
id: 6
title: "Project voice rule (Dima always screams at top of lungs, stability 0, compressor) produced screams the user called fake"
status: open
type: internal
skill: []
proposes_skill: []
target_file: [CLAUDE.md]
siblings_checked: "none — no skill family; target is the project instruction file (style section, Ozvuchka bullet)"
area: "CLAUDE.md style section, voice-over bullet: Dima always yells via eleven_v3 [screaming at the top of his lungs]"
date: 2026-12-01
session_context: "Shkaf episode re-cut after final render; user feedback on the rendered voice track"
parked_until:
resolved:
resolution:
reference: "scripts/shkaf_audio.py (old settings backed up as public/audio/shkaf/orig_scream/)"
commands_verified: none
---

**Issue:** The style section of CLAUDE.md says Dima always screams (eleven_v3 with a global `[screaming at the top of his lungs]` prefix). The pipeline applied it to every non-calm Dima line with stability 0.0, plus an extra compressor and +4 dB. After the final render the user said the screams sound fake ("не правдые крики"). Regenerated with stability 0.5 (Natural), per-line emotion tags only, and no compressor.

**Suggested improvement:** Update the voice bullet in CLAUDE.md. Dima's lines carry per-line emotion tags (shouting, panicked, desperate) at stability ~0.5. No global top-of-lungs prefix, no extra compression. Before regenerating a whole cast, send the user a short sample of 3–4 lines.

**Principle:** A blanket intensity modifier applied to every line flattens emotion into one register and reads as fake; vary intensity per line and validate the voice on a short sample before rendering everything.
