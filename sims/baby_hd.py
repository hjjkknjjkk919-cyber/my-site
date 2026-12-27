"""Дракончики-дети (сцена №25) в манере большого дракона: чешуя с золотым кантом, грива, рожки, янтарный глаз, свет в каждой точке. Анфас, без когтей.
Мера: рост ≈ 100, (0, 0) — лапки, вверх — минус. mane (хвост, грива, уши) и body (тело с головой) — готовые картинки; крыло — одна картинка на расцветку, машет поворотом; глаз рисуется на кадре: зрачок живой."""
import math
from functools import lru_cache
import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter
import dragon_face as DF
from dragon_face import PAL, tubeg
from dragon_hd import HX, HY, HZ, LX, LY, LZ, c01, c_, curve, leaf, lit, loop, ramp, scaly

K = 1.3; Q = 4; SB = K * Q; X0, Y0, X1, Y1 = -92.0, -132.0, 92.0, 32.0; NW, NH = int((X1 - X0) * K) * Q, int((Y1 - Y0) * K) * Q; ZH = .66; EYE = (13.5, -70.0); ER = 11.5; HY0 = EYE[1] + 7.0 * ZH      # голова — из dragon_face в масштабе ZH
PAL["aqua"] = dict(PAL["jade"], ink=c_(4, 22, 40), skin=c_(18, 186, 208), deep=c_(4, 74, 112), back=c_(150, 250, 240), belly=c_(255, 234, 186), bdark=c_(206, 140, 76), mane=(c_(150, 26, 10), c_(255, 126, 36), c_(255, 232, 140)))
PAL["rose"] = dict(PAL["ruby"], ink=c_(48, 6, 36), skin=c_(255, 104, 172), deep=c_(164, 24, 98), back=c_(255, 196, 224), belly=c_(255, 240, 220), bdark=c_(226, 150, 150), gold=c_(255, 236, 160), mane=(c_(84, 20, 150), c_(176, 92, 255), c_(238, 214, 255)))
SKIN = {"green": "jade", "teal": "aqua", "blue": "ice", "violet": "plum", "red": "ruby", "lime": "sun", "pink": "rose"}; O_ = np.array([13.0, -46.0]); A_ = math.radians(-14)      # плечо и угол, под которым крыло нарисовано


def light(G, rim):
    """Рельеф (цвет, прозрачность, наклон, блеск) → картинка с прозрачностью."""
    al = G[..., 3]; nx, ny = G[..., 4], G[..., 5]; nz = np.sqrt(np.maximum(.02, 1 - nx ** 2 - ny ** 2)); d = np.maximum(0, nx * LX + ny * LY + nz * LZ); sp = np.maximum(0, nx * HX + ny * HY + nz * HZ) ** 20 * G[..., 6]; r = np.maximum(0, nx * .66 + ny * .52) * (1 - nz) ** 2; I = G[..., :3] * (.42 + .82 * d)[..., None] + ((sp * .8)[..., None] + r[..., None] * rim * .8) * al[..., None]; return np.dstack([np.clip(I, 0, 1.12), al]).astype(np.float32)


def small(I): h, w = I.shape[0] // Q, I.shape[1] // Q; return I[:h * Q, :w * Q].reshape(h, Q, w, Q, 4).mean((1, 3)).astype(np.float32)
def over(a, b): return b + a * (1 - b[..., 3:4])


def head(I):
    """Морда из dragon_face (крупность S) → на своё место в поле малыша."""
    h, w = NH // Q, NW // Q; bx = [(X0 - 0) / ZH, (Y0 - HY0) / ZH, (X1 - 0) / ZH, (Y1 - HY0) / ZH]; pad = 900; P = np.pad(I, ((pad, pad), (pad, pad), (0, 0))); box = [(bx[0] - DF.A0) * DF.S + pad, (bx[1] - DF.B0) * DF.S + pad, (bx[2] - DF.A0) * DF.S + pad, (bx[3] - DF.B0) * DF.S + pad]; assert min(box) >= 0 and box[2] <= P.shape[1] and box[3] <= P.shape[0], (box, P.shape)
    return np.dstack([np.asarray(Image.fromarray(P[..., c], "F").resize((w, h), Image.HAMMING, box=box)) for c in range(4)]).astype(np.float32)


