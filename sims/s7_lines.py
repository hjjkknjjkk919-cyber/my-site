"""s2d07 №5 «Линии»: 200 цветных линий перемешаны. Шар несёт линию, пока не встретит ту, что должна стоять дальше. Выйдет ли радуга? Слова пользователя 28.12.2026: «…вместо галактики… линиями».
Своё: у Satisfying 2D Sims линии стоят веером и меняются сами; у нас их переставляют шары, перелетая через них (честная сортировка обменами: считается каждый), а шаров всё больше.
python3 s7_lines.py sim [зерно] | sheet [сек…] | render"""
import math, sys
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, hue_rgb, box, rings, shine, splat, cl, mixp

SPEC = dict(tag="s7_lines", idea="слова пользователя 28.12.2026: линии вместо галактик; тема Satisfying 2D Sims OKZltUoI7eE, кадры не повторяем")
N, WD = 200, 5.0; X0, X1, Y0, Y1 = 802.0, 1802.0, 96.0, 984.0; RB = 17.0; MAXB = 32


@njit(cache=True)
def play(A, P, V, T0, n, sec, fps=60, sub=8):
    """A — какой цвет стоит на месте i. Шар идёт вправо: передним краем толкает линию вперёд, пока следующая должна стоять левее."""
    F = int(sec * fps); Rk = np.zeros((F, N), np.int16); X = np.zeros((F, n, 2)); C = np.zeros((F, n), np.int16) - 1; cnt = np.zeros(F); h = 1.0 / fps / sub; c = 0; EV = np.zeros((40000, 3)); BO = np.zeros((6000, 4)); nb = 0; done = -1.0
    for f in range(F):
        Rk[f] = A; X[f] = P; cnt[f] = c
        for s in range(sub):
            t = (f + s / sub) / fps
            for b in range(n):
                if t < T0[b]: continue
                for q in range(2):
                    o = P[b, q]; P[b, q] += V[b, q] * h; lo = (X0 if q == 0 else Y0) + RB; hi = (X1 if q == 0 else Y1) - RB
                    if P[b, q] < lo or P[b, q] > hi:
                        P[b, q] = 2 * (lo if P[b, q] < lo else hi) - P[b, q]; V[b, q] = -V[b, q]
                        if nb < len(BO): BO[nb] = np.array([t, P[b, 0], P[b, 1], float(b)]); nb += 1
                    elif q == 0:
                        d = 1 if V[b, 0] > 0 else -1; a0 = int(math.floor((o + d * RB - X0) / WD - (.0 if d > 0 else 1.0))); a1 = int(math.floor((P[b, 0] + d * RB - X0) / WD - (.0 if d > 0 else 1.0)))
                        i = a0
                        while i != a1:
                            i += d; j = i - d
                            if 0 <= i < N and 0 <= j < N and (A[j] - A[i]) * d > 0:
                                A[j], A[i] = A[i], A[j]
                                if c < len(EV): EV[c] = np.array([t, float(i), float(A[i])])
                                c += 1; C[f, b] = A[i]
        if done < 0:
            ok = True
            for i in range(N - 1): ok = ok and A[i] < A[i + 1]
            if ok: done = f / fps
    return Rk, X, C, cnt, EV[:c], BO[:nb], done


def make(seed, sec=19.0, v0=760.0, gap=3.3):
    q = np.random.default_rng(int(seed)); A = q.permutation(N).astype(np.int64); n = MAXB; T0 = np.concatenate([[0.0]] + [np.full(2 ** g, .9 + gap * g) for g in range(5)])[:n]; P = np.zeros((n, 2)); V = np.zeros((n, 2)); P[0] = X0 + 140, 560; a = math.radians(33); V[0] = v0 * math.cos(a), -v0 * math.sin(a)
    for g in range(5):                                                             # каждый раз из каждого шара выходит ещё один
        for k in range(2 ** g): j = 2 ** g + k; P[j] = where(P[k], V[k], T0[j] - T0[k], k); s = np.sign(vel(P[k], V[k], T0[j] - T0[k])); b = math.radians(q.uniform(18, 48)); V[j] = -s[0] * v0 * math.cos(b), s[1] * v0 * math.sin(b)
    return A, P, V, T0, n, sec


def fold(x, lo, hi): L = hi - lo; u = (x - lo) % (2 * L); return lo + (u if u < L else 2 * L - u), (1 if u < L else -1)
def where(p, v, t, k): return np.array([fold(p[q] + v[q] * t, (X0, Y0)[q] + RB, (X1, Y1)[q] - RB)[0] for q in (0, 1)])
def vel(p, v, t): return np.array([v[q] * fold(p[q] + v[q] * t, (X0, Y0)[q] + RB, (X1, Y1)[q] - RB)[1] for q in (0, 1)])


