"""s2d07 №19 «Луна ближе»: Луна из 1 200 шаров держится своей тяжестью и понемногу спускается к Земле — где её разорвёт? Откуда: Neon Clash VExo1T82HAM, «How close can a moon get?», 4:45–4:59.
Своё: километры настоящие (радиус Земли 6 371 км), Луна рвётся сама, когда притяжение Земли сильнее её собственного; раскалённые обломки остывают и смыкаются в кольцо.
python3 s7_moon.py sim | sheet [сек…] | ref | check | render"""
import math, sys
import numpy as np
from numba import njit, prange
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, GREY, DIM, Fast, Rec, main, say, rings, burst, line, dot, circle, shine, hue_rgb, io, shape, disc

SPEC = dict(tag="s7_moon", ref="Neon Clash VExo1T82HAM, как близко может подойти луна, 4:45–4:59")
CX, CY, RP = 1318.0, 540.0, 118.0; M, RB = 1200, 1.9; RM = RB * math.sqrt(M / .84); GM = 1.62e8; D0 = 520.0; KM = 6371 / RP; END = 17.1; A0 = -2.35; Z = .80                       # Z — масштаб рисунка: внешнее кольцо помещается в кадр


@njit(cache=True, parallel=True, fastmath=True)
def pull(P, on, A, gm, e2):
    """Притяжение шаров друг к другу."""
    n = len(P)
    for i in prange(n):
        ax = 0.0; ay = 0.0
        if on[i]:
            for j in range(n): dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = dx * dx + dy * dy + e2; w = on[j] / (d * math.sqrt(d)); ax += dx * w; ay += dy * w
        A[i, 0] = ax * gm; A[i, 1] = ay * gm


@njit(cache=True)
def contact(P, on, R_, r, it):
    n = len(P); c = 2 * r; x0, y0 = P[:, 0].min() - c, P[:, 1].min() - c; nx, ny = int((P[:, 0].max() - x0) / c) + 3, int((P[:, 1].max() - y0) / c) + 3; head = np.full(nx * ny, -1); nxt = np.full(n, -1); I = np.empty(n * 10, np.int64); J = np.empty(n * 10, np.int64); m = 0
    for i in range(n):
        if on[i]: g = int((P[i, 0] - x0) / c) + nx * int((P[i, 1] - y0) / c); nxt[i] = head[g]; head[g] = i
    for i in range(n):
        if not on[i]: continue
        a, b = int((P[i, 0] - x0) / c), int((P[i, 1] - y0) / c)
        for v in range(max(0, b - 1), min(ny, b + 2)):
            for u in range(max(0, a - 1), min(nx, a + 2)):
                j = head[u + nx * v]
                while j >= 0:
                    if j > i and (P[i, 0] - P[j, 0]) ** 2 + (P[i, 1] - P[j, 1]) ** 2 < 1.1 * c * c and m < len(I): I[m] = i; J[m] = j; m += 1
                    j = nxt[j]
    for _ in range(it):
        for q in range(m):
            i, j = I[q], J[q]; dx, dy = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1]; d = dx * dx + dy * dy
            e = R_[i] + R_[j]
            if d < e * e and d > 1e-9: d = math.sqrt(d); w = .5 * (e - d) / d; P[i, 0] += dx * w; P[i, 1] += dy * w; P[j, 0] -= dx * w; P[j, 1] -= dy * w


def pack(gm, seed=5):
    """Луна — рыхлая куча шаров чуть разного размера: сама собралась своей тяжестью, поэтому рвётся струями, а не по прямой трещине."""
    q = np.random.default_rng(seed); R_ = RB * q.uniform(.80, 1.18, M); a = q.uniform(0, 6.2832, M); r = RM * 1.25 * np.sqrt(q.uniform(0, 1, M)); P = np.c_[r * np.cos(a), r * np.sin(a)]; on = np.ones(M); A = np.zeros((M, 2)); V = np.zeros((M, 2)); h = 1 / 240
    for k in range(900): pull(P, on, A, gm, 9.0); Q = P.copy(); V = (V + A * h) * .985; P += V * h; contact(P, on, R_, 1.18 * RB, 5); V = (P - Q) / h
    return P - P.mean(0), R_


