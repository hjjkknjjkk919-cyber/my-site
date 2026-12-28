"""s2d07 №15 «Петля 10 футов»: с какой высоты пустить шар, чтобы он прошёл мёртвую петлю? С десяти футов — падает, с одиннадцати, двенадцати, тринадцати тоже. Откуда: тема Neon Clash VExo1T82HAM, «How high to make the loop?», 4:01–4:18 (кадров самой сцены в примере нет).
Своё: шар катится по-настоящему (вращение забирает 2/7 энергии, поэтому порог 2,7 радиуса = 13,5 фута), на шаре написана его высота, след каждой неудачи остаётся на экране, в конце петлю проходит радужный поезд из 70 шаров.
python3 s7_loop.py sim | sheet [сек…] | render"""
import math, sys
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, GREY, DIM, Fast, Rec, main, say, rings, burst, line, dot, ball, shine, hue_rgb, plate, lay, stamp, streak, box

SPEC = dict(tag="s7_loop", idea="Neon Clash VExo1T82HAM, с какой высоты пройдёт петлю, 4:01–4:18: взята тема, кадров примера нет")
R0 = 23.0; A = 205.0; RL = A + R0; LX, YB = 1492.0, 968.0; YC = YB - R0; LY = YC - A; FT = 2 * A / 10; G = 9.81 * FT / .3048                # A — радиус пути центра; 10 футов = 2A; тяжесть настоящая
TH, RHO = math.radians(62), 200.0; XF = LX - 176.0                               # уклон горки, закругление внизу, где начинается ровный участок
TRY = (10, 11, 12, 13, 14); GAP = 2.72; TRAIN, NT = 14.62, 70; END = 20.4
COL = [(255, 86, 86), (255, 164, 52), (86, 196, 255), (186, 124, 255), (255, 232, 84)]


@njit(cache=True)
def road(s):
    """Точка пути центра шара: s = 0 — низ петли при входе. → x, y, высота' (dy/ds вниз), кривизна."""
    flat = LX - XF
    if s < -flat:
        u = -s - flat; q = u / RHO
        if q < TH: return XF - RHO * math.sin(q), YC - RHO * (1 - math.cos(q)), math.sin(q), 1 / RHO
        e = u - RHO * TH; return XF - RHO * math.sin(TH) - e * math.cos(TH), YC - RHO * (1 - math.cos(TH)) - e * math.sin(TH), math.sin(TH), 0.0
    if s <= 0: return LX + s, YC, 0.0, 0.0
    if s < 2 * math.pi * A: q = s / A; return LX + A * math.sin(q), YC - A * (1 - math.cos(q)), -math.sin(q), 1 / A
    return LX + s - 2 * math.pi * A, YC, 0.0, 0.0


def top(h):
    """s на горке, где центр шара выше низа на h пикселей."""
    return -(LX - XF) - RHO * TH - (h - RHO * (1 - math.cos(TH))) / math.sin(TH)


@njit(cache=True)
def roll(s, secs, rest, mu):
    """Катится без скольжения; дорога перестала давить — летит, стукается, снова катится. → x, y, угол поворота, путь s, на дороге; удары (t, x, y, сила)."""
    n = int(secs * 60); sub = 32; h = 1 / (60 * sub); O = np.zeros((n, 5)); v = 0.0; w = th = 0.0; on = True; x, y, _, _ = road(s); vx = vy = 0.0; hits = np.zeros((40, 4)); nh = 0
    for f in range(n):
        O[f, 0] = x; O[f, 1] = y; O[f, 2] = th; O[f, 3] = s; O[f, 4] = 1.0 if on else 0.0
        for k in range(sub):
            t = f / 60 + k * h
            if on:
                _, _, d, _ = road(s); v += G * d * 5 / 7 * h; s += v * h; th += v / R0 * h; x, y, d, c = road(s); q = s / A
                if 0 < s < 2 * math.pi * A and v * v / A + G * math.cos(q) < 0: on = False; vx = v * math.cos(q); vy = -v * math.sin(q); w = v / R0
            else:
                vy += G * h; x += vx * h; y += vy * h; th += w * h; dx, dy = x - LX, y - LY; r = math.hypot(dx, dy)
                if r > A:
                    nx, ny = -dx / r, -dy / r; x = LX - nx * A; y = LY - ny * A; vn = vx * nx + vy * ny; tx, ty = -ny, nx; vt = vx * tx + vy * ty              # касательная по ходу петли
                    if vn < 0:
                        if vn < -30 and nh < 40: hits[nh, 0] = t; hits[nh, 1] = LX - nx * RL; hits[nh, 2] = LY - ny * RL; hits[nh, 3] = -vn; nh += 1
                        e = rest if vn < -45 else 0.0; jt = -(vt - w * R0) / 3.5; lim = -mu * (1 + e) * vn; jt = max(-lim, min(lim, jt)); vt += jt; w -= jt * 2.5 / R0; vn = -e * vn; vx = vt * tx + vn * nx; vy = vt * ty + vn * ny
                        if e == 0.0: on = True; v = (vt * 5 + w * R0 * 2) / 7; q = math.atan2(dx, dy) % (2 * math.pi); s = q * A
    return O, hits[:nh]


