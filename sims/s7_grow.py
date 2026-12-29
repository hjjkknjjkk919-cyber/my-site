"""s2d07, сцена 1, версия 3 «Удильщик растёт и плавает». Слова 28.12.2026: «какие-то сухие движения для первой хук-механики, может как-то модернизируй твою прошлую, типо с увеличением рыбы»;
«пусть рыба плавает в границах круга иногда. и при укусе тряска»: пока рыба маленькая, она дважды выплывает из угла и гоняется за шарами внутри круга (класс Swim), потом занимает угол и остаётся; каждый укус трясёт круг (Scene.shake).
Рыба сидит на том же месте в левом нижнем углу круга, но начинает маленькой и с каждым укусом становится больше. Цикл: вдох (поток воды тянет шары в рот) → рывок и хруст → из каждого шара два → рыба надувается → выдох.
Поток — настоящее течение к раскрытому рту: оно огибает челюсть (уравнение Лапласа в круге без рыбы). Шары держит рисунок рыбы: поле расстояний для каждого угла челюсти, повёрнутое и растянутое вместе с рыбой.
python3 s7_grow.py sim [зерно] | sheet [сек…] | still сек… | check | render"""
import hashlib, math, sys, time
import cv2
import numpy as np
from numba import njit
from PIL import Image
import angler as A
import inkpaint as K
import s3_base as B
from s3_base import CX, CY, FPS, H, R, W

OUT = B.HERE / "out" / "s2d07"; SIM = OUT / "s01h.npz"; N = 9670; SUB = 4; G = 1500.0
J0, J1 = -9, 23; QX, QY, NX, NY, Q = -1.85, -1.15, 784, 684, R / 2                # поле расстояний: окно в единицах рыбы, точек на единицу
AX, AY = -.707, .707; PX, PY = CX + AX * R, CY + AY * R                           # якорь на линии круга: рыба растёт от него и никуда не уходит
SHUT, STUCK = 21.0, 9.0; S0 = .42; GROW = 22                                      # рот сомкнут / набит до отказа; первый размер; за сколько укусов дорастёт
START, V0 = (CX + .17 * R, CY - .39 * R), (-480.0, 500.0)      # первый шар летит по дуге: первый кадр = левая половина обложки (радужный след только на обложке, слова 28.12)
wide = lambda s: -8.0 + 5.0 * float(K.ss(.72, 1.0, s)); size = lambda k: S0 + (1 - S0) * min(k / GROW, 1)
EX, EY, ER = -.808, .067, 1.50                                                   # круг, в который помещается вся рыба с хвостом и удочкой (единицы рыбы): по нему видно, что она целиком внутри
MOVES = {1: (1, 0, 1.2, 0), 2: (-1, .3, 1.35, -46), 3: (1, .45, 1.35, -46), 4: (1, 0, 1, 0), 5: (1, 0, 1, 0), 6: (0, .6, 1, -46)}      # после укуса k: куда плыть и смотреть (1 вправо, −1 влево, 0 домой в угол головой вперёд), сколько секунд добавить до следующего укуса, во сколько раз сильнее выдох, насколько задрать голову на выдохе


def table():
    """Поле расстояний до тела рыбы (плюс — свободно) и маска рта для каждого угла челюсти, в единицах рыбы."""
    key = hashlib.md5(b"".join((B.HERE / q).read_bytes() for q in ("angler.py", "inkpaint.py")) + f"{J0}{J1}{QX}{QY}{NX}{NY}".encode()).hexdigest(); f = OUT / "s01g_sdf.npz"
    if f.exists():
        z = np.load(f)
        if str(z["key"]) == key: return z["T"], z["M"]
    u = int(R); L = A.layers(u); T, M = [], []; c = (-QX * R, -QY * R)
    for j in range(J0, J1 + 1):
        m = np.zeros((NY * 2, NX * 2, 3), np.float32); [A.stamp(m, A.RIG.bend(L[k], u, j, 0)[..., 3:].repeat(4, 2), u, c, R) for k in ("skin", "far")]; b = (m[..., 0] > 128).astype(np.uint8)
        d = cv2.distanceTransform(1 - b, cv2.DIST_L2, 5) - cv2.distanceTransform(b, cv2.DIST_L2, 5); T.append((d - .5 * np.sign(d))[::2, ::2].astype(np.float32))
        a = math.radians(-j); e = A.LO - A.HINGE; lo = np.stack([e[:, 0] * math.cos(a) - e[:, 1] * math.sin(a), e[:, 0] * math.sin(a) + e[:, 1] * math.cos(a)], 1) + A.HINGE; q = np.zeros((NY * 2, NX * 2), np.uint8); cv2.fillPoly(q, [np.round(np.vstack([A.UP, lo[::-1]]) * R + c).astype(np.int32)], 1); M.append(q[::2, ::2])
    T, M = np.stack(T), np.stack(M); np.savez(f, T=T, M=M, key=key); return T, M


@njit(cache=True)
def local(x, y, p):
    """Экран → единицы рыбы. p: размер, cos, sin наклона, сдвиг x y, растяжение, куда смотрит (1 вправо, −1 влево, между ними поворот), плывёт ли (0 в углу, 1 внутри круга)."""
    u, v = x - PX - p[3], y - PY - p[4]; return EX + (AX + (p[1] * u + p[2] * v) / (p[0] * (1 + p[5]) * R) - EX) / p[6], AY + (p[1] * v - p[2] * u) / (p[0] * (1 - p[5]) * R)


@njit(cache=True)
def sd(T, j, x, y, p):
    """Расстояние до рыбы на экране и направление от неё."""
    X, Y = local(x, y, p); ox, oy = (X - QX) * Q, (Y - QY) * Q; u = min(max(ox, 0.0), NX - 2.001); v = min(max(oy, 0.0), NY - 2.001); ox, oy = (ox - u) * p[6] * R / Q, (oy - v) * R / Q; k, i = int(u), int(v); fu, fv = u - k, v - i; j = min(max(j - J0, 0.0), J1 - J0 - .001); a = int(j); fa = j - a; g = 1 - fa
    c0 = g * T[a, i, k] + fa * T[a + 1, i, k]; c1 = g * T[a, i, k + 1] + fa * T[a + 1, i, k + 1]; c2 = g * T[a, i + 1, k] + fa * T[a + 1, i + 1, k]; c3 = g * T[a, i + 1, k + 1] + fa * T[a + 1, i + 1, k + 1]
    d = (c0 * (1 - fu) + c1 * fu) * (1 - fv) + (c2 * (1 - fu) + c3 * fu) * fv; gx = ((c1 - c0) * (1 - fv) + (c3 - c2) * fv) / (1 + p[5]) / p[6]; gy = ((c2 - c0) * (1 - fu) + (c3 - c1) * fu) / (1 - p[5]); q = math.sqrt(gx * gx + gy * gy) + 1e-9; gx /= q; gy /= q; d = d / max(1.0, q) if abs(p[6]) < .98 else d; d += math.sqrt(ox * ox + oy * oy); return d * p[0], p[1] * gx - p[2] * gy, p[2] * gx + p[1] * gy


def cells(M, j, P, p):
    """Маска рта (или любая таблица) в точках экрана."""
    X, Y = local(P[:, 0], P[:, 1], p); k = int(round(min(max(j, J0), J1))) - J0; return M[k, ((Y - QY) * Q).astype(int).clip(0, NY - 1), ((X - QX) * Q).astype(int).clip(0, NX - 1)]


