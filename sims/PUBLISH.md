# Mochiverse Sims — упаковка канала и роликов

## Канал
- **Название:** Mochiverse Sims · **хэндл:** @MochiverseSims (проверено поиском YouTube 14.12.2026 — свободно; всё со словом «bounce» занято)
- **Слоган:** every bounce has a rule
- **Аватар / баннер:** `out/sims/branding_neon/avatar.png`, `banner.png` (безопасная зона — `banner_safezone.jpg`)
- **Описание канала:**
  > Satisfying physics simulations where every bounce follows its own rule — balls that split, multiply, escape rings, break mazes and play songs.
  > Every simulation is coded from scratch: original physics, original sound.
  > Pick your favorite in the comments — the most wanted rule gets the next video.
  > New long compilation every week + daily Shorts. 🎧 Headphones recommended.
- **Ключевые слова канала:** satisfying simulation, bouncing ball, physics simulation, satisfying balls, asmr simulation, ball escape, every bounce

## Перед отправкой любого ролика — всегда (приказы пользователя 23.12.2026)
1. **Каждый шарик звучит.** Любой разрезанный, раздавленный, съеденный или разделившийся шарик — свой хлопок, без прореживания, даже если выходит звуковая каша.
   Рождения пишет `s2d02_events.py` (`bt, bx, by`), звук кладёт `each()` в `s2d02_sound.py`; барьер не пропустит дорожку, где хлопков меньше, чем рождений.
2. **Картинка не подлагивает.** 60 к/с, шары рисуются в дробных точках (`subpx.blit`), толпа — без дрожи (`subpx.calm`), вспышек на весь экран нет (`subpx.flash` — только у места удара).
   Проверка движения всего файла: `python3 motion_check.py ролик.mp4` — вспышек в кадр-два и замерших кадров должно быть 0. Стоп-кадры такое не ловят.
3. **Нормальный размер без потери качества.** `shrink.py` сжимает и сам сверяет с исходником (VMAF ≥ 95); для Shorts это делает `shorts.py mux`.
4. Как и раньше: `python3 scripts/viral_learner.py selfcheck <mp4>` из корня репозитория, посмотреть лист кадров.

## Лонг s2d03 «Акула» — `out/s2d03/s2d03_full_v1.mp4` (8:15, 18 сцен, без музыки)
**Название:** `I Fed 1 Ball to a SHARK… It Became 8,192 (18 Satisfying Simulations)`
Запасные: `1 Ball vs SHARK = 8,192 Balls (18 Satisfying Simulations)` · `Every Bite Doubles the Balls… 18 Oddly Satisfying Simulations`

**Обложка:** `out/s2d03/cover_shark_v2.jpg` (число 8,192 в сцене набирается честно). **Конечная заставка:** 8:00–8:15, рамки под два видео и подписку.

**Описание:**
```
18 satisfying simulations, and each one follows a single rule you can read on the screen.
Every bite of the shark doubles the balls: 1, 2, 4… 8,192. Lightsabers cut every ball in two. A 1,500° ball melts its way through ice, chocolate, wax, wood and aluminium.
And at the end 8,192 balls build a picture. What did they make? Tell me in the comments!

No background music, only the sounds of the balls. 🎧 Headphones recommended.

0:00 Shark Jaws: Every Bite Doubles
0:20 Every Hit Adds a Ring
0:40 Lightsabers Cut Every Ball
1:03 A Full Square Splits Into 4
1:28 Will They Line Up Again?
2:03 Every Cell Divides
2:26 Red Eats Green, Who Wins?
2:56 1,024 Balls Become One
3:30 Where Will 1,650 Balls Land?
3:55 One Escapes, Three Come Back
4:25 Every Ball Grows Until It Touches
4:49 Will the Tape Close?
5:14 Brass Triangle Becomes a Wheel
5:37 Drops vs Soap
6:03 Every Key Steals a Corner
6:28 Fluffy Ball vs Tiny Holes
6:55 1,500° Ball vs 6 Layers
7:27 What Are 8,192 Balls Making?

Everything here is an original physics simulation, coded from scratch.

#satisfying #simulation #asmr
```
**Сборка:** `s3_a/b/c/d.py <k> sim|render` → `s3_voice.py all` → `s3_join.py` → `shrink.py`.

## Лонг №1 — `out/sims/ep01/ep01_long.mp4` (8:32, 25 механик по 20 с)
**Название:** `1 Ball Became 2,400… Then the Circle EXPLODED (25 Satisfying Simulations)`
Запасные (A/B «Проверить обложку»):
- `Every Bounce Has a RULE… 25 Satisfying Simulations (Which One Is Yours?)`
- `I Filled the Circle Until It POPPED… 25 Oddly Satisfying Simulations`

**Обложка:** `out/sims/ep01/thumbnail.jpg` — собрана из кадров самого ролика (0.5 с и момент «полного» круга), совпадает с первым кадром.

