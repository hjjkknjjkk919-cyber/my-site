"""№11 «DOUBLE DROP» ролика s2d02 (до 20 секунд): комната-коробка закатных цветов и стеклянная коробочка с водой. Первым падает моти с
бабочкой, вторым — моти с бантиком, дальше каждый раз столько шариков, сколько уже внутри: 1 → 2 → 4 → … → 1 024. Вода поднимается и
выносит пару к самому краю. Настоящее 3D: вода — свой расчёт (water3d.py), модели коробочки и бантиков — Sculta (models/),
свет — Blender Cycles, надписи — как в остальных механиках (mochi_style).
Размеры: диаметр шарика 0.2; коробочка 12 × 8 × 9.5 диаметров — 1 024 шарика заполняют её до краёв, вода встаёт вровень с ними.
Запуск: python3 water_box.py bake <ячеек на шарик> <с какой секунды> <кадров> <папка> [номера кадров через запятую]
        python3 water_box.py still <папка> <кадр> <масштаб от 4K> <лучей> <out.jpg>"""
import json, math, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = os.path.join(HERE, "out", "water")
R, RM = .1, .20; BX, BY, BZ = 2.4, 1.6, 1.9                    # радиусы шарика и моти; коробочка внутри
FPS, G = 30, 9.81; LEVEL = 3.9 * 2 * R; TOP = 3.3; END = 20.0   # вода без шариков; откуда падают; длина механики, с
TK = [.2, 1.5, 2.8, 4.1, 5.4, 6.7, 8.0, 9.3, 10.7, 12.2, 13.9]  # когда падает: он, она, +2, +4, … +512
TH = .045; A_ = BX * BY; VB = 4 / 3 * math.pi * R ** 3; H_ = 1 / 720        # площадь воды, объём шарика, шаг расчёта падения
srgb = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (0, 2, 4))
COL = [srgb(h) for h in ("ff4f9a", "ff6a3a", "ffbe2e", "2fd39a", "18b4dc", "3a5cff", "8f49f2", "ff3a4c")]


# ================= падение шариков =================
_dem = None


def dem():
    global _dem
    import numba as nb
    if _dem is not None: return _dem
    @nb.njit(cache=True, fastmath=True)
    def _dem(P, V, W, Q, r, d, T0, lev, t, h, ns):
        """ns шагов: тяжесть, выталкивание и сопротивление воды (lev — её высота у каждого шарика), столкновения. Стекло тонет, пара плавает."""
        n = len(P); cell = .305; nx = int(BX / cell) + 3; ny = int(BY / cell) + 3; nz = int(14 / cell); head = np.full(nx * ny * nz, -1, np.int64); nxt = np.empty(n, np.int64); cid = np.empty(n, np.int64); P0 = np.empty_like(P)
        for s in range(ns):
            tt = t + s * h; head[:] = -1
            for i in range(n):
                if T0[i] > tt: continue
                c = min(1.0, max(0.0, (lev[i] + r[i] - P[i, 2]) / (2 * r[i]))) if abs(P[i, 0]) < BX / 2 and abs(P[i, 1]) < BY / 2 else 0.0; m = (3 - 2 * c) * c * c; q = d[i] + .5 * m; sp = math.sqrt(V[i, 0] ** 2 + V[i, 1] ** 2 + V[i, 2] ** 2); k = .375 * .55 / r[i] * m / q * sp
                if i < 2: k += 3.2 * m; V[i, 0] += ((-.27 if i == 0 else .27) - P[i, 0]) * 16 * m * h; V[i, 1] += (-.46 - P[i, 1]) * 16 * m * h       # пара качается на воде и держится вместе у переднего стекла
                V[i, 2] -= G * (d[i] - m) / q * h; dm = 1 / (1 + h * k)
                for c_ in range(3): V[i, c_] *= dm; P0[i, c_] = P[i, c_]; P[i, c_] += V[i, c_] * h
                a = min(nx - 1, max(0, int((P[i, 0] + BX / 2) / cell) + 1)); b = min(ny - 1, max(0, int((P[i, 1] + BY / 2) / cell) + 1)); c_ = min(nz - 1, max(0, int(P[i, 2] / cell))); cid[i] = (c_ * ny + b) * nx + a; nxt[i] = head[cid[i]]; head[cid[i]] = i
            for it in range(3):
                dx = P[1, 0] - P[0, 0]; dy = P[1, 1] - P[0, 1]; dz = P[1, 2] - P[0, 2]; e = math.sqrt(dx * dx + dy * dy + dz * dz); w = r[0] + r[1] - e
                if T0[1] <= tt and w > 0:                                                                  # пара касается щеками
                    w *= .5 / e; P[0, 0] -= dx * w; P[0, 1] -= dy * w; P[0, 2] -= dz * w; P[1, 0] += dx * w; P[1, 1] += dy * w; P[1, 2] += dz * w
                for i in range(n):
                    if T0[i] > tt: continue
                    c0 = cid[i]; a_ = c0 % nx; b_ = c0 // nx % ny; c_ = c0 // nx // ny
                    for cc in range(max(0, c_ - 1), min(nz, c_ + 2)):
                        for bb in range(max(0, b_ - 1), min(ny, b_ + 2)):
                            for aa in range(max(0, a_ - 1), min(nx, a_ + 2)):
                                j = head[(cc * ny + bb) * nx + aa]
                                while j >= 0:
                                    if j > i and j > 1:
                                        dx = P[j, 0] - P[i, 0]; dy = P[j, 1] - P[i, 1]; dz = P[j, 2] - P[i, 2]; d2 = dx * dx + dy * dy + dz * dz; L = r[i] + r[j]
                                        if 1e-12 < d2 < L * L:
                                            e = math.sqrt(d2); mi = d[i] * r[i] ** 3 * (12 if i < 2 else 1); mj = d[j] * r[j] ** 3; wi = mj / (mi + mj); w = (L - e) / e; u = w * wi; o = w * (1 - wi); uz, oz = u, o
                                            if i < 2 and dz > 0 and j > 1: uz = 0.0; oz = w                       # шарики скатываются с моти, а не топят его
                                            P[i, 0] -= dx * u; P[i, 1] -= dy * u; P[i, 2] -= dz * uz; P[j, 0] += dx * o; P[j, 1] += dy * o; P[j, 2] += dz * oz
                                    j = nxt[j]
                    fl = r[i] - (0.0 if abs(P[i, 0]) < BX / 2 and abs(P[i, 1]) < BY / 2 else TH)
                    if P[i, 2] < fl: P[i, 2] = fl
                    if P[i, 2] < BZ + r[i]:
                        for c in range(2):
                            L = (BX if c == 0 else BY) / 2; M = (BY if c == 0 else BX) / 2 + TH; g = 1.0 if P[i, c] > 0 else -1.0; u = P[i, c] * g
                            if abs(P[i, 1 - c]) > M or u < L - r[i] or u > L + TH + r[i]: continue
                            a = min(max(u, L), L + TH); b = min(P[i, 2], BZ); dx = u - a; dz = P[i, 2] - b; e = math.sqrt(dx * dx + dz * dz)
                            if e > 1e-9:
                                if e < r[i]: P[i, c] = (a + dx / e * r[i]) * g; P[i, 2] = b + dz / e * r[i]
                            else: P[i, c] = (L - r[i] if u < L + TH / 2 else L + TH + r[i]) * g
                    if P[i, 0] < -3.6 + r[i]: P[i, 0] = -3.6 + r[i]
                    if P[i, 0] > 2.75 - r[i]: P[i, 0] = 2.75 - r[i]
                    if P[i, 1] > 2.3 - r[i]: P[i, 1] = 2.3 - r[i]
            for i in range(n):
                if T0[i] > tt: continue
                vz = V[i, 2]
                for c in range(3): V[i, c] = (P[i, c] - P0[i, c]) / h
                if P[i, 2] < r[i] * 1.02: V[i, 0] *= .996; V[i, 1] *= .996
                if P[i, 2] < r[i] - .5 * TH and vz < -.5: V[i, 2] = -.38 * vz                                  # упал мимо, на пол комнаты: подпрыгивает
                W[i, 0] += (-V[i, 1] / r[i] - W[i, 0]) * h * 4; W[i, 1] += (V[i, 0] / r[i] - W[i, 1]) * h * 4                # катятся туда, куда едут
                a, b, c, e = Q[i]; ox, oy, oz = W[i]; g = .5 * h; Q[i, 0] = a + g * (-ox * b - oy * c - oz * e); Q[i, 1] = b + g * (ox * a + oy * e - oz * c); Q[i, 2] = c + g * (oy * a + oz * b - ox * e); Q[i, 3] = e + g * (oz * a + ox * c - oy * b); Q[i] /= math.sqrt((Q[i] ** 2).sum())
    return _dem


