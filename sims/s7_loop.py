"""s2d07 №15 «Петля 10 футов»: с какой высоты пустить шар, чтобы он прошёл мёртвую петлю? С десяти — падает, и с одиннадцати… Откуда: тема Neon Clash VExo1T82HAM, «How high to make the loop?», 4:01–4:18 (кадров самой сцены в примере нет).
Своё: шар настоящий (катится с вращением, порог 2,7 радиуса = 13,5 фута), след каждой неудачи остаётся на экране, в конце через петлю идёт радужный поезд.
python3 s7_loop.py sim | sheet [сек…] | render"""
import math, sys
import numpy as np
from numba import njit
from PIL import ImageDraw, ImageFont
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, GREY, DIM, Fast, Rec, main, say, rings, burst, line, dot, ball, shine, hue_rgb, plate, lay, streak, box

SPEC = dict(tag="s7_loop", idea="Neon Clash VExo1T82HAM, с какой высоты пройдёт петлю, 4:01–4:18: взята тема, кадров примера нет")
R0 = 20.0; A = 205.0; RL = A + R0; LX, YB = 1405.0, 965.0; LY = YB - RL; FT = 2 * A / 10; G = 141.0 * 9.81 * 1.02                  # A — радиус пути центра шара; 10 футов = 2A
X0, X1 = 822.0, 1230.0; HR = 690.0; TRY = (10, 11, 12, 13, 14); GAP = 2.72; TRAIN, NT, STEP = 14.75, 26, .15; END = 20.2
COL = [(255, 92, 92), (255, 170, 60), (90, 200, 255), (190, 130, 255), (255, 236, 90)]


def track():
    """Горка: четверть эллипса и прямая до петли → точки через 1 px."""
    a = np.linspace(math.pi, math.pi / 2, 4000); P = np.c_[X1 + (X1 - X0) * np.cos(a), YB - HR + HR * np.sin(a)]; P = np.r_[P, [[LX, YB]]]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.arange(0, d[-1], 1.0); return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]


@njit(cache=True)
def roll(P, i0, secs, rest, mu):
    """Шар-сфера: тяжесть, трение, отрыв там, где дорога перестаёт давить. → x, y, угол поворота, фаза по кадрам; удары (t, x, y, сила)."""
    n = int(secs * 60); h = 1 / 3840; O = np.zeros((n, 5)); m = len(P); i = i0; T = np.empty((m, 2))
    for k in range(m): a, b = max(0, k - 3), min(m - 1, k + 3); dx, dy = P[b, 0] - P[a, 0], P[b, 1] - P[a, 1]; q = math.hypot(dx, dy); T[k, 0] = dx / q; T[k, 1] = dy / q
    x, y = P[i, 0] + T[i, 1] * R0, P[i, 1] - T[i, 0] * R0; vx = vy = w = th = 0.0; ph = 1; fi = 0.0; hits = np.zeros((64, 4)); nh = 0; quiet = 0; on = True
    for f in range(n):
        O[f, 0] = x; O[f, 1] = y; O[f, 2] = th; O[f, 3] = ph; O[f, 4] = 1.0 if on else 0.0
        for s in range(64):
            vy += G * h; x += vx * h; y += vy * h; th += w * h; nx = ny = 0.0; pen = -1.0
            if ph == 1:
                while i < m - 1 and (P[i + 1, 0] - x) ** 2 + (P[i + 1, 1] - y) ** 2 <= (P[i, 0] - x) ** 2 + (P[i, 1] - y) ** 2: i += 1
                nx, ny = T[i, 1], -T[i, 0]; d = (x - P[i, 0]) * nx + (y - P[i, 1]) * ny; pen = R0 - d
                if x >= LX: ph = 2
            elif ph == 2:
                dx, dy = x - LX, y - LY; d = math.hypot(dx, dy); g = math.atan2(dx, dy); q = g - fi; q -= 2 * math.pi * round(q / (2 * math.pi)); fi += q; nx, ny = -dx / d, -dy / d; pen = d - A
                if fi >= 2 * math.pi: ph = 3
            else: nx, ny = 0.0, -1.0; pen = y - (YB - R0)
            on = pen > -.5
            if pen > 0:
                x += nx * pen; y += ny * pen; vn = vx * nx + vy * ny; tx, ty = -ny, nx; vt = vx * tx + vy * ty; slip = vt - w * R0 if True else 0.0
                if vn < 0:
                    if vn < -60 and nh < 64 and f / 60 > quiet: hits[nh, 0] = f / 60 + s * h; hits[nh, 1] = x; hits[nh, 2] = y; hits[nh, 3] = -vn; nh += 1; quiet = f / 60 + .06
                    e = rest if vn < -60 else 0.0; jn = -(1 + e) * vn; vx += jn * nx; vy += jn * ny; jt = -slip / 3.5; lim = mu * (jn + 1e-9); jt = max(-lim, min(lim, jt)); vx += jt * tx; vy += jt * ty; w -= jt * 2.5 / R0
    return O, hits[:nh]


