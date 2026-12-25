"""s2d04 №20 «Режь пополам»: брусок режут пополам 12 раз — и кусочков уже 4 096. Откуда: «Змея» 9rIpGvxLe84, 20-я механика, 7:31–7:53.
С кадров снято: квадрат делят то вдоль, то поперёк, между кусками щели, после каждого раза их вдвое больше: 2, 16, 128, 1 024, 4 096 через ≈ 1, 6, 11, 16, 19 с; разрезы идут всё чаще.
Своё: слоёный брусок мыла на доске и нож повара сверху: рубит полоску за полоской (1, 1, 2, 2, 4, 4 … 32 удара за проход), а в конце тем же ножом сгребает все 4 096 кубиков за край доски — настоящая куча с ударами и трением."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_20", ref="scratchpad/scan/sb/9rIpGvxLe84")
S = 690.0; LEV = 12; NC = 64; BL = 884.0; BO = 432.0; T0 = .28; P0, P1 = 1.66, 1.42; HOLD = .34; SUB = 6; SPREAD = 108.0
n_of = lambda k: 2 ** (k // 2)                                                  # разрезов на k-м шаге: 1, 1, 2, 2, 4, 4 …


def score():
    """Все удары ножа: время, шаг, вдоль (0 — вертикально, 1 — поперёк), номер линии сетки 64, место от середины бруска."""
    o = []; t = T0
    for k in range(LEV):
        n = n_of(k); d = min(.42, 1.03 / n) if n > 1 else 0; w = NC // (2 * n); L = [w * (2 * i + 1) for i in range(n)]; L = L[::-1] if (k // 2) % 2 else L
        for i, l in enumerate(L): o.append((t + i * d, k, k % 2, l, 0))
        t += P0 + (P1 - P0) * k / (LEV - 1)
    return np.array(o, float)


def gaps(E, t):
    """Щели на 63 возможных линиях по каждой оси: новая раскрывается с лёгким отскоком, старые сжимаются, чтобы весь брусок оставался в кадре."""
    G = np.zeros((2, NC)); cut = np.full((2, NC), 1e9)
    for q in E: cut[int(q[2]), int(q[3])] = q[0]
    for a in (0, 1):
        c = cut[a]; u = np.clip((t - c) / .15, 0, 9); w = np.where(t > c, 1 - np.exp(-u * 3.2) * np.cos(u * 3.0), 0); q = E[E[:, 2] == a]; N = 0.0
        for k in range(a, LEV, 2): e = q[q[:, 1] == k]; d = e[-1, 0] - e[0, 0] + .16; N += n_of(k) * float(np.clip((t - e[0, 0]) / d, 0, 1))
        G[a] = w * SPREAD / (N + 1) if N > 0 else 0
    return G


@njit(cache=True)
def sweep(P, V, R, bx, F, out, hits, tf):
    """Нож сгребает кубики: трение о доску, удары друг о друга; bx — где лезвие в каждом подшаге."""
    h = 1 / 60 / SUB; n = len(P); on = np.ones(n, np.bool_); W = np.ones(n); nh = 0; tf[:] = 1e9
    for f in range(F):
        out[f] = P
        for s in range(SUB):
            q = f * SUB + s; b, v = bx[q + 1], (bx[q + 1] - bx[q]) / h; Q = P.copy()
            for i in range(n): P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
            I, J, rm = near(P, R, on, n, .25)
            for k in range(7):
                push(P, R, I, J, 3.0, W)
                for i in range(n):
                    if on[i] and P[i, 0] < b + R[i]: P[i, 0] = b + R[i]
            for i in range(n):
                if not on[i]: continue
                dx, dy = P[i, 0] - Q[i, 0], P[i, 1] - Q[i, 1]; d = math.hypot(dx, dy)
                if d > 5.0: P[i, 0] = Q[i, 0] + dx / d * 5.0; P[i, 1] = Q[i, 1] + dy / d * 5.0
                w = math.hypot(V[i, 0], V[i, 1]); V[i, 0] = (P[i, 0] - Q[i, 0]) / h * .982; V[i, 1] = (P[i, 1] - Q[i, 1]) / h * .982
                if w < 25 and math.hypot(V[i, 0], V[i, 1]) > 60 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2] = f / 60 + s * h, P[i, 0], P[i, 1]; nh += 1
                if abs(P[i, 0] - 1235) > BO or abs(P[i, 1] - 540) > BO: on[i] = False; W[i] = 0; tf[i] = f / 60 + s * h      # за краем доски — падает вниз
    return nh


def grid(G):
    """Левый верхний угол каждой колонки и ряда."""
    c = S / NC; o = []
    for a in (0, 1): x = np.arange(NC) * c + np.cumsum(G[a]); w = S + G[a].sum(); o.append(x - w / 2 + (CX, CY)[a])
    return o


def sim():
    E = score(); end = E[-1, 0] + .16 + HOLD; c = S / NC; x, y = grid(gaps(E, end)); P = np.stack(np.meshgrid(x + c / 2, y + c / 2, indexing="ij"), -1).reshape(-1, 2); P += np.random.default_rng(2).normal(0, .25, P.shape); T = 2.35; F = int(T * 60); u = np.arange(F * SUB + 2) / (60 * SUB) / T; b0 = x[0] - 60; bx = b0 + (CX + BO + 34 - b0) * (.30 * u + .70 * u ** 2.0); out = np.zeros((F, NC * NC, 2)); H = np.zeros((40000, 3)); tf = np.zeros(NC * NC); nh = sweep(P, np.zeros_like(P), np.full(len(P), c * .56), bx, F, out, H, tf); tot = int((end + T) * 60); t = np.arange(tot) / 60
    k = np.searchsorted(E[:, 0], t, "right"); C = np.array([sum(q[2] == 0 for q in E[:i]) for i in range(len(E) + 1)]); cnt = (C[k] + 1) * (k - C[k] + 1); np.savez(OUT / "s20.npz", cnt=cnt, E=E, end=end, g=out.astype(np.float32), bx=bx[::SUB][:F], hits=H[:nh], tf=tf, done=E[-1, 0]); print("осталось на доске", int((tf > 1e8).sum()), "за правый край", int((out[-1][:, 0] > CX + BO).sum()), "последний упал", round(float(np.sort(tf)[-1]), 2)); print("кадров", tot, "=", round(tot / 60, 2), "последний разрез", round(E[-1, 0], 2), "| по 2 с:", cnt[::120], "ударов кубиков", nh)


LAY = np.array([(255, 92, 120), (255, 150, 74), (255, 212, 84), (120, 220, 130), (64, 206, 200), (84, 150, 255), (150, 112, 255), (236, 116, 214)], float)


@njit(cache=True)
def soap(dst, X, Y, WX, WY, C, A, rot, K):
    """Куски мыла: свет по верхнему и левому краю, тень по нижнему и правому."""
    for i in range(len(X)):
        cx, cy, hw, hh = X[i], Y[i], WX[i] / 2, WY[i] / 2; b = min(5.0, .22 * min(hw, hh) + .35); r = min(9.0, min(hw, hh) * .30); co, si = math.cos(rot[i]), math.sin(rot[i]); e = hw + hh if rot[i] != 0 else 0.0; ex, ey = (e, e) if rot[i] != 0 else (hw + 1, hh + 1)
        for y in range(max(0, int(cy - ey)), min(dst.shape[0], int(cy + ey) + 1)):
            for x in range(max(0, int(cx - ex)), min(dst.shape[1], int(cx + ex) + 1)):
                dx, dy = x + .5 - cx, y + .5 - cy; p, q = dx * co + dy * si, -dx * si + dy * co; qx, qy = abs(p) - hw + r, abs(q) - hh + r; d = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r; v = cl(.5 - d)
                if v <= 0: continue
                k = cl((d + b) / b); s = (-p / hw - q / hh) * .5; m = 1 + .30 * k * s + .05 * (-q / hh); w = .30 * k * max(0.0, s)
                mixp(dst, y, x, min(255.0, C[i, 0] * m + 255 * w), min(255.0, C[i, 1] * m + 255 * w), min(255.0, C[i, 2] * m + 255 * w), v * K[i])


class Scene(Fast):
    NO = 20; LABEL = "PIECES"; EVERY = 1; ROWS = [[("CUT IT IN HALF", WHITE)], [("12 TIMES.", WHITE)], [("HOW MANY", RED)], [("PIECES?", WHITE)]]

    def setup(s):
        s.E = s.z["E"]; s.fin = float(s.z["end"]); s.last(float(s.z["done"]) + .10, "JUST 12 CUTS!"); r = np.random.default_rng(6); s.sh = r.uniform(-1, 1, (NC, NC)); s.rot = r.normal(0, 1.1, NC * NC); s.cr = r.uniform(-1, 1, (len(s.E), 26, 4)); s.off = None; q = np.arange(NC); y = (q + .5) / NC * 8; i = np.minimum(7, y.astype(int)); s.base = LAY[i] * (1.03 - .10 * (y - i)[:, None])

    def tone(s): return s.base[None] * (1 + .045 * s.sh[..., None])

    def knife(s, f, cx, cy, a, lift):
        """Нож сверху: a — куда смотрит ручка (0 — вправо, π/2 — вниз); lift — насколько поднят."""
        u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); c = np.array([cx, cy]) - v * lift * 10; at = lambda p, q: c + u * p + v * q; h = BL / 2; w = 7 + 30 * lift; sh = np.array([10, 16]) * (.25 + lift)
        B = [at(-h, 2), at(-h + 26, -w * .5), at(-h + 90, -w), at(h, -w), at(h, 5), at(-h + 20, 5)]; shape(f, np.array(B) + sh, (0, 0, 0), a=.42 * (.4 + .6 * lift)); shape(f, B, (206, 214, 228), (150, 160, 182)); shape(f, [at(-h, 2), at(-h + 20, 6), at(h, 6), at(h, 2.2)], (255, 255, 255)); shape(f, [at(h, -w - 2), at(h + 16, -w - 2), at(h + 16, 9), at(h, 9)], (232, 196, 110))
        H = [at(h + 16, -w * .8 - 3), at(h + 60, -w * .8 - 7), at(h + 118, -w * .6 - 4), at(h + 126, 0), at(h + 118, 10), at(h + 60, 9), at(h + 16, 9)]; shape(f, H, (124, 62, 40), (88, 40, 28)); [dot(f, *at(h + p, 1 - w * .35), 3.4, (232, 196, 110)) for p in (38, 68, 98)]

    def pose(s, t):
        """Где нож: над следующей линией, на ударе опускается; между шагами поворачивается."""
        E = s.E; k = int(np.searchsorted(E[:, 0], t, "right")); x, y = grid(gaps(E, t)); c = S / NC; at = lambda q: ((x[int(q[3])] - .5 * gaps(E, t)[0][int(q[3])], CY, math.pi / 2) if q[2] == 0 else (CX, y[int(q[3])] - .5 * gaps(E, t)[1][int(q[3])], 0.0))
        if k == 0: q = E[0]; u = t / q[0]; X = at(q); return X[0] - 130 * (1 - ease(u)), X[1], X[2], max(0, 1 - max(0, (u - .55) / .45) ** 2)
        a = at(E[k - 1])
        if k == len(E): u = ease((t - E[-1, 0]) / .40); z = float(s.z["bx"][0]); e = max(0, 1 - (t - E[-1, 0]) / .06); return a[0] + (z - a[0]) * u, CY, a[2] + (math.pi / 2 - a[2]) * u, u * .9 * (1 - e)
        b = at(E[k]); t0, t1 = E[k - 1, 0], E[k, 0]; u = (t - t0) / (t1 - t0); w = ease((u - .12) / .70); z = min(1.0, (t1 - t0) / .5); l = math.sin(math.pi * min(1, u)) ** .7 * z; return a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w, a[2] + (b[2] - a[2]) * w, l

    def draw(s, f, i, t):
        c = S / NC; C = s.tone(); aura(f, CX, CY, BO + 8, BO + 8, 46.0, .20, 22.0); box(f, CX, CY, BO + 8, BO + 8, 46, (13, 14, 18), (9, 10, 13), 1.0, 8.0)
        if t < s.fin:
            E = s.E; G = gaps(E, t); x, y = grid(G); done = E[E[:, 0] <= t]; L = [np.unique(np.r_[0, done[done[:, 2] == a][:, 3], NC]).astype(int) for a in (0, 1)]; X, Y, WX, WY, K = [], [], [], [], []
            for a0, a1 in zip(L[0][:-1], L[0][1:]):
                for b0, b1 in zip(L[1][:-1], L[1][1:]): X.append(x[a0] + (a1 - a0) * c / 2); Y.append(y[b0] + (b1 - b0) * c / 2); WX.append((a1 - a0) * c); WY.append((b1 - b0) * c); K.append((a0, a1, b0, b1))
            s.bars(f, X, Y, WX, WY, K)
            for q, m in zip(E, s.cr):                                           # крошки из-под ножа
                u = (t - q[0]) / .55
                if 0 <= u < 1: n = 26 if q[1] < 6 else 12 if q[1] < 8 else 6; w = m[:n]; g = 60 * (1 - np.exp(-u * 4)) * w[:, 1]; l = w[:, 0] * S * .52; px, py = (x[int(q[3])] + g, CY + l) if q[2] == 0 else (CX + l, y[int(q[3])] + g); row = np.clip(((py - CY) / S + .5) * NC, 0, NC - 1).astype(int); chip(f, px, py, w[:, 2] * 3 + u * 5 * w[:, 3], 2.6 + 2.4 * np.abs(w[:, 3]), s.base[row] * .9 + 40, np.full(n, 1 - u ** 2))
            s.knife(f, *s.pose(t))
        else:
            j = min(len(s.z["g"]) - 1, int(round((t - s.fin) * 60))); P = s.z["g"][j].astype(float); d = np.hypot(*(P - s.z["g"][0]).T); u = np.clip((j / 60 - s.z["tf"]) / .42, 0, 1); rot = s.rot * np.minimum(1, d / 60) + 1e-9
            for on in ((u > 0) & (u < 1), u == 0): z = 1 / (1 + 1.3 * u[on] ** 2); soap(f, P[on, 0], P[on, 1], c * z, c * z, C.reshape(-1, 3)[on] * (1 - .55 * u[on, None]), 0, rot[on], (1 - u[on] ** 2))
            s.knife(f, float(s.z["bx"][j]) - 4, CY, math.pi / 2, .92)

    def bars(s, f, X, Y, WX, WY, K):
        """Крупный кусок — слоями: внутри него видны полосы мыла."""
        big = K[0][3] - K[0][2] > 8 or len(K) < 40
        if not big: q = np.array(K); mid = (q[:, 2] + q[:, 3]) // 2; soap(f, np.array(X), np.array(Y), np.array(WX), np.array(WY), s.base[np.minimum(NC - 1, mid)] * (1 + .045 * s.sh[q[:, 0], q[:, 2]])[:, None], 0, np.zeros(len(X)), np.ones(len(X))); return
        for x, y, w, h, k in zip(X, Y, WX, WY, K): layered(f, x, y, w, h, s.base[k[2]:k[3]])


@njit(cache=True)
def layered(dst, cx, cy, w, h, B):
    hw, hh = w / 2, h / 2; b = min(6.0, .22 * min(hw, hh) + .35); r = min(10.0, min(hw, hh) * .30); n = len(B)
    for y in range(max(0, int(cy - hh - 1)), min(dst.shape[0], int(cy + hh + 2))):
        u = (y + .5 - cy + hh) / h * n - .5; j = int(math.floor(u)); j0, j1 = min(n - 1, max(0, j)), min(n - 1, max(0, j + 1)); e = cl(u - j); c0, c1, c2 = B[j0, 0] + (B[j1, 0] - B[j0, 0]) * e, B[j0, 1] + (B[j1, 1] - B[j0, 1]) * e, B[j0, 2] + (B[j1, 2] - B[j0, 2]) * e
        for x in range(max(0, int(cx - hw - 1)), min(dst.shape[1], int(cx + hw + 2))):
            p, q = x + .5 - cx, y + .5 - cy; qx, qy = abs(p) - hw + r, abs(q) - hh + r; d = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r; v = cl(.5 - d)
            if v <= 0: continue
            k = cl((d + b) / b); s = (-p / hw - q / hh) * .5; m = 1 + .30 * k * s + .04 * (-q / hh); z = .30 * k * max(0.0, s); mixp(dst, y, x, min(255.0, c0 * m + 255 * z), min(255.0, c1 * m + 255 * z), min(255.0, c2 * m + 255 * z), v)


if __name__ == "__main__": main(SPEC, sim, Scene, ((449.5, .9), (454.4, 6.2), (459.4, 10.6), (464.3, 15.6), (469.2, 19.0)), __file__, 489)
