"""Движок двух роликов «обложка → первая сцена» (приказ пользователя 24.12.2026): толпа шаров внутри твёрдых подвижных стенок — круглая пасть (mode 0) или
ножницы в круге (mode 1); mode 2 — без стенок (развязка). Каждый шар делится пополам на месте: две половины встают туда, где был шар, потом дорастают."""
import math, sys, time
import numpy as np
from numba import njit
from PIL import Image
import s3_base as B
from s3_base import CX, CY, FPS, H, HERE, W

SR = 48000
ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, x)))


@njit(cache=True)
def wedge(s, rad, rho, L, w, r):
    """Зуб-клин: корень ±w на радиусе rho, остриё на rho − L. Сдвиг (вбок, к наружи), который выводит шар r из зуба; нули — не задел."""
    sg = 1.0 if s >= 0 else -1.0; a = abs(s); ln = math.sqrt(L * L + w * w); sd = ((a - w) * L - (rad - rho) * w) / ln
    if sd >= r: return 0.0, 0.0
    u = (-(a - w) * w - (rad - rho) * L) / (ln * ln)
    if u >= 1:
        dr = rad - (rho - L); d = math.hypot(a, dr)
        if d >= r: return 0.0, 0.0
        if d < 1e-6: return 0.0, -r
        return sg * a / d * (r - d), dr / d * (r - d)
    q = r - sd; return sg * L / ln * q, -w / ln * q


