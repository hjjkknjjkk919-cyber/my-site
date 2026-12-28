"""s2d07 №12 «150 магнитов»: каждый кружок — магнит с красным и синим концом; их отпустили — на сколько кусков они соберутся? Откуда: Neon Clash VExo1T82HAM, 150 магнитов в круге, 3:03–3:16.
Своё: считаем куски (150 → 1), у каждого куска свой цвет ободка, при слиянии цвет забирает больший; тарелка понемногу становится чашей, поэтому последние куски сами съезжаются.
python3 s7_magnets.py sim | sheet [сек…] | ref | check | render"""
import math, sys
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, GREY, DIM, Fast, Rec, main, say, rings, line, dot, circle, shine, hue_rgb, io, shape, disc

SPEC = dict(tag="s7_magnets", ref="Neon Clash VExo1T82HAM, 150 магнитов, 3:03–3:16")
CX, CY, R = 1290.0, 540.0, 500.0; M, RB = 150, 21.0; HOLD = .55; END = 17.05


def start(seed):
    """Магниты разложены просторно, концами куда попало."""
    q = np.random.default_rng(seed); d = 2 * R * math.sqrt(.80 / M); P = []; y = -R; k = 0
    while y < R:
        x = -R + (k % 2) * d / 2
        while x < R:
            if math.hypot(x, y) < R - RB - 6: P.append((x, y))
            x += d
        y += d * .866; k += 1
    P = np.array(P); P = P[np.argsort(np.hypot(*P.T) + q.uniform(0, 30, len(P)))[:M]] if len(P) >= M else None; return P + q.uniform(-5, 5, P.shape), q.uniform(0, 6.2832, M)


@njit(cache=True)
def run(P, A, S, n, sub, R, r, hold, drag, spin, b0, b1, t0, t1, out, ang, hits):
    m = len(P); h = 1 / (60.0 * sub); V = np.zeros((m, 2)); O = np.zeros(m); F = np.zeros((m, 2)); T = np.zeros(m); Q = P.copy(); nh = 0; seen = np.full((m, m), -9.0); wall = np.full(m, -9.0)
    for f in range(n * sub):
        t = f * h
        if f % sub == 0: out[f // sub] = P; ang[f // sub] = A
        k = b0 + (b1 - b0) * min(1.0, max(0.0, (t - t0) / (t1 - t0)))
        for i in range(m): F[i, 0] = -k * P[i, 0]; F[i, 1] = -k * P[i, 1]; T[i] = 0
        if t >= hold.min():
            g = min(1.0, (t - hold.min()) / .25)
            for i in range(m):
                ax, ay = math.cos(A[i]), math.sin(A[i])
                for j in range(i):
                    dx, dy = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1]; d2 = dx * dx + dy * dy
                    if d2 > 250000: continue
                    d = max(2 * r * .98, math.sqrt(d2)); ux, uy = dx / d, dy / d; bx, by = math.cos(A[j]), math.sin(A[j]); a, b, c = ax * ux + ay * uy, bx * ux + by * uy, ax * bx + ay * by; w = 3 * S * g / d ** 4; fx = w * (a * bx + b * ax + (c - 5 * a * b) * ux); fy = w * (a * by + b * ay + (c - 5 * a * b) * uy); F[i, 0] += fx; F[i, 1] += fy; F[j, 0] -= fx; F[j, 1] -= fy
                    v = S * g / d ** 3; T[i] += v * (ax * (3 * b * uy - by) - ay * (3 * b * ux - bx)); T[j] += v * (bx * (3 * a * uy - ay) - by * (3 * a * ux - ax))
        for i in range(m):
            Q[i] = P[i]
            if t < hold[i]: V[i] = 0; O[i] = 0; continue
            V[i, 0] = (V[i, 0] + F[i, 0] * h) * (1 - drag * h); V[i, 1] = (V[i, 1] + F[i, 1] * h) * (1 - drag * h); q = math.hypot(V[i, 0], V[i, 1])
            if q > 900: V[i, 0] *= 900 / q; V[i, 1] *= 900 / q
            P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h; O[i] = (O[i] + T[i] / (.5 * r * r) * h) * (1 - spin * h); O[i] = max(-40.0, min(40.0, O[i])); A[i] += O[i] * h
        for it in range(10):
            for i in range(m):
                for j in range(i):
                    dx, dy = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1]; d2 = dx * dx + dy * dy
                    if d2 < 4 * r * r and d2 > 1e-9:
                        d = math.sqrt(d2); a, b = 0.0 if t < hold[i] else 1.0, 0.0 if t < hold[j] else 1.0; q = (2 * r - d) / d / max(1.0, a + b); P[i, 0] += dx * q * a; P[i, 1] += dy * q * a; P[j, 0] -= dx * q * b; P[j, 1] -= dy * q * b
                        if it == 0:
                            v = -((V[i, 0] - V[j, 0]) * dx + (V[i, 1] - V[j, 1]) * dy) / d
                            if t - seen[i, j] > .12 and v > 18 and nh < len(hits): hits[nh, 0] = t; hits[nh, 1] = P[i, 0] - dx / 2; hits[nh, 2] = P[i, 1] - dy / 2; hits[nh, 3] = v; hits[nh, 4] = i; hits[nh, 5] = j; nh += 1
                            seen[i, j] = t
                d = math.hypot(P[i, 0], P[i, 1])
                if d > R - r: P[i, 0] *= (R - r) / d; P[i, 1] *= (R - r) / d
        for i in range(m): V[i, 0] = (P[i, 0] - Q[i, 0]) / h; V[i, 1] = (P[i, 1] - Q[i, 1]) / h
    return nh