def play(gs=1400.0, decay=.0240, late=1.0, calm=1.1, fade=1.2, sub=6, secs=END, seed=0):
    gm = gs * RM * RM / M; P0, R_ = pack(gm); h = 1 / (60.0 * sub); w = math.sqrt(GM / D0 ** 3); c = np.array([math.cos(A0), math.sin(A0)]) * D0; P = P0 + c; V = np.tile([[-c[1] * w, c[0] * w]], (M, 1)); gm0 = gm; on = np.ones(M); A = np.zeros((M, 2)); n = int(secs * FPS); out = np.zeros((n, M, 2), np.float32); ON = np.zeros((n, M), bool); hits = []; brk = None; core = c.copy(); dist = np.zeros(n); off = np.zeros(n)
    for f in range(n):
        out[f] = P; ON[f] = on > 0; d = np.hypot(*(P - core).T); k = d < 1.4 * RM
        for _ in range(3): core = np.median(P[k & (on > 0)], 0) if (k & (on > 0)).sum() > 20 else core; k = np.hypot(*(P - core).T) < 1.4 * RM
        off[f] = float((np.hypot(*(P - core).T)[on > 0] > 1.45 * RM).mean()); dist[f] = math.hypot(*core)
        if brk is None and off[f] > .035: brk = f
        if brk is not None: gm = gm0 * max(0.0, 1 - (f - brk) / 60 / fade)                 # расплавленная куча себя больше не держит
        for s in range(sub):
            pull(P, on, A, gm, 9.0); r = np.hypot(*P.T); A -= P * (GM / r ** 3)[:, None]
            if off[f] < .55: A -= V * (decay if brk is None else decay * late)
            if brk is not None: e = P / r[:, None]; V -= e * ((V * e).sum(1) * (np.hypot(*(P - core).T) > 1.45 * RM) * calm * h)[:, None]              # обломки трутся друг о друга: орбиты понемногу скругляются, момент вращения сохраняется
            Q = P.copy(); V += A * h; P += V * h; contact(P, on, R_, 1.18 * RB, 4); V = (P - Q) / h; r = np.hypot(*P.T); g = np.flatnonzero((on > 0) & (r < RP + RB))
            for i in g: hits.append((f / FPS + s * h, P[i, 0], P[i, 1], float(np.hypot(*V[i])))); on[i] = 0; P[i] = P[i] / r[i] * 3000; V[i] = 0
    global LASTR; LASTR = R_; return P0, out, ON, np.array(hits).reshape(-1, 4), brk, dist, off


def sim(gs=1400.0, decay=.0240):
    P0, out, ON, hits, brk, dist, off = play(gs, decay); n = len(out); b = n - 1 if brk is None else brk; d = np.minimum.accumulate(dist); d[b:] = d[b]; rec = Rec(); [rec.shot(cnt=round(d[i] * KM / 10) * 10) for i in range(n)]; cov = []
    for f in range(0, n, 60): p = out[f][ON[f]]; a = np.sort(np.arctan2(p[:, 1], p[:, 0])); cov.append(round(float(np.degrees(np.diff(np.r_[a, a[0] + 2 * np.pi]).max()))))
    far = np.hypot(*(out - np.array([np.median(out[f][ON[f]], 0) for f in range(n)])[:, None]).transpose(2, 0, 1)); rec.save(19, R0=LASTR, X=out, on=ON, P0=P0, hits=hits, brk=b / FPS, off=off, dist=dist); print("рвётся на", round(b / FPS, 2), "с, расстояние", round(d[b] * KM), "км =", round(d[b] / RP, 2), "радиуса; дыра в кольце по секундам, °", cov, "упало на Землю", len(hits), "расстояние по секундам", dist[::60].round().astype(int).tolist())


