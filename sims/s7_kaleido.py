"""s2d07 «Калейдоскоп»: в узком клине между двумя зеркалами пересыпаются шары, а глаз видит двенадцать клиньев. Сколько шаров настоящих? В конце отражения гаснут одно за другим, остаётся один клин. Слова пользователя 28.12.2026: «сделай лучше и больше таких… не стыкуется с реальностью… новое и приятное»; чертёж №5 одобрен.
Своё: сыплется по-настоящему (вес, трение, отскок) только один клин 30°, труба медленно поворачивается, поэтому узор сам дышит: кольцо, звезда, розетка. Остальные 11 клиньев — честные отражения того же кадра.
python3 s7_kaleido.py sim [зерно] | sheet [сек…] | check | render"""
import math
import cv2
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, hue_rgb, line, splat, circle, ease

SPEC = dict(tag="s7_kaleido", idea="чертёж №5 пользователя (28.12.2026): калейдоскоп из шаров; настоящая игрушка с двумя зеркалами, в примерах ниши не встречался")
CX, CY, RI = 1317.0, 537.0, 486.0; TH = math.pi / 12; OV = 8.0; N0, N1 = 80, 160; ADD0, ADD1 = .6, 11.6; TURN = 13.6; OFF = 14.35; GAPS = np.r_[np.linspace(.27, .15, 5), np.linspace(.15, .30, 5)]; END = 19.1; SUB = 8; G = 1300.0; SIZES = np.array([6.5, 8.5, 11.5, 15.5]); SHARE = np.array([.32, .32, .23, .13]); PAL = np.array([.985, .055, .125, .385, .505, .595, .755, .895])
gone = OFF + np.r_[0, np.cumsum(GAPS)]                                         # когда гаснет каждое из 11 отражений


def angle(t):
    """Куда смотрит настоящий клин (0 — вниз): труба вертится, замирает клином вниз и потом чуть качается."""
    full = 2.5 * 2 * math.pi; u = min(1.0, t / TURN); a = full * (1 - (1 - u * (1 - .13 * u) / .87) if u < 1 else 1.0); k = max(0.0, t - TURN); return math.pi + a + .20 * math.sin(k * 2.9) * (1 - math.exp(-k * 2.2))


def place(t): a = math.pi / 2 + angle(t); return a                               # угол оси клина на экране


@njit(cache=True, fastmath=True)
def step(P, V, R, n, a0, a1, h, imp):
    """Подшаг: шары, два зеркала и дуга; клин повернулся с угла a0 на a1."""
    Q = P.copy(); mu = .28; da = a1 - a0; ca, sa = math.cos(da), math.sin(da)
    for i in range(n): V[i, 1] += G * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
    for q in range(5):
        for i in range(n):
            for j in range(i):
                dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; m = R[i] + R[j]; d2 = dx * dx + dy * dy
                if d2 >= m * m: continue
                d = math.sqrt(d2) + 1e-6; e = m - d; dx /= d; dy /= d; wi = R[j] ** 2 / (R[i] ** 2 + R[j] ** 2); P[i, 0] -= dx * e * wi; P[i, 1] -= dy * e * wi; P[j, 0] += dx * e * (1 - wi); P[j, 1] += dy * e * (1 - wi)
                b = -((P[j, 0] - Q[j, 0]) - (P[i, 0] - Q[i, 0])) * dy + ((P[j, 1] - Q[j, 1]) - (P[i, 1] - Q[i, 1])) * dx; b = max(-mu * e, min(mu * e, b)); P[i, 0] += -dy * b * wi; P[i, 1] += dx * b * wi; P[j, 0] -= -dy * b * (1 - wi); P[j, 1] -= dx * b * (1 - wi)
        for i in range(n):
            for w in range(3):
                x, y = P[i, 0], P[i, 1]
                if w == 2:
                    d = math.hypot(x, y); e = d + R[i] - RI
                    if e <= 0: continue
                    nx, ny = -x / d, -y / d
                else:
                    s = 1.0 if w else -1.0; b = a1 + s * TH; nx, ny = s * math.sin(b), -s * math.cos(b); e = R[i] - OV - (x * nx + y * ny)      # зеркало: заходить за него шар может на OV — его срежет отражение
                    if e <= 0: continue
                P[i, 0] += nx * e; P[i, 1] += ny * e; x, y = P[i, 0], P[i, 1]; hx, hy = x - (x * ca + y * sa), y - (-x * sa + y * ca); b = -(x - Q[i, 0] - hx) * ny + (y - Q[i, 1] - hy) * nx; b = max(-mu * e, min(mu * e, b)); P[i, 0] += ny * b; P[i, 1] -= nx * b
    for i in range(n):
        vx, vy = (P[i, 0] - Q[i, 0]) / h, (P[i, 1] - Q[i, 1]) / h; dv = math.hypot(vx - V[i, 0], vy - V[i, 1]); e = .38 if dv > 80 else 0.0; imp[i] = max(imp[i], dv); V[i, 0] = vx + (vx - V[i, 0]) * e * .4; V[i, 1] = vy + (vy - V[i, 1]) * e; q = math.hypot(V[i, 0], V[i, 1])
        if q > 1300: V[i, 0] *= 1300 / q; V[i, 1] *= 1300 / q


