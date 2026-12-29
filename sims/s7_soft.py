"""Мягкий шар на обложке «Удильщика» (слова 29.12.2026: «шар больше, типо он кусает шар который не вмещается впасть и он как бы сжимается по принципу мягкого шарика для собак»).
Дополнение 29.12.2026: «шары типо вылетает из треснувшей стороны и цыфру давай сделаем 9670» + рисунок: рваный край TEAR справа сверху снят по точкам с красной линии; «какие три струи, типо должно потоком большим выходить» — из дыры бьёт один большой поток, веером между тремя его линиями JETS.
Мешок с шариками (всего N = 9,670 вместе с вылетевшими): был круглый, рыба его сдавила. Край мешка идёт по красной линии пользователя (LINE_), у каждого зуба вмятина. Шарики внутри толкаются по-настоящему (без наложений), зубы раздвигают их в стороны, поэтому полосы радуги гнутся вместе с шаром.
Единицы: пиксели обложки v10 от середины третьего экрана (1404, 712), y вниз. python3 s7_soft.py → проверка: сколько шариков, наложения, картинка"""
import math, sys
import cv2
import numpy as np
from numba import njit
from angler_ink import cr
from inkpaint import nr, rs
from s3_base import HERE

O = np.array([1404.0, 712.0]); N = 9670
TEAR = [(152, -356), (155, -331), (160, -304), (142, -274), (143, -265), (173, -270), (148, -253), (127, -239), (115, -218), (134, -214), (125, -193), (118, -176), (147, -176), (171, -184), (190, -199), (215, -217), (218, -187), (233, -207), (259, -211), (272, -220), (274, -250), (288, -241), (291, -261), (292, -284), (305, -298)]          # красная ломаная пользователя: край трещины, слева направо
JETS = [[(168, -196), (190, -262), (212, -318), (224, -356), (233, -389), (238, -427), (236, -475), (226, -501), (213, -515)], [(214, -226), (246, -276), (268, -312), (282, -338), (296, -373), (320, -419), (349, -461), (368, -477), (383, -481)], [(256, -222), (276, -256), (290, -286), (302, -312), (328, -354), (360, -381), (384, -390), (407, -389), (421, -365), (431, -354)]]          # три красные линии: куда летят шары (левый край потока, середина, правый край); первые точки каждой — внутри трещины
LINE_ = [(1157, 690), (1159, 760), (1163, 826), (1196, 889), (1246, 928), (1298, 934), (1345, 917), (1395, 906), (1450, 906), (1505, 903), (1562, 890), (1614, 863), (1661, 830), (1707, 794), (1742, 745), (1761, 690), (1763, 628), (1755, 566), (1738, 500), (1716, 442), (1688, 400), (1646, 372), (1599, 360), (1551, 364), (1508, 383), (1471, 411), (1434, 434), (1392, 453), (1348, 473), (1308, 499), (1271, 532), (1240, 569), (1207, 605), (1174, 642)]          # красная линия пользователя, середина штриха, выпуклость на полштриха шире


def edge(bites, soft=26.0):
    """Край мешка с вмятинами. bites — [(где зуб пересекает край, куда смотрит зуб, глубина)]."""
    q = np.array(LINE_, float) - O; q = rs(cr(np.vstack([q, q[:1]]), 24), 1441)[:-1]; c = q.copy(); L = np.hypot(*np.diff(np.vstack([q, q[:1]]), axis=0).T); s = np.r_[0, np.cumsum(L)[:-1]]; T = L.sum()
    for p, d, h in bites: k = int(np.hypot(*(q - p).T).argmin()); a = np.abs((s - s[k] + T / 2) % T - T / 2); c += np.array(d) * (h * np.exp(-(np.sqrt(a * a + 36) - 6) / soft))[:, None]; c -= np.array(d) * (h * .20 * np.exp(-((a - 2.3 * soft) / (.9 * soft)) ** 2))[:, None]                # рядом с вмятиной мешок чуть вспухает
    for _ in range(3): c = (np.roll(c, 1, 0) + 2 * c + np.roll(c, -1, 0)) / 4
    return c


