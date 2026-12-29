"""s2d07 №25 «Всегда есть рыба больше»: каждую рыбу глотает следующая, на треть длиннее; в животе видно всех, кого она уже съела, одну в другой. Откуда: Dream Vision uDwAwuKA-EE, 3:06–3:22 («There is always a bigger fish»).
Своё: восемь настоящих рыб (неон, клоун, окунь, форель, басс, корифена, тунец, белая акула — рисунок в s7_fish.py), живот-окошко с матрёшкой, вода закручивается за хвостами (вихри), а последней приходит наш удильщик: сначала из темноты светит одна лампа.
python3 s7_bigger.py sim | sheet [сек…] | ref <кадры> | render"""
import math, sys
import cv2
import numpy as np
from numba import njit
from scipy.interpolate import PchipInterpolator
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, HERE, OUT, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, burst, line, dot, shine, io, cl, mixp, shape
import s7_fish as Z7

SPEC = dict(tag="s7_bigger", ref="Dream Vision uDwAwuKA-EE, рыбу съедает рыба больше, 3:06–3:22")
E = [1.55, 3.75, 6.05, 8.45, 10.95, 13.60, 16.50, 19.90]; END = 27.15; LEN = Z7.LEN; NC = 46; HC = 1.12 / (NC - 1); NP = 3400
MEET = [(1215, 560), (1352, 542), (1204, 566), (1398, 545), (1186, 572), (1476, 530), (1118, 580), (1610, 470)]                               # где следующая рыба глотает прошлую
FROM = [(1322, 548), (690, 985), (2060, 330), (640, 30), (2090, 965), (628, 1190), (2170, 190), (905, 1420)]; LEAD = [1.6, .80, .82, .86, .90, .94, .98, 1.02]                                                    # откуда приплывает и за сколько секунд
DIR = [-1, 1, -1, 1, -1, 1, -1, 1]; SUCK, SHUT = .12, .34                          # куда смотрит; за сколько до встречи вода тянет в рот, через сколько рот закрыт
TB, T1, T2, TS = 22.25, 23.42, 24.02, 24.98; ROPE, HW, HH = 158.0, 127.0, 29.0      # концовка: табличка падает с лампы, шарик жмёт лайк, SUBSCRIBE и летит в пасть; длина верёвки до середины, полуразмеры


def curve(P, n=60):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); u = np.linspace(0, 1, n, endpoint=False)[:, None]; return np.vstack([.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3) for a, b, c, d in zip(Q[:-3], Q[1:-2], Q[2:-1], Q[3:])] + [P[-1:]])


class Way:
    """Путь носа рыбы k: линия и пройденное расстояние по времени; тело идёт по следу носа."""
    def __init__(s, k):
        a, m, z = np.array(FROM[k], float), np.array(MEET[k - 1] if k else FROM[0], float), np.array(MEET[k], float); d = DIR[k]; T = z - m; q = m + .5 * T + np.array([0, (-16 if k % 2 else 18)]) if k < 7 else m + np.array([250, -205]); mid = [m + .22 * (a - m) + np.array([0, .10 * (m - a)[1]])] if k and k < 7 else [np.array([985, 960.0])] if k == 7 else []
        pts = ([a] + mid if k else []) + [m, q] + ([np.array([1470, 372.0])] if k == 7 else []) + [z, z + np.array([d * 260.0, 40.0 if k < 7 else 150.0])]; C = curve(pts, 80); v = C[0] - C[1]; v /= np.hypot(*v); C = np.vstack([C[0] + v * np.linspace(1250, 14, 90)[:, None], C]); s.S = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; s.C = C
        at = lambda p: s.S[np.argmin(np.hypot(*(C - p).T))]; sm, sz = at(m), at(z); t0 = E[k - 1] if k else 0.0; t1 = E[k]; g = sz - sm; ts, ss = [t0, t0 + .30, t0 + .30 + .55 * (t1 - t0 - .3), t1, t1 + .6], [sm, sm + .30 * g, sm + .62 * g, sz, sz + 40]
        if k: ts, ss = [t0 - LEAD[k]] + ts, [at(a)] + ss
        s.f = PchipInterpolator(ts, ss); s.t0, s.t1 = ts[0], ts[-1]; s.k = k
    def pos(s, a): return np.stack([np.interp(a, s.S, s.C[:, j]) for j in (0, 1)], -1)
    def dist(s, t): return float(s.f(np.clip(t, s.t0, s.t1)))


def tang(C): T = np.gradient(C, axis=0); return np.vstack([T[:1], (T[:-2] + 2 * T[1:-1] + T[2:]) / 4, T[-1:]])


def normals(C, sg): T = tang(C); T /= np.hypot(*T.T)[:, None] + 1e-9; return np.stack([-T[:, 1], T[:, 0]], 1) * sg


def jaws(j, t):
    """Пасть рыбы j+1, которая глотает рыбу j: угол верхней и нижней челюсти."""
    u = t - E[j]; q = float(io((u + .46) / .30)) * (1 - float(io((u - SHUT + .10) / .10))); return .34 * q, .62 * q


