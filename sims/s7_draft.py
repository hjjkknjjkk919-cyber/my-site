"""Черновики механик s2d07 линиями: два листа с номерами (слова пользователя 27.12.2026: «меня нужно закидывать примерными чертежами линиями»).
Белые линии на чёрном, один цвет для главного предмета. Зачёркнутые номера заменяются запасными 26–30.   python3 s7_draft.py → out/s2d07/plan_1.jpg, plan_2.jpg"""
import json, math, sys
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont
from s3_base import HERE

OUT = HERE / "out" / "s2d07"; S = 2; TW, TH = 400, 306; W, G, A, D, Y = (245, 245, 245), (132, 136, 150), (255, 122, 48), (66, 70, 84), (255, 219, 71)
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; ANT = str(HERE / "fonts" / "Anton-Regular.ttf")
pi = math.pi


def smooth(q, n=24):
    q = np.array([2 * np.array(q[0], float) - q[1], *q, 2 * np.array(q[-1], float) - q[-2]], float); o = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]): t = np.linspace(0, 1, n)[:-1, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + [q[-2:-1]])


def arc(x, y, r, a, b, n=60, ry=None): t = np.linspace(a, b, n); return np.stack([x + r * np.cos(t), y + (ry or r) * np.sin(t)], 1)


