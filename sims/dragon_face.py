"""Морда малыша дракона анфас — рельефом: цвет, прозрачность, наклон поверхности, блеск. Свет считается потом, в сцене (светлячок летит — тени едут).
face(краски, порода) → два массива (NH, NW, 7): грива с ушами и голова; глаза рисует сцена: EYES — середины и радиус. Когтей и лап нет, только мордочки."""
import math
from functools import lru_cache
import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter
from dragon_hd import PAL, c01, c_, curve, horn_, leaf, loop, ramp, scaly

S = 4.0; A0, B0, A1, B1 = -92.0, -98.0, 92.0, 66.0; NW, NH = int((A1 - A0) * S), int((B1 - B0) * S); EYES = ((-20.5, -7.0), (20.5, -7.0)); ER = 17.0
PAL = {k: dict(v) for k, v in PAL.items()}
PAL["plum"] = dict(PAL["ruby"], ink=c_(24, 4, 40), skin=c_(158, 60, 226), deep=c_(66, 12, 120), back=c_(226, 120, 255), belly=c_(255, 196, 150), bdark=c_(196, 100, 90), mane=(c_(20, 110, 60), c_(110, 226, 80), c_(236, 255, 170)))
PAL["sun"] = dict(PAL["ruby"], ink=c_(44, 14, 4), skin=c_(255, 150, 30), deep=c_(170, 60, 8), back=c_(255, 214, 80), belly=c_(255, 236, 190), bdark=c_(214, 150, 80), gold=c_(255, 240, 170), mane=(c_(120, 16, 20), c_(236, 50, 40), c_(255, 170, 120)))
KINDS = ("ruby", "jade", "ice", "plum", "sun", "onyx")
HEAD = [(0, -51), (17, -49.5), (33, -42), (45, -28), (50.5, -10), (50, 8), (43, 23), (31, 34), (16, 41), (0, 43)]; HEAD = HEAD + [(-x, y) for x, y in HEAD[-2:0:-1]]
MUZ = [(0, -1), (13, 1), (25, 7), (31, 17), (29, 28), (18, 37), (0, 40)]; MUZ = MUZ + [(-x, y) for x, y in MUZ[-2:0:-1]]


@njit(cache=True, fastmath=True)
def tubeg(G, X, Y, R, C, ink, w, gloss, hair, flat):
    """Трубка (прядь, рог, ухо) в рельеф: цвет с прядями, наклон, блеск."""
    n = len(X); m = R.max() + w + 2; H, W = G.shape[:2]; x0, x1 = max(0, int(X.min() - m)), min(W, int(X.max() + m) + 2); y0, y1 = max(0, int(Y.min() - m)), min(H, int(Y.max() + m) + 2)
    if x1 <= x0 or y1 <= y0: return
    best = np.full((y1 - y0, x1 - x0), -1e9); Q = np.zeros((y1 - y0, x1 - x0, 4))
    for i in range(n - 1):
        ax, ay = X[i], Y[i]; dx, dy = X[i + 1] - ax, Y[i + 1] - ay; L2 = dx * dx + dy * dy + 1e-9; Lg = math.sqrt(L2); mx, my = -dy / Lg, dx / Lg; rr = max(R[i], R[i + 1]) + w + 1.5
        for y in range(max(y0, int(min(ay, ay + dy) - rr)), min(y1, int(max(ay, ay + dy) + rr) + 2)):
            for x in range(max(x0, int(min(ax, ax + dx) - rr)), min(x1, int(max(ax, ax + dx) + rr) + 2)):
                px, py = x + .5 - ax, y + .5 - ay; t = c01((px * dx + py * dy) / L2); ex, ey = px - t * dx, py - t * dy; r = R[i] + (R[i + 1] - R[i]) * t; v = r - math.sqrt(ex * ex + ey * ey)
                if v > best[y - y0, x - x0]: best[y - y0, x - x0] = v; q = Q[y - y0, x - x0]; r = max(r, .6); q[0] = i + t; q[1] = (ex * mx + ey * my) / r; q[2] = ex / r; q[3] = ey / r
    for y in range(y0, y1):
        for x in range(x0, x1):
            v = best[y - y0, x - x0]; a = c01(v + w + .5)
            if a <= 0: continue
            q = Q[y - y0, x - x0]; k = c01(v + .5); i = min(n - 2, int(q[0])); t = q[0] - i; s = q[1]; g = 1 - hair * (.5 - .5 * math.cos(s * 10.5)); u = 1 - a
            for c in range(3): G[y, x, c] = G[y, x, c] * u + a * (ink[c] + ((C[i, c] + (C[i + 1, c] - C[i, c]) * t) * g - ink[c]) * k)
            G[y, x, 3] = G[y, x, 3] * u + a; G[y, x, 4] = G[y, x, 4] * u + a * k * q[2] * (1 - flat) * .94; G[y, x, 5] = G[y, x, 5] * u + a * k * q[3] * (1 - flat) * .94; G[y, x, 6] = G[y, x, 6] * u + a * k * gloss


