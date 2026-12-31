"""s2d09 «Три башни»: земля трясётся всё быстрее; какая башня упадёт первой? Настоящее: у каждой высоты своя частота, и падает та, чьей частоте попала тряска: сначала высокая (медленная), потом средняя, последней низкая.
Башни — этажи из линий, колонны гнутся (у этажа жёсткость на сдвиг), трение 2–3 %; сломанный этаж складывается, остальное падает само.   python3 s9_quake.py sim | sheet | render"""
import math
import numpy as np
from numba import njit
from s4_fast import near, push
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, W, MX, WHITE, RED, YELLOW, Fast, Rec, Log, main, segs, hues, io, dot, rings, burst, splat, line, say, box, shape

SPEC = dict(tag="s9_quake", idea="три башни разной высоты на землетрясении: у каждой своя частота; слова пользователя «линии»")
TX = (926.0, 1330.0, 1734.0); NF = (17, 10, 5); BW = 150.0; FH = 50.0; GY = 976.0; END = 17.6; YEL = (255, 219, 71); G = 1500.0; NAME = ("TALL", "MIDDLE", "SHORT")
F0, F1, TQ, EX, RIM = .36, 3.6, 20.4, 1.25, 210.0                                                              # частота толчков растёт от F0 до F1 за TQ секунд


@njit(cache=True)
def play(F, nf, kd, bk, amp, tx, sub=16):
    n = 2 * (nf + 1); P = np.zeros((n, 2)); V = np.zeros((n, 2)); O = np.zeros((F, n, 2), np.float32); ok = np.ones(nf, np.bool_); h = 1.0 / 60 / sub; tb = -1.0; fl = -1; ph = 0.0; TB = np.zeros(F); DR = np.zeros((F, nf)); m = 1.0; HT = np.zeros((400, 3)); nh = 0; dn = np.zeros(n, np.bool_)
    for i in range(nf + 1): P[2 * i] = (-BW / 2, -FH * i); P[2 * i + 1] = (BW / 2, -FH * i)
    for f in range(F):
        for q in range(sub):
            t = (f + q / sub) / 60; u = min(1.0, t / TQ); fr = F0 * (F1 / F0) ** u; ph += 2 * math.pi * fr * h; on = min(1.0, t / .5) * (1.0 if t < TQ + 1.2 else max(0.0, 1 - (t - TQ - 1.2) / .6)); X = amp * on * (F0 / fr) ** EX * math.sin(ph); A = np.zeros((n, 2)); A[:, 1] = G * .25 if tb < 0 else G
            bx = X - (P[0, 0] + P[1, 0]) / 2
            for s in range(2): P[s, 0] = X + (s - .5) * BW; P[s, 1] = 0.0; V[s, 0] = bx / h; V[s, 1] = 0.0
            for i in range(nf + 1):
                for z in range(3):
                    if z == 0: a, b, L, k = 2 * i, 2 * i + 1, BW, 9e4
                    elif i < nf: a, b, L, k = 2 * i + z - 1, 2 * i + 2 + z - 1, FH, 9e4 if ok[i] else 0.0
                    else: continue
                    if k == 0: continue
                    dx, dy = P[b, 0] - P[a, 0], P[b, 1] - P[a, 1]; d = math.hypot(dx, dy) + 1e-9; g = k * (d - L) / d + 90.0 * ((V[b, 0] - V[a, 0]) * dx + (V[b, 1] - V[a, 1]) * dy) / (d * d); A[a, 0] += g * dx; A[a, 1] += g * dy; A[b, 0] -= g * dx; A[b, 1] -= g * dy
                if i < nf and ok[i]:                                                      # сдвиг этажа: пружина и трение
                    s = (P[2 * i + 2, 0] + P[2 * i + 3, 0] - P[2 * i, 0] - P[2 * i + 1, 0]) / 2; w = (V[2 * i + 2, 0] + V[2 * i + 3, 0] - V[2 * i, 0] - V[2 * i + 1, 0]) / 2
                    if tb < 0 or i > fl: g = kd * s + 2.1 * w; A[2 * i, 0] += g / 2; A[2 * i + 1, 0] += g / 2; A[2 * i + 2, 0] -= g / 2; A[2 * i + 3, 0] -= g / 2
                    if tb < 0 and abs(s) > bk: tb = t; fl = i; ok[i] = False
            if tb >= 0:                                                                   # остальные этажи не выдерживают удара и ломаются один за другим снизу вверх
                for i in range(nf):
                    if ok[i] and t > tb + .20 + .065 * i: ok[i] = False
            for a in range(2, n):
                V[a, 0] = (V[a, 0] + A[a, 0] / m * h) * .9998; V[a, 1] = (V[a, 1] + A[a, 1] / m * h) * .9998; P[a, 0] += V[a, 0] * h; P[a, 1] += V[a, 1] * h; r = 5.0
                if P[a, 1] > -RIM:                                                        # борта стола держат обломки
                    if P[a, 0] < 794 - tx + X: P[a, 0] = 794 - tx + X; V[a, 0] = abs(V[a, 0]) * .2
                    elif P[a, 0] > 1866 - tx + X: P[a, 0] = 1866 - tx + X; V[a, 0] = -abs(V[a, 0]) * .2
                if P[a, 1] > -r + 4:
                    if not dn[a] and V[a, 1] > 60 and nh < len(HT): HT[nh, 0] = t; HT[nh, 1] = P[a, 0]; HT[nh, 2] = min(1.0, V[a, 1] / 900); nh += 1; dn[a] = True
                    P[a, 1] = -r + 4; V[a, 1] *= -.18; V[a, 0] *= .90
                for b in range(2, a):                                                    # узлы не проходят друг сквозь друга
                    if tb < 0 or b // 2 == a // 2: continue
                    dx, dy = P[a, 0] - P[b, 0], P[a, 1] - P[b, 1]; d = math.hypot(dx, dy)
                    if 1e-6 < d < 11: g = (11 - d) / d / 2; P[a, 0] += dx * g; P[a, 1] += dy * g; P[b, 0] -= dx * g; P[b, 1] -= dy * g; w = ((V[a, 0] - V[b, 0]) * dx + (V[a, 1] - V[b, 1]) * dy) / (d * d); (w < 0) and 0
        O[f] = P; TB[f] = X
        for i in range(nf): DR[f, i] = abs(P[2 * i + 2, 0] + P[2 * i + 3, 0] - P[2 * i, 0] - P[2 * i + 1, 0]) / 2 if ok[i] else 99.0
    return O, TB, DR, tb, fl, HT[:nh]


