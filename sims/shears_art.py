"""Ножницы: рисунок по углу раскрытия — один и тот же на обложке и в сцене. Размеры для круга радиусом 464 (обложка); Z — во сколько раз крупнее.
Режущая кромка — прямая от винта (0) до острия (SL): по ней же лежат шары. Кольца ручек сходятся бок о бок, когда лезвия сомкнуты."""
import math
import numpy as np
from PIL import ImageDraw
from numba import njit

SL, OPEN = 552.0, math.radians(57)                                              # длина лезвия, раскрытие от вертикали
INK, HANDLE, SHINE = (18, 20, 28), (232, 36, 52), (255, 138, 140)
mix = lambda a, b, t: tuple(int(p + (q - p) * t) for p, q in zip(a, b))


def draw(im, k, p, th, Z=1.0, sides=(-1, 1), screw=True):
    """im — RGBA крупнее кадра в k раз; p — винт (в точках кадра); th — угол каждого лезвия от вертикали."""
    d = ImageDraw.Draw(im); K = k * Z; L = SL; px, py = p[0] * k, p[1] * k; sn, cs = math.sin(th), math.cos(th); w = lambda q: max(1, int(round(q * K)))
    for s in sides:
        X = lambda u, v: (px + s * (u * sn - v * cs) * K, py - (u * cs + v * sn) * K); g = lambda pts, col: d.polygon(pts, fill=col)
        back = lambda u: np.interp(u / L, [-.02, .10, .40, .75, .93, 1.0], [54, 70, 72, 52, 26, 3]); us = np.linspace(-.02 * L, L, 40); strip = lambda a, b: [X(u, -a * back(u)) for u in us] + [X(u, -b * back(u)) for u in us[::-1]]
        o = min(1.0, th / OPEN); e = (px - s * (62 + 38 * o) * K, py + (140 - 22 * o) * K); dot = lambda R, col: d.ellipse((e[0] - R * K, e[1] - R * K, e[0] + R * K, e[1] + R * K), fill=col); a = X(6, -30); m = (px - s * (20 + 26 * o) * K, py + (74 - 8 * o) * K); d.line([a, m, e], fill=INK, width=w(56), joint="curve"); d.line([a, m, e], fill=(214, 28, 44), width=w(44), joint="curve")      # кольца ручек расходятся вместе с лезвиями и никогда не налезают друг на друга
        dot(62, INK); dot(56, HANDLE); q = 49; d.arc((e[0] - q * K, e[1] - q * K, e[0] + q * K, e[1] + q * K), 190, 290, fill=SHINE, width=w(9)); dot(37, INK); dot(31, (0, 0, 0))
        g([X(u, 6) for u in us] + [X(u, -back(u) - 7) for u in us[::-1]], INK)
        for i in range(14): k0, k1 = i / 14, (i + 1.15) / 14; g(strip(k0, min(k1, 1)), mix((206, 214, 230), (112, 122, 144), (i / 13) ** .8))
        g([X(u, 0) for u in us] + [X(u, -.26 * back(u)) for u in us[::-1]], (246, 250, 255)); d.line([X(u, -.27 * back(u)) for u in us], fill=(150, 160, 182), width=w(2.4)); d.line([X(u, -.60 * back(u)) for u in us[4:-6]], fill=(232, 238, 248), width=w(5))
    if screw: q = 26; dot = lambda R, col: d.ellipse((px - R * K, py + (q - R) * K, px + R * K, py + (q + R) * K), fill=col); dot(34, INK); dot(28, (176, 186, 204)); dot(20, (222, 228, 240)); a = .72 - th; c, s = 18 * math.cos(a) * K, 18 * math.sin(a) * K; d.line([(px - c, py + q * K + s), (px + c, py + q * K - s)], fill=(60, 66, 82), width=w(7))


def swoosh(im, k, p, th, old, Z=1.0, a=105, n=8):
    """След взмаха: прозрачный веер от прежнего положения кромки к новому — быстрый щелчок читается одним движением, а не скачками."""
    if abs(th - old) < .02: return
    d = ImageDraw.Draw(im); X = lambda s, r, t: ((p[0] + s * r * Z * math.sin(t)) * k, (p[1] - r * Z * math.cos(t)) * k); A = old + (th - old) * np.linspace(0, 1, n + 1); g = min(1.0, abs(th - old) / .20)
    for s in (-1, 1):
        for q in range(n): d.polygon([X(s, .20 * SL, A[q]), X(s, .60 * SL, A[q]), X(s, .985 * SL, A[q]), X(s, .985 * SL, A[q + 1]), X(s, .60 * SL, A[q + 1]), X(s, .20 * SL, A[q + 1])], fill=(182, 204, 244, int(a * g * ((q + 1) / n) ** 1.6)))


@njit(cache=True)
def _c(d): return 0.0 if d <= -.5 else 1.0 if d >= .5 else d + .5


@njit(cache=True)
def halves(dst, X, Y, Rr, NX, NY, M, C):
    """Половинки шара: круг (X, Y, Rr), отрезанный прямой со стороны, обратной (NX, NY). M — сколько уже доросло: 0 — ровно половина, 1 — целый шар. Срез светлый."""
    HH, WW = dst.shape[:2]
    for i in range(len(X)):
        x, y, r = X[i], Y[i], Rr[i]
        for py in range(max(0, int(y - r - 1)), min(HH, int(y + r + 2))):
            for px in range(max(0, int(x - r - 1)), min(WW, int(x + r + 2))):
                dx, dy = px + .5 - x, py + .5 - y; d = math.sqrt(dx * dx + dy * dy); s = dx * NX[i] + dy * NY[i] + r * M[i]; a = _c(r - d) * _c(s)
                if a <= 0: continue
                b = _c(r * .90 - d) * _c(s - r * .07 * (1 - M[i])); l = _c(r * .56 - math.hypot(dx + .20 * r, dy + .24 * r)) * .38; h = _c(r * .17 - math.hypot(dx + .30 * r, dy + .36 * r)) * .85 * M[i]; w = _c(r * .30 - s) * _c(r * .90 - d) * _c(s - r * .07) * (1 - M[i])
                for c in range(3):
                    v = C[i, c] * (.45 + .55 * b); v += (255 - v) * l; v += (255 - v) * h; v += (255 - v) * .78 * w; dst[py, px, c] += (v - dst[py, px, c]) * a
