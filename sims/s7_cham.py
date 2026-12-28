"""s2d07 №6 «Хамелеон»: становится тем, кого съел. Узор кожи растёт сам, как у живых зверей (Тьюринг: краска и антикраска расплываются с разной скоростью), волной от пасти до кончика хвоста. Откуда: Vivid xPtsWexEtdw, 1:51–2:36 (хамелеон ест мух, кожа меняется).
Своё: восемь разных жуков и бабочек — восемь разных кож: пчела, морфо, леопард, зебра, павлиний глаз, радуга, звёзды и полосы, светлячок; последний гасит свет, и хамелеон горит сам.
python3 s7_cham.py sim | sheet [сек…] | ref <кадры> | render"""
import math, sys
import cv2
import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, HERE, OUT, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, burst, line, dot, shine, disc, io, back, cl, mixp, stamp, shape, box, hue_rgb

SPEC = dict(tag="s7_cham", ref="Vivid xPtsWexEtdw, хамелеон меняет кожу от каждой мухи, 1:51–2:36")
X0, NX_, CELL, NS, NT, IT = 740, 1180, 3.0, 860, 104, 18                             # левый край рисунка, ширина; сетка кожи: длина и ширина в клетках по 3 px, снимков роста
HEAD = [(1508, 444), (1488, 414), (1450, 380), (1410, 336), (1350, 290), (1288, 246), (1236, 208), (1214, 232), (1220, 300), (1208, 370), (1206, 450), (1236, 520), (1300, 500), (1330, 474), (1420, 468), (1500, 456)]
JAW = [(1503, 458), (1420, 470), (1330, 476), (1296, 486), (1236, 500), (1250, 548), (1300, 546), (1362, 526), (1430, 500), (1486, 474)]
HINGE = np.array([1322.0, 482.0]); EYE = np.array([1390.0, 396.0]); LIP = np.array([1498.0, 456.0]); SPIRAL = np.array([992.0, 868.0])


def curve(P, n=60, closed=False):
    """Гладкая кривая через точки (Катмулл — Ром)."""
    P = np.asarray(P, float); Q = np.vstack([P[-1:], P, P[:2]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); u = np.linspace(0, 1, n, endpoint=False)[:, None]; o = [.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3) for a, b, c, d in zip(Q[:-3], Q[1:-2], Q[2:-1], Q[3:])]; o = np.vstack(o); return o if closed else np.vstack([o, P[-1:]])


def spine():
    """Хребет: от шеи через спину в хвост и спиралью внутрь. → точки, полуширина, путь от носа."""
    P = [(1300, 428, 78), (1216, 424, 108), (1120, 442, 130), (1030, 494, 128), (955, 574, 104), (904, 664, 72), (877, 756, 52)]; a = np.linspace(math.pi - .42, math.pi - 2 * math.pi * 2.46, 44); r = 122 * (1 - np.linspace(0, 1, 44) * .84); w = 46 * (1 - np.linspace(0, 1, 44) * .80); P += [(SPIRAL[0] + q * math.cos(b), SPIRAL[1] + q * math.sin(b), v) for q, b, v in zip(r, a, w)]; Q = curve(P, 40); s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q[:, :2], axis=0).T))] + 200; return Q[:, :2], Q[:, 2], s


LIMBS = dict(farf=[(1196, 520, 34), (1256, 600, 25), (1300, 668, 21)], farr=[(1000, 610, 36), (952, 668, 26), (930, 718, 21)], nearf=[(1214, 500, 44), (1156, 596, 31), (1196, 690, 23)], nearr=[(1002, 588, 52), (1078, 648, 33), (1030, 706, 24)])


def field(k, seed):
    """Узор кожи растёт из шума: ближняя краска усиливает себя, дальняя гасит. → снимки роста (IT, NT, NS), 0…1."""
    rg = np.random.default_rng(seed); near, far, bias, gain = {1: ((7.0, 4.2), (13, 7.6), .0, 9), 2: ((3.1, 3.1), (5.6, 5.6), .0, 9), 3: ((3.4, 3.4), (6.2, 6.2), -.075, 9), 4: ((3.2, 3.9), (5.6, 7.0), .0, 10), 5: ((4.8, 4.8), (8.6, 8.6), -.112, 9), 6: ((2.4, 5.0), (4.4, 9), .0, 9), 7: ((2, 2), (4, 4), 0, 9), 8: ((3.3, 3.3), (5.9, 5.9), .015, 10), 0: ((3.6, 3.6), (6.6, 6.6), -.05, 6)}[k]; u = rg.uniform(.42, .58, (NT, NS)); o = []
    for i in range(IT): d = gaussian_filter(u, near, mode="reflect") - gaussian_filter(u, far, mode="reflect") + bias * min(1, i / 5); d /= max(.02, np.abs(d).max()); u = 1 / (1 + np.exp(-gain * d * 1.35)); o.append(gaussian_filter(u, 3.1 if k == 5 else .7))
    o = np.stack(o); return (np.clip(o / np.percentile(o[-1], 99.3), 0, 1) if k == 5 else o).astype(np.float32)