pose = lambda s, g=0.0, dx=0.0, dy=0.0, e=0.0, m=1.0, w=0.0: np.array([s, math.cos(math.radians(g)), math.sin(math.radians(g)), dx, dy, e, m, w])
FG, FS = 4, 256; FX0, FY0 = CX - FS * FG / 2, CY - FS * FG / 2; SL = np.linspace(.36, 1.04, 9)      # сетка потока: клетка 4 точки, девять размеров рыбы


@njit(cache=True)
def laplace(ok, f, its, w=1.93):
    n = ok.shape[0]; p = np.zeros((n, n))
    for it in range(its):
        for c in range(2):
            for y in range(1, n - 1):
                for x in range(1 + (y + c) % 2, n - 1, 2):
                    if ok[y, x]:
                        s = 0.0; k = 0
                        if ok[y, x - 1]: s += p[y, x - 1]; k += 1
                        if ok[y, x + 1]: s += p[y, x + 1]; k += 1
                        if ok[y - 1, x]: s += p[y - 1, x]; k += 1
                        if ok[y + 1, x]: s += p[y + 1, x]; k += 1
                        if k: p[y, x] += w * ((s - f[y, x]) / k - p[y, x])
    return p


def stream():
    """Течение к раскрытому рту для девяти размеров рыбы: направление и сила 0…1 (у губ 1, вдали слабее)."""
    T, M = table(); key = hashlib.md5(T[::4, ::16, ::16].tobytes() + f"{SL}{AX}{AY}v4".encode()).hexdigest(); f = OUT / "s01g_flow.npz"
    if f.exists():
        z = np.load(f)
        if str(z["key"]) == key: return z["U"]
    y, x = np.mgrid[0:FS, 0:FS]; P = np.stack([x.ravel() * FG + FG / 2 + FX0, y.ravel() * FG + FG / 2 + FY0], 1); U = []
    for s in SL:
        p, j = pose(s), wide(s); d = np.array([sd(T, j, float(a), float(b), p)[0] for a, b in P]).reshape(FS, FS); ok = (np.hypot(P[:, 0] - CX, P[:, 1] - CY).reshape(FS, FS) < R) & (d > 0); n, lab = cv2.connectedComponents(ok.astype(np.uint8), connectivity=4); X, Y = local(P[:, 0], P[:, 1], p); m = (cells(M, j, P, p) > 0).reshape(FS, FS) & ok; deep = m & (X.reshape(FS, FS) < -.02); ok &= lab == np.bincount(lab[deep]).argmax(); deep &= ok; src = np.where(ok & ~m, 1.0, 0.0); src /= src.sum(); src -= deep / deep.sum()
        q = laplace(ok, src, 2600); gx, gy = np.zeros((FS, FS)), np.zeros((FS, FS))
        for g, ax in ((gx, 1), (gy, 0)): a, b = np.roll(q, -1, ax), np.roll(q, 1, ax); oa, ob = np.roll(ok, -1, ax), np.roll(ok, 1, ax); g[:] = np.where(ok, (np.where(oa, a - q, 0) + np.where(ob, q - b, 0)) / np.maximum(1, oa * 1 + ob * 1), 0)
        v = np.hypot(gx, gy); ref = np.percentile(v[m & ~deep], 60); z = np.clip(v / ref, 0, 1) ** .42; u = np.stack([gx, gy], -1) / (v[..., None] + 1e-12) * z[..., None] * ok[..., None]; U.append(cv2.GaussianBlur(u.astype(np.float32), (0, 0), 1.2))
    U = np.stack(U); np.savez(f, U=U, key=key); return U


@njit(cache=True)
def flow(U, x, y, s):
    a = min(max((s - SL[0]) / (SL[1] - SL[0]), 0.0), len(SL) - 1.001); k = int(a); fa = a - k; u = min(max((x - FX0) / FG - .5, 0.0), FS - 1.001); v = min(max((y - FY0) / FG - .5, 0.0), FS - 1.001); i, j = int(v), int(u); fv, fu = v - i, u - j; ox = oy = 0.0
    for c in range(2):
        for d in range(2):
            for e in range(2): w = (fa if c else 1 - fa) * (fv if d else 1 - fv) * (fu if e else 1 - fu); ox += w * U[k + c, i + d, j + e, 0]; oy += w * U[k + c, i + d, j + e, 1]
    return ox, oy


FN, FC = 320, .026; FA, FB = -.20 - FN * FC / 2, .10 - FN * FC / 2                      # вода вокруг плывущей рыбы: клетка .026 единицы рыбы, окно ±4


def free():
    """Течение ко рту в открытой воде, без стенок круга: одно на любой размер, в единицах рыбы. С ним рыба собирает и те шары, что лежат под подбородком."""
    T, M = table(); key = hashlib.md5(T[::4, ::16, ::16].tobytes() + f"{FN}{FC}v1".encode()).hexdigest(); f = OUT / "s01g_free.npz"
    if f.exists():
        z = np.load(f)
        if str(z["key"]) == key: return z["U"]
    y, x = np.mgrid[0:FN, 0:FN]; X, Y = FA + (x + .5) * FC, FB + (y + .5) * FC; j = wide(.5); P = np.stack([PX + (X.ravel() - AX) * R, PY + (Y.ravel() - AY) * R], 1); p = pose(1.0); inside = ((X - QX) * Q >= 0) & ((X - QX) * Q < NX - 1) & ((Y - QY) * Q >= 0) & ((Y - QY) * Q < NY - 1); d = np.array([sd(T, j, float(a), float(b), p)[0] for a, b in P]).reshape(FN, FN); d = np.where(inside, d, 99); m = (cells(M, j, P, p) > 0).reshape(FN, FN) & inside & (d > 0); ok = (d > 0) & (np.hypot(X + .2, Y - .1) < 4.0); n, lab = cv2.connectedComponents(ok.astype(np.uint8), connectivity=4); deep = m & (X < -.02); ok &= lab == np.bincount(lab[deep]).argmax(); deep &= ok; src = np.where(ok & ~m, 1.0, 0.0); src /= src.sum(); src -= deep / deep.sum(); q = laplace(ok, src, 3400, 1.96); gx, gy = np.zeros((FN, FN)), np.zeros((FN, FN))
    for g, ax in ((gx, 1), (gy, 0)): a, b = np.roll(q, -1, ax), np.roll(q, 1, ax); oa, ob = np.roll(ok, -1, ax), np.roll(ok, 1, ax); g[:] = np.where(ok, (np.where(oa, a - q, 0) + np.where(ob, q - b, 0)) / np.maximum(1, oa * 1 + ob * 1), 0)
    v = np.hypot(gx, gy); z = np.clip(v / np.percentile(v[m & ~deep], 60), 0, 1) ** .36; U = cv2.GaussianBlur((np.stack([gx, gy], -1) / (v[..., None] + 1e-12) * z[..., None] * ok[..., None]).astype(np.float32), (0, 0), 1.2); np.savez(f, U=U, key=key); return U


WATER = None
def water():
    global WATER
    if WATER is None: WATER = free()
    return WATER


@njit(cache=True)
def flowp(U, F, x, y, p):
    """Течение, где бы рыба ни была: точка → место относительно рыбы → готовое поле (угол или открытая вода) → обратно на экран."""
    X, Y = local(x, y, p); w = p[7]; fx = fy = 0.0
    if w < 1: fx, fy = flow(U, PX + (X - AX) * p[0] * R, PY + (Y - AY) * p[0] * R, p[0]); fx *= 1 - w; fy *= 1 - w
    if w > 0:
        u, v = (X - FA) / FC - .5, (Y - FB) / FC - .5
        if 0 <= u < FN - 1.001 and 0 <= v < FN - 1.001:
            i, j = int(v), int(u); a, b = v - i, u - j
            for c in range(2):
                for d in range(2): q = w * (a if c else 1 - a) * (b if d else 1 - b); fx += q * F[i + c, j + d, 0]; fy += q * F[i + c, j + d, 1]
    fx *= p[6]; return p[1] * fx - p[2] * fy, p[2] * fx + p[1] * fy


