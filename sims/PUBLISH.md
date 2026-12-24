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
   В s2d03 после жалобы «не чистые хлопки» в толпе звучат только отдельные чистые хлопки (`s3_voice.py`), пользователю сказано.
2. **Картинка не подлагивает.** 60 к/с, шары рисуются в дробных точках (`subpx.blit`), толпа — без дрожи (`subpx.calm`), вспышек на весь экран нет (`subpx.flash` — только у места удара).
   Проверка движения всего файла: `python3 motion_check.py ролик.mp4` — вспышек в кадр-два и замерших кадров должно быть 0. Стоп-кадры такое не ловят.
3. **Нормальный размер без потери качества.** `shrink.py` сжимает и сам сверяет с исходником (VMAF ≥ 95); для Shorts это делает `shorts.py mux`.
4. Как и раньше: `python3 scripts/viral_learner.py selfcheck <mp4>` из корня репозитория, посмотреть лист кадров.
5. **Правило №1 (приказ пользователя 24.12.2026, для этой сессии): «максимально разнообразный звук в каждой разнообразной механике».** Сами механики не повторяются; у каждой свой набор звуков, голос одной сцены в другой не звучит; внутри сцены удар, деление, рост и развязка звучат по-разному.
   Сейчас нарушено: в `s4_sound.py` хлопок деления у «Зубастого» и у «Ножниц» стоит на одной основе (`ball` из `s3_sound.py`), и удары тоже частично на ней.

## Следующий длинный ролик — темп (приказ пользователя 23.12.2026)
«Убери титры-паузы между сценами (делай мгновенный стык) и ставь самую зрелищную симуляцию самой первой, чтобы перебить динамику конкурентов.»
1. **s2d03 v1 заморожен**: не править, не пересобирать, не заменять, пока нет графика удержания. Потом сопоставить провалы со сценами (начала сцен — в разделе s2d03 ниже).
2. **Мгновенный стык**: ни затемнения, ни чёрного кадра, ни титра; надпись с правилом появляется вместе с действием. В `s3_join.py` стоят затемнения `IN, UT = .22, .30` — в новой сборке их быть не должно.
   Образец: в `R8zJs5A8s4Y` самый пересматриваемый момент после начала (тепло 0,87 на 5:43–5:47, вокруг 0,10–0,19) — это стык: круг, забитый клетками, превращается в квадрат, с которого начинается следующая сцена. Стык делать превращением: конец одной сцены становится началом следующей.
3. **Сцена обрывается не позже 0,5 с после развязки, но не раньше, чем развязка показана целиком; следующая уже в движении** (первое событие не позже 0,3 с). Считать до сборки по данным сцен: (длина − `done`) + первое событие следующей. В v1 это 2,8 с на стык, всего 47,5 с из 495; у tooba столько же; у Neon 2D 29 чёрных титров, 52 с из 553.
4. **Первой — самая зрелищная сцена, дальше по силе.** Сцены и надписи свои, не из двух роликов-примеров («ну не, мы прям повторили видос бро»).
5. **Решает первая минута.** Удержание наших длинных роликов (YouTube, снято 23.12.2026):

| Ролик | 0:10 | 0:30 | 1:00 | 2:00 | 4:00 | половина ушла к | средний просмотр |
|---|---|---|---|---|---|---|---|
| s2d01 (рекорд, ≈714 просмотров в отчёте) | 90 % | 71 % | 50 % | 34 % | 23 % | 1:01 | 2:39 (27 %) |
| 24 механики, 8:16 (≈213) | 118 % (пересмотры) | 87 % | 40 % | 27 % | 17 % | 0:42 | 2:15 (23 %) |
| lz01, лазерная пила (≈96) | 83 % | 56 % | 41 % | 25 % | 8 % | 0:44 | 1:35 (16 %) |

   В s2d01 первые три сцены теряют 57–77 % зрителей в минуту, дальше 10–34 %. После стыков уходят быстрее (28 % в минуту), чем в глубине сцен (19 %), но разница на грани шума (9 ± 7).

6. **Что говорит ниша** (снято 23.12.2026; `R8zJs5A8s4Y` 5,14 млн просмотров за месяц, `OKZltUoI7eE` 1,68 млн, `u6MChROLaZk` 1,36 млн, `y0-jQw4F5VI` 115 тыс. за 4 дня):
   - Пересматривают развязку: почти все пики тепла стоят на 85–97 % длины сцены.
   - Главные жалобы под роликом на 5 млн: «32 balls making 63, my moment was ruined» (304 лайка) — счёт обязан быть ровно ×2; «Why does the simulation just quit before the really good part of overcrowding?» (270) — переполнение доводить до конца; «that isn't cleared» (57) — чистить до 100 %.
   - Самая горячая сцена в `OKZltUoI7eE` — самая простая: неоновое кольцо сжимается с каждым ударом (тепло 0,56–0,90 всю сцену).
   - Сцены: у ролика на 5 млн 15 штук по 32 с, у самого быстрорастущего 34 по 15 с.
   - Обложка у всех одна: экран пополам, «1 BALL» белым и «7,037 BALLS» жёлтым; у двух хитов в кадре пасть цветка-хищника. Обложка «Акулы» уже такая.
