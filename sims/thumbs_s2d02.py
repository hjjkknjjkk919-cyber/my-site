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


def soft_text(im, xy, s, size, cols, stroke=6):
    """Мягкий заголовок: вертикальный градиент заливки (светлый верх → тёплый низ), тонкая сливовая обводка, мягкая тень."""
    f = ImageFont.truetype(F_TXT, size); sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 4, xy[1] + 8), s, font=f, fill=(0, 0, 0, 170), anchor="ma", stroke_width=stroke, stroke_fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(im).text(xy, s, font=f, fill=(46, 18, 48), anchor="ma", stroke_width=stroke, stroke_fill=(46, 18, 48))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text(xy, s, font=f, fill=255, anchor="ma")
    bb = m.getbbox(); g = np.zeros((H, W, 4), np.uint8); y0, y1 = bb[1], bb[3]
    k = np.clip((np.arange(H) - y0) / max(1, y1 - y0), 0, 1)[:, None]
    for c in range(3): g[..., c] = (cols[0][c] + (cols[1][c] - cols[0][c]) * k).astype(np.uint8)
    g[..., 3] = np.array(m); im.alpha_composite(Image.fromarray(g))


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


PINKT = (255, 196, 222)                                                 # нежно-розовый для «1 BALL»


def grad_field(lay, cx, cy, R, r=4.6):
    """Шары забивают весь круг и «впечатаны» в розово-фиолетовый градиент: цвет по диагонали + лёгкий завиток."""
    d = ImageDraw.Draw(lay); rg = np.random.default_rng(2); dy = r * 1.73
    A, B, Cc = np.array([255, 120, 182]), np.array([255, 84, 200]), np.array([226, 80, 245])   # розовый → ярко-розовый → розово-маджентовый
    for j, y in enumerate(np.arange(cy - R, cy + R, dy)):
        for x in np.arange(cx - R + (r if j % 2 else 0), cx + R, 2 * r):
            q = math.hypot(x - cx, y - cy)
            if q > R - r * 0.6: continue
            k = ((x - cx) * 0.55 + (y - cy) * 0.85) / (R * 2) + 0.5 + 0.09 * math.sin(math.atan2(y - cy, x - cx) * 2 + q / R * 4)
            k = min(max(k + rg.uniform(-.04, .04), 0), 1)
            col = (A + (B - A) * k * 2) if k < .5 else (B + (Cc - B) * (k - .5) * 2)
            col = tuple(int(v) for v in col); dk = tuple(int(v * .7) for v in col); hi = tuple(min(255, int(v * .5 + 140)) for v in col)
            d.ellipse((x - r, y - r, x + r, y + r), fill=dk); d.ellipse((x - r * .86, y - r * .9, x + r * .78, y + r * .74), fill=col)
            d.ellipse((x - r * .55, y - r * .62, x - r * .1, y - r * .22), fill=hi)


_RING = None
def our_ring(im, cx, cy, R):
    """Наш фирменный круг: лиана с цветками сакуры (ring_layer), масштабированная под R."""
    global _RING
    from mochi_style import ring_layer, CX, CY, R0
    if _RING is None: _RING = ring_layer().crop((CX - R0 - 60, CY - R0 - 60, CX + R0 + 60, CY + R0 + 60))
    k = R / R0; s = int(_RING.width * k); rl = _RING.resize((s, s), Image.LANCZOS); im.alpha_composite(rl, (int(cx - s / 2), int(cy - s / 2)))


def round_mochi(im, x, y, r, face, acc=""):
    sp, ax, ay = jelly_mochi(r, 0.0, face, 0, acc, rnd=True); im.alpha_composite(sp, (int(x - ax), int(y + r - ay)))


