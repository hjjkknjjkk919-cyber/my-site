"""s2d07 №24 «Искры на три»: одна ракета, каждая искра лопается на 3 — что они нарисуют? Откуда: Satisfying Physics dcLT3myk7UY, салют из одной искры, 7:25–7:50.
Своё: каждая новая тройка летит вдвое ближе прошлой, поэтому 6 561 искра сама складывается в треугольник из треугольников; потом все лопаются разом — 19 683.
python3 s7_sparks.py sim | sheet [сек…] | ref | check | render"""
import math, sys
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, hue_rgb, io

SPEC = dict(tag="s7_sparks", idea="Satisfying Physics dcLT3myk7UY, салют из одной искры, 7:25–7:50: взята только тема, кадров примера нет")
C = np.array([1322.0, 628.0]); RO = 575.0; G = 8; BASE = [1.05, 2.20, 3.62, 5.10, 6.50, 7.90, 9.30, 10.70]; WAVE = [0, .26, .46, .56, .62, .64, .66, .66]; FLY = [0, 1.05, .96, .90, .84, .80, .78, .76, .76]; FULL = BASE[-1] + WAVE[-1] + FLY[-1]; BOOM = FULL + 1.05; END = BOOM + 3.95
DIR = np.array([[math.cos(a), math.sin(a)] for a in (-math.pi / 2, math.pi / 6, 5 * math.pi / 6)])


def tree():
    """Искры по поколениям: откуда, куда, когда вылетела, когда лопнула. Волна в каждом поколении идёт по-своему: сверху вниз, по кругу, от середины."""
    X = [C.reshape(1, 2)]; T = [np.array([BASE[0]])]; o = []
    for g in range(1, G + 1):
        p = np.repeat(X[-1], 3, 0); q = p + np.tile(DIR, (len(X[-1]), 1)) * RO / 2 ** g; t0 = np.repeat(T[-1], 3); d = q - C; k = [lambda d: d[:, 1], lambda d: (np.arctan2(d[:, 1], d[:, 0]) + math.pi / 2) % (2 * math.pi), lambda d: np.hypot(*d.T), lambda d: d[:, 0], lambda d: -d[:, 1], lambda d: -np.hypot(*d.T), lambda d: d[:, 1]][(g - 1) % 7](d); r = np.argsort(np.argsort(k + 1e-6 * np.arange(len(k)))) / max(1, len(k) - 1)
        t1 = BASE[g] + WAVE[g] * r if g < G else BOOM + .30 * np.hypot(*d.T) / RO; o.append(np.c_[np.full(len(q), g), p, q, t0, t1]); X.append(q); T.append(t1)
    return np.vstack(o)


def sim():
    A = tree(); n = int(END * FPS); b = np.sort(np.r_[BASE[0], A[A[:, 0] < G][:, 6]]); f = np.sort(A[A[:, 0] == G][:, 6]); rec = Rec(); [rec.shot(cnt=1 + 2 * int((b <= i / FPS).sum()) + 2 * int((f <= i / FPS).sum())) for i in range(n)]; rec.save(24, A=A, full=FULL, boom=BOOM); assert (A[:, 6] - A[:, 5] > np.array(FLY)[A[:, 0].astype(int)] * .8).all(); print("искр", 3 ** G, "сложились к", round(FULL, 2), "все лопнули", round(BOOM, 2), "итог", int(rec.rows[-1]["cnt"]))


@njit(cache=True)
def put(f, x, y, r, g, b):
    """Точка света (прибавляется), ровно по дробному месту."""
    x -= .5; y -= .5; i, j = int(math.floor(x)), int(math.floor(y)); u, v = x - i, y - j
    for q in range(2):
        for p in range(2):
            if 0 <= j + q < f.shape[0] and 0 <= i + p < f.shape[1]: w = (u if p else 1 - u) * (v if q else 1 - v); f[j + q, i + p, 0] += r * w; f[j + q, i + p, 1] += g * w; f[j + q, i + p, 2] += b * w


