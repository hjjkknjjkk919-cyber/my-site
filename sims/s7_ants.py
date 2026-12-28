"""s2d07 №30 «Мост из муравьёв»: две живые цепочки свисают с веток, раскачиваются, как гимнасты, и растут на муравья. Когда они поймают друг друга, по мосту понесут кусок пиццы. Откуда: тема Vivid xPtsWexEtdw, «Ant Bridge», 6:30–7:03 (кадров самой сцены нет).
Своё: качаются сами — поджимаются внизу и вытягиваются по краям, как дети на качелях (настоящая физика раскачки); после сцепки цепь — тяжёлая верёвка, под пиццей она прогибается углом.
python3 s7_ants.py sim | find | sheet [сек…] | render"""
import math, sys
import cv2
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, OUT, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, burst, line, dot, stamp, io, cl, plate, lay

SPEC = dict(tag="s7_ants", idea="живой мост из муравьёв через пропасть: тема Vivid xPtsWexEtdw 6:30, кадров сцены нет")
XL, XR, YT = 980.0, 1690.0, 338.0; S0 = 38.0; G = 2300.0; END = 23.0; NM = 18; SUB = 8                                          # края веток, шаг цепи, тяжесть
CARRY = 150.0                                                                       # пицца идёт, px/с


@njit(cache=True)
def swing(n, nl0, nr0, gl, gr, nmax_l, nmax_r, aL, aR, pump, drag, catch, out, cnt):
    """Две цепочки до сцепки. gl, gr — раз во сколько секунд прибавляется муравей. → кадр сцепки (или −1), ближайшие промахи (кадр, px)."""
    h = 1 / 60 / SUB; P = np.zeros((2, NM, 2)); Q = np.zeros((2, NM, 2)); ln = np.zeros((2, NM)); num = np.array([nl0, nr0]); ax = np.array([XL, XR]); nx = np.array([gl * .4, gr * .4]); gap = np.array([gl, gr]); top = np.array([nmax_l, nmax_r]); amp = np.array([-aL, aR]); w = np.zeros(2); miss = np.zeros((60, 2)); nm = 0; d1 = d2 = 1e9
    for k in range(2):
        for i in range(NM): L = i * S0; P[k, i, 0] = ax[k] + math.sin(amp[k]) * L; P[k, i, 1] = YT + math.cos(amp[k]) * L; Q[k, i] = P[k, i]; ln[k, i] = S0 if i < num[k] else 0.0
    for f in range(n):
        for s in range(SUB):
            t = (f + s / SUB) / 60
            for k in range(2):
                m = num[k]
                if t >= nx[k] and m < top[k]: num[k] = m = m + 1; P[k, m] = P[k, m - 1]; Q[k, m] = Q[k, m - 1]; ln[k, m - 1] = 1.0; nx[k] = t + gap[k]
                if ln[k, m - 1] < S0: ln[k, m - 1] = min(S0, ln[k, m - 1] + S0 / .22 * h)
                x = P[k, m, 0] - ax[k]; v = (P[k, m, 0] - Q[k, m, 0]) / h; L = m * S0; om = 1.2 * math.sqrt(G / L); q = v * v / (v * v + (om * x) ** 2 + 900.0); w[k] += (q - w[k]) * min(1.0, h * 14)
                for i in range(1, m + 1):
                    for c in range(2): u = P[k, i, c] - Q[k, i, c]; Q[k, i, c] = P[k, i, c]; P[k, i, c] += u * (1 - drag * h) + (G * h * h if c == 1 else 0.0)
                sc = 1 - pump * w[k]
                for _ in range(26):
                    for i in range(m):
                        dx, dy = P[k, i + 1, 0] - P[k, i, 0], P[k, i + 1, 1] - P[k, i, 1]; d = math.hypot(dx, dy) + 1e-9; e = (d - ln[k, i] * sc) / d
                        if i == 0: P[k, 1, 0] -= dx * e; P[k, 1, 1] -= dy * e
                        else: P[k, i, 0] += .5 * dx * e; P[k, i, 1] += .5 * dy * e; P[k, i + 1, 0] -= .5 * dx * e; P[k, i + 1, 1] -= .5 * dy * e
        out[f] = P; cnt[f, 0] = num[0]; cnt[f, 1] = num[1]; d = math.hypot(P[0, num[0], 0] - P[1, num[1], 0], P[0, num[0], 1] - P[1, num[1], 1])
        if d2 > d1 and d1 < d and nm < 60: miss[nm, 0] = f - 1; miss[nm, 1] = d1; nm += 1
        d2, d1 = d1, d
        if d < catch: return f, miss[:nm]
    return -1, miss[:nm]


