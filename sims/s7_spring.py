"""s2d07 №29 «Последняя капля»: на трёх пружинах растёт башня — бургер, наковальня, пианино, слон, дом, статуя Свободы. Всё держится, пока не сядет божья коровка. Откуда: 2D Physics _Pd3UC6_Kd4, «The springs held a 100,000 kg tank… then a ladybug landed», 3:31–3:50.
Своё: башня из шести вещей с настоящим весом в фунтах, цвет пружины — сколько ей осталось, таблица весов едет вместе с башней. Физика: rigid.py (настоящие удары, трение, качка), пружина сжимается на каждые ×10 веса одинаково.
python3 s7_spring.py sim | sheet [сек…] | ref <кадры> | render"""
import math, sys
import cv2
import numpy as np
from numba import njit
import rigid
import s7_heavy as A7
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, HERE, OUT, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, burst, line, dot, disc, io, cl, stamp, box

SPEC = dict(tag="s7_spring", ref="2D Physics _Pd3UC6_Kd4, пружины держат танк, потом садится божья коровка, 3:31–3:50")
X0, FY, FREE, SHUT, TH, HALF = 1066.0, 1050.0, 300.0, 105.0, 24.0, 268.0; G = 3000.0; END = 22.0; SUB = 16; LEGS = np.array([-206.0, 0.0, 206.0])          # середина башни, пол, пружина свободная и сжатая, плита
#        вид         вес, фунтов  масса в расчёте  миг удара  сдвиг  ширина подписи
THINGS = [("burger", 1, .25, .42, 0.0, "BURGER"), ("anvil", 100, 1.0, 2.2, -6.0, "ANVIL"), ("piano", 1000, 1.5, 4.5, 5.0, "PIANO"), ("elephant", 12000, 2.4, 7.1, 38.0, "ELEPHANT"), ("house", 100000, 3.6, 10.1, 9.0, "HOUSE"), ("liberty", 450000, 5.0, 13.4, -3.0, "STATUE OF LIBERTY")]
SEED = 89; TOTAL = sum(q[1] for q in THINGS); PL = 1.0; LAND, FAIL = 18.15, 18.80
XK = np.r_[0.0, (FREE - SHUT) * np.log10(1 + np.cumsum([q[1] for q in THINGS])) / math.log10(1 + TOTAL)]; FK = G * (PL + np.r_[0.0, np.cumsum([q[2] for q in THINGS])])


