"""s2d04 №16 «Съест все звёзды»: шарик катается по галактике, ест звёзды и растёт, пока не займёт весь круг. Откуда: «Крокодил» Eg990emfefc, 16-я механика, 6:34–6:55.
С кадров снято: 6 000 звёзд в круге, галактика медленно вращается (середина быстрее — чёрный след шара закручивается), шар ≈ 250–310 px/с, отскоки от круга; радиус: 0,03 круга до 450 звёзд, 0,2 на 1 700, 0,6 на 3 700, весь круг на 6 000.
Своё: настоящая спиральная галактика с золотым ядром, шар — синее стекло, и съеденные звёзды горят внутри него: в конце вся галактика снова в круге, только уже в шаре. Звук шипучих леденцов."""
import math
from multiprocessing import Pool
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_16", ref="scratchpad/cmp/Eg990emfefc")
N = 5000; R0 = 15.0; POW = 1.45; END = 17.75; SUB = 4


def galaxy():
    """Звёзды: два рукава, плотнее к середине; возвращает радиус, угол, яркость, разброс цвета."""
    r = np.random.default_rng(16); o = []
    while len(o) < N:
        q = (RI - 9) * math.sqrt(r.random()); a = r.uniform(0, 2 * np.pi); p = (.34 + .66 * (.5 + .5 * math.cos(2 * (a - 2.35 * math.log(q / 60 + .35)))) ** 1.6) * (.62 + .9 * math.exp(-q / 130))
        if r.random() < p: o.append((q, a, r.uniform(.45, 1) ** 1.4, r.normal()))
    return np.array(o)


@njit(cache=True)
def omega(q): return .34 / (1 + q / 170.0)


@njit(cache=True)
def run(S, x, y, vx, vy, tmax, path, te):
    """Шар ест всё, чего коснулся; te — миг для каждой звезды."""
    n = len(S); h = 1 / 60 / SUB; te[:] = 1e9; m = 0; r = R0; q = 0
    while q * h < tmax:
        t = q * h
        if q % SUB == 0: k = q // SUB; path[k, 0], path[k, 1], path[k, 2], path[k, 3] = x, y, r, m
        x += vx * h; y += vy * h; goal = R0 + (RI - R0) * (m / n) ** POW; r += (goal - r) * min(1.0, h * 12); d = math.hypot(x, y)
        if d > RI - r:
            ux, uy = x / (d + 1e-9), y / (d + 1e-9); b = vx * ux + vy * uy; x, y = ux * max(0.0, RI - r), uy * max(0.0, RI - r)
            if b > 0: vx -= 2 * b * ux; vy -= 2 * b * uy
        for i in range(n):
            if te[i] > 1e8:
                a = S[i, 1] + omega(S[i, 0]) * t; dx, dy = S[i, 0] * math.cos(a) - x, S[i, 0] * math.sin(a) - y
                if dx * dx + dy * dy < (r + 5) ** 2: te[i] = t; m += 1
        if m == n and RI - r < 1.0: return t
        q += 1
    return -1.0


def start(seed): r = np.random.default_rng(int(seed)); a, b = r.uniform(0, 6.283, 2); d = r.uniform(150, 330); return d * math.cos(a), d * math.sin(a), 330 * math.cos(b), 330 * math.sin(b)


def trial(seed):
    S = galaxy(); p, te = np.zeros((3000, 4)), np.zeros(N); t = run(S, *start(seed), 48.0, p, te)
    if t < 0: return 1e9, seed, t
    m = np.searchsorted(np.sort(te), np.linspace(0, t, 9)) / N; return abs(m[4] - .16) * 6 + abs(m[6] - .45) * 4 + max(0, t - np.sort(te)[-1] - 1) * .5 + 40 * max(0, .02 - m[1]), seed, t


def sim(seed=-1):
    if seed < 0:
        trial(0)
        with Pool(4) as p: r = sorted(p.map(trial, range(160), chunksize=4))
        print([(round(q[0], 2), q[1], round(q[2], 1)) for q in r[:5]]); seed = r[0][1]
    S = galaxy(); p, te = np.zeros((3000, 4)), np.zeros(N); T = run(S, *start(seed), 48.0, p, te); k = T / END; F = int((END + 1.05) * FPS); t = np.minimum(np.arange(F) / FPS * k, T - .02) * FPS; j = np.arange(int(T * FPS)); o = np.c_[[np.interp(t, j, p[j, c]) for c in range(4)]].T; o[:, 3] = np.searchsorted(np.sort(te) / k, np.arange(F) / FPS, "right")
    np.savez(OUT / "s16.npz", cnt=o[:, 3], path=o, S=S, te=te / k, k=k, done=END); print("запуск", seed, "время примера", round(T, 1), "→", END, "скорость px/с", round(330 * k), "кадров", F, "=", round(F / FPS, 2), "| по 2 с:", o[::120, 3].astype(int), "радиус", o[::120, 2].round().astype(int))


@njit(cache=True)
def stars(dst, X, Y, R, C, A, G):
    """Точка звезды и слабый ореол вокруг."""
    for i in range(len(X)):
        x, y, e = X[i], Y[i], 4.6 * R[i] + 3
        for py in range(max(0, int(y - e)), min(dst.shape[0], int(y + e) + 1)):
            for px in range(max(0, int(x - e)), min(dst.shape[1], int(x + e) + 1)):
                d = math.hypot(px + .5 - x, py + .5 - y); k = cl(R[i] - d + .5) * A[i] + (G[i] * (1 - d / e) ** 2 if d < e else 0.0)
                if k > 0:
                    for q in range(3): dst[py, px, q] += C[i, q] * k