@njit(cache=True)
def swimmer(f, A, F_, mf, C, T_, K, sg, L, hx, hy, ex, ey, up, lo, bs, ba, u0, y0, zz):
    """Рыба на экран: для точки — ближайшее место на хребте, потом сгиб челюстей, потом рисунок."""
    n = len(C); hh, ww = A.shape[:2]; pad = .30 * L; x0, x1 = max(0, int(C[:, 0].min() - pad)), min(f.shape[1], int(C[:, 0].max() + pad) + 1); ya, yb = max(0, int(C[:, 1].min() - pad)), min(f.shape[0], int(C[:, 1].max() + pad) + 1); hc = 1.12 / (n - 1); mx, my = -ey, ex
    for y in range(ya, yb):
        for x in range(x0, x1):
            px, py = x + .5, y + .5; best = 1e18; bu = bb = bk = 0.0
            for j in range(n - 1):
                ax, ay = C[j, 0], C[j, 1]; dx, dy = C[j + 1, 0] - ax, C[j + 1, 1] - ay; l2 = dx * dx + dy * dy + 1e-9; q = ((px - ax) * dx + (py - ay) * dy) / l2; q = min(q, 1.0) if j == 0 else min(max(q, 0.0), 1.0); ox, oy = px - ax - q * dx, py - ay - q * dy; d = ox * ox + oy * oy
                if d < best: best = d; bu = j + q
            if best > pad * pad: continue
            for it in range(4):                                                    # плавные нормали: хвост и плавники без граней
                j = min(max(int(bu), 0), n - 2); q = bu - j; e = min(max(q, 0.0), 1.0); tx, ty = T_[j, 0] + (T_[j + 1, 0] - T_[j, 0]) * e, T_[j, 1] + (T_[j + 1, 1] - T_[j, 1]) * e; l = math.sqrt(tx * tx + ty * ty) + 1e-9; ox, oy = px - C[j, 0] - q * (C[j + 1, 0] - C[j, 0]), py - C[j, 1] - q * (C[j + 1, 1] - C[j, 1]); d = (ox * tx + oy * ty) / l; bb = (oy * tx - ox * ty) / l * sg; bk = K[j] + (K[j + 1] - K[j]) * e
                if it < 3: bu += max(-.8, min(.8, d / l)); bu = min(bu, n - 1.0)
            bu *= hc
            u, v = bu, bb / (L * bk) / (1 + ba * math.exp(-((bu - bs) / .11) ** 2)); cov = 1.0
            if up + lo > .002:
                rx, ry = u - hx, v - hy; r = math.sqrt(rx * rx + ry * ry); a = math.atan2(rx * mx + ry * my, rx * ex + ry * ey)
                if a >= 0: g = a - up; cov = cl(g * r * L + .5); w = cl((g - .8) / 1.3); a2 = max(0.0, a - up * (1 - w * w * (3 - 2 * w)))
                else: g = -a - lo; cov = cl(g * r * L + .5); w = cl((g - .5) / 1.9); a2 = -max(0.0, -a - lo * (1 - w * w * (3 - 2 * w)))
                if cov <= 0: continue
                c, s = math.cos(a2) * r, math.sin(a2) * r; u, v = hx + c * ex + s * mx, hy + c * ey + s * my
            sx, sy = (u + u0) * L * zz - .5, (v + y0) * L * zz - .5; i, j = int(math.floor(sx)), int(math.floor(sy))
            if i < 0 or j < 0 or i >= ww - 1 or j >= hh - 1: continue
            fx, fy = sx - i, sy - j; w0, w1, w2, w3 = (1 - fx) * (1 - fy) * cov, fx * (1 - fy) * cov, (1 - fx) * fy * cov, fx * fy * cov; al = A[j, i, 3] * w0 + A[j, i + 1, 3] * w1 + A[j + 1, i, 3] * w2 + A[j + 1, i + 1, 3] * w3
            if al <= .002: continue
            for c_ in range(3):
                q = A[j, i, c_] * w0 + A[j, i + 1, c_] * w1 + A[j + 1, i, c_] * w2 + A[j + 1, i + 1, c_] * w3
                if mf > 0: q += (F_[j, i, c_] * w0 + F_[j, i + 1, c_] * w1 + F_[j + 1, i, c_] * w2 + F_[j + 1, i + 1, c_] * w3 - q) * mf
                f[y, x, c_] = f[y, x, c_] * (1 - al) + q * 255


@njit(cache=True)
def flow(P0, M, V, S_, rec, seed_):
    """Планктон в настоящей воде: тело толкает и увлекает, рот всасывает, каждый взмах хвоста оставляет вихрь. M — кружки тел (кадр, номер, x y r vx vy), S_ — стоки (кадр: x y сила), V — вихри (t, x, y, сила)."""
    np.random.seed(seed_); n = len(P0); P = P0.copy(); U = np.zeros((n, 2)); T = len(M)
    for f in range(T):
        t = f / 60.0
        for i in range(n):
            x, y = P[i, 0], P[i, 1]; ux, uy = 9 * math.sin(.004 * y + .5 * t), 6 * math.sin(.005 * x + .35 * t + 1)
            for b in range(M.shape[1]):
                r = M[f, b, 2]
                if r <= 0: continue
                dx, dy = x - M[f, b, 0], y - M[f, b, 1]; d2 = dx * dx + dy * dy
                if d2 < 9 * r * r:
                    d = math.sqrt(d2) + 1e-6; w = math.exp(-(d / r) ** 2 * .55); ux += M[f, b, 3] * w * .75; uy += M[f, b, 4] * w * .75
                    if d < r * 1.02: q = (r * 1.02 - d) * 9; ux += dx / d * q; uy += dy / d * q
            for k in range(len(V)):
                a = t - V[k, 0]
                if a < 0 or a > 2.6: continue
                dx, dy = x - V[k, 1], y - V[k, 2]; d2 = dx * dx + dy * dy + 1e-6; c2 = V[k, 4] ** 2 * (1 + 1.6 * a); g = V[k, 3] * math.exp(-a * 1.1) / d2 * (1 - math.exp(-d2 / c2)); ux -= g * dy; uy += g * dx
            if S_[f, 2] > 0:
                dx, dy = S_[f, 0] - x, S_[f, 1] - y; d = math.sqrt(dx * dx + dy * dy) + 1e-6; g = S_[f, 2] / (d + .25 * S_[f, 3])
                if d < 4 * S_[f, 3]: ux += g * dx / d; uy += g * dy / d
                if d < .34 * S_[f, 3]: P[i, 0] = 640 + 1390 * np.random.random(); P[i, 1] = -140 if np.random.random() < .5 else 1220; continue
            U[i, 0] += (ux - U[i, 0]) * .22; U[i, 1] += (uy - U[i, 1]) * .22; P[i, 0] += U[i, 0] / 60; P[i, 1] += U[i, 1] / 60
            if P[i, 0] < 620: P[i, 0] += 1430
            if P[i, 0] > 2050: P[i, 0] -= 1430
            if P[i, 1] < -160: P[i, 1] += 1400
            if P[i, 1] > 1240: P[i, 1] -= 1400
        for i in range(n): rec[f, i, 0] = int((P[i, 0] + 200) * 16); rec[f, i, 1] = int((P[i, 1] + 200) * 16)


