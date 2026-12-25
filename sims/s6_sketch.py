"""Новый ролик, шаг 1: четыре первых персонажа на выбор — обложки в нашем стиле (слева 1 шарик, справа ровно столько, сколько написано).
Мотивы взяты со свежих обложек ниши 25.12.2026 (числа просмотров — в S2D06_PLAN.md), рисунок свой.   python3 s6_sketch.py [1 2 3 4] → out/s2d06/cover_k.jpg и лист sketch.jpg"""
import math, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
from s3_base import HERE, hue_rgb, splat
from thumbs_trap import C0, FAT, H, HW, RC, W, beads, fat, heap

K = 3; OUT = HERE / "out" / "s2d06"; INK = (24, 10, 34); YEL, YE2 = (255, 222, 58), (255, 236, 120); CX, CY = C0; rad = math.radians
STEEL, SDK, SHI = (196, 206, 224), (120, 130, 158), (244, 248, 255)
P = lambda t, R, c=C0: (c[0] + R * math.cos(rad(t)), c[1] + R * math.sin(rad(t)))
unit = lambda a, b: (np.array(b, float) - a) / (np.hypot(*(np.array(b, float) - a)) + 1e-9)
mix = lambda a, b, t: tuple(int(p + (q - p) * t) for p, q in zip(a, b))


class Pen:
    """Плоский рисунок с тёмным кантом: каждая фигура — кант, заливка, тень снизу справа."""
    def __init__(s): s.im = Image.new("RGBA", (HW * K, H * K), (0, 0, 0, 255)); s.d = ImageDraw.Draw(s.im)
    def xy(s, q): return [(x * K, y * K) for x, y in q]
    def mask(s, f, dx=0, dy=0): m = Image.new("L", s.im.size, 0); f(ImageDraw.Draw(m), dx * K, dy * K); return m
    def fill(s, f, col, dark=None, sh=(0, 0)):
        m = s.mask(f); s.im.paste(col + (255,), mask=m)
        if dark: s.im.paste(dark + (255,), mask=ImageChops.subtract(m, s.mask(f, *sh)))
    def poly(s, q, col, dark=None, sh=(-9, -9), w=8, ink=INK):
        q = s.xy(q); c = q + q[:2]; s.d.line(c, fill=ink, width=2 * w * K, joint="curve"); [s.d.ellipse((x - w * K, y - w * K, x + w * K, y + w * K), fill=ink) for x, y in q]
        s.fill(lambda d, dx, dy: d.polygon([(x + dx, y + dy) for x, y in q], fill=255), col, dark, sh)
    def disk(s, x, y, r, col, dark=None, sh=(-12, -12), w=8, ink=INK):
        e = lambda d, r, dx=0, dy=0, **k: d.ellipse(((x - r) * K + dx, (y - r) * K + dy, (x + r) * K + dx, (y + r) * K + dy), **k)
        if w: e(s.d, r + w, fill=ink)
        s.fill(lambda d, dx, dy: e(d, r, dx, dy, fill=255), col, dark, sh)
    def dot(s, x, y, r, col): s.d.ellipse(((x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K), fill=col)
    def line(s, q, col, w): q = s.xy(q); s.d.line(q, fill=col, width=int(w * K), joint="curve"); [s.d.ellipse((x - w * K / 2, y - w * K / 2, x + w * K / 2, y + w * K / 2), fill=col) for x, y in q]
    def limb(s, q, w0, w1, col, hi, ink=INK, band=None):
        """Лапа: ломаная, утончается к концу; кант, заливка, светлый край, полосы."""
        q = [np.array(p, float) for p in q]; L = np.cumsum([0] + [np.hypot(*(b - a)) for a, b in zip(q, q[1:])]); n = int(L[-1] / 1.5); T = np.linspace(0, L[-1], n); X = np.interp(T, L, [p[0] for p in q]); Y = np.interp(T, L, [p[1] for p in q]); R = w0 + (w1 - w0) * T / L[-1]
        for x, y, r in zip(X, Y, R): s.dot(x, y, r + 7, ink)
        for x, y, r, t in zip(X, Y, R, T / L[-1]): s.dot(x, y, r, band[1] if band and any(abs(t - b) < band[2] for b in band[0]) else col)
        for x, y, r in zip(X, Y, R): s.dot(x - r * .30, y - r * .36, r * .30, hi)
    def eye(s, x, y, R, look, lid, side, skin, tired=False):
        s.dot(x, y, R + 7, INK); s.dot(x, y, R, YEL); s.dot(x, y + 2, R * .84, YE2); u, v = look; p = R * (.42 if not tired else .24); g = R * .38; s.dot(x + u * g, y + v * g, p, (16, 6, 24)); s.dot(x + u * g - p * .34, y + v * g - p * .4, p * .3, (255, 255, 255))
        if lid > 0:
            q = R + 3; X = np.linspace(-1, 1, 40); e = np.clip(-1.05 + 2.1 * lid - side * X * .42, -1.05, 1.05); top = -np.sqrt(np.maximum(0, 1 - X ** 2)); bot = np.minimum(np.maximum(e, top), -top); s.d.polygon(s.xy([(x + a * q, y + b * q) for a, b in zip(X, top)] + [(x + a * q, y + b * q) for a, b in zip(X[::-1], bot[::-1])]), fill=skin); on = bot > top + .02
            if on.sum() > 1: s.d.line(s.xy([(x + a * q, y + b * q) for a, b in zip(X[on], bot[on])]), fill=INK, width=int(8 * K))
    def ring(s): x, y, q = CX * K, CY * K, RC * K; s.d.ellipse((x - q, y - q, x + q, y + q), outline=(255, 255, 255), width=int(4.6 * K))
    def out(s): return np.asarray(s.im.convert("RGB").resize((HW, H), Image.LANCZOS), np.float32).copy()


seg = lambda p, a, b: (lambda ab: np.hypot(*(p - (np.array(a) + np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)[:, None] * ab)).T))(np.array(b, float) - np.array(a, float))
look = lambda a, b: tuple(unit(np.array(a, float), b))