@njit(cache=True)
def step(P, V, Rr, on, st, free, n, h, G, mode, Wp, alive, its, mx, cap, damp, rest, far, hits, nh, t, thr):
    """Один подшаг: падение, шары не проходят друг сквозь друга, стенки твёрдые и двигаются сами. free[i] — шар ещё под зубом/лезвием (только что родился).
    Wp для пасти: cx, cy, rho, L1, w1, L2, w2, phi; для ножниц: cx, cy, R, px, py, sin, cos, L, есть ли круг. far — дальше чем на столько точек за подшаг шар не сдвинется."""
    Q = P[:n].copy(); rm = 0.0
    for i in range(n):
        if on[i]: V[i, 1] += G * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h; rm = max(rm, Rr[i])
    if rm == 0: return nh
    cell = 2 * rm * 1.02 + 1e-6; x0, y0 = -160.0, -700.0; nx, ny = int(2260 / cell) + 2, int(2000 / cell) + 2; head = np.full(nx * ny, -1); nxt = np.full(n, -1); K = np.zeros(n, np.int64); N = np.zeros((n, 2)); gi = np.zeros(n, np.int64)
    for i in range(n):
        if on[i]: gi[i] = min(nx - 1, max(0, int((P[i, 0] - x0) / cell))) + nx * min(ny - 1, max(0, int((P[i, 1] - y0) / cell))); nxt[i] = head[gi[i]]; head[gi[i]] = i
    I, J, M = np.empty(n * 10 + 64, np.int32), np.empty(n * 10 + 64, np.int32), 0; mg = .30 * rm
    for i in range(n):                                                          # пары соседей — один раз на подшаг
        if not on[i]: continue
        cx, cy = gi[i] % nx, gi[i] // nx
        for yy in range(max(0, cy - 1), min(ny, cy + 2)):
            for xx in range(max(0, cx - 1), min(nx, cx + 2)):
                j = head[xx + nx * yy]
                while j >= 0:
                    if j > i:
                        dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = Rr[i] + Rr[j] + mg
                        if dx * dx + dy * dy < s * s and M < len(I): I[M] = i; J[M] = j; M += 1
                    j = nxt[j]
    if mode == 0:
        c0, c1, rho, L1, w1, L2, w2, phi = Wp[0], Wp[1], Wp[2], Wp[3], Wp[4], Wp[5], Wp[6], Wp[7]; NT = len(alive); da = 2 * math.pi / NT; ca = np.empty(2 * NT); sa = np.empty(2 * NT)
        for k in range(2 * NT): ca[k] = math.cos(phi + da * k / 2); sa[k] = math.sin(phi + da * k / 2)
    for it in range(its):
        for m in range(M):
            i, j = I[m], J[m]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = Rr[i] + Rr[j]; d2 = dx * dx + dy * dy
            if d2 < s * s: d = math.sqrt(d2) + 1e-6; q = min(mx * rm, .5 * (s - d)) / d; P[i, 0] -= dx * q; P[i, 1] -= dy * q; P[j, 0] += dx * q; P[j, 1] += dy * q
        if mode == 2: continue
        for i in range(n):
            if not on[i]: continue
            r = Rr[i]
            if mode == 0:
                dx, dy = P[i, 0] - c0, P[i, 1] - c1; d = math.hypot(dx, dy)
                if d > rho - r: P[i, 0] = c0 + dx / d * (rho - r); P[i, 1] = c1 + dy / d * (rho - r); K[i] = 1; N[i, 0], N[i, 1] = -dx / d, -dy / d; dx, dy = P[i, 0] - c0, P[i, 1] - c1; d = rho - r
                if d < rho - L1 - r: free[i] = 0; continue
                k = int(math.floor((math.atan2(dy, dx) - phi) / da)); hit = False
                for q in (2 * k, 2 * k + 1, 2 * k + 2):
                    a = q % (2 * NT)
                    if a % 2 == 0 and not alive[a // 2]: continue
                    rad = dx * ca[a] + dy * sa[a]; s = -dx * sa[a] + dy * ca[a]; ps, pr = wedge(s, rad, rho, L1 if a % 2 == 0 else L2, w1 if a % 2 == 0 else w2, r)
                    if ps == 0 and pr == 0: continue
                    hit = True
                    if free[i]: continue
                    z = math.hypot(ps, pr); g = min(1.0, 5.0 / z); mxx = (pr * ca[a] - ps * sa[a]); myy = (pr * sa[a] + ps * ca[a]); P[i, 0] += mxx * g; P[i, 1] += myy * g; dx += mxx * g; dy += myy * g; K[i] = 2; N[i, 0], N[i, 1] = mxx / z, myy / z
                if not hit: free[i] = 0
            else:
                if Wp[8] > 0:
                    dx, dy = P[i, 0] - Wp[0], P[i, 1] - Wp[1]; d = math.hypot(dx, dy); lim = Wp[2] - r - 1
                    if d > lim: P[i, 0] = Wp[0] + dx / d * lim; P[i, 1] = Wp[1] + dy / d * lim; K[i] = 1; N[i, 0], N[i, 1] = -dx / d, -dy / d
                sn, cs, L = Wp[5], Wp[6], Wp[7]; hit = False
                for sd in (-1.0, 1.0):
                    X, Y = sd * (P[i, 0] - Wp[3]), Wp[4] - P[i, 1]; u, v = X * sn + Y * cs, -X * cs + Y * sn
                    if free[i]:                                                # ниже места, куда лезвие сейчас вернётся, половинка не проваливается
                        v0 = -X * Wp[11] + Y * Wp[10]
                        if v0 < r: q = min(r - v0, 4.0); P[i, 0] -= sd * Wp[11] * q; P[i, 1] -= Wp[10] * q; K[i] = 2; N[i, 0], N[i, 1] = -sd * Wp[11], -Wp[10]
                    if u > L + r or v >= r or u < 0: continue
                    if free[i]: hit = True; continue                           # только что разрезан: лезвие проходит за ним, пока он не окажется над кромкой
                    if v < -Wp[9] * (1.0 if u > .45 * L else .3): continue
                    if u > L:                                                  # остриё
                        d = math.hypot(u - L, v)
                        if d >= r or d < 1e-6: continue
                        q = min(r - d, 3.0); du, dv = (u - L) / d, v / d
                    else:
                        q = r - v if v > -r else min(r - v, 7.0); du, dv = 0.0, 1.0
                    ax, ay = sd * (du * sn - dv * cs), -(du * cs + dv * sn); P[i, 0] += ax * q; P[i, 1] += ay * q; K[i] = 2; N[i, 0], N[i, 1] = ax, ay
                if not hit: free[i] = 0
    for i in range(n):
        if not on[i]: continue
        dx, dy = P[i, 0] - Q[i, 0], P[i, 1] - Q[i, 1]; d = math.hypot(dx, dy)
        if d > far: P[i, 0] = Q[i, 0] + dx / d * far; P[i, 1] = Q[i, 1] + dy / d * far
        vx, vy = V[i, 0], V[i, 1]; V[i, 0] = (P[i, 0] - Q[i, 0]) / h * damp; V[i, 1] = (P[i, 1] - Q[i, 1]) / h * damp; dx, dy = V[i, 0] - vx, V[i, 1] - vy; d = math.hypot(dx, dy)
        if d > cap: V[i, 0] = vx + dx / d * cap; V[i, 1] = vy + dy / d * cap
        s = math.hypot(V[i, 0], V[i, 1])
        if s > 1900: V[i, 0] *= 1900 / s; V[i, 1] *= 1900 / s
        if K[i]:
            vn = -(vx * N[i, 0] + vy * N[i, 1])
            if vn > thr:
                V[i, 0] += N[i, 0] * vn * rest; V[i, 1] += N[i, 1] * vn * rest
                if st[i] == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], vn, K[i], i; nh += 1
            st[i] = 6
        elif st[i] > 0: st[i] -= 1
    return nh


