#!/usr/bin/env python3
"""MINDSET: музыка (ElevenLabs Music, composition_plan с секциями под тайминг ролика: кульминация 24–30 с)
и SFX (/v1/sound-generation). Музыка → public/audio/mindset/epNN.mp3 (34 с, −15 LUFS, пик −1.5 dBFS),
SFX → public/sfx/mindset/*.mp3 (−18 LUFS, пик −3 dBFS). Кэш сырых ответов — scratchpad; FORCE=1 — заново.
Запуск: python3 scripts/mindset_audio.py [music|sfx] [ep01 ep06 ...]"""
import json, os, subprocess, sys, time, urllib.request

API = "https://api.elevenlabs.io/v1"
RAW = os.environ.get("MS_RAW", "/tmp/claude-0/s/927878773903/scratchpad/mindset/raw")
GLOBAL = ["cinematic", "motivational", "instrumental", "emotional", "epic trailer score", "high quality mix"]
NEG = ["vocals", "lyrics", "singing", "speech", "lo-fi hiss"]
MUSIC = {
    "ep01": [("intro", 8000, ["sparse dark felt piano", "soft ticking clock pulse", "low cold drone", "rainy night mood"]),
             ("build", 8000, ["steady low drums enter", "pulsing cello ostinato", "growing tension"]),
             ("rise", 8000, ["fast string ostinato", "big taiko drums building", "riser into a peak"]),
             ("climax", 6000, ["triumphant epic orchestral hit", "choir", "bright brass", "full drums", "golden victorious"]),
             ("outro", 4000, ["calm warm piano resolution", "long reverb tail", "quiet ending"])],
    "ep06": [("night", 8000, ["starts immediately on the first beat", "soft electric piano chords from the first second", "night ambience", "distant clock ticks"]),
             ("alarm", 8000, ["bright synth arpeggio like an alarm", "light percussion", "morning energy starting"]),
             ("sunrise", 8000, ["sunrise strings swelling", "building drums", "hopeful rising tension"]),
             ("climax", 6000, ["uplifting epic orchestral sunrise", "choir", "big drums", "warm brass"]),
             ("outro", 4000, ["gentle piano resolution", "sustained warm pad until the very end"])],
    "ep10": [("steady", 6000, ["steady heartbeat kick drum", "minimal determined piano", "walking pace"]),
             ("storm", 4000, ["sudden dark storm", "low brass hit", "dissonant tremolo strings", "tense"]),
             ("drive", 7000, ["driving determined percussion returns", "marching rhythm", "pulsing strings"]),
             ("rise", 7000, ["rising epic strings", "taiko drums building to a peak", "riser"]),
             ("climax", 6000, ["victorious epic orchestral climax", "choir", "brass", "full drums"]),
             ("outro", 4000, ["calm piano resolution", "soft reverb", "quiet ending"])],
}
SFX = {
    "boom": ("deep cinematic impact boom with sub bass, short and punchy", 2.0),
    "brick": ("a single heavy clay brick placed on a brick wall, solid thud with a little scrape", 1.0),
    "crumple": ("a sheet of paper quickly crumpled into a ball", 1.0),
    "burst": ("magical golden shimmer burst with bright impact and sparkles, triumphant", 2.5),
    "stamp": ("heavy rubber stamp slammed on a wooden table, punchy", 1.0),
    "whoosh": ("smooth cinematic whoosh transition", 1.2),
    "pop": ("short deep punchy text pop click for a title", 0.6),
    "click": ("light switch clicked off in a quiet room", 0.6),
    "typing": ("fast laptop keyboard typing, continuous", 10.0),
    "alarm": ("digital alarm clock beeping loudly, beep beep beep", 2.0),
    "slap": ("hand slapping the snooze button of an alarm clock, plastic thud", 0.6),
    "thud": ("a head dropping onto a wooden desk, soft heavy thud", 0.8),
    "thunder": ("loud close thunder crack with long rumble and heavy rain", 3.0),
    "crack": ("stone tile cracking and crumbling apart", 1.5),
    "jump": ("quick whoosh of a person jumping", 0.6),
    "smoke": ("fire fizzling out with a steam hiss puff", 1.5),
}

