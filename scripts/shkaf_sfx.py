#!/usr/bin/env python3
"""«Сосед в шкафу»: SFX через ElevenLabs sound-generation → public/audio/shkaf/sfx_*.mp3"""
import sys, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hyper_audio import post, API  # noqa: E402
OUT = Path(__file__).resolve().parent.parent / "public/audio/shkaf"
SFX = {
    "crunch": ("Loud close-up crunching of crispy croutons, chewing in a dark quiet room", 3.0),
    "switch": ("Old plastic wall light switch click, then fluorescent-like bulb buzz flicker on", 1.2),
    "fizz": ("Soda bottle fizzing and hissing quietly, bubbles", 3.0),
    "spray": ("Shaken soda bottle cap twisted open, explosive foam spray burst splashing", 2.0),
    "call": ("Smartphone video call ringtone, two short rings", 2.0),
    "hum": ("Old soviet refrigerator hum and quiet night apartment room tone, no music", 10.0),
    "hit": ("Comedic dramatic orchestral bass hit stinger", 1.5),
    "pop": ("Cartoon whoosh swish transition", 0.8),
    "door": ("Keys jingling in a lock, old apartment front door unlocking and creaking open", 2.5),
    "bag": ("Heavy work backpack dropped on wooden floor, tired sigh", 1.2),
    "search": ("Rummaging through a desk, rustling plastic bags and papers", 2.5),
    "creak": ("Old wooden wardrobe door slowly creaking open", 1.6),
    "roar": ("Terrifying deep monster roar with screech, horror creature", 2.0),
    "bonk": ("Cartoon slipper hitting a head, comedic bonk", 0.6),
    # фон хрущёвки (тихо, на заднем плане)
    "gas": ("Old gas stove burner being lit in a kitchen: several piezo igniter clicks, then soft whoosh of gas flame catching, slightly distant", 3.5),
    "pipes": ("Old soviet apartment water pipes knocking and gurgling inside the wall, distant", 4.0),
    "neighbors": ("Muffled neighbors arguing and a TV through a thin apartment wall, indistinct voices, distant", 6.0),
    "dog": ("Distant dog barking outside at night, courtyard of an apartment block", 3.0),
    "kettle": ("Old kettle on a gas stove starting to whistle, distant in another room", 4.0),
}
for k, (text, d) in SFX.items():
    dst = OUT / f"sfx_{k}.mp3"
    if dst.exists():
        continue
    raw = OUT / f"sfx_{k}_raw.mp3"
    post(f"{API}/sound-generation", {"text": text, "duration_seconds": d, "prompt_influence": 0.5}, raw)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", "loudnorm=I=-18:TP=-1.5", "-ar", "44100", str(dst)], check=True)
    raw.unlink()
    print("ok", k)
