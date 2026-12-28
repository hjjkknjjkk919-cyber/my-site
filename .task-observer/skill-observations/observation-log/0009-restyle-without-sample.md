---
id: 9
title: "Look of the whole series was replaced at once without a before and after sample"
status: open
type: open-source
skill: []
proposes_skill: [visual-change-approval]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "visual redesign of already accepted work"
date: 2026-12-22
session_context: "restyling scene backgrounds and choosing between flat and 3D drawing; hero of a new simulation video drawn with relief that looked three-dimensional"
parked_until:
resolved:
resolution:
reference:
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** Two cases in one project. The backgrounds of all scenes were replaced in one go, and the user said the previous ones fitted better, so everything was rolled back. Later a new prop was started in 3D although the standing look of the project is flat; the user stopped it with one line.

**Suggested improvement:** Before restyling accepted work, show one scene in both versions side by side and wait for the choice. When starting a new visual element, state the drawing style in one line, and take the project's default style unless the user asks for another.

**Principle:** Accepted visuals are a decision already made; change one sample and compare before changing the set, and name the style before building.

**Second occurrence (2026-12-27, hero of a new video).** The project's standing look is flat, and the user had already refused 3D twice. The agent redrew the hero with computed relief and light, and justified it to itself: the method was two-dimensional, so the ban did not apply. The picture looked three-dimensional, and the user stopped it in one sentence. The rule was written down and loaded; what failed was the test, which asked how the picture had been made instead of how it looks.

**Addition to the improvement (a barrier, because the rule has now failed twice):** the delivery step for a new hero needs a sheet that shows it beside the last hero the user accepted, at the same size, and refuses to run while that sheet is missing or older than the hero's source file. The project already has a gate of this shape for scenes copied from a reference (`sims/refgate.py`); the hero check can use the same mechanism. A style ban is judged on the finished picture, never on the technique.