def area(q): im = Image.new("L", (NW, NH), 0); ImageDraw.Draw(im).polygon([((a - A0) * S, (b - B0) * S) for a, b in q], fill=255); return np.asarray(im) > 127
def off(q): im = Image.new("L", (NW, NH), 0); ImageDraw.Draw(im).line([((a - A0) * S, (b - B0) * S) for a, b in q], fill=255, width=2); return distance_transform_edt(np.asarray(im) < 127) / S
def dome(m, rnd, h): x = np.clip(distance_transform_edt(m) / S / rnd, 0, 1); return h * np.sqrt(1 - (1 - x) ** 2)


@lru_cache(40)
def face(pal="ruby", kind=0):
    """kind 0 — улыбка и два клычка, 1 — рот приоткрыт и язык, 2 — «о!», 3 — длинные рога и хитрая ухмылка."""
    P = PAL[pal]; ink, m3, hr = P["ink"], P["mane"], P["horn"]; G = np.zeros((NH, NW, 7), np.float32); a, b = np.meshgrid(A0 + (np.arange(NW) + .5) / S, B0 + (np.arange(NH) + .5) / S); g1 = lambda v, s: gaussian_filter(v, s * S); dk = [c * .55 for c in m3]
    def rope(q, R, C, w=2.4, gloss=.25, hair=0.0, flat=0.0): q = (np.asarray(q, float) - (A0, B0)) * S; tubeg(G, q[:, 0], q[:, 1], np.asarray(R, float) * S, np.asarray(C, float), np.asarray(ink, float), w * S, gloss, hair, flat)
    def lock(x, y, ang, ln, r, C, bend, n=18): u = np.linspace(0, 1, n); d = np.array([math.cos(ang), math.sin(ang)]); e = np.array([-d[1], d[0]]); rope(np.array([x, y]) + d * ln * u[:, None] + e * (bend * ln * .4 * u ** 2)[:, None], leaf(n, r), ramp(n, *C), 2.2, .28, .16)
    def lay(m, C, Ht, gl, inkw=2.2):
        o = np.clip((inkw - distance_transform_edt(~m) / S) * S + .5, 0, 1); f = gaussian_filter(m.astype(np.float32), .8); gy, gx = np.gradient(g1(Ht, .2), 1 / S); q = np.sqrt(1 + gx ** 2 + gy ** 2); V = np.zeros((NH, NW, 7), np.float32); V[..., :3] = ink * (1 - f[..., None]) + np.clip(C, 0, 1.2) * f[..., None]; V[..., 3] = 1; V[..., 4] = -gx / q * f; V[..., 5] = -gy / q * f; V[..., 6] = gl * f; al = o[..., None]; G[:] = G * (1 - al) + V * al
    for k, th in enumerate(np.radians([-172, -8, -152, -28, -132, -48, -112, -68, -90, 168, 12, 148, 32])): lock(40 * math.cos(th), -4 + 40 * math.sin(th), th, 44 if math.sin(th) < .1 else 32, 10, dk, .5 if math.cos(th) > 0 else -.5)                       # дальняя грива
    for s in (-1, 1):
        ear = curve([(s * 36, -22), (s * 56, -40), (s * 74, -48), (s * 88, -44)], 18); rope(ear, leaf(18, 13.5, .42), ramp(18, P["skin"], P["back"], P["gold"]), 2.3, .3, 0, .25); rope(ear[2:-3] + (0, 1.4), leaf(13, 7.4, .42), ramp(13, m3[0], m3[1]), .9, .2, .2, .5)
        lg = (24, 34, 26, 46)[kind]; rope(curve([(s * 17, -42), (s * 21, -42 - lg * .55), (s * (27 if kind != 3 else 20), -44 - lg)], 16), horn_(16, 7.4, 1.0), ramp(16, *hr), 2.2, .5)
    for k, th in enumerate(np.radians([-162, -18, -142, -38, 176, 4, 156, 24])): lock(41 * math.cos(th), -2 + 40 * math.sin(th), th, 33 if math.sin(th) < .1 else 25, 8.4, m3, .55 if math.cos(th) > 0 else -.55)                                                 # ближняя грива
    back = G.copy(); G[:] = 0                                                                                                # грива и уши — отдельным слоем: в толпе они прячутся за чужими головами и не закрывают глаз
    e, wj, sh, idn = scaly(b * 1.0, np.abs(a) + .10 * b, 11.5, 11.0)                                                         # чешуя сверху вниз, зеркально
    m = area(loop(HEAD)); mz = area(loop(MUZ)); de = np.minimum(np.hypot(a + 20.5, b + 7), np.hypot(a - 20.5, b + 7)); fade = np.clip((de - 19) / 5, 0, 1) * np.clip((2 - b + .55 * np.abs(a)) / 12, 0, 1) * np.clip(distance_transform_edt(~mz) / S / 5, 0, 1); u = np.clip((b + 50) / 78, 0, 1)[..., None]; C = P["back"] * np.clip(1 - u * 2.2, 0, 1) + P["skin"] * (1 - np.clip(1 - u * 2.2, 0, 1)); C = C * (1 - .45 * np.clip(u - .55, 0, 1)) + P["deep"] * .45 * np.clip(u - .55, 0, 1); k = fade[..., None]; rim = np.exp(-(e / .10) ** 2)[..., None]; C = C * (1 + (.24 * idn[..., None] - .12) * k) * (1 - .32 * sh[..., None] * k); C = C * (1 - rim * k * .52) + P["gold"] * rim * k * .52
    q = (.60 * np.exp(-((np.abs(a) - 34) / 9.0) ** 2 - ((b - 13) / 6.0) ** 2))[..., None]; C = C * (1 - q) + c_(255, 150, 140) * q; q = np.exp(-(np.maximum(0, de - 18.5) / 3.2) ** 2)[..., None] * .55; C = C * (1 - q) + P["deep"] * q
    Ht = dome(m, 22, 20) + (np.exp(-(e / .16) ** 2) * -.45 + .4 * np.sqrt(np.maximum(0, 1 - wj * wj)) * .9) * fade + 4.5 * np.exp(-((np.abs(a) - 32) / 12) ** 2 - ((b - 14) / 9) ** 2) - 3.0 * np.exp(-(np.maximum(0, de - 13) / 6) ** 2); lay(m, C, Ht, .30)
    for j, (y, r) in enumerate(((-44, 4.6), (-35, 5.4), (-25.5, 5.8), (-16, 5.2), (-8, 4.4))): q = loop([(0, y - r * 1.1), (r * .95, y), (0, y + r * 1.25), (-r * .95, y)]); mm = area(q); lay(mm, np.broadcast_to(P["gold"], (NH, NW, 3)), dome(mm, r * .7, r * .75), .6, 1.4)      # гребень на лбу
    v = np.clip((b - 2) / 34, 0, 1)[..., None]; C = (P["skin"] * .55 + P["belly"] * .45) * (1 - v) + P["belly"] * v; n1 = np.minimum(np.hypot((a - 10.5) * .8, (b - 9) * 1.25), np.hypot((a + 10.5) * .8, (b - 9) * 1.25)); ms = curve([(-24, 21), (-13, 27.5), (0, 24.6), (13, 27.5), (24, 21)] if kind != 3 else [(-20, 24), (-8, 28), (6, 27), (17, 24), (27, 17)], 90); dm = off(ms)
    Ht = dome(mz, 14, 13) - 3.2 * np.exp(-(n1 / 2.6) ** 2) + 1.5 * np.exp(-((n1 - 4.6) / 1.6) ** 2) - (kind in (0, 3)) * (1.9 * np.exp(-(dm / 1.5) ** 2) - 1.2 * np.exp(-((dm - 3.2) / 1.6) ** 2)); q = np.exp(-(n1 / 2.3) ** 2)[..., None]; C = C * (1 - q) + ink * q; lay(mz, C, Ht, .42, 1.2)
    white = np.broadcast_to(c_(255, 252, 240), (NH, NW, 3))
    if kind in (1, 2):                                                                                                        # открытый рот
        q = loop([(-15, 25.5), (0, 23.6), (15, 25.5), (11, 34.5), (0, 37.5), (-11, 34.5)] if kind == 1 else [(-8, 25), (0, 23), (8, 25), (9, 31), (0, 36), (-9, 31)]); mm = area(q); lay(mm, np.broadcast_to(c_(96, 10, 40), (NH, NW, 3)), dome(mm, 5, 1.0) * -1, .05, 1.6)
        if kind == 1: q = loop([(-7.5, 31), (0, 28.6), (7.5, 31), (6.5, 41), (0, 45), (-6.5, 41)]); mm = area(q); lay(mm, np.broadcast_to(P["tong"], (NH, NW, 3)), dome(mm, 5, 4.2) - 1.0 * np.exp(-(a / 1.0) ** 2), .6, 1.3)
    else: q = ms; rope(q, leaf(90, 1.15, .1), ramp(90, ink, ink), 0.0, 0, 0)
    for s in ((-1, 1) if kind != 3 else (1,)): x = s * (12.5 if kind != 2 else 5.4); y = 26.5 if kind != 2 else 25.0; h = 6.4 if kind != 2 else 3.6; q = np.vstack([curve([(x - 2.9, y), (x - 2.0, y + h * .55), (x, y + h)], 12), curve([(x, y + h), (x + 2.0, y + h * .55), (x + 2.9, y)], 12)]); mm = area(q); lay(mm, white, dome(mm, 2.2, 2.2), .6, 1.1)
    for x, y, an, ln, r in ((-6, -46, -112, 25, 6.4), (7, -46, -66, 24, 6.2), (0, -48, -92, 30, 7.0)): lock(x, y, math.radians(an), ln, r, m3, .7 if x < 0 else -.6, 14)
    for s in (-1, 1): dy = -3 if (kind == 3 and s > 0) else 0; rope(curve([(s * 5, -21 + dy + (3 if kind == 3 else 0)), (s * 16, -28.5 + dy), (s * 28, -29 + dy), (s * 39, -20 + dy)], 16), leaf(16, 3.7, .45), ramp(16, P["gdark"], P["gold"], P["belly"]), 1.6, .5, .1)      # брови
    return back, G