@njit(cache=True)
def rain(F, OO, KK, nn, X0, room, TB, sub=8, R=6.6):
    """Шары в комнатах всех трёх башен: их толкают стены, полы и потолки; сломалась стена — высыпаются."""
    n = len(X0); P = X0.copy(); V = np.zeros((n, 2)); on = np.ones(n, np.bool_); Rr = np.full(n, R); Wt = np.ones(n); O = np.zeros((F, n, 2), np.float32); h = 1.0 / 60 / sub; HT = np.zeros((9000, 3)); nh = 0; dn = np.zeros(n, np.bool_); S = np.zeros((400, 4))
    for f in range(F):
        g = max(0, f - 1)
        for q in range(sub):
            a = (q + 1.0) / sub; t = (f + q / sub) / 60; X = TB[g] + (TB[f] - TB[g]) * a; X_ = TB[g] + (TB[f] - TB[g]) * (a - 1.0 / sub); m = 0
            for k in range(3):
                for i in range(nn[k] + 1):
                    for z in range(3):
                        if z == 0: b, c = 2 * i, 2 * i + 1
                        elif i < nn[k] and KK[k, f, i]: b, c = 2 * i + z - 1, 2 * i + 1 + z
                        else: continue
                        for u in range(2): S[m, u] = OO[k, g, b, u] + (OO[k, f, b, u] - OO[k, g, b, u]) * a; S[m, 2 + u] = OO[k, g, c, u] + (OO[k, f, c, u] - OO[k, g, c, u]) * a
                        m += 1
            Q = P.copy()
            for i in range(n):
                if on[i]: V[i, 1] += G * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
            I, J, rm = near(P, Rr, on, n)
            for it in range(4):
                push(P, Rr, I, J, 2.0, Wt)
                for i in range(n):
                    if not on[i]: continue
                    for e in range(m):
                        x0, y0, x1, y1 = S[e, 0], S[e, 1], S[e, 2], S[e, 3]; c = R + 3.0
                        if P[i, 0] < min(x0, x1) - c or P[i, 0] > max(x0, x1) + c or P[i, 1] < min(y0, y1) - c or P[i, 1] > max(y0, y1) + c: continue
                        ex, ey = x1 - x0, y1 - y0; u = min(1.0, max(0.0, ((P[i, 0] - x0) * ex + (P[i, 1] - y0) * ey) / (ex * ex + ey * ey + 1e-9))); dx, dy = P[i, 0] - x0 - u * ex, P[i, 1] - y0 - u * ey; d = math.hypot(dx, dy)
                        if 1e-6 < d < c: w = min(2.2, c - d) / d; P[i, 0] += dx * w; P[i, 1] += dy * w
                    if P[i, 1] > GY - RIM and P[i, 1] < GY + 30 and 770 + X < P[i, 0] < 1890 + X: P[i, 0] = min(max(P[i, 0], 790 + R + X), 1870 - R + X)
                    if P[i, 1] > GY + 4 - R and 786 + X < P[i, 0] < 1874 + X and P[i, 1] < GY + 30:
                        P[i, 1] = GY + 4 - R; P[i, 0] = Q[i, 0] + (X - X_) + (P[i, 0] - Q[i, 0] - (X - X_)) * .985
                        if not dn[i] and V[i, 1] > 250:
                            dn[i] = True
                            if nh < len(HT): HT[nh, 0] = t; HT[nh, 1] = P[i, 0]; HT[nh, 2] = min(1.0, V[i, 1] / 1100); nh += 1
            for i in range(n):
                if not on[i]: continue
                V[i, 0] = (P[i, 0] - Q[i, 0]) / h * .997; V[i, 1] = (P[i, 1] - Q[i, 1]) / h * .997; v = math.hypot(V[i, 0], V[i, 1])
                if v > 1300: V[i] *= 1300 / v
                V[i, 1] = max(V[i, 1], -480.0); V[i, 0] = min(max(V[i, 0], -560.0), 560.0)
                if P[i, 1] > 1140: on[i] = False; P[i] = -5000.0
        O[f] = P
    return O, HT[:nh]


