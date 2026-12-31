"""s2d09 «Узел или нет»: две верёвки лежат одинаково, но в одной нитки в перекрестьях перехлёстнуты иначе. Тянем за концы: одна затянется в узел, вторая распрямится.
Настоящее: чередование «над — под» даёт узел, а если верёвка при первом проходе всегда сверху, узла нет, как бы запутанно она ни лежала. Верёвка считается звеньями с толщиной, сквозь себя не проходит.
python3 s9_knot.py sim | sheet | render"""
import math
import numpy as np
from numba import njit
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, MX, WHITE, RED, YELLOW, Fast, Rec, Log, main, segs, io, dot, rings, burst, say, shape, tint

SPEC = dict(tag="s9_knot", idea="узел или нет: теория узлов на верёвке; слова пользователя «линии»")
LK = 8.0; RR = 11.5; XL, XR = 800.0, 1872.0; YA, YB = 262.0, 742.0; LOOK, PULL, HOLD = 2.0, 3.0, 1.35; ONE = LOOK + PULL + HOLD; YEL = (255, 219, 71); CA, CB = np.array([255., 150, 50]), np.array([70., 190, 255])


def plan(k):
    """Рисунок верёвки: 0 крендель, 1 цепочка петель, 2 цветок; концы уходят влево и вправо."""
    if k == 0: t = np.linspace(-2.06, 2.06, 900); P = np.stack([t ** 3 - 3 * t, -(t ** 4 - 4 * t * t)], 1) * (118, 52)
    elif k == 1: t = np.linspace(-1.2, 8 * np.pi + 1.2, 1600); P = np.stack([26.5 * t - 150 * np.sin(t), 112 * np.cos(t)], 1) * (.98, 1)
    else: t = np.linspace(.07, 4 * np.pi - .07, 1800); r = 118 * (1 + .46 * np.cos(3.5 * t)); P = np.stack([r * np.sin(t) * 1.55, r * np.cos(t)], 1)
    P = P - (P.min(0) + P.max(0)) / 2; return P


def lay(P, y):
    """Подвести концы к кольцам и разложить звенья через равный шаг; найти перекрестья."""
    P = P + ((XL + XR) / 2, y); a, b = P[0], P[-1]; j = lambda p, q: np.linspace(p, q, 60)[:-1] + np.stack([np.zeros(59), np.sin(np.linspace(0, np.pi, 60)[:-1]) * 0], 1); z = np.vstack([j(np.array([XL - 26, y]), a), P, j(np.array([XR + 26, y]), b)[::-1]])
    for _ in range(260): z[1:-1] = (z[:-2] + 2 * z[1:-1] + z[2:]) / 4
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(z, axis=0).T))]; n = int(d[-1] / LK); s = np.linspace(0, d[-1], n + 1); Q = np.stack([np.interp(s, d, z[:, c]) for c in (0, 1)], 1); X = []
    for i in range(n):
        for k in range(i + 6, n):
            p, r, q, w = Q[i], Q[i + 1] - Q[i], Q[k], Q[k + 1] - Q[k]; c = r[0] * w[1] - r[1] * w[0]
            if abs(c) < 1e-9: continue
            u = ((q - p)[0] * w[1] - (q - p)[1] * w[0]) / c; v = ((q - p)[0] * r[1] - (q - p)[1] * r[0]) / c
            if 0 <= u < 1 and 0 <= v < 1: X.append((i + u, k + v))
    return Q, X


def lift(Q, X, real):
    """Высота нитки в перекрестьях: узел — через одно, без узла — первый проход всегда сверху."""
    m = sorted([(a, j, 0) for j, (a, b) in enumerate(X)] + [(b, j, 1) for j, (a, b) in enumerate(X)]); top = {}; z = np.zeros(len(Q))
    for e, (s, j, w) in enumerate(m):
        up = (e % 2 == 0) if real else (w == 0)
        if j in top and top[j] == up: up = not up
        top.setdefault(j, up); z += (1 if up else -1) * 16.0 * np.exp(-((np.arange(len(Q)) - s) / 3.0) ** 2)
    return np.clip(z, -18, 18)


