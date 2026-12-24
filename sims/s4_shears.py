"""Ролик «Ножницы», сцена 1 — ровно как на обложке: лезвия стоят буквой V, каждый щелчок режет каждый шарик пополам: 1 → 16 384.
Когда круг полон, ножницы режут сам круг: шары рушатся через края, последний щелчок выбрасывает остаток.   python3 s4_shears.py sim | sheet [сек…] | check | render"""
import math, sys, time
import numpy as np
from PIL import Image, ImageDraw
import s3_base as B
import s3_kit as KT
import shears_art as SA
from s3_base import CX, CY, FPS, H, HERE, R, W
from s4_kit import Crowd, Film, counter, ease, sheet, smooth_motion

OUT = HERE / "out" / "s2d05"; SIM = OUT / "s01.npz"; N = 16384; Z = R / 464.0; PX, PY = CX, CY + 279 * Z; L = SA.SL * Z; TH0 = SA.OPEN; SUB = 4; G = 1500.0; R1 = 44.0
TC, TW, TO = .16, .10, .28                                                     # сомкнуть, разрез бежит от винта к остриям, открыть
GAP = [1.16, 1.14, 1.12, 1.10, 1.08, 1.06, 1.05, 1.04, 1.03, 1.02, 1.02, 1.05, 1.12]
wall = lambda th, ring=1.0, scoop=12.0: (CX, CY, R, PX, PY, math.sin(th), math.cos(th), L, ring, scoop, math.sin(TH0), math.cos(TH0))
SMALL = 64                                                                     # до стольких шаров каждый режется сам, когда его зажало, и видно две половинки


def area():
    y, x = np.mgrid[0:H, 0:W] + .5; X, Y = np.abs(x - PX), PY - y; return float(((np.hypot(x - CX, y - CY) < R) & (-X * math.cos(TH0) + Y * math.sin(TH0) > 0)).sum())