@njit(cache=True)
def specks(f, P, Q, R_, C, lum):
    """Планктон: пятнышко, вытянутое по ходу воды."""
    for i in range(len(P)):
        x, y = P[i, 0], P[i, 1]; dx, dy = Q[i, 0] - x, Q[i, 1] - y; edge = cl((x - 742) / 46)
        if edge <= 0: continue
        if dx * dx + dy * dy > 2500: dx = dy = 0.0
        dx *= 1.6; dy *= 1.6; l2 = dx * dx + dy * dy + 1e-9; r = R_[i]; g = lum * edge * min(1.0, .42 + .035 * math.sqrt(l2)); m = r + 1.5
        for yy in range(max(0, int(min(y, y + dy) - m)), min(f.shape[0], int(max(y, y + dy) + m) + 1)):
            for xx in range(max(0, int(min(x, x + dx) - m)), min(f.shape[1], int(max(x, x + dx) + m) + 1)):
                q = min(1.0, max(0.0, ((xx + .5 - x) * dx + (yy + .5 - y) * dy) / l2)); a = cl(r - math.hypot(xx + .5 - x - q * dx, yy + .5 - y - q * dy) + .5) * g * (1 - .55 * q)
                if a > 0:
                    for c in range(3): f[yy, xx, c] += (C[i, c] - f[yy, xx, c]) * a


@njit(cache=True)
def bend_map(lut, hx, hy, bx, by, u, wave, wt, cx, cy, R, w, h):
    """Удильщик крупно: откуда брать точку рисунка (как s7_angler.maps, но место и размер — любые)."""
    mx, my = np.empty((h, w), np.float32), np.empty((h, w), np.float32)
    for y in range(h):
        for x in range(w):
            qx, qy = (x + .5 - cx) / R, (y + .5 - cy) / R
            if qx < -.9: k = (-.9 - qx) / 1.3; qy -= wave * k * k * math.sin(wt + 2.4 * qx)
            dx, dy = qx - hx, qy - hy; r = math.sqrt(dx * dx + dy * dy); th = math.atan2(dy, dx) * 57.29577951; a = min(max(r * 60, 0.0), 179.999); b = min(max((th + 180) * 4, 0.0), 1439.999); i, j = int(a), int(b); fa, fb = a - i, b - j
            g = ((lut[i, j] * (1 - fb) + lut[i, j + 1] * fb) * (1 - fa) + (lut[i + 1, j] * (1 - fb) + lut[i + 1, j + 1] * fb) * fa) / 57.29577951
            if abs(g * 57.29577951 - th) > 90: g = th / 57.29577951
            mx[y, x] = (hx + r * math.cos(g) - bx) * u - .5; my[y, x] = (hy + r * math.sin(g) - by) * u - .5
    return mx, my


@njit(cache=True)
def layer(f, q, lum):
    """Слой удильщика на кадр в зеркале: он приплывает справа."""
    w = f.shape[1]
    for y in range(q.shape[0]):
        for x in range(q.shape[1]):
            a = q[y, x, 3]
            if a:
                k = 1 - a / 255.0
                for c in range(3): f[y, w - 1 - x, c] = f[y, w - 1 - x, c] * k + q[y, x, c] * lum


