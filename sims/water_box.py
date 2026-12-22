"""№11 «DOUBLE DROP» ролика s2d02 (до 20 секунд): комната-коробка закатных цветов и стеклянная коробочка с водой. Первым падает моти с
бабочкой, вторым — моти с бантиком, дальше каждый раз столько шариков, сколько уже внутри: 1 → 2 → 4 → … → 1 024. Вода поднимается и
выносит пару к самому краю. Настоящее 3D: вода — свой расчёт (water3d.py), модели коробочки и бантиков — Sculta (models/),
свет — Blender Cycles, надписи — как в остальных механиках (mochi_style).
Размеры: диаметр шарика 0.2; коробочка 12 × 8 × 9.5 диаметров — 1 024 шарика заполняют её до краёв, вода встаёт вровень с ними.
Запуск: python3 water_box.py bake <ячеек на шарик> <с какой секунды> <кадров> <папка> [номера кадров через запятую]
        python3 water_box.py still <папка> <кадр> <масштаб от 4K> <лучей> <out.jpg>
        python3 water_box.py film <папка> <папка кадров> <масштаб от 4K> <лучей> <часть>/<частей> [шаг] [увеличить картинку]
        python3 water_box.py sound <папка> <out.wav>"""
import json, math, os, sys, time
from functools import lru_cache
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = os.path.join(HERE, "out", "water")
R, RM = .1, .20; BX, BY, BZ = 2.4, 1.6, 1.9                    # радиусы шарика и моти; коробочка внутри
FPS, G = 30, 9.81; LEVEL = 4.2 * 2 * R; TOP = 3.3; END = 20.0   # вода без шариков; откуда падают; длина механики, с
TK = [.2, 1.5, 2.8, 4.1, 5.4, 6.7, 8.0, 9.3, 10.7, 12.2, 13.9]  # когда падает: он, она, +2, +4, … +512
RAIN = {7: .45, 8: .75, 9: 1.25, 10: 2.1}                        # большие порции сыплются дождём столько секунд: вода поднимается, а не взрывается
WD, WE = 1.25, .16; SPARK = (-.52, -.62, .587); TH = .045; A_ = BX * BY; VB = 4 / 3 * math.pi * R ** 3; H_ = 1 / 720        # площадь воды, объём шарика, шаг расчёта падения
srgb = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (0, 2, 4))
COL = [srgb(h) for h in ("ff4f9a", "ff6a3a", "ffbe2e", "2fd39a", "18b4dc", "3a5cff", "8f49f2", "ff3a4c")]


# ================= падение шариков =================
_dem = None