@njit(cache=True)
def step(T, U, F, P, V, Rr, st, n, a0, a1, p0, p1, h, t, bounce, damp, its, hits, nh, g, amp, kf):
    """Подшаг: тяжесть и поток, шары не перекрываются, круг держит снаружи, рыба изнутри; челюсть и вся рыба идут из одного положения в другое и толкают шары собой."""
    X = P[:n].copy(); rm = 0.0
    for i in range(n): rm = max(rm, Rr[i])
    cell = 2 * rm * 1.02; x0, y0 = CX - R - 8, CY - R - 8; nx = int((2 * R + 16) / cell) + 2; ny = nx; kd = np.zeros(n, np.int64); wx, wy = np.zeros(n), np.zeros(n); p = p1.copy()
    for i in range(n):
        V[i, 1] += g * h
        if amp != 0:
            fx, fy = flowp(U, F, P[i, 0], P[i, 1], p1); m = math.sqrt(fx * fx + fy * fy); ux, uy = fx * amp - V[i, 0], fy * amp - V[i, 1]
            if (ux * fx + uy * fy) * amp > 0: q = min(1.0, 3.5 * m) * kf * h; V[i, 0] += ux * q; V[i, 1] += uy * q      # поток разгоняет, но не тормозит того, кто летит быстрее
        P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
    head = np.full(nx * ny, -1); nxt = np.full(n, -1)
    for i in range(n): c = min(nx - 1, max(0, int((P[i, 0] - x0) / cell))) + nx * min(ny - 1, max(0, int((P[i, 1] - y0) / cell))); nxt[i] = head[c]; head[c] = i
    for it in range(its):
        for i in range(n):
            cx, cy = min(nx - 1, max(0, int((P[i, 0] - x0) / cell))), min(ny - 1, max(0, int((P[i, 1] - y0) / cell)))
            for gy in range(max(0, cy - 1), min(ny, cy + 2)):
                for gx in range(max(0, cx - 1), min(nx, cx + 2)):
                    j = head[gx + nx * gy]
                    while j >= 0:
                        if j > i:
                            dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = Rr[i] + Rr[j]; d2 = dx * dx + dy * dy
                            if d2 < s * s: d = math.sqrt(d2) + 1e-6; q = min(.22 * rm, .5 * (s - d)) / d; P[i, 0] -= dx * q; P[i, 1] -= dy * q; P[j, 0] += dx * q; P[j, 1] += dy * q
                        j = nxt[j]
        w = (it + 1) / its; a = a0 + (a1 - a0) * w
        for k in range(8): p[k] = p0[k] + (p1[k] - p0[k]) * w
        for i in range(n):
            d, gx_, gy_ = sd(T, a, P[i, 0], P[i, 1], p); e = Rr[i] - d
            if e > 0: q = min(e, 3.4); P[i, 0] += gx_ * q; P[i, 1] += gy_ * q; kd[i] = 2; wx[i], wy[i] = gx_, gy_
            dx, dy = P[i, 0] - CX, P[i, 1] - CY; d = math.hypot(dx, dy); lim = R - Rr[i] - 1
            if d > lim: P[i, 0] = CX + dx / d * lim; P[i, 1] = CY + dy / d * lim; kd[i] = 1; wx[i], wy[i] = -dx / d, -dy / d
    for i in range(n):
        dx, dy = P[i, 0] - X[i, 0], P[i, 1] - X[i, 1]; d = math.hypot(dx, dy)
        if d > 9.0: P[i, 0] = X[i, 0] + dx / d * 9.0; P[i, 1] = X[i, 1] + dy / d * 9.0      # не дальше 36 точек за кадр: никто не прыгает
        vx, vy = V[i, 0], V[i, 1]; V[i, 0] = (P[i, 0] - X[i, 0]) / h * damp; V[i, 1] = (P[i, 1] - X[i, 1]) / h * damp
        if kd[i]:
            vn = -(vx * wx[i] + vy * wy[i])
            if vn > 80:
                V[i, 0] += wx[i] * vn * bounce; V[i, 1] += wy[i] * vn * bounce
                if st[i] == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], vn, kd[i], i; nh += 1
            st[i] = 6
        elif st[i] > 0: st[i] -= 1
    return nh


@njit(cache=True)
def fore(P, V, n, r, dt):
    """Куда укатятся шары за dt секунд, если рыба их не тронет: тяжесть и стенка круга."""
    X, U = P[:n].copy(), V[:n].copy(); h = 1 / 240
    for _ in range(int(dt / h)):
        for i in range(n):
            U[i, 1] += G * h; X[i, 0] += U[i, 0] * h; X[i, 1] += U[i, 1] * h; dx, dy = X[i, 0] - CX, X[i, 1] - CY; d = math.hypot(dx, dy)
            if d > R - r:
                dx, dy = dx / d, dy / d; v = U[i, 0] * dx + U[i, 1] * dy; X[i, 0], X[i, 1] = CX + dx * (R - r), CY + dy * (R - r)
                if v > 0: U[i, 0] -= 1.5 * v * dx; U[i, 1] -= 1.5 * v * dy
    return X


class Spring:
    def __init__(s, x, hz, z): s.x, s.v, s.to, s.w, s.z = x, 0.0, x, 2 * math.pi * hz, z
    def go(s, h): s.v += (s.w ** 2 * (s.to - s.x) - 2 * s.z * s.w * s.v) * h; s.x += s.v * h; return s.x


class Swim:
    """Куда плывёт рыба. Место задано серединой круга, в который она помещается; угол — её дом: там сдвиг ноль, и всё как раньше."""
    def __init__(s): s.b = None; s.u0 = 0.0; s.t0, s.t1 = -9.0, -8.0; s.a = None; s.m1 = 1.0; s.fl = []; s.c = None; s.w = s.aim = 0.0; s.v = np.zeros(2); s.lean = Spring(0, 1.7, .8)
    def home(s, z, g): c, q = math.cos(math.radians(g)), math.sin(math.radians(g)); a, b = (EX - AX) * z * R, (EY - AY) * z * R; return np.array([PX + c * a - q * b, PY + q * a + c * b])
    def go(s, t0, t1, b, m, aim=0.0): s.aim = aim; s.a = None if s.b is None and s.t1 < t0 else s.c.copy(); s.b = b; s.t0, s.t1 = t0, t1; m = [(t0, float(m))] if b is not None else [(t0, -1.0), (t1 - FLIP - .02, 1.0)]; s.fl += [f for i, f in enumerate(m) if f[1] != (m[i - 1][1] if i else s.m1)]; s.m1 = m[-1][1]
    def turn(s, t):
        m = 1.0
        for t0, v in s.fl: m += (v - m) * float(K.ss(0, 1, (t - t0) / FLIP))
        return m if abs(m) > .16 else math.copysign(.16, m if m else s.m1)
    def at(s, t, z, g, h):
        w = min(1.0, max(0.0, (t - s.t0) / (s.t1 - s.t0))); w = w ** 3 * (10 - 15 * w + 6 * w * w); H_ = s.home(z, g); a, b = H_ if s.a is None else s.a, H_ if s.b is None else s.b; c = a + (b - a) * w; s.w = (0 if s.a is None else 1 - w) + (0 if s.b is None else w); s.v = (c - s.c) / h if s.c is not None else np.zeros(2); s.c = c; return c - H_
    def tilt(s, h): s.lean.to = float(np.clip(s.aim + math.degrees(math.atan2(s.v[1], abs(s.v[0]) + 170)) * .30, -28, 28)); return s.lean.go(h)


