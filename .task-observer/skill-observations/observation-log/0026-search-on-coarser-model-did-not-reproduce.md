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
session_context: "a video of 24 simulated scenes; the starting values of each scene were picked by an automatic search"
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
