# Mochiverse Sims — упаковка канала и роликов

## Канал
- **Название:** Mochiverse Sims · **хэндл:** @MochiverseSims (проверено поиском YouTube 14.12.2026 — свободно; всё со словом «bounce» занято)
- **Слоган:** every bounce has a rule
- **Аватар / баннер:** `out/sims/branding_neon/avatar.png`, `banner.png` (безопасная зона — `banner_safezone.jpg`)
- **Описание канала** (25.12.2026 на самом канале поле пустое; этот текст заменяет прежний, где были песни и «каждую неделю»):
  > Satisfying physics simulations, each with its own rule: balls that split, multiply, grow, escape and overflow.
  > Every scene is coded from scratch, with its own drawings and its own sound.
  > Tell me in the comments which rule you want next. 🎧 Best with headphones.
- **Ключевые слова канала:** satisfying simulation, bouncing ball, physics simulation, satisfying balls, asmr simulation, ball escape, every bounce

## Перед отправкой любого ролика — всегда (приказы пользователя 23–25.12.2026)
1. **Каждый шарик звучит.** Любой разрезанный, раздавленный, съеденный или разделившийся шарик — свой хлопок, без прореживания, даже если выходит звуковая каша.
   Рождения пишет `s2d02_events.py` (`bt, bx, by`), звук кладёт `each()` в `s2d02_sound.py`; барьер не пропустит дорожку, где хлопков меньше, чем рождений.
   В s2d03 после жалобы «не чистые хлопки» в толпе звучат только отдельные чистые хлопки (`s3_voice.py`), пользователю сказано.
2. **Картинка не подлагивает.** 60 к/с, шары рисуются в дробных точках (`subpx.blit`), толпа — без дрожи (`subpx.calm`), вспышек на весь экран нет (`subpx.flash` — только у места удара).
   Проверка движения всего файла: `python3 motion_check.py ролик.mp4` — вспышек в кадр-два и замерших кадров должно быть 0. Стоп-кадры такое не ловят.
3. **Нормальный размер без потери качества.** `shrink.py` сжимает и сам сверяет с исходником (VMAF ≥ 95); для Shorts это делает `shorts.py mux`.
4. Как и раньше: `python3 scripts/viral_learner.py selfcheck <mp4>` из корня репозитория, посмотреть лист кадров.
5. **Правило №1 (приказ пользователя 24.12.2026, для этой сессии): «максимально разнообразный звук в каждой разнообразной механике».** Сами механики не повторяются; у каждой свой набор звуков, голос одной сцены в другой не звучит; внутри сцены удар, деление, рост и развязка звучат по-разному.
   Голоса «Зубастого» лежат в `s4_voice.py` по сценам; сторож `python3 s4_sound.py twins` не пропустит общий голос и слишком похожие сцены. «Ножницы» ещё на старом звуке — переделать перед их роликом.
6. **Никаких метаданных ни в чём (приказ пользователя 25.12.2026: «метаданные у всего убирай»).** Видео чистят сами `shrink.py` и `s4_join.py make`: если что-то осталось, сборка останавливается.
   Обложку и любой другой файл перед отправкой проверить: `python3 clean_meta.py --check файл …`. Почистить готовое: `python3 clean_meta.py было.mp4 стало.mp4` (или `.jpg`, `.png`) — картинка и звук не меняются.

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

## s2d04: 23–25 механик по одной (приказы пользователя 24.12.2026)
«Делай по одной механике и показывай мне и говори откуда взял.» «Ножницы» — отдельный ролик, потом.

**Новый приказ, 24.12 вечером, главнее всего ниже:** «Дальше делаем БЕЗ Зубастого и без сюжета (без живота, языка и отрыжки)… чистые механики почти как в примерах. Правило и темп берём из примеров, а визуал, цвета, надписи и звук делаем свои, чтобы не было тупой копии… темп 18–23 сек не растягивай. Чтобы выйти на 8+ минут, просто сделаем больше механик (около 23–25)». И следом: «делай сразу все по моим правилам ниче не бери из своей головы».
- С №3 героя и сюжета нет. Из примера — правило, темп и физика (снять с кадров). Свои — цвета, надпись, счётчик, звук.
- Звук №2 утверждён, не трогать.

