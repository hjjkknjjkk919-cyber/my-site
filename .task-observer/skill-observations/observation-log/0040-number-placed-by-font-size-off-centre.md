---
id: 40
title: "A number drawn inside a figure was placed by a guessed share of its font size, so it stood visibly off centre on the sheet the user chose from"
status: open
type: open-source
skill: []
proposes_skill: [video-thumbnail-from-references]
target_file: []
siblings_checked: "none — no skill family registered in this workspace"
area: "thumbnail drawing, placing of text and numbers inside a shape"
date: 2026-12-27
session_context: "user picked one of four covers for a compilation video and listed four corrections"
parked_until:
resolved:
resolution:
reference:
commands_verified: "a colour mask over the finished picture gives the middle of the digits — 39 px above the middle of the mouth before the fix, half a px after it, at 1280 px width"
next_actor: review
use_evidence:
escalated:
---

**Issue:** Four cover variants were sent. The number in the creature's mouth was meant to be in the middle, but its place had been set by its top edge minus a share of the font size chosen by eye. It ended up 39 px too high at 1280 px width. The sheet had been checked for spelling, for true numbers and for reading at phone size; nobody measured alignment. The user picked that variant and named the off-centre number as the first thing to fix.

**Suggested improvement:** In the proposed thumbnail skill, add a layout step before a sheet goes out: every element that stands inside a shape is positioned by the bounding box of its drawn pixels, and the offset between the two middles is measured and printed; more than 1 % of the picture height is a fault. The helper that draws fat text already centres by the bounding box, so using it everywhere removes the guess.

**Principle:** Text carries invisible space above and below its glyphs, so placing it by font size or by its top edge misses the middle. Position anything that is meant to be centred by its drawn bounding box, and measure the offset before anyone else sees the picture.
