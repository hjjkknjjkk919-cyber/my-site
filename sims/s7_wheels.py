"""s2d07 «Квадратные колёса»: по дороге из перевёрнутых цепных линий многоугольник катится совершенно ровно — ни один шар не падает. Дорога становится обычной, плоской, и всё сыплется; вернулись волны — снова тихо. Слова пользователя 28.12.2026: «сделай лучше и больше таких… не стыкуется с реальностью… новое и приятное»; чертёж №2 одобрен.
Своё: настоящая геометрия (квадратный велосипед в музее математики в Нью-Йорке едет так же): ось стоит на одной высоте до последнего пикселя; на плоской дороге колесо перекатывается через угол, и удар тем сильнее, чем меньше углов. Шары лежат без клея: сухое трение и отскок.
python3 s7_wheels.py sim [зерно] | sheet [сек…] | check | render"""
import math
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, hue_rgb, shape, line, say, splat
from s7_poly import pairs

SPEC = dict(tag="s7_wheels", idea="чертёж №2 пользователя (28.12.2026): квадратные колёса на волнистой дороге; настоящий музейный опыт, в примерах ниши не встречался")
N = np.array([4, 5, 6]); RW = np.array([100.0, 95.0, 92.0]); YC = np.array([236.0, 582.0, 926.0]); XM = np.array([1335.0, 1290.0, 1380.0]); GAP = np.array([4, 5, 6]); HUE = np.array([.015, .36, .58]); AP = RW * np.cos(np.pi / N); LEN = 2 * AP * np.arcsinh(np.tan(np.pi / N)); SIDE = 2 * RW * np.sin(np.pi / N)
r_ = 8.0; HL = 316.0; RIM = 10.0; TOP = RW + 13.0; ROWS_ = 6; V0, V1, T1 = 230.0, 430.0, 7.0; WHEN = np.array([8.4, 7.5, 6.6]); FLAT = 6.2; END = 18.6; SUB = 8; G = 1350.0; KV = (V1 - V0) / T1
speed = lambda t: V0 + KV * min(t, T1)
cam = lambda t: V0 * t + KV / 2 * min(t, T1) ** 2 + KV * T1 * max(0.0, t - T1)
AX = np.c_[XM - GAP * LEN / 2, XM + GAP * LEN / 2]; XF = np.array([cam(WHEN[k]) + AX[k, 1] for k in range(3)]); FL = np.round(V1 * FLAT / SIDE) * SIDE          # с какого места дорога плоская (переднее колесо доезжает туда в миг WHEN) и сколько она длится: целое число сторон, иначе колесо не попадёт в волну


def wheel(k, x):
    """Ось колеса над местом x: насколько она выше ровной линии и угол поворота."""
    d = x - XF[k]; st = 2 * math.pi / N[k]
    if 0 < d < FL[k]: q = math.floor(d / SIDE[k]); e = d - (q + .5) * SIDE[k]; return math.sqrt(RW[k] ** 2 - e * e) - AP[k], q * st + math.asin(e / RW[k]) + st / 2
    m = 0 if d <= 0 else round(FL[k] / SIDE[k]); d = d if d <= 0 else d - FL[k]; q = round(d / LEN[k]); return 0.0, math.atan(math.sinh((d - q * LEN[k]) / AP[k])) + (q + m) * st


def road(k, x):
    """Высота дороги (вниз от линии осей): арки, а между ними плоский кусок на уровне вершин."""
    d = np.asarray(x, float) - XF[k]; d = np.where(d <= 0, d, np.maximum(0, d - FL[k])); e = d - LEN[k] * np.round(d / LEN[k]); return AP[k] * np.cosh(e / AP[k])


def pose(k, t, dx=0.0):
    """Доска с шарами: середина (x, y) и наклон; dx — насколько тележка отстала от камеры."""
    c = cam(t) + dx; a, b = (wheel(k, c + x)[0] for x in AX[k]); L = AX[k, 1] - AX[k, 0]; g = math.atan2(b - a, L); return XM[k] + dx - TOP[k] * math.sin(g), YC[k] - (a + b) / 2 - TOP[k] * math.cos(g), -g


