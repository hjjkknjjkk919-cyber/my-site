"""s2d07 «Луна», переработка (слова 29.12.2026: «верни галактики и луну на прежние места просто переработай их»; раньше: «не нравится что мало шариков… это скучно»).
10,000 камней, больше ничего: каждый притягивает каждый (честная задача N тел), камни сталкиваются без наложений, слипаются в комки, комки — в один шар. Так и появилась настоящая Луна: из обломков. Когда шар остыл, по нему идёт свет, как растёт месяц, и проступает настоящее лицо Луны (моря и кратеры стоят там же, где на небе).
python3 s7_accrete.py sim [зерно] | sheet [сек…] | check | render"""
import math, sys
import cv2
import numpy as np
from numba import njit, prange
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, OUT, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, dot, shine, io, hue_rgb

SPEC = dict(tag="s7_accrete", idea="Луна собирается из 10 000 камней своей тяжестью: из обломков, как и настоящая")
N, r0 = 10000, 3.72; CX, CY = 1318.0, 540.0; RM = r0 * math.sqrt(N / .885); RC = 668.0; END = 17.6; NEAR = 1.12                 # камни ближе 1.12 суммы радиусов — один кусок


@njit(cache=True, parallel=True, fastmath=True)
def pull(X, Y, M, AX, AY, g, e2, c):
    """Каждый камень притягивает каждый: соседние клетки — поштучно, дальние клетки — их общим весом в их центре тяжести (ошибка около процента)."""
    n = len(X); x0, y0 = X.min(), Y.min(); nx, ny = int((X.max() - x0) / c) + 1, int((Y.max() - y0) / c) + 1; K = np.empty(n, np.int64); cnt = np.zeros(nx * ny + 1, np.int64)
    for i in range(n): K[i] = int((X[i] - x0) / c) + nx * int((Y[i] - y0) / c); cnt[K[i] + 1] += 1
    st = np.cumsum(cnt); pos = st.copy(); od = np.empty(n, np.int64)
    for i in range(n): od[pos[K[i]]] = i; pos[K[i]] += 1
    xs = np.empty(n, np.float32); ys = np.empty(n, np.float32); ms = np.empty(n, np.float32); occ = np.empty(nx * ny, np.int64); no = 0
    for q in range(n): xs[q] = X[od[q]]; ys[q] = Y[od[q]]; ms[q] = M[od[q]]
    for k in range(nx * ny):
        if st[k + 1] > st[k]: occ[no] = k; no += 1
    cx = np.empty(no, np.float32); cy = np.empty(no, np.float32); cm = np.empty(no, np.float32)
    for a in range(no):
        k = occ[a]; sx = 0.0; sy = 0.0; sm = 0.0
        for q in range(st[k], st[k + 1]): sx += xs[q] * ms[q]; sy += ys[q] * ms[q]; sm += ms[q]
        cx[a] = sx / sm; cy[a] = sy / sm; cm[a] = sm
    for a in prange(no):
        k = occ[a]; u, v = k % nx, k // nx; fx = np.empty(no, np.float32); fy = np.empty(no, np.float32); fm = np.empty(no, np.float32); nf = 0
        for b in range(no):
            w = occ[b]
            if abs(w % nx - u) > 1 or abs(w // nx - v) > 1: fx[nf] = cx[b]; fy[nf] = cy[b]; fm[nf] = cm[b]; nf += 1
        for q in range(st[k], st[k + 1]):
            x, y = xs[q], ys[q]; ax = np.float32(0); ay = np.float32(0)
            for b in range(nf): dx = fx[b] - x; dy = fy[b] - y; d = dx * dx + dy * dy + e2; w1 = fm[b] / (d * np.sqrt(d)); ax += dx * w1; ay += dy * w1
            for v2 in range(max(0, v - 1), min(ny, v + 2)):
                lo, hi = st[max(0, u - 1) + nx * v2], st[min(nx - 1, u + 1) + nx * v2 + 1]
                for j in range(lo, hi): dx = xs[j] - x; dy = ys[j] - y; d = dx * dx + dy * dy + e2; w2 = ms[j] / (d * np.sqrt(d)); ax += dx * w2; ay += dy * w2
            AX[od[q]] = ax * g; AY[od[q]] = ay * g


@njit(cache=True)
def pairs_(P, R, reach, I, J):
    n = len(P); c = 2 * R.max() * reach; x0, y0 = P[:, 0].min() - c, P[:, 1].min() - c; nx, ny = int((P[:, 0].max() - x0) / c) + 3, int((P[:, 1].max() - y0) / c) + 3; head = np.full(nx * ny, -1); nxt = np.full(n, -1); m = 0
    for i in range(n): g = int((P[i, 0] - x0) / c) + nx * int((P[i, 1] - y0) / c); nxt[i] = head[g]; head[g] = i
    for i in range(n):
        a, b = int((P[i, 0] - x0) / c), int((P[i, 1] - y0) / c)
        for v in range(max(0, b - 1), min(ny, b + 2)):
            for u in range(max(0, a - 1), min(nx, a + 2)):
                j = head[u + nx * v]
                while j >= 0:
                    if j > i and (P[i, 0] - P[j, 0]) ** 2 + (P[i, 1] - P[j, 1]) ** 2 < ((R[i] + R[j]) * reach) ** 2 and m < len(I): I[m] = i; J[m] = j; m += 1
                    j = nxt[j]
    return m


@njit(cache=True, fastmath=True)
def touch(P, V, R, M, AX, AY, h, sub, k, zeta, mu, hot, soft, I, J):
    """Мягкие удары: камни пружинят, встречная скорость гаснет, вдоль они чуть трутся. Тепло — от силы удара. Возвращает самое глубокое наложение (доля поперечника)."""
    n = len(P); F = np.zeros((n, 2)); deep = 0.0; w = math.sqrt(2 * k); m = pairs_(P, R, 1.25, I, J)
    for s in range(sub):
        F[:] = 0.0
        for q in range(m):
            i, j = I[q], J[q]; dx = P[j, 0] - P[i, 0]; dy = P[j, 1] - P[i, 1]; d2 = dx * dx + dy * dy; c = R[i] + R[j]
            if d2 >= c * c: continue
            d = math.sqrt(d2) + 1e-9; dx /= d; dy /= d; o = c - d; ux = V[j, 0] - V[i, 0]; uy = V[j, 1] - V[i, 1]; vn = ux * dx + uy * dy; vt = -ux * dy + uy * dx; me = 2 * M[i] * M[j] / (M[i] + M[j]); fn = me * max(0.0, k * o - zeta * w * vn); ft = -me * mu * w * vt; deep = max(deep, o / c)
            if s == 0 and -vn > soft: e = (-vn - soft) / (6 * soft); hot[i] = min(1.0, hot[i] + e); hot[j] = min(1.0, hot[j] + e)
            F[i, 0] -= fn * dx - ft * -dy; F[i, 1] -= fn * dy - ft * dx; F[j, 0] += fn * dx - ft * -dy; F[j, 1] += fn * dy - ft * dx
        for i in range(n): V[i, 0] += (AX[i] + F[i, 0] / M[i]) * h; V[i, 1] += (AY[i] + F[i, 1] / M[i]) * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
    return deep


@njit(cache=True)
def clumps(P, R, I, J):
    """Сколько отдельных кусков: камни, которые касаются, — один кусок. Возвращает номер куска у каждого камня."""
    n = len(P); m = pairs_(P, R, NEAR, I, J); up = np.arange(n)
    for k in range(m):
        p, q = I[k], J[k]
        while up[p] != p: up[p] = up[up[p]]; p = up[p]
        while up[q] != q: up[q] = up[up[q]]; q = up[q]
        if p != q: up[max(p, q)] = min(p, q)
    for i in range(n):
        p = i
        while up[p] != p: p = up[p]
        up[i] = p
    return up


@njit(cache=True)
def apart(P, R, reach, k, I, J):
    """Перед стартом ни один камень не касается соседа: счёт начинается ровно с 10,000."""
    for _ in range(k):
        m = pairs_(P, R, reach, I, J)
        if m == 0: return 0
        for q in range(m):
            i, j = I[q], J[q]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = math.hypot(dx, dy) + 1e-9; o = .52 * (reach * 1.01 * (R[i] + R[j]) - d) / d
            if o > 0: P[i, 0] -= o * dx; P[i, 1] -= o * dy; P[j, 0] += o * dx; P[j, 1] += o * dy
    return m


def hsv(h, sat, v):
    """Цвет по кругу: h — доля круга."""
    k = (np.asarray(h)[:, None] * 6 + np.array([0, 4, 2])) % 6; return 255 * v * (1 - np.asarray(sat)[:, None] * (1 - np.clip(np.abs(k - 3) - 1, 0, 1)))


def cloud(rg):
    """Камни лежат ровно, но случайно: ни один не касается соседа (лучшая из многих случайных точек)."""
    from scipy.spatial import cKDTree; a = rg.uniform(0, 2 * np.pi, N); q = RC * np.sqrt(rg.uniform(0, 1, N)); P = np.c_[q * np.cos(a), q * np.sin(a)]; g = np.stack(np.meshgrid(np.arange(-RC, RC, 4.0), np.arange(-RC, RC, 4.0)), -1).reshape(-1, 2); g = g[np.hypot(*g.T) < RC]
    for _ in range(12): i = cKDTree(P).query(g, workers=3)[1]; n = np.maximum(np.bincount(i, minlength=N), 1); P = np.stack([np.bincount(i, g[:, k], N) for k in (0, 1)], 1) / n[:, None]
    return P


def play(seed=3, gm=9e6, noise=10.0, swirl=14.0, spin=.9, drag=.15, secs=END, sub=6, lapse=(1.4, 1.0, 5.0), k=5200.0, zeta=.55, mu=.02, show=True):
    """gm — тяжесть всего облака; noise, swirl — случайные скорости и плавные завихрения; spin — вращение облака (1 — как у спутника на круге); drag — трение о пыль и газ (1/с): без него часть камней улетает навсегда; lapse — во сколько раз ускорено время в начале, в конце и за сколько секунд меняется."""
    rg = np.random.default_rng(seed); P = cloud(rg); R = r0 * rg.uniform(.80, 1.20, N); R *= r0 / np.sqrt((R ** 2).mean()); M = (R / r0) ** 2; M /= M.sum(); R_ = np.hypot(*P.T); th = np.arctan2(P[:, 1], P[:, 0]); AX, AY = np.zeros(N, np.float32), np.zeros(N, np.float32); m4 = M.astype(np.float32); V = rg.normal(0, noise, (N, 2)); I, J = np.empty(N * 9, np.int64), np.empty(N * 9, np.int64); assert apart(P, R, 1.16, 200, I, J) == 0; fall = lambda: pull(P[:, 0].astype(np.float32), P[:, 1].astype(np.float32), m4, AX, AY, np.float32(gm), np.float32((1.2 * r0) ** 2), np.float32(38.0))
    for _ in range(14): f, a, b = 2 * np.pi / rg.uniform(150, 620), rg.uniform(0, 6.28), rg.uniform(0, 6.28); q = np.array([math.cos(a), math.sin(a)]); V += np.sin(P @ q * f + b)[:, None] * np.array([-q[1], q[0]]) * swirl * .38      # вихри: поток вдоль волны, ничего не сжимает
    V -= (V * M[:, None]).sum(0); P -= (P * M[:, None]).sum(0); fall(); q = np.hypot(*P.T) + 1e-6; b = np.linspace(0, q.max() + 1, 26); ix = np.digitize(q, b) - 1; ar = np.bincount(ix, -(AX * P[:, 0] + AY * P[:, 1]) / q, 25) / np.maximum(np.bincount(ix, minlength=25), 1); ar = np.interp(q, (b[1:] + b[:-1]) / 2, np.maximum(ar, 0)); V += np.c_[-P[:, 1], P[:, 0]] / q[:, None] * (spin * np.sqrt(ar * q))[:, None]      # каждый камень летит по своему кругу: чем дальше от середины, тем дольше оборот
    n = int(secs * FPS); out = np.zeros((n, N, 2), np.int16); heat = np.zeros((n, N), np.uint8); hot = np.zeros(N); cnt = np.zeros(n, int); big = np.zeros(n); deep = np.zeros(n); hole = np.zeros(n); soft = .16 * math.sqrt(gm / RM)
    for f in range(n):
        out[f] = np.clip(np.round(P * 16), -32000, 32000); heat[f] = np.round(hot * 255); u = clumps(P, R, I, J); c = np.bincount(u, minlength=N); cnt[f] = (c > 0).sum(); big[f] = c.max() / N; hole[f] = np.hypot(*(P - np.median(P, 0)).T).min(); a, b, T = lapse; h = (b + (a - b) * max(0.0, 1 - f / FPS / T) ** 1.5) / FPS
        for _ in range(2): fall(); V *= math.exp(-drag * h / 2); deep[f] = max(deep[f], touch(P, V, R, M, AX, AY, h / 2 / (sub // 2), sub // 2, k, zeta, mu, hot, soft, I, J))
        hot *= math.exp(-h / .75)
    if show:
        Z = P - np.median(P, 0); d = np.hypot(*Z.T); g = np.digitize(np.arctan2(Z[:, 1], Z[:, 0]), np.linspace(-np.pi, np.pi, 73)); e = np.array([d[(g == q) & (d < 1.4 * RM)].max() for q in range(1, 73)]); one = np.r_[-1, np.where(cnt > 1)[0]]; w = np.r_[-1, np.where(hole > 9)[0]]
        print(f"зерно {seed}, тяжесть {gm:.3g}, шум {noise:.0f}, вихри {swirl:.0f}, вращение {spin}, трение {drag} | кусков", cnt[::60].tolist(), "| дырка", hole[::60].astype(int).tolist(), "| далеко", [int((np.hypot(*(out[int(q * FPS)] / 16 - np.median(out[int(q * FPS)] / 16, 0)).T) > 1.2 * RM).sum()) for q in range(8, n // 60)], "| один кусок с", round((one[-1] + 1) / FPS, 1), "| дырка закрылась", round((w[-1] + 1) / FPS, 1), "| край", round(float(e.mean())), "±", round(float(e.std()), 1), "| наложение", round(float(np.median(deep)), 2), flush=True)
    return out, heat, cnt, big, th, R_, R


def sim(seed=2, gm=5e6, noise=8.0, swirl=16.0, spin=1.0, drag=.2):
    out, heat, cnt, big, th, R_, R = play(int(seed), float(gm), float(noise), float(swirl), float(spin), float(drag)); np.savez_compressed(OUT / "accrete_X.npz", X=out, heat=heat); cnt = np.maximum.accumulate(cnt[::-1])[::-1]; r = Rec(); [r.shot(cnt=int(c)) for c in cnt]; r.save(39, big=big, th=th, R0=R_, Rr=R)


# ---------------- лицо Луны ----------------
SEAS = ((33, -16, 18.5), (28, -36, 8), (23, -43, 8), (39, -42, 8), (28, 17.5, 11), (23, 24, 6), (8.5, 31, 12.5), (4, 22, 6.5), (17, 25, 6), (0, 39, 6), (17, 59, 7.5), (-3, 49, 8), (3, 46, 5), (-12, 53, 7), (-8, 38, 3.6), (-15.2, 35.5, 5.6), (-21, -16.6, 10.5), (-16, -9, 6), (-28, -22, 5), (-24.4, -38.6, 6.6), (-15, -42, 3.6), (-10, -23, 7.5), (-4, -31, 8), (2, -24, 5), (7.5, -31, 9.5), (9, -41, 8), (13, 3.6, 4.6), (2, 1.5, 3.4), (1, -8, 3), (10.9, -9, 5), (18, -4, 2.8), (55, -38, 4), (57, -28, 4.4), (57.5, -15, 4.6), (57, 1, 4.8), (55, 16, 4.6), (52, 29, 4.2), (46, -51, 9), (34, -56, 11), (20, -56, 14), (10, -50, 13), (0, -49, 10), (-9, -47, 6), (45, -33, 5.5), (-5.5, -68, 3.0), (51.6, -9.4, 2.0))      # моря: широта, долгота, радиус в градусах — как на настоящей Луне
SPOTS = ((-43.3, -11.2, 3.2, 1.0), (9.6, -20.1, 4.4, .85), (8.1, -38.0, 3.2, .75), (23.7, -47.4, 2.9, 1.0), (-8.9, 61, 3.0, .5), (16.1, 46.8, 2.0, .7), (-32.5, 54.2, 2.6, .6), (-21.5, 33, 2.2, .35), (46.7, 44.4, 2.6, .3), (-57, -52, 3.0, .3))      # светлые кратеры: Тихо, Коперник, Кеплер, Аристарх…


def face(U, V, rg):
    """Оттенок каждого камня: U вправо, V вниз, радиус 1. Места морей и кратеров настоящие, видимая сторона."""
    q = np.hypot(U, V); k = np.maximum(1, q / .985); x, y = U / k, -V / k; z = np.sqrt(np.maximum(0, 1 - x * x - y * y)); D = np.pi / 180; ang = lambda la, lo: np.degrees(np.arccos(np.clip(x * math.cos(la * D) * math.sin(lo * D) + y * math.sin(la * D) + z * math.cos(la * D) * math.cos(lo * D), -1, 1)))
    w = 3.6 * np.sin(9 * x + 4 * y + 1) * np.sin(7 * y - 5 * x) + 2.6 * np.sin(21 * x - 13 * y) * np.sin(17 * y + 11 * x) + 1.4 * np.sin(37 * x + 5 * y) * np.sin(31 * y - 9 * x); sea = np.zeros(len(x))
    for la, lo, r in SEAS: sea = np.maximum(sea, np.clip((r + .55 * w - ang(la, lo)) / 2.6 + .5, 0, 1))
    a = .86 + .035 * np.sin(13 * x + 3) * np.sin(15 * y) + rg.normal(0, .022, len(x)); m = .47 + .075 * np.sin(6 * x + 2) * np.sin(5 * y + 1) + .045 * np.sin(14 * x - 6 * y) * np.sin(11 * y + 2) - .055 * np.clip(1.4 - ang(8.5, 31) / 12, 0, 1) + rg.normal(0, .020, len(x))
    for _ in range(120):                                                         # материки изрыты: светлый вал и тёмное дно
        la, lo, r = np.degrees(np.arcsin(rg.uniform(-.98, .92))), rg.uniform(-78, 78), rg.uniform(1.7, 4.2)
        if la > 10 and rg.random() < .6: continue
        d = ang(la, lo) / r; a += (-.105 * np.clip(1.15 - d, 0, 1) + .070 * np.exp(-((d - 1.35) / .32) ** 2)) * (1 - sea)
    a = a + (m - a) * sea; ty = ang(-43.3, -11.2); ty0 = np.array([math.cos(-43.3 * D) * math.sin(-11.2 * D), math.sin(-43.3 * D)]); g = np.arctan2(y - ty0[1], x - ty0[0])
    for b, w1, far in ((1.15, .035, 62), (.55, .040, 46), (1.75, .030, 40), (2.55, .040, 34), (-2.6, .05, 22), (-.35, .045, 40), (.05, .03, 28), (3.05, .04, 26)): e = np.angle(np.exp(1j * (g - b))); a += .17 * np.exp(-(e / w1) ** 2) * np.clip(1 - ty / far, 0, 1) * (ty > 3)
    a -= .16 * np.exp(-((ty - 4.4) / 1.1) ** 2)
    for la, lo, r, v in SPOTS: d = ang(la, lo); a += v * .40 * np.clip(1 - d / r, 0, 1) ** .6 + v * .13 * np.exp(-(d / (2.4 * r)) ** 2)
    a = np.clip(a, .30, 1.04); blue = np.clip(1.5 - ang(8.5, 31) / 12, 0, 1) * sea; warm = np.clip(1.5 - ang(33, -16) / 17, 0, 1) * sea; C_ = a[:, None] * np.array([243, 240, 232.0]); C_ *= 1 + blue[:, None] * np.array([-.10, -.02, .12]) + warm[:, None] * np.array([.07, .0, -.09]); return np.clip(C_, 0, 255)


# ---------------- картинка ----------------
TW, TF = 11.7, 15.5                        # свет идёт по шару: от тонкого серпа до полной Луны


@njit(cache=True)
def stones(f, X, Y, R, C):
    h, w = f.shape[:2]
    for i in range(len(X)):
        x, y, r = X[i], Y[i], R[i]
        for v in range(max(0, int(y - r - 1)), min(h, int(y + r + 2))):
            for u in range(max(0, int(x - r - 1)), min(w, int(x + r + 2))):
                a = r + .5 - math.hypot(u + .5 - x, v + .5 - y)
                if a > 0:
                    a = min(a, 1.0)
                    for c in range(3): f[v, u, c] += (C[i, c] - f[v, u, c]) * a


@njit(cache=True)
def embers(b, X, Y, K):
    for i in range(len(X)):
        u, v = int(X[i] / 4), int(Y[i] / 4)
        if K[i] > .02 and 0 <= u < b.shape[1] and 0 <= v < b.shape[0]: b[v, u] += K[i]


class Scene(Fast):
    NO = 39; ROWS = [[("10,000 ROCKS.", WHITE)], [("GRAVITY ONLY.", WHITE)], [("WHAT WILL", WHITE)], [("THEY ", WHITE), ("BUILD?", RED)]]; LABEL = "SEPARATE PIECES"; SIZE = 80; EVERY = 1

    def setup(s):
        z = np.load(OUT / "accrete_X.npz"); s.X, s.heat = z["X"], z["heat"]; s.R = s.z["Rr"]; th, q = s.z["th"], s.z["R0"] / RC; rg = np.random.default_rng(4); s.col = hsv((th / (2 * np.pi) + .02) % 1, .80 - .20 * q ** 2, 1.0) * (1 - rg.uniform(0, .10, N))[:, None]; n = s.n; s.c = np.array([np.median(s.X[i], 0) for i in range(n)]) / 16; k = np.hanning(25); k /= k.sum(); s.c = np.stack([np.convolve(np.pad(s.c[:, j], 12, mode="edge"), k, "valid") for j in (0, 1)], 1)
        i = int((TF - .3) * FPS); P = s.X[i] / 16 - s.c[i]; s.rm = float(np.percentile(np.hypot(*P.T), 99)); s.face = face(P[:, 0] / s.rm, P[:, 1] / s.rm, rg); s.last(TW + .72 * (TF - TW), "THE MOON!")

    def light(s, P, i, t):
        """Сколько света упало на камень: граница идёт справа налево, как у растущей Луны."""
        u = float(np.clip((t - TW) / (TF - TW), 0, 1)); u = u * u * (3 - 2 * u); Q = (P - s.c[i]) / s.rm; e = np.cos(np.pi * u) * np.sqrt(np.maximum(0, 1.02 - Q[:, 1] ** 2)) * 1.05; return Q[:, 0] - e

    def lit(s):
        """Когда до каждого камня дошёл свет, где он и какой у него оттенок (0 — море, 5 — светлая гора)."""
        t = np.full(N, 99.0); x = np.zeros(N)
        for i in range(int(TW * FPS) + 1, int(TF * FPS) + 1):
            P = s.X[i] / 16.0; k = (t > 90) & ((s.light(P, i, i / FPS) > 0) | (i == int(TF * FPS))); t[k] = i / FPS; x[k] = (P[k, 0] - s.c[i, 0]) / s.rm * .8
        b = s.face.mean(1); return t + np.random.default_rng(6).uniform(0, 1 / FPS, N), x, np.clip(np.argsort(np.argsort(b)) * 6 // N, 0, 5)

    def draw(s, f, i, t):
        P = s.X[i] / 16.0; h = s.heat[i] / 255.0; C_ = s.col; H1, H2 = np.array([255, 250, 226.0]), np.array([255, 176, 70.0]); k = np.clip(h * 1.5, 0, 1)[:, None]; C_ = C_ + (np.where(k > .5, H2 + (H1 - H2) * (k - .5) * 2, H2) - C_) * np.clip(k * 1.3, 0, 1); R = s.R * .97; X, Y = CX + P[:, 0], CY + P[:, 1]
        if t > TW: d = s.light(P, i, t); on = np.maximum(np.clip(d / .05, 0, 1), np.clip((t - TF + .22) / .2, 0, 1)); edge = np.exp(-(np.maximum(d, -.012) / .045) ** 2) * (d > -.03) * float(np.clip((TF - t) / .25, 0, 1)); C_ = C_ + (s.face - C_) * on[:, None]; C_ = C_ + (np.array([255, 252, 238.0]) - C_) * (.85 * edge)[:, None]; R = R * (1 + .22 * edge)
        g = np.zeros((H // 4, W // 4), np.float32); embers(g, X, Y, h ** 1.5)
        if g.max() > 0: g = cv2.GaussianBlur(g, (0, 0), 7.0); g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR); f += np.minimum(g, 1.2)[..., None] * np.array([210, 96, 30], np.float32)
        if t > TW: u = float(np.clip((t - TW) / (TF - TW), 0, 1)); shine(f, CX + s.c[i, 0], CY + s.c[i, 1], s.rm * 1.55, np.array([120, 140, 190.0]), .72 * u)
        stones(f, X, Y, R, C_)


def joins():
    """Каждое слипание для звука: секунда, сколько камней в меньшем куске, где это (px от середины поля)."""
    X = np.load(OUT / "accrete_X.npz")["X"]; R = np.load(OUT / "s39.npz")["Rr"]; I, J = np.empty(N * 9, np.int64), np.empty(N * 9, np.int64); a = clumps(X[0] / 16.0, R, I, J); o = []
    for f in range(1, len(X)):
        P = X[f] / 16.0; b = clumps(P, R, I, J); r = np.flatnonzero(a == np.arange(N)); size = np.bincount(a, minlength=N)[r]; to = b[r]; q = np.lexsort((-size, to)); r, size, to = r[q], size[q], to[q]; k = np.r_[False, to[1:] == to[:-1]]
        if k.any(): mx = np.bincount(a, P[:, 0], N)[r[k]] / size[k]; o.append(np.c_[np.full(int(k.sum()), f / FPS), size[k], mx])
        a = b
        if len(r) == 1 and f > 11 * FPS: break
    return np.vstack(o)


PAIRS = []
if __name__ == "__main__":
    if sys.argv[1:2] == ["probe"]:
        import time; t = time.time(); a = [float(v) for v in sys.argv[2:]]; o = play(int(a[0]), a[1], a[2], a[3], a[4], a[5], secs=a[6]); np.savez(OUT / ("acc_" + "_".join(sys.argv[2:8]) + ".npz"), X=o[0][::12], heat=o[1][::12], th=o[4], cnt=o[2], R=o[6]); print(round(time.time() - t, 1), "с", flush=True)
    else: main(SPEC, sim, Scene, PAIRS, __file__)
