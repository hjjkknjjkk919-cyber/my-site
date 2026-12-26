---
id: 18
title: "A visible fault in a physics scene was hidden with unphysical rules instead of being solved by the physics itself"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "simulation rules of a rendered physics scene"
date: 2026-12-23
session_context: "several rounds of corrections on one falling-balls scene; the user finally asked for full freedom, gravity and solid moving parts; the user asked to look through every frame of the scene; a second film: the user asked for better physics and gravity in its first scene"
parked_until:
resolved:
resolution:
reference: "sims/s3_shark.py"
commands_verified: "`python3 s3_shark.py check` — per-object jumps 3, disappearances 0 after the rewrite"
next_actor: review
use_evidence:
escalated:
---

**Issue:** Objects that missed a moving part were judged to be a fault when they ended up under it. The fix was an invisible floor and almost no gravity for them. It satisfied the agent's own number (none under the part) and looked wrong in a new way each round: a straight invisible edge, hanging objects, a sagging end. The reference video had shown the plain answer all along: whatever is not caught slides down under its own weight. The user had to spell out how such a mechanism works.

**Suggested improvement:** Before adding a rule that switches physics off for some objects, write down what a real object would do there and look at the same moment in the reference. Make moving parts solid on both sides, give everything the same gravity, size the objects for the whole space they can reach, and only then tune timing.

**Principle:** In a physics scene a symptom is fixed by making the physics more complete, not by exempting objects from it; every exemption becomes the next visible fault.

**Follow-up (2026-12-23).** The user asked for every frame to be looked at. Reviewing all frames as contact sheets found faults no numeric check had reported: objects being eaten were moved by hand while their neighbours obeyed gravity, so a bright band (overlap) appeared in one bite and a dark crack in the other. Leaving them as ordinary objects until the moving part covers them removed both, and also removed an odd chain of objects along the wall. The per-object check went from 10 jumps to 0. The review of the whole film took a few minutes; it should be a standing step before the first delivery of a dense scene, not something the user has to request.

**Second occurrence (2026-12-26, another film).** A crowd of thousands of balls in a closed ring would not come to rest, so a velocity damping of .986 per simulation step had been put in. It calmed the crowd and at the same time cancelled gravity: the measured acceleration of balls in free flight was 1,450 px/s² for the first nine seconds and about zero afterwards. No check reported it. The user did, by asking for better physics and better gravity. The same rebuild uncovered two smaller exemptions of this kind, friction between the crowd and the moving body and a wedge-shaped mouth, which together spun the whole pile.

**What replaced it.** Positions are solved first and velocities are taken from the real displacement; energy is lost only in contacts, and nothing acts on a ball in flight except one constant gravity. The barrier is mechanical now: `honest()` in `sims/real.py` runs at the end of the simulation, measures the acceleration of balls that have no neighbour in every second of the scene, and refuses the result when the median falls below 70 % of the declared constant. It refuses the old recording and passes the new one. Improvement for the skill: every scene with falling objects ends with this measurement, and a global damping factor is never the tool for a restless crowd.