def maps():
    """Рисунок зверя без цвета: для каждой точки — где она на коже (вдоль, поперёк), свет, чернила, прозрачность. Слои: дальние лапы, тело, челюсть, голова, ближние лапы."""
    f = OUT / "cham_maps.npz"
    if f.exists() and f.stat().st_mtime > (HERE / "s7_cham.py").stat().st_mtime: z = np.load(f); return {k: z[k] for k in z.files}
    k = 2; h, w = H * k, NX_ * k; yy, xx = np.mgrid[:h, :w]; X, Y = (xx + .5) / k + X0, (yy + .5) / k; G = np.c_[X.ravel(), Y.ravel()]; rg = np.random.default_rng(3); o = {}; q = lambda P: [np.round((np.asarray(P, float) - (X0, 0)) * k * 16).astype(np.int32)]; pt = rg.uniform((X0, 0), (X0 + NX_, H), (21000, 2)); d2, _ = cKDTree(pt).query(G, k=2, workers=2); scale = (d2[:, 1] - d2[:, 0]).reshape(h, w); scale = np.clip(scale / 3.0, 0, 1); big = rg.uniform((X0, 0), (X0 + NX_, H), (2600, 2)); d1, _ = cKDTree(big).query(G, workers=2); d1 = d1.reshape(h, w); knob = np.clip(1 - d1 / 6.2, 0, 1)

    def tube(P, hw, s, crest=0.0):
        t = cKDTree(P); d, i = t.query(G, workers=2, distance_upper_bound=150); ok = np.isfinite(d); i = np.where(ok, i, 0); T = np.gradient(P, axis=0); T /= np.hypot(*T.T)[:, None]; e = G - P[i]; side = e[:, 0] * T[i, 1] - e[:, 1] * T[i, 0]; c = np.where(ok, np.sign(side) * d, 999.0); wd = hw[i]
        if crest: tri = np.abs(((s[i] / 21.0) % 1) - .5) * 2; wd = wd + np.where(c < 0, crest * tri * np.interp(s[i], [200, 260, 760, 1100, 1500], [.4, 1, 1, .5, .15]), 0)
        return [v.reshape(h, w) for v in (s[i], c, wd, np.where(ok, d, 999.0))]
    def layer(name, S, T, wd, sd, sh, extra=0, root=1.0):
        """sd — до края внутри, px: чернильный контур, свет с чешуёй."""
        a = np.clip(sd * k * .5 + .5, 0, 1) * root; ink = np.clip((4.4 - sd) / 1.6, 0, 1) * np.clip(root * 2 - 1, 0, 1); sh = sh * (.84 + .20 * scale) * (1 + .16 * knob); ink = np.maximum(ink, extra); m = lambda v: v.reshape(H, k, NX_, k).mean((1, 3)); A = m(a); den = np.maximum(A, 1e-6); o[name] = np.stack([m(S * a) / den, m(T * a) / den, m(sh * a) / den, m(ink * a) / den, A]).astype(np.float32)
    P, hw, s = spine(); S, T, wd, d = tube(P, hw, s, 11.0); n = np.clip(T / np.maximum(wd, 1), -1, 1); lit = .70 + .42 * np.sqrt(np.clip(1 - (n + .18) ** 2, 0, 1)) - .20 * np.clip(n - .35, 0, 1) + .10 * np.clip(.6 - np.abs(n + .45), 0, 1); rib = .06 * np.sin(S / 15.5) * np.clip(1 - np.abs(n), 0, 1) * np.interp(S, [260, 340, 640, 760], [0, 1, 1, 0]); ring = .05 * np.sin(S / 6.2) * (S > 860); layer("body", S, T, wd, wd - d, lit + rib + ring)
    for nm, L in LIMBS.items():
        Q = curve(L, 40); p, r = Q[:, :2], Q[:, 2].copy(); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; r *= 1 - .10 * np.sin(np.pi * l / l[-1]); j = np.argmin(np.hypot(*(P - p[0]).T)); S, T, wd, d = tube(p, r, l + s[j]); sd = wd - d; toe = np.full((h, w), -99.0); e = p[-1]
        for a, (dx, dy, rr) in enumerate(((-21, 15, 17), (19, 14, 18), (-26, 34, 12), (25, 33, 13))): toe = np.maximum(toe, rr - np.hypot(X - e[0] - dx, (Y - e[1] - dy) * .82))
        gap = np.clip(1.8 - np.abs(X - e[0] + 1), 0, 1) * (Y > e[1] + 12) * (toe > 0); sd2 = np.maximum(sd, toe); n = np.clip(T / np.maximum(wd, 1), -1, 1); lit = .74 + .36 * np.sqrt(np.clip(1 - n ** 2 * .9, 0, 1)); S = np.where(toe > sd, l[-1] + s[j], S); T = np.where(toe > sd, X - e[0], T); lit = np.where(toe > sd, .96, lit); fade = np.clip(l[-1], 0, 1); l0 = S - s[j]; rt = np.ones((h, w)) if nm.startswith("far") else np.clip((sd - 2) / 13, 0, 1) * np.clip(1 - l0 / 60, 0, 1) + np.clip(l0 / 60, 0, 1); rt = np.where(toe > sd, 1.0, np.clip(rt, 0, 1)); layer(nm, S, T, wd, sd2, lit * (.62 if nm.startswith("far") else 1.06), gap, rt)
    for nm, Q in (("jaw", JAW), ("head", HEAD)):
        m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, q(curve(Q, 30, True)), 1, cv2.LINE_8, 4); D = (cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)) / k; S = np.clip(1508 - X, 0, 400) * .72; T = (Y - np.interp(X, [1210, 1508], [400, 450])) * .9; up = np.clip((520 - Y) / 300, 0, 1); lit = .80 + .26 * up + .10 * np.clip(D / 26, 0, 1); ex = np.zeros((h, w))
        if nm == "head":
            for L in ([(1494, 424), (1440, 376), (1404, 340), (1340, 300), (1270, 262), (1240, 236)], [(1322, 474), (1270, 440), (1240, 390), (1238, 330), (1240, 260)], [(1504, 436), (1460, 440), (1440, 452)]):
                C = curve(L, 30); d, _ = cKDTree(C).query(G, workers=2); d = d.reshape(h, w); bead = .5 + .5 * np.sin((X + Y * .8) / 3.4); lit = lit + .20 * np.exp(-(d / 5.5) ** 2) * bead; ex = np.maximum(ex, .55 * np.clip(1.4 - np.abs(d - 8.5), 0, 1))
            ex = np.maximum(ex, np.clip(2.0 - np.hypot((X - 1486) / 1.0, (Y - 426) / .7) * .55, 0, 1))
        else: lit = lit * .94; ex = .4 * np.clip(1.3 - np.abs((X * .25 + Y) % 13 - 6), 0, 1) * (D > 9) * (X < 1420)
        layer(nm, S, T, S * 0 + 80, D, lit, ex)
    np.savez(f, **o); return o


