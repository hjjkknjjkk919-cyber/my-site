---
id: 24
title: "A search that rewarded a growing count chose the runs in which the simulation was broken"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "score of an automatic search over simulation runs"
date: 2026-12-24
session_context: "a scene where every crushed ball becomes three; the run to be shown was picked by a staged search that maximised the number of balls; a second scene of the same kind in the same video, one day later"
parked_until:
resolved:
resolution:
reference:
commands_verified: "counts and overlaps read from the search log and from a per-frame overlap printout of this session: 467 to 1,509 balls in one crossing, mean overlap about one radius"
next_actor: review
use_evidence:
escalated:
---

**Issue:** The search returned a run whose count jumped from 467 to 1,509 in one crossing of the blades. The circle of that size holds about a thousand balls, so the number could not be real. The cause was in the placement of new balls: free room was checked against other balls only, never against the blades or the closing slots, so newborns landed between the blades, were crushed again at once and set off a chain reaction. The score gave these runs the top places because it rewarded a high count and knew no limit. It came to light only when overlaps were printed for the winner. The placement was fixed and the whole search had to be run again, and once more after the score itself was found to prefer 1, 5, 7 over the clean 1, 3, 9.

**Suggested improvement:** Before the first long search, write down what cannot be true and make the score reject it: more bodies than the container holds, overlap above a set share of a radius, one body processed twice in the same event. Run the check on a single random run first, then start the search. When a rule places new bodies, test it against every obstacle in the scene, moving ones included.

**Principle:** An optimiser finds the hole in the model before it finds quality. Give it the limits of the possible together with the goal, and look at a surprising best result as a likely fault.

**Second occurrence (2026-12-25).** A new scene of the same kind (moving bars squash a ball, four come out) was again picked by growth. The best run reached the wanted count; a single frame looked at by eye showed balls lying half inside each other, mean overlap 0.73 of a diameter in the last two seconds. The rule of this entry was written down and not applied before the first search. The repair: a printed overlap measure next to the count of every run, a capacity for every region of the scene, moving parts that stop against a packed crowd, and the search repeated; mean overlap fell to 0.08.

**Addition to the improvement:** Two occurrences with the rule written down, so it needs a barrier: the shared scene kit computes the overlap itself, and the search function refuses to rank a run above a set overlap. A scene cannot then forget to ask.
