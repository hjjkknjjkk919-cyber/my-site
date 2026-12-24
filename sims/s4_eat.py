"""Ролик «Зубастый», сцена 2. Механика — вторая в «Лазерном мече» (50qIQSMSgnk, 0:40–1:03): шар растёт с каждым съеденным.
Своё: на шарах числа, маленький Зубастый ест только тех, у кого число меньше, и прибавляет ровно съеденное: 2 → 1 000. Тогда по зубам и босс 999.
Невесомость, удары упругие, никто никого не ведёт: из тысяч честных прогонов берётся тот, где число растёт ровно. Удары усиливают любую мелочь, поэтому прогоны
ветвятся сдвигом шаров на тысячную долю точки (на глаз не видно), и лучшие ветки продолжаются.   python3 s4_eat.py seek | sheet [сек…] | check | render"""
import importlib.util, math, sys, time
from multiprocessing import Pool
import numpy as np
from numba import njit
from PIL import Image, ImageDraw
import s3_base as B
from s3_base import CX, CY, FPS, H, HERE, R, W
from s4_kit import ease

OUT = HERE / "out" / "s2d04"; SIM = OUT / "s02.npz"; SUB = 16; T_MAX = 24.0; START, BOSS = 2, 999
CROWD = [1] * 10 + [2] * 6 + [3] * 5 + [5] * 5 + [8] * 4 + [12] * 3 + [20] * 3 + [35] * 2 + [60] * 2 + [100, 180, 338]; assert START + sum(CROWD) == 1000
RB, PW = 190.0, .30; size = lambda n: RB * (np.asarray(n, float) / BOSS) ** PW       # у кого число больше, тот и крупнее
GROW = .16                                                                     # за столько секунд раздаётся после укуса


