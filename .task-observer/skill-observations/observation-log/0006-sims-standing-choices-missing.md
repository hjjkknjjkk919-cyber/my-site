---
id: 6
title: "Standing choices for the simulation videos are missing from the instruction file, so the agent followed a rule meant for another format"
status: open
type: internal
skill: []
proposes_skill: []
target_file: ["CLAUDE.md"]
siblings_checked: "none — no skill family registered in this workspace"
area: "CLAUDE.md, section on the simulation videos (Sims)"
date: 2026-12-22
session_context: "adding a standing person and a sunset background to a physics simulation video, then correcting its sound"
parked_until:
resolved:
resolution:
reference:
commands_verified: "`grep -n -i 'sims\\|симуляц' CLAUDE.md` — hits only the reference-copy section and one sentence on easy videos, no line on cast or sound"
next_actor: review
use_evidence:
escalated:
---

**Issue:** The instruction file says one character is the lead of all animations without exception. When the user asked for a standing person in a simulation background, the agent started with that character and was corrected twice: the simulation videos already have their own drawn cast. Later in the same task the user also had to say that simulation sound must hold only event sounds and no background bed. Both choices existed only in the conversation, not in the file.

**Suggested improvement:** Add a short block to the Sims section of CLAUDE.md: background people come from the existing simulation cast (samurai, umbrella girl, kite boy, lantern girl, maple guy, grandparents), not the lead character of the story videos; sound is events only, no pad, wind or wave bed; layered pseudo-3D is allowed, full 3D is not.

**Principle:** A rule worded as "always, everywhere" gets applied outside the format it was written for. When a project has several formats, state each format's own standing choices next to the general rule and name the exception there.