LAND = [[(-168, 66), (-160, 71), (-140, 70), (-128, 70), (-115, 68), (-95, 68), (-85, 70), (-82, 63), (-87, 64), (-94, 59), (-88, 56.5), (-82, 55), (-80, 51.5), (-78, 55), (-77, 60), (-73, 62), (-70, 60), (-65, 59), (-57, 53), (-60, 48), (-66, 44.5), (-70, 42), (-74, 40), (-76, 35), (-81, 31), (-80, 25.5), (-82.5, 28), (-84, 30), (-90, 29.5), (-97, 27.5), (-97.5, 22), (-95, 18.5), (-91, 18.5), (-90, 21), (-87, 21.3), (-88.5, 16), (-83.5, 15), (-83.5, 10.5), (-79.5, 9), (-77.5, 8), (-81, 7.5), (-85.5, 10), (-94, 16), (-105, 20), (-109, 25), (-113, 31), (-114.8, 31), (-110, 23), (-115, 28), (-117, 32.5), (-121, 35), (-124, 40), (-124, 47), (-130, 54), (-138, 59), (-150, 60), (-158, 57), (-165, 61)],
        [(-77.5, 8), (-72, 12), (-62, 10.5), (-52, 5), (-50, 0), (-35, -6), (-39, -15), (-48, -26), (-57, -36), (-65, -42), (-68, -52), (-74, -52), (-73, -38), (-70, -18), (-81, -5)],
        [(-45, 60), (-53, 67), (-58, 75), (-68, 78), (-35, 83), (-20, 78), (-25, 70)], [(-85, 22), (-75, 20), (-77, 20.5), (-83, 23)], [(-74, 20), (-68, 18.5), (-72, 18)], [(-17, 15), (-16, 24), (-9, 32), (0, 36), (0, 5), (-8, 4.5)], [(-9, 37), (-9, 43), (0, 44), (0, 37)], [(-80, 73), (-90, 76), (-75, 78), (-65, 70), (-72, 68)], [(-120, 71), (-115, 73), (-105, 73), (-105, 69), (-115, 69)]]


def earth(k=3):
    """Земля плоским рисунком: океан, Америка, льды, тонкая кромка воздуха. → RGBA с умноженной прозрачностью и слой облаков."""
    import cv2
    RP = globals()['RP'] * Z; n = int((2 * RP + 8) * k); c = n / 2; im = np.zeros((n, n, 3), np.float32); yy, xx = np.mgrid[:n, :n]; r = np.hypot(xx + .5 - c, yy + .5 - c) / (RP * k); im[:] = (30, 104, 206); im[r > .80] = (22, 84, 180); la, lo = math.radians(20), math.radians(-84)
    def proj(P):
        P = np.array(P, float); Q = np.vstack([np.linspace(a, b, 12, endpoint=False) for a, b in zip(P, np.roll(P, -1, 0))]); f, l = np.radians(Q[:, 1]), np.radians(Q[:, 0]) - lo; z = math.sin(la) * np.sin(f) + math.cos(la) * np.cos(f) * np.cos(l); x = np.cos(f) * np.sin(l); y = math.cos(la) * np.sin(f) - math.sin(la) * np.cos(f) * np.cos(l); h = np.hypot(x, y); w = np.where(z < 0, 1.02 / np.maximum(h, 1e-6), 1.0); return np.c_[c + x * w * RP * k, c - y * w * RP * k]
    for i, P in enumerate(LAND):
        q = proj(P); q = np.round(q * 16).astype(np.int32); cv2.fillPoly(im, [q + (0, 48)], (18, 74, 160), cv2.LINE_AA, 4); cv2.fillPoly(im, [q], (232, 240, 248) if i == 2 else (74, 176, 96), cv2.LINE_AA, 4)
    q = np.random.default_rng(4)
    for P, col, m, rr in ((LAND[0], (118, 196, 104), 26, .07), (LAND[1], (56, 150, 82), 16, .06), (LAND[0], (206, 190, 122), 7, .05)):       # пятна лесов и степей
        A = proj(P); lo_, hi = A.min(0), A.max(0)
        for _ in range(m):
            p = q.uniform(lo_, hi) if col[0] < 200 else proj([(-106, 35)] * 3)[0] + q.normal(0, .06 * RP * k, 2)
            if cv2.pointPolygonTest(A.astype(np.float32), (float(p[0]), float(p[1])), True) > rr * RP * k * .75: cv2.ellipse(im, (int(p[0]), int(p[1])), (int(rr * RP * k * q.uniform(.6, 1.3)), int(rr * RP * k * q.uniform(.4, .8))), q.uniform(0, 180), 0, 360, col, -1, cv2.LINE_AA)
    sh = np.clip((((xx - c) * .66 + (yy - c) * .75) / (RP * k) - .34) / .02, 0, 1); im *= (1 - .30 * sh)[..., None]; m = np.clip((1 - r) * RP * k + .5, 0, 1)[..., None]; im = im * m + np.array([150, 214, 255.0]) * (1 - m); a = np.clip((1.022 - r) * RP * k + .5, 0, 1); q2 = np.dstack([im / 255 * a[..., None], a]).astype(np.float32); s = n // k; out = cv2.resize(q2, (s, s), interpolation=cv2.INTER_AREA)
    cl = np.zeros((n, 2 * n), np.float32)
    for _ in range(17):
        x, y, L = q.uniform(0, 2 * n), c + q.uniform(-.85, .85) * RP * k, q.uniform(.18, .5) * RP * k
        for j in range(4): cv2.line(cl, (int(x + j * L * .16), int(y + (j % 2) * .055 * RP * k)), (int(x + L * q.uniform(.6, 1) + j * L * .16), int(y + (j % 2) * .055 * RP * k)), 1.0, int(.05 * RP * k), cv2.LINE_AA)
    return out, cv2.resize(cl, (2 * s, s), interpolation=cv2.INTER_AREA)


