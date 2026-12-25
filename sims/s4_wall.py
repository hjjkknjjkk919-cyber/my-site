"""s2d04 №15 «Слизь»: каждый удар кормит стенку, она лезет к центру; выживет ли шарик. Откуда: «Крокодил» Eg990emfefc, 15-я механика, 6:00–6:34.
С кадров снято: шар радиусом 0,033 круга летит прямо (тяжести нет) ≈ 1 180 px/с; на месте удара вырастает гладкий горб высотой ≈ 0,2 радиуса и шириной ≈ 0,35 рад, повторный удар делает из него шип до самого центра; отскок — по форме стенки;
3 удара на 2-й секунде, 20 на 11-й, 51 на 21-й, 161 на 33-й, потом стенка смыкается. В самой середине остаётся просвет чуть шире шара — через него он перескакивает из кармана в карман, пока не заполнит все. Своё: мятная слизь с пузырьками и бликом, горб пружинит, звук слизи."""
import math
from multiprocessing import Pool
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_15", ref="scratchpad/cmp/Eg990emfefc")
M = 720; HOLE = 24.0; RB = 16.0; SG = .130; SUB = 5; TA = np.arange(M) * 2 * np.pi / M


@njit(cache=True)
def rise(u):
    """Горб растёт за четверть секунды и пружинит."""
    if u <= 0: return 0.0
    return 1 - math.exp(-(u / .085) ** 1.6) * math.cos(min(u, .16) * 9.0) + (.16 * math.exp(-(u - .16) / .10) * math.sin((u - .16) * 34) if u > .16 else 0.0)


@njit(cache=True)
def nearest(h, x, y):
    """Ближайшая точка стенки (ломаная r = RI − h(θ)) к шару: расстояние, точка, угол."""
    b = 1e18; bx = by = 0.0; bi = 0; px, py = RI - h[M - 1], 0.0; a = 2 * math.pi * (M - 1) / M; px, py = px * math.cos(a), px * math.sin(a)
    for i in range(M):
        a = 2 * math.pi * i / M; r = RI - h[i]; qx, qy = r * math.cos(a), r * math.sin(a); ex, ey = qx - px, qy - py; L = ex * ex + ey * ey; u = 0.0 if L < 1e-12 else min(1.0, max(0.0, ((x - px) * ex + (y - py) * ey) / L)); cx, cy = px + u * ex, py + u * ey; d = (x - cx) ** 2 + (y - cy) ** 2
        if d < b: b = d; bx, by, bi = cx, cy, i
        px, py = qx, qy
    return math.sqrt(b), bx, by, bi


@njit(cache=True)
def run(seed, x, y, vx, vy, AM, tmax, path, hits):
    """Полёт до конца. hits: миг, угол, высота горба, x, y, сила удара. Возвращает миг, когда шар зажало, и число ударов."""
    np.random.seed(seed); h = 1 / 60 / SUB; base = np.zeros(M); now = np.zeros(M); nh = 0; old = 0; last = -1.0; jam = 0; q = 0; free = 1.0
    while q * h < tmax:
        t = q * h
        if q % SUB == 0: k = q // SUB; path[k, 0], path[k, 1], path[k, 2] = x, y, nh
        while old < nh and t - hits[old, 0] > .75:
            for i in range(M): d = abs((2 * math.pi * i / M - hits[old, 1] + math.pi) % (2 * math.pi) - math.pi); base[i] = min(RI - HOLE, base[i] + hits[old, 2] * math.exp(-(d / SG) ** 2))
            old += 1
        for i in range(M): now[i] = base[i]
        for j in range(old, nh):
            g = rise(t - hits[j, 0]) * hits[j, 2]; c = int(round(hits[j, 1] / (2 * math.pi) * M))
            for w in range(-46, 47): i = (c + w) % M; d = w * 2 * math.pi / M; now[i] = min(RI - HOLE, now[i] + g * math.exp(-(d / SG) ** 2))
        x += vx * h; y += vy * h; d, bx, by, bi = nearest(now, x, y); inside = math.hypot(x, y) < RI - now[int(round((math.atan2(y, x) % (2 * math.pi)) / (2 * math.pi) * M)) % M]
        if d < RB or not inside:
            s = 1.0 if inside else -1.0; nx, ny = (x - bx) / (d + 1e-9) * s, (y - by) / (d + 1e-9) * s; x, y = bx + nx * RB, by + ny * RB; b = -(vx * nx + vy * ny); d2, _a, _b, _c = nearest(now, x, y); jam = jam + 1 if d2 < RB * .80 else max(0, jam - 1)
            if b > 0:
                vx += 2 * b * nx; vy += 2 * b * ny; c = np.random.normal(0, .05); vx, vy = vx * math.cos(c) - vy * math.sin(c), vx * math.sin(c) + vy * math.cos(c)
                if t - last > .055 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, math.atan2(by, bx) % (2 * math.pi), AM * np.random.uniform(.82, 1.18), bx, by, b; nh += 1; last = t
        if q % 60 == 0:
            free = 0.0
            for i in range(M): free += (RI - now[i]) ** 2 / M / RI ** 2
        if jam > 9 or free < .050: return t, nh, free
        q += 1
    return -1.0, nh, free


