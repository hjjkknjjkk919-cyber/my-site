#!/usr/bin/env python3
"""«Сосед в шкафу» v2 (master prompt: врыв с двери + подводка автора + плотные диалоги).
Оригинальные дубли из public/audio/shkaf/vN.mp3 НЕ перезаписываются — копируются с обрезкой тишины по краям.
Новые фразы — ElevenLabs теми же голосами персонажей (тембры сохраняются); автор — новый дикторский бас (Voice Design).
Каждый сгенерированный дубль проверяется распознаванием (faster-whisper small), до 4 попыток, берётся самый точный.
Выход: public/audio/shkaf2/nK.mp3 + vo2.json.  Запуск: python3 scripts/shkaf2_audio.py [номера для перегенерации]"""
import base64, difflib, json, re, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hyper_audio import post, clean, dur, envelope, API  # noqa: E402
from shkaf_audio import call  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "public/audio/shkaf"
OUT = ROOT / "public/audio/shkaf2"
OUT.mkdir(parents=True, exist_ok=True)
VJ = OUT / "voices.json"
VOICE = json.loads((SRC / "voices.json").read_text())

NARR = ("Shkaf Narrator Bass",
        "Russian male narrator in his early thirties. Deep low bass voice with a slightly raspy, gravelly rattle. Calm, laid-back, "
        "totally indifferent and deadpan, like a bored YouTube storyteller. Recorded at home on an ordinary USB microphone: "
        "dry close-mic sound, no reverb, no effects, natural. Native Russian speaker.",
        "Дима в хлам заебался после работы и мечтает только об одном: сесть, отдохнуть и сожрать свои последние кирики. Но у шкафа были другие планы.")

