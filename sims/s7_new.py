"""Лист совсем новых монстров (26.12.2026, вечер): никого из прежних листов — червь, слепой, сундук-мимик, удильщик, тирекс в колесе, чёрная дыра. У каждого своя физика и большая зубастая пасть на обложке.
Рисунок свой, приёмы — из s6_sketch.py и s7_sketch.py.   python3 s7_new.py [1 … 6] → out/s2d07/new_k.jpg и лист sheet_v2.jpg"""
import colorsys, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from s3_base import HERE, hue_rgb, splat
from s6_sketch import C0, CX, CY, INK, K, P, RC, YEL, Pen, look, rad, unit
from s7_sketch import MOUTH, OUT, TONG, TOOTH, away, loop, smooth
from thumbs_trap import FAT, H, HW, W, fat, heap

GOLD, GDK, GHI = (255, 200, 52), (206, 128, 22), (255, 242, 170); TAU = 2 * math.pi


def loc(o, a=0.0, z=1.0, m=1):
    """Местные координаты: начало o, поворот a в градусах, размер z, m = -1 — зеркально."""
    c, s = math.cos(rad(a)), math.sin(rad(a)); return lambda x, y: (o[0] + z * (m * x * c - y * s), o[1] + z * (m * x * s + y * c))


def beads(im, Q, r, t, lit=None, gold=False, seed=4):
    """Мелкие шары (или монеты): t 0…1 — место в радуге, lit — освещённость каждого."""
    d = ImageDraw.Draw(im); rg = np.random.default_rng(seed); hue = np.interp(t, [0, .10, .22, .42, .60, .76, .90, 1], [.0, .055, .145, .34, .50, .63, .77, .86]); lit = np.ones(len(Q)) if lit is None else lit; q = r * K
    for (x, y), h, u, l in zip(Q * K, hue, t, lit):
        e = lambda k, c, dx=0, dy=0: d.ellipse((x + dx * q - q * k, y + dy * q - q * k, x + dx * q + q * k, y + dy * q + q * k), fill=tuple(int(min(255, v * l)) for v in c))
        if gold: j = rg.uniform(.90, 1.04); f = (255 * j, (214 - 66 * u) * j, (92 - 74 * u) * j); e(1, (104, 54, 6)); e(.90, f); e(.60, tuple(v * .80 for v in f)); e(.50, tuple(v * .93 for v in f)); e(.20, (255, 250, 214), -.40, -.42)
        else: c = lambda s, v: tuple(255 * w for w in colorsys.hsv_to_rgb((h + rg.uniform(-.012, .012)) % 1, s, v)); e(1, c(.95, .50)); e(.90, c(.84, .96)); e(.43, c(.52, 1.0), -.21, -.30); e(.20, (255, 255, 255), -.25, -.37)


def fangs(p, q, n, h, w=4, to=None, col=TOOTH):
    """Зубы вдоль кривой q: n штук длиной h; остриём к точке to или по нормали."""
    q = np.array(q, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; at = lambda s: np.array([np.interp(s, L, q[:, k]) for k in (0, 1)]); g = L[-1] / n
    for i in range(n): a, b, c = at(g * (i + .06)), at(g * (i + .5)), at(g * (i + .94)); u = (c - a) / np.hypot(*(c - a)); v = unit(b, to) if to is not None else np.array([-u[1], u[0]]); p.poly([tuple(a), tuple(b + v * (h[i] if hasattr(h, "__len__") else h)), tuple(c)], col, None, w=w)


def tube(p, X, R, col, dk, hi, w=8, step=0, bulge=16):
    """Толстое тело вдоль кривой: кант, заливка, тень снизу, кольца сегментов."""
    X = np.array(X, float); f = np.gradient(X, axis=0); f /= np.hypot(*f.T)[:, None]; N = np.c_[-f[:, 1], f[:, 0]]; R = np.asarray(R, float)[:, None]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]
    if step: R = R * (1 + .055 * np.abs(np.sin(math.pi * L / step)))[:, None]
    side = lambda a, b: p.xy([tuple(v) for v in np.vstack([X + N * R * a + N * (w * np.sign(a) if abs(a) > 1 else 0), (X + N * R * b + N * (w * np.sign(b) if abs(b) > 1 else 0))[::-1]])])
    p.d.polygon(side(-1.0001, 1.0001), fill=INK); p.d.polygon(side(-1, 1), fill=col); p.d.polygon(side(.38, 1), fill=dk); p.d.polygon(side(-.80, -.58), fill=hi)
    if step:
        for s in np.arange(step, L[-1], step):
            i = int(np.searchsorted(L, s)); v = np.linspace(-1, 1, 25); q = X[i] + N[i] * R[i] * v[:, None] + f[i] * (bulge * (1 - v ** 2))[:, None]; p.d.line(p.xy([tuple(a) for a in q]), fill=INK, width=int(5 * K), joint="curve")


