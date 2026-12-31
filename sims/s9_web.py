"""s2d09 «Клубок»: 271 шар, 810 ниток, всё спутано. Каждая нитка тянет, каждый шар отталкивает остальных — и клубок сам разворачивается в ровную сеть без единого пересечения.
Правило верно в жизни: так распутывают схемы метро и карты друзей (силовая укладка графа). Своё: считаем пересечения ниток, каждое.
python3 s9_web.py sim [зерно] | sheet | render"""
import math
import numpy as np
from numba import njit
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, MX, MY, WHITE, RED, YELLOW, Fast, Rec, Log, main, segs, hues, splat, io, dot, rings

SPEC = dict(tag="s9_web", idea="слова пользователя 28.12 «гектагоном и линиями», 31.12 «линии»; порядок из хаоса")
K = 9; GAP = 55.0


def lattice(k=K):
    """Треугольная решётка внутри шестиугольника: точки, нитки, номер кольца."""
    P = [(q + r / 2, r * math.sqrt(3) / 2, max(abs(q), abs(r), abs(q + r))) for q in range(-k, k + 1) for r in range(-k, k + 1) if abs(q + r) <= k]; P = np.array(P); d = np.hypot(*(P[:, None, :2] - P[None, :, :2]).transpose(2, 0, 1)); i, j = np.where(np.triu(np.abs(d - 1) < .01)); return P[:, :2], np.stack([i, j], 1), P[:, 2].astype(int)


@njit(cache=True)
def crossings(X, E):
    n = 0
    for a in range(len(E)):
        p, q = X[E[a, 0]], X[E[a, 1]]
        for b in range(a + 1, len(E)):
            if E[a, 0] == E[b, 0] or E[a, 0] == E[b, 1] or E[a, 1] == E[b, 0] or E[a, 1] == E[b, 1]: continue
            r, s = X[E[b, 0]], X[E[b, 1]]
            if max(p[0], q[0]) < min(r[0], s[0]) or max(r[0], s[0]) < min(p[0], q[0]) or max(p[1], q[1]) < min(r[1], s[1]) or max(r[1], s[1]) < min(p[1], q[1]): continue
            o1 = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); o2 = (q[0] - p[0]) * (s[1] - p[1]) - (q[1] - p[1]) * (s[0] - p[0]); o3 = (s[0] - r[0]) * (p[1] - r[1]) - (s[1] - r[1]) * (p[0] - r[0]); o4 = (s[0] - r[0]) * (q[1] - r[1]) - (s[1] - r[1]) * (q[0] - r[0]); n += (o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0)
    return n


@njit(cache=True)
def run(X, V, E, F, rep, spr, L, drag, ramp, fps=60, sub=6):
    """Каждый шар отталкивает каждого (сила ~ 1/расстояние), каждая нитка тянет, воздух тормозит. ramp — за сколько секунд нитки натягиваются в полную силу.
    Когда пересечений не осталось, толкаться больше не с чем: отталкивание гаснет, и нитки сами встают ровной сеткой."""
    n = len(X); O = np.zeros((F, n, 2)); C = np.zeros(F); h = 1.0 / fps / sub; free = 0
    for f in range(F):
        O[f] = X; C[f] = crossings(X, E); k = min(1.0, .02 + (f / fps / ramp) ** 2); free = free + 1 if C[f] == 0 else 0; q = min(1.0, max(0.0, free - 12) / 40.0); rp = rep * (1 + 2.6 * math.exp(-(f / fps / 5.0) ** 2)) * (1 - q); LL = L + (76.0 - L) * q; sp = spr * (1 + 11 * q)
        for _ in range(sub):
            A = np.zeros((n, 2))
            for i in range(n):
                for j in range(i + 1, n): dx, dy = X[i, 0] - X[j, 0], X[i, 1] - X[j, 1]; d2 = dx * dx + dy * dy + 30.0; g = rp / d2 * k; A[i, 0] += dx * g; A[i, 1] += dy * g; A[j, 0] -= dx * g; A[j, 1] -= dy * g
            for e in range(len(E)): i, j = E[e, 0], E[e, 1]; dx, dy = X[j, 0] - X[i, 0], X[j, 1] - X[i, 1]; d = math.hypot(dx, dy) + 1e-6; g = sp * (d - LL) / d * k; A[i, 0] += dx * g; A[i, 1] += dy * g; A[j, 0] -= dx * g; A[j, 1] -= dy * g
            for i in range(n): V[i, 0] = (V[i, 0] + A[i, 0] * h) * (1 - drag * h); V[i, 1] = (V[i, 1] + A[i, 1] * h) * (1 - drag * h); X[i, 0] += V[i, 0] * h; X[i, 1] += V[i, 1] * h
    return O, C


