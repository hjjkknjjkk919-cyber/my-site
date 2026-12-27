"""Дракон в деталях (26.12.2026: «хочу его сделать детально красивым выделяющимся среди всех конкурентов»).
Путь по кругу, длина и пасть — те же, что в dragon_art.py: физика и счёт сцены не меняются. Другое — рисунок: свет считается в каждой точке, чешуя с золотым кантом, грива,
рога, усы, живой глаз, а живот — янтарное стекло: видно, как проглоченные шарики едут внутри к хвосту.   Рисует paint(кадр 0…255, …)."""
import math
from functools import lru_cache
import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter
import dragon_art as DA

SS = 2; STEP = DA.STEP; TAU = 2 * math.pi
_l = np.array([-.46, -.60, .655]); _l /= np.linalg.norm(_l); _h = _l + (0, 0, 1); _h /= np.linalg.norm(_h); LX, LY, LZ = map(float, _l); HX, HY, HZ = map(float, _h)       # свет слева сверху
c_ = lambda *v: np.array(v, np.float32) / 255
PAL = {  # кант, кожа, глубокая тень, хребет, золото, золото в тени, живот, живот в тени, грива (корень, середина, кончик), рог (корень, кончик), контровой свет, язык
    "ruby": dict(ink=c_(34, 4, 26), skin=c_(226, 30, 44), deep=c_(112, 4, 38), back=c_(255, 92, 46), gold=c_(255, 204, 88), gdark=c_(150, 74, 16), belly=c_(255, 186, 84), bdark=c_(196, 88, 26), mane=(c_(8, 84, 126), c_(24, 196, 204), c_(214, 255, 238)), horn=(c_(132, 74, 40), c_(255, 232, 176)), rim=c_(120, 220, 255), tong=c_(255, 92, 128)),
    "jade": dict(ink=c_(4, 26, 34), skin=c_(14, 176, 118), deep=c_(2, 70, 74), back=c_(120, 236, 120), gold=c_(255, 210, 92), gdark=c_(150, 86, 18), belly=c_(255, 204, 100), bdark=c_(196, 110, 30), mane=(c_(150, 14, 34), c_(255, 92, 34), c_(255, 226, 110)), horn=(c_(132, 82, 44), c_(255, 238, 190)), rim=c_(120, 255, 220), tong=c_(255, 92, 128)),
    "onyx": dict(ink=c_(10, 6, 14), skin=c_(58, 50, 78), deep=c_(16, 12, 28), back=c_(104, 88, 132), gold=c_(255, 206, 92), gdark=c_(150, 82, 16), belly=c_(255, 168, 60), bdark=c_(190, 70, 14), mane=(c_(150, 66, 6), c_(255, 178, 48), c_(255, 248, 190)), horn=(c_(150, 88, 24), c_(255, 226, 140)), rim=c_(255, 190, 90), tong=c_(255, 84, 110)),
    "ice": dict(ink=c_(8, 10, 46), skin=c_(44, 104, 246), deep=c_(24, 22, 124), back=c_(92, 208, 255), gold=c_(236, 246, 255), gdark=c_(92, 116, 190), belly=c_(150, 236, 255), bdark=c_(38, 132, 214), mane=(c_(96, 24, 168), c_(236, 70, 214), c_(255, 214, 250)), horn=(c_(96, 116, 178), c_(240, 252, 255)), rim=c_(255, 130, 240), tong=c_(255, 100, 170)),
}


# ── свет и кисти ─────────────────────────────────────────────────────────
@njit(inline="always", fastmath=True)
def lit(nx, ny, nz, p):
    d = nx * LX + ny * LY + nz * LZ; d = 0.0 if d < 0 else d; s = nx * HX + ny * HY + nz * HZ; s = 0.0 if s < 0 else s ** p; r = nx * .66 + ny * .52; r = 0.0 if r < 0 else r; return d, s, (1 - nz) * (1 - nz) * r


@njit(inline="always", fastmath=True)
def put(b, y, x, r, g, bl, a): k = 1 - a; b[y, x, 0] = b[y, x, 0] * k + r * a; b[y, x, 1] = b[y, x, 1] * k + g * a; b[y, x, 2] = b[y, x, 2] * k + bl * a; b[y, x, 3] = b[y, x, 3] * k + a


@njit(inline="always", fastmath=True)
def c01(v): return 0.0 if v < 0 else 1.0 if v > 1 else v


@njit(cache=True, fastmath=True)
def tube(b, X, Y, R, C, ink, w, gloss, hair, rim, flat):
    """Сужающаяся трубка вдоль ломаной: кант w, объём, пряди (hair), блик (gloss). C — цвет в каждой точке; flat 0…1 — насколько плоская (лист, а не жгут)."""
    n = len(X); m = R.max() + w + 2; H, W = b.shape[:2]; x0, x1 = max(0, int(X.min() - m)), min(W, int(X.max() + m) + 2); y0, y1 = max(0, int(Y.min() - m)), min(H, int(Y.max() + m) + 2)
    if x1 <= x0 or y1 <= y0: return
    best = np.full((y1 - y0, x1 - x0), np.float32(-1e9)); Q = np.zeros((y1 - y0, x1 - x0, 4), np.float32)
    for i in range(n - 1):
        ax, ay = X[i], Y[i]; dx, dy = X[i + 1] - ax, Y[i + 1] - ay; L2 = dx * dx + dy * dy + 1e-9; Lg = math.sqrt(L2); mx, my = -dy / Lg, dx / Lg; rr = max(R[i], R[i + 1]) + w + 1.5
        for y in range(max(y0, int(min(ay, ay + dy) - rr)), min(y1, int(max(ay, ay + dy) + rr) + 2)):
            for x in range(max(x0, int(min(ax, ax + dx) - rr)), min(x1, int(max(ax, ax + dx) + rr) + 2)):
                px, py = x + .5 - ax, y + .5 - ay; t = c01((px * dx + py * dy) / L2); ex, ey = px - t * dx, py - t * dy; r = R[i] + (R[i + 1] - R[i]) * t; v = r - math.sqrt(ex * ex + ey * ey)
                if v > best[y - y0, x - x0]: best[y - y0, x - x0] = v; q = Q[y - y0, x - x0]; r = max(r, .6); q[0] = i + t; q[1] = (ex * mx + ey * my) / r; q[2] = ex / r; q[3] = ey / r
    for y in range(y0, y1):
        for x in range(x0, x1):
            v = best[y - y0, x - x0]; a = c01(v + w + .5)
            if a <= 0: continue
            q = Q[y - y0, x - x0]; k = c01(v + .5); i = min(n - 2, int(q[0])); t = q[0] - i; s = q[1]; nx, ny = q[2] * (1 - flat), q[3] * (1 - flat); nz = math.sqrt(max(0.0, 1 - nx * nx - ny * ny)); d, sp, ri = lit(nx, ny, nz, 18.0); g = (.40 + .78 * d) * (1 - hair * (.5 - .5 * math.cos(s * 10.5))); e = gloss * sp
            put(b, y, x, ink[0] + (min(1.3, (C[i, 0] + (C[i + 1, 0] - C[i, 0]) * t) * g + e + ri * rim[0]) - ink[0]) * k, ink[1] + (min(1.3, (C[i, 1] + (C[i + 1, 1] - C[i, 1]) * t) * g + e + ri * rim[1]) - ink[1]) * k, ink[2] + (min(1.3, (C[i, 2] + (C[i + 1, 2] - C[i, 2]) * t) * g + e + ri * rim[2]) - ink[2]) * k, a)


