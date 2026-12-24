"""Ролик s2d04, механика №4 «Лопасти» — чистая, без героя и сюжета. Откуда: «Лазерный меч» 50qIQSMSgnk, 4-я механика, 1:27–1:55.
С кадров примера снято (точки его кадра 720p, круг внутри 264, шар 8): два винта по три лопасти на одной оси крутятся навстречу, ±18°/с; лопасть кончается на 240 от оси, кончик
впереди корня на 20°, поэтому пара лопастей смыкается от кончиков к оси, как ножницы, за ≈1,1 с, новое смыкание — каждые 3,33 с. Тяжести нет: шар всегда летит 453 точки в секунду,
отскок без потерь. Зажатый шар ≈0,1 с плющится и исчезает, рядом с лопастями вырастают три новых; у каждого смыкания свой цвет. Конец: шаров столько, что лопасти встали (571).
Своё: форма и цвета лопастей, надпись, звук, число, длина.   python3 s4_blades.py search | sim | sheet [сек…] | look | ref <видео примера> | check | render"""
import math, sys, time
import numpy as np
from numba import njit
import s3_base as B
from s3_base import FPS, H, HERE, W
from s4_kit import Film, counter, ease, sheet, smooth_motion

SPEC = dict(tag="s4_04", ref="scratchpad/refv/50qIQSMSgnk")
OUT = HERE / "out" / "s2d04"; SIM = OUT / "s04.npz"; RI = 490.0; K = RI / 264; C = (1235.0, 540.0); TIP = 240 * K; HUB = 22 * K; RB = 14.0; NMAX = 2600; NB = 3; SEC = 2 * math.pi / NB
GM = 4.5; PRESS = .55; JAM = .009; CROWD = 1.95; TF = 1.20; OM = math.radians(18.0) * TF; V0 = 453 * K * TF; SUB = 10; WT = 5.0      # TF — во сколько раз быстрее примера; WT — половина толщины кончика
_r = np.array([0, 40, 60, 80, 100, 120, 140, 160, 180, 200, 220, 235, 250]) * K; _s = np.radians([-12.6, -12.4, -11.8, -11.0, -9.6, -7.5, -5.0, -2.5, 0, 2.4, 4.9, 6.6, 8.2])
_q = np.arange(0, 560.0); S = np.polyval(np.polyfit(_r, _s, 6), _q); S[_q > _r[-1]] = S[int(_r[-1])]; DS = np.gradient(S); _t = _q * DS; CA = 1 / np.sqrt(1 + _t ** 2); SA = _t * CA      # изгиб лопасти: угол на радиусе r, наклон кромки
_u = np.clip((_q - HUB) / (TIP - WT - HUB), 0, 1); WL = 9.0 - 4.0 * _u; WB = 9.0 + 15.0 * np.sin(np.pi * _u ** .8) ** 1.2 - 4.0 * _u                                               # режущая кромка впереди тонкая, спинка сзади — серпом
STIP, SROOT = float(S[int(TIP)]), float(S[int(HUB + RB)])


@njit(cache=True)
def wrap(a):
    """Угол до ближайшей из трёх лопастей."""
    a = a % SEC; return a - SEC if a > SEC / 2 else a


