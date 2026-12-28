"""s2d07 №21 «Барабан»: барабан крутится всё быстрее; при скольких оборотах шары прилипнут к стенке? Откуда: Physics Dial HDJOnfM6O9c, «At what RPM do the balls stick to the wall?», 10:37–10:53.
Из примера: правило и вопрос про обороты. Своё: стиральный барабан с рёбрами, цветные слои перемешиваются, трение и вращение каждого шара настоящие; в конце тормоз — и всё падает.
python3 s7_drum.py sim [зерно] | sheet [сек…] | ref | check | render"""
import math, sys
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, GREY, DIM, Fast, Rec, main, say, rings, burst, dot, line, circle, splat, hue_rgb, io, back

SPEC = dict(tag="s7_drum", ref="Physics Dial HDJOnfM6O9c, при каких оборотах шары прилипнут, 10:37–10:53")
CX, CY, R = 1290.0, 540.0, 500.0; RB, M, G, RIB, NR = 24.0, 156, 2600.0, 15.0, 10; SPIN, HOLD = 14.2, 2.9; STOP = SPIN + HOLD; END = STOP + 1.55


def omega(t): return float(np.interp(t, [0, 2.0, 10.0, 12.6, SPIN, 16.0, STOP, STOP + .16], [.80, 1.20, 2.80, 3.80, 4.8, 5.6, 5.6, 0.0]))


