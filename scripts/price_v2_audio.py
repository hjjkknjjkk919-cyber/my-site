#!/usr/bin/env python3
"""«Ценник» v2 (price_tag_v2): 16 реплик Omin (eleven_v3, эмоции) → public/voice.wav, старты реплик → src/data/lines.json
(план N композиции начинается с реплики N), пословные тайминги → src/data/words.json, микс → public/audio_mix.wav.
Запуск: python3 scripts/roblox_audio2.py [номера реплик для перегенерации]"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hyper_audio import post, API  # noqa: E402
from price_v2_script import LINES as _L  # noqa: E402
VOICE = "ZleKRMCJL4E5Uc5viWNH"  # Omin (edge-tts DmitryNeural заблокирован в облаке)
TAGS = ["[excited]", "[playful]", "[sighs, deadpan]", "[annoyed]", "[fast, laughing]", "[curious, mischievously]", "[thoughtful]",
        "[shouting, happy]", "[amazed]", "[smug]", "[laughing]", "[laughing, smug]", "[proud, slowing down]", "[confused, then scared]",
        "[whispers, scared]", "[whispering, to the viewer]"]
LINES = list(zip(TAGS, _L))

ROOT = Path(__file__).resolve().parent.parent
TMP = ROOT / "out/price_v2_tmp"
TMP.mkdir(parents=True, exist_ok=True)
SFXD = ROOT / "public/audio/price"
GAP, LEAD, TAIL, TEMPO = 0.05, 0.1, 0.6, 1.15
# звук на старте плана N (sfx_sNN): саб-удар, искры, смех+купюра, сердце, монета, писк терминала, замок+бас, купюры,
# касса+мотор, оркестр+монеты, счётчик, удар коленей, гром+сирена, стук+кейс, писк+дыхание, саб-дроп
SFX_DB = [-6, -8, -10, -8, -7, -7, -5, -9, -7, -6, -9, -8, -6, -5, -7, -2]
SFX_OFF = {5: 4.2}  # писк терминала — в момент касания монетой (кадр «даже себя»)


def sh(*a):
    subprocess.run(a, check=True, capture_output=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)


def tts(i):
    fin = TMP / f"l{i:02d}.wav"
    if fin.exists() and str(i) not in ONLY:
        return
    raw = TMP / f"l{i:02d}.mp3"
    tag, text = LINES[i]
    post(f"{API}/text-to-speech/{VOICE}?output_format=mp3_44100_128", {"text": f"{tag} {text}", "model_id": "eleven_v3", "voice_settings": {"stability": 0.5}}, raw)
    # обрезка тишины по краям, внутренние паузы длиннее 0.35 с ужимаем
    sh("ffmpeg", "-y", "-i", str(raw), "-af",
       "silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,"
       "silenceremove=stop_periods=-1:stop_duration=0.35:stop_threshold=-42dB,highpass=f=70,acompressor=threshold=-18dB:ratio=3:attack=5:release=80",
       "-ar", "48000", "-ac", "1", str(fin))


def words_of(wav, prompt):
    import numpy as np
    from faster_whisper import WhisperModel
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    m = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(audio, language="ru", word_timestamps=True, initial_prompt=prompt)
    out = []
    for s in segs:
        for w in s.words:
            t = w.word.strip()
            if any(ch.isalnum() for ch in t):
                out.append({"word": t, "start": round(w.start, 3), "end": round(w.end, 3)})
    return out


if __name__ == "__main__":
    ONLY = set(sys.argv[1:])
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(tts, range(len(LINES))))
    for i in range(len(LINES)):  # темп как в эталонах (~3 сл/с), высота голоса сохраняется
        sh("ffmpeg", "-y", "-i", str(TMP / f"l{i:02d}.wav"), "-af", f"atempo={TEMPO}", str(TMP / f"t{i:02d}.wav"))
    d = [dur(TMP / f"t{i:02d}.wav") for i in range(len(LINES))]
    starts, t = [], LEAD
    for x in d:
        starts.append(round(t, 3))
        t += x + GAP
    total = round(t - GAP + TAIL, 3)
    print("lines:", " ".join(f"{x:.1f}" for x in d), f"| total {total:.2f}s")
    # склейка голоса
    ins, fl = [], []
    for i in range(len(LINES)):
        ins += ["-i", str(TMP / f"t{i:02d}.wav")]
        fl.append(f"[{i}:a]adelay={int(starts[i] * 1000)}:all=1[a{i}]")
    fl.append("".join(f"[a{i}]" for i in range(len(LINES))) + f"amix=inputs={len(LINES)}:normalize=0:duration=longest,apad=whole_dur={total},loudnorm=I=-14:TP=-1.5[v]")
    sh("ffmpeg", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[v]", "-t", str(total), "-ar", "48000", "-ac", "1", str(ROOT / "public/price_v2/voice.wav"))
    (ROOT / "src/data").mkdir(exist_ok=True)
    (ROOT / "src/data/v2_lines.json").write_text(json.dumps({"starts": starts, "total": total}))
    raw = words_of(ROOT / "public/price_v2/voice.wav", " ".join(l for _, l in LINES).replace("[slow, creepy] ", ""))
    # текст субтитров — из сценария, время — от whisper через побуквенное выравнивание (difflib)
    import difflib, re
    norm = lambda t: re.sub(r"[^а-яёa-z0-9]", "", t.lower().replace("ё", "е"))
    wc, wt = [], []  # буквы whisper и их время
    for w in raw:
        n = norm(w["word"])
        for k, ch in enumerate(n):
            wc.append(ch)
            wt.append(w["start"] + (w["end"] - w["start"]) * (k + 0.5) / len(n))
    toks = []
    for i, (_, line) in enumerate(LINES):
        for t in re.sub(r"\[[^\]]*\]", " ", line).replace("-", "- ").split():
            if norm(t):
                toks.append((i, t))
    sc, owner = [], []
    for j, (_, t) in enumerate(toks):
        for ch in norm(t):
            sc.append(ch)
            owner.append(j)
    tmap = [None] * len(sc)
    for a, b, n in difflib.SequenceMatcher(None, sc, wc, autojunk=False).get_matching_blocks():
        for k in range(n):
            tmap[a + k] = wt[b + k]
    known = [k for k, v in enumerate(tmap) if v is not None]
    for k in range(len(tmap)):  # дыры — линейная интерполяция между соседями
        if tmap[k] is None:
            lo = max([q for q in known if q < k], default=None)
            hi = min([q for q in known if q > k], default=None)
            tmap[k] = tmap[lo] if hi is None else tmap[hi] if lo is None else tmap[lo] + (tmap[hi] - tmap[lo]) * (k - lo) / (hi - lo)
    words = []
    for j, (li, t) in enumerate(toks):
        ks = [k for k, o in enumerate(owner) if o == j]
        st = max(tmap[ks[0]] - 0.04, starts[li])
        words.append({"word": t.rstrip("-") if t.endswith("-") else t, "start": round(st, 3), "end": round(tmap[ks[-1]] + 0.04, 3), "line": li})
    for j in range(1, len(words)):  # монотонность
        words[j]["start"] = max(words[j]["start"], words[j - 1]["start"] + 0.05)
    (ROOT / "src/data/v2_words.json").write_text(json.dumps(words, ensure_ascii=False, indent=0))
    print(f"words {len(words)}, last end {words[-1]['end']:.2f}s")
    # микс: голос 0 dB + фонк −19 dB с дакингом + SFX по действиям (сцена, сдвиг с, файл, dB)
    SFX = [(0, 0.0, "price/sfx_s00", -6), (3, 1.2, "price/sfx_s02", -10), (4, 0.3, "price_v2/sfx_pigeons", -8), (5, 0.0, "price/sfx_s03", -10),
           (6, 2.2, "price/sfx_s07", -10), (7, 0.0, "price/sfx_s05", -5), (8, 0.0, "price/sfx_s01", -7), (8, 0.3, "price/sfx_s06", -7),
           (9, 1.0, "price/sfx_s10", -11), (10, 1.6, "price_v2/sfx_error", -7), (11, 2.4, "price/sfx_s08", -8), (12, 0.0, "price/sfx_s09", -8),
           (13, 0.0, "price/sfx_s12", -6), (14, 0.0, "price/sfx_s13", -5), (15, 0.0, "price/sfx_s14", -11), (15, d[15] - 1.6, "price/sfx_s15", -2)]
    ins = ["-i", str(ROOT / "public/price_v2/voice.wav"), "-stream_loop", "-1", "-i", str(SFXD / "sfx_phonk.mp3")]
    cut = total - 0.4
    fl = ["[0:a]asplit=2[v][sc]", f"[1:a]atrim=0:{cut:.2f},volume=-11dB,afade=t=in:d=0.3,afade=t=out:st={cut - 0.4:.2f}:d=0.4[bed0]",
          "[bed0][sc]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=250[bed]"]
    mix = ["[v]", "[bed]"]
    for k, (sc, off, fn, db) in enumerate(SFX):
        ins += ["-i", str(ROOT / f"public/audio/{fn}.mp3")]
        fl.append(f"[{k + 2}:a]volume={db}dB,adelay={int((starts[sc] + off) * 1000)}:all=1[x{k}]")
        mix.append(f"[x{k}]")
    fl.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.95[m]")
    sh("ffmpeg", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[m]", "-t", str(total), "-ar", "48000", "-ac", "2", str(ROOT / "public/price_v2/audio_mix.wav"))
    print("mix ok")