def maw(p, o, ang, A, B, nf, nt, col, dk, hi, deep=0.0):
    """Круглая пасть: лепестки губы, десна, три кольца зубов, горло. A — поперёк взгляда, B — вдоль (B = A — смотрит на нас)."""
    r = loc(o, ang); q = lambda t, k, sh=0.0: r(B * k * math.cos(t) - deep * sh, A * k * math.sin(t)); E = lambda k, sh=0.0, n=73: [q(t, k, sh) for t in np.linspace(0, TAU, n)]
    for i in range(nf): t, g = TAU * (i + .5) / nf, math.pi / nf; p.poly([q(t - g * .96, .94), q(t - g * .62, 1.20), q(t, 1.33), q(t + g * .62, 1.20), q(t + g * .96, .94)], col if i % 2 else dk, None, w=7)
    p.poly(E(1.02), col, dk, (-9, -10), w=8); p.poly(E(.885), (196, 38, 66), w=5)
    for k, sh, n, h, c, tc in ((.84, .25, nt, .36, (122, 12, 44), TOOTH), (.56, .8, int(nt * .72), .25, (74, 6, 32), (238, 226, 206)), (.33, 1.3, int(nt * .5), .15, (38, 2, 20), (206, 186, 168))):
        p.poly(E(k, sh), c, w=4)
        for i in range(n): t, g = TAU * (i + .5) / n, math.pi / n; p.poly([q(t - g * .84, k, sh), q(t, k - h, sh + .15), q(t + g * .84, k, sh)], tc, None, w=3)
    p.poly(E(.15, 1.6), (8, 0, 6), w=2)


def crack(p, a, span, seed=3):
    """Круг проломлен: дыра в белой линии и осколки дуги."""
    rg = np.random.default_rng(seed); p.d.line(p.xy([P(t, RC) for t in np.linspace(a - span, a + span, 60)]), fill=(0, 0, 0), width=int(16 * K))
    for s in (-1, 1):
        for i in range(3): t = a + s * (span + 1 - 5.2 * i); o = P(t, RC - 14 - 26 * i - rg.uniform(0, 14)); g = rad(t + 90 + s * (18 + 22 * i)); l = 17 - 3 * i; p.line([(o[0] - l * math.cos(g), o[1] - l * math.sin(g)), (o[0] + l * math.cos(g), o[1] + l * math.sin(g))], (255, 255, 255), 5)


# ── 1. червь: ползёт под шарами и выныривает ────────────────────────────
class Worm:
    n = 7680; COL, DK, HI = (232, 180, 98), (172, 112, 48), (255, 230, 168)
    def __init__(s, full): s.full = full; s.o = (CX, CY + 24); s.prey = (700, 352); s.A = 176
    def floor(s, q): return np.hypot(*(q - np.array(s.o)).T) - s.A * 1.33 - 14
    def draw(s, p):
        if s.full: maw(p, s.o, -90, s.A, s.A, 14, 20, s.COL, s.DK, s.HI); return
        crack(p, 118, 15); X = smooth([P(119, RC + 80), (258, 905), (226, 770), (268, 640), (382, 548), (468, 500)], 260); tube(p, X, np.interp(np.linspace(0, 1, len(X)), [0, .5, 1], [84, 88, 96]), s.COL, s.DK, s.HI, step=44); u = unit(X[-1], s.prey); maw(p, tuple(X[-1] + u * 26), math.degrees(math.atan2(u[1], u[0])), 124, 74, 12, 16, s.COL, s.DK, s.HI, 13)


