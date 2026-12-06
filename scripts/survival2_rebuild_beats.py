#!/usr/bin/env python3
"""Пересобрать тайминги src/survival2/beats.ts по фактическим длительностям public/audio/survival2/bNN.mp3.
Текст бита берётся из SURVIVAL2_STORYBOARD.md («- Фраза:»), плашка — из `…` в заголовке бита.
len = dur + хвост (env TAIL, у финала FINAL_TAIL; без TAIL — прежний хвост); start — накопительно; S2_FRAMES пересчитывается."""
import json, os, re, subprocess
SB = open("SURVIVAL2_STORYBOARD.md", encoding="utf-8").read()
src = open("src/survival2/beats.ts", encoding="utf-8").read()
S2_LANG = os.environ.get("S2_LANG", "ru")  # en: шаблон — русские биты, текст/плашки из en_text.json, аудио survival2_en → beats_en.ts
AUD, DST = ("public/audio/survival2_en", "src/survival2/beats_en.ts") if S2_LANG == "en" else ("public/audio/survival2", "src/survival2/beats.ts")
old = json.loads(src[src.index("["):src.rindex("]") + 1])
phr = re.findall(r"- Фраза: (.+)", SB)
if S2_LANG == "en":
    EN = json.load(open("src/survival2/en_text.json", encoding="utf-8"))
    phr = EN["phrases"]
    old = [dict(b, badge=EN["badges"][k]) for k, b in enumerate(old)]
heads = re.findall(r"^\d+\. \*\*[^\n]*?`([^`]+)`\s*$", SB, re.M)
assert len(phr) == len(old) == 17
start, out = 0.0, []
for i, b in enumerate(old):
    d = round(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{AUD}/b{b['n']:02d}.mp3"])), 2)
    tail = float(os.environ["TAIL"]) if os.environ.get("TAIL") else b["len"] - b["dur"]
    if os.environ.get("TAIL") and b["n"] == 17: tail = float(os.environ.get("FINAL_TAIL", "3.0"))
    nb = dict(b, start=round(start, 2), dur=d, len=round(d + tail, 2), text=phr[i])
    # плашки правятся в beats.ts вручную (в раскадровке формат заголовков неоднородный)
    start += nb["len"]; out.append(nb)
secs = round(start, 2)
pre = src[:src.index("export const S2_BEATS")]
open(DST, "w", encoding="utf-8").write(pre + "export const S2_BEATS = " + json.dumps(out, ensure_ascii=False, indent=1) + " as const;\nexport const S2_SECONDS = " + str(secs) + ";\nexport const S2_FRAMES = " + str(round(secs * 30)) + ";\n")
for a, b in zip(old, out):
    ch = {k: (a[k], b[k]) for k in b if a.get(k) != b[k] and k != "start"}
    if ch: print(b["n"], ch)
print("heads", len(heads), "total", secs, round(secs * 30))
