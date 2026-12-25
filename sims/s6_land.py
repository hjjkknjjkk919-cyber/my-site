"""s2d06 №23 «Земля»: четыре цвета выходят из своих углов, забирают ничью землю, встречаются и воюют за каждую плитку; через 20 секунд смотрим, у кого больше. Откуда: tooba 9rIpGvxLe84, 9-я механика, 3:11–3:38 («4 colors fight for land. Who takes the most?»).
С кадров снято: круг из плиток, четыре цвета, у каждого несколько шариков, шарик красит чужую плитку и отскакивает, обратный отсчёт и четыре числа. Своё: шестиугольная карта, сначала почти вся земля ничья — её захват виден, граница светится, под счётчиком полоса «кто сколько держит».
python3 s6_land.py search | sim [зерно] | sheet [сек…] | ref <раскадровка> | check | render"""
import math, sys
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, H, W, Fast, Rec, main, circle, dot, box, cl, digits, over, mixp

SPEC = dict(tag="s6_land", ref="tooba 9rIpGvxLe84, «4 colors fight for LAND», 3:11–3:38")
C0 = np.array([1235.0, 540.0]); RI = 486.0; S6 = 17.5; AP = S6 * math.sqrt(3) / 2; NC = 5; RB = 10.5; TIME = 20.0; DUR = 21.0
COL = np.array([(38, 40, 52), (255, 62, 108), (30, 196, 255), (255, 190, 32), (120, 224, 72)], np.float32); NAME = ["", "PINK", "BLUE", "GOLD", "GREEN"]


def grid():
    q = [(a * 2 * AP + (b % 2) * AP, b * 1.5 * S6) for b in range(-20, 21) for a in range(-18, 19)]; q = np.array(q); return q[np.hypot(*q.T) < RI + S6 * .4]


HEX = grid(); NH = len(HEX)


@njit(cache=True)
def cell(x, y, hx, hy, lut, n):
    """Номер плитки под точкой (ближайший центр из соседних рядов)."""
    b0 = int(math.floor(y / 26.25 + .5)); best, bi = 1e9, -1
    for b in range(b0 - 1, b0 + 2):
        a0 = int(math.floor((x - (b % 2) * 15.155444566227676) / 30.310889132455352 + .5))
        for a in range(a0 - 1, a0 + 2):
            if not (-20 <= b <= 20 and -18 <= a <= 18): continue
            i = lut[b + 20, a + 18]
            if i >= 0:
                d = (hx[i] - x) ** 2 + (hy[i] - y) ** 2
                if d < best: best = d; bi = i
    return bi


def table():
    t = np.full((41, 37), -1)
    k = {(round(float(x), 3), round(float(y), 3)): i for i, (x, y) in enumerate(HEX)}
    for b in range(-20, 21):
        for a in range(-18, 19): t[b + 20, a + 18] = k.get((round(a * 2 * AP + (b % 2) * AP, 3), round(b * 1.5 * S6, 3)), -1)
    return t


@njit(cache=True)
def run(P, V, who, own, born, t0, h, sub, hx, hy, lut, ev, ne, sp, seed, big):
    np.random.seed(seed)
    for q in range(sub):
        t = t0 + q * h
        for i in range(len(P)):
            P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h; d = math.hypot(P[i, 0], P[i, 1])
            if d > 486.0 - 10.5:
                x, y = P[i, 0] / d, P[i, 1] / d; P[i, 0] = x * 475.5; P[i, 1] = y * 475.5; v = V[i, 0] * x + V[i, 1] * y
                if v > 0: V[i, 0] -= 2 * v * x; V[i, 1] -= 2 * v * y
            a0 = math.atan2(V[i, 1], V[i, 0])
            for k in range(7):                                                       # что задел передний край шарика
                b = a0 + (k + 1) // 2 * .45 * (1.0 if k % 2 else -1.0); ux, uy = math.cos(b), math.sin(b); c = cell(P[i, 0] + ux * 10.5, P[i, 1] + uy * 10.5, hx, hy, lut, len(hx))
                if c < 0 or own[c] == who[i]: continue
                old = own[c]; own[c] = who[i]; born[c] = t
                if ne < len(ev): ev[ne, 0], ev[ne, 1], ev[ne, 2], ev[ne, 3], ev[ne, 4], ev[ne, 5] = t, hx[c], hy[c], old, who[i], c; ne += 1
                if old:                                                              # чужая плитка: отскок, и с ней переворачиваются соседние за ней; ничья — просто проехал
                    for j in range(len(hx)):
                        ex, ey = hx[j] - hx[c], hy[j] - hy[c]
                        if own[j] == who[i] or ex * ex + ey * ey > big * big or ex * ux + ey * uy < 0: continue
                        if ne < len(ev): ev[ne, 0], ev[ne, 1], ev[ne, 2], ev[ne, 3], ev[ne, 4], ev[ne, 5] = t, hx[j], hy[j], own[j], who[i], j; ne += 1
                        own[j] = who[i]; born[j] = t + .035
                    nx, ny = P[i, 0] - hx[c], P[i, 1] - hy[c]; d = math.hypot(nx, ny) + 1e-9; nx /= d; ny /= d; v = V[i, 0] * nx + V[i, 1] * ny
                    if v < 0: V[i, 0] -= 2 * v * nx; V[i, 1] -= 2 * v * ny
                    a = math.atan2(V[i, 1], V[i, 0]) + np.random.normal(0, .06); V[i, 0] = sp * math.cos(a); V[i, 1] = sp * math.sin(a)
                    break
    return ne