def sim(kd=3767.0, bk=15.5, amp=46.0):
    F = int(END * FPS); L = Log(); Z = {}; tbs = []; OO = np.zeros((3, F, 36, 2)); KK = np.zeros((3, F, 17), np.bool_); X0, rm = [], []; fs = lambda t: F0 * (F1 / F0) ** min(1.0, t / TQ)
    for k in range(3):
        O, TB, DR, tb, fl, HT = play(F, NF[k], float(kd), float(bk), float(amp), TX[k]); w = 2 / (2 * math.pi) * math.sqrt(float(kd) / 2) * math.sin(math.pi / 2 / (2 * NF[k] + 1)); print(NAME[k], "своя частота", round(w, 2), "упала", round(tb, 2), "при", round(fs(tb), 2), "этаж", fl, "сдвиг до падения", DR[: int(max(1, tb * 60))].max(1)[::90].round(1)); O[..., 0] += TX[k]; O[..., 1] += GY; Z |= {f"O{k}": O, f"D{k}": DR}; tbs.append(tb if tb > 0 else 99.0); OO[k, :, : 2 * (NF[k] + 1)] = O; KK[k, :, : NF[k]] = DR < 90; X0 += [(TX[k] - 64 + 14.2 * c + 7.1 * (r % 2), GY - FH * i - 12 - 12.4 * r) for i in range(NF[k]) for r in range(2) for c in range(9)]; rm += [i for i in range(NF[k]) for _ in range(18)]; L(tb, 1, TX[k], 1, k); [L(h, 2, TX[k] + x, v, k) for h, x, v in HT]
    s = np.sign(np.diff(TB)); [L(i / 60, 0, MX, 1, fs(i / 60)) for i in range(1, len(s)) if s[i] != s[i - 1] and i / 60 < TQ + 1.5]; BO, HB = rain(F, OO, KK, np.array(NF), np.array(X0, float), np.array(rm), TB); print('шаров', len(X0), 'осталось на столе', int((BO[-1, :, 1] > 0).sum())); [L(h, 3, x, v) for h, x, v in HB]; rec = Rec(); c = np.array([sum(tb <= i / 60 for tb in tbs) for i in range(F)]); per = np.array([round(fs(i / 60) * 60) for i in range(F)]); rec_ = [rec.shot(cnt=int(v)) for v in per]; rec.save(28, TB=TB, tb=np.array(tbs), n=c, ev=L.arr(), BO=BO, rm=np.array(rm), **Z)


