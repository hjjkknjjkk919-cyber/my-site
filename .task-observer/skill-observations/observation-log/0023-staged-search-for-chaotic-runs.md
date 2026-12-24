---
id: 23
title: "Whole random runs of a chaotic simulation were sampled for a quality that builds up step by step; a staged branch search found a better run in about a minute"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "choosing the run of a physics scene that is shown to the viewer"
date: 2026-12-24
session_context: "a scene where a hero grows by eating smaller numbers; the shown run needed steady growth, no pauses and a finale at a set time"
parked_until:
resolved:
resolution:
reference:
commands_verified: "timings read from the search logs of this session: 16,000 whole runs in 301 s, 8,000 in 76 s, staged search in 77 s"
next_actor: review
use_evidence:
escalated:
---

**Issue:** The run to be rendered was picked by sampling whole runs with random starts and scoring each one at the end. Three rounds (about 13 minutes of machine time) were spent, and the score was re-tuned after each, because almost no random run is good along its whole length: the best of the first rounds were too short or stood still for five seconds in the middle. A staged search was then written: score runs only up to 3 seconds, keep the best, branch each by moving the bodies a thousandth of a pixel, extend by 2.5 seconds, repeat. The first small batch gave a run better than all earlier ones in 77 seconds. Two larger variants did worse: in one all surviving branches came from very few starts, in the other each start got too few branches.

**Suggested improvement:** When a shown run must meet requirements along its whole length, write the staged search first: a score that works on a partial run, several survivors per stage, an invisible perturbation as the branch, the start and the branch points stored so the run replays exactly. Look at the growth curve of the winner, not only at the total score, before rendering.

**Principle:** When quality accumulates over time, do not sample complete attempts and judge them at the end. Keep the best beginnings and vary only what follows.
