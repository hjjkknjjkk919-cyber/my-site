"""s2d06 №13 «Перемотка»: перемешанный барабан едет назад и сам складывается в картинку. Откуда: tooba 9rIpGvxLe84, 13-я механика, 4:40–5:06.
С кадров снято: круг, крест лопастей, шары-радуга мешаются 10 секунд, потом «REWINDING −12,3 с → 0,0» и снова ровные столбцы. Своё: показываем только перемотку, картинка неизвестна до последней секунды (глаз дракона), лопасти — три серпа, в конце все шары взлетают и встают каждый на своё место, а глаз оживает: зрачок сузился, глянул на надпись и обратно на зрителя.
Физика честная: барабан с тяжестью посчитан вперёд, показан с конца.
python3 s6_unmix.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, Fast, Rec, main, near, push, settle, circle, splat, shape, dot, ease, W, H

SPEC = dict(tag="s6_unmix", ref="tooba 9rIpGvxLe84, «Mix them up. Can they ever UNMIX?», 4:40–5:06")
C0 = np.array([1235.0, 540.0]); RI = 486.0; RB = 8.7; DUR = 36.0; OM = 1.45; NB, NS = 3, 9; TB = 6.5; SHOWN = 18.2; HOLD = 1.45


def blade(th):
    """Три серпа: точки каждого, от оси к стенке."""
    r = np.linspace(0, RI - 15, NS + 1); a = np.arange(NB)[:, None] * 2 * np.pi / NB + th - .80 * (r / RI) ** 1.4; return np.stack([r * np.cos(a), r * np.sin(a)], -1)


@njit(cache=True)
def run(P, V, R, on, st, n, t0, h, sub, it, TH, hits, nh):
    B0 = np.zeros((3, 10, 2))
    for q in range(sub):
        t = t0 + q * h; th = TH[0] + (TH[1] - TH[0]) * (q + 1) / sub; Q = P[:n].copy(); K = np.zeros(n, np.int64); N_ = np.zeros((n, 2)); W_ = np.ones(n)
        for b in range(3):
            for s in range(10): r = 471.0 * s / 9; a = b * 2 * math.pi / 3 + th - .80 * (r / 486.0) ** 1.4; B0[b, s, 0] = r * math.cos(a); B0[b, s, 1] = r * math.sin(a)
        for i in range(n): V[i, 1] += 1300.0 * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        I, J, rm = near(P, R, on, n, .25)
        for k in range(it):
            push(P, R, I, J, 2.6, W_)
            for i in range(n):
                r = R[i]; d = math.hypot(P[i, 0], P[i, 1])
                if d > 486.0 - r: x, y = P[i, 0] / d, P[i, 1] / d; P[i, 0] = x * (486.0 - r); P[i, 1] = y * (486.0 - r); N_[i, 0] = -x; N_[i, 1] = -y; K[i] = 1; d = 486.0 - r
                s0 = int(d / 471.0 * 9)
                for b in range(3):
                    for s in range(max(0, s0 - 1), min(9, s0 + 2)):
                        ax, ay, ux, uy = B0[b, s, 0], B0[b, s, 1], B0[b, s + 1, 0] - B0[b, s, 0], B0[b, s + 1, 1] - B0[b, s, 1]; u = max(0.0, min(1.0, ((P[i, 0] - ax) * ux + (P[i, 1] - ay) * uy) / (ux * ux + uy * uy))); dx, dy = P[i, 0] - ax - ux * u, P[i, 1] - ay - uy * u; e = math.hypot(dx, dy)
                        if 1e-6 < e < r + 6.5: P[i, 0] += dx / e * (r + 6.5 - e); P[i, 1] += dy / e * (r + 6.5 - e); N_[i, 0] = dx / e; N_[i, 1] = dy / e; K[i] = 2
        nh = settle(P, V, Q, K, N_, on, st, n, h, .9996, .22, 14.0, 700.0, 1400.0, hits, nh, t, 90.0)
    return nh


def picture():
    """Глаз дракона точками: сетка на весь круг, без места под серпы."""
    g = 21.6; X = np.array([(x * g + (y % 2) * g / 2, y * g * .866) for y in range(-27, 28) for x in range(-24, 25)]); X = X[np.hypot(*X.T) < RI - RB - 4]; b = blade(0.0); d = np.full(len(X), 1e9)
    for p in b:
        for a, c in zip(p, p[1:]): e = c - a; u = np.clip(((X - a) @ e) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(*(X - a - u[:, None] * e).T))
    X = X[d > RB + TB + 1]; x, y = X.T; r = np.hypot(x, y * 1.06); C = np.zeros((len(X), 3))
    iris = np.array([(255, 236, 92), (255, 170, 40), (255, 98, 30), (214, 40, 36)], float); u = np.clip((r - 60) / 235, 0, .999) * 3; k = u.astype(int); C[:] = iris[k] * (1 - (u - k))[:, None] + iris[k + 1] * (u - k)[:, None]
    lid = np.abs(y) > 332 - .00098 * x * x * 1.05; rim = (r > 300) & ~lid; C[rim] = (206, 240, 226); C[lid] = np.where((np.round(y[lid] / (g * .866)).astype(int) % 2 == 0)[:, None], (46, 196, 98), (26, 146, 84)); s = np.abs(x) < 40 * np.sqrt(np.clip(1 - (y / 262) ** 2, 0, 1)); C[s] = (56, 28, 88); C[np.hypot(x - 96, y + 118) < 46] = (255, 255, 255); return X, C


def look(X, C, e):
    """Глаз через e секунд после сборки: зрачок сузился, глянул влево, вернулся и стал шире. Края мягкие: шар перекрашивается плавно, а не щёлкает."""
    k = [0, .10, .26, .40, .53, .80, .93, .98, 1.20, 9]; w = float(np.interp(e, k, [40, 40, 17, 17, 17, 17, 17, 17, 50, 50])); dx = -92.0 * float(ease(np.clip((e - .38) / .15, 0, 1)) - ease(np.clip((e - .79) / .15, 0, 1))); m = float(ease(np.clip(e / .12, 0, 1)))
    if m <= 0: return C
    x, y = X[:, 0] - dx, X[:, 1]; r = np.hypot(x, y * 1.06); iris = np.array([(255, 236, 92), (255, 170, 40), (255, 98, 30), (214, 40, 36), (214, 40, 36)], float); u = np.clip((r - 60) / 235, 0, .999) * 3; k = u.astype(int); lid = np.abs(y) > 332 - .00098 * X[:, 0] ** 2 * 1.05
    f = lambda a, c, v: a + (np.asarray(c, float) - a) * np.clip(v, 0, 1)[:, None]; N = f(iris[k] * (1 - (u - k))[:, None] + iris[k + 1] * (u - k)[:, None], (206, 240, 226), (r - 300) / 12 + .5); N = f(N, (56, 28, 88), (w * np.sqrt(np.clip(1 - (y / 262) ** 2, 0, 1)) - np.abs(x)) / 10 + .5); N = f(N, (255, 255, 255), (46 - np.hypot(X[:, 0] - 96 - dx * .35, y + 118)) / 10 + .5); N[lid] = C[lid]; return C + (N - C) * m


def sim(seed=1, save=1):
    X, C = picture(); n = len(X); P = X.copy(); V = np.zeros((n, 2)); R = np.full(n, RB); on = np.ones(n, np.bool_); st = np.zeros(n, np.int64); hits = np.zeros((2000000, 6)); nh = 0; F = []; A = []; th = 0.0; N = int(DUR * FPS)
    for fi in range(N + 1):
        F.append(P.astype(np.float32).copy()); A.append(th); t = fi / FPS; w = OM * ease(min(1.0, max(0.0, (t - .35) / 1.2))); nh = run(P, V, R, on, st, n, t, 1 / FPS / 5, 5, 3, np.array([th, th + w / FPS]), hits, nh); th += w / FPS
    F = np.array(F); A = np.array(A); T = np.arange(int((SHOWN + HOLD) * FPS)) / FPS; v = lambda t: np.interp(t, [0, 6, SHOWN - 2.6, SHOWN - 1.2, SHOWN - .25, SHOWN], [2.6, 2.3, 1.35, .95, .60, .30]); q = np.cumsum(v(np.minimum(T, SHOWN))) / FPS; q *= DUR / q[int(SHOWN * FPS) - 1]; back = np.maximum(0, DUR - np.r_[0, q[:-1]]); back[int(SHOWN * FPS):] = 0      # какая секунда прошлого на экране
    rec = Rec(); k = back * FPS; a = np.minimum(k.astype(int), N - 1); u = (k - a)[:, None, None].astype(np.float32); G = F[a] * (1 - u) + F[a + 1] * u; An = np.interp(k, np.arange(N + 1), A)
    for i in range(len(T)): rec.shot(cnt=round(float(back[i]) * 10), th=An[i])
    print("шаров", n, "кадров", len(T), "скорость показа", round(float(DUR / SHOWN), 2)); m = hits[:nh]; m = m[m[:, 3] > 160]; rec.save(13, G=G.astype(np.float32), C=C, X=X, back=back, hits=m)


class Scene(Fast):
    NO = 13; ROWS = [[("ALL MIXED UP.", WHITE)], [("NOW REWIND.", RED)], [("WHAT WAS IT?", WHITE)]]; LABEL = "SECONDS BACK"; SIZE = 96; EVERY = 1; fmt = staticmethod(lambda v: f"{v / 10:.1f}")

    def setup(s): s.C = s.z["C"].astype(np.float32); s.r = np.full(len(s.C), RB); s.last(SHOWN + .12, "IT SEES YOU!")

    def draw(s, f, i, t):
        p = s.z["G"][i] + C0; q = (s.C if t <= SHOWN else look(s.z["X"], s.C, t - SHOWN)).astype(np.float32); splat(f, p[:, 0], p[:, 1], s.r, q * np.float32(.52)); splat(f, p[:, 0], p[:, 1], s.r - 1.5, q); splat(f, p[:, 0] - 2.6, p[:, 1] - 2.8, s.r * .24, q * np.float32(.45) + np.float32(140)); b = blade(float(s.z["th"][i])) + C0
        for q in b:
            d = np.gradient(q, axis=0); m = np.c_[-d[:, 1], d[:, 0]] / np.hypot(*d.T)[:, None]; w = np.linspace(TB + 2, TB - 2, len(q))[:, None]; shape(f, np.r_[q + m * w, (q - m * w)[::-1]], (236, 240, 250), (150, 158, 180)); dot(f, *q[-1], TB - 2, (196, 202, 218))
        dot(f, *C0, 26, (236, 240, 250)); dot(f, *C0, 12, (96, 104, 124)); circle(f, C0[0], C0[1], RI, 8.0, np.array(WHITE, float), 1.0)


PAIRS = [(284, .5), (289, 4.0), (293, 8.0), (297, 12.0), (301, 16.5), (304, 18.75)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 489.0)