- **№1 — наша, с обложки. Дальше №k берётся с k-го места одного из трёх примеров**, примеры чередуются (целиком чужой ролик не повторять), и в каждой есть своё. Показал — остановился и ждёшь ответа.
- **18–23 секунды**, все разной длины и разного смысла; механики из s2d03 не повторять. 8 минут набираем числом механик: 25 сцен по ≈20 с — 8:20, 23 сцены по 21 с — 8:03.
- **Стык** — быстрое красивое превращение (`s4_join.py`), без пауз и чёрного экрана. Счётчик средний: `B.MID` (цифры 72 точки; у «крокодила» 117, у «меча» 24).

**Что на каком месте у примеров (в скобках секунды):**

| № | «Крокодил» `Eg990emfefc` | «Лазерный меч» `50qIQSMSgnk` | «Цветок из Марио» `R8zJs5A8s4Y` |
|---|---|---|---|
| 1 | крокодил ×3 (22) | лазерный меч ×2 (40) | катана ×2 (24) |
| 2 | удар добавляет кольцо (20) | растёт, съедая шарики (23) | удар растит шар, след колец (31) |
| 3 | мечи режут ×2 (21) | у каждого своя гравитация (24) | два клина давят, переполнение (35) |
| 4 | заполнил — разделился на 4 (39) | лопасти ×3 (28) | шар мельче, стенка толще (29) |
| 5 | каждый быстрее, встретятся ли (33) | шестерня растёт, пока влезает (32) | пресс ×3 (30) |
| 6 | клетки делятся (21) | ковш ×4 (33) | змея (31) |
| 7 | красные едят зелёных (35) | очистить круг (19) | очистить круг (33) |
| 8 | эллипс, все в одну точку (19) | кольцо всё меньше (28) | сбежал треугольник — вернулись 3 (35) |
| 9 | коснулся — разбудил (19) | клетка (27) | удар добавляет сторону (32) |
| 10 | растёт, очистит ли круг (19) | каждый круг дальше (30) | эллипс (33) |
| 11 | сбежал один — вернулись 3 (36) | эллипс (28) | клетки (33) |
| 12 | растут, пока не коснутся (28) | клетки (22) | квадрат заполнился и разделился (32) |
| 13 | одинаковые сливаются, 1 024 → 1 (18) | арбуз (60, запрещён) | круги растут до касания (36) |
| 14 | куда упадут 1 650 (29) | кольца заполняются (25) | мухоловка ×3 (36) |
| 15 | стенка растёт, ловушка (35) | квадраты делятся (28) | слияние 512 → 1 (33) |
| 16 | съедает все звёзды (20) | змея растёт (25) | — |
| 17 | один шар, 16 отражений (28) | пушка стреляет снова (28) | — |
| 18 | что они строят (27) | — | — |

**Черновик порядка** (выбирает пользователь, по одной): 1 пасть · 2 меч-2 · 3 цветок-3 · 4 меч-4 или цветок-4 · 5 меч-5 · 6 цветок-6 или меч-6 · 7 меч-7 · 8 крокодил-8 или меч-8 · 9 крокодил-9 · 10 меч-10 · 11 меч-11 · 12, 13 — из запасного `u6MChROLaZk` (косилка 25 с, гидроподъёмник 39 с), на этих местах у трёх примеров повторы s2d03 · 14 меч-14 · 15 крокодил-15 · 16 меч-16 · 17 крокодил-17 или меч-17 · 18 свой финал.