# (кто, текст с тегами | "orig:vN", субтитр)
L = [
    ("narrator", "[calm] [deadpan] Дима в хлам заебался после работы и мечтает только об одном — сесть, отдохнуть и сожрать свои последние ки́рики.", "Дима в хлам заебался после работы и мечтает только об одном — сесть, отдохнуть и сожрать свои последние кирики."),
    ("valera", "[whispering] [satisfied] М-м, свежие… хрустят отлично.", "М-м, свежие… хрустят отлично."),
    ("dima", "[shouting] Стоп… кто, СУКА, жрёт мои ки́рики в шкафу?!", "Стоп… кто, сука, жрёт мои кирики в шкафу?!"),
    ("dima", "[furious] [yelling] Я двенадцать часов на смене въёбывал как конь ради одной-единственной пачки ки́риков! Где она, СУКА?!", "Я двенадцать часов на смене въёбывал как конь ради одной-единственной пачки кириков! Где она, сука?!"),
    ("dima", "[yelling] У меня в желудке уже эхо, БЛЯТЬ!", "У меня в желудке уже эхо, блять!"),
    ("tema", "orig:v36", "Ты всегда заебался."),
    ("tema", "[deadpan] [bored] Может, сам по дороге сожрал и забыл?", "Может, сам по дороге сожрал и забыл?"),
    ("dima", "[furious] [shouting] Да я бы запомнил, БЛЯТЬ, это был смысл моей жизни!", "Да я бы запомнил, блять, это был смысл моей жизни!"),
    ("tema", "[deadpan] [lazy] Грустная у тебя жизнь, брат.", "Грустная у тебя жизнь, брат."),
    ("dima", "[furious] [yelling] Завали ебало и слезь с дивана!", "Завали ебало и слезь с дивана!"),
    ("valera", "[calm] [polite] Здорово, мужики. Я Валера, сосед снизу. У вас тут в шкафу просто потише и теплее.", "Здорово, мужики. Я Валера, сосед снизу. У вас тут в шкафу просто потише и теплее."),
    ("dima", "[terrified] [screaming] Какого ХУЯ ты делаешь у меня в шкафу, бледота костлявая?!", "Какого хуя ты делаешь у меня в шкафу, бледота костлявая?!"),
    ("valera", "[calm] [polite] Не кричи, пожалуйста, у меня от басов ключица вибрирует.", "Не кричи, пожалуйста, у меня от басов ключица вибрирует."),
    ("dima", "[furious] [yelling] Тебе жить негде?! Иди в ЖЭК, БЛЯТЬ!", "Тебе жить негде?! Иди в ЖЭК, блять!"),
    ("valera", "orig:v5", "Ходил. Там тоже шкаф занят."),
    ("tema", "orig:v49", "Жиза."),
    ("dima", "[furious] [yelling] Какая нахуй жиза, Тёма?! У нас в шифоньере жмур прописался!", "Какая нахуй жиза, Тёма?! У нас в шифоньере жмур прописался!"),
    ("valera", "[calm] [flat] Временная регистрация. До весны.", "Временная регистрация. До весны."),
    ("dima", "[furious] [yelling] Какой ты нахуй сосед снизу?! Докажи — какой у меня пароль от вай-фая?!", "Какой ты нахуй сосед снизу?! Докажи — какой у меня пароль от вай-фая?!"),
    ("valera", "[calm] [quickly] Дима-терпила-сто-двадцать-три.", "Дима-терпила-сто-двадцать-три."),
    ("tema", "[deadpan] Верно. Я сам подключался.", "Верно. Я сам подключался."),
    ("dima", "[screaming] Блядский рот, это реально мой пароль!! Кто его вообще слил?!", "Блядский рот, это реально мой пароль!! Кто его вообще слил?!"),
    ("valera", "[calm] [flat] На роутере снизу наклеено.", "На роутере снизу наклеено."),
    ("valera", "[calm] [slowly] Я с прошлого вторника тут. Коробку вашу с ки́риками к себе унёс, чтобы не отсырела.", "Я с прошлого вторника тут. Коробку вашу с кириками к себе унёс, чтобы не отсырела."),
    ("dima", "[furious] [yelling] Так вот куда вся коробка делась, СУКА!", "Так вот куда вся коробка делась, сука!"),
    ("tema", "[deadpan] [bored] А я думал, ты на диету сел.", "А я думал, ты на диету сел."),
    ("dima", "[furious] [yelling] Всё, пиздец, я звоню маме, пусть она сама с тобой разбирается!", "Всё, пиздец, я звоню маме, пусть она сама с тобой разбирается!"),
    ("valera", "[calm] [warm] Передавай привет, она у тебя женщина мировая.", "Передавай привет, она у тебя женщина мировая."),
    ("mama", "[warm] [doting] Димочка, сынок, ты покушал?", "Димочка, сынок, ты покушал?"),
    ("valera", "orig:v13", "Здравствуйте, Людмила Петровна."),
    ("valera", "[calm] [polite] Мы уже перекусили, очень вкусно.", "Мы уже перекусили, очень вкусно."),
    ("mama", "[warm] [delighted] Ой, какой вежливый молодой человек! Дима, бери пример, а то вечно орёшь как резаный!", "Ой, какой вежливый молодой человек! Дима, бери пример, а то вечно орёшь как резаный!"),
    ("dima", "[shouting] Мама, блять, это скелет из шкафа, ёб твою мать… [stops abruptly] то есть, мама!!", "Мама, блять, это скелет из шкафа, ёб твою мать… то есть, мама!!"),
    ("valera", "[calm] [reproachful] Дима, не ругайся при маме.", "Дима, не ругайся при маме."),
    ("mama", "[warm] [tender] Вот слушай старших, сынок! Ладно, целую!", "Вот слушай старших, сынок! Ладно, целую!"),
    ("valera", "[calm] [slowly] Не кипятись, Дима. Я тебе одну пачку оставил. С хреном.", "Не кипятись, Дима. Я тебе одну пачку оставил. С хреном."),
    ("tema", "orig:v51", "О, с хреном — мои любимые."),
    ("dima", "[furious] [shouting] Не трогай, сука, это моя компенсация за моральный ущерб!", "Не трогай, сука, это моя компенсация за моральный ущерб!"),
    ("dima", "[blissful] [moaning] М-м-м-м…", "М-м-м…"),
    ("dima", "orig:v19", "Это лучшие кирики в моей жизни… и я тебя ненавижу!!"),
    ("dima", "[terrified] [screaming] А-а-а-а, БЛЯТЬ, она шевелится!!", "А-а-а-а, блять, она шевелится!!"),
    ("valera", "[calm] [reassuring] Не волнуйся, она уже не живая.", "Не волнуйся, она уже не живая."),
    ("tema", "[deadpan] [calm] Просрочка просто, с пивом пойдёт.", "Просрочка просто, с пивом пойдёт."),
    ("dima", "[furious] [yelling] Короче, доедай и вали обратно к себе на первый этаж!", "Короче, доедай и вали обратно к себе на первый этаж!"),
    ("valera", "[calm] [flat] Там сыро, Дима. И тараканы некультурные.", "Там сыро, Дима. И тараканы некультурные."),
    ("valera", "[calm] [firm] Нет. Я остаюсь.", "Нет. Я остаюсь."),
    ("valera", "orig:v24", "Коммуналку пополам."),
    ("tema", "orig:v54", "А я тогда на антресоли."),
    ("dima", "[desperate] [screaming] Да пошли вы оба нахуй, я в подъезд спать!", "Да пошли вы оба нахуй, я в подъезд спать!"),
]
STAB = {"tema": 0.5, "narrator": 0.5, "dima": 0.0, "valera": 0.5, "mama": 0.5}
TEMPO = {"tema": 1.0, "narrator": 1.0, "dima": 1.06, "valera": 0.97, "mama": 1.03}
TRIM = ["silenceremove=start_periods=1:start_threshold=-42dB", "areverse", "silenceremove=start_periods=1:start_threshold=-42dB", "areverse"]

