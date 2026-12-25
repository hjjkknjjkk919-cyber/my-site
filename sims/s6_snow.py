"""s2d06 №24 «Снежинка»: одна замёрзшая капля в тумане; вода, которая её коснулась, примерзает. Что вырастет? Откуда: tooba 9rIpGvxLe84, 12-я механика, 4:23–4:40 («Everything that touches it STICKS»).
С кадров снято: в пустом круге висит редкая белая пыль, от одной точки в середине растёт ветвистый радужный коралл, счётчик прилипших 1 → 1 886, рост останавливается, не дойдя до круга. Своё: не коралл, а снежинка — вода растекается по шестиугольной сетке и примерзает к краю (правило Рейтера), погода семь раз меняется, поэтому на лучах чередуются пластины и иголки; счётчик — замёрзшие капли сетки; конец — лучи дошли до круга.
python3 s6_snow.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, Fast, Rec, main, circle, disc, dot, mixp, cl, ease

SPEC = dict(tag="s6_snow", ref="tooba 9rIpGvxLe84, «Everything that touches it STICKS», 4:23–4:40")
C0 = (1235.0, 540.0); RI = 486.0; N = 225; PX = 2.36; TIP = 200.0; WF = 972; SKY = [(30, .00060), (60, .01121), (94, .00042), (118, .00800), (150, .00021), (176, .00736), (999, .00040)]      # до какого радиуса какая погода


@njit(cache=True)
def grow(R, a, b, G, U, stop, lim):
    """Рейтер: замёрзшие узлы и их соседи копят влагу, остальная влага растекается; узел с влагой ≥ 1 замёрз. → шаг, на котором замёрз каждый узел."""
    n = 2 * R + 1; s = np.full((n, n), b); u = np.zeros((n, n)); tf = np.full((n, n), 1 << 30); s[R, R] = 1.0; tf[R, R] = 0; D = ((0, 1), (1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1)); rec = np.zeros((n, n), np.bool_); rec[R, R] = True; tip = np.zeros(lim)
    for k in range(6): rec[R + D[k][0], R + D[k][1]] = True
    far = 0.0; ph = 0
    for t in range(1, lim):
        while far >= U[ph]: ph += 1
        g = G[ph]; m0 = min(R - 1, int(far) + 90)
        for i in range(n):
            for j in range(n): u[i, j] = 0.0 if rec[i, j] else s[i, j]
        for i in range(1, n - 1):
            for j in range(1, n - 1):
                q, r = j - R, i - R; z = max(abs(q), abs(r), abs(q + r))
                if z >= R - 1: s[i, j] = b; continue
                if z > m0: continue
                m = (u[i, j + 1] + u[i + 1, j] + u[i + 1, j - 1] + u[i, j - 1] + u[i - 1, j] + u[i - 1, j + 1]) / 6; s[i, j] = (s[i, j] + g if rec[i, j] else 0.0) + u[i, j] + a / 2 * (m - u[i, j])
        for i in range(1, n - 1):
            for j in range(1, n - 1):
                if s[i, j] >= 1 and tf[i, j] == 1 << 30:
                    tf[i, j] = t
                    for k in range(6): rec[i + D[k][0], j + D[k][1]] = True
                    far = max(far, math.hypot((j - R) + (i - R) / 2, (i - R) * .8660254))
        tip[t] = far
        if far >= stop: return tf, tip[:t + 1]
    return tf, tip


@njit(cache=True)
def field(T, R, w, a, end):
    """Шаг замерзания в каждом пикселе по трём ближайшим узлам; лучи повёрнуты вверх и вниз."""
    o = np.zeros((w, w), np.float32); c = w / 2; n = 2 * R + 1; cs, sn = math.cos(math.pi / 6), math.sin(math.pi / 6)
    for y in range(w):
        for x in range(w):
            dx, dy = (x + .5 - c) / a, (y + .5 - c) / a; X, Y = dx * cs - dy * sn, dx * sn + dy * cs; r = Y / .8660254 + R; q = X - (r - R) / 2 + R; i, j = int(math.floor(r)), int(math.floor(q)); o[y, x] = end + 26 * 60 + 26 * math.hypot(dx, dy)
            if i < 0 or j < 0 or i >= n - 1 or j >= n - 1: continue
            f, g = q - j, r - i; v = T[i, j] * (1 - f - g) + T[i, j + 1] * f + T[i + 1, j] * g if f + g <= 1 else T[i + 1, j + 1] * (f + g - 1) + T[i + 1, j] * (1 - f) + T[i, j + 1] * (1 - g); o[y, x] = min(o[y, x], v)
    return o


def soft(tf, end):
    """Там, где лёд не вырос, шаг продолжается наружу по расстоянию — край получается гладким."""
    from collections import deque
    n = len(tf); D = ((0, 1), (1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1)); no = tf >= 1 << 30; d = np.where(no, 1 << 20, 0); q = deque(zip(*np.where(~no)))
    while q:
        i, j = q.popleft()
        for a, b in D:
            x, y = i + a, j + b
            if 0 <= x < n and 0 <= y < n and d[x, y] > d[i, j] + 1: d[x, y] = d[i, j] + 1; q.append((x, y))
    T = np.where(no, end + 26.0 * d, tf); S = T * 2
    for a, b in D: S = S + np.roll(np.roll(T, a, 0), b, 1)
    return S / 8


@njit(cache=True)
def drift(P, W_, on, R, T, GX, GY, cell, s, h, v, cap, nc, t, seed):
    """Капли тумана блуждают и понемногу плывут к ближайшему льду (к тому, что уже вырос); коснулась края — примёрзла."""
    np.random.seed(seed); c = len(T) / 2
    for i in range(len(P)):
        if not on[i]: continue
        x, y = min(len(GX) - 1, int((P[i, 0] + c) / cell)), min(len(GX) - 1, int((P[i, 1] + c) / cell)); gx, gy = GX[y, x], GY[y, x]; q = math.hypot(gx, gy) + 1e-6; k = v * (.45 + 1.1 * math.exp(-q * cell / 90.0)) / q; W_[i, 0] += (-W_[i, 0] * 1.6) * h + np.random.normal() * 105 * math.sqrt(h); W_[i, 1] += (-W_[i, 1] * 1.6) * h + np.random.normal() * 105 * math.sqrt(h); P[i, 0] += (W_[i, 0] + gx * k) * h; P[i, 1] += (W_[i, 1] + gy * k) * h; d = math.hypot(P[i, 0], P[i, 1])
        if d > 478 - R[i]: P[i] *= (478 - R[i]) / d
        for k in range(8):
            a = k * math.pi / 4; X, Y = int(P[i, 0] + c + R[i] * math.cos(a)), int(P[i, 1] + c + R[i] * math.sin(a))
            if T[Y, X] <= s: on[i] = False; cap[nc, 0], cap[nc, 1], cap[nc, 2], cap[nc, 3] = t, P[i, 0], P[i, 1], R[i]; nc += 1; break
    return nc


def sim(end=20.0, tail=1.75, many=640, v=64.0):
    from scipy.ndimage import distance_transform_edt as edt, gaussian_filter1d
    G = np.array([q[1] for q in SKY]); U = np.array([float(q[0]) for q in SKY]); tf, tip = grow(N, 1.0, .27, G, U, TIP, 16000); L = len(tip) - 1; F = field(soft(tf, L), N, WF, PX, L); f = np.sort(tf[tf < 1 << 30]); cells = np.searchsorted(f, np.arange(L + 1), side="right"); print("шагов", L, "замёрзло", len(f))
    m = np.maximum.accumulate(gaussian_filter1d(.75 * tip / tip[-1] + .25 * np.sqrt(cells / cells[-1]), 70.0, mode="nearest")); m = (m - m[0]) / (m[-1] - m[0]); turn = [int(np.argmax(tip >= u)) for u in U[:-1]]; T = np.arange(0, end + tail, 1 / FPS); mt = [m[t] for t in turn]
    w = .85 + .30 * np.clip(T / end, 0, 1) + 2.6 * np.exp(-T / 1.3); tk = []                                                  # рост толчками: погода сменилась — лёд хрустнул и рванул
    for _ in range(4):
        w2 = w.copy()
        for t in tk: w2 += np.where(T >= t, 1.0 * np.exp(-np.maximum(T - t, 0) / .5), 0)
        w2[T >= end] = 0; c = np.r_[0, np.cumsum(w2)[:-1]]; c = m[1] + (1 - m[1]) * c / c.max(); tk = [float(T[np.argmax(c >= q)]) for q in mt]
    S = np.interp(c, m + np.arange(L + 1) * 1e-9, np.arange(L + 1)); Y4, X4 = np.mgrid[:WF // 4, :WF // 4]; F4 = F[2::4, 2::4]
    rg = np.random.default_rng(3); K = 9000; P, V = np.zeros((K, 2)), np.zeros((K, 2)); R = rg.uniform(2.3, 4.0, K); on = np.zeros(K, bool); born = np.zeros(K); cap = np.zeros((K, 4)); nc = 0; n = 0; free = F[::3, ::3]; rec = Rec(); A = []
    def put(t, s, edge):
        nonlocal n
        for _ in range(60):
            a, r = rg.uniform(0, 2 * math.pi), 470 * math.sqrt(rg.uniform(.80 if edge else .004, 1)); x, y = r * math.cos(a), r * math.sin(a)
            if F[int(y + WF / 2), int(x + WF / 2)] > s + 260: P[n] = x, y; V[n] = 0; on[n] = True; born[n] = t; n += 1; return
    for _ in range(int(many)): put(-9.0, 0, False)
    for i, t in enumerate(T):
        s = float(S[i]); left = 1 - np.count_nonzero(free <= s) / (free.size * .72); want = int(many * max(.16, left)) if t < end else 0
        for _ in range(min(9, max(0, want - int(on.sum())))): put(t, s, rg.random() < .7)
        k = np.where(on[:n])[0]; rec.shot(P[:n] + C0, R[:n], on[:n], cnt=int(np.searchsorted(f, s, side="right"))); A.append((t - born[k]).astype(np.float32)); 
        if i % 3 == 0: J = edt(F4 > max(s, 1.0), return_distances=False, return_indices=True); GX, GY = (J[1] - X4).astype(np.float32), (J[0] - Y4).astype(np.float32)
        nc = drift(P, V, on, R, F, GX, GY, 4.0, s, 1 / FPS, v if t < end else v * .3, cap, nc, t, i)
    print("погода меняется в", [round(q, 1) for q in tk], "капель примёрзло", nc, "в секунду", np.histogram(cap[:nc, 0], np.arange(0, end + 2, 2))[0] // 2, "луч растёт px/с", [round(float((tip[int(S[min(len(S) - 1, int((a + 2) * FPS))])] - tip[int(S[int(a * FPS)])]) * PX / 2)) for a in range(0, 20, 2)]); rec.save(24, F=F, S=S, cap=cap[:nc], tk=np.array(tk), age=np.concatenate(A), end=end, tip=tip[S.astype(int)] * PX)


@njit(cache=True)
def ice(dst, F, Q, LI, RG, TF, s, t, x0, y0, sw, wide, amp):
    """Лёд: край проходит точно там, где шаг замерзания равен s; свежая кромка белая; sw — место блика."""
    h, w = F.shape
    for y in range(h):
        for x in range(w):
            d = s - F[y, x]
            if d < -Q[y, x]: continue
            a = cl(d / Q[y, x] + .5)
            if a <= 0: continue
            v = cl(LI[y, x] + RG[y, x]); k = math.exp(-max(t - TF[y, x], 0.0) / .085) * .85; z = (x + y * .55 - sw) / wide; k = cl(k + amp * math.exp(-z * z) * (.35 + .65 * v))
            if v < .5: u = v * 2; r, g, b = 16 + 70 * u, 74 + 112 * u, 204 + 48 * u
            else: u = v * 2 - 1; r, g, b = 86 + 158 * u, 186 + 64 * u, 252 + 3 * u
            mixp(dst, y + y0, x + x0, r + (255 - r) * k, g + (255 - g) * k, b + (255 - b) * k, a)


class Scene(Fast):
    NO = 24; ROWS = [[("1 FROZEN DROP.", WHITE)], [("WATER STICKS", WHITE)], [("TO IT.", WHITE)], [("WHAT GROWS?", RED)]]; LABEL = "DROPS FROZEN"; SIZE = 88; EVERY = 4

    def setup(s):
        from scipy.ndimage import gaussian_filter
        F = s.z["F"]; s.F = F; gy, gx = np.gradient(F.astype(float)); s.Q = np.clip(np.hypot(gx, gy), 3.0, 400.0).astype(np.float32); g = gaussian_filter(F.astype(float), .8); gy, gx = np.gradient(g); m = np.hypot(gx, gy); h = 1 / np.maximum(m, 1.6); r = np.hypot(*np.mgrid[-WF / 2:WF / 2, -WF / 2:WF / 2]) / 470
        s.LI = (.50 + .47 * (-gx * h * .6 - gy * h * .8) + .05 * r).astype(np.float32); s.RG = (.055 * np.cos(F * 2 * math.pi / 150) * np.clip(1.4 - s.Q / 34, 0, 1)).astype(np.float32); s.TF = np.interp(F, s.z["S"], np.arange(s.n) / FPS).astype(np.float32); s.last(float(s.z["end"]) + .10, "SNOWFLAKE!")

    def draw(s, f, i, t):
        end = float(s.z["end"]); e = t - end; hit = math.exp(-max(0, e) / .18) if e >= 0 else 0; circle(f, C0[0], C0[1], RI, 8.0 + 5 * hit, np.array(WHITE, float), 1.0); p, r, _ = s.at(i); a = np.clip(s.z["age"][s.off[i]:s.off[i + 1]] / .4, 0, 1)
        if len(p): C = np.repeat(np.array([(92, 186, 255)], float), len(p), 0); disc(f, p[:, 0], p[:, 1], np.zeros(len(p)), r, C, a * .92); disc(f, p[:, 0] - r * .3, p[:, 1] - r * .3, np.zeros(len(p)), r * .38, C * 0 + 255, a * .8)
        ice(f, s.F, s.Q, s.LI, s.RG, s.TF, float(s.z["S"][i]) + 1.0, t, int(C0[0] - WF / 2), int(C0[1] - WF / 2), -260 + 2050 * float(np.clip((e - .06) / .95, 0, 1)), 74.0, .9 if e > 0 else 0.0); c = s.z["cap"]
        for k in np.where((c[:, 0] <= t) & (c[:, 0] > t - .20))[0]: u = (t - c[k, 0]) / .20; dot(f, c[k, 1] + C0[0], c[k, 2] + C0[1], c[k, 3] * (1.0 + 1.7 * u), (255, 255, 255), (1 - u) ** 1.3)
        if t < .9: u = max(0.0, 1 - t / .9); dot(f, C0[0], C0[1], 20 + 34 * (1 - u ** 2), (190, 232, 255), .9 * u, 14 + 34 * (1 - u ** 2)); dot(f, C0[0], C0[1], 13 * min(1.0, .4 + u), (150, 216, 255), min(1.0, u * 1.6))


PAIRS = [(264, .4), (267, 3.5), (270, 7.0), (273, 11.0), (276, 15.0), (279, 20.8)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 489.0)