@njit(cache=True)
def pull(P, F, look, vel, sub=14):
    n = len(P); O = np.zeros((F, n, 3), np.float32); V = np.zeros((n, 3)); h = 1 / 60 / sub; stop = -1.0; go = 1.0; TS = np.zeros(F); NB = np.zeros((40000, 2), np.int64)
    for f in range(F):
        t = f / 60; st = 0.0
        if t < look: O[f] = P; continue
        for _ in range(sub):
            Q = P.copy(); P += V * h; sp = vel * min(1.0, max(0.0, t - look) / .5) * go
            for e in (0, 1): i = 0 if e == 0 else n - 1; P[i] = Q[i]; P[i, 0] += (-1 if e == 0 else 1) * sp * h; P[i, 2] = 0
            m2 = 0; c2 = (2 * RR + 7) ** 2
            for a in range(n):
                for b in range(a + 4, n):
                    dx = P[b, 0] - P[a, 0]; dy = P[b, 1] - P[a, 1]
                    if abs(dx) > 2 * RR + 7 or abs(dy) > 2 * RR + 7: continue
                    if dx * dx + dy * dy + (P[b, 2] - P[a, 2]) ** 2 < c2 and m2 < len(NB): NB[m2, 0] = a; NB[m2, 1] = b; m2 += 1
            for it in range(18):
                for q in range(n - 1):
                    a = q if it % 2 == 0 else n - 2 - q; dx, dy, dz = P[a + 1, 0] - P[a, 0], P[a + 1, 1] - P[a, 1], P[a + 1, 2] - P[a, 2]; d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; g = .5 * (d - LK) / d; wa, wb = (0.0, 2.0) if a == 0 else (2.0, 0.0) if a == n - 2 else (1.0, 1.0)
                    P[a, 0] += dx * g * wa; P[a, 1] += dy * g * wa; P[a, 2] += dz * g * wa; P[a + 1, 0] -= dx * g * wb; P[a + 1, 1] -= dy * g * wb; P[a + 1, 2] -= dz * g * wb
                for sk, mn in ((2, 1.95 * LK), (4, 3.5 * LK)):                                 # жёсткость на изгиб: мелкой ряби у верёвки не бывает
                    for a in range(n - sk):
                        b = a + sk; dx, dy, dz = P[b, 0] - P[a, 0], P[b, 1] - P[a, 1], P[b, 2] - P[a, 2]; d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
                        if d < mn: g = .25 * (mn - d) / d; P[a, 0] -= dx * g; P[a, 1] -= dy * g; P[a, 2] -= dz * g; P[b, 0] += dx * g; P[b, 1] += dy * g; P[b, 2] += dz * g
                for z in range(m2):
                    a, b = NB[z, 0], NB[z, 1]; dx, dy, dz = P[b, 0] - P[a, 0], P[b, 1] - P[a, 1], P[b, 2] - P[a, 2]; d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; m = min(2 * RR, LK * (b - a) * .60)
                    if d < m: g = .5 * (m - d) / d; P[a, 0] -= dx * g; P[a, 1] -= dy * g; P[a, 2] -= dz * g; P[b, 0] += dx * g; P[b, 1] += dy * g; P[b, 2] += dz * g
            for i in range(1, n - 1): P[i, 0] += .05 * ((P[i - 1, 0] + P[i + 1, 0]) / 2 - P[i, 0]); P[i, 1] += .05 * ((P[i - 1, 1] + P[i + 1, 1]) / 2 - P[i, 1]); P[i, 2] = P[i, 2] * .998 + .05 * ((P[i - 1, 2] + P[i + 1, 2]) / 2 - P[i, 2])
            V = (P - Q) / h * .985; m = 0.0
            for i in range(n):
                v = math.sqrt(V[i, 0] ** 2 + V[i, 1] ** 2 + V[i, 2] ** 2)
                if v > 1500: V[i] *= 1500 / v
            L = 0.0
            for a in range(n - 1): L += math.sqrt((P[a + 1, 0] - P[a, 0]) ** 2 + (P[a + 1, 1] - P[a, 1]) ** 2 + (P[a + 1, 2] - P[a, 2]) ** 2)
            st = L / ((n - 1) * LK)
            go = go * .88 if st > 1.011 else min(1.0, go + .02)
        O[f] = P; TS[f] = go
        if go > .25: stop = t
    return O, stop, TS


