#!/usr/bin/env python3
"""SURVIVAL2 — саунд-дизайн («полный саунд-дизайн», мастер-промпт, блок 2).

1) Собирает 20 звуков (+2 для финала) в public/sfx/ — WAV 44100 Гц стерео.
   Порядок источников: локальные библиотеки (public/audio/sfx/openverse — CC0, Earshot — CC0)
   → ElevenLabs sound-generation (кэш в SFX_CACHE) → синтез numpy (удар СТОП, тикание, сердце, SOS, гул).
   Громкость запекается: эмбиенты loudnorm −23 LUFS (≈ −18..−15 дБ ниже пика голоса), SFX −16 LUFS (≈ −12..−8 дБ), голос −14 LUFS.
2) Пишет план реплик src/survival2/sfx_cues.json (секунды от начала ролика) по таймингам src/survival2/beats.ts.
   Композиция читает его сама: громкость × 0.63 (−4 дБ) пока звучит голос, бит 3 и бит 17 — тишина эмбиентов.
3) Офлайн-сведение (ffmpeg): research_output/s2_sfx_only.wav и s2_full_mix.wav + volumedetect.
Запуск: python3 scripts/build_sfx.py [--no-build] [--no-mix]
"""
import json, os, re, subprocess, sys, urllib.request
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
OUT = "public/sfx"
OV = "public/audio/sfx/openverse"
EAR = os.environ.get("EARSHOT", "/tmp/claude-0/s/927878773903/scratchpad/dl_earshot/x/earshot")
CACHE = os.environ.get("SFX_CACHE", "/tmp/claude-0/s/927878773903/scratchpad/sfxgen")
AMB_LUFS, SFX_LUFS = -23, -16
DUCK = 0.63  # −4 дБ под голосом
S2_LANG = os.environ.get("S2_LANG", "ru")  # en: тайминги beats_en.ts, голос survival2_en, план sfx_cues_en.json
SUF = "_en" if S2_LANG == "en" else ""
rng = np.random.default_rng(17)

def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

def norm(src, dst, lufs, extra=""):
    """Обрезка/фильтры + loudnorm, на выходе 44.1 кГц стерео WAV."""
    lim = 0.2 if lufs <= -20 else 0.45  # потолок: эмбиент −14 dBFS, SFX −7 dBFS (запас под голос с пиком −3 dBFS)
    af = (extra + "," if extra else "") + f"loudnorm=I={lufs}:TP=-1.5:LRA=11,alimiter=limit={lim}:attack=1:release=50:level=disabled"
    ff("-i", src, "-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", dst)

def local(name, src, lufs, ss=0.0, t=None, fade=0.3, extra=""):
    tt = t or dur(src) - ss
    flt = f"atrim={ss}:{ss + tt},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={max(0, tt - fade)}:d={fade}"
    norm(src, f"{OUT}/{name}", lufs, flt + ("," + extra if extra else ""))

def eleven(key, prompt, seconds):
    """ElevenLabs sound-generation (прокси подставляет ключ). Кэш, чтобы не тратить кредиты повторно."""
    os.makedirs(CACHE, exist_ok=True)
    p = f"{CACHE}/{key}.mp3"
    if not os.path.exists(p):
        body = json.dumps({"text": prompt, "duration_seconds": seconds, "prompt_influence": 0.6}).encode()
        req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=body,
                                     headers={"xi-api-key": os.environ.get("XI_API_KEY", "dummy"), "Content-Type": "application/json"})
        open(p, "wb").write(urllib.request.urlopen(req, timeout=180).read())
    return p

def write(name, x, lufs):
    """Синтез → stereo int16 → loudnorm."""
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    x = x / (np.abs(x).max() + 1e-9) * 0.9
    tmp = f"{CACHE}/_{name}"
    os.makedirs(CACHE, exist_ok=True)
    wavfile.write(tmp, SR, (x * 32767).astype(np.int16))
    norm(tmp, f"{OUT}/{name}", lufs)

def lp(x, f, o=4):
    return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)

def hp(x, f, o=2):
    return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)

def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

