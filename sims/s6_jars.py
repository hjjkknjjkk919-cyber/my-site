"""s2d06 №12 «Банки»: один стальной шар против 13 стеклянных банок. Откуда: «Lull Loops» rf8lQc8Zzkc, 12-я механика, 5:50–6:10.
С кадров снято: косые полки зигзагом, на них банки с шариками одного цвета, стальной шар катится и бьёт их одну за другой, шарики сыплются следом, счёт 60 → 190 → 550. Своё: круг, трещины по банке от каждого удара, шарики сами добивают соседние банки, последняя — огромная — стоит под сливом и держится до конца.
python3 s6_jars.py search | sim [зерно] | sheet [сек…] | ref <раскадровка> | check | render"""
import math, sys
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, H, W, Fast, Rec, main, near, push, settle, circle, shape, splat, dot, plate, lay, cl, mixp, hue_rgb

SPEC = dict(tag="s6_jars", ref="Lull Loops rf8lQc8Zzkc, стальной шар и банки на полках, 5:50–6:10")
C0 = np.array([1235.0, 540.0]); RI = 486.0; RM = 7.3; RS = 34.0; G = 1500.0; TH = 5.0
SEG = np.array([(-392., -286., 236., -176.), (468., -112., -236., 12.), (-474., 84., -58., 157.)])                    # полки: откуда → куда (стекло, наклон 10°)
PUT = [(0, .44), (0, .67), (0, .90), (1, .14), (1, .285), (1, .43), (1, .575), (1, .72), (1, .865), (2, .24), (2, .52), (2, .80)]; JW, JH = 45.0, 50.0; BW, BH = 158.0, 98.0


def jars():
    """x, y, полуширина, полувысота, угол; последняя — большая, на подставке."""
    J = []
    for s, u in PUT: a, b = SEG[s, :2], SEG[s, 2:]; d = (b - a) / np.hypot(*(b - a)); n = np.array([d[1], -d[0]]); n = n if n[1] < 0 else -n; c = a + (b - a) * u + n * (TH + JH + .5); J.append((*c, JW, JH, math.atan2(-n[0] * -1, -n[1]) * 1.0))
    J.append((6.0, 352.0, BW, BH, 0.0)); return np.array(J)


JAR = jars(); NJ = len(JAR); ST = np.array([(-150., 456., 162., 456.)]); ALL = np.r_[SEG, ST]


def fill(j):
    """Шарики в банке: плотная укладка рядами."""
    x, y, w, h, a = JAR[j]; w -= 6; h -= 6; q = []; k = 0; yy = h - RM
    while yy > -h + RM + (14 if j < NJ - 1 else 20):
        xs = np.arange(-w + RM + (RM if k % 2 else 0), w - RM + .1, 2 * RM + .25); q += [(u, yy) for u in xs]; yy -= RM * 1.752; k += 1
    q = np.array(q); c, s = math.cos(a), math.sin(a); return np.c_[x + q[:, 0] * c - q[:, 1] * s, y + q[:, 0] * s + q[:, 1] * c]