class Pen:
    """Перо в координатах клетки: x 0…400, рисунок между y 48 и 258."""
    def __init__(s, im, k): s.im, s.d = im, ImageDraw.Draw(im); s.o = np.array([k % 3 * TW, k // 3 * TH], float)
    def q(s, p): return [tuple(v) for v in ((np.asarray(p, float) + s.o) * S)]
    def L(s, p, c=W, w=2.2): s.d.line(s.q(p), fill=c, width=max(1, round(w * S)), joint="curve")
    def M(s, p, c=W, w=2.2): s.L(smooth(p), c, w)
    def P(s, p, c=W, w=2.2, f=None):
        if f: s.d.polygon(s.q(p), fill=f)
        s.L(np.vstack([p, p[:1], p[1:2]]) if isinstance(p, np.ndarray) else list(p) + [p[0], p[1]], c, w)
    def C(s, x, y, r, c=W, w=2.2, f=None, ry=None): (a, b) = s.q([(x, y)])[0]; ry = ry or r; s.d.ellipse([a - r * S, b - ry * S, a + r * S, b + ry * S], fill=f, outline=c, width=max(1, round(w * S)))
    def T(s, x, y, t, z=17, c=W, a="mm", f=BOLD): s.d.text(s.q([(x, y)])[0], t, font=ImageFont.truetype(f, z * S), fill=c, anchor=a)
    def R(s, a, b, c=A, w=2.8, h=9):
        a, b = np.array(a, float), np.array(b, float); s.L([a, b], c, w); s.H(b, b - a, c, h)
    def H(s, b, v, c=A, h=9): v = np.array(v, float); v /= np.hypot(*v); n = np.array([-v[1], v[0]]); b = np.array(b, float) + v * 2; s.d.polygon(s.q([b, b - v * h * 1.5 + n * h * .7, b - v * h * 1.5 - n * h * .7]), fill=c)
    def bend(s, p, c=A, w=2.8, h=9): p = smooth(p); s.L(p, c, w); s.H(p[-1], p[-1] - p[-4], c, h)


def states():
    """Контуры штатов (us-atlas, данные Бюро переписи США — общественное достояние)."""
    j = json.load(open(HERE / "models" / "us_states.json")); return {k: [np.array(v, float) for v in q] for k, q in j.items()}


def fish(p, x, y, u, c=W, w=2.0, f=(0, 0, 0), mouth=.35, eye=True):
    """Простая рыба мордой вправо, длина u."""
    b = np.vstack([arc(x, y, u * .36, mouth, 2 * pi - mouth, 40, u * .22)]); m = (x + u * .16, y); s_ = np.vstack([b, [m]]); p.P(s_, c, w, f); t = x - u * .34; p.P([(t, y), (t - u * .18, y - u * .17), (t - u * .12, y), (t - u * .18, y + u * .17)], c, w, f)
    if eye: p.C(x + u * .16, y - u * .09, max(1.2, u * .03), c, 1.2, c)


def pic2(p):
    x = 118; Y0 = 248; p.L([(40, Y0), (360, Y0)]); y = Y0
    for r in (34, 21, 13, 8): p.C(x, y - r, r); y -= 2 * r
    p.C(x, y - 24, 5, A, 2, A); p.R((x, y - 32), (x, 54)); [p.C(a, b, 1.4, W, 1, W) for a, b in ((60, 62), (170, 74), (330, 60), (300, 92), (230, 58), (365, 110))]
    for k, t in enumerate(("1 м", "9 м", "49 м", "225 м", "космос!")): yy = 226 - k * 38; p.L([(206, yy), (222, yy)], G, 2); p.T(232, yy, t, 17, A if k == 4 else W, "lm")
    p.L([(206, 232), (206, 62)], G, 2)


def pic3(p):
    Q = states(); al = np.vstack([v for q in Q.values() for v in q]); lo, hi = al.min(0), al.max(0); k = min(336 / (hi - lo)[0], 196 / (hi - lo)[1]); t = lambda v: (v - (lo + hi) / 2) * k + (200, 154)
    for n, q in Q.items(): [p.P(t(v), D if n != "Texas" else A, 1.2) for v in q]
    c = t(np.vstack(Q["Texas"])).mean(0); [p.P((t(v) - c) * 1.9 + c, A, 2.6, (54, 24, 8)) for v in Q["Texas"]]; p.T(c[0] + 8, c[1] + 6, "TX", 22, W); p.R((c[0] + 40, c[1] - 34), (c[0] + 82, c[1] - 58)); p.R((c[0] - 44, c[1] - 24), (c[0] - 86, c[1] - 44))


def pic4(p):
    x, y, r = 200, 154, 100; p.C(x, y, r, W, 2.6); t = np.linspace(0, 1, 90)
    for a, k, c in ((.5, 1, A), (2.4, -1, W), (4.3, 1, G), (5.5, -1, A)):
        for j in range(5): s_ = t * (46 + j * 7); b = a + k * t * (3.2 - j * .22); q = np.stack([x + (r - s_) * np.cos(b) * .97, y + (r - s_) * np.sin(b) * .97], 1); p.L(q[: 88 - j * 9], c, 1.8)
    p.C(x + 8, y + 6, 13, W, 2.4, A); p.R((x + 24, y - 4), (x + 74, y - 44), W)


def pic5(p):
    n = 17
    for i in range(n):
        for j in range(i + 1): p.C(196 + i * 10.2, 153 + (j - i / 2) * 11.4, 3.6, W, 1.6)
    p.C(76, 153, 26, A, 3); [p.C(76 + a, 153 + b, 2.6, A, 1, A) for a, b in ((-4, -10), (6, -8), (2, 0))]; p.R((108, 153), (170, 153)); [p.L([(12, 153 + d), (42, 153 + d)], G, 2) for d in (-12, 0, 12)]


def pic6(p):
    p.M([(18, 214), (110, 206), (230, 212), (384, 200)], G, 6); q = smooth([(106, 178), (118, 132), (164, 104), (216, 106), (246, 122), (262, 104), (292, 112), (304, 134), (284, 150), (258, 158), (236, 184), (190, 194), (140, 190), (106, 178)]); p.P(q, W, 2.6, (0, 0, 0)); p.C(276, 126, 11, W, 2.4); p.C(279, 126, 3.5, W, 1, W)
    p.M([(107, 176), (84, 160), (62, 168), (58, 192), (74, 206), (92, 198), (92, 184), (80, 182)], W, 2.6); [p.L([(a, 190), (a - 8, 206), (a + 6, 206)], W, 2.6) for a in (148, 222)]; p.L([(303, 134), (352, 92)], A, 3); p.C(355, 88, 6, A, 2, A); [p.L([(355, 84), (355 + d, 72)], W, 1.6) for d in (-8, 8)]
    for a, b, r in ((140, 160, 12), (170, 134, 15), (204, 160, 14), (226, 136, 9), (176, 172, 8), (150, 128, 7)): p.C(a, b, r, A, 2); p.C(a, b, r * .45, A, 2)


def pic7(p):
    x, y = 200, 154; p.C(x, y, 101, G, 2); p.C(x, y, 69, G, 2)
    for k in range(26):
        a = k * 2 * pi / 34 + (0 if k > 9 else -.028 * (9 - k)); a = -1.9 + a * (1.0 if k > 9 else .78); c = np.array([math.cos(a), math.sin(a)]); n = np.array([-c[1], c[0]]); m = np.array([x, y]) + c * 85; hot = k < 10; u, v = n * 6.6, c * 5; p.P([m - u - v, m + u - v, m + u + v, m - u + v], A if hot else W, 2, (80, 30, 8) if hot else None)
    p.bend(arc(x, y, 48, 2.6, 5.4)[::12], W, 2.4); p.T(x, y + 14, "СТОП?", 16, A)


def pic8(p):
    x, y, r = 200, 146, 88; t = arc(x, y, r, 0, 2 * pi, 60)
    for k in range(0, 60, 2): p.L(t[k:k + 2], D, 2)
    a = 2.45; c = np.array([x + r * math.cos(a), y + r * math.sin(a)]); u = np.array([-math.sin(a), math.cos(a)]); v = np.array([math.cos(a), math.sin(a)]); m = lambda q: [c + u * i * -1 + v * j for i, j in q]
    p.L([(x, y), c], W, 3); p.L([(x, y), (x - 50, 256)], G, 3); p.L([(x, y), (x + 50, 256)], G, 3); p.C(x, y, 6, W, 2, W); h = m(np.vstack([smooth([(-62, -24), (-46, 2), (-20, 15), (20, 15), (46, 2), (62, -24)]), [(40, -10), (-40, -10)]])); p.P(np.array(h), W, 2.6, (40, 18, 6))
    for k in range(-2, 3): q = m([(k * 15, -17)])[0]; p.C(*q, 6.5, A, 2, A)
    p.bend(arc(x, y, r + 15, 2.0, 1.0)[::14], A); p.T(x, 62 if False else 74, "ДО ВЕРХА?", 15, G)


@njit(cache=True)
def topple(g):
    n = len(g); more = True
    while more:
        more = False
        for i in range(1, n - 1):
            for j in range(1, n - 1):
                if g[i, j] >= 4: k = g[i, j] >> 2; g[i, j] &= 3; g[i - 1, j] += k; g[i + 1, j] += k; g[i, j - 1] += k; g[i, j + 1] += k; more = True
    return g


def pic9(p):
    g = np.zeros((141, 141), np.int64); g[70, 70] = 22000; g = topple(g); c = np.array([(0, 0, 0), (92, 96, 112), (255, 122, 48), (245, 245, 245)], np.uint8)[g]; im = Image.fromarray(c).resize((141 * 3, 141 * 3), 0); a, b = p.q([(200, 153)])[0]; p.im.paste(im, (int(a) - im.width // 2, int(b) - im.height // 2)); p.L([(200, 52), (200, 62)], A, 2.4)


def shark(p, x, y, u, c=A, w=2.6):
    P_ = np.array([(-1, 0), (-1.22, -.34), (-.86, -.10), (-.3, -.22), (-.08, -.52), (.10, -.24), (.6, -.17), (1, .0), (.72, .10), (.60, .06), (.46, .15), (.16, .20), (.02, .46), (-.12, .19), (-.7, .10), (-1.18, .22)]) * u + (x, y); p.P(P_, c, w, (44, 20, 8)); p.C(x + .66 * u, y - .05 * u, 2.4, W, 1, W)


def pic10(p):
    rg = np.random.default_rng(4); n = 0
    while n < 210:
        q = rg.uniform((14, 54), (386, 254)); d = (q - (196, 154)) / (118, 62); h = np.hypot(*d)
        if h < 1 or h > 1.95: continue
        t = np.array([-d[1] * 118, d[0] * 62]); t /= np.hypot(*t); m = np.array([-t[1], t[0]]); p.L([q - t * 6, q + t * 3, q + t * 6 + m * 2.4, q + t * 6 - m * 2.4, q + t * 3], W if n % 5 else G, 1.5); n += 1
    shark(p, 196, 156, 74)


def pic11(p):
    p.C(316, 100, 40, W, 2.4); [p.C(316 + a, 100 + b, r, G, 1.8) for a, b, r in ((-12, -10, 8), (13, 6, 10), (-8, 17, 5), (16, -18, 4))]
    for k in range(12): y = 246 - k * 6 - k * k * .55; p.L([(56 + k * 4.4, y), (150 - k * 1.6, y)], A if k > 9 else W, 2.4);
    for k in range(11): y0, y1 = [246 - j * 6 - j * j * .55 for j in (k, k + 1)]; x = 150 - k * 1.6 if k % 2 else 56 + k * 4.4; p.M([(x, y0), (x + (5 if k % 2 else -5), (y0 + y1) / 2), (x, y1)], W, 2)
    p.bend([(134, 116), (180, 80), (240, 72), (268, 84)]); p.T(262, 184, "×2 ×2 ×2 …", 19, W); p.T(262, 212, "42 раза", 19, A)


def bar(p, c, a, u=17, h=6):
    e = np.array([math.cos(a), math.sin(a)]); n = np.array([-e[1], e[0]]); c = np.array(c, float); p.P([c, c + e * u, c + e * u + n * h, c + n * h][:0] or [c - n * h, c + e * u - n * h, c + e * u + n * h, c + n * h], A, 1.8, (90, 34, 10)); p.P([c - n * h, c - e * u - n * h, c - e * u + n * h, c + n * h], W, 1.8)


def pic12(p):
    rg = np.random.default_rng(3); [bar(p, (40 + (k % 3) * 42 + rg.uniform(-5, 5), 76 + k // 3 * 38 + rg.uniform(-6, 6)), rg.uniform(0, 2 * pi), 14, 5) for k in range(15)]; p.R((160, 154), (204, 154), W)
    for k in range(12): a = k * 2 * pi / 12; bar(p, (298 + 72 * math.cos(a), 154 + 72 * math.sin(a)), a + pi / 2, 16, 5.5)


def pic13(p):
    p.M([(14, 60), (70, 66), (120, 60), (166, 74), (182, 128), (192, 142), (202, 128), (218, 74), (262, 62), (330, 66), (388, 58)], W, 2.6); p.M([(14, 254), (90, 248), (150, 250), (176, 226), (190, 192), (196, 188), (204, 194), (218, 228), (250, 248), (320, 246), (388, 254)], W, 2.6)
    p.P(np.vstack([arc(192, 160, 5, 0, pi), [(192, 146)]]), A, 2, A); [p.M([(166 + k * 3, 80 + k * 14), (192, 84 + k * 14), (216 - k * 3, 80 + k * 14)], D, 1.6) for k in range(3)]; [p.M([(a, 62), (a + 5, b), (a + 10, 62)], W, 2.2) for a, b in ((70, 104), (112, 88), (276, 112), (320, 92))]; p.T(262, 168, "1 см =", 17, G, "lm"); p.T(262, 190, "100 лет", 17, G, "lm")


def pic14(p):
    x, y, r = 200, 154, 100; p.C(x, y, r, W, 2.6); rg = np.random.default_rng(9); q = lambda a: (x + r * math.cos(a), y + r * math.sin(a))
    for c, a0 in ((A, .4), (W, 3.3)):
        a = a0
        for k in range(8): b = a + rg.uniform(1.9, 3.1); p.L([q(a), q(b)], c, 1.7); a = b
    p.C(x - 40, y + 26, 12, W, 2.4, (0, 0, 0)); p.C(x + 38, y - 18, 12, A, 2.4, A); p.T(x + 122, y - 70, "нитку", 15, G, "lm"); p.T(x + 122, y - 52, "порвали", 15, G, "lm"); p.T(x + 122, y - 34, "= вылет", 15, A, "lm")


def car(p, x, y, u, c=W, w=2.4, a=0.0, f=(0, 0, 0)):
    k = lambda q: [(x + (i * math.cos(a) - j * math.sin(a)) * u, y + (i * math.sin(a) + j * math.cos(a)) * u) for i, j in q]; p.P(k([(-1, 0), (-1, -.36), (-.55, -.42), (-.3, -.8), (.32, -.8), (.55, -.42), (1, -.3), (1, 0)]), c, w, f); [p.C(*k([(i, 0)])[0], u * .22, c, w, (0, 0, 0)) for i in (-.55, .55)]


def pic15(p):
    p.M([(48, 70), (70, 130), (120, 206), (180, 240), (232, 246)], W, 3); p.C(256, 186, 60, W, 3); p.L([(232, 246), (384, 246)], W, 3); car(p, 62, 84, 15, A, 2.2, 1.05); [(p.L([(14, yy), (34, yy)], G, 2)) for yy in (70, 98, 126)]; p.L([(200, 126), (376, 126)], D, 1.6); p.L([(376, 126), (376, 246)], D, 1.6); p.T(360, 186, "2R", 16, G); p.bend(arc(256, 186, 42, 1.3, -1.2)[::14], A, 2.4); p.T(120, 66, "с какой", 15, G, "lm"); p.T(120, 84, "высоты?", 15, G, "lm")


def pic16(p):
    rg = np.random.default_rng(11); x, y, r = 200, 154, 101; Q = []; n = 26
    for k in range(n):
        c = np.array([x, y]) + rg.normal(0, 20, 2); rr = 27.0
        Q = [(c + (q - c) * np.sqrt(1 + rr ** 2 / np.maximum(1e-6, ((q - c) ** 2).sum(1)))[:, None], h) for q, h in Q]; Q.append((arc(*c, rr, 0, 2 * pi, 200), k))
    sh = np.concatenate([np.hypot(*(q - (x, y)).T) for q, h in Q]).max(); Q = [((q - (x, y)) * r / sh * 1.28 + (x, y), h) for q, h in Q]; lay = Image.new("RGB", (TW * S, TH * S)); d = ImageDraw.Draw(lay)
    for q, h in Q: v = [tuple(t) for t in q * S]; d.polygon(v, fill=[(0, 0, 0), (64, 28, 10), (34, 36, 44)][h % 3]); d.line(v + v[:2], fill=[W, A, G][h % 3], width=3)
    m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=255); p.im.paste(lay, tuple(int(v) for v in p.o * S), m); p.C(x, y, r, W, 2.6)


def pic17(p):
    p.L([(52, 84), (352, 98)], W, 3); p.L([(52, 88 + 6), (352, 134)], W, 3)
    for k, r in enumerate((4, 7, 10, 13)): X = 106 + k * 72; p.C(X, 176, r, A, 2.2, A if k % 2 else None); p.R((X, 118 + k * 8), (X, 150), G, 2, 6)
    for k in range(5): p.L([(70 + k * 72, 200), (70 + k * 72, 248)], W, 2.2)
    p.L([(70, 248), (358, 248)], W, 2.2); [p.C(106 + k * 72 + (j % 3 - 1) * r * 2.05, 246 - r - (j // 3) * r * 1.9, r, W, 1.6) for k, r in enumerate((4, 7, 9, 11)) for j in range(6 if k < 2 else 3)]; [p.C(36 + k * 16, 68, r, A if k == 1 else W, 2) for k, r in enumerate((6, 9, 5))]


def pic18(p):
    x = 200; y = 224; [(p.C(x + d, y - 34, 40, A, 3, (0, 0, 0)), p.C(x + d, y - 34, 16, W, 2.4), [p.L([(x + d + 33 * math.cos(a), y - 34 + 33 * math.sin(a)), (x + d + 43 * math.cos(a), y - 34 + 43 * math.sin(a))], A, 4) for a in np.arange(0, 6.2, .52)]) for d in (-62, 62)]
    p.P([(x - 98, 138), (x - 98, 112), (x - 34, 106), (x - 18, 76), (x + 40, 76), (x + 56, 106), (x + 100, 112), (x + 100, 138)], W, 2.8, (0, 0, 0)); p.L([(x - 10, 104), (x - 2, 84), (x + 32, 84), (x + 42, 104), (x - 10, 104)], W, 2)
    for k, (a, b) in enumerate(((x - 122, 10), (x - 36, 8), (x + 44, 8), (x + 134, 14))): p.P([(a - 32, 252), (a - 30, 252 - b), (a - 10, 252 - b - 6), (a + 14, 252 - b - 3), (a + 31, 252 - b), (a + 32, 252)], W, 2, (0, 0, 0))
    p.L([(16, 252), (384, 252)], G, 2.4); p.bend([(x + 122, 176), (x + 150, 150), (x + 146, 112)]); p.T(x + 152, 92, "больше!", 14, A)


def pic19(p):
    x, y = 148, 154; p.C(x, y, 50, W, 2.8); [p.M([(x - 46, y + d), (x, y + d + 7), (x + 46, y + d)], G, 1.8) for d in (-18, 0, 18)]; t = arc(x, y, 104, 0, 2 * pi, 80, 98)
    for k in range(0, 80, 2): p.L(t[k:k + 2], A, 1.8)
    rg = np.random.default_rng(2); p.P(np.array([(x + 78 + 26 * math.cos(a) * (1.28 if abs(math.sin(a)) < .4 else 1), y - 6 + 19 * math.sin(a)) for a in np.linspace(0, 2 * pi, 24)[:-1]]), W, 2.4, (0, 0, 0)); [p.L([(x + 60 + k * 14, y - 20 + k * 5), (x + 72 + k * 9, y + 10 - k * 3)], W, 1.8) for k in range(3)]
    for k in range(44): a = rg.uniform(.5, 5.2); b = 82 + rg.normal(0, 5); z = rg.uniform(1.5, 3.6); p.C(x + b * math.cos(a), y + b * math.sin(a), z, W, 1.2, W if k % 3 else None)
    p.R((330, 154), (270, 154)); p.T(322, 128, "2,44 R", 19, A)


def pic20(p):
    p.L([(20, 248), (380, 248)], W, 3); [p.L([(x, 248), (x, 92)], G, 4) for x in (84, 200, 316)]
    for k in range(6): w = 52 - k * 7; p.d.rounded_rectangle([*p.q([(84 - w, 234 - k * 13)])[0], *p.q([(84 + w, 245 - k * 13)])[0]], 9, fill=(0, 0, 0), outline=W, width=5)
    for x, w, y in ((200, 17, 234), (316, 10, 234)): p.d.rounded_rectangle([*p.q([(x - w, y)])[0], *p.q([(x + w, y + 11)])[0]], 9, fill=(0, 0, 0), outline=W, width=5)
    p.d.rounded_rectangle([*p.q([(250 - 13, 62)])[0], *p.q([(250 + 13, 74)])[0]], 9, fill=A, outline=A, width=4); p.bend([(206, 84), (222, 66), (250, 54), (290, 60), (312, 82)], A, 2.4)


def pic21(p):
    x, y, r = 200, 154, 98; p.C(x, y, r, W, 3); [p.L([(x + r * math.cos(a), y + r * math.sin(a)), (x + (r - 9) * math.cos(a), y + (r - 9) * math.sin(a))], W, 2.4) for a in np.arange(0, 6.2, 2 * pi / 16)]
    for k in range(15): a = .2 + k * .21; [p.C(x + (r - 20 - 13 * j) * math.cos(-a + 1.7), y + (r - 20 - 13 * j) * math.sin(-a + 1.7), 6, W if j else A, 1.8, None if j else A) for j in range(2 if k < 9 else 1)]
    for a, b in ((-26, -42), (-44, -18), (-10, -8), (-34, 14)): p.C(x + a, y + b, 6, A, 1.8, A)
    p.bend(arc(x, y, r + 16, .5, -.7)[::14], A); p.T(x - 12, y + 40, "об/мин?", 16, G)


def pic22(p):
    q = np.vstack([smooth([(40, 96), (120, 74), (230, 96), (320, 160), (368, 232)]), smooth([(368, 232), (268, 232), (150, 204), (76, 160), (40, 96)])]); p.P(q, W, 2.8); v = smooth([(40, 96), (150, 134), (270, 184), (368, 232)]); p.L(v, G, 2.2)
    for k in (12, 24, 36, 48): p.L([v[k], v[k] + (28, -26 + k * .2)], D, 1.8); p.L([v[k], v[k] + (-14, 34 - k * .2)], D, 1.8)
    p.C(238, 158, 26, A, 3, (40, 18, 6)); p.C(230, 148, 6, W, 1.6, W); [p.C(a, b, z, W, 2) for a, b, z in ((100, 112, 6), (130, 106, 4), (150, 128, 8), (180, 126, 5), (110, 140, 5), (276, 190, 7), (306, 200, 5), (298, 178, 4), (328, 216, 6), (190, 170, 5))]; p.R((262, 176), (292, 196), A, 2.6)


def outline():
    """Контур нашего удильщика: по нему идут 200 кругов."""
    import cv2
    im = cv2.imread(str(OUT / "s01g_00.00.jpg"))[560:1010, 540:1185]; m = (im.max(2) > 26).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)); c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0].astype(float); return c


def pic23(p):
    c = outline(); z = c[:, 0] + 1j * c[:, 1]; z = z[np.linspace(0, len(z) - 1, 2048).astype(int)]; F = np.fft.fft(z) / len(z); o = sorted(range(-100, 101), key=lambda k: -abs(F[k])); f = lambda t, n=201: sum(F[k] * np.exp(2j * pi * k * t) for k in o[:n]); lo, hi = np.array([z.real.min(), z.imag.min()]), np.array([z.real.max(), z.imag.max()]); s_ = min(300 / (hi - lo)[0], 180 / (hi - lo)[1]); C_ = (lo + hi) / 2
    t1 = .60; q = f(np.linspace(0, t1, 700)); g = lambda v: np.stack([(np.real(v) - C_[0]) * s_ + 200, (np.imag(v) - C_[1]) * s_ + 156], -1); p.L(g(q), A, 2.6); c0 = F[0]
    for k in o[1:14]: r = abs(F[k]) * s_; n = c0 + F[k] * np.exp(2j * pi * k * t1); a = g(c0); b = g(n); p.C(a[0], a[1], r, G, 1.4) if r > 1 else None; p.L([a, b], W, 1.8); c0 = n


def pic24(p):
    x, y = 200, 250; p.L([(x, y), (x, 186)], A, 2.6); T = [((x, 186.0), -pi / 2, 0)]; rg = np.random.default_rng(5)
    for lv, (n, L_, sp) in enumerate(((3, 46, 1.0), (3, 31, 1.1), (3, 21, 1.3))):
        N_ = []
        for (a, b), t, _ in T:
            for k in range(n): u = t + (k - (n - 1) / 2) * sp * .82; c = (a + L_ * math.cos(u), b + L_ * math.sin(u)); p.L([(a, b), c], (A, W, G)[lv], 2.2 - lv * .4); N_.append((c, u, 0))
        [p.C(*c, 2.6 - lv * .4, W, 1, W) for c, _, _ in N_]; T = N_
    p.T(334, 236, "1 → 3 → 9 …", 16, G)


def pic25(p):
    for x, y, u, c in ((44, 150, 26, A), (102, 151, 52, W), (206, 153, 104, W), (386, 156, 236, W)): fish(p, x, y, u, c, 2.4, (40, 18, 6) if c == A else (0, 0, 0), .5)
    p.P([(400, 40), (500, 40), (500, 270), (400, 270)], (0, 0, 0), 1, (0, 0, 0)) if False else None


def pic26(p):
    p.L([(110, 52), (110, 60)], W, 5); q = np.array([(110, 60), (166, 156)]); [p.C(*(q[0] + (q[1] - q[0]) * k / 9), 4, G, 2) for k in range(1, 9)]; p.C(178, 176, 25, A, 3, (54, 24, 8)); p.T(178, 176, "×10", 15, W); p.bend([(60, 176), (92, 208), (138, 214), (150, 208)], A, 2.4)
    for i in range(7):
        for j in range(4): a = 254 + j * 30 + (15 if i % 2 else 0); b = 70 + i * 26; p.P([(a - 13, b - 11), (a + 13, b - 11), (a + 13, b + 11), (a - 13, b + 11)], W, 2)


def pic27(p):
    p.M([(10, 214), (100, 217), (200, 213), (300, 217), (390, 214)], W, 2.4); x = 24.0; h = 78.0; w = 92.0
    for k in range(9): t = np.linspace(0, 1, 30); p.L(np.stack([x + w * t, 212 - 4 * h * t * (1 - t)], 1), A if k < 1 else W, 2.2); x += w; p.C(x, 218, 9 - k * .8, G, 1.6, None, 3.4 - k * .3); h *= .66; w *= .74
    p.C(58, 134, 11, A, 2.4, A, 6); p.T(300, 100, "рекорд 88", 19, A); p.L([(10, 240), (390, 240)], D, 1.6)


def pic28(p):
    rg = np.random.default_rng(1)
    for x, y, k, c, tl in ((128, 132, 1, W, .55), (276, 176, -1, A, .7)):
        p.C(x, y, 6, c, 2, c)
        for a in (0, pi): t = np.linspace(.3, 4.4, 70); r = 13 * t ** 1.18; q = np.stack([x + r * np.cos(k * t + a), y + r * np.sin(k * t + a) * tl], 1); p.L(q, c, 2); [p.C(*(v + rg.normal(0, 5, 2)), 1.3, c, 1, c) for v in q[::3]]
    p.R((150, 140), (182, 150), G, 2.4, 7); p.R((254, 168), (222, 158), G, 2.4, 7)


def pic29(p):
    a, b = np.array([44, 70.]), np.array([352, 236.]); t = np.linspace(0, 1, 60); p.L([a, b], W, 2.4); th = np.linspace(0, 1, 200) * 2.42; R_ = 166 / (1 - math.cos(2.42)); cy = np.stack([a[0] + R_ * (th - np.sin(th)) * 308 / (R_ * (2.42 - math.sin(2.42))), a[1] + R_ * (1 - np.cos(th))], 1); p.L(cy, A, 2.8); p.M([a, (54, 166), (92, 224), (190, 246), b], W, 2.4); p.M([a, (150, 74), (268, 110), (330, 176), b], W, 2.4); [p.C(*q, 9, c, 2.2, f) for q, c, f in ((a + (26, 4), W, (0, 0, 0)), (cy[78], A, A), ((118, 110), W, (0, 0, 0)), ((60, 182), W, (0, 0, 0)))]; p.L([(352, 236), (352, 190)], G, 2.4); p.P([(352, 190), (380, 198), (352, 208)], G, 2, G)


def pic30(p):
    x, y = 200, 130; b = np.vstack([arc(x, y, 76, 2.35, 2 * pi + .79, 80), smooth([(x + 53, y + 54), (x + 33, y + 84), (x + 30, y + 98)]), smooth([(x - 30, y + 98), (x - 33, y + 84), (x - 54, y + 54)])]); p.P(b, W, 2.8); [p.L([(x - 28 + k, y + 104 + k * 7), (x + 28 - k, y + 104 + k * 7)], W, 2.8) for k in range(3)]
    s_ = np.vstack([arc(x, y, 72, .45, pi - .45, 40), smooth([(x - 65, y + 31), (x - 20, y + 10), (x, y - 2), (x + 20, y + 10), (x + 65, y + 31)])]); rg = np.random.default_rng(3); p.L([(x, 56), (x, y - 4)], A, 3); [p.C(a, c, 1.2, A, 1, A) for a, c in zip(rg.uniform(x - 60, x + 60, 420), rg.uniform(y - 4, y + 72, 420)) if c > y - 2 + abs(a - x) * .5 and math.hypot(a - x, c - y) < 70]; p.L(smooth([(x - 65, y + 31), (x, y - 4), (x + 65, y + 31)]), A, 2.2); p.L([(x - 12, y + 96), (x - 16, y + 30)], G, 2); p.L([(x + 12, y + 96), (x + 16, y + 30)], G, 2)


NAMES = {2: ("Башня из шаров", "упала — верхний улетает в космос"), 3: ("50 штатов: больший ест", "меньшего. Кто останется один?"), 4: ("Удар — капля краски", "вся вода станет картиной"), 5: ("1 шар против 1 275 кеглей", "упадут ли все?"), 6: ("Хамелеон съел муху", "и вся кожа меняет цвет"),
         7: ("Пробка из ничего", "34 машины, никто не виноват"), 8: ("Пиратские качели", "каждый шар качает всё выше"), 9: ("Гора песка", "100 000 песчинок = узор"), 10: ("1 акула против 3 000 рыб", "поймает ли хоть одну?"), 11: ("Сложи бумагу 42 раза", "и достанешь до Луны"),
         12: ("150 магнитов", "отпусти — соберутся сами"), 13: ("Капля за каплей", "встретятся ли камни?"), 14: ("Битва на нитках", "порвали все твои — вылет"), 15: ("Мёртвая петля", "с какой высоты машинка проедет?"), 16: ("Краска на воде", "каждая капля толкает остальные"),
         17: ("Две рейки", "сами сортируют 8 размеров"), 18: ("Монстр-трак", "раздавил машину — колёса больше"), 19: ("Луна всё ближе", "где её разорвёт?"), 20: ("Башня за 1 023 хода", "без единой ошибки"), 21: ("Бешеный барабан", "когда шары прилипнут?"),
         22: ("Капля на листе", "глотает маленьких"), 23: ("200 кругов, 1 линия", "что они рисуют?"), 24: ("Салют", "каждая искра делится на 3"), 25: ("Всегда есть рыба больше", "финал: наш удильщик"),
         26: ("Шар в 10 раз тяжелее", "что устоит?"), 27: ("Камешек по воде", "побьёт ли рекорд?"), 28: ("Две галактики", "столкнулись"), 29: ("4 дороги, 1 финиш", "какая быстрее?"), 30: ("Песок в лампочке", "сколько влезет?")}


def sheet(ks, f, foot):
    n = math.ceil(len(ks) / 3); im = Image.new("RGB", (3 * TW * S, (n * TH + 46) * S));
    for k, m in enumerate(ks): globals()[f"pic{m}"](Pen(im, k))
    lay = Image.new("L", im.size, 0); d = ImageDraw.Draw(im)
    for k, m in enumerate(ks):
        x, y = k % 3 * TW * S, k // 3 * TH * S; sp = m > 25; d.rectangle([x, y, x + TW * S - 1, y + 43 * S], fill=(0, 0, 0)); d.rectangle([x, y + 262 * S, x + TW * S - 1, y + TH * S - 1], fill=(0, 0, 0)); d.rectangle([x, y, x + TW * S - 1, y + TH * S - 1], outline=(52, 54, 66), width=3)
        d.text((x + 12 * S, y + 25 * S), str(m), font=ImageFont.truetype(ANT, 33 * S), fill=Y if not sp else (150, 200, 255), anchor="lm"); a, b = NAMES[m]; w = 12 * S + d.textlength(str(m), font=ImageFont.truetype(ANT, 33 * S)) + 10 * S; z = 20
        while w + d.textlength(a, font=ImageFont.truetype(BOLD, z * S)) > (TW - 8) * S: z -= 1
        d.text((x + w, y + 25 * S), a, font=ImageFont.truetype(BOLD, z * S), fill=W, anchor="lm"); z = 18
        while d.textlength(b, font=ImageFont.truetype(REG, z * S)) > (TW - 16) * S: z -= 1
        d.text((x + TW * S / 2, y + 282 * S), b, font=ImageFont.truetype(REG, z * S), fill=(206, 208, 220), anchor="mm")
    d.rectangle([0, n * TH * S, im.width, im.height], fill=(0, 0, 0)); d.text((im.width / 2, (n * TH + 23) * S), foot, font=ImageFont.truetype(BOLD, 21 * S), fill=Y, anchor="mm"); im = im.resize((3 * TW, n * TH + 46), 3); im.save(OUT / f, quality=82); print(f, im.size)


if __name__ == "__main__":
    ks = [int(v) for v in sys.argv[1:]]
    if ks: sheet(ks, "plan_t.jpg", "проба")
    else: sheet(list(range(2, 17)), "plan_1.jpg", "Зачеркни номера, которые не нравятся"); sheet(list(range(17, 31)), "plan_2.jpg", "Голубые 26–30 — запас: встанут вместо зачёркнутых")
