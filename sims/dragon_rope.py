"""Длинный дракон, вид сверху (сцена №14 ролика «Дракон»): чешуя внахлёст с золотым кантом, гребень языками пламени, лапы, голова с гривой, рогами и усами.
Манера и свет — те же, что у большого дракона (dragon_hd): блик и тень считаются в каждой точке, поэтому на изгибах тело переливается.
Rope().paint(кадр, узлы, радиусы, цвета, …)."""
import math
from functools import lru_cache
import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter
import dragon_hd as HD
from dragon_hd import PAL, c01, c_, curve, hsh, horn_, leaf, lit, loop, put, ramp, scaly, stampg, tube

SS = 2; X0, Y0, X1, Y1 = 735, 0, 1735, 1080


@njit(cache=True, fastmath=True)
def reach(best, seg, X, Y, R, pad):
    """Для каждой точки слоя — ближайшее звено и насколько глубоко она под кожей."""
    H, W = best.shape
    for i in range(len(X) - 1):
        ax, ay = X[i], Y[i]; dx, dy = X[i + 1] - ax, Y[i + 1] - ay; L2 = dx * dx + dy * dy + 1e-9; rr = max(R[i], R[i + 1]) + pad; q2 = rr * rr
        for y in range(max(0, int(min(ay, ay + dy) - rr)), min(H, int(max(ay, ay + dy) + rr) + 2)):
            for x in range(max(0, int(min(ax, ax + dx) - rr)), min(W, int(max(ax, ax + dx) + rr) + 2)):
                px, py = x + .5 - ax, y + .5 - ay; t = c01((px * dx + py * dy) / L2); ex, ey = px - t * dx, py - t * dy; e2 = ex * ex + ey * ey
                if e2 > q2: continue
                v = R[i] + (R[i + 1] - R[i]) * t - math.sqrt(e2)
                if v > best[y, x]: best[y, x] = v; seg[y, x] = i


