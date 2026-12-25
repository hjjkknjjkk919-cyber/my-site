"""s2d06 №16 «Два блока»: удары двух блоков сами выписывают число π. Откуда: ix0M0zTwyMU, 16-я механика, 7:06–7:35 («The collisions always spell out PI»).
С кадров снято: стенка слева, пол, маленький кубик и большой блок с массой на нём, большой счёт ударов сверху, вопрос «почему всегда π? напиши в комментариях». Своё: четыре дорожки друг под другом — 1, 100, 10 000 и 1 000 000 кг, — ответы остаются на экране лесенкой 3 / 31 / 314 / 3141; блоки из дерева, меди, стали и золота.
Удары считаются точно (упругие столкновения, событие за событием); у тяжёлых самый частый кусок показан замедленно — так и написано.
python3 s6_pi.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, H, W, Fast, Rec, main, shape, dot, ease, digits, over, text, plate, lay, box

SPEC = dict(tag="s6_pi", ref="ix0M0zTwyMU, «The collisions always spell out PI», 7:06–7:35")
X0, X1 = 742.0, 1862.0; Y = [248.0, 500.0, 752.0, 1004.0]; S0 = 62.0; SZ = [62.0, 96.0, 132.0, 168.0]; MASS = [1, 100, 10_000, 1_000_000]; NAME = ["1 KG", "100 KG", "10,000 KG", "1,000,000 KG"]; V0 = 640.0; XS = 210.0
CAPS = [8.0, 34.0, 175.0, 1150.0]                                                    # не больше ударов в секунду на экране: дальше время идёт медленнее
MAT = [((214, 156, 92), (150, 98, 50)), ((232, 128, 78), (150, 66, 34)), ((206, 216, 232), (112, 124, 148)), ((255, 214, 84), (206, 138, 24))]


def events(k):
    """Все удары раунда: миг, места обоих, скорости после."""
    m, M = 1.0, float(MASS[k]); a, b = XS, XS + 560.0; va, vb = 0.0, -V0; t = 0.0; E = [(0.0, a, b, va, vb)]          # a — левый край кубика от стенки, b — левый край блока
    while True:
        gap = b - a - S0; t1 = gap / (va - vb) if va > vb else 1e18; t2 = a / -va if va < 0 else 1e18; d = min(t1, t2)
        if d > 1e17: return np.array(E)
        t += d; a += va * d; b += vb * d
        if t1 <= t2: va, vb = ((m - M) * va + 2 * M * vb) / (m + M), ((M - m) * vb + 2 * m * va) / (m + M)
        else: va = -va
        E.append((t, a, b, va, vb))


def sim():
    rec = Rec(); R = []; hits = []; t = 0.0; lock = []; seg = [3.0, 3.7, 4.8, 6.6]
    for k in range(4):
        E = events(k); T = E[:, 0]; N = len(E) - 1; ts = .30 if k else .60; tl = T[-1] + .30; f0 = len(rec.rows); n = int(seg[k] * FPS); free = 1.0
        for _ in range(6):                                                           # скорость показа подбирается так, чтобы раунд занял своё время
            u = ts; q = 0
            while u < tl and q < 3000: i = np.searchsorted(T, u, "right"); j = min(N, i + 2); du = free / FPS; c = np.searchsorted(T, u + du, "right") - i; cap = CAPS[k] / FPS; u = u + du if c <= cap + 1 else max(u + du / 5000, T[min(N, i - 1 + max(1, int(cap + .999)))] + 1e-9); q += 1
            free *= q / n if abs(q - n) > 1 else 1
        u = ts; q = 0; frac = 0.0
        while u < tl:
            i = int(np.searchsorted(T, u, "right")) - 1; e = E[i]; d = u - e[0]; rec.shot(cnt=i, k=k, slow=0); R.append((e[1] + e[3] * d, e[2] + e[4] * d, e[3], e[4])); du = free / FPS; c = int(np.searchsorted(T, u + du, "right")) - 1 - i; cap = CAPS[k] / FPS; frac += cap; g = int(frac); frac -= g
            if c <= cap + 1: nu = u + du
            else: j = min(N, i + max(1, g)); nu = max(u + du / 5000, (T[j] + (T[j + 1] if j < N else T[j] + 1e-6)) / 2); rec.rows[-1]["slow"] = 1
            j1 = min(N, int(np.searchsorted(T, nu, "right")) - 1); A = [R[-1][0], E[j1, 1] + E[j1, 3] * (nu - E[j1, 0])] + [E[j, 1] for j in range(i + 1, j1 + 1)]; R[-1] = (*R[-1], min(A), max(A)); tt = len(rec.rows) / FPS; [hits.append((tt - 1 / FPS + (T[j] - u) / (nu - u) / FPS, k, int(j % 2 == 0))) for j in range(i + 1, min(N, int(np.searchsorted(T, nu, "right")) - 1) + 1)]; u = nu; q += 1
        lock.append(len(rec.rows) / FPS); print("масса", MASS[k], "ударов", N, "кадров", q, "с", round((len(rec.rows) - f0) / FPS, 2), "замедлено кадров", sum(r["slow"] for r in rec.rows[f0:]))
    for _ in range(int(1.25 * FPS)): rec.shot(cnt=3141, k=4, slow=0); R.append((0, 0, 0, 0, 0, 0))
    rec.save(16, R=np.array(R), hits=np.array(hits), lock=np.array(lock))


class Scene(Fast):
    NO = 16; ROWS = [[("2 BLOCKS CRASH.", WHITE)], [("COUNT THE HITS.", WHITE)], [("WHY IS IT", WHITE)], [("ALWAYS PI?", RED)]]; LABEL = "HITS"; SIZE = 88; EVERY = 1

    def setup(s):
        def rail(d, p, k):
            for y in Y: d.line(p([(X0, y - 186), (X0, y), (X1, y)]), fill=(255, 255, 255, 255), width=6 * k, joint="curve"); [d.line(p([(X0 - 4, y - 186 + 26 * j), (X0 - 20, y - 168 + 26 * j)]), fill=(120, 126, 142, 255), width=3 * k) for j in range(7)]
        s.rail = plate(rail); s.lock = s.z["lock"]; z = s.z; z["slow"] = z["slow"].copy(); [z["slow"].__setitem__(slice(q[0], q[-1] + 1), 1) for k in range(4) if len(q := np.where((z["k"] == k) & (z["slow"] > 0))[0])]; s.kf = [int(np.argmax(s.z["k"] == k)) for k in range(4)]; s.tag = [text(NAME[k], B.F2, [20, 24, 25, 25][k], (24, 20, 26)) for k in range(4)]; s.big = {}; s.sm = text("SLOW MOTION", B.F2, 30, (255, 92, 92)); s.last(float(s.lock[3]) + .10, "3.141")

    def block(s, f, x, y, w, k, a=1.0):
        c, d = MAT[k]; box(f, x + w / 2, y - w / 2 - 3, w / 2, w / 2, 8.0, np.array(d, float) * .55, np.array(d, float) * .55, a, 0.0, np.array(d, float)); box(f, x + w / 2, y - w / 2 - 3, w / 2 - 4, w / 2 - 4, 6.0, np.array(c, float), np.array(d, float), a, 0.0, np.array(c, float)); shape(f, [(x + 10, y - w + 4), (x + w - 10, y - w + 4), (x + w - 18, y - w + 10), (x + 18, y - w + 10)], (255, 255, 255), a=.35 * a)
        if w > 64: q = s.tag[k]; over(f, q * np.float32(a), int(round(x + w / 2 - q.shape[1] / 2)), int(round(y - w / 2 - q.shape[0] / 2 - 2)))

    def cube(s, f, x, y, sq=0.0, a=1.0): w = S0 * (1 - sq); box(f, x + w / 2, y - S0 / 2 - 3, w / 2, S0 / 2, 9.0, np.array((120, 16, 40), float), np.array((120, 16, 40), float), a, 0.0, np.array((120, 16, 40), float)); box(f, x + w / 2, y - S0 / 2 - 3, w / 2 - 3.5, S0 / 2 - 3.5, 7.0, np.array((255, 84, 110), float), np.array((226, 40, 74), float), a, 0.0, np.array((255, 120, 140), float)); dot(f, x + 17 * w / S0, y - S0 + 14, 5, (255, 220, 226))

    def num(s, f, v, y, col, z=1.0):
        a = digits(str(v), int(132 * z), col); over(f, a, int(X1 - 268), int(y - 96 - a.shape[0] / 2))

    def draw(s, f, i, t):
        lay(f, s.rail); k = int(s.z["k"][i]); xa, xb, va, vb, lo, hi = s.z["R"][i]
        for j in range(4):
            if j < k: e = t - s.lock[j]; z = 1 + .22 * math.exp(-e / .10); s.num(f, (3, 31, 314, 3141)[j], Y[j], YELLOW, z)
            elif j == k:
                x = X0 + 4 + xa; b = X0 + 4 + xb; b < X1 + 10 and s.block(f, b, Y[j], SZ[j], j); q = 0.0
                h_ = float(hi - lo)                    # кубик быстрее, чем кадр: рисуем след за кадр, а не прыжки
                if h_ < 26: s.cube(f, x, Y[j], q)
                else: a = S0 / (S0 + h_); c = X0 + 4 + (lo + hi + S0) / 2; w = (S0 + h_) / 2; box(f, c, Y[j] - S0 / 2 - 3, w, S0 / 2, 9.0, np.array((255, 84, 110), float), np.array((226, 40, 74), float), .25 + .75 * a, 0.0, np.array((255, 120, 140), float)); r_ = min(x, b - S0); s.cube(f, r_, Y[j], q, max(0.0, 1 - h_ / 90))
                if abs(va) > 2500 or s.z["slow"][i]: r = np.random.default_rng(i); [dot(f, (X0 + 5 if r.random() < .5 else b - 1) + r.uniform(-3, 3), Y[j] - r.uniform(6, S0), r.uniform(1.5, 4.0), (255, 232, 150), r.uniform(.4, .95)) for _ in range(7)]
                s.num(f, int(s.z["cnt"][i]), Y[j], WHITE)
                if s.z["slow"][i] and j > 1: over(f, s.sm, int(X0 + 330), int(Y[j] - 172))
            else: s.cube(f, X0 + 4 + XS, Y[j], 0, 1.0)
        f[:, int(X1) + 6:] = 0


PAIRS = [(0, 1.0), (0, 4.4), (0, 8.0), (1, 9.0), (1, 14.0), (1, 16.0)]                  # от этого примера есть только кадры, поэтому слева — номер кадра
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 470.0)
