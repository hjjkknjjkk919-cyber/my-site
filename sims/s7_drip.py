"""s2d07 №13 «Капли в пещере»: каждая капля чуть удлиняет сосульку сверху и сталагмит снизу. Когда они встретятся? Откуда: Vivid xPtsWexEtdw, 7:03–7:34 (девять пар, каждая капля звучит).
Своё: счёт в годах (настоящая скорость роста — 0,13 мм в год с каждой стороны), формы по настоящим законам роста (сосулька z ~ r^(4/3), сталагмит — кривая Дрейбродта), цветные слои, как годовые кольца; на последней встрече просыпаются летучие мыши.
python3 s7_drip.py sim | sheet [сек…] | ref <кадры> | render"""
import math, sys
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, burst, line, dot, disc, shine, shape, plate, lay, streak, cl, mixp, io

SPEC = dict(tag="s7_drip", ref="Vivid xPtsWexEtdw, капли в пещере, девять пар, 7:03–7:34")
END, LAST, YEARS = 19.6, 16.9, 20000.0; G = 1400.0; LATE = 1.38                               # LAST — миг последней встречи; годы идут ровно
#        x,   верх, низ,  полширины, миг встречи, капель в секунду
COL = [(x, 30.0, 1024.0, r, tm, q) for x, _, _, r, tm, q in [(838, 118, 962, 27, 9.6, 1.9), (946, 96, 978, 31, 12.5, 2.2), (1056, 84, 946, 28, 6.7, 2.5), (1168, 74, 984, 34, 14.6, 1.8), (1322, 66, 992, 46, LAST, 2.7), (1470, 74, 980, 32, 11.1, 2.0), (1578, 88, 950, 28, 8.1, 2.4), (1690, 100, 976, 31, 13.6, 2.1), (1808, 120, 960, 27, 15.7, 1.7)]]
NC = len(COL); BAND, OLD = .52, 8.0                       # слой — 0,52 с (613 лет); OLD — сколько секунд отдано тому, что выросло до начала счёта
KEY = [(-8, (58, 34, 44)), (-3, (104, 54, 52)), (0, (170, 74, 56)), (2.5, (240, 128, 62)), (5, (255, 202, 104)), (7.4, (255, 242, 208)), (9.6, (122, 222, 206)), (12, (48, 150, 214)), (14.2, (98, 92, 220)), (16, (196, 94, 214)), (18, (255, 132, 170)), (21, (255, 214, 216))]
AGATE = np.array([[np.interp(v, [k[0] for k in KEY], [k[1][c] for k in KEY]) * (1.0 if j % 2 else .80) for c in range(3)] for j, v in enumerate(np.arange(-OLD, 24, .52))])


def sim(seed=3.0):
    """Каждая пара: шаг за каплю подобран так, что встреча случится точно в своё время; падает капля по-настоящему, поэтому к концу стук чаще."""
    rg = np.random.default_rng(int(seed)); n = int(END * FPS); L = np.zeros((n, NC, 2)); D = []; t_ = np.arange(n) / FPS
    for c, (x, y0, y1, r, tm, rate) in enumerate(COL):
        gap = y1 - y0; start = .20 * gap + rg.uniform(-14, 14), .13 * gap + rg.uniform(-10, 10); per = 1 / rate; m = int((tm - .15) / per); rest = gap - sum(start); T = tm - np.arange(m)[::-1] * per; a, b = [], []; up, dn = start; k = rest / (2 * m)
        for i, land in enumerate(T):                                              # капля сорвалась так, чтобы упасть вовремя
            up_, dn_ = start[0] + k * (i + 1), start[1] + k * i; h = max(0.0, gap - up_ - dn_); fall = math.sqrt(2 * h / G); a.append(land - fall); b.append(land); D.append((land - fall, land, c, x, y0 + up_, y1 - dn_))
        a, b = np.array(a), np.array(b); e = lambda q: np.clip((t_[:, None] - q) / .16, 0, 1); f = lambda u: u * u * (3 - 2 * u); L[:, c, 0] = start[0] + k * f(e(a - .10)).sum(1); L[:, c, 1] = start[1] + k * f(e(b)).sum(1)
    D = np.array(sorted(D)); rec = Rec(); [rec.shot(cnt=int(round(min(1.0, t / LAST) * YEARS / 10) * 10)) for t in t_]; print("капель", len(D), "встречи", [round(c[4], 1) for c in sorted(COL, key=lambda q: q[4])], "лет:", [int(c[4] / LAST * YEARS) for c in sorted(COL, key=lambda q: q[4])]); rec.save(13, L=L, D=D)


