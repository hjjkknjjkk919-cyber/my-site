"""s2d06 №14 «Хвост»: насколько длинный этот дракон? Откуда: «MadSat» 1fTAKo-Egzw, 14-я механика, 6:52–7:26 («Can one chain fill the circle?»).
С кадров снято: одна цепь бусин льётся сверху и заполняет круг радужными полосами, счёт 104 → 862. Своё: льётся не цепь, а дракон — голова вошла первой и всё время выбирается наверх, тело с чешуёй и гребнем тянется следом, ждёшь кончик хвоста; счёт — длина в метрах.
python3 s6_tail.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, Fast, Rec, main, near, circle, splat, shape, dot, hue_rgb, W, H

SPEC = dict(tag="s6_tail", ref="MadSat 1fTAKo-Egzw, «Can one chain fill the circle?», 6:52–7:26")
C0 = np.array([1235.0, 540.0]); RI = 486.0; RB = 17.0; L0 = 14.0; N = 1425; M_ = 66.5                                    # узлов в теле; 66 px = 1 метр (длина головы)


@njit(cache=True)
def run(P, V, R, n, m, fed, v, h, sub, it, hits, nh, t0):
    """Верёвка: длина звена, жёсткость на изгиб, витки не проходят друг сквозь друга. n — сколько узлов уже внутри, m — вместе с теми, что ещё в дыре."""
    for q in range(sub):
        t = t0 + q * h; fed += v * h; Q = P[:m].copy(); on = np.ones(m, np.bool_); W_ = np.ones(m); hit = np.zeros(m)
        for i in range(m):
            s = fed - i * 14.0
            if s < 26.0: P[i, 0] = 0.0; P[i, 1] = -486.0 + s; V[i, 0] = 0; V[i, 1] = v; W_[i] = 0.0
            else:
                V[i, 1] += 1500.0 * h
                if i < 7: V[i, 1] -= 5200.0 * h; V[i, 0] += 900.0 * math.sin(t * 2.3) * h            # голова тянется наверх и вертится
                P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        I, J, rm = near(P, R, on, m, .12); k = 0
        for a in range(len(I)):
            if abs(I[a] - J[a]) > 3: I[k] = I[a]; J[k] = J[a]; k += 1
        for z in range(it):
            for a in range(k):
                i, j = I[a], J[a]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = R[i] + R[j]; d2 = dx * dx + dy * dy; w = W_[i] + W_[j]
                if d2 < s * s and w > 0: d = math.sqrt(d2) + 1e-6; e = min(3.0, s - d) / d / w * .9; P[i, 0] -= dx * e * W_[i]; P[i, 1] -= dy * e * W_[i]; P[j, 0] += dx * e * W_[j]; P[j, 1] += dy * e * W_[j]
            for g in (0, 1):
                for i in range(m - 1):                                             # звено: вперёд и назад, чтобы не тянуло в одну сторону
                    a = i if z % 2 == 0 else m - 2 - i; b = a + 1; w = W_[a] + W_[b]
                    if w == 0: continue
                    dx, dy = P[b, 0] - P[a, 0], P[b, 1] - P[a, 1]; d = math.hypot(dx, dy) + 1e-9; e = (d - 14.0) / d / w; P[a, 0] += dx * e * W_[a]; P[a, 1] += dy * e * W_[a]; P[b, 0] -= dx * e * W_[b]; P[b, 1] -= dy * e * W_[b]
            for a in range(m - 2):                                                 # не складывается пополам
                b = a + 2; w = W_[a] + W_[b]
                if w == 0: continue
                dx, dy = P[b, 0] - P[a, 0], P[b, 1] - P[a, 1]; d = math.hypot(dx, dy) + 1e-9
                if d < 26.4: e = (d - 26.4) / d / w * .6; P[a, 0] += dx * e * W_[a]; P[a, 1] += dy * e * W_[a]; P[b, 0] -= dx * e * W_[b]; P[b, 1] -= dy * e * W_[b]
            for i in range(m):
                if W_[i] == 0 or (abs(P[i, 0]) < 22 and P[i, 1] < -440): continue
                d = math.hypot(P[i, 0], P[i, 1])
                if d > 486.0 - R[i]: P[i, 0] *= (486.0 - R[i]) / d; P[i, 1] *= (486.0 - R[i]) / d; hit[i] = 1
        for i in range(m):
            if W_[i] == 0: continue
            vx, vy = (P[i, 0] - Q[i, 0]) / h, (P[i, 1] - Q[i, 1]) / h; dv = math.hypot(vx - V[i, 0], vy - V[i, 1])
            if dv > 330 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, P[i, 0], P[i, 1], dv, i; nh += 1
            f = .9965; V[i, 0] = vx * f; V[i, 1] = vy * f; s = math.hypot(V[i, 0], V[i, 1])
            if s > 1900: V[i, 0] *= 1900 / s; V[i, 1] *= 1900 / s
    return fed, nh


def sim(total=19.2, save=1):
    P = np.zeros((N, 2)); P[:, 1] = -RI - np.arange(N) * L0; V = np.zeros((N, 2)); R = np.full(N, RB); R[:4] = (20, 23, 22, 19); hits = np.zeros((3000000, 5)); nh = 0; rec = Rec(); F = []; Mv = []; Fd = []; full = N * L0; T = np.arange(int(total * FPS)) / FPS; sp = np.interp(T, [0, 1.3, 3.2, 8, 14, total - 3.0, total - 1.4], [430, 520, 900, 1250, 1300, 760, 420]); sp *= (full + 60) / (sp[: int((total - 1.0) * FPS)].sum() / FPS); fed = 60.0; end = 0
    for fi in range(len(T)):
        t = fi / FPS; m = min(N, int((fed + 90) / L0) + 1); F.append(P[:m].astype(np.float32).copy()); Mv.append(m); Fd.append(fed); rec.shot(cnt=round(min(fed, full) / M_)); v = sp[fi] if fed < full + 60 else 0.0; end = end or (fed >= full + 60 and t)
        fed, nh = run(P, V, R, m, m, fed, v, 1 / FPS / 6, 6, 5, hits, nh, t)
    G = np.zeros((len(F), N, 2), np.float32); [G[k].__setitem__(slice(0, len(f)), f) for k, f in enumerate(F)]; X = P[:N]; I, J, _ = near(X, R, np.ones(N, bool), N, 0.0); q = np.abs(I - J) > 3; d = np.hypot(*(X[I[q]] - X[J[q]]).T); s = (R[I[q]] + R[J[q]] - d) / 34
    print("узлов", N, "длина", round(full / M_), "м; хвост вошёл на", round(float(end), 2), "кадров", len(F), "площадь занята", round(float(full * 2 * RB / (math.pi * RI ** 2)), 3), "вдавлено в среднем", round(float(s.mean()), 3), "сильнее всего", round(float(s.max()), 2), "голова в конце", P[0].round())
    if save: rec.save(14, G=G, m_=np.array(Mv), fed=np.array(Fd), hits=hits[:nh], end=end, sp=sp)


class Scene(Fast):
    NO = 14; ROWS = [[("HOW LONG IS", WHITE)], [("THIS DRAGON?", RED)], [("WAIT FOR", WHITE)], [("THE TAIL.", WHITE)]]; LABEL = "LENGTH"; SIZE = 90; EVERY = 2; fmt = staticmethod(lambda v: f"{v} M")

    def setup(s):
        k = np.arange(N); h = (.36 + k / N * 1.62) % 1; c = hue_rgb(h).astype(np.float32); c = c * .90 + 12; b = (k // 2) % 3 == 0; s.C = np.where(b[:, None], c * .66, c).astype(np.float32); s.O = (c * .30).astype(np.float32); s.B = np.minimum(255, c * .55 + 118).astype(np.float32); u = np.clip((N + 3 - k) / 30, .26, 1); s.r = 15.6 * u; s.u = u; s.sp = np.minimum(255, c * .30 + np.array((190, 180, 130))).astype(np.float32)

    def draw(s, f, i, t):
        n = int(s.z["m_"][i]); p = s.z["G"][i][:n].astype(float) + C0; circle(f, C0[0], C0[1], RI, 8.0, np.array(WHITE, float), 1.0); f[0:76, int(C0[0]) - 25:int(C0[0]) + 25] = 0
        d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; m = np.c_[-d[:, 1], d[:, 0]]; o = slice(None, None, -1); k = np.arange(n)[o]; r = s.r[:n]
        splat(f, p[k, 0], p[k, 1], r[k], s.O[k])
        for a in range(5, n, 4): q, w, e, g = p[a], m[a], d[a], s.u[a]; shape(f, [q + w * 8 * g + e * 9, q + w * 22.5 * g + e * 5, q + w * 8 * g - e * 8], s.sp[a])
        splat(f, p[k, 0], p[k, 1], r[k] - 2.2, s.C[k]); q = p - m * (r * .42)[:, None]; splat(f, q[k, 0], q[k, 1], r[k] * .30, s.B[k])
        if n == N: e = p[-1] - p[-4]; e /= np.hypot(*e) + 1e-9; g = np.array([-e[1], e[0]]); o_ = p[-1]; shape(f, [o_ + e * 30, o_ - e * 4 + g * 15, o_ + e * 5, o_ - e * 4 - g * 15], (255, 214, 86), (255, 122, 60))
        c = p[1]; e = p[0] - p[4]; e /= np.hypot(*e) + 1e-9; g = np.array([-e[1], e[0]]); A = lambda a, b: c + e * a + g * b
        for u in (-1, 1): shape(f, [A(-6, 13 * u), A(-20, 25 * u), A(-46, 30 * u), A(-22, 17 * u), A(-16, 9 * u)], (255, 238, 196), (214, 178, 116))
        H_ = [(-24, 14), (-12, 21), (4, 22), (18, 15), (34, 13), (43, 7), (43, -7), (34, -13), (18, -15), (4, -22), (-12, -21), (-24, -14)]; shape(f, [A(a * 1.07, b * 1.10) for a, b in H_], (10, 66, 34)); shape(f, [A(a, b) for a, b in H_], (86, 236, 128), (36, 168, 82)); bl = abs((t * .55) % 1 - .5) > .487
        for u in (-1, 1): dot(f, *A(6, 12.5 * u), 9.2, (10, 66, 34)); dot(f, *A(6, 12.5 * u), 7.6, (255, 232, 70) if not bl else (60, 196, 100)); (None if bl else shape(f, [A(14, 12.5 * u), A(6, 12.5 * u + 2.4), A(-1, 12.5 * u), A(6, 12.5 * u - 2.4)], (18, 12, 26))); dot(f, *A(36, 5.0 * u), 2.4, (10, 66, 34))


PAIRS = [(414, .5), (420, 4.0), (426, 8.0), (432, 12.0), (437, 15.5), (441, 19.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 506.0)
