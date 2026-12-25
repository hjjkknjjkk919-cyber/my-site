"""s2d06 №15 «Клетка»: одна капля делится, пока не займёт весь круг. Откуда: tooba 9rIpGvxLe84, 15-я механика, 5:28–5:53 («1 drop. It GROWS until the circle is FULL»).
С кадров снято: одна капля в центре, сама разрастается узором до краёв, счёт — сколько заполнено (7 % → 92 %). Своё: не лабиринт, а живые клетки — вытягиваются, ядро раздваивается, перетяжка лопается; дочери берут цвет матери чуть в сторону, поэтому видно семьи; счёт — клетки, 1 → 2 → 4 …
Движок — реакция Грея–Скотта (настоящая химия), режим деления; каждое пятно — ядро клетки, стенки между соседями встают посередине, как в настоящей ткани.
python3 s6_cells.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from numba import njit, prange
from scipy import ndimage as nd
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, Fast, Rec, main, circle, cl, mixp, hue_rgb

SPEC = dict(tag="s6_cells", ref="tooba 9rIpGvxLe84, «1 drop. It GROWS until the circle is FULL», 5:28–5:53")
C0 = np.array([1235.0, 540.0]); RI = 486.0; NG = 372; ZG = 2 * RI / NG; RM = 9.4 * ZG


@njit(cache=True, parallel=True, fastmath=True)
def step(U, V, A, B_, M, KK, F, n):
    h, w = U.shape
    for s in range(n):
        for y in prange(1, h - 1):
            for x in range(1, w - 1):
                if not M[y, x]: continue
                u, v = U[y, x], V[y, x]; lu = lv = np.float32(0)
                for a, b, c in ((-1, 0, .2), (1, 0, .2), (0, -1, .2), (0, 1, .2), (-1, -1, .05), (-1, 1, .05), (1, -1, .05), (1, 1, .05)):
                    if M[y + a, x + b]: lu += np.float32(c) * (U[y + a, x + b] - u); lv += np.float32(c) * (V[y + a, x + b] - v)      # стенка: сквозь неё ничего не течёт
                r = u * v * v; A[y, x] = u + lu - r + F * (1 - u); q = v + np.float32(.5) * lv + r - (F + KK[y, x]) * v; B_[y, x] = q if q > 1e-9 else np.float32(0)
        U, A = A, U; V, B_ = B_, V
    return U, V, A, B_


def sim(last=18.3, save=1):
    yy, xx = np.mgrid[0:NG, 0:NG]; c = NG / 2 - .5; R = np.hypot(xx - c, yy - c); M = R < NG / 2 - 5; KK = (.064 + .010 * np.clip((R - (NG / 2 - 15)) / 8, 0, 1)).astype(np.float32); x, y = xx - c, yy - c; q = np.exp(-((x * .94 + y * .34) ** 2 / 90 + (y * .94 - x * .34) ** 2 / 60)).astype(np.float32); U = 1 - .5 * q; V = .45 * q; U, V = U.astype(np.float32), V.astype(np.float32); A, B_ = U.copy(), V.copy()
    n = int(last * FPS); st = np.interp(np.arange(n) / FPS, [0, 3, 8, 13, last], [19, 16, 12.5, 11, 11]); acc = 0.0; old = None; ids = {}; nxt = 1; hue = {0: .46}; gen = {0: 0}; born = []; rec = Rec(); X = []; mx = 0; rg = np.random.default_rng(4); prev = None
    for fi in range(n + int(.95 * FPS)):
        L, m = nd.label(V > .17); idx = np.arange(1, m + 1); w = nd.sum_labels(V, L, idx); cx = nd.sum_labels(V * xx, L, idx) / w; cy = nd.sum_labels(V * yy, L, idx) / w; sxx = nd.sum_labels(V * xx * xx, L, idx) / w - cx ** 2; syy = nd.sum_labels(V * yy * yy, L, idx) / w - cy ** 2; sxy = nd.sum_labels(V * xx * yy, L, idx) / w - cx * cy; ar = np.bincount(L.ravel(), minlength=m + 1)[1:]; new = np.zeros(m, int)
        if prev is None: new[:] = 0
        else:
            par = [prev[1][k] if (k := np.bincount(prev[0][L == j + 1]).argmax()) else -1 for j in range(m)] if m < 40 else None
            if par is None: o = prev[0][np.clip(cy.round().astype(int), 0, NG - 1), np.clip(cx.round().astype(int), 0, NG - 1)]; par = [prev[1][k] if k else -1 for k in o]
            cnt = {}; [cnt.setdefault(a, []).append(j) for j, a in enumerate(par)]
            for a, js in cnt.items():
                if a == -1:
                    for j in js: d = np.hypot(prev[2] - cx[j], prev[3] - cy[j]); a2 = prev[1][int(d.argmin()) + 1]; new[j] = nxt; hue[nxt] = hue[a2]; gen[nxt] = gen[a2]; nxt += 1
                elif len(js) == 1: new[js[0]] = a
                else:
                    born.append((fi / FPS, cx[js].mean(), cy[js].mean(), gen[a], nxt, nxt + 1))
                    for z, j in enumerate(js): new[j] = nxt; hue[nxt] = hue[a] + (-1) ** z * .115 * .80 ** gen[a] * rg.uniform(.7, 1.3); gen[nxt] = gen[a] + 1; nxt += 1
        prev = (L, np.r_[0, new], cx, cy); tr = (sxx + syy) / 2; de = np.sqrt(np.maximum(0, ((sxx - syy) / 2) ** 2 + sxy ** 2)); a, b = np.sqrt(np.maximum(.01, tr + de)), np.sqrt(np.maximum(.01, tr - de)); th = .5 * np.arctan2(2 * sxy, sxx - syy); r = 2.05 * b; e = np.maximum(0, 2.0 * (a - b)); mx = max(mx, m)
        X.append(np.c_[(cx - c) * ZG, (cy - c) * ZG, np.cos(th) * e * ZG, np.sin(th) * e * ZG, r * ZG, [hue[int(k)] % 1 for k in new], new].astype(np.float32)); rec.shot(cnt=mx, k=m); acc += st[fi] if fi < n else 0; q = int(acc) // 2 * 2; acc -= q
        if q: U, V, A, B_ = step(U, V, A, B_, M, KK, np.float32(.035), q)
    k = np.array([q["k"] for q in rec.rows]); lo = np.array([k[a:a + 9].min() for a in range(len(k))]); cn = np.maximum.accumulate(lo); [q.__setitem__("cnt", int(c_)) for q, c_ in zip(rec.rows, cn)]; mx = int(cn[-1])      # деление считается, когда обе дочери прожили 9 кадров
    fr = {}; [fr.setdefault(int(e), [f_, f_]).__setitem__(1, f_) for f_, q in enumerate(X) for e in q[:, 6]]; N_ = len(X); born = [b for b in born if all(fr.get(int(e), (0, 0))[1] - fr.get(int(e), (0, 0))[0] >= 9 or fr.get(int(e), (0, 0))[1] == N_ - 1 for e in b[4:6])]; print("клеток", mx, "2, 4, 8 … на", [round(float(np.argmax(cn >= 2 ** k)) / FPS, 1) for k in range(1, 10) if cn.max() >= 2 ** k], "за последнюю секунду +", int(cn[-1] - cn[-60]), "радиус", round(float(np.hypot(X[-1][:, 0], X[-1][:, 1]).max())), "r", X[-1][:, 4].mean().round(1))
    if save: rec.save(15, X=np.concatenate(X), off_=np.r_[0, np.cumsum([len(q) for q in X])], born=np.array(born), end=last)


@njit(cache=True)
def tissue(dst, X, C, G, RM):
    """Живая ткань: пиксель принадлежит ближайшей клетке, на середине между соседями — стенка; ядро клетки, что делится, раздвоено."""
    x0, y0, z = 1235.0 - 520.0, 0.0, 2 * RM; nx, ny = int(1040 / z) + 2, int(1080 / z) + 2; head = np.full(nx * ny, -1); nxt = np.full(len(X), -1)
    for i in range(len(X)): g = min(nx - 1, max(0, int((X[i, 0] - x0) / z))) + nx * min(ny - 1, max(0, int((X[i, 1] - y0) / z))); nxt[i] = head[g]; head[g] = i
    for y in range(dst.shape[0]):
        for x in range(int(x0), min(dst.shape[1], int(x0) + 1040)):
            px, py = x + .5, y + .5; gx, gy = int((px - x0) / z), int((py - y0) / z); s1 = s2 = 1e9; b = -1; nu = 0.0; ux = uy = 0.0
            if (px - 1235.0) ** 2 + (py - 540.0) ** 2 > 486.0 ** 2: continue
            for yy in range(max(0, gy - 1), min(ny, gy + 2)):
                for xx in range(max(0, gx - 1), min(nx, gx + 2)):
                    i = head[xx + nx * yy]
                    while i >= 0:
                        dx, dy = px - X[i, 0], py - X[i, 1]; ex, ey = X[i, 2], X[i, 3]; l = ex * ex + ey * ey; u = max(-1.0, min(1.0, (dx * ex + dy * ey) / l)) if l > 1e-6 else 0.0; d = math.hypot(dx - ex * u, dy - ey * u)
                        if d < s1: s2 = s1; s1 = d; b = i; nu = min(math.hypot(dx - ex, dy - ey), math.hypot(dx + ex, dy + ey)); ux = dx; uy = dy
                        elif d < s2: s2 = d
                        i = nxt[i]
            if b < 0: continue
            e = min(RM - s1, (s2 - s1) * .5, 482.0 - math.hypot(px - 1235.0, py - 540.0)); a = cl(e - .4)
            if a <= 0: continue
            m = cl(1 - abs(e - 2.7) / 2.0); n = cl(.33 * RM - nu + .5); rim = cl(1 - abs(nu - .33 * RM) / 1.8) * .5; h = cl(1 - math.hypot(ux + .30 * RM, uy + .34 * RM) / (.50 * RM)) * .16; q = .30 + .16 * cl(1 - e / (.8 * RM)) + .56 * m + .30 * n + rim + .5 * G[b]; w = 255 * (.16 * m + .42 * n + h + .50 * G[b])
            mixp(dst, y, x, min(255.0, C[b, 0] * q + w), min(255.0, C[b, 1] * q + w), min(255.0, C[b, 2] * q + w), a)


class Scene(Fast):
    NO = 15; ROWS = [[("1 CELL", RED)], [("SPLITS IN TWO.", WHITE)], [("AND AGAIN...", WHITE)]]; LABEL = "CELLS"; SIZE = 96; EVERY = 1

    def setup(s): z = s.z; s.o_ = z["off_"].astype(int); n = int(z["X"][:, 6].max()) + 1; f = np.full(n, 10 ** 9); k = np.repeat(np.arange(len(s.o_) - 1), np.diff(s.o_)); np.minimum.at(f, z["X"][:, 6].astype(int), k); s.first = f; s.last(float(z["end"]) + .05, "IT'S ALIVE!"); s.t0 = float(z["end"])

    def beat(s, x, t):
        """Ткань готова: два удара сердца, волна от середины."""
        r = np.hypot(x[:, 0] - C0[0], x[:, 1] - C0[1]) / 2600; g = lambda a: np.where(a > 0, np.exp(-np.maximum(a, 0) / .11) * np.minimum(1, np.maximum(a, 0) / .03), 0); return .62 * g(t - s.t0 - .10 - r) + .46 * g(t - s.t0 - .36 - r)

    def draw(s, f, i, t):
        x = s.z["X"][s.o_[i]:s.o_[i + 1]].astype(float); x[:, 0] += C0[0]; x[:, 1] += C0[1]; a = (i - s.first[x[:, 6].astype(int)]) / FPS; tissue(f, x[:, :5], hue_rgb(x[:, 5]).astype(float), np.where(s.first[x[:, 6].astype(int)] > 0, .50 * np.exp(-np.maximum(0, a) / .15), 0.0) + s.beat(x, t), RM); circle(f, C0[0], C0[1], RI, 8.0, np.array(WHITE, float), 1.0)


PAIRS = [(329, .5), (333, 4.0), (338, 8.0), (343, 12.0), (347, 15.0), (351, 18.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 489.0)