class Crowd:
    """Шары: место, скорость, размер (растёт от половинки до нового), цвет; деление; запись кадров и событий."""
    def __init__(s, N, rad, seed, tg=.26):
        s.N, s.rad, s.tg, s.half = N, rad, tg, .66; s.rg = np.random.default_rng(seed); s.P, s.V = np.zeros((N, 2)), np.zeros((N, 2)); s.on = np.zeros(N, np.bool_); s.st = np.zeros(N, np.int64); s.free = np.zeros(N, np.int64); s.ra, s.rb, s.tb = np.zeros(N), np.zeros(N), np.full(N, -9.0); s.R = np.zeros(N)
        s.hue = B.HUES[s.rg.integers(0, len(B.HUES), N)] + s.rg.normal(0, .008, N); s.hue[0] = .055; s.n = 1; s.hits = np.zeros((600000, 6)); s.nh = 0; s.F = []; s.births = []; s.on[0] = True; s.ra[0] = s.rb[0] = s.R[0] = rad(1)

    def radii(s, t):
        k = np.clip((t - s.tb[:s.n]) / s.tg, 0, 1); k = 1 - (1 - k) ** 2; s.R[:s.n] = s.ra[:s.n] + (s.rb[:s.n] - s.ra[:s.n]) * k

    def split(s, ids, t, axis, r2, sep=0.0, keep=.25, free=0, gap=.92):
        """Каждый из ids делится: две половины той же общей площади встают на его место вдоль axis (угол на каждого) и дорастают до r2."""
        m = len(ids); j = np.arange(s.n, s.n + m); assert s.n + m <= s.N; q = s.R[ids] * s.half; u = np.c_[np.cos(axis), np.sin(axis)]; p, v = s.P[ids].copy(), s.V[ids] * keep
        s.P[ids], s.P[j] = p - u * q[:, None] * gap, p + u * q[:, None] * gap; s.V[ids], s.V[j] = v - u * sep, v + u * sep; s.on[j] = True
        for a in (ids, j): s.ra[a] = q; s.rb[a] = r2; s.tb[a] = t; s.st[a] = 8; s.free[a] = free
        s.births += [(t, x, y, i, k) for (x, y), i, k in zip(p, ids, j)]; s.n += m

    def go(s, h, t, G, mode, Wp, alive, its, mx=.30, cap=1e9, damp=.9995, rest=.5, far=11.0, thr=90.0): s.nh = step(s.P, s.V, s.R, s.on, s.st, s.free, s.n, h, G, mode, np.asarray(Wp, float), alive, its, mx, cap, damp, rest, far, s.hits, s.nh, t, thr)

    def shot(s, **k): i = np.where(s.on[:s.n])[0]; s.F.append((s.P[i].astype(np.float32), s.R[i].astype(np.float32), i.astype(np.int32), k))

    def save(s, f, **a):
        """Кадры разной длины одним файлом; ряды по кадрам (угол, радиус десны…) берутся из shot(…)."""
        rows = {k: np.array([q[3][k] for q in s.F], float) for k in s.F[0][3]}; np.savez(f, P=np.concatenate([q[0] for q in s.F]), R=np.concatenate([q[1] for q in s.F]), I=np.concatenate([q[2] for q in s.F]), m=[len(q[0]) for q in s.F], hue=s.hue, hits=s.hits[:s.nh], births=np.array(s.births), **rows, **a)


