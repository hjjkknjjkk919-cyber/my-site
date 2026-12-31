"""s2d09 «74 разреза»: круг режут 74 прямыми разрезами, как пиццу; кусков ровно 2,027 (считаем сами куски и сверяем с формулой Эйлера). Потом куски осыпаются на стол.
python3 s9_cuts.py sim | sheet | render"""
import math
import numpy as np
from numba import njit
from s4_fast import near, push
from s9_draft import cuts
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, W, MX, WHITE, RED, Fast, Rec, Log, main, segs, cells, hues, io, dot, rings, shine, line

SPEC = dict(tag="s9_cuts", idea="пицца и 74 прямых разреза, 2,027 кусков = новый год; черновик №3")
N = 74; CX, CY, RAD = MX, 486.0, 446.0; FL = 1046.0; YEL = (255, 219, 71)


def split(polys, a, b):
    """Разрезать все куски прямой a–b."""
    d = b - a; out = []
    for P in polys:
        s = d[0] * (P[:, 1] - a[1]) - d[1] * (P[:, 0] - a[0])
        if (s > 1e-7).any() and (s < -1e-7).any():
            L, R = [], []
            for i in range(len(P)):
                j = (i + 1) % len(P); (L if s[i] >= 0 else R).append(P[i])
                if (s[i] >= 0) != (s[j] >= 0): q = P[i] + (P[j] - P[i]) * s[i] / (s[i] - s[j]); L.append(q); R.append(q)
            out += [np.array(L), np.array(R)]
        else: out.append(P)
    return out


@njit(cache=True)
def fall(P, V, R, F, sub=6):
    n = len(P); O = np.zeros((F, n, 2), np.float32); A = np.zeros((F, n), np.float32); a = np.zeros(n); h = 1 / 60 / sub; on = np.ones(n, np.bool_); Wt = np.ones(n); HT = np.zeros((6000, 3)); nh = 0; hit = np.zeros(n, np.bool_)
    for f in range(F):
        O[f] = P; A[f] = a
        for _ in range(sub):
            Q = P.copy()
            for i in range(n): V[i, 1] += 1500 * h; P[i] += V[i] * h
            I, J, rm = near(P, R, on, n)
            for _ in range(3):
                push(P, R, I, J, 1.6, Wt)
                for i in range(n):
                    r = R[i]
                    if P[i, 1] > FL - r:
                        P[i, 1] = FL - r; P[i, 0] = Q[i, 0] + (P[i, 0] - Q[i, 0]) * .8
                        if not hit[i]:
                            hit[i] = True
                            if nh < len(HT): HT[nh, 0] = f / 60; HT[nh, 1] = P[i, 0]; HT[nh, 2] = min(1.0, abs(V[i, 1]) / 1100); nh += 1
                    P[i, 0] = min(max(P[i, 0], 776 + r), 1884 - r)
            for i in range(n):
                V[i] = (P[i] - Q[i]) / h * .998; v = math.hypot(V[i, 0], V[i, 1])
                if v > 1700: V[i] *= 1700 / v
                a[i] += max(-9.0, min(9.0, V[i, 0] / R[i] * .8)) * h
    return O, A, HT[:nh]


def off(p): d = p[1] - p[0]; return abs(d[0] * (CY - p[0, 1]) - d[1] * (CX - p[0, 0])) / math.hypot(*d)      # насколько разрез мимо середины


def sim():
    sd = next(s for s in range(3000) if cuts(N, 0, 0, 1, s)[1] == 2027); P, k = cuts(N, CX, CY, RAD, sd); P = P.reshape(N, 2, 2); left = list(range(N)); o = [min(left, key=lambda i: off(P[i]))]; left.remove(o[0]); S = [P[o[0]]]
    while left:                                                                           # следующий разрез начинается недалеко от конца прошлого
        e = S[-1][1]; q = [(np.hypot(*(P[i, z] - e)), i, z) for i in left for z in (0, 1)]; _, i, z = min(q); left.remove(i); S.append(P[i][[z, 1 - z]])
    S = np.array(S); a = np.linspace(0, 2 * np.pi, 241)[:-1]; T = [np.stack([CX + RAD * np.cos(a), CY + RAD * np.sin(a)], 1)]; c = [1]
    for u, v in S: T = split(T, u, v); c.append(len(T))
    assert len(T) == k == 2027, (len(T), k); print("кусков", len(T), "после разрезов", c[1:9])
    d = np.maximum(.128, .66 * .93 ** np.arange(N)); ts = .30 + np.r_[0, np.cumsum(d)]; tb = ts[-1] + .55; cen, ar = [], []
    for p in T: x, y = p.T; x1, y1 = np.roll(p, -1, 0).T; w = x * y1 - x1 * y; s = w.sum() / 2; ar.append(abs(s)); cen.append(((x + x1) @ w / 6 / s, (y + y1) @ w / 6 / s))
    cen = np.array(cen); R = np.clip(np.sqrt(np.array(ar) / np.pi) * .98, 1.6, 40); g = np.random.default_rng(3); V = (cen - (CX, CY)) / RAD * 330 + g.normal(0, 45, cen.shape) + (0, -190); O, A, HT = fall(cen.copy(), V, R, int(4.3 * FPS)); L = Log(); F = int(tb * FPS) + len(O); rec = Rec()
    for j in range(N): L(ts[j], 0, S[j, 0, 0], 1, j); L(ts[j] + .7 * d[j], 1, S[j, 1, 0], 1, c[j + 1] - c[j])
    L(tb, 2, MX); [L(tb + h, 3, x, v, q) for h, x, v in HT for q in [g.uniform()] if q < .75]; n = np.array(c)[np.searchsorted(ts[:-1] + .7 * d, np.arange(F) / FPS, "right")]; [rec.shot(cnt=v) for v in n]
    rec.save(11, S=S, ts=ts, d=d, tb=tb, O=O, A=A, V=np.concatenate([p - q for p, q in zip(T, cen)]), off=np.r_[0, np.cumsum([len(p) for p in T])], cen=cen, ev=L.arr())