# ── 2. слепой: глаз нет, огромные уши, кусает того, кто шумит ───────────
class Ears:
    n = 8420; COL, DK, HI = (222, 206, 242), (160, 134, 202), (252, 246, 255); PINK, PDK = (255, 138, 170), (214, 84, 130)
    def __init__(s, full):
        s.full = full; s.c = (CX, CY + 66) if full else (CX - 62, CY + 246); s.prey = P(-20, RC - 49); s.r = loc(s.c, 0 if full else 5, .98 if full else 1.0)
        s.head = loop([s.r(a, b) for a, b in ((-152, 8), (-132, -76), (-64, -122), (0, -130), (64, -122), (132, -76), (152, 8), (126, 92), (0, 128), (-126, 92))]); s.ear = {}
        for sd in (-1, 1): k = 1.0 if full else (1.10 if sd > 0 else .94); s.ear[sd] = [loop([s.r(sd * a * k, b * k) for a, b in q]) for q in (((52, -96), (92, -226), (190, -372), (268, -276), (246, -128), (134, -18)), ((88, -112), (122, -220), (192, -328), (240, -262), (218, -136), (140, -54)))]
    def floor(s, q): return np.minimum.reduce([away(q, s.head) - 15, away(q, s.ear[-1][0]) - 13, away(q, s.ear[1][0]) - 13] + [np.hypot(*(q - np.array(s.r(sd * 66, 136))).T) - 58 for sd in (-1, 1)])
    def draw(s, p):
        r = s.r; f = s.full
        if not f:                                                              # шарик стукнул о круг — пошёл звук
            o = P(-20, RC); [p.d.arc(((o[0] - R) * K, (o[1] - R) * K, (o[0] + R) * K, (o[1] + R) * K), 160 - 24, 160 + 24, fill=YEL, width=int(w * K)) for R, w in ((128, 11), (170, 9), (212, 7))]
        for sd in (-1, 1):
            a, b = s.ear[sd]; p.poly([tuple(v) for v in a], s.COL, s.DK, (-10 * sd, -12)); p.poly([tuple(v) for v in b], s.PINK, s.PDK, (-12 * sd, -8), w=5); k = 1.0 if f else (1.10 if sd > 0 else .94)
            for x, y in ((150, -262), (196, -250), (216, -196)): e = smooth([s.r(sd * 124 * k, -84 * k), s.r(sd * (x * .5 + 70) * k, (y * .55 - 60) * k), s.r(sd * x * k, y * k)], 24); p.line([tuple(v) for v in e], s.PDK, 6)
        for sd in (-1, 1):                                                     # ступни без когтей
            for j in (-1, 0, 1): p.disk(*r(sd * 66 + j * 27, 142 - 4 * abs(j)), 17, s.COL, s.DK, (-4, -5), w=7)
            p.poly([tuple(v) for v in loop([r(sd * 66 + a, 120 + b) for a, b in ((-44, 6), (0, -22), (44, 6), (30, 22), (-30, 22))])], s.COL, w=0)
        p.poly([tuple(v) for v in s.head], s.COL, s.DK, (-15, -17)); p.line([tuple(v) for v in smooth([r(-122, -46), r(-96, -84), r(-46, -106)])], s.HI, 12)
        for sd in (-1, 1):                                                     # вместо глаз — складки кожи
            if f: p.line([r(sd * 84, -64), r(sd * 42, -42), r(sd * 84, -22)], INK, 11)
            else: p.line([tuple(v) for v in smooth([r(sd * 34, -40), r(sd * 60, -26), r(sd * 88, -42)], 24)], INK, 10); p.line([r(sd * 46, -58), r(sd * 76, -60)], s.DK, 6)
            p.line([r(sd * 9, -12), r(sd * 13, 0)], INK, 6)
        if f: m = loop([r(a, b) for a, b in ((-92, 40), (-56, 14), (0, 8), (56, 14), (92, 40), (62, 100), (0, 114), (-62, 100))]); p.poly([tuple(v) for v in m], (122, 12, 44), w=8); p.poly([tuple(v) for v in loop([r(a, b) for a, b in ((-44, 84), (0, 70), (44, 84), (30, 102), (0, 107), (-30, 102))])], TONG, w=4); fangs(p, np.vstack([m, m[:1]]), 20, 27, 4, r(0, 60))
        else: up = smooth([r(-126, 6), r(-70, 32), r(0, 40), r(70, 32), r(126, 6)], 60); dn = smooth([r(126, 6), r(88, 72), r(0, 98), r(-88, 72), r(-126, 6)], 60); p.poly([tuple(v) for v in up] + [tuple(v) for v in dn], (122, 12, 44), w=8); fangs(p, dn[6:-6], 9, 32, 4); fangs(p, up[3:-3], 10, 33, 4)


