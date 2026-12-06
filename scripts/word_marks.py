#!/usr/bin/env python3
"""Ключевые слова битов (для синхрона SFX и вздрагиваний Макса) → src/survival2/word_marks[_en].json.
S2_LANG=en берёт слова из en_text.json["marks"]. Время — начало слова (whisper small, word_timestamps)."""
import json, os
from faster_whisper import WhisperModel
L = os.environ.get("S2_LANG", "ru")
if L == "en":
    WANT, AUD, OUT, LG = json.load(open("src/survival2/en_text.json", encoding="utf-8"))["marks"], "public/audio/survival2_en", "src/survival2/word_marks_en.json", "en"
else:
    WANT, AUD, OUT, LG = {"2": "моч", "3": "стоп", "9": "взд", "11": "снос", "14": "тропич", "15": "впив", "16": "кнопк"}, "public/audio/survival2", "src/survival2/word_marks.json", "ru"
m = WhisperModel("small", compute_type="int8")
res = {}
for b, w in WANT.items():
    segs, _ = m.transcribe(f"{AUD}/b{int(b):02d}.mp3", language=LG, word_timestamps=True)
    ws = [x for s in segs for x in s.words]
    hit = [x for x in ws if w.lower() in x.word.lower()] or [x for x in ws if w[:3].lower() in x.word.lower()]
    res[b] = round(hit[0].start, 2) if hit else None
    print(b, w, res[b])
old = json.load(open(OUT)) if os.path.exists(OUT) else {}
json.dump({k: (v if v is not None else old.get(k, 0.0)) for k, v in res.items()}, open(OUT, "w"), indent=1)