# ---------- синтез ----------
def stop_impact():
    """Басовый дроп 90→32 Гц + металлический удар (негармонические партиалы) + щелчок шума."""
    n = int(SR * 2.2); t = np.arange(n) / SR
    f = 32 + 58 * np.exp(-t / 0.35)
    bass = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.9) * np.minimum(1, t / 0.004)
    bass = np.tanh(bass * 2.2)
    metal = sum(np.sin(2 * np.pi * fr * t + rng.random() * 6) * np.exp(-t / dc) * g
                for fr, dc, g in [(311, .55, 1), (743, .38, .7), (1187, .28, .55), (1873, .2, .45), (2741, .12, .35), (4129, .07, .25)])
    click = hp(rng.normal(0, 1, n), 1500) * env(n, 0.0005, 0.018)
    return 1.0 * bass + 0.35 * metal + 0.5 * click

def tick(seconds=9.0, bpm=120):
    """Тикание таймера: короткий щелчок «тик-так» (два тона)."""
    n = int(SR * seconds); x = np.zeros(n)
    k = int(SR * 0.04)
    for i, s in enumerate(range(0, n - k, int(SR * 60 / bpm))):
        tt = np.arange(k) / SR
        fr = 2900 if i % 2 == 0 else 2300
        x[s:s + k] += (np.sin(2 * np.pi * fr * tt) + 0.6 * hp(rng.normal(0, 1, k), 3000)) * np.exp(-tt / 0.006)
    return x

def beat(n, s, depth=1.0, low=55):
    """Один «лаб-даб» удар сердца, начало s отсчётов."""
    x = np.zeros(n)
    for off, g, f0 in [(0, 1.0, low), (int(SR * 0.13), 0.7, low * 1.25)]:
        k = int(SR * 0.22); tt = np.arange(k) / SR
        a = s + off
        if a + k > n:
            continue
        x[a:a + k] += g * depth * np.sin(2 * np.pi * (f0 + 30 * np.exp(-tt / 0.03)) * tt) * env(k, 0.004, 0.06)
    return x

def heartbeat_panic(seconds=7.0, bpm=165):
    """Паническое сердце 165 BPM + писк SOS (· · · — — — · · ·) тихо сверху."""
    n = int(SR * seconds); x = np.zeros(n)
    for s in range(0, n, int(SR * 60 / bpm)):
        x += beat(n, s)
    x = np.tanh(lp(x, 160) * 3)
    sos = np.zeros(n); u = 0.09; pos = int(SR * 0.5)
    for sym in "...---...":
        L = int(SR * (u if sym == "." else 3 * u)); tt = np.arange(L) / SR
        if pos + L < n:
            sos[pos:pos + L] = np.sin(2 * np.pi * 1180 * tt) * np.minimum(1, np.minimum(tt, L / SR - tt) / 0.005)
        pos += L + int(SR * u)
    return x + 0.16 * sos

def heartbeat_deep():
    n = int(SR * 2.4)
    return np.tanh(lp(beat(n, int(SR * 0.05), low=42), 120) * 2.5)

def low_drone(seconds=7.0):
    n = int(SR * seconds); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t + p) * g for f, p, g in [(41, 0, 1), (61.7, 1, .5), (82.3, 2, .3), (123.6, .5, .12)])
    x = x * (0.85 + 0.15 * np.sin(2 * np.pi * 0.23 * t)) + 0.15 * lp(rng.normal(0, 1, n), 200)
    return x * np.minimum(1, t / 1.2) * np.minimum(1, (seconds - t) / 1.5)

def tension_rise(seconds):
    """Нагнетание: гул 38→76 Гц и шумовая «волна» растут к концу (громкость ×4 к кнопке SOS)."""
    n = int(SR * seconds); t = np.arange(n) / SR; k = t / seconds
    f = 38 * 2 ** k
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) + 0.25 * np.sin(2 * np.pi * np.cumsum(f * 2.02) / SR)
    x = x + 0.35 * (lp(rng.normal(0, 1, n), 300) * (1 - k) + lp(rng.normal(0, 1, n), 1600) * k)
    return x * (0.25 + 0.75 * k ** 1.6) * np.minimum(1, t / 1.5) * np.minimum(1, (seconds - t) / 0.4)

