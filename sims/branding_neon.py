#!/usr/bin/env python3
"""Брендинг «Mochiverse Sims» (неон): аватар 800×800, баннер 2560×1440 (безопасная зона 1546×423 по центру)."""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import neon, neonfx as FX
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


def gring(im, c, R, w=10, pal=0, t=0.0):
    """Кольцо с мягким градиентом, как обводки в роликах."""
    FX.set_pal(pal); g = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g, "RGBA")
    FX.garc(d, R, 0, 360, t, w, c=c, glow=False)
    glow = g.filter(ImageFilter.GaussianBlur(w * 1.6)); im.alpha_composite(glow); im.alpha_composite(glow); im.alpha_composite(g)


def smiley(d, x, y, r, col, w=6):
    d.ellipse((x - r, y - r, x + r, y + r), outline=col, width=w)
    for sx in (-1, 1): d.ellipse((x + sx * r * 0.36 - r * 0.1, y - r * 0.3 - r * 0.1, x + sx * r * 0.36 + r * 0.1, y - r * 0.3 + r * 0.1), outline=col, width=w)
    m = r * 0.42; d.arc((x - m, y - m * 0.5, x + m, y + m * 1.1), 25, 155, fill=col, width=w)


def avatar():
    """«MO»: буква O заполнена разноцветными 3D-шариками."""
    from PIL import ImageOps
    S = 800; im = Image.new("RGBA", (S, S), (6, 6, 10, 255)); f = F(300)
    d = ImageDraw.Draw(im); wm, wo = d.textlength("M", font=f), d.textlength("O", font=f); gap = -10
    x0 = (S - (wm + wo + gap)) / 2; bb = d.textbbox((0, 0), "MO", font=f); y0 = (S - (bb[3] - bb[1])) / 2 - bb[1]
    om = Image.new("L", (S, S), 0); ImageDraw.Draw(om).text((x0 + wm + gap, y0), "O", font=f, fill=255)
    box = om.getbbox(); cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    inv = ImageOps.invert(om).point(lambda v: 255 if v > 127 else 0); ImageDraw.floodfill(inv, (int(cx), int(cy)), 128)          # дырка буквы O
    hole = inv.point(lambda v: 255 if v == 128 else 0)
    balls = Image.new("RGBA", (S, S), (0, 0, 0, 0)); rng = np.random.default_rng(4); r = 11; pts = []
    hb = hole.getbbox()
    for _ in range(30000):
        x, y = rng.uniform(hb[0], hb[2]), rng.uniform(hb[1], hb[3])
        if hole.getpixel((int(x), int(y))) and all((x - px) ** 2 + (y - py) ** 2 > (2 * r - 2) ** 2 for px, py in pts): pts.append((x, y))
    for x, y in sorted(pts, key=lambda p: p[1]):
        sp = neon.sprite(int(rng.integers(0, 6)), 2 * r + 4); balls.alpha_composite(sp, (int(x - r - 2), int(y - r - 2)))
    hole_soft = hole.filter(ImageFilter.MaxFilter(9)); balls.putalpha(Image.fromarray(np.minimum(np.asarray(balls.getchannel("A")), np.asarray(hole_soft))))
    im.alpha_composite(balls)
    d = ImageDraw.Draw(im); d.text((x0, y0), "M", font=f, fill=(250, 250, 252)); d.text((x0 + wm + gap, y0), "O", font=f, fill=(250, 250, 252))
    im.convert("RGB").save(OUT / "avatar.png")


def banner(video_title="1 Ball Cloned Itself 2,000 Times… Then the Circle EXPLODED", n_mech=24):
    """Текст по центру, по кругу с каждой стороны (кадры из ролика), под кругами жёлтым «30 MECHANICS»."""
    import thumb2
    Wb, Hb = 2560, 1440; sx0, sy0, sx1, sy1 = 507, 508, 2053, 931
    im = Image.new("RGBA", (Wb, Hb), (6, 6, 10, 255)); d = ImageDraw.Draw(im, "RGBA")
    od = HERE.parent / "out/sims/ep01"
    L = thumb2.disc(thumb2.grab(od / "sim03.mp4", 0.25), 250); R = thumb2.disc(thumb2.grab(od / "sim02.mp4", 12.35), 250)
    for img, cx in ((L, 720), (R, 1840)): im.alpha_composite(img, (cx - 125, 535))
    d = ImageDraw.Draw(im, "RGBA"); fy = F(40)
    for cx in (720, 1840):
        txt = f"{n_mech} MECHANICS"; tw = d.textlength(txt, font=fy); d.text((cx - tw / 2, 800), txt, font=fy, fill=(255, 210, 60))
    def center(txt, font, y, fill):
        tw = d.textlength(txt, font=font); d.text(((Wb - tw) / 2, y), txt, font=font, fill=fill)
    center("MOCHIVERSE", F(118), 560, (250, 250, 252)); center("SIMS", F(70), 690, FX.PALS[0][0])
    center("every bounce has a rule", FB(40), 785, (200, 200, 210))
    f3, f4 = F(28), FB(28); tw1 = d.textlength("NEW:  ", font=f3)
    t2 = video_title if d.textlength(video_title, font=f4) < 980 - tw1 else video_title.split("…")[0] + "…"
    x = (Wb - tw1 - d.textlength(t2, font=f4)) / 2
    d.text((x, 860), "NEW:", font=f3, fill=FX.PALS[0][0]); d.text((x + tw1, 860), t2, font=f4, fill=(160, 160, 170))
    im.convert("RGB").save(OUT / "banner.png")
    chk = im.copy(); ImageDraw.Draw(chk).rectangle((sx0, sy0, sx1, sy1), outline=(255, 0, 0), width=6)
    chk.convert("RGB").resize((1280, 720)).save(OUT / "banner_safezone.jpg", quality=75)


if __name__ == "__main__":
    avatar(); banner(); print(OUT)
