"""Стыки ролика s2d07: быстрые (0,3–0,5 с), у каждой пары сцен свой — по смыслу кадра, ни один не повторяет s2d04 и s2d06. Без затемнений, чёрных экранов и титров: следующая сцена уже идёт.
Переход — функция (join, a, z, k, u): кадр уходящей сцены, кадр следующей (во всю ширину, вместе с надписью), номер кадра и доля от 0 до 1 → готовый кадр. Для OVER_TEXT (предмет улетает из кадра) надписи кладёт сам Seam: старая гаснет за 6 кадров."""
import math
import cv2
import numpy as np
from numba import njit, prange
from s4_fast import CX, CY, FPS, H, W, cl, dot
from s4_seams import warp

HX = 745


def io(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def fast(u): u = min(1.0, max(0.0, u)); return u ** 2.2
def soft(u): u = min(1.0, max(0.0, u)); return 1 - (1 - u) ** 2.4


class Seam:
    """cut — миг уходящей сцены, с которого уже идёт следующая; n — сколько кадров длится переход."""
    def __init__(s, A, Z, cut, how, n=24): s.A, s.Z, s.how, s.n, s.i0 = A, Z, how, n, int(round(cut * FPS)); s.mem = None

    def frame(s, k):
        i = min(s.A.n - 1, s.i0 + k); u = (k + 1) / (s.n + 1)
        if s.how not in OVER_TEXT: a = s.A.frame(i); o = s.how(s, a, s.Z.frame(k), k, u); return np.clip(o, 0, 255)      # переход несёт кадр вместе с надписью: колесо стирает и её
        a, z = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 3), np.float32); s.A.draw(a, i, i / FPS); p = s.A.panel(np.zeros((H, W, 3), np.float32), i, i / FPS)[:, :HX]
        s.Z.draw(z, k, k / FPS); o = s.how(s, a, z, k, u); o = o.copy() if o is a else o; o = s.Z.panel(o, k, k / FPS); o[:, :HX] = np.maximum(o[:, :HX], p * np.float32(1 - io(k / 6))); return np.clip(o, 0, 255)


@njit(cache=True, parallel=True)
def blend(a, z, M, E, col):
    """Где M = 1 — следующая сцена; E — свет на границе."""
    o = np.empty_like(a)
    for y in prange(a.shape[0]):
        for x in range(a.shape[1]):
            m, e = M[y, x], E[y, x]
            for c in range(3): v = a[y, x, c] + (z[y, x, c] - a[y, x, c]) * m; o[y, x, c] = v + (col[c] - v) * e
    return o


def mix(a, z, M, E=None, col=(255, 255, 255)): return blend(a, z, M.astype(np.float32), np.zeros((H, W), np.float32) if E is None else E.astype(np.float32), np.array(col, np.float32))
def poly(P): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.asarray(q, float) * 16).astype(np.int32) for q in P], 255, cv2.LINE_AA, 4); return m.astype(np.float32) / 255
def edge(P, w): m = np.zeros((H, W), np.uint8); cv2.polylines(m, [np.round(np.asarray(q, float) * 16).astype(np.int32) for q in P], True, 255, int(max(1, round(w))), cv2.LINE_AA, 4); return m.astype(np.float32) / 255
def lay(o, rgba, x, y):
    """Картинка с прозрачностью (цвет уже умножен) на целое место, с обрезкой по кадру."""
    h, w = rgba.shape[:2]; x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 > x0 and y1 > y0: q = rgba[y0 - y:y1 - y, x0 - x:x1 - x]; v = o[y0:y1, x0:x1]; v *= 1 - q[..., 3:]; v += q[..., :3] * 255
    return o


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); XX += .5; YY += .5


# ---------------- 1→2: рыба захлопнула пасть прямо на экране ----------------
def jaws_():
    """Две челюсти во всю ширину: бурая шкура, красная десна, длинные кривые зубы-ножи — как у героя."""
    from PIL import Image, ImageDraw
    g = np.random.default_rng(8); q = 2; o = []
    for up in (1, 0):
        h = 960; im = Image.new("RGBA", (W * q, h * q), (0, 0, 0, 0)); d = ImageDraw.Draw(im); xs = np.linspace(-40, W + 40, 90); base = 560 + 46 * np.cos((xs - W / 2) / W * math.pi) + 6 * np.sin(xs / 37); P = lambda a: [(float(x) * q, float(y) * q) for x, y in a]
        n = 13; at = np.linspace(-30, W + 30, n) + g.uniform(-26, 26, n) + (0 if up else 70)
        for far in (1, 0):
            for x in at + (62 if far else 0):
                b = float(np.interp(x, xs, base)) - 34; L = g.uniform(150, 250) * (.62 if far else 1); w = L * g.uniform(.17, .23); l = g.uniform(-.24, .24); c = np.array([x, b]); t = c + (l * L, L); m = c + (l * L * .42 + (10 if l > 0 else -10), L * .55); u = np.linspace(0, 1, 16)[:, None]; bz = lambda p0, p1, p2: p0 * (1 - u) ** 2 + 2 * p1 * u * (1 - u) + p2 * u * u
                lft, rgt = bz(c - (w, 0), m - (w * .62, 0), t), bz(c + (w, 0), m + (w * .62, 0), t); body = np.vstack([lft, rgt[::-1]]); d.polygon(P(body), fill=(206, 192, 158, 255) if far else (246, 236, 208, 255)); sh = bz(c + (w * .15, 0), m + (w * .20, 0), t); d.polygon(P(np.vstack([sh, rgt[::-1]])), fill=(168, 150, 116, 255) if far else (208, 190, 150, 255)); d.line(P(np.vstack([body, body[:2]])), fill=(16, 10, 10, 255), width=5 * q, joint="curve"); d.line(P(bz(c - (w * .42, 0), m - (w * .22, 0), t)[:11]), fill=(255, 252, 238, 255), width=3 * q)
        d.polygon(P(np.vstack([np.c_[xs, base], [(W + 40, -20), (-40, -20)]])), fill=(150, 40, 44, 255)); d.line(P(np.c_[xs, base]), fill=(16, 10, 10, 255), width=6 * q, joint="curve"); lip = base - 52 + 9 * np.sin(xs / 23)
        d.polygon(P(np.vstack([np.c_[xs, lip], [(W + 40, -20), (-40, -20)]])), fill=(112, 70, 40, 255)); d.line(P(np.c_[xs, lip]), fill=(16, 10, 10, 255), width=7 * q, joint="curve"); d.polygon(P(np.vstack([np.c_[xs, lip - 150 + 24 * np.sin(xs / 90)], [(W + 40, -20), (-40, -20)]])), fill=(84, 50, 30, 255))
        for _ in range(150): x, y = g.uniform(0, W), g.uniform(10, 470); r = g.uniform(3, 15); d.ellipse([(x - r) * q, (y - r * .7) * q, (x + r) * q, (y + r * .7) * q], fill=(62, 36, 24, 255) if g.random() < .6 else (146, 98, 58, 255))
        for x in np.linspace(20, W - 20, 17) + g.uniform(-30, 30, 17): b = float(np.interp(x, xs, lip)) - 26; s_ = g.uniform(16, 30); d.polygon(P([(x - s_ * .6, b), (x + g.uniform(-8, 8), b - s_ * 2.1), (x + s_ * .6, b)]), fill=(150, 104, 62, 255), outline=(16, 10, 10, 255))
        a = np.asarray(im.resize((W, h), Image.LANCZOS), np.float32) / 255; a[..., :3] *= a[..., 3:]; o.append(a if up else a[::-1].copy())
    return o