@njit(cache=True)
def run(P, A, V, W_, im, iI, L, nv, on, t0, G, n, sub, XK, FK, legs, x0, y0, th, fail, squash, out, hits):
    """b=0 пол, 1 плита, 2… вещи. → положения по кадрам, удары (кадр, кто, о что, скорость, x, y)."""
    h = 1 / 60 / sub; N = len(P); old = np.zeros((400, 8)); no = 0; F = np.zeros((N, 2)); T = np.zeros(N); nh = 0; seen = np.zeros((N, N)); lo = XK[-1]; flat = -1.0; Lb = L[2].copy(); comp = np.zeros((n, 3))
    for f in range(n):
        for s in range(sub):
            t = (f + s / sub) / 60; F[:] = 0; T[:] = 0
            for b in range(2, N):
                if on[b] == 0 and t >= t0[b]: on[b] = 1
            M = 1.0
            for b in range(2, N):
                if on[b] and seen[b, 1] + seen[b, 0] + seen[b, 2] + seen[b, 3] + seen[b, 4] + seen[b, 5] + seen[b, 6] > 0: M += 1 / im[b]
            c_, s_ = math.cos(A[1]), math.sin(A[1])
            for j in range(3):
                if t > fail[j]: continue
                rx, ry = legs[j] * c_ - th / 2 * s_, legs[j] * s_ + th / 2 * c_; y = P[1, 1] + ry; q = y - y0; vy = V[1, 1] + W_[1] * rx; k = 0.0
                if q <= 0: k = FK[0] + q * (FK[1] - FK[0]) / XK[1] * .5
                elif q >= lo: k = FK[-1] + (q - lo) * 9000.0
                else:
                    for i in range(len(XK) - 1):
                        if XK[i] <= q <= XK[i + 1]: k = FK[i] + (FK[i + 1] - FK[i]) * (q - XK[i]) / (XK[i + 1] - XK[i]); break
                Fy = -max(0.0, k / 3) - 2 * .17 * 6.0 * M / 3 * vy; Fx = -(60.0 * M * (P[1, 0] - x0) + 9.0 * M * V[1, 0]) / 3; F[1, 0] += Fx; F[1, 1] += Fy; T[1] += rx * Fy - ry * Fx
            if t <= fail[2]: K = 9200.0 * G / 3000 * M * 330; T[1] += -K * A[1] - 2 * .22 * math.sqrt(K * M * 60000) * W_[1]
            if flat >= 0 and flat < 1:                                                    # бургер расплющивает
                flat = min(1.0, flat + h / .075); u = flat * flat * (3 - 2 * flat); L[2, :, 0] = Lb[:, 0] * (1 + squash[0] * u); L[2, :, 1] = Lb[:, 1] * (1 - squash[1] * u)
            no = rigid.step(P, A, V, W_, im, iI, L, nv, on, F, T, G, h, .62, .06, old, no)
            for k in range(no):
                i, j = int(old[k, 0]), int(old[k, 1])
                if -old[k, 5] > 70 and t - seen[j, i] > .12 and nh < len(hits): hits[nh, 0] = t; hits[nh, 1] = j; hits[nh, 2] = i; hits[nh, 3] = -old[k, 5]; hits[nh, 4] = old[k, 6]; hits[nh, 5] = old[k, 7]; nh += 1
                seen[j, i] = t
                if i == 2 and j == 3 and flat < 0: flat = 0.0
        for b in range(N): out[f, b, 0] = P[b, 0]; out[f, b, 1] = P[b, 1]; out[f, b, 2] = A[b]; out[f, b, 3] = on[b]
        c_, s_ = math.cos(A[1]), math.sin(A[1])
        for j in range(3): comp[f, j] = P[1, 1] + legs[j] * s_ + th / 2 * c_
    return nh, comp


def world(seed=0, end=END):
    """seed — чуть другие сдвиги вещей (до 4 px) и мгновения, когда лопаются пружины: башня стоит так же, а падает по-своему."""
    g = np.random.default_rng(int(seed)); J = g.uniform(-4, 4, 6) if seed else np.zeros(6); fail = np.array([FAIL + g.uniform(.45, .80), FAIL + g.uniform(.04, .16), FAIL]) if seed else np.array([FAIL + .62, FAIL + .10, FAIL]); n = int(end * FPS); B_ = [rigid.hull([(-900, -200), (900, -200), (900, 0), (-900, 0)], 0.0), rigid.hull([(-HALF, 0), (HALF, 0), (HALF, TH), (-HALF, TH)], PL)] + [rigid.hull(A7.HULL[q[0]], q[2]) for q in THINGS]; N = len(B_); L = np.array([b[0] for b in B_]); nv = np.array([b[1] for b in B_]); im = np.array([b[2] for b in B_]); iI = np.array([b[3] for b in B_]); com = np.array([b[4] for b in B_])
    P = np.zeros((N, 2)); P[0] = (1330, FY + 100); P[1] = (X0, FY - FREE - TH / 2); t0 = np.zeros(N); on = np.zeros(N, np.int64); on[:2] = 1; V = np.zeros((N, 2)); top = FY - FREE - TH; Hs = [70, 79.5, 132, 178, 170, 275]; sq = 14 / 70
    for k, (kind, w, m, t, dx, _) in enumerate(THINGS):
        rest = FY - FREE + XK[k] - TH - (sum(Hs[1:k]) + 70 * sq if k else 0); start = -14.0 if k else 330.0; fall = math.sqrt(2 * (rest - start) / G); t0[k + 2] = max(0.0, t - fall); y = start
        if t < fall: v = (rest - start - G * t * t / 2) / t; V[k + 2, 1] = v
        P[k + 2] = (X0 + dx + J[k] + com[k + 2, 0], y - com[k + 2, 1])
    out = np.zeros((n, N, 4)); hits = np.zeros((600, 6)); nh, comp = run(P, np.zeros(N), V, np.zeros(N), im, iI, L, nv, on, t0, G, n, SUB, XK, FK, LEGS, X0, FY - FREE, TH, fail, np.array([.46, 1 - sq]), out, hits); return out, hits[:nh], comp, com, fail


