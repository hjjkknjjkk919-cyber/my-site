#!/usr/bin/env python3
"""«Ценник над головой»: 16 реплик (Дима, сухой рассказ от первого лица) + SFX по планам + фонк-подложка.
→ public/audio/price/, тайминг → src/compositions/PriceTag/vo.json (реплики подогнаны под 40 с общим atempo)."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hyper_audio import post, clean, dur, envelope, API  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public/audio/price"
OUT.mkdir(parents=True, exist_ok=True)
DIMA = "kwajW3Xh5svCeKU5ky2S"
LINES = [
    "В этом мире у каждого над головой горит его точная ЦЕНА.",
    "И любой может КУПИТЬ тебя прямо на улице.",
    "У меня был самый жалкий ценник в городе — ОДИН ДОЛЛАР.",
    "Меня пытались купить как ПРИСЛУГУ каждые пять минут.",
    "Пока я не нашёл в правилах одну ГЕНИАЛЬНУЮ дыру.",
    "Раз я стою бакс — я просто ВЫКУПИЛ сам себя!",
    "Система зависла — и я получил полный ДОСТУП к рынку.",
    "Я начал скупать чужие долги и ПЕРЕПРОДАВАТЬ их втридорога.",
    "За одну ночь мой баланс пробил МИЛЛИАРД.",
    "Я стал самым ДОРОГИМ человеком на планете.",
    "И ради понта выставил себе МАКСИМАЛЬНУЮ цену.",
    "Весь город ЗАВИДОВАЛ мне...",
    "Но в полночь я понял свою главную ОШИБКУ.",
    "Если у тебя есть цена — всегда найдётся ТОТ, кто заплатит.",
    "Дверь открылась — и за мной пришли НОВЫЕ хозяева.",
    "А сколько СТОИШЬ ты?",
]
TAGS = ["[deadpan, low]", "[deadpan]", "[tired, bitter]", "[tired]", "[scheming, quiet]", "[excited, smug]", "[smug]", "[smug, fast]", "[smug, proud]", "[proud, slow]", "[smug]", "[proud, slowing down]", "[ominous, quiet]", "[ominous, whispering]", "[terrified, whispering]", "[whispering, to the viewer]"]
SFX = [
    ("s00", "deep cinematic sub bass hit with busy city street hum and a cheap barcode scanner beep", 2.5),
    ("s01", "electric short circuit sparks crackling", 2.0),
    ("s02", "arrogant mocking laughter of a rich man and a paper banknote rustle", 2.5),
    ("s03", "fast nervous heartbeat with a whoosh transition", 2.5),
    ("s04", "single coin dropping and clinking on asphalt then a sharp synth chord stab", 2.5),
    ("s05", "contactless payment terminal beep followed by an electric zap discharge", 2.5),
    ("s06", "huge bass boom with a heavy metal lock clang", 2.5),
    ("s07", "money bills rustling and fluttering", 2.5),
    ("s08", "cash register cha-ching then a sports car engine roaring", 2.5),
    ("s09", "massive orchestral hit with shimmering gold coins chime", 2.5),
    ("s10", "mechanical counter digits ticking fast with strong wind at high altitude", 2.5),
    ("s11", "dull thud of knees hitting asphalt, music fading", 2.0),
    ("s12", "loud thunder crack followed by an alarm siren", 2.5),
    ("s13", "three heavy slow knocks on a door then a metal briefcase scraping across a floor", 2.5),
    ("s14", "rising ultrasonic whine with heavy frightened breathing", 3.0),
    ("s15", "deep short sub bass drop", 1.0),
    ("phonk", "dark aggressive phonk beat with cowbell and heavy 808 bass, instrumental loop", 20.0),
]


def tts(i):
    fin = OUT / f"v{i:02d}.mp3"
    if fin.exists() and str(i) not in ONLY:
        return
    raw = OUT / f"v{i:02d}_raw.mp3"
    post(f"{API}/text-to-speech/{DIMA}?output_format=mp3_44100_128", {"text": f"{TAGS[i]} {LINES[i].replace('—', ',')}", "model_id": "eleven_v3", "voice_settings": {"stability": 0.5}}, raw)
    clean(raw, fin, 1.0)
    raw.unlink()


def sfx(item):
    n, p, d = item
    f = OUT / f"sfx_{n}.mp3"
    if not f.exists():
        post(f"{API}/sound-generation", {"text": p, "duration_seconds": d, "prompt_influence": 0.6}, f)


if __name__ == "__main__":
    ONLY = set(sys.argv[1:])
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(tts, range(len(LINES))))
        list(ex.map(sfx, SFX))
    d = [dur(OUT / f"v{i:02d}.mp3") for i in range(len(LINES))]
    need = sum(d) + 0.12 * (len(d) - 1) + 0.25 + 1.2  # старт, паузы, хвост чёрного экрана
    tempo = min(1.12, max(1.0, need / 40.0))  # не тараторить: максимум +12%, хронометраж идёт за речью
    if tempo > 1.0:
        for i in range(len(LINES)):
            p = OUT / f"v{i:02d}.mp3"
            tmp = OUT / f"v{i:02d}_t.mp3"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(p), "-af", f"atempo={tempo:.4f}", "-ar", "44100", "-b:a", "160k", str(tmp)], check=True)
            tmp.replace(p)
    out = [{"id": f"v{i:02d}", "dur": round(dur(OUT / f"v{i:02d}.mp3"), 3), "text": LINES[i], "env": envelope(OUT / f"v{i:02d}.mp3")} for i in range(len(LINES))]
    (ROOT / "src/compositions/PriceTag/vo.json").write_text(json.dumps(out, ensure_ascii=False))
    print("tempo", round(tempo, 3), "durs", [x["dur"] for x in out], "total", round(sum(x["dur"] for x in out), 2))
