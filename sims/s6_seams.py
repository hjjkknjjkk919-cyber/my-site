"""Стыки ролика s2d06: быстрые (0,3–0,4 с), у каждой пары сцен свой — по смыслу кадра, ни один не повторяет стыки s2d04. Без затемнений, чёрных экранов и титров: следующая сцена уже идёт.
Каждый переход — функция (join, a, z, k, u): кадр уходящей сцены, кадр следующей, номер кадра и доля от 0 до 1 → готовый кадр. Надписи меняются отдельно (Seam.frame)."""
import math
import numpy as np
from numba import njit
from s4_fast import CX, CY, FPS, H, W, cl
from s4_seams import X0, _cells, _ellipse, _fill, _iris, _sweep, fast, io, mask, mix, over, soft, warp

Rn = 486.0


@njit(cache=True)
def _shards(M, E, D1, D2, T, u, wide, grow):
    """Осколки: каждый тает к своей середине, когда до него дошла волна. D1, D2 — до ближайшей и второй точки, T — когда начинает."""
    for y in range(M.shape[0]):
        for x in range(712, M.shape[1]):
            g = (u - T[y, x]) * grow; d = (D2[y, x] - D1[y, x]) * .5
            if g <= 0: continue
            M[y, x] = cl(g - d + .5); E[y, x] = cl(wide - abs(g - d) + .5) if (x - 1235) ** 2 + (y - 540) ** 2 < 488 ** 2 else 0.0


def cells(P):
    """Для каждой точки кадра — две ближайшие середины осколков (считается вдвое реже и растягивается)."""
    from scipy.spatial import cKDTree
    y, x = np.mgrid[1:H:2, X0 + 1:W:2]; d, i = cKDTree(P).query(np.c_[x.ravel(), y.ravel()], k=2); up = lambda v: np.repeat(np.repeat(v.reshape(x.shape), 2, 0), 2, 1); D1, D2, I = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32), np.zeros((H, W), np.int64); D1[:, X0:], D2[:, X0:], I[:, X0:] = up(d[:, 0]), up(d[:, 1]), up(i[:, 0]); return D1, D2, I


def shatter(s, a, z, k, u):
    """№3→4: витраж трескается от зажатого шарика, осколки тают."""
    if s.mem is None: r = np.random.default_rng(3); a_ = r.uniform(0, 2 * math.pi, 70); q = 30 + 760 * r.uniform(0, 1, 70) ** .75; P = np.c_[CX + q * np.cos(a_), CY + q * np.sin(a_)]; D1, D2, I = cells(P); t = .46 * q / q.max() + r.uniform(0, .10, 70); s.mem = D1, D2, t[I].astype(np.float32)
    M, E = mask(); _shards(M, E, *s.mem, u, 2.2, 190.0); return mix(a, z, M, E)


def tumble(s, a, z, k, u):
    """№4→5: песочные часы перевернули — на обороте кольцо."""
    o = z.copy(); o[:, X0:] = 0; c = math.cos(math.pi * io(u)); q = max(abs(c), .010); src = a if c > 0 else z; h = int(round(H * q)); y0 = (H - h) // 2; y = np.clip(((np.arange(h) + .5) / q - .5 + (H - h / q) / 2), 0, H - 1.001); i = y.astype(int); f = (y - i)[:, None, None].astype(np.float32); g = np.float32(.45 + .55 * abs(c)); o[y0:y0 + h, X0:] = (src[i, X0:] * (1 - f) + src[i + 1, X0:] * f) * g; return o


def hole(s, a, z, k, u):
    """№5→6: дырка-победительница съедает всё кольцо."""
    M, E = mask(); _iris(M, E, CX, CY, 46 + 1130 * fast(u), 0.0, 0, 0.0, 9.0 * (1 - u) + 2, False); return mix(a, z, M, E, (92, 170, 255))


def spin(s, a, z, k, u):
    """№6→7: алмаз раскрутился, сжался и стал первой шестернёй."""
    x, y = s.Z.z["O"][0]; q = fast(u); warp(z, a, 560, CX + (x - CX) * io(u), CY + (y - CY) * io(u), 1 + (96 / 560 - 1) * q, rot=3.4 * q); return z


