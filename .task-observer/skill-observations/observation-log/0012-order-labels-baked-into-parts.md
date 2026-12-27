---
id: 12
title: "Scene numbers and the next-scene card were baked into every rendered part, so inserting one scene touched all of them"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "labels that depend on scene order"
date: 2026-12-22
session_context: "one scene was inserted second and another removed from a finished fifteen scene video; two scenes of a finished video replaced by new ones"
parked_until:
resolved:
resolution:
reference:
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** Each part carried its own number badge, a card that announces the next part, and a running total that continues from the previous part. Moving one scene made thirteen finished parts wrong. A patch script that redraws only the badge and the card, and compares the old drawing with the frame before it writes, avoided a full recalculation, but it had to be written while the user was waiting.

**Suggested improvement:** Render parts without anything that depends on order. Keep the badge, the next-part card and the running total as separate layers with their timing, and add them at assembly from one ordered list. A new order then costs seconds.

**Principle:** Whatever depends on the position of a part belongs to the assembly step, never to the part itself.

**New instance (2026-12-26, two scenes of a finished video replaced):** The files of a scene are named after its position. A new scene that takes position 2 therefore writes its data, its sound and its finished picture over those of the scene that stood there before. The first replacement did that without a copy; the later ones were copied aside by hand first. The cause is the one described above: a position used as a name.

**Addition to the improvement:** Data and picture files carry the name of the scene, and only the ordered list knows the positions. Until that is done, the render command refuses to write over a finished picture that was made by a different scene file.