@njit(cache=True)
def run(P, V, num, rad, rec, evs, T, v0, v1, lim, kf, ks):
    """Невесомость в круге. 0 — Зубастый. rec[кадр, шар] = x, y, r на начало кадра (0 — съеден); evs: t, вид (0 укус, 1 о того, кто больше, 2 Зубастый о круг, 3 шары друг о друга, 4 шар о круг), кто, с кем, x, y, сила, число после."""
    N = len(num); h = 1.0 / 60 / 16; alive = np.ones(N, np.bool_); ne = 0; nf = int(T * 60); cur = float(num[0]); ra = rb = rad[0]; tb = -9.0; last = np.full((N, N + 1), -9.0)
    for f in range(nf):
        for q in range(len(kf)):
            if kf[q] == f:
                np.random.seed(ks[q])
                for i in range(N): P[i, 0] += (np.random.random() - .5) * .002; P[i, 1] += (np.random.random() - .5) * .002
        for i in range(N):
            if alive[i]: rec[f, i, 0] = P[i, 0]; rec[f, i, 1] = P[i, 1]; rec[f, i, 2] = rad[i]
            else: rec[f, i, 2] = 0
        for sb in range(16):
            t = f / 60 + sb * h; k = min(1.0, (t - tb) / .16); rad[0] = ra + (rb - ra) * (1 - (1 - k) ** 2)
            s = math.hypot(V[0, 0], V[0, 1]) + 1e-9; vt = v0 + (v1 - v0) * min(1.0, (rad[0] - 29) / 160); q = 1 + (vt - s) / s * 5 * h; V[0, 0] *= q; V[0, 1] *= q           # сам себя толкает: скорость держится
            for i in range(1, N):
                if alive[i]:
                    s = math.hypot(V[i, 0], V[i, 1])
                    if s > 190: q = 1 - 1.1 * h * (s - 190) / 190; V[i, 0] *= q; V[i, 1] *= q
            for i in range(N):
                if not alive[i]: continue
                P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h; dx, dy = P[i, 0] - 1235.0, P[i, 1] - 540.0; d = math.hypot(dx, dy)
                if d + rad[i] > 504.0:
                    nx, ny = dx / d, dy / d; P[i, 0] = 1235.0 + nx * (504.0 - rad[i]); P[i, 1] = 540.0 + ny * (504.0 - rad[i]); vn = V[i, 0] * nx + V[i, 1] * ny
                    if vn > 0:
                        V[i, 0] -= 2 * vn * nx; V[i, 1] -= 2 * vn * ny
                        if vn > 25 and t - last[i, N] > .05 and ne < len(evs): evs[ne, 0] = t; evs[ne, 1] = 2 if i == 0 else 4; evs[ne, 2] = i; evs[ne, 3] = -1; evs[ne, 4] = P[i, 0] + nx * rad[i]; evs[ne, 5] = P[i, 1] + ny * rad[i]; evs[ne, 6] = vn; evs[ne, 7] = cur; ne += 1; last[i, N] = t
            for i in range(N):
                if not alive[i]: continue
                for j in range(i + 1, N):
                    if not alive[j]: continue
                    dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; sr = rad[i] + rad[j]; d2 = dx * dx + dy * dy
                    if d2 >= sr * sr: continue
                    d = math.sqrt(d2) + 1e-9; nx, ny = dx / d, dy / d; mi = cur if i == 0 else float(num[i]); mj = float(num[j])
                    if i == 0 and mj < cur and t > .34:
                        V[0, 0] = (mi * V[0, 0] + mj * V[j, 0]) / (mi + mj); V[0, 1] = (mi * V[0, 1] + mj * V[j, 1]) / (mi + mj); alive[j] = False; cur += mj; ra = rad[0]; rb = 190.0 * (cur / 999.0) ** .30; tb = t
                        if ne < len(evs): evs[ne, 0] = t; evs[ne, 1] = 0; evs[ne, 2] = 0; evs[ne, 3] = j; evs[ne, 4] = P[j, 0]; evs[ne, 5] = P[j, 1]; evs[ne, 6] = mj; evs[ne, 7] = cur; ne += 1
                        continue
                    ov = sr - d; a, b = mj / (mi + mj), mi / (mi + mj); P[i, 0] -= nx * ov * a; P[i, 1] -= ny * ov * a; P[j, 0] += nx * ov * b; P[j, 1] += ny * ov * b
                    vn = (V[j, 0] - V[i, 0]) * nx + (V[j, 1] - V[i, 1]) * ny
                    if vn < 0:
                        J = -2 * vn / (1 / mi + 1 / mj); V[i, 0] -= J / mi * nx; V[i, 1] -= J / mi * ny; V[j, 0] += J / mj * nx; V[j, 1] += J / mj * ny
                        if -vn > 25 and t - last[i, j] > .05 and ne < len(evs): evs[ne, 0] = t; evs[ne, 1] = 1 if i == 0 else 3; evs[ne, 2] = i; evs[ne, 3] = j; evs[ne, 4] = P[i, 0] + nx * rad[i]; evs[ne, 5] = P[i, 1] + ny * rad[i]; evs[ne, 6] = -vn; evs[ne, 7] = cur; ne += 1; last[i, j] = t
        if cur > 1500 and t > tb + .62 and last[0, N] > tb + .62: return f + 1, ne           # съел босса и доехал до круга
        if t - max(tb, .3) > lim and cur < 1000: return 0, ne                         # слишком долго никого не съел — при подборе прогон дальше не считаем
    return nf, ne


def setup(seed):
    r = np.random.default_rng(seed); num = np.array([START] + CROWD + [BOSS]); rad = size(num); N = len(num); P = np.zeros((N, 2)); a = r.uniform(0, 2 * math.pi); P[-1] = (CX + 40 * math.cos(a), CY + 70 + 30 * math.sin(a)); P[0] = (CX + r.uniform(-150, 150), CY - 400); put = [0, N - 1]
    for i in list(range(N - 2, 0, -1)):
        for _ in range(4000):
            a, q = r.uniform(0, 2 * math.pi), (500 - rad[i]) * math.sqrt(r.random()); p = np.array([CX + q * math.cos(a), CY + q * math.sin(a)])
            if all(np.hypot(*(p - P[j])) > rad[i] + rad[j] + 5 for j in put): P[i] = p; put.append(i); break
        else: return None
    a = r.uniform(0, 2 * math.pi, N); v = r.uniform(60, 170, N) * np.clip((40 / rad) ** .5, .3, 1.2); V = np.c_[np.cos(a), np.sin(a)] * v[:, None]; V[-1] *= .5; V[0] = (r.uniform(-260, 260), 760); return P, V, num.astype(np.int64), rad.copy()