@njit(cache=True)
def _apart(o, a, e, R):
    """Три сектора разъезжаются от середины."""
    for m in range(3):
        b = math.radians(-30.0 + 120.0 * m); dx, dy = e * math.cos(b), e * math.sin(b)
        for y in range(o.shape[0]):
            for x in range(712, o.shape[1]):
                X, Y = x + .5 - dx - 1235.0, y + .5 - dy - 540.0; r = math.hypot(X, Y)
                if r > R + 1: continue
                c = (X * math.cos(b) + Y * math.sin(b)); s = -X * math.sin(b) + Y * math.cos(b); d = (c * math.sin(math.pi / 3) - abs(s) * math.cos(math.pi / 3)); v = cl(d + .5) * cl(R - r + .5); i, j = int(math.floor(x - dx)), int(math.floor(y - dy))
                if v <= 0 or i < 712 or j < 0 or i >= o.shape[1] or j >= o.shape[0]: continue
                for q in range(3): o[y, x, q] += (a[j, i, q] - o[y, x, q]) * v


def apart(s, a, z, k, u): _apart(z, a, 1000.0 * fast(u), Rn + 4); return z               # №8→9: три комнаты разъехались


def drain(s, a, z, k, u):
    """№9→10: шары стекли вниз, как вода из ванны."""
    M, E = mask(); _fill(M, E, -30 + 1150 * io(u), 14.0 * math.sin(math.pi * u) + 1, 7 * u, 4.0); M[:, X0:] = 1 - M[:, X0:]; return mix(a, z, M, E, (255, 130, 226))


def static(s, a, z, k, u, q=9):
    """№10→11: кадр рассыпается на помехи — следующая сцена вся из них."""
    if s.mem is None: r = np.random.default_rng(11); n, m = H // q + 1, (W - X0) // q + 1; s.mem = np.repeat(np.repeat(r.random((n, m)) * .82 + .06, q, 0), q, 1)[:H, :W - X0]
    m = (u > s.mem)[..., None]; o = a.copy(); o[:, X0:] = np.where(m, z[:, X0:], a[:, X0:]); return o


def blinds(s, a, z, k, u, n=24):
    """№11→12: строки помех разъезжаются через одну влево и вправо."""
    h = H // n; w = W - X0
    for b in range(n):
        e = int(round(w * fast(min(1.0, max(0.0, u * 1.22 - .22 * abs(b - n / 2) / (n / 2)))))); y = slice(b * h, H if b == n - 1 else (b + 1) * h)
        if e >= w: continue
        if b % 2: z[y, X0 + e:] = a[y, X0:W - e]
        else: z[y, X0:W - e] = a[y, X0 + e:]
    return z


def rotor(s, a, z, k, u):
    """№12→13: лопасти мешалки проходят по кругу, за ними уже перемешанные шары."""
    if s.mem is None:
        import s6_unmix as X
        q = np.asarray(X.blade(0.0)[0]); r = np.hypot(*q.T); g = np.unwrap(np.arctan2(q[:, 1], q[:, 0])); i = np.argsort(r); th = s.Z.z["th"]; s.mem = np.interp(np.arange(520), r[i], g[i]), 1.0 if th[8] > th[0] else -1.0
    g, sg = s.mem; th = float(s.Z.z["th"][k]); M, E = mask(); t = io(u) * 2 * math.pi / 3 + 1e-6; _sweep(M, E, CX, CY, 0.0, t, 3, sg * (g + th) - 0.0 + t * 0, sg, 5.0 * min(1.0, (1 - u) * 5)); return mix(a, z, M, E, (236, 240, 250))


