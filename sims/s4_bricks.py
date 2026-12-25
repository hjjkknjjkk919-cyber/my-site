"""s2d04 №21 «512 плиток»: шарик бьёт расписную тарелку изнутри; каждые 25 разбитых плиток — ещё один шарик. Откуда: «Змея» 9rIpGvxLe84, 3-я механика, 0:53–1:23.
С кадров снято: кольцо из 512 кирпичей вокруг дыры радиусом ≈ 0,36 круга, без тяжести, скорость шаров постоянная; осталось 498, 469, 370, 221, 41 через ≈ 5, 10, 15, 20, 25 с; под конец шаров ≈ 20.
Своё: не радуга, а керамическая тарелка с росписью (кобальт, бирюза, золото), удар выбивает плитку в черепки; вопрос — уцелеет ли хоть одна. Звук — глиняные черепки."""
import math
from multiprocessing import Pool
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_21", ref="scratchpad/scan/sb/9rIpGvxLe84")
R0, R1, ROW = 176.0, 487.0, 12; RB = 12.0; SUB = 16; EACH = 25; TOTAL = 512; V0, V1 = 1250.0, 1850.0; GAPW = 2.6; BOX = 1000
def rows():
    r = np.linspace(R0, R1, ROW + 1); m = (r[1:] + r[:-1]) / 2; n = np.round(m / m.sum() * TOTAL).astype(int); n[-1] += TOTAL - n.sum(); return r, n
RR, NN = rows(); FIRST = np.r_[0, np.cumsum(NN)]; OFF = np.random.default_rng(21).uniform(0, 1, ROW)