@njit(cache=True)
def bridge(n, P0, Q0, m, short, load, out):
    """После сцепки: одна цепь между ветками. short — во сколько раз муравьи поджались, load[f] = (x пиццы, вес) по кадрам."""
    h = 1 / 60 / SUB; P = P0.copy(); Q = Q0.copy(); im = np.ones(m)
    for f in range(n):
        for s in range(SUB):
            for i in range(m): im[i] = 1.0
            if load[f, 1] > 0:
                for i in range(1, m - 1): q = abs(P[i, 0] - load[f, 0]) / 62; im[i] = 1 / (1 + load[f, 1] * max(0.0, 1 - q * q))
            im[0] = im[m - 1] = 0
            for i in range(1, m - 1):
                for c in range(2): u = P[i, c] - Q[i, c]; Q[i, c] = P[i, c]; P[i, c] += u * (1 - 1.15 * h) + (G * h * h if c == 1 else 0.0)
            for _ in range(60):
                for i in range(m - 1):
                    dx, dy = P[i + 1, 0] - P[i, 0], P[i + 1, 1] - P[i, 1]; d = math.hypot(dx, dy) + 1e-9; e = (d - S0 * short[f]) / d / (im[i] + im[i + 1]); P[i, 0] += dx * e * im[i]; P[i, 1] += dy * e * im[i]; P[i + 1, 0] -= dx * e * im[i + 1]; P[i + 1, 1] -= dy * e * im[i + 1]
        out[f] = P


def first(a=(3, 3, .40, .41, 21, 21, .30, .30, .075, .10), catch=30.0, sec=17.0): n = int(sec * FPS); o = np.zeros((n, 2, NM, 2)); c = np.zeros((n, 2), int); f, miss = swing(n, *a, catch, o, c); return f, miss, o, c


def find(seed=3, sec=45.0):
    """Перебор раскачки: сцепка на 11–13-й секунде и хотя бы два обидных промаха до неё."""
    import time; g = np.random.default_rng(int(seed)); R = []; t0 = time.time()
    while time.time() - t0 < sec:
        a = (3, 3, g.uniform(.45, .85), g.uniform(.45, .85), int(g.integers(11, 14)), int(g.integers(11, 14)), g.uniform(.30, .65), g.uniform(.30, .65), g.uniform(.10, .17), .02); f, miss, o, c = first(a)
        if f < 0: continue
        t = f / 60; near = [(round(q[0] / 60, 1), round(q[1])) for q in miss if q[1] < 130 and q[0] > 200]; dy = abs(o[f, 0, c[f, 0], 1] - o[f, 1, c[f, 1], 1]); R.append((abs(t - 12.0) + (0 if len(near) >= 2 else 3) + (0 if c[f].min() >= 11 else 2) - .3 * min(4, len(near)), round(t, 2), near[-5:], [round(float(v), 3) for v in a], c[f].tolist()))
    R.sort(key=lambda r: r[0]); print(len(R)); [print(r) for r in R[:12]]


A = (3, 3, .766, .775, 13, 13, .308, .390, .166, .02); FLOOD, RATE, EXTRA = .34, 12.0, 74; GO, OVER = 15.55, 21.35; ZA = .62; K_ = ZA / .5          # раскачка (find), когда хлынули остальные, когда пошла пицца
ANT = 420.0; CXF = 1336.0                                                                         # бегут, px/с


def pizza_x(t): return max(874.0, 1806.0 - CARRY * max(0.0, t - GO))


def sim():
    f0, miss, o, c = first(A, sec=16.0); n = int(END * FPS); print("сцепка", round(f0 / 60, 2), "промахи", [(round(float(q[0] / 60), 1), int(q[1])) for q in miss if q[1] < 130], "муравьёв", c[f0].tolist()); nl, nr = c[f0]; P = np.vstack([o[f0, 0, :nl + 1], o[f0, 1, :nr + 1][::-1]]); V = P - np.vstack([o[f0 - 1, 0, :nl + 1], o[f0 - 1, 1, :nr + 1][::-1]]); m = len(P); k = n - f0 - 1; t = (np.arange(k) + f0 + 1) / FPS
    short = 1 - .205 * np.clip((t - f0 / 60 - .7) / 3.6, 0, 1) ** 1.2; px = np.array([pizza_x(v) for v in t]); load = np.stack([px, np.where((px < XR + 40) & (px > XL - 40), 9.0, 0.0)], 1); Z = np.zeros((k, m, 2)); bridge(k, P, P - V / SUB, m, short, load, Z); sag = Z[:, :, 1].max(1) - YT; print("провис", [(round(float(v), 1), int(q)) for v, q in zip(t[::30], sag[::30])])
    X = np.zeros((n, 2, NM, 2), np.float32); X[:f0 + 1] = o[:f0 + 1]; cnt = c[:f0 + 1].sum(1).astype(float); e = arrive(f0 / 60)[0]; cnt = np.r_[cnt, [nl + nr + (e <= v).sum() for v in t]]; r = Rec(); [r.shot(cnt=int(v)) for v in cnt]; r.save(30, X=X, Z=Z.astype(np.float32), num=c[:f0 + 1], f0=np.array(f0), miss=miss); print("муравьёв в мосту", int(cnt[-1]), "последний встал", round(float(e.max()), 1))