def chomp(s, a, z, k, u):
    if s.mem is None: s.mem = jaws_()
    c = fast(u / .40) if u < .40 else 1.0 if u < .52 else 1 - io((u - .52) / .48) ** 1.3; o = (a if u < .46 else z) * np.float32(1 - max(0.0, c - .45) / .55); sh = 7 * math.sin(k * 2.4) * math.exp(-max(0, u - .40) * 14) if u > .40 else 0; d = (1 - c) * 850
    lay(o, s.mem[1], 0, H - 960 + 150 + d + sh); return lay(o, s.mem[0], 0, -150 - d + sh)


# ---------------- 2→3: лягушка проглотила Землю ----------------
def swallow(s, a, z, k, u):
    q = io(u / .86); x, y = 1336.0, 905.0; tx = 1317 + (x - 1317) * q; ty = 537 + (y - 537) * q ** 1.5 - 120 * math.sin(math.pi * q); s.Z.gulp = 2 if u < .84 else 0; s.Z.puff = 0.0 if u < .84 else .055 * math.sin((u - .84) / .16 * math.pi); z[:] = 0; s.Z.draw(z, k, k / FPS)
    if u < .86: g = 1 + (.030 - 1) * fast(u / .86) ** .55; L = np.zeros_like(z); warp(L, a, 590, tx, ty, g, rot=1.6 * q, at=(1317.0, 537.0)); m = np.clip(103 * g - np.hypot(XX - tx, YY - ty) + .5, 0, 1)[..., None]; z = np.maximum(z, L) * (1 - m) + L * m
    return z


# ---------------- 3→4: колесо монстр-трака прокатилось по экрану ----------------
def wheel(s, a, z, k, u):
    if s.mem is None: import s7_truck; t = s7_truck.tyre(600)[0]; s.mem = cv2.resize(t, (1160, 1160), interpolation=cv2.INTER_CUBIC)
    x = -640 + (W + 1300) * (.30 * u + .70 * io(u)); m = np.clip(x - XX, 0, 1); o = mix(a, z, m); g = math.degrees((x + 640) / 580); M = cv2.getRotationMatrix2D((580, 580), -g, 1.0); t = np.clip(cv2.warpAffine(s.mem, M, (1160, 1160), flags=cv2.INTER_LINEAR), 0, 1); return lay(o, t, x - 580, 540 - 580 + 3 * math.sin(k * 1.9))


# ---------------- 4→5: пустыню закрутило в галактику ----------------
@njit(cache=True, parallel=True)
def _twirl(o, a, z, cx, cy, tw, far, dim, R, soft_):
    for y in prange(o.shape[0]):
        for x in range(o.shape[1]):
            dx, dy = x + .5 - cx, y + .5 - cy; r = math.hypot(dx, dy); g = tw * math.exp(-r / 430.0); c, s = math.cos(g), math.sin(g); f = 1 + far * math.exp(-r / 700.0); X, Y = cx + (dx * c - dy * s) * f - .5, cy + (dx * s + dy * c) * f - .5; i, j = int(math.floor(X)), int(math.floor(Y)); m = cl((R - r) / soft_ + .5); m = m * m * (3 - 2 * m)
            for q in range(3):
                v = 0.0
                if 0 <= i < o.shape[1] - 1 and 0 <= j < o.shape[0] - 1: fx, fy = X - i, Y - j; v = ((a[j, i, q] * (1 - fx) + a[j, i + 1, q] * fx) * (1 - fy) + (a[j + 1, i, q] * (1 - fx) + a[j + 1, i + 1, q] * fx) * fy) * dim
                o[y, x, q] = v * (1 - m) + z[y, x, q] * m


def twirl(s, a, z, k, u): o = np.empty_like(a); _twirl(o, a, z, 1340.0, 540.0, 8.5 * fast(u), 2.6 * fast(u), 1 - .55 * u, -260 + 1900 * fast((u - .22) / .78), 420.0); return o