def sim(rest=.45, mu=.5):
    rec = Rec(); n = int(END * FPS); T = np.array([.50 + GAP * k for k in range(len(TRY))]); runs, H_ = [], []
    for k, ft in enumerate(TRY):
        o, h = roll(top(ft * FT), 6.0, rest, mu); runs.append(o); h[:, 0] += T[k]; H_ += [np.r_[q, k] for q in h]; i = int(np.argmax(o[:, 4] < .5)); print(ft, "футов:", "прошёл петлю" if i == 0 else f"сорвался на {i / 60:.2f} с, угол {math.degrees(o[i, 3] / A):.0f}°", "ударов", len(h), "ушёл за экран на", round(float(np.argmax(o[:, 0] > W + R0) / 60), 2))
    tr = np.array([roll(top(14 * FT) - 2 * R0 * 1.02 * j, 6.0, rest, mu)[0] for j in range(NT)]); P = tr[:, :, :2]; d = np.hypot(*(P[1:] - P[:-1]).transpose(2, 0, 1)); vis = (P[1:, :, 0] < W) & (P[1:, :, 1] > 0); print("поезд: ближе всего соседи", round(float(d[vis].min() / (2 * R0)), 3), "диаметра; последний ушёл на", round(float(np.argmax(P[-1, :, 0] > W + R0) / 60), 2))
    cnt = np.zeros(n); t = np.arange(n) / FPS
    for k in range(len(TRY)): cnt[t >= (T[k] - .5 if k else 0)] = TRY[k]
    [rec.shot(cnt=c) for c in cnt]; rec.save(15, runs=np.array(runs), T=T, hits=np.array(H_), train=tr)


def poly(a, b, step=4.0): return np.array([road(s)[:2] for s in np.arange(a, b + 1e-6, step)])


