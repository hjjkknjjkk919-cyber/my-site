---
id: 4
title: "Skill installed only in the plugin cache vanished in fresh cloud containers, so the session-start hook reported NOT INSTALLED for 15 days"
status: open
type: open-source
skill: [task-observer]
proposes_skill: []
target_file: []
siblings_checked: "none — no skill-families.md registry in this workspace"
area: "references/environments.md: activation in ephemeral cloud containers"
date: 2026-12-13
session_context: "Cloud Claude Code session on a video project; user asked to download the missing task-observer skill"
parked_until:
resolved:
resolution:
reference:
commands_verified: "run: ls /root/.claude/plugins → only store/ and synced/, no cache/one-skill-to-rule-them-all; run: session-start-scan.sh → GAP 15 days"
next_actor: review
---

**Issue:** The SessionStart hook looked for the skill only under /root/.claude/plugins/cache/..., which does not survive a new cloud container. Every new session reported NOT INSTALLED, the agent told the user each turn, and no observations were captured for about two weeks.

**Suggested improvement:** In references/environments.md (cloud / ephemeral containers), recommend vendoring the skill into the project (.claude/skills/task-observer, committed) and making the hook fall back to that path when the plugin cache is absent.

**Principle:** In disposable environments, a dependency that lives outside the versioned project is reinstalled by nobody; keep the activation's own dependency inside the persisted checkout.
