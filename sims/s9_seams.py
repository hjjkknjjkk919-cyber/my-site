"""Стыки ролика s2d09 («Линии»): быстрые (0,3–0,5 с), у каждой сцены свой, из её же рисунка; ни один не повторяет стыки прошлых роликов. Без затемнений, чёрных экранов и титров: следующая сцена уже идёт.
Семь стыков рисует одна толстая линия (хорды, роза, лабиринт, маятник, кривая Лиссажу, штриховка, складчатая линия), остальные — движение самой сцены: пицца разлетелась кусками, сетка упала, экран расколола молния.
Переход — функция (join, a, z, k, u): кадр уходящей сцены, кадр следующей (вместе с надписью), номер кадра и доля от 0 до 1 → готовый кадр."""
import math
import cv2
import numpy as np
from s4_fast import H, W, dot, shine
from s7_seams import Seam, XX, YY, edge, fast, io, mix, poly, soft            # noqa: F401  (Seam берёт каркас склейки)

MX, MY = 1330.0, 540.0
TH = np.arctan2(YY - MY, XX - MX); RR = np.hypot(XX - MX, YY - MY)


# ---------------- одна толстая линия открывает следующую сцену ----------------
def stroke(P, w): m = np.zeros((H, W), np.uint8); cv2.polylines(m, [np.round(np.asarray(P, float) * 16).astype(np.int32)], False, 255, int(round(w)), cv2.LINE_AA, 4); return m.astype(np.float32) / 255
def smooth(P, n=700): P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.linspace(0, d[-1], n); return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]


def brush(path, wide, col, name):
    def how(s, a, z, k, u):
        if s.mem is None: s.mem = smooth(path())
        P = s.mem; q = io(u / .94) * (len(P) - 1); i = int(q); f = q - i; tip = P[i] + (P[min(len(P) - 1, i + 1)] - P[i]) * f; Q = np.vstack([P[:i + 1], tip]); M = stroke(Q, wide); E = np.clip(stroke(Q, wide + 18) - M, 0, 1) * np.float32(1 - io((u - .80) / .20)); M = np.maximum(M, np.float32(io((u - .82) / .16)))
        o = mix(a, z, M, E, col); u < .93 and shine(o, float(tip[0]), float(tip[1]), wide * .9, np.array(col, float), .5); return o
    how.__name__ = name; return how


def hilbert_path(n=3):
    P = np.zeros((1, 2))
    for j in range(n): m = 2 ** j; x, y = P.T; P = np.vstack([np.c_[y, x], np.c_[x, y + m], np.c_[x + m, y + m], np.c_[2 * m - 1 - y, m - 1 - x]])
    m = 2 ** n; return np.c_[(P[:, 0] + .5) / m * W, (P[:, 1] + .5) / m * H]


t_ = lambda n, k=1.0: np.linspace(0, 2 * math.pi * k, n)
chords = brush(lambda: [(960 + 1160 * math.cos(-math.pi / 2 + 2 * math.pi * 4 * j / 9), 540 + 760 * math.sin(-math.pi / 2 + 2 * math.pi * 4 * j / 9)) for j in range(10)], 250, (255, 219, 71), "chords")
petals = brush(lambda: np.c_[960 + 1120 * np.cos(1.5 * t_(900, 2)) * np.cos(t_(900, 2)), 540 + 700 * np.cos(1.5 * t_(900, 2)) * np.sin(t_(900, 2))], 270, (255, 150, 214), "petals")
meander = brush(lambda: [(960 + x, 540 + y) for x, y in ((0, 0), (300, 0), (300, 180), (-300, 180), (-300, -180), (620, -180), (620, 360), (-620, 360), (-620, -360), (940, -360), (940, 540), (-940, 540), (-940, -540), (1100, -540))], 205, (255, 122, 60), "meander")
spiro = brush(lambda: np.c_[960 + 640 * np.cos(t_(900, 3)) + 470 * np.cos(5 / 3 * t_(900, 3)), 540 + 360 * np.sin(t_(900, 3)) - 260 * np.sin(5 / 3 * t_(900, 3))], 255, (150, 226, 255), "spiro")
lissa = brush(lambda: np.c_[960 + 960 * np.sin(3 * t_(900) + .3), 540 + 530 * np.sin(4 * t_(900))], 260, (178, 146, 255), "lissa")
hatch = brush(lambda: [(-160 + 238 * j + (330 if j % 2 else 0) - 165, -90 if j % 2 else H + 90) for j in range(10)], 262, (255, 255, 255), "hatch")
oneline = brush(hilbert_path, 262, (120, 240, 190), "oneline")


