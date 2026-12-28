---
id: 6
title: "Standing choices for the simulation videos are missing from the instruction file, so the agent followed a rule meant for another format"
status: open
type: internal
skill: []
proposes_skill: []
target_file: ["CLAUDE.md"]
siblings_checked: "none — no skill family registered in this workspace"
area: "CLAUDE.md, section on the simulation videos (Sims)"
date: 2026-12-22
session_context: "adding a standing person and a sunset background to a physics simulation video, then correcting its sound; user asked for more ideas and narrowed autonomy to propose-first; user asked how to make real 3D water in Blender; user asked to fit the water mechanic into the episode theme and capped it at 20 seconds; user repeated for the third time that knocks and pops drown in the music and asked that the balls knock out the music themselves; user ordered that every ball sounds and that every delivered video is compressed without visible loss; correction of the first scene of the black-background simulation video; user stated the physics rule for all simulation scenes; user set the pace for the next long video and froze the delivered one; user ordered that every finished file is delivered without metadata; cover of the compilation video: the user had to repeat two older wishes; building the scenes of a long video, night of 28.12.2026"
parked_until:
resolved:
resolution:
reference:
commands_verified: "`grep -n -i 'sims\\|симуляц' CLAUDE.md` — hits only the reference-copy section and one sentence on easy videos, no line on cast or sound"
next_actor: review
use_evidence:
escalated:
---

**Issue:** The instruction file says one character is the lead of all animations without exception. When the user asked for a standing person in a simulation background, the agent started with that character and was corrected twice: the simulation videos already have their own drawn cast. Later in the same task the user also had to say that simulation sound must hold only event sounds and no background bed. Both choices existed only in the conversation, not in the file.

**Suggested improvement:** Add a short block to the Sims section of CLAUDE.md: background people come from the existing simulation cast (samurai, umbrella girl, kite boy, lantern girl, maple guy, grandparents), not the lead character of the story videos; sound is events only, no pad, wind or wave bed; layered pseudo-3D is allowed, full 3D is not.

**Principle:** A rule worded as "always, everywhere" gets applied outside the format it was written for. When a project has several formats, state each format's own standing choices next to the general rule and name the exception there.

**New instance (2026-12-22, same day):** After two mechanics had been designed, rendered and sent in one go, the user wrote that ideas must be proposed first and that the agent's freedom is limited from now on. An earlier request to ask before each action also lives only in the conversation: `grep -n -i "предлож\|разреш\|Делать?" CLAUDE.md` finds the render gate and one unrelated line, nothing on proposing first. The fix proposed above still fits (a missing standing choice), it only needs one more line.

**Addition to the improvement:** In the same Sims block state the working order: ideas are listed in chat, nothing is built until the user picks one; after the pick, a sketch frame goes out for approval before the full render. Saving work with commit and push stays automatic.

**Change of a standing choice (2026-12-22, later the same day):** The user asked for examples of real 3D water with thrown 3D balls, rendered in Blender at 4K, "not pseudo-3D". The line proposed above, "layered pseudo-3D is allowed, full 3D is not", is therefore out of date. In the Sims block write instead: layered pseudo-3D is the default look; real 3D in Blender is allowed where the user asks for it (first case: the water piece).

**New instance (2026-12-22, evening):** The water mechanic was built as a stand-alone picture: neutral room, plain number on the wall, no characters. Only after a trial frame did the user write that it has to be worked into the theme of the running episode and must not last longer than 20 seconds. The look had to be redone. The earlier wish "no background, just a room and a glass box" was read as "no episode style either", which it was not.

**Addition to the improvement:** In the same Sims block state the default for a new mechanic: it belongs to the running episode unless the user says otherwise, so it takes the episode's left column (tag, name, counter, total), the mochi couple and the season's colours from the first sketch on. Name its place in the episode and its length in the first proposal; the water mechanic is capped at 20 seconds.

**New instance (2026-12-22, late evening):** The user corrected the sound a third time: the pops of splitting balls and the knocks on the ring wall must not merge with background music, must be pleasant and varied, and the music itself must be knocked out by the balls hitting the wall. The line proposed above, "sound is events only, no pad, wind or wave bed", was followed and still did not cover this: the melody was a separate layer started by events, which the user hears as background music.

