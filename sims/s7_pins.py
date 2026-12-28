"""s2d07 №5 «Кегли»: один шар против 10, 120 и 1 275 кеглей. Откуда: Neon Clash VExo1T82HAM, «1 ball vs 1,275 pins», 1:31–1:43; рядом Physics Dial HDJOnfM6O9c, «Can a single roll split 78 pins?», 3:54.
Из примера: вид сверху, треугольник в 50 рядов, счёт упавших. Своё: три захода 10 → 120 → 1 275, настоящие размеры кегли и шара, кегли валят друг друга, упавшая красится по мигу падения — видна радужная волна.
Единица длины — шаг кеглей (12 дюймов).   python3 s7_pins.py search | sim [зёрна трёх заходов] | sheet [сек…] | ref | check | render"""
import math, sys, time
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, GREY, Fast, Rec, main, stamp, say, rings, burst, dot, ball, line, hue_rgb, io, back

SPEC = dict(tag="s7_pins", ref="Neon Clash VExo1T82HAM, 1 шар против 1 275 кеглей, 1:31–1:43")
LEN, RAD, G = 1.25, np.array([.17, .20, .115]), 32.2; SK = np.array([0.0, .36, 1.0]); WK = np.array([.34, .44, .22]); SC = float((SK * WK).sum())
ROUND = [dict(rows=4, mb=60.0, d=150.0, x=1110.0, v=17.0, z=1.0, top=15.0, wall=9.0, sec=2.85), dict(rows=15, mb=60.0, d=62.0, x=1010.0, v=15.0, z=1.40, top=7.5, wall=9.0, sec=4.35), dict(rows=50, mb=60.0, d=20.4, x=978.0, v=15.0, z=1.55, top=5.0, wall=.62, sec=12.4)]          # z — размер кегли и шара к шагу: в больших треугольниках кегли стоят теснее, иначе волна гаснет


MU, SLIP = .16, .0035


def rack(n): return np.array([(i * math.sqrt(3) / 2, j - i / 2) for i in range(n) for j in range(i + 1)], float)


