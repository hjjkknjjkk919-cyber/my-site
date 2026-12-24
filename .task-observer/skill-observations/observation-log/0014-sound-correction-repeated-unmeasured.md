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
session_context: "re-mixing the sound of a long physics simulation video after the user repeated that pops and wall hits drown in the music; user ordered that every single split ball sounds, no thinning; third version of the first scene, clean pops; fifth version of the first scene, brighter pops and pops at the snap; first scenes of two new videos, the user repeats the rule about varied sound"
parked_until:
resolved:
resolution:
reference:
commands_verified: "NOT RUN — the body quotes measured values from the session, no command"
next_actor: review
use_evidence:
  - 2026-12-24 used — the sound of two scenes was measured against ten strong videos before delivery
escalated:
---

**Issue:** The user asked once that the sounds of splitting balls and of balls hitting the wall must not merge with the music. The agent answered by balancing layers against the melody, reported the point as done, and delivered. The user then repeated the same correction twice, in stronger words. A measurement made only after the repeat showed the first fix had never worked: pops sat about 11 dB below everything else and wall hits about 20 dB below, with no event clearly audible. The agent cannot hear audio and had said so, but no number stood behind the word "done". The rule was written down in the conversation and backed by nothing.

**Suggested improvement:** Second violation of the same rule, so a barrier and not a reminder. For every sound the user names as important, the render step measures its level against the sum of everything else in the first 60 ms and refuses to write the file below a set margin (here 6 dB in the median and 3 dB for at least 85 percent of events); the assembly step refuses a track without a passed measurement or with a changed checksum. This barrier is now in the project scripts. For other projects: put the same check into the render pipeline skill as a required step wherever audio is mixed by an agent that cannot listen.

**Principle:** A quality the agent cannot perceive must be turned into a number before the first delivery. If the user has to repeat a correction, the earlier "done" was a guess; replace it with a gate that fails the build.

**New instance (2026-12-23):** The gate from this entry was in place and passed, and the user still had to correct the sound: many balls split in silence. The agent had capped the number of pops per moment to keep the mix clean, wrote that down as a design choice in the code, and never told the user that most splits had no sound. The gate measured only the pops that were placed, so a missing pop could not fail it. The order now is: every single ball that is cut, crushed or split has its own sound, even if it turns into mush.

**Addition to the improvement:** The gate also compares counts: the number of events in the simulation against the number of sounds placed, and refuses the track when they differ (done here: `T.made == T.born` in `s2d02_sound.py`). A limit that drops part of what the user asked for is named in the delivery message, with the number dropped.

**New instance (2026-12-23, new long video, scene 1):** The user said a further time that the pops are not clean, although the measured gate had passed. The gate only asked whether pops are louder than everything else; thousands of them inside 0.15 s, plus a crackle layer and ringing knocks, passed it and still sounded like noise. A spectrogram of the winning reference beside ours showed the cause at once: there every pop is one separate rising tone with silence around it, and the overall sound is about twice as bright.

**Addition to the improvement:** The sound gate also needs a separation rule: a minimum gap between foreground pops, and each pop at least 6 dB above everything else in its own 30 ms. Before the first delivery of a new sound, put its spectrogram beside the reference the user named.

**New instance (2026-12-23, scene 1, fourth version):** The user called the pops dull and noticed that nothing pops when the jaws snap shut. The first was measurable beforehand: the attack took 3.7 ms against 1.6 ms in the reference and the 2-10 kHz bands were 6-10 dB lower. The second was hidden by the event data: balls were removed at the start of the closing move, 0.15 s before the snap, so there was no moment to attach a pop to.

**Addition to the improvement:** Check a new sound against the reference in three numbers before sending: attack time, level per octave band, and whether every visible contact has a sound within one frame of it.

**New instance (2026-12-24, first scenes of two new videos):** After the two scenes were delivered, the user set the first rule of the session: the most varied sound possible in every mechanic, and varied mechanics. The same wish had been given two days before (change the sound radically in every mechanic). Both new soundtracks passed the gate, because the gate measures how clean and how loud each event is and never compares one scene with another. In the code both scenes build the splitting pop, the most frequent sound, on the same base voice; the difference was assumed from the different names of the added layers.

**Addition to the improvement:** The gate needs a variety rule beside the cleanliness rule: each scene writes the list of voices it used, the assembly refuses two scenes that share a voice, and a scene with fewer than a set number of distinct voices fails. A measured distance between the spectra of the most frequent events of two scenes backs the list, since two names can hide one sound.
