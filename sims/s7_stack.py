"""s2d07 №2 «Башня из шаров»: роняем 1, 2, 3 … 9 шаров стопкой, верхний улетает на (2ⁿ − 1)² метров. Откуда: Pink Simulations aYovv2EMLtw, «Taller stack, higher launch: will a ball ever reach space?», 2:00–2:37; тот же опыт — Neon Clash VExo1T82HAM, 5:27.
Из примера: правило, высоты 1 → 9 → 49 → 225 … м, вопрос про космос. Своё: одна неподвижная линейка высот (логарифм) со знакомыми вещами, которые загораются, когда шар их перелетел; полочка, с которой шары просто падают; восьмой не долетает чуть-чуть.
python3 s7_stack.py sim | sheet [сек…] | ref | check | render"""
import math, sys
import numpy as np
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, shine, stamp, pic, RED, WHITE, YELLOW, GREY, DIM, Fast, Rec, main, lay, plate, line, say, streak, rings, burst, splat, dot, box, shape, hue_rgb, io, back

SPEC = dict(tag="s7_stack", ref="Pink Simulations aYovv2EMLtw, стопка шаров всё выше, 2:00–2:37")
N = 9; GY = 1000.0; X0 = 930.0; RX = 1150.0; HI = np.array([(2.0 ** i - 1) ** 2 for i in range(N + 1)]); RB = 27.0 * .862 ** np.arange(N); DROP = 122.0; FALL = .30; GAP = [1.50, 1.62, 1.70, 1.75, 1.80, 1.88, 2.0, 2.75]; REL = -.10 + np.r_[0, np.cumsum(GAP)]; END = REL[-1] + 4.0
Y = lambda h: GY - 138.0 * np.log10(1 + np.maximum(h, 0) / .15)
UP = lambda i, n: (.46 + .085 * i) * (1.0 if n < 8 else 1.35 if n == 8 else 1.95)              # сколько секунд шар i летит вверх
MARK = [("HOUSE", 9.0), ("TREE", 25.0), ("STATUE OF LIBERTY", 93.0), ("EMPIRE STATE", 443.0), ("SKYDIVER", 3900.0), ("MT. EVEREST", 8849.0), ("JET", 11000.0), ("BALLOON", 39000.0), ("SPACE", 100000.0)]
COL = hue_rgb(np.array([.0, .055, .13, .30, .43, .52, .62, .76, .90])).astype(np.float32); STAGE = (752, 1912)


def height(i, n, u):
    """Высота шара i (снизу 1…n) через u секунд после своего толчка: вверх по параболе и обратно."""
    T = UP(i, n); s = np.clip(u / T, 0, None); up = np.clip(s, 0, 1) ** 1.7; dn = np.clip((u - T) / (.62 * T), 0, None); return HI[i] * np.where(s < 1, 1 - (1 - up) ** 2, 1 - dn ** 2)


def balls(t):
    """Все шары в миг t: x, y, радиус, цвет, номер попытки, номер шара."""
    o = []; rg = np.random.default_rng(8); D = -rg.uniform(112, 166, (N, N))                                    # к концу полёта шар левее полочки и просто падает мимо неё
    for n in range(1, N + 1):
        t0 = REL[n - 1]; r = RB[:n]; b = np.r_[0, np.cumsum(2 * r)][:n] + r                    # центры в стопке над полочкой
        if t < t0 - .42: continue
        if t < t0 + FALL:                                                              # стопка собирается по одному шару снизу вверх, висит миг и падает
            d = DROP * (1 - max(0.0, (t - t0) / FALL) ** 2)
            for k in range(n):
                g = float(back((t - t0 + .42 - .026 * k) / .15, 1.4))
                if g > .03: o.append((X0, GY - 6 - b[k] - d, r[k] * g, k, n))
            continue
        for k in range(n):
            u = t - t0 - FALL - .017 * k
            if u < 0: o.append((X0, GY - 6 - b[k], r[k], k, n)); continue
            h = float(height(k + 1, n, u)); T = UP(k + 1, n); y0 = GY - 6 - b[k]; tt = T * 1.62; dx = D[n - 1, k] * (u / tt) ** 1.4
            if h > 0: g = float(np.clip((GY - float(Y(h))) / max(1.0, GY - float(Y(HI[k + 1]))), 0, 1)); y = y0 + (float(Y(HI[k + 1])) - y0) * g if Y(HI[k + 1]) < y0 else y0 - (GY - float(Y(h))) * .55
            else: w = u - tt; v = 1250.0 + 40 * k; y = y0 + v * w + 1500 * w * w
            if n == N and k == N - 1: dx = 0.0 if u < T else dx
            if y < H + 40: o.append((X0 + dx, y, r[k], k, n))
    return o


