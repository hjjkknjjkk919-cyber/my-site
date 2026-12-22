---
id: 7
title: "Render time was quoted from an early, light frame and came out too low for the whole video"
status: open
type: open-source
skill: []
proposes_skill: []
target_file: ["CLAUDE.md"]
siblings_checked: "none — no skill family registered in this workspace"
area: "time estimates before a render decision (Sims, real 3D)"
date: 2026-12-22
session_context: "quoting how long a 20-second real 3D video takes before asking the user whether to make it"
parked_until:
resolved:
resolution:
reference:
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** The user was told how long the full video would take on the strength of one measured frame. That frame came from an early moment with 32 glass marbles. The last quarter of the video holds 1,024 marbles, and there a frame costs about three times as much. The quoted total was too low by roughly a factor of two and had to be corrected after the user had already decided.

**Suggested improvement:** Before a time is quoted for a render decision, measure at least two small frames: a light one and the heaviest one (most objects, most glass, largest moving surface). Quote the total from both, weighted by how long each phase lasts.

**Principle:** A cost measured on one sample holds for the whole only when the sample is typical. In a scene that grows, measure the heaviest moment first and let it set the estimate.