class Balls:
    def __init__(s):
        rg = np.random.default_rng(4); T, P, r, d = [TK[0], TK[1]], [[-.30, -.36, TOP + .1], [.30, -.40, TOP + .1]], [RM, RM], [.30, .30]
        for k in range(2, len(TK)):
            n = 2 ** (k - 1); lay = max(1, math.ceil(n / 40)); pts = []; sp = min(1.7, .36 * k)          # дождь растянут по высоте
            while len(pts) < n:
                l = len(pts) * lay // n; q = np.array([rg.uniform(-.88, .88) * (BX / 2 - R), rg.uniform(-.84, .84) * (BY / 2 - R), TOP + l * 2.3 * R + rg.uniform(0, sp)])
                if all(np.linalg.norm(q - o) > 2.15 * R for o in pts): pts.append(q)
            T += [TK[k]] * n; P += pts; r += [R] * n; d += [2.5] * n
        n = len(P); s.T0, s.P, s.r, s.d = (np.array(a, float) for a in (T, P, r, d)); s.V = np.zeros((n, 3)); s.V[:, 2] = -1.0; s.W = rg.normal(0, 3, (n, 3)); s.Q = rg.normal(0, 1, (n, 4)); s.Q /= np.linalg.norm(s.Q, axis=1)[:, None]; s.t = 0.0; s.k = 0
    def level(s):                                                                                        # ровная вода: исходная + вытесненное
        L = LEVEL; ok = (s.T0 <= s.t) & (np.abs(s.P[:, 0]) < BX / 2) & (np.abs(s.P[:, 1]) < BY / 2)
        for _ in range(12): c = np.clip((L + s.r - s.P[:, 2]) / (2 * s.r), 0, 1); L = LEVEL + (ok * (3 - 2 * c) * c * c * 4 / 3 * math.pi * s.r ** 3).sum() / A_
        return L
    def go(s, t, lev=None):
        """До момента t; lev — высота воды у каждого шарика (без него — ровная вода)."""
        k = int(round(t / H_))
        while s.k < k: n = min(8, k - s.k); dem()(s.P, s.V, s.W, s.Q, s.r, s.d, s.T0, np.full(len(s.P), s.level()) if lev is None else lev, s.k * H_, H_, n); s.k += n; s.t = s.k * H_
    def live(s, z=3.3): return np.flatnonzero((s.T0 <= s.t) & (s.P[:, 2] < z))


