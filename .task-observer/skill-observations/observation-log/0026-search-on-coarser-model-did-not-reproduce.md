---
id: 26
title: "A search ran on a coarser grid than the final simulation, and its winner did not reproduce"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "parameter search before a long simulation"
date: 2026-12-25
session_context: "a video of 24 simulated scenes; the starting values of each scene were picked by an automatic search; one scene of a later video, seed search with a drawing cache"
parked_until:
resolved:
resolution:
reference:
commands_verified: "none"
next_actor: review
use_evidence:
escalated:
---

**Issue:** To save time the search for good starting values ran on a coarser grid than the final simulation. The winner was then run at full resolution and took a different course: the events that had made it the best run did not happen. The search had measured the coarse model, and in a system where small differences grow, the two models part after the first few events. The search had to be repeated at the final resolution.

**Suggested improvement:** Search with exactly the settings of the final run (grid, time step, number type, order of operations) and save time elsewhere: compiled code, parallel starts, stopping bad runs early. If a coarse pass is unavoidable, treat its result as a list of candidates, run the best twenty at final settings and choose among those. Store the winner's key numbers and compare them with the final run before rendering.

**Principle:** A result found on a simplified model belongs to that model. Where small differences grow, only a search on the real model finds something the real model will repeat.

**Second occurrence (2026-12-28, another video, another cause).** The search and the final run used the same grid and the same code, and still parted. The picture layers that the collision field is built from came from a drawing cache: on the first call the cache returned the freshly drawn floating-point values, on every later call the saved, rounded integers. The search had run on the fresh values, the final run read the saved ones, and the difference of less than one grey step was enough to send the balls another way. Fixed by making the cache return exactly what it saves, on the first call as well, and by a repeat test: the winner is run twice, once with an empty cache and once with a full one, and the two courses must be equal number for number. Add this test to the improvement above: before a search starts, prove that one seed gives the same course twice, with the cache cleared in between.
