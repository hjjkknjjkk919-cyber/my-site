"""Обложки «Зубастый» и «Ножницы» прямо из кадров первой сцены: слева настоящее начало (1 шарик), справа настоящий полный кадр (ровно столько, сколько написано).
Рисунок и цвета — из самой симуляции. Число «Монстра» выбрал пользователь 25.12.2026: 7,370; лишние шары убраны, куча заново утрясена той же физикой, нарисовано ровно столько, сколько написано.
python3 s4_cover.py [maw|shears] → out/s2d04|s2d05/cover_v2.jpg|cover_v1.jpg"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
import maw_art as MA
import s3_base as B
import shears_art as SA
from thumbs_trap import H, HW, W, fat

K = 3; YELLOW, WHITE = (255, 219, 74), (255, 255, 255); COUNT = dict(maw=7370, shears=16384); NAME = dict(maw="s2d04/cover_v2.jpg", shears="s2d05/cover_v1.jpg")


def holes(P, r, c, lim):
    """Сколько в куче дырок размером с шар: точки, до которых от любого шара дальше 1,45 радиуса (меньше lim от центра, чтобы не считать край)."""
    from scipy.spatial import cKDTree
    g = np.stack(np.meshgrid(np.arange(c[0] - lim, c[0] + lim, 1.0), np.arange(c[1] - lim, c[1] + lim, 1.0)), -1).reshape(-1, 2); g = g[np.hypot(*(g - c).T) < lim]; d = cKDTree(P).query(g, workers=2)[0]; g = g[d > 1.45 * r]; n = 0
    while len(g): g = g[np.hypot(*(g - g[0]).T) > 1.5 * r]; n += 1
    return n


def fewer(S, i, n, tries=14):
    """Та же пасть, но шаров ровно n: лишние убраны поровну отовсюду, остальные дорастают до прежней общей площади, и физика сцены утрясает кучу заново.
    Каждая попытка сначала перетряхивает кучу по-своему; берём ту, где меньше всего дырок."""
    import s4_maw as M
    from s4_kit import ease, step
    p, r, j = S.at(i); w = np.array(M.wall(float(S.z["rho"][i])), float); h = 1 / 60 / M.SUB; a = np.ones(M.NT, np.bool_); hits = np.zeros((9, 6)); best = None; c = np.array(M.C)
    for sd in range(tries):
        g = np.random.default_rng(sd); k = np.sort(g.permutation(len(p))[:n]); P, V, r0, r1 = p[k].copy(), g.normal(0, 60, (n, 2)), r[k], r[k] * math.sqrt(len(p) / n); on, st, fr = np.ones(n, np.bool_), np.zeros(n, np.int64), np.zeros(n, np.int64)
        for q in range(130 * M.SUB):
            u = q / (130 * M.SUB); R = r0 * .97 + (r1 - r0 * .97) * ease(u / .75)
            if u < .6 and q % 24 == 0: V += g.normal(0, 45, (n, 2))             # встряска, пока шары ещё чуть мельче места
            step(P, V, R, on, st, fr, n, h, M.G, 0, w, a, 16, .25, 90.0, .975, .12, 11.0, hits, 9, 0.0, 90.0)
        v = holes(P, r1.mean(), c, float(S.z["rho"][i]) - M.MA.L1 * M.Z)
        if best is None or v < best[0]: best = (v, P.copy(), R, j[k], sd)
    print("дырок в куче:", best[0], "попытка", best[4]); return best[1:4]


def panel(kind, full):
    """Половина обложки: шары в тройном размере, поверх — рисунок сцены; центр круга ниже середины, сверху надпись."""
    import s4_maw, s4_shears
    M = dict(maw=s4_maw, shears=s4_shears)[kind]; S = M.Scene(); c0 = np.array(M.C if kind == "maw" else (B.CX, B.CY)); R0 = 486 if kind == "maw" else B.R; cy, R = (624.0, 440.0) if kind == "maw" else (606.0, 462.0); cx = 477.0; z = R / R0
    i = int((S.done + .30) * 60) if kind == "maw" and full else int((float(S.z["done"]) + .50) * 60) if full else 0
    p, r, j = fewer(S, i, COUNT[kind]) if full and kind == "maw" else S.at(i); col = S.colors(i, p, j) if kind == "maw" else S.tint(i, p[:, 1], S.z["hue"][j]); k = K * z; f = np.zeros((H * K, HW * K, 3), np.float32); q = (p - c0) * k + np.array([cx, cy]) * K
    if not full: q = np.array([[cx, cy + (0 if kind == "maw" else -110)]]) * K; r = np.array([50.0 / z])
    if kind == "maw":
        t = np.asarray(Image.fromarray(np.clip(MA.throat(HW, H, cx, cy, R / MA.MR), 0, 255).astype(np.uint8)).resize((HW * K, H * K), Image.BILINEAR), np.float32); f += t
    else:
        y, x = np.mgrid[0:H * K, 0:HW * K]; f += (np.clip(3.3 * K / 2 + .5 + .8 * K - np.abs(np.hypot(x - cx * K, y - cy * K) - (R + 2.5) * K), 0, 1)[..., None] * 255).astype(np.float32)
    B.splat(f, q[:, 0], q[:, 1], r * k, col); im = Image.new("RGBA", (HW * K, H * K), (0, 0, 0, 0))
    if kind == "maw": Z = R / MA.MR; MA.body(im, K, (cx, cy), Z, MA.RHO * Z, (), 0.0); MA.eyes(im, K, (cx, cy), Z, (0.0, .25) if full else (0.0, .55), 0.0 if full else .42, 0.0 if full else 1.0, 1.0 if full else 0.0, 0.0)
    else: Z = R / 464; SA.draw(im, K, (cx, cy + 279 * Z), SA.OPEN, Z)
    a = np.asarray(im, np.float32); g = a[..., 3:] / 255; return Image.fromarray(np.clip(f * (1 - g) + a[..., :3] * g, 0, 255).astype(np.uint8)).resize((HW, H), Image.LANCZOS), len(p)


def cover(kind):
    l, n1 = panel(kind, False); r, n = panel(kind, True); assert n1 == 1 and n == COUNT[kind], (n1, n); im = Image.new("RGB", (W, H), WHITE); im.paste(l, (0, 0)); im.paste(r, (W - HW, 0)); fat(im, 477, 32, "1 BALL", 150, WHITE); fat(im, W - 477, 34, f"{n:,} BALLS", 128 if n < 10000 else 118, YELLOW); return im


if __name__ == "__main__":
    for k in sys.argv[1:] or ("maw", "shears"): cover(k).save(B.HERE / "out" / NAME[k], quality=93); print(k, COUNT[k], NAME[k])
