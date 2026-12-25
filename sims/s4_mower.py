"""s2d04 №12 «Косилка»: квадрат скачет по поляне и стрижёт траву; набил мешок травой — стал больше. Откуда: «Мухоловка» u6MChROLaZk, 12-я механика, до 5:37 (раскадровка раз в 5 с и кадры).
С кадров снято: квадратная поляна в рамке, тёмная высокая трава с ромашками, за косилкой светлые полосы вдоль пути; путь — дуги (тяжесть и упругие отскоки); 32 % — косилка 13 % поляны, 87 % — 37 %, 94 % — 52 %, в конце она во всю поляну;
летят обрезки. Своё: мешок-окошко видно, как наполняется; мешков 24, все одинаковые (1/24 поляны), и последний полон ровно на 100 % — тогда косилка как раз во всю поляну. Цвета, цветы, надпись, звук свои."""
import math, sys
from multiprocessing import Pool
import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from s4_fast import *

SPEC = dict(tag="s4_12", ref="scratchpad/scan/sb/u6MChROLaZk.mhtml")
HF = 470.0; SIDE = 2 * HF; S0, POW, NB = 112.0, 2.5, 24; X0, Y0 = CX - HF, CY - HF; G = 430.0; END = 18.7


@njit(cache=True)
def mow(x, y, vx, vy, n, sub, path, bags, hits):
    """Косилка-квадрат на клетках 5 px: тяжесть, упругие отскоки от рамки, нож достаёт чуть дальше корпуса. Полный мешок — косилка больше."""
    h = 1 / 60 / sub; cell = SIDE / n; T = np.zeros((n, n), np.bool_); cut = 0; s = S0; tot = n * n; have = 0.0; k = 0; nh = 0; goal = S0; q = 0
    while q < len(path):
        vy += G * h; x += vx * h; y += vy * h; s += (goal - s) * min(1.0, h * 16); r = s / 2; b = 0
        if x < r and vx < 0: vx = -vx; b = 1
        elif x > SIDE - r and vx > 0: vx = -vx; b = 2
        elif y < r and vy < 0: vy = -vy; b = 3
        elif y > SIDE - r and vy > 0: vy = -vy; b = 4
        if b and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = q * h, x, y, b, s; nh += 1
        x = min(max(x, r), SIDE - r); y = min(max(y, r), SIDE - r); m = r + 2 + .018 * s; new = 0
        for j in range(max(0, int(round((y - m) / cell))), min(n, int(round((y + m) / cell)))):
            for i in range(max(0, int(round((x - m) / cell))), min(n, int(round((x + m) / cell)))):
                if not T[j, i]: T[j, i] = True; new += 1
        cut += new; have += new * NB / tot
        if have >= 1.0 - 1e-9 and k < NB: have -= 1.0; bags[k] = q * h; k += 1; goal = S0 + (SIDE - S0) * (k / NB) ** POW
        path[q, 0], path[q, 1], path[q, 2], path[q, 3], path[q, 4], path[q, 5] = x, y, s, max(0.0, have), cut / tot, math.atan2(vy, vx); q += 1
        if cut == tot: break
    return q if cut == tot else -1, nh


@njit(cache=True)
def stamp(P, tt, T, Wt, An):
    """Тонкая карта: когда срезана каждая точка, где она была поперёк косилки и куда та ехала."""
    n = T.shape[0]
    for q in range(len(P)):
        x, y, r, a = P[q, 0], P[q, 1], P[q, 2] / 2 + 2 + .018 * P[q, 2], P[q, 5]; ca, sa = math.cos(a), math.sin(a)
        for j in range(max(0, int(round(y - r))), min(n, int(round(y + r)))):
            for i in range(max(0, int(round(x - r))), min(n, int(round(x + r)))):
                if T[j, i] > 1e8: T[j, i] = tt[q]; Wt[j, i] = -(i + .5 - x) * sa + (j + .5 - y) * ca; An[j, i] = a


def start(seed): r = np.random.default_rng(int(seed)); return r.uniform(120, 820), r.uniform(120, 420), r.uniform(170, 430) * r.choice([-1, 1]), r.uniform(-420, 520)


