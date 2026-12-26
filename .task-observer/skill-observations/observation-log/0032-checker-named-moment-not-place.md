---
id: 32
title: "A checker named the moment of a fault but not the place, so two guesses were fixed before the real cause was looked at"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "frame-to-frame motion check of rendered scenes"
date: 2026-12-26
session_context: "final checks of a rebuilt first scene of a simulation video"
parked_until:
resolved:
resolution:
reference: "sims/motion_check.py"
commands_verified: "`python3 motion_check.py <part>` — prints the screen position of the flagged cell on an old and on a new render"
next_actor: review
use_evidence:
escalated:
---

**Issue:** The motion check reported one flash with its second, frame and strength. It did not say where on the screen. The agent looked at the most eventful object of the scene, found two plausible causes there (a tail that jumped, a pattern that strobed) and fixed both; each fix cost a render of the scene and a new assembly. The flag stayed at the same frame with the same strength. Printing the flagged cell took one short script and showed the cause at once: a number in the counter, on the other side of the screen, stood for a single frame. The two earlier fixes were real improvements, but neither answered the flag.

**Suggested improvement:** Every automatic check prints where it fired (screen position, object id), and the first step after a flag is a crop of exactly that place over the neighbouring frames. A fix is started only after the crop shows the fault. If a flag keeps the same frame and strength after a fix, the hypothesis was wrong and the next step is the crop, never a second guess. The position is now part of the output of the check.

**Principle:** A detector that says when but not where invites guessing; make it point at the evidence, and look at the evidence before repairing anything.