# ---------------- кадр распадается на куски ----------------
def lay(o, a, P, dx, dy, rot=0.0, q=1.0, line=0.0, col=(255, 255, 255), at=None):
    """Кусок уходящего кадра (многоугольник P) сдвинут, повёрнут и уменьшен вокруг своей середины (или точки at)."""
    P = np.asarray(P, float); c = P.mean(0) if at is None else np.asarray(at, float); g, s = q * math.cos(rot), q * math.sin(rot); A = np.array([[g, -s], [s, g]]); b = c + (dx, dy) - A @ c; Q = P @ A.T + b; x0, y0 = np.maximum(0, np.floor(Q.min(0) - 2)).astype(int); x1, y1 = np.minimum((W, H), np.ceil(Q.max(0) + 2)).astype(int)
    if x1 - x0 < 2 or y1 - y0 < 2: return
    w, h = int(x1 - x0), int(y1 - y0); I = cv2.warpAffine(a, np.c_[A, b - (x0, y0)], (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0); pts = [np.round((Q - (x0, y0)) * 16).astype(np.int32)]; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, pts, 255, cv2.LINE_AA, 4); m = m.astype(np.float32)[..., None] / 255; v = o[y0:y1, x0:x1]; v += (I - v) * m
    if line > 0: e = np.zeros((h, w), np.uint8); cv2.polylines(e, pts, True, 255, int(max(1, round(line))), cv2.LINE_AA, 4); e = e.astype(np.float32)[..., None] / 255; v += (np.array(col, np.float32) - v) * e


FULL = [(0, 0), (W, 0), (W, H), (0, H)]


def trusses(s, a, z, k, u):
    """Мост рассыпается: кадр — ферма из треугольников, они падают один за другим."""
    if s.mem is None:
        g = np.random.default_rng(20); L, h = 274.0, 216.0; T = []
        for j in range(5):
            for i in range(-1, 16): x = (i + (j % 2) * .5) * L / 2 * 1.0; y = j * h; up = i % 2; T.append([(x, y + h), (x + L, y + h), (x + L / 2, y)] if up else [(x, y), (x + L, y), (x + L / 2, y + h)])
        T = [np.array(t) for t in T if np.ptp(np.array(t)[:, 0]) > 0]; s.mem = T, np.array([.34 * (1 - t.mean(0)[1] / H) * 1.0 + g.uniform(0, .22) for t in T]), g.uniform(-1.6, 1.6, len(T)), g.uniform(-160, 160, len(T))
    o = z.copy(); T, S, R, X = s.mem; v = np.clip((u - S * .9) / .62, 0, 1)
    for j in np.argsort(-v): v[j] < 1 and lay(o, a, T[j], X[j] * v[j], 1500 * v[j] ** 2.0, R[j] * v[j], 1.0, 3.0 * min(1, u * 9), (255, 219, 71))
    return o


def fan(s, a, z, k, u, n=8):
    """Бумага сложилась гармошкой: каждая полоса сжалась в свою складку."""
    o = z.copy(); w = W / n; q = 1 - fast(u)
    for b in range(n):
        x0, x1 = int(round(b * w)), int(round((b + 1) * w)); m = int(round((x1 - x0) * q))
        if m < 2: continue
        I = cv2.resize(a[:, x0:x1], (m, H), interpolation=cv2.INTER_AREA); g = np.linspace(0, 1, m, dtype=np.float32); I = I * (1 - (1 - q) * .75 * (g if b % 2 else 1 - g))[None, :, None]; c = (x0 + x1) / 2 + (1 - q) * (w / 2 if b % 2 == 0 else -w / 2); p = int(round(c - m / 2)); y0, y1 = max(0, p), min(W, p + m); o[:, y0:y1] = I[:, y0 - p:y1 - p]; e = p if b % 2 else p + m - 1; o[:, max(0, e - 2):max(0, e + 2)] = (255, 236, 200)
    return o


