"""«Асфальт» — «Общак»: озвучка по ролям (eleven_v3) с таймингами слов.
Ключ подставляет прокси. Результат: public/audio/obshak1/voice.wav + src/obshak/words.json"""
import json, os, re, subprocess, sys, base64, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{ROOT}/public/audio/obshak1"; os.makedirs(OUT, exist_ok=True)
API = "https://api.elevenlabs.io/v1"
VOICES = {"sasha": "lsAmGFzUYusakA482527", "bugor": "FdDRUc9rNHCcx1AeKuej", "ilya": "drOVtcvHhJKNEXv5h1l5"}  # Андрей, Николай Нечаев, Владислав
TEMPO = 1.25  # ускорение речи
RAW = [l.strip().split("|", 1) for l in open(f"{ROOT}/ep_obshak1/voice_api_v3.txt", encoding="utf-8") if l.strip()]
WHO = [r[0] for r in RAW]; LINES = [r[1] for r in RAW]
GAP = 0.07; LEAD = 0.15

def tts(i, text):
    js = f"{OUT}/l{i:02d}.json"
    if os.path.exists(js) and "--force" not in sys.argv: return json.load(open(js))
    req = urllib.request.Request(f"{API}/text-to-speech/{VOICES[WHO[i]]}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps({"text": text, "model_id": "eleven_v3", "language_code": "ru", "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}).encode(),
        headers={"Content-Type": "application/json", "xi-api-key": "x"})
    d = json.load(urllib.request.urlopen(req, timeout=180))
    open(f"{OUT}/l{i:02d}_raw.mp3", "wb").write(base64.b64decode(d["audio_base64"]))
    a = d.get("normalized_alignment") or d["alignment"]
    json.dump({"chars": a["characters"], "st": a["character_start_times_seconds"], "en": a["character_end_times_seconds"]}, open(js, "w"), ensure_ascii=False)
    return json.load(open(js))

def fast(i):
    """Ускоряем строку TEMPO без смены тона, обрезаем тишину по краям."""
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{OUT}/l{i:02d}_raw.mp3", "-af", f"atempo={TEMPO}", f"{OUT}/l{i:02d}.mp3"], check=True)

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())

words, t, parts = [], LEAD, []
for i, line in enumerate(LINES):
    al = tts(i, line)
    fast(i)
    al = {"chars": al["chars"], "st": [x / TEMPO for x in al["st"]], "en": [x / TEMPO for x in al["en"]]}
    # слова по выравниванию, теги [..] пропускаем
    cur, cs, ce, inside = "", None, None, False
    def flush():
        global cur, cs
        w = cur.strip()
        if w and re.search(r"\w", w): words.append({"w": w, "s": round(t + cs, 3), "e": round(t + ce, 3), "line": i})
        cur, cs = "", None
    for ch, s, e in zip(al["chars"], al["st"], al["en"]):
        if ch == "[": inside = True; continue
        if ch == "]": inside = False; continue
        if inside: continue
        if ch.isspace(): flush(); continue
        if cs is None: cs = s
        cur += ch; ce = e
    flush()
    d = dur(f"{OUT}/l{i:02d}.mp3"); parts.append((t, i)); t += d + GAP
total = t + 0.6
inputs, filt = [], []
for k, (st, i) in enumerate(parts):
    inputs += ["-i", f"{OUT}/l{i:02d}.mp3"]; filt.append(f"[{k}:a]adelay={int(st*1000)}|{int(st*1000)}[a{k}]")
filt.append("".join(f"[a{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{total:.3f}[o]")
subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[o]", "-ac", "1", "-ar", "44100", f"{OUT}/voice.wav"], check=True)
os.makedirs(f"{ROOT}/src/obshak", exist_ok=True)
json.dump({"total": round(total, 3), "lines": [{"i": i, "s": round(st, 3), "who": WHO[i]} for st, i in parts], "words": words}, open(f"{ROOT}/src/obshak/words.json", "w"), ensure_ascii=False, indent=0)
print("total", round(total, 2), "words", len(words))
