"""s2d09 «Одна линия заполняет квадрат»: кривая Гильберта. Одна линия без пересечений складывается всё мельче: 4 точки, 16, 64 … 16,384, и в конце закрывает квадрат целиком. Настоящая математика (Гильберт, 1891), линия всё время одна.
python3 s9_hilbert.py sim | sheet | render"""
import numpy as np
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, W, MX, WHITE, RED, Fast, Rec, Log, main, segs, hues, io, dot, ball, rings, frame_box

SPEC = dict(tag="s9_hilbert", idea="одна линия заполняет весь квадрат, не пересекая себя; слова пользователя «линии»")
K = 7; S = 960.0; X0, Y0 = MX - S / 2, 60.0; T = [.9, 2.9, 4.9, 6.9, 8.9, 10.9]; MOR = 1.25; FILL, FULL, END = 12.9, 14.7, 17.6; YEL = (255, 219, 71)


def hilbert(n):
    """Точки кривой порядка n: 4^n штук в квадрате 0…1."""
    P = np.array([[.5, .5]])
    for _ in range(n): x, y = P[:, 0], P[:, 1]; P = np.vstack([np.stack([y, x], 1), np.stack([x, y + 1], 1), np.stack([x + 1, y + 1], 1), np.stack([2 - y, 1 - x], 1)]) / 2
    return P


H_ = [hilbert(n) for n in range(1, K + 1)]


def curve(t):
    """Линия в миг t: точки, ширина клетки и порядок."""
    n = sum(t >= v for v in T); P = H_[n]; g = S / 2 ** (n + 1)
    if n and t < T[n - 1] + MOR:
        q = float(io((t - T[n - 1]) / MOR)); a = H_[n - 1]; u = (np.arange(len(P)) - 1.5) / 4; k = np.arange(len(a)); old = np.stack([np.interp(u, k, a[:, c]) for c in (0, 1)], 1); P = old + (P - old) * q; g *= 2 - q
    return P * S + (X0, Y0), g, n + 1


def sim():
    F = int(END * FPS); L = Log(); rec = Rec(); t = np.arange(F) / FPS; n = np.array([sum(v >= w + MOR * .5 for w in T) for v in t]); c = 4.0 ** (n + 1)
    for i in range(1, F):
        if n[i] == n[i - 1]:
            k = i - 1 - np.flatnonzero(np.diff(n[:i]) > 0)[-1] if (np.diff(n[:i]) > 0).any() else 0; q = min(1.0, k / 40); c[i] = 4 ** n[i] + (4 ** (n[i] + 1) - 4 ** n[i]) * q if k else c[i]
        else: c[i] = 4 ** n[i]
    c = np.maximum.accumulate(np.round(c)); assert c[-1] == 4 ** K; [L(v, 0, MX, 1, k + 2) for k, v in enumerate(T)]; L(FILL, 1, MX); L(FULL, 2, MX); [rec.shot(cnt=int(v)) for v in c]; rec.save(26, ev=L.arr())


class Scene(Fast):
    NO = 26; ROWS = [[("CAN 1 LINE FILL", YEL)], [("THE WHOLE SQUARE", WHITE)], [("WITHOUT TOUCHING", WHITE)], [("ITSELF?", RED)]]; LABEL = "TURNS"; SIZE = 74; EVERY = 1

    def setup(s): s.last(FULL, "100% FULL!")

    def draw(s, f, i, t):
        frame_box(f, X0 - 7, Y0 - 7, X0 + S + 7, Y0 + S + 7, 6, (96, 104, 130)); P, g, n = curve(t); r = max(1, int(np.ceil(1600 / (len(P) - 1)))); v = np.linspace(0, len(P) - 1, (len(P) - 1) * r + 1); Q = np.stack([np.interp(v, np.arange(len(P)), P[:, c]) for c in (0, 1)], 1); u = np.arange(len(Q) - 1) / (len(Q) - 1); q = float(io((t - FILL) / (FULL - FILL))); C = hues(u * .86); w = max(4.0, g * .50); w = w + (g * 1.06 - w) * q; A = np.hstack([Q[:-1], Q[1:]])                                    # цвет течёт по толстой линии плавно, а не кусками
        if q > 0: A = np.stack([A[:, 0], A[:, 1], A[:, 2], A[:, 3]], 1)
        e = t - FULL; C = C + (255 - C) * .85 * np.exp(-((u - (e * .42) % 1.0) / .018) ** 2)[:, None] if e > .25 else C                       # свет бежит по линии: она по-прежнему одна
        segs(f, A, w, C)
        if e >= 0: z = np.clip(e / .5, 0, 1); f[int(Y0):int(Y0 + S), int(X0):int(X0 + S)] += np.float32(70 * (1 - z)); [rings(f, x, y, e, 120, WHITE, .5, 9) for x in (X0, X0 + S) for y in (Y0, Y0 + S)]
        r = max(8 + 8 * (1 - q), min(34.0, w * .15)); a, b = P[0], P[-1]; ball(f, *a, r, (255, 255, 255)); ball(f, *b, r, (255, 255, 255)); v = (t * .16) % 1 if t < FULL else 1.0; z = v * (len(P) - 1); j = min(len(P) - 2, int(z)); p = P[j] + (P[j + 1] - P[j]) * (z - j)
        if t < FULL: ball(f, *p, max(9.0, 22 - 2.2 * n, min(54.0, w * .24)), (255, 255, 255))


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
