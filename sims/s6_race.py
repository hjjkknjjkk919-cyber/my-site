"""s2d06 №22 «Гонка флагов»: десять стеклянных шариков с флагами катятся по жёлобам, в двух жёлобах дырки — кто упал, тот срезал. Откуда: Benny Animations y0-jQw4F5VI, 22-я механика, 5:18–5:35 («Which marble wins the race?»).
С кадров снято: высокий ящик, жёлобы зигзагом, шарики стартуют кучкой, рядом порядок финиша. Своё: вместо цветов — флаги (зритель болеет за свою страну), дырки-срезки меняют лидера, вертушка сбивает всех в кучу, таблица справа живая, а внизу шарики сами встают в очередь: 1, 2, 3…
Всё катится само: тяжесть, наклон, столкновения; дырка чуть шире шарика — быстрый её перелетает, медленный проваливается.
python3 s6_race.py search | sim [зерно] | sheet [сек…] | ref <раскадровка> | check | render"""
import math, sys
import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy.ndimage import median_filter
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, GREY, Fast, Rec, main, near, push, settle, dot, shape, text, stamp, plate, lay

SPEC = dict(tag="s6_race", ref="Benny Animations y0-jQw4F5VI, «Which marble wins the race?», 5:18–5:35")
XL, XR = 800.0, 1660.0; RB = 29.0; NB = 10; TH = 5.0; GAP = 122.0; Y0, DY, RISE = 118.0, 141.0, 62.0; HOLE = {2: (900.0, 971.0), 4: (1176.0, 1247.0)}
NAME = ["USA", "INDIA", "BRAZIL", "INDONESIA", "MEXICO", "UK", "GERMANY", "JAPAN", "TURKEY", "CANADA"]; CODE = ["USA", "IND", "BRA", "IDN", "MEX", "UK", "GER", "JPN", "TUR", "CAN"]
RAMP = [((XL, Y0 + DY * k), (XR - GAP, Y0 + DY * k + RISE)) if k % 2 == 0 else ((XR, Y0 + DY * k), (XL + GAP, Y0 + DY * k + RISE)) for k in range(6)]
FL = ((XL, 986.0), (XR, 1012.0)); LID = ((XL + 142, 986.0 + 26 * 142 / 860 - 2 * RB - 13), (XR, 1012.0 - 2 * RB - 13)); FIN = XL + 160; SP = (1420.0, None)


def ry(k, x): (a, b), (c, d) = RAMP[k]; return b + (d - b) * (x - a) / (c - a)


def rails():
    S = []
    for k, (p, q) in enumerate(RAMP):
        if k in HOLE: h = HOLE[k]; S += [(*p, h[0], ry(k, h[0])), (h[1], ry(k, h[1]), *q)]
        else: S.append((*p, *q))
    return np.array(S + [(*FL[0], *FL[1]), (*LID[0], *LID[1]), (XL, -400, XL, 1012), (XR, -400, XR, 1012)], float)


HUB = np.array([SP[0], ry(4, SP[0]) - 78.0]); ARM = 56.0; OM = 3.4


@njit(cache=True)
def run(P, V, R, on, st, S, hub, ang, t, h, sub, g, hits, nh, OM, ARM):
    n = len(P)
    for q in range(sub):
        Q = P.copy(); K = np.zeros(n, np.int64); N_ = np.zeros((n, 2)); W_ = np.ones(n); ang += OM * h
        for i in range(n): V[i, 1] += g * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        I, J, rm = near(P, R, on, n, .10)
        for it in range(4):
            push(P, R, I, J, 3.0, W_)
            for i in range(n):
                for k in range(len(S) + 3):
                    if k < len(S): ax, ay, bx, by = S[k]; w = 5.0; kind = 1
                    else: a = ang + (k - len(S)) * 2 * math.pi / 3; ax, ay = hub; bx, by = ax + ARM * math.cos(a), ay + ARM * math.sin(a); w = 6.0; kind = 2
                    dx, dy = bx - ax, by - ay; u = ((P[i, 0] - ax) * dx + (P[i, 1] - ay) * dy) / (dx * dx + dy * dy); u = min(1.0, max(0.0, u)); x, y = P[i, 0] - ax - dx * u, P[i, 1] - ay - dy * u; d = math.hypot(x, y)
                    if d < R[i] + w and d > 1e-6: x /= d; y /= d; P[i, 0] += x * (R[i] + w - d); P[i, 1] += y * (R[i] + w - d); N_[i, 0] = x; N_[i, 1] = y; K[i] = kind
        nh = settle(P, V, Q, K, N_, on, st, n, h, .99985, .34, 12.0, 1400.0, 1500.0, hits, nh, t + q * h, 70.0)
    return ang, nh


