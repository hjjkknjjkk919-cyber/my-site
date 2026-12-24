"""Ролик «Зубастый», сцена 1 — ровно как на обложке: круглая пасть сжимается со всех сторон, каждый укус делит каждый шарик пополам: 1 → 8 192.
Дальше ей некуда: зубы вылетают один за другим, и пасть лопается.   python3 s4_maw.py sim | sheet [сек…] | check | render"""
import math, sys, time
import numpy as np
from PIL import Image, ImageDraw
import maw_art as MA
import s3_base as B
from s3_base import FPS, H, HERE, W
from s4_kit import Crowd, Film, counter, ease, sheet, smooth_motion

OUT = HERE / "out" / "s2d04"; SIM = OUT / "s01.npz"; N = 8192; Z = 486 / MA.MR; C = (1235.0, 556.0); R0 = MA.RHO * Z; SHUT = MA.L1 * Z + 4; SUB = 4; G = 1500.0; R1 = 44.0; NT = MA.NT
TC, TH, TO = .17, .12, .34                                                     # сомкнуть, раскусить, открыть
GAP = [1.46, 1.40, 1.34, 1.28, 1.22, 1.17, 1.12, 1.08, 1.05, 1.03, 1.04, 1.10]  # от укуса до укуса
wall = lambda rho: (*C, rho, MA.L1 * Z, MA.width(rho / Z)[0] * Z, MA.L2 * Z, MA.width(rho / Z)[1] * Z, MA.PHI)


def room(rho, L1=True):
    """Свободная площадь внутри десны без зубов."""
    q = np.arange(-rho, rho, 1.5) + .75; x, y = np.meshgrid(q, q); d = np.hypot(x, y); a = np.arctan2(y, x) - MA.PHI; ok = d < rho; w = wall(rho)
    for off, L, wd in ((0, w[3], w[4]), (.5, w[5], w[6])):
        if not off and not L1: continue
        b = (a / (2 * math.pi / NT) - off + .5) % 1 - .5; b *= 2 * math.pi / NT; ok &= ~((np.abs(d * np.sin(b)) * L < wd * (d * np.cos(b) - rho + L)) & (d * np.cos(b) > rho - L))
    return float(ok.sum()) * 2.25


