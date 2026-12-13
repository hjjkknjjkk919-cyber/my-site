"""Ella Elige: voice the Spanish script with Chatterbox Multilingual, cloned from public/audio/ella/voice_ref_voz3.mp3
(a synthetic voice designed in ElevenLabs Voice Design, no real person). Line by line, then joined with pauses.
Usage (inside the tts venv): python scripts/ella_voice_cb.py SCRIPT_ELLA_EP1.md public/audio/ella/ep1"""
import hashlib, json, os, re, subprocess, sys
import torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

REF = "public/audio/ella/voice_ref_voz3.mp3"
GAP_LINE, GAP_SECTION = 0.35, 0.9

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())

# Entonación por línea: «**TONO:** x» debajo de la línea ES. (exaggeration, cfg_weight)
TONOS = {"firme": (0.7, 0.35), "suave": (0.35, 0.5), "juego": (0.75, 0.3)}


def main(script, outdir):
    items, section = [], ""
    for line in open(script, encoding="utf-8"):
        if line.startswith("## ["):
            section = line[3:].strip()
        m = re.match(r"\*\*ES:\*\* (.+)", line.strip())
        if m:
            items.append([section, m.group(1).strip(), None])
        tm = re.match(r"\*\*TONO:\*\* (\w+)", line.strip())
        if tm and items:
            items[-1][2] = tm.group(1)
    lines = f"{outdir}/lines_cb"
    os.makedirs(lines, exist_ok=True)
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    t, timings, parts, prev = 0.0, [], [], None
    for i, (sec, text, tono) in enumerate(items):
        ex, cfg = TONOS.get(tono, (0.5, 0.4))
        h = hashlib.sha1((text + (f"|{tono}" if tono else "")).encode()).hexdigest()[:12]  # caché por texto: solo se vocalizan líneas nuevas o cambiadas
        wav, mp3 = f"{lines}/{h}.wav", f"{lines}/{h}.mp3"
        if not os.path.exists(mp3):
            w = model.generate(text.replace("«", "").replace("»", ""), language_id="es", audio_prompt_path=REF, exaggeration=ex, cfg_weight=cfg)
            ta.save(wav, w, model.sr)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ar", "48000", "-b:a", "160k", mp3], check=True)
            os.remove(wav)
            print(f"{i+1}/{len(items)}", flush=True)
        if prev is not None:
            gap = GAP_SECTION if sec != prev else GAP_LINE
            parts.append(("gap", gap)); t += gap
        d = dur(mp3)
        timings.append({"i": i, "section": sec, "text": text, "start": round(t, 3), "end": round(t + d, 3)})
        parts.append(("file", mp3)); t += d; prev = sec
    lst = f"{outdir}/concat_cb.txt"
    with open(lst, "w") as f:
        for kind, v in parts:
            if kind == "file":
                f.write(f"file '{os.path.abspath(v)}'\n")
            else:
                s = f"{lines}/sil_{int(v*1000)}.mp3"
                if not os.path.exists(s):
                    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", str(v), "-b:a", "160k", s], check=True)
                f.write(f"file '{os.path.abspath(s)}'\n")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-b:a", "160k", f"{outdir}/voice.mp3"], check=True)
    json.dump({"voice": "voz3 (Chatterbox clone)", "total": round(t, 3), "lines": timings}, open(f"{outdir}/timings.json", "w"), ensure_ascii=False, indent=1)
    print("DONE", len(items), "lines,", round(t / 60, 2), "min")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
