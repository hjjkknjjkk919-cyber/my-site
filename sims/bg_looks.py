"""Фоны s2d02 по механикам («дополни фоны, картинку приятной и насыщенной»). У каждой механики своё время суток, небо, светило,
дальний план, флора по краям и земля; внутри сезона фоны родственные, но разные (по отчёту критика):
  ночь  #1 сумерки (луна над Фудзи)   #2 полночь (луна в зените, пагода, горят фонари)   #3 предрассвет (бледная луна, туман, полоса зари)
  весна #4 дождливый вечер (глициния, гортензии, пруд)   #5 после дождя (радуга)   #6 ясная ночь (полумесяц, ирисы, светлячки)
  лето  #7 утро (вьюнок на бамбуковом заборе, фурин)   #8 полдень (подсолнухи, кучевые облака)   #9 золотой час (низкое солнце)
make_look(k, hero=True) -> (bg, dust, halo) как у mochi_style.make_bg. Зоны: HUD слева (x < 560, y 150–920), круг в центре (CX±R0),
герой справа (x ≈ 1420–1900). Крупное — по краям, сверху и снизу; дальний план внутри круга приглушён (стекло не рябит)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from mochi_style import W, H, CX, CY, R0, PALETTES, BLOOM, _regrade
from vine_ring import _poly_line

K = 2
LOOKS = {
    1: dict(pal="night", sky=[(0, (8, 12, 40)), (.55, (36, 40, 92)), (.84, (78, 50, 104)), (1, (214, 112, 92))],
            moon=(1525, 235, 96), clouds="night", far=["fuji"], flora="sakura", ground=["lanterns_dim"], grade="dusk", stars=0.8),
    2: dict(pal="night", sky=[(0, (4, 6, 22)), (.6, (18, 24, 60)), (1, (34, 36, 86))],
            moon=(1240, 92, 58), clouds="night_thin", far=["range_night", "pagoda"], flora="sakura", ground=["lanterns"], grade="midnight", stars=1.0),
    3: dict(pal="night", sky=[(0, (12, 16, 52)), (.6, (46, 62, 128)), (.92, (92, 110, 170)), (1, (242, 196, 160))],
            moon=(196, 92, 40), moon_pale=True, far=["hills_dawn", "mist"], flora="sakura", ground=["fireflies"], grade="predawn", stars=0.45),
    4: dict(pal="spring", sky=[(0, (40, 30, 84)), (.6, (82, 62, 140)), (1, (128, 96, 176))],
            far=["rain_hills"], flora="wisteria", ground=["pond", "hydrangea"], grade="rainy", stars=0.0, rain=0.75),
    5: dict(pal="spring", sky=[(0, (110, 182, 236)), (.6, (182, 214, 240)), (1, (255, 214, 186))],
            far=["rainbow", "clouds_day"], flora="wisteria", ground=["hydrangea"], grade="after_rain", stars=0.0, rain=0.0, day=True),
    6: dict(pal="spring", sky=[(0, (14, 14, 46)), (.6, (40, 32, 96)), (1, (84, 58, 138))],
            crescent=(1545, 150, 62), far=["range_spring"], flora="wisteria", ground=["iris", "fireflies"], grade="spring_night", stars=1.0, rain=0.0),
    7: dict(pal="summer", sky=[(0, (92, 182, 244)), (.65, (176, 222, 250)), (1, (226, 244, 255))],
            sun=(1745, 118, 70, (255, 246, 214)), far=["clouds_day"], flora=None, ground=["fence_glory", "furin"], grade="morning", stars=0.0, rain=0.0, day=True),
    8: dict(pal="summer", sky=[(0, (38, 140, 240)), (.6, (104, 186, 250)), (1, (170, 220, 255))],
            sun=(1250, 70, 58, (255, 252, 230)), far=["cumulus"], flora="sunflower", ground=["fence"], grade="noon", stars=0.0, rain=0.0, day=True),
    9: dict(pal="summer", sky=[(0, (70, 150, 220)), (.55, (170, 180, 206)), (.85, (255, 186, 132)), (1, (255, 150, 96))],
            sun=(1470, 860, 92, (255, 214, 140)), far=["clouds_gold"], flora="sunflower_back", ground=["fence_back"], grade="golden", stars=0.0, rain=0.0, day=True),
    10: dict(pal="sunset", sky=[(0, (58, 34, 104)), (.34, (142, 54, 120)), (.62, (236, 96, 88)), (.82, (255, 164, 84)), (1, (255, 206, 120))],
             sun=(1395, 846, 104, (255, 190, 110)), far=["clouds_fire", "sea", "torii_sea", "birds"], flora="susuki", ground=[], grade="sunset", stars=0.0, rain=0.0),
    11: dict(pal="sunset", sky=[(0, (26, 30, 78)), (.5, (78, 60, 122)), (.8, (214, 104, 104)), (1, (255, 176, 120))],
             crescent=(1250, 120, 46), far=["range_dusk", "birds"], flora="susuki", ground=["lanterns"], grade="sunset", stars=0.45, rain=0.0),
}
GRADES = {   # sat — насыщенность, con — S-кривая, sh/hi — тонировка теней/светов, vig — виньетка
    "dusk":         dict(sat=1.25, con=0.16, sh=(20, 22, 70), shk=0.10, hi=(255, 226, 214), hik=0.06, vig=0.30),
    "midnight":     dict(sat=1.22, con=0.18, sh=(10, 14, 48), shk=0.12, hi=(255, 222, 190), hik=0.07, vig=0.32),
    "predawn":      dict(sat=1.22, con=0.14, sh=(24, 30, 80), shk=0.10, hi=(255, 226, 206), hik=0.07, vig=0.28),
    "rainy":        dict(sat=1.30, con=0.15, sh=(40, 30, 90), shk=0.10, hi=(240, 226, 255), hik=0.06, vig=0.24),
    "after_rain":   dict(sat=1.28, con=0.12, sh=(60, 70, 120), shk=0.08, hi=(255, 240, 224), hik=0.06, vig=0.16),
    "spring_night": dict(sat=1.30, con=0.16, sh=(24, 16, 70), shk=0.12, hi=(246, 230, 255), hik=0.06, vig=0.28),
    "morning":      dict(sat=1.30, con=0.10, sh=(30, 90, 110), shk=0.10, hi=(255, 248, 230), hik=0.06, vig=0.12),
    "noon":         dict(sat=1.32, con=0.12, sh=(20, 80, 110), shk=0.10, hi=(255, 252, 236), hik=0.05, vig=0.12),
    "golden":       dict(sat=1.30, con=0.12, sh=(60, 40, 90), shk=0.10, hi=(255, 214, 150), hik=0.10, vig=0.16),
    "sunset":       dict(sat=1.24, con=0.14, sh=(70, 20, 70), shk=0.10, hi=(255, 210, 150), hik=0.08, vig=0.24),
}


# ---------------- примитивы ----------------
def _L(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def _LK(): return Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
def _down(l, blur=0):
    l = l.resize((W, H), Image.LANCZOS)
    return l.filter(ImageFilter.GaussianBlur(blur)) if blur else l


def _circle_mask(k_in):
    """1 снаружи круга, k_in внутри (мягкий край): дальний план за стеклом приглушён."""
    m = Image.new("L", (W, H), 255); ImageDraw.Draw(m).ellipse((CX - R0 - 14, CY - R0 - 14, CX + R0 + 14, CY + R0 + 14), fill=int(255 * k_in))
    return np.asarray(m.filter(ImageFilter.GaussianBlur(18)), np.float32) / 255


def _put(bg, lay, mask=None, a=1.0):
    if mask is not None or a != 1.0:
        al = np.asarray(lay.getchannel("A"), np.float32) * (a if mask is None else mask * a)
        lay = lay.copy(); lay.putalpha(Image.fromarray(np.clip(al, 0, 255).astype(np.uint8)))
    bg.alpha_composite(lay)


def sky(stops):
    ys = np.linspace(0, 1, H); cols = np.stack([np.interp(ys, [s for s, _ in stops], [c[i] for _, c in stops]) for i in range(3)], -1)
    yy, xx = np.mgrid[0:H, 0:W]; e = np.clip(np.hypot((xx - CX) / W, (yy - CY) / H) * 0.22, 0, 0.2)[..., None]   # чуть темнее к углам
    a = cols[:, None, :] * (1 - e)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def star_field(n, seed, ymax=0.8, a=1.0):
    l = _L(); d = ImageDraw.Draw(l); rg = np.random.default_rng(seed)
    for _ in range(n):
        x, y = rg.uniform(0, W), rg.uniform(0, H * ymax) ** 1.0; r = rg.choice([0.6, 0.9, 1.3], p=[.6, .3, .1])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 236, 255, int(rg.uniform(70, 200) * a)))
    return l


def moon(x, y, r, pale=False):
    l = _L(); d = ImageDraw.Draw(l); col = (236, 236, 246) if pale else (255, 241, 208); glow = (190, 200, 255) if pale else (255, 226, 200)
    for k_, a in ((4.2, 16 if pale else 26), (2.6, 24 if pale else 40), (1.6, 34 if pale else 60)):
        d.ellipse((x - r * k_, y - r * k_, x + r * k_, y + r * k_), fill=glow + (a,))
    l = l.filter(ImageFilter.GaussianBlur(r * 0.55)); d = ImageDraw.Draw(l)
    d.ellipse((x - r, y - r, x + r, y + r), fill=col + (235 if pale else 255,))
    rg = np.random.default_rng(5)
    for _ in range(9):                                                    # «моря» и кратеры
        a_, q, s = rg.uniform(0, 6.28), rg.uniform(0, 0.62) * r, rg.uniform(0.06, 0.16) * r
        cx_, cy_ = x + q * math.cos(a_), y + q * math.sin(a_)
        d.ellipse((cx_ - s, cy_ - s, cx_ + s, cy_ + s), fill=(240, 226, 196, 255) if not pale else (222, 224, 236, 235))
    sh = _L(); ImageDraw.Draw(sh).ellipse((x - r * 0.7, y - r * 0.9, x + r * 1.2, y + r * 1.1), fill=(0, 0, 0, 0))
    return l


def crescent(x, y, r, col=(255, 240, 200)):
    l = _L(); d = ImageDraw.Draw(l)
    for k_, a in ((4.0, 18), (2.4, 30), (1.5, 44)): d.ellipse((x - r * k_, y - r * k_, x + r * k_, y + r * k_), fill=(230, 210, 255, a))
    l = l.filter(ImageFilter.GaussianBlur(r * 0.6))
    m = Image.new("L", (W * K, H * K), 0); g = ImageDraw.Draw(m); X, Y, RK = x * K, y * K, r * K
    g.ellipse((X - RK, Y - RK, X + RK, Y + RK), fill=255); g.ellipse((X - RK * 0.45, Y - RK * 1.12, X + RK * 1.45, Y + RK * 0.78), fill=0)
    m = m.resize((W, H), Image.LANCZOS); c = Image.new("RGBA", (W, H), col + (255,)); c.putalpha(m); l.alpha_composite(c)
    return l


def sun(x, y, r, col, rays=12):
    l = _L(); d = ImageDraw.Draw(l)
    for k_, a in ((5.0, 40), (3.0, 60), (1.8, 90)): d.ellipse((x - r * k_, y - r * k_, x + r * k_, y + r * k_), fill=col + (a,))
    l = l.filter(ImageFilter.GaussianBlur(r * 0.9))
    ry = _L(); g = ImageDraw.Draw(ry)
    for i in range(rays):                                                 # лучи
        a = i * 2 * math.pi / rays + 0.13; w_ = 0.07
        g.polygon([(x, y), (x + 420 * math.cos(a - w_), y + 420 * math.sin(a - w_)), (x + 420 * math.cos(a + w_), y + 420 * math.sin(a + w_))], fill=col + (30,))
    l.alpha_composite(ry.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(l); d.ellipse((x - r * 1.14, y - r * 1.14, x + r * 1.14, y + r * 1.14), fill=(255, 214, 120, 150))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 236, 150, 255)); d.ellipse((x - r * 0.72, y - r * 0.72, x + r * 0.62, y + r * 0.62), fill=(255, 250, 214, 255))
    return l


def cloud_blobs(spots, top, bot, seed, a=255, blur=1.2):
    """Кучевое облако: объединение кругов над плоским дном; сверху светлое, к низу в тени (top/bot — цвета)."""
    out = _L(); rg = np.random.default_rng(seed)
    for x, y, s in spots:
        m = Image.new("L", (W * K, H * K), 0); g = ImageDraw.Draw(m); base = (y + 26 * s) * K
        blobs = [(0, -34, 62), (-70, -14, 46), (66, -18, 50), (-128, 4, 32), (124, 2, 34), (-30, -58, 40), (34, -52, 44)]
        for dx, dy, r in blobs:
            dx, dy, r = (dx + rg.uniform(-10, 10)) * s, (dy + rg.uniform(-6, 6)) * s, r * s * rg.uniform(0.9, 1.1)
            g.ellipse(((x + dx - r) * K, (y + dy - r) * K, (x + dx + r) * K, (y + dy + r) * K), fill=255)
        g.rectangle((0, base, W * K, H * K), fill=0)
        g.rounded_rectangle(((x - 150 * s) * K, base - 30 * s * K, (x + 150 * s) * K, base), 14 * s * K, fill=255)
        m = m.resize((W, H), Image.LANCZOS)
        yy = np.arange(H, dtype=np.float32)[:, None]; t_ = np.clip((yy - (y - 100 * s)) / (130 * s), 0, 1) ** 1.3
        col = np.array(top, np.float32)[None, None] * (1 - t_[..., None]) + np.array(bot, np.float32)[None, None] * t_[..., None]
        lay = Image.fromarray(np.dstack([np.broadcast_to(col, (H, W, 3)), np.asarray(m, np.float32) * a / 255]).astype(np.uint8), "RGBA")
        out.alpha_composite(lay)
    return out.filter(ImageFilter.GaussianBlur(blur))


def night_clouds(spots, col, seed, a=90):
    l = _L(); d = ImageDraw.Draw(l); rg = np.random.default_rng(seed)
    for x, y, s in spots:
        for _ in range(7):
            dx, dy, w_ = rg.uniform(-200, 200) * s, rg.uniform(-10, 10) * s, rg.uniform(120, 260) * s
            d.ellipse((x + dx - w_, y + dy - 14 * s, x + dx + w_, y + dy + 14 * s), fill=col + (a,))
    return l.filter(ImageFilter.GaussianBlur(9))


def fuji(px, py, base_y, half, col, snow):
    lk = _LK(); d = ImageDraw.Draw(lk); pts = []
    for u in np.linspace(-2.6, 2.6, 421):                                 # подножие плавно уходит за край кадра (без «обрыва квадратом»)
        a = abs(u); f_ = a ** 0.62 if a <= 1 else 1 + 0.62 * (a - 1) - 0.12 * (a - 1) ** 2
        x = px + u * half; y = py + (base_y - py) * f_
        if a < 0.09: y = py + 6 * math.sin(u * 70)                         # плоская срезанная вершина
        pts.append((x * K, min(y, H + 40) * K))
    d.polygon([(pts[0][0], (H + 40) * K)] + pts + [(pts[-1][0], (H + 40) * K)], fill=col + (255,))
    hz = np.clip((np.arange(H * K) / K - (base_y - 170)) / 260.0, 0, 1) ** 1.3   # дымка у подножия: гора тает в сумерках
    am = Image.fromarray((255 * (1 - 0.55 * hz)).astype(np.uint8)[:, None].repeat(W * K, 1), "L")
    lk.putalpha(ImageChops.multiply(lk.getchannel("A"), am))
    sn = []; rg = np.random.default_rng(4)
    for u in np.linspace(-0.3, 0.3, 25):
        x = px + u * half; y = py + (base_y - py) * (abs(u) ** 0.62)
        sn.append((x * K, (y + (0 if abs(u) > 0.27 else rg.uniform(18, 46) * (1 - abs(u) / 0.3))) * K))
    top = [(px + u * half, py + (base_y - py) * (abs(u) ** 0.62)) for u in np.linspace(0.3, -0.3, 25)]
    d.polygon(sn + [(x * K, y * K) for x, y in top], fill=snow + (255,))
    return _down(lk)


def ridge(cols, y0, seed, amp=110, step=60, freq=3.0):
    lk = _LK(); d = ImageDraw.Draw(lk); rg = np.random.default_rng(seed)
    for i, c in enumerate(cols):
        base = y0 + i * step; ph = rg.uniform(0, 6.28); a_ = amp * (1 - 0.25 * i); pts = [(0, H * K)]
        for x in range(0, W + 1, 6):
            y = base - a_ * (0.55 + 0.45 * math.sin(x / W * (freq + i) * math.pi + ph)) * (0.7 + 0.3 * math.sin(x / 83.0 + i * 2))
            pts.append((x * K, y * K))
        pts.append((W * K, H * K)); d.polygon(pts, fill=c + (255,))
    return _down(lk)


def mist(y, h, col, a):
    l = _L(); ImageDraw.Draw(l).rectangle((0, y, W, y + h), fill=col + (a,)); return l.filter(ImageFilter.GaussianBlur(h * 0.45))


def pagoda(x, y, s, col, win=(255, 196, 120)):
    lk = _LK(); d = ImageDraw.Draw(lk); X, Y, S = x * K, y * K, s * K
    for i in range(5):
        w = (110 - 17 * i) * S; yy = Y - i * 64 * S
        d.rectangle((X - w * 0.52, yy - 30 * S, X + w * 0.52, yy), fill=col + (255,))
        for j in (-1, 0, 1): d.rectangle((X + j * 20 * S - 5 * S, yy - 24 * S, X + j * 20 * S + 5 * S, yy - 8 * S), fill=win + (230,))
        d.polygon([(X - w * 1.2, yy - 30 * S), (X - w * 0.95, yy - 42 * S), (X - w * 0.62, yy - 50 * S), (X + w * 0.62, yy - 50 * S),
                   (X + w * 0.95, yy - 42 * S), (X + w * 1.2, yy - 30 * S), (X + w * 1.08, yy - 27 * S), (X - w * 1.08, yy - 27 * S)], fill=col + (255,))
    top = Y - 5 * 64 * S; d.rectangle((X - 3 * S, top - 96 * S, X + 3 * S, top + 2 * S), fill=col + (255,))
    for i in range(5): d.ellipse((X - 8 * S, top - (20 + 14 * i) * S - 4 * S, X + 8 * S, top - (20 + 14 * i) * S + 4 * S), fill=col + (255,))
    return _down(lk)


def lantern(x, y, s, lit=True, col=(255, 180, 90)):
    """Каменный фонарь-торо; lit — горит (тёплый ореол)."""
    out = _L(); lk = _LK(); d = ImageDraw.Draw(lk); X, Y, S = x * K, y * K, s * K; st = (40, 40, 62, 255); hi = (70, 70, 98, 255)
    if lit:
        g = _L(); gd = ImageDraw.Draw(g)
        for r_, a in ((170, 34), (90, 60), (44, 110)): gd.ellipse((x - r_ * s, y - 118 * s - r_ * s, x + r_ * s, y - 118 * s + r_ * s), fill=col + (a,))
        out.alpha_composite(g.filter(ImageFilter.GaussianBlur(30 * s)))
    d.polygon([(X - 34 * S, Y), (X + 34 * S, Y), (X + 26 * S, Y - 16 * S), (X - 26 * S, Y - 16 * S)], fill=st)
    d.rectangle((X - 10 * S, Y - 78 * S, X + 10 * S, Y - 16 * S), fill=st); d.rectangle((X - 10 * S, Y - 78 * S, X - 5 * S, Y - 16 * S), fill=hi)
    d.rectangle((X - 26 * S, Y - 92 * S, X + 26 * S, Y - 78 * S), fill=st)
    d.rectangle((X - 20 * S, Y - 140 * S, X + 20 * S, Y - 92 * S), fill=st)
    d.rectangle((X - 13 * S, Y - 132 * S, X + 13 * S, Y - 100 * S), fill=(col + (255,)) if lit else (60, 58, 84, 255))
    d.polygon([(X - 46 * S, Y - 140 * S), (X + 46 * S, Y - 140 * S), (X + 14 * S, Y - 166 * S), (X - 14 * S, Y - 166 * S)], fill=st)
    d.ellipse((X - 8 * S, Y - 182 * S, X + 8 * S, Y - 164 * S), fill=st)
    out.alpha_composite(_down(lk)); return out


def fireflies(n, seed, col=(214, 255, 150), zone=None):
    l = _L(); d = ImageDraw.Draw(l); rg = np.random.default_rng(seed); k = 0
    while k < n:
        x, y = rg.uniform(0, W), rg.uniform(H * 0.35, H)
        if math.hypot(x - CX, y - CY) < R0 + 40 or (x < 560 and 140 < y < 930): continue
        r = rg.uniform(1.8, 3.4); d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(rg.uniform(150, 240)),)); k += 1
    g = l.filter(ImageFilter.GaussianBlur(5)); g.alpha_composite(l.filter(ImageFilter.GaussianBlur(1.6))); g.alpha_composite(l); return g


def rainbow(cx, cy, r, w, a=80):
    l = _L(); d = ImageDraw.Draw(l)
    cols = [(255, 90, 90), (255, 160, 70), (255, 226, 90), (110, 214, 110), (90, 170, 255), (120, 110, 230), (176, 110, 220)]
    for i, c in enumerate(cols):
        rr = r - i * w; d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=c + (a,), width=int(w + 1))
    return l.filter(ImageFilter.GaussianBlur(4))


# ---------------- флора ----------------
def _leaf(d, bx, by, a, L, Wd, col, pw=0.8):
    dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx; us = np.linspace(0, 1, 12)
    side = lambda s_: [(bx + dx * L * u + s_ * nx * Wd * math.sin(math.pi * u) ** pw, by + dy * L * u + s_ * ny * Wd * math.sin(math.pi * u) ** pw) for u in us]
    d.polygon(side(1) + side(-1)[::-1], fill=col)


def _raceme(d, x, y, L, rg, c_top=(222, 196, 255), c_tip=(120, 76, 200), c_hi=(246, 236, 255), sway=0.0):
    """Кисть глицинии, висит вниз от (x, y) (в 2×)."""
    n = max(6, int(L / (3.4 * K))); path = []; px, py = x, y
    for i in range(n):
        path.append((px, py)); px += math.sin(sway + i * 0.05) * 0.8 * K; py += 3.4 * K
    for i in range(n - 1, -1, -1):
        s = i / (n - 1); rf = (7.0 - 4.6 * s) * K; cx_, cy_ = path[i]
        c0 = tuple(int(a + (b - a) * s ** 0.8) for a, b in zip(c_top, c_tip)); c1 = tuple(int(a + (b - a) * s ** 0.8) for a, b in zip(c_hi, c_top))
        for _ in range(2):
            jx, jy = rg.normal(0, 3.4 * (1 - s) + 0.8, 2) * K
            d.ellipse((cx_ + jx - rf, cy_ + jy - rf * 0.85, cx_ + jx + rf, cy_ + jy + rf * 0.85), fill=c0 + (255,))
            d.ellipse((cx_ + jx - rf * 0.6, cy_ + jy - rf * 0.7, cx_ + jx + rf * 0.4, cy_ + jy + rf * 0.2), fill=c1 + (255,))


def _top_limit(x):
    """Сколько можно свисать сверху в точке x, не задевая HUD/круг/героя."""
    if x < 540: return 118
    if x < CX + R0 + 20:
        dx = abs(x - CX); top = CY - math.sqrt(max(0.0, (R0 + 26) ** 2 - dx * dx)) if dx < R0 + 26 else 260
        return max(40, min(260, top - 14))
    if x < 1450: return 230
    return 70


def wisteria_top(seed, c_top=(222, 196, 255), c_tip=(120, 76, 200)):
    lk = _LK(); d = ImageDraw.Draw(lk); rg = np.random.default_rng(seed)
    vine = [(x * K, (10 + 12 * math.sin(x / 130.0) + 6 * math.sin(x / 47.0)) * K) for x in range(-20, W + 21, 6)]
    for x in np.arange(-10, W + 10, 26) + rg.uniform(0, 10):                 # листва под лозой
        vy = 10 + 12 * math.sin(x / 130.0) + 6 * math.sin(x / 47.0)
        for _ in range(3):
            a = math.pi / 2 + rg.uniform(-1.3, 1.3); _leaf(d, x * K, vy * K, a, rg.uniform(16, 26) * K, 5 * K, [(70, 128, 78), (54, 108, 66), (88, 150, 92)][rg.integers(3)] + (255,))
    _poly_line(d, vine, (70, 48, 40, 255), 7 * K); _poly_line(d, vine, (104, 74, 58, 255), 3 * K)
    xs = np.arange(8, W, 34) + rg.uniform(-8, 8, len(np.arange(8, W, 34)))
    for x in xs:
        lim = _top_limit(x); L = rg.uniform(0.55, 1.0) * lim
        if L < 30: continue
        vy = 12 + 12 * math.sin(x / 130.0) + 6 * math.sin(x / 47.0)
        _raceme(d, x * K, vy * K, L * K, rg, c_top, c_tip, sway=rg.uniform(0, 6))
    return _down(lk)


def hydrangea(spots, seed, cols):
    lk = _LK(); d = ImageDraw.Draw(lk); rg = np.random.default_rng(seed)
    for x, y, r in spots:                                                 # листья
        for _ in range(7):
            a = rg.uniform(math.pi * 0.9, math.pi * 2.1); _leaf(d, x * K, (y + r * 0.4) * K, a, r * rg.uniform(0.9, 1.3) * K, r * 0.38 * K, [(40, 96, 70), (56, 118, 80)][rg.integers(2)] + (255,), 0.7)
    for x, y, r in spots:
        base = cols[rg.integers(len(cols))]
        d.ellipse(((x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K), fill=tuple(int(v * 0.55) for v in base) + (255,))
        for _ in range(int(r * 2.4)):                                     # соцветие из четырёхлепестковых цветков
            a, q = rg.uniform(0, 6.28), math.sqrt(rg.uniform(0, 1)) * r * 0.9; fx, fy = x + q * math.cos(a), y + q * math.sin(a)
            lit = 0.75 + 0.35 * (-(fx - x) * 0.5 - (fy - y)) / r; s = rg.uniform(5, 8)
            c = tuple(int(min(255, v * lit)) for v in base); rot = rg.uniform(0, 1.6)
            for j in range(4):
                b = rot + j * math.pi / 2; px, py = fx + math.cos(b) * s * 0.55, fy + math.sin(b) * s * 0.55
                d.ellipse(((px - s * 0.5) * K, (py - s * 0.5) * K, (px + s * 0.5) * K, (py + s * 0.5) * K), fill=c + (255,))
            d.ellipse(((fx - 1.4) * K, (fy - 1.4) * K, (fx + 1.4) * K, (fy + 1.4) * K), fill=(255, 250, 230, 255))
    return _down(lk)


def iris(spots, seed):
    lk = _LK(); d = ImageDraw.Draw(lk); rg = np.random.default_rng(seed)
    for x, y, s in spots:
        for _ in range(5):                                                 # листья-мечи
            a = -math.pi / 2 + rg.uniform(-0.35, 0.35); _leaf(d, (x + rg.uniform(-20, 20)) * K, (y + 80 * s) * K, a, rg.uniform(110, 170) * s * K, 7 * s * K, (46, 110, 70, 255), 0.4)
        fx, fy = x, y; d.line([(fx * K, (y + 80 * s) * K), (fx * K, fy * K)], fill=(54, 120, 72, 255), width=int(4 * s * K))
        for a, L_, col in ((-math.pi / 2, 30, (150, 110, 240)), (-math.pi / 2 - 1.1, 26, (150, 110, 240)), (-math.pi / 2 + 1.1, 26, (150, 110, 240)),
                           (math.pi / 2 - 0.6, 34, (98, 70, 210)), (math.pi / 2 + 0.6, 34, (98, 70, 210))):
            _leaf(d, fx * K, fy * K, a, L_ * s * K, 11 * s * K, col + (255,), 0.6)
        for a in (math.pi / 2 - 0.6, math.pi / 2 + 0.6): _leaf(d, fx * K, fy * K, a, 16 * s * K, 3 * s * K, (255, 214, 90, 255), 0.6)
    return _down(lk)


def pond(y0, col, hi, seed):
    l = _L(); d = ImageDraw.Draw(l); rg = np.random.default_rng(seed)
    d.rectangle((0, y0, W, H), fill=col + (235,))
    for _ in range(90):
        y = rg.uniform(y0 + 6, H); x = rg.uniform(0, W); w_ = rg.uniform(20, 90) * (0.5 + (y - y0) / (H - y0))
        d.line([(x - w_, y), (x + w_, y)], fill=hi + (int(rg.uniform(40, 110)),), width=2)
    for _ in range(14):                                                    # круги от капель
        x, y = rg.uniform(0, W), rg.uniform(y0 + 14, H - 6); r = rg.uniform(10, 30)
        d.ellipse((x - r, y - r * 0.28, x + r, y + r * 0.28), outline=hi + (90,), width=2)
    return l.filter(ImageFilter.GaussianBlur(0.8))


def fence(y0, col, dark, seed, back=False):
    """Бамбуковый забор вдоль низа кадра (back — силуэт против солнца)."""
    lk = _LK(); d = ImageDraw.Draw(lk); rg = np.random.default_rng(seed)
    for i, x in enumerate(range(-6, W + 10, 24)):
        h_ = y0 + rg.uniform(-10, 8); w_ = 19
        d.rectangle(((x - w_ / 2) * K, h_ * K, (x + w_ / 2) * K, H * K), fill=dark + (255,))
        d.rectangle(((x - w_ / 2 + 2) * K, h_ * K, (x + w_ / 2 - 2) * K, H * K), fill=col + (255,))
        if not back: d.rectangle(((x - w_ / 2 + 4) * K, h_ * K, (x - w_ / 2 + 7) * K, H * K), fill=tuple(min(255, v + 34) for v in col) + (255,))
        for ny in np.arange(h_ + 40, H, 70):                               # узлы
            d.rectangle(((x - w_ / 2) * K, ny * K, (x + w_ / 2) * K, (ny + 4) * K), fill=dark + (255,))
    for ry in (y0 + 36, y0 + 106):                                         # перекладины с обвязкой
        d.rectangle((0, ry * K, W * K, (ry + 12) * K), fill=dark + (255,)); d.rectangle((0, (ry + 2) * K, W * K, (ry + 9) * K), fill=col + (255,))
        if not back:
            for x in range(4, W, 48): d.line([((x - 6) * K, ry * K), ((x + 6) * K, (ry + 12) * K)], fill=(120, 60, 40, 255), width=2 * K)
    return _down(lk)


def morning_glory(y0, seed):
    lk = _LK(); d = ImageDraw.Draw(lk); rg = np.random.default_rng(seed); cols = [(74, 108, 255), (120, 90, 240), (236, 92, 168), (90, 150, 255)]
    xs = list(rg.uniform(0, 520, 7)) + list(rg.uniform(1400, W, 9)) + list(rg.uniform(560, 1380, 8))
    for x in xs:
        pts = []; y = H + 10; xx = x
        while y > y0 + rg.uniform(-30, 30):
            pts.append((xx * K, y * K)); y -= 14; xx += 9 * math.sin(y / 22.0 + x)
        if len(pts) > 1: _poly_line(d, pts, (52, 120, 60, 255), 3 * K)
        for (px, py) in pts[::3]:
            _leaf(d, px, py, rg.uniform(0, 6.28), 16 * K, 7 * K, (62, 140, 70, 255), 0.7)
        for (px, py) in pts[1::4]:
            if rg.random() < 0.55:
                c = cols[rg.integers(len(cols))]; r = rg.uniform(11, 15) * K
                d.ellipse((px - r, py - r, px + r, py + r), fill=c + (255,))
                d.ellipse((px - r * 0.55, py - r * 0.55, px + r * 0.55, py + r * 0.55), fill=tuple(min(255, v + 70) for v in c) + (255,))
                d.ellipse((px - r * 0.2, py - r * 0.2, px + r * 0.2, py + r * 0.2), fill=(255, 250, 230, 255))
                for j in range(5):
                    a = j * 2 * math.pi / 5 + 0.3; d.line([(px, py), (px + r * 0.92 * math.cos(a), py + r * 0.92 * math.sin(a))], fill=(255, 255, 255, 255), width=K)
    return _down(lk)


def sunflowers(spots, seed, back=False):
    lk = _LK(); d = ImageDraw.Draw(lk); rg = np.random.default_rng(seed)
    for x, y, s in spots:
        stem = (40, 70, 40) if back else (62, 130, 56)
        d.line([(x * K, y * K), ((x + rg.uniform(-14, 14)) * K, (H + 10) * K)], fill=stem + (255,), width=int(9 * s * K))
        for j in range(3):
            ly = y + (60 + 70 * j) * s; sgn = 1 if j % 2 else -1
            _leaf(d, x * K, ly * K, math.pi / 2 - sgn * 1.0, 64 * s * K, 26 * s * K, ((34, 64, 36) if back else (70, 146, 60)) + (255,), 0.7)
        r = 50 * s; rot = rg.uniform(0, 1)
        for ring_, (c, L) in enumerate((((214, 120, 20) if not back else (150, 70, 30), 1.0), ((255, 196, 26) if not back else (210, 120, 40), 0.92))):
            for j in range(22):
                a = rot + (j + 0.5 * ring_) * 2 * math.pi / 22
                _leaf(d, (x + math.cos(a) * r * 0.55) * K, (y + math.sin(a) * r * 0.55) * K, a, r * 0.62 * L * K, r * 0.16 * K, c + (255,), 0.7)
        d.ellipse(((x - r * 0.6) * K, (y - r * 0.6) * K, (x + r * 0.6) * K, (y + r * 0.6) * K), fill=((90, 56, 30) if not back else (60, 36, 26)) + (255,))
        for _ in range(40):
            a, q = rg.uniform(0, 6.28), math.sqrt(rg.uniform(0, 1)) * r * 0.52
            d.ellipse(((x + q * math.cos(a) - 2.2) * K, (y + q * math.sin(a) - 2.2) * K, (x + q * math.cos(a) + 2.2) * K, (y + q * math.sin(a) + 2.2) * K), fill=(58, 34, 18, 255))
        if back:                                                          # контровой свет от низкого солнца
            d.arc(((x - r * 1.02) * K, (y - r * 1.02) * K, (x + r * 1.02) * K, (y + r * 1.02) * K), 150, 260, fill=(255, 210, 140, 200), width=3 * K)
    return _down(lk)


def furin(x, y):
    """Стеклянный колокольчик-фурин: нить, купол, язычок, бумажная полоска."""
    lk = _LK(); d = ImageDraw.Draw(lk); X, Y = x * K, y * K
    d.line([(X, 0), (X, (y - 26) * K)], fill=(230, 230, 240, 255), width=K)
    d.chord((X - 26 * K, Y - 26 * K, X + 26 * K, Y + 26 * K), 180, 360, fill=(190, 236, 250, 220))
    d.rectangle((X - 26 * K, Y, X + 26 * K, Y + 6 * K), fill=(190, 236, 250, 220))
    d.arc((X - 22 * K, Y - 22 * K, X + 22 * K, Y + 22 * K), 200, 300, fill=(255, 255, 255, 255), width=3 * K)
    for j, c in enumerate(((236, 70, 90), (60, 150, 230), (250, 200, 60))): d.ellipse((X - (14 - 12 * j) * K - 5 * K, Y - 12 * K, X - (14 - 12 * j) * K + 5 * K, Y - 2 * K), fill=c + (255,))
    d.line([(X, Y), (X, Y + 30 * K)], fill=(230, 230, 240, 255), width=K)
    d.rectangle((X - 9 * K, Y + 30 * K, X + 9 * K, Y + 92 * K), fill=(255, 236, 160, 255)); d.rectangle((X - 9 * K, Y + 30 * K, X + 9 * K, Y + 36 * K), fill=(230, 90, 90, 255))
    return _down(lk)


# ---------------- ночная сакура (ветки по краям, как в make_bg) ----------------
def sakura_edges(bg, palette, seed):
    from sakura_branch import draw_branch
    P = PALETTES[palette]; bk_ = BLOOM.get(palette, 1.0); rb = np.random.default_rng(seed + 11)
    def branches(lst, bloom=1.0):
        l = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
        for x, y, ang, L, w in lst: draw_branch(l, rb, x * K, y * K, ang, L * K, w * K, bloom * bk_)
        return l.resize((W, H), Image.LANCZOS)
    m = Image.new("L", (W, H), 255); ImageDraw.Draw(m).ellipse((CX - R0 - 60, CY - R0 - 60, CX + R0 + 60, CY + R0 + 60), fill=0)
    ImageDraw.Draw(m).rectangle((0, 150, 540, 920), fill=0); m = np.array(m.filter(ImageFilter.GaussianBlur(26)))
    def put(l, blur=0, a=1.0, shadow=True):
        l = _regrade(l, P[2], P[3])
        l.putalpha(Image.fromarray((np.minimum(np.array(l.getchannel("A")), m) * a).astype(np.uint8)))
        if blur: l = l.filter(ImageFilter.GaussianBlur(blur))
        if shadow:
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(l.getchannel("A").point(lambda v: int(v * 0.5)))
            bg.alpha_composite(ImageChops.offset(sh, 6, 8).filter(ImageFilter.GaussianBlur(6)))
        bg.alpha_composite(l)
    put(branches(((W + 20, 30, math.pi + 0.42, 620, 15), (-20, H - 30, -0.36, 600, 14), (1400, H + 25, -math.pi / 2 + 0.55, 300, 6))))
    put(branches(((-25, -15, 0.50, 560, 14), (1180, H + 25, -math.pi / 2 - 0.2, 260, 8), (700, -25, math.pi / 2 + 0.55, 330, 9), (1240, -25, math.pi / 2 - 0.35, 300, 8),
                  (620, H + 25, -math.pi / 2 - 0.45, 320, 9), (1300, H + 25, -math.pi / 2 + 0.4, 300, 8), (-25, 250, -0.15, 340, 8), (-25, 860, 0.25, 360, 9)), bloom=1.2))
    put(branches(((-60, -40, 0.75, 420, 22), (W + 50, -40, math.pi - 0.75, 420, 22), (-60, H + 40, -0.75, 420, 22), (W + 50, H + 40, math.pi + 0.75, 400, 22)), bloom=1.4),
        blur=7, a=0.85, shadow=False)


# ---------------- цветокор ----------------
def fire_clouds(seed):
    """Закатные перистые облака: длинные полосы, снизу подсвечены огнём, сверху лиловые."""
    l = _L(); d = ImageDraw.Draw(l); rg = np.random.default_rng(seed)
    for x, y, L_, th in ((1270, 330, 520, 26), (1640, 420, 420, 22), (760, 250, 460, 20), (300, 180, 520, 24), (1500, 560, 560, 18), (420, 560, 480, 18), (1060, 130, 420, 16), (120, 690, 420, 14), (1720, 690, 380, 14)):
        for j in range(16):
            u = rg.uniform(-0.5, 0.5); w_ = L_ * rg.uniform(0.18, 0.42); h_ = th * (1 - 1.5 * abs(u)) * rg.uniform(0.5, 1.0); cx = x + u * L_; cy = y + rg.uniform(-th, th) * 0.35
            d.ellipse((cx - w_ / 2, cy - h_ / 2, cx + w_ / 2, cy + h_ / 2), fill=(168, 74, 138, 120))
            d.ellipse((cx - w_ / 2.3, cy + h_ * 0.05, cx + w_ / 2.3, cy + h_ * 0.62), fill=(255, 158, 104, 130))
    return l.filter(ImageFilter.GaussianBlur(5))


def sea(y0, sx, seed):
    """Море до горизонта y0 с солнечной дорожкой под солнцем sx."""
    a = np.zeros((H, W, 4), np.uint8); k = np.clip((np.arange(H) - y0) / (H - y0), 0, 1)[:, None]
    col = np.array([236, 118, 92]) * (1 - k) + np.array([92, 38, 98]) * k; a[y0:, :, :3] = col[y0:, None]; a[y0:, :, 3] = 255
    l = Image.fromarray(a, "RGBA"); d = ImageDraw.Draw(l, "RGBA"); rg = np.random.default_rng(seed)
    for _ in range(260):
        q = rg.uniform(0, 1) ** 1.3; y = y0 + 4 + q * (H - y0 - 6); w_ = 10 + 70 * q; x = rg.uniform(0, W); d.line([(x, y), (x + w_, y)], fill=(255, 176, 130, int(40 + 50 * q)), width=1 + int(2 * q))
    for _ in range(190):
        q = rg.uniform(0, 1); y = y0 + 3 + q * (H - y0 - 5); w_ = 12 + 46 * q; x = sx + rg.normal(0, 26 + 80 * q); d.line([(x - w_ / 2, y), (x + w_ / 2, y)], fill=(255, 232, 170, int(rg.uniform(110, 220))), width=2 + int(2 * q))
    return l.filter(ImageFilter.GaussianBlur(0.8))


def torii_far(x, y, s, col):
    """Тории в море — силуэт с отражением."""
    lk = _LK(); d = ImageDraw.Draw(lk); P = lambda *q: [((x + a * s) * K, (y + b * s) * K) for a, b in q]; c = col + (255,)
    for g in (-1, 1): d.polygon(P((g * 52, -150), (g * 62, -150), (g * 72, 0), (g * 58, 0)), fill=c)
    d.polygon(P((-78, -128), (78, -128), (78, -118), (-78, -118)), fill=c); t = [(a, -160 - 12 * (abs(a) / 100) ** 2.2) for a in np.linspace(-100, 100, 21)]
    d.polygon(P(*t, *[(a * .96, b + 16) for a, b in t[::-1]]), fill=c)
    for i in range(9): w_ = 9 - i * 0.5; [d.line(P((g * 65 - w_, 6 + i * 9), (g * 65 + w_, 6 + i * 9)), fill=col + (150 - 14 * i,), width=3 * K) for g in (-1, 1)]
    return _down(lk)


def birds_v(spots, col):
    lk = _LK(); d = ImageDraw.Draw(lk)
    for x, y, s in spots:
        for g in (-1, 1): d.line([((x + g * 26 * s * u) * K, (y - 13 * s * math.sin(u * math.pi * 0.75) + 5 * s * u) * K) for u in np.linspace(0, 1, 9)], fill=col + (230,), width=int(3.4 * s * K), joint="curve")
    return _down(lk)


def susuki(spots, seed):
    """Мискантус (сусуки) у нижнего края: тонкие стебли и пушистые метёлки в контровом свете."""
    lk = _LK(); d = ImageDraw.Draw(lk); rg = np.random.default_rng(seed)
    for x, s in spots:
        for _ in range(9):
            b = x + rg.normal(0, 26); L_ = s * rg.uniform(120, 230); ln = rg.uniform(-0.1, 0.42); pt = [(b + ln * L_ * u * u, H + 6 - L_ * u) for u in np.linspace(0, 1, 14)]
            d.line([(a * K, c * K) for a, c in pt], fill=(96, 44, 70, 255), width=int(2.2 * K), joint="curve")
            if rg.random() < 0.72:
                (tx, ty) = pt[-1]
                for i in range(26):
                    u = i / 26; bx, by = tx + ln * 46 * s * u + 10 * u * u, ty - 52 * s * u * (1 - 0.35 * u); f_ = 15 * s * (1 - 0.7 * u)
                    for g in (-1, 1): d.line([(bx * K, by * K), ((bx + g * f_ * 0.5 + 7) * K, (by - f_) * K)], fill=[(255, 214, 160), (240, 168, 128), (255, 232, 190)][i % 3] + (210,), width=K)
            else: d.line([(b * K, H * K), ((b + rg.uniform(-60, 90) * s) * K, (H - 95 * s) * K)], fill=(122, 54, 72, 235), width=int(3 * K))
    return _down(lk)


def grade(im, g):
    a = np.asarray(im.convert("RGB"), np.float32) / 255.0
    L = (a @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    a = L + (a - L) * g["sat"]
    s = a * a * (3 - 2 * a); a = a + (s - a) * g["con"]
    sh = np.array(g["sh"], np.float32) / 255; hi = np.array(g["hi"], np.float32) / 255
    a = a + (sh - a) * g["shk"] * (1 - L) ** 3 + (hi - a) * g["hik"] * L ** 3
    yy, xx = np.mgrid[0:H, 0:W]; v = np.clip((np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) - 0.7) / 0.7, 0, 1) ** 1.5
    a = a * (1 - g["vig"] * v[..., None])
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").convert("RGBA")


# ---------------- сборка ----------------
def make_look(k, hero=True, seed=4):
    from mochi_style import make_bg
    if k not in LOOKS: return make_bg(seed=seed, shogun=hero, palette=["night", "spring", "summer", "sunset", "autumn", "winter", "stars"][min(6, (k - 1) // 3)])
    Lk = LOOKS[k]; pal = Lk["pal"]; rng = np.random.default_rng(seed + k); bg = sky(Lk["sky"]); cm = _circle_mask(0.45)
    if Lk.get("stars"): _put(bg, star_field(int(420 * Lk["stars"]), 30 + k, 0.85, Lk["stars"]), cm)
    if "moon" in Lk: x, y, r = Lk["moon"]; _put(bg, moon(x, y, r, Lk.get("moon_pale", False)))
    if "crescent" in Lk: _put(bg, crescent(*Lk["crescent"]))
    if "sun" in Lk: x, y, r, c = Lk["sun"]; _put(bg, sun(x, y, r, c), cm)
    for f in Lk.get("far", []):
        if f == "fuji": _put(bg, fuji(1505, 735, 1010, 470, (30, 34, 80), (150, 160, 206)), cm)
        elif f == "range_night": _put(bg, ridge([(22, 28, 66), (14, 18, 46)], 900, 11, 90), cm)
        elif f == "pagoda": _put(bg, pagoda(1490, 1040, 0.95, (12, 14, 34)), cm)
        elif f == "hills_dawn": _put(bg, ridge([(64, 78, 140), (44, 54, 108), (28, 34, 76)], 860, 5, 120), cm)
        elif f == "mist": _put(bg, mist(840, 120, (200, 210, 255), 60), cm)
        elif f == "rain_hills": _put(bg, ridge([(96, 74, 150), (70, 52, 120)], 900, 8, 100), cm); _put(bg, mist(860, 140, (190, 170, 240), 70), cm)
        elif f == "range_spring": _put(bg, ridge([(46, 34, 100), (28, 22, 70)], 910, 9, 110), cm)
        elif f == "rainbow": _put(bg, rainbow(1350, 1250, 900, 14, 70), cm)
        elif f == "clouds_day": _put(bg, cloud_blobs([(1180, 150, 0.9), (1690, 330, 0.7), (720, 80, 0.75), (1560, 70, 0.55)], (255, 255, 255), (206, 224, 246), 12), cm)
        elif f == "cumulus": _put(bg, cloud_blobs([(1640, 260, 1.25), (760, 150, 1.0), (1220, 230, 0.8), (240, 60, 0.7)], (255, 255, 255), (196, 214, 240), 14), cm)
        elif f == "clouds_gold": _put(bg, cloud_blobs([(1240, 170, 1.0), (1700, 300, 0.8), (720, 110, 0.8)], (255, 214, 196), (190, 140, 170), 16), cm)
        elif f == "clouds_fire": _put(bg, fire_clouds(17), cm)
        elif f == "sea": _put(bg, sea(872, 1395, 21), cm)
        elif f == "torii_sea": _put(bg, torii_far(250, 985, 1.0, (92, 30, 62)), cm)
        elif f == "birds": _put(bg, birds_v([(1230, 210, 1.0), (1290, 180, .8), (1340, 225, .7), (1180, 170, .6), (1405, 200, .55)], (84, 34, 78)))
        elif f == "range_dusk": _put(bg, ridge([(120, 60, 100), (84, 42, 86), (52, 28, 66)], 880, 13, 110), cm)
    if Lk.get("clouds") == "night": _put(bg, night_clouds([(1480, 250, 1.0), (1300, 140, 0.7)], (120, 120, 170), 3, 70), cm)
    if Lk.get("clouds") == "night_thin": _put(bg, night_clouds([(1300, 120, 0.8), (1700, 330, 0.6)], (80, 90, 140), 5, 60), cm)
    for g_ in Lk.get("ground", []):                                       # земля за героем
        if g_ == "lanterns_dim": _put(bg, lantern(118, 1072, 0.9, lit=False)); _put(bg, lantern(1468, 1072, 0.8, lit=False))
        elif g_ == "lanterns": _put(bg, lantern(118, 1072, 0.9)); _put(bg, lantern(1468, 1072, 0.8))
        elif g_ == "pond": _put(bg, pond(1000, (78, 60, 136), (196, 180, 255), 3))
        elif g_ == "fence": _put(bg, fence(890, (204, 180, 100), (120, 96, 52), 2), cm)
        elif g_ == "fence_glory": _put(bg, fence(890, (204, 180, 100), (120, 96, 52), 2), cm); _put(bg, morning_glory(900, 6), _circle_mask(0.6))
        elif g_ == "fence_back": _put(bg, fence(900, (120, 72, 60), (76, 44, 44), 2, back=True), cm)
    if hero:
        if pal == "night":
            from shogun import shogun_layer; bg.alpha_composite(shogun_layer(W, H))
        else:
            from heroes import HEROES; bg.alpha_composite(HEROES[pal](W, H))
    fl = Lk.get("flora")
    if fl == "sakura": sakura_edges(bg, pal, seed)
    elif fl == "wisteria":
        cols = ((222, 196, 255), (120, 76, 200)) if k != 5 else ((246, 210, 255), (176, 110, 230))
        _put(bg, wisteria_top(40 + k, *cols))
    elif fl == "susuki": _put(bg, susuki([(40, 1.0), (120, .85), (205, .95), (420, .7), (520, .8), (1500, .7), (1600, .55), (1850, .95), (1905, 1.05)], 31))
    elif fl == "sunflower": _put(bg, sunflowers([(70, 960, 0.9), (200, 1010, 1.0), (360, 990, 0.8), (1500, 930, 0.9), (1880, 880, 1.0), (1760, 1010, 0.85)], 7))
    elif fl == "sunflower_back": _put(bg, sunflowers([(90, 990, 0.9), (300, 1020, 0.8), (1560, 960, 0.9), (1880, 920, 1.0)], 9, back=True))
    for g_ in Lk.get("ground", []):                                       # земля перед героем
        if g_ == "hydrangea":
            hc = [(110, 130, 250), (170, 140, 250), (96, 196, 236)] if k == 4 else [(150, 170, 255), (210, 160, 250), (120, 210, 240)]
            _put(bg, hydrangea([(70, 1040, 70), (210, 1068, 58), (380, 1080, 52), (1540, 1068, 56), (1700, 1074, 66), (1870, 1040, 72)], 5 + k, hc))
        elif g_ == "iris": _put(bg, iris([(110, 960, 0.9), (300, 1000, 0.8), (1560, 980, 0.8), (1860, 950, 0.9)], 4))
        elif g_ == "fireflies": _put(bg, fireflies(46 if k == 6 else 30, 60 + k))
        elif g_ == "furin": _put(bg, furin(96, 74))
    if Lk.get("rain", 0) > 0:                                             # мокрый блеск: лёгкая дымка у земли
        _put(bg, mist(960, 160, (210, 200, 255), 36))
    bk = _L(); g = ImageDraw.Draw(bk)                                     # далёкое боке
    bcol = [(255, 220, 200), (210, 220, 255)] if not Lk.get("day") else [(255, 255, 240), (255, 240, 200)]
    for _ in range(22):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(8, 24)
        if math.hypot(x - CX, y - CY) < R0 + 40 or (x < 560 and 140 < y < 930): continue
        g.ellipse((x - r, y - r, x + r, y + r), fill=bcol[rng.integers(2)] + (int(rng.uniform(16, 40)),))
    bg.alpha_composite(bk.filter(ImageFilter.GaussianBlur(8)))
    bg = grade(bg, GRADES[Lk["grade"]])
    dust = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0)); g = ImageDraw.Draw(dust)
    if Lk.get("day"):                                                     # днём — пыльца и пушинки
        for _ in range(140):
            x, y, r = rng.uniform(0, W * 2), rng.uniform(0, H), rng.uniform(1.0, 2.4)
            g.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 220, int(rng.uniform(80, 170))))
    else:
        for _ in range(int(520 * max(0.35, Lk.get("stars", 0.5)))):
            x, y = rng.uniform(0, W * 2), rng.uniform(0, H); r = rng.choice([0.7, 1.0, 1.4, 2.0], p=[.45, .3, .17, .08])
            c = [(255, 240, 230), (255, 200, 220), (210, 220, 255), (255, 225, 170)][rng.integers(4)]
            g.ellipse((x - r, y - r, x + r, y + r), fill=c + (int(rng.uniform(60, 200)),))
    dust = dust.filter(ImageFilter.GaussianBlur(0.6))
    tw = _L(); g = ImageDraw.Draw(tw)
    nt = 0 if Lk.get("day") else int(22 * max(0.3, Lk.get("stars", 0.5)))
    for _ in range(nt):
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.8)
        if math.hypot(x - CX, y - CY) < R0 + 30: continue
        L_ = rng.uniform(6, 13); c = (255, 238, 225)
        g.line([(x - L_, y), (x + L_, y)], fill=c + (200,), width=1); g.line([(x, y - L_), (x, y + L_)], fill=c + (200,), width=1)
        g.ellipse((x - 2, y - 2, x + 2, y + 2), fill=c + (255,))
    halo = tw.filter(ImageFilter.GaussianBlur(3)); halo.alpha_composite(tw)
    bg.info["garland"] = []; bg.info["day"] = bool(Lk.get("day")); bg.info["rain"] = Lk.get("rain")
    return bg, dust, halo


if __name__ == "__main__":
    import sys, time
    ks = [int(a) for a in sys.argv[1:]] or list(range(1, 10)); tiles = []
    for k in ks:
        t0 = time.time(); bg, dust, halo = make_look(k); bg.alpha_composite(halo); print(k, round(time.time() - t0, 1), "s")
        tiles.append(bg.convert("RGB").resize((640, 360), Image.LANCZOS))
    cols = 3; sheet = Image.new("RGB", (640 * cols, 360 * ((len(tiles) + cols - 1) // cols)))
    for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * 640, (i // cols) * 360))
    sheet.save("/tmp/claude-0/s/436718148641/scratchpad/looks.jpg", quality=80)
