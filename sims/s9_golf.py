"""s2d09 «Мини-гольф»: сколько ударов нужно, чтобы попасть с первого раза? 1, 10, 100, 1,000 и 10,000 мячей в случайные стороны, у каждого остаётся линия. Потом все линии гаснут, и видно ту единственную, что дошла до лунки.
Настоящее: угол падения равен углу отражения, трение тормозит, слишком быстрый мяч перелетает лунку. Своё: поле буквой S, шестиугольный отбойник, счёт всех ударов.
python3 s9_golf.py sim [зерно] | sheet | render"""
import math
import numpy as np
from numba import njit
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, W, WHITE, RED, Fast, Rec, Log, main, segs, hues, io, dot, rings, burst, shape, line, splat, shine, poly

SPEC = dict(tag="s9_golf", idea="слова пользователя 31.12 «линии»; мини-гольф, все траектории разом")
X0, X1, Y0, Y1 = 800.0, 1876.0, 60.0, 1020.0; R = 9.0; TEE = (872.0, 862.0); CUP = (1792.0, 214.0); RC = 21.0; V0, DEC, FASTEST = 2700.0, 330.0, 1250.0
WALLS = [(X0, 694, 1560, 694), (X0, 722, 1560, 722), (1560, 694, 1560, 722), (X1, 358, 1128, 358), (X1, 386, 1128, 386), (1128, 358, 1128, 386)]
def ngon(x, y, r, n, a=0.0): t = a + np.arange(n) * 2 * np.pi / n; return np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1)
SHAPES = [ngon(1330, 540, 58, 6), ngon(1716, 540, 50, 3, .3), ngon(980, 540, 46, 4, .4), ngon(1340, 872, 50, 5, .2), ngon(1330, 206, 46, 6, .5)]; COLS = [(255, 120, 60), (90, 200, 255), (255, 214, 70), (214, 110, 255), (255, 96, 140)]
SEG = np.array([(X0, Y0, X1, Y0), (X1, Y0, X1, Y1), (X1, Y1, X0, Y1), (X0, Y1, X0, Y0)] + WALLS + [(*p[i], *p[(i + 1) % len(p)]) for p in SHAPES for i in range(len(p))], float)
WAVE = [(1, .25), (10, 3.2), (100, 6.2), (1000, 9.2), (10000, 12.4)]; SHOW = 5.6; WIN = 17.9; SEC = 21.4


@njit(cache=True)
def play(A, SEG, sec, hz, sub):
    """Каждый мяч сам по себе: катится, тормозит, отражается; лунка глотает только медленного."""
    n = len(A); F = int(sec * hz); O = np.zeros((F, n, 2), np.float32); T = np.full(n, 1e9); B = np.zeros(n, np.int32); h = 1.0 / hz / sub; HT = np.zeros((60000, 3)); m = 0
    for b in range(n):
        x, y = TEE; vx, vy = V0 * math.cos(A[b]), V0 * math.sin(A[b]); live = True
        for f in range(F):
            O[f, b, 0] = x; O[f, b, 1] = y
            if not live: continue
            for s in range(sub):
                v = math.hypot(vx, vy)
                if v < 14: live = False; break
                k = max(0.0, 1 - DEC * h / v); vx *= k; vy *= k; x += vx * h; y += vy * h
                for q in range(len(SEG)):
                    ax, ay, bx, by = SEG[q]; dx, dy = bx - ax, by - ay; t = ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy); t = 0.0 if t < 0 else 1.0 if t > 1 else t; nx, ny = x - ax - t * dx, y - ay - t * dy; d = math.hypot(nx, ny)
                    if d < R and d > 1e-9:
                        nx /= d; ny /= d; vn = vx * nx + vy * ny; x += nx * (R - d); y += ny * (R - d)
                        if vn < 0:
                            vx -= 1.93 * vn * nx; vy -= 1.93 * vn * ny; B[b] += 1
                            if m < len(HT): HT[m, 0] = (f + s / sub) / hz; HT[m, 1] = x; HT[m, 2] = -vn; m += 1
                if math.hypot(x - CUP[0], y - CUP[1]) < RC - 3 and v < FASTEST: x, y = CUP; T[b] = (f + 1) / hz; live = False; break
    return O, T, B, HT[:m]