@njit(cache=True)
def run(P, V, R, on, st, n, t0, h, sub, it, S, J, ok, dmg, hits, nh, brk, nb, mk, pk, lean):
    for q in range(sub):
        t = t0 + q * h; Q = P[:n].copy(); K = np.zeros(n, np.int64); N_ = np.zeros((n, 2)); W_ = np.ones(n); W_[0] = .035
        for i in range(n):
            if on[i]: V[i, 1] += 1500.0 * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        I, J_, rm = near(P, R, on, n, .06)
        for k in range(it):
            push(P, R, I, J_, 3.0, W_)
            for i in range(n):
                if not on[i]: continue
                r = R[i]; d = math.hypot(P[i, 0], P[i, 1])
                if d > 486.0 - r: x, y = P[i, 0] / d, P[i, 1] / d; P[i, 0] = x * (486.0 - r); P[i, 1] = y * (486.0 - r); N_[i, 0] = -x; N_[i, 1] = -y; K[i] = 1
                for s in range(len(S)):
                    ax, ay, bx, by = S[s, 0], S[s, 1], S[s, 2], S[s, 3]; ux, uy = bx - ax, by - ay; u = max(0.0, min(1.0, ((P[i, 0] - ax) * ux + (P[i, 1] - ay) * uy) / (ux * ux + uy * uy))); dx, dy = P[i, 0] - ax - ux * u, P[i, 1] - ay - uy * u; d = math.hypot(dx, dy)
                    if 1e-6 < d < r + 5.0: P[i, 0] += dx / d * (r + 5.0 - d); P[i, 1] += dy / d * (r + 5.0 - d); N_[i, 0] = dx / d; N_[i, 1] = dy / d; K[i] = 2
                for j in range(len(J)):
                    if not ok[j]: continue
                    dx, dy = P[i, 0] - J[j, 0], P[i, 1] - J[j, 1]
                    if abs(dx) > J[j, 2] + 40 or abs(dy) > J[j, 3] + 60: continue
                    c, s_ = math.cos(J[j, 4]), math.sin(J[j, 4]); u, v = dx * c + dy * s_, -dx * s_ + dy * c; a, b = J[j, 2] - 12.0, J[j, 3] - 12.0; px, py = abs(u) - a, abs(v) - b
                    if px <= 0 and py <= 0:                                        # глубоко внутри: наружу через ближнюю стенку
                        if px > py: e = px - 12.0; nx, ny = math.copysign(1.0, u), 0.0
                        else: e = py - 12.0; nx, ny = 0.0, math.copysign(1.0, v)
                    else: mx_, my_ = max(px, 0.0), max(py, 0.0); d = math.hypot(mx_, my_); e = d - 12.0; nx, ny = math.copysign(mx_ / d, u), math.copysign(my_ / d, v)
                    if e < r:
                        gx, gy = nx * c - ny * s_, nx * s_ + ny * c; vn = -(V[i, 0] * gx + V[i, 1] * gy); P[i, 0] += gx * (r - e); P[i, 1] += gy * (r - e); N_[i, 0] = gx; N_[i, 1] = gy; K[i] = 3; big = 1.0 if j == len(J) - 1 else 0.0
                        if k == 0:
                            if big == 0: dmg[j] += max(0.0, vn - 60.0) * mk + h * lean                 # удар и вес навалившихся шариков
                            elif i: dmg[j] = min(.86, dmg[j] + max(0.0, vn - 40.0) * pk)               # большая: шарики только царапают
                            elif vn > 200: dmg[j] = 1.01                                            # а сталь пробивает
                        if (i == 0 and not big and e < r - .2) or dmg[j] > 1: ok[j] = False; brk[nb, 0], brk[nb, 1], brk[nb, 2], brk[nb, 3], brk[nb, 4] = t, j, P[i, 0], P[i, 1], i; nb += 1; break
        nh = settle(P, V, Q, K, N_, on, st, n, h, .9998, .34, 14.0, 900.0, 1500.0, hits, nh, t, 45.0)
    return nh, nb


def sim(seed=1, save=1, mk=.00012, pk=.00003, slow=.5, lean=.20):
    rg = np.random.default_rng(int(seed)); F = [fill(j) for j in range(NJ)]; own = np.r_[-1, np.repeat(np.arange(NJ), [len(f) for f in F])]; P = np.r_[[(-268.0, -352.0)], np.concatenate(F)]; n = len(P); V = np.zeros((n, 2)); V[0] = 90, 60; R = np.r_[RS, np.full(n - 1, RM) * rg.uniform(.97, 1.03, n - 1)]; on = np.zeros(n, np.bool_); on[0] = True; st = np.zeros(n, np.int64); ok = np.ones(NJ, np.bool_); dmg = np.zeros(NJ); hits = np.zeros((600000, 6)); brk = np.zeros((40, 5)); nh = nb = 0; rec = Rec(); D = []; A = []; roll = 0.0; end = 0; rot = []
    for fi in range(int(30 * FPS)):
        t = fi / FPS; rec.shot(P + C0, R, np.r_[False, on[1:]], cnt=int(on[1:].sum()), jars=int(NJ - ok.sum()), sx=P[0, 0] + C0[0], sy=P[0, 1] + C0[1]); D.append(dmg.copy()); A.append(ok.copy()); m = nb
        nh, nb = run(P, V, R, on, st, n, t, 1 / FPS / 6, 6, 4, ALL, JAR, ok, dmg, hits, nh, brk, nb, mk, pk, lean)
        for j in brk[m:nb, 1].astype(int): q = own == j; on[q] = True; e = brk[brk[:, 1] == j][0] if j else brk[0]; a = rg.uniform(0, 2 * np.pi, q.sum()); s = rg.uniform(20, 150 if j < NJ - 1 else 330, q.sum()); V[q] = np.c_[np.cos(a) * s, np.sin(a) * s] + (.30 * V[0] if j < NJ - 1 else 0); V[0] *= slow
        if not ok.any() and not end: end = t
        if end and t > end + 2.6: break
    b = brk[:nb]; print(int(seed), "шариков", n - 1, "банки на", [round(float(x), 1) for x in b[:, 0]], "какие", b[:, 1].astype(int).tolist(), "кем (0 — сталь)", (b[:, 4] > 0).astype(int).tolist(), "большая перед ударом", round(float(D[int((b[-1, 0] - .05) * FPS)][-1]), 2), "кадров", len(D))
    if save: rec.save(12, own=own, D=np.array(D), A=np.array(A), hits=hits[:nh], brk=b, end=end)


