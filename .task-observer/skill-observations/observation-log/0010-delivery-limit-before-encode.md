---
id: 10
title: "Delivery file was encoded slowly and came out over the attachment limit while the user was waiting"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "final encode and hand-over of a large video"
date: 2026-12-22
session_context: "delivering an eight minute video through a chat attachment"
parked_until:
resolved:
resolution:
reference:
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** The joined master was larger than the attachment limit of the delivery channel, and the slow two-pass encode meant to shrink it was started without timing a sample. The user asked to finish faster while it ran. Two hours later a new build was sized against a limit remembered from notes (500 MB); the send tool refused it at 400 MB, and nine parts had to be compressed while the user waited.

**Suggested improvement:** Read the size limit of the delivery channel first, from the tool's own refusal or documentation and never from notes, and keep it as one constant that the build script asserts. Encode each scene once with one shared setting that keeps the sum under the limit, then join by stream copy; a changed scene costs only its own encode. Time a ten second sample before starting any encode of the whole video.

**Principle:** Know the delivery limit before the final encode, and make the last step a cheap join of finished parts, not one long pass over everything.
