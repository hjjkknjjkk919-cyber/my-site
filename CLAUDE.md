
# Правила экономии контекста и лимитов (от пользователя)
1. Не перечитывать весь проект: перед правкой читать только нужный файл и диапазон строк (grep / поиск по символам). Не перечитывать LESSONS.md, сценарий и конфиги, если они уже в контексте.
2. Никаких скриншотов ошибок: ошибки TypeScript / Remotion / Three.js чинить молча. Если нужна помощь пользователя — только сухим текстом: файл, строка, 3–5 строк лога.
3. Превью — один лёгкий коллаж: не генерировать картинки после каждого шага. Контрольный лист — один JPEG, качество ~75%, ширина до 1200px.
4. Жёсткий стоп перед рендером: финальный рендер и GitHub Actions не запускать без команды «ДА, ЗАПУСКАЙ ФИНАЛЬНЫЙ РЕНДЕР».
5. Правки — пакетом за минимум вызовов; ответы короткие (1–3 строки, без длинных отчётов).

# Схема работы «главный агент + Haiku» (экономия лимитов)
- Главная сессия: Opus, effort high (`.claude/settings.json`). Она думает: план, сценарий, архитектура, сложный SVG/риг, итоговые решения.
- Рутину отдаёт сабагентам на Haiku (`.claude/agents/`): `asset-runner` — озвучка/SFX/ffprobe; `render-qa` — превью-кадры, листы, selfcheck и проверка правил рига (отчёт текстом); `code-fixer` — точечные правки по точному заданию + tsc; `trend-scout` — тренды и комменты.
- Цикл проверки: главный правит → `render-qa` проверяет → главный решает. Картинки смотрит Haiku, в главный контекст попадает только текстовый отчёт.
- Автосжатие контекста на 40% (env `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE`); для больших задач — `/autocompact` повыше (~60%).
- Один ролик — одна сессия. Правки — пачкой.

# Проект: «Не открывай», серия 1 (9:16, 1080×1920, 01:00)
- Спецификация: `EP1_SPEC.md` (корень репо) — главный документ серии, сверяться с ним.
- Композиция Remotion: `DontOpen1` (`src/Root.tsx`).
- Код: `src/dontopen/DontOpen.tsx` (монтаж, звук, субтитры, плашки, зерно), `src/dontopen/Hall3D.tsx` (3D-квартира, кухня, подъезд, монстр, камера), `src/dontopen/Scenes2D.tsx` (телефон, спальня, глазок, «Локатор», руки POV).
- Звук: `public/audio/dontopen/` (Дима — Омин, мама — Маруся через фильтр двери, монстр — Гримбл + шёпот Норы, рассказчик — Михаил).
- Рендер: `.github/workflows/render-split.yml` (composition=DontOpen1, frames=1800) — только по команде «ДА, ЗАПУСКАЙ ФИНАЛЬНЫЙ РЕНДЕР».

# task-observer
(task-observer activation block — template of v3.12.0)
Before the first tool call of any session, the first turn after a
compaction included, and before writing or proposing a plan, invoke the
task-observer skill AND run its Session Start Protocol: loading alone
activates nothing, and a harness note not to re-execute earlier skills does
not cover this protocol. The first call is one batch: an `ls` of the
workspace path below, the skill load and its per-skill lookup. A host that
requires its plan call first puts it in that batch, the protocol as its
first item, revised after the scan. Every turn with a tool call counts,
however simple it looks. Report a step you did not run in one line before
the answer when the user can act on it; every skipped step is recorded in
session-starts.log, which the user can read. If the skill does not resolve,
tell the user in your first reply, never only in a log, naming the probe
(the skill listing, or the directory on disk); re-check the listing on
every later turn with a tool call and run the protocol the first time it
resolves. On disk but unlisted, or refused ("Unknown skill"): read its
SKILL.md directly and run the protocol; that is the activation, said once.

