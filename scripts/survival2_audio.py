#!/usr/bin/env python3
"""SURVIVAL2 narration: ru-RU-DmitryNeural, rate +13%, pitch -2Hz. Lines are read verbatim from SURVIVAL2_STORYBOARD.md."""
import asyncio, os, re, ssl, subprocess, json, sys
import edge_tts, edge_tts.communicate as c
CA = "/root/.ccr/ca-bundle.crt"
if os.path.exists(CA):
    c.SSL_CTX = ssl.create_default_context(cafile=CA)
OUT = "public/audio/survival2"
SLOTS_MS = [2800,3000,2000,5200,5000,5000,5000,6500,5500,7000,5000,10000,5000,5500,5500,5500,6500]
text = open("SURVIVAL2_STORYBOARD.md", encoding="utf-8").read()
lines = [l.replace("[", "").replace("]", "") for l in re.findall(r"- Фраза: (.+)", text)]
assert len(lines) == 17
async def one(i, t):
    raw = f"{OUT}/raw_{i:02d}.mp3"; fin = f"{OUT}/b{i:02d}.mp3"
    for k in range(5):
        try:
            await edge_tts.Communicate(t, "ru-RU-DmitryNeural", rate="+13%", pitch="-2Hz", proxy=os.environ.get("HTTPS_PROXY")).save(raw); break
        except Exception as e:
            print("retry", i, k, type(e).__name__); await asyncio.sleep(4*(k+1))
    else:
        raise SystemExit(f"beat {i}: edge-tts unreachable")
    subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af","silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",fin],check=True)
    os.remove(raw)
    d = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",fin]))
    return d
async def main():
    res = []
    for i, t in enumerate(lines, 1):
        d = await one(i, t); slot = SLOTS_MS[i-1]/1000
        res.append({"beat": i, "dur": round(d,2), "slot": slot, "over": round(d-slot,2)})
        print(f"b{i:02d} dur={d:.2f}s slot={slot:.2f}s {'OVER' if d>slot else 'ok'}")
    json.dump(res, open(f"{OUT}/durations.json","w"), indent=1)
asyncio.run(main())