@njit(cache=True)
def _wink(o, h, R):
    """Веки дракона: рубиновая чешуя с золотым краем, как у дракона в сценах; глаз — линза высотой h."""
    for y in range(o.shape[0]):
        for x in range(712, o.shape[1]):
            X, Y = x + .5 - 1235.0, y + .5 - 540.0; r = math.hypot(X, Y)
            if r > R: continue
            e = h * (1 - (X / (R + 30)) ** 2) + (26.0 - 26.0 * min(1.0, h / 90.0)) * ((X / R) ** 2 - .4); d = abs(Y + (0 if h > 60 else (60 - h) * .5 * (1 - (X / R) ** 2) * -1)) - e; v = cl(d + .5) * cl(R - r + .5)
            if v <= 0: continue
            if d <= 11: g = .74 + .26 * d / 11; c = (255 * g, 204 * g, 88 * g)
            elif d <= 15: c = (34.0, 4.0, 26.0)
            else: i = int((d - 15) / 32); f = (d - 15) / 32 - i; w = X / 46 + .5 * (i & 1); w = 2 * (w - math.floor(w)) - 1; f = math.exp(-((f - .92 * math.sqrt(max(0.0, 1 - w * w))) / .07) ** 2) * .55; g = (.62 + .42 * cl(d / 360.0)) * (1 - f); c = (226 * g + 255 * f, 30 * g + 204 * f, 44 * g + 88 * f)
            for q in range(3): o[y, x, q] += (c[q] - o[y, x, q]) * v


def wink(s, a, z, k, u):
    """№13→14: глаз дракона моргнул — и в кругу уже следующая сцена."""
    o = a.copy() if u < .5 else z; _wink(o, Rn * 1.16 * (1 - io(u * 2) if u < .5 else io(u * 2 - 1)), Rn - 4); return o


def curl(s, a, z, k, u):
    """№14→15: длинный дракон свернулся в одну клетку."""
    q = fast(u); warp(z, a, 500, CX, CY, 1 + (9 / 500 - 1) * q, rot=-5.6 * q); return z


def shove(s, a, z, k, u):
    """№15→16: следующая сцена въезжает справа и выталкивает прежнюю, как брусок."""
    w = W - X0; e = int(round(io(u) * w)); o = z.copy(); o[:, X0:W - e] = a[:, X0 + e:] if e < w else o[:, X0:W - e]
    if e: o[:, W - e:] = z[:, X0:X0 + e]
    return o


def fold(s, a, z, k, u):
    """№16→17: четыре дорожки складываются каждая в свою линию."""
    h = H // 4; e = fast(u) * (h / 2 + 3)
    for b in range(4): y0, y1 = int(round(b * h + e)), int(round((b + 1) * h - e)); (z.__setitem__((slice(y0, y1), slice(X0, W)), a[y0:y1, X0:]), z.__setitem__((slice(max(0, y0 - 2), y0 + 2), slice(X0, W)), 255), z.__setitem__((slice(y1 - 2, y1 + 2), slice(X0, W)), 255)) if y1 - y0 > 3 else None
    return z


def bud(s, a, z, k, u):
    """№17→18: подсолнух закрывается, лепестки сходятся к середине."""
    M, E = mask(); _iris(M, E, CX, CY, 620 * (1 - soft(u)), .075, 34, 2.2 * u, 7.0, True); return mix(a, z, M, E, (255, 200, 40))


def dozen(s, a, z, k, u):
    """№18→19: двенадцать номеров раздуваются, пока не займут всё."""
    p, r, _ = s.Z.at(0); M, E = mask(); _cells(M, p[:, 0].astype(float), p[:, 1].astype(float), np.full(len(p), 40 + 760 * fast(u))); return mix(a, z, M, E)


def pop(s, a, z, k, u):
    """№19→20: проигравший шар лопнул, и круг разошёлся по кадру."""
    if s.mem is None: p, r, _ = s.A.at(s.A.n - 1); q = int(np.hypot(p[:, 0] - 1205, p[:, 1] - 540).argmin()); s.mem = float(p[q, 0]), float(p[q, 1]), float(r[q])      # внутри остался один — он и проиграл
    x, y, r = s.mem; M, E = mask(); _iris(M, E, x, y, r + 1240 * fast(u), .03 * (1 - u), 12, 0.0, 10.0 * (1 - u) + 2, False); return mix(a, z, M, E, (255, 150, 190))