def drop(s, a, z, k, u):
    """Сетка лопнула — кадр с ней падает вниз."""
    o = z.copy(); lay(o, a, FULL, 26 * math.sin(3 * u), 1180 * fast(u) + 14 * u, -.05 * fast(u), 1.0, 7 * min(1, u * 8), (255, 219, 71)); return o


def noose(s, a, z, k, u):
    """Верёвочная петля затягивается вокруг уходящей сцены."""
    R = 1500 * (1 - io(u)) ** 1.15; d = RR - R; tw = .5 + .5 * np.sin(TH * R / 13 + RR / 5); E = np.clip(17 - np.abs(d), 0, 1) if R > 4 else np.zeros_like(d); o = mix(a, z, np.clip(d + .5, 0, 1)); c = np.array([214, 160, 96], np.float32) * (.66 + .42 * tw)[..., None]; return o + (c - o) * E[..., None]


def slices(s, a, z, k, u, n=8):
    """Пицца разлетается восемью кусками."""
    o = z.copy(); c = np.array([MX, 486.0]); e = fast(u)
    for j in range(n): b = 2 * math.pi * (j + .5) / n + .26; w = math.pi / n; P = [c, *[c + 2400 * np.array([math.cos(b + v), math.sin(b + v)]) for v in np.linspace(-w, w, 5)]]; lay(o, a, P, 1750 * e * math.cos(b), 1750 * e * math.sin(b), (.5 if j % 2 else -.5) * e, 1.0, 8 * min(1, u * 9), (255, 206, 120), at=c + 520 * np.array([math.cos(b), math.sin(b)]))
    return o


def tilt(s, a, z, k, u):
    """Весы перевесили: кадр накренился на опоре и съехал."""
    o = z.copy(); lay(o, a, FULL, 1500 * fast((u - .18) / .82), 760 * fast((u - .18) / .82), .42 * io(u * 1.1), 1.0, 7, (236, 190, 120), at=(MX, 905.0)); return o


def fault(s, a, z, k, u, n=6):
    """Землетрясение: пласты поехали в разные стороны."""
    o = z.copy(); h = H / n
    for b in range(n): e = (1 if b % 2 else -1) * (W + 60) * fast(min(1, max(0, u * 1.25 - .05 * ((b * 2) % 5)))); y0, y1 = b * h, (b + 1) * h; lay(o, a, [(0, y0), (W, y0), (W, y1), (0, y1)], e, 9 * math.sin(k * 2.1 + b) * (1 - u), 0.0, 1.0, 5 * min(1, u * 9), (200, 210, 235))
    return o


def crackle(s, a, z, k, u):
    """Молния расколола экран."""
    if s.mem is None: g = np.random.default_rng(19); y = np.linspace(-20, H + 20, 15); s.mem = np.c_[MX - 330 + 74 * np.where(np.arange(15) % 2, 1, -1) * g.uniform(.5, 1.25, 15) + np.linspace(120, -160, 15), y]
    Z = s.mem; e = 1500 * fast(u); o = z.copy(); w = 6 + 12 * math.exp(-((u - .12) / .14) ** 2); lay(o, a, np.vstack([Z, [(-40, H + 20), (-40, -20)]]), -e, 0, 0, 1.0, 0); lay(o, a, np.vstack([Z, [(W + 40, H + 20), (W + 40, -20)]]), e, 0, 0, 1.0, 0)
    for q in (-e, e): E = np.zeros((H, W), np.uint8); cv2.polylines(E, [np.round((Z + (q, 0)) * 16).astype(np.int32)], False, 255, int(round(w)), cv2.LINE_AA, 4); E = E.astype(np.float32)[..., None] / 255; o = o + (np.array((206, 224, 255), np.float32) - o) * E
    return o


