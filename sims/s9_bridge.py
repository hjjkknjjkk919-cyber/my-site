"""s2d09 «Три моста»: стали поровну, формы разные — квадраты, цельная доска, треугольники; шары сыплются на все одинаково. Какой продержится дольше?
Настоящее: предел нагрузки посчитан по формулам балки для одной и той же стали (квадраты — рама Виренделя, гнутся уголки; доска — изгиб; треугольники — только растяжение и сжатие): 0.77 : 0.94 : 4.03. Прогиб и падение — пружинная модель, вес на мосту измерен по ударам шаров.
python3 s9_bridge.py sim | sheet | render"""
import math
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from numba import njit
from s4_fast import near, push
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, W, MX, WHITE, RED, YELLOW, Fast, Rec, Log, main, segs, hues, io, dot, rings, burst, splat, line, say, box

SPEC = dict(tag="s9_bridge", idea="три моста из одной стали: квадраты, доска, треугольники; слова пользователя «линии», «многоугольники»")
N = 1090; R = 6.4; CW = 350.0; XS = (784.0, 1155.0, 1526.0); DY = 612.0; FL = 1040.0; G = 1500.0; T0, T1, END = .15, 13.4, 18.4; LIM = (.77 / 4.03 * 1000, .94 / 4.03 * 1000, 1000.0); NAME = ("SQUARES", "SOLID PLANK", "TRIANGLES"); TH = (5.0, 15.7, 4.1); YEL = (255, 219, 71); MN = 9.0


def frame_(kind):
    """Узлы, стержни (a, b, жёсткость), тройки на изгиб (a, b, c, жёсткость), сколько узлов в настиле (они первые, слева направо)."""
    if kind == 1: n = 15; X = [(CW * i / 14, 0) for i in range(n)]; return np.array(X, float), [(i, i + 1, 5e5) for i in range(14)], [(i - 1, i, i + 1, 1.9e5) for i in range(1, 14)], n
    n = 8; X = [(CW * i / 7, 0) for i in range(n)]; T = [(i, i + 1, 6e5) for i in range(7)]
    if kind == 0: X += [(CW * i / 7, 50.0) for i in range(8)]; T += [(8 + i, 9 + i, 6e5) for i in range(7)] + [(i, 8 + i, 6e5) for i in range(8)]; return np.array(X, float), T, [(i - 1, i, i + 1, 2.3e4) for i in range(1, 7)] + [(7 + i, 8 + i, 9 + i, 2.3e4) for i in range(1, 7)], n
    X += [(CW * (i + .5) / 7, 43.3) for i in range(7)]; T += [(8 + i, 9 + i, 6e5) for i in range(6)] + [(i, 8 + i, 6e5) for i in range(7)] + [(i + 1, 8 + i, 6e5) for i in range(7)]; return np.array(X, float), T, [], n


