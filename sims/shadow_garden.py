"""«Сад тени» (2.5D): на закатной воде растут лотосы, которые раскрываются ТОЛЬКО в тени. Низкое солнце светит нам навстречу,
поэтому тень прыгающего стеклянного шара улетает к зрителю тем дальше, чем выше он подпрыгнул, — и раскрывает всё, чего коснулась.
Шары делятся (1→64), солнце садится, тени растут… а ночь — это просто самая большая тень: поле раскрывается целиком и складывается в сердце.
Мир: X вправо, Z вглубь, Y вверх; камера низко над водой: s = F/(Z−cz) px на единицу, y = YH + s·(h−Y).
Всё считается заранее (plan), кадр — чистая функция номера. Запуск: python3 shadow_garden.py info | stills t1,t2 <папка> | audio <wav> | render <mp4>"""
import heapq, math, sys
import cv2, numba as nb, numpy as np
from functools import lru_cache
import sea_sunset as SS
from sea_sunset import dots, fig
from stage import *

YH, F = 430, 650.0
TW, WAVE, TEND = 17.6, 2.8, 27.6                            # когда солнце садится, сколько идёт волна ночи, длина
GOLD = (255., 176., 150.); SUNY = [246, 262, 282, 304, 332, 368, 426, 720]
#        имя,       X,    Z,   рост, когда приходит, откуда (сдвиг X), сколько идёт
CAST = [("samurai", -.66, 5.3, 1.42, 0.0, 0.0, 1.0), ("umbrella", 2.75, 5.8, 1.66, 3.6, 6.4, 2.3), ("boy", -3.15, 6.0, 1.10, 6.4, -6.0, 2.2), ("lantern", 4.75, 5.6, 1.20, 9.0, 3.6, 1.8), ("maple", -5.0, 5.7, 1.66, 11.4, -3.2, 1.7), ("elders", 1.05, 6.7, 1.26, 13.4, 9.0, 2.8)]


def cam(t): q = float(sm((t - TW - .5) / 4.6)); return .13 * math.sin(t * .33) * (1 - q), 1.0 + .04 * math.sin(t * .23) * (1 - q) + 1.05 * q, .26 * float(sm(t / 16)) - .48 * q
def cot(t): return 3.1 + 7.5 * np.clip(t / TW, 0, 1) ** 1.7                              # тень длиннее высоты во столько раз
def dayp(t): return .5 + 5.3 * float(np.clip(t / TW, 0, 1)) ** 1.15 + 1.2 * float(sm((t - TW) / 2.4))


# ================= лотос: лепестки — изогнутые полоски в 3D, рисуются спрайтами =================
S = 176; NF = 10; PITCH = [5, 10, 17, 27, 41]
TIP = [(255, 70, 122), (255, 104, 150), (240, 48, 104), (255, 232, 240), (226, 204, 255), (255, 214, 190)]          # 0–2 — сердце, 3–5 — остальное поле


def lotus(o, beta, tip):
    """o — раскрытие 0..1, beta — наклон взгляда (рад). → uint8 RGBA (предумноженный), стебель в точке (S/2, .80 S)."""
    k = 2; C = S * k; im = np.zeros((C, C, 3), np.uint8); al = np.zeros((C, C), np.uint8); L = .46 * C; cb, sb = math.cos(beta), math.sin(beta); P = []; tip = np.array(tip, float); base = np.array([255, 246, 226.]) * .75 + tip * .25
    for li, (n, Lr, Wr, op, ph) in enumerate(((9, 1.0, .30, 84, 0.0), (8, .93, .29, 58, .35), (7, .80, .26, 33, .1))):
        e = float(sm(o * 1.35 - .17 * li)); u = np.linspace(0, 1, 9); th = np.radians((36 - 70 * u) * (1 - e) + op * (1.12 - .42 * u) * e); du = 1 / 8
        r = np.r_[0, np.cumsum((np.sin(th[1:]) + np.sin(th[:-1])) / 2 * du)] * L * Lr + .035 * L; z = np.r_[0, np.cumsum((np.cos(th[1:]) + np.cos(th[:-1])) / 2 * du)] * L * Lr * (.80 + .20 * e); w = L * Wr * np.sin(np.pi * u ** .82).clip(0) ** .75 * (.84 + .16 * e)
        for j in range(n):
            f = 2 * math.pi * j / n + ph; c, s = math.cos(f), math.sin(f); pts = []
            for v in (-1, 0, 1): rv = r - .28 * w * v * v * np.cos(th); zv = z + .28 * w * v * v * np.sin(th); X = rv * c - v * w * s; Y = rv * s + v * w * c; pts.append(np.c_[C / 2 + X, .80 * C - zv * cb - Y * sb])
            P.append((r[5] * s * cb - z[5] * sb, li, s, pts, u))
    P.append((0.0, 9, 0, None, None)); P.sort(key=lambda q: -q[0]); q8 = lambda a: np.round(a * 16).astype(np.int32)
    for d, li, s, pts, u in P:
        if li == 9:
            if o > .4: a = float(sm((o - .4) / .4)); c = (int(C / 2), int(.80 * C - .13 * L * cb)); ax = (int(.15 * L * a), max(1, int(.15 * L * a * max(.35, sb)))); cv2.ellipse(im, c, ax, 0, 0, 360, (255, 206, 74), -1, cv2.LINE_AA); cv2.ellipse(al, c, ax, 0, 0, 360, 255, -1, cv2.LINE_AA)
            continue
        fc = 1.0 + .08 * s; cl = np.clip((base + (tip - base) * (u[:-1, None] + .06) ** .9) * fc, 0, 255)
        if li == 0: g = np.clip(.95 - .80 * u[:-1, None], 0, 1) * (1 - o) ** 1.5; cl = cl * (1 - g) + np.array([88, 138, 92]) * g                                      # закрытый бутон снаружи зелёный
        for a in (0, 1):
            for i in range(8): q = np.array([pts[a][i], pts[a][i + 1], pts[a + 1][i + 1], pts[a + 1][i]]); cv2.fillConvexPoly(im, q8(q), tuple(float(v) * (1.0 if a else .945) for v in cl[i]), cv2.LINE_AA, 4); cv2.fillConvexPoly(al, q8(q), 255, cv2.LINE_AA, 4)
        for a in (0, 2): cv2.polylines(im, [q8(pts[a]).reshape(-1, 1, 2)], False, tuple(float(v) for v in cl[4] * .74), 2, cv2.LINE_AA, 4)
        rim = q8(pts[0][5:]), q8(pts[2][5:])
        for q in rim: cv2.polylines(im, [q.reshape(-1, 1, 2)], False, (255, 236, 206), 1, cv2.LINE_AA, 4)                                 # солнце подсвечивает кончики
    a = al.astype(np.float32) / 255; return np.dstack([im * a[..., None], al]).astype(np.uint8)