@njit(cache=True)
def run(P, V, A, stand, th, om, bp, bv, rb, mb, n, h, its, hz, RAD, SK, WK, SC, out, bout, tf, mu, slip, xmax, ln, top, wall, side):
    """P[i, 3, 2] — низ, пузо, голова кегли; стоячая — один круг. Толчок дальше slip роняет её в сторону толчка, тяжесть доваливает."""
    m = len(P); every = int(round(1 / h / 60)); hits = 0; cell = max(.92, 2.05 * RAD[1], RAD[1] + rb * 0); nx, ny = int((xmax + 8) / cell) + 4, int((2 * hz + 8) / cell) + 4; head = np.full((nx, ny), -1); nxt = np.full(3 * m, -1); st = np.zeros((m, 2)); Q = P.copy(); wob = np.zeros(m)
    for s in range(n):
        t = s * h
        if s % every == 0:
            f = s // every
            for i in range(m): out[f, i, 0], out[f, i, 1], out[f, i, 2], out[f, i, 3], out[f, i, 4] = P[i, 0, 0], P[i, 0, 1], P[i, 2, 0], P[i, 2, 1], th[i] if not stand[i] else -wob[i]
            bout[f, 0], bout[f, 1] = bp[0], bp[1]
        bq0, bq1 = bp[0], bp[1]; bp[0] += bv[0] * h; bp[1] += bv[1] * h
        for i in range(m):
            wob[i] *= 1 - 6 * h
            for k in range(3): Q[i, k, 0] = P[i, k, 0]; Q[i, k, 1] = P[i, k, 1]
            if stand[i]: continue
            if th[i] < 1.5707: om[i] += 48.3 / ln * math.sin(th[i]) * h; th[i] = min(1.5708, th[i] + om[i] * h)
            grip = mu * G * h * (1.0 if th[i] > 1.2 else .35)
            for k in range(3):
                v = math.hypot(V[i, k, 0], V[i, k, 1])
                if v > 1e-9: q = max(0.0, v - grip) / v; V[i, k, 0] *= q; V[i, k, 1] *= q
                P[i, k, 0] += V[i, k, 0] * h; P[i, k, 1] += V[i, k, 1] * h
                if P[i, k, 0] > wall - RAD[k]: P[i, k, 0] = wall - RAD[k]; V[i, k, 0] *= -.4                 # подушка в конце дорожки
                if abs(P[i, k, 1]) > side - RAD[k]: P[i, k, 1] = math.copysign(side - RAD[k], P[i, k, 1]); V[i, k, 1] *= -.55                 # боковые щиты
        for it in range(its):
            if it == 0:
                head[:] = -1
                for i in range(m):
                    for k in range(3 if not stand[i] else 1):
                        gx, gy = min(nx - 1, max(0, int((P[i, k, 0] + 4) / cell))), min(ny - 1, max(0, int((P[i, k, 1] + hz + 4) / cell))); j = 3 * i + k; nxt[j] = head[gx, gy]; head[gx, gy] = j
            for i in range(m):
                si = stand[i]
                for k in range(3 if not si else 1):
                    x, y = P[i, k, 0], P[i, k, 1]; r = RAD[1] if si else RAD[k]; wi = 1.0 if si else 1 / (3 * WK[k]); gx, gy = min(nx - 1, max(0, int((x + 4) / cell))), min(ny - 1, max(0, int((y + hz + 4) / cell)))
                    dx, dy = x - bp[0], y - bp[1]; d = math.hypot(dx, dy); e = r + rb - d
                    if e > 0 and d > 1e-9: wt = 1 / mb; q = e / (wi + wt) / d; P[i, k, 0] += dx * q * wi; P[i, k, 1] += dy * q * wi; bp[0] -= dx * q * wt; bp[1] -= dy * q * wt; x, y = P[i, k, 0], P[i, k, 1]
                    for ax in range(max(0, gx - 1), min(nx, gx + 2)):
                        for ay in range(max(0, gy - 1), min(ny, gy + 2)):
                            j = head[ax, ay]
                            while j >= 0:
                                o, l = j // 3, j % 3
                                if o > i:
                                    so = stand[o]; dx, dy = P[o, l, 0] - x, P[o, l, 1] - y; e = r + (RAD[1] if so else RAD[l]); d2 = dx * dx + dy * dy
                                    if d2 < e * e and d2 > 1e-12 and not (si and so): d = math.sqrt(d2); wo = 1.0 if so else 1 / (3 * WK[l]); q = (e - d) / (wi + wo) / d; P[i, k, 0] -= dx * q * wi; P[i, k, 1] -= dy * q * wi; P[o, l, 0] += dx * q * wo; P[o, l, 1] += dy * q * wo; x, y = P[i, k, 0], P[i, k, 1]
                                j = nxt[j]
            for i in range(m):
                if stand[i]: continue
                L = max(.03, ln * math.sin(th[i])); cx = cy = ux = uy = 0.0
                for k in range(3): cx += P[i, k, 0] * WK[k]; cy += P[i, k, 1] * WK[k]
                for k in range(3): ux += (P[i, k, 0] - cx) * (SK[k] - SC) * WK[k]; uy += (P[i, k, 1] - cy) * (SK[k] - SC) * WK[k]
                d = math.hypot(ux, uy)
                if d < 1e-12: ux, uy = st[i, 0], st[i, 1]
                else: ux /= d; uy /= d
                st[i, 0], st[i, 1] = ux, uy
                for k in range(3): P[i, k, 0] = cx + ux * (SK[k] - SC) * L; P[i, k, 1] = cy + uy * (SK[k] - SC) * L
        bv[0] = (bp[0] - bq0) / h; bv[1] = (bp[1] - bq1) / h
        for i in range(m):
            if stand[i]:
                dx, dy = P[i, 0, 0] - A[i, 0], P[i, 0, 1] - A[i, 1]; d = math.hypot(dx, dy)
                if d > slip:
                    v = min(top, d / h); ux, uy = dx / d, dy / d; stand[i] = False; tf[i] = t; th[i] = .10; om[i] = min(7.0, .8 + .45 * v); st[i, 0], st[i, 1] = ux, uy
                    for k in range(3): P[i, k, 0] = P[i, 0, 0] if k else P[i, 0, 0]; P[i, k, 1] = P[i, 0, 1]; V[i, k, 0] = ux * v * (.25 + .5 * SK[k]); V[i, k, 1] = uy * v * (.25 + .5 * SK[k])
                    x0, y0 = P[i, 0, 0], P[i, 0, 1]
                    for k in range(3): P[i, k, 0] = x0 + ux * (SK[k] - SC) * .1 * ln; P[i, k, 1] = y0 + uy * (SK[k] - SC) * .1 * ln
                else:
                    if d > .15 * slip: wob[i] = max(wob[i], d / slip)
                    for k in range(3): P[i, k, 0] = A[i, 0]; P[i, k, 1] = A[i, 1]
            else:
                for k in range(3): V[i, k, 0] = (P[i, k, 0] - Q[i, k, 0]) / h; V[i, k, 1] = (P[i, k, 1] - Q[i, k, 1]) / h; v = math.hypot(V[i, k, 0], V[i, k, 1]); q = min(1.0, top / max(v, 1e-9)); V[i, k, 0] *= q; V[i, k, 1] *= q
    return int((~stand).sum())


