---
id: 34
title: "A sheet of options that got no answer was treated as a choice, and work began on one of them"
status: open
type: open-source
skill: []
proposes_skill: [visual-change-approval]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "picking one of several offered variants"
date: 2026-12-27
session_context: "choosing the hero of the next simulation video from a numbered picture"
parked_until:
resolved:
resolution:
reference:
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** Six heroes had been offered on one numbered picture. The user answered other questions and never named a number. Later he wrote "start the next video with a new monster". The agent took the hero it had recommended itself and began to build it. The user stopped it at once: he meant something completely new. The older sheet had become stale by silence, and the recommendation of the agent had quietly turned into the decision of the user.

**Suggested improvement:** An offered list has three possible states: chosen, refused, unanswered. Unanswered never becomes chosen by the passing of time. When a later message uses the word "new", the old list counts as refused, and a fresh list comes after a fresh look at the market. When the message can be read both ways, one line names the reading before any work starts.

**Principle:** Silence about an offer is not consent to the option the offerer prefers.