@njit(cache=True, fastmath=True)
def hide(b, best, seg, X, Y, TX, TY, U, R, C, D_, ink, gold, crest, w, PL, NR, CP, part):
    """Кожа: ряды чешуи остриём к хвосту, по хребту — языки пламени. C — цвет узла, D_ — его тень, crest — три краски гребня."""
    H, W = best.shape; hp = math.pi / 2
    for y in range(H):
        for x in range(W):
            v = best[y, x]; a = c01(v + w + .5)
            if a <= 0: continue
            i = seg[y, x]; ax, ay = X[i], Y[i]; dx, dy = X[i + 1] - ax, Y[i + 1] - ay; px, py = x + .5 - ax, y + .5 - ay; t = (px * dx + py * dy) / (dx * dx + dy * dy + 1e-9)
            if part and ((i == 0 and t < 0) or (i == len(X) - 2 and t > 1)): continue      # кусок тела поверх лап: без торцов
            t = c01(t); ex, ey = px - t * dx, py - t * dy; r = R[i] + (R[i + 1] - R[i]) * t
            tx, ty = TX[i] + (TX[i + 1] - TX[i]) * t, TY[i] + (TY[i + 1] - TY[i]) * t; q = 1 / (math.sqrt(tx * tx + ty * ty) + 1e-9); tx *= q; ty *= q; mx, my = -ty, tx; c = (ex * mx + ey * my) / r; c = -1.0 if c < -1 else 1.0 if c > 1 else c; k = c01(v + .5); red = grn = blu = 0.0
            if k > 0:
                ac = abs(c); u = U[i] + (U[i + 1] - U[i]) * t; cr = [C[i, j] + (C[i + 1, j] - C[i, j]) * t for j in range(3)]; dp = [D_[i, j] + (D_[i + 1, j] - D_[i, j]) * t for j in range(3)]; xx = u / CP; n = math.floor(xx); f = xx - n; hit = False
                for g in (f + 1.0, f):                                          # язык, что ближе к голове, лежит сверху
                    if g < 1.52:
                        z = g / 1.52; wv = .40 * math.sin(math.pi * z ** .52) ** .85 * (1.12 - .30 * z); e = (wv - ac) * r
                        if e > -1.2: hit = True; break
                if hit:
                    s = c / max(wv, .05); s = -1.0 if s < -1 else 1.0 if s > 1 else s; nx, ny = mx * s * .80, my * s * .80; D, sp, ri = lit(nx, ny, math.sqrt(max(.05, 1 - nx * nx - ny * ny)), 16.0); l = (.46 + .80 * D) * (1 - .14 * (.5 - .5 * math.cos(s * 9.0))); m = c01(e + .5); j0, j1, q = (0, 1, z * 2) if z < .5 else (1, 2, z * 2 - 1); q = c01(q)
                    red, grn, blu = [(crest[j0, j] + (crest[j1, j] - crest[j0, j]) * q) * l * m + dp[j] * .35 * (1 - m) + sp * .40 * m for j in range(3)]
                else:
                    yy = (math.asin(ac) / hp) * NR; xx = u / PL; i0 = int(math.floor(xx)); e = -1.0; sh = 0.0; wj = 0.0; hi = hj = 0
                    for ii in range(i0 - 1, i0 + 1):
                        of = .5 * (ii & 1); jj = math.floor(yy - of + .5); wq = (yy - of - jj) / .60; z = .28 + math.sqrt(max(0.0, 1 - wq * wq)) - (xx - ii)
                        if z > 0: e = z; wj = wq; hi = ii; hj = int(jj); break
                        sh = max(sh, math.exp(z / .13))
                    if e < 0: e = .5
                    z = math.exp(-(e / .12) ** 2); tn = 1 + .30 * hsh(hi, hj + (7 if c < 0 else 0)) - .15; sg = -1.0 if c < 0 else 1.0; nd = -.22 + .85 * z; nu = min(.97, c + wj * .22 * sg); nx, ny = mx * nu + tx * nd, my * nu + ty * nd; q2 = nx * nx + ny * ny
                    if q2 > .97: s = math.sqrt(.97 / q2); nx *= s; ny *= s; q2 = .97
                    D, sp, ri = lit(nx, ny, math.sqrt(1 - q2), 18.0); l = (.36 + .92 * D) * tn * (1 - .42 * sh) * (1 - .40 * ac ** 6); q = 1 - ac; s = z * .62; red, grn, blu = [((dp[j] + (cr[j] - dp[j]) * (.52 + .48 * c01(q * 2.4))) * (1 - s) + gold[j] * s) * l + sp * .46 for j in range(3)]
                red += ri * .30; grn += ri * .55; blu += ri * .70
            put(b, y, x, ink[0] + (min(1.25, red) - ink[0]) * k, ink[1] + (min(1.25, grn) - ink[1]) * k, ink[2] + (min(1.25, blu) - ink[2]) * k, a)


# ── голова сверху ────────────────────────────────────────────────────────
S = 6.0; A0, B0, A1, B1 = -40.0, -34.0, 62.0, 34.0; NW, NH = int((A1 - A0) * S), int((B1 - B0) * S)
_h = [(-22, -8), (-13, -16.5), (0, -20.5), (10, -19.5), (18, -14.5), (27, -10.8), (36, -11.6), (44, -9.6), (49, -4)]; SKULL = _h + [(a, -b) for a, b in _h[::-1]]
def area(q): im = Image.new("L", (NW, NH), 0); ImageDraw.Draw(im).polygon([((a - A0) * S, (b - B0) * S) for a, b in q], fill=255); return np.asarray(im) > 127
def dome(m, rnd, h): x = np.clip(distance_transform_edt(m) / S / rnd, 0, 1); return h * np.sqrt(1 - (1 - x) ** 2)