def ride(k):
    """Ход тележки по подшагам: мотор держит скорость камеры, подъём на угол тормозит, спуск разгоняет, каждый шлепок гранью съедает часть скорости (у квадрата больше всех). На волнах подъёмов и шлепков нет — и отставания нет."""
    h = 1 / (FPS * SUB); x, v = 0.0, V0; q = [0.0]; loss = 1 - .30 * (1 - math.cos(2 * math.pi / N[k])); side = [None, None]; H_ = lambda c: (wheel(k, c + AX[k, 0])[0] + wheel(k, c + AX[k, 1])[0]) / 2
    for j in range(int(END * FPS) * SUB + 1):
        t = j * h; X = cam(t) + x; v += ((speed(t) - 3.2 * x - v) / .10 - G * (H_(X + .5) - H_(X - .5))) * h
        for w in range(2):
            d = X + AX[k, w] - XF[k]; z = math.floor(d / SIDE[k]) if 0 < d < FL[k] else None
            if z is not None and side[w] is not None and z != side[w]: v *= loss
            side[w] = z
        x += (v - speed(t)) * h; q.append(x)
    return np.array(q)


@njit(cache=True, fastmath=True)
def step(P, V, n, p0, p1, h, vr, yr, xf, fl, ap, L, cm, gone, imp):
    """Подшаг: шары, доска с бортиками (движется от p0 к p1), дорога уходит влево со скоростью vr; imp — самый сильный удар каждого шара."""
    Q = P.copy(); r = r_; mu = .45; c, s = math.cos(p1[2]), math.sin(p1[2]); c0, s0 = math.cos(p0[2]), math.sin(p0[2])
    for i in range(n): V[i, 1] += G * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
    I, J = pairs(P, 0, n, 2 * r + 1.5)
    for q in range(4):
        for m in range(len(I)):
            i, j = I[m], J[m]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d2 = dx * dx + dy * dy
            if d2 >= 4 * r * r: continue
            d = math.sqrt(d2) + 1e-6; e = (2 * r - d) / 2; dx /= d; dy /= d; P[i, 0] -= dx * e; P[i, 1] -= dy * e; P[j, 0] += dx * e; P[j, 1] += dy * e
            b = -((P[j, 0] - Q[j, 0]) - (P[i, 0] - Q[i, 0])) * dy + ((P[j, 1] - Q[j, 1]) - (P[i, 1] - Q[i, 1])) * dx; b = max(-mu * 2 * e, min(mu * 2 * e, b)) / 2; P[i, 0] += -dy * b; P[i, 1] += dx * b; P[j, 0] -= -dy * b; P[j, 1] -= dx * b
        for i in range(n):
            if not gone[i]:
                x, y = P[i, 0] - p1[0], P[i, 1] - p1[1]; u, v = x * c + y * s, -x * s + y * c
                for w in range(3):                                              # доска, левый и правый бортик
                    ax, ay, bx, by = (-HL, 0.0, HL, 0.0) if w == 0 else (-HL, 0.0, -HL - 5, -RIM) if w == 1 else (HL, 0.0, HL + 5, -RIM); ex, ey = bx - ax, by - ay; a = ((u - ax) * ex + (v - ay) * ey) / (ex * ex + ey * ey); a = 0.0 if a < 0 else 1.0 if a > 1 else a; gx, gy = ax + ex * a, ay + ey * a; dx, dy = u - gx, v - gy; d = math.hypot(dx, dy) + 1e-9; m = r + 5.0
                    if d >= m: continue
                    if w == 0 and dy > 0 and v > 6: continue
                    if w == 0 and dy > -.2 * d: dx, dy = 0.0, -1.0
                    else: dx /= d; dy /= d
                    e = m - d; wx, wy = dx * c - dy * s, dx * s + dy * c; P[i, 0] += wx * e; P[i, 1] += wy * e; hx, hy = p1[0] + gx * c - gy * s - (p0[0] + gx * c0 - gy * s0), p1[1] + gx * s + gy * c - (p0[1] + gx * s0 + gy * c0); b = -(P[i, 0] - Q[i, 0] - hx) * wy + (P[i, 1] - Q[i, 1] - hy) * wx; b = max(-mu * e, min(mu * e, b)); P[i, 0] += wy * b; P[i, 1] -= wx * b; x, y = P[i, 0] - p1[0], P[i, 1] - p1[1]; u, v = x * c + y * s, -x * s + y * c
            z = P[i, 0] + cm - xf; z = z if z <= 0 else max(0.0, z - fl); e = z - L * round(z / L); y = yr + ap * math.cosh(e / ap)
            if P[i, 1] > y - r - 3:                                               # дорога: толкает по нормали к арке и увозит влево
                g = math.sinh(e / ap); q_ = math.sqrt(1 + g * g); k = (P[i, 1] - y + r + 3) / q_; P[i, 0] += g / q_ * k; P[i, 1] -= k / q_; P[i, 0] += (-vr * h - (P[i, 0] - Q[i, 0])) * .20
    for i in range(n):
        vx, vy = (P[i, 0] - Q[i, 0]) / h, (P[i, 1] - Q[i, 1]) / h; dv = math.hypot(vx - V[i, 0], vy - V[i, 1]); e = .42 if dv > 90 else 0.0; imp[i] = max(imp[i], dv); V[i, 0] = vx + (vx - V[i, 0]) * e * .5; V[i, 1] = vy + (vy - V[i, 1]) * e; q = math.hypot(V[i, 0], V[i, 1])
        if q > 1500: V[i, 0] *= 1500 / q; V[i, 1] *= 1500 / q


