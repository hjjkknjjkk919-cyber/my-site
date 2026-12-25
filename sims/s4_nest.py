"""s2d04 №8 «Кольцо всё меньше»: каждый удар сжимает кольцо, пока оно не сядет на ядро; десять колец заполняют круг. Откуда: «Лазерный меч» 50qIQSMSgnk, 8-я механика, 3:19–3:47.
С кадров снято: белый шар в центре неподвижен, кольцо падает (≈ 9 радиусов/с²) и бьётся о него изнутри, от удара сжимается примерно на треть зазора, под конец дрожит всё чаще и садится; слева у надписи кольцо гаснет;
10 колец за 27 с. Своё: слоёный леденец вместо оранжевой мишени, цель — сам белый круг, надпись, звон бронзы, который учащается, как упавшая монета."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_08", ref="scratchpad/refv/50qIQSMSgnk")
A0, TH, N = 50.0, 44.0, 10; GV = 9.0 * RI; KS, CS = .665, 5.0; SNAP = 13.0; SUB = 24; T0 = -.25
COL = ((255, 78, 122), (255, 236, 205), (38, 208, 186), (255, 205, 48), (84, 116, 255), (255, 142, 40), (120, 232, 255), (196, 84, 255), (255, 244, 224), (255, 58, 88))


@njit(cache=True)
def drop(x, y, vx, vy, rho, a, path, hits):
    """Одно кольцо: центр, внутренний радиус rho вокруг ядра радиуса a. Возвращает кадр, на котором село, и число ударов."""
    h = 1 / 60 / SUB; nh = 0; show = rho
    for q in range(60 * 6 * SUB):
        if q % SUB == 0: k = q // SUB; path[k, 0], path[k, 1], path[k, 2] = x, y, show
        vy += GV * h; x += vx * h; y += vy * h; dx, dy = x - CX, y - CY; d = math.hypot(dx, dy) + 1e-9; show += (rho - show) * min(1.0, h * 48)
        if d > rho - a:
            nx, ny = dx / d, dy / d; b = vx * nx + vy * ny
            if b > 0:
                vx -= 1.93 * b * nx; vy -= 1.93 * b * ny; g = (rho - a) * KS - CS
                if nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = q * h, CX - nx * a, CY - ny * a, b, g
                nh += 1
                if g < SNAP: return q // SUB + 1, nh, show
                rho = a + g
            x, y = CX + nx * min(d, rho - a), CY + ny * min(d, rho - a)
    return -1, nh, show


def throw(k, seed):
    """Кольцо k влетает с края: номер запуска → начальные условия."""
    r = np.random.default_rng(1000 * k + seed); a = A0 + TH * k; g0 = r.uniform(360, 440) + (60 if k == 0 else 0); rho = a + g0; b = r.uniform(-.9, .9) + (0 if k % 2 else math.pi); x, y = CX + (g0 - 4) * math.cos(b), CY + (g0 - 4) * math.sin(b) * .8 - 40; return x, y, r.uniform(-500, 500), r.uniform(-900, 100), rho, a


def sim():
    want = np.linspace(2.12, 1.86, N); path = np.zeros((400, 3)); hits = np.zeros((60, 5)); rows = []; ev = []; lock = []; t0 = T0; out = []
    for k in range(N):                                                          # из 400 запусков — тот, что садится вовремя и бьётся с разных сторон
        best = None
        for s in range(400):
            f, nh, sh = drop(*throw(k, s), path, hits)
            if f < 0 or not 7 <= nh <= 13: continue
            a = np.unwrap(np.arctan2(hits[:nh, 2] - CY, hits[:nh, 1] - CX)); q = abs(f / 60 - want[k]) * 4 - min(1.2, a[: max(2, nh - 3)].std()) + 2.0 * max(0, hits[0, 0] - .55); q += 3 * (nh and hits[nh - 1, 0] - hits[nh - 2, 0] > .16)
            if best is None or q < best[0]: best = (q, s)
        f, nh, sh = drop(*throw(k, best[1]), path, hits); out.append((round(f / 60, 2), nh)); ev += [(t0 + h[0], *h[1:], k) for h in hits[:nh].copy()]; rows.append((t0, path[:f + 1].copy())); t0 += f / 60 + .085; lock.append(t0 - .02); t0 -= .13
    n = int((lock[-1] + 1.0) * 60); P = np.full((n, 2, 4), np.nan)               # до двух колец в кадре: одно садится, следующее уже летит
    for k, (t, p) in enumerate(rows):
        m = len(p); i0 = int(round(t * 60)); e = p[-1]; a = A0 + TH * k
        for j in range(m + 6):
            i = i0 + j
            if not 0 <= i < n: continue
            if j < m: q = p[j]
            else: u = ease((j - m + 1) / 5); q = (e[0] + (CX - e[0]) * u, e[1] + (CY - e[1]) * u, e[2] + (a - e[2]) * u)      # сел на ядро
            s = 0 if np.isnan(P[i, 0, 0]) else 1; P[i, s] = (*q, k)
    np.savez(OUT / "s08.npz", cnt=np.searchsorted(np.array(lock), np.arange(n) / 60, "right"), P=P, ev=np.array(ev), lock=np.array(lock)); print(out, "сели", np.round(lock, 2), "кадров", n, "=", round(n / 60, 2))


@njit(cache=True)
def hoop(dst, x, y, r0, r1, c, fade):
    """Кольцо леденца: цвет, светлый внутренний блик и тёмный внешний кант; у надписи плавно гаснет."""
    for py in range(max(0, int(y - r1 - 1)), min(dst.shape[0], int(y + r1 + 2))):
        for px in range(max(0, int(x - r1 - 1), 700 if fade else 0), min(dst.shape[1], int(x + r1 + 2))):
            d = math.hypot(px + .5 - x, py + .5 - y)
            if d > r1 + 1 or d < r0 - 1: continue
            a = cl(r1 - d + .5) * cl(d - r0 + .5) * (cl((px - 735) / 70.0) if fade else 1.0)
            if a <= 0: continue
            k = 1.0 - .30 * cl(d - (r1 - 5) + .5); w = .34 * cl(1 - abs(d - (r0 + 9)) / 5.0); mixp(dst, py, px, c[0] * k + (255 - c[0] * k) * w, c[1] * k + (255 - c[1] * k) * w, c[2] * k + (255 - c[2] * k) * w, a)


class Scene(Fast):
    NO = 8; LABEL = "RINGS"; fmt = staticmethod(lambda v: f"{v}/10"); ROWS = [[("EVERY HIT", WHITE)], [("SHRINKS", RED), ("THE", WHITE)], [("RING. CAN 10", WHITE)], [("FILL", WHITE), ("IT ALL?", RED)]]

    def setup(s):
        s.stack = [np.zeros((H, W, 3), np.float32)]; circle(s.stack[0], CX, CY, RI, 8.0, np.array(WHITE, float)); dot(s.stack[0], CX, CY, RI, (15, 17, 27))
        for k in range(N): f = s.stack[-1].copy(); hoop(f, CX, CY, A0 + TH * k, A0 + TH * (k + 1), np.array(COL[k], float), False); s.stack.append(f)
        s.last(float(s.z["lock"][-1]) + .05, "ALL FILLED")

    def draw(s, f, i, t):
        z = s.z; L = z["lock"]; k = int(np.searchsorted(L, t, "right")); f += s.stack[k]; u = t - (L[k - 1] if k else -9); g = .16 * math.exp(-max(0, u) / .10)
        if g > .01: a = A0 + TH * k; dot(f, CX, CY, a, WHITE, g)
        for q in z["P"][i]:
            if q[0] == q[0] and int(q[3]) >= k: hoop(f, q[0], q[1], q[2], q[2] + TH, np.array(COL[int(q[3])], float), True)
        for e in z["ev"][(z["ev"][:, 0] <= t) & (z["ev"][:, 0] > t - .16)]: v = (t - e[0]) / .16; shine(f, e[1], e[2], 60 + 70 * v, np.array([255., 255, 255]), .75 * (1 - v) ** 2)
        b = 1 + .10 * math.exp(-max(0, u) / .06) * math.cos(max(0, u) * 40); ball(f, CX, CY, A0 * b, (248, 248, 252))
        if k == N: circle(f, CX, CY, RI, 8.0, np.array([255., 255, 255]), 1.0, .20 + .6 * math.exp(-u / .22), 60.0)


if __name__ == "__main__": main(SPEC, sim, Scene, ((200.0, .3), (201.1, 1.7), (205.5, 5.0), (211.3, 9.0), (217.1, 13.2), (225.8, 19.4)), __file__)