@njit(cache=True, nogil=True)
def play(F, born, bx, X0, bar, kb, tri, kt, nd, lim, sub=9):
    n = N; m = len(X0); P = np.zeros((n, 2)) - 5000.0; V = np.zeros((n, 2)); on = np.zeros(n, np.bool_); Rr = np.full(n, R); Wt = np.ones(n); U = X0.copy(); U[:, 1] += DY; S = np.zeros((m, 2)); L0 = np.zeros(len(bar)); ok = np.ones(len(bar), np.bool_); h = 1.0 / 60 / sub; k = 0; tb = -1.0; load = 0.0; cut = -1
    O = np.zeros((F, n, 2), np.float32); D = np.zeros((F, m, 2), np.float32); E = np.zeros((F, len(bar)), np.float32); LD = np.zeros(F); HT = np.zeros((6000, 4)); nh = 0; hit = np.zeros(n, np.int8); st = np.zeros(len(bar)); bend = 1.0
    for b in range(len(bar)): L0[b] = math.hypot(U[bar[b, 0], 0] - U[bar[b, 1], 0], U[bar[b, 0], 1] - U[bar[b, 1], 1])
    for f in range(F):
        for q in range(sub):
            t = (f + q / sub) / 60
            while k < n and born[k] <= t: P[k, 0] = bx[k]; P[k, 1] = -14.0; V[k, 0] = 0.0; V[k, 1] = 380.0; on[k] = True; k += 1
            A = np.zeros((m, 2)); A[:, 1] = G * MN * .04
            for b in range(len(bar)):
                if not ok[b]: st[b] = 0.0; continue
                i, j = bar[b, 0], bar[b, 1]; dx, dy = U[j, 0] - U[i, 0], U[j, 1] - U[i, 1]; d = math.hypot(dx, dy) + 1e-9; nx, ny = dx / d, dy / d; g = kb[b] * (d - L0[b]) + 260.0 * ((S[j, 0] - S[i, 0]) * nx + (S[j, 1] - S[i, 1]) * ny); A[i, 0] += g * nx; A[i, 1] += g * ny; A[j, 0] -= g * nx; A[j, 1] -= g * ny; st[b] += ((d - L0[b]) / L0[b] - st[b]) * .02
            for z in range(len(tri)):
                if cut >= 0 and (not ok[tri[z, 3]] or not ok[tri[z, 4]]): continue
                a, b, c = tri[z, 0], tri[z, 1], tri[z, 2]; gx = kt[z] * bend * ((U[a, 0] + U[c, 0]) / 2 - U[b, 0]); gy = kt[z] * bend * ((U[a, 1] + U[c, 1]) / 2 - U[b, 1]); A[b, 0] += gx; A[b, 1] += gy; A[a, 0] -= gx / 2; A[a, 1] -= gy / 2; A[c, 0] -= gx / 2; A[c, 1] -= gy / 2
            for i in range(m):
                S[i, 0] = (S[i, 0] + A[i, 0] / MN * h) * .985; S[i, 1] = (S[i, 1] + A[i, 1] / MN * h) * .985; U[i, 0] += S[i, 0] * h; U[i, 1] += S[i, 1] * h
                if i == 0 or i == nd - 1: U[i, 1] = DY; S[i, 1] = 0.0; w = X0[i, 0]; U[i, 0] = min(max(U[i, 0], w - (6 if i else 0)), w + (0 if i else 6)); S[i, 0] *= .9
                if U[i, 0] < 3: U[i, 0] = 3.0 if i else U[i, 0]; S[i, 0] = max(0.0, S[i, 0])
                if U[i, 0] > CW - 3 and i != nd - 1: U[i, 0] = CW - 3; S[i, 0] = min(0.0, S[i, 0])
                if U[i, 1] > FL - 3: U[i, 1] = FL - 3; S[i, 1] = min(0.0, S[i, 1]); S[i, 0] *= .9
            Q = P.copy()
            for i in range(n):
                if on[i]: V[i, 1] += G * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
            I, J, rm = near(P, Rr, on, n); w_ = 0.0
            for it in range(5):
                push(P, Rr, I, J, 2.4, Wt)
                for i in range(n):
                    if not on[i]: continue
                    if P[i, 0] < R: P[i, 0] = R
                    elif P[i, 0] > CW - R: P[i, 0] = CW - R
                    if P[i, 1] > FL - R:
                        P[i, 1] = FL - R; P[i, 0] = Q[i, 0] + (P[i, 0] - Q[i, 0]) * .9
                        if hit[i] < 2:
                            hit[i] = 2
                            if nh < len(HT): HT[nh, 0] = t; HT[nh, 1] = P[i, 0]; HT[nh, 2] = min(1.0, abs(V[i, 1]) / 1100); HT[nh, 3] = 1; nh += 1
                    if P[i, 1] < DY - 14 or P[i, 1] > DY + 330: continue
                    for e in range(nd - 1):
                        if not ok[e]: continue
                        ax, ay, ex, ey = U[e, 0], U[e, 1], U[e + 1, 0] - U[e, 0], U[e + 1, 1] - U[e, 1]; u = min(1.0, max(0.0, ((P[i, 0] - ax) * ex + (P[i, 1] - ay) * ey) / (ex * ex + ey * ey + 1e-9))); dx, dy = P[i, 0] - ax - u * ex, P[i, 1] - ay - u * ey; d = math.hypot(dx, dy); c = R + 3.0
                        if d >= c or d < 1e-6: continue
                        g = min(2.4, c - d); nx, ny = dx / d, dy / d
                        if cut < 0 and ny > 0: nx, ny = 0.0, -1.0; g = min(2.4, c + d)              # пока мост цел, шар всегда сверху
                        P[i, 0] += nx * g; P[i, 1] += ny * g; w_ -= ny * g; y = g / h / MN; S[e, 0] -= nx * y * (1 - u); S[e, 1] -= ny * y * (1 - u); S[e + 1, 0] -= nx * y * u; S[e + 1, 1] -= ny * y * u
                        if hit[i] < 1:
                            hit[i] = 1
                            if nh < len(HT): HT[nh, 0] = t; HT[nh, 1] = P[i, 0]; HT[nh, 2] = min(1.0, abs(V[i, 1]) / 1100); HT[nh, 3] = 0; nh += 1
            load += (w_ / (h * h) / G - load) * .006
            for e in range(len(I)):                                                     # трение шаров друг о друга
                a, b = I[e], J[e]; dx, dy = P[b, 0] - P[a, 0], P[b, 1] - P[a, 1]; dd = math.hypot(dx, dy)
                if dd > 2 * R + .25 or dd < 1e-6: continue
                tx, ty = -dy / dd, dx / dd; w = (((P[b, 0] - Q[b, 0]) - (P[a, 0] - Q[a, 0])) * tx + ((P[b, 1] - Q[b, 1]) - (P[a, 1] - Q[a, 1])) * ty) * .10; P[a, 0] += tx * w; P[a, 1] += ty * w; P[b, 0] -= tx * w; P[b, 1] -= ty * w
            for i in range(n):
                if not on[i]: continue
                V[i, 0] = (P[i, 0] - Q[i, 0]) / h * .996; V[i, 1] = (P[i, 1] - Q[i, 1]) / h * .996; v = math.hypot(V[i, 0], V[i, 1])
                if v > 1500: V[i] *= 1500 / v
            if cut < 0 and load > lim:
                tb = t; best = -1.0
                for b in range(len(bar)):                                               # рвётся самый натянутый стержень; настил под ним за ним
                    if abs(st[b]) > best and (nd != 8 or b >= 7) and min(U[bar[b, 0], 0], U[bar[b, 1], 0]) > 60 and max(U[bar[b, 0], 0], U[bar[b, 1], 0]) < CW - 60: best = abs(st[b]); cut = b
                x = (U[bar[cut, 0], 0] + U[bar[cut, 1], 0]) / 2; ok[cut] = False
                for b in range(len(bar)):
                    lo, hi = min(U[bar[b, 0], 0], U[bar[b, 1], 0]), max(U[bar[b, 0], 0], U[bar[b, 1], 0])
                    if lo - 4 <= x <= hi + 4: ok[b] = False
                bend = .12 if nd == 8 else 1.0
        O[f] = P; D[f] = U; LD[f] = load
        for b in range(len(bar)): E[f, b] = st[b] if ok[b] else 9.0
    return O, D, E, LD, tb, cut, HT[:nh], k