**Addition to the improvement:** In the same Sims block replace the sound line with: no background music at all; every note is one ball hitting the wall, at the moment and on the side of the hit, in the material of that wall; a pop is a separate dry sound between the notes, with its own set of voices per mechanic; the build refuses a track where knocks or pops are not clearly louder than the rest (gate in `s2d02_sound.py`, checked again by `build_s2d02.py`).

**New instance (2026-12-23):** Two more standing orders exist only in the conversation: every ball that is cut, crushed or split sounds, with nothing thinned out; and every delivered video is compressed to a normal size without visible quality loss. Both were given as "always". They are now enforced by the scripts (`s2d02_sound.py` counts the pops, `shorts.py` runs `shrink.py` with a quality meter) and written in `sims/PUBLISH.md`, but the instruction file still says nothing about them.

**Addition to the improvement:** In the same Sims block add one line for each: "every split has its own sound" and "always run `shrink.py` before sending". Point to `sims/PUBLISH.md` for the full pre-send list.

**Change of a standing choice (2026-12-23, first scene of the new long video):** The user saw a trial scene and asked for it without the mochi characters and without the intrusive, recognisable music. Two lines proposed above are therefore out of date for the new video: "the mochi couple from the first sketch on" and "the music is knocked out by the balls hitting the wall". The tune followed the earlier order to the letter and still read as music laid over the picture.

**Addition to the improvement:** In the same Sims block write for videos in the plain black style: ordinary balls only, no characters; no melody at all, a wall hit is a short knock whose height follows the size of the ball. A known tune is not to be used as the source of the notes.

**Another standing choice (2026-12-23).** For the simulation scenes the user wants true marble physics: full gravity for every ball, whatever is not caught pours down, moving parts are solid; gravity may differ between mechanics where it helps. Sound choice for the first scene: the glass-marble variant. Both belong in the instruction file with the other standing choices.

**Another standing choice (2026-12-23, after the whole long video was delivered).** The user refused the finished video as a repeat of the two reference videos and set the pace for the next one: no title pauses between scenes, instant joins, the most spectacular simulation first; the delivered version is not to be touched until its retention graph is there. Written in `sims/PUBLISH.md` (section on the next long video); the instruction file still says nothing about it.

**Addition to the improvement:** In the same Sims block add: own rules and own wording in every scene, instant joins, strongest scene first, and a pointer to `sims/PUBLISH.md`.

**New instance (2026-12-25):** After the finished video had been sent, the user ordered that metadata be removed from everything. It is one more "always" order that existed only in the conversation: `grep -n -i "метадан" CLAUDE.md` finds nothing. It is now enforced by the scripts (`shrink.py` and `s4_join.py` stop when a finished file still carries any) and written in `sims/PUBLISH.md`.

**Addition to the improvement:** In the same Sims block add one line: finished videos and covers carry no metadata, checked with `sims/clean_meta.py --check`.


**New instance (2026-12-27, cover of the compilation video):** The user picked a cover and asked that the key word be yellow instead of red and that the number stand exactly in the middle. Both wishes were not new: on 17 December the user wrote that viewers like yellow captions, on 20 December that the balls on a cover must be exactly in the centre. They existed only in the conversation, so a new cover repeated the fault.

**Addition to the improvement:** In the same Sims block add one line: before a cover is drawn, read the cover rules in `PROMPT_JOURNAL.md`, section 6 (key word and number in yellow, the rest in white, things exactly in the middle, a wall of scenes slightly blurred, only what is really in the video). They are written there since today.


**Two more standing choices that lived only in the conversation (2026-12-28).** A title was offered in a new style with an emoji, and the user answered that titles keep the style of the earlier ones (a fixed sentence pattern about the brain with one slang verb) and carry no emoji. Both choices could be read off the user's own earlier titles, but no file said so. They are now written in the publishing notes and in the prompt journal of the project; the instruction file still does not point to them.