def arrive(join):
    """Остальные бегут на мост: каждый до своего места. → когда встал, место 0…1, слой, с какой стороны, когда вышел."""
    g = np.random.default_rng(6); E = EXTRA; lay = np.arange(E) % 3; u = np.zeros(E)
    for q in range(3): k = np.flatnonzero(lay == q); u[k] = (np.arange(len(k)) + .5 + .25 * (q - 1)) / len(k) * .96 + .02
    side = (u > .5).astype(int); T0 = np.zeros(E)
    for q in (0, 1): k = np.flatnonzero(side == q); d = np.abs(u[k] - q) + g.uniform(-.06, .06, len(k)); T0[k[np.argsort(-d)]] = join + FLOOD + np.arange(len(k)) / RATE
    run = (np.abs(u - side) * 780 + 60) / ANT; return T0 + run, u, lay, side, T0


# ---------------- рисунок ----------------
def art():
    """Муравей сбоку, головой вправо: шесть кадров шага и хватка; ветки, пицца."""
    import s7_heavy as A7
    C0, C1, C2, C3 = (214, 78, 34), (132, 34, 22), (255, 176, 112), (236, 128, 70)
    def ant(ph=0.0, grip=0):
        s = A7.Ink(56, 40, 8, 6); X = lambda q: [(x, y + 8) for x, y in q]; leg = lambda x, kx, ky, fx, fy, c, w: s.line(A7.sm(X([(x, 11), (kx, ky), (fx, fy)]), False), w, c)
        for far in (1, 0):
            c = (150, 64, 40) if far else C3; w = 1.7 if far else 2.1
            for j, (x, d) in enumerate(((5, 9), (0, 0), (-4, -9))):
                if grip: fx = x + (d * 1.9 if d else (5 if far else -5)); fy = (4 if not far else 18) if d else 1; leg(x, x + d * 1.0, 17 if (far or d) else 7, fx, fy, c, w)
                else: a = 2 * math.pi * (ph + .5 * ((j + far) % 2)); leg(x, x + d * .8 + 2.4 * math.sin(a), 17, x + d * 1.35 + 5.0 * math.sin(a), max(0.0, 3.4 * math.cos(a)), c, w)
        s.shape(A7.sm(X([(-22, 11), (-18, 18), (-10, 19), (-5, 13), (-8, 7), (-17, 5)])), C1, 1.6, inside=lambda d: (s.poly(A7.sm(X([(-19, 14), (-14, 17.5), (-9, 16), (-13, 14)])), (214, 92, 60), d), [s.line(A7.sm(X([(x, 4), (x + 1.4, 12), (x, 20)]), False), 1.0, (84, 18, 14), d) for x in (-16, -11)])); s.oval(-3.6, 18.6, 2.2, 2.4, C0, 1.0)
        s.shape(A7.sm(X([(-3, 9), (-1, 14), (4, 15), (8, 12), (6, 8), (1, 7)])), C0, 1.5, inside=lambda d: s.poly(A7.sm(X([(0, 12), (3, 14), (6, 13), (3, 12)])), C2, d)); s.shape(A7.sm(X([(7, 11), (9, 17), (15, 18.5), (20, 14.5), (19, 10), (13, 7.5), (8, 8)])), C0, 1.6, inside=lambda d: s.poly(A7.sm(X([(10, 15), (14, 17.4), (17, 16), (13, 14.8)])), C2, d))
        s.line(A7.sm(X([(18, 11), (22, 11), (23, 8.6)]), False), 1.7, C1); s.oval(15.2, 21.4, 1.7, 1.9, (20, 12, 12), .5, (255, 220, 190)); [s.line(A7.sm(X([(16, 16.5), (20, 23 + k), (26 - k, 22 + 2 * k)]), False), 1.3, C3) for k in (0, 1)]; return s.out(2)
    walk = [ant(k / 6) for k in range(6)]; grip = [ant(0, 1)]; fl = lambda a: a[:, ::-1].copy(); sq = Slice(A7); return dict(walk=walk, grip=grip, walk_=[fl(a) for a in walk], grip_=[fl(a) for a in grip], pizza=sq, frog=[frog(A7, v) for v in (0.0, .6, 1.0, -1.0)])


