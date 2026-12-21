# Review 2026-12-21 (interactive, first review)
Decision asked: which of 4 open observations to stage. User approved all 4 (substantive, recommendation not labelled).
- 0001 trends by examples → staged CLAUDE.md line (skill-updates/2026-12-21/CLAUDE.md)
- 0002 "our" video identification → staged CLAUDE.md line
- 0003 render without phrase (3rd occurrence → barrier) → staged hooks render_gate.sh (PreToolUse Bash) + render_approve.sh (UserPromptSubmit one-shot flag) + settings.json; gate tested: gh workflow run rc=2, ls rc=0
- 0004 copy reference from frames (3rd occurrence → barrier) → staged sims/refgate.py + CLAUDE.md section
Status: all four stay open until installed; next review's presence check closes them.
Starter-set reconciliation: still due (not offered in this review — offer separately).
