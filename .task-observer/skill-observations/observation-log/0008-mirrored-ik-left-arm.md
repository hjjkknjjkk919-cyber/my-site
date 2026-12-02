---
id: 8
title: "Left arm solved with the same two-bone IK as the right arm (not mirrored) rendered two right arms; went through many previews and a final render"
status: open
type: open-source
skill: []
proposes_skill: []
target_file: [CLAUDE.md]
siblings_checked: "none — no skill family; target is the rig rules list in the project instruction file (rule 1–2 on bone hierarchy and elbows)"
area: "2D rig: left/right limb symmetry; render QA"
date: 2026-12-02
session_context: "Shkaf cartoon after final render 2; user asked why Dima has two right hands"
parked_until:
resolved:
resolution:
reference: "preview/shkaf_arms_test.png (pose sheet after the fix)"
commands_verified: none
---

**Issue:** The flat character rig called the same arm IK for both arms, with only the shoulder x negated. The solver bends the elbow to one fixed rotational side, so the left arm was a translated copy of the right arm instead of its mirror. Raised poses bent the left elbow the wrong way, rest poses crossed a forearm over the torso, and the hands' thumbs sat on the same side. This passed every thumbnail QA sheet and the final render; the user had to point it out. Fixed by solving the left arm inside `scale(-1 1)` with the mirrored wrist target and a mirrored hand (the same fix for the monster), and by straightening the rest-pose wrists.

**Suggested improvement:** Add a rig rule: opposite-side limbs are always solved in mirrored space (scale(-1 1) around the body axis, mirrored target, mirrored end effector), never by negating the root alone. Add a QA step: on any rig change, render a pose sheet of the character alone (rest, both arms up, one arm pointing) at full size and check left/right symmetry before rendering scenes.

**Principle:** A one-sided IK solver used for both sides produces two identical limbs, not a left and a right; symmetric limbs need a mirrored solve, and symmetry is checked on an isolated full-size pose sheet, never on scene thumbnails.
