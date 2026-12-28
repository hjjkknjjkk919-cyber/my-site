"""Твёрдые тела на плоскости: выпуклые многоугольники, удары, трение, стопки (последовательные импульсы с памятью, как в движках игр).
Координаты экранные (y вниз). Тело: центр масс P, угол A, скорость V, вращение W; вершины L — вокруг центра масс, обход так, что (dy, −dx) смотрит наружу."""
import math
import numpy as np
from numba import njit

MV = 12                                                                              # вершин не больше


def hull(q, m):
    """Контур (x вправо, y вверх, ноль — где удобно) и масса → вершины вокруг центра масс, их число, 1/масса, 1/момент, центр масс."""
    q = np.asarray(q, float) * (1, -1); x, y = q.T; x1, y1 = np.roll(x, -1), np.roll(y, -1); c = x * y1 - x1 * y; S = c.sum() / 2
    if S < 0: q = q[::-1]; x, y = q.T; x1, y1 = np.roll(x, -1), np.roll(y, -1); c = x * y1 - x1 * y; S = -S
    g = np.array([((x + x1) * c).sum(), ((y + y1) * c).sum()]) / (6 * S); L = q - g; x, y = L.T; x1, y1 = np.roll(x, -1), np.roll(y, -1); I = m / S * ((x * y1 - x1 * y) * (x * x + x * x1 + x1 * x1 + y * y + y * y1 + y1 * y1)).sum() / 12
    o = np.zeros((MV, 2)); o[:len(L)] = L; return o, len(L), (1 / m if m else 0.0), (1 / I if m else 0.0), g * (1, -1)


@njit(cache=True)
def _sep(A, na, C, nb):
    best, e = -1e18, 0
    for i in range(na):
        x1, y1 = A[i]; x2, y2 = A[(i + 1) % na]; nx, ny = y2 - y1, x1 - x2; l = math.hypot(nx, ny); nx /= l; ny /= l; m = 1e18
        for k in range(nb): m = min(m, (C[k, 0] - x1) * nx + (C[k, 1] - y1) * ny)
        if m > best: best, e = m, i
    return best, e


@njit(cache=True)
def _touch(A, na, C, nb, out, gap):
    """Точки касания двух многоугольников → сколько (до двух); строка: x, y, нормаль от A к C, зазор, метка."""
    s1, e1 = _sep(A, na, C, nb)
    if s1 > gap: return 0
    s2, e2 = _sep(C, nb, A, na)
    if s2 > gap: return 0
    flip = s2 > s1 + .02 * abs(s1) + .15; R, nr, I, ni, e = (C, nb, A, na, e2) if flip else (A, na, C, nb, e1); x1, y1 = R[e]; x2, y2 = R[(e + 1) % nr]; tx, ty = x2 - x1, y2 - y1; l = math.hypot(tx, ty); tx /= l; ty /= l; nx, ny = ty, -tx; b = 0; m = 1e18
    for k in range(ni):
        ux, uy = I[(k + 1) % ni, 1] - I[k, 1], I[k, 0] - I[(k + 1) % ni, 0]; q = (ux * nx + uy * ny) / math.hypot(ux, uy)
        if q < m: m, b = q, k
    p, q = I[b].copy(), I[(b + 1) % ni].copy(); a0, a1 = (p[0] - x1) * tx + (p[1] - y1) * ty, (q[0] - x1) * tx + (q[1] - y1) * ty; d = a1 - a0
    for lo in (0.0, l):
        s = 1.0 if lo == 0.0 else -1.0
        if (a0 - lo) * s < 0 and (a1 - lo) * s < 0: return 0
        if abs(d) > 1e-9:
            if (a0 - lo) * s < 0: u = (lo - a0) / d; p = p + (q - p) * u; a0 = lo; d = a1 - a0
            elif (a1 - lo) * s < 0: u = (lo - a0) / d; q = p + (q - p) * u; a1 = lo; d = a1 - a0
    n = 0
    for j in range(2):
        v = p if j == 0 else q; g = (v[0] - x1) * nx + (v[1] - y1) * ny
        if g <= gap: out[n, 0] = v[0]; out[n, 1] = v[1]; out[n, 2] = -nx if flip else nx; out[n, 3] = -ny if flip else ny; out[n, 4] = g; out[n, 5] = (100 if flip else 0) + e * 40000 + b * 200 + j; n += 1
    return n


