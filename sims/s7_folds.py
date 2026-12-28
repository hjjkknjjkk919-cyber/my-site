"""s2d07 «Треугольник складывается в квадрат»: четыре куска на трёх петлях (головоломка Дьюдени, 1907) — треугольник раскрывается цепочкой и замыкается в квадрат той же площади без единой щели. Сначала один, потом 4, 16, 64, 256 и 1,024 разом. Чертёж №7 из листа 28.12.2026, взят после слов «сразу делай ролик».
Своё: точные точки разреза и петель (площадь проверяется), большой треугольник режется на 4 таких же, каждый складывается сам.
python3 s7_folds.py sim | sheet [сек…] | check | render"""
import math
import numpy as np
from numba import njit
from scipy.optimize import linear_sum_assignment
from s7_kit import *            # noqa: F401,F403
from s7_kit import FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, hue_rgb, line, splat, dot, ease

SPEC = dict(tag="s7_folds", idea="чертёж №7 из листа 28.12.2026: шарнирная головоломка Дьюдени (1907), в примерах ниши не встречалась")
CX, CY = 1330.0, 537.0; Q3 = math.sqrt(3); XJ = 1.5 - math.sqrt(Q3 - .75); A_, B_, C_, D_, E_ = map(np.array, ((0.0, 0), (1.0, Q3), (2.0, 0), (.5, Q3 / 2), (1.5, Q3 / 2))); J_, K_ = np.array((XJ, 0.0)), np.array((XJ + 1, 0.0)); foot = lambda p: E_ + (J_ - E_) * np.dot(p - E_, J_ - E_) / np.dot(J_ - E_, J_ - E_); L_, M_ = foot(D_), foot(K_); e_ = J_ - E_; SPIN = (-math.atan2(e_[1], e_[0]) + math.pi / 4) % (math.pi / 2) - math.pi / 4
BASE = np.array([(D_, B_, E_, L_), (A_, D_, L_, J_), (K_, C_, E_, M_), (J_, K_, M_, M_)]); HINGE = np.array((D_, E_, K_)); SMALL = np.array([400.0, 262, 150, 82, 43, 22]); NS = 4 ** np.arange(6); FOLD = np.array([2.05, 1.30, 1.25, 1.30, 1.40, 1.90]); HOLD = np.array([.50, .42, .42, .42, .45, 2.25]); BACK = np.array([.85, .75, .75, .78, .82, 0.0]); BEG = .30 + np.r_[0, np.cumsum(FOLD + HOLD + BACK)[:-1]]; END = float(.30 + (FOLD + HOLD + BACK).sum()); SHADE = np.array([1.0, .78, .60, .90]); HUES = np.array([.02, .13, .52, .80])


@njit(cache=True, fastmath=True)
def fold(U, X, Y, S, K, V, Hn):
    """Вершины четырёх кусков каждой фигуры: раскрытие U (0 — треугольник, 1 — квадрат), центр, поворот, размер."""
    for i in range(len(U)):
        a = math.pi * U[i]; ca, sa = math.cos(a), math.sin(a); P = np.empty((4, 4, 2)); q = np.empty((3, 2))
        for p in range(4):
            for v in range(4):
                x, y = BASE[p, v, 0], BASE[p, v, 1]
                if p == 1: dx, dy = x - D_[0], y - D_[1]; x, y = D_[0] + dx * ca + dy * sa, D_[1] - dx * sa + dy * ca
                if p == 3: dx, dy = x - K_[0], y - K_[1]; x, y = K_[0] + dx * ca - dy * sa, K_[1] + dx * sa + dy * ca
                if p >= 2: dx, dy = x - E_[0], y - E_[1]; x, y = E_[0] + dx * ca - dy * sa, E_[1] + dx * sa + dy * ca
                P[p, v, 0], P[p, v, 1] = x, y
        for h in range(3): q[h] = HINGE[h]
        dx, dy = K_[0] - E_[0], K_[1] - E_[1]; q[2, 0], q[2, 1] = E_[0] + dx * ca - dy * sa, E_[1] + dx * sa + dy * ca; m = 0.0; gx = 0.0; gy = 0.0
        for p in range(4):
            am = 0.0; ax = 0.0; ay = 0.0
            for v in range(4): w = (v + 1) % 4; c = P[p, v, 0] * P[p, w, 1] - P[p, w, 0] * P[p, v, 1]; am += c / 2; ax += (P[p, v, 0] + P[p, w, 0]) * c / 6; ay += (P[p, v, 1] + P[p, w, 1]) * c / 6
            sg = 1.0 if am > 0 else -1.0; m += am * sg; gx += ax * sg; gy += ay * sg
        gx /= m; gy /= m; c, s = math.cos(S[i]), math.sin(S[i])
        for p in range(4):
            for v in range(4): x, y = P[p, v, 0] - gx, P[p, v, 1] - gy; V[i, p, v, 0] = X[i] + (x * c - y * s) * K[i]; V[i, p, v, 1] = Y[i] - (x * s + y * c) * K[i]
        for h in range(3): x, y = q[h, 0] - gx, q[h, 1] - gy; Hn[i, h, 0] = X[i] + (x * c - y * s) * K[i]; Hn[i, h, 1] = Y[i] - (x * s + y * c) * K[i]


