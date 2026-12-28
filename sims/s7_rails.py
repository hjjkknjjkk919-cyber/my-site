"""s2d07 №17 «Две рельсы»: щель между рельсами растёт, каждый шар проваливается ровно там, где щель стала шириной с него, — 8 размеров сортируются сами. Откуда: Physics Dial HDJOnfM6O9c, шары на двух расходящихся рельсах, 3:39–3:54.
Своё: плоский рисунок, скорость растёт до потока, восемь труб заполняются до одного уровня, ни одной ошибки.
python3 s7_rails.py sim | sheet [сек…] | ref | check | render"""
import math, sys
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, GREY, DIM, Fast, Rec, main, say, rings, line, box, dot, circle, shine, streak, hue_rgb, io, splat

SPEC = dict(tag="s7_rails", ref="Physics Dial HDJOnfM6O9c, две расходящиеся рельсы, 3:39–3:54")
K, V0, GR = 8, 640.0, 2600.0; XW = 910.0 + 117 * np.arange(K + 1); HW = 5.0; YT, YB = 300.0, 1006.0; MID = lambda x: 176 + .052 * (np.asarray(x, float) - 760); XR0, XR1 = 742.0, 1786.0
XC = (XW[1:] + XW[:-1]) / 2; TF = np.array([math.sqrt(2 * (YT - 6 - MID(x - 200)) / GR) for x in XC]); XD = XC - V0 * TF; RR = np.linspace(12.0, 42.0, K); GA = np.polyfit(XD, 2 * RR, 1); RR = np.polyval(GA, XD) / 2; gap = lambda x: np.polyval(GA, x)
COL = hue_rgb(np.linspace(.0, .86, K)[::-1]).astype(np.float32); NB = np.array([72, 40, 25, 17, 12, 9, 7, 6])


def feed(seed=17):
    """Очередь: сначала по одному каждого размера от большого к маленькому, потом вперемешку всё чаще; маленьких больше — трубы заполняются ровно."""
    q = np.random.default_rng(seed); first = [7, 0, 4, 2, 6, 1, 5, 3]; left = NB - 1; k = list(first)
    while left.sum():                                                            # два одинаковых подряд не идут: второй догнал бы первого у края трубы
        w = left.astype(float) * (np.arange(K) != k[-1]) * np.where((np.arange(K) == k[-2]) & (np.arange(K) > 0), .0, 1); w = w if w.sum() else left * (np.arange(K) != k[-1]) * 1.0
        if not w.sum(): break
        w[0] *= 1.9 if left[0] > .40 * left.sum() else 1.0; a = int(q.choice(K, p=w / w.sum())); k.append(a); left[a] -= 1
    k = np.array(k); t = [.02]
    for i in range(1, len(k)): u = i / len(k); want = float(np.interp(i, [0, 7, 14, 30, 60, len(k)], [.40, .32, .18, .085, .055, .05])); t.append(t[-1] + max(want, (RR[k[i]] + RR[k[i - 1]] + 5) / V0))
    t = np.array(t); return k, t