def play(seed, kicks=(), T=T_MAX, lim=99.0, v0=1080.0, v1=760.0):
    q = setup(seed)
    if q is None: return None
    P, V, num, rad = q; rec = np.zeros((int(T * 60), len(num), 3)); ev = np.zeros((20000, 8)); k = np.array([*kicks] or [(-1, 0)], np.int64); n, ne = run(P, V, num, rad, rec, ev, T, v0, v1, lim, k[:, 0], k[:, 1]); return rec[:n], ev[:ne], num


BEST = (668, ((120, 1010320390), (270, 894464603), (420, 298864221), (570, 612664109), (720, 684863029)))      # найденный прогон
T0, T1 = .35, 15.2                                                             # первый укус и тысяча: между ними число растёт ровно (одинаково быстро во сколько раз)


def score(a):
    """Насколько прогон хорош до мига T: число идёт по ровной линии, пауз нет, с боссом сталкивается, тысяча и босс — вовремя."""
    seed, kicks, T = a; q = play(seed, kicks, T, 1.15)
    if q is None or not len(q[0]): return -99, a, {}
    rec, ev, num = q; e = ev[ev[:, 1] == 0]
    if len(e) < 2: return -99, a, {}
    end = T >= T_MAX; m = e[e[:, 3] < len(num) - 1]; t = np.r_[.30, m[:, 0]]; gap = np.diff(np.r_[t, min(T, t[-1] + .4)]); want = 1 + 8.97 * np.clip((m[:, 0] - T0) / (T1 - T0), 0, 1) ** .86; have = np.log2(m[:, 7]); off = np.abs(have - want); g = np.arange(.3, min(T, m[-1, 0]), .05); L = np.log2(np.r_[START, m[:, 7]])[np.searchsorted(m[:, 0], g, side="right")]; k = 44; lazy = float((L[k:] - L[:-k] < .30).sum() * .05) if len(L) > k else 0.0; knock = ev[(ev[:, 1] == 1) & (ev[:, 3] == len(num) - 1)][:, 0]
    s = -1.0 * off.mean() - 1.0 * off[-1] - (np.maximum(0, gap - np.where(t < 4, .60, .80)) * np.where(t < 4, 3.0, 2.0)).sum() - 1.0 * lazy - 1.5 * max(0, m[0, 0] - .55) + .3 * min(2, int((knock < 5).sum())); d = dict(паузы=round(float(gap.max()), 2), кривая=round(float(off.mean()), 2), стоит=round(lazy, 2), о_босса=len(knock))
    if end:
        b = e[e[:, 3] == len(num) - 1]
        if not len(b): return -99, a, d
        tb, ready = float(b[0, 0]), float(e[e[:, 7] >= 1000][0, 0]); s -= 2.0 * max(0, abs(tb - ready - .75) - .30) + 1.0 * max(0, abs(tb - 16.0) - .8) + .8 * max(0, len(rec) / 60 - tb - 1.2); d.update(босс=round(tb, 2), ждал=round(tb - ready, 2), до_круга=round(len(rec) / 60 - tb, 2))
    return s, a, d


