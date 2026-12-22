"""«Солнечные часы» (2.5D): солнце — стеклянная колба, полная светящихся шаров. Они сыплются сквозь горизонт в собственное отражение:
наверху темнеет, под водой загорается. Последний шар упал — ночь; мир переворачивается на 180°, отражение становится небом, каждый шар
делится на 4: 16 → 64 → 256 → 1 024 → 4 096 (от стеклянных ядер до песка). В конце колба лопается, и песчинки всплывают в небо звёздами.
Физика — свои диски (мелкие шаги, сетка, отскок), считается заранее вместе со стуками для звука. Координаты мира: u = x−960, v = y−540,
верх — v<0. Переворот: картинка поворачивается, тяжесть в системе колбы — тоже, поэтому шары по-настоящему пересыпаются.
Запуск: python3 sun_hourglass.py info | stills t1,t2 <папка> | audio <wav> | render <mp4>"""
import hashlib, inspect, math, os, pickle, sys
import cv2, numba as nb, numpy as np
import sea_sunset as SS
from sea_sunset import dots, fig
from stage import *

YH = 540; R, HN, G = 236.0, 13.0, 2500.0                    # горизонт, радиус колбы, половина высоты горлышка, тяжесть
NS = [16, 64, 256, 1024, 4096]; RAD = [R * math.sqrt(.71 / n) for n in NS]; DS = [184., 124., 94., 88., 84.]; EL = [.42, .38, .30, .22, .12]      # сколько шаров, радиусы, горлышко, отскок
TF = 1.30; T0 = .30; SETTLE = .22; TS = 7.8; KISS = .78; PAD = 364; SEED = 12                 # переворот, старт, пауза, финал со звёздами
#  имя, x (в нечётных мирах зеркально; высокие — подальше от счётчика и подписи), масштаб, отзеркалить, с какого переворота стоит
CAST = [("samurai", 1360, .362, 0, 0), ("umbrella", 530, .335, 1, 1), ("lantern", 1590, .345, 0, 2), ("boy", 335, .325, 1, 3), ("maple", 132, .312, 1, 3), ("elders", 1792, .315, 0, 4)]
#        верх неба, середина, горизонт — пять разных закатов (из палитры sea_sunset матрицей по трём точкам)
SETS = [None, [(84, 84, 196), (255, 124, 158), (255, 196, 172)], [(22, 88, 146), (82, 182, 184), (255, 226, 152)], [(66, 52, 152), (190, 112, 212), (255, 172, 196)], [(92, 30, 84), (238, 66, 82), (255, 160, 72)]]
FAM = np.array([(255, 238, 158), (255, 206, 92), (255, 178, 70), (255, 150, 66), (255, 226, 186), (255, 126, 82), (255, 214, 126), (255, 168, 104), (255, 244, 200), (255, 190, 60), (255, 134, 110), (255, 200, 148), (255, 222, 100), (255, 158, 54), (255, 112, 104), (255, 232, 130)], float)


@nb.njit(cache=True, fastmath=True)
def step(P, V, r, D, gap, gx, gy, sub, h, e, ev, ne, t0, vth, seed):
    """Кадр физики: sub мелких шагов; шары, круглые стенки колб с проёмом, горлышко. Удары сильнее vth → ev."""
    np.random.seed(seed); n = len(P); q = math.sqrt(R * R - D * D / 4); cc = HN + q; cell = 2.002 * r; x0 = -R - 20; y0 = -2 * R - HN - 30; nx = int((2 * R + 40) / cell) + 3; ny = int((4 * R + 2 * HN + 60) / cell) + 3
    head = np.empty(nx * ny + 1, np.int64); idx = np.empty(n, np.int64); cid = np.empty(n, np.int64); con = np.empty((8 * n + 64, 3)); ci = np.empty((8 * n + 64, 2), np.int64); W0 = np.empty_like(P)
    for s in range(sub):
        for i in range(n): V[i, 0] += gx * h; V[i, 1] += gy * h; W0[i, 0] = P[i, 0]; W0[i, 1] = P[i, 1]; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        head[:] = 0
        for i in range(n):
            a = int((P[i, 0] - x0) / cell); b = int((P[i, 1] - y0) / cell); a = 0 if a < 0 else nx - 1 if a >= nx else a; b = 0 if b < 0 else ny - 1 if b >= ny else b; cid[i] = b * nx + a; head[cid[i] + 1] += 1
        for c in range(nx * ny): head[c + 1] += head[c]
        fill = head[:-1].copy()
        for i in range(n): idx[fill[cid[i]]] = i; fill[cid[i]] += 1
        nc = 0
        for i in range(n):
            a = cid[i] % nx; b = cid[i] // nx
            for bb in range(max(0, b - 1), min(ny, b + 2)):
                for aa in range(max(0, a - 1), min(nx, a + 2)):
                    c = bb * nx + aa
                    for m in range(head[c], head[c + 1]):
                        j = idx[m]
                        if j <= i: continue
                        dx = P[j, 0] - P[i, 0]; dy = P[j, 1] - P[i, 1]; d2 = dx * dx + dy * dy
                        if d2 < 4 * r * r and d2 > 1e-9:
                            d = math.sqrt(d2); ux = dx / d; uy = dy / d; w = (2 * r - d) * .5; P[i, 0] -= ux * w; P[i, 1] -= uy * w; P[j, 0] += ux * w; P[j, 1] += uy * w; vn = (V[j, 0] - V[i, 0]) * ux + (V[j, 1] - V[i, 1]) * uy
                            if nc < len(con): ci[nc, 0] = i; ci[nc, 1] = j; con[nc, 0] = ux; con[nc, 1] = uy; con[nc, 2] = vn; nc += 1
                            if vn < -vth and ne < len(ev): ev[ne, 0] = t0 + s * h; ev[ne, 1] = P[i, 0]; ev[ne, 2] = P[i, 1]; ev[ne, 3] = -vn; ne += 1
        for i in range(n):
            for k in range(3):                                                              # 0 — круглая стенка, 1–2 — края горлышка
                x = P[i, 0]; y = P[i, 1]; ux = 0.0; uy = 0.0; w = 0.0
                if k == 0:
                    if abs(y) < HN: continue
                    sg = -1.0 if y < 0 else 1.0; dx = x; dy = y - sg * cc; d = math.hypot(dx, dy)
                    if d <= R - r: continue
                    if abs(dx / d * R) < gap / 2 and dy * sg < 0: continue                      # здесь проём
                    w = d - (R - r); ux = -dx / d; uy = -dy / d
                else:
                    qx = (D / 2 + 3) * (1 if k == 1 else -1); qy = min(HN - 3.6, max(3.6 - HN, y)); dx = x - qx; dy = y - qy; d = math.hypot(dx, dy)
                    if d >= r + 3 or d < 1e-6: continue
                    w = r + 3 - d; ux = dx / d; uy = dy / d
                P[i, 0] += ux * w; P[i, 1] += uy * w; vn = V[i, 0] * ux + V[i, 1] * uy
                if nc < len(con): ci[nc, 0] = i; ci[nc, 1] = -1; con[nc, 0] = ux; con[nc, 1] = uy; con[nc, 2] = vn; nc += 1
                if vn < -vth and ne < len(ev): ev[ne, 0] = t0 + s * h; ev[ne, 1] = x; ev[ne, 2] = y; ev[ne, 3] = -vn; ne += 1
        for i in range(n): V[i, 0] = (P[i, 0] - W0[i, 0]) / h * .9992; V[i, 1] = (P[i, 1] - W0[i, 1]) / h * .9992
        for c in range(nc):                                                                 # отскок
            i = ci[c, 0]; j = ci[c, 1]; ux = con[c, 0]; uy = con[c, 1]; vn = con[c, 2]
            if vn > -60: continue
            if j >= 0:
                a = (V[j, 0] - V[i, 0]) * ux + (V[j, 1] - V[i, 1]) * uy; w = (max(a, -e * vn) - a) * .5; V[i, 0] -= ux * w; V[i, 1] -= uy * w; V[j, 0] += ux * w; V[j, 1] += uy * w
            else: a = V[i, 0] * ux + V[i, 1] * uy; w = max(a, -e * vn) - a; V[i, 0] += ux * w; V[i, 1] += uy * w
        for i in range(n):
            a = math.hypot(V[i, 0], V[i, 1])
            if a > 1500: V[i, 0] *= 1500 / a; V[i, 1] *= 1500 / a
            if abs(P[i, 1]) < 60 and a < 40: V[i, 0] += np.random.normal() * 30                # чтобы у горлышка не встала пробка
    return ne


