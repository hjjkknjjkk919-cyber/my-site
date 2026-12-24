"""Ролик s2d04, механика №3 «Клин» — чистая, без героя и сюжета. Откуда: «Цветок из Марио» R8zJs5A8s4Y, 3-я механика, 0:55–1:30.
С кадров примера снято (точки его кадра 720p, круг внутри 250,5): ось клина на 243 ниже центра, длина 327, полуугол 12°, склоны ±48,6° от вертикали, качание 87,7°/с,
на упоре стоит 0,29 с, тяжесть 265, отскок от круга 0,86, от клина 0,6; зажатый шар исчезает и на том же расстоянии от оси вылетает с другой стороны клина двумя, у каждого взмаха свой цвет;
середина ускорена вдвое; круг полон → плитки круга разлетаются, клин последним быстрым взмахом выметает остаток.
Своё: цвета, надпись, звук, размер шаров, число, длина.   python3 s4_wedge.py search | sim | sheet [сек…] | ref <видео примера> | check | render"""
import math, sys, time
import numpy as np
from numba import njit
import s3_base as B
from s3_base import FPS, H, HERE, W
from s4_kit import Film, counter, ease, sheet, smooth_motion

SPEC = dict(tag="s4_03", ref="scratchpad/refv/R8zJs5A8s4Y")
OUT = HERE / "out" / "s2d04"; SIM = OUT / "s03.npz"; RI = 490.0; K = RI / 250.5; C = (1235.0, 540.0); PV = (C[0], C[1] + 243 * K); L = 327 * K; HALF = math.radians(12.0); SL = math.radians(48.6); AMAX = SL - HALF; HUB = 52.5 * K; TIP = 333 * K; NTILE = 64
OM = math.radians(87.7); DWELL = .29; G = 265 * K; RB = 13.0; NMAX = 2600; SQ = -.20        # шар раздавлен, когда просвет уже 1,2 его размера: так за взмах набирается ≈ 40, как у примера
FQ, FV = (0, 2.5, 9, 21, 24.5), (1, 1.05, 2.1, 2.1, 1.35)


