---
id: 16
title: "One-frame flash and trembling crowd were delivered because the checks looked at sparse stills, never at the motion between frames"
status: open
type: open-source
skill: []
proposes_skill: [multi-scene-render-pipeline]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "delivery check of rendered simulation videos"
date: 2026-12-23
session_context: "fixing three short physics videos after the user reported a lump of balls flashing at one second and a stutter in all videos; reviewing a simulation scene for faults on the user's request; fixing micro bugs in a simulation scene after a user complaint; second round of small faults in the same simulation scene; assembling 24 finished scenes into one video"
parked_until:
resolved:
resolution:
reference: "sims/motion_check.py, sims/subpx.py (calm)"
commands_verified: "`python3 motion_check.py <old video>` — finds the reported flash at 21.23 s and one more at 20.5 s; on the new render — none"
next_actor: review
use_evidence:
  - 2026-12-24 used — the motion check ran before delivery and caught a one-frame picture error in a new scene (whole balls shown for one frame at each cut) and a frozen picture while the jaws were shut; both fixed before the user saw them
  - 2026-12-24 used — the motion check caught a ball vanishing for one frame at every bite before delivery
escalated:
---

**Issue:** Three rendered videos passed every check (sizes, loudness, black frames, a sheet of stills every few seconds) and were delivered. The user then saw a lump of balls that appears for a single frame and a stutter in all three. Neither can show up on stills sampled a second apart. The stutter had several causes at once: whole-pixel drawing, 30 frames per second, full-screen flashes, and a crowd in which every ball jumped about a pixel back and forth on every physics step. The last and largest cause was found only after the first fixes were already rendered, because nobody had measured the motion of single objects. The first filter against the tremble was then accepted on one number and made balls overlap during fast moves; a side-by-side crop with the unfiltered picture showed it, and a finished render had to be thrown away.

**Suggested improvement:** Before a simulation video is delivered, compare neighbouring frames over the whole file: a frame that differs from both neighbours while they match each other is a flash, a repeated frame inside motion is a freeze. For crowds, record the position of every object and measure how alike its consecutive steps are. Judge any smoothing filter against the unfiltered data at the worst moment, by number and by one crop next to the original, before the long render starts.

**Principle:** Stills prove how frames look, not how they move. Faults that live between frames need a check that compares neighbouring frames, and a fix needs a comparison with the unfixed baseline at its worst moment, not an average that looks fine.

**New instance (2026-12-23).** Seven versions of one scene were delivered with visible logic faults: objects slipping through a closed part, a group appearing beside its source instead of out of it, a frozen ending of almost two seconds, and a displayed doubling count that stopped being a doubling. All automatic checks passed. The faults were found only when the user asked to look for errors, by counting objects in forbidden places and reading the count sequence. The delivery check should also assert the scene's own rule: no object where none may be, the displayed sequence matches the stated rule, and the ending does not stand still.

**New instance, sharper (2026-12-23).** The neighbouring-frame check did mark a one-frame flash (a whole group drawn full size over a closed part, then gone, then growing again), but the marks were dismissed as fast legitimate motion because their times matched the action and the reference video had similar marks. The user then reported it as micro bugs. A second fault, hundreds of objects erased together in open space, had no check at all. What worked: consecutive frames of every action window, and a per-object test (no jump, no disappearance in the open, no birth away from the source). A mark may be dismissed only after its frames have been looked at one by one.

**Same session, one version later (2026-12-23).** A per-object test for jumps and disappearances passed, and the user still saw small faults. Measuring more properties per frame found them: share of objects reversing direction every frame (tremble), overlapping pairs, changes of speed above a limit, a straight invisible edge, an ending that filled, sagged and filled again. Large crops of the busiest moments showed the rest. The per-frame table of all these properties should be the standard check, run before the first delivery rather than after each complaint.

**Caught before delivery, but late (2026-12-25).** A video of 24 scenes was assembled, and the neighbouring-frame check marked 152 places. The strongest marks of every scene were opened as strips of six consecutive frames. One was a real fault: a container drawn full became empty for a single frame at the end of a scene, because an event stored a few milliseconds before the final moment reset it. The per-scene check had followed only the positions of the balls. The repair cost a new render of the scene, its two joins and a second encode of the whole file.

**Addition to the improvement:** Run the neighbouring-frame check on every scene right after its own render, not once on the assembled file, and open the strips of its strongest marks there. Build the assembly from one compressed part per scene, so that a late fault costs one part.
