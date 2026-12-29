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
session_context: "final checks of a 25-scene simulation video; final checks of a rebuilt first scene; new scene with a synchronisation percentage; building the scenes of a long video, night of 28.12.2026; 2026-12-29 two reworked space scenes of a long simulation video"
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


**Again (2026-12-28): the counter of a new scene jumped 110, 111, 110.** The number of balls "stuck to the wall" of a spinning drum was read straight from the simulation: a ball counted as stuck in every frame in which it touched the wall, so resting balls at the bottom counted too and single balls dropped in and out. The motion check found it as a flash at the counter. Fixed by a stricter definition (a ball counts after it has ridden with the wall through the upper part) and a median over time. The definition of a displayed number has to be written before the scene is drawn, together with the statement that it may only grow (or only fall).

**Again (2026-12-29): the count of pieces in a new scene jumped back and forth 158 times.** Rocks that clump into one body were counted from the contacts of each frame, so two bodies that touched and bounced apart changed the count for one or two frames. The scene had also switched the shared helper off (hold time of one frame), because the count falls by thousands in the first seconds. Found by the frame-to-frame motion check after the full render; the scene had to be rendered again. This time the fix is a barrier and not a sentence: the shared recorder now refuses to save a recording whose counter returns to an earlier value within a tenth of a second more than twelve times, and names the two ways out (count an event only when it is permanent, or take a median). All 29 scenes of the video were run through the same measure: the other 28 pass.
