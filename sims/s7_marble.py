"""s2d07 №16 «Чернила на воде»: 120 капель расталкивают друг друга, потом 12 игл ведут по ним — и кольца превращаются в перья павлина. Откуда: Vivid xPtsWexEtdw, 3:45–4:27.
Своё: капли падают венком по 12, иглы идут разом, узор считается точно: каждая граница чернил — ломаная, которую несёт вода (площадь каждой капли не меняется), поэтому края резкие.
python3 s7_marble.py sim | sheet [сек…] | ref <кадры> | render"""
import math, sys
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, OUT, Fast, Rec, main, say, rings, dot, circle, shine, disc, cl, mixp, io

SPEC = dict(tag="s7_marble", ref="Vivid xPtsWexEtdw, чернильные кольца и гребень, 3:45–4:27")
CX, CY, R = 1235.0, 540.0, 490.0; NF = 12; SEC = math.pi / NF; SUB = 5
NAVY, TEAL, GOLD, EMER, DARK, TURQ = (14, 30, 82), (0, 104, 118), (240, 188, 72), (14, 142, 96), (8, 66, 60), (34, 186, 178)
# где (0 — середина, 1 — венок на оси 0°, 2 — венок на оси 15°), на каком радиусе, радиус капли, цвет
WAVES = [(0, 0, 176, NAVY), (0, 0, 150, TEAL), (0, 0, 70, GOLD), (0, 0, 190, EMER), (0, 0, 74, GOLD), (0, 0, 178, DARK), (0, 0, 130, TURQ), (0, 0, 118, NAVY),
         (1, 322, 46, (206, 204, 84)), (1, 333, 36, (188, 104, 40)), (1, 338, 38, TURQ), (1, 342, 29, (36, 84, 232)), (1, 345, 18, (18, 14, 70)),
         (2, 182, 31, GOLD), (2, 189, 27, (40, 186, 116)), (2, 193, 21, (104, 236, 228)), (2, 195, 13, (112, 66, 220)),
         (0, 0, 54, GOLD), (0, 0, 46, (24, 20, 92)), (0, 0, 34, TURQ), (0, 0, 22, (255, 240, 200))]
DROP = [.06, .55, 1.02, 1.47, 1.90, 2.32, 2.73, 3.13, 9.75, 10.23, 10.69, 11.13, 11.56, 12.10, 12.53, 12.94, 13.34, 13.88, 14.30, 14.71, 15.11]             # миг каждой волны капель
# иглы: оси (0 — по каплям внешнего венка, 1 — между ними, дробь — парами по обе стороны), откуда и куда по радиусу, начало, длительность, ширина следа
PULLS = [(1.0, 470, 60, 3.62, 1.40, 24.0), (0.0, 60, 466, 5.20, 1.40, 24.0), (.52, 474, 170, 6.80, 1.25, 12.0), (.24, 110, 440, 8.25, 1.25, 11.0)]
GROW, END = .32, 17.05; T_ = np.array(DROP)


def times():
    assert len(DROP) == len(WAVES); return np.array(DROP)


@njit(cache=True)
def flow(P, src, ned, L_, R, V):
    """Скорость воды: src — капли (x, y, приток площади), ned — иглы (x, y, vx, vy, ширина). Иглы — вихревые пары: вода не сжимается и не уходит за край."""
    for i in range(len(P)):
        x, y = P[i, 0], P[i, 1]; vx = 0.0; vy = 0.0
        for k in range(len(src)): dx, dy = x - src[k, 0], y - src[k, 1]; d = dx * dx + dy * dy + 1e-9; q = src[k, 2] / (2 * math.pi * d); vx += q * dx; vy += q * dy
        if len(ned):
            s = 0.0; a = 0.0; b = 0.0
            for k in range(len(ned)):
                dx, dy = x - ned[k, 0], y - ned[k, 1]; L = ned[k, 4]; d = math.sqrt(dx * dx + dy * dy) + 1e-9
                if d > 9 * L: continue
                e = math.exp(-d / L); g = e * (1 + d / L); h = -e * d / (L * L); c = ned[k, 2] * dy - ned[k, 3] * dx; s += c * g; a += ned[k, 2] * g + c * h * dy / d; b += ned[k, 3] * g - c * h * dx / d
            r = math.hypot(x, y); u = (R - r) / 60; m = 0.0 if u <= 0 else 1.0 if u >= 1 else u * u * (3 - 2 * u); dm = 0.0 if u <= 0 or u >= 1 else -6 * u * (1 - u) / 60; vx += m * a + s * dm * y / (r + 1e-9); vy += m * b - s * dm * x / (r + 1e-9)
        V[i, 0] = vx; V[i, 1] = vy


