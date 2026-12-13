# Handoff log — "Nocturnal Editorial & Kintsugi" channel style (full English version)

Read this first in a new session. It holds everything needed to keep producing videos, thumbnails and brand assets in the approved style, now for an **English-language** version of the channel (women 20–30, relationships and psychology).

---

## 1. Project in one paragraph

A faceless YouTube psychology channel for women aged 20–30. Topics: relationships, attachment, people-pleasing, "the strong friend", hyper-independence. The Spanish channel is **«Ella Elige»** ("She Chooses"). The English version keeps the same visual system, character and structure; only the language and the voice change. Longform essays run 9–12 minutes, built from modular 2D vector animation in React/SVG (Remotion for video, a standalone HTML prototype for previews).

**Reference implementation, approved by the owner:** `prototypes/nocturnal/`. Every new animation on the channel must match it.

| File | What it is |
|---|---|
| `prototypes/nocturnal/lib.jsx` | All reusable components: palette, filters, character rig in 4 camera angles, backgrounds, spheres, kintsugi cracks, kinetic type, glass cards, scenes 1–3 |
| `prototypes/nocturnal/App.jsx` | Interactive prototype: rAF clock, autoplay, scene buttons, mouse parallax, `window.__seek(scene, localTime, globalTime)` for screenshots |
| `prototypes/nocturnal/brand.jsx` | Thumbnail (`#thumb`, 1280×720), avatar (`#avatar`, 800×800), banner (`#banner`, 2560×1440) |
| `prototypes/nocturnal/build.mjs` | esbuild bundle → `index.html` (prototype) and `brand.out.html` (brand). Run `node build.mjs` from that folder |
| `brand/ella-elige/nocturnal/` | Rendered thumb, avatar and banner |
| `public/fonts/nocturnal/` | Fraunces (serif, regular and italic), Inter (grotesque), self-hosted |

Live prototype artifact: https://claude.ai/artifact/L5GKCP6F9GtDdsMTaxpgW3

---

## 2. Design system (hard rules)

**Concept:** lineless editorial illustration in the spirit of New Yorker spot art and Headspace. The night is quiet, the light is soft, and gold repair lines mark where she cracked.

### Banned
- Any stroke or outline (`stroke="none"` everywhere). Edges come only from fills and rim light.
- White "sticker" outlines around characters.
- Identical repeating wave or hill backgrounds.
- Clipart: pink folded brains, smileys, stick legs, emoji in the frame.
- Subtitles with a black outline. Text sits on darkness or on glass.

### Palette
| Role | Hex |
|---|---|
| Base night | `#12141D` |
| Deep plum-night | `#1D1B29` |
| Indigo | `#2A2F45` |
| Dusty rose | `#C9828E` |
| Terracotta | `#D97B66` |
| Cream (text, highlights) | `#F4EFEA` |
| Kintsugi gold (always with glow) | `#F3B34C` |
| Cold rim (phone light) | `#C9D6FF` |
| Warm rim (window, amber) | `#FFC27A` |
| Skin / shadow / deep | `#C98E80` / `#8E5B5A` / `#4E3340` |
| Hair / hair highlight | `#231A24` / `#3E2C38` |
| Sweater / folds / highlight | `#8C5A68` / `#6A4050` / `#A9707E` |
| Silhouette | `#17161F` / `#211F2C` |

### Layers: every scene has 3 parallax depths
1. **Background (depth 0.25):** a bedroom with slanted window light, a rainy window, a rooftop with a sunset horizon, or the "psychological atlas" (graphite `#191B24` plus a 40px grid at opacity 0.08).
2. **Midground (depth 0.6):** the heroine plus metaphors: dark spheres (worries), a gold thought-thread (flowing dots), a minimalist flower instead of a brain, translucent armour.
3. **Foreground (depth 1.3, `feGaussianBlur stdDeviation=4`):** plant edge, cup silhouette, dust in the light beam.

The camera drifts slowly (sin/cos) and pushes in about 6% over the scene. In the prototype the mouse adds parallax.

### Texture and UI
- **Film grain:** `feTurbulence fractalNoise baseFrequency 0.85–0.9, numOctaves 2`, desaturated, `mix-blend-mode: overlay`, opacity **0.055** (0.07 on stills). The texture jumps position at 12 fps.
- **Vignette:** radial, transparent to `rgba(5,6,10,.55)`.
- **Glass UI:** `background rgba(255,255,255,0.06); backdrop-filter blur(12px); border 1px solid rgba(255,255,255,0.12); border-radius 18px`. The "her" bubble variant uses a rose tint `rgba(201,130,142,0.2)` with a gold-tinted border.