class Clay:
    """Лепка в поле малыша: rope — трубка, lay — фигура с рельефом."""
    def __init__(s, P): s.P = P; s.G = np.zeros((NH, NW, 7), np.float32); s.a, s.b = np.meshgrid(X0 + (np.arange(NW) + .5) / SB, Y0 + (np.arange(NH) + .5) / SB)
    def rope(s, q, R, C, w=2.2, gloss=.3, hair=0.0, flat=0.0): q = (np.asarray(q, float) - (X0, Y0)) * SB; tubeg(s.G, q[:, 0], q[:, 1], np.asarray(R, float) * SB, np.asarray(C, float), np.asarray(s.P["ink"], float), w * SB, gloss, hair, flat)
    def area(s, q): im = Image.new("L", (NW, NH), 0); ImageDraw.Draw(im).polygon([((x - X0) * SB, (y - Y0) * SB) for x, y in q], fill=255); return np.asarray(im) > 127
    def dome(s, m, rnd, h): x = np.clip(distance_transform_edt(m) / SB / rnd, 0, 1); return h * np.sqrt(1 - (1 - x) ** 2)
    def lay(s, m, C, Ht, gl, w=2.2, al_=1.0):
        o = np.clip((w - distance_transform_edt(~m) / SB) * SB + .5, 0, 1) * al_; f = gaussian_filter(m.astype(np.float32), .8); gy, gx = np.gradient(gaussian_filter(Ht, .22 * SB), 1 / SB); q = np.sqrt(1 + gx ** 2 + gy ** 2); V = np.zeros((NH, NW, 7), np.float32); V[..., :3] = s.P["ink"] * (1 - f[..., None]) + np.clip(C, 0, 1.2) * f[..., None]; V[..., 3] = 1; V[..., 4] = -gx / q * f; V[..., 5] = -gy / q * f; V[..., 6] = gl * f; o = o[..., None]; s.G[:] = s.G * (1 - o) + V * o


@lru_cache(None)
def mane(c, kind=0):
    """Сзади: хвост с языком пламени, грива и уши."""
    P = PAL[SKIN[c]]; p = Clay(P); m = P["mane"]; q = curve([(8, -12), (30, -5), (52, -13), (64, -33), (62, -50)], 26)
    for an, ln, r in ((-128, 24, 5.0), (-52, 24, 5.0), (-90, 32, 6.4)): u = np.linspace(0, 1, 14)[:, None]; d = np.array([math.cos(math.radians(an)), math.sin(math.radians(an))]); p.rope(q[-1] - (0, -5) + d * ln * u + np.array([-d[1], d[0]]) * 5 * np.sin(u * 3), leaf(14, r), ramp(14, *m), 2.0, .28, .16)
    p.rope(q, np.linspace(9.5, 3.4, 26), ramp(26, P["skin"], P["skin"], P["back"]), 2.3, .4)
    for k in (6, 10, 14, 18, 22): t = q[k + 1] - q[k]; t = t / np.hypot(*t); n = np.array([t[1], -t[0]]); r = np.interp(k, [0, 25], [9.5, 3.4]); p.rope(np.array([q[k] + n * r * .55, q[k] + n * (r + 4.6) + t * 3.4]), [2.5, .6], ramp(2, P["gdark"], P["gold"]), 1.2, .4)      # зубцы на хвосте
    return over(small(light(p.G, P["rim"])), head(light(DF.face(SKIN[c], kind)[0], P["rim"])))


