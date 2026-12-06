#!/usr/bin/env python3
"""Пересобрать тайминги src/survival2/beats.ts по фактическим длительностям public/audio/survival2/bNN.mp3.
Текст бита берётся из SURVIVAL2_STORYBOARD.md («- Фраза:»), плашка — из `…` в заголовке бита.
len = dur + хвост (env TAIL, у финала FINAL_TAIL; без TAIL — прежний хвост); start — накопительно; S2_FRAMES пересчитывается."""
import json, os, re, subprocess
SB = open("SURVIVAL2_STORYBOARD.md", encoding="utf-8").read()
src = open("src/survival2/beats.ts", encoding="utf-8").read()
old = json.loads(src[src.index("["):src.rindex("]") + 1])
phr = re.findall(r"- Фраза: (.+)", SB)
heads = re.findall(r"^\d+\. \*\*[^\n]*?`([^`]+)`\s*$", SB, re.M)
assert len(phr) == len(old) == 17
start, out = 0.0, []
for i, b in enumerate(old):
    d = round(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"public/audio/survival2/b{b['n']:02d}.mp3"])), 2)
    tail = float(os.environ["TAIL"]) if os.environ.get("TAIL") else b["len"] - b["dur"]
    if os.environ.get("TAIL") and b["n"] == 17: tail = float(os.environ.get("FINAL_TAIL", "3.0"))
    nb = dict(b, start=round(start, 2), dur=d, len=round(d + tail, 2), text=phr[i])
    # плашки правятся в beats.ts вручную (в раскадровке формат заголовков неоднородный)
    start += nb["len"]; out.append(nb)
secs = round(start, 2)
pre = src[:src.index("export const S2_BEATS")]
open("src/survival2/beats.ts", "w", encoding="utf-8").write(pre + "export const S2_BEATS = " + json.dumps(out, ensure_ascii=False, indent=1) + " as const;\nexport const S2_SECONDS = " + str(secs) + ";\nexport const S2_FRAMES = " + str(round(secs * 30)) + ";\n")
for a, b in zip(old, out):
    ch = {k: (a[k], b[k]) for k in b if a.get(k) != b[k] and k != "start"}
    if ch: print(b["n"], ch)
print("heads", len(heads), "total", secs, round(secs * 30))