@njit(cache=True)
def step(P, V, R, on, hot, n, h, a, w, ring, its, eb, er, ew, cap, hits, nh, t, thr, g):
    """Подшаг: падение, шары не проходят друг сквозь друга, круг, склоны, ступица, клин (угол a, скорость w рад/с). Возвращает число записанных ударов.
    Скорость берётся из сдвига (без добавки за расталкивание больше cap), отскок — по скорости до удара."""
    c0, c1, p0, p1 = 1235.0, 540.0, PV[0], PV[1]; X = P[:n].copy(); rm = 0.0
    for i in range(n):
        if on[i]: V[i, 1] += g * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h; rm = max(rm, R[i])
    if rm == 0: return nh
    U = V[:n].copy(); cell = 2 * rm * 1.05; x0, y0 = -300.0, -900.0; nx, ny = int(2600 / cell) + 2, int(2300 / cell) + 2; head = np.full(nx * ny, -1); nxt = np.full(n, -1); gi = np.zeros(n, np.int64)
    for i in range(n):
        if on[i]: gi[i] = min(nx - 1, max(0, int((P[i, 0] - x0) / cell))) + nx * min(ny - 1, max(0, int((P[i, 1] - y0) / cell))); nxt[i] = head[gi[i]]; head[gi[i]] = i
    I, J, M = np.empty(n * 10 + 64, np.int32), np.empty(n * 10 + 64, np.int32), 0; mg = .25 * rm
    for i in range(n):
        if not on[i]: continue
        cx, cy = gi[i] % nx, gi[i] // nx
        for yy in range(max(0, cy - 1), min(ny, cy + 2)):
            for xx in range(max(0, cx - 1), min(nx, cx + 2)):
                j = head[xx + nx * yy]
                while j >= 0:
                    if j > i:
                        dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = R[i] + R[j] + mg
                        if dx * dx + dy * dy < s * s and M < len(I): I[M] = i; J[M] = j; M += 1
                    j = nxt[j]
    ss, cs = math.sin(SL), math.cos(SL); sa, ca = math.sin(a), math.cos(a); sh, ch = math.sin(HALF), math.cos(HALF); Kd = np.zeros(n, np.int64); N = np.zeros((n, 2)); Tc = np.zeros(M, np.int64)
    for it in range(its):
        for m in range(M):
            i, j = I[m], J[m]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = R[i] + R[j]; d2 = dx * dx + dy * dy
            if d2 < s * s: d = math.sqrt(d2) + 1e-6; q = min(.35 * rm, .5 * (s - d)) / d; P[i, 0] -= dx * q; P[i, 1] -= dy * q; P[j, 0] += dx * q; P[j, 1] += dy * q; Tc[m] = 1
        for i in range(n):
            if not on[i]: continue
            r = R[i]; x, y = P[i, 0] - p0, p1 - P[i, 1]                          # от оси клина, y вверх
            for sd in (-1.0, 1.0):                                             # склоны
                u, v = sd * x * ss + y * cs, -sd * x * cs + y * ss
                if v < r and u > 0 and (ring or (v > -r and u < TIP)): q = r - v; x -= sd * cs * q; y += ss * q; Kd[i] = 3; N[i, 0], N[i, 1] = -sd * cs, -ss
            d = math.hypot(x, y)
            if d < HUB + r and d > 1e-6 and y > -r: x *= (HUB + r) / d; y *= (HUB + r) / d; Kd[i] = 3; N[i, 0], N[i, 1] = x / (HUB + r), -y / (HUB + r)
            lx, ly = x * ca - y * sa, x * sa + y * ca; sg = 1.0 if lx >= 0 else -1.0; ax = abs(lx); u, v = ax * sh + ly * ch, ax * ch - ly * sh      # клин стоит прямо: u вдоль грани, v наружу от неё
            nxl = nyl = q = 0.0
            if ly > 0 and v < r:
                if u <= L and v > -(L - math.hypot(ax, ly)) - r * .5:
                    q = r - v; nxl, nyl = sg * ch, -sh
                elif u > L or v <= 0:
                    d = math.hypot(ax, ly)
                    if v <= 0 and d < L + r: q = L + r - d; nxl, nyl = sg * ax / d, ly / d
                    elif v > 0:
                        d = math.hypot(u - L, v)
                        if d < r and d > 1e-6: q = r - d; du, dv = (u - L) / d, v / d; nxl, nyl = sg * (du * sh + dv * ch), du * ch - dv * sh
            if q > 0: ex, ey = nxl * ca + nyl * sa, -nxl * sa + nyl * ca; x += ex * q; y += ey * q; Kd[i] = 2; N[i, 0], N[i, 1] = ex, -ey
            P[i, 0], P[i, 1] = p0 + x, p1 - y
            if ring:
                dx, dy = P[i, 0] - c0, P[i, 1] - c1; d = math.hypot(dx, dy)
                if d > RI - r: P[i, 0] = c0 + dx / d * (RI - r); P[i, 1] = c1 + dy / d * (RI - r); Kd[i] = 1; N[i, 0], N[i, 1] = -dx / d, -dy / d
    for i in range(n):
        if not on[i]: continue
        V[i, 0] = (P[i, 0] - X[i, 0]) / h; V[i, 1] = (P[i, 1] - X[i, 1]) / h; dx, dy = V[i, 0] - U[i, 0], V[i, 1] - U[i, 1]; d = math.hypot(dx, dy)
        if d > cap: V[i, 0] = U[i, 0] + dx / d * cap; V[i, 1] = U[i, 1] + dy / d * cap
    for m in range(M):                                                         # отскок шара от шара
        if not Tc[m]: continue
        i, j = I[m], J[m]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = math.hypot(dx, dy) + 1e-9; ux, uy = dx / d, dy / d; b = (U[j, 0] - U[i, 0]) * ux + (U[j, 1] - U[i, 1]) * uy
        if b < -30:
            c = (V[j, 0] - V[i, 0]) * ux + (V[j, 1] - V[i, 1]) * uy; q = (-eb * b - c) * .5
            if q > 0: V[i, 0] -= ux * q; V[i, 1] -= uy * q; V[j, 0] += ux * q; V[j, 1] += uy * q
            if -b > thr and hot[i] == 0 and hot[j] == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], -b, 0, i; nh += 1
            hot[i] = hot[j] = 10
    for i in range(n):
        if not on[i]: continue
        if Kd[i]:
            e = er if Kd[i] == 1 else ew; wx = wy = 0.0
            if Kd[i] == 2: x, y = P[i, 0] - p0, p1 - P[i, 1]; wx, wy = w * y, w * x                                          # скорость точки клина (угол растёт вправо)
            b = (U[i, 0] - wx) * N[i, 0] + (U[i, 1] - wy) * N[i, 1]
            if b < -30:
                c = (V[i, 0] - wx) * N[i, 0] + (V[i, 1] - wy) * N[i, 1]; q = -e * b - c
                if q > 0: V[i, 0] += N[i, 0] * q; V[i, 1] += N[i, 1] * q
                if -b > thr and hot[i] == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], -b, Kd[i], i; nh += 1
                hot[i] = 10
        s = math.hypot(V[i, 0], V[i, 1])
        if s > 2600: V[i, 0] *= 2600 / s; V[i, 1] *= 2600 / s
        if hot[i] > 0: hot[i] -= 1
    return nh


