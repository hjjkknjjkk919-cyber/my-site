"""s2d06, сцена 3: 300 драконьих глаз в темноте. Каждое моргание чуть подталкивает соседей — моргнут ли когда-нибудь все сразу? Моргнули — темнота, вспышка, и видно, кто там сидел.
Откуда: «300 Fireflies. Will they all flash together?» (Satisfying Physics, B2qbs7rARrY, 5:15–5:41) и «Wait for them to SYNC» (2D Physics, 8CfMBwHkRxM, 9:25, 180 тыс.).
Своё: вместо лампочек глаза с веками и зрачками, все следят за светлячком, глаз золотеет, когда попал в общий такт, а в конце свет показывает 150 малышей дракона.
python3 s6_eyes.py nest | sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math, sys
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from numba import njit, prange
from PIL import Image
import dragon_face as DF
from dragon_hd import HX, HY, HZ, LX, LY, LZ, c01, c_
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, H, OUT, RED, W, WHITE, YELLOW, Fast, Rec, main, ease
from s4_fast import circle

SPEC = dict(tag="s6_eyes", ref="«300 Fireflies» (Satisfying Physics, B2qbs7rARrY), 5:15–5:41; «Wait for them to SYNC» (2D Physics, 8CfMBwHkRxM), 9:25")
TAU = 2 * math.pi; CX, CY, RI = 1235.0, 540.0, 490.0; X0, Y0, NS = int(CX - RI) - 2, int(CY - RI) - 2, int(2 * RI) + 4      # окно гнезда: угол и сторона
ND = 150; HR = 54.0                                                            # драконов; радиус головы в единицах рисунка (голова 51 + зазор)


def pack(seed):
    """150 голов трёх размеров теснятся в круге: расталкиваем, пока никто ни на кого не заходит."""
    rg = np.random.default_rng(seed); r = 1.02 * np.r_[rg.uniform(56, 62, 9), rg.uniform(38, 45, 35), rg.uniform(26, 31, ND - 44)]; a = rg.random(ND) * TAU; d = RI * np.sqrt(rg.random(ND)) * .9; P = np.c_[d * np.cos(a), d * np.sin(a)]; P[:9] = np.c_[np.r_[60, 255 * np.cos(np.arange(8) / 8 * TAU + .3)], np.r_[-40, 255 * np.sin(np.arange(8) / 8 * TAU + .3)]] + rg.normal(0, 26, (9, 2))
    for it in range(3600):
        k = min(1.13, .55 + it / 2400) if it < 3000 else 1.0; R = r * k; D = P[:, None] - P[None]; q = np.hypot(D[..., 0], D[..., 1]) + np.eye(ND) * 1e6; ov = np.maximum(0, R[:, None] + R[None] - q); w = R[None] / (R[:, None] + R[None]); P += (D / q[..., None] * (ov * w)[..., None]).sum(1) * .42; m = np.hypot(*P.T); lim = RI - 2 - .74 * R / k; o = m > lim; P[o] *= (lim[o] / m[o])[:, None]
    return P + (CX, CY), r, float(ov.max())


@njit(cache=True, fastmath=True)
def place(N, own, i, G, S, a0, b0, x, y, z, rot):
    """Положить рельеф морды в гнездо (сетка вдвое мельче кадра): цвет, наклон, блеск; own — чья точка."""
    h, w = G.shape[:2]; H, W = own.shape; c, s = math.cos(rot), math.sin(rot); e = math.hypot(w, h) / S * z / 2 + 4; cx, cy = a0 + w / S / 2, b0 + h / S / 2; mx, my = x + (cx * c - cy * s) * z, y + (cx * s + cy * c) * z
    n = max(1, int(round(S / z / 1.0))); n = min(n, 6)                          # сколько отсчётов усреднять, чтобы мелкие морды не рябили
    for py in range(max(0, int(my - e)), min(H, int(my + e) + 1)):
        for px in range(max(0, int(mx - e)), min(W, int(mx + e) + 1)):
            t0 = t1 = t2 = t3 = t4 = t5 = t6 = 0.0
            for v in range(n):
                for u in range(n):
                    X, Y = (px + (u + .5) / n - x) / z, (py + (v + .5) / n - y) / z; a, b = X * c + Y * s, -X * s + Y * c; j, k = int((a - a0) * S), int((b - b0) * S)
                    if 0 <= j < w and 0 <= k < h: g = G[k, j]; t0 += g[0]; t1 += g[1]; t2 += g[2]; t3 += g[3]; t4 += g[4]; t5 += g[5]; t6 += g[6]
            q = 1.0 / (n * n); al = t3 * q
            if al < .004: continue
            f = N[py, px]; r = 1 - al; f[0] = f[0] * r + t0 * q; f[1] = f[1] * r + t1 * q; f[2] = f[2] * r + t2 * q; na, nb = t4 * q, t5 * q; f[3] = f[3] * r + (na * c - nb * s); f[4] = f[4] * r + (na * s + nb * c); f[5] = f[5] * r + t6 * q
            if al > .5: own[py, px] = i


def nest(seed=3):
    """Построить гнездо один раз: где чья голова, рельеф всей картинки (вдвое крупнее кадра), кто хозяин каждой точки. → out/s2d06/s03_nest.npz"""
    P, r, ov = pack(int(seed)); rg = np.random.default_rng(100 + int(seed)); print("наибольший нахлёст голов", round(ov, 2), "px"); z = r / HR; rot = rg.normal(0, .13, ND); D = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1]) + np.eye(ND) * 1e6; pal = np.full(ND, -1)
    for i in np.argsort(-r):                                                    # соседи разных красок
        near = pal[(D[i] < 1.35 * (r + r[i])) & (pal >= 0)]; c = np.array([(near == k).sum() + .25 * (pal == k).sum() / 25 + rg.random() * .4 for k in range(6)]); pal[i] = int(np.argmin(c))
    kind = rg.choice(4, ND, p=(.40, .22, .16, .22)); K = sorted(set(zip(pal.tolist(), kind.tolist())))
    with Pool(4) as pool: lib = dict(zip(K, pool.starmap(DF.face, [(DF.KINDS[p], int(k)) for p, k in K])))
    order = np.argsort(r + rg.uniform(-3, 3, ND)); N = np.zeros((NS * 2, NS * 2, 6), np.float32); own = np.full((NS * 2, NS * 2), -1, np.int16)
    for part in (0, 1):
        for i in order: place(N, own, int(i), lib[int(pal[i]), int(kind[i])][part], DF.S, DF.A0, DF.B0, (P[i, 0] - X0) * 2, (P[i, 1] - Y0) * 2, z[i] * 2, rot[i])
    E = np.zeros((ND, 2, 2)); vis = np.zeros((ND, 2)); yy, xx = np.mgrid[0:NS * 2, 0:NS * 2]; o = np.hypot(xx / 2 + X0 - CX, yy / 2 + Y0 - CY) > RI; N[o] = 0; own[o] = -1
    for i in range(ND):
        for e, (a, b) in enumerate(DF.EYES): c, s = math.cos(rot[i]), math.sin(rot[i]); E[i, e] = P[i] + np.array([a * c - b * s, a * s + b * c]) * z[i]; q = (E[i, e] - (X0, Y0)) * 2; R = DF.ER * z[i] * 2; ya, yb, xa, xb = [int(v) for v in (q[1] - R, q[1] + R, q[0] - R, q[0] + R)]; m = np.hypot(xx[ya:yb, xa:xb] - q[0], yy[ya:yb, xa:xb] - q[1]) < R; vis[i, e] = (own[ya:yb, xa:xb][m] == i).mean()
    print("глаз видно: меньше всего", vis.min().round(2), "| закрытых больше чем наполовину", int((vis < .5).sum()), "| на 20 %", int((vis < .8).sum())); q = np.sqrt(np.maximum(1e-6, N[..., 3] ** 2 + N[..., 4] ** 2)); np.savez(OUT / "s03_nest.npz", C=(np.clip(N[..., :3], 0, 1) * 255).astype(np.uint8), A=(np.clip(N[..., 3:5], -1, 1) * 127).astype(np.int8), g=(np.clip(N[..., 5], 0, 1) * 255).astype(np.uint8), own=own, P=P, r=r, z=z, rot=rot, pal=pal, kind=kind, E=E, vis=vis)


T0, KICK, REACH = 1.02, .028, 104.0                                             # период моргания, толчок соседу, до кого он достаёт (от края головы до края головы)
SHUT, HOLD, OPEN = .075, .035, .135                                            # веко: закрывается, стоит, открывается
TOG = .042                                                                     # «вместе»: не дальше этой доли периода от общего такта


@njit(cache=True)
def beat(ph, om, nb, nn, op, n, sub, kick):
    """Каждый малыш моргает по своим часам. Моргнул — соседи сдвигаются к нему: кто вот-вот моргнёт, спешит, кто только что моргнул, ждёт. → фазы по кадрам и миги морганий."""
    N = len(ph); F = np.zeros((n, N), np.float32); E = np.zeros((n * 6, 2)); m = 0; h = 1 / (60.0 * sub); d = np.zeros(N)
    for f in range(n):
        F[f] = ph
        for s in range(sub):
            t = f / 60 + s * h; d[:] = 0
            for i in range(N):
                if t < op[i]: continue
                ph[i] += om[i] * h
                if ph[i] >= 1:
                    ph[i] -= 1
                    if m < len(E): E[m, 0] = t; E[m, 1] = i; m += 1
                    for q in range(nn[i]): j = nb[i, q]; d[j] -= kick * math.sin(2 * math.pi * ph[j]) * (t >= op[j])
            for i in range(N): ph[i] = max(0.0, min(.99999, ph[i] + d[i]))
    return F, E[:m]


def together(F):
    """Сколько малышей в общем такте: самое людное место на круге фаз ± TOG."""
    n, N = F.shape; psi = np.zeros(n); g = np.linspace(0, 1, 200, endpoint=False)
    for f in range(n): d = np.abs((F[f][None] - g[:, None] + .5) % 1 - .5); c = np.exp(-(d / .05) ** 2).sum(1); psi[f] = g[np.argmax(c)]
    return psi, np.abs((F - psi[:, None] + .5) % 1 - .5)


def setup(seed):
    z = np.load(OUT / "s03_nest.npz"); P, r = z["P"], z["r"]; D = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1]) - r[:, None] - r[None]; near = (D < REACH) & ~np.eye(ND, dtype=bool); nn = near.sum(1); nb = np.zeros((ND, nn.max()), np.int64)
    for i in range(ND): nb[i, :nn[i]] = np.where(near[i])[0]
    rg = np.random.default_rng(seed); d = np.hypot(*(P - (CX, CY)).T); op = .16 + 1.10 * d / RI + rg.random(ND) * .34; first = np.argsort(-r)[:3]; op[first] = (-.20, .02, .16); return P, r, nb, nn, rg.random(ND) * .8, 1 / (T0 * (1 + .014 * np.clip(rg.normal(0, 1, ND), -2, 2))), op, rg


def tune(kick=KICK, a=0, b=40):
    """Когда сошлись все: перебор зёрен."""
    for seed in range(int(a), int(b)):
        P, r, nb, nn, ph, om, op, rg = setup(seed); F, E = beat(ph, om, nb, nn, op, 60 * 26, 4, kick); psi, d = together(F); c = (d < TOG).mean(1); full = np.where(np.convolve(c >= .999, np.ones(50), "valid") >= 50)[0]; print(seed, "соседей", round(nn.mean(), 1), "сошлись", None if not len(full) else round(full[0] / 60, 1), "доля по 2 с", (c[60::120] * 100).round().astype(int).tolist())


def fly(t):
    """Светлячок: плавно мечется по всей пещере."""
    t = np.asarray(t, float); return np.stack([CX + 318 * np.sin(1.07 * t + .55) + 84 * np.sin(2.63 * t + 1.0), CY - 12 + 262 * np.sin(1.49 * t + 2.45) + 70 * np.cos(3.05 * t)], -1)


def sim(seed=96, tail=1.75):
    """Прогон: фазы, веки, кто в такте, светлячок. Все в такте и моргнули вместе ещё раз → на следующем моргании темнота .62 с и вспышка."""
    seed = int(seed); P, r, nb, nn, ph, om, op, rg = setup(seed); n0 = 60 * 24; F, E = beat(ph.copy(), om, nb, nn, op, n0, 4, KICK); psi, d = together(F); inn = np.zeros((n0, ND), bool); on = np.zeros(ND, bool)
    for f in range(n0): on = (d[f] < TOG) | (on & (d[f] < TOG * 1.7)); on &= f / 60 > op + .4; inn[f] = on
    c = inn.mean(1); full = np.where(np.convolve(c >= .999, np.ones(45), "valid") >= 45)[0]; ta = full[0] / 60; w = np.where(np.diff(psi) < -.5)[0] / 60; tb = float(w[w > ta + 1.15][0]); last = np.array([E[(E[:, 1] == i) & (E[:, 0] > tb - .5 * T0)][0, 0] for i in range(ND)]); td = float(np.median(last)); tl = float(last.max()) + SHUT + .56; n = int(round((tl + tail) * 60)); T = np.arange(n) / 60
    lid = np.zeros((n, ND), np.float32)                                         # 0 — открыт, 1 — закрыт
    for i in range(ND):
        q = T < op[i] + .16; lid[q, i] = 1 - np.array([ease((t - op[i]) / .16) for t in T[q]])
        for t in E[E[:, 1] == i][:, 0]:
            if t > last[i] + 1e-6: break
            a, b = int(t * 60), min(n, int((t + SHUT + HOLD + OPEN) * 60) + 2); u = T[a:b] - t; v = np.where(u < SHUT, u / SHUT, np.where(u < SHUT + HOLD, 1, 1 - (u - SHUT - HOLD) / OPEN)); v = np.clip(v, 0, 1); v = v * v * (3 - 2 * v)
            if abs(t - last[i]) < 1e-6: a2 = int((t + SHUT) * 60); lid[a:, i] = np.maximum(lid[a:, i], np.clip((T[a:] - t) / SHUT, 0, 1)); break
            lid[a:b, i] = np.maximum(lid[a:b, i], v)
        q = T >= tl; lid[q, i] = 1 - np.clip((T[q] - tl - .02 * rg.random()) / .085, 0, 1)
    gold = np.zeros((n, ND), np.float32); g = np.zeros(ND)
    for f in range(n): g += np.clip(np.where(f / 60 > ta, 1.0, inn[min(f, n0 - 1)]) - g, -1 / 14, 1 / 9); gold[f] = g
    k = np.array([inn[max(0, f - 20):f + 21].mean() for f in range(n)]); k[T >= ta] = 1; show = np.zeros(n); now, way = 0.0, 1.0
    for f in range(n):                                                          # вперёд цифра идёт сразу, а назад — только когда доля ушла на 2 с лишним: без этого 43/42/43 мигало на три кадра
        e = 100 * k[f] - now; to = round(100 * k[f])
        if to != now and (k[f] in (0, 1) or e * way >= .6 or e * way <= -2.4): way = 1.0 if to > now else -1.0; now = to
        show[f] = now
    E = E[E[:, 0] <= last[E[:, 1].astype(int)] + 1e-6]; R = Rec()
    for f in range(n): R.shot(cnt=show[f], psi=psi[min(f, n0 - 1)], c=c[min(f, n0 - 1)])
    R.save(3, lid=lid, gold=gold, E=E, op=op, ta=ta, td=td, tl=tl, last=last); print("все в такте", round(ta, 2), "| последнее общее моргание", round(td, 2), "разброс", round(float(np.ptp(last)), 3), "с | вспышка", round(tl, 2), "| морганий", len(E), "| счёт по 2 с", show[60::120].astype(int).tolist(), "| честная доля", (c[60:n:120] * 100).round().astype(int).tolist())


@njit(cache=True, fastmath=True)
def cave(dst, C, A, g, x0, y0, fx, fy, fi, lx, ly, wave, lamp, amb):
    """Гнездо при свете светлячка (fx, fy, сила fi) и большой вспышки, которая расходится кругом от (lx, ly): wave — докуда дошла, lamp — сила."""
    n = C.shape[0] // 2
    for y in range(n):
        for x in range(n):
            X, Y = x0 + x + .5, y0 + y + .5; q = math.hypot(X - CX, Y - CY)
            if q > RI + 1: continue
            e = c01(RI + .5 - q); dl = math.hypot(X - lx, Y - ly); L = lamp * c01((wave - dl) / 90.0); fr = math.exp(-((wave - 40 - dl) / 46.0) ** 2) * lamp * .55 if wave < 1500 else 0.0; dx, dy = fx - X, fy - Y; d2 = dx * dx + dy * dy; at = fi / (1 + d2 / 5200.0) if fi > 0 else 0.0; at = at * c01(1.25 - d2 / 90000.0); il = 1 / math.sqrt(d2 + 3600.0); r = gg = b = 0.0
            for v in range(2):
                for u in range(2):
                    j, i = 2 * y + v, 2 * x + u; cr, cg, cb = C[j, i, 0] / 255.0, C[j, i, 1] / 255.0, C[j, i, 2] / 255.0; nx, ny = A[j, i, 0] / 127.0, A[j, i, 1] / 127.0; nz = math.sqrt(max(.02, 1 - nx * nx - ny * ny)); k = amb; kr, kg, kb = cr * k * .75, cg * k * .9, cb * k * 1.5; gl = g[j, i] / 255.0
                    if at > .004:
                        d = (nx * dx + ny * dy + nz * 60.0) * il; d = 0.0 if d < 0 else d; hx, hy, hz = dx * il, dy * il, 60.0 * il + 1; hn = 1 / math.sqrt(hx * hx + hy * hy + hz * hz); s = (nx * hx + ny * hy + nz * hz) * hn; s = (0.0 if s < 0 else s) ** 22 * gl * at * .9; w = at * (.10 + 1.05 * d); kr += cr * w * .92 + s * .9; kg += cg * w * 1.04 + s; kb += cb * w * .62 + s * .5
                    if L > 0 or fr > .003:
                        d = nx * LX + ny * LY + nz * LZ; d = 0.0 if d < 0 else d; s = nx * HX + ny * HY + nz * HZ; s = (0.0 if s < 0 else s) ** 26 * gl; w = L * (.40 + .82 * d); kr += cr * w + s * L + fr * (.30 + cr) * .9; kg += cg * w + s * L + fr * (.26 + cg) * .8; kb += cb * w + s * L + fr * (.14 + cb) * .5
                    r += kr; gg += kg; b += kb
            dst[int(Y), int(X), 0] = min(1.25, r * .25) * 255 * e; dst[int(Y), int(X), 1] = min(1.25, gg * .25) * 255 * e; dst[int(Y), int(X), 2] = min(1.25, b * .25) * 255 * e


@njit(cache=True, fastmath=True)
def halo(dst, x, y, r, col, a):
    for py in range(max(0, int(y - r)), min(dst.shape[0], int(y + r) + 1)):
        for px in range(max(0, int(x - r)), min(dst.shape[1], int(x + r) + 1)):
            d = math.hypot(px + .5 - x, py + .5 - y) / r
            if d < 1 and math.hypot(px - CX, py - CY) < RI: k = (1 - d) ** 2 * a * 255; dst[py, px, 0] += col[0] * k; dst[py, px, 1] += col[1] * k; dst[py, px, 2] += col[2] * k


@njit(cache=True, fastmath=True)
def eye(dst, own, who, x0, y0, ex, ey, R, rot, lid, u, v, pw, col, skin, ink, gold, Lr, Lg, Lb, lamp, hx, hy, ha, em):
    """Глаз: белок при местном свете (L), радужка светится сама (em), щель зрачка (pw: 0 — нитка, 1 — круглый), веки с золотой кромкой, блик светлячка (hx, hy, ha)."""
    c, s = math.cos(rot), math.sin(rot); q = R * 1.13 + 1.5; m = 4 if R < 13 else 3; inv = 1.0 / (m * m)
    for py in range(max(0, int(ey - q)), min(dst.shape[0], int(ey + q) + 1)):
        for px in range(max(0, int(ex - q)), min(dst.shape[1], int(ex + q) + 1)):
            r0 = g0 = b0 = a0 = 0.0
            for jj in range(m):
                for ii in range(m):
                    X, Y = px + (ii + .5) / m, py + (jj + .5) / m; j, i = int((Y - y0) * 2), int((X - x0) * 2)
                    if i < 0 or j < 0 or i >= own.shape[1] or j >= own.shape[0] or own[j, i] != who: continue
                    dx, dy = (X - ex) / R, (Y - ey) / R; a, b = dx * c + dy * s, -dx * s + dy * c; e = math.hypot(a, b)
                    if e > 1.12: continue
                    if e > 1: r0 += ink[0] * .25 * Lr; g0 += ink[1] * .25 * Lg; b0 += ink[2] * .25 * Lb; a0 += 1; continue
                    nz = math.sqrt(max(0.0, 1 - e * e * .82)); sm = .30 + .24 * (1 - a * a); o = 1 - lid; yu = sm + (-1.16 - sm) * o; yl = sm + (1.16 - sm) * o
                    if b < yu or b > yl:
                        t = (yu - b) if b < yu else (b - yl); d = max(0.0, dx * .9 * LX + dy * .9 * LY + nz * LZ); w = .42 + .75 * d; k = 1.0 if t > .17 else 0.0; dk = 1.0 if t < .06 else 0.0; f = (.30 if b > yl else 1.0) * (.72 if b > yl else 1.0) + (.28 if b > yl else 0.0); w *= .45 + .55 * min(1.0, Lg * 1.6); cr = (skin[0] * k + gold[0] * (1 - k)) * (1 - .82 * dk) * w * f; cg = (skin[1] * k + gold[1] * (1 - k)) * (1 - .82 * dk) * w * f; cb = (skin[2] * k + gold[2] * (1 - k)) * (1 - .82 * dk) * w * f; r0 += cr * Lr; g0 += cg * Lg; b0 += cb * Lb; a0 += 1; continue
                    sh = (.60 + .40 * c01((b - yu) / .45)) * (.55 + .45 * nz); cr, cg, cb = 1.0 * sh * Lr, .95 * sh * Lg, .87 * sh * Lb; p, z = a - u * .24, b - v * .24; f = math.hypot(p, z) / .80
                    if f > 1: k = math.exp(-(f - 1) / .13) * .34 * em; cr += col[0] * k; cg += col[1] * k; cb += col[2] * k
                    else:
                        th = math.atan2(z, p); fb = .5 + .5 * (.50 * math.sin(th * 17) + .30 * math.sin(th * 29 + 1.3) + .20 * math.sin(th * 43 + .4)); br = (.40 + .95 * math.exp(-((f - .52) / .30) ** 2)) * (.72 + .42 * fb) * (1 - .78 * c01((f - .84) / .14)); br *= .82 + .30 * z; wh = c01((.62 - f) / .5) * .34; k = em * br * (.70 + .30 * c01((b - yu) / .35)); cr, cg, cb = (col[0] + (1 - col[0]) * wh) * k, (col[1] + (1 - col[1]) * wh) * k, (col[2] + (.8 - col[2]) * wh) * k
                        w, h = .13 + .47 * pw, .66 - .04 * pw; y = abs(z) / h
                        if y < 1 and abs(p) < w * (1 - y * y) ** (.62 + .0 * pw): cr *= .03; cg *= .03; cb *= .05
                    t = math.hypot(a - hx, b - hy)
                    if t < .20: k = ha; cr += (1.0 - cr) * k; cg += (1.0 - cg) * k; cb += (.82 - cb) * k
                    t = math.hypot(a + .30, b + .36)
                    if t < .19: k = .30 + .66 * lamp; cr += (1 - cr) * k; cg += (1 - cg) * k; cb += (1 - cb) * k
                    r0 += cr; g0 += cg; b0 += cb; a0 += 1
            if a0 > 0: k = a0 * inv; f = dst[py, px]; f[0] = f[0] * (1 - k) + min(1.2, r0 / a0) * 255 * k; f[1] = f[1] * (1 - k) + min(1.2, g0 / a0) * 255 * k; f[2] = f[2] * (1 - k) + min(1.2, b0 / a0) * 255 * k


GOLD = np.array([1.0, .74, .12]); OWN = np.array([[.16, .86, 1.0], [.20, 1.0, .58], [.62, .42, 1.0], [1.0, .26, .78], [.26, .50, 1.0], [1.0, .28, .30]])


class Scene(Fast):
    NO = 3; ROWS = [[("300 EYES", RED)], [("IN THE DARK.", WHITE)], [("WILL THEY ALL", WHITE)], [("BLINK", WHITE), ("TOGETHER?", RED)]]; LABEL = "IN SYNC"; SIZE = 86; EVERY = 3; fmt = staticmethod(lambda v: f"{v}%")

    def setup(s):
        q = np.load(OUT / "s03_nest.npz"); s.q = {k: q[k] for k in q.files}; q = s.q; rg = np.random.default_rng(9); P, pal = q["P"], q["pal"]; s.R = 18.5 * q["z"]; s.tl, s.td = float(s.z["tl"]), float(s.z["td"]); s.lag = rg.uniform(.03, .14, ND); s.skin = np.array([DF.PAL[DF.KINDS[p]]["skin"] for p in pal], float); s.ink = np.array([DF.PAL[DF.KINDS[p]]["ink"] for p in pal], float); s.gd = np.array([DF.PAL[DF.KINDS[p]]["gold"] for p in pal], float); D = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1]) + np.eye(ND) * 1e6; col = np.full(ND, -1)
        for i in np.argsort(-q["r"]): nr = col[(D[i] < 1.4 * (q["r"] + q["r"][i])) & (col >= 0)]; c = np.array([(nr == k).sum() + rg.random() * .6 for k in range(6)]); col[i] = int(np.argmin(c))
        s.own = OWN[col]; m = np.hypot(*(P - (CX + 40, CY + 150)).T) + 400 * (np.abs(q["r"] - 42) > 5); s.wink = int(np.argmin(m)); s.last(s.tl + .12, "THEY SEE YOU!")

    def light(s, t):
        """Светлячок: место и сила; перед темнотой плывёт к середине и гаснет вместе с глазами."""
        p = fly(t); k = ease((t - (s.td - 2.6)) / 2.4); p = p * (1 - k) + np.array([CX + 6, CY - 30]) * k; f = (.94 + .06 * math.sin(t * 9)) * min(1, .4 + t / .3) * (1 - ease((t - s.td) / .10)); return p, f

    def draw(s, f, i, t):
        q, z = s.q, s.z; p, fi = s.light(t); u = t - s.tl; lamp = ease(u / .05) if u > 0 else 0.0; wave = 40 + 2900 * max(0.0, u); lx, ly = CX + 6.0, CY - 30.0; cave(f, q["C"], q["A"], q["g"], X0, Y0, p[0], p[1], fi * 1.15, lx, ly, wave, lamp, .020); lid = z["lid"][i]; gold = z["gold"][i]; E = q["E"]; R = s.R; C = s.own * (1 - gold[:, None]) + GOLD * gold[:, None]
        for k in range(ND):
            o = 1 - lid[k]
            if o > .05 and u < .2:
                for e in (0, 1): halo(f, E[k, e, 0], E[k, e, 1], R[k] * 2.7, C[k], .23 * o * (1 - lamp))
        for k in range(ND):
            for e in (0, 1):
                x, y = E[k, e]; r = R[k]; g = s.light(max(0.0, t - s.lag[k]))[0]; dx, dy = g[0] - x, g[1] - y; d = math.hypot(dx, dy) + 1e-6; m = min(1.0, d / 60) * .95; c, w = math.cos(q["rot"][k]), math.sin(q["rot"][k]); gx, gy = (dx * c + dy * w) / d, (-dx * w + dy * c) / d; at = fi * 1.15 / (1 + d * d / 5200.0); L = np.array([.10, .12, .20]) * .9 + at * np.array([.92, 1.04, .62]) * .95; ll = lamp * min(1.0, max(0.0, (wave - math.hypot(x - lx, y - ly)) / 90)); L = L * (1 - ll) + ll; pw = .62 - .5 * min(1.0, at * 1.6); em = 1.30 - .28 * ll; l = lid[k]
                if u > -.4: a = ease((u + .02) / .10); gx, gy = gx * (1 - a), gy * (1 - a); pw = .85 if u < .06 else .85 - .80 * ease((u - .06) / .22) + .30 * ease((u - .5) / .5)
                if k == s.wink and e == 0 and u > .80: v = u - .80; l = max(l, ease(v / .09) * (1 - ease((v - .30) / .14)))
                eye(f, q["own"], k, X0, Y0, x, y, r, q["rot"][k], l, gx * m, gy * m, pw, C[k], s.skin[k], s.ink[k], s.gd[k], L[0], L[1], L[2], ll, gx * .50, gy * .50, min(.95, at * 1.5) * (1 - ll), em)
        if fi > .02:                                                             # сам светлячок: крылышки, тельце, огонёк
            for r, a in ((74.0, .20 * fi), (26.0, .55 * fi)): halo(f, p[0], p[1], r, np.array([.80, 1.0, .40]), a)
            from s4_fast import disc
            wg = 5 + 2.2 * math.sin(t * 95); disc(f, np.array([p[0] - 6, p[0] + 6, p[0], p[0]]), np.array([p[1] - 5, p[1] - 5, p[1], p[1]]), np.zeros(4), np.array([wg, wg, 5.4, 3.2]), np.array([[200., 225, 160], [200, 225, 160], [214, 255, 110], [255, 255, 235]]), np.array([.28, .28, 1, 1]) * fi)
        if 0 < u < .35: halo(f, lx, ly, 420 * (1 + u), np.array([1.0, .93, .70]), 1.1 * (1 - u / .35) ** 2)
        circle(f, CX, CY, RI, 8.0, np.array(WHITE, float), 1.0, .10, 16.0, 0.0)


if __name__ == "__main__" and sys.argv[1] == "tune": tune(*map(float, sys.argv[2:])); sys.exit()
if __name__ == "__main__" and sys.argv[1] == "nest": nest(*map(int, sys.argv[2:])); sys.exit()
if __name__ == "__main__": main(SPEC, sim, Scene, [(312, .5), (316, 4.0), (321, 8.0), (326, 13.0), (329, 17.0)], __file__, 483.0)