@njit(cache=True, fastmath=True)
def gut(b, X, Y, tx, ty, rad, hot):
    """Зев: многоугольник, тёмный у горла, малиновый у губ; hot — отсвет проглоченного."""
    n = len(X); H, W = b.shape[:2]
    for y in range(max(0, int(Y.min())), min(H, int(Y.max()) + 2)):
        for x in range(max(0, int(X.min())), min(W, int(X.max()) + 2)):
            px, py = x + .5, y + .5; o = False; j = n - 1
            for i in range(n):
                if (Y[i] > py) != (Y[j] > py) and px < (X[j] - X[i]) * (py - Y[i]) / (Y[j] - Y[i]) + X[i]: o = not o
                j = i
            if o: q = min(1.0, math.hypot(px - tx, py - ty) / rad); g = math.exp(-q * q * 5) * hot; put(b, y, x, .10 + .52 * q * q + g * 1.1, .01 + .05 * q + g * .62, .05 + .16 * q + g * .16, 1.0)


@njit(cache=True, fastmath=True)
def stampg(b, G, S, a0, b0, ox, oy, fx, fy, z, ja, jb, ang, rim, amb, m_=1.0):
    """Деталь головы: в каждой точке цвет, наклон поверхности и блеск; освещается уже повёрнутой. ang — поворот вокруг сустава (ja, jb); m_ = −1 — морда смотрит влево."""
    h, w = G.shape[:2]; H, W = b.shape[:2]; C, Sn = math.cos(ang), math.sin(ang); dx, dy = -fy * m_, fx * m_; x0 = y0 = 1e9; x1 = y1 = -1e9
    for u, v in ((0, 0), (w, 0), (0, h), (w, h)):
        p, q = a0 + u / S - ja, b0 + v / S - jb; p, q = ja + p * C + q * Sn, jb - p * Sn + q * C; X, Y = ox + (fx * p + dx * q) * z, oy + (fy * p + dy * q) * z; x0 = min(x0, X); x1 = max(x1, X); y0 = min(y0, Y); y1 = max(y1, Y)
    for y in range(max(0, int(y0)), min(H, int(y1) + 2)):
        for x in range(max(0, int(x0)), min(W, int(x1) + 2)):
            X, Y = (x + .5 - ox) / z, (y + .5 - oy) / z; p, q = X * fx + Y * fy - ja, X * dx + Y * dy - jb; p, q = p * C - q * Sn, p * Sn + q * C; u, v = (p + ja - a0) * S - .5, (q + jb - b0) * S - .5; i, j = int(math.floor(u)), int(math.floor(v))
            if i < 0 or j < 0 or i >= w - 1 or j >= h - 1: continue
            fu, fv = u - i, v - j; k0, k1, k2, k3 = (1 - fu) * (1 - fv), fu * (1 - fv), (1 - fu) * fv, fu * fv; a = G[j, i, 3] * k0 + G[j, i + 1, 3] * k1 + G[j + 1, i, 3] * k2 + G[j + 1, i + 1, 3] * k3
            if a < .004: continue
            m = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
            for c in range(7): m[c] = (G[j, i, c] * k0 + G[j, i + 1, c] * k1 + G[j + 1, i, c] * k2 + G[j + 1, i + 1, c] * k3) / a
            na, nb = m[4], m[5]; na, nb = na * C + nb * Sn, -na * Sn + nb * C; nx, ny = fx * na + dx * nb, fy * na + dy * nb; nz = math.sqrt(max(.02, 1 - nx * nx - ny * ny)); d, sp, ri = lit(nx, ny, nz, 26.0); g = amb + .82 * d; e = m[6] * sp
            put(b, y, x, min(1.3, m[0] * g + e + ri * rim[0]), min(1.3, m[1] * g + e + ri * rim[1]), min(1.3, m[2] * g + e + ri * rim[2]), min(1.0, a))