def sim():
    rec = Rec(); n = int(END * FPS); top = 0.0; live = []
    for i in range(n):
        t = i / FPS
        for q in range(1, N + 1):
            u = t - REL[q - 1] - FALL - .017 * (q - 1)
            if u >= 0: top = max(top, float(height(q, q, min(u, UP(q, q)))))
        rec.shot(cnt=int(round(top))); live.append(top)
    ap = [float(REL[q - 1] + FALL + .017 * (q - 1) + UP(q, q)) for q in range(1, N + 1)]; L = np.array(live); lit = [float(np.argmax(L >= h - .5) / FPS) for _, h in MARK]
    rec.save(2, ap=ap, lit=lit, rel=REL); print("вершины на", np.round(ap, 2), "загораются на", np.round(lit, 2), "высоты", HI[1:].astype(int))


def icons():
    """Рисунки вещей у линейки: два состояния — тусклое и зажжённое."""
    y = {k: float(Y(h)) for k, h in MARK}; O = []
    def house(d, p, k, c, e): a, b = y["HOUSE"], GY; d.polygon(p([(1206, b), (1206, a + 74), (1258, a), (1310, a + 74), (1310, b)]), fill=c); d.line(p([(1194, a + 88), (1258, a), (1322, a + 88)]), fill=e, width=6 * k, joint="curve"); d.rectangle([*p([(1240, b - 74)])[0], *p([(1276, b)])[0]], fill=e); [d.rectangle([*p([(x, a + 98)])[0], *p([(x + 26, a + 128)])[0]], fill=e) for x in (1216, 1274)]
    def tree(d, p, k, c, e): a = y["TREE"]; d.rectangle([*p([(1351, GY - 120)])[0], *p([(1367, GY)])[0]], fill=e); [d.ellipse([*p([(1359 + x - r, a + q - r)])[0], *p([(1359 + x + r, a + q + r)])[0]], fill=c, outline=e, width=3 * k) for x, q, r in ((-26, 122, 36), (26, 122, 36), (-20, 78, 34), (22, 76, 34), (0, 42, 42))]
    def statue(d, p, k, c, e):
        a = y["STATUE OF LIBERTY"]; x = 1446; q = lambda v: p([(x + i, a + j) for i, j in v]); d.polygon(q([(-40, 385), (-40, 300), (-32, 300), (-32, 246), (32, 246), (32, 300), (40, 300), (40, 385)]), fill=c, outline=e, width=3 * k); d.polygon(q([(-25, 246), (-19, 150), (-15, 104), (-5, 92), (8, 92), (17, 104), (21, 150), (27, 246)]), fill=c, outline=e, width=3 * k)
        d.line(q([(-12, 108), (-21, 66), (-23, 34)]), fill=e, width=11 * k, joint="curve"); d.polygon(q([(-32, 34), (-14, 34), (-18, 22), (-28, 22)]), fill=e); d.polygon(q([(-29, 22), (-23, 0), (-17, 22)]), fill=(255, 196, 60, 255) if e[0] > 200 else e); d.ellipse([*q([(-7, 66)])[0], *q([(11, 90)])[0]], fill=e); [d.line(q([(2, 74), (2 + 19 * math.cos(g), 74 + 19 * math.sin(g))]), fill=e, width=3 * k) for g in np.linspace(-2.8, -.35, 6)]; d.line(q([(16, 116), (29, 140), (17, 156)]), fill=e, width=8 * k, joint="curve"); [d.line(q([(i, 244), (i * .5, 130)]), fill=e, width=2 * k) for i in (-12, 0, 13)]
    def empire(d, p, k, c, e):
        a = y["EMPIRE STATE"]; x = 1560; q = lambda v: p([(x + i, a + j) for i, j in v]); d.line(q([(0, 0), (0, 74)]), fill=e, width=4 * k); v = [(-9, 70), (-9, 96), (-22, 96), (-22, 134), (-34, 134), (-34, 300), (-46, 300), (-46, 479)]; d.polygon(q(v + [(-i, j) for i, j in v[::-1]]), fill=c, outline=e, width=3 * k)
        for j in range(146, 470, 15): [d.rectangle([*q([(i - 2.6, j)])[0], *q([(i + 2.6, j + 8)])[0]], fill=e) for i in ((-24, -12, 0, 12, 24) if j < 292 else (-36, -24, -12, 0, 12, 24, 36))]
    def everest(d, p, k, c, e):
        a = y["MT. EVEREST"]; v = [(1604, GY), (1650, 770), (1682, 660), (1706, 560), (1734, 470), (1756, 400), (1778, a), (1800, 396), (1822, 470), (1850, 540), (1880, 650), (1912, 740), (1912, GY)]; d.polygon(p(v), fill=c); d.line(p(v[:-1]), fill=e, width=4 * k, joint="curve"); s = [(1734, 470), (1756, 400), (1778, a), (1800, 396), (1822, 470), (1808, 458), (1797, 492), (1783, 452), (1768, 500), (1752, 458)]; d.polygon(p(s), fill=e)
        [d.line(p(z), fill=e, width=2 * k) for z in ([(1768, 500), (1748, 590), (1722, 690)], [(1797, 492), (1820, 600), (1838, 700)], [(1783, 470), (1788, 590), (1776, 720)])]
    def diver(d, p, k, c, e):
        a = y["SKYDIVER"]; x = 1330; q = lambda v: p([(x + i, a + j) for i, j in v]); d.pieslice([*q([(-46, -78)])[0], *q([(46, 6)])[0]], 180, 360, fill=c, outline=e, width=3 * k); [d.line(q([(i, -36), (0, 0)]), fill=e, width=2 * k) for i in (-45, -16, 16, 45)]; d.ellipse([*q([(-7, -8)])[0], *q([(7, 6)])[0]], fill=e); d.line(q([(0, 4), (0, 26)]), fill=e, width=8 * k); [d.line(q([(0, 25), (i, 44)]), fill=e, width=5 * k) for i in (-8, 9)]; [d.line(q([(0, 9), (i, -8)]), fill=e, width=4 * k) for i in (-15, 15)]
    def jet(d, p, k, c, e):
        a = y["JET"]; x = 1478; q = lambda v: p([(x + i, a + j) for i, j in v]); d.polygon(q([(-74, -30), (-58, -30), (-40, -8), (52, -8), (76, 2), (52, 11), (-58, 11), (-70, 2)]), fill=c, outline=e, width=3 * k); d.polygon(q([(-18, 4), (26, 4), (-22, 34), (-36, 34)]), fill=e); [d.ellipse([*q([(i - 3, -4)])[0], *q([(i + 3, 2)])[0]], fill=e) for i in range(-30, 50, 13)]
    def ballon(d, p, k, c, e): a = y["BALLOON"]; x = 1640; q = lambda v: p([(x + i, a + j) for i, j in v]); d.polygon(q([(-34, -14), (-26, 14), (-7, 40), (7, 40), (26, 14), (34, -14)]), fill=c); d.ellipse([*q([(-36, -52)])[0], *q([(36, 20)])[0]], fill=c, outline=e, width=3 * k); d.line(q([(-33, 2), (-7, 40), (7, 40), (33, 2)]), fill=e, width=3 * k, joint="curve"); [d.line(q([(i, 40), (i, 54)]), fill=e, width=2 * k) for i in (-5, 5)]; d.rectangle([*q([(-8, 54)])[0], *q([(8, 66)])[0]], fill=e); [d.arc([*q([(-i, -52)])[0], *q([(i, 20)])[0]], 90, 270 + 180, fill=e, width=2 * k) for i in (14,)]
    A = dict(HOUSE=(house, (255, 150, 90)), TREE=(tree, (104, 214, 108)), EMPIRE=(empire, (120, 190, 255)), STATUE=(statue, (110, 226, 196)), SKYDIVER=(diver, (255, 112, 146)), EVEREST=(everest, (226, 236, 255)), JET=(jet, (255, 214, 92)), BALLOON=(ballon, (255, 128, 96)))
    for m, _ in MARK[:-1]:
        fn, c = A[next(k for k in A if k in m)]; big = "EVEREST" in m; dim = pic(lambda d, p, k: fn(d, p, k, (20, 24, 36, 255), (84, 92, 116, 255)), (1160, 0, W, H)); lit = pic(lambda d, p, k: fn(d, p, k, tuple(int(v * (.17 if big else .34)) for v in c) + (255,), (*c, 255)), (1160, 0, W, H)); O.append((dim, lit, c))
    return O


