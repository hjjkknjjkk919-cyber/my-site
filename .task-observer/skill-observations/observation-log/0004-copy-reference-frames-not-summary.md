---
id: 4
title: "Built a 'like the reference' style from summary measurements and added gravity, instead of copying the reference mechanics frame by frame"
status: open
type: open-source
skill: []
proposes_skill: []
target_file: [/home/user/my-site/CLAUDE.md]
siblings_checked: "none — no skill-families.md registry; related to entry 1 (references over guesses) but a different stage: copying, not finding"
area: "sims pipeline — reworking the video after the user names a competitor to copy"
date: 2026-12-15
session_context: "user asked to make the sims video 'like Satisfying 2D Sims: look, sound variety, physics with gravity, but unique'; S2DS copy: per-frame tracking revealed the real mechanics"
parked_until:
resolved:
resolution:
reference:
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** The user asked for the competitor's look, sounds and "physics with gravity like his", made unique. I measured the style from 8 sample frames and the audio, then re-skinned our existing mechanics (katana, clone, blades) and added gravity to all of them. The user rejected it ("ваще не то"): the competitor's circle mechanics have no gravity, and what they wanted was the competitor's own mechanics copied one to one (splitting, overflow, burst, order), with only small additions of ours. A dense frame-by-frame breakdown (every 3 s of all 3 parts) showed 20 distinct mechanics I had not looked at before building. The user then required stating the understanding and getting approval before any work.

**Suggested improvement:** In CLAUDE.md, for the sims channel: when the user names a reference video or channel to copy, first make a dense breakdown (frames every 2–3 s across the whole video), list its mechanics with timestamps, and get the user to pick before building. Copy the chosen mechanic's physics from the frames (gravity or not, how balls split, how the container overflows), not from my own reading of the user's wording. Check each built mechanic against the reference frame side by side before showing it.

**Principle:** When the target is "make it like this reference", the reference footage is the spec; a paraphrase of the request ("with gravity") is weaker evidence than the frames and must be checked against them before building.

**New instance (2026-12-15, same project, later session):** the copies built earlier from summary notes ("the plate oscillates", "the ball bounces in a V", "the star splits each ball") all turned out wrong once each mechanic was measured per frame. Per-frame tracking of the reference (object position per 0.1 s frame, audio onset times per second) showed: the press is a state machine (constant-speed descent, 0.2 s dwell at the bottom, fast return only from the bottom, jams in a deep pile), not a sinusoid; the doubling ball loses energy each bounce and chatters on a floor bar that opens at the goal, not an elastic bounce; the star sends the two halves to mirrored sides, not a small random deviation; the reference gravity was 630 px/s², not the 1100 assumed. The fix that worked: before coding a copied mechanic, extract the numeric motion profile (track the moving part frame by frame, fit acceleration, count events per second) and tune the simulation until its curve matches.