@lru_cache(None)
def body(c, kind=0):
    """Спереди: лапки держатся за ветку, пузо пластинами, ручки, голова."""
    P = PAL[SKIN[c]]; p = Clay(P); a, b = p.a, p.b; sk, bk, gold = P["skin"], P["back"], P["gold"]
    e = [(0, -60), (15, -56), (24, -43), (27, -27), (22, -10), (11, -2.5), (0, -1.5)]; e = e + [(-x, y) for x, y in e[-2:0:-1]]; m = p.area(loop(e)); el, wj, sh, idn = scaly(b, np.abs(a) + .1 * b, 9.0, 9.0); g = 1 - (a / 16.5) ** 2 - ((b + 24) / 25.0) ** 2; bel = np.clip(g * 9 + .5, 0, 1)[..., None]; rim = (np.exp(-(g / .085) ** 2) * (b < -3))[..., None]; u = np.clip(np.abs(a) / 27, 0, 1)[..., None]
    C = sk * (1 - .55 * u ** 2) + P["deep"] * .55 * u ** 2; r = np.exp(-(el / .12) ** 2)[..., None] * .5; C = C * (1 + (.24 * idn[..., None] - .12)) * (1 - .32 * sh[..., None]); C = C * (1 - r) + gold * r; y = (b + .016 * a * a) / 7.4; f = y - np.floor(y); B = P["belly"] * (.80 + .26 * f[..., None]); gr = np.exp(-(np.minimum(f, 1 - f) / .085) ** 2)[..., None]; B = B * (1 - .75 * gr) + P["bdark"] * .75 * gr; C = C * (1 - bel) + B * bel; C = C * (1 - rim * .8) + gold * rim * .8
    p.lay(m, C, p.dome(m, 20, 18) + (1 - bel[..., 0]) * .45 * np.sqrt(np.maximum(0, 1 - wj * wj)) + bel[..., 0] * 1.5 * np.sin(np.pi * f) ** .5, .34)
    for s in (-1, 1):
        for x, y1 in ((-7.6, 2.2), (7.6, 2.2), (0, 4.4)): p.rope([(s * 13 + x * .45, -6), (s * 13 + x * .85, y1 - 3), (s * 13 + x, y1)], [4.4, 4.0, 3.5], ramp(3, sk, bk, bk), 1.9, .5)      # три круглых пальца
        p.rope([(s * 11, -13), (s * 13, -6), (s * 13, -4)], [8.4, 8.2, 7.0], ramp(3, sk * .9, sk, sk), 2.0, .4)
        h = np.array([s * 17.0, -23.5]); q = curve([(s * 21, -45), (s * 30, -35), h], 14)
        for an in (150, 210, 180): d = np.array([s * -math.cos(math.radians(180 - an)) * 1.0, math.sin(math.radians(an))]); p.rope([h, h + d * 5, h + d * 9], [2.9, 2.6, 2.3], ramp(3, sk, bk, bk), 1.5, .4)
        p.rope(q, np.interp(np.linspace(0, 1, 14), [0, .5, 1], [7.4, 6.2, 4.8]), ramp(14, sk * .85, sk, bk), 2.0, .4)
    return over(small(light(p.G, P["rim"])), head(light(DF.face(SKIN[c], kind)[1], P["rim"])))