def field(x, y): return hues((np.arctan2(y - CY, x - CX) / 2 / np.pi + .22 * np.hypot(x - CX, y - CY) / RAD) % 1, .80)


class Scene(Fast):
    NO = 11; ROWS = [[("1 PIZZA.", YEL)], [("74 STRAIGHT CUTS.", WHITE)], [("HOW MANY PIECES", WHITE)], [("WILL WE GET?", RED)]]; LABEL = "PIECES"; SIZE = 78; EVERY = 2

    def setup(s):
        y, x = np.mgrid[int(CY - RAD - 4):int(CY + RAD + 5), int(CX - RAD - 4):int(CX + RAD + 5)].astype(float) + .5; r = np.hypot(x - CX, y - CY); s.bx, s.by = int(CX - RAD - 4), int(CY - RAD - 4); s.m = np.clip(RAD - r + .5, 0, 1)[..., None].astype(np.float32); s.D = (field(x.ravel(), y.ravel()).reshape(*x.shape, 3) * s.m).astype(np.float32)
        s.ts, s.d, s.tb = s.z["ts"], s.z["d"], float(s.z["tb"]); s.last(s.ts[-1] - .02, "HAPPY 2027!"); s.C = field(*s.z["cen"].T); s.k = np.repeat(np.arange(len(s.C)), np.diff(s.z["off"])); s.ac, s.ak = None, -1

    def cutter(s, t):
        """Где режущий шар: вдоль разреза, потом по краю к началу следующего."""
        k = int(np.clip(np.searchsorted(s.ts, t, "right") - 1, 0, N - 1)); u = np.clip((t - s.ts[k]) / s.d[k], 0, 1); a, b = s.z["S"][k]; e = (b - a) / np.hypot(*(b - a)) * 34; a, b = a - e, b + e
        if u < .7 or k == N - 1: return k, a + (b - a) * min(1.0, u / .7), min(1.0, u / .7)
        c = s.z["S"][k + 1][0] - (s.z["S"][k + 1][1] - s.z["S"][k + 1][0]) / np.hypot(*(s.z["S"][k + 1][1] - s.z["S"][k + 1][0])) * 34; v = io((u - .7) / .3); p, q = [math.atan2(z[1] - CY, z[0] - CX) for z in (b, c)]; w = p + ((q - p + np.pi) % (2 * np.pi) - np.pi) * v; r = np.hypot(*(b - (CX, CY))) * (1 - v) + np.hypot(*(c - (CX, CY))) * v; return k, np.array([CX + r * math.cos(w), CY + r * math.sin(w)]), 1.0

    def draw(s, f, i, t):
        line(f, [(771, 24), (771, FL + 5), (1889, FL + 5), (1889, 24)], 9, WHITE)
        if t < s.tb:
            k, p, u = s.cutter(t); h, w = s.m.shape[:2]; S = s.z["S"]; f[s.by:s.by + h, s.bx:s.bx + w] = np.maximum(f[s.by:s.by + h, s.bx:s.bx + w], s.D); g = 4.6 if t > s.ts[-1] else 4.4; segs(f, S[:k].reshape(-1, 4), g, (0, 0, 0)); a, b = S[k]; e = np.clip(np.dot(p - a, b - a) / np.dot(b - a, b - a), 0, 1) if u < 1 else 1.0; segs(f, [[*a, *(a + (b - a) * e)]], g, (0, 0, 0))
            age = t - s.ts[:N] - .7 * s.d; [segs(f, [S[j].ravel()], 5.0, WHITE, float((1 - age[j] / .22) * .9)) for j in range(max(0, k - 3), k + 1) if 0 <= age[j] < .22]
            if t < s.ts[-1] + .1: q = s.cutter(max(0.0, t - .03))[1]; line(f, [q, p], 26, WHITE, .5, 6, WHITE, 0.0); shine(f, float(p[0]), float(p[1]), 70.0, np.array([255., 240, 210]), .7); dot(f, *p, 22, WHITE)
        else:
            j = min(len(s.z["O"]) - 1, i - int(s.tb * FPS)); a = s.z["A"][j][s.k]; v = s.z["V"]; c, d = np.cos(a), np.sin(a); o = s.z["O"][j][s.k]; X = np.stack([o[:, 0] + v[:, 0] * c - v[:, 1] * d, o[:, 1] + v[:, 0] * d + v[:, 1] * c], 1); cells(f, X, s.z["off"], s.C, 1.0, 1.1)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