@njit(cache=True)
def caught(P, R, on, n, a, sd, sq):
    """Кого клин (угол a, идёт в сторону sd) зажал о склон: просвет в этом месте уже шара на SQ."""
    o = np.zeros(n, np.bool_); ss, cs = math.sin(SL), math.cos(SL); b = a + sd * HALF; sb, cb = math.sin(b), math.cos(b)
    for i in range(n):
        if not on[i]: continue
        x, y = P[i, 0] - PV[0], PV[1] - P[i, 1]; d = math.hypot(x, y); f = math.atan2(x, y) * sd
        if d > L + .3 * R[i] or f < b * sd - .10: continue
        v1 = -sd * x * cs + y * ss; v2 = sd * x * cb - y * sb * sd                       # до склона и до грани клина
        if v1 + v2 < 2 * R[i] * (1 - sq): o[i] = True
    return o


@njit(cache=True)
def spot(P, on, n, a, sd, d, e):
    """Где вылететь: на том же расстоянии d от оси, e радиусов от грани; занято — рядом, где просторнее."""
    best, bx, by = -1.0, 0.0, 0.0
    for u in range(9):
        for w in range(7):
            r = d + (w + 1) // 2 * (1 - 2 * (w % 2)) * 1.05 * RB
            if r < HUB + 1.5 * RB or r > L: continue
            f = a - sd * (HALF + math.asin(min(.95, (e + u * 1.8) * RB / r)))
            if -f * sd > SL - math.asin(min(.95, 1.05 * RB / r)): continue             # внутри дальнего склона места нет
            x, y = PV[0] + r * math.sin(f), PV[1] - r * math.cos(f); m = 1e9
            for i in range(n):
                if on[i]: m = min(m, (P[i, 0] - x) ** 2 + (P[i, 1] - y) ** 2)
            if m > best: best, bx, by = m, x, y
            if m >= (1.75 * RB) ** 2: return x, y
    if best < 0: r = min(d + 6 * RB, L); f = a - sd * (HALF + math.asin(min(.95, 1.6 * RB / r))); return PV[0] + r * math.sin(f), PV[1] - r * math.cos(f)
    return bx, by


def fac(q):
    """Во сколько раз ускорен показ на q-м взмахе: как у примера — сначала в своём темпе, середина вдвое быстрее, перед переполнением медленнее."""
    return float(np.interp(q, FQ, FV))


