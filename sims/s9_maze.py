"""s2d09 «Лабиринт»: один шар в середине шестиугольного лабиринта. На каждой развилке он делится, чтобы проверить все дороги сразу. Кто первым найдёт выход? Выход найден — и дорога до него загорается одной линией.
Настоящее: лабиринт связный, дорог без петель, все шары идут с одной скоростью, поэтому первым приходит тот, у кого путь самый короткий. Своё: гексагональные клетки, цвет — сколько пройдено.
python3 s9_maze.py sim [зерно] | sheet | render"""
import math
import cv2
import numpy as np
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, W, MX, MY, WHITE, RED, Fast, Rec, Log, main, segs, hues, io, dot, rings, burst, splat, shine, poly, shape

SPEC = dict(tag="s9_maze", idea="слова пользователя «гектагоном и линиями»; тема свежих лабиринтов (Ploof Lab, BouncePhysics, 29–31.12), кадры не повторяем")
K = 24; S = 515.0 / (K + .6) / math.sqrt(3) * 1.0; SEC = 20.6; T1 = 15.6


def cells():
    """Клетки большого шестиугольника: соседи по шести сторонам и координаты (острым углом вверх)."""
    Q = [(q, r) for q in range(-K, K + 1) for r in range(-K, K + 1) if abs(q + r) <= K]; ix = {c: i for i, c in enumerate(Q)}; D = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)); N = [[ix.get((q + a, r + b), -1) for a, b in D] for q, r in Q]; P = np.array([(MX + S * math.sqrt(3) * (q + r / 2), MY + S * 1.5 * r) for q, r in Q]); return P, np.array(N), ix


def carve(N, seed, straight=.30):
    """Ходим наугад, ломая стены (обход в глубину с возвратами), пока не побываем везде: дорога между любыми двумя клетками ровно одна."""
    q = np.random.default_rng(seed); n = len(N); par = np.full(n, -1); seen = np.zeros(n, bool); st = [0]; seen[0] = True; d0 = -1; O = [set() for _ in range(n)]
    while st:
        c = st[-1] if q.random() < .80 else st[q.integers(len(st))]; w = [k for k in range(6) if N[c, k] >= 0 and not seen[N[c, k]]]
        if not w: st.remove(c); continue
        k = d0 if d0 in w and q.random() < straight else w[q.integers(len(w))]; m = N[c, k]; seen[m] = True; O[c].add(m); O[m].add(c); st.append(m); d0 = k
    return O


def walk(O, a):
    """Расстояние от входа до каждой клетки и откуда пришли."""
    D = np.full(len(O), -1); Q = [a]; D[a] = 0; par = np.full(len(O), -1)
    for c in Q:
        for m in O[c]:
            if D[m] < 0: D[m] = D[c] + 1; par[m] = c; Q.append(m)
    return D, par


def sim(seed=0):
    P, N, ix = cells(); a = ix[(0, 0)]; best = None; rim = [i for i in range(len(P)) if (N[i] < 0).sum() == 2]
    for z in range(int(seed), int(seed) + 60):
        O = carve(N, z); D, par = walk(O, a); b = min(rim, key=lambda i: abs((D <= D[i]).mean() - .965) + 9 * (P[i, 0] < MX + 200)); u = abs((D <= D[b]).mean() - .965) + abs(D[b] / K - 4.6) * .05
        if best is None or u < best[0]: best = (u, z, O, D, par, b)
    _, z, O, D, par, b = best; way = [b]
    while par[way[-1]] >= 0: way.append(par[way[-1]])
    way = way[::-1]; L = D[b]; print("зерно", z, "клеток", len(P), "до выхода", L, "пройдено до выхода", round((D <= L).mean(), 3), "развилок", sum(len(o) > 2 for o in O))
    F = int(SEC * FPS); t = np.arange(F) / FPS; u = np.clip((t - .35) / (T1 - .35), 0, 1); front = L * (.62 * u + .38 * u ** 2.0); w = np.array([len(O[c]) - 1 if c != a else len(O[c]) for c in range(len(P))]); balls = np.array([1 + int(np.maximum(0, w[(D <= x) & (D >= 0)] - 1).sum()) for x in front])
    lg = Log(); fk = np.flatnonzero(w > 1); tm = np.interp(D, front, t); [lg(tm[c], 1, P[c, 0], .5, D[c] / L) for c in fk if D[c] < L]; dead = np.flatnonzero((w == 0) & (D < L)); [lg(tm[c] + .02, 2, P[c, 0], .5, D[c] / L) for c in dead if c != b]; lg(.35, 0, P[a, 0]); lg(T1, 3, P[b, 0]); lg(T1 + .35, 4, P[b, 0]); lg(T1 + 1.75, 5, P[a, 0])
    rec = Rec(); [rec.shot(cnt=c) for c in balls]; E = np.array([(i, j) for i in range(len(P)) for j in O[i] if i < j]); rec.save(8, P=P, N=N, E=E, D=D, par=par, way=np.array(way), front=front, ev=lg.arr()); print("шаров к выходу", balls[-1])