def side(r): q = ROUND[r]; return max(1.73, (q["rows"] - 1) / 2 + (.42 if r else 0) + (26 if r else 34) / q["d"]) + 24 / q["d"]            # щиты сразу за желобами


def play(r, seed, sec=None):
    q = ROUND[r]; rg = np.random.default_rng(int(seed)); A = rack(q["rows"]); m = len(A); A = A + rg.normal(0, .008, A.shape); P = np.repeat(A[:, None], 3, 1); hz_ = 480 if r < 2 else 360; n = int((sec or q["sec"]) * hz_); every = hz_ // 60; out = np.zeros((n // every + 1, m, 5), np.float32); bo = np.zeros((n // every + 1, 2), np.float32); tf = np.full(m, np.inf); go = .42 if r == 0 else .30; z = q["z"]; rb = .354 * z; bp = np.array([-rb - .2 * z - q["v"] * go, rg.uniform(-.30, .30)]); bv = np.array([q["v"], -bp[1] / go * rg.uniform(.1, 1.3)])
    k = run(P, np.zeros((m, 3, 2)), A, np.ones(m, np.bool_), np.zeros(m), np.zeros(m), bp, bv, rb, q["mb"], n, 1 / hz_, 4 if r < 2 else 3, q["rows"] / 2, RAD * z, SK, WK, SC, out, bo, tf, MU, SLIP, q["rows"] * .87, LEN * z, q["top"], (q["rows"] - 1) * .8660254 + q["wall"], side(r)); return k, out, bo, tf


