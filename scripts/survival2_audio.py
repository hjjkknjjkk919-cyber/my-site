#!/usr/bin/env python3
"""SURVIVAL2 narration, редакция 3 («живой голос с нервом»).
Диктор — Doc (ElevenLabs, fng3xojnahJ5tKVqrRQJ), каждый из 17 битов — отдельный файл со своим режимом подачи:
  hook / nerve / stop / instructor / final (см. MODES). Модель eleven_multilingual_v2 (stability/style/speed).
Обработка: silenceremove (≤0.02 с по краям), acompressor, +3 dB на 2.8–4.0 кГц, loudnorm −14 LUFS, сдвиг тона по режиму.
Бит 3: «СТОП!» + 0.40 с тишины + «Не пей.». Реплики дословно из SURVIVAL2_STORYBOARD.md.
После — python3 scripts/survival2_rebuild_beats.py."""
import json, os, re, subprocess, time, urllib.request
OUT = "public/audio/survival2"
TMP = os.environ.get("TMPDIR_VO", "/tmp/claude-0/s/927878773903/scratchpad/vo3")
VOICE = "fng3xojnahJ5tKVqrRQJ"  # Doc — низкий бас
MODEL = "eleven_multilingual_v2"
# режим: stability, style, speed (rate), тон в полутонах (≈ pitch Hz), усиление дБ (≈ volume)
MODES = {
    "hook":       dict(stability=0.40, style=0.50, speed=1.18, semi=-0.5, gain=0.5),
    "nerve":      dict(stability=0.28, style=0.65, speed=1.20, semi=+0.3, gain=0.8),
    "stop":       dict(stability=0.35, style=0.60, speed=1.08, semi=-0.8, gain=1.5),
    "instructor": dict(stability=0.52, style=0.35, speed=1.19, semi=-0.3, gain=0.0),
    "final":      dict(stability=0.45, style=0.50, speed=1.10, semi=-0.6, gain=0.5),
}
BEAT_MODE = {1: "hook", 13: "hook", 3: "stop", 17: "final",
             **{b: "nerve" for b in (2, 6, 7, 9, 11, 14, 15, 16)}, **{b: "instructor" for b in (4, 5, 8, 10, 12)}}
TEMPO = float(os.environ.get("TEMPO", "1.12"))  # общий темп поверх speed (тон не меняется) — под хронометраж 90–95 с
STRESS = {"мочой": "мочо́й"}  # ударения для TTS (субтитры не меняются)

text = open("SURVIVAL2_STORYBOARD.md", encoding="utf-8").read()
phr = re.findall(r"- Фраза: (.+)", text)
assert len(phr) == 17

def speakable(s: str) -> str:
    s = re.sub(r"\[([^\]]+)\]", lambda m: m.group(1) if "SOS" in m.group(1) else m.group(1).lower(), s)
    for a, b in STRESS.items():
        s = s.replace(a, b)
    return s

def tts(txt: str, m: dict, out: str):
    if os.path.exists(out) and not os.environ.get("FORCE"):
        return  # уже сгенерировано — только переобработка
    body = {"text": txt, "model_id": MODEL, "voice_settings": {"stability": m["stability"], "similarity_boost": 0.8, "style": m["style"], "use_speaker_boost": True, "speed": m["speed"]}}
    for k in range(5):
        try:
            req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128", data=json.dumps(body).encode(),
                                         headers={"xi-api-key": os.environ.get("XI_API_KEY", "dummy"), "Content-Type": "application/json"})
            open(out, "wb").write(urllib.request.urlopen(req, timeout=300).read()); return
        except Exception as e:
            print("retry", k, e); time.sleep(8 * (k + 1))
    raise SystemExit("ElevenLabs unreachable")

def chain(m: dict) -> str:
    f = 2 ** (m["semi"] / 12)
    return ",".join([
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02",
        "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse",
        "silenceremove=stop_periods=-1:stop_duration=0.16:stop_threshold=-38dB:stop_silence=0.11",  # длинные паузы внутри фразы → 0.11 с
        f"atempo={TEMPO:.3f}",
        f"asetrate=44100*{f:.5f},aresample=44100,atempo={1 / f:.5f}",
        "acompressor=threshold=-18dB:ratio=3:attack=5:release=90:makeup=2",
        "equalizer=f=3400:t=h:w=1200:g=3",
        "loudnorm=I=-14:TP=-1.5:LRA=9",
        f"volume={m['gain']}dB",
        "alimiter=limit=0.708:attack=2:release=60:level=disabled",  # пик голоса ≤ −3 dBFS, запас под SFX
    ])

def proc(src: str, dst: str, m: dict):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", chain(m), "-ar", "44100", "-ac", "1", "-b:a", "192k", dst], check=True)

def dur(p: str) -> float:
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

os.makedirs(TMP, exist_ok=True)
only = [int(x) for x in os.environ.get("BEATS", "").split(",") if x]
res = []
for i, p in enumerate(phr, 1):
    fin = f"{OUT}/b{i:02d}.mp3"
    if only and i not in only:
        res.append({"beat": i, "mode": BEAT_MODE[i], "dur": round(dur(fin), 2)}); continue
    m = MODES[BEAT_MODE[i]]
    if i == 3:  # «СТОП!» + 400 мс тишины + «Не пей.»
        tts("Стоп!", m, f"{TMP}/r03a.mp3"); tts("Не пей.", m, f"{TMP}/r03b.mp3")
        proc(f"{TMP}/r03a.mp3", f"{TMP}/p03a.wav", m); proc(f"{TMP}/r03b.mp3", f"{TMP}/p03b.wav", m)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/p03a.wav", "-f", "lavfi", "-t", "0.40", "-i", "anullsrc=r=44100:cl=mono", "-i", f"{TMP}/p03b.wav",
                        "-filter_complex", "[0:a][1:a][2:a]concat=n=3:v=0:a=1", "-b:a", "192k", fin], check=True)
    else:
        raw = f"{TMP}/r{i:02d}.mp3"
        tts(speakable(p), m, raw); proc(raw, fin, m)
    d = dur(fin); res.append({"beat": i, "mode": BEAT_MODE[i], "dur": round(d, 2)}); print(f"b{i:02d} {BEAT_MODE[i]:<10} {d:.2f}s")
json.dump(res, open(f"{OUT}/durations.json", "w"), indent=1)
print("total voice", round(sum(x["dur"] for x in res), 2))