@njit(cache=True, fastmath=True)
def eye(b, x0, y0, R, fx, fy, u, v, pup, lid, w, ink, skin, gold, m_=1.0):
    """Глаз: белок, радужка с волокнами, щель зрачка, блики; сверху злое веко с золотым краем. (fx, fy) — куда смотрит морда."""
    H, W = b.shape[:2]; dx, dy = -fy * m_, fx * m_; q = R + w + 2; ir = R * .80; ix, iy = x0 + u * R * .24, y0 + v * R * .24
    for y in range(max(0, int(y0 - q)), min(H, int(y0 + q) + 2)):
        for x in range(max(0, int(x0 - q)), min(W, int(x0 + q) + 2)):
            X, Y = x + .5 - x0, y + .5 - y0; r = math.hypot(X, Y); a = c01(R + w - r + .5)
            if a <= 0: continue
            k = c01(R - r + .5); g = c01(R + w * .52 - r + .5); r0, g0, b0 = ink[0] + (gold[0] * .9 - ink[0]) * g, ink[1] + (gold[1] * .9 - ink[1]) * g, ink[2] + (gold[2] * .9 - ink[2]) * g; k2 = c01(R + w * .12 - r + .5); r0 -= r0 * k2 * .85; g0 -= g0 * k2 * .85; b0 -= b0 * k2 * .85
            if k > 0:
                sh = .62 + .38 * c01((X * dx + Y * dy) / R * .9 + .75); cr, cg, cb = 1.0 * sh, .95 * sh, .86 * sh; P, Q = x + .5 - ix, y + .5 - iy; e = math.hypot(P, Q); t = e / ir; m = c01(ir - e + .5)
                if m > 0:
                    th = math.atan2(Q, P); f = .10 * math.sin(th * 17) + .08 * math.sin(th * 29 + 1.3) + .05 * math.sin(th * 47 + .4); s = c01(t * 1.15 + f * t); A, B, C = (1.0, .95, .42) if s < .5 else (1.0, .66, .10), (1.0, .66, .10) if s < .5 else (.86, .20, .03), (s * 2) if s < .5 else s * 2 - 1; l = (1 - .75 * c01((t - .80) / .20)) * (.72 + .5 * c01((P * dx + Q * dy) / ir * .6 + .45)); cr += (((A[0] + (B[0] - A[0]) * C) * l) - cr) * m; cg += (((A[1] + (B[1] - A[1]) * C) * l) - cg) * m; cb += (((A[2] + (B[2] - A[2]) * C) * l) - cb) * m
                    p1, p2 = (P * fx + Q * fy), (P * dx + Q * dy); pw, ph = ir * (.20 + .06 * (1 - pup)), ir * (.24 + .56 * pup); z = c01((1 - math.sqrt((p1 / pw) ** 2 + (p2 / ph) ** 2)) * pw + .5); cr -= cr * z * .97; cg -= cg * z * .98; cb -= cb * z * .94
                for hx, hy, hr, ha in ((-.30, -.36, .20, .98), (.30, .30, .10, .62)): z = c01(hr * R - math.hypot(X - hx * R, Y - hy * R) + .5) * ha; cr += (1 - cr) * z; cg += (1 - cg) * z; cb += (1 - cb) * z
                if lid > .01:
                    p1, p2 = (X * fx + Y * fy) / R, (X * dx + Y * dy) / R; e = (-1.06 + 2.1 * lid + p1 * .46 - p2) * R; z = c01(e + .5)
                    if z > 0: nz = math.sqrt(max(0.0, 1 - (r / R) ** 2 * .8)); d, sp, _ = lit(X / R * .9, Y / R * .9, nz, 20.0); l = .36 + .80 * d; o = c01(5.5 - e); j = c01(2.2 - e); cr += (((skin[0] * l + sp * .25) * (1 - o) + gold[0] * o * (1 - .8 * j)) - cr) * z; cg += (((skin[1] * l + sp * .25) * (1 - o) + gold[1] * o * (1 - .8 * j)) - cg) * z; cb += (((skin[2] * l + sp * .25) * (1 - o) + gold[2] * o * (1 - .8 * j)) - cb) * z
                r0 += (cr - r0) * k; g0 += (cg - g0) * k; b0 += (cb - b0) * k
            put(b, y, x, r0, g0, b0, a)


@njit(inline="always")
def hsh(i, j): v = math.sin(i * 127.1 + j * 311.7) * 43758.5453; return v - math.floor(v)