**Сделано:**
- №1 «Every bite doubles them» (`s4_maw.py`) — наша, с обложки; 19,1 с. Приказ 24.12: «на 0:10–0:15 убери резкое шипение при укусах на большом числе шаров — сделай мягче». Причина: сотни звонких тресков разом сливались в шум выше 3 кГц. Теперь с 5-го укуса большинство шаров хрустит мягко (`Q.crumb`): выше 3 кГц стало тише на ≈13 дБ (доля 12–18 % → 0,5–0,8 %), свой хруст у каждого шара остался.
- №2 «It eats only smaller numbers» (`s4_eat.py`) — «Лазерный меч», 2-я механика, 0:40–1:03, 23 с. Своё: числа на шарах, герой — детёныш Зубастого, прибавляет ровно съеденное, в конце босс 999; 18,1 с. Показана пользователю 24.12.2026 файлами `zubastyj_02_eat_v1.mp4` и `zubastyj_01-02_v2.mp4` (обе вместе, со стыком). Поиском похожего крупного ролика не нашлось (в выдаче до 930 просмотров; это не доказывает, что их нет). Звук утверждён пользователем: «в №2 норм, оставляй».
- №3 «Crush one, get two» (`s4_wedge.py`) — «Цветок из Марио», 3-я механика, 0:55–1:30 (там 35 с). Чистая: круг, клин, шары. 18,2 с, круг лопается на 705. С кадров примера: ход клина 87,7°/с, на упоре стоит 0,29 с, тяжесть, отскоки, места и скорость новых шаров, прирост ≈40 за взмах. Своё: красный клин и белые плитки, надпись, звук (на каждый раздавленный шар «пок» и два пузырька вверх, на упоре фарфоровый «тик-так»). Лист сравнения: `python3 s4_wedge.py ref <видео примера>`. Оценка пользователя: «даааа кайфовый звук кста».
- №4 «Every crush makes 3» (`s4_blades.py`) — «Лазерный меч», 4-я механика, 1:27–1:55 (там 28 с). Два винта по три лопасти крутятся навстречу и смыкаются от кончиков к оси, раздавленный шар — три новых. 20,8 с; 1 → 3 → 9 → 27 → 75 → 181 → 475, на 679 лопасти встают. С кадров примера: форма лопасти (кончик впереди корня на 20°), 18°/с, смыкание каждые 3,33 с, полёт без тяжести 453 точки/с с отскоком без потерь, конец — теснота (у них 571); у нас всё то же, но в 1,2 раза быстрее, поэтому 20,8 с вместо 28. Своё: бирюзовые серпы с белой кромкой, надпись, чистое утроение в начале (у них 1, 3, 5, 9, 19), на 17-й секунде лопасти надрываются, но проходят, звук — мягкая механическая клавиатура (раздавил — пробел и три клавиши вверх, конец — храповик и «дум»). Запуск найден `search` (ступенями, ≈140 с).
- №5–№24 сделаны 25.12.2026 подряд: правило, источник с секундами, длина и материал звука — в таблице `S2D04_PLAN.md`, лист сравнения каждой сцены — `out/refcheck/s4_NN_sheet.jpg`.
- **Стыки** (`s4_seams.py`): у каждой пары свой переход 0,3–0,4 с по смыслу кадра (лопасти сметают шары, шестерня сжимается в голову змеи, круг переворачивается монетой, косилка уезжает вверх, слизь расступается, зелёное сукно поднимается, как вода). Большие части уходящей сцены (поршень, планки) уезжают сами, обломки тают; ничего не пропадает рывком.
- **Сборка по кускам:** `python3 s4_join.py make имя.mp4`. На каждую сцену свой сжатый кусок, поэтому правка одной сцены не пересобирает остальные.
- **Похожесть звука** (`python3 s4_sound.py twins`, порог 5,4 дБ): №1–№3 5,9, №2–№3 5,5, №4 от остальных 6,6–10,0, №1–№2 **4,5 — ниже порога** (для всех 24 сцен: соседи не ближе 5,5, любые две — 3,5). До смягчения №1 было 5,9: шипение и давало разницу. Общих голосов у сцен нет; №2 утверждён, шипение возвращать нельзя, поэтому оставлено.

## Звук: лучшие против слабых (замер 24.12.2026)
Один и тот же скрипт, 10 сильных роликов ниши (от 16 тыс. до 5,14 млн) против 9 слабых (4 – 4,6 тыс.; два из них — того же канала, что и «Крокодил») и наши три.

| Медиана | Сильные | Слабые | Наши до переделки |
|---|---|---|---|
| насколько сцены не похожи друг на друга, дБ | **10,2** | 4,2 | 9,5 |
| самая похожая соседка, дБ | **5,4** | 2,3 | 5,5 |
| размах громкости (LRA) | **8,7** (лучшие 15,9 и 10,8) | 7,0 | 4,4 |
| середина звука, Гц | 608 (лучшие 398 и 420) | 641 | **1244** |
| между ударами | у двух лучших полная тишина (−105 дБ) | — | шорох −30…−53 дБ |
| звуков в секунду | 8,0 | 6,9 | 11,7 |

