#!/usr/bin/env python3
"""Обложка по шаблону конкурента (стр. 8 гайда): чёрный фон, слева «1 CANDY» + почти пустая чаша,
справа жёлтая цифра + полная чаша, белая линия по центру. Вариант B — с Моти внизу.
python3 sims/thumb.py ep01"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import catalog
from engine import FPS, SUB, CX, CY, R0
from rules import RULES, COLORS
from cozy import candy_sprite, mochi

S = 2; TW, TH = 1280 * S, 720 * S
SPRITE = None  # neon: neon.sprite(c, d)
BLACK_FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"


def states(entry, sec):
    rule = RULES[entry["rule"]](); w = rule.make_world(np.random.default_rng(entry["seed"])); rule.setup(w)
    early = None
    for fi in range(int(sec * FPS)):
        for _ in range(SUB): w.step(rule, 1 / FPS / SUB)
        rule.update(w, 1 / FPS)
        if early is None and fi / FPS >= 0.6: early = (w.p.copy(), w.r.copy(), w.col.copy())
    return early, (w.p.copy(), w.r.copy(), w.col.copy()), rule.value(w)


def bowl(state, size, boost=1.0):
    p, r, col = state; k = size / (2 * R0 + 40); im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA"); c = size / 2; Rr = R0 * k
    d.ellipse((c - Rr, c - Rr, c + Rr, c + Rr), fill=(255, 255, 255, 10))
    for (x, y), rr, cc in zip(p, r, col):
        dd = max(4, int(2 * rr * k * boost + 1)); s = SPRITE(int(cc), dd) if SPRITE else candy_sprite(COLORS[cc], dd)
        if boost > 1:
            gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((c + (x - CX) * k - dd, c + (y - CY) * k - dd, c + (x - CX) * k + dd, c + (y - CY) * k + dd), fill=tuple(COLORS[cc]) + (150,))
            im = Image.alpha_composite(im, gl.filter(ImageFilter.GaussianBlur(dd / 2))); d = ImageDraw.Draw(im, "RGBA")
        im.paste(s, (int(c + (x - CX) * k - dd / 2), int(c + (y - CY) * k - dd / 2)), s)
    ring = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(ring)
    g.ellipse((c - Rr - 8, c - Rr - 8, c + Rr + 8, c + Rr + 8), outline=(170, 190, 255, 200), width=int(18 * k * 2))
    im = Image.alpha_composite(ring.filter(ImageFilter.GaussianBlur(10 * S)), im)
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((c - Rr - 4, c - Rr - 4, c + Rr + 4, c + Rr + 4), outline=(235, 240, 255, 255), width=int(7 * S))
    if not SPRITE: d.arc((c - Rr + 30 * k * 2, c - Rr + 30 * k * 2, c + Rr - 30 * k * 2, c + Rr - 30 * k * 2), 200, 245, fill=(255, 255, 255, 120), width=int(9 * S))
    return im


def make(entry, sec, out, label="CANDY", plural="CANDIES", with_mochi=False):
    early, late, total = states(entry, sec)
    th = Image.new("RGBA", (TW, TH), (0, 0, 0, 255)); size = int(600 * S)
    for k, st in enumerate((early, late)):
        b = bowl(st, size, 3.2 if k == 0 else 1.0); th.paste(b, (int(k * TW / 2 + (TW / 2 - size) / 2), int(118 * S)), b)
    d = ImageDraw.Draw(th, "RGBA")
    f = ImageFont.truetype(BLACK_FONT, 74 * S)
    for txt, x, col in ((f"1 {label}", TW / 4, (255, 255, 255)), (f"{total:,} {plural}", 3 * TW / 4, (255, 210, 30))):
        tw = d.textlength(txt, font=f)
        d.text((x - tw / 2, 12 * S), txt, font=f, fill=col, stroke_width=5 * S, stroke_fill=(0, 0, 0))
    d.rectangle((TW / 2 - 5 * S, 0, TW / 2 + 5 * S, TH), fill=(255, 255, 255, 255))
    if with_mochi:
        for st, x in (("sleep", TW / 4), ("shock", 3 * TW / 4)):
            m = mochi(st, False); m = m.resize((int(210 * S), int(210 * S * m.height / m.width)), Image.LANCZOS)
            th.paste(m, (int(x - m.width / 2), TH - m.height + int(14 * S)), m)
    th.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out, quality=93)
    return out


if __name__ == "__main__":
    ep = sys.argv[1] if len(sys.argv) > 1 else "ep01"
    e = json.loads((HERE / "episodes" / f"{ep}.json").read_text()); cat = {s["id"]: s for s in catalog.load()}
    first = cat[e["sims"][0]["id"]]; od = HERE.parent / "out/sims" / ep; od.mkdir(parents=True, exist_ok=True)
    print(make(first, e["sim_sec"], od / "thumbnail.jpg"))
    print(make(first, e["sim_sec"], od / "thumbnail_mochi.jpg", with_mochi=True))