def dense(p, hi=2.4, lo=.22):
    """Держим точки на границе ровно: растянулось — добавили, слиплось — убрали."""
    d = np.hypot(*np.diff(p, axis=0).T); keep = np.r_[True, d[:-1] > lo, True] if len(p) > 3 else np.ones(len(p), bool); p = p[keep]; d = np.hypot(*np.diff(p, axis=0).T); k = np.flatnonzero(d > hi)
    if not len(k): return p
    a = p[np.maximum(k - 1, 0)]; b, c = p[k], p[k + 1]; e = p[np.minimum(k + 2, len(p) - 1)]; m = np.where(((k > 0) & (k + 2 < len(p)))[:, None], (-a + 9 * b + 9 * c - e) / 16, (b + c) / 2); return np.insert(p, k + 1, m, axis=0)


def sim(_=0):
    T0 = times(); n = int(END * FPS); ang = lambda k: (0.0, 0.0, SEC)[k]; A = [None] * len(WAVES); rec = Rec(); L_ = []; N_ = []; h = 1 / (FPS * SUB); q = np.random.default_rng(3); a = q.uniform(0, SEC, 420); r = np.sqrt(q.uniform(0, 1, 420)); dust = None
    rot = lambda a: np.array([math.cos(a), math.sin(a)])
    for f in range(n):
        L_.append(np.concatenate([p.astype(np.float32) for p in A if p is not None]) if any(p is not None for p in A) else np.zeros((0, 2), np.float32)); N_.append([0 if p is None else len(p) for p in A]); rec.shot(cnt=sum((1 if WAVES[k][0] == 0 else NF) * (T0[k] + .05 < f / FPS) for k in range(len(WAVES))))
        for s in range(SUB):
            t = f / FPS + s * h; src = []; ned = []
            for k, (w, rr, rad, _c) in enumerate(WAVES):
                u = (t - T0[k]) / GROW
                if u < 0 or u >= 1: continue
                if A[k] is None:                                                 # новая капля: крошечный кружок (в одном клине из 24)
                    b = np.linspace(0, SEC, 12) if w == 0 else np.linspace(0, math.pi, 30); c = rot(ang(w)) * rr; A[k] = 2.0 * np.c_[np.cos(b), np.sin(b)] if w == 0 else c + 2.0 * (np.c_[np.cos(b), np.sin(b)] if w == 1 else np.c_[np.cos(SEC - b), np.sin(SEC - b)])
                Q = math.pi * rad * rad / GROW * 6 * u * (1 - u)
                for j in range(1 if w == 0 else NF): c = rot(ang(w) + 2 * SEC * j) * rr; src.append((c[0], c[1], Q))
            for ax, r0, r1, t0, d, wd in PULLS:
                u = (t - t0) / d
                if 0 <= u < 1: e = u * u * (3 - 2 * u); v = (r1 - r0) * 6 * u * (1 - u) / d; r_ = r0 + (r1 - r0) * e; [ned.append((*(rot(b) * r_), *(rot(b) * v), wd)) for j in range(NF) for b in ((2 * SEC * j + ax * SEC,) if ax in (0.0, 1.0) else (2 * SEC * j + ax * SEC, 2 * SEC * j - ax * SEC))]
            if not src and not ned: continue
            src, ned = np.array(src, float).reshape(-1, 3), np.array(ned, float).reshape(-1, 5)
            for k, p in enumerate(A):
                if p is None: continue
                V = np.empty_like(p); flow(p, src, ned, 0.0, R, V); m = p + V * h / 2; flow(m, src, ned, 0.0, R, V); p = p + V * h; A[k] = dense(p)
    rec.save(16, L=np.concatenate(L_), N=np.array(N_), T0=T0); a = np.array(N_).sum(1); print("точек в кадре, самое большее", a.max(), "капли падают до", round(T0[-1], 2))


