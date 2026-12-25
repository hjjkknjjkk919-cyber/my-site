"""s2d06 №3 «Витраж»: каждый отскок становится стеклом — линия полёта превращается в стенку, за ней цветное стекло; поймает ли шарик сам себя. Откуда: «Lull Loops» rf8lQc8Zzkc, 3-я механика, 0:48–1:00.
С кадров снято: шарик летит прямо (тяжести нет), отрезок между двумя отскоками — новая стенка, свободного места 97 % → 69 % → … Своё: линия полёта видна, стекло с прожилками и свинцом, счётчик, в конце пойманный шарик зажигает всё окно.
python3 s6_glass.py search | sim [шаг хорды, °] | sheet [сек…] | ref <раскадровка> | check | render"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, OUT, RED, WHITE, YELLOW, Fast, Rec, main, circle, ease, ball, shape, dot, H, W

SPEC = dict(tag="s6_glass", ref="Lull Loops rf8lQc8Zzkc, «Every Bounce Becomes Stained Glass», 0:48–1:00")
C = np.array([1235.0, 540.0]); RI = 482.0; RB = 21.0; V0 = 1150.0; TT = 15.4                 # V0 — скорость в начале; от каждого удара шарик теряет чуть скорости, запирается на TT-й секунде


def cut(q, a, b, keep):
    """Разрезать выпуклый многоугольник прямой a–b: (часть, где keep, отрезанная часть)."""
    d = b - a; n = np.array([-d[1], d[0]]) / np.hypot(*d); s = (q - a) @ n; k = 1.0 if (keep - a) @ n > 0 else -1.0; P, N = [], []
    for u, w, su, sw in zip(q, np.roll(q, -1, 0), s * k, np.roll(s * k, -1)):
        (P if su >= 0 else N).append(u)
        if (su >= 0) != (sw >= 0): x = u + (w - u) * su / (su - sw); P.append(x); N.append(x)
    return np.array(P), np.array(N)


area = lambda q: .5 * abs(np.dot(q[:, 0], np.roll(q[:, 1], -1)) - np.dot(q[:, 1], np.roll(q[:, 0], -1))) if len(q) > 2 else 0.0
def edges(q): d = np.roll(q, -1, 0) - q; L = np.hypot(*d.T); m = L > 1e-9; n = np.c_[d[m, 1], -d[m, 0]] / L[m][:, None]; c = q.mean(0); s = np.sign(((q[m] - c) * n).sum(1)); n = n * s[:, None]; return n, (q[m] * n).sum(1)      # внешние нормали и расстояния


def fly2(p, a):
    """Полёт от удара к удару, время пока — пройденный путь. → путь [(s, x, y)], стёкла [(s, многоугольник, a, b)], удары, где заперт (0 — не заперт), остаток."""
    t0 = np.linspace(0, 2 * np.pi, 240, endpoint=False); q = np.c_[np.cos(t0), np.sin(t0)] * RI; p = np.array(p, float); v = np.array([math.cos(a), math.sin(a)]); s = 0.0; path = [(0.0, *p)]; panes = []; hits = []; last = None; wait = []; idle = 0
    for _ in range(600):
        n, d = edges(q); w = n @ v; T = np.where(w > 1e-9, np.maximum(d - RB - n @ p, 0) / np.maximum(w, 1e-9), 1e9); k = int(T.argmin()); best = None
        for c in wait:                                                             # линия станет стенкой, как только шарик от неё отойдёт
            e = c[1] - c[0]; m = np.array([-e[1], e[0]]) / np.hypot(*e); u, r = (p - c[0]) @ m, v @ m; z = 0.0 if abs(u) >= RB else (RB - u) / r if r > 1e-9 else (-RB - u) / r if r < -1e-9 else 1e9
            if z < T[k] - 1e-7 and (best is None or z < best[0]): best = (z, c)
        if best:
            z, c = best; p = p + v * z; s += z; wait = [o for o in wait if o is not c]; keep, off_ = cut(q, c[0], c[1], p)
            if len(keep) > 2 and len(off_) > 2 and area(off_) > 40: q = keep; panes.append((s, off_, c[0], c[1])); idle = 0
            if area(q) < 1.9 * math.pi * RB * RB: path.append((s, *p)); return path, panes, hits, s, q
            continue
        p = p + v * T[k]; s += T[k]; c = p + n[k] * RB; path.append((s, *p)); hits.append((s, *c, len(panes))); v = v - 2 * (v @ n[k]) * n[k]; v /= np.hypot(*v); idle += 1
        if last is not None and np.hypot(*(c - last)) > 6: wait = wait[-2:] + [(last, c)]
        last = c
        if idle > 7: return path, panes, hits, s if area(q) < .05 * math.pi * RI * RI else 0.0, q
    return path, panes, hits, 0.0, q


def regions(G):
    """Свободное место после каждого нового стекла."""
    t0 = np.linspace(0, 2 * np.pi, 240, endpoint=False); q = np.c_[np.cos(t0), np.sin(t0)] * RI; r = []
    for g in G: m = g[1].mean(0); A, N = cut(q, g[2], g[3], m); q = N; r.append(q)
    return r


def clock(P, tt):
    """Путь → время: каждый удар отнимает одну и ту же долю скорости, доля подобрана так, чтобы шарик заперся на TT."""
    S_ = np.array([p[0] for p in P]); L = np.diff(S_); lo, hi = .80, 1.0
    for _ in range(50): f = (lo + hi) / 2; T = np.r_[0, np.cumsum(L / (V0 * f ** np.arange(len(L))))]; lo, hi = (f, hi) if T[-1] > TT else (lo, f)
    return f, lambda s: np.interp(s, S_, T)


def rim(d):
    """Старт у края: шарик сперва обходит круг хордами по d градусов — окно собирается от каймы к середине, как роза собора."""
    g = lambda u: (RI - RB) * np.array([math.cos(math.radians(u - 90)), math.sin(math.radians(u - 90))]); v = g(d) - g(0); return fly2(g(0) + v * .5, math.atan2(v[1], v[0]))


def search():
    r = []; tot = math.pi * RI * RI
    for d in np.arange(28, 125, .1):
        P, G, Ht, t, q = rim(d)
        if not t or len(G) < 14: continue
        o = [4 * math.pi * area(u) / np.hypot(*(np.roll(u, -1, 0) - u).T).sum() ** 2 for u in regions(G)]; A = max(area(g[1]) for g in G) / tot; r.append((round(float(np.mean(o)) + .009 * min(len(G), 45) - A, 3), round(float(d), 1), "стёкол", len(G), "округлость", round(float(np.mean(o)), 2), round(float(min(o)), 2), "самое большое", round(A, 3)))
    r.sort(reverse=True); print("найдено", len(r)); [print(*q[1:]) for q in r[:16]]


def sim(d=44.2):
    P, G, Ht, tt, q = rim(d); f_, ck = clock(P, tt); P = [(float(ck(p[0])), *p[1:]) for p in P]; G = [(float(ck(g[0])), *g[1:]) for g in G]; Ht = [(float(ck(q_[0])), *q_[1:]) for q_ in Ht]; tt = P[-1][0]; T = np.array([p[0] for p in P]); X = np.array([p[1:] for p in P]); n = int((tt + 2.6) * FPS); rec = Rec(); tot = math.pi * RI * RI; tg = np.array([g[0] for g in G]); f = 1 - np.r_[0, np.cumsum([area(g[1]) for g in G])] / tot; en = q.mean(0)
    for i in range(n):
        t = i / FPS; p = np.array([np.interp(min(t, tt), T, X[:, k]) for k in (0, 1)]); k = ease((t - tt) / .30); p = p + (en - p) * k + C; rec.shot(p[None], np.array([RB]), np.array([True]), cnt=100 * f[np.searchsorted(tg, t, "right")] if t < tt + .30 else 0.0)
    m = max(len(g[1]) for g in G); Q = np.full((len(G), m, 2), np.nan); [Q.__setitem__((i, slice(0, len(g[1]))), g[1]) for i, g in enumerate(G)]; rec.save(3, tg=tg, Q=Q, ab=np.array([(*g[2], *g[3]) for g in G]), hits=np.array(Ht), tt=tt, last=q, cen=en); print("заперт на", round(tt, 2), "с, стёкол", len(G), "осталось", round(f[-1] * 100, 2), "%")


def sweep(c): return 1.12 + .78 * (float(np.dot(c, (.83, .56))) / RI + .95) / 1.9      # когда до стекла дойдёт второй свет: солнце проходит окно слева сверху направо вниз


K = 2; S0 = 1010                                                                  # полотно стекла: S0×S0 вокруг круга, вдвое крупнее


class Scene(Fast):
    NO = 3; ROWS = [[("EVERY BOUNCE", WHITE)], [("BECOMES", WHITE), ("GLASS.", RED)], [("WILL IT TRAP", WHITE)], [("ITSELF?", RED)]]; LABEL = "FREE SPACE"; SIZE = 86; fmt = staticmethod(lambda v: f"{v}%"); EVERY = 1

    def setup(s):
        z = s.z; s.tt = float(z["tt"]); s.G = [q[~np.isnan(q[:, 0])] for q in z["Q"]] + [z["last"]]; s.tg = np.r_[z["tg"], s.tt + .30]; q = np.random.default_rng(8); s.o = C - S0 / 2; n = S0 * K; s.tex = np.zeros((n, n), np.float32)
        for c, a in ((9, .62), (26, .30), (90, .08)): g = Image.fromarray((q.random((c, c)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC); s.tex += np.asarray(g, np.float32) / 255 * a
        s.tex = (s.tex - s.tex.min()) / np.ptp(s.tex); J = [.985, .055, .115, .30, .43, .52, .60, .70, .80, .90]; s.col = [np.array(B.hue_rgb(np.array([J[(k * 3) % len(J)] + q.normal(0, .010)]) % 1)[0], np.float32) for k in range(len(s.G))]; s.dist = [float(np.hypot(*g.mean(0))) / RI for g in s.G]; s.go = [sweep(g.mean(0)) for g in s.G]; s.A = []
        for k, g in enumerate(s.G):                                              # каждое стекло: рамка, маска со свинцовым кантом, цвет с прожилками
            P = (g + S0 / 2) * K; x0, y0 = np.floor(P.min(0)).astype(int) - 2; x1, y1 = np.ceil(P.max(0)).astype(int) + 3; x0, y0 = (x0 // K) * K, (y0 // K) * K; x1, y1 = x0 + -(-(x1 - x0) // K) * K, y0 + -(-(y1 - y0) // K) * K; m = Image.new("L", (x1 - x0, y1 - y0), 0); d = ImageDraw.Draw(m); L = [tuple(v) for v in P - (x0, y0)]; d.polygon(L, fill=255); d.line(L + L[:2], fill=0, width=5 * K); w = q.uniform(0, math.pi); yy, xx = np.mgrid[y0:y1, x0:x1]; st = .5 + .5 * np.sin((xx * math.cos(w) + yy * math.sin(w)) / (26.0 * K) + 7 * s.pad(s.tex, x0, y0, x1, y1)); v = .58 + .30 * s.pad(s.tex, x0, y0, x1, y1) + .07 * st
            e = np.asarray(m.filter(ImageFilter.GaussianBlur(7 * K)), np.float32) / 255; v = v * (.72 + .36 * np.clip((e - .45) / .5, 0, 1)); a = np.asarray(m, np.float32) / 255; f = lambda u: u.reshape((y1 - y0) // K, K, (x1 - x0) // K, K).mean((1, 3)); s.A.append((x0 // K, y0 // K, f(a), f(a * v), f(a * np.clip(v * 2.6 - 1.75, 0, 1) ** 2)))
    def pad(s, T, x0, y0, x1, y1): n = len(T); return T[np.clip(np.arange(y0, y1), 0, n - 1)][:, np.clip(np.arange(x0, x1), 0, n - 1)]

    def draw(s, f, i, t):
        u = t - s.tt - .32
        for k in np.where(s.tg <= t)[0]:
            x, y, a, v, w = s.A[k]; x += int(s.o[0]); y += int(s.o[1]); e = t - s.tg[k]; g = min(1.0, .15 + e / .16); fl = max(0.0, 1 - e / .22) * .55; lit = float(np.clip((u - s.dist[k] * .75) / .30, 0, 1)) if u > 0 else 0.0; pk = float(np.exp(-((u - s.dist[k] * .75 - .12) / .13) ** 2) + .85 * np.exp(-((u - s.go[k]) / .10) ** 2)) if u > 0 else 0.0; h, l = v.shape; y0, x0 = max(0, -y), max(0, -x); sl = (slice(y + y0, min(H, y + h)), slice(x + x0, min(W, x + l))); r = (slice(y0, y0 + sl[0].stop - sl[0].start), slice(x0, x0 + sl[1].stop - sl[1].start)); b = .84 + .30 * lit + .30 * pk
            f[sl] = f[sl] * (1 - a[r][..., None] * g) + g * (v[r][..., None] * s.col[k] * b + (w[r][..., None] * (.22 + .22 * lit + .20 * pk) + a[r][..., None] * (fl + .10 * pk)) * 255)
        circle(f, *C, RI, 8.0, np.array(WHITE, float), 1.0); p, r, _ = s.at(i); x, y = p[0]; h = s.z["hits"]; q = h[h[:, 0] <= t]
        if len(q) and t < s.tt: a = q[-1, 1:3] + C; d = np.array([x, y]) - a; m = np.hypot(*d) + 1e-6; n = np.array([-d[1], d[0]]) / m * 1.6; shape(f, np.array([a + n, (x, y) + n, (x, y) - n, a - n]), WHITE, a=.70)
        if u > 0: g = float(np.exp(-((u - .05) / .16) ** 2)); dot(f, x, y, RB + 30 * g, WHITE, a=.35 * g)
        ball(f, x, y, float(r[0]), np.array([[236.0, 240.0, 255.0]]))


PAIRS = [(49, 1.0), (53, 5.8), (53, 7.0), (53, 9.0), (54, 12.0), (54, 16.5)]
if __name__ == "__main__": search() if sys.argv[1] == "search" else main(SPEC, sim, Scene, PAIRS, __file__, 494.0)