def aim(P, V, n, r, dt, z, m):
    """Куда встать, чтобы шары оказались перед ртом: место середины рыбы внутри круга и наклон головы."""
    q = np.median(fore(P, V, n, r, max(0.0, dt)), 0); b = q - np.array([(.30 - EX) * m, .12 - EY]) * z * R - (CX, CY); d = math.hypot(*b); b = np.array([CX, CY]) + b * min(1, (R * (1 - ER * z) - 14) / max(d, 1e-6)); return b, float(np.clip(math.degrees(math.atan2(q[1] - b[1], abs(q[0] - b[0]) + 60)) * .55, -24, 24))


FLIP, NARROW = .27, .46; LAST = 23; GAP = ([0, 5, 9, 14, 24], [.90, .88, .80, .74, .72]); KN = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024], [40, 35, 31, 26, 21, 17, 13.8, 11.4, 9.8, 8.6, 7.7]
TC, TH, TO, TE, TI = .10, .06, .15, .26, .34                                      # сомкнуть, прижать, открыть, выдох, вдох


def sim(seed=7, out=SIM, end=27.0, fill=.915, show=True, moves=MOVES, stop=99):
    T, M = table(); U = stream(); Fw = water(); rg = np.random.default_rng(seed); y, x = np.mgrid[0:H:2, 0:W:2]; q = np.stack([x.ravel(), y.ravel()], 1).astype(float); q = q[np.hypot(*(q - (CX, CY)).T) < R]; one = pose(1.0); fr = cells(T, STUCK, q, one) > 0; free = fr.sum() * 4; mouth = (fr & (cells(M, STUCK, q, one) > 0)).sum() * 4; RF = math.sqrt(free * fill / (math.pi * N)); kn = np.log(KN[0] + [N]), np.log(KN[1] + [RF]); rad = lambda n: float(np.exp(np.interp(math.log(n), *kn)))
    P, V = np.zeros((N, 2)), np.zeros((N, 2)); st = np.zeros(N, np.int64); born = np.full(N, -9.0); hue = np.zeros(N); hue[0] = .055; P[0], V[0] = START, V0; n = 1; r = KN[1][0]; hits = np.zeros((900000, 6)); nh = 0; h = 1 / FPS / SUB; ph = 0; tb = 0.0; nxt = .46; to = -9.0; due = []; bites = []; splits = []; F = []; ang = []; cnt = []; pos = []; amps = []; done = 0.0; k_ = 0; shut = SHUT; chase = 0
    Up = Spring(0, 2.6, .8); S, Tn, Lx, E = Spring(S0, 2.5, .36), Spring(0, 2.7, .30), Spring(0, 3.0, .34), Spring(0, 3.4, .30); a = opn = wide(S0) + 4; p = pose(S0); W_ = Swim(); plan = 0; gl = 0.0
    for fi in range(int(end * FPS)):
        for sb in range(SUB):
            t = fi / FPS + sb * h; a0 = a; p0 = p; amp = 0.0; big = K.ss(.55, 1.0, S.to)
            if ph == 0:
                pre = .16 if k_ in moves and moves[k_][0] else 0; w = float(K.ss(nxt - TI - pre, nxt - TI + .10 - pre, t)); opn = wide(S.to) + 4 * (1 - w); a += (opn - a) * (1 - math.exp(-h / .035))
                if w > 0 and n < N: amp = w * float(np.interp(n, [1, 64, 600, 3000], [1500, 1400, 950, 520])); Tn.to, Lx.to, E.to = -5.0 * (1 - .55 * big), -.030, -.030
                if t >= nxt and n < N:
                    i = cells(M, a, P[:n], p) > 0; w = i.sum()
                    if w >= min(n, 40) * .74 or t > nxt + (.55 if k_ in moves and not moves[k_][0] else .10): ph = 1; tb = t; full = min(1.0, w * math.pi * r * r / (.80 * mouth * S.x ** 2)); shut = SHUT + (STUCK + 1.5 - SHUT) * full ** 2.2; af = a; Tn.to, Lx.to, E.to = 0, 0, 0; Tn.v += 95 * (1 - .55 * big); Lx.v += 1.15 * (1 - .5 * big); E.v += .9 * (1 - .6 * big)
            if ph == 1:
                k = min(1, (t - tb) / TC); a = af + (shut - af) * k ** 1.9; amp = 500 * (1 - k) if n < 600 else 0.0
                if k >= 1:
                    ph = 2; k_ += 1; i = np.where(cells(M, a, P[:n], p) > 0)[0]; lim = N - n if k_ >= LAST else n if n < 330 else int(math.ceil((N - n) / (LAST + 1 - k_) * 1.28)); m = min(len(i), N - n, lim); i = rg.permutation(i)[:m]; o = np.argsort(-cells(T, a, P[i], p)) if m else []; i = i[o] if m else i; bites.append((t, m, a, S.x)); due = list(zip(t + np.linspace(0, .055 if m > 6 else 0, m), i)) if m else []; g = size(k_) if n + m < N else 1.0; S.v += (.62 * (1 - .74 * big)) * S.to + 1.5 * (g - S.to); S.to = g; E.v -= 1.3 * (1 - .6 * big)
            if ph == 2:
                q = t - tb - TC; chew = .13 if k_ < 9 else 0.0; a = shut - 1.4 * math.sin(math.pi * min(1, q / TH))
                if chew and q > TH: a = shut - 8.0 * math.sin(math.pi * min(1, (q - TH) / chew)) ** 2                # второй, мелкий жевок
                if q >= TH + chew: ph = 4 if n + len(due) >= N else 3; af = a; to = t
            if ph == 4: x = t - to; a = STUCK + (af - STUCK) * math.exp(-x / .06) + 1.3 * math.exp(-x / .45) * math.sin(2 * math.pi * 8 * x)                 # рот набит: пробует закрыться и не может
            if ph == 3:
                k = min(1, (t - to) / TO); a = af + (wide(S.to) + 4 - af) * (.5 - .5 * math.cos(math.pi * k));
                if k >= 1 and not due: ph = 0; nxt = tb + float(np.interp(k_, *GAP)) + moves.get(k_, (0, 0, 1, 0))[1]
            if ph in (0, 3) and k_ > plan and t > to + (.17 if moves.get(k_, (0, 0, 1, 0))[2] == 1 else .31) and k_ < LAST:                      # укус дожёван, шары разлетелись: плыть за ними или домой
                plan = k_; side, more, _, _ = moves.get(k_, (0, 0, 1, 0)); t1 = tb + float(np.interp(k_, *GAP)) + more - (.03 if side else .33); z_ = S.to; chase = 0
                if side and n < N:
                    chase = t1; b_, lean = aim(P, V, n, r, t1 - t - .10, z_, float(side)); W_.go(t, t1, b_, side, lean)
                elif W_.b is not None: W_.go(t, t1, None, 1.0)
            if sb == 0 and chase and t < chase - .12 and W_.b is not None:                        # пока плывёт, следит за шарами: куда укатятся, туда и правит
                b_, lean = aim(P, V, n, r, chase - t - .10, S.to, W_.m1); W_.b = W_.b + (b_ - W_.b) * .22; W_.aim += (lean - W_.aim) * .22
            x = (t - to - .05) / TE; up = moves.get(k_, (0, 0, 1, 0))[3]
            Up.to = up if ph in (0, 3) and -.45 < x < .9 else 0; Up.go(h)                             # плюёт вверх, через голову: шары облетают круг и приходят с другой стороны
            if 0 < x < 1 and amp == 0 and ph in (0, 3): amp = -math.sin(math.pi * x) ** .7 * float(np.interp(n, [1, 32, 200, 600, 3000], [2100, 2000, 1500, 900, 380])) * moves.get(k_, (0, 0, 1, 0))[2]      # выдох: раскушенные вылетают изо рта веером
            while due and t >= due[0][0]:                                         # раскушен: из одного шара два, сразу рядом
                _, i = due.pop(0)
                if cells(M, a, P[i:i + 1], p)[0] == 0:                             # этого уже вытолкнули изо рта: зубам достаётся другой, тот, что ещё внутри
                    o = np.where((cells(M, a, P[:n], p) > 0) & (born[:n] < tb))[0]
                    if len(o): i = int(rg.choice(o))
                g = rg.uniform(0, 2 * math.pi); e = np.array([math.cos(g), math.sin(g)]); kick = float(np.interp(n, [1, 32, 150, 400, 1500], [300, 280, 200, 120, 50])); j = n; n += 1; P[j] = P[i] + e * r * .33; P[i] = P[i] - e * r * .33; V[j] = V[i] * .3 + e * kick; V[i] = V[i] * .3 - e * kick; born[i] = born[j] = t; side, dh = rg.choice([-1, 1]), rg.uniform(.06, .16); hue[j] = (hue[i] + (side * dh if n > 16 else .07 + dh)) % 1; splits.append((t, P[i, 0], P[i, 1], k_, i, j))
                if n == N: done = t
            L = Lx.go(h); z_ = S.go(h); m_ = W_.turn(t); g = (Tn.go(h) + Up.x) * m_ + gl * (1 - min(1, abs(Up.x) / 40)); D_ = W_.at(t, z_, g, h); gl = W_.tilt(h) * m_; p = pose(z_, g, D_[0] + L * R * z_ * .80 * m_, D_[1] - L * R * z_ * .42, float(np.clip(E.go(h), -.07, .07)), m_, W_.w)
            r += (rad(n) - r) * (1 - math.exp(-h / .07)); w = np.clip((t - born[:n]) / .18, 0, 1); Rr = r * (.60 + .40 * (1 - (1 - w) ** 2))
            nh = step(T, U, Fw, P, V, Rr, st, n, a0, a, p0, p, h, t, .50 if n < 60 else .32 if n < 600 else .12, .9992 if n < 300 else .996 if not done else .97, 5 if n < 900 else 8, hits, nh, G, amp, 17.0)
        F.append((P[:n].astype(np.float32).copy(), np.round(255 * Rr / r).astype(np.uint8), r)); ang.append(a); cnt.append(n); pos.append((*p, g)); amps.append(amp)
        if (done and t > done + 1.0) or k_ > stop: break
    if stop < 99: return bites, pos
    m = [len(f[0]) for f in F]; np.savez(out, P=np.concatenate([f[0] for f in F]), w=np.concatenate([f[1] for f in F]), m=m, r=[f[2] for f in F], cnt=cnt, ang=ang, pose=np.array(pos), amp=amps, hue=hue, hits=hits[:nh], splits=np.array(splits), bites=np.array(bites), done=done)
    if show: print("место", free, "рот", mouth, "радиус в конце", round(RF, 2), "| зерно", seed, "кадров", len(F), "укусов", len(bites), "готово", round(done, 2)); print([(round(b[0], 2), int(b[1]), round(b[2], 1), round(b[3], 2), cnt[min(len(cnt) - 1, int(b[0] * FPS) + 9)]) for b in bites]); print("на 8-й секунде", cnt[min(len(cnt) - 1, 480)], "ударов", nh)