def katana_full(im, c, R, ang):
    """Катана как в ролике: гарда в центре круга, клинок до стенки, рукоять-противовес."""
    from s2d02_katana import katana_poly
    import mochi_style as M
    k = R / M.R0; tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    class S: pass
    blade, edge, guard, handle = katana_poly(ang, M.R0 - 6)
    u_ = np.array([math.cos(ang), math.sin(ang)]); n_ = np.array([-u_[1], u_[0]]); C_ = np.array([M.CX, M.CY], float)
    edge = [tuple(np.array(p) + n_ * 4) for p in edge]; blade = [tuple(np.array(p) - n_ * 14 * (1 - i / 40) ** 0.5) if i < 41 else p for i, p in enumerate(blade)]   # толще для обложки
    blade = blade[:41] + [blade[41]] + edge[::-1]
    guard = [tuple(C_ + u_ * 30 + n_ * 40), tuple(C_ + u_ * 50 + n_ * 40), tuple(C_ + u_ * 50 - n_ * 40), tuple(C_ + u_ * 30 - n_ * 40)]
    handle = [tuple(C_ - u_ * 6 + n_ * 14), tuple(C_ - u_ * 140 + n_ * 13), tuple(C_ - u_ * 146 - n_ * 13), tuple(C_ - u_ * 6 - n_ * 14)]
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).polygon(blade, fill=(255, 170, 210, 190)); tmp.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(tmp); d.polygon(blade, fill=(238, 232, 244, 255)); d.line(edge, fill=(255, 252, 252, 255), width=4); d.line(blade[:41], fill=(255, 205, 120, 255), width=4)
    d.polygon(handle, fill=(70, 34, 52, 255)); u = np.array([math.cos(ang), math.sin(ang)]); n = np.array([-u[1], u[0]]); C0 = np.array([M.CX, M.CY], float)
    for j in range(7): c0 = C0 - u * (16 + j * 18); d.line((tuple(c0 + n * 13), tuple(c0 - u * 10 - n * 13)), fill=(255, 175, 200, 255), width=5)
    d.polygon(guard, fill=(255, 205, 120, 255), outline=(255, 238, 190, 255)); d.ellipse((M.CX - 9, M.CY - 9, M.CX + 9, M.CY + 9), fill=(255, 225, 150, 255))
    st = C0 + u * (M.R0 - 70) - n * 10
    for a in (0, math.pi / 2): v = np.array([math.cos(a), math.sin(a)]); d.line([tuple(st - v * 30), tuple(st + v * 30)], fill=(255, 255, 255, 255), width=4)
    s = int(W * k), int(H * k); tmp = tmp.resize(s, Image.LANCZOS)
    im.alpha_composite(tmp, (int(c[0] - M.CX * k), int(c[1] - M.CY * k)))


def two_sides(right_label, left_fn, couple_r=50):
    from shogun import shogun_layer
    im = make_bg(shogun=False)[0].copy(); sg = shogun_layer(W, H).filter(ImageFilter.GaussianBlur(2.5))   # сёгун — тенью за кругом
    sg.putalpha(sg.getchannel("A").point(lambda v: int(v * 0.4))); im.alpha_composite(sg); im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 40)))
    R = 335; L, Rc = (480, 560), (1440, 560); DX = 960                 # круги по центру своих половин и почти по центру кадра
    for c in (L, Rc):                                                   # стекло круга: фон просвечивает
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((c[0] - R, c[1] - R, c[0] + R, c[1] + R), fill=(20, 12, 34, 120)); im.alpha_composite(g)
    hal = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(hal).ellipse((Rc[0] - R - 40, Rc[1] - R - 40, Rc[0] + R + 40, Rc[1] + R + 40), fill=(255, 90, 200, 170))
    im.alpha_composite(hal.filter(ImageFilter.GaussianBlur(40)))                # неоновое свечение вокруг забитого круга
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grad_field(lay, *Rc, R); im.alpha_composite(lay); cracks(im, *Rc, R)
    glow(im, Rc[0], Rc[1], couple_r * 2.4, col=(255, 235, 245), a=120)
    round_mochi(im, Rc[0] - couple_r * 0.95, Rc[1], couple_r, "love_r", "tie"); round_mochi(im, Rc[0] + couple_r * 0.95, Rc[1], couple_r, "love_l", "bow")
    hearts(im, [(Rc[0], Rc[1] - couple_r * 1.7, couple_r * 0.34), (Rc[0] - couple_r * 0.6, Rc[1] - couple_r * 2.35, couple_r * 0.2), (Rc[0] + couple_r * 0.55, Rc[1] - couple_r * 2.7, couple_r * 0.16)])
    left_fn(im, L, R)
    for c in (L, Rc): our_ring(im, c[0], c[1], R)
    divider(im, DX, L[1])
    soft_text(im, (L[0], 32), "1 BALL", 130, ((255, 226, 238), (255, 168, 204)))
    f = 130
    while ImageFont.truetype(F_TXT, f).getlength(right_label) > 800: f -= 4
    soft_text(im, (Rc[0], 32 + (130 - f) * 0.7), right_label, f, ((255, 240, 168), (255, 190, 96)))
    return im