def dem():
    global _dem
    import numba as nb
    if _dem is not None: return _dem
    @nb.njit(cache=True, fastmath=True)
    def _dem(P, V, W, Q, r, d, T0, lev, t, h, ns, F, last, E, ne):
        """ns шагов: тяжесть, выталкивание и сопротивление воды (lev — её высота у каждого шарика), столкновения. Стекло тонет, пара плавает.
        События в E: время, вид (0 вход в воду, 1 шарик о шарик, 2 стенка, 3 дно, 4 пол комнаты, 5 о моти, 6 щека о щёку), сила, x, y, z, кто."""
        n = len(P); cell = .305; nx = int(BX / cell) + 3; ny = int(BY / cell) + 3; nz = int(14 / cell); head = np.full(nx * ny * nz, -1, np.int64); nxt = np.empty(n, np.int64); cid = np.empty(n, np.int64); P0 = np.empty_like(P)
        for s in range(ns):
            tt = t + s * h; head[:] = -1
            for i in range(n):
                if T0[i] > tt: continue
                c = min(1.0, max(0.0, (lev[i] + r[i] - P[i, 2]) / (2 * r[i]))) if abs(P[i, 0]) < BX / 2 and abs(P[i, 1]) < BY / 2 else 0.0; m = (3 - 2 * c) * c * c; q = d[i] + .5 * m; sp = math.sqrt(V[i, 0] ** 2 + V[i, 1] ** 2 + V[i, 2] ** 2); k = (.375 * .55 / r[i] * m / q + (0.0 if i < 64 else (.25 if i < 128 else .45) * (1 - m))) * sp          # большие порции воздух притормаживает
                if i < 2: a_ = .27 if tt < 16.6 else .205; k += 3.2 * m; V[i, 0] += ((-a_ if i == 0 else a_) - P[i, 0]) * (16 if tt < 16.6 else 60) * m * h; V[i, 1] += (-.46 - P[i, 1]) * 16 * m * h       # пара качается на воде и держится вместе у переднего стекла, в конце сплывается щека к щеке
                V[i, 2] -= G * (d[i] - m) / q * h; dm = 1 / (1 + h * k)
                for c_ in range(3): V[i, c_] *= dm; P0[i, c_] = P[i, c_]; P[i, c_] += V[i, c_] * h
                a = min(nx - 1, max(0, int((P[i, 0] + BX / 2) / cell) + 1)); b = min(ny - 1, max(0, int((P[i, 1] + BY / 2) / cell) + 1)); c_ = min(nz - 1, max(0, int(P[i, 2] / cell))); cid[i] = (c_ * ny + b) * nx + a; nxt[i] = head[cid[i]]; head[cid[i]] = i
            for i in range(n):
                if F[i] & 1 == 0 and T0[i] <= tt and P[i, 2] - r[i] < lev[i] and abs(P[i, 0]) < BX / 2 and abs(P[i, 1]) < BY / 2:
                    F[i] |= 1
                    if ne[0] < len(E): e_ = E[ne[0]]; e_[0] = tt; e_[1] = 0; e_[2] = -V[i, 2]; e_[3] = P[i, 0]; e_[4] = P[i, 1]; e_[5] = P[i, 2]; e_[6] = i; ne[0] += 1
            for it in range(3):
                dx = P[1, 0] - P[0, 0]; dy = P[1, 1] - P[0, 1]; dz = P[1, 2] - P[0, 2]; e = math.sqrt(dx * dx + dy * dy + dz * dz); w = r[0] + r[1] - e
                if T0[1] <= tt and w > 0:                                                                  # пара касается щеками
                    if it == 0:
                        vn = ((V[0, 0] - V[1, 0]) * dx + (V[0, 1] - V[1, 1]) * dy + (V[0, 2] - V[1, 2]) * dz) / e
                        if vn > .25 and tt - last[0] > .12 and ne[0] < len(E): e_ = E[ne[0]]; e_[0] = tt; e_[1] = 6; e_[2] = vn; e_[3] = P[0, 0]; e_[4] = P[0, 1]; e_[5] = P[0, 2]; e_[6] = 0; ne[0] += 1; last[0] = tt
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
                                            if it == 0:
                                                vn = ((V[i, 0] - V[j, 0]) * dx + (V[i, 1] - V[j, 1]) * dy + (V[i, 2] - V[j, 2]) * dz) / e; F[i] |= 2; F[j] |= 2
                                                if vn > .45 and tt - max(last[i], last[j]) > .035 and ne[0] < len(E): e_ = E[ne[0]]; e_[0] = tt; e_[1] = 5 if i < 2 else 1; e_[2] = vn; e_[3] = P[j, 0]; e_[4] = P[j, 1]; e_[5] = P[j, 2]; e_[6] = j; ne[0] += 1; last[i] = tt; last[j] = tt
                                            P[i, 0] -= dx * u; P[i, 1] -= dy * u; P[i, 2] -= dz * uz; P[j, 0] += dx * o; P[j, 1] += dy * o; P[j, 2] += dz * oz
                                    j = nxt[j]
                    io = abs(P[i, 0]) < BX / 2 and abs(P[i, 1]) < BY / 2; fl = r[i] - (0.0 if io else TH)
                    if P[i, 2] < fl:
                        P[i, 2] = fl
                        if it == 0 and -V[i, 2] > .45 and tt - last[i] > .035 and ne[0] < len(E): e_ = E[ne[0]]; e_[0] = tt; e_[1] = 3 if io else 4; e_[2] = -V[i, 2]; e_[3] = P[i, 0]; e_[4] = P[i, 1]; e_[5] = P[i, 2]; e_[6] = i; ne[0] += 1; last[i] = tt; F[i] |= 2
                    if P[i, 2] < BZ + r[i]:
                        for c in range(2):
                            L = (BX if c == 0 else BY) / 2; M = (BY if c == 0 else BX) / 2 + TH; g = 1.0 if P[i, c] > 0 else -1.0; u = P[i, c] * g
                            if abs(P[i, 1 - c]) > M or u < L - r[i] or u > L + TH + r[i]: continue
                            a = min(max(u, L), L + TH); b = min(P[i, 2], BZ); dx = u - a; dz = P[i, 2] - b; e = math.sqrt(dx * dx + dz * dz)
                            if e > 1e-9:
                                if e < r[i]:
                                    vn = -(V[i, c] * g * dx + V[i, 2] * dz) / e; P[i, c] = (a + dx / e * r[i]) * g; P[i, 2] = b + dz / e * r[i]
                                    if it == 0 and vn > .45 and tt - last[i] > .035 and ne[0] < len(E): e_ = E[ne[0]]; e_[0] = tt; e_[1] = 2; e_[2] = vn; e_[3] = P[i, 0]; e_[4] = P[i, 1]; e_[5] = P[i, 2]; e_[6] = i; ne[0] += 1; last[i] = tt; F[i] |= 2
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
            n = 2 ** (k - 1); lay = max(1, math.ceil(n / 40)); pts = []; sp = min(1.7, .36 * k); ts = [TK[k]] * n if k not in RAIN else [TK[k] + RAIN[k] * (j + rg.random()) / n for j in range(n)]
            while len(pts) < n:
                j = len(pts); q = np.array([rg.uniform(-.88, .88) * (BX / 2 - R), rg.uniform(-.84, .84) * (BY / 2 - R), TOP + (j * lay // n * 2.3 * R + rg.uniform(0, sp) if k not in RAIN else 0)])
                if k == 10 and j % 40 == 20: c = j // 40 % 4; e = TH / 2 + rg.uniform(0, .05); q[:2] = ((-BX / 2 - e, rg.uniform(-.7, .4)), (rg.uniform(-1.1, 1.1), -BY / 2 - e), (BX / 2 + e, rg.uniform(-.7, .4)), (rg.uniform(-1.1, 1.1), -BY / 2 - e))[c]    # эти попадут на край: «дзинь» и наружу
                if all(np.linalg.norm(q - o + [0, 0, 3 * (ts[j] - a) + 4 * (ts[j] - a) ** 2]) > 2.15 * R for o, a in zip(pts[-60:], ts[max(0, j - 60):j])): pts.append(q)
            T += ts; P += pts; r += [R] * n; d += [2.5] * n
        n = len(P); s.T0, s.P, s.r, s.d = (np.array(a, float) for a in (T, P, r, d)); s.V = np.zeros((n, 3)); s.V[:, 2] = -1.0; s.V[64:, 2] = -3.0; s.W = rg.normal(0, 3, (n, 3)); s.Q = rg.normal(0, 1, (n, 4)); s.Q /= np.linalg.norm(s.Q, axis=1)[:, None]; s.t = 0.0; s.k = 0; s.F = np.zeros(n, np.int64); s.last = np.full(n, -9.0); s.E = np.zeros((60000, 7)); s.ne = np.zeros(1, np.int64)
    def level(s):                                                                                        # ровная вода: исходная + вытесненное
        L = LEVEL; ok = (s.T0 <= s.t) & (np.abs(s.P[:, 0]) < BX / 2) & (np.abs(s.P[:, 1]) < BY / 2)
        for _ in range(12): c = np.clip((L + s.r - s.P[:, 2]) / (2 * s.r), 0, 1); L = LEVEL + (ok * (3 - 2 * c) * c * c * 4 / 3 * math.pi * s.r ** 3).sum() / A_
        return L
    def go(s, t, lev=None):
        """До момента t; lev — высота воды у каждого шарика (без него — ровная вода)."""
        k = int(round(t / H_))
        while s.k < k: n = min(8, k - s.k); dem()(s.P, s.V, s.W, s.Q, s.r, s.d, s.T0, np.full(len(s.P), s.level()) if lev is None else lev, s.k * H_, H_, n, s.F, s.last, s.E, s.ne); s.k += n; s.t = s.k * H_
    def live(s, z=3.3): return np.flatnonzero((s.T0 <= s.t) & (s.P[:, 2] < z))
    def count(s): return int(((s.F > 0) | (s.T0 < s.t - 1.4)).sum())                                         # сколько уже упало (и тех, кто мимо)


# ================= вода =================
FLOOR = (-3.6, -4.2, 2.75, 2.3)                                                                 # кусок пола, где видно лужу


def bake(cells, t0, nf, folder, keep, fine=2):
    """cells — ячеек на диаметр шарика; до t0 вода ровная, дальше nf кадров с брызгами; keep — какие кадры сохранить («все» — каждый); fine — узлов сетки поверхности на ячейку."""
    import water3d as W3
    from scipy.ndimage import gaussian_filter, uniform_filter
    D = Balls(); f0 = int(round(t0 * FPS)); D.go(f0 / FPS); o = np.array([BX / 2, BY / 2, 0]); dx = 2 * R / cells; os.makedirs(folder, exist_ok=True); a = time.time(); w = W3.Water(round(BX / dx), round(BY / dx), round(3.1 / dx), dx, RM, rim=BZ); DR = W3.Drops(BX, BY, BZ, TH, (FLOOR[0] + o[0], FLOOR[1] + o[1], FLOOR[2] + o[0], FLOOR[3] + o[1])); i = D.live(3.2); lev = D.level(); N0 = w.fill(lev, D.P[i] + o, D.r[i]); print("частиц", f"{N0:,}", "сетка", w.n, "уровень", round(lev, 3), "шариков", len(i), flush=True); lv = None; tr = []; g = 1.35 if fine > 1 else .8
    for f in range(f0 + 1, f0 + nf + 1):
        b = time.time(); v = max(w.vmax(), np.abs(D.V[D.live(3.2)]).max() if len(D.live(3.2)) else 0, 1.0); n = next(q for q in (2, 3, 4, 6, 8, 12) if q >= min(12, v / FPS / dx / 3.4)); it = 0           # шаг падения (1/720 с) должен делиться на шаги воды нацело
        for s in range(n):
            t = (f - 1 + (s + 1) / n) / FPS; A = D.P.copy(); D.go(t, lv); i = D.live(3.2); it = max(it, w.step(1 / FPS / n, A[i] + o, D.P[i] + o, D.r[i])[1])
            if w.esc: DR.add(*w.esc, w.pv, 1.7 * dx)
            q = DR.step(1 / FPS / n, t)
            if q: k = np.repeat(np.arange(len(q[2])), np.maximum(1, np.round(q[2] / w.pv)).astype(int)); w.add(np.clip(q[0][k] + DR.rg.uniform(-.5, .5, (len(k), 3)) * dx, .02 * dx, np.array(w.L) - .02 * dx), q[1][k])
            L = w.levels(D.level()); m1, m2 = (uniform_filter(L, max(1, int(q * 2.2 / dx)), mode="nearest") for q in (R, RM)); ij = tuple(np.clip(((D.P[:, :2] + o[:2]) / dx).astype(int), 0, np.array(w.n[:2]) - 1).T); lv = np.where(np.arange(len(D.P)) < 2, m2[ij], m1[ij])
        DR.frame(); c = time.time(); i = D.live(); z = np.partition(w.x[:, 2], [len(w.x) // 2, int(len(w.x) * .9995)]); tr.append((f, D.count(), *D.P[0], *D.P[1], z[len(z) // 2] * 2, z[int(len(z) * .9995)], len(w.x) / N0, DR.lost, len(DR.r), len(i)))
        if keep == "все" or f in keep:
            j = D.live(3.2); v_, t_, h_ = w.mesh(D.P[j] + o, D.r[j], fine, blur=g); np.savez(os.path.join(folder, f"w{f:04d}.npz"), v=v_ - o.astype(np.float32), t=t_, h=h_, P=D.P[i], Q=D.Q[i], r=D.r[i], id=i, V=D.V[i], n=D.count(), dX=(DR.X - o).astype(np.float32), dr=DR.r.astype(np.float32), ds=DR.st, wet=np.clip(gaussian_filter(DR.wet, 1) / .02 * 255, 0, 255).astype(np.uint8))
        if f % 10 == 0 or f == f0 + nf: np.savez(os.path.join(folder, "ход.npz"), tr=np.array(tr), E=D.E[:D.ne[0]], drops=np.array(DR.log).reshape(-1, 5)); print(f"кадр {f} ({f / FPS:.2f} с): шагов {n}, итераций {it}, брызги до {tr[-1][9]:.2f}, вода {tr[-1][8]:.2f}, частиц {tr[-1][10]:.3f}, пара {D.P[0, 2]:.2f} {D.P[1, 2]:.2f}, счётчик {tr[-1][1]}, капель {len(DR.r)}, вылилось {DR.lost:.3f}; вода {c - b:.1f} с, поверхность {time.time() - c:.1f} с, всего {time.time() - a:.0f} с", flush=True)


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
@lru_cache(None)
def load(n):
    """Модель из Sculta: вершины и грани."""
    V, F = [], []
    for ln in open(os.path.join(HERE, "models", n + ".obj")):
        if ln.startswith("v "): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith("f "): F.append([int(x.split("/")[0]) - 1 for x in ln.split()[1:]])
    return V, F


@lru_cache(None)
def face(kind, look=0, n=1024):
    """Лицо моти из остальных механик — текстурой на прозрачном фоне."""
    from PIL import Image, ImageDraw
    import mochi_style as M
    im = Image.new("RGBA", (n * 2, n * 2), (255, 236, 242, 0)); r = n; ImageDraw.Draw(im); M.draw_face(ImageDraw.Draw(im), kind, look, r + look * r * .13, r, r * 1.05, r * .36, r, r / 42, r, r); return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255


def tone(i): return (i * 5 + i // 40 * 3) % 8                                                       # цвет шарика по номеру


KISS = 18.3                                                                                      # пара наверху: поцелуй


def mood(t):
    """Лица пары (он слева, она справа) по событиям; второе число — куда смотрят, −1 … 1."""
    w = [q + .60 for q in TK]; he, she = ("happy", .6), ("happy", -.6)                                # w — когда долетают до воды
    if t < w[0]: he = ("shock", 0)
    elif t < w[0] + .4: he = ("squish", 0)
    elif t < TK[1] + .15: he = ("happy", 0)
    elif t < w[1]: he = ("shock", .8)
    elif t < w[1] + .45: he = ("love", .8)
    if t < w[1]: she = ("joy", 0)
    elif t < w[1] + .35: she = ("squish", 0)
    for k in range(2, len(TK)):
        if TK[k] + .2 <= t < w[k]: he = ("shock", 0); she = ("shock", 0) if k > 7 else ("happy", 0)          # видят, что сыплется
        elif w[k] <= t < w[k] + .40: he = ("squish", 0); she = ("joy", 0) if k < 8 else ("squish", 0)
        elif w[k] + .40 <= t < w[k] + .85: he, she = (("joy", 0), ("love", -.6)) if k % 2 else (("love", .6), ("joy", 0))
    if TK[-1] + .2 <= t < 14.8: he = she = ("shock", 0)                                                   # ливень из 512
    elif 14.8 <= t < 15.5: he = she = ("squish", 0)
    elif 15.5 <= t < 16.3: he, she = ("shock", .6), ("joy", 0)
    elif 16.3 <= t < 17.0: he, she = ("dizzy", 0), ("joy", 0)
    elif 17.0 <= t < 17.6: he, she = ("happy", .8), ("joy", 0)
    elif 17.6 <= t < KISS: he, she = ("love", .8), ("happy", -.8)
    elif KISS <= t < KISS + .8: he, she = ("kiss", 1), ("blush", 0)
    elif t >= KISS + .8: he, she = ("love", .6), ("love", -.6)
    return he, she


def camera(t):
    """Медленный облёт коробочки: видно, что всё настоящее. Возвращает точку съёмки и куда смотрим."""
    u = min(1.0, max(0.0, t / END)); u = u * u * (3 - 2 * u); an = math.radians(-9 + 17 * u); d = 7.25 - .55 * u; return (d * math.sin(an), -d * math.cos(an), 2.95 + .35 * u), (0, 0, 1.16 + .16 * u)


@lru_cache(None)
def ico():
    """Маленький шарик-капля: 42 вершины."""
    q = (1 + 5 ** .5) / 2; v = [(-1, q, 0), (1, q, 0), (-1, -q, 0), (1, -q, 0), (0, -1, q), (0, 1, q), (0, -1, -q), (0, 1, -q), (q, 0, -1), (q, 0, 1), (-q, 0, -1), (-q, 0, 1)]; f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; mid = {}
    def m(a, b):
        k = (min(a, b), max(a, b))
        if k not in mid: v.append(tuple((v[a][c] + v[b][c]) / 2 for c in range(3))); mid[k] = len(v) - 1
        return mid[k]
    f = [t for a, b, c in f for t in ((a, m(a, b), m(a, c)), (b, m(b, c), m(a, b)), (c, m(a, c), m(b, c)), (m(a, b), m(b, c), m(a, c)))]; v = np.array(v, np.float32); return v / np.linalg.norm(v, axis=1)[:, None], np.array(f, np.int32)


def scene(folder, f, faces=None, draft=False):
    """draft — черновик: карта бликов попроще."""
    faces = faces or mood(f / FPS)
    import bpy
    from mathutils import Vector, Matrix, Euler
    from bpy_extras.object_utils import world_to_camera_view
    from scipy.ndimage import map_coordinates
    Z_ = np.load(os.path.join(folder, f"w{f:04d}.npz")); P, Q, r, ids = Z_["P"], Z_["Q"], Z_["r"], Z_["id"]; cid = tone(ids); cl = np.array(COL)
    if len(ids) > 1 and ids[1] == 1 and f / FPS > KISS - 1.1:                                             # к поцелую пара дотягивается щеками: между ними остаётся зазор в пару сотых
        u = min(1.0, (f / FPS - KISS + 1.1) / .9); e = P[1] - P[0]; L = np.linalg.norm(e); e = e / L * max(0.0, L - 2.02 * RM) * .5 * u * u * (3 - 2 * u); P[0] += e; P[1] -= e
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; C = s.collection; D = bpy.data
    def mat(n, col, rough=.5, coat=0.0, ramp=None):
        m = D.materials.new(n); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .03
        if ramp:                                                                                         # плавный переход цвета по высоте
            g = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value = ramp[0]; cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements
            while len(e) < len(ramp[1]): e.new(.5)
            for i, (q, c) in enumerate(ramp[1]): e[i].position = q; e[i].color = (*srgb(c), 1)
            nt.links.new(g.outputs["Position"], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], p.inputs["Base Color"])
        return m
    def glass(n, col, ior, depth, glow, vol=None, flat=None, spark=None):                                                       # долгие блуждания луча в стекле заканчиваются мягким светом: без чёрных кромок и быстрее
        m = D.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); new = nt.nodes.new; out, gl, em, mx, lp, gt = new("ShaderNodeOutputMaterial"), new("ShaderNodeBsdfGlass"), new("ShaderNodeEmission"), new("ShaderNodeMixShader"), new("ShaderNodeLightPath"), new("ShaderNodeMath"); gl.inputs["Color"].default_value = (*col, 1); gl.inputs["IOR"].default_value = ior; gl.inputs["Roughness"].default_value = 0; em.inputs[0].default_value = (*glow, 1); em.inputs[1].default_value = 1; gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = depth - .5
        nt.links.new(lp.outputs["Ray Depth"], gt.inputs[0]); nt.links.new(gt.outputs[0], mx.inputs[0]); nt.links.new(gl.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
        def mth(op, *v):
            q = new("ShaderNodeMath"); q.operation = op
            for i, a in enumerate(v):
                if isinstance(a, (int, float)): q.inputs[i].default_value = a
                else: nt.links.new(a, q.inputs[i])
            return q.outputs[0]
        if spark:                                                                                        # блик окна на первом ряду стекла — формулой: чёткий и без шума (лучами на него нужны сотни проб)
            tc, dt, mr, ge, e2, ad = new("ShaderNodeTexCoord"), new("ShaderNodeVectorMath"), new("ShaderNodeMapRange"), new("ShaderNodeNewGeometry"), new("ShaderNodeEmission"), new("ShaderNodeAddShader"); dt.operation = "DOT_PRODUCT"; dt.inputs[1].default_value = SPARK; nt.links.new(tc.outputs["Reflection"], dt.inputs[0]); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .958, .981, 0, spark[0]; nt.links.new(dt.outputs["Value"], mr.inputs[0])
            sp = new("ShaderNodeSeparateXYZ"); nt.links.new(ge.outputs["Position"], sp.inputs[0]); e2.inputs[0].default_value = (1, .97, .93, 1); nt.links.new(mth("MULTIPLY", mth("MULTIPLY", mr.outputs[0], mth("LESS_THAN", lp.outputs["Ray Depth"], 4.5)), mth("MULTIPLY", mth("SUBTRACT", 1, ge.outputs["Backfacing"]), mth("MAXIMUM", spark[2], mth("MAXIMUM", mth("LESS_THAN", sp.outputs[1], .16 - BY / 2), mth("GREATER_THAN", sp.outputs[2], spark[1]))))), e2.inputs[1]); nt.links.new(gl.outputs[0], ad.inputs[0]); nt.links.new(e2.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], mx.inputs[1])
        if flat:                                                                                         # где вода касается стекла, отражения почти нет; а блик светлого пола на передней стенке гасим, как фильтром на объективе: шарики за стеклом не мутные
            ge, sp, fz, rf, m2 = new("ShaderNodeNewGeometry"), new("ShaderNodeSeparateXYZ"), new("ShaderNodeFresnel"), new("ShaderNodeBsdfRefraction"), new("ShaderNodeMixShader"); nt.links.new(ge.outputs["Position"], sp.inputs[0]); x, y, z = sp.outputs; fz.inputs["IOR"].default_value = ior; rf.inputs["Color"].default_value = (*col, 1); rf.inputs["IOR"].default_value = ior; rf.inputs["Roughness"].default_value = 0
            ins = mth("MULTIPLY", mth("MULTIPLY", mth("LESS_THAN", mth("ABSOLUTE", x), BX / 2 + .003), mth("LESS_THAN", mth("ABSOLUTE", y), BY / 2 + .003)), mth("GREATER_THAN", z, TH - .003))
            k = mth("SUBTRACT", 1, ins) if flat is True else mth("MAXIMUM", .75, mth("MULTIPLY", ins, mth("LESS_THAN", z, flat)))                  # вода: бока и низ; стекло: внутренняя стенка ниже уровня воды
            nt.links.new(mth("MULTIPLY", k, mth("LESS_THAN", fz.outputs[0], .3)), m2.inputs[0]); nt.links.new(gl.outputs[0], m2.inputs[1]); nt.links.new(rf.outputs[0], m2.inputs[2]); nt.links.new(m2.outputs[0], mx.inputs[1])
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
    X0, X, Y0, Y1, Z = -3.6, 2.75, -9.0, 2.3, 3.6; sky = ((0, Z), ((0, "ff9d5c"), (.42, "f2606a"), (1, "8a2f78"))); room = D.collections.new("пол и стены"); peb = D.collections.new("шарики"); gl_ = D.collections.new("только стекло"); pr_ = D.collections.new("пара")
    wl = mat("стены", (1, 1, 1), .9, ramp=sky); fm = mat("пол", srgb("eba98c"), .5, .15); quad("пол", ((X0, Y0, 0), (X, Y0, 0), (X, Y1, 0), (X0, Y1, 0)), fm); quad("зад", ((X0, Y1, 0), (X, Y1, 0), (X, Y1, Z), (X0, Y1, Z)), wl)
    quad("лево", ((X0, Y0, 0), (X0, Y1, 0), (X0, Y1, Z), (X0, Y0, Z)), mat("лево", (1, 1, 1), .9, ramp=((0, Z), ((0, "b0447c"), (1, "4d2168"))))); quad("право", ((X, Y0, 0), (X, Y1, 0), (X, Y1, Z), (X, Y0, Z)), mat("право", (1, 1, 1), .9, ramp=((0, Z), ((0, "ffb45e"), (1, "e0526a")))))
    an = [(i // 9 * 8 + i % 9) * math.pi / 16 for i in range(36)]; cs = [(i // 9 * .5 + .25) * math.pi for i in range(36)]                     # белое донышко внутри: шарики лежат прямо на нём, видна сетка бликов
    obj("дно", mesh("дно", [(1.138 * math.copysign(1, math.cos(c)) + .05 * math.cos(t), .738 * math.copysign(1, math.sin(c)) + .05 * math.sin(t), TH + .0015) for t, c in zip(an, cs)], [list(range(36))], False), mat("дно", srgb("f3fbff"), .6))
    for o in list(C.objects): room.objects.link(o)
    if "wet" in Z_ and Z_["wet"].any():                                                                  # лужа: блестящая плёнка на полу
        q = Z_["wet"].astype(np.float32).T / 255; q = np.clip((q - .10) / .35, 0, 1); q = q * q * (3 - 2 * q); im = D.images.new("лужа", q.shape[1], q.shape[0], float_buffer=True, alpha=False); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.repeat(q[..., None], 4, 2).ravel()); nt = fm.node_tree; pr = nt.nodes["Principled BSDF"]; ge, mp, it, mx, mr = (nt.nodes.new("ShaderNode" + k) for k in ("NewGeometry", "Mapping", "TexImage", "Mix", "MapRange")); mp.vector_type = "TEXTURE"; mp.inputs[1].default_value = (FLOOR[0], FLOOR[1], 0); mp.inputs[3].default_value = (FLOOR[2] - FLOOR[0], FLOOR[3] - FLOOR[1], 1); it.image = im; it.extension = "CLIP"; it.interpolation = "Cubic"
        nt.links.new(ge.outputs["Position"], mp.inputs[0]); nt.links.new(mp.outputs[0], it.inputs[0]); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*srgb("eba98c"), 1); mx.inputs[7].default_value = (*srgb("cf8a70"), 1); nt.links.new(it.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], pr.inputs["Base Color"]); mr.inputs[3].default_value = .15; mr.inputs[4].default_value = 1; nt.links.new(it.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], pr.inputs["Coat Weight"]); pr.inputs["Coat IOR"].default_value = 1.9
    def light(n, loc, sx, sy, e, col, rot=(0, 0, 0), cam=True): l = D.lights.new(n, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = sx, sy; l.energy = e; l.color = col; o = D.objects.new(n, l); C.objects.link(o); o.location = loc; o.rotation_euler = rot; o.visible_camera = cam; return o
    lev = float(np.mean(Z_["h"])) + TH; full = float(np.clip((len(ids) - 60) / 700, 0, 1))                                                    # насколько коробочка полна: шариков много — им нужен свой мягкий свет спереди
    for n_, e_, to_, sh_ in (("заливка", 240 * full, gl_, True), ("свет паре", 145 * full * float(np.clip((16.6 - f / FPS) / .8, 0, 1)), pr_, False)):      # паре — свой свет, пока её накрывает тень ливня
        if e_ > 0: o = light(n_, (-1.6, -5.2, 3.2), 3.2, 2.0, e_, (1, .95, .92) if sh_ else (1, .86, .90), (math.radians(58), 0, math.radians(-17)), False); o.visible_glossy = o.visible_transmission = False; o.light_linking.receiver_collection = to_; o.data.use_shadow = sh_
    light("окно", (0, 0, Z), 3.4, 2.4, 180, (1, .90, .80)); light("перед", (-.6, -8.5, 3.0), 4.5, 2.2, 66, (1, .86, .92), (math.radians(72), 0, 0), False)
    # два солнца: пол получает карту бликов с зайчиками шариков, шарики — только блики воды
    L_ = 30.0; tgt = np.array([.25, -.35, TH]); pos = tgt - SUN * L_; rot = Vector(SUN).to_track_quat("-Z", "Y"); Rm = np.array(rot.to_matrix()); hw = 3.6; ng = 1024 if draft else 2048; u, w_ = np.meshgrid((np.arange(ng) + .5) / ng * 2 * hw - hw, (np.arange(ng) + .5) / ng * 2 * hw - hw); dr = u[..., None] * Rm[:, 0] + w_[..., None] * Rm[:, 1] - L_ * Rm[:, 2]; t_ = (TH - pos[2]) / dr[..., 2]; fx, fy = pos[0] + dr[..., 0] * t_, pos[1] + dr[..., 1] * t_; e_ = lambda v, lo, hi, q: 1 / (1 + np.exp(-(v - lo) / q)) / (1 + np.exp((v - hi) / q)); tint = np.where((ids < 2)[:, None], -1.0, (.35 + .65 * cl[cid]) * .9)
    for name, ca, blur, got in (("солнце на пол", caustics(Z_["h"], P, r * np.clip((3.32 - P[:, 2]) / .55, .02, 1), tint, *((1024, 1) if draft else (2048, 2))), .006, room), ("солнце на шарики", caustics(Z_["h"], n=512 if draft else 1024, per=1), .05, peb)):
        nn = ca.shape[0]; go = np.stack([map_coordinates(ca[..., c_], [(fx - MX) / MS * nn - .5, (fy - MY) / MS * nn - .5], order=1, mode="nearest") for c_ in range(3)], -1); go *= (e_(fx, -1.75, 2.35, .03) * e_(fy, -2.35, 1.35, .03))[..., None]                 # пятно солнца на полу
        im = D.images.new(name, ng, ng, float_buffer=True, alpha=False); im.colorspace_settings.name = "Linear Rec.709"; im.pixels.foreach_set(np.concatenate([go, np.ones(go.shape[:2] + (1,))], -1).astype(np.float32).ravel())
        l = D.lights.new(name, "SPOT"); l.energy = SUNW; l.color = (1, .87, .64); l.spot_size = 2 * math.atan(hw * 1.5 / L_); l.spot_blend = 0; l.shadow_soft_size = blur; o = D.objects.new(name, l); C.objects.link(o); o.location = pos; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = rot; o.light_linking.receiver_collection = got; o.light_linking.blocker_collection = got
        l.use_nodes = True; nt = l.node_tree; em = next(n_ for n_ in nt.nodes if n_.type == "EMISSION"); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Normal"], sp.inputs[0]); cb = nt.nodes.new("ShaderNodeCombineXYZ"); it = nt.nodes.new("ShaderNodeTexImage"); it.image = im; it.extension = "CLIP"
        for a_ in (0, 1): m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "DIVIDE"; nt.links.new(sp.outputs[a_], m1.inputs[0]); nt.links.new(sp.outputs[2], m1.inputs[1]); m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY_ADD"; nt.links.new(m1.outputs[0], m2.inputs[0]); m2.inputs[1].default_value = -L_ / (2 * hw); m2.inputs[2].default_value = .5; nt.links.new(m2.outputs[0], cb.inputs[a_])
        nt.links.new(cb.outputs[0], it.inputs[0]); nt.links.new(it.outputs[0], em.inputs["Color"])
    w = D.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, .72, .74, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .42
    # стекло и вода
    tk = obj("стекло", mesh("стекло", *load("tank"), nrm=True), glass("стекло", (.965, 1, .988), 1.5, 7, (.62, .52, .50), None, lev - .02)); tk.visible_shadow = False
    v = Z_["v"].copy(); v[:, 2] += TH; wo = obj("вода", mesh("вода", v, Z_["t"]), glass("вода", (1, 1, 1), 1.333, 10, (.30, .50, .54), ((.10, .80, .95), WD - (WD - .5) * full, (.02, .50, .70), WE - (WE - .03) * full), True)); wo.visible_shadow = False
    if "dr" in Z_ and len(Z_["dr"]):                                                                     # капли снаружи: летят шариками, на стекле лежат приплюснутыми
        dX, dr, ds = Z_["dX"] + np.float32([0, 0, TH]), Z_["dr"], Z_["ds"]; bv, bf = ico(); sc = np.ones((len(dr), 3), np.float32)
        for c_ in (0, 1): sc[(ds - 1) // 2 == c_, c_] = .5
        sc[ds > 0, 2] = 1.2; me = mesh("капли", (dX[:, None] + bv[None] * (dr[:, None] * sc)[:, None]).reshape(-1, 3), (bf[None] + np.arange(len(dr))[:, None, None] * len(bv)).reshape(-1, 3)); dp = obj("капли", me, glass("капли", (1, 1, 1), 1.333, 10, (.50, .58, .60), None, None, (1.2, lev, 1))); dp.visible_shadow = False
    # стеклянные шарики с закрученными лепестками внутри
    a_ = np.linspace(0, 2 * math.pi, 64, endpoint=False); b_ = np.linspace(0, math.pi, 33)[1:-1]; sv = np.concatenate([[[0, 0, 1]], np.stack([np.outer(np.sin(b_), np.cos(a_)), np.outer(np.sin(b_), np.sin(a_)), np.repeat(np.cos(b_)[:, None], 64, 1)], -1).reshape(-1, 3), [[0, 0, -1]]]); sf = [(0, 1 + i, 1 + (i + 1) % 64) for i in range(64)] + [(1 + j * 64 + i, 1 + (j + 1) * 64 + i, 1 + (j + 1) * 64 + (i + 1) % 64, 1 + j * 64 + (i + 1) % 64) for j in range(30) for i in range(64)] + [(1 + 30 * 64 + i, len(sv) - 1, 1 + 30 * 64 + (i + 1) % 64) for i in range(64)]; MB = []
    for c, col in enumerate(COL):
        tn = tuple(.62 + .38 * q for q in col); me = mesh(f"шар{c}", (sv * R).tolist(), sf); me.materials.append(glass(f"шар{c}", tn, 1.48, 11 - round(3 * full), tuple(.45 * q * (1 - full) + (.06 + .62 * g) * full for q, g in zip(tn, col)), None, None, (1.5, lev - .1, 1 - full))); lv, lf = [], []; rr = R * .93
        for k in range(4):
            for i in range(41):
                q = i / 20 - 1; an = k * math.pi / 2 + q * 1.25; ww = rr * math.sqrt(max(0, 1 - q * q)) * .97; lv += [(.06 * ww * math.cos(an), .06 * ww * math.sin(an), q * rr), (ww * math.cos(an), ww * math.sin(an), q * rr)]
                if i: j = len(lv); lf.append((j - 4, j - 3, j - 1, j - 2))
        mi = mesh(f"лепестки{c}", lv, lf); lm = mat(f"леп{c}", col, .35, .3); lp = lm.node_tree.nodes["Principled BSDF"]; lp.inputs["Emission Color"].default_value = (*col, 1); lp.inputs["Emission Strength"].default_value = .03 * full; nt = lm.node_tree; tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); tr.inputs[0].default_value = (*(min(1, 1.15 * q + .05) for q in col), 1); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .6; ou = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL"); nt.links.new(lp.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs["Surface"]); mi.materials.append(lm); MB.append((me, mi))           # лепестки просвечивают: шарик горит изнутри, а не похож на бумажный
    for i, p, q in zip(ids, P, Q):
        if i < 2: continue
        for x_, shell in zip(MB[tone(i)], (True, False)):
            o = D.objects.new(f"m{i}", x_); C.objects.link(o); peb.objects.link(o); gl_.objects.link(o); o.location = p + [0, 0, TH]; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q
            if shell: o.visible_shadow = False
    # пара моти: лицо из остальных механик, бантик и бабочка из Sculta, между ними красная нить
    bow = load("bow"); ends = []
    for i, p, vel in zip(ids, P, Z_["V"]):
        if i > 1: continue
        m = D.materials.new(f"моти{i}"); m.use_nodes = True; nt = m.node_tree; pr = nt.nodes["Principled BSDF"]; pr.inputs["Roughness"].default_value = .38; pr.inputs["Coat Weight"].default_value = .35; pr.inputs["Coat Roughness"].default_value = .06; tx = face(*(faces[i] if isinstance(faces[i], tuple) else (faces[i],)))[::-1]; im = D.images.new(f"лицо{i}", tx.shape[1], tx.shape[0], alpha=True); im.pixels.foreach_set(tx.astype(np.float32).ravel()); im.alpha_mode = "CHANNEL_PACKED"
        tc, sp, cb, it, mx, fr, mu = (nt.nodes.new("ShaderNode" + q) for q in ("TexCoord", "SeparateXYZ", "CombineXYZ", "TexImage", "Mix", "Math", "Math")); it.image = im; it.extension = "CLIP"; mx.data_type = "RGBA"; mx.inputs[6].default_value = (*srgb("ffd9e6"), 1); nt.links.new(tc.outputs["Object"], sp.inputs[0])
        for a, k in ((0, 0), (2, 1)): ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = .5 / RM; ma.inputs[2].default_value = .5; nt.links.new(sp.outputs[a], ma.inputs[0]); nt.links.new(ma.outputs[0], cb.inputs[k])
        fr.operation = "LESS_THAN"; fr.inputs[1].default_value = 0; nt.links.new(sp.outputs[1], fr.inputs[0]); mu.operation = "MULTIPLY"; nt.links.new(fr.outputs[0], mu.inputs[0]); nt.links.new(it.outputs["Alpha"], mu.inputs[1]); nt.links.new(cb.outputs[0], it.inputs[0]); nt.links.new(mu.outputs[0], mx.inputs[0]); nt.links.new(it.outputs["Color"], mx.inputs[7]); nt.links.new(mx.outputs[2], pr.inputs["Base Color"]); nt.links.new(mx.outputs[2], pr.inputs["Emission Color"]); pr.inputs["Emission Strength"].default_value = .14
        sg = -1 if i == 0 else 1; roll = .10 * math.sin(f / FPS * 2.3 + i * 2) + float(np.clip(vel[0], -.8, .8)) * .25; M0 = Matrix.Translation(Vector(p) + Vector((0, 0, TH))) @ Euler((-.40, roll, -sg * .16)).to_matrix().to_4x4(); me = mesh(f"моти{i}", (sv * RM * [1.02, 1.02, .95]).tolist(), sf); o = obj(f"моти{i}", me, m); o.matrix_world = M0; peb.objects.link(o); pr_.objects.link(o)
        bm = mesh(f"бант{i}", *bow); o = obj(f"бант{i}", bm, mat(f"бант{i}", srgb("3a2848" if i == 0 else "ff4e80"), .4, .3)); peb.objects.link(o); at, rt, k = ((0, -.88, -.50), (.55, 0, 0), .058) if i == 0 else ((.44, -.34, .80), (-.35, .42, 0), .080); o.matrix_world = M0 @ Matrix.Translation(Vector(at) * RM) @ Euler(rt).to_matrix().to_4x4() @ Matrix.Diagonal((k * RM / .165, k * RM / .165, k * RM / .165, 1)); ends.append(M0 @ Vector((-sg * RM * .97, -.2 * RM, .14 * RM)))
    if len(ends) == 2:
        cu = D.curves.new("нить", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .008; sp = cu.splines.new("POLY"); sp.points.add(24)
        for k, pt in enumerate(sp.points): q = k / 24; a = ends[0].lerp(ends[1], q); pt.co = (a.x, a.y - .02 * math.sin(math.pi * q), a.z - .035 * math.sin(math.pi * q), 1)
        o = obj("нить", cu, mat("нить", srgb("e8204a"), .5)); peb.objects.link(o)
    c = D.cameras.new("cam"); cam = D.objects.new("cam", c); C.objects.link(cam); s.camera = cam; at, to = camera(f / FPS); cam.location = at; cam.rotation_euler = (Vector(to) - cam.location).to_track_quat("-Z", "Y").to_euler(); c.lens = 40; c.shift_x = -.075; c.dof.use_dof = True; c.dof.focus_distance = math.dist(at, to) - .35; c.dof.aperture_fstop = 5.6; s.render.resolution_x, s.render.resolution_y = 3840, 2160; bpy.context.view_layer.update()
    heads = [[*world_to_camera_view(s, cam, Vector(p) + Vector((0, 0, TH + RM * 1.05)))[:2]] for i, p in zip(ids, P) if i < 2]; return bpy, s, {"n": int(Z_["n"]), "heads": heads, "t": f / FPS, "шариков": len(ids)}


def hud(im, n, heads, sec=0.0, k=11, target=1024):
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
    up = [(hx * im.width, (1 - hy) * im.height - 30 * q, 15, 255) for hx, hy in heads if hy < 1.02]
    if len(heads) == 2 and sec > KISS + .15:                                                               # поцелуй: сердечки всплывают
        cx, cy = (heads[0][0] + heads[1][0]) / 2 * im.width, (1 - (heads[0][1] + heads[1][1]) / 2) * im.height
        for j in range(11):
            a = sec - KISS - .15 - .085 * j
            if a > 0: up.append((cx + (((j * 7) % 11 - 5) * 15 + 14 * math.sin(a * 3 + j)) * q * min(1, a * 3), cy - (20 + 150 * a / (1 + .25 * a)) * q, (13 + 5 * (j % 4)) * min(1, a * 6), int(255 * max(0, min(1, (1.75 - a) / .5)))))
    for hx, hy, z, al in up:
        z *= q; w = int(z * 4)
        if w < 4 or al < 4: continue
        h = Image.new("RGBA", (w * K, w * K), (0, 0, 0, 0)); M.draw_heart(ImageDraw.Draw(h), w * K / 2, w * K / 2, z * K, al); h = h.resize((w, w), Image.LANCZOS); x, y = int(hx - w / 2), int(hy - w / 2)
        if -w < x < im.width and -w < y < im.height: b = Image.new("RGBA", im.size, (0, 0, 0, 0)); b.paste(h, (x, y)); im.alpha_composite(b)
    return im.convert("RGB")


def shoot(folder, f, sc, spp, out, faces=None, draft=False, threads=0, up=1, crop=None):
    """Один кадр: сцена → Cycles → надписи (up — во столько раз увеличить картинку перед надписями; crop — только кусок кадра x0, y0, x1, y1 в долях). Возвращает строку с замерами."""
    from PIL import Image
    a = time.time(); bpy, s, meta = scene(folder, f, faces, draft); s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.max_bounces = 12; c.diffuse_bounces = 2 if draft else 3; c.glossy_bounces = 5; c.transmission_bounces = 12; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6; c.use_light_tree = False            # с «деревом света» и адресными лампами яркость стен прыгает от числа ламп (ошибка Cycles 5.3)
    for m in bpy.data.materials: m.cycles.emission_sampling = "NONE"                                       # светящиеся предметы — не лампы: иначе половина лучей уходит впустую в воду и лепестки
    if threads: s.render.threads_mode = "FIXED"; s.render.threads = threads
    if crop: r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = crop
    s.render.resolution_x, s.render.resolution_y = round(1920 * sc) * 2, round(1080 * sc) * 2; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = .15; s.render.image_settings.file_format = "PNG"; s.render.image_settings.compression = 5; png = os.path.splitext(os.path.abspath(out))[0] + "_raw.png"; s.render.filepath = png; b = time.time(); bpy.ops.render.render(write_still=True); json.dump(meta, open(png[:-4] + ".json", "w"), ensure_ascii=False); im = Image.open(png).convert("RGB"); im = im if up == 1 else im.resize((im.width * up, im.height * up), Image.LANCZOS); (im if crop else hud(im, meta["n"], meta["heads"], meta["t"])).save(out, quality=93)
    return f"кадр {f}: {s.render.resolution_x}×{s.render.resolution_y}, {spp} лучей, шариков {meta['шариков']}, счётчик {meta['n']}: сцена {b - a:.1f} с, рендер {time.time() - b:.1f} с → {out}"


def film(folder, out, sc, spp, part, step=1, up=1):
    """Черновик: своя доля кадров (часть/частей), по одному потоку на процесс; сначала каждый 20-й кадр — чтобы рано увидеть всю историю."""
    os.makedirs(out, exist_ok=True); i, n = map(int, part.split("/")); fs = sorted(int(q[1:5]) for q in os.listdir(folder) if q.startswith("w") and q.endswith(".npz")); fs = sorted((f for f in fs if f % step == 0), key=lambda f: (f % 20 > 0, f % 5 > 0, f))[i::n]
    for f in fs:
        p = os.path.join(out, f"f{f:04d}.jpg")
        if os.path.exists(p): continue
        print(shoot(folder, f, sc, spp, p, None, True, 1, up), flush=True); [os.remove(p[:-4] + e) for e in ("_raw.png", "_raw.json")]


def sound(folder, path):
    """Стекло и вода: каждый звук — событие из расчёта (вошёл в воду, стукнулся, упала капля), между ними тишина. Чем полнее коробочка,
    тем выше «бульк» — как когда наливают стакан; первые шарики играют простую мелодию, дальше ноты сливаются в перелив."""
    import asmr as A
    Z = np.load(os.path.join(folder, "ход.npz")); tr, E, dr = Z["tr"], Z["E"], Z["drops"]; M = A.Mix(END); rg = np.random.default_rng(11); PEN = [0, 2, 4, 7, 9]; sc = lambda i: PEN[i % 5] + 12 * (i // 5); note = lambda i: 60 + sc(i); pan = lambda x: float(np.clip(x / 1.6, -.8, .8)); lev = lambda t: tr[min(len(tr) - 1, int(t * FPS)), 8]
    def pick(q, rate):                                                                                   # самый сильный в каждом коротком окне
        if not len(q): return q
        b = (q[:, 0] * rate).astype(int); o = [np.flatnonzero(b == c)[np.argmax(q[b == c, 2])] for c in np.unique(b)]; return q[o]
    for i, (lo, hi, m) in enumerate(((210, 1500, 57), (260, 1900, 62))):                                  # пара плюхается
        t, _, v, x = E[(E[:, 1] == 0) & (E[:, 6] == i)][0][:4]; M.add(A.thump(66 + 10 * i, .09), t, .40, pan(x), .08, "моти"); M.add(A.splash(18, lo, hi, .20, 3 + i), t + .01, .62, pan(x), .24, "моти"); M.add(A.squish(1 + i), t, .34, pan(x), .15, "моти"); M.add(A.boop(m + 12, i), t + .30, .26, pan(x), .2, "моти")
    e0 = E[E[:, 1] == 0]
    for k in range(2, len(TK)):                                                                          # шарики входят в воду
        q = e0[(e0[:, 6] >= 2 ** (k - 1)) & (e0[:, 6] < 2 ** k)]; q = q[np.argsort(q[:, 0])]; n = len(q); last = -9.0; g = .50 * min(1.0, (5 / n) ** .28); gap = .055 if n < 20 else .030 if n < 200 else .019; j = 0
        for t, _, v, x, y, z, i in q:
            if t - last < gap: continue
            last = t; st = k - 2 + ([0, 2, 4, 5, 7, 6, 8, 9][j % 8] if n < 20 else int(rg.integers(0, 9))); f = A.hz(note(st)); dl = .05 + .03 * rg.random(); M.add(A.marble(round(rg.uniform(.2, .4), 1), j % 9), t, g * .22, pan(x), .10, "касание"); M.add(A.plip(round(f, -1), round(rg.uniform(.3, .6), 1), j % 6), t + dl, g * rg.uniform(.8, 1.05), pan(x), .22, "бульк")
            if n < 70 or j % 3 == 0: M.add(A.splash(7, max(300, round(f * .7, -1)), round(f * 3.2, -1), .10, j % 9), t + dl + .02, g * .34, pan(x), .22, "всплеск")
            j += 1
        for j in range(min(16, n // 3)): M.add(A.pop(round(float(A.hz(note(int(rg.integers(k, k + 9)))) * 1.5), -1), j % 9), TK[k] + .75 + 1.3 * rg.random() ** 1.4, .10 * rg.uniform(.5, 1), rg.uniform(-.6, .6), .25, "пузырёк")
    late = lambda t: 1.0 if t < 14 else .75
    for t, _, v, x, y, z, i in pick(E[E[:, 1] == 1], 30):                                                # шарик о шарик: в воде глуше
        wet = z < lev(t); M.add(A.marble(round(rg.uniform(.6, 1.0) if wet else rg.uniform(.3, .6), 1), int(i) % 9), t, late(t) * (.20 if wet else .26) * min(1.4, v / 2.2) ** .8, pan(x), .12, "шарики")
    for t, _, v, x, y, z, i in pick(E[E[:, 1] == 3], 26): M.add(A.marble(.9, int(i) % 9), t, .30 * min(1.3, v / 2.4) ** .8, pan(x), .14, "дно"); M.add(A.thump(96, .035), t, .16 * min(1.3, v / 2.4), pan(x), .05, "дно")
    for j, (t, _, v, x, y, z, i) in enumerate(pick(E[E[:, 1] == 2], 9)): M.add(A.glass(note(8 + (j * 3) % 8), j % 7), t, .10 * min(1.5, v / 2) ** .7, pan(x), .35, "стенка")
    for t, _, v, x, y, z, i in pick(E[E[:, 1] == 4], 24): M.add(A.wood(int(rg.choice([64, 67, 69, 72, 76])), int(i) % 9), t, .34 * min(1.4, v / 3.5) ** .9, pan(x), .2, "пол")
    for j, (t, _, v, x, y, z, i) in enumerate(pick(E[E[:, 1] == 5], 7)): M.add(A.boop(note(1 + (j * 2) % 6) + 2, j % 8), t, .16 * min(1.4, v / 2.5) ** .7, pan(x), .2, "о моти")
    for j, (t, _, v, x, y, z, i) in enumerate(pick(E[E[:, 1] == 6], 3)): M.add(A.squish(3 + j % 5), t, .16 * min(1.3, v), pan(x), .2, "щека")
    if len(dr):
        for j, (t, x, y, r, v) in enumerate(pick(dr[dr[:, 3] > .008][:, [0, 1, 3, 2, 4]][:, [0, 1, 2, 3, 4]], 22)): M.add(A.plip(round(rg.uniform(1300, 2900), -2), round(rg.uniform(.4, .9), 1), j % 6), t, min(.14, 5.5 * y), pan(x - BX / 2), .3, "капля")
    M.add(A.squish(7), KISS, .40, 0, .3, "поцелуй"); M.add(A.boop(74, 5), KISS + .02, .24, 0, .3, "поцелуй")
    for j, n in enumerate((72, 76, 79, 84, 88, 91)): M.add(A.glass(n, j), KISS + .05 + .055 * j, .13, -.5 + .2 * j, .5, "поцелуй"); M.add(A.plip(round(float(A.hz(n)), -1), .4, j % 6), KISS + .05 + .055 * j, .11, .5 - .2 * j, .35, "поцелуй")
    n = M.save(path); print("звук:", ", ".join(f"{a} {b}" for a, b in n.items()), flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "bake": bake(float(a[2]), float(a[3]), int(a[4]), a[5], [int(q) for q in a[6].split(",")] if len(a) > 6 and a[6] != "все" else "все", int(a[7]) if len(a) > 7 else 2)
    if a[1] == "still": print(shoot(a[2], int(a[3]), float(a[4]), int(a[5]), a[6], a[7:9] or None), flush=True)
    if a[1] == "sound": sound(a[2], a[3])
    if a[1] == "film": film(a[2], a[3], float(a[4]), int(a[5]), a[6], *map(int, a[7:9]))