@njit(cache=True)
def step(P, V, R, on, hd, hot, cn, ov, n, h, fa, fb, w, its, hits, nh, t, thr, load, calm):
    """Подшаг: полёт без тяжести, шары не проходят друг сквозь друга, лопасти (углы fa, fb; скорость w рад/с), ступица, круг. Скорость у свободного шара всегда V0, в тесноте он успокаивается."""
    c0, c1 = C[0], C[1]; rm = 0.0
    for i in range(n):
        if on[i]:
            rm = max(rm, R[i])
            if hd[i] != 1: P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
    if rm == 0: return nh
    cell = 2 * rm * 1.05; x0, y0 = c0 - RI - 60, c1 - RI - 60; nx = int((2 * RI + 120) / cell) + 2; head = np.full(nx * nx, -1); nxt = np.full(n, -1); gi = np.zeros(n, np.int64)
    for i in range(n):
        if on[i]: gi[i] = min(nx - 1, max(0, int((P[i, 0] - x0) / cell))) + nx * min(nx - 1, max(0, int((P[i, 1] - y0) / cell))); nxt[i] = head[gi[i]]; head[gi[i]] = i
    I, J, M = np.empty(n * 10 + 64, np.int32), np.empty(n * 10 + 64, np.int32), 0; mg = .30 * rm
    for i in range(n):
        if not on[i]: continue
        gx, gy = gi[i] % nx, gi[i] // nx
        for yy in range(max(0, gy - 1), min(nx, gy + 2)):
            for xx in range(max(0, gx - 1), min(nx, gx + 2)):
                j = head[xx + nx * yy]
                while j >= 0:
                    if j > i:
                        dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = R[i] + R[j] + mg
                        if dx * dx + dy * dy < s * s and M < len(I): I[M] = i; J[M] = j; M += 1
                    j = nxt[j]
    ct = np.zeros(n); load[0] = load[1] = 0.0
    for it in range(its):
        if it == its - 1: ov[:n] = 0
        for m in range(M):
            i, j = I[m], J[m]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = R[i] + R[j]; d2 = dx * dx + dy * dy
            if d2 >= s * s or (hd[i] == 1 and hd[j] == 1): continue
            d = math.sqrt(d2) + 1e-6; ux, uy = dx / d, dy / d; q = min(.5 * rm, s - d); a = .5 if hd[i] != 1 and hd[j] != 1 else (0.0 if hd[i] == 1 else 1.0); P[i, 0] -= ux * q * a; P[i, 1] -= uy * q * a; P[j, 0] += ux * q * (1 - a); P[j, 1] += uy * q * (1 - a)
            if it == 0: ct[i] += 1; ct[j] += 1
            if it == its - 1: ov[i] += (s - d) / RB; ov[j] += (s - d) / RB
            b = (V[j, 0] - V[i, 0]) * ux + (V[j, 1] - V[i, 1]) * uy
            if b < 0:                                                          # удар без потерь: шары меняются скоростями вдоль линии удара
                if a == .5: V[i, 0] += ux * b; V[i, 1] += uy * b; V[j, 0] -= ux * b; V[j, 1] -= uy * b
                elif hd[i] == 1: V[j, 0] -= 2 * ux * b; V[j, 1] -= 2 * uy * b
                else: V[i, 0] += 2 * ux * b; V[i, 1] += 2 * uy * b
                if -b > thr and hot[i] == 0 and hot[j] == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], -b, 0, i; nh += 1
                hot[i] = hot[j] = 8
        for i in range(n):
            if not on[i] or hd[i] == 1: continue
            for f in range(2):                                                 # винт A идёт в +, винт B — в −
                x, y = P[i, 0] - c0, P[i, 1] - c1; r = math.hypot(x, y) + 1e-9; k = min(559, int(r)); dr = 1.0 if f == 0 else -1.0; er0, er1 = x / r, y / r; et0, et1 = -er1, er0; q = 0.0; nx_ = ny_ = 0.0
                if r <= TIP - WT:
                    dl = wrap(math.atan2(y, x) - (fa if f == 0 else fb) - dr * S[k]); sg = 1.0 if dl >= 0 else -1.0; wd = WL[k] if sg * dr > 0 else WB[k]; g = abs(dl) * r * CA[k] - wd
                    if g < R[i]: q = R[i] - g; nr, nt = -dr * SA[k] * sg, CA[k] * sg; nx_, ny_ = er0 * nr + et0 * nt, er1 * nr + et1 * nt
                else:                                                          # круглый кончик
                    rt = TIP - WT; a = math.atan2(y, x); at = (fa if f == 0 else fb) + dr * STIP; dl = wrap(a - at); ux, uy = r * math.cos(dl) - rt, r * math.sin(dl); d = math.hypot(ux, uy) + 1e-9
                    if d < R[i] + WT: q = R[i] + WT - d; nr0, nt0 = ux / d, uy / d; cd, sd = math.cos(dl), math.sin(dl); nr, nt = nr0 * cd + nt0 * sd, -nr0 * sd + nt0 * cd; nx_, ny_ = er0 * nr + et0 * nt, er1 * nr + et1 * nt; sg = 1.0 if dl >= 0 else -1.0
                if q <= 0: continue
                if it == its - 1:
                    ov[i] += q / RB
                    if sg * dr > 0 and r < TIP:                                # сопротивление широкой кучи: до встречной кромки больше GM шаров
                        g = (wrap(math.atan2(y, x) - fa - S[k]) - wrap(math.atan2(y, x) - fb + S[k])) * r * CA[k] - 2 * WL[k]
                        if g > 2 * RB * GM: load[0] += q / RB; load[1] += 1
                P[i, 0] += nx_ * q; P[i, 1] += ny_ * q
                if it == 0: ct[i] += 1
                wx, wy = et0 * w * dr * r, et1 * w * dr * r; b = (V[i, 0] - wx) * nx_ + (V[i, 1] - wy) * ny_
                if b < 0:
                    V[i, 0] -= 2 * b * nx_; V[i, 1] -= 2 * b * ny_
                    if -b > thr and hot[i] == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], -b, 2, i; nh += 1
                    hot[i] = 8
            dx, dy = P[i, 0] - c0, P[i, 1] - c1; d = math.hypot(dx, dy) + 1e-9; s = 0.0
            if d > RI - R[i]: s = -1.0; q = RI - R[i]; kd = 1
            elif d < HUB + R[i]: s = 1.0; q = HUB + R[i]; kd = 3
            if s:
                P[i, 0] = c0 + dx / d * q; P[i, 1] = c1 + dy / d * q; b = s * (V[i, 0] * dx + V[i, 1] * dy) / d
                if it == 0: ct[i] += 1
                if b < 0:
                    V[i, 0] -= 2 * b * s * dx / d; V[i, 1] -= 2 * b * s * dy / d
                    if -b > thr and hot[i] == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], -b, kd, i; nh += 1
                    hot[i] = 8
    for i in range(n):
        if not on[i]: continue
        cn[i] += (ct[i] - cn[i]) * min(1.0, h / .05); f = 1 - calm * min(1.0, max(0.0, (cn[i] - 1.2) / 2.2)); s = math.hypot(V[i, 0], V[i, 1]) + 1e-9; V[i, 0] *= V0 * f / s; V[i, 1] *= V0 * f / s
        if hot[i] > 0: hot[i] -= 1
    return nh