- **Сильных от слабых отличает разнообразие сцен и нарастание громкости.** Высота и громкость почти одинаковы, все −14…−16 LUFS. Просмотры при этом больше зависят от обложки и канала, чем от звука.
- **Нас от лучших отличало:** звук вдвое-втрое выше, ровная громкость, не было тишины.
- **Формат:** сухо, тишина между звуками, удар низкий и мягкий (основное 120–480 Гц), к концу громче, толпа — каждый настоящий удар тихой деревянной дробью. Верх (выше 3 кГц) 2–8 %: у лучших бывает 0, но на такое пользователь говорил «глухо».
- Барьер — `look()` в `s4_sound.py`, похожесть сцен — `twins`. На слух я проверить не могу, только по числам и спектрограммам.

## Просмотры: что в нише обычно (замер 25.12.2026, `python3 niche.py`)
Повод — «все перестали расти просмотры» через 2,5 часа после выхода «Монстра» (218 → 238 → 248, дальше десять минут без прироста).
- **Старт у «Монстра» не слабый.** 248 за 2,5 часа. В тот же день у Dopamine Sims 112 за 3,7 часа, у Tranquil Tech 52 за 1,2 часа, а у обоих есть ролики за 100 тыс.
- **Через 9 часов: 1 149 просмотров, 10 лайков** — уже больше лучшего нашего длинного (947 за 9 дней). После замедления на 2,5 часа рост вернулся, ≈140 в час. В тот же день: Dopamine Sims 473 за 10,3 часа, Tranquil Tech 2 996 за 7,8 часа.
- **Studio «Монстра» через 9,5 часа (скрины пользователя):** 1 940 просмотров, из них 751 за последний час; 11,5 тыс. показов, CTR 10,7 %; 81 час просмотра, то есть ≈2:30 в среднем (31 %). Главная страница ≈1 000, «Следующее» 832.
  У «Mochi Therapy» было столько же показов (11,1 тыс.), но за 42 часа и с CTR 3,8 %. Кликают почти втрое чаще, досматривают так же: разница в обложке с названием. Что из двух сильнее, по этим цифрам не разделить. Следующим роликам — тот же формат обложки и названия.
- **Через 13,5 часа: 12 тыс. просмотров, 96 лайков.** За последние четыре часа ≈10 тыс. На канале 77 подписчиков, вечером 24.12 было 29.
- **Взлетает не каждый.** Пять похожих каналов (Infinite Simulations, Satisfying Physics, 2D Satisfy, Dopamine Sims, tooba): выше 50 тыс. ушли 8 длинных из 52, остальные чаще всего 200–1 500.
  По 15 каналам: 132 длинных старше суток, медиана 2 300, меньше 500 — 24, больше 20 тыс. — 32. Выборка сдвинута к удачным: это каналы, рядом с которыми YouTube показывает наши.
- **Взлёт бывает через дни.** 2D Physics «1kg To 1,000kg»: 542 через 18 часов, 166 тыс. через 8 дней, 187 тыс. через 11. У «31 Most Satisfying…» 3,6 тыс. через 5 дней, теперь 169 тыс.
- **Обложка у взлетевших та же, что у «Монстра»:** «1 BALL → N BALLS», две половины, чёрный фон, тонкий белый круг, один понятный предмет. Но этот же формат часто даёт и 200–500.
  Повтор предмета на том же канале не сработал: у Infinite Simulations световой меч 149 тыс., следующие два — 555 и 789.
- **Час выхода почти не влияет:** медиана к обычному результату канала около 1 в любое время (00–03 UTC 1,56, но там всего 16 роликов).
- **Откуда наши просмотры:** почти все из «похожих видео», с главной почти ничего. Там, где страна известна, 65 % — США.
- **Вывод:** по одному ролику судить нельзя, важнее число попыток. Мой совет по порядку: «Монстр» → «Дракон» → «Акула» v3 (пасть похожа на «Монстра», подряд не ставить), по одному длинному в день.
- Показов и CTR мне не видно, их присылает пользователь скрином из Studio. Для сравнения: у лучшего нашего длинного кликали 3,8 %, средний просмотр 2:39.