@njit(cache=True)
def run(k, T, R, XD, XW, HW, YT, YB, X0, V0, G, n, sub, seedx, out, st, hits, tin):
    m = len(k); h = 1 / (60.0 * sub); P = np.zeros((m, 2)); V = np.zeros((m, 2)); Q = P.copy(); s = np.zeros(m, np.int64); nh = 0; last = np.full(m, -9.0); hop = np.zeros(m)
    for f in range(n * sub):
        t = f * h
        if f % sub == 0: out[f // sub] = P; st[f // sub] = s
        for i in range(m):
            if s[i] == 0 and t >= T[i]: s[i] = 1; P[i, 0] = X0
            if s[i] == 1:
                P[i, 0] += V0 * h; P[i, 1] = 176 + .052 * (P[i, 0] - 760)
                if P[i, 0] >= XD[k[i]]: s[i] = 2; V[i, 0] = V0; V[i, 1] = .052 * V0; tin[i] = t
            if s[i] == 2: Q[i] = P[i]; V[i, 1] += G * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        for it in range(8):
            for i in range(m):
                if s[i] != 2: continue
                for j in range(i):
                    if s[j] == 2 and abs(P[i, 0] - P[j, 0]) < R[k[i]] + R[k[j]]:
                        dx, dy = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1]; r = R[k[i]] + R[k[j]]; d = dx * dx + dy * dy
                        if d < r * r and d > 1e-9:
                            d = math.sqrt(d); q = (r - d) / d; a, b = R[k[i]] ** 2, R[k[j]] ** 2; w = b / (a + b); P[i, 0] += dx * q * w; P[i, 1] += dy * q * w; P[j, 0] -= dx * q * (1 - w); P[j, 1] -= dy * q * (1 - w)
                            if it == 0 and t - last[i] > .06:
                                v = math.hypot(V[i, 0] - V[j, 0], V[i, 1] - V[j, 1])
                                if v > 60 and nh < len(hits): hits[nh, 0] = t; hits[nh, 1] = P[i, 0]; hits[nh, 2] = P[i, 1]; hits[nh, 3] = v; hits[nh, 4] = k[i]; hits[nh, 5] = 1; nh += 1; last[i] = t
                r = R[k[i]]
                for w in range(len(XW)):
                    x = XW[w]
                    if P[i, 1] >= YT:
                        d = P[i, 0] - x; e = r + HW - abs(d)
                        if e > 0:
                            g = 1.0 if d > 0 else -1.0; P[i, 0] += g * e
                            if it == 0 and t - last[i] > .06 and abs(V[i, 0]) > 60 and nh < len(hits): hits[nh, 0] = t; hits[nh, 1] = P[i, 0]; hits[nh, 2] = P[i, 1]; hits[nh, 3] = abs(V[i, 0]); hits[nh, 4] = k[i]; hits[nh, 5] = 2; nh += 1; last[i] = t
                            if it == 0 and V[i, 0] * g < 0: hop[i] = -.42 * V[i, 0]
                    else:
                        dx, dy = P[i, 0] - x, P[i, 1] - YT; d = math.hypot(dx, dy)
                        if d < r + HW: P[i, 0] += dx / d * (r + HW - d); P[i, 1] += dy / d * (r + HW - d)
                e = P[i, 1] + r - YB
                if e > 0:
                    P[i, 1] -= e
                    if it == 0 and t - last[i] > .06 and V[i, 1] > 120 and nh < len(hits): hits[nh, 0] = t; hits[nh, 1] = P[i, 0]; hits[nh, 2] = P[i, 1]; hits[nh, 3] = V[i, 1]; hits[nh, 4] = k[i]; hits[nh, 5] = 3; nh += 1; last[i] = t
        for i in range(m):
            if s[i] == 2:
                vy = V[i, 1]; V[i, 0] = (P[i, 0] - Q[i, 0]) / h * .9995; V[i, 1] = (P[i, 1] - Q[i, 1]) / h * .9995
                if hop[i] != 0: V[i, 0] = hop[i]; hop[i] = 0
                if vy > 260 and V[i, 1] < vy * .5 and P[i, 1] + R[k[i]] > YB - 2: V[i, 1] = -.34 * vy
                q = math.hypot(V[i, 0], V[i, 1])
                if q > 2200: V[i, 0] *= 2200 / q; V[i, 1] *= 2200 / q
    return nh


def play(seed=17):
    k, T = feed(seed); n = int((T[-1] + 2.7) * FPS); sub = 8; m = len(k); out = np.zeros((n, m, 2)); st = np.zeros((n, m), np.int64); hits = np.zeros((60000, 6)); tin = np.full(m, 99.0); nh = run(k, T, RR, XD, XW, HW, YT, YB, XR0 + 2, V0, GR, n, sub, 0, out, st, hits, tin); return k, T, out, st, hits[:nh], tin


def sim(seed=17):
    k, T, out, st, hits, tin = play(int(seed)); n, m = st.shape; x = out[-1]; ok = np.array([XW[k[i]] < x[i, 0] < XW[k[i] + 1] for i in range(m)]); land = np.array([np.argmax(out[:, i, 1] > YT + 40) / FPS for i in range(m)]); rec = Rec(); [rec.shot(cnt=int((land <= i / FPS).sum())) for i in range(n)]; lv = [round(float(YB - (out[-1, k == q, 1] - RR[q]).min())) for q in range(K)]
    rec.save(17, X=out.astype(np.float32), st=st.astype(np.int8), k=k, T=T, tin=tin, land=land, hits=hits, end=float(land.max())); print("шаров", m, "ошибок", int((~ok).sum()), "последний в трубе", round(float(land.max()), 2), "уровни", lv, "радиусы", RR.round(1).tolist(), "последний пуск", round(float(T[-1]), 2), "ударов", len(hits))


BACK = .62                                                                       # через сколько свет бежит обратно


