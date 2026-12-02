#!/usr/bin/env python3
"""«Сосед в шкафу»: новые голоса через Voice Design → public/audio/shkaf/voices.json,
реплики → public/audio/shkaf/vN.mp3, тайминг → public/audio/shkaf/vo.json.
Запуск: python3 scripts/shkaf_audio.py [номера реплик для перегенерации]"""
import base64, json, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hyper_audio import post, clean, dur, envelope, API, HDR  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public/audio/shkaf"
OUT.mkdir(parents=True, exist_ok=True)
VJ = OUT / "voices.json"  # dima — голос dWNEQ4rqRY6thcusuDyq, выбран пользователем

DESIGN = {
    "valera": ("Shkaf Valera", "Very deep velvety bass male voice, about 45 years old, extremely slow and flat, completely emotionless deadpan delivery. "
               "Polite, tired village uncle, slight rasp, long pauses between phrases. Native Russian speaker.",
               "Ну... здравствуй. Я Валера. Сосед снизу. Не кричи, пожалуйста. Соседи спят. А я не сплю... я просто сижу. Тут тепло."),
    "tema": ("Shkaf Tema", "Young Russian guy about 22 years old, lazy, sleepy and completely unbothered, flat monotone mid-pitch voice, slow drawl, "
             "slightly nasal, sounds like nothing in the world can surprise him. Native Russian speaker.",
             "Ну... бывает. Мне вообще пофиг, если честно. Пошли уже, а? Я есть хочу. Ну монстр и монстр, чё орать-то."),
    "mama": ("Shkaf Mama", "Russian woman about 55 years old, warm and caring, slightly saccharine, speaks loudly as if on a phone call. Native Russian speaker.",
             "Димочка, сыночек, ну ты покушал? Я же тебе котлеток положила, в морозилке лежат! Ты там смотри, не голодай, а то худенький совсем."),
}

LINES = [
    ("dima", "[furious] [shouting] Э, СУКА, это МОИ ки́рики!!"),
    ("valera", "[growling] [monstrous deep voice] [menacing] Бы-ли-и..."),
    ("dima", "[furious] [yelling] ТЫ КТО НАХУЙ ТАКОЙ?! ВЫЛЕЗАЙ!!"),
    ("valera", "[calm] [slowly] Валера. Сосед снизу. [pause] У тебя в шкафу теплее."),
    ("dima", "[furious] [yelling] ТАК ИДИ В ЖЭК!!"),
    ("valera", "[deadpan] Ходил. [pause] Там тоже шкаф. [pause] Занят."),
    ("dima", "[angry] [shouting] И ДАВНО ты тут?!"),
    ("valera", "[calm] С твоего переезда. Я коробки помогал носить."),
    ("dima", "[furious] [shouting] ТЫ НЕ ПОМОГАЛ!!"),
    ("valera", "[deadpan] [slowly] Коробку с ки́риками. [pause] К себе."),
    ("dima", "[outraged] [yelling] ТАК ВОТ КУДА ОНА ДЕЛАСЬ!!"),
    ("mama", "[warm] [cheerful] Димочка, покушал?"),
    ("dima", "[panicked] [yelling] МАМ!! У меня в шкафу МОНСТР!!"),
    ("valera", "[polite] [calm] Здравствуйте, Людмила Петровна."),
    ("mama", "[warm] [pleased] Ой, какой вежливый мальчик! Вот с кого пример бери."),
    ("dima", "[desperate] [yelling] КИ́РИКОВ НЕ ОСТАЛОСЬ!!"),
    ("valera", "[calm] [slowly] Я тебе оставил. [pause] С хреном."),
    ("dima", "[outraged] [yelling] ТАКИХ НЕ БЫВАЕТ!!"),
    ("valera", "[deadpan] В деревне бывают."),
    ("dima", "[mouth full] [furious] [shouting] Это ЛУЧШИЕ ки́рики в моей жизни, и я тебя НЕНАВИЖУ!!"),
    ("valera", "[nervous] [whispering] [trembling] Она… живая?"),
    ("dima", "[evil laugh] [shouting] НУ ВСЁ, ВАЛЕРА!!"),
    ("dima", "[screaming] А-А-А, НАХУЙ!!"),
    ("valera", "[deadpan] [quietly] Она тебя тоже не любит."),
    ("valera", "[calm] [kind] Коммуналку пополам."),
    # голос автора (рассказчик) — v25 хук, v26 финальная плашка
    ("narrator", "[intrigued] [conspiratorial] Что если в твоём шкафу живёт монстр… [pause] и жрёт твои ки́рики?"),
    ("narrator", "[curious] А кто живёт в вашем шкафу?"),
    # новое начало: Дима приходит с работы (v27–v29 без ора, v30 — истеричный визг)
    ("dima", "[furious] [shouting] КОРОЧЕ! Пришёл я — с РАБОТЫ!.. Я, СУКА, ЗАЕБАЛСЯ!!"),
    ("dima", "[angry] [shouting] ТАК! Где мои ки́рики?! Тут же ЛЕЖАЛИ!"),
    ("dima", "[whispering] [suspicious] Чё за хруст?.."),
    ("dima", "[terrified] [screaming] А-А-А-А-А-А!!"),
    # v31–v35: длиннее вступление до монстра
    ("dima", "[furious] [yelling] Начальник — МУДАК! Маршрутка — СЛОМАЛАСЬ! Ещё и дождь ХУЯРИТ!!"),
    ("dima", "[shouting] [excited] Но дома меня ждут... КИ́РИКИ! С беконом! Последняя пачка!"),
    ("dima", "[frustrated] [shouting] В столе НЕТ! Под подушкой НЕТ!!"),
    ("dima", "[furious] [yelling] Я ЧЁ, во сне их жру, по-твоему?!"),
    ("dima", "[whispering] [scared] Если это опять тараканы... я съезжаю."),
    # v36–v42: друг Тёма (флегматик) и ответ Димы
    ("tema", "[deadpan] [bored] Ты всегда заебался."),
    ("tema", "[deadpan] [bored] Бывает."),
    ("tema", "[lazy] [deadpan] Поделишься?"),
    ("dima", "[shouting] ХУЙ ТЕБЕ!"),
    ("tema", "[deadpan] [bored] Может, сам сожрал?"),
    ("tema", "[deadpan] [unbothered] Тараканы, наверное."),
    ("tema", "[deadpan] [unbothered] Ну... это не тараканы."),
    # v43–v47: Тёма остаётся и вставляет по слову в основной части
    ("tema", "[deadpan] Логично."),
    ("tema", "[deadpan] [bored] Помогал, кстати. Я видел."),
    ("tema", "[deadpan] [approving] Вежливый."),
    ("tema", "[deadpan] [nodding] Бывают."),
    ("tema", "[deadpan] [unimpressed] Красиво."),
    # v48–v54: ещё реплики Тёмы
    ("tema", "[deadpan] [casual] Здарова."),
    ("tema", "[deadpan] [nodding] Жиза."),
    ("tema", "[deadpan] [sarcastic] Детектив, блин."),
    ("tema", "[deadpan] [interested] О, с хреном. Мои любимые."),
    ("tema", "[deadpan] [lazy] Дай попробовать."),
    ("tema", "[deadpan] [calm] Щас узнаем."),
    ("tema", "[deadpan] [unbothered] А я тогда на антресоли."),
]
CALM = {29, 35}  # шёпот
STAB = {"tema": 0.5, "narrator": 0.5, "dima": 0.0, "valera": 0.5, "mama": 0.5}  # Дима — Creative: настоящий ор по тегам
DIMA_QUIET = {29, 35}  # шёпот — Natural
TEMPO = {"tema": 1.0, "narrator": 1.0, "dima": 1.06, "valera": 0.97, "mama": 1.03}