@njit(cache=True)
def step(P, A, V, W, im, iI, L, nv, on, F, T, G, h, mu, rest, old, nold, its=40):
    """Шаг h. F, T — внешние силы и моменты (пружины). old — касания прошлого шага (i, j, метка, толчок, трение). → касания (i, j, x, y, толчок, скорость удара), сколько."""
    n = len(P); VV = np.zeros((n, MV, 2)); BB = np.zeros((n, 4))
    for b in range(n):
        if not on[b]: continue
        if im[b] > 0: V[b, 0] += F[b, 0] * im[b] * h; V[b, 1] += (F[b, 1] * im[b] + G) * h; W[b] += T[b] * iI[b] * h
        c, s = math.cos(A[b]), math.sin(A[b]); BB[b] = (1e18, 1e18, -1e18, -1e18)
        for k in range(nv[b]): x, y = L[b, k]; X, Y = P[b, 0] + x * c - y * s, P[b, 1] + x * s + y * c; VV[b, k, 0] = X; VV[b, k, 1] = Y; BB[b, 0] = min(BB[b, 0], X); BB[b, 1] = min(BB[b, 1], Y); BB[b, 2] = max(BB[b, 2], X); BB[b, 3] = max(BB[b, 3], Y)
    C = np.zeros((n * n * 2, 16)); m = 0; o = np.zeros((2, 6))
    for i in range(n):
        for j in range(i + 1, n):
            if not (on[i] and on[j]) or im[i] + im[j] == 0 or BB[i, 0] > BB[j, 2] + 1 or BB[j, 0] > BB[i, 2] + 1 or BB[i, 1] > BB[j, 3] + 1 or BB[j, 1] > BB[i, 3] + 1: continue
            for q in range(_touch(VV[i], nv[i], VV[j], nv[j], o, .4)):
                x, y, nx, ny, g, key = o[q]; r1x, r1y, r2x, r2y = x - P[i, 0], y - P[i, 1], x - P[j, 0], y - P[j, 1]; a1, a2 = r1x * ny - r1y * nx, r2x * ny - r2y * nx; b1, b2 = r1x * nx + r1y * ny, r2x * nx + r2y * ny
                vn = (V[j, 0] - W[j] * r2y - V[i, 0] + W[i] * r1y) * nx + (V[j, 1] + W[j] * r2x - V[i, 1] - W[i] * r1x) * ny; e = rest * -vn if vn < -90 else 0.0
                C[m, 0] = i; C[m, 1] = j; C[m, 2] = nx; C[m, 3] = ny; C[m, 4] = r1x; C[m, 5] = r1y; C[m, 6] = r2x; C[m, 7] = r2y; C[m, 8] = 1 / (im[i] + im[j] + a1 * a1 * iI[i] + a2 * a2 * iI[j]); C[m, 9] = 1 / (im[i] + im[j] + b1 * b1 * iI[i] + b2 * b2 * iI[j]); C[m, 10] = max(e, min(240.0, max(0.0, -g - .25) * .16 / h)) if g < 0 else max(e, -g / h if e == 0 else e); C[m, 11] = 0; C[m, 12] = 0; C[m, 13] = key; C[m, 14] = vn; C[m, 15] = g
                for k in range(nold):
                    if old[k, 0] == i and old[k, 1] == j and old[k, 2] == key: C[m, 11] = old[k, 3]; C[m, 12] = old[k, 4]; break
                m += 1
    for k in range(m):
        i, j = int(C[k, 0]), int(C[k, 1]); nx, ny = C[k, 2], C[k, 3]; jx, jy = nx * C[k, 11] - ny * C[k, 12], ny * C[k, 11] + nx * C[k, 12]
        V[i, 0] -= jx * im[i]; V[i, 1] -= jy * im[i]; W[i] -= (C[k, 4] * jy - C[k, 5] * jx) * iI[i]; V[j, 0] += jx * im[j]; V[j, 1] += jy * im[j]; W[j] += (C[k, 6] * jy - C[k, 7] * jx) * iI[j]
    for _ in range(its):
        for k in range(m):
            i, j = int(C[k, 0]), int(C[k, 1]); nx, ny, r1x, r1y, r2x, r2y = C[k, 2:8]
            dx, dy = V[j, 0] - W[j] * r2y - V[i, 0] + W[i] * r1y, V[j, 1] + W[j] * r2x - V[i, 1] - W[i] * r1x; bias = C[k, 10]
            if C[k, 15] > 0 and C[k, 14] >= -90: bias = -C[k, 15] / h                     # ещё не коснулись: даём долететь ровно до касания
            p = max(0.0, C[k, 11] + C[k, 8] * (bias - dx * nx - dy * ny)); d = p - C[k, 11]; C[k, 11] = p; jx, jy = nx * d, ny * d
            V[i, 0] -= jx * im[i]; V[i, 1] -= jy * im[i]; W[i] -= (r1x * jy - r1y * jx) * iI[i]; V[j, 0] += jx * im[j]; V[j, 1] += jy * im[j]; W[j] += (r2x * jy - r2y * jx) * iI[j]
            dx, dy = V[j, 0] - W[j] * r2y - V[i, 0] + W[i] * r1y, V[j, 1] + W[j] * r2x - V[i, 1] - W[i] * r1x; tx, ty = -ny, nx; lim = mu * C[k, 11]; p = min(lim, max(-lim, C[k, 12] - C[k, 9] * (dx * tx + dy * ty))); d = p - C[k, 12]; C[k, 12] = p; jx, jy = tx * d, ty * d
            V[i, 0] -= jx * im[i]; V[i, 1] -= jy * im[i]; W[i] -= (r1x * jy - r1y * jx) * iI[i]; V[j, 0] += jx * im[j]; V[j, 1] += jy * im[j]; W[j] += (r2x * jy - r2y * jx) * iI[j]
    for b in range(n):
        if on[b] and im[b] > 0: P[b, 0] += V[b, 0] * h; P[b, 1] += V[b, 1] * h; A[b] += W[b] * h
    k = min(m, len(old))
    for q in range(k): old[q, 0] = C[q, 0]; old[q, 1] = C[q, 1]; old[q, 2] = C[q, 13]; old[q, 3] = C[q, 11]; old[q, 4] = C[q, 12]; old[q, 5] = C[q, 14]; old[q, 6] = P[int(C[q, 0]), 0] + C[q, 4]; old[q, 7] = P[int(C[q, 0]), 1] + C[q, 5]
    return k