# ---------- картинка ----------
TOPS = np.array([.0, .10, .22, .42, .60, .76, .90, 1]), np.array([.0, .055, .145, .34, .50, .63, .77, .86]); LROOT = np.array([-.010, -.360]); PROOT = np.array([-1.005, .500]); LAMP = np.array([.470, -.505]); EYE = np.array(A.EYE[:2]); FAR = np.array([.098, -.300]); BLUE = np.array([196, 222, 238], np.float32); CREAM = np.array([255, 240, 206], np.float32)
RULE = ((("IT BITES ", B.WHITE), ("1.", B.RED)), (("2", B.RED), ("COME OUT.", B.WHITE)), (("HOW ", B.WHITE), ("BIG", B.RED)), (("CAN IT GET?", B.WHITE),)); DIG = B.MID


@njit(cache=True)
def maps(lut, bx, by, ux, uy, x0, y0, w, h, p, hx, hy, tail, ph, bul, eyes, sq):
    """Откуда брать точку рисунка: вся рыба повёрнута и растянута, челюсть сгибает кожу веером, хвост бьёт, бока дышат, веки щурятся."""
    mx, my = np.empty((h, w), np.float32), np.empty((h, w), np.float32)
    for y in range(h):
        for x in range(w):
            qx, qy = local(x + x0 + .5, y + y0 + .5, p)
            if qx < -.85: k = (-.85 - qx) / 1.35; qy -= tail * k * k * math.sin(ph + 2.4 * qx)
            for b in range(len(bul)):
                dx, dy = qx - bul[b, 0], qy - bul[b, 1]; r2 = (dx * dx + dy * dy) / (bul[b, 2] * bul[b, 2])
                if r2 < 6: m = 1 - bul[b, 3] * math.exp(-r2); qx = bul[b, 0] + dx * m; qy = bul[b, 1] + dy * m
            for b in range(len(eyes)):
                dx, dy = qx - eyes[b, 0], qy - eyes[b, 1]; r2 = (dx * dx + dy * dy) / (eyes[b, 2] * eyes[b, 2])
                if r2 < 6: qy = eyes[b, 1] + dy * (1 + sq * math.exp(-r2))
            dx, dy = qx - hx, qy - hy; r = math.sqrt(dx * dx + dy * dy); th = math.atan2(dy, dx) * 57.29577951; a = min(max(r * 60, 0.0), 179.999); b_ = min(max((th + 180) * 4, 0.0), 1439.999); i, j = int(a), int(b_); fa, fb = a - i, b_ - j
            g = ((lut[i, j] * (1 - fb) + lut[i, j + 1] * fb) * (1 - fa) + (lut[i + 1, j] * (1 - fb) + lut[i + 1, j + 1] * fb) * fa) / 57.29577951
            if abs(g * 57.29577951 - th) > 90: g = th / 57.29577951
            mx[y, x] = (hx + r * math.cos(g) - bx) * ux - .5; my[y, x] = (hy + r * math.sin(g) - by) * uy - .5
    return mx, my


from s7_angler import lay
matrix = lambda p: np.array([[p[1], -p[2]], [p[2], p[1]]]) @ np.diag([(1 + p[5]) * p[6], 1 - p[5]]) * p[0]
screen = lambda q, p: matrix(p) @ ((np.asarray(q, float) + ((EX - AX) / p[6] - EX, -AY)).T * R) + (np.array([[PX + p[3]], [PY + p[4]]]) if np.ndim(q) > 1 else np.array([PX + p[3], PY + p[4]]))


