---
id: 39
title: "Sound compression itself added a crack three times louder than the scene, and every earlier check had measured the mix, not the finished file"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "last check of the finished video file"
date: 2026-12-27
session_context: "a twenty-minute compilation with an even, quiet sound; final checks after the joining step"
parked_until:
resolved:
resolution:
reference: "/home/user/my-site/sims/aac_check.py"
commands_verified: "`python3 aac_check.py video.mp4 mix.wav` — 3 added clicks with the default encoder settings at 192k, 0 with TNS and PNS switched off at 256k; two earlier videos 0, a third one 1"
next_actor: review
use_evidence:
escalated:
---

**Issue:** The mix of a long video had passed all sound checks: level per scene, jumps between neighbours, highest peak, silences. The finished file was only measured as a last formality, and its true peak was above zero although the mix peaked far below. At one moment of a quiet scene the audio encoder had added a burst with a peak of 0.7 next to a signal of 0.2; two smaller ones followed later. The video was made for falling asleep, so one crack would have spoiled it. An earlier video of the same project, already published, turned out to carry one such burst too.

**Suggested improvement:** After the last encoding step, decode the finished file, subtract the source mix and list the places where the difference is louder than the signal around it. Stop the build when the list is not empty. For the encoder used here, switching off two of its tools (temporal noise shaping and noise substitution) removed the bursts; a higher bit rate alone did not.

**Principle:** Check the file the viewer will play, not the material it was made from; the last conversion can add faults that no earlier stage contains.