def frog(A7, mouth=0.0):
    """Лягушка на листе кувшинки, лицом к нам: глаза рисует сцена (следят за муравьями). mouth 0 — улыбка, 1 — раскрыла рот, −1 — огорчилась."""
    s = A7.Ink(210, 132, 10, 14); G0, G1, G2, G3 = (92, 178, 66), (52, 124, 52), (156, 222, 92), (232, 240, 170); M = lambda q: [(-x, y) for x, y in q]
    for f in (lambda q: q, M):                                                       # задние лапы, сложенные по бокам
        s.shape(A7.sm(f([(-50, 8), (-84, 6), (-98, 26), (-88, 50), (-62, 58), (-40, 40)])), G0, 3.0, inside=lambda d: (s.poly(A7.sm(f([(-48, 6), (-86, 4), (-98, 20), (-72, 18), (-50, 26)])), G1, d), [s.oval(f([(x, y)])[0][0], y, r, r * .7, G1, d=d) for x, y, r in ((-82, 40, 5), (-70, 48, 3.6), (-90, 30, 3))]))
        s.shape(A7.sm(f([(-56, 7), (-74, 8), (-96, 3), (-104, 5), (-92, -1), (-80, 1), (-72, -4), (-62, 1), (-50, -2), (-44, 5)])), G0, 2.6)
    body = A7.sm([(-54, 6), (-62, 30), (-52, 58), (-58, 74), (-46, 92), (-22, 92), (0, 88), (22, 92), (46, 92), (58, 74), (52, 58), (62, 30), (54, 6), (0, 1)])
    s.shape(body, G0, 3.2, inside=lambda d: (s.poly(A7.sm([(-60, 2), (-60, 26), (-30, 12), (30, 12), (60, 26), (60, 2)]), G1, d), s.poly(A7.sm([(-34, 4), (-40, 30), (-28, 48), (0, 52), (28, 48), (40, 30), (34, 4)]), G3, d), s.poly(A7.sm([(-34, 4), (-38, 16), (0, 10), (38, 16), (34, 4)]), (190, 200, 128), d), s.poly(A7.sm([(-44, 88), (-20, 90), (10, 86), (-10, 82), (-40, 80)]), G2, d), [s.oval(x, y, r, r * .7, G1, d=d) for x, y, r in ((46, 48, 4), (50, 38, 3), (-48, 44, 3.6), (0, 84, 3.4), (12, 80, 2.4))]))
    for f in (lambda q: q, M):                                                       # передние лапы: пальцы веером
        s.shape(A7.sm(f([(-34, 34), (-44, 22), (-38, 8), (-46, 3), (-40, 0), (-33, 3), (-28, -3), (-23, 3), (-15, 0), (-20, 7), (-24, 20), (-22, 32)])), G0, 2.6)
    if mouth > .3: s.shape(A7.sm([(-36, 66), (-18, 70), (0, 71), (18, 70), (36, 66), (26, 52 - 8 * mouth), (0, 46 - 9 * mouth), (-26, 52 - 8 * mouth)]), (120, 26, 40), 3.0, inside=lambda d: s.oval(0, 44 - 6 * mouth, 20, 10, (240, 104, 118), 1.6, (150, 40, 60), d))
    elif mouth < -.3: s.line(A7.sm([(-34, 57), (-16, 65), (0, 67), (16, 65), (34, 57)], False), 3.2, (26, 60, 30))
    else: s.line(A7.sm([(-42, 70), (-30, 62), (0, 58), (30, 62), (42, 70)], False), 3.2, (26, 60, 30))
    [s.oval(x, 76, 1.8, 1.4, (26, 60, 30)) for x in (-6, 6)]
    for x in (-32, 32): s.oval(x, 96, 20, 19, G0, 3.0); s.oval(x, 97, 14.5, 14, (255, 250, 226), 2.4)
    return s.out(2)


