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
session_context: "eighteen-scene simulation video; user ordered instant joins and the strongest scene first for the next one; 25-scene video with instant joins: silence and frozen pictures added up across joins; a 26-scene video: silent and motionless last seconds were found at the assembly, not at the scene"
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

**Second occurrence (2026-12-25, a 25-scene video with instant joins).** The pictures already overlapped at every join, so the joins counted as solved and only their images were checked. Measured on the assembled sound track, the quiet end of one scene and the quiet start of the next added up to 0.6-1.9 s of silence at 11 of 24 joins, and three payoffs stood completely still for 1.0-1.4 s. No single scene showed it: each scene's own silence test passed. Found by the agent before delivery, in the sound of the whole reel, not by the user. This time the limit went into the tools instead of a rule: the assembly prints every silence longer than 0.9 s and the motion check prints every stretch longer than 0.9 s in which the picture does not change.

**Third occurrence (2026-12-28, a 26-scene video).** The assembly barrier did its work: it stopped the build and named four silences of 1.0-1.3 s, all at scene ends. A measurement made then of the last seconds of every scene also found three pictures that stood still for 0.7-1.3 s, all of them after the payoff. Both faults were older than the assembly by hours. The sound check of a single scene had an exception written into it, so a silence that reached the last frame was not reported; and no check looked at the picture of a single scene for stillness.

**What closes it.** The exception is gone from the sound check, and the command that renders a scene now ends with a stillness test of its last three seconds, so the fault is named while the scene is still open. The assembly barrier stays as the second line.
