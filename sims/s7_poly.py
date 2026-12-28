"""s2d07 №2 «От треугольника до десятиугольника»: восемь комнат одна в другой, шар бьёт стены, и стены осыпаются песком. Слова пользователя 28.12.2026: «давай сделаем всесто галактики и луну гектагоном и линиями»; «сделай что шарики рассыпались как песок».
Своё: комнаты крутятся навстречу; стена трескается, потом осыпается от места удара к краям ровно теми шариками, из которых сложена; песок течёт с настоящим трением, ложится горкой, а его вес проламывает нижние стены. От Satisfying 2D Sims взята только тема «многоугольники одна в другой».
python3 s7_poly.py sim [зерно] | sheet [сек…] | check | render"""
import math, sys
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, hue_rgb, shape, dot, line, rings, circle, shine, splat

SPEC = dict(tag="s7_poly", idea="слова пользователя 28.12.2026: многоугольники вместо Луны, стены осыпаются как песок; тема Satisfying 2D Sims y2i8eqqraQg, кадры не повторяем")
CX, CY, RI = 1317.0, 537.0, 490.0; r_ = 2.75; RW = 17.0; SUB = 8
SIDES = np.arange(3, 11); WID = np.array([11, 11, 11, 22, 22, 22, 22, 22.0]); K = len(SIDES)
RO = np.zeros(K); RO[-1] = 484.0
for _k in range(K - 1, 0, -1): RO[_k - 1] = RO[_k] * math.cos(math.pi / SIDES[_k]) - WID[_k] - 3
OM = np.array([.55, -.42, .34, -.30, .26, -.22, .19, -.16]); PH = np.array([.3, .1, .9, .5, .2, .8, .4, .15])
ID = np.array([(k, j) for k in range(K) for j in range(SIDES[k])]); FIRST = np.r_[0, np.cumsum(SIDES)[:-1]]; COL = hue_rgb(np.array([.93, .02, .09, .15, .33, .50, .62, .77])).astype(float)
KP, GO, G = 9e-4, 650.0, 900.0; HANG = (.0, .16, .50); NEED = np.array([3, 3, 2, 2, 2, 1, 1, 1.0])


def ends(k, j, t):
    """Середина стены: два конца (средняя линия полосы)."""
    n = SIDES[k]; a = PH[k] + OM[k] * t; R = RO[k] - WID[k] / 2 / math.cos(math.pi / n); return (CX + R * math.cos(a + 2 * math.pi * j / n), CY + R * math.sin(a + 2 * math.pi * j / n), CX + R * math.cos(a + 2 * math.pi * (j + 1) / n), CY + R * math.sin(a + 2 * math.pi * (j + 1) / n))


def bricks(k, j):
    """Шарики, из которых сложена стена, в осях её комнаты: дальность от центра, угол, место вдоль стены, ряд."""
    n = SIDES[k]; c = math.cos(math.pi / n); A1 = RO[k] * c; L = 2 * A1 * math.tan(math.pi / n); rows = int(WID[k] // (2 * r_)); m = int((L - 2) // (2 * r_)); s = (np.arange(m) - (m - 1) / 2) * 2 * r_; o = []
    for q in range(rows):
        d = A1 - r_ - 2 * r_ * q; lim = d * math.tan(math.pi / n) - r_ * .5; u = s[np.abs(s) <= lim]; o.append(np.c_[np.hypot(d, u), np.arctan2(u, d) + 2 * math.pi * (j + .5) / n, u, np.full(len(u), q)])
    return np.vstack(o)


@njit(cache=True, fastmath=True)
def pairs(P, a, n, cell):
    """Пары песчинок рядом (белый шар считается отдельно)."""
    x0, y0 = CX - RI - 8, CY - RI - 8; m = int((2 * RI + 16) / cell) + 2; head = np.full(m * m, -1, np.int32); nxt = np.full(n, -1, np.int32); g = np.zeros(n, np.int32); I = np.empty(n * 8 + 64, np.int32); J = np.empty(n * 8 + 64, np.int32); M = 0
    for i in range(a, n): g[i] = min(m - 1, max(0, int((P[i, 0] - x0) / cell))) + m * min(m - 1, max(0, int((P[i, 1] - y0) / cell))); nxt[i] = head[g[i]]; head[g[i]] = i
    for i in range(a, n):
        cx, cy = g[i] % m, g[i] // m
        for yy in range(max(0, cy - 1), min(m, cy + 2)):
            for xx in range(max(0, cx - 1), min(m, cx + 2)):
                j = head[xx + m * yy]
                while j >= 0:
                    if j > i:
                        dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]
                        if dx * dx + dy * dy < cell * cell and M < len(I): I[M] = i; J[M] = j; M += 1
                    j = nxt[j]
    return I[:M], J[:M]