def search():
    for mk, pk, slow, lean in ((.00012, 1.2e-5, .5, .24), (.00012, 1.2e-5, .5, .20)):
        print(mk, pk, slow, lean); [sim(s, 0, mk, pk, slow, lean) for s in range(1, 7)]


@njit(cache=True)
def chrome(dst, X, Y, r):
    """Стальной шар: небо сверху, тёмный горизонт, отблеск."""
    for y in range(max(0, int(Y - r - 1)), min(dst.shape[0], int(Y + r + 2))):
        for x in range(max(0, int(X - r - 1)), min(dst.shape[1], int(X + r + 2))):
            u, v = (x + .5 - X) / r, (y + .5 - Y) / r; d = math.hypot(u, v); a = cl((1 - d) * r + .5)
            if a <= 0: continue
            z = math.sqrt(max(0.0, 1 - min(1.0, d * d))); g = 2 * z * v; q = cl((g + .10) / .16); l = (232 - 66 * cl(-g)) * (1 - q) + (58 + 120 * cl((g - .06) / .9)) * q; l = l * (1 - .38 * cl((d - .74) / .26)) + 215 * cl(1 - math.hypot(u + .36, v + .42) / .26) ** 1.4; mixp(dst, y, x, min(255.0, l * .97), min(255.0, l), min(255.0, l * 1.06), a)