def post(path: str, body: dict, out: str) -> None:
    if os.path.exists(out) and os.path.getsize(out) > 0 and not os.environ.get("FORCE"):
        return
    for k in range(4):
        try:
            req = urllib.request.Request(f"{API}{path}", data=json.dumps(body).encode(),
                                         headers={"xi-api-key": os.environ.get("XI_API_KEY", "dummy"), "Content-Type": "application/json"})
            open(out, "wb").write(urllib.request.urlopen(req, timeout=400).read()); return
        except Exception as e:
            msg = getattr(e, "read", lambda: b"")()[:300]
            print("retry", k, e, msg); time.sleep(6 * (k + 1))
    raise SystemExit(f"ElevenLabs failed: {path}")

def ff(src: str, dst: str, af: str, extra: list[str] | None = None) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, *(extra or []), "-af", af, "-ar", "44100", "-b:a", "192k", dst], check=True)

def music(eps: list[str]) -> None:
    os.makedirs("public/audio/mindset", exist_ok=True)
    for ep in eps:
        raw = f"{RAW}/{ep}_music.mp3"
        plan = {"positive_global_styles": GLOBAL, "negative_global_styles": NEG,
                "sections": [{"section_name": n, "positive_local_styles": st, "negative_local_styles": [], "duration_ms": d, "lines": []} for n, d, st in MUSIC[ep]]}
        post("/music?output_format=mp3_44100_128", {"composition_plan": plan}, raw)
        ff(raw, f"public/audio/mindset/{ep}.mp3", "atrim=0:34,afade=t=out:st=33.3:d=0.7,loudnorm=I=-15:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled")
        print(ep, "music ok")

def sfx(names: list[str]) -> None:
    os.makedirs("public/sfx/mindset", exist_ok=True)
    for n in names:
        text, d = SFX[n]
        raw = f"{RAW}/sfx_{n}.mp3"
        post("/sound-generation?output_format=mp3_44100_128", {"text": text, "duration_seconds": max(0.5, d), "prompt_influence": 0.5}, raw)
        ff(raw, f"public/sfx/mindset/{n}.mp3", "loudnorm=I=-18:TP=-3,alimiter=limit=0.708:level=disabled")
        print(n, "sfx ok")

if __name__ == "__main__":
    os.makedirs(RAW, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    args = sys.argv[2:]
    if what in ("music", "all"):
        music(args if what == "music" and args else list(MUSIC))
    if what in ("sfx", "all") and what != "foley":
        sfx(args if what == "sfx" and args else list(SFX))

# ───────── EP 01 v2: ZERO MUSIC — только фоли (wav 44100 stereo, пик −1 dBFS; баланс громкостей — в ep01.tsx) ─────────
FOLEY = {
    "sfx_brick_whoosh": ("short dense whoosh of a heavy brick thrown fast through the air", 0.5),
    "hit_raw": ("heavy pickaxe striking hard stone, punchy deep impact with a sharp ceramic click and a little crumbling debris", 1.0),
    "sfx_phone_chime": ("quiet smartphone notification chime followed by soft finger swipes on a touchscreen", 2.5),
    "drop_raw": ("a smartphone slipping from a hand and dropping onto a soft armchair cushion, dull thud", 1.0),
    "snore_raw": ("calm quiet even snoring and slow breathing of a sleeping person", 7.0),
    "sfx_pencil_scratch": ("fast nervous pencil scratching and scribbling on paper", 3.0),
    "sfx_paper_rip_crumple": ("a sheet of paper ripped off a pad, quickly crumpled into a ball, tossed with a light whoosh and a soft bounce on the floor", 1.6),
    "sfx_stamp_slam": ("heavy rubber stamp slammed hard on a wooden desk, deep punchy thud", 0.8),
    "sfx_house_ignite": ("warm soft whoosh of a hearth fire igniting with gentle crackle and a warm low hum", 3.0),
    # v4: портреты героев
    "sfx_tower_collapse": ("a tall unstable stack of bricks toppling and crashing onto concrete, heavy rumble, bricks tumbling and scattering, dust", 3.0),
    "sfx_tired_breath": ("an exhausted man catching his breath after hard physical work, three heavy panting breaths, close and dry", 2.0),
    "sfx_sigh": ("a single long sad tired sigh of a young man, slow exhale through the mouth, close and dry", 1.6),
}
OUTF = "public/sfx/mindset"

def peak_norm(src: str, dst: str, af: str = "anull", target: float = -1.0, extra: list[str] | None = None) -> None:
    tmp = dst + ".tmp.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *(extra or []), "-i", src, "-af", af, "-ar", "44100", "-ac", "2", tmp], check=True)
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    mx = float(out.split("max_volume:")[1].split("dB")[0])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"volume={target - mx:.2f}dB", "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", dst], check=True)
    os.remove(tmp)

