"""s2d02 №1 — LOVE TRAP: капкан-демон с сердечком-приманкой (плоский 2D, рисунок — trap_art.py).
Одинокий моти прыгает к сердечку → щелчок → наружу вылетают двое: пара. Дальше каждый съеденный выходит парой: 2 → 4 → … → 2 000.
Капкан втягивает всех, надувает пузырь, шары внутри делятся: 4 000 → 8 000, пузырь лопается, экран забит, из шаров — гигантское сердце.
Физика — свои диски (мелкие шаги, сетка, отскок), считается заранее вместе с событиями для звука; кадр — чистая функция номера.
Запуск: python3 s2d02_trap.py probe | stills t1,t2,… [лист.jpg] | render [out.mp4]"""
import math, os, subprocess, sys
from functools import lru_cache
from pathlib import Path
import engine                                                               # раньше numba: вертикальному кадру — свой кэш сборки
import cv2, numba as nb, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
import autocam, subpx, trap_art as TA
from chunks import Chunks
from mochi_style import (W, H, CX, CY, R0, C, NAMES, PORTRAIT, SUBPX, FALL, dust_at, ring_shake, Transition, CoupleFinale, Fireflies, LiquidGlass, draw_big_counter, draw_couple_member, draw_heart, draw_total,
                         jelly_mochi, make_bg, name_layer, put_hud, ring_layer, smooth, total_count, zoom)
from trap_art import HINGE, PHI1, RJ, THC

HERE = Path(__file__).parent; OUT = HERE / "out" / ("shorts" if PORTRAIT else "s2d02"); TICK, SUB, FPS = 30, 10, autocam.VFPS; DF = FPS // TICK; G = 1900.0        # физика — 30 тактов в секунду; DF — кадров на такт: в Shorts 2 (60 к/с), событиям это не мешает
TC, TARGET, RW, RS = 2000, 8000, R0 - 8.0, 8.70                                           # круг полон на 2 000; цель; стенка круга
T_SNAP1, T_OUT1 = 1.02, 1.52                                                    # хук: щелчок и выход пары (секунды ролика)
HS, HV0, T0 = autocam.HS, 0.0, 2.45                                             # игра (общий план) — с этой секунды
SHOT = autocam.Shot(HV0, 1.74 / HS, T0 / HS, z=1.46 if PORTRAIT else 1.8, c=(CX, CY + 175.0) if PORTRAIT else (CX, 780.0), pair=(CX, CY + 367.0), push=1.10)
HY, HK = (CY + 10, 1.12) if PORTRAIT else (CY - 78, 1.0)                         # большое сердце из шаров: середина и размер
NEAR = 42.0 if PORTRAIT else 50.0                                               # крупный план: наименьший радиус моти на экране
GONE = H - CY + 90.0 if PORTRAIT else 420.0                                     # на сколько капкан падает, чтобы уйти за нижний край
THROAT = CY + 372.0                                                             # горло: сюда уходит воронка засасывания (между глазами, за головой)
HOLD, DROP, XF = CoupleFinale.HOLD, 1.6, 0.6
PAL = [(255, 196, 84), (126, 168, 255), (178, 146, 250), (246, 104, 82), (255, 164, 118), (98, 212, 190)]                     # палитра шаров №1 (как была у катаны, чуть сочнее)
HEART = [(255, 58, 120), (255, 88, 138), (255, 112, 138), (244, 40, 104)]; EDGE = [(255, 244, 236), (255, 226, 214)]; NIGHT = [(50, 46, 112), (62, 54, 132), (78, 62, 150), (44, 58, 128)]; STAR = [(255, 214, 120)]
COLS = PAL + HEART + EDGE + NIGHT + STAR; iH, iE, iN, iS = len(PAL), len(PAL) + 4, len(PAL) + 6, len(PAL) + 10
LG = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]; RR = [30, 28.5, 26.5, 24, 21.5, 19, 16.6, 14.3, 12.1, 10.0, 7.95]                        # радиус шаров от их числа (log2): круг не пустует с первых секунд
rad = lambda n: float(np.interp(math.log2(max(2, n)), LG, RR))


# ---------------- физика ----------------
@nb.njit(cache=True, fastmath=True)
def _jaw(x, y, r, th, side):
    """Контакт шара с дугой, повёрнутой на th (рад). → (проникновение, нормаль x, y, 1 — изнутри / −1 — снаружи / 0 — нет)."""
    a = th * side; c, s = math.cos(a), math.sin(a); dx, dy = x - HINGE[0], y - HINGE[1]; qx = dx * c - dy * s; qy = dx * s + dy * c + RJ; rho = math.hypot(qx, qy) + 1e-9; ph = math.degrees(math.atan2(qx * side, qy))
    if ph < -3 or ph > PHI1 + 15: return 0.0, 0.0, 0.0, 0
    k = 1 - .24 * max(0.0, min(1.0, (ph - 7) / 67.0)); lo, hi, mid = RJ - 41 * k, RJ + 19 * k, RJ
    if ph > PHI1: t = (ph - PHI1) / 16.0; w = 17.5 * (1 - min(.98, t)) ** .66; mid = RJ - 2 - 66 * t * t; lo, hi = mid - w, mid + w
    if rho < mid: pen, nx, ny, f = rho + r - lo, -qx / rho, -qy / rho, 1
    else: pen, nx, ny, f = hi + r - rho, qx / rho, qy / rho, -1
    return pen, nx * c + ny * s, -nx * s + ny * c, f