@njit(cache=True, fastmath=True)
def skin(b, ss, ox, oy, cx, cy, RI, phi, lead, gone, T, U, d0, d1, turn, A, w, ins, glow, gs, zh, ink, sk, deep, back, gold, gdk, bel, bdk, rim):
    """Тело: для каждой точки кадра — место на теле (d вдоль, h над кругом), дальше чешуя, золотой кант или янтарный живот с шарами внутри. A — резкость узора (на бегу слабее, чтобы не рябило)."""
    H, W = b.shape[:2]; full = 2 * math.pi * RI; p0 = phi - lead / RI; cp, sp0 = math.cos(p0), math.sin(p0); hm = T.max() + w + 2; xe, ye = cx + RI * cp, cy + RI * sp0; VB, VG = .46, .075; IH, IW = ins.shape[:2]; GH, GW = glow.shape[:2]; NR = 4.0; PL = 25.0
    for y in range(H):
        Y = oy + (y + .5) / ss
        for x in range(W):
            X = ox + (x + .5) / ss; dx, dy = X - cx, Y - cy; ok = False
            if gone > 0:
                e = (X - xe) * sp0 - (Y - ye) * cp
                if e > 0:
                    h = -((X - xe) * cp + (Y - ye) * sp0); d = gone - lead - e
                    if -w - 1 < h < hm and d0 <= d <= d1: ok = True; ux, uy, tx, ty = -cp, -sp0, -sp0, cp
            if not ok:
                q = math.sqrt(dx * dx + dy * dy); h = RI - q
                if h < -w - 1 or h > hm: continue
                d = ((math.atan2(dy, dx) - p0) % (2 * math.pi)) * RI + gone - lead
                if turn and d + full <= d1 + 3: d += full
                if d < d0 or d > d1 or d < gone - lead: continue
                ux, uy, tx, ty = -dx / q, -dy / q, -dy / q, dx / q
            k = d / 4; i = min(len(T) - 2, max(0, int(k))); k = c01(k - i); t_, u_ = T[i] + (T[i + 1] - T[i]) * k, U[i] + (U[i + 1] - U[i]) * k; Ht = max(t_ - u_, 1.0); v = (h - u_) / Ht; o = max(-v, v - 1) * Ht; a = c01((w - o) * ss + .5)
            if a <= 0: continue
            k = c01(-o * ss + .5); r = g = bl = 0.0
            if k > 0:
                v = c01(v); c = 2 * v - 1; fi, fj = min(IW - 1, max(0, int(X))), min(IH - 1, max(0, int(Y))); gx, gy = min(GW - 1.001, max(0.0, X / gs - .5)), min(GH - 1.001, max(0.0, Y / gs - .5)); gi, gj = int(gx), int(gy); fu, fv = gx - gi, gy - gj; G0 = G1 = G2 = 0.0
                for jj in range(2):
                    for ii in range(2): z = (fu if ii else 1 - fu) * (fv if jj else 1 - fv); G0 += glow[gj + jj, gi + ii, 0] * z; G1 += glow[gj + jj, gi + ii, 1] * z; G2 += glow[gj + jj, gi + ii, 2] * z
                ao = c01(.50 + d / (46 * zh))
                if v < VB:                                                     # живот: янтарь, рёбра, внутри шары
                    m = v / VB; ph = (d + 13 * (1 - m) * (1 - m)) / (STEP / 2); n = math.floor(ph); f = ph - n; al = 1.0 if int(n) % 2 else 1 - .17 * (.45 + .55 * A); rb = math.exp(-((f - .5) / .5) ** 2); gr = math.exp(-(min(f, 1 - f) / .055) ** 2); nd = (f - .5) * .85 * (.4 + .6 * A); nu = c * .95; nx, ny = ux * nu + tx * nd, uy * nu + ty * nd; q = nx * nx + ny * ny
                    if q > .96: z = math.sqrt(.96 / q); nx *= z; ny *= z; q = .96
                    D, sp, ri = lit(nx, ny, math.sqrt(1 - q), 34.0); z = c01(math.sin(math.pi * min(1.0, m * .92 + .06))); l = (.46 + .74 * D) * al; r, g, bl = [(bdk[c] + (bel[c] - bdk[c]) * (.25 + .75 * z * rb)) * l for c in range(3)]; z = gr * (.30 + .30 * A); r -= (r - gdk[0] * .55) * z; g -= (g - gdk[1] * .55) * z; bl -= (bl - gdk[2] * .55) * z
                    z = ins[fj, fi, 3] * .92; r = r * (1 - z) + ins[fj, fi, 0] * .92; g = g * (1 - z) + ins[fj, fi, 1] * .92; bl = bl * (1 - z) + ins[fj, fi, 2] * .92; e = .34 * (1 - .60 * z); r += G0 * e; g += G1 * e; bl += G2 * e; e = sp * .75 * (1 - .70 * z); r += e; g += e; bl += e * .9; z = c01((m - .10) / .10) * c01((.24 - m) / .08) * .22; r += z; g += z; bl += z; e = max(r, g, bl)        # стеклянный блик вдоль
                    if e > 1.02: e = 1.02 / e; r *= e; g *= e; bl *= e                    # полный живот светится своим цветом, а не выгорает добела
                elif v < VB + VG: f = (v - VB) / VG * 2 - 1; nx, ny = ux * f * .9, uy * f * .9; D, sp, ri = lit(nx, ny, math.sqrt(1 - .81 * f * f), 14.0); l = .42 + .95 * D; r, g, bl = [gold[c] * l + sp * .55 for c in range(3)]                       # золотой шнур
                else:                                                          # чешуя: ряды внахлёст, остриём к хвосту
                    an = math.asin(min(1.0, c)); lo = 2 * (VB + VG) - 1; yy = (an - lo) / (math.pi / 2 - lo) * NR; xx = d / PL; i0 = int(math.floor(xx)); e = -1.0; sh = 0.0; wj = 0.0; hi = 0; hj = 0
                    for i in range(i0 - 1, i0 + 1):
                        of = .5 * (i & 1); j = math.floor(yy - of + .5); wq = (yy - of - j) / .60; z = .28 + 1.0 * math.sqrt(max(0.0, 1 - wq * wq)) - (xx - i)
                        if z > 0: e = z; wj = wq; hi = i; hj = int(j); break
                        sh = max(sh, math.exp(z / .13))
                    if e < 0: e = .5
                    z = math.exp(-(e / .10) ** 2); tn = 1 + (.34 * hsh(hi, hj) - .17) * (.35 + .65 * A); q = c01(yy / NR * 1.15); nd = (-.24 + .95 * z) * A; nu = min(.97, c + wj * .24 * A); nx, ny = ux * nu + tx * nd, uy * nu + ty * nd; q2 = nx * nx + ny * ny
                    if q2 > .97: s = math.sqrt(.97 / q2); nx *= s; ny *= s; q2 = .97
                    D, sp, ri = lit(nx, ny, math.sqrt(1 - q2), 20.0); l = (.34 + .92 * D) * tn * (1 - .45 * sh * (.3 + .7 * A)); s = z * (.22 + .58 * A); r, g, bl = [((deep[c] + (sk[c] - deep[c]) * (.35 + .65 * q) + (back[c] - sk[c]) * max(0.0, q - .62) * 1.5) * (1 - s) + gold[c] * s) * l + sp * .42 for c in range(3)]; r += G0 * .20; g += G1 * .20; bl += G2 * .20
                r, g, bl = r * ao + ri * rim[0] * .8, g * ao + ri * rim[1] * .8, bl * ao + ri * rim[2] * .8
            put(b, y, x, ink[0] + (min(1.25, r) - ink[0]) * k, ink[1] + (min(1.25, g) - ink[1]) * k, ink[2] + (min(1.25, bl) - ink[2]) * k, a)


@njit(cache=True, fastmath=True)
def balls4(b, X, Y, R, C):
    """Проглоченные шары: в отдельный слой с прозрачностью."""
    H, W = b.shape[:2]
    for i in range(len(X)):
        x0, y0, r = X[i], Y[i], R[i]
        for y in range(max(0, int(y0 - r - 1)), min(H, int(y0 + r + 2))):
            for x in range(max(0, int(x0 - r - 1)), min(W, int(x0 + r + 2))):
                dx, dy = x + .5 - x0, y + .5 - y0; a = c01(r - math.sqrt(dx * dx + dy * dy) + .5)
                if a > 0: d = math.sqrt(dx * dx + dy * dy) / r; l = c01(.62 - math.hypot(dx / r + .22, dy / r + .28)) * .75; s = 1.08 - .50 * d * d * d; put(b, y, x, C[i, 0] * s + (1 - C[i, 0]) * l, C[i, 1] * s + (1 - C[i, 1]) * l, C[i, 2] * s + (1 - C[i, 2]) * l, a)