def call(path, body):
    req = urllib.request.Request(f"{API}{path}", json.dumps(body).encode(), HDR)
    return json.loads(urllib.request.urlopen(req, timeout=240).read())


def design(who):
    name, desc, text = DESIGN[who]
    r = call("/text-to-voice/design", {"voice_description": desc, "model_id": "eleven_ttv_v3", "text": text})
    for k, p in enumerate(r["previews"]):
        (OUT / f"preview_{who}_{k}.mp3").write_bytes(base64.b64decode(p["audio_base_64"]))
    gid = r["previews"][0]["generated_voice_id"]
    return call("/text-to-voice", {"voice_name": name, "voice_description": desc, "generated_voice_id": gid})["voice_id"]


def tts(i):
    who, text = LINES[i]
    fin = OUT / f"v{i}.mp3"
    if fin.exists() and str(i) not in ONLY:
        return
    raw, mid = OUT / f"v{i}_raw.mp3", OUT / f"v{i}_mid.mp3"
    if who == "dima" and i in CALM:
        text = "[native Russian, no accent] " + text
    elif who == "dima":  # живой крик: эмоция из тегов реплики, без «ора на максимум» (звучал фальшиво)
        text = "[native Russian, no accent] " + text
    post(f"{API}/text-to-speech/{VOICE[who]}?output_format=mp3_44100_128",
         {"text": text, "model_id": "eleven_v3", "language_code": "ru", "voice_settings": {"stability": 0.5 if (who == "dima" and i in DIMA_QUIET) else STAB[who]}}, raw)
    clean(raw, mid, TEMPO[who])
    raw.unlink()
    af = ["highpass=f=180", "lowpass=f=5500", "volume=2dB"] if who == "mama" else []  # мама — через телефон
    # темп +10% и обрезка тишины по краям
    af += ["atempo=1.1", "silenceremove=start_periods=1:start_threshold=-45dB", "areverse", "silenceremove=start_periods=1:start_threshold=-45dB", "areverse"]
    af += ["alimiter=limit=0.97"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mid), "-af", ",".join(af), "-ar", "44100", "-b:a", "160k", str(fin)], check=True)
    mid.unlink()


if __name__ == "__main__":
    ONLY = set(sys.argv[1:])
    VOICE = json.loads(VJ.read_text()) if VJ.exists() else {}
    VOICE.setdefault("dima", "lsAmGFzUYusakA482527")
    for who in DESIGN:
        if who not in VOICE:
            VOICE[who] = design(who)
            VJ.write_text(json.dumps(VOICE, indent=1))
    print("voices", VOICE)
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(tts, range(len(LINES))))
    out = [{"id": f"v{i}", "who": w, "dur": round(dur(OUT / f"v{i}.mp3"), 3), "text": t.split("] ")[-1], "env": envelope(OUT / f"v{i}.mp3")}
           for i, (w, t) in enumerate(LINES)]
    (OUT / "vo.json").write_text(json.dumps(out, ensure_ascii=False))
    print("durs", [x["dur"] for x in out], "total", round(sum(x["dur"] for x in out), 1))