@njit(cache=True)
def glass(dst, x, y, r, c0, c1, a):
    """Стеклянный шар: тёмная середина, светлый край, блик."""
    for py in range(max(0, int(y - r - 1)), min(dst.shape[0], int(y + r + 2))):
        for px in range(max(0, int(x - r - 1)), min(dst.shape[1], int(x + r + 2))):
            dx, dy = (px + .5 - x) / r, (py + .5 - y) / r; d = math.hypot(dx, dy)
            v = cl((1 - d) * r + .5) * a
            if v <= 0: continue
            u = min(1.0, d) ** 2.6; s = .80 + .30 * (-dy) * d; w = .85 * math.exp(-(((dx + .38) / .17) ** 2 + ((dy + .44) / .13) ** 2)) + .20 * math.exp(-((d - .93) / .035) ** 2) * cl(.6 + dy); w = min(1.0, w); r0, g0, b0 = (c0[0] + (c1[0] - c0[0]) * u) * s, (c0[1] + (c1[1] - c0[1]) * u) * s, (c0[2] + (c1[2] - c0[2]) * u) * s; mixp(dst, py, px, min(255.0, r0) * (1 - w) + 255 * w, min(255.0, g0) * (1 - w) + 255 * w, min(255.0, b0) * (1 - w) + 255 * w, v)


class Scene(Fast):
    NO = 16; LABEL = "STARS EATEN"; EVERY = 3; ROWS = [[("ONE BALL.", WHITE)], [("5,000 STARS.", WHITE)], [("CAN IT", WHITE), ("EAT", RED)], [("THEM ALL?", WHITE)]]

    def setup(s):
        S = s.z["S"]; s.q, s.a, s.b = S[:, 0], S[:, 1], S[:, 2]; u = np.clip(s.q / RI + .07 * S[:, 3], 0, 1)[:, None]; P = np.array([(255, 246, 222), (255, 206, 120), (255, 140, 120), (150, 130, 255), (96, 112, 255)], float); g = u[:, 0] ** .8 * 4; i = np.minimum(3, g.astype(int)); s.c = P[i] + (P[i + 1] - P[i]) * (g - i)[:, None]; r = np.random.default_rng(7); s.r = .95 + 1.75 * s.b ** 2; s.ph = r.uniform(0, 6.3, N); s.te = s.z["te"]; s.done = float(s.z["done"]); s.k = float(s.z["k"]); s.last(s.done + .02, "ALL EATEN"); s.off = True; s.back = s.sky()

    def sky(s):                                                                 # слабая дымка рукавов
        f = np.zeros((H, W, 3), np.float32); circle(f, CX, CY, RI, 8.0, np.array(WHITE, float)); return f

    def at(s, i): p = s.z["path"][i]; return np.array([[CX + p[0], CY + p[1]]]), np.array([p[2]]), np.array([0])

    def draw(s, f, i, t):
        x, y, r, m = s.z["path"][i]; f += s.back; tw = t * s.k; a = s.a + .34 / (1 + s.q / 170) * tw; X, Y = CX + s.q * np.cos(a), CY + s.q * np.sin(a); u = t - s.te; on = u < 0; pull = (u >= 0) & (u < .10); w = .80 + .20 * np.sin(s.ph + t * 5); stars(f, X[on], Y[on], s.r[on], s.c[on], ((.35 + .75 * s.b) * w)[on], (.13 + .08 * s.b[on]))
        bx, by = CX + x, CY + y; n = m / N; e = 1 + .035 * math.exp(-(t - s.te[u >= 0].max()) / .05) if (u >= 0).any() else 1.0; q = np.array([(170, 226, 255), (70, 160, 255), (64, 92, 255), (120, 70, 240)], float); g = min(2.999, n ** .7 * 3); j = int(g); edge = q[j] + (q[j + 1] - q[j]) * (g - j); rr = r * (e if r < 200 else 1)
        shine(f, bx, by, rr + 60, edge, .55); glass(f, bx, by, rr, edge * .26, edge, 1.0)
        z = u >= .10                                                            # съеденные горят внутри шара
        if z.any(): k = .90 * (rr - 4) / RI; b = s.a[z] + .5 * tw; stars(f, bx + s.q[z] * k * np.cos(b), by + s.q[z] * k * np.sin(b), np.maximum(.5, s.r[z] * min(1, .45 + .55 * r / RI)), s.c[z], s.b[z] * w[z] * min(1.0, .30 + .7 * (r / RI) ** .8) * min(1.0, 900 / max(1, z.sum()) * (r / 60) ** 1.4), np.full(z.sum(), .05 * min(1, r / 300)))
        if pull.any(): v = (u[pull] / .10)[:, None]; p = np.c_[X[pull], Y[pull]]; p = p + (np.array([[bx, by]]) - p) * v ** 1.5; stars(f, p[:, 0], p[:, 1], s.r[pull] * 1.5, s.c[pull], np.full(len(p), 1.0), np.full(len(p), .30))
        if t > s.done: d = t - s.done; circle(f, CX, CY, RI, 8.0, np.array([255., 255, 255]), 1.0, .20 + .6 * math.exp(-d / .22), 60.0)


if __name__ == "__main__": main(SPEC, sim, Scene, ((395.6, 1.2), (400.0, 4.8), (403.9, 8.4), (407.8, 11.6), (411.7, 15.2), (413.6, 17.0)), __file__)
