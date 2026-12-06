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
    if os.path.exists(out) and not os.environ.get("FORCE"):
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
    if what in ("sfx", "all"):
        sfx(args if what == "sfx" and args else list(SFX))
