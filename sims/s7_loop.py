"""s2d07 №15 «Петля 10 футов»: с какой высоты пустить стеклянный шар, чтобы он прошёл мёртвую петлю и не разбился? С десяти футов — падает, с одиннадцати, двенадцати, тринадцати тоже. Откуда: тема Neon Clash VExo1T82HAM, «How high to make the loop?», 4:01–4:18 (кадров самой сцены в примере нет).
Своё: шар катится по-настоящему (вращение забирает 2/7 энергии, поэтому порог 2,7 радиуса = 13,5 фута), на шаре написана его высота, упавший разбивается, след каждой неудачи остаётся на экране, в конце из домика на 14 футах сыплется радуга шаров, и все проходят.
python3 s7_loop.py sim | sheet [сек…] | render"""
import math, sys
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, say, disc, shine, rings, burst, line, dot, shape, hue_rgb, plate, lay, stamp, streak, back, io

SPEC = dict(tag="s7_loop", idea="Neon Clash VExo1T82HAM, с какой высоты пройдёт петлю, 4:01–4:18: взята тема, кадров примера нет")
R0 = 23.0; A = 205.0; RL = A + R0; LX, YB = 1492.0, 968.0; YC = YB - R0; LY = YC - A; FT = 2 * A / 10; G = 9.81 * FT / .3048                # A — радиус пути центра; 10 футов = 2A; тяжесть настоящая
TH, RHO = math.radians(62), 200.0; XF = LX - 176.0                               # уклон горки, закругление внизу, где начинается ровный участок
TRY = (10, 11, 12, 13, 14); GAP = 2.72; TRAIN, NT, STEP = 14.10, 38, .125; END = 20.4; BOX = 118.0; NL = 36                               # NL — лампочек на петле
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
    o = runs[-1]; k = STEP * FPS; i = np.arange(int(3.55 * FPS)); q = np.c_[np.interp(i + k, np.arange(len(o)), o[:, 0]), np.interp(i + k, np.arange(len(o)), o[:, 1])] - o[i, :2]; d = np.hypot(*q.T) / (2 * R0); g = np.flatnonzero(d > 1.0)[0]; print("поток: соседи расходятся через", round(float(o[int(g + k), 3] - o[0, 3]), 1), "px пути, потом ближе всего", round(float(d[g:].min()), 2), "диаметра")
    cnt = np.zeros(n); t = np.arange(n) / FPS
    for k in range(len(TRY)): cnt[t >= (T[k] - .5 if k else 0)] = TRY[k]
    [rec.shot(cnt=c) for c in cnt]; rec.save(15, runs=np.array(runs), T=T, hits=np.array(H_))


def poly(a, b, step=4.0): return np.array([road(s)[:2] for s in np.arange(a, b + 1e-6, step)])