@njit(cache=True)
def glow(f, x, y, rad, r, g, b, k):
    """Мягкий огонёк: яркая середина и быстро гаснущий край."""
    for j in range(max(0, int(y - rad)), min(f.shape[0], int(y + rad) + 1)):
        for i in range(max(0, int(x - rad)), min(f.shape[1], int(x + rad) + 1)):
            d = ((i + .5 - x) ** 2 + (j + .5 - y) ** 2) / (rad * rad)
            if d < 1: w = (1 - d) ** 3 * k; f[j, i, 0] += r * w; f[j, i, 1] += g * w; f[j, i, 2] += b * w


@njit(cache=True)
def flight(f, A, Cl, FLY, t, G, boom, sw):
    """Искры, следы за ними и мерцание на месте."""
    E = 1 - math.exp(-4.0)
    for i in range(len(A)):
        g = int(A[i, 0]); t0, t1 = A[i, 5], A[i, 6]
        if t < t0: continue
        d = FLY[g]; fade = 1.0 if t < t1 else 1 - (t - t1) / .50
        if fade <= 0: continue
        dx, dy = A[i, 3] - A[i, 1], A[i, 4] - A[i, 2]; L = math.hypot(dx, dy); u = min(1.0, (t - t0) / d); ub = max(0.0, u - (.90 if g < 4 else .75)); r, gg, b = Cl[i, 0], Cl[i, 1], Cl[i, 2]; n = max(3, int(L * (u - ub) * 1.6) + 3); w = (1.9 if g == 1 else 1.55 if g == 2 else 1.2 if g == 3 else .85 if g < 6 else .5) * fade; tail = 1 - max(0.0, (t - t0 - d) / .45)
        if tail > 0 and t < t1 + .4:
            for q in range(n):
                v = q / (n - 1); s = ub + (u - ub) * v; e = (1 - math.exp(-4 * s)) / E; x = A[i, 1] + dx * e; y = A[i, 2] + dy * e - .10 * L * math.sin(math.pi * s); a = w * tail * v * v * (1.1 if g < 5 else .9)
                put(f, x, y, r * a, gg * a, b * a)
                if g < 5: glow(f, x, y, (7.0, 5.6, 4.2, 3.0)[g - 1] * (.35 + .65 * v), r, gg, b, .34 * w * tail * v)
        if t < t1:
            e = (1 - math.exp(-4 * u)) / E; x = A[i, 1] + dx * e; y = A[i, 2] + dy * e - .10 * L * math.sin(math.pi * u); z = .78 + .22 * math.sin(31 * t + i * 2.4); k = z * (1.0 if u < 1 else .92); rad = (46.0, 36.0, 25.0, 17.0, 11.0, 7.4, 5.2, 3.9)[g - 1]
            if g == G and u >= 1: s = sw - (y - 90) / 800; k *= 1 + 1.5 * math.exp(-(s * 9) ** 2)
            glow(f, x, y, rad, r, gg, b, k * .95); glow(f, x, y, rad * .42, 255.0, 250.0, 235.0, k * .9)


@njit(cache=True)
def flashes(f, X, Y, U, R_, C_):
    for i in range(len(X)): k = 1 - U[i]; glow(f, X[i], Y[i], R_[i] * (.55 + .45 * U[i]), C_[i, 0], C_[i, 1], C_[i, 2], .85 * k * k); glow(f, X[i], Y[i], R_[i] * .34, 255.0, 250.0, 238.0, 1.1 * k ** 3)


