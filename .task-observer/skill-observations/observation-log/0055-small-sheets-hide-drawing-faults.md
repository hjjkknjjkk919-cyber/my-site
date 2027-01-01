---
id: 55
title: "Small faults of the drawing passed every check because the frames were only ever looked at on small contact sheets"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "visual check of finished scenes before assembly"
date: 2026-12-31
session_context: "last look at a long simulation video of 26 scenes before delivery"
parked_until:
resolved:
resolution:
reference: "/home/user/my-site/sims/s9_hearts.py"
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** Every scene had been approved on contact sheets with dozens of frames, each about 300 to 480 pixels wide. After the video had been assembled three times, one enlarged look at a single label led to a pass over all scenes with one crop per scene at about three quarters of the real size. Five of twenty-six scenes had faults of the drawing that the sheets had hidden: labels hanging over the edge of their panel, a shape with visible seams where it was dimmed, straight sticks in place of smoke, trails that looked like strings of beads with angular corners, a figure lying on top of the row of dots below it. A sixth, a pen that jumped all over the picture at high speed, was found only on neighbouring frames. All were fixed in under fifteen minutes, but each fix cost a new render and a new assembly. Most of them have one common cause: half-transparent pieces drawn over each other, which show every joint.

**Suggested improvement:** Before the first assembly, view one crop per scene at 70 to 100 per cent of the real size, four to a page, taken at the busiest moment and once more after the scene's reveal or dimming. Look at four things: text inside its panel, joints of lines and shapes, corners where something moves fast, overlaps between the figure and the interface. In the drawing code, make things paler by colour, not by transparency, wherever neighbouring pieces overlap.

**Principle:** A sheet of small pictures answers whether the right thing is on the screen; whether it is drawn cleanly can be seen only near the size at which the audience will see it.