TOP = {0: (1258, 754), 1: (1359, 700), 2: (1423, 620), 3: (1560, 528), 4: (1330, 350), 5: (1778, 342), 6: (1478, 329), 7: (1640, 240)}


def iss(d, p, k): x, y = 1745, float(Y(408000)); q = lambda v: p([(x + i, y + j) for i, j in v]); e = (206, 214, 230, 255); d.rectangle([*q([(-26, -5)])[0], *q([(26, 5)])[0]], fill=e); d.line(q([(-70, 0), (70, 0)]), fill=e, width=2 * k); [d.rectangle([*q([(i, j)])[0], *q([(i + 13, j + 24)])[0]], fill=(58, 92, 168, 255), outline=e, width=k) for i in (-70, -54, 41, 57) for j in (-28, 4)]; d.ellipse([*q([(-8, -11)])[0], *q([(8, 11)])[0]], fill=e)


class Scene(Fast):
    NO = 2; ROWS = [[("STACK BALLS.", WHITE)], [("DROP THEM.", WHITE)], [("HOW MANY", WHITE)], [("TO HIT", WHITE), ("SPACE?", RED)]]; LABEL = "TOP BALL FLEW"; SIZE = 92; EVERY = 2; fmt = staticmethod(lambda v: f"{v:,} m" if v < 10000 else f"{v / 1000:,.0f} km")

    def setup(s):
        q = np.random.default_rng(3); s.ic = icons(); s.st = np.c_[q.uniform(STAGE[0], STAGE[1], 170), 250 * q.random(170) ** 1.3, q.uniform(.7, 1.9, 170), q.uniform(0, 6.28, 170)]; s.iss = pic(iss, (1660, 60, 1830, 170)); s.ap, s.lit = s.z["ap"], s.z["lit"]; s.end = None; s.last(float(s.lit[-1]) + .02, "SPACE!")
        g = np.zeros((H, W, 3), np.float32); k = np.clip((np.arange(H) - 330) / 670, 0, 1)[:, None] ** 1.5; g[:, STAGE[0]:] += (k * np.array([[9, 26, 48]]))[:, None]; x = np.clip((np.arange(W) - STAGE[0]) / 90, 0, 1)[None, :, None]; s.sky = (g * x).astype(np.float32)
        s.pos = [balls(i / FPS) for i in range(s.n)]; s.tr = {}
        for i, P in enumerate(s.pos):
            for x, y, r, k, n in P: s.tr.setdefault((n, k), []).append((i, x, y))

    def draw(s, f, i, t):
        f += s.sky; sp = s.lit[-1]; w = float(io((t - sp) / .35)) if t > sp else 0.0
        a = .30 + .16 * np.sin(s.st[:, 3] + t * 2.2) + .5 * w; dot_ = s.st; [dot(f, x, y, r, (225, 232, 255), float(np.clip(v, 0, 1))) for (x, y, r, _), v in zip(dot_, a)]
        order = [5, 3, 2, 1, 0, 4, 6, 7]
        for m in order:
            dim, lit, c = s.ic[m]; u = t - s.lit[m]; on = float(np.clip(u / .14, 0, 1)) if u > 0 else 0.0; dx, dy, rot = {4: (9 * math.sin(t * .9), 4 * math.sin(t * 1.8), 0.0), 6: (-46 + 5.4 * t, 3 * math.sin(t * 1.3), 0.0), 7: (5 * math.sin(t * .6), 6 * math.sin(t * 1.1 + 1), 0.0)}.get(m, (0.0, 0.0, 0.0)); hop = 0.0 if u < 0 else -9 * math.exp(-5 * u) * math.sin(16 * u) * (m in (4, 6, 7))
            if on < 1: stamp(f, dim[0], dim[1] + dx, dim[2] + dy)
            if on > 0: stamp(f, lit[0], lit[1] + dx, lit[2] + dy + hop, 1.0, on)
            if 0 <= u < .5: x, y = TOP[m]; rings(f, x + dx, y + dy, u, 74, c, .4, 6); burst(f, x + dx, y + dy, u, 40 + m, 16, 420, c, .5, 4, 700)
        stamp(f, s.iss[0], s.iss[1] + 62 - 7.0 * t, s.iss[2])
        line(f, [(RX, GY + 3), (RX, 66)], 4, DIM)                                      # линейка
        for v, w_ in [(1, 16), (10, 26), (100, 26), (1000, 26), (10000, 26), (100000, 0)]:
            if w_: line(f, [(RX, float(Y(v))), (RX + w_, float(Y(v)))], 4, DIM)
        line(f, [(1168, GY + 3), (1912, GY + 3)], 6, (150, 158, 178))
        ys = float(Y(1e5)); c = tuple(np.array(DIM) * (1 - w) + np.array(YELLOW) * w); [line(f, [(x, ys), (min(x + 26, 1908), ys)], 5 if w > 0 else 4, c) for x in range(int(X0) - 180, 1908, 42)]; say(f, "SPACE", 1226, ys - 27, 34, c, at="lm"); say(f, "100 km", 1322, ys - 26, 24, c, .8, at="lm")
        for m, (x, y, at) in {0: (1258, 0, "mt"), 1: (1359, 0, "mt"), 2: (1446, 0, "mt"), 3: (1560, 0, "mt"), 5: (1800, 0, "mt")}.items(): col = s.ic[m][2] if t > s.lit[m] else (120, 128, 150); say(f, ("LIBERTY" if m == 2 else "EMPIRE ST." if m == 3 else "EVEREST" if m == 5 else MARK[m][0]), x, GY + 14, 25, col, at="mt")
        for n in range(1, N + 1):                                                         # рекорды
            u = t - s.ap[n - 1]
            if u < 0: continue
            y = float(Y(HI[n])); e = float(back(u / .16)); c = tuple(COL[n - 1]); fr = u < .16 or n == max(q for q in range(1, N + 1) if t >= s.ap[q - 1]); line(f, [(RX - 34 * e, y), (RX + 6, y)], 7 if fr else 5, c, 1.0 if fr else .75)
            if fr: say(f, Scene.fmt(int(HI[n])), RX - 46, y + 1, int(46 * min(1.12, e)) or 1, c, at="rm")
            rings(f, X0, y, u, 46, c, .3)
        box(f, X0, GY + 3, 92, 9, 6, (232, 236, 246), (150, 158, 178)); n = 1 + int(np.searchsorted(REL - .30, t, "right")) - 1; n = max(1, min(N, n)); u = t - (REL[n - 1] - .30); say(f, f"{n} BALL" + ("S" if n > 1 else ""), X0, GY + 48, int(44 * (1 + .22 * max(0.0, 1 - u / .2)) if n > 1 else 44), tuple(COL[n - 1]))
        for q in range(1, N + 1):
            ti = REL[q - 1] + FALL; u = t - ti
            if 0 <= u < .5: rings(f, X0, GY - 8, u, 70 + 10 * q, WHITE, .28, 6); burst(f, X0, GY - 10, u, 20 + q, 10 + 3 * q, 260 + 60 * q, (236, 240, 250), .42, 3.4, 1100, 3.3, 6.12)
        u = t - s.ap[7]
        if 0 <= u < 1.0: say(f, "SO CLOSE!", X0 - 4, float(Y(HI[8])) - 46, int(44 * float(back(u / .16))) or 1, WHITE, 1 - float(io((u - .8) / .2)))
        P = s.pos[i]; top = [(x, y, r) for x, y, r, k, n in P if k == n - 1 and x > 700]
        for x, y, r in top: shine(f, x, y, r + 34 + 16 * w, COL[n - 1].astype(np.float64) if len(top) == 1 else np.full(3, 200.0), .42)
        for x, y, r, k, n in P:
            T = [(a, b) for j, a, b in s.tr[(n, k)] if i - 9 <= j <= i]
            if len(T) > 2 and math.hypot(T[-1][0] - T[0][0], T[-1][1] - T[0][1]) > 2.2 * r: streak(f, T, r, tuple(COL[k]), .62 if k == n - 1 else .34)
        if P: a = np.array([(x, y, r) for x, y, r, *_ in P]); splat(f, a[:, 0], a[:, 1], a[:, 2], COL[[k for *_, k, _ in P]])


PAIRS = [(122, .4), (126, 5.0), (130, 9.0), (135, 12.5), (135.5, 18.5)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 500.0)
