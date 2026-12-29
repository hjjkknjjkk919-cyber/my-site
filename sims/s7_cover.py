"""s2d07 «Удильщик»: обложка (слева маленькая рыба и 1 шарик, справа она выросла и круг полон). Рыба — angler.py, первый кадр сцены — s7_grow.py still 0.
python3 s7_cover.py [сколько шаров] → out/s2d07/cover_angler_v6.jpg (без метаданных)"""
import sys
import cv2
import numpy as np
from PIL import Image
import angler as A
import clean_meta
from s3_base import HERE, H, W, hue_rgb, splat
from s7_trail import comet, flown
from thumbs_trap import C0, HW, RC, fat, heap

OUT = HERE / "out" / "s2d07"; WHITE = (255, 255, 255); YEL = (255, 219, 74); BALL = (.17, -.39); FLY = (-480, 500); SMALL = .46; ANCHOR = np.array([-.707, .707])      # первый шарик и размер рыбы слева: как в первом кадре, чуть крупнее; растёт от точки на круге


def ringed(w, h, c, r, lw): y, x = np.mgrid[0:h, 0:w]; a = np.clip(lw / 2 + .5 - np.abs(np.hypot(x + .5 - c[0], y + .5 - c[1]) - r), 0, 1)[..., None]; return (a * 255).repeat(3, 2).astype(np.float32)


def rainbow(q): y0, y1 = q[:, 1].min(), q[:, 1].max(); h = np.interp((q[:, 1] - y0) / (y1 - y0), [0, .10, .22, .42, .60, .76, .90, 1], [.0, .055, .145, .34, .50, .63, .77, .86]) + np.random.default_rng(4).uniform(-.012, .012, len(q)); return hue_rgb(h % 1).astype(np.float32)


def dusk(q, jaw):
    """В глубине пасти шары темнее: белые зубы видно сразу."""
    a = np.radians(-jaw); d = A.LO - A.HINGE; lo = np.stack([d[:, 0] * np.cos(a) - d[:, 1] * np.sin(a), d[:, 0] * np.sin(a) + d[:, 1] * np.cos(a)], 1) + A.HINGE; M = np.zeros((H, HW), np.uint8); cv2.fillPoly(M, [np.round(np.vstack([A.UP, lo[::-1]]) * RC + C0).astype(np.int32)], 1); p = np.round(q * RC + C0).astype(int); m = M[p[:, 1].clip(0, H - 1), p[:, 0].clip(0, HW - 1)] > 0; return np.where(m, .30 + .42 * A.ss(.30, 1.0, np.hypot(*(q - A.HINGE).T)), 1.0).astype(np.float32)


def half(n, jaw, nod, sway, ball=None, s=1.0, style=3):
    """Половина обложки: рыба, круг и n шаров (или один шарик ball)."""
    u = 2 * RC; L = A.layers(u); back, front = A.pose(L, u, jaw, nod, sway); f = ringed(HW, H, C0, RC, 5.0); c, r_ = np.array(C0, float) + ANCHOR * RC * (1 - s), RC * s; [A.stamp(f, q, u, c, r_) for q in back]
    if n:
        m = np.zeros((H, HW, 3), np.float32); [A.stamp(m, front[i][..., 3:].repeat(4, 2), u, C0, RC) for i in A.SKIN]; d = cv2.distanceTransform((m[..., 0] < 128).astype(np.uint8), cv2.DIST_L2, 5)
        fl = lambda p: d[np.clip(p[:, 1], 0, H - 1).astype(int), np.clip(p[:, 0], 0, HW - 1).astype(int)] - 4.0; q, r = heap(n, fl); splat(f, q[:, 0], q[:, 1], np.full(n, r * 1.0), rainbow(q) * dusk((q - C0) / RC, jaw)[:, None])
    elif ball: k = RC / 506; q = C0[0] + ball[0] * RC, C0[1] + ball[1] * RC; comet(f, flown(q, (FLY[0] * k, FLY[1] * k), 1500 * k, .80), 60, .055, style=style); splat(f, np.array([q[0]]), np.array([q[1]]), np.array([60.0]), hue_rgb([.055]).astype(np.float32))
    [A.stamp(f, q, u, c, r_) for q in front]; return f


def cover(n=6700, name="cover_angler_v6.jpg"):
    im = Image.new("RGB", (W, H), WHITE)
    for f, x in ((half(0, -8, 0, 0, BALL, SMALL), 0), (half(n, 9, 1.5, 3), W - HW)): im.paste(Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)), (x, 0))
    fat(im, C0[0], 32, "1 BALL", 150, WHITE); fat(im, W - C0[0], 34, f"{n:,} BALLS", 128, YEL); im.save(OUT / name, quality=93); clean_meta.check(OUT / name); print(OUT / name, n)


if __name__ == "__main__": cover(int(sys.argv[1]) if len(sys.argv) > 1 else 6700)