class Hero:
    """Наш удильщик в 1,45 раза крупнее обычного, смотрит влево."""
    R = 734.0; WW, HH = 1260, 1080      # шире, чем рыба: круг света лампы не режется по прямой
    def __init__(s):
        import s7_angler as AF; s.AF, s.A = AF, AF.A; s.F = AF.Fish(); u, (x, y) = s.F.u, s.A.BOX[:2]; b = s.F.L["back"] = s.F.L["back"].copy()
        b[int((.19 - y) * u):int((.338 - y) * u), int((.43 - x) * u):int((.53 - x) * u)] = 0        # самый верхний шип подбородка: при сжатой челюсти изгиб режет его ровной линией, крупно это видно
    def place(s, t):
        """Середина рисунка на экране: ждёт в темноте, бросается, стоит."""
        q = float(io((t - E[7] + .62) / .72)); r = 1 + .05 * math.sin(max(0, t - E[7] - .1) * 9) * math.exp(-max(0, t - E[7] - .1) * 4) if t > E[7] + .1 else 1.0; r *= 1 + .035 * math.sin(max(0, t - TS) * 9) * math.exp(-max(0, t - TS) * 4); a = np.array([2060 + 14 * math.sin(t * 1.7), 690 + 16 * math.sin(t * 2.3)]); b = np.array([1205 + 5 * math.sin(t * 1.9), 505 + 7 * math.sin(t * 1.5)]); return a + (b - a) * q * r
    def jaw(s, t):
        u = t - E[7]
        if u < .40: return 21 - 26 * float(io((u + .62) / .40))
        o = -5 + 26 * float(io((u - .40) / .11))                                     # щёлк; потом дважды жуёт
        for c in (1.02, 1.62): o -= 9 * math.sin(math.pi * np.clip((u - c) / .36, 0, 1)) ** 2
        u = t - TS; o += 26 * (float(io(u / .10)) - float(io((u + .56) / .40)))      # раскрыл на шарик и щёлкнул
        for c in (.66, 1.26): o -= 9 * math.sin(math.pi * np.clip((u - c) / .36, 0, 1)) ** 2
        return o
    def sway(s, t): return 5 * math.sin(t * 2.6) + 7 * math.sin(max(0, t - E[7]) * 11) * math.exp(-max(0, t - E[7]) * 2.2) * (t > E[7]) + 3.5 * math.sin(max(0, t - TB - .3) * 8) * math.exp(-max(0, t - TB - .3) * 2.4)
    def lamp(s, t):
        """Низ светящейся лампы на экране: сюда привязана табличка."""
        x, y = s.place(t); g = math.radians(-s.sway(t)); M = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]]); q = s.R * (M @ (np.array(s.A.LAMP) + (0, .074) - s.AF.LROOT) + s.AF.LROOT) + (W - x, y); return np.array([W - q[0], q[1]])
    def cart(s, k, deg, core, cx, cy): g = math.radians(-deg); M = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]]); u = s.F.u; o = np.array(s.A.BOX[:2]); q = s.R * (M @ (o + .5 / u - core) + core) + (cx, cy) - .5; return cv2.warpAffine(s.F.L[k], cv2.invertAffineTransform(np.hstack([M * s.R / u, q[:, None]])), (s.WW, s.HH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    def back(s, f, t, lum):
        x, y = s.place(t); cx = W - x; s.c = cx, y; s.m = bend_map(s.F.lut(s.jaw(t)), *s.A.HINGE, *s.A.BOX[:2], s.F.u, .022, 2 * math.pi * .42 * t, cx, y, s.R, s.WW, s.HH); [layer(f, cv2.remap(s.F.L[k], *s.m, cv2.INTER_LINEAR), lum) for k in ("back", "inside")]
    def front(s, f, t, lum):
        AF, A = s.AF, s.A; b = lambda k: layer(f, cv2.remap(s.F.L[k], *s.m, cv2.INTER_LINEAR), lum); b("far"); layer(f, s.cart("lure", s.sway(t), AF.LROOT, *s.c), 1.0); b("skin"); layer(f, s.cart("paw", 3.2 * math.sin(2 * math.pi * .42 * t + .8), AF.PROOT, *s.c), lum); [layer(f, s.cart(k, g, A.HINGE, *s.c), lum) for k, g in (("low", s.jaw(t)), ("up", 0.0))]
    def gap(s, t): x, y = s.place(t); q = np.array([.30, .127]) - s.A.HINGE; h = np.array([x - s.A.HINGE[0] * s.R, y + s.A.HINGE[1] * s.R]); g = np.array([-q[0], q[1]]); return h, g / np.hypot(*g), float(np.hypot(*g)) * s.R           # сустав на экране, направление из пасти наружу, до губ


WAYS = [Way(k) for k in range(8)]; HERO = None


def spine(k, t):
    """Хребет рыбы k: нос идёт по своему пути, тело за ним, хвост машет тем чаще, чем быстрее она плывёт."""
    w = WAYS[k]; L = LEN[k]; s = w.dist(t); u = np.arange(NC) * HC; C = w.pos(s - u * L); N = normals(C, -DIR[k]); ph = 2 * math.pi * s / (.62 * L) + 3.2 * t; a = L * (.006 + .080 * np.clip(u - .12, 0, 2) ** 1.7); return C + N * (a * np.sin(ph - 5.6 * u))[:, None], N, ph


def throat(j, t, e):
    """Точка на оси пасти рыбы j+1 (или удильщика) на глубине e от губ, px."""
    if j == 7: h, g, r = HERO.gap(t); return h + g * (r - e)[:, None]
    L = LEN[j + 1]; C, N, _ = spine(j + 1, t); hx, hy = Z7.HINGES[j + 1]; up, lo = jaws(j, t); u = np.arange(NC) * HC; p = lambda a, y: np.stack([np.interp(a, u, C[:, i]) + y * L * np.interp(a, u, N[:, i]) for i in (0, 1)], -1); h = p(np.array([hx + .05]), hy - .010)[0]; q = p(np.array([.0]), .012 + .5 * (lo - up) * hx)[0]; g = q - h; r = float(np.hypot(*g)); g /= r; o = h + g * (r - e)[:, None]; ins = e > r; o[ins] = p(hx + .05 + (e[ins] - r) / L, (hy - .010) * np.clip(1 - (e[ins] - r) / (.3 * L), 0, 1)); return o


def eaten(j, t):
    """Рыбу j затягивает в пасть: своё положение перетекает в ось глотки, тело сжимается."""
    C, N, ph = spine(j, t); K = np.ones(NC); u = t - E[j]
    if u < -.30: return C, K
    l = LEN[j]; a = np.arange(NC) * HC * l; R1 = (Z7.HINGES[j + 1][0] * LEN[j + 1]) if j < 7 else 420.0; full = 1.10 * l + R1 + (.10 * LEN[j + 1] if j < 7 else 260); sec = SHUT + .02 if j < 7 else .52; d = full * float(np.clip((u + SUCK) / (sec + SUCK), 0, 1)) ** 1.7; e = d - a; w = np.clip((u + .28 - .10 * a / l) / .24, 0, 1); w = w * w * (3 - 2 * w); P = C + (throat(j, t, e) - C) * w[:, None]; return P, 1 - .42 * w * np.clip(e / (1.2 * R1) + .15, 0, 1)


def on_body(k, C, K, u, y, up=0.0, lo=0.0):
    """Место на рыбе (доли длины) → экран, с раскрытой пастью."""
    hx, hy = Z7.HINGES[k]; ly = (Z7.PROF[k][0][1] + Z7.PROF[k][0][2]) / 2; e = np.array([-hx, ly - hy]); e /= np.hypot(*e); m = np.array([-e[1], e[0]]); u, y = np.broadcast_arrays(np.atleast_1d(np.asarray(u, float)), np.atleast_1d(np.asarray(y, float))); r = np.stack([u - hx, y - hy], -1); R_ = np.hypot(*r.T); a = np.arctan2(r @ m, r @ e); b = a.copy()
    for _ in range(12): g = b - up; w = np.clip((g - .8) / 1.3, 0, 1); g2 = -b - lo; w2 = np.clip((g2 - .5) / 1.9, 0, 1); b = np.where(a >= 0, a + up * (1 - w * w * (3 - 2 * w)), a - lo * (1 - w2 * w2 * (3 - 2 * w2)))
    q = np.array([hx, hy]) + R_[:, None] * (np.cos(b)[:, None] * e + np.sin(b)[:, None] * m); s = np.arange(NC) * HC; N = normals(C, -DIR[k]); P = np.stack([np.interp(q[:, 0], s, C[:, i]) for i in (0, 1)], -1); n = np.stack([np.interp(q[:, 0], s, N[:, i]) for i in (0, 1)], -1); T0 = (C[0] - C[1]) / np.hypot(*(C[0] - C[1])); return P + n * (q[:, 1] * LEN[k] * np.interp(q[:, 0], s, K))[:, None] + T0 * (np.clip(-q[:, 0], 0, 1) * LEN[k])[:, None]


# ---------------- концовка: табличка SUBSCRIBE — наживка на удочке ----------------
def plank_():
    """Надкушенная доска с пальцем и надписью: тёмная и зажжённая, вдвое крупнее экрана, цвет умножен на прозрачность."""
    from PIL import Image, ImageDraw, ImageFilter
    from s3_cta import K, THUMB, word
    from s3_cta import sm
    w, h = 300, 100; q = lambda P: [((x + w / 2) * K, (y + h / 2) * K) for x, y in P]; g = np.random.default_rng(26); m = Image.new("L", (w * K, h * K), 0); d = ImageDraw.Draw(m)
    top = [(x, -HH + g.uniform(-1.4, 1.4)) for x in np.linspace(-HW + 8, HW - 6, 12)]; low = [(x, HH + g.uniform(-1.4, 1.4)) for x in np.linspace(HW - 7, -HW + 10, 12)]; d.polygon(q([(-HW, -HH + 7)] + top + [(HW, -HH + 8), (HW - 2, 0), (HW, HH - 7)] + low + [(-HW, HH - 8), (-HW + 3, 2)]), fill=255)
    for x, y, r in ((HW + 1, HH - 1, 11), (HW - 15, HH + 5, 9), (HW + 5, HH - 19, 8), (-HW - 4, -HH + 2, 8)): d.ellipse([*q([(x - r, y - r)])[0], *q([(x + r, y + r)])[0]], fill=0)      # следы зубов
    rim = m.filter(ImageFilter.MaxFilter(2 * round(3.0 * K) + 1)); M = np.asarray(m, np.float32)[..., None] / 255; O = np.asarray(rim, np.float32)[..., None] / 255; Y = (np.mgrid[0:h * K, 0:w * K][0] + .5) / K - h / 2; X = (np.mgrid[0:h * K, 0:w * K][1] + .5) / K - w / 2; out = []
    ink = Image.new("L", m.size, 0); e = ImageDraw.Draw(ink); [e.line(q([(a, y), (a + l * .4, y + b), (a + l, y - b * .4)]), fill=255, width=round(1.5 * K), joint="curve") for a, y, l, b in zip(g.uniform(-120, 70, 17), g.uniform(-25, 25, 17), g.uniform(26, 80, 17), g.uniform(-2, 2, 17))]; e.line(q([(-72, -HH), (-73.5, -8), (-71, 9), (-72.5, HH)]), fill=255, width=round(3.2 * K), joint="curve"); G = np.asarray(ink, np.float32)[..., None] / 255
    txt = Image.new("L", m.size, 0); t = word("SUBSCRIBE", 30); x0, y0 = q([(24, .5)])[0]; txt.paste(t, (round(x0 - t.width / 2), round(y0 - t.height / 2))); e = ImageDraw.Draw(txt); tr = lambda P: q([(-99.5 + (u - 51) * .33, (v - 50) * .33) for u, v in P]); [e.polygon(tr(P), fill=255) for P in (THUMB, sm([(10, 50), (27, 50), (27, 91), (10, 91)], 2, True))]; T = np.asarray(txt, np.float32)[..., None] / 255; ed = np.clip(np.asarray(txt.filter(ImageFilter.GaussianBlur(1.3 * K)), np.float32)[..., None] / 255 * 4.5, 0, 1)
    nail = np.maximum.reduce([np.clip((4.2 - np.hypot(X - a, Y + 17)) * K * .5, 0, 1) for a in (-HW + 13, HW - 13)])[..., None]
    for on in (0, 1):
        c = np.where((X < -72)[..., None], np.array([250.0, 178, 44]), np.array([226.0, 34, 42])) if on else np.array([116.0, 84, 58]); dk = c * .55; k = np.clip((Y + HH) / (2 * HH), 0, 1)[..., None]; c = c * (1.14 - .34 * k); c = c * (1 - .75 * G) + dk * .75 * G; u = np.clip((-Y - HH + 6) / 3 + 1, 0, 1)[..., None] * .35; c = c * (1 - u) + np.array([255.0, 220, 140]) * u; c = c * (1 - nail) + np.array([188.0, 184, 176]) * nail; c = c * (1 - ed) + np.array([20.0, 12, 12]) * ed; c = c * (1 - T) + (255.0 if on else 222.0) * T; c = c * M; a = np.maximum(O, M); r = np.concatenate([(c + np.array([14.0, 9, 9]) * (a - M)) / 255, a], 2); out.append(r.reshape(h * 2, K // 2, w * 2, K // 2, 4).mean((1, 3)).astype(np.float32))
    return out


class Sign:
    """Маятник на лампе: лампа качает верёвку, шарик бьёт по доске, вода всё тормозит."""
    def __init__(s, hero):
        s.h = hero; s.off, s.on = plank_(); n = int(END * FPS) + 1; s.A = np.array([hero.lamp(i / FPS) for i in range(n)]); ax = np.gradient(np.gradient(s.A[:, 0])) * FPS ** 2; s.q = np.zeros((n, 3)); th = .34; w = fi = v = 0.0; dt = 1 / FPS / 4; i0 = int(TB * FPS)
        for i in range(i0, n):
            t = i / FPS
            for a, b, c in ((T1, -5.2, .9), (T2, 2.6, .6)):
                if t <= a < t + 1 / FPS: v += b; w += c
            for _ in range(4): w += (-30 * th - 1.5 * w - .6 * ax[i] / ROPE) * dt; th += w * dt; v += (-210 * fi - 5.0 * v) * dt; fi += v * dt
            u = t - TB; s.q[i] = th, fi, ROPE * (1 - math.exp(-6.5 * u) * math.cos(10.5 * u)) + (0 if t < T1 else 7 * math.exp(-(t - T1) / .12) * math.sin((t - T1) * 24)) + (0 if t < T2 else 7 * math.exp(-(t - T2) / .12) * math.sin((t - T2) * 24))
        s.p1, s.p2 = [s.at(t, x, -HH - 11.5) for t, x in ((T1, -98), (T2, 34))]; K_ = np.vstack([s.p2 + np.array(d) for d in ((0, 0), (36, -47), (68, -62), (96, 18), (112, 150), (168, 272))] + [(1128.0, 642.0)]); s.dive = [PchipInterpolator([0, .18, .36, .55, .70, .83, TS - T2], K_[:, c]) for c in (0, 1)]      # подскочил — и вода утянула его под губу, между зубов
    def at(s, t, x, y):
        """Точка доски (x, y от её середины) на экране."""
        i = min(len(s.q) - 1, int(round(t * FPS))); th, fi, l = s.q[i]; o = s.A[i] + l * np.array([-math.sin(th), math.cos(th)]); c, n = math.cos(th + fi), math.sin(th + fi); return o + (x * c - y * n, x * n + y * c)
    def ball(s, t):
        g = 900.0; vx = (s.p2[0] - s.p1[0]) / (T2 - T1)
        if t < T1: u = T1 - t; return np.array([s.p1[0] - vx * u, s.p1[1] - 800 * u + g * u * u / 2])
        if t < T2: u = t - T1; d = T2 - T1; return np.array([s.p1[0] + vx * u, s.p1[1] - ((s.p1[1] - s.p2[1] + g * d * d / 2) / d) * u + g * u * u / 2])
        return np.array([float(q(min(t, TS) - T2)) for q in s.dive])
    def draw(s, f, t):
        if t < TB: return
        i = min(len(s.q) - 1, int(round(t * FPS))); u = t - TB; z = .5 * min(1.0, .25 + u / .22); a = s.A[i]; th, fi, l = s.q[i]
        for x in (-1, 1): p, q = a + (x * 15, -4), s.at(t, x * (HW - 34) * z * 2, -HH * z * 2 + 3); m = (p + q) / 2 + (x * 3, 0); P = curve([p, m, q], 10); line(f, P, 7.0, (16, 10, 10)); line(f, P, 4.0, (196, 158, 104)); line(f, P + (-.8, 0), 1.3, (244, 214, 156), .8)
        c = s.at(t, 0, 0); g1, g2 = t - T1, t - T2; Y, X = np.mgrid[0:200, 0:600].astype(np.float32) / 2; X -= 150; Y -= 50; m = np.maximum(np.clip((40 + 700 * g1 - np.hypot(X + 98, Y + HH)) / 6, 0, 1) * (X < -72) if g1 >= 0 else 0 * X, np.clip((30 + 620 * g2 - np.hypot(X - 34, Y + HH)) / 6, 0, 1) * (X >= -72) if g2 >= 0 else 0 * X)[..., None]; o = s.off * (1 - m) + s.on * m
        for g, side in ((g1, X < -72), (g2, X >= -72)):
            if g >= 0: k = (.55 * math.exp(-g / .16)) * side[..., None]; o = np.concatenate([o[..., :3] + (o[..., 3:] - o[..., :3]) * k, o[..., 3:]], 2).astype(np.float32)
        stamp(f, np.ascontiguousarray(o, np.float32), float(c[0]), float(c[1]), z, 1.0, th + fi); [rings(f, *s.at(t, x, -HH), g, 84, (255, 226, 150), .34, 4) for g, x in ((g1, -98), (g2, 34)) if 0 < g < .34]
        if t < TS + .03:
            for q in range(9, 0, -1): p = s.ball(t - q * .011); dot(f, p[0], p[1], 11 * (1 - q / 13), (120, 220, 255), .16)
            x, y = s.ball(t); dot(f, x, y, 12.4, (10, 26, 40)); dot(f, x, y, 11, (96, 214, 255)); dot(f, x - 2.6, y - 3.0, 5.2, (206, 246, 255), .85); dot(f, x - 3.4, y - 4.2, 2.2, WHITE)


class Scene(Fast):
    NO = 25; ROWS = [[("EVERY FISH GETS", WHITE)], [("EATEN BY A", WHITE)], [("BIGGER ONE. WHO", WHITE)], [("EATS THE LAST?", RED)]]; LABEL = "FISH INSIDE"; SIZE = 74; EVERY = 1

    def setup(s):
        global HERO
        s.S, s.F = Z7.zoo(); HERO = s.hero = Hero(); s.sign = Sign(s.hero); s.P = s.z["plankton"].astype(np.float32) / 16 - 200; rg = np.random.default_rng(4); n = s.P.shape[1]; s.pr = np.exp(rg.uniform(math.log(1.0), math.log(2.9), n)).astype(np.float32); s.pc = (np.array([[70, 150, 200], [90, 200, 190], [150, 190, 235], [60, 110, 180]], np.float32)[rg.integers(4, size=n)] * rg.uniform(.6, 1.0, (n, 1))).astype(np.float32); s.last(E[7] + .55, "THE ANGLERFISH!")
        s.bub = []                                                                 # пузыри после каждого глотка: (t, x, y, r, скорость, качание)
        for j, e in enumerate(E):
            for i in range(10 + 5 * j): r = math.exp(rg.uniform(math.log(2.4), math.log(5.0 + 1.6 * j))); s.bub.append((e + rg.uniform(.02, .55) + (.44 if j == 7 else 0), (MEET[j][0] if j < 7 else 985) + rg.normal(0, 10 + 7 * j), (MEET[j][1] if j < 7 else 600) + rg.normal(0, 6 + 4 * j), r, 62 + 26 * math.sqrt(r) + rg.uniform(-10, 10), rg.uniform(0, 6.3)))
        for i in range(34): r = math.exp(rg.uniform(math.log(2.4), math.log(13))); s.bub.append((TS + rg.uniform(.02, .60), 1000 + rg.normal(0, 46), 600 + rg.normal(0, 26), r, 62 + 26 * math.sqrt(r) + rg.uniform(-10, 10), rg.uniform(0, 6.3)))

    def fish(s, f, k, C, K, t, up=0.0, lo=0.0, fear=0.0):
        """Рыба k целиком: грудной плавник, тело с челюстями, зубы, глаз."""
        L = LEN[k]; hx, hy = Z7.HINGES[k]; ly = (Z7.PROF[k][0][1] + Z7.PROF[k][0][2]) / 2; e = np.array([-hx, ly - hy]); e /= np.hypot(*e); at = lambda u, y: on_body(k, C, K, u, y, up, lo); mf = float(io((t - E[k - 1] - .30) / .40)) if k else 0.0; v = t - E[k - 1] - .16 if k else -1; bs, ba = (.18 + .30 * float(io(v / .62)), .34 * math.exp(-max(0, v - .5) * 2.4) * float(io(v / .15)) + .05 * mf) if v > 0 else (0.0, 0.0)
        swimmer(f, s.S[k], s.F[k], mf, C, tang(C), K, -DIR[k], float(L), hx, hy, e[0], e[1], up, lo, bs, ba, Z7.U0, Z7.Y0_, Z7.Z)
        if k >= 2 and up + lo > .05:                                               # зубы: щука не щука, а кусать есть чем
            n, tl = ((9, .020) if k < 7 else (9, .047)); g = np.linspace(.03, .80, n) * hx; m = lambda u: ly + (hy - ly) * u / hx
            for sgn, a in ((1, 1.0), (-1, .8)):
                for u in g + (.0 if sgn > 0 else .5 * hx * .77 / n): q = .0105 if k == 7 else .0055; c0, c1 = at([u - q, u + q], [m(u - q) - sgn * .0008, m(u + q) - sgn * .0008]); d = (c1 - c0); nrm = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9) * -DIR[k] * sgn; tip = (c0 + c1) / 2 + nrm * tl * L * a * (1 - .35 * u / hx); shape(f, np.array([c0, c1, tip]), (250, 248, 238), (214, 206, 190)); line(f, [c0, tip, c1], 1.6, (30, 20, 24), .85)
        root, P, col = Z7.PECT[k]; g = .42 * math.sin(5.2 * t + k) + .10; c, n = math.cos(g), math.sin(g); q = np.array(P); q = np.stack([q[:, 0] * c - q[:, 1] * n + root[0], q[:, 0] * n + q[:, 1] * c + root[1]], 1); fin = at(*Z7.soft(q, 8, True).T); shape(f, fin, tuple(.80 * v for v in col), col); [line(f, at([root[0] + .01, z[0]], [root[1], z[1]]), 1.2, tuple(.45 * v for v in col), .7) for z in Z7.soft(q, 3, True)[2:-2:1][:: 2 if k < 5 else 1]]; line(f, np.vstack([fin, fin[:1]]), 2.0 + 1.4 * min(1, L / 600), (10, 11, 16))
        if fear > 0: ex, ey, er = Z7.EYES[k]; o = at(ex, ey)[0]; r = er * L * (1 + .42 * fear); dot(f, *o, r + 2.2, (10, 11, 16)); dot(f, *o, r, (250, 250, 248)); dot(f, o[0] + DIR[k] * r * .16, o[1], r * .36, (8, 8, 12)); dot(f, o[0] + DIR[k] * r * .08 - r * .1, o[1] - r * .14, r * .11, WHITE)

    def mouth(s, f, k, C, K, up, lo):
        """Глубина рта под добычей: тёмно-красная, с языком."""
        L = LEN[k]; hx, hy = Z7.HINGES[k]; ly = (Z7.PROF[k][0][1] + Z7.PROF[k][0][2]) / 2; m = lambda u: ly + (hy - ly) * u / hx; u = np.linspace(.0, 1, 9) * hx; a = on_body(k, C, K, u + .004, m(u) - 1e-4, up, lo); b = on_body(k, C, K, u + .004, m(u) + 1e-4, up, lo); c = on_body(k, C, K, hx + .05, hy)[0]; shape(f, np.vstack([a, c[None], b[::-1]]), (150, 30, 52), (62, 8, 22)); t = on_body(k, C, K, np.linspace(1.15, .42, 7) * hx, m(np.linspace(1.15, .42, 7) * hx) + .006, up, lo); line(f, t, .045 * L, (214, 84, 104), 1.0, w0=.020 * L)

    def draw(s, f, i, t):
        T = s.P; specks(f, T[i], T[max(0, i - 1)], s.pr, s.pc, 1.0); j = next((q for q, e in enumerate(E) if t < e + (SHUT + .04 if q < 7 else .56)), 8); hero = t > 17.1; lum = float(io((t - E[7] + .66) / .34)); show = float(io((t - 17.1) / .5))
        if j == 8: s.hero.back(f, t, 1.0); s.sign.draw(f, t); s.hero.front(f, t, 1.0)
        elif j == 7:
            C, K = eaten(7, t); fe = float(np.clip((t - E[7] + .55) / .12, 0, 1))
            if lum > 0: s.hero.back(f, t, lum); s.fish(f, 7, C, K, t, fear=fe); s.hero.front(f, t, lum)
            else:
                if show > 0: s.hero.back(f, t, 0.0); s.hero.front(f, t, 0.0)
                s.fish(f, 7, C, K, t, fear=fe)
            if show < 1 and hero: pass
        else:
            C, K = eaten(j, t); near = t > E[j] - LEAD[j + 1] - .02; fe = float(np.clip((t - E[j] + .45) / .12, 0, 1))
            if near: C2, N2, _ = spine(j + 1, t); K2 = np.ones(NC); up, lo = jaws(j, t); up + lo > .02 and s.mouth(f, j + 1, C2, K2, up, lo)
            s.fish(f, j, C, K, t, fear=fe)
            if near: s.fish(f, j + 1, C2, K2, t, up, lo)
        for e, x, y, r, v, a in s.bub:
            u = t - e
            if 0 < u < 7 and y - v * u > -20: q = min(1, u / .12); x += 10 * math.sin(3.1 * u + a) + 5 * u * math.sin(a); y -= v * u; dot(f, x, y, r * q, (150, 214, 255), .75, max(0, r * q - 1.7)); dot(f, x - .32 * r, y - .34 * r, .24 * r * q, WHITE, .85)
        for e, m, k in zip(E, MEET, range(7)): rings(f, m[0], m[1], t - e - .02, 52 + 22 * k, (170, 226, 255), .30, 4)


def sim():
    n = int(END * FPS); M = np.zeros((n, 18, 5)); S_ = np.zeros((n, 4)); V = []; prev = {}; rg = np.random.default_rng(1)
    for f in range(n):
        t = f / FPS; slot = 0
        for k in range(8):
            if not (WAYS[k].t0 <= t < E[k] + .1): continue
            C, N, ph = spine(k, t); L = LEN[k]
            for u, r in ((.10, .075), (.22, .115), (.34, .125), (.46, .120), (.58, .095), (.72, .060), (.86, .040)):
                p = np.array([np.interp(u, np.arange(NC) * HC, C[:, a]) for a in (0, 1)]); q = prev.get((k, u), p); v = (p - q) * FPS
                if slot < 18: M[f, slot] = (*p, r * L * 1.1, *v); slot += 1
                prev[(k, u)] = p
            a = math.floor((ph - 5.6) / math.pi); tip = C[int(1.02 / HC)]
            if (k, "beat") in prev and prev[(k, "beat")] != a: sp = min(900, float(np.hypot(*(M[f, max(0, slot - 1), 3:]))) + 60); V.append((t, *tip, (1 if a % 2 else -1) * (.10 * L * sp + 900) * .20, .085 * L + 9))
            prev[(k, "beat")] = a
        for j, e in enumerate(E):
            if -.26 < t - e < .16: L = LEN[j + 1] if j < 7 else 1500; g = math.sin(math.pi * (t - e + .26) / .42); S_[f] = (*MEET[j], 1.6 * L * L * .06 * g + 5200 * g, .32 * L)
        if -.40 < t - TS < .08: g = math.sin(math.pi * (t - TS + .40) / .48); S_[f] = (1010, 600, 150000 * g, 420)
    P0 = np.c_[rg.uniform(620, 2050, NP), rg.uniform(-160, 1240, NP)]; rec = np.zeros((n, NP, 2), np.uint16); flow(P0, M, np.array(V), S_, rec, 3); r = Rec(); [r.shot(cnt=sum(f / FPS >= e + (SHUT if j < 7 else .46) for j, e in enumerate(E))) for f in range(n)]; print("вихрей", len(V), "длины", LEN); r.save(25, plankton=rec, eat=np.array(E))


PAIRS = [(187, 1.2), (190, 5.9), (194, 13.5), (198, 21.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 500)