# ── 3. сундук-мимик: монета внутрь — две наружу ─────────────────────────
class Chest:
    n = 7777; word = "COIN"; WD, WK, WH = (176, 100, 46), (118, 60, 26), (226, 152, 84)
    def __init__(s, full): s.full = full; s.prey = (706, 420); s.r = loc((CX, CY + 96) if full else (CX - 76, CY + 180), 0 if full else -13, 1.04 if full else 1.12); s.box = np.array([s.r(a, b) for a, b in ((-172, 4), (-186, -206), (-150, -268), (0, -290), (150, -268), (186, -206), (172, 4), (156, 160), (-156, 160))])
    def floor(s, q): e = np.vstack([a + (b - a) * np.linspace(0, 1, 60)[:, None] for a, b in zip(s.box, np.roll(s.box, -1, 0))]); return np.minimum(away(q, e) - 15, np.hypot(*(q - np.array(s.r(96, 178))).T) - 40)
    def coin(s, p, x, y, R): p.disk(x, y, R, GOLD, GDK, (-6, -7), w=6); p.disk(x, y, R * .66, (244, 176, 34), GDK, (5, 6), w=0); t = np.linspace(-90, 270, 11)[:-1]; p.d.polygon(p.xy([(x + R * (.46 if i % 2 == 0 else .20) * math.cos(rad(a)), y + R * (.46 if i % 2 == 0 else .20) * math.sin(rad(a))) for i, a in enumerate(t)]), fill=GHI); p.dot(x - R * .52, y - R * .56, R * .13, (255, 255, 255))
    def draw(s, p):
        r, f = s.r, s.full; q = lambda *L: [r(a, b) for a, b in L]
        if not f:
            for a, l in ((-120, 46), (-40, 64), (44, 58), (124, 40)): p.line(q((a, 186), (a - 6, 186 + l)), (120, 104, 84), 7)                    # подпрыгнул
        p.poly(q((-176, -126), (-186, -206), (-150, -268), (0, -290), (150, -268), (186, -206), (176, -126)), s.WD, s.WK, (-12, -14), w=9)                 # крышка
        for y, k in ((-232, 172), (-180, 182)): p.line(q((-k + 8, y), (0, y - 12), (k - 8, y)), s.WK, 6)
        p.line(q((-158, -240), (-138, -258), (-60, -272)), s.WH, 8)
        for a, b in ((-138, -118), (104, 122)): p.poly(q((a - 12, -124), (a - 12, -262 if a < 0 else -266), (a + 24, -270 if a < 0 else -262), (a + 24, -124)), GOLD, GDK, (-8, 0), w=6)
        p.poly(q((-172, -126), (172, -126), (164, 10), (-164, 10)), (40, 5, 28), w=8)                                                              # нутро
        e = 0 if f else 1; lk = (0, 0) if f else look(r(0, -60), s.prey)
        for sd in (-1, 1): p.eye(*r(sd * 66, -62), 35 if f else 33, lk, 0 if f else .36, sd, (92, 20, 52), f)
        p.poly(q((-164, 0), (164, 0), (152, 158), (-152, 158)), s.WD, s.WK, (-12, -14), w=9)
        for y in (54, 106): p.line(q((-158, y), (158, y)), s.WK, 6)
        p.line(q((-146, 18), (-70, 18)), s.WH, 7)
        for a in (-138, 102): p.poly(q((a - 4, 2), (a + 36, 2), (a + 34, 156), (a - 1, 156)), GOLD, GDK, (-8, 0), w=6); [p.dot(*r(a + 16, y), 5, GDK) for y in (24, 80, 134)]
        fangs(p, q((-170, -126), (170, -126)), 9, 50, 5); fangs(p, q((162, 6), (-162, 6)), 9, 44, 5)
        t = smooth(q((-6, -8), (6, 44), (34, 104), (92, 150), (124, 176) if f else (150, 158)), 70); u = np.linspace(0, 1, len(t)); R = np.interp(u, [0, .6, 1], [38, 36, 25])                                 # язык
        [p.dot(*v, k + 8, INK) for v, k in zip(t, R)]; [p.dot(*v, k, TONG) for v, k in zip(t, R)]; p.line([tuple(v) for v in t[4:-8]], (206, 52, 88), 7)
        if not f: s.coin(p, *s.prey, 52)


