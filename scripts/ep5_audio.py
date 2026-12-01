#!/usr/bin/env python3
"""Серия 5 «День 2. Гарантия»: голоса → public/audio/ep4/vN.mp3, SFX-события → sfx_<event>.mp3,
тайминг и огибающие → src/compositions/NuansEp5/vo.json. Слои SFX берутся из ep3, если уже есть."""
import json, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hyper_audio import post, clean, dur, envelope, API  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public/audio/ep5"
LAY = OUT / "layers"
LAY.mkdir(parents=True, exist_ok=True)
EP3L = ROOT / "public/audio/ep4/layers"  # слои из серии 4 (а те — из 3)
VOICE = {"dima": "kwajW3Xh5svCeKU5ky2S", "valera": "3EuKHIEZbSzrHGNmdYsx", "otm": "26NxJyRo8NCmbvY1KNWp", "nuance": "PRfCKe8kdrG3nuXOAnoH",
         "mama": "Fy6bUBXCIVErEtK9FN5d", "snow": "N8lIVPsFkvOoqev5Csxo", "shram": "y0RLnxlYEbYtNjhcMVmG"}
import re
MAT = re.compile(r"(хул|хуй|хуё|ёб|еба|бля|сук|пизд|охуен)", re.I)
RAGE = {3, 7, 9}  # Отморозок, мама, Морозилка
MUFFLED = {6}  # Валера кричит изнутри морозилки
LINES = [
    ("dima", "[deadpan] Валера приехал чинить морозилку по гарантии. Морозилка починила Валеру."),
    ("valera", "[sly, cheerful salesman] Брат, гарантийный случай! Щас всё порешаем, я профи."),
    ("nuance", "[panicked, raspy monster voice] Он нам в прошлый раз гроб как шкаф продал!"),
    ("otm", "[shouting, angry, raspy] Слышь, Перекуп, она на меня ночью наорала, блядь!"),
    ("valera", "[sly, calm] Это не баг, брат. Это фича."),
    ("dima", "[suddenly cheerful] О, правило первое. Не открывать."),
    ("valera", "[screaming, panicked] Брат! Тут нет гарантии, сука!"),
    ("mama", "[furious, loud, through a store loudspeaker] Кто, блядь, засунул продавца в морозилку?!"),
    ("shram", "[hoarse, philosophical] Морозилка — это как жизнь, Дима. Холодно, и кто-то орёт изнутри."),
    ("snow", "[whispers, cold, eerie, slow] Где... мой... отпуск?"),
    ("dima", "[calm, bureaucratic] Выходной. Суббота. Подпиши тут."),
    ("valera", "[shivering, sly] Брат... вот талон. Гарантия на покупателя. До первого покойника."),
    ("dima", "[deadpan, to camera] То есть на меня. Подписывайся. Хотя похуй."),
]
LAYERS = {
    "fridges": ("steady hum of supermarket refrigerators at night", 12.0),
    "storm": ("muffled blizzard howling outside behind thick glass doors", 12.0),
    "hum": ("buzzing flickering fluorescent tube light, electrical hum and clicks", 8.0),
    "flies": ("several flies buzzing around in a dirty public restroom, dripping tap", 6.0),
    "keys": ("bunch of keys jingling while a man walks in, sneakers with shoe covers rustling", 2.0),
    "lid": ("heavy chest freezer lid creaking open, rubber seal pop, cold air hiss", 1.8),
    "grab": ("icy whoosh and crackling ice grab, person yanked into a freezer, thud", 1.6),
    "spit": ("freezer spitting something out, ice chunks crunching and scattering on tile floor", 1.6),
    "paper": ("paper sheet rustle and pen scribbling a signature, then frost crackle", 2.0),
    "drop": ("deep cinematic bass drop sub boom impact", 1.5),
    "sub": ("sine:48:0.5", 0.5),
    "swish": ("fast air swish whoosh", 0.7),
    "crackle": ("high pitched glass freezing crackle, ice crystallizing", 2.2),
    "wind": ("howling arctic blizzard wind gusts whistling indoors", 9.0),
    "pa": ("supermarket loudspeaker announcement chime ding dong", 2.0),
    "latch": ("toilet stall door latch click and creak", 1.2),
}
EVENTS = {
    "amb": [("fridges", 0.0, "lowpass=f=500", 0.8), ("storm", 0.0, "lowpass=f=700", 0.5), ("hum", 0.0, "highpass=f=150", 0.35)],
    "frosttext": [("crackle", 0.0, "highpass=f=2000", 0.8)],
    "keys": [("keys", 0.0, "anull", 0.9)],
    "lid": [("lid", 0.0, "anull", 1.0)],
    "grab": [("grab", 0.0, "anull", 1.1), ("sub", 0.1, "lowpass=f=120", 0.8)],
    "pa": [("pa", 0.0, "anull", 0.9)],
    "toilet": [("latch", 0.0, "anull", 0.9), ("flies", 0.2, "anull", 0.7)],
    "frost": [("wind", 0.0, "highpass=f=250", 0.7), ("crackle", 0.4, "highpass=f=1800", 0.6)],
    "paper": [("paper", 0.0, "anull", 1.0)],
    "spit": [("spit", 0.0, "anull", 1.1), ("swish", 0.0, "highpass=f=600", 0.6)],
    "rage": [("drop", 0.0, "lowpass=f=180", 1.4), ("sub", 0.0, "lowpass=f=120", 1.0)],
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
    mat = bool(MAT.search(text))
    rage = i in RAGE
    if mat and not rage:
        text = text.replace("[", "[irritated, ", 1)
    post(f"{API}/text-to-speech/{VOICE[who]}?output_format=mp3_44100_128", {"text": text, "model_id": "eleven_v3", "voice_settings": {"stability": st}}, raw)
    mid = OUT / f"v{i}_mid.mp3"
    # базовый темп +4%, мат — раздражённо быстрее (+8%)
    clean(raw, mid, 1.08 if mat else 1.04)
    raw.unlink()
    # подача: мат — чуть ниже и громче (+1.5 dB); ярость — +3 dB, рык −4% у Отморозка/Шрама, ледяной бас с ревербом у Морозилки
    af = []
    if i in MUFFLED:
        af += ["lowpass=f=900", "aecho=0.7:0.6:25:0.3"]
    if who == "snow":
        af += ["rubberband=pitch=0.92", "aecho=0.8:0.7:70|140:0.35|0.2"]
    elif rage and who in ("otm", "shram"):
        af += ["rubberband=pitch=0.96"]
    elif mat:
        af += ["rubberband=pitch=0.985"]
    af += [f"volume={3 if rage else 1.5 if mat else 0}dB", "alimiter=limit=0.97"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mid), "-af", ",".join(af), "-ar", "44100", "-b:a", "160k", str(fin)], check=True)
    mid.unlink()


if __name__ == "__main__":
    ONLY = set(sys.argv[1:])
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(tts, range(len(LINES))))
        list(ex.map(gen_layer, LAYERS))
    for ev in EVENTS:
        mix_event(ev)
    out = [{"id": f"v{i}", "who": w, "dur": round(dur(OUT / f"v{i}.mp3"), 3), "text": t.split("] ", 1)[-1], "env": envelope(OUT / f"v{i}.mp3")} for i, (w, t) in enumerate(LINES)]
    (ROOT / "src/compositions/NuansEp5/vo.json").write_text(json.dumps(out, ensure_ascii=False))
    print("durs", [x["dur"] for x in out], "total", round(sum(x["dur"] for x in out), 1))