def prog(P):
    """Сколько пройдено: номер жёлоба под шариком и путь по нему."""
    o = np.zeros(len(P))
    for i, (x, y) in enumerate(P):
        k = 0
        while k < 6 and (y > ry(k, x) or (k % 2 == 0 and x > XR - GAP) or (k % 2 and x < XL + GAP)) and not (y < ry(k, x) and k > 5): k += 1
        o[i] = k * 860 + (x - XL if k % 2 == 0 else XR - x)
    return o


def sim(seed=302, save=1, g=840.0):
    rg = np.random.default_rng(int(seed)); who = rg.permutation(NB); P = np.array([(XL + 44 + 66 * (k % 5) + rg.uniform(-3, 3), Y0 - 40 - 66 * (k // 5) + rg.uniform(-3, 3)) for k in range(NB)]); V = rg.normal(0, 14, (NB, 2)); R = np.full(NB, RB); on = np.ones(NB, np.bool_); st = np.zeros(NB, np.int64); hits = np.zeros((60000, 6)); nh = 0; S = rails(); ang = float(rg.uniform(0, 2)); fin = np.zeros(NB); order = []; rec = Rec(); A, G_, ROT = [], [], []; rot = rg.uniform(-.4, .4, NB)
    for fi in range(int(27 * FPS)):
        t = fi / FPS; rec.shot(P, R, on, cnt=len(order)); A.append(ang); G_.append(prog(P)); ROT.append(rot.copy()); ang, nh = run(P, V, R, on, st, S, HUB, ang, t, 1 / FPS / 6, 6, g, hits, nh, OM, ARM); rot += V[:, 0] / FPS / RB
        for i in range(NB):
            if not fin[i] and P[i, 1] > 938 and P[i, 0] > FIN: fin[i] = t; order.append(i)
        if (len(order) and t > fin[order[0]] + 3.4) or (len(order) == NB and t > fin.max() + .7): break
    G_ = np.array(G_); T = fin[order]; win = T[0] if len(T) else 99; lead = [int(np.argmax(v)) for v in G_[: int(win * FPS)]] if len(T) else []; ch = sum(a != b for a, b in zip(lead, lead[1:])); late = sum(a != b for a, b in zip(lead[-480:], lead[-479:])); end2 = sum(a != b for a, b in zip(lead[-150:], lead[-149:])); ok = len(T) >= 4 and 16.6 < T[0] < 19.4 and T[1] - T[0] < .75 and T[3] - T[0] < 3.3 and late >= 3 and end2 >= 1
    if save or ok: print(int(seed), "победил", NAME[who[order[0]]] if order else None, "в", np.round(T, 1).tolist(), "смен лидера", ch, "за последние 8 с", late)
    if save: rec.save(22, ang=np.array(A), prog=G_, rot=np.array(ROT), order=np.array(order), fin=T, who=who, hits=hits[:nh])
    return ok


def one(a): return sim(a, 0)


def search():
    from multiprocessing import Pool
    with Pool(4) as p: print("годных", sum(p.imap_unordered(one, range(1, 401), 5)))


def flags(n=54, k=6):
    """Десять флагов кружками: RGBA (premultiplied)."""
    m = n * k; O = []; X = lambda *v: [int(round((q + 1) / 2 * m)) for q in v]
    for c in CODE:
        im = Image.new("RGB", (m, m), (255, 255, 255)); d = ImageDraw.Draw(im); r = lambda x0, y0, x1, y1, col: d.rectangle(X(x0, y0, x1, y1), fill=col); e = lambda x, y, q, col: d.ellipse(X(x - q, y - q, x + q, y + q), fill=col); poly = lambda p, col: d.polygon([tuple(X(*q)) for q in p], fill=col)
        if c == "USA":
            for a in range(0, 9, 2): r(-1, -1 + a * 2 / 9, 1, -1 + (a + 1) * 2 / 9, (206, 28, 52))
            r(-1, -1, .02, .12, (34, 52, 130)); [e(-.80 + .30 * i, -.74 + .26 * j, .062, (255, 255, 255)) for i in range(3) for j in range(4) if (i - 0) ** 2 + (j - 1.5) ** 2 < 7]
        if c == "IND": r(-1, -1, 1, -.34, (255, 146, 36)); r(-1, .34, 1, 1, (18, 142, 54)); e(0, 0, .27, (18, 36, 140)); e(0, 0, .19, (255, 255, 255)); e(0, 0, .08, (18, 36, 140))
        if c == "BRA": r(-1, -1, 1, 1, (0, 156, 62)); poly([(-.88, 0), (0, -.66), (.88, 0), (0, .66)], (255, 218, 0)); e(0, 0, .36, (0, 44, 122))
        if c == "IDN": r(-1, -1, 1, 0, (226, 24, 44))
        if c == "MEX": r(-1, -1, -.34, 1, (0, 110, 74)); r(.34, -1, 1, 1, (206, 22, 40)); e(0, 0, .20, (140, 96, 48)); e(0, .04, .11, (70, 130, 70))
        if c == "UK": r(-1, -1, 1, 1, (20, 38, 122)); [d.line(X(a, -1, b, 1), fill=(255, 255, 255), width=int(m * .17)) for a, b in ((-1, 1), (1, -1))]; [d.line(X(a, -1, b, 1), fill=(204, 18, 46), width=int(m * .065)) for a, b in ((-1, 1), (1, -1))]; r(-.24, -1, .24, 1, (255, 255, 255)); r(-1, -.24, 1, .24, (255, 255, 255)); r(-.14, -1, .14, 1, (204, 18, 46)); r(-1, -.14, 1, .14, (204, 18, 46))
        if c == "GER": r(-1, -1, 1, -.34, (26, 26, 30)); r(-1, -.34, 1, .34, (226, 0, 20)); r(-1, .34, 1, 1, (255, 208, 0))
        if c == "JPN": e(0, 0, .50, (196, 0, 44))
        if c == "TUR": r(-1, -1, 1, 1, (228, 12, 32)); e(-.14, 0, .48, (255, 255, 255)); e(-.02, 0, .385, (228, 12, 32)); poly([(.46 + (.20 if j % 2 == 0 else .08) * math.cos(math.pi + j * math.pi / 5), (.20 if j % 2 == 0 else .08) * math.sin(math.pi + j * math.pi / 5)) for j in range(10)], (255, 255, 255))
        if c == "CAN": r(-1, -1, -.48, 1, (222, 22, 40)); r(.48, -1, 1, 1, (222, 22, 40)); L = [(0, -.44), (.08, -.28), (.17, -.33), (.13, -.08), (.25, -.21), (.28, -.13), (.42, -.16), (.37, 0), (.43, .05), (.22, .21), (.25, .30), (.03, .26), (.03, .46)]; poly(L + [(-x, y) for x, y in L[::-1]], (222, 22, 40))
        a = np.asarray(im, np.float32).reshape(n, k, n, k, 3).mean((1, 3)) / 255; y, x = np.mgrid[:n, :n] + .5; q = np.hypot(x - n / 2, y - n / 2); al = np.clip(n / 2 - q, 0, 1)[..., None].astype(np.float32); edge = np.clip((q - (n / 2 - 5)) / 5, 0, 1)[..., None] * .34; O.append(np.concatenate([a * (1 - edge) * al, al], 2).astype(np.float32))
    return O


class Scene(Fast):
    NO = 22; ROWS = [[("PICK A FLAG.", WHITE)], [("WHO GETS", WHITE)], [("THERE", WHITE)], [("FIRST?", RED)]]; LABEL = "FINISHED"; SIZE = 90; EVERY = 1

    def setup(s):
        s.fl = flags(); s.who = s.z["who"].astype(int); s.ord = s.z["order"].astype(int); s.code = [text(c, B.F2, 38, WHITE) for c in CODE]; s.last(float(s.z["fin"][0]) + .10, f"{NAME[s.who[s.ord[0]]]} WINS!"); g = s.z["prog"].copy(); f = np.full(NB, 9e9); f[s.ord] = s.z["fin"]
        for i in s.ord: j = int(f[i] * FPS); g[j:, i] = 1e6 - 1e3 * np.where(s.ord == i)[0][0]
        g[1:] = np.maximum.accumulate(g, 0)[1:]; rk = (-g).argsort(1, kind="stable").argsort(1).astype(float); rk = median_filter(rk, size=(17, 1), mode="nearest"); s.y = rk.copy()      # обгон короче 0,15 с таблица не замечает, иначе строка дёргается на один кадр
        for q in range(1, s.n): s.y[q] = s.y[q - 1] + np.clip(rk[q] - s.y[q - 1], -.09, .09)                              # строки таблицы меняются местами плавно
        def rail(d, p, k):
            c = (255, 255, 255, 255)
            for a, b, x, y in rails()[:-2]: d.line(p([(a, b), (x, y)]), fill=c, width=int(2 * TH * k)); [d.ellipse([*p([(u - TH, v - TH)])[0], *p([(u + TH, v + TH)])[0]], fill=c) for u, v in ((a, b), (x, y))]
            d.line(p([(XL - 1, 30), (XL - 1, 1014)]), fill=c, width=int(2 * TH * k)); d.line(p([(XR + 1, 30), (XR + 1, 1014)]), fill=c, width=int(2 * TH * k))
            for a in range(4): [d.rectangle([*p([(FIN + 13 * b, LID[0][1] + 6 + 14 * a)])[0], *p([(FIN + 13 * b + 13, LID[0][1] + 20 + 14 * a)])[0]], fill=(255, 255, 255, 235) if (a + b) % 2 else (70, 74, 88, 255)) for b in range(2)]
            for h, (a, b) in HOLE.items(): [d.polygon(p([(x_ - 9, ry(h, x_) - 30 - 14 * q), (x_ + 9, ry(h, x_) - 30 - 14 * q), (x_, ry(h, x_) - 19 - 14 * q)]), fill=(255, 92, 92, 255)) for x_ in ((a + b) / 2,) for q in range(2)]
        s.rail = plate(rail, (780, 20, 1690, 1030)); s.no = [text(str(k + 1), B.F2, 30, YELLOW if k == 0 else GREY) for k in range(NB)]

    def marble(s, f, x, y, k, rot=0.0, z=1.0, a=1.0): stamp(f, s.fl[k], float(x), float(y), float(z * 2 * RB / 54), float(a), float(rot)); r = RB * z; dot(f, x, y, r, (255, 255, 255), .28 * a, r - 1.6); dot(f, x - .34 * r, y - .44 * r, r * .22, (255, 255, 255), .62 * a); dot(f, x - .10 * r, y - .60 * r, r * .10, (255, 255, 255), .5 * a)

    def draw(s, f, i, t):
        lay(f, s.rail); p, r, I = s.at(i); a = float(s.z["ang"][i])
        for q in range(3): b = a + q * 2 * math.pi / 3; e = HUB + ARM * np.array([math.cos(b), math.sin(b)]); n_ = np.array([-math.sin(b), math.cos(b)]) * 6; shape(f, [HUB + n_, e + n_, e - n_, HUB - n_], (64, 200, 255)); dot(f, *e, 6, (64, 200, 255))
        dot(f, *HUB, 11, (255, 255, 255)); dot(f, *HUB, 5, (30, 70, 110)); w = 0 if t < s.z["fin"][0] else 1
        for k in range(NB): s.marble(f, p[k, 0], p[k, 1], s.who[k], s.z["rot"][i, k])
        if w: k = s.ord[0]; e = min(1.0, (t - s.z["fin"][0]) / .2); dot(f, p[k, 0], p[k, 1], RB + 5, YELLOW, e, RB + 1)
        for k in np.argsort(-s.y[i]): y = 92 + 100 * s.y[i, k]; s.marble(f, 1740.0, y, s.who[k], 0.0, 1.22); q = s.code[s.who[k]]; stamp(f, q, 1786 + q.shape[1] / 2, float(y)); w and k == s.ord[0] and dot(f, 1740, y, RB * 1.22 + 5, YELLOW, 1.0, RB * 1.22 + 1)


PAIRS = [(318, .5), (322, 4.0), (324, 8.0), (326, 12.0), (328, 16.0), (330, 19.5)]
if __name__ == "__main__": search() if sys.argv[1] == "search" else main(SPEC, sim, Scene, PAIRS, __file__, 506.0)
