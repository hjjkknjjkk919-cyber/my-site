"""Круглая пасть: сам круг и есть чудовище. Рисунок по параметрам (радиус десны, веки, взгляд, выбитые зубы) — один и тот же на обложке и в сцене.
Размеры даны для радиуса MR; Z — во сколько раз крупнее. Зубы: NT больших и столько же малых между ними."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw

MR, SKIN, NT = 440.0, 34.0, 20                                                  # внешний радиус, толщина кожи, число больших зубов
RHO, L1, W1, L2, W2 = 382.0, 116.0, 36.0, 62.0, 22.0                             # десна в покое; длина и полуширина большого и малого зуба
PHI = math.pi / 2                                                              # угол первого большого зуба (снизу)
EYE, EA, ER = 62.0, math.radians(27), 426.0                                    # глаз: радиус, угол от верха, на каком радиусе сидит
INK, SK, DK, HI = (36, 8, 52), (150, 58, 236), (96, 28, 168), (206, 150, 255)
GUM, GD, GL = (246, 74, 122), (186, 30, 82), (255, 158, 186)
mix = lambda a, b, t: tuple(int(p + (q - p) * t) for p, q in zip(a, b))
_r = np.random.default_rng(3); JL, JW, SPOTS = _r.uniform(-9, 9, (2, NT)), _r.uniform(-6, 6, (2, NT)), np.c_[_r.uniform(0, 2 * math.pi, 34), _r.uniform(-7, 6, 34), _r.uniform(3.5, 8, 34)]


def width(rho, Z=1.0):
    """Полуширина зубов у десны: пока пасть открыта — своя, при сжатии зубы сходятся в сплошную звезду."""
    w = rho * math.tan(math.pi / NT); return min(W1 * Z, w), min(W2 * Z, w * .72)


def tooth(d, f, t, R, L, w, lean, small, k=1.0):
    """Один зуб: корень на радиусе R, остриё к центру."""
    hi, lo = ((214, 220, 236), (166, 176, 200)) if small else ((255, 254, 248), (204, 212, 232)); g = lambda pts, col: d.polygon([tuple(p) for p in pts], fill=col); up, dn = np.linspace(0, 1, 9), np.linspace(1, 0, 9); e = .86
    g([f(t, R + 5 * k - (L + 11 * k) * u, s * (w + 5 * k) * (1 - u) ** e + lean * u) for s, us in ((-1, up), (1, dn)) for u in us], INK)
    g([f(t, R - L * u, s * w * (1 - u) ** e + lean * u) for s, us in ((-1, up), (1, dn)) for u in us], hi)
    g([f(t, R, w * .30)] + [f(t, R - L * u, w * .30 * (1 - u) + lean * u) for u in np.linspace(.2, 1, 5)] + [f(t, R - L * u, w * (1 - u) ** e + lean * u) for u in dn], lo)


def body(im, k, c, Z=1.0, rho=None, gone=(), bulge=0.0):
    """Мясо, зубы, десна, кожа. im — RGBA крупнее кадра в k раз, c — центр (в точках кадра), rho — радиус десны (в точках кадра), gone — номера выбитых больших зубов."""
    d = ImageDraw.Draw(im); K = k * Z; c = np.array(c, float) * k; rho = (RHO * Z if rho is None else rho) / Z; M = MR + bulge; cl = min(1.0, max(0.0, (RHO - rho) / 200)); full = 2 * math.pi
    f = lambda t, R, s=0.0: (c + (np.array([math.cos(t), math.sin(t)]) * R + np.array([-math.sin(t), math.cos(t)]) * s) * K)
    ring = lambda R1, R0, col: d.ellipse((c[0] - R1 * K, c[1] - R1 * K, c[0] + R1 * K, c[1] + R1 * K), outline=col, width=max(1, int(round((R1 - R0) * K))))
    dot = lambda p, R, col: d.ellipse((p[0] - R * K, p[1] - R * K, p[0] + R * K, p[1] + R * K), fill=col)
    a, b = rho + 8, M - SKIN + 3; m = max(2, int((b - a) / 16) + 1)
    ring(b, a - 14, GD)
    for i in range(m): q = a + (b - a) * i / m; ring(q + (b - a) / m + 2, q, mix((206, 40, 92), (84, 10, 48), (i / max(1, m - 1)) ** .8 if m > 2 else .5))           # мясо темнеет к коже
    if b - a > 26:                                                             # складки: чем сильнее сжата пасть, тем виднее
        for i in range(2 * NT): t = PHI + full * (i + .5) / (2 * NT); w = (2.2 + 2.4 * (i % 2)) * cl; d.polygon([tuple(p) for p in (f(t, a + 6, -w * .4), f(t, b, -w * 2.2), f(t, b, w * 2.2), f(t, a + 6, w * .4))], fill=(120, 14, 60))
        for q in (.34, .64, .88): ring(a + (b - a) * q + 2.2 * cl, a + (b - a) * q - 2.2 * cl, (128, 16, 64))
    w1, w2 = width(rho)
    for i in range(NT): tooth(d, f, PHI + full * (i + .5) / NT, rho, L2 + JL[1, i], w2, JW[1, i] * w2 / W2, 1, min(1, w2 / W2 + .3))
    for i in range(NT):
        if i not in gone: tooth(d, f, PHI + full * i / NT, rho, L1 + JL[0, i] * (1 - cl), w1, JW[0, i] * w1 / W1 * (1 - cl), 0, min(1, w1 / W1 + .2))
    s = min(1.0, rho * math.pi / NT / 60)                                       # бугорки десны у корня каждого зуба
    for i in range(2 * NT): t = PHI + math.pi * i / NT; g = (34 if i % 2 == 0 else 24) * s; dot(f(t, rho + 8), g * .84, GD)
    for i in range(2 * NT): t = PHI + math.pi * i / NT; g = (34 if i % 2 == 0 else 24) * s; dot(f(t, rho + 11), g * .74, GUM); dot(f(t, rho + 16, -g * .20), g * .22, GL)
    for i in gone: p = f(PHI + full * i / NT, rho + 2); dot(p, 17 * s, (92, 8, 40)); dot(p, 11 * s, (40, 2, 18))        # пустая лунка
    ring(M + 4, M - SKIN - 4, INK); ring(M, M - SKIN, SK); ring(M - 26, M - SKIN, DK)
    q = M - 7; d.arc((c[0] - q * K, c[1] - q * K, c[0] + q * K, c[1] + q * K), 200, 340, fill=HI, width=max(1, int(7 * K)))
    for t, o, r in SPOTS: dot(f(t, M - 17 + o), r, DK)


def eye(im, k, x, y, R, look, lid, pup, side, Z=1.0, lean=None):
    """Глаз: look — куда смотрит (−1..1), lid — веко 0 (выпучен) … 1 (зажмурен), pup — зрачок 0..1, lean — наклон века (None — злой, меньше нуля — сонный)."""
    d = ImageDraw.Draw(im); K = k; dot = lambda x, y, r, col: d.ellipse(((x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K), fill=col)
    dot(x, y, R + 17 * Z, INK); dot(x, y, R + 12 * Z, SK); dot(x, y, R + 3 * Z, INK); dot(x, y, R, (255, 222, 58)); dot(x, y + 3 * Z, R - 9 * Z, (255, 236, 120)); p = (15 + 13 * pup) * Z; g = R * .36; u, v = look; dot(x + u * g, y + v * g, p, (16, 6, 24)); dot(x + u * g - p * .34, y + v * g - p * .40, p * .30, (255, 255, 255))
    if lid > .01:                                                              # веко опускается; злой наклон к переносице, при зажмуривании ровнее
        q = R + 4 * Z; s = side; n = 40; tilt = .40 * (1 - max(0, lid - .5) * 1.6) if lean is None else lean; h0 = -1.05 + 2.1 * lid; X = np.linspace(-1, 1, n); edge = np.clip(h0 - s * X * tilt, -1.05, 1.05); top = -np.sqrt(np.maximum(0, 1 - X ** 2)); bot = np.minimum(np.maximum(edge, top), -top)
        d.polygon([((x + a * q) * K, (y + b * q) * K) for a, b in zip(X, top)] + [((x + a * q) * K, (y + b * q) * K) for a, b in zip(X[::-1], bot[::-1])], fill=SK); on = bot > top + .02
        if on.sum() > 1: d.line([((x + a * q * .985) * K, (y + b * q * .985) * K) for a, b in zip(X[on], bot[on])], fill=INK, width=max(1, int(8 * Z * K)))


def eyes(im, k, c, Z=1.0, look=(0, 0), lid=.36, pup=1.0, big=0.0, bulge=0.0, lean=None):
    for s in (-1, 1): x, y = c[0] + s * math.sin(EA) * (ER + bulge) * Z, c[1] - math.cos(EA) * (ER + bulge) * Z; eye(im, k, x, y, (EYE - 2 + 7 * big) * Z, look, lid, pup, s, Z, lean)


@lru_cache(4)
def throat(w, h, cx, cy, Z):
    """Тёмно-красная глотка: чёрная в середине, краснеет к дёснам. RGB float."""
    y, x = np.mgrid[0:h, 0:w]; q = np.hypot(x + .5 - cx, y + .5 - cy) / Z; g = np.clip((q - 150) / (MR - 190), 0, 1) ** 1.5; return (g * np.clip(MR - 20 - q, 0, 1))[..., None].astype(np.float32) * np.array([120, 10, 44], np.float32)
