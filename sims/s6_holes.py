"""s2d06 №5 «Две чёрные дыры»: проглотила 1 — выплюнула 2 своего цвета; чей будет круг. Откуда: «Satisfying Animations» CmA0fLeOTGQ, 3-я механика, 0:58–1:36.
С кадров снято: синяя и оранжевая дыры в круге, шары летают вокруг и падают в них, 1 : 1 → 70 : 80 → 1,067 : 1,061, круг забит. Своё: дыры кружат друг вокруг друга, два счёта цветом; когда круг полон, дыры сходятся — победит та, у кого шаров больше, и волна перекрасит весь круг.
python3 s6_holes.py search | sim [зерно] | sheet [сек…] | ref <раскадровка> | check | render"""
import math, sys
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, GREY, Fast, Rec, main, near, push, settle, splat, circle, shine, tally, digits, over, ease, cl, mixp, W, H

SPEC = dict(tag="s6_holes", ref="Satisfying Animations CmA0fLeOTGQ, «Twin Black Holes», 0:58–1:36")
CX, CY, RI = 1235.0, 540.0, 486.0; N = 1000; RH0 = 30.0; BLUE, ORNG = (64, 156, 255), (255, 142, 30)
RB = lambda c: float(np.interp(c, [1, 60, 300, N], [21.0, 17.5, 14.2, 13.6])); RHO = lambda eaten: RH0 + 30.0 * np.minimum(1, eaten / 480) ** .6                          # дыра растёт от съеденного


@njit(cache=True)
def pull(P, V, R, on, n, X, G, tj, own, t, h, sub, it, hits, nh, st, spin, top):
    """Тяга обеих дыр, толпа не проходит сквозь саму себя, белый круг держит."""
    for q in range(sub):
        Q = P[:n].copy(); K = np.zeros(n, np.int64); N_ = np.zeros((n, 2)); W_ = np.ones(n)
        for i in range(n):
            if not on[i]: continue
            for k in range(2):
                dx, dy = X[k, 0] - P[i, 0], X[k, 1] - P[i, 1]; d = math.hypot(dx, dy) + 1e-6; a = G / (d + 70) * (0.0 if t - tj[i] < .42 and own[i] == k else 1.0); V[i, 0] += (dx / d * a - dy / d * a * spin) * h; V[i, 1] += (dy / d * a + dx / d * a * spin) * h
                if d < 240: e = 1 - h * 3.0 * (1 - d / 240); V[i, 0] *= e; V[i, 1] *= e
            P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        low = on[:n].copy()
        for i in range(n): low[i] = low[i] and t - tj[i] > .34
        I, J, rm = near(P, R, low, n, .25)                                     # выплюнутый летит над толпой и садится через треть секунды
        for _ in range(it):
            push(P, R, I, J, 3.0, W_)
            for i in range(n):
                if not on[i]: continue
                dx, dy = P[i, 0] - 1235.0, P[i, 1] - 540.0; d = math.hypot(dx, dy)
                if d > 486.0 - R[i]: P[i, 0] = 1235.0 + dx / d * (486.0 - R[i]); P[i, 1] = 540.0 + dy / d * (486.0 - R[i]); N_[i, 0] = -dx / d; N_[i, 1] = -dy / d; K[i] = 1
        nh = settle(P, V, Q, K, N_, on, st, n, h, .9995, .62, 9.0, 140.0, top, hits, nh, t + q * h, 60.0)
    return nh