def sim(seed=5):
    RH = np.linspace(SHUT, R0, 40); AR = np.maximum.accumulate([room(q) for q in RH]); rf = math.sqrt(AR[-1] * .885 / (math.pi * N)); pw = math.log(R1 / rf) / math.log(N); rad = lambda n: R1 * n ** -pw; fit = lambda n, k: float(np.interp(n * math.pi * rad(n) ** 2 / k, AR, RH)); print("радиус в конце", round(rf, 2), "место", round(AR[-1]))
    X = Crowd(N, rad, seed); X.P[0] = (C[0] - 46, C[1] - 170); X.V[0] = (150, 120); alive = np.ones(NT, np.bool_); h = 1 / FPS / SUB; ph = 0; k = 0; tn = .78; tb = 0.0; rho = R0; todo = None; done = burst = 0.0; bites = []; pops = []; closed = []; lid = .36; order = [(i * 7) % NT for i in range(NT)]; order = list(range(NT))
    for fi in range(int(32 * FPS)):
        for sb in range(SUB):
            t = fi / FPS + sb * h; n = X.n; big = n > 128
            if ph == 0:
                rho = R0 + 3 * math.sin(2 * math.pi * .8 * t)
                if t >= tn and n < N: ph, tb = 1, t; bites.append(t); r0 = rho; rm = fit(n, .85) if big else SHUT; rc = fit(n, .78) if n > 2 else SHUT + X.R[0] * 1.15
            if ph == 1:
                q = min(1, (t - tb) / (TC + (.05 if big else 0))); rho = r0 + (rm - r0) * q ** 1.7
                if not big and rho < rc: X.free[:n] = 1                        # шарик зажат: зубы накрывают его
                if q >= 1:
                    ph, t2 = 2, t; closed.append(t); d = np.hypot(*(X.P[:n] - C).T); todo = t + .012 + .080 * (1 - d / max(d.max(), 1)) + X.rg.uniform(0, .014, n) * (n > 2); left = np.arange(n); ax = X.rg.uniform(0, math.pi, n); ax[:1] = .25 if n == 1 else ax[:1]; M = 2 * n
            if ph == 2:
                q = min(1, (t - t2) / TH); rho = rm - 8 * math.sin(math.pi * q)      # сомкнутые зубы не замирают: дожимают
                g = left[todo[left] <= t]
                if len(g): X.split(g, t, ax[g], rad(M), sep=60 if not big else 30, keep=.15, free=0 if big else 1, gap=.92 if big else 1.02); left = left[todo[left] > t]
                if q >= 1 and not len(left):
                    ph, t3 = 3, t; w = X.P[:M] - C; d = np.hypot(*w.T); vo, vu = np.interp(math.log2(M), [1, 4, 8, 11, 13], [230, 300, 270, 70, 0]), np.interp(math.log2(M), [1, 5, 8, 11, 13], [240, 290, 260, 60, 0]); X.V[:M] += w / max(d.max(), 20) * vo * (1 if M > 2 else 1.0); X.V[:M, 1] -= vu
            if ph == 3:
                q = min(1, (t - t3) / TO); rho = rm + (R0 - rm) * (.5 - .5 * math.cos(math.pi * q ** .72))
                if q >= 1:
                    ph = 0; k += 1; tn = tb + (GAP[k - 1] if k <= len(GAP) else 99)
                    if n == N: ph, done = 4, t
            X.radii(t); n = X.n
            if ph == 4:                                                        # объелась: дрожит, шары распирают, зубы вылетают по кругу
                u = t - done; am = ease((u - .35) / .5); X.R[:n] *= 1 + .115 * ease((u - .45) / 1.9); bul = 11 * ease((u - .40) / 1.8); rho = R0 + bul * Z + 4.5 * am * math.sin(2 * math.pi * 8.5 * t)
                T = .62 + np.cumsum(np.r_[0, np.linspace(.125, .048, NT - 1)])
                while len(pops) < NT and u >= T[len(pops)]: i = order[len(pops)]; alive[i] = False; a = MA.PHI + 2 * math.pi * i / NT; pops.append((t, C[0] + math.cos(a) * rho, C[1] + math.sin(a) * rho, a, i))
                if u >= T[-1] + .30:
                    ph, burst = 5, t; w = X.P[:n] - C; d = np.hypot(*w.T); X.V[:n] = w / d.max() * 1000 + X.rg.normal(0, 70, (n, 2)); X.V[:n, 1] -= 130; X.R0 = X.R[:n].copy()
            if ph == 5: X.R[:n] = X.R0; o = (X.P[:n, 1] > H + 60) | (X.P[:n, 0] < -60) | (X.P[:n, 0] > W + 60); X.on[:n] &= ~o
            crowd = n > 600; busy = ph in (1, 2, 3); it = (10 if n < 600 else 9 if busy else 7) if n < N else (16 if t < done + .5 or ph == 3 else 9)
            X.go(h, t, G if ph != 5 else 1350, 2 if ph == 5 else 0, wall(rho), alive, it if ph != 5 else 3, .30 if not crowd else .25, (1e9 if n < 24 or ph not in (2, 3) else 160.0) if not crowd else 260.0 if ph == 1 else 90.0, (.9995 if n < 24 or ph not in (2, 3) else .991) if n < 600 else .985 if ph in (2, 3) and n < N else .998 if n < N or ph == 5 else .975, .60 if n < 60 else .35 if n < 600 else .12, 11.0)
        c = X.P[:X.n][X.on[:X.n]].mean(0) if X.on[:X.n].any() else np.array(C); X.shot(rho=rho, cnt=X.n, ph=ph, lx=c[0], ly=c[1], bul=(bul if ph >= 4 else 0.0))
        if burst and (t > burst + 2.35 or not X.on[:X.n].any()): break
    X.save(SIM, done=done, burst=burst, bites=np.array(bites), closed=np.array(closed), pops=np.array(pops))
    print("кадров", len(X.F), "=", round(len(X.F) / FPS, 2), "с; укусы", np.round(bites, 2), "полная", round(done, 2), "взрыв", round(burst, 2), "ударов", X.nh)


