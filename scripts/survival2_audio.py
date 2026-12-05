#!/usr/bin/env python3
"""SURVIVAL2 narration: ElevenLabs, диктор Сергей Лебедев (XuEV9VY3VUASYgJVNBh0), eleven_v3.
Весь текст — ОДНИМ монологом (LESSONS.md «Звук»), затем режется на 17 битов по таймстемпам символов.
Реплики берутся дословно из SURVIVAL2_STORYBOARD.md. После — python3 scripts/survival2_rebuild_beats.py."""
import base64, json, os, re, subprocess, time, urllib.request
OUT = "public/audio/survival2"
VOICE = "XuEV9VY3VUASYgJVNBh0"  # Sergey Lebedev
text = open("SURVIVAL2_STORYBOARD.md", encoding="utf-8").read()
lines = [l.replace("[", "").replace("]", "") for l in re.findall(r"- Фраза: (.+)", text)]
assert len(lines) == 17
mono = " ".join(lines)
starts, p = [], 0
for l in lines:
    starts.append(p); p += len(l) + 1

def tts():
    body = {"text": mono, "model_id": "eleven_v3", "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}
    for k in range(4):
        try:
            req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
                                         data=json.dumps(body).encode(), headers={"xi-api-key": os.environ.get("XI_API_KEY", "dummy"), "Content-Type": "application/json"})
            return json.loads(urllib.request.urlopen(req, timeout=600).read())
        except Exception as e:
            print("retry", k, e); time.sleep(10 * (k + 1))
    raise SystemExit("ElevenLabs unreachable")

r = tts()
raw = f"{OUT}/raw_mono.mp3"
open(raw, "wb").write(base64.b64decode(r["audio_base64"]))
al = r.get("normalized_alignment") or r["alignment"]
chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
assert "".join(chars) == mono, "alignment text differs from input"
total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", raw]))
cuts = [0.0]
for i in range(1, 17):
    a = en[starts[i] - 2]  # последний символ предыдущей реплики
    b = st[starts[i]]      # первый символ следующей
    cuts.append((a + b) / 2)
cuts.append(total)
af = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5"
res = []
for i in range(17):
    fin = f"{OUT}/b{i + 1:02d}.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ss", f"{cuts[i]:.3f}", "-to", f"{cuts[i + 1]:.3f}", "-af", af, "-ar", "44100", "-b:a", "192k", fin], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", fin]))
    res.append({"beat": i + 1, "dur": round(d, 2)}); print(f"b{i + 1:02d} {d:.2f}s")
os.remove(raw)
json.dump(res, open(f"{OUT}/durations.json", "w"), indent=1)
print("total", round(sum(x["dur"] for x in res), 2))