def divider(im, x, cy=None):
    """Разделитель: розовая линия через всю обложку (от края до края), мягкое свечение, на уровне центров кругов — цветок сакуры."""
    cy = cy or H // 2
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).rectangle((x - 10, 0, x + 10, H), fill=(255, 140, 190, 150))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im); d.rectangle((x - 3, 0, x + 3, H), fill=(255, 196, 222))
    glow(im, x, cy, 70, col=(255, 150, 200), a=150); d = ImageDraw.Draw(im)
    for j in range(5):                                                  # цветок сакуры
        an = -math.pi / 2 + j * 2 * math.pi / 5; px, py = x + math.cos(an) * 20, cy + math.sin(an) * 20
        d.ellipse((px - 17, py - 17, px + 17, py + 17), fill=(255, 196, 222))
    for j in range(5):
        an = -math.pi / 2 + j * 2 * math.pi / 5; d.line([(x, cy), (x + math.cos(an) * 30, cy + math.sin(an) * 30)], fill=(255, 150, 190), width=3)
    d.ellipse((x - 9, cy - 9, x + 9, cy + 9), fill=(255, 214, 120))


def cracks(im, cx, cy, R, seed=11):
    """Трещины на стекле переполненного круга: «паутина» от точки удара справа-сверху + ломаные лучи до обода."""
    rg = np.random.default_rng(seed); ox, oy = cx + R * 0.58, cy - R * 0.5
    segs = []
    def walk(x, y, a, L, w, depth):
        while L > 0:
            st = rg.uniform(14, 30); a += rg.uniform(-0.35, 0.35); nx, ny = x + math.cos(a) * st, y + math.sin(a) * st
            if math.hypot(nx - cx, ny - cy) > R - 4 or math.hypot(nx - cx, ny - cy) < 125: break   # пару не перечёркиваем
            segs.append(((x, y), (nx, ny), w)); x, y, L = nx, ny, L - st
            if depth < 2 and rg.random() < 0.18: walk(x, y, a + rg.choice([-1, 1]) * rg.uniform(0.5, 0.9), L * 0.45, max(1.5, w - 1), depth + 1)
    for k in range(8): walk(ox, oy, k * 2 * math.pi / 8 + rg.uniform(-0.2, 0.2), rg.uniform(90, 280), 3.0, 0)
    for rr in (22, 46):                                              # кольца паутины
        pts = []
        for k in range(12):
            a = k * 2 * math.pi / 12; q = rr * rg.uniform(0.8, 1.2); pts.append((ox + math.cos(a) * q, oy + math.sin(a) * q))
        for k in range(12):
            if rg.random() < 0.75: segs.append((pts[k], pts[(k + 1) % 12], 2.0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds, dh = ImageDraw.Draw(sh), ImageDraw.Draw(hl)
    for (a, b, w) in segs:
        ds.line([(a[0] + 2, a[1] + 2), (b[0] + 2, b[1] + 2)], fill=(60, 10, 50, 160), width=int(w + 1))
        dh.line([a, b], fill=(255, 255, 255, 235), width=int(round(w)))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((cx - R + 3, cy - R + 3, cx + R - 3, cy + R - 3), fill=255)
    gl = hl.filter(ImageFilter.GaussianBlur(5))
    for lay in (sh, gl, hl):
        from PIL import ImageChops
        lay.putalpha(ImageChops.multiply(lay.getchannel("A"), m)); im.alpha_composite(lay)
    glow(im, ox, oy, 40, col=(255, 255, 255), a=170)


def lonely(im, c, R):                                                   # одна моти катится, за ней розовый шлейф
    d = ImageDraw.Draw(im, "RGBA")
    pts = [(c[0] - 170 + 260 * t, c[1] - 110 + 230 * t * t) for t in np.linspace(0, 1, 10)]
    for j, (x, y) in enumerate(pts[:-1]):
        k = j / 9; r = 5 + 13 * k; d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 160, 205, int(40 + 150 * k)))
    glow(im, pts[-1][0], pts[-1][1], 80, a=110); round_mochi(im, pts[-1][0], pts[-1][1], 38, "happy")


def doomed(im, c, R):                                                   # катана в полный размер летит на одну моти
    a = math.radians(48); k = R / 430; m = (c[0] + math.cos(a + 0.42) * (R - 70), c[1] + math.sin(a + 0.42) * (R - 70))
    glow(im, m[0], m[1], 85, col=(150, 170, 255), a=110)
    katana_full(im, c, R, a)
    round_mochi(im, m[0], m[1], 40, "shock_r")


def thumb_a():
    save(two_sides("1 QUINTILLION", lonely), "thumb_A.jpg")


def thumb_b():
    save(two_sides("1 TRILLION", doomed), "thumb_B.jpg")


if __name__ == "__main__":
    thumb_a(); thumb_b(); print("ok")