# ================= вода =================
def bake(cells, t0, nf, folder, keep):
    """cells — ячеек на диаметр шарика; до t0 вода ровная, дальше nf кадров с брызгами; keep — какие кадры сохранить («все» — каждый)."""
    import water3d as W3
    from scipy.ndimage import uniform_filter
    D = Balls(); f0 = int(round(t0 * FPS)); D.go(f0 / FPS); o = np.array([BX / 2, BY / 2, 0]); dx = 2 * R / cells; os.makedirs(folder, exist_ok=True); a = time.time(); w = W3.Water(round(BX / dx), round(BY / dx), round(3.1 / dx), dx, RM); i = D.live(3.2); lev = D.level(); print("частиц", f"{w.fill(lev, D.P[i] + o, D.r[i]):,}", "сетка", w.n, "уровень", round(lev, 3), "шариков", len(i), flush=True); lv = None
    for f in range(f0 + 1, f0 + nf + 1):
        v = max(w.vmax(), np.abs(D.V[D.live(3.2)]).max() if len(D.live(3.2)) else 0, 1.0); n = int(np.clip(math.ceil(v / FPS / dx / 3.2), 2, 9)); it = 0
        for s in range(n):
            A = D.P.copy(); D.go((f - 1 + (s + 1) / n) / FPS, lv); i = D.live(3.2); it = max(it, w.step(1 / FPS / n, A[i] + o, D.P[i] + o, D.r[i])[1]); L = w.levels(D.level()); m1, m2 = (uniform_filter(L, max(1, int(q * 2.2 / dx)), mode="nearest") for q in (R, RM)); ij = tuple(np.clip(((D.P[:, :2] + o[:2]) / dx).astype(int), 0, np.array(w.n[:2]) - 1).T); lv = np.where(np.arange(len(D.P)) < 2, m2[ij], m1[ij])
        if keep == "все" or f in keep:
            v_, t_, h_ = w.mesh(D.P[i] + o, D.r[i]); i = D.live(); np.savez(os.path.join(folder, f"w{f:04d}.npz"), v=v_ - o.astype(np.float32), t=t_, h=h_, P=D.P[i], Q=D.Q[i], r=D.r[i], id=i, V=D.V[i], n=int((D.P[i, 2] < np.minimum(lv[i] + R, BZ)).sum()))
        z = w.x[:, 2]; print(f"кадр {f} ({f / FPS:.2f} с): шагов {n}, итераций {it}, брызги до {z.max():.2f}, вода {np.percentile(z, 50) * 2:.2f}, пара {D.P[0, 2]:.2f} {D.P[1, 2]:.2f}, в воде {(D.P[i, 2] < lv[i]).sum()}; {time.time() - a:.0f} с", flush=True)


# ================= блики солнца на дне =================
SUN = np.array([.34, -.40, -1.0]); SUN /= np.linalg.norm(SUN); SUNW = 52000                      # солнце сзади-слева сверху; толщина стекла
MX, MY, MS = -3.2, -4.2, 6.8                                                                   # карта бликов на плоскости дна: левый нижний угол и размер


_run = None


