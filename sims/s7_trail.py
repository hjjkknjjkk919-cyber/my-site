"""След шара (слова 28.12.2026: «шару на первой обложке сделай красивый трейл»). Плоская лента кометой: у шара широкая, к хвосту тонкая, цвета радуги идут от цвета шара, посередине светлая жила, рядом отлетают крошки-шарики. Без свечения.
Только для обложки (s7_cover.py): «да не в ролике … в обложке бро» (28.12.2026)."""
import math
import numpy as np
from numba import njit
from s3_base import hue_rgb, splat


STRIPES = np.array([(255, 66, 72), (255, 146, 40), (255, 222, 60), (74, 220, 96), (64, 156, 255), (166, 92, 255)], float); FIRE = np.array([(255, 250, 214), (255, 214, 70), (255, 138, 34), (226, 52, 30), (96, 14, 22)], float)


@njit(cache=True)
def ribbon(f, X, Y, A, C, r, power, style):
    """Лента по точкам X, Y (от хвоста к шару), возраст A 1 → 0, цвета C по точкам, r — радиус шара."""
    n = len(X); m = r * 1.1; x0, x1 = max(0, int(X.min() - m)), min(f.shape[1], int(X.max() + m) + 1); y0, y1 = max(0, int(Y.min() - m)), min(f.shape[0], int(Y.max() + m) + 1)
    for y in range(y0, y1):
        for x in range(x0, x1):
            best = 1e9; ba = 1.0; bi = 0; bt = 0.0; bw = 1.0; bs = 1.0
            for i in range(n - 1):
                dx, dy = X[i + 1] - X[i], Y[i + 1] - Y[i]; L = dx * dx + dy * dy; t = 0.0 if L < 1e-9 else min(1.0, max(0.0, ((x + .5 - X[i]) * dx + (y + .5 - Y[i]) * dy) / L)); a = A[i] + (A[i + 1] - A[i]) * t; w = r * .94 * (1 - a) ** .62 + .01
                if style == 2: w *= 1 + a * (.20 * math.sin(26 * a + 1.3) + .16 * math.sin(47 * a + .4))                       # огонь: край языками
                d = math.hypot(x + .5 - X[i] - dx * t, y + .5 - Y[i] - dy * t) / w
                if d < best: best = d; ba = a; bi = i; bt = t; bw = w; bs = 1.0 if dx * (y + .5 - Y[i]) - dy * (x + .5 - X[i]) > 0 else -1.0
            if best * bw > bw + 1: continue
            e = min(1.0, max(0.0, (1 - best) * bw + .5)); al = e * power * min(1.0, 1.25 * (1 - ba) ** .75)
            if al <= .003: continue
            g = 1.0; h = 0.0
            if style == 0: s1 = min(1.0, max(0.0, (.70 - best) * bw + .5)); s2 = min(1.0, max(0.0, (.30 - best) * bw + .5)); g = .72 + .28 * s1; h = .50 * s2 * (1 - ba)
            u = min(5.999, max(0.0, (bs * best + 1) * 3)); k = int(u); v = min(1.0, max(0.0, (u - k) * bw / 3 + .5)) if u - k < .5 else min(1.0, max(0.0, (u - k - 1) * bw / 3 + .5)); k2 = min(5, max(0, k - 1 if u - k < .5 else k + 1))
            for c in range(3):
                if style == 1: q = STRIPES[k, c] * v + STRIPES[k2, c] * (1 - v) if u - k < .5 else STRIPES[k, c] * (1 - v) + STRIPES[k2, c] * v                 # шесть полос вдоль следа
                elif style == 2:
                    z = min(1.0, best * .72 + ba * .62) * 3.999; j = int(z); q = FIRE[j, c] + (FIRE[j + 1, c] - FIRE[j, c]) * min(1.0, max(0.0, (z - j) * 3 - 1))
                else: q = (C[bi, c] + (C[bi + 1, c] - C[bi, c]) * bt) * g; q += (255 - q) * h
                f[y, x, c] = f[y, x, c] * (1 - al) + q * al


def comet(f, path, r, hue, power=1.0, span=.62, i0=0, seed=3, crumbs=True, style=0):
    """path — точки по порядку, последняя — сам шар; i0 — номер кадра последней точки (крошки привязаны к месту, где отлетели)."""
    P = np.asarray(path, float); n = len(P)
    if n < 3 or power < .02 or np.hypot(*(P[-1] - P[0])) + np.hypot(*np.diff(P, axis=0).T).sum() < r * .5: return
    A = np.linspace(1, 0, n); C = hue_rgb((hue + span * A ** .9) % 1).astype(np.float64); 
    if style == 3:                                                              # бусы: уменьшенные копии шара, одна за другой
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; o = []; x = 0.0; rr = float(r)
        while x < L[-1] and rr > 1.5: a = x / L[-1]; rr = r * (1 - a) ** .75; q = [np.interp(L[-1] - x, L, P[:, c]) for c in (0, 1)]; o.append((*q, rr, *(hue_rgb([(hue + span * a) % 1])[0] * power))) if x else None; x += rr * .62
        o = np.array(o[::-1]); splat(f, o[:, 0], o[:, 1], o[:, 2], o[:, 3:].astype(np.float32)); return
    ribbon(f, P[:, 0], P[:, 1], A, C, float(r), float(power), style)
    if crumbs:
        o = []; rg = np.random.default_rng(seed)
        off = rg.uniform(-1, 1, (997, 3)); V = np.gradient(P, axis=0); V /= np.hypot(*V.T)[:, None] + 1e-9
        for k in range(1, n - 2):
            e = i0 - (n - 1 - k)
            if e % 3: continue
            u = off[(e * 7) % 997]; a = A[k]; w = r * (1 - a) ** .62; q = P[k] + np.array([-V[k, 1], V[k, 0]]) * np.sign(u[0]) * (w * .9 + r * (.18 + .55 * abs(u[0])) * a ** .5); z = r * (.07 + .09 * abs(u[1])) * (1 - a) ** .5 * min(1, a * 5); o.append((*q, z, *((hue_rgb([(hue + span * a) % 1])[0] if style != 2 else FIRE[1 + int(a * 2.9)]) * power)))
        if o: o = np.array(o); splat(f, o[:, 0], o[:, 1], o[:, 2], o[:, 3:].astype(np.float32))


def flown(p, v, g, sec, step=1 / 60):
    """Путь до первого кадра: шар летел по дуге под той же тяжестью."""
    t = np.arange(-sec, step / 2, step); return np.stack([p[0] + v[0] * t, p[1] + v[1] * t + .5 * g * t * t], 1)
