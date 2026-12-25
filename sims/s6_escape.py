"""s2d06 №19 «Кто последний»: 12 бильярдных шаров, одна щель в круге, последний внутри проиграл. Откуда: Benny Animations y0-jQw4F5VI, 19-я механика, 4:30–4:47 («Pick a color: who escapes first?»).
С кадров снято: круг с одной щелью крутится, 12 шаров прыгают внутри, сбежавшие уходят из круга, рядом список по порядку. Своё: шары с номерами, как в бильярде (зрителю проще написать свой номер), вопрос наоборот — кто останется; сбежавший по-настоящему падает мимо круга; в конце дверца захлопывается перед последним.
python3 s6_escape.py sim [зерно] | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, GREY, Fast, Rec, main, dot, shape, text, stamp

SPEC = dict(tag="s6_escape", ref="Benny Animations y0-jQw4F5VI, «Pick a color: who escapes first?», 4:30–4:47")
C0 = np.array([1205.0, 540.0]); RI = 478.0; RB = 38.0; NB = 12; WT = 9.0
COL = [(255, 204, 40), (52, 112, 255), (255, 52, 62), (150, 82, 255), (255, 132, 32), (30, 196, 96), (255, 110, 170), (236, 238, 244), (40, 208, 236), (168, 232, 50), (236, 62, 226), (24, 170, 160)]


@njit(cache=True)
def run(P, V, out, phi, w, half, t0, h, sub, g, hits, nh, order, no, bad):
    n = len(P); RI, RB, WT = 478.0, 38.0, 9.0
    for q in range(sub):
        t = t0 + q * h; phi += w * h
        for i in range(n): V[i, 1] += g * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        for i in range(n):
            for j in range(i + 1, n):
                dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = math.hypot(dx, dy)
                if d < 2 * RB:
                    x, y = dx / (d + 1e-9), dy / (d + 1e-9); e = (2 * RB - d) / 2; P[i, 0] -= x * e; P[i, 1] -= y * e; P[j, 0] += x * e; P[j, 1] += y * e; v = (V[j, 0] - V[i, 0]) * x + (V[j, 1] - V[i, 1]) * y
                    if v < 0:
                        V[i, 0] += x * v; V[i, 1] += y * v; V[j, 0] -= x * v; V[j, 1] -= y * v
                        if nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, (P[i, 0] + P[j, 0]) / 2, (P[i, 1] + P[j, 1]) / 2, -v, 1, i; nh += 1
        for i in range(n):
            r = math.hypot(P[i, 0], P[i, 1])
            if r < RI - RB - 1 and not out[i]: continue
            a = math.atan2(P[i, 1], P[i, 0]) - phi; a -= 2 * math.pi * math.floor((a + math.pi) / (2 * math.pi)); nx = ny = 0.0; dep = 0.0; kind = 0
            if abs(a) >= half:
                if not out[i] and r > RI - RB: nx, ny, dep, kind = -P[i, 0] / r, -P[i, 1] / r, r - RI + RB, 2
                elif out[i] and r < RI + WT + RB: nx, ny, dep, kind = P[i, 0] / r, P[i, 1] / r, RI + WT + RB - r, 4
            else:
                for s in (-1.0, 1.0):
                    b = phi + s * half; ex, ey = (RI + WT / 2) * math.cos(b), (RI + WT / 2) * math.sin(b); dx, dy = P[i, 0] - ex, P[i, 1] - ey; d = math.hypot(dx, dy)
                    if d < RB + WT / 2: nx, ny, dep, kind = dx / d, dy / d, RB + WT / 2 - d, 3
            if kind:
                P[i, 0] += nx * dep; P[i, 1] += ny * dep; v = V[i, 0] * nx + V[i, 1] * ny
                if v < 0:
                    u = -v if kind < 4 else -.45 * v
                    if kind == 2: u = max(u, 330.0)
                    V[i, 0] += nx * (u - v); V[i, 1] += ny * (u - v)
                    if nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], -v, kind, i; nh += 1
            if not out[i] and r > RI + WT / 2 + RB * .55: out[i] = 1; order[no, 0] = t; order[no, 1] = i; no += 1
            if out[i] and r < RI - RB * .8: bad += 1
            s = math.hypot(V[i, 0], V[i, 1])
            if s > 1500: V[i, 0] *= 1500 / s; V[i, 1] *= 1500 / s
        if no >= n - 1: break
    return phi, nh, no, bad


GAPS = [.80, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.2, 3.1]; LAST = 18.9            # сколько примерно ждать следующего побега; весь забег


class World:
    """Состояние опыта: можно скопировать и пробовать дальше с невидимо малой разницей скоростей."""
    def __init__(s, seed, half, w, g, sp):
        rg = np.random.default_rng(seed); a = np.arange(NB) * 2 * np.pi / NB + rg.uniform(0, 1); b = rg.uniform(0, 2 * np.pi, NB); s.P = np.c_[190 * np.cos(a), 190 * np.sin(a) - 60]; s.V = sp * np.c_[np.cos(b), np.sin(b)]; s.out = np.zeros(NB, np.int64); s.phi = rg.uniform(-3, -.4); s.half, s.w, s.g = half, w, g; s.no = s.bad = s.fi = 0; s.end = 0.0; s.order = np.zeros((NB + 1, 2)); s.F, s.H = [], []
    def copy(s): o = object.__new__(World); o.__dict__.update({k: v.copy() if isinstance(v, np.ndarray) else list(v) if isinstance(v, list) else v for k, v in s.__dict__.items()}); return o
    def frame(s):
        s.F.append((s.P.copy(), s.phi, s.half, NB - s.no)); h = np.zeros((400, 6))
        if s.end: s.half = max(.0, s.half - .045)
        s.phi, nh, no, s.bad = run(s.P, s.V, s.out, s.phi, s.w, s.half, s.fi / FPS, 1 / FPS / 8, 8, s.g, h, 0, s.order, s.no, s.bad); s.H.append(h[:nh]); s.fi += 1
        if no >= NB - 1 and not s.end: s.end = float(s.order[no - 1, 0]); no = NB - 1
        got, s.no = no > s.no, min(no, NB - 1); return got


def tense(o, f0):
    """Сколько раз шар задел край щели и не вышел; лежать на краю не считается, это минус."""
    h = np.concatenate(o.H[f0:]); h = h[h[:, 4] == 3]; e = h[h[:, 3] > 60]; return len({(int(i), int(t / .3)) for t, i in e[:, [0, 5]]}) - (3 if (h[:, 3] < 20).sum() > 12 else 0)


def grow(a):
    """Развилки: после каждого побега скорости меняются на доли процента, из сотен продолжений берётся самое напряжённое."""
    seed, half, w, g, sp = a; rg = np.random.default_rng(1000 + seed); st = World(seed, half, w, g, sp); total = 0
    for k, G in enumerate(GAPS):
        best = None; f0 = st.fi; t0 = f0 / FPS; G = (LAST - t0) * G / sum(GAPS[k:]); T = t0 + G; w_ = .50 * G if 0 < k < 10 else .30 if k == 0 else .7
        for q in range(1200):
            o = st.copy(); b = rg.normal(0, 5e-4 * (1 + q / 30), NB) * (q > 0); V = o.V.copy(); o.V = np.c_[V[:, 0] * np.cos(b) - V[:, 1] * np.sin(b), V[:, 0] * np.sin(b) + V[:, 1] * np.cos(b)]; got = False
            while o.fi < (T + w_) * FPS and not got and not o.bad: got = o.frame()
            if not got or o.bad or o.no != k + 1: continue
            e = abs(o.fi / FPS - T)
            if e > w_: continue
            z = tense(o, f0); u = o.copy(); [u.frame() for _ in range(70)]
            if u.bad or (k < 10 and u.no > k + 1): continue
            c = min(z, 4 if k == 10 else 2) * (1.0 if k < 10 else 1.2) - e / G
            if best is None or c > best[0]: best = (c, o)
            if best[0] > (1.75 if k < 10 else 4.3): break
        if best is None: return seed, k, None
        st = best[1]; total += tense(st, f0)
    while st.fi < (st.end + 1.0) * FPS: st.frame()
    return seed, total, st


def sim(seed=1, half=.30, w=1.15, g=820.0, sp=760.0, save=1):
    from multiprocessing import Pool
    with Pool(4) as p: R = p.map(grow, [(int(seed) + k, half, w, g, sp) for k in range(16)], 1)
    for a, b, o in R: print("зерно", a, "задел край щели раз", b, "конец", round(o.end, 2) if o else "не вышло")
    R = [r for r in R if r[2] is not None]; a, b, o = max(R, key=lambda r: r[1]); num = np.random.default_rng(a + 3).permutation(NB); rec = Rec(); [rec.shot(P + C0, np.full(NB, RB), np.ones(NB, bool), cnt=c) for P, _, _, c in o.F]; print("взято зерно", a, "мигов", [round(float(v), 1) for v in o.order[:NB - 1, 0]], "остался", num[int(np.where(o.out == 0)[0][0])] + 1); save and rec.save(19, phi=np.array([q[1] for q in o.F]), half=np.array([q[2] for q in o.F]), order=o.order[:NB - 1], hits=np.concatenate(o.H), end=o.end, num=num)


class Scene(Fast):
    NO = 19; ROWS = [[("PICK A NUMBER.", WHITE)], [("LAST ONE", WHITE)], [("INSIDE", WHITE)], [("LOSES.", RED)]]; LABEL = "STILL INSIDE"; SIZE = 88; EVERY = 1

    def setup(s):
        n = s.z["num"].astype(int); s.num = n; e = float(s.z["end"]); s.left = int(set(range(NB)).difference(s.z["order"][:, 1].astype(int)).pop()); s.last(e + .12, f"{n[s.left] + 1} LOSES!"); s.dig = [text(str(k + 1), B.F2, 38 if k < 9 else 33, (18, 18, 26)) for k in range(NB)]; s.rank = [text(f"{k + 1}{('ST', 'ND', 'RD')[k] if k < 3 else 'TH'}", B.F2, 32, GREY if k < NB - 1 else RED) for k in range(NB)]; s.out = {int(i): float(t) for t, i in s.z["order"]}

    def pool(s, f, x, y, k, z=1.0, a=1.0):
        c = np.array(COL[s.num[k]], float); r = RB * z; dot(f, x, y, r, c * .50, a); dot(f, x, y, r - 2.4 * z, c, a); dot(f, x - .10 * r, y - .13 * r, r * .74, c + (255 - c) * .16, a); dot(f, x, y, r * .56, (250, 250, 252), a); q = s.dig[s.num[k]]; stamp(f, q, float(x), float(y), float(z), float(a)); dot(f, x - .40 * r, y - .56 * r, r * .13, (255, 255, 255), .85 * a)

    def draw(s, f, i, t):
        p, r, I = s.at(i); ph, ha = float(s.z["phi"][i]), float(s.z["half"][i]); end = float(s.z["end"])
        for q in range(16, 0, -1):                                                   # короткий след
            j = i - q
            if j < 0: continue
            pj = s.z["P"][s.off[j]:s.off[j + 1]]
            for k in range(NB): v = np.hypot(*(p[k] - pj[k])); v > 3 and dot(f, pj[k, 0], pj[k, 1], RB * (.86 - .040 * q), COL[s.num[k]], .10 * (1 - q / 17))
        n = 420; b = np.linspace(ph + ha, ph + 2 * math.pi - ha, n); R1, R0 = RI + WT, RI; o = np.r_[np.c_[R1 * np.cos(b), R1 * np.sin(b)], np.c_[R0 * np.cos(b[::-1]), R0 * np.sin(b[::-1])]] + C0; shape(f, o, WHITE)
        if ha > .02: [dot(f, C0[0] + (RI + WT / 2) * math.cos(ph + e * ha), C0[1] + (RI + WT / 2) * math.sin(ph + e * ha), WT * .95, (255, 70, 84)) for e in (-1, 1)]
        for k in range(NB):
            lost = k == s.left and t > end; z = 1 + .16 * math.sin(min(1, (t - end) / .25) * math.pi) if lost else 1.0; s.pool(f, *p[k], k, z)
        for q in range(NB):                                                          # список справа: кто каким вышел
            y = 84 + 83 * q; stamp(f, s.rank[q], 1766.0, float(y), 1.0, .9 if q < NB - 1 else 1.0); dot(f, 1852, y, 34, (54, 58, 70), 1.0, 32)
            if q < len(s.z["order"]):
                T, k = s.z["order"][q]
                if t >= T: e = min(1.0, (t - T) / .16); s.pool(f, 1852.0, float(y), int(k), .86 + .5 * (1 - e) ** 2, e)
            elif t > end + .12: e = min(1.0, (t - end - .12) / .16); s.pool(f, 1852.0, float(y), s.left, .86 + .5 * (1 - e) ** 2, e); dot(f, 1852, y, 41, RED, e, 37)


PAIRS = [(270, .5), (272, 4.0), (275, 8.0), (278, 12.0), (281, 16.0), (284, 19.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 506.0)
