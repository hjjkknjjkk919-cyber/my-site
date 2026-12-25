"""s2d06 №21 «Сто маятников»: на экране будто один двойной маятник, а их сто, и соседи отличаются на 0,0001°. Откуда: Lull Loops rf8lQc8Zzkc, 7:23–7:48 (двойные маятники, веер).
С кадров снято: двойной маятник на чёрном, сначала линия одна, через несколько секунд она расходится радужным веером, в углу идёт число. Своё: вопрос-обман («видишь один — их сто»), вместо секунд счётчик показывает, на сколько градусов уже разошлись первый и последний, — видно, как растёт ошибка: 0,01° → 0,1° → 1° → 180°; за каждым грузиком шёлковая нитка. В конце стержни отпускают, и сто шариков падают кучкой: их правда сто.
Уравнения двойного маятника считаются точно (Рунге — Кутта 4, 40 шагов на кадр), никакой подмены.
python3 s6_chaos.py search | sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math, sys
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, H, W, Fast, Rec, main, circle, dot, cl, hue_rgb, near, push, settle, splat

SPEC = dict(tag="s6_chaos", ref="Lull Loops rf8lQc8Zzkc, двойные маятники, 7:23–7:48")
C0 = np.array([1235.0, 540.0]); RI = 486.0; N = 100; L1, L2 = 226.0, 226.0; STEP = 1e-4; RB = 12.0; CUT = 17.7


@njit(cache=True)
def acc(a, b, u, v, g):
    """Ускорения двух звеньев (равные грузики, равные стержни); углы от вертикали вниз."""
    d = a - b; c, s = math.cos(d), math.sin(d); q = 2 - c * c
    return (-g * 2 * math.sin(a) + g * math.sin(b) * c - s * (v * v + u * u * c)) / q, (2 * s * u * u + 2 * g * math.sin(a) * c - 2 * g * math.sin(b) + s * c * v * v) / q


@njit(cache=True)
def go(Y, g, h, sub):
    for i in range(Y.shape[0]):
        a, b, u, v = Y[i]
        for q in range(sub):
            k1a, k1b = acc(a, b, u, v, g); a2, b2, u2, v2 = a + h / 2 * u, b + h / 2 * v, u + h / 2 * k1a, v + h / 2 * k1b; k2a, k2b = acc(a2, b2, u2, v2, g); a3, b3, u3, v3 = a + h / 2 * u2, b + h / 2 * v2, u + h / 2 * k2a, v + h / 2 * k2b; k3a, k3b = acc(a3, b3, u3, v3, g); a4, b4, u4, v4 = a + h * u3, b + h * v3, u + h * k3a, v + h * k3b; k4a, k4b = acc(a4, b4, u4, v4, g)
            a += h / 6 * (u + 2 * u2 + 2 * u3 + u4); b += h / 6 * (v + 2 * v2 + 2 * v3 + v4); u += h / 6 * (k1a + 2 * k2a + 2 * k3a + k4a); v += h / 6 * (k1b + 2 * k2b + 2 * k3b + k4b)
        Y[i, 0], Y[i, 1], Y[i, 2], Y[i, 3] = a, b, u, v


def spin(a0, b0, g, dur): Y = np.zeros((N, 4)); Y[:, 0] = math.radians(a0) + np.radians(STEP) * np.arange(N); Y[:, 1] = math.radians(b0); O = []; [(O.append(Y.copy()), go(Y, g, 1 / FPS / 40, 40)) for _ in range(int(dur * FPS))]; return np.array(O)


def spread(O): d = np.degrees(np.abs(O[:, :, :2] - O[:, :1, :2])).max(2); return np.minimum(180, d.max(1))


def info(O):
    s = spread(O); at = lambda v: round(float(np.argmax(s >= v)) / FPS, 1) if s.max() >= v else None; v = np.abs(np.diff(np.concatenate([L1 * np.sin(O[:, :, 0]) + L2 * np.sin(O[:, :, 1]), L1 * np.cos(O[:, :, 0]) + L2 * np.cos(O[:, :, 1])], 1), axis=0)).max(); return [at(q) for q in (.1, 1, 5, 20, 90, 180)], round(float(v))


def one(a): return a, info(spin(*a, 14))


def search():
    from multiprocessing import Pool
    with Pool(4) as p: R = p.map(one, [(a, b, g) for a in range(96, 178, 9) for b in (-60, 0, 45, 90, 135, 170) for g in (13.0, 17.0)])
    for a, (T, v) in R:
        if T[1] and T[4] and 4.6 < T[1] < 7.5 and T[4] - T[1] < 4.0: print(a, "разошлись на 0,1/1/5/20/90/180° в", T, "шаг", v)


@njit(cache=True)
def fall(P, V, R, on, st, t, h, sub, hits, nh):
    """Стержни отпустили: обычные шарики в круге."""
    n = len(P)
    for q in range(sub):
        Q = P.copy(); K = np.zeros(n, np.int64); N_ = np.zeros((n, 2)); W_ = np.ones(n)
        for i in range(n): V[i, 1] += 1500.0 * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        I, J, rm = near(P, R, on, n, .10)
        for k in range(5):
            push(P, R, I, J, 3.0, W_)
            for i in range(n):
                d = math.hypot(P[i, 0], P[i, 1])
                if d > 486.0 - R[i]: x, y = P[i, 0] / d, P[i, 1] / d; P[i, 0] = x * (486.0 - R[i]); P[i, 1] = y * (486.0 - R[i]); N_[i, 0] = -x; N_[i, 1] = -y; K[i] = 1
        nh = settle(P, V, Q, K, N_, on, st, n, h, .9992, .42, 14.0, 1500.0, 2600.0, hits, nh, t + q * h, 90.0)
    return nh


def sim(a0=96.0, b0=170.0, g=11.5, dur=21.6):
    O = spin(a0, b0, g, CUT + .02); s = np.maximum.accumulate(spread(O)); print("миги", info(O), "оторвались в", CUT); X = np.stack([L1 * np.sin(O[..., 0]) + L2 * np.sin(O[..., 1]), L1 * np.cos(O[..., 0]) + L2 * np.cos(O[..., 1])], 2); m = len(O); R = np.full(N, RB); on = np.ones(N, np.bool_); st = np.zeros(N, np.int64); hits = np.zeros((20000, 6)); nh = 0; P, V = X[-1].copy(), (X[-1] - X[-2]) * FPS; rec = Rec()
    for i in range(int(dur * FPS)):
        if i >= m: nh = fall(P, V, R, on, st, i / FPS, 1 / FPS / 6, 6, hits, nh)
        rec.shot((X[i] if i < m else P) + C0, R, on, cnt=round(float(min(180.0, s[min(i, m - 1)])) * 1e4))
    rec.save(21, A=O.astype(np.float32), end=float(np.argmax(s >= 179.9)) / FPS, cut=(m - 1) / FPS, hits=hits[:nh])


@njit(cache=True)
def lines(dst, X0, Y0, X1, Y1, C, A, w):
    """Тонкие отрезки, свет складывается: где нити сошлись — ярче и белее."""
    for i in range(len(X0)):
        ax, ay, bx, by = X0[i], Y0[i], X1[i], Y1[i]; dx, dy = bx - ax, by - ay; q = dx * dx + dy * dy + 1e-9
        for y in range(max(0, int(min(ay, by) - w - 1)), min(dst.shape[0], int(max(ay, by) + w + 2))):
            xa, xb = min(ax, bx) - w - 1, max(ax, bx) + w + 2
            if abs(dy) > 1.0:                                                           # только узкая полоса вокруг отрезка
                t0, t1 = (y - .5 - w - 1 - ay) / dy, (y + 1.5 + w + 1 - ay) / dy; t0, t1 = min(t0, t1), max(t0, t1); t0, t1 = max(0.0, t0), min(1.0, t1); xa = max(xa, min(ax + dx * t0, ax + dx * t1) - w - 2); xb = min(xb, max(ax + dx * t0, ax + dx * t1) + w + 2)
            for x in range(max(0, int(xa)), min(dst.shape[1], int(xb) + 1)):
                px, py = x + .5 - ax, y + .5 - ay; t = cl((px * dx + py * dy) / q); k = cl(w / 2 + .5 - math.hypot(px - dx * t, py - dy * t)) * A[i]
                if k > 0: dst[y, x, 0] += C[i, 0] * k; dst[y, x, 1] += C[i, 1] * k; dst[y, x, 2] += C[i, 2] * k


class Scene(Fast):
    NO = 21; ROWS = [[("YOU SEE ONE.", WHITE)], [("THERE ARE", WHITE)], [("100.", RED)], [("WATCH THE GAP.", WHITE)]]; LABEL = "APART"; SIZE = 88; EVERY = 1; fmt = staticmethod(lambda v: f"{v / 1e4:.2f}°" if v < 1e5 else f"{v / 1e4:.0f}°")

    def setup(s): a = s.z["A"][..., 0].astype(float), s.z["A"][..., 1].astype(float); s.x1, s.y1 = C0[0] + L1 * np.sin(a[0]), C0[1] + L1 * np.cos(a[0]); s.x2, s.y2 = s.x1 + L2 * np.sin(a[1]), s.y1 + L2 * np.cos(a[1]); s.C = hue_rgb((.98 + .80 * np.arange(N) / N) % 1).astype(float); s.m = len(s.x1); s.last(float(s.z["end"]) + .05, "CHAOS!")

    def draw(s, f, i, t):
        g = np.zeros_like(f); e = min(i, s.m - 1); d = np.hypot(s.x2[e] - s.x2[e][0], s.y2[e] - s.y2[e][0]); k, wide = (float(np.clip(d.max() / 160, 0, 1)), float(np.clip(d.mean() / 220, 0, 1))) if i < s.m else (1.0, 1.0); off = max(0, i - s.m + 1)                       # пока все вместе, сто слоёв не должны слиться в белый
        for q in range(off, 46):
            j = i - q
            if j < 1: break
            a = (1 - q / 46) ** 1.4 * (.030 + .20 * k + .30 * wide); lines(g, s.x2[j - 1], s.y2[j - 1], s.x2[j], s.y2[j], s.C, np.full(N, a), 2.2)
        b = 1 - off / 9                                                              # отпустили: стержни гаснут за 0,15 с
        if b > 0: O = np.full(N, C0[0]), np.full(N, C0[1]); a = np.full(N, (.016 + .062 * k + .035 * wide) * b); lines(g, O[0], O[1], s.x1[e], s.y1[e], s.C * .5 + 120, a, 3.0); lines(g, s.x1[e], s.y1[e], s.x2[e], s.y2[e], s.C * .5 + 120, a, 3.0)
        m = np.maximum(g.max(2, keepdims=True), 1e-3); f += np.where(m > 235, g * 235 / m + np.minimum(20, (m - 235) * .06), g)                                                      # яркое не выгорает в белое, цвет остаётся
        if b > 0: [dot(f, s.x1[e, q], s.y1[e, q], 6.0, s.C[q] * .5 + 90, (.10 + .5 * k) * b) for q in range(N - 1, -1, -1)]
        p, r, I = s.at(i); splat(f, p[::-1, 0], p[::-1, 1], r[::-1], s.C[::-1].astype(np.float32)); dot(f, *C0, 11, (226, 230, 240)); dot(f, *C0, 5, (60, 66, 82)); circle(f, C0[0], C0[1], RI, 8.0, np.array(WHITE, float), 1.0)


PAIRS = [(444, .5), (449, 6.0), (453, 8.0), (457, 11.0), (460, 14.0), (463, 19.0)]
if __name__ == "__main__": search() if sys.argv[1] == "search" else main(SPEC, sim, Scene, PAIRS, __file__, 494.0)
