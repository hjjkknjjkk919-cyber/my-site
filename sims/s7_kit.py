"""Каркас сцен ролика s2d07 («Удильщик»): всё из s6_kit, файлы в out/s2d07. Плюс гладкие ломаные (line), надписи где угодно (say), искры и ударные кольца (burst, rings), следы (streak)."""
import math
from functools import lru_cache
import numpy as np
from numba import njit
import s4_fast
import s6_kit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, H, HERE, RED, W, WHITE, YELLOW, cl, mixp, text, over, dot, shape, splat, disc

OUT = s4_fast.OUT = s6_kit.OUT = HERE / "out" / "s2d07"; GREY = (190, 196, 210); DIM = (92, 98, 116)


@njit(cache=True)
def _line(dst, P, w0, w1, C0_, C1_, a0, a1, cap):
    """Ломаная: от хвоста (w0, C0_, a0) к голове (w1, C1_, a1); без просветов и двойной яркости на стыках."""
    n = len(P); L = np.zeros(n)
    for i in range(1, n): L[i] = L[i - 1] + math.hypot(P[i, 0] - P[i - 1, 0], P[i, 1] - P[i - 1, 1])
    if L[-1] < 1e-6: return
    m = max(w0, w1) / 2 + 1; x0, x1 = max(0, int(P[:, 0].min() - m)), min(dst.shape[1], int(P[:, 0].max() + m) + 1); y0, y1 = max(0, int(P[:, 1].min() - m)), min(dst.shape[0], int(P[:, 1].max() + m) + 1)
    if x1 <= x0 or y1 <= y0: return
    A = np.zeros((y1 - y0, x1 - x0), np.float32); U = np.zeros((y1 - y0, x1 - x0), np.float32)
    for i in range(n - 1):
        ax, ay, bx, by = P[i, 0], P[i, 1], P[i + 1, 0], P[i + 1, 1]; dx, dy = bx - ax, by - ay; q = dx * dx + dy * dy
        if q < 1e-12: continue
        for y in range(max(y0, int(min(ay, by) - m)), min(y1, int(max(ay, by) + m) + 1)):
            for x in range(max(x0, int(min(ax, bx) - m)), min(x1, int(max(ax, bx) + m) + 1)):
                t = ((x + .5 - ax) * dx + (y + .5 - ay) * dy) / q
                if not cap and ((i == 0 and t < 0) or (i == n - 2 and t > 1)): continue
                t = 0.0 if t < 0 else 1.0 if t > 1 else t; u = (L[i] + (L[i + 1] - L[i]) * t) / L[-1]; r = (w0 + (w1 - w0) * u) / 2; v = cl(r - math.hypot(x + .5 - ax - dx * t, y + .5 - ay - dy * t) + .5) * min(1.0, 2 * r)
                if v > A[y - y0, x - x0]: A[y - y0, x - x0] = v; U[y - y0, x - x0] = u
    for y in range(y0, y1):
        for x in range(x0, x1):
            v = A[y - y0, x - x0]
            if v > 0: u = U[y - y0, x - x0]; mixp(dst, y, x, C0_[0] + (C1_[0] - C0_[0]) * u, C0_[1] + (C1_[1] - C0_[1]) * u, C0_[2] + (C1_[2] - C0_[2]) * u, v * (a0 + (a1 - a0) * u))


def line(f, P, w, col, a=1.0, w0=None, col0=None, a0=None, cap=True):
    P = np.asarray(P, float).reshape(-1, 2)
    if len(P) > 1: _line(f, P, float(w if w0 is None else w0), float(w), np.array(col if col0 is None else col0, float), np.array(col, float), float(a if a0 is None else a0), float(a), cap)


def streak(f, P, r, col, a=.55): line(f, P, 1.8 * r, col, a, w0=.2 * r, a0=0.0)            # след летящего шара: тонкий и прозрачный к хвосту


@lru_cache(4096)
def _say(s, size, col, face, stroke): return text(s, B.F2 if face == 2 else B.F1, size, col, stroke)


def say(f, s, x, y, size=40, col=WHITE, a=1.0, at="mm", face=2, stroke=0):
    """Надпись в любом месте: at — привязка (l, m, r по ширине и t, m, b по высоте)."""
    if a <= .004 or not s: return
    q = _say(s, int(size), tuple(int(v) for v in col), face, stroke); h, w = q.shape[:2]; x -= dict(l=0, m=w / 2, r=w)[at[0]]; y -= dict(t=0, m=h / 2, b=h)[at[1]]; over(f, q if a >= .999 else q * np.float32(a), int(round(x)), int(round(y)))


def rings(f, x, y, u, r=60.0, col=WHITE, sec=.32, w=5.0):
    """Кольцо от удара: u — секунд прошло."""
    if 0 <= u < sec: k = u / sec; e = 1 - (1 - k) ** 3; dot(f, x, y, r * (.25 + .75 * e) + w * (1 - k) / 2, col, (1 - k) ** 1.2, r * (.25 + .75 * e) - w * (1 - k) / 2)


def burst(f, x, y, u, seed=1, n=14, v=420.0, col=WHITE, sec=.45, r=4.0, g=900.0, a0=0.0, a1=6.2832):
    """Искры от удара: разлетаются, падают и тают."""
    if 0 <= u < sec: q = np.random.default_rng(seed); an = q.uniform(a0, a1, n); s = v * q.uniform(.35, 1, n); k = 1 - u / sec; e = (1 - np.exp(-5 * u)) / 5; C = np.tile(np.array(col, float), (n, 1)) if np.ndim(col) == 1 else np.asarray(col, float)[np.arange(n) % len(col)]; disc(f, x + np.cos(an) * s * e, y + np.sin(an) * s * e + g * u * u / 2, np.zeros(n), r * q.uniform(.5, 1, n) * k ** .6 + .3, C, np.full(n, min(1.0, 1.6 * k)))


def back(u, k=1.70158): u = np.clip(u, 0, 1) - 1; return 1 + u * u * ((k + 1) * u + k)            # вылетает чуть дальше и возвращается
def io(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def pic(fn, box, k=3):
    """Подвижный рисунок для stamp: (RGBA 0…1 premultiplied, центр x, центр y)."""
    x, y, c, m = plate(fn, box, k); return np.dstack([c / 255, m]).astype(np.float32), x + c.shape[1] / 2, y + c.shape[0] / 2
