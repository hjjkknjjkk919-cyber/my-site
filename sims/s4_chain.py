"""s2d04 №18 «Одна искра»: 700 шариков, каждый взрыв бросает искры и греет соседей. Взорвутся ли все? Откуда: «Змея» 9rIpGvxLe84, 6-я механика, 2:11–2:30.
С кадров снято: ≈ 690 шаров r ≈ 0,028 круга лежат вразброс, без тяжести; искра влетает слева; взорвано 29 на 2,4 с, почти гаснет — 50 на 7,3 с, потом лавина: 305 на 12,3 с и все к 17–18 с.
Своё: шарики — разноцветное драже, каждый взрывается салютом своего цвета; физика жара: искра греет, две-три искры — взрыв, соседние взрывы подогревают остальных. Звук — попкорн в кастрюле."""
import math
from multiprocessing import Pool
import numpy as np
from numba import njit
from functools import lru_cache
from s4_fast import *

SPEC = dict(tag="s4_18", ref="scratchpad/scan/sb/9rIpGvxLe84")
N = 700; RB = 13.0; SUB = 4; HIT = .30; FUSE = .12; MS = 900
AIM = np.array([(.28, 1), (1.0, 8), (2.4, 29), (4.6, 39), (7.2, 54), (9.0, 110), (11.0, 230), (13.0, 390), (15.0, 560), (16.6, 660), (17.8, 697), (18.7, 700)], float); STAGE = .75; HEAT = [.50, .70, .06, .08, 2.5, .05, 1.0]      # искра, порог тления, скорость тления, жар взрыва, искр (кроме одной), кастрюля, прибавка искр


@njit(cache=True)
def spread(P, Z):
    for k in range(len(Z)):
        A = np.zeros_like(P)
        for i in range(N):
            for j in range(i + 1, N):
                dx, dy = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1]; d = math.hypot(dx, dy) + 1e-9
                if d < 35.5: w = (1 - d / 35.5) * 9 / d; A[i, 0] += dx * w; A[i, 1] += dy * w; A[j, 0] -= dx * w; A[j, 1] -= dy * w
        for i in range(N):
            P[i, 0] += A[i, 0] + Z[k, i, 0]; P[i, 1] += A[i, 1] + Z[k, i, 1]; h = math.hypot(P[i, 0], P[i, 1])
            if h > RI - RB - 3: P[i, 0] *= (RI - RB - 3) / h; P[i, 1] *= (RI - RB - 3) / h


@lru_cache(2)
def field(seed=18):
    """Шарики вразброс, но не касаются друг друга: случайные точки, раздвинутые отталкиванием."""
    r = np.random.default_rng(seed); a = r.uniform(0, 2 * np.pi, N); q = (RI - RB - 2) * np.sqrt(r.random(N)); P = np.c_[q * np.cos(a), q * np.sin(a)]; spread(P, r.normal(0, .25, (500, N, 2)) * np.linspace(1, 0, 500)[:, None, None]); return P