class Scene(Film):
    def __init__(s):
        super().__init__(SIM); z = s.z; s.hud = B.Hud("01", [[("EVERY BITE", B.WHITE)], [("DOUBLES", B.RED), ("THEM.", B.WHITE)], [("WHEN WILL", B.WHITE)], [("IT", B.WHITE), ("BURST?", B.RED)]], size=86, dig=B.MID); s.throat = MA.throat(W, H, *C, Z); s.show, s.bump = counter(z["cnt"]); s.done, s.burst = float(z["done"]), float(z["burst"])
        g = np.clip((np.log2(z["cnt"]) - 8.6) / 2.4, 0, 1); k = np.exp(-np.arange(40) / 9); s.mix = np.convolve(g, k / k.sum())[: s.n]; T = np.arange(s.n) / FPS
        v = np.c_[z["lx"] - C[0], z["ly"] - C[1]] / 300; v /= np.maximum(1, np.hypot(*v.T))[:, None]; s.look = np.stack([np.convolve(np.pad(v[:, j], 5, "edge"), np.ones(11) / 11, "valid") for j in (0, 1)], 1)
        lg = np.log2(np.maximum(1, z["cnt"])); base = np.interp(lg, [0, 7, 10, 12, 12.5], [.34, .30, .18, .06, 0]); chew = np.zeros(s.n)
        for t, c in zip(z["bites"], z["closed"]): u = T - t; chew = np.maximum(chew, np.interp(u, [-.10, .10, c - t + .16, c - t + .42], [0, 1, 1, 0]))
        b = np.convolve(np.pad(base, 6, "edge"), np.ones(13) / 13, "valid"); s.lid = b + (.80 - b) * chew * np.interp(lg, [0, 10, 12, 13], [1, .9, .6, .3])
        for t in (.30,): pass
        s.fat = np.convolve(np.pad(np.interp(lg, [9, 12, 12.5, 13], [0, .35, .5, 1]), 12, "edge"), np.ones(25) / 25, "valid"); s.pup = 1 - s.fat
        s.sprite = None; r = np.random.default_rng(8); a = MA.PHI + 2 * math.pi * z["pops"][:, 4] / NT; s.fl = dict(vx=np.cos(a) * 620 + r.normal(0, 60, NT), vy=np.sin(a) * 560 - 330 + r.normal(0, 60, NT), w=r.uniform(5, 10, NT) * np.sign(np.cos(a) + 1e-3))

    def colors(s, i, p, j):
        hue = s.z["hue"][j]
        y = np.interp(p[:, 1] if s.z["ph"][i] < 5 else s.y0[j], C[1] + np.array([-400, -350, -250, -105, 30, 160, 260, 360]), [.0, .055, .145, .34, .50, .63, .77, .86]); d = (y - hue + .5) % 1 - .5; return B.hue_rgb((hue + d * s.mix[i]) % 1)

    def loose(s, d, k, o, i):
        """Выбитые зубы летят наружу, крутятся и падают."""
        t = i / FPS; L, w = MA.L1 * Z, MA.W1 * Z
        for q, (t0, x, y, a, j) in enumerate(s.z["pops"]):
            u = t - t0
            if not 0 <= u < 1.6: continue
            x, y = x + s.fl["vx"][q] * u, y + s.fl["vy"][q] * u + 800 * u * u; b = a + s.fl["w"][q] * u; c = np.array([x - o[0], y - o[1]]); ax = np.array([math.cos(b), math.sin(b)]); f = lambda _, R, S=0.0: (c + ax * R + np.array([-ax[1], ax[0]]) * S) * k; MA.tooth(d, f, 0, 0, L, w, 0, 0)

    def pieces(s, i):
        """Лопнувшая пасть: куски кожи с десной и глаза — каждый летит как твёрдый кусок."""
        if s.sprite is None:
            im = Image.new("RGBA", (2 * 1160, 2 * 1160), (0, 0, 0, 0)); MA.body(im, 2, (580, 580), Z, R0 + s.z["bul"][-1] * Z, tuple(range(NT)), s.z["bul"][-1]); a = np.asarray(im); y, x = np.mgrid[0:2320, 0:2320]; an = (np.degrees(np.arctan2(y - 1160, x - 1160)) + 6 * np.sin(np.hypot(x - 1160, y - 1160) / 9)) % 360; r = np.random.default_rng(2); cut = np.sort((np.arange(11) + r.uniform(-.22, .22, 11)) * 360 / 11) % 360; cut.sort(); s.sprite = []
            for q in range(11):
                lo, hi = cut[q], cut[(q + 1) % 11]; m = (an >= lo) & (an < hi) if lo < hi else (an >= lo) | (an < hi); b = a.copy(); b[~m] = 0; ys, xs = np.where(b[..., 3] > 0); w = math.radians((lo + ((hi - lo) % 360) / 2)); s.sprite.append((Image.fromarray(b[ys.min():ys.max() + 1, xs.min():xs.max() + 1]), (xs.min() + xs.max()) / 4 - 580, (ys.min() + ys.max()) / 4 - 580, w, r.uniform(620, 900), r.uniform(1.5, 4.2) * r.choice([-1, 1])))
        u = i / FPS - s.burst; L = Image.new("RGBA", (2 * W, 2 * H), (0, 0, 0, 0))
        for im, x, y, w, v, sp in s.sprite:
            q = im.rotate(-math.degrees(sp * u), Image.BICUBIC, expand=True); X, Y = C[0] + x + math.cos(w) * v * u, C[1] + y + (math.sin(w) * v - 160) * u + 700 * u * u; L.alpha_composite(q, (a, b)) if (a := int(2 * X - q.width / 2)) >= 0 and (b := int(2 * Y - q.height / 2)) >= 0 and a < 2 * W and b < 2 * H else L.paste(q, (a, int(2 * Y - q.height / 2)), q)
        for sd in (-1, 1): x, y = C[0] + sd * math.sin(MA.EA) * MA.ER * Z + sd * 330 * u, C[1] - math.cos(MA.EA) * MA.ER * Z - 620 * u + 700 * u * u; MA.eye(L, 2, x, y, (MA.EYE + 5) * Z, (sd * .5 * math.cos(9 * u), .5 * math.sin(9 * u)), 0, 0, sd, Z)
        return L

    def frame(s, i, base=None):
        """base — кадр следующей сцены: обломки и шары летят поверх него, своей надписи уже нет (стык)."""
        z = s.z; p, r, j = s.at(i); f = np.zeros((H, W, 3), np.float32) if base is None else base; ph = int(z["ph"][i])
        if ph < 5:
            f += s.throat; B.splat(f, p[:, 0], p[:, 1], r, s.colors(i, p, j)); x0, y0, x1, y1 = 640, 0, 1830, 1080; im = Image.new("RGBA", ((x1 - x0) * 2, (y1 - y0) * 2), (0, 0, 0, 0)); c = (C[0] - x0, C[1] - y0); gone = [int(q[4]) for q in z["pops"] if q[0] <= i / FPS]
            MA.body(im, 2, c, Z, float(z["rho"][i]), gone, float(z["bul"][i])); s.loose(ImageDraw.Draw(im), 2, (x0, y0), i); MA.eyes(im, 2, c, Z, tuple(s.look[i]), float(np.clip(s.lid[i], 0, 1)), float(s.pup[i]), float(s.fat[i]), float(z["bul"][i])); B.over(f, B.premul(im, (x1 - x0, y1 - y0)), x0, y0); f += s.hud.bg
        else:
            if not hasattr(s, "y0"): q, _, a = s.at(int(np.argmax(z["ph"] == 5)) - 1); s.y0 = np.zeros(N); s.y0[a] = q[:, 1]
            L = s.pieces(i); s.loose(ImageDraw.Draw(L), 2, (0, 0), i); B.splat(f, p[:, 0], p[:, 1], r, s.colors(i, p, j)); B.over(f, B.premul(L, (W, H)), 0, 0)
            if base is not None: return f
            a = s.hud.bg.max(2, keepdims=True) / 255; f = f * (1 - a) + s.hud.bg
        s.hud.count(f, int(s.show[i]), s.bump[i]); return f


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); t0 = time.time(); c = sys.argv[1]
    if c == "sim": sim(*map(int, sys.argv[2:]))
    if c == "sheet": S = Scene(); sheet(S, [float(v) for v in sys.argv[2:]] or np.linspace(0, S.n / FPS - .05, 20), OUT / "s01_sheet.jpg")
    if c == "check": smooth_motion(Scene())
    if c == "render": S = Scene(); B.render(S, OUT / "s01_master.mp4", S.n)
    print(c, round(time.time() - t0, 1), "с")
