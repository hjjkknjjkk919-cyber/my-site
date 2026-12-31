"""s2d09 «Куда ударит молния?»: дом, дерево и столб с шаром. Настоящая модель пробоя (Нимейер, Пьетронеро, Висман, 1984): разряд растёт туда, где поле сильнее, поле считаем на сетке после каждого шага. Восемь ударов подряд, никто не подыгрывает.
python3 s9_bolt.py sim [зерно] | sheet | render"""
import math
import numpy as np
from numba import njit
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, W, MX, WHITE, RED, YELLOW, Fast, Rec, Log, main, segs, cells, hues, io, dot, rings, burst, shine, say, line, shape

SPEC = dict(tag="s9_bolt", idea="молния выбирает путь; слова пользователя «линии»; модель диэлектрического пробоя")
CEL = 7.0; X0, Y0 = 772.0, 40.0; NX, NY = 159, 138; GY = Y0 + NY * CEL; K = 8; GROW, FLASH = 1.62, .80; ONE = GROW + FLASH; END = K * ONE + .75; YEL = (255, 219, 71)
HOUSE, TREE, POLE = 930.0, 1335.0, 1700.0; HH, TH_, PH = 250.0, 330.0, 470.0; NAMES = ["HOUSE", "TREE", "METAL POLE", "GROUND"]


def target():
    """Что заземлено: 1 дом, 2 дерево, 3 столб, 4 земля."""
    y, x = np.mgrid[0:NY, 0:NX]; X, Y = X0 + (x + .5) * CEL, Y0 + (y + .5) * CEL; T = np.zeros((NY, NX), np.int8); T[Y > GY - CEL] = 4; h = GY - Y
    T[(np.abs(X - HOUSE) < 92) & (h < 150)] = 1; T[(np.abs(X - HOUSE) < 118 * (HH - h) / (HH - 140)) & (h >= 140) & (h < HH)] = 1; T[(np.abs(X - TREE) < 13) & (h < 160)] = 2; T[np.hypot((X - TREE) / 92, (h - 232) / 98) < 1] = 2; T[(np.abs(X - POLE) < 6) & (h < PH)] = 3; T[np.hypot(X - POLE, h - PH) < 20] = 3; return T


@njit(cache=True)
def strike(T, sx, seed, eta=1.75, cap=4200):
    np.random.seed(seed); ny, nx = T.shape; V = np.zeros((ny, nx)); B = np.zeros((ny, nx), np.bool_); par = -np.ones((cap, 2), np.int64); pos = np.zeros((cap, 2), np.int64); idx = -np.ones((ny, nx), np.int64); n = 1; pos[0, 0] = 0; pos[0, 1] = sx; B[0, sx] = True; idx[0, sx] = 0; hit = 0
    for y in range(ny):
        for x in range(nx): V[y, x] = 1.0 if T[y, x] else y / ny
    while n < cap and not hit:
        for it in range(26 if n > 1 else 260):
            for y in range(ny):
                for x in range(nx):
                    if B[y, x]: V[y, x] = 0.0; continue
                    if T[y, x]: V[y, x] = 1.0; continue
                    a = V[y - 1, x] if y > 0 else 0.0; b = V[y + 1, x] if y < ny - 1 else 1.0; c = V[y, x - 1] if x > 0 else V[y, x + 1]; d = V[y, x + 1] if x < nx - 1 else V[y, x - 1]; V[y, x] += 1.72 * ((a + b + c + d) / 4 - V[y, x])
        for step in range(3):                                                             # три новых звена на одно решение поля
            tot = 0.0; m = 0; C = np.zeros((n * 8, 4))
            for i in range(n):
                y, x = pos[i, 0], pos[i, 1]
                for dy in range(-1, 2):
                    for dx in range(-1, 2):
                        u, v = y + dy, x + dx
                        if (dy == 0 and dx == 0) or u < 0 or v < 1 or v >= nx - 1 or u >= ny or B[u, v]: continue
                        w = max(0.0, V[u, v]) / (1.0 if dx == 0 or dy == 0 else 1.414); w = w ** eta; C[m, 0] = u; C[m, 1] = v; C[m, 2] = i; tot += w; C[m, 3] = tot; m += 1
            r = np.random.random() * tot; k = 0
            while k < m - 1 and C[k, 3] < r: k += 1
            y, x = int(C[k, 0]), int(C[k, 1]); par[n, 0] = int(C[k, 2]); pos[n, 0] = y; pos[n, 1] = x; B[y, x] = True; idx[y, x] = n; n += 1
            if T[y, x]: hit = T[y, x]; break
            if n >= cap: break
    return pos[:n], par[:n, 0], hit