@njit(cache=True)
def tint(k, s, t, v, tm, o):
    """Цвет кожи k в точке (s вдоль, t поперёк, v — узор 0…1)."""
    e = cl((v - .5) * 5 + .5); r = g = b = 0.0
    if k == 0: q = cl((v - .55) * 4); r, g, b = 86 - 34 * q, 186 - 52 * q, 62 + 4 * q; u = cl((t - 30) / 60); r += 80 * u; g += 34 * u; b += 30 * u
    elif k == 1: r, g, b = 255 - 229 * e, 200 - 180 * e, 22 - 6 * e
    elif k == 2: u = cl((t + 120) / 240); q = cl((v - .60) * 6); r, g, b = (16 + 20 * u) * (1 - q) + 6 * q, (96 + 130 * u) * (1 - q) + 10 * q, 255 * (1 - q) + 30 * q; w = cl((.16 - v) * 14); r += (190 - r) * w; g += (246 - g) * w; b += (255 - b) * w
    elif k == 3:
        r, g, b = 246.0, 172.0, 66.0; u = cl((t - 20) / 70); g += 50 * u; b += 110 * u; q = cl((v - .30) * 8) * cl((.80 - v) * 8); r, g, b = r + (44 - r) * q, g + (24 - g) * q, b + (14 - b) * q; w = cl((v - .80) * 9); r, g, b = r + (206 - r) * w, g + (104 - g) * w, b + (26 - b) * w
    elif k == 4: r = g = b = 246 - 226 * e; b += 6
    elif k == 5:
        r, g, b = 12.0, 120.0, 118.0
        for lo, cr, cg, cb in ((.18, 40.0, 206.0, 120.0), (.42, 255.0, 196.0, 40.0), (.60, 18.0, 30.0, 120.0), (.78, 60.0, 190.0, 255.0), (.93, 12.0, 14.0, 44.0)): q = cl((v - lo) * 14); r, g, b = r + (cr - r) * q, g + (cg - g) * q, b + (cb - b) * q
    elif k == 6:
        h = ((s * .0021 + t * .0009 + .97) % 1.0) * 6; i = int(h); u = h - i; c = (cl(abs((h - 3)) - 1), cl(2 - abs(h - 2)), cl(2 - abs(h - 4))); q = .62 + .50 * cl(v * 1.1); r, g, b = (30 + 225 * c[0]) * q, (30 + 225 * c[1]) * q, (40 + 215 * c[2]) * q
    elif k == 7:
        if s < 360:
            r, g, b = 24.0, 44.0, 134.0; a, c = s / 38.0, (t + 400) / 33.0; j = math.floor(c); a += .5 * (j % 2); dx, dy = (a - math.floor(a) - .5) * 38, (c - j - .5) * 33; d = math.hypot(dx, dy); an = math.atan2(dx, -dy); m = 2 * math.pi / 5; p = abs((an + m / 2) % m - m / 2); R_ = 11.5 * .40 / max(.2, math.cos(p) * .40 + math.sin(p) * .86 * 1.05); q = cl(R_ - d + .5); r, g, b = r + (252 - r) * q, g + (252 - g) * q, b + (255 - b) * q
        else: w = 17.0 if s < 900 else max(5.6, 17.0 - (s - 900) * .0105); q = cl((math.sin((t + w / 2) * math.pi / w)) * w * .30 + .5); r, g, b = 214 + 38 * q, 26 + 226 * q, 44 + 208 * q
    else:                                                                             # светлячок: полосы горят изнутри, край бирюзовый, свет бежит от носа к хвосту
        q = cl((v - .54) * 7); w = cl(1 - abs(v - .47) * 6.0); p = .74 + .26 * math.sin(tm * 5.2 - s * .011); r, g, b = 9 + 211 * q * p, 20 + 235 * q * p, 26 + 44 * q * p; r, g, b = r * (1 - w) + 22 * p * w, g * (1 - w) + 214 * p * w, b * (1 - w) + 176 * p * w
    o[0], o[1], o[2] = r, g, b


