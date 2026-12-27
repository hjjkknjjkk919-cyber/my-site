---
id: 36
title: "Many items tuned one by one towards the same target came out alike and failed the rule that they must differ"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "tuning the tone of the sounds of many scenes"
date: 2026-12-27
session_context: "sounds of twenty-two scenes rebuilt from real recordings; every scene had to pass a quality gate and differ from all the others"
parked_until:
resolved:
resolution:
reference: "/home/user/my-site/sims/s6_sound.py"
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** Each of twenty-two soundtracks was adjusted on its own until it met the quality gate. The gate describes one good balance of low, middle and high tones, so every scene moved towards that same balance. When the second gate compared the scenes with each other, twenty pairs were too similar. The materials were different; the tuning had erased the difference. A search that varied all scenes together, with the distance between scenes as a condition beside the quality limits, solved it in one run.

**Suggested improvement:** When a set of items has to meet a common standard and also stay distinct, run one search over the whole set. The standard gives a range, not a point; the distance between items decides where inside the range each one lands. Never finish the items one by one and test the distance at the end.

**Principle:** A shared target pulls everything to the same place; if variety matters, it belongs in the same search as quality.