def drop(s, a, z, k, u):
    """№21→22: круг с шарами проваливается, сверху приезжает трасса."""
    e = int(round(io(u) * H)); o = z.copy(); o[:, X0:] = 0
    if e < H: o[e:, X0:] = a[:H - e, X0:]
    if e: o[:e, X0:] = z[H - e:, X0:]
    return o


@njit(cache=True)
def _flag(o, a, z, u, Q):
    """Финишный флаг: по диагонали бежит волна клеток — чёрных и белых; каждая выросла, закрыла старое и открыла новое."""
    n = o.shape[1] // Q + o.shape[0] // Q
    for y in range(o.shape[0]):
        for x in range(712, o.shape[1]):
            i, j = (x - 712) // Q, y // Q; p = min(1.0, max(0.0, (u - .58 * (i + j) / n) / .42)); w = max(abs((x - 712 + .5) % Q - Q / 2), abs((y + .5) % Q - Q / 2)); c = 250.0 if (i + j) % 2 else 14.0; v = cl(Q * min(p, 1 - p) * 1.02 - w + .5)
            for q in range(3): s = z[y, x, q] if p >= .5 else a[y, x, q]; o[y, x, q] = s + (c - s) * v


def flag(s, a, z, k, u): o = z.copy(); _flag(o, a, z, u, 90); return o                   # №22→23


def hexes(s, a, z, k, u):
    """№23→24: плитки земли исчезают от середины к краю."""
    if s.mem is None: import s6_land as X; w, h = X.S6 * math.sqrt(3), X.S6 * 1.5; P = np.array([(CX + (i + (j % 2) * .5) * w, CY + j * h) for j in range(-42, 43) for i in range(-24, 25)]); D1, D2, I = cells(P); t = .70 * np.hypot(P[:, 0] - CX, P[:, 1] - CY) / 900 + np.random.default_rng(5).uniform(0, .16, len(P)); s.mem = D1, D2, t[I].astype(np.float32)
    M, E = mask(); _shards(M, E, *s.mem, u, 1.2, 62.0); return mix(a, z, M, E)


def thaw(s, a, z, k, u):
    """№24→25: снежинка тает от кончиков к середине, под ней уже ветка."""
    F = s.A.F; w = len(F); x0, y0 = int(CX - w / 2), int(CY - w / 2); L = float(s.A.z["S"][-1]); t = L * (1 - soft(u * .985)) ** 1.15; m = np.zeros((H, W), np.float32); m[y0:y0 + w, x0:x0 + w] = np.clip((t - F) / s.A.Q + .5, 0, 1) if u < .97 else 0; m = m[..., None]; r = np.zeros((H, W), np.float32); r[y0:y0 + w, x0:x0 + w] = np.clip((L + 1 - F) / s.A.Q + .5, 0, 1); b = np.maximum(z, a * (1 - r[..., None]) * np.float32(1 - io(u * 1.5))); return b + (a - b) * m


class Seam:
    """Один стык: cut — миг уходящей сцены, с которого уже идёт следующая; n — сколько кадров длится переход."""
    def __init__(s, A, Z, cut, how, n=20): s.A, s.Z, s.how, s.n, s.i0 = A, Z, how, n, int(round(cut * FPS)); s.mem = None; s.k0 = 0

    def frame(s, k):
        i = min(s.A.n - 1, s.i0 + k); u = (k + 1) / (s.n + 1); a = s.A.frame(i) if s.how is not over else None; z = s.Z.frame(k); left = z[:, :X0].copy(); old = a[:, :X0].copy() if a is not None else s.A.panel(np.zeros((H, W, 3), np.float32), i, i / FPS)[:, :X0]
        o = s.how(s, a, z, k, u); o = o.copy() if o is a else o
        if s.how is not over: o[:, :X0] = left
        o[:, :X0] = np.maximum(o[:, :X0], old * np.float32(1 - io(k / 6))); return o