class Fish:
    """Рыба любого размера: слои заранее уменьшены лесенкой, поэтому маленькая такая же чёткая, как большая."""
    def __init__(s): s.u0 = 2 * int(R); s.L0 = A.layers(s.u0); s.lv = {}; g = A.RIG; ts = np.linspace(-180, 180, 1441); s.ts = ts; v = np.linspace(0, 3, 181); s.ab = np.interp(v, *g.bu) + 1.5, np.interp(v, *g.bl) - 1.5; s.low = 1 - K.ss(*g.low, ts)
    def lut(s, jaw): a, b = s.ab; ts = s.ts; return np.stack([np.interp(ts, ts + np.where(ts >= b[i], -jaw * s.low, np.where(ts <= a[i], 0, np.interp(ts, [a[i], b[i]], [0, -jaw]))), ts) for i in range(181)]).astype(np.float32)
    def level(s, z):
        k = max(0, int(round(math.log(max(z, .2)) / math.log(.9))))
        if k not in s.lv:
            if len(s.lv) > 1: s.lv.pop(next(iter(s.lv)))
            f = .9 ** k; o = {}
            for q, v in s.L0.items(): a = v.astype(np.float32); a = a if k == 0 else cv2.resize(a, (round(a.shape[1] * f), round(a.shape[0] * f)), interpolation=cv2.INTER_AREA); o[q] = np.clip(cv2.GaussianBlur(a, (0, 0), .60) + .5, 0, 255).astype(np.uint8)
            h, w = s.L0["skin"].shape[:2]; a = o["skin"]; s.lv[k] = (s.u0 * a.shape[1] / w, s.u0 * a.shape[0] / h, o)
        return s.lv[k]
    def begin(s, p, jaw, tail, ph, bul, eyes, sq):
        c = screen([(A.BOX[0], A.BOX[1]), (A.BOX[2], A.BOX[1]), (A.BOX[2], A.BOX[3]), (A.BOX[0], A.BOX[3])], p); s.p = p; s.ux, s.uy, s.L = s.level(p[0]); s.x0, s.y0 = max(0, int(c[0].min()) - 6), max(0, int(c[1].min()) - 6); s.w, s.h = min(W, int(c[0].max()) + 6) - s.x0, min(H, int(c[1].max()) + 6) - s.y0
        s.m = maps(s.lut(jaw), *A.BOX[:2], s.ux, s.uy, s.x0, s.y0, s.w, s.h, p, *A.HINGE, tail, ph, bul, eyes, sq)
    def skin(s, f, k): lay(f, cv2.remap(s.L[k], *s.m, cv2.INTER_LINEAR), s.x0, s.y0)
    def turned(s, f, k, deg, core):
        g = math.radians(-deg); m = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]]); E = matrix(s.p); o = np.array(A.BOX[:2]) + (.5 / s.ux, .5 / s.uy); core = np.asarray(core, float); t = screen(m @ (o - core) + core, s.p) - .5 - (s.x0, s.y0); lay(f, cv2.warpAffine(s.L[k], cv2.invertAffineTransform(np.hstack([E @ m * R @ np.diag([1 / s.ux, 1 / s.uy]), t[:, None]])), (s.w, s.h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP), s.x0, s.y0)


def strokes(f, S_, col):
    """Тонкие штрихи: [(x0, y0, x1, y1, толщина, сила 0…1)] одной маской."""
    if not len(S_): return
    m = np.zeros((H, W), np.uint8)
    for x0, y0, x1, y1, w, a in sorted(S_, key=lambda q: q[5]): cv2.line(m, (int(x0 * 16), int(y0 * 16)), (int(x1 * 16), int(y1 * 16)), int(255 * a), max(1, int(round(w))), cv2.LINE_AA, 4)
    y, x = np.where(m > 0)
    if len(y): a = m[y, x][:, None] / 255.0; f[y, x] = f[y, x] * (1 - a) + col * a


def glow(f, x, y, r, col, a):
    if a < .01: return
    x0, x1, y0, y1 = max(0, int(x - 3 * r)), min(W, int(x + 3 * r)), max(0, int(y - 3 * r)), min(H, int(y + 3 * r))
    if x1 > x0 and y1 > y0: yy, xx = np.mgrid[y0:y1, x0:x1]; f[y0:y1, x0:x1] += (np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (r * r)) * a)[..., None] * np.array(col, np.float32)


