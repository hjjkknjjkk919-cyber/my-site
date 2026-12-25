"""s2d06 №2 «Пингвины»: упал в прорубь один — вынырнули двое; выдержит ли льдина. Откуда: «Satisfying Animations» CmA0fLeOTGQ, 2-я механика после заставки, 0:35–0:58 (раскадровка раз в 5 с).
С кадров снято: вид сверху, льдина, 5 прорубей, пингвины скользят без трения и отскакивают от края и друг от друга, 11 → 23 → 90 → 279. Своё: льдина круглая, рисунок, трещины растут вместе с толпой, на 512-м лёд ломается.
python3 s6_penguin.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, OUT, RED, WHITE, Fast, Rec, main, ease, disc, shape, cl, mixp

SPEC = dict(tag="s6_penguin", ref="Satisfying Animations CmA0fLeOTGQ, «Penguins on Ice», 0:35–0:58")
N = 512; C = np.array([1235.0, 532.0]); RI = 474.0; RP = lambda c: 31.0 * c ** -.102; RH = 50.0; V0 = 430.0; SUB = 4                 # RP — пингвины мельчают, пока их становится больше
HOLES = np.array([(0.0, 0.0)] + [(292 * math.cos(math.radians(a)), 292 * math.sin(math.radians(a))) for a in (-90, -18, 54, 126, 198)]) + C


@njit(cache=True)
def slide(P, V, on, z, n, h, cx, cy, RI, RP, v0, hits, nh, t):
    """Скольжение без трения: край льдины и встречные отбивают без потерь; кто в прыжке (z > 0) — ни с кем не сталкивается."""
    for i in range(n):
        if not on[i]: continue
        P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h; dx, dy = P[i, 0] - cx, P[i, 1] - cy; d = math.hypot(dx, dy)
        if d > RI - RP:
            nx, ny = dx / d, dy / d; P[i, 0] = cx + nx * (RI - RP); P[i, 1] = cy + ny * (RI - RP); w = V[i, 0] * nx + V[i, 1] * ny
            if w > 0:
                V[i, 0] -= 2 * w * nx; V[i, 1] -= 2 * w * ny
                if nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, P[i, 0], P[i, 1], w, 1; nh += 1
    for i in range(n):
        if not on[i] or z[i] > 0: continue
        for j in range(i + 1, n):
            if not on[j] or z[j] > 0: continue
            dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]
            if abs(dx) > 2 * RP or abs(dy) > 2 * RP: continue
            d = math.hypot(dx, dy)
            if d < 2 * RP and d > 1e-6:
                nx, ny = dx / d, dy / d; q = (2 * RP - d) * .5; P[i, 0] -= nx * q; P[i, 1] -= ny * q; P[j, 0] += nx * q; P[j, 1] += ny * q; w = (V[i, 0] - V[j, 0]) * nx + (V[i, 1] - V[j, 1]) * ny
                if w > 0:
                    V[i, 0] -= w * nx; V[i, 1] -= w * ny; V[j, 0] += w * nx; V[j, 1] += w * ny
                    if nh < len(hits) and w > 60: hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, P[i, 0], P[i, 1], w, 2; nh += 1
    for i in range(n):
        s = math.hypot(V[i, 0], V[i, 1]) + 1e-9; k = 1 + (v0 / s - 1) * min(1.0, 3 * h); V[i, 0] *= k; V[i, 1] *= k
    return nh


def sim(seed=5, v0=V0, save=1):
    rg = np.random.default_rng(int(seed)); P, V = np.zeros((N + 8, 2)), np.zeros((N + 8, 2)); on = np.zeros(N + 8, np.bool_); z = np.zeros(N + 8); tj = np.full(N + 8, -9.0); tw = np.zeros(N + 8); fall = np.full(N + 8, -9.0); src = np.zeros(N + 8, int); hits = np.zeros((400000, 5)); nh = 0; rec = Rec(); Q = []; busy = np.full(len(HOLES), -9.0); falls, outs = [], []; h = 1 / FPS / SUB; n = 1; cnt = 1; tb = 0.0
    P[0] = HOLES[0] + (-150, -8); V[0] = (v0, 20); on[0] = True; TJ = .34; ang = np.zeros(N + 8); BO = []; cs = 1.0
    for fi in range(int(26 * FPS)):
        t = fi / FPS; v = v0 * float(np.interp(cnt, [1, 12, 60, 512], [1.30, 1.22, 1.10, 1.0])) if not tb else v0; cs += (cnt - cs) * min(1, 4 / FPS); rp = RP(cs)
        for sb in range(SUB):
            ts = t + sb * h; z[:n] = np.where(ts - tj[:n] < TJ, 1.0, 0.0); nh = slide(P, V, on, z, n, h, *C, RI if not tb or ts < tb else 1e5, rp, v, hits, nh, ts)
            if tb: continue
            for i in np.where(on[:n] & (z[:n] == 0) & (ts - tj[:n] > TJ + .05))[0]:
                d = np.hypot(*(HOLES - P[i]).T); k = int(d.argmin())
                if d[k] < RH - 6 and ts - busy[k] > .075 and cnt < N: on[i] = False; busy[k] = ts; fall[i] = ts; src[i] = k; falls.append((ts, *P[i], k, i, *V[i])); Q.append((ts + .30, k, i))
            while Q and Q[0][0] <= ts:
                _, k, i = Q.pop(0); ids = [i] + ([n] if cnt < N else []); a0 = rg.uniform(0, TAU)
                if len(ids) == 2: n += 1; cnt += 1
                for q, j in enumerate(ids):
                    o = [m for m in range(len(HOLES)) if m != k]; g = HOLES[o[int(rg.integers(len(o)))]] - HOLES[k]; a = math.atan2(g[1], g[0]) + rg.normal(0, .16 if cnt < 24 else .6); a = a if q == 0 or cnt > 24 else a0; P[j] = HOLES[k] + np.array([math.cos(a), math.sin(a)]) * 8; V[j] = np.array([math.cos(a), math.sin(a)]) * v * .95; on[j] = True; tj[j] = ts; a0 = a + math.pi * rg.uniform(.6, 1.4)
                outs.append((ts, *HOLES[k], k, len(ids)))
        ang[:n] = np.arctan2(V[:n, 1], V[:n, 0]); ph = np.clip((t - tj[:n]) / TJ, 0, 1); hop = np.where(ph < 1, np.sin(np.pi * ph), 0); sc = np.where(ph < 1, .55 + .45 * np.minimum(1, ph * 2.2), 1.0); vis = on[:n].copy(); F = (~on[:n]) & (t - fall[:n] < .16) & (fall[:n] >= 0); u = np.clip((t - fall[:n]) / .16, 0, 1); sc = np.where(F, 1 - .75 * u, sc); X = P[:n].copy(); X[F] += (HOLES[src[:n][F]] - X[F]) * u[F][:, None]
        rec.shot(X, sc * rp, vis | F, cnt=cnt); I = rec.F[-1][2]; BO.append(np.c_[ang[I], hop[I], (t * 9 + I * 1.7) % TAU].astype(np.float32))
        if fi % 60 == 0 and save: print(f"{t:4.0f} с  пингвинов {cnt}", end=";", flush=True)
        if cnt >= N and not tb and not Q: tb = t + .45
        if tb and t > tb + 1.12: break
        if tb and t >= tb: d = P[:n] - C; r = np.hypot(*d.T)[:, None] + 1e-6; V[:n] += d / r * 26; v0 = 620.0 + 500 * (t - tb)
    c = np.array([q["cnt"] for q in rec.rows]); print(int(seed), "2,4,8,16,32,64,128,256,512 на", [round(float(np.argmax(c >= k)) / FPS, 1) for k in (2, 4, 8, 16, 32, 64, 128, 256, 512)], "лёд сломан на", round(tb, 2))
    if not save: return
    rec.save(2, hits=hits[:nh], falls=np.array(falls), outs=np.array(outs), look=np.concatenate(BO), tb=tb)


TAU = 2 * math.pi


@njit(cache=True)
def birds(dst, P, S, A, H, W_, x0=0.0, y0=0.0):
    """Пингвины сверху, едут на животе головой вперёд: лапы, крылья, спина с бликом, голова, белые щёки, глаза, клюв."""
    c0, c1, og, wh, bl = (26, 30, 48), (74, 84, 118), (255, 146, 30), (246, 250, 255), (8, 8, 16)
    for q in range(len(P)):
        s = S[q] * (1 + .30 * H[q]); ca, sa = math.cos(A[q]), math.sin(A[q]); X, Y = P[q, 0], P[q, 1] - 26 * H[q]; f = .42 + .30 * math.sin(W_[q]); e = 2.4 * s; px = 1.0 / s; cf, sf = math.cos(f), math.sin(f)
        if H[q] > 0:
            for y in range(max(0, int(P[q, 1] - S[q] * 1.3)), min(dst.shape[0], int(P[q, 1] + S[q] * 1.3) + 1)):
                for x in range(max(0, int(P[q, 0] - S[q] * 1.5)), min(dst.shape[1], int(P[q, 0] + S[q] * 1.5) + 1)): d = math.hypot((x + .5 - P[q, 0]) / 1.2, y + .5 - P[q, 1]) - S[q]; mixp(dst, y, x, 60, 96, 140, .45 * cl(.5 - d / 3) * (1 - .4 * H[q]))
        for y in range(max(0, int(Y - e)), min(dst.shape[0], int(Y + e) + 1)):
            for x in range(max(0, int(X - e)), min(dst.shape[1], int(X + e) + 1)):
                dx, dy = (x + .5 - X) / s, (y + .5 - Y) / s; u, w = dx * ca + dy * sa, -dx * sa + dy * ca; v = abs(w)
                if u * u + w * w > 5.6: continue
                el = lambda a, b, ra, rb: cl(.5 - (math.sqrt(((u - a) / ra) ** 2 + ((v - b) / rb) ** 2) - 1) * min(ra, rb) / px)
                a = el(-1.12, .40, .34, .22); mixp(dst, y, x, og[0], og[1], og[2], a)
                fu, fv = u - .15, v - .62; gu, gv = fu * cf - fv * -sf, fu * -sf * -1 * 0 + fv * cf + fu * sf; a = cl(.5 - (math.sqrt(((gu + .30) / .54) ** 2 + ((gv - .10) / .20) ** 2) - 1) * .20 / px); mixp(dst, y, x, c0[0], c0[1], c0[2], a)
                a = el(-.12, 0.0, 1.06, .80); mixp(dst, y, x, c0[0], c0[1], c0[2], a); a = cl(.5 - (math.sqrt(((u + .20) / .62) ** 2 + ((w + .30) / .22) ** 2) - 1) * .22 / px) * .75; mixp(dst, y, x, c1[0], c1[1], c1[2], a)
                a = el(1.36, 0.0, .46, .19); mixp(dst, y, x, og[0], og[1], og[2], a); a = el(.86, 0.0, .60, .60); mixp(dst, y, x, c0[0], c0[1], c0[2], a); a = el(1.00, .34, .27, .20); mixp(dst, y, x, wh[0], wh[1], wh[2], a); a = el(1.08, .33, .11, .10); mixp(dst, y, x, bl[0], bl[1], bl[2], a)


def cell(k, S, ring):
    """Кусок льдины: точки круга, которым ближе всего центр k."""
    q = ring
    for j in range(len(S)):
        if j == k: continue
        m, n = (S[k] + S[j]) / 2, S[j] - S[k]; d = (q - m) @ n; r = []
        for a, b, da, db in zip(q, np.roll(q, -1, 0), d, np.roll(d, -1)):
            if da <= 0: r.append(a)
            if (da < 0) != (db < 0) and da != db: r.append(a + (b - a) * da / (da - db))
        q = np.array(r)
        if len(q) < 3: break
    return q


class Scene(Fast):
    NO = 2; ROWS = [[("1 PENGUIN", RED), ("FALLS IN,", WHITE)], [("2", RED), ("JUMP OUT.", WHITE)], [("WILL THE ICE", WHITE)], [("HOLD?", RED)]]; LABEL = "PENGUINS"; SIZE = 86

    def setup(s):
        z = s.z; s.tb = float(z["tb"]); q = np.random.default_rng(12); a = np.linspace(0, TAU, 120, endpoint=False); s.ring = np.c_[np.cos(a), np.sin(a)] * RI; S = [np.array([0.0, 0.0])]
        while len(S) < 19:
            p = q.uniform(-RI, RI, 2)
            if np.hypot(*p) < RI * .93 and min(np.hypot(*(p - o)) for o in S) > 158 and min(np.hypot(*(p + C - o)) for o in HOLES) > 40: S.append(p)
        s.S = np.array(S); s.cells = [cell(k, s.S, s.ring) for k in range(len(S))]; s.mv = [(p / (np.hypot(*p) + 30) * q.uniform(200, 420), q.uniform(-1.4, 1.4)) for p in s.S]; s.hc = [int(np.hypot(*(s.S - (o - C)).T).argmin()) for o in HOLES]
        E = []                                                                   # трещины — те самые линии, по которым льдина потом и разойдётся: ломаные, растут от прорубей
        for k, c in enumerate(s.cells):
            for a, b in zip(c, np.roll(c, -1, 0)):
                if np.hypot(*a) < RI - 1.5 or np.hypot(*b) < RI - 1.5:
                    m = (a + b) / 2; n = [j for j in range(len(S)) if j != k and abs(np.hypot(*(m - s.S[j])) - np.hypot(*(m - s.S[k]))) < 1e-6]
                    if n and k < n[0]: E.append((a, b) if np.hypot(*a) < np.hypot(*b) else (b, a))
        E.sort(key=lambda e: np.hypot(*((e[0] + e[1]) / 2)) + q.uniform(0, 160)); s.E = E; s.at_ = np.interp(np.arange(len(E)) / len(E), [0, 1], [26, 470]); s.tc = [float(np.searchsorted(z["cnt"], v)) / FPS for v in s.at_]

    def plate(s, f, P, a=1.0):
        P = np.asarray(P); shape(f, P + (0, 17), (104, 150, 194), a=a); shape(f, P, (240, 248, 255), (196, 220, 240), a=a)

    def hole(s, f, x, y, i, t, a=1.0):
        disc(f, *(np.array([v]) for v in (x, y, 0.0, RH + 6)), np.array([[214.0, 232.0, 246.0]]), np.array([a])); disc(f, *(np.array([v]) for v in (x, y, 0.0, RH)), np.array([[92.0, 140.0, 186.0]]), np.array([a])); disc(f, *(np.array([v]) for v in (x, y + 6.0, 0.0, RH - 4)), np.array([[14.0, 26.0, 56.0]]), np.array([a]))

    def draw(s, f, i, t):
        z = s.z; p, r, j = s.at(i); L = z["look"][s.off[i]:s.off[i + 1]].astype(float); u = max(0.0, t - s.tb)
        if not u:
            s.plate(f, s.ring + C)
            for (a, b), t0 in zip(s.E, s.tc):
                k = ease((t - t0) / .30)
                if k > 0: e = np.linspace(0, k, 7)[:, None]; w = np.array([0, 5, -4, 6, -5, 3, 0.0])[:, None]; d = (b - a) / (np.hypot(*(b - a)) + 1e-6); n = np.array([-d[1], d[0]]); q = a + (b - a) * e + n * w + C; g = np.interp(np.searchsorted(z["cnt"], 0) + z["cnt"][i], [26, 512], [1.6, 4.6]); shape(f, np.r_[q + n * g * .5, (q - n * g * .5)[::-1]], (86, 134, 184))
            for x, y in HOLES: s.hole(f, x, y, i, t)
        else:
            for k, (c, (m, w)) in enumerate(zip(s.cells, s.mv)):
                th = w * u; R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]]); o = s.S[k] + m * (u + 1.1 * u * u); q = (c - s.S[k]) * (.985 - .10 * u) @ R.T + o + C; al = 1.0; s.plate(f, q, al)
                for n, h in enumerate(HOLES):
                    if s.hc[n] == k: hx = (h - C - s.S[k]) * (.985 - .10 * u) @ R.T + o + C; s.hole(f, *hx, i, t, al)
        W_ = z["falls"]; O = z["outs"]
        if not u:
            for ts, x, y, *_ in np.r_[W_[(W_[:, 0] <= t) & (W_[:, 0] > t - .34)][:, :3], O[(O[:, 0] <= t) & (O[:, 0] > t - .34)][:, :3]]:
                k = (t - ts) / .34; h = HOLES[int(np.hypot(*(HOLES - (x, y)).T).argmin())]; disc(f, *(np.array([v]) for v in (h[0], h[1] + 4, RH * .88 * k, RH * .88 * k + 4.5 * (1 - k) + .8)), np.array([[196.0, 226.0, 250.0]]), np.array([.9 * (1 - k)]))
        else:                                                                    # разъехались: за каждым пингвином в воде — белый след
            V = np.c_[np.cos(L[:, 0]), np.sin(L[:, 0])]; k = min(1.0, u / .3); disc(f, p[:, 0], p[:, 1], 0 * r, r * 1.55, np.tile([[52.0, 96.0, 150.0]], (len(p), 1)), np.full(len(p), .75 * k)); disc(f, p[:, 0] - V[:, 0] * r * 1.7, p[:, 1] - V[:, 1] * r * 1.7, r * .70, r * .70 + 2.2, np.tile([[150.0, 190.0, 225.0]], (len(p), 1)), np.full(len(p), .55 * k))
        birds(f, p, r, L[:, 0], L[:, 1], L[:, 2])


PAIRS = [(38, .4), (43, 5.0), (48, 9.5), (52, 12.5), (54, 15.0), (55, 17.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 507.0)
