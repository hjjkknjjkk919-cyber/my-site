"""Акула-пасть: две прямые челюсти на круглой оси. Каждая челюсть — половина головы (сужается к носу, глаз, жабры, плавник), поэтому закрытая пасть
складывается в голову акулы сверху. Местные координаты челюсти: u — от оси к носу, v — внутрь пасти (к зубам). Единица = 1 px обложки 1080p."""
import math
import numpy as np
from PIL import ImageDraw

L, HR, OPEN = 452.0, 58.0, 63.0                                               # длина челюсти, радиус оси, раскрытие от вертикали в градусах
SKIN, BACK, DARK, BELLY, GUM = (74, 158, 236), (44, 112, 200), (14, 44, 104), (232, 244, 255), (250, 62, 92)
WHITE, SHADE, INK = (255, 253, 246), (196, 206, 224), (12, 16, 34)
EYE = (238.0, -42.0)
T_ = np.linspace(0, 1, 80); THICK = 13 + 64 * (1 - T_ ** 3.0) ** .95 * np.minimum(1, .60 + T_ * 1.3)            # спина: толще у глаза, острый нос
back = lambda u: float(np.interp(u / L, T_, THICK))


def place(q, s, ang, o):
    """Местные точки → экран. s = ±1 сторона, ang — отклонение челюсти от вертикали."""
    a = math.radians(ang); q = np.asarray(q, float); return [(o[0] + s * (u * math.sin(a) - v * math.cos(a)), o[1] - u * math.cos(a) - v * math.sin(a)) for u, v in q]


def draw(im, K, o, ang=OPEN, look=(0, 1), full=0, z=1.0):
    d = ImageDraw.Draw(im); gap = 13.0 * (1 - min(1, ang / 25))                # закрыта: дёсны чуть расходятся, зубы входят между зубами
    for s in (-1, 1):
        X = lambda q: [(x * K, y * K) for x, y in place(np.asarray(q, float) * z - (0, gap * z), s, ang, o)]; poly = lambda q, c: d.polygon(X(q), fill=c)
        def dot(u, v, r, c): (x, y), = X([(u, v)]); r *= K * z; d.ellipse((x - r, y - r, x + r, y + r), fill=c)
        us = T_ * L; outer = lambda e=0: [(u + (e if u > L * .98 else 0), -t - e) for u, t in zip(us, THICK)]
        nose = lambda r: [(L - 4 + r * math.cos(a), -8 + r * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 16)]
        # плавник, отогнутый назад к телу
        poly([(190, -back(190) + 14), (142, -92), (62, -134), (84, -88), (86, -back(86) + 14)], DARK); poly([(174, -back(174) + 12), (138, -84), (80, -119), (95, -84), (97, -back(97) + 12)], BACK)
        # два ряда зубов: задний мелкий, передний крупный; у правой челюсти сдвиг на полшага — чтобы сомкнулись
        step = 42.0; sh = 0 if s < 0 else step / 2
        for row in (0, 1):
            u = 92 + sh + (0 if row else step / 2)
            while u < L - 14:
                w, h = (18, 50 - 12 * u / L) if row else (12, 27); lean = 5; tri = np.array([(u - w, -4), (u + lean, h), (u + w, -4)]); c = tri.mean(0)
                poly(c + (tri - c) * 1.20, DARK); poly(tri, WHITE if row else SHADE)
                if row: poly([(u + w * .25, -4), (u + lean, h), (u + w, -4)], SHADE)
                u += step
        poly([(0, 6)] + [(L - 4, 6)] + nose(14)[::-1] + outer(7)[::-1], DARK); body = [(0, 0), (L - 4, 0)] + nose(8)[::-1] + outer()[::-1]; poly(body, SKIN)
        poly([(u, -t * .62) for u, t in zip(us, THICK)] + outer()[::-1], BACK); poly([(0, 0), (L - 6, 0)] + [(u, -t * .34) for u, t in zip(us, THICK)][::-1], BELLY)
        poly([(40, 5), (L - 10, 5), (L - 4, -1), (L - 10, -9), (40, -9)], GUM)
        for u in (128, 146, 164): poly([(u - 3, -18), (u + 4, -18), (u - 4, -back(u) + 12), (u - 10, -back(u) + 12)], DARK)        # жабры
        dot(L - 34, -13, 5.5, DARK)                                               # ноздря
        for u in (312, 346, 380): dot(u, -back(u) * .52, 4.2, BELLY)         # крапинки
        eu, ev = EYE; dot(eu, ev, 52, DARK); dot(eu, ev, 45, SKIN); dot(eu, ev, 37, (255, 255, 255))
        (x, y), = X([(eu, ev)]); r = K * z; gx, gy = (0, 0) if full else (look[0] * 10, look[1] * 10); pr = 10 if full else 19; dd = lambda cx, cy, q, c: d.ellipse((cx - q * r, cy - q * r, cx + q * r, cy + q * r), fill=c)
        dd(x + gx * r, y + gy * r, pr, INK); dd(x + (gx - 6) * r, y + (gy - 7) * r, 4 if full else 6.5, (255, 255, 255))
        if not full:                                                           # хищное веко: срезает верх глаза наклонно к носу
            a = np.linspace(math.radians(196), math.radians(344), 30); lid = [(x + s * 46 * r * math.cos(t), y + 46 * r * math.sin(t)) for t in a]; d.polygon(lid + [(x + s * 40 * r, y - 33 * r), (x - s * 44 * r, y - 3 * r)], fill=BACK); d.line([(x + s * 42 * r, y - 33 * r), (x - s * 45 * r, y - 3 * r)], fill=DARK, width=int(7 * r))
    x, y = o[0] * K, o[1] * K
    for r, c in ((HR + 8, DARK), (HR, SKIN)): r *= K * z; d.ellipse((x - r, y - r, x + r, y + r), fill=c)