@lru_cache(None)
def wing(c):
    """Правое крыло раскрытым: перепонка в цвет гривы, косточки, золотые кончики."""
    P = PAL[SKIN[c]]; p = Clay(P); m = P["mane"]; T = [O_ + l * np.array([math.cos(A_ + b), math.sin(A_ + b)]) for l, b in ((74, 0.0), (66, .52), (50, 1.10))]; E = np.array([12.0, -20.0]); q = [O_]; X = T + [E]
    for i, t in enumerate(X):
        q.append(t)
        if i < 3: h = (t + X[i + 1]) / 2; q += list(curve([t, t * .5 + h * .5 + (O_ - h) * .10, h + (O_ - h) * .15, X[i + 1] * .5 + h * .5 + (O_ - h) * .10, X[i + 1]], 16)[1:-1])
    M = p.area(q); d = np.full(M.shape, 1e9); r = np.hypot(p.a - O_[0], p.b - O_[1])
    for t in T: v = t - O_; u = np.clip(((p.a - O_[0]) * v[0] + (p.b - O_[1]) * v[1]) / (v @ v), 0, 1); d = np.minimum(d, np.hypot(p.a - O_[0] - u * v[0], p.b - O_[1] - u * v[1]))
    ed = distance_transform_edt(M) / SB; k = np.clip(r / 70, 0, 1)[..., None]; C = m[0] * (1 - k) * 1.25 + m[1] * k; an = np.arctan2(p.b - O_[1], p.a - O_[0]); C = C * (1 - .16 * (.5 + .5 * np.cos(an * 34)) * np.clip((r - 12) / 20, 0, 1))[..., None]; w = np.exp(-(ed / 2.2) ** 2)[..., None] * .75; C = C * (1 - w) + m[2] * w; p.lay(M, C, 4.2 * np.exp(-(d / 7.5) ** 2) + np.minimum(ed, 2) * .5, .30, 2.0)
    for t, r0 in zip(T[::-1], (3.0, 3.4, 4.6)): p.rope(curve([O_, (O_ + t) / 2 + (0, -1.5), t], 12), np.linspace(r0, 1.7, 12), ramp(12, P["skin"], P["back"], P["gold"]), 1.7, .5)
    return small(light(p.G, P["rim"]))


@njit(cache=True, fastmath=True)
def flap(dst, src, px, py, zx, zy, rot, a, q, side):
    """Крыло: a — взмах (градусы, минус — вверх), q — 1 раскрыто, 0 сложено. side ±1."""
    h, w = src.shape[:2]; k = w / 184.0; cr, sr = math.cos(rot), math.sin(rot); an = math.radians(a * q + 62.0 * (1 - q)); L = .36 + 1.02 * q; S_ = L * (.55 + .45 * q); ca, sa = math.cos(an), math.sin(an); a0 = math.radians(-14.0); c0, s0 = math.cos(a0), math.sin(a0); e = (60 + 70 * q) * max(zx, zy); dim = .86 + .14 * math.cos(an - .2)
    for y in range(max(0, int(py - 160 * zy)), min(dst.shape[0], int(py + 76 * zy))):
        for x in range(max(0, int(px - e)), min(dst.shape[1], int(px + e))):
            dx, dy = x + .5 - px, y + .5 - py; u, v = (dx * cr + dy * sr) / zx * side - 13.0, (-dx * sr + dy * cr) / zy + 46.0
            if u < -40: continue
            m, n = (u * ca + v * sa) / L, (-u * sa + v * ca) / S_; X, Y = (m * c0 - n * s0 + 13.0 + 92.0) * k - .5, (m * s0 + n * c0 - 46.0 + 132.0) * k - .5; i, j = int(math.floor(X)), int(math.floor(Y))
            if i < 0 or j < 0 or i >= w - 1 or j >= h - 1: continue
            fu, fv = X - i, Y - j; q0 = q1 = q2 = q3 = 0.0
            for jj in range(2):
                for ii in range(2): g = (fu if ii else 1 - fu) * (fv if jj else 1 - fv); s = src[j + jj, i + ii]; q0 += s[0] * g; q1 += s[1] * g; q2 += s[2] * g; q3 += s[3] * g
            if q3 > 0: dst[y, x, 0] = min(255.0, dst[y, x, 0] * (1 - q3) + q0 * 255 * dim); dst[y, x, 1] = min(255.0, dst[y, x, 1] * (1 - q3) + q1 * 255 * dim); dst[y, x, 2] = min(255.0, dst[y, x, 2] * (1 - q3) + q2 * 255 * dim)


