"""s2d04 №14 «Ядро»: шар от каждого удара растёт, пока не сядет в полость намертво; следующий рождается внутри него. Откуда: «Лазерный меч» 50qIQSMSgnk, 14-я механика, 6:34–7:00.
С кадров снято: круг, шар-кольцо толщиной 0,093 радиуса падает (≈ 5 радиусов/с²), от удара прибавляет около 0,09 радиуса, садится за 3,4 с, потом всё быстрее (под конец ≈ 1,9 с), 12 слоёв за 25 с, к центру светлее.
Своё: слои планеты — от холодной коры к раскалённому ядру, счёт слоёв, звук язычкового барабана: шар растёт — тон ниже."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_14", ref="scratchpad/refv/50qIQSMSgnk")
N = 11; TH = RI / N; GV = 2350.0; SUB = 24
COL = ((58, 28, 122), (104, 30, 142), (158, 28, 138), (208, 32, 112), (240, 50, 76), (255, 88, 50), (255, 128, 38), (255, 170, 42), (255, 206, 72), (255, 234, 140), (255, 252, 230))


@njit(cache=True)
def grow(x, y, vx, vy, C, a, nb, path, hits):
    """Один шар в полости радиуса C: после nb ударов он в неё врастает. Возвращает кадр посадки и число ударов."""
    h = 1 / 60 / SUB; da = (C - a) / nb; goal = a; nh = 0; last = -1.0
    for q in range(60 * 6 * SUB):
        t = q * h
        if q % SUB == 0: k = q // SUB; path[k, 0], path[k, 1], path[k, 2] = x, y, a
        vy += GV * h; x += vx * h; y += vy * h; a += (goal - a) * min(1.0, h * 26); dx, dy = x - CX, y - CY; d = math.hypot(dx, dy) + 1e-9
        if d > C - a:
            nx, ny = dx / d, dy / d; b = vx * nx + vy * ny; x, y = CX + nx * max(0.0, C - a), CY + ny * max(0.0, C - a)
            if b > 30:
                vx -= 1.97 * b * nx; vy -= 1.97 * b * ny
                if t - last > .045 and nh < len(hits):
                    hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, CX + nx * C, CY + ny * C, b, goal + da; nh += 1; last = t; goal = min(C, goal + da)
        if goal >= C - 1e-6 and C - a < 1.0: return q // SUB + 1, nh
    return -1, nh


def throw(k, seed):
    r = np.random.default_rng(1000 * k + seed); C = RI - TH * k; a = .20 * C if k < N - 1 else .24 * C; b = r.uniform(0, 6.283); d = r.uniform(0, .45) * (C - a); return CX + d * math.cos(b), CY + d * math.sin(b) - .10 * C, r.uniform(-1, 1) * 900 * math.sqrt(C / RI), r.uniform(-900, 300) * math.sqrt(C / RI), C, a, float([9, 9, 8, 8, 7, 7, 7, 6, 6, 5, 5][k])


def sim():
    want = np.linspace(2.55, 1.22, N); path = np.zeros((400, 3)); hits = np.zeros((60, 5)); rows, ev, lock = [], [], []; t0 = -.10
    for k in range(N):
        best = None
        for s in range(700):                                                    # из 700 запусков — тот, что садится вовремя и бьёт в разные стороны
            f, nh = grow(*throw(k, s), path, hits)
            if f < 0 or nh < 4: continue
            u = np.unwrap(np.arctan2(hits[:nh, 2] - CY, hits[:nh, 1] - CX)); g = np.diff(np.r_[0, hits[:nh, 0]]); q = abs(f / 60 - want[k]) * 4 - min(1.4, np.abs(np.diff(u)).mean()) + 2 * max(0, hits[0, 0] - .42) + 1.5 * max(0, g.max() - .52)
            if best is None or q < best[0]: best = (q, s)
        f, nh = grow(*throw(k, best[1]), path, hits); ev += [(t0 + h[0], *h[1:], k) for h in hits[:nh].copy()]; rows.append((t0, path[:f].copy())); t0 += f / 60; lock.append(t0); t0 += .035
    n = int((lock[-1] + 1.0) * 60); P = np.full((n, 4), np.nan)
    for k, (t, p) in enumerate(rows):
        i0 = int(round(t * 60)); C = RI - TH * k
        for j in range(len(p) + 2):
            if 0 <= i0 + j < n: q = p[min(j, len(p) - 1)]; u = 0 if j < len(p) - 3 else (j - len(p) + 4) / 6; P[i0 + j] = (q[0] + (CX - q[0]) * u, q[1] + (CY - q[1]) * u, q[2] + (C - q[2]) * u, k)
    np.savez(OUT / "s14.npz", cnt=np.searchsorted(np.array(lock), np.arange(n) / 60, "right"), P=P, ev=np.array(ev), lock=np.array(lock)); print("сели", np.round(lock, 2), "ударов", len(ev), "кадров", n, "=", round(n / 60, 2))


@njit(cache=True)
def shell(dst, x, y, r0, r1, c, a, hot):
    """Слой: цвет с лёгким светом от середины толщины и тонким тёмным швом снаружи; hot — вспышка."""
    for py in range(max(0, int(y - r1 - 1)), min(dst.shape[0], int(y + r1 + 2))):
        for px in range(max(0, int(x - r1 - 1)), min(dst.shape[1], int(x + r1 + 2))):
            d = math.hypot(px + .5 - x, py + .5 - y)
            if d > r1 + 1 or d < r0 - 1: continue
            u = (d - r0) / max(1.0, r1 - r0); k = 1.06 - .22 * u - .30 * cl(d - r1 + 3.0); w = hot; v = cl(r1 - d + .5) * (cl(d - r0 + .5) if r0 > 0 else 1.0) * a; mixp(dst, py, px, min(255.0, c[0] * k) * (1 - w) + 255 * w, min(255.0, c[1] * k) * (1 - w) + 255 * w, min(255.0, c[2] * k) * (1 - w) + 255 * w, v)


class Scene(Fast):
    NO = 14; LABEL = "LAYERS"; fmt = staticmethod(lambda v: f"{v}/11"); ROWS = [[("EVERY BOUNCE", WHITE)], [("GROWS THE BALL", WHITE)], [("UNTIL IT", WHITE), ("LOCKS.", RED)], [("CAN IT", WHITE), ("FILL UP?", RED)]]

    def setup(s):
        s.stack = [np.zeros((H, W, 3), np.float32)]; circle(s.stack[0], CX, CY, RI, 8.0, np.array(WHITE, float))
        for k in range(N): f = s.stack[-1].copy(); C = RI - TH * k; shell(f, CX, CY, max(0.0, C - TH), C, np.array(COL[k], float), 1.0, 0.0); s.stack.append(f)
        s.last(float(s.z["lock"][-1]) + .05, "SOLID CORE"); s.off = True

    def at(s, i): p = s.z["P"][i]; ok = p[0] == p[0]; return (np.array([[p[0], p[1]]]), np.array([p[2]]), np.array([int(p[3])])) if ok else (np.zeros((0, 2)), np.zeros(0), np.zeros(0, int))

    def draw(s, f, i, t):
        z = s.z; L = z["lock"]; k = int(np.searchsorted(L, t, "right")); f += s.stack[k]; u = t - (L[k - 1] if k else -9)
        if k and u < .30: C = RI - TH * (k - 1); shell(f, CX, CY, max(0.0, C - TH), C, np.array(COL[k - 1], float), 1.0, .80 * math.exp(-u / .07)); circle(f, CX, CY, C, 3.0, np.array([255., 255, 255]), .8 * math.exp(-u / .08), .5, 34.0)
        p, r, j = s.at(i)
        if len(r) and j[0] >= k:
            c = np.array(COL[j[0]], float); (x, y), a = p[0], r[0]; shine(f, x, y, a + 60, c, .30); shell(f, x, y, max(0.0, a - TH), a, c * .55 + 255 * .45 if j[0] < 3 else c, 1.0, .0)
            if a > TH + 1: dot(f, x, y, a - TH, (6, 6, 12), .55)
        for e in z["ev"][(z["ev"][:, 0] <= t) & (z["ev"][:, 0] > t - .16)]: v = (t - e[0]) / .16; shine(f, e[1], e[2], 50 + 70 * v, np.array([255., 236, 200]), .85 * (1 - v) ** 2)
        if k == N: g = math.exp(-u / .25); shine(f, CX, CY, 330 + 130 * g, np.array([255., 214, 130]), .55 * g + .12); circle(f, CX, CY, RI, 8.0, np.array([255., 255, 255]), 1.0, .20 + .6 * g, 60.0)


if __name__ == "__main__": main(SPEC, sim, Scene, ((394.75, .45), (396.5, 1.9), (399.5, 4.2), (405.0, 8.6), (412.7, 14.0), (418.1, 19.2)), __file__)
