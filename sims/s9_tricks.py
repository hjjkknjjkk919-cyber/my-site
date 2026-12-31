"""s2d09 «Глаза врут»: пять настоящих зрительных обманов из линий, после каждого лишнее исчезает и видно правду. Стена кафе (Мюнстерберг, 1897), Цёлльнер (1860), Орбисон (1939, здесь с шестиугольником), Мюллер-Лайер (1889), спираль Фрейзера (1908): на ней одни круги.
python3 s9_tricks.py sim | sheet | render"""
import math
import numpy as np
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, MX, MY, WHITE, RED, YELLOW, Fast, Rec, Log, main, segs, poly, cells, hues, io, back, dot, rings, shine, say, line

SPEC = dict(tag="s9_tricks", idea="слова пользователя «линии»; классические обманы зрения, рисунок свой")
D = [4.0, 4.0, 4.0, 4.0, 5.0]; SEE = [2.1, 2.1, 2.1, 2.1, 1.5]; T = np.r_[0, np.cumsum(D)]; YEL = (255, 219, 71); CY = 486.0
ASK = ["DO THESE LINES TILT?", "ARE THEY PARALLEL?", "IS THE HEXAGON BENT?", "WHICH LINE IS LONGER?", "IS THIS A SPIRAL?"]; TRUE = ["NO. PERFECTLY STRAIGHT!", "YES. ALL OF THEM!", "NO. IT IS PERFECT!", "THEY ARE EQUAL!", "NO. ONLY CIRCLES!"]


def sim():
    L = Log(); F = int((T[-1] + .5) * FPS); t = np.arange(F) / FPS; cnt = sum((t >= T[k] + SEE[k] + .1).astype(int) for k in range(5))
    for k in range(5): L(T[k], 0, MX, 1, k); L(T[k] + SEE[k], 1, MX, 1, k)
    rec = Rec(); [rec.shot(cnt=c) for c in cnt]; rec.save(14, ev=L.arr())