def fang(b, ang, L, w, bend, n, grow=1.0, thin=.80):
    """Контур зуба (как knife в angler.py), чуть тоньше, чтобы шарики заходили под его край."""
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))]); e = np.array([-d[1], d[0]]); t = np.linspace(-.10, .985, 24); H = w * np.clip(1 - t, 0, 1.1) ** .82 if n else w * np.where(t < .5, 1 - .16 * np.clip(t, 0, 1), .92 * (np.clip(1 - t, 0, 1) / .5) ** .8); m = np.array(b) + d * (L * grow) * t[:, None] + e * bend * L * grow * np.clip(t, 0, 1)[:, None] ** 2; h = (H * thin)[:, None]; return np.vstack([m - e * h, (m + e * h)[::-1]])


@njit(cache=True)
def push(P, r, sd, x0, y0, k, it):
    """Шарики расталкивают друг друга; из запретных мест (за краем, под зубом) выходят по нормали. sd — расстояние до края в клетках 1/k пикселя, внутри больше нуля."""
    n = len(P); c = 2 * r; H, W = sd.shape; nx, ny = int(W / k / c) + 3, int(H / k / c) + 3
    for _ in range(it):
        head = np.full(nx * ny, -1); nxt = np.full(n, -1)
        for i in range(n): a = min(nx - 1, max(0, int((P[i, 0] - x0) / c))); b = min(ny - 1, max(0, int((P[i, 1] - y0) / c))); g = a + nx * b; nxt[i] = head[g]; head[g] = i
        for i in range(n):
            a = min(nx - 1, max(0, int((P[i, 0] - x0) / c))); b = min(ny - 1, max(0, int((P[i, 1] - y0) / c)))
            for v in range(max(0, b - 1), min(ny, b + 2)):
                for u in range(max(0, a - 1), min(nx, a + 2)):
                    j = head[u + nx * v]
                    while j >= 0:
                        if j > i:
                            dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d2 = dx * dx + dy * dy
                            if d2 < c * c: d = math.sqrt(d2) + 1e-9; m = .5 * (c - d) / d; P[i, 0] -= dx * m; P[i, 1] -= dy * m; P[j, 0] += dx * m; P[j, 1] += dy * m
                        j = nxt[j]
            fx, fy = (P[i, 0] - x0) * k - .5, (P[i, 1] - y0) * k - .5; X, Y = min(W - 3, max(1, int(fx))), min(H - 3, max(1, int(fy))); s = sd[Y, X] / k
            if s < r: gx, gy = sd[Y, X + 1] - sd[Y, X - 1], sd[Y + 1, X] - sd[Y - 1, X]; g = math.hypot(gx, gy); m = min(r - s, 1.5 * r) / max(g, 1e-6) if g > 1e-6 else 0.0; P[i, 0] += gx * m; P[i, 1] += gy * m
    return P


def even(P, G, it):
    """Каждому шарику поровну места: шарик переходит в середину своего участка (Ллойд). G — точки разрешённой области."""
    from scipy.spatial import cKDTree
    for _ in range(it): i = cKDTree(P).query(G, workers=3)[1]; n = np.maximum(np.bincount(i, minlength=len(P)), 1); Q = np.stack([np.bincount(i, G[:, k], len(P)) for k in (0, 1)], 1) / n[:, None]; P = np.where((np.bincount(i, minlength=len(P)) > 0)[:, None], Q, P)
    return P