def start(P, ft):
    """Место на горке, с которого центр шара выше нижней точки пути на ft футов."""
    d = np.gradient(P, axis=0); d /= np.hypot(*d.T)[:, None]; y = P[:, 1] - d[:, 0] * R0; return int(np.argmin(np.abs((YB - R0) - y - ft * FT)))


def sim(rest=.42, mu=.6):
    P = track(); rec = Rec(); n = int(END * FPS); T = np.array([.55 + GAP * k for k in range(len(TRY))]); runs, H_ = [], []
    for k, ft in enumerate(TRY): o, h = roll(P, start(P, ft), 6.0, rest, mu); runs.append(o); h[:, 0] += T[k]; H_ += [np.r_[q, k] for q in h]; a = o[:, 3]; print(ft, "футов:", "прошёл" if a.max() == 3 else "упал", "оторвался на", round(float(np.argmax((o[:, 4] < .5) & (a >= 1) & (np.arange(len(o)) > 5)) / 60), 2), "с; ударов", len(h), "в нижней точке на", round(float(np.argmax(a > 1) / 60), 2))
    cnt = np.zeros(n); t = np.arange(n) / FPS
    for k in range(len(TRY)): cnt[t >= (T[k] - .55 if k else 0)] = TRY[k]
    [rec.shot(cnt=c) for c in cnt]; rec.save(15, runs=np.array(runs), T=T, P=P, hits=np.array(H_), S=np.array([start(P, f) for f in TRY]))