@njit(cache=True)
def grow(dst, x0, yt, yb, R, L1, L2, T1, T2, S1, S2, tc, t, thick, w3, k, pal, band, old, sway, wet, wy, lit):
    """Пара «сосулька + сталагмит» с цветными слоями: слой пикселя — миг, когда поверхность через него прошла."""
    M = int(R * 1.75) + 12; np_ = len(pal)
    for y in range(max(0, int(yt - 6)), min(dst.shape[0], int(yb + 6))):
        ax = x0 + sway * math.sin(y / 61.0 + x0); fl = R * (1 + .55 * math.exp(-(yb - y) / 46.0)) + thick
        for x in range(max(0, int(ax - M)), min(dst.shape[1], int(ax + M) + 1)):
            r = abs(x + .5 - ax); q = max(0.0, r - thick); n1 = (y + .5 - yt) + 2.05 * q ** (4 / 3) * (30.0 / R) ** .5; g1 = 2.05 * 4 / 3 * q ** (1 / 3) * (30.0 / R) ** .5; d1 = L1 - n1; w = 1 - q / fl
            if w > .002: s = math.sqrt(max(0.0, 1 - w * w)); f2 = fl * (math.log((1 + s) / w) - s); n2 = (yb - y - .5) + f2; g2 = s / w; d2 = L2 - n2
            else: n2 = 1e9; g2 = 1e3; d2 = -1e9
            e1, e2 = d1 / math.sqrt(1 + min(g1, 60.0) ** 2), d2 / math.sqrt(1 + min(g2, 60.0) ** 2) if d2 > -1e8 else -1e3; h = max(0.0, k - abs(e1 - e2)) / k; e = max(e1, e2) + h * h * k / 4; T = min((n1 - S1) / T1, (n2 - S2) / T2)
            if w3 > 0:                                                           # срослись: перемычка толстеет слой за слоем
                e3 = w3 - r; h = max(0.0, k - abs(e - e3)) / k; e = max(e, e3) + h * h * k / 4
                if T > tc: T = tc + 5.0 * min(1.0, r / (.70 * R))
            v = cl(e + .5)
            if v <= 0: continue
            u = max(0.0, (T + old) / band); i = min(np_ - 2, int(u)); z = cl((u - i - .84) / .16); c0, c1 = pal[i], pal[i + 1]; side = (x + .5 - ax) / (R * 1.1); sh = .98 - .16 * side + (.12 if side < -.40 else 0.0); ink = cl((e - 3.0) / 1.2)
            a = cl(1 - e / 9.0) * wet if d2 > d1 else 0.0; run = a * math.exp(-((y - wy) / 16.0) ** 2)
            cr, cg, cb = (c0[0] + (c1[0] - c0[0]) * z) * sh, (c0[1] + (c1[1] - c0[1]) * z) * sh, (c0[2] + (c1[2] - c0[2]) * z) * sh; m = .16 + .84 * ink; b = 1 + lit
            mixp(dst, y, x, min(255.0, (cr * m + 150 * run) * b), min(255.0, (cg * m + 190 * run) * b), min(255.0, (cb * m + 210 * run) * b), v)