def trial(seed, full=False):
    """Прогон: форма пути от тяжести не зависит, поэтому время потом просто растягивается до нужного."""
    p = np.zeros((240 * 26, 6)); b = np.full(NB, 99.0); hits = np.zeros((400, 5)); q, nh = mow(*start(seed), 188, 4, p, b, hits)
    if full: return p[:q], b, hits[:nh]
    if q < 0: return 1e9, seed, -1
    f = p[:q, 4]; w = lambda v: np.searchsorted(f, v) / q; return max(0, .42 - w(.5)) * 6 + max(0, 1 - w(.97) - .09) * 8 + max(0, np.diff(np.r_[0, b / b[-1]]).max() - .09) * 8 + abs(q / 240 - 14) * .03, seed, q / 240


def sim(seed=-1):
    if seed < 0:
        with Pool(4) as p: r = sorted(p.map(trial, range(1600), chunksize=20))
        print([(round(float(q[0]), 2), q[1], round(q[2], 2)) for q in r[:6]], sum(q[2] > 0 for q in r)); seed = r[0][1]
    p, b, hits = trial(seed, True); k = END / (len(p) / 240); tt = np.arange(len(p)) / 240 * k; b = b * k; hits[:, 0] *= k; n = int(SIDE); p[:, 5] = np.unwrap(p[:, 5]); f2 = np.arange(0, len(p) - 1, .34); w = np.c_[[np.interp(f2, np.arange(len(p)), p[:, c]) for c in range(6)]].T; T, Wt, An = np.full((n, n), 1e9), np.zeros((n, n)), np.zeros((n, n)); stamp(w, np.interp(f2, np.arange(len(p)), tt), T, Wt, An); print("осталось точек", (T > 1e8).sum()); T[T > 1e8] = END
    N = int((END + .95) * FPS); t = np.arange(N) / FPS; o = np.c_[[np.interp(t, tt, p[:, c]) for c in range(6)]].T; o[:, 3] = p[np.minimum(len(p) - 1, np.searchsorted(tt, t)), 3]
    np.savez(OUT / "s12.npz", cnt=np.floor(o[:, 4] * 100 + 1e-9), path=o, T=T.astype(np.float32), Wt=Wt.astype(np.float32), An=An.astype(np.float32), bags=b, hits=hits, done=END); print("запуск", seed, "мешки", b.round(2), "отскоков", len(hits), "кадров", N, "=", round(N / FPS, 2), "по 2 с", o[::120, 4].round(2), "скорость px/с", round(np.hypot(*np.diff(p[:, :2], axis=0).T).mean() * 240 / k))


def field(seed=12):
    """Высокая трава с цветами и подстриженная — цвет и фактура."""
    r = np.random.default_rng(seed); k = 2; n = int(SIDE); im = Image.new("RGB", (n * k, n * k), (13, 52, 27)); d = ImageDraw.Draw(im); m = 26000; X, Y = r.uniform(0, n * k, m), np.sort(r.uniform(0, n * k + 30, m))
    for x, y in zip(X, Y): l, b, g = r.uniform(9, 24) * k, r.uniform(-7, 7) * k, r.random(); d.line([(x, y), (x + b * .35, y - l * .55), (x + b, y - l)], fill=(int(18 + 34 * g), int(74 + 72 * g), int(30 + 26 * g)), width=int(r.integers(2, 5)))
    F = []
    while len(F) < 74:
        x, y = r.uniform(22, n - 22, 2)
        if all(math.hypot(x - a, y - b) > 62 for a, b, *_ in F): F.append((x, y, int(r.choice(3, p=[.58, .24, .18]))))
    for x, y, c in F:
        col, mid = (((250, 250, 255), (255, 208, 50)), ((255, 120, 176), (255, 236, 150)), ((120, 170, 255), (255, 240, 180)))[c]; q = r.uniform(7.5, 10.5)
        for a in np.arange(6) * np.pi / 3 + r.uniform(0, 1): px, py = (x + q * .78 * math.cos(a)) * k, (y + q * .78 * math.sin(a)) * k; e = q * .52 * k; d.ellipse([px - e, py - e, px + e, py + e], fill=col)
        e = q * .46 * k; d.ellipse([x * k - e, y * k - e, x * k + e, y * k + e], fill=mid)
    return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32), F


