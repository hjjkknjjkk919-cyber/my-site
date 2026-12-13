"""Ella Elige: voice the Spanish script with es-US-PalomaNeural (edge-tts), line by line, then join with pauses.
Usage: python3 scripts/ella_voice.py SCRIPT_ELLA_EP1.md public/audio/ella/ep1
Writes lines/NNN.mp3, voice.mp3 and timings.json (start/end of every line, section names)."""
import json, re, subprocess, sys, os, asyncio
import edge_tts

VOICE, RATE = "es-US-PalomaNeural", "-4%"
GAP_LINE, GAP_SECTION = 0.35, 0.9

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())

async def say(text, out):
    await edge_tts.Communicate(text, VOICE, rate=RATE).save(out)

def main(script, outdir):
    items, section = [], ""
    for line in open(script, encoding="utf-8"):
        if line.startswith("## ["):
            section = line[3:].strip()
        m = re.match(r"\*\*ES:\*\* (.+)", line.strip())
        if m:
            items.append((section, m.group(1).strip()))
    os.makedirs(f"{outdir}/lines", exist_ok=True)
    t, timings, parts, prev = 0.0, [], [], None
    for i, (sec, text) in enumerate(items):
        p = f"{outdir}/lines/{i:03d}.mp3"
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            asyncio.run(say(text, p))
        if prev is not None:
            gap = GAP_SECTION if sec != prev else GAP_LINE
            parts.append(("gap", gap)); t += gap
        d = dur(p)
        timings.append({"i": i, "section": sec, "text": text, "start": round(t, 3), "end": round(t + d, 3)})
        parts.append(("file", p)); t += d; prev = sec
    # build concat with silences
    lst = f"{outdir}/concat.txt"
    with open(lst, "w") as f:
        for kind, v in parts:
            if kind == "file":
                f.write(f"file '{os.path.abspath(v)}'\n")
            else:
                s = f"{outdir}/lines/sil_{int(v*1000)}.mp3"
                if not os.path.exists(s):
                    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(v), "-b:a", "48k", s], check=True)
                f.write(f"file '{os.path.abspath(s)}'\n")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ar", "48000", "-b:a", "128k", f"{outdir}/voice.mp3"], check=True)
    json.dump({"voice": VOICE, "rate": RATE, "total": round(t, 3), "lines": timings}, open(f"{outdir}/timings.json", "w"), ensure_ascii=False, indent=1)
    print(len(items), "lines,", round(t / 60, 2), "min")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
