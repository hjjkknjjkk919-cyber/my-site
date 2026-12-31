---
id: 54
title: "The number promised on the cover matched the data, but the viewer could never see it, because the text faded in after the counter had moved on"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline, video-thumbnail-from-references]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "checking a promise made on the cover against the finished video"
date: 2026-12-31
session_context: "opening scene of a long simulation video whose counter runs down from a large number to zero"
parked_until:
resolved:
resolution:
reference: "/home/user/my-site/sims/s9_web.py"
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** The cover shows the starting value of a counter that runs down to zero. The project rule says that the number on the cover must be the number of the first scene, and the cover script even asserts that the value equals the first entry of the recorded data. That assertion passed. In the video the caption and the counter faded in between a tenth and a quarter of a second after the start, when the value had already dropped, so the promised number never appeared on screen at all. For the first six frames only a stray piece of the patched scene number was visible. The fault came to light by accident, on a contact sheet of the first frames that was made to check the transitions. Earlier covers did not show the problem, because their counters ran up and the promised number was the last one and stayed on screen for seconds.

**Suggested improvement:** The check of a cover promise reads the delivered picture, not the data: take the first frame (for a counter that runs down) or the last frames of the scene (for one that runs up), and confirm that the number is legible there. The opening scene shows its caption and counter from frame zero; a switch for that belongs to the scene class, not to memory.

**Principle:** A promise is kept only where the audience can see it; an equality test on the data proves that the number exists, not that anyone is shown it.
