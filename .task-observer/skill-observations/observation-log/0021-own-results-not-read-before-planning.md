---
id: 21
title: "The user's own audience data was readable through a connected tool, but videos were planned from competitors only"
status: open
type: open-source
skill: []
proposes_skill: []
target_file: ["CLAUDE.md"]
siblings_checked: "none — no skill family registered in this workspace"
area: "CLAUDE.md, rule for a new idea: first step, what is wrong with our own videos"
date: 2026-12-23
session_context: "user asked to wait for the retention graph of a published video; the user pointed out that two videos had taken off; user asked which scenes of the published videos viewers rewatched and left"
parked_until:
resolved:
resolution:
reference: "/home/user/my-site/sims/PUBLISH.md"
commands_verified: none
next_actor: review
use_evidence:
  - 2026-12-25 used — channel numbers read through the connected account before answering about a dislike
escalated:
---

**Issue:** The pace and the order of several videos were planned from frame counts of competitors' videos, and the agent was about to ask the user for a screenshot of the retention graph. The user's channel had been connected through an analytics tool all along. Two reads returned the full curves of three earlier videos: half of the viewers leave within the first minute, later the loss is several times slower. This was the most useful number for the plan and it had been available before the last two videos were built.

**Suggested improvement:** In the rule for new ideas, make the first step a read of the user's own results (retention curve, average view time of the last three videos) through the connected account, mapped to the scenes with `sims/retention.py`; competitors come second. Ask the user for a screenshot only when no connected source has the data.

**Principle:** Before planning from other people's work or asking the user for numbers, check whether the user's own results can be read directly. What is connected is part of the material at hand.

**Second occurrence (2026-12-26).** Two videos took off, and for a day and a half the agent followed only their views. A side remark by the user led to a look at the channel's other public number, the subscribers, and at the platform's current rules. The subscribers turned out to be the number that limits the user's next goal, and a rule change with a fixed date makes that goal harder a few weeks later. Both could be read in one request from the first day. The finished next video had meanwhile been handed over without the element that asks for a subscription. Improvement: at the start of a growth project, write down which number limits the user's next goal and the date by which it matters, read it together with the views, and rank the small jobs by it.

**Third occurrence (2026-12-28).** A new long video of twenty-six scenes was planned, built and delivered from nine competitors' videos, while the per-scene retention curve of the channel's own best video had been readable for a day. The user then asked for exactly that reading. One hour of work on the two curves (thirty-eight scenes) gave a measurable rule for what holds viewers, and the finished video turned out weaker on that measure than both of the user's hits. The rule could have shaped the choice and the order of the scenes at no extra cost. A small program now predicts weak scenes before upload (`sims/keep.py`). Improvement: put the reading of the newest own curve in front of the scan of other people's videos as a numbered first step of the plan, and run the prediction on the finished cut before it is delivered.