@njit(cache=True, fastmath=True)
def down(f, b, ss, x0, y0, A):
    """Слой ss× → кадр: среднее по квадратам, поверх того, что уже нарисовано."""
    H, W = b.shape[0] // ss, b.shape[1] // ss; k = 1.0 / (ss * ss)
    for y in range(H):
        Y = y + y0
        if Y < 0 or Y >= f.shape[0]: continue
        for x in range(W):
            X = x + x0
            if X < 0 or X >= f.shape[1]: continue
            r = g = bl = a = 0.0
            for j in range(ss):
                for i in range(ss): q = b[y * ss + j, x * ss + i]; r += q[0]; g += q[1]; bl += q[2]; a += q[3]
            if a > 0: a *= k * A; f[Y, X, 0] = min(255.0, f[Y, X, 0] * (1 - a) + r * k * A * 255); f[Y, X, 1] = min(255.0, f[Y, X, 1] * (1 - a) + g * k * A * 255); f[Y, X, 2] = min(255.0, f[Y, X, 2] * (1 - a) + bl * k * A * 255)


# ── кривые ───────────────────────────────────────────────────────────────
def curve(q, n=24):
    """Гладкая кривая через точки."""
    q = np.asarray(q, float); q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]]); m = len(q) - 3; u = np.linspace(0, m, n); i = np.minimum(u.astype(int), m - 1); t = (u - i)[:, None]; a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)


def loop(q, n=260):
    q = np.asarray(q, float); m = len(q); u = np.linspace(0, m, n, endpoint=False); i = u.astype(int); t = (u - i)[:, None]; a, b, c, d = q[(i - 1) % m], q[i % m], q[(i + 1) % m], q[(i + 2) % m]
    return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)


ramp = lambda n, *C: np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(C)), [c[k] for c in C]) for k in range(3)], 1).astype(np.float32)
leaf = lambda n, r, p=.32: r * np.minimum(1, (np.linspace(0, 1, n) / p) ** .6) * (1 - np.linspace(0, 1, n) ** 2.2) ** .8 + .5
horn_ = lambda n, r, e=.8: r * (1 - np.linspace(0, 1, n)) ** .7 + e


# ── голова: один раз лепим рельеф, потом поворачиваем и освещаем ─────────
S = 7.0; A0, B0, A1, B1 = -60.0, -66.0, 124.0, 56.0; NW, NH = int((A1 - A0) * S), int((B1 - B0) * S)
UP = [(-34, 11), (-39, -6), (-31, -23), (-13, -34), (7, -39.5), (25, -37), (39, -29), (50, -21.5), (62, -19), (71, -20.5), (81, -25.5), (92, -25), (101, -18), (103, -8), (98, 1), (89, 6.5), (78, 4), (66, 6), (52, 4.6), (38, 6.6), (22, 8), (6, 12), (-14, 15.5)]
LOW = [(-36, 6), (-12, 10.5), (8, 12), (30, 13.4), (50, 12.6), (70, 13.4), (84, 11.8), (93.5, 13.6), (96, 21), (88, 29.5), (72, 33), (48, 33), (20, 33.6), (-6, 33.6), (-28, 30), (-40, 19)]


def area(q): im = Image.new("L", (NW, NH), 0); ImageDraw.Draw(im).polygon([((a - A0) * S, (b - B0) * S) for a, b in q], fill=255); return np.asarray(im) > 127


def off(q): im = Image.new("L", (NW, NH), 0); ImageDraw.Draw(im).line([((a - A0) * S, (b - B0) * S) for a, b in q], fill=255, width=2); return distance_transform_edt(np.asarray(im) < 127) / S


def dome(m, rnd, h): x = np.clip(distance_transform_edt(m) / S / rnd, 0, 1); return h * np.sqrt(1 - (1 - x) ** 2)


def scaly(a, b, la, lb):
    """Чешуя в координатах головы, остриём назад → (расстояние до края, поперёк, тень соседа, номер)."""
    xx, yy = -a / la, b / lb; i0 = np.floor(xx).astype(int); e = np.full(a.shape, -1.0); wj = np.zeros(a.shape); sh = np.zeros(a.shape); idn = np.zeros(a.shape)
    for i in (i0 - 1, i0):
        of = .5 * (i & 1); j = np.floor(yy - of + .5); w = (yy - of - j) / .60; z = .28 + np.sqrt(np.maximum(0, 1 - w * w)) - (xx - i); free = e < 0; hit = free & (z > 0); sh = np.where(free & ~hit, np.maximum(sh, np.exp(np.minimum(z, 0) / .13)), sh); e = np.where(hit, z, e); wj = np.where(hit, w, wj); idn = np.where(hit, np.modf(np.abs(np.sin(i * 127.1 + j * 311.7) * 43758.5453))[0], idn)
    return np.where(e < 0, .5, e), wj, sh, idn