class Scene(Fast):
    NO = 12; LABEL = "MOWED"; fmt = staticmethod(lambda v: f"{v}%"); ROWS = [[("EVERY FULL BAG", WHITE)], [("MAKES IT", WHITE), ("GROW.", RED)], [("CAN IT CUT", WHITE)], [("THE", WHITE), ("LAWN?", RED)]]

    def setup(s):
        z = s.z; s.tall, F = field(); r = np.random.default_rng(3); n = s.tall.shape[0]; s.T = z["T"]; w = z["Wt"]; a = z["An"]; st = np.clip(np.sin(w * 2 * np.pi / 46) * 3.2, -1, 1) * .5 + .5; hd = .5 + .5 * np.cos(a - .8); ns = r.normal(0, 1, (n, n)); ns = (ns + np.roll(ns, 1, 0) + np.roll(ns, 2, 0) + np.roll(ns, -1, 0)) / 2; k = (.80 + .16 * st + .13 * hd + .045 * ns)[..., None]; s.cut = (np.array([112., 200, 66]) * k).astype(np.float32); s.done = float(z["done"]); z["bags"] = z["bags"][z["bags"] < s.done - .02]; s.last(s.done + .12, "ALL MOWED")
        s.F = [(x, y, c, float(s.T[int(y), int(x)])) for x, y, c in F]; m = 6500; q = r.integers(3, n - 3, (m, 2)); s.c = np.c_[q + .5, s.T[q[:, 1], q[:, 0]], s.z["An"][q[:, 1], q[:, 0]] + np.pi + r.normal(0, .9, m), r.uniform(60, 260, m), r.uniform(5, 11, m), r.uniform(0, 6.3, m), r.uniform(-12, 12, m)]; s.cc = np.array([96., 190, 60]) * r.uniform(.75, 1.25, m)[:, None]; s.off = True

    def at(s, i): p = s.z["path"][i]; return np.array([[X0 + p[0], Y0 + p[1]]]), np.array([p[2] / 2]), np.array([0])

    def draw(s, f, i, t):
        n = s.tall.shape[0]; x0, y0 = int(X0), int(Y0); g = f[y0:y0 + n, x0:x0 + n]; age = t - s.T; m = age >= 0; g[:] = np.where(m[..., None], s.cut + (np.clip(1 - age / .16, 0, 1) * m * 46)[..., None], s.tall)
        aura(f, CX, CY, HF + 8, HF + 8, 13.0, .20 + .5 * math.exp(-max(0, t - s.done) / .2) * (t > s.done), 22.0 + 26 * (t > s.done)); rframe(f, CX, CY, HF + 8, HF + 8, 13, 1.0, 9)
        x, y, w, have = s.z["path"][i][:4]; w *= 1.03; e = 0.0
        if t > s.done - .02: have = 1.0                                          # последний мешок так и остаётся полным
        if t > s.done: e = ease((t - s.done) / .34); w = w + (SIDE - 10 - w) * e; x, y = x + (HF - x) * e, y + (HF - y) * e
        b = s.z["bags"]; k = int(np.searchsorted(b, t, "right")); u = t - b[k - 1] if k else 9; pop = 1 + .07 * math.exp(-u / .07) * math.cos(u * 26) if e == 0 else 1.0; X, Y, h = X0 + x, Y0 + y, w / 2 * pop
        q = t - s.c[:, 2]; a = (q > 0) & (q < .5)
        if a.any(): c, q = s.c[a], q[a]; chip(f, X0 + c[:, 0] + c[:, 4] * np.cos(c[:, 3]) * q, Y0 + c[:, 1] + c[:, 4] * np.sin(c[:, 3]) * q + 240 * q * q, c[:, 6] + c[:, 7] * q, c[:, 5], s.cc[a], np.clip((.5 - q) / .2, 0, 1))
        for fx, fy, c, ft in s.F:                                                # срезанный цветок рассыпается лепестками
            q = t - ft
            if 0 < q < .55: col = ((250, 250, 255), (255, 120, 176), (120, 170, 255))[c]; [dot(f, X0 + fx + 150 * q * math.cos(v) * (1.2 - q), Y0 + fy + 150 * q * math.sin(v) * (1.2 - q) + 260 * q * q - 60 * q, 5.2 * (1 - q), col, cl((.55 - q) / .2)) for v in np.arange(6) * np.pi / 3 + fx]
        rad = h * .24; rbox(f, X + 3, Y + h * .10 + 5, h + 5, h + 5, rad + 5, np.zeros(3), np.zeros(3), .34, 0.0, np.zeros(3), 9.0); box(f, X, Y, h, h, rad, (255, 96, 84), (214, 40, 52), edge=max(3.0, h * .045), ce=(120, 14, 30)); rbox(f, X, Y - h * .80, h * .62, h * .045, h * .045, np.array([255., 176, 160]), np.array([255., 150, 140]), .55, 0.0, np.zeros(3), .5)
        v = h * .62; box(f, X, Y + h * .06, v + h * .05, v + h * .05, rad * .8, (250, 250, 252), (206, 212, 226)); box(f, X, Y + h * .06, v, v, rad * .62, (24, 30, 46), (36, 44, 64)); lv = min(1.0, have) * 2 * v
        if lv > 2:                                                              # мешок: трава поднимается, верх чуть качается
            top = Y + h * .06 + v - lv; ny = 24; xs = np.linspace(X - v, X + v, ny); wave = np.minimum(h * .03, lv * .2) * np.sin(xs / max(9.0, h * .16) + t * 11) * (1 if lv < 2 * v - 3 else 0); P = np.r_[np.c_[xs, np.maximum(top + wave, Y + h * .06 - v)], [(X + v, Y + h * .06 + v), (X - v, Y + h * .06 + v)]]; lay = f[max(0, int(Y - h)):int(Y + h) + 2, max(0, int(X - h)):int(X + h) + 2].copy(); shape(f, P, (146, 226, 84), (70, 158, 48)); clipbox(f, lay, max(0, int(Y - h)), max(0, int(X - h)), X, Y + h * .06, v, rad * .62)
        if k and u < .22 and e == 0: rframe(f, X, Y, h + 40 * u / .22, h + 40 * u / .22, rad + 40 * u / .22, .8 * (1 - u / .22), 5)
        rbox(f, X - v * .42, Y + h * .06 - v * .62, v * .34, v * .10, v * .10, np.full(3, 255.), np.full(3, 255.), .34, 0.0, np.zeros(3), .5); dot(f, X + h * .74, Y - h * .78, h * .085, (255, 220, 70))


