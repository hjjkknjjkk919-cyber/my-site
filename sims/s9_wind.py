"""s2d09 «Ветер»: какая форма не оставляет вихрей? Настоящий расчёт воздуха (решётка Больцмана D2Q9, Re ≈ 160): за шаром и квадратом бегут вихри Кармана, за каплей — ни одного.
Цветные линии — дым из 44 трубочек, как в аэродинамической трубе; каждую точку дыма несёт посчитанный поток.
python3 s9_wind.py sim | sheet | render"""
import math
import numpy as np
from numba import njit
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, W, MX, WHITE, RED, YELLOW, Fast, Rec, Log, main, segs, cells, hues, io, dot, rings, shine, say, line

SPEC = dict(tag="s9_wind", idea="аэродинамическая труба с дымом; слова пользователя «линии»; настоящая вихревая дорожка Кармана")
CELL = 4.0; X0, Y0 = 768.0, 70.0; NX, NY = 290, 214; U = .12; NU = .12 * 25 / 165; SUB = 17; NL = 44; BX, BY = 1000.0, Y0 + NY * 2.0; T1, T2, TE = 6.6, 12.6, 19.6; YEL = (255, 219, 71)
CXS = np.array([0, 1, 0, -1, 0, 1, -1, -1, 1]); CYS = np.array([0, 0, 1, 0, -1, 1, 1, -1, -1]); WS = np.array([4 / 9] + [1 / 9] * 4 + [1 / 36] * 4); OP = np.array([0, 3, 4, 1, 2, 7, 8, 5, 6])