# ── 4. удильщик: темно, все плывут на его фонарик ───────────────────────
class Angler:
    n = 6430; COL, DK, HI = (54, 104, 158), (26, 58, 104), (134, 200, 240)
    def __init__(s, full):
        s.full = full; s.prey = (738, 520); s.r = loc((CX - 38, CY + 74) if full else (CX - 122, CY + 90), 0 if full else -6, .96 if full else 1.05); s.lamp = s.r(262, -208)
        s.q = loop([s.r(a, b) for a, b in ((-204, -6), (-164, -92), (-84, -152), (26, -166), (118, -134), (176, -78), (110, -40), (34, -4), (-26, 30), (44, 56), (126, 62), (206, 40), (206, 96), (134, 162), (20, 186), (-90, 158), (-166, 88))], 340); s.stem = smooth([s.r(56, -158), s.r(84, -262), s.r(168, -322), s.r(244, -296), s.r(262, -232)], 80)
    def floor(s, q): from scipy.spatial import cKDTree; m = np.array([s.r(a, b) for a, b in ((176, -78), (110, -40), (34, -4), (44, 56), (126, 62), (206, 40), (214, -20))]); return np.minimum.reduce([away(q, s.q) - 14, away(q, m) - 12, cKDTree(s.stem).query(q)[0] - 16, np.hypot(*(q - np.array(s.lamp)).T) - 45] + [np.hypot(*(q - np.array(s.r(a, b))).T) - 44 for a, b in ((-262, -52), (-246, 0), (-262, 52))])
    def light(s, q): return np.clip(1.22 - np.hypot(*(q - np.array(s.lamp)).T) / 470, .13, 1.0)
    def draw(s, p):
        r, f = s.r, s.full; q = lambda *L: [r(a, b) for a, b in L]
        if not f:                                                              # мягкий свет лампы на чёрном
            y, x = np.mgrid[0:H, 0:HW]; g = np.clip(1 - np.hypot(x - s.lamp[0], y - s.lamp[1]) / 250, 0, 1) ** 2; g *= np.hypot(x - CX, y - CY) < RC - 3; a = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize(p.im.size, Image.BICUBIC), np.float32)[..., None] / 255; b = np.asarray(p.im.convert("RGB"), np.float32) + a * np.array([112, 96, 40.0]); p.im.paste(Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))); p.d = ImageDraw.Draw(p.im); p.ring()
        p.poly(q((-190, 0), (-250, -62), (-306, -92), (-282, 0), (-306, 92), (-250, 62)), (36, 76, 124), s.DK, (0, -10), w=8); [p.line(q((-214, 9 * k), (-280, 26 * k)), s.DK, 5) for k in (-2, 0, 2)]                                   # хвост
        for a, b in ((-128, -128), (-70, -160), (-10, -170)): p.poly(q((a - 22, b + 14), (a - 16, b - 42), (a + 24, b + 2)), (36, 76, 124), w=7)
        p.poly(q((176, -78), (110, -40), (34, -4), (-26, 30), (44, 56), (126, 62), (206, 40), (218, -14)), (122, 12, 44), w=0); p.poly([tuple(v) for v in loop(q((4, 34), (60, 24), (124, 34), (150, 50), (90, 60), (30, 54)))], TONG, w=4)
        p.poly([tuple(v) for v in s.q], s.COL, s.DK, (-13, -17), w=9); p.line([tuple(v) for v in smooth(q((-158, -62), (-88, -120), (4, -140)))], s.HI, 11)
        for a, b, k in ((-120, 40, 13), (-84, 96, 9), (-138, -8, 8), (-40, 128, 11), (-60, -40, 7)): p.dot(*r(a, b), k, s.DK)
        fangs(p, q((206, 50), (126, 68), (52, 62)), 5, [100, 82, 70, 54, 38], 5, r(150, -190)); fangs(p, q((52, -14), (110, -44), (172, -78)), 5, [34, 50, 64, 78, 92], 5, r(150, 210))
        p.poly(q((-70, 50), (-14, 74), (-40, 104), (-96, 116), (-92, 84)), (36, 76, 124), s.DK, (0, -8), w=7)                                                 # плавник
        p.line([tuple(v) for v in s.stem], INK, 25); p.line([tuple(v) for v in s.stem], s.COL, 12); e = r(66, -92); p.eye(*e, 40 if f else 36, (0, 0) if f else look(e, s.prey), 0 if f else .40, -1, s.DK, f)
        x, y = s.lamp; p.dot(x, y, 34, INK); p.dot(x, y, 27, (255, 214, 70)); p.dot(x, y, 20, (255, 244, 170)); p.dot(x - 4, y - 5, 10, (255, 255, 255))


