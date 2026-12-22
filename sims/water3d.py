"""Настоящая 3D-вода: частицы и сетка (FLIP) в numba. Коробочка с открытым верхом, шарики — подвижные препятствия (доли граней),
несжимаемость — давлением (сопряжённые градиенты с MIC(0) по блокам), поверхность — сглаженный уровень по частицам → сетка треугольников.
Water(nx, ny, nz, dx, R, rim=…).fill(level, balls) → step(dt, balls0, balls1) → mesh(balls). Выше края (rim) стенок нет: вода уходит наружу
(esc) и дальше живёт каплями (Drops): летят, стекают по внешнему стеклу, сливаются, падают на пол и оставляют лужу."""
import math
import numpy as np
from numba import njit, prange

GR = 9.81; SL = 4                                               # ширина полосы по x: чётные и нечётные полосы считаются по очереди, без гонок


@njit(cache=True)
def bucket(x, dx, ns, w, order, start):
    """Частицы по полосам ширины w ячеек."""
    start[:] = 0; n = x.shape[0]; q = 1 / (dx * w)
    for p in range(n): start[min(ns - 1, int(x[p, 0] * q)) + 1] += 1
    for s in range(ns): start[s + 1] += start[s]
    f = start[:-1].copy()
    for p in range(n): s = min(ns - 1, int(x[p, 0] * q)); order[f[s]] = p; f[s] += 1


@njit(cache=True)
def resort(x, v, dx, nx, ny, nz):
    """Полная сортировка по ячейкам (для скорости памяти), раз в несколько шагов."""
    n = x.shape[0]; c = np.empty(n, np.int64); h = np.zeros(nx * ny * nz + 1, np.int64); q = 1 / dx
    for p in range(n): c[p] = (min(nx - 1, int(x[p, 0] * q)) * ny + min(ny - 1, int(x[p, 1] * q))) * nz + min(nz - 1, int(x[p, 2] * q)); h[c[p] + 1] += 1
    for i in range(nx * ny * nz): h[i + 1] += h[i]
    X = np.empty_like(x); V = np.empty_like(v)
    for p in range(n):
        j = h[c[p]]; h[c[p]] += 1
        for a in range(3): X[j, a] = x[p, a]; V[j, a] = v[p, a]
    return X, V