After each task, list this session's observation records and append, in the
same turn, a one-line summary of that listing to checkpoints.log (ids and
titles, or "none logged" plus one line per user correction and per
incident, each with why it is not an observation), never from memory. The
reply names what was logged, or says nothing was logged, in one line;
details are in checkpoints.log. It catches a skill that never ran.

The task-observer workspace for this project is:
  /home/user/my-site/.task-observer
Every path the skill uses derives from that root, never from the working
directory. A subagent dispatched by a session that runs this protocol does
not run it and does not write to the log; it reports its findings to its
caller.

The user's repositories live under:
  /home/user
Runs that cannot write here or get an approval answered write their output to:
  none
Findings about these skills also arrive through:
  none

# ПУБЛИКАЦИЯ (Windsor.ai, закреплено пользователем)
- **jjhjhjhjh018** (YouTube, Windsor account `159343`) — АНГЛИЙСКИЙ аккаунт: сюда ТОЛЬКО англ. версии роликов (`SURVIVAL2-EN` и др.). Ведётся со второго телефона с американским прокси. Русские ролики сюда не выкладывать никогда.
- Для jjhjhjhjh018: ВСЕ надписи в кадре на английском (`tr()` в `src/survival2/i18n.ts`, плашки/субтитры из `en_text.json`), вместо рублей — доллары и в надписях, и в названии/описании; название, описание и хэштеги — только на английском.
- **Реклама RubUp (только RU-ролики):** баннер `public/ads/rubup_banner.mp4` (1920×1008, хромакей `0x00fd00`, 6.1 с со звуком). Вставка — ТОЛЬКО `scripts/banner_break.sh in out T public/ads/rubup_banner.mp4`: размер **1080×650** (на всю ширину экрана), **ровно по центру экрана** (x=0, y=635), кадр под баннером замирает, приглушён и размыт, играет звук баннера. Размеры и позицию не менять. Точки — паузы между битами около 0:30 и 1:30. В EN-роликах рекламы нет.
- Перед загрузкой на любой аккаунт удалять метаданные: `scripts/prep_upload.sh <in.mp4> <out.mp4>` (без тегов, encoder, дат, глав; ≤ 50 МБ).
- Русские версии — на русские аккаунты (YouTube `hjjkknjjkk919`, TikTok `storytellingcartoons`).
- Всё выкладывать **сразу публично** (`privacy_status: "public"`), про приватность не спрашивать. Готовый ролик выкладывается на аккаунт своего языка по этим правилам. Windsor берёт видео по публичной прямой ссылке (YouTube ≤ 100 МБ; TikTok — только с доменов, одобренных для приложения Windsor).

# Железные правила рендера 2.5D-персонажей (для ВСЕХ проектов и серий без исключения)
1. **Иерархия костей (`<g>`):** любая конечность (`torso → neck → head`, `shoulder → forearm → hand`) строится только вложенными `<g>` с `transformOrigin` ровно в координатах сустава и нахлёстом 6px (`strokeLinecap="round"`). Запрещено анимировать кисти или голову отдельными `x/y` координатами.
2. **Углы локтей:** рука сгибается только вперёд/вверх (0°..115°). Обратный вывих локтя назад запрещён.
3. **Глаза внутри `<clipPath>`:** белки, зрачки и прямые веки (`-_-`) лежат внутри `<g>` головы и обрезаются по контуру белка через `<clipPath>`.
4. **Сэндвич-хват предметов (Z-index):** предмет в руке (кружка, телефон, перфоратор, уровень) рендерится строго МЕЖДУ слоем ладони (сзади) и слоем фаланг (спереди). Пальцы — единый `<path>` внутри `<g>` кисти, никаких оторванных палок.
5. **Без цензуры и звёздочек (`*`):** в субтитрах и озвучке мат пишется открыто, без `beep` и без замены букв на `*`.
6. **Ноги у персонажа обязательно:** ноги всегда есть и всегда целые — не сломанные, не вывихнутые, колени не выгибаются назад и не выворачиваются на 180°.
7. **Монстрам когти не добавлять:** пальцы у монстров длинные/тонкие, но без когтей.
8. **Пальцы не путаются:** каждый палец растёт из своей костяшки на краю ладони, веером наружу, без пересечений и слипания (зазор > толщины обводки); большой палец — сбоку ладони, не поперёк остальных; основания пальцев спрятаны под ладонью (нахлёст 6px). Касается и монстров, и людей.