# ---------- сборка 20 файлов ----------
def build():
    os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
    A, S = AMB_LUFS, SFX_LUFS
    # 1 океан днём: волны + лёгкий ветер
    ff("-i", f"{OV}/waves_1.mp3", "-i", "public/audio/sfx/wind_light.mp3", "-filter_complex",
       "[0:a]atrim=0:30,asetpts=PTS-STARTPTS[a];[1:a]atrim=0:30,asetpts=PTS-STARTPTS,volume=0.35[b];[a][b]amix=2:duration=first:normalize=0", f"{CACHE}/ocean.wav")
    local("amb_ocean_day.wav", f"{CACHE}/ocean.wav", A, fade=1.0)
    local("sfx_seagulls.wav", eleven("seagulls", "seagulls crying over a calm tropical beach, a few gulls, distant surf", 8), S - 3, fade=1.0)
    # 3 ночные джунгли: насекомые + ночной лес
    ff("-i", f"{OV}/jungle_night_2.mp3", "-i", f"{OV}/crickets_1.mp3", "-filter_complex",
       "[0:a]atrim=0:34,asetpts=PTS-STARTPTS[a];[1:a]atrim=0:34,asetpts=PTS-STARTPTS,volume=0.6[b];[a][b]amix=2:duration=first:normalize=0", f"{CACHE}/jungle.wav")
    local("amb_jungle_night.wav", f"{CACHE}/jungle.wav", A, fade=1.0)
    local("amb_campfire.wav", f"{OV}/fire_1.mp3", A, t=34, fade=1.0)
    local("sfx_leaves_rustle.wav", f"{OV}/leaves_rustle_2.mp3", S - 2)
    local("sfx_boat_away.wav", eleven("boat_away", "small motor boat engine driving away across the sea, fading into the distance", 5), S - 1, fade=1.5)
    local("sfx_bottle_gulp.wav", f"{OV}/gulp_1.mp3", S, t=min(2.5, dur(f"{OV}/gulp_1.mp3")))
    write("sfx_stop_impact.wav", stop_impact(), -13)
    local("sfx_paper_flip.wav", f"{EAR}/Papers/Page Flip A.wav", S)
    local("sfx_pencil_draw.wav", eleven("pencil", "pencil quickly drawing and scribbling on notebook paper, close up", 4), S - 2)
    local("sfx_water_drops.wav", f"{EAR}/Water/Water Drips.wav", S - 1, t=min(4.0, dur(f"{EAR}/Water/Water Drips.wav")))
    local("sfx_bark_and_larvae.wav", eleven("bark", "tearing dry tree bark by hand, then a wet squishy crunch of insect larvae", 3.5), S)
    local("sfx_sizzle_fire.wav", eleven("sizzle", "food sizzling on a hot stone over a campfire, crackling fat", 4), S - 1)
    local("sfx_wood_stakes.wav", eleven("stakes", "sharpening wooden stakes with a knife and hammering them into soil, three hits", 3.5), S)
    local("sfx_snake_hiss_whack.wav", eleven("hiss_whack", "angry snake hissing, then a heavy wooden stick whacks the ground hard", 3), S)
    write("sfx_timer_tick.wav", tick(), S - 3)
    # 17 шторм: ливень + сильный ветер
    ff("-i", f"{OV}/rain_heavy_1.mp3", "-i", "public/audio/sfx/wind_strong.mp3", "-filter_complex",
       "[0:a]atrim=0:22,asetpts=PTS-STARTPTS[a];[1:a]atrim=0:22,asetpts=PTS-STARTPTS,volume=0.5[b];[a][b]amix=2:duration=first:normalize=0", f"{CACHE}/storm.wav")
    local("amb_storm_rain.wav", f"{CACHE}/storm.wav", A + 1, fade=1.0)
    # 18 гром + шипение гаснущего костра
    ff("-i", f"{OV}/thunder_1.mp3", "-i", f"{OV}/fire_hiss_1.mp3", "-i", f"{OV}/splash_1.mp3", "-filter_complex",
       "[0:a]atrim=0:5,asetpts=PTS-STARTPTS[a];[1:a]adelay=900|900,volume=1.4[b];[2:a]atrim=0:1.5,adelay=800|800,volume=0.5[c];[a][b][c]amix=3:duration=first:normalize=0", f"{CACHE}/thunder.wav")
    local("sfx_thunder_and_extinguish.wav", f"{CACHE}/thunder.wav", S + 2, fade=1.2)
    local("sfx_snake_bite.wav", eleven("bite", "snake strike: fast lunge whoosh and a sharp bite into a leg, short", 1.5), S + 1)
    write("sfx_heartbeat_panic.wav", heartbeat_panic(), S - 1)
    # финал (бит 17): один глубокий удар сердца + низкий гул
    write("sfx_heartbeat_deep.wav", heartbeat_deep(), S - 2)
    write("amb_low_drone.wav", low_drone(), A)
    B = {b["n"]: b for b in beats()}
    write(f"amb_tension_rise{SUF}.wav", tension_rise(B[16]["start"] + B[16]["len"] - B[13]["start"]), A)