@njit(cache=True, fastmath=True)
def tiles(f, V, C, inset, gl):
    """Выпуклые куски со сглаженным краем; inset — тонкая щель тени по краю, gl — светится шов."""
    H_, W_ = f.shape[:2]
    for i in range(len(V)):
        for p in range(4):
            q = V[i, p]; ar = 0.0
            for v in range(4): w = (v + 1) % 4; ar += q[v, 0] * q[w, 1] - q[w, 0] * q[v, 1]
            sg = 1.0 if ar > 0 else -1.0; x0, x1 = max(0, int(q[:, 0].min()) - 1), min(W_, int(q[:, 0].max()) + 2); y0, y1 = max(0, int(q[:, 1].min()) - 1), min(H_, int(q[:, 1].max()) + 2)
            for y in range(y0, y1):
                for x in range(x0, x1):
                    d = 1e9
                    for v in range(4):
                        w = (v + 1) % 4; ex, ey = q[w, 0] - q[v, 0], q[w, 1] - q[v, 1]; l = math.hypot(ex, ey)
                        if l < 1e-6: continue
                        d = min(d, sg * (ex * (y + .5 - q[v, 1]) - ey * (x + .5 - q[v, 0])) / l)
                    c = min(1.0, max(0.0, d - inset + .5))
                    if c <= 0: continue
                    g = gl[i] * max(0.0, 1 - d / 7.0)
                    for k in range(3): z = C[i, p, k]; z = z + (255 - z) * g; f[y, x, k] += (z - f[y, x, k]) * c


def layout(k):
    """Места 4^k фигур: в большом треугольнике (центр, перевёрнут ли) и в квадрате; пары подобраны так, чтобы лететь поближе."""
    m = 2 ** k; S = SMALL[k]; s = S * 2 / 3 ** .25; h = s * Q3 / 2; T = []; y0 = CY - m * h / 2
    for r in range(m): T += [(CX + (j - r / 2) * s, y0 + r * h + 2 * h / 3, 0.0) for j in range(r + 1)] + [(CX + (j + .5 - r / 2) * s, y0 + r * h + h / 3, 1.0) for j in range(r)]
    T = np.array(T); g = (np.arange(m) - (m - 1) / 2) * S; Q = np.array([(CX + x, CY + y) for y in g for x in g]); d = ((T[:, None, :2] - Q[None]) ** 2).sum(-1); i, j = linear_sum_assignment(d); return T[i], Q[j]


def state(t):
    """Шаг, раскрытие и место каждой фигуры в миг t."""
    k = max(0, int(np.searchsorted(BEG, t, "right")) - 1); T, Q = LAY[k]; u = t - BEG[k]; n = NS[k]; far = np.hypot(*(Q - (CX, CY)).T); far = far / max(1.0, far.max()); sp = 0.0 if k == 0 else .34; S = np.full(n, SMALL[k])
    if u < FOLD[k] + HOLD[k]: v = np.clip((u / FOLD[k] - far * sp) / (1 - sp), 0, 1); e = v * v * (3 - 2 * v); glow = np.clip(1 - (u - FOLD[k] * (far * sp + 1 - sp)) / .30, 0, 1) * (v >= 1)
    else: v = np.clip(((u - FOLD[k] - HOLD[k]) / BACK[k] - (1 - far) * .25) / .75, 0, 1); e = 1 - v * v * (3 - 2 * v); glow = np.zeros(n); z = min(1.0, (u - FOLD[k] - HOLD[k]) / BACK[k]); S = np.full(n, SMALL[k] + (2 * SMALL[k + 1] - SMALL[k]) * z * z * (3 - 2 * z))
    m = S / SMALL[k]; P = T[:, :2] + (Q - T[:, :2]) * e[:, None]; P = (P - (CX, CY)) * m[:, None] + (CX, CY); return k, e, P, T[:, 2] * math.pi + SPIN * e, S / 3 ** .25, glow, u