@njit(cache=True)
def pieces(X, r, lab, num, sz):
    """Куски: сцепились ближе 1,6 px, разошлись дальше 7. При слиянии имя (цвет) остаётся у большего куска."""
    n, m, _ = X.shape; L = np.zeros((m, m), np.bool_); own = np.arange(m)
    for f in range(n):
        for i in range(m):
            for j in range(i): d = math.hypot(X[f, i, 0] - X[f, j, 0], X[f, i, 1] - X[f, j, 1]) - 2 * r; L[i, j] = d < (7.0 if L[i, j] else 1.6); L[j, i] = L[i, j]
        c = np.full(m, -1); k = 0; st = np.zeros(m, np.int64)
        for i in range(m):
            if c[i] >= 0: continue
            c[i] = k; p = 1; st[0] = i
            while p:
                p -= 1; a = st[p]
                for b in range(m):
                    if L[a, b] and c[b] < 0: c[b] = k; st[p] = b; p += 1
            k += 1
        size = np.zeros(k, np.int64); best = np.full(k, -1); old = np.bincount(own, minlength=m)
        for i in range(m): size[c[i]] += 1
        for q in range(k):                                                      # чей цвет был у большинства в этом куске
            cnt = np.zeros(m, np.int64)
            for i in range(m):
                if c[i] == q: cnt[own[i]] += 1
            best[q] = cnt.argmax()
        used = np.zeros(m, np.bool_); o = np.argsort(-size)
        for q in o:
            if used[best[q]]:
                for z in range(m):
                    if not used[z]: best[q] = z; break
            used[best[q]] = True
        for i in range(m): own[i] = best[c[i]]; lab[f, i] = own[i]; sz[f, i] = size[c[i]]
        num[f] = k


def freed(P, wave): return HOLD + wave * (np.argsort(np.argsort(np.hypot(*P.T))) / (M - 1)) ** .85              # отпускаем от середины к краю


def play(seed=1, S=.8e9, drag=2.6, spin=5.0, b0=.0, b1=.42, t0=10.5, t1=17.0, secs=END, wave=9.0):
    P, A = start(int(seed)); hold = freed(P, wave); n = int(secs * FPS); out = np.zeros((n, M, 2)); ang = np.zeros((n, M)); hits = np.zeros((60000, 6)); nh = run(P.copy(), A.copy(), S, n, 8, R, RB, hold, drag, spin, b0, b1, t0, t1, out, ang, hits); lab = np.zeros((n, M), np.int64); num = np.zeros(n, np.int64); sz = np.zeros((n, M), np.int64); pieces(out, RB, lab, num, sz); return out, ang, hits[:nh], lab, num, sz


def sim(seed=1, **k):
    out, ang, hits, lab, num, sz = play(seed, **k); n = len(num); c = np.array([np.median(num[max(0, i - 4):i + 5]) for i in range(n)]).astype(int); one = next((i for i in range(n) if c[i:].max() == 1), None); rec = Rec(); [rec.shot(cnt=c[i]) for i in range(n)]
    rec.save(12, X=out.astype(np.float32), A=ang.astype(np.float32), hits=hits, lab=lab.astype(np.int16), sz=sz.astype(np.int16), hold=freed(start(int(seed))[0], 9.0), one=-1.0 if one is None else one / FPS); print("куски по секундам", c[::60].tolist(), "один кусок с", None if one is None else round(one / FPS, 2), "щелчков", len(hits))


