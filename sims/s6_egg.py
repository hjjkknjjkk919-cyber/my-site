"""s2d06, сцена 2: дракониха сыплет монеты в своё яйцо. Сколько монет влезет, пока скорлупа не лопнет и малыш не вылупится?
Откуда: «Piggy Bank» (Satisfying Physics, dcLT3myk7UY, 0:27–0:54, 110 тыс. за сутки). Своё: вместо копилки яйцо из янтарной чешуи, монеты сыплет дракон из сцены 1,
монеты настоящие (катятся, видно по квадратной дырке), трещины идут по осколкам, на которые яйцо потом и разлетается, внутри малыш.
python3 s6_egg.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
from functools import lru_cache
import numpy as np
from numba import njit
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
import dragon_hd as HD
import real
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, H, OUT, RED, W, WHITE, YELLOW, near, stamp, Fast, Rec, main, ease
from s4_fast import disc

SPEC = dict(tag="s6_egg", ref="«Piggy Bank» (Satisfying Physics, dcLT3myk7UY), 0:27–0:54")
TAU = 2 * math.pi; G = 2400.0; SUB = 10
RC = 12.4                                                                      # монета
EX, EY, EA, EB = 1205.0, 655.0, 246.0, 304.0; PX, PY = EX, EY + EB             # яйцо: середина, полуширина, полувысота; точка, на которой оно качается
C2 = (1205.0, 419.0); R2 = 622.0; PH2, L2, W2 = -100.0, 2700.0, 42.0           # тело драконихи под яйцом: часть большого круга
HOLE = 96.0; WT = 4.0                                                          # полширины отверстия сверху, полтолщины скорлупы
GX, GY, GS = 900, 300, 2.0; GW, GH = 306, 372                                  # поле расстояний до скорлупы: начало, шаг, размер
STAGE = ((.27, .55), (.52, .80), (.75, 1.05), (.91, 1.45))                     # трещины: какая доля монет, как сильно яйцо вздрагивает
MOUTH = np.array([1116.0, 256.0]); AIM = np.array([math.cos(math.radians(32)), math.sin(math.radians(32))])      # край нижней челюсти и куда смотрит пасть
BX, BY, BR = 1215.0, 560.0, 78.0                                               # голова малыша, когда выбрался


def egg(phi): phi = np.asarray(phi, float); s = np.sin(phi); return EX + EA * np.cos(phi) * (1 + .14 * s), EY + EB * s


def shell_line(cup=False):
    """Скорлупа ломаной: целая (сверху отверстие) или нижняя чаша после разлома."""
    p = np.linspace(-math.pi / 2, 3 * math.pi / 2, 1441); x, y = egg(p)
    if not cup: k = ~((np.abs(x - EX) < HOLE) & (y < EY)); return np.c_[x, y][k]
    k = y > np.where(x > EX, CUP[1], CUP[0]); return np.c_[x, y][k]


CUP = (668.0, 640.0)                                                           # докуда остаётся чаша слева и справа


@njit(cache=True)
def field(L, gx, gy, gs, w, h):
    """Расстояние от каждого узла сетки до ломаной."""
    D = np.empty((h, w))
    for j in range(h):
        for i in range(w):
            x, y = gx + i * gs, gy + j * gs; b = 1e18
            for k in range(len(L) - 1):
                ax, ay = L[k, 0], L[k, 1]; dx, dy = L[k + 1, 0] - ax, L[k + 1, 1] - ay; m = dx * dx + dy * dy
                if m > 400: continue
                t = ((x - ax) * dx + (y - ay) * dy) / m; t = 0.0 if t < 0 else 1.0 if t > 1 else t; u, v = x - ax - t * dx, y - ay - t * dy; b = min(b, u * u + v * v)
            D[j, i] = math.sqrt(b)
    return D


@njit(cache=True)
def walls(P, R, on, n, D, gx, gy, gs, wt, px, py, th, om, hy, vy, cx, cy, RI, phi, Hp, L, bx, by, br, bvx, bvy, bvr, K, Nn, Sv, F, h, mxp):
    """Скорлупа (качается вокруг нижней точки), спина драконихи, голова малыша."""
    c, s = math.cos(th), math.sin(th); gh, gw = D.shape
    for i in range(n):
        if not on[i]: continue
        r = R[i]; dx, dy = P[i, 0] - px, P[i, 1] - py - hy; u, v = (dx * c + dy * s + px - gx) / gs, (-dx * s + dy * c + py - gy) / gs
        if 0 <= u < gw - 1.001 and 0 <= v < gh - 1.001:
            a, b = int(u), int(v); fu, fv = u - a, v - b; d00, d10, d01, d11 = D[b, a], D[b, a + 1], D[b + 1, a], D[b + 1, a + 1]; d = (d00 * (1 - fu) + d10 * fu) * (1 - fv) + (d01 * (1 - fu) + d11 * fu) * fv
            if d < r + wt:
                nx, ny = (d10 - d00) * (1 - fv) + (d11 - d01) * fv, (d01 - d00) * (1 - fu) + (d11 - d10) * fu; q = math.hypot(nx, ny) + 1e-9; nx, ny = nx / q, ny / q; nx, ny = nx * c - ny * s, nx * s + ny * c; m = min(mxp, r + wt - d); P[i, 0] += nx * m; P[i, 1] += ny * m; F[i] += m / h; K[i] = 1; Nn[i, 0], Nn[i, 1] = nx, ny; Sv[i, 0], Sv[i, 1] = -dy * om, dx * om + vy
        dx, dy = P[i, 0] - cx, P[i, 1] - cy; q = math.hypot(dx, dy); g = RI - q
        if g < 130 and q > 60:
            d = ((math.atan2(dy, dx) - phi) % (2 * math.pi)) * RI
            if d < L:
                k = int(d / 4); a, b = Hp[k], Hp[min(k + 1, len(Hp) - 1)]; need = r + a + (b - a) * (d / 4 - k)
                if g < need: m = min(mxp, need - g); nx, ny = -dx / q, -dy / q; P[i, 0] += nx * m; P[i, 1] += ny * m; F[i] += m / h; K[i] = 2; Nn[i, 0], Nn[i, 1] = nx, ny; Sv[i, 0] = Sv[i, 1] = 0.0
        if br > 1:
            dx, dy = P[i, 0] - bx, P[i, 1] - by; q = math.hypot(dx, dy) + 1e-9
            if q < br + r: m = min(mxp, br + r - q); nx, ny = dx / q, dy / q; P[i, 0] += nx * m; P[i, 1] += ny * m; F[i] += m / h; K[i] = 4; Nn[i, 0], Nn[i, 1] = nx, ny; Sv[i, 0], Sv[i, 1] = bvx + nx * bvr, bvy + ny * bvr


@njit(cache=True)
def step(P, V, A, O, R, on, st, n, h, G, its, e, mu, D, gx, gy, gs, wt, px, py, th, om, hy, vy, cx, cy, RI, phi, Hp, L, baby, hits, nh, t):
    """Один подшаг честной физики (real.py) + вращение монет: катится по стенке — крутится, лежит в куче — почти нет."""
    U, Q, K, N, S, F = np.zeros((n, 2)), np.zeros((n, 2)), np.zeros(n, np.int64), np.zeros((n, 2)), np.zeros((n, 2)), np.zeros(n); real.fall(P, V, U, Q, on, n, G, h); I, J, rm = near(P, R, on, n, .06); X = np.zeros(len(I))
    for _ in range(its):
        real.part(P, R, I, J, X, .9, .35 * rm); walls(P, R, on, n, D, gx, gy, gs, wt, px, py, th, om, hy, vy, cx, cy, RI, phi, Hp, L, baby[0], baby[1], baby[2], baby[3], baby[4], baby[5], K, N, S, F, h, 5.0)
    real.tempo(P, V, Q, on, n, h, 2600.0); nh = real.knock(P, V, U, R, I, J, X, e, 26.0, .10, hits, nh, t, 60.0); nh = real.bounce(P, V, U, on, st, n, N, S, K, F, e, 26.0, mu, hits, nh, t, 60.0); T = np.zeros(n, np.int64)
    for m in range(len(I)):
        if X[m] > 0: T[I[m]] += 1; T[J[m]] += 1
    for i in range(n):
        if not on[i]: continue
        if K[i]: w = ((V[i, 0] - S[i, 0]) * -N[i, 1] + (V[i, 1] - S[i, 1]) * N[i, 0]) / R[i]; O[i] += (w - O[i]) * min(1.0, 30 * h)
        if T[i]: O[i] -= O[i] * min(1.0, 5.0 * T[i] * h)
        A[i] += O[i] * h
    return nh


def body():
    """Дракониха-гнездо: часть большого круга; высота спины через каждые 4 точки."""
    D = HD.Dragon(C2, R2, PH2, L2, W2, 2.2); X = np.arange(0, L2 + 8, 4.0); return D, np.maximum(D.top(X), 0)


def plan(N, t1):
    """Когда вылетает каждая монета: первые по одной, дальше поток всё гуще."""
    k = np.array([[-.24, 1], [.60, 2], [1.2, 4], [1.9, 8], [2.8, 16], [4.1, 36], [5.9, 80], [8.0, 144], [10.2, 222], [12.4, 304], [14.9, 400]]); k[:, 0] = np.where(k[:, 0] > 0, k[:, 0] * t1 / 14.9, k[:, 0]); k[:, 1] = 1 + (k[:, 1] - 1) * (N - 1) / 399; f = PchipInterpolator(k[:, 0], k[:, 1]); t = np.linspace(k[0, 0], k[-1, 0], 40000); return np.interp(np.arange(1, N + 1), f(t), t)


def sim(seed=5, N=388, t1=14.6, r=RC, tail=2.36, save=1):
    rg = np.random.default_rng(int(seed)); N = int(N); ts = plan(N, t1); M = N + 60; ts = np.r_[ts, ts[-1] + np.arange(1, 61) * .018]; h = 1 / FPS / SUB; P, V = np.zeros((M, 2)), np.zeros((M, 2)); A, O = rg.uniform(0, TAU, M), np.zeros(M); R = np.full(M, float(r)); on = np.zeros(M, np.bool_); st = np.zeros(M, np.int64); hits = np.zeros((600000, 6)); nh = 0; mu = np.array([0, .16, .22, 0, .10]); D0, Hp = body(); Hp = Hp.astype(float)
    F0, F1 = field(shell_line(), GX, GY, GS, GW, GH), field(shell_line(True), GX, GY, GS, GW, GH); D = F0; n = 0; inn = np.zeros(M, np.bool_); th = om = hy = vy = 0.0; rec = Rec(); full = math.inf; done = 0; kicks = []; j = 0; baby = np.zeros(6); f = 0; t = -.24; fi = -int(.24 * FPS) - 1; tb = math.inf; first = np.zeros(M); level = []
    while True:
        fi += 1; t = fi / FPS
        if t > tb + tail or t > 22: break
        for sb in range(SUB):
            u = t + sb * h
            while n < M and ts[n] <= u and u < tb - .05:                          # из пасти: по нижней челюсти наружу
                q = np.array([-AIM[1], AIM[0]]); gap = ts[n] - ts[n - 1] if n else 9.0; v = float(np.interp(gap, [.03, .12, .5], [640, 520, 430])); lane = r + 3 + (n % 2) * (2 * r + 2) * min(1.0, max(0.0, (.085 - gap) / .03)); P[n] = MOUTH + AIM * v * (u - ts[n]) - q * lane + (0, G * (u - ts[n]) ** 2 / 2); V[n] = AIM * v + (0, G * (u - ts[n])) + rg.normal(0, 5, 2); O[n] = rg.uniform(4, 11) * rg.choice([-1, 1]); on[n] = True; n += 1
            a = -(TAU * 5.2) ** 2 * th - 9.0 * om; om += a * h; th += om * h; a = -(TAU * 6.0) ** 2 * hy - 12.0 * vy; vy += a * h; hy = hy + vy * h
            if hy > 0: hy, vy = 0.0, -abs(vy) * .3
            if u >= tb:
                s = min(1.0, max(0.0, (u - tb - .10) / .95)); e = s * s * (3 - 2 * s); de = 6 * s * (1 - s) / .95; y0 = EY + EB - 70; baby[:] = (BX, y0 + (BY - y0) * e, BR * min(1.0, 1.7 * e), 0.0, (BY - y0) * de, BR * 1.7 * de if 1.7 * e < 1 else 0.0)
            nh = step(P, V, A, O, R, on, st, n, h, G, 5, .34, mu, D, GX, GY, GS, WT, PX, PY, th, om, hy, vy, *C2, R2, math.radians(PH2), Hp, L2, baby, hits, nh, u)
            k = on[:n] & ~inn[:n] & (P[:n, 1] > EY - EB + 26) & (((P[:n, 0] - EX) / EA) ** 2 + ((P[:n, 1] - EY) / EB) ** 2 < 1.02); first[:n][k] = u; inn[:n] |= k
        c = int(inn.sum()); on[:n] &= P[:n, 1] < 1130
        if j < len(STAGE) and c >= STAGE[j][0] * N: kicks.append((t, j)); s = STAGE[j][1]; om += (1 if j % 2 else -1) * s * 1.55; vy -= 95 * s; j += 1
        if tb == math.inf and c >= N: tb = t; D = F1; vy -= 230; d = P[:n] - (EX, EY + 60); q = np.hypot(*d.T)[:, None]; V[:n] += d / np.maximum(q, 40) * np.where(P[:n, 1:2] < 690, 330, 40) * rg.uniform(.6, 1.3, (n, 1)); V[:n, 1] -= np.where(P[:n, 1] < 640, 120, 0)
        if fi >= 0: rec.shot(P[:n], R[:n], on[:n], cnt=min(c, N) if tb == math.inf else N, th=th, hy=hy, bx=baby[0], by=baby[1], br=baby[2]); rec.F[-1] = rec.F[-1]; level.append(A[np.where(on[:n])[0]].astype(np.float32))
    if tb == math.inf: print("НЕ ЛОПНУЛО: в яйце", int(inn.sum()), "из", n, "мимо", int((on[:n] & ~inn[:n]).sum()), "упало за кадр", int((~on[:n]).sum())); tb = t - 1
    print(f"монет {N}, лопнуло в {tb:.2f} с, всего {len(rec.rows) / FPS:.2f} с, мимо до разлома {int((on[:n] & ~inn[:n]).sum())}, ударов {nh}; трещины {[(round(a, 2)) for a, _ in kicks]}; верх кучи перед разломом", end=" "); i = int(tb * FPS) - 2; q = rec.F[i][0]; k = np.abs(q[:, 0] - EX) < 60; s = np.sort(q[k & (q[:, 1] > EY - EB), 1]); print(round(float(s[:3].mean())) if len(s) else None, "верх яйца", EY - EB)
    if save: rec.save(2, A=np.concatenate(level), tb=tb, kicks=np.array(kicks), ts=ts[:n], first=first[:n], hits=hits[:nh].astype(np.float32), N=N)
    return rec, tb


# ── рисунок ──────────────────────────────────────────────────────────────
K = 2; SX, SY = int(EX - EA - 40), int(EY - EB - 30); SW, SH = int(2 * EA + 80), int(2 * EB + 60)                    # картинка яйца: вдвое крупнее, место в кадре
DEEP, MID, LITE, GOLD, INK = HD.c_(4, 34, 58), HD.c_(16, 122, 152), HD.c_(132, 246, 238), HD.c_(255, 210, 96), HD.c_(4, 14, 30)


def noise(shape, s, seed): q = gaussian_filter(np.random.default_rng(seed).normal(size=shape).astype(np.float32), s); return q / q.std()


@lru_cache(1)
def shell():
    """Яйцо один раз, вдвое крупнее: зад (тёмная внутренность), стекло спереди, та же скорлупа непрозрачной (для осколков), номера осколков, расстояние до трещины."""
    y, x = np.mgrid[0:SH * K, 0:SW * K].astype(np.float32); x = SX + (x + .5) / K; y = SY + (y + .5) / K; s = np.clip((y - EY) / EB, -.9999, .9999); c = np.sqrt(1 - s * s); hw = EA * c * (1 + .14 * s); dx = x - EX; q = np.clip(dx / np.maximum(hw, 1e-3), -1, 1); z = np.sqrt(np.maximum(1e-4, 1 - q * q))
    from scipy.ndimage import distance_transform_edt as edt
    m = (np.abs(dx) < hw) & (np.abs(y - EY) < EB); sd = np.where(m, edt(m), -edt(~m)) / K; dhw = EA * (-s / np.maximum(c, .05) * (1 + .14 * s) + c * .14) / EB; nx, ny = q, -dhw * z * .9; nz = z; n = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2); nx, ny, nz = nx / n, ny / n, nz / n
    e, wj, sh, idn = HD.scaly(-(np.arcsin(s) * EB * .92), np.arcsin(q) * EA * .82, 46.0, 40.0)                                 # чешуя остриём вниз, к краям сужается
    r = np.exp(-(e / .075) ** 2); tx, ty = nx + wj * .30 * z, ny - (-.20 + .9 * r) * .5; tz = np.sqrt(np.maximum(.05, 1 - tx ** 2 - ty ** 2)); n = np.sqrt(tx ** 2 + ty ** 2 + tz ** 2); tx, ty, tz = tx / n, ty / n, tz / n; L, Hh = np.array([-.52, -.64, .57]), np.array([-.29, -.36, .886]); D = np.clip(tx * L[0] + ty * L[1] + tz * L[2], 0, 1); SP = np.clip(tx * Hh[0] + ty * Hh[1] + tz * Hh[2], 0, 1) ** 30; RIM = (1 - nz) ** 2 * np.clip(nx * .7 + ny * .5, 0, 1)
    tone = (1 + .30 * (idn - .5))[..., None]; u = np.clip(.5 + .5 * (nx * -.5 + ny * -.62) + .12, 0, 1)[..., None]; C = (DEEP + (MID - DEEP) * np.clip(u * 1.7, 0, 1) + (LITE - MID) * np.clip(u - .62, 0, 1) * 1.1) * tone * (.42 + .95 * D[..., None]) * (1 - .45 * sh[..., None]); g = (r * .85)[..., None]; C = C * (1 - g) + GOLD * (.45 + .85 * D[..., None]) * g; C = C + SP[..., None] * .55 + RIM[..., None] * HD.c_(255, 170, 90) * .9
    ed = np.clip(sd + .5, 0, 1); fres = np.clip((1 - nz) ** 1.25, 0, 1); hy = EY - EB * .8931; el = np.sqrt(np.maximum(0, 1 - (dx / (HOLE + 6)) ** 2)); zig = 7 * np.abs(((np.degrees(np.arctan2(dx, 40)) / 17) % 1) * 2 - 1) - 3; inn = np.abs(dx) < HOLE + 5; front = np.where(inn, np.clip((y - (hy + 17 * el + zig)) * K + .5, 0, 1), np.clip((y - hy) * K + 6, 0, 1)); back = np.where(inn, np.clip((y - (hy - 13 * el - zig * .6)) * K + .5, 0, 1), np.clip((y - hy) * K + 6, 0, 1))
    # осколки: ближайший центр в искривлённых координатах — края рваные
    rg = np.random.default_rng(11); P = [(EX + a * EA, EY + b * EB) for a, b in ((-.52, -.60), (-.05, -.70), (.45, -.62), (-.80, -.28), (-.36, -.27), (.10, -.34), (.55, -.22), (.86, -.20), (-.62, .02), (-.12, -.02), (.34, .06), (.78, .12), (-.86, .30), (-.40, .36), (.02, .34), (.46, .40), (.84, .46), (-.60, .66), (-.10, .70), (.36, .74))]
    tri = lambda q: 2 * np.abs((q * .5) % 2 - 1) - 1; X = x + 9 * noise(x.shape, 17 * K, 1) + 5.5 * tri(noise(x.shape, 9 * K, 2) * 1.6); Y = y + 9 * noise(x.shape, 17 * K, 3) + 5.5 * tri(noise(x.shape, 9 * K, 4) * 1.6); Q = np.stack([np.hypot(X - a, Y - b) for a, b in P]).astype(np.float32); o = np.argpartition(Q, 1, 0)[:2]; d1, d2 = np.take_along_axis(Q, o[:1], 0)[0], np.take_along_axis(Q, o[1:2], 0)[0]; lab = np.where(d1 <= d2, o[0], o[1]); lab2 = np.where(d1 <= d2, o[1], o[0]); crk = np.abs(d2 - d1) * .5
    rgba = lambda c, a: np.dstack([np.clip(c, 0, 1.25) * a[..., None], a]).astype(np.float32)
    ink = lambda w, k=1.0: np.clip(1 - np.abs(sd - 0) / w, 0, 1) * k
    bk = (DEEP * .55 + (MID * .62 - DEEP * .55) * np.clip(fres * 1.5, 0, 1)[..., None]) * (1 - .35 * r[..., None]) * (.75 + .5 * u); B0_ = rgba(bk, ed * back)
    al = np.clip(.045 + .93 * fres ** 1.15 + r * (.10 + .55 * fres), 0, .95); hl = np.exp(-(((x - EX + EA * .47) * .82 + (y - EY + EB * .42) * .30) / 17) ** 2 - ((-(x - EX + EA * .47) * .34 + (y - EY + EB * .42) * .94) / 78) ** 2) * .55 + np.exp(-(((x - EX + EA * .30) ** 2 + (y - EY + EB * .72) ** 2) / 13 ** 2)) * .38; F0_ = rgba(C, al * ed * front); F0_[..., :3] += (hl * ed * front)[..., None]; F0_[..., 3] = np.minimum(1, F0_[..., 3] + hl * .5 * ed * front)
    ol = np.clip((sd + 5.0) * K, 0, 1) * np.clip((2.0 - sd) * K, 0, 1) * front; gl = np.clip((sd + 1.6) * K, 0, 1) * np.clip((3.4 - sd) * K, 0, 1) * front; lip = np.where(inn & m, np.exp(-((y - (hy + 17 * el + zig) - 2.6) / 2.4) ** 2), 0) * front
    for v, c, a in ((F0_, INK, ol), (F0_, GOLD * (.55 + .6 * D[..., None]), gl), (F0_, GOLD * 1.05, lip)): v[..., :3] = v[..., :3] * (1 - a[..., None]) + np.broadcast_to(c, v[..., :3].shape) * a[..., None]; v[..., 3] = v[..., 3] * (1 - a) + a
    lip = np.where(inn & m, np.exp(-((y - (hy - 13 * el - zig * .6) - 2.4) / 2.4) ** 2), 0) * back; B0_[..., :3] = B0_[..., :3] * (1 - lip[..., None]) + GOLD * .55 * lip[..., None]; B0_[..., 3] = np.maximum(B0_[..., 3], lip); return dict(back=B0_, front=F0_, solid=rgba(C * 1.08, ed * front), lab=lab, lab2=lab2, crk=crk, m=m, P=np.array(P), x=x, y=y, fres=fres)


CUPS = (8, 11, 12, 13, 14, 15, 16, 17, 18, 19)                                        # осколки, что остаются чашей
IMP = ((130, -60), (-150, -30), (40, -190), (-40, 60))                          # откуда бегут трещины (от середины яйца)


@njit(cache=True)
def coins(b, X, Y, R, A, T, flat, S, x0, y0):
    """Монета: ободок с фаской, квадратная дырка крутится, четыре знака вокруг, блик ходит по мере поворота. b — кадр 0…255 (flat) или слой RGBA 0…1 крупностью S."""
    HH, WW = b.shape[:2]; q255 = 255.0 if flat else 1.0
    for i in range(len(X)):
        cx, cy, r = (X[i] - x0) * S, (Y[i] - y0) * S, R[i] * S; c, s = math.cos(A[i]), math.sin(A[i]); band = .75 * math.sin(A[i] * 2 + T[i] * 40); tn = .90 + .16 * T[i]
        for y in range(max(0, int(cy - r - 1)), min(HH, int(cy + r + 2))):
            for x in range(max(0, int(cx - r - 1)), min(WW, int(cx + r + 2))):
                u, v = (x + .5 - cx) / r, (y + .5 - cy) / r; d = math.hypot(u, v); a = (1 - d) * r + .5
                if a <= 0: continue
                a = min(a, 1.0); l = -(u * .58 + v * .72) / (d + 1e-6)
                if d > .90: g = .34 + .16 * l; w = 0.0
                elif d > .77: g = .92 + .50 * l; w = max(0.0, l - .55) * .9
                elif d > .68: g = .72 - .42 * l; w = 0.0
                else:
                    g = .98 + .10 * (-(u * .58 + v * .72)); p, q = u * c + v * s, -u * s + v * c; m = max(abs(p), abs(q)); w = .55 * math.exp(-((u * .62 + v * .55 - band) / .17) ** 2)
                    if m < .19: g = .20 + .12 * (v + .2); w = 0.0
                    elif m < .285: sd = (-(p if abs(p) > abs(q) else 0) * (c * .58 + s * .72) - (q if abs(q) >= abs(p) else 0) * (-s * .58 + c * .72)) / m; g = 1.0 + .42 * sd; w = max(0.0, sd - .5) * .5
                    elif (abs(p) < .10 and .37 < abs(q) < .60) or (abs(q) < .10 and .37 < abs(p) < .60): g *= .66
                g *= tn; cr, cg, cb = min(1.0, 1.02 * g + w), min(1.0, (.76 * g - .03) * (.80 + .20 * min(1.0, g)) + w * .95), min(1.0, max(.02, .28 * g - .10) + w * .75)
                b[y, x, 0] += (cr * q255 - b[y, x, 0]) * a; b[y, x, 1] += (cg * q255 - b[y, x, 1]) * a; b[y, x, 2] += (cb * q255 - b[y, x, 2]) * a
                if not flat: b[y, x, 3] += (1 - b[y, x, 3]) * a


@njit(cache=True)
def shade(f, X, Y, R, a):
    """Мягкая тень под монетами и яйцом: темнит то, что позади."""
    for i in range(len(X)):
        r = R[i]
        for y in range(max(0, int(Y[i] - r - 1)), min(f.shape[0], int(Y[i] + r + 2))):
            for x in range(max(0, int(X[i] - r - 1)), min(f.shape[1], int(X[i] + r + 2))):
                d = math.hypot(x + .5 - X[i], y + .5 - Y[i]) / r
                if d < 1: k = 1 - a * (1 - d) ** .8; f[y, x, 0] *= k; f[y, x, 1] *= k; f[y, x, 2] *= k


@njit(cache=True)
def glaze(dst, F, S, L, L2_, crk, X, Y, keep, imp, rad, w, th, hy, px, py, sx, sy, k, mode):
    """Стекло яйца в кадр: поворот вокруг нижней точки, трещины там, куда добежал фронт. mode 0 — зад, 1 — стекло. keep[номер] — кусок ещё на месте."""
    h, W_ = F.shape[:2]; c, s = math.cos(th), math.sin(th); H_, V_ = dst.shape[:2]
    for y in range(max(0, sy - 30), min(H_, sy + h // k + 30)):
        for x in range(max(0, sx - 30), min(V_, sx + W_ // k + 30)):
            dx, dy = x + .5 - px, y + .5 - py - hy; u, v = (dx * c + dy * s + px - sx) * k - .5, (-dx * s + dy * c + py - sy) * k - .5
            r = g = b = a = 0.0; n = 0
            for jj in (-.5, .5):
                for ii in (-.5, .5):
                    i, j = int(math.floor(u + ii + .5)), int(math.floor(v + jj + .5))
                    if i < 0 or j < 0 or i >= W_ or j >= h or not keep[L[j, i]]: continue
                    q0, q1, q2, q3 = F[j, i, 0], F[j, i, 1], F[j, i, 2], F[j, i, 3]
                    if mode:
                        e = 0.0
                        for m in range(len(imp)):
                            if rad[m] > 0: e = max(e, min(1.0, max(0.0, (rad[m] - math.hypot(X[j, i] - imp[m, 0], Y[j, i] - imp[m, 1])) / 26)))
                        if e > 0 and q3 > 0:
                            t = crk[j, i] / (w * (.35 + .65 * e)); z = math.exp(-(t * t) * 1.2) * e; o = math.exp(-((t - 1.7) / .9) ** 2) * e * .75; q0 *= 1 - o; q1 *= 1 - o; q2 *= 1 - o; q3 = q3 * (1 - o) + o; q0 = q0 * (1 - z) + 1.0 * z; q1 = q1 * (1 - z) + .93 * z; q2 = q2 * (1 - z) + .66 * z; q3 = q3 * (1 - z) + z
                    if not keep[L2_[j, i]] and q3 > 0: z = min(1.0, max(0.0, (4.2 - crk[j, i]) / 1.2)); o = min(1.0, max(0.0, (6.0 - crk[j, i]) / 1.2)) * .7; q0 *= 1 - o; q1 *= 1 - o; q2 *= 1 - o; q3 = q3 * (1 - o) + o; q0 = q0 * (1 - z) + 1.0 * z; q1 = q1 * (1 - z) + .86 * z; q2 = q2 * (1 - z) + .52 * z; q3 = q3 * (1 - z) + z        # толстый край разлома
                    r += q0; g += q1; b += q2; a += q3
            if a > 0: a *= .25; dst[y, x, 0] = dst[y, x, 0] * (1 - a) + r * 63.75; dst[y, x, 1] = dst[y, x, 1] * (1 - a) + g * 63.75; dst[y, x, 2] = dst[y, x, 2] * (1 - a) + b * 63.75


@njit(cache=True)
def over4(b, s):
    for y in range(b.shape[0]):
        for x in range(b.shape[1]):
            a = s[y, x, 3]
            if a > 0:
                for c in range(4): b[y, x, c] = b[y, x, c] * (1 - a) + s[y, x, c]


@njit(cache=True)
def star(f, x, y, r, a):
    """Искра: четыре тонких луча."""
    for py in range(max(0, int(y - r)), min(f.shape[0], int(y + r) + 1)):
        for px in range(max(0, int(x - r)), min(f.shape[1], int(x + r) + 1)):
            u, v = abs(px + .5 - x) / r, abs(py + .5 - y) / r; k = max(0.0, 1 - math.sqrt(u) - math.sqrt(v)) * 1.9 + .9 * math.exp(-(u * u + v * v) * 60); k = min(1.0, k) * a
            if k > 0: f[py, px, 0] += (255 - f[py, px, 0]) * k; f[py, px, 1] += (248 - f[py, px, 1]) * k; f[py, px, 2] += (214 - f[py, px, 2]) * k


class Coil(HD.Dragon):
    """Тело драконихи вокруг яйца: чешуя одна на все кадры, гребень и хвост колышутся."""
    BOX = (620, 0, 1920, 1080); still = None
    def paint(s, f, ss=2):
        P = HD.PAL[s.pal]; x0, y0, x1, y1 = s.BOX; k = ss; b = np.zeros(((y1 - y0) * k, (x1 - x0) * k, 4), np.float32); rim = P["rim"] * .75; m = P["mane"]; L = s.L; t = s.t
        def rope(q, R, C, w=3.0, gloss=.25, hair=0.0, flat=0.0): q = (np.asarray(q, float) - (x0, y0)) * k; HD.tube(b, q[:, 0], q[:, 1], np.asarray(R, float) * k, np.asarray(C, np.float32), P["ink"], w * k, gloss, hair, rim, flat)
        def lock(d, h, ln, rise, r, C, ph, n=20, hair=.30, sway=1.0, w=2.6, bend=1.35): u = np.linspace(0, 1, n); q = s.M(d + ln * u, h + rise * u ** bend + sway * ln * .10 * u * np.sin(t * 3.4 - 3.2 * u + ph)); rope(q, HD.leaf(n, r), HD.ramp(n, *C), w, .22, hair, .15)
        for i, (rise, ln, r) in enumerate(((-4, 92, 10), (44, 96, 11), (8, 112, 11.5), (31, 122, 12), (18, 136, 11.5))): lock(L - 26, 3, ln * 1.05, rise * 1.05, r * 1.05, m, i * 1.1, sway=1.5)
        for d in np.arange(math.floor((L - 60) / 36) * 36, 560, -36.0): j = int(round(d / 36)) % 3; h = float(s.top(d)); e = min(1.0, h / 72) * (1.0, .58, .74)[j]; lock(d - 26 * e, h - 9 * e, 78 * e, 42 * e, 12.5 * e, m if j != 1 else (P["gdark"], P["gold"], P["belly"]), d * .021, n=14, sway=.55, bend=.9)
        if Coil.still is None:
            q = np.zeros_like(b); X = np.arange(0, L + 12, 4.0); e = np.zeros((1080, 1920, 4), np.float32); HD.skin(q, k, x0, y0, *s.c, s.RI, s.phi, s.lead, s.gone, s.top(X).astype(float), np.maximum(s.low(X), 0).astype(float), -5.0, L, False, 1.0, 3.0, e, np.zeros((270, 480, 3), np.float32), 4, s.z, P["ink"], P["skin"], P["deep"], P["back"], P["gold"], P["gdark"], P["belly"], P["bdark"], rim); Coil.still = q
        over4(b, Coil.still); s.leg(rope, lock, L * .56, 1.7, P, m); HD.down(f, b, k, x0, y0, 1.0)


class Mom(HD.Dragon):
    def leg(s, *a): pass


class Scene(Fast):
    NO = 2; ROWS = [[("HOW MANY", WHITE)], [("COINS", YELLOW), ("UNTIL", WHITE)], [("THE EGG", WHITE)], [("HATCHES?", RED)]]; LABEL = "COINS"; SIZE = 78

    def setup(s):
        z = s.z; s.tb = float(z["tb"]); s.ts = z["ts"]; s.tint = np.random.default_rng(3).random(int(z["I"].max()) + 2); s.kt = [float(a) for a in z["kicks"][:, 0]]; s.E = shell(); s.imp = np.array([(EX + a, EY + b) for a, b in IMP], float); s.sh = None; rg = np.random.default_rng(9); s.sp = [(t, rg.random(), rg.uniform(.7, 1.25)) for t in np.cumsum(rg.exponential(.17, 200))]

    def mother(s, t):
        """Голова драконихи: первые монеты выплёвывает по одной, дальше держит пасть открытой; яйцо лопнуло — замерла, наклонилась к малышу."""
        tb = s.tb; n = np.searchsorted(s.ts, t); nx = s.ts[n] - t if n < len(s.ts) else 9; pv = t - s.ts[n - 1] if n else 9; j = max(float(np.interp(nx, [.05, .30], [1, .0])), float(np.interp(pv, [.12, .34], [1, .0]))); flow = float(np.interp(t, [2.6, 4.0], [0, 1])); j = .22 + .66 * max(j, flow) + .04 * math.sin(t * 23) * flow
        if t > tb - .02: j = float(np.interp(t - tb, [-.02, .16, .9, 1.5], [.88, 1.0, .30, .16]))
        e = float(ease((t - tb - .55) / 1.1)); nod = 5 * math.sin(t * 2.1) + (6 * math.exp(-pv * 9) if not flow else 0) - 16 * math.exp(-((t - tb - .16) / .16) ** 2); a0 = math.radians(32); dx, dy = 6 * math.sin(t * 1.3) * (1 - e) + 8 * e, nod + 34 * e; z = 2.2
        o = MOUTH - (AIM * 95 + np.array([-AIM[1], AIM[0]]) * 10) * z + (dx, dy); A = o + np.array([-AIM[1], AIM[0]]) * 33 * z; ph = math.radians(143.6); c1 = A - 300 * np.array([math.cos(ph), math.sin(ph)]); lid = .30; big = 0.0
        for q in (1.9, 5.6, 9.1, 12.7, tb + 1.55): lid = max(lid, 1 - abs(t - q) / .10)
        if t > tb: big = float(np.interp(t - tb, [0, .1, .8, 1.3], [0, 1, 1, .25])); lid = lid if lid > .5 else float(np.interp(t - tb, [0, .1, 1.0, 1.6], [.30, -.2, -.1, .16]))
        D = Mom(c1, 300.0, 143.6, 560.0, 42.0, z, j, lid, .85 if t < tb else .55, (.55, .75), big, None, 0.0, pal="ruby", t=t * .55, v=300.0); D.M_ = (dx, dy); return D

    def mouthful(s, t, D):
        """Монеты ещё в пасти: скользят по нижней челюсти к краю."""
        k = np.where((s.ts > t) & (s.ts < t + .44))[0]
        def food(b, S, x0, y0):
            if not len(k): return
            u = s.ts[k] - t; gap = np.diff(s.ts, prepend=-9)[k]; v = np.interp(gap, [.03, .12, .5], [640, 520, 430]); d = v * u * (1 - .72 * u); q = np.array([-AIM[1], AIM[0]]); lane = RC + 3 + (k % 2) * (2 * RC + 2) * np.clip((.085 - gap) / .03, 0, 1); P = MOUTH - AIM * d[:, None] - q * lane[:, None] + D.M_; coins(b, P[:, 0], P[:, 1], np.full(len(k), RC), 7.0 * u + k, s.tint[k % len(s.tint)], False, S, x0, y0)
        return food

    def pieces(s):
        """Осколки верхней половины: своя картинка у каждого, своя скорость."""
        if s.sh is None:
            E = s.E; s.sh = []; rg = np.random.default_rng(21)
            for k in range(len(E["P"])):
                if k in CUPS: continue
                m = (E["lab"] == k); ys, xs = np.where(m & (E["solid"][..., 3] > .02))
                if len(ys) < 200: continue
                y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; q = E["solid"][y0:y1, x0:x1] * m[y0:y1, x0:x1, None]; e = np.clip(1.5 - np.abs(E["crk"][y0:y1, x0:x1] - 1.6) / 1.3, 0, 1)[..., None] * q[..., 3:]; q = q * (1 - e) + np.r_[GOLD, 1].astype(np.float32) * e; cx, cy = SX + (x0 + x1) / 2 / K, SY + (y0 + y1) / 2 / K; d = np.array([cx - EX, cy - EY - 40]); d /= np.hypot(*d); s.sh.append((q.astype(np.float32), cx, cy, d[0] * rg.uniform(380, 640) + rg.normal(0, 60), d[1] * rg.uniform(420, 700) - 260, rg.uniform(-6, 6)))
        return s.sh

    def draw(s, f, i, t):
        E = s.E; tb = s.tb; p, r, j = s.at(i); a = s.z["A"][s.off[i]:s.off[i + 1]].astype(float); tn = s.tint[j]; th, hy = float(s.z["th"][i]), float(s.z["hy"][i]); D, _ = body(); C = Coil(C2, R2, PH2, L2, W2, 2.2, pal="ruby", t=t); C.paint(f); shade(f, np.array([EX]), np.array([PY + 6.0]), np.array([150.0]), .75); br = float(s.z["br"][i]); boom = t >= tb; keep = np.ones(len(E["P"]) + 1, np.bool_); rad = np.zeros(4)
        for k, q in enumerate(s.kt): u = t - q; rad[k] = 0 if u < 0 else (150, 200, 270, 420)[k] * (1 - math.exp(-u / .07)) + min(60, 14 * u)
        if boom: rad[:] = 900; keep[[k for k in range(len(E["P"])) if k not in CUPS]] = False
        inside = ((p[:, 0] - EX) / (EA + 4)) ** 2 + ((p[:, 1] - EY) / (EB + 4)) ** 2 < 1; g = (E["lab"], E["lab2"], E["crk"].astype(np.float32), E["x"], E["y"], keep, s.imp, rad, 1.55, th, hy, PX, PY, SX, SY, K)
        thick = np.zeros(len(p))
        if len(p) > 6: q = cKDTree(p).query(p, 5, distance_upper_bound=3.0 * RC)[0]; thick = np.clip((np.isfinite(q[:, 1:]).sum(1) - 1) / 2, 0, 1)
        shade(f, p[~inside, 0] + 3, p[~inside, 1] + 6, r[~inside] * 1.35, .55); glaze(f, E["back"], E["back"], *g, 0); under = lambda k: disc(f, p[k, 0], p[k, 1] + 1, np.zeros(k.sum()), r[k] * 1.30, np.tile(np.array([[74., 40, 10]]), (int(k.sum()), 1)), .9 * thick[k])
        if br > 1: e = float(ease((t - tb - .62) / .14)); bx, by = float(s.z["bx"][i]), float(s.z["by"][i]); s.baby(f, i, t, bx, by, 1.0, 0); e < 1 and s.baby(f, i, t, bx, by, 1.0, 1)         # пока голову не освободило, она за монетами
        k = inside; under(k); coins(f, p[k, 0], p[k, 1], r[k], a[k], tn[k], True, 1.0, 0.0, 0.0)
        if br > 1 and e > 0: s.baby(f, i, t, bx, by, e, 1)
        glaze(f, E["front"], E["front"], *g, 1); k = ~inside; under(k); coins(f, p[k, 0], p[k, 1], r[k], a[k], tn[k], True, 1.0, 0.0, 0.0)
        if br > 1 and t > tb + .8: s.baby(f, i, t, bx, by, 1.0, 2)
        M = s.mother(t); M.food = s.mouthful(t, M) if t < tb else None; M.paint(f, None, (780, 0, 1420, 520))
        if boom:
            u = t - tb
            for q, cx, cy, vx, vy, w in s.pieces():
                x, y = cx + vx * u, cy + vy * u + G * .55 * u * u
                if y < 1200: stamp(f, q, x, y, 1 / K, 1.0, w * u)
        for q, c, z in s.sp:                                                   # искры на золоте
            u = (t - q) / .34
            if 0 < u < 1 and len(p) > 12: k = int(c * len(p)); star(f, p[k, 0] - 3, p[k, 1] - 4, 21 * z * math.sin(math.pi * u), .95 * math.sin(math.pi * u))

    def baby(s, f, i, t, x, y, e, part):
        """Малыш: 0 — шея (за монетами), 1 — голова, 2 — лапки на краю скорлупы."""
        import dragon_baby as BB
        u = t - s.tb; x0, y0 = 900, 250; b = np.zeros(((1080 - y0) * 2, 620 * 2, 4), np.float32); z = 1.62
        if part == 0: BB.neck(b, 2, x0, y0, [(x + 8, y + 20), (x + 14, min(y + 110, PY - 96)), (x + 6, min(y + 230, PY - 72))], 44, 56)
        if part == 1:
            sh = .16 * math.sin((u - .95) * 34) * math.exp(-max(0, u - .95) * 5) if u > .95 else 0.0; op = float(np.interp(u, [1.18, 1.30], [1, 0])); lid = max(op, 1 - abs(u - 1.75) / .09, 1 - abs(u - 2.05) / .09, 0.0); up = float(ease((u - 1.30) / .45)); jaw = float(np.interp(u, [1.34, 1.46, 1.72, 1.86], [0, .75, .65, .12])) if u > 1.3 else 0.0
            BB.Baby(x, y + 3 * math.sin(t * 5) * up, z, .05 - .42 * up + sh, True, jaw, lid, .5, (.62 * up, -.55 * up), t).paint(b, 2, x0, y0)
        if part == 2:
            k = float(ease((u - .8) / .30))                                    # лапки: вылезли из кучи и легли на монеты
            for m, hx, hy in ((-1, x - 112, y + 92), (1, x + 122, y + 88)): BB.arm(b, 2, x0, y0, (x + m * 34, y + 118), (hx, hy + 46 * (1 - k)), 1.25, m < 0)
        HD.down(f, b, 2, x0, y0, e)


if __name__ == "__main__": main(SPEC, sim, Scene, [(30, .8), (35, 5), (40, 9), (45, 12.5), (50, 14.4), (53, 16.5)], __file__, 482)