def sim(seed=8, G=300000.0, save=1):
    rg = np.random.default_rng(int(seed)); P, V = np.zeros((N + 4, 2)), np.zeros((N + 4, 2)); R = np.zeros(N + 4); on = np.zeros(N + 4, np.bool_); c = np.zeros(N + 4, np.int64); own = np.full(N + 4, -1, np.int64); tj = np.full(N + 4, -9.0); st = np.zeros(N + 4, np.int64); hits = np.zeros((400000, 6)); nh = 0; rec = Rec(); n = 2; P[0] = CX - 185, CY - 130; P[1] = CX + 185, CY + 130; V[0] = -60, 260; V[1] = 60, -260; c[:2] = 0, 1; on[:2] = True; busy = np.full(2, -9.0); Q = []; eat, out = [], []; HX, C_ = [], []; ne = np.zeros(2); full = 0.0; meet = wave = 0.0; win = -1; h = 1 / FPS / 4; cs = 1.0
    for fi in range(int(30 * FPS)):
        t = fi / FPS; a = -2 * math.pi * t / 13.0 + math.pi; rad = 205.0
        if full: u = np.clip((t - full - 3.5) / 1.7, 0, 1); rad = 205 * (1 - u ** 2.2); a -= 5.5 * u ** 2.4; meet = meet or (t if u >= 1 else 0.0)
        X = np.array([[CX + rad * math.cos(a), CY + rad * math.sin(a)], [CX - rad * math.cos(a), CY - rad * math.sin(a)]]); cs += (n - cs) * min(1, 5 / FPS); R[:n] = RB(cs)
        if n > 300: R[:n] = RB(cs) * (.93 + .14 * ((np.arange(n) * .618) % 1))
        nh = pull(P, V, R, on, n, X, G * (1 + n / 260) * (1 if not meet else 0.0), tj, own, t, h, 4, 3, hits, nh, st, .10, 1000.0)
        d = np.hypot(P[:n, None, 0] - X[None, :, 0], P[:n, None, 1] - X[None, :, 1]); k = d.argmin(1); fast = max(0.0, .070 - .0012 * n); RH = RHO(ne)
        if not meet:
            for i in np.argsort(d.min(1)):
                if not on[i] or d[i, k[i]] > RH[k[i]] - .62 * R[i]: continue                 # исчезает, только когда целиком за горизонтом
                if t - busy[k[i]] < fast or (t - tj[i] < .42 and own[i] == k[i]): continue
                busy[k[i]] = t; ne[k[i]] += 1; on[i] = False; eat.append((t, *P[i], k[i], c[i])); Q.append((t + .10, k[i], i))
        while Q and Q[0][0] <= t:
            _, k_, i = Q.pop(0); ids = [i] + ([n] if n < N else [])
            if len(ids) == 2: n += 1
            b = rg.uniform(0, 2 * math.pi)
            for q, j in enumerate(ids): e = b + q * math.pi * rg.uniform(.75, 1.25); v = rg.uniform(520, 940); P[j] = X[k_] + np.array([math.cos(e), math.sin(e)]) * max(3.0, RH[k_] - 1.05 * R[0]); V[j] = np.array([math.cos(e), math.sin(e)]) * v; on[j] = True; tj[j] = t; own[j] = k_; c[j] = k_; R[j] = R[0]
            out.append((t, *X[k_], k_, len(ids), n))
        if n >= N and not full: full = t
        while meet and Q: _, k_, i = Q.pop(0); on[i] = True; P[i] = (CX, CY) + rg.normal(0, 30, 2); tj[i] = t; c[i] = k_
        if meet and win < 0: win = int((c[:n] == 1).sum() * 2 > n); wave = t + .30
        col = c[:n].copy(); m = (c[:n] == 0).sum()
        if wave: rr = 1250 * (t - wave); z = np.hypot(P[:n, 0] - CX, P[:n, 1] - CY) < rr; col[z] = win
        if wave and t >= wave: q = np.hypot(P[:n, 0] - CX, P[:n, 1] - CY); g = np.abs(q - 1250 * (t - wave)) < 24; V[:n][g] += (P[:n][g] - (CX, CY)) / q[g][:, None] * 90
        rec.shot(P[:n], R[:n], on[:n], cnt=n, blue=int((col == 0).sum()), orng=int((col == 1).sum()), hx=X[0, 0], hy=X[0, 1], gx=X[1, 0], gy=X[1, 1], r0=RH[0], r1=RH[1]); C_.append(np.c_[col[on[:n]], (t - tj[:n])[on[:n]]].astype(np.float32))
        if wave and t > wave + 1.25: break
    r = rec.rows; print(int(seed), "2,4,…,512 на", [round(next((i for i, q in enumerate(r) if q["cnt"] >= 2 ** k), -60) / FPS, 1) for k in range(1, 10)], "полон", round(full, 2), "сошлись", round(meet, 2), "синих", int((c[:n] == 0).sum()), "оранжевых", int((c[:n] == 1).sum()), "победил", ("синий", "оранжевый")[win], "кадров", len(r))
    if save: rec.save(5, look=np.concatenate(C_), hits=hits[:nh], eats=np.array(eat), outs=np.array(out), full=full, meet=meet, wave=wave, win=win)


def search():
    for s in range(1, 13): sim(s, save=0)


