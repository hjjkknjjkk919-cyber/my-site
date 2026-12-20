"""Обложки s2d02 (1280×720) по формуле «две стороны»: слева «1 BALL» + наш круг с одной моти, справа жёлтое число +
наш круг, забитый радужным завитком, по центру — влюблённая пара. A — «1 QUINTILLION», одна моти со шлейфом;
B — «1 TRILLION», одна моти в ужасе под катаной.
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


def swirl_field(lay, cx, cy, R, r=6, clear=0):
    """Радужный завиток как у аутлайера: оттенок = угол + закрутка по радиусу; плотные мелкие шары."""
    d = ImageDraw.Draw(lay); rg = np.random.default_rng(2); dy = r * 1.73
    for j, y in enumerate(np.arange(cy - R, cy + R, dy)):
        for x in np.arange(cx - R + (r if j % 2 else 0), cx + R, 2 * r):
            q = math.hypot(x - cx, y - cy)
            if q > R - r or q < clear: continue
            h = (math.atan2(y - cy, x - cx) / (2 * math.pi) + q / R * 0.55) % 1.0
            col = tuple(int(v * 255) for v in colorsys.hsv_to_rgb(h, 0.5 + rg.uniform(-.06, .06), 1.0))
            d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(c * .78) for c in col)); d.ellipse((x - r * .85, y - r * .9, x + r * .75, y + r * .7), fill=col)


_RING = None
def our_ring(im, cx, cy, R):
    """Наш фирменный круг: лиана с цветками сакуры (ring_layer) + стеклянный блик, масштабированные под R."""
    global _RING
    from mochi_style import ring_layer, CX, CY, R0
    if _RING is None: _RING = ring_layer().crop((CX - R0 - 60, CY - R0 - 60, CX + R0 + 60, CY + R0 + 60))
    k = R / R0; s = int(_RING.width * k); rl = _RING.resize((s, s), Image.LANCZOS); im.alpha_composite(rl, (int(cx - s / 2), int(cy - s / 2)))


def two_sides(right_label, left_fn, couple_r=78):
    bg = make_bg(shogun=False)[0].copy(); bg.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 150))); im = bg
    R = 375; L, Rc = (480, 625), (1440, 625)
    for c in (L, Rc):
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((c[0] - R, c[1] - R, c[0] + R, c[1] + R), fill=(28, 16, 44, 255)); im.alpha_composite(g)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); swirl_field(lay, *Rc, R, clear=couple_r * 1.9); im.alpha_composite(lay)
    glow(im, Rc[0], Rc[1], couple_r * 2.2, a=150)
    couple(im, Rc[0], Rc[1] + couple_r * 0.95, couple_r, couple_r * 0.92)
    left_fn(im, L, R)
    for c in (L, Rc): our_ring(im, c[0], c[1], R)
    dv = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(dv).line([(W // 2, 30), (W // 2, H - 30)], fill=(255, 255, 255, 255), width=10)
    im.alpha_composite(dv.filter(ImageFilter.GaussianBlur(8))); im.alpha_composite(dv)
    text(im, (480, 40), "1 BALL", 150, (255, 255, 255), "ma")
    f = 150
    while ImageFont.truetype(F_TXT, f).getlength(right_label) > 900: f -= 4
    text(im, (1440, 40 + (150 - f) * 0.7), right_label, f, YEL, "ma")
    return im


def lonely(im, c, R):                                                   # одна моти катится, за ней розовый шлейф
    d = ImageDraw.Draw(im, "RGBA")
    pts = [(c[0] - 190 + 300 * t, c[1] - 120 + 260 * t * t) for t in np.linspace(0, 1, 10)]
    for j, (x, y) in enumerate(pts[:-1]):
        k = j / 9; r = 6 + 16 * k; d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 150, 200, int(40 + 150 * k)))
    glow(im, pts[-1][0], pts[-1][1], 110, a=120); mochi_big(im, pts[-1][0], pts[-1][1] + 52, 62, "happy")


def doomed(im, c, R):                                                   # одна моти в ужасе, на неё идёт катана из центра
    katana(im, (c[0], c[1]), (c[0] + 250, c[1] + 230), wd=26)
    glow(im, c[0] + 120, c[1] + 250, 120, col=(120, 160, 255), a=110); mochi_big(im, c[0] + 110, c[1] + 330, 72, "shock_r")


def thumb_a():
    save(two_sides("1 QUINTILLION", lonely), "thumb_A.jpg")


def thumb_b():
    save(two_sides("1 TRILLION", doomed), "thumb_B.jpg")


if __name__ == "__main__":
    thumb_a(); thumb_b(); print("ok")
