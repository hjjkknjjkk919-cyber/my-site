---
id: 8
title: "A shared camera change broke the close-up opening in every scene and shipped without a check"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "shared code used by many scenes, verification before delivery"
date: 2026-12-22
session_context: "assembling a long video from many scenes that share one camera module"
parked_until:
resolved:
resolution:
reference:
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** A camera module shared by all scenes was changed for one of them. The opening close-up then missed the characters in the other scenes. The renders were delivered, and the user found the fault by watching.

**Suggested improvement:** A change to shared scene code runs a mechanical check over every dependent scene before any render starts: subject visible in the first frame, minimum size on screen, no jumps, frame edges not cut. The render command refuses to start when the check fails. That guard was built here after the complaint.

**Principle:** When one module drives many outputs, a change for one output is a change to all of them; let a cheap automatic check over all outputs gate the expensive render.
