"""Радужная волна для второго экрана обложки «Удильщика» (разметка пользователя 29.12.2026: на втором экране «КРАСИВЕЕ», экран шире).
Физика та же, что в сцене 1 (s7_grow.step): 3,350 шаров лежат у правой стенки (круг качнуло на lean градусов) и волной взлетают вверх; гребень загибается над головой рыбы. Цвет шар получает, пока куча лежит ровно (сверху красный, снизу фиолетовый), поэтому полосы радуги гнутся вместе с волной.
python3 s7_wave.py [размер рыбы] [скорость] [наклон] [сколько места занято] → out/s2d07/wave.npz и лист кадров wave_sheet.jpg"""
import math, sys
import cv2
import numpy as np
import s3_base as B
import s7_grow as G
from s3_base import CX, CY, R

N = 3350; F = G.OUT / "wave.npz"; HUE = [0, .10, .22, .42, .60, .76, .90, 1], [.0, .055, .145, .34, .50, .63, .77, .86]


def wave(s=.62, v=1500.0, lean=35.0, fill=.60, jaw=8.0, seed=3, end=.5, out=F):
    T, M = G.table(); U, Fw = G.stream(), G.water(); p = G.pose(s); rg = np.random.default_rng(seed); y, x = np.mgrid[0:1080:2, 0:1920:2]; q = np.stack([x.ravel(), y.ravel()], 1).astype(float); q = q[np.hypot(*(q - (CX, CY)).T) < R - 6]; d = np.array([G.sd(T, jaw, float(a), float(b), p)[0] for a, b in q]); q = q[d > 6]; free = len(q) * 4; r = math.sqrt(free * fill * .865 / (math.pi * N)); q = q[np.argsort(-q[:, 1] + rg.uniform(-120, 120, len(q)))]; P = q[rg.permutation(int(len(q) * .8))[:N]].copy(); V = np.zeros((N, 2)); Rr = np.full(N, r); st = np.zeros(N, np.int64); hits = np.zeros((10, 6)); h = 1 / 240; out_ = []
    a = math.radians(lean); c, e = math.cos(a), math.sin(a)
    def go(k, damp, bounce, side=0.0):
        for _ in range(k): V[:, 0] += side * h; G.step(T, U, Fw, P, V, Rr, st, N, jaw, jaw, p, p, h, 0.0, bounce, damp, 10, hits, 0, G.G * (c if side else 1), 0.0, 17.0)
    go(700, .985, .0, G.G * e + 1e-9); k = np.argsort(np.argsort(P[:, 1] * c + P[:, 0] * e)) / (N - 1); hue = np.interp(k, *HUE) + rg.uniform(-.010, .010, N); D = P - (CX, CY); V[:] = np.stack([D[:, 1], -D[:, 0]], 1) * v / R
    for f in range(int(end * 60)): out_.append(P.copy()); go(4, .9985, .15)
    np.savez_compressed(out, P=np.array(out_, np.float32), r=r, hue=hue, s=s, jaw=jaw); print("радиус", round(r, 2), "место", free, "кадров", len(out_)); return out


if __name__ == "__main__":
    a = [float(v) for v in sys.argv[1:]]; f = G.OUT / f"wave_{'_'.join(sys.argv[1:]) or 'x'}.npz"; wave(*a, out=f); z = np.load(f); S = G.Fish(); T = []
    for i in range(0, len(z["P"]), 5):
        c = np.zeros((1080, 1920, 3), np.float32); B.ring(c); p = G.pose(float(z["s"])); S.begin(p, float(z["jaw"]), 0.0, 0.0, np.array([[-1.12, .22, .46, 0.0], [-.86, .44, .24, 0.0]]), np.array([[*G.EYE, .150], [*G.FAR, .105]]), 0.0); S.skin(c, "back"); S.skin(c, "inside"); q = z["P"][i].astype(float); B.splat(c, q[:, 0], q[:, 1], np.full(len(q), float(z["r"])), B.hue_rgb(z["hue"] % 1).astype(np.float32)); S.skin(c, "far"); S.turned(c, "lure", 0.0, G.LROOT); S.skin(c, "skin"); S.turned(c, "paw", 0.0, G.PROOT); S.turned(c, "low", float(z["jaw"]), G.A.HINGE); S.turned(c, "up", 0.0, G.A.HINGE)
        k = cv2.resize(c[:, 640:1860].clip(0, 255).astype(np.uint8)[..., ::-1], None, fx=.33, fy=.33, interpolation=cv2.INTER_AREA).copy(); cv2.putText(k, f"{i}", (6, 22), 0, .6, (255, 255, 255), 1, cv2.LINE_AA); T.append(k)
    while len(T) % 3: T.append(np.zeros_like(T[0]))
    cv2.imwrite(str(f.with_suffix(".jpg")), np.vstack([np.hstack(T[i:i + 3]) for i in range(0, len(T), 3)]), [1, 80]); print(f.with_suffix(".jpg"))