class World:
    """Состояние целиком копируется — поиск хорошего запуска ветвится с любого удара. path[k] — зерно случайных разлётов после k-го упора."""
    def __init__(s, path=(), rec=True):
        s.P, s.V, s.R = np.zeros((NMAX, 2)), np.zeros((NMAX, 2)), np.zeros(NMAX); s.on = np.zeros(NMAX, np.bool_); s.hot = np.zeros(NMAX, np.int64); s.tb = np.full(NMAX, -9.0); s.gen = np.zeros(NMAX, np.int64); s.n = s.cnt = 1; s.t = s.a = s.wait = s.ph = 0.0; s.k = 0; s.sd = 1; s.fi = 0; s.hits = np.zeros((400000 if rec else 1, 6)); s.nh = 0; s.born = []; s.shut = []; s.path = list(path); s.rg = np.random.default_rng(1)
        s.P[0] = (PV[0] + 6.6 * K, PV[1] - L - RB - 5 * K); s.R[0] = RB; s.on[0] = True; s.ring = True; s.om = OM; s.goal = None

    def copy(s):
        q = World.__new__(World); q.__dict__.update(s.__dict__)
        for k in ("P", "V", "R", "on", "hot", "tb", "gen", "hits", "born", "shut", "path"): setattr(q, k, getattr(s, k).copy())
        return q

    def tick(s, h, tv, its=8):
        w = 0.0; hit = False
        if s.wait > 0: s.wait -= h
        elif s.sd:
            w = s.sd * s.om; a = s.a + w * h; end = s.sd * AMAX if s.goal is None else s.goal
            if a * s.sd >= end * s.sd: a = end; hit = True
            s.a = a
        n = s.n; s.R[:n] = RB * (.72 + .28 * np.clip((s.t - s.tb[:n]) / .10, 0, 1)); s.nh = step(s.P, s.V, s.R, s.on, s.hot, n, h, s.a, w, s.ring, its, .62, .86, .60, 900.0 if s.cnt < 120 else 420.0, s.hits, s.nh, tv, 60.0, G)
        if w and s.goal is None: s.crush(s.sd, tv)
        s.t += h
        if hit:
            s.shut.append((tv, s.sd, s.cnt)); s.k += 1; s.sd = -s.sd; s.wait = DWELL
            if s.k < len(s.path): s.rg = np.random.default_rng(s.path[s.k])
        return hit

    def frame(s):
        """Один кадр ролика; True — в нём клин встал на упор."""
        f = fac(s.k + abs(s.a + s.sd * AMAX) / (2 * AMAX)) if s.ring else 1.0; m = max(8, math.ceil(8 * f)); r = False
        for q in range(m): r |= s.tick(f / FPS / m, (s.fi + q / m) / FPS)
        s.fi += 1; return r

    def crush(s, sd, tv):
        """Раздавленный шар исчезает, на том же расстоянии от оси с другой стороны клина вылетают два."""
        for i in np.where(caught(s.P, s.R, s.on, s.n, s.a, sd, SQ))[0]:
            if s.n + 2 > NMAX: return
            x, y = s.P[i, 0] - PV[0], PV[1] - s.P[i, 1]; d = max(HUB + 2.2 * RB, math.hypot(x, y)); s.on[i] = False; q = []
            for e in (3.4, 5.5):
                m = s.n; s.n += 1; p = spot(s.P, s.on, m, s.a, sd, d, e); q += p; c = s.a - sd * (HALF + math.radians(s.rg.uniform(20, 88))); v = K * s.rg.uniform(100, 165); s.P[m] = p; s.V[m] = (v * math.sin(c), -v * math.cos(c)); s.on[m] = True; s.tb[m] = s.t; s.R[m] = .72 * RB; s.hot[m] = 6; s.gen[m] = s.k + 1
            s.cnt += 1; s.born.append((tv, PV[0] + x, PV[1] - y, *q, i, s.n - 2, s.k))


def grow(q):
    """Ветка поиска: своё зерно на упоре k, прогон до упоров k + 1 и k + 2."""
    w, seed = q; w = w.copy(); w.path = [*w.path[:w.k], seed]; w.rg = np.random.default_rng(seed)
    while not w.frame(): pass
    z = w.copy(); c = [w.cnt]
    for _ in range(2):
        while not z.frame(): pass
        c.append(z.cnt)
    return c[1] * 3 + c[2] + c[0], c, w


def search(deep=9):
    """Хороший запуск ищется ступенями: на каждом упоре пробуем разные разлёты и оставляем те, где дальше давится больше шаров."""
    from multiprocessing import Pool
    beam = [World([0], rec=False)]; [None for _ in iter(beam[0].frame, True)]
    with Pool(4) as p:
        for k in range(deep):
            keep, wide = (10, 70) if k < 5 else (6, 16)
            r = sorted(p.map(grow, [(w, 1000 * k + 97 * i + j) for i, w in enumerate(beam) for j in range(wide)], 2), key=lambda q: -q[0]); beam = [q[2] for q in r[:keep]]; print("упор", beam[0].k, "лучшие", [q[1] for q in r[:4]], "худший", r[-1][1], flush=True)
    print("PATH =", beam[0].path); return beam[0].path


def room():
    """Свободная площадь круга без склонов, ступицы и клина."""
    q = np.arange(-RI, RI, 1.0) + .5; x, y = np.meshgrid(q, q); X, Y = x, (PV[1] - C[1]) - y; r = np.hypot(X, Y); f = np.abs(np.arctan2(X, Y)); return float(((np.hypot(x, y) < RI) & (f < SL) & (r > HUB) & ~((f < HALF) & (r < L))).sum())


T0 = .50; FULL = .69                                                             # вступление; доля площади под шарами, при которой круг примера лопнул (881 шар)
PATH = [0, 31, 1017, 2157, 3134, 4133, 5295, 6294, 7007, 8002]                    # найдено search