## Канал целиком: что в нём разное, а что одинаковое (25.12.2026)
20 открытых роликов, ≈40 тыс. просмотров. Смотреть надо весь список сразу: так его видит человек, который открыл канал впервые.
- **Длинные симуляции разные.** В каждом 15–24 правила, картинка от ролика к ролику меняется. Повторы были в первых четырёх: катана ×2 в трёх, пресс ×3 и «удар добавляет сторону» во всех четырёх. У «Монстра», «Акулы» и «Дракона» одна раскладка: шрифт, подпись слева, круг.
- **12 старых Shorts (06–13.12) не про симуляции.** Из них 10 собраны по одному шаблону: те же цветные человечки, та же гонка по дорожкам. Это 56 % просмотров канала, но новых просмотров они почти не получают.
- **В начале «Mochi Therapy» чужое:** с 1-й по 7-ю секунду кадр с Вейдером и клип с людьми. Если обрезать в редакторе Studio, ролик всё равно длиннее 8:00.
- **Описание канала пустое.** Готовый текст выше, в разделе «Канал».
- **Дальше:** после «Дракона» и «Акулы» новая раскладка экрана и новая формула названия, «… your brain» стоит уже в трёх длинных.

## Числа на обложках: что проверено (25.12.2026)
Вопрос пользователя: почему залетают обложки с числами вроде 7,037 и правда ли это. 108 обложек вида «мало → много», хиты и слабые тех же каналов.
- **Некруглое число — привычка всей ниши, а не причина успеха.** От 4 тыс. просмотров: некруглых 49 из 61 (80 %), меньше 4 тыс.: 33 из 47 (70 %), от 100 тыс.: 16 из 22 (73 %). Внутри одного канала то же: у tooba два хита с круглыми 6,600 и 8,000, у Benny «1.2 TRILLION».
- **Откуда берутся такие числа:** шарики режет или ест настоящая физика, часть промахивается, и ровной степени не выходит.
- **Правда ли это (сверено по кадрам):** «Цветок» 7,037 — счётчик встаёт ровно на 7,037; «Крокодил» 6,600 — ровно 6,600; «Лазерный меч» 3,084 — счётчик уходит за 9,000, обложка занижает втрое. Остальные не проверены: в раскадровках счётчик не читается.
- **Числа копируют:** 7,037 стоит и у «Цветка» (5,1 млн), и на лазерном мече Tranquil Tech (191 тыс.); 3,084 — у «Лазерного меча» (2,3 млн) и у лопастей Tranquil Tech (5,8 тыс.); 4,111 — у двух прессов (269 тыс. и 3,4 тыс.). Одно и то же число то залетает, то нет.
- **Для нас:** число брать со счётчика первой сцены, как велел пользователь. Силы тратить на предмет обложки, а не на подбор цифры.

## Два ролика в работе: «Зубастый» (s2d04) и «Ножницы» (s2d05)
Приказ пользователя 24.12.2026: «зубастый бро и ножницы два видео делаем» (выбраны эскизы 3 и 4).
- **Первые сцены готовы** (`s4_maw.py`, `s4_shears.py`, звук `s4_sound.py`): «Зубастый» — 1 → 8 192, зубы вылетают, пасть лопается (свежая версия — в разделе выше); `out/s2d05/nozhnitsy_scene1_v1.mp4` — 1 → 16 384, ножницы перекусывают сам круг, шары рушатся.
- **Обложки** `out/s2d04/cover_v1.jpg`, `out/s2d05/cover_v1.jpg` собирает `s4_cover.py` прямо из кадров сцены: число шаров на обложке равно числу в сцене, иначе сборка падает.
- **Остальные сцены «Ножниц»** — доска эскизов `board.py` → `out/next/board_shears.jpg` (номера 2–10). Доска «Зубастого» отменена новым приказом: механики берутся с мест примеров (раздел выше).
- Проверено поиском 24.12.2026: спираль домино уже есть у маленького канала Calm Simulations («1,100 Dominoes in a Spiral», 226 просмотров за день), лабиринт, который заполняют шары, — у clippomat (2,6 тыс. за 2 дня). По остальным запросам похожих сцен в выдаче не нашлось; это не доказывает, что их нет.
- Змея tooba (`9rIpGvxLe84`): 22,7 тыс. за 16 ч.

## Лонг s2d06 «Дракон» — `out/s2d06/s2d06_full_v1.mp4` (8:02, 25 сцен, без музыки, без метаданных)
Собран 25.12.2026 по приказам «начиный делать какой-то новый роллик который отличается от этих двух первым персонажем», «но не ножницы», «продолжай». Откуда какая сцена — `S2D06_PLAN.md`. Кусок `s2d06_scene01_v1.mp4` не выкладывать.