# ПАМЯТЬ ОТ ПОЛЬЗОВАТЕЛЯ: КАК ДЕЛАЕМ ДИМУ И МОНСТРОВ (ВСЕГДА, ВО ВСЕХ ПРОЕКТАХ БЕЗ ИСКЛЮЧЕНИЯ!)
- **ГЛАВНЫЙ ПЕРСОНАЖ ВСЕХ АНИМАЦИЙ БЕЗ ИСКЛЮЧЕНИЯ — маленький Дима из «Электрички»:** лицо `DimaFace` (`src/train/GostOld.tsx`, пропсы `fear/eyes/look/mouth/sweat/tears/tremble`) + тело `Sleeper` (`src/train/Wake.tsx`: куртка `#3b4d63`/`#2a384a`, голова `translate(540 880) scale(0.62) translate(-540 -900)`). Переносим в любую новую сцену как есть, без перерисовки; `Face2` из `Dima2.tsx` — НЕ он. Эталон в кровати: `DimaBed` в `src/compositions/Sleep/Overlays.tsx` (бегают глаза `look`, сужаются зрачки `fear`, стучит сердце).
- **Рофельного монстра (Нюанс и др.) делаем так же:** берём существующий риг монстра и улучшаем графику, а не рисуем нового.
- **Картинка в хоррорах:** болотная, зернистая, с элементами VHS-хоррора; свет рассеянный (не «тупой» прямой); в комнате темно, не ярко.

# САМООБУЧЕНИЕ НА ЗАЛЕТЕВШИХ РОЛИКАХ (`scripts/viral_learner.py` + `VIRAL_PLAYBOOK.md`)
**Команда «поучись на трендах»** (или «поучись на трендах en» / «поучись на трендах <тема>»):
1. Запусти `python3 scripts/viral_learner.py learn` (`--lang en`, `--top N` или свои запросы). Если скачано 0 роликов из-за IP-блока — попроси пользователя положить `cookies.txt` от ПУСТОГО Google-аккаунта в корень проекта (никогда от основного) или добавить `pipedapi.kavin.rocks` в разрешённые хосты.
2. Прочитай `research_output/study_batch.json` (`hook_0_4s`, `script_timed`, `cuts`, `audio.pauses`, `words_per_sec`, `views`, `viral_ratio`, `top_comments`) И обязательно открой через Read все раскадровки `research_output/storyboard_*.jpg` — визуальный темп, хуки, текст на экране и концовки своими глазами.
3. Обнови `VIRAL_PLAYBOOK.md`: новые формулы хуков 0–4 с, темп склеек/пауз, сюжетные повороты (разделы 1–4) + строка в журнал (раздел 5).
4. Выдай 4 конкретные идеи следующей серии (наша вселенная: Дима с покерфейсом, Нюанс, Валера Перекуп, 2.5D-вектор в Remotion — или новый формат под наш стек): дословный хук первых 3 с, сюжет, финальный твист («чеховское ружьё»), длительность и обоснование из изученных роликов.

**ОБЯЗАТЕЛЬНАЯ САМОПРОВЕРКА ПЕРЕД СДАЧЕЙ ЛЮБОГО РЕНДЕРА (selfcheck):** после каждого рендера `.mp4` запускай `python3 scripts/viral_learner.py selfcheck <путь_к_mp4>` (для точной русской речи `--model small`), открой `research_output/selfcheck_*.jpg` и проверь `script_timed`/`issues` в `selfcheck_*.json`: речь распознаётся чисто, без заиканий и дыр, на кадрах с речью (`frames[].speech`) открыты рты, нет багов рига. Нашёл баг — чини до показа пользователю.