def bake(only=9):
    """→ кадры: (номер мира k, угол, шары (u, v), радиус, семьи, горлышко); плюс удары для звука и время событий."""
    rg = np.random.default_rng(SEED); k = 0; r = RAD[0]; P = []; cc = HN + math.sqrt(R * R - DS[0] ** 2 / 4); tr = 0
    while len(P) < NS[0]:
        q = rg.uniform(-R, R, 2); tr += 1
        if np.hypot(*q) < R - r and all(np.hypot(*(q - o)) > 1.55 * r for o in P): P.append(q)
        elif tr > 4000: P = []; tr = 0
    P = np.array(P) + [0, -cc]; V = np.zeros_like(P); fam = np.arange(NS[0]) % 16; ev = np.zeros((900000, 4)); hits = []; F = []; marks = dict(split=[], end=[], start=[T0], share=[]); h = 1 / FPS / 20
    for f in range(150): step(P, V, r, DS[0], 1.0, 0.0, G, 20, h, .1, np.zeros((1, 4)), 0, 0.0, 1e9, f)                               # улеглись, горлышко закрыто
    V[:] = 0; t = 0.0; mode = "wait"; tm = 0.0; D = DS[0]; split = False
    while True:
        sub = 20 if k < 4 else 24; h = 1 / FPS / sub; th = 0.0; g = (0.0, G); gap = D
        if mode == "wait":
            gap = 1.0
            if t >= T0: mode = "pour"; gap = D
        if mode == "pour":
            if not (P[:, 1] < -HN).any(): tm += 1 / FPS
            if tm > SETTLE:
                marks["end"].append(t); tm = 0.0
                if k in (4, only): break
                mode = "flip"; split = False
        if mode == "flip":
            tm += 1 / FPS; th = turn_angle(tm); g = (G * math.sin(th), G * math.cos(th)); gap = D = DS[k] + (DS[k + 1] - DS[k]) * float(sm(tm / TF * 2 - .6))
            if tm / TF > .42 and not split:                                                 # каждый шар — на четыре
                o = r / 2 * np.array([(1, 1), (1, -1), (-1, 1), (-1, -1)]); P = (P[:, None] + o[None]).reshape(-1, 2); V = np.repeat(V, 4, 0) + rg.normal(0, 60, (len(P), 2)); fam = (np.repeat(fam, 4) + np.tile([0, 0, 5, 11], len(fam)) * (rg.random(4 * len(fam)) < .5)) % 16; r = RAD[k + 1]; split = True; marks["split"].append((t, k + 1))
        w = k + (1 if mode == "flip" and split else 0); ne = step(P, V, r, D, gap, g[0], g[1], sub, h, EL[min(4, w)], ev, 0, t, (90.0, 80.0, 80.0, 90.0, 120.0)[k], len(F)); F.append((k, th, P.astype(np.float32).copy(), r, fam, D)); t += 1 / FPS
        if ne: e = ev[:ne]; o = np.argsort(-e[:, 3])[:14]; hits += [(*e[i], w, th) for i in o]
        marks["share"].append((t, k + (th > 1.6), float((P[:, 1] < 0).mean() if th > 1.6 else (P[:, 1] > 0).mean() if th == 0 else 1.0)))         # доля упавших — по ней звучит мелодия
        if mode == "flip" and tm >= TF: P[:, 1] *= -1; V[:, 1] *= -1; k += 1; mode = "pour"; tm = 0.0; marks["start"].append(t); D = DS[k]
        if t > 60: raise SystemExit(f"пробка: мир {k}, наверху {(P[:, 1] < -HN).sum()}")
    return dict(F=F, hits=hits, marks=marks, t_end=t)


def turn_angle(tm): u = float(np.clip(tm / TF, 0, 1)); return math.pi * u * u * u * (u * (6 * u - 15) + 10)