@njit(cache=True)
def pinch(P, R, on, hd, gap, mid, sq, ov, n, fa, fb, kin, kout, h):
    """Кого давят режущие кромки двух винтов. hd 1 — зажат обеими: просвет уже kin размеров шара, стоит на месте и плющится. hd 2 — лишний в тесной щели (уже GM шаров): под давлением соседей
    сжимается за 0,05 с. Сжался до kout — раздавлен (вернёт номера)."""
    o = np.zeros(n, np.bool_); c = np.zeros(n, np.bool_)
    for i in range(n):
        if not on[i]: continue
        x, y = P[i, 0] - C[0], P[i, 1] - C[1]; r = math.hypot(x, y); k = min(559, int(r))
        if r > TIP:
            if hd[i] == 2: hd[i] = 0; sq[i] = 1.0
            continue
        a = math.atan2(y, x); da, db = wrap(a - fa - S[k]), wrap(a - fb + S[k]); g = (da - db) * r * CA[k] - 2 * WL[k]
        if hd[i] == 0:
            if da <= 0 or db >= 0: continue
            if da * r * CA[k] - WL[k] <= R[i] * 1.02 and -db * r * CA[k] - WL[k] <= R[i] * 1.02 and g < 2 * R[i] * kin: hd[i] = 1
            elif g < 2 * RB * GM and ov[i] > PRESS and R[i] > .95 * RB: c[i] = True; continue
            else: continue
        gap[i] = g; mid[i] = a - (da + db) / 2
        if hd[i] == 1: sq[i] = min(1.0, g / (2 * RB)); P[i, 0] = C[0] + r * math.cos(mid[i]); P[i, 1] = C[1] + r * math.sin(mid[i])
        else: sq[i] -= h / .075
        if sq[i] < kout: o[i] = True
    while True:                                                                # лопается самый сдавленный, рядом с ним пока никто
        m, b = -1, PRESS
        for i in range(n):
            if c[i] and ov[i] > b: m, b = i, ov[i]
        if m < 0: break
        hd[m] = 2; sq[m] = 1.0
        for i in range(n):
            if c[i] and (P[i, 0] - P[m, 0]) ** 2 + (P[i, 1] - P[m, 1]) ** 2 < (3.2 * RB) ** 2: c[i] = False
    return o