@njit(cache=True)
def grains(f, X, Y, U, V, C_, K, S):
    """Обломки с размытием по движению: каждый шар размазан по пути за полкадра."""
    for i in range(len(X)):
        r = S[i]; L = math.hypot(U[i], V[i]); n = 1 + int(L / 1.3)
        for q in range(n):
            e = q / max(1, n - 1) if n > 1 else 0.0; x, y = X[i] - U[i] * e, Y[i] - V[i] * e; a = (1 - .82 * e) if n > 1 else 1.0
            for py in range(max(0, int(y - r - 1)), min(f.shape[0], int(y + r + 2))):
                for px in range(max(0, int(x - r - 1)), min(f.shape[1], int(x + r + 2))):
                    v = r - math.hypot(px + .5 - x, py + .5 - y) + .5; v = (0.0 if v < 0 else 1.0 if v > 1 else v) * a
                    if v > 0:
                        for c in range(3): f[py, px, c] += (C_[i, c] - f[py, px, c]) * v


class Scene(Fast):
    NO = 19; ROWS = [[("THE MOON", WHITE)], [("COMES CLOSER.", WHITE)], [("WHEN WILL", WHITE)], [("IT BREAK?", RED)]]; LABEL = "DISTANCE, KM"; SIZE = 84; EVERY = 3

    def setup(s):
        z = s.z; X, ON = z["X"].astype(np.float32), z["on"]; n = len(X); s.b = float(z["brk"]); s.last(s.b + .04, "TORN APART!"); s.E, s.cl = earth(); q = np.random.default_rng(9); s.stars = np.c_[q.uniform(760, 1910, 90), q.uniform(8, 1072, 90), q.uniform(.6, 1.5, 90), q.uniform(.15, .55, 90), q.uniform(0, 6.28, 90)]
        P0 = z["P0"]; g = np.zeros(M); w = [(-24, -20, 24), (6, -30, 17), (22, -6, 19), (-6, 10, 15), (-34, 12, 12), (30, 26, 9)]
        for x, y, r in w: g = np.maximum(g, np.clip((r - np.hypot(P0[:, 0] - x, P0[:, 1] - y)) / 5 + .5, 0, 1))
        crat = np.zeros(M)
        for _ in range(16): x, y = q.normal(0, 32, 2); r = q.uniform(4, 9); d = np.hypot(P0[:, 0] - x, P0[:, 1] - y); crat += np.where(d < r, -.13, np.where(d < r + 3.4, .10, 0))
        s.face = np.clip(214 * (1 - .30 * g + crat * (1 - g)) + q.normal(0, 5, M), 60, 250)[:, None] * np.array([1.0, .985, .95]); core = np.empty((n, 2), np.float32); c = X[0].mean(0)
        for i in range(n):                                                       # где середина уцелевшей Луны и когда каждый шар от неё оторвался
            for _ in range(2): d = np.hypot(*(X[i] - c).T); k = (d < 1.3 * RM) & ON[i]; c = X[i][k].mean(0) if k.sum() > 30 else c
            core[i] = c
        away = np.hypot(*(X - core[:, None]).transpose(2, 0, 1)) > 1.22 * RM; away[:int(max(0, s.b - 1.2) * FPS)] = False; s.go = np.where(away.any(0), away.argmax(0) / FPS, 99.0); s.go = np.minimum(s.go, s.b + 1.3 + q.uniform(0, .8, M)); s.cool = q.uniform(2.2, 4.6, M); s.tint = np.array([[236, 214, 170], [214, 206, 200], [244, 190, 120], [190, 204, 226]], float)[q.integers(0, 4, M)]

    def draw(s, f, i, t):
        a = s.stars; disc(f, a[:, 0], a[:, 1], np.zeros(90), a[:, 2], np.full((90, 3), 220.0), a[:, 3] * (.75 + .25 * np.sin(1.7 * t + a[:, 4])))
        X, ON = s.z["X"], s.z["on"][i]; P = X[i].astype(float); u = t - s.go; heat = np.clip((t - s.b + 1.3) / 1.3, 0, 1) * np.clip(1 - np.hypot(*s.z["P0"].T) / (RM * 1.05), 0, 1) * .85                    # перед разрывом середина раскаляется
        hot = np.where(u > 0, np.exp(-np.maximum(u, 0) / s.cool * 1.6), heat); H1, H2, H3 = np.array([255, 246, 196.0]), np.array([255, 158, 48.0]), np.array([206, 52, 30.0]); base = np.where((u > 0)[:, None], s.tint, s.face); k = hot[:, None]; g = np.where(k > .66, H2 + (H1 - H2) * (k - .66) / .34, np.where(k > .28, H3 + (H2 - H3) * (k - .28) / .38, base + (H3 - base) * k / .28)); w = np.where((u > 0)[:, None], 1.0, np.clip(k * 1.6, 0, 1)); C_ = base + (g - base) * w
        RP = globals()['RP'] * Z; shine(f, CX, CY, RP * 1.42, np.array([60, 130, 230.0]), .55); n = self_n = s.E.shape[0]; x0, y0 = int(CX - n / 2), int(CY - n / 2); e = s.E; f[y0:y0 + n, x0:x0 + n] = f[y0:y0 + n, x0:x0 + n] * (1 - e[..., 3:]) + e[..., :3] * 255; j = (t * 7) % n; i0 = int(j); q = j - i0; c = s.cl[:, i0:i0 + n] * (1 - q) + s.cl[:, i0 + 1:i0 + n + 1] * q; v = np.hypot(*np.mgrid[-n / 2 + .5:n / 2, -n / 2 + .5:n / 2]); c = c * np.clip(RP - 3 - v, 0, 1) * .80; f[y0:y0 + n, x0:x0 + n] += (np.array([240, 247, 255.0]) - f[y0:y0 + n, x0:x0 + n]) * c[..., None]
        if t < s.b + .9:                                                         # тёплый ореол вокруг Луны, когда она трещит
            k = float(np.clip((t - s.b + 1.1) / 1.1, 0, 1)) * float(np.clip((s.b + .9 - t) / .5, 0, 1)); c = P[ON].mean(0) if ON.any() else (0, 0); k > 0 and shine(f, CX + Z * c[0], CY + Z * c[1], 140.0, np.array([255, 120, 40.0]), .55 * k)
        d = (P - X[max(0, i - 1)]) if i else P * 0; d[np.hypot(*d.T) > 60] = 0; o = np.flatnonzero(ON); grains(f, CX + Z * P[o, 0], CY + Z * P[o, 1], Z * d[o, 0] * .55, Z * d[o, 1] * .55, C_[o], hot[o], np.where(u[o] > 0, 1.95, 1.72))
        for h in s.z["hits"]:
            u = t - h[0]
            if 0 <= u < .5: r = math.hypot(h[1], h[2]); x, y = CX + h[1] / r * RP, CY + h[2] / r * RP; k = 1 - u / .5; dot(f, x, y, 2 + 6 * k, (255, 190, 90), .55 * k); dot(f, x, y, 1 + 2.6 * k, (255, 250, 220), k)


PAIRS = [(0, .5), (0, 5.0), (0, 9.0), (0, 11.0), (0, 16.5)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