def body(kind, n=160):
    """Контур: 0 шар, 1 квадрат, 2 капля (крыло без подъёмной силы)."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    if kind == 0: return np.stack([BX + 52 * np.cos(a), BY + 52 * np.sin(a)], 1)
    if kind == 1: c, s = np.cos(a), np.sin(a); k = 50 / np.maximum(np.abs(c), np.abs(s)); return np.stack([BX + k * c, BY + k * s], 1)
    x = (1 - np.cos(a)) / 2; y = 5 * .28 * (.2969 * np.sqrt(x) - .1260 * x - .3516 * x ** 2 + .2843 * x ** 3 - .1036 * x ** 4) * np.where(a < np.pi, 1, -1); return np.stack([BX - 72 + 330 * x, BY + 330 * y], 1)


def shape_at(t):
    a, b, c = body(0), body(1), body(2); c = np.roll(c[::-1], 1 + len(c) // 2, 0); k = io((t - T1) / .45); q = io((t - T2) / .6); P = a * (1 - k) + b * k; return P * (1 - q) + c * q


@njit(cache=True)
def inside(P, x, y):
    c = False; n = len(P); j = n - 1
    for i in range(n):
        if (P[i, 1] > y) != (P[j, 1] > y) and x < (P[j, 0] - P[i, 0]) * (y - P[i, 1]) / (P[j, 1] - P[i, 1]) + P[i, 0]: c = not c
        j = i
    return c


@njit(cache=True)
def solid(P): S = np.zeros((NY, NX), np.bool_); return fill(S, P)


@njit(cache=True)
def fill(S, P):
    for y in range(NY):
        for x in range(NX): S[y, x] = inside(P, X0 + (x + .5) * CELL, Y0 + (y + .5) * CELL)
    return S


@njit(cache=True, fastmath=True)
def step(F, G_, S, UX, UY, n, CXS, CYS, WS, OP):
    for _ in range(n):
        for y in range(NY):
            for x in range(NX):
                if S[y, x]: UX[y, x] = 0.0; UY[y, x] = 0.0; continue
                r = 0.0; ux = 0.0; uy = 0.0
                for q in range(9):
                    a, b = x - CXS[q], y - CYS[q]
                    if a < 0 or b < 0 or b >= NY: v = WS[q] * (1 + 3 * CXS[q] * U + 4.5 * (CXS[q] * U) ** 2 - 1.5 * U * U)
                    elif a >= NX: v = F[q, b, NX - 1]
                    elif S[b, a]: v = F[OP[q], y, x]
                    else: v = F[q, b, a]
                    G_[q, y, x] = v; r += v; ux += v * CXS[q]; uy += v * CYS[q]
                ux /= r; uy /= r; UX[y, x] = ux; UY[y, x] = uy; uu = 1.5 * (ux * ux + uy * uy); pxx = 0.0; pyy = 0.0; pxy = 0.0
                for q in range(9): cu = 3 * (CXS[q] * ux + CYS[q] * uy); e = WS[q] * r * (1 + cu + .5 * cu * cu - uu); d = G_[q, y, x] - e; pxx += d * CXS[q] * CXS[q]; pyy += d * CYS[q] * CYS[q]; pxy += d * CXS[q] * CYS[q]
                t0 = 3 * NU + .5; Qn = math.sqrt(pxx * pxx + pyy * pyy + 2 * pxy * pxy); tau = .5 * (t0 + math.sqrt(t0 * t0 + 18 * 1.4142 * .012 * Qn / r)); w = 1 / tau
                for q in range(9): cu = 3 * (CXS[q] * ux + CYS[q] * uy); e = WS[q] * r * (1 + cu + .5 * cu * cu - uu); G_[q, y, x] += w * (e - G_[q, y, x])
        F, G_ = G_, F
    return F, G_


@njit(cache=True)
def carry(P, n, UX, UY, k):
    """Дым летит вместе с воздухом: k шагов решётки за раз, два полушага."""
    for l in range(P.shape[0]):
        for i in range(n[l]):
            x, y = P[l, i, 0], P[l, i, 1]
            for _ in range(2):
                a = min(max((x - X0) / CELL - .5, 0.0), NX - 1.001); b = min(max((y - Y0) / CELL - .5, 0.0), NY - 1.001); u, v = int(a), int(b); a -= u; b -= v
                w = UX[v, u] * (1 - a) * (1 - b) + UX[v, u + 1] * a * (1 - b) + UX[v + 1, u] * (1 - a) * b + UX[v + 1, u + 1] * a * b; z = UY[v, u] * (1 - a) * (1 - b) + UY[v, u + 1] * a * (1 - b) + UY[v + 1, u] * (1 - a) * b + UY[v + 1, u + 1] * a * b
                x += w * CELL * k / 2; y += z * CELL * k / 2
            P[l, i, 0] = x; P[l, i, 1] = y


def sim():
    Fq = np.zeros((9, NY, NX)); uu = 1.5 * U * U
    for q in range(9): cu = 3 * CXS[q] * U; Fq[q] = WS[q] * (1 + cu + .5 * cu * cu - uu)
    G_ = Fq.copy(); UX, UY = np.full((NY, NX), U), np.zeros((NY, NX)); S = solid(shape_at(0)); Fq[:, 90:120, 60:] *= 1.02; y = Y0 + (np.arange(NL) + .5) * NY * CELL / NL; CAP = 760; P = np.zeros((NL, CAP, 2)); n = np.zeros(NL, np.int64); pre = 420; F = int(TE * FPS); O, NN, B_, pv = [], [], [], []; cnt = 0; sg = 0; last = -99; c = []; pk = 0.0; L = Log()
    for f in range(-pre, F):
        t = max(0.0, f / FPS)
        if t > T1 - .1 and t < T1 + .7 or t > T2 - .1 and t < T2 + .8:
            S2 = solid(shape_at(t)); new = S & ~S2
            for q in range(9): Fq[q][new] = WS[q]
            S = S2
        Fq, G_ = step(Fq, G_, S, UX, UY, SUB, CXS, CYS, WS, OP); carry(P, n, UX, UY, SUB); P[:, 1:] = P[:, :-1].copy(); P[:, 0, 0] = X0; P[:, 0, 1] = y; n = np.minimum(n + 1, CAP)
        if f < 0: continue
        v = float(UY[NY // 2 - 1:NY // 2 + 1, int((BX + 250 - X0) / CELL)].mean()) / U; pv.append(v)
        if abs(v) > .16 and np.sign(v) != sg and f - last > 8: sg = np.sign(v); last = f; cnt += 1; L(t, 0, BX + 250, min(1, abs(v)), sg)
        c.append(cnt); O.append(P[:, ::2].astype(np.float32).copy() if False else P.astype(np.float32).copy()); NN.append(n.copy())
    pv = np.array(pv); print("вихрей", cnt, "к 6.6 с", c[int(T1 * 60)], "к 12.6", c[int(T2 * 60)], "к 14.5", c[int(14.5 * 60)], "размах за каплей в конце", round(float(np.abs(pv[-120:]).max()), 3), "наибольшая скорость", round(float(np.hypot(UX, UY).max()), 3)); O = np.array(O); m = max(int(((O[-1, l, :, 0] < X0 + NX * CELL) & (np.arange(CAP) < NN[-1][l])).sum()) for l in range(NL)); [L(v, 1, BX, 1, k) for k, v in enumerate((T1, T2))]
    rec = Rec(); [rec.shot(cnt=v) for v in c]; rec.save(15, O=O.astype(np.float32), n=np.array(NN), ev=L.arr()); print("точек на линию", m, O.nbytes // 10 ** 6, "МБ")


def smooth(d, ok):
    """Насколько каждый отрезок струйки похож на гладкую линию (1) или на ломаную палку (0): длинный отрезок, у которого сосед резко повёрнут или пропал, гаснет."""
    ln = np.hypot(d[..., 0], d[..., 1]); u = d / np.maximum(ln, 1e-6)[..., None]; c = (u[:, :-1] * u[:, 1:]).sum(-1); c = np.where(ok[:, :-1] & ok[:, 1:], c, -1.0); L = np.ones(ln.shape); R = np.ones(ln.shape); L[:, 1:] = c; R[:, :-1] = c
    return np.maximum(np.clip((np.minimum(L, R) - .45) / .35, 0, 1), np.clip((15 - ln) / 5, 0, 1))


class Scene(Fast):
    NO = 15; ROWS = [[("WIND HITS", WHITE)], [("3 SHAPES.", YEL)], [("WHICH ONE LEAVES", WHITE)], [("NO SWIRLS?", RED)]]; LABEL = "SWIRLS"; SIZE = 80; EVERY = 1

    def setup(s): s.C = hues(np.linspace(0, .86, NL)); s.last(T2 + 3.6, "THE WING!")

    def draw(s, f, i, t):
        O = s.z["O"][i].astype(float); n = s.z["n"][i]; k = np.arange(O.shape[1] - 1)[None]; a, b = O[:, :-1], O[:, 1:]; ok = (k < (n[:, None] - 1)) & (a[..., 0] < X0 + NX * CELL + 6) & (np.hypot(*(b - a).transpose(2, 0, 1)) < 90); w = smooth(b - a, ok); l, j = np.nonzero(ok & (w > .02)); S = np.hstack([a[l, j], b[l, j]]); ln = np.hypot(S[:, 2] - S[:, 0], S[:, 3] - S[:, 1]); segs(f, S, np.clip(7.2 * (8.2 / np.maximum(ln, 3.0)) ** .35, 2.6, 8.4), s.C[l], .92 * w[l, j])
        z = np.zeros((2,) + O.shape[:2]); z[0, :, :-1] = z[1, :, 1:] = np.where(ok, w, 0); u = z.max(0); q = (np.arange(O.shape[1])[None] < n[:, None]) & (O[..., 0] > X0 + 2) & (O[..., 0] < X0 + NX * CELL) & (u < .98); l, j = np.nonzero(q)
        if len(l): disc(f, O[l, j, 0], O[l, j, 1], np.zeros(len(l)), np.full(len(l), 3.0), s.C[l], .92 * (1 - u[l, j]))      # в завихрении дым рвётся на точки, а не на прямые палки
        P = shape_at(t); m = len(P); c = P.mean(0); V = np.stack([np.broadcast_to(c, P.shape), P, np.roll(P, -1, 0)], 1).reshape(-1, 2)
        if t < T2: cells(f, P, [0, m], (250, 250, 250)) if t >= T1 + .45 or t < T1 else cells(f, V, np.arange(m + 1) * 3, (250, 250, 250), 1.0, -.6)
        else: cells(f, V, np.arange(m + 1) * 3, (250, 250, 250), 1.0, -.6)
        for v, q, w in ((0.0, T1, "BALL"), (T1, T2, "SQUARE"), (T2, 99, "WING")): say(f, w, MX, 1010, 58, WHITE, float(np.clip(min((t - v) / .2, (q - t) / .15), 0, 1)))


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