@nb.njit(cache=True, fastmath=True)
def step(P, V, R, RT, ST, n, g, ths, mode, wx, wy, wr, box, kr, h, ev, vth, seed, Pm, Vm, Rm, STm):
    """Кадр: SUB мелких шагов. mode 0 — пасть открыта, 1 — закрывается (хватает), 2 — закрыта, 3 — открывается, 5 — без капкана.
    Pm, Vm, Rm, STm — сюда копируется состояние в середине такта: из него рисуется промежуточный кадр 60 к/с.
    ST: 0 — в игре, 1 — схвачен дугой, 2 — съеден, 3 — проскальзывает за дугу внутрь, 4 — ведёт сценарий."""
    np.random.seed(seed); sub = len(ths) - 1; ne = 0; rm = 4.0
    for i in range(n):
        if ST[i] != 2: rm = max(rm, R[i], RT[i])
    cell = 2.02 * rm; nx, ny = int((W + 160) / cell) + 3, int((H + 220) / cell) + 3; head = np.zeros(nx * ny + 1, np.int64); idx = np.empty(n, np.int64); cid = np.empty(n, np.int64); W0 = np.empty((n, 2)); cap = 7 * n + 64; con = np.empty((cap, 3)); ci = np.empty((cap, 2), np.int64)
    for s in range(sub):
        th = ths[s + 1]
        for i in range(n):
            W0[i, 0] = P[i, 0]; W0[i, 1] = P[i, 1]
            if ST[i] == 2 or ST[i] == 4: continue
            R[i] += (RT[i] - R[i]) * kr
            if ST[i] == 1: V[i, 0] *= .97; V[i, 1] *= .97
            else: V[i, 1] += g * h
            if ST[i] == 3: V[i, 0] += (CX - P[i, 0]) * 9 * h; V[i, 1] += (CY - P[i, 1]) * 9 * h
            q = 1 - .10 * h; P[i, 0] += V[i, 0] * h * q; P[i, 1] += V[i, 1] * h * q
        nc = 0
        head[:] = 0
        for i in range(n):
            if ST[i] == 2 or ST[i] == 1: cid[i] = -1; continue
            a = int((P[i, 0] + 80) / cell); b = int((P[i, 1] + 160) / cell); a = 0 if a < 0 else nx - 1 if a >= nx else a; b = 0 if b < 0 else ny - 1 if b >= ny else b; cid[i] = b * nx + a; head[cid[i] + 1] += 1
        for c in range(nx * ny): head[c + 1] += head[c]
        fill = head[:-1].copy()
        for i in range(n):
            if cid[i] >= 0: idx[fill[cid[i]]] = i; fill[cid[i]] += 1
        for it in range(2):
            for i in range(n):
                if cid[i] < 0: continue
                a = cid[i] % nx; b = cid[i] // nx
                for bb in range(max(0, b - 1), min(ny, b + 2)):
                    for aa in range(max(0, a - 1), min(nx, a + 2)):
                        c = bb * nx + aa
                        for m in range(head[c], head[c + 1]):
                            j = idx[m]
                            if j <= i: continue
                            dx = P[j, 0] - P[i, 0]; dy = P[j, 1] - P[i, 1]; rr = R[i] + R[j]; d2 = dx * dx + dy * dy
                            if d2 >= rr * rr: continue
                            if d2 < 1e-9: dx = np.random.random() - .5; dy = -.5; d2 = dx * dx + dy * dy
                            d = math.sqrt(d2); ux = dx / d; uy = dy / d; wi = 0.0 if ST[i] == 4 else 1 / (R[i] * R[i]); wj = 0.0 if ST[j] == 4 else 1 / (R[j] * R[j]); w = (rr - d) / (wi + wj + 1e-12) * .9
                            P[i, 0] -= ux * w * wi; P[i, 1] -= uy * w * wi; P[j, 0] += ux * w * wj; P[j, 1] += uy * w * wj
                            if it == 0 and nc < cap: ci[nc, 0] = i; ci[nc, 1] = j; con[nc, 0] = ux; con[nc, 1] = uy; con[nc, 2] = (V[j, 0] - V[i, 0]) * ux + (V[j, 1] - V[i, 1]) * uy; nc += 1
        for i in range(n):
            if ST[i] == 2 or ST[i] == 4: continue
            x, y = P[i, 0], P[i, 1]; r = R[i]
            if mode != 5:
                for side in (-1, 1):
                    pen, ux, uy, f = _jaw(x, y, r, th, side)
                    if f == 0: continue
                    if ST[i] == 3:
                        if f == 1 and pen <= r * .5: ST[i] = 0
                        continue
                    if pen <= 0: continue
                    if f == -1 and (mode == 0 or (mode == 3 and pen > .9 * r)): ST[i] = 3; continue
                    if f == 1 and mode == 2: continue
                    if f == 1 and mode == 1: ST[i] = 1
                    vn = V[i, 0] * ux + V[i, 1] * uy; x += ux * pen; y += uy * pen
                    if nc < cap: ci[nc, 0] = i; ci[nc, 1] = -1; con[nc, 0] = ux; con[nc, 1] = uy; con[nc, 2] = vn; nc += 1
            if box:
                for k in range(4):
                    p, ux, uy = (r - x, 1.0, 0.0) if k == 0 else (x - (W - r), -1.0, 0.0) if k == 1 else (y - (H - r), 0.0, -1.0) if k == 2 else (r - y, 0.0, 1.0)
                    if p > 0:
                        vn = V[i, 0] * ux + V[i, 1] * uy; x += ux * p; y += uy * p
                        if nc < cap: ci[nc, 0] = i; ci[nc, 1] = -2; con[nc, 0] = ux; con[nc, 1] = uy; con[nc, 2] = vn; nc += 1
            else:
                dx, dy = x - wx, y - wy; d = math.hypot(dx, dy)
                if d > wr - r:
                    ux, uy = -dx / d, -dy / d; w = d - (wr - r); vn = V[i, 0] * ux + V[i, 1] * uy; x += ux * w; y += uy * w
                    if nc < cap: ci[nc, 0] = i; ci[nc, 1] = -2; con[nc, 0] = ux; con[nc, 1] = uy; con[nc, 2] = vn; nc += 1
            P[i, 0] = x; P[i, 1] = y
        for i in range(n):
            if ST[i] == 2 or ST[i] == 4: continue
            vx, vy = (P[i, 0] - W0[i, 0]) / h, (P[i, 1] - W0[i, 1]) / h; sp = math.hypot(vx, vy); q = 1.0 if sp < 1900 else 1900 / sp; V[i, 0] = vx * q; V[i, 1] = vy * q
        for k in range(nc):
            i, j = ci[k]; ux, uy, v0 = con[k]
            if v0 > -vth: continue
            if j >= 0:
                vn = (V[j, 0] - V[i, 0]) * ux + (V[j, 1] - V[i, 1]) * uy; w = -.42 * v0 - vn
                if w > 0: wi = R[j] ** 2 / (R[i] ** 2 + R[j] ** 2); V[i, 0] -= ux * w * wi; V[i, 1] -= uy * w * wi; V[j, 0] += ux * w * (1 - wi); V[j, 1] += uy * w * (1 - wi)
            else:
                vn = V[i, 0] * ux + V[i, 1] * uy; w = -.46 * v0 - vn
                if w > 0: V[i, 0] += ux * w; V[i, 1] += uy * w
            if v0 < -vth * 2 and ne < len(ev): ev[ne, 0] = (s + 1) * h; ev[ne, 1] = P[i, 0]; ev[ne, 2] = P[i, 1]; ev[ne, 3] = -v0; ev[ne, 4] = 0 if j >= 0 else 1 if j == -1 else 2; ev[ne, 5] = i; ne += 1
        if s == sub // 2 - 1:
            for i in range(n): Pm[i, 0] = P[i, 0]; Pm[i, 1] = P[i, 1]; Vm[i, 0] = V[i, 0]; Vm[i, 1] = V[i, 1]; Rm[i] = R[i]; STm[i] = ST[i]
    return ne


@lru_cache(None)
def heart_field():
    """Расстояние до контура большого сердца в пикселях: < 0 внутри."""
    t = np.linspace(0, 2 * math.pi, 400); x = CX + 25.6 * HK * 16 * np.sin(t) ** 3; y = HY - 25.4 * HK * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(np.c_[x, y] * 16)], 1, cv2.LINE_8, 4)
    return cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) - cv2.distanceTransform(m, cv2.DIST_L2, 5)


def in_heart(x, y): return heart_field()[np.clip(np.asarray(y).astype(int), 0, H - 1), np.clip(np.asarray(x).astype(int), 0, W - 1)]


def ease_in(k): return k * k * (1.6 * k - .6) if k > .4 else k * k * .1
def back_out(k, s=1.25): k = min(1.0, max(0.0, k)) - 1; return 1 + (s + 1) * k ** 3 + s * k ** 2