# ---------------- 5→6: звезда с флага раскрылась из ядра галактики ----------------
def star_(cx, cy, R, rot, q=.40): t = rot - math.pi / 2 + np.arange(10) * math.pi / 5; r = np.where(np.arange(10) % 2, R * q, R); return np.c_[cx + r * np.cos(t), cy + r * np.sin(t)]
def star(s, a, z, k, u):
    R = 16 + 3300 * fast(u) ** 1.15; x, y = 1375 - 60 * u, 524.0; g = .9 * (1 - soft(u)); o = a
    for w, c in ((1.34, (214, 38, 52)), (1.20, (250, 250, 250)), (1.08, (36, 72, 190))): P = [star_(x, y, R * w + 26 * w, g)]; o = mix(o, np.full_like(a, np.array(c, np.float32)), poly(P))
    P = [star_(x, y, R, g)]; return mix(o, z, poly(P), edge(P, 6 * (1 - u) + 1))


# ---------------- 6→7: старую карту свернули в свиток ----------------
@njit(cache=True, parallel=True)
def _scroll(o, a, z, xr, r):
    for y in prange(o.shape[0]):
        for x in range(o.shape[1]):
            d = (x + .5 - xr) / r
            for q in range(3):
                if d >= 1: o[y, x, q] = z[y, x, q] * (1 - .55 * math.exp(-(d - 1) * r / 26))
                elif d <= -1: o[y, x, q] = a[y, x, q] * (1 - .60 * math.exp((d + 1) * r / 34))
                else:
                    s = math.asin(d); g = .34 + .66 * math.cos(s - .5) ** 1.2 if math.cos(s - .5) > 0 else .34; X = int(xr - r * (s + math.pi / 2) * 1.0); b = 0.0
                    if 0 <= X < o.shape[1]: b = a[y, X, q] * .22
                    p = (228.0, 194.0, 132.0)[q]; e = abs(((y * .013 + x * .004) % 1) - .5); o[y, x, q] = min(255.0, (p * (.93 + .14 * e) + b) * g)


def scroll(s, a, z, k, u): o = np.empty_like(a); e = .25 * u + .75 * io(u); _scroll(o, a, z, W + 110 - (W + 260) * e, 46.0 + 26 * e); return o


# ---------------- 7→8: расходятся тысяча колец ----------------
def rings(s, a, z, k, u, p=58.0):
    r = np.hypot(XX - CX, YY - CY); q = np.clip((u * 1.75 - r / 1500) / .62, 0, 1); q = q * q * (3 - 2 * q); f = (r / p) % 1; d = (q - np.abs(f - .5) * 2) * p / 2; return mix(a, z, np.clip(d + .5, 0, 1), np.clip(2.0 - np.abs(d), 0, 1) * ((q > .01) & (q < .985)), (110, 226, 255))


# ---------------- 8→9: рисунок одной линией распустили, как вязание ----------------
def unravel(s, a, z, k, u, h=40):
    n = H // h; p = n * (.22 * u + .78 * io(u)); o = z.copy(); j0 = int(p); f = p - j0
    for j in range(n):                                                         # снизу вверх, змейкой
        y0, y1 = H - (j + 1) * h, H - j * h
        if j > j0: o[y0:y1] = a[y0:y1]
        elif j == j0: x = int(round(W * f)); (o[y0:y1].__setitem__((slice(None), slice(x, None)), a[y0:y1, x:]) if j % 2 == 0 else o[y0:y1].__setitem__((slice(None), slice(None, W - x)), a[y0:y1, :W - x]))
    y = H - (j0 + .5) * h; x = W * f if j0 % 2 == 0 else W * (1 - f); T = []
    for q in range(1, 9): e = y + h * (q - .4) * 1.0; T.append((x + (90 + 34 * q) * math.sin(q * 1.9 + k * .8) * min(1, q / 3), min(H + 60.0, e + 14 * q)))
    P = np.array([(x, y)] + T); c = np.vstack([P[:1], (P[:-1] + P[1:]) / 2, P[-1:]]); m = np.zeros((H, W), np.uint8); cv2.polylines(m, [np.round(c * 16).astype(np.int32)], False, 255, 6, cv2.LINE_AA, 4); m = m.astype(np.float32)[..., None] / 255; o = o * (1 - m) + np.array((255, 176, 72), np.float32) * m; dot(o, x, y, 9, (255, 236, 190)); return o


# ---------------- 9→10: метеор распорол небо ----------------
@njit(cache=True, parallel=True)
def _slash(o, a, z, px, py, tx, ty, head, L, u):
    nx, ny = -ty, tx
    for y in prange(o.shape[0]):
        for x in range(o.shape[1]):
            dx, dy = x + .5 - px, y + .5 - py; s = (dx * tx + dy * ty) / L; d = dx * nx + dy * ny; g = (head - s); w = 0.0
            if g > 0: q = min(1.0, g / 1.15); w = 1500.0 * q ** 2.3 + 5.0 * min(1.0, g * 9)
            if abs(d) < w:
                e = math.exp(-(w - abs(d)) / 9.0) * (1 - min(1.0, g / .9))
                for q in range(3): v = z[y, x, q]; o[y, x, q] = v + ((255.0, 150.0, 40.0)[q] - v) * e
            else:
                sg = 1.0 if d > 0 else -1.0; X, Y = int(x - nx * w * sg), int(y - ny * w * sg); e = math.exp(-(abs(d) - w) / 5.0) if g > 0 else 0.0; e *= 1 - min(1.0, max(0.0, g) / .7)
                for q in range(3): v = a[Y, X, q] if 0 <= X < o.shape[1] and 0 <= Y < o.shape[0] else 0.0; o[y, x, q] = v + ((255.0, 226.0, 150.0)[q] - v) * e