@njit(cache=True)
def run(x, y, vx, vy, seed, rr, nn, first, off, tmax, rec, nb, ev, wall):
    """Шарики летят прямо, отражаются от плиток, круга и друг от друга; разбитая плитка исчезает. ev — t, номер, x, y плитки, x, y удара, новый ли шар."""
    np.random.seed(seed); B = np.zeros((40, 4)); B[0, 0], B[0, 1], B[0, 2], B[0, 3] = x, y, vx, vy; n = 1; on = np.ones(TOTAL, np.bool_); h = 1 / 60 / SUB; e = w = 0; F = int(tmax * 60); H = (rr[1] - rr[0])
    for q in range(F * SUB):
        t = q * h
        if q % SUB == 0:
            for i in range(n): rec[q // SUB, i, 0], rec[q // SUB, i, 1] = B[i, 0], B[i, 1]
            nb[q // SUB] = n
        want = V0 + (V1 - V0) * min(1.0, t / 18)
        for i in range(n):
            s = want / math.hypot(B[i, 2], B[i, 3]); B[i, 2] *= s; B[i, 3] *= s; B[i, 0] += B[i, 2] * h; B[i, 1] += B[i, 3] * h; px, py = B[i, 0], B[i, 1]; d = math.hypot(px, py)
            if d > RI - RB:
                ux, uy = px / d, py / d; b = B[i, 2] * ux + B[i, 3] * uy; B[i, 0], B[i, 1] = ux * (RI - RB), uy * (RI - RB)
                if b > 0:
                    a = (np.random.random() - .5) * .16; B[i, 2] -= 2 * b * ux; B[i, 3] -= 2 * b * uy; c, z = math.cos(a), math.sin(a); B[i, 2], B[i, 3] = B[i, 2] * c - B[i, 3] * z, B[i, 2] * z + B[i, 3] * c
                    if w < len(wall): wall[w, 0], wall[w, 1], wall[w, 2] = t, px, py; w += 1
            elif d > rr[0] - RB:
                a = math.atan2(py, px); best, bn, bx, by = RB, -1, 0.0, 0.0
                for r in range(max(0, int((d - RB - rr[0]) / H)), min(ROW, int((d + RB - rr[0]) / H) + 1)):
                    k0 = (a / 6.283185307 - off[r] / nn[r]) * nn[r]; sp = int(RB / (d * 6.283 / nn[r])) + 1
                    for k in range(int(math.floor(k0)) - sp, int(math.floor(k0)) + sp + 1):
                        j = first[r] + (k % nn[r])
                        if not on[j]: continue
                        g = GAPW / 2 / d; a0, a1 = (k + off[r]) / nn[r] * 6.283185307 + g, (k + 1 + off[r]) / nn[r] * 6.283185307 - g; aa = min(max(a, a0), a1); q0 = min(max(d, rr[r] + GAPW / 2), rr[r + 1] - GAPW / 2); cx, cy = q0 * math.cos(aa), q0 * math.sin(aa); z = math.hypot(px - cx, py - cy)
                        if z < best: best, bn, bx, by = z, j, cx, cy
                if bn >= 0:
                    r = 0
                    while first[r + 1] <= bn: r += 1
                    mid = (bn - first[r] + .5 + off[r]) / nn[r] * 6.283185307; rm = (rr[r] + rr[r + 1]) / 2; mx, my = rm * math.cos(mid), rm * math.sin(mid); nx, ny = (px - bx, py - by) if best > .5 else (px - mx, py - my); z = math.hypot(nx, ny) + 1e-9; nx /= z; ny /= z; b = B[i, 2] * nx + B[i, 3] * ny
                    if b < 0: B[i, 2] -= 2 * b * nx; B[i, 3] -= 2 * b * ny
                    B[i, 0] = bx + nx * RB; B[i, 1] = by + ny * RB; on[bn] = False; ev[e, 0], ev[e, 1], ev[e, 2], ev[e, 3], ev[e, 4], ev[e, 5], ev[e, 6] = t, bn, mx, my, bx, by, 0; e += 1
                    if e % EACH == 0 and n < 40 and e < TOTAL: a = math.atan2(-my, -mx) + (np.random.random() - .5) * 1.4; B[n, 0], B[n, 1], B[n, 2], B[n, 3] = mx, my, want * math.cos(a), want * math.sin(a); n += 1; ev[e - 1, 6] = 1
                    if e == TOTAL: return e, w, t
        for i in range(n):
            for j in range(i + 1, n):
                dx, dy = B[j, 0] - B[i, 0], B[j, 1] - B[i, 1]; d = math.hypot(dx, dy)
                if 1e-6 < d < 2 * RB:
                    ux, uy = dx / d, dy / d; b = (B[j, 2] - B[i, 2]) * ux + (B[j, 3] - B[i, 3]) * uy; z = (2 * RB - d) / 2; B[i, 0] -= ux * z; B[i, 1] -= uy * z; B[j, 0] += ux * z; B[j, 1] += uy * z
                    if b < 0: B[i, 2] += b * ux; B[i, 3] += b * uy; B[j, 2] -= b * ux; B[j, 3] -= b * uy
    return e, w, -1.0


AIM = np.array([(3.6, 498), (7.4, 465), (11.0, 368), (14.8, 215), (18.4, 41), (20.7, 0)], float)
def play(seed):
    r = np.random.default_rng(seed); a = r.uniform(0, 6.283); q = R0 - 40; x, y = q * math.cos(a), q * math.sin(a); b = a + r.uniform(-.5, .5); rec, nb, ev, wall = np.zeros((26 * 60, 40, 2)), np.zeros(26 * 60, int), np.zeros((TOTAL, 7)), np.zeros((20000, 3)); e, w, t = run(x, y, V0 * math.cos(b), V0 * math.sin(b), seed, RR, NN, FIRST, OFF, 26.0, rec, nb, ev, wall); return rec, nb, ev[:e], wall[:w], t


def trial(seed):
    rec, nb, ev, wall, t = play(seed)
    if t < 0: return 1e9, seed, t, 0
    left = TOTAL - np.searchsorted(ev[:, 0], AIM[:-1, 0]); gap = ev[-1, 0] - ev[-2, 0]; return abs(t - 20.7) * 1.2 + (np.abs(left - AIM[:-1, 1]) / 60).sum() + 1.5 * abs(gap - .8) + 3 * (ev[0, 0] > .3), seed, t, gap


def sim(seed=-1):
    if seed < 0:
        trial(0)
        with Pool(4) as p: r = sorted(p.map(trial, range(1, 3000), chunksize=8))
        print([(round(q[0], 2), q[1], round(q[2], 1), round(q[3], 2)) for q in r[:4]], "медиана конца", round(float(np.median([q[2] for q in r])), 1)); seed = r[0][1]
    rec, nb, ev, wall, t = play(int(seed)); F = int((t + 1.25) * 60); last = rec[int(t * 60)].copy(); dead = nb[: int(t * 60) + 1][-1]; v = (rec[int(t * 60)] - rec[int(t * 60) - 1])
    for f in range(int(t * 60) + 1, F): nb[f] = dead; last = last + v; d = np.hypot(*last.T); o = d > RI - RB; n = last / np.maximum(d, 1e-9)[:, None]; b = (v * n).sum(1); v = np.where((o & (b > 0))[:, None], v - 2 * b[:, None] * n, v); last = np.where(o[:, None], n * (RI - RB), last); rec[f] = last
    f = np.arange(F) / 60; cnt = TOTAL - np.searchsorted(ev[:, 0], f, "right"); np.savez(OUT / "s21.npz", cnt=cnt, rec=rec[:F].astype(np.float32), nb=nb[:F], ev=ev, wall=wall, done=t); print("запуск", int(seed), "кадров", F, "=", round(F / 60, 2), "последняя", round(t, 2), "шаров", dead, "| осталось по 2 с:", cnt[::120])


GLAZE = dict(k=(34, 78, 196), n=(24, 48, 132), w=(246, 240, 224), t=(28, 186, 184), g=(250, 190, 58), r=(226, 82, 58))
LOOK = [("g", "k"), ("k", "w"), ("w", "r"), ("t", "w"), ("n", "g"), ("w", "t"), ("r", "w"), ("t", "n"), ("w", "k"), ("k", "g"), ("g", "r"), ("n", "t")]


class Scene(Fast):
    NO = 21; LABEL = "TILES LEFT"; EVERY = 3; ROWS = [[("25 BROKEN TILES", WHITE)], [("= A NEW BALL.", WHITE)], [("WILL ANY TILE", WHITE)], [("SURVIVE?", RED)]]

    def setup(s):
        y, x = np.mgrid[0:BOX, 0:BOX] + .5 - 500; r = np.hypot(x, y); a = np.arctan2(y, x) / (2 * np.pi); k = np.clip(((r - R0) / (RR[1] - RR[0])).astype(int), 0, ROW - 1); n = NN[k]; q = a * n - OFF[k]; j = np.floor(q); s.id = FIRST[k] + (j.astype(int) % n); s.id[(r < R0) | (r >= R1)] = TOTAL; u = (q - j - .5) * 2 * np.pi * r / n; w = 2 * np.pi * r / n / 2 - GAPW / 2; hh = (RR[1] - RR[0]) / 2 - GAPW / 2; v = r - (RR[k] + RR[k + 1]) / 2; c = 4.0; qx, qy = np.abs(u) - w + c, np.abs(v) - hh + c; d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - c; s.cov = np.where(s.id < TOTAL, np.clip(.5 - d, 0, 1), 0).astype(np.float32)[..., None]
        A = np.array([GLAZE[p] for p, _ in LOOK], float)[k]; B_ = np.array([GLAZE[p] for _, p in LOOK], float)[k]; o = np.abs(u) / (w * .52) + np.abs(v) / (hh * .66); m = np.clip((1 - o) * 9, 0, 1)[..., None]; ring = np.clip(1.6 - np.abs(o - 1.55) * 9, 0, 1)[..., None] * .65; col = A + (B_ - A) * np.maximum(m, ring); dot_ = np.clip((.34 - o) * 12, 0, 1)[..., None]; col = col + (A - col) * dot_; g = np.clip((d + 5) / 5, 0, 1)[..., None]; li = ((-x * .45 - y * .9) / np.maximum(r, 1))[..., None]; s.plate = np.clip(col * (1 + .05 * np.random.default_rng(1).normal(0, 1, TOTAL + 1)[s.id])[..., None] * (.90 + .16 * (1 - g)) * (1 - .34 * g * (v / hh)[..., None] * np.sign(1)) + 60 * np.exp(-(((v + hh * .45) / (hh * .16)) ** 2))[..., None] * (np.abs(u) < w * .72)[..., None] * .55, 0, 255).astype(np.float32); s.row = np.repeat(np.arange(ROW), NN); s.ev = s.z["ev"]; s.te = np.full(TOTAL + 1, 1e9); s.te[s.ev[:, 1].astype(int)] = s.ev[:, 0]; s.te[TOTAL] = -1; s.done = float(s.z["done"]); s.last(s.done + .05, "NONE LEFT!"); q = np.random.default_rng(8); s.p = q.uniform(0, 1, (TOTAL, 9, 5)); s.off = None

    def draw(s, f, i, t):
        g = f[int(CY) - 500:int(CY) + 500, int(CX) - 500:int(CX) + 500]; on = (s.te > t).astype(np.float32); on[TOTAL] = 0; g += s.plate * s.cov * on[s.id][..., None]; circle(f, CX, CY, RI, 8.0, np.array(WHITE, float), 1.0, .20 + (.5 * math.exp(-(t - s.done) / .2) if t > s.done else 0), 40.0); a, b = np.searchsorted(s.ev[:, 0], [t - .62, t], "right")
        for m in range(a, b):                                                   # черепки
            te, j, mx, my, hx, hy, new = s.ev[m]; u = t - te; w = s.p[m]; k = int(s.row[int(j)]); big = 1.5 if m == TOTAL - 1 else 1.0; c = np.array([GLAZE[LOOK[k][0]], GLAZE[LOOK[k][1]]], float)[(w[:, 4] > .72).astype(int)]; ang = np.arctan2(my - hy, mx - hx) + (w[:, 0] - .5) * 3.4; v = (70 + 300 * w[:, 1]) * big; r = v * (1 - math.exp(-3.4 * u)) / 3.4; px, py = CX + mx + (w[:, 2] - .5) * 34 + r * np.cos(ang), CY + my + (w[:, 3] - .5) * 18 + r * np.sin(ang) + 260 * u * u; chip(f, px, py, w[:, 0] * 6 + u * 12 * (w[:, 1] - .5), (6.5 + 8 * w[:, 3]) * big * (1 - .35 * u / .62), c, np.full(9, min(1, (1 - u / .62) * 2.2)))
            if u < .13: shine(f, CX + hx, CY + hy, 52.0 * big, np.array([255., 250, 235]), .85 * (1 - u / .13))
            if new and u < .4: e = u / .4; dot(f, CX + mx, CY + my, 16 + 44 * e, YELLOW, .8 * (1 - e) ** 1.5, 16 + 44 * e - 4 * (1 - e) - .5)
        if s.ev[-2, 0] < t < s.done: _, _, mx, my, *_ = s.ev[-1]; u = t - s.ev[-2, 0]; k = .5 + .5 * math.sin(u * 13 - 1.5); dot(f, CX + mx * .985, CY + my * .985, 34 + 6 * k, RED, min(1, u / .15) * (.55 + .45 * k), 30 + 6 * k)      # последняя: обведена
        n = int(s.z["nb"][i]); P = s.z["rec"][:, :n].astype(float) + CC
        for q in range(6, 0, -1):
            if i - q >= 0: k = min(n, int(s.z["nb"][i - q])); disc(f, P[i - q, :k, 0], P[i - q, :k, 1], np.zeros(k), np.full(k, RB * (1 - .11 * q)), np.full((k, 3), 255.), np.full(k, .16 * (1 - q / 7)))
        for x, y in P[i]: shine(f, x, y, 40.0, np.array([255., 255, 255]), .40)
        splat(f, P[i, :, 0], P[i, :, 1], np.full(n, RB), np.repeat(np.array([[250, 250, 255]], np.float32), n, 0))


if __name__ == "__main__": main(SPEC, sim, Scene, ((54.3, .4), (59.3, 3.6), (64.2, 7.4), (69.2, 11.0), (74.1, 14.8), (79.0, 18.4)), __file__, 489)