def spread(P, M, lo, k, it, h=6):
    """Где тесно, шарики расходятся, где пусто, сходятся: сдвиг — наклон решения уравнения Пуассона по избытку плотности, край непроницаем. Порядок цветов при этом сохраняется."""
    from scipy.ndimage import map_coordinates; from scipy.sparse import csr_matrix; from scipy.sparse.linalg import splu; hk = h * k; ny, nx = M.shape[0] // hk, M.shape[1] // hk; A = M[:ny * hk, :nx * hk].reshape(ny, hk, nx, hk).mean((1, 3)); on = A > .25; I = -np.ones((ny, nx), int); I[on] = np.arange(on.sum()); n = int(on.sum()); R, C, V = [], [], []
    for dy, dx in ((0, 1), (1, 0)): a, b = I[:ny - dy, :nx - dx], I[dy:, dx:]; m = (a >= 0) & (b >= 0); a, b = a[m], b[m]; w = np.ones(len(a)); R += [a, b, a, b]; C += [b, a, a, b]; V += [w, w, -w, -w]
    L = splu((csr_matrix((np.concatenate(V), (np.concatenate(R), np.concatenate(C))), (n, n)) - csr_matrix((np.full(n, 1e-7), (np.arange(n), np.arange(n))), (n, n))).tocsc())
    for _ in range(it):
        q = (P - lo) / h; D = np.histogram2d(q[:, 1], q[:, 0], bins=(ny, nx), range=((0, ny), (0, nx)))[0]; num, den = cv2.GaussianBlur(D, (0, 0), 1.3), cv2.GaussianBlur(A * on, (0, 0), 1.3); e = np.where(on, num / np.maximum(den, .15), 0); e = e / e[on].mean() - 1; e -= (e[on]).mean(); f = np.zeros((ny, nx)); f[on] = L.solve(e[on].clip(-.6, 1.2)); fill = np.where(on, f, cv2.blur(np.where(on, f, 0.0), (3, 3)) / np.maximum(cv2.blur(on.astype(float), (3, 3)), 1e-6)); gx, gy = np.gradient(fill, axis=1) * h, np.gradient(fill, axis=0) * h
        d = np.stack([map_coordinates(np.where(on, g, 0), [q[:, 1] - .5, q[:, 0] - .5], order=1, mode="nearest") for g in (gx, gy)], 1); v = np.hypot(*d.T); P = P + d * np.minimum(1, 7 / np.maximum(v, 1e-6))[:, None] * .8
    return P


def rows_in(M, lo, k, N, grains=22, seed=5, e=1.5):
    """Ровно N шариков плотной укладкой в области M (как куча на первой обложке): зёрна сот под разными углами, стыки зёрен «залечены». Возвращает места и радиус."""
    from scipy.spatial import cKDTree; rg = np.random.default_rng(seed); y, x = np.nonzero(M[::int(e * k), ::int(e * k)]); g = np.stack([x, y], 1) * e + lo + .5 / k; st = math.sqrt(2 * len(g) * e * e / math.sqrt(3) / N); G = g[rg.choice(len(g), grains, False)]
    for _ in range(6): i = cKDTree(G).query(g)[1]; G = np.stack([np.bincount(i, g[:, c], grains) for c in (0, 1)], 1) / np.bincount(i, minlength=grains)[:, None]                       # зёрна одной величины
    ok = lambda q: (lambda i, j: (i >= 0) & (j >= 0) & (i < M.shape[0]) & (j < M.shape[1]) & (M[i.clip(0, M.shape[0] - 1), j.clip(0, M.shape[1] - 1)] > 0))(*np.round((q - lo) * k - .5).astype(int).T[::-1]); T0 = cKDTree(G); P = []; m = int(560 / st); u, v = np.meshgrid(np.arange(-m, m + 1), np.arange(-m, m + 1)); L = np.stack([(u + v * .5).ravel(), (v * math.sqrt(3) / 2).ravel()], 1) * st
    for c in range(grains): a = rg.uniform(0, math.pi / 3); q = L @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + G[c]; q = q[ok(q)]; P.append(q[T0.query(q)[1] == c])
    P = np.concatenate(P)
    while len(P) > N: P = np.delete(P, np.argmin(cKDTree(P).query(P, 2)[0][:, 1]), 0)
    while len(P) < N: P = np.vstack([P, g[np.argmax(cKDTree(P).query(g)[0])]])
    return even(P, g, 18), st * .5