@njit(cache=True, fastmath=True)
def step(P, V, n, rel, loc, own, S, HW, live, hurt, need, hit, h, t, vw, kp, mu, tired):
    """Подшаг. Песчинки: сухое трение, никакого отскока, поэтому они текут и ложатся горкой. Шар 0 — тяжёлый белый: упругий, держит скорость vw, а в самом конце (tired) падает на песок. hit — его удары (t, x, y, сила, стена)."""
    nh = 0; Q = P[:n].copy(); r = r_; W_ = np.ones(n)
    for i in range(1, n):
        if rel[i] > t: k = own[i]; a = loc[i, 1] + PH[k] + OM[k] * (t + h); W_[i] = 0.0; P[i, 0] = CX + loc[i, 0] * math.cos(a); P[i, 1] = CY + loc[i, 0] * math.sin(a)
        else: V[i, 1] += G * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
    if tired: V[0, 1] += G * 1.3 * h
    P[0, 0] += V[0, 0] * h; P[0, 1] += V[0, 1] * h
    for s in range(len(S)):                                                     # белый шар и стены
        if not live[s]: continue
        ax, ay, bx, by = S[s]; dx, dy = bx - ax, by - ay; u = ((P[0, 0] - ax) * dx + (P[0, 1] - ay) * dy) / (dx * dx + dy * dy); u = 0.0 if u < 0 else 1.0 if u > 1 else u; ex, ey = P[0, 0] - ax - dx * u, P[0, 1] - ay - dy * u; d = math.hypot(ex, ey) + 1e-9; m = RW + HW[s]
        if d < m:
            ex /= d; ey /= d; vn = V[0, 0] * ex + V[0, 1] * ey
            if vn < 0:
                V[0, 0] -= 2 * vn * ex; V[0, 1] -= 2 * vn * ey
                if vn < -60 and nh < len(hit): hurt[s] += 1; hit[nh] = np.array([t, P[0, 0] - ex * RW, P[0, 1] - ey * RW, -vn, float(s)]); nh += 1
            P[0, 0] += ex * (m - d); P[0, 1] += ey * (m - d)
    ex, ey = P[0, 0] - CX, P[0, 1] - CY; d = math.hypot(ex, ey) + 1e-9
    if d > RI - RW:
        ex /= d; ey /= d; vn = V[0, 0] * ex + V[0, 1] * ey
        if vn > 0:
            e = 1.45 if tired else 2.0; V[0, 0] -= e * vn * ex; V[0, 1] -= e * vn * ey
            if vn > 60 and nh < len(hit): hit[nh] = np.array([t, P[0, 0], P[0, 1], vn, -1.0]); nh += 1
        P[0, 0] -= ex * (d - RI + RW); P[0, 1] -= ey * (d - RI + RW)
    I, J = pairs(P, 1, n, 2 * r + 1.0); X0, Y0 = P[0, 0], P[0, 1]; soft = 0
    for q in range(3):
        for m in range(len(I)):
            i, j = I[m], J[m]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d2 = dx * dx + dy * dy
            if d2 >= 4 * r * r: continue
            w = W_[i] + W_[j]
            if w == 0: continue
            d = math.sqrt(d2) + 1e-6; c = min(2 * r - d, 1.2); dx /= d; dy /= d; a = c / w; P[i, 0] -= dx * a * W_[i]; P[i, 1] -= dy * a * W_[i]; P[j, 0] += dx * a * W_[j]; P[j, 1] += dy * a * W_[j]
            sx, sy = (P[j, 0] - Q[j, 0]) - (P[i, 0] - Q[i, 0]), (P[j, 1] - Q[j, 1]) - (P[i, 1] - Q[i, 1]); b = -sx * dy + sy * dx; b = b if abs(b) < mu * c else math.copysign(mu * c, b); a = b / w      # трение: сколько проскользнуло поперёк удара, столько и держит, но не больше mu от нажима
            P[i, 0] += -dy * a * W_[i]; P[i, 1] += dx * a * W_[i]; P[j, 0] -= -dy * a * W_[j]; P[j, 1] -= dx * a * W_[j]
        for i in range(1, n):
            if W_[i] == 0: continue
            dx, dy = P[i, 0] - X0, P[i, 1] - Y0; d2 = dx * dx + dy * dy
            if d2 < (RW + r) ** 2:                                              # белый шар раздвигает песок
                d = math.sqrt(d2) + 1e-6; c = RW + r - d
                if tired: a = .0030; X0 -= dx / d * c * a; Y0 -= dy / d * c * a; soft += 1
                P[i, 0] += dx / d * c; P[i, 1] += dy / d * c
            dx, dy = P[i, 0] - CX, P[i, 1] - CY; ro = math.hypot(dx, dy) + 1e-9
            if ro > RI - r:                                                     # круг
                c = ro - RI + r; ex, ey = dx / ro, dy / ro; P[i, 0] -= ex * c; P[i, 1] -= ey * c; b = -(P[i, 0] - Q[i, 0]) * ey + (P[i, 1] - Q[i, 1]) * ex; b = b if abs(b) < mu * c else math.copysign(mu * c, b); P[i, 0] += ey * b; P[i, 1] -= ex * b
            for k in range(K):                                                  # стена, в толще которой оказалась песчинка: таких комнат не больше двух
                A1 = RO[k] * math.cos(math.pi / SIDES[k])
                if ro > RO[k] + r or ro < A1 - WID[k] - r: continue
                g = 2 * math.pi / SIDES[k]; a = (math.atan2(dy, dx) - PH[k] - OM[k] * t) % (2 * math.pi); j = min(SIDES[k] - 1, int(a / g)); w = FIRST[k] + j; f = PH[k] + OM[k] * t + (j + .5) * g; c_, s_ = math.cos(f), math.sin(f); s = dx * c_ + dy * s_; u = -dx * s_ + dy * c_; e = s * math.tan(g / 2) - abs(u); o = 1 if u > 0 else -1; nb = FIRST[k] + (j + o) % SIDES[k]
                if live[w]:
                    p0, p1 = s - (A1 - WID[k] - r), A1 + r - s
                    if p0 <= 0 or p1 <= 0: continue
                    if not live[nb] and e + r < min(p0, p1): ex, ey, c = -s_ * o, c_ * o, e + r
                    elif p0 < p1: ex, ey, c = -c_, -s_, p0
                    else: ex, ey, c = c_, s_, p1
                    c = min(c, 2.0); hurt[w] += kp * c
                elif live[nb] and e < r and A1 - WID[k] < s < A1: ex, ey, c = s_ * o, -c_ * o, min(r - e, 2.0)
                else: continue
                P[i, 0] += ex * c; P[i, 1] += ey * c; sx, sy = P[i, 0] - Q[i, 0] + OM[k] * dy * h, P[i, 1] - Q[i, 1] - OM[k] * dx * h; b = -sx * ey + sy * ex; b = b if abs(b) < mu * c else math.copysign(mu * c, b); P[i, 0] += ey * b; P[i, 1] -= ex * b
    for i in range(1, n):
        V[i, 0] = (P[i, 0] - Q[i, 0]) / h * .9996; V[i, 1] = (P[i, 1] - Q[i, 1]) / h * .9996; s = math.hypot(V[i, 0], V[i, 1])
        if s > 1100: V[i, 0] *= 1100 / s; V[i, 1] *= 1100 / s
    if tired: V[0, 0] += (X0 - P[0, 0]) / h; V[0, 1] += (Y0 - P[0, 1]) / h; k = .925 if soft > 6 else 1.0; V[0, 0] *= k; V[0, 1] *= k; P[0, 0] = X0; P[0, 1] = Y0
    else: s = math.hypot(V[0, 0], V[0, 1]) + 1e-9; k = 1 + (vw / s - 1) * .2; V[0, 0] *= k; V[0, 1] *= k
    return nh


