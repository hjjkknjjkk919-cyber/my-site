"""Замок «копия референса» (observation 0004): механика с SPEC["ref"] рендерится целиком только при свежем листе сравнения.
Вызов в начале run(): refgate.check(M.SPEC, module_file) — STILLS/probe не блокируются (ими лист и делают)."""
import os
from pathlib import Path


def check(spec, module_file, out_dir=Path(__file__).parent / "out" / "refcheck"):
    if not spec.get("ref") or os.environ.get("STILLS"): return
    sheet = out_dir / f"{spec.get('tag', '').strip('#') or Path(module_file).stem}_sheet.jpg"
    if not sheet.exists() or sheet.stat().st_mtime < Path(module_file).stat().st_mtime:
        raise SystemExit(f"refgate: нет свежего листа сравнения с референсом {sheet} — сначала STILLS-кадры рядом с кадрами {spec['ref']}")