def sim(seed=2):
    g = np.random.default_rng(int(seed)); R = g.permutation(np.repeat(SIZES, np.round(SHARE * N1).astype(int) + np.array([N1 - np.round(SHARE * N1).astype(int).sum(), 0, 0, 0]))); C = g.integers(0, len(PAL), N1); P = np.zeros((N1, 2)); V = np.zeros((N1, 2)); F = int(END * FPS); h = 1 / (FPS * SUB); born = np.zeros(N1); born[N0:] = ADD0 + (ADD1 - ADD0) * np.linspace(0, 1, N1 - N0) ** .9; a = place(0); n = 0
    while n < N0:                                                                   # начало: шары уже в клине
        d, b = RI * math.sqrt(g.uniform(.05, 1)), a + g.uniform(-TH, TH); q = np.array((d * math.cos(b), d * math.sin(b)))
        if d + R[n] < RI and all((np.hypot(*(P[:n] - q).T) > R[:n] + R[n])): P[n] = q; n += 1
    for _ in range(int(1.2 * FPS * SUB)): step(P, V, R, n, a, a, h, np.zeros(N1))
    X = np.full((F, N1, 2), np.nan, np.float32); rec = Rec(); HIT = []; quiet = np.zeros(N1); slow = 0.0
    for f in range(F):
        t = f / FPS; imp = np.zeros(N1); a = place(t); ax = np.array((math.cos(a), math.sin(a)))
        while n < N1 and born[n] <= t: P[n] = ax * (R[n] / math.sin(TH) * .82) + g.normal(0, .4, 2); V[n] = ax * g.uniform(420, 620); imp[n] = 0; n += 1                                                  # новый шар вылетает из середины узора
        X[f, :n] = P[:n]
        for s in range(SUB): step(P, V, R, n, place(t + s * h), place(t + (s + 1) * h), h, imp)
        for i in np.flatnonzero((imp > 130) & (quiet <= f)): HIT.append((t, P[i, 0], P[i, 1], imp[i], R[i])); quiet[i] = f + 6
        k = int((gone <= t).sum()); rec.shot(cnt=n * (12 - k))
    A = np.array([place(f / FPS) for f in range(F)]); d = np.diff(X, axis=0); rec.save(35, X=X, rad=R, hue=PAL[C], ang=A, born=born, gone=gone, hit=np.array(HIT)); print("настоящих", N1, "видно", N1 * 12, "ударов", len(HIT), "самый быстрый шар за кадр", round(float(np.nanmax(np.hypot(d[..., 0], d[..., 1]))), 1), "клин в конце, градусов от низа", round(math.degrees(A[-1] - math.pi / 2) % 360, 1), "последнее отражение гаснет", round(float(gone[-1]), 2))


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); DX, DY = xx + .5 - CX, yy + .5 - CY; DD = np.hypot(DX, DY); AA = np.arctan2(DY, DX); Y0, Y1, X0, X1 = int(CY - RI), int(CY + RI) + 1, int(CX - RI), int(CX + RI) + 1; DD, AA = DD[Y0:Y1, X0:X1], AA[Y0:Y1, X0:X1]; Z = 2.0; TW, TH_ = int(RI * Z) + 8, int(RI * math.sin(TH) * Z) * 2 + 80


