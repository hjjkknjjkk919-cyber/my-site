"""s2d06 №7 «Шестерни»: каждая следующая в 10 раз медленнее, последняя повернётся через миллиарды лет. Откуда: «Lull Loops» wGbYIVDjEEI, 7-я механика, 3:08–3:57.
С кадров снято: шестерни спиралью из центра, прибавляются группами (5 → 13 → 21 → 34), первая крутится, дальние стоят. Своё: передача честная — маленькая шестерёнка на оси ведёт большое колесо (8 : 80 зубьев), цвет от горячего к ледяному, под надписью — за сколько повернётся последняя;
развязка: крутим ПОСЛЕДНЮЮ — тогда каждая к началу в 10 раз быстрее, первая не выдерживает, и вся цепь разлетается.
python3 s6_clock.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, GREY, Fast, Rec, main, circle, shape, fill, dot, shine, ease, digits, over, text, hue_rgb

SPEC = dict(tag="s6_clock", ref="Lull Loops wGbYIVDjEEI, шестерни в 10 раз медленнее, 3:08–3:57")
CX, CY, RI = 1235.0, 540.0, 490.0; N = 18; RW, RP, ZW, ZP = 100.0, 10.0, 80, 8; T0 = .30; TURN = 11.35; BANG = 15.05; GAP = .105
TAKES = ["1 SEC", "10 SEC", "2 MIN", "17 MIN", "3 HOURS", "1 DAY", "12 DAYS", "4 MONTHS", "3 YEARS", "32 YEARS", "317 YEARS", "3,169 YEARS", "31,688 YEARS", "316,881 YEARS", "3 MILLION YEARS", "32 MILLION YEARS", "317 MILLION YEARS", "3 BILLION YEARS"]             # 10^k секунд


def chain():
    """Оси по спирали: от оси до оси ровно радиус колеса плюс радиус шестерёнки."""
    q = [np.array([20.0, 62.0])]; r = lambda th: 66 + 206 * th / (2 * math.pi); th = 0.0; q = [r(0) * np.array([math.cos(1.2), math.sin(1.2)])]
    while len(q) < N:
        lo, hi = th, th + 2.6
        for _ in range(50): m = (lo + hi) / 2; p = r(m) * np.array([math.cos(1.2 + m), math.sin(1.2 + m)]); lo, hi = (m, hi) if np.hypot(*(p - q[-1])) < RW + RP else (lo, m)
        th = lo; q.append(r(th) * np.array([math.cos(1.2 + th), math.sin(1.2 + th)]))
    return np.array(q)


O = chain() * .985 + (CX - 6, CY + 4)
def arrive(k): return 0.0 if k == 0 else T0 + sum(np.interp(np.arange(k - 1), [0, 4, 15], [.86, .66, .52]))


def sim():
    n = int((BANG + GAP * (N - 1) + 1.30) * FPS); rec = Rec(); ta = np.array([arrive(k) for k in range(N)]); w = np.zeros(N); a = np.zeros(N); A = []; W_ = []; back = TURN + .35
    for i in range(n):
        t = i / FPS
        for k in range(N):
            fw = 2 * math.pi * 10.0 ** -k * (-1) ** k * (1 - ease((t - TURN) / .30))                        # сначала крутит первая
            lag = back + (N - 1 - k) * .085; u = max(0.0, t - lag); bk = (-1) ** k * min(60.0, .10 * 1.62 ** (N - 1 - k) * (1 - math.exp(-u / .9))) if u > 0 else 0.0       # потом последняя: чем ближе к началу, тем быстрее
            w[k] = fw + bk; a[k] += w[k] / FPS
        rec.shot(cnt=int((ta <= t).sum()) - 1); A.append(a.copy()); W_.append(np.abs(w))
    rec.save(7, ang=np.array(A), spd=np.array(W_), ta=ta, turn=TURN, back=back, bang=BANG + GAP * np.arange(N), O=O); print("последнее колесо встало на", round(float(ta[-1]), 2), "радиус спирали", round(float(np.hypot(*(O[-1] - (CX, CY))) + RW)))


def wheel(z, r, h, holes=True):
    """Контур колеса: зубья и пять окон."""
    a = (np.arange(z)[:, None] + np.array([-.30, -.17, .17, .30])) * 2 * np.pi / z; q = np.array([r - h * .55, r + h * .45, r + h * .45, r - h * .55]); P = np.stack([q * np.cos(a), q * np.sin(a)], -1).reshape(-1, 2); L = [P]
    if holes:
        for k in range(5): m = 2 * np.pi * (k + .5) / 5; u = np.linspace(m - .46, m + .46, 9); v = np.linspace(m + .36, m - .36, 7); L.append(np.r_[np.c_[.80 * r * np.cos(u), .80 * r * np.sin(u)], np.c_[.30 * r * np.cos(v), .30 * r * np.sin(v)]])
    return np.concatenate(L), np.cumsum([len(q) for q in L])


class Scene(Fast):
    NO = 7; ROWS = [[("EVERY GEAR IS", WHITE)], [("10X SLOWER.", RED)], [("CAN YOU TURN", WHITE)], [("THE LAST ONE?", WHITE)]]; LABEL = "LAST GEAR: 1 TURN IN"; SIZE = 86; EVERY = 1

    def setup(s):
        s.w, s.we = wheel(ZW, RW, 6.4); s.p, s.pe = wheel(ZP, RP, 6.0, False); h = np.interp(np.arange(N), [0, 5, 10, N - 1], [.985, 1.13, 1.42, 1.60]); s.c = hue_rgb(h % 1).astype(float); g = np.random.default_rng(5); s.pc = []
        for k in range(N):                                                     # осколки колеса: 9 секторов с зубьями
            c = np.sort((np.arange(9) + g.uniform(-.3, .3, 9)) * 2 * np.pi / 9)
            for q in range(9): u = np.linspace(c[q], c[(q + 1) % 9] + (2 * np.pi if q == 8 else 0), 13); m = u.mean(); r = np.where(np.arange(13) % 2, RW + 3, RW - 3); L = np.r_[np.c_[r * np.cos(u), r * np.sin(u)], np.c_[24 * np.cos(u[::-4]), 24 * np.sin(u[::-4])]]; o = 62 * np.array([math.cos(m), math.sin(m)]); s.pc.append((k, L - o, o, m, g.uniform(260, 900), g.uniform(-320, 60), g.uniform(-9, 9)))
        s.last(TURN - .15, "NOW TURN THE LAST ONE")

    def rot(s, L, a, o, k=1.0): c, d = math.cos(a) * k, math.sin(a) * k; return np.c_[o[0] + L[:, 0] * c - L[:, 1] * d, o[1] + L[:, 0] * d + L[:, 1] * c]

    def draw(s, f, i, t):
        z = s.z; circle(f, CX, CY, RI, 8.0, np.array(WHITE, float), 1.0)
        for k in np.where(z["ta"] <= t)[0]:
            if t >= z["bang"][k]: continue
            e = t - z["ta"][k]; q = 1 + .30 * (1 - ease(e / .13)) if k else 1.0; o = z["O"][k]; a = z["ang"][i, k]; w = z["spd"][i, k]; b = ease((w - 9) / 22); hot = ease((w - 14) / 40) * (.5 + .5 * ease((t - TURN) / 1.2)); c = s.c[k] * (1 - hot) + np.array([255.0, 236, 200]) * hot; sh = 5.0 * math.sin(t * 95 + k) * ease((w - 30) / 30); o = o + (sh, -sh * .7)
            if hot > .05: shine(f, o[0], o[1], RW * 1.7, c, .55 * hot)
            if b < 1: P = s.rot(s.w, a, o, q); shape(f, P, np.minimum(255, c * 1.02 + 12), c * .52, 1 - b, s.we); dot(f, *(o + .905 * RW * q * np.array([math.cos(a), math.sin(a)])), 5.5, WHITE, 1 - b)
            if b > 0: dot(f, *o, RW * q + 2, c * .78, b, .80 * RW * q); dot(f, *o, .80 * RW * q, c * .30, b * .92, .31 * RW * q); dot(f, *o, .31 * RW * q, c * .85, b)
            dot(f, *o, 19.0 * q, c * .40 + 20, 1.0); shape(f, s.rot(s.p, a, o, q * 1.0), (255, 255, 255), (170, 176, 190), 1.0, s.pe); dot(f, *o, 3.2, (30, 32, 40))
            if e < .16 and k: dot(f, *o, RW * (1 + .5 * e / .16), WHITE, .5 * (1 - e / .16), RW * (1 + .5 * e / .16) - 5)
        if TURN - .1 < t < z["bang"][-1]:                                          # кто крутит: красная дуга со стрелкой вокруг последнего колеса
            o = z["O"][-1]; r = RW + 17; g = ease((t - TURN + .1) / .15); a0 = -2.2 + (t - TURN) * .55; a1 = a0 - 1.9 * g * (-1) ** N; u = np.linspace(a0, a1, 24); L = np.r_[np.c_[(r + 4) * np.cos(u), (r + 4) * np.sin(u)], np.c_[(r - 4) * np.cos(u[::-1]), (r - 4) * np.sin(u[::-1])]] + o; shape(f, L, RED); d = -1 if a1 < a0 else 1; e = np.array([math.cos(a1), math.sin(a1)]); v = np.array([-e[1], e[0]]) * d; shape(f, [o + e * (r + 15), o + e * (r - 15), o + e * r + v * 24], RED)
        for k, L, o, m, v, up, sp in s.pc:
            u = t - z["bang"][k]
            if not 0 <= u < 1.8: continue
            a = z["ang"][min(s.n - 1, int(z["bang"][k] * FPS)), k]; c, d = math.cos(a), math.sin(a); q = z["O"][k] + np.array([o[0] * c - o[1] * d, o[0] * d + o[1] * c]); dr = np.array([math.cos(m + a), math.sin(m + a)]); y = q + dr * v * u + np.array([0, up * u + 1500 * u * u / 2]); g = max(0.0, 1 - u / .25); col = s.c[k] * (1 - g) + 255 * g; shape(f, s.rot(L, a + sp * u, y), np.minimum(255, col * 1.02 + 10), col * .55)
        for k in range(N):
            u = t - z["bang"][k]
            if 0 <= u < .16: o = z["O"][k]; shine(f, o[0], o[1], 190.0, np.array([255.0, 240, 215]), 1.1 * (1 - u / .16)); dot(f, *o, 60 + 900 * u, WHITE, .5 * (1 - u / .16), 54 + 900 * u)

    def panel(s, f, i, t):
        k = ease((t - .10) / .14)
        if k <= 0: return f
        f[:, :s.hx] = f[:, :s.hx] * (1 - s.hm * k) + s.hb * k; j = int(s.z["cnt"][i]); e = t - s.z["ta"][j]; b = max(0.0, 1 - e / .16) if j else 0.0; a = digits(TAKES[j], int(74 + 2 * round(4 * b)), YELLOW); over(f, a * np.float32(k), s.hud.x, int(s.hud.cy))
        if t > s.end[0]: e = min(1.0, (t - s.end[0]) / .12); over(f, s.end[1] * np.float32(e), s.hud.x, int(s.hud.cy + B.MID + 34 + 14 * (1 - e) ** 2))
        return f


PAIRS = [(190, .6), (196, 2.5), (206, 5.0), (216, 8.0), (224, 10.8), (234, 15.4)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 512.0)