def foley() -> None:
    os.makedirs(OUTF, exist_ok=True)
    raw = {}
    for n, (text, d) in FOLEY.items():
        raw[n] = f"{RAW}/f_{n}.mp3"
        post("/sound-generation?output_format=mp3_44100_128", {"text": text, "duration_seconds": d, "prompt_influence": 0.6}, raw[n])
    for n in ("sfx_phone_chime", "sfx_pencil_scratch", "sfx_paper_rip_crumple", "sfx_stamp_slam", "sfx_house_ignite", "sfx_tower_collapse", "sfx_tired_breath", "sfx_sigh"):
        peak_norm(raw[n], f"{OUTF}/{n}.wav")
    # свист броска 160–200 мс
    peak_norm(raw["sfx_brick_whoosh"], f"{OUTF}/sfx_brick_whoosh.wav", "silenceremove=start_periods=1:start_threshold=-40dB,atrim=0:0.19,afade=t=out:st=0.12:d=0.07")
    # удар «как киркой»: саб-панч 55–90 Гц + каменный щелчок 2.8–5 кГц + осыпание; 5 вариантов высоты ±4 %
    sub = f"{RAW}/sub.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "aevalsrc='0.95*sin(2*PI*(55+35*exp(-t*22))*t)*exp(-t*14)':s=44100:d=0.45", sub], check=True)
    hit = f"{RAW}/hit_mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw["hit_raw"], "-i", sub, "-filter_complex",
                    "[0:a]silenceremove=start_periods=1:start_threshold=-40dB,atrim=0:0.75,highpass=f=110,equalizer=f=3800:t=q:w=1.1:g=5,aformat=channel_layouts=stereo[h];"
                    "[1:a]aformat=channel_layouts=stereo,volume=0.9[s];[h][s]amix=inputs=2:normalize=0,afade=t=out:st=0.6:d=0.15[o]", "-map", "[o]", "-ar", "44100", hit], check=True)
    for k, r in enumerate([0.96, 0.98, 1.0, 1.02, 1.04]):
        peak_norm(hit, f"{OUTF}/sfx_brick_pickaxe_hit_v{k}.wav", f"asetrate={int(44100 * r)},aresample=44100")
    # падение телефона + сопение
    ds = f"{RAW}/dropsnore.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw["drop_raw"], "-i", raw["snore_raw"], "-filter_complex",
                    "[0:a]atrim=0:0.9,aformat=channel_layouts=stereo[d];[1:a]volume=0.55,adelay=800|800,aformat=channel_layouts=stereo[z];[d][z]amix=inputs=2:normalize=0:duration=longest[o]",
                    "-map", "[o]", "-ar", "44100", ds], check=True)
    peak_norm(ds, f"{OUTF}/sfx_phone_drop_snore.wav")
    print("foley ok:", sorted(x for x in os.listdir(OUTF) if x.startswith("sfx_")))

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "foley":
    foley()

