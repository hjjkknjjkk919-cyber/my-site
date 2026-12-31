"""s2d09 «100 ИИ учатся»: сто маленьких мозгов держат шар на палке. Настоящее обучение отбором: 15 лучших из ста оставляют потомков с мелкими ошибками, и так круг за кругом. Мозг — четыре числа: где тележка, скорость, наклон, скорость наклона.
Показаны попытки 1, 2, 3, 5 и 20; в последней по всем дважды дует ветер.
python3 s9_ai.py sim [зерно] | sheet | render"""
import math
import numpy as np
from numba import njit
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, W, MX, WHITE, RED, YELLOW, Fast, Rec, Log, main, segs, hues, io, dot, rings, splat, say

SPEC = dict(tag="s9_ai", idea="сто ИИ учатся держать шар на палке отбором; слова пользователя «линии»")
N = 100; LEN = 58.0; HALF = 40.0; PXM = 29.0; SHOW = [(1, 3.3), (2, 2.7), (3, 2.7), (5, 2.7), (20, 7.6)]; CW, CH = 109.0, 95.5; X0, Y0 = 787.0, 116.0; YEL = (255, 219, 71)


@njit(cache=True)
def run(W_, S0, F, gust, sub=4):
    """Тележка с палкой: настоящие уравнения (масса шара .1, тележки 1), сила не больше 14 Н, край дорожки ±HALF."""
    n = len(W_); O = np.zeros((F, n, 3), np.float32); live = np.full(n, F); S = S0.copy(); h = 1 / 60 / sub
    for f in range(F):
        for i in range(n):
            x, v, a, w = S[i]
            if live[i] == F:
                u = 14 * math.tanh(W_[i, 0] * x + W_[i, 1] * v + W_[i, 2] * a + W_[i, 3] * w)
            else: u = -3.0 * v
            for _ in range(sub):
                s, c = math.sin(a), math.cos(a); t = (u + .1 * w * w * s) / 1.1; aa = (9.8 * s - c * t) / (4 / 3 - .1 * c * c / 1.1); ax = t - .1 * aa * c / 1.1
                if gust[f]: aa += gust[f]
                v += ax * h; x += v * h; w += aa * h; a += w * h
                if abs(a) > 1.52: a = 1.52 if a > 0 else -1.52; w *= -.25
                lim = HALF / PXM
                if abs(x) > lim: x = lim if x > 0 else -lim; v = 0.0
            if live[i] == F and (abs(a) > 1.05 or abs(x) >= HALF / PXM - 1e-6): live[i] = f
            S[i, 0] = x; S[i, 1] = v; S[i, 2] = a; S[i, 3] = w; O[f, i, 0] = x; O[f, i, 1] = a; O[f, i, 2] = live[i] <= f
    return O, live


def sim(seed=7):
    q = np.random.default_rng(int(seed)); W_ = q.normal(0, 1, (N, 4)) * (1.2, 1.2, 3.0, 1.2); A = {}; L = Log(); cnt = []; t0 = 0.0; G = []
    for g in range(1, 21):
        F = 420; gu = np.zeros(F); gu[200:212] = 4.6; fit = np.zeros(N)
        for r in range(3): S0 = q.uniform(-1, 1, (N, 4)) * 0 + q.uniform(-1, 1, 4) * (.12, .2, .16, .3); O, live = run(W_, S0, F, gu * (-1) ** r); fit += live - 60 * np.abs(O[-1, :, 0])
        for k, (sg, sec) in enumerate(SHOW):
            if sg != g: continue
            F = int(sec * FPS); gu = np.zeros(F)
            if g == 20: gu[int(2.6 * FPS):int(2.6 * FPS) + 11] = 5.0; gu[int(4.7 * FPS):int(4.7 * FPS) + 11] = -5.6
            S0 = np.tile(np.array([0, 0, .13 * (-1) ** k, .10 * (-1) ** k]), (N, 1)) + q.normal(0, .012, (N, 4)); O, live = run(W_, S0, F, gu); A[f"O{k}"] = O; A[f"l{k}"] = live; al = (live[None] > np.arange(F)[:, None]).sum(1); cnt += list(al); G.append(int(al[-1])); L(t0, 0, MX, 1, g); [L(t0 + v / FPS, 1, X0 + CW * (i % 10), 1, i / N) for i, v in enumerate(live) if v < F]
            if g == 20: L(t0 + 2.6, 2, MX, 1, 1); L(t0 + 4.7, 2, MX, 1, -1)
            t0 += sec
        e = np.argsort(-fit)[:15]; W_ = np.vstack([W_[e], W_[q.choice(e, N - 15)] + q.normal(0, 1, (N - 15, 4)) * (.8, .8, 1.6, .7) * .80 ** (g - 1)])
    print("устояли по попыткам", G); rec = Rec(); [rec.shot(cnt=c) for c in cnt]; rec.save(22, ev=L.arr(), **A)