def meteor(s, a, z, k, u):
    p0, p1 = np.array([2010.0, -140.0]), np.array([470.0, 1220.0]); L = float(np.hypot(*(p1 - p0))); t = (p1 - p0) / L; h = u * 2.15; o = np.empty_like(a); _slash(o, a, z, *p0, *t, h, L, u); c = p0 + t * L * h
    if h < 1.1:
        for q in range(26, -1, -1): e = c - t * q * 17; dot(o, *e, 34 * (1 - q / 27) + 3, (255, 90 + 140 * (1 - q / 26), 30 + 170 * (1 - q / 26) ** 2), .55 * (1 - q / 27) ** .6)
        dot(o, *c, 27, (255, 246, 214))
    return o


# ---------------- 10→11: петля горок катится и становится барабаном ----------------
def rollin(s, a, z, k, u):
    q = io(u); o = a * np.float32(1 - io(u * 1.7)); x0, y0 = 1485.0, 763.0; e = .50 + .50 * q; return _in(o, z, 540.0, x0 + (CX - x0) * q, y0 + (CY - y0) * q - 60 * math.sin(math.pi * q), e, -2 * math.pi * (1 - q), min(1.0, u * 6))
def _in(o, z, rad, tx, ty, k, rot, al): warp(o, z, rad, tx, ty, k, rot=rot, al=al); return o


# ---------------- 11→12: барабан сплющило, как пружину ----------------
@njit(cache=True, parallel=True)
def _squash(o, a, h, y1, wide, cx, gl):
    top = y1 - h
    for y in prange(max(0, int(top) - 1), min(o.shape[0], int(y1) + 1)):
        v = (y + .5 - top) / h
        if v <= 0 or v >= 1: continue
        Y = v * a.shape[0] - .5; j = min(max(int(math.floor(Y)), 0), a.shape[0] - 2); f = Y - j
        for x in range(o.shape[1]):
            X = cx + (x + .5 - cx) / wide - .5; i = int(math.floor(X)); g = X - i
            if i < 0 or i >= a.shape[1] - 1: continue
            for q in range(3): p = ((a[j, i, q] * (1 - g) + a[j, i + 1, q] * g) * (1 - f) + (a[j + 1, i, q] * (1 - g) + a[j + 1, i + 1, q] * g) * f) * gl; o[y, x, q] = max(o[y, x, q], p)


def squash(s, a, z, k, u):
    h = 1 - .93 * (1 - (1 - min(1, u / .62)) ** 2.0) if u < .62 else .07 + .16 * math.sin((u - .62) / .20 * math.pi) if u < .82 else .07 * (1 - (u - .82) / .18); o = z.copy()
    if h > .004: _squash(o, a, H * h, 1068.0, 1 + .10 * (1 - h), CX, 1.0 if u < .82 else (1 - u) / .18)
    return o