def sim(seed=1):
    F = int(END * FPS); u = np.arange(N) / (N - 1); born = T0 + (T1 - T0) * u ** .55; rec = Rec(); L = Log(); Z = {}; c = np.searchsorted(born, np.arange(F) / FPS, "right")
    def go(k):
        X, T, B3, nd = frame_(k); bar = np.array([(a, b) for a, b, _ in T], np.int64); kb = np.array([v for *_, v in T], float); ix = {(min(a, b), max(a, b)): i for i, (a, b) in enumerate(bar)}; tri = np.array([(a, b, c_, ix[(a, b)], ix[(b, c_)]) for a, b, c_, _ in B3], np.int64).reshape(-1, 5); kt = np.array([v for *_, v in B3], float); q = np.random.default_rng(int(seed)); bx = R + 4 + (CW - 2 * R - 8) * ((np.arange(N) * .6180339887 + q.uniform()) % 1); return (*play(F, born, bx, X, bar, kb, tri, kt, nd, LIM[k]), bar)
    with ThreadPoolExecutor(3) as ex: A = list(ex.map(go, range(3)))
    held = []
    for k, (O, D, E, LD, tb, cut, HT, kk, bar) in enumerate(A):
        n = int(np.searchsorted(born, tb, "right")) if tb > 0 else -1; held.append(n); y = D[:, :, 1].max(1) - DY; print(NAME[k], "сломался в", round(tb, 2), "шаров", n, "вес", round(float(LD[int(tb * 60) - 1]) if tb > 0 else LD.max()), "прогиб", y[[60, 240, 420, 700, 780]].round(1), "натяжение", np.abs(np.where(E[: int(max(1, tb * 60))] > 8, 0, E[: int(max(1, tb * 60))])).max().round(4)); O[..., 0] += XS[k]; D[..., 0] += XS[k]; Z |= {f"O{k}": O, f"D{k}": D, f"E{k}": E, f"B{k}": bar}; [L(h, a, XS[k] + x, v, k) for h, x, v, a in HT]; L(tb, 2, XS[k] + CW / 2, 1, k)
    [rec.shot(cnt=max(1, v)) for v in c]; rec.save(20, held=np.array(held), tb=np.array([a[4] for a in A]), cut=np.array([a[5] for a in A]), ev=L.arr(), **Z)