# ── 5. тирекс в беличьем колесе ─────────────────────────────────────────
class Rex:
    n = 9430; COL, DK, HI = (244, 96, 52), (172, 48, 36), (255, 178, 122); BEL = (255, 218, 144)
    def __init__(s, full):
        s.full = full; s.prey = (742, 384); s.r = loc((CX - 62, CY + 116) if full else (CX - 88, CY + 236), 0, .96 if full else 1.0)
        s.b = loop([s.r(a, b) for a, b in ((-318, -92), (-214, -84), (-110, -84), (-20, -106), (70, -146), (122, -214), (178, -262), (232, -226), (226, -150), (192, -70), (134, 6), (46, 48), (-46, 46), (-128, 4), (-216, -46))], 300); s.h = s.r(176, -236)
    def leg(s, p, L, z, back):
        r = s.r; c, d = (s.DK, (134, 34, 32)) if back else (s.COL, s.DK); L = [r(*v) for v in L]; X = smooth(L[:4], 60); R = np.interp(np.linspace(0, 1, len(X)), [0, .34, .68, 1], [62, 34, 20, 19]) * z                     # бедро → колено вперёд → пятка назад → стопа
        [p.dot(*v, k + 8, INK) for v, k in zip(X, R)]; f = L[3]; T = [(f[0] + a, f[1] + b) for a, b in ((8, 4), (34, 6), (58, 6))]; [p.dot(*t, 19 - 2 * i + 8, INK) for i, t in enumerate(T)]; [p.dot(*v, k, c) for v, k in zip(X, R)]; [p.dot(*t, 19 - 2 * i, c) for i, t in enumerate(T)]; [p.line([(t[0] - 13, t[1] - 13), (t[0] - 15, t[1] + 4)], d, 4) for t in T[1:]]
    def floor(s, q): hd = np.array([s.r(a, b) for a, b in ((150, -240), (140, -330), (190, -372), (290, -366), (400, -352), (416, -296), (404, -190), (300, -160), (200, -190))]); return np.minimum.reduce([away(q, s.b) - 14, away(q, hd) - 12] + [np.hypot(*(q - np.array(s.r(a, b))).T) - k * .96 for a, b, k in ((-30, 60, 74), (20, 104, 54), (-50, 140, 46), (-88, 166, 40), (-46, 178, 44), (78, 70, 56), (110, 96, 46), (84, 144, 40), (120, 178, 48), (166, 182, 34), (238, -84, 34))])
    def draw(s, p):
        r, f = s.r, s.full; q = lambda *L: [r(a, b) for a, b in L]
        for t in np.arange(0, 360, 7.5): p.line([P(t, RC - 4), P(t, RC - 23)], (150, 156, 176), 5)                                            # перекладины колеса
        if not f:
            for R, a, b in ((RC - 58, 172, 206), (RC - 58, 214, 240), (RC - 92, 182, 212)): p.d.arc(((CX - R) * K, (CY - R) * K, (CX + R) * K, (CY + R) * K), a, b, fill=(112, 116, 136), width=int(6 * K))
        s.leg(p, ((-34, 2), (22, 102), (-74, 136), (-60, 180)), .94, True)
        p.poly([tuple(v) for v in s.b], s.COL, s.DK, (-13, -17), w=9)
        for a, b, k in ((-262, -80, 15), (-206, -76, 20), (-146, -76, 25), (-84, -84, 29), (-20, -100, 31), (42, -126, 31), (92, -168, 28)): p.d.polygon(p.xy(q((a - k * .7, b - 5), (a + k * .7, b - (5 if a < 0 else 24)), (a + k * .15, b + k * 1.5))), fill=s.DK)                     # полосы
        e = loop(q((214, -150), (176, -66), (122, -2), (44, 32), (-34, 30), (52, 4), (116, -44), (164, -110)), 120); p.d.polygon(p.xy([tuple(v) for v in e]), fill=s.BEL)
        s.leg(p, ((14, 4), (106, 74), (58, 140), (112, 180)), 1.0, False)
        for dx in (0, 1): X = smooth(q((176 - 22 * dx, -84 + 10 * dx), (212 - 22 * dx, -52 + 10 * dx), (240 - 22 * dx, -76 + 10 * dx)), 30); p.line([tuple(v) for v in X], INK, 34); p.line([tuple(v) for v in X], s.DK if dx == 0 else s.COL, 19); [(p.line(q((240 - 22 * dx, -76 + 10 * dx), v), INK, 23), p.line(q((240 - 22 * dx, -76 + 10 * dx), v), s.DK if dx == 0 else s.COL, 10)) for v in ((262 - 22 * dx, -88 + 10 * dx), (262 - 22 * dx, -66 + 10 * dx))]                    # короткие лапки, пальцы круглые
        h = loc(s.h, -12 if not f else -4, 1.06 * (.96 if f else 1)); g = lambda *L: [h(a, b) for a, b in L]; j = loc(h(0, 0), (-12 if not f else -4) + (27 if not f else 24), 1.06 * (.96 if f else 1)); jj = lambda *L: [j(a, b) for a, b in L]              # голова и отвисшая челюсть
        p.poly(g((10, -6), (150, -22), (206, -18)) + jj((186, 12), (100, 14), (10, 10)), (122, 12, 44), w=0); p.poly([tuple(v) for v in loop(jj((26, 6), (90, -10), (150, 2), (150, 18), (90, 18), (30, 18)))], TONG, w=4)
        p.poly([tuple(v) for v in loop(jj((-54, -26), (-6, 6), (70, 14), (150, 12), (196, 6), (204, 32), (160, 54), (70, 60), (-10, 46), (-52, 18)))], s.COL, s.DK, (-6, -11), w=8)
        fangs(p, jj((192, 10), (120, 14), (46, 12)), 6, [36, 32, 32, 28, 25, 20], 4)
        p.poly([tuple(v) for v in loop(g((-62, -8), (-66, -66), (-26, -112), (38, -118), (84, -94), (150, -92), (206, -74), (222, -40), (204, -14), (140, -10), (70, -8), (6, 2)))], s.COL, s.DK, (-8, -13), w=9)
        fangs(p, g((30, -4), (110, -10), (204, -16)), 7, [22, 28, 34, 38, 40, 42, 40], 4); p.line([tuple(v) for v in smooth(g((-42, -78), (-10, -100), (32, -104)))], s.HI, 8); p.dot(*h(196, -58), 7, INK)
        e = h(34, -66); p.eye(*e, 34 if f else 31, (0, 0) if f else look(e, s.prey), 0 if f else .40, -1, s.DK, f)