_asr, _lock = None, threading.Lock()
def asr(p: Path) -> str:
    global _asr
    with _lock:
        if _asr is None:
            from faster_whisper import WhisperModel
            _asr = WhisperModel("small", compute_type="int8")
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32)
        s, _ = _asr.transcribe(a, language="ru")
        return " ".join(x.text for x in s)

norm = lambda s: re.sub(r"[^а-яё ]", "", s.lower().replace("ё", "е")).split()
def score(a, b):  # точность текста; повтор соседних слов, которого нет в сценарии (заикание), — штраф
    wa, wb = norm(a), norm(b)
    dup = sum(1 for i in range(len(wa) - 1) if wa[i] == wa[i + 1] and not any(wb[j] == wb[j + 1] == wa[i] for j in range(len(wb) - 1)))
    return difflib.SequenceMatcher(None, wa, wb).ratio() - 0.3 * dup


def design_narrator():
    r = call("/text-to-voice/design", {"voice_description": NARR[1], "model_id": "eleven_ttv_v3", "text": NARR[2]})
    best = None
    for k, p in enumerate(r["previews"]):
        f = OUT / f"preview_narrator_{k}.mp3"
        f.write_bytes(base64.b64decode(p["audio_base_64"]))
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32)
        f0 = []
        for i in range(0, len(a) - 640, 320):
            s = a[i:i + 640] - a[i:i + 640].mean()
            if np.sqrt(np.mean(s ** 2)) < 0.02: continue
            c = np.correlate(s, s, "full")[639:]
            f0.append(16000 / (40 + np.argmax(c[40:200])))
        m = float(np.median(f0))
        print(f"preview {k}: median f0 {m:.0f} Hz")
        if best is None or m < best[0]: best = (m, p["generated_voice_id"], k)
    print("narrator: preview", best[2], "(самый низкий бас)")
    return call("/text-to-voice", {"voice_name": NARR[0], "voice_description": NARR[1], "generated_voice_id": best[1]})["voice_id"]


def make(k):
    who, text, sub = L[k]
    fin = OUT / f"n{k}.mp3"
    if fin.exists() and str(k) not in ONLY:
        return
    if text.startswith("orig:"):  # оригинал: только обрезка тишины по краям
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(SRC / f"{text[5:]}.mp3"), "-af", ",".join(TRIM), "-ar", "44100", "-b:a", "160k", str(fin)], check=True)
        print(k, "orig", text[5:]); return
    if who == "dima":
        text = "[native Russian, no accent] " + text
    best = None
    for att in range(4):
        raw, mid, tk = OUT / f"n{k}_raw.mp3", OUT / f"n{k}_mid.mp3", OUT / f"n{k}_t{att}.mp3"
        post(f"{API}/text-to-speech/{V[who]}?output_format=mp3_44100_128",
             {"text": text, "model_id": "eleven_v3", "language_code": "ru", "voice_settings": {"stability": STAB[who]}}, raw)
        clean(raw, mid, TEMPO[who]); raw.unlink()
        af = (["highpass=f=180", "lowpass=f=5500", "volume=2dB"] if who == "mama" else []) + ["atempo=1.1"] + TRIM + ["alimiter=limit=0.97"]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mid), "-af", ",".join(af), "-ar", "44100", "-b:a", "160k", str(tk)], check=True)
        mid.unlink()
        heard = asr(tk); sc = score(heard, sub)
        print(f"{k} {who} take{att} {sc:.2f} | {heard}")
        if best is None or sc > best[0]: best = (sc, tk)
        if sc >= 0.8: break
    best[1].rename(fin)
    for p in OUT.glob(f"n{k}_t*.mp3"): p.unlink()


if __name__ == "__main__":
    ONLY = set(sys.argv[1:])
    V = json.loads(VJ.read_text()) if VJ.exists() else {}
    for w in ("dima", "valera", "mama", "tema"): V.setdefault(w, VOICE[w])
    if "narrator" not in V:
        V["narrator"] = design_narrator()
        VJ.write_text(json.dumps(V, indent=1))
    print("voices", V)
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(make, range(len(L))))
    out = [{"id": f"n{k}", "who": w, "dur": round(dur(OUT / f"n{k}.mp3"), 3), "text": s, "orig": t.startswith("orig:"), "env": envelope(OUT / f"n{k}.mp3")}
           for k, (w, t, s) in enumerate(L)]
    (OUT / "vo2.json").write_text(json.dumps(out, ensure_ascii=False))
    print("durs", [x["dur"] for x in out], "total", round(sum(x["dur"] for x in out), 1))