def knocks(D):
    """Каждый шаг каждого колеса: миг, место, полоса, волна (0) или плоский удар (1), сила."""
    q = []
    for k in range(3):
        for x in AX[k]:
            p = None
            for i in range(int(END * FPS) * SUB):
                t = i / (FPS * SUB); d = cam(t) + D[k][i] + x - XF[k]; z = (0, math.floor(d / LEN[k] + .5)) if d <= 0 else (1, math.floor(d / SIDE[k])) if d < FL[k] else (2, math.floor((d - FL[k]) / LEN[k] + .5))
                if p is not None and z != p: q.append((t, x + D[k][i], YC[k] + AP[k], k, float(z[0] == 1 or p[0] == 1), speed(t) * math.tan(math.pi / N[k])))
                p = z
    return np.array(sorted(q))


def sim(seed=1):
    g = np.random.default_rng(int(seed)); m = int((2 * HL - 2) // (2 * r_)); P0 = np.array([((i - (m - 1 - j) / 2) * 2 * r_, -(r_ + 5) - j * r_ * math.sqrt(3)) for j in range(ROWS_) for i in range(m - j)]); n = len(P0); F = int(END * FPS); X = np.zeros((F, 3, n, 2), np.float32); LOST = np.full((3, n), 99.0); h = 1 / (FPS * SUB); D = [ride(k) for k in range(3)]; V = [np.zeros((n, 2)) for _ in range(3)]; P = [P0 + pose(k, 0)[:2] + g.normal(0, .02, P0.shape) for k in range(3)]; HIT = []; quiet = np.zeros((3, n))
    for f in range(F):
        for k in range(3):
            X[f, k] = P[k]; imp = np.zeros(n)
            for s in range(SUB):
                t = (f + s / SUB) / FPS; j = f * SUB + s; p0, p1 = np.array(pose(k, t, D[k][j])), np.array(pose(k, t + h, D[k][j + 1])); step(P[k], V[k], n, p0, p1, h, speed(t), YC[k], XF[k], FL[k], AP[k], LEN[k], cam(t + h), LOST[k] < 90, imp)
            y = (P[k][:, 0] - p1[0]) * -math.sin(p1[2]) + (P[k][:, 1] - p1[1]) * math.cos(p1[2]); LOST[k][(y > 6) & (LOST[k] > 90)] = f / FPS
            for i in np.flatnonzero((imp > 140) & (quiet[k] <= f) & (P[k][:, 0] > 700)): HIT.append((f / FPS, P[k][i, 0], P[k][i, 1], imp[i], k, LOST[k][i] < 90)); quiet[k][i] = f + 7
    c = np.array([(LOST <= f / FPS).sum() for f in range(F)]); rec = Rec(); [rec.shot(cnt=v) for v in c]; rec.save(33, X=X, lost=LOST, hit=np.array(HIT), tick=knocks(D), dx=np.array(D)[:, ::SUB][:, :F]); w = int(WHEN.min() * FPS); print("шаров", 3 * n, "до плоской дороги упало", int(c[w - 1]), "всего", c[-1], "по тележкам", (LOST < 90).sum(1), "первый", round(float(LOST.min()), 2), "последний", round(float(LOST[LOST < 90].max()), 2), "снова волны", [round(float(next(t for t in np.arange(0, 30, .01) if cam(t) + AX[k, 0] > XF[k] + FL[k])), 2) for k in range(3)], "ударов", len(HIT)); print("отставание тележек до", np.round(np.min(D, 1), 1), "точек; на волнах шар относительно экрана сдвигается за кадр не больше чем на", round(float(np.abs(np.diff(X[: w - 1], axis=0)).max()), 3), "точки")


class Scene(Fast):
    NO = 33; ROWS = [[("SQUARE WHEELS,", WHITE)], [("A WAVY ROAD.", WHITE)], [("HOW MANY ", WHITE), ("BALLS", RED)], [("WILL FALL?", WHITE)]]; LABEL = "BALLS LOST"; SIZE = 74; EVERY = 2

    def setup(s): s.col = hue_rgb((s.z["X"][0, 0, :, 0] - XM[0] + HL) / (2 * HL) * .84).astype(np.float32); s.last(float(s.z["lost"][s.z["lost"] < 90].max()) + .35, "BLAME THE FLAT ROAD!")

    def sign(s, f, k, a, up, dn):
        if not 660 < a < W + 80: return
        y = YC[k] - 34; d = 62.0; line(f, [(a, YC[k] + AP[k] + 8), (a, y)], 9, (150, 156, 170)); shape(f, np.array([(a, y - 2 * d), (a + d, y - d), (a, y), (a - d, y - d)]), (255, 208, 40), (240, 170, 10)); e = d - 8; line(f, [(a, y - d - e), (a + e, y - d), (a, y - d + e), (a - e, y - d), (a, y - d - e)], 3.5, (20, 16, 8)); say(f, up, a, y - d - 13, 27, (20, 16, 8)); say(f, dn, a, y - d + 15, 27, (20, 16, 8))

    def lane(s, f, k, i, t):
        c = cam(t); col = hue_rgb(np.array([HUE[k]]))[0].astype(float); cusp = np.r_[XF[k] + LEN[k] * (np.arange(-60, 0) + .5), XF[k] + FL[k] + LEN[k] * (np.arange(0, 60) + .5)] - c; x = np.unique(np.r_[np.arange(750, W + 4, 4.0), cusp]); x = x[(x >= 750) & (x <= W + 4)]; y = YC[k] + road(k, x + c); q = np.c_[x, y]
        s.sign(f, k, XF[k] - c - 40, "FLAT", "ROAD"); s.sign(f, k, XF[k] + FL[k] - c - 40, "WAVY", "ROAD")
        P = s.z["X"][i, k].astype(float); lost = s.z["lost"][k] <= t; R = np.full(len(P), r_ - .25)
        line(f, [(750, YC[k]), (W, YC[k])], 2.0, WHITE, .16)
        shape(f, np.vstack([q, [(W + 4, YC[k] + RW[k] + 24), (750, YC[k] + RW[k] + 24)]]), col * .62, col * .20); line(f, q, 6.5, np.minimum(255, col * .85 + 40))
        dx = float(s.z["dx"][k, i]); ax = AX[k] + dx; a, b, g = pose(k, t, dx); u = np.array((math.cos(g), math.sin(g))); v = np.array((-u[1], u[0])); at = lambda p, q: np.array((a, b)) + u * p + v * q; E = [(x_, YC[k] - wheel(k, c + x_)[0]) for x_ in ax]
        line(f, E, 8, (120, 126, 142)); line(f, [E[0], at(0, 0), E[1]], 7, (120, 126, 142)); [line(f, [e, at(AX[k, w] - XM[k], 0)], 10, (176, 183, 199)) for w, e in enumerate(E)]
        for w, e in enumerate(E):
            th = wheel(k, c + ax[w])[1]; an = th + math.pi / 2 + math.pi / N[k] + 2 * math.pi * np.arange(N[k]) / N[k]; p = np.c_[e[0] + (RW[k] - 2) * np.cos(an), e[1] + (RW[k] - 2) * np.sin(an)]; shape(f, p, np.minimum(255, col * .95 + 24), col * .60); line(f, np.vstack([p, p[:1]]), 5.0, np.minimum(255, col * .45 + 140)); [line(f, [e, (e[0] + RW[k] * .74 * math.cos(z), e[1] + RW[k] * .74 * math.sin(z))], 4, np.minimum(255, col * .4 + 100), .55) for z in an]; splat(f, np.array([e[0]]), np.array([e[1]]), np.array([12.0]), np.array([[245, 247, 255]], np.float32))
        line(f, [at(-HL - 5, -RIM), at(-HL, 0), at(HL, 0), at(HL + 5, -RIM)], 10, (236, 239, 247)); splat(f, P[:, 0], P[:, 1], R, s.col)

    def draw(s, f, i, t):
        for k in (2, 1, 0): s.lane(f, k, i, t)
        f[:, 750:880] *= (np.linspace(0, 1, 130, dtype=np.float32) ** 1.2)[None, :, None]; f[:, :750] = 0; np.minimum(f, 255, out=f)


PAIRS = [(0, 3.0), (0, 9.5)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