@njit(cache=True, fastmath=True)
def eyes(dst, px, py, zx, zy, rot, lx, ly, pu, ld, ink, skin, back, gold):
    """Два глаза: белок, янтарная радужка со щелью, блики, веко (0 — открыт, 1 — прищур, 2 — закрыт, 3 — радость)."""
    cr, sr = math.cos(rot), math.sin(rot); R = 11.5; z = .5 * (zx + zy); w = 1.5 + max(0.0, min(1.0, (pu - 3.9) / 2.7)) * 2.7; I = 8.3
    for sd in (-1, 1):
        ex, ey = 13.5 * sd, -70.0; cx, cy = px + ex * zx * cr - ey * zy * sr, py + ex * zx * sr + ey * zy * cr; e = (R + 4) * max(zx, zy)
        for y in range(max(0, int(cy - e)), min(dst.shape[0], int(cy + e) + 1)):
            for x in range(max(0, int(cx - e)), min(dst.shape[1], int(cx + e) + 1)):
                dx, dy = x + .5 - cx, y + .5 - cy; u, v = (dx * cr + dy * sr) / zx, (-dx * sr + dy * cr) / zy; r = math.hypot(u, v); al = c01((R + 1.7 - r) * z + .5)
                if al <= 0: continue
                k = c01((R - r) * z + .5); U, V = u / R, v / R; s = 1 - .30 * c01(-V * 1.3 - .25) - .16 * r / R; c0, c1, c2 = 1.0 * s, .965 * s, .88 * s; a, b = u - lx * 2.8, v - ly * 2.8; q = math.hypot(a, b); m = c01((I + 1.0 - q) * z + .5)
                if m > 0:
                    t = min(1.0, q / I); g = 1.10 + .34 * b / I; i0, i1, i2 = 1.0 * g, (.80 - .52 * t * t) * g, (.24 - .18 * t) * g; o = c01((q - I + 1.1) * z * .8 + .5) * .85; i0, i1, i2 = i0 * (1 - o) + .30 * o, i1 * (1 - o) + .05 * o, i2 * (1 - o) + .06 * o; n = c01((w * math.sqrt(max(0.0, 1 - (b / 7.3) ** 2)) - abs(a)) * z + .5) * (abs(b) < 7.3); i0, i1, i2 = i0 * (1 - n) + .06 * n, i1 * (1 - n) + .02 * n, i2 * (1 - n) + .08 * n; c0 += (i0 - c0) * m; c1 += (i1 - c1) * m; c2 += (i2 - c2) * m
                    n = c01((2.9 - math.hypot(a + 2.9, b + 3.3)) * z + .5); c0 += (1 - c0) * n; c1 += (1 - c1) * n; c2 += (1 - c2) * n; n = c01((1.4 - math.hypot(a - 3.0, b - 3.4)) * z + .5) * .75; c0 += (1 - c0) * n; c1 += (1 - c1) * n; c2 += (1 - c2) * n
                if ld > 0:
                    U = max(-1.0, min(1.0, U)); fl = 1 - U * U; edge = -.30 + .12 * fl if ld == 1 else 2.0; cov = c01((edge - V) * R * z + .5); D, sp, ri = lit(U * .72, V * .72, math.sqrt(max(.05, 1 - .52 * min(1.0, U * U + V * V))), 16.0); l = .46 + .74 * D; h = c01(-V * .9 - .1); L0, L1, L2 = ((skin[0] + (back[0] - skin[0]) * h) * l + sp * .3, (skin[1] + (back[1] - skin[1]) * h) * l + sp * .3, (skin[2] + (back[2] - skin[2]) * h) * l + sp * .3)
                    if ld == 1: n = c01((1.5 - abs((edge - V) * R - 2.6)) * z + .5); L0 += (gold[0] - L0) * n; L1 += (gold[1] - L1) * n; L2 += (gold[2] - L2) * n; n = c01((1.0 - abs((edge - V) * R)) * z + .5)
                    elif ld == 2: n = c01((1.5 - abs((V - .22 - .34 * fl) * R) / math.sqrt(1 + (.68 * U) ** 2)) * z + .5)
                    else: n = c01((1.7 - abs((V - .36 + .82 * fl) * R) / math.sqrt(1 + (1.64 * U) ** 2)) * z + .5) * c01((.84 - abs(U)) * R * z + .5)
                    c0 += (L0 - c0) * cov; c1 += (L1 - c1) * cov; c2 += (L2 - c2) * cov; c0 += (ink[0] - c0) * n; c1 += (ink[1] - c1) * n; c2 += (ink[2] - c2) * n
                c0, c1, c2 = ink[0] + (c0 - ink[0]) * k, ink[1] + (c1 - ink[1]) * k, ink[2] + (c2 - ink[2]) * k; dst[y, x, 0] = dst[y, x, 0] * (1 - al) + min(1.0, c0) * 255 * al; dst[y, x, 1] = dst[y, x, 1] * (1 - al) + min(1.0, c1) * 255 * al; dst[y, x, 2] = dst[y, x, 2] * (1 - al) + min(1.0, c2) * 255 * al