def sim():
    T = []; n1 = int(ONE * FPS); rec = Rec(); L = Log(); A = {}; right = [0, 1, 0]                                 # какая верёвка с узлом: 0 — A, 1 — B
    for k in range(3):
        P0 = plan(k)
        for w, y in enumerate((YA, YB)):
            Q, X = lay(P0, y); z = lift(Q, X, w == right[k]); P = np.stack([Q[:, 0], Q[:, 1], z], 1); free = len(P) * LK - (XR - XL); O, stop, TS = pull(P.copy(), n1, LOOK, free * .62 / (PULL - .5) + 60); r = O[-1]; m = (r[:, 0] > XL) & (r[:, 0] < XR); wide = float(np.ptp(r[m, 1])); print(k, "AB"[w], "узел" if w == right[k] else "без узла", "звеньев", len(P), "перекрестий", len(X), "натянулась в", round(stop, 2), "высота остатка", round(wide, 1)); A[f"r{k}{w}"] = O; T.append(stop)
            L(k * ONE + (stop if stop > 0 else LOOK + PULL), 2 if w == right[k] else 3, MX, 1, k)
        L(k * ONE, 0, MX, 1, k); L(k * ONE + LOOK, 1, MX, PULL, k)
    [rec.shot(cnt=k + 1) for k in range(3) for _ in range(n1)]; rec.save(17, right=np.array(right), stop=np.array(T).reshape(3, 2), ev=L.arr(), **A)


class Scene(Fast):
    NO = 17; ROWS = [[("ONLY 1 OF 2", YEL)], [("IS A REAL KNOT.", WHITE)], [("PULL THE ENDS:", WHITE)], [("A OR B?", RED)]]; LABEL = "ROUND"; SIZE = 84; EVERY = 1

    def setup(s): s.n1 = int(ONE * FPS); s.last(2 * ONE + LOOK + PULL + .1, "DID YOU GET 3 OF 3?"); s.card = tint([CA, CB], 62.0, .55)

    def rope(s, f, O, col, a, gap):
        X = O[:, :2]; z = O[:, 2]; m = (X[:, 0] > XL - 8) & (X[:, 0] < XR + 8); j = np.flatnonzero(m[:-1] & m[1:]); j = j[np.argsort((z[j] + z[j + 1]) / 2)]; S = np.hstack([X[j], X[j + 1]]); n = len(j); c = np.tile(col, (n, 1))
        segs(f, S, 2 * RR, c, a); hi = z[j] > 4.5; q = np.flatnonzero(hi)
        if len(q):                                                                         # верхние нитки ещё раз: кромка цвета карточки, потом цвет
            for g in np.array_split(q, 6): segs(f, S[g], 2 * RR + 9, gap, a); o = np.flatnonzero(np.isin(j, np.concatenate([j[g] + d for d in range(-2, 3)]))); segs(f, S[o], 2 * RR, c[o], a)

    def draw(s, f, i, t):
        k = min(2, i // s.n1); j = i - k * s.n1; u = j / FPS; a = float(io(u / .16)); rt = int(s.z["right"][k])
        for w, (y, col) in enumerate(((YA, CA), (YB, CB))):
            v = float(np.clip((u - LOOK - PULL) / .16, 0, 1)); q = s.card[w] * (1 + (.75 if w == rt else -.45) * v); shape(f, [(786, y - 226), (1874, y - 226), (1874, y + 226), (786, y + 226)], q * 1.12, q * .88)
            O = s.z[f"r{k}{w}"][j].astype(float).copy(); O[:, 1] += 5 * math.sin(1.7 * t + 3 * w) * np.sin(np.linspace(0, np.pi, len(O))) * (1 - float(io((u - LOOK + .4) / .4))); s.rope(f, O, col, a, q)
            for x in (XL, XR): dot(f, x, y, 27, WHITE, a); dot(f, x, y, 17, col * .55, a)
            e = u - LOOK - PULL; say(f, "AB"[w], 846, y - 172, 92, col, a); v = float(np.clip(e / .16, 0, 1)); yes = w == rt; say(f, "KNOT!" if yes else "NO KNOT", MX, y - 172, 64, YELLOW if yes else WHITE, v)
        if u < LOOK: say(f, f"{max(1, math.ceil((LOOK - u) / (LOOK / 3)))}", MX, (YA + YB) / 2, 70, WHITE, a * .95)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