@njit(cache=True)
def look(F, s, t, tau):
    """Узор в точке кожи через tau секунд после волны (снимки роста, сглажено)."""
    a, b = min(max(s / CELL, 0.0), NS - 1.001), min(max(t / CELL + NT / 2, 0.0), NT - 1.001); c = min(max(tau / .42 * (IT - 1), 0.0), IT - 1.001); i, j, k = int(a), int(b), int(c); u, v, w = a - i, b - j, c - k; o = 0.0
    for n in range(2): m = k + n; q = (F[m, j, i] * (1 - u) + F[m, j, i + 1] * u) * (1 - v) + (F[m, j + 1, i] * (1 - u) + F[m, j + 1, i + 1] * u) * v; o += q * (w if n else 1 - w)
    return o


@njit(cache=True)
def paint(dst, M, inv, F, k0, k1, tw, speed, tm, dark):
    """Слой зверя на экран: место на коже → старая кожа k0 до волны, новая k1 после; свет, контур."""
    ho, wo = M.shape[1:]; A, B_, Q = np.zeros(3), np.zeros(3), np.zeros(4); x0, x1, y0, y1 = 740, 1920, 0, 1080
    for y in range(y0, y1):
        for x in range(x0, x1):
            X, Y = x + .5, y + .5; u = inv[0, 0] * X + inv[0, 1] * Y + inv[0, 2] - 740 - .5; v = inv[1, 0] * X + inv[1, 1] * Y + inv[1, 2] - .5; i, j = int(math.floor(u)), int(math.floor(v))
            if i < 0 or j < 0 or i >= wo - 1 or j >= ho - 1: continue
            fu, fv = u - i, v - j; w00, w01, w10, w11 = (1 - fu) * (1 - fv), fu * (1 - fv), (1 - fu) * fv, fu * fv; a00, a01, a10, a11 = M[4, j, i] * w00, M[4, j, i + 1] * w01, M[4, j + 1, i] * w10, M[4, j + 1, i + 1] * w11; a = a00 + a01 + a10 + a11
            if a <= .003: continue
            for c in range(4): Q[c] = (M[c, j, i] * a00 + M[c, j, i + 1] * a01 + M[c, j + 1, i] * a10 + M[c, j + 1, i + 1] * a11) / a
            s, t, sh, ink = Q[0], Q[1], Q[2], Q[3]; tau = tw - s / speed; e = cl(tau * 14 + .5)
            if e < 1: tint(k0, s, t, look(F[k0], s, t, 9.0), tm, A)
            if e > 0: tint(k1, s, t, look(F[k1], s, t, tau), tm, B_)
            glow = math.exp(-(tau * 13) ** 2) * (1.0 if k0 != k1 else 0.0)
            neon = e if k1 == 8 else 0.0
            for c in range(3):
                q = (A[c] if e < 1 else 0.0) * (1 - e) + (B_[c] if e > 0 else 0.0) * e; q = q * (sh * (1 - neon) + neon * (.62 + .38 * sh)) * dark; q += (255 - q) * .72 * glow; q += (10.0 + 3 * c - q) * ink * (.93 - .30 * neon); dst[y, x, c] += (min(255.0, q) - dst[y, x, c]) * a


EAT = [1.75, 4.05, 6.40, 8.75, 11.10, 13.45, 15.80, 18.25]; END = 21.9; SHOT, REEL, WAVE = .10, .27, .36; TOTAL = 2060.0; SPEED = TOTAL / .95
SPOT = np.array([(1690, 330), (1800, 500), (1650, 190), (1838, 610), (1720, 130), (1850, 350), (1700, 600), (1800, 230)], float)
FROM = np.array([(1560, 60), (1990, 300), (1500, -90), (1990, 800), (1980, -60), (1990, 560), (1960, 760), (1990, 60)], float)


@njit(cache=True)
def pose(dst, src, inv, x0, y0, x1, y1, al):
    """Картинка (RGBA premultiplied) с любым растяжением: крылья складываются."""
    h, w = src.shape[:2]
    for y in range(max(0, y0), min(dst.shape[0], y1)):
        for x in range(max(0, x0), min(dst.shape[1], x1)):
            u = inv[0, 0] * (x + .5) + inv[0, 1] * (y + .5) + inv[0, 2] - .5; v = inv[1, 0] * (x + .5) + inv[1, 1] * (y + .5) + inv[1, 2] - .5; i, j = int(math.floor(u)), int(math.floor(v))
            if i < 0 or j < 0 or i >= w - 1 or j >= h - 1: continue
            fu, fv = u - i, v - j; w0, w1, w2, w3 = (1 - fu) * (1 - fv), fu * (1 - fv), (1 - fu) * fv, fu * fv; a = (src[j, i, 3] * w0 + src[j, i + 1, 3] * w1 + src[j + 1, i, 3] * w2 + src[j + 1, i + 1, 3] * w3) * al
            if a > 0:
                for c in range(3): dst[y, x, c] = dst[y, x, c] * (1 - a) + (src[j, i, c] * w0 + src[j, i + 1, c] * w1 + src[j + 1, i, c] * w2 + src[j + 1, i + 1, c] * w3) * 255 * al