# ── 6. чёрная дыра: шары летают по орбитам ──────────────────────────────
class Hole:
    n = 8640; R = 134; radial = True
    def __init__(s, full): s.full = full; s.prey = P(-38, 322)
    def floor(s, q): return np.hypot(*(q - np.array(C0)).T) - s.R * 1.62 - 6
    def draw(s, p):
        R, f = s.R, s.full
        if not f:                                                              # след по орбите
            for i, u in enumerate(np.linspace(0, 1, 34)[3:]): c = (1 - u) ** 1.3; p.dot(*P(-38 - 172 * u, 322 + 74 * u), 3 + 15 * c, tuple(int(v * (.16 + .84 * c)) for v in (255, 132, 40)))
        for k in range(9):                                                     # закрученные языки света
            t0 = 40 * k + 8; T = np.linspace(0, 1, 26); a = [P(t0 + 88 * u, R - 6 + (R * .60) * u ** 1.15) for u in T]; b = [P(t0 + 30 + 62 * u, R - 6 + (R * .56) * u ** 1.6) for u in T]; p.poly(a + b[::-1], ((255, 150, 40), (255, 82, 112), (178, 78, 255))[k % 3], None, w=5)
        p.disk(CX, CY, R + 5, (255, 214, 96), w=6); p.disk(CX, CY, R - 5, (30, 12, 58), (14, 4, 30), (-14, -16), w=0); lk = (0, 0) if f else look((CX, CY - 40), s.prey)
        for sd in (-1, 1): p.eye(CX + sd * 48, CY - 46, 38 if f else 35, lk, 0 if f else .40, sd, (78, 34, 140), f)
        m = loop([(CX + a, CY + b) for a, b in (((-84, 40), (-50, 14), (0, 8), (50, 14), (84, 40), (56, 88), (0, 102), (-56, 88)))]); p.poly([tuple(v) for v in m], (122, 12, 44), w=6); p.poly([tuple(v) for v in loop([(CX + a, CY + b) for a, b in ((-40, 50), (0, 34), (40, 50), (28, 72), (0, 78), (-28, 72))])], (10, 0, 14), w=0); fangs(p, np.vstack([m, m[:1]]), 18, 27, 4, (CX, CY + 54))