**Описание:**
```
25 satisfying physics simulations — every ball follows its own rule.
Which one was your favorite? Comment the number 👇

0:00 01 — Every bounce ADDS a ball. Will they fill the circle?
0:20 02 — Every cut makes 2. Will they fill the circle?
0:40 03 — Every bounce adds a SIDE. Will it become a circle?
1:00 04 — The core PULLS the ball. Every tile it hits SHATTERS.
1:20 05 — Every ball has its OWN gravity.
1:40 06 — Every ball the LIGHTSABER cuts splits in 2.
2:00 07 — Every time they meet, balls DOUBLE. Will they ALL hit the same point?
2:20 08 — Every bounce, the spinning walls CLOSE IN.
2:40 09 — The ball GROWS every time it eats an orb.
3:00 10 — Every ball the PRESS crushes becomes 3.
3:20 11 — Will the ball ESCAPE all 16 rings?
3:40 12 — Every bounce ties a LINE. Can you name the song?
4:00 13 — Every ball the blades CRUSH splits in 3.
4:20 14 — Every bounce SPLITS the ball in two. How many pieces?
4:40 15 — Every hit BREAKS the wall. Which color escapes first?
5:00 16 — Every bounce adds a RING to the ball. Will it fill the circle?
5:20 17 — The circle has a GAP. Every bounce adds a ball. Can they escape?
5:40 18 — Every bounce draws a LINE. What will it draw?
6:00 19 — Can 1 ball CLEAR the circle?
6:20 20 — Gravity ROTATES. Every hard bounce adds a ball. Will it fill up?
6:40 21 — Every bounce SHRINKS the circle. When will it get stuck?
7:00 22 — Every bounce, the snake GROWS.
7:20 23 — 4 colors. Each bounce CLONES itself. Which color wins?
7:40 24 — Every bounce PAINTS the wall. How long to paint it all?
8:00 25 — Same size balls MERGE. Can they become ONE?
8:20 End

All simulations are coded from scratch — original physics and sound.
🎧 Headphones recommended.

Sound effects: freesound.org (CC0); "dun dun dun" — freesound #146434 (CC BY 4.0).
Music on bounces: "Für Elise" (L. van Beethoven, public domain).

#satisfying #simulation #physics #asmr #bouncingball
```
**Теги:** satisfying simulation, satisfying balls, bouncing ball, physics simulation, oddly satisfying, asmr, circle explodes, katana simulation, lightsaber simulation, brain tingle

## Шортсы из тест-пака 2 (`out/sims/x-test2/sim01..04.mp4`, 16:9 → перед публикацией перегнать в 9:16)
| # | Название | Описание (1-я строка) |
|---|---|---|
| 1 | `Every Bounce Ties a Line… Can You Name the Song? 🎵` | Each bounce plays the next note. Name the song in the comments 👇 |
| 2 | `Will the Ball Escape All 16 Rings?` | Every escaped ring EXPLODES. How many tries did it take? |
| 3 | `Every Hit Breaks the Wall… Which Color Escapes First?` | Pick a color BEFORE it starts 👇 RED / GREEN / YELLOW / BLUE |
| 4 | `Every Bounce Adds a Side… Will It Become a Circle?` | Triangle → 32 sides. Did it become a circle? |
Хэштеги для всех: `#satisfying #simulation #bouncingball #asmr #shorts`

Мелодии на ударах — классика в общественном достоянии (К Элизе, Ода к радости, В пещере горного короля, Канкан): Content ID не прилетит. Поп-хиты дали бы клеймы и отдали монетизацию правообладателю.


## Лонг ep01 — финальная версия (24 механики, 8:15)

```
1 Ball Cloned Itself 2,000 Times… Then the Circle EXPLODED (24 Satisfying Simulations)

24 satisfying physics simulations, every one with its own rule. Coded from scratch.
Which one was your favorite? Comment the number 👇

0:00 01 — Every bounce CLONES the ball. Will they fill the circle?
0:20 02 — Every bounce ADDS a ball. Will they fill the circle?
0:40 03 — Every cut makes 2. Will they fill the circle?
1:00 04 — Every ball the LIGHTSABER cuts splits in 2.
1:20 05 — Every bounce adds a SIDE. Will it become a circle?
1:40 06 — Every round the ball goes FURTHER. Will it reach the core?
2:00 07 — Every time they meet, balls DOUBLE. Will they ALL hit the same point?
2:20 08 — Every bounce, the spinning walls CLOSE IN.
2:40 09 — The ball GROWS every time it eats an orb.
3:00 10 — Every ball the PRESS crushes becomes 3.
3:20 11 — Will the ball ESCAPE all 16 rings?
3:40 12 — Every bounce ties a LINE. Can you name the song?
4:00 13 — Every ball the blades CRUSH splits in 3.
4:20 14 — Every brick it BREAKS becomes a new ball.
4:40 15 — Every bounce SPLITS the ball in two. How many pieces?
5:00 16 — Every hit BREAKS the wall. Which color escapes first?
5:20 17 — The circle has a GAP. Every bounce adds a ball. Can they escape?
5:40 18 — Every ball that crosses the LINE doubles.
6:00 19 — Every bounce draws a LINE. What will it draw?
6:20 20 — Can 1 ball CLEAR the circle?
6:40 21 — Gravity ROTATES. Every hard bounce adds a ball. Will it fill up?
7:00 22 — Every collision makes the cannon FIRE again.
7:20 23 — Every bounce, the snake GROWS.
7:40 24 — Same size balls MERGE. Can they become ONE?
8:00 end

Sound effects: freesound.org (CC0); "dun dun dun" by freesound #146434 (CC BY 4.0).

#satisfying #simulation #physics #asmr
```