def start(seed): r = np.random.default_rng(int(seed)); a, b = r.uniform(0, 6.283, 2); v = r.uniform(1260, 1420); return int(seed), 150 * math.cos(a), 150 * math.sin(a), v * math.cos(b), v * math.sin(b), 74.0 + 3.0 * (seed % 12)


def trial(seed):
    p, h = np.zeros((1600, 3)), np.zeros((600, 6)); t, n, f = run(*start(seed), 25.0, p, h)
    if t < 0: return 1e9, seed, t, n, f
    a = np.histogram(h[:n, 1], 12, (0, 2 * np.pi))[0]; g = np.diff(h[:n, 0]).max(); return abs(t - 20.6) + 14 * max(0, f - .08) + .12 * a.std() + 2 * max(0, g - .75) + 3 * max(0, h[0, 0] - .32), seed, t, n, f


def sim(seed=-1):
    if seed < 0:
        with Pool(4) as p: r = sorted(p.map(trial, range(260), chunksize=4))
        print([tuple(round(float(v), 3) for v in q) for q in r[:5]]); seed = r[0][1]
    p, h = np.zeros((1600, 3)), np.zeros((600, 6)); t, n, f = run(*start(seed), 25.0, p, h); m = int(t * FPS); N = m + int(1.15 * FPS); p = np.r_[p[:m], np.repeat(p[m - 1:m], N - m, 0)]; h = h[:n]
    np.savez(OUT / "s15.npz", cnt=p[:, 2], path=p + np.array([CX, CY, 0]), hits=h, done=m / FPS); print("запуск", seed, "зажало на", round(t, 2), "ударов", n, "свободно", round(f, 3), "кадров", N, "=", round(N / FPS, 2), "| по 2 с:", p[::120, 2].astype(int))


@njit(cache=True)
def slime(dst, hh, bx, by, br, t, flash):
    """Слизь: у внутреннего края светлая, к стенке темнее, блик вдоль края, пузырьки внутри."""
    x0, x1, y0, y1 = int(CX - RI - 1), int(CX + RI + 2), max(0, int(CY - RI - 1)), min(dst.shape[0], int(CY + RI + 2)); n = len(hh)
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx, dy = x + .5 - CX, y + .5 - CY; r = math.hypot(dx, dy)
            if r > RI + 1: continue
            a = math.atan2(dy, dx) / (2 * math.pi) * n; a += n * (a < 0); i = int(a); u = a - i; i %= n; j = (i + 1) % n; q = RI - (hh[i] + (hh[j] - hh[i]) * u); sl = (hh[j] - hh[i]) * n / (2 * math.pi) / max(q, 14.0); d = (r - q) / math.sqrt(1 + sl * sl)
            if d < -.6: continue
            c = cl(d + .5); k = cl(d / 70.0); g = r / RI; R0, G0, B0 = 118 - 92 * k, 255 - 92 * k, 214 - 66 * k; s = 1 - .42 * g * g * k; R0 *= s; G0 *= s; B0 *= s; w = .62 * math.exp(-((d - 11) / 3.6) ** 2) * (.55 + .45 * math.sin(a * 2 * math.pi / n * 7 + 1.0)) + .18 * math.exp(-((d - 22) / 7.0) ** 2) + flash * (1 - k * .4); w = min(1.0, w); mixp(dst, y, x, R0 + (255 - R0) * w, G0 + (255 - G0) * w, B0 + (255 - B0) * w, c)
    for k in range(len(bx)):                                                    # пузырьки видны только в толще слизи
        a = math.atan2(by[k] - CY, bx[k] - CX) / (2 * math.pi) * n; a += n * (a < 0); q = RI - hh[int(a) % n]; r = math.hypot(bx[k] - CX, by[k] - CY); v = cl((r - q - br[k] - 14) / 14.0)
        if v <= 0: continue
        for y in range(max(0, int(by[k] - br[k] - 1)), min(dst.shape[0], int(by[k] + br[k] + 2))):
            for x in range(int(bx[k] - br[k] - 1), int(bx[k] + br[k] + 2)):
                d = math.hypot(x + .5 - bx[k], y + .5 - by[k]); e = cl(br[k] - d + .5) * (.10 + .34 * cl((d - br[k] + 3.4) / 2.4)) + .75 * cl(br[k] * .24 - math.hypot(x + .5 - bx[k] + br[k] * .36, y + .5 - by[k] + br[k] * .36) + .5); mixp(dst, y, x, 236, 255, 248, e * v)


