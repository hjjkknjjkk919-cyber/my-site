"""s2d06 №10 «Кольцо»: каждый гол — ещё два мяча; дорастёт ли гора до кольца. Откуда: «Satisfying Animations» CmA0fLeOTGQ, 10-я механика, 4:25–5:04.
С кадров снято: прямоугольный зал, пушка слева наверху, щит с кольцом справа, мяч летит дугой в кольцо и падает вниз, гора растёт снизу, 9 → 119 → 163 → 257 → 325 голов, конец — гора у кольца. Своё: рисунок мяча, пушки, щита и сетки, десятая часть бросков бьётся о дужку, последний мяч застревает в кольце.
python3 s6_hoop.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, Fast, Rec, main, near, push, settle, shape, dot, ease, cl, mixp, plate, lay, box

SPEC = dict(tag="s6_hoop", ref="Satisfying Animations CmA0fLeOTGQ, баскетбол, 4:25–5:04")
X0, X1, Y1 = 768.0, 1702.0, 1016.0; RB = 25.0; HX, HY, HW = 1512.0, 372.0, 52.0; BX = 1590.0; GX, GY = 838.0, 420.0; G = 1500.0; N = 700; NET = 84.0


@njit(cache=True)
def run(P, V, R, on, z, n, st, t0, h, sub, it, hits, nh, seen):
    """z: 2 — летит к кольцу, 1 — в сетке, 0 — в толпе. Дужки, щит, стены и пол — настоящие препятствия."""
    for q in range(sub):
        t = t0 + q * h; Q = P[:n].copy(); K = np.zeros(n, np.int64); N_ = np.zeros((n, 2)); W_ = np.ones(n); low = np.zeros(n, np.bool_)
        for i in range(n):
            V[i, 1] += 1500.0 * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h; low[i] = on[i] and z[i] == 0
        I, J, rm = near(P, R, low, n, .25)
        for k in range(it):
            push(P, R, I, J, 3.5, W_)
            for i in range(n):
                r = R[i]
                if P[i, 0] < 768.0 + r: P[i, 0] = 768.0 + r; N_[i, 0] = 1; N_[i, 1] = 0; K[i] = 1
                if P[i, 0] > 1702.0 - r: P[i, 0] = 1702.0 - r; N_[i, 0] = -1; N_[i, 1] = 0; K[i] = 1
                if P[i, 1] > 1016.0 - r: P[i, 1] = 1016.0 - r; N_[i, 0] = 0; N_[i, 1] = -1; K[i] = 1
                for s in (-1.0, 1.0):                                              # две дужки кольца
                    dx, dy = P[i, 0] - (1512.0 + s * 52.0), P[i, 1] - 372.0; d = math.hypot(dx, dy)
                    if d < r + 5: P[i, 0] += dx / d * (r + 5 - d); P[i, 1] += dy / d * (r + 5 - d); N_[i, 0] = dx / d; N_[i, 1] = dy / d; K[i] = 2
                dy = min(410.0, max(236.0, P[i, 1])); dx = P[i, 0] - 1590.0; d = math.hypot(dx, P[i, 1] - dy)
                if d < r + 6 and d > 1e-6: P[i, 0] += dx / d * (r + 6 - d); P[i, 1] += (P[i, 1] - dy) / d * (r + 6 - d); N_[i, 0] = dx / d; N_[i, 1] = (P[i, 1] - dy) / d; K[i] = 3
        nh = settle(P, V, Q, K, N_, on, st, n, h, 1.0, .52, 14.0, 160.0, 1500.0, hits, nh, t, 70.0)
        for i in range(n):
            if z[i] == 0: V[i, 0] *= .9988; V[i, 1] *= .9994
            if z[i] == 2 and Q[i, 1] < 372.0 <= P[i, 1]:
                if abs(P[i, 0] - 1512.0) < 52.0: z[i] = 1; seen[i] = t; V[i, 0] *= .25
                else: z[i] = 0
            if z[i] == 1: V[i, 0] -= V[i, 0] * 9 * h + (P[i, 0] - 1512.0) * 60 * h; V[i, 1] = min(V[i, 1], 620.0)
            if z[i] == 1 and P[i, 1] > 372.0 + 84.0 + 14: z[i] = 0
            if z[i] == 2 and P[i, 1] > 640: z[i] = 0
    return nh


def sim(seed=4, save=1):
    rg = np.random.default_rng(int(seed)); P, V = np.zeros((N, 2)), np.zeros((N, 2)); R = np.full(N, RB); on = np.zeros(N, np.bool_); z = np.zeros(N, np.int64); st = np.zeros(N, np.int64); hits = np.zeros((400000, 6)); nh = 0; seen = np.full(N, -1.0); A = np.zeros(N); rec = Rec(); look = []; n = 0; due = 1; nxt = -9.0; shots = []; end = 0.0; stop = False; calm = 0
    def shoot(t, first=False):
        nonlocal n
        T = rg.uniform(.94, 1.10) if not first else .98; miss = (not first) and n > 12 and rg.random() < .10; dx = rg.uniform(-5, 5) if not miss else rg.choice([-1, 1]) * rg.uniform(36, 50); v = np.array([(HX + dx - GX) / T, (HY - GY - .5 * G * T * T) / T]); P[n] = GX, GY; V[n] = v; on[n] = True; z[n] = 2; shots.append((t, math.atan2(v[1], v[0]))); n += 1
        if first: u = .66; P[0] = P[0] + v * u + (0, .5 * G * u * u); V[0] = v + (0, G * u)
    shoot(-.66, True); due = 0; sc = 0
    for fi in range(int(32 * FPS)):
        t = fi / FPS; g = int((seen[:n] >= 0).sum())
        if g > sc: due += 2 * (g - sc); sc = g
        rec.shot(P[:n], R[:n], on[:n], cnt=sc, aim=shots[-1][1], shot=t - shots[-1][0], net=t - (seen[:n].max() if sc else -9)); look.append(np.c_[A[:n], z[:n]].astype(np.float32)); gap = np.interp(sc, [0, 6, 30, 90], [.16, .12, .070, .046])
        if due and t >= nxt and n < N and not stop: shoot(t); due -= 1; nxt = t + gap
        nh = run(P, V, R, on, z, n, st, t, 1 / FPS / 6, 6, 4, hits, nh, seen); A[:n] += V[:n, 0] / RB / FPS
        b = (z[:n] == 0) & (np.abs(P[:n, 0] - HX) < 70) & (np.hypot(*V[:n].T) < 95) & (P[:n, 1] < HY + NET + 8); calm = calm + 1 if b.any() else 0
        if not stop and calm > 20: stop = True; end = t                       # гора упёрлась в сетку: пушка замолкает
        if stop and t > end + 1.25: break
    print("голов", sc, "бросков", n, "гора у кольца на", round(end, 2), "кадров", len(rec.rows), "голы 1,2,4,8,16,32,64,128 на", [round(float(np.argmax(np.array([q['cnt'] for q in rec.rows]) >= k)) / FPS, 1) for k in (1, 2, 4, 8, 16, 32, 64, 128)])
    if save: rec.save(10, look=np.concatenate(look), hits=hits[:nh], shots=np.array(shots), seen=np.sort(seen[seen >= 0]), end=end)


@njit(cache=True)
def bballs(dst, X, Y, R, A):
    """Баскетбольные мячи: оранжевая кожа, четыре чёрных шва, свет сверху слева."""
    for i in range(len(X)):
        r = R[i]; c, s = math.cos(A[i]), math.sin(A[i])
        for y in range(max(0, int(Y[i] - r - 1)), min(dst.shape[0], int(Y[i] + r + 2))):
            for x in range(max(0, int(X[i] - r - 1)), min(dst.shape[1], int(X[i] + r + 2))):
                dx, dy = (x + .5 - X[i]) / r, (y + .5 - Y[i]) / r; d = math.hypot(dx, dy); a = cl((1 - d) * r + .5)
                if a <= 0: continue
                u, v = dx * c + dy * s, -dx * s + dy * c; m = min(abs(u), abs(v), abs(math.hypot(u - 1.32, v) - .92), abs(math.hypot(u + 1.32, v) - .92)) * r; k = cl(1.9 - m); l = 1.24 - .40 * math.hypot(dx + .30, dy + .36) - .30 * cl((d - .80) / .20); h = .55 * cl(1 - math.hypot(dx + .34, dy + .40) / .30)
                q = (250 * l, 134 * l, 46 * l); e = cl((d - .90) * r / 1.6) * .6; k = max(k, e); mixp(dst, y, x, min(255.0, q[0] + (255 - q[0]) * h) * (1 - k) + 26 * k, min(255.0, q[1] + (255 - q[1]) * h) * (1 - k) + 14 * k, min(255.0, q[2] + (255 - q[2]) * h) * (1 - k) + 10 * k, a)


def seg(f, a, b, w, col, al=1.0): a, b = np.array(a, float), np.array(b, float); d = b - a; n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9) * w / 2; shape(f, [a + n, b + n, b - n, a - n], col, a=al)


class Scene(Fast):
    NO = 10; ROWS = [[("1 BASKET", RED)], [("= 2 MORE BALLS.", WHITE)], [("WILL THE PILE", WHITE)], [("REACH THE HOOP?", WHITE)]]; LABEL = "BASKETS"; SIZE = 86; EVERY = 3

    def setup(s):
        def hall(d, p, k):
            d.line(p([(X0 - 4, 40), (X0 - 4, Y1 + 5), (X1 + 4, Y1 + 5), (X1 + 4, 40)]), fill=(255, 255, 255, 255), width=8 * k, joint="curve"); d.rectangle([*p([(X0 - 8, Y1 + 1)])[0], *p([(X1 + 8, Y1 + 15)])[0]], fill=(222, 168, 104, 255))
        def board(d, p, k):
            d.rounded_rectangle([*p([(BX - 6, 232)])[0], *p([(BX + 8, 414)])[0]], 5 * k, fill=(255, 255, 255, 255)); d.line(p([(BX + 8, 330), (X1, 330)]), fill=(150, 156, 170, 255), width=9 * k); d.line(p([(BX + 8, 380), (X1, 352)]), fill=(110, 116, 130, 255), width=6 * k); d.rectangle([*p([(BX - 8, 312)])[0], *p([(BX - 4, 368)])[0]], fill=(*RED, 255)); d.line(p([(HX + HW, HY), (BX - 6, HY)]), fill=(*RED, 255), width=8 * k)
        s.hall, s.board = plate(hall), plate(board)

    def net(s, f, e, front):
        """Сетка: провал мяча тянет её вниз и раскачивает."""
        k = math.exp(-e / .16) if e < 3 else 0.0; L = NET * (1 + .20 * k * math.cos(e * 26)); w = 26 + 7 * k; q = lambda u, v: (HX + (HW * (1 - v) + w * v) * u + 5 * k * math.sin(e * 22) * v, HY + L * v); m = 6
        for j in range(m): a = -1 + 2 * j / m; b = a + 2 / m; [seg(f, q(a if (r + front) % 2 else b, r / 4), q(b if (r + front) % 2 else a, (r + 1) / 4), 2.6, (245, 247, 255) if front else (150, 156, 172), .95) for r in range(4)]

    def draw(s, f, i, t):
        z = s.z; lay(f, s.hall); a = float(z["aim"][i]); e = float(z["shot"][i]); b = 15 * math.exp(-e / .05) if e >= 0 else 0; d = np.array([math.cos(a), math.sin(a)]); n = np.array([-d[1], d[0]]); o = np.array([GX - 26, GY + 26]) - d * b
        seg(f, (X0, GY + 34), (GX - 22, GY + 30), 20, (120, 126, 142)); lay(f, s.board); s.net(f, float(z["net"][i]), 0); p, r, _ = s.at(i); q = z["look"][s.off[i]:s.off[i + 1]]; bballs(f, p[:, 0], p[:, 1], r, q[:, 0].astype(float)); s.net(f, float(z["net"][i]), 1); [dot(f, HX + u * HW, HY, 6.0, RED) for u in (-1, 1)]; seg(f, (HX - HW, HY), (HX + HW, HY), 8, RED)
        shape(f, [o + n * 30 - d * 34, o + n * 27 + d * 62, o - n * 27 + d * 62, o - n * 30 - d * 34], (214, 220, 234), (108, 114, 132)); shape(f, [o + n * 33 + d * 44, o + n * 33 + d * 60, o - n * 33 + d * 60, o - n * 33 + d * 44], RED); dot(f, *(o - d * 24), 30, (88, 94, 112)); dot(f, *(o - d * 24), 11, (190, 196, 212))
        if 0 <= e < .10: [dot(f, *(o + d * (70 + 230 * e) + n * 26 * u), 11 * (1 - e / .10), WHITE, .7) for u in (-1, 0, 1)]


PAIRS = [(267, .5), (275, 5.0), (282, 8.5), (288, 12.0), (295, 15.0), (300, 18.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 507.0)
