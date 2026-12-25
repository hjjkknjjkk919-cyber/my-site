"""s2d06 №8 «Дверцы»: дверь пускает шарик, только если за ней его цвет; все ли доберутся домой. Откуда: tooba 9rIpGvxLe84, 8-я механика, 2:50–3:11.
С кадров снято: круг, стенка с калиткой, шарики летают без тяжести и отскакивают, два цвета перемешаны и расходятся 66 % → 78 % → 92 % → 100 %, в конце вспышка. Своё: три цвета, три дома, у каждой стенки по три деревянные дверцы на петле; кто ещё не дома — в белом колечке; дома загораются.
python3 s6_gate.py search | sim [зерно] | sheet [сек…] | ref <раскадровка> | check | render"""
import math, sys
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, Fast, Rec, main, circle, shape, splat, disc, dot, ease, cl, mixp

SPEC = dict(tag="s6_gate", ref="tooba 9rIpGvxLe84, «The gate only opens for the RIGHT color», 2:50–3:11")
C0 = np.array([1235.0, 540.0]); RI = 486.0; RB = 15.5; NC = 42; N = 3 * NC; V0 = 920.0; SUB = 4; AL = np.radians([-90.0, 30.0, 150.0]); DR = np.array([(74.0, 188.0), (204.0, 318.0), (334.0, 448.0)])
COL = np.array([(255, 66, 86), (58, 178, 255), (255, 208, 56)], np.float32)


@njit(cache=True)
def fly(P, V, c, sec, thr, n, h, t, r, v0, AL, DR, op, od, ev, ne, hits, nh):
    for i in range(n):
        P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h; d = math.hypot(P[i, 0], P[i, 1])
        if d > 486.0 - r:
            x, y = P[i, 0] / d, P[i, 1] / d; P[i, 0] = x * (486.0 - r); P[i, 1] = y * (486.0 - r); w = V[i, 0] * x + V[i, 1] * y
            if w > 0: V[i, 0] -= 2 * w * x; V[i, 1] -= 2 * w * y; hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3] = t, P[i, 0], w, 1; nh = min(nh + 1, len(hits) - 1)
        s = sec[i]
        for q in range(2):                                                         # две стенки его сектора
            k = (s + q) % 3; g = 1.0 if q == 0 else -1.0; ux, uy = math.cos(AL[k]), math.sin(AL[k]); nx, ny = -uy * g, ux * g; a = P[i, 0] * ux + P[i, 1] * uy; e = P[i, 0] * nx + P[i, 1] * ny; o = (s + 2) % 3 if q == 0 else (s + 1) % 3
            if thr[i] == k + 1:
                if e < -r: sec[i] = o; thr[i] = 0; ev[ne, 0], ev[ne, 1], ev[ne, 2], ev[ne, 3], ev[ne, 4] = t, P[i, 0], P[i, 1], i, k; ne += 1; break
                if e > r: thr[i] = 0
                continue
            if a < 0 or e >= r: continue
            w = V[i, 0] * nx + V[i, 1] * ny
            if w >= 0: continue
            if o == c[i]:
                for m in range(3):
                    if DR[m, 0] + 3 < a < DR[m, 1] - 3: thr[i] = k + 1; op[k * 3 + m] = t; od[k * 3 + m] = -g; break
            if thr[i] == k + 1: continue
            P[i, 0] += nx * (r - e); P[i, 1] += ny * (r - e); V[i, 0] -= 2 * w * nx; V[i, 1] -= 2 * w * ny; hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3] = t, P[i, 0], -w, 2; nh = min(nh + 1, len(hits) - 1)
    for i in range(n):
        for j in range(i + 1, n):
            if sec[i] != sec[j] and not (thr[i] or thr[j]): continue
            dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]
            if abs(dx) > 2 * r or abs(dy) > 2 * r: continue
            d = math.hypot(dx, dy)
            if 1e-6 < d < 2 * r:
                x, y = dx / d, dy / d; q_ = (2 * r - d) * .5; P[i, 0] -= x * q_; P[i, 1] -= y * q_; P[j, 0] += x * q_; P[j, 1] += y * q_; w = (V[i, 0] - V[j, 0]) * x + (V[i, 1] - V[j, 1]) * y
                if w > 0: V[i, 0] -= w * x; V[i, 1] -= w * y; V[j, 0] += w * x; V[j, 1] += w * y; hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3] = t, P[i, 0], w, 3; nh = min(nh + 1, len(hits) - 1)
    for i in range(n): s_ = math.hypot(V[i, 0], V[i, 1]) + 1e-9; k_ = 1 + (v0 / s_ - 1) * min(1.0, 4 * h); V[i, 0] *= k_; V[i, 1] *= k_
    return ne, nh


