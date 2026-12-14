#!/usr/bin/env python3
"""Брендинг канала «Mochi Sims» (архив, cozy): аватар 800×800 и баннер 2560×1440 (безопасная зона 1546×423 по центру)."""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from cozy import mochi, candy_sprite, font, CANDY, CREAM, PINK, heart

OUT = Path(__file__).resolve().parent.parent / "out/sims/branding"


def gradient(w, h, top=(40, 20, 62), bot=(12, 20, 48), glow=None):
    y = np.linspace(0, 1, h)[:, None, None]
    img = (np.array(top) * (1 - y) + np.array(bot) * y) * np.ones((1, w, 1))
    if glow:
        gx, gy, gr, gc = glow; yy, xx = np.mgrid[0:h, 0:w]
        img += np.exp(-(((xx - gx) ** 2 + (yy - gy) ** 2) / (2 * gr ** 2)))[..., None] * np.array(gc)
    img += np.random.default_rng(1).normal(0, 3, (h, w, 1))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def bokeh(im, n, avoid=None, seed=2, rmax=60):
    rng = np.random.default_rng(seed); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y, r = rng.integers(0, im.width), rng.integers(0, im.height), rng.integers(12, rmax)
        if avoid and avoid[0] < x < avoid[2] and avoid[1] < y < avoid[3]: continue
        d.ellipse((x - r, y - r, x + r, y + r), fill=CANDY[rng.integers(0, 6)] + (int(rng.integers(18, 45)),))
    return Image.alpha_composite(im, lay.filter(ImageFilter.GaussianBlur(8)))


def candy_bowl(size, n=700, seed=3):
    """Стеклянная чаша, полная драже (статичная картинка)."""
    S = size; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA"); R = S / 2 - 12
    d.ellipse((12, 12, S - 12, S - 12), fill=(200, 190, 255, 30))
    rng = np.random.default_rng(seed); r = max(5, int(R / 22)); pts = []
    for _ in range(n * 6):
        a, rr = rng.uniform(0, 2 * math.pi), R * math.sqrt(rng.uniform(0, 1)) - r
        x, y = S / 2 + rr * math.cos(a), S / 2 + rr * math.sin(a)
        if y < S / 2 - R * 0.15: continue                       # заполнено чуть выше середины + горка
        if all((x - px) ** 2 + (y - py) ** 2 > (2 * r - 1) ** 2 for px, py in pts[-400:]):
            pts.append((x, y))
        if len(pts) >= n: break
    for x, y in sorted(pts, key=lambda p: p[1]):
        s = candy_sprite(CANDY[rng.integers(0, 6)], 2 * r + 1); im.paste(s, (int(x - r), int(y - r)), s)
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((6, 6, S - 6, S - 6), outline=(235, 230, 255, 170), width=max(4, S // 90))
    d.arc((40, 40, S - 40, S - 40), 200, 250, fill=(255, 255, 255, 120), width=max(6, S // 50))
    return im


def avatar():
    S = 800; im = gradient(S, S, (58, 26, 78), (20, 22, 60), (S / 2, S / 2 + 60, 300, (90, 40, 80)))
    im = bokeh(im, 14, (150, 150, 650, 650), rmax=40)
    d = ImageDraw.Draw(im, "RGBA")
    rng = np.random.default_rng(4)
    for k in range(9):                                           # конфетки вокруг
        a = -math.pi / 2 + (k - 4) * 0.3; rr = 285
        s = candy_sprite(CANDY[k % 6], int(rng.integers(44, 70)))
        im.paste(s, (int(S / 2 + rr * math.cos(a) - s.width / 2), int(S / 2 + 40 + rr * math.sin(a) - s.height / 2)), s)
    m = mochi("excited", False).resize((620, 558), Image.LANCZOS)
    im.paste(m, ((S - 620) // 2, 150), m)
    heart(d, 610, 250, 22, (255, 130, 160, 230))
    im.convert("RGB").save(OUT / "avatar.png")


def banner():
    Wb, Hb = 2560, 1440; sx0, sy0, sx1, sy1 = 507, 508, 2053, 931
    im = gradient(Wb, Hb, (36, 18, 56), (10, 18, 44), (1500, 720, 700, (80, 35, 70)))
    im = bokeh(im, 70, (sx0 - 40, sy0 - 40, sx1 + 40, sy1 + 40), rmax=70)
    bowl = candy_bowl(410)
    im.paste(bowl, (1625, 515), bowl)
    m = mochi("love", False).resize((300, 270), Image.LANCZOS)
    im.paste(m, (1390, 655), m)
    d = ImageDraw.Draw(im, "RGBA")
    heart(d, 1420, 610, 18, (255, 130, 160, 230)); heart(d, 1470, 570, 12, (255, 130, 160, 170))
    d.text((560, 560), "Mochi Sims", font=font(150, "Bold"), fill=CREAM)
    d.text((566, 735), "cozy candy simulations", font=font(58, "Medium"), fill=PINK)
    d.text((568, 815), "coded from scratch · headphones on · relax", font=font(36, "Medium"), fill=(200, 185, 225))
    im.convert("RGB").save(OUT / "banner.png")
    chk = im.copy(); ImageDraw.Draw(chk).rectangle((sx0, sy0, sx1, sy1), outline=(255, 0, 0), width=6)
    chk.convert("RGB").resize((1280, 720)).save(OUT / "banner_safezone_check.jpg", quality=75)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); avatar(); banner(); print(OUT)
