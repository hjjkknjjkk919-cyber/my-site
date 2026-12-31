"""s2d09 «Соты»: пчёлы строят круги, а не шестиугольники; тёплый воск сам стекается в углы (Karihaloo и др., 2013). 217 ячеек: шарики-строители обводят круги, волна тепла превращает их в шестиугольники, потом в каждую падает капля мёда.
python3 s9_honey.py sim | sheet | render"""
import math
import cv2
import numpy as np
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, MX, MY, WHITE, RED, Fast, Rec, Log, main, segs, cells, io, back, dot, rings, splat, shine

SPEC = dict(tag="s9_honey", idea="как круглые ячейки становятся шестиугольниками; любовь пользователя к шестиугольникам и линиям")
RHO = 29.6; T0, TB, TR = .15, 8.6, .44; TM, WV = 9.35, 1.5; TH, HN = 11.7, 4.6; END = 18.0; WAX = np.array([255., 196, 60]); HON = np.array([255., 160, 16]); YEL = (255, 219, 71)


def comb(n=8):
    """Центры ячеек по кольцам от середины."""
    P = [(0.0, 0.0)]; d = [(math.cos(math.pi / 3 * k), math.sin(math.pi / 3 * k)) for k in range(6)]
    for r in range(1, n + 1):
        x, y = d[4][0] * r, d[4][1] * r
        for k in range(6):
            for _ in range(r): P.append((x, y)); x += d[k][0]; y += d[k][1]
    return np.array(P) * 2 * RHO + (MX, MY)


def sim():
    C = comb(); n = len(C); q = np.random.default_rng(6); ts = T0 + (TB - T0) * (np.arange(n) / n) ** .84; free, last = [], []; W_ = np.zeros(n, int); fr = np.zeros((n, 3))
    for j in range(n):                                                                    # строитель берёт следующую ячейку, когда закончил прошлую
        k = next((k for k in range(len(free)) if free[k] <= ts[j] - .10), None)
        if k is None: k = len(free); free.append(0.0); a = q.uniform(0, 6.28); last.append((MX + 760 * math.cos(a), MY + 700 * math.sin(a), max(-.3, ts[j] - .5)))
        W_[j] = k; fr[j] = last[k]; free[k] = ts[j] + TR; last[k] = (C[j, 0] + RHO - 3, C[j, 1], ts[j] + TR)
    d = np.hypot(*(C - (MX, MY)).T); tm = TM + WV * d / d.max(); o = np.argsort(q.uniform(0, 1, n) + .9 * (C[:, 1].max() - C[:, 1]) / np.ptp(C[:, 1])); th = np.empty(n); th[o] = TH + HN * (np.arange(n) / n) ** .72; L = Log(); [L(ts[j], 0, C[j, 0], 1, j / n) for j in range(n)]; [L(tm[j], 1, C[j, 0], 1, d[j] / d.max()) for j in range(n)]; [L(th[j] + .26, 2, C[j, 0], 1, q.uniform()) for j in range(n)]
    rec = Rec(); t = np.arange(int(END * FPS)) / FPS; [rec.shot(cnt=v) for v in np.maximum(1, np.searchsorted(ts + TR, t, "right"))]; rec.save(18, C=C, ts=ts, tm=tm, th=th, fr=fr, ev=L.arr()); print("ячеек", n, "строителей", len(free), "последняя капля", round(float(th.max()), 2))