def art(fn, w, h, k=4):
    """Рисунок в клетке w×h px экрана, вдвое крупнее экрана; fn(рисовалка, перевод точек, картинка)."""
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), lambda P: [(x * k, y * k) for x, y in P], im, k); a = np.asarray(im, np.float32) / 255; a[..., :3] *= a[..., 3:]; q = k // 2; return a.reshape(h * 2, q, w * 2, q, 4).mean((1, 3))


FORE, HIND = curve([(0, 100), (14, 52), (52, 14), (94, 10), (104, 34), (84, 72), (44, 96)], 12, True), curve([(0, 104), (44, 100), (84, 118), (88, 152), (62, 184), (30, 172), (8, 132)], 12, True)
LONGF, LONGH = curve([(0, 100), (20, 70), (70, 34), (112, 26), (116, 46), (84, 78), (40, 98)], 12, True), curve([(0, 104), (46, 98), (92, 106), (96, 126), (62, 140), (20, 130)], 12, True)


def wing(kind):
    """Правое крыло, корень слева посередине (0, 102); клетка 124×204."""
    from PIL import Image, ImageDraw
    F_, Hh = (LONGF, LONGH) if kind == 4 else (FORE, HIND); c = {2: ((24, 128, 255), (8, 14, 44)), 3: ((250, 176, 70), (70, 34, 14)), 4: ((18, 18, 24), (18, 18, 24)), 5: ((18, 134, 128), (8, 40, 56))}[kind]

    def fn(d, q, im, k):
        for P in (Hh, F_):
            C = P.mean(0); d.polygon(q(P), fill=(*c[1], 255)); I = C + (P - C) * .84; m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(q(I), fill=255); sh = Image.new("RGBA", im.size, (*c[0], 255)); e = ImageDraw.Draw(sh); o = lambda x, y, r, col: e.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=(*col, 255)); F2 = P is F_
            if kind == 2: [e.line(q([(0, 102), p]), fill=(10, 60, 190, 255), width=int(1.6 * k)) for p in I[::9]]; e.ellipse([(C[0] - 30) * k, (C[1] - 26) * k, (C[0] + 18) * k, (C[1] + 22) * k], fill=(96, 206, 255, 120))
            if kind == 3: rg = np.random.default_rng(5); [(o(x, y, r, (52, 26, 12)), o(x, y, r * .5, (206, 104, 26))) for x, y, r in zip(rg.uniform(8, 104, 26), rg.uniform(14, 184, 26), rg.uniform(4.5, 8.5, 26))]
            if kind == 4: [e.line(q([(8 + 22 * j, 150), (52 + 26 * j, 10)]), fill=(248, 248, 252, 255), width=int(7 * k)) for j in range(-2, 5)]
            if kind == 5: x, y, r = (76, 40, 18) if F2 else (60, 150, 17); [o(x, y, r * w_, cc) for w_, cc in ((1.25, (255, 226, 120)), (1.0, (255, 190, 40)), (.72, (18, 30, 120)), (.45, (60, 190, 255)), (.2, (240, 250, 255)))]; [e.line(q([(0, 102), p]), fill=(10, 92, 96, 255), width=int(1.3 * k)) for p in I[::12]]
            im.paste(sh, (0, 0), m)
            if kind in (2, 5): [d.ellipse([(x - 2.1) * k, (y - 2.1) * k, (x + 2.1) * k, (y + 2.1) * k], fill=(244, 248, 255, 255)) for x, y in (C + (P - C) * .92)[4:-14:6]]
            d.line(q(np.vstack([P, P[:1]])), fill=(6, 8, 14, 255), width=int(1.8 * k), joint="curve")
    return art(fn, 124, 204)


def body(kind):
    """Туловище сверху, головой вверх: клетка 60×110, середина (30, 55)."""
    from PIL import Image, ImageDraw
    def fn(d, q, im, k):
        o = lambda x, y, a, b, col: d.ellipse([(x - a) * k, (y - b) * k, (x + a) * k, (y + b) * k], fill=(*col, 255)); ln = lambda P, col, w: d.line(q(P), fill=(*col, 255), width=int(w * k), joint="curve")
        def band(cx, cy, a, b, paint): m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse([(cx - a) * k, (cy - b) * k, (cx + a) * k, (cy + b) * k], fill=255); sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); paint(ImageDraw.Draw(sh)); im.paste(sh, (0, 0), Image.fromarray((np.asarray(m) * (np.asarray(sh)[..., 3] > 0)).astype(np.uint8)))
        if kind in (1, 6, 7, 8): [ln([(30 + s * 8, y), (30 + s * 19, y + dy), (30 + s * 24, y + dy * 2.2)], (14, 14, 18), 2.2) for s in (-1, 1) for y, dy in ((40, -7), (52, 2), (64, 8))]
        for s in (-1, 1): ln(curve([(30 + s * 3, 24), (30 + s * 9, 12), (30 + s * 16, 5)], 10), (16, 16, 22), 1.9); o(30 + s * 16, 5, 2.4, 2.4, (16, 16, 22))
        if kind == 1: o(30, 28, 9, 8, (20, 18, 22)); o(30, 42, 12.5, 11, (240, 176, 30)); o(30, 40, 10, 8, (255, 206, 70)); o(30, 71, 15, 25, (18, 16, 20)); band(30, 71, 13.6, 23.5, lambda e: [e.rectangle([0, (y) * k, 60 * k, (y + 6.4) * k], fill=(255, 204, 26, 255)) for y in (51, 63.4, 75.8, 88)]); d.polygon(q([(28, 95), (32, 95), (30, 103)]), fill=(20, 18, 22, 255))
        elif kind in (2, 3, 4, 5): c = {2: (14, 20, 46), 3: (120, 66, 26), 4: (16, 16, 22), 5: (30, 44, 60)}[kind]; o(30, 28, 6.4, 6.4, c); o(30, 44, 7.6, 13, c); o(30, 72, 5.2, 22, c); [o(30, y, 3.4, 1.5, tuple(int(v + (255 - v) * .42) for v in c)) for y in (40, 48, 60, 68, 76, 84)]
        elif kind == 8: o(30, 26, 9, 8, (34, 24, 22)); o(30, 38, 12, 9, (214, 70, 40)); o(30, 62, 14, 24, (30, 24, 26)); o(30, 84, 11.5, 13, (206, 255, 70)); o(30, 86, 7, 8, (250, 255, 190)); ln([(30, 44), (30, 78)], (70, 60, 56), 1.5)
        else: o(30, 25, 9.5, 8.5, (18, 20, 30)); o(30, 60, 16, 28, (26, 22, 34))
        [o(30 + s * 4.6, 23.5, 2.3, 2.3, (240, 244, 250)) for s in (-1, 1)] if kind in (1, 6, 7, 8) else None
    return art(fn, 60, 110)