# ---------- план реплик ----------
def beats():
    s = open(f"src/survival2/beats{SUF}.ts", encoding="utf-8").read()
    return json.loads(re.search(r"S2_BEATS = (\[.*?\n\]);?", s, re.S).group(1))

def cues():
    B = {b["n"]: b for b in beats()}
    MK = json.load(open(f"src/survival2/word_marks{SUF}.json"))  # секунды ключевых слов внутри бита
    st = lambda n, d=0.0: round(B[n]["start"] + d, 3)
    end = lambda n: round(B[n]["start"] + B[n]["len"], 3)
    c = []
    def add(file, t, length=None, vol=1.0, loop=False, duck=True):
        c.append(dict(file=file, start=t, len=round(length if length else dur(f"{OUT}/{file}"), 3), vol=vol, loop=loop, duck=duck))
    # биты 1–2: день у моря
    add("amb_ocean_day.wav", 0, end(2), 1.0, True)
    add("sfx_seagulls.wav", 0.2, None, 0.8)
    add("sfx_boat_away.wav", 0.0, None, 0.9)
    add("sfx_leaves_rustle.wav", st(2, 0.6), None, 0.7)
    add("sfx_bottle_gulp.wav", st(2, MK["2"] - 1.0), None, 1.0)
    # бит 3: полная тишина + удар ровно на «СТОП»
    add("sfx_stop_impact.wav", st(3), None, 0.55, duck=False)
    # тетрадь: перелист на каждый лист (карандаш убран по просьбе пользователя), детали по темам
    for n, k in [(4, 2), (5, 2), (8, 2), (10, 2), (12, 2)]:
        for j in range(k):
            t0 = st(n, j * B[n]["len"] / k)
            add("sfx_paper_flip.wav", t0, None, 0.9)
    add("sfx_water_drops.wav", st(5, 1.2), None, 0.8)
    add("sfx_sizzle_fire.wav", st(8, 0.8), None, 0.8)
    add("sfx_wood_stakes.wav", st(10, 1.0), None, 0.9)
    add("sfx_leaves_rustle.wav", st(10, 4.6), None, 0.6)
    add("sfx_timer_tick.wav", st(12, 0.3), B[12]["len"] - 0.3, 0.7, True)
    # ночь у костра: 6, 7, 9, 11, 13
    for n in (6, 7, 9, 11, 13):
        add("amb_jungle_night.wav", st(n), B[n]["len"], 1.0, True)
        add("amb_campfire.wav", st(n), B[n]["len"], 0.9, True)
    add("sfx_leaves_rustle.wav", st(6, 0.4), None, 0.6)
    add("sfx_bark_and_larvae.wav", st(7, 0.5), None, 1.0)
    add("sfx_leaves_rustle.wav", st(11, 0.1), None, 0.7)
    add("sfx_snake_hiss_whack.wav", st(11, max(0.2, MK["11"] - 1.8)), None, 1.0)
    # 14 гроза, 15 укус, 16 паника
    add("amb_storm_rain.wav", st(14), end(16) - st(14), 1.0, True)
    add("sfx_thunder_and_extinguish.wav", st(14, MK["14"]), None, 0.6, duck=False)
    add(f"amb_tension_rise{SUF}.wav", st(13), end(16) - st(13), 0.9)  # нагнетание: низкий гул нарастает от шестой ночи к кнопке SOS
    add("sfx_snake_bite.wav", st(15, MK["15"] - 0.15), None, 0.6, duck=False)
    add("sfx_heartbeat_panic.wav", st(16), B[16]["len"], 0.9, True)
    # 17: срез в тишину, один глубокий удар и низкий гул
    add("sfx_heartbeat_deep.wav", st(17, 0.05), None, 0.6, duck=False)
    add("amb_low_drone.wav", st(17), B[17]["len"], 0.8)
    voice = [[round(b["start"], 3), round(b["start"] + b["dur"], 3)] for b in B.values()]
    total = round(sum(b["len"] for b in B.values()), 3)
    plan = dict(duck=DUCK, total=total, voice=voice, cues=c)
    json.dump(plan, open(f"src/survival2/sfx_cues{SUF}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return plan, B

# ---------- офлайн-сведение и volumedetect ----------
def duck_expr(voice, vol, ramp=0.08):
    parts = "+".join(f"clip((t-{a - ramp})/{ramp},0,1)*clip(({b + ramp}-t)/{ramp},0,1)" for a, b in voice)
    return f"{vol}*(1-{1 - DUCK:.3f}*min(1,{parts}))"

def mix(plan, B):
    os.makedirs("research_output", exist_ok=True)
    ins, fl = [], []
    for i, q in enumerate(plan["cues"]):
        if q["loop"]:
            ins += ["-stream_loop", "-1"]
        ins += ["-i", f"{OUT}/{q['file']}"]
        ms = int(q["start"] * 1000)
        v = duck_expr(plan["voice"], q["vol"]) if q["duck"] else str(q["vol"])
        # громкость считается по времени ролика (после adelay), поэтому сначала задержка
        fl.append(f"[{i}:a]atrim=0:{q['len']},asetpts=PTS-STARTPTS,afade=t=out:st={max(0, q['len'] - 0.15)}:d=0.15,"
                  f"adelay={ms}|{ms},volume='{v}':eval=frame[s{i}]")
    n = len(plan["cues"])
    fl.append("".join(f"[s{i}]" for i in range(n)) + f"amix=inputs={n}:duration=longest:normalize=0,atrim=0:{plan['total']},apad=whole_dur={plan['total']}[sfx]")
    ff(*ins, "-filter_complex", ";".join(fl), "-map", "[sfx]", "-ar", str(SR), "-ac", "2", f"research_output/s2{SUF}_sfx_only.wav")
    vins, vfl = [], []
    for j, (n_, b) in enumerate(sorted(B.items())):
        vins += ["-i", f"public/audio/survival2{SUF}/b{n_:02d}.mp3"]
        ms = int(b["start"] * 1000)
        vfl.append(f"[{j + 1}:a]adelay={ms}|{ms}[v{j}]")
    k = len(B)
    vfl.append("".join(f"[v{j}]" for j in range(k)) + f"amix=inputs={k}:duration=longest:normalize=0,pan=stereo|c0=c0|c1=c0[vo]")
    vfl.append("[0:a][vo]amix=inputs=2:duration=first:normalize=0[out]")
    ff("-i", f"research_output/s2{SUF}_sfx_only.wav", *vins, "-filter_complex", ";".join(vfl), "-map", "[out]", f"research_output/s2{SUF}_full_mix.wav")
    for p in (f"research_output/s2{SUF}_sfx_only.wav", f"research_output/s2{SUF}_full_mix.wav"):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "volumedetect,ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
        mv = re.search(r"mean_volume: (\S+) dB", r).group(1); xv = re.search(r"max_volume: (\S+) dB", r).group(1)
        il = re.findall(r"I:\s+(-?\d+\.\d) LUFS", r)[-1]
        print(f"{os.path.basename(p)}: mean {mv} dB, max {xv} dB, integrated {il} LUFS")

if __name__ == "__main__":
    if "--no-build" not in sys.argv and S2_LANG == "en":
        B0 = {b["n"]: b for b in beats()}
        write("amb_tension_rise_en.wav", tension_rise(B0[16]["start"] + B0[16]["len"] - B0[13]["start"]), AMB_LUFS)
    elif "--no-build" not in sys.argv:
        build()
        print("built", len(os.listdir(OUT)), "files in", OUT)
    plan, B = cues()
    print("cues", len(plan["cues"]), "total", plan["total"])
    if "--no-mix" not in sys.argv:
        mix(plan, B)