def start(z):
    q = np.random.default_rng(int(z)); _, E, _ = lattice(); n = E.max() + 1; a = q.uniform(0, 2 * np.pi, n); r = 600 * np.sqrt(q.uniform(0, 1, n)); return np.stack([r * np.cos(a), r * np.sin(a)], 1), np.zeros((n, 2)), E


def turn(X, E):
    """На сколько повернуть готовую сеть, чтобы верхняя сторона лежала ровно."""
    d = X[E[:, 1]] - X[E[:, 0]]; return -float(np.angle(np.exp(6j * np.arctan2(d[:, 1], d[:, 0])).mean())) / 6


def sim(seed=7, ramp=8.0):
    X, V, E = start(seed); O, C = run(X, V, E, 1260, 700.0, 9.0, 40.0, 3.2, float(ramp)); done = int(np.flatnonzero(C > 0)[-1]) + 1; m = min(1260, done + 225); a = turn(O[m - 1], E); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); O = (O - O.mean(1, keepdims=True)) @ R.T * GAP / 76.0 + (MX, MY)
    C = np.minimum.accumulate(C); L = Log(); [L(f / FPS, 0, O[f][:, 0].mean(), C[f - 1] - C[f]) for f in range(1, m) if C[f] < C[f - 1]]; L(done / FPS, 1)
    rec = Rec(); [rec.shot(cnt=c) for c in C[:m]]; rec.save(2, X=O[:m].astype(np.float32), E=E, done=done / FPS, ev=L.arr()); print("пересечений", int(C[0]), "распутано на", done / FPS)


class Scene(Fast):
    NO = 2; ROWS = [[("271 BALLS", WHITE)], [("TIED IN A MESS", WHITE)], [("WILL IT", WHITE)], [("UNTANGLE ITSELF?", RED)]]; LABEL = "TANGLES"; SIZE = 78; EVERY = 2; OPEN = True      # первая сцена ролика: надпись и число с обложки стоят с самого первого кадра

    def setup(s):
        r = lattice()[2]; s.E = s.z["E"]; s.CB = hues(.92 - .92 * r / K); s.CL = hues(.92 - .92 * (r[s.E[:, 0]] + r[s.E[:, 1]]) / 2 / K); s.r = r; s.T = float(s.z["done"]); s.last(s.T + .55, "NOT ONE LEFT!")

    def draw(s, f, i, t):
        X = s.z["X"][i].astype(float); a, b = s.E.T; u = t - s.T - .95; q = np.exp(-((s.r - (u % 1.15) * 11) / 1.1) ** 2) if u > 0 else np.zeros(len(X)); fl = .55 * max(0.0, u) ** 1.3; CB, CL = (hues(.92 - .92 * s.r / K + fl), hues(.92 - .92 * (s.r[a] + s.r[b]) / 2 / K + fl)) if u > 0 else (s.CB, s.CL)      # собралась — и цвет бежит от середины к краю
        g = float(io((t - s.T) / .9)); cross = (q[a] + q[b]) / 2
        segs(f, np.hstack([X[a], X[b]]), 4.3 + 1.9 * g + 3 * cross, CL + (255 - CL) * (.7 * cross)[:, None], .86 + .14 * g); splat(f, X[:, 0], X[:, 1], 12.5 + 2.6 * g + 5 * q, (CB + (255 - CB) * (.6 * q)[:, None]).astype(np.float32))


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