def sim(seed=3):
    q = np.random.default_rng(int(seed)); L = Log(); D = {}; cnt = np.zeros(int(SEC * FPS)); tot = won = 0; best = None
    for k, (n, t0) in enumerate(WAVE):
        hz = 240 if n <= 1000 else 120; A = q.uniform(-1.52, .95, n); O, T, B, HT = play(A, SEG, SHOW, hz, 2 if n <= 1000 else 4); w = T < SHOW; print(n, "ударов, попало", int(w.sum()), "отскоков в среднем", B.mean().round(1)); D[f"o{k}"] = O; D[f"t{k}"] = T; D[f"a{k}"] = A; L(t0, 0, TEE[0], 1, k)
        g = HT[q.random(len(HT)) < min(1, 900 / max(1, len(HT)))]; [L(t0 + t, 1, x, min(1, v / V0), k) for t, x, v in g]; [L(t0 + t, 2, CUP[0], 1, k) for t in T[w]]; cnt[int(t0 * FPS):] += n; tot += n; won += int(w.sum())
        if n == 10000:
            for b in np.flatnonzero(w): p = O[: int(T[b] * hz) + 1, b]; u = abs(B[b] - 7) + abs(T[b] - 2.6) * 2; best = (u, b, p) if best is None or u < best[0] else best
    p = best[2]; L(WIN, 3, TEE[0]); L(WIN + 2.1, 4, CUP[0]); print("всего", tot, "попало", won, "отскоков у победителя", int(best[0])); rec = Rec(); [rec.shot(cnt=max(1, c)) for c in cnt]; rec.save(5, won=won, tot=tot, path=p, ev=L.arr(), **D)


