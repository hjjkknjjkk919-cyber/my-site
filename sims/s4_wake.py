"""s2d04 №9 «Кого коснулся, тот проснулся»: шарик будит спящих, разбуженные будят соседей. Откуда: «Крокодил» Eg990emfefc, 9-я механика, 3:30–3:49.
С кадров снято: ≈2 900 спящих шаров лежат ровной решёткой (шаг 17,3, шар чуть меньше шага), белый шар начинает сверху в маленькой пустоте; тронутый вспыхивает белым ободком, лежит ещё ≈ 0,3 с и только потом летит — поэтому волна идёт
ровным шестиугольником (37 на 2,5 с, 442 на 7,5 с, 945 на 10,8 с, 1 837 на 14 с, все на 17,5 с); тяжести нет, газ стучит о стенки; в конце круг лопается. Своё: ночь и радуга по времени пробуждения, надпись, звук гальки."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_09", ref="scratchpad/cmp/Eg990emfefc")
STEP, RB, RW = 17.3, 6.8, 13.0; SUB = 8; D0, D1 = .355, .284


@njit(cache=True)
def run(P, V, R, st, tw, nx, t, h, hits, nh, dly, seed):
    """Подшаг: 0 — спит (стоит намертво), 1 — разбужен, но ещё лежит, 2 — летит. Массы равны, белый тяжелее."""
    n = len(P); np.random.seed(seed)
    for i in range(n):
        if st[i] == 1 and t >= tw[i] + dly[i]: st[i] = 2
        if st[i] == 2: P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
    I, J, rm = near(P, R, np.ones(n, np.bool_), n, .05)
    for m in range(len(I)):
        i, j = I[m], J[m]
        if st[i] < 2 and st[j] < 2: continue
        dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = R[i] + R[j]; d2 = dx * dx + dy * dy
        if d2 >= s * s: continue
        d = math.sqrt(d2) + 1e-9; ux, uy = dx / d, dy / d; o = s - d; a, b = st[i], st[j]
        if a == 2 and b == 2:
            wi = .22 if i == 0 else 1.0; wj = .22 if j == 0 else 1.0; w = wi + wj; P[i, 0] -= ux * o * wi / w; P[i, 1] -= uy * o * wi / w; P[j, 0] += ux * o * wj / w; P[j, 1] += uy * o * wj / w; q = (V[i, 0] - V[j, 0]) * ux + (V[i, 1] - V[j, 1]) * uy
            if q > 0: q *= 1.75 / w; V[i, 0] -= ux * q * wi; V[i, 1] -= uy * q * wi; V[j, 0] += ux * q * wj; V[j, 1] += uy * q * wj
            continue
        if b == 2: i, j = j, i; ux, uy = -ux, -uy
        P[i, 0] -= ux * o; P[i, 1] -= uy * o; q = V[i, 0] * ux + V[i, 1] * uy             # i летит, j лежит
        if q > 0:
            V[i, 0] -= 2 * ux * q; V[i, 1] -= 2 * uy * q
            if st[j] == 0:
                st[j] = 1; tw[j] = t; c = math.atan2(uy, ux) + np.random.normal(0, .35); V[j, 0], V[j, 1] = 260 * math.cos(c), 260 * math.sin(c)
                if nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[j, 0], P[j, 1], q, 1, j; nh += 1
    for i in range(n):
        if st[i] < 2: continue
        dx, dy = P[i, 0] - CX, P[i, 1] - CY; d = math.hypot(dx, dy)
        if d > RI - R[i]:
            ux, uy = dx / d, dy / d; P[i, 0], P[i, 1] = CX + ux * (RI - R[i]), CY + uy * (RI - R[i]); q = V[i, 0] * ux + V[i, 1] * uy
            if q > 0:
                V[i, 0] -= 2 * ux * q; V[i, 1] -= 2 * uy * q
                if i == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], q, 2, i; nh += 1
    return nh


def sim(seed=4, cap=24):
    r = np.random.default_rng(int(seed)); k = np.arange(-40, 41); X, Y = np.meshgrid(k, k); q = np.c_[(CX + (X + .5 * (Y % 2)) * STEP).ravel(), (CY + Y * STEP * math.sqrt(3) / 2).ravel()]; q = q[np.hypot(*(q - CC).T) < RI - RB - 2]; hole = np.array([CX + 6, CY - RI + 78]); q = q[np.hypot(*(q - hole).T) > 46]
    P = np.r_[[hole], q]; n = len(P); R = np.full(n, RB); R[0] = RW; V = np.zeros((n, 2)); V[0] = 120, 330; st = np.zeros(n, np.int64); st[0] = 2; tw = np.full(n, 99.0); dly = np.interp(P[:, 1], [CY - RI, CY + RI], [D0, D1]) * r.uniform(.86, 1.14, n); hits = np.zeros((40000, 6)); nh = 0; F, S, C = [], [], []; h = 1 / FPS / SUB; done = None; fi = 0; print("шаров", n - 1)
    while fi < cap * FPS:
        t = fi / FPS
        if done is None:
            for u in range(SUB): nh = run(P, V, R, st, tw, 0, t + u * h, h, hits, nh, dly, int(seed) * 100003 + fi * SUB + u)
            m = st == 2; v = np.hypot(*V[m].T); goal = np.interp(t, [0, 6, 14, 18], [260, 260, 330, 420]); V[m] *= np.clip(goal / np.maximum(v, 1e-6), .96, 1.10)[:, None]      # каждый держит свою скорость, удары неупругие — толпа сама сбивается в потоки и водовороты
            if (st > 0).all(): done = t
        else:                                                                   # все проснулись: ещё 0,3 с толпа гудит, потом круг лопается и все улетают
            u = t - done
            if u < .34:
                for q in range(SUB): nh = run(P, V, R, st, tw, 0, t + q * h, h, hits, nh, dly, fi * SUB + q)
                V *= 1.05
            else:
                if u < .34 + 1 / FPS: e = P - CC; V = V * .6 + e / RI * 1050 + r.normal(0, 130, V.shape); V[:, 1] -= 420
                V[:, 1] += 2100 / FPS; P = P + V / FPS
            if u > 1.30: break
        F.append(np.clip(P * 16, -32000, 32000).astype(np.int16)); S.append(st.astype(np.int8)); C.append(int((st > 0).sum()) - 1); fi += 1
    np.savez(OUT / "s09.npz", cnt=np.array(C), Q=np.array(F), tw=tw, hits=hits[:nh], done=done or -1, R=R); print("проснулись все на", done and round(done, 2), "кадров", len(F), "=", round(len(F) / FPS, 2), "| по секундам", C[::120])


class Scene(Fast):
    NO = 9; LABEL = "AWAKE"; ROWS = [[("ONE TOUCH", WHITE)], [("WAKES", RED), ("THEM UP.", WHITE)], [("WILL THEY", WHITE)], [("ALL", WHITE), ("WAKE?", RED)]]

    def setup(s):
        z = s.z; s.tw, s.R, s.done = z["tw"], z["R"], float(z["done"]); s.boom = s.done + .34; s.ids = np.arange(len(s.R)); s.off = True; r = np.random.default_rng(9); u = np.clip(s.tw / s.done, 0, 1); s.col = hue_rgb((.135 - .80 * u + r.normal(0, .010, len(u))) % 1).astype(float); s.col[0] = 255; q = r.uniform(.86, 1.14, len(u))[:, None]; s.night = np.array([40., 47, 82]) * q; s.last(s.done + .05, "ALL AWAKE")

    def at(s, i): return s.z["Q"][i].astype(float) / 16, s.R, s.ids

    def draw(s, f, i, t):
        P, R, _ = s.at(i); w = s.tw <= t; w[0] = True; a = ~w
        if t < s.boom: circle(f, CX, CY, RI, 8.0, np.array(WHITE, float), 1.0, .20 + .5 * math.exp(-max(0, t - s.done) / .2) * (t > s.done), 22.0 + 30 * (t > s.done))
        else: broken(f, t - s.boom, 9)
        splat(f, P[a, 0], P[a, 1], R[a], s.night[a].astype(np.float32)); g = np.clip((t - s.tw) / .22, 0, 1); c = s.col + (255 - s.col) * (.85 * (1 - g))[:, None]; w[0] = False; splat(f, P[w, 0], P[w, 1], R[w] * (1 + .22 * np.sin(np.pi * g[w])), c[w].astype(np.float32))
        shine(f, P[0, 0], P[0, 1], 60, np.array([255., 255, 255]), .30); ball(f, P[0, 0], P[0, 1], RW, (252, 252, 255))
        if t > s.boom: u = t - s.boom; f += 60 * math.exp(-u / .07)


if __name__ == "__main__": main(SPEC, sim, Scene, ((211.5, .8), (215.0, 4.6), (217.5, 7.4), (220.8, 11.0), (224.0, 14.2), (227.3, 17.4)), __file__)