def sim(seed=1, tail=2.1):
    best = None
    for z in range(int(seed), int(seed) + 12):
        a = make(z, 24.0); T0 = a[3]; r = play(a[0].copy(), a[1].copy(), a[2].copy(), T0, a[4], a[5]); print(z, "обменов", len(r[4]), "готово", round(r[6], 2)); w = abs(r[6] - 17.2) if r[6] > 0 else 99
        if best is None or w < best[0]: best = (w, z, r, T0)
    _, z, (Rk, X, C, cnt, EV, BO, done), T0 = best; m = int((done + tail) * FPS); rec = Rec(); [rec.shot(cnt=max(1, c)) for c in cnt[:m]]; rec.save(32, rk=Rk[:m], X=X[:m], C=C[:m], ev=EV, bo=BO[BO[:, 0] < m / FPS], T0=T0, done=done); print("взято", z, "готово", done)


@njit(cache=True)
def stripes(f, Y, X, C, hot):
    """Линии с мягким бликом посередине; X — где линия сейчас (едет на новое место)."""
    for k in range(len(X)):
        x0, x1 = X[k], X[k] + WD
        for x in range(int(x0), int(math.ceil(x1))):
            a = min(x + 1.0, x1) - max(float(x), x0)
            if a <= 0 or not (0 <= x < f.shape[1]): continue
            for y in range(int(Y0), int(Y1)): g = 1.0 - .30 * abs((y - Y0) / (Y1 - Y0) - .38); h = hot[k]; mixp(f, y, x, min(255.0, C[k, 0] * g + (255 - C[k, 0]) * h), min(255.0, C[k, 1] * g + (255 - C[k, 1]) * h), min(255.0, C[k, 2] * g + (255 - C[k, 2]) * h), a)


class Scene(Fast):
    NO = 32; ROWS = [[("THE BALLS CARRY", WHITE)], [("EVERY LINE", WHITE)], [("TO ITS PLACE", WHITE)], [("INTO A RAINBOW?", RED)]]; LABEL = "SWAPS"; SIZE = 74; EVERY = 2

    def setup(s):
        s.C = hue_rgb(np.linspace(0, .84, N)).astype(float); rk = s.z["rk"]; pos = np.argsort(rk, axis=1).astype(float); s.pos = pos; E = np.zeros_like(pos); E[0] = pos[0]
        for i in range(1, len(pos)): E[i] = E[i - 1] + (pos[i] - E[i - 1]) * .55
        s.E = E; s.last(float(s.z["done"]) + .05, "A PERFECT RAINBOW!")

    def draw(s, f, i, t):
        e = s.E[i]; m = np.abs(s.pos[i] - e); o = np.argsort(m); hot = np.clip(m * .10, 0, .55); u = t - float(s.z["done"])
        if u > 0: hot = np.maximum(hot, .75 * np.exp(-((e / N - (u / .8)) * 9) ** 2))
        stripes(f, 0, (X0 + e * WD)[o], s.C[o], hot[o]); box(f, (X0 + X1) / 2, (Y0 + Y1) / 2, (X1 - X0) / 2 + 9, (Y1 - Y0) / 2 + 9, 14, (0, 0, 0), a=0.0)
        for a, b, c, d in ((X0 - 8, Y0 - 8, X1 + 8, Y0), (X0 - 8, Y1, X1 + 8, Y1 + 8), (X0 - 8, Y0, X0, Y1), (X1, Y0, X1 + 8, Y1)): f[int(b):int(d), int(a):int(c)] = 255
        X = s.z["X"]; T0 = s.z["T0"]
        for b in np.flatnonzero(T0 <= t):
            k = np.arange(max(int(T0[b] * FPS) + 1, i - 7), i + 1); k = k if len(k) else np.array([i]); streak(f, X[k, b], RB, (0, 0, 0), .55); x, y = X[i, b]; g = min(1.0, .35 + (t - T0[b]) / .12); dot(f, x, y, (RB + 4) * g, (0, 0, 0)); splat(f, np.array([x]), np.array([y]), np.array([RB * g]), np.array([[255, 255, 255]], np.float32)); b and rings(f, x, y, t - T0[b], 54)
        for q in s.z["bo"][(s.z["bo"][:, 0] <= t) & (s.z["bo"][:, 0] > t - .2)]: rings(f, q[1], q[2], t - q[0], 34, sec=.2, w=4)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
