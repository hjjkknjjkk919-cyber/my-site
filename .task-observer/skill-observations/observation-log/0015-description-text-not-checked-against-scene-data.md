---
id: 15
title: "Delivered video description stated a wrong rule for one scene because the text was never compared with the scene data"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "texts that go out with a rendered video: chapter lines, titles, descriptions"
date: 2026-12-23
session_context: "writing titles for short versions of scenes whose long video had already been delivered; a compilation of sixty finished scenes"
parked_until:
resolved:
resolution:
reference:
commands_verified: "`python3 -c load ev/1.npz and print first counts` — counts 1, 2, 4, 8, 16, 32: the scene doubles, the text said triples; all other scenes matched their text"
next_actor: review
use_evidence:
escalated:
---

**Issue:** The description delivered with a long video said that in the first scene every ball becomes three. The scene doubles. The wording matches an earlier test scene whose text said the same, so it was probably carried over (not verified). Picture, camera and sound each had an automatic check before delivery; the text had none, so the error reached the user and was only found when a later task needed the same rule again.

**Suggested improvement:** Keep the multiplication rule and the final count next to the scene code, and let the build step compare the chapter line with the recorded counts (ratio of the first few counts, final number) before it writes the description. A mismatch stops the build in the same way as a failed sound or camera check.

**Principle:** Text that states facts about generated content is part of the build output. It needs a check against the data like picture and sound do, above all after a scene is swapped, because wording survives the swap unnoticed.

**Second example (2026-12-27, caught before delivery).** A reused scene asked on screen whether the ball can close the circle, and the scene ended with a hole still open; the counter simply stopped. The old version of the scene had shipped that way. It was found only when the caption of each scene was read next to its last frame. The same pass showed that fifty-nine of sixty questions did get an answer. A question on the screen is a claim about the ending, so the check needs one more line: for every scene, put the caption beside the last frame and say what the answer is.