def one(k): return {"mane": mane, "body": body, "wing": wing}[k[0]](*k[1:])


def ready(cast):
    """cast — пары (расцветка, порода): лепим всё заранее в четыре руки и храним на диске, пока не изменился рисунок."""
    import multiprocessing as mp; from pathlib import Path
    F = Path(__file__).parent / "out/baby_hd.npz"; cast = sorted(set(cast)); K_ = [("mane", c, k) for c, k in cast] + [("body", c, k) for c, k in cast] + [("wing", c) for c in sorted({c for c, _ in cast})]; nm = lambda k: "_".join(map(str, k)); src = max(Path(q).stat().st_mtime for q in (__file__, DF.__file__))
    if F.exists() and F.stat().st_mtime > src: z = np.load(F); D = {n: z[n] for n in z.files}
    else: D = {}
    miss = [k for k in K_ if nm(k) not in D]
    if miss:
        with mp.get_context("fork").Pool(4) as p: D.update({nm(k): v for k, v in zip(miss, p.map(one, miss, chunksize=1))})
        F.parent.mkdir(parents=True, exist_ok=True); np.savez(F, **D)
    return {k: D[nm(k)] for k in K_}


COL = {c: tuple(np.asarray(PAL[p][n], float) for n in ("ink", "skin", "back", "gold")) for c, p in SKIN.items()}


def test(path):
    """Лист: все расцветки крупно и в размер кадра."""
    import time; from s6_birds import pose; f = np.zeros((860, 1640, 3), np.float32); t0 = time.time()
    D = ready([(c, k) for c in SKIN for k in (1, 2, 3)])
    for i, c in enumerate(SKIN):
        for row, (z, y) in enumerate(((2.05, 330), (.95, 500), (.95, 640), (.95, 790))): x = 125 + 232 * i; k = 1 / K; kd = 1 + (i + row) % 3; w = D["wing", c]; a, q = ((-14, 1), (34, 1), (-62, 1), (0, 0))[row]; [flap(f, w, x, y, z, z, 0.0, a, q, s) for s in (-1, 1)]; pose(f, D["mane", c, kd], x, y, z * k, z * k, 0.0); pose(f, D["body", c, kd], x, y, z * k, z * k, 0.0); eyes(f, x, y, z, z, 0.0, .5 * (row - 1), .3, 6.6 if row != 1 else 3.9, (0, 0, 1 + i % 2, 3)[row], *COL[c])
    print("секунд", round(time.time() - t0, 1)); Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).save(path, quality=88)


if __name__ == "__main__": import sys; test(sys.argv[1])