def sim(seed=6, save=1, sp=540.0, big=33.0):
    rg = np.random.default_rng(int(seed)); lut = table(); own = np.zeros(NH, np.int64); born = np.full(NH, -9.0); P, V, who = [], [], []; a0 = math.pi / 4
    for c in range(4):
        a = a0 + c * math.pi / 2; x, y = 400 * math.cos(a), 400 * math.sin(a); own[np.hypot(HEX[:, 0] - x, HEX[:, 1] - y) < 62] = c + 1
        for k in range(NC): b = a + math.pi + rg.uniform(-.95, .95); P.append((x + rg.uniform(-30, 30), y + rg.uniform(-30, 30))); V.append((sp * math.cos(b), sp * math.sin(b))); who.append(c + 1)
    P, V, who = np.array(P), np.array(V), np.array(who); ev = np.zeros((60000, 6)); ne = 0; rec = Rec(); O, BN, N = [], [], []
    for fi in range(int(DUR * FPS)):
        t = fi / FPS; O.append(own.astype(np.int8)); BN.append((t - born).astype(np.float32)); N.append([(own == c).sum() for c in range(5)]); rec.shot(P + C0, np.full(len(P), RB), np.ones(len(P), bool), cnt=math.ceil(max(0.0, TIME - t) - 1e-6))
        if t < TIME: ne = run(P, V, who, own, born, t, 1 / FPS / 5, 5, HEX[:, 0], HEX[:, 1], lut, ev, ne, sp * float(np.interp(t, [0, 12, 20], [1, 1, 1.35])), int(seed) * 7919 + fi, big)
    N = np.array(N); L = N[:, 1:].argmax(1); k = N[-1, 1:]; o = np.sort(k)[::-1]; lead = L[int(8 * FPS):]; ch = int((np.diff(lead) != 0).sum()); half = int((-N[int(11 * FPS), 1:]).argsort().argsort()[L[-1]]); full = float(np.argmax(N[:, 0] == 0)) / FPS if (N[:, 0] == 0).any() else 99; rng = max(np.ptp(N[int(6 * FPS):, c]) for c in range(1, 5)); ok = o[0] - o[1] >= 14 and o[0] - o[1] < 90 and half >= 2 and ch >= 4 and rng > 120
    if save or ok: print(int(seed), "победил", NAME[L[-1] + 1], k.tolist(), "ничьей земли нет с", round(full, 1), "смен лидера после 8 с", ch, "место победителя на 11 с", half + 1, "захватов", ne, "самый большой размах цвета", rng)
    if save: rec.save(23, own=np.array(O), age=np.array(BN), num=N, ev=ev[:ne], who=who, win=L[-1] + 1)
    return ok


def one(a): return sim(a, 0)


def search():
    from multiprocessing import Pool
    with Pool(4) as p: print("годных", sum(p.imap_unordered(one, range(1, 321), 5)))


def atlas():
    """Для каждой точки круга: номер плитки, доля от середины плитки до края (0…1) и плитка за ближайшим краем."""
    lut = table(); y, x = np.mgrid[0:H, 0:W]; X, Y = x + .5 - C0[0], y + .5 - C0[1]; m = np.hypot(X, Y) < RI + 1; ys, xs = np.where(m); X, Y = X[m], Y[m]; from scipy.spatial import cKDTree; d, i = cKDTree(HEX).query(np.c_[X, Y]); dx, dy = X - HEX[i, 0], Y - HEX[i, 1]; A = np.radians([0, 60, 120, 180, 240, 300]); pr = dx[:, None] * np.cos(A) + dy[:, None] * np.sin(A); k = pr.argmax(1); rho = pr.max(1) / AP; nb = np.c_[HEX[i, 0] + 2 * AP * np.cos(A[k]), HEX[i, 1] + 2 * AP * np.sin(A[k])]; e, j = cKDTree(HEX).query(nb); j = np.where(e < 2, j, i); return ys.astype(np.int32), xs.astype(np.int32), i.astype(np.int32), rho.astype(np.float32), j.astype(np.int32), (dy / S6).astype(np.float32)