**Команда «найди вовлекающие» (ролики до 1:30 с комментами/лайками):** `python3 scripts/engagement_finder.py [запросы] [--max-sec 90]` → `research_output/engagement.json` (лайки, комменты на 1k просмотров, топ-комментарии); выводы — в раздел 4 `VIRAL_PLAYBOOK.md`. Репосты YouTube не показывает публично.

**ПРАВИЛО: каждый раз, когда просят новую идею/сюжет** (изи-видосы: простая 2.5D-анимация, одна-две локации):
1. **Разбор «что у нас не так»:** сравни наши последние ролики (`LESSONS.md`, `VIRAL_PLAYBOOK.md`) со свежими трендами — 3–5 честных пунктов (темп, хук, юмор, длина, чего не хватает для комментов).
2. **Вывод и правка:** запиши выводы в `VIRAL_PLAYBOOK.md` (и в `LESSONS.md`, если это урок по нашим роликам).
3. **Свежий скан:** `python3 scripts/engagement_finder.py` по ШИРОКОМУ кругу тем — от юмора и бытовой «жизы» до POV и «а что если я балерина» (выживалки, профессии, «что будет если», страшилки, школа, животные, абсурд).
4. **Идеи:** 6+ идей из разных жанров (не только наша вселенная), у каждой — хук 0–3 с дословно, сюжет, развязка, длина и паттерн-обоснование.

**Команда «берём идею №X»:** сразу в производство — покадровый сценарий по правилам `VIRAL_PLAYBOOK.md`, список аудиодорожек, сборка композиции в Remotion.

**Ограничение облака:** из облачного контейнера YouTube отдаёт поиск, oEmbed и `/youtubei/v1/next` (лайки, комменты), но без входа скачивание блокируется («подтвердите, что вы не бот»). Рабочая связка в облаке (проверено 26.11.2026): `cookies.txt` от пустого аккаунта + `pip install -U "yt-dlp[default]"` (решатель JS-задач через node) — ролики качаются по HLS. `cookies.txt` живёт только в контейнере (gitignored) — в новой сессии пользователь присылает его заново. Порядок попыток в `learn`: `cookies.txt` → yt-dlp с разными `player_client` → зеркала Piped (закрыты сетью). `selfcheck` своих рендеров работает в облаке всегда.

