"""s2d09 «Три звезды»: три одинаковые звезды тянут друг друга, и больше ничего. Какие линии они начертят? Настоящие замкнутые орбиты задачи трёх тел: «восьмёрка» (Мур 1993, Шансине и Монтгомери 2000) и орбиты Шувакова и Дмитрашиновича (2013) со своими именами.
Начальные скорости — из статьи, движение считает точный решатель (DOP853, ошибка 1e-12). В конце все шесть танцев разом: правило у них одно.
python3 s9_three.py sim | sheet | render"""
import math
import numpy as np
from scipy.integrate import solve_ivp
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, MX, MY, WHITE, RED, YELLOW, Fast, Rec, Log, main, segs, hues, io, dot, rings, shine, say, splat

SPEC = dict(tag="s9_three", idea="слова пользователя 31.12 «линии»; настоящая задача трёх тел, узоры по именам из статьи 2013 года")
# имя, скорость (p1, p2), период, сколько секунд показывать
ORB = [("FIGURE 8", .347111, .532728, 6.324449, 2.8), ("BUTTERFLY", .306893, .125507, 6.235641, 2.6), ("MOTH", .464445, .396060, 14.8939, 3.4), ("DRAGONFLY", .080584, .588836, 21.2710, 3.8), ("BALL OF YARN", .559064, .349192, 55.5018, 4.8)]
SIXTH = ("YIN AND YANG", .513938, .304736, 17.3284); ALL = 3.8; Z = 20; COL = np.array([(255, 92, 72), (80, 200, 255), (255, 214, 64)], float)


def force(t, y):
    p = y[:6].reshape(3, 2); a = np.zeros((3, 2))
    for i in range(3):
        for j in range(3):
            if i != j: d = p[j] - p[i]; a[i] += d / (d @ d) ** 1.5
    return np.r_[y[6:], a.ravel()]


def orbit(p1, p2, T, n, kick=0.0):
    y = np.array([-1, 0, 1, 0, 0, 0, p1, p2, p1, p2, -2 * p1, -2 * p2], float); y[1] += kick; return solve_ivp(force, (0, T), y, "DOP853", t_eval=np.linspace(0, T, n), rtol=1e-12, atol=1e-12).y[:6].T.reshape(n, 3, 2)


def sim():
    rec = Rec(); Q = []; L = Log(); t0 = 0.0; K = []; q = 40                              # q — точек пути на кадр
    for k, (name, a, b, T, sec) in enumerate(ORB): n = int(sec * FPS); o = orbit(a, b, T, n * 4 + 1); print(name, "замкнулась с ошибкой", f"{np.abs(o[-1] - o[0]).max():.1e}"); Q.append(o); K += [k] * n; L(t0, 0, MX, 1, k); t0 += sec
    n = int(ALL * FPS); Q.append(orbit(*SIXTH[1:], n * 4 + 1)); K += [len(ORB)] * n; L(t0, 1, MX, 1, len(ORB))
    for k, o in enumerate(Q):                                                             # звук: сближения двух звёзд
        for i, j in ((0, 1), (0, 2), (1, 2)): r = np.hypot(*(o[:, i] - o[:, j]).T); m = np.flatnonzero((r[1:-1] < r[:-2]) & (r[1:-1] <= r[2:]) & (r[1:-1] < .9)) + 1; [L(sum(v[4] for v in ORB[:k]) + v / 4 / FPS, 2, MX + 330 * float(o[v, i, 0]), 1 / (r[v] + .12), i + j) for v in m]
    [rec.shot(cnt=k + 1) for k in K]; rec.save(7, K=np.array(K), ev=L.arr(), **{f"o{k}": o for k, o in enumerate(Q)}); print("сближений", int((L.arr()[:, 1] == 2).sum()))


class Scene(Fast):
    NO = 7; ROWS = [[("3 STARS", (255, 219, 71)), (" PULL", WHITE)], [("EACH OTHER.", WHITE)], [("WHAT WILL", WHITE)], [("THEY DRAW?", RED)]]; LABEL = "DANCES"; SIZE = 80; EVERY = 2

    def setup(s):
        s.K = s.z["K"]; s.i0 = [int(np.argmax(s.K == k)) for k in range(len(ORB) + 1)]; s.O = []; s.G = []
        for k in range(len(ORB) + 1):
            o = s.z[f"o{k}"]; lo, hi = o.min((0, 1)), o.max((0, 1)); o = orbit(*(ORB + [SIXTH])[k][1:4], (len(o) - 1) // 4 * Z + 1); q = o - (lo + hi) / 2; s.O.append(q * min(1040 / (hi - lo)[0], 830 / (hi - lo)[1]) + (MX, 470)); s.G.append(q * min(330 / (hi - lo)[0], 390 / (hi - lo)[1]) + (MX + (k % 3 - 1) * 376, 250 + (k // 3) * 520))
        s.last(s.i0[-1] / FPS + .5, "ONE RULE!")

    def stars(s, f, o, j, r, w, keep=.64):
        P = o[:j + 1]
        if len(P) > 1:                                                                     # весь пройденный путь, свежий ярче и лежит сверху; бледность цветом, а не прозрачностью: иначе линия в бусинах
            age = np.arange(len(P) - 1)[::-1] / Z / FPS; S = np.concatenate([P[:-1], P[1:]], 2).reshape(-1, 4); C = COL[None] * np.clip(keep + (1 - keep) * np.exp(-age / .5), 0, 1)[:, None, None]; segs(f, S, np.repeat(w + w * np.exp(-age / .16), 3), C.reshape(-1, 3))
        for b in range(3): x, y = o[j, b]; shine(f, float(x), float(y), 6.0 * r, COL[b], .75); dot(f, x, y, r, COL[b]); dot(f, x, y, r * .62, WHITE)

    def draw(s, f, i, t):
        k = int(s.K[i]); j = (i - s.i0[k]) * Z; u = (i - s.i0[k]) / FPS; a = min(1.0, u / .12)
        if k < len(ORB): s.stars(f, s.O[k], j, 23, 6.0); say(f, ORB[k][0], MX, 1006, 64, WHITE, a)
        else:
            for q, o in enumerate(s.G): m = len(o) - 1; s.stars(f, o[: m + 1], min(m, int(m * min(1.0, u / 3.4))), 13, 3.6, .74); say(f, (ORB + [SIXTH])[q][0], MX + (q % 3 - 1) * 376, 488 + (q // 3) * 520, 34, WHITE, a)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