def sim():
    w = World(PATH); need = int(room() * FULL / (math.pi * RB * RB)); w.fi = int(T0 * FPS); w.shut = []; F = []; burst = 0; plan = [(math.radians(22), math.radians(300), .12), (0.0, math.radians(110), .10)]; print("полон при", need)
    def shot(): i = np.where(w.on[:w.n])[0]; F.append((w.P[i].astype(np.float32), w.R[i].astype(np.float32), i.astype(np.int32), dict(a=w.a, cnt=w.cnt, ring=w.ring, k=w.k)))
    for _ in range(int(T0 * FPS)): shot()
    end = 0
    while True:
        up = w.frame()
        if up and w.ring and w.cnt >= need:                                    # полон: круг рассыпается, шары вырываются наружу — тем быстрее, чем ближе были к стенке
            burst = w.fi / FPS; w.ring = False; d = w.P[:w.n] - C; r = np.hypot(*d.T); g = np.clip(r / RI, 0, 1)[:, None] ** 2; w.V[:w.n] = w.V[:w.n] * .3 + d / np.maximum(r, 1)[:, None] * (1900 * g + w.rg.normal(0, 90, (w.n, 1)) * g); w.om = math.radians(300); w.wait = .14; w.hot[:] = 40
        elif up and burst:                                                     # выметает остаток: влево до упора, обратно вправо и на середину
            if not plan: w.sd = 0
            else: w.goal, w.om, w.wait = plan.pop(0); w.sd = 1 if w.goal > w.a else -1
        o = (w.P[:, 1] > H + 60) | (w.P[:, 0] < -60) | (w.P[:, 0] > W + 60) | (w.P[:, 1] < -700); w.on &= ~o; shot()
        if burst and (w.fi / FPS > burst + 1.62 or w.fi / FPS > burst + 1.2 and not w.on.any()): break
    rows = {k: np.array([q[3][k] for q in F], float) for k in F[0][3]}
    np.savez(SIM, P=np.concatenate([q[0] for q in F]), R=np.concatenate([q[1] for q in F]), I=np.concatenate([q[2] for q in F]), m=[len(q[0]) for q in F], hue=np.zeros(w.n), gen=w.gen[:w.n], hits=w.hits[:w.nh], born=np.array(w.born), shut=np.array(w.shut), burst=burst, **rows)
    S = np.array(w.shut); print("кадров", len(F), "=", round(len(F) / FPS, 2), "с; упоры", [(round(float(t), 2), int(c)) for t, _, c in S], "лопнул", round(burst, 2), "ударов", w.nh, "родилось", w.n)


@njit(cache=True)
def _mix(dst, y, x, r, g, b, a):
    if a <= 0: return
    dst[y, x, 0] += (r - dst[y, x, 0]) * a; dst[y, x, 1] += (g - dst[y, x, 1]) * a; dst[y, x, 2] += (b - dst[y, x, 2]) * a


@njit(cache=True)
def _cl(v): return 0.0 if v < 0 else 1.0 if v > 1 else v


@njit(cache=True)
def tiles(dst, X, Y, A, hw, hh, col, sy, by):
    """Плитки круга: прямоугольники с закруглением, край по расстоянию. sy, by — сплющивание по высоте вокруг строки by (появление)."""
    HH, WW = dst.shape[:2]; rr = 5.0
    for k in range(len(X)):
        c, s = math.cos(A[k]), math.sin(A[k]); cy = by + (Y[k] - by) * sy; e = hw + hh + 2
        for y in range(max(0, int(cy - e)), min(HH, int(cy + e))):
            for x in range(max(0, int(X[k] - e)), min(WW, int(X[k] + e))):
                dx, dy = x + .5 - X[k], (y + .5 - cy) / sy; u, v = abs(dx * c + dy * s) - hw + rr, abs(-dx * s + dy * c) - hh + rr; d = math.hypot(max(u, 0.0), max(v, 0.0)) + min(max(u, v), 0.0) - rr
                f = 1.0 if (-dx * s + dy * c) > -hh * .30 else 1.16; _mix(dst, y, x, min(255.0, col[0] * f), min(255.0, col[1] * f), min(255.0, col[2] * f), _cl(.5 - d))


