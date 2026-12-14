#!/usr/bin/env python3
"""Защита от «однотипного контента». python3 sims/catalog.py check ep01
- правило не повторяется внутри эпизода;
- связка rule+object+container+sound не повторяется на канале;
- сид уникален;
- эпизод не повторяет порядок/набор правил прошлого эпизода больше чем на 60 %."""
import json, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).parent


def load(): return json.loads((HERE / "catalog.json").read_text())["sims"]


def check(ep):
    sims = [s for s in load() if not s["episode"].startswith("x-")]; errs = []
    mine = [s for s in sims if s["episode"] == ep]
    if not mine: errs.append(f"в каталоге нет симуляций эпизода {ep}")
    for r, n in Counter(s["rule"] for s in mine).items():
        if n > 1: errs.append(f"{ep}: правило «{r}» повторяется {n} раз")
    for combo, n in Counter((s["rule"], s["object"], s["container"], s["sound"]) for s in sims).items():
        if n > 1: errs.append(f"связка {combo} уже была на канале")
    for sd, n in Counter(s["seed"] for s in sims).items():
        if n > 1: errs.append(f"сид {sd} повторяется")
    rules = {s["rule"] for s in mine}
    for other in {s["episode"] for s in sims} - {ep}:
        o = {s["rule"] for s in sims if s["episode"] == other}
        if o and len(rules & o) / max(1, len(rules)) > 0.6:
            errs.append(f"{ep} на {100 * len(rules & o) // len(rules)} % совпадает по правилам с {other}")
    return errs


if __name__ == "__main__":
    ep = sys.argv[2] if len(sys.argv) > 2 else "ep01"
    e = check(ep)
    print("OK: повторов нет" if not e else "ПОВТОРЫ:\n- " + "\n- ".join(e))
    sys.exit(1 if e else 0)