LAY = [layout(k) for k in range(6)]


def sim(seed=1):
    F = int(END * FPS); rec = Rec(); [rec.shot(cnt=int(NS[state(f / FPS)[0]])) for f in range(F)]; n = 1; V = np.empty((1, 4, 4, 2)); Hn = np.empty((1, 3, 2)); fold(np.ones(1), np.zeros(1), np.zeros(1), np.full(1, SPIN), np.full(1, 100 / 3 ** .25), V, Hn); q = V.reshape(-1, 2); print("квадрат 100: размах", np.round(np.ptp(q, 0), 4)); CL = []
    for k in range(6): far = np.hypot(*(LAY[k][1] - (CX, CY)).T); far = far / max(1.0, far.max()); sp = 0.0 if k == 0 else .34; CL += [(BEG[k] + FOLD[k] * (a * sp + 1 - sp), x, y, k) for a, (x, y) in zip(far, LAY[k][1])]
    rec.save(37, beg=BEG, fold=BEG + FOLD, back=BEG + FOLD + HOLD, close=np.array(CL)); print("шагов", 6, "длина", round(END, 2), "полный квадрат", round(float(BEG[-1] + FOLD[-1]), 2))


class Scene(Fast):
    NO = 37; ROWS = [[("A TRIANGLE", WHITE)], [("FOLDS INTO", WHITE)], [("A SQUARE.", WHITE)], [("CAN ", WHITE), ("1,024", RED), (" DO IT?", WHITE)]]; LABEL = "TRIANGLES"; SIZE = 74; EVERY = 1

    def setup(s):
        s.last(BEG[-1] + FOLD[-1] + .05, "NOT ONE GAP!"); y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((x - CX) / 640, (y - CY) / 600); s.bg = (np.array((20, 40, 72), np.float32) * np.clip(1.25 - d, 0, 1)[..., None] ** 1.3); s.C = []
        for k in range(6):
            T, Q = LAY[k]; h = ((Q[:, 0] - CX) / 760 + (Q[:, 1] - CY) / 1500 + .5) * .92; b = hue_rgb(((HUES[None] + (0, .16, .42, 0, 0, 0)[k] * (h[:, None] - .46)) % 1).ravel()).reshape(-1, 4, 3) if k < 3 else hue_rgb(h % 1)[:, None] * SHADE[:, None]; s.C.append((b * (.95 if k < 3 else 1) + 10).clip(0, 255).astype(np.float64))

    def draw(s, f, i, t):
        f[:] = s.bg; k, e, P, sp, K, gl, u = state(t); n = len(e); V = np.empty((n, 4, 4, 2)); Hn = np.empty((n, 3, 2)); fold(e, P[:, 0], P[:, 1], sp, K, V, Hn); a, b = V[..., 0].min(), V[..., 0].max(); dx = max(0.0, 778 - a) - max(0.0, b - 1902); V[..., 0] += dx; Hn[..., 0] += dx; C = s.C[k]
        if k and u < .22: gl = np.maximum(gl, .8 * (1 - u / .22))        # разрез: швы вспыхивают
        o = np.argsort(e, kind="stable"); tiles(f, V[o], C[o], min(1.0, SMALL[k] * .013), gl[o] * .75)
        if n <= 64: r = (9.0, 7.0, 4.6, 3.0)[k]; q = Hn.reshape(-1, 2); splat(f, q[:, 0], q[:, 1], np.full(len(q), r), np.full((len(q), 3), 250, np.float32))
        if k == 5 and u > FOLD[5]: z = (u - FOLD[5]) / 1.25; x = CX - 520 + 1040 * (z % 1); g = np.exp(-((np.arange(W) + .5 - x) / 46) ** 2).astype(np.float32)[None, :, None] * 70; m = SMALL[5] * 16; y0, y1, x0, x1 = int(CY - m), int(CY + m), int(CX + dx - m), int(CX + dx + m); f[y0:y1, x0:x1] += g[:, x0:x1]
        np.minimum(f, 255, out=f)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