**Название:** `This DRAGON Turns 1 Ball Into 9,161… 25 Satisfying Simulations`
Запасные: `The DRAGON That Bites Its Own Tail… 25 Satisfying Simulations` · `I Fed 1 Ball to a DRAGON… 25 Satisfying Simulations`

**Обложка:** `out/s2d06/s2d06_cover_dragon_v1.jpg` (9,161 — ровно столько на счётчике в сцене №1). **Конечная заставка:** последние 10 секунд, 7:52–8:02, одна рамка внизу по центру, подписка слева вверху (справа ломается ветка и улетают дракончики — не закрывать).
**Теги:** `satisfying simulation, satisfying, oddly satisfying, physics simulation, ball simulation, dragon, satisfying video, simulation, bouncing balls, marble simulation, marble race, asmr, relaxing, no music, 2d simulation, satisfying compilation`
**Закреплённый комментарий:** `3:03 👀 Pause it and it's gone. What was the last one running? Write your guess!` · категория «Развлечения», язык английский, «не для детей».

**Описание:**
```
25 satisfying simulations. One rule each, and you can read it right on the screen.
A dragon eats 1 ball and 3 come out, until it bites its own tail. One needle breaks every gem, 1 steel ball meets 13 glass jars, 10 flags race down the ramps. And at the end, baby dragons land on one branch. How many can it hold?

Which one could you watch forever? Write its number in the comments!

No background music, only the sounds of what you see. 🎧 Headphones recommended.

0:00 It Eats 1, 3 Come Out
0:18 1 Penguin Falls In, 2 Jump Out
0:36 Every Bounce Becomes Glass
0:54 Too Big to Fit? Split in Two
1:13 Two Black Holes, One Ring
1:31 One Needle Breaks Every Gem
1:50 Every Gear Is 10x Slower
2:08 3 Colors, Picky Doors
2:25 Enter 1, Exit 2
2:42 Every Basket Adds 2 Balls
3:03 Pause It and It's Gone
3:21 13 Glass Jars vs 1 Steel Ball
3:40 All Mixed Up, Now Rewind
4:00 How Long Is This Dragon?
4:19 1 Cell Splits in Two
4:38 2 Blocks That Count Pi
4:57 One Angle Builds Every Sunflower
5:17 Can They Stop the Spiked Ball?
5:34 12 Numbers: Last One Inside Loses
5:54 3 Hits and It Pops Into 4
6:13 100 Pendulums, 0.0001° Apart
6:35 10 Flags, One Race
6:56 4 Colors Fight for Land
7:17 1 Frozen Drop: What Grows?
7:39 How Many Baby Dragons Can It Hold?

Everything here is an original physics simulation, coded from scratch.

#satisfying #simulation #asmr
```

## Лонг s2d04 — `out/s2d04/s2d04_full_v2.mp4` (8:04, 24 сцены, без музыки; v2 = v1 без метаданных, картинка и звук те же)
**Выложен 25.12.2026 в 10:15 UTC:** https://youtu.be/gDzGNryKCQE (название пользователя: «24 Satisfying simulations will EAT your brain»). Файл уже не заменить, менять можно только обложку и текст. Старт: 220 просмотров за полтора часа; у прошлых длинных в первый день было 96, 185, 282 и 332. График удержания появится через 2–3 дня: разобрать по сценам (`retention.py`).
Собран 25.12.2026 по приказу «делай полное вилео клодик». Откуда какая сцена — `S2D04_PLAN.md`. Старые куски (`s2d04_01-04_v4.mp4`, `s2d04_01-03_v3.mp4`, `zubastyj_*.mp4`) не выкладывать.

**Название:** `24 Satisfying Simulations That Will EAT Your Brain`
Запасные: `This Monster Turns 1 Ball Into 8,192 (24 Satisfying Simulations)` · `Every Bite Doubles the Balls… Until It BURSTS (24 Satisfying Simulations)`

**Обложка:** `out/s2d04/s2d04_cover_v2.jpg` (7,370 по приказу 25.12.2026, ровно столько шаров и нарисовано; в сцене №1 счётчик доходит до 8 192). **Конечная заставка:** 7:45–8:04, справа крутится последняя сцена.

