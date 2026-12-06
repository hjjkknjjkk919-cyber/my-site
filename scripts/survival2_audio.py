#!/usr/bin/env python3
"""SURVIVAL2 narration, редакция 4 («нагнетание», хронометраж ≈ 2:30).
Диктор — Doc (ElevenLabs, fng3xojnahJ5tKVqrRQJ), модель eleven_v3 с эмоциональными тегами по нарастающей:
спокойная интрига → крик «СТОП» → ровный инструктор → шёпот шестой ночи → ливень/укус → паника → тихий низкий финал.
Каждый бит — отдельный файл. Без ускорения: живые паузы сохраняются (длиннее 0.9 с → 0.7 с), темп SLOW (atempo < 1 — медленнее).
Обработка: края ≤0.02 с, acompressor 3:1, +3 дБ на 2.8–4.0 кГц, loudnorm −14 LUFS, лимитер пика −3 dBFS.
Субтитры — из SURVIVAL2_STORYBOARD.md («- Фраза:»); теги и ударения только в тексте для TTS (TAGGED), слова те же.
После — python3 scripts/survival2_rebuild_beats.py, затем python3 scripts/build_sfx.py."""
import json, os, re, subprocess, time, urllib.request
OUT = "public/audio/survival2"
TMP = os.environ.get("TMPDIR_VO", "/tmp/claude-0/s/927878773903/scratchpad/vo4")
VOICE = "fng3xojnahJ5tKVqrRQJ"  # Doc — низкий бас
MODEL = "eleven_v3"
SLOW = float(os.environ.get("SLOW", "0.94"))  # общий темп (тон сохраняется); < 1 — медленнее
INSTRUCTOR = {4, 5, 8, 10, 12}  # ровная подача: stability 0.5 (Natural), остальные 0.0 (Creative — максимум эмоций)
A = "́"
TAGGED = {
    1: "[intrigued] Тебя высадили на пустой остров — [pause] без еды и без воды! [dramatic] Продержишься неделю — заберёшь миллион рублей.",
    2: f"[tired] Второй день... [tense] Во рту пересохло наглухо! [nervous] Руки трясутся, и ты уже тянешь к губам бутылку... [pause] [disgusted] со своей мочо{A}й!",
    3: "[shouting] СТОП! [pause] [firm] Не смей это пить!",
    4: "[serious] Почки уже вывели с ней концентрированную соль и мочевину. [pause] Выпьешь обратно — организм вытянет воду из клеток, чтобы смыть яд заново, [grave] и почки откажут.",
    5: "[calm] Вырой яму на берегу, брось туда водоросли, накрой плёнкой от рюкзака — [pause] и утром третьего дня соберёшь двести миллилитров чистой росы.",
    6: "[tense] Четвёртый день! [strained] Желудок скрутило спазмом, в глазах темнеет... [pause] [nervous] Нажмёшь кнопку SOS — и миллион сгорит!",
    7: "[tense] Ты сдираешь кору с гнилого ствола — [disgusted] а там кишат жирные белые личинки! Мерзко до тошноты... [pause] [matter-of-fact] но в них сорок процентов чистого белка.",
    8: "[serious] Никогда не бери личинок с тухлого мяса — умрёшь от токсинов. [pause] Бери только древесных, оторви голову и обжарь на углях, чтобы убить паразитов.",
    9: "[exhausted] Пятый день. Сил ноль — ты валишься спать прямо на сырую землю у костра... [pause] [shouting] Не вздумай!",
    10: "[serious] Сырая земля за ночь вытянет всё тепло, а снизу приползут скорпионы и пиявки. [pause] Вбей четыре рогатины, уложи жерди и накрой пальмовыми листьями в ладонь толщиной.",
    11: "[tense] Вечером на камнях ты натыкаешься на гадюку — [pause] [shouting] и сносишь ей голову палкой!",
    12: "[serious] Змеиный яд смертелен только в крови — в желудке он переваривается как обычный белок. [pause] Отруби голову и закопай поглубже: [ominous] отрезанная пасть кусается рефлексом ещё двадцать минут.",
    13: "[whispers] Шестая ночь. [pause] До катера и миллиона рублей осталось всего... двенадцать часов.",
    14: "[urgent] Внезапно налетает тропический ливень — [shouting] и за секунды заливает твой костёр!",
    15: "[tense] В полной темноте ты делаешь шаг... [pause] [shouting] и два острых зуба впиваются прямо в щиколотку!",
    16: "[panicked] Нога мгновенно раздувается! [breathless] Яд ползёт вверх по лимфе, сердце колотится... [pause] [whispers] а рядом мигает красная кнопка SOS.",
    17: "[serious] Нажать кнопку и потерять миллион... [pause] [whispers] или пережить укус гадюки до утра — без врачей?",
}

