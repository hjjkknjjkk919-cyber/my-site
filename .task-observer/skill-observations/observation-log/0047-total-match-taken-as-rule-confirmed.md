---
id: 47
title: "A forecast that came true in total was taken as proof of the rule behind it, and the check part by part reversed it"
status: open
type: open-source
skill: []
proposes_skill: [niche-pattern-research]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "testing a rule found in statistics on a new case"
date: 2026-12-28
session_context: "comparing the retention curve of a new video with the forecast made from two older ones"
parked_until:
resolved:
resolution:
reference: "/home/user/my-site/sims/PUBLISH.md"
commands_verified: "none"
next_actor: review
use_evidence:
escalated:
---

**Issue:** A rule fitted on the scenes of two videos (large objects hold viewers) was used to forecast the curve of a third one. The forecast of the whole curve came out close to the real one, and the first conclusion was that the rule had come true. The curve of almost any video of this length has the same general shape, so the total would have matched without the rule. The check scene by scene showed no link at all in the new video. Another measure (how much of the screen is filled in the first second of a scene) did predict the scenes of the new video without having seen them. The wrong conclusion was caught before the answer, but the next video was already being ordered by the old rule.

**Suggested improvement:** Test a rule at the level where it makes its claim: a rule about scenes is scored by scenes of a new case, with the general trend taken out, and compared with the forecast that uses the trend alone. Report the link and its error, not only the match of the total. Write "came true" in the notes only after that comparison.

**Principle:** A total can match for reasons that have nothing to do with the rule under test. A rule is confirmed only by the parts it is about, on data it was not fitted to, and against the forecast that leaves it out.