def sim(seed=3):
    A = area(); rf = math.sqrt(A * .885 / (math.pi * N)); pw = math.log(R1 / rf) / math.log(N); rad = lambda n: R1 * n ** -pw; print("радиус в конце", round(rf, 2), "место", round(A))
    X = Crowd(N, rad, seed, tg=.30); X.P[0] = (CX - 150, CY - 330); X.V[0] = (215, 40); alive = np.ones(1, np.bool_); h = 1 / FPS / SUB; ph = 0; k = 0; tn = .62; th = TH0; done = cut = last = 0.0; snips = []; shut = []; cuts = []; stray = 0
    def tm(n):                                                                 # до какого угла сомкнутся: пока шаров мало — до конца, дальше — сколько пустит куча
        a = n * math.pi * rad(n) ** 2 / .84; return max(math.radians(2.0), min(math.atan(a / (.72 * L) ** 2), TH0 - math.radians(np.interp(math.log2(n), [10, 11, 13], [22, 14, 9]))))
    for fi in range(int(32 * FPS)):
        for sb in range(SUB):
            t = fi / FPS + sb * h; n = X.n
            if ph == 0 and t >= tn and n < N:
                u = np.hypot(X.P[:n, 0] - PX, PY - X.P[:n, 1])
                y = X.P[:n, 1] + X.V[:n, 1] * .13; u = np.maximum(u, np.hypot(X.P[:n, 0] - PX, PY - y))
                if not (n <= 512 and u.max() > L * .93 and t < tn + .7): ph, tb = 1, t; small = n <= SMALL; snips.append(t); rm = tm(n); left = np.arange(n); M = 2 * n
            if ph == 1:
                q = min(1, (t - tb) / (TC if small else TC + .03 if n < 2048 else .11)); th = TH0 + (rm - TH0) * q ** 1.4
                if n <= 1024:                                                  # лезвие сгребает шар: он едет вместе с кромкой, а не вылетает за остриё
                    x, y = X.P[:n, 0] - PX, PY - X.P[:n, 1]; D = np.hypot(x, y); f = np.arctan2(np.abs(x), y); lim = np.maximum(0, th - np.arcsin(np.minimum(1, X.R[:n] / np.maximum(D, 1)))); c = (f > lim) & (D < L + X.R[:n]) & (f < TH0 + .30) & (X.free[:n] == 0); X.P[:n][c] = np.c_[PX + np.sign(x[c]) * D[c] * np.sin(lim[c]), PY - D[c] * np.cos(lim[c])]; X.V[:n][c] *= .5
                if small:                                                      # зажало между лезвиями — разрезан
                    p = X.P[left]; uu = np.maximum(1, PY - p[:, 1]); g = left[(uu * math.sin(th) < X.R[left] * 1.06) | (q >= 1)]
                    if len(g):
                        far_ = np.abs(X.P[g, 0] - PX) > 40; stray += int(far_.sum()); cuts += [(t, *X.P[i], X.R[i], i, X.n + j) for j, i in enumerate(g)]; X.split(g, t, np.zeros(len(g)), rad(M), sep=0, keep=.0, free=1, gap=1.02); j = np.arange(X.n - len(g), X.n); top = np.interp(math.log2(M), [1, 4, 7], [.86, .84, .74]) * L; left = np.setdiff1d(left, g)
                        for b, s in ((g, -1), (j, 1)): X.V[b, 0] = s * X.rg.uniform(70, 190, len(b)); X.V[b, 1] = -np.sqrt(2 * G * np.maximum(30, top * X.rg.uniform(.74, 1.0, len(b)) - (PY - X.P[b, 1])))
                if q >= 1:
                    ph, t2 = 2, t; shut.append(t)
                    if not small: u = np.hypot(X.P[:n, 0] - PX, PY - X.P[:n, 1]); tw = TW if n < 2048 else .055; todo = t + tw * np.clip(u / L, 0, 1.2) + X.rg.uniform(0, .010, n); left = np.arange(n); ax = X.rg.normal(0, .35, n); qm = u.max()
            if ph == 2:
                q = min(1, (t - t2) / (.05 if small else tw * 1.25)); th = rm + (0 if small else -math.radians(1.6) * math.sin(math.pi * q))
                if not small:
                    g = left[todo[left] <= t]
                    if len(g): X.split(g, t, ax[g], rad(M), sep=30, keep=.12, free=0); left = left[todo[left] > t]
                if q >= 1 and not len(left):
                    ph, t3 = 3, t
                    if not small: vu = np.interp(math.log2(M), [7, 9, 11, 13, 14], [470, 380, 170, 30, 0]); X.V[:M, 1] -= vu * X.rg.uniform(.7, 1.1, M); X.V[:M, 0] += (X.P[:M, 0] - PX) / 200 * vu * .3
            if ph == 3:
                q = min(1, (t - t3) / (TO if M <= 2048 else .17)); th = rm + (TH0 - rm) * (.5 - .5 * math.cos(math.pi * q ** .8))
                if q >= 1:
                    ph = 0; k += 1; tn = tb + (GAP[k - 1] if k <= len(GAP) else 99)
                    if n == N: ph, done = 4, t
            X.radii(t); n = X.n
            if ph == 4:                                                        # полно: ножницы дрожат, не могут сомкнуться — и режут сам круг
                u = t - done; am = ease((u - .40) / .25) * (1 - ease((u - .98) / .08)); th = TH0 - math.radians(1.1) * am * (1 + math.sin(2 * math.pi * 9 * u)) * .5
                if u >= 1.10: ph, cut = 5, t
            if ph == 5:
                u = t - cut; th = TH0
                if u >= 1.35: ph, last = 6, t
            if ph == 6: u = t - last; th = TH0 + (math.radians(.5) - TH0) * ease(u / .42)
            if ph >= 5: o = (X.P[:n, 1] > H + 40) | (X.P[:n, 0] < -60) | (X.P[:n, 0] > W + 60); X.on[:n] &= ~o
            crowd = n > 600; busy = ph in (1, 2, 3); it = (10 if n < 600 else 9 if busy else 7) if n < N else (16 if ph == 3 or (ph == 4 and t < done + .5) else 9)
            X.go(h, t, G, 1, wall(th, float(ph < 5), (45.0 if ph == 1 else 14.0 if n < 1024 else 60.0) if ph < 5 else 6.0), alive, it, .30 if not crowd else .25, (1e9 if not busy else 110.0 if n < 24 else 160.0) if not crowd else 260.0 if ph in (1, 6) else 90.0, (.9995 if n < 24 or not busy else .994) if n < 600 else .985 if busy and n < N else .998 if n < N or ph >= 5 else .975, .55 if n < 60 else .35 if n < 600 else .12, 26.0 if ph == 1 and n <= 1024 else 11.0)
        w = PY - X.P[:X.n, 1]; under = int(((-np.abs(X.P[:X.n, 0] - PX) * math.cos(th) + w * math.sin(th) < -8) & (np.abs(X.P[:X.n, 0] - PX) * math.sin(th) + w * math.cos(th) < L)).sum()) if ph == 0 else 0; X.shot(th=th, cnt=X.n, ph=ph, under=under)
        if last and (t > last + 2.3 or not X.on[:X.n].any()): break
    X.save(SIM, done=done, cut=cut, last=last, snips=np.array(snips), shut=np.array(shut), cuts=np.array(cuts))
    print("кадров", len(X.F), "=", round(len(X.F) / FPS, 2), "с; щелчки", np.round(snips, 2), "полный", round(done, 2), "разрез круга", round(cut, 2), "последний", round(last, 2), "ударов", X.nh, '| разрезано не между лезвиями', stray, '| под лезвиями в покое, больше всего:', max(q[3]['under'] for q in X.F))