class Scene(Fast):
    NO = 28; ROWS = [[("THE EARTHQUAKE GETS", WHITE)], [("FASTER AND FASTER.", YEL)], [("WHICH TOWER", WHITE)], [("FALLS FIRST?", RED)]]; LABEL = "SHAKES PER MINUTE"; SIZE = 70; EVERY = 1

    def setup(s): s.tb = s.z["tb"]; s.last(float(s.tb.max()) + .1, "EACH HAS ITS RHYTHM!"); s.sky = np.zeros((H, W, 3), np.float32); shape(s.sky, [(766, 0), (1894, 0), (1894, GY + 10), (766, GY + 10)], (14, 42, 60), (72, 126, 124)); s.ord = np.argsort(s.tb); s.C = hues(np.r_[tuple(np.repeat(np.linspace(.0, .85, n), 18) for n in NF)]).astype(np.float32)

    def draw(s, f, i, t):
        f += s.sky; X = float(s.z["TB"][i]); G_ = (96, 104, 130); line(f, [(786 + X, GY + 10), (1874 + X, GY + 10)], 12, G_); [line(f, [(x + X, GY - RIM), (x + X, GY + 10)], 8, G_) for x in (786, 1874)]; segs(f, [[x + X, GY + 18, x + X - 22, GY + 46] for x in range(800, 1880, 34)], 4, (62, 68, 92))
        Y = s.z["BO"][i].astype(float); m = Y[:, 1] > -100; splat(f, Y[m, 0], Y[m, 1], np.full(int(m.sum()), 6.6), s.C[m])
        for k in range(3):
            P = s.z[f"O{k}"][i].astype(float); D = s.z[f"D{k}"][i]; n = NF[k]; e = t - float(s.tb[k]); q = np.clip(D / 17.0, 0, 1)[:, None] ** 1.5; q = np.where(D[:, None] > 90, 0, q); C = np.where(q < .5, np.array([[226., 232, 246]]) * (1 - 2 * q) + np.array([[255., 219, 71]]) * 2 * q, np.array([[255., 219, 71]]) * (2 - 2 * q) + np.array([[255., 58, 52]]) * (2 * q - 1)); ok = D < 90
            for z in (0, 1): a, b = P[z:2 * n:2], P[z + 2::2]; segs(f, np.hstack([a, b])[ok], 6, C[ok])
            segs(f, np.hstack([P[0::2], P[1::2]]), 6.5, (226, 232, 246)); splat(f, P[:, 0], P[:, 1], np.full(len(P), 5.6), np.full((len(P), 3), 240.0))
            y = GY - 50 * n - 70 if e < 0 else GY - 50 * n - 70 + (170 + 50 * n - 330) * float(io(e / .5)) if False else 78
            say(f, NAME[k], TX[k], 60, 44, WHITE if e < 0 else RED)
            if e >= 0: j = int(np.flatnonzero(s.ord == k)[0]); say(f, ("FELL 1st", "FELL 2nd", "FELL 3rd")[j], TX[k], 112, 36, YEL, min(1.0, e / .12)); fl = int(np.argmax(s.z[f"D{k}"][min(len(s.z["TB"]) - 1, int(s.tb[k] * FPS) + 1)])); rings(f, TX[k], GY - 50 * fl - 25, e, 150, WHITE, .4, 9); burst(f, TX[k], GY - 50 * fl - 25, e, 7 + k, 24, 520, WHITE, .5, 5)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