**Описание:**
```
24 satisfying simulations. One rule each, and you can read it right on the screen.
A monster mouth doubles the balls with every bite: 1, 2, 4… 8,192. A snake grows until it fills the whole circle. 1,000 dominoes fall, each one bigger than the last. And at the end, a ping-pong cannon that fires every time two balls touch.

Which one could you watch forever? Write its number in the comments!

No background music, only the sounds of the balls. 🎧 Headphones recommended.

0:00 Every Bite Doubles Them
0:19 It Eats Only Smaller Numbers
0:37 Crush One, Get Two
0:55 Every Crush Makes 3
1:15 The Gear Grows Until It Fits
1:37 The Snake Fills the Whole Circle
1:56 One Ball Pops the Whole Snake
2:15 Every Hit Shrinks the Ring
2:35 One Touch Wakes Them Up
2:54 Every Round It Gets Faster
3:15 4,096 Balls Meet at One Point
3:34 The Mower Grows With Every Bag
3:53 Will the Tank Burst?
4:13 Growing Balls Lock Into a Core
4:35 The Wall Eats the Ball
4:56 One Ball vs 5,000 Stars
5:15 One Ball, 16 Mirrors
5:36 One Spark, 700 Balls
5:55 1,000 Dominoes, Each One Bigger
6:17 Cut in Half 12 Times
6:38 25 Broken Tiles = a New Ball
7:00 Squash One Ball, Get Four
7:20 One Gap in Every Ring
7:42 The Cannon That Never Stops

Everything here is an original physics simulation, coded from scratch.

#satisfying #simulation #asmr
```

## Лонг s2d03 «Акула» — `out/s2d03/s2d03_full_v3.mp4` (8:15, 18 сцен, без музыки, без метаданных; v3 = v2, но первая сцена заканчивается на 6,800, как на обложке; сцены 2–18 не пересжимались)
**Название** (отдано пользователю 25.12.2026): `I Fed 1 Ball to a SHARK… 18 Satisfying Simulations`
Запасные: `This SHARK Doubles Every Ball It Eats 🦈 18 Satisfying Simulations` · `1 Ball vs SHARK… 18 Oddly Satisfying Simulations`
Приказ «сделай» 25.12.2026: счётчик первой сцены теперь останавливается ровно на 6,800 (было 8,192). Файлы v1 и v2 устарели. На канал 25.12 загружена закрытой старая версия: её заменить на v3 до публикации, обложка и описание те же.

**Обложка:** `out/s2d03/cover_shark_v3.jpg` (6,800, ровно столько шаров и нарисовано). **Конечная заставка:** 8:00–8:15, рамки под два видео и подписку.
**Теги:** `satisfying simulation, satisfying, oddly satisfying, physics simulation, ball simulation, shark, satisfying video, simulation, bouncing balls, marble simulation, asmr, relaxing, no music, lightsaber, 2d simulation, satisfying compilation`
**Закреплённый комментарий:** `7:27 👀 What did the balls make? Write your guess before the end!` · категория «Развлечения», язык английский, «не для детей».

**Описание:**
```
18 satisfying simulations, and each one follows a single rule you can read on the screen.
Every ball the shark eats comes out as 2. Lightsabers cut every ball in half. A 1,500° ball melts its way through ice, chocolate, wax, wood and aluminium.
And at the end thousands of balls build a picture. What did they make? Tell me in the comments!

No background music, only the sounds of the balls. 🎧 Headphones recommended.

0:00 Shark Jaws: Every Bite Doubles
0:20 Every Hit Adds a Ring
0:40 Lightsabers Cut Every Ball
1:03 A Full Square Splits Into 4
1:28 Will They Line Up Again?
2:03 Every Cell Divides
2:26 Red vs Green vs Blue: Who Wins?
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
7:27 What Are the Balls Making?

Everything here is an original physics simulation, coded from scratch.

#satisfying #simulation #asmr
```
**Сборка:** `s3_a/b/c/d.py <k> sim|render` → `s3_voice.py all` → `s3_join.py` → `shrink.py`. Замена только первой сцены: `s3_shark.py sim`, `render` → `s3_sound.py 1 glass` → `s3_join.py` → `s3_swap.py s2d03_full_v2.mp4 s2d03_full_v3.mp4` (данные версии с 8,192 — `out/s2d03/v2_8192/`).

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
