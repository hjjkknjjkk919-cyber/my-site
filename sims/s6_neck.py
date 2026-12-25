"""s2d06 №4 «Песочные часы»: шар не лезет в горлышко — делится надвое, и так, пока не пройдёт. Откуда: «Vivid Sims» LqFNwE4StRA, 4-я механика, 2:08–2:50.
С кадров снято: чёрный фон, контур песочных часов, 16 → 32 → 128 → 832 → 2,048, мелочь сыплется вниз слоями. Своё: делится не вся куча разом, а только тот, кто застрял; радуга по родству, поэтому внизу ложатся полосы; надпись, счётчик.
python3 s6_neck.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, Fast, Rec, main, near, push, settle, splat, plate, lay, hue_rgb

SPEC = dict(tag="s6_neck", ref="Vivid Sims LqFNwE4StRA, песочные часы, 2:08–2:50")
CX, CY, HH, WB, WN, R0, KN = 1235.0, 540.0, 430.0, 400.0, 16.0, 166.0, 11; N = 1 << KN; RK = R0 / 2 ** (np.arange(KN + 1) / 2)
YY = np.arange(1080.0); _u = np.minimum(1, np.abs(YY - CY) / HH); WT = WN + (WB - WN) * np.sin(np.minimum(1, _u / .90) * np.pi / 2) ** 1.25                       # полуширина колбы на каждой высоте
CK = np.interp(np.arange(KN + 1), [0, KN - 1, KN], [2.25, 3.5, 0.0]); TK = np.interp(np.arange(KN + 1), [0, 1, 2, 4, 6, KN], [.28, .46, .78, .86, .78, .62])                          # на какой ширине застревает и сколько терпит, пока не поделится


@njit(cache=True)
def wid(y, WT): y = min(1078.0, max(0.0, y)); i = int(y); return WT[i] + (WT[i + 1] - WT[i]) * (y - i)


@njit(cache=True)
def walls(P, R, on, n, WT, N_, K):
    """Стекло колбы: крупный шар ищет точку касания вдоль всей дуги, мелкому хватает касательной."""
    for i in range(n):
        if not on[i]: continue
        x, y, r = P[i, 0] - 1235.0, P[i, 1], R[i]
        if y + r > 970: P[i, 1] = 970 - r; N_[i, 0] = 0; N_[i, 1] = -1; K[i] = 1
        if y - r < 110: P[i, 1] = 110 + r
        y = P[i, 1]
        if r < 14:
            w = wid(y, WT); d = wid(y + 1, WT) - wid(y - 1, WT); d *= .5; c = 1 / math.sqrt(1 + d * d); s = 1.0 if x > 0 else -1.0; e = r - (w - abs(x)) * c
            if e > 0: P[i, 0] -= s * c * e; P[i, 1] += d * c * e; N_[i, 0] = -s * c; N_[i, 1] = d * c; K[i] = 2
        else:
            for s in (-1.0, 1.0):
                b = r; bx = by = 0.0
                for k in range(41):
                    yy = y + r * (k / 20 - 1); wx = s * wid(yy, WT); d = math.hypot(x - wx, y - yy)
                    if d < b: b = d; bx, by = (x - wx) / (d + 1e-9), (y - yy) / (d + 1e-9)
                if b < r: P[i, 0] += bx * (r - b); P[i, 1] += by * (r - b); x = P[i, 0] - 1235.0; y = P[i, 1]; N_[i, 0] = bx; N_[i, 1] = by; K[i] = 2


@njit(cache=True)
def run(P, V, R, L, hu, on, tz, tb, st, n, WT, RK, CK, TK, t0, h, sub, it, g, U, hits, nh, spl, ns, thru):
    for q in range(sub):
        t = t0 + q * h; Q = P[:n].copy(); K = np.zeros(n, np.int64); N_ = np.zeros((n, 2)); W_ = np.ones(n)
        for i in range(n): R[i] = RK[L[i]] * min(1.0, .80 + .20 * (t - tb[i]) / .10); V[i, 1] += g * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        I, J, rm = near(P, R, on, n, .25); C = np.zeros(n)
        for m in range(len(I)):
            if math.hypot(P[I[m], 0] - P[J[m], 0], P[I[m], 1] - P[J[m], 1]) < (R[I[m]] + R[J[m]]) * 1.03: C[I[m]] = 1; C[J[m]] = 1
        for _ in range(it): push(P, R, I, J, 5.0, W_); walls(P, R, on, n, WT, N_, K)
        nh = settle(P, V, Q, K, N_, on, st, n, h, .9992, .10, 12.0, 60.0, 950.0, hits, nh, t, 90.0); m = n
        for i in range(m):
            if thru[i] < 0 and P[i, 1] > 545: thru[i] = t
            k = L[i]
            if C[i] and P[i, 1] > 600: V[i, 0] *= .965; V[i, 1] *= .985
            v = math.hypot(V[i, 0], V[i, 1])
            if k < len(RK) - 1 and P[i, 1] < 545: tz[i] += h * (3.5 if k > 2 and wid(P[i, 1], WT) < CK[k] * RK[k] else 1.0 if v < 220 else .35)
            if tz[i] > TK[k] * (.8 + .4 * U[(i * 7 + k) % 997]) or (k < len(RK) - 1 and 522 < P[i, 1] < 545):
                a = (U[(i * 13 + 5 * k) % 997] - .5) * 1.1; r = RK[k + 1]; j = n; n += 1; spl[ns, 0], spl[ns, 1], spl[ns, 2], spl[ns, 3] = t, P[i, 0], P[i, 1], k; ns += 1; ex, ey = math.cos(a) * r * .62, math.sin(a) * r * .62; w = .5 ** (k + 2)
                for o, s in ((j, 1.0), (i, -1.0)): P[o, 0], P[o, 1] = P[i, 0] + s * ex * (1 if o == j else 1), P[i, 1] + s * ey; V[o, 0], V[o, 1] = V[i, 0] * .5 + s * math.cos(a) * 60, V[i, 1] * .5; L[o] = k + 1; on[o] = True; tb[o] = t; tz[o] = 0; hu[o] = hu[i] + s * w; thru[o] = -1.0
                hu[i] = hu[j] - 2 * w; P[i, 0] = P[j, 0] - 2 * ex; P[i, 1] = P[j, 1] - 2 * ey
    return n, nh, ns


def sim(g=1500.0, seed=3, save=1):
    rg = np.random.default_rng(int(seed)); P, V = np.zeros((N, 2)), np.zeros((N, 2)); R = np.zeros(N); L = np.zeros(N, np.int64); hu = np.zeros(N); on = np.zeros(N, np.bool_); tz = np.zeros(N); tb = np.full(N, -9.0); st = np.zeros(N, np.int64); hits = np.zeros((300000, 6)); spl = np.zeros((N + 9, 4)); thru = np.full(N, -1.0); U = rg.random(997); rec = Rec(); n, nh, ns = 1, 0, 0; P[0] = CX + 6, 282.0; on[0] = True; hu[0] = .5; HU = []; end = 0
    for fi in range(int(25 * FPS)):
        t = fi / FPS; rec.shot(P[:n], R[:n] if fi else np.full(1, R0), on[:n], cnt=n); HU.append(np.c_[hu[:n], t - tb[:n]].astype(np.float32)); n, nh, ns = run(P, V, R, L, hu, on, tz, tb, st, n, WT, RK, CK, TK, t, 1 / FPS / 6, 6, 4, g, U, hits, nh, spl, ns, thru)
        if not end and n == N and (thru[:n] >= 0).all(): end = t
        if end and t > end + .95: break
    c = np.array([q["cnt"] for q in rec.rows]); print("2,4,…,2048 на", [round(float(np.argmax(c >= 2 ** k)) / FPS, 1) for k in range(1, KN + 1)], "последний прошёл на", round(end, 2), "прошли", int((thru[:n] >= 0).sum()))
    if save: rec.save(4, look=np.concatenate(HU), split=spl[:ns], thru=thru[:n], hits=hits[:nh], tend=end)


class Scene(Fast):
    NO = 4; ROWS = [[("TOO BIG TO FIT?", WHITE)], [("SPLIT IN TWO.", RED)], [("HOW SMALL", WHITE)], [("MUST IT GET?", WHITE)]]; LABEL = "BALLS"; SIZE = 86; EVERY = 4

    def setup(s):
        y = np.arange(110, 971, 3.0); w = np.interp(y, YY, WT); Lf, Rt = np.c_[CX - w - 4, y], np.c_[CX + w + 4, y]
        def glass(d, p, k): d.polygon(p(np.r_[Lf, Rt[::-1]]), fill=(150, 185, 255, 16))
        def edge(d, p, k):
            for q in (Lf, Rt): d.line(p(q), fill=(255, 255, 255, 255), width=8 * k, joint="curve")
            for v in (106, 974): d.line(p([(CX - WB - 34, v), (CX + WB + 34, v)]), fill=(255, 255, 255, 255), width=14 * k); [d.ellipse((x - 7 * k, z - 7 * k, x + 7 * k, z + 7 * k), fill=(255, 255, 255, 255)) for x, z in p([(CX - WB - 34, v), (CX + WB + 34, v)])]
        s.back, s.edge = plate(glass), plate(edge)

    def draw(s, f, i, t):
        lay(f, s.back); p, r, _ = s.at(i); a, b = s.off[i], s.off[i + 1]; q = s.z["look"][a:b]; c = hue_rgb(.985 + .92 * q[:, 0]).astype(np.float32); k = np.exp(-np.maximum(q[:, 1], 0) / .07)[:, None] * .7; c = c + (255 - c) * k.astype(np.float32); splat(f, p[:, 0], p[:, 1], r, c); lay(f, s.edge)


PAIRS = [(129, .1), (136, 2.0), (142, 4.5), (150, 8.0), (158, 13.0), (168, 17.5)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 591.0)