def elytron(kind):
    """Правое надкрылье жука: корень вверху слева (6, 8); клетка 44×84."""
    from PIL import Image, ImageDraw
    P = curve([(6, 6), (22, 10), (34, 30), (34, 54), (22, 74), (8, 80), (5, 44)], 12, True)
    def fn(d, q, im, k):
        d.polygon(q(P), fill=(12, 12, 20, 255)); C = P.mean(0); I = C + (P - C) * .90; m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(q(I), fill=255); sh = Image.new("RGBA", im.size, (24, 44, 134, 255)); e = ImageDraw.Draw(sh)
        if kind == 6: [e.rectangle([0, y * k, 44 * k, (y + 1.2) * k], fill=(*[int(v) for v in hue_rgb((y / 84 * .86) % 1.0)], 255)) for y in np.arange(0, 84, 1.0)]
        if kind == 7: [e.rectangle([0, y * k, 44 * k, (y + 5.2) * k], fill=((214, 26, 44, 255) if j % 2 == 0 else (252, 252, 255, 255))) for j, y in enumerate(np.arange(4, 84, 5.2))]
        if kind == 1: pass
        im.paste(sh, (0, 0), m)
        if kind == 6: d.ellipse([12 * k, 16 * k, 19 * k, 46 * k], fill=(255, 255, 255, 120))
    return art(fn, 44, 84)


