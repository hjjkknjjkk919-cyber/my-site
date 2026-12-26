"""Дракон ползёт по внутренней стороне круга: живот к кругу, гребень внутрь, у головы пасть у самого круга — всё, что лежит на пути, он глотает.
Один и тот же рисунок на обложке и в сцене. Точка тела — (d, h): d — сколько точек позади шеи вдоль круга, h — высота над кругом; at(a, b) — твёрдая голова."""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw

INK = (14, 34, 40); G, GD, GH = (30, 190, 106), (12, 124, 84), (146, 248, 172); BL, BD = (255, 210, 96), (232, 158, 48); OR, OD = (255, 116, 42), (206, 70, 20); BONE, BOD = (255, 238, 196), (208, 164, 104); YEL, YE2 = (255, 222, 58), (255, 238, 128); TOOTH = (255, 254, 246)
STEP = 108.0                                                                   # шаг узора: больше двух сдвигов за кадр, поэтому на ходу не мельтешит
LH = 112.0                                                                     # длина головы от шеи до носа в единицах рисунка


def width(d, L, W):
    """Полуширина тела на расстоянии d от шеи: хвост — остриё."""
    u = np.clip((L - np.asarray(d, float)) / max(L, 1), 0, 1); return 3.5 + (W - 3.5) * np.minimum(1, u * max(1.7, L / 620)) ** .75