@njit(cache=True)
def step(P, V, T, U, on, S, ns, C, t0, steps, seed, ev, ne, tk, nt, rP, rT, rU, rO, rS, rn, Q):
    """steps подшагов: шарики — удары и трение, искры — полёт и нагрев. U — сколько осталось до взрыва (−1 — холодный)."""
    np.random.seed(seed); h = 1 / 60 / SUB; cell = 2 * RB + 4; G = int(1000 / cell) + 2; head = np.empty(G * G, np.int64); nxt = np.empty(N, np.int64)
    for q in range(steps):
        t = t0 + q * h; head[:] = -1
        for i in range(N):
            if not on[i]: continue
            P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h; V[i, 0] *= 1 - 1.5 * h; V[i, 1] *= 1 - 1.5 * h; T[i] += h * ((Q[2] if T[i] > Q[1] else -.035 * T[i]) + Q[5] * (ne / N) ** 2); d = math.hypot(P[i, 0], P[i, 1])
            if d > RI - RB:
                ux, uy = P[i, 0] / d, P[i, 1] / d; b = V[i, 0] * ux + V[i, 1] * uy; P[i, 0], P[i, 1] = ux * (RI - RB), uy * (RI - RB)
                if b > 0: V[i, 0] -= 1.7 * b * ux; V[i, 1] -= 1.7 * b * uy
            g = int((P[i, 0] + 500) / cell) + G * int((P[i, 1] + 500) / cell); nxt[i] = head[g]; head[g] = i
        for i in range(N):
            if not on[i]: continue
            gx, gy = int((P[i, 0] + 500) / cell), int((P[i, 1] + 500) / cell)
            for yy in range(max(0, gy - 1), min(G, gy + 2)):
                for xx in range(max(0, gx - 1), min(G, gx + 2)):
                    j = head[xx + G * yy]
                    while j >= 0:
                        if j > i:
                            dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = math.hypot(dx, dy)
                            if 0 < d < 2 * RB:
                                ux, uy = dx / d, dy / d; e = (2 * RB - d) / 2; P[i, 0] -= ux * e; P[i, 1] -= uy * e; P[j, 0] += ux * e; P[j, 1] += uy * e; b = (V[j, 0] - V[i, 0]) * ux + (V[j, 1] - V[i, 1]) * uy
                                if b < 0:
                                    V[i, 0] += .85 * b * ux; V[i, 1] += .85 * b * uy; V[j, 0] -= .85 * b * ux; V[j, 1] -= .85 * b * uy
                                    if b < -45 and nt < len(tk): tk[nt, 0], tk[nt, 1], tk[nt, 2], tk[nt, 3] = t, P[i, 0], P[i, 1], -b; nt += 1
                        j = nxt[j]
        k = 0
        while k < ns:                                                           # искры
            S[k, 0] += S[k, 2] * h; S[k, 1] += S[k, 3] * h; S[k, 2] *= 1 - 1.15 * h; S[k, 3] *= 1 - 1.15 * h; S[k, 4] -= h; x, y = S[k, 0], S[k, 1]; dead = S[k, 4] <= 0; d = math.hypot(x, y)
            if d > RI - 3 and S[k, 6] > 0:
                ux, uy = x / d, y / d; b = S[k, 2] * ux + S[k, 3] * uy
                if b > 0: S[k, 2] -= 1.8 * b * ux; S[k, 3] -= 1.8 * b * uy
            if d < RI - 3: S[k, 6] = 1
            gx, gy = int((x + 500) / cell), int((y + 500) / cell)
            if not dead and S[k, 7] < t:
                for yy in range(max(0, gy - 1), min(G, gy + 2)):
                    for xx in range(max(0, gx - 1), min(G, gx + 2)):
                        j = head[xx + G * yy]
                        while j >= 0 and not dead:
                            if on[j] and (P[j, 0] - x) ** 2 + (P[j, 1] - y) ** 2 < (RB + 2) ** 2: T[j] += S[k, 8]; dead = True; d = math.hypot(S[k, 2], S[k, 3]) + 1e-9; V[j, 0] += S[k, 2] * .06; V[j, 1] += S[k, 3] * .06
                            j = nxt[j]
            if dead: ns -= 1; S[k] = S[ns]
            else: k += 1
        for i in range(N):                                                      # взрывы
            if not on[i]: continue
            if U[i] < 0 and T[i] >= 1: U[i] = FUSE
            if U[i] >= 0:
                U[i] -= h
                if U[i] < 0:
                    on[i] = False; ev[ne, 0], ev[ne, 1], ev[ne, 2], ev[ne, 3] = t, i, P[i, 0], P[i, 1]; ne += 1; K = 14 if ne == 1 else 1 + int(Q[4] + Q[6] * ne / N + np.random.random()); a0 = np.random.random() * 6.283
                    for m in range(K):
                        if ns >= MS: break
                        a = a0 + 6.283 * (m + .7 * np.random.random()) / K; v = 210 + 420 * np.random.random() ** 1.4; S[ns, 0], S[ns, 1], S[ns, 2], S[ns, 3], S[ns, 4], S[ns, 5], S[ns, 6], S[ns, 7], S[ns, 8] = P[i, 0] + math.cos(a) * RB, P[i, 1] + math.sin(a) * RB, v * math.cos(a) + V[i, 0] * .5, v * math.sin(a) + V[i, 1] * .5, .55 + .75 * np.random.random(), i, 1, t + .03, Q[0]; ns += 1
                    for j in range(N):
                        if on[j]:
                            dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = math.hypot(dx, dy)
                            if d < 85: w = 1 - d / 85; T[j] += Q[3] * w; V[j, 0] += dx / (d + 1e-9) * 190 * w; V[j, 1] += dy / (d + 1e-9) * 190 * w
        if (q + 1) % SUB == 0 and len(rP) > 0: f = (q + 1) // SUB - 1; rP[f] = P; rT[f] = T; rU[f] = U; rO[f] = on; rS[f] = S; rn[f, 0] = ns; rn[f, 1] = ne
    return ns, ne, nt


