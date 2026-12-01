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
    "mama": ("Shkaf Mama", "Russian woman about 55 years old, warm and caring, slightly saccharine, speaks loudly as if on a phone call. Native Russian speaker.",
             "Димочка, сыночек, ну ты покушал? Я же тебе котлеток положила, в морозилке лежат! Ты там смотри, не голодай, а то худенький совсем."),
}

LINES = [
    ("dima", "[shouting] [angry] Э, сука, это МОИ ки́рики!"),
    ("valera", "[growling] [monstrous deep voice] [menacing] Бы-ли-и..."),
    ("dima", "[shouting] [panicked] Ты кто нахуй такой?! Вылезай!"),
    ("valera", "[calm] [slowly] Валера. Сосед снизу. [pause] У тебя в шкафу теплее."),
    ("dima", "[yelling] Так иди в ЖЭК!"),
    ("valera", "[deadpan] Ходил. [pause] Там тоже шкаф. [pause] Занят."),
    ("dima", "[angry] [fast] И давно ты тут?!"),
    ("valera", "[calm] С твоего переезда. Я коробки помогал носить."),
    ("dima", "[shouting] Ты не помогал!"),
    ("valera", "[deadpan] [slowly] Коробку с ки́риками. [pause] К себе."),
    ("dima", "[shouting] [outraged] ТАК ВОТ КУДА ОНА ДЕЛАСЬ!"),
    ("mama", "[warm] [cheerful] Димочка, покушал?"),
    ("dima", "[panicked] [yelling] Мам, у меня в шкафу МОНСТР!!"),
    ("valera", "[polite] [calm] Здравствуйте, Людмила Петровна."),
    ("mama", "[warm] [pleased] Ой, какой вежливый мальчик! Вот с кого пример бери."),
    ("dima", "[screaming] [desperate] КИ́РИКОВ НЕ ОСТАЛОСЬ!!"),
    ("valera", "[calm] [slowly] Я тебе оставил. [pause] С хреном."),
    ("dima", "[confused] [yelling] Таких не бывает!"),
    ("valera", "[deadpan] В деревне бывают."),
    ("dima", "[mouth full] [emotional] [shouting] Это лучшие ки́рики в моей жизни, и я тебя НЕНАВИЖУ!"),
    ("valera", "[nervous] [whispering] [trembling] Она… живая?"),
    ("dima", "[evil laugh] [menacing] Ну всё, Валера!"),
    ("dima", "[screaming] АААА, НАХУЙ!!"),
    ("valera", "[deadpan] [quietly] Она тебя тоже не любит."),
    ("valera", "[calm] [kind] Коммуналку пополам."),
    # голос автора (рассказчик) — v25 хук, v26 финальная плашка
    ("narrator", "[intrigued] [conspiratorial] Что если в твоём шкафу живёт монстр… [pause] и жрёт твои ки́рики?"),
    ("narrator", "[curious] А кто живёт в вашем шкафу?"),
    # новое начало: Дима приходит с работы (v27–v29 без ора, v30 — истеричный визг)
    ("dima", "[tired] [exhausted] [sighs] Короче, пришёл я с работы... [pause] Я, сука, заебался."),
    ("dima", "[tired] [muttering] Так... где мои ки́рики? [pause] Тут же лежали..."),
    ("dima", "[whispering] [suspicious] Чё за хруст?.."),
    ("dima", "[hysterical screaming] А-А-А-А-А-А!!"),
]
CALM = {27, 28, 29}  # без префикса ора
STAB = {"narrator": 0.5, "dima": 0.0, "valera": 0.5, "mama": 0.5}
TEMPO = {"narrator": 1.0, "dima": 1.06, "valera": 0.97, "mama": 1.03}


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
    elif who == "dima":  # Дима всегда орёт в полный голос
        text = "[screaming at the top of his lungs] [native Russian, no accent] " + text.replace("?!", "?!!").replace("!\"", "!!\"")
    post(f"{API}/text-to-speech/{VOICE[who]}?output_format=mp3_44100_128",
         {"text": text, "model_id": "eleven_v3", "language_code": "ru", "voice_settings": {"stability": STAB[who]}}, raw)
    clean(raw, mid, TEMPO[who])
    raw.unlink()
    af = ["highpass=f=180", "lowpass=f=5500", "volume=2dB"] if who == "mama" else []  # мама — через телефон
    if who == "dima" and i not in CALM:  # ор: плотнее и громче
        af += ["acompressor=threshold=-20dB:ratio=4:attack=5:release=80", "volume=4dB"]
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