def line(a):
    """Один удачный старт, дальше ступенями: из каждой ступени продолжаются четыре лучшие ветки."""
    seed, each = a; r = np.random.default_rng(seed); best = [(0, (seed, (), 3.0), {})]
    for T in (5.5, 8.0, 10.5, 13.0, T_MAX):
        o = sorted((score((sd, (*k, (int((t - 1.0) * 60), int(r.integers(1, 1 << 30)))), T)) for _, (sd, k, t), _ in best for _ in range(each * 4 // len(best))), key=lambda q: -q[0]); best = o[:4]
        if best[0][0] < -6: break
    return best[0]


def seek(first=3000, lines=24, each=25):
    with Pool(4) as p:
        o = sorted(p.imap_unordered(score, [(k, (), 3.0) for k in range(1, first + 1)], 20), key=lambda q: -q[0])[:lines]; print("старты:", *[(q[1][0], round(q[0], 2)) for q in o[:8]], flush=True); best = sorted(p.imap_unordered(line, [(q[1][0], each) for q in o]), key=lambda q: -q[0])
    for q in best[:6]: print(round(q[0], 2), q[1][:2], q[2])


def save(seed, kicks=()):
    rec, ev, num = play(seed, kicks); np.savez(SIM, rec=rec.astype(np.float32), ev=ev, num=num, seed=seed, kicks=np.array(kicks)); e = ev[ev[:, 1] == 0]; print("семя", seed, "кадров", len(rec), "ударов", len(ev), "укусы:", " ".join(f"{a:.2f}:{int(n)}→{int(c)}" for a, n, c in e[:, [0, 6, 7]]))


# ---------------- рисунок ----------------
def _mini():
    """Тот же зверь, что в сцене 1, но детёныш: зубов меньше, глаза крупнее."""
    q = importlib.util.spec_from_file_location("mini_maw", HERE / "maw_art.py"); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); m.NT = 12; m.L1, m.W1, m.L2, m.W2 = 128.0, 54.0, 66.0, 30.0; m.EYE, m.EA, m.ER, m.SKIN = 100.0, math.radians(31), 424.0, 44.0; return m


MA = _mini(); OPEN, SHUT = MA.RHO - 14, MA.L1 + 6                              # радиус десны (в долях рисунка): рот открыт / зубы сошлись
TINT = {1: .555, 2: .50, 3: .44, 5: .36, 8: .27, 12: .155, 20: .115, 35: .08, 60: .04, 100: .985, 180: .93, 338: .865}
BOSS_RGB = np.array([196, 18, 44], np.float32)


@njit(cache=True)
def stamp(dst, spr, x, y, s, a):
    """Надпись-картинка в дробной точке и любом размере (s — точек кадра на точку картинки, от половины до единицы)."""
    h, w = spr.shape[:2]; hw, hh = w * s / 2, h * s / 2
    for py in range(max(0, int(y - hh - 1)), min(dst.shape[0], int(y + hh + 2))):
        v = (py + .5 - y) / s + h / 2 - .5; j = int(math.floor(v)); fv = v - j
        for px in range(max(0, int(x - hw - 1)), min(dst.shape[1], int(x + hw + 2))):
            u = (px + .5 - x) / s + w / 2 - .5; i = int(math.floor(u)); fu = u - i; c0 = c1 = c2 = c3 = 0.0
            for dj in (0, 1):
                for di in (0, 1):
                    if 0 <= j + dj < h and 0 <= i + di < w: k = (fv if dj else 1 - fv) * (fu if di else 1 - fu); q = spr[j + dj, i + di]; c0 += q[0] * k; c1 += q[1] * k; c2 += q[2] * k; c3 += q[3] * k
            if c3 > 0: c3 *= a; dst[py, px, 0] = dst[py, px, 0] * (1 - c3) + c0 * a * 255; dst[py, px, 1] = dst[py, px, 1] * (1 - c3) + c1 * a * 255; dst[py, px, 2] = dst[py, px, 2] * (1 - c3) + c2 * a * 255


@njit(cache=True)
def arc(dst, cx, cy, r, w, a0, span, k, col=(255.0, 255.0, 255.0)):
    """Линия по кругу от угла a0 на span радиан, гладкие края и круглые концы."""
    for py in range(max(0, int(cy - r - w)), min(dst.shape[0], int(cy + r + w) + 1)):
        for px in range(max(0, int(cx - r - w)), min(dst.shape[1], int(cx + r + w) + 1)):
            dx, dy = px + .5 - cx, py + .5 - cy; d = abs(math.sqrt(dx * dx + dy * dy) - r - w / 2)
            if d > w: continue
            if span < 6.283:
                q = (math.atan2(dy, dx) - a0) % (2 * math.pi)
                if q > span: e = a0 + (span if q - span < 2 * math.pi - q else 0.0); d = math.hypot(dx - (r + w / 2) * math.cos(e), dy - (r + w / 2) * math.sin(e))
            a = min(1.0, max(0.0, w / 2 + .5 - d)) * k
            if a > 0:
                for c in range(3): dst[py, px, c] += (col[c] - dst[py, px, c]) * a


@njit(cache=True)
def pit(dst, x, y, r):
    """Глотка: чёрная в середине, к дёснам тёмно-красная."""
    for py in range(max(0, int(y - r - 1)), min(dst.shape[0], int(y + r + 2))):
        for px in range(max(0, int(x - r - 1)), min(dst.shape[1], int(x + r + 2))):
            d = math.hypot(px + .5 - x, py + .5 - y); a = min(1.0, max(0.0, r - d + .5))
            if a > 0:
                g = min(1.0, max(0.0, d / r - .30) / .7) ** 1.4
                dst[py, px, 0] += (16 + 96 * g - dst[py, px, 0]) * a; dst[py, px, 1] += (2 + 8 * g - dst[py, px, 1]) * a; dst[py, px, 2] += (10 + 34 * g - dst[py, px, 2]) * a


_SPR = {}
def digits(n):
    """Число белым с тёмной обводкой в четырёх размерах."""
    if n not in _SPR: _SPR[n] = [B.text(str(n), B.F1, s, (255, 255, 255), max(1, round(s * .075))) for s in (24, 48, 96, 192, 384)]
    return _SPR[n]


def put(dst, n, x, y, r, a=1.0, wide=1.36, tall=.98):
    """Число внутри шара радиуса r: не шире wide·r и не выше tall·r."""
    L = digits(n); h, w = L[-1].shape[:2]; k = min(wide * r / w, tall * r / h); i = len(L) - 1
    while i and k * h <= L[i - 1].shape[0]: i -= 1
    stamp(dst, L[i], x, y, k * h / L[i].shape[0], a)


def _crown():
    """Золотая корона внутри шара босса, над числом (нарисована один раз, ставится в любом размере)."""
    k = 4; im = Image.new("RGBA", (240 * k, 150 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = [(24, 126), (14, 44), (70, 82), (120, 18), (170, 82), (226, 44), (216, 126)]; q = lambda L, dx=0, dy=0: [((x + dx) * k, (y + dy) * k) for x, y in L]
    d.line(q(P + P[:2]), fill=(84, 30, 0, 255), width=18 * k, joint="curve"); [d.ellipse(((x - 15) * k, (y - 15) * k, (x + 15) * k, (y + 15) * k), fill=(84, 30, 0, 255)) for x, y in (P[1], P[3], P[5])]; d.polygon(q(P), fill=(255, 201, 44, 255)); d.polygon(q([(24, 126), (21, 102), (219, 102), (216, 126)]), fill=(240, 150, 24, 255)); [d.ellipse(((x - 9) * k, (y - 9) * k, (x + 9) * k, (y + 9) * k), fill=(255, 240, 160, 255)) for x, y in (P[1], P[3], P[5])]
    return shrink(im, k)


def ball(dst, n, x, y, r, col):
    """Шар с числом; у босса над числом корона."""
    B.splat(dst, np.array([x]), np.array([y]), np.array([r]), col[None]); boss = n == BOSS; boss and stamp(dst, CROWN, x, y - .56 * r, .62 * r / CROWN.shape[1], 1.0); put(dst, n, x, y + r * (.15 if boss else .04), r)


def shrink(im, k):
    a = np.asarray(im, np.float32) / 255; h, w = a.shape[0] // k, a.shape[1] // k; a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3:]]); return a.reshape(h, k, w, k, 4).mean((1, 3)).astype(np.float32)


def beast(f, x, y, r, bite, look, lid, pup, big, inside=None, puff=0.0, mid=None):
    """Детёныш: глотка → то, что внутри (inside) → зубы, десна, кожа → лапша (mid) → глаза. bite 0 — рот открыт, 1 — зубы сошлись."""
    Z = r / (MA.MR + 4); rho = (OPEN + (SHUT - OPEN) * bite) * Z; pit(f, x, y, r * .93); inside and inside(f); k = 4 if r < 110 else 2; e = int(r * 1.32) + 6; x0, y0 = int(x) - e, int(y) - e; im = Image.new("RGBA", (2 * e * k, 2 * e * k), (0, 0, 0, 0)); c = (x - x0, y - y0); MA.body(im, k, c, Z, rho, (), puff)
    if mid: B.over(f, shrink(im, k), x0, y0); mid(f); im = Image.new("RGBA", im.size, (0, 0, 0, 0))
    MA.eyes(im, k, c, Z, look, lid, pup, big, puff); B.over(f, shrink(im, k), x0, y0)


CROWN = _crown()


class Scene:
    """Кадры из записи прогона. Проглоченный шар за 0,1 с влетает в рот, зубы смыкаются, число меняется, когда рот открылся."""
    def __init__(s):
        z = np.load(SIM); s.rec, s.ev, s.num = z["rec"].astype(float), z["ev"], z["num"]; s.N = len(s.num); e = s.ev; s.eat = e[e[:, 1] == 0]; s.tb = float(s.eat[-1, 0]); s.nrec = len(s.rec); s.T = np.arange(s.nrec) / FPS
        s.hud = B.Hud("02", [[("IT EATS", B.WHITE), ("ONLY", B.WHITE)], [("SMALLER", B.RED)], [("NUMBERS.", B.WHITE)], [("CAN IT EAT", B.WHITE)], [("THE", B.WHITE), ("BOSS?", B.RED)]], "ITS NUMBER", size=82, dig=B.MID)
        s.col = np.array([BOSS_RGB if n == BOSS else B.hue_rgb(TINT.get(int(n), .76)) for n in s.num], np.float32); r = np.random.default_rng(4); s.pop = np.r_[0, .03 + .26 * r.random(s.N - 2), 0]; s.fly = [(float(t), int(j), (.24 if s.num[int(j)] == BOSS else .10), np.array([x, y]) - s.rec[min(s.nrec - 1, int(t * FPS)), 0, :2], float(s.rec[max(0, int(t * FPS)), int(j), 2] or size(s.num[int(j)])), int(c)) for t, _, _, j, x, y, _, c in s.eat]
        s.ready = next(t + F + .04 for t, _, F, _, _, c in s.fly if c >= 1000); s.finale(); s.n = int(round(s.t_end * FPS)); s.prep()

    def finale(s):
        """После босса: доехал до круга, вцепился, втянул его, как лапшу, и съел экран."""
        i = s.nrec - 1; P = s.rec[:, 0]
        s.grab = i / FPS; s.gi = i; s.pull = .50; s.leap = s.grab + s.pull + .10; s.t_end = s.leap + .40; s.at = P[i].copy(); s.ga = math.atan2(P[i, 1] - CY, P[i, 0] - CX)

    def prep(s):
        n = s.n; T = np.arange(n) / FPS; s.hp = np.array([s.rec[i, 0] if i < s.gi else s.at for i in range(n)]); s.bite = np.zeros(n); s.swell = np.zeros(n); s.shown = np.full(n, START); s.bump = np.zeros(n)
        for a, (t, j, F, _, _, c) in enumerate(s.fly):
            boss = s.num[j] == BOSS; q = (t + F * .72, t + F + .03, t + F + (.07 if not boss else .09), t + F + (.20 if not boss else .22)); near = a + 1 < len(s.fly) and s.fly[a + 1][0] - t - F < .14      # следом летит ещё один — рот ждёт его открытым
            if not near: s.bite = np.maximum(s.bite, np.interp(T, q, (0, 1, 1, 0)))
            s.swell = np.maximum(s.swell, np.interp(T, (t, t + F * .6, t + F + .10, t + F + .34), (0, .55, 1, 0)) * (2.2 if boss else 1)); s.shown[T >= t + F + .04] = c; s.bump = np.maximum(s.bump, np.where(T >= t + F + .04, np.exp(-(T - t - F - .04) / .09), 0))
            if boss:
                for d in (.30, .55): s.bite = np.maximum(s.bite, np.interp(T, (t + F + d, t + F + d + .07, t + F + d + .10, t + F + d + .20), (0, .9, .9, 0)))
        g = s.grab
        for d in np.arange(0, s.pull - .05, .125): s.bite = np.maximum(s.bite, np.interp(T, (g - .04, g + d, g + d + .05, g + d + .07, g + d + .125, g + s.pull + .03), (0, .30, .72, .72, .30, 0)))
        s.bite = np.where(T > s.leap - .03, s.bite * np.clip(1 - (T - s.leap + .03) / .10, 0, 1), s.bite); v = np.zeros((n, 2)); s.lid = np.full(n, .20); alive = s.rec[:, :, 2] > 0; cur = START
        for i in range(n):                                                     # смотрит на ближайшего, кого можно съесть; набрал тысячу — на босса
            k = min(i, s.nrec - 1); cur = max(START, s.shown[i]); ok = alive[k] & (s.num < cur); ok[0] = False
            if ok.any() and i < s.gi: d = s.rec[k, :, :2] - s.hp[i, :2]; q = np.hypot(*d.T); q[~ok] = 1e9; j = int(np.argmin(q)); v[i] = d[j] / max(q[j], 1)
            elif s.gi <= i < s.leap * FPS: v[i] = (math.cos(s.ga), math.sin(s.ga))
        w = np.ones(9) / 9; s.look = np.stack([np.convolve(np.pad(v[:, c], 4, "edge"), w, "valid") for c in (0, 1)], 1); s.ouch = np.zeros(n)
        for t, k, _, j, *_ in s.ev[s.ev[:, 1] == 1]: s.ouch = np.maximum(s.ouch, np.interp(T, (t - .001, t, t + .06, t + .20), (0, 1, 1, 0)))
        s.lid = np.clip(.18 + .55 * s.ouch + .25 * s.bite, 0, .8); s.show = s.shown.astype(int); s.flash = {}
        for t, k, _, j, x, y, vn, _ in s.ev[s.ev[:, 1] == 1]: s.flash.setdefault(int(j), []).append(t)

    def frame(s, i):
        t = i / FPS; f = np.zeros((H, W, 3), np.float32); k = min(i, s.nrec - 1); q = s.rec[k]; g = s.grab
        if t < g: arc(f, CX, CY, R, 5.0, -math.pi / 2 - math.pi * ease(t / .24), 2 * math.pi * ease(t / .24) + 1e-3, 1.0)
        on = np.where(q[1:, 2] > 0)[0] + 1; on = on[np.argsort(-q[on, 2])]; u = np.clip((t - s.pop[on]) / .20, 0, 1); grow = 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2; rr = q[on, 2] * grow; C = s.col[on].copy(); v = rr > 1
        for a, j in enumerate(on):
            b = max((math.exp(-(t - e) / .07) for e in s.flash.get(int(j), ()) if 0 <= t - e < .3), default=0); C[a] += (255 - C[a]) * .30 * b
        B.splat(f, q[on, 0][v], q[on, 1][v], rr[v], C[v])
        for a, r in zip(np.where(v)[0], rr[v]):
            j = on[a]
            if s.num[j] == BOSS: ball(f, BOSS, q[j, 0], q[j, 1], r, C[a])
            else: put(f, int(s.num[j]), q[j, 0], q[j, 1] + r * .04, r)
        x, y, r = s.hp[i]; r *= (1 + 2.2 * (min(1, t / .16) - 1) ** 3 + 1.2 * (min(1, t / .16) - 1) ** 2); r *= 1 + .075 * s.swell[i]; top, low = [], []; f += s.hud.bg; s.hud.count(f, int(s.show[i]), s.bump[i])
        for t0, j, F, d, rj, _ in s.fly:
            if t0 + 1e-6 < t < t0 + F + .09: p = min(1, (t - t0) / F); e = 1 - (1 - p) ** 2; z = max(0, 1 - max(0, t - t0 - F) / .09) ** .8; (top if p < .55 else low).append((x + d[0] * (1 - e), y + d[1] * (1 - e), (rj + (min(rj * .9, r * .52) - rj) * p) * z, j))      # влетел и уменьшается в глотке
        def gulp(dst, L):
            for a, b, c, j in L: ball(dst, int(s.num[j]), a, b, c, s.col[j])
        if g + s.pull - .03 < t <= s.leap + .02: r *= 1 - .085 * math.sin(math.pi * min(1, (t - g - s.pull + .03) / .15))      # присел перед прыжком
        if t > s.leap: p = min(1, (t - s.leap) / .42); r *= 1 + 10.5 * p ** 2.6; y += (540 - y) * p; x += (CX - 160 - x) * p
        n = int(s.show[i]); inside = lambda dst: (put(dst, n, x, y + r * .03, r * (1 + .16 * s.bump[i]), 1.0 if t < s.leap else max(0.0, 1 - (t - s.leap) / .25), (1.02 if n > 999 else 1.0 if n > 99 else .88) * (1 + .35 * min(1, max(0, t - s.leap) / .3)), .60), gulp(dst, low)); s.draw(f, x, y, r, i, inside, t); gulp(f, top); s.aim(f, t, k, x, y, r)
        return f

    def draw(s, f, x, y, r, i, inside, t):
        if r > 2 and r < 420: beast(f, x, y, r, float(s.bite[i]), tuple(s.look[i]), float(s.lid[i]), 1.0, 0.0, inside, mid=(lambda dst: s.noodle(dst, t, i)) if s.grab <= t < s.grab + s.pull else None)
        elif r >= 420:                                                         # зверь шире кадра: рисуем только видимое
            Z = r / (MA.MR + 4); pit(f, x, y, r * .93); inside(f); im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); MA.body(im, 1, (x, y), Z, (OPEN + (SHUT - OPEN) * float(s.bite[i])) * Z, (), 0.0); MA.eyes(im, 1, (x, y), Z, tuple(s.look[i]), .1, 1.0, 0.0, 0.0); B.over(f, B.premul(im), 0, 0); p = min(1, max(0, (t - s.leap - .20) / .22)); f *= 1 - p

    def aim(s, f, t, k, x, y, r):
        """Прицел-кольцо: в начале садится на крошечного героя, на тысяче — на босса."""
        if .10 < t < 1.55: p = 1 - (1 - min(1, (t - .10) / .42)) ** 3; arc(f, x, y, r * 1.32 + 10 + 170 * (1 - p) + 3 * math.sin(12 * t), 5.0, 0.0, 6.2832, min(1, (t - .10) / .15) * min(1, (1.55 - t) / .25), tuple(float(c) for c in B.YELLOW))
        u = t - s.ready
        if 0 <= u and t < s.tb: q = s.rec[k, s.N - 1]; p = 1 - (1 - min(1, u / .26)) ** 3; arc(f, q[0], q[1], q[2] + 9 + 230 * (1 - p), 7.0, 0.0, 6.2832, min(1, u / .08), tuple(float(c) for c in B.YELLOW))

    def noodle(s, f, t, i):
        """Втягивает круг, как лапшу: линия плавно сходит с круга в рот, хвост бежит по кругу и вьётся."""
        if not hasattr(s, "path"):
            d = .42; a = s.ga + np.linspace(0, 2 * math.pi - d, 420); q = R + 2.5; A = np.c_[CX + q * np.cos(a), CY + q * np.sin(a)]; r = s.hp[-1, 2]; m = np.array(s.at[:2]); u = np.array([math.cos(s.ga), math.sin(s.ga)]); p0, p1, p2 = A[-1], np.array([CX, CY]) + u * (q - 14), m + u * r * .50; v = np.linspace(0, 1, 40)[1:, None]; P = np.r_[A, (1 - v) ** 2 * p0 + 2 * v * (1 - v) * p1 + v ** 2 * p2]; l = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s.len = np.arange(0, l[-1], 5.0); s.path = np.stack([np.interp(s.len, l, P[:, c]) for c in (0, 1)], 1); n = np.gradient(s.path, axis=0); s.nor = np.c_[-n[:, 1], n[:, 0]] / np.hypot(*n.T)[:, None]
        p = ((t - s.grab) / s.pull) ** 1.5; L = s.len[-1]; s0 = p * L; k = s.len >= s0; w = np.exp(-(s.len - s0) / 150) * 20 * min(1, (t - s.grab) / .10) * np.sin((s.len - s0) / 38 - 34 * t); Q = (s.path + s.nor * w[:, None])[k]
        if len(Q) < 2: return
        im = Image.new("RGBA", (2 * 1080, 2 * H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = [((x - 700) * 2, y * 2) for x, y in Q]; d.line(q, fill=(255, 255, 255, 255), width=11, joint="curve"); [d.ellipse((x - 5.5, y - 5.5, x + 5.5, y + 5.5), fill=(255, 255, 255, 255)) for x, y in (q[0], q[-1])]; B.over(f, B.premul(im, (1080, H)), 700, 0)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); t0 = time.time(); c = sys.argv[1]
    if c == "seek": score((1, (), 1.0)); seek(*map(int, sys.argv[2:]))
    if c == "seed": save(*BEST)
    if c == "sheet": from s4_kit import sheet; S = Scene(); print("длина", round(S.n / FPS, 2), "босс", round(S.tb, 2), "круг", round(S.grab, 2)); sheet(S, [float(v) for v in sys.argv[2:]] or np.linspace(0.05, S.n / FPS - .05, 20), OUT / "s02_sheet.jpg")
    if c == "check": S = Scene(); X = np.where(S.rec[:, :, 2:] > 0, S.rec[:, :, :2], np.nan); d = np.hypot(*np.moveaxis(np.diff(X, axis=0), 2, 0)); print("наибольший сдвиг за кадр", round(float(np.nanmax(d)), 1), "| каждое число прибавлено ровно:", all(a + b == c for a, b, c in zip(np.r_[START, S.eat[:-1, 7]], S.eat[:, 6], S.eat[:, 7])), "| ел только меньших:", all(S.eat[:, 6] < np.r_[START, S.eat[:-1, 7]]), "| длина", round(S.n / FPS, 2))
    if c == "render": S = Scene(); B.render(S, OUT / "s02_master.mp4", S.n); print("кадров", S.n)
    print(c, round(time.time() - t0, 1), "с")