@njit(cache=True, fastmath=True)
def fold(D, A, a, mx, my, sec, zz, mid):
    """Для каждой точки экрана: какая точка настоящего клина в ней видна и номер отражения."""
    p = 2 * TH
    for j in range(D.shape[0]):
        for i in range(D.shape[1]):
            u = (A[j, i] - a) / p + .5; k = math.floor(u); v = (u - k - .5) * p; k = int(k % 12); v = -v if k % 2 else v; sec[j, i] = k; mx[j, i] = D[j, i] * math.cos(v) * zz - .5; my[j, i] = D[j, i] * math.sin(v) * zz + mid - .5


@njit(cache=True, fastmath=True)
def lay(f, g, D, A, a, sec, lit, y0, x0):
    for j in range(D.shape[0]):
        for i in range(D.shape[1]):
            c = min(1.0, max(0.0, RI - D[j, i] + .5))
            if c <= 0: continue
            q = lit[sec[j, i]]; u = (A[j, i] - a) / (2 * TH) + .5; e = abs(u - round(u)) * 2 * TH * D[j, i]; m = max(0.0, 1.6 - e) * .34
            for k in range(3): v = g[j, i, k]; f[y0 + j, x0 + i, k] = (min(255.0, v * q[0] + q[1]) * (1 - m) + 215 * m) * c


class Scene(Fast):
    NO = 35; ROWS = [[("INSIDE A", WHITE)], [("KALEIDOSCOPE.", WHITE)], [("HOW MANY BALLS", WHITE)], [("ARE ", WHITE), ("REAL?", RED)]]; LABEL = "BALLS YOU SEE"; SIZE = 74; EVERY = 1

    def setup(s): s.col = hue_rgb(s.z["hue"]).astype(np.float32); s.last(float(gone[-1]) + .12, f"ONLY {N1}!"); y = np.arange(TH_)[:, None] / Z - TH_ / Z / 2; x = np.arange(TW)[None] / Z; d = np.hypot(x, y); k = np.clip(d / RI, 0, 1)[..., None]; s.bg = (np.array((62, 26, 92), np.float32) * (1 - k) + np.array((16, 34, 78), np.float32) * k).astype(np.float32)

    def draw(s, f, i, t):
        a = float(s.z["ang"][i]); P = s.z["X"][i].astype(float); on = ~np.isnan(P[:, 0]); P = P[on]; R = s.z["rad"][on]; born = s.z["born"][on]; C = s.col[on]; c, q = math.cos(a), math.sin(a); u = P[:, 0] * c + P[:, 1] * q; v = -P[:, 0] * q + P[:, 1] * c; g = s.bg.copy(); mid = TH_ / 2
        grow = np.where(born > 0, np.clip((t - born) / .12, .25, 1), 1.0); splat(g, u * Z, v * Z + mid, R * Z * grow - .6, C)
        D = DD; mx = np.empty_like(D); my = np.empty_like(D); sec = np.empty(D.shape, np.int64); fold(D, AA, a, mx, my, sec, Z, mid); g = cv2.remap(g, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        lit = np.tile([1.0, 0.0], (12, 1)); order = [6, 5, 7, 4, 8, 3, 9, 2, 10, 1, 11]
        for k, z in zip(order, gone):
            if t >= z: e = (t - z) / .20; lit[k] = (max(0.0, 1 - e) * .86 + .0, 85 * max(0.0, 1 - e) ** 2 * (e > 0))
        lay(f, g, D, AA, a, sec, lit, Y0, X0); circle(f, CX, CY, RI + 5, 9.0, np.array([255.0, 255, 255])); np.minimum(f, 255, out=f)


PAIRS = [(0, 3.0), (0, 8.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
