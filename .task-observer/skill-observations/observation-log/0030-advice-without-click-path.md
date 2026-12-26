---
id: 30
title: "Advice to act in another app came without the click path, so the user had to ask for it twice"
status: open
type: open-source
skill: []
proposes_skill: []
target_file: [CLAUDE.md]
siblings_checked: "none — no skill family registered in this workspace"
area: "advice the user has to carry out in an outside interface"
date: 2026-12-26
session_context: "handing over a finished video together with advice about its end screen; handing over a new version of the same video, texts left in an earlier message"
parked_until:
resolved:
resolution:
reference:
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** A finished video was delivered with one line of advice: put a certain video into the end-screen frame. The line named the goal and left out where to click, which option to choose and what time to set. The user asked how. The reply gave general steps and promised the exact places later, and the user, now short of time, asked for the guide once more. The finished guide took four lines, and all its facts could have been collected before the first delivery.

**Suggested improvement:** In the instruction file, next to the rule about short replies: advice that the user carries out in another app is written as steps from the first mention, with the menu path, the option to choose, the exact values, and a setting that needs no return visit when one exists. If the steps are not known yet, look them up before giving the advice.

**Principle:** Advice the reader must act on elsewhere is complete only when they can follow it without asking back; a goal without the path turns one message into three.

**Second occurrence (2026-12-26, next message of the same hand-over).** The new version of the video was delivered with the sentence that its description and tags were the same as those sent with the previous version. The user had said that they were short of time and still had to write back for the description. The text was already in the notes file, so including it would have cost nothing.

**Barrier instead of a clearer sentence:** a small command that prints the whole upload package of a video (title, description, tags, pinned comment, end-screen settings) from the notes file. The delivery step runs it for every new version, and its output goes into the reply in full, unchanged parts included. A reference to an earlier message is not a delivery.
