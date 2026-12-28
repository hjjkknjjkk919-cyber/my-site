"""s2d07 №22 «Сухой лист»: на листе 2 000 капель росы; одна капля катится, съедает каждую и растёт. Высушит ли она весь лист? Откуда: Pink aYovv2EMLtw, 5:20–5:39 (капля глотает мелочь на круглом листе).
Своё: лист таро (по нему вода и правда катается), катит каплю вес божьей коровки: лист кренится к ней, капля гонится — коровка удирает; цвета съеденной росы закручиваются внутри капли; в конце капля срывается с кончика.
python3 s7_leaf.py sim [зерно] | sheet [сек…] | ref <раскадровка> | render"""
import math, sys
import cv2
import numpy as np
from numba import njit, prange
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, HERE, OUT, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, burst, line, dot, shine, disc, hue_rgb, io, cl, mixp, stamp

SPEC = dict(tag="s7_leaf", ref="Pink aYovv2EMLtw, капля на листе, 5:20–5:39")
N = 2000; BASE = np.array([1258.0, 172.0]); TIP = np.array([1392.0, 1006.0]); L = float(np.hypot(*(TIP - BASE))); AX = (TIP - BASE) / L; NX = np.array([AX[1], -AX[0]]); PIV = BASE + AX * L * .30; KEEP = .60; G = 980.0      # NX — вправо от жилы; KEEP — на сколько радиусов капля не подходит к краю
SIDE = np.array([(.0, .045), (.07, -.055), (.20, -.115), (.36, -.085), (.50, .03), (.575, .20), (.565, .38), (.49, .54), (.37, .69), (.23, .82), (.105, .925), (.0, 1.02)])


def smooth(P, n):
    """Гладкая замкнутая кривая через точки (Катмулл — Ром), точки по длине равномерно."""
    P = np.asarray(P, float); u = np.linspace(0, 1, 24, endpoint=False)[:, None]; A = [np.roll(P, k, 0) for k in (1, 0, -1, -2)]; Q = np.concatenate([.5 * ((2 * A[1][i]) + (A[2][i] - A[0][i]) * u + (2 * A[0][i] - 5 * A[1][i] + 4 * A[2][i] - A[3][i]) * u ** 2 + (3 * A[1][i] - A[0][i] - 3 * A[2][i] + A[3][i]) * u ** 3) for i in range(len(P))]); Q = np.r_[Q, Q[:1]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; v = np.linspace(0, s[-1], n + 1)[:-1]; return np.c_[np.interp(v, s, Q[:, 0]), np.interp(v, s, Q[:, 1])]


def local(v, u): return BASE + np.multiply.outer(np.asarray(v, float), NX) * L + np.multiply.outer(np.asarray(u, float), AX) * L
def edge(n=900):
    """Край листа: справа вниз до кончика, слева вверх (чуть не симметрично)."""
    l = SIDE[1:-1][::-1] * (-1.035, 1.0) + (0, .012); return smooth(local(*np.r_[SIDE, l].T), n)


def field():
    """Расстояние до края (внутри плюс) по всему кадру."""
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(edge() * 16).astype(np.int32)], 1, cv2.LINE_8, 4); return (cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)).astype(np.float32)


@njit(cache=True)
def dew(D, n, seed):
    """Роса: 2 000 капель разного размера вплотную, но без наложения."""
    np.random.seed(seed); X = np.zeros((n, 3)); k = 0; r = 9.5; fail = 0
    while k < n:
        x, y = np.random.uniform(760, 1900), np.random.uniform(20, 1060); q = D[int(y), int(x)]
        if q < r + 5: continue
        ok = True
        for i in range(k):
            if (X[i, 0] - x) ** 2 + (X[i, 1] - y) ** 2 < (X[i, 2] + r + 2.2) ** 2: ok = False; break
        if ok: X[k] = x, y, r * np.random.uniform(.9, 1.0); k += 1; fail = 0
        else: fail += 1
        if (k > 150 and r > 7.5) or (k > 620 and r > 5.6) or (k > 1250 and r > 4.2) or fail > 60000: r = max(3.4, r * .93); fail = 0
    return X


@njit(cache=True)
def grad(D, x, y):
    i, j = min(max(int(y), 1), D.shape[0] - 2), min(max(int(x), 1), D.shape[1] - 2); return (D[i, j + 1] - D[i, j - 1]) / 2, (D[i + 1, j] - D[i - 1, j]) / 2, D[i, j]