class Scene(Fast):
    NO = 22; ROWS = [[("100 AIs LEARN", YEL)], [("TO BALANCE", WHITE)], [("A BALL ON A STICK.", WHITE)], [("CAN THEY DO IT?", RED)]]; LABEL = "STILL STANDING"; SIZE = 78; EVERY = 3

    def setup(s): s.F = [len(s.z[f"O{k}"]) for k in range(len(SHOW))]; s.b = np.r_[0, np.cumsum(s.F)]; s.x = X0 + CW * (np.arange(N) % 10 + .5); s.y = Y0 + CH * (np.arange(N) // 10 + 1) - 12; s.C = hues(np.linspace(0, .86, N)); s.K = tint(s.C, 62, .40); w, u, d = CW / 2 - 3, CH - 15, 9.0; s.Q = np.stack([np.stack([s.x + p * w, s.y + v], 1) for p, v in ((-1, -u), (1, -u), (1, d), (-1, d))], 1).reshape(-1, 2); s.last(s.b[-2] / FPS + 5.9, "ALL OF THEM!" if s.z["cnt"][-1] == N else f"{int(s.z['cnt'][-1])} OF 100!")

    def draw(s, f, i, t):
        k = int(np.clip(np.searchsorted(s.b, i, "right") - 1, 0, len(SHOW) - 1)); j = i - s.b[k]; O = s.z[f"O{k}"][j].astype(float); live = s.z[f"l{k}"]; u = j / FPS; a = float(io(u / .14)); dead = O[:, 2] > .5; ag = np.where(dead, (j - live) / FPS, 0); q = np.clip(ag / .35, 0, 1)[:, None]; C = s.C * (1 - .80 * q) + np.array([70., 74, 90]) * .8 * q
        x, y = s.x + O[:, 0] * PXM, s.y; bx, by = x + LEN * np.sin(O[:, 1]), y - LEN * np.cos(O[:, 1]); al = a * (1 - .45 * q[:, 0]); cells(f, s.Q, np.arange(N + 1) * 4, s.K * (1 - q) + np.array([18., 20, 28]) * q, a); segs(f, np.stack([s.x - HALF - 5, y + 8, s.x + HALF + 5, y + 8], 1), 3, (70, 78, 102), a); segs(f, np.stack([x, y, bx, by], 1), 6.5, C * .55 + np.array([110., 114, 130]) * (1 - .6 * q), al); segs(f, np.stack([x - 12, y, x + 12, y], 1), 13, np.array([190., 198, 216]) * (1 - .6 * q), al); splat(f, bx, by, np.full(N, 12.5) * a, (C + (255 - C) * .12).astype(np.float32))
        if a > .5: m = np.flatnonzero(dead & (ag < .3)); [rings(f, float(bx[v]), float(by[v]), float(ag[v]), 34, (255, 90, 80), .3, 5) for v in m]
        g = SHOW[k][0]; say(f, f"TRY {g}", X0 + 8, 62, 74, YELLOW, a, "lm"); w = g == 20 and (2.6 <= u < 3.3 or 4.7 <= u < 5.4)
        if w: v = u - (2.6 if u < 4 else 4.7); d = 1 if u < 4 else -1; p = np.linspace(0, 1, 9); segs(f, np.stack([MX - d * 620 + d * (1500 * v - 300 + 60 * np.sin(9 * p)), 150 + 100 * np.arange(9.), MX - d * 620 + d * (1500 * v + 60 * np.sin(9 * p)), 150 + 100 * np.arange(9.)], 1), 5, WHITE, .55 * max(0.0, 1 - v / .7)); say(f, "WIND!", X0 + CW * 10 - 6, 62, 74, WHITE, min(1.0, v / .1) * min(1.0, (.7 - v) / .15), "rm")


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
