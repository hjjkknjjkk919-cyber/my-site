"""s2d09 «Чьё это сердце?»: пять кардиограмм в настоящем ритме. Удары в минуту: синий кит 8, слон 30, ты 70, кошка 150, колибри 1,200. Все пять бьются с первой секунды без имён, ответы открываются по одному, последний — «ты».
python3 s9_hearts.py sim | sheet | render"""
import math
import numpy as np
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, WHITE, RED, Fast, Rec, Log, main, segs, cells, io, dot, rings, shine, say, shape, tint

SPEC = dict(tag="s9_hearts", idea="слова пользователя «линии»; настоящие ритмы сердца животных и человека")
WHO = [("ELEPHANT", 30), ("HUMMINGBIRD", 1200), ("YOU", 70), ("BLUE WHALE", 8), ("CAT", 150)]; SHOW = [12.4, 3.6, 15.0, 6.7, 9.6]; PRE = 6.0; END = 18.6; X0, X1 = 972.0, 1886.0; NX = 878.0; SW = 262.0; YEL = (255, 219, 71)
YS = [122 + 209 * k for k in range(5)]; COL = np.array([(190, 120, 255), (70, 226, 130), (255, 74, 84), (70, 150, 255), (255, 170, 50)], float); FIRST = [.55, .02, .30, 1.1, .2]


def wave(x):
    """Один удар на кардиограмме; x — секунды от главного зубца, ширина своя у каждого сердца."""
    g = lambda c, w, a: a * np.exp(-((x - c) / w) ** 2); return g(-.17, .035, .13) + g(-.032, .011, -.16) + g(0, .013, 1.0) + g(.034, .013, -.30) + g(.24, .055, .24)


def beats(k): p = 60 / WHO[k][1]; n0 = math.ceil((PRE + FIRST[k]) / p); return FIRST[k] + p * np.arange(-n0, int(END / p) + 1)


def sim():
    L = Log(); B_ = [beats(k) for k in range(5)]; [L(v, k, 860, 1, j) for k in range(5) for j, v in enumerate(B_[k][(B_[k] >= 0) & (B_[k] < END)])]; [L(v, 9, 860, 1, k) for k, v in enumerate(SHOW)]; a = np.sort(np.concatenate([b[b >= 0] for b in B_])); rec = Rec(); [rec.shot(cnt=int(np.searchsorted(a, f / FPS, "right"))) for f in range(int(END * FPS))]; rec.save(16, ev=L.arr()); print("ударов", [int(((b >= 0) & (b < END)).sum()) for b in B_])


class Scene(Fast):
    NO = 16; ROWS = [[("5 HEARTS:", YEL)], [("WHALE, ELEPHANT,", WHITE)], [("CAT, HUMMINGBIRD.", WHITE)], [("WHICH IS YOURS?", RED)]]; LABEL = "HEARTBEATS"; SIZE = 80; EVERY = 2

    def setup(s):
        s.B = [beats(k) for k in range(5)]; a = np.linspace(0, 2 * np.pi, 49)[:-1]; s.H = np.stack([16 * np.sin(a) ** 3, -(13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) + 2], 1) / 16; s.Y = []; s.last(SHOW[2] + .1, "THIS ONE IS YOU!"); s.row = tint(COL, 62.0, .50); s.t = np.arange(-PRE, END + .1, .004)
        for k in range(5):                                                                 # линия каждого сердца по времени, шаг 4 мс
            y = np.zeros(len(s.t)); p = 60 / WHO[k][1]; w = min(1.0, p / .62) if WHO[k][1] < 1000 else .10
            for b in s.B[k]: m = np.abs(s.t - b) < .5 * w + .05; y[m] += wave((s.t[m] - b) / w)
            s.Y.append(y)

    def heart(s, f, x, y, r, col, a):
        P = s.H * r + (x, y); c = np.array([x, y + .1 * r]); V = np.stack([np.broadcast_to(c, P.shape), P, np.roll(P, -1, 0)], 1).reshape(-1, 2); cells(f, V, np.arange(len(P) + 1) * 3, col, a, -.6)

    def draw(s, f, i, t):
        you = float(io((t - SHOW[2]) / .3)); w = X1 - X0
        for k in range(5):
            y0 = YS[k]; c = COL[k]; b = s.B[k]; j = int(np.searchsorted(b, t, "right")) - 1; e = t - b[j]; pu = math.exp(-e / (.15 if WHO[k][1] < 1000 else .02)); v = float(io((t - SHOW[k]) / .2)); D = 1 - .55 * you * (k != 2); q = s.row[k] * (1 + .5 * you * (k == 2)); shape(f, [(786, y0 - 92), (1886, y0 - 92), (1886, y0 + 98), (786, y0 + 98)], q * 1.1, q * .85); segs(f, [[X0, y0 + 50, X1, y0 + 50]], 1.6, c * .35 + q * .3)
            m = s.t <= t; x = SW * (s.t[m] + PRE); y = y0 + 50 - (134 if k != 1 else 112) * s.Y[k][m]; hx = float(x[-1] % w); lap = x // w; L_ = lap[-1]
            for g, al in (((lap == L_ - 1) & (x % w > hx + 52), .60), (lap == L_, 1.0)):
                if g.sum() > 1: X, Y = X0 + x[g] % w, y[g]; fr = np.exp(-(hx - (X - X0)[1:]) / 130) if al == 1 else np.zeros(len(X) - 1); segs(f, np.stack([X[:-1], Y[:-1], X[1:], Y[1:]], 1), 5.4 + 2 * fr, (c + (255 - c) * (.6 * fr)[:, None]) * al + q * (1 - al))      # старый круг бледнее цветом, а не прозрачностью: иначе на сгибах видны точки
            shine(f, X0 + hx, float(y[-1]), 58.0, c, .9 * D); dot(f, X0 + hx, y[-1], 10, WHITE); R = 48 * (1 + .30 * pu) * (1 + .22 * math.sin(math.pi * v) + .10 * you * (k == 2)); shine(f, NX, float(y0 - 30), 2.1 * R, c, (.30 + .5 * pu) * D); s.heart(f, NX, y0 - 30, R, c + (255 - c) * .35 * pu, 1.0)
            say(f, "?", NX, y0 - 28, 62, WHITE, 1 - v); say(f, WHO[k][0], NX, y0 + 49, (38, 31, 40, 35, 40)[k], c * .35 + 166, v); say(f, f"{WHO[k][1]:,} A MINUTE", NX, y0 + 80, 25, (200, 206, 220), v); rings(f, NX, y0 - 30, t - SHOW[k], 120, WHITE, .35, 8)
            if D < 1: f[y0 - 92:y0 + 99, 786:1887] *= D      # чужие полосы гаснут целиком


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