@njit(cache=True)
def edges(acc, P, st, H_, W_):
    """Площадь под каждым отрезком (со знаком) — после накопления по строке это точное покрытие пикселя."""
    for s in range(len(st) - 1):
        a, b = st[s], st[s + 1]
        for i in range(a, b):
            j = i + 1 if i + 1 < b else a; x0, y0, x1, y1 = P[i, 0], P[i, 1], P[j, 0], P[j, 1]
            if y0 == y1: continue
            d_ = 1.0
            if y0 > y1: x0, y0, x1, y1 = x1, y1, x0, y0; d_ = -1.0
            k = (x1 - x0) / (y1 - y0); x = x0 - y0 * k if y0 < 0 else x0
            for y in range(max(0, int(y0)), min(H_, int(math.ceil(y1)))):
                dy = min(y + 1.0, y1) - max(float(y), y0); xn = x + k * dy; d = dy * d_; u, v = (x, xn) if x < xn else (xn, x); u = min(max(u, 0.0), W_ - 2.0); v = min(max(v, 0.0), W_ - 2.0); uf = math.floor(u); ui = int(uf); vc = math.ceil(v); vi = int(vc)
                if vi <= ui + 1: m = .5 * (u + v) - uf; acc[y, ui] += d - d * m; acc[y, ui + 1] += d * m
                else:
                    z = 1 / (v - u); f0 = u - uf; a0 = .5 * z * (1 - f0) ** 2; f1 = v - vc + 1; am = .5 * z * f1 * f1; acc[y, ui] += d * a0
                    if vi == ui + 2: acc[y, ui + 1] += d * (1 - a0 - am)
                    else:
                        a1 = z * (1.5 - f0); acc[y, ui + 1] += d * (a1 - a0)
                        for q in range(ui + 2, vi - 1): acc[y, q] += d * z
                        a2 = a1 + (vi - ui - 3) * z; acc[y, vi - 1] += d * (1 - a2 - am)
                    acc[y, vi] += d * am
                x = xn


@njit(cache=True)
def paint(img, acc, c):
    for y in range(img.shape[0]):
        s = 0.0
        for x in range(img.shape[1]):
            s += acc[y, x]; a = abs(s)
            if a > .002: a = 1.0 if a > 1 else a; img[y, x, 0] += (c[0] - img[y, x, 0]) * a; img[y, x, 1] += (c[1] - img[y, x, 1]) * a; img[y, x, 2] += (c[2] - img[y, x, 2]) * a


@njit(cache=True)
def ripple(img, c, r0, amp, wide=30.0, step=10.0):
    """Круги по воде: кольцо волны радиуса r0 чуть преломляет рисунок и даёт блик."""
    h, w = img.shape[:2]; o = img.copy()
    for y in range(h):
        for x in range(w):
            dx, dy = x + .5 - c, y + .5 - c; r = math.hypot(dx, dy); q = (r - r0) / wide
            if abs(q) > 2.6 or r < 1: continue
            g = math.exp(-q * q); d = amp * math.sin((r - r0) / step) * g; sx, sy = x + dx / r * d, y + dy / r * d; ix, iy = int(math.floor(sx)), int(math.floor(sy))
            if 0 <= ix < w - 1 and 0 <= iy < h - 1:
                fx, fy = sx - ix, sy - iy; k = max(0.0, math.cos((r - r0) / step)) * g * amp * 5.0
                for j in range(3): img[y, x, j] = (o[iy, ix, j] * (1 - fx) + o[iy, ix + 1, j] * fx) * (1 - fy) + (o[iy + 1, ix, j] * (1 - fx) + o[iy + 1, ix + 1, j] * fx) * fy + k


def copies(p, w):
    """Клин 15° → весь круг: повороты и отражения. → точки, начала контуров."""
    out = []; st = [0]
    if w == 0:
        for j in range(NF):
            for q in (p, p[::-1] * (1, -1)):
                a = 2 * SEC * (j + (0 if q is p else 1)); c, s = math.cos(a), math.sin(a); out.append(np.c_[q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c])
        return np.concatenate(out), np.array([0, sum(map(len, out))])
    if w == 2: c, s = math.cos(2 * SEC), math.sin(2 * SEC); m = np.c_[p[:, 0] * c + p[:, 1] * s, p[:, 0] * s - p[:, 1] * c][::-1]
    else: m = p[::-1] * (1, -1)
    p = np.concatenate([p, m])
    for j in range(NF): a = 2 * SEC * j; c, s = math.cos(a), math.sin(a); out.append(np.c_[p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c]); st.append(st[-1] + len(p))
    return np.concatenate(out), np.array(st)