# ───────── EP 01 v5: реалистичные фоли, мало и по делу (пользователь: «дёшево, много, не тот характер») ─────────
# Никаких «кирок», свистов, вздохов и сопения. Ровный ночной фон + несколько реальных звуков на ключевых событиях.
REAL = {
    "amb_night": ("quiet night city ambience heard from inside a dark room, distant traffic hum, faint far away wind, very soft, no voices, no music", 20.0),
    "brick_set_0": ("realistic foley: a single heavy clay brick set down firmly on top of another brick, short solid knock with a little gritty scrape, close mic, dry", 0.7),
    "brick_set_1": ("realistic foley recording of one red clay brick placed on a brick wall, dull solid clack and a short sandy scrape, dry room", 0.7),
    "brick_set_2": ("one clay brick laid onto mortar on a brick wall, soft heavy thud with a slight wet mortar squish, realistic foley, dry", 0.7),
    "brick_set_3": ("realistic close recording of a brick knocked onto a stack of bricks, single dense ceramic knock, dry, short", 0.7),
    "tower_collapse": ("realistic recording of a tall stack of about thirty clay bricks toppling and crashing onto a concrete floor, heavy clattering bricks tumbling, then dust settling, no music", 3.0),
    "phone_buzz": ("isolated sound of a smartphone notification vibration: two very short separate buzz pulses with silence between them, realistic, quiet", 0.8),
    "phone_drop": ("a smartphone slipping from a hand and falling onto a wooden floor, one dull plastic clack and a tiny slide, realistic foley", 0.9),
    "light_on": ("isolated single click of a plastic wall light switch being flipped on, one short sharp click and then complete silence, no hum, no room noise", 0.5),
    "stamp": ("a heavy rubber stamp pressed hard onto paper on a wooden desk, single solid thump, realistic foley, dry", 0.7),
}

def foley2() -> None:
    os.makedirs(OUTF, exist_ok=True)
    for n, (text, d) in REAL.items():
        raw = f"{RAW}/r_{n}.mp3"
        post("/sound-generation?output_format=mp3_44100_128", {"text": text, "duration_seconds": d, "prompt_influence": 0.75}, raw)
        if n == "phone_buzz":  # «бзз-бзз»: два коротких импульса вибрации с паузой
            peak_norm(raw, f"{OUTF}/real_{n}.wav", "atrim=0:0.17,afade=t=in:d=0.01,afade=t=out:st=0.12:d=0.05,apad=pad_dur=0.12,aloop=loop=1:size=12789,lowpass=f=3000")
        elif n == "amb_night":
            # петля на 35 с: две копии с перекрёстным затуханием, мягкий срез верха, тише к краям
            peak_norm(raw, f"{OUTF}/real_{n}.wav", "highpass=f=60,lowpass=f=6000,aloop=loop=1:size=882000,atrim=0:35,afade=t=in:d=1.2,afade=t=out:st=33.8:d=1.2", -6.0)
        else:
            # тишину в начале — прочь (точная синхронизация с кадром), короткие фейды без щелчков
            tail = f"atrim=0:{d + 0.4},afade=t=in:d=0.004,areverse,afade=t=in:d=0.06,areverse"
            try:
                peak_norm(raw, f"{OUTF}/real_{n}.wav", "silenceremove=start_periods=1:start_threshold=-50dB," + tail)
            except IndexError:  # тихий звук целиком ниже порога — без обрезки тишины
                peak_norm(raw, f"{OUTF}/real_{n}.wav", tail)
        print(n, "ok")

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "foley2":
    foley2()

# ───────── EP 03 «WHO HITS GOLD FIRST?»: шахта, реальные фоли ─────────
REAL3 = {
    "amb_mine": ("quiet underground mine tunnel ambience at night, low distant rumble, slow water drips echoing, faint air draft, no voices, no music", 20.0),
    "pick_dirt_0": ("realistic foley: one steel pickaxe strike into hard packed dirt and small stones, dull crunchy thud with a few falling pebbles, dry, close", 0.7),
    "pick_dirt_1": ("single pickaxe hit into a clay and gravel wall in a tunnel, heavy crunch and crumbling soil, realistic, short", 0.7),
    "pick_dirt_2": ("one iron pick chopping into rocky earth, solid thunk and trickling dirt, realistic foley recording, dry", 0.7),
    "gold_break": ("a pickaxe breaks through rock into a hollow pocket, rocks crumble and small heavy metal nuggets tumble and clink onto stone, realistic, no music, no chimes", 2.5),
    "pick_drop": ("a heavy pickaxe dropped onto a dirt floor in a tunnel, wooden handle knocks, dull thud, realistic foley", 1.0),
}