@njit(cache=True)
def solid(dst, a, C1, C2, LINE, S1, S2, band, sy, by, x0, x1):
    """Склоны, ступица и клин одним проходом: заливка, полосатая кромка со стороны шаров, белая линия по самому краю."""
    p0, p1 = PV[0], PV[1]; ss, cs = math.sin(SL), math.cos(SL); sh, ch = math.sin(HALF), math.cos(HALF); sa, ca = math.sin(a), math.cos(a); lw = 5.0
    for y in range(0, dst.shape[0]):
        Y = p1 - (by + (y + .5 - by) / sy)
        if Y < -(RI + 243 * K) or Y > L + 4: continue
        for x in range(x0, x1):
            X = x + .5 - p0; rd = math.hypot(X, Y); rc = math.hypot(X, p1 - Y - C[1])
            if rc < RI + 1:                                                    # склон
                sd = 1.0 if X >= 0 else -1.0; u, v = sd * X * ss + Y * cs, -sd * X * cs + Y * ss; al = _cl(.5 - v) * _cl(RI + .5 - rc)
                if al > 0:
                    q = (.5 + .5 * math.sin((u + v) * 2 * math.pi / 52) > .5) if v > -band else False; k = .78 + .22 * _cl(u / TIP)
                    if v > -lw: _mix(dst, y, x, LINE[0], LINE[1], LINE[2], al)
                    elif v > -band: z = _cl(.5 + 6 * math.sin((u + v) * 2 * math.pi / 52)); _mix(dst, y, x, S1[0] + (S2[0] - S1[0]) * z, S1[1] + (S2[1] - S1[1]) * z, S1[2] + (S2[2] - S1[2]) * z, al)
                    else: _mix(dst, y, x, C2[0] * k, C2[1] * k, C2[2] * k, al)
            if rd < L + 2 and Y > 0:                                           # клин
                lx, ly = X * ca - Y * sa, X * sa + Y * ca; v = abs(lx) * ch - ly * sh; u = abs(lx) * sh + ly * ch; d = max(v, rd - L); al = _cl(.5 - d)
                if al > 0 and ly > 0:
                    if d > -lw: _mix(dst, y, x, LINE[0], LINE[1], LINE[2], al)
                    elif v > -band and u > HUB: z = _cl(.5 + 6 * math.sin((u + v) * 2 * math.pi / 52)); _mix(dst, y, x, S1[0] + (S2[0] - S1[0]) * z, S1[1] + (S2[1] - S1[1]) * z, S1[2] + (S2[2] - S1[2]) * z, al)
                    else: k = .80 + .20 * _cl(ly / L); _mix(dst, y, x, C1[0] * k, C1[1] * k, C1[2] * k, al)
            if rd < HUB + 2 and rc < RI + 1:                                   # ступица и ось
                al = _cl(HUB + .5 - rd) * _cl(RI + .5 - rc)
                if rd > HUB - lw: _mix(dst, y, x, LINE[0], LINE[1], LINE[2], al)
                elif rd < 15: _mix(dst, y, x, S1[0], S1[1], S1[2], _cl(15 - rd))
                elif rd < 23: _mix(dst, y, x, LINE[0], LINE[1], LINE[2], _cl(23 - rd))
                else: _mix(dst, y, x, C2[0] * 1.25, C2[1] * 1.25, C2[2] * 1.25, al)


@njit(cache=True)
def trail(dst, X, Y, DX, DY, r, C3, al):
    """Быстрый шар за время кадра проезжает путь (DX, DY): каждая точка закрашена на ту долю времени, что шар над ней был. Без этого он мелькает."""
    for k in range(len(X)):
        n = math.hypot(DX[k], DY[k]); ux, uy = DX[k] / n, DY[k] / n; x0, y0 = X[k] - DX[k], Y[k] - DY[k]; e = r + 2
        for y in range(max(0, int(min(y0, Y[k]) - e)), min(dst.shape[0], int(max(y0, Y[k]) + e))):
            for x in range(max(0, int(min(x0, X[k]) - e)), min(dst.shape[1], int(max(x0, X[k]) + e))):
                dx, dy = x + .5 - x0, y + .5 - y0; u, v = dx * ux + dy * uy, abs(-dx * uy + dy * ux)
                if v >= r: continue
                w = math.sqrt(r * r - v * v); g = (min(n, u + w) - max(0.0, u - w)) / n; q = 1.0 if v < .55 * r else .82; _mix(dst, y, x, C3[k, 0] * q, C3[k, 1] * q, C3[k, 2] * q, _cl(g) * al[k])