class Scene(Fast):
    NO = 15; LABEL = "BOUNCES"; EVERY = 6; ROWS = [[("EVERY BOUNCE", WHITE)], [("FEEDS", RED), ("THE WALL.", WHITE)], [("CAN THE BALL", WHITE)], [("SURVIVE?", RED)]]

    def setup(s):
        h = s.z["hits"]; s.h = h; s.done = float(s.z["done"]); d = np.abs((TA[None] - h[:, 1:2] + np.pi) % (2 * np.pi) - np.pi); s.B = h[:, 2:3] * np.exp(-(d / SG) ** 2); s.C = np.r_[np.zeros((1, M)), np.cumsum(s.B, 0)]; r = np.random.default_rng(15); a, q = r.uniform(0, 6.283, 150), RI * np.sqrt(r.uniform(.02, .95, 150)); s.b = CX + q * np.cos(a), CY + q * np.sin(a), r.uniform(3.5, 11, 150); s.last(s.done + .22, "SWALLOWED"); s.off = True

    def at(s, i): return s.z["path"][i:i + 1, :2], np.array([RB]), np.array([0])

    def draw(s, f, i, t):
        k = int(np.searchsorted(s.h[:, 0], t, "right")); j = int(np.searchsorted(s.h[:, 0], t - .75)); hh = s.C[j].copy()
        for q in range(j, k): hh += s.B[q] * rise(t - s.h[q, 0])
        hh = np.clip(hh, 0, RI - HOLE); u = t - s.done; (x, y) = s.z["path"][i, :2]
        if u > 0: e = ease(u / .30); hh = hh + (RI - hh) * e
        P = s.z["path"]
        for g in range(12, 0, -1):
            if i - g >= 0 and u <= 0: dot(f, P[i - g, 0], P[i - g, 1], RB * (1 - .055 * g), (255, 86, 96), .13 * (1 - g / 13))
        if u < .30: shine(f, x, y, 70, np.array([255., 90, 90]), .5)
        if hh.max() > .3: slime(f, hh, *s.b, t, .9 * math.exp(-(u - .30) / .12) if u > .30 else 0.0)
        if u < .26: v = 1 - max(0, u) / .26 * .8; ball(f, x, y, RB * v, (255, 92, 96))
        circle(f, CX, CY, RI, 8.0, np.array(WHITE, float), 1.0, .20 + (.6 * math.exp(-(u - .3) / .2) if u > .3 else 0), 22.0 + (34 if u > .3 else 0))
        for e in s.h[(s.h[:, 0] <= t) & (s.h[:, 0] > t - .30)]:                 # брызги слизи
            v = t - e[0]; q = np.random.default_rng(int(e[0] * 1e4)); m = 7; a = math.atan2(e[4], e[3]) + np.pi + q.normal(0, .8, m); w = q.uniform(120, 420, m); disc(f, CX + e[3] + w * v * np.cos(a), CY + e[4] + w * v * np.sin(a), np.zeros(m), q.uniform(2.5, 6, m) * (1 - v / .30), np.tile([[150., 255, 224]], (m, 1)), np.full(m, .95))


if __name__ == "__main__": main(SPEC, sim, Scene, ((361.6, .9), (366.0, 4.0), (373.7, 9.0), (382.6, 13.5), (389.1, 17.5), (393.0, 20.2)), __file__)
