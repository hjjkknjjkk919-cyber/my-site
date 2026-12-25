"""s2d06 №18 «Кистень»: каждый удар — три шара; хватит ли шаров, чтобы его остановить? Откуда: «MadSat» 1fTAKo-Egzw, 15-я механика, 7:26–8:01 («Each hit turns 1 ball into 2»).
С кадров снято: шипастый шар на цепи качается в чаше, каждый задетый шарик раздваивается. Своё: кистень крутится по кругу на моторе с настоящей силой, шары его тормозят, и в конце он застревает — вопрос сцены.
python3 s6_flail.py search | sim [зерно] | sheet [сек…] | ref <раскадровка> | check | render"""
import math, sys
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, Fast, Rec, main, near, push, settle, circle, shape, splat, dot, cl, mixp, hue_rgb

SPEC = dict(tag="s6_flail", ref="MadSat 1fTAKo-Egzw, «Each hit turns 1 ball into 2», 7:26–8:01")
C0 = np.array([1235.0, 540.0]); RI = 486.0; RB = 13.0; RF = 62.0; LN = 404.0; NM = 1500; COOL = .34


@njit(cache=True)
def run(P, V, R, on, st, gen, born, n, t0, h, sub, it, force, vmax, wf, hits, nh, hot, damp, cool, thr):
    """Шар №0 — кистень: цепь не длиннее LN, мотор толкает по кругу, пока хватает силы."""
    for q in range(sub):
        t = t0 + q * h; Q = P[:n].copy(); K = np.zeros(n, np.int64); N_ = np.zeros((n, 2)); W_ = np.ones(n); W_[0] = wf; d = math.hypot(P[0, 0], P[0, 1]) + 1e-6; tx, ty = -P[0, 1] / d, P[0, 0] / d; s = V[0, 0] * tx + V[0, 1] * ty; a = force * max(-.2, min(1.0, (vmax - s) / 160.0)); V[0, 0] += tx * a * h; V[0, 1] += ty * a * h
        for i in range(n): V[i, 1] += (1400.0 if i else 700.0) * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        I, J, rm = near(P, R, on, n, .06)
        for k in range(it):
            push(P, R, I, J, 3.0, W_)
            for i in range(1, n):
                r = R[i]; d = math.hypot(P[i, 0], P[i, 1])
                if d > 486.0 - r: x, y = P[i, 0] / d, P[i, 1] / d; P[i, 0] = x * (486.0 - r); P[i, 1] = y * (486.0 - r); N_[i, 0] = -x; N_[i, 1] = -y; K[i] = 1
            d = math.hypot(P[0, 0], P[0, 1])
            if d > 404.0: P[0, 0] *= 404.0 / d; P[0, 1] *= 404.0 / d
        m = n
        for i in range(1, m):
            dx, dy = P[i, 0] - P[0, 0], P[i, 1] - P[0, 1]; e = math.hypot(dx, dy)
            if e < R[0] + R[i] + 1.0 and t > hot[i] and n < len(P):
                w = ((V[0, 0] - V[i, 0]) * dx + (V[0, 1] - V[i, 1]) * dy) / (e + 1e-9)
                if w > thr:                                                        # удар: из одного три
                    x, y = dx / (e + 1e-9), dy / (e + 1e-9); sp = .55 * min(1100.0, w); hot[i] = t + cool; born[i] = t; gen[i] += 1; V[i, 0] += x * .9 * sp; V[i, 1] += y * .9 * sp
                    for g in (-1.0, 1.0):
                        if n >= len(P): break
                        P[n, 0] = P[i, 0] + x * .9 * R[i] - y * g * 1.75 * R[i]; P[n, 1] = P[i, 1] + y * .9 * R[i] + x * g * 1.75 * R[i]; z = math.hypot(P[n, 0], P[n, 1])
                        if z > 486.0 - R[i]: P[n, 0] *= (486.0 - R[i]) / z; P[n, 1] *= (486.0 - R[i]) / z
                        R[n] = R[i]; on[n] = True; gen[n] = gen[i]; hot[n] = t + cool; born[n] = t; V[n, 0] = V[i, 0] - y * g * .6 * sp; V[n, 1] = V[i, 1] + x * g * .6 * sp - 60; n += 1
                    hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], w, 9, i; nh = min(nh + 1, len(hits) - 1)
        if n > m:
            Q2 = P[:n].copy(); Q2[:m] = Q
            for i in range(m, n): Q2[i, 0] = P[i, 0] - V[i, 0] * h; Q2[i, 1] = P[i, 1] - V[i, 1] * h
            for i in range(1, m):
                if born[i] == t: Q2[i, 0] = P[i, 0] - V[i, 0] * h; Q2[i, 1] = P[i, 1] - V[i, 1] * h
            K2 = np.zeros(n, np.int64); K2[:m] = K; N2 = np.zeros((n, 2)); N2[:m] = N_; Q, K, N_ = Q2, K2, N2
        nh = settle(P, V, Q, K, N_, on, st, n, h, damp, .30, 16.0, 1100.0, 1500.0, hits, nh, t, 120.0)
    return n, nh