@njit(cache=True)
def flat(dst, X, Y, A, W1, H1, C3):
    """Сплющенный шар: овал (полуоси W1 вдоль A и H1 поперёк)."""
    for k in range(len(X)):
        c, s = math.cos(A[k]), math.sin(A[k]); e = max(W1[k], H1[k]) + 2
        for y in range(max(0, int(Y[k] - e)), min(dst.shape[0], int(Y[k] + e))):
            for x in range(max(0, int(X[k] - e)), min(dst.shape[1], int(X[k] + e))):
                dx, dy = x + .5 - X[k], y + .5 - Y[k]; u, v = (dx * c + dy * s) / W1[k], (-dx * s + dy * c) / H1[k]; q = math.hypot(u, v); g = math.hypot(u / W1[k], v / H1[k]) / max(q, 1e-6); _mix(dst, y, x, C3[k, 0], C3[k, 1], C3[k, 2], _cl(.5 - (q - 1) / max(g, 1e-6)))


LOOK = dict(A=dict(C1=(226, 44, 58), C2=(104, 18, 34), LINE=(255, 255, 255), S1=(226, 44, 58), S2=(226, 44, 58), band=0, tile=(236, 238, 246), hues=(.70, .52, .88, .36, .60, .08, .46, .92, .15, .76)),
            B=dict(C1=(52, 58, 74), C2=(36, 41, 54), LINE=(255, 236, 170), S1=(24, 22, 20), S2=(255, 196, 30), band=30, tile=(118, 128, 150), hues=(.52, .92, .33, .78, .06, .60, .46, .86, .02, .70)))
STYLE = "A"


class Scene(Film):
    def __init__(s, style=None):
        super().__init__(SIM); z = s.z; s.k = {q: (np.array(v, float) if isinstance(v, tuple) else v) for q, v in LOOK[style or STYLE].items()}; s.burst = float(z["burst"]); s.hud = B.Hud("03", [[("CRUSH ONE,", B.WHITE)], [("GET", B.WHITE), ("TWO.", B.RED)], [("WILL THE", B.WHITE)], [("RING", B.WHITE), ("HOLD?", B.RED)]], size=86, dig=B.MID); s.show, s.bump = counter(z["cnt"])
        g = z["gen"].astype(int); r = np.random.default_rng(3); s.hue = np.where(g > 0, s.k["hues"][(g - 1) % len(s.k["hues"])] + r.normal(0, .010, len(g)), .13) % 1; s.white = g == 0
        a = 2 * math.pi * (np.arange(NTILE) + .5) / NTILE; s.ta = a; s.tv = 760 * r.uniform(.78, 1.35, NTILE); s.tw = r.uniform(1.2, 4.5, NTILE) * r.choice([-1, 1], NTILE); s.tq = a + r.normal(0, .16, NTILE); full = int(z["cnt"][int(round(s.burst * FPS)) - 1]); s.end = B.text(f"BROKE AT {full:,}", B.F1, 54, B.RED)

    def frame(s, i, base=None):
        z = s.z; t = i / FPS; p, r, j = s.at(i); f = np.zeros((H, W, 3), np.float32) if base is None else base; a = float(z["a"][i]); k = s.k; q = np.clip(t / .40, 0, 1); sy = 1.0 if q >= 1 else max(.02, 1 + 2.1 * (q - 1) ** 3 + 1.1 * (q - 1) ** 2); by = C[1] + RI + 28.0        # круг и клин поднимаются снизу за 0,4 с
        c = B.hue_rgb(s.hue[j]).astype(float); c[s.white[j]] = B.YELLOW
        if t >= T0:
            o = np.full((len(s.hue), 2), np.nan); q0, _, j0 = s.at(i - 1); o[j0] = q0; d = (p - o[j]) * .3; n = np.nan_to_num(np.hypot(*d.T)); w = np.clip((n - 9) / 8, 0, 1); m = w < 1; B.splat(f, p[m, 0], p[m, 1], r[m], c[m]); m = w > 0
            if m.any(): trail(f, p[m, 0], p[m, 1], d[m, 0], d[m, 1], RB, c[m], w[m])
            s.pressed(f, t + 1 / FPS)
        u = max(0.0, t - s.burst); hw = math.pi * (RI + 14) / NTILE - 2.2
        tiles(f, C[0] + (RI + 14) * np.cos(s.ta) + s.tv * u * np.cos(s.tq), C[1] + (RI + 14) * np.sin(s.ta) + s.tv * u * np.sin(s.tq) + G / 2 * u * u, s.ta + math.pi / 2 + s.tw * u, hw, 13.0, k["tile"], sy, by)
        solid(f, a, k["C1"], k["C2"], k["LINE"], k["S1"], k["S2"], float(k["band"]), sy, by, int(C[0] - RI - 4), int(C[0] + RI + 4))
        if t < T0: e = ease((t - .10) / (T0 - .10)); R2 = (300 + (RB - 300) * e ** .8) * ease((t + .03) / .12); x0 = C[0] - 160; B.splat(f, np.array([x0 + (p[0, 0] - x0) * e]), np.array([C[1] + (p[0, 1] - C[1]) * e]), np.array([R2]), c)      # золотой шар вырастает из темноты, сжимается и садится на клин
        h = s.hud.bg * ease((t - .12) / .14); m = h.max(2, keepdims=True) / 255; f = f * (1 - m) + h
        if t > .15: s.hud.count(f, int(s.show[i]), s.bump[i])
        if t > s.burst: e = min(1.0, (t - s.burst) / .12); B.over(f, s.end * np.float32(e), s.hud.x, int(s.hud.cy + B.MID + 34 + 14 * (1 - e) ** 2))        # итог — как строка под счётчиком у примера
        return f

    def pressed(s, f, t):
        """Раздавленный шар ещё миг виден: его плющит между клином и склоном, пока просвет не закрылся."""
        b = s.z["born"]; o = b[(b[:, 0] <= t) & (b[:, 0] > t - .09)]
        if not len(o): return
        a = float(s.z["a"][min(s.n - 1, int(round(t * FPS)) - 1)]); x, y = o[:, 1] - PV[0], PV[1] - o[:, 2]; d = np.hypot(x, y); sd = np.sign(x); gap = np.clip((SL - np.abs(a) - HALF) * d, 0, None) * (np.sign(a) == sd); g = np.minimum(gap / 2, RB); ok = g > 1.5
        if not ok.any(): return
        m = SL - gap / d / 2; n = s.hue[o[:, 7].astype(int)]; col = B.hue_rgb(n).astype(float) * .92; col[s.white[o[:, 7].astype(int)]] = (240, 200, 60); flat(f, (PV[0] + sd * np.sin(m) * d)[ok], (PV[1] - np.cos(m) * d)[ok], (sd * (m - math.pi / 2))[ok], np.minimum(RB * RB / np.maximum(g, 1), 2.1 * RB)[ok], g[ok], col[ok])


