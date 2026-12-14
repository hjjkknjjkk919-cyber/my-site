#!/usr/bin/env python3
"""Мемные SFX для залипалок (ElevenLabs sound-generation, свои — без чужих прав)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from hyper_audio import post, API  # noqa: E402
OUT = Path(__file__).resolve().parent.parent / "public/audio/sims"
SFX = {
    "boom": ("single deep cinematic bass boom thud with short reverb tail, meme punchline hit", 1.5),
    "scratch": ("vinyl record scratch, abrupt stop", 1.0),
    "huh": ("cartoon confused question sound, quick rising boing wobble", 1.0),
    "ooh": ("small crowd surprised 'ooooh' reaction", 2.0),
    "airhorn": ("air horn blast, three short honks", 1.6),
    "whoosh": ("fast cartoon whoosh swipe", 0.6),
}
OUT.mkdir(parents=True, exist_ok=True)
for name, (prompt, d) in SFX.items():
    p = OUT / f"{name}.mp3"
    if not p.exists():
        post(f"{API}/sound-generation", {"text": prompt, "duration_seconds": d, "prompt_influence": 0.6}, p)
    print(name, p.stat().st_size)