CAST = {1: Worm, 2: Ears, 3: Chest, 4: Angler, 5: Rex, 6: Hole}
NAME = {1: "ЧЕРВЬ: ползёт под шарами — где вынырнет?", 2: "СЛЕПОЙ: не видит, кусает того, кто шумит", 3: "СУНДУК: съел 1 монету → выплюнул 2", 4: "УДИЛЬЩИК: темно, все плывут на фонарик", 5: "ТИРЕКС В КОЛЕСЕ: бежит и крутит шары", 6: "ЧЁРНАЯ ДЫРА: шары летают вокруг пасти"}


def half(C, full):
    s = C(full); p = Pen(); p.ring()
    if full:
        q, r = heap(s.n, s.floor); assert len(q) == s.n; y = np.hypot(*(q - np.array(C0)).T) if getattr(s, "radial", False) else q[:, 1]; t = (y - y.min()) / np.ptp(y); beads(p.im, q, r, .13 + .87 * t if getattr(s, "radial", False) else t, s.light(q) if hasattr(s, "light") else None, hasattr(s, "word")); p.d = ImageDraw.Draw(p.im)
    s.draw(p); a = p.out()
    if not full and not hasattr(s, "word"): splat(a, np.array([s.prey[0]], float), np.array([s.prey[1]], float), np.array([46.0]), hue_rgb([.055]))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def cover(k):
    C = CAST[k]; w = getattr(C, "word", "BALL"); im = Image.new("RGB", (W, H), (255, 255, 255)); im.paste(half(C, 0), (0, 0)); im.paste(half(C, 1), (W - HW, 0)); fat(im, C0[0], 32, "1 " + w, 150, (255, 255, 255)); fat(im, W - C0[0], 34, f"{C.n:,} {w}S", 128, (255, 219, 74)); return im


def sheet(ks):
    """Лист выбора: номер, картинка-обложка и одна строка правила по-русски."""
    w, h, g, b = 594, 334, 12, 42; n = (len(ks) + 1) // 2; S = Image.new("RGB", (2 * w + g, n * (h + b) + (n - 1) * g), (34, 35, 44)); d = ImageDraw.Draw(S); F = ImageFont.truetype(str(FAT), 46); T = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 23)
    for i, k in enumerate(ks):
        x, y = i % 2 * (w + g), i // 2 * (h + b + g); S.paste(Image.open(OUT / f"new_{k}.jpg").convert("RGB").resize((w, h), Image.LANCZOS), (x, y)); d.ellipse((x + 8, y + h - 62, x + 62, y + h - 8), fill=(255, 219, 74), outline=(0, 0, 0), width=3); d.text((x + 35, y + h - 33), str(k), font=F, fill=(0, 0, 0), anchor="mm"); d.text((x + w / 2, y + h + b / 2), NAME[k], font=T, fill=(255, 255, 255), anchor="mm")
    S.save(OUT / "sheet_v2.jpg", quality=82); print(OUT / "sheet_v2.jpg", S.size)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    OUT.mkdir(parents=True, exist_ok=True); ks = [int(a) for a in sys.argv[1:]] or list(CAST)
    with ProcessPoolExecutor(3) as x:
        for k, im in zip(ks, x.map(cover, ks)): im.save(OUT / f"new_{k}.jpg", quality=93)
    sheet([k for k in CAST if (OUT / f"new_{k}.jpg").exists()])