def pad(beta, v):
    k = 2; C = S * k; im = np.zeros((C, C, 4), np.uint8); r = .46 * C; sb = max(.10, math.sin(beta)); a0 = [.6, 2.4, 4.4][v]; q = np.linspace(a0 + .22, a0 + 2 * math.pi - .06, 60); pts = lambda rr: np.c_[C / 2 + rr * np.cos(q), C / 2 + rr * sb * np.sin(q)]
    ctr = np.array([[C / 2, C / 2]]); c = [(46, 92, 78), (56, 104, 82), (40, 84, 80)][v]
    for rr, col, dy in ((r, tuple(int(x * .45) for x in c), 7), (r, (206, 170, 128), 0), (r * .965, c, 1.5)): cv2.fillPoly(im, [np.round((np.r_[pts(rr), ctr] + [0, dy]) * 16).astype(np.int32)], (*col, 255), cv2.LINE_AA, 4)
    for j in range(5, 60, 6): cv2.line(im, (C // 2, C // 2), tuple(int(x) for x in pts(r * .88)[j]), (*[int(x * 1.25) for x in c], 255), 2, cv2.LINE_AA)
    return im


class Atlas:
    """Спрайты с уменьшенными копиями в одном буфере: id = база + уровень."""
    def __init__(self): self.b = []; self.t = []; self.n = 0
    def put(self, im, ax, ay):
        i = len(self.t); im = im.astype(np.float32); s = im.shape[1]
        for m in range(6):
            q = S >> m; a = cv2.resize(im, (q, q), interpolation=cv2.INTER_AREA) if q != s else im; a = np.clip(a + .5, 0, 255).astype(np.uint8); self.t.append((self.n, q, q, ax * q, ay * q)); self.b.append(a.ravel()); self.n += a.size
        return i
    def done(self): self.b = np.concatenate(self.b); self.t = np.array(self.t, np.float64)


@nb.njit(cache=True, fastmath=True)
def field(dst, buf, tab, ids, x, y, sc, lr, lg, lb, al, i0, i1):
    """Много спрайтов атласа за один проход (без поворота)."""
    H_, W_, _ = dst.shape
    for k in range(i0, i1):
        if ids[k] < 0: continue
        o = int(tab[ids[k], 0]); h = int(tab[ids[k], 1]); w = int(tab[ids[k], 2]); s = sc[k]; X0 = x[k] - tab[ids[k], 3] * s; Y0 = y[k] - tab[ids[k], 4] * s; inv = 1 / s
        for j in range(max(0, int(Y0)), min(H_, int(Y0 + h * s) + 2)):
            v = (j - Y0) * inv
            if v < 0 or v >= h - 1: continue
            b = int(v); fv = v - b
            for i in range(max(0, int(X0)), min(W_, int(X0 + w * s) + 2)):
                u = (i - X0) * inv
                if u < 0 or u >= w - 1: continue
                a = int(u); fu = u - a; p = o + (b * w + a) * 4; q = p + w * 4; w0 = (1 - fu) * (1 - fv); w1 = fu * (1 - fv); w2 = (1 - fu) * fv; w3 = fu * fv
                A = (buf[p + 3] * w0 + buf[p + 7] * w1 + buf[q + 3] * w2 + buf[q + 7] * w3) / 255 * al[k]
                if A < .004: continue
                g = 1 - A; dst[j, i, 0] = dst[j, i, 0] * g + (buf[p] * w0 + buf[p + 4] * w1 + buf[q] * w2 + buf[q + 4] * w3) * lr[k] * al[k]; dst[j, i, 1] = dst[j, i, 1] * g + (buf[p + 1] * w0 + buf[p + 5] * w1 + buf[q + 1] * w2 + buf[q + 5] * w3) * lg[k] * al[k]; dst[j, i, 2] = dst[j, i, 2] * g + (buf[p + 2] * w0 + buf[p + 6] * w1 + buf[q + 2] * w2 + buf[q + 6] * w3) * lb[k] * al[k]


@nb.njit(cache=True, fastmath=True)
def shade(out, bx, bz, bY, br, ct, cx, h, cz, zw, F, YH):
    """Тени на воде (половинный размер): эллипсы шаров, вытянутые к зрителю; zw — докуда дошла ночь."""
    hh, ww = out.shape; sl = math.sqrt(1 + ct * ct)
    for j in range(hh):
        Z = F * h / (2.0 * j + 1.5) + cz; v = (zw - Z) / (.22 * zw + .01); out[j] = 0.0 if v <= 0 else (1.0 if v >= 1 else v * v * (3 - 2 * v)) * .86
    for n in range(len(bx)):
        zc = bz[n] - (bY[n] + br[n]) * ct; b = br[n] * sl; soft = 1.25 + .5 * bY[n] + .2; k = .80 / (1 + .30 * bY[n]); z1 = zc + b * soft; z0 = max(cz + .45, zc - b * soft)
        if z1 <= z0: continue
        for j in range(max(0, int((F * h / (z1 - cz)) / 2)), min(hh, int((F * h / (z0 - cz)) / 2) + 2)):
            d = 2.0 * j + 1.5; Z = F * h / d + cz; s = d / h; v = (Z - zc) / b; X = 960 + (bx[n] - cx) * s; R = br[n] * soft * s
            for i in range(max(0, int((X - R) / 2)), min(ww, int((X + R) / 2) + 2)):
                u = (2.0 * i - X) / (br[n] * s); q = math.sqrt(u * u + v * v); m = (soft - q) / (soft - .72)
                if m > 0: m = 1.0 if m > 1 else m * m * (3 - 2 * m); out[j, i] = 1 - (1 - out[j, i]) * (1 - k * m)


@nb.njit(cache=True, fastmath=True)
def shade_fig(out, A, B, px, py, pu, X, Z0, Y0, Hp, ct, cx, h, cz, F, YH):
    """Тень стоящей фигуры: силуэт, уложенный на воду к зрителю (A — резкий, B — размытый для дальнего конца)."""
    hh, ww = out.shape; H_, W_ = A.shape; z0 = max(cz + .45, Z0 - (Hp + Y0) * ct)
    for j in range(max(0, int((F * h / (Z0 - cz)) / 2)), min(hh, int((F * h / (z0 - cz)) / 2) + 1)):
        d = 2.0 * j + 1.5; Z = F * h / d + cz; s = d / h; Y = (Z0 - Z) / ct - Y0; v = py - Y * pu
        if v < 0 or v >= H_ - 1: continue
        b = int(v); f = min(1.0, max(0.0, Y / Hp)); xc = 960 + (X - cx) * s; l = xc - px / pu * s; r = xc + (W_ - px) / pu * s
        for i in range(max(0, int(l / 2)), min(ww, int(r / 2) + 1)):
            u = (2.0 * i - xc) / s * pu + px
            if u < 0 or u >= W_ - 1: continue
            a = int(u); m = (A[b, a] * (1 - f) + B[b, a] * f) * (.80 - .18 * f)
            if m > .01: out[j, i] = 1 - (1 - out[j, i]) * (1 - m)


@nb.njit(cache=True, fastmath=True)
def darken(im, sh, YH, kr, kg, kb):
    hh, ww = sh.shape
    for j in range(YH, im.shape[0]):
        fj = (j - YH) / 2.0; b = min(hh - 2, int(fj)); fv = min(1.0, fj - b)
        for i in range(im.shape[1]):
            a = i >> 1; fu = (i & 1) * .5; a1 = min(ww - 1, a + 1); m = (sh[b, a] * (1 - fu) + sh[b, a1] * fu) * (1 - fv) + (sh[b + 1, a] * (1 - fu) + sh[b + 1, a1] * fu) * fv
            if m > .003: im[j, i, 0] *= 1 - m * kr; im[j, i, 1] *= 1 - m * kg; im[j, i, 2] *= 1 - m * kb


@nb.njit(cache=True, fastmath=True)
def ball(dst, x, y, rx, ry, al, c, top, mid, hor, sunt, deep, up):
    """Стеклянный шар против солнца: внутри — перевёрнутый закат (как в хрустальном шаре), по краю — свет."""
    H_, W_, _ = dst.shape
    for j in range(max(0, int(y - ry - 1)), min(H_, int(y + ry) + 2)):
        for i in range(max(0, int(x - rx - 1)), min(W_, int(x + rx) + 2)):
            u = (i - x) / rx; v = (j - y) / ry; q = math.sqrt(u * u + v * v); a = (1 - q) * min(rx, ry) + .5
            if a <= 0: continue
            a = min(1.0, a) * al; e = v * (1 + .30 * q * q); w = min(1.0, abs(e) * 1.15); sd = math.sqrt(u * u + (v - .10) ** 2); sn = min(1.0, max(0.0, (.30 - sd) / .05)) * up; gl = math.exp(-max(0.0, sd - .30) * 4.2) * up; f = q ** 6; hl = math.exp(-(u * u / .10 + (v + .84) ** 2 / .010))
            for k in range(3):
                if e > 0: b = hor[k] + (mid[k] - hor[k]) * min(1.0, w * 1.7) if w < .6 else mid[k] + (top[k] - mid[k]) * (w - .6) / .4
                else: b = hor[k] * .82 + (deep[k] - hor[k] * .82) * w
                b = b * (.42 + .58 * c[k] / 255) + (c[k] - b) * .22; b += (hor[k] - b) * gl * .55; b += (sunt[k] - b) * sn; b = b * (1 - .30 * f) + (hor[k] * .75 + c[k] * .35) * f * .62; b += (255 - b) * hl * .85
                dst[j, i, k] += (b - dst[j, i, k]) * a


@nb.njit(cache=True, fastmath=True)
def ring(dst, X0, Z0, R, w, a, col, cx, h, cz, F, YH):
    """Круг на воде в перспективе (кольцо радиуса R вокруг точки мира)."""
    H_, W_, _ = dst.shape; z1 = Z0 + R + 3 * w; z0 = max(cz + .5, Z0 - R - 3 * w)
    for j in range(max(YH, int(YH + F * h / (z1 - cz))), min(H_, int(YH + F * h / (z0 - cz)) + 2)):
        d = j - YH + .5; Z = F * h / d + cz; s = d / h; dz = Z - Z0; X = 960 + (X0 - cx) * s; e = (R + 3 * w) * s
        for i in range(max(0, int(X - e)), min(W_, int(X + e) + 2)):
            dx = (i - X) / s; q = (math.sqrt(dx * dx + dz * dz) - R) / w
            if -2.5 < q < 2.5:
                q = math.exp(-q * q) * a
                for k in range(3): dst[j, i, k] += (col[k] - dst[j, i, k]) * q


# ================= план: где растут цветы, как прыгают шары, кто когда раскрылся =================
@nb.njit(cache=True, fastmath=True)
def cover(FX, FZ, FT, out, t0, u0, T, x0, z0, x1, z1, Hh, r, c0, c1):
    """Когда тень шара за этот прыжок впервые накрывает каждый цветок → out; возвращает, сколько новых."""
    M = 70; n = 0; lo = min(x0, x1) - r; hi = max(x0, x1) + r
    for i in range(len(FX)):
        out[i] = 1e9
        if FX[i] < lo or FX[i] > hi: continue
        for m in range(M + 1):
            u = u0 + (1 - u0) * m / M; c = c0 + (c1 - c0) * u; X = x0 + (x1 - x0) * u; Y = 4 * Hh * u * (1 - u) + r; zs = z0 + (z1 - z0) * u - Y * c; a = (FX[i] - X) / (r * 1.06); b = (FZ[i] - zs) / (r * math.sqrt(1 + c * c))
            if a * a + b * b < 1: out[i] = t0 + u * T; break
        if out[i] < FT[i]: n += 1
    return n


RB = [.33, .285, .25, .215, .185, .16]; NFL = [0, 2, 2, 2, 3, 99]; GW = 9.0; MZ = 2.9            # радиусы по поколениям (1→32), сколько прыжков до деления, вес, где сидит пара
GLASS = [(255, 196, 84), (255, 120, 104), (255, 132, 184), (196, 140, 255), (110, 200, 255), (120, 232, 196)]


def person_pos(i, t):
    """→ X, подскок, наклон (вприпрыжку приходит, потом стоит и дышит, в финале радуется)."""
    nm, X, Z, Hp, ta, off, dur = CAST[i]; an = .006 * math.sin(t * 1.15 + i * 1.7); dy = 0.0
    if ta > 0:
        u = (t - ta) / dur
        if u <= 0: return None
        if u < 1: q = 1 - (1 - u) ** 1.7; n = 9; X += (1 - q) * off; dy = .055 * abs(math.sin(q * math.pi * n)); an += .035 * math.sin(q * math.pi * n)
    j = t - (TW + WAVE + 1.0)
    if 0 < j < 3.4: dy += .10 * abs(math.sin(math.pi * (1.6 * j + i * .37))) * float(sm(j / .3) * sm((3.4 - j) / .7))
    return X, dy, an


def plan():
    rg = np.random.default_rng(7); z = .72; X = []; Z = []; row = 0
    while z < 12.5:
        dx = .158 + .024 * z; dz = dx * .80; half = 1.62 * z + .5; xs = np.arange(-half, half, dx) + (row % 2) * dx / 2; n = len(xs); X += list(xs + rg.uniform(-.27, .27, n) * dx); Z += list(z + rg.uniform(-.3, .3, n) * dz); z += dz; row += 1
    X, Z = np.array(X), np.array(Z); m = ~((np.abs(X) < .50) & (np.abs(Z - MZ) < .34)); X, Z = X[m], Z[m]; o = np.argsort(-Z); X, Z = X[o], Z[o]; N = len(X); G = dict(X=X, Z=Z, N=N, S=rg.uniform(.185, .235, N), ph=rg.uniform(0, 6.28, N), pad=rg.random(N) < .62, pv=rg.integers(0, 3, N))
    cx, h, cz = cam(TEND); s = F / np.maximum(.2, Z - cz); sx, sy = 960 + s * (X - cx), YH + s * h
    a = np.linspace(0, 2 * math.pi, 200); hp = np.c_[960 + 330 * np.sin(a) ** 3, 838 - 12.6 * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))]; mk = np.zeros((H, W), np.uint8); cv2.fillPoly(mk, [hp.astype(np.int32)], 1); in_ = (sx > 0) & (sx < W) & (sy < H); heart_ = np.zeros(N, bool); heart_[in_] = mk[sy[in_].astype(int), sx[in_].astype(int)] > 0          # сердце складывается, только когда камера поднимется
    G["C"] = np.where(heart_, rg.integers(0, 3, N), rg.integers(3, 6, N)); G["heart"] = heart_
    G["R"] = np.hypot(X, (Z - MZ) * .9); FT = np.full(N, 1e9)
    # люди: их тени тоже раскрывают
    for i, (nm, *_q) in enumerate(CAST):
        a, r, px, py, _ = PPL.s[nm]; Hp = _q[2]; pu = (py - 10) / Hp; al = a[..., 3]
        for t in ([-1.0] if i == 0 else []) + list(np.arange(_q[3] + .02, TW, .05)):
            q = person_pos(i, max(t, 0.0) if i == 0 else t); c = cot(max(t, 0.0)); Y = (_q[1] - Z) / c - q[1]; uu = ((X - q[0]) * pu + px).astype(int); vv = (py - Y * pu).astype(int); ok = (Y > 0) & (uu >= 0) & (uu < al.shape[1]) & (vv >= 0) & (vv < al.shape[0]); hit = np.zeros(N, bool); hit[ok] = al[vv[ok], uu[ok]] > .5; FT[hit & (FT > t)] = t
    # шары: первый падает с неба, дальше каждый делится через несколько прыжков; цель прыжка — где больше закрытых цветов
    goal = lambda t: 114 + (.41 * N - 114) * np.clip((t - 1.3) / (TW - 1.3), 0, 1) ** .8
    seg = []; Q = [(1.30, 0, 0, .80, 4.7, 0, 0)]; seg.append((1.30 - 2.3, 2.3, .62, 5.2, .80, 4.7, 3.4, RB[0], 0, 0, .435)); uid = 1; out = np.zeros(N); lands = []; cover(X, Z, FT, out, *(seg[0][0], .435, seg[0][1], *seg[0][2:6], 3.4, RB[0], cot(0), cot(1.3))); FT = np.minimum(FT, out)
    while Q:
        t, _, g, x, z, nb_, col = heapq.heappop(Q); split = nb_ >= NFL[g] and g < 5; lands.append((t, x, z, RB[g], g, split, col))
        if t > TW + .3: continue
        kids = [(g + 1, 1, col if j == 0 else (col + 1 + int(rg.integers(2))) % 6, j) for j in (0, 1)] if split else [(g, nb_ + 1, col, 0)]
        for g2, n2, c2, j in kids:                                                          # из 16 случайных прыжков берём тот, что раскроет сколько нужно по расписанию
            best = None; r = RB[g2]; zm = 5.0 + 4.6 * (t / TW); want = max(0.0, (goal(t + 1.6) - (FT <= t + 1.6).sum()) / max(1, .7 * len(Q) + len(kids)))
            for a in range(8 if g2 < 3 else 16):
                T = (1.10 if g2 < 3 else rg.uniform(.90, 1.22)); Hh = GW * T * T / 8; dx = rg.normal(0, 1.15) + ((-1) ** j * 1.0 if split else 0); x1 = float(x + dx); z1 = float(np.clip(z + rg.normal(0, 1.5), 2.6, zm)); x1 = float(np.clip(x1, -1.22 * z1, 1.22 * z1)); s_ = (t, T, x, z, x1, z1, Hh, r, g2, c2, 0.0); n = cover(X, Z, FT, out, t, 0.0, T, x, z, x1, z1, Hh, r, cot(t), cot(t + T))
                if best is None or abs(n - want) < abs(best[0] - want): best = (n, s_, out.copy())
            _n, s_, ou = best; seg.append(s_); FT = np.minimum(FT, ou); heapq.heappush(Q, (t + s_[1], uid, g2, s_[4], s_[5], n2, c2)); uid += 1
    G["balls"] = FT.copy(); zw = TW + .5 + WAVE * np.log(np.maximum(Z, .72) / .72) / math.log(12.5 / .72); late = FT > zw; FT = np.where(late, zw + rg.uniform(0, .16, N), FT); G["late"] = late; G["T"] = FT; G["ord"] = np.sort(FT); G["seg"] = np.array(seg); G["land"] = lands; return G


