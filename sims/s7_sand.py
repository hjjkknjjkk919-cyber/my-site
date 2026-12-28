"""s2d07 №9 «Песчаная мандала»: 100 000 песчинок на одной клетке; где набралось четыре, по одной уходит к каждому соседу. Откуда: Neon Clash VExo1T82HAM, «100,000 grains, one rule», 6:46–7:04.
Из примера: правило, число песчинок, счёт. Своё: вся горка сразу на одной клетке, раскалённая середина остывает и открывает узор, счёт — сколько раз клетка пересыпалась (≈178 миллионов).
python3 s7_sand.py sim | sheet [сек…] | ref | check | render"""
import math, sys
import cv2
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, GREY, Fast, Rec, main, say, rings, box, shine, io, back, mixp, cl

SPEC = dict(tag="s7_sand", ref="Neon Clash VExo1T82HAM, 100 000 песчинок и одно правило, 6:46–7:04")
N, Q, PX, HEAP = 265, 133, 4, 100000; C = N // 2; X0, Y0 = 1290 - N * PX // 2, 540 - N * PX // 2; GROW, COOL, END = 7.6, 16.55, 17.35
PAL = np.array([(255, 92, 150), (40, 226, 214), (255, 200, 70), (26, 62, 168)], np.float32)          # 0, 1, 2, 3 песчинки в клетке
RAMP = np.array([(150, 26, 74), (236, 74, 40), (255, 150, 36), (255, 220, 104), (255, 252, 232)], np.float32)      # жар: чем выше горка, тем белее


@njit(cache=True)
def sweep(h, a, n, odo):
    """n проходов: все клетки разом отдают соседям по h // 4. a — рабочая рамка, odo — сколько раз клетка пересыпалась."""
    s = 0; q = np.zeros_like(h); N = h.shape[0]
    for k in range(n):
        live = False; lo, hi = a[0], a[1]
        for i in range(lo, hi):
            for j in range(lo, hi): q[i, j] = h[i, j] >> 2
        for i in range(lo, hi):
            for j in range(lo, hi):
                v = q[i, j]
                if v: h[i, j] -= 4 * v; h[i - 1, j] += v; h[i + 1, j] += v; h[i, j - 1] += v; h[i, j + 1] += v; s += v; odo[i, j] += v; live = True
        if not live: return s, k
        edge = False
        for i in range(lo, hi):
            if h[lo, i] or h[hi - 1, i] or h[i, lo] or h[i, hi - 1]: edge = True
        if edge and lo > 2: a[0] -= 1; a[1] += 1
    return s, n


def start(): h = np.zeros((N, N), np.int64); h[C, C] = HEAP; return h, np.array([C - 2, C + 3]), np.zeros((N, N), np.int64)


def radius(h): return int(np.flatnonzero(h[C, C:]).max())


def sim():
    h, a, o = start(); R, k, t = [], 0, []                                              # сначала — сколько проходов до каждого радиуса и до полного покоя
    while True:
        s, d = sweep(h, a, 1 if k < 400 else 10, o); k += d; R.append(radius(h)); t.append(k)
        if d == 0 or (d < 10 and k > 400): break
    R, t = np.maximum.accumulate(R), np.array(t, float); total = t[-1]; r1 = 111.0; k1 = float(np.interp(r1, R + np.arange(len(R)) * 1e-6, t)); n = int(END * FPS); T = np.arange(n) / FPS
    want = np.interp(T, [0, GROW], [15.0, r1]); K = np.where(T < GROW, np.interp(want, R + np.arange(len(R)) * 1e-6, t), k1 + (total - k1) * np.clip((T - GROW) / (COOL - GROW), 0, 1) ** 1.12); K = np.maximum.accumulate(np.round(K).astype(int)); print("проходов", int(total), "рост до", int(k1))
    h, a, o = start(); rec = Rec(); G = np.zeros((n, Q, Q), np.uint8); A = np.zeros((n, Q, Q), np.uint8); Z = np.zeros((n, Q, Q), np.uint8); hz = np.zeros((N, N)); done = 0; tot = 0; heat = np.zeros((N, N)); act = []; old = o.copy(); stop = None
    for i in range(n):
        s, d = sweep(h, a, int(K[i]) - done, o) if K[i] > done else (0, 0); done = int(K[i]); tot += s; m = max(1, int(K[i] - (K[i - 1] if i else 0))); f = (o - old) / m; old[:] = o; now = np.clip(f * 2.6, 0, 1) ** .55; heat = np.maximum(now, heat * .86 + now * .14) if i else now
        m9 = cv2.GaussianBlur(h.astype(np.float64), (0, 0), 3.2); hz = m9 if i == 0 else np.maximum(hz * .7 + m9 * .3, 0); Z[i] = np.round(np.clip(np.log1p(5 * np.maximum(hz[C:, C:] - 2.08, 0)) / 5.6, 0, 1) ** .9 * 255); G[i] = np.where((o[C:, C:] == 0) & (h[C:, C:] == 0), 9, np.minimum(h[C:, C:], 4)); A[i] = np.round(np.clip(heat[C:, C:], 0, 1) * 255); act.append(int((h > 3).sum())); rec.shot(cnt=int(tot), hot=act[-1], rad=radius(h)); stop = i / FPS if stop is None and act[-1] == 0 else stop
    rec.save(9, G=G, A=A, Z=Z, stop=stop); print("пересыпаний", tot, "успокоилось на", round(stop, 2), "песчинок", int(h.sum()), "радиус", radius(h))