class Sim:
    """Весь ролик №1 заранее: массивы по кадрам + состояние капкана + события."""
    def __init__(s, t_max=60.0):
        s.rng = np.random.default_rng(7); M = TARGET + 40; s.P = np.zeros((M, 2)); s.V = np.zeros((M, 2)); s.R = np.full(M, 30.0); s.RT = np.full(M, 30.0); s.ST = np.zeros(M, np.int64); s.col = np.zeros(M, int); s.born = np.full(M, -9.0); s.n = 1; s.ev = []; s.F = []; s.bites = []
        s.mode, s.th, s.t_ph = 0, 0.0, 0.0; s.queue = []; s.outs = []; s.halves = []; s.q0 = 0; s.nb = 0; s.K = 1; s.kk = 0; s.phase = "hook"; s.puff = 0.0; s.bub = None; s.t_pop = s.t_done = s.t_tr = None; s.swell = 0.0
        s.face = dict(lid=0.0, brow=.2, gx=0.0, gy=-.4, pup=.3, mouth=0.0, puff=0.0, sq=0.0, lure=1.0, on=1.0, gap=0.0); s.fl = dict(happy=0, love=0, dizzy=0); s.lasth = 0.0; s.buf = np.zeros((6000, 6)); s.ST[0] = 4; s.evac = 0.0; s.blink = 3.4; s.dropY = 0.0; s.vY = 0.0
        s.mid = (np.zeros((M, 2)), np.zeros((M, 2)), np.zeros(M), np.zeros(M, np.int64)); s.vx = None; s.bub0 = None; fi = 0
        while fi / TICK < t_max:
            t = fi / TICK; s.frame(t, fi)
            if s.t_done is not None and t >= s.t_done: break
            fi += 1
        s.nf = len(s.F)
    # --- сценарий первого моти ---
    def lone(s, t):
        yb = CY + 353.0
        if t < .32: k = t / .32; return CX - 26, CY + 100 + (yb - CY - 100) * k * k, -.16 * min(1, k * 1.6), "happy"
        if t < .80: q = t - .32; return CX - 26, yb, .34 * math.exp(-7 * q) * math.cos(17 * q) if q < .5 else 0.0, "look_r" if t < .47 else "love_r"
        hx, hy = CX + 26, CY + 372 - 150; k = min(1.0, (t - .80) / .20); return CX - 26 + 30 * smooth(k), yb - (yb - hy - 46) * math.sin(math.pi / 2 * k), -.22 * (1 - k * .5), "love_r" if k < .75 else "shock"
    # --- кадр ---
    def frame(s, t, fi):
        f = s.face; tgt = {}; sub = 48 if s.mode == 1 else SUB; hd = 1 / (TICK * sub); ths = np.full(sub + 1, s.th); g = G; wall = (CX, CY, RW); box = 0; kr = .05; vth = 110.0; ph0 = s.phase; was = dict(f, inner=s.swell, y=s.dropY); s.te = t - (DF - 1) / FPS      # te — когда начало такта видно на экране
        def go(fn):
            for q in range(len(ths)): ths[q] = math.radians(max(-2.0, fn(t - 1 / TICK + q * hd)))
        def blow():
            nonlocal wall, g, kr, vth
            s.bubble(t, go, tgt, ths); wall = (CX, s.bub[1], s.bub[2]); g = 260.0; s.mode = 5; kr = .35; vth = 1e9
        if s.phase == "hook" and t < T_SNAP1 - .10:
            x, y, *_ = s.lone(t); s.P[0] = x, y - 26; tgt = dict(lid=0.0 if t < .42 else .30 if t < .66 else .62, brow=.9, gx=0, gy=-.9, pup=.25); s.mode = 0
        elif s.phase == "hook": s.phase = "play"; s.snap(t)
        if s.mode == 1 and sub == SUB: sub = 48; hd = 1 / (TICK * sub); ths = np.full(sub + 1, math.radians(s.th))
        if s.phase in ("play", "last"): s.jaws(t, go, tgt)
        elif s.phase == "suck":
            q = t - s.t_ph; s.mode = 4; s.vx is None and s.spin(); go(lambda u: (1.6 * math.sin(u * 60) + 3) * min(1, (u - s.t_ph) / .1)); tgt.update(lid=1.0, brow=-.7, pup=.95, mouth=1.0, puff=min(1.0, q / .8), lure=.0, gap=1.0)
            if q > s.vx["end"] + .03: s.ST[: s.n] = 2; s.phase = "gulp"; s.t_ph = t; s.ev.append((t, "snap", 0.0, 1.0, s.n))
        elif s.phase == "gulp":                                              # проглотил всех: тишина, щёки ходят
            q = t - s.t_ph; s.mode = 2; go(lambda u: THC * ease_in(min(1, (u - s.t_ph) / .10)) if u - s.t_ph < .10 else THC - 4 * max(0, math.sin((u - s.t_ph - .10) * 2 * math.pi / .24)) * (1 - (u - s.t_ph) / .8)); tgt.update(lid=.9, brow=-.5, pup=.8, puff=1.0 + .35 * abs(math.sin(q * 2 * math.pi / .48)), lure=0.0, mouth=0); s.fl["happy"] = 1 if .12 < q < .55 else 0
            for m in range(3):
                if abs(q - (.12 + .16 * m)) < .5 / TICK: s.ev.append((t, "chew", 0.0, .8 - .1 * m, 0))
            if q > .66: s.phase = "bubble"; s.t_ph = t; s.fl["happy"] = 0; s.ev.append((t, "bubble", 0.0, 1.0, 0)); s.start_bubble(); blow()      # пузырь надувается в том же такте: иначе 2 000 шаров из рта на один кадр разлетаются кучей
        elif s.phase == "bubble": blow()
        elif s.phase == "screen":
            q = t - s.t_pop; box = 1; s.mode = 5; g = 1500.0 * min(1.0, q / .4); s.RT[: s.n] = 4.1 + (RS - 4.1) * smooth(q / .85); kr = .3; vth = 200.0; s.fl["dizzy"] = 1; s.vY += 2600 / TICK; s.dropY = min(GONE, s.dropY + s.vY / TICK); go(lambda u: -2.0)
            if q > 1.15 and s.t_done is None: s.paint(t); s.t_done = t + 1.05                      # экран забит → волна цвета → сердце; дальше шары стоят
        if ph0 == "suck": s.swirl(t)
        else: ne = step(s.P, s.V, s.R, s.RT, s.ST, s.n, g, ths, s.mode, *map(float, wall), box, kr * SUB / sub, hd, s.buf, vth, fi, *s.mid); s.hits(s.te, ne)
        s.th = math.degrees(ths[-1]); s.after(t)
        # лицо: плавно к цели
        tgt.setdefault("gap", 0.0)
        for k, v in tgt.items(): f[k] += (v - f[k]) * (.55 if k in ("lid", "mouth", "puff", "lure", "gap") else .30)
        if s.phase in ("play", "last") and t > s.blink and s.mode == 0: s.blink = t + s.rng.uniform(2.0, 3.6)
        s.record(t, ph0, ths, was, dict(f, inner=s.swell, y=s.dropY))
    def record(s, t, ph0, ths, was, now):
        """Кадры такта. В Shorts их два: середина такта (t − 1/60) и его конец."""
        def add(t, st, ph, bub, th0, th1, face, **q):
            P, V, R, ST = st; n = s.n; s.F.append(dict(t=t, n=n, P=P[:n].astype(np.float32), V=V[:n].astype(np.float32), R=R[:n].astype(np.float32), ST=ST[:n].astype(np.int8), phase=ph, bub=bub, **q,
                S=dict(thL=math.degrees(th1), thR=math.degrees(th1), thp=math.degrees(th0), sway=.12 * math.sin(t * 3.1), happy=s.fl["happy"], love=0, dizzy=s.fl["dizzy"], **{k: float(v) for k, v in face.items()})))
        m = len(ths) // 2; bub = tuple(s.bub) if s.phase == "bubble" else None
        if DF == 2 and t > 0:
            h = {k: (was[k] + now[k]) / 2 for k in now}; k = {}
            if s.phase != ph0 and s.phase in ("bubble", "screen"): L = s.F[-1]; Z = [np.zeros((s.n,) + L[q].shape[1:], L[q].dtype) for q in ("P", "V", "R", "ST")]; [z.__setitem__(slice(0, len(L[q])), L[q]) for z, q in zip(Z, ("P", "V", "R", "ST"))]; add(t - 1 / FPS, Z, L["phase"], L["bub"], ths[0], ths[m], h)      # пузырь появился или лопнул: до него — прошлая картинка
            elif ph0 == "suck": *Z, k["dz"] = s.vortex(t - 1 / FPS); add(t - 1 / FPS, Z, "suck", None, ths[0], ths[m], h, **k)
            else:
                Z = s.mid; b = bub
                if bub: b0 = np.array(s.bub0); b1 = np.array(bub); b = tuple((b0 + b1) / 2); q = b[2] / b1[2]; Z = ((Z[0] - b1[:2]) * q + b[:2], Z[1], Z[2] * q, Z[3])                                  # пузырь за полтакта вырос наполовину
                add(t - 1 / FPS, Z, s.phase, b, ths[0], ths[m], h)
        add(t, (s.P, s.V, s.R, s.ST), s.phase, bub, ths[m] if DF == 2 else ths[0], ths[-1], now, **(dict(dz=s.vx["dz"]) if ph0 == "suck" else {}))
    # --- засасывание: толпа раскручивается вокруг оси капкана и воронкой уходит в горло ---
    def spin(s):
        """Каждому шару — место в объёме (у половины — на дальней стороне), свой черёд и путь. Ближние к горлу уходят первыми, поэтому кучи нигде нет."""
        n = s.n; r = np.random.default_rng(11); x, h = s.P[:n, 0] - CX, np.maximum(1.0, THROAT - s.P[:n, 1]); w = np.maximum(RW ** 2 - (s.P[:n, 1] - CY) ** 2, 1.0); ro = np.sqrt(x * x + np.maximum(w - x * x, 0) * r.uniform(0, 1, n)) + 1e-6; a = np.arcsin(np.clip(x / ro, -1, 1)); a = np.where(r.random(n) < .5, a, math.pi - a)
        k = np.hypot(x, h); k = (k - k.min()) / np.ptp(k); d = .34 * k ** 1.15 + r.uniform(0, .05, n); T = .44 + .24 * k; s.vx = dict(t0=s.t_ph, x=x.copy(), h=h, ro=ro, a=a, d=d, T=T, R=s.R[:n].copy(), w=r.uniform(.30, 1.0, n) ** .7, k=r.uniform(.85, 1.15, n), end=float((d + T).max())); s.ST[:n] = 0
        for i in np.argsort(d + T): s.ev.append((s.t_ph + float(d[i] + T[i]), "sip", float(np.sin(a[i])) * .25, .5, int(i)))
    def vortex(s, t):
        """Где шары воронки в момент t: (место, скорость, радиус, состояние, глубина −1…1)."""
        v = s.vx; q = t - v["t0"]; n = len(v["x"])
        def at(q):
            u = np.clip((q - v["d"]) / v["T"], 0, 1); e = u ** 2.2; h = v["h"] * (1 - e); m = np.clip(u * 1.5, 0, 1); m = m * m * (3 - 2 * m); w = v["w"] * (20 + 330 * (h / 760) ** 1.5); ro = np.exp(np.log(v["ro"]) * (1 - m) + np.log(np.maximum(w, 1)) * m); f = v["a"] + 2 * math.pi * (.42 * max(0.0, q) ** 2 + .95 * e * v["k"]); c = np.cos(f)
            return np.c_[CX + ro * np.sin(f), THROAT - h + .17 * ro * c * m], v["R"] * (1 - .50 * e) * (1 + .16 * c * m), u, c * m
        P, R, u, c = at(q); return P, (P - at(q - 1 / 120)[0]) * 120, R, np.where(u >= 1, 2, 0), c.astype(np.float32)
    def swirl(s, t): n = s.n; s.P[:n], s.V[:n], s.R[:n], st, s.vx["dz"] = s.vortex(t); s.ST[:n] = np.where(s.ST[:n] == 2, 2, st)
    # --- укус: замах → хлоп → жуёт → распахнулся ---
    INT = [0, 1.72, 1.92, 1.84, 1.74, 1.64, 1.54, 1.44, 1.34, 1.26, 1.20, 1.16, 1.12, 1.10]
    def snap(s, t): s.nb += 1; s.mode = 1; s.t_ph = t; s.n0 = s.n; s.ev.append((t, "wind", 0.0, .4, s.nb))
    def jaws(s, t, go, tgt):
        q = t - s.t_ph; first = s.nb == 1; CL = .10; CH = .40 if first else .24; OP = .24 if first else .22
        if s.mode == 1:                                                      # закрывается
            go(lambda u: THC * ease_in(min(1.0, max(0.0, (u - s.t_ph) / CL)))); tgt.update(lid=.5, brow=1.0, pup=.12, lure=.30)
            if first: s.ST[0] = 1 if q > .03 else 4
            s.shut = q >= CL
        elif s.mode == 2:                                                    # жуёт
            go(lambda u: THC - (7 if first else 5) * max(0.0, math.sin((u - s.t_ph) * 2 * math.pi / .20)) * (1 - .5 * (u - s.t_ph) / CH)); s.fl["happy"] = 1; tgt.update(lid=.6, brow=-.2, puff=.55 + .35 * math.sin(q * 2 * math.pi / .20), lure=.15, sq=.6 * math.sin(q * 2 * math.pi / .20)); s.swell = .35 + .25 * math.sin(q * 31)
            for m in range(2):
                if abs(q - (.05 + .20 * m)) < .5 / TICK and q < CH - .04: s.ev.append((t, "chew", 0.0, .55, m))
            if q >= CH: s.mode = 3; s.t_ph = t; s.fl["happy"] = 0; s.ev.append((t, "open", 0.0, .6, s.nb)); s.RT[: s.n] = rad(min(TC, s.n + sum(1 for i in s.queue if i < 0)))
        elif s.mode == 3:                                                    # распахивается, моти вылетают
            go(lambda u: THC * (1 - back_out(max(0.0, (u - s.t_ph) / OP), .55))); s.release(t, q); s.swell *= .6; wd = min(1.0, .72 + .03 * math.log2(s.n + 1)); tgt.update(lid=wd, brow=-.35, pup=.55, puff=0.0, sq=-.3, lure=.4, mouth=0.0)
            if q >= OP: s.mode = 0
        else:                                                                # ждёт добычу
            go(lambda u: 0.0); q2 = q - .22
            if s.queue: s.release(t, q)
            s.swell = 0.0; fr = s.P[: s.n][s.ST[: s.n] == 0]; mv = fr[np.argmin(np.abs(fr[:, 1] - (CY - 120)))] if len(fr) else np.array([CX, CY - 240]); tgt.update(lid=.66, brow=.55, pup=.36, puff=0.0, sq=0.0, lure=1.0, gx=float(np.clip((mv[0] - CX) / 260, -1, 1)), gy=float(np.clip((mv[1] - (CY + 360)) / 420, -1, .1)))
            per = s.INT[min(s.nb, len(s.INT) - 1)]; since = t - s.bites[-1][0]; low = np.hypot(fr[:, 0] - HINGE[0], fr[:, 1] - HINGE[1]) < 430; rdy = low.mean() if len(fr) else 0
            if since > per - .22: tgt.update(lid=.46, brow=1.0, pup=.14)
            if not s.queue and since > per * .72 and (since > per * (1.22 if s.n <= 64 else 1.0) or (s.n <= 64 and rdy > .999 and since > per * .9)):
                if s.n >= TC: s.phase = "suck"; s.t_ph = t; s.ev.append((t, "suck", 0.0, 1.0, s.n)); return
                s.snap(t)
    def lens(s, x, y):
        a = math.radians(THC); return _jaw(x, y, 0.0, a, 1)[3] == 1 and _jaw(x, y, 0.0, a, -1)[3] == 1 or abs(x - CX) < 30 and CY - 70 < y < CY + 410
    def release(s, t, q):
        """Съеденные вылетают наружу — столько, сколько есть места между дугами; ровным симметричным фонтаном."""
        if not s.queue: return
        r = float(s.RT[0]) if s.n > 2 else 30.0; r = rad(min(TC, s.n + sum(1 for i in s.queue if i < 0))); K = s.K; small = K <= 40; cap = max(1, math.ceil(K / (7 if small else 10)))
        if s.nb == 1: cap = 2
        a = math.radians(max(0.0, s.th)); d = 2.05 * r; ys = np.arange(CY + 352 - r, CY - 60, -d * .87); pts = []
        for m, y in enumerate(ys):
            xs = np.arange(-7 if small else -22, 8 if small else 23) * d + (d / 2 if m % 2 == (0 if small else 1) else 0)
            for x in xs:
                if abs(x) < 400: pts.append((CX + x, y))
        pts = np.array(pts); ok = np.array([all(_jaw(x, y, r * .8, a, sd)[0] <= 0 and _jaw(x, y, 0.0, a, sd)[3] != -1 for sd in (-1, 1)) and abs(x - CX) < 40 + (CY + 410 - y) * math.tan(math.radians(max(2.0, 57 - s.th))) for x, y in pts]); pts = pts[ok]
        act = np.where((s.ST[: s.n] != 2))[0]
        if len(act) and len(pts): dd, jj = cKDTree(s.P[act]).query(pts, k=1); pts = pts[dd > (r + s.R[act][jj]) * (.96 if small else max(.42, .80 - .9 * max(0.0, t - s.t_ph - (.0 if s.mode == 3 else -.22) - .10)))]
        if s.nb == 1: pts = np.array([(CX - 31, CY + 262.0), (CX + 31, CY + 262.0)]) if s.th < 34 else pts[:0]
        elif len(pts): pts = pts[np.argsort(np.abs(pts[:, 0] - CX) * .6 - pts[:, 1] * 1.0 + s.rng.uniform(0, r, len(pts)))]
        U = np.interp(s.nb, [1, 2, 3, 5, 7, 9, 12], [880, 1370, 1330, 1230, 1080, 940, 760]); used = 0
        for x, y in pts:
            if used >= cap or not s.queue: break
            i = s.queue.pop(0)
            if i < 0: i = s.n; s.n += 1; s.col[i] = s.rng.integers(0, len(PAL)); s.born[i] = t
            k = s.kk; s.kk += 1; sg = 1 if k % 2 else -1; tx = sg * (int(k // 2) + .7) / (K / 2) * 330; T_ = 2 * U / G; pr = i < 2
            s.P[i] = x, y; s.R[i] = r * (.86 if s.nb == 1 else .72); s.RT[i] = r; s.ST[i] = 0; s.born[i] = t; s.V[i] = (tx / T_ * (1.0 if small else 1.4) + s.rng.normal(0, 14), -U * (1.06 if pr else s.rng.uniform(.80, 1.08)))
            if s.nb == 1: s.V[i] = ((-1 if x < CX else 1) * 205, -790)
            s.ev.append((s.te + used / cap / TICK, "out", (x - CX) / 960, .5, s.n)); s.outs.append((s.te + used / cap / TICK, float(x), float(y), i)); used += 1
    # --- пузырь ---
    def start_bubble(s): s.bub = [CX, CY + 330.0, 36.0]; a = s.rng.uniform(0, 6.283, TC); q = np.sqrt(s.rng.uniform(0, 1, TC)) * 32; s.P[:TC] = np.c_[CX + np.cos(a) * q, s.bub[1] + np.sin(a) * q]; s.V[:TC] = 0; s.ST[:TC] = 0; s.splits = 0
    def bubble(s, t, go, tgt, ths):
        q = t - s.t_ph; D = 1.95; k = min(1.0, q / D); Rb = 36 + 359 * (k * k * (3 - 2 * k)) ** .92; wob = 1 + .012 * math.sin(t * 17) * (1 - k); bot = CY + 362 + 6 * k; nw = [CX, bot - Rb if k < 1 else CY - 27.0, Rb * wob]; old = s.bub0 = s.bub[:]; s.bub = nw; n = s.n; sc = nw[2] / old[2]
        s.P[:n] = (s.P[:n] - old[:2]) * sc + nw[:2]; go(lambda u: THC * (1 - smooth(min(1.0, max(0.0, (Rb - 40) / 250))))); s.splits_do(t, Rb); n = s.n; s.RT[:n] = Rb * math.sqrt(.80 / n); s.R[:n] = np.minimum(s.R[:n] * sc, s.RT[:n] * 1.05); s.V[:n] = 0
        tgt.update(lid=1.0, brow=-1.0, pup=.98, mouth=1.0, puff=.5 + .5 * k, lure=0.0, gx=0, gy=-1); s.swell = 0
        if q > D + .34: s.pop(t)
        elif q > D and s.t_hush is None: s.t_hush = t; s.ev.append((t, "hush", 0, 0, 0))
    t_hush = None
    def splits_do(s, t, Rb):
        """Две волны деления внутри пузыря: 2 000 → 4 000 → 8 000, от середины к краю."""
        for m, (r0, goal) in enumerate(((118, 2 * TC), (232, 4 * TC))):
            if Rb >= r0 and s.splits == m: s.splits = m + 1; s.wave = [t, s.n, goal, None]; s.ev.append((t, "split", 0, .6 + .3 * m, goal)); d = np.hypot(*(s.P[: s.n] - s.bub[:2]).T); s.wave[3] = np.argsort(d)
        w = getattr(s, "wave", None)
        if w is None: return
        base, goal, order = w[1], w[2], w[3]; k = smooth(min(1.0, (t - w[0] + 1 / TICK) / .42)); want = base + int(round((goal - base) * k)); have = s.n
        if want > have:
            src = order[have - base: want - base]; m = want - have; a = s.rng.uniform(0, 6.283, m); r = s.R[src]; o = np.c_[np.cos(a), np.sin(a)] * r[:, None] * .7; s.P[have:want] = s.P[src] + o; s.P[src] -= o; s.R[have:want] = r * .8; s.RT[have:want] = r; s.V[have:want] = 0; s.ST[have:want] = 0; s.col[have:want] = s.rng.integers(0, len(PAL), m); s.born[have:want] = t; s.born[src] = t; s.n = want; s.halves += [(s.te + (j + .5) / m / TICK, float(s.P[q, 0]), float(s.P[q, 1]), int(q)) for j, q in enumerate(src)]
        if k >= 1: s.wave = None
    def pop(s, t):
        s.phase = "screen"; s.t_pop = t; n = s.n = TARGET; d = s.P[:n] - s.bub[:2]; q = np.hypot(*d.T)[:, None] + 1; s.V[:n] = d / q * (520 + 900 * q / q.max()); s.ev.append((t, "pop", 0, 1.0, n)); s.vY = -420.0
    def paint(s, t):
        """Волна от центра перекрашивает шары: внутри сердца — розовые, по краю — кремовые, вокруг — ночь со звёздами."""
        n = s.n; x, y = s.P[:n].T; f = in_heart(x, y); r = s.rng; c = iN + r.integers(0, 4, n); c[r.random(n) < .018] = iS; e = (f < 11) & (f > -13); c[e] = iE + r.integers(0, 2, e.sum()); h_ = f <= -13; g_ = np.clip((y - (HY - 312 * HK)) / (700 * HK) * 3 + r.normal(0, .5, n), 0, 3).astype(int); c[h_] = iH + np.array([1, 2, 0, 3])[g_[h_]]
        s.col2 = c; d = np.hypot(x - CX, y - (HY + 38)); s.tsw = t + .05 + d / 1500; s.ev.append((t, "heart", 0, .9, n))
    shut = False
    def after(s, t):
        """Пасть сомкнулась (после шага физики): кто внутри — съеден; решаем, кто за кем вылетит."""
        if not s.shut: return
        s.shut = False; s.mode = 2; s.t_ph = t; first = s.nb == 1; x, y = s.P[: s.n].T; ins = np.array([s.lens(a, b) for a, b in zip(x, y)]); eat = ins | ((s.ST[: s.n] == 1) & (y > CY - 88) & (np.abs(x - CX) < 130)); eat &= s.ST[: s.n] != 2
        s.ST[: s.n][eat] = 2; s.ST[: s.n][~eat & (s.ST[: s.n] == 1)] = 0; k = int(eat.sum()); s.bites.append((round(t, 2), s.n, k)); s.ev.append((t, "snap", 0.0, min(1.0, .55 + .05 * math.log2(k + 1)), k)); ids = np.where(eat)[0]
        new = min(k, TC - s.n); new = TC - s.n if TC - s.n <= 1.15 * k else new; rest = [int(i) for i in ids if i > 1] + [-1] * new; s.rng.shuffle(rest); pair = [int(i) for i in ids if i < 2]
        if first: s.queue = [0, -1]
        elif len(rest) > 6: m_ = len(rest) * 2 // 3; s.queue = rest[:m_] + pair + rest[m_:]
        else: s.queue = pair + rest
        s.K = max(1, len(s.queue)); s.kk = 0
    def hits(s, t, ne):
        if s.phase in ("bubble", "suck", "gulp"): return
        b = s.buf[:ne]
        if not ne: return
        b = b[np.argsort(-b[:, 3])][: 10]
        for q in b: s.ev.append((t + q[0], "hit" if q[4] == 0 else "wall", float((q[1] - CX) / 960), float(min(1.0, q[3] / 1300)), int(q[5])))


_SIM = None
def sim():
    """Симуляция с кэшем на диске: ключ — код физики."""
    global _SIM
    if _SIM is None:
        import hashlib, inspect, pickle
        key = hashlib.md5((inspect.getsource(Sim) + inspect.getsource(step.py_func) + inspect.getsource(_jaw.py_func) + inspect.getsource(heart_field) + repr((TC, TARGET, RR, G, SUB, T_SNAP1, RS, W, H, CX, CY, HY, HK, DF, THROAT))).encode()).hexdigest()[:10]; p = OUT / "ev" / f"trap_{key}.pkl"; p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists(): _SIM = Sim.__new__(Sim); _SIM.__dict__.update(pickle.loads(p.read_bytes()))          # храним поля, а не класс: кэш читается из любого скрипта
        else: [q.unlink() for q in p.parent.glob("trap_*.pkl")]; _SIM = Sim(); p.write_bytes(pickle.dumps(_SIM.__dict__, 4))
    return _SIM


# ---------------- рисунок шаров ----------------
LV = [72, 51, 36, 25.5, 18, 12.7, 9, 6.4, 4.5]; FACES = ("", "calm", "joy", "scared")


@lru_cache(None)
def atlas():
    """Плоские глянцевые моти: свой цвет, тень-полумесяц, блик; у крупных — мордочка. Уровни размера, чтобы мелкие не рябили."""
    out = []; r = 72; K = 4; n = 2 * r + 16; tx = []
    for ci, col in enumerate(COLS * 2):
        for fc in FACES if ci < len(PAL) else ("",):                  # второй круг цветов — для мелких шаров: светлее кант
            im = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n * K / 2; R = r * K; mx = lambda q, w, k: tuple(int(a + (b - a) * k) for a, b in zip(q, w)); el = lambda x, y, a, b, f: d.ellipse((c + (x - a) * R, c + (y - b) * R, c + (x + a) * R, c + (y + b) * R), fill=f)
            dk = tuple(int(v * k) for v, k in zip(col, (.70, .60, .72))); lt = mx(col, (255, 255, 255), .22); sm_ = ci >= len(COLS); dk = mx(dk, col, .45) if sm_ else dk; el(0, 0, 1.035, 1.035, dk if sm_ else mx(dk, (30, 14, 50), .45)); el(0, 0, .985, .985, dk); el(-.035, -.05, .925, .92, col); el(-.13, -.17, .72, .69, mx(col, lt, .55))
            hl = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(hl); g.ellipse((c - .30 * R, c - .135 * R, c + .30 * R, c + .135 * R), fill=(255, 255, 255, 215)); hl = hl.rotate(38, resample=Image.BICUBIC, translate=(-.43 * R, -.50 * R)); im.alpha_composite(hl); d = ImageDraw.Draw(im); el(-.68, -.10, .06, .06, mx(lt, (255, 255, 255), .7))
            if fc:
                ink = (58, 22, 62); ey, ex = .10, .33
                for s in (-1, 1):
                    if fc == "joy": d.arc((c + (s * ex - .15) * R, c + (ey - .10) * R, c + (s * ex + .15) * R, c + (ey + .20) * R), 190, 350, fill=ink, width=int(.075 * R))
                    elif fc == "scared": el(s * ex, ey - .03, .17, .19, (255, 255, 255)); el(s * ex, ey - .01, .075, .09, ink)
                    else: el(s * ex, ey, .092, .125, ink); el(s * ex - .03, ey - .045, .034, .04, (255, 255, 255))
                    el(s * .56, ey + .22, .125, .075, mx(col, (255, 70, 120), .42))
                if fc == "scared": el(0, ey + .30, .085, .11, ink)
                elif fc == "joy": d.pieslice((c - .17 * R, c + (ey + .04) * R, c + .17 * R, c + (ey + .42) * R), 0, 180, fill=ink)
                else: d.arc((c - .12 * R, c + (ey + .02) * R, c + .12 * R, c + (ey + .26) * R), 20, 160, fill=ink, width=int(.06 * R))
            a = np.asarray(im, np.float32).copy(); a[..., :3] *= a[..., 3:] / 255; tx.append(a)
    for L in LV: m = int(math.ceil(2 * L + 8)); f = L / (r * K); out.append(np.stack([cv2.warpAffine(cv2.GaussianBlur(a, (0, 0), max(.01, .36 / f)) if f < .9 else a, np.array([[f, 0, m / 2 - n * K / 2 * f], [0, f, m / 2 - n * K / 2 * f]]), (m, m), flags=cv2.INTER_LINEAR) for a in tx]).astype(np.float32))
    return out


def tex_id(col, face, small=False): n1 = len(PAL) * len(FACES); return np.where(small, n1 + len(COLS) - len(PAL) + col, np.where(col < len(PAL), col * len(FACES) + face, n1 + col - len(PAL)))


@nb.njit(cache=True, fastmath=True)
def splat(dst, tex, rl, id_, x, y, r, al, st, ca, sa):
    """Шары одного уровня: билинейно, с дробными координатами; st — вытянутость вдоль скорости (cos, sin)."""
    H_, W_, _ = dst.shape; m = tex.shape[1]; c0 = m / 2 - .5
    for k in range(len(x)):
        q = r[k] / rl; e = (m / 2) * q * (1 + st[k]) + 1; f1 = 1 / (q * (1 + st[k])); f2 = (1 + .8 * st[k]) / q; c, s = ca[k], sa[k]; A = al[k]; t = id_[k]
        for j in range(max(0, int(y[k] - e)), min(H_, int(y[k] + e) + 2)):
            for i in range(max(0, int(x[k] - e)), min(W_, int(x[k] + e) + 2)):
                dx, dy = i + .5 - x[k], j + .5 - y[k]; p = (dx * c + dy * s) * f1; w = (-dx * s + dy * c) * f2; u = p * c - w * s + c0; v = p * s + w * c + c0
                if u < 0 or v < 0 or u >= m - 1 or v >= m - 1: continue
                a = int(u); b = int(v); fu = u - a; fv = v - b; w0 = (1 - fu) * (1 - fv); w1 = fu * (1 - fv); w2 = (1 - fu) * fv; w3 = fu * fv
                h = (tex[t, b, a, 3] * w0 + tex[t, b, a + 1, 3] * w1 + tex[t, b + 1, a, 3] * w2 + tex[t, b + 1, a + 1, 3] * w3) * A
                if h < .5: continue
                z = 1 - h / 255
                for g in range(3): dst[j, i, g] = dst[j, i, g] * z + (tex[t, b, a, g] * w0 + tex[t, b, a + 1, g] * w1 + tex[t, b + 1, a, g] * w2 + tex[t, b + 1, a + 1, g] * w3) * A


def balls(dst, P, r, id_, view, al=None, st=None, V=None):
    z, vx, vy = view; x, y, r = (P[:, 0] - vx) * z, (P[:, 1] - vy) * z, r * z; n = len(x)
    if not n: return
    al = np.ones(n) if al is None else al; sp = np.zeros(n) if st is None else st; an = np.zeros(n) if V is None else np.arctan2(V[:, 1], V[:, 0]); lv = np.clip(np.searchsorted(-np.array(LV), -r * .98, side="right") - 1, 0, len(LV) - 1)
    for L in np.unique(lv)[::-1]: k = np.where(lv == L)[0]; splat(dst, atlas()[L], float(LV[L]), id_[k].astype(np.int64), x[k].astype(float), y[k].astype(float), r[k].astype(float), al[k].astype(float), sp[k].astype(float), np.cos(an[k]), np.sin(an[k]))


@lru_cache(64)
def _jm(r, s, face, acc): sp, ax, ay = jelly_mochi(r, s, face, 0, acc); return TA._rgba(sp), ax, ay


def mochi_at(dst, x, y, r, s, face, acc, view, al=1.0, ang=0.0):
    """Моти пары (центр x, y) — плавный дробный размер и место."""
    z = view[0]; X, Y, q = (x - view[1]) * z, (y - view[2]) * z, r * z; rb = max(6, math.ceil(q / 4) * 4); a, ax, ay = _jm(rb, round(s * 25) / 25, face, acc); k = q / rb; c, sn = math.cos(ang) * k, math.sin(ang) * k; ay -= rb * .8; e = int(max(a.shape[:2]) * k) + 4; x0, y0 = int(X) - e, int(Y) - e
    M = np.array([[c, -sn, X - x0 - (c * ax - sn * ay)], [sn, c, Y - y0 - (sn * ax + c * ay)]]); TA.over(dst, cv2.warpAffine(a, M, (2 * e, 2 * e), flags=cv2.INTER_AREA if k < .7 else cv2.INTER_LINEAR), x0, y0, al)


# ---------------- эффекты ----------------
@lru_cache(None)
def membrane(n=640):
    yy, xx = np.mgrid[0:n, 0:n]; u, v = (xx + .5) / n * 2 - 1, (yy + .5) / n * 2 - 1; d = np.hypot(u, v); a = np.clip((1 - d) * n / 5, 0, 1); rim = np.clip((d - .72) / .28, 0, 1) ** 2.2; al = (.10 + .62 * rim) * a; col = np.array([255, 128, 178.]) * (1 - rim[..., None] * .0) + rim[..., None] * np.array([0, 34, 30.])
    for cx_, cy_, rx, ry, ang, k in ((-.44, -.56, .26, .10, -40, .80), (-.70, -.26, .06, .045, -60, .75), (.50, .60, .22, .05, -42, .35)):
        t = math.radians(ang); p, w = (u - cx_) * math.cos(t) + (v - cy_) * math.sin(t), -(u - cx_) * math.sin(t) + (v - cy_) * math.cos(t); h = np.clip((1 - np.hypot(p / rx, w / ry)) * 9, 0, 1) * k; col = col * (1 - h[..., None]) + 255 * h[..., None]; al = al * (1 - h) + h
    return np.dstack([col * al[..., None], al * 255]).astype(np.float32)


def draw_bubble(dst, x, y, r, t, view):
    z = view[0]; k = 1 + .010 * math.sin(t * 13); w, h = int(2 * r * z * k), int(2 * r * z / k)
    if w < 8: return
    TA.over(dst, cv2.resize(membrane(), (w, h), interpolation=cv2.INTER_AREA if w < 640 else cv2.INTER_LINEAR), (x - view[1]) * z - w / 2, (y - view[2]) * z - h / 2)


def fx(dst, s, t, view):
    """Искры щелчка, ударная волна, вихрь втягивания, клочья пузыря, листья ободка."""
    z, vx, vy = view; X = lambda x: (x - vx) * z; Y = lambda y: (y - vy) * z; L = np.zeros((H, W, 4), np.uint8); used = False
    def seg(p, q, col, w, a): cv2.line(L, (int(X(p[0]) * 8), int(Y(p[1]) * 8)), (int(X(q[0]) * 8), int(Y(q[1]) * 8)), (*col, int(255 * a)), max(1, int(w * z)), cv2.LINE_AA, 3)
    for tb, n0, k in s.bites:
        a = (t - tb) / .30
        if 0 <= a < 1:
            used = True; rg = np.random.default_rng(int(tb * 100)); e = 1 - (1 - a) ** 2.5
            for j in range(18):
                y = rg.uniform(CY - 40, CY + 340); sd = -1 if j % 2 else 1; an = rg.uniform(-.7, .7); d0, d1 = 58 + 190 * e * rg.uniform(.6, 1.1), 58 + 190 * max(0, e - .22) * rg.uniform(.6, 1.0); u = np.array([sd * math.cos(an), math.sin(an) - .25]); p = np.array([CX, y]); seg(p + u * d0, p + u * d1, ((255, 214, 110), (255, 246, 214), (255, 120, 160))[j % 3], 3.4 * (1 - a) + .8, (1 - a) ** .7)
            cv2.ellipse(L, (int(X(CX) * 8), int(Y(CY + 160) * 8)), (int((90 + 300 * e) * z * 8), int((240 + 210 * e) * z * 8)), 0, 0, 360, (255, 236, 244, int(110 * (1 - a) ** 1.6)), max(1, int(5 * (1 - a) * z) + 1), cv2.LINE_AA, 3)
    for e_ in s.ev_suck:                                                       # воздух закручивается в ту же воронку, что и шары
        a = (t - e_) / (s.vx["end"] - .06); R0_ = np.random.default_rng(5).uniform(0, 6.283, 20)
        if 0 <= a < 1:
            used = True
            for j in range(20):
                k = (j * .618 + a * 1.5) % 1.0; h_ = 770 * (1 - k) ** 1.3; w_ = 30 + 365 * (h_ / 760) ** 1.5; ph = R0_[j] + 2 * math.pi * (.42 * a ** 2 + 1.3 * k); q = [ph + 1.15 * i / 9 for i in range(10)]; al = .55 * math.sin(math.pi * k) * min(1, a * 7, (1 - a) * 6)
                for i in range(9): u, v = q[i], q[i + 1]; seg((CX + w_ * math.sin(u), THROAT - h_ + .17 * w_ * math.cos(u)), (CX + w_ * math.sin(v), THROAT - h_ + .17 * w_ * math.cos(v)), (255, 226, 240), 1.2 + 1.6 * (i / 9), al * (.35 + .65 * i / 9) * (.55 + .45 * math.cos(u)))
    if s.t_pop is not None and 0 <= t - s.t_pop < .9:
        a = t - s.t_pop; used = True; rg = np.random.default_rng(3); bx, by, br = s.bub
        for j in range(34):                                                    # клочья розовой плёнки
            an = rg.uniform(0, 6.283); v = rg.uniform(380, 1150); c = np.array([bx + math.cos(an) * (br + v * a), by + math.sin(an) * (br + v * a) + 700 * a * a]); w = rg.uniform(14, 40) * (1 - a / .9) ** .6; ro = an + rg.uniform(-9, 9) * a; pts = [c + np.array([math.cos(ro + q) * w * k, math.sin(ro + q) * w * k * .55]) for q, k in ((0, 1.2), (1.1, .7), (2.3, 1.0), (3.4, .6), (4.4, 1.1), (5.4, .5))]; cv2.fillPoly(L, [np.int32([[X(p[0]) * 8, Y(p[1]) * 8] for p in pts])], (255, 140, 186, int(235 * (1 - a / .9))), cv2.LINE_AA, 3)
        for j in range(70):                                                    # лоза рассыпалась: листья и лепестки
            an = j * 6.283 / 70 + rg.uniform(-.05, .05); v = rg.uniform(200, 760); c = np.array([CX + math.cos(an) * (434 + v * a), CY + math.sin(an) * (434 + v * a) + 520 * a * a]); w = rg.uniform(7, 13); ro = an + rg.uniform(-7, 7) * a; pts = [c + np.array([math.cos(ro) * w * math.cos(q) - math.sin(ro) * w * .5 * math.sin(q), math.sin(ro) * w * math.cos(q) + math.cos(ro) * w * .5 * math.sin(q)]) for q in np.linspace(0, 6.283, 9)[:-1]]; cv2.fillPoly(L, [np.int32([[X(p[0]) * 8, Y(p[1]) * 8] for p in pts])], (*((38, 128, 78) if j % 3 else (255, 176, 204)), int(255 * (1 - a / .9))), cv2.LINE_AA, 3)
    if used: a = L[..., 3:].astype(np.float32) / 255; dst *= 1 - a; dst += L[..., :3] * a


# ---------------- кадр ----------------
class Scene:
    def __init__(s):
        s.S = sim(); q = s.S; q.ev_suck = [e[0] for e in q.ev if e[1] == "suck"]; s.bg, s.dust, s.shine = make_bg(look=1); s.ring = ring_layer("sakura"); s.glass = LiquidGlass(CX, CY, R0, W, H); s.flies = Fireflies(np.random.default_rng(3)); s.tx, s.hud = name_layer("#01", NAMES[1])
        s.trans = None if PORTRAIT else Transition(["KATANA"], 2, make_bg(shogun=False, look=1)[0], pair=True); s.TD = Transition.R(2.06 + Transition.DL) + 0.5; s.t_tr = q.t_done + HOLD; s.end = s.t_tr + (autocam.LOOP if PORTRAIT else DROP - XF + s.TD); s.nf = int(math.ceil(s.end * FPS - 1e-6)); s.end = s.nf / FPS if PORTRAIT else s.end; s.fin = CoupleFinale(r=13, zmax=.9, outline=True); s.fin.dim = 70; s.fin.meet_at = (CX, float(HY))
        F = q.F[-1]; A0, B0 = F["P"][0].astype(float), F["P"][1].astype(float); s.fin.meet = (A0, B0, np.array(s.fin.meet_at), 0 if A0[0] <= B0[0] else 1); rg = np.random.default_rng(5); n = F["n"]; y0 = F["P"][:, 1]
        s.dl = 0.45 * np.abs(F["P"][:, 0] - CX) / (W / 2) + 0.12 * (1 - y0 / H) + rg.uniform(0, 0.05, n); s.gg = rg.uniform(0.92, 1.08, n) * FALL; atlas()

    def ids(s, F, t):
        q = s.S; n = F["n"]; r = F["R"]; col = q.col[:n].copy(); b = np.zeros(n)
        if q.t_pop is not None and hasattr(q, "tsw"): on = t >= q.tsw[:n]; col = np.where(on, q.col2[:n], col); a = t - q.tsw[:n]; b = np.where((a > 0) & (a < .22), .30 * np.sin(np.pi * np.clip(a / .22, 0, 1)), 0)
        z = F["z"]; big = r * z >= 12.4; age = t - q.born[:n]; danger = F["phase"] == "suck" or F["S"]["thL"] > 1 and F["S"]["thL"] >= F["S"]["thp"] or F["S"]["lid"] < .55; low = F["P"][:, 1] > CY + 20
        return tex_id(col, np.where(big, np.where((age > 0) & (age < .55), 2, np.where(danger & (low | (F["phase"] == "suck")), 3, 1)), 0), r * z < 6.6), r * (1 + b)

    def shine_at(s, z, c):
        if z > 1.001: return TA._rgba(zoom(s.glass.shine, z, c))
        if not hasattr(s, "sh1"): s.sh1 = TA._rgba(s.glass.shine)
        return s.sh1

    def view(s, t):
        hv = HV0 + t / HS; u = t - s.t_tr; z, c = SHOT.view(hv) if t < T0 else SHOT.loop(u) if PORTRAIT and u > autocam.LOOP_IN else (1.0, C); x0, y0, w = autocam.rect(max(1.0, z), c); return z, c, (W / w, x0, y0)

    def pair(s, F, t):
        """Пара сейчас: (x, y, r, лицо, аксессуар, сжатие) — или одинокий моти в хуке."""
        q = s.S; ST = F["ST"]; o = []
        if F["n"] == 1:
            if ST[0] == 2: return o
            x, y, sq, fc = q.lone(t); return [(x, y - 26 if ST[0] == 4 else F["P"][0, 1], 40.0, "shock" if t > T_SNAP1 - .06 else fc, "", sq)]
        P, V, R = F["P"], F["V"], F["R"]; near = math.hypot(*(P[0] - P[1])) < 150
        for j in range(2):
            if ST[j] == 2: continue
            d = P[1 - j, 0] - P[j, 0]; sp = abs(V[j, 1]); fc = "shock" if F["S"]["thL"] > 2 and F["S"]["thL"] > F["S"]["thp"] else ("love_r" if d > 0 else "love_l") if near or t < 2.5 else ("look_r" if d > 0 else "look_l") if (t * .7 + j * .5) % 3 > 2.2 else "happy"
            o.append((float(P[j, 0]), float(P[j, 1]), 15.0 * float(R[j]) / RS if F["phase"] == "suck" else max(15.0, float(R[j]) * (1.0 if R[j] > 20 else 1.12)), fc, "tie" if j == 0 else "bow", -min(.16, sp / 9000)))
        return o

    BEAT = ((.56, 1.0), (.73, .6), (.96, 1.0), (1.13, .6), (1.46, 1.2))             # сердце бьётся вместе со звуком: (секунды после цели, сила)
    def alive(s, P, t):
        """После цели большое сердце из шаров бьётся, по толпе идёт лёгкая волна: картинка ни на миг не застывает."""
        q = t - s.S.t_done; A = 1.5 * smooth(q / .6); x, y = P[:, 0], P[:, 1]; b = sum(k * math.sin(math.pi * min(1.0, max(0.0, (q - d) / .20))) for d, k in s.BEAT); f = 2 * math.pi * .55 * q
        k = 1 + .030 * b * np.exp(-((x - CX) ** 2 + (y - HY) ** 2) / 430.0 ** 2); return np.c_[CX + (x - CX) * k + A * np.sin(f + .011 * x + .017 * y), HY + (y - HY) * k + A * np.cos(f * 1.13 + .015 * x - .012 * y)]

    def back(s, t):
        """Задник в момент t: небо, мерцание, пыль, светлячки."""
        im = s.bg.copy(); im.alpha_composite(Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), s.shine, .55 + .45 * math.sin(t * 1.3) ** 2)); im.alpha_composite(dust_at(s.dust, t)); s.flies.draw(im, t); return im

    def comeback(s, t):
        """Shorts: одинокий моти перед первым кадром. Падает сверху, отскакивает от капкана — и в последний миг ролика висит ровно там, где ролик начинается."""
        t -= s.end; y0, yb = CY + 100, CY + 353.0; g = 2 * (yb - y0) / .32 ** 2; k = t / .32
        if t > -.32: return [(CX - 26, y0 + (yb - y0) * k * k - 26, 40.0, "happy", "", .30 * math.exp(-12 * (t + .32)) - .16 * min(1, -k * 1.6))]
        b = -.32 - t; h = 1300 - .5 * g * max(0.0, math.sqrt(2600 / g) - b) ** 2; return [(CX - 26, yb - h - 26, 40.0, "happy", "", -.16)] if b < math.sqrt(2600 / g) else []

    def jaw(s, t):
        """Пасть жуёт плавной волной: закрылась — два коротких «ням» без остановки — и распахивается с того же места. В расчёте между «нямами» пасть стояла 0.1 с,
        а перед раскрытием отскакивала назад — на каждом укусе картинка будто подвисала. На шары это не влияет: внутри пасти их не видно."""
        if not hasattr(s, "chew"):
            e = s.S.ev; op = [q[0] for q in e if q[1] == "open"]; sn = [q[0] for q in e if q[1] == "snap"]; bub = min(q[0] for q in e if q[1] == "bubble"); s.chew = [(a, min(b for b in op if b > a), 3 if j == 0 else 2, 7.0 if j == 0 else 5.0) for j, a in enumerate(sn[:-1])] + [(sn[-1] + .10, bub, 4, 3.4)]
        for a, b, n, k in s.chew:
            if a <= t <= b: v = (t - a) / (b - a); return THC - k * math.sin(math.pi * n * v) ** 2 * (1 - .45 * v)
        return None

    def frame(s, fi):
        q = s.S; t = fi / FPS; u = t - s.t_tr; u2 = u - (DROP - XF); lp = PORTRAIT and u > 0
        if u2 >= .35 and not PORTRAIT: im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); s.trans.draw(im, u2); return np.asarray(im.convert("RGB"))
        F = dict(q.F[min(fi, q.nf - 1)]); S = dict(F["S"]); z, c, view = s.view(t); F["z"] = z
        if SUBPX and s.jaw(t) is not None: S["thL"] = S["thR"] = s.jaw(t); S["thp"] = s.jaw(t - 1 / FPS) or S["thp"]
        dth = S["thL"] - S["thp"]; S["blur"] = [(a, a) for a in np.linspace(S["thp"], S["thL"], 5 + int(min(18, abs(dth) / 2)))[1:-1]] if abs(dth) > 4 else ()
        im = s.back(t)
        if lp and u > autocam.LOOP_IN: im = Image.blend(im, s.back(t - s.end), smooth((u - autocam.LOOP_IN) / (autocam.LOOP - autocam.LOOP_IN)))
        gk = 1.0 if q.t_pop is None or t < q.t_pop else max(0.0, 1 - (t - q.t_pop) / .12); rg = np.random.default_rng(fi); hit = [t - b[0] for b in q.bites if 0 <= t - b[0] < .14]; jit = 3.2 * (1 - hit[0] / .14) if hit else 0.0
        if lp: gk = smooth((u - .40) / .45); S = dict(q.F[0]["S"], y=1000 * (1 - back_out((u - .50) / .80, .9)), blur=())                # Shorts: круг и капкан возвращаются на место
        if F["phase"] == "bubble": jit = max(jit, 3.0 * smooth((F["bub"][2] - 330) / 60))
        if gk > 0: s.glass.refract(im); rl = s.ring if gk >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), s.ring, gk); im.alpha_composite(rl, ring_shake(jit, t) if SUBPX else (max(0, int(rg.uniform(0, jit + .99))), max(0, int(rg.uniform(0, jit + .99)))) if jit > .3 else (0, 0))
        im = zoom(im, z, c); a = np.asarray(im.convert("RGB"), np.float32).copy(); P, V, R, ST = F["P"], F["V"], F["R"], F["ST"]; scr = F["phase"] == "screen"
        if SUBPX and t >= q.t_done: P = s.alive(P.astype(float), t)
        if u >= 0: tt = np.maximum(0.0, u - s.dl); P = P.copy(); P[:, 1] += .5 * s.gg * tt * tt
        if not scr or S["y"] < GONE - 20: TA.draw_back(a, S, view)
        id_, rr = s.ids(F, t); al = np.where(ST == 2, 0.0, 1.0); al[:2] = 0; k = np.where(al > 0)[0]; dz = F.get("dz"); sp = np.hypot(V[:, 0], V[:, 1])
        if t >= q.t_done: sp = sp * 0
        if dz is not None: k = k[np.argsort(dz[k], kind="stable")]; al = al * (.80 + .20 * dz)                 # воронка: дальние — сзади и темнее
        if len(k):
            if len(k) < 900 and not scr:                                       # быстрые тянут за собой короткий след
                f = k[sp[k] > 620]
                for m in (3, 2, 1): balls(a, P[f] - V[f] * (m * .011), rr[f] * (1 - .10 * m), id_[f] - (id_[f] % 4) * (id_[f] < 24), view, np.full(len(f), .30 / m ** .6))
            st = np.clip((sp - 260) / 5200, 0, .16) if len(k) < 2600 and not scr else np.zeros(len(P)); balls(a, P[k], rr[k], id_[k], view, None if dz is None else al[k], st[k], V[k])
        pr = s.pair(F, t) if t < q.t_done else s.comeback(t) if lp else []; under = F["n"] == 1 or lp or F["S"]["thL"] > F["S"]["thp"] and F["S"]["thL"] > 2
        def pairs():
            for x, y, r, fc, ac, sq in pr: mochi_at(a, x, y, r, sq, fc, ac, view)
        if under: pairs()
        if gk > 0: TA.over(a, s.shine_at(z, c), 0, 0, gk)
        if F["phase"] == "bubble": draw_bubble(a, *F["bub"], t, view)
        fx(a, q, t, view)
        if not scr or S["y"] < GONE - 20: TA.draw_front(a, S, view)
        if not under and t < T0 and pr: pairs()
        if scr and hasattr(q, "tsw"):                                          # капкан влюбился: выглядывает снизу с сердечками в глазах
            hq = t - q.tsw.min() - .45
            if hq > 0: yy = (430 if PORTRAIT else 250) * (1 - back_out(hq / .5, 1.5)) + (.5 * (3600 if PORTRAIT else 2300) * max(0.0, u - .1) ** 2 if u > 0 else 0); TA.peek(a, {**TA.REST, "love": 1, "brow": -.9, "sq": .25 * math.sin(t * 6)}, (1.0, 0, 0), (CX, (H - 160 if PORTRAIT else CY + 446) + yy), 1.75 if PORTRAIT else 1.12)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA"); zf, zc = 1.0, C
        if t >= T0:
            if t >= q.t_done: s.fin.tk = fi * 30 / FPS; zf, zc = s.fin.draw(im, F["P"][0].astype(float), F["P"][1].astype(float), u); zc = C if zc is None else zc
            elif pr:
                small = pr[0][2] < 24; d = ImageDraw.Draw(im, "RGBA")
                if len(pr) == 2 and small: s.fin._thread(im, pr[0][:2], pr[1][:2])
                for j, (x, y, r, fc, ac, sq) in enumerate(pr):
                    if not under: draw_couple_member(im, x, y, r if SUBPX else int(round(r)), fc, ac, s=sq, outline=small)
                    draw_heart(d, x, y - r * 1.55 - 12 + 4 * math.sin(t * 6.3 + 3 * j), 12, 240)
        fl = max([.13 * (1 - (t - b[0]) / .10) for b in q.bites if 0 <= t - b[0] < .10] + [.80 * (1 - (t - q.t_pop) / .13) ** 1.5 if q.t_pop is not None and 0 <= t - q.t_pop < .13 else 0, 0])
        if fl > 0 and SUBPX: im = subpx.flash(im, CX, CY if q.t_pop is not None and t >= q.t_pop else CY + 130, 430 if q.t_pop is not None and t >= q.t_pop else 240, fl * (.8 if q.t_pop is not None and t >= q.t_pop else 1.7))      # свет — от места удара: весь экран не мигает
        elif fl > 0: v_ = np.asarray(im.convert("RGB"), np.float32); im = Image.fromarray(np.clip(v_ + (255 - v_) * np.array([1.0, .86, .93], np.float32) * fl, 0, 255).astype(np.uint8)).convert("RGBA")
        if hasattr(q, "tsw") and 0 < t - q.tsw.min() - .35 < 3.4 and u < 0:          # искорки по контуру сердца
            d = ImageDraw.Draw(im, "RGBA"); rg = np.random.default_rng(12)
            for j in range(30):
                a_, t_ = rg.uniform(0, 6.283), q.tsw.min() + .35 + rg.uniform(0, 3.0); e = (t - t_) / .5
                if 0 < e < 1: x = CX + 25.6 * HK * 16 * math.sin(a_) ** 3; y = HY - 25.4 * HK * (13 * math.cos(a_) - 5 * math.cos(2 * a_) - 2 * math.cos(3 * a_) - math.cos(4 * a_)); r = 24 * math.sin(math.pi * e); d.polygon([(x, y - r), (x + r * .16, y - r * .16), (x + r, y), (x + r * .16, y + r * .16), (x, y + r), (x - r * .16, y + r * .16), (x - r, y), (x - r * .16, y - r * .16)], fill=(255, 255, 255, 240))
        if zf > 1.001: im = zoom(im, zf, zc)
        k = autocam.hud_in(t, T0)
        if k > 0:
            hud = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hud.alpha_composite(s.tx); draw_big_counter(hud, F["n"], s.hud, a=k); draw_total(hud, total_count(1, F["n"], TARGET), s.hud, a=k); k *= 1 - smooth(u / .8) if u > 0 else 1
            if k < 1: hud.putalpha(hud.getchannel("A").point(lambda v: int(v * k)))
            put_hud(im, hud)
        if u2 >= 0 and not PORTRAIT: s.trans.draw(im, u2)
        return np.asarray(im.convert("RGB"))


