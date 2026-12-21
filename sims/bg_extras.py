"""Дополнения фона s2d02 (пожелание: «дополни фоны, картинку приятной и насыщенной»). Слои кладутся ПОД ветки:
луна с ореолом, горы в дымке, пагода, каменные фонари, бамбук, облака, море с бликами, холмы, светлячки-звёзды.
Каждая механика берёт свой набор (S["bgx"]) — в одном сезоне фоны родственные, но разные.
Зоны: HUD слева (x < 560), круг в центре (CX±R0+40), герой справа (x ≈ 1420–1860) — крупное рисуем по краям и снизу."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from mochi_style import W, H, CX, CY, R0

K = 2


def _layer(): return Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
def _down(l, blur=0):
    l = l.resize((W, H), Image.LANCZOS)
    return l.filter(ImageFilter.GaussianBlur(blur)) if blur else l


def moon(x=1660, y=150, r=62, col=(255, 236, 214), glow=(255, 210, 220)):
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    for k, a in ((5.0, 14), (3.2, 22), (2.0, 34)):
        d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=glow + (a,))
    l = l.filter(ImageFilter.GaussianBlur(40)); d = ImageDraw.Draw(l)
    d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,))
    rg = np.random.default_rng(5)
    for _ in range(7):                                                    # «моря» на луне
        a, q, s = rg.uniform(0, 6.28), rg.uniform(0, 0.6) * r, rg.uniform(0.12, 0.28) * r
        d.ellipse((x + q * math.cos(a) - s, y + q * math.sin(a) - s, x + q * math.cos(a) + s, y + q * math.sin(a) + s), fill=(232, 208, 196, 120))
    return l


def mountains(cols, y0=820, seed=3, peaks=False):
    """Слои гор снизу (дальние светлее), между слоями — туман."""
    l = _layer(); d = ImageDraw.Draw(l); rg = np.random.default_rng(seed)
    for i, c in enumerate(cols):
        base = (y0 + i * 70) * K; pts = [(0, H * K)]; x = 0.0; amp = (150 - i * 30) * K
        ph = rg.uniform(0, 6.28)
        while x <= W * K:
            y = base - amp * (0.5 + 0.5 * math.sin(x / (W * K) * (3 + i) * math.pi + ph)) * (0.6 + 0.4 * math.sin(x / 97.0 + i))
            if peaks and i == 0: y -= 220 * K * math.exp(-((x - 0.80 * W * K) / (230 * K)) ** 2)        # силуэт большой горы справа
            pts.append((x, y)); x += 6 * K
        pts.append((W * K, H * K)); d.polygon(pts, fill=c + (255,))
        if peaks and i == 0:                                              # снежная шапка
            cx_ = 0.80 * W * K; top = base - amp - 220 * K
            d.polygon([(cx_ - 60 * K, top + 70 * K), (cx_, top + 4 * K), (cx_ + 64 * K, top + 72 * K), (cx_ + 20 * K, top + 56 * K), (cx_ - 14 * K, top + 66 * K)], fill=(238, 236, 248, 230))
        mist = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0)); ImageDraw.Draw(mist).rectangle((0, base - 40 * K, W * K, base + 60 * K), fill=(200, 210, 240, 26))
        l.alpha_composite(mist.filter(ImageFilter.GaussianBlur(30 * K)))
    return _down(l)


def pagoda(x=1300, y=1000, s=1.0, col=(16, 20, 40)):
    l = _layer(); d = ImageDraw.Draw(l); x, y = x * K, y * K; s *= K
    for i in range(4):
        w = (120 - 22 * i) * s; yy = y - i * 70 * s
        d.polygon([(x - w, yy - 40 * s), (x + w, yy - 40 * s), (x + w * 0.7, yy - 62 * s), (x - w * 0.7, yy - 62 * s)], fill=col + (255,))
        d.polygon([(x - w * 1.15, yy - 40 * s), (x - w * 0.9, yy - 50 * s), (x + w * 0.9, yy - 50 * s), (x + w * 1.15, yy - 40 * s), (x + w, yy - 34 * s), (x - w, yy - 34 * s)], fill=col + (255,))
        d.rectangle((x - w * 0.55, yy - 34 * s, x + w * 0.55, yy), fill=col + (255,))
        for j in range(-1, 2):                                            # тёплые окошки
            d.rectangle((x + j * 22 * s - 5 * s, yy - 26 * s, x + j * 22 * s + 5 * s, yy - 12 * s), fill=(255, 190, 110, 200))
    d.line([(x, y - 4 * 70 * s - 40 * s), (x, y - 4 * 70 * s - 120 * s)], fill=col + (255,), width=int(5 * s))
    return _down(l)


def lanterns(spots, col=(255, 186, 110)):
    """Каменные фонари-торо с тёплым светом."""
    l = _layer(); d = ImageDraw.Draw(l); glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    for x, y, s in spots:
        X, Y, S = x * K, y * K, s * K; st = (34, 34, 52, 255)
        d.rectangle((X - 14 * S, Y - 10 * S, X + 14 * S, Y), fill=st); d.rectangle((X - 6 * S, Y - 60 * S, X + 6 * S, Y - 10 * S), fill=st)
        d.rectangle((X - 18 * S, Y - 92 * S, X + 18 * S, Y - 60 * S), fill=st)
        d.rectangle((X - 10 * S, Y - 86 * S, X + 10 * S, Y - 66 * S), fill=col + (255,))
        d.polygon([(X - 30 * S, Y - 92 * S), (X + 30 * S, Y - 92 * S), (X + 8 * S, Y - 112 * S), (X - 8 * S, Y - 112 * S)], fill=st)
        for r_, a in ((110, 30), (60, 60), (30, 90)): g.ellipse((x - r_ * s, y - 76 * s - r_ * s, x + r_ * s, y - 76 * s + r_ * s), fill=col + (a,))
    out = _down(l); gl = glow.filter(ImageFilter.GaussianBlur(26)); gl.alpha_composite(out); return gl


def bamboo(xs, col=(18, 36, 40), seed=2):
    l = _layer(); d = ImageDraw.Draw(l); rg = np.random.default_rng(seed)
    for x in xs:
        X = x * K; w = rg.uniform(10, 16) * K; lean = rg.uniform(-0.05, 0.05)
        for y in range(0, H * K, int(90 * K)):
            x0 = X + lean * y; d.rectangle((x0 - w / 2, y + 3 * K, x0 + w / 2, y + 88 * K), fill=col + (255,))
            d.ellipse((x0 - w * 0.7, y - 2 * K, x0 + w * 0.7, y + 5 * K), fill=col + (255,))
            if rg.random() < 0.5:                                          # листья
                sg = rg.choice([-1, 1]); lx, ly = x0 + sg * w / 2, y + 10 * K
                d.polygon([(lx, ly), (lx + sg * 70 * K, ly + 16 * K), (lx + sg * 10 * K, ly + 8 * K)], fill=col + (255,))
    return _down(l, 1)


def clouds(spots, col=(255, 236, 244), a=70, seed=4):
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l); rg = np.random.default_rng(seed)
    for x, y, s in spots:
        for _ in range(9):
            dx, dy, r = rg.uniform(-120, 120) * s, rg.uniform(-26, 18) * s, rg.uniform(40, 80) * s
            d.ellipse((x + dx - r, y + dy - r * 0.6, x + dx + r, y + dy + r * 0.6), fill=col + (a,))
    return l.filter(ImageFilter.GaussianBlur(14))


def sea(y0=930, col=(20, 70, 90), glint=(255, 236, 190), sun_x=1600):
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    d.rectangle((0, y0, W, H), fill=col + (235,)); rg = np.random.default_rng(8)
    for _ in range(240):                                                  # блики на воде под солнцем
        y = rg.uniform(y0 + 4, H); spread = 40 + (y - y0) * 1.2; x = sun_x + rg.normal(0, spread)
        w_ = rg.uniform(6, 26); d.line([(x - w_, y), (x + w_, y)], fill=glint + (int(rg.uniform(60, 170)),), width=2)
    return l


def hills(cols, y0=860, seed=6):
    l = _layer(); d = ImageDraw.Draw(l); rg = np.random.default_rng(seed)
    for i, c in enumerate(cols):
        base = (y0 + i * 60) * K; ph = rg.uniform(0, 6.28); pts = [(0, H * K)]
        for x in range(0, W * K + 1, 8 * K):
            pts.append((x, base - 70 * K * (0.5 + 0.5 * math.sin(x / (W * K) * 2.2 * math.pi + ph))))
        pts.append((W * K, H * K)); d.polygon(pts, fill=c + (255,))
        for _ in range(16 - 4 * i):                                       # круглые деревья на холмах
            x = rg.uniform(0, W * K); y = base - 70 * K * (0.5 + 0.5 * math.sin(x / (W * K) * 2.2 * math.pi + ph)); r = rg.uniform(16, 30) * K
            tc = tuple(min(255, int(v * 1.25)) for v in c)
            d.ellipse((x - r, y - r * 1.6, x + r, y + r * 0.2), fill=tc + (255,))
    return _down(l)


def sparkles(n=60, col=(255, 240, 180), seed=9, ymin=0, ymax=H):
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l); rg = np.random.default_rng(seed)
    for _ in range(n):
        x, y = rg.uniform(0, W), rg.uniform(ymin, ymax)
        if math.hypot(x - CX, y - CY) < R0 + 40 or x < 560: continue
        r = rg.uniform(1.5, 3.5); d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(rg.uniform(120, 230)),))
    g = l.filter(ImageFilter.GaussianBlur(4)); g.alpha_composite(l); return g


def sun_glow(x=1640, y=260, col=(255, 200, 150), r=380, a=90):
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    for k, al in ((1.0, a * 0.35), (0.6, a * 0.6), (0.3, a)): d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=col + (int(al),))
    return l.filter(ImageFilter.GaussianBlur(60))


def build(names):
    """Список слоёв по именам (в порядке «дальше → ближе»)."""
    out = []
    for n in names:
        if n == "moon": out.append(moon())
        elif n == "moon_left": out.append(moon(x=300, y=110, r=46))
        elif n == "fuji": out.append(mountains([(42, 52, 92), (28, 36, 70), (16, 20, 44)], y0=800, peaks=True))
        elif n == "mount_night": out.append(mountains([(38, 44, 84), (24, 28, 58), (14, 16, 36)], y0=830, seed=11))
        elif n == "pagoda": out.append(pagoda(1310, 1000, 0.9))
        elif n == "lanterns": out.append(lanterns([(1260, 1050, 0.8), (640, 1060, 0.7)]))
        elif n == "bamboo": out.append(bamboo([1230, 1290, 1880, 1905, 600, 650]))
        elif n == "fireflies": out.append(sparkles(70, (200, 255, 160), 12, 300, H))
        elif n == "spring_hills": out.append(hills([(112, 70, 120), (86, 50, 100), (60, 34, 78)], y0=860))
        elif n == "dawn": out.append(sun_glow(1640, 240, (255, 190, 200), 420, 80))
        elif n == "spring_clouds": out.append(clouds([(1500, 120, 1.0), (760, 60, 0.8), (1820, 300, 0.7)], (255, 220, 236), 60))
        elif n == "crystal_cave": out.append(mountains([(66, 40, 100), (46, 26, 80), (30, 16, 58)], y0=840, seed=21))
        elif n == "crystals_glow": out.append(sparkles(80, (230, 190, 255), 22, 600, H))
        elif n == "summer_sun": out.append(sun_glow(1660, 220, (255, 226, 170), 460, 100))
        elif n == "summer_clouds": out.append(clouds([(1480, 130, 1.2), (820, 70, 0.9), (1880, 320, 0.8), (300, 60, 0.7)], (255, 250, 240), 75))
        elif n == "sea": out.append(sea(950, (18, 74, 92), (255, 236, 190), 1600))
        elif n == "summer_hills": out.append(hills([(30, 110, 100), (20, 86, 80), (12, 60, 58)], y0=880, seed=7))
        elif n == "fields": out.append(hills([(60, 120, 80), (40, 96, 64), (26, 70, 50)], y0=900, seed=13))
    return out