7. **Отклонено пользователем, не предлагать снова:** старые правила в новой раскраске (годовые кольца, попкорн, ночной город, планеты, мороз и т. д.), «Плотина», а также сценки со зверями и предметами: фугу с икотой, 1 000 мышеловок, кит и бассейн («не нрав»). Общее у того, что пользователь заказывал сам: простая геометрия на чёрном — круг, лезвия, пресс, пасть, куб.

**График читать самому, скриншот не нужен**: Windsor, коннектор `youtube`, поля `video, elapsed_video_time_ratio, audience_watch_ratio`, фильтр по id ролика; ответ сохранить в JSON и разложить по сценам: `python3 retention.py ответ.json <id> <длина> "0:00 0:20 …"`. У ролика, вышедшего в тот же день, графика ещё нет.

## Обложка сначала, первая сцена по ней (приказ пользователя 24.12.2026)
«Нужно взять обложки и по ним делать первую механику.» Порядок: обложка → пользователь выбирает номер → первая сцена ровно как на обложке. Число с обложки сцена обязана набрать.

**На чём держатся обложки** (снято 24.12.2026, просмотрено около 70 обложек ниши):

| Что на обложке | Ролики | Просмотры |
|---|---|---|
| Зубастая пасть в круге, шарики над ней | `R8zJs5A8s4Y`, `u6MChROLaZk`, `Eg990emfefc` | 5,14 млн за месяц · 1,36 млн за 2 месяца · 362 тыс. за 3 дня |
| Красный луч из центра, справа круг радугой | `50qIQSMSgnk`, `7-46xFzxrUA` | 2,27 млн за 2 недели · 0,55 млн за 10 дней |
| Змея по ободку круга | `9rIpGvxLe84` | 16,6 тыс. за 15 ч, первая за сегодня |
| Круг, залитый радугой, без предмета | «2.5 TRILLION» | ≈29 тыс. в день |
| Пила | «chaos saw» | 10–17 тыс. в день |

- Общее у всех: чёрный фон, экран пополам, слева пустой круг и «1 BALL» белым, справа полный круг и «N BALLS» жёлтым, плоский рисунок.
- Один канал, один месяц: обложка с пастью 5,14 млн, с прессом 0,27 млн.
- **Канал tooba** (880 подписчиков, 7 роликов): две обложки с зубастым зверем в круге дали 362 тыс. за 3 дня и 16,6 тыс. за 15 ч; пять других обложек — от 1,1 до 5,6 тыс. Название у обеих по одной формуле: «These Satisfying Simulations Will … Your Brain».
- **За сегодня** (24.12, 17:00 UTC): змея ≈1 100 просмотров в час, остальные ролики ниши не быстрее 210 в час.
- **Внутри `9rIpGvxLe84`**: 20 сцен по ≈24 с. В 14 из 20 надпись — вопрос («12 rings. 1 ball. Can it ESCAPE?»), одно слово красным, счётчик жёлтым: зритель ждёт ответа. Приём взять можно, сцены не копировать.

**Наши эскизы:** `python3 covers_next.py [ABCD]` → `out/next/cover_A.jpg` …: A капкан из световых мечей, B колесо мечей, C круглая пасть (круг и есть чудовище), D ножницы. Похожие ножницы («1 SNIP = ×2») уже есть у крошечного канала ViscoZen (4 просмотра); круглой пасти среди просмотренных обложек нет.
**Проверка эскиза:** поставить рядом с чужими обложками в размере ленты (ширина 236 px): сразу видно, читается ли предмет.

## Два ролика в работе: «Зубастый» (s2d04) и «Ножницы» (s2d05)
Приказ пользователя 24.12.2026: «зубастый бро и ножницы два видео делаем» (выбраны эскизы 3 и 4).
- **Первые сцены готовы** (`s4_maw.py`, `s4_shears.py`, звук `s4_sound.py`): `out/s2d04/zubastyj_scene1_v1.mp4` — 1 → 8 192, зубы вылетают, пасть лопается; `out/s2d05/nozhnitsy_scene1_v1.mp4` — 1 → 16 384, ножницы перекусывают сам круг, шары рушатся.
- **Обложки** `out/s2d04/cover_v1.jpg`, `out/s2d05/cover_v1.jpg` собирает `s4_cover.py` прямо из кадров сцены: число шаров на обложке равно числу в сцене, иначе сборка падает.
- **Остальные сцены** — доски эскизов `board.py` → `out/next/board_maw.jpg`, `board_shears.jpg` (по девять, номера 2–10). Сцену делать только после выбора пользователя и ровно по эскизу.
- Проверено поиском 24.12.2026: спираль домино уже есть у маленького канала Calm Simulations («1,100 Dominoes in a Spiral», 226 просмотров за день), лабиринт, который заполняют шары, — у clippomat (2,6 тыс. за 2 дня). По остальным запросам похожих сцен в выдаче не нашлось; это не доказывает, что их нет.
- Змея tooba (`9rIpGvxLe84`): 22,7 тыс. за 16 ч.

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
