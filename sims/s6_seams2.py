"""Стыки вокруг новых сцен №2 («яйцо и монеты») и №3 («300 глаз») ролика s2d06. Отдельный файл: правка здесь не пересобирает остальные стыки (они следят за s6_seams.py).
Договор тот же: функция (join, a, z, k, u) — кадр уходящей сцены, кадр следующей, номер кадра и доля от 0 до 1 → готовый кадр."""
import math
import numpy as np
from numba import njit
from scipy.ndimage import find_objects
from s4_fast import CX, CY, FPS, H, W
from s4_seams import X0, _iris, io, mask, mix, soft


def snuff(s, a, z, k, u):
    """№2→3: картинка с яйцом стягивается в светлячка следующей сцены, а вокруг уже темнота, и в ней открываются глаза."""
    (x, y), _ = s.Z.light(k / FPS); q = io(u); M, E = mask(); _iris(M, E, CX + (x - CX) * q, CY + (y - CY) * q, 12 + 880 * (1 - soft(u)), 0.0, 0, 0.0, 3.0 + 7.0 * (1 - u), True); return mix(a, z, M, E, (255, 206, 92))


@njit(cache=True)
def _duck(o, a, own, G, w, x0, y0, P, r, K, B, order):
    """Каждая голова сжимается к своей середине в K раз и проваливается вниз. G — щели между головами: они просто переходят в следующую сцену (w)."""
    for y in range(o.shape[0]):
        for x in range(712, o.shape[1]):
            g = G[y, x] * (1 - w)
            if g > 0:
                for c in range(3): o[y, x, c] += (a[y, x, c] - o[y, x, c]) * g
    n = own.shape[0]
    for i in order:
        k = K[i]
        if k < .03: continue
        px, py = P[i, 0], P[i, 1]; ty = py + (1 - min(1.0, k)) * r[i] * .9
        for y in range(max(0, int(ty + (B[i, 0] - py) * k - 1)), min(o.shape[0], int(ty + (B[i, 1] - py) * k + 2))):
            for x in range(max(712, int(px + (B[i, 2] - px) * k - 1)), min(o.shape[1], int(px + (B[i, 3] - px) * k + 2))):
                v = 0.0
                for e in range(4):
                    l, j = int((px + (x + .25 + .5 * (e & 1) - px) / k - x0) * 2), int((py + (y + .25 + .5 * (e >> 1) - ty) / k - y0) * 2)
                    if 0 <= l < n and 0 <= j < n and own[j, l] == i: v += .25
                if v <= 0: continue
                X, Y = px + (x + .5 - px) / k - .5, py + (y + .5 - ty) / k - .5; l, j = int(math.floor(X)), int(math.floor(Y)); fx, fy = X - l, Y - j
                if l < 0 or j < 0 or l >= a.shape[1] - 1 or j >= a.shape[0] - 1: continue
                for c in range(3): q = (a[j, l, c] * (1 - fx) + a[j, l + 1, c] * fx) * (1 - fy) + (a[j + 1, l, c] * (1 - fx) + a[j + 1, l + 1, c] * fx) * fy; o[y, x, c] += (q - o[y, x, c]) * v


def duck(s, a, z, k, u):
    """№3→4: малышей заметили — все 150 голов прячутся одна за другой от середины к краям, за ними уже песочные часы."""
    if s.mem is None:
        import s6_eyes as E
        q = s.A.q; own = q["own"]; B = np.array([(v[0].start / 2 + E.Y0, v[0].stop / 2 + E.Y0, v[1].start / 2 + E.X0, v[1].stop / 2 + E.X0) for v in find_objects(own.astype(np.int32) + 1)], float); G = np.ones((H, W), np.float32); n = own.shape[0] // 2; g = (own < 0).reshape(n, 2, n, 2).mean((1, 3)); ya, xa = max(0, E.Y0), E.X0; g = g[ya - E.Y0:][: H - ya]; G[ya:ya + g.shape[0], xa:xa + n] = g; rg = np.random.default_rng(4); P = q["P"].astype(float); s.mem = own, G, E.X0, E.Y0, P, q["r"].astype(float), B, np.argsort(q["r"]), .50 * np.hypot(*(P - (CX + 6, CY - 30)).T) / 520 + .10 * rg.random(len(P))
    own, G, x0, y0, P, r, B, order, t = s.mem; q = np.clip((u - t) / .34, 0, 1); K = 1 - q * q * (2.9 * q - 1.9); _duck(z, a, own, G, float(io(u * 2.5)), x0, y0, P, r, K, B, order); return z
