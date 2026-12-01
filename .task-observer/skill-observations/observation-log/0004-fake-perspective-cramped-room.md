---
id: 4
title: "Room background drawn as fake 2D perspective without metric scale came out cramped; layout was patched by eye repeatedly"
status: open
type: open-source
skill: []
proposes_skill: []
target_file: [CLAUDE.md]
siblings_checked: "none — no skill family covers scene layout; target is the project instruction file"
area: "scene/background layout for vertical 2.5D videos"
date: 2026-12-01
session_context: "Test frames for a flat-2D cartoon: room background with bed, desk, window, carpet and two characters"
parked_until:
resolved:
resolution:
reference: src/shkaf/Room3D.tsx
commands_verified: none
---

**Issue:** The room was drawn as a hand-made 2D projection (narrow back wall, huge side walls) and characters were sized independently of it. The user said "too cramped" and "picture and space broke". Furniture was moved by eye several times (bed, window, desk) and kept ending up hidden behind characters.

**Suggested improvement:** Add to the project style rules: build locations in real units (meters), with a floor plan and camera chosen first; place characters by projecting floor points and scale them by real height at that depth; check that every key prop stays visible next to the characters before rendering.

**Principle:** Fix the space before the props: choose scale, plan and camera first, derive all positions from them, and never patch individual objects by eye.