def run(seed=1, end=22.0, tail=2.4, kp=None, go=None, keep=True, hang=HANG, quit=None):
    kp = KP if kp is None else kp; go = GO if go is None else go; q = np.random.default_rng(int(seed)); BR = [bricks(k, j) for k, j in ID]; N = 1 + sum(map(len, BR)); P = np.full((N, 2), -500.0); V = np.zeros((N, 2)); R = np.full(N, r_); R[0] = RW; on = np.zeros(N, bool); on[0] = True; a = q.uniform(0, 6.283); P[0] = CX, CY; V[0] = 300 * math.cos(a), 300 * math.sin(a); n = 1; live = np.ones(len(ID), bool); hurt = np.zeros(len(ID)); need = NEED[ID[:, 0]]; HW = WID[ID[:, 0]] / 2; hit = np.zeros((64, 5)); h = 1 / (FPS * SUB); rec = Rec(); HIT = []; BRK = []; own = np.zeros(N, np.int64); loc = np.zeros((N, 2)); rel = np.zeros(N); cr = []; done = None; last = {}; flow = []
    for f in range(int(end * FPS)):
        if keep: rec.shot(P, R, on, cnt=max(1, int((rel[1:n] <= f / FPS).sum())))
        cr.append(np.minimum(hurt / need, 1.0) * live + 2.0 * ~live); v = np.hypot(V[1:n, 0], V[1:n, 1]) * (rel[1:n] <= f / FPS); flow.append((float((v > 60).sum()), float(np.minimum(v, 900).sum()), float((P[1:n, 0] * v).sum() / max(1e-9, v.sum())) if v.sum() > 0 else CX))
        for s in np.flatnonzero(live): k, j = ID[s]; m = SIDES[k]; hurt[s] += need[s] / FPS * hang[int(not live[FIRST[k] + (j + 1) % m]) + int(not live[FIRST[k] + (j - 1) % m])]      # стена без соседей сама не держится: трескается и осыпается следом
        if quit and f == int(quit[0] * FPS) and (~live).sum() < quit[1]: break
        for s_ in range(SUB):
            t = (f + s_ / SUB) / FPS; S = np.array([ends(k, j, t) for k, j in ID]); vw = 330 + 60 * min(t, 14) + go * max(0.0, 1 - live.sum() / len(live)) ** 2; nh = step(P, V, n, rel, loc, own, S, HW, live, hurt, need, hit, h, t, vw, kp, .60, done is not None)
            for x in hit[:nh]: HIT.append(tuple(x)); x[4] >= 0 and last.__setitem__(int(x[4]), x[1:3].copy())
            for s in np.flatnonzero(live & (hurt >= need)):
                k, j = ID[s]; b = BR[s]; m = len(b); live[s] = False; g = PH[k] + OM[k] * t; f_ = g + 2 * math.pi * (j + .5) / SIDES[k]; own[n:n + m] = k; loc[n:n + m] = b[:, :2]; a = b[:, 1] + g; P[n:n + m] = np.c_[CX + b[:, 0] * np.cos(a), CY + b[:, 0] * np.sin(a)]
                u0 = float(np.dot(last[s] - (CX, CY), (-math.sin(f_), math.cos(f_)))) if s in last else float(q.uniform(-.3, .3) * np.ptp(b[:, 2])); rel[n:n + m] = t + np.abs(b[:, 2] - u0) / 620 + .018 * (b[:, 3].max() - b[:, 3]) + q.uniform(0, .07, m); V[n:n + m] = np.c_[-OM[k] * (P[n:n + m, 1] - CY), OM[k] * (P[n:n + m, 0] - CX)] + q.normal(0, 26, (m, 2)); on[n:n + m] = True; n += m; BRK.append((t, *P[n - m:n].mean(0), k, j, m))
        if done is None and not live.any(): done = f / FPS
        if done is not None and f / FPS > done + tail: break
    return rec, np.array(HIT), np.array(BRK), own, np.array(cr), done, n - 1, np.array(flow)