def window():
    """Дыра на месте отколотого куска: рваный край и всё, что было за ним до черты мешка."""
    t = np.array(TEAR, float); a, b = t[0], t[-1]; return np.vstack([t, b + (90, -40), b + (60, -160), a + (0, -120)])


FAN = ([(122, -188), (134, -236), (146, -300), (152, -356), (152, -404), (140, -444), (116, -474)], [(212, -206), (238, -262), (260, -306), (280, -345), (304, -398), (330, -442), (362, -478)], [(268, -224), (292, -256), (314, -284), (342, -304), (376, -314), (410, -306), (436, -276)])          # левый край потока, середина, правый край: три красные линии пользователя лежат внутри


def spray(r, want, seed=8, lo=(-20.0, -560.0), size=(480, 420)):
    """Один большой поток вылетевших шаров (ровно want штук). У трещины шары идут сплошной массой, дальше поток расходится веером, редеет струйками и на переднем крае рвётся на языки и отдельные шары. Полосы радуги идут вдоль потока.
    Плотность задана рисунком потока, а места шаров находит укладка с этой плотностью (взвешенный Ллойд), поэтому шары нигде не налезают. Возвращает места, радиусы, цвет и направление полёта."""
    from scipy.interpolate import griddata; from scipy.ndimage import gaussian_filter1d; from scipy.spatial import cKDTree; from s3_base import hue_rgb; rg = np.random.default_rng(seed); lo = np.array(lo); W_, H_ = size; nt, nu = 260, 121; t, u = np.linspace(0, 1.24, nt), np.linspace(-1, 1, nu); L = []
    for q in FAN: q = rs(cr(np.array(q, float), 24), 211); d = (q[-1] - q[-9]) / 8; k = np.arange(1, 52)[:, None]; L.append(np.vstack([q, q[-1] + d * k + np.array([0, .010]) * k * k]))            # после конца линии летят по дуге дальше
    L = [np.stack([np.interp(t * 210, np.arange(len(q)), q[:, c]) for c in (0, 1)], 1) for q in L]; T, U = np.meshgrid(t, u, indexing="ij"); X = (L[0][:, None] * (U * (U - 1) / 2)[..., None] + L[1][:, None] * (1 - U * U)[..., None] + L[2][:, None] * (U * (U + 1) / 2)[..., None]); gx, gy = np.meshgrid(np.arange(W_) + .5 + lo[0], np.arange(H_) + .5 + lo[1]); f = lambda v: griddata(X.reshape(-1, 2), v.ravel(), (gx, gy), method="linear", fill_value=np.nan); t_, u_ = f(T), f(U); own = np.zeros((H_, W_), np.uint8); cv2.fillPoly(own, [np.round((np.vstack([X[:, 0], X[-1], X[::-1, -1]]) - lo) * 16).astype(np.int32)], 1, cv2.LINE_8, 4); t_, u_ = np.where(own > 0, t_, np.nan), np.where(own > 0, u_, np.nan)
    n1 = lambda k, s: (lambda q: (q - q.mean()) / q.std())(gaussian_filter1d(rg.normal(0, 1, 400), s, mode="wrap"))[(np.nan_to_num(u_ + 1) * k).astype(int) % 400]; tongue = 1.0 + .085 * n1(150, 8) + .055 * n1(199, 3); wisp = np.clip(1 + .60 * n1(199, 2.6), .10, 2.0); far = np.clip((t_ - .55) / .5, 0, 1); rho = np.interp(t_, [0, .55, .78, 1.0, 1.25], [1, 1, .80, .52, .22]) * (1 - far + far * wisp) * np.clip((tongue - t_) / .05, 0, 1) * np.clip((1.02 - np.abs(u_)) / .05, .25, 1); rho = np.nan_to_num(rho); hole = np.zeros((H_, W_), np.uint8); cv2.fillPoly(hole, [np.round((window() - lo) * 16).astype(np.int32)], 1, cv2.LINE_8, 4); body = np.zeros_like(hole); cv2.fillPoly(body, [np.round((edge([]) - lo) * 16).astype(np.int32)], 1, cv2.LINE_8, 4); body &= 1 - hole
    inner = hole & (cv2.distanceTransform(1 - body, cv2.DIST_L2, 5) < 400).astype(np.uint8); full = np.zeros_like(hole); cv2.fillPoly(full, [np.round((edge([]) - lo) * 16).astype(np.int32)], 1, cv2.LINE_8, 4); rho = np.maximum(rho, .94 * (full & hole)); rho[cv2.distanceTransform(1 - body, cv2.DIST_L2, 5) < r * .95] = 0; rho[:, int(447 - lo[0]):] = 0; rho *= np.clip((gy + 516) / 46, 0, 1) ** .8;                                                      # кверху поток тает, а не обрезан по линейке
    drops = int(want * .035); m = want - drops; cell = 2 * math.sqrt(3) * r * r; total = rho.sum() / cell
    print("поток вмещает", round(total), "нужно", want); y, x = np.nonzero(rho > .02); G = np.stack([x + .5, y + .5], 1) + lo; w = rho[y, x]; P = G[rg.choice(len(G), m, False, w / w.sum())]
    for _ in range(60): i = cKDTree(P).query(G, workers=3)[1]; s_ = np.bincount(i, w, m); ok = s_ > 0; Q = np.stack([np.bincount(i, w * G[:, c], m) for c in (0, 1)], 1); P[ok] = Q[ok] / s_[ok][:, None]
    tr_ = cKDTree(X.reshape(-1, 2)); tr0 = lambda q: T.ravel()[tr_.query(q)[1]]; e = rg.uniform(-1.06, 1.06, 9000); a = .96 + .28 * rg.random(9000) ** 1.5; ij = np.clip(((e + 1) / 2 * (nu - 1)).astype(int), 0, nu - 1), np.clip((a / 1.24 * (nt - 1)).astype(int), 0, nt - 1); D0 = X[ij[1], ij[0]] + rg.normal(0, 8, (9000, 2)); D0 = D0[(D0[:, 0] < 444) & (D0[:, 1] > -516 + 74 * rg.random(len(D0)) ** 1.7)]; q = cKDTree(P).query(D0)[0]; D0 = D0[q > 2.6 * r]; keep = []; [keep.append(v) for v in D0 if len(keep) < drops and all((v[0] - o[0]) ** 2 + (v[1] - o[1]) ** 2 > (4.2 * r) ** 2 for o in keep)]; assert len(keep) == drops, len(keep); P = np.vstack([P + rg.normal(0, .30 * r, P.shape) * np.clip((tr0(P) - .5) / .5, 0, 1)[:, None], keep])                  # отдельные шары впереди потока
    sd = np.full((H_ + 40, W_ + 40), 50.0); near = cv2.distanceTransform(1 - body, cv2.DIST_L2, 5); sd[20:-20, 20:-20] = near; P = push(P.copy(), r * .985, sd, lo[0] - 20, lo[1] - 20, 1, 60); tr = cKDTree(X.reshape(-1, 2)); j = tr.query(P)[1]; tt, uu = T.ravel()[j], U.ravel()[j]; g = np.gradient(X, axis=0).reshape(-1, 2)[j]; g /= np.hypot(*g.T)[:, None] + 1e-9
    k = np.clip(tt, 0, 1) ** .9; hue = np.interp(uu, [-1, -.4, 0, .4, 1], [1.02, 1.08, 1.13, 1.18, 1.24]) * (1 - k) + np.interp(uu, [-1, -.5, -.1, .35, .7, 1], [.965, 1.045, 1.14, 1.32, 1.47, 1.58]) * k + rg.normal(0, .010, want); return P, np.full(want, r), hue_rgb(hue % 1).astype(np.float32), g, tt * 500