def pick(a=1, b=40):
    """Перебрать падения: всё в кадре, слон на ногах, статуя видна."""
    for q in range(int(a), int(b)):
        o, h, *_ = world(q); e = o[-1, 2:]; r = (np.degrees(e[:, 2]) + 180) % 360 - 180; st = np.abs(np.degrees(o[int((FAIL - .1) * FPS), 1:, 2])).max(); far = e[1:, 0].max(); ok = 40 * (st > 2) + max(0, far - 1760) * .2 + max(0, 830 - e[1:, 0].min()) * .2 + abs(r[3]) * .30 + .06 * abs(r[5]) + .04 * abs(r[4]); print(f"{ok:6.1f} №{q}: дальше всех {far:.0f}, слон {r[3]:.0f}°, дом {r[4]:.0f}°, статуя {r[5]:.0f}° x {e[5, 0]:.0f}, качка {st:.1f}°, пианино {r[2]:.0f}°", flush=True)


def sim(seed=SEED):
    out, hits, comp, com, fail = world(seed); n = len(out)
    print("удары:", [(round(h_[0], 2), int(h_[1]), int(h_[2]), round(h_[3])) for h_ in hits if h_[3] > 160][:40]); a = np.degrees(out[:, 1:, 2])
    for t in (1.5, 4, 7, 10, 13, 15, 17, 18.5, 19, 19.5, 20, 21, 21.9):
        i = min(n - 1, int(t * FPS)); print(t, "сжатие", np.round(comp[i] - (FY - FREE)).astype(int).tolist(), "наклон", np.round(a[i], 1).tolist())
    land = [min([h_[0] for h_ in hits if h_[1] == k + 2] + [99.0]) for k in range(6)]; cnt = np.zeros(n); W0 = 0
    for k, q in enumerate(THINGS): u = np.clip((np.arange(n) / FPS - land[k]) / (.10 + .10 * k), 0, 1); cnt = cnt + q[1] * (1 - (1 - u) ** 2)
    r = Rec(); [r.shot(cnt=int(round(c))) for c in cnt]; r.save(29, X=out[:, 1:], comp=comp, hits=hits, com=com[1:], land=np.array(land), fail=fail)


def tint(u):
    """Цвет пружины: сколько ей осталось — зелёная, жёлтая, красная."""
    c = np.array([(66, 214, 142), (178, 222, 74), (255, 206, 52), (255, 132, 40), (255, 48, 52)], float); return np.array([np.interp(u, (0, .32, .55, .80, 1.0), c[:, k]) for k in range(3)])