def caustics(H, P=None, rad=None, tint=None, n=2048, per=2):
    """Карта света на полу: лучи солнца преломляются в воде, стенках и стеклянных шариках (P, col — где они и какого цвета); у каждого цвета
    свой показатель преломления — отсюда радужная кромка. 1 — столько же света, сколько без коробочки."""
    global _run
    import numba as nb
    from scipy.ndimage import gaussian_filter, maximum_filter
    if _run is None:
        @nb.njit(parallel=True, cache=True, fastmath=True)
        def _run(H, g, d, ior, n, per, M, P, rad, tint, G, gc, go, need, zs, ch):
            X, Y = BX / 2, BY / 2; nh, mh = H.shape; q = n / MS; cell = 1 / per; T = M.shape[0]; st = .0125; ng, nm = 1.45, need.shape[0]
            def h_(x, y): a = min(max((x + X) / g, 0.0), nh - 1.001); b = min(max((y + Y) / g, 0.0), mh - 1.001); i = int(a); j = int(b); a -= i; b -= j; return (H[i, j] * (1 - a) + H[i + 1, j] * a) * (1 - b) + (H[i, j + 1] * (1 - a) + H[i + 1, j + 1] * a) * b
            for th in nb.prange(T):
                for u in range(th, n * per, T):
                    for w in range(n * per):
                        if not need[u * nm // (n * per), w * nm // (n * per)]: M[th, u // per, w // per] += 1.0; continue
                        px = MX + (u + .5) * cell / q; py = MY + (w + .5) * cell / q; t0 = zs / -d[2]; x = px - d[0] * t0; y = py - d[1] * t0; z = zs; dx, dy, dz = d[0], d[1], d[2]; wt = 1.0; wet = False; ins = False; hit = 0
                        for step in range(900):
                            ox, oy, oz = x, y, z; x += dx * st; y += dy * st; z += dz * st
                            # шарик на пути: вошёл, прошёл насквозь, вышел — фокусирует свет в цветной зайчик
                            a = int((x - go[0]) / gc); b = int((y - go[1]) / gc); c = int((z - go[2]) / gc)
                            if hit < 6 and 0 <= a < G.shape[0] and 0 <= b < G.shape[1] and 0 <= c < G.shape[2]:
                                for m in range(G.shape[3]):
                                    i = G[a, b, c, m]
                                    if i < 0: break
                                    ex, ey, ez = x - P[i, 0], y - P[i, 1], z - P[i, 2]; R = rad[i]
                                    if ex * ex + ey * ey + ez * ez < R * R:
                                        if tint[i, 0] < 0: wt = 0.0; break                                       # моти непрозрачный
                                        ex, ey, ez = ox - P[i, 0], oy - P[i, 1], oz - P[i, 2]; B = ex * dx + ey * dy + ez * dz; D = B * B - ex * ex - ey * ey - ez * ez + R * R
                                        if D <= 0: break
                                        t = -B - math.sqrt(D); ex += dx * t; ey += dy * t; ez += dz * t; nx, ny, nz = ex / R, ey / R, ez / R; co = -(dx * nx + dy * ny + dz * nz)
                                        if co <= .02: break
                                        e = (ior if wet else 1.0) / ng; k = 1 - e * e * (1 - co * co)
                                        if k <= 0: break
                                        k = math.sqrt(k); dx = e * dx + (e * co - k) * nx; dy = e * dy + (e * co - k) * ny; dz = e * dz + (e * co - k) * nz; B = ex * dx + ey * dy + ez * dz; ex -= 2 * B * dx; ey -= 2 * B * dy; ez -= 2 * B * dz; nx, ny, nz = ex / R, ey / R, ez / R; co = dx * nx + dy * ny + dz * nz; e = 1 / e; k = 1 - e * e * (1 - co * co)
                                        if k <= 0: wt = 0.0; break
                                        k = math.sqrt(k); dx = e * dx + (k - e * co) * nx; dy = e * dy + (k - e * co) * ny; dz = e * dz + (k - e * co) * nz; x = P[i, 0] + ex * 1.001; y = P[i, 1] + ey * 1.001; z = P[i, 2] + ez * 1.001; wt *= tint[i, ch] * (.2 + .8 * min(1.0, 1.6 * co)); hit += 1; break
                                if wt == 0: break
                            now = abs(x) < X and abs(y) < Y and z < BZ
                            if z <= (0.0 if now or ins else -TH):                                          # пол
                                t = (z - (0.0 if now or ins else -TH)) / dz; x -= dx * t; y -= dy * t; break
                            if now != ins and oz < BZ and z < BZ:                                          # сквозь стенку
                                sx = (abs(ox) < X) != (abs(x) < X)
                                if now:
                                    if z < h_(x, y):
                                        if sx: dy /= ior; dz /= ior; dx = math.copysign(math.sqrt(1 - dy * dy - dz * dz), dx)
                                        else: dx /= ior; dz /= ior; dy = math.copysign(math.sqrt(1 - dx * dx - dz * dz), dy)
                                        wet = True
                                    wt *= .9; ins = True
                                elif wet:
                                    s2 = ((dy * dy if sx else dx * dx) + dz * dz) * ior * ior
                                    if s2 >= 1:
                                        x, y, z = ox, oy, oz
                                        if sx: dx = -dx
                                        else: dy = -dy
                                    else:
                                        if sx: dy *= ior; dx = math.copysign(math.sqrt(1 - s2), dx)
                                        else: dx *= ior; dy = math.copysign(math.sqrt(1 - s2), dy)
                                        dz *= ior; wet = False; ins = False; wt *= .9
                                else: ins = False; wt *= .9
                            elif now and not ins: ins = True                                               # сверху в коробочку
                            elif oz >= BZ > z and abs(x) < X + TH and abs(y) < Y + TH: wt *= .3           # торец стекла — тонкая тень
                            if ins and not wet and z < h_(x, y):
                                hx = (h_(x + g, y) - h_(x - g, y)) / (2 * g); hy = (h_(x, y + g) - h_(x, y - g)) / (2 * g); l = 1 / math.sqrt(1 + hx * hx + hy * hy); a_, b_, c_ = -hx * l, -hy * l, l; co = -(dx * a_ + dy * b_ + dz * c_)
                                if co < .05: wt = 0.0; break
                                e = 1 / ior; k = math.sqrt(1 - e * e * (1 - co * co)); dx = e * dx + (e * co - k) * a_; dy = e * dy + (e * co - k) * b_; dz = e * dz + (e * co - k) * c_; wt *= .98 * (1 - (1 - co) ** 5); wet = True
                            if dz > -.03: wt = 0.0; break
                        if wt == 0: continue
                        if not ins: e = TH / -d[2]; x -= d[0] * e; y -= d[1] * e                          # пол комнаты ниже дна: координата — вдоль луча солнца
                        a_ = (x - MX) * q - .5; b_ = (y - MY) * q - .5; i = math.floor(a_); j = math.floor(b_); a_ -= i; b_ -= j
                        if 0 <= i < n - 1 and 0 <= j < n - 1: M[th, i, j] += wt * (1 - a_) * (1 - b_); M[th, i + 1, j] += wt * a_ * (1 - b_); M[th, i, j + 1] += wt * (1 - a_) * b_; M[th, i + 1, j + 1] += wt * a_ * b_
    g = BX / (H.shape[0] - 1); H = gaussian_filter(H, .8).astype(np.float64); C = []; P = np.zeros((0, 3)) if P is None else P.astype(float); rad = np.zeros(0) if rad is None else rad; tint = np.zeros((0, 3)) if tint is None else tint; gc = 2.05 * R; go = np.array([-BX / 2 - 3 * R, -BY / 2 - 3 * R, -.05]); G = np.full((int((BX + 6 * R) / gc) + 1, int((BY + 6 * R) / gc) + 1, int(3.8 / gc) + 1, 12), -1, np.int32); cn = np.zeros(G.shape[:3], int)
    for i, (p, R_) in enumerate(zip(P, rad)):                                                                      # в какие клетки попадает шарик
        lo, hi = ((p - R_ - go) / gc).astype(int), ((p + R_ - go) / gc).astype(int)
        for a in range(max(0, lo[0]), min(G.shape[0], hi[0] + 1)):
            for b in range(max(0, lo[1]), min(G.shape[1], hi[1] + 1)):
                for c in range(max(0, lo[2]), min(G.shape[2], hi[2] + 1)):
                    if cn[a, b, c] < 12: G[a, b, c, cn[a, b, c]] = i; cn[a, b, c] += 1
    nm = 256; need = np.zeros((nm, nm), bool); x = MX + (np.arange(nm) + .5) / nm * MS; y = MY + (np.arange(nm) + .5) / nm * MS; k = SUN / -SUN[2]
    for z in np.linspace(0, BZ, 60): need |= (np.abs(x - k[0] * z) < BX / 2 + .1)[:, None] & (np.abs(y - k[1] * z) < BY / 2 + .1)[None]
    for p, R_ in zip(P, rad): need |= np.hypot(x[:, None] - p[0] - k[0] * p[2], y[None] - p[1] - k[1] * p[2]) < 1.35 * R_
    zs = max(BZ, (P[:, 2] + rad).max() if len(P) else 0) + .01
    for ch, ior in enumerate((1.322, 1.333, 1.346)): M = np.zeros((4, n, n)); _run(H, g, SUN, ior, n, per, M, P, rad, tint, G, gc, go, need, zs, ch); C.append(gaussian_filter(M.sum(0) / per ** 2, n / 2048 * 1.2))
    return np.stack(C, -1).astype(np.float32)


# ================= сцена и кадр =================
def load(n):
    """Модель из Sculta: вершины и грани."""
    V, F = [], []
    for ln in open(os.path.join(HERE, "models", n + ".obj")):
        if ln.startswith("v "): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith("f "): F.append([int(x.split("/")[0]) - 1 for x in ln.split()[1:]])
    return V, F


def face(kind, look=0, n=1024):
    """Лицо моти из остальных механик — текстурой на прозрачном фоне."""
    from PIL import Image, ImageDraw
    import mochi_style as M
    im = Image.new("RGBA", (n * 2, n * 2), (255, 236, 242, 0)); r = n; ImageDraw.Draw(im); M.draw_face(ImageDraw.Draw(im), kind, look, r + look * r * .13, r, r * 1.05, r * .36, r, r / 42, r, r); return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255


def scene(folder, f, faces=("happy", "happy")):
    import bpy
    from mathutils import Vector, Matrix, Euler
    from bpy_extras.object_utils import world_to_camera_view
    from scipy.ndimage import map_coordinates
    Z_ = np.load(os.path.join(folder, f"w{f:04d}.npz")); P, Q, r, ids = Z_["P"], Z_["Q"], Z_["r"], Z_["id"]; cid = ids * 5 % 8; cl = np.array(COL)
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; C = s.collection; D = bpy.data
    def mat(n, col, rough=.5, coat=0.0, ramp=None):
        m = D.materials.new(n); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .03
        if ramp:                                                                                         # плавный переход цвета по высоте
            g = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value = ramp[0]; cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements
            while len(e) < len(ramp[1]): e.new(.5)
            for i, (q, c) in enumerate(ramp[1]): e[i].position = q; e[i].color = (*srgb(c), 1)
            nt.links.new(g.outputs["Position"], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], p.inputs["Base Color"])
        return m
    def glass(n, col, ior, depth, glow, vol=None):                                                       # долгие блуждания луча в стекле заканчиваются мягким светом: без чёрных кромок и быстрее
        m = D.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); new = nt.nodes.new; out, gl, em, mx, lp, gt = new("ShaderNodeOutputMaterial"), new("ShaderNodeBsdfGlass"), new("ShaderNodeEmission"), new("ShaderNodeMixShader"), new("ShaderNodeLightPath"), new("ShaderNodeMath"); gl.inputs["Color"].default_value = (*col, 1); gl.inputs["IOR"].default_value = ior; gl.inputs["Roughness"].default_value = 0; em.inputs[0].default_value = (*glow, 1); em.inputs[1].default_value = 1; gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = depth - .5
        nt.links.new(lp.outputs["Ray Depth"], gt.inputs[0]); nt.links.new(gt.outputs[0], mx.inputs[0]); nt.links.new(gl.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
        if vol: ab = new("ShaderNodeVolumeAbsorption"); ab.inputs["Color"].default_value = (*vol[0], 1); ab.inputs["Density"].default_value = vol[1]; ve = new("ShaderNodeEmission"); ve.inputs[0].default_value = (*vol[2], 1); ve.inputs[1].default_value = vol[3]; ad = new("ShaderNodeAddShader"); nt.links.new(ab.outputs[0], ad.inputs[0]); nt.links.new(ve.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs["Volume"])
        return m
    def obj(n, me, m=None):
        o = D.objects.new(n, me); C.objects.link(o)
        if m: me.materials.append(m)
        return o
    def mesh(n, v, t, smooth=True, nrm=False):
        me = D.meshes.new(n)
        if isinstance(t, np.ndarray):
            v = np.asarray(v, np.float32); t = np.asarray(t, np.int32); k = t.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(t.size); me.loops.foreach_set("vertex_index", t.ravel()); me.polygons.add(len(t)); me.polygons.foreach_set("loop_start", np.arange(0, t.size, k, dtype=np.int32)); me.update(calc_edges=True)
        else: me.from_pydata(v, [], t)
        me.validate(); me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), smooth)); me.update()
        if nrm:                                                                                          # нормали по площади граней: большие стенки остаются идеально ровными
            N = np.zeros((len(v), 3))
            for p in me.polygons: N[list(p.vertices)] += np.array(p.normal) * p.area
            me.normals_split_custom_set_from_vertices(N / np.linalg.norm(N, axis=1)[:, None])
        return me
    quad = lambda n, p, m: obj(n, mesh(n, p, np.array([[0, 1, 2, 3]]), False), m)
    # комната-коробка в закатных цветах ролика: открыта спереди
    X0, X, Y0, Y1, Z = -3.6, 2.75, -9.0, 2.3, 3.6; sky = ((0, Z), ((0, "ff9d5c"), (.42, "f2606a"), (1, "8a2f78"))); room = D.collections.new("пол и стены"); peb = D.collections.new("шарики")
    wl = mat("стены", (1, 1, 1), .9, ramp=sky); quad("пол", ((X0, Y0, 0), (X, Y0, 0), (X, Y1, 0), (X0, Y1, 0)), mat("пол", srgb("eba98c"), .5, .15)); quad("зад", ((X0, Y1, 0), (X, Y1, 0), (X, Y1, Z), (X0, Y1, Z)), wl)
    quad("лево", ((X0, Y0, 0), (X0, Y1, 0), (X0, Y1, Z), (X0, Y0, Z)), mat("лево", (1, 1, 1), .9, ramp=((0, Z), ((0, "b0447c"), (1, "4d2168"))))); quad("право", ((X, Y0, 0), (X, Y1, 0), (X, Y1, Z), (X, Y0, Z)), mat("право", (1, 1, 1), .9, ramp=((0, Z), ((0, "ffb45e"), (1, "e0526a")))))
    an = [(i // 9 * 8 + i % 9) * math.pi / 16 for i in range(36)]; cs = [(i // 9 * .5 + .25) * math.pi for i in range(36)]                     # белое донышко внутри: шарики лежат прямо на нём, видна сетка бликов
    obj("дно", mesh("дно", [(1.138 * math.copysign(1, math.cos(c)) + .05 * math.cos(t), .738 * math.copysign(1, math.sin(c)) + .05 * math.sin(t), TH + .0015) for t, c in zip(an, cs)], [list(range(36))], False), mat("дно", srgb("f3fbff"), .6))
    for o in list(C.objects): room.objects.link(o)
    def light(n, loc, sx, sy, e, col, rot=(0, 0, 0), cam=True): l = D.lights.new(n, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = sx, sy; l.energy = e; l.color = col; o = D.objects.new(n, l); C.objects.link(o); o.location = loc; o.rotation_euler = rot; o.visible_camera = cam; return o
    light("окно", (0, 0, Z), 3.4, 2.4, 130, (1, .90, .80)); light("перед", (-.6, -8.5, 3.0), 4.5, 2.2, 45, (1, .86, .90), (math.radians(72), 0, 0), False)
    # два солнца: пол получает карту бликов с зайчиками шариков, шарики — только блики воды
    L_ = 30.0; tgt = np.array([.25, -.35, TH]); pos = tgt - SUN * L_; rot = Vector(SUN).to_track_quat("-Z", "Y"); Rm = np.array(rot.to_matrix()); hw = 3.6; ng = 2048; u, w_ = np.meshgrid((np.arange(ng) + .5) / ng * 2 * hw - hw, (np.arange(ng) + .5) / ng * 2 * hw - hw); dr = u[..., None] * Rm[:, 0] + w_[..., None] * Rm[:, 1] - L_ * Rm[:, 2]; t_ = (TH - pos[2]) / dr[..., 2]; fx, fy = pos[0] + dr[..., 0] * t_, pos[1] + dr[..., 1] * t_; e_ = lambda v, lo, hi, q: 1 / (1 + np.exp(-(v - lo) / q)) / (1 + np.exp((v - hi) / q)); tint = np.where((ids < 2)[:, None], -1.0, (.35 + .65 * cl[cid]) * .9)
    for name, ca, blur, got in (("солнце на пол", caustics(Z_["h"], P, r, tint), .006, room), ("солнце на шарики", caustics(Z_["h"], n=1024, per=1), .05, peb)):
        nn = ca.shape[0]; go = np.stack([map_coordinates(ca[..., c_], [(fx - MX) / MS * nn - .5, (fy - MY) / MS * nn - .5], order=1, mode="nearest") for c_ in range(3)], -1); go *= (e_(fx, -1.75, 2.35, .03) * e_(fy, -2.35, 1.35, .03))[..., None]                 # пятно солнца на полу
        im = D.images.new(name, ng, ng, float_buffer=True, alpha=False); im.colorspace_settings.name = "Linear Rec.709"; im.pixels.foreach_set(np.concatenate([go, np.ones(go.shape[:2] + (1,))], -1).astype(np.float32).ravel())
        l = D.lights.new(name, "SPOT"); l.energy = SUNW; l.color = (1, .87, .64); l.spot_size = 2 * math.atan(hw * 1.5 / L_); l.spot_blend = 0; l.shadow_soft_size = blur; o = D.objects.new(name, l); C.objects.link(o); o.location = pos; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = rot; o.light_linking.receiver_collection = got; o.light_linking.blocker_collection = got
        l.use_nodes = True; nt = l.node_tree; em = next(n_ for n_ in nt.nodes if n_.type == "EMISSION"); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Normal"], sp.inputs[0]); cb = nt.nodes.new("ShaderNodeCombineXYZ"); it = nt.nodes.new("ShaderNodeTexImage"); it.image = im; it.extension = "CLIP"
        for a_ in (0, 1): m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "DIVIDE"; nt.links.new(sp.outputs[a_], m1.inputs[0]); nt.links.new(sp.outputs[2], m1.inputs[1]); m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY_ADD"; nt.links.new(m1.outputs[0], m2.inputs[0]); m2.inputs[1].default_value = -L_ / (2 * hw); m2.inputs[2].default_value = .5; nt.links.new(m2.outputs[0], cb.inputs[a_])
        nt.links.new(cb.outputs[0], it.inputs[0]); nt.links.new(it.outputs[0], em.inputs["Color"])
    w = D.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, .72, .74, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .30
    # стекло и вода
    tk = obj("стекло", mesh("стекло", *load("tank"), nrm=True), glass("стекло", (.965, 1, .988), 1.5, 7, (.62, .52, .50))); tk.visible_shadow = False
    v = Z_["v"].copy(); v[:, 2] += TH; wo = obj("вода", mesh("вода", v, Z_["t"]), glass("вода", (1, 1, 1), 1.333, 10, (.30, .50, .54), ((.10, .80, .95), .85, (.02, .50, .70), .095))); wo.visible_shadow = False
    # стеклянные шарики с закрученными лепестками внутри
    a_ = np.linspace(0, 2 * math.pi, 64, endpoint=False); b_ = np.linspace(0, math.pi, 33)[1:-1]; sv = np.concatenate([[[0, 0, 1]], np.stack([np.outer(np.sin(b_), np.cos(a_)), np.outer(np.sin(b_), np.sin(a_)), np.repeat(np.cos(b_)[:, None], 64, 1)], -1).reshape(-1, 3), [[0, 0, -1]]]); sf = [(0, 1 + i, 1 + (i + 1) % 64) for i in range(64)] + [(1 + j * 64 + i, 1 + (j + 1) * 64 + i, 1 + (j + 1) * 64 + (i + 1) % 64, 1 + j * 64 + (i + 1) % 64) for j in range(30) for i in range(64)] + [(1 + 30 * 64 + i, len(sv) - 1, 1 + 30 * 64 + (i + 1) % 64) for i in range(64)]; MB = []
    for c, col in enumerate(COL):
        tn = tuple(.80 + .20 * q for q in col); me = mesh(f"шар{c}", (sv * R).tolist(), sf); me.materials.append(glass(f"шар{c}", tn, 1.48, 11, tuple(.45 * q for q in tn))); lv, lf = [], []; rr = R * .93
        for k in range(4):
            for i in range(41):
                q = i / 20 - 1; an = k * math.pi / 2 + q * 1.25; ww = rr * math.sqrt(max(0, 1 - q * q)) * .97; lv += [(.06 * ww * math.cos(an), .06 * ww * math.sin(an), q * rr), (ww * math.cos(an), ww * math.sin(an), q * rr)]
                if i: j = len(lv); lf.append((j - 4, j - 3, j - 1, j - 2))
        mi = mesh(f"лепестки{c}", lv, lf); mi.materials.append(mat(f"леп{c}", col, .35, .3)); MB.append((me, mi))
    for i, p, q in zip(ids, P, Q):
        if i < 2: continue
        for x_, shell in zip(MB[i * 5 % 8], (True, False)):
            o = D.objects.new(f"m{i}", x_); C.objects.link(o); peb.objects.link(o); o.location = p + [0, 0, TH]; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q
            if shell: o.visible_shadow = False
    # пара моти: лицо из остальных механик, бантик и бабочка из Sculta, между ними красная нить
    bow = load("bow"); ends = []
    for i, p, vel in zip(ids, P, Z_["V"]):
        if i > 1: continue
        m = D.materials.new(f"моти{i}"); m.use_nodes = True; nt = m.node_tree; pr = nt.nodes["Principled BSDF"]; pr.inputs["Roughness"].default_value = .38; pr.inputs["Coat Weight"].default_value = .35; pr.inputs["Coat Roughness"].default_value = .06; tx = face(faces[i])[::-1]; im = D.images.new(f"лицо{i}", tx.shape[1], tx.shape[0], alpha=True); im.pixels.foreach_set(tx.astype(np.float32).ravel()); im.alpha_mode = "CHANNEL_PACKED"
        tc, sp, cb, it, mx, fr, mu = (nt.nodes.new("ShaderNode" + q) for q in ("TexCoord", "SeparateXYZ", "CombineXYZ", "TexImage", "Mix", "Math", "Math")); it.image = im; it.extension = "CLIP"; mx.data_type = "RGBA"; mx.inputs[6].default_value = (*srgb("ffdfe9"), 1); nt.links.new(tc.outputs["Object"], sp.inputs[0])
        for a, k in ((0, 0), (2, 1)): ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = .5 / RM; ma.inputs[2].default_value = .5; nt.links.new(sp.outputs[a], ma.inputs[0]); nt.links.new(ma.outputs[0], cb.inputs[k])
        fr.operation = "LESS_THAN"; fr.inputs[1].default_value = 0; nt.links.new(sp.outputs[1], fr.inputs[0]); mu.operation = "MULTIPLY"; nt.links.new(fr.outputs[0], mu.inputs[0]); nt.links.new(it.outputs["Alpha"], mu.inputs[1]); nt.links.new(cb.outputs[0], it.inputs[0]); nt.links.new(mu.outputs[0], mx.inputs[0]); nt.links.new(it.outputs["Color"], mx.inputs[7]); nt.links.new(mx.outputs[2], pr.inputs["Base Color"]); nt.links.new(mx.outputs[2], pr.inputs["Emission Color"]); pr.inputs["Emission Strength"].default_value = .10
        sg = -1 if i == 0 else 1; roll = .10 * math.sin(f / FPS * 2.3 + i * 2) + float(np.clip(vel[0], -.8, .8)) * .25; M0 = Matrix.Translation(Vector(p) + Vector((0, 0, TH))) @ Euler((-.40, roll, -sg * .16)).to_matrix().to_4x4(); me = mesh(f"моти{i}", (sv * RM * [1.02, 1.02, .95]).tolist(), sf); o = obj(f"моти{i}", me, m); o.matrix_world = M0; peb.objects.link(o)
        bm = mesh(f"бант{i}", *bow); o = obj(f"бант{i}", bm, mat(f"бант{i}", srgb("3a2848" if i == 0 else "ff4e80"), .4, .3)); peb.objects.link(o); at, rt, k = ((0, -.88, -.50), (.55, 0, 0), .058) if i == 0 else ((.44, -.34, .80), (-.35, .42, 0), .080); o.matrix_world = M0 @ Matrix.Translation(Vector(at) * RM) @ Euler(rt).to_matrix().to_4x4() @ Matrix.Diagonal((k * RM / .165, k * RM / .165, k * RM / .165, 1)); ends.append(M0 @ Vector((-sg * RM * .97, -.2 * RM, .14 * RM)))
    if len(ends) == 2:
        cu = D.curves.new("нить", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .008; sp = cu.splines.new("POLY"); sp.points.add(24)
        for k, pt in enumerate(sp.points): q = k / 24; a = ends[0].lerp(ends[1], q); pt.co = (a.x, a.y - .02 * math.sin(math.pi * q), a.z - .035 * math.sin(math.pi * q), 1)
        o = obj("нить", cu, mat("нить", srgb("e8204a"), .5)); peb.objects.link(o)
    c = D.cameras.new("cam"); cam = D.objects.new("cam", c); C.objects.link(cam); s.camera = cam; cam.location = (0, -7.2, 3.10); cam.rotation_euler = (Vector((0, 0, 1.24)) - cam.location).to_track_quat("-Z", "Y").to_euler(); c.lens = 40; c.shift_x = -.075; c.dof.use_dof = True; c.dof.focus_distance = 6.9; c.dof.aperture_fstop = 5.6; s.render.resolution_x, s.render.resolution_y = 3840, 2160; bpy.context.view_layer.update()
    heads = [[*world_to_camera_view(s, cam, Vector(p) + Vector((0, 0, TH + RM * 1.05)))[:2]] for i, p in zip(ids, P) if i < 2]; return bpy, s, {"n": int(Z_["n"]), "heads": heads, "шариков": len(ids)}


def hud(im, n, heads, k=11, target=1024):
    """Левая колонка ролика (#11, название, счётчик, TOTAL) и сердечки над парой — в любом размере кадра."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    import mochi_style as M
    im = im.convert("RGBA"); q = im.width / 1920; lay = Image.new("RGBA", (int(720 * q), im.height), (0, 0, 0, 0)); font = lambda z: ImageFont.truetype(M.F_TXT, int(round(z * q))); cx = 265 * q
    def text(y, t, z, col):
        f = font(z)
        while f.getlength(t) > 520 * q: z -= 2; f = font(z)
        x = cx - f.getlength(t) / 2; sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 2 * q, y * q + 3 * q), t, font=f, fill=(0, 0, 0, 190)); lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3 * q))); ImageDraw.Draw(lay).text((x, y * q), t, font=f, fill=col)
    d = ImageDraw.Draw(lay); f = font(34); tw = f.getlength(f"#{k}"); y = 270; d.rounded_rectangle((cx - tw / 2 - 20 * q, y * q, cx + tw / 2 + 20 * q, (y + 52) * q), 26 * q, fill=M.PINK + (255,)); d.text((cx - tw / 2, (y + 6) * q), f"#{k}", font=f, fill=M.WHITE); y += 76; words = M.NAMES[k].split(); rows = [""]
    for wd in words:
        t = (rows[-1] + " " + wd).strip()
        if rows[-1] and font(58).getlength(t) > 470 * q: rows.append(wd)
        else: rows[-1] = t
    for t in rows: text(y, t, 58, M.WHITE); y += 70
    y += 25; text(y, f"{n:,}", 150, M.WHITE); text(y + 190, "BALLS", 34, (255, 190, 212)); text(y + 270, f"{M.total_count(k, n, target):,}", 52, M.GOLD); text(y + 336, "TOTAL IN THIS VIDEO", 24, (236, 214, 170))
    a = lay.getchannel("A").filter(ImageFilter.GaussianBlur(16 * q)).point(lambda v: int(min(255, v * 2.2) * .6)); sh = Image.new("RGBA", lay.size, (8, 6, 18, 0)); sh.putalpha(a); im.alpha_composite(sh); im.alpha_composite(lay); K = 3
    for hx, hy in heads:
        z = 15 * q; w = int(z * 4); h = Image.new("RGBA", (w * K, w * K), (0, 0, 0, 0)); M.draw_heart(ImageDraw.Draw(h), w * K / 2, w * K / 2, z * K, 255); im.alpha_composite(h.resize((w, w), Image.LANCZOS), (int(hx * im.width - w / 2), int((1 - hy) * im.height - w / 2 - 30 * q)))
    return im.convert("RGB")


def still(folder, f, sc, spp, out, *faces):
    from PIL import Image
    a = time.time(); bpy, s, meta = scene(folder, f, faces or ("happy", "happy")); s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.max_bounces = 12; c.diffuse_bounces = 3; c.glossy_bounces = 5; c.transmission_bounces = 12; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6
    s.render.resolution_x, s.render.resolution_y = int(3840 * sc), int(2160 * sc); s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = .15; s.render.image_settings.file_format = "PNG"; png = os.path.splitext(os.path.abspath(out))[0] + "_raw.png"; s.render.filepath = png; b = time.time(); bpy.ops.render.render(write_still=True); json.dump(meta, open(png[:-4] + ".json", "w"), ensure_ascii=False); hud(Image.open(png), meta["n"], meta["heads"]).save(out, quality=93); print(f"кадр {s.render.resolution_x}×{s.render.resolution_y}, {spp} лучей, шариков {meta['шариков']}, счётчик {meta['n']}: сцена {b - a:.1f} с, рендер {time.time() - b:.1f} с → {out}", flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "bake": bake(float(a[2]), float(a[3]), int(a[4]), a[5], [int(q) for q in a[6].split(",")] if len(a) > 6 else "все")
    if a[1] == "still": still(a[2], int(a[3]), float(a[4]), int(a[5]), a[6], *a[7:9])