class Scene(Fast):
    NO = 8; ROWS = [[("EVERY FORK SPLITS", WHITE)], [("THE BALL IN TWO.", WHITE)], [("WHO FINDS", WHITE)], [("THE EXIT FIRST?", RED)]]; LABEL = "BALLS"; SIZE = 74; EVERY = 2

    def setup(s):
        P, N, D = s.z["P"], s.z["N"], s.z["D"]; s.L = float(D[s.z["way"][-1]]); E = set(map(tuple, s.z["E"])); W_ = []; an = [math.radians(60 * k - 30) for k in range(6)]; a, b = s.z["way"][0], s.z["way"][-1]
        for i in range(len(P)):
            for k in range(6):
                m = N[i, k]
                if (m > i and (i, m) not in E) or m < 0:
                    if i == b and m < 0: continue                                       # выход открыт
                    c, d = an[k], an[(k + 1) % 6]; W_.append((P[i, 0] + S * math.cos(c), P[i, 1] + S * math.sin(c), P[i, 0] + S * math.cos(d), P[i, 1] + S * math.sin(d)))
        s.base = np.zeros((H, W, 3), np.float32); segs(s.base, W_, 3.0, (222, 228, 244)); s.floor = np.zeros((H, W, 3), np.float32); shape(s.floor, cv2.convexHull(np.float32(W_).reshape(-1, 2))[:, 0], (78, 82, 124), (58, 62, 98)); s.A, s.B = s.z["par"], np.arange(len(P)); s.P = P; s.D = D; o = np.argsort(D); o = o[D[o] > 0]; s.o = o; s.C = hues(.98 - .90 * D / D.max()); s.way = s.P[s.z["way"]]; s.acc = None; s.ai = -1; s.last(T1 + .4, f"{len(s.z['way']) - 1} STEPS TO FREEDOM!")

    def grow(s, i):
        if s.acc is None or i < s.ai: s.acc = np.zeros((H, W, 3), np.float32); s.ai = -1; s.x = 0.0
        x = float(s.z["front"][i]); o = s.o; m = o[(s.D[o] > s.x - 1) & (s.D[o] - 1 < x)]
        if len(m): u0, u1 = np.clip(s.x - s.D[m] + 1, 0, 1), np.clip(x - s.D[m] + 1, 0, 1); a, b = s.P[s.A[m]], s.P[m]; k = u1 > u0; segs(s.acc, np.hstack([a + (b - a) * u0[:, None], a + (b - a) * u1[:, None]])[k], S * .92, s.C[m][k])
        s.x = x; s.ai = i

    def draw(s, f, i, t):
        s.grow(i); g = float(io((t - T1 - .1) / .5)); f += (s.floor * (1 - np.clip(s.acc.max(2, keepdims=True) / 110, 0, 1)) + s.acc) * (1 - .72 * g); m = s.base.max(2, keepdims=True) / 255; f *= 1 - m; f += s.base * (1 - .45 * g); x = float(s.z["front"][i]); o = s.o; k = o[(s.D[o] - 1 <= x) & (s.D[o] > x) & (s.D[s.A[o]] <= x)] if g < 1 else o[:0]
        if len(k): u = np.clip(x - s.D[k] + 1, 0, 1)[:, None]; p = s.P[s.A[k]] * (1 - u) + s.P[k] * u; splat(f, p[:, 0], p[:, 1], np.full(len(k), S * .66), np.full((len(k), 3), 255.0, np.float32))
        a, b = s.way[0], s.way[-1]
        if t < .5: splat(f, np.array([a[0]]), np.array([a[1]]), np.array([S * (.8 + .5 * abs(math.sin(9 * t)))]), np.array([[255, 255, 255]], np.float32))
        rings(f, a[0], a[1], t - .35, 90); rings(f, b[0], b[1], t - T1, 320, (255, 226, 110), .7, 9); burst(f, b[0], b[1], t - T1, 4, 40, 640, hues(np.linspace(0, .9, 12)), .8, 9)
        if t > T1 + .3: n = len(s.way) - 1; q = float(np.clip((t - T1 - .3) / 1.45, 0, 1)) ** .9; j = max(1, int(round(n * q))); P = s.way[::-1][: j + 1]; z = np.clip(1 - np.abs(np.arange(len(P)) / n - (t * .55 % 1.2)) * 14, 0, 1) if q >= 1 else 0; poly(f, P, S * 1.25, (255, 150, 20), .5); poly(f, P, S * .62 + 5 * z, (255, 240, 150)); shine(f, float(P[-1][0]), float(P[-1][1]), 90.0, np.array([255., 210, 90]), .8 if q < 1 else 0.0)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