@njit(cache=True)
def rframe(dst, cx, cy, hw, hh, rad, a, w):
    """Белая рамка со скруглением толщиной w внутрь."""
    for y in range(max(0, int(cy - hh - 1)), min(dst.shape[0], int(cy + hh + 2))):
        for x in range(max(0, int(cx - hw - 1)), min(dst.shape[1], int(cx + hw + 2))):
            qx, qy = abs(x + .5 - cx) - hw + rad, abs(y + .5 - cy) - hh + rad; d = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - rad
            if -w - 1 < d < 1: mixp(dst, y, x, 255, 255, 255, cl(.5 - d) * cl(d + w + .5) * a)


@njit(cache=True)
def clipbox(dst, old, y0, x0, cx, cy, v, rad):
    """Всё, что вышло за скруглённое окошко, вернуть как было."""
    for j in range(old.shape[0]):
        for i in range(old.shape[1]):
            y, x = y0 + j, x0 + i; qx, qy = abs(x + .5 - cx) - v + rad, abs(y + .5 - cy) - v + rad; d = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - rad; a = cl(d + .5)
            if a > 0:
                for c in range(3): dst[y, x, c] += (old[j, i, c] - dst[y, x, c]) * a


if __name__ == "__main__": main(SPEC, sim, Scene, ((313.7, 5.4), (318.7, 9.4), (323.7, 12.6), (328.7, 16.0), (333.6, 18.6), (336.5, 19.4)), __file__, 493)