def foley3() -> None:
    os.makedirs(OUTF, exist_ok=True)
    for n, (text, d) in REAL3.items():
        raw = f"{RAW}/r_{n}.mp3"
        post("/sound-generation?output_format=mp3_44100_128", {"text": text, "duration_seconds": d, "prompt_influence": 0.75}, raw)
        if n.startswith("amb_"):
            peak_norm(raw, f"{OUTF}/real_{n}.wav", "highpass=f=40,lowpass=f=7000,aloop=loop=1:size=882000,atrim=0:35,afade=t=in:d=1.2,afade=t=out:st=33.8:d=1.2", -6.0)
        else:
            tail = f"atrim=0:{d + 0.4},afade=t=in:d=0.004,areverse,afade=t=in:d=0.06,areverse"
            try:
                peak_norm(raw, f"{OUTF}/real_{n}.wav", "silenceremove=start_periods=1:start_threshold=-50dB," + tail)
            except IndexError:
                peak_norm(raw, f"{OUTF}/real_{n}.wav", tail)
        print(n, "ok")

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "foley3":
    foley3()

# ───────── EP 02 «WHO TAKES THE LEAP?»: обрыв ночью, реальные фоли ─────────
REAL2 = {
    "amb_wind": ("quiet night wind on a high rocky cliff, soft steady gusts, distant valley air, no voices, no music, no birds", 20.0),
    "run_steps": ("realistic foley: a person sprinting on gravel and dirt, quick running footsteps, about eight steps, close, dry, no breathing", 1.8),
    "skid": ("sneakers skidding to a sudden stop on loose gravel at a cliff edge, short scrape, small pebbles falling away, realistic foley", 1.0),
    "land": ("a person landing hard on both feet on rocky dirt after a jump, single heavy thud with a little gravel crunch, realistic, dry", 0.6),
    "hammer_0": ("one hammer strike driving a nail into a wooden plank outdoors, single sharp knock, realistic foley, dry", 0.5),
    "hammer_1": ("single hammer hit on a nail in a wooden board, solid woody tock, realistic close recording, dry", 0.5),
    "plank_drop": ("a wooden plank laid down onto other wooden planks, dull hollow wooden clack, realistic foley, dry", 0.7),
    "rock_crumble": ("small rocks breaking off a cliff edge and tumbling down into a deep ravine, fading away, realistic, no music", 2.0),
}

def foley_set(d: dict) -> None:
    os.makedirs(OUTF, exist_ok=True)
    for n, (text, dur) in d.items():
        raw = f"{RAW}/r_{n}.mp3"
        post("/sound-generation?output_format=mp3_44100_128", {"text": text, "duration_seconds": dur, "prompt_influence": 0.75}, raw)
        if n.startswith("amb_"):
            peak_norm(raw, f"{OUTF}/real_{n}.wav", "highpass=f=40,lowpass=f=7000,aloop=loop=1:size=882000,atrim=0:35,afade=t=in:d=1.2,afade=t=out:st=33.8:d=1.2", -6.0)
        else:
            tail = f"atrim=0:{dur + 0.4},afade=t=in:d=0.004,areverse,afade=t=in:d=0.06,areverse"
            try:
                peak_norm(raw, f"{OUTF}/real_{n}.wav", "silenceremove=start_periods=1:start_threshold=-50dB," + tail)
            except IndexError:
                peak_norm(raw, f"{OUTF}/real_{n}.wav", tail)
        print(n, "ok")

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "foley_ep02":
    foley_set(REAL2)