### Typography
- **Headlines:** Fraunces (serif), 54–120px, letter-spacing −0.01 to −0.02em. Key word in *italic gold* with a soft glow.
- **Body, labels, footnotes:** Inter, 13–34px; labels uppercase with 0.08–0.14em tracking.
- **Kinetic reveal, word by word:** each word goes opacity 0→1, translateY 0.42em→0 and blur 10px→0 over 0.7 s, staggered 0.06–0.09 s with cubic in-out easing. Never typewriter for headlines; typewriter is only for her chat reply.

---

## 3. Character rig (the heroine)

She is 25, with a messy bun, loose face strands and an oversized knit sweater with folds. She is lineless, uses 2–3 tones per material, and gets rim light from the scene's light source.

### Four camera angles (all in `lib.jsx`)
| Angle | Component | Use |
|---|---|---|
| `closeup_3_4` | `Closeup({t, glow, rim, tear, look})` → `HeadCloseup` + `SweaterFront` | Emotion beats, thumbnails, avatar. Props: `rim="rimCold"` or `"rimWarm"`, `tear` 0..1, `look=[dx,dy]` pupil offset |
| `over_shoulder` | `OverShoulder({t, crackP, crackPulse})` | Phone or chat scenes. Back of head, bun, arm holding phone |
| `window_silhouette` | `WindowSilhouette({t, pulse})` | Resolution and calm beats. Seated profile, warm rim, kintsugi pulsing |
| `atlas_metaphor` | `Atlas({t, lt})` | Explaining the psychology: translucent armour outside, flower inside, gold cracks |

### Idle animation, always on
- **Breathing:** torso `translateY(sin(t·1.6)·2)` plus `scaleY(1 + sin·0.008)`.
- **Blink:** `blinkAt(t, period≈3.6, offset)` drives the upper-lid rect inside the eye clipPath.
- **Hair:** each strand is a `<g rotate(sin(t·1.3)·3°)>` around its root; the bun sways at half amplitude.
- **Head:** a slow nod of ±1.5°.

### Rig rules (all projects, no exceptions)
1. **Bones:** limbs are nested `<g>`: torso → neck → head, and shoulder → forearm → hand. Each group rotates around its joint coordinate, with a 6px overlap. Never move a hand or head with loose x/y.
2. **Elbows:** they bend only forward or up, 0–115°.
3. **Eyes:** white, iris, pupil and eyelid sit inside the head `<g>` and are clipped by a `<clipPath>` of the eye-white shape.
4. **Sandwich grip:** palm (behind) → object (phone, cup) → fingers (in front), all in **one** group rotated with the object.
   - The thumb runs along one edge of the phone.
   - The fingertips wrap the opposite bezel and never sit on the screen.
   - The palm shows below the phone and joins the wrist.
   - (This fixed the "hand goes through the phone" bug.)
5. **Legs:** always present and intact; knees never bend backwards. A seated back view shows the shins hanging below the ledge.
6. **Fingers:** each finger grows from its own knuckle and fans outward. The gap between fingers is larger than the finger thickness, and the thumb sits on the side.
7. **Monsters, if ever used:** long thin fingers and no claws.

### Light logic (checked bug)
Light must come from a real source and travel in one direction. A window beam is the convex hull of the window rectangle and its projected patch on the floor, falling away from the source (for a high source, down and toward the camera). Add a floor patch with the mullion shadow (two quads). The rim on the character sits on the side facing the source.
- `rimCold`: phone at lower left.
- `rimColdBack`: phone in front of a back view.
- `rimWarm`: window on the right.
- `rimTop`: horizon ahead (banner).

---

## 4. Animation recipes (copy from `lib.jsx`)