def pond(d, m, k):
    """Пруд внизу: вода слоями, лист кувшинки, камыш по краям."""
    P = lambda q: m([(float(x), float(y)) for x, y in q]); xs = np.arange(-24, W + 41, 12.0)
    for y, a, c in ((962, 5.0, (18, 58, 92)), (984, 4.0, (14, 46, 78)), (1014, 5.0, (10, 34, 62)), (1048, 4.0, (7, 24, 48))): d.polygon(P(np.r_[np.c_[xs, y + a * np.sin(xs / 61 + y) + .5 * a * np.sin(xs / 23 + y)], [(W + 40, H + 30), (-24, H + 30)]]), fill=(*c, 255))
    for x, y, w in ((90, 1000, 70), (250, 1040, 90), (420, 994, 60), (600, 1026, 80), (330, 1066, 60), (820, 996, 60), (960, 1030, 90), (1130, 1062, 70), (1540, 1000, 80), (1700, 1034, 100), (1850, 992, 50), (1450, 1056, 60)): d.line(P([(x - w, y), (x - w * .3, y - 3), (x + w * .4, y - 1), (x + w, y - 3)]), fill=(96, 176, 214, 255), width=int(2.6 * k))
    def pad(x, y, a, b, n0=1.1):
        u = np.linspace(n0, n0 + 2 * math.pi - .34, 60); q = np.r_[np.c_[x + a * np.cos(u), y + b * np.sin(u)], [(x + a * .12, y + b * .1)]]; d.polygon(P(q + (0, 7)), fill=(20, 66, 44, 255)); d.polygon(P(q), fill=(62, 146, 70, 255)); d.line(P(np.r_[q, q[:2]]), fill=(10, 14, 20, 255), width=int(3.2 * k), joint="curve"); [d.line(P([(x, y), (x + a * .86 * math.cos(v), y + b * .86 * math.sin(v))]), fill=(40, 110, 54, 255), width=int(2 * k)) for v in np.linspace(n0 + .4, n0 + 5.6, 8)]
    pad(CXF, 1016, 272, 31); pad(960, 1042, 58, 10, 2.4); pad(1664, 1052, 70, 12, .3)
    for x, h, b in ((770, 150, 8), (796, 214, 3), (826, 118, -4), (1856, 190, -6), (1884, 262, 4), (1908, 140, 9), (880, 92, 6)):
        y = 1010; d.line(P([(x, y), (x + b * .4, y - h * .5), (x + b, y - h)]), fill=(70, 132, 60, 255), width=int(5 * k)); q = P([(x + b - 6, y - h - 44), (x + b + 6, y - h + 6)]); d.rounded_rectangle([q[0][0], q[0][1], q[1][0], q[1][1]], 6 * k, fill=(134, 82, 44, 255), outline=(10, 10, 15, 255), width=int(2.4 * k)); d.line(P([(x + b, y - h - 44), (x + b, y - h - 60)]), fill=(150, 170, 90, 255), width=int(2.4 * k))
        L = [(x + 3, y), (x + 14, y - h * .5), (x + 34 * (1 if b > 0 else -1), y - h * .86), (x + 6, y - h * .4)]; d.polygon(P(L), fill=(54, 118, 56, 255))


def Slice(A7):
    """Кусок пиццы, острым концом влево: 172 × 74."""
    s = A7.Ink(186, 84); top = A7.sm([(-84, 10), (-30, 27), (30, 45), (62, 56), (70, 40), (72, 14), (24, 9), (-34, 8)], n=8)
    for x, l in ((-46, 9), (-12, 13), (26, 8), (48, 12)): s.shape(A7.sm([(x - 6, 12), (x + 6, 12), (x + 3.5, 12 - l * .7), (x, 12 - l), (x - 3.5, 12 - l * .7)]), (255, 190, 54), 2.0)
    s.shape(A7.sm([(-86, 10), (-40, 10), (30, 11), (72, 14), (73, 5), (30, 1), (-40, 2), (-82, 6)], n=8), (214, 142, 66), 2.6)
    def inside(d):
        s.poly(A7.sm([(-90, 6), (-30, 14), (30, 16), (76, 20), (76, 4), (-90, 0)]), (240, 150, 40), d)
        for x, y, a in ((-36, 17, 11), (0, 25, 13), (34, 24, 13), (42, 43, 11), (4, 37, 8)): s.oval(x, y, a, a * .56, (206, 46, 38), 1.6, (120, 22, 22), d); s.oval(x - a * .25, y + a * .18, a * .42, a * .16, (244, 112, 92), d=d)
        for x, y, r in ((-16, 21, .4), (22, 34, -.5), (52, 28, .9)): s.poly(A7.sm([(x + 7 * math.cos(r), y + 4 * math.sin(r)), (x + 1, y + 3.4), (x - 7 * math.cos(r), y - 4 * math.sin(r)), (x - 1, y - 3.4)]), (64, 160, 64), d)
        [s.oval(x, y, 3, 1.4, (255, 242, 176), d=d) for x, y in ((-58, 13), (-22, 28), (16, 15), (54, 46), (60, 20))]
    s.shape(top, (255, 206, 72), 3.0, inside=inside); s.shape(A7.sm([(58, 60), (70, 66), (82, 56), (86, 34), (84, 10), (76, 3), (68, 8), (70, 30), (64, 48)], n=10), (206, 128, 54), 3.0, inside=lambda d: (s.poly(A7.sm([(64, 60), (76, 60), (82, 40), (80, 20), (74, 40)]), (248, 190, 110), d), [s.oval(x, y, 3, 2, (150, 84, 34), d=d) for x, y in ((78, 26), (76, 48), (74, 12))])); return s.out(2)


