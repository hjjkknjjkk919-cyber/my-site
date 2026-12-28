"""s2d07 «Звук рисует песком»: песок на железной пластине, звук всё выше — и песок сам сползает туда, где пластина не дрожит (фигуры Хладни, настоящий опыт из физики). Слова пользователя 28.12.2026: «сделай лучше и больше таких… не стыкуется с реальностью… новое и приятное»; чертёж №4 одобрен.
Своё: форма дрожания квадратной пластины cos·cos ± cos·cos, частота растёт как n² + m²; песчинки прыгают тем дальше, чем сильнее дрожит место под ними, и каждый прыжок уносит их к тихой линии. Между двумя нотами линии перетекают одна в другую. Число на экране — та самая высота, которую слышно.
python3 s7_plate.py sim [зерно] | sheet [сек…] | check | render"""
import math
import cv2
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, hue_rgb, line, splat, ease

SPEC = dict(tag="s7_plate", idea="чертёж №4 пользователя (28.12.2026): песок на звучащей пластине; школьный опыт Хладни, в примерах ниши не встречался")
MODE = np.array([(1, 3, 1), (2, 4, 1), (3, 5, 1), (2, 6, -1), (3, 7, -1), (2, 8, -1), (5, 7, 1), (3, 9, -1), (5, 9, 1), (5, 11, 1)], float); K = len(MODE); HZ = 14.0 * (MODE[:, 0] ** 2 + MODE[:, 1] ** 2)
X0, Y0, A = 860.0, 60.0, 960.0; GR = 24000; r_ = 2.0; START, STEP, GLIDE = .10, 1.86, .46; END = START + K * STEP + .55; HUE = np.array([(.58, .92), (.47, .03), (.75, .36), (.55, .10), (.86, .44), (.62, .16), (.33, .80), (.02, .52), (.70, .97), (.50, .90)])
beg = lambda k: START + k * STEP                                              # с этого мига звук ползёт к ноте k


def tone(t):
    """Высота звука: ползёт к ноте и дальше чуть-чуть поднимается, пока песок ложится; в конце ровно последняя нота."""
    if t <= START: return HZ[0] * .985
    k = min(K - 1, int((t - START) / STEP)); u = t - beg(k); a = HZ[k - 1] if k else HZ[0] * .80; b = HZ[k] * .985
    return a + (b - a) * ease(u / GLIDE) if u < GLIDE else b + (HZ[k] - b) * min(1.0, (u - GLIDE) / (STEP - GLIDE))


def blend(t):
    """Какие два узора смешаны и сколько второго; gust — насколько пластина между нотами (песок кипит)."""
    k = min(K - 1, max(0, int((t - START) / STEP))); u = t - beg(k); return max(0, k - 1), k, 1.0 if k == 0 else ease(u / GLIDE), (math.exp(-((u - GLIDE * .5) / .16) ** 2) if k else 0.0)


@njit(cache=True, fastmath=True)
def form(m, x, y):
    """Дрожание в точке (0…1): величина и наклон по x и y."""
    a, b, s = m[0] * math.pi, m[1] * math.pi, m[2]; ax, bx, ay, by = math.cos(a * x), math.cos(b * x), math.cos(a * y), math.cos(b * y); return (ax * by + s * bx * ay) / 2, (-a * math.sin(a * x) * by - s * b * math.sin(b * x) * ay) / 2, (-b * ax * math.sin(b * y) - s * a * bx * math.sin(a * y)) / 2


@njit(cache=True, fastmath=True)
def grid(m, n):
    q = np.zeros((n, n), np.float32)
    for j in range(n):
        for i in range(n): q[j, i] = form(m, (i + .5) / n, (j + .5) / n)[0]
    return q


def band(m, area):
    """Полуширина песчаной линии: столько, чтобы весь песок поместился в два слоя."""
    n = 480; g = np.array([[form(m, (i + .5) / n, (j + .5) / n) for i in range(n)] for j in range(n)]); d = np.abs(g[..., 0]) / (np.hypot(g[..., 1], g[..., 2]) + .4); return float(np.quantile(d, area))