# СЕРИЯ SURVIVAL: СТАНДАРТ И ЖУРНАЛ (закреплено пользователем)
- Полный стандарт (разделы 1–4), журнал ошибок и чек-лист проверки — `PRODUCTION_JOURNAL.md`. Перед каждой сеткой стоп-кадров сверять кадры с чек-листом и журналом ошибок, новые ошибки дописывать в журнал.
- Исключение из правила про Диму: в серии SURVIVAL герой — только **Макс** (`<MaxCharacter />`, 30 лет): плечи в 2.6–2.8 раза шире головы, угловатая челюсть, ёжик `#B8A37E`, шрам через левую бровь `#9E6256`, щетина штрихами в `<clipPath>`, узкие глаза (высота = ширина / 2.2) с тяжёлым веком, радужка `#4B7B9E`; куртка `#4E5D47` с капюшоном и стойкой, кофта `#2B3036`, штаны `#26292E`.
- Свет: герой целиком под большой общей тенью (`<Shade>`, без жёсткой границы по лицу), контровой свет 4px `#6B9AC4` ночь / `#F59E0B` костёр, фильтр `gritty-ink`, зерно 0.06, размытый передний план, смена крупностей каждые 2–3.5 с, голландский наклон −4° в шторм/укус. Без неона и свечения вокруг героя.
- Общие планы — с глубиной по слоям (дымка, море в перспективе, песок с зерном, пена, тени, детальный катер). Пальцы в хвате — веером, обхват поперёк предмета. Текст — Montserrat ExtraBold 800, кернинг −1, обводка 10px, акценты только красные `#EF4444`; плашка и субтитры всегда поверх всех слоёв.
- Эталоны с бита 1 (см. `PRODUCTION_JOURNAL.md` «Библиотека эталонов»): `<MaxBackWithRadio />`, `<DetailedIslandPeninsula />` (лес острова = `DeepRainforestBg` по рваному силуэту крон, без гладких холмов), `<DeepRainforestBg />`, `<ForestFloorCamp />`, поясной `MaxUnderBigShadow` (`MaxCharacter detail` + `CANOPY_LIGHT`, без нижних кустов) для лесных и вечерних битов, детали острова из `src/survival2/jungle.tsx`. Сцену с крысой не делать — вместо неё приподнятая лежанка из веток и пальмовых листьев. Крупные планы ноги/укуса (биты 15–16, нужны в SURVIVAL2_PART2): `<AnatomicalLegBoot />` (анатомическая голень + ботинок, `swell` = отёк +28 % с воспалением внутри `<clipPath>` кожи, `bite` = два прокола `#EF4444`) и `<CrawlingViperAttack />` + `<ViperStage />` (гадюка ползёт ПО мокрому камню с контактной тенью, бросок 120 мс, клыки точно в `LEG_BITE`) — `src/survival2/closeups.tsx`, описание в `PRODUCTION_JOURNAL.md`.
- **Бит 1 SURVIVAL2 утверждён как эталон «шедевр»** (`PRODUCTION_JOURNAL.md` → «УТВЕРЖДЕНО: БИТ 1»): каждый новый бит сверять с ним; глаза Макса по умолчанию открыты (`lid ≈ 0.1`, `squint 0`).
- Схемы на `NotebookPaperBg` — как полевой справочник: Безье, штриховка, линейки, выноски, штампы ❌/✅; без голых circle/rect.
- Фоны, safe-зоны, анимация и аудио — как в `PRODUCTION_JOURNAL.md` §1–4 (плашка y=240, субтитры y=1400 60px, пусто y<180 и y>1550; без `Math.sin` на конечностях).
- Правки персонажа (веки, губы, зубы, язык, тени скул, руки, ноги, плечи, торс) записываются в `PRODUCTION_JOURNAL.md` только когда пользователю понравилось и только после вопроса «записать?».
- **Звук, мимика, финал (мастер-промпт 2026-12-06, подробно — `PRODUCTION_JOURNAL.md` §7):** голос Doc на eleven_v3 с эмоциональными тегами по нарастающей, без ускорения и с живыми паузами (ролик ≈ 2:30, не монотонно), каждый бит — отдельный файл, −14 LUFS, пик −3 dBFS; все дни подписаны на плашках; темп ×1.1 (RU ≈ 2:17, EN ≈ 2:21); реклама RubUp — только в RU на 0:30 и 1:30 (`scripts/banner_break.sh`); без звука карандаша; саунд-дизайн `scripts/build_sfx.py` → `public/sfx/` + `src/survival2/sfx_cues.json` (эмбиенты −23 LUFS, SFX −16 LUFS, ducking −4 дБ под голосом, проверка volumedetect без клиппинга); мимика через `FaceDirection` (моргание 95–120 кадров, взгляд по цели, 5 ртов, у боли уголки опущены); тетрадь — один лист 3.5–5 с; без feTurbulence на анимированных слоях; финал — чёрный `#080A0D`, статичный вопрос без анимации по словам, «ЧАСТЬ 2 — СКОРО».
- ПРАВИЛО СЕССИИ (пользователь): **никаких агентов/сабагентов** — всю работу (рисование, рендер кадров, проверку, tsc, selfcheck, озвучку) делает одна главная модель сама. Цикл правок персонажа: показать **3 кадра** → «не нравится» → меняем → снова 3 кадра.