def branch(d, m, k, flip=0):
    """Ветка в разрезе кадра: кора, свет сверху, листья на конце."""
    import s7_heavy as A7
    e = XL if not flip else XR; g = 1 if not flip else -1; X = lambda q: m([(e + g * x, YT + y) for x, y in q]); ln = lambda q, w, c: d.line(X(A7.sm(q, False)), fill=(*c, 255), width=int(w * k), joint="curve"); far = -262
    def leaf(x, y, a, L, c, c1):
        u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); b = np.array([x, y], float); q = A7.sm([b, b + u * L * .35 + v * L * .26, b + u * L * .75 + v * L * .17, b + u * L, b + u * L * .75 - v * L * .17, b + u * L * .35 - v * L * .26], n=8); p = X(q); d.polygon(p, fill=(*c, 255)); d.polygon(X(np.vstack([A7.sm([b, b + u * L * .35 - v * L * .26, b + u * L * .75 - v * L * .17, b + u * L], False), [b]])), fill=(*c1, 255)); d.line(p + p[:2], fill=(10, 10, 15, 255), width=int(2.4 * k), joint="curve"); d.line(X([b, b + u * L * .96]), fill=(18, 60, 30, 255), width=int(1.6 * k)); [d.line(X([b + u * L * w, b + u * L * (w + .14) + v * L * .15 * o]), fill=(18, 60, 30, 255), width=int(1.1 * k)) for w in (.25, .45, .65) for o in (-1, 1)]
    leaf(-54, 40, 1.05, 78, (76, 170, 74), (48, 128, 58)); leaf(-120, 46, 1.75, 66, (104, 190, 80), (66, 146, 60)); leaf(-150, 8, -2.0, 52, (92, 184, 84), (56, 138, 62)) if flip == 0 else leaf(-34, 44, .55, 54, (92, 184, 84), (56, 138, 62))
    body = np.vstack([[(far, 2)], A7.sm([(far, 2), (-190, 5), (-110, 0), (-40, 2), (-4, 0), (8, 16), (4, 38), (-14, 50), (-70, 46), (-150, 56), (-210, 52), (far, 60)], False, 8), [(far, 60)]]); p = X(body); d.polygon(p, fill=(128, 82, 48, 255)); d.polygon(X(np.vstack([A7.sm([(far, 36), (-170, 36), (-90, 28), (-20, 32), (6, 26)], False, 8), A7.sm([(4, 38), (-14, 50), (-70, 46), (-150, 56), (-210, 52), (far, 60)], False, 8)])), fill=(84, 52, 32, 255)); d.polygon(X(np.vstack([A7.sm([(far, 2), (-190, 5), (-110, 0), (-40, 2), (-4, 0)], False, 8), A7.sm([(-6, 7), (-60, 9), (-130, 8), (-200, 12), (far, 10)], False, 8)])), fill=(182, 126, 74, 255))
    [ln([(x, y), (x + 22, y - 2), (x + 48, y + 1)], 1.6, (72, 44, 28)) for x, y in ((-240, 24), (-196, 18), (-150, 26), (-104, 16), (-66, 22), (-232, 42), (-176, 45), (-112, 38), (-52, 36))]; q = X(A7.sm([(-128, 22), (-118, 14), (-104, 17), (-100, 26), (-112, 33), (-124, 30)])); d.polygon(q, fill=(64, 38, 26, 255)); d.line(q + q[:2], fill=(168, 112, 66, 255), width=int(1.6 * k)); d.line(p + p[:2], fill=(10, 10, 15, 255), width=int(3.4 * k), joint="curve")