def search(r=2, a=0, b=8):
    for sd in range(int(a), int(b)): t0 = time.time(); k, o, bo, tf = play(int(r), sd); q = np.sort(tf[np.isfinite(tf)]); print("заход", r, "зерно", sd, "упало", k, "из", len(tf), "последние на", q[-4:].round(2), "половина к", round(float(q[len(q) // 2]), 2), round(time.time() - t0, 1), "с", flush=True)


CUT = [dict(seed=9, a=.255, tail=.46, sp=.60), dict(seed=46, a=.10, tail=.42, sp=.64), dict(seed=47, a=0.0, tail=.29, sp=.46)]             # какой заход, с какой секунды, сколько после последней кегли, во сколько раз медленнее
AT = [(1290.0, 700.0), (1290.0, 912.0), (1296.0, 966.0)]; TILT = 14; PS = np.array([0, .02, .05, .15, .30, .40, .483, .575, .667, .72, .80, .90, .95, .98, 1.0]); PR = np.array([.80, 1.0, 1.1, 1.95, 2.39, 2.28, 1.78, 1.24, .92, .95, 1.13, 1.27, 1.13, .80, .15]) / 12


def sim(z0=None, z1=None, z2=None):
    rec = Rec(); keep = {}; ev = []; ends = []; T = 0
    for r, (c, zz) in enumerate(zip(CUT, (z0, z1, z2))):
        k, out, bo, tf = play(r, c["seed"] if zz is None else zz); m = len(tf); last = float(tf[np.isfinite(tf)].max()); n = int((last + c["tail"] - c["a"]) / c["sp"] * FPS)
        for j in range(n): u = c["a"] + j / FPS * c["sp"]; rec.shot(cnt=int((tf <= u).sum()), r=r, u=u)
        g = int((last + c["tail"]) * 60) + 3; keep[f"o{r}"] = out[:g]; keep[f"b{r}"] = bo[:g]; keep[f"tf{r}"] = tf; x = AT[r][0] + out[0, :, 1] * ROUND[r]["d"]; ev += [(T / FPS + (q - c["a"]) / c["sp"], r, xx) for q, xx in zip(tf, x) if np.isfinite(q)]; ends.append((T / FPS, T / FPS + (last - c["a"]) / c["sp"], (T + n) / FPS)); T += n; print("заход", r, "упало", k, "из", m, "последняя на", round(ends[-1][1], 2), "заход", np.round(ends[-1], 2))
    ev.sort(); rec.save(5, ev=np.array(ev), ends=np.array(ends), **keep)


def sprite(u, th, ow, k):
    """Кегля как тело вращения под наклоном th: u — точек на шаг кеглей. Возвращает яркость, полосы, блик, покрытие тела и обводки."""
    sn, cs = math.sin(th), max(0.0, math.cos(th)); L = LEN * u * k; q = .205 * u * k; o = ow * k; hw, hh = int(LEN * u / 2 + .205 * u + ow + 2), int(.205 * u + ow + 2); Yy, X = np.mgrid[0:2 * hh * k, 0:2 * hw * k].astype(np.float32) + .5; X -= hw * k; Yy -= hh * k; N = max(48, int(L * sn * 1.2)); step = L * sn / N; S_, Q_, R_ = (np.zeros(X.shape, np.float32) for _ in range(3)); M, O = np.zeros(X.shape, bool), np.zeros(X.shape, bool)
    for s in np.linspace(0, 1, N + 1):
        r = float(np.interp(s, PS, PR)) * u * k; a0 = (s - .5) * L * sn; ra = max(r * cs, step * .8 + .6); i0, i1 = max(0, int(a0 + hw * k - ra - o - 2)), int(a0 + hw * k + ra + o + 3); x, y = X[:, i0:i1] - a0, Yy[:, i0:i1]; O[:, i0:i1] |= (x / (ra + o)) ** 2 + (y / (r + o)) ** 2 <= 1; d = (x / ra) ** 2 + (y / r) ** 2; m = d <= 1; M[:, i0:i1] |= m; S_[:, i0:i1][m] = s; Q_[:, i0:i1][m] = (y / r)[m]; R_[:, i0:i1][m] = np.sqrt(d[m])
    b = 1 - .46 * np.maximum(np.abs(Q_ + .12) ** 2.4 * sn, R_ ** 3 * cs * .8); st = ((S_ > .485) & (S_ < .545)) | ((S_ > .60) & (S_ < .65)); hl = np.exp(-((Q_ + .36) / .15) ** 2) * sn * .55 * ((S_ > .06) & (S_ < .97)) + (cs > .5) * np.exp(-((X + .03 * u * k + 0 * L) ** 2 + (Yy + .05 * u * k) ** 2) / (.035 * u * k) ** 2) * .6
    f = lambda v: v.reshape(2 * hh, k, 2 * hw, k).mean((1, 3)).astype(np.float32); return f(b * M * ~st), f(b * M * st), f(hl * M), f(M.astype(np.float32)), f(O.astype(np.float32))


def atlas(u, ow, k, body, stripe):
    """Все наклоны × все цвета → RGBA premultiplied; номер = наклон + TILT · цвет."""
    P = [sprite(u, th, ow, k) for th in np.linspace(0, math.pi / 2, TILT)]; o = np.zeros((TILT * len(body), *P[0][0].shape, 4), np.float32)
    for c, (cb, cs) in enumerate(zip(body, stripe)):
        for q, (b, st, hl, m, e) in enumerate(P):
            rgb = b[..., None] * np.array(cb, np.float32) / 255 + st[..., None] * np.array(cs, np.float32) / 255; rgb += (1 - rgb) * hl[..., None] * m[..., None]; edge = np.clip(e - m, 0, 1)[..., None] * np.array((9, 8, 12), np.float32) / 255; o[q + TILT * c] = np.dstack([rgb + edge, np.maximum(m, e)])
    return o


@njit(cache=True)
def crowd(dst, A, J, X, Y, T, G_):
    """Много кеглей разом: картинка J из набора A, место, поворот, вспышка G_."""
    h, w = A.shape[1:3]; e = math.hypot(w, h) / 2
    for n in range(len(J)):
        c, s = math.cos(T[n]), math.sin(T[n]); S = A[J[n]]; g = G_[n]
        for y in range(max(0, int(Y[n] - e - 1)), min(dst.shape[0], int(Y[n] + e + 2))):
            for x in range(max(0, int(X[n] - e - 1)), min(dst.shape[1], int(X[n] + e + 2))):
                dx, dy = x + .5 - X[n], y + .5 - Y[n]; u, v = dx * c + dy * s + w / 2 - .5, -dx * s + dy * c + h / 2 - .5; i, j = int(math.floor(u)), int(math.floor(v))
                if i < 0 or j < 0 or i >= w - 1 or j >= h - 1: continue
                fu, fv = u - i, v - j; k0, k1, k2, k3 = (1 - fu) * (1 - fv), fu * (1 - fv), (1 - fu) * fv, fu * fv; q = S[j, i, 3] * k0 + S[j, i + 1, 3] * k1 + S[j + 1, i, 3] * k2 + S[j + 1, i + 1, 3] * k3
                if q <= .004: continue
                for z in range(3): p = S[j, i, z] * k0 + S[j, i + 1, z] * k1 + S[j + 1, i, z] * k2 + S[j + 1, i + 1, z] * k3; p += (q - p) * g; dst[y, x, z] = dst[y, x, z] * (1 - q) + 255 * p


def lane(r):
    """Тёмная дорожка: доски, желоба, точки под кеглями, подушка в конце."""
    q = ROUND[r]; d = q["d"]; cx, y0 = AT[r]; hw = max(1.73 * d, (q["rows"] - 1) / 2 * d + (.42 * d if r else 0) + (26 if r else 34)); rg = np.random.default_rng(4 + r); g = np.zeros((H, W, 3), np.float32); n = 39 if r else 27; x0, x1 = cx - hw, min(W + 0.0, cx + hw); e = np.linspace(x0, cx + hw, n + 1); x = np.arange(W) + .5; k = np.clip(np.searchsorted(e, x) - 1, 0, n - 1); base = np.array([30, 20, 13]) * rg.uniform(.62, 1.12, n)[:, None]; on = (x > x0) & (x < x1); y = np.arange(H)[:, None]
    grain = np.sin(y * .012 + rg.uniform(0, 6.28, n)[k][None] + 2.2 * np.sin(y * .0047 + k[None] * 1.7)) * .07 + 1; g[:, on] = (base[k][None] * grain[..., None])[:, on]; seam = np.clip(1.2 - np.abs(x - e[np.clip(np.searchsorted(e, x), 0, n)]), 0, 1); g *= (1 - .55 * seam)[None, :, None]
    for a, b in ((x0 - 22, x0), (cx + hw, cx + hw + 22)): m = (x > a) & (x < b); u = np.abs((x[m] - (a + b) / 2) / 11); g[:, m] = (np.array([22, 23, 28]) * (.35 + .65 * u ** 2)[:, None])[None]
    line(g, [(x0, -9), (x0, H + 9)], 3, (96, 70, 44)); line(g, [(cx + hw, -9), (cx + hw, H + 9)], 3, (96, 70, 44)); [dot(g, cx + b * d, y0 - a * d, max(1.4, .075 * d * q["z"]), (62, 44, 28)) for a, b in rack(q["rows"])]
    top = y0 - ((q["rows"] - 1) * .8660254 + q["wall"]) * d
    if top > -20: box(g, cx, top - 30, hw, 30, 8, (120, 30, 34), (74, 16, 22)); line(g, [(x0 + 6, top - 4), (cx + hw - 6, top - 4)], 5, (190, 62, 60)); [line(g, [(a, top - 56), (a, top - 7)], 2, (58, 12, 16)) for a in np.linspace(x0, cx + hw, 15)[1:-1]]
    return g


class Scene(Fast):
    NO = 5; ROWS = [[("1 BALL.", WHITE)], [("10, 120, THEN", WHITE)], [("1,275 PINS.", WHITE)], [("STRIKE?", RED)]]; LABEL = "PINS DOWN"; SIZE = 88; EVERY = 3

    def setup(s):
        s.bg = [lane(r) for r in range(3)]; s.A = []; s.hue = []; s.E = s.z["ends"]; s.r, s.u = s.z["r"].astype(int), s.z["u"]; s.last(float(s.E[2, 1]) + .02, "ALL DOWN!")
        for r, nh in enumerate((10, 30, 44)):
            tf = s.z[f"tf{r}"]; o = np.argsort(np.argsort(tf)); a, b = tf.min(), tf.max(); v = o / max(1, len(tf) - 1) if r == 0 else np.clip((tf - a) / (b - a), 0, 1); c = np.minimum(nh - 1, (v * nh).astype(int)); H_ = hue_rgb(.02 + .80 * (np.arange(nh) + .5) / nh); s.hue.append(c + 1); s.A.append(atlas(ROUND[r]["d"] * ROUND[r]["z"], 3.0 if r == 0 else 2.2 if r == 1 else 1.3, 3 if r == 0 else 4, [(247, 245, 240), *H_], [(222, 36, 46)] + [(255, 255, 255)] * nh))

    def draw(s, f, i, t):
        r, u = s.r[i], float(s.u[i]); q = ROUND[r]; d = q["d"]; cx, y0 = AT[r]; O, Bp, tf = s.z[f"o{r}"], s.z[f"b{r}"], s.z[f"tf{r}"]; g = u * 60; j = min(len(O) - 2, int(g)); w = min(1.0, g - j); a, b = O[j], O[j + 1]; both = (tf <= j / 60) == (tf <= (j + 1) / 60); o = np.where(both[:, None], a * (1 - w) + b * w, np.where((tf <= u)[:, None], b, a)); f[:] = s.bg[r]; t0, t1, _ = s.E[r]
        sx = lambda y: cx + y * d
        sy = lambda x: y0 - x * d
        down = tf <= u; th = np.where(down, np.clip(o[:, 4], 0, 1.5708), 0.0); X, Y = sx((o[:, 1] + o[:, 3]) / 2), sy((o[:, 0] + o[:, 2]) / 2); rot = np.arctan2(-(o[:, 2] - o[:, 0]), o[:, 3] - o[:, 1]); wob = np.where(down, 0.0, np.clip(-o[:, 4], 0, 1)); k = np.round(th / (math.pi / 2) * (TILT - 1)).astype(np.int64); m = np.arange(len(tf)); sh = wob > .06; k = np.where(sh & ~down, 1, k); rot = np.where(sh & ~down, u * 46 + m, np.where(down, rot, -1.5708)); col = np.where(down, s.hue[r], 0); fl = np.where(down, np.exp(-np.clip(u - np.where(np.isfinite(tf), tf, 9), 0, 9) / (.07 if r < 2 else .10)) * .75, 0.0); J = k + TILT * col
        low = np.flatnonzero(down & (th > 1.45)); mid = np.flatnonzero(down & (th <= 1.45)); up = np.flatnonzero(~down); low = low[np.argsort(tf[low])]; mid = mid[np.argsort(-th[mid])]; A = s.A[r]; put = lambda z: crowd(f, A, J[z], X[z], Y[z], rot[z], fl[z])
        put(low); path = [(float(sx(p[1])), float(sy(p[0]))) for p in Bp[max(0, j - 6):j + 1]]; bx, by = Bp[j] * (1 - w) + Bp[j + 1] * w; bx, by = float(sx(by)), float(sy(bx)); br = .354 * q["z"] * d; streak(f, path + [(bx, by)], br, (70, 150, 255), .5); s.bowl(f, bx, by, br, float(np.hypot(*np.diff(Bp[:j + 1], axis=0).T).sum() + math.hypot(*(Bp[j + 1] - Bp[j])) * w) / (.354 * q["z"])); put(mid); put(up)
        first = t0 + (float(tf.min()) - CUT[r]["a"]) / CUT[r]["sp"]; e = float(tf.argmin()); rings(f, float(sx(O[0, int(e), 1])), float(sy(O[0, int(e), 0])), t - first, 3.2 * br, WHITE, .34, 7)
        v = t - t0; n = f"{len(tf):,} PINS"; say(f, n, 1892, 1052, int((62 if r < 2 else 70) * (1 + .35 * max(0.0, 1 - v / .22))), WHITE, 1.0, "rb", 2, 5)
        v = t - t1 - .05
        if v > 0: z = float(back(v / .2, 2.4)); say(f, "STRIKE!", cx, y0 - (q["rows"] - 1) * .433 * d + (18 if r == 0 else 0), max(8, int((168 if r < 2 else 196) * z)), WHITE, 1.0, "mm", 1, 9)

    def bowl(s, f, x, y, r, a):
        """Шар для боулинга катится вверх по дорожке: три дырки уходят вперёд и появляются снизу."""
        splat(f, np.array([x]), np.array([y]), np.array([r]), np.array([[36, 112, 255]], np.float32))
        for lx, fw in ((-.20, .16), (.20, .16), (0.0, -.30)):
            g = a + fw; z = math.cos(g) * math.sqrt(1 - lx * lx)
            if z > .12: dot(f, x + lx * r, y - math.sin(g) * r * .96, max(1.0, .115 * r * (.45 + .55 * z)), (8, 14, 40), min(1.0, z * 2.2))


PAIRS = [(91, .5), (93, 3.6), (95, 9.0), (98, 13.0), (102, 17.4)]
if __name__ == "__main__": search(*sys.argv[2:5]) if sys.argv[1] == "search" else main(SPEC, sim, Scene, PAIRS, __file__)