def baked():
    """Физика считается один раз: результат лежит в out/cache, ключ — код и числа."""
    key = hashlib.md5((inspect.getsource(bake) + inspect.getsource(turn_angle) + inspect.getsource(step.py_func) + repr((NS, RAD, DS, EL, R, HN, G, TF, T0, SETTLE, SEED))).encode()).hexdigest()[:12]; p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "cache", f"hourglass_{key}.pkl")
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    B = bake(); os.makedirs(os.path.dirname(p), exist_ok=True); pickle.dump(B, open(p, "wb"), 4); return B


# ================= рисование =================
@nb.njit(cache=True, fastmath=True)
def suns(dst, x, y, r, c, hot, Y0):
    """Шары-солнца: светлая сердцевина, к краю цвет гуще (жёлтый → янтарь), блик и светлый серп внизу. Ниже горизонта Y0 видно отражение: блик зеркальный, тон холоднее."""
    H_, W_, _ = dst.shape; big = min(1.0, r / 9)
    for n in range(len(x)):
        for j in range(max(0, int(y[n] - r - 1)), min(H_, int(y[n] + r) + 2)):
            s = 1.0 if j < Y0 else -1.0
            for i in range(max(0, int(x[n] - r - 1)), min(W_, int(x[n] + r) + 2)):
                u = (i - x[n]) / r; v = (j - y[n]) / r * s; q = math.sqrt(u * u + v * v); a = (1 - q) * r + .5
                if a <= 0: continue
                a = min(1.0, a); e = q * q * q * (.55 + .45 * big); core = math.exp(-(u * u + (v + .04) ** 2) * (3.9 - 1.0 * (1 - big))); hl = math.exp(-((u + .37) ** 2 * .75 + (v + .45) ** 2 * 1.6) / .026) * big; cr = math.exp(-((q - .74) / .10) ** 2) * max(0.0, v / max(q, .01)) ** 2 * big; ln = math.exp(-((q - .965) / .05) ** 2) * big
                for k in range(3):
                    b = c[n, k] * (1 - e * (.03, .30, .56)[k]); b += (255 - b) * core * (.62, .60, .50)[k]; b += (255 - b) * cr * (.80, .62, .30)[k]; b *= 1 - ln * (.10, .26, .34)[k]; b += (255 - b) * hl * .97
                    if s < 0: b *= (.98, .86, .90)[k]
                    b += (255 - b) * hot; dst[j, i, k] += (b - dst[j, i, k]) * a


@nb.njit(cache=True, fastmath=True)
def wob(d, t): return 0.0 if d <= 0 else min(1.0, d / 60) * (1.9 * math.sin(d * .105 - t * 2.6) + 1.3 * math.sin(d * .047 + t * 1.7) + .7 * math.sin(d * .231 - t * 4.1))         # нижняя колба — отражение: плавно дышит вместе с водой


@nb.njit(cache=True, fastmath=True)
def jar(dst, D, a, t, back, fu, l0, l1, Y0):
    """Стеклянные часы: back=1 — золотой свет внутри (под шарами; fu — сколько солнца наверху, l0 и l1 — где верх кучи в каждой колбе), 0 — стенки, блики и кольцо (над шарами)."""
    H_, W_, _ = dst.shape; q = math.sqrt(R * R - D * D / 4); cc = HN + q
    for j in range(max(0, int(Y0 - HN - q - R - 8)), min(H_, int(Y0 + HN + q + R + 9))):
        y = j - float(Y0); wx = wob(y - HN, t); sg = -1.0 if y < 0 else 1.0
        for i in range(int(960 - R - (150 if back and y < 0 else 14)), int(960 + R + (151 if back and y < 0 else 15))):
            x = i - 960.0 + wx; dc = math.hypot(x, y - sg * cc) - R; dn = max(abs(x) - D / 2, abs(y) - HN - 6); k = max(0.0, 1 - abs(dc - dn) / 16); d = min(dc, dn) - k * k * 4          # расстояние до стенки: <0 внутри
            if back:
                if d >= 0 and y < 0:
                    m = a * .46 * fu * math.exp(-d / 38) * min(1.0, -y / 12); dst[j, i, 0] += (255 - dst[j, i, 0]) * m; dst[j, i, 1] += (232 - dst[j, i, 1]) * m; dst[j, i, 2] += (158 - dst[j, i, 2]) * m
                if d < 0:
                    m = (.74 * fu ** .5 if y < 0 else .26 * (1 - fu)) * math.exp(-max(0.0, (l0 if y < 0 else l1) - y) / 46) + .03 + .12 * math.exp(d / 26); m *= a * min(1.0, -d)          # свет держится у шаров, пустое стекло прозрачно
                    dst[j, i, 0] += (255 - dst[j, i, 0]) * m; dst[j, i, 1] += (255 - dst[j, i, 1]) * m * .74 - max(0.0, dst[j, i, 1] - 205) * m * .5; dst[j, i, 2] += (112 - dst[j, i, 2]) * m * (.55 if dst[j, i, 2] > 112 else 1.0)
                continue
            w = math.exp(-(d / 1.7) ** 2) * .80 + (math.exp(d / 8) * .26 if d < 0 else math.exp(-d / 2.2) * .22); an = math.atan2((y - sg * cc) * sg, x); r_ = dc + R          # угол зеркальный: внизу блики отражены
            if d < -3: e = math.exp(-((r_ - (R - 19)) / 5.0) ** 2); w += e * (.84 * math.exp(-((an - 2.45) / .34) ** 2) + .34 * math.exp(-((an - 2.98) / .07) ** 2) + .26 * math.exp(-((an + .62) / .26) ** 2))
            w = min(1.0, w * a * (1.0 if y < 0 else .78))
            if w > .01: dst[j, i, 0] += (255 - dst[j, i, 0]) * w; dst[j, i, 1] += (250 - dst[j, i, 1]) * w; dst[j, i, 2] += (238 - dst[j, i, 2]) * w
    if back: return
    for j in range(Y0 - 19, Y0 + 20):                                                      # золотое кольцо на горизонте: выпуклый обод сбоку
        for i in range(int(960 - D / 2 - 34), int(960 + D / 2 + 35)):
            x = abs(i - 960.0) - D / 2 - 13; y = j - float(Y0); d = math.hypot(max(abs(x) - 4, 0.0), max(abs(y) - 7, 0.0)) - 9
            if d < .5:
                m = min(1.0, .5 - d) * a; l = .60 + .42 * math.cos((y + 4) / 15 * 1.9) + .75 * math.exp(-((y + 7) / 2.6) ** 2 - (x / 9) ** 2) - .25 * math.exp(-(y / 1.1) ** 2)
                dst[j, i, 0] += (min(255.0, 240 * l) - dst[j, i, 0]) * m; dst[j, i, 1] += (min(255.0, 182 * l) - dst[j, i, 1]) * m; dst[j, i, 2] += (min(255.0, 78 * l) - dst[j, i, 2]) * m