@lru_cache(4)
def head(pal):
    """Верх головы и нижняя челюсть: цвет, прозрачность, наклон поверхности, блеск."""
    P = PAL[pal]; a, b = np.meshgrid(A0 + (np.arange(NW) + .5) / S, B0 + (np.arange(NH) + .5) / S); g1 = lambda v, s: gaussian_filter(v, s * S)
    def lay(G, m, C, Ht, gl, inkw=1.9, slope=1.0):
        """Кладёт на G фигуру: кант вокруг, цвет C, рельеф Ht."""
        o = np.clip((inkw - distance_transform_edt(~m) / S) * S + .5, 0, 1); f = gaussian_filter(m.astype(np.float32), .8); gy, gx = np.gradient(g1(Ht, .16), 1 / S); gx, gy = gx * slope, gy * slope; q = np.sqrt(1 + gx ** 2 + gy ** 2); V = np.zeros((NH, NW, 7), np.float32); V[..., :3] = P["ink"] * (1 - f[..., None]) + np.clip(C, 0, 1.2) * f[..., None]; V[..., 3] = 1; V[..., 4] = -gx / q * f; V[..., 5] = -gy / q * f; V[..., 6] = gl * f; al = o[..., None]; G *= 1 - al; G += V * al
    def teeth(G, L, up):
        for x, y, w, h, bend in L:
            s = 1 if up else -1; q = np.vstack([curve([(x - w, y), (x - w * .72 + bend * .35, y + s * h * .55), (x + bend, y + s * h)], 14), curve([(x + bend, y + s * h), (x + w * .72 + bend * .5, y + s * h * .55), (x + w, y)], 14)]); m = area(q); u = np.clip((b - y) * s / h, 0, 1)[..., None]; lay(G, m, c_(214, 176, 122) * (1 - np.minimum(1, u * 2.4)) + c_(255, 250, 236) * np.minimum(1, u * 2.4), dome(m, w * .8, w * .8), .55, 1.0)
    e, wj, sh, idn = scaly(a + .10 * b, b - .12 * a, 9.2, 8.2)
    def hide(top, low, fade):
        """Кожа с чешуёй: оттенок и золотой край каждой чешуйки, сходит на нет к носу и губам."""
        u = np.clip((b - top) / (low - top), 0, 1)[..., None]; C = P["back"] * np.clip(1 - u * 2.6, 0, 1) + P["skin"] * (1 - np.clip(1 - u * 2.6, 0, 1)); C = C * (1 - .55 * np.clip(u - .45, 0, 1)) + P["deep"] * .55 * np.clip(u - .45, 0, 1); k = fade[..., None]; rim = np.exp(-(e / .10) ** 2)[..., None]; C = C * (1 + (.30 * idn[..., None] - .15) * k) * (1 - .42 * sh[..., None] * k); return C * (1 - rim * k * .62) + P["gold"] * rim * k * .62, (np.exp(-(e / .16) ** 2) * -.55 + .5 * np.sqrt(np.maximum(0, 1 - wj * wj)) * .9) * fade
    # нижняя челюсть
    low = np.zeros((NH, NW, 7), np.float32); m = area(loop(LOW)); lip = curve(LOW[1:8], 90); dl = off(lip); teeth(low, [(82, 14, 5.0, 20, 1.8), (69, 14.5, 4.0, 11.5, .8), (57, 14, 4.0, 13, .5), (45, 14.4, 3.8, 11.5, .3), (33.5, 14.6, 3.5, 9.5, 0), (23, 14, 3.1, 7, -.2)], False); fade = np.clip((58 - a) / 26, 0, 1) * np.clip((dl - 5) / 4, 0, 1) * np.clip((31 - b) / 4, 0, 1)
    C, H1 = hide(8, 36, fade); bel = np.clip((b - 25.5 + .06 * a) / 3, 0, 1); rb = np.exp(-(((a / 9.5) % 1 - .5) / .09) ** 2); C = C * (1 - bel[..., None]) + (P["belly"] * (1 - .55 * rb[..., None])) * bel[..., None]; g = np.clip((5.2 - dl) / 1.2, 0, 1); C = C * (1 - g[..., None]) + P["gold"] * g[..., None]; lay(low, m, C, dome(m, 11, 10) + H1 * (1 - bel) - rb * bel * .9 + 2.6 * np.exp(-((dl - 2.4) / 2.2) ** 2), .34 + .4 * g)
    # верх
    up = np.zeros((NH, NW, 7), np.float32); m = area(loop(UP)); edge = loop(UP, 520); lip = curve(UP[14:], 110); dl = off(lip); q = np.vstack([lip, (lip + (0, 4.5))[::-1]]); mg = area(q); lay(up, mg, np.broadcast_to(c_(196, 34, 74), (NH, NW, 3)), dome(mg, 2.5, 2.2), .5, 1.2)
    teeth(up, [(11, 10, 3.0, 7, -.4), (22, 8.4, 3.4, 9.5, -.2), (33.5, 7, 3.8, 12, 0), (45.5, 5.4, 4.1, 14, .1), (58, 5, 4.2, 15, .2), (70.5, 5, 4.0, 13, .4), (88.5, 4.4, 6.0, 27, -2.4)], True)
    fade = np.clip((60 - a) / 20, 0, 1) * np.clip((dl - 5.5) / 4, 0, 1) * np.clip((np.hypot(a - 27, (b + 17) * 1.0) - 17) / 6, 0, 1); C, H1 = hide(-40, 18, fade); brow = area(loop([(2, -25), (12, -35), (27, -39), (42, -32), (54, -20), (50, -15), (40, -24), (27, -31), (12, -28)])); nose = np.hypot((a - 88) * .85, (b + 14.5) * 1.1); u, v = a - 91.5, b + 14.0; nos = np.hypot((u * .80 + v * .60) * .62, (-u * .60 + v * .80) * 1.25); Ht = dome(m, 14, 13) + H1 + dome(brow, 4.5, 4.5) + 4.2 * np.sqrt(np.maximum(0, 1 - (nose / 12.5) ** 2)) + 5 * np.exp(-((a + 2) / 15) ** 2 - ((b - 1) / 9) ** 2)
    for x in (55, 62, 69, 76): Ht = Ht - 1.25 * np.exp(-((a - x + .30 * (b + 8)) / 1.1) ** 2) * np.clip((-b - 5) / 4, 0, 1) * np.clip((b + 24) / 4, 0, 1)                                                                                                    # складки на морде
    Ht = Ht - 4.5 * np.exp(-(nos / 4.2) ** 2) + 1.8 * np.exp(-((nos - 6.0) / 1.8) ** 2) + 2.8 * np.exp(-((dl - 2.6) / 2.4) ** 2); g = np.clip((5.6 - dl) / 1.2, 0, 1) * np.clip((a + 18) / 10, 0, 1); C = C * (1 - g[..., None]) + P["gold"] * g[..., None]; q = np.exp(-(nos / 3.4) ** 2)[..., None]; C = C * (1 - q) + P["ink"] * q; q = np.clip(1 - np.abs(nos - 6.0) / 1.6, 0, 1)[..., None] * .7; C = C * (1 - q) + P["gold"] * q
    sock = np.exp(-(np.maximum(0, np.hypot(a - 27, b + 17) - 15) / 3.0) ** 2)[..., None] * .55; C = C * (1 - sock) + P["deep"] * sock; q = gaussian_filter(brow.astype(float), 2)[..., None]; C = C * (1 - q) + (P["gold"] * .92) * q; lay(up, m, C, Ht, .34 + .35 * np.maximum(g, q[..., 0])); return up, low