@njit(cache=True)
def step(S, eat, E, D, PX, PY, px, py, act, tgt, frames, t0, out, rec, keep, g, fall, tipx):
    """Кусок гонки. S: 0–3 капля, 4 площадь, 5 место коровки на краю, 6–7 крен, 8 осталось лететь, 9 откуда, 10 куда, 11 сорвалась."""
    n = len(PX); left = 0
    if act == 9 and S[8] <= 0: S[8] = .55; S[9] = S[5]; S[10] = tgt
    for f in range(frames):
        h = 1 / 240.0
        for sub in range(4):
            if S[8] > 0:
                S[8] -= h; tx = ty = 0.0
                if S[8] <= 0: S[5] = S[10]
            else:
                S[5] = (S[5] + act * 55.0 * h / 3.35) % n if act != 9 else S[5]
                i = int(S[5]) % n; dx, dy = PX[i] - px, PY[i] - py; d = math.hypot(dx, dy); m = min(1.0, d / 330.0); tx, ty = dx / d * m, dy / d * m; near = math.hypot(PX[i] - S[0], PY[i] - S[1]) - math.sqrt(S[4])
                if near < 34: S[13] += h
                if fall and near < 62: S[8] = 99.0; S[9] = S[5]; S[10] = S[5]; S[14] = t0 + f / 60.0
            if fall and S[1] > 560 and S[14] > 0: tx += .2 * (tipx - S[0]) / 300; ty += 1.1
            S[6] += (tx - S[6]) * h / .16; S[7] += (ty - S[7]) * h / .16; R = math.sqrt(S[4]); tau = .24 + .0021 * R
            if S[11] > 0: S[3] += 2300 * h; S[2] *= 1 - .6 * h
            else: S[2] += (g * S[6] - S[2] / tau) * h; S[3] += (g * S[7] - S[3] / tau) * h
            S[0] += S[2] * h; S[1] += S[3] * h
            if S[11] <= 0:
                gx, gy, q = grad(D, S[0], S[1]); need = keep * R; nn = math.hypot(gx, gy)
                if fall and S[14] > 0 and S[1] > 690 and S[3] > 0 and q < need + 6: S[11] = 1.0
                elif q < need and nn > 1e-6:
                    gx /= nn; gy /= nn; S[0] += gx * (need - q) * .5; S[1] += gy * (need - q) * .5; vn = S[2] * gx + S[3] * gy
                    if vn < 0: S[2] -= 1.25 * vn * gx; S[3] -= 1.25 * vn * gy
        R = math.sqrt(S[4]); left = 0; add = 0.0
        for i in range(len(E)):
            if eat[i] > 1e8:
                dx, dy = E[i, 0] - S[0], E[i, 1] - S[1]
                if dx * dx + dy * dy < (R + .3 * E[i, 2]) ** 2: eat[i] = t0 + f / 60.0; add += E[i, 2] ** 2
                else: left += 1
        S[4] += add
        if rec: k = int(round(t0 * 60)) + f; out[k, :5] = S[:5]; out[k, 5] = S[5]; out[k, 6:12] = S[6:12]; out[k, 12] = left; out[k, 13] = S[14]
    return left


@njit(cache=True)
def value(S, eat, E, D):
    v = 0.0
    for i in range(len(E)):
        if eat[i] > 1e8: q = D[int(E[i, 1]), int(E[i, 0])]; v += (1 + math.hypot(E[i, 0] - S[0], E[i, 1] - S[1]) / 700) * (1 + 1.2 * max(0.0, 1 - q / 90))
    return v


@njit(parallel=True, cache=True)
def branch(SS, EE, last, E, D, PX, PY, px, py, frames, t0, M, seed, keep, g, itip, home):
    """Ветки: из каждого состояния M случайных ходов коровки; лучшие решает value."""
    K = len(SS); T = K * M; S2 = np.empty((T, SS.shape[1])); E2 = np.empty((T, EE.shape[1]), np.float32); A2 = np.empty((T, 2)); V = np.empty(T); n = len(PX)
    for j in prange(T):
        np.random.seed(seed + j); k = j // M; S2[j] = SS[k]; E2[j] = EE[k]; u = np.random.random(); a = last[k]
        if home:                                                                     # к развязке коровка бежит к кончику кратчайшей дорогой
            d = (itip - S2[j, 5] + n / 2) % n - n / 2; a = 6.0 if d > 0 else -6.0
            if abs(d) < 14: a = 0.0
            elif u < .5: a = 9.0
        elif u > .62 or a == 9: a = float([-6, -6, -3, 3, 6, 6, 0, 9][np.random.randint(8 if S2[j, 12] < 6 else 7)])
        tg = np.random.uniform(0, n) if not home else float(itip)
        if a == 9 and S2[j, 8] <= 0: S2[j, 12] += 1
        A2[j, 0] = a; A2[j, 1] = tg; dummy = np.zeros((1, 14)); step(S2[j], E2[j], E, D, PX, PY, px, py, a, tg, frames, t0, dummy, False, keep, g, home, PX[itip]); V[j] = value(S2[j], E2[j], E, D) + (0 if not home or S2[j, 11] > 0 else 30.0) + 60 * S2[j, 13]
    return S2, E2, A2, V