def squash(fangs, bites, steps=36, k=2, name="soft_ball.npz", out=1950):
    """Круглый мешок → сдавленный: край и зубы двигаются понемногу, шарики внутри каждый раз перераспределяются поровну, под конец расталкиваются до касания. Возвращает места, радиус, цвета (по высоте в круглом мешке) и край."""
    import hashlib; import s7_tri as T; from s7_bite import tps; key = hashlib.md5(repr((np.round(np.concatenate([np.ravel(np.array(v[0])) for v in fangs]), 2).tolist(), [tuple(np.round(np.ravel(np.r_[p, d, h]), 2)) for p, d, h in bites], LINE_, TEAR, JETS, N, steps, k, out)).encode() + open(__file__, "rb").read()).hexdigest(); f = HERE / "out" / "s2d07" / name
    if f.exists() and str((z := np.load(f))["key"]) == key: return {v: z[v] for v in z.files if v != "key"}
    E = edge(bites); area = .5 * abs(np.dot(E[:, 0], np.roll(E[:, 1], -1)) - np.dot(E[:, 1], np.roll(E[:, 0], -1))); lo, hi = E.min(0) - 90, E.max(0) + 90; S = ((hi - lo) * k).astype(int); poly = lambda M, c, v: cv2.fillPoly(M, [np.round((c - lo) * k * 16).astype(np.int32)], v, cv2.LINE_8, 4)
    R0 = math.sqrt(area / math.pi); m = E.mean(0); a = E - m; sg = np.sign(a[0, 0] * a[40, 1] - a[0, 1] * a[40, 0]); L = np.hypot(*np.diff(np.vstack([E, E[:1]]), axis=0).T); th = math.atan2(a[0, 1], a[0, 0]) + sg * 2 * np.pi * np.r_[0, np.cumsum(L)[:-1]] / L.sum(); C = m + R0 * np.stack([np.cos(th), np.sin(th)], 1); q, _ = T.pile(); col = T.rainbow(q); P = (q - np.array(T.C0)) / T.RC * (R0 - 3) + m; J = np.linspace(0, len(E), 61)[:-1].astype(int); old = C
    for i in range(steps):
        u = (i + 1) / steps; u = u * u * (3 - 2 * u); new = C + (E - C) * u; P = tps(old[J], new[J])(P); old = new; M = np.zeros((S[1], S[0]), np.uint8); poly(M, new, 1); [poly(M, fang(*q, grow=max(.05, u)), 0) for q in fangs]; y, x = np.nonzero(M[::3, ::3]); last = i == steps - 1; P = spread(P, M, lo, k, 40 if last else 3); P = even(P, np.stack([x, y], 1) * 3 / k + lo + .5 / k, 46 if last else 2)
    poly(M, window(), 0); area = M.sum() / k / k; n = N - out; J = spray(math.sqrt(area / (2 * math.sqrt(3) * n)), out)
    from scipy.spatial import cKDTree; d, i = cKDTree(P).query((Z := rows_in(M, lo, k, n))[0], 8); w = 1 / (d + .5); y0 = (q[i, 1] * w).sum(1) / w.sum(1); P, r = Z; col = T.rainbow(np.stack([y0, y0], 1))                       # ровная укладка на месте сдавленной, цвет — с какой высоты круглого мешка пришёл шарик
    o = dict(P=P, r=r, C=col, E=E, JP=J[0], JR=J[1], JC=J[2], JD=J[3], JS=J[4]); assert len(P) + len(J[0]) == N; np.savez_compressed(f, key=key, **o); return o


def report(P, r):
    from scipy.spatial import cKDTree; d = cKDTree(P).query(P, 2)[0][:, 1]; print(len(P), "шариков, радиус", round(r, 2), "ближайшие соседи в диаметрах: 1 % самых тесных", round(float(np.percentile(d, 1)) / 2 / r, 3), "самый тесный", round(float(d.min()) / 2 / r, 3))