class Scene(Fast):
    NO = 18; ROWS = [[("BEES BUILD", WHITE)], [("CIRCLES.", YEL)], [("HOW DO THEY", WHITE)], [("BECOME HEXAGONS?", RED)]]; LABEL = "CELLS"; SIZE = 82; EVERY = 1

    def setup(s): a = np.linspace(0, 2 * np.pi, 49); s.a = a; s.hex = 1 / np.cos((a + np.pi / 6) % (np.pi / 3) - np.pi / 6); h = cv2.convexHull(s.z["C"].astype(np.float32))[:, 0]; c = np.stack([np.cos(a), np.sin(a)], 1); s.plate = [cv2.convexHull(np.concatenate([v + r * c for v in h]).astype(np.float32))[:, 0] for r in (RHO + 26, RHO + 18)]; s.last(TM + WV + .3, "WARM WAX FLOWS!")

    def draw(s, f, i, t):
        C, ts, tm, th = s.z["C"], s.z["ts"], s.z["tm"], s.z["th"]; u = np.clip((t - ts) / TR, 0, 1); m = np.clip((t - tm) / .55, 0, 1); b = np.asarray(back(m, 1.6)); a = s.a; S, W_, K = [], [], []; hot = np.exp(-((t - tm - .2) / .28) ** 2) if t > TM - .5 else np.zeros(len(C))
        shape(f, s.plate[0], (150, 98, 34)); shape(f, s.plate[1], (112, 70, 22), (94, 58, 18))      # вощина: лист воска, на котором пчёлы строят соты
        h = np.clip((t - th - .24) / .30, 0, 1)
        if (h > 0).any():                                                                  # мёд: капля расплывается по ячейке
            j = np.flatnonzero(h > 0); g = np.asarray(back(h[j], 1.4)); r = (RHO - 3.0) * g[:, None] * (1 + (s.hex[None, :48] - 1) * np.clip(h[j] * 1.5 - .5, 0, 1)[:, None]); V = np.stack([C[j, 0, None] + r * np.cos(a[:48]), C[j, 1, None] + r * np.sin(a[:48])], -1).reshape(-1, 2); fl = np.exp(-(t - th[j] - .24) / .35); cells(f, V, np.arange(len(j) + 1) * 48, HON + (np.array([255., 236, 170]) - HON) * (.55 * fl + .16 * (.5 + .5 * np.sin(2.4 * t + .012 * C[j, 0] + .009 * C[j, 1])))[:, None])
        for j in np.flatnonzero(u > 0): k = max(1, int(round(48 * u[j]))); r = (RHO - 3.2) * (1 - b[j]) + (RHO - .4) * s.hex[: k + 1] * b[j]; P = np.stack([C[j, 0] + r * np.cos(a[: k + 1]), C[j, 1] + r * np.sin(a[: k + 1])], 1); S.append(np.hstack([P[:-1], P[1:]])); W_.append(np.full(k, 5.6 + 1.5 * hot[j])); K.append(np.tile(WAX + (np.array([255., 250, 225]) - WAX) * .8 * hot[j], (k, 1)))
        if S: segs(f, np.concatenate(S), np.concatenate(W_), np.concatenate(K))
        z = np.flatnonzero((u > 0) & (u < 1)); q = np.flatnonzero((t < ts) & (t > s.z["fr"][:, 2])); X = [np.stack([C[z, 0] + (RHO - 3) * np.cos(6.2832 * u[z]), C[z, 1] + (RHO - 3) * np.sin(6.2832 * u[z])], 1)] if len(z) else []
        if len(q): F_ = s.z["fr"][q]; k = np.asarray(io((t - F_[:, 2]) / np.maximum(.05, ts[q] - F_[:, 2])))[:, None]; X.append(F_[:, :2] * (1 - k) + (C[q] + (RHO - 3, 0)) * k)
        if X: X = np.concatenate(X); [shine(f, float(x), float(y), 34.0, np.array([255., 220, 120]), .5) for x, y in X[:40]]; splat(f, X[:, 0], X[:, 1], np.full(len(X), 11.5), np.full((len(X), 3), (255., 214, 40))); splat(f, X[:, 0], X[:, 1], np.full(len(X), 6.0), np.full((len(X), 3), (60., 36, 10)))
        d = np.flatnonzero((t >= th - .20) & (t < th + .25))
        if len(d): k = np.clip((t - th[d] + .20) / .45, 0, 1) ** 1.6; y = -30 + (C[d, 1] + 30) * k; splat(f, C[d, 0], y, np.full(len(d), 12.0), np.full((len(d), 3), (255., 196, 70)))
        e = t - (TH + HN + .55)
        if e > 0: rings(f, MX, MY, e, 560, WAX, .6, 12)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
