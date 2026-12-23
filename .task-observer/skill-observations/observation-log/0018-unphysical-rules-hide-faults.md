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
session_context: "several rounds of corrections on one falling-balls scene; the user finally asked for full freedom, gravity and solid moving parts; the user asked to look through every frame of the scene"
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