| Effect | Recipe |
|---|---|
| Rim light without outlines | `feOffset(SourceAlpha, dx,dy)` → `feComposite operator="out"` gives the edge strip on the side opposite the offset. Then blur 2.4, flood the rim colour, clip to SourceAlpha, add a 35% bloom and merge over the source |
| Kintsugi crack | `crack(points, width)` builds a filled zigzag polygon that is thicker in the middle. Apply `filter=goldGlow` (blur 6 and 16 merged). Reveal it with a `<mask>` circle growing from the crack origin, or a rect growing downward. Pulse with `0.6 + 0.4·sin(t·2.4)` |
| Limbs | `capsule(x1,y1,x2,y2,r1,r2)` gives a filled rounded limb between joints |
| Hair strands | `strand(x0,y0,x1,y1,cx,cy,w)` gives a tapered filled strand |
| Dark spheres | Radial gradient `#3A4160 → #151826 → #07080D`, a small cold highlight and a soft contact shadow. They float on sin/cos |
| Sphere dissolve | `Spheres({items, dissolve:i=>0..1})`: the sphere shrinks and fades while 16 particles fly out and rise. Particles turn from indigo to gold after 25%, with a soft blur |
| Gold thought-thread | 26 dots along a sine path from head to heart, flowing with `(i/26 + t·0.07) % 1` |
| Dust in the beam | `Dust({t, n, box, color, op, seed})`: deterministic `rnd(i)` positions, slow drift and twinkle |
| Rain | Thin rounded rects 1.6px wide, speed 380–680 px/s, opacity 0.18–0.43, clipped to the window |
| Scene cut | A quick dip: an ink rect at opacity `1 − |lt − cut| / 0.18`. Scenes crossfade 0.55 s in and 0.45 s out |
| Camera | `Parallax({depth, cam})` with `cam = {x: sin(t·0.21)·10, y: cos(t·0.17)·6, push: progress·0.06}` |

### Scene templates (from the prototype, 8–10 s each)
1. **"The one who always answers"** (`closeup_3_4` → `over_shoulder`). Night, phone glow. Four glass messages asking for favours arrive. She types "I'm fine, don't worry about it". A gold crack runs across her shoulder. Headline: "She can always handle it." Subline: "That's what everyone thinks."
2. **"Atlas: shield and flower"** (`atlas_metaphor`). A grid with a translucent armour bust and a flower inside. Spheres float in, and the gold thread flows. Labels: OUTSIDE "Shield: 'I've got it'" and INSIDE "What she tells no one". Footnote: "Hyper-independence · Defense mechanism".
3. **"The window"** (`window_silhouette`). Rain and an amber beam. The spheres dissolve into gold light and the kintsugi pulses. Headline: "Today she texted Caro back: 'I can't today.'" Subline: "And nobody left."

---

## 5. Brand assets in this style

| Asset | Composition |
|---|---|
| **Thumbnail** 1280×720 | Heroine `closeup_3_4` on the right with a tear, a cold phone rim and a warm window beam. Left side: large serif headline with the key word in gold italic. Two tilted glass chips: HIM "Seen 11:40 PM" and YOU "Did you get home ok?". A gold crack on the shoulder. A terracotta tag such as "5 signs · #4 hurts" |
| **Avatar** 800×800 | Heroine close-up with a warm amber rim, an amber glow upper right, a shoulder crack and dust. No text, circle-safe |
| **Banner** 2560×1440 | Night sky (ink → indigo → rose → terracotta horizon) with stars and a distant city with warm windows. A rooftop ledge with a couple seen from behind, holding hands, a gold glow at their hands and a top rim from the horizon. The channel name is a serif with the key word in gold italic plus a tagline, all inside the safe area (x 507–2053, y 508–931) and never covering the couple |

To render:
```bash
cd prototypes/nocturnal && node build.mjs
# then use Playwright: open brand.out.html#thumb|#avatar|#banner at native size,
# await document.fonts.ready, and take a screenshot (JPEG q92; PNG for the avatar)
```

**English channel name:** decide with the owner. Keep the pattern of short, her-centred phrasing, with the second word set in gold italic. Candidates: "She Chooses", "Her Choice Now", "Quietly Chosen". The tagline idea is "For women who are done guessing."

---

## 6. Audience portrait (applies to the English version too)

Source: comment mining on FemForward-style channels, the reference sub-niche. See `AUDIENCE_ELLA.md` for the full portrait.
- **She is the centre.** Never frame a video as "how to please him" or "what men want"; those performed worst.
- **Calm beats drama.** "Peace" is the most frequent word in comments.
- **Give lists she can save or send** ("sending this to the next guy").
- **Use named mini-stories** (Vale, Caro, Nora, Maya) with concrete times, apps and texts.
- **Add 1–2 real-life jokes per video**, e.g. "married 18 years and still watching".
- **Thumbnails that worked:** she is the one glowing; there is a promise or a number; the viewer can place herself in the frame.
- **Thumbnails that failed:** they are about him, use a vague "THIS", or show clay 3D figures.