def sim(seed=5):
    q = np.random.default_rng(int(seed)); T = target(); L = Log(); A = {}; who = []; F = int(END * FPS)
    for k in range(K):
        sx = int(NX * (.12 + .76 * ((k * .618 + .31) % 1))); pos, par, hit = strike(T, sx, int(q.integers(1 << 30))); P = np.stack([X0 + (pos[:, 1] + .5) * CEL, Y0 + (pos[:, 0] + .5) * CEL], 1) + q.uniform(-.36, .36, (len(pos), 2)) * CEL; m = np.zeros(len(P), bool); i = len(P) - 1
        while i >= 0: m[i] = True; i = par[i]
        A[f"P{k}"], A[f"p{k}"], A[f"m{k}"] = P, par, m; who.append(hit); L(k * ONE, 0, P[0, 0], 1, k); L(k * ONE + GROW, 1, P[-1, 0], 1, hit); [L(k * ONE + GROW * (j / len(P)) ** .8, 2, P[j, 0], 1, j / len(P)) for j in range(0, len(P), 14)]
    print("удары:", [NAMES[h - 1] if h else "никуда" for h in who], "звеньев", [len(A[f"P{k}"]) for k in range(K)]); rec = Rec(); [rec.shot(cnt=int(f / FPS >= GROW) + max(0, min(K - 1, int((f / FPS - GROW) // ONE)))) for f in range(F)]; rec.save(19, who=np.array(who), ev=L.arr(), **A)


class Scene(Fast):
    NO = 19; ROWS = [[("HOUSE, TREE", WHITE)], [("OR METAL POLE?", YEL)], [("WHERE WILL", WHITE)], [("LIGHTNING STRIKE?", RED)]]; LABEL = "STRIKES"; SIZE = 80; EVERY = 1

    def setup(s):
        w = s.z["who"]; b = int(np.bincount(w, minlength=5).argmax()); s.last((K - 1) * ONE + GROW + .1, "NEVER HIDE UNDER TREES!" if b == 2 else f"{NAMES[b - 1]}: {int((w == b).sum())} OF {K}!"); s.C = hues([.72, .55, .80, .62, .48, .76, .58, .69], .62); s.sky = np.zeros((H, W, 3), np.float32); x = np.linspace(778, 1886, 90); q = (x - 778) / 1108
        shape(s.sky, [(778, 0), (1886, 0), (1886, GY + 5), (778, GY + 5)], (22, 26, 58), (128, 92, 120)); hill = lambda y, c, d: shape(s.sky, np.vstack([np.stack([x, y], 1), [(1886, GY + 5), (778, GY + 5)]]), c, d)
        hill(GY - 150 - 70 * np.sin(5.2 * q + .4) - 22 * np.sin(13 * q), (78, 70, 118), (66, 62, 104)); hill(GY - 74 - 44 * np.sin(4.1 * q + 2.6) - 12 * np.sin(17 * q), (54, 58, 96), (44, 54, 84)); shape(s.sky, [(778, GY + 2), (1886, GY + 2), (1886, H), (778, H)], (58, 128, 78), (26, 66, 44))

    def things(s, f, k, e):
        """Плоские дом, дерево и столб; в кого ударило, тот вспыхивает."""
        w = int(s.z["who"][k]) if 0 <= e < .7 else 0; g = lambda n: .75 * math.exp(-e / .22) if w == n else 0.0; mix = lambda c, n: tuple(np.array(c, float) + (255 - np.array(c, float)) * g(n)); j = 5 * math.sin(60 * e) * math.exp(-e / .15) if w else 0.0; a = HOUSE + (j if w == 1 else 0); b = TREE + (j if w == 2 else 0); c = POLE + (j if w == 3 else 0)
        shape(f, [(a - 92, GY - 150), (a + 92, GY - 150), (a + 92, GY), (a - 92, GY)], mix((228, 120, 84), 1)); shape(f, [(a - 122, GY - 142), (a, GY - HH), (a + 122, GY - 142)], mix((150, 58, 62), 1)); shape(f, [(a - 62, GY - 112), (a - 16, GY - 112), (a - 16, GY - 62), (a - 62, GY - 62)], (255, 224, 130)); shape(f, [(a + 18, GY - 96), (a + 64, GY - 96), (a + 64, GY), (a + 18, GY)], mix((96, 44, 48), 1))
        shape(f, [(b - 13, GY - 160), (b + 13, GY - 160), (b + 17, GY), (b - 17, GY)], mix((126, 82, 52), 2)); [dot(f, b + x, GY - y, r, mix(c_, 2)) for x, y, r, c_ in ((-46, 200, 52, (40, 150, 84)), (46, 200, 52, (40, 150, 84)), (0, 272, 62, (52, 176, 98)), (0, 214, 60, (46, 164, 92)))]
        shape(f, [(c - 6, GY - PH), (c + 6, GY - PH), (c + 6, GY), (c - 6, GY)], mix((176, 188, 206), 3)); dot(f, c, GY - PH, 21, mix((236, 240, 248), 3)); shape(f, [(c - 30, GY - 14), (c + 30, GY - 14), (c + 30, GY), (c - 30, GY)], mix((120, 130, 150), 3)); line(f, [(778, GY + 5), (1886, GY + 5)], 9, (120, 200, 120))

    def draw(s, f, i, t):
        k = min(K - 1, int(t / ONE)); u = t - k * ONE; e = u - GROW; FL = FLASH + .8 * (k == K - 1); P, p, m = s.z[f"P{k}"], s.z[f"p{k}"], s.z[f"m{k}"]; n = len(P); c = s.C[k]; v = (.5 + .5 * np.sin(np.arange(9) * 2.1 + 1.3 * t)); f += s.sky * (1 + .9 * math.exp(-e / .20) * (e >= 0)); [dot(f, 800 + 132 * q, 16 + 10 * v[q], 66 + 12 * v[q], (52, 58, 86)) for q in range(9)]; [dot(f, 800 + 132 * q, 4 + 10 * v[q], 54 + 12 * v[q], (78, 86, 122)) for q in range(9)]; s.things(f, k, e if e >= 0 else -1)
        j = np.arange(1, n); S = np.hstack([P[p[1:]], P[1:]]); a = np.arange(1, n) / n
        if e < 0: g = u / GROW; h = np.clip((g ** 1.25 - a) * 40, 0, 1); fr = np.exp(-np.clip(g ** 1.25 - a, 0, 1) / .05) * (h > 0); segs(f, S, np.where(m[1:], 3.6, 3.0) + 2.2 * fr, c + (255 - c) * (.38 + .55 * fr)[:, None], h * .95)
        else:
            z = math.exp(-e / .20); q = max(0.0, 1 - e / (FL - .05)); b = m[1:]; segs(f, S[~b], 2.8, c, .75 * q ** 1.5); segs(f, S[b], 20 * z + 5, c, .55 * q); segs(f, S[b], 11 * z + 3.4, c + (255 - c) * (.5 + .5 * z), q ** .7); x, y = P[-1]; shine(f, float(x), float(y), 210.0, c, z); burst(f, float(x), float(y), e, k + 1, 26, 620, (255, 236, 190), .55, 5); rings(f, float(x), float(y), e, 130, WHITE, .35, 9); w = int(s.z["who"][k]); say(f, NAMES[w - 1] + "!", {1: HOUSE, 2: TREE, 3: 1650.0, 4: MX}[w], GY - {1: HH + 60, 2: 392, 3: PH + 74, 4: 120}[w], 56, YELLOW, min(1.0, e / .08) * min(1.0, max(0.0, FL - e) / .12), stroke=5)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
