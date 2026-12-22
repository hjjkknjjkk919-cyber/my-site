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
session_context: "one scene was inserted second and another removed from a finished fifteen scene video"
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