# ---------------- для проверки камеры (camcheck.py) ----------------
def hook_poses(hv):
    t = (hv - HV0) * HS; q = sim(); fi = int(round(t * FPS)); F = q.F[fi]; o = []
    if F["n"] == 1: return [] if F["ST"][0] == 2 else [(q.lone(t)[0], q.lone(t)[1] + 6, 40.0, 0)]
    return [(float(F["P"][j, 0]), float(F["P"][j, 1] + F["R"][j] * .8), float(F["R"][j]), j) for j in range(2) if F["ST"][j] != 2]


_SC = None
def _job(fi): return _SC.frame(fi).tobytes()


def render(out, a=0, b=None, procs=4):
    global _SC; import multiprocessing as mp; _SC = Scene(); g = autocam.Guard("1", SHOT, near=NEAR); b = min(b or _SC.nf, _SC.nf)
    for fi in range(int(T0 * FPS) + 30): t = fi / FPS; z, c, _ = _SC.view(t); g.frame(HV0 + t / HS, z, c, hook_poses(HV0 + t / HS) if t < T0 else [], autocam.hud_in(t, T0), t >= T0)
    print("камера", g.done(), "| кадров", b - a, flush=True)
    if PORTRAIT:
        ff = Chunks(out + ".v.mp4", W, H, FPS, procs=procs)
        for fi in range(a, b): ff.tick(fi) and ff.write(_SC.frame(fi).tobytes())
        ff.close(); print(out + ".v.mp4", round((b - a) / FPS, 2), "с"); return
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", out + ".v.mp4"], stdin=subprocess.PIPE)
    with mp.get_context("fork").Pool(procs) as pool:
        for x in pool.imap(_job, range(a, b), chunksize=2): ff.stdin.write(x)
    ff.stdin.close(); ff.wait(); print(out + ".v.mp4", round((b - a) / FPS, 2), "с")


