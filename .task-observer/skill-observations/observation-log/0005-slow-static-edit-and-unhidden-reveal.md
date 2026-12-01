---
id: 5
title: "Cartoon cut as one static wide shot per location read as slow and empty; reveal hook showed the monster in plain view"
status: open
type: open-source
skill: []
proposes_skill: []
target_file: [CLAUDE.md]
siblings_checked: "none — no skill family covers editing/shot planning; target is the project instruction file"
area: "edit pacing and shot planning for short vertical cartoons"
date: 2026-12-01
session_context: "Full 76 s render of a two-location dialogue cartoon; user said it is slow, empty, worse than other videos, and asked why the monster eats openly when he should get caught"
parked_until:
resolved:
resolution:
reference: src/shkaf/Shkaf.tsx
commands_verified: "selfcheck run — reported 3 cuts, about 19 s per shot"
---

**Issue:** The first full cut used one fixed wide camera per location (3 cuts in 76 s), long gaps between lines and mostly static bodies; half the frame was empty floor. The hook showed the monster eating in the open, so the "light on — caught" reveal had no payoff. The selfcheck already printed "3 cuts, ~19 s per shot", but nothing treated that as a failure.

**Suggested improvement:** Add to the project style rules: a shot list per line (speaker close-up, listener reaction, wide for physical beats), a cut every 2–3 s, slow push-in inside each shot, gaps of about 0.1 s, and characters that change posture (stand up or sit down) on emotional beats. For a reveal hook, the hidden thing must stay concealed (darkness, clip to doorway) until the reveal. Make selfcheck flag more than 5 s per shot as an issue.

**Principle:** Pacing is a checkable number. Gate on shots per second and on "is the payoff set up" before rendering, not after the viewer says it feels empty.
