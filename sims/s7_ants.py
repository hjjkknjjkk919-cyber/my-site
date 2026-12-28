"""s2d07 №30 «Мост из муравьёв»: две живые цепочки свисают с веток, раскачиваются, как гимнасты, и растут на муравья. Когда они поймают друг друга, по мосту понесут кусок пиццы. Откуда: тема Vivid xPtsWexEtdw, «Ant Bridge», 6:30–7:03 (кадров самой сцены нет).
Своё: качаются сами — поджимаются внизу и вытягиваются по краям, как дети на качелях (настоящая физика раскачки); после сцепки цепь — тяжёлая верёвка, под пиццей она прогибается углом.
python3 s7_ants.py sim | find | sheet [сек…] | render"""
import math, sys
import cv2
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, OUT, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, burst, line, dot, stamp, io, cl

SPEC = dict(tag="s7_ants", idea="живой мост из муравьёв через пропасть: тема Vivid xPtsWexEtdw 6:30, кадров сцены нет")
XL, XR, YT = 980.0, 1690.0, 404.0; S0 = 22.5; G = 2300.0; END = 23.2; NM = 32; SUB = 8                                          # края веток, шаг цепи, тяжесть
CARRY = 172.0                                                                       # пицца идёт, px/с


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
        a = (3, 3, g.uniform(.34, .46), g.uniform(.34, .46), int(g.integers(19, 23)), int(g.integers(19, 23)), g.uniform(.18, .40), g.uniform(.18, .40), g.uniform(.05, .10), .10); f, miss, o, c = first(a)
        if f < 0: continue
        t = f / 60; near = [(round(q[0] / 60, 1), round(q[1])) for q in miss if q[1] < 130 and q[0] > 200]; dy = abs(o[f, 0, c[f, 0], 1] - o[f, 1, c[f, 1], 1]); R.append((abs(t - 12.0) + (0 if len(near) >= 2 else 3) + (0 if c[f].min() >= 19 else 2) - .3 * min(4, len(near)), round(t, 2), near[-5:], [round(float(v), 3) for v in a], c[f].tolist()))
    R.sort(key=lambda r: r[0]); print(len(R)); [print(r) for r in R[:12]]


if __name__ == "__main__" and sys.argv[1:2] == ["find"]: find(*sys.argv[2:])