@nb.njit(cache=True, fastmath=True)
def mixv(A, B, w, out):
    """Старый мир и новый (перевёрнутый по вертикали вокруг горизонта) — в одном холсте."""
    n = A.shape[0]
    for j in range(n):
        b = min(n - 1, n - j)
        for i in range(A.shape[1]):
            for c in range(3): out[j, i, c] = A[j, i, c] * (1 - w) + B[b, i, c] * w


BK = SEA = PSP = STAR = LT = None; OUT = np.zeros((H, W, 3), np.uint8); CAN = {}; TONE = []
def canvas(i, pad): return CAN.setdefault((i, pad), np.zeros((H + 2 * pad, W, 3), np.float32))


def tones():
    o = np.array([SS.pal(k, 1.5) for k in ("top", "mid", "hor")]).T; return [None if s is None else np.array(s, float).T @ np.linalg.inv(o) for s in SETS]


def glow(im, x, y, r, a_, w, col, k):
    """Мягкое сияние от шаров: буфер 1/8 кадра, три радиуса."""
    h, n = im.shape[0] // 8, W // 8; g = np.zeros((h, n), np.float32); xi, yi = np.clip(x / 8, 0, n - 1), np.clip(y / 8, 0, h - 1)
    if r > 9:
        for a, b, q in zip(xi, yi, a_): cv2.circle(g, (int(a * 16), int(b * 16)), int(r / 8 * 16), float(q), -1, cv2.LINE_AA, 4)
    else: np.add.at(g, (yi.astype(int), xi.astype(int)), math.pi * r * r / 64 * 1.15 * a_)
    g = cv2.GaussianBlur(g, (0, 0), 3) * .16 + cv2.GaussianBlur(g, (0, 0), 11) * .42 + cv2.GaussianBlur(g, (0, 0), 30) * .75; add1(im, cv2.resize(g * w[:, None], (W, im.shape[0]), interpolation=cv2.INTER_LINEAR), k, *col)


def duo(t, f, th):
    """Пара у горлышка: (x, y, лицо, сжатие). В финале прыгают навстречу, чмокаются над кольцом — и часы лопаются."""
    q = t - BK["t_end"]; o = []
    for sg in (-1, 1):
        lk = "_r" if sg < 0 else "_l"; x = 960 + sg * 196.0; y = 0.0; b = abs(math.sin(th)); sq = .04 * math.sin(t * 5 + sg) * (1 - b)
        if q < 0: fc = "squish" if b > .35 else "shock" + lk if f < .10 else "joy" if f > .9 else "look" + lk
        elif q < .30: fc = "love" + lk; sq = .22 * float(sm(q / .28))
        elif q < KISS: w = (q - .30) / (KISS - .30); fc = "love" + lk; sq = -.10; x = 960 + sg * (196 - 137 * w); y = -132 * math.sin(w * math.pi / 2)
        else:
            w = q - KISS; fc = "love" + lk if w < .45 else "joy"; x = 960 + sg * (59 + 6 * float(sm(w / .4))); y = -132 + 1500 * w * w; tl = math.sqrt(132 / 1500); sq = 0.0
            if w > tl: w -= tl; y = -26 * abs(math.sin(math.pi * min(1, w / .32))) * (w < .32); sq = .22 * math.exp(-w * 7) * math.cos(w * 20) + .03 * math.sin(t * 4 + sg)
        o.append((x, y, fc, round(sq * 50) / 50))
    return o


def levels(v, r):
    """Доля солнца наверху (шар в горлышке считается частично) и верх кучи в каждой колбе."""
    a, b = v[v < 0], v[v > HN]; return float(np.clip(.5 - v / (2 * max(r, 16.0)), 0, 1).mean()) if len(v) else 0.0, float(np.percentile(a, 4)) if len(a) else -HN, float(np.percentile(b, 4)) if len(b) else 2 * R + HN


def light():
    """levels для каждого мира и кадра, сглаженные по времени: небо темнеет плавно, а не ступенькой на каждом шаре."""
    from scipy.ndimage import gaussian_filter1d
    F = BK["F"]; L = np.zeros((5, len(F), 3)); ok = np.zeros((5, len(F)), bool)
    for i, (k, th, P, r, _, _) in enumerate(F):
        L[k, i] = levels(P[:, 1], r); ok[k, i] = True
        if th > 0 and k < 4: L[k + 1, i] = levels(-P[:, 1], r); ok[k + 1, i] = True
    for k in range(5): a, b = np.flatnonzero(ok[k])[[0, -1]]; L[k, :a] = L[k, a]; L[k, b:] = L[k, b]; L[k] = gaussian_filter1d(L[k], (13, 9, 6, 5, 4)[k], axis=0, mode="nearest"); L[k, :, 0] = np.clip(L[k, :, 0], 0, 1)
    return L