@njit(parallel=True, cache=True, fastmath=True)
def p2g(x, v, order, start, ns, dx, U, WU, cnt):
    """Скорости частиц → на грани сетки (U[c] — составляющая c), cnt — частиц в ячейке."""
    q = np.float32(1 / dx); nx, ny, nz = cnt.shape
    for i in prange(nx + 1): U[:, i] = 0; WU[:, i] = 0
    cnt[:] = 0
    for col in range(2):
        for s2 in prange((ns + 1) // 2):
            s = 2 * s2 + col
            if s >= ns: continue
            for m in range(start[s], start[s + 1]):
                p = order[m]; X = x[p, 0] * q; Y = x[p, 1] * q; Z = x[p, 2] * q; cnt[min(nx - 1, int(X)), min(ny - 1, int(Y)), min(nz - 1, int(Z))] += 1
                for c in range(3):
                    a = X - (0.0 if c == 0 else .5); b = Y - (0.0 if c == 1 else .5); d = Z - (0.0 if c == 2 else .5); i = math.floor(a); j = math.floor(b); k = math.floor(d); fa = a - i; fb = b - j; fd = d - k; vv = v[p, c]
                    for ii in range(2):
                        I = i + ii
                        if I < 0 or I > nx: continue
                        wa = fa if ii else 1 - fa
                        for jj in range(2):
                            J = j + jj
                            if J < 0 or J > ny: continue
                            wb = wa * (fb if jj else 1 - fb)
                            for kk in range(2):
                                K = k + kk
                                if K < 0 or K > nz: continue
                                w = wb * (fd if kk else 1 - fd); U[c, I, J, K] += w * vv; WU[c, I, J, K] += w
    for i in prange(nx + 1):
        for c in range(3):
            for j in range(ny + 1):
                for k in range(nz + 1):
                    if WU[c, i, j, k] > 1e-5: U[c, i, j, k] /= WU[c, i, j, k]
                    else: U[c, i, j, k] = 0


@njit(cache=True, fastmath=True)
def solids(B, BV, RR, dx, A, S, CV, own, kr):
    """Открытая доля каждой грани A и скорость препятствия S; CV — открытая доля ячейки; own — какие шарики задевают ячейку; kr — ячейка, где кончаются стенки."""
    _, nx, ny, nz = A.shape; nx -= 1; ny -= 1; nz -= 1; A[:] = 1; S[:] = 0; CV[:] = 1; own[:] = -1; q = 1 / dx
    for b in range(B.shape[0]):
        R = RR[b]; e = R + 1.2 * dx
        i0, i1 = max(0, int((B[b, 0] - e) * q)), min(nx, int((B[b, 0] + e) * q) + 1); j0, j1 = max(0, int((B[b, 1] - e) * q)), min(ny, int((B[b, 1] + e) * q) + 1); k0, k1 = max(0, int((B[b, 2] - e) * q)), min(nz, int((B[b, 2] + e) * q) + 1)
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                for k in range(k0, k1 + 1):
                    for c in range(4):
                        X = (i + (0.0 if c == 0 else .5)) * dx - B[b, 0]; Y = (j + (0.0 if c == 1 else .5)) * dx - B[b, 1]; Z = (k + (0.0 if c == 2 else .5)) * dx - B[b, 2]; f = .5 + (math.sqrt(X * X + Y * Y + Z * Z) - R) * q
                        if c == 3 and f < 1.4 and i < nx and j < ny and k < nz:
                            for m in range(3):
                                if own[i, j, k, m] < 0: own[i, j, k, m] = b; break
                        if f < 1:
                            f = max(0.0, f)
                            if c == 3:
                                if i < nx and j < ny and k < nz: CV[i, j, k] = min(CV[i, j, k], f)
                            elif f < A[c, i, j, k]: A[c, i, j, k] = f if f > .04 else 0.0; S[c, i, j, k] = BV[b, c]
    for b in range(B.shape[0]):
        e = RR[b] + 1.2 * dx; i0, i1 = max(0, int((B[b, 0] - e) * q)), min(nx, int((B[b, 0] + e) * q) + 1); j0, j1 = max(0, int((B[b, 1] - e) * q)), min(ny, int((B[b, 1] + e) * q) + 1); k0, k1 = max(0, int((B[b, 2] - e) * q)), min(nz, int((B[b, 2] + e) * q) + 1)
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                for k in range(k0, k1 + 1):
                    for c in range(3):
                        if 0 < A[c, i, j, k] < 1:
                            I = i - (c == 0); J = j - (c == 1); K = k - (c == 2)
                            if (i < nx and j < ny and k < nz and CV[i, j, k] <= .02) or (I >= 0 and J >= 0 and K >= 0 and I < nx and J < ny and K < nz and CV[I, J, K] <= .02): A[c, i, j, k] = 0
    A[0, 0, :, :kr] = 0; A[0, nx, :, :kr] = 0; A[1, :, 0, :kr] = 0; A[1, :, ny, :kr] = 0; A[2, :, :, 0] = 0
    S[0, 0, :, :kr] = 0; S[0, nx, :, :kr] = 0; S[1, :, 0, :kr] = 0; S[1, :, ny, :kr] = 0; S[2, :, :, 0] = 0


@njit(cache=True)
def number(cnt, CV, idx, kr):
    n = 0; nx, ny, nz = cnt.shape
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                g = cnt[i, j, k] > 0 and CV[i, j, k] > .02
                if not g and CV[i, j, k] > .02:                                                        # маленькая пустота внутри воды (или щель у шарика) — тоже вода: пустые ячейки с нулевым давлением засасывают воду
                    up = False
                    for h in range(k + 1, min(nz, k + 4)):
                        if cnt[i, j, h] > 0 or CV[i, j, h] < .3: up = True; break
                    if up: g = (k < kr if i == 0 else cnt[i - 1, j, k] > 0 or CV[i - 1, j, k] < .3) + (k < kr if i == nx - 1 else cnt[i + 1, j, k] > 0 or CV[i + 1, j, k] < .3) + (k < kr if j == 0 else cnt[i, j - 1, k] > 0 or CV[i, j - 1, k] < .3) + (k < kr if j == ny - 1 else cnt[i, j + 1, k] > 0 or CV[i, j + 1, k] < .3) + (k == 0 or cnt[i, j, k - 1] > 0 or CV[i, j, k - 1] < .3) + (k + 1 < nz and (cnt[i, j, k + 1] > 0 or CV[i, j, k + 1] < .3)) >= 4
                if g: idx[i, j, k] = n; n += 1
                else: idx[i, j, k] = -1
    return n


@njit(parallel=True, cache=True, fastmath=True)
def system(idx, n, U, cnt, A, S, CV, dx, dt, ppc, NB_, CO, DG, RH, cells):
    """Уравнение давления: соседи NB_, коэффициенты CO, диагональ DG, правая часть RH (расхождение + поправка на слипшиеся частицы)."""
    nx, ny, nz = idx.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                c = idx[i, j, k]
                if c < 0: continue
                cells[c, 0] = i; cells[c, 1] = j; cells[c, 2] = k; dg = 0.0; dv = 0.0
                for f in range(6):
                    a = f // 2; up = f % 2; I = i + (up if a == 0 else 0); J = j + (up if a == 1 else 0); K = k + (up if a == 2 else 0); o = A[a, I, J, K]; dv += (o * U[a, I, J, K] + (1 - o) * S[a, I, J, K]) * (1 if up else -1); d = 1 if up else -1; I = i + (d if a == 0 else 0); J = j + (d if a == 1 else 0); K = k + (d if a == 2 else 0); m = -1
                    if 0 <= I < nx and 0 <= J < ny and 0 <= K < nz: m = idx[I, J, K]
                    NB_[c, f] = m; CO[c, f] = o if m >= 0 else 0.0; dg += o
                rho = 0.0; ex = 0.0; air = False                                                       # плотность частиц вокруг (3×3×3) против ожидаемой: вода не пухнет и не тает
                for ii in range(max(0, i - 1), min(nx, i + 2)):
                    for jj in range(max(0, j - 1), min(ny, j + 2)):
                        for kk in range(max(0, k - 1), min(nz, k + 2)):
                            w = (2 if ii == i else 1) * (2 if jj == j else 1) * (2 if kk == k else 1); rho += w * cnt[ii, jj, kk]; ex += w * CV[ii, jj, kk]
                            if idx[ii, jj, kk] < 0 and CV[ii, jj, kk] > .3: air = True
                src = 0.0
                if ex > 16: r = rho / (ppc * ex) - 1; src = (min(.5, max(-.5, r)) if not air else min(.5, max(0.0, r))) * dx / dt * .12
                DG[c] = max(dg, 1e-3); RH[c] = -dv + src


@njit(parallel=True, cache=True, fastmath=True)
def mic(NB_, CO, DG, bl, pre):
    """Неполное разложение MIC(0), каждый блок — свой поток."""
    for B in prange(len(bl) - 1):
        lo, hi = bl[B], bl[B + 1]
        for c in range(lo, hi):
            e = DG[c]; g = DG[c]
            for f in (0, 2, 4):
                j = NB_[c, f]
                if j >= lo:
                    a = CO[c, f] * pre[j]; o = 0.0
                    for f2 in (1, 3, 5):
                        if f2 != f + 1 and NB_[j, f2] >= 0 and NB_[j, f2] < hi: o = o + CO[j, f2]
                    e = e - a * a - .97 * CO[c, f] * o * pre[j] * pre[j]
            pre[c] = 1 / math.sqrt(e if e > .25 * g else g)


@njit(parallel=True, cache=True, fastmath=True)
def smooth(NB_, CO, bl, pre, r, q, z):
    for B in prange(len(bl) - 1):
        lo, hi = bl[B], bl[B + 1]
        for c in range(lo, hi):
            t = r[c]
            for f in (0, 2, 4):
                j = NB_[c, f]
                if j >= lo: t = t + CO[c, f] * pre[j] * q[j]
            q[c] = t * pre[c]
        for c in range(hi - 1, lo - 1, -1):
            t = q[c]
            for f in (1, 3, 5):
                j = NB_[c, f]
                if j >= 0 and j < hi: t = t + CO[c, f] * pre[c] * z[j]
            z[c] = t * pre[c]


@njit(parallel=True, cache=True, fastmath=True)
def mul(NB_, CO, DG, s, q):
    for c in prange(len(s)):
        a = DG[c] * s[c]
        for f in range(6):
            j = NB_[c, f]
            if j >= 0: a = a - CO[c, f] * s[j]
        q[c] = a


@njit(parallel=True, cache=True, fastmath=True)
def dot(a, b):
    o = 0.0
    for c in prange(len(a)): o += a[c] * b[c]
    return o


@njit(parallel=True, cache=True, fastmath=True)
def axpy(y, a, x, b):
    """y = a·x + b·y"""
    for c in prange(len(y)): y[c] = a * x[c] + b * y[c]


def solve(n, NB_, CO, DG, b, x, nb_, tol, itmax):
    """Сопряжённые градиенты с MIC(0) по блокам."""
    bl = np.array([n * i // nb_ for i in range(nb_ + 1)]); pre, r, q, z, s = (np.zeros(n) for _ in range(5)); mic(NB_, CO, DG, bl, pre); mul(NB_, CO, DG, x, r); axpy(r, 1.0, b, -1.0); lim = n * tol * tol; rz = 1.0                    # точность — в единицах скорости: иначе быстрые шарики «заслоняют» вес воды и она оседает
    for it in range(itmax):
        if dot(r, r) < lim: break
        smooth(NB_, CO, bl, pre, r, q, z); rn = dot(r, z); axpy(s, 1.0, z, rn / rz if it else 0.0); rz = rn; mul(NB_, CO, DG, s, q); al = rz / dot(s, q); axpy(x, al, s, 1.0); axpy(r, -al, q, 1.0)
    return it


@njit(parallel=True, cache=True, fastmath=True)
def project(idx, p, U, A, S, ok):
    """Скорости после давления; ok — где они известны."""
    nx, ny, nz = idx.shape
    for i in prange(nx + 1):
        for j in range(ny + 1):
            for k in range(nz + 1):
                for c in range(3):
                    ok[c, i, j, k] = 0
                    if (c != 0 and i == nx) or (c != 1 and j == ny) or (c != 2 and k == nz): continue
                    if A[c, i, j, k] == 0: U[c, i, j, k] = S[c, i, j, k]; ok[c, i, j, k] = 1; continue
                    a = idx[i, j, k] if i < nx and j < ny and k < nz else -1; I = i - (c == 0); J = j - (c == 1); K = k - (c == 2); b = idx[I, J, K] if I >= 0 and J >= 0 and K >= 0 else -1
                    if a >= 0 or b >= 0: U[c, i, j, k] -= (p[a] if a >= 0 else 0.0) - (p[b] if b >= 0 else 0.0); ok[c, i, j, k] = 1


@njit(parallel=True, cache=True, fastmath=True)
def spread(U, ok, V, ok2):
    """Продолжить скорости на один слой наружу."""
    _, nx, ny, nz = U.shape
    for i in prange(nx):
        for c in range(3):
            for j in range(ny):
                for k in range(nz):
                    V[c, i, j, k] = U[c, i, j, k]; ok2[c, i, j, k] = ok[c, i, j, k]
                    if ok[c, i, j, k]: continue
                    s = 0.0; n = 0
                    if i > 0 and ok[c, i - 1, j, k]: s += U[c, i - 1, j, k]; n += 1
                    if i < nx - 1 and ok[c, i + 1, j, k]: s += U[c, i + 1, j, k]; n += 1
                    if j > 0 and ok[c, i, j - 1, k]: s += U[c, i, j - 1, k]; n += 1
                    if j < ny - 1 and ok[c, i, j + 1, k]: s += U[c, i, j + 1, k]; n += 1
                    if k > 0 and ok[c, i, j, k - 1]: s += U[c, i, j, k - 1]; n += 1
                    if k < nz - 1 and ok[c, i, j, k + 1]: s += U[c, i, j, k + 1]; n += 1
                    if n: V[c, i, j, k] = s / n; ok2[c, i, j, k] = 1


@njit(fastmath=True, inline="always")
def at(U, c, X, Y, Z):
    a = X - (0.0 if c == 0 else .5); b = Y - (0.0 if c == 1 else .5); d = Z - (0.0 if c == 2 else .5); _, nx, ny, nz = U.shape
    a = min(max(a, 0.0), nx - 1.001 - (c != 0)); b = min(max(b, 0.0), ny - 1.001 - (c != 1)); d = min(max(d, 0.0), nz - 1.001 - (c != 2)); i = int(a); j = int(b); k = int(d); fa = a - i; fb = b - j; fd = d - k
    return ((U[c, i, j, k] * (1 - fd) + U[c, i, j, k + 1] * fd) * (1 - fb) + (U[c, i, j + 1, k] * (1 - fd) + U[c, i, j + 1, k + 1] * fd) * fb) * (1 - fa) + ((U[c, i + 1, j, k] * (1 - fd) + U[c, i + 1, j, k + 1] * fd) * (1 - fb) + (U[c, i + 1, j + 1, k] * (1 - fd) + U[c, i + 1, j + 1, k + 1] * fd) * fb) * fa


@njit(parallel=True, cache=True, fastmath=True)
def g2p(x, v, U, D, dx, dt, flip, B, BV, RR, own, LX, LY, LZ, LR):
    """Скорость с сетки (FLIP), перенос частиц (второй порядок), выталкивание из шариков и стенок; выше края LR — свободный выход наружу."""
    q = 1 / dx; e = .02 * dx; nx, ny, nz, _ = own.shape
    for p in prange(x.shape[0]):
        X, Y, Z = x[p, 0], x[p, 1], x[p, 2]; z0 = Z
        for c in range(3): a = at(U, c, X * q, Y * q, Z * q); v[p, c] = a * (1 - flip) + (v[p, c] + at(D, c, X * q, Y * q, Z * q)) * flip
        hx = X + .5 * dt * at(U, 0, X * q, Y * q, Z * q); hy = Y + .5 * dt * at(U, 1, X * q, Y * q, Z * q); hz = Z + .5 * dt * at(U, 2, X * q, Y * q, Z * q)
        X += dt * at(U, 0, hx * q, hy * q, hz * q); Y += dt * at(U, 1, hx * q, hy * q, hz * q); Z += dt * at(U, 2, hx * q, hy * q, hz * q)
        i = min(nx - 1, max(0, int(X * q))); j = min(ny - 1, max(0, int(Y * q))); k = min(nz - 1, max(0, int(Z * q)))
        for m in range(3):
            b = own[i, j, k, m]
            if b < 0: break
            ax = X - B[b, 0]; ay = Y - B[b, 1]; az = Z - B[b, 2]; d2 = ax * ax + ay * ay + az * az; R = RR[b]
            if d2 < R * R and d2 > 1e-12:
                d = math.sqrt(d2); ax /= d; ay /= d; az /= d; X = B[b, 0] + ax * (R + e); Y = B[b, 1] + ay * (R + e); Z = B[b, 2] + az * (R + e); vn = (v[p, 0] - BV[b, 0]) * ax + (v[p, 1] - BV[b, 1]) * ay + (v[p, 2] - BV[b, 2]) * az
                if vn < 0: v[p, 0] -= vn * ax; v[p, 1] -= vn * ay; v[p, 2] -= vn * az
        if Z < LR and z0 < LR:
            if X < e: X = e; v[p, 0] = max(0.0, v[p, 0])
            if X > LX - e: X = LX - e; v[p, 0] = min(0.0, v[p, 0])
            if Y < e: Y = e; v[p, 1] = max(0.0, v[p, 1])
            if Y > LY - e: Y = LY - e; v[p, 1] = min(0.0, v[p, 1])
        if Z < e: Z = e; v[p, 2] = max(0.0, v[p, 2])
        if Z > LZ - e: Z = LZ - e; v[p, 2] = min(0.0, v[p, 2])
        x[p, 0] = X; x[p, 1] = Y; x[p, 2] = Z


# ================= поверхность =================
@njit(parallel=True, cache=True, fastmath=True)
def deepcells(cnt, CV, dp, w):
    """Ячейки глубже w слоёв под поверхностью (там поверхность искать не надо)."""
    nx, ny, nz = cnt.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                g = True
                for a in range(max(0, i - w), min(nx, i + w + 1)):
                    for b in range(max(0, j - w), min(ny, j + w + 1)):
                        for c in range(max(0, k - w), min(nz, k + w + 1)):
                            if cnt[a, b, c] == 0 and CV[a, b, c] > .4: g = False; break
                        if not g: break
                    if not g: break
                dp[i, j, k] = g


@njit(parallel=True, cache=True, fastmath=True)
def splat(x, order, start, ns, dp, dx, f, pad, h, W, M):
    """Взвешенный центр частиц в узлах тонкой сетки (f узлов на ячейку, pad узлов запаса; у стенок частицы отражаются)."""
    q = f / dx; rad = h * q; nx, ny, nz = W.shape; r2 = 1 / (h * h); LX = dp.shape[0] * dx; LY = dp.shape[1] * dx; g = dx / f
    for col in range(2):
        for s2 in prange((ns + 1) // 2):
            s = 2 * s2 + col
            if s >= ns: continue
            for m in range(start[s], start[s + 1]):
                p = order[m]; X, Y, Z = x[p, 0], x[p, 1], x[p, 2]
                if dp[min(dp.shape[0] - 1, int(X / dx)), min(dp.shape[1] - 1, int(Y / dx)), min(dp.shape[2] - 1, int(Z / dx))]: continue
                for mx in range(3):
                    if mx == 1 and X > h: continue
                    if mx == 2 and X < LX - h: continue
                    xx = X if mx == 0 else -X if mx == 1 else 2 * LX - X
                    for my in range(3):
                        if my == 1 and Y > h: continue
                        if my == 2 and Y < LY - h: continue
                        yy = Y if my == 0 else -Y if my == 1 else 2 * LY - Y; a = xx * q + pad; b = yy * q + pad; c = Z * q + pad
                        for i in range(max(0, math.ceil(a - rad)), min(nx, int(a + rad) + 1)):
                            for j in range(max(0, math.ceil(b - rad)), min(ny, int(b + rad) + 1)):
                                for k in range(max(0, math.ceil(c - rad)), min(nz, int(c + rad) + 1)):
                                    ax = (i - a) * g; ay = (j - b) * g; az = (k - c) * g; t = 1 - (ax * ax + ay * ay + az * az) * r2
                                    if t > 0: t = t * t * t; W[i, j, k] += t; M[i, j, k, 0] += t * ax; M[i, j, k, 1] += t * ay; M[i, j, k, 2] += t * az


@njit(parallel=True, cache=True, fastmath=True)
def level(W, M, dp, dx, f, pad, rp, few, PH):
    """Уровень: <0 — вода. Глубина — сразу «вода», пустота — «воздух»."""
    nx, ny, nz = W.shape; q = 1 / f
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                w = W[i, j, k]; a = min(dp.shape[0] - 1, max(0, int((i - pad) * q))); b = min(dp.shape[1] - 1, max(0, int((j - pad) * q))); c = min(dp.shape[2] - 1, max(0, int((k - pad) * q)))
                if dp[a, b, c]: PH[i, j, k] = -2 * dx
                elif w > 1e-6: PH[i, j, k] = max(0.0, few - w) * .5 * dx + math.sqrt(M[i, j, k, 0] ** 2 + M[i, j, k, 1] ** 2 + M[i, j, k, 2] ** 2) / w - rp
                else: PH[i, j, k] = 2 * dx


@njit(parallel=True, cache=True, fastmath=True)
def fillballs(PH, B, RR, g, pad, its):
    """Внутри шарика уровень воды продолжается плавно (уравнение Лапласа): вода прилегает к стеклу без воздушной плёнки."""
    nx, ny, nz = PH.shape
    for b in prange(B.shape[0]):
        e = RR[b] + 1.6 * g; c0, c1, c2 = B[b, 0] / g + pad, B[b, 1] / g + pad, B[b, 2] / g + pad; r = int(e / g) + 2; i0, i1 = max(1, int(c0) - r), min(nx - 1, int(c0) + r + 1); j0, j1 = max(1, int(c1) - r), min(ny - 1, int(c1) + r + 1); k0, k1 = max(1, int(c2) - r), min(nz - 1, int(c2) + r + 1)
        if k1 - k0 < 3 or i1 - i0 < 3 or j1 - j0 < 3: continue
        for it in range(its):
            for i in range(i0, i1):
                for j in range(j0, j1):
                    for k in range(k0, k1):
                        if ((i - c0) ** 2 + (j - c1) ** 2 + (k - c2) ** 2) * g * g < e * e: PH[i, j, k] += 1.7 * ((PH[i - 1, j, k] + PH[i + 1, j, k] + PH[i, j - 1, k] + PH[i, j + 1, k] + PH[i, j, k - 1] + PH[i, j, k + 1]) / 6 - PH[i, j, k])


@njit(parallel=True, cache=True, fastmath=True)
def column(cnt, CV, ppc, K, H):
    nx, ny, nz = cnt.shape
    for i in prange(nx):
        for j in range(ny):
            a = 0.0
            for k in range(nz):
                if CV[i, j, k] > .3: a += min(1.0, cnt[i, j, k] / (ppc * CV[i, j, k]))
                elif k < K: a += 1
            H[i, j] = a


@njit(parallel=True, cache=True, fastmath=True)
def top(PH, pad, g, nx, ny, H):
    """Высота верхней поверхности воды в каждом столбике (для бликов света на дне)."""
    for i in prange(nx):
        for j in range(ny):
            H[i, j] = 0
            for k in range(PH.shape[2] - 2, pad, -1):
                if PH[i + pad, j + pad, k] < 0: a, b = PH[i + pad, j + pad, k], PH[i + pad, j + pad, k + 1]; H[i, j] = (k - pad + a / (a - b)) * g; break


@njit(parallel=True, cache=True)
def away(x, LX, LY):
    m = np.zeros(len(x), np.bool_)
    for p in prange(len(x)): m[p] = x[p, 0] < 0 or x[p, 0] > LX or x[p, 1] < 0 or x[p, 1] > LY
    return m


@njit(cache=True, fastmath=True)
def fly(X, V, r, st, dt, LX, LY, H, TH):
    """Капли снаружи. st: 0 — летит, 1…4 — на внешней стенке, 5 — упала на пол, 6 — вернулась в коробочку, 7 — слилась с соседней."""
    for i in range(len(r)):
        if st[i] >= 5: continue
        if st[i] == 0:
            V[i, 2] -= GR * dt; q = 1 - min(.5, .010 * dt / r[i])                                       # мелкую пыль тормозит воздух
            for c in range(3): V[i, c] *= q; X[i, c] += V[i, c] * dt
            x, y, z = X[i]; a = (x + TH, LX + TH - x, y + TH, LY + TH - y); f = 0
            for c in range(1, 4):
                if a[c] < a[f]: f = c
            c = f // 2; sg = 1.0 if f % 2 else -1.0
            if a[f] > 0 and z < H + .5 * r[i]:
                if z - V[i, 2] * dt > H - .04:
                    if 0 < x < LX and 0 < y < LY: st[i] = 6; continue
                    X[i, 2] = H + .5 * r[i]; V[i, 2] = 0; V[i, c] += sg * 5 * dt; V[i, 1 - c] *= 1 - 3 * dt        # течёт по торцу стекла
                else: st[i] = f + 1; V[i] *= .25
            elif -.04 < a[f] <= 0 and H - .30 < z < H + .02 and abs(V[i, c]) < .9: st[i] = f + 1; V[i, c] = 0        # перелилась медленно: прилипает к стеклу
            elif z < -TH + .5 * r[i]: st[i] = 5
        if 0 < st[i] < 5:
            f = st[i] - 1; c = f // 2; o = 1 - c; L = LX if c == 0 else LY; M = LY if c == 0 else LX; X[i, c] = L + TH + .45 * r[i] if f % 2 else -TH - .45 * r[i]; vt = min(1.9, 2.6 * max(0.0, r[i] / .0125 - 1)); k = min(1.0, 8 * dt); V[i, c] = 0
            V[i, 2] += (-vt - V[i, 2]) * k; V[i, o] += (.28 * V[i, 2] * math.sin(29 * X[i, 2] + 7.7 * i) - V[i, o]) * k; X[i, 2] += V[i, 2] * dt; X[i, o] = min(M + TH, max(-TH, X[i, o] + V[i, o] * dt))
            if X[i, 2] < -TH + .4 * r[i]: st[i] = 5


@njit(cache=True, fastmath=True)
def glue(X, V, r, st, x0, cell, gx, gy, gz, rmax):
    """Соседние капли сливаются: так плёнка собирается в струйки и крупные капли."""
    n = len(r); head = np.full(gx * gy * gz, -1, np.int32); nxt = np.full(n, -1, np.int32); q = 1 / cell
    for i in range(n):
        if st[i] < 5: a = int((X[i, 0] - x0[0]) * q); b = int((X[i, 1] - x0[1]) * q); c = int((X[i, 2] - x0[2]) * q); k = (min(gx - 1, max(0, a)) * gy + min(gy - 1, max(0, b))) * gz + min(gz - 1, max(0, c)); nxt[i] = head[k]; head[k] = i
    for i in range(n):
        if st[i] >= 5: continue
        a = min(gx - 1, max(0, int((X[i, 0] - x0[0]) * q))); b = min(gy - 1, max(0, int((X[i, 1] - x0[1]) * q))); c = min(gz - 1, max(0, int((X[i, 2] - x0[2]) * q)))
        for aa in range(max(0, a - 1), min(gx, a + 2)):
            for bb in range(max(0, b - 1), min(gy, b + 2)):
                for cc in range(max(0, c - 1), min(gz, c + 2)):
                    j = head[(aa * gy + bb) * gz + cc]
                    while j >= 0:
                        if j != i and st[j] == st[i] and r[j] <= r[i]:
                            w = .95 * (r[i] + r[j])
                            if (X[i, 0] - X[j, 0]) ** 2 + (X[i, 1] - X[j, 1]) ** 2 + (X[i, 2] - X[j, 2]) ** 2 < w * w:
                                mi, mj = r[i] ** 3, r[j] ** 3; m = mi + mj; dv = (V[i, 0] - V[j, 0]) ** 2 + (V[i, 1] - V[j, 1]) ** 2 + (V[i, 2] - V[j, 2]) ** 2
                                if m < rmax ** 3 and (st[i] > 0 or dv < 1.5):
                                    for k in range(3): X[i, k] = (X[i, k] * mi + X[j, k] * mj) / m; V[i, k] = (V[i, k] * mi + V[j, k] * mj) / m
                                    r[i] = m ** (1 / 3); st[j] = 7
                        j = nxt[j]


class Drops:
    """Вода снаружи коробочки. Координаты — как у Water (угол коробочки в нуле); box — кусок пола, где видно лужу: x0, y0, x1, y1."""
    def __init__(s, LX, LY, H, TH, box, g=.02, seed=3):
        s.a = (LX, LY, H, TH); s.X = np.zeros((0, 3)); s.V = np.zeros((0, 3)); s.r = np.zeros(0); s.st = np.zeros(0, np.int64); s.box = box; s.g = g; s.wet = np.zeros((int((box[2] - box[0]) / g), int((box[3] - box[1]) / g))); s.rg = np.random.default_rng(seed); s.log = []; s.lost = 0.0

    def put(s, X, V, r): s.X = np.concatenate([s.X, X]); s.V = np.concatenate([s.V, V]); s.r = np.concatenate([s.r, r]); s.st = np.concatenate([s.st, np.zeros(len(r), np.int64)])

    def add(s, x, v, pv, cell):
        """Частицы воды, ушедшие через край: близкие сразу собираются в одну каплю."""
        k = np.floor(np.asarray(x, float) / cell).astype(np.int64) + 1000; _, inv, cnt = np.unique((k[:, 0] * 4000 + k[:, 1]) * 4000 + k[:, 2], return_inverse=True, return_counts=True); m = lambda a: np.stack([np.bincount(inv, a[:, c]) / cnt for c in range(3)], -1); s.lost += len(x) * pv; s.put(m(x), m(v), np.cbrt(cnt * pv * .75 / math.pi))

    def step(s, dt, t):
        """Вернёт капли, упавшие обратно в коробочку: (где, скорость, объём)."""
        if not len(s.r): return None
        was = s.st == 0; V = s.V.copy(); fly(s.X, s.V, s.r, s.st, dt, *s.a); d = s.st == 5; b = s.st == 6; back = (s.X[b], s.V[b], 4 / 3 * math.pi * s.r[b] ** 3) if b.any() else None
        if d.any():
            X, r, sp = s.X[d], s.r[d], np.linalg.norm(V[d], axis=1); i, j = ((X[:, 0] - s.box[0]) / s.g).astype(int), ((X[:, 1] - s.box[1]) / s.g).astype(int); ok = (i >= 1) & (j >= 1) & (i < s.wet.shape[0] - 1) & (j < s.wet.shape[1] - 1); vol = 4 / 3 * math.pi * r ** 3 / s.g ** 2
            for a, w in ((0, .5), (1, .25), (-1, .25)):
                for c, w2 in ((0, .5), (1, .25), (-1, .25)): np.add.at(s.wet, (i[ok] + a, j[ok] + c), vol[ok] * w * w2)
            s.log += [(t, *q) for q in zip(X[:, 0], X[:, 1], r, sp)]; k = np.flatnonzero(was[d] & (r > .009) & (sp > 1.5))[:150]
            if len(k): k = np.repeat(k, 3); n = len(k); s.put(np.c_[X[k, :2], np.full(n, -s.a[3] + .004)], np.c_[s.rg.normal(0, .45, (n, 2)), s.rg.uniform(.7, 1.7, n)], r[k] * s.rg.uniform(.28, .45, n))    # брызги от удара о пол
        k = s.st < 5
        if not k.all(): s.X, s.V, s.r, s.st = s.X[k], s.V[k], s.r[k], s.st[k]
        return back

    def frame(s, rmax=.034):
        """Раз в кадр: капли сливаются, лужа растекается."""
        from scipy.ndimage import gaussian_filter
        if len(s.r): x0 = np.array([s.box[0], s.box[1], -.1]); glue(s.X, s.V, s.r, s.st, x0, .07, *(int(q / .07) + 1 for q in (s.box[2] - s.box[0], s.box[3] - s.box[1], 3.4)), rmax); k = s.st < 5; s.X, s.V, s.r, s.st = s.X[k], s.V[k], s.r[k], s.st[k]
        if s.wet.any(): e = np.maximum(s.wet - .02, 0); s.wet = np.minimum(s.wet, .02) + gaussian_filter(e, 2.0)


class Water:
    def __init__(s, nx, ny, nz, dx, R, seed=1, ppc=8, rim=None):
        s.n = (nx, ny, nz); s.dx = dx; s.R = R; s.ppc = ppc; s.rg = np.random.default_rng(seed); f = np.float32; g = (3, nx + 1, ny + 1, nz + 1); s.U, s.W, s.A, s.S, s.V = (np.zeros(g, f) for _ in range(5)); s.ok, s.ok2 = (np.zeros(g, np.uint8) for _ in range(2)); s.cnt = np.zeros((nx, ny, nz), np.int32); s.CV = np.ones((nx, ny, nz), f); s.idx = np.zeros((nx, ny, nz), np.int32); s.P = np.zeros((nx, ny, nz)); s.k = 0
        s.own = np.empty((nx, ny, nz, 3), np.int16); s.L = tuple(q * dx for q in s.n); s.kr = nz if rim is None else int(round(rim / dx)); s.LR = s.kr * dx; s.esc = []; s.pv = dx ** 3 / ppc            # pv — объём одной частицы

    def fill(s, lev, B, RR):
        nx, ny, nz = s.n; dx = s.dx; m = int(math.ceil(lev / dx)); c = np.stack(np.meshgrid(np.arange(nx), np.arange(ny), np.arange(m), indexing="ij"), -1).reshape(-1, 3); o = np.array([(a, b, d) for a in (.25, .75) for b in (.25, .75) for d in (.25, .75)]); x = np.concatenate([(c + q + s.rg.uniform(-.2, .2, c.shape)) * dx for q in o]); x = x[x[:, 2] < lev]
        for b, r in zip(B, RR): x = x[((x - b) ** 2).sum(1) > (r + .02 * dx) ** 2] if b[2] < lev + r else x
        s.x = x.astype(np.float32); s.v = np.zeros_like(s.x); s.x, s.v = resort(s.x, s.v, dx, nx, ny, nz); return len(s.x)

    def step(s, dt, B0, B1, RR, flip=.97):
        """Шаг dt: шарики едут из B0 в B1."""
        nx, ny, nz = s.n; dx = s.dx; ns = (nx + SL - 1) // SL; N = len(s.x)
        if s.k % 6 == 0: s.x, s.v = resort(s.x, s.v, dx, nx, ny, nz)
        s.k += 1; order = np.empty(N, np.int64); st = np.empty(ns + 1, np.int64); bucket(s.x, dx, ns, SL, order, st); p2g(s.x, s.v, order, st, ns, dx, s.U, s.W, s.cnt); old = s.U.copy(); s.U[2] -= GR * dt; BV = (B1 - B0) / dt; solids(B1, BV, RR, dx, s.A, s.S, s.CV, s.own, s.kr); n = number(s.cnt, s.CV, s.idx, s.kr)
        nb_, co, dg, rh, ce = np.empty((n, 6), np.int32), np.empty((n, 6)), np.empty(n), np.empty(n), np.empty((n, 3), np.int32); system(s.idx, n, s.U, s.cnt, s.A, s.S, s.CV, dx, dt, s.ppc, nb_, co, dg, rh, ce); p = s.P[ce[:, 0], ce[:, 1], ce[:, 2]] * dt; it = solve(n, nb_, co, dg, rh, p, 8, 1e-4, 400); s.P[:] = 0; s.P[ce[:, 0], ce[:, 1], ce[:, 2]] = p / dt
        project(s.idx, p, s.U, s.A, s.S, s.ok); okd = ((s.W > 1e-5) & (s.ok > 0)).astype(np.uint8); D = np.where(okd > 0, s.U - old, 0).astype(np.float32)
        for _ in range(2): spread(s.U, s.ok, s.V, s.ok2); spread(s.V, s.ok2, s.U, s.ok)
        spread(D, okd, s.V, s.ok2); spread(s.V, s.ok2, D, okd)
        g2p(s.x, s.v, s.U, D, dx, dt, flip, B1, BV, RR, s.own, *s.L, s.LR); s.esc = None
        if s.kr < nz:
            m = away(s.x, *s.L[:2])
            if m.any(): s.esc = s.x[m], s.v[m]; k = ~m; s.x, s.v = s.x[k], s.v[k]                       # ушли через край
        return n, it

    def add(s, x, v): s.x = np.concatenate([s.x, np.asarray(x, np.float32)]); s.v = np.concatenate([s.v, np.asarray(v, np.float32)])

    def levels(s, lev):
        """Высота воды в столбиках (сколько её там есть) — на неё опираются плавающие шарики."""
        H = np.empty(s.n[:2]); column(s.cnt, s.CV, s.ppc, int((lev + .1) / s.dx), H); return H * s.dx

    def vmax(s): return float(np.sqrt(np.percentile((s.v[::37] ** 2).sum(1), 99.9)))

    def mesh(s, B, RR, f=2, h=1.9, rp=.62, blur=1.35, grow=.006, rc=.05, few=1.3):
        """Треугольники поверхности: стенки коробочки — идеально ровные, у шариков без щелей."""
        from scipy.ndimage import gaussian_filter
        from skimage.measure import marching_cubes
        nx, ny, nz = s.n; dx = s.dx; pad = 6; ns = (nx + 7) // 8; order = np.empty(len(s.x), np.int64); st = np.empty(ns + 1, np.int64); bucket(s.x, dx, ns, 8, order, st); s.cnt[:] = 0; np.add.at(s.cnt, tuple(np.minimum((s.x / dx).astype(int), np.array(s.n) - 1).T), 1); solids(B, np.zeros_like(B), RR, dx, s.A, s.S, s.CV, s.own, s.kr); dp = np.zeros(s.n, np.bool_); deepcells(s.cnt, s.CV, dp, 2)
        g = dx / f; sh = (nx * f + 2 * pad + 1, ny * f + 2 * pad + 1, nz * f + 2 * pad + 1); W = np.zeros(sh, np.float32); M = np.zeros(sh + (3,), np.float32); splat(s.x, order, st, ns, dp, dx, f, pad, h * dx, W, M); PH = np.empty(sh, np.float32); level(W, M, dp, dx, f, pad, rp * dx, few, PH); del W, M; np.clip(PH, -1.5 * dx, 1.5 * dx, out=PH); fillballs(PH, B, RR, g, pad, 40); PH = gaussian_filter(PH, blur)
        H = np.zeros((nx * f + 1, ny * f + 1), np.float32); top(PH, pad, g, nx * f + 1, ny * f + 1, H)
        i, j, k = (np.arange(q, dtype=np.float32) for q in sh); LX, LY, _ = s.L; X = np.abs((i - pad) * g - LX / 2) - LX / 2 + rc; Y = np.abs((j - pad) * g - LY / 2) - LY / 2 + rc; wall = (np.hypot(np.maximum(X, 0)[:, None], np.maximum(Y, 0)[None]) + np.minimum(np.maximum(X[:, None], Y[None]), 0) - rc - grow).astype(np.float32); PH = np.maximum(PH, wall[:, :, None]); PH = np.maximum(PH, (-(k - pad) * g - grow)[None, None])      # стенки: скруглённый прямоугольник, вода на волос заходит в стекло
        v, t, _, _ = marching_cubes(PH, 0.0); return ((v - pad) * g).astype(np.float32), t.astype(np.int32), H