# ── 1. шипастый шар на цепи ─────────────────────────────────────────────
class Mace:
    name = "SPIKE"; n = 5430; top = (CX, CY - RC + 4); L = 545; R = 112
    def __init__(s, full): s.full = full; s.th = rad(-13 if full else 24); s.c = (s.top[0] + s.L * math.sin(s.th), s.top[1] + s.L * math.cos(s.th)); s.prey = (300, 470)
    def floor(s, q): d = q - np.array(s.c); a = np.arctan2(d[:, 1], d[:, 0]) - s.th; w = np.abs((a / (2 * math.pi / 12) + .5) % 1 - .5) * 2; return np.minimum(np.hypot(*d.T) - (s.R + 60 - 42 * w), seg(q, s.top, s.c) - 24)
    def draw(s, p):
        u = unit(np.array(s.top), s.c); v = np.array([-u[1], u[0]]); n = 9; g = (s.L - s.R - 8) / n                                     # цепь: звенья через одно анфас и ребром
        for k in range(n):
            a = np.array(s.top) + u * g * (k - .18); b = a + u * g * 1.36
            if k % 2: p.line([a, b], INK, 22); p.line([a, b], SDK, 11); p.line([a - v * 2, b - v * 2], SHI, 3)
        for k in range(0, n, 2):
            a = np.array(s.top) + u * g * (k - .22); b = a + u * g * 1.44; p.line([a, b], INK, 42); p.line([a, b], STEEL, 28); p.line([a - v * 7, b - v * 7], SHI, 4); p.line([a + u * 5, b - u * 5], INK, 13); p.line([a + u * 7, b - u * 7], (0, 0, 0), 7)
        x, y = s.c; dg = math.degrees(s.th)
        for k in range(12):                                                    # шипы
            t = dg + 30 * k + 15; q = lambda R, o: (x + R * math.cos(rad(t)) - o * math.sin(rad(t)), y + R * math.sin(rad(t)) + o * math.cos(rad(t))); L = s.R + (66 if k % 2 else 52); p.poly([q(s.R - 12, -25), q(L, 0), q(s.R - 12, 25)], STEEL, None); p.d.polygon(p.xy([q(s.R - 12, 3), q(L - 3, 0), q(s.R - 12, 24)]), fill=SDK)
        red, dk, hi = (226, 44, 52), (150, 18, 40), (255, 128, 118); p.disk(x, y, s.R, red, dk, (-15, -17)); q = s.R - 13; p.d.arc(((x - q) * K, (y - q) * K, (x + q) * K, (y + q) * K), 190, 262, fill=hi, width=8 * K)
        for t, r, z in ((20, .80, 9), (62, .84, 6), (150, .82, 7), (330, .84, 6), (115, .88, 5)): p.dot(x + s.R * r * math.cos(rad(t)), y + s.R * r * math.sin(rad(t)), z, dk)
        lk = (0, .1) if s.full else look(s.c, s.prey)
        for sd in (-1, 1): p.eye(x + sd * 43, y - 22, 37 if s.full else 33, lk, 0 if s.full else .44, sd, dk, s.full)
        if s.full: p.disk(x, y + 54, 20, (70, 6, 26), w=6)
        else:                                                                  # оскал
            X = np.linspace(-64, 64, 9); up = [(x + a, y + 38 + 9 * (a / 64) ** 2 * -1) for a in X]; dn = [(x + a, y + 38 + 40 * (1 - (a / 66) ** 2)) for a in X[::-1]]; p.poly(up + dn, (70, 6, 26), w=6)
            for a, b in zip(X, X[1:]): m = (a + b) / 2; h = 20 * (1 - (m / 72) ** 2) + 5; p.d.polygon(p.xy([(x + a, y + 38 - 9 * (a / 64) ** 2), (x + b, y + 38 - 9 * (b / 64) ** 2), (x + m, y + 38 + h)]), fill=(255, 254, 246))


