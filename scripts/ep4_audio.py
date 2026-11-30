#!/usr/bin/env python3
"""Серия 4 «День 1. Смена в гипермаркете»: голоса → public/audio/ep4/vN.mp3, SFX-события → sfx_<event>.mp3,
тайминг и огибающие → src/compositions/NuansEp4/vo.json. Слои SFX берутся из ep3, если уже есть."""
import json, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hyper_audio import post, clean, dur, envelope, API  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public/audio/ep4"
LAY = OUT / "layers"
LAY.mkdir(parents=True, exist_ok=True)
EP3L = ROOT / "public/audio/ep3/layers"
VOICE = {"dima": "kwajW3Xh5svCeKU5ky2S", "valera": "3EuKHIEZbSzrHGNmdYsx", "otm": "j9qIyycr9PcZ7d4yj21f", "nuance": "PRfCKe8kdrG3nuXOAnoH",
         "mama": "Fy6bUBXCIVErEtK9FN5d", "snow": "N8lIVPsFkvOoqev5Csxo", "shram": "y0RLnxlYEbYtNjhcMVmG"}
LINES = [
    ("dima", "[tired, deadpan] В гипермаркете ночью морозилка попросила смену. Я дал. Теперь я в графике. Карьерный рост, хули."),
    ("nuance", "[scared, raspy monster voice] Дим, она опять жрёт мясо из лотка! Оно же сырое, ёб твою мать!"),
    ("dima", "[deadpan] Ей похуй. У неё внутри нет вкусов. Как у меня."),
    ("dima", "[deadpan, calm] Правило первое: не открывай, пока она не попросит. Правило второе: смотри правило первое."),
    ("nuance", "[panicked, raspy monster voice] Она просит! Она стучит, сука!"),
    ("dima", "[deadpan] Это не просьба. Это ультиматум в минус восемнадцать."),
    ("otm", "[gruff, shouting] Да я её щас нахуй в окно выкину!"),
    ("dima", "[deadpan] Не выкинешь. Она весит как твоя совесть."),
    ("otm", "[gruff, offended] Моя совесть весит сорок кило, блядь!"),
    ("dima", "[deadpan] Вот и я говорю. Неподъёмная."),
    ("valera", "[sly, fast, cheerful salesman, on the phone] Брат, гарантия работает! Она должна смену, а не свет! Двадцать четыре на семь, без выходных, как я, бля!"),
    ("dima", "[deadpan] Значит, смена. Ей тоже нужна зарплата. Пусть платят пельменями. Мне вот платят."),
    ("dima", "[deadpan] Курица гриль. Только наоборот. Охуенный стартап."),
    ("mama", "[furious, loud, through a store loudspeaker] Кто, блядь, разморозил секцию с тортами?!"),
    ("nuance", "[embarrassed, raspy monster voice] Мам, это не мы..."),
    ("dima", "[deadpan] Это она. Мы просто стоим рядом с холодом. Это наш вклад в коллектив."),
    ("shram", "[hoarse, bored, from behind a toilet door] Эй, мужики, занято, нахуй! Я тут сижу, думаю. Мне тоже морозильник нужен."),
    ("dima", "[deadpan] Он тут с позапрошлого года. Сотрудник месяца. Не спрашивайте."),
    ("otm", "[gruff] Чё, Шрам, даже ты в морозилку хочешь?"),
    ("shram", "[hoarse, philosophical] Я хочу в тепло. Тёплая морозилка, Дима. Понимаешь, блядь?"),
    ("dima", "[deadpan] Нет. И понимать не собираюсь."),
    ("snow", "[whispers, cold, eerie, slow] Дима... в полночь откроешь дверь — и я тебя запомню."),
    ("nuance", "[panicked, raspy monster voice] Дим, она нас запомнила! Мы в списке, пиздец!"),
    ("dima", "[deadpan] Вы в списке с первого дня. Вы её первая смена. И последняя, если повезёт."),
    ("valera", "[sly, on the phone] Брат, пиши отзыв! Пять звёзд, если доживёте. Если нет — четыре."),
    ("dima", "[deadpan, to camera] Гарантия два года или до первого покойника. Подписывайся. Завтра выясню, кто тут покойник. Хотя похуй."),
]
LAYERS = {
    "scrape": ("heavy metal refrigerator legs scraping across linoleum floor", 2.5),
    "thud": ("deep heavy thud of a refrigerator body dropped on the floor, low sub impact", 1.2),
    "pop": ("sticky rubber fridge door seal suction pop", 0.7),
    "air": ("sudden pressurized cold air release burst whoosh", 1.2),
    "crackle": ("high pitched glass freezing crackle, ice crystallizing", 2.2),
    "wind": ("howling arctic blizzard wind gusts whistling indoors", 9.0),
    "clicks": ("series of ice crystallization clicks and crackles of different pitch", 4.0),
    "sub": ("sine:48:0.5", 0.5),
    "swish": ("fast air swish whoosh", 0.7),
    "storm": ("muffled blizzard howling outside behind thick glass doors", 12.0),
    "fridges": ("steady hum of supermarket refrigerators at night", 12.0),
    "knock": ("three slow muffled knocks from inside a metal freezer chest", 2.0),
    "phone": ("old cheap cellphone ringing, short polyphonic ringtone", 2.0),
    "pa": ("supermarket loudspeaker announcement chime ding dong", 2.0),
    "latch": ("toilet stall door latch click and creak", 1.2),
    "flush": ("old toilet flushing in a public restroom", 3.0),
    "sizzle": ("hot roasted chicken sizzling then rapidly freezing with ice crackle", 2.0),
    "flies": ("several flies buzzing around in a dirty public restroom, dripping tap", 6.0),
    "hum": ("buzzing flickering fluorescent tube light, electrical hum and clicks", 8.0),
}
EVENTS = {
    "amb": [("fridges", 0.0, "lowpass=f=500", 0.8), ("storm", 0.0, "lowpass=f=700", 0.5), ("hum", 0.0, "highpass=f=150", 0.35)],
    "flies": [("flies", 0.0, "anull", 0.8)],
    "knock": [("knock", 0.0, "anull", 1.0), ("sub", 0.05, "lowpass=f=120", 0.8)],
    "freezer": [("pop", 0.0, "lowpass=f=1200", 1.1), ("air", 0.08, "highpass=f=400", 0.9), ("crackle", 0.3, "highpass=f=2500", 0.7)],
    "scrape": [("scrape", 0.0, "highpass=f=200", 1.0), ("thud", 1.6, "lowpass=f=300", 1.2)],
    "phone": [("phone", 0.0, "highpass=f=500", 0.8)],
    "pa": [("pa", 0.0, "anull", 0.9)],
    "toilet": [("latch", 0.0, "anull", 1.0), ("flush", 0.4, "lowpass=f=3000", 0.6)],
    "chicken": [("sizzle", 0.0, "anull", 1.0), ("swish", 0.0, "highpass=f=600", 0.6)],
    "frost": [("wind", 0.0, "highpass=f=250", 0.7), ("clicks", 0.5, "highpass=f=1800", 0.7)],
    "sting": [("sub", 0.0, "lowpass=f=120", 1.4), ("swish", 0.0, "highpass=f=600", 0.8)],
}