@njit(cache=True)
def paint(dst, g, a, zz, pal, ramp, x0, y0, px, sheen):
    """Четверть узора → весь квадрат: цвет клетки, поверх жар; у каждой клетки чуть темнее нижний и правый край."""
    q = g.shape[0]; n = 2 * q - 1
    for i in range(n):
        u = abs(i - q + 1)
        for j in range(n):
            v = abs(j - q + 1); k = g[u, v]; e = a[u, v] / 255.0
            if k == 9: continue
            b = pal[min(k, 3)]; r0, r1, r2 = b[0], b[1], b[2]; w = min(.93, 1.9 * e); z = zz[u, v] / 255.0 * 4; m = min(3, int(z)); z -= m; h0, h1, h2 = ramp[m, 0] + (ramp[m + 1, 0] - ramp[m, 0]) * z, ramp[m, 1] + (ramp[m + 1, 1] - ramp[m, 1]) * z, ramp[m, 2] + (ramp[m + 1, 2] - ramp[m, 2]) * z; r0 += (h0 - r0) * w; r1 += (h1 - r1) * w; r2 += (h2 - r2) * w
            s = math.exp(-((i + j) / (2.0 * n) - sheen) ** 2 / .0016) * .55 if sheen > -.5 else 0.0; r0 += (255 - r0) * s; r1 += (255 - r1) * s; r2 += (255 - r2) * s
            for y in range(px):
                Y = y0 + i * px + y
                if Y < 0 or Y >= dst.shape[0]: continue
                for x in range(px):
                    X = x0 + j * px + x
                    if X >= dst.shape[1]: continue
                    c = .74 if (y == px - 1 or x == px - 1) else 1.06 if (y == 0 and x == 0) else 1.0; dst[Y, X, 0] = min(255.0, r0 * c); dst[Y, X, 1] = min(255.0, r1 * c); dst[Y, X, 2] = min(255.0, r2 * c)


class Scene(Fast):
    NO = 9; ROWS = [[("100,000 GRAINS", WHITE)], [("ON 1 SQUARE.", WHITE)], [("4 TOGETHER", WHITE)], [("SPILL", RED), ("OVER.", WHITE)]]; LABEL = "SPILLS"; SIZE = 88; EVERY = 2

    def setup(s): s.stop = float(s.z["stop"]); s.last(s.stop + .02, "PERFECT!")

    def draw(s, f, i, t):
        g, a, zz = s.z["G"][i], s.z["A"][i], s.z["Z"][i]; r = float(s.z["rad"][i]); hot = float(s.z["hot"][i]) / 9800; glow = float(np.clip(hot, 0, 1)) ** .5
        if glow > 0: shine(f, 1290.0, 540.0, min(530.0, r * PX + 90), np.array((255.0, 120.0, 40.0)), .42 * glow)
        u = (t - s.stop - .02) / .62; paint(f, g, a, zz, PAL, RAMP, X0, Y0, PX, -.15 + 1.3 * u if u > 0 else -9.0)
        v = 1 - float(io((t - 1.05) / .35))
        if v > 0: say(f, "100,000 GRAINS", 1290, 540 - r * PX - 62, 72, WHITE, v)
        for k in range(4): x = 1756 + 38 * k; box(f, x, 1036, 15, 15, 4, PAL[k], PAL[k] * .8); say(f, str(k), x, 1000, 24, GREY)
        if t > s.stop: rings(f, 1290, 540, t - s.stop, 560, WHITE, .5, 8)


PAIRS = [(26, .6), (26, 4.0), (26, 9.0), (26, 13.0), (26, 17.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