---

## 7. Writing rules: anti-AI English longform

These rules come from the Wikipedia page "Signs of AI writing" plus the humanizer and anti-ai-writing guides.

**Banned:**
- "It's not X, it's Y", "not just X but Y", and "more than X, it's Y" reveals.
- Reflexive triads; use 2 or 4 items instead.
- Anaphora runs such as "You stop… You stop… You stop…".
- Vocabulary: delve, dive into, navigate, foster, empower, crucial, essential, pivotal, landscape, tapestry, testament, journey (as a metaphor), "in today's world", "it's worth noting", "at the end of the day", "game-changer", "take it to the next level", "unlock", "embrace".
- Atmospheric openers (light, hour, rain just for mood). Open with the point.
- Name emotions plainly ("you were furious") rather than "something shattered inside".
- No moral at the end of a paragraph, no warm epilogue after the ending, no "in conclusion", no poster quotes, no kintsugi metaphor as the stated lesson. The visuals carry the kintsugi; the script never explains it.
- No em dash in narration, no Title Case headings, no emoji in scripts, no bold "**Term:**" lists.

**Required:**
- Concrete detail: names, apps, exact times, amounts, the real study (author, year, sample size).
- Varied sentence length, with one sentence louder than the rest.
- Honest open ends.
- An occasional "I" from the narrator.
- At most 3 "liveliness" additions per longform, each traced to a real comment or the portrait.
- Second person "you", casual and warm, never preachy.

**Script structure** (`SCRIPT_ELLA_EP1.md` is the Spanish model, about 1,650 words for 11–12 min):
- Hook up to 1:30: a chat line, a hard study fact, "you're not stupid", "I won't tell you to leave him", a tease of the worst sign, a joke, and "at the end I'll tell you what Vale did".
- Then the story, 5 signs each with a study, "the uncomfortable part", back to the story, and the summary with a CTA ("comment just '4'").
- Each line of the script maps to one animation beat. The visual changes every 4–6 s.

---

## 8. Voice

- **ElevenLabs** through the proxy (`api.elevenlabs.io`; send the header `xi-api-key: dummy` and the proxy injects the key). Check `/v1/user/subscription` before generating. The Starter tier had about 6k characters left.
- **Free path that worked:** design a synthetic voice with ElevenLabs Voice Design (`/v1/text-to-voice/create-previews`, free), then clone it locally with **Chatterbox Multilingual** (MIT licence, CPU, `language_id="en"` for English). Script: `scripts/ella_voice_cb.py`. It writes per-line files to `lines_cb/NNN.mp3`, trims silence, joins with 0.35/0.9 s gaps, runs loudnorm, and outputs `voice.mp3` and `timings.json`. Then run `scripts/ella_timings_ts.py`, which writes `ep1Timings.ts` with `HAS_VOICE=true`.
- Never clone a real person's voice, including another creator's shared ElevenLabs voice.
- **edge-tts** also works after appending the proxy CA to certifi. For English try `en-US-AvaNeural` or `en-US-EmmaNeural`.

---

## 9. Environment gotchas (cloud container)

- Chromium path: `/opt/pw-browsers/chromium_headless_shell`. Do not install Playwright.
- Google Fonts fail inside headless Chromium (proxy CA). Use self-hosted fonts from `public/fonts/...` and load them with FontFace plus delayRender in Remotion. `curl` can fetch the font files themselves.
- cdnjs is blocked from the container. Bundle React with esbuild into the HTML; React 19 has no UMD build.
- Remotion: use the separate entry `src/fuertes-entry.ts` so the main Root's network fonts do not time out. Use `enableCaching:false`, put temp render scripts in the repo as `./.x.tmp.mjs` and delete them afterwards.
- **Never** start the final render or GitHub Actions without the owner typing «ДА, ЗАПУСКАЙ ФИНАЛЬНЫЙ РЕНДЕР».
- **Preview:** one contact-sheet JPEG, about 75% quality, at most 1200px wide.
- **Git:** branch `claude/magical-mayer-5xdjfh`. The stop hook requires everything to be committed and pushed.

---

## 10. Prompt examples (paste into a new session)

**Production kickoff**
> Read `HANDOFF_NOCTURNAL_EN.md` and `prototypes/nocturnal/lib.jsx`. New English episode: "<title>". Write the script (1,500–1,700 words, 10–12 min) by section 7's rules, then a beat sheet with one line per animation beat: camera angle, background, metaphor, on-screen text, duration.

