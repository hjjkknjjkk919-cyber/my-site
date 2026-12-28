---
id: 25
title: "A function added to a growing library silently replaced an older one of the same name that a finished scene still used"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "shared library of small named functions that grows with every scene"
date: 2026-12-25
session_context: "a video of 24 scenes, each with its own sound material; the library of voices grew by appending functions for every new scene; a video of 26 scenes; voices for scene 29 replaced those of scenes 2 and 13 until the set-wide check named them"
parked_until:
resolved:
resolution:
reference:
commands_verified: "none"
next_actor: review
use_evidence:
escalated:
---

**Issue:** Every new scene added its own small sound functions to the end of one shared file. One new function got the name of a function written six scenes earlier. The language accepts that without a word: the later definition wins, and the earlier scene would have played the new scene's sound at its next build. The scene was already finished and checked, so nothing in the plan would have looked at it again. The collision was found by chance and removed by renaming; a check for duplicate names was then run by hand once.

**Suggested improvement:** Let the library refuse to load when two functions carry the same name (a few lines that read the file's own syntax tree, run at import), or keep the functions of each scene in a namespace of their own. When the library changes, rebuild the results of the finished scenes and compare them with the stored ones.

**Principle:** In a file that grows by appending, a name collision changes finished work without an error. The check for it belongs in the file itself, not in the memory of whoever adds the next piece.

**Second occurrence (2026-12-28).** In the next long video the same thing happened twice in one evening: two sound functions added for one of the last scenes carried the names of functions that two finished scenes used. The language again accepted it, and the finished scenes would have played another scene's sound at the next build. This time it was not found by chance: a check that every scene keeps its own voices, run over the whole set after each addition, named the scenes that had become alike. The names were changed and the finished scenes rebuilt.

**Barrier now in place (project level).** The last lines of the voice library read the file's own syntax tree at import and stop with the name and both line numbers when a function is defined twice, so the check rides with the file and cannot be skipped. The remaining gap: the other shared libraries of the project (drawing helpers, scene seams) have no such guard.