def fresh():
    P = field().copy(); i = int(np.argmin(np.hypot(P[:, 0] + 455, P[:, 1] - 30))); a = np.array([-RI - 330, P[i, 1] - 190.0]); v = (P[i] - a) / np.hypot(*(P[i] - a)); d = np.hypot(*(P[i] - a)) - RB - 2; S = np.zeros((MS + 8, 9)); S[0] = [*a, *(v * d / HIT * 1.19), 9, i, 0, 0, 2.0]; return dict(P=P, V=np.zeros((N, 2)), T=np.zeros(N), U=np.full(N, -1.0), on=np.ones(N, bool), S=S, ns=1, ne=0, nt=0, ev=np.zeros((N + 1, 4)), tk=np.zeros((60000, 4)))


def tape(F): return np.zeros((F, N, 2)), np.zeros((F, N)), np.zeros((F, N)), np.zeros((F, N), bool), np.zeros((F, MS + 8, 9)), np.zeros((F, 2), np.int64)
NO = tape(0)
def go(st, t0, steps, seed, rec=NO): st["ns"], st["ne"], st["nt"] = step(st["P"], st["V"], st["T"], st["U"], st["on"], st["S"], st["ns"], 0, t0, steps, seed, st["ev"], st["ne"], st["tk"], st["nt"], *rec, np.array(HEAT)); return st
copy = lambda st: {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in st.items()}


def grow(a):
    """Ветка: следующий отрезок с другим разлётом искр; оценка — близость к кривой примера, и цепь должна быть жива (есть искры или тлеющие)."""
    st, t0, n, seed = a; s = go(copy(st), t0, n, seed); t = t0 + n / 60 / SUB; want = np.exp(np.interp(t, AIM[:, 0], np.log(AIM[:, 1]))); left = N - s["ne"]; hot = s["on"] & (s["T"] > HEAT[1]); live = s["ns"] + 2 * hot.sum(); c = abs(math.log(max(1, s["ne"]) / want)) * (4 if want < 300 else 9)
    if left and live == 0: c += 100
    if left and t < 7.6: c += .5 * max(0, 3 - hot.sum()) + .04 * max(0, live - 16)
    if left == 0 and t < 17.4: c += 40
    return c, seed, s