class Scene(Fast):
    NO = 5; ROWS = [[("MINI GOLF.", (255, 219, 71))], [("HOW MANY SHOTS", WHITE)], [("FOR ONE", WHITE)], [("HOLE IN ONE?", RED)]]; LABEL = "SHOTS"; SIZE = 78; EVERY = 2

    def setup(s):
        # у каждой волны свои цвета: иначе тысячи линий смешиваются в серое
        f = np.zeros((H, W, 3), np.float32)
        for k in range(12): f[int(Y0 + k * 80):int(Y0 + k * 80 + 80), int(X0):int(X1)] = (26, 96, 50) if k % 2 else (22, 84, 44)
        dot(f, *CUP, RC, (0, 0, 0)); dot(f, *CUP, RC + 3, WHITE, .9, RC); dot(f, *TEE, 17, (255, 255, 255), .28); s.base = f; s.acc = None; s.ai = -1; s.O = [s.z[f"o{k}"] for k in range(5)]; s.TT = [s.z[f"t{k}"] for k in range(5)]; s.C = [hues(lo + (hi - lo) * (s.z[f"a{k}"] + 1.52) / 2.47) for k, (lo, hi) in enumerate(((.02, .12), (.0, .86), (.0, .86), (.40, .62), (.70, 1.04)))]; s.hz = [240, 240, 240, 240, 120]; w = int(s.z["won"]); s.last(WIN + 2.15, f"1 IN {round(int(s.z['tot']) / w)}!"); s.win = s.z["path"].astype(float)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(s.win, axis=0).T))]; u = np.linspace(0, 1, 260); s.gold = np.stack([np.interp(1 - (1 - u) ** 1.35, d / d[-1], s.win[:, k]) for k in (0, 1)], 1)

    def grow(s, i):
        """Линии копятся; новая волна — прежние бледнеют."""
        if s.acc is None or i < s.ai: s.acc = s.base.copy(); s.ai = -1
        for j in range(s.ai + 1, i + 1):
            t = j / FPS
            for k, (n, t0) in enumerate(WAVE):
                if j == int(t0 * FPS) and k: s.acc += (s.base - s.acc) * .72
                a, b = int(round((t - t0 - 1 / FPS) * s.hz[k])), int(round((t - t0) * s.hz[k])); a, b = max(0, a), min(len(s.O[k]) - 1, b)
                for c in range(a, b): p, q = s.O[k][c], s.O[k][c + 1]; m = np.abs(p - q).sum(1) > .05; m.any() and segs(s.acc, np.hstack([p[m], q[m]]).astype(float), (5.0, 4.0, 2.4, 1.5, 1.0)[k], s.C[k][m], (.95, .9, .8, .42, .20)[k])
        s.ai = i

    def flow(s, f, u, n=10):
        """После победы по золотой дороге бегут огоньки, как бежал мяч: быстро у старта, медленно у лунки."""
        v = (u * .42 + np.arange(n) / n) % 1 * 259; j = v.astype(int); a = (v - j)[:, None]; q = s.gold[j] * (1 - a) + s.gold[np.minimum(j + 1, 259)] * a; splat(f, q[:, 0], q[:, 1], np.full(n, 9.5 * min(1.0, u * 5)), np.full((n, 3), 255, np.float32))

    def draw(s, f, i, t):
        s.grow(i); g = float(io((t - WIN + .25) / .4)); f += s.acc * (1 - g) + s.base * g
        for k, (n, t0) in enumerate(WAVE):
            if t0 <= t < t0 + SHOW and g < 1: j = min(len(s.O[k]) - 1, int((t - t0) * s.hz[k])); p = s.O[k][j].astype(float); m = s.TT[k] > t - t0; r = (12, 11, 9, 5, 3)[k]; splat(f, p[m, 0], p[m, 1], np.full(int(m.sum()), float(r)), np.minimum(255, s.C[k][m] * .35 + 165 * (1 - g)).astype(np.float32) if k < 4 else np.minimum(255, s.C[k][m] * .5 + 120).astype(np.float32))
        for a, b, c, d in ((X0 - 12, Y0 - 12, X1 + 12, Y0), (X0 - 12, Y1, X1 + 12, Y1 + 12), (X0 - 12, Y0, X0, Y1), (X1, Y0, X1 + 12, Y1), (X0, 694, 1560, 722), (1128, 358, X1, 386)): f[int(b):int(d), int(a):int(c)] = 245
        for p, c in zip(SHAPES, COLS): shape(f, p, c, tuple(v * .72 for v in c)); poly(f, p, 5, WHITE, 1, True)
        if t > WIN:
            m = int(np.clip((t - WIN) / 2.05, 0, 1) * 259); P = s.gold[: m + 1]; poly(f, P, 15, (255, 160, 20), .55); poly(f, P, 7, (255, 236, 130)); x, y = P[-1]; shine(f, x, y, 90.0, np.array([255., 200, 60]), .7); splat(f, np.array([x]), np.array([y]), np.array([14.0]), np.array([[255, 255, 255]], np.float32)); u = t - WIN - 2.1; rings(f, *CUP, u, 170, (255, 226, 110), .7, 9); burst(f, *CUP, u, 5, 46, 720, hues(np.linspace(0, .9, 12)), .9, 9); u > 0 and s.flow(f, u)
        for k in range(5):
            for v in s.TT[k][s.TT[k] < SHOW]: rings(f, *CUP, t - WAVE[k][1] - v, 62, (255, 226, 110), .3)
        x, y = CUP; line(f, [(x + 2, y - 4), (x + 2, y - 118)], 5, WHITE); a = np.linspace(0, 1, 16); wv = 6 * np.sin(5 * a - 7 * t) * a; shape(f, np.vstack([np.stack([x + 4 + 62 * a, y - 116 + 20 * a + wv], 1), np.stack([x + 4 + 62 * a[::-1], y - 76 - 20 * a[::-1] + wv[::-1]], 1)]), (255, 70, 60), (214, 30, 40))


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