# ---------------- 12→13: всё рассыпалось в песок ----------------
@njit(cache=True)
def _crumble(o, a, T, VX, u, c):
    for j in range(a.shape[0] // c - 1, -1, -1):
        for i in range(a.shape[1] // c):
            t = u - T[j, i]; y, x = j * c, i * c
            if t > 0: y = int(y + 2600.0 * t * t); x = int(x + VX[j, i] * t); s = max(2, int(c * (1 - .9 * t)))
            else: s = c
            for q in range(s):
                Y = y + q
                if Y >= o.shape[0]: break
                for p in range(s):
                    X = x + p
                    if 0 <= X < o.shape[1]:
                        b = a[j * c + q, i * c + p, 0] + a[j * c + q, i * c + p, 1] + a[j * c + q, i * c + p, 2]
                        if t <= 0 or b > 24:
                            for e in range(3): o[Y, X, e] = a[j * c + q, i * c + p, e]


def crumble(s, a, z, k, u, c=6):
    if s.mem is None: g = np.random.default_rng(12); n, m = H // c, W // c; y = np.linspace(0, 1, n)[:, None]; s.mem = (.02 + .40 * (1 - y) ** 1.2 + g.uniform(0, .20, (n, m))).astype(np.float32), g.normal(0, 150, (n, m)).astype(np.float32)
    o = z.copy(); _crumble(o, a, *s.mem, u, c); return o


# ---------------- 13→14: хамелеон утянул мандалу языком ----------------
def tongue(s, a, z, k, u):
    import s7_cham as X
    from s4_kit import ease                                                     # noqa: F401
    from s7_kit import line
    m = np.asarray(X.LIP, float) + (-6, 8); c = np.array([CX, CY]); v = soft(u / .26) if u < .26 else 1.0; q = fast((u - .30) / .62) if u > .30 else 0.0; p = c + (m - c) * q; r = 1 + (.020 - 1) * q ** .62; o = z if q >= 1 else z * np.float32(io(u / .30)); q < 1 and warp(o, a, 520, p[0], p[1], r * (1 - .05 * math.sin(min(1, max(0, (u - .24) / .10)) * math.pi)), rot=.5 * q)
    if q < 1: t = m + (c - m) * v if u < .30 else p; w = np.linspace(0, 1, 30); P = m + np.outer(w, t - m) + np.c_[0 * w, 26 * np.sin(np.pi * w) * math.sin(k * 1.1) * (1 - q)]; line(o, P, 34, (92, 16, 36)); line(o, P, 26, (236, 112, 138)); line(o, P + (0, -6), 6, (255, 196, 206), .85); [dot(o, t[0], t[1], e, col) for e, col in ((36, (92, 16, 36)), (30, (240, 124, 148)))]; dot(o, t[0] - 9, t[1] - 10, 9, (255, 214, 222))
    return o


# ---------------- 14→15: дёрнули струны ----------------
def harp(s, a, z, k, u, n=30):
    M = np.zeros((H, W), np.float32); E = np.zeros((H, W), np.float32); b = W / n; y = YY[:, 0]; w0 = np.sin(np.pi * y / H)
    for j in range(n):
        t = u * 1.5 - j / n * .62; q = io(t / .42); x0 = j * b; am = 17 * math.exp(-max(0, t) * 5) * math.sin(t * 60) * (t > 0); c = x0 + am * w0; e = c + (b + 1) * q; lo = np.floor(np.minimum(c, e)).astype(int)
        if q <= 0: continue
        xs = np.arange(int(x0 - 20), int(x0 + b + 22)); xs = xs[(xs >= 0) & (xs < W)]; X = xs[None] + .5; M[:, xs] = np.maximum(M[:, xs], np.clip(X - c[:, None] + .5, 0, 1) * np.clip((x0 + b if q >= 1 else e[:, None]) - X + .5, 0, 1)); q < 1 and E.__setitem__((slice(None), xs), np.maximum(E[:, xs], np.clip(2.4 - np.abs(X - e[:, None]), 0, 1)))
    return mix(a, z, M, E * .9, (190, 120, 255))


# ---------------- 15→16: косяк рыб проплыл через экран ----------------
def shoal(s, a, z, k, u):
    if s.mem is None: g = np.random.default_rng(15); n = 330; s.mem = np.c_[g.uniform(0, 330, n), g.uniform(-20, H + 20, n), g.uniform(30, 62, n), g.uniform(0, 6.28, n), g.uniform(0, 1, n)]
    x = W + 420 - (W + 900) * (.35 * u + .65 * io(u)); y = YY[:, 0]; fr = x + 60 * np.sin(y / 150 + 3 * u); o = mix(a, z, np.clip(XX - fr[:, None], 0, 1)); f = s.mem; F, c = [], []
    from s4_fast import hue_rgb as hue
    order = np.argsort(f[:, 2])
    for q in order:
        d, yy, L, ph, h = f[q]; X = np.interp(yy, y, fr) + d - 165; w = 5 * math.sin(k * 1.1 + ph); yy = yy + 6 * math.sin(k * .3 + ph); P = np.array([(-.50, 0), (-.30, -.17), (.05, -.20), (.30, -.05), (.52, -.19), (.45, 0), (.52, .19), (.30, .05), (.05, .20), (-.30, .17)]) * L; P[4:7, 1] += w; P = np.round((P + (X, yy)) * 16).astype(np.int32); C = tuple(float(v) for v in np.asarray(hue((.52 + .42 * h) % 1)) * (.62 + .38 * (L - 30) / 32)); cv2.fillPoly(o, [P], C, cv2.LINE_AA, 4); cv2.circle(o, (int((X - .33 * L) * 16), int((yy - .05 * L) * 16)), int(2.0 * 16), (12.0, 16.0, 26.0), -1, cv2.LINE_AA, 4)
    return o


# ---------------- 16→17: капли туши расплылись ----------------
def ink(s, a, z, k, u):
    if s.mem is None: g = np.random.default_rng(16); n = 11; P = np.array([(1235, 540), (820, 260), (1650, 250), (860, 860), (1700, 850), (1260, 90), (1230, 1010), (300, 300), (420, 800), (1880, 540), (60, 560)], float)[:n]; T = np.r_[0, .06 + .30 * g.random(n - 1)]; s.mem = [(np.hypot(XX - x, YY - y) - 20 * np.sin(np.arctan2(YY - y, XX - x) * 5 + 2 * i) - 11 * np.sin(np.arctan2(YY - y, XX - x) * 9 - i), float(t)) for i, ((x, y), t) in enumerate(zip(P, T))]
    d = np.full((H, W), 1e6, np.float32)
    for r, t in s.mem: v = max(0.0, u - t); (v > 0) and np.minimum(d, r - 1100 * (v / .62) ** 1.25 - 12, out=d)
    o = a
    for w, c in ((74, (238, 190, 74)), (52, (18, 126, 150)), (30, (22, 44, 132))): o = mix(o, np.full_like(a, np.array(c, np.float32)), np.clip(w * min(1, .3 + u * 2) - d, 0, 1))
    return mix(o, z, np.clip(-d, 0, 1))


# ---------------- 17→18: кадр повалился, как кегли ----------------
def topple(s, a, z, k, u, n=11):
    o = z.copy(); b = W / n
    for j in range(n - 1, -1, -1):
        t = u * 1.55 - .55 * (n - 1 - j) / (n - 1) * 1.0
        if t >= 1: continue
        g = max(0.0, t); g = 98 * g * g; x0, x1 = j * b, (j + 1) * b
        if g <= 0: o[:, int(round(x0)):int(round(x1))] = a[:, int(round(x0)):int(round(x1))]; continue
        x, y = x1, H + 6.0; M = cv2.getRotationMatrix2D((x, y), -g, 1.0); i0, i1 = int(round(x0)), int(round(x1)); c = np.zeros((H, i1 - i0 + 4, 4), np.float32); c[:, 2:-2, :3] = a[:, i0:i1]; c[:, 2:-2, 3] = 1.0; M[:, 2] += M[:, :2] @ np.array([i0 - 2.0, 0.0]); q = cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_LINEAR); m = q[..., 3:]; o *= 1 - m; o += q[..., :3] * np.float32(1 - .35 * min(1, g / 80))
    return o


# ---------------- 18→19: светофор: красный, жёлтый, зелёный — поехали ----------------
def lights(s, a, z, k, u):
    X, Y = 1235.0, (250.0, 540.0, 830.0); R = 118.0; o = a * np.float32(1 - .78 * io(u / .16)); on = 0 if u < .24 else 1 if u < .42 else 2; h = io(u / .12); q = np.maximum(np.abs(XX - X) - 60, 0); d = np.hypot(q, np.maximum(np.abs(YY - 540) - 340, 0)) - 110 * h
    if u < .92: m = np.clip(-d, 0, 1)[..., None] * (u > 0); o = o * (1 - m) + np.array((34, 36, 44), np.float32) * m; e = np.clip(3.5 - np.abs(d), 0, 1)[..., None]; o = o * (1 - e) + np.array((96, 100, 116), np.float32) * e
    o = o.astype(np.float32)
    for j, c in enumerate(((255, 62, 58), (255, 206, 52), (70, 232, 110))): dot(o, X, Y[j], R * h, tuple(v * (1.0 if j == on else .20) for v in c)); (j == on) and dot(o, X - 34, Y[j] - 38, 22 * h, (255, 255, 255), .55)
    if u > .46: r = R + 1700 * fast((u - .46) / .54); d = np.hypot(XX - X, YY - Y[2]); o = mix(o, z, np.clip(r - d, 0, 1), np.clip(9 - np.abs(d - r), 0, 1), (70, 232, 110))
    return o


# ---------------- 19→20: дворник провёл по стеклу ----------------
def wiper(s, a, z, k, u):
    if s.mem is None: g = np.random.default_rng(19); s.mem = g.uniform((0, 0, 3, 0), (W, H, 11, 1), (150, 4))
    x0, y0 = 960.0, 1330.0; g = math.radians(-196 + 212 * io(u)); t = np.arctan2(YY - y0, XX - x0); r = np.hypot(XX - x0, YY - y0); d = (g - t) * r; o = mix(a, z, np.clip(d, 0, 1)); f = s.mem; q = min(1, u / .12)
    for x, y, e, c in f:
        if math.atan2(y - y0, x - x0) > g + .03: dot(o, x, y + 10 * u * c, e * q, (150, 200, 232), .55); dot(o, x - e * .3, y + 10 * u * c - e * .35, e * .3 * q, (255, 255, 255), .9)
    c, e = math.cos(g), math.sin(g); P = np.array([(x0 + c * r_ - e * w_, y0 + e * r_ + c * w_) for r_, w_ in ((300, -7), (1560, -5), (1560, 5), (300, 7))]); m = poly([P])[..., None]; o = o * (1 - m) + np.array((24, 26, 32), np.float32) * m; A = np.array([(x0 + c * r_ - e * w_, y0 + e * r_ + c * w_) for r_, w_ in ((0, 12), (900, 26), (900, 13), (0, -2))]); m = poly([A])[..., None]; return o * (1 - m) + np.array((112, 118, 134), np.float32) * m


# ---------------- 20→21: последняя капля упала — по кадру пошёл круг ----------------
@njit(cache=True, parallel=True)
def _ripple(o, a, z, cx, cy, R, amp):
    for y in prange(o.shape[0]):
        for x in range(o.shape[1]):
            dx, dy = x + .5 - cx, y + .5 - cy; r = math.hypot(dx, dy) + 1e-6; b = (r - R); w = math.exp(-(b / 95.0) ** 2); s = amp * w * math.sin(b / 21.0); X, Y = x + dx / r * s, y + dy / r * s; i, j = min(max(int(X), 0), o.shape[1] - 1), min(max(int(Y), 0), o.shape[0] - 1); m = cl(-b + .5); g = 60 * w * max(0.0, math.cos(b / 21.0)) ** 6
            for q in range(3): o[y, x, q] = min(255.0, a[j, i, q] * (1 - m) + z[j, i, q] * m + g * (.7, .92, 1.0)[q])


def ripple(s, a, z, k, u):
    x, y = 1390.0, 700.0
    if u < .20: o = a.copy(); q = u / .20; e = 120 + (y - 120) * q * q; [dot(o, x, e - 3.4 * j, 25 - 2.4 * j, (120, 206, 255), 1.0) for j in range(9)]; dot(o, x - 8, e - 7, 6, (255, 255, 255)); return o
    q = (u - .20) / .80; o = np.empty_like(a); _ripple(o, a, z, x, y, 10 + 1750 * q ** 1.25, 30.0 * (1 - .6 * q)); return o


# ---------------- 21→22: кадр разобрали по дискам ----------------
def discs(s, a, z, k, u, n=10):
    o = z.copy(); h = H // n
    for j in range(n):
        t = (u * 1.0 - .055 * j) / .50; q = fast(t); y0 = j * h
        if q >= 1: continue
        dx = int(round(q * (W + 60))) * (1 if j % 2 == 0 else -1); dy = -int(round(16 * math.sin(math.pi * min(1, max(0, t) * 3)))) if t < .34 else 0; y = max(0, y0 + dy); src = a[y0 + (y - y0 - dy):y0 + h]; w = o[y:y + len(src)]
        if dx >= 0: w[:, dx:] = src[:, :W - dx]
        else: w[:, :W + dx] = src[:, -dx:]
    return o


# ---------------- 22→23: осколки притянуло в середину, как магнитом ----------------
@njit(cache=True)
def _pull(o, a, T, R, u, c, cx, cy, order):
    m = a.shape[1] // c
    for k in order:
        j, i = k // m, k % m; t = (u - T[k]) / .46; x0, y0 = (i + .5) * c, (j + .5) * c; q = min(1.0, max(0.0, t)); e = q * q * q; s = 1 - .93 * e
        if q >= 1: continue
        X, Y = x0 + (cx - x0) * e, y0 + (cy - y0) * e; g = R[k] * e; cs, sn = math.cos(g), math.sin(g); h = c * s * .5 * (1.0 if e <= 0 else 1.0); b = h * (abs(cs) + abs(sn)) + 1
        for y in range(max(0, int(Y - b)), min(o.shape[0], int(Y + b) + 1)):
            for x in range(max(0, int(X - b)), min(o.shape[1], int(X + b) + 1)):
                dx, dy = (x + .5 - X), (y + .5 - Y); p, r = (dx * cs + dy * sn) / s, (-dx * sn + dy * cs) / s
                if abs(p) <= c * .5 and abs(r) <= c * .5:
                    A, B = min(max(int(x0 + p), 0), a.shape[1] - 1), min(max(int(y0 + r), 0), a.shape[0] - 1)
                    for w in range(3): o[y, x, w] = a[B, A, w]


def pull(s, a, z, k, u, c=60):
    if s.mem is None: g = np.random.default_rng(22); n, m = H // c, W // c; y, x = np.mgrid[0:n, 0:m]; r = np.hypot((x + .5) * c - CX, (y + .5) * c - CY).ravel(); s.mem = (.50 * r / r.max() + g.uniform(0, .04, n * m)), g.uniform(-3, 3, n * m), np.argsort(r)[::-1].astype(np.int64)
    o = z.copy(); T, R, order = s.mem; _pull(o, a, T, R, u, c, CX, CY, order); return o


# ---------------- 23→24: искры выжгли треугольник ----------------
def tri(s, a, z, k, u):
    if s.mem is None: s.mem = np.random.default_rng(23).uniform(0, 1, (120, 5))
    R = 20 + 2900 * fast(u); g = 1.9 * (1 - soft(u)); t = -math.pi / 2 + g + np.arange(3) * 2 * math.pi / 3; P = np.c_[CX + R * np.cos(t), 590 + R * np.sin(t)]; o = mix(a, z, poly([P]), edge([P], 11 * (1 - u) + 2), (255, 214, 120))
    for w, v, e, c, b in s.mem:
        t0 = .55 * b; d = (u - t0) / .30
        if not 0 < d < 1: continue
        R0 = 20 + 2900 * fast(t0); q = int(c * 3); f = (c * 3) % 1; g0 = 1.9 * (1 - soft(t0)); A, B = [np.array([CX + R0 * math.cos(-math.pi / 2 + g0 + j * 2 * math.pi / 3), 590 + R0 * math.sin(-math.pi / 2 + g0 + j * 2 * math.pi / 3)]) for j in (q, (q + 1) % 3)]; p = A * (1 - f) + B * f; n = p - (CX, 590); n = n / (np.hypot(*n) + 1e-6); p = p + n * (140 + 420 * v) * d + np.array([0, 260 * d * d]) + np.array([-n[1], n[0]]) * (w - .5) * 260 * d; dot(o, p[0], p[1], (2 + 5 * e) * (1 - d), (255, 226, 150))
    return o


# ---------------- 24→25: щель растёт — половинки кадра провалились в стороны ----------------
def gap(s, a, z, k, u):
    o = z.copy(); y = YY[:, 0] / H; w = (W * .62) * fast(u); g = w * (.55 + .90 * y); m = CX; xs = np.arange(W, dtype=np.float32) + .5
    mx = np.where(xs[None] < m, xs[None] + g[:, None], xs[None] - g[:, None]).astype(np.float32); hole = np.abs(xs[None] - m) < g[:, None]; r = cv2.remap(a, mx - .5, np.repeat(YY[:, :1] - .5, W, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0); o = np.where(hole[..., None], z, r).astype(np.float32); d = np.abs(np.abs(xs[None] - m) - g[:, None]); e = np.clip(5.5 - d, 0, 1)[..., None] * np.float32(min(1, u * 8)); return o * (1 - e) + np.array((236, 184, 92), np.float32) * e


# ---------------- 25→26: экран ушёл под воду ----------------
def dive(s, a, z, k, u):
    if s.mem is None: g = np.random.default_rng(26); s.mem = g.uniform((0, 0, 7, 0, 0), (W, 1, 44, 6.28, 1), (170, 5))
    y = 1130 - 1330 * io(u); x = XX[0]; q = y + 26 * np.sin(x / 130 + k * .22) + 11 * np.sin(x / 47 - k * .3); d = YY - q[None]; o = mix(a, z + np.array((6, 34, 58), np.float32) * np.exp(-np.clip(d, 0, None) / 260)[..., None] * np.float32(1 - io((u - .55) / .45)), np.clip(d, 0, 1), np.clip(7 - np.abs(d), 0, 1), (172, 230, 255))
    for X, b, r, ph, c in s.mem:
        yy = y + 60 + 620 * b - 240 * u * (.4 + c); r_ = r * (1 - .55 * b)
        if yy > np.interp(X, x, q) + r_ * .3: X = X + 12 * math.sin(k * .25 + ph); al = 1 - io((u - .62) / .36); al > .02 and (dot(o, X, yy, r_, (176, 226, 255), .8 * al, r_ - 2.6), dot(o, X - .34 * r_, yy - .36 * r_, .20 * r_, (255, 255, 255), .9 * al))
    return o


# ---------------- вторая версия ролика (28.12.2026): четыре новых стыка ----------------
# многоугольники → калейдоскоп: кадр распался на зеркальные треугольники, каждый перевернулся
@njit(cache=True, parallel=True)
def _facets(o, a, z, u, S, cx, cy):
    q3 = math.sqrt(3.0); H_, W_ = o.shape[0], o.shape[1]
    for y in prange(H_):
        for x in range(W_):
            X, Y = x + .5 - cx, y + .5 - cy; v = 2 * Y / (q3 * S); w = X / S - v / 2; i, j = math.floor(w), math.floor(v); up = (w - i) + (v - j) < 1; e = 1 / 3 if up else 2 / 3; vc = j + e; mx, my = S * (i + e + vc / 2), S * vc * q3 / 2; t = min(1.0, max(0.0, (u * 1.5 - math.hypot(mx, my) / 1350.0 * .62) / .80)); c = math.cos(math.pi * t); g = abs(c)
            if t <= 0:
                for q in range(3): o[y, x, q] = a[y, x, q]
                continue
            if t >= 1:
                for q in range(3): o[y, x, q] = z[y, x, q]
                continue
            U = mx + (X - mx) / max(g, .02); w2 = U / S - v / 2; same = math.floor(w2) == i and ((w2 - i) + (v - j) < 1) == up
            if same:
                P = int(U + cx); P = min(W_ - 1, max(0, P)); sh = .50 + .50 * g; k = 95 * math.exp(-((g - .45) / .16) ** 2)
                for q in range(3): r = a[y, P, q] if c > 0 else z[y, P, q]; o[y, x, q] = min(255.0, r * sh + k * (.72, .90, 1.0)[q])
            else:
                for q in range(3): o[y, x, q] = z[y, x, q] * .22


def facets(s, a, z, k, u): o = np.empty_like(a); _facets(o, a, z, u, 235.0, CX, CY); return o


# треугольник в квадрат → корабль: кадр раскрылся, как конверт из бумаги, на петлях у краёв
@njit(cache=True, parallel=True)
def _envelope(o, a, z, s0, s1):
    H_, W_ = o.shape[0], o.shape[1]
    for y in prange(H_):
        for x in range(W_):
            X, Y = (x + .5) / W_, (y + .5) / H_; on = False
            for side in range(4):
                s = s0 if side < 2 else s1
                if s < .004: continue
                p = X if side < 2 else Y; d = (Y, 1 - Y, X, 1 - X)[side] / s; b = min(p, 1 - p) - d
                if b > 0:
                    j = int(d * H_) if side == 0 else int((1 - d) * H_) if side == 1 else np.int64(y); i = int(d * W_) if side == 2 else int((1 - d) * W_) if side == 3 else int(x)
                    i, j = min(W_ - 1, max(0, i)), min(H_ - 1, max(0, j)); g = .40 + .60 * s; e = math.exp(-b * s * (H_ if side < 2 else W_) / 5.0) * (1 - s) * 210
                    for q in range(3): o[y, x, q] = min(255.0, a[j, i, q] * g + e)
                    on = True; break
            if not on:
                for q in range(3): o[y, x, q] = z[y, x, q]


def envelope(s, a, z, k, u): o = np.empty_like(a); _envelope(o, a, z, math.cos(math.pi / 2 * io(u / .74)), math.cos(math.pi / 2 * io((u - .20) / .76))); return o


# таблица умножения → квадратные колёса: по кадру, как по ковру, прошла волна — первая волна новой дороги
@njit(cache=True, parallel=True)
def _hump(o, a, z, x0, A, w):
    H_, W_ = o.shape[0], o.shape[1]
    for y in prange(H_):
        for x in range(W_):
            d = (x + .5 - x0) / w; b = A * math.exp(-d * d); g = 1 + .62 * d * math.exp(-d * d); Y = y + b
            if Y >= H_ - 1:
                e = math.exp(-(Y - H_) / 5.0)
                for q in range(3): v = (150.0, 34.0, 40.0)[q] * (1 - .55 * min(1.0, (Y - H_) / 160)); o[y, x, q] = v + ((255.0, 120.0, 112.0)[q] - v) * e
                continue
            j = int(Y); f = Y - j; h = 105 * math.exp(-(d / .10) ** 2)
            for q in range(3): r = (z[j, x, q] * (1 - f) + z[j + 1, x, q] * f) if d < 0 else (a[j, x, q] * (1 - f) + a[j + 1, x, q] * f); o[y, x, q] = min(255.0, max(0.0, r * g + h * (1 - Y / H_ * .6)))


def hump(s, a, z, k, u): o = np.empty_like(a); _hump(o, a, z, -330 + (W + 660) * (.35 * u + .65 * io(u)), 205.0, 175.0); return o


# песочная мандала → тысяча кругов: песчинки собрались в точки, точки выросли в круги
def dots(s, a, z, k, u, c=62.0):
    if s.mem is None: h = c * math.sqrt(3) / 2; j = np.round((YY - CY) / h); q = np.round((XX - CX) / c - .5 * (j % 2)); x, y = (q + .5 * (j % 2)) * c, j * h; d = np.hypot(XX - CX - x, YY - CY - y); s.mem = d, np.hypot(x, y) / 1380
    d, r = s.mem; t = np.clip((u * 1.5 - r * .62) / .80, 0, 1); R_ = c * .66 * t ** 1.3; return mix(a, z, np.clip(R_ - d + .5, 0, 1), np.clip(2.6 - np.abs(d - R_), 0, 1) * ((t > .02) & (t < .96)), (255, 214, 130))


# ---------------- третья версия ролика (29.12.2026): стык после «Линий» ----------------
# линии → ханойская башня: полоски следующей сцены стоят вперемешку и перелетают на свои места — как линии, которые только что расставили шары
def sorting(s, a, z, k, u, n=30):
    from s4_fast import hue_rgb as hue
    b = W // n
    if s.mem is None: s.mem = np.argsort(np.arange(n) + np.random.default_rng(32).uniform(-6.5, 6.5, n))      # какая полоска стоит на каком месте
    o = z * np.float32(.12); q = np.arange(n) / n; t = np.clip((u - .34 - .30 * q) / .34, 0, 1); e = t * t * (3 - 2 * t); go = np.clip((u - .30 * q) / .30, 0, 1) ** 2.2
    for j in np.argsort(-np.abs(t - .5)):                                      # летящие — поверх стоящих
        i = int(s.mem[j]); x = int(round((j + (i - j) * e[j]) * b)); o[:, x:x + b] = z[:, i * b:(i + 1) * b]; h = float(math.sin(math.pi * t[j])) if i != j else 0.0
        if h > .02: c = np.asarray(hue(i / n * .86), np.float32); [o.__setitem__((slice(None), slice(v, v + 3)), o[:, v:v + 3] * np.float32(1 - h) + c * np.float32(h)) for v in (x, x + b - 3)]
    for j in range(n):                                                         # полоски уходящей сцены уезжают через одну вверх и вниз
        d = int(round(H * go[j]))
        if d < H: x = j * b; (o[:H - d, x:x + b].__setitem__(..., a[d:, x:x + b]) if j % 2 == 0 else o[d:, x:x + b].__setitem__(..., a[:H - d, x:x + b]))
    return o


OVER_TEXT = {swallow, rollin, tongue}