class Scene(Fast):
    NO = 12; ROWS = [[("150 MAGNETS.", WHITE)], [("LET THEM GO.", WHITE)], [("HOW MANY", WHITE)], [("PIECES LEFT?", RED)]]; LABEL = "PIECES"; SIZE = 86; EVERY = 3

    def setup(s):
        q = np.random.default_rng(3); s.col = hue_rgb((np.arange(M) * .61803) % 1).astype(float); s.stop = float(s.z["one"]); s.stop > 0 and s.last(s.stop, "ONLY 1!")
        L = s.z["lab"]; s.C = s.col[L].astype(np.float32)                                    # цвет ободка плавно переходит к новому хозяину
        for i in range(1, len(L)): s.C[i] = s.C[i - 1] + (s.C[i] - s.C[i - 1]) * .22

    def draw(s, f, i, t):
        circle(f, CX, CY, R, 8.0, np.array(WHITE, float)); X, A, C = s.z["X"][i].astype(float) + (CX, CY), s.z["A"][i].astype(float), s.C[i].astype(float); h = s.z["hits"]
        wait = s.z["hold"] > t; q = np.random.default_rng(i // 2); X = X + q.uniform(-1.1, 1.1, X.shape) * wait[:, None]; late = np.sort(s.z["hold"]); r0 = np.sort(np.hypot(*(s.z["X"][0].astype(float)).T)); u = float(np.interp(t, late, r0)); g = float(np.clip((t - HOLD) / .2, 0, 1)) * float(np.clip((late[-1] + .5 - t) / .5, 0, 1)); w_ = u + 14 + 40 * max(0.0, t - late[-1])
        if g > 0 and w_ < R - 2: dot(f, CX, CY, w_ + 16, (120, 190, 255), .16 * g, w_ - 10); dot(f, CX, CY, w_ + 2.2, (200, 230, 255), .75 * g, w_ - 2.2)
        e = t - s.z["hold"]
        disc(f, X[:, 0], X[:, 1], np.zeros(M), np.full(M, RB + 7.0), C, np.full(M, .30)); disc(f, X[:, 0], X[:, 1], np.zeros(M), np.full(M, RB - .2), C, np.ones(M)); disc(f, X[:, 0], X[:, 1], np.zeros(M), np.full(M, RB - 3.4), np.tile(np.array([10, 12, 20.0]), (M, 1)), np.ones(M))
        b = np.linspace(-math.pi / 2, math.pi / 2, 15); r = RB - 4.6
        for j in range(M):
            for sg, c0, c1 in ((0, (255, 74, 66), (206, 26, 40)), (math.pi, (74, 134, 255), (28, 70, 214))): a = A[j] + sg; shape(f, np.c_[X[j, 0] + r * np.cos(a + b) + 1.1 * math.cos(a), X[j, 1] + r * np.sin(a + b) + 1.1 * math.sin(a)], c0, c1)
        z = np.flatnonzero((e >= 0) & (e < .30)); disc(f, X[z, 0], X[z, 1], np.full(len(z), RB - 1.0), np.full(len(z), RB + 5.0) + 16 * e[z] / .3, np.full((len(z), 3), 255.0), .8 * (1 - e[z] / .3)); disc(f, X[:, 0] - 5.5, X[:, 1] - 6.5, np.zeros(M), np.full(M, 3.6), np.full((M, 3), 255.0), np.full(M, .62))
        w = h[(h[:, 0] <= t) & (h[:, 0] > t - .22) & (h[:, 3] > 60)]
        for q in w[np.argsort(-w[:, 3])][:26]: u = t - q[0]; k = min(1.0, q[3] / 420); rings(f, CX + q[1], CY + q[2], u, 14 + 30 * k, WHITE, .22, 3.5); u < .10 and dot(f, CX + q[1], CY + q[2], 9 * k * (1 - u / .10) + 1, (255, 250, 220), .9)
        if s.stop > 0 and t > s.stop: u = t - s.stop; u < .9 and [shine(f, X[j, 0], X[j, 1], 54.0, C[j], .55 * math.exp(-((u * 2.4 - np.hypot(*(X[j] - X.mean(0))) / 260) * 3.2) ** 2)) for j in range(M)]


PAIRS = [(0, .3), (0, 2.0), (0, 7.0), (0, 12.0), (0, 16.8)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