def sim(seed=36, save=1):
    rg = np.random.default_rng(int(seed)); c = np.repeat(np.arange(3), NC); sec = rg.permutation(np.r_[c[:0], np.tile(np.arange(3), NC)]); P = np.zeros((N, 2)); k = 0
    while k < N:
        a = AL[sec[k]] + rg.uniform(.08, 2.01); q = math.sqrt(rg.uniform(.02, .90)) * RI; p = q * np.array([math.cos(a), math.sin(a)])
        if min(q * math.sin(a - AL[sec[k]]), q * math.sin(AL[sec[k]] + 2 * math.pi / 3 - a)) < RB + 2 or (k and np.hypot(*(P[:k] - p).T).min() < 2 * RB + 2): continue
        P[k] = p; k += 1
    a = rg.uniform(0, 2 * np.pi, N); V = np.c_[np.cos(a), np.sin(a)] * V0; thr = np.zeros(N, np.int64); op = np.full(9, -9.0); od = np.zeros(9); ev = np.zeros((9000, 5)); hits = np.zeros((300000, 4)); ne = nh = 0; rec = Rec(); O, Dd, Hm = [], [], []; end = 0; first = 0
    for fi in range(int(32 * FPS)):
        t = fi / FPS; home = sec == c; f = home.mean() * 100
        if home.all() and not end: end = t
        O.append(t - op); Dd.append(od.copy()); Hm.append(home.copy()); rec.shot(P + C0, np.full(N, RB), np.ones(N, bool), cnt=math.floor(f))
        if end and t > end + .95: break
        for q in range(SUB): ne, nh = fly(P, V, c, sec, thr, N, 1 / FPS / SUB, t + q / FPS / SUB, RB, V0, AL, DR, op, od, ev, ne, hits, nh)
    n = len(O); H_ = np.array(Hm).sum(1); print(int(seed), "дома в начале", H_[0], "полон на", round(end, 2), "первая дверь", round(float(ev[0, 0]), 2), "осталось пятеро на", round(float(np.argmax(H_ >= N - 5)) / FPS, 1), "кадров", n)
    if save: rec.save(8, c=c, op=np.array(O), od=np.array(Dd), home=np.array(Hm), ev=ev[:ne], hits=hits[:nh], end=end)


def search():
    for s in range(1, 25): sim(s, 0)


class Scene(Fast):
    NO = 8; ROWS = [[("3 COLORS.", WHITE)], [("PICKY DOORS.", RED)], [("WILL EVERYONE", WHITE)], [("GET HOME?", WHITE)]]; LABEL = "HOME"; SIZE = 86; fmt = staticmethod(lambda v: f"{v}%"); EVERY = 1

    def setup(s):
        s.end = None; s.e = float(s.z["end"]); yy, xx = np.mgrid[0:H, 620:W]; x, y = xx + .5 - C0[0], yy + .5 - C0[1]; s.rr = np.hypot(x, y); a = np.arctan2(y, x); k = np.floor(((a - AL[0]) % (2 * np.pi)) / (2 * np.pi / 3)).astype(int) % 3; s.tint = COL[k] * (np.clip(RI - s.rr, 0, 1))[..., None].astype(np.float32)

    def door(s, f, k, m, e, g, lit):
        """Дверца на петле: распахивается по ходу шарика и мягко хлопает назад."""
        a = AL[k]; r0, r1 = DR[m] + (3, -3); th = 0.0
        if e < .42: th = g * 1.25 * (ease(e / .05) if e < .13 else (1 - ease((e - .13) / .17)) + (.10 * math.sin((e - .30) / .12 * math.pi) if e > .30 else 0.0))
        o = C0 + r0 * np.array([math.cos(a), math.sin(a)]); d = np.array([math.cos(a + th), math.sin(a + th)]); n = np.array([-d[1], d[0]]); q = r1 - r0; shape(f, [o + n * 6, o + d * q + n * 6, o + d * q - n * 6, o - n * 6], np.array([232.0, 176, 112]) * (1 - lit) + 255 * lit, np.array([176.0, 118, 62]) * (1 - lit) + 255 * lit); dot(f, *o, 7.5, (120, 78, 40)); dot(f, *(o + d * (q - 12)), 3.4, (90, 56, 28))

    def draw(s, f, i, t):
        z = s.z; u = t - s.e if s.e else -1; g = .10 + (.38 * ease(u / .25) if u > 0 else 0.0); w = np.clip((u * 1500 - s.rr) / 60, 0, 1)[..., None] if u > 0 else 0.0; f[:, 620:] += s.tint * ((.10 + (g - .10) * w) if u > 0 else .10); circle(f, *C0, RI, 8.0, np.array(WHITE, float), 1.0)
        for k in range(3):
            d = np.array([math.cos(AL[k]), math.sin(AL[k])]); n = np.array([-d[1], d[0]])
            for r0, r1 in ((0, DR[0, 0]), (DR[0, 1], DR[1, 0]), (DR[1, 1], DR[2, 0]), (DR[2, 1], RI + 2)): shape(f, [C0 + d * r0 + n * 4, C0 + d * r1 + n * 4, C0 + d * r1 - n * 4, C0 + d * r0 - n * 4], WHITE)
            for m in range(3): s.door(f, k, m, float(z["op"][i, k * 3 + m]), float(z["od"][i, k * 3 + m]), .7 * math.exp(-max(0.0, u) / .15) if u > 0 else 0.0)
        dot(f, *C0, 11, WHITE); p, r, _ = s.at(i); hm = z["home"][i]; C = COL[z["c"]]; splat(f, p[:, 0], p[:, 1], r, C); m = ~hm; pl = .75 + .25 * math.sin(t * 9)
        if m.any(): disc(f, p[m, 0], p[m, 1], np.full(m.sum(), RB + 1.5), np.full(m.sum(), RB + 4.5), np.full((m.sum(), 3), 255.0), np.full(m.sum(), pl * (.85 if m.sum() < 40 else .55)))


PAIRS = [(170, .4), (175, 3.0), (180, 6.0), (184, 9.5), (188, 13.0), (190, 17.5)]
if __name__ == "__main__": search() if sys.argv[1] == "search" else main(SPEC, sim, Scene, PAIRS, __file__, 489.0)