phr = re.findall(r"- Фраза: (.+)", open("SURVIVAL2_STORYBOARD.md", encoding="utf-8").read())
S2_LANG = os.environ.get("S2_LANG", "ru")  # en — английская версия «под доллары» (src/survival2/en_text.json)
if S2_LANG == "en":
    EN = json.load(open("src/survival2/en_text.json", encoding="utf-8"))
    OUT, TMP = "public/audio/survival2_en", TMP + "_en"
    VOICE = os.environ.get("VOICE_EN", VOICE)
    phr, TAGGED = EN["phrases"], {i + 1: t for i, t in enumerate(EN["tagged"])}
assert len(phr) == 17
os.makedirs(OUT, exist_ok=True)
plain = lambda s: re.sub(r"[^а-яёa-z' ]", "", re.sub(r"\[[a-z\- ,]+\]", "", s.lower().replace(A, ""))).split()
for i, p in enumerate(phr, 1):  # слова озвучки = слова субтитров
    assert plain(TAGGED[i]) == plain(re.sub(r"\[([A-ZА-ЯЁ0-9 ',.!?$—-]+)\]", r"\1", p)), (i, plain(TAGGED[i]), plain(p))

def tts(txt: str, stab: float, out: str):
    if os.path.exists(out) and not os.environ.get("FORCE"):
        return  # уже сгенерировано — только переобработка
    body = {"text": txt, "model_id": MODEL, "voice_settings": {"stability": stab, "similarity_boost": 0.8, "style": 0.6, "use_speaker_boost": True}}
    for k in range(5):
        try:
            req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128", data=json.dumps(body).encode(),
                                         headers={"xi-api-key": os.environ.get("XI_API_KEY", "dummy"), "Content-Type": "application/json"})
            open(out, "wb").write(urllib.request.urlopen(req, timeout=300).read()); return
        except Exception as e:
            print("retry", k, e); time.sleep(8 * (k + 1))
    raise SystemExit("ElevenLabs unreachable")

CHAIN = ",".join([
    "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02",
    "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse",
    f"silenceremove=stop_periods=-1:stop_duration=0.9:stop_threshold=-40dB:stop_silence={os.environ.get('PAUSE', '0.7')}",  # паузы длиннее 0.9 с → PAUSE (0.7 с; EN 0.45)
    f"atempo={SLOW:.3f}",
    "acompressor=threshold=-18dB:ratio=3:attack=5:release=90:makeup=2",
    "equalizer=f=3400:t=h:w=1200:g=3",
    "loudnorm=I=-14:TP=-1.5:LRA=11",
    "alimiter=limit=0.708:attack=2:release=60:level=disabled",  # пик голоса ≤ −3 dBFS, запас под SFX
])

def dur(p: str) -> float:
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

os.makedirs(TMP, exist_ok=True)
only = [int(x) for x in os.environ.get("BEATS", "").split(",") if x]
res = []
for i in range(1, 18):
    fin, raw = f"{OUT}/b{i:02d}.mp3", f"{TMP}/r{i:02d}.mp3"
    if not only or i in only:
        tts(TAGGED[i], 0.5 if i in INSTRUCTOR else 0.0, raw)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", CHAIN, "-ar", "44100", "-ac", "1", "-b:a", "192k", fin], check=True)
    d = dur(fin); res.append({"beat": i, "dur": round(d, 2)}); print(f"b{i:02d} {d:.2f}s")
json.dump(res, open(f"{OUT}/durations.json", "w"), indent=1)
print("total voice", round(sum(x["dur"] for x in res), 2))