@njit(cache=True)
def tiles(dst, ys, xs, I, rho, J, dy, own, prev, age, C, win, wk):
    for q in range(len(ys)):
        i = I[q]; o = own[i]; u = min(1.0, max(0.0, age[i] / .20)); z = 1 - (1 - u) ** 3; k = (.25 + .75 * z) * .955; r = rho[q]; a = cl((k - r) * 15.2 + .5); y, x = ys[q], xs[q]
        if u < 1 and prev[i] >= 0: p = prev[i]; b = cl((.955 - r) * 15.2 + .5); s = 1 - .16 * (r > .72); mixp(dst, y, x, C[p, 0] * s, C[p, 1] * s, C[p, 2] * s, b)                                       # новая плитка раскрывается поверх старой
        s = (1.06 - .20 * r - .10 * dy[q]) * (1.0 if o else .92); c0, c1, c2 = C[o, 0] * s, C[o, 1] * s, C[o, 2] * s; f = .36 * (1 - u) ** 1.5
        if o and own[J[q]] != o and r > .70: g = .55 * cl((r - .70) / .16); c0 += (255 - c0) * g; c1 += (255 - c1) * g; c2 += (255 - c2) * g
        if wk > 0: v = (.45 if o == win else -.62) * wk; c0, c1, c2 = (c0 + (255 - c0) * v * .6, c1 + (255 - c1) * v * .6, c2 + (255 - c2) * v * .6) if v > 0 else (c0 * (1 + v), c1 * (1 + v), c2 * (1 + v))
        mixp(dst, y, x, min(255.0, c0 + (255 - c0) * f), min(255.0, c1 + (255 - c1) * f), min(255.0, c2 + (255 - c2) * f), a)


class Scene(Fast):
    NO = 23; ROWS = [[("4 COLORS.", WHITE)], [("20 SECONDS.", WHITE)], [("WHO GETS", WHITE)], [("MORE LAND?", RED)]]; LABEL = "SECONDS LEFT"; SIZE = 88; EVERY = 1

    def setup(s):
        s.at_ = atlas(); w = int(s.z["win"]); s.last(TIME + .06, f"{NAME[w]} WINS!"); e = s.z["ev"]; O = s.z["own"].astype(int); s.prev = np.full(NH, -1); s.P0 = np.full(O.shape, -1, np.int8); last = O[0].copy(); pv = np.full(NH, -1)
        for i in range(1, s.n): k = O[i] != O[i - 1]; pv = np.where(k, O[i - 1], pv); s.P0[i] = pv
        q = 100.0 * s.z["num"][:, 1:] / s.z["num"].sum(1, keepdims=True); now = np.round(q[0]); s.pc = np.zeros(q.shape, int)      # цифра в таблице меняется, только когда доля ушла от неё заметно: без этого 26/27/26 мигало по кадру
        for i in range(s.n): now = np.where((np.abs(q[i] - now) > .8) | (i / 60 > TIME), np.round(q[i]), now); s.pc[i] = now

    def panel(s, f, i, t):
        f = super().panel(f, i, t); k = min(1.0, max(0.0, (t - .10) / .14)); n = s.z["num"][i, 1:]; w = 560.0; x = s.hud.x; y = s.hud.cy + B.MID + 122; tot = float(s.z["num"][i].sum())
        if k > 0:
            box(f, x + w / 2, y, w / 2, 15, 6.0, (38, 40, 52), a=k)
            for c in range(4): v = w * n[c] / tot; box(f, x + v / 2, y, max(1.0, v / 2), 15, 3.0, COL[c + 1], a=k); x += v
            x = s.hud.x
            for c in range(4): a = digits(f"{s.pc[i, c]}%", 40, tuple(int(q) for q in COL[c + 1])); over(f, a * np.float32(k), int(s.hud.x + 146 * c), int(y + 30))
        return f

    def draw(s, f, i, t):
        ys, xs, I, rho, J, dy = s.at_; wk = float(np.clip((t - TIME - .05) / .22, 0, 1)); tiles(f, ys, xs, I, rho, J, dy, s.z["own"][i].astype(np.int64), s.P0[i].astype(np.int64), s.z["age"][i], COL, int(s.z["win"]), wk); p, r, _ = s.at(i); who = s.z["who"]
        for q in range(7, 0, -1):
            j = i - q
            if j >= 0:
                pj = s.z["P"][s.off[j]:s.off[j + 1]]
                for k in range(len(who)): dot(f, pj[k, 0], pj[k, 1], RB * (.9 - .08 * q), (255, 255, 255), .10 * (1 - q / 8))
        for k in range(len(who)): c = COL[who[k]]; dot(f, p[k, 0], p[k, 1], RB + 2.5, (14, 14, 22)); dot(f, p[k, 0], p[k, 1], RB, (255, 255, 255)); dot(f, p[k, 0], p[k, 1], RB * .55, c)
        circle(f, C0[0], C0[1], RI, 8.0, np.array(WHITE, float), 1.0)


PAIRS = [(191, .5), (196, 5.0), (201, 9.0), (206, 13.0), (211, 17.0), (216, 20.6)]
if __name__ == "__main__": search() if sys.argv[1] == "search" else main(SPEC, sim, Scene, PAIRS, __file__, 489.0)