@njit(cache=True)
def run(P, V, S, W_, n, sub, R, r, G, rib, NR, mu, muw, rest, out, spin, hits, seed):
    """W_ — обороты барабана по подшагам (рад/с). Контакты раздвигаются, трение крутит шары; рёбра — полукруги, едут вместе со стенкой."""
    m = len(P); h = 1 / (60.0 * sub); cell = 2 * r * 1.05; g = int(2 * R / cell) + 4; head = np.full((g, g), -1); nxt = np.full(m, -1); I, J = np.empty(m * 8, np.int64), np.empty(m * 8, np.int64); L = np.zeros(m * 8); LW = np.zeros(m); LR = np.zeros((m, NR)); ang = 0.0; nh = 0; Q = P.copy(); touch = np.zeros(m); seen = np.zeros((m, m), np.float32)
    for s in range(n * sub):
        o = W_[s]; ang += o * h; t = s * h
        if s % sub == 0: f = s // sub; out[f] = P; spin[f] = ang
        for i in range(m): Q[i] = P[i]; V[i, 1] += G * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        head[:] = -1; k = 0
        for i in range(m): gx, gy = min(g - 1, max(0, int((P[i, 0] + R) / cell) + 1)), min(g - 1, max(0, int((P[i, 1] + R) / cell) + 1)); nxt[i] = head[gx, gy]; head[gx, gy] = i
        for i in range(m):
            gx, gy = min(g - 1, max(0, int((P[i, 0] + R) / cell) + 1)), min(g - 1, max(0, int((P[i, 1] + R) / cell) + 1))
            for a in range(max(0, gx - 1), min(g, gx + 2)):
                for b in range(max(0, gy - 1), min(g, gy + 2)):
                    j = head[a, b]
                    while j >= 0:
                        if j > i and (P[i, 0] - P[j, 0]) ** 2 + (P[i, 1] - P[j, 1]) ** 2 < (2.08 * r) ** 2 and k < len(I): I[k] = i; J[k] = j; L[k] = 0; k += 1
                        j = nxt[j]
        LW[:] = 0; LR[:] = 0
        for it in range(6):
            for c in range(k):
                i, j = I[c], J[c]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = math.sqrt(dx * dx + dy * dy) + 1e-9; e = 2 * r - d
                if e > 0: q = .5 * e / d; P[i, 0] -= dx * q; P[i, 1] -= dy * q; P[j, 0] += dx * q; P[j, 1] += dy * q; L[c] += .5 * e
            for i in range(m):
                for z in range(NR):
                    a = ang + 6.283185307 * z / NR; x, y = (R - 2) * math.cos(a), (R - 2) * math.sin(a); dx, dy = P[i, 0] - x, P[i, 1] - y; d = math.sqrt(dx * dx + dy * dy); e = r + rib - d
                    if e > 0 and d > 1e-9: P[i, 0] += dx / d * e; P[i, 1] += dy / d * e; LR[i, z] += e
                d = math.sqrt(P[i, 0] ** 2 + P[i, 1] ** 2); e = d - (R - r)
                if e > 0: P[i, 0] -= P[i, 0] / d * e; P[i, 1] -= P[i, 1] / d * e; LW[i] += e
        for i in range(m): V[i, 0], V[i, 1] = (P[i, 0] - Q[i, 0]) / h, (P[i, 1] - Q[i, 1]) / h
        for c in range(k):
            if L[c] <= 0: continue
            i, j = I[c], J[c]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = math.sqrt(dx * dx + dy * dy) + 1e-9; nx, ny = dx / d, dy / d; tx, ty = -ny, nx; vn = (V[j, 0] - V[i, 0]) * nx + (V[j, 1] - V[i, 1]) * ny
            vt = (V[j, 0] - V[i, 0]) * tx + (V[j, 1] - V[i, 1]) * ty - (S[i] + S[j]) * r; lim = mu * L[c] / h; q = max(-lim, min(lim, vt / 6.0)); V[i, 0] += q * tx; V[i, 1] += q * ty; V[j, 0] -= q * tx; V[j, 1] -= q * ty; S[i] += 2 * q / r; S[j] += 2 * q / r
            f = L[c] / h
            if f > 60 and t - seen[i, j] > .09 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, .5 * (P[i, 0] + P[j, 0]), .5 * (P[i, 1] + P[j, 1]), f, 0; nh += 1
            seen[i, j] = t
        for i in range(m):
            if LW[i] > 0:
                d = math.sqrt(P[i, 0] ** 2 + P[i, 1] ** 2) + 1e-9; nx, ny = P[i, 0] / d, P[i, 1] / d; tx, ty = -ny, nx; vt = V[i, 0] * tx + V[i, 1] * ty + S[i] * r - o * R; lim = muw * LW[i] / h; q = max(-lim, min(lim, vt / 3.0)); V[i, 0] -= q * tx; V[i, 1] -= q * ty; S[i] -= 2 * q / r; f = LW[i] / h
                if f > 80 and t - touch[i] > .10 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, P[i, 0], P[i, 1], f, 1; nh += 1
                touch[i] = t
            for z in range(NR):
                if LR[i, z] > 0:
                    a = ang + 6.283185307 * z / NR; x, y = (R - 2) * math.cos(a), (R - 2) * math.sin(a); dx, dy = P[i, 0] - x, P[i, 1] - y; d = math.sqrt(dx * dx + dy * dy) + 1e-9; nx, ny = dx / d, dy / d; tx, ty = -ny, nx; ux, uy = -o * y, o * x; vt = (V[i, 0] - ux) * tx + (V[i, 1] - uy) * ty - S[i] * r; lim = muw * LR[i, z] / h; q = max(-lim, min(lim, vt / 3.0)); V[i, 0] -= q * tx; V[i, 1] -= q * ty; S[i] += 2 * q / r
            v = math.sqrt(V[i, 0] ** 2 + V[i, 1] ** 2)
            if v > 5200: V[i, 0] *= 5200 / v; V[i, 1] *= 5200 / v                      # стенка сама едет до 2 700 px/с: потолок ниже срывал шары
            S[i] *= 1 - .6 * h
    return nh


def play(seed=1, secs=END):
    rg = np.random.default_rng(int(seed)); P = []; y = R - RB - 2
    while len(P) < M:                                                           # насыпаны рядами снизу
        w = math.sqrt(max(0.0, (R - RB - 4) ** 2 - max(abs(y), 1) ** 2)); n = int(w / RB); xs = (np.arange(n) - (n - 1) / 2) * 2.03 * RB; P += [(x + rg.uniform(-.5, .5), y) for x in xs]; y -= 1.76 * RB
    P = np.array(P[:M]); sub = 10; n = int(secs * FPS); W_ = np.array([omega(k / (60.0 * sub)) for k in range(n * sub)]); out = np.zeros((n, M, 2)); spin = np.zeros(n); hits = np.zeros((200000, 5)); Q = P.copy(); warm = 90; o2 = np.zeros((warm, M, 2)); s2 = np.zeros(warm); V, S = np.zeros((M, 2)), np.zeros(M); run(Q, V, S, np.full(warm * sub, omega(0)), warm, sub, R, RB, G, RIB, NR, .45, .70, .2, o2, s2, np.zeros((9, 5)), 1)      # до первой секунды барабан уже крутится
    k = run(Q, V, S, W_, n, sub, R, RB, G, RIB, NR, .45, .70, .2, out, spin, hits, 1); return P, out, spin + s2[-1], hits[:k]