PAIRS = ((55.6, .50), (62.05, 4.10), (68.95, 8.05), (76.75, 11.80), (85.6, 16.50), (85.9, 16.80))      # секунда примера и такая же стадия у нас


def compare(video):
    """Лист сравнения: слева кадр примера, справа наш на той же стадии (без него замок refgate не пускает рендер)."""
    import io, subprocess
    from PIL import Image
    S = Scene(); rows = []
    for u, t in PAIRS:
        q = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(u), "-i", video, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout; o = np.clip(S.frame(int(t * FPS)), 0, 255).astype(np.uint8)
        rows.append(np.hstack([np.asarray(v.convert("RGB").resize((420, 236), Image.LANCZOS)) for v in (Image.open(io.BytesIO(q)), Image.fromarray(o))]))
    p = HERE / "out" / "refcheck" / f"{SPEC['tag']}_sheet.jpg"; p.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(np.hstack([np.vstack(rows[:3]), np.vstack(rows[3:])])).resize((1200, 506)).save(p, quality=80); print(p)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); t0 = time.time(); c = sys.argv[1]
    if c == "search": search()
    if c == "sim": sim()
    if c == "sheet": S = Scene(); sheet(S, [float(v) for v in sys.argv[2:]] or np.linspace(0, S.n / FPS - .05, 20), OUT / "s03_sheet.jpg")
    if c == "look":
        from PIL import Image
        a = [np.clip(Scene(q).frame(int(t * FPS)), 0, 255).astype(np.uint8) for t in (1.9, 9.45) for q in "AB"]; im = np.vstack([np.hstack(a[:2]), np.hstack(a[2:])]); Image.fromarray(im).resize((1200, 675), Image.LANCZOS).save(OUT / "s03_look.jpg", quality=80)
    if c == "check": smooth_motion(Scene())
    if c == "ref": compare(sys.argv[2])
    if c == "render": import refgate; refgate.check(SPEC, __file__); S = Scene(); B.render(S, OUT / "s03_master.mp4", S.n)
    print(c, round(time.time() - t0, 1), "с")