**New scene in the house style**
> Add a scene to `lib.jsx` using the existing rig: `over_shoulder` at night. Her phone shows a group chat; three glass notifications slide in ("Can you host Friday?", "You're the only one who's free", "Pleeease"). She types "Sure!" and deletes it. A gold crack appears at her wrist. 9 s. Lineless, rimCold, 3 parallax layers, kinetic headline "She almost said yes again." Keep the rig rules.

**Metaphor scene**
> `atlas_metaphor` scene: the armour bust holds a cluttered calendar instead of a flower. The spheres are labelled with glass footnotes ("Text Mom back", "Fix Dani's CV", "Gym?"). Footnote: "Fawn response · Polyvagal theory (Porges, 1994)". 10 s.

**Thumbnail**
> Thumbnail for "<title>" in `brand.jsx` style: closeup_3_4, warm or cold rim chosen by the mood, a 2–4 word serif headline with one gold italic word, two glass chips quoting real texts, and a terracotta number tag. Render 1280×720 and show me a contact sheet next to the previous thumbnail.

**English brand pack**
> Port `brand.jsx` to English: channel name "<name>", tagline "For women who are done guessing.", banner text in the safe area, and thumbnail chips "Seen 11:40 PM" / "Did you get home ok?". Render all three into `brand/<name>/`.

---

## 11. Open items at handoff
- **Spanish EP1 voiceover:** the Chatterbox clone of voice 3 is about 34/51 lines done. Afterwards: generate the timings, check them, and make a hook preview with sound.
- **Remotion port:** the EP1 hook (`src/compositions/Ella/Ep1Hook.tsx`) still uses the old peach style. Port the Nocturnal components from `lib.jsx` into Remotion: replace the rAF `t` with `frame / fps`, keep identical SVG and replace the HTML overlays with absolutely positioned divs.
- **English channel:** confirm the name, translate the EP1 script under the English anti-AI rules (rewrite it, don't translate literally), pick a voice, and re-render the brand pack.

## Scene kit v2 (EP1 reference, `src/compositions/Ella/Ep1Bg.tsx`)
Rule: no two consecutive beats share the same scene type or backdrop. Check with a one-frame-per-line contact sheet before any render.
- `SceneIdx` context: each part wraps its beat in `<SceneIdx.Provider value={LINES.indexOf(line)}>`. Backdrops pick a variant by line index, so neighbours always differ.
- `AtlBg` (data/text beats, 5 variants by index): graphite grid, top-down desk under lamp, dusk sky + city, wine/terracotta colour field with kintsugi crack, rain on glass with bokeh.
- `RoomBg` (behind closeups, 4 variants): bedroom, living room with floor lamp + sofa, kitchen with pendant cone, room with rainy window.
- `WinZoom`: the window-silhouette shot gets 3 framings (wide / close 1.4× / 1.22× + rose tint). Use the silhouette at most ~3 times per episode.
- `Rooftop({t,cx})`: couple seen from behind holding hands, gold glow on hands (banner figure). For "safety / calm / together" lines.
- `Duo` (in `Ep1Shell.tsx`): her closeup (left, x≈860) + Andrés `ManBust` (right, x≈1330). Props: `her{mood,look}`, `him{smile,look}`, `herOp` (she fades = losing herself), `himX/himOp` (he leaves), `thread` (gold line between them = connection). Use it so the man shows up regularly, not only in one beat.
- `ProfileHead`: opaque side profile with a brain in "scan" mode, sweep line and glowing spot (`spot`, `spotColor`, `spotP`). For neuroscience beats. It replaces the old transparent glass bust (Atlas): use Atlas at most once per episode.
- `Butterflies({m})`: butterflies that turn into gold sparks (for "butterflies were nerves").
- `Things({fade,glow})`: 4 top-down objects (salsa shoes, polaroid with a friend, sketchbook, calendar) that dim when lost and glow when recovered. `SalsaShoes` for a solo hero object.
- `PhoneHero({msgs:{title,list:[{text,me,p}]},typing})`: phone lying face-up on the desk, chat or notes on screen, typing dots, no hand (avoids grip rig issues).
- Marble reveal (Michelangelo effect): the same `Closeup` twice, top copy under a `feColorMatrix` stone filter with opacity 1-r.