def sim(seed=1, save=1, force=2400.0, vmax=1500.0, wf=.045, rb=16.0, damp=.9985, cool=.05, thr=320.0):
    rg = np.random.default_rng(int(seed)); P, V = np.zeros((NM, 2)), np.zeros((NM, 2)); RB = rb; R = np.full(NM, RB); R[0] = RF; on = np.zeros(NM, np.bool_); st = np.zeros(NM, np.int64); gen = np.zeros(NM, np.int64); born = np.full(NM, -9.0); hot = np.full(NM, -9.0); hits = np.zeros((900000, 6)); nh = 0; a = math.radians(38); P[0] = LN * math.cos(a), LN * math.sin(a); V[0] = -vmax * math.sin(a), vmax * math.cos(a); on[0] = True; n = 1
    for k in range(3): P[n] = (k - 1) * 2.1 * RB + 8 + (seed - 1) * 6, 470 - 2; P[n] *= (RI - RB) / max(RI - RB, np.hypot(*P[n])); on[n] = True; n += 1
    rec = Rec(); S = []; calm = 0; end = 0.0; G_ = []; A = []; F = []
    for fi in range(int(22 * FPS)):
        t = fi / FPS; rec.shot(P[1:n] + C0, R[1:n], on[1:n], cnt=n - 1); G_.append(np.c_[gen[1:n], t - born[1:n]].astype(np.float32)); A.append(math.atan2(P[0, 1], P[0, 0])); F.append(P[0].copy()); n, nh = run(P, V, R, on, st, gen, born, n, t, 1 / FPS / 6, 6, 4, force, vmax, wf, hits, nh, hot, damp, cool, thr); s = math.hypot(*V[0]); S.append(s); calm = calm + 1 if s < 90 and n > 60 else 0
        if not end and calm > 24: end = t
        if (end and t > end + .75) or n >= NM: break
    c = np.array([q["cnt"] for q in rec.rows]); print(int(seed), force, vmax, wf, rb, damp, cool, thr, "шаров", n - 1, "застрял на", round(end, 1), "кадров", len(c), "2^k на", [round(float(np.argmax(c >= 2 ** k)) / FPS, 1) for k in range(2, 11) if c.max() >= 2 ** k], "скорость", [int(np.mean(S[a:a + 60])) for a in range(0, len(S), 120)])
    if save: rec.save(18, look=np.concatenate(G_), hits=hits[:nh], F=np.array(F), sp=np.array(S), end=end)


def one(a): sim(a[0], 0, *a[1:])


def search():
    from multiprocessing import Pool
    with Pool(4) as p: p.map(one, [(q, f, 1500., w, r, .9985, c, h) for q in (1, 2) for f in (1800., 2400.) for w in (.045, .06) for r in (14.0, 16.0) for c in (.05,) for h in (260., 320.)], 1)


