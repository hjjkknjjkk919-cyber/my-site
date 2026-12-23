---
id: 20
title: "Pauses at scene joins added up to a tenth of the video because pace was judged only inside single scenes"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "assembly of the parts; checks before delivery"
date: 2026-12-23
session_context: "eighteen-scene simulation video; user ordered instant joins and the strongest scene first for the next one"
parked_until:
resolved:
resolution:
reference: "/home/user/my-site/sims/PUBLISH.md"
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** Every scene kept a quiet tail after its payoff, a fade out, a fade in and a slow first second. Each looked fine alone. Measured over the whole video this was 2.8 s per join, 47.5 s of 495 s, of which 8.8 s black. No check looked at it; it was measured only after the user ordered a faster pace. The scenes were also ordered by the reference, not by strength.

**Suggested improvement:** Add a gate to the assembly step, computed from the scene data before any rendering: tail after the payoff plus the wait for the first event of the next scene, per join and in total, with a limit for each; black frames at joins must be zero. Print the scenes in order with one strength score so that a weak opening is visible.

**Principle:** A pause that is harmless in one part is multiplied by the number of parts. Measure slack on the assembled whole, before the expensive step.