G = None; SEA = PPL = None; FL = PD = None
IM = np.zeros((H, W, 3), np.float32); OUT = np.zeros((H, W, 3), np.uint8); SH = np.zeros(((H - YH) // 2 + 1, W // 2), np.float32)


BEATS = [TW + WAVE + 1.1 + 1.15 * j for j in range(6)]


def beat(t):
    """Удары сердца: волна света расходится от пары по всему полю."""
    o = np.zeros(G["N"])
    for b in BEATS:
        q = t - b
        if 0 < q < 2.4: o += .62 * np.exp(-((G["R"] - 5.2 * q) / (.45 + .35 * q)) ** 2) * math.exp(-q * .75)
    return o


def balls(t):
    """→ X, Z, высота, радиус, сплющивание, цвет, непрозрачность. После заката шар больше не падает: улетает в небо и гаснет звездой."""
    s = G["seg"]; m = (s[:, 0] <= t) & (t < s[:, 0] + s[:, 1]); q = s[m]; u = (t - q[:, 0]) / q[:, 1]; Y = 4 * q[:, 6] * u * (1 - u); k = np.minimum(u, 1 - u) * q[:, 1]; o = [q[:, 2] + (q[:, 4] - q[:, 2]) * u, q[:, 3] + (q[:, 5] - q[:, 3]) * u, Y, q[:, 7], 1 - .26 * np.exp(-k * 26), q[:, 9], np.ones(len(q))]
    L = [(t0, x, z, r, c) for t0, x, z, r, g, sp, c in G["land"] if t0 > TW + .3 and 0 <= t - t0 < 2.6]
    if L: L = np.array(L); e = t - L[:, 0]; o = [np.r_[a_, b_] for a_, b_ in zip(o, (L[:, 1], L[:, 2], 3.0 * e + 1.1 * e * e, L[:, 3] * (1 - .55 * sm(e / 2.4)), 1 - .26 * np.exp(-e * 26), L[:, 4], 1 - sm((e - 1.3) / 1.2)))]
    o[5] = o[5].astype(int); return o


def frame(fi):
    t = fi / FPS; p = dayp(t); cx, h, cz = cam(t); ct = float(cot(t)); im = IM; tn = SS.pal("tint", p); C = {k: SS.pal(k, p) for k in ("top", "mid", "hor", "sunt", "deep", "rim")}; night = float(sm((p - 5.6) / 1.3)); up = float(np.clip((YH + 250 - SS.sun_y(p, SUNY)) / 150, 0, 1)); fw = float(sm((t - TW - 1.2) / 2.6)); wh = [float(v) for v in C["rim"]]
    Q = SEA.draw(im, t, p, (), GOLD, .75 * fw, cx * SS.D0 / h, cz * SS.D0 * 2300 / (F * h)); glow = np.zeros((H // 8, W // 8, 3), np.float32)
    P = lambda X, Z, Y=0.0: (960 + (X - cx) * F / (Z - cz), YH + (h - Y) * F / (Z - cz), F / (Z - cz))
    bx, bz, bY, br, bq, bc, ba = balls(t); vis = bz - cz > .7; fade = 1 - float(sm((t - TW - .2) / 1.0))
    # --- отражения шаров, листья, тени ---
    for i in np.nonzero(vis)[0]: x, y, s = P(bx[i], bz[i], -(bY[i] + br[i])); y < H + 60 and ball(im, x, y, br[i] * s, br[i] * s, .30 * ba[i], np.array(GLASS[bc[i]], float), C["top"], C["mid"], C["hor"], C["sunt"], C["deep"], up)
    X, Z = G["X"], G["Z"]; s = F / np.maximum(.3, Z - cz); x = 960 + s * (X - cx); wob = np.sin(t * 1.1 + G["ph"]); y = YH + s * h + s * .004 * wob; ok = (Z - cz > .5) & (x > -160) & (x < W + 160) & (y < H + 170); pit = np.clip(np.searchsorted(np.array([.13, .235, .39, .66]), h / np.maximum(.3, Z - cz)), 0, 4)
    size = G["S"] * s; ps = .30 * s / .92 * (G["S"] / .27); mp = np.clip(np.floor(np.log2(np.maximum(1e-3, S / np.maximum(ps, 1)))), 0, 5).astype(int); ids = np.where(ok & G["pad"], PD.ids[pit, G["pv"]] + mp, -1); l = tn * .92 + .05; o1 = np.ones(len(X)); field(im, PD.b, PD.t, ids, x, y + s * .012, ps / (S >> mp), l[0] * o1, l[1] * o1, l[2] * o1, o1, 0, len(X))
    zw = .72 * (12.5 / .72) ** ((t - TW - .5) / WAVE) if t > TW + .3 else .01; shade(SH, bx[vis], bz[vis], bY[vis], br[vis] * (.6 + .4 * fade), ct, cx, h, cz, min(zw, 400.0), F, YH)
    for i, (nm, _x, Zp, Hp, *_r) in enumerate(CAST):
        q = person_pos(i, t)
        if q is None or up <= 0: continue
        a, a2, px, py = SHF[nm]; shade_fig(SH, a, a2, px, py, (py - 3) / Hp, q[0], Zp, q[1], Hp, ct, cx, h, cz, F, YH)
    k = .84 - .36 * night; darken(im, SH, YH, k * 1.0, k * 1.04, k * .80)
    # --- круги от ударов ---
    for (t0, X0, Z0, r, g, sp, col) in G["land"]:
        q = t - t0
        if 0 < q < .9 and Z0 - cz > .8: ring(im, X0, Z0, r + (1.7 if g < 3 else 1.1) * q ** .8, .022 + .04 * q, .95 * (1 - q / .9) ** 1.4, C["sunt"] if up > .3 else np.array(GOLD), cx, h, cz, F, YH)
    # --- цветы, шары, люди — от дальних к ближним ---
    a = np.clip((t - G["T"]) / .55, 0, 1); st = np.minimum(NF - 1, (a * (NF - .01)).astype(int)); e = a - 1; pop = np.where(a > 0, 1 + .30 * np.sin(np.pi * np.clip((t - G["T"]) / .38, 0, 1)) * (1 - .3 * a), 1.0); fs = size / .92 * pop * (.86 + .14 * a); mp = np.clip(np.floor(np.log2(np.maximum(1e-3, S / np.maximum(fs, 1)))), 0, 5).astype(int); ids = np.where(ok, FL.ids[pit, st, G["C"]] + mp, -1)
    xi, yi = np.clip(x, 0, W - 1).astype(int) >> 1, np.clip((y - YH).astype(int) >> 1, 0, SH.shape[0] - 1); sh = SH[yi, xi] * (1 - .85 * fw); op = a * a * (3 - 2 * a); hb = np.where(G['heart'], .10, -.16) * fw; puls = 1 + .08 * np.sin(t * 2.2 + G["ph"] * 3) * fw + beat(t); fl = np.where((t > G['T']) & G['late'], .85 * np.exp(-np.maximum(0, t - G['T'] - .12) * 2.6), 0.0)          # ночью цветок раскрывается со вспышкой
    L = [(tn[c] * (1.02 - .66 * sh)) * (1 - op) + op * ((.40 + .64 * tn[c]) * (1 - (.52, .56, .36)[c] * sh) + fw * (.10, .02, .14)[c] + hb) * (puls + fl) for c in range(3)]; sc = fs / (S >> mp)
    ob = [(bz[i], 0, i) for i in np.nonzero(vis)[0]] + [(q[2], 1, i) for i, q in enumerate(CAST)] + [(MZ, 2, 0)]; ob.sort(key=lambda q: -q[0]); i0 = 0; zs = -Z
    for zo, kind, i in ob:
        i1 = int(np.searchsorted(zs, -zo + (.02 if kind == 0 else 0))); field(im, FL.b, FL.t, ids, x, y, sc, *L, o1, i0, i1); i0 = i1
        if kind == 0: X_, y_, s_ = P(bx[i], bz[i], bY[i] + br[i] * bq[i]); R = br[i] * s_; ball(im, X_, y_, R / math.sqrt(bq[i]), R * bq[i], ba[i], np.array(GLASS[bc[i]], float), C["top"], C["mid"], C["hor"], C["sunt"], C["deep"], up)
        elif kind == 1:
            q = person_pos(i, t)
            if q is None: continue
            tx, rm, px, py = PSP[CAST[i][0]]; X_, y_, s_ = P(q[0], zo, q[1]); fig(im, tx, rm, px, py, X_, y_, q[2], CAST[i][3] * s_ / (py - 3), 1.0, *[float(v) * .92 for v in tn], *wh, 0.0, Q, 1.0)
        else: mochis(im, t, P, Q, tn, op, wh)
    field(im, FL.b, FL.t, ids, x, y, sc, *L, o1, i0, len(X)); drops(im, t, P, C["sunt"] * up + np.array(GOLD) * (1 - up))
    # --- ночью светятся сами цветы ---
    if fw > 0:
        q = ok & (y < H + 40) & (y > YH) & (x > 0) & (x < W); w_ = (op * size ** 2 * (1 + 2.2 * beat(t) + 2.6 * fl) * np.where(G['heart'], 1.7, 1.0))[q] / 64 * .036 * fw; c_ = np.array(TIP, float)[G["C"][q]]; xi, yi = (x[q] / 8).astype(int).clip(0, W // 8 - 1), ((y[q] - size[q] * .28) / 8).astype(int).clip(0, H // 8 - 1)
        for c in range(3): np.add.at(glow[..., c], (yi, xi), np.minimum(w_ * c_[:, c], 420))
        f = np.random.default_rng(3).uniform(0, 1, (90, 5)); y_ = YH + 60 + (f[:, 1] * 560 - (t - TW) * (14 + 30 * f[:, 2])) % 620; dots(im, f[:, 0] * W + 30 * np.sin(t * .7 + f[:, 3] * 9), y_, 1.2 + 1.8 * f[:, 2], np.tile(np.array([[255., 236, 170]]), (90, 1)), np.clip(fw * (.45 + .45 * np.sin(t * 2 + f[:, 4] * 20)), 0, 1))
        add3(im, cv2.resize(cv2.GaussianBlur(glow, (0, 0), 1.5) * .5 + cv2.GaussianBlur(glow, (0, 0), 6) * 1.0, (W, H), interpolation=cv2.INTER_LINEAR), .62)
    scale(im, vignette(.24), 0.0); hud(im, t); finish(im, NOISE, fi * 173 % 701, fi * 311 % 701, OUT); return OUT.copy()


def mochis(im, t, P, Q, tn, op, rim):
    """Пара сидит на большом листе в середине будущего сердца."""
    tm = [.45 + .55 * float(v) for v in tn]; X_, y_, s_ = P(0.0, MZ); ps = .92 * s_ / .92; fieldp = np.array([PD.ids[3, 1]]); one = np.ones(1); l = tn * .95 + .05; field(im, PD.b, PD.t, fieldp, np.array([X_]), np.array([y_ + 5.0]), np.array([ps / S]), l[:1], l[1:2], l[2:3], one, 0, 1)
    lt = [q[0] for q in G["land"] if q[4] < 3]; near = min([abs(t - q) for q in lt] + [9]); j = t - (TW + WAVE + 1.0)
    for sg, acc in ((-1, "tie"), (1, "bow")):
        lk = "_l" if sg < 0 else "_r"; dy = 0.0; sq = .03 * math.sin(t * 2.4 + sg); f = "happy"
        if t < 1.3: f = "shock" + lk
        elif near < .30 and t < 12: f = "joy"; dy = .10 * math.sin(math.pi * near / .30) if near > 0 else 0
        elif TW - .6 < t < TW + 1.6: f = "shock" + lk
        elif t > TW + 1.6: f = "love" + ("_r" if sg < 0 else "_l")
        elif int(t * .45 + sg * .2) % 3 == 0: f = "look" + lk
        if 0 < j < 2.4: dy += .12 * abs(math.sin(j * 5.2 + sg * .4))
        im_, ax, ay = mo(f, round(sq * 50) / 50, acc); x, y, s = P(sg * .205, MZ, dy); fig(im, im_, np.zeros(im_.shape[:2], np.float32), ax, ay, x, y + 3, 0., .185 * s / 62, 1., *tm, 0., 0., 0., 0., Q, 1.)
        if t > TW + 2.0: q = ((t - TW - .25 * sg) % 1.2) / 1.1; q < 1 and blit(im, heart(), 32., 32., x + 9 * math.sin(q * 7), y - 84 - 70 * q, 0., .34 + .16 * q, float((1 - q) * sm((t - TW - 2.0) / .5)), 0, 0., 0., 0.)


def drops(im, t, P, col):
    for n, (t0, X0, Z0, r, g, sp, c) in enumerate(G["land"]):
        q = t - t0
        if not 0 < q < .7: continue
        rg = np.random.default_rng(n); k = 16 if g < 3 else 7; a = rg.uniform(0, 6.28, k); v = rg.uniform(.4, 1.5, k) * (r / .2); vy = rg.uniform(1.0, 2.9, k) * (r / .2) ** .5; Y = vy * q - 4.5 * q * q; X = X0 + np.cos(a) * v * q; Z = Z0 + np.sin(a) * v * q; m = (Y > 0) & (Z > 1.2); x, y, s = P(X[m], Z[m], Y[m]); dots(im, x, y, np.clip(s * .011, .6, 4), np.tile(np.asarray(col, float)[None], (m.sum(), 1)), np.full(m.sum(), .9))


def hud(im, t):
    n = int(np.searchsorted(G["ord"], t)); nb_ = int((balls(min(t, TW + .3))[6] > .5).sum()); a = win(t, -.5, TEND + 1)
    put(im, [(f"{n:,}", False)], 118, 250, 62, a, "c"); put(im, [("FLOWERS OPEN", False)], 30, 250, 200, a, "c"); put(im, [(f"{nb_} BALL{'S' if nb_ != 1 else ''}", True)], 30, 250, 242, a * win(t, -.5, TW + .6), "c"); put(im, [(f"of {G['N']:,}", True)], 30, 250, 242, win(t, TW + 1.0, TEND + 1), "c")
    for ls, a, b in ((["These flowers", "open only", "*in the shade."], -.5, 3.2), (["More balls.", "*More shade."], 3.7, 6.8), (["The sun sinks.", "*Shadows grow."], 9.6, 13.0), (["And night?"], TW - 1.8, TW + 1.2), (["Night is just", "*the biggest shadow."], TW + 2.0, TEND + 1)): put(im, [(q.lstrip("*"), q[0] == "*") for q in ls], 50, 1330, 66, win(t, a, b))


def warm():
    global G, SEA, PPL, FL, PD, PSP, SHF
    PPL = SS.People(); PSP = {}; SHF = {}
    for nm, (a, r, px, py, _) in PPL.s.items():                                          # уменьшенные копии: люди далеко, без ряби от сжатия
        k = .42; a2 = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); r2 = cv2.resize(r, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); PSP[nm] = (np.ascontiguousarray(a2), np.ascontiguousarray(r2), px * k, py * k); A = np.ascontiguousarray(a2[..., 3]); SHF[nm] = (cv2.GaussianBlur(A, (0, 0), 1.5), cv2.GaussianBlur(A, (0, 0), 7), px * k, py * k)
    G = plan(); SEA = SS.Sea(yh=YH, sr=250.0, suny=SUNY); FL, PD = Atlas(), Atlas(); FL.ids = np.zeros((5, NF, 6), int); PD.ids = np.zeros((5, 3), int)
    for i, b in enumerate(PITCH):
        for v in range(3): PD.ids[i, v] = PD.put(pad(math.radians(b), v), .5, .5)
        for j in range(NF):
            for c in range(6): FL.ids[i, j, c] = FL.put(lotus(j / (NF - 1), math.radians(b), TIP[c]), .5, .80)
    FL.done(); PD.done(); [frame(int(q * FPS)) for q in (2.0, 9.0, TW + 1.2, TW + 4)]


def audio(path):
    """Только события: у каждого цвета шара свой материал (дерево, стекло, капля, хрусталь, фарфор, «буп»), цветы — «поп», люди — шаги по воде."""
    import asmr as A
    M = A.Mix(TEND); rg = np.random.default_rng(5); PEN = [0, 2, 4, 7, 9]; sc = lambda i: PEN[i % 5] + 12 * (i // 5); pan = lambda X, Z: float(np.clip(X / (1.35 * Z), -1, 1))
    mat = [lambda m, v: A.wood(m, v), lambda m, v: A.marble(round(max(0, 1 - (m - 57) / 40), 1), v), lambda m, v: A.plip(round(A.hz(m + 12), -1), .6, v), lambda m, v: A.glass(m + 19, v), lambda m, v: A.ceramic(round(max(0, 1 - (m - 57) / 36), 1), v), lambda m, v: A.boop(m, v)]; gm = [1.0, .85, 1.0, .42, .75, .9]
    for n, (t, X, Z, r, g, sp, c) in enumerate(G["land"]):
        a = (r / .33) ** .7 * (3.6 / Z) ** .55; m = 57 + sc(min(9, g + int(rg.integers(0, 4)))); x = pan(X, Z)
        if t > TW + .3: M.add(A.glass(76 + sc(n % 8), n % 7), t, .11 * a, x, .5, "звезда"); M.add(A.plip(900 + 90 * (n % 9), .9, n % 6), t, .16 * a, x, .25, "звезда"); continue
        M.add(mat[c](m, n % 9), t, .55 * a * gm[c], x, .20, "шар"); M.add(A.plip(round(380 / r ** .55, -1), .6, n % 6), t + .008, .30 * a, x, .22, "плюх")
        if g < 3: M.add(A.thump(84, .06), t, .30 * a, x, .05, "шар"); M.add(A.splash(9, 480, 2400, .12, n), t + .02, .20 * a, x, .22, "плюх")
        if sp: M.add(A.marble(.2, n % 9), t + .02, .34 * a, x, .3, "деление"); M.add(A.marble(.1, (n + 3) % 9), t + .065, .28 * a, x, .3, "деление")
    last = [-9.0, -9.0]; o = np.argsort(G["T"])
    for i in o:                                                                            # цветок раскрылся: «поп», дальний — выше и тише
        t = float(G["T"][i])
        if t < 0: continue
        nt = t > TW + .5; gap = .0105 if nt else .020; ch = int(G["X"][i] > 0)
        if t - last[ch] < gap: continue
        last[ch] = t; Z = G["Z"][i]; q = float(np.clip((Z - 1) / 9, 0, 1)); f = 330 * 2 ** ((sc(int(1 + q * 9 + rg.integers(0, 3)))) / 12); M.add(A.pop(round(f), int(i) % 9), t + .03, (.50 if nt else .16) * (1 - .55 * q) * rg.uniform(.6, 1), pan(G["X"][i], Z), .18, "цветок")
    for i, (_, X, Z, Hp, ta, off, dur) in enumerate(CAST):
        if ta > 0:
            for j in range(1, 10): q = j / 9; t = ta + dur * (1 - (1 - q) ** (1 / 1.7)); x = pan(X + (1 - q) * off, Z); M.add(A.wood(64 + 2 * i + (j % 2) * 3, j % 4), t, .085, x, .2, "шаг"); M.add(A.plip(round(rg.uniform(700, 1300), -1), .5, j % 6), t + .012, .09, x, .25, "шаг")
        for j in range(1, 6): q = (j - i * .37) / 1.6; q > .1 and M.add(A.plip(round(rg.uniform(800, 1500), -1), .5, j % 6), TW + WAVE + 1.0 + q, .04, pan(X, Z), .25, "шаг")
    for q in G["land"]:
        if q[4] < 3 and q[0] < 12: M.add(A.boop(66, 0), q[0] + .02, .13, -.1, .1, "моти"); M.add(A.boop(71, 1), q[0] + .05, .11, .1, .1, "моти")
    for j, m in enumerate((86, 83, 79, 76, 71, 67)): M.add(A.glass(m, j), TW + .15 + .16 * j, .13, -.5 + .2 * j, .5, "закат")
    M.add(A.thump(52, .16), TW + 1.15, .55, 0, .1, "закат")
    for j, b in enumerate(BEATS): M.add(A.thump(56, .11), b, .40, 0, .06, "сердце"); M.add(A.thump(50, .10), b + .20, .27, 0, .06, "сердце"); [M.add(A.glass(67 + sc(j + d) + 12, j), b + .10 + .11 * d, .075, -.4 + .4 * d, .5, "сердце") for d in range(3)]
    n = M.save(path); print("звук:", ", ".join(f"{a} {b}" for a, b in n.items()), flush=True)


if __name__ == "__main__":
    import time
    a = time.time(); warm(); T = G["T"]; print("подготовка", round(time.time() - a, 1), "с; цветов", G["N"], "в сердце", int(G["heart"].sum()), "прыжков", len(G["seg"]), "ночью раскрылось", int(G["late"].sum()))
    print("раскрыто:", {q: int((T <= q).sum()) for q in (0, 1.3, 3, 5, 7, 9, 11, 13, 15, 17, 17.6, 18.5, 19.5, 20.5, 22)}); print("шаров:", {q: len(balls(q)[0]) for q in (1, 2, 4, 6, 8, 10, 12, 14, 16, 17.5)})
    if sys.argv[1] == "stills": stills(frame, [float(v) for v in sys.argv[2].split(",")], sys.argv[3])
    if sys.argv[1] == "audio": audio(sys.argv[2])
    if sys.argv[1] == "render": render(frame, TEND, audio, sys.argv[2])
    if sys.argv[1] == "speed": a = time.time(); [frame(int(q * FPS)) for q in (6, 10, 14, 17, 21, 26)]; print("мс на кадр", round((time.time() - a) / 6 * 1000))