class Scene:
    def __init__(s):
        z = np.load(SIM); s.z = {k: z[k] for k in z.files}; s.off = np.r_[0, np.cumsum(s.z["m"])]; s.n = len(s.z["m"]); s.fish = Fish(); T, M = table(); s.M = np.stack([cv2.GaussianBlur(m.astype(np.float32), (0, 0), 5) for m in M]); s.bg = np.zeros((H, W, 3), np.float32); B.ring(s.bg); s.tx = np.zeros((H, W, 3), np.float32); y = 40; a = B.text("01", B.F2, 54, B.RED); B.over(s.tx, a, 66, y); s.tx[y + 25:y + 32, 66 + a.shape[1] + 12:66 + a.shape[1] + 66] = B.RED; y += 82
        for row in RULE:
            x = 66; ft = B.font(B.F1, 62 * 3); cap = ft.getbbox("H")[1]
            for w, col in row: a = B.text(w.strip(), B.F1, 62, col); B.over(s.tx, a, int(x + ft.getbbox(w)[0] / 3), int(y + (ft.getbbox(w)[1] - cap) / 3)); x += ft.getlength(w.strip() + " ") / 3
            y += 71
        y += 14; B.over(s.tx, B.text("BALLS", B.F2, 40, (190, 196, 210)), 66, y); s.cy = y + 58; c = np.array(s.z["cnt"], float); g = np.clip((np.log2(c) - 9.2) / 2.2, 0, 1); k = np.exp(-np.arange(40) / 9); s.mix = np.convolve(np.r_[np.zeros(39), g], k / k.sum(), "valid")
        v = s.z["cnt"].copy(); last, lc = v[0], -9; s.bump = []; b = 0.0
        for i in range(s.n):                                                    # цифры меняются не чаще раза в 3 кадра: читается, а не мельтешит
            if v[i] != last and (i - lc >= 3 or v[i] < 9): b = min(1, b + .5); last, lc = v[i], i
            else: b *= .84
            v[i] = last; s.bump.append(b)
        s.show = v; m = s.z["pose"][:, 6]; s.z["pose"][:, 6] = np.where(np.abs(m) < NARROW, np.copysign(NARROW, m), m); s.body(); s.shake(); s.tx = s.tx[:, :720]
        rg = np.random.default_rng(5); s.crumbs = []; last = (-1, 0)                                                          # крошки от раскушенных шаров
        for t, x, y, k, i, j in s.z["splits"]:
            last = (k, last[1] + 1) if last[0] == k else (k, 1)
            if last[1] > 34: continue
            for _ in range(6 if k < 6 else 2): g = rg.uniform(-math.pi * .8, .35); q = rg.uniform(180, 560); s.crumbs.append((t, x, y, q * math.cos(g), q * math.sin(g) - 90, rg.uniform(1.6, 3.6) * (1.35 if k < 6 else 1), s.z["hue"][int(i)] + rg.normal(0, .02), rg.uniform(.35, .62)))
        s.crumbs = np.array(s.crumbs);

    def shake(s):
        """Укус трясёт весь круг: удар вдоль челюстей и быстро гаснет; чем больше рыба, тем сильнее; надпись и счётчик стоят, их всегда можно прочесть."""
        s.sh = np.zeros((s.n, 2)); po = s.z["pose"]; T_ = np.arange(s.n) / FPS; e = [(b[0], 10.0 + 14.0 * b[3] ** 1.2, 1) for b in s.z["bites"] if b[1] > 0]; done = float(s.z["done"]); e += [(done + .16, 9.0, 1), (done + .36, 6.0, 1)]
        for k, (t, A_, _) in enumerate(e):
            m = float(po[min(s.n - 1, int(t * FPS)), 6]); x = T_ - t; on = (x >= 0) & (x < .7); x = x[on]; a = math.radians(-28 + 22 * (k % 3 - 1)); u = np.array([math.cos(a) * m, math.sin(a)]) * (1 if k % 2 else -1); v = np.array([-u[1], u[0]]); q = np.exp(-x / .115); s.sh[on] += A_ * (np.outer(q * np.sin(2 * np.pi * 8.5 * x), u) + .45 * np.outer(q * np.sin(2 * np.pi * 6.1 * x), v))      # начинается с нуля, как толчок: прыжок на один кадр глаз читает как брак

    def body(s):
        """Живое тело: удочка, хвост, грудной плавник, щека, веки и огонёк качаются на пружинах от каждого вдоха и укуса."""
        x = s.z["ang"]; w = np.gradient(x) * FPS; po = s.z["pose"]; amp = s.z["amp"]; hit = {int(b[0] * FPS): b for b in s.z["bites"]}; Sw, Ta, Fi, Ch, Sq, La = Spring(0, 1.55, .11), Spring(.030, 1.3, .16), Spring(0, 1.9, .13), Spring(0, 2.6, .24), Spring(0, 3.2, .42), Spring(0, 3.0, .5); Sw.v = 62; s.b = []; cen = np.array([screen((EX, EY), q[:8]) for q in po]); spd = np.hypot(np.gradient(cen[:, 0]), np.gradient(cen[:, 1])) * FPS * po[:, 7]; spd = np.convolve(np.r_[np.full(6, spd[0]), spd, np.full(6, spd[-1])], np.ones(13) / 13, "valid"); spd = np.minimum(1, spd / 430); g = np.gradient(po[:, 8]) * FPS; ph = 0.0
        for i in range(s.n):
            q = hit.get(i); big = float(K.ss(.55, 1.0, po[i, 0])); ins = max(0, amp[i]) / 1500
            if q is not None: Ta.v += 1.25 * (1 - .45 * big); Fi.v += 210 * (1 - .5 * big); Ch.v += 2.4; Sq.v += 9; La.v += 12; Sw.v -= 74 * (1 - .45 * big)
            Ta.to = .024 + .075 * float(spd[i]); Sq.to = -.22 * min(1, ins * 1.6); Ch.to = .05 * min(1, ins * 1.5)
            for _ in range(4): Sw.v += (.55 * (w[i] - (w[i - 1] if i else 0)) * FPS / 4 * .10 - .30 * g[i]) / 240; [a.go(1 / 240) for a in (Sw, Ta, Fi, Ch, Sq, La)]
            ph += 2 * math.pi * (.75 + 14 * abs(Ta.x - .024)) / FPS; s.b.append((float(np.clip(Sw.x, -13, 13)) + .7 * math.sin(2 * math.pi * .31 * i / FPS), Ta.x, ph, float(np.clip(Fi.x + 13 * spd[i] * math.sin(2 * math.pi * 2.7 * i / FPS), -24, 24)), Ch.x, float(np.clip(Sq.x, -.3, 1.1)), max(0, La.x)))
        U = stream(); rg = np.random.default_rng(9); s.dust = []; i = 0                                                         # пылинки в воде: по ним видно, куда тянет вдох
        while i < s.n:
            if amp[i] <= 0: i += 1; continue
            e = i
            while e < s.n and amp[e] > 0: e += 1
            m = 60; z_ = float(po[i, 0]); a = rg.uniform(0, 2 * math.pi, m); q = np.sqrt(rg.uniform(.02, 1, m)) * R * .96; P = np.stack([CX + q * np.cos(a), CY + q * np.sin(a)], 1); tr = [P.copy()]; T_, _ = table(); live = np.array([sd(T_, float(x[i]), float(u), float(v), po[i, :8])[0] > 6 for u, v in P])
            for f in range(i, e):
                for k in range(m): fx, fy = flowp(U, water(), P[k, 0], P[k, 1], po[f, :8]); P[k] += (fx * amp[f] / FPS * 1.05, fy * amp[f] / FPS * 1.05)
                tr.append(P.copy())
            s.dust.append((i, e, np.stack(tr), live, rg.uniform(.35, 1, m))); i = e

    def balls(s, i): a, b = s.off[i], s.off[i + 1]; return s.z["P"][a:b].astype(float), float(s.z["r"][i]) * s.z["w"][a:b] / 255.0

    def colors(s, i, p):
        hue = s.z["hue"][:len(p)]; y = np.interp((p[:, 1] - CY + R) / (2 * R * .975), *TOPS); d = (y - hue + .5) % 1 - .5; c = B.hue_rgb((hue + d * s.mix[i]) % 1).astype(np.float32); q = s.z["pose"][i][:8]; j = min(max(float(s.z["ang"][i]) - J0, 0), J1 - J0 - .001); a = int(j); m = cells(s.M, a + J0, p, q) * (1 - j + a) + cells(s.M, a + 1 + J0, p, q) * (j - a)
        X, Y = local(p[:, 0], p[:, 1], q); dim = .32 + .42 * A.ss(.30, 1.0, np.hypot(X - A.HINGE[0], Y - A.HINGE[1])); return (c * (1 - m * (1 - dim) * np.interp(len(p), [1, 64, 700], [.10, .25, 1.0]))[:, None]).astype(np.float32)                 # в глубине рта темнее: белые зубы видно сразу

    def frame(s, i):
        f = s.bg.copy(); t = i / FPS; jaw = float(s.z["ang"][i]); p = s.z["pose"][i][:8]; sway, tail, ph, fin, cheek, sq, la = s.b[i]; z = p[0]; F = s.fish
        F.begin(p, jaw, tail, ph, np.array([[-1.12, .22, .46, .055 * cheek * 6], [-.86, .44, .24, cheek * 1.1]]), np.array([[*EYE, .150], [*FAR, .105]]), sq); F.skin(f, "back"); F.skin(f, "inside")
        for a, e, tr, ok, br in s.dust:                                          # струи вдоха: короткие штрихи по течению
            if a <= i <= e:
                k = i - a; k0 = max(0, k - 4); fade = min(1, (k + 1) / 6) * min(1, (e - i + 2) / 6); v = np.hypot(*(tr[k] - tr[k0]).T); strokes(f, [(*tr[k0][q], *tr[k][q], 2.0, .62 * fade * br[q]) for q in range(len(ok)) if ok[q] and v[q] > 5], BLUE)
        q, r = s.balls(i); B.splat(f, q[:, 0], q[:, 1], r, s.colors(i, q))
        c = s.crumbs; te = t + 1 / FPS; c = c[(c[:, 0] <= te) & (te - c[:, 0] < c[:, 7])]
        if len(c): x = (te - c[:, 0])[:, None]; q = c[:, 1:3] + c[:, 3:5] * x + np.array([0, .5 * G]) * x * x; B.splat(f, q[:, 0], q[:, 1], c[:, 5] * (1 - (x[:, 0] / c[:, 7]) ** 2), B.hue_rgb(c[:, 6] % 1))
        F.skin(f, "far"); lx, ly = s.lamp(p, sway); F.turned(f, "lure", sway, LROOT); glow(f, lx, ly, 92 * z ** .8, (255, 186, 84), .50 * min(1.2, la)); F.skin(f, "skin"); F.turned(f, "paw", 3.2 * math.sin(2 * math.pi * .42 * t + .8) + fin, PROOT); F.turned(f, "low", jaw, A.HINGE); F.turned(f, "up", 0.0, A.HINGE)
        for e, k in ((EYE, 1), (FAR, .7)): x, y = screen(e, p); glow(f, x, y, 62 * z * k, (255, 176, 40), .34 * min(1.2, la))
        for b in s.z["bites"]:                                                   # штрихи удара у сомкнутых губ
            d = i - b[0] * FPS
            if 0 <= d < 7 and b[1] > 0:
                g = d / 7; c0 = screen((.36, .10), p); big = p[0] ** .7; o = []
                for k, a in enumerate((-96, -70, -46, -22, 2, 27)): L = (92 if k % 2 else 64) * big; u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); u[0] *= math.copysign(1, p[6]); a0, a1 = 46 * big + L * g ** .6 * .9, 46 * big + L * (g ** .5 * .75 + .45); o.append((*(c0 + u * min(a0, a1)), *(c0 + u * a1), 6.5 * big * (1 - g) + 1, 1 - g ** 2))
                strokes(f, o, CREAM)
        dx, dy = s.sh[i]
        if abs(dx) + abs(dy) > .05: f = cv2.warpAffine(f, np.array([[1, 0, dx], [0, 1, dy]], np.float64), (W, H), flags=cv2.INTER_LINEAR)
        k = s.tx.shape[1]; f[:, :k] = np.where(f[:, :k].max(2, keepdims=True) > 14, f[:, :k], np.maximum(f[:, :k], s.tx))
        a = B.Hud.num(int(s.show[i]), int(DIG + 2 * round(DIG * .05 * s.bump[i]))); B.over(f, a, 66, int(s.cy + (B.Hud.num(int(s.show[i]), DIG).shape[0] - a.shape[0]) * .5)); return f

    def lamp(s, p, sway): g = math.radians(-sway); m = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]]); return screen(m @ (LAMP - LROOT) + LROOT, p)


