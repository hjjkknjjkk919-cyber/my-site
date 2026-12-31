"""Каркас сцен ролика s2d09 («Линии», последний ролик 2026 года): всё из s7_kit, файлы в out/s2d09. Плюс тысячи отрезков разом (segs, poly), журнал событий для звука (Log)."""
import math
import numpy as np
from numba import njit
import s4_fast
import s6_kit
import s7_kit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, HERE, RED, W, WHITE, YELLOW, cl, mixp, hue_rgb

OUT = s4_fast.OUT = s6_kit.OUT = s7_kit.OUT = HERE / "out" / "s2d09"
RX0, RX1 = 770.0, 1890.0; MX, MY = 1330.0, 540.0                                  # поле рисунка справа от надписи и его середина


@njit(cache=True)
def _segs(dst, S, Wd, C, A, add):
    """Отрезки с гладким краем и круглыми концами; тоньше точки — бледнее; add — прибавить светом, иначе положить поверх."""
    HH, WW = dst.shape[0], dst.shape[1]
    for i in range(len(S)):
        x0, y0, x1, y1 = S[i, 0], S[i, 1], S[i, 2], S[i, 3]; r = Wd[i] / 2; a = A[i]
        if r < .5: a *= r / .5; r = .5
        if a <= .003 or max(x0, x1) < -r or min(x0, x1) > WW + r or max(y0, y1) < -r or min(y0, y1) > HH + r: continue
        dx, dy = x1 - x0, y1 - y0; q = dx * dx + dy * dy; flat = abs(dx) >= abs(dy); L = math.sqrt(q) + 1e-9; m = (r + 1.2) * L / max(1e-9, abs(dx) if flat else abs(dy)); m = min(m, 1.5 * r + 3)
        lo, hi = (min(x0, x1), max(x0, x1)) if flat else (min(y0, y1), max(y0, y1)); n = WW if flat else HH; o = HH if flat else WW
        for u in range(max(0, int(lo - r - 1)), min(n, int(hi + r + 2))):
            c = (y0 + (min(max(u + .5, lo), hi) - x0) * dy / dx if q > 1e-9 else y0) if flat else x0 + (min(max(u + .5, lo), hi) - y0) * dx / dy
            for v in range(max(0, int(c - m)), min(o, int(c + m) + 1)):
                x, y = (u, v) if flat else (v, u); px, py = x + .5 - x0, y + .5 - y0; t = (px * dx + py * dy) / q if q > 1e-9 else 0.0; t = 0.0 if t < 0 else 1.0 if t > 1 else t; k = cl(r - math.hypot(px - t * dx, py - t * dy) + .5) * a
                if k <= 0: continue
                if add: dst[y, x, 0] += C[i, 0] * k; dst[y, x, 1] += C[i, 1] * k; dst[y, x, 2] += C[i, 2] * k
                else: mixp(dst, y, x, C[i, 0], C[i, 1], C[i, 2], k)


def segs(f, S, w=2.0, col=WHITE, a=1.0, add=False):
    """Отрезки (n, 4); толщина, цвет и прозрачность — одни на всех или свои у каждого."""
    S = np.asarray(S, float).reshape(-1, 4); n = len(S)
    if n: C = np.asarray(col, float); _segs(f, S, np.broadcast_to(np.asarray(w, float), n).copy(), (np.broadcast_to(C, (n, 3)) if C.ndim == 1 else C).astype(float).copy(), np.broadcast_to(np.asarray(a, float), n).copy(), add)


def poly(f, P, w=3.0, col=WHITE, a=1.0, closed=False, add=False):
    """Ломаная; цвет, толщина и прозрачность могут меняться вдоль неё (по точкам)."""
    P = np.asarray(P, float); P = np.vstack([P, P[:1]]) if closed else P
    if len(P) < 2: return
    m = lambda v: v[: len(P) - 1] if np.ndim(v) and len(v) >= len(P) - 1 else v
    segs(f, np.hstack([P[:-1], P[1:]]), m(np.asarray(w)) if np.ndim(w) else w, m(np.asarray(col)) if np.ndim(col) == 2 else col, m(np.asarray(a)) if np.ndim(a) else a, add)


def frame_box(f, x0, y0, x1, y1, w=6.0, col=WHITE): segs(f, [[x0, y0, x1, y0], [x1, y0, x1, y1], [x1, y1, x0, y1], [x0, y1, x0, y0]], w, col)
def hues(u, s=.86, v=1.0): u = np.atleast_1d(np.asarray(u, float)); c = hue_rgb(u % 1).astype(float); g = c.max(1, keepdims=True); return (g - (g - c) * (s / .86)) * v      # радуга ролика, можно бледнее или темнее


def tint(C, lum=64.0, sat=.42):
    """Приглушённый цвет одной светлоты для крупных заливок: экран не пустой с первой секунды, а линии и шары поверх остаются самыми яркими."""
    C = np.atleast_2d(np.asarray(C, float)); g = C @ np.array([.299, .587, .114]); return np.clip(lum + sat * (C - g[:, None]), 0, 255)


class Log:
    """События для звука: миг, вид, место по ширине, сила, ещё одно число."""
    def __init__(s): s.E = []
    def __call__(s, t, kind, x=MX, v=1.0, q=0.0): s.E.append((float(t), float(kind), float(x), float(v), float(q)))
    def arr(s): return np.array(sorted(s.E)).reshape(-1, 5)


@njit(cache=True)
def _cells(dst, V, off, C, A, gap):
    HH, WW = dst.shape[0], dst.shape[1]
    for k in range(len(off) - 1):
        a = off[k]; n = off[k + 1] - a
        if n < 3 or A[k] <= .003: continue
        x0, y0, x1, y1, ar = 1e9, 1e9, -1e9, -1e9, 0.0
        for i in range(n): x, y = V[a + i, 0], V[a + i, 1]; j = a + (i + 1) % n; ar += x * V[j, 1] - V[j, 0] * y; x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y)
        sg = 1.0 if ar > 0 else -1.0
        for yy in range(max(0, int(y0)), min(HH, int(y1) + 2)):
            for xx in range(max(0, int(x0)), min(WW, int(x1) + 2)):
                px, py = xx + .5, yy + .5; d = 1e9
                for i in range(n):
                    j = a + (i + 1) % n; ax, ay = V[a + i, 0], V[a + i, 1]; ex, ey = V[j, 0] - ax, V[j, 1] - ay; L = math.hypot(ex, ey)
                    if L < 1e-6: continue
                    d = min(d, sg * (ex * (py - ay) - ey * (px - ax)) / L)
                    if d < gap - .5: break
                q = cl(d - gap + .5) * A[k]
                if q > 0: mixp(dst, yy, xx, C[k, 0], C[k, 1], C[k, 2], q)


def cells(f, V, off, C, a=1.0, gap=0.0):
    """Тысячи выпуклых кусков разом: V — вершины подряд, off — где чей кусок начинается, gap — сколько точек отступить от края."""
    n = len(off) - 1; C = np.asarray(C, float); _cells(f, np.asarray(V, float), np.asarray(off, np.int64), np.broadcast_to(C, (n, 3)).copy() if C.ndim == 1 else C, np.broadcast_to(np.asarray(a, float), n).copy(), float(gap))