@lru_cache(4)
def skull(pal):
    """Череп сверху: чешуя, золотой гребень по носу, надбровья, ноздри, золотая губа."""
    P = PAL[pal]; a, b = np.meshgrid(A0 + (np.arange(NW) + .5) / S, B0 + (np.arange(NH) + .5) / S); G = np.zeros((NH, NW, 7), np.float32); g1 = lambda v, s: gaussian_filter(v, s * S)
    def lay(m, C, Ht, gl, inkw=1.6):
        o = np.clip((inkw - distance_transform_edt(~m) / S) * S + .5, 0, 1); f = gaussian_filter(m.astype(np.float32), .8); gy, gx = np.gradient(g1(Ht, .18), 1 / S); q = np.sqrt(1 + gx ** 2 + gy ** 2); V = np.zeros((NH, NW, 7), np.float32); V[..., :3] = P["ink"] * (1 - f[..., None]) + np.clip(C, 0, 1.2) * f[..., None]; V[..., 3] = 1; V[..., 4] = -gx / q * f; V[..., 5] = -gy / q * f; V[..., 6] = gl * f; al = o[..., None]; G[:] = G * (1 - al) + V * al
    m = area(loop(SKULL)); dl = distance_transform_edt(m) / S; e, wj, sh, idn = scaly(a, np.abs(b) + 1.5, 7.2, 6.2); fade = np.clip((26 - a) / 12, 0, 1) * np.clip((dl - 2.5) / 2, 0, 1); u = np.clip(np.abs(b) / 19, 0, 1)[..., None]; C = P["back"] * np.clip(1 - u * 2.2, 0, 1) + P["skin"] * (1 - np.clip(1 - u * 2.2, 0, 1)); C = C * (1 - .42 * np.clip(u - .55, 0, 1)) + P["deep"] * .42 * np.clip(u - .55, 0, 1); k = fade[..., None]; rim = np.exp(-(e / .11) ** 2)[..., None]; C = C * (1 + (.26 * idn[..., None] - .13) * k) * (1 - .36 * sh[..., None] * k); C = C * (1 - rim * k * .6) + P["gold"] * rim * k * .6
    nos = np.hypot((a - 41.5) * 1.0, (np.abs(b) - 5.6) * 1.25); g = (np.clip((2.3 - dl) / .8, 0, 1) * np.clip((a - 8) / 8, 0, 1))[..., None]; C = C * (1 - g) + P["gold"] * g; q = np.exp(-(nos / 2.2) ** 2)[..., None]; C = C * (1 - q) + P["ink"] * q
    Ht = dome(m, 11, 10) + (np.exp(-(e / .16) ** 2) * -.5 + .45 * np.sqrt(np.maximum(0, 1 - wj * wj))) * fade + 3.4 * np.exp(-((a - 41) / 6) ** 2 - ((np.abs(b) - 6) / 4.6) ** 2) - 3.4 * np.exp(-(nos / 2.6) ** 2)
    for x in (23, 28, 33): Ht = Ht - 1.1 * np.exp(-((a - x + .25 * np.abs(b)) / .9) ** 2) * np.clip((np.abs(b) - 2.6) / 2, 0, 1) * np.clip((11 - np.abs(b)) / 3, 0, 1)
    lay(m, C, Ht, .36)
    for x, r in ((-15, 3.0), (-8.5, 3.5), (-1.5, 3.8), (5.5, 3.6), (12, 3.2), (18, 2.8), (23.5, 2.4), (28.5, 2.1), (33, 1.8)): q = loop([(x + r * 1.2, 0), (x, r * .92), (x - r * 1.15, 0), (x, -r * .92)]); mm = area(q); lay(mm, np.broadcast_to(P["gold"], (NH, NW, 3)), dome(mm, r * .7, r * .8), .6, 1.0)
    return G


