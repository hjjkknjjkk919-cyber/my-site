---
id: 27
title: "Live numbers taken straight from a noisy simulation flickered between two values for single frames"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "on-screen percentages and ranking tables of rendered scenes"
date: 2026-12-25
session_context: "final checks of a 25-scene simulation video; final checks of a rebuilt first scene; new scene with a synchronisation percentage"
parked_until:
resolved:
resolution:
reference:
commands_verified: none
next_actor:
use_evidence:
escalated:
---

**Issue:** Two scenes of one video drew live readouts directly from the state of the simulation, a ranking table and four percentages. Near a tie or a rounding boundary the shown value jumped back and forth within a few frames (324 changes closer than 0.1 s apart in one 21-second scene). Both faults were found only by the frame-to-frame motion check at the very end, so each one cost a new render and a new assembly.

**Suggested improvement:** Put the steadying into the shared drawing kit, not into single scenes. A percentage changes only when the true value has moved more than 0.8 of a unit away from the shown one, and it is exact on the last frame. A place in a table changes only after it has held for about a quarter of a second (a median over 17 frames). Every new live number goes through that helper by default.

**Principle:** A value read live from a noisy process flickers at ties and rounding boundaries; show it through a small dead band built into the shared display code, and make the final value exact.

**Second kind (2026-12-26).** The shared counter helper already held every number for at least four frames, but it had an exception: a value that has settled is let through at once. A regular update fell one frame before the final value, so 9,087 stood for a single frame between 8,613 and 9,161. The steadying was in place, and the exception was the hole. The helper now skips every number that would stand for fewer frames than the limit and keeps the previous one instead. A steadying helper is tested on the property itself ("every shown value stands at least k frames") over a real recording, not only on its main rule.

**Third time (2026-12-26).** A new scene showed a percentage computed by its own code path and not by the shared helper, and 43, 42, 43 appeared within three frames. Found by an own frame check before delivery, not by the user. The helper only helps when a new scene cannot draw a live number without it: the drawing call for the counter should take the raw series and do the steadying itself, so that no scene can hand it a ready-made flickering value.