class Scene(Fast):
    NO = 18; ROWS = [[("EVERY HIT", WHITE)], [("MAKES 3.", WHITE)], [("CAN THEY", WHITE)], [("STOP IT?", RED)]]; LABEL = "BALLS"; SIZE = 92; EVERY = 2

    def setup(s): s.H = hue_rgb((.985 + .072 * np.arange(40)) % 1).astype(np.float32); e = float(s.z["end"]); s.last(e + .02, "STUCK!") if e else None

    def draw(s, f, i, t):
        p, r, I = s.at(i); q = s.z["look"][s.off[i]:s.off[i + 1]]; c = s.H[np.minimum(39, q[:, 0].astype(int))]; k = np.exp(-np.maximum(q[:, 1], 0) / .09)[:, None].astype(np.float32); c = c + (255 - c) * k * .7; splat(f, p[:, 0], p[:, 1], r, (c * .55).astype(np.float32)); splat(f, p[:, 0], p[:, 1], r - 1.8, c); splat(f, p[:, 0] - 4, p[:, 1] - 4.3, r * .24, (c * .4 + 150).astype(np.float32))
        o = s.z["F"][i] + C0; d = o - C0; L = np.hypot(*d); e = d / L; g = np.array([-e[1], e[0]]); m = 13; LC = LN - 34; ch = max(20.0, L - 34); sag = math.sqrt(max(0.0, 3 * ch * (LC - ch) / 8)); u_ = np.linspace(0, 1, 60); cv = C0 + e * ch * u_[:, None] + np.array([0.0, 1.0]) * (4 * sag * u_ * (1 - u_))[:, None]; al = np.r_[0, np.cumsum(np.hypot(*np.diff(cv, axis=0).T))]; at = lambda q: np.array([np.interp(q * al[-1], al, cv[:, 0]), np.interp(q * al[-1], al, cv[:, 1])])      # цепь одной длины: ослабла — провисла
        for a in range(m):
            c_ = at((a + .5) / m); e = at((a + 1) / m) - at(a / m); e = e / (np.hypot(*e) + 1e-9); g = np.array([-e[1], e[0]]); h, w = al[-1] / m * .72, (9.0 if a % 2 == 0 else 3.6); u = np.linspace(0, 2 * np.pi, 20, endpoint=False); O = [c_ + e * (h * abs(math.cos(b)) ** .6 * math.copysign(1, math.cos(b))) + g * (w * abs(math.sin(b)) ** .7 * math.copysign(1, math.sin(b))) for b in u]; shape(f, O, (206, 212, 228), (128, 134, 152))
            if a % 2 == 0: shape(f, [c_ + e * (h * .58 * abs(math.cos(b)) ** .6 * math.copysign(1, math.cos(b))) + g * (4.0 * abs(math.sin(b)) ** .7 * math.copysign(1, math.sin(b))) for b in u], (0, 0, 0))
        dot(f, *C0, 17, (206, 212, 228)); dot(f, *C0, 8, (84, 90, 108)); a0 = math.atan2(d[1], d[0])
        for a in range(11): b = a0 + 2 * math.pi * (a + .5) / 11; v = np.array([math.cos(b), math.sin(b)]); w = np.array([-v[1], v[0]]); shape(f, [o + v * 66, o + v * 34 + w * 11, o + v * 34 - w * 11], (232, 238, 250), (120, 128, 148))
        dot(f, *o, 45, (18, 14, 22)); dot(f, *o, 42.5, (146, 28, 50)); dot(f, o[0] - 3, o[1] - 4, 36, (190, 40, 62)); dot(f, o[0] - 8, o[1] - 10, 24, (226, 66, 84)); dot(f, o[0] - 15, o[1] - 18, 8, (255, 196, 200)); circle(f, C0[0], C0[1], RI, 8.0, np.array(WHITE, float), 1.0)


PAIRS = [(448, .5), (453, 4.0), (459, 8.0), (465, 11.0), (471, 14.0), (478, 17.0)]
if __name__ == "__main__": search() if sys.argv[1] == "search" else main(SPEC, sim, Scene, PAIRS, __file__, 506.0)
