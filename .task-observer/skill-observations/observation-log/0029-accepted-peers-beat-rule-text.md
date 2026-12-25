---
id: 29
title: "Whether a platform accepts a kind of content was first judged from the rule text alone, although accepted accounts of the same kind could be found"
status: open
type: open-source
skill: []
proposes_skill: []
target_file: ["CLAUDE.md"]
siblings_checked: "none — no skill family registered in this workspace"
area: "answering questions about platform rules"
date: 2026-12-25
session_context: "auditing a video channel for sameness across its videos"
parked_until:
resolved:
resolution:
reference:
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** The user asked whether a platform's rule about uniform content could be applied to their channel. The first draft of the answer rested on the wording of the rule, which leaves the verdict to interpretation. Only at the end was a check run for accounts with the same kind of content that visibly carry the platform's acceptance mark. The first sample returned nothing. Two accounts known to be accepted were then added as controls, the method found the mark on both, and a wider sample gave seven accepted accounts, one of them almost identical in format.

**Suggested improvement:** For a question of the form "will this be accepted", look for accounts or works of the same kind that have visibly passed, in the same step as reading the rule. Prove the detection on known positives before reading an empty result as "none", and say in the answer that a missing mark proves nothing.

**Principle:** Accepted peers are stronger evidence about a rule than its wording, and an empty search counts only after the same search has found a known positive.
