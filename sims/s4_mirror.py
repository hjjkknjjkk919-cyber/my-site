"""s2d04 №17 «Один шарик и 16 зеркал»: шарик бьётся о круг, 15 отражений повторяют каждое движение, и все вместе плетут узор. Откуда: «Крокодил» Eg990emfefc, 17-я механика, 6:55–7:24.
С кадров снято: 16 точек (8 поворотов и зеркало), старт на 0,42 радиуса, первый удар через 0,35 с — пары встречаются на круге; линии чуть изогнуты (тянет к середине), в центре круглая дыра ≈ 0,2 радиуса; удар — новый цвет; 26 ударов.
Своё: узор замкнут — через 25 ударов каждая точка снова встречает своё отражение, и сетка из 400 нитей оказывается цветком: лепестки (ромбы через каждые десять нитей) загораются от середины к краю. Шёлк меняет цвет по радиусу, на круге остаются бусины. Звук — глухие струны: шарик бежит по уже натянутым линиям."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_17", ref="scratchpad/cmp/Eg990emfefc")
SEG = 25; RB = RI - 9; TURN = math.radians(135 + 45 * 27 / 50); BEND = .50; T0 = .30; A0, A1 = 1.04, .56; LIT = .95; NIT = 10; HOLD = .62; BOX = 1000; OX, OY = int(CX) - 500, int(CY) - 500


def arc(u):
    """Путь между двумя ударами: u от 0 до 1 → расстояние от центра и поворот (сила к середине, как пружина)."""
    a = TURN / 2; p = (np.asarray(u) * 2 - 1) * BEND; x, y = RB * math.cos(a) / math.cos(BEND) * np.cos(p), RB * math.sin(a) / math.sin(BEND) * np.sin(p); return np.hypot(x, y), np.arctan2(y, x) + a


def path(j, u): r, q = arc(u); return r, q + j * TURN - math.pi / 2                 # первый удар — наверху
def copies(r, q):
    """16 положений: 8 поворотов и зеркало → [16, …, 2]."""
    q = q + math.pi / 2; o = [];
    for m in range(16): a = (q if m % 2 == 0 else -q) + (m // 2) * math.pi / 4 - math.pi / 2; o.append(np.stack([r * np.cos(a), r * np.sin(a)], -1))
    return np.array(o)


def beats(): w = A0 * (A1 / A0) ** (np.arange(SEG) / (SEG - 1)); return np.r_[T0, T0 + np.cumsum(w)]


@njit(cache=True)
def crossings(A, L, u):
    """Сколько линий пересёк путь A и где (доли пути)."""
    o = []
    for l in range(len(L)):
        for i in range(len(A) - 1):
            x0, y0, x1, y1 = A[i, 0], A[i, 1], A[i + 1, 0], A[i + 1, 1]
            for k in range(L.shape[1] - 1):
                a, b, c, d = L[l, k, 0], L[l, k, 1], L[l, k + 1, 0], L[l, k + 1, 1]; e = (x1 - x0) * (d - b) - (y1 - y0) * (c - a)
                if abs(e) < 1e-9: continue
                s = ((a - x0) * (d - b) - (b - y0) * (c - a)) / e; t = ((a - x0) * (y1 - y0) - (b - y0) * (x1 - x0)) / e
                if 0 <= s < 1 and 0 <= t < 1: o.append(u[i] + s * (u[i + 1] - u[i]))
    return np.array(o)


def sim():
    b = beats(); F = int((b[-1] + LIT + HOLD) * FPS); u = np.linspace(0, 1, 41); L = np.array([copies(*path(j, u)) for j in range(SEG)]); X = []
    for j in range(1, SEG): c = crossings(L[j, 0], L[:j].reshape(-1, 41, 2), u); X += [(b[j] + (b[j + 1] - b[j]) * q, float(arc(q)[0]) / RI, j) for q in c if .01 < q < .99]
    t = np.arange(F) / FPS; k = np.searchsorted(b[1:], t, "right"); d = t - np.r_[0, b[1:]][k]; k = np.searchsorted(b[:-1], t, 'right'); d = t - np.r_[0, b][k]; cnt = np.where(k > 0, 16 * (k - 1) + np.minimum(16, np.ceil(d * 90 + .01)), 0)
    X = np.array(sorted(X)); np.savez(OUT / "s17.npz", cnt=cnt, beats=b, cross=X, done=b[-1]); print("кадров", F, "=", round(F / FPS, 2), "линий", 16 * SEG, "пересечений у одного шарика", len(X), "дыра", round(float(arc(.5)[0]) / RI, 3), "удары", b.round(2))


@njit(cache=True)
def silk(dst, L, C, w, gw, ga):
    """Нити с переливом: внутри одного слоя не удваиваются на стыках."""
    n, m = dst.shape[0], dst.shape[1]; cov = np.zeros((n, m), np.float32); glo = np.zeros((n, m), np.float32); col = np.zeros((n, m, 3), np.float32)
    for l in range(len(L)):
        for k in range(L.shape[1] - 1):
            x0, y0, x1, y1 = L[l, k, 0], L[l, k, 1], L[l, k + 1, 0], L[l, k + 1, 1]; ex, ey = x1 - x0, y1 - y0; e2 = ex * ex + ey * ey
            if e2 < 1e-9: continue
            for y in range(max(0, int(min(y0, y1) - gw)), min(n, int(max(y0, y1) + gw) + 1)):
                for x in range(max(0, int(min(x0, x1) - gw)), min(m, int(max(x0, x1) + gw) + 1)):
                    dx, dy = x + .5 - x0, y + .5 - y0; t = cl((dx * ex + dy * ey) / e2); d = math.hypot(dx - t * ex, dy - t * ey)
                    if d >= gw: continue
                    a, g = cl(w / 2 - d + .5), (1 - d / gw) ** 2 * ga
                    if a > cov[y, x] or (a == cov[y, x] and g > glo[y, x]):
                        for q in range(3): col[y, x, q] = C[l, k, q]
                    cov[y, x] = max(cov[y, x], a); glo[y, x] = max(glo[y, x], g)
    for y in range(n):
        for x in range(m):
            if glo[y, x] > 0:
                for q in range(3): dst[y, x, q] = min(255.0, dst[y, x, q] + (col[y, x, q] - dst[y, x, q]) * cov[y, x] + col[y, x, q] * glo[y, x] * (1 - cov[y, x]))


PAL = np.array([(255, 214, 92), (255, 150, 70), (255, 92, 110), (240, 80, 200), (150, 92, 255), (72, 120, 255), (50, 200, 255), (90, 240, 200)], float)
def tint(v): v = np.clip(np.asarray(v, float), 0, 1) * (len(PAL) - 1); i = np.minimum(len(PAL) - 2, v.astype(int)); return PAL[i] + (PAL[i + 1] - PAL[i]) * (v - i)[..., None]


class Scene(Fast):
    NO = 17; LABEL = "LINES"; EVERY = 2; ROWS = [[("ONE BALL.", WHITE)], [("16", RED), ("MIRRORS.", WHITE)], [("WHAT WILL IT", WHITE)], [("DRAW?", WHITE)]]

    def setup(s):
        s.b = s.z["beats"]; s.done = float(s.z["done"]); s.last(s.done + .30, "A FLOWER"); u = np.linspace(0, 1, 61); s.lay = [s.floor()]
        for j in range(SEG): f = s.lay[-1].astype(np.float32); s.thread(f, j, u); s.lay.append(np.clip(f + .5, 0, 255).astype(np.uint8))
        s.window()

    def color(s, j, r): return tint(.80 * j / (SEG - 1) + .20 * (np.asarray(r) / RI))
    def thread(s, f, j, u): r, q = path(j, u); P = copies(r, q) + 500; c = s.color(j, r); silk(f, P, np.repeat(c[None], 16, 0), 2.0, 7.0, .10)

    def floor(s):                                                               # зеркала: 16 еле видных лучей
        f = np.zeros((BOX, BOX, 3), np.float32); a = np.arange(16) * math.pi / 8; k = np.linspace(.02, .985, 12) * RI; L = np.stack([500 + k[None] * np.cos(a)[:, None], 500 + k[None] * np.sin(a)[:, None]], -1); silk(f, L, np.full((16, 12, 3), (40., 48, 66)), 1.6, 3.0, .0); return f.astype(np.uint8)

    def window(s):
        """Цветок: в координатах (угол ± h(r)) нити прямые, ромбы через каждые NIT нитей — лепестки."""
        y, x = np.mgrid[0:BOX, 0:BOX] + .5 - 500; r = np.hypot(x, y); q = np.arctan2(y, x) + math.pi / 2; u = np.linspace(.5, 1, 400); ru, hu = arc(u); hu = hu - hu[0]; ru, hu = np.r_[ru, RI + 9], np.r_[hu, hu[-1] + (hu[-1] - hu[-2]) * 9 / (ru[-1] - ru[-2])]; h = np.interp(r, ru, hu); step = NIT * math.radians(.9); A, D = (q + h) / step + .5, (q - h) / step + .5; ia, ib = np.floor(A), np.floor(D); ring = ia - ib; mid = np.interp(ring * step / 2, hu, ru); n = np.clip((mid - ru[0]) / (RI - ru[0]), 0, 1); along, across = (A - ia) - (D - ib), np.abs((A - ia) + (D - ib) - 1)
        P = np.array([(255, 236, 150), (255, 186, 70), (255, 118, 64), (255, 66, 110), (236, 54, 170), (150, 60, 235), (92, 70, 250)], float); g = n ** .85 * (len(P) - 1); i = np.minimum(len(P) - 2, g.astype(int)); c = P[i] + (P[i + 1] - P[i]) * (g - i)[..., None]; lo = .40 + .34 * (1 - n) ** 1.5; v = (lo + (1 - lo) * (1 - across) ** .8) * (.62 + .38 * (along * .5 + .5)); w = np.clip(1 - across * 5, 0, 1) * .30 * np.clip(along + .4, 0, 1); c = c * v[..., None] + 255 * w[..., None]
        s.inside = np.clip(RI + .5 - r, 0, 1)[..., None].astype(np.float32); hole = r < ru[0]; k = r / ru[0]; c = np.where(hole[..., None], np.array([255, 232, 146]) * (1.10 - .45 * k[..., None] ** 2), c); s.pane = (np.clip(c, 0, 255) * np.clip(RI + .5 - r, 0, 1)[..., None]).astype(np.float32); s.wait = np.where(hole, 0, .06 + .58 * n).astype(np.float32); s.vein = np.zeros((BOX, BOX, 3), np.float32); u = np.linspace(0, 1, 61); L = np.concatenate([copies(*path(j, u)) for j in range(SEG)]) + 500; silk(s.vein, L, np.full((len(L), 61, 3), 255.), 1.2, 2.2, .0); s.vein = s.vein[..., :1] / 255 * np.clip((r - ru[0] * .98) / 90, 0, 1)[..., None]

    def at(s, i):
        t = min(i / FPS, s.done - 1e-6); j = int(np.searchsorted(s.b, t, "right")) - 1; u = (t - s.b[j]) / (s.b[j + 1] - s.b[j]) if j >= 0 else 1 - (T0 - t) / A0; p = copies(*path(j, u)) + CC; return p, np.full(16, 9.0), np.arange(16)

    def draw(s, f, i, t):
        g = f[OY:OY + BOX, OX:OX + BOX]; j = int(np.searchsorted(s.b, t, "right")) - 1
        if t >= s.done:
            d = t - s.done; k = np.clip((d - s.wait) / .20, 0, 1)[..., None]; k = k * k * (3 - 2 * k); e = np.clip(1 - np.abs(d - s.wait - .12) / .16, 0, 1)[..., None] ** 2; old = s.lay[-1].astype(np.float32); g[:] = old * (1 - k) + s.pane * k * (1 + .35 * e) * (1 - .34 * s.vein) + 26 * e * k * s.inside
        else:
            g[:] = s.lay[max(0, j)]; u1 = (t - s.b[j]) / (s.b[j + 1] - s.b[j]) if j >= 0 else 1 - (T0 - t) / A0; u0 = 0.0 if j >= 0 else 1 - T0 / A0
            if u1 > u0 + 1e-4: s.thread(g, j if j >= 0 else 0, np.linspace(u0, u1, max(3, int(60 * (u1 - u0)) + 2)))
        circle(f, CX, CY, RI, 8.0, np.array(WHITE, float)); b = s.b[(s.b <= t) & (s.b < s.done + 9)]
        for k, w in enumerate(b): p = copies(np.array([RI + 4.0]), np.array([k * TURN - math.pi / 2]))[:, 0] + CC; e = max(0.0, 1 - (t - w) / .30); disc(f, p[:, 0], p[:, 1], np.zeros(16), np.full(16, 4.2 + 7 * e * e), np.repeat(s.color(min(k, SEG - 1), RI)[None], 16, 0), np.full(16, 1.0)); [shine(f, x, y, 46.0, np.array([255., 255, 255]), .8 * e * e) for x, y in p] if e > 0 else None
        if t < s.done + .10:
            p, *_ = s.at(i); a = 1 - ease((t - s.done) / .10); c = np.array([255., 255, 255])
            for m in range(15, -1, -1): shine(f, p[m, 0], p[m, 1], 40.0 if m else 58.0, c, (.42 if m else .60) * a); dot(f, p[m, 0], p[m, 1], (8.0 if m else 11.5) * a + .01, WHITE if m else YELLOW, 1.0)


if __name__ == "__main__": main(SPEC, sim, Scene, ((415.9, .30), (418.7, 3.2), (424.0, 8.0), (429.5, 12.2), (436.0, 16.9), (442.4, 21.0)), __file__)
