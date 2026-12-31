"""s2d09 «Сетка»: сколько шаров выдержит сетка, прежде чем лопнет нитка? Настоящее: нитка держит вес натяжением, тянется, и рвётся самая натянутая — на 2,027-м шаре.
Сетка — цепочка звеньев (сечение мешка), ромбы нарисованы между ней и перекладиной и тянутся вместе с ней.
python3 s9_net.py sim | sheet | render"""
import math
import numpy as np
from numba import njit
from s4_fast import near, push
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, W, MX, WHITE, RED, Fast, Rec, Log, main, segs, hues, io, dot, rings, burst, splat, line, shape

SPEC = dict(tag="s9_net", idea="сетка-авоська держит шары, пока не лопнет нитка; слова пользователя «линии на обложку», черновик №5")
N = 2027; M = 150; HX0, HX1, HY = 906.0, 1754.0, 96.0; L0 = 10.35; R = 7.1; RN = 4.6; FL = 1046.0; T0, T1 = .25, 13.2; G = 1500.0; YEL = (255, 219, 71)


@njit(cache=True)
def play(F, born, X0, sub=7):
    n = N + M; P = np.zeros((n, 2)) - 5000.0; V = np.zeros((n, 2)); on = np.zeros(n, np.bool_); Rr = np.full(n, R); Rr[N:] = RN; Wt = np.ones(n); Wt[N:] = .35; O = np.zeros((F, n, 2), np.float32); h = 1.0 / 60 / sub; k = 0; cut = -1; tb = -1.0; TS = np.zeros(F); HT = np.zeros((9000, 3)); nh = 0; hit = np.zeros(N, np.bool_)
    for i in range(M): u = i / (M - 1); a = math.pi * u; P[N + i, 0] = (HX0 + HX1) / 2 - (HX1 - HX0) / 2 * math.cos(a); P[N + i, 1] = HY + 330 * math.sin(a) ** .8; on[N + i] = True
    for f in range(F):
        for q in range(sub):
            t = (f + q / sub) / 60
            while k < N and born[k] <= t: P[k] = X0[k]; V[k, 0] = 0.0; V[k, 1] = 420.0; on[k] = True; k += 1
            Q = P.copy()
            for i in range(n):
                if on[i]: V[i, 1] += G * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
            I, J, rm = near(P, Rr, on, n); mx = 0.0; mi = 0
            for it in range(5):
                push(P, Rr, I, J, 2.6, Wt)
                for rep in range(5):
                    for z in range(M - 1):
                        e = z if (it + rep) % 2 == 0 else M - 2 - z
                        if e == cut: continue
                        a, b = N + e, N + e + 1; dx, dy = P[b, 0] - P[a, 0], P[b, 1] - P[a, 1]; d = math.hypot(dx, dy) + 1e-9
                        if d <= L0: continue
                        g = .42 * (d - L0) / d; wa = 0.0 if e == 0 else .5; wb = 0.0 if e == M - 2 else .5
                        if wa == 0 or wb == 0: g *= 2
                        P[a, 0] += dx * g * wa; P[a, 1] += dy * g * wa; P[b, 0] -= dx * g * wb; P[b, 1] -= dy * g * wb
                P[N, 0] = HX0; P[N, 1] = HY; P[n - 1, 0] = HX1; P[n - 1, 1] = HY
                for i in range(n):
                    if on[i] and P[i, 1] > FL - Rr[i] and 782 < P[i, 0] < 1888:
                        P[i, 1] = FL - Rr[i]; P[i, 0] = Q[i, 0] + (P[i, 0] - Q[i, 0]) * .9
                        if i < N and not hit[i] and cut >= 0:
                            hit[i] = True
                            if nh < len(HT): HT[nh, 0] = t; HT[nh, 1] = P[i, 0]; HT[nh, 2] = min(1.0, abs(V[i, 1]) / 1200) + 1; nh += 1
            for e in range(M // 3, 2 * M // 3):
                if e == cut: continue
                d = math.hypot(P[N + e + 1, 0] - P[N + e, 0], P[N + e + 1, 1] - P[N + e, 1]) / L0
                if d > mx: mx = d; mi = e
            for e in range(len(I)):                                                     # трение шаров друг о друга
                a, b = I[e], J[e]; dx, dy = P[b, 0] - P[a, 0], P[b, 1] - P[a, 1]; dd = math.hypot(dx, dy)
                if dd > Rr[a] + Rr[b] + .25 or dd < 1e-6: continue
                tx, ty = -dy / dd, dx / dd; w = ((P[b, 0] - Q[b, 0]) - (P[a, 0] - Q[a, 0])) * tx + ((P[b, 1] - Q[b, 1]) - (P[a, 1] - Q[a, 1])) * ty; w *= .10; P[a, 0] += tx * w; P[a, 1] += ty * w; P[b, 0] -= tx * w; P[b, 1] -= ty * w
            for i in range(n):
                if not on[i]: continue
                vx, vy = (P[i, 0] - Q[i, 0]) / h, (P[i, 1] - Q[i, 1]) / h; dv = math.hypot(vx - V[i, 0], vy - V[i, 1])
                if i < N and not hit[i] and cut < 0 and dv > 200:
                    hit[i] = True
                    if nh < len(HT): HT[nh, 0] = t; HT[nh, 1] = P[i, 0]; HT[nh, 2] = min(.99, dv / 800); nh += 1
                c = .996 if i < N else .985; V[i, 0] = vx * c; V[i, 1] = vy * c; v = math.hypot(vx, vy)
                if v > 1700: V[i] *= 1700 / v
                if P[i, 1] > 1250: on[i] = False; P[i] = -5000.0
            if cut < 0 and k == N and t > born[N - 1] + 1.25:
                cut = mi; tb = t
                for i in range(N): hit[i] = False
        O[f] = P; TS[f] = mx
    return O, TS, cut, tb, HT[:nh]


def sim(seed=2):
    q = np.random.default_rng(int(seed)); u = np.arange(N) / (N - 1); born = T0 + (T1 - T0) * u ** .55; X = np.stack([MX - 230 + 460 * ((np.arange(N) * .6180339887 + q.uniform()) % 1), np.full(N, -20.0)], 1); F = int(18.9 * FPS); O, TS, cut, tb, HT = play(F, born, X); L = Log(); c = np.searchsorted(born, np.arange(F) / FPS, "right")
    print("порвалось звено", cut, "в", round(tb, 2), "растяжение", TS[[60, 300, 600, 860]].round(3), "дно", O[[60, 300, 600, 860], N:, 1].max(1).round()); [L(h, 0 if v < 1 else 1, x, v % 1, 0) for h, x, v in HT]; L(tb, 2, float(O[int(tb * FPS), N + cut, 0])); rec = Rec(); [rec.shot(cnt=max(1, v)) for v in c]; rec.save(13, O=O, cut=cut, tb=tb, TS=TS, ev=L.arr())


class Scene(Fast):
    NO = 13; ROWS = [[("HOW MANY BALLS", YEL)], [("CAN THIS NET HOLD", WHITE)], [("BEFORE", WHITE)], [("A THREAD SNAPS?", RED)]]; LABEL = "BALLS"; SIZE = 78; EVERY = 2

    def setup(s): s.C = hues(np.linspace(.0, .86, N)).astype(np.float32); s.tb, s.cut = float(s.z["tb"]), int(s.z["cut"]); s.last(s.tb, "SNAPPED!"); s.wall = np.zeros((H, W, 3), np.float32); shape(s.wall, [(786, 0), (1884, 0), (1884, FL + 5), (786, FL + 5)], (54, 28, 70), (124, 62, 92)); s.lim = float(s.z["TS"][int(s.tb * FPS) - 1])

    def draw(s, f, i, t):
        X = s.z["O"][i].astype(float); B_, Q = X[:N], X[N:]; m = B_[:, 1] > -40; f += s.wall; line(f, [(786, FL + 5), (1884, FL + 5)], 9, WHITE); line(f, [(HX0 - 60, HY - 30), (HX1 + 60, HY - 30)], 14, (150, 158, 180)); [line(f, [(x, HY - 30), (x, HY)], 7, (150, 158, 180)) for x in (HX0, HX1)]
        splat(f, B_[m, 0], B_[m, 1], np.full(int(m.sum()), R + .1), s.C[m]); e = t - s.tb; q = float(io(e / .40)) if e > 0 else 0.0; u = np.arange(M) / (M - 1); T = np.stack([HX0 + (HX1 - HX0) * u, np.full(M, HY)], 1)
        k = np.clip((float(np.median(s.z["TS"][max(0, i - 5):i + 1])) - 1) / max(1e-6, s.lim - 1), 0, 1) if e < 0 else 0.0; col = np.array([235., 240, 250]) * (1 - k ** 3) + np.array([255., 70, 60]) * k ** 3
        if q: T[: s.cut + 1] += ((HX0, HY) - T[: s.cut + 1]) * q; T[s.cut + 1:] += ((HX1, HY) - T[s.cut + 1:]) * q
        ww = np.linspace(0, 1, 26); z = []                                                 # ромбы сетки: две семьи линий от верёвки к перекладине
        for d in (-1, 1):
            for a in np.linspace(-.5, 1.5, 53):
                g = a + d * ww * .5; ok = (g >= 0) & (g <= 1)
                if ok.sum() < 2: continue
                g_, w_ = g[ok], ww[ok]; j = g_ * (M - 1); same = (j <= s.cut).all() or (j >= s.cut + 1).all(); p = np.stack([np.interp(j, np.arange(M), Q[:, c]) * (1 - w_) + np.interp(j, np.arange(M), T[:, c]) * w_ for c in (0, 1)], 1); v = np.hstack([p[:-1], p[1:]])
                if e > 0 and not same: c, b = j <= s.cut, j >= s.cut + 1; v = v[(c[:-1] & c[1:]) | (b[:-1] & b[1:])]
                z.append(v)
        segs(f, np.concatenate(z), 2.0, col, .62 if e < 0 else .62 * (1 - .4 * q)); [line(f, p, 6.5, col) for p in ((Q[: s.cut + 1], Q[s.cut + 1:]) if e > 0 else (Q,))]; [dot(f, x, HY, 11, WHITE) for x in (HX0, HX1)]
        if e > 0: x, y = s.z["O"][int(s.tb * FPS), N + s.cut]; burst(f, float(x), float(y), e, 3, 22, 520, WHITE, .5, 5); rings(f, float(x), float(y), e, 150, WHITE, .35, 9)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