# ── дракон ───────────────────────────────────────────────────────────────
class Dragon(DA.Dragon):
    """Те же аргументы, что у dragon_art.Dragon, плюс pal — расцветка, t — время, v — скорость (px/с), hot — отсвет в горле."""
    def __init__(s, *a, pal="ruby", t=0.0, v=2000.0, hot=0.0, **k): super().__init__(*a, **k); s.pal, s.t, s.v, s.hot = pal, t, v, hot; s.food = None                   # food(слой, крупность, x0, y0) — что лежит во рту: поверх языка, под зубами

    def paint(s, f, ins=None, box=None, ss=SS, alpha=1.0):
        """f — кадр (H, W, 3) 0…255; ins — слой проглоченных шаров (H, W, 4) 0…1 того же размера."""
        P = PAL[s.pal]; H, W = f.shape[:2]; x0, y0, x1, y1 = box or (max(0, int(s.c[0] - s.RI - 40)), 0, min(W, int(s.c[0] + s.RI + 130)), H); b = np.zeros(((y1 - y0) * ss, (x1 - x0) * ss, 4), np.float32); ins = np.zeros((H, W, 4), np.float32) if ins is None else ins; z, t, k = s.z, s.t, ss; ink = P["ink"]; rim = P["rim"] * .75; L = s.L; A = 1 - .62 * min(1.0, max(0.0, (abs(s.v) - 500) / 1500))
        gs = 4; g = ins[: H // gs * gs, : W // gs * gs, :3].reshape(H // gs, gs, W // gs, gs, 3).mean((1, 3)); g = np.ascontiguousarray(gaussian_filter(g, (3.2, 3.2, 0)) if ins.any() else g)
        X = np.arange(0, L + 12, 4.0); T, U = s.top(X).astype(float), np.maximum(s.low(X), 0).astype(float); wv = 1.6 * min(1.0, abs(s.v) / 1500) + .35                               # грива машет тем быстрее, чем быстрее бежит
        def rope(q, R, C, w=3.0, gloss=.25, hair=0.0, flat=0.0, ink=ink): q = (np.asarray(q, float) - (x0, y0)) * k; tube(b, q[:, 0], q[:, 1], np.asarray(R, float) * k, np.asarray(C, np.float32), ink, w * k, gloss, hair, rim, flat)
        def lock(d, h, ln, rise, r, C, ph, n=20, hair=.30, sway=1.0, w=2.6, bend=1.35):
            """Прядь: от корня (d, h) назад вдоль тела, волнуется на бегу."""
            u = np.linspace(0, 1, n); q = s.M(d + ln * u, h + rise * u ** bend + sway * ln * .11 * u * np.sin(t * 9.5 * wv - 4.2 * u + ph)); rope(q, leaf(n, r), ramp(n, *C), w, .22, hair, .15)
        m = P["mane"]; W_ = s.W; dk = [c * .55 for c in m]
        # хвост: пламя из пяти прядей
        for i, (rise, ln, r) in enumerate(((-4, 92, 10), (44, 96, 11), (8, 112, 11.5), (31, 122, 12), (18, 136, 11.5))): lock(L - 26, 3 + float(s.up_(L)), ln * W_ / 38, rise * W_ / 38, r * W_ / 38, m, i * 1.1, sway=1.5)
        # гребень вдоль спины: языки пламени, период 108 (мельче на бегу рябит)
        for d in np.arange(math.floor((L - 60) / (STEP / 3)) * (STEP / 3), 34 * z, -STEP / 3):
            j = int(round(d / (STEP / 3))) % 3; h = float(s.top(d)); e = min(1.0, h / 72) * (1.0, .58, .74)[j]; lock(d - 26 * e, h - 9 * e, 78 * e, 42 * e, 12.5 * e, m if j != 1 else (P["gdark"], P["gold"], P["belly"]), d * .021, n=14, sway=.55, bend=.9)
        skin(b, k, x0, y0, *s.c, s.RI, s.phi, s.lead, s.gone, T, U, -5.0, L, False, A, 3.0, ins, g, gs, z, ink, P["skin"], P["deep"], P["back"], P["gold"], P["gdark"], P["belly"], P["bdark"], rim)
        for x, ph in ((96 * z * .66, 0.0), (L * .56, 1.7)): s.leg(rope, lock, x, ph, P, m)
        s.face(b, rope, lock, k, x0, y0, P, m, dk, (T, U, ins, g, gs, ink, rim, A)); down(f, b, ss, x0, y0, alpha)

    def leg(s, rope, lock, x, ph, P, m):
        """Лапа: плечо, локоть, кисть и три круглых пальца, без когтей; у локтя язык гривы."""
        if s.L < 700 and ph: return
        a = .60 * math.sin(s.walk + ph); lift = 12 * max(0.0, math.cos(s.walk + ph)); h = float(s.top(x)); e = min(1.15, h / 66); M = s.M; sh, el, wr = M(x + 4, h * .60), M(x + 27 * e - 14 * math.sin(a), h * .36), M(x - 24 * math.sin(a) - 4, 13 + lift); lock(x + 26 * e, h * .36, 58 * e, 9 * e, 9 * e, m, ph + 1, n=14)
        C = ramp(12, P["skin"], P["skin"], P["back"]); q = curve([sh, el, wr], 12); rope(q, np.interp(np.linspace(0, 1, 12), [0, .5, 1], [16 * e, 11 * e, 7.5 * e]), C, 3.0, .5, 0, .1)
        for i in (2, 0, 1): r = M(x - 24 * math.sin(a) - 4 - (22 + 3 * i) * e, 5.5 + lift * .8 + 8 * i * e); rope(curve([wr, (wr + r) / 2 + (r - wr)[::-1] * (.10, -.10), r], 7), np.linspace(6.2 * e, 4.8 * e, 7), ramp(7, P["back"], P["gold"]), 2.6, .5)

    def face(s, b, rope, lock, k, x0, y0, P, m, dk, body):
        z, t, j = s.z, s.t, s.j; ink = P["ink"]; rim = P["rim"] * .75; up = lambda q: np.array([s.up(a, c) for a, c in q]); at = lambda q: np.array([s.at(a, c) for a, c in q]); o = (s.o - (x0, y0)) * k; fx, fy = s.f; wag = math.sin(t * 7.0); hr = P["horn"]; G, Lw = head(s.pal)
        def horn(q, r, C, n=22): rope(up(curve(q, n)), horn_(n, r * z), C, 2.4, .45, .10)
        dh = [c * .55 for c in hr]; far = [((13, -35), (4, -58), (-12, -78), (-36, -92)), ((3, -58), (8, -72), (4, -86)), ((-15, -80), (-12, -94), (-20, -106))]
        for q, r in zip(far, (5.0, 3.2, 2.8)): horn(q, r, ramp(22, *dh))
        sw = lambda a, q: a * math.sin(t * 6 + q); wr = horn_(34, 1.0, .25) * np.interp(np.linspace(0, 1, 34), [0, .10, 1], [.62, 1, 1]); whisk = lambda ph, C, r, w: rope(up(curve([(86, -3), (103, -13 + sw(2, ph)), (108, -36 + sw(4, ph - .8)), (88, -56 + sw(6, ph - 1.6)), (56, -58 + sw(8, ph - 2.4)), (26, -70 + sw(10, ph - 3.2)), (-2, -92 + sw(12, ph - 4))], 34)), wr * r * z, C, w, .35)
        whisk(1.4, ramp(34, P["gdark"], P["gold"] * .7), 1.9, 2.0)
        # зев, язык, нижняя челюсть
        q = np.vstack([up([(-8, 10), (20, 9), (50, 6), (84, 6)]), at([(88, 14), (50, 15), (20, 15), (-8, 14)])]); th = s.at(2, 12); q = (q - (x0, y0)) * k; gut(b, q[:, 0], q[:, 1], (th[0] - x0) * k, (th[1] - y0) * k, 78 * z * k, s.hot)
        if j > .25: w = math.sin(t * 8.5) * 2.5; rope(at(curve([(4, 15), (28, 13 - 4 * j), (50, 13 - 11 * j + w), (70, 12 - 6 * j + 1.6 * w), (80, 11 - 15 * j + 2 * w)], 22)), np.interp(np.linspace(0, 1, 22), [0, .7, 1], [6.5 * z, 5.2 * z, 1.4 * z]), ramp(22, P["tong"] * .5, P["tong"], P["tong"] * 1.05), 2.2, .7, .16)
        if s.food: s.food(b, k, x0, y0)
        if s.lift > 1 and s.L > TAU * s.RI - s.lead * 1.02: T, U, ins, g, gs, _, rm, A = body; skin(b, k, x0, y0, *s.c, s.RI, s.phi, s.lead, s.gone, T, U, s.L - 190, s.L, True, A, 3.0, ins, g, gs, z, ink, P["skin"], P["deep"], P["back"], P["gold"], P["gdark"], P["belly"], P["bdark"], rm)                      # свой хвост в пасти
        stampg(b, Lw, S, A0, B0, o[0], o[1], fx, fy, z * k, 0.0, 0.0, 0.0, rim, .36)
        zz = z; H = lambda c: (33 - c) * zz
        for i, (a, c, ln, rise, r) in enumerate(((-30, 26, 44, -2, 6.5), (-32, 20, 56, 6, 7.5), (-30, 13, 66, 12, 8.5))): lock(-a * zz, H(c), ln * zz, rise * zz, r * zz * .5, m, .7 * i)                                                               # борода у шеи
        for i, (a, c, ln, rise, r) in enumerate(((6, -37, 96, 56, 13), (-6, -35, 108, 44, 14), (-16, -30, 116, 31, 15), (-23, -24, 120, 19, 15.5), (-28, -16, 118, 9, 15.5), (-31, -8, 112, 1, 15), (-33, 1, 100, -5, 14), (-32, 8, 86, -9, 13))): lock(-a * zz, H(c), ln * zz, rise * zz, r * zz * .52, dk if i % 2 else m, .9 * i + .5, n=24)      # грива: дальний слой
        for i, (a, c, ln, rise, r) in enumerate(((2, -37, 78, 46, 11), (-9, -34, 90, 34, 12), (-18, -27, 96, 22, 12.5), (-24, -18, 94, 11, 13), (-28, -9, 88, 2, 12.5), (-29, 0, 78, -5, 12), (-27, 8, 62, -9, 11))): lock(-a * zz, H(c), ln * zz, rise * zz, r * zz * .52, m, 1.1 * i, n=24)                       # ближний слой
        stampg(b, G, S, A0, B0, o[0], o[1], fx, fy, z * k, -4.0, 14.0, .50 * j, rim, .36)
        for q, r in ((((52, -20), (43, -31), (29, -37)), 3.0), (((66, -18), (58, -29), (45, -34)), 2.6)): rope(up(curve(q, 14)), leaf(14, r * z, .4), ramp(14, P["gdark"], P["gold"], P["belly"]), 2.0, .5, .1)                # шипы на переносице
        n = 18; ear = curve([(-12, -14), (-33, -30 + 1.5 * wag), (-55, -43 + 3 * wag), (-76, -49 + 6 * wag)], n); rope(up(ear), leaf(n, 9.5 * z), ramp(n, P["skin"], P["back"], P["gold"]), 2.6, .3, 0, .3); rope(up(ear[2:-3] + (0, 1.2)), leaf(n - 5, 4.6 * z), ramp(n - 5, m[0], m[1]), 1.0, .2, .2, .5)                                                                              # ухо
        near = [((1, -33), (-12, -54), (-31, -72), (-60, -84)), ((-14, -56), (-10, -71), (-16, -85)), ((-35, -74), (-35, -88), (-45, -99))]
        for q, r in zip(near[::-1], (3.8, 4.2, 6.8)): horn(q, r, ramp(22, *hr))
        e = s.up(27, -17); f2 = np.array(s.up(28, -17)) - e; f2 /= np.hypot(*f2); R = (13.8 + 3.2 * s.big) * z; blink = max(s.lid, 0.0); eye(b, (e[0] - x0) * k, (e[1] - y0) * k, R * k, float(f2[0]), float(f2[1]), float(s.look[0]), float(s.look[1]), float(s.pup), float(blink), 3.4 * k, ink, P["skin"], P["gold"])
        lift = 5.5 * s.big + 1.5 * (1 - min(1.0, s.lid / .3))                                                                              # бровь: язык пламени, при испуге взлетает
        for q, r in ((((14, -33 - lift), (2, -42 - lift), (-14, -46 - lift + wag)), 3.6), (((24, -36 - lift), (10, -47 - lift), (-6, -54 - lift + wag)), 4.0), (((54, -17), (44, -26 - lift * .6), (30, -35 - lift), (14, -39 - lift), (-2, -38 - lift + wag)), 4.6)): c = curve(q, 18); rope(up(c), leaf(18, r * z, .45), ramp(18, P["gdark"], P["gold"], P["belly"]), 2.2, .5, .12)
        whisk(0.0, ramp(34, P["gold"], P["gold"], P["belly"]), 2.5, 2.2)