class Scene(Fast):
    NO = 30; ROWS = [[("ANTS BUILD A", WHITE)], [("BRIDGE OF ANTS.", YELLOW)], [("WILL IT HOLD", WHITE)], [("THE PIZZA?", RED)]]; LABEL = "ANTS IN THE BRIDGE"; SIZE = 72; EVERY = 3

    def setup(s):
        s.a = art(); s.f0 = int(s.z["f0"]); s.join = s.f0 / 60; s.back = plate(lambda d, m, k: (branch(d, m, k, 0), branch(d, m, k, 1)), (700, 140, W, 560)); s.pond = plate(pond, (0, 690, W, H), 2); u = np.clip((np.arange(s.back[2].shape[1]) - 14) / 90.0, 0, 1)[None, :, None].astype(np.float32); u = u * u * (3 - 2 * u); s.back = (*s.back[:2], s.back[2] * u, s.back[3] * u); s.last(OVER, "IT HOLDS!"); s.ar = arrive(s.join); N = s.z["num"]; s.born = [[(float(np.argmax(N[:, k] >= i) / 60) if i > A[k] else -1.0) for i in range(1, N[-1, k] + 1)] for k in (0, 1)]; g = np.random.default_rng(3); s.r = g.uniform(0, 1, 400)

    def one(s, f, x, y, a, right=True, ph=None, z=ZA, up=0.0, al=1.0):
        """Муравей: ph — фаза шага или None (держится). a — наклон пути, up — на сколько поднят над линией."""
        k = "walk" if ph is not None else "grip"; im = s.a[k if right else k + "_"]; im = im[int(ph * 6) % 6] if ph is not None else im[0]; c, q = math.cos(a), math.sin(a); d = (up + 9.0) * K_; stamp(f, im, float(x + q * d), float(y - c * d), z, al, float(a))

    def along(s, P, u):
        """Точка цепи на доле u и наклон."""
        n = len(P) - 1; j = min(n - 1, max(0, int(u * n))); w = u * n - j; p = P[j] * (1 - w) + P[j + 1] * w; e = P[min(n, j + 2)] - P[max(0, j - 1)]; return p, math.atan2(e[1], e[0])

    def toad(s, f, i, t, px):
        """Лягушка ждёт, что еда упадёт: глаза следят за ближним кончиком цепи, потом за пиццей; рот открывается, когда пицца над ней; в конце расстроилась."""
        x0, y0 = CXF, 968.0; br = 1 + .012 * math.sin(t * 2.6); over = cl(1 - abs(px - x0) / 210) * (t > GO); sad = io((t - OVER) / .3); k = 3 if sad > .5 else 2 if over > .55 else 1 if over > .18 else 0; k = max(k, getattr(s, "gulp", 0)); br *= 1 + getattr(s, "puff", 0.0)      # gulp, puff — стык: лягушка глотает Землю прошлой сцены
        if i <= s.f0: q = [s.z["X"][i, j, int(s.z["num"][i, j])] for j in (0, 1)]; w = [1 / (60 + abs(float(v[0]) - x0)) for v in q]; g = (q[0] * w[0] + q[1] * w[1]) / (w[0] + w[1])
        else: g = np.array([px, YT + 90.0]) if t > GO - .4 else s.z["Z"][i - s.f0 - 1][20]
        for r in range(3): u = (t * .42 + r / 3) % 1; cv2.ellipse(f, (int(x0 * 8), int(1030 * 8)), (int((272 + 150 * u) * 8), int((27 + 25 * u) * 8)), 0, 6, 174, tuple(float(v) * (1 - .85 * u) for v in (60, 118, 158)), 2, cv2.LINE_AA, 3)
        q = 1.92; yb = 1022.0; stamp(f, s.a["frog"][k], x0, yb - 66 * q * br, q / 2 * br, 1.0, 0.0); bl = max(0.0, 1 - abs((t + .7) % 3.1 - .09) / .09); R = 14.6 * q * br
        for d in (-1, 1):
            ex, ey = x0 + d * 32 * q * br, yb - 97 * q * br; v = np.array([float(g[0]) - ex, float(g[1]) - ey]); v = v / (np.hypot(*v) + 1e-6) * (R * .46, R * .44); r = 11.2 + 2.8 * over; dot(f, ex + v[0], ey + v[1], r, (16, 12, 14)); dot(f, ex + v[0] - r * .34, ey + v[1] - r * .38, r * .30, WHITE); lid = max(bl, .36 * sad)
            if lid > .02: yl = ey - R + 2 * R * lid; h = math.sqrt(max(0.0, R * R - (yl - ey) ** 2)); a = math.asin(max(-1.0, min(1.0, (ey - yl) / R))); shape(f, [(ex + R * math.cos(v), ey - R * math.sin(v)) for v in np.linspace(a, math.pi - a, 24)], (92, 178, 66)); line(f, [(ex - h, yl), (ex + h, yl)], 3.4, (12, 20, 12))

    def draw(s, f, i, t):
        lay(f, s.pond); lay(f, s.back); R_ = s.r; px = pizza_x(t); free = i <= s.f0
        if free:
            for k in (0, 1):
                m = int(s.z["num"][i, k]); P = s.z["X"][i, k, :m + 1].astype(float); g = 1 if k == 0 else -1
                for j in range(m):
                    p, q = P[j], P[j + 1]; L = np.hypot(*(q - p))
                    if L < 5: continue
                    a = math.atan2(q[1] - p[1], q[0] - p[0]); c = (p + q) / 2; al = min(1.0, L / 14); s.one(f, c[0], c[1], a if math.cos(a) >= 0 else a - math.pi, math.cos(a) >= 0, None, ZA, -9.0, al)
                for j, b in enumerate(s.born[k]):                                          # бежит по цепи на своё место
                    if b < 0: continue
                    T = .85; u = (t - (b - T)) / T
                    if 0 <= u < 1: d = u * (j + .6) * S0 / ((m) * S0); p, a = s.along(P, min(1.0, d)); e = a if math.cos(a) >= 0 else a - math.pi; s.one(f, p[0], p[1], e, math.cos(a) >= 0, t * 7 + j * .3, ZA, 7.0)
                    elif u < 0:                                                            # ждёт очереди на ветке
                        x = (XL if k == 0 else XR) - g * 105.0 * (-u * T); (abs(x - (XL if k == 0 else XR)) < (150 if k == 0 else 26)) and s.one(f, x, YT, 0.0, k == 0, t * 4 + j * .37)
            for k in (0, 1):                                                               # очередь у края: ждут, шевелят усами
                for j in range(5 if k == 0 else 1):
                    tj = (7.0 + .55 * j) if k == 0 else 10.2; x1 = (XL - 20 - 33 * j) if k == 0 else XR + 22; x0 = 806 if k == 0 else 1728; v = (t - tj) * 105
                    if v > 0: x = min(x1, x0 + v) if k == 0 else max(x1, x0 - v); go = abs(x - x1) > .5; s.one(f, x, YT, 0.0, k == 0, t * 4 + j * .3 if go else .02 * math.sin(t * 9 + j) + j / 6)
        else:
            P = s.z["Z"][i - s.f0 - 1].astype(float); n = len(P) - 1; T, U, Y, D, T0 = s.ar; e = t - T; off = (13.0, -13.0, -24.0)
            def put(q):
                for k in np.flatnonzero((Y == q) & (t >= T)):
                    p, a = s.along(P, U[k]); v = min(1.0, (t - T[k]) / .14); s.one(f, p[0], p[1], a, R_[k] > .5, None, ZA, -off[q] * v + 8 * (1 - v) - 9.0)
            put(0)
            for j in range(n): p, q = P[j], P[j + 1]; c = (p + q) / 2; s.one(f, c[0], c[1], math.atan2(q[1] - p[1], q[0] - p[0]), j < s.z["num"][-1, 0], None, ZA, -9.0)
            put(1); put(2)
            for k in np.flatnonzero((t >= T0 - .5) & (t < T)):
                L = (t - T0[k]) * ANT - 60; u = L / 760
                if u < 0: x = (XL + L) if D[k] == 0 else (XR - L); (x > 812 if D[k] == 0 else x < 1744) and s.one(f, x, YT, 0.0, D[k] == 0, t * 9 + R_[k])
                else: p, a = s.along(P, u if D[k] == 0 else 1 - u); s.one(f, p[0], p[1], a, D[k] == 0, t * 9 + R_[k], ZA, 14.0 + (6 if k % 2 else 0))
        # пицца и носильщики
        def ground(x):
            if free or x >= XR or x <= XL: return YT, 0.0
            j = int(np.clip(np.searchsorted(P[:, 0], x) - 1, 0, n - 1)); w = np.clip((x - P[j, 0]) / max(1e-6, P[j + 1, 0] - P[j, 0]), 0, 1); return P[j, 1] * (1 - w) + P[j + 1, 1] * w - 31 * min(1, (x - XL) / 34, (XR - x) / 34), 0.0
        go = t > GO and px > 874.5; ys = []
        for j, o in enumerate(np.linspace(-84, 84, 6)): x = px + o; y, _ = ground(x); y1, _ = ground(x + 10); y0, _ = ground(x - 10); a = math.atan2(y1 - y0, 20); ys.append((o, y)); (t > 10.9 + .12 * j) and s.one(f, x, y, a, False, (t * 5 + j * .29) if go else .02 * math.sin(t * 8 + j) + j / 7)
        ys = np.array(ys); b, y = np.polyfit(ys[:, 0], ys[:, 1], 1); lift = 21 * io((t - 11.0) / .5); wob = 1.4 * math.sin(t * 11) * go; stamp(f, s.a["pizza"], float(px), float(y - 51 - lift + wob), ZA, 1.0, float(math.atan(b)))
        s.toad(f, i, t, px)
        u = t - s.join
        if 0 <= u < .5: c = s.z["Z"][0][int(s.z["num"][-1, 0])]; rings(f, c[0], c[1], u, 74, YELLOW, .42, 6); burst(f, c[0], c[1], u, 5, 12, 420, (255, 226, 130), .45, 3.6, 500)


if __name__ == "__main__" and sys.argv[1:2] == ["find"]: find(*map(float, sys.argv[2:]))
elif __name__ == "__main__": main(SPEC, sim, Scene, [], __file__)
