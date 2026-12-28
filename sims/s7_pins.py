"""s2d07 №5 «Кегли»: один шар против 10, 120 и 1 275 кеглей. Откуда: Neon Clash VExo1T82HAM, «1 ball vs 1,275 pins», 1:31–1:43; рядом Physics Dial HDJOnfM6O9c, «Can a single roll split 78 pins?», 3:54.
Из примера: вид сверху, треугольник в 50 рядов, счёт упавших. Своё: три захода 10 → 120 → 1 275, настоящие размеры кегли и шара, кегли валят друг друга, упавшая красится по мигу падения — видна радужная волна.
Единица длины — шаг кеглей (12 дюймов).   python3 s7_pins.py search | sim [зёрна трёх заходов] | sheet [сек…] | ref | check | render"""
import math, sys, time
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, GREY, Fast, Rec, main, stamp, say, rings, burst, dot, ball, line, hue_rgb, io, back

SPEC = dict(tag="s7_pins", ref="Neon Clash VExo1T82HAM, 1 шар против 1 275 кеглей, 1:31–1:43")
LEN, RAD, G = 1.25, np.array([.17, .20, .115]), 32.2; SK = np.array([0.0, .36, 1.0]); WK = np.array([.34, .44, .22]); SC = float((SK * WK).sum())
ROUND = [dict(rows=4, d=150.0, x=1110.0, v=17.0, z=1.0, top=15.0, wall=9.0, sec=2.85), dict(rows=15, d=62.0, x=1010.0, v=15.0, z=1.40, top=7.5, wall=9.0, sec=4.35), dict(rows=50, d=20.4, x=978.0, v=15.0, z=1.55, top=5.0, wall=.62, sec=12.4)]          # z — размер кегли и шара к шагу: в больших треугольниках кегли стоят теснее, иначе волна гаснет


MU, SLIP = .16, .0035


def rack(n): return np.array([(i * math.sqrt(3) / 2, j - i / 2) for i in range(n) for j in range(i + 1)], float)


