---
id: 51
title: "Zero and near-zero readings of a faulty measurement were taken as facts about the thing measured, three times in one task"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "scripts that measure a simulation in order to tune it or to place its sounds"
date: 2026-12-31
session_context: "last long simulation video of the year: tuning of a growth model and event sounds of a magnet, a scale and a bridge scene"
parked_until:
resolved:
resolution:
reference: "/home/user/my-site/sims/s9_sound.py"
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** Three scripts returned nothing or almost nothing about things that were plainly there. (1) A test of eight settings printed zero percent for all of them; it read a slot of the result array that the program never writes, and good settings looked like failures. (2) A detector of turning filings found none, although the picture was full of them: a minus sign in front of an array of unsigned bytes wraps round, so the sort picked the least active ones. (3) A detector of ball hits found ten to thirteen hits in a scene where thousands of balls bounce; its threshold came from another scene with other speeds. In each case the picture on the screen already showed the opposite of the number.

**Suggested improvement:** Every measuring script starts with one case whose answer is known: a synthetic event it must find, or a frame in which the eye sees many. If the script returns zero, a constant, or a figure an order of magnitude below what the picture shows, the script is checked first and the thing measured is left alone. Arrays read from storage are turned into signed or floating numbers before any subtraction or negation. Thresholds are taken from the distribution of the scene in hand, never copied from another one.

**Principle:** An empty result is first a statement about the instrument; only after the instrument has found something known to be there may its silence be read as a fact.
