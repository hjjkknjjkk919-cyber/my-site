"""s2d06 №6 «Алмаз»: самоцветы падают на иглу и раскалываются, осколки заполняют контур бриллианта до 100 %. Откуда: «Vivid Sims» LqFNwE4StRA, 6-я механика, 3:33–4:17.
С кадров снято: контур бриллианта, тонкая игла из нижней вершины, крупное тело падает на остриё и рассыпается, 30 % → 100 %, слои цвета. Своё: не шары, а огранённые камни восьми цветов, осколки тоже с гранями; полон — контур замыкается и камни вспыхивают.
python3 s6_gems.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, Fast, Rec, main, near, push, settle, plate, lay, cl, mixp, chip, shine, shape, dot, ease, circle

SPEC = dict(tag="s6_gems", ref="Vivid Sims LqFNwE4StRA, алмаз и игла, 3:33–4:17")
CX = 1235.0; V_ = np.array([(-262.0, 92.0), (262.0, 92.0), (436.0, 268.0), (0.0, 990.0), (-436.0, 268.0)]) + (CX, 0); TIP = 258.0; M = 90; NG = 15; N = M * NG; RC = 9.45; RG = 96.0; LID = 92.0
W4 = []                                                                            # стенки: точка и нормаль внутрь
for a, b in ((4, 3), (3, 2), (2, 1), (0, 4)): d = V_[b] - V_[a]; n_ = np.array([-d[1], d[0]]) / np.hypot(*d); n_ = n_ if (np.array([CX, 500.0]) - V_[a]) @ n_ > 0 else -n_; W4.append((*V_[a], *n_))
W4 = np.array(W4); JEWEL = np.array([(232, 40, 72), (255, 138, 34), (255, 212, 60), (44, 205, 110), (40, 208, 226), (52, 112, 255), (150, 74, 255), (255, 84, 190)], float)


@njit(cache=True)
def run(P, V, R, A, on, n, G, W4, st, t0, h, sub, it, hits, nh, tip):
    """Осколки — толпа в контуре вокруг иглы; G — падающий камень (x, y, vx, vy, радиус, есть ли): тяжёлый, раздвигает осколки, пока не сядет на остриё."""
    boom = 0.0
    for q in range(sub):
        t = t0 + q * h; Q = P[:n].copy(); K = np.zeros(n, np.int64); N_ = np.zeros((n, 2)); W_ = np.ones(n)
        if G[5] > 0:
            G[3] += 2300 * h; G[0] += G[2] * h; G[1] += G[3] * h
            if G[1] + G[4] > tip + 12: G[1] = tip + 12 - G[4]; boom = t; return nh, boom
        for i in range(n): V[i, 1] += 1700 * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        I, J, rm = near(P, R, on, n, .25)
        for _ in range(it):
            push(P, R, I, J, 4.0, W_)
            for i in range(n):
                for w in range(4):
                    d = (P[i, 0] - W4[w, 0]) * W4[w, 2] + (P[i, 1] - W4[w, 1]) * W4[w, 3] - R[i]
                    if d < 0: P[i, 0] -= W4[w, 2] * d; P[i, 1] -= W4[w, 3] * d; N_[i, 0] = W4[w, 2]; N_[i, 1] = W4[w, 3]; K[i] = 1
                if P[i, 1] - R[i] < 92.0: P[i, 1] = 92.0 + R[i]
                x = P[i, 0] - 1235.0; u = P[i, 1] - tip
                if u > 0:
                    e = 16.0 * min(1.0, u / 640) + R[i] - abs(x)
                    if e > 0: s = 1.0 if x > 0 else -1.0; P[i, 0] += s * e; N_[i, 0] = s; N_[i, 1] = 0; K[i] = 2
                if G[5] > 0:
                    dx, dy = P[i, 0] - G[0], P[i, 1] - G[1]; d = math.hypot(dx, dy); e = G[4] + R[i] - d
                    if e > 0: P[i, 0] += dx / d * e; P[i, 1] += dy / d * e
        nh = settle(P, V, Q, K, N_, on, st, n, h, .9985, .18, 11.0, 140.0, 1100.0, hits, nh, t, 70.0)
        for i in range(n): A[i] += V[i, 0] * h / R[i] * .8
    return nh, boom


def sim(rc=RC, save=1):
    rg = np.random.default_rng(6); P, V = np.zeros((N, 2)), np.zeros((N, 2)); R = np.full(N, rc); A = rg.uniform(0, 7, N); on = np.zeros(N, np.bool_); st = np.zeros(N, np.int64); hits = np.zeros((400000, 6)); nh = n = 0; rec = Rec(); look = []; k = 0; G = np.zeros(6); br = []; a = [(2 * rc * .985 * (x + .5 * (y % 2)), 2 * rc * .985 * y * .866) for x in range(-9, 10) for y in range(-10, 11)]; a = np.array(sorted(a, key=lambda q: q[0] ** 2 + q[1] ** 2)[:M]); nxt = 0.0; ga = 0.0; full = 0.0
    for fi in range(int(26 * FPS)):
        t = fi / FPS
        if G[5] == 0 and k < NG and t >= nxt: G[:] = CX + rg.uniform(-16, 16), (-40 if k == 0 else -RG - 12), rg.uniform(-8, 8), (420.0 if k == 0 else 330.0), RG, 1.0; ga = rg.uniform(0, 6); gw = rg.uniform(-1.6, 1.6)
        nh, boom = run(P, V, R, A, on, n, G, W4, st, t, 1 / FPS / 5, 5, 4, hits, nh, TIP)
        if boom:
            b = a @ np.array([[math.cos(ga), math.sin(ga)], [-math.sin(ga), math.cos(ga)]]); j = slice(n, n + M); P[j] = G[:2] + b; d = np.hypot(*b.T)[:, None] + 1; w = b / d; w[0] = (0, -1); V[j] = w * (90 + 330 * (d / RG) ** 1.2) * rg.uniform(.55, 1.25, (M, 1)) + (0, -60); on[j] = True; n += M; br.append((t, *G[:2], k)); G[5] = 0; nxt = t + np.interp(k, [0, 4, NG - 2], [.98, .86, .66]); k += 1
        ga += gw / FPS; c = sum(min(1.0, max(0.0, (t - q[0]) / .40)) for q in br) / NG * 100; rec.shot(P[:n], R[:n], on[:n], cnt=c, gx=G[0], gy=G[1], go=G[5], ga=ga, gk=k); look.append(A[:n].astype(np.float32).copy())
        if k == NG and not full and t > br[-1][0] + .55: full = t
        if full and t > full + 1.25: break
    top = np.sort(P[:n, 1] - R[:n])[:40]; sp = np.hypot(*V[:n].T).mean(); print("камней", k, "осколков", n, "последний расколот на", round(br[-1][0], 2), "верхние 40 на высоте", round(float(top.mean())), "крышка", LID, "скорость в конце", round(float(sp)), "удары", [round(q[0], 2) for q in br])
    if save: rec.save(6, look=np.concatenate(look), hits=hits[:nh], br=np.array(br), full=full)


@njit(cache=True)
def jewel(dst, X, Y, R, A, C, n, big, lit):
    """Огранённый камень сверху: площадка, пояс граней, светлые рёбра. big — второй пояс граней; lit — вспышка."""
    w = 2 * math.pi / n; ca = math.cos(w / 2)
    for i in range(len(X)):
        r = R[i]; Ra = r * ca
        for y in range(max(0, int(Y[i] - r - 1)), min(dst.shape[0], int(Y[i] + r + 2))):
            for x in range(max(0, int(X[i] - r - 1)), min(dst.shape[1], int(X[i] + r + 2))):
                dx, dy = x + .5 - X[i], y + .5 - Y[i]; d = math.hypot(dx, dy)
                if d > r + 1: continue
                a = math.atan2(dy, dx) - A[i]; s = math.floor(a / w); f = a - (s + .5) * w; h = d * math.cos(f); v = cl(Ra - h + .5)
                if v <= 0: continue
                u = h / Ra; th = (s + .5) * w + A[i]; g = .5 + .5 * math.cos(th + 2.25)
                if big:
                    z = .5 + .5 * math.cos(math.floor((a + w / 2) / w) * w + A[i] + 2.25); m = abs(f) / (w / 2)
                    if u < .50: b = .98 + .10 * g; e = 0.0
                    elif u < .50 + .24 * m: b = .62 + .62 * z; e = 0.0
                    else: b = .34 + .66 * g; e = 0.0
                    k = min(abs(u - .50), abs(u - .50 - .24 * m) if u > .5 else 1.0) * Ra; e = cl(1.4 - k) * .45; k = (w / 2 - abs(f)) * d
                    if u > .74: e = max(e, cl(1.3 - k) * .45)
                else: b = 1.0 if u < .48 else .42 + .66 * g; e = cl(1.0 - abs(u - .48) * Ra) * .22
                e = max(e, cl(1.6 - (Ra - h)) * .30) if big else e; q = lit[i]; sp = .55 if (u < .50 and dx + dy < -.12 * r and dx + dy > -.42 * r) else 0.0; k = min(1.0, e + sp * .55 + q)
                mixp(dst, y, x, min(255.0, C[i, 0] * b) * (1 - k) + 255 * k, min(255.0, C[i, 1] * b) * (1 - k) + 255 * k, min(255.0, C[i, 2] * b) * (1 - k) + 255 * k, v)


class Scene(Fast):
    NO = 6; ROWS = [[("ONE NEEDLE", RED)], [("BREAKS EVERY GEM.", WHITE)], [("CAN IT FILL", WHITE)], [("THE DIAMOND?", WHITE)]]; LABEL = "FILLED"; SIZE = 86; fmt = staticmethod(lambda v: f"{v}%"); EVERY = 1

    def setup(s):
        q = [tuple(V_[k] + o) for k, o in ((0, (0, -4)), (4, (-5, 0)), (3, (0, 6)), (2, (5, 0)), (1, (0, -4)))]
        s.edge = plate(lambda d, p, k: d.line(p(q), fill=(255, 255, 255, 255), width=8 * k, joint="curve")); s.b = s.z["br"]; s.full = float(s.z["full"]); g = np.random.default_rng(3); s.tw = g.uniform(0, 1, N); s.sh = [(g.uniform(0, 2 * np.pi, 26), g.uniform(140, 620, 26), g.uniform(3, 8, 26), g.uniform(-12, 12, 26)) for _ in range(NG)]

    def draw(s, f, i, t):
        z = s.z; x0 = CX; shape(f, [(x0, TIP), (x0 + 15, 860), (x0 + 13, 968), (x0, 986), (x0 - 13, 968), (x0 - 15, 860)], (235, 240, 250), (120, 130, 150)); shape(f, [(x0, TIP), (x0 + 3, 968), (x0 - 13, 968), (x0 - 15, 860)], (255, 255, 255), (190, 198, 214))
        p, r, I = s.at(i); a, b = s.off[i], s.off[i + 1]; A = z["look"][a:b].astype(float); C = JEWEL[(I // M) % 8]; u = t - s.full; lit = np.zeros(len(p))
        if s.full and u > 0: d = (p[:, 1] - 92) / 900; lit = .75 * np.exp(-((u - .10 - d * .55) / .07) ** 2)
        tw = np.exp(-(((t * .55 + s.tw[I]) % 1.0) / .035) ** 2) * .55 * (s.tw[I] > .55); jewel(f, p[:, 0], p[:, 1], r + .4, A, C * (.86 + .22 * s.tw[I][:, None]), 6, False, np.maximum(lit, tw))
        if z["go"][i] > 0: jewel(f, np.array([z["gx"][i]]), np.array([z["gy"][i]]), np.array([RG]), np.array([z["ga"][i]]), JEWEL[[int(z["gk"][i]) % 8]], 8, True, np.zeros(1))
        for t0, x, y, k in s.b:
            e = t - t0
            if not 0 <= e < .55: continue
            a_, v, q, w = s.sh[int(k)]; c = JEWEL[int(k) % 8]; g = 1 - (e / .55) ** 2; chip(f, x + np.cos(a_) * v * e, y + np.sin(a_) * v * e + 700 * e * e, a_ + w * e, q * (1 - .5 * e / .55), np.repeat((c * .4 + 153)[None], 26, 0), np.full(26, g)); (e < .16) and circle(f, x, y + RG * .6, 30 + 900 * e, 5.0, np.array(WHITE, float), .55 * (1 - e / .16), 0.0, 1.0); (e < .10) and shine(f, CX, TIP, 150.0, np.array([255.0, 255.0, 255.0]), .9 * (1 - e / .10))
        lay(f, s.edge)
        if s.full and u > 0: k = ease(u / .22); shape(f, [(CX - 262 * k, 84), (CX + 262 * k, 84), (CX + 262 * k, 92), (CX - 262 * k, 92)], WHITE)


PAIRS = [(214, .3), (221, 3.0), (228, 6.5), (238, 10.0), (247, 13.0), (256, 15.5)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 591.0)