@njit(cache=True)
def clear(x, y, fa, fb):
    """Сколько от точки до тела ближайшей лопасти; в закрывающейся щели (и чуть шире неё) — минус: там новым шарам расти нельзя."""
    X, Y = x - C[0], y - C[1]; r = math.hypot(X, Y); a = math.atan2(Y, X)
    if r <= TIP - WT:
        k = min(559, int(r)); da, db = wrap(a - fa - S[k]), wrap(a - fb + S[k]); u = r * CA[k]
        if da > 0 and db < 0 and (da - db) * u - 2 * WL[k] < 2 * RB * (GM + 1.5): return -1e3
        return min(abs(da) * u - (WL[k] if da > 0 else WB[k]), abs(db) * u - (WL[k] if db < 0 else WB[k]))
    m = 1e9
    for q in (wrap(a - fa - STIP), wrap(a - fb + STIP)): m = min(m, math.hypot(r * math.cos(q) - TIP + WT, r * math.sin(q)) - WT)
    return m


@njit(cache=True)
def spot(P, R, on, n, x, y, ex, ey, nx, ny, rr, fa, fb):
    """Где вырасти новому шару: у спинки лопасти, рядом с местом удара; занято — чуть дальше вдоль лопасти или от неё, где есть место вырасти."""
    best, bx, by = -1e9, x, y; st = .8 * RB
    for w in range(17):                                                        # всё дальше от места удара
        for u in range(w // 2 + 1):
            v = w - 2 * u
            for sg in (-1.0, 1.0):
                if v == 0 and sg > 0: continue
                qx, qy = x + ex * sg * v * st + nx * u * st, y + ey * sg * v * st + ny * u * st; d = math.hypot(qx - C[0], qy - C[1])
                if d > RI - RB or d < HUB + RB: continue
                m = clear(qx, qy, fa, fb) - .8 * RB
                if m < best: continue
                for i in range(n):
                    if on[i]: m = min(m, math.hypot(P[i, 0] - qx, P[i, 1] - qy) - R[i] - rr)
                if m > best: best, bx, by = m, qx, qy
                if m >= .45 * RB: return qx, qy
    return bx, by


class World:
    """Состояние целиком копируется — поиск хорошего запуска ветвится с любого смыкания. path[k] — зерно случайных разлётов после k-го смыкания кончиков."""
    def __init__(s, path=(0,), rec=True):
        s.P, s.V, s.R = np.zeros((NMAX, 2)), np.zeros((NMAX, 2)), np.zeros(NMAX); s.on = np.zeros(NMAX, np.bool_); s.hd = np.zeros(NMAX, np.int64); s.mid = np.zeros(NMAX); s.sq = np.ones(NMAX); s.ov = np.zeros(NMAX); s.hot = np.zeros(NMAX, np.int64); s.cn = np.zeros(NMAX); s.gap = np.zeros(NMAX); s.tb = np.full(NMAX, -9.0); s.gen = np.zeros(NMAX, np.int64)
        s.n = s.cnt = 1; s.t = 0.0; s.k = 0; s.fi = 0; s.hits = np.zeros((600000 if rec else 1, 6)); s.nh = 0; s.born = []; s.shut = []; s.flat = []; s.path = list(path); s.rg = np.random.default_rng(1); s.u = 1.0; s.load = np.zeros(2); s.ld = 0.0; s.stop = 0.0; s.rec = rec
        s.fa = math.radians(-128) - OM * T1; s.fb = s.fa + 2 * STIP + 2 * OM * T1; s.D = s.fb - s.fa; a = math.radians(s.path[0]); s.P[0] = (C[0] + (HUB + RB + 2) * math.cos(a), C[1] + (HUB + RB + 2) * math.sin(a)); s.V[0] = (V0 * math.cos(a), V0 * math.sin(a)); s.R[0] = RB      # path[0] — куда вылетает первый шар; первые кончики встречаются в T1

    def copy(s):
        q = World.__new__(World); q.__dict__.update(s.__dict__)
        for k in ("P", "V", "R", "on", "hd", "hot", "cn", "gap", "mid", "sq", "ov", "tb", "gen", "hits", "born", "shut", "flat", "path", "load"): setattr(q, k, getattr(s, k).copy())
        return q

    def tick(s, h, tv, its=6):
        s.on[0] |= s.fi >= T0 * FPS and s.n == 1; n = s.n; s.R[:n] = RB * (.42 + .58 * np.clip((s.t - s.tb[:n]) / .085, 0, 1)) * np.where(s.hd[:n] == 2, s.sq[:n], 1); s.fa += OM * s.u * h; s.fb -= OM * s.u * h; D = s.D - 2 * OM * s.u * h; snip = False
        s.nh = step(s.P, s.V, s.R, s.on, s.hd, s.hot, s.cn, s.ov, n, h, s.fa, s.fb, OM * s.u, its, s.hits, s.nh, tv, 60.0, s.load, .94)
        s.ld += (s.load[0] / max(12, s.load[1]) - s.ld) * min(1, h / .10)
        if s.D > 2 * STIP >= D:
            s.k += 1; snip = True; s.shut.append((tv, 0, s.cnt))
            if s.k < len(s.path): s.rg = np.random.default_rng(s.path[s.k])
        if s.D > 2 * SROOT >= D: s.shut.append((tv, 1, s.cnt))
        s.D = D if D > 2 * SROOT - .2 else D + SEC; s.crush(tv)
        if s.stop: s.u = 0.0
        elif s.cnt > 250:                                                      # мотор не всесилен: чем теснее шарам и чем сильнее упирается куча, тем медленнее лопасти, пока не встанут
            s.u += (min(1.0, max(0.0, min(1.35 - s.ld / JAM, (CROWD - float(s.cn[:s.n][s.on[:s.n]].mean())) / 1.15))) - s.u) * min(1, h / .08)
            if s.u < .05: s.stop = tv
        s.t += h; return snip

    def frame(s):
        """Один кадр ролика; True — в нём сомкнулись кончики."""
        r = False
        for q in range(SUB): r |= s.tick(1 / FPS / SUB, (s.fi + q / SUB) / FPS)
        s.fi += 1; return r

    def crush(s, tv):
        """Раздавленный шар исчезает, у спинки одной из лопастей вырастают три."""
        for i in np.where(pinch(s.P, s.R, s.on, s.hd, s.gap, s.mid, s.sq, s.ov, s.n, s.fa, s.fb, .92, .34, 1 / FPS / SUB))[0]:
            if s.n + 3 > NMAX: return
            x, y = s.P[i] - C; r = math.hypot(x, y); k = min(559, int(r)); a = s.mid[i]; s.on[i] = False; s.hd[i] = 0; q = []; sd = 1 if s.rg.random() < .5 else -1      # +1 — за лопасть B, −1 — за лопасть A
            dn = (s.gap[i] / 2 + WL[k] + WB[k] + 1.25 * RB) / (r * CA[k]); e = np.array([math.cos(a + sd * dn), math.sin(a + sd * dn)]); tn = np.array([-e[1], e[0]]); nr, nt = SA[k], CA[k] * sd; nn = e * nr + tn * nt; ee = np.array([-nn[1], nn[0]]); c = C + e * r
            for j, o in enumerate((0, -1, 1)):
                m = s.n; s.n += 1; p = spot(s.P, s.R, s.on, m, *(c + ee * o * 1.15 * RB + nn * (.55 * RB if o == 0 else 0)), *ee, *nn, .42 * RB, s.fa, s.fb); q += p; f = math.atan2(nn[1], nn[0]) + math.radians(o * 8 + s.rg.normal(0, 7)); s.P[m] = p; s.V[m] = (V0 * math.cos(f), V0 * math.sin(f)); s.on[m] = True; s.tb[m] = s.t; s.R[m] = .42 * RB; s.hot[m] = 8; s.gen[m] = s.k; s.cn[m] = 0
            s.cnt += 2; s.born.append((tv, C[0] + x, C[1] + y, *q, i, s.n - 3, s.k))


T0 = .34; T1 = .95                                                              # первый шар вылетает из ступицы; первые кончики встречаются
PATH = [97, 1293, 2197, 3218, 4109, 5105, 6000]                               # найдено search: 1 → 3 → 9 → 27 → …


def grow(q):
    """Ветка поиска: своё зерно на смыкании k, прогон до смыканий k + 1 … k + 3 (сколько раздавит)."""
    w, seed = q; w = w.copy(); k = w.k; w.path = [*w.path[:k], seed]; w.rg = np.random.default_rng(seed)
    if k == 0: w = World([seed], rec=False); w.path = [seed]
    while not w.frame() and not w.stop: pass
    z = w.copy(); c = [w.cnt]
    for _ in range(1 if w.cnt > 250 else 2):
        while not z.frame() and not z.stop: pass
        c.append(z.cnt)
    v = [a if a <= 3 ** (k + i) or k + i > 4 else 2 * 3 ** (k + i) - a for i, a in enumerate(c)]; return v[1] * 3 + v[-1] + v[0], c, w      # сначала ровно 1 → 3 → 9 → 27, потом сколько выйдет


def search(skip=0, deep=7):
    """Хороший запуск ищется ступенями: на каждом смыкании пробуем разные разлёты и оставляем те, где дальше давится больше шаров."""
    from multiprocessing import Pool
    beam = [World(PATH[:skip] or [0], rec=False)]
    while beam[0].k < skip: beam[0].frame()
    with Pool(4) as p:
        for k in range(skip, deep):
            keep, wide = ((12, 360), (10, 40), (10, 40), (8, 28), (6, 14), (4, 10), (4, 8))[k]
            r = sorted(p.map(grow, [(w, j if k == 0 else 1000 * k + 97 * i + j) for i, w in enumerate(beam) for j in range(wide)], 2), key=lambda q: -q[0]); beam = [q[2] for q in r[:keep]]; print("смыкание", beam[0].k, "лучшие", [q[1] for q in r[:4]], "средний", r[len(r) // 2][1], round(time.time() - t0, 1), "с", flush=True)
    print("PATH =", beam[0].path); return beam[0].path


@njit(cache=True)
def _mix(dst, y, x, r, g, b, a):
    if a <= 0: return
    dst[y, x, 0] += (r - dst[y, x, 0]) * a; dst[y, x, 1] += (g - dst[y, x, 1]) * a; dst[y, x, 2] += (b - dst[y, x, 2]) * a


@njit(cache=True)
def _cl(v): return 0.0 if v < 0 else 1.0 if v > 1 else v


@njit(cache=True)
def blades(dst, fa, fb, cx, cy, q, CA_, CB_, EDGE, HB, wipe):
    """Круг (чёрный внутри, если wipe), два винта серпами с белой режущей кромкой, ступица. q — размер (в начале всё вырастает из ступицы прошлой сцены)."""
    e = (RI + 30) * q + 2; rt = TIP - WT
    for y in range(max(0, int(cy - e)), min(dst.shape[0], int(cy + e) + 1)):
        for x in range(max(0, int(cx - e)), min(dst.shape[1], int(cx + e) + 1)):
            X, Y = (x + .5 - cx) / q, (y + .5 - cy) / q; r = math.hypot(X, Y)
            if r > RI + 30: continue
            if wipe and r < RI + 4: _mix(dst, y, x, 0, 0, 0, _cl((RI + 4 - r) * q))
            if r < TIP + 2 and r > HUB - 6:
                a = math.atan2(Y, X); k = min(559, int(r)); sh = .74 + .26 * _cl((r - HUB) / (TIP - HUB))
                for f in (1, 0):
                    dr = 1.0 if f == 0 else -1.0; c = CA_ if f == 0 else CB_
                    if r <= rt: dl = wrap(a - (fa if f == 0 else fb) - dr * S[k]) * dr; g = abs(dl) * r * CA[k]; d = g - (WL[k] if dl > 0 else WB[k]); ed = g - WL[k] + 5.0 if dl > 0 else -9.0
                    else: dl = wrap(a - (fa if f == 0 else fb) - dr * STIP); d = math.hypot(r * math.cos(dl) - rt, r * math.sin(dl)) - WT; ed = 1.0
                    al = _cl(.5 - d * q)
                    if al <= 0: continue
                    z = _cl(.5 + ed * q); _mix(dst, y, x, c[0] * sh + (EDGE[0] - c[0] * sh) * z, c[1] * sh + (EDGE[1] - c[1] * sh) * z, c[2] * sh + (EDGE[2] - c[2] * sh) * z, al)
            if r < HUB + 2:
                _mix(dst, y, x, EDGE[0], EDGE[1], EDGE[2], _cl((HUB - r) * q + .5)); _mix(dst, y, x, HB[0], HB[1], HB[2], _cl((HUB - 5 - r) * q + .5)); _mix(dst, y, x, EDGE[0], EDGE[1], EDGE[2], _cl((13 - r) * q + .5))
            d = r - RI
            if d > -2: _mix(dst, y, x, EDGE[0], EDGE[1], EDGE[2], _cl(d * q + .5) * _cl((8 - d) * q + .5) + (.20 * (1 - (d - 8) / 22) ** 2 if d > 8 else 0.0))


@njit(cache=True)
def hoops(dst, X, Y, R, w, C3, al):
    """Тонкие кольца на месте раздавленных шаров."""
    for k in range(len(X)):
        e = R[k] + w + 2
        for y in range(max(0, int(Y[k] - e)), min(dst.shape[0], int(Y[k] + e))):
            for x in range(max(0, int(X[k] - e)), min(dst.shape[1], int(X[k] + e))): _mix(dst, y, x, C3[k, 0], C3[k, 1], C3[k, 2], _cl(w / 2 + .5 - abs(math.hypot(x + .5 - X[k], y + .5 - Y[k]) - R[k])) * al[k])


LOOK = dict(A=dict(A=(20, 205, 180), B=(20, 205, 180), EDGE=(238, 255, 250), HB=(8, 74, 70), hues=(.93, .57, .76, .02, .14, .34, .88, .62, .08)),
            B=dict(A=(255, 176, 20), B=(255, 176, 20), EDGE=(255, 250, 232), HB=(96, 58, 4), hues=(.57, .92, .36, .76, .50, .02, .62, .88, .42)),
            C=dict(A=(58, 122, 255), B=(255, 84, 120), EDGE=(255, 255, 255), HB=(30, 34, 70), hues=(.13, .47, .92, .36, .78, .07, .55, .86, .30)))
STYLE = "A"


class Scene(Film):
    def __init__(s, style=None):
        super().__init__(SIM); z = s.z; s.k = {q: (np.array(v, float) if len(v) == 3 else v) for q, v in LOOK[style or STYLE].items()}; s.stop = float(z["stop"]); s.hud = B.Hud("04", [[("EVERY CRUSH", B.WHITE)], [("MAKES", B.WHITE), ("3.", B.RED)], [("WHEN WILL THE", B.WHITE)], [("BLADES", B.WHITE), ("STOP?", B.RED)]], size=78, dig=B.MID); s.show, s.bump = counter(z["cnt"])
        g = z["gen"].astype(int); r = np.random.default_rng(4); s.hue = np.where(g > 0, np.array(s.k["hues"])[(g - 1) % len(s.k["hues"])] + r.normal(0, .010, len(g)), .13) % 1; s.white = g == 0; s.end = B.text(f"STOPPED AT {int(z['cnt'][-1]):,}", B.F1, 54, B.RED)

    def col(s, j): c = B.hue_rgb(s.hue[j]).astype(float); c[s.white[j]] = B.YELLOW; return c

    def frame(s, i, base=None):
        from s4_wedge import flat, trail
        z = s.z; t = i / FPS; p, r, j = s.at(i); f = np.zeros((H, W, 3), np.float32) if base is None else base; k = s.k; c = s.col(j) if len(j) else np.zeros((0, 3)); q = ease(t / .36) if t < .36 else 1.0; cy = C[1] + 475 * (1 - q)
        fl = z["flat"]; h = fl[fl[:, 0] == i]; e = np.isin(j, h[:, 5].astype(int))
        blades(f, float(z["a"][i]), float(z["b"][i]), C[0], cy, max(.02, q), k["A"], k["B"], k["EDGE"], k["HB"], base is not None or t < .4)
        if len(j) and t >= T0:
            o = np.full((len(s.hue), 2), np.nan); q0, _, j0 = s.at(i - 1); o[j0] = q0; d = (p - o[j]) * .3; n = np.nan_to_num(np.hypot(*d.T)); w = np.clip((n - 5) / 5, 0, 1) * (~e); m = (w < 1) & ~e; B.splat(f, p[m, 0], p[m, 1], r[m], c[m]); m = w > 0
            if m.any(): trail(f, p[m, 0], p[m, 1], d[m, 0], d[m, 1], RB, c[m], w[m])
        if len(h): g = np.maximum(h[:, 4], 1.5); flat(f, h[:, 1], h[:, 2], h[:, 3], np.minimum(RB * RB / g, 2.0 * RB), np.minimum(g, RB), s.col(h[:, 5].astype(int)) * .94)
        b = z["born"]; o = b[(b[:, 0] <= t) & (b[:, 0] > t - .20)]
        if len(o): u = (t - o[:, 0]) / .20; hoops(f, o[:, 1], o[:, 2], 12 + 34 * (1 - (1 - u) ** 2), 3.0, s.col(o[:, 9].astype(int)), .8 * (1 - u) * min(1, 14 / len(o)) ** .5)
        h = s.hud.bg * ease((t - .12) / .14); m = h.max(2, keepdims=True) / 255; f = f * (1 - m) + h
        if t > .15: s.hud.count(f, int(s.show[i]), s.bump[i])
        if t > s.stop: e = min(1.0, (t - s.stop) / .12); B.over(f, s.end * np.float32(e), s.hud.x, int(s.hud.cy + B.MID + 34 + 14 * (1 - e) ** 2))
        return f


def sim(lim=1e9, tail=.95, cap=60 * 26):
    w = World(PATH); w.fi = 0; F = []; stop = 0
    def shot():
        i = np.where(w.on[:w.n])[0]; F.append((w.P[i].astype(np.float32), w.R[i].astype(np.float32), i.astype(np.int32), dict(a=w.fa, b=w.fb, cnt=w.cnt, u=w.u)))
        for q in np.where(w.hd[:w.n])[0]: x, y = w.P[q] - C; r = math.hypot(x, y); w.flat.append((len(F) - 1, *w.P[q], math.atan2(y, x), w.sq[q] * RB, q))
    while True:
        w.frame(); shot(); stop = w.stop
        if len(F) >= cap or stop and len(F) / FPS > stop + tail: break
    rows = {k: np.array([q[3][k] for q in F], float) for k in F[0][3]}
    np.savez(SIM, P=np.concatenate([q[0] for q in F]), R=np.concatenate([q[1] for q in F]), I=np.concatenate([q[2] for q in F]), m=[len(q[0]) for q in F], hue=np.zeros(w.n), gen=w.gen[:w.n], hits=w.hits[:w.nh], born=np.array(w.born), shut=np.array(w.shut), flat=np.array(w.flat).reshape(-1, 6), stop=stop or len(F) / FPS, **rows)
    print("кадров", len(F), "=", round(len(F) / FPS, 2), "с; смыкания", [(round(float(t), 2), int(c)) for t, e, c in w.shut if e == 0], "встали", round(stop, 2), "ударов", w.nh, "родилось", w.n)


STAGE = ((0, -.13), (1, .05), (3, .50), (5, .05), (6, .42), (None, .25))          # смыкание и доля пути до следующего; None — лопасти уже встали


def compare(video):
    """Лист сравнения: слева кадр примера, справа наш на той же стадии (без него замок refgate не пускает рендер)."""
    import io, subprocess
    from PIL import Image
    S = Scene(); L = [t for t, e, c in S.z["shut"] if e == 0]; rows = []
    for k, f in STAGE:
        u, t = (113.45 + f, S.stop + f) if k is None else (88.43 + 3.35 * (k + f), L[k] + f * (L[1] - L[0]))      # у примера кончики сходятся на 88,43 с и дальше каждые 3,35 с, встали на 113,45
        q = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(u), "-i", video, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout; o = np.clip(S.frame(int(t * FPS)), 0, 255).astype(np.uint8)
        rows.append(np.hstack([np.asarray(v.convert("RGB").resize((420, 236), Image.LANCZOS)) for v in (Image.open(io.BytesIO(q)), Image.fromarray(o))]))
    p = HERE / "out" / "refcheck" / f"{SPEC['tag']}_sheet.jpg"; p.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(np.hstack([np.vstack(rows[:3]), np.vstack(rows[3:])])).resize((1200, 506)).save(p, quality=80); print(p)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); t0 = time.time(); c = sys.argv[1]
    if c == "try":
        w = World([0], rec=False);
        for q in range(int(sys.argv[2])):
            w.frame()
            if q % 30 == 29: print(round(w.fi / FPS, 2), "смык", w.k, "шаров", w.cnt, "держит", int(w.hd[:w.n].sum()), "нагрузка", round(w.ld, 3), round(time.time() - t0, 1), "с", flush=True)
    if c == "search": search(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
    if c == "sim": sim(cap=int(sys.argv[2]) if len(sys.argv) > 2 else 1560)
    if c == "sheet": Z = Scene(); sheet(Z, [float(v) for v in sys.argv[2:]] or np.linspace(0, Z.n / FPS - .05, 20), OUT / "s04_sheet.jpg")
    if c == "look":
        from PIL import Image
        a = [np.clip(Scene(q).frame(int(t * FPS)), 0, 255).astype(np.uint8) for q in "ABC" for t in (float(sys.argv[2]), float(sys.argv[3]))]; im = np.vstack([np.hstack(a[i:i + 2]) for i in (0, 2, 4)]); Image.fromarray(im).resize((1200, 1012), Image.LANCZOS).save(OUT / "s04_look.jpg", quality=80)
    if c == "check": smooth_motion(Scene())
    if c == "ref": compare(sys.argv[2])
    if c == "render": import refgate; refgate.check(SPEC, __file__); S = Scene(); B.render(S, OUT / "s04_master.mp4", S.n)
    print(c, round(time.time() - t0, 1), "с")
