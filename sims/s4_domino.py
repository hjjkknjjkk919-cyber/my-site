"""s2d04 №19 «Одно касание»: 1 000 костяшек домино по спирали к середине, каждая чуть больше прежней; последняя — великан. Упадёт ли он? Откуда: «Змея» 9rIpGvxLe84, 11-я механика, 4:02–4:23.
С кадров снято: спираль снаружи внутрь, 11 витков, начало наверху, волна по часовой; упавшие закрашиваются; упало 41, 251, 573, 963, 1 064 через ≈ 1, 6, 11, 16, 20 с.
Своё: костяшки растут к середине (одна валит ту, что чуть больше), волна идёт по закону √(размер), у каждого витка свой цвет и материал звука, а в середине — великан 6:6: качнулся, задумался и рухнул."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_19", ref="scratchpad/scan/sb/9rIpGvxLe84")
N = 1000; NA = 5; NS = N - 1 - NA; GAP = .47; PITCH = 1.07; HK = 1.75; TK = .17; RF = 264.0; LAST = 46.0; EXIT = math.radians(155); T0 = .28; WAVE = 18.1; PHI = math.radians(74); GL, GH, GT = 162.0, 324.0, 33.0


@njit(cache=True)
def spiral(L0, g):
    r, q = RI - L0 / 2 - 7, -math.pi / 2; o = np.zeros((NS, 3)); L = L0
    for k in range(NS):
        o[k, 0], o[k, 1], o[k, 2] = r, q, L
        if r < 60: return o, r - (NS - k), q
        d = GAP * L / r; q += d; r -= PITCH * L * d / (2 * math.pi); L *= g
    return o, r, q


def layout():
    """Размер первой костяшки и рост подобраны так, чтобы спираль сошла на внутренний круг ровно там, где поворот к великану."""
    def first(g):
        a, b = 4.0, 60.0
        for _ in range(50): m = (a + b) / 2; a, b = (m, b) if spiral(m, g)[1] > RF else (a, m)
        return a
    def miss(g): return (spiral(first(g), g)[2] - EXIT + math.pi) % (2 * math.pi) - math.pi
    G = np.linspace(1.0001, 1.0022, 200); e = np.array([miss(g) for g in G]); best = None
    for k in np.where((e[:-1] * e[1:] < 0) & (np.abs(e[:-1] - e[1:]) < 2))[0]:
        a, b = G[k], G[k + 1]
        for _ in range(40): m = (a + b) / 2; a, b = (m, b) if miss(m) * miss(a) > 0 else (a, m)
        s = spiral(first(a), a)[0]
        print('  вариант: первая', round(s[0, 2], 1), 'последняя', round(s[-1, 2], 1), 'витков', round((s[-1, 1] + math.pi / 2) / 2 / math.pi, 2))
        if best is None or abs(s[-1, 2] - LAST) < abs(best[0][-1, 2] - LAST): best = (s, int((s[-1, 1] + math.pi / 2) / (2 * math.pi)), (s[0, 2], (a - 1) * 1e3))
    S, n, v = best; r, q, L = S.T; X, Y, A = r * np.cos(q), r * np.sin(q), q + math.pi / 2 + np.arctan(PITCH * L / (2 * math.pi * r)); a = EXIT + math.pi / 2; x0, y0 = RF * math.cos(EXIT), RF * math.sin(EXIT); turn = 2 * math.pi - a; rho = y0 / (1 + math.sin(a - math.pi / 2)) if False else None
    c = lambda p: (x0 - p * math.sin(a), y0 + p * math.cos(a)); p = y0 / (1 - math.cos(a)); cx, cy = c(p); u = (np.arange(NA) + .5) / NA; h = a + turn * u; X2, Y2 = cx + p * np.sin(h), cy - p * np.cos(h); L2 = L[-1] * 1.06 ** np.arange(1, NA + 1); gx = cx + 74; print("витков", n, "первая", round(v[0], 1), "рост", round(1 + v[1] * 1e-3, 5), "последняя", round(L[-1], 1), "поворот радиус", round(p, 1), "великан стоит в x =", round(gx, 1))
    return np.r_[X, X2, gx], np.r_[Y, Y2, 0], np.r_[A, h, 2 * math.pi], np.r_[L, L2, GL]


def giant(t1):
    """Великан — обратный маятник: удар даёт ему чуть больше, чем нужно, чтобы перевалить через ребро."""
    c = math.atan(GT / GH); w2 = 9.5; o, v, h = 0.0, 0.0, 1 / 960; v = math.sqrt(2 * w2 * (1 - math.cos(c)) * 1.030); T, Q = [0.0], [0.0]; t = 0.0
    while o < math.pi / 2 and t < 6: v += w2 * math.sin(o - c) * h; o += v * h; t += h; T.append(t); Q.append(o)
    return t1 + np.array(T), np.array(Q)


def sim():
    X, Y, A, L = layout(); d = np.sqrt(L[:-1]); t = T0 + np.r_[0, np.cumsum(d)] * WAVE / d.sum(); T, Q = giant(t[-1]); slam = T[-1]; F = int((slam + 1.05) * FPS); f = np.arange(F) / FPS; cnt = np.searchsorted(t[:-1], f, "right") + (f >= slam); np.savez(OUT / "s19.npz", cnt=cnt, X=X, Y=Y, A=A, L=L, t=t, gt=T, gq=Q, done=slam); D = np.hypot(X[:, None] - X[None], Y[:, None] - Y[None])
    print("кадров", F, "=", round(F / FPS, 2), "удар по великану", round(t[-1], 2), "рухнул", round(slam, 2), "| по 2 с:", cnt[::120], "костяшек в секунду", round(1 / (t[1] - t[0])), "→", round(1 / (t[-2] - t[-3])))


@njit(cache=True)
def bone(dst, x, y, ux, uy, l, w, c0, c1, edge, a):
    """Костяшка: от основания (x, y) вперёд на l, шириной w; цвет от основания к верхнему краю, тёмная кромка."""
    cx, cy = x + ux * l / 2, y + uy * l / 2; e = math.hypot(l, w) / 2 + 1.5
    for py in range(max(0, int(cy - e)), min(dst.shape[0], int(cy + e) + 1)):
        for px in range(max(0, int(cx - e)), min(dst.shape[1], int(cx + e) + 1)):
            dx, dy = px + .5 - cx, py + .5 - cy; p, q = dx * ux + dy * uy, -dx * uy + dy * ux; d = max(abs(p) - l / 2, abs(q) - w / 2); v = cl(.5 - d) * a
            if v <= 0: continue
            k = cl(p / l + .5); m = 1 - .62 * cl(d + edge + .5) if edge > 0 else 1.0; mixp(dst, py, px, (c0[0] + (c1[0] - c0[0]) * k) * m, (c0[1] + (c1[1] - c0[1]) * k) * m, (c0[2] + (c1[2] - c0[2]) * k) * m, v)


IVORY = np.array([252., 245, 226]); PAL = np.array([(255, 96, 82), (255, 188, 56), (26, 200, 168), (74, 156, 255), (205, 96, 226)], float)


class Scene(Fast):
    NO = 19; LABEL = "FALLEN"; EVERY = 3; ROWS = [[("ONE PUSH.", WHITE)], [("EACH ONE BIGGER.", WHITE)], [("WILL THE GIANT", WHITE)], [("FALL?", RED)]]

    def setup(s):
        z = s.z; s.X, s.Y, s.A, s.L, s.t = z["X"] + CX, z["Y"] + CY, z["A"], z["L"], z["t"]; s.done = float(z["done"]); s.last(s.done + .06, "ALL 1,000!"); q = np.arctan2(z["Y"], z["X"]); s.turn = np.floor((np.unwrap(q[:-1]) - q[0]) / (2 * np.pi) + 1e-6).astype(int); s.off = None; r = np.random.default_rng(3); s.j = r.uniform(-1, 1, (N, 3)); s.dust = r.uniform(0, 1, (90, 4))

    def tilt(s, t):
        """Угол каждой костяшки: падает с ускорением, пока не ляжет на следующую, потом чуть подпрыгивает."""
        d = np.r_[np.diff(s.t), .1][:-1]; k = (t - s.t[:-1]) / (d * 5.5); k = np.clip(k, 0, 30); return PHI * np.where(k < 1, k ** 2.1, 1 - .045 * np.exp(-(k - 1) * 2.2) * np.abs(np.sin((k - 1) * 4.5)))

    def draw(s, f, i, t):
        d = t - s.done; hop = 0.0 if d < 0 else 7.0 * math.exp(-d / .10) * math.sin(min(d, .6) * 40); circle(f, CX, CY, RI, 8.0, np.array(WHITE, float), 1.0, .20 + (.55 * math.exp(-d / .2) if d > 0 else 0), 40.0); q = s.tilt(t); ux, uy = np.cos(s.A), np.sin(s.A)
        a = 1 - ease((t - s.t[-1]) / .5); x0, x1 = s.X[-1] + GT, s.X[-1] + GH; [box(f, u, CY + v, 7, 1.6, 1, (120, 128, 150), a=.8) for u in np.arange(x0 + 20, x1, 27) for v in (-GL / 2, GL / 2)]; [box(f, x1, CY + v, 1.6, 7, 1, (120, 128, 150), a=.8) for v in np.arange(-GL / 2 + 9, GL / 2, 25.7)]
        if t >= s.t[-1]: s.big(f, float(np.interp(t, s.z["gt"], s.z["gq"])), hop)
        else: s.big(f, 0.0, 0.0)
        for k in range(N - 2, -1, -1):
            L, v = s.L[k], q[k]; j = s.j[k] * hop * .55 if hop else (0, 0, 0); l = L * (TK * math.cos(v) + HK * math.sin(v)); c = PAL[s.turn[k] % 5] * (1.0 if k % 2 else .84); m = min(1.0, v / PHI * 1.6); e = IVORY * (1.0 if k % 2 else .93); c0, c1 = e + (c * .70 - e) * m, e + (np.minimum(255, c * 1.06) - e) * m; bone(f, s.X[k] + j[0], s.Y[k] + j[1], ux[k], uy[k], l, L * .92, c0, c1, 1.0 if L > 34 and m > .2 else 0.0, 1.0)
        u = t / T0; r = 9.0
        if u < 1.6: p = min(1, u); x, y = s.X[0] - 14 - 62 * (1 - p), s.Y[0] + .02 * 62 * (1 - p); b = 1 - ease((u - 1.15) / .4); dot(f, x, y, r * b + .01, YELLOW)
        if d > 0:
            m = np.exp(-d / .28); w = s.dust; e = np.array([[230, 224, 208]], float); b = np.array([(p, v) for p, v in zip(w[:, 0], w[:, 1])]); side = (w[:, 2] * 4).astype(int); lx = np.where(side == 0, x1, np.where(side == 1, x0 - 20, x0 + b[:, 0] * (x1 - x0))); ly = np.where(side < 2, CY + (b[:, 0] - .5) * GL, CY + np.where(side == 2, -1, 1) * GL / 2); g = 26 + 95 * w[:, 1] * (1 - math.exp(-d * 7)); vx, vy = np.where(side == 0, 1, np.where(side == 1, -.3, (b[:, 0] - .5))), np.where(side < 2, (b[:, 0] - .5) * 1.2, np.where(side == 2, -1, 1)); disc(f, lx + vx * g, ly + vy * g, np.zeros(90), 1.5 + 4.5 * w[:, 3] * m, np.repeat(e, 90, 0), np.full(90, .8 * m))

    def big(s, f, q, hop):
        x, y = s.X[-1], CY; l = GT * math.cos(q) + GH * math.sin(q); w = GL * (1 + .10 * math.sin(2 * q)); k = min(1.0, q / 1.2)      # пока падает, верхний край ближе к камере
        if q > .02: box(f, x + l / 2 + 10 * (1 - k), y + 14 * (1 - k) + 4, l / 2 + 6, w / 2 + 6, 10, (0, 0, 0), a=.55)
        box(f, x + l / 2, y, l / 2, w / 2, 7, IVORY * (.86 + .14 * k), IVORY * (.78 + .20 * k), 1.0, 2.5, (176, 160, 128)); p = GH * math.sin(q)
        if q > .05:
            o = x + GT * math.cos(q); box(f, o + p / 2, y, max(.6, 2.4 * math.sin(q)), w * .40, 1, (90, 84, 78))
            for h in (.25, .75):
                for a in (-.13, 0, .13):
                    for b in (-.27, .27): X = o + p * (h + a); self_r = 12.5; e = max(.05, math.sin(q)); shape(f, [(X + self_r * e * math.cos(v), y + w * b + self_r * math.sin(v)) for v in np.linspace(0, 2 * np.pi, 28)[:-1]], (222, 44, 58))


if __name__ == "__main__": main(SPEC, sim, Scene, ((242.0, 1.0), (247.0, 5.0), (251.9, 10.2), (256.8, 15.6), (260.5, 21.0)), __file__, 489)