class Scene(Film):
    def __init__(s):
        super().__init__(SIM); z = s.z; s.hud = KT.hud(1, [[("EVERY SNIP", B.WHITE)], [("CUTS THEM", B.WHITE)], [("IN HALF.", B.RED)], [("WILL THEY", B.WHITE), ("FIT?", B.RED)]], "BALLS"); s.ringbg = np.zeros((H, W, 3), np.float32); B.ring(s.ringbg); s.show, s.bump = counter(z["cnt"]); s.cut, s.last = float(z["cut"]), float(z["last"])
        g = np.clip((np.log2(z["cnt"]) - 8.6) / 2.4, 0, 1); k = np.exp(-np.arange(40) / 9); s.mix = np.convolve(g, k / k.sum())[: s.n]; b = z["births"]; s.b = b; s.par = np.arange(N); s.par[b[:, 4].astype(int)] = b[:, 3].astype(int); s.many = 2.0 ** np.arange(len(z["snips"]))      # чем больше шаров режется разом, тем скромнее вспышка каждого

    def tint(s, i, y, hue): t = np.interp(y, CY + np.array([-446, -386, -276, -160, 0, 100, 180, 280]), [.0, .055, .145, .34, .50, .63, .77, .86]); d = (t - hue + .5) % 1 - .5; return B.hue_rgb((hue + d * s.mix[i]) % 1)

    def young(s, t):
        """Недавно разрезанные (пока шаров мало): номер → (возраст, сторона, радиус родителя, номер родителя)."""
        o = {}
        for q in s.z["cuts"]:
            if 0 <= t - q[0] < .42: o[int(q[4])] = (t - q[0], -1, q[3], int(q[4])); o[int(q[5])] = (t - q[0], 1, q[3], int(q[4]))
        return o

    def rim(s, f, u):
        """Разрезанный круг: верхняя дуга — резинка, концы отлетают вверх и схлопываются; нижняя остаётся с ножницами и падает последней."""
        a = math.atan2(PY - L * math.cos(TH0) - CY, L * math.sin(TH0)); lo = np.linspace(a, math.pi - a, 160); KT.line(f, np.c_[CX + (R + 2.5) * np.cos(lo[:-1]), CY + (R + 2.5) * np.sin(lo[:-1]), CX + (R + 2.5) * np.cos(lo[1:]), CY + (R + 2.5) * np.sin(lo[1:])], np.full(159, 5.0), np.full((159, 3), 255.0), np.ones(159))
        if u > .55: return
        k = ease(u / .34); m = math.pi * 1.5; w = (1 - k) * (2 * math.pi - (math.pi - 2 * a)) / 2; an = np.linspace(m - w, m + w, 200); e = np.abs(np.linspace(-1, 1, 200)); r = R + 2.5 + 46 * math.sin(min(1, u / .1) * math.pi / 2) * e ** 2 * np.sin(e * 16 - u * 60) + 40 * k; x, y = CX + r * np.cos(an), CY + r * np.sin(an) - 200 * k * k
        KT.line(f, np.c_[x[:-1], y[:-1], x[1:], y[1:]], np.full(199, 5.0), np.full((199, 3), 255.0), np.full(199, 1 - ease((u - .30) / .22)))

    def frame(s, i):
        z = s.z; p, r, j = s.at(i); t = (i + 1 - .9 / SUB) / FPS; ph = int(z["ph"][i]); th = float(z["th"][i]); f = np.zeros((H, W, 3), np.float32) if ph >= 5 else s.ringbg.copy(); hue = z["hue"][j]
        if ph >= 5 and t >= s.cut: s.rim(f, t - s.cut)
        y = p[:, 1]
        if ph >= 5:                                                            # цвет остаётся тем, каким был в полном круге
            if not hasattr(s, "y0"): q, _, a = s.at(int(np.argmax(z["ph"] == 5)) - 1); s.y0 = np.zeros(N); s.y0[a] = q[:, 1]
            y = s.y0[j]
        C = s.tint(i, y, hue); yo = s.young(t) if z["cnt"][i] <= 2 * SMALL else {}; m = np.array([q in yo for q in j], bool) if yo else np.zeros(len(j), bool); few = z["cnt"][i] <= SMALL
        if not few: B.splat(f, p[~m, 0], p[~m, 1], r[~m], C[~m])
        x0, y0, x1, y1 = 640, 0, 1830, 1080; im = Image.new("RGBA", ((x1 - x0) * 2, (y1 - y0) * 2), (0, 0, 0, 0)); SA.swoosh(im, 2, (PX - x0, PY - y0), th, float(z["th"][max(0, i - 2)]), Z); SA.draw(im, 2, (PX - x0, PY - y0), th, Z); B.over(f, B.premul(im, (x1 - x0, y1 - y0)), x0, y0)
        if few: B.splat(f, p[~m, 0], p[~m, 1], r[~m], C[~m])                    # пока шаров мало, они перед лезвиями: разрез видно
        if m.any():
            q = [yo[a] for a in j[m]]; age, sd, rp, pa = (np.array([v[c] for v in q], float) for c in range(4)); g = np.clip((age - .10) / .28, 0, 1); g = g * g * (3 - 2 * g); a = sd * 2.6 * age; nx, ny = sd * np.cos(a), sd * np.sin(a) * 1.0; off = .673 * rp * (1 - g); rr = rp * (1 - g) + r[m] * g; k = np.clip((age - .10) / .28, 0, 1)[:, None]; c = s.tint(i, y[m], z["hue"][pa.astype(int)]) * (1 - k) + C[m] * k
            SA.halves(f, p[m, 0] - nx * off, p[m, 1] - ny * off, rr, nx, ny, g, c.astype(np.float32))
        s.glints(f, t, th);
        if ph >= 5: a = s.hud.bg.max(2, keepdims=True) / 255; f = f * (1 - a) + s.hud.bg
        else: f += s.hud.bg
        s.hud.count(f, int(s.show[i]), s.bump[i]); return f

    def glints(s, f, t, th):
        """Блеск: вспышка-черта на каждом разрезе, искра бежит по кромкам, когда режется куча, и две искры там, где перекушен круг."""
        for q in s.z["cuts"]:
            u = t - q[0]
            if 0 <= u < .12: w = min(1, (5 / s.many[np.searchsorted(s.z["snips"], q[0] + 1e-6) - 1]) ** .6); k = (1 - u / .12) * w; l = q[3] * (1.5 + 5 * u / .12); KT.seg1(f, q[1], q[2] - l, q[1], q[2] + l, 7 * k + .5, (255, 255, 255), k); KT.glow1(f, q[1], q[2] - l * .6, q[1], q[2] + l * .6, 60, (150, 190, 255), .55 * k)
        for a, c in zip(s.z["snips"], s.z["shut"]):
            u = (t - c) / TW
            if 0 <= u < 1.25 and s.z["cnt"][min(s.n - 1, int(a * FPS))] > SMALL:
                for sd in (-1, 1): d = min(1, u) * L; x, y = PX + sd * d * math.sin(th), PY - d * math.cos(th); k = 1 - max(0, u - 1) / .25; KT.glow1(f, x, y, x, y, 70, (170, 205, 255), 1.1 * k); KT.hoop1(f, x, y, 0, 7, (255, 255, 255), k)
        u = t - s.cut if s.cut else -1
        if 0 <= u < .30:
            for sd in (-1, 1): x, y = PX + sd * L * math.sin(TH0), PY - L * math.cos(TH0); k = 1 - u / .30; KT.glow1(f, x, y, x, y, 150, (190, 215, 255), 1.3 * k); [KT.seg1(f, x - q * math.cos(b), y - q * math.sin(b), x + q * math.cos(b), y + q * math.sin(b), 6 * k + .4, (255, 255, 255), k) for b, q in ((.4, 70 * k + 10), (1.97, 46 * k + 8))]
        u = t - s.last - .62 if s.last else -1
        if 0 <= u < .40: x, y = PX, PY - L * .985; k = math.sin(math.pi * u / .40); KT.glow1(f, x, y, x, y, 120, (190, 215, 255), 1.2 * k); [KT.seg1(f, x - q * math.cos(b), y - q * math.sin(b), x + q * math.cos(b), y + q * math.sin(b), 6 * k + .4, (255, 255, 255), k) for b, q in ((0, 60 * k), (math.pi / 2, 84 * k))]


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); t0 = time.time(); c = sys.argv[1]
    if c == "sim": sim(*map(int, sys.argv[2:]))
    if c == "sheet": S = Scene(); sheet(S, [float(v) for v in sys.argv[2:]] or np.linspace(0, S.n / FPS - .05, 20), OUT / "s01_sheet.jpg")
    if c == "check": smooth_motion(Scene())
    if c == "render": S = Scene(); B.render(S, OUT / "s01_master.mp4", S.n)
    print(c, round(time.time() - t0, 1), "с")
