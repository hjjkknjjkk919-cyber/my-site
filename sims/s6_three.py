"""s2d06 №20 «Три удара»: выдержал два удара, на третьем лопнул на четыре; сколько хлопков, пока не станет чисто? Откуда: Benny Animations y0-jQw4F5VI, 20-я механика, 4:47–5:03 («What happens after 3 hits?»).
С кадров снято: один большой шар в пустом круге без тяжести, после трёх ударов он лопается на мелкие, те — на ещё мельче, счёт растёт лавиной. Своё: на шаре видно, сколько ударов осталось (3, 2, 1 — зелёный, жёлтый, красный), делится на 4, а самые мелкие лопаются насовсем, поэтому в конце круг чист; считаем хлопки: 1 + 4 + 16 + 64 + 256 + 1024 = 1 365.
python3 s6_three.py sim [зерно] | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, Fast, Rec, main, near, circle, dot, chip, disc, splat, text, stamp

SPEC = dict(tag="s6_three", ref="Benny Animations y0-jQw4F5VI, «What happens after 3 hits?», 4:47–5:03")
C0 = np.array([1235.0, 540.0]); RI = 486.0; G = 5; NM = 1365; RAD = [104.0, 66.0, 42.0, 27.0, 17.5, 11.5]
ST = np.array([(255, 62, 80), (255, 200, 50), (58, 214, 128)], np.float32)                      # осталось 1, 2, 3 удара


@njit(cache=True)
def run(P, V, R, on, hp, gen, born, hot, fl, n, t0, h, sub, S, cool, hits, nh, ev, ne, RAD_):
    for q in range(sub):
        t = t0 + q * h
        for i in range(n):
            if on[i]: P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        I, J, rm = near(P, R, on, n, .04); got = np.zeros(n)
        for it in range(3):
            for m in range(len(I)):
                i, j = I[m], J[m]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = R[i] + R[j]; d = math.hypot(dx, dy)
                if d >= s: continue
                x, y = dx / (d + 1e-9), dy / (d + 1e-9); a, b = R[i] ** 2, R[j] ** 2; e = min(s - d, 2.5) / (a + b); P[i, 0] -= x * e * b; P[i, 1] -= y * e * b; P[j, 0] += x * e * a; P[j, 1] += y * e * a
                if it == 0:
                    v = (V[j, 0] - V[i, 0]) * x + (V[j, 1] - V[i, 1]) * y
                    if v < 0: k = 2 * v / (a + b); V[i, 0] += x * k * b; V[i, 1] += y * k * b; V[j, 0] -= x * k * a; V[j, 1] -= y * k * a; got[i] = max(got[i], -v); got[j] = max(got[j], -v)
            for i in range(n):
                if not on[i]: continue
                d = math.hypot(P[i, 0], P[i, 1])
                if d > 486.0 - R[i]:
                    x, y = P[i, 0] / d, P[i, 1] / d; P[i, 0] = x * (486.0 - R[i]); P[i, 1] = y * (486.0 - R[i]); v = V[i, 0] * x + V[i, 1] * y
                    if v > 0: V[i, 0] -= 2 * v * x; V[i, 1] -= 2 * v * y; got[i] = max(got[i], v)
        m = n; al = 0
        for i in range(m): al += on[i]
        for i in range(m):
            if not on[i]: continue
            s = math.hypot(V[i, 0], V[i, 1]) + 1e-9; w = S[gen[i]]
            if gen[i] == 5: w += 150.0 * max(0.0, 1 - al / 400.0) + 300.0 * max(0.0, 1 - al / 26.0)                      # когда остаются последние, они мечутся
            k = 1 + (w / s - 1) * min(1.0, 2.5 * h); V[i, 0] *= k; V[i, 1] *= k
            if got[i] < 40 or t < hot[i]: continue
            hot[i] = t + cool[gen[i]]; hp[i] -= 1; fl[i] = t
            if nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], got[i], gen[i], hp[i]; nh += 1
            if hp[i] > 0: continue
            on[i] = False; ev[ne, 0], ev[ne, 1], ev[ne, 2], ev[ne, 3], ev[ne, 4] = t, P[i, 0], P[i, 1], R[i], gen[i]; ne += 1
            if gen[i] >= 5: continue
            r = RAD_[gen[i] + 1]; a = math.atan2(V[i, 1], V[i, 0]) + math.pi / 4
            for g in range(4):
                b = a + g * math.pi / 2; x, y = math.cos(b), math.sin(b); P[n, 0] = P[i, 0] + x * R[i] * .52; P[n, 1] = P[i, 1] + y * R[i] * .52; z = math.hypot(P[n, 0], P[n, 1])
                if z > 486.0 - r: P[n, 0] *= (486.0 - r) / z; P[n, 1] *= (486.0 - r) / z
                R[n] = r; on[n] = True; gen[n] = gen[i] + 1; hp[n] = 3; hot[n] = t + .16; born[n] = t; fl[n] = -9; V[n, 0] = V[i, 0] * .35 + x * w * 1.1; V[n, 1] = V[i, 1] * .35 + y * w * 1.1; n += 1
    return n, nh, ne


def sim(seed=37, s0=700.0, s1=90.0, c1=1.4, save=1):
    rg = np.random.default_rng(int(seed)); P, V = np.zeros((NM + 4, 2)), np.zeros((NM + 4, 2)); R = np.zeros(NM + 4); on = np.zeros(NM + 4, np.bool_); hp, gen = np.full(NM + 4, 3), np.zeros(NM + 4, np.int64); born, hot, fl = np.zeros(NM + 4), np.full(NM + 4, -9.0), np.full(NM + 4, -9.0); hits, ev = np.zeros((60000, 6)), np.zeros((NM + 8, 5)); nh = ne = 0; S = s0 * (s1 / s0) ** (np.arange(6) / 5); cool = .10 * (c1 / .10) ** (np.arange(6) / 5)
    a = rg.uniform(0, 2 * np.pi); R[0] = RAD[0]; on[0] = True; P[0] = 170 * math.cos(a), 170 * math.sin(a); V[0] = s0 * math.cos(a + .5), s0 * math.sin(a + .5); n = 1; rec = Rec(); L = []; done = 0.0; AL = []
    for fi in range(int(40 * FPS)):
        t = fi / FPS; rec.shot(P[:n] + C0, R[:n], on[:n], cnt=ne); k = np.where(on[:n])[0]; L.append(np.c_[hp[k], t - fl[k], t - born[k], gen[k]].astype(np.float32)); AL.append(len(k)); n, nh, ne = run(P, V, R, on, hp, gen, born, hot, fl, n, t, 1 / FPS / 4, 4, S, cool, hits, nh, ev, ne, np.array(RAD))
        if ne >= NM and not done: done = t
        if done and t > done + .95: break
    e = ev[:ne]; print(int(seed), "хлопков", ne, "чисто в", round(done, 2), "живых больше всего", max(AL), "в", round(int(np.argmax(AL)) / FPS, 1), "поколения начались", [round(float(e[e[:, 4] == g, 0].min()), 1) for g in range(6)], "последние", [round(float(v), 1) for v in e[-5:, 0]]); save and rec.save(20, look=np.concatenate(L), hits=hits[:nh], ev=e, end=done, alive=np.array(AL))
    return done, AL


class Scene(Fast):
    NO = 20; ROWS = [[("3 HITS", WHITE)], [("AND IT POPS", WHITE)], [("INTO 4.", RED)], [("HOW MANY POPS?", WHITE)]]; LABEL = "POPS"; SIZE = 88; EVERY = 2

    def setup(s): s.last(float(s.z["end"]) + .08, "ALL GONE!"); s.num = {(v, g): text(str(v), B.F2, int(RAD[g] * 1.05), (16, 26, 24)) for v in (1, 2, 3) for g in range(4)}; q = np.random.default_rng(3); m = len(s.z["ev"]); s.q = q.uniform(0, 6.28, (m, 10)), q.uniform(.5, 1.3, (m, 10)), q.uniform(-9, 9, (m, 10))

    def draw(s, f, i, t):
        circle(f, C0[0], C0[1], RI, 8.0, np.array(WHITE, float), 1.0); e = s.z["ev"]
        for k in np.where((e[:, 0] <= t) & (e[:, 0] > t - .45))[0]:                   # лопнул: тонкое кольцо и лоскутки
            u = t - e[k, 0]; x, y, r, g = e[k, 1] + C0[0], e[k, 2] + C0[1], e[k, 3], int(e[k, 4]); z = 1 - math.exp(-u / .07); dot(f, x, y, r * (1 + .55 * z), (255, 255, 255), .75 * max(0, 1 - u / .16), r * (1 + .55 * z) - max(1.2, r * .10 * (1 - u / .16))); m = (10, 10, 9, 7, 5, 4)[g]; a, v, w = (q[k][:m] for q in s.q); d = r * (.6 + 1.9 * v * z); chip(f, x + d * np.cos(a), y + d * np.sin(a) + 520 * u * u, a + w * u, np.maximum(2.4, r * .20 * v), np.repeat(ST[:1].astype(float), m, 0), np.full(m, max(0.0, 1 - u / .45)))
        p, r, I = s.at(i); q = s.z["look"][s.off[i]:s.off[i + 1]]
        if not len(p): return
        h = q[:, 0].astype(int); b = np.clip(q[:, 2] / .12, 0, 1); z = np.where(h == 3, .55 + .45 * b * (1 + .35 * (1 - b)), 1.0); k = np.exp(-np.maximum(q[:, 1], 0) / .06)[:, None].astype(np.float32); c = ST[h - 1]; c = c + (255 - c) * k * .75; r = r * z * (1 + .10 * k[:, 0]); splat(f, p[:, 0], p[:, 1], r, c)
        for j in np.where(q[:, 3] < 4)[0]: a = s.num[int(h[j]), int(q[j, 3])]; stamp(f, a, float(p[j, 0]), float(p[j, 1]), float(z[j]), 1.0)


PAIRS = [(287, .3), (289, 3.0), (292, 7.0), (295, 11.0), (298, 14.0), (301, 18.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 506.0)
