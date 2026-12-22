---
id: 5
title: "First tool call after a compaction skipped the start protocol"
status: open
type: open-source
skill: ["task-observer:task-observer"]
proposes_skill: []
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "Session Start Protocol, turn after a compaction"
date: 2026-12-22
session_context: "resuming a long build task right after a context compaction"
parked_until:
resolved:
resolution:
reference:
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** The project instruction file requires the start protocol in the first tool batch of the first turn after a compaction. The resumed turn began with a large code-writing call instead; the protocol ran one batch later. The rule was written down and loaded into context, but nothing backed it with a check.

**Suggested improvement:** Back the rule with a barrier: a pre-tool-use hook that, after a compaction, refuses other calls until the scan has written its line to session-starts.log.

**Principle:** A start-up duty that depends on remembering it fails exactly when work resumes mid-task; tie it to the event with a mechanical check.