# ── 2. дракон-кольцо ────────────────────────────────────────────────────
class Dragon:
    """Тело лежит вдоль круга, шея загибается внутрь, голова крупная и смотрит в круг."""
    name = "DRAGON"; n = 9160; Rb = RC - 40; z = 2.15
    def __init__(s, full):
        s.full = full; a1 = 150.0; ln = 318 if full else 128; s.prey = (640, 420); T = np.linspace(a1 - ln, a1, int(ln * 3)); u = np.linspace(0, 1, 160)[1:]
        X = np.array([P(t, s.Rb) for t in T] + [P(a1 + 40 * v - 9 * v * v, s.Rb - 178 * v ** 1.9) for v in u]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; g = np.arange(0, L[-1], 2.0); s.X = np.c_[np.interp(g, L, X[:, 0]), np.interp(g, L, X[:, 1])]
        f = np.gradient(s.X, axis=0); f = np.stack([np.convolve(np.pad(f[:, k], 12, "edge"), np.ones(25) / 25, "valid") for k in (0, 1)], 1); s.f = f / np.hypot(*f.T)[:, None]; s.nn = np.c_[-s.f[:, 1], s.f[:, 0]]; v = np.linspace(0, 1, len(g)); s.w = 5 + 33 * np.minimum(1, v * (3.0 if full else 1.6)) ** .8; s.w += 8 * np.clip((v - (1 - 150 / L[-1])) / (150 / L[-1]), 0, 1)
        s.o, s.ff, s.n2 = s.X[-1], s.f[-1], s.nn[-1]
    def at(s, a, b): return tuple(s.o + (s.ff * a + s.n2 * b) * s.z)
    def floor(s, q): from scipy.spatial import cKDTree; d, i = cKDTree(s.X).query(q); m = [np.hypot(*(q - np.array(s.at(a, b))).T) - r * s.z for a, b, r in ((4, -6, 40), (40, -2, 38), (76, 2, 28), (-28, -40, 14), (-10, -56, 10))]; return np.minimum.reduce([d - s.w[i] - 11] + m)
    def draw(s, p):
        G, GD, GH, B, BD, OR = (32, 190, 108), (12, 122, 84), (142, 246, 168), (255, 206, 92), (222, 146, 40), (255, 112, 40); X, N, w = s.X, s.nn, s.w[:, None]; n = len(X); q = lambda *L: [s.at(a, b) for a, b in L]
        for i in range(26, n - 12, 31): e = w[i, 0]; h = 8 + 13 * (e / 40); a, b, c = X[i - 9] - N[i - 9] * (e - 5), X[i - 2] - N[i - 2] * (e + h), X[i + 10] - N[i + 10] * (e - 5); p.poly([tuple(a), tuple(b), tuple(c)], OR, w=5)          # гребень
        for r, c in ((7, INK), (0, G)): p.d.polygon(p.xy(list(X - N * (w + r)) + list((X + N * (w + r))[::-1])), fill=c)
        p.d.polygon(p.xy(list(X + N * w * .30) + list((X + N * w)[::-1])), fill=B)
        for i in range(10, n, 12): p.line([X[i] + N[i] * w[i] * .34, X[i] + N[i] * w[i] * .97], BD, 2.6)
        for k, i in enumerate(range(30, n - 4, 13)):
            for jj, o in enumerate((.04, .50)): c = X[min(n - 1, i + 6 * jj)] - N[i] * w[i] * o; r = w[i, 0] * .23; a = math.degrees(math.atan2(s.f[i, 1], s.f[i, 0])); p.d.arc(((c[0] - r) * K, (c[1] - r) * K, (c[0] + r) * K, (c[1] + r) * K), a - 90, a + 90, fill=GD, width=int(3.2 * K))
        p.d.line(p.xy(list(X[30:] - N[30:] * w[30:] * .80)), fill=GH, width=int(4 * K), joint="curve")
        for L in (((-30, -4), (-66, -30), (-22, -24)), ((-28, 8), (-68, -2), (-26, -10)), ((-20, -18), (-50, -50), (-8, -30))): p.poly(q(*L), OR, (206, 70, 20), (-4, -4), w=6)                 # грива
        p.poly(q((4, -24), (-34, -66), (20, -33)), (255, 236, 190), (206, 160, 100), (-5, 0), w=6)                                        # рог
        op = not s.full; j = 27 if op else 12
        p.poly(q((-22, 6), (10, 12), (42, 8 + j * .5), (78, 8 + j * .86), (74, 22 + j), (36, 31 + j * .7), (-6, 31), (-26, 22)), G, GD, (-8, -8), w=7)                                     # нижняя челюсть
        p.d.polygon(p.xy(q((6, 6), (44, 6), (80, 4), (76, 8 + j * .86), (42, 9 + j * .5))), fill=(150, 16, 50)); p.poly(q((16, 12), (48, 13 + j * .30), (88 if op else 70, 10 + j * .42), (58, 20 + j * .5), (22, 20)), (255, 92, 120), w=4)
        for a in (28, 42, 56, 70): b = 8 + j * .86 * (a - 6) / 70; p.poly(q((a - 5, b + 2), (a + 1, b - 12), (a + 6, b + 2)), (255, 254, 246), w=3)
        p.poly(q((-26, -22), (2, -35), (32, -31), (56, -20), (82, -21), (95, -9), (88, 5), (52, 7), (10, 9), (-26, 8)), G, GD, (-9, -9), w=7)           # верх головы
        for a in (34, 48, 62, 77): p.poly(q((a - 6, 5), (a, 20 if op else 14), (a + 6, 5)), (255, 254, 246), w=3)
        e = s.at(27, -15); side = -1; p.eye(*e, 40 if s.full else 34, (0, 0) if s.full else look(e, s.prey), 0 if s.full else .38, side, GD, s.full); p.dot(*s.at(83, -11), 6, INK)
        for k in (0, 1): m = [s.at(88 + 26 * u, -8 + (18 + 22 * k) * u * (1 if k else -1) + 6 * math.sin(5 * u)) for u in np.linspace(0, 1, 14)]; p.line(m, INK, 11); p.line(m, OR, 6)              # усы


# ── 3. паук ─────────────────────────────────────────────────────────────
class Spider:
    name = "SPIDER"; n = 8540; c = (CX, CY + 14); R = 118
    def __init__(s, full):
        s.full = full; s.prey = (CX - 6, 300); s.legs = []
        for sd in (-1, 1):
            for a, lift in ((-58, 60), (-20, 84), (18, 78), (54, 40)):
                t = a if sd > 0 else 180 - a; foot = np.array(P(t, RC - 6)); hip = np.array(P(t, s.R - 14, s.c)); m = hip + (foot - hip) * .52 + np.array([0, -lift]); s.legs.append((hip, m, foot))
    def floor(s, q): f = np.hypot(*(q - np.array(s.c)).T) - s.R - 18; return np.minimum.reduce([f] + [np.minimum(seg(q, a, b), seg(q, b, c)) - 24 for a, b, c in s.legs])
    def web(s, p):
        for k in range(16): p.line([C0, P(22.5 * k + 11, RC - 3)], (58, 60, 78), 2.2)
        for R in (150, 225, 300, 372, 430): q = [P(22.5 * k + 11, R) for k in range(17)]; [p.d.line(p.xy([(a[0] * (1 - u) ** 2 + 2 * u * (1 - u) * (CX + ((a[0] + b[0]) / 2 - CX) * .93) + b[0] * u * u, a[1] * (1 - u) ** 2 + 2 * u * (1 - u) * (CY + ((a[1] + b[1]) / 2 - CY) * .93) + b[1] * u * u) for u in np.linspace(0, 1, 9)]), fill=(58, 60, 78), width=int(2.2 * K)) for a, b in zip(q, q[1:])]
    def draw(s, p):
        A, AD, AH, OR = (92, 66, 158), (56, 36, 108), (178, 150, 240), (255, 138, 36); x, y = s.c
        for a, b, c in s.legs: p.limb((a, b, c), 17, 6, A, AH, band=((.30, .50, .72), OR, .035)); p.dot(*b, 15, INK); p.dot(*b, 11, A)
        p.disk(x, y, s.R, A, AD, (-15, -17)); g = np.random.default_rng(4)
        for t in np.linspace(196, 344, 15): a, b = P(t + g.uniform(-3, 3), s.R - 6, s.c), P(t + g.uniform(-3, 3), s.R + 17, s.c); p.line([a, b], INK, 5)                         # щетина
        q = s.R - 13; p.d.arc(((x - q) * K, (y - q) * K, (x + q) * K, (y + q) * K), 200, 262, fill=AH, width=7 * K)
        for dx, dy, r in ((-58, -62, 11), (58, -62, 11), (-22, -80, 9), (22, -80, 9)): p.dot(x + dx, y + dy, r + 4, INK); p.dot(x + dx, y + dy, r, (255, 74, 74)); p.dot(x + dx - 3, y + dy - 3, r * .3, (255, 255, 255))
        lk = (0, .15) if s.full else look(s.c, s.prey)
        for sd in (-1, 1): p.eye(x + sd * 43, y - 18, 39 if s.full else 35, lk, 0 if s.full else .42, sd, AD, s.full)
        m = 46 if s.full else 40; p.poly([(x - 50, y + 34), (x, y + 40), (x + 50, y + 34), (x + 30, y + 34 + m * .8), (x, y + 38 + m), (x - 30, y + 34 + m * .8)], (70, 6, 40), w=6)
        for sd in (-1, 1): p.poly([(x + sd * 40, y + 34), (x + sd * 12, y + 37), (x + sd * 20, y + 86)], (255, 254, 246), (206, 212, 232), (-6 * sd, 0), w=5)


# ── 4. жнец: череп в центре, коса по кругу ──────────────────────────────
class Reaper:
    name = "SCYTHE"; n = 4980; R = 104
    def __init__(s, full): s.full = full; s.t = -128.0 if full else -40.0; s.prey = (262, 420)
    def blade(s): t0, sp = s.t - 6, 84; T = np.linspace(0, 1, 40); return [P(t0 + sp * u, RC - 16) for u in T] + [P(t0 + sp * u, RC - 16 - 96 * (1 - u) ** .75 * min(1, .55 + u * 3)) for u in T[::-1]]
    def floor(s, q):
        d = q - np.array(C0); r = np.hypot(*d.T); u = ((np.degrees(np.arctan2(d[:, 1], d[:, 0])) - s.t + 6 + 180) % 360 - 180) / 84; f = np.where((u > -.06) & (u < 1.02), RC - 16 - 96 * np.clip(1 - u, 0, 1) ** .75 - 12 - r, 99); return np.minimum.reduce([f, seg(q, C0, P(s.t, RC - 30)) - 24, r - s.R - 30, np.hypot(*(q - np.array((CX, CY - 60))).T) - s.R - 6])
    def draw(s, p):
        WD, WH = (150, 92, 48), (222, 160, 96); a, b = P(s.t + 180, 150), P(s.t, RC - 22); p.line([a, b], INK, 36); p.line([a, b], WD, 22); u = unit(np.array(a), b); v = np.array([u[1], -u[0]]) * 5; p.line([np.array(a) + v, np.array(b) + v], WH, 5)
        for r in (210, 236): g, h = P(s.t, r), P(s.t, r + 12); p.line([g, h], INK, 40); p.line([g, h], (255, 196, 60), 27)
        q = s.blade(); p.poly(q, STEEL, None, w=8); p.d.polygon(p.xy(q[40:] + [P(s.t - 6 + 84 * k, RC - 16 - 60 * (1 - k) ** .75 * min(1, .55 + k * 3)) for k in np.linspace(0, 1, 40)]), fill=SHI); p.d.line(p.xy(q[:40]), fill=SDK, width=9 * K); c = P(s.t, RC - 58); p.disk(*c, 17, (255, 196, 60), (206, 130, 20), (-5, -5), w=6)
        x, y = CX, CY; HD, HDD, HH = (58, 50, 104), (34, 28, 70), (120, 108, 190); r = s.R                                                    # капюшон и череп
        p.poly([(x + (r + 26) * math.cos(rad(t)) * (1.0 if math.sin(rad(t)) < 0 else 1.05), y - 4 + (r + 24) * math.sin(rad(t)) * (1.26 if math.sin(rad(t)) < 0 else .98) - (26 * max(0, -math.sin(rad(t))) ** 6)) for t in range(0, 360, 6)], HD, HDD, (-13, -13)); q = r + 14; p.d.arc(((x - q) * K, (y - 10 - q * 1.22) * K, (x + q) * K, (y - 10 + q) * K), 196, 250, fill=HH, width=6 * K)
        p.disk(x, y + 4, r - 6, (18, 10, 34), w=0); BN, BD = (250, 244, 226), (206, 196, 176); p.poly([(x - 46, y + 30), (x + 46, y + 30), (x + 38, y + 84), (x - 38, y + 84)], BN, BD, (-6, -6), w=6); p.disk(x, y - 12, r - 26, BN, BD, (-11, -11), w=6); p.d.polygon(p.xy([(x - 43, y + 26), (x + 43, y + 26), (x + 37, y + 74), (x - 37, y + 74)]), fill=BN)
        for d in (-22, 0, 22): p.line([(x + d, y + 52), (x + d * .92, y + 82)], INK, 5)
        p.line([(x - 38, y + 58), (x + 38, y + 58)], INK, 4) if not s.full else p.disk(x, y + 60, 15, INK, w=0); lk = (0, 0) if s.full else look((x, y), s.prey)
        for sd in (-1, 1): ex, ey = x + sd * 34, y - 12; p.dot(ex, ey, 27, INK); p.dot(ex + lk[0] * 6, ey + lk[1] * 6, 15 if not s.full else 11, (90, 255, 120)); p.dot(ex + lk[0] * 6, ey + lk[1] * 6, 7 if not s.full else 5, (226, 255, 226)); (None if s.full else p.line([(x + sd * 8, y - 24), (x + sd * 62, y - 46)], INK, 11))
        p.poly([(x, y + 12), (x - 9, y + 28), (x + 9, y + 28)], INK, w=1)


CAST = {1: Mace, 2: Dragon, 3: Spider, 4: Reaper}


def half(C, full):
    s = C(full); p = Pen(); p.ring()
    if full: q, r = heap(s.n, s.floor); assert len(q) == s.n; beads(p.im, q, r, K); p.d = ImageDraw.Draw(p.im)
    elif hasattr(s, "web"): s.web(p)
    s.draw(p); a = p.out()
    if not full: splat(a, np.array([s.prey[0]], float), np.array([s.prey[1]], float), np.array([46.0]), hue_rgb([.055]))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def cover(k):
    C = CAST[k]; im = Image.new("RGB", (W, H), (255, 255, 255)); im.paste(half(C, 0), (0, 0)); im.paste(half(C, 1), (W - HW, 0)); fat(im, C0[0], 32, "1 BALL", 150, (255, 255, 255)); fat(im, W - C0[0], 34, f"{C.n:,} BALLS", 128, (255, 219, 74)); return im


def sheet(ks):
    w, h, g = 600, 337, 8; S = Image.new("RGB", (2 * w + g, 2 * h + g), (72, 74, 88)); d = ImageDraw.Draw(S); F = ImageFont.truetype(str(FAT), 46)
    for i, k in enumerate(ks): x, y = i % 2 * (w + g), i // 2 * (h + g); S.paste(Image.open(OUT / f"cover_{k}.jpg").resize((w, h), Image.LANCZOS), (x, y)); d.ellipse((x + 8, y + h - 62, x + 62, y + h - 8), fill=(255, 219, 74), outline=(0, 0, 0), width=3); d.text((x + 35, y + h - 33), str(k), font=F, fill=(0, 0, 0), anchor="mm")
    S.save(OUT / "sketch.jpg", quality=80); print(S.size)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    ks = [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4]
    with ProcessPoolExecutor(4) as x:
        for k, im in zip(ks, x.map(cover, ks)): im.save(OUT / f"cover_{k}.jpg", quality=93)
    sheet([k for k in (1, 2, 3, 4) if (OUT / f"cover_{k}.jpg").exists()])