# ---------------- узор прорастает ----------------
def filings(s, a, z, k, u):
    """Опилки вокруг магнита: чёрточки вдоль лучей толстеют, пока не закроют всё."""
    if s.mem is None: j = np.floor(RR / 58.0); n = np.maximum(8, np.round(2 * math.pi * (j + .5) * 58 / 30)); v = (TH / (2 * math.pi) * n + .5 * (j % 2)) % 1 - .5; y = (RR / 58.0) % 1 - .5; s.mem = np.abs(v) * 30, np.abs(y) * 58, RR / 1420
    x, y, r = s.mem; t = np.clip((u * 1.55 - r * .72) / .72, 0, 1); w = 16.5 * t ** 1.4; h = 14 + 16 * t; d = np.maximum(x - w, y - h); return mix(a, z, np.clip(.5 - d, 0, 1), np.clip(2.2 - np.abs(d), 0, 1) * ((t > .02) & (t < .96)), (255, 120, 104))


def honey(s, a, z, k, u, c=112.0):
    """Соты открываются от середины к краям."""
    if s.mem is None:
        h = c * math.sqrt(3) / 2; best = np.full((H, W), 1e9, np.float32); rr = np.zeros((H, W), np.float32)
        for o_ in (0, 1): j = 2 * np.round((YY - MY - o_ * h) / (2 * h)) + o_; q = np.round((XX - MX) / c - .5 * o_); x, y = (q + .5 * o_) * c, j * h; dx, dy = np.abs(XX - MX - x), np.abs(YY - MY - y); d = np.maximum(dx, dx / 2 + dy * math.sqrt(3) / 2); m = d < best; best = np.where(m, d, best); rr = np.where(m, np.hypot(x, y), rr)
        s.mem = best, rr / 1420
    d, r = s.mem; t = np.clip((u * 1.5 - r * .66) / .72, 0, 1); R = c * .52 * t ** 1.2; return mix(a, z, np.clip(R - d + .5, 0, 1), np.clip(4.0 - np.abs(d - R), 0, 1) * ((t > .02) & (t < .97)), (255, 196, 60))


def slits(s, a, z, k, u, p=76.0):
    """Решётка едет, и щели в ней расходятся."""
    x = np.abs((XX + 260 * u) % p - p / 2); w = p * .52 * io(u) ; return mix(a, z, np.clip(w - x + .5, 0, 1), np.clip(2.4 - np.abs(x - w), 0, 1) * np.float32(0 if u > .95 else 1), (120, 214, 255))


def slime(s, a, z, k, u):
    """Слизь расступается дрожащей каплей."""
    R = 1500 * fast(u) * (1 + (1 - u) * (.10 * np.sin(7 * TH + 5 * u) + .06 * np.sin(12 * TH - 9 * u))) + 26 * u; d = RR - R; return mix(a, z, np.clip(.5 - d, 0, 1), np.clip(20 * (1 - u) + 3 - np.abs(d), 0, 1), (255, 214, 64))


def cup(s, a, z, k, u):
    """Лунка растёт и проглатывает поле."""
    if s.mem is None: from s9_golf import CUP; s.mem = np.hypot(XX - CUP[0], YY - CUP[1])
    R = 20 + 1880 * fast(u); d = s.mem - R; return mix(a, z, np.clip(.5 - d, 0, 1), np.clip(6 - np.abs(d), 0, 1), (255, 255, 255))


def beat(s, a, z, k, u):
    """Сердце бьётся и с каждым ударом больше."""
    v = np.linspace(0, 2 * math.pi, 160)[:-1]; q = np.c_[16 * np.sin(v) ** 3, -(13 * np.cos(v) - 5 * np.cos(2 * v) - 2 * np.cos(3 * v) - np.cos(4 * v))]; r = 128 * (fast(u) + .055 * math.exp(-((u - .20) / .07) ** 2) + .075 * math.exp(-((u - .46) / .08) ** 2)) + 1.2; P = [q * r + (MX, MY + 1.4 * r)]; return mix(a, z, poly(P), edge(P, 9 + 5 * (1 - u)), (255, 78, 104))