if __name__ == "__main__":
    cv2.setNumThreads(1); import time; m = sys.argv[1]; a = time.time()
    if m == "probe":
        s = sim(); print("физика", round(time.time() - a, 1), "с; кадров", s.nf); [print("укус", b) for b in s.bites]; print("пузырь лопнул", s.t_pop, "готово", s.t_done, "событий", len(s.ev))
    elif m == "stills":
        ts = [float(v) for v in sys.argv[2].split(",")]; o = sys.argv[3] if len(sys.argv) > 3 else "/tmp/claude-0/s/436718148641/scratchpad/style/sheet_trap.jpg"; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 3; _SC = Scene(); import multiprocessing as mp
        with mp.get_context("fork").Pool(4) as p: im = [Image.frombytes("RGB", (W, H), x) for x in p.map(_job, [int(round(t * FPS)) for t in ts], chunksize=1)]
        w = 1200 // cols; h = w * H // W; sh = Image.new("RGB", (w * cols, h * -(-len(im) // cols))); [sh.paste(x.resize((w, h), Image.LANCZOS), ((i % cols) * w, (i // cols) * h)) for i, x in enumerate(im)]; sh.save(o, quality=78); print(o, sh.size, "конец", round(_SC.end, 2), round(time.time() - a, 1), "с")
    elif m == "render": render(sys.argv[2] if len(sys.argv) > 2 else str(OUT / "v3" / "m01_trap.mp4"), *(int(float(v) * FPS) for v in sys.argv[3:5]))
