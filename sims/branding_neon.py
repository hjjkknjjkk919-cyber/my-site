#!/usr/bin/env python3
"""Брендинг «Mochiverse Sims» (неон): аватар 800×800, баннер 2560×1440 (безопасная зона 1546×423 по центру)."""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import neon
from cozy import mochi
OUT = HERE.parent / "out/sims/branding_neon"; OUT.mkdir(parents=True, exist_ok=True)
F = lambda s: ImageFont.truetype(neon.F_BLACK, s)
FB = lambda s: ImageFont.truetype(neon.F_BOLD, s)


def ring(im, c, R, w=8):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((c[0] - R, c[1] - R, c[0] + R, c[1] + R), outline=(150, 170, 255, 190), width=w * 3)
    g = g.filter(ImageFilter.GaussianBlur(w * 2)); d = ImageDraw.Draw(g)
    d.ellipse((c[0] - R, c[1] - R, c[0] + R, c[1] + R), outline=(240, 244, 255, 255), width=w)
    im.alpha_composite(g)


def pile(im, c, R, r, fill_to, seed=3):
    """Куча 3D-шариков в нижней части круга."""
    rng = np.random.default_rng(seed); pts = []
    for _ in range(40000):
        a, rr = rng.uniform(0, 2 * math.pi), (R - r - 6) * math.sqrt(rng.uniform())
        x, y = c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)
        if y < c[1] + fill_to + 30 * math.sin(x / 70): continue
        if all((x - px) ** 2 + (y - py) ** 2 > (2 * r - 1) ** 2 for px, py in pts[-300:]): pts.append((x, y))
    for x, y in sorted(pts, key=lambda p: p[1]):
        s = neon.sprite(int(rng.integers(0, 6)), 2 * r + 2); im.paste(s, (int(x - r), int(y - r)), s)


def avatar():
    S = 800; im = Image.new("RGBA", (S, S), (6, 6, 10, 255)); c = (400, 400); R = 330
    pile(im, c, R, 17, 40)
    m = mochi("excited", False); m = m.resize((340, int(340 * m.height / m.width)), Image.LANCZOS)
    im.paste(m, (400 - 170, 400 + 70 - m.height), m)
    for k, (x, y, cc) in enumerate([(250, 230, 0), (560, 250, 3), (470, 160, 2)]):
        s = neon.sprite(cc, 46); im.paste(s, (x, y), s)
    ring(im, c, R, 10)
    im.convert("RGB").save(OUT / "avatar.png")


def banner():
    Wb, Hb = 2560, 1440; sx0, sy0, sx1, sy1 = 507, 508, 2053, 931
    im = Image.new("RGBA", (Wb, Hb), (6, 6, 10, 255)); d = ImageDraw.Draw(im, "RGBA")
    rng = np.random.default_rng(5)
    for _ in range(140):                                   # шарики по краям (вне безопасной зоны — для ТВ)
        x, y = rng.integers(0, Wb), rng.integers(0, Hb)
        if sx0 - 60 < x < sx1 + 60 and sy0 - 60 < y < sy1 + 60: continue
        s = neon.sprite(int(rng.integers(0, 6)), int(rng.integers(14, 40))); im.paste(s, (int(x), int(y)), s)
    c = (1745, 720); R = 200
    pile(im, c, R, 11, -10, seed=8); ring(im, c, R, 6)
    m = mochi("love", False); m = m.resize((150, int(150 * m.height / m.width)), Image.LANCZOS); im.paste(m, (1895, 925 - m.height), m)
    T = [(1475, 560), (1375, 880), (1575, 880)]                # треугольник с нитями к шару
    ball = np.array([1480, 790.0]); rr = np.random.default_rng(2)
    for k in range(40):
        e = rr.integers(0, 3); t = rr.uniform(); p = np.array(T[e]) * (1 - t) + np.array(T[(e + 1) % 3]) * t
        d.line((tuple(p), tuple(ball)), fill=neon.NEON[k % 6] + (150,), width=2)
    d.line(T + [T[0]], fill=(240, 244, 255, 255), width=5, joint="curve")
    s = neon.sprite(0, 34); im.paste(s, (int(ball[0] - 17), int(ball[1] - 17)), s)
    d = ImageDraw.Draw(im, "RGBA")
    d.text((560, 585), "MOCHIVERSE", font=F(132), fill=neon.WHITE)
    d.text((566, 735), "SIMS", font=F(84), fill=neon.RED)
    d.text((800, 752), "every bounce has a rule", font=FB(48), fill=(200, 200, 210))
    d.text((568, 850), "new simulations every week", font=FB(32), fill=(140, 140, 150))
    im.convert("RGB").save(OUT / "banner.png")
    chk = im.copy(); ImageDraw.Draw(chk).rectangle((sx0, sy0, sx1, sy1), outline=(255, 0, 0), width=6)
    chk.convert("RGB").resize((1280, 720)).save(OUT / "banner_safezone.jpg", quality=75)


if __name__ == "__main__":
    avatar(); banner(); print(OUT)