def sim(seed=1):
    n = int(STAGE * 60) * SUB; st = fresh(); grow((copy(st), 0.0, 4, 1)); B = [(0.0, [], st)]; w = 0; t = 0.0
    with Pool(4) as p:
        while t < 20.4 and B[0][2]["ne"] < N:
            J = [(b, int(seed) * 100000 + w * 1000 + j) for b in range(len(B)) for j in range(64 // len(B))]; r = p.map(grow, [(B[b][2], t, n, q) for b, q in J], chunksize=2); L = sorted([(B[b][0] * .5 + c, B[b][1] + [q], s) for (b, q), (c, _, s) in zip(J, r)], key=lambda v: v[0]); B = L[:8]; w += 1; t += STAGE; print(f"{t:.2f}: {B[0][2]['ne']}/{np.exp(np.interp(t, AIM[:, 0], np.log(AIM[:, 1]))):.0f} искр {B[0][2]['ns']} ({B[0][0]:.1f})", end=" | ")
    seeds = B[0][1]; print()
    st = fresh(); m = int(STAGE * 60); R = [tape(m) for _ in range(len(seeds) + 2)]
    for w, r in enumerate(R): go(st, w * STAGE, n, seeds[w] if w < len(seeds) else 5, r)
    P, T, U, O, S, c = (np.concatenate([np.concatenate([q[k] for q in R])]) for k in range(6)); end = st["ev"][N - 1, 0] if st["ne"] == N else 0.0; F = int((end + 1.25) * 60) if end else len(P); ms = c[:F, 0]; np.savez(OUT / "s18.npz", cnt=c[:F, 1], pos=P[:F].astype(np.float32), on=O[:F], T=T[:F].astype(np.float32), U=U[:F].astype(np.float32), S=np.concatenate([S[i, :k] for i, k in enumerate(ms)]).astype(np.float32), ms=ms, ev=st["ev"][: st["ne"]], tk=st["tk"][: st["nt"]], done=end); print("кадров", F, "=", round(F / 60, 2), "с; все взорвались на", round(float(end), 2), "| по 2 с:", c[:F:120, 1])


CANDY = np.array([(255, 66, 86), (255, 142, 36), (255, 214, 54), (74, 222, 104), (44, 204, 255), (92, 112, 255), (206, 88, 255)], float)


@njit(cache=True)
def streaks(dst, A, B, W0, C, K):
    """Искры: светящийся хвост от A к B, у головы толще."""
    for i in range(len(A)):
        x0, y0, x1, y1 = A[i, 0], A[i, 1], B[i, 0], B[i, 1]; ex, ey = x1 - x0, y1 - y0; e2 = ex * ex + ey * ey + 1e-9; w = W0[i]; g = 3.2 * w + 4
        for y in range(max(0, int(min(y0, y1) - g)), min(dst.shape[0], int(max(y0, y1) + g) + 1)):
            for x in range(max(0, int(min(x0, x1) - g)), min(dst.shape[1], int(max(x0, x1) + g) + 1)):
                dx, dy = x + .5 - x0, y + .5 - y0; t = cl((dx * ex + dy * ey) / e2); d = math.hypot(dx - t * ex, dy - t * ey); q = w * (.15 + .85 * t); a = cl(q - d + .5) * (.25 + .75 * t) * K[i]; u = (1 - d / g) if d < g else 0.0; u = u * u * .34 * t * K[i]
                if a > 0 or u > 0:
                    for c in range(3): v = C[i, c] + (255 - C[i, c]) * .55 * t; dst[y, x, c] += (v - dst[y, x, c]) * a + C[i, c] * u


class Scene(Fast):
    NO = 18; LABEL = "EXPLODED"; EVERY = 3; ROWS = [[("ONE SPARK.", WHITE)], [("700 BALLS.", WHITE)], [("WHICH ONE", RED)], [("GOES LAST?", WHITE)]]

    def setup(s):
        z = s.z; r = np.random.default_rng(5); s.c = CANDY[r.integers(0, 7, N)]; s.so = np.r_[0, np.cumsum(z["ms"].astype(int))]; s.done = float(z["done"]); s.last(s.done + .05, "ALL 700!"); s.ev = z["ev"]; M = len(s.ev); s.pa = r.uniform(0, 6.283, (M, 11)); s.pv = r.uniform(120, 470, (M, 11)); s.pl = r.uniform(.30, .75, (M, 11)); s.off = True

    def at(s, i): o = s.z["on"][i]; return s.z["pos"][i][o].astype(float) + CC, np.full(o.sum(), RB), np.where(o)[0]

    def draw(s, f, i, t):
        z = s.z; circle(f, CX, CY, RI, 8.0, np.array(WHITE, float)); P, _, j = s.at(i); T, U = z["T"][i][j].astype(float), z["U"][i][j].astype(float); hot = np.clip((T - .15) / .85, 0, 1); fu = np.where(U >= 0, 1 - U / FUSE, 0); smo = np.where(T > HEAT[1], .5 + .5 * np.sin(t * 16 + j), 0) * .35; lim = min(1.0, 40 / max(1, (hot > .2).sum()))
        for k in np.where(hot > .10)[0]: shine(f, P[k, 0], P[k, 1], RB * (2.2 + 1.6 * hot[k] + fu[k]), s.c[j[k]] * .45 + np.array([255, 150, 60]) * .55, (.55 * hot[k] + .9 * fu[k] + smo[k]) * (.35 + .65 * lim))
        w = np.clip(.18 * hot + .45 * fu + .5 * smo, 0, 1)[:, None]; C = s.c[j] * (.80 + .20 * hot[:, None]); splat(f, P[:, 0], P[:, 1], RB * (1 + .30 * fu + .10 * smo), (C + (np.array([255, 244, 214]) - C) * w).astype(np.float32))
        e = s.ev[(s.ev[:, 0] <= t) & (s.ev[:, 0] > t - .80)]; n0 = int(np.searchsorted(s.ev[:, 0], t - .80, "right"))
        for k, (te, q, x, y) in enumerate(e):
            a, c, X, Y = t - te, s.c[int(q)], x + CX, y + CY; big = 1.9 if te == s.done or n0 + k == 0 else 1.0
            if a < .16: v = 1 - a / .16; shine(f, X, Y, (46 + 260 * a) * big, c * .6 + 100, 1.1 * v); dot(f, X, Y, RB * (1.25 + 5 * a) * big ** .5, (c + 255 * 2) / 3, v ** 1.5)
            if a < .34: v = a / .34; q1 = (16 + 62 * v ** .6) * big; dot(f, X, Y, q1, c, .75 * (1 - v) ** 1.4, q1 - 4.5 * (1 - v) - .6)
            m = n0 + k; u = a / s.pl[m]; on = u < 1; d = s.pv[m][on] * big * (1 - np.exp(-4.2 * a)) / 4.2; an = s.pa[m][on]; x1, y1 = X + d * np.cos(an), Y + d * np.sin(an) + 90 * a * a; d0 = s.pv[m][on] * big * (1 - np.exp(-4.2 * max(0, a - .03))) / 4.2; streaks(f, np.c_[X + d0 * np.cos(an), Y + d0 * np.sin(an) + 90 * max(0, a - .03) ** 2], np.c_[x1, y1], 2.3 * (1 - u[on]) + .4, np.repeat(c[None], on.sum(), 0), (1 - u[on]) ** .6)
        S = z["S"][s.so[i]:s.so[i + 1]].astype(float)
        if len(S): g = np.full(len(S), 3.4 if len(S) > 24 else 4.4); g[S[:, 4] > 4] = 8.0; k = np.clip(S[:, 4] / .22, 0, 1); c = np.where((S[:, 4] > 4)[:, None], np.array([[255., 214, 90]]), s.c[S[:, 5].astype(int)]); streaks(f, S[:, :2] + CC - S[:, 2:4] * np.where(S[:, 4:5] > 4, .10, .055), S[:, :2] + CC, g, c, k)
        if t > s.done: a = t - s.done; v = ease(a / .55); _, q, x, y = s.ev[-1]; circle(f, x + CX, y + CY, 30 + (RI * 1.0) * v, 5 * (1 - v) + .5, s.c[int(q)], .8 * (1 - v), .25, 40.0); circle(f, CX, CY, RI, 8.0, np.array([255., 255, 255]), 1.0, .20 + .5 * math.exp(-a / .25), 60.0)


if __name__ == "__main__": main(SPEC, sim, Scene, ((133.4, 2.4), (138.3, 7.3), (143.2, 12.2), (148.2, 17.9)), __file__, 489)
