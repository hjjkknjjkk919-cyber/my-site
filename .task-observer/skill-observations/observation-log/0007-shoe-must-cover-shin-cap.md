---
id: 7
title: "Shoe shapes smaller than the shin capsule's rounded end let the leg poke through the foot; QA sheets at thumbnail size never showed it"
status: open
type: open-source
skill: []
proposes_skill: []
target_file: [CLAUDE.md]
siblings_checked: "none — no skill family; target is the rig rules list in the project instruction file"
area: "rig rules (legs/feet) and the render-QA checklist"
date: 2026-12-01
session_context: "Shkaf cartoon re-cut; user called fixing all feet the most important item"
parked_until:
resolved:
resolution:
reference:
commands_verified: none
---

**Issue:** Leg IK ends in a capsule with a rounded end cap (radius ~22 units for Dima, ~12 for the monster) at the ankle. The shoe paths spanned only about y −34..+8 around the ankle, so the cap stuck out below the sole: the shin looked like it went through the foot. This survived many QA sheets because those were 200–270 px thumbnails. The user flagged it as the most important fix. Fixed by redrawing the shoes to fully enclose a circle of the end radius, with the sole at ankle + radius so it rests on the floor.

**Suggested improvement:** Add a rig rule: a foot or shoe drawn at the ankle must fully cover the shin's end cap (at least r3 in every direction, sole at ankle + r3), and the same applies to hands over forearm caps. Add a QA step: a full-resolution crop of the feet and hands, once per character, whenever a rig or shoe changes.

**Principle:** Joint coverage defects are invisible in thumbnail contact sheets; whenever an end-effector shape changes, verify it against the limb's end radius and in a full-resolution crop.