class Scene(Fast):
    NO = 12; ROWS = [[("13 GLASS JARS.", WHITE)], [("1 STEEL BALL.", RED)], [("WHO WINS?", WHITE)]]; LABEL = "MARBLES OUT"; SIZE = 92; EVERY = 3

    def setup(s):
        q = np.random.default_rng(5); h = (np.arange(NJ) * .381 + .97) % 1; s.jc = hue_rgb(h).astype(np.float32); s.jc[-1] = (255, 196, 46); s.J = JAR + np.array([C0[0], C0[1], 0, 0, 0]); own = s.z["own"].astype(int); s.C = np.r_[[(255, 255, 255)], s.jc[own[1:]]].astype(np.float32); s.F = [fill(j) + C0 for j in range(NJ)]; s.back, s.front, s.cr = [], [], []
        for j, (x, y, w, h_, a) in enumerate(s.J):
            c, e = math.cos(a), math.sin(a); L = lambda pts: [(x + u * c - v * e, y + u * e + v * c) for u, v in pts]; r = 14.0 if j < NJ - 1 else 22.0; ang = np.linspace(0, np.pi / 2, 8); body = [(sx * (w - r) + sx * r * (np.cos(t) if sx * sy > 0 else np.sin(t)), sy * (h_ - r) + sy * r * (np.sin(t) if sx * sy > 0 else np.cos(t))) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)) for t in ang]; lw = w * .74; lh = 15 if j < NJ - 1 else 20
            def back(d, p, k): d.polygon(p(L(body)), fill=(150, 205, 255, 34))
            def front(d, p, k):
                d.line(p(L(body + body[:2])), fill=(214, 236, 255, 235), width=int((3.2 if j < NJ - 1 else 4.4) * k), joint="curve"); d.line(p(L([(-w * .70, -h_ * .52), (-w * .70, h_ * .50)])), fill=(255, 255, 255, 120), width=int((5 if j < NJ - 1 else 9) * k)); d.polygon(p(L([(-lw, -h_ - 3), (lw, -h_ - 3), (lw, -h_ + lh - 3), (-lw, -h_ + lh - 3)])), fill=(196, 146, 92, 255)); d.line(p(L([(-lw, -h_ + lh - 3), (lw, -h_ + lh - 3)])), fill=(128, 86, 48, 255), width=3 * k)
            bx = (int(x - w - 34), int(y - h_ - 34), int(x + w + 34), int(y + h_ + 34)); s.back.append(plate(back, bx)); s.front.append(plate(front, bx)); T = []
            for m in range(4 if j < NJ - 1 else 9):
                o = np.array([q.uniform(-.6, .6) * w, (q.uniform(-.5, .5) if j < NJ - 1 else -.75) * h_]); pts = []
                for b in range(3 if j < NJ - 1 else 4):
                    g = q.uniform(0, 2 * np.pi); p_ = o.copy(); w_ = [p_.copy()]
                    for _ in range(4): g += q.uniform(-.7, .7); p_ = p_ + np.array([math.cos(g), math.sin(g)]) * q.uniform(.16, .30) * h_; p_ = np.clip(p_, (-w + 3, -h_ + 12), (w - 3, h_ - 3)); w_.append(p_.copy())
                    pts.append(w_)
                T.append(plate(lambda d, p, k, pts=pts: [d.line(p(L(w_)), fill=(255, 255, 255, 240), width=int(1.7 * k)) for w_ in pts], bx))
            s.cr.append(T)
        def rack(d, p, k):
            for a in SEG: d.line(p([a[:2] + C0, a[2:] + C0]), fill=(226, 240, 255, 255), width=int(2 * TH * k)); [d.ellipse([*p([(u[0] + C0[0] - TH, u[1] + C0[1] - TH)])[0], *p([(u[0] + C0[0] + TH, u[1] + C0[1] + TH)])[0]], fill=(226, 240, 255, 255)) for u in (a[:2], a[2:])]
            d.line(p([ST[0, :2] + C0, ST[0, 2:] + C0]), fill=(196, 146, 92, 255), width=int(2 * TH * k))
        s.rack = plate(rack); s.sh = []
        for t, j, x, y, _ in s.z["brk"]:
            j = int(j); X, Y, w, h_, a = s.J[j]; m = 16 if j < NJ - 1 else 46; u = np.c_[q.uniform(-w, w, m), q.uniform(-h_, h_, m)]; sp = np.c_[u[:, 0] / w, u[:, 1] / h_ - .5] * q.uniform(120, 420, (m, 1)); s.sh.append((float(t), np.array([X, Y]) + u, sp, q.uniform(6, 15, m) * (1 if j < NJ - 1 else 1.7), q.uniform(0, 6.28, m), q.uniform(-9, 9, m), j))

    def draw(s, f, i, t):
        z = s.z; ok = z["A"][i]; D = z["D"][i]; lay(f, s.rack)
        for j in np.where(ok)[0]: lay(f, s.back[j]); F = s.F[j]; r = np.full(len(F), RM); splat(f, F[:, 0], F[:, 1], r, np.tile(s.jc[j], (len(F), 1))); splat(f, F[:, 0] - 2.4, F[:, 1] - 2.6, r * .27, np.tile(s.jc[j] * .35 + 165, (len(F), 1)).astype(np.float32))
        p, r, I = s.at(i)
        if len(I): splat(f, p[:, 0], p[:, 1], r, s.C[I]); splat(f, p[:, 0] - 2.4, p[:, 1] - 2.6, r * .27, s.C[I] * .35 + 165)
        for j in np.where(ok)[0]: lay(f, s.front[j]); k = D[j] * len(s.cr[j]); [lay(f, c, float(np.clip(k - e * .9, 0, 1))) for e, c in enumerate(s.cr[j]) if k > e * .9 + .02]
        chrome(f, float(z["sx"][i]), float(z["sy"][i]), RS); circle(f, C0[0], C0[1], RI, 8.0, np.array(WHITE, float), 1.0)
        for tb, P, S, L, A, O, j in s.sh:
            e = t - tb
            if 0 <= e < .75:
                a = 1 - (e / .75) ** 2
                for (x, y), (u, v), l, g, o in zip(P, S, L, A, O): x += u * e; y += v * e + 620 * e * e; g += o * e; math.hypot(x - C0[0], y - C0[1]) < RI - 14 and shape(f, [(x + l * math.cos(g + b), y + l * .72 * math.sin(g + b)) for b in (0, 2.2, 4.0)], (222, 240, 255), a=.82 * a)


PAIRS = [(351, .5), (354, 4.0), (358, 8.0), (362, 11.0), (366, 14.0), (369, 17.0)]
if __name__ == "__main__": search() if sys.argv[1] == "search" else main(SPEC, sim, Scene, PAIRS, __file__, 494.0)