class Scene(Fast):
    NO = 20; ROWS = [[("SAME STEEL,", WHITE)], [("3 SHAPES:", YEL)], [("WHICH BRIDGE HOLDS", WHITE)], [("THE MOST BALLS?", RED)]]; LABEL = "BALLS ON EACH"; SIZE = 74; EVERY = 2

    def setup(s): s.sky = np.zeros((1080, 1920, 3), np.float32); [shape(s.sky, [(x, 100), (x + CW, 100), (x + CW, FL + 4), (x, FL + 4)], (28, 44, 100), (122, 70, 98)) for x in XS]; s.C = hues(np.linspace(.0, .86, N)).astype(np.float32); s.tb = s.z["tb"]; h = s.z["held"]; s.last(float(s.tb[2]) + .15, f"TRIANGLES HOLD {h[2] / h[0]:.0f}× MORE!"); s.top = [np.quantile(np.abs(np.where(s.z[f"E{k}"][: int(s.tb[k] * FPS)] > 8, 0, s.z[f"E{k}"][: int(s.tb[k] * FPS)])).max(0), 1.0) for k in range(3)]

    def draw(s, f, i, t):
        f += s.sky; G_ = (96, 104, 130); line(f, [(XS[0] - 6, FL + 6), (XS[2] + CW + 6, FL + 6)], 8, G_)
        for k in range(3):
            x = XS[k]; e = t - float(s.tb[k]); [line(f, [(v, 168), (v, FL + 6)], 7, G_) for v in (x - 4.5, x + CW + 4.5)]; X = s.z[f"O{k}"][i].astype(float); m = X[:, 1] > -30; splat(f, X[m, 0], X[m, 1], np.full(int(m.sum()), R), s.C[m]); D, E, B_ = s.z[f"D{k}"][i].astype(float), s.z[f"E{k}"][max(0, i - 4):i + 1].mean(0), s.z[f"B{k}"]; ok = s.z[f"E{k}"][i] < 8; q = np.clip(np.abs(E) / s.top[k], 0, 1) if e < 0 else np.zeros(len(B_)); q = q[:, None] ** 1.6
            C = np.where(q < .5, np.array([[236., 240, 250]]) * (1 - 2 * q) + np.array([[255., 219, 71]]) * 2 * q, np.array([[255., 219, 71]]) * (2 - 2 * q) + np.array([[255., 58, 52]]) * (2 * q - 1)); segs(f, np.hstack([D[B_[ok, 0]], D[B_[ok, 1]]]), TH[k] + (2.4 if k != 1 else 0), C[ok]); [line(f, [(a, DY + 13), (b, DY + 13)], 10, G_) for a, b in ((x - 2, x + 12), (x + CW - 12, x + CW + 2))]
            if k != 1: [dot(f, *p, 5.0, WHITE) for p in D]
            box(f, x + CW / 2, 92, CW / 2 + 8, 66, 14, (22, 25, 38), (22, 25, 38), 1.0, 4.0, G_); say(f, NAME[k], x + CW / 2, 72, 40, YEL if k == 2 and t > s.tb[2] else WHITE)
            if e >= 0: say(f, f"BROKE AT {int(s.z['held'][k]):,}", x + CW / 2, 126, 34, RED, min(1.0, e / .12)); y = float(np.median(D[:, 1])) if e < .1 else DY + 40; rings(f, x + CW / 2, DY + 22, e, 170, WHITE, .4, 10); burst(f, x + CW / 2, DY + 22, e, 5 + k, 26, 560, WHITE, .55, 5)
            else: say(f, "HOLDS", x + CW / 2, 126, 34, (150, 160, 190), min(1.0, t / .3))


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
