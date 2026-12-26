"""Честная физика шаров: одно притяжение для всех и всегда, в воздухе скорость не теряется, вся потеря — только в ударах.
Подшаг: сдвиг → шары раздвигаются → скорости из сдвига → в каждом касании скорость после удара = −упругость × скорость до удара (лишняя энергия от раздвигания убирается).
near из s4_fast даёт пары; стенки у каждой сцены свои (N — нормаль, S — скорость самой стенки, K — вид)."""
import math
import numpy as np
from numba import njit


@njit(cache=True)
def fall(P, V, U, Q, on, n, G, h):
    """Свободный полёт: только притяжение. U — скорость до ударов, Q — место до ударов."""
    for i in range(n):
        if on[i]: V[i, 1] += G * h; U[i, 0], U[i, 1] = V[i, 0], V[i, 1]; Q[i, 0], Q[i, 1] = P[i, 0], P[i, 1]; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h


@njit(cache=True)
def part(P, R, I, J, X, soft, mx):
    """Раздвинуть шары, что залезли друг в друга: лёгкий уступает больше. X — на сколько раздвинуты (для скорости удара)."""
    for m in range(len(I)):
        i, j = I[m], J[m]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = R[i] + R[j]; d2 = dx * dx + dy * dy
        if d2 < s * s: d = math.sqrt(d2) + 1e-9; c = min((s - d) * soft, mx); a, b = R[j] ** 2, R[i] ** 2; q = c / d / (a + b); P[i, 0] -= dx * q * a; P[i, 1] -= dy * q * a; P[j, 0] += dx * q * b; P[j, 1] += dy * q * b; X[m] += c


@njit(cache=True)
def knock(P, V, U, R, I, J, X, e, thr, mu, hits, nh, t, loud):
    """Удар шара о шар: разлетаются со скоростью e от встречной; лежат рядом — просто лежат. mu — трение боков."""
    for m in range(len(I)):
        if X[m] <= 0: continue
        i, j = I[m], J[m]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = math.sqrt(dx * dx + dy * dy) + 1e-9; dx /= d; dy /= d; a, b = R[j] ** 2, R[i] ** 2; a, b = a / (a + b), b / (a + b)
        u = (U[j, 0] - U[i, 0]) * dx + (U[j, 1] - U[i, 1]) * dy; rx, ry = V[j, 0] - V[i, 0], V[j, 1] - V[i, 1]; v = rx * dx + ry * dy; g = (-e * u if u < -thr else 0.0) - v; tx, ty = rx - v * dx, ry - v * dy; w = math.sqrt(tx * tx + ty * ty) + 1e-9; f = min(mu * abs(g), w) / w; gx, gy = dx * g - tx * f, dy * g - ty * f
        V[i, 0] -= gx * a; V[i, 1] -= gy * a; V[j, 0] += gx * b; V[j, 1] += gy * b
        if u < -loud and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0] + dx * R[i], P[i, 1] + dy * R[i], -u, 3, i; nh += 1
    return nh


@njit(cache=True)
def bounce(P, V, U, on, st, n, N, S, K, F, e, thr, mu, hits, nh, t, loud):
    """Удар о стенку (она может двигаться со скоростью S): отскок e, трение mu × сила прижима F (px/с) тянет шар за стенкой."""
    for i in range(n):
        if not on[i]: continue
        if K[i]:
            nx, ny = N[i, 0], N[i, 1]; u = (U[i, 0] - S[i, 0]) * nx + (U[i, 1] - S[i, 1]) * ny; rx, ry = V[i, 0] - S[i, 0], V[i, 1] - S[i, 1]; v = rx * nx + ry * ny; g = (-e * u if u < -thr else 0.0) - v; tx, ty = rx - v * nx, ry - v * ny; w = math.sqrt(tx * tx + ty * ty) + 1e-9; f = min(mu[K[i]] * max(F[i], -u * (1 + e)), w) / w; V[i, 0] += nx * g - tx * f; V[i, 1] += ny * g - ty * f
            if u < -loud and st[i] == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], -u, K[i], i; nh += 1
            st[i] = 8
        elif st[i] > 0: st[i] -= 1
    return nh


@njit(cache=True)
def tempo(P, V, Q, on, n, h, top):
    """Скорость = насколько шар сдвинулся; top — предел, чтобы тысяча слипшихся не выстрелила."""
    for i in range(n):
        if not on[i]: continue
        vx, vy = (P[i, 0] - Q[i, 0]) / h, (P[i, 1] - Q[i, 1]) / h; s = math.sqrt(vx * vx + vy * vy)
        if s > top: k = top / s; vx *= k; vy *= k; P[i, 0] = Q[i, 0] + vx * h; P[i, 1] = Q[i, 1] + vy * h
        V[i, 0], V[i, 1] = vx, vy


def honest(path, G, least=.7, fps=60):
    """Барьер: шары в полёте обязаны падать с ускорением G. Каждую секунду берём тех, кто летит вниз и ни обо что не ударился, и меряем ускорение по записи сцены.
    Зачем: 26.12.2026 у «Дракона» толпа плыла вниз с постоянной скоростью (торможение .986 на подшаг, поставленное ради спокойной кучи), и на отдельных кадрах это не было видно."""
    from scipy.spatial import cKDTree
    z = np.load(path); P, I, R, m = z["P"].astype(float), z["I"], z["R"], z["m"].astype(int); off = np.r_[0, np.cumsum(m)]; N = int(I.max()) + 1; bad, seen = [], 0
    def full(i): a, b = off[i], off[i + 1]; q = np.full((N, 2), np.nan); q[I[a:b]] = P[a:b]; return q
    for s in range(len(m) // fps):
        o = []
        for i in range(s * fps + 1, min(len(m) - 1, s * fps + fps), 3):
            A, B = off[i], off[i + 1]; far = np.zeros(N, bool); far[I[A:B]] = cKDTree(P[A:B]).query(P[A:B], 2)[0][:, 1] > 2.3 * R[A:B]; a, b, c = full(i - 1), full(i), full(i + 1); u, v = (b - a) * fps, (c - b) * fps      # far — рядом никого: летит сам
            with np.errstate(invalid="ignore"): f = far & (v[:, 1] > 150) & (np.abs(v[:, 0] - u[:, 0]) * fps < .17 * G)
            o.append((v[f, 1] - u[f, 1]) * fps)
        o = np.concatenate(o); seen += len(o)
        if len(o) >= 60 and np.median(o) < least * G: bad.append((s, int(np.median(o))))
    assert not bad, f"шары не падают, а плывут: секунда и ускорение {bad} вместо {G:.0f} px/с²"; print("падают честно: ускорение не ниже", least, "от", int(G), "| замеров", seen)