def gen_layer(name):
    prompt, d = LAYERS[name]
    p = LAY / f"{name}.mp3"
    if p.exists():
        return
    if (EP3L / f"{name}.mp3").exists():
        shutil.copy(EP3L / f"{name}.mp3", p)
        return
    if prompt.startswith("sine:"):
        _, hz, sec = prompt.split(":")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=frequency={hz}:duration={sec}", "-af", "afade=t=in:d=0.05,afade=t=out:st=" + str(float(sec) - 0.3) + ":d=0.3", str(p)], check=True)
    else:
        post(f"{API}/sound-generation", {"text": prompt, "duration_seconds": d, "prompt_influence": 0.6}, p)


def mix_event(ev):
    layers = EVENTS[ev]
    ins, fl = [], []
    for i, (name, delay, flt, vol) in enumerate(layers):
        ins += ["-i", str(LAY / f"{name}.mp3")]
        ms = int(delay * 1000)
        fl.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,{flt},volume={vol},adelay={ms}|{ms}[a{i}]")
    fl.append("".join(f"[a{i}]" for i in range(len(layers))) + f"amix=inputs={len(layers)}:normalize=0,loudnorm=I=-18:TP=-2[o]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[o]", "-ar", "44100", "-b:a", "160k", str(OUT / f"sfx_{ev}.mp3")], check=True)


def tts(i):
    who, text = LINES[i]
    fin = OUT / f"v{i}.mp3"
    if fin.exists() and str(i) not in ONLY:
        return
    raw = OUT / f"v{i}_raw.mp3"
    st = 0.5
    post(f"{API}/text-to-speech/{VOICE[who]}?output_format=mp3_44100_128", {"text": text, "model_id": "eleven_v3", "voice_settings": {"stability": st}}, raw)
    clean(raw, fin, 1.0)
    raw.unlink()


if __name__ == "__main__":
    ONLY = set(sys.argv[1:])
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(tts, range(len(LINES))))
        list(ex.map(gen_layer, LAYERS))
    for ev in EVENTS:
        mix_event(ev)
    out = [{"id": f"v{i}", "who": w, "dur": round(dur(OUT / f"v{i}.mp3"), 3), "text": t.split("] ", 1)[-1], "env": envelope(OUT / f"v{i}.mp3")} for i, (w, t) in enumerate(LINES)]
    (ROOT / "src/compositions/NuansEp4/vo.json").write_text(json.dumps(out, ensure_ascii=False))
    print("durs", [x["dur"] for x in out], "total", round(sum(x["dur"] for x in out), 1))
