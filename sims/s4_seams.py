"""Стыки ролика s2d04: быстрые переходы (0,25–0,35 с), у каждой пары сцен свой — по смыслу кадра. Без затемнений, чёрных экранов и титров: следующая сцена уже идёт.
Каждый переход — функция (join, a, z, k, u): кадр уходящей сцены, кадр следующей, номер кадра и доля от 0 до 1 → готовый кадр. Надписи меняются отдельно (join.text)."""
import math
import numpy as np
from numba import njit
from s4_fast import CC, CX, CY, FPS, H, RI, W, ball, cl, disc, dot, shine

X0 = 712                                                                         # левее — надпись и счётчик


def io(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def fast(u): u = min(1.0, max(0.0, u)); return u ** 2.2                          # разгоняется
def soft(u): u = min(1.0, max(0.0, u)); return 1 - (1 - u) ** 2.4                # тормозит


@njit(cache=True)
def half(a):
    h, w = a.shape[0] // 2, a.shape[1] // 2; o = np.empty((h, w, 3), np.float32)
    for y in range(h):
        for x in range(w):
            for c in range(3): o[y, x, c] = (a[2 * y, 2 * x, c] + a[2 * y + 1, 2 * x, c] + a[2 * y, 2 * x + 1, c] + a[2 * y + 1, 2 * x + 1, c]) * .25
    return o


@njit(cache=True)
def _warp(dst, src, q, sx, sy, rad, tx, ty, kx, ky, rot, al, lum):
    """Круг радиуса rad из src (центр sx, sy) — в dst: сжат в kx, ky, повёрнут, центр в tx, ty. q — во сколько раз src уменьшен."""
    c, s = math.cos(rot), math.sin(rot); m = rad * max(kx, ky) + 2; h, w = src.shape[0], src.shape[1]
    for y in range(max(0, int(ty - m)), min(dst.shape[0], int(ty + m) + 1)):
        for x in range(max(712, int(tx - m)), min(dst.shape[1], int(tx + m) + 1)):
            dx, dy = x + .5 - tx, y + .5 - ty; ux, uy = (dx * c + dy * s) / kx, (-dx * s + dy * c) / ky; d = math.hypot(ux, uy); v = cl((rad - d) * min(kx, ky) + .5) * al
            if v <= 0: continue
            px, py = (sx + ux) / q - .5, (sy + uy) / q - .5; i, j = int(math.floor(px)), int(math.floor(py)); fx, fy = px - i, py - j
            if i < 0 or j < 0 or i >= w - 1 or j >= h - 1: continue
            for e in range(3): g = ((src[j, i, e] * (1 - fx) + src[j, i + 1, e] * fx) * (1 - fy) + (src[j + 1, i, e] * (1 - fx) + src[j + 1, i + 1, e] * fx) * fy) * lum; dst[y, x, e] += (g - dst[y, x, e]) * v


def warp(dst, src, rad, tx, ty, kx, ky=None, rot=0.0, al=1.0, lum=1.0, at=(CX, CY)):
    ky = kx if ky is None else ky; q = 1; a = src
    while min(kx, ky) * q < .55 and q < 16 and max(kx, ky) * q < 1: a = half(a); q *= 2
    _warp(dst, a, q, at[0], at[1], float(rad), float(tx), float(ty), max(1e-3, kx), max(1e-3, ky), float(rot), float(al), float(lum))


@njit(cache=True)
def _ellipse(dst, cx, cy, rx, ry, c):
    for y in range(max(0, int(cy - ry - 1)), min(dst.shape[0], int(cy + ry + 2))):
        k = 1 - ((y + .5 - cy) / ry) ** 2; w = rx * math.sqrt(k) if k > 0 else 0.0
        if w <= 0: continue
        for x in range(max(712, int(cx - w - 1)), min(dst.shape[1], int(cx + w + 2))):
            v = cl(w - abs(x + .5 - cx) + .5)
            for q in range(3): dst[y, x, q] += (c[q] - dst[y, x, q]) * v


@njit(cache=True)
def _mix(a, z, M, E, col):
    """Где M = 1 — следующая сцена; E — свет на границе."""
    o = np.empty_like(a)
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            m, e = M[y, x], E[y, x]
            for c in range(3): v = a[y, x, c] + (z[y, x, c] - a[y, x, c]) * m; o[y, x, c] = v + (col[c] - v) * e
    return o


@njit(cache=True)
def _sweep(M, E, cx, cy, a0, th, arms, S, turn, wide):
    """Лопасти проходят по кругу: за каждой уже следующая сцена. S — изгиб кромки по радиусу."""
    sec = 2 * math.pi / arms; n = len(S) - 1
    for y in range(M.shape[0]):
        for x in range(712, M.shape[1]):
            dx, dy = x + .5 - cx, y + .5 - cy; r = math.hypot(dx, dy); p = turn * (math.atan2(dy, dx) - a0) - S[min(n, int(r))]; g = p % sec; d = (th - g) * r; M[y, x] = cl(d + .5); e = min(abs(d), abs(d - sec * r)); E[y, x] = cl(wide - e + .5) * (1.0 if r < 492 else 0.0)


@njit(cache=True)
def _iris(M, E, cx, cy, R, amp, n, ph, wide, out):
    """Круг (или цветок: amp, n) растёт из точки; out — наоборот, от обода внутрь."""
    for y in range(M.shape[0]):
        for x in range(712, M.shape[1]):
            dx, dy = x + .5 - cx, y + .5 - cy; r = math.hypot(dx, dy); q = R * (1 + amp * math.cos(n * math.atan2(dy, dx) + ph)) if amp else R; d = (r - q) if out else (q - r); M[y, x] = cl(d + .5); E[y, x] = cl(wide - abs(d) + .5) if wide > 0 else 0.0


@njit(cache=True)
def _cells(M, X, Y, R):
    """Шары проступают один за другим."""
    for i in range(len(X)):
        r = R[i]
        if r <= 0: continue
        for y in range(max(0, int(Y[i] - r - 1)), min(M.shape[0], int(Y[i] + r + 2))):
            for x in range(max(712, int(X[i] - r - 1)), min(M.shape[1], int(X[i] + r + 2))): M[y, x] = max(M[y, x], cl(r - math.hypot(x + .5 - X[i], y + .5 - Y[i]) + .5))


@njit(cache=True)
def _fill(M, E, level, amp, ph, wide):
    for x in range(712, M.shape[1]):
        q = level + amp * math.sin(x * .017 + ph) + .5 * amp * math.sin(x * .041 - 1.7 * ph)
        for y in range(M.shape[0]): d = y + .5 - q; M[y, x] = cl(d + .5); E[y, x] = cl(wide - abs(d) + .5) if (x - 1235) ** 2 + (y - 540) ** 2 < 490 ** 2 else 0.0


def mask(): return np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
def mix(a, z, M, E, col=(255, 255, 255)): return _mix(a, z, M, E, np.array(col, np.float32))


def cut(s, a, z, k, u): return z


def blades(s, a, z, k, u):
    """№4→5: лопасти делают последний рывок и сметают шары, за ними уже зубчатый обод."""
    import s4_blades as X
    M, E = mask(); _sweep(M, E, CX, CY, float(s.A.z["a"][-1]), io(u) * 2 * math.pi / 3 + 1e-6, 3, X.S.astype(np.float64), 1.0, 7.0 * min(1.0, (1 - u) * 5)); return mix(a, z, M, E, (70, 206, 196))


def whirl(s, a, z, k, u):
    """№5→6: шестерня раскручивается, сжимается и становится головой змеи."""
    x, y = s.Z.z["head"][k, :2]; q = fast(u); warp(z, a, 536, CX + (x - CX) * io(u), CY + (y - CY) * io(u), 1 + (10 / 536 - 1) * q, rot=4.2 * q); return z


def hoop(s, a, z, k, u):
    """№7→8: шарик скользит в середину, а большое кольцо накатывается и открывает следующую сцену."""
    from s4_nest import A0, TH
    if s.mem is None: s.mem = np.zeros((H, W), np.float32)
    for q in range(s.k0, k + 1): M, E = mask(); p = s.Z.z["P"][q][0]; _iris(M, E, float(p[0]), float(p[1]), float(p[2]) + TH / 2, 0.0, 0, 0.0, 0.0, False); s.mem = np.maximum(s.mem, M)
    s.k0 = k + 1; x, y = s.A.z["path"][-1]; e = soft(u); r = s.ra + (A0 - s.ra) * e; dot(a, x, y, s.ra * 2.2, (0, 0, 0)); M = np.maximum(s.mem, np.float32(io((u - .45) / .5))); bg = z[int(CY), int(CX + A0 + 30)].copy(); dot(z, CX, CY, A0 + 2, tuple(bg)); o = mix(a, z, M, M * 0); x, y = x + (CX - x) * e, y + (CY - y) * e; shine(o, x, y, r * 2.0, np.array([255., 250, 240]), .22 * (1 - u)); ball(o, x, y, r, (247, 246, 251)); return o


def flip(s, a, z, k, u, edge=(255, 255, 255), rad=498.5):
    """Круг переворачивается, как монета: на обороте — следующая сцена."""
    o = z.copy(); o[:, X0:] = 0; c = math.cos(math.pi * io(u)); q = max(abs(c), .012); w = 26 * math.sqrt(1 - c * c); g = .50 + .50 * abs(c)
    for d in np.linspace(-w / 2, w / 2, 7): _ellipse(o, CX + d, CY, rad * q, rad, np.array(edge, np.float32) * (.42 + .20 * (1 - abs(c))))      # ребро монеты
    warp(o, a if c > 0 else z, rad, CX + (w / 2 if c > 0 else -w / 2), CY, q, 1.0, lum=g); return o


def over(s, a, z, k, u):
    """Обломки уходящей сцены летят поверх следующей и тают; большие части (поршень, планки) уезжают сами — A.gone."""
    i = min(s.A.n - 1, s.i0 + k); s.A.gone = fast(u / .8); o = z.copy(); s.A.draw(o, i, i / FPS); return z + (o - z) * np.float32(1 - io((u - .60) / .38))


def focus(s, a, z, k, u):
    """№11→12: из точки, где все встретились, раскрывается поляна."""
    import s4_focus as X
    x, y = X.FO[np.argmax(X.FO[:, 0])]; M, E = mask(); _iris(M, E, float(x), float(y), 8 + 1240 * fast(u), 0.0, 0, 0.0, 9.0 * (1 - u) + 2, False); return mix(a, z, M, E, (255, 214, 120))


def lift(s, a, z, k, u):
    """№12→13: косилка уезжает вверх, как лифт, снизу приезжает пресс."""
    e = int(round(io(u) * H)); o = z.copy(); o[:, X0:] = 0
    if e < H: o[:H - e, X0:] = a[e:, X0:]
    if e: o[H - e:, X0:] = z[:e, X0:]
    return o


def core(s, a, z, k, u):
    """№14→15: ядро сжалось в раскалённый шарик."""
    x, y = s.Z.z["path"][k, :2]; q = fast(u); g = a * (1 - q) + np.array([255, 70, 80], np.float32) * q * (a.max(2, keepdims=True) > 40); warp(z, g, RI - 1, CX + (x - CX) * io(u), CY + (y - CY) * io(u), 1 + (12 / RI - 1) * q); return z


def slime(s, a, z, k, u):
    """№15→16: слизь расступается от середины — за ней звёзды."""
    M, E = mask(); _iris(M, E, CX, CY, 1.0 + 560 * io(u), .07 * (1 - u) + .015, 9, 5 * u, 15.0 * (1 - u) + 1, False); return mix(a, z, M, E, (150, 246, 220))


def petals(s, a, z, k, u):
    """№16→17: стеклянный шар раскрывается шестнадцатью лепестками."""
    M, E = mask(); _iris(M, E, CX, CY, 1.0 + 640 * soft(u) * u ** .4, .24, 16, 0.0, 4.0, False); return mix(a, z, M, E, (222, 206, 255))


def candy(s, a, z, k, u):
    """№17→18: по цветку один за другим проступают семьсот шариков."""
    p = s.Z.at(k)[0]; d = (p[:, 0] - CX + RI) / (2 * RI); w = np.random.default_rng(18).uniform(0, .16, len(p)); g = np.clip((u - .72 * d - w * .6) / .20, 0, 1); M, E = mask(); _cells(M, p[:, 0].astype(float), p[:, 1].astype(float), 34.0 * g ** .7); o = mix(a, z, np.maximum(M, np.float32(io((u - .86) / .14))), E); return o


def clock(s, a, z, k, u):
    """№18→19: костяшки встают по кругу вслед за стрелкой."""
    M, E = mask(); _sweep(M, E, CX, CY, -math.pi / 2, io(u) * 2 * math.pi + 1e-6, 1, np.zeros(2), 1.0, 3.0 * min(1.0, (1 - u) * 6)); return mix(a, z, M, E)


def slice_(s, a, z, k, u):
    """№19→20: нож прошёл сквозь кадр, половины разъехались."""
    e = int(round(fast(u) * 640)); x = int(CX); o = z
    if e < 1: return a
    o[:, X0:x - e] = a[:, X0 + e:x]; w = W - x - e
    if w > 0: o[:, x + e:] = a[:, x:x + w]
    for q in (x - e, x + e): o[:, max(X0, q - 2):q + 2] = 255 * (1 - .6 * u)
    return o


def rim(s, a, z, k, u):
    """№20→21: пустая доска сворачивается в круг, плитки встают ряд за рядом от края к середине."""
    M, E = mask(); _iris(M, E, CX, CY, 540 * (1 - soft(u)), 0.0, 0, 0.0, 3.0, True); return mix(a * np.float32(1 - io(u * 1.6)), z, M, E * .8)


def pour(s, a, z, k, u):
    """№21→22: зелёное сукно поднимается, как вода."""
    M, E = mask(); _fill(M, E, 1090 - 1120 * io(u), 15.0 * math.sin(math.pi * u) + 1, 8 * u, 4.0); return mix(a, z, M, E, (150, 226, 178))


class Seam:
    """Один стык: cut — миг уходящей сцены, с которого уже идёт следующая; n — сколько кадров длится переход."""
    def __init__(s, A, Z, cut, how, n=20):
        s.A, s.Z, s.how, s.n, s.i0 = A, Z, how, n, int(round(cut * FPS)); s.mem = None; s.k0 = 0
        import s4_clear; s.ra = s4_clear.RA

    def frame(s, k):
        i = min(s.A.n - 1, s.i0 + k); u = (k + 1) / (s.n + 1); a = s.A.frame(i) if s.how is not over else None; z = s.Z.frame(k); left = z[:, :X0].copy(); old = a[:, :X0].copy() if a is not None else s.A.panel(np.zeros((H, W, 3), np.float32), i, i / FPS)[:, :X0]
        o = s.how(s, a, z, k, u); o = o.copy() if o is a else o
        if s.how is not over: o[:, :X0] = left
        o[:, :X0] = np.maximum(o[:, :X0], old * np.float32(1 - io(k / 6))); return o