@njit(cache=True, fastmath=True)
def hop(P, S, D, T, U, rho, m0, m1, mix, gust, w, rest):
    """Кадр: летящие песчинки летят, приземлившиеся выбирают следующий прыжок."""
    n = len(P); mv = 0
    for i in range(n):
        if T[i] > 0:
            U[i] += 1; k = U[i] / T[i]; P[i, 0] = S[i, 0] + D[i, 0] * k; P[i, 1] = S[i, 1] + D[i, 1] * k; mv += 1
            if U[i] < T[i]: continue
            T[i] = 0
        x, y = P[i, 0], P[i, 1]; a = form(m0, x, y); b = form(m1, x, y); u = a[0] + (b[0] - a[0]) * mix; gx = a[1] + (b[1] - a[1]) * mix; gy = a[2] + (b[2] - a[2]) * mix; g2 = gx * gx + gy * gy + .16; d = abs(u) / math.sqrt(g2); lim = w * rho[i]
        if d < lim and np.random.random() > .010 + .85 * gust: continue
        if d < lim: q = .0030 + .034 * gust; dx, dy = np.random.normal(0, q), np.random.normal(0, q)            # песчинка на тихой линии только вздрагивает
        else: e = .50 * (1 - lim / (d + 1e-9)) + .06; dx = -e * u * gx / g2; dy = -e * u * gy / g2; l = math.hypot(dx, dy) + 1e-9; c = min(1.0, .055 / l); q = .0032 + .010 * min(1.0, abs(u) * 1.6) + .034 * gust; dx = dx * c * (1 - .7 * gust) + np.random.normal(0, q); dy = dy * c * (1 - .7 * gust) + np.random.normal(0, q)
        X, Y = x + dx, y + dy; X = -X if X < .004 else X; X = 2 - X if X > .996 else X; Y = -Y if Y < .004 else Y; Y = 2 - Y if Y > .996 else Y; X = min(.996, max(.004, X)); Y = min(.996, max(.004, Y)); S[i, 0], S[i, 1] = x, y; D[i, 0], D[i, 1] = X - x, Y - y; T[i] = 4 + int(np.random.random() * 4); U[i] = 0
    return mv


@njit
def seed_(s): np.random.seed(s)


def sim(seed=1):
    g = np.random.default_rng(int(seed)); seed_(int(seed)); P = g.uniform(.004, .996, (GR, 2)); S = P.copy(); D = np.zeros((GR, 2)); T = np.zeros(GR, np.int64); U = np.zeros(GR, np.int64); rho = g.uniform(0, 1, GR); area = GR * math.pi * r_ ** 2 / (.80 * 1.7) / A ** 2; wide = [band(m, area) for m in MODE]; F = int(END * FPS); X = np.zeros((F, GR, 2), np.uint16); rec = Rec(); mv = []
    for f in range(F):
        t = f / FPS; X[f] = np.round(P * 65535); k0, k1, mix, gust = blend(t); mv.append(hop(P, S, D, T, U, rho, MODE[k0], MODE[k1], mix, gust, wide[k0] + (wide[k1] - wide[k0]) * mix, 0) if t >= START else 0); rec.shot(cnt=tone(t))
    mv = np.array(mv); rec.save(34, X=X, move=mv); print("полуширина линий, точек", np.round(np.array(wide) * A, 1), "песок занимает", round(area, 3), "частоты", HZ.astype(int), "летит песчинок в конце каждой ноты", [int(mv[int((beg(k) + STEP) * FPS) - 4]) for k in range(K)], "в разгар", [int(mv[int(beg(k) * FPS): int((beg(k) + STEP) * FPS)].max()) for k in range(K)])


@njit(cache=True, fastmath=True)
def paint(f, a, b, mix, amp, ca0, ca1, cb0, cb1, x0, y0):
    """Пластина: две краски — вверх и вниз; ярче там, где дрожит сильнее."""
    n = a.shape[0]
    for j in range(n):
        for i in range(n):
            u = a[j, i] + (b[j, i] - a[j, i]) * mix; v = min(1.0, abs(u) * 1.45); v = v ** .75 * amp
            for c in range(3): q = (ca0[c] + (cb0[c] - ca0[c]) * mix) if u > 0 else (ca1[c] + (cb1[c] - ca1[c]) * mix); f[y0 + j, x0 + i, c] = 15 + 5 * c + q * v


class Scene(Fast):
    NO = 34; ROWS = [[("YOU CAN SEE", WHITE)], [("A SOUND.", WHITE)], [("HOW WILL", WHITE)], [(f"{int(HZ[-1]):,} HERTZ ", RED), ("LOOK?", WHITE)]]; LABEL = "HERTZ"; SIZE = 74; EVERY = 2

    def setup(s): s.G = [grid(m, int(A)) for m in MODE]; s.C = np.array([[hue_rgb(np.array([h]))[0] for h in q] for q in HUE], float); g = np.random.default_rng(5); s.col = (np.array((255, 226, 158), np.float32) * g.uniform(.62, 1.0, (GR, 1)) + g.uniform(-14, 14, (GR, 3))).clip(0, 255).astype(np.float32); s.last(beg(K - 1) + 1.15, "LIKE LACE!")

    def draw(s, f, i, t):
        k0, k1, mix, gust = blend(t); k = max(0, int((t - START) / STEP)); u = t - beg(min(k, K - 1)); amp = .30 + .42 * ease((u - .20) / .55) * (1 - .10 * math.sin(2 * math.pi * 1.1 * t)) if t > START else .30; paint(f, s.G[k0], s.G[k1], mix, amp, s.C[k0, 0], s.C[k0, 1], s.C[k1, 0], s.C[k1, 1], int(X0), int(Y0))
        q = s.z["X"][i].astype(float) / 65535 * A; splat(f, X0 + q[:, 0], Y0 + q[:, 1], np.full(GR, r_), s.col); x, y = X0 - 5, Y0 - 5; z = A + 10; line(f, [(x, y), (x + z, y), (x + z, y + z), (x, y + z), (x, y)], 10, (214, 220, 234)); np.minimum(f, 255, out=f)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