def check():
    """Барьер сцены: никто не прыгает, шары рождаются только во рту, все внутри круга и снаружи рыбы, рыба сидит на своём месте и с каждым укусом больше, в конце ровно N шаров (9 670, слова 29.12.2026: «цыфру давай сделаем 9670») и полный размер."""
    T, M = table(); z = np.load(SIM); z = {k: z[k] for k in z.files}; off = np.r_[0, np.cumsum(z["m"])]; F = len(z["m"]); jump = out_ = 0.0; deep = []; bad = []; s = z["splits"]; po = z["pose"]
    for f in range(1, F):
        n = z["m"][f - 1]; a, b = z["P"][off[f - 1]:off[f - 1] + n], z["P"][off[f]:off[f + 1]]; new = np.unique(s[(s[:, 0] > (f - 1.5) / FPS) & (s[:, 0] < (f + 1.5) / FPS)][:, 4:6].astype(int)); d = np.hypot(*(b[:n] - a).T); d[new[new < n]] = 0; jump = max(jump, float(d.max())); rr = z["r"][f] * z["w"][off[f]:off[f + 1]] / 255.0; out_ = max(out_, float((np.hypot(b[:, 0] - CX, b[:, 1] - CY) + rr).max() - R))
        if f % 4 == 0: p = po[f][:8]; e = rr - np.array([sd(T, float(z["ang"][f]), float(x), float(y), p)[0] for x, y in b.astype(float)]); X, Y = local(b[:, 0].astype(float), b[:, 1].astype(float), p); chin = (Y > .80) & (np.hypot(b[:, 0] - CX, b[:, 1] - CY) + rr > R - 3); deep.append((float(np.where(chin, 0, e).max()), float((np.where(chin, 0, e) > 4).mean()), f))      # под подбородком между рыбой и кругом тесно: там шар лежит за челюстью
    # родился во рту или у самых губ: за миг хруста рыба уже сдвинулась
    k = np.minimum((s[:, 0] * FPS + 1e-6).astype(int), F - 1); D = np.stack([cv2.distanceTransform(1 - m, cv2.DIST_L2, 3) for m in M]) * 2; born = np.mean([cells(D, float(z["ang"][a]), q[None].astype(float), po[a][:8])[0] * po[a][0] < 12 for a, q in zip(k, s[:, 1:3])]); c = z["cnt"]; bt = z["bites"]; grow = np.diff(bt[:, 3]); move = float(np.abs(po[po[:, 7] == 0, 3:5]).max()); ce = np.array([screen((EX, EY), q[:8]) for q in po]); out2 = float((np.hypot(ce[:, 0] - CX, ce[:, 1] - CY) + ER * po[:, 0] * R - R)[po[:, 7] == 1].max()); swim = float((po[:, 7] > 0).mean() * F / FPS); path = float(np.hypot(*np.diff(ce, axis=0).T).max()); turns = int((np.diff(np.sign(po[:, 6])) != 0).sum()); worst = max(deep)
    print(dict(прыжок_за_кадр=round(jump, 1), за_круг=round(out_, 1), в_рыбу=round(worst[0], 1), доля_глубже4=round(max(q[1] for q in deep), 4), кадр=worst[2], родились_во_рту=round(float(born), 3), число=int(c[-1]), размер=(round(float(bt[0, 3]), 2), round(float(po[-1, 0]), 3)), рост_за_укус=(round(float(grow.min()), 3), round(float(grow.max()), 3)), сдвиг=round(move, 1), плывёт_с=round(swim, 1), разворотов=turns, рыба_за_круг=round(out2, 1), рыба_за_кадр=round(path, 1), наклон=(round(float(po[:, 8].min()), 1), round(float(po[:, 8].max()), 1)), секунд=round(F / FPS, 2)))
    for n, ok in (("прыжок", jump <= 37), ("вылез за круг", out_ < 2), ("залез в рыбу", max(q[1] for q in deep) < .01), ("родился не во рту", born > .99), ("число", c[-1] == N and (np.diff(c) >= 0).all()), ("рыба ушла с места", move < 24), ("плывёт за кругом", out2 < 18), ("почти не плавает", swim > 5 and turns >= 2), ("не растёт", grow.min() > -.004 and abs(po[-1, 0] - 1) < .01), ("длина", 17 <= F / FPS <= 23)): ok or bad.append(n)
    print("барьер:", bad or "пройден"); return bad


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); t0 = time.time(); c = sys.argv[1]
    if c == "sim": stream(); sim(*[int(v) for v in sys.argv[2:3]], **({"out": OUT / f"s01h_{sys.argv[2]}.npz"} if len(sys.argv) > 3 else {}))      # третье слово try: прогон кладётся в отдельный файл
    if c == "sheet":
        S = Scene(); ts = [float(v) for v in sys.argv[2:]] or list(np.linspace(0, S.n / FPS - .02, 12)); w, h = 480, 270; im = Image.new("RGB", (w * 3, h * math.ceil(len(ts) / 3)))
        for a, t in enumerate(ts): im.paste(Image.fromarray(np.clip(S.frame(min(S.n - 1, int(t * FPS))), 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), (a % 3 * w, a // 3 * h))
        im.save(OUT / "s01h_sheet.jpg", quality=80)
    if c == "still":
        S = Scene(); [Image.fromarray(np.clip(S.frame(min(S.n - 1, int(float(t) * FPS))), 0, 255).astype(np.uint8)).save(OUT / f"s01h_{float(t):05.2f}.jpg", quality=92) for t in sys.argv[2:]]
    if c == "check": sys.exit(bool(check()))
    if c == "render": S = Scene(); B.render(S, OUT / "s01h_master.mp4", S.n)
    print(c, round(time.time() - t0, 1), "с")
