#!/usr/bin/env python3
"""Roblox-шортс «Ценник над головой» (40 с): голос одним дублем → public/voice.wav,
пословные тайминги faster-whisper → src/data/words.json, микс → public/audio_mix.wav.
Голос: edge-tts ru-RU-DmitryNeural (+11%, -2Hz); если Bing закрыт сетью — ElevenLabs (голос Димы).
Финал речи подгоняется atempo ровно к 39.7 с. SFX берутся из public/audio/price/."""
import asyncio, json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hyper_audio import post, API  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TMP = ROOT / "out/roblox_tmp"
TMP.mkdir(parents=True, exist_ok=True)
SFXD = ROOT / "public/audio/price"
TEXT = ("В этом мире у каждого над головой горит его точная цена. И любой может купить тебя прямо на улице. "
        "У меня был самый жалкий ценник в городе — один доллар. Меня пытались купить как прислугу каждые пять минут. "
        "Пока я не нашёл в правилах одну гениальную дыру. Раз я стою бакс — я просто выкупил сам себя! "
        "Система зависла — и я получил полный доступ к рынку. Я начал скупать чужие долги и перепродавать их втридорога. "
        "За одну ночь мой баланс пробил миллиард. Я стал самым дорогим человеком на планете. "
        "И ради понта выставил себе максимальную цену. Весь город завидовал мне... "
        "Но в полночь я понял свою главную ошибку. Если у тебя есть цена — всегда найдётся тот, кто заплатит. "
        "Дверь открылась — и за мной пришли новые хозяева. А сколько стоишь ты?")
END = 39.7
# (секунда, файл sfx, громкость dB)
SFX = [(0.0, "s00", -6), (0.0, "s15", -4), (2.5, "s01", -8), (4.5, "s02", -9), (7.0, "s03", -8), (9.5, "s04", -7),
       (12.0, "s05", -7), (14.5, "s06", -5), (19.5, "s08", -7), (29.5, "s12", -6), (32.0, "s13", -5), (37.5, "s15", -2)]


def sh(*a):
    subprocess.run(a, check=True, capture_output=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout)


def voice_raw():
    raw = TMP / "voice_raw.mp3"
    if raw.exists():
        return raw
    try:
        import edge_tts
        asyncio.run(edge_tts.Communicate(TEXT, "ru-RU-DmitryNeural", rate="+11%", pitch="-2Hz").save(str(raw)))
        if raw.stat().st_size < 1000:
            raise RuntimeError("empty")
        print("voice: edge-tts DmitryNeural")
    except Exception as e:  # Bing закрыт сетью → ElevenLabs
        print("edge-tts недоступен:", type(e).__name__, "→ ElevenLabs")
        post(f"{API}/text-to-speech/kwajW3Xh5svCeKU5ky2S?output_format=mp3_44100_128",
             {"text": TEXT, "model_id": "eleven_multilingual_v2",
              "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35, "speed": 1.12}}, raw)
    return raw


def words_of(wav):
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    import numpy as np
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(audio, language="ru", word_timestamps=True, initial_prompt=TEXT, vad_filter=False)
    out = []
    for s in segs:
        for w in s.words:
            t = w.word.strip()
            if re.sub(r"[^\wё]", "", t, flags=re.I):
                out.append({"word": t, "start": round(w.start, 3), "end": round(w.end, 3)})
    return out


if __name__ == "__main__":
    raw = voice_raw()
    # плотный монтаж: режем паузы длиннее 0.18 с, чистим голос
    tight = TMP / "voice_tight.wav"
    sh("ffmpeg", "-y", "-i", str(raw), "-af",
       "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.18:stop_threshold=-45dB,"
       "highpass=f=70,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,loudnorm=I=-15:TP=-1.5",
       "-ar", "48000", "-ac", "1", str(tight))
    w0 = words_of(tight)
    lead = 0.15  # речь стартует на 0.15 с
    speech = w0[-1]["end"] - w0[0]["start"]
    tempo = speech / (END - lead)
    print(f"speech {speech:.2f}s → atempo {tempo:.4f}")
    if not 0.97 <= tempo <= 1.04:
        print("WARN: atempo вне 0.97–1.04, применяю как есть, чтобы финал попал в 39.7 с")
    sh("ffmpeg", "-y", "-ss", str(max(0, w0[0]["start"] - 0.02)), "-i", str(tight), "-af",
       f"atempo={tempo:.5f},adelay={int(lead * 1000)}:all=1,apad=whole_dur=40", "-t", "40", "-ar", "48000", "-ac", "1",
       str(ROOT / "public/voice.wav"))
    words = words_of(ROOT / "public/voice.wav")
    (ROOT / "src/data").mkdir(exist_ok=True)
    (ROOT / "src/data/words.json").write_text(json.dumps(words, ensure_ascii=False, indent=0))
    print(f"words {len(words)}, last end {words[-1]['end']:.2f}s")
    # микс: голос 0 dB, фонк -19 dB с дакингом по голосу, SFX
    ins = ["-i", str(ROOT / "public/voice.wav"), "-stream_loop", "-1", "-i", str(SFXD / "sfx_phonk.mp3")]
    fl = ["[0:a]asplit=2[v][sc]", "[1:a]atrim=0:37.5,volume=-11dB,afade=t=in:d=0.3,afade=t=out:st=37.2:d=0.3[bed0]",
          "[bed0][sc]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=250[bed]"]
    mix = ["[v]", "[bed]"]
    for i, (t, n, db) in enumerate(SFX):
        ins += ["-i", str(SFXD / f"sfx_{n}.mp3")]
        fl.append(f"[{i + 2}:a]volume={db}dB,adelay={int(t * 1000)}:all=1[x{i}]")
        mix.append(f"[x{i}]")
    fl.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.95[m]")
    sh("ffmpeg", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[m]", "-t", "40", "-ar", "48000", "-ac", "2",
       str(ROOT / "public/audio_mix.wav"))
    print("mix ok")