def suns(s, a, z, k, u):
    """Три звезды кружат и заливают экран светом следующей сцены."""
    R = 12 + 1300 * fast(u); B = [2 * math.pi * j / 3 + 3.2 * io(u) - .6 for j in range(3)]; e = 330 * (1 - .4 * u); d = np.min([np.hypot(XX - MX - e * math.cos(b), YY - MY - e * math.sin(b)) for b in B], 0) - R; return mix(a, z, np.clip(.5 - d, 0, 1), np.clip(5 - np.abs(d), 0, 1), (255, 232, 160))


# ---------------- кадр сдвигается ----------------
def gust(s, a, z, k, u, h=12):
    """Порыв ветра сдувает кадр строка за строкой."""
    if s.mem is None: g = np.random.default_rng(15); n = H // h; q = np.convolve(g.normal(size=n + 24), np.hanning(25), "valid"); s.mem = (q - q.min()) / np.ptp(q)
    o = z.copy()
    for b, q in enumerate(s.mem):
        e = int(round((W + 20) * fast(np.clip(u * 1.42 - .42 * q, 0, 1)))); y = slice(b * h, min(H, (b + 1) * h))
        if e < W: o[y, e:] = a[y, :W - e]; e > 3 and o.__setitem__((slice(b * h + h // 2 - 1, b * h + h // 2 + 1), slice(max(0, e - 150), e)), np.maximum(o[b * h + h // 2 - 1:b * h + h // 2 + 1, max(0, e - 150):e], np.linspace(0, 190, min(150, e), dtype=np.float32)[None, :, None]))
    return o


def shove(s, a, z, k, u):
    """Тележка вкатывает следующую сцену и выталкивает прежнюю."""
    e = int(round(W * io(u) ** 1.0)); o = np.empty_like(a); o[:, :W - e] = a[:, e:]; o[:, W - e:] = z[:, :e]; x = W - e; o[:, max(0, x - 4):min(W, x + 4)] = (150, 160, 190); return o


def slope(s, a, z, k, u):
    """Горка: шар скатывается по кривой, за ним открывается следующая сцена."""
    x = XX[0]; q = (x / W); y = -520 + 1000 * (1 - (1 - q) ** 2.2) + 1900 * (1 - io(u)) - 480; d = YY - y[None]; o = mix(a, z, np.clip(d + .5, 0, 1), np.clip(8 - np.abs(d), 0, 1), (255, 122, 60)); X = -60 + (W + 160) * u; Y = float(np.interp(X, x, y)) - 46; dot(o, X, Y, 44, (255, 255, 255)); dot(o, X, Y, 38, (255, 219, 71)); return o


if __name__ == "__main__":                                                        # все стыки на двух пёстрых кадрах: видно, что каждый закрывает экран целиком
    import sys
    from PIL import Image
    G = [chords, petals, meander, spiro, lissa, hatch, oneline, trusses, fan, drop, noose, slices, tilt, fault, crackle, filings, honey, slits, slime, cup, beat, suns, gust, shove, slope]; a = np.zeros((H, W, 3), np.float32) + (40, 60, 120); a[::40] = 160; z = np.zeros((H, W, 3), np.float32) + (20, 120, 70); z[:, ::40] = 210; R = []

    class Q: mem = None
    for f in G:
        s = Q(); r = [np.clip(f(s, a.copy(), z.copy(), k, (k + 1) / 27), 0, 255) for k in range(26)]; left = float(np.abs(r[-1] - z).mean()); print(f"{f.__name__:9s} до конца не закрыто: {left:.2f}", "← много" if left > 12 else ""); R.append(np.hstack([cv2.resize(r[k], (188, 106), interpolation=cv2.INTER_AREA) for k in (3, 8, 13, 18, 23)]))
    R += [np.zeros_like(R[0])] * (len(R) % 2); Image.fromarray(np.vstack([np.hstack([R[i], R[i + 1]]) for i in range(0, len(R), 2)]).clip(0, 255).astype(np.uint8)).resize((1200, round(1200 * 106 * (len(R) // 2) / 1880))).save(sys.argv[1], quality=78)