@njit(cache=True)
def run(P, V, A, stand, th, om, bp, bv, rb, mb, n, h, its, hz, RAD, SK, WK, SC, out, bout, tf, mu, slip, xmax, ln, top, wall):
    """P[i, 3, 2] — низ, пузо, голова кегли; стоячая — один круг. Толчок дальше slip роняет её в сторону толчка, тяжесть доваливает."""
    m = len(P); every = int(round(1 / h / 60)); hits = 0; cell = max(.92, 2.05 * RAD[1], RAD[1] + rb * 0); nx, ny = int((xmax + 8) / cell) + 4, int((2 * hz + 8) / cell) + 4; head = np.full((nx, ny), -1); nxt = np.full(3 * m, -1); st = np.zeros((m, 2)); Q = P.copy(); wob = np.zeros(m)
    for s in range(n):
        t = s * h
        if s % every == 0:
            f = s // every
            for i in range(m): out[f, i, 0], out[f, i, 1], out[f, i, 2], out[f, i, 3], out[f, i, 4] = P[i, 0, 0], P[i, 0, 1], P[i, 2, 0], P[i, 2, 1], th[i] if not stand[i] else -wob[i]
            bout[f, 0], bout[f, 1] = bp[0], bp[1]
        bq0, bq1 = bp[0], bp[1]; bp[0] += bv[0] * h; bp[1] += bv[1] * h
        for i in range(m):
            wob[i] *= 1 - 6 * h
            for k in range(3): Q[i, k, 0] = P[i, k, 0]; Q[i, k, 1] = P[i, k, 1]
            if stand[i]: continue
            if th[i] < 1.5707: om[i] += 48.3 / ln * math.sin(th[i]) * h; th[i] = min(1.5708, th[i] + om[i] * h)
            grip = mu * G * h * (1.0 if th[i] > 1.2 else .35)
            for k in range(3):
                v = math.hypot(V[i, k, 0], V[i, k, 1])
                if v > 1e-9: q = max(0.0, v - grip) / v; V[i, k, 0] *= q; V[i, k, 1] *= q
                P[i, k, 0] += V[i, k, 0] * h; P[i, k, 1] += V[i, k, 1] * h
                if P[i, k, 0] > wall - RAD[k]: P[i, k, 0] = wall - RAD[k]; V[i, k, 0] *= -.4                 # подушка в конце дорожки
        for it in range(its):
            if it == 0:
                head[:] = -1
                for i in range(m):
                    for k in range(3 if not stand[i] else 1):
                        gx, gy = min(nx - 1, max(0, int((P[i, k, 0] + 4) / cell))), min(ny - 1, max(0, int((P[i, k, 1] + hz + 4) / cell))); j = 3 * i + k; nxt[j] = head[gx, gy]; head[gx, gy] = j
            for i in range(m):
                si = stand[i]
                for k in range(3 if not si else 1):
                    x, y = P[i, k, 0], P[i, k, 1]; r = RAD[1] if si else RAD[k]; wi = 1.0 if si else 1 / (3 * WK[k]); gx, gy = min(nx - 1, max(0, int((x + 4) / cell))), min(ny - 1, max(0, int((y + hz + 4) / cell)))
                    dx, dy = x - bp[0], y - bp[1]; d = math.hypot(dx, dy); e = r + rb - d
                    if e > 0 and d > 1e-9: wt = 1 / mb; q = e / (wi + wt) / d; P[i, k, 0] += dx * q * wi; P[i, k, 1] += dy * q * wi; bp[0] -= dx * q * wt; bp[1] -= dy * q * wt; x, y = P[i, k, 0], P[i, k, 1]
                    for ax in range(max(0, gx - 1), min(nx, gx + 2)):
                        for ay in range(max(0, gy - 1), min(ny, gy + 2)):
                            j = head[ax, ay]
                            while j >= 0:
                                o, l = j // 3, j % 3
                                if o > i:
                                    so = stand[o]; dx, dy = P[o, l, 0] - x, P[o, l, 1] - y; e = r + (RAD[1] if so else RAD[l]); d2 = dx * dx + dy * dy
                                    if d2 < e * e and d2 > 1e-12 and not (si and so): d = math.sqrt(d2); wo = 1.0 if so else 1 / (3 * WK[l]); q = (e - d) / (wi + wo) / d; P[i, k, 0] -= dx * q * wi; P[i, k, 1] -= dy * q * wi; P[o, l, 0] += dx * q * wo; P[o, l, 1] += dy * q * wo; x, y = P[i, k, 0], P[i, k, 1]
                                j = nxt[j]
            for i in range(m):
                if stand[i]: continue
                L = max(.03, ln * math.sin(th[i])); cx = cy = ux = uy = 0.0
                for k in range(3): cx += P[i, k, 0] * WK[k]; cy += P[i, k, 1] * WK[k]
                for k in range(3): ux += (P[i, k, 0] - cx) * (SK[k] - SC) * WK[k]; uy += (P[i, k, 1] - cy) * (SK[k] - SC) * WK[k]
                d = math.hypot(ux, uy)
                if d < 1e-12: ux, uy = st[i, 0], st[i, 1]
                else: ux /= d; uy /= d
                st[i, 0], st[i, 1] = ux, uy
                for k in range(3): P[i, k, 0] = cx + ux * (SK[k] - SC) * L; P[i, k, 1] = cy + uy * (SK[k] - SC) * L
        bv[0] = (bp[0] - bq0) / h; bv[1] = (bp[1] - bq1) / h
        for i in range(m):
            if stand[i]:
                dx, dy = P[i, 0, 0] - A[i, 0], P[i, 0, 1] - A[i, 1]; d = math.hypot(dx, dy)
                if d > slip:
                    v = min(top, d / h); ux, uy = dx / d, dy / d; stand[i] = False; tf[i] = t; th[i] = .10; om[i] = min(7.0, .8 + .45 * v); st[i, 0], st[i, 1] = ux, uy
                    for k in range(3): P[i, k, 0] = P[i, 0, 0] if k else P[i, 0, 0]; P[i, k, 1] = P[i, 0, 1]; V[i, k, 0] = ux * v * (.25 + .5 * SK[k]); V[i, k, 1] = uy * v * (.25 + .5 * SK[k])
                    x0, y0 = P[i, 0, 0], P[i, 0, 1]
                    for k in range(3): P[i, k, 0] = x0 + ux * (SK[k] - SC) * .1 * ln; P[i, k, 1] = y0 + uy * (SK[k] - SC) * .1 * ln
                else:
                    if d > .15 * slip: wob[i] = max(wob[i], d / slip)
                    for k in range(3): P[i, k, 0] = A[i, 0]; P[i, k, 1] = A[i, 1]
            else:
                for k in range(3): V[i, k, 0] = (P[i, k, 0] - Q[i, k, 0]) / h; V[i, k, 1] = (P[i, k, 1] - Q[i, k, 1]) / h; v = math.hypot(V[i, k, 0], V[i, k, 1]); q = min(1.0, top / max(v, 1e-9)); V[i, k, 0] *= q; V[i, k, 1] *= q
    return int((~stand).sum())


def play(r, seed, sec=None):
    q = ROUND[r]; rg = np.random.default_rng(int(seed)); A = rack(q["rows"]); m = len(A); A = A + rg.normal(0, .008, A.shape); P = np.repeat(A[:, None], 3, 1); hz_ = 480 if r < 2 else 360; n = int((sec or q["sec"]) * hz_); every = hz_ // 60; out = np.zeros((n // every + 1, m, 5), np.float32); bo = np.zeros((n // every + 1, 2), np.float32); tf = np.full(m, np.inf); go = .42 if r == 0 else .30; z = q["z"]; rb = .354 * z; bp = np.array([-rb - .2 * z - q["v"] * go, rg.uniform(-.30, .30)]); bv = np.array([q["v"], -bp[1] / go * rg.uniform(.1, 1.3)])
    k = run(P, np.zeros((m, 3, 2)), A, np.ones(m, np.bool_), np.zeros(m), np.zeros(m), bp, bv, rb, 4.4, n, 1 / hz_, 4 if r < 2 else 3, q["rows"] / 2, RAD * z, SK, WK, SC, out, bo, tf, MU, SLIP, q["rows"] * .87, LEN * z, q["top"], (q["rows"] - 1) * .8660254 + q["wall"]); return k, out, bo, tf


def search(r=2, a=0, b=8):
    for sd in range(int(a), int(b)): t0 = time.time(); k, o, bo, tf = play(int(r), sd); q = np.sort(tf[np.isfinite(tf)]); print("заход", r, "зерно", sd, "упало", k, "из", len(tf), "последние на", q[-4:].round(2), "половина к", round(float(q[len(q) // 2]), 2), round(time.time() - t0, 1), "с", flush=True)


if __name__ == "__main__" and sys.argv[1] == "search": search(*sys.argv[2:5])