class Film:
    """Готовая симуляция для рисования."""
    def __init__(s, f): z = np.load(f); s.z = {k: z[k] for k in z.files}; s.off = np.r_[0, np.cumsum(s.z["m"])]; s.n = len(s.z["m"])
    def at(s, i): a, b = s.off[i], s.off[i + 1]; return s.z["P"][a:b].astype(float), s.z["R"][a:b].astype(float), s.z["I"][a:b]


def counter(c, k=4):
    """Цифры: не чаще раза в k кадров, итог точный; рядом — подпрыгивание."""
    c = np.asarray(c, int); v = c.copy(); last, lc = v[0], -9
    for i in range(1, len(v)):
        if c[i] != last and (i - lc >= k or i == len(v) - 1 or c[i] == c[min(len(c) - 1, i + 6)]): last, lc = c[i], i
        v[i] = last
    e = np.r_[0, np.flatnonzero(np.diff(v)) + 1, len(v)]
    for q, r in zip(e[1:-2], e[2:-1]):                      # число, которое простояло бы меньше k кадров, не показываем: ждём следующее
        if r - q < k: v[q:r] = v[q - 1]
    b, o = 0.0, []
    for h in np.r_[0, np.diff(v) != 0]: b = min(1, b + .5) if h else b * .82; o.append(b)
    return v, o


def sheet(S, ts, out, cols=4, w=300, crop=None):
    """Один лёгкий лист: моменты ts (секунды)."""
    a = []; h = 0
    for t in ts:
        f = np.clip(S.frame(min(S.n - 1, int(round(t * FPS)))), 0, 255).astype(np.uint8); f = f[crop[1]:crop[3], crop[0]:crop[2]] if crop else f; h = round(w * f.shape[0] / f.shape[1]); a.append(Image.fromarray(f).resize((w - 2, h - 2), Image.LANCZOS))
    im = Image.new("RGB", (cols * w, h * math.ceil(len(a) / cols)), (60, 60, 60)); [im.paste(q, (i % cols * w, i // cols * h)) for i, q in enumerate(a)]; im.save(out, quality=78); print(out, im.size)


def smooth_motion(S, lim=100.0):
    """Ни один шар не прыгает: наибольший сдвиг за кадр у шара, который был и остался; и все ли шары на месте."""
    old = None; bad = []; top = 0.0
    for i in range(S.n):
        p, r, j = S.at(i); X = np.full((len(S.z["hue"]), 2), np.nan); X[j] = p
        if old is not None and np.isfinite(X - old).any(): d = np.hypot(*(X - old).T); m = np.nanmax(d); top = max(top, m); (m > lim) and bad.append((round(i / FPS, 2), int((d > lim).sum()), round(float(m))))
        old = X
    print("наибольший сдвиг за кадр", round(float(top)), "прыжки:", bad[:20])
