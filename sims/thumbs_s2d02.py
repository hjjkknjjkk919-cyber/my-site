"""Обложки s2d02 (1280×720): A — круг из тысяч радужно-розовых моти, в центре влюблённая пара, летит катана,
слева «1 BALL → 1 QUINTILLION»; B — две половины: одна моти в ужасе под катаной | пара среди миллионов, сверху «1 → 1 TRILLION».
Запуск: python3 thumbs_s2d02.py  → out/s2d02/thumb_A.jpg, thumb_B.jpg"""
import colorsys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from mochi_style import make_bg, jelly_mochi, draw_heart, F_TXT

W, H = 1920, 1080
YEL = (255, 222, 40)


def ball_field(lay, cx, cy, R, r=10, seed=1, swirl=True, clear=None):
    """Плотная гекс-упаковка шаров в круге радиуса R (R=None — весь кадр); цвет — пастельная радуга-завиток с перевесом в розовый."""
    rg = np.random.default_rng(seed); d = ImageDraw.Draw(lay)
    dy = r * 1.73
    for j, y in enumerate(np.arange(-H, 2 * H, dy)):
        for x in np.arange(-W + (r if j % 2 else 0), 2 * W, 2 * r):
            if R is not None and (x - cx) ** 2 + (y - cy) ** 2 > (R - r) ** 2: continue
            if R is None and not (-r < x < W + r and -r < y < H + r): continue
            if clear and (x - clear[0]) ** 2 + (y - clear[1]) ** 2 < clear[2] ** 2: continue
            px, py = x + rg.uniform(-1.2, 1.2), y + rg.uniform(-1.2, 1.2)
            a = math.atan2(py - cy, px - cx); q = math.hypot(px - cx, py - cy) / 520
            h = ((a / (2 * math.pi) + q * 0.9) % 1.0) if swirl else rg.uniform(0, 1)
            h = 0.93 + 0.5 * (h - 0.5) if rg.random() < 0.45 else h           # перевес в розовый
            col = tuple(int(v * 255) for v in colorsys.hsv_to_rgb(h % 1.0, 0.42, 1.0))
            dk = tuple(int(c * 0.72) for c in col)
            d.ellipse((px - r, py - r, px + r, py + r), fill=dk)
            d.ellipse((px - r * .9, py - r * .95, px + r * .82, py + r * .78), fill=col)
            d.ellipse((px - r * .55, py - r * .6, px - r * .1, py - r * .2), fill=(255, 255, 255))


def katana(im, p0, p1, wd=34):
    """Большой изогнутый клинок от гарды p0 к кончику p1 + рукоять, гарда, блеск и полосы скорости."""
    p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1 - p0); u = (p1 - p0) / L; n = np.array([-u[1], u[0]])
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(7):                                                    # полосы скорости
        o = n * (k - 3) * 26 - u * 60; d.line([tuple(p0 + o - u * 260), tuple(p0 + o + u * L * 0.5)], fill=(255, 230, 240, 70), width=6)
    lay = lay.filter(ImageFilter.GaussianBlur(6)); im.alpha_composite(lay)
    edge, back = [], []
    for s in np.linspace(0, 1, 50):
        bend = 0.07 * L * math.sin(math.pi * s * 0.9) * s; w_ = wd * (1 - s ** 3) + 3
        f = p0 + u * L * s + n * bend; edge.append(tuple(f)); back.append(tuple(f - n * w_))
    poly = back + [tuple(p1 + u * 10)] + edge[::-1]
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).polygon(poly, fill=(255, 150, 200, 200)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(im); d.polygon(poly, fill=(238, 232, 244)); d.line(edge, fill=(255, 255, 255), width=6); d.line(back, fill=(255, 205, 110), width=6)
    hd = [tuple(p0 + n * 16), tuple(p0 - u * 230 + n * 14), tuple(p0 - u * 238 - n * 14), tuple(p0 - n * 16)]; d.polygon(hd, fill=(70, 34, 52))
    for j in range(8): c = p0 - u * (24 + j * 26); d.line([tuple(c + n * 15), tuple(c - u * 14 - n * 15)], fill=(255, 175, 200), width=6)
    g = [tuple(p0 + n * 48), tuple(p0 + u * 20 + n * 48), tuple(p0 + u * 20 - n * 48), tuple(p0 - n * 48)]; d.polygon(g, fill=(255, 205, 120), outline=(255, 238, 190))
    st = p1 - u * L * 0.18 + n * 8                                        # звезда-блеск
    for a in (0, math.pi / 2): v = np.array([math.cos(a), math.sin(a)]); d.line([tuple(st - v * 46), tuple(st + v * 46)], fill=(255, 255, 255), width=5)


def mochi_big(im, x, y_bottom, r, face, acc=""):
    sp, ax, ay = jelly_mochi(r, 0.0, face, 0, acc); im.alpha_composite(sp, (int(x - ax), int(y_bottom - ay)))


def glow(im, x, y, r, col=(255, 140, 190), a=170):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((x - r, y - r, x + r, y + r), fill=col + (a,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))


def text(im, xy, s, size, fill, anchor="la", stroke=10):
    f = ImageFont.truetype(F_TXT, size); sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 6, xy[1] + 10), s, font=f, fill=(0, 0, 0, 200), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(20, 8, 24))


