---
id: 38
title: "A comment inserted in the middle of a chained one-line statement silently switched off the finishing steps of a build, the second such slip in one task"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "editing build scripts written as long chained lines"
date: 2026-12-27
session_context: "a twenty-minute compilation cut into sixty-two cached parts; the per-part function is one long line of chained statements; building the scenes of a long video; restoring a publishing text; join of a 26-scene video; a comment switched off the limiter in the loudness step; a new scene file of the last long video of the year"
parked_until:
resolved:
resolution:
reference: "/home/user/my-site/sims/s8_mix.py"
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** The build script puts many statements on one physical line. A quality setting was changed by a scripted text replacement, and the explanatory comment landed in the middle of that line. Everything after it stopped being code: finished parts were no longer renamed to their final name, temporary files were not removed and the function returned nothing. The script still parsed, the background job ran on without an error and its log looked healthy. The cached parts would have been missed at the joining step and built again, about half an hour of work. A sheet of finished parts that reported all of them as missing gave it away. Earlier in the same task a one-line `if` had swallowed the statements that followed it on the line, with the same kind of silence.

**Suggested improvement:** After a scripted edit of a chained line, look at the diff of that line and run the changed function once on one small item, checking its return value and the file it should leave behind, before the long job starts. Put comments on their own line above. Keep finishing steps (rename, clean-up, return) on separate lines, so that an edit of a setting cannot reach them.

**Principle:** Code that still parses can have lost its ending; after editing a build step, prove on one item that its last effect happened, not only that its first one did.

**Third slip of the same kind, and a wider variant (2026-12-28).** (1) A scripted edit put a comment into the middle of a chained one-line statement in the check of a new scene, and the calls behind it were switched off; it was found only because the expected output line was missing. (2) An older scripted replacement in the text file with the publishing texts had silently removed the whole head of one section (title, cover, tags, pinned comment); three commits passed before anybody noticed, and the text was restored from version control. Both have one cause: the script asserted that its search text was found once, and nothing looked at what disappeared.

**Barrier to build:** after every scripted edit compare the file with its last committed version and print the removed lines that have no counterpart among the added ones; removed headings, removed `def` lines and lines whose code now stands behind a `#` stop the step. For code, also compare the number of executed statements before and after with a syntax tree; a drop that the edit did not announce stops it.

**Fourth occurrence (2026-12-28).** The rule "never put a comment in the middle of a chained one-line statement" had been written into the working notes after the third slip and was in context. The same edit was made again: a comment went into the middle of a long line and switched off the loudness limiter that stood after it. It cost one minute, only because the function was run on all scenes right after the edit; the compiler had accepted the file.

**Barrier now in place (project level).** Edits by exact replacement go through one small helper that refuses to write the file when the inserted text ends in a comment and code of the old line still follows it, when the old text is not found exactly once, when the result does not compile, or when the file has fewer statements than before and the edit did not say so. It was tested on cases that must fail before it was used. Of the barrier asked for above this is the part for code; the comparison of text files with the last committed version is not built yet. The remaining gap: an editor used without the helper has no such check.

**Fifth occurrence (2026-12-31), past the helper.** A comment went into the middle of a chained line in the set-up of a new scene, and everything behind it on that line was switched off. The guarded helper from the last entry existed and would have refused the edit, but the edit was made with a replacement function written on the spot, which has no guard.

**Addition to the barrier:** a guard that has to be chosen each time is still a reminder. The check belongs where every script passes anyway: at the start of the scene command that draws, checks or renders. It reads every comment that stands behind code on the same line and stops when a part of its text is itself valid code after a statement separator.

**Built the same day (project level).** The shared scene command now runs this check on the file it was started from and refuses to go on. It was tested with a planted slip, which it stopped, and with a sound file, which it let through; a run over all committed scripts found no other switched-off code.