def stuck(out, spin):
    """Сколько шаров прилипло на каждом кадре: шар .4 с едет вместе со стенкой и проехал так верхнюю часть барабана; сорвался — не считается. Число сглажено, чтобы не прыгало туда-обратно на один кадр."""
    n, m, _ = out.shape; A = np.unwrap(np.arctan2(out[..., 1], out[..., 0]), axis=0) - spin[:, None]; r = np.hypot(out[..., 0], out[..., 1]); st = np.zeros(m, bool); c = np.zeros(n, int)
    for i in range(n): co = (np.abs(A[i] - A[max(0, i - 24)]) < .10) & (r[i] > .5 * R); st = (st | co & (out[i, :, 1] < -.3 * R)) & co; c[i] = st.sum()
    e = int(STOP * FPS); g = lambda q: np.array([np.median(q[max(0, i - 7):i + 8]) for i in range(len(q))]).astype(int); return np.r_[g(c[:e]), g(c[e:])]


def sim(seed=3):
    P, out, spin, hits = play(seed); n = len(out); st = stuck(out, spin); rec = Rec(); w = np.array([omega(i / FPS) for i in range(n)]) * 60 / (2 * math.pi)
    for i in range(n): rec.shot(cnt=round(w[i] * 10), stuck=st[i], spin=spin[i])
    f = np.flatnonzero((st >= M) & (np.arange(n) < STOP * FPS)); g = next((i for i in range(n) if st[i:int(STOP * FPS)].size and st[i:int(STOP * FPS)].min() >= M), None); rec.save(21, X=out.astype(np.float32), y0=P[:, 1], hits=hits, all=-1 if g is None else g / FPS); print("прилипли все на", None if g is None else round(g / FPS, 2), "обороты", None if g is None else round(w[g], 1), "прилипших по секундам", st[::60].tolist(), "ударов", len(hits), "в самом конце", st[int(STOP * FPS) - 2])


class Scene(Fast):
    NO = 21; ROWS = [[("SPIN IT FASTER.", WHITE)], [("WHEN DO ALL", WHITE)], [("THE BALLS", WHITE)], [("STICK?", RED)]]; LABEL = "TURNS PER MINUTE"; SIZE = 88; EVERY = 4; fmt = staticmethod(lambda v: f"{v / 10:.1f}")

    def setup(s): y = s.z["y0"]; q = np.argsort(np.argsort(-y)) / (M - 1); s.C = hue_rgb(.98 - .80 * q).astype(np.float32); s.all = float(s.z["all"]); s.last(s.all if s.all > 0 else SPIN, f"STUCK AT {int(s.z['cnt'][int(s.all * FPS)]) / 10:.0f}!")

    def draw(s, f, i, t):
        X, a = s.z["X"][i], float(s.z["spin"][i]); circle(f, CX, CY, R, 8.0, np.array(WHITE, float))
        for k in range(120):
            b = a + 2 * math.pi * k / 120; c, d = math.cos(b), math.sin(b)
            if k % 12: dot(f, CX + (R + 24) * c, CY + (R + 24) * d, 2.6, DIM)
        for k in range(NR):
            b = a + 2 * math.pi * k / NR; c, d = math.cos(b), math.sin(b); dot(f, CX + (R - 2) * c, CY + (R - 2) * d, RIB, (236, 240, 250)); dot(f, CX + (R + 24) * c, CY + (R + 24) * d, 6, YELLOW if k == 0 else (236, 240, 250))
        splat(f, CX + X[:, 0].astype(float), CY + X[:, 1].astype(float), np.full(M, RB), s.C)
        n = int(s.z["stuck"][i]); k = float(io((t - .2) / .3)); say(f, f"{n} OF {M}", 1896, 1000, 58, WHITE, k, "rb"); say(f, "STUCK", 1896, 1050, 38, GREY, k, "rb")
        if t > STOP: u = t - STOP; say(f, "BRAKE!", CX, CY - 150, max(8, int(150 * float(back(u / .16, 2.2)))), RED, 1 - float(io((u - .75) / .25)), stroke=7)


PAIRS = [(41, .5), (41, 5.0), (41, 9.5), (41, 14.0), (41, 17.8)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