@njit(cache=True)
def hole(dst, cx, cy, r, c, t, s, k):
    """Чёрная дыра: чёрный круг, яркий ободок и закрученный диск света; k — сколько её ещё видно."""
    R_ = r * 2.9
    for y in range(max(0, int(cy - R_)), min(dst.shape[0], int(cy + R_) + 1)):
        for x in range(max(0, int(cx - R_)), min(dst.shape[1], int(cx + R_) + 1)):
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy)
            if d > R_: continue
            mixp(dst, y, x, 0, 0, 0, cl(r + 3 - d + .5) * k); a = math.atan2(dy, dx); u = (d - r) / (R_ - r)
            if u > 0: w = .5 + .5 * math.sin(2 * a + s * (7.5 * u ** .6) - s * t * 9.0); g = (1 - u) ** 2.4 * (.25 + .75 * w ** 1.5) * .85 * k; mixp(dst, y, x, c[0], c[1], c[2], g)
            e = math.exp(-((d - r) / 2.6) ** 2) * k; mixp(dst, y, x, 255 * .5 + c[0] * .5, 255 * .5 + c[1] * .5, 255 * .5 + c[2] * .5, min(1.0, e))


class Scene(Fast):
    NO = 5; ROWS = [[("EAT ", WHITE), ("1", RED)], [("SPIT OUT ", WHITE), ("2", RED)], [("WHO TAKES", WHITE)], [("THE RING?", WHITE)]]; LABEL = "BLUE VS ORANGE"; SIZE = 86

    def setup(s): s.C = np.array([BLUE, ORNG], np.float32); s.M = float(s.z["meet"]); s.Wv = float(s.z["wave"]); s.win = int(s.z["win"])

    def draw(s, f, i, t):
        z = s.z; p, r, _ = s.at(i); a, b = s.off[i], s.off[i + 1]; q = z["look"][a:b]; c = s.C[q[:, 0].astype(int)]; g = np.random.default_rng(1).random(4096)[z["I"][a:b]]; c = c * (.84 + .16 * g[:, None]).astype(np.float32); k = np.exp(-np.maximum(q[:, 1], 0) / .10)[:, None] * .65; c = c + (255 - c) * k.astype(np.float32); circle(f, CX, CY, RI, 8.0, np.array(WHITE, float), 1.0); X = np.array([[z["hx"][i], z["hy"][i]], [z["gx"][i], z["gy"][i]]])
        if s.M and t > s.M:
            u = t - s.M; w = 1 + .9 * math.exp(-u / .12); splat(f, p[:, 0], p[:, 1], r, c.astype(np.float32)); hole(f, CX, CY, 74.0 * w, s.C[s.win].astype(float), t, 1.0, 1.0)
            if t > s.Wv: e = 1250 * (t - s.Wv); (e < RI) and circle(f, CX, CY, e, 7.0, s.C[s.win].astype(float) * .5 + 127, .75 * (1 - e / RI * .6), .5, 34.0)
        else: [hole(f, *X[j], float(z[f'r{j}'][i]), s.C[j].astype(float), t, (1.0, -1.0)[j], 1.0) for j in (0, 1)]; splat(f, p[:, 0], p[:, 1], r, c.astype(np.float32)); [self_hole(f, *X[j], float(z[f'r{j}'][i]), s.C[j].astype(float)) for j in (0, 1)]

    def panel(s, f, i, t):
        k = ease((t - .10) / .14)
        if k <= 0: return f
        f[:, :s.hx] = f[:, :s.hx] * (1 - s.hm * k) + s.hb * k; j = i - i % 5 if i < s.n - 30 else i; u, v = f"{int(s.z['blue'][j]):,}", f"{int(s.z['orng'][j]):,}"; w = digits("8" * len(u), B.MID).shape[1]      # места постоянные, цифры меняются 12 раз в секунду — иначе строка дрожит
        a = digits(u, B.MID, BLUE); over(f, a, s.hud.x + w - a.shape[1], int(s.hud.cy)); over(f, digits(":", B.MID, GREY), s.hud.x + w + 16, int(s.hud.cy) + 10); over(f, digits(v, B.MID, ORNG), s.hud.x + w + 46, int(s.hud.cy)); return f


@njit(cache=True)
def self_hole(dst, cx, cy, r, c):
    """Горизонт событий поверх толпы: внутрь дыры шар пропадает из виду."""
    for y in range(max(0, int(cy - r - 6)), min(dst.shape[0], int(cy + r + 7))):
        for x in range(max(0, int(cx - r - 6)), min(dst.shape[1], int(cx + r + 7))): d = math.hypot(x + .5 - cx, y + .5 - cy); mixp(dst, y, x, 0, 0, 0, cl(r - d + .5)); e = math.exp(-((d - r) / 2.6) ** 2); mixp(dst, y, x, 127 + c[0] * .5, 127 + c[1] * .5, 127 + c[2] * .5, min(1.0, e))


PAIRS = [(61, .5), (68, 4.0), (75, 7.0), (81, 10.0), (88, 13.0), (93, 16.5)]
if __name__ == "__main__": search() if sys.argv[1] == "search" else main(SPEC, sim, Scene, PAIRS, __file__, 507.0)
