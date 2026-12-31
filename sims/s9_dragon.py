"""s2d09 «Бумага 12 раз»: сложи полоску пополам 12 раз в одну сторону и раскрой каждый сгиб до прямого угла. Настоящая «кривая дракона» (Хартер и Хейуэй, 1966), 4,096 отрезков одной линии.
Сначала сгибы раскрываются по одному разу, концы полоски стоят на месте; потом шар пробегает всю линию от начала до конца: она одна.
python3 s9_dragon.py sim | sheet | render"""
import math
import numpy as np
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, W, MX, MY, WHITE, RED, Fast, Rec, Log, main, segs, hues, io, dot, rings, shine, back, shape

SPEC = dict(tag="s9_dragon", idea="складывание бумаги, кривая дракона; слова пользователя «линии на обложку», черновик №2")
K = 12; D = [.95, .9, .85, .8, .75, .72, .7, .68, .66, .66, .66, .66]; T0 = .40; TR = 6.4; YEL = (255, 219, 71)


def bend(P, u=1.0):
    """Каждый отрезок ломается посередине: чётный в одну сторону, нечётный в другую; u — насколько раскрыт сгиб."""
    a, b = P[:-1], P[1:]; d = (b - a) / 2; s = np.where(np.arange(len(a)) % 2 == 0, 1.0, -1.0)[:, None]; m = a + d + s * u * np.stack([-d[:, 1], d[:, 0]], 1); o = np.empty((2 * len(a) + 1, 2)); o[0::2] = P; o[1::2] = m; return o


def curves():
    P = [np.array([[0.0, 0], [1, 0]])]
    for _ in range(K): P.append(bend(P[-1]))
    lo, hi = P[-1].min(0), P[-1].max(0); k = min(1090 / (hi - lo)[0], 900 / (hi - lo)[1]); return [(p - (lo + hi) / 2) * k + (MX, MY) for p in P]


def sim():
    ts = T0 + np.r_[0, np.cumsum(D)]; tb = ts[-1] + .45; end = tb + TR; F = int((end + 1.7) * FPS); L = Log(); rec = Rec(); [L(ts[k], 0, MX, 1, k) for k in range(K)]; P = curves()[-1]
    for f in range(F): t = f / FPS; rec.shot(cnt=2 ** int((ts[:-1] + np.array(D) * .45 <= t).sum()))
    v = np.linspace(0, 1, 5000); s = run(v); q = np.interp(np.arange(0, 1, 1 / 512), s, v); [L(tb + TR * a, 1, P[int(k / 512 * 4096), 0], 1, k / 512) for k, a in enumerate(q)]; L(end, 2, P[-1, 0]); rec.save(10, ts=ts, tb=tb, end=end, ev=L.arr()); print("раскрыта", round(ts[-1], 2), "шар дошёл", round(end, 2))


def run(v): c = 4.6; return (np.exp(c * v) - 1) / (math.exp(c) - 1)


class Scene(Fast):
    NO = 10; ROWS = [[("FOLD PAPER", WHITE)], [("12 TIMES.", YEL)], [("OPEN EACH FOLD.", WHITE)], [("WHAT ANIMAL IS IT?", RED)]]; LABEL = "LINES"; SIZE = 78; EVERY = 1

    def setup(s): s.P = curves(); s.ts, s.tb, s.e = s.z["ts"], float(s.z["tb"]), float(s.z["end"]); s.last(s.ts[-1] - .1, "A DRAGON!"); s.mat = np.zeros((H, W, 3), np.float32); shape(s.mat, [(786, 22), (1886, 22), (1886, 1058), (786, 1058)], (72, 82, 110), (54, 62, 90)); segs(s.mat, [[x, 22, x, 1058] for x in range(841, 1886, 55)] + [[786, y, 1886, y] for y in range(77, 1058, 55)], 2.2, (96, 110, 142), .75); segs(s.mat, [[786, 22, 1886, 22], [1886, 22, 1886, 1058], [1886, 1058, 786, 1058], [786, 1058, 786, 22]], 6, (138, 152, 186))

    def draw(s, f, i, t):
        k = int(np.clip(np.searchsorted(s.ts, t, "right") - 1, -1, K - 1)); u = 0.0 if k < 0 else min(1.0, (t - s.ts[k]) / (D[k] * .86)); k = max(k, 0); P = bend(s.P[k], float(back(u, 1.2))); n = len(P) - 1; q = k + u; w = max(4.6, 86 * .70 ** q); c = .29; f += s.mat * (1 - .92 * float(io((t - s.tb + .30) / .6)))
        A = P[:-1] + (P[1:] - P[:-1]) * c; Z = P[1:] + (P[:-1] - P[1:]) * c; A[0] = P[0]; Z[-1] = P[-1]; S = np.empty((2 * n - 1, 4)); S[0::2] = np.hstack([A, Z]); S[1::2] = np.hstack([Z[:-1], A[1:]]); m = max(1, 200 // len(S)); v = np.arange(m) / m; S = np.concatenate([np.hstack([S[:, :2] + (S[:, 2:] - S[:, :2]) * a, S[:, :2] + (S[:, 2:] - S[:, :2]) * (a + 1 / m)]) for a in v]).reshape(m, -1, 4).transpose(1, 0, 2).reshape(-1, 4); p = np.arange(len(S)) / len(S)
        fl = .9 * max(0.0, t - s.e); C = hues((.86 * p - fl) % 1 if fl else .86 * p); W_ = np.full(len(S), w)
        if t > s.tb:
            v = float(run(min(1.0, (t - s.tb) / TR))); g = np.clip((v - p) * len(p) / 6 + .5, 0, 1); h = float(io((t - s.tb) / .35)); C = C * ((1 - h) + h * (.20 + .80 * g))[:, None]; hot = np.exp(-np.clip(v - p, 0, 1) * 4096 / (30 + 900 * v)) * (p <= v) * (t < s.e + .1); C = C + (255 - C) * (.75 * hot)[:, None]; W_ = w + 1.1 * g + 1.5 * hot
        segs(f, S, W_, C)
        if t > s.tb - .25:
            v = float(run(np.clip((t - s.tb) / TR, 0, 1))) * n; j = min(n - 1, int(v)); x, y = P[j] + (P[j + 1] - P[j]) * (v - j); a = min(1.0, (t - s.tb + .25) / .2); shine(f, float(x), float(y), 74.0, np.array([255., 240, 200]), .8 * a); dot(f, x, y, 17 * a, WHITE); rings(f, x, y, t - s.e, 170, WHITE, .5, 10); rings(f, x, y, t - s.tb + .25, 80, WHITE, .3, 6)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
