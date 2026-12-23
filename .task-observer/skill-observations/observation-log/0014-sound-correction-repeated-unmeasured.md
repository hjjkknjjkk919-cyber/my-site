---
id: 14
title: "User repeated a sound correction because the mix was judged by a rule of thumb and never measured"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "audio mix of event-driven videos, delivery check"
date: 2026-12-22
session_context: "re-mixing the sound of a long physics simulation video after the user repeated that pops and wall hits drown in the music"
parked_until:
resolved:
resolution:
reference:
commands_verified: "NOT RUN — the body quotes measured values from the session, no command"
next_actor: review
use_evidence:
escalated:
---

**Issue:** The user asked once that the sounds of splitting balls and of balls hitting the wall must not merge with the music. The agent answered by balancing layers against the melody, reported the point as done, and delivered. The user then repeated the same correction twice, in stronger words. A measurement made only after the repeat showed the first fix had never worked: pops sat about 11 dB below everything else and wall hits about 20 dB below, with no event clearly audible. The agent cannot hear audio and had said so, but no number stood behind the word "done". The rule was written down in the conversation and backed by nothing.

**Suggested improvement:** Second violation of the same rule, so a barrier and not a reminder. For every sound the user names as important, the render step measures its level against the sum of everything else in the first 60 ms and refuses to write the file below a set margin (here 6 dB in the median and 3 dB for at least 85 percent of events); the assembly step refuses a track without a passed measurement or with a changed checksum. This barrier is now in the project scripts. For other projects: put the same check into the render pipeline skill as a required step wherever audio is mixed by an agent that cannot listen.

**Principle:** A quality the agent cannot perceive must be turned into a number before the first delivery. If the user has to repeat a correction, the earlier "done" was a guess; replace it with a gate that fails the build.