def scene(im, t, k, u, v, r, fam, D, th, flash, ja=1.0, lt=None):
    """Мир k в «своих» координатах (верх — v<0): небо и вода по доле света наверху, люди на горизонте, часы, шары, пара."""
    pad = (im.shape[0] - H) // 2; Y0 = YH + pad; n = len(u); f, l0, l1 = lt if lt is not None else levels(v, r); p = 1.0 + 5.9 * (1 - f) ** .85; tn = SS.pal("tint", p); rim = [float(q) for q in SS.pal("rim", min(p, 6.2) if f > .02 else 7)]; te = BK["t_end"]
    tone = TONE[k]
    if k == 4: w = float(sm(f / .55)); tone = tone * w + np.eye(3) * (1 - w)
    Q = SEA.draw(im, t, p, (), (255., 226., 160.), .75 * f + .10, pad=pad, tone=tone); yy = np.arange(im.shape[0] // 8) * 8 + 3.5
    x, y = 960.0 + u.astype(float), Y0 + v.astype(float); lo = v > HN
    if lo.any(): x[lo] -= [wob(q - HN, t) for q in v[lo]] if n < 300 else np.interp(v[lo], WY, [wob(q - HN, t) for q in WY])
    for up in (1, 0):
        a = np.clip(.5 - v / (2 * max(r, 16.0)), 0, 1); a = a if up else 1 - a; m = a > 0
        if m.any(): glow(im, x[m], y[m], r, a[m], (np.where(yy < Y0, 1.0, .50) if up else np.where(yy > Y0, 1.0, .30)).astype(np.float32), (255., 206., 120.) if up else (255., 168., 96.), .62)
    # полоска суши у горизонта и люди на ней (отражение — точное зеркало: при перевороте оно станет явью)
    sh = SS.pal("hiln", p) * .55 if tone is None else np.clip(tone @ SS.pal("hiln", p), 0, 255) * .55; xs = np.arange(W); e = (np.clip((705 - xs) / 110, 0, 1) + np.clip((xs - 1215) / 110, 0, 1)) ** .6 * 6
    for d in range(-7, 7): im[Y0 + d] += (sh - im[Y0 + d]) * np.clip(e - abs(d + .5) + .5, 0, 1)[:, None].astype(np.float32)
    for i, (nm, cx, s, _, w) in enumerate(CAST):
        if w > k: continue
        tx, rm, px, py = PSP[nm]; an = .006 * math.sin(t * 1.15 + i * 1.7); dy = 0.0; j = t - (te + KISS + .5)
        if 0 < j < 3: dy = -22 * abs(math.sin(math.pi * (1.6 * j + i * .37))) * float(sm(j / .3) * sm((3 - j) / .7))
        for mir in (1, 0): fig(im, tx, rm, px, py, float(cx), Y0 + 2 + dy, an, s / PK, .72 if mir else 1.0, *[float(q) * (.88 if mir else 1) for q in tn], *rim, float(Y0) if mir else 0.0, Q, 900.0, Y0)
    if ja > .01: jar(im, D, ja, t, 1, f, l0, l1, Y0)
    if n: suns(im, x, y, float(r), FAM[fam], flash, Y0)
    if ja > .01: jar(im, D, ja, t, 0, f, 0.0, 0.0, Y0)
    tm = [.50 + .50 * float(q) for q in tn]
    for (mx, my, fc, sq), acc in zip(duo(t, f, th), ("tie", "bow")):
        sp, ax, ay = mo(fc, sq, acc); nr = np.zeros(sp.shape[:2], np.float32); al = .66 * max(0.0, 1 + my / 260)
        fig(im, sp, nr, ax, ay, mx, Y0 + 3. + my, 0., .80, al, *[q * .88 for q in tm], 0., 0., 0., float(Y0), Q, 400., Y0); fig(im, sp, nr, ax, ay, mx, Y0 + 3. + my, 0., .80, 1., *tm, 0., 0., 0., 0., Q, 1., Y0)
    return Q


def frame(fi):
    t = fi / FPS; F = BK["F"]; m = BK["marks"]; te = BK["t_end"]; k, th, P, r, fam, D = F[min(fi, len(F) - 1)]; u, v = P[:, 0].astype(np.float64), P[:, 1].astype(np.float64)
    fl = max([math.exp(-(t - q) * 9) * .60 for q, _ in m["split"] if t >= q] + [0.0]); im = canvas(0, 0)
    if t >= te: stars(im, t - te, u, v, r, fam, t)
    elif th < .002: scene(im, t, k, u, v, r, fam, D, th, fl, lt=LT[k, fi])
    else:                                                                                  # переворот: старый мир уходит, его отражение становится новым
        A, B, C = canvas(0, PAD), canvas(1, PAD), canvas(2, PAD); w = float(sm((th / math.pi - .22) / .56))
        if w < 1: scene(A, t, k, u, v, r, fam, D, th, fl, lt=LT[k, fi])
        if w > 0: scene(B, t, k + 1, u, -v, r, fam, D, th, fl, lt=LT[k + 1, fi]); mixv(A, B, w, C)
        else: C = A
        tm = t - m["end"][k]; sp = abs(turn_angle(tm + 1 / FPS) - turn_angle(tm - 1 / FPS)) / 2; n = int(np.clip(math.ceil(sp * 95), 1, 6)); im = np.zeros((H, W, 3), np.float32)                              # смаз: до 6 положений за полкадра
        for j in range(n):
            a = th + sp * .55 * ((j + .5) / n - .5); z = 1 + .25 * max(0.0, math.sin(a)) ** .7; c, s = math.cos(a) * z, math.sin(a) * z; M = np.array([[c, -s], [s, c]]); o = np.array([959.5, YH]); im += cv2.warpAffine(C, np.float32(np.c_[M, o - M @ (o + [0, PAD])]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        im /= n
    if k % 2: im = np.ascontiguousarray(im[:, ::-1])
    scale(im, vignette(.22), 0.0); hud(im, t, k); finish(im, NOISE, fi * 173 % 701, fi * 311 % 701, OUT); return OUT.copy()


# ================= финал: песчинки всплывают и становятся звёздами =================
def pair_stars():
    """Созвездие пары: контуры, глаза, улыбки, галстук и бант → точки и линии между ними."""
    P, L = [], []
    for sg in (-1, 1):
        cx, cy, e = 960 + sg * 101, 226, -sg * 10; b = len(P); P += [(cx + 88 * math.cos(2 * math.pi * j / 12 + .26), cy + 78 * math.sin(2 * math.pi * j / 12 + .26) * (1 if j > 5 else .90)) for j in range(12)]; L += [(b + j, b + (j + 1) % 12) for j in range(12)]
        P += [(cx + e - 27, cy - 8), (cx + e + 27, cy - 8), (cx + e - 20, cy + 14), (cx + e - 8, cy + 27), (cx + e + 8, cy + 27), (cx + e + 20, cy + 14)]; L += [(b + 14, b + 15), (b + 15, b + 16), (b + 16, b + 17)]; c = len(P)
        if sg < 0: P += [(cx, cy + 74), (cx - 15, cy + 112), (cx, cy + 128), (cx + 15, cy + 112)]; L += [(c, c + 1), (c + 1, c + 2), (c + 2, c + 3), (c + 3, c)]
        else: P += [(cx + 4, cy - 82), (cx - 30, cy - 104), (cx - 30, cy - 66), (cx + 38, cy - 104), (cx + 38, cy - 66)]; L += [(c, c + 1), (c + 1, c + 2), (c + 2, c), (c, c + 3), (c + 3, c + 4), (c + 4, c)]
    return np.array(P, float), L


PS, PL = pair_stars(); TL = 5.0                                                              # когда проявляются линии созвездия


def star_plan(u, v):
    rg = np.random.default_rng(21); n = len(u); mw = rg.random(n) < .62; s = rg.uniform(-1.12, 1.12, n); a = rg.normal(0, 1, n) * (38 + 30 * np.abs(np.sin(s * 5 + 1))) + 16 * np.sin(s * 9); x = 960 + s * 900 + a * .32; y = 236 - s * 150 + a
    x = np.where(mw, x, rg.uniform(-10, W + 10, n)); y = np.where(mw, y, rg.uniform(4, YH - 26, n)); bad = y > YH - 22; y[bad] = rg.uniform(10, 420, bad.sum()); rk = np.argsort(np.argsort(v)) / n; t0 = KISS + 1.9 * rk + rg.uniform(0, .15, n); d = rg.uniform(1.5, 2.3, n)
    big = rg.random(n) < .035; c = np.array([(255, 255, 255), (206, 222, 255), (255, 240, 200), (255, 214, 170)], float)[rg.integers(0, 4, n)]; rr = np.where(big, rg.uniform(1.9, 2.9, n), rg.uniform(.55, 1.35, n)); al = np.ones(n); near = np.array([np.hypot(PS[:, 0] - a, PS[:, 1] - b).min() for a, b in zip(x, y)]) < 13; al[near] = .30; al[np.minimum(np.hypot((x - 859) / 88, (y - 226) / 78), np.hypot((x - 1061) / 88, (y - 226) / 78)) < 1] *= .5
    i = np.argsort(-t0)[60:60 + len(PS)]; x[i], y[i] = PS.T; rr[i] = 3.7; c[i] = (255, 246, 214); al[i] = 1; rr[near & (rr > 1.4) & (al < 1)] = 1.0; return dict(x=x, y=y, t0=t0, d=d, r=rr, c=c, al=al, ph=rg.uniform(0, 6.28, n), sw=rg.uniform(.6, 1.4, n))


def star_ready():
    global STAR
    if STAR is None: P = BK["F"][-1][2]; STAR = star_plan(P[:, 0].astype(float), P[:, 1].astype(float))


def star_pos(q, u, v):
    S = STAR; w = np.clip((q - S["t0"]) / S["d"], 0, 1); e = w * w * (3 - 2 * w); x0, y0 = 960 + u, YH + v; a = 2.1 * S["sw"] * np.sin(np.pi * e); x = x0 + (S["x"] - x0) * e; y = y0 + (S["y"] - y0) * e; dx, dy = x - 960, y - 300; k = np.sin(np.pi * e)
    return x + (np.cos(a) * dx - np.sin(a) * dy * 1.2 - dx) * k * .55, y + (np.sin(a) * dx * .5 + np.cos(a) * dy - dy) * k * .35, w, e


def chips(im, q, D):
    """Стекло разлетелось блёстками с контура колб."""
    if not 0 < q < 1.4: return
    rg = np.random.default_rng(5); n = 260; a = rg.uniform(0, 6.28, n); s = np.where(rg.random(n) < .5, -1.0, 1.0); c, d = np.cos(a), np.sin(a); w = rg.uniform(50, 430, n); cc = HN + math.sqrt(R * R - D * D / 4); x = 960 + R * c + c * w * q; y = YH + s * cc + R * d + (d * w - 150) * q + 420 * q * q; z = 1 - q / 1.4
    dots(im, x, y, rg.uniform(.8, 2.8, n) * z, np.tile([[255., 250., 236.]], (n, 1)), np.full(n, z ** .7) * (.6 + .4 * np.sin(q * 30 + a * 9)))


def stars(im, q, u, v, r, fam, t):
    S = STAR; x, y, w, e = star_pos(q, u, v); m = w > 0; ja = 1 - float(sm((q - KISS) / .10)); Q = scene(im, t, 4, u[~m], v[~m], r, fam[~m], DS[4], 0.0, .55 * math.exp(-max(0, q - KISS) * 5) * (q > KISS), ja)
    tw = .72 + .28 * np.sin(t * (1.5 + S["sw"] * 2) + S["ph"]); tw = np.where(S["r"] == 3.7, .9 + .1 * tw, tw); al = np.where(w >= 1, tw, 1.0) * (1 - (1 - S["al"]) * e); rr = r + (S["r"] - r) * e; cc = FAM[fam] * (1 - e[:, None]) + S["c"] * e[:, None]; cc = cc + (255 - cc) * .35
    gl = np.zeros((H // 8, W // 8, 3), np.float32); o = m & (x > 0) & (x < W) & (y > 0) & (y < H); np.add.at(gl, ((y[o] / 8).astype(int), (x[o] / 8).astype(int)), (cc[o] * (rr[o] ** 2 * al[o] / 64 * (1.6 + 2.2 * (1 - e[o])))[:, None]).astype(np.float32)); add3(im, cv2.resize(cv2.GaussianBlur(gl, (0, 0), 1.2) * 1.3 + cv2.GaussianBlur(gl, (0, 0), 6) * 1.6, (W, H), interpolation=cv2.INTER_LINEAR), 1.0)
    ab = m & (y < YH - 2); yr = 2 * YH - y[ab]; wv = lambda a, b: a + Q[np.clip((b - YH).astype(int), 0, H - YH - 1), np.clip(a, 0, W - 1).astype(int)] * .9; dots(im, wv(x[ab], yr), yr, rr[ab] * .95, cc[ab], al[ab] * .42 * np.clip((yr - YH) / 26, 0, 1)); dots(im, x[m], y[m], np.maximum(.35, rr[m] - .3), cc[m], al[m])
    for i, (a, b) in enumerate(PL):                                                       # линии созвездия — одна за другой
        z = float(np.clip((q - TL - .022 * i) / .30, 0, 1))
        if z > 0: g = np.linspace(0, z, 34); X, Y = PS[a, 0] + (PS[b, 0] - PS[a, 0]) * g, PS[a, 1] + (PS[b, 1] - PS[a, 1]) * g; c = np.tile([[255., 236., 190.]], (34, 1)); dots(im, X, Y, np.full(34, .9), c, np.full(34, .62)); dots(im, wv(X, 2 * YH - Y), 2 * YH - Y, np.full(34, .9), c, np.full(34, .20))
    chips(im, q - KISS, DS[4]); w = q - KISS
    if 0 < w < 1.3: z = float(sm(w / .12)) * (1 + .25 * math.exp(-w * 9)); blit(im, heart(), 32., 32., 960., YH - 205. - 50 * w, 0., 1.25 * z, float(1 - sm((w - .8) / .5)), 0, 0., 0., 0.)


def hud(im, t, k):
    m = BK["marks"]; te = BK["t_end"]; sp = [q for q, _ in m["split"] if q <= t]; n = NS[len(sp)]; e = 1 + .22 * math.exp(-(t - sp[-1]) * 8) if sp else 1.0; a = win(t, -.5, te + KISS); put(im, [(f"{n:,}", False)], 118, 250, 62, a, "c", e); put(im, [("MARBLES", False)], 30, 250, 200, a, "c"); put(im, [(f"SUNSET {k + 1} / 5", True)], 30, 250, 242, a, "c")
    if t > te + KISS + .3: q = int((star_pos(t - te, BK["F"][-1][2][:, 0].astype(float), BK["F"][-1][2][:, 1].astype(float))[2] >= 1).sum()); a = win(t, te + KISS + .5, te + TS + 1); put(im, [(f"{q:,}", False)], 118, 250, 62, a, "c"); put(im, [("STARS", True)], 30, 250, 200, a, "c")
    f1 = m["end"][0]; s4 = m["split"][-1][0]
    for ls, a, b in ((["What if the sun", "was a jar", "*of marbles?"], -.5, f1 - .1), (["Flip the world.", "*Every marble splits."], f1 + .15, m["start"][1] + 2.6), (["Marbles…", "*to sand."], s4, s4 + 3.2), (["So that's where", "*stars come from."], te + 2.2, te + TS + 1)): put(im, [(q.lstrip("*"), q[0] == "*") for q in ls], 50, 1330, 50, win(t, a, b))


PK = .42; WY = np.linspace(HN, 2 * R + 40, 240)


def warm():
    global BK, SEA, PSP, TONE, LT
    BK = baked(); LT = light(); SEA = SS.Sea(yh=YH, sr=1.0, suny=[3000] * 8, pad=PAD); TONE = tones(); PSP = {}; side = {q[0]: q[3] for q in CAST}
    for nm, (a, r, px, py, _) in SS.People().s.items():
        if nm in side: q = lambda z: np.ascontiguousarray(cv2.resize(z, None, fx=PK, fy=PK, interpolation=cv2.INTER_AREA)); PSP[nm] = (q(a), q(r), px * PK, py * PK)
    star_ready(); te = BK["t_end"]; [frame(int(q * FPS)) for q in (1.0, BK["marks"]["split"][0][0], te + 2.0, te + 5.6)]


def TEND(): return BK["t_end"] + TS


# ================= звук: только события =================
def audio(path):
    """Каждый закат — свой материал шаров (стекло → дерево и стекло → фарфор и капли → бисер → песчинки) и та же мелодия из 16 нот,
    на ступень выше: нота звучит, когда через горлышко прошла очередная 1/16 шаров. Между событиями — тишина."""
    import asmr as A
    te = BK["t_end"]; mk = BK["marks"]; M = A.Mix(TEND()); rg = np.random.default_rng(8); PEN = [0, 2, 4, 7, 9]; sc = lambda i: PEN[i % 5] + 12 * (i // 5); KEY = [12, 14, 16, 17, 19]; TH = [64, 67, 69, 72, 69, 67, 64, 62, 64, 67, 62, 64, 60, 62, 57, 60]
    grain = lambda f: A._n(A._modes(round(f, -2), ((1, 1, .0030), (1.63, .5, .0018)), .022, seed=int(f) % 7)); H_ = np.array(BK["hits"]); N = len(BK["F"])
    for w, (rate, ref, g0) in enumerate(((15, 420, .62), (24, 420, .46), (36, 420, .36), (56, 420, .30), (84, 420, .25))):          # стуки: самый сильный в каждом коротком окне
        h = H_[H_[:, 4] == w]; b = (h[:, 0] * rate).astype(int); last = -9.0
        for q in np.unique(b):
            e = h[b == q]; t, x, y, v, _, th = e[np.argmax(e[:, 3])]
            if t - last < .55 / rate: continue
            last = t; k = BK["F"][min(N - 1, int(t * FPS))][0]; px = (x * math.cos(th) - y * math.sin(th)) * (-1 if k % 2 else 1) / 330; g = g0 * min(1.5, v / ref) ** .8 * rg.uniform(.75, 1.05); i = int(rg.integers(0, 9)); c = rg.random()
            if w == 0: s = A.marble(round(rg.uniform(.8, 1.0), 1), i); v > 330 and M.add(A.thump(78, .05), t, g * .55, px, .06, "низ")
            elif w == 1: s = A.wood(int(rg.choice([76, 79, 81, 84])), i) if c < .45 else A.marble(round(rg.uniform(.5, .7), 1), i)
            elif w == 2: s = A.plip(round(rg.uniform(1500, 2700), -2), .6, i % 6) if c < .30 else A.ceramic(round(rg.uniform(.1, .4), 1), i)
            elif w == 3: s = A.click(int(rg.integers(100, 107)), i) if c < .25 else A.marble(round(rg.uniform(0, .3), 1), i)
            else: s = grain(rg.uniform(3600, 8200))
            M.add(s, t, g, px, .10, "шар")
    S_ = np.array(mk["share"])
    for w in range(5):                                                                     # мелодия заката
        q = S_[S_[:, 1] == w]
        for j, n in enumerate(TH):
            i = np.argmax(q[:, 2] >= (j + .6) / 16) if (q[:, 2] >= (j + .6) / 16).any() else -1
            t = q[i, 0]; n += KEY[w]; x = .35 * (-1) ** j; M.add(A.glass(n, j % 5), t, .30, x, .40, "мелодия")
            if w == 1: M.add(A.plip(round(A.hz(n + 12), -1), .3, j % 6), t + .01, .10, -x, .35, "мелодия")
            if w == 2: M.add(A.wood(n, j % 5), t, .22, x, .3, "мелодия")
            if w >= 3: M.add(A.glass(n + 12, j % 5), t + .012, .11, -x, .45, "мелодия")
            if w == 4 and j % 4 == 0: M.add(A.glass(n - 5, j % 5), t + .02, .13, 0, .45, "мелодия")
    ang = lambda a: next(j / 240 for j in range(400) if turn_angle(j / 240) >= a)
    for k in range(4):                                                                     # переворот мира
        t0 = mk["end"][k]; sg = -1 if k % 2 else 1
        for j, a in enumerate((.12, .5, .95, 1.45, 1.95, 2.45, 2.9)): M.add(A.glass(60 + KEY[k + 1] + sc(j), j), t0 + ang(a), .17, sg * (-.8 + .27 * j), .5, "переворот")
        M.add(A.thump(50, .15), t0 + ang(.2), .42, 0, .08, "переворот"); M.add(A.thump(58, .12), t0 + ang(3.0), .46, 0, .08, "переворот"); M.add(A.squish(k), t0 + ang(.35), .22, -.3, .2, "моти"); M.add(A.boop(64 + k, k), t0 + ang(2.95), .20, -.25, .2, "моти"); M.add(A.boop(69 + k, k + 3), t0 + ang(2.95) + .07, .18, .25, .2, "моти")
        ts = mk["split"][k][0]
        for j in range(14): M.add(A.pop(round(520 * 2 ** (sc(int(rg.integers(0, 9))) / 12) * (1 + .22 * k)), j % 9), ts + .007 * j + rg.uniform(0, .004), .34 * (1 - .035 * j), rg.uniform(-.8, .8), .22, "деление")
    for j, n in enumerate((62, 67)): M.add(A.boop(n, j), te + .30 + .03 * j, .42, -.3 + .6 * j, .2, "моти")                # прыжок, поцелуй — и звон
    tk = te + KISS; M.add(A.squish(7), tk, .50, 0, .3, "моти"); M.add(A.boop(74, 5), tk + .02, .30, 0, .3, "моти"); M.add(A.crackle(.30, 34, 3), tk + .03, .42, 0, .35, "звон")
    for j, n in enumerate((84, 88, 91, 96, 100, 103)): M.add(A.glass(n, j), tk + .03 + .018 * j, .26, -.6 + .24 * j, .5, "звон")
    for j in range(16): M.add(A.ceramic(0, j % 9), tk + .12 + .9 * rg.random() ** 1.6, .15 * rg.uniform(.5, 1), rg.uniform(-.8, .8), .35, "звон")
    t = tk + .10
    while t < tk + 3.0: u = (t - tk) / 3.0; M.add(grain(3000 + 5600 * u + rg.uniform(-500, 500)), t, .22 * (1 - u) ** .8, rg.uniform(-.7, .7), .30, "песок вверх"); t += (.012 + .035 * u) * rg.uniform(.6, 1.4)
    star_ready(); o = np.argsort(STAR["t0"] + STAR["d"]); ar = (STAR["t0"] + STAR["d"])[o]; last = 0.0
    for a, i in zip(ar, o):                                                                # звёзды зажигаются: редкие высокие ноты
        if a - last > .075 + .05 * rg.random(): last = a; M.add(A.glass(84 + sc(int(rg.integers(0, 9))), int(i) % 7), te + a, .13 * rg.uniform(.6, 1.1), float(np.clip((STAR["x"][i] - 960) / 960, -1, 1)), .6, "звезда")
    for i in range(0, len(PL), 2): M.add(A.marble(.1, i % 9), te + TL + .022 * i, .13, (PS[PL[i][0], 0] - 960) / 400, .35, "созвездие")
    for j, n in enumerate((76, 79, 81, 84, 88)): M.add(A.glass(n, j), te + TL + .19 * j, .22, -.4 + .2 * j, .5, "созвездие")
    for j, n in enumerate((60, 72, 79, 84)): M.add(A.glass(n, j), te + TL + 1.15 + .02 * j, .20, -.3 + .2 * j, .6, "созвездие")
    for i, q in enumerate(CAST): [M.add(A.plip(round(rg.uniform(800, 1500), -1), .5, j % 6), te + KISS + .5 + (j - i * .37) / 1.6, .05, (q[1] - 960) / 960, .25, "люди") for j in range(1, 6) if (j - i * .37) > .2]
    n = M.save(path); print("звук:", ", ".join(f"{a} {b}" for a, b in n.items()), flush=True)


if __name__ == "__main__":
    import time
    a = time.time(); warm(); m = BK["marks"]; print("подготовка", round(time.time() - a, 1), "с; старт", [round(q, 2) for q in m["start"]], "пусто", [round(q, 2) for q in m["end"]], "деления", [round(q, 2) for q, _ in m["split"]], "конец", round(TEND(), 2), "ударов", len(BK["hits"]), flush=True)
    d = [np.abs(np.diff(1 + 5.9 * (1 - LT[k, :, 0]) ** .85)).max() for k in range(5)]; print("самый резкий шаг света за кадр (из 7):", [round(float(q), 3) for q in d], flush=True)
    if sys.argv[1] == "stills": stills(frame, [float(v) for v in sys.argv[2].split(",")], sys.argv[3])
    if sys.argv[1] == "audio": audio(sys.argv[2])
    if sys.argv[1] == "render": render(frame, TEND(), audio, sys.argv[2])
    if sys.argv[1] == "speed":
        for q in (2, m["split"][0][0], 14, m["split"][3][0], TEND() - 1): a = time.time(); frame(int(q * FPS)); print(round(q, 2), "с:", round((time.time() - a) * 1000), "мс")