def rolls(f, P, u, col, r=15):
    """Шар катится по ломаной P (доля пути u) и оставляет за собой ровную цветную линию."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = u * d[-1]; q = np.array([np.interp(s, d, P[:, c]) for c in (0, 1)]); Q = np.vstack([P[d < s], q]); len(Q) > 1 and line(f, Q, 7, col); shine(f, *map(float, q), 3.4 * r, np.array(col, float), .6); dot(f, *q, r, WHITE); return q


class Scene(Fast):
    NO = 14; ROWS = [[("YOUR EYES", WHITE)], [("WILL LIE TO YOU", YEL)], [("5 TIMES.", WHITE)], [("CAN YOU TELL?", RED)]]; LABEL = "LIES"; SIZE = 80; EVERY = 1

    def setup(s): s.last(T[4] + SEE[4] + 2.0, "ALL 5 FOOLED YOU?")

    def draw(s, f, i, t):
        k = int(np.clip(np.searchsorted(T, t, "right") - 1, 0, 4)); u = t - T[k]; a = float(io(u / .16)); e = u - SEE[k]; q = float(io(e / .55)); r = np.clip((e - .35) / 1.15, 0, 1); [s.wall, s.zoll, s.orb, s.arrows, s.fraser][k](f, u, a, q, float(io(r)), e)
        if e < 0: [dot(f, MX + 40 * (j - 2), 950, 9, YELLOW if u < SEE[k] * (j + 1) / 5 else (52, 56, 74), a) for j in range(5)]        # сколько ещё можно думать
        say(f, ASK[k], MX, 1012, 58, WHITE, a * float(np.clip(1 - e / .18, 0, 1))); say(f, TRUE[k], MX, 1012, 58, YELLOW, float(np.clip((e - .2) / .2, 0, 1)))

    def wall(s, f, u, a, q, r, e):
        n, w, h = 9, 91.0, 94.0; y0 = CY - n * h / 2; V, off, C, A = [], [0], [], []
        for j in range(n):
            o = (0, .30, .60, .30)[j % 4] * w + 14 * math.sin(.9 * u + j * 1.57) * (1 - q)
            for c in range(-2, 13):
                x0, x1 = 784 + c * 2 * w / 1 * .5 * 2 + o, 784 + (c * 2 + 1) * w + o; x0 = 784 + c * 2 * w + o; x0, x1 = max(784, x0), min(1876, x1)
                if x1 - x0 > 2: V += [(x0, y0 + j * h), (x1, y0 + j * h), (x1, y0 + j * h + h), (x0, y0 + j * h + h)]; off.append(len(V)); C.append((245, 245, 245)); A.append(a * (1 - .93 * q))
        cells(f, V, off, np.array(C, float), np.array(A)); g = np.array([128., 128, 134]); L = [[784, y0 + j * h, 1876, y0 + j * h] for j in range(1, n)]; segs(f, L, 6.5 + 1.5 * q, g * (1 - q) + np.array([90., 96, 116]) * q, a); C = hues(np.arange(n) / n)
        if r > 0: [rolls(f, np.array([[784, l[1]], [1876, l[1]]] if j % 2 else [[1876, l[1]], [784, l[1]]], float), r, C[j]) for j, l in enumerate(L)]

    def zoll(s, f, u, a, q, r, e):
        n = 8; an = math.radians(38); d = np.array([math.cos(an), math.sin(an)]); m = np.array([-d[1], d[0]]); C = hues(np.arange(n) / n); H, Lg, P = [], [], []
        for j in range(n):
            c = np.array([MX, CY]) + m * (j - (n - 1) / 2) * 108; z = [(b - c[ax]) / d[ax] for ax, bs in ((0, (786, 1876)), (1, (66, 906))) for b in bs]; lo, hi = max(min(z[:2]), min(z[2:])), min(max(z[:2]), max(z[2:])); p, g = c + d * lo, c + d * hi; Lg.append([*p, *g]); P.append(np.array([p, g] if j % 2 else [g, p])); w = (math.radians(90) if j % 2 else 0.0) * (1 - q) + an * q
            for v in np.arange(lo + 12, hi - 8, 31): x = c + d * (v + 5 * math.sin(2 * u) * (1 - q)); h = 27 * (1 - q); H.append([x[0] - h * math.cos(w), x[1] - h * math.sin(w), x[0] + h * math.cos(w), x[1] + h * math.sin(w)])
        segs(f, H, 6.5, WHITE, a * (1 - q)); segs(f, Lg, 8.5, np.array([245., 245, 245]) * (1 - .6 * q), a)
        if r > 0: [rolls(f, p, r, C[j]) for j, p in enumerate(P)]

    def orb(s, f, u, a, q, r, e):
        th = np.linspace(0, 2 * np.pi, 121); [poly(f, np.stack([MX + (R + 26 * (.6 * u % 1)) * np.cos(th), CY + (R + 26 * (.6 * u % 1)) * np.sin(th)], 1), 5.5, np.array([150., 176, 255]) * (a * (1 - q) * min(1.0, (452 - R) / 60, (R + 6) / 40))) for R in np.arange(0, 440, 26.0)]
        h = np.pi / 3 * np.arange(7); P = np.stack([MX + 392 * np.cos(h), CY + 392 * np.sin(h)], 1); poly(f, P, 9, (255, 80, 70) if q < 1 else (110, 60, 60), a)
        if r > 0: C = hues(np.arange(6) / 6); [rolls(f, P[j:j + 2], r, C[j]) for j in range(6)]

    def arrows(s, f, u, a, q, r, e):
        x0, x1 = MX - 330, MX + 330; w = math.radians(38) * (1 - q)
        for y, g, c in ((CY - 190, 1, (90, 210, 255)), (CY + 190, -1, (255, 150, 60))):
            segs(f, [[x0, y, x1, y]], 13, c, a); S = [[x, y, x - o * g * 128 * math.cos(w) * (1 - .999 * q), y + z * 128 * math.sin(w)] for x, o in ((x0, 1), (x1, -1)) for z in (-1, 1)]; segs(f, S, 13, c, a * (1 - .999 * q))
        if r > 0: [segs(f, [[x, CY - 300, x, CY - 300 + 600 * r]], 6, YELLOW) for x in (x0, x1)]; [(dot(f, x, CY - 300 + 600 * r, 17, WHITE), [dot(f, x, y, 17, WHITE) for y in (CY - 190, CY + 190) if CY - 300 + 600 * r > y]) for x in (x0, x1)]

    def fraser(s, f, u, a, q, r, e):
        g = float(io((e - 1.7) / .7)); dot(f, MX, CY, 429, np.array([62., 84, 150]) * (1 - .8 * g), a); S, W_, C = [], [], []; N = 9
        for b in range(N):
            R = 416 * .80 ** b; n = 40; w = R * .092; ln = R * .118
            for j in range(n * 2): an = 2 * math.pi * j / (2 * n) + .12 * u * (1 - q); tl = math.radians(17) * (1 - g); tx = np.array([-math.sin(an - tl), math.cos(an - tl)]); p = np.array([MX + R * math.cos(an), CY + R * math.sin(an)]); S.append([*(p - tx * ln / 2 * 1.02), *(p + tx * ln / 2 * 1.02)]); W_.append(w * .62); C.append((250, 250, 250) if j % 2 else (8, 8, 12))
        segs(f, S, np.array(W_), np.array(C, float), a * (1 - .55 * q))
        if e > .25:
            z = np.linspace(-np.pi / 2, 1.5 * np.pi, 181); C = hues(np.arange(4) / 4 * .8)
            for m, b in enumerate((1, 0, 2, 3)):
                v = float(io((e - .3 - .42 * m) / 1.5)); R = 416 * .80 ** b
                if v > 0: rolls(f, np.stack([MX + R * np.cos(z), CY + R * np.sin(z)], 1), v, C[m], 15 - 1.5 * b)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