def test(path):
    """Лист: все краски и породы под обычным светом."""
    from dragon_hd import LX, LY, LZ, HX, HY, HZ
    out = np.zeros((4 * NH // 2, 6 * NW // 2, 3), np.float32)
    for r in range(4):
        for c, p in enumerate(KINDS):
            K_, G = face(p, r); G = K_ * (1 - G[..., 3:4]) + G; al = G[..., 3:4]; nx, ny = G[..., 4], G[..., 5]; nz = np.sqrt(np.maximum(.02, 1 - nx ** 2 - ny ** 2)); d = np.maximum(0, nx * LX + ny * LY + nz * LZ)[..., None]; sp = np.maximum(0, nx * HX + ny * HY + nz * HZ)[..., None] ** 26; I = np.clip(G[..., :3] * (.40 + .82 * d) + G[..., 6:7] * sp * al, 0, 1); yy, xx = np.mgrid[0:NH, 0:NW]; X, Y = A0 + (xx + .5) / S, B0 + (yy + .5) / S
            for ex, ey in EYES: q = np.hypot(X - ex, Y - ey); I[q < ER + 1.2] = P_ = PAL[p]["ink"]; I[q < ER] = (1, .95, .86); I[q < ER * .8] = (1, .62, .1); I[(np.abs(X - ex) / 3 + np.abs(Y - ey) / 11) < 1] = 0; I[np.hypot(X - ex + 5, Y - ey + 6) < 3.4] = 1
            out[r * NH // 2:(r + 1) * NH // 2, c * NW // 2:(c + 1) * NW // 2] = I[::1, ::1].reshape(NH // 2, 2, NW // 2, 2, 3).mean((1, 3))
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(path, quality=88)


if __name__ == "__main__": import sys; test(sys.argv[1])
