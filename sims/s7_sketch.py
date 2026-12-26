"""Пять новых монстров на выбор, у каждого своя физика: слайм (желе прыгает и давит), кракен (верёвочные щупальца хлещут), призрак (кого коснулся, тот падает вверх), гидра (шея раздваивается), пришелец (из шара вылупляются двое).
Рисунок свой, приёмы обложки — как в s6_sketch.py.   python3 s7_sketch.py [2 3 4 5 6] → out/s2d07/cover_k.jpg и лист sheet.jpg (под №1 — наш дракон)"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from s3_base import HERE, hue_rgb, splat
from s6_sketch import C0, CX, CY, INK, K, P, RC, Pen, look, rad, seg, unit
from thumbs_trap import FAT, H, HW, W, beads, fat, heap

OUT = HERE / "out" / "s2d07"; TOOTH = (255, 254, 246); MOUTH = (74, 8, 40); TONG = (255, 96, 124)


def smooth(q, n=90):
    """Гладкая кривая через точки (Кэтмулл — Ром)."""
    q = np.array([2 * np.array(q[0], float) - q[1], *q, 2 * np.array(q[-1], float) - q[-2]], float); o = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]): t = np.linspace(0, 1, n // (len(q) - 3) + 1)[:-1, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + [q[-2:-1]])


def loop(q, n=160):
    """Замкнутая гладкая кривая."""
    q = np.array(q, float); m = len(q); o = []
    for i in range(m): a, b, c, d = q[i - 1], q[i], q[(i + 1) % m], q[(i + 2) % m]; t = np.linspace(0, 1, n // m + 1)[:-1, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o)


def inside(q, poly):
    """Точка внутри контура: чётность пересечений луча."""
    q = np.asarray(q, float); o = np.zeros(len(q), bool)
    for (x0, y0), (x1, y1) in zip(poly, np.roll(poly, -1, 0)):
        if y0 != y1: c = (y0 > q[:, 1]) != (y1 > q[:, 1]); o ^= c & (q[:, 0] < (x1 - x0) * (q[:, 1] - y0) / (y1 - y0) + x0)
    return o


def away(q, poly):
    """Расстояние от точек до контура; внутри — минус."""
    from scipy.spatial import cKDTree; d = cKDTree(poly).query(q)[0]; return np.where(inside(q, poly), -d, d)


def body(p, q, col, dark, hi, w=8, sh=(-14, -16)): p.poly([tuple(v) for v in q], col, dark, sh, w)


def teeth(p, a, b, n, h, w=4):
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / n; v = np.array([-u[1], u[0]]) / np.hypot(*u) * h
    for i in range(n): p.poly([tuple(a + u * (i + .08)), tuple(a + u * (i + .5) + v), tuple(a + u * (i + .92))], TOOTH, None, w=w)


# ── 2. слайм-король: желе прыгает и давит ───────────────────────────────
class Slime:
    n = 8192; COL, DK, HI = (190, 84, 246), (134, 44, 196), (238, 190, 255)
    def __init__(s, full):
        s.full = full; s.prey = (CX + 6, 1010)
        if full: s.c = (CX, CY + 40); q = [(-218, 96), (-196, 10), (-128, -92), (0, -132), (128, -92), (196, 10), (218, 96), (150, 128), (76, 112), (0, 130), (-76, 112), (-150, 128)]
        else: s.c = (CX, CY - 60); q = [(-128, 96), (-146, 0), (-112, -112), (0, -168), (112, -112), (146, 0), (128, 96), (92, 158), (52, 124), (0, 178), (-52, 124), (-92, 158)]
        s.q = loop([(s.c[0] + a, s.c[1] + b) for a, b in q])
    def floor(s, q): return np.minimum(away(q, s.q) - 13, np.hypot(*(q - np.array((s.c[0], s.c[1] - 150))).T) - 52)
    def draw(s, p):
        x, y = s.c; f = s.full; body(p, s.q, s.COL, s.DK, s.HI); top = y - (132 if f else 168)
        for a, b, r in (((-150, 62, 15), (138, 66, 11), (-96, 86, 8), (100, -30, 9), (164, 40, 7)) if f else ((-92, 60, 14), (96, 40, 10), (-70, 96, 8), (84, -60, 8))): p.dot(x + a, y + b, r, (214, 134, 255)); p.dot(x + a - r * .3, y + b - r * .3, r * .35, (255, 255, 255))
        e = smooth([(x + a, y + b) for a, b in (((-172, 0), (-122, -72), (-40, -106)) if f else ((-118, -20), (-92, -92), (-34, -138)))]); p.line([tuple(v) for v in e], s.HI, 13)
        k = 1.0; cr = [(-62, 8), (-74, -62), (-34, -26), (0, -78), (34, -26), (74, -62), (62, 8)]; p.poly([(x + a * k, top + 6 + b * k) for a, b in cr], (255, 206, 58), (224, 146, 24), (-6, -6), w=7)                # корона
        for a, b, c in ((-74, -62, (255, 84, 96)), (0, -78, (70, 220, 255)), (74, -62, (255, 84, 96))): p.disk(x + a * k, top + 6 + b * k, 10, c, w=5)
        lk = (0, .1) if f else (0, .55); ey = y - (18 if f else 30)
        for sd in (-1, 1): p.eye(x + sd * (62 if f else 48), ey, 44 if f else 38, lk, 0 if f else .40, sd, s.DK, f)
        if f: p.disk(x, y + 62, 25, MOUTH, w=6)
        else: m = loop([(x - 66, y + 34), (x, y + 44), (x + 66, y + 34), (x + 40, y + 82), (x, y + 96), (x - 40, y + 82)]); p.poly([tuple(v) for v in m], MOUTH, w=7); p.poly([(x - 48, y + 38), (x - 34, y + 66), (x - 18, y + 41)], TOOTH, w=4); p.poly([(x + 48, y + 38), (x + 34, y + 66), (x + 18, y + 41)], TOOTH, w=4)
        if not f:                                                              # летит вниз: штрихи скорости
            for a in (-196, -168, 168, 196): z = 40 if abs(a) > 180 else 0; p.line([(x + a, y - 150 + z), (x + a, y - 30 + z)], (120, 96, 150), 7)


# ── 3. кракен: щупальца-верёвки ─────────────────────────────────────────
class Kraken:
    n = 7776; COL, DK, HI = (240, 74, 66), (170, 30, 54), (255, 160, 140)
    def __init__(s, full):
        s.full = full; s.c = (CX, CY - 26); s.prey = (CX + 252, 300); s.arm = []
        for i, a in enumerate((-58, -14, 24, 58, 92, 126, 160, 198, 236)):                 # щупальце: плавная волна, кончик закручен улиткой
            z = 1 if i % 2 else -1; R = (366, 392, 376, 398, 372, 398, 376, 392, 366)[i]; t = np.linspace(0, 1, 110)[:, None]; b = np.radians(a + z * 17 * np.sin(math.pi * 1.55 * t)); r = 84 + (R - 60) * t; q = np.c_[s.c[0] + r * np.cos(b), s.c[1] + r * np.sin(b)]
            f = unit(q[-4], q[-1]); m = np.array([-f[1], f[0]]) * -z; w = np.linspace(0, 1, 60)[1:, None]; r = 34 * (1 - .62 * w); u = w * 1.5 * math.pi; c = q[-1] + m * 34; q = np.vstack([q, c - m * r * np.cos(u) + f * r * np.sin(u)]); d = q - np.array(C0); h = np.hypot(*d.T); s.arm.append(np.array(C0) + d * np.minimum(1, (RC - 20) / np.maximum(h, 1))[:, None])
    def floor(s, q):
        from scipy.spatial import cKDTree; o = [np.hypot(*(q - np.array((s.c[0], s.c[1] - 14))).T) - 136]
        for a in s.arm: d, i = cKDTree(a).query(q); o.append(d - (30 - 21 * i / len(a)) - 9)
        return np.minimum.reduce(o)
    def draw(s, p):
        x, y = s.c
        for a in s.arm:
            n = len(a); R = 30 - 22 * np.linspace(0, 1, n); T = np.gradient(a, axis=0); T /= np.hypot(*T.T)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]
            for (u, v), r in zip(a, R): p.dot(u, v, r + 7, INK)
            for (u, v), r in zip(a, R): p.dot(u, v, r, s.COL)
            for (u, v), r, m in zip(a, R, N): p.dot(u - m[0] * r * .5, v - m[1] * r * .5, r * .26, s.HI)
            for i in range(10, n - 3, 9): r = R[i]; u, v = a[i] + N[i] * r * .52; p.dot(u, v, r * .40, s.DK); p.dot(u, v, r * .27, (255, 206, 190))
        q = loop([(x + a, y + b) for a, b in ((-108, 60), (-128, -40), (-92, -150), (0, -190), (92, -150), (128, -40), (108, 60), (0, 92))]); body(p, q, s.COL, s.DK, s.HI)
        e = smooth([(x - 98, y - 60), (x - 78, y - 122), (x - 24, y - 162)]); p.line([tuple(v) for v in e], s.HI, 11)
        for a, b, r in ((58, -138, 12), (84, -100, 9), (30, -160, 8)): p.dot(x + a, y + b, r, s.DK)
        lk = (0, .1) if s.full else look((x, y - 30), s.prey)
        for sd in (-1, 1): p.eye(x + sd * 50, y - 34, 42 if s.full else 38, lk, 0 if s.full else .42, sd, s.DK, s.full)
        if s.full: p.disk(x, y + 40, 21, MOUTH, w=6)
        else: p.poly([(x - 50, y + 26), (x, y + 34), (x + 50, y + 26), (x + 26, y + 62), (x, y + 70), (x - 26, y + 62)], MOUTH, w=6); teeth(p, (x - 44, y + 29), (x + 44, y + 29), 5, 15, 3)


# ── 4. призрак: тяжесть вверх ───────────────────────────────────────────
class Ghost:
    n = 8888; COL, DK, HI = (226, 238, 255), (160, 178, 226), (255, 255, 255)
    def __init__(s, full):
        s.full = full; s.c = (CX, CY - 4) if full else (CX - 40, CY - 30); s.prey = (CX + 176, 640); w, u, d = (150, 118, 104) if full else (138, 168, 168); x, y = s.c
        s.q = loop([(x - w, y + d * .5), (x - w * .94, y - u * .4), (x - w * .56, y - u * .92), (x, y - u * 1.08), (x + w * .56, y - u * .92), (x + w * .94, y - u * .4), (x + w, y + d * .5), (x + w * .98, y + d), (x + w * .62, y + d * .72), (x + w * .34, y + d * 1.06), (x, y + d * .74), (x - w * .34, y + d * 1.06), (x - w * .62, y + d * .72), (x - w * .98, y + d)], 220)
    def floor(s, q): d = np.abs(q[:, 1] - CY) - 52 - 14 * np.sin(q[:, 0] / 74); return np.minimum(d, away(q, s.q) - 13)
    def draw(s, p):
        x, y = s.c; f = s.full; body(p, s.q, s.COL, s.DK, s.HI)
        for sd in (-1, 1): a = smooth([(x + sd * (142 if f else 128), y + 8), (x + sd * (178 if f else 166), y - 16), (x + sd * (186 if f else 176), y - (46 if f else 54))], 40); p.limb([tuple(v) for v in a], 21, 15, s.COL, s.HI)
        lk = (0, 0) if f else look((x, y - 30), s.prey)
        for sd in (-1, 1): p.dot(x + sd * 46, y - (36 if f else 48), 33 if f else 30, INK); g = 9; p.dot(x + sd * 46 + lk[0] * g, y - (36 if f else 48) + lk[1] * g, 15 if f else 17, (120, 240, 255)); p.dot(x + sd * 46 + lk[0] * g - 5, y - (36 if f else 48) + lk[1] * g - 6, 5, (255, 255, 255))
        for sd in (-1, 1): p.dot(x + sd * 88, y - (4 if f else 10), 15, (255, 176, 206))
        m = loop([(x - 34, y + 14), (x, y + 6), (x + 34, y + 14), (x + 26, y + 52), (x, y + 64), (x - 26, y + 52)]) if f else loop([(x - 46, y + 8), (x, y + 18), (x + 46, y + 8), (x + 30, y + 54), (x, y + 66), (x - 30, y + 54)]); p.poly([tuple(v) for v in m], MOUTH, w=5); p.dot(x, y + (50 if f else 52), 13, TONG)
        if not f:                                                              # шарик взлетает: стрелки вверх
            u, v = s.prey
            for k in range(3): z = v - 78 - 44 * k; p.line([(u - 24, z), (u, z - 22), (u + 24, z)], (120, 240, 255), 9 - 2 * k)


# ── 5. гидра: съела — голова раздвоилась ────────────────────────────────
class Hydra:
    n = 8192; COL, DK, HI = (44, 122, 236), (22, 66, 160), (150, 206, 255)
    def __init__(s, full):
        s.full = full; s.o = (CX, CY + RC - 12); s.prey = (CX + 150, 330); s.nk = []
        if full:
            for a, R, b in ((-163, 372, 34), (-138, 336, -26), (-113, 372, 26), (-88, 330, -14), (-64, 372, -26), (-40, 336, 26), (-15, 372, -34), (-116, 196, 18), (-62, 196, -18)):
                e = P(a, R); m = (np.array(s.o) + e) / 2 + np.array([-(e[1] - s.o[1]), e[0] - s.o[0]]) / (np.hypot(e[0] - s.o[0], e[1] - s.o[1]) + 1) * b * 2.2; s.nk.append(smooth([s.o, tuple(m), e], 80))
        else: s.nk = [smooth([s.o, (CX - 70, CY + 280), (CX - 96, CY + 120), (CX - 40, CY - 30), (CX - 4, CY - 120)], 120)]
    def floor(s, q):
        from scipy.spatial import cKDTree; o = [np.hypot(*(q - np.array(s.o)).T) - 120]
        for a in s.nk: d, i = cKDTree(a).query(q); o.append(d - 26); e = a[-1]; f = unit(a[-6], a[-1]); f = unit((0, 0), f + np.array([.6 if f[0] >= 0 else -.6, .1])); o += [np.hypot(*(q - e - f * v).T) - 50 for v in (8, 60)]
        return np.minimum.reduce(o)
    def head(s, p, e, f, z, op, lk):
        if f[0] < 0: g = np.array([f[1], -f[0]])
        else: g = np.array([-f[1], f[0]])
        at = lambda a, b: tuple(np.array(e) + (f * a + g * b) * z); q = lambda *L: [at(a, b) for a, b in L]; j = 22 if op else 5
        for L in (((-22, -10), (-60, -34), (-14, -26)), ((-24, 4), (-62, -4), (-22, -10))): p.poly(q(*L), (255, 196, 60), (214, 134, 24), (-4, -4), w=5)
        p.poly(q((-20, 8), (12, 12), (44, 8 + j * .5), (74, 8 + j * .9), (68, 22 + j), (30, 30 + j * .6), (-10, 28)), s.COL, s.DK, (-6, -6), w=6)
        p.d.polygon(p.xy(q((2, 6), (42, 4), (74, 3), (72, 9 + j * .9), (40, 9 + j * .5))), fill=(150, 16, 50))
        p.poly(q((-26, -20), (0, -34), (30, -30), (54, -20), (78, -20), (90, -8), (82, 5), (50, 7), (8, 9), (-26, 10)), s.COL, s.DK, (-7, -7), w=6)
        for a in (34, 52, 70): p.poly(q((a - 6, 4), (a, 18 if op else 12), (a + 6, 4)), TOOTH, None, w=3)
        x, y = at(22, -14); p.eye(x, y, 17 * z, lk, .34 if op else 0, 1 if f[0] < 0 else -1, s.DK, not op)
    def draw(s, p):
        def neck(a, w0, w1):
            n = len(a); R = w0 + (w1 - w0) * np.linspace(0, 1, n); T = np.gradient(a, axis=0); T /= np.hypot(*T.T)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]; N *= np.sign(N[:, :1] + 1e-9)
            for (u, v), r in zip(a, R): p.dot(u, v, r + 7, INK)
            for (u, v), r in zip(a, R): p.dot(u, v, r, s.COL)
            for (u, v), r, m in zip(a, R, N): p.dot(u + m[0] * r * .52, v + m[1] * r * .52, r * .42, (130, 226, 214))
            for (u, v), r, m in zip(a, R, N): p.dot(u - m[0] * r * .56, v - m[1] * r * .56, r * .16, s.HI)
        o = np.array(s.o); q = loop([o + v for v in ((-150, 4), (-104, -58), (0, -84), (104, -58), (150, 4), (0, 16))]); body(p, q, s.COL, s.DK, s.HI)
        for a in sorted(s.nk, key=lambda a: a[-1][1]): neck(a, 25 if s.full else 40, 17 if s.full else 27)
        for i, a in enumerate(sorted(s.nk, key=lambda a: a[-1][1])):
            f = unit(a[-8], a[-1]); f = f if not s.full else unit((0, 0), f + np.array([.6 if f[0] >= 0 else -.6, .1])); f = f if s.full else unit(a[-1], np.array(s.prey) + (0, 10)); s.head(p, a[-1], f, 1.36 if s.full else 1.75, not s.full or i % 2 == 0, (0, 0) if s.full else look(a[-1], s.prey))
        p.d.ellipse(((CX - RC) * K, (CY - RC) * K, (CX + RC) * K, (CY + RC) * K), outline=(255, 255, 255), width=int(4.6 * K))


# ── 6. пришелец: из шара вылупляются двое ───────────────────────────────
class Alien:
    n = 6561; COL, DK, HI = (168, 236, 56), (96, 164, 24), (232, 255, 170)
    def __init__(s, full):
        s.full = full; s.c = (CX, CY - 6) if full else (CX, CY - 46); s.prey = (CX, 900); s.kids = [(a, R, z) for a, R, z in ((-128, 366, .52), (-54, 366, .52), (2, 378, .50), (50, 372, .52), (130, 372, .52), (178, 378, .50))] if full else []
    def floor(s, q): o = [np.hypot(*(q - np.array(s.c)).T) - 158] + [np.hypot(*(q - np.array(P(a, R))).T) - 148 * z for a, R, z in s.kids]; return np.minimum.reduce(o)
    def one(s, p, c, z, scared, lk, tilt=0.0):
        x, y = c; r = lambda a, b: (x + (a * math.cos(tilt) - b * math.sin(tilt)) * z, y + (a * math.sin(tilt) + b * math.cos(tilt)) * z); w = 8 if z > .5 else 4
        for sd in (-1, 1):
            for a, b, c_, d in ((86, 34, 150, 4), (74, 66, 142, 74), (46, 88, 96, 138)):               # шесть тонких ножек, без когтей
                q = smooth([r(sd * a, b), r(sd * (a + c_) / 2 + sd * 12, min(b, d) - 26), r(sd * c_, d)], 40)
                for k, (cw, col) in enumerate(((2 * w + 17 * z, INK), (15 * z, s.COL))): p.line([tuple(v) for v in q], col, cw)
        for sd in (-1, 1): a = smooth([r(sd * 34, -92), r(sd * 52, -142), r(sd * 88, -158)], 30); p.line([tuple(v) for v in a], INK, w * 1.6 + 9 * z); p.line([tuple(v) for v in a], s.COL, 9 * z); p.disk(*r(sd * 88, -158), 15 * z, (255, 92, 150), w=w * .7)
        q = loop([r(a, b) for a, b in ((-78, 70), (-118, 0), (-96, -78), (0, -116), (96, -78), (118, 0), (78, 70), (0, 100))]); p.poly([tuple(v) for v in q], s.COL, s.DK, (-14 * z, -16 * z), w)
        if z > .5: e = smooth([r(-94, -26), r(-76, -70), r(-26, -96)]); p.line([tuple(v) for v in e], s.HI, 10 * z)
        for sd in (-1, 1):                                                     # большие чёрные глаза-капли
            t = np.linspace(0, 2 * math.pi, 40); ex, ey = 50 * sd, -14; u = np.c_[34 * np.cos(t), 47 * np.sin(t)]; th = sd * .42; v = [r(ex + a * math.cos(th) - b * math.sin(th), ey + a * math.sin(th) + b * math.cos(th)) for a, b in u]; p.d.polygon(p.xy(v), fill=(12, 10, 26)); g = 9; p.dot(*r(ex + lk[0] * g - 9 * 1, ey + lk[1] * g - 16), 11 * z, (255, 255, 255)); p.dot(*r(ex + lk[0] * g + 9, ey + lk[1] * g + 14), 5 * z, (190, 220, 255))
        if scared: p.disk(*r(0, 58), 14 * z, MOUTH, w=w * .6)
        else: p.poly([tuple(v) for v in loop([r(a, b) for a, b in ((-32, 46), (0, 54), (32, 46), (18, 72), (0, 78), (-18, 72))])], MOUTH, w=max(2, int(w * .7))); p.poly([r(-18, 50), r(-10, 64), r(-3, 52)], TOOTH, w=2); p.poly([r(18, 50), r(10, 64), r(3, 52)], TOOTH, w=2)
    def draw(s, p):
        for a, R, z in s.kids: s.one(p, P(a, R), z, False, (0, 0), rad(a + 90))
        s.one(p, s.c, 1.15 if s.full else 1.35, s.full, (0, 0) if s.full else (0, .8))
        if not s.full:
            for sd in (-1, 1): x, y = CX + sd * 210, CY + 330; s.one(p, (x, y), .40, False, (-sd * .6, .3))


CAST = {2: Slime, 3: Kraken, 4: Ghost, 5: Hydra, 6: Alien}
NAME = {1: "ДРАКОН: новая гравитация", 2: "СЛАЙМ: прыгает, раздавил 1 → стало 2", 3: "КРАКЕН: шлёпнул щупальцем → стало 2", 4: "ПРИЗРАК: коснулся → копия падает ВВЕРХ", 5: "ГИДРА: съела 1 → голова раздвоилась", 6: "ПРИШЕЛЬЦЫ: из шарика вылезли двое"}


def half(C, full):
    s = C(full); p = Pen(); p.ring()
    if full: q, r = heap(s.n, s.floor); assert len(q) == s.n; beads(p.im, q, r, K); p.d = ImageDraw.Draw(p.im)
    s.draw(p); a = p.out()
    if not full: splat(a, np.array([s.prey[0]], float), np.array([s.prey[1]], float), np.array([46.0]), hue_rgb([.055]))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def cover(k):
    C = CAST[k]; im = Image.new("RGB", (W, H), (255, 255, 255)); im.paste(half(C, 0), (0, 0)); im.paste(half(C, 1), (W - HW, 0)); fat(im, C0[0], 32, "1 BALL", 150, (255, 255, 255)); fat(im, W - C0[0], 34, f"{C.n:,} BALLS", 128, (255, 219, 74)); return im


def sheet(ks):
    """Лист выбора: номер, картинка-обложка и одна строка правила по-русски."""
    w, h, g, b = 594, 334, 12, 42; n = (len(ks) + 1) // 2; S = Image.new("RGB", (2 * w + g, n * (h + b) + (n - 1) * g), (34, 35, 44)); d = ImageDraw.Draw(S); F = ImageFont.truetype(str(FAT), 46); T = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 23)
    for i, k in enumerate(ks):
        x, y = i % 2 * (w + g), i // 2 * (h + b + g); S.paste(Image.open(OUT / f"cover_{k}.jpg").convert("RGB").resize((w, h), Image.LANCZOS), (x, y)); d.ellipse((x + 8, y + h - 62, x + 62, y + h - 8), fill=(255, 219, 74), outline=(0, 0, 0), width=3); d.text((x + 35, y + h - 33), str(k), font=F, fill=(0, 0, 0), anchor="mm"); d.text((x + w / 2, y + h + b / 2), NAME[k], font=T, fill=(255, 255, 255), anchor="mm")
    S.save(OUT / "sheet.jpg", quality=82); print(OUT / "sheet.jpg", S.size)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    OUT.mkdir(parents=True, exist_ok=True); ks = [int(a) for a in sys.argv[1:]] or [2, 3, 4, 5, 6]; Image.open(HERE / "out" / "s2d06" / "cover_dragon_v1.jpg").save(OUT / "cover_1.jpg", quality=93)
    with ProcessPoolExecutor(3) as x:
        for k, im in zip(ks, x.map(cover, ks)): im.save(OUT / f"cover_{k}.jpg", quality=93)
    sheet([k for k in range(1, 7) if (OUT / f"cover_{k}.jpg").exists()])