@njit(cache=True)
def rain(f, P, V, L, T0, C_, S, t, k, g, amp, step, fat):
    """Последний залп: сопротивление воздуха, тяжесть, мерцание перед концом."""
    for i in range(len(P)):
        u = t - T0[i]
        if u < 0 or u > L[i]: continue
        a = 1 - u / L[i]; fl = 1.0 if a > .45 else (1.35 if math.sin(47 * u + S[i]) > .15 else .20); a = min(1.0, 2.6 * a) * fl * amp
        for q in range(9):
            s = max(0.0, u - q * step); e = (1 - math.exp(-k * s)) / k; x = P[i, 0] + V[i, 0] * e; y = P[i, 1] + V[i, 1] * e + g * (s - e) / k; w = a * (1 - q / 9.0) ** 1.5; h = max(0.0, 1 - u * 2.6) * .8
            put(f, x, y, (C_[i, 0] + (255 - C_[i, 0]) * h) * w, (C_[i, 1] + (250 - C_[i, 1]) * h) * w, (C_[i, 2] + (235 - C_[i, 2]) * h) * w)
            if q < 4: put(f, x + .8, y + .2, C_[i, 0] * w * fat, C_[i, 1] * w * fat, C_[i, 2] * w * fat); put(f, x + .2, y - .8, C_[i, 0] * w * fat, C_[i, 1] * w * fat, C_[i, 2] * w * fat)


@njit(cache=True)
def dust(f, X, Y, VX, T0, L, C_, t):
    """Золотая пыль сыплется со следов."""
    for i in range(len(X)):
        u = t - T0[i]
        if 0 < u < L[i]: a = (1 - u / L[i]) * (.55 + .45 * math.sin(60 * u + i)); e = (1 - math.exp(-2.6 * u)) / 2.6; x = X[i] + VX[i] * e; y = Y[i] + 330 * (u - e) / 2.6; put(f, x, y, C_[i, 0] * a, C_[i, 1] * a, C_[i, 2] * a); put(f, x, y - 1.0, C_[i, 0] * a * .5, C_[i, 1] * a * .5, C_[i, 2] * a * .5)