class Scene(Fast):
    NO = 16; ROWS = [[("120 DROPS OF INK.", WHITE)], [("4 STROKES.", WHITE)], [("WHAT WILL", WHITE)], [("IT BECOME?", RED)]]; LABEL = "DROPS"; SIZE = 78; EVERY = 2

    def setup(s): z = s.z; s.o = np.r_[0, np.cumsum(z["N"].sum(1))]; s.last(DROP[-1] + .45, "PEACOCK FEATHERS!")

    def draw(s, f, i, t):
        z = s.z; N = z["N"][i]; A = np.split(z["L"][s.o[i]:s.o[i + 1]].astype(float), np.cumsum(N)[:-1]); e = int(R + 14); x0, y0 = int(CX) - e, int(CY) - e; img = np.zeros((2 * e, 2 * e, 3), np.float32); img[:] = (6, 10, 18)
        for k, p in enumerate(A):
            if len(p) < 3: continue
            q, st = copies(p, WAVES[k][0]); acc = np.zeros((2 * e, 2 * e + 2), np.float32); edges(acc, q + e, st, 2 * e, 2 * e + 2); paint(img, acc, np.array(WAVES[k][3], np.float32))
        for k, (w, *_q) in enumerate(WAVES):
            u = t - T_[k]; big = k == len(WAVES) - 1
            if w == 0 and .02 < u < (R / 430 if big else .8): ripple(img, float(e), (430.0 if big else 520.0) * u, (5.0 if big else 2.4) * (1 - u / (1.5 if big else .8)) ** .8)
            if big and R / 430 <= u: r_ = max(4.0, 2 * R - 430.0 * u); ripple(img, float(e), r_, min(4.2, 1.45 * math.sqrt(R / r_)))      # волна отразилась от края и сходится обратно в середину
        yy, xx = np.ogrid[:2 * e, :2 * e]; m = np.clip(R + .5 - np.hypot(xx + .5 - e, yy + .5 - e), 0, 1)[..., None]; a, b = max(0, y0), min(H, y0 + 2 * e); v = slice(a - y0, b - y0); f[a:b, x0:x0 + 2 * e] = f[a:b, x0:x0 + 2 * e] * (1 - m[v]) + img[v] * m[v]; circle(f, CX, CY, R, 8.0, np.array(WHITE, float))
        for k, (w, rr, rad, c) in enumerate(WAVES):                              # капля коснулась воды: блик и тонкий круг по поверхности
            u = t - T_[k]
            if -.10 < u < .45:
                for j in range(1 if w == 0 else NF):
                    b = (0.0, 0.0, SEC)[w] + 2 * SEC * j; x, y = CX + rr * math.cos(b), CY + rr * math.sin(b); q = max(0.0, u) / .45; u < 0 and dot(f, x, y, 5 + 60 * -u, (255, 255, 255), .75 * (1 + u / .10)); u >= 0 and dot(f, x, y, (rad * 1.05 + 26) * (1 - (1 - q) ** 2.4) + 2, (255, 255, 255), .55 * (1 - q) ** 1.6, (rad * 1.05 + 26) * (1 - (1 - q) ** 2.4))
        for ax, r0, r1, t0, d, wd in PULLS:                                      # иглы: светлая точка и тонкий обод
            u = (t - t0) / d; k = float(np.clip((u + .16) / .10, 0, 1) * np.clip((1.12 - u) / .10, 0, 1))
            if k <= 0: continue
            u = min(1.0, max(0.0, u)); r_ = r0 + (r1 - r0) * u * u * (3 - 2 * u)
            for j in range(NF):
                for b in ((2 * SEC * j + ax * SEC,) if ax in (0.0, 1.0) else (2 * SEC * j + ax * SEC, 2 * SEC * j - ax * SEC)): x, y = CX + r_ * math.cos(b), CY + r_ * math.sin(b); dot(f, x, y, 9.0, (0, 0, 0), .45 * k); dot(f, x, y, 6.5, (236, 240, 250), k); dot(f, x - 1.5, y - 1.5, 2.6, (255, 255, 255), k)


PAIRS = [(0, 2.0), (0, 6.0), (0, 10.0), (0, 13.0), (0, 18.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