class Dragon:
    """c, RI — круг; phi — угол шеи (градусы, 90 — низ; ползёт туда, где угол меньше); L — длина тела, W — полуширина, z — размер головы; j — пасть 0..1; bul(d) — на сколько раздуто тело."""
    def __init__(s, c, RI, phi, L, W=37.0, z=2.0, j=1.0, lid=.36, pup=1.0, look=(0, 0), big=0.0, bul=None, walk=0.0, gone=0.0, lift=0.0):
        s.lift = lift; s.c, s.RI, s.phi, s.L, s.W, s.z, s.j, s.lid, s.pup, s.look, s.big, s.bul, s.walk, s.gone = np.array(c, float), RI, math.radians(phi), L, W, z, j, lid, pup, look, big, bul or (lambda d: 0 * np.asarray(d, float)), walk, gone
        s.lead = LH * z * .92; A, B = s.M(0, 0), s.M(-s.lead, 0); s.f = (B - A) / np.hypot(*(B - A)); s.dn = np.array([-s.f[1], s.f[0]]); s.o = A - s.dn * 33 * z                                                # низ нижней челюсти едет по кругу
    def M(s, d, h):
        """Тело — по пройденному пути: круг до самого носа, дальше прямая по касательной; gone — сколько голова уже прошла после рывка."""
        d, h = np.asarray(d, float), np.asarray(h, float); q = s.gone - d - s.lead; p0 = s.phi - s.lead / s.RI; t = p0 + np.where(q > 0, 0.0, -q) / s.RI; C, S = np.cos(t), np.sin(t); r = s.RI - h; e = np.where(q > 0, q, 0.0); return np.stack([s.c[0] + r * C + e * math.sin(p0), s.c[1] + r * S - e * math.cos(p0)], -1)
    def at(s, a, b): return tuple(s.o + (s.f * a + s.dn * b) * s.z)
    def up(s, a, b):
        """Верхняя челюсть поворачивается вокруг сустава: пасть раскрывается вверх, нижняя едет по кругу."""
        t = .50 * s.j; x, y = a + 4, b - 14; return s.at(-4 + x * math.cos(t) + y * math.sin(t), 14 - x * math.sin(t) + y * math.cos(t))
    def up_(s, d):
        """Кончик хвоста приподнят над кругом (lift), чтобы попасть в пасть, а не под челюсть."""
        u = np.clip((np.asarray(d, float) - s.L + 260) / 200, 0, 1); return s.lift * u * u * (3 - 2 * u)
    def top(s, d):
        """Высота спины над кругом: хвост, тело, подъём шеи к голове."""
        d = np.asarray(d, float); w = width(d, s.L, s.W); k = np.clip(1 - d / (92 * s.z), 0, 1); k = k * k * (3 - 2 * k); return 2 * w + s.bul(d) + k * (58 * s.z - 2 * w) + s.up_(d)
    def low(s, d): d = np.asarray(d, float); k = np.clip(1 - d / (74 * s.z), 0, 1); return k * k * (3 - 2 * k) * 12 * s.z + s.up_(d)

    def draw(s, im, k, over=True):
        D = ImageDraw.Draw(im); xy = lambda q: [(x * k, y * k) for x, y in q]; w = lambda v: max(1, int(round(v * k)))
        dot = lambda x, y, r, c: D.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=c)
        def line(q, c, v): q = xy(q); D.line(q, fill=c, width=w(v), joint="curve"); [D.ellipse((x - v * k / 2, y - v * k / 2, x + v * k / 2, y + v * k / 2), fill=c) for x, y in (q[0], q[-1])]
        def poly(q, c, dark=None, sh=(-8, -8), e=6.0):
            q = xy(q); D.line(q + q[:2], fill=INK, width=w(2 * e), joint="curve"); D.polygon(q, fill=c)
            if dark:
                X = [p[0] for p in q]; Y = [p[1] for p in q]; x0, y0, x1, y1 = int(min(X)) - 2, int(min(Y)) - 2, int(max(X)) + 3, int(max(Y)) + 3; a, b = Image.new("L", (x1 - x0, y1 - y0), 0), Image.new("L", (x1 - x0, y1 - y0), 0); ImageDraw.Draw(a).polygon([(x - x0, y - y0) for x, y in q], fill=255); ImageDraw.Draw(b).polygon([(x - x0 + sh[0] * k, y - y0 + sh[1] * k) for x, y in q], fill=255); im.paste(dark + (255,), (x0, y0), ImageChops.subtract(a, b))
        n = max(24, int(s.L / 7)); d = np.linspace(-6, s.L, n); T, U = s.top(d), s.low(d); q0 = math.fmod(s.L, STEP)
        for x in np.arange(s.L - 58, 30, -STEP):                                   # гребень: шипы на каждом сегменте, привязаны к хвосту
            h = float(s.top(x)); e = min(1.0, h / 74); a, b, c = s.M(x + 21 * e, h - 5), s.M(x + 12 * e, h + 36 * e), s.M(x - 19 * e, h - 5); poly([tuple(a), tuple(b), tuple(c)], OR, OD, (-5, -5), 5)
        out = lambda e: [tuple(p) for p in s.M(d, T + e)] + [tuple(p) for p in s.M(d[::-1], np.maximum(U[::-1] - e, -1.5))]
        D.polygon(xy(out(6)), fill=INK); D.polygon(xy(out(0)), fill=G); mid = lambda u: s.M(d, U + (T - U) * u)
        D.polygon(xy([tuple(p) for p in mid(.40)] + [tuple(p) for p in s.M(d[::-1], U[::-1])]), fill=BL)                                 # живот
        for i, x in enumerate(np.arange(s.L - 24, 0, -STEP / 2)):                    # пластины живота: через одну темнее
            if i % 2: e = np.linspace(x, x - STEP / 2, 7); e = np.clip(e, 0, s.L); a, b = s.top(e), s.low(e); D.polygon(xy([tuple(p) for p in s.M(e, b + (a - b) * .40)] + [tuple(p) for p in s.M(e[::-1], b[::-1])]), fill=BD)
        for i, x in enumerate(np.arange(s.L - 40, 18, -STEP)):                       # чешуя: по две крупные дуги на сегмент
            a, b = float(s.top(x)), float(s.low(x)); r = (a - b) * .17
            if r > 3:
                for dx, u in ((0, .60), (STEP / 2, .80)):
                    if x - dx < 14: continue
                    p = s.M(x - dx, b + (a - b) * u); t = math.degrees(math.atan2(*(s.M(x - dx + 1, 0) - s.M(x - dx, 0))[::-1])); D.arc(((p[0] - r) * k, (p[1] - r) * k, (p[0] + r) * k, (p[1] + r) * k), t - 90, t + 90, fill=GD, width=w(3.4))
        D.line(xy([tuple(p) for p in mid(.90)[: int(n * .93)]]), fill=GH, width=w(4.5), joint="curve"); D.line(xy([tuple(p) for p in mid(.40)]), fill=INK, width=w(3), joint="curve")
        for x, ph in ((96 * s.z * .62, 0.0), (s.L * .56, 1.7)):                       # лапы
            if s.L < 700 and ph: continue
            a = .55 * math.sin(s.walk + ph); h = float(s.top(x)); p, m, f = s.M(x, h * .46), s.M(x - 15 * math.sin(a) + 9, h * .26), s.M(x - 34 * math.sin(a), 7); line([p, m, f], INK, 35); line([f, f + (s.M(x - 20, 0) - s.M(x, 0)) * 1.0], INK, 25); line([p, m, f], G, 24); line([f, f + (s.M(x - 20, 0) - s.M(x, 0)) * 1.0], GH, 15); dot(*p, 15, G)
        def tail():                                                               # кусок хвоста, что уже в пасти: поверх зева, под зубами
            e = np.linspace(s.L - 150, s.L, 24); a, b = s.top(e), s.low(e); c = lambda q: xy([tuple(p) for p in s.M(e, a + q)] + [tuple(p) for p in s.M(e[::-1], b[::-1] - q)]); D.polygon(c(6), fill=INK); D.polygon(c(0), fill=G); D.polygon(xy([tuple(p) for p in s.M(e, b + (a - b) * .40)] + [tuple(p) for p in s.M(e[::-1], b[::-1])]), fill=BL)
        s.head(poly, line, dot, D, xy, k, w, tail if s.lift > 1 and s.L > 2 * math.pi * s.RI - s.lead * 1.02 else None)

    def head(s, poly, line, dot, D, xy, k, w, tail=None):
        j = 7.0; q = lambda *L: [s.at(a, b) for a, b in L]; v_ = lambda *L: [s.up(a, b) for a, b in L]; e = 6.0
        for L in (((-26, -6), (-66, -34), (-18, -26)), ((-26, 8), (-70, -4), (-24, -10)), ((-16, -20), (-46, -56), (-4, -31))): poly(v_(*L), OR, OD, (-4, -4), e)                 # грива
        poly(v_((6, -25), (-28, -66), (22, -33)), BONE, BOD, (-5, 0), e)                                                                 # рог
        poly(q((-24, 4), (8, 10), (42, 8 + j * .46), (80, 8 + j * .80), (80, 20 + j * .92), (40, 30 + j * .62), (-4, 32), (-28, 24)), G, GD, (-7, -7), e)                          # нижняя челюсть
        D.polygon(xy(v_((-6, 2), (46, 2), (86, 0)) + q((80, 8 + j * .80), (42, 9 + j * .46), (-4, 12))), fill=(150, 16, 50)); (poly(q((12, 10), (40, 6 - 6 * s.j), (74, 9 - 9 * s.j), (60, 15), (22, 17)), (255, 96, 124), None, e=4) if s.j > .25 else None)
        if tail: tail()
        for a in (30, 44, 58, 72): b = 8 + j * .80 * (a - 6) / 74; poly(q((a - 5, b + 2), (a + 1, b - 5 - 10 * min(1, s.j + .2)), (a + 6, b + 2)), TOOTH, None, e=3)
        poly(v_((-28, -20), (0, -35), (32, -31), (56, -20), (84, -22), (98, -10), (91, 5), (54, 7), (8, 9), (-28, 9)), G, GD, (-9, -9), e)                                    # верх головы
        D.line(xy(v_((2, -30), (30, -26), (54, -15), (80, -17))), fill=GH, width=w(4), joint="curve")
        for a in (34, 49, 64, 80): poly(v_((a - 6, 5), (a, 11 + 10 * min(1, s.j + .2)), (a + 6, 5)), TOOTH, None, e=3)
        ex, ey = s.up(28, -16); R = (17 + 4.5 * s.big) * s.z; dot(ex, ey, R + 6, INK); dot(ex, ey, R, YEL); dot(ex, ey + 2, R * .84, YE2); u, v = s.look; p = R * (.24 + .20 * s.pup); g = R * .40; dot(ex + u * g, ey + v * g, p, (12, 8, 24)); dot(ex + u * g - p * .34, ey + v * g - p * .4, p * .32, (255, 255, 255))
        if s.lid > .01:                                                          # злое веко: опущено к носу
            r = R + 3; X = np.linspace(-1, 1, 30); y = np.clip(-1.05 + 2.1 * s.lid + X * .42, -1.05, 1.05); t = -np.sqrt(np.maximum(0, 1 - X ** 2)); b = np.minimum(np.maximum(y, t), -t); W = lambda a, c: tuple(np.array([ex, ey]) + (s.f * a + s.dn * c) * r); D.polygon(xy([W(a, c) for a, c in zip(X, t)] + [W(a, c) for a, c in zip(X[::-1], b[::-1])]), fill=GD); on = b > t + .02
            if on.sum() > 1: D.line(xy([W(a, c) for a, c in zip(X[on], b[on])]), fill=INK, width=w(7))
        dot(*s.up(86, -11), 5.5, INK)
        for i in (0, 1): m = [s.up(92 + 22 * u, -8 + (-1 if i else 1) * (12 * u + 5 * math.sin(4.5 * u)) + (0 if i else 3)) for u in np.linspace(0, 1, 12)]; line(m, INK, 10); line(m, OR, 5.5)              # усы