class Scene(Fast):
    NO = 17; ROWS = [[("THE GAP GROWS.", WHITE)], [("8 SIZES ROLL.", WHITE)], [("HOW MANY", WHITE)], [("MISTAKES?", RED)]]; LABEL = "BALLS SORTED"; SIZE = 84; EVERY = 3

    def setup(s): s.stop = float(s.z["end"]); s.last(s.stop, "0 MISTAKES!"); s.kk = s.z["k"].astype(int)

    def draw(s, f, i, t):
        X, st, k, tin, land = s.z["X"][i].astype(float), s.z["st"][i], s.kk, s.z["tin"], s.z["land"]; glowk = np.zeros(K)
        for q in range(K): e = t - land[k == q]; e = e[e >= 0]; glowk[q] = max(0.0, 1 - e.min() / .22) if len(e) else 0
        for q in range(K):                                                       # трубы: стекло и донышко своего цвета
            c = COL[q].astype(float); box(f, XC[q], (YT + YB) / 2, 117 / 2 - HW, (YB - YT) / 2, 6, c, None, .055 + .10 * glowk[q]); box(f, XC[q], YB + 9, 117 / 2 - 3, 7, 5, c * .95, c * .55, 1.0)
        for x in XW: box(f, x, (YT + YB) / 2 + 4, 2.6, (YB - YT) / 2 + 6, 2.6, (228, 234, 246), (150, 160, 182), .92)
        for x in XW[:-1]: box(f, x + 14, (YT + YB) / 2 + 20, 2.0, (YB - YT) / 2 - 50, 2, WHITE, None, .10)
        a = np.array([XR0, XR1]); y = MID(a); g = gap(a) / 2
        for sg in (-1, 1): P = np.c_[a, y + sg * (g + 5)]; line(f, P, 11, (126, 92, 34)); line(f, P + (0, -1.2), 7.5, (244, 198, 92)); line(f, P + (0, -3), 2.2, (255, 240, 196))
        for q in range(K):                                                       # отметки: где щель равна шару
            x = XD[q]; h = gap(x) / 2 + 17; c = COL[q].astype(float); e = t - tin[k == q]; e = e[e >= 0]; u = float(e.min()) if len(e) else 9.0; b = max(0.0, 1 - u / .25); dot(f, x, MID(x) - h - 6, 5 + 3 * b, c); dot(f, x, MID(x) + h + 6, 5 + 3 * b, c); u < .3 and rings(f, x, MID(x), u, RR[q] + 26, c, .30, 5)
        fall = np.flatnonzero((st == 2) & (t - tin < 1.0))
        for j in fall:
            v = s.z["X"][max(0, i - 5):i + 1, j].astype(float); w = s.z["st"][max(0, i - 5):i + 1, j] == 2; v = v[w]
            if len(v) > 1 and np.hypot(*(v[-1] - v[0])) > 24: streak(f, v, RR[k[j]] * .9, COL[k[j]].astype(float), .38)
        for j in np.flatnonzero(st == 1): x = X[j, 0]; b = max(XR0, x - 74); line(f, np.array([[b, MID(b)], [x + .01, MID(x)]]), 1.7 * RR[k[j]], COL[k[j]].astype(float), .34, w0=3, a0=0.0)
        o = np.flatnonzero(st == 2); splat(f, X[o, 0], X[o, 1], RR[k[o]], COL[k[o]]); o = np.flatnonzero(st == 1); splat(f, X[o, 0], X[o, 1], RR[k[o]], COL[k[o]])
        box(f, XR0 - 6, MID(XR0) + 0, 34, 58, 12, (92, 100, 122), (48, 54, 70), 1.0, 3, (170, 180, 204)); box(f, XR0 + 30, MID(XR0), 9, 66, 5, (176, 186, 208), (96, 104, 126))      # труба-подача
        for q in range(K):
            n = int((land[k == q] <= t).sum())
            if n: e = t - np.sort(land[k == q])[n - 1]; say(f, str(n), XC[q], YB + 42, 34 + 8 * max(0.0, 1 - e / .15), COL[q].astype(int), 1)
        if t > s.stop:
            u = t - s.stop
            for q in range(K):
                for e in (u - .05 * q, u - BACK - .06 * (K - 1 - q)): 0 < e < .6 and shine(f, XC[q], (YT + YB) / 2 + 120, 190.0, COL[q].astype(float), .55 * (1 - e / .6))      # свет по трубам туда и обратно


PAIRS = [(0, .9), (0, 3.4), (0, 8.0), (0, 12.0), (0, 16.6)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