class Rope:
    """P — узлы от головы к хвосту (кадр), r — радиусы, col/dark — цвета узлов 0…1, pal — краски головы, t — время, go — сколько проползла (для шага лап)."""
    PL, NR, CP = 13.0, 2.6, 30.0

    def __init__(s, wall=None): s.b = None; s.wall = wall                          # wall — (x, y, радиус) круга

    def inside(s, q, gap=6.0):
        if s.wall is None: return q
        x, y, R = s.wall; d = np.asarray(q, float) - (x, y); n = np.hypot(d[..., 0], d[..., 1])[..., None] + 1e-9; lim = R - gap; return np.where(n > lim, (x, y) + d / n * (lim - 5.0 * (1 - np.exp(-(n - lim) / 14.0))), q)

    def paint(s, f, P, r, col, dark, U, pal="ruby", t=0.0, go=0.0, tail=False, blink=0.0, z=1.18):
        k = SS; H, W = (Y1 - Y0) * k, (X1 - X0) * k
        if s.b is None: s.b, s.best, s.seg = np.zeros((H, W, 4), np.float32), np.empty((H, W), np.float32), np.zeros((H, W), np.int32)
        b = s.b; b[:] = 0; s.best[:] = -1e9; Q = PAL[pal]; ink, gold, m, hr = Q["ink"], Q["gold"], Q["mane"], Q["horn"]; rim = Q["rim"] * .75; p = (np.asarray(P, float) - (X0, Y0)) * k; T = np.gradient(p, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; R = np.asarray(r, float) * k
        crest = np.stack([Q["gdark"] * 1.15, gold, c_(255, 250, 214)]).astype(np.float64)
        U, col, dark = np.asarray(U, float), np.asarray(col, float), np.asarray(dark, float); ink_, gold_ = ink.astype(float), gold.astype(float)
        def skin(i0, i1, part):
            """Кожа узлов i0…i1; part — только этот кусок, поверх уже нарисованного (спина закрывает плечи лап)."""
            q = p[i0:i1]; g = R[i0:i1].max() + 1.5 * k + 4; x0, y0 = max(0, int(q[:, 0].min() - g)), max(0, int(q[:, 1].min() - g)); x1, y1 = min(W, int(q[:, 0].max() + g) + 1), min(H, int(q[:, 1].max() + g) + 1)
            if x1 <= x0 or y1 <= y0: return
            w_ = (slice(y0, y1), slice(x0, x1)); s.best[w_] = -1e9; X, Y = q[:, 0] - x0, q[:, 1] - y0; be, se = np.ascontiguousarray(s.best[w_]), np.ascontiguousarray(s.seg[w_]); bb = np.ascontiguousarray(b[w_]); reach(be, se, X, Y, R[i0:i1], 1.5 * k + 1.5); hide(bb, be, se, X, Y, T[i0:i1, 0], T[i0:i1, 1], U[i0:i1], R[i0:i1], col[i0:i1], dark[i0:i1], ink_, gold_, crest, 1.5 * k, s.PL, s.NR, s.CP, part); b[w_] = bb
        skin(0, len(p), False)
        def rope(q, R, C, w=2.0, gloss=.25, hair=0.0, flat=0.0): q = (s.inside(np.asarray(q, float), 6.0 + .5 * float(np.max(R))) - (X0, Y0)) * k; tube(b, q[:, 0], q[:, 1], np.asarray(R, float) * k, np.asarray(C, np.float32), ink, w * k, gloss, hair, rim, flat)
        def paw(i, sd, ph):
            """Лапа сбоку: плечо под кожей, локоть назад, кисть вперёд, три круглых пальца веером, без когтей."""
            if i >= len(P): return
            q, d = P[i], -T[i]; n = np.array([-d[1], d[0]]) * sd; w = math.sin(go / 26 + ph); C = np.asarray(col[i], float); D = np.asarray(dark[i], float); el, wr = q + n * (r[i] + 11) - d * (9 - 3 * w), q + n * (r[i] + 11.5) + d * (6 + 6 * w)
            for an in (-36, 36, 0): u = math.radians(an); e = d * math.cos(u) + n * math.sin(u); rope(curve([wr - e, wr + e * 6, wr + e * 11], 6), np.linspace(3.5, 3.0, 6), ramp(6, C * .95, C * 1.05 + .06), 1.4, .35)
            rope(curve([q + n * r[i] * .55 + d * 4, el, wr], 14), np.interp(np.linspace(0, 1, 14), [0, .35, .7, 1], [9.6, 8.4, 5.6, 5.0]), ramp(14, D * .45 + C * .55, C * .95, C * 1.04), 1.6, .30)
            rope(curve([el - n * 4.6 + d * 5, el - d * 1.5 - n * .5, el * .45 + wr * .55 + n * 3.6], 10), leaf(10, 2.1, .5), ramp(10, gold * .8, gold), .9, .4)      # золотой щиток на локте
        [paw(i, sd, ph) for i, ph in ((10, 0.0), (len(U) - 34 if tail else 10 ** 9, 1.4)) for sd, ph in ((1, ph), (-1, ph + math.pi))]
        [skin(i - 4, min(i + 5, len(p)), True) for i in ((10, len(U) - 34) if tail else (10,)) if i + 2 < len(p)]
        if tail:                                                                # кончик хвоста: пламя из пяти прядей
            e, q = T[-1], P[-1]; n = np.array([-e[1], e[0]])
            for i, (a, ln, w) in enumerate(((-.62, 34, 4.4), (.62, 34, 4.4), (-.30, 42, 5.2), (.30, 42, 5.2), (0, 50, 5.6))): u = np.linspace(0, 1, 16)[:, None]; d = e * math.cos(a) + n * math.sin(a); rope(q - e * 5 + d * ln * u + n * (3.2 * np.sin(t * 7 - 4 * u + i) * u) - (n * a * 16) * u ** 2, leaf(16, w), ramp(16, *m), 1.8, .22, .2)
        # голова
        f_ = -T[1] * .6 - T[3] * .4; f_ /= np.hypot(*f_); g = np.array([-f_[1], f_[0]]); o = P[1] + f_ * 2; at = lambda q: np.array([o + (f_ * a + g * c) * z for a, c in q]); wag = lambda q, a=1.0: a * math.sin(t * 6.5 + q)
        dk = [c * .55 for c in m]
        def lock(a, c, an, ln, w, C, ph, bend=0.0, n=16): u = np.linspace(0, 1, n); an = math.radians(an); d = np.array([math.cos(an), math.sin(an)]); e = np.array([-d[1], d[0]]); q = np.array([a, c]) + d * ln * u[:, None] + e * (bend * ln * .4 * u ** 2 + ln * .09 * u * np.sin(t * 7 - 3.6 * u + ph))[:, None]; rope(at(q), leaf(n, w * z), ramp(n, *C), 1.8, .24, .22)
        for i, (a, c, an, ln, w) in enumerate(((-10, 14, 128, 27, 6.0), (-15, 10, 146, 34, 6.6), (-19, 5, 164, 40, 7.0), (-20, 0, 180, 44, 7.2))):
            for sd in ((1, -1) if c else (1,)): lock(a, c * sd, an * sd, ln, w, dk, i * 1.2 + sd, .35 * sd)
        for sd in (1, -1):
            ear = curve([(2, 17 * sd), (-7, (28 + wag(sd)) * sd), (-20, (35 + wag(sd, 2)) * sd), (-32, (35 + wag(sd, 3)) * sd)], 16); rope(at(ear), leaf(16, 6.4 * z, .42), ramp(16, Q["skin"], Q["back"], gold), 1.8, .3, 0, .25); rope(at(ear[2:-3]), leaf(11, 3.3 * z, .42), ramp(11, m[0], m[1]), .7, .2, .2, .5)
        for i, (a, c, an, ln, w) in enumerate(((-6, 15, 122, 20, 5.0), (-13, 11, 140, 27, 5.8), (-17, 6, 158, 32, 6.2), (-19, 0, 180, 35, 6.6))):
            for sd in ((1, -1) if c else (1,)): lock(a, c * sd, an * sd, ln, w, m, i * 1.1 + .6 + sd, .40 * sd)
        for sd in (1, -1): rope(at(curve([(38, 9 * sd), (49, (17 + wag(1, 1.5)) * sd), (45, (31 + wag(.2, 3)) * sd), (27, (40 + wag(-.8, 4)) * sd), (6, (44 + wag(-1.8, 6)) * sd)], 26)), horn_(26, 1.9 * z, .35), ramp(26, gold, gold, Q["belly"]), 1.3, .3)      # усы — под мордой: у стенки прижимаются к ней, а не ложатся на глаза
        q = (o - (X0, Y0)) * k; stampg(b, skull(pal), S, A0, B0, float(q[0]), float(q[1]), float(f_[0]), float(f_[1]), z * k, 0.0, 0.0, 0.0, rim, .40)
        for sd in (1, -1):
            e = (o + (f_ * 9 + g * 13.2 * sd) * z - (X0, Y0)) * k; d = f_ * .55 + g * .84 * sd; HD.eye(b, float(e[0]), float(e[1]), 6.3 * z * k, float(d[0]), float(d[1]), .55, 0.0, .8, float(blink), 1.7 * k, ink, Q["skin"], gold)
            rope(at(curve([(20, 9.5 * sd), (11, 8.4 * sd), (2, 9.6 * sd), (-8, 14.5 * sd)], 14)), leaf(14, 2.9 * z, .45), ramp(14, Q["gdark"], gold, Q["belly"]), 1.3, .5, .1)      # надбровье
            rope(at(curve([(-7, 9.5 * sd), (-22, 14 * sd), (-39, 14.5 * sd), (-56, 8 * sd)], 20)), horn_(20, 4.5 * z, .8), ramp(20, *hr), 1.8, .5); rope(at(curve([(-22, 14 * sd), (-31, 21.5 * sd), (-42, 25 * sd)], 12)), horn_(12, 2.7 * z, .6), ramp(12, *hr), 1.6, .4)      # рога с отростком
        HD.down(f, b, k, X0, Y0, 1.0)