class Scene(Fast):
    NO = 15; ROWS = [[("A 10 FT LOOP.", WHITE)], [("HOW HIGH TO", WHITE)], [("START", RED), (" THE BALL?", WHITE)]]; LABEL = "START HEIGHT, FT"; SIZE = 80; EVERY = 3

    def setup(s):
        z = s.z; s.P = z["P"]; s.T = z["T"]; s.run = z["runs"]; s.tr = TRAIN + STEP * np.arange(NT); s.hue = hue_rgb((np.arange(NT) / NT + .97) % 1.0, .90, 1.0); s.last(float(s.T[-1]) + 1.95, "14 FEET!"); P = s.P; rail = np.r_[P, np.c_[np.linspace(LX, 1935, 200), np.full(200, YB)]]
        def paint(d, m, k):
            for x in range(840, 1240, 50):                                       # леса под горкой, как у американских горок
                i = int(np.argmin(np.abs(P[:, 0] - x))); y = P[i, 1]; d.line(m([(x, y + 6), (x, 1040)]), (66, 72, 92), int(5 * k))
                for q in range(int(y) + 40, 1030, 74): d.line(m([(x, q), (x + 50, min(1040, q + 60))]), (46, 51, 68), int(3 * k)); d.line(m([(x, min(1040, q + 60)), (x + 50, max(q, 40))]), (46, 51, 68), int(3 * k)) if x + 50 < 1230 else None
            for x in (1290, 1405, 1520): d.line(m([(x, YB + 8), (x, 1040)]), (66, 72, 92), int(6 * k))
            for x in range(1600, 1930, 80): d.line(m([(x, YB + 8), (x, 1040)]), (66, 72, 92), int(5 * k))
            d.line(m([(LX + RL + 40, LY - 40), (LX + RL + 62, 1040)]), (66, 72, 92), int(7 * k)); d.line(m([(LX + RL + 42, LY + 40), (LX + RL + 6, LY + 26)]), (66, 72, 92), int(6 * k)); d.line(m([(LX + RL + 40, LY - 40), (LX + 170, LY - 150)]), (66, 72, 92), int(6 * k))
            d.line(m([(770, 1042), (1920, 1042)]), (120, 128, 150), int(4 * k)); a = np.linspace(0, 2 * np.pi, 361); C = np.c_[LX + (RL + 5) * np.sin(a), LY + (RL + 5) * np.cos(a)]; D = np.gradient(rail, axis=0); D /= np.hypot(*D.T)[:, None]; Q = rail + np.c_[-D[:, 1], D[:, 0]] * 5
            for w, c in ((15, (16, 60, 150)), (10, (52, 140, 255))): d.line(m(Q[::4]), c, int(w * k), joint="curve"); d.line(m(C), c, int(w * k), joint="curve")
            f = ImageFont.truetype(str(B.F2), int(25 * k))
            for ft in range(0, 17, 1):                                           # линейка в футах
                y = YB - R0 - ft * FT; big = ft % 5 == 0; d.line(m([(770, y), (770 + (24 if big else 12), y)]), (236, 240, 250) if big else (120, 128, 150), int((4 if big else 2.5) * k)); big and d.text(m([(764, y)])[0], str(ft), font=f, fill=(236, 240, 250), anchor="rm")
            y = LY - A; [d.line(m([(x, y), (x + 12, y)]), (120, 128, 150), int(2.5 * k)) for x in range(806, 1900, 26)]; d.text(m([(1880, y - 20)])[0], "10 FT", font=f, fill=(200, 208, 226), anchor="rm")
            for j in range(0, len(rail), 62): u = rail[min(j, len(rail) - 1)]; g = D[min(j, len(rail) - 1)]; d.line(m([u + np.array([-g[1], g[0]]) * 1, u + np.array([-g[1], g[0]]) * 11]), (190, 220, 255), int(3 * k))
            for j in range(0, 360, 16): b = math.radians(j); d.line(m([(LX + (RL + 1) * math.sin(b), LY + (RL + 1) * math.cos(b)), (LX + (RL + 11) * math.sin(b), LY + (RL + 11) * math.cos(b))]), (190, 220, 255), int(3 * k))
        s.map = plate(paint, (700, 0, W, H), 3)

    def one(s, f, k, u, col, tail=True, a=1.0):
        """Шар попытки k через u секунд после пуска."""
        o = s.run[k]; i = u * FPS; j = int(i); q = i - j
        if j + 1 >= len(o): return
        p = o[j, :2] * (1 - q) + o[j + 1, :2] * q; th = o[j, 2] * (1 - q) + o[j + 1, 2] * q
        if p[0] > W + 60: return
        if tail: streak(f, o[max(0, j - 7):j + 1, :2], R0 * .8, col, .32)
        ball(f, p[0], p[1], R0, col)
        for e in (0, math.pi): dot(f, p[0] + 9 * math.cos(th + e), p[1] + 9 * math.sin(th + e), 3.0, (18, 20, 30), .55 * a)

    def draw(s, f, i, t):
        lay(f, s.map)
        for k in range(len(TRY) - 1):                                            # следы неудач: где шар летел мимо петли
            u = t - s.T[k]; o = s.run[k]; g = np.flatnonzero((o[:, 3] == 2)); a = g[0] if len(g) else 0; e = min(int(u * FPS), a + 58)
            if e > a + 2: q = o[a:e:1]; [dot(f, x, y, 3.6, COL[k], .30 if t > s.T[k] + 2.2 else .75) for x, y in q[::2, :2]]
        for k in range(len(TRY)):
            u = t - s.T[k]; p = s.run[k][0, :2]
            if -.55 < u < 0:                                                      # захват везёт шар вверх по горке
                if k: q = s.run[k - 1][0, :2]; v = min(1.0, (u + .55) / .38); v = v * v * (3 - 2 * v); i0, i1 = s.z["S"][k - 1], s.z["S"][k]; j = int(i0 + (i1 - i0) * v); d = s.P[min(j + 3, len(s.P) - 1)] - s.P[max(0, j - 3)]; d = d / np.hypot(*d); p = s.P[j] + np.array([d[1], -d[0]]) * R0
                ball(f, p[0], p[1], R0, COL[k]); s.claw(f, p, 0.0)
            elif 0 <= u < .5: s.claw(f, p, u)
            gone = 2.30 if k < len(TRY) - 1 else 9.0
            if 0 <= u < gone: s.one(f, k, u, COL[k])
            elif k < len(TRY) - 1 and u < gone + .7: q = s.run[k][int(gone * FPS), :2]; v = u - gone; ball(f, q[0], q[1] + 60 * v + 900 * v * v, R0 * (1 - .15 * v), COL[k]) if q[1] + 900 * v * v < H + 40 else None
        for j in range(NT):
            u = t - s.tr[j]
            if u >= 0: s.one(f, len(TRY) - 1, u, s.hue[j])
        if t > TRAIN - .3 and t < s.tr[-1] + .1: p = s.run[-1][0, :2]; j = int(np.searchsorted(s.tr, t)); [ball(f, p[0] - 2, p[1] - 46 * (a + max(0.0, (s.tr[j + a] - t) / STEP if j + a < NT else 0)) , R0, s.hue[j + a]) for a in range(min(12, NT - j))]
        for h in s.z["hits"]:
            u = t - h[0]
            if 0 <= u < .32 and h[0] - s.T[int(h[4])] < 2.3: rings(f, h[1], h[2], u, 24 + min(40, h[3] / 14), WHITE, .32, 5)

    def claw(s, f, p, u):
        o = min(1.0, u / .09); x, y = p[0], p[1]; a = 1 - min(1.0, max(0.0, u - .3) / .2)
        for e in (-1, 1): b = 26 + 16 * o; line(f, [(x - 34, y - 58), (x + e * b, y - 34), (x + e * (b + 3), y + 2), (x + e * (17 + 18 * o), y + 14)], 6, (206, 214, 232), a)
        line(f, [(x - 34, y - 58), (x - 34, y - 110)], 7, (150, 158, 180), a); dot(f, x - 34, y - 58, 8, (255, 214, 60), a)


PAIRS = [(0, 1.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