def sim(seed=5, K=64, M=64, big=30):
    D = field(); E = dew(D, N, 3); P = edge(900); g = np.stack([cv2.Sobel(D, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(D, cv2.CV_32F, 0, 1, ksize=3)], 2); q = P.astype(int); G_ = g[q[:, 1].clip(0, H - 1), q[:, 0].clip(0, W - 1)]; G_ /= np.linalg.norm(G_, axis=1)[:, None] + 1e-9; PR = P + G_ * 20; PX, PY = PR[:, 0].copy(), PR[:, 1].copy(); itip = int(np.argmin(np.hypot(*(P - local(0, 1.02)).T)))
    seed = int(seed); S0 = np.zeros(15); S0[:5] = 1070, 260, 60, 60, 21.0 ** 2; S0[5] = np.argmin(np.hypot(PX - 830, PY - 420)); e0 = np.full(N, 1e9, np.float32); SS, EE, last, H_ = S0[None].copy(), e0[None].copy(), np.array([-6.0]), [[]]; stages = 35; fr = big
    for c in range(stages):
        t0 = c * fr / 60; S2, E2, A2, V = branch(SS, EE, last, E, D, PX, PY, PIV[0], PIV[1], fr, t0, M if len(SS) > 1 else M * K, seed * 100003 + c * 7919, KEEP, G, itip, c >= stages - 4); o = np.argsort(V); m = M if len(SS) > 1 else M * K; pick, seen = [], {}
        for j in o:
            k = j // m; seen[k] = seen.get(k, 0) + 1
            if seen[k] <= max(3, K // 8): pick.append(j)
            if len(pick) >= K: break
        H_ = [H_[j // m] + [tuple(A2[j])] for j in pick]; SS, EE, last = S2[pick].copy(), E2[pick].copy(), A2[pick, 0].copy()
        if c % 6 == 5: print("с", round(t0 + fr / 60, 1), "осталось лучшие", [int((EE[k] > 1e8).sum()) for k in range(3)], "R", round(math.sqrt(SS[0, 4])), flush=True)
    left = (EE > 1e8).sum(1); k = int(np.argmin(left * 1000 + np.where(SS[:, 11] > 0, 0, 500) + np.arange(len(left)))); n = int(END * FPS); out = np.zeros((n, 14)); S, e = S0.copy(), e0.copy()
    for c, (a, tg) in enumerate(H_[k]): step(S, e, E, D, PX, PY, PIV[0], PIV[1], a, tg, fr, c * fr / 60, out, True, KEEP, G, c >= stages - 4, PX[itip])
    c0 = stages * fr
    while c0 < n: m = min(30, n - c0); step(S, e, E, D, PX, PY, PIV[0], PIV[1], 0.0, 0.0, m, c0 / 60, out, True, KEEP, G, True, PX[itip]); c0 += m
    fell = int(np.argmax(out[:, 11] > 0)) if (out[:, 11] > 0).any() else -1; print([(int(x), int(y)) for x, y, _ in E[e > 1e8]][:12], "осталось", int((e > 1e8).sum()), "сорвалась на", round(fell / 60, 2), "R", round(math.sqrt(S[4]), 1), "последняя съедена", round(float(e[e < 1e8].max()), 2), "накрыла коровку, с", round(float(S[13]), 2), "взлёт", round(float(S[14]), 2), "полётов", int(sum(a == 9 for a, _ in H_[k]))); bad = float(S[13]); lastd = float(e[e < 1e8].max()); r = Rec(); [r.shot(cnt=int(v)) for v in out[:, 12]]; r.save(22, E=E, eat=e, path=out, rim=np.c_[PX, PY], fell=fell, itip=itip)


END = 20.2


def leaf_art(k=2):
    """Лист тушью: жилы, сетка, светлый край, тёмный контур → RGBA (premultiplied) в размере кадра."""
    f = OUT / "leaf_art.npy"
    if f.exists() and f.stat().st_mtime > (HERE / "s7_leaf.py").stat().st_mtime: return np.load(f)
    h, w = H * k, W * k; P = edge(1400); q = lambda A: [np.round(np.asarray(A, float) * k * 16).astype(np.int32)]; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, q(P), 1, cv2.LINE_8, 4); D = cv2.distanceTransform(m, cv2.DIST_L2, 5) / k; pu = float((PIV - BASE) @ AX / L); V = []

    def vein(v0, u0, v1, u1, bend, wd, col=1):
        t = np.linspace(0, 1, 40); v, u = v0 + (v1 - v0) * t, u0 + (u1 - u0) * t + bend * t * (1 - t); A = local(v, u); A = A[[bool(D[min(h - 1, max(0, int(y * k))), min(w - 1, max(0, int(x * k)))] > 7) or i < 3 for i, (x, y) in enumerate(A)]]; V.append((A, wd, col)); return A
    vein(0, pu, 0, 1.0, 0, 11, 2); vein(0, pu, 0, .06, 0, 7, 2)
    for s in (-1, 1):
        vein(0, pu, s * .335, -.09, .04, 9, 2); vein(0, pu, s * .57, .24, .055, 8, 2)
        for i, u in enumerate((.36, .44, .52, .60, .68, .76, .84, .91)): vein(0, u + .012 * (s > 0), s * .60 * (1 - .085 * i), u + .20 - .012 * i, -.055, 6.2 - .45 * i)
        for a, (v1, u1) in ((.45, (.50, -.02)), (.62, (.17, -.12)), (.78, (.45, -.07))): vein(s * .335 * a, pu + (-.09 - pu) * a + .04 * a * (1 - a), s * v1, u1, .02, 4)
        for a, (v1, u1) in ((.40, (.54, .10)), (.62, (.58, .16)), (.50, (.55, .36))): vein(s * .57 * a, pu + (.24 - pu) * a + .055 * a * (1 - a), s * v1, u1, .015, 4)
    M = np.zeros((h, w), np.uint8); [cv2.polylines(M, q(A), False, 1, max(1, int(wd * k * .5)), cv2.LINE_8, 4) for A, wd, _ in V]; dv = cv2.distanceTransform(1 - M, cv2.DIST_L2, 5) / k; rg = np.random.default_rng(4)
    pts = rg.uniform((760, 0), (1900, 1080), (2600, 2)); S = np.ones((h, w), np.uint8); S[(pts[:, 1] * k).astype(int).clip(0, h - 1), (pts[:, 0] * k).astype(int).clip(0, w - 1)] = 0; _, lab = cv2.distanceTransformWithLabels(S, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); net = ((lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, 1, 1))).astype(np.float32); net = cv2.GaussianBlur(net, (0, 0), .8) * 1.3
    c0, c1, c2 = np.array([8, 62, 44.0]), np.array([24, 124, 66.0]), np.array([78, 184, 92.0]); e = np.exp(-dv / 30)[..., None]; col = c0 + (c1 - c0) * np.clip(1 - dv / 62, 0, 1)[..., None] + (c2 - c1) * (e * .62); n = cv2.resize(rg.normal(0, 1, (h // 14, w // 14)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)[..., None]; col *= 1 + .055 * n; hh = cv2.GaussianBlur(np.clip(dv, 0, 46).astype(np.float32), (0, 0), 3 * k); gx, gy = cv2.Sobel(hh, cv2.CV_32F, 1, 0, ksize=5) / 96, cv2.Sobel(hh, cv2.CV_32F, 0, 1, ksize=5) / 96; col *= (1 + .60 * np.clip((gx + gy) * k * .7, -.6, .6))[..., None]; col = col + (np.array([96, 188, 104.0]) - col) * (.24 * net * np.clip(dv / 10, 0, 1))[..., None]
    lay_ = np.zeros((h, w), np.float32)
    for A, wd, c in V:
        for i in range(len(A) - 1): cv2.line(lay_, *[tuple(int(v) for v in np.round(A[j] * k * 16)) for j in (i, i + 1)], 1.0 if c == 2 else .82, max(1, int(round(wd * k * (1 - .72 * i / len(A))))), cv2.LINE_AA, 4)
    lay_ = np.clip(cv2.GaussianBlur(lay_, (0, 0), .7), 0, 1)[..., None]; col = col + (np.array([176, 226, 146.0]) - col) * lay_ * .92; r = np.clip(1 - np.abs(D - 5) / 3.2, 0, 1)[..., None]; col = col + (np.array([136, 220, 128.0]) - col) * r * .75; o = np.clip((4.2 - D) / 1.4, 0, 1)[..., None]; col = col + (np.array([3, 22, 16.0]) - col) * o
    g = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)[..., None]; A = np.concatenate([np.clip(col, 0, 255) / 255 * g, g], 2).astype(np.float32); A = cv2.resize(A, (W, H), interpolation=cv2.INTER_AREA); np.save(f, A); return A


def bug(open_=0.0, k=5):
    """Божья коровка сверху, головой вправо, 74 px → (RGBA, центр) для stamp; open_ — раскрыты надкрылья."""
    n = 120 * k; im = np.zeros((n, n, 4), np.float32); c = n / 2; u = k * 1.0; T = lambda x, y: (int(round((c + x * u) * 16)), int(round((c + y * u) * 16)))
    def ell(x, y, a, b, rot, col, t=-1): L_ = np.zeros((n, n), np.float32); cv2.ellipse(L_, T(x, y), (int(a * u * 16), int(b * u * 16)), rot, 0, 360, 1.0, t if t < 0 else int(t * u), cv2.LINE_AA, 4); q = L_[..., None]; im[:] = im * (1 - q) + np.array([*[v / 255 for v in col], 1.0], np.float32) * q; return L_
    def clipd(mask, fn): b = im.copy(); fn(); q = mask[..., None]; im[:] = b * (1 - q) + im * q
    ell(22, 0, 11.5, 13, 0, (12, 12, 16)); ell(30, 0, 8, 9, 0, (16, 16, 20)); ell(28, -8.5, 3.6, 3.0, 20, (246, 246, 236)); ell(28, 8.5, 3.6, 3.0, -20, (246, 246, 236)); ell(20, -9.5, 5.0, 2.6, 25, (246, 246, 236)); ell(20, 9.5, 5.0, 2.6, -25, (246, 246, 236))
    if open_ > 0:
        for s in (-1, 1): ell(-14, s * 25, 31, 10.5, s * -28, (150, 190, 214)); ell(-14, s * 25, 31, 10.5, s * -28, (226, 240, 250), 1.2); ell(-10, s * 22, 25, 5.5, s * -30, (190, 216, 234))
        ell(-6, 0, 24, 14, 0, (26, 18, 20))
    for s in (-1, 1):
        d = 26 * open_; px, py, ro = -4 + 8 * open_, s * (8 + d), s * -46 * open_; mk = ell(px, py, 27, 15.5, ro, (20, 6, 8)); mk = ell(px, py, 25.4, 13.9, ro, (222, 28, 34)); cs, sn = math.cos(math.radians(ro)), math.sin(math.radians(ro))
        def inside():
            ell(px - 5 * cs, py - 5 * sn + s * 3, 19, 8, ro, (240, 62, 52))
            for a, b_, r in ((11, 3, 5.0), (-2, 5, 5.6), (-14, 1.5, 4.6), (2, -7, 4.4)): ell(px + a * cs - s * b_ * sn, py + a * sn + s * b_ * cs, r, r * .92, 0, (16, 10, 14))
            ell(px + 6 * cs + 4 * sn, py + 6 * sn - 6, 8.5, 2.6, ro - 8, (255, 176, 164))
        clipd(mk, inside)
    if open_ == 0: L_ = np.zeros((n, n), np.float32); cv2.line(L_, T(-31, 0), T(19, 0), 1.0, int(1.6 * u), cv2.LINE_AA, 4); im[:] = im * (1 - L_[..., None]) + np.array([.08, .02, .03, 1], np.float32) * L_[..., None]
    return cv2.resize(im, None, fx=2.0 / k, fy=2.0 / k, interpolation=cv2.INTER_AREA)                                    # вдвое крупнее экрана


@njit(cache=True)
def beads(dst, X, Y, R, C, A):
    """Капли росы: темнее у края, светлый низ, блик."""
    for i in range(len(X)):
        cx, cy, r, a0 = X[i], Y[i], R[i], A[i]
        if a0 <= 0 or r <= .3: continue
        for y in range(max(0, int(cy - r - 4)), min(dst.shape[0], int(cy + r + 5))):
            for x in range(max(0, int(cx - r - 3)), min(dst.shape[1], int(cx + r + 5))):
                dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy); q = math.hypot(dx - .22 * r, dy - .30 * r); k = cl(r * 1.02 - q + .5) * .42 * a0 * (1 - cl(r - d + .5))
                if k > 0: mixp(dst, y, x, 0.0, 14.0, 10.0, k)
                a = cl(r - d + .5) * a0
                if a <= 0: continue
                e = d / r; g = .5 + (dx + dy) / (2.83 * r); b = .70 + .58 * g; b *= 1 - .48 * cl((e - .74) / .26); w = cl((.27 * r - math.hypot(dx + .36 * r, dy + .38 * r)) * 1.2 + .5); s = cl((g - .74) * 3.2) * cl((e - .52) * 4) * cl((.95 - e) * 9) * .55
                mixp(dst, y, x, min(255.0, C[i, 0] * b + 255 * s), min(255.0, C[i, 1] * b + 255 * s), min(255.0, C[i, 2] * b + 255 * s), a)
                if w > 0: mixp(dst, y, x, 255.0, 255.0, 255.0, w * a * .95)


@njit(cache=True)
def water(dst, src, inv, cx, cy, R, e2, a2, e3, a3, dye, amt, shade):
    """Большая капля: тень, увеличенный лист внутри, цветные разводы съеденной росы, тёмный край, два блика."""
    n = dye.shape[0]; m = R * (1 + e2 + e3) + 30
    for y in range(max(0, int(cy - m)), min(dst.shape[0], int(cy + m + 24))):
        for x in range(max(0, int(cx - m)), min(dst.shape[1], int(cx + m + 24))):
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy); an = math.atan2(dy, dx); r = R * (1 + e2 * math.cos(2 * (an - a2)) + e3 * math.cos(3 * (an - a3))); a = cl(r - d + .5)
            if a < 1 and shade > 0:
                sx, sy = dx - 9, dy - 13; q = math.hypot(sx, sy); k = cl((r + 12 - q) / 20) * .50 * shade
                if k > 0: mixp(dst, y, x, 0.0, 12.0, 10.0, k * (1 - a))
            if a <= 0: continue
            e = d / r; z = .60 + .40 * e * e * e; sx, sy = cx + dx * z, cy + dy * z; u = inv[0, 0] * sx + inv[0, 1] * sy + inv[0, 2]; v = inv[1, 0] * sx + inv[1, 1] * sy + inv[1, 2]; i, j = int(u), int(v); c0 = c1 = c2 = 0.0
            if 0 <= i < src.shape[1] - 1 and 0 <= j < src.shape[0] - 1:
                fu, fv = u - i, v - j
                for o in range(3):
                    t = ((src[j, i, o] * (1 - fu) + src[j, i + 1, o] * fu) * (1 - fv) + (src[j + 1, i, o] * (1 - fu) + src[j + 1, i + 1, o] * fu) * fv) * 255
                    if o == 0: c0 = t
                    elif o == 1: c1 = t
                    else: c2 = t
            tin = cl((74 - R) / 52); c0, c1, c2 = c0 * .80 + 16 + 120 * tin, c1 * .86 + 34 + 92 * tin, c2 * .86 + 48 + 150 * tin; p, q = (dx / r * .5 + .5) * (n - 1), (dy / r * .5 + .5) * (n - 1); i, j = min(max(int(p), 0), n - 2), min(max(int(q), 0), n - 2); fu, fv = p - i, q - j; w = ((dye[j, i, 3] * (1 - fu) + dye[j, i + 1, 3] * fu) * (1 - fv) + (dye[j + 1, i, 3] * (1 - fu) + dye[j + 1, i + 1, 3] * fu) * fv) * amt
            c0 += (((dye[j, i, 0] * (1 - fu) + dye[j, i + 1, 0] * fu) * (1 - fv) + (dye[j + 1, i, 0] * (1 - fu) + dye[j + 1, i + 1, 0] * fu) * fv) - c0) * w; c1 += (((dye[j, i, 1] * (1 - fu) + dye[j, i + 1, 1] * fu) * (1 - fv) + (dye[j + 1, i, 1] * (1 - fu) + dye[j + 1, i + 1, 1] * fu) * fv) - c1) * w; c2 += (((dye[j, i, 2] * (1 - fu) + dye[j, i + 1, 2] * fu) * (1 - fv) + (dye[j + 1, i, 2] * (1 - fu) + dye[j + 1, i + 1, 2] * fu) * fv) - c2) * w
            g = (dx + dy) / (1.4142 * r); b = .80 + .42 * g * e; rim = cl((e - .86) / .14); b *= 1 - .52 * rim * rim; edge_ = cl((d - r + 3.2) / 2.2); b *= 1 - .45 * edge_; li = cl((g - .60) * 3.0) * cl((e - .74) * 9) * cl((.955 - e) * 26) * .62; hx, hy = (dx * .7071 + dy * .7071) / r, (-dx * .7071 + dy * .7071) / r; hw = math.hypot((hx + .70) / .105, hy / .30); hi = cl((1 - hw) * 4.0) * .92; h2 = math.hypot((hx + .50) / .035, (hy - .16) / .06); hi = max(hi, cl((1 - h2) * 2.5) * .8)
            c0, c1, c2 = c0 * b + 210 * li, c1 * b + 246 * li, c2 * b + 255 * li; c0 += (255 - c0) * hi; c1 += (255 - c1) * hi; c2 += (255 - c2) * hi; mixp(dst, y, x, min(255.0, c0), min(255.0, c1), min(255.0, c2), a)


@njit(cache=True)
def swirl(X, Y, C, S, W_, n):
    """Краски внутри капли: средний цвет пятен вокруг каждой точки."""
    A = np.zeros((n, n, 4), np.float32); K = np.zeros((n, n), np.float32)
    for i in range(len(X)):
        cx, cy, s = (X[i] * .5 + .5) * (n - 1), (Y[i] * .5 + .5) * (n - 1), S[i] * n * .5; m = 2.2 * s
        for y in range(max(0, int(cy - m)), min(n, int(cy + m) + 2)):
            for x in range(max(0, int(cx - m)), min(n, int(cx + m) + 2)):
                d = ((x - cx) ** 2 + (y - cy) ** 2) / (s * s)
                if d < 4.8: k = math.exp(-1.7 * d) * W_[i]; K[y, x] += k; A[y, x, 0] += C[i, 0] * k; A[y, x, 1] += C[i, 1] * k; A[y, x, 2] += C[i, 2] * k
    for y in range(n):
        for x in range(n):
            k = K[y, x]
            if k > 1e-6:
                r, g, b = A[y, x, 0] / k, A[y, x, 1] / k, A[y, x, 2] / k; m = (r + g + b) / 3; A[y, x, 0] = min(255.0, max(0.0, m + (r - m) * 1.45)); A[y, x, 1] = min(255.0, max(0.0, m + (g - m) * 1.45)); A[y, x, 2] = min(255.0, max(0.0, m + (b - m) * 1.45)); A[y, x, 3] = 1 - math.exp(-1.6 * k)
    return A


WALK = 1.86                                                                      # через сколько после падения капли коровка, отдохнув, идёт дальше


class Scene(Fast):
    NO = 22; ROWS = [[("1 DROP EATS", WHITE)], [("EVERY LITTLE ONE.", WHITE)], [("CAN IT DRY", WHITE)], [("THE WHOLE LEAF?", RED)]]; LABEL = "DROPS LEFT"; SIZE = 70; EVERY = 4

    def setup(s):
        z = s.z; s.E, s.eat, s.path = z["E"], z["eat"].astype(float), z["path"]; s.fell = float(z["fell"]) / FPS; s.art = leaf_art(); n = len(s.path); u = (s.E[:, :2] - BASE) @ AX / L; v = (s.E[:, :2] - BASE) @ NX / L; h = (.02 + .86 * np.clip((u + .11) / 1.12, 0, 1) + .10 * v) % 1.0; s.C = np.array([hue_rgb(float(q)) for q in h], float); s.C = s.C * .86 + 255 * .10; s.last(float(s.eat.max()) + .15, "BONE DRY!"); s.spr = [pic_(bug(o)) for o in (0.0, .72, 1.0)]
        rim, q = z["rim"], s.path; m = len(rim); idx = lambda a: np.c_[np.interp(a % m, np.arange(m + 1), np.r_[rim[:, 0], rim[0, 0]]), np.interp(a % m, np.arange(m + 1), np.r_[rim[:, 1], rim[0, 1]])]; P = idx(q[:, 5]); fly = np.clip(1 - q[:, 8] / .55, 0, 1) * (q[:, 8] > 0) * (q[:, 8] < 50); A_, B_ = idx(q[:, 9]), idx(q[:, 10]); w = io(fly)[:, None]; P = np.where(q[:, 8:9] > 0, A_ + (B_ - A_) * w, P); s.air = np.where((q[:, 8] > 0) & (q[:, 8] < 50), np.sin(np.pi * fly), 0.0); off = float(q[:, 13].max()); k = int(off * FPS); c = PIV + AX * 95; t = np.arange(n) / FPS                                       # взлёт в развязке: круг над листом и посадка в середину
        e = np.clip((t - off) / (s.fell + 1.55 - off), 0, 1); a = P[k - 1]; ctl = np.array([1790.0, 520.0]); w = io(e)[:, None]; fin = (1 - w) ** 2 * a + 2 * w * (1 - w) * ctl + w ** 2 * c; P[k:] = fin[k:] + (lambda q: np.c_[26 * np.sin(np.pi * q), -132 * q * q * (3 - 2 * q)])(np.clip((t - s.fell - WALK) / 1.36, 0, 1))[k:]; s.air[k:] = np.clip(np.sin(np.pi * e[k:]) * 1.6, 0, 1) * (e[k:] < 1); g = np.gradient(P, axis=0); hd = np.zeros(n); cur = -math.pi / 2
        for i in range(n):
            if np.hypot(*g[i]) > .6: d = (math.atan2(g[i, 1], g[i, 0]) - cur + math.pi) % (2 * math.pi) - math.pi; cur += d * .22
            elif t[i] > s.fell + 1.5: d = (-math.pi / 2 - cur + math.pi) % (2 * math.pi) - math.pi; cur += d * .06
            hd[i] = cur
        s.P, s.hd, s.leg = P, hd, np.cumsum(np.hypot(*g.T)); R = np.sqrt(q[:, 4]); s.R = np.array([R[max(0, i - 7):i + 1].mean() for i in range(n)]); ln = (q[:, :2] - PIV) / 420 * (R / 246)[:, None] ** 2; k = int(z["fell"]); l0 = ln[k].copy(); u = np.maximum(0, t - s.fell); sp = (np.exp(-2.3 * u) * np.cos(11.5 * u))[:, None]; ln = np.where(t[:, None] > s.fell, l0 * sp, ln); s.rot = .022 * q[:, 6] * np.where(t > s.fell, np.exp(-3 * u), 1) + .020 * ln[:, 0]; s.sh = np.c_[9 * q[:, 6], 7 * q[:, 7]] * np.where(t > s.fell, np.exp(-3 * u), 1)[:, None] + ln * (8, 20)
        k = 9; s.rot = np.convolve(np.pad(s.rot, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid"); s.sh = np.stack([np.convolve(np.pad(s.sh[:, j], k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid") for j in (0, 1)], 1); u = np.maximum(0, t - s.fell - 1.55); s.rot = s.rot + .0065 * np.sin(7.4 * u) * np.exp(-1.15 * u); s.sh[:, 1] += 4.5 * np.sin(8.6 * u) * np.exp(-1.3 * u)      # коровка села: лист качнулся под ней
        va = np.unwrap(np.arctan2(q[:, 3], q[:, 2])); om = np.convolve(np.gradient(va) * FPS, np.ones(25) / 25, "same").clip(-5, 5); s.Th = np.cumsum(.55 * om + .75) / FPS; rg = np.random.default_rng(7); s.rt = np.sqrt(rg.uniform(.02, .92, N)); i = np.minimum((s.eat * FPS).astype(int), n - 1); s.ei = i; d = s.E[:, :2] - q[i, :2]; s.a0 = np.arctan2(d[:, 1], d[:, 0]); s.va = va; s.sp = np.hypot(q[:, 2], q[:, 3])
        hit = np.bincount(i, weights=s.E[:, 2] ** 2, minlength=n)[:n] / np.maximum(R, 1) ** 2; w = np.zeros(n); x = v_ = 0.0                                    # каждая проглоченная капля чуть встряхивает большую
        for j in range(n): v_ += hit[j] * 13 - x * 900 / 60 - v_ * 5.5 / 60; x += v_ / 60; w[j] = x
        s.wob = np.clip(w, -.09, .09)

    def tf(s, i):
        """Лист качнулся: поворот вокруг черешка и сдвиг → матрица 2×3."""
        c, n = math.cos(s.rot[i]), math.sin(s.rot[i]); return np.array([[c, -n, PIV[0] + s.sh[i, 0] - c * PIV[0] + n * PIV[1]], [n, c, PIV[1] + s.sh[i, 1] - n * PIV[0] - c * PIV[1]]])

    def draw(s, f, i, t):
        M = s.tf(i); T = lambda P: np.asarray(P, float) @ M[:, :2].T + M[:, 2]; a = T([local(-.03, .62), local(-.16, .95), (1128, 1085)]); u = np.linspace(0, 1, 26)[:, None]; st = (1 - u) ** 2 * a[0] + 2 * u * (1 - u) * a[1] + u ** 2 * np.array([1120.0, 1100.0]); line(f, st, 34, (6, 30, 18)); line(f, st, 25, (38, 112, 58)); line(f, st + (-4, -2), 7, (122, 190, 104), .8)
        b = cv2.warpAffine(s.art, M, (W - 700, H), flags=cv2.INTER_LINEAR) if False else cv2.warpAffine(s.art, np.c_[M[:, :2], M[:, 2] - (700, 0)], (W - 700, H), flags=cv2.INTER_LINEAR); g = f[:, 700:]; g *= 1 - b[..., 3:]; g += b[..., :3] * 255
        x, y = T(s.path[i, :2]); R = s.R[i]; d = t - s.eat; on = d < .075; Q = T(s.E[on, :2]); r = s.E[on, 2].copy(); k = np.clip(d[on] / .075, 0, 1); c = np.array([x, y]); e = Q - c; l = np.hypot(*e.T) + 1e-9; Q = Q - e * (k * np.clip((l - R + 6) / l, 0, 1))[:, None]; beads(f, Q[:, 0], Q[:, 1], r * (1 - .35 * k), s.C[on], np.ones(len(r)))
        bx, by = T(s.P[i]); air = s.air[i]; low = air < .02
        if low: s.lady(f, bx, by, i, 0.0, t)
        wt = s.eat <= t; w = np.where(wt)[0]; tl = i - s.ei[w]; rr = s.rt[w] + (.93 - s.rt[w]) * np.exp(-tl / 55.0); an = s.a0[w] + (1 - .55 * s.rt[w] ** 2) * (s.Th[i] - s.Th[s.ei[w]]) * 2.1; dye = swirl(rr * np.cos(an), rr * np.sin(an), s.C[w], np.clip(1.9 * s.E[w, 2] / R, .05, .30) * (.6 + .4 * np.minimum(1, tl / 12)), np.minimum(1, tl / 6.0) * .9, 112) if len(w) else np.zeros((112, 112, 4), np.float32); inv = cv2.invertAffineTransform(M); sp = min(1.0, s.sp[i] / 700); fall = max(0.0, t - s.fell); e2 = .085 * sp * min(1.0, 40 / R + .55) + s.wob[i] * .5 + .26 * min(1.0, fall * 2.2); water(f, s.art, inv, x, y, R, float(e2), float(s.va[i]), float(.5 * s.wob[i]), float(s.va[i] + 1.0 + .7 * t), dye, .80 if R > 40 else .55, 1.0 if fall == 0 else max(0.0, 1 - fall * 6))
        if t < 1.9: rings(f, x, y, (t + .30) % .65, 96, WHITE, .62, 9)
        if not low: s.lady(f, bx, by, i, air, t)

    def lady(s, f, x, y, i, air, t):
        """Коровка: ножки перебирают по пройденному пути; в воздухе — крылья и тень на листе."""
        h = s.hd[i]; c, n = math.cos(h), math.sin(h); z = (1 + .28 * air) * 1.08; P = lambda a, b: (x + (a * c - b * n) * z, y + (a * n + b * c) * z)
        if air > 0: dot(f, x + 34 * air, y + 46 * air, 27 * z, (0, 12, 8), .34 * (1 - .4 * air)); q = s.spr[1 if i // 2 % 2 else 2]; stamp(f, q, x, y - 10 * air, .5 * z, 1.0, h); return
        dot(f, x + 5, y + 8, 27, (0, 12, 8), .45); g = s.leg[i] / 11.0
        for k, a in enumerate((13, 0, -13)):
            for sd in (-1, 1): ph = math.sin(g + (0 if (k + (sd > 0)) % 2 else math.pi)); line(f, [P(a, sd * 9), P(a + 3 + 4 * ph, sd * 23), P(a - 3 + 9 * ph, sd * 32)], 4.0, (10, 10, 14), 1.0, w0=5.0)
        for sd in (-1, 1): line(f, [P(34, sd * 4), P(42, sd * 8 + math.sin(t * 9 + sd)), P(46, sd * 13 + 2 * math.sin(t * 9 + sd))], 2.4, (10, 10, 14))
        stamp(f, s.spr[0], x, y, .5 * z, 1.0, h)


def pic_(a): return a


PAIRS = [(65, .08), (66, .45), (67, .75)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 115)