def numbered(ft, col, k=4):
    """Шар с белым окошком и высотой пуска."""
    r = R0 * k; n = int(2 * r + 4 * k); im = Image.new("RGBA", (n, n), (*col, 0)); d = ImageDraw.Draw(im); c = n / 2; d.ellipse([c - r, c - r, c + r, c + r], fill=(*col, 255)); d.ellipse([c - r * .66, c - r * .66, c + r * .66, c + r * .66], fill=(250, 250, 252, 255))
    f = ImageFont.truetype(str(B.F2), int(r * .92)); q = d.textbbox((0, 0), str(ft), font=f); d.text((c - (q[0] + q[2]) / 2, c - (q[1] + q[3]) / 2), str(ft), font=f, fill=(16, 18, 28, 255)); im = im.resize((n // k, n // k), Image.LANCZOS); z = np.asarray(im).astype(np.float32) / 255; z[..., :3] *= z[..., 3:]; return z


class Scene(Fast):
    NO = 15; ROWS = [[("A 10 FT LOOP.", WHITE)], [("FROM HOW HIGH", WHITE)], [("WILL A BALL", WHITE)], [("MAKE IT?", RED)]]; LABEL = "START HEIGHT, FT"; SIZE = 80; EVERY = 3

    def setup(s):
        z = s.z; s.T = z["T"]; s.run = z["runs"]; s.tr = z["train"]; s.num = [numbered(f, c) for f, c in zip(TRY, COL)]; s.hue = hue_rgb((np.arange(NT) / 34) % 1.0, .88, 1.0); s.ok = float(s.T[-1]) + float(np.argmax(s.run[-1][:, 3] > 2 * math.pi * A) / 60); s.last(s.ok, "14 FEET!")
        up = poly(top(26 * FT), 0); lp = poly(0, 2 * math.pi * A, 3.0); out = np.array([(LX, YC), (W + 40, YC)]); st = [np.array([road(top(f * FT))[:2]]) for f in TRY]
        def off(P, r):                                                           # линия рельса: путь центра, сдвинутый на радиус шара наружу
            D = np.gradient(P, axis=0); D /= np.hypot(*D.T)[:, None]; return P + np.c_[-D[:, 1], D[:, 0]] * r
        s.rail = off(up, R0 + 5), off(lp, R0 + 5), out + (0, R0 + 5)
        def paint(d, m, k):
            wood, w2, y1 = (112, 76, 44), (74, 50, 32), 1050; U = s.rail[0]
            for j, x in enumerate(range(690, 1330, 46)):                          # деревянные леса, как у старых американских горок
                y = float(np.interp(x, U[:, 0], U[:, 1]))
                if y < y1 - 20: d.line(m([(x, y + 4), (x, y1)]), wood, int(6 * k))
                x2 = x + 46; yb = float(np.interp(x2, U[:, 0], U[:, 1]))
                for q in range(y1, -80, -62):
                    a, b = (x, q), (x2, q - 62); a, b = (a, b) if (j + q // 62) % 2 else ((x, q - 62), (x2, q))
                    if min(a[1], b[1]) > max(y, yb) - 6 and x2 < 1330: d.line(m([a, b]), w2, int(4 * k))
                    if q > max(y, yb) and x2 < 1330: d.line(m([(x, q), (x2, q)]), w2, int(4 * k))
            for x in range(1330, 1960, 70): d.line(m([(x, YB + 6), (x, y1)]), wood, int(6 * k))
            X = LX + RL + 34; steel = (92, 104, 136); d.line(m([(X, y1), (X - 6, LY - 60), (LX + 118, LY - 206), (LX - 118, LY - 206), (LX - RL - 28, LY - 60), (LX - RL - 34, y1)]), steel, int(8 * k), joint="curve")
            for g in (30, 62, 90, 118, 150, -30, -62, -90, -118, -150): a = math.radians(g); p = (LX + (RL + 8) * math.sin(a), LY - (RL + 8) * math.cos(a)); q = (LX + (RL + 40) * math.sin(a), LY - (RL + 40) * math.cos(a)); d.line(m([p, q]), steel, int(5 * k))
            d.line(m([(640, y1), (1960, y1)]), (120, 128, 150), int(4 * k))
            for w, c in ((17, (12, 48, 128)), (11, (40, 128, 255)), (4, (150, 205, 255))):
                for P in s.rail: d.line(m(P), c, int(w * k), joint="curve")
            for P, g in ((U, 11), (s.rail[1], 13)):                               # шпалы
                D = np.gradient(P, axis=0); D /= np.hypot(*D.T)[:, None]
                for j in range(4, len(P) - 2, g): n = np.array([-D[j, 1], D[j, 0]]); d.line(m([P[j] + n * 4, P[j] + n * 15]), (206, 214, 236), int(4 * k))
            f = ImageFont.truetype(str(B.F2), int(26 * k))
            for t in range(0, 17):                                               # линейка в футах
                y = YC - t * FT; big = t % 5 == 0; d.line(m([(790 - (24 if big else 12), y), (790, y)]), (240, 244, 252) if big else (130, 138, 160), int((4 if big else 2.5) * k)); big and d.text(m([(758, y)])[0], str(t), font=f, fill=(240, 244, 252), anchor="rm")
            d.line(m([(790, YC), (790, YC - 16 * FT)]), (130, 138, 160), int(3 * k))
            for f_, c in zip(TRY, COL): q = road(top(f_ * FT)); d.line(m([(797, q[1]), (q[0] - 30, q[1])]), tuple(int(v * .55) for v in c), int(2.5 * k))
        s.map = plate(paint, (640, 0, W, H), 3)

    def at(s, o, u):
        i = u * FPS; j = min(int(i), len(o) - 2); q = min(1.0, i - j); return o[j, :3] * (1 - q) + o[j + 1, :3] * q, j

    def draw(s, f, i, t):
        lay(f, s.map)
        for k in range(len(TRY) - 1):                                            # следы неудач
            u = t - s.T[k]; o = s.run[k]; a = int(np.argmax(o[:, 4] < .5)); h = [q[0] - s.T[k] for q in s.z["hits"] if q[4] == k]; e = min(int(u * FPS), int(h[0] * FPS)) if h else 0
            if e > a + 2: al = .9 if u < 2.3 else .55; [dot(f, x, y, 4.0, COL[k], al) for x, y in o[a:e:3, :2]]
        if t >= TRAIN - .35:                                                     # поезд ждёт на горке и срывается разом
            u = t - TRAIN
            for j in range(NT):
                if u < 0: e = min(1.0, (u + .35) / .3); x, y, _, _ = road(top(14 * FT) - 2.04 * R0 * j - 900 * (1 - e) ** 2); th = 0.0
                else: (x, y, th), _ = s.at(s.tr[j], u)
                if y > -60 and x < W + 40:
                    ball(f, x, y, R0, s.hue[j])
                    for e in (0, math.pi): dot(f, x + 11 * math.cos(th + e), y + 11 * math.sin(th + e), 3.4, (18, 20, 30), .6)
            if u < 0: s.gate(f, 0.0)
        for k in range(len(TRY)):
            u = t - s.T[k]; x, y = road(top(TRY[k] * FT))[:2]
            if -.5 <= u < 0: e = 1 - min(1.0, max(0.0, (u + .5) / .3)); x, y, _, _ = road(top(TRY[k] * FT) - 700 * e * e); s.show(f, k, x, y, 0.0, u); s.gate(f, 0.0, TRY[k])
            elif u >= 0:
                (x, y, th), j = s.at(s.run[k], u)
                if x < W + 40: streak(f, s.run[k][max(0, j - 8):j + 1, :2], R0 * .8, COL[k], .35); s.show(f, k, x, y, th, u)
                if u < .3: s.gate(f, u / .16, TRY[k])
        for h in s.z["hits"]:
            u = t - h[0]
            if 0 <= u < .34 and h[3] > 90: rings(f, h[1], h[2], u, 26 + min(46, h[3] / 14), WHITE, .32, 5); h[3] > 260 and burst(f, h[1], h[2], u, int(h[0] * 60), 10, 300, COL[int(h[4])], .34, 3.4)
        u = t - s.ok
        if 0 <= u < .8: burst(f, LX, YB - 10, u, 7, 26, 700, COL[4], .8, 5, 900, math.pi, 2 * math.pi)

    def show(s, f, k, x, y, th, u): dot(f, x, y, R0 + 2.5, (8, 10, 16), .8); stamp(f, s.num[k], x, y, 1.0, 1.0, th); shine(f, x, y, R0, (255, 255, 255), .55)

    def gate(s, f, o, ft=14):
        """Рычаг, который держит шар: o — насколько откинут."""
        x, y = road(top(ft * FT) + 2 * R0)[:2]; o = min(1.0, max(0.0, o)); n = np.array([math.sin(TH), -math.cos(TH)]); q = np.array([math.cos(TH), math.sin(TH)]); a = np.array([x, y]) - n * (R0 + 4) - q * 18; b = n * math.cos(o * 1.5) + q * math.sin(o * 1.5); line(f, [a, a + b * 58], 8, (255, 214, 60)); dot(f, a[0], a[1], 7, (255, 244, 190))


PAIRS = [(0, 1.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