def numbered(ft, col, k=4):
    """Шар с белым окошком и высотой пуска."""
    r = R0 * k; n = int(2 * r + 4 * k); im = Image.new("RGBA", (n, n), (*col, 0)); d = ImageDraw.Draw(im); c = n / 2; d.ellipse([c - r, c - r, c + r, c + r], fill=(*col, 255)); d.ellipse([c - r * .66, c - r * .66, c + r * .66, c + r * .66], fill=(250, 250, 252, 255))
    f = ImageFont.truetype(str(B.F2), int(r * .92)); q = d.textbbox((0, 0), str(ft), font=f); d.text((c - (q[0] + q[2]) / 2, c - (q[1] + q[3]) / 2), str(ft), font=f, fill=(16, 18, 28, 255)); im = im.resize((n // k, n // k), Image.LANCZOS); z = np.asarray(im).astype(np.float32) / 255; z[..., :3] *= z[..., 3:]; return z


class Scene(Fast):
    NO = 15; ROWS = [[("A 10 FT LOOP.", WHITE)], [("FROM HOW HIGH", WHITE)], [("WILL A BALL", WHITE)], [("MAKE IT?", RED)]]; LABEL = "START HEIGHT, FT"; SIZE = 80; EVERY = 3

    def setup(s):
        z = s.z; s.T = z["T"]; s.run = z["runs"]; s.fall = [min([q[0] for q in z["hits"] if q[4] == k] or [99.0]) for k in range(len(TRY))]; s.num = [numbered(f, c) for f, c in zip(TRY, COL)]; s.hue = np.array([hue_rgb(v) for v in (np.arange(NT) / 19) % 1.0], float); s.ok = float(s.T[-1]) + float(np.argmax(s.run[-1][:, 3] > 2 * math.pi * A) / 60); s.last(s.ok, "14 FEET!")
        up = np.r_[poly(top(26 * FT), 0), [[LX + 6, YC]]]; lp = poly(0, 2 * math.pi * A + 6, 3.0); out = np.array([(LX - 6, YC), (W + 40, YC)]); st = [np.array([road(top(f * FT))[:2]]) for f in TRY]
        def off(P, r):                                                           # линия рельса: путь центра, сдвинутый на радиус шара наружу
            D = np.gradient(P, axis=0); D /= np.hypot(*D.T)[:, None]; return P + np.c_[-D[:, 1], D[:, 0]] * r
        s.rail = off(up, R0 + 5), off(lp, R0 + 5), out + (0, R0 + 5)
        def paint(d, m, k):
            wood, w2, y1 = (112, 76, 44), (74, 50, 32), 1050; U = s.rail[0]
            for j, x in enumerate(range(824, 1330, 46)):                          # деревянные леса, как у старых американских горок
                y = float(np.interp(x, U[:, 0], U[:, 1]))
                if y < y1 - 20: d.line(m([(x, y + 4), (x, y1)]), wood, int(6 * k))
                x2 = x + 46; yb = float(np.interp(x2, U[:, 0], U[:, 1]))
                for q in range(y1, -80, -62):
                    a, b = (x, q), (x2, q - 62); a, b = (a, b) if (j + q // 62) % 2 else ((x, q - 62), (x2, q))
                    if min(a[1], b[1]) > max(y, yb) - 6 and x2 < 1330: d.line(m([a, b]), w2, int(4 * k))
                    if q > max(y, yb) and x2 < 1330: d.line(m([(x, q), (x2, q)]), w2, int(4 * k))
            for x in range(1330, 1960, 70): d.line(m([(x, YB + 6), (x, y1)]), wood, int(6 * k))
            X = LX + RL + 34; steel = (92, 104, 136); d.line(m([(X, y1), (X, LY), (LX + 150, LY - RL - 34), (LX - 150, LY - RL - 34), (LX - RL - 34, LY), (LX - RL - 34, y1)]), steel, int(8 * k), joint="curve")
            for g, e in ((0, 32), (30, 46), (56, 18), (90, 30), (125, 80), (-30, 46), (-56, 18), (-90, 30), (-125, 80)): a = math.radians(g); d.line(m([(LX + (RL + 8) * math.sin(a), LY - (RL + 8) * math.cos(a)), (LX + (RL + e) * math.sin(a), LY - (RL + e) * math.cos(a))]), steel, int(5 * k))
            for x, c in ((LX - 150, (255, 86, 86)), (LX, (255, 255, 255)), (LX + 150, (86, 150, 255))): y = LY - RL - 34; d.line(m([(x, y), (x, y - 54)]), (206, 214, 236), int(4 * k)); d.polygon(m([(x + 2, y - 54), (x + 46, y - 42), (x + 2, y - 28)]), c)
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
        s.map = plate(paint, (640, 0, W, H), 3); a = np.arange(NL) * 2 * np.pi / NL; s.bulb = np.c_[LX + (RL + 17) * np.sin(a), LY + (RL + 17) * np.cos(a)]

    def at(s, o, u):
        i = u * FPS; j = min(int(i), len(o) - 2); q = min(1.0, i - j); return o[j, :3] * (1 - q) + o[j + 1, :3] * q, j

    def draw(s, f, i, t):
        lay(f, s.map); lit = np.zeros((NL, 3)); pos = []
        for k in range(len(TRY)): u = t - s.T[k]; 0 <= u and t < s.fall[k] and pos.append((s.at(s.run[k], u), COL[k], s.run[k]))
        for j in range(NT): u = t - TRAIN - STEP * j; 0 <= u < 3.6 and pos.append((s.at(s.run[-1], u), s.hue[j], s.run[-1]))
        for (_, j), c, o in pos:                                                 # лампочки петли горят цветом шара, который проезжает мимо
            if o[j, 4] > .5 and 0 < o[j, 3] < 2 * math.pi * A: g = (np.arange(NL) - o[j, 3] / A / (2 * math.pi) * NL + NL / 2) % NL - NL / 2; lit += np.exp(-np.where(g > 0, g / .55, g / 2.4) ** 2)[:, None] * np.asarray(c, float)
        lit = np.minimum(lit, 255); v = lit.max(1) / 255
        for q in range(NL):
            if v[q] > .05: shine(f, s.bulb[q, 0], s.bulb[q, 1], 30.0, lit[q], .75 * v[q])
        disc(f, s.bulb[:, 0], s.bulb[:, 1], np.zeros(NL), np.full(NL, 6.0), np.maximum(lit, np.array([58, 66, 92.0])) + 60 * v[:, None], np.ones(NL))
        for k in range(len(TRY) - 1):                                            # следы неудач
            u = t - s.T[k]; o = s.run[k]; a = int(np.argmax(o[:, 4] < .5)); e = min(int(u * FPS), int((s.fall[k] - s.T[k]) * FPS))
            if e > a + 2: al = .95 if t < s.T[k] + GAP else .5; [dot(f, x, y, 4.2, COL[k], al) for x, y in o[a:e:3, :2]]; q = o[int(a + .72 * (int((s.fall[k] - s.T[k]) * FPS) - a)), :2]; t > s.fall[k] - .1 and say(f, str(TRY[k]), q[0] + 26, q[1] + 10, 30, COL[k], al)
        for j in range(NT):
            u = t - TRAIN - STEP * j
            if u >= 0: (x, y, th), _ = s.at(s.run[-1], u); x < W + 40 and s.glass(f, x, y, th, s.hue[j])
        k = int(np.searchsorted(s.T, t, side="right")) - 1                       # какая попытка идёт
        for k in range(max(0, k - 1), min(len(TRY), k + 2)):
            u = t - s.T[k]; x, y = road(top(TRY[k] * FT))[:2]
            if -.62 < u < 0: e = float(back((u + .62) / .3)); s.glass(f, x, y, 0.0, COL[k], s.num[k], max(.02, e))
            elif u >= 0 and t < s.fall[k]:
                (x, y, th), j = s.at(s.run[k], u)
                if x < W + 40: streak(f, s.run[k][max(0, j - 8):j + 1, :2], R0 * .8, COL[k], .35); s.glass(f, x, y, th, COL[k], s.num[k])
            elif t >= s.fall[k]: s.shards(f, k, t - s.fall[k])
        s.house(f, t); u = t - s.ok
        if 0 <= u < .8: burst(f, LX, YB - 10, u, 7, 26, 700, COL[4], .8, 5, 900, math.pi, 2 * math.pi)

    def glass(s, f, x, y, th, col, num=None, z=1.0):
        """Стеклянный шар: светлый край, полоска внутри крутится вместе с ним."""
        c = np.asarray(col, float); r = R0 * z; dot(f, x, y, r + 2.5, (6, 8, 14), .85); dot(f, x, y, r, tuple(c * .55 + 18)); dot(f, x, y, r, tuple(np.minimum(255, c * .8 + 60)), 1.0, r - 4.5)
        if num is not None: stamp(f, num, x, y, z, 1.0, th)
        else:
            for e in (0.0, 2 * math.pi / 3, 4 * math.pi / 3): q = np.linspace(0, 1, 7); g = th + e + 1.5 * q; line(f, np.c_[x + r * .74 * q * np.cos(g), y + r * .74 * q * np.sin(g)], 6 * z, tuple(np.minimum(255, c * .7 + 110)), .95)
        dot(f, x - r * .38, y - r * .42, r * .20, (255, 255, 255), .92)

    def shards(s, f, k, u):
        """Разбился: осколки летят от удара и падают мимо рельсов вниз."""
        if u > 1.5: return
        h = next(q for q in s.z["hits"] if q[4] == k); j = int((h[0] - s.T[k]) * FPS); o = s.run[k]; v = (o[j, :2] - o[j - 1, :2]) * FPS; x, y = o[j, :2]; n = np.array([LX - x, LY - y]); n /= np.hypot(*n); vn = v @ n; v = v - n * vn; q = np.random.default_rng(40 + k); c = np.array(COL[k], float)
        if u < .34: rings(f, h[1], h[2], u, 74, WHITE, .32, 7)
        for m in range(30):
            a = 2 * math.pi * (m + q.random()) / 30; e = R0 * q.uniform(.2, .9); p = np.array([x + e * math.cos(a), y + e * math.sin(a)]); w = v * q.uniform(.15, .75) + n * abs(vn) * q.uniform(.05, .55) + np.array([math.cos(a), math.sin(a)]) * q.uniform(60, 420); p = p + w * u + (0, G * u * u / 2); z = q.uniform(6, 15) * (1 if m % 3 else 1.5); g = q.uniform(0, 6.28) + q.uniform(-14, 14) * u; b = g + np.array([0, q.uniform(1.6, 2.4), q.uniform(3.6, 4.6)]); T = np.c_[p[0] + z * np.cos(b), p[1] + z * np.sin(b)]
            if p[1] < H + 20: shape(f, T, tuple(np.minimum(255, c * .55 + 120)) if m % 2 else tuple(c), tuple(np.minimum(255, c * .3 + 170)))

    def house(s, f, t):
        """Домик-пусковая: ползёт по горке вверх к новой высоте, в финале из него сыплются шары."""
        k = int(np.searchsorted(s.T, t, side="right")) - 1; k = max(k, 0); s0 = top(TRY[k] * FT); u = t - s.T[k]
        if k + 1 < len(TRY) and u > .75: s0 += (top(TRY[k + 1] * FT) - s0) * float(io((u - .75) / 1.1))
        last = k == len(TRY) - 1; x, y = road(s0 + BOX / 2 - R0 - 9)[:2]; op = min(1.0, max(0.0, u / .12)) if u < .75 or last else 1 - min(1.0, (u - .75) / .2); q = np.array([math.cos(TH), math.sin(TH)]); n = np.array([math.sin(TH), -math.cos(TH)]); full = last and t > TRAIN - .55; e = min(1.0, (t - TRAIN + .55) / .2) if full else 0.0
        hw, hh = BOX / 2, R0 + 11; at = lambda a, b: np.array([x, y]) + q * a + n * b; C = np.array([at(-hw, -hh + 6), at(-hw, hh), at(hw, hh), at(hw, -hh + 6)]); e > 0 and shape(f, C, (150, 40, 44), (196, 58, 56), e)
        line(f, [C[0], C[1], C[2]], 9, (206, 60, 58)); line(f, [at(-hw - 8, hh + 5), at(hw + 8, hh + 5)], 11, (255, 236, 214)); a = at(hw, hh - 2); g = 1.9 * op; b = -n * math.cos(g) + q * math.sin(g); line(f, [a, a + b * (2 * hh - 8)], 8, (255, 214, 60)); dot(f, a[0], a[1], 6.5, (255, 244, 190))
        for w in (-hw + 16, hw - 16): z = at(w, -hh - 2); dot(f, z[0], z[1], 7, (222, 228, 240)); dot(f, z[0], z[1], 3, (60, 66, 84))


PAIRS = [(0, 1.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