def coil(f, a, b, u, a_=1.0, turns=7, R_=50.0, w=15.0, w1=None):
    """Плоская пружина от точки a (низ) до b (верх): сначала дальние половины витков, потом ближние."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.hypot(*(b - a)); e = (b - a) / max(L, 1e-6); q = np.array([-e[1], e[0]]); c = tint(u) if w1 is None else np.array(w1, float); pt = lambda h, s_: a + e * h + q * s_; pitch = (L - w) / turns; d = []
    def seg(h0, h1, s0, s1, back):
        t = np.linspace(0, 1, 15); s_ = s0 + (s1 - s0) * (.5 - .5 * np.cos(np.pi * t)); h = h0 + (h1 - h0) * t + (1 if back else -1) * min(5.0, .12 * pitch) * np.sin(np.pi * t); return a + e * h[:, None] + q * s_[:, None]
    for j in range(turns): d.append((seg(w / 2 + (j + .5) * pitch, w / 2 + (j + 1) * pitch, R_, -R_, 1), 1))
    for j in range(turns): d.append((seg(w / 2 + j * pitch, w / 2 + (j + .5) * pitch, -R_, R_, 0), 0))
    for P, k in d:
        if k: line(f, P, w, c * .36, a_)
    for P, k in d:
        if not k: line(f, P, w + 6, (10, 10, 15), a_); line(f, P, w, c * .80, a_); line(f, P - np.array([0, w * .20]), w * .42, np.minimum(255, c * 1.12 + 10), a_); line(f, (P - np.array([0, w * .30]))[3:8], w * .14, (255, 255, 255), a_ * .75)


def slab():
    """Стальная плита с заклёпками и пределом."""
    s = A7.Ink(int(2 * HALF), int(TH)); s.shape(A7.rbox_(-HALF, 0, HALF, TH, 5), (120, 130, 156), 3.0, inside=lambda d: (s.poly(A7.box_(-HALF, TH - 6, HALF, TH), (196, 206, 230), d), s.poly(A7.box_(-HALF, 0, HALF, 6), (74, 82, 104), d), [s.oval(x, TH / 2 - 1, 3.6, 3.6, (70, 78, 98), d=d) for x in list(range(-250, -120, 34)) + list(range(130, 251, 34))])); s.shape(A7.rbox_(-104, 2.4, 104, TH - 2.4, 4), (26, 26, 34), 1.6); s.text(f"LIMIT {TOTAL:,} LB", 0, TH / 2 + .5, 15, (255, 214, 60)); return s.out()


BUG = np.array([(14.5, 1980, 330), (15.0, 1800, 240), (15.5, 1640, 330), (15.95, 1480, 230), (16.4, 1300, 130), (16.8, 1200, 250), (17.2, 1240, 130), (17.6, 1136, 70), (17.9, 1066, 34)], float)


def flown(fail, n):
    """Отлетевшие пружины — настоящие тела: прыгают по полу и ложатся. → путь каждой, удары о пол (секунда, скорость, x)."""
    O, T = [], []
    for j, (vx, vy, w_) in enumerate(((36, -820, .9), (260, -1150, 7.0), (760, -980, 9.0))):
        B_ = [rigid.hull([(-3000, -200), (3000, -200), (3000, 0), (-3000, 0)], 0.0), rigid.hull(A7.box_(-57, 0, 57, 190), 1.0)]; L = np.array([b[0] for b in B_]); P = np.array([(1330.0, FY + 100), (X0 + LEGS[j], FY - 100.0)]); A_, V, w = np.zeros(2), np.array([(0.0, 0.0), (vx, vy)]), np.array([0.0, w_]); old = np.zeros((40, 8)); no = 0; Q = []; last = -1.0
        for f in range(n - int(fail[j] * FPS) + 1):
            Q.append((*P[1], A_[1]))
            for _ in range(8):
                no = rigid.step(P, A_, V, w, np.array([b[2] for b in B_]), np.array([b[3] for b in B_]), L, np.array([b[1] for b in B_]), np.ones(2, np.int64), np.zeros((2, 2)), np.zeros(2), 2600.0, 1 / 480, .5, .42, old, no); hit = max([-old[k, 5] for k in range(no)] + [0]); t = float(fail[j]) + f / FPS
                if hit > 160 and t - last > .10 and f > 6: T.append((t, float(hit), float(P[1, 0]))); last = t
        O.append((float(fail[j]), np.array(Q)))
    return O, sorted(T)


def hops(): z = np.load(OUT / "s29.npz"); return [(t, min(.62, .16 + v / 2600), float(np.clip((x - 1330) / 600, -.8, .8))) for t, v, x in flown(z["fail"], len(z["cnt"]))[1]]


class Scene(Fast):
    NO = 29; ROWS = [[("3 SPRINGS HOLD", WHITE)], [(f"{TOTAL:,} POUNDS.", YELLOW)], [("WHAT WILL", WHITE)], [("BREAK THEM?", RED)]]; LABEL = "POUNDS"; SIZE = 72; EVERY = 2

    def setup(s):
        s.pic = {k: v() for k, v in A7.ITEMS.items()}; s.slab = slab(); b = s.pic["burger"]; h, w = b.shape[:2]; s.flat = [cv2.resize(b, (int(w * (1 + .46 * u)), max(8, int(h * (1 - .80 * u)))), interpolation=cv2.INTER_AREA) for u in np.linspace(0, 1, 9)]; s.land = s.z["land"]; s.last(19.4, "A LADYBUG!")
        s.half = dict(burger=36, anvil=42, piano=69, elephant=96, house=87, liberty=141); s.fail = s.z["fail"]
        s.loose = flown(s.fail, s.n)[0]

    def bug(s, t, i):
        """Где божья коровка: влетела, петляет, села на факел, взлетела, висит."""
        X = s.z["X"]; k = 6; x, y, a, _ = X[i, k]; c = s.z["com"][k]; ox, oy = -37 - c[0], -(281 - c[1]); tip = np.array([x + ox * math.cos(a) - oy * math.sin(a), y + ox * math.sin(a) + oy * math.cos(a)])
        if t < LAND: T = np.r_[BUG[:, 0], LAND]; Q = np.vstack([BUG[:, 1:], tip]); j = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2)); u = (t - T[j]) / (T[j + 1] - T[j]); g = lambda q: Q[min(len(Q) - 1, max(0, q))]; p0, p1, p2, p3 = g(j - 1), g(j), g(j + 1), g(j + 2); p = .5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3); return p + np.array([0.0, 5 * math.sin(t * 13) * min(1.0, (LAND - t) * 4)]), True
        if t < FAIL + .16: return tip, False
        i0 = int((FAIL + .16) * FPS); b, _ = s.bug(FAIL + .15, i0); v = t - FAIL - .16; q = io(min(1, v / .7)); return b + ((150 - 0) * 0 + 60 * q, 95 * q + 9 * math.sin(v * 5.2) + 4 * math.sin(v * 13)), True

    def draw(s, f, i, t):
        X = s.z["X"][i]; comp = s.z["comp"][i]; land = s.land; f[int(FY):, 760:] = (22, 24, 33); box(f, 1340, FY + 2, 580, 2.2, 1, (96, 104, 128)); a = X[0, 2]; fell = t > FAIL
        # пружины
        for j in range(3):
            t0, P = s.loose[j]; x = X0 + LEGS[j]
            box(f, x, FY - 5, 66, 7, 4, (92, 100, 124), (46, 52, 70), 1, 2, (10, 10, 15))
            if t < t0: px, py = X[0, 0] + LEGS[j] * math.cos(a) - TH / 2 * math.sin(a), X[0, 1] + LEGS[j] * math.sin(a) + TH / 2 * math.cos(a); u = float(np.clip((py - FY + FREE) / (FREE - SHUT), 0, 1)); hot = max(0.0, u - .97) / .03; coil(f, (x + .7 * hot * math.sin(t * 91 + j), FY - 12), (px, py), u)
            else:
                q = P[min(len(P) - 1, i - int(t0 * FPS))]; v = t - t0; h = 56 + 39 * (1 - math.exp(-v * 16)) * (1 + .22 * math.exp(-v * 2.2) * math.cos(v * 34)); e = np.array([math.sin(q[2]), -math.cos(q[2])]) * h; coil(f, q[:2] - e, q[:2] + e, max(.0, 1 - v * 1.6), 1.0, 7, 50, 15)
        stamp(f, s.slab, float(X[0, 0]), float(X[0, 1]), .5, 1.0, float(a))
        # вещи
        for k, (kind, w, m, tl, dx, name) in enumerate(THINGS):
            x, y, r, on = X[k + 1]
            if not on: continue
            c = s.z["com"][k + 1]; im = s.pic[kind]; d = np.array([-c[0], c[1] - (im.shape[0] / 4 - 8)])
            if kind == "burger": u = float(np.clip((t - land[1]) / .075, 0, 1)); u = u * u * (3 - 2 * u); im = s.flat[int(round(u * 8))]; d = np.array([-c[0] * (1 + .46 * u), (c[1] - 36) * (1 - .80 * u)])
            if kind == "elephant" and (any(0 < t - v < .55 for v in land[4:]) or t > FAIL + .05): im = s.pic["shock"]
            stamp(f, im, float(x + d[0] * math.cos(r) - d[1] * math.sin(r)), float(y + d[0] * math.sin(r) + d[1] * math.cos(r)), .5, 1.0, float(r))
        # таблица весов
        fade = 1 - io((t - FAIL) / .25)
        for k, (kind, w, m, tl, dx, name) in enumerate(THINGS):
            v = t - land[k]
            if v <= 0 or fade <= .01: continue
            x, y, r, _ = X[k + 1]; q = io(v / .18) * fade; xr = x + dict(burger=70, anvil=78, piano=116, elephant=140, house=150, liberty=58)[kind]; y = y - (34 if kind == "liberty" else 0); [dot(f, g, y, 1.7, (120, 128, 152), q * .8) for g in np.arange(max(xr, 1180), 1398, 11)]; e = 1 + .22 * math.exp(-v * 9); say(f, name, 1412, y - 1, 34, WHITE, q, "lm", 1, 2); say(f, f"{w:,} LB", 1412 + s.wide(name) + 14, y - 1, int(38 * e), YELLOW, q, "lm", 2)
        # удары: пыль, крошки бургера
        for k, v0 in enumerate(land):
            v = t - v0
            if 0 <= v < .6 and k: x, y = X[k + 1, 0], X[k + 1, 1] + s.half[THINGS[k][0]]; w = (0, 84, 112, 90, 140, 56)[k]; [burst(f, x + e * w, y - 3, v, k * 2 + (e > 0), 7, 260 + 40 * k, (168, 176, 196), .5, 3.2, 700, *((-.5, .25) if e > 0 else (math.pi - .25, math.pi + .5))) for e in (-1, 1)]
        v = t - land[1]
        if 0 <= v < .8: [burst(f, X[1, 0] + e * 60, X[1, 1], v, 30 + j, 7, 420, c, .8, r_, 1500, *((-.9, .15) if e > 0 else (math.pi - .15, math.pi + .9))) for e in (-1, 1) for j, (c, r_) in enumerate((((116, 202, 62), 5.0), ((226, 52, 40), 4.4), ((255, 200, 44), 4.0)))]
        # божья коровка
        if t > BUG[0, 0]:
            p, fly = s.bug(t, i); im = s.pic["bug" if not fly else ("fly", "fly2")[i // 2 % 2]]; stamp(f, im, float(p[0]), float(p[1] - (37 - 28)), .5, 1.0, 0.0)
            if LAND + .08 < t < FAIL + .3: q = io((t - LAND - .08) / .15) * (1 - io((t - FAIL) / .3)); say(f, "0.00005 LB", p[0] - 40, p[1] + 2, 34, YELLOW, q, "rm", 2); say(f, "LADYBUG", p[0] - 40, p[1] - 33, 26, WHITE, q, "rm", 1, 2)

    def wide(s, name):
        from s7_kit import _say
        return _say(name, 34, WHITE, 1, 2).shape[1]


if __name__ == "__main__" and sys.argv[1:2] == ["pick"]: pick(*sys.argv[2:])
elif __name__ == "__main__": main(SPEC, sim, Scene, [(12, 12.5), (12, 18.4)], __file__)