class Scene(Fast):
    NO = 13; ROWS = [[("EVERY DROP", WHITE)], [("ADDS STONE.", WHITE)], [("WHEN WILL THEY", WHITE)], [("TOUCH?", RED)]]; LABEL = "YEARS"; SIZE = 80; EVERY = 1

    def setup(s):
        z = s.z; s.L, s.D = z["L"], z["D"]; s.meet = np.array([c[4] for c in COL]); s.last(LAST, "20,000 YEARS!"); rg = np.random.default_rng(11); xs = np.linspace(752, 1930, 74)
        top = lambda x: 52 + 46 * np.exp(-((x - 760) / 90) ** 2) + 50 * np.exp(-((x - 1900) / 80) ** 2) + 12 * np.sin(x / 41) + 8 * np.sin(x / 17 + 2); low = lambda x: 1000 - 34 * np.exp(-((x - 760) / 80) ** 2) - 40 * np.exp(-((x - 1900) / 80) ** 2) + 9 * np.sin(x / 37 + 1) + 6 * np.sin(x / 15)
        s.gem = [(792, 975, 0), (1246, 1002, 1), (1396, 1004, 0), (1880, 972, 1), (1252, 58, 1), (1392, 60, 0)]
        def paint(d, m, k):
            for f, y1 in ((top, -20), (low, 1100)):
                up = y1 < 0; P = np.c_[xs, f(xs)]; d.polygon(m(np.r_[P, [(1930, y1), (752, y1)]]), (30, 26, 40)); Q = np.c_[xs, f(xs) + (-24 if up else 24) + 6 * np.sin(xs / 23)]; d.polygon(m(np.r_[Q, [(1930, y1), (752, y1)]]), (44, 38, 58)); Q = np.c_[xs, f(xs) + (-52 if up else 50) + 8 * np.sin(xs / 31 + 1)]; d.polygon(m(np.r_[Q, [(1930, y1), (752, y1)]]), (60, 50, 76)); d.line(m(P), (112, 96, 138), int(4 * k), joint="curve")
            for _ in range(46):                                                  # мелкие сосульки и зубцы между большими
                x = rg.uniform(770, 1910); up = rg.random() < .55; h = rg.uniform(14, 52); w = h * rg.uniform(.16, .24)
                if min(abs(x - c[0]) for c in COL) < c_w: continue
                y = top(x) - 3 if up else low(x) + 3; e = 1 if up else -1; d.polygon(m([(x - w, y), (x + w, y), (x + w * .2, y + e * h)]), (52, 44, 66)); d.line(m([(x - w, y), (x + w * .2, y + e * h), (x + w, y)]), (112, 96, 138), int(2.5 * k), joint="curve")
        c_w = 44; s.cave = plate(paint, (740, 0, W, H), 2); s.top, s.low = top, low; s.bats = [(1002, 1.0), (1112, .8), (1246, 1.1), (1524, .9), (1634, 1.05), (1748, .85), (1396, 1.2)]

    def crystals(s, f, i, t):
        """Друзы по углам: вспыхивают от каждой капли рядом."""
        for a, (x, y, c) in enumerate(s.gem):
            up = y < 200; near = np.abs(s.D[:, 3] - x) < 170; u = t - s.D[near, 1]; u = u[(u >= 0) & (u < .6)]; k = float(np.exp(-u / .16).sum()) if len(u) else 0.0; fin = max(0.0, 1 - abs(t - LAST - .5) / .9); k = min(1.0, .8 * k + fin); base = np.array([(70, 214, 220), (176, 112, 255)][c], float); shine(f, x, y - (0 if up else 24), 96.0, base, .16 + .40 * k)
            for g, h, w in ((-34, 46, 11), (-14, 70, 13), (8, 84, 14), (30, 56, 12), (50, 36, 9)):
                r = math.radians(g * .7); e = 1 if up else -1; ux, uy = math.sin(r), e * math.cos(r); nx, ny = -uy, ux; b = np.array([x + g * .62, y]); tip = b + np.array([ux, uy]) * h; q = b + np.array([ux, uy]) * h * .74; n = np.array([nx, ny]) * w / 2; col = base * (.42 + .5 * k); hi = np.minimum(255, base * (.72 + .6 * k) + 50 * k)
                shape(f, [b - n, q - n, tip, b], tuple(hi)); shape(f, [b, tip, q + n, b + n], tuple(col))

    def bat(s, f, x, y, z, t, k):
        """Летучая мышь: висит вниз головой, потом улетает. Последняя всё проспала и догоняет остальных."""
        u = t - LAST - (LATE if k == 6 else .25 + .10 * k); body = (112, 90, 158); wing = (82, 64, 122); eye = (255, 224, 80)
        if u < 0:
            sw = .06 * math.sin(2.1 * t + k); shape(f, [(x - 9 * z, y), (x + 9 * z, y), (x + 12 * z + 30 * sw, y + 30 * z), (x + 30 * sw, y + 48 * z), (x - 12 * z + 30 * sw, y + 30 * z)], wing); dot(f, x + 28 * sw, y + 44 * z, 8.5 * z, body); awake = t > LAST + LATE - .30 if k == 6 else t > LAST - .4 or (t + k * 1.7) % 5.2 < 4.9
            for e in (-1, 1): shape(f, [(x + 28 * sw + e * 3 * z, y + 49 * z), (x + 28 * sw + e * 9 * z, y + 47 * z), (x + 28 * sw + e * 9 * z, y + 60 * z)], body); awake and dot(f, x + 28 * sw + e * 3.4 * z, y + 43 * z, 1.9 * z, eye)
            return
        d = 1 if x > 1330 else -1; px, py = x + d * (90 * u + 260 * u * u), y + 60 + 150 * math.sin(min(1.6, u * 2.2)) - 190 * u * u; a = math.sin(2 * math.pi * 6.5 * u + k); 
        if px < 700 or px > W + 60: return
        for e in (-1, 1): shape(f, [(px, py - 6 * z), (px + e * 26 * z, py - 16 * z * a - 8 * z), (px + e * 52 * z, py - 30 * z * a), (px + e * 38 * z, py - 10 * z * a + 9 * z), (px + e * 24 * z, py - 8 * z * a + 7 * z), (px + e * 12 * z, py + 10 * z)], wing)
        dot(f, px, py, 11 * z, body)
        for e in (-1, 1): shape(f, [(px + e * 3 * z, py - 8 * z), (px + e * 9 * z, py - 6 * z), (px + e * 8 * z, py - 19 * z)], body); dot(f, px + e * 4 * z, py - 1, 2.2 * z, eye)

    def draw(s, f, i, t):
        s.crystals(f, i, t); D = s.D
        for c, (x, y0, y1, r, tm, rate) in enumerate(COL):
            L1, L2 = s.L[i, c]; v1, v2 = (s.L[int(tm * FPS), c] - s.L[0, c]) / tm; u = t - tm; k = 14.0 if u < 0 else 14 + 20 * (1 - math.exp(-u / .5)); th = 0.0 if u < 0 else 5 * (1 - math.exp(-u / 1.4)); w3 = 0.0 if u < 0 else .70 * r * (1 - math.exp(-u / .9)); q = D[(D[:, 2] == c) & (D[:, 1] <= t)]; e = t - q[-1, 1] if len(q) else 9.0; wy = (q[-1, 5] if len(q) else 0) + 420 * e; wet = max(0.0, 1 - e / .5); fin = max(0.0, 1 - abs(u - .10) / .35) * .5 if u > -.25 else 0.0
            if t > LAST: fin = max(fin, .45 * math.exp(-((t - LAST - .12 - .0009 * abs(x - COL[4][0])) / .22) ** 2))
            grow(f, float(x), float(y0), float(y1), float(r), L1, L2, v1, v2, s.L[0, c, 0], s.L[0, c, 1], tm, t, th, w3, k, AGATE, BAND, OLD, 3.0 if c != 4 else 4.0, wet, wy, fin)
            if u < 0:                                                            # капля набухает на кончике
                n = D[(D[:, 2] == c) & (D[:, 0] > t)]
                if len(n): a = max(0.0, 1 - (n[0, 0] - t) * rate * 1.25); w = 3 + 5 * a; X = x + (3.0 if c != 4 else 4.0) * math.sin((y0 + L1) / 61.0 + x); dot(f, X, y0 + L1 + w * .5, w, (150, 224, 255)); dot(f, X - w * .3, y0 + L1 + w * .3, w * .3, WHITE)
            elif u < .55: X = x; Y = float(y0 + s.L[int(tm * FPS), c, 0]); rings(f, X, Y, u, 130, (255, 236, 190), .5, 7); burst(f, X, Y, u, c + 5, 16, 380, [(255, 236, 190), (150, 224, 255)], .5, 4, 700)
            else:                                                                # срослись: вода бежит по столбу
                for j in range(3): g = ((t * .42 + j / 3 + c * .13) % 1.0); Y = y0 + 40 + (y1 - y0 - 60) * g; dot(f, x + (j - 1) * r * .42, Y, 2.8, (206, 242, 255), .8 * math.sin(math.pi * g))
            if u > .12 and c != 4 or (c == 4 and u > .12): a = min(1.0, (u - .12) / .2); Y = float(y0 + s.L[int(tm * FPS), c, 0]); say(f, f"{int(round(tm / LAST * YEARS, -1)):,}", x, Y - 6 * (1 - a), 29 if c != 4 else 38, WHITE, a, "mm", 2, 5)
        lay(f, s.cave); [s.bat(f, x, float(s.top(x)) - 2, z * 1.45, t, k) for k, (x, z) in enumerate(s.bats)]
        for d in D[(D[:, 0] <= t) & (D[:, 1] > t)]: u = t - d[0]; y = d[4] + G * u * u / 2; v = G * u; line(f, [(d[3], y - min(36, v * .026)), (d[3], y)], 11, (150, 224, 255), 1, w0=1.0); dot(f, d[3], y, 7.0, (170, 232, 255)); dot(f, d[3] - 2, y - 2, 2.2, WHITE)
        for d in D[(D[:, 1] <= t) & (D[:, 1] > t - .40)]:
            u = t - d[1]
            if d[1] < COL[int(d[2])][4] - .01: burst(f, d[3], d[5], u, int(d[1] * 997) % 9973, 8, 250, [(150, 224, 255), (255, 255, 255)], .38, 3.2, 900, math.pi * 1.12, math.pi * 1.88); u < .22 and shine(f, d[3], d[5], 46.0, np.array([150, 220, 255.0]), .5 * (1 - u / .22))


PAIRS = [(0, .3), (0, 5.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