def sim(seed=3):
    rec, HIT, BRK, own, cr, done, n, flow = run(seed); rec.save(31, hit=HIT, brk=BRK, own=own, crk=cr, done=done or -1, flow=flow); print("шариков", n, "последняя стена", done, "первая", round(BRK[0][0], 2), "комнаты начали рушиться", [round(float(BRK[BRK[:, 3] == k][:, 0].min()), 1) for k in range(K) if (BRK[:, 3] == k).any()])


class Scene(Fast):
    NO = 31; ROWS = [[("EVERY WALL", WHITE)], [("CRUMBLES LIKE SAND.", WHITE)], [("HOW MANY ", WHITE), ("BALLS", RED)], [("IN 8 ROOMS?", WHITE)]]; SIZE = 74; EVERY = 3

    def setup(s): g = np.random.default_rng(5); o = s.z["own"].astype(int); s.C = np.clip(COL[o] * g.uniform(.62, 1.10, (len(o), 1)) + g.uniform(-10, 34, (len(o), 1)), 0, 255); s.C[0] = 255; s.B = s.z["brk"]; s.Hh = s.z["hit"]; s.crk = s.z["crk"]; s.last(float(s.z["done"]) + .05, f"ALL 52 WALLS!"); s.open = [s.B[s.B[:, 3] == k][:, 0].min() if (s.B[:, 3] == k).any() else 1e9 for k in range(K)]

    def draw(s, f, i, t):
        circle(f, CX, CY, RI, 8.0, np.array([255.0, 255, 255]))
        for k in range(K - 1, -1, -1):                                              # цветное стекло комнат: гаснет, когда шар в неё прорвался
            u = t - (s.open[k - 1] if k else -1.0); a = 1.0 if u < 0 else max(0.0, 1 - u / .35); n = SIDES[k]; g = PH[k] + OM[k] * t + 2 * np.pi * np.arange(n) / n; R = RO[k] - 2
            if k and (a > 0 or s.crk[i][ID[:, 0] == k].min() < 2):
                q = np.c_[CX + R * np.cos(g), CY + R * np.sin(g)]
                if a > 0: shape(f, q, COL[k] * .46, COL[k] * .30, a)
        for k in range(K):                                                          # внутри открытых комнат — чёрное, чтобы стекло дальних не просвечивало
            if k + 1 < K and t >= (s.open[k - 1] if k else -1.0) and t < s.open[k]:
                n = SIDES[k]; g = PH[k] + OM[k] * t + 2 * np.pi * np.arange(n) / n; shape(f, np.c_[CX + RO[k] * np.cos(g), CY + RO[k] * np.sin(g)], (0, 0, 0))
        c = s.crk[i]; hot = {int(x[4]): t - x[0] for x in s.Hh[(s.Hh[:, 0] <= t) & (s.Hh[:, 0] > t - .16)]}
        for w, (k, j) in enumerate(ID):
            if c[w] >= 2: continue
            n = SIDES[k]; a = PH[k] + OM[k] * t + 2 * math.pi * j / n; b = a + 2 * math.pi / n; Rk = RO[k]; ri = Rk - WID[k] / math.cos(math.pi / n); q = np.array([(CX + Rk * math.cos(a), CY + Rk * math.sin(a)), (CX + Rk * math.cos(b), CY + Rk * math.sin(b)), (CX + ri * math.cos(b), CY + ri * math.sin(b)), (CX + ri * math.cos(a), CY + ri * math.sin(a))]); e = max(0.0, 1 - hot.get(w, 9) / .16); shape(f, q, COL[k] + (255 - COL[k]) * .75 * e, COL[k] * .86 + (255 - COL[k] * .86) * .75 * e)
            line(f, [q[0], q[3]], 2.5, (0, 0, 0))
            if c[w] > .3:                                                           # трещины
                r = np.random.default_rng(w); m = int(3 + 6 * c[w])
                for u in np.sort(r.uniform(.08, .92, m)): x = q[0] + (q[1] - q[0]) * u; y = q[3] + (q[2] - q[3]) * min(1, max(0, u + r.uniform(-.05, .05))); z = (x + y) / 2 + (q[1] - q[0]) / np.hypot(*(q[1] - q[0])) * r.uniform(-7, 7); line(f, [x, z, y], 2.6, (10, 8, 14))
        P, R, I = s.at(i); m = I > 0; splat(f, P[m, 0], P[m, 1], R[m], s.C[I[m]].astype(np.float32))
        w = np.array([s.at(q)[0][0] for q in range(max(0, i - 9), i + 1)]); streak(f, w, RW, (255, 255, 255), .5); shine(f, *P[0], 46.0, np.array([255.0, 255, 255]), .35); splat(f, P[:1, 0], P[:1, 1], R[:1], np.array([[255, 255, 255]], np.float32))
        for x in s.B[(s.B[:, 0] <= t) & (s.B[:, 0] > t - .32)]: rings(f, x[1], x[2], t - x[0], 70, COL[int(x[3])] * .5 + 127)
        np.minimum(f, 255, out=f)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