class Scene(Fast):
    NO = 6; ROWS = [[("IT TURNS INTO", WHITE)], [("WHATEVER IT EATS.", WHITE)], [("WHAT WILL THE", WHITE)], [("LAST BUG DO?", RED)]]; LABEL = "BUGS EATEN"; SIZE = 74; EVERY = 1

    def setup(s):
        s.M = maps(); s.F = np.stack([field(k, 46 if k == 5 else 40 + k) for k in range(9)]); s.wg = {k: wing(k) for k in (2, 3, 4, 5)}; s.bd = {k: body(k) for k in range(1, 9)}; s.el = {k: elytron(k) for k in (6, 7)}; s.last(EAT[-1] + WAVE + .55, "IT GLOWS!"); s.sp = spine(); rg = np.random.default_rng(6); s.fl = rg.uniform(0, 1, (46, 6))

    def swayed(s, t, k=0):
        a = .010 * math.sin(t * 2.3) + .006 * math.sin(t * 5.1 + 1); dx = 4.5 * math.sin(t * 2.3 + .4)
        for e in EAT:
            u = t - e
            if -.34 < u < 0: a += .016 * math.sin(math.pi * (u + .34) / .34)                # перед выстрелом подаётся вперёд
            if .30 < u < .95: a -= .012 * math.sin(math.pi * (u - .30) / .65)
        c, n = math.cos(a), math.sin(a); p = np.array([1110.0, 735.0]); return np.array([[c, -n, p[0] + dx * .4 - c * p[0] + n * p[1]], [n, c, p[1] - n * p[0] - c * p[1]]])

    def where(s, k, t):
        """Место жучка k: прилетает издали, порхает вокруг своей точки."""
        u = np.clip((t - (EAT[k] - 2.15)) / 1.75, 0, 1); e = 1 - (1 - u) ** 2.4; a = 1.0 - .72 * u; w = t * 5.2 + k * 1.7; return FROM[k] + (SPOT[k] - FROM[k]) * e + np.array([60 * math.sin(w * .8) + 16 * math.sin(w * 2.3), 44 * math.sin(w * 1.1 + 1) + 14 * math.cos(w * 2.7)]) * a

    def insect(s, f, k, x, y, an, t, z=1.0):
        """Жучок сверху: крылья складываются взмахом; светлячок светится."""
        c, n = math.cos(an), math.sin(an); fl = abs(math.cos(t * {1: 60, 2: 13, 3: 17, 4: 12, 5: 14}.get(k, 50))); r = int(170 * z)
        def put(src, ox, oy, sx, rot=0.0):                                         # ox, oy — где корень на рисунке, px экрана; sx — раскрытие
            cr, nr = math.cos(rot), math.sin(rot); L_ = np.array([[c * cr - n * nr, -c * nr - n * cr], [n * cr + c * nr, -n * nr + c * cr]]) @ np.diag([sx * z / 2, z / 2]); M = np.c_[L_, np.array([x, y]) - L_ @ np.array([ox * 2, oy * 2])]; pose(f, src, cv2.invertAffineTransform(M), int(x - r), int(y - r), int(x + r), int(y + r), 1.0)
        if k in s.wg: [put(s.wg[k], 0, 112, sd * (.30 + .70 * fl)) for sd in (-1, 1)]
        else:
            for sd in (-1, 1):
                for a, l, w in ((.95, 58, 17), (1.45, 44, 14)): a = sd * (a + .35 * fl); d = np.array([math.sin(a), -math.cos(a) * .7]); d = np.array([c * d[0] - n * d[1], n * d[0] + c * d[1]]); m = np.array([-d[1], d[0]]); b = np.array([x, y]) - np.array([-n, c]) * 12 * z; P = [b + d * l * z * u + m * w * z * math.sin(math.pi * u ** .8) * q for q in (1, -1) for u in (np.linspace(0, 1, 9) if q == 1 else np.linspace(1, 0, 9))]; shape(f, P, (206, 232, 250), None, .42)
        if k == 8: q = np.array([x, y]) + np.array([-n, c]) * 30 * z; shine(f, q[0], q[1], 150 * z, np.array([206, 255, 80.0]), .75 * (.7 + .3 * math.sin(t * 9)))
        put(s.bd[k], 30, 55, 1.0)
        if k in s.el: [put(s.el[k], 6, 8 + 18, sd * 1.0, sd * -.50) for sd in (-1, 1)]

    def branch(s, f, dim, glow):
        """Сук: кора, сучок, листья; в темноте его освещает только зверь."""
        q = lambda x: 640 + (1920 - x) * .116 + 7 * np.sin(x / 96.0); x = np.linspace(808, 1935, 60); P = np.c_[x, q(x)]; w = lambda a: tuple(int(v * dim + g * glow) for v, g in zip(a, (90, 130, 30))); line(f, P, 58, w((30, 16, 10)), w0=20); line(f, P, 49, w((116, 72, 42)), w0=13); line(f, P + (0, -13), 12, w((164, 110, 66)), .9, w0=3); line(f, P + (0, 14), 9, w((74, 42, 24)), .9, w0=3); rg = np.random.default_rng(3)
        for j in range(34): a = rg.uniform(860, 1900); b = rg.uniform(-16, 18); l = rg.uniform(18, 60); u = np.linspace(0, 1, 6); line(f, np.c_[a + l * u, q(a + l * u) + b + 3 * np.sin(3 * u + j)], 2.4, w((58, 32, 18)), .8)
        for a, sd, z in ((1500, 1, 1.0), (1655, -1, 1.15), (1770, 1, .9), (1860, -1, 1.0)): r = np.array([a, q(a) + (20 if sd > 0 else -20)]); d = np.array([.55, sd * .84]); m = np.array([-d[1], d[0]]); u = np.linspace(0, 1, 14); L_ = 104 * z; e = np.vstack([r + np.outer(u, d) * L_ + np.outer(np.sin(np.pi * u ** .75) * 25 * z, m), (r + np.outer(u, d) * L_ - np.outer(np.sin(np.pi * u ** .75) * 25 * z, m))[::-1]]); shape(f, e, w((40, 128, 62)), w((22, 84, 44))); line(f, np.vstack([e, e[:1]]), 3, w((8, 34, 20))); line(f, [r, r + d * L_], 2.6, w((120, 196, 104)))

    def draw(s, f, i, t):
        M = s.swayed(t); T = lambda p: M[:, :2] @ np.asarray(p, float) + M[:, 2]; inv = cv2.invertAffineTransform(M); k = sum(t >= e + WAVE for e in EAT); k0, k1, tw = (0, 0, 9.0) if k == 0 else (k - 1, k, t - EAT[k - 1] - WAVE); night = float(io((t - EAT[-1] - WAVE) / .8)); jw = 0.0; n = next((j for j, e in enumerate(EAT) if t < e + REEL), None)
        for e in EAT:
            u = t - e
            if -.36 < u < REEL + .10: jw = 17 * io((u + .36) / .22) * (1 - io((u - REEL + .02) / .12))
        if night > 0:
            P, hw, S = s.sp
            for (x, y), v, r in [((1440, 420), 60, 70), ((1330, 380), 130, 100), ((1262, 290), 170, 70)] + list(zip(P[::36], S[::36], hw[::36])): x, y = T((x, y)); shine(f, x, y, 170 + 2.0 * r, np.array([120, 235, 70.0]), .20 * float(io((tw - v / SPEED) / .35)) * (.80 + .20 * math.sin(5.2 * t - v * .011)))
        for nm in ("farf", "farr"): paint(f, s.M[nm], inv, s.F, k0, k1, tw, SPEED, t, 1.0)
        s.branch(f, 1 - .72 * night, .22 * night); paint(f, s.M["body"], inv, s.F, k0, k1, tw, SPEED, t, 1.0); lip = T(LIP); hg = T(HINGE)
        if jw > .4: a = math.radians(jw); c_, n_ = math.cos(a), math.sin(a); d = np.array([1490.0, 474.0]) - HINGE; e = T(HINGE + np.array([d[0] * c_ - d[1] * n_, d[0] * n_ + d[1] * c_])); shape(f, [hg + (0, -8), T((1420, 462)), lip, e, hg + (6, 8)], (150, 34, 58), (90, 14, 34))
        a = math.radians(jw); c_, n_ = math.cos(a), math.sin(a); J = np.array([[c_, -n_, HINGE[0] - c_ * HINGE[0] + n_ * HINGE[1]], [n_, c_, HINGE[1] - n_ * HINGE[0] - c_ * HINGE[1]], [0, 0, 1]]); jinv = cv2.invertAffineTransform((np.vstack([M, [0, 0, 1]]) @ J)[:2]); ton = None
        if n is not None and EAT[n] - SHOT < t < EAT[n] + REEL:
            u = t - EAT[n]; q = s.where(n, EAT[n]); r = 1 - (1 - (u + SHOT) / SHOT) ** 2 if u < 0 else 1 - io(u / REEL) ** 1.0; mo = lip + (hg - lip) * .10 + (0, 9); tip = mo + (q - mo) * r; v = np.linspace(0, 1, 26); sag = (34 * math.sin(math.pi * min(1, max(0, u) / REEL)) + 5 * math.sin(40 * u)) * r; P = mo + np.outer(v, tip - mo) + np.c_[0 * v, sag * np.sin(np.pi * v)]; line(f, P, 21, (92, 16, 36)); line(f, P, 15, (236, 112, 138)); line(f, P + (0, -3), 4, (255, 196, 206), .85); ton = tip
        paint(f, s.M["jaw"], jinv, s.F, k0, k1, tw, SPEED, t, 1.0); paint(f, s.M["head"], inv, s.F, k0, k1, tw, SPEED, t, 1.0)
        for nm in ("nearr", "nearf"): paint(f, s.M[nm], inv, s.F, k0, k1, tw, SPEED, t, 1.0)
        for j in range(len(EAT)):                                                  # жучки: ждут своей очереди, летят, прилипли к языку
            if not EAT[j] - 2.15 < t < EAT[j] + REEL - .02: continue
            if t < EAT[j]: x, y = s.where(j, t); b = s.where(j, t + .02) - s.where(j, t - .02); an = math.atan2(b[0], -b[1]) * .55
            else: x, y = ton; an = math.pi * 1.5
            s.insect(f, j + 1, x, y, an, t, .92 if t < EAT[j] else .92 - .25 * (t - EAT[j]) / REEL)
        if ton is not None and n is not None: dot(f, ton[0], ton[1], 19, (92, 16, 36)); dot(f, ton[0], ton[1], 15.5, (240, 124, 148)); dot(f, ton[0] - 4, ton[1] - 5, 4.5, (255, 214, 222))
        ey = T(EYE); g = s.where(min(7, sum(t >= e for e in EAT)), t) if t < EAT[-1] else np.array([1700 + 180 * math.sin(t * 1.6), 380 + 160 * math.cos(t * 1.1)]); d = g - ey; d = d / (np.hypot(*d) + 1e-9); o = ey + d * 15; ink = (10, 14, 18); dot(f, ey[0], ey[1], 53, ink, .92, 49.5); dot(f, ey[0], ey[1], 49.5, (0, 0, 0), .13); [dot(f, *(ey + d * q), r, ink, .38, r - 1.6) for r, q in ((40, 4), (31, 9))]; dot(f, o[0], o[1], 21, ink); dot(f, o[0], o[1], 17.5, (255, 200, 56) if not night else (226, 255, 120)); dot(f, *(o + d * 2), 10, (8, 8, 12)); dot(f, *(o + (-5, -6)), 4, WHITE)
        for e in EAT:
            u = t - e
            if 0 <= u < .35: q = s.where(EAT.index(e), e); rings(f, q[0], q[1], u, 92, WHITE, .34, 6)
        if night > 0:                                                              # на свет слетаются светлячки
            for a, b, c, d_, e, r in s.fl:
                u = t - EAT[-1] - WAVE - .35 - .9 * r
                if u > 0: w = io(u / 1.2); x = 760 + 1140 * a + 40 * math.sin(t * (.8 + c) + 6 * d_) + (1 - w) * (500 if a > .5 else -120); y = 40 + 960 * b + 34 * math.cos(t * (.9 + d_) + 6 * c); p = w * (.45 + .55 * max(0, math.sin(t * (2 + 2 * e) + 9 * c))); shine(f, x, y, 34 + 20 * e, np.array([190, 255, 80.0]), .8 * p); dot(f, x, y, 2.6 + 1.6 * e, (246, 255, 190), p)


def sim():
    n = int(END * FPS); r = Rec(); [r.shot(cnt=sum(f / FPS >= e + REEL for e in EAT)) for f in range(n)]; P, hw, S = spine(); print("кожа от носа до кончика хвоста, px:", round(S[-1]), "съеден каждые", np.diff(EAT).round(2).tolist()); r.save(6, eat=np.array(EAT)); maps()


PAIRS = [(0, 1.7), (0, 12.6)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