class Scene(Fast):
    NO = 24; ROWS = [[("EVERY SPARK", WHITE)], [("BURSTS INTO 3.", WHITE)], [("WHAT WILL", WHITE)], [("THEY DRAW?", RED)]]; LABEL = "SPARKS"; SIZE = 82; EVERY = 3

    def setup(s):
        A = s.z["A"]; s.A = A; d = A[:, 3:5] - C; hue = (np.arctan2(d[:, 1], d[:, 0]) / (2 * math.pi) + .30) % 1; far = np.clip(np.hypot(*d.T) / (.5 * RO), 0, 1); c = hue_rgb(hue).astype(float); s.C = c * (.55 + .45 * far)[:, None] + np.array([255, 214, 120.0]) * (1 - far)[:, None] * .45; s.last(float(s.z["full"]) - .05, "A PERFECT TRIANGLE!"); q = np.random.default_rng(24); F = A[A[:, 0] == G]; m = len(F); a = np.repeat(q.uniform(0, 6.283, m), 3) + np.tile([0, 2.0944, 4.1888], m) + q.normal(0, .25, 3 * m); v = 330 * q.uniform(.25, 1.25, 3 * m) ** .8; out = np.repeat(F[:, 3:5] - C, 3, 0); s.P = np.repeat(F[:, 3:5], 3, 0); s.V = np.c_[np.cos(a) * v, np.sin(a) * v] + out * .85 + (0, -150); s.L = q.uniform(2.0, 4.1, 3 * m); s.T = np.repeat(F[:, 6], 3) + q.uniform(0, .03, 3 * m); s.RC = np.repeat(s.C[A[:, 0] == G], 3, 0); s.S = q.uniform(0, 6.28, 3 * m)
        b = np.vstack([[0, *C, *C, 0, BASE[0]], A[A[:, 0] <= 5]]); bc = np.vstack([[255, 206, 110.0], s.C[A[:, 0] <= 5]]); K = []                      # пышный бутон вокруг каждого взрыва первых поколений
        for w, c0 in zip(b, bc): g = int(w[0]); k = (150, 84, 44, 22, 10, 5)[g]; a = q.uniform(0, 6.283, k); v = RO / 2 ** (g + 1) * 2.9 * q.uniform(.45, 1.1, k) ** .5; K.append(np.c_[np.tile(w[3:5], (k, 1)), np.cos(a) * v, np.sin(a) * v, q.uniform(.45, 1.05, k), np.full(k, w[6]), np.tile(c0, (k, 1)) * q.uniform(.7, 1, (k, 1)), q.uniform(0, 6.28, k)])
        s.K = np.vstack(K); D = []
        for i in np.flatnonzero(A[:, 0] <= 4):                                       # пыль со следов первых поколений
            g, x0, y0, x1, y1, t0, t1 = A[i]; k = (46, 26, 14, 7)[int(g) - 1]; u = q.uniform(.02, .95, k); e = (1 - np.exp(-4 * u)) / (1 - math.exp(-4)); L = math.hypot(x1 - x0, y1 - y0); D.append(np.c_[x0 + (x1 - x0) * e + q.normal(0, 2, k), y0 + (y1 - y0) * e - .10 * L * np.sin(np.pi * u), q.normal(0, 26, k), t0 + u * FLY[int(g)], q.uniform(.6, 1.5, k), np.tile(s.C[i] * .62 + np.array([255, 190, 90]) * .30, (k, 1))])
        u = q.uniform(-.9, 1, 150); y = np.array([s.rocket(BASE[0] * w)[1] for w in u]); D.append(np.c_[C[0] + q.normal(0, 3, 150), y, q.normal(0, 34, 150), u * BASE[0], q.uniform(.5, 1.2, 150), np.tile([255, 196, 96.0], (150, 1))]); s.D = np.vstack(D)

    def rocket(s, t): u = t / BASE[0]; return C[0] + 5 * math.sin(4 * u), C[1] + 372 * (1 - u) ** 1.75 if u < 1 else C[1]

    def draw(s, f, i, t):
        D = s.D; dust(f, D[:, 0], D[:, 1], D[:, 2], D[:, 3], D[:, 4], D[:, 5:8], t); A = s.A
        if t < BASE[0]:
            for q in range(60): w = t - q * .006; x, y = s.rocket(max(-.6, w)); k = (1 - q / 60) ** 2; glow(f, x, y, 3.0 + 5 * k, 255.0, 190.0, 90.0, .42 * k)
            x, y = s.rocket(t); glow(f, x, y, 34, 255.0, 190.0, 90.0, .8); glow(f, x, y, 11, 255.0, 252.0, 240.0, 1.4)
        K = s.K; rain(f, K[:, :2], K[:, 2:4], K[:, 4], K[:, 5], K[:, 6:9], K[:, 9], t, 3.0, 230.0, 1.0, .016, .55); flight(f, A, s.C, np.array(FLY), t, G, BOOM, (t - FULL + .05) / .55 if t > FULL - .1 else -9.0)
        n = [(C[0], C[1], (t - BASE[0]) / .34, 260.0, (255, 214, 130))] if 0 <= t - BASE[0] < .34 else []; b = A[(A[:, 0] < G) & (t >= A[:, 6]) & (t < A[:, 6] + .26)]; g = b[:, 0].astype(int); X = np.r_[[q[0] for q in n], b[:, 3]]; Y = np.r_[[q[1] for q in n], b[:, 4]]; U = np.r_[[q[2] for q in n], (t - b[:, 6]) / .26]; r = np.r_[[q[3] for q in n], np.array([0, 150, 100, 66, 42, 27, 17, 11.0])[g]]; c = np.vstack([np.array([q[4] for q in n], float).reshape(-1, 3), s.C[(A[:, 0] < G) & (t >= A[:, 6]) & (t < A[:, 6] + .26)]])
        if len(X): flashes(f, X.astype(float), Y.astype(float), U.astype(float), r.astype(float), c)
        u = t - BOOM
        if u > 0: rain(f, s.P, s.V, s.L, s.T, s.RC, s.S, t, 1.55, 250.0, 1.35, .017, .75); 0 < u < .55 and glow(f, C[0], C[1], 900.0, 255.0, 225.0, 170.0, .50 * (1 - u / .55) ** 2)
        np.minimum(f, 255, out=f)


PAIRS = [(0, 1.3), (0, 5.4), (0, 9.0), (0, 12.6), (0, 14.2)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