def hearts(im, pts):
    d = ImageDraw.Draw(im, "RGBA")
    for x, y, s in pts: draw_heart(d, x, y, s, 255, (255, 60, 120))


def couple(im, cx, yb, r, gap):
    glow(im, cx, yb - r * 0.9, r * 2.6, a=150)
    mochi_big(im, cx - gap, yb, r, "love_r", "tie"); mochi_big(im, cx + gap, yb, r, "love_l", "bow")
    hearts(im, [(cx, yb - r * 2.2, r * 0.32), (cx - r * 0.55, yb - r * 2.85, r * 0.2), (cx + r * 0.5, yb - r * 3.2, r * 0.16)])


def save(im, name):
    im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(f"out/s2d02/{name}", quality=92)


def thumb_a():
    im = make_bg(shogun=False)[0].copy(); im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 70)))
    cx, cy, R = 1300, 545, 520
    rim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(rim).ellipse((cx - R - 30, cy - R - 30, cx + R + 30, cy + R + 30), fill=(255, 120, 180, 150))
    im.alpha_composite(rim.filter(ImageFilter.GaussianBlur(30)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ball_field(lay, cx, cy, R, r=11, clear=(cx, cy + 40, 190)); im.alpha_composite(lay)
    d = ImageDraw.Draw(im); d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(70, 150, 90), width=16); d.ellipse((cx - R + 4, cy - R + 4, cx + R - 4, cy + R - 4), outline=(140, 220, 150), width=4)
    couple(im, cx, cy + 190, 118, 112)
    katana(im, (1790, 110), (cx + 130, cy - 120), wd=40)
    text(im, (330, 170), "1 BALL", 150, (255, 255, 255), "ma")
    d = ImageDraw.Draw(im)                                                # стрелка вниз
    ax_, ay_ = 330, 360
    d.polygon([(ax_ - 34, ay_), (ax_ + 34, ay_), (ax_ + 34, ay_ + 90), (ax_ + 80, ay_ + 90), (ax_, ay_ + 170), (ax_ - 80, ay_ + 90), (ax_ - 34, ay_ + 90)], fill=YEL, outline=(20, 8, 24), width=8)
    text(im, (330, 560), "1", 230, YEL, "ma", 12)
    text(im, (330, 810), "QUINTILLION", 90, YEL, "ma", 10)
    save(im, "thumb_A.jpg")


def thumb_b():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    left = make_bg(shogun=False)[0].copy(); left.alpha_composite(Image.new("RGBA", (W, H), (10, 0, 20, 120)))
    right = Image.new("RGBA", (W, H), (30, 14, 40, 255)); ball_field(right, 1440, 600, None, r=12, seed=3, clear=(1440, 650, 215))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(1010, 0), (W, 0), (W, H), (880, H)], fill=255)   # диагональный разрез
    im.alpha_composite(left); right.putalpha(m); im.alpha_composite(right)
    glow(im, 470, 760, 330, col=(120, 160, 255), a=90)
    mochi_big(im, 470, 960, 175, "shock_r")
    katana(im, (150, 230), (720, 580), wd=40)
    couple(im, 1440, 830, 120, 116)
    d = ImageDraw.Draw(im); d.line([(1010, 0), (880, H)], fill=(255, 250, 240), width=10)   # линия разреза
    sl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sl).line([(1010, 0), (880, H)], fill=(255, 200, 230, 255), width=40); im.alpha_composite(sl.filter(ImageFilter.GaussianBlur(16)))
    text(im, (W // 2, 30), "1 → 1 TRILLION", 170, YEL, "ma", 12)
    save(im, "thumb_B.jpg")


if __name__ == "__main__":
    thumb_a(); thumb_b(); print("ok")
