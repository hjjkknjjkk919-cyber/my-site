"""s2d07 «Удильщик»: обложка (слева 1 шарик у пасти, справа круг полон) и первый кадр сцены 1 с подписью. Рыба — angler.py.
python3 s7_cover.py cover [сколько шаров] | scene → out/s2d07/cover_angler_v2.jpg, scene_angler_v2.jpg (без метаданных)"""
import sys
import cv2
import numpy as np
from PIL import Image
import angler as A
import clean_meta
from s3_base import CX, CY, F1, F2, HERE, R, RED, H, W, font, hue_rgb, over, splat, text
from thumbs_trap import C0, HW, RC, fat, heap

OUT = HERE / "out" / "s2d07"; WHITE = (255, 255, 255); YEL = (255, 219, 74); BALL = (.470, -.115)      # первый шарик: под огоньком, над передним клыком


def ringed(w, h, c, r, lw): y, x = np.mgrid[0:h, 0:w]; a = np.clip(lw / 2 + .5 - np.abs(np.hypot(x + .5 - c[0], y + .5 - c[1]) - r), 0, 1)[..., None]; return (a * 255).repeat(3, 2).astype(np.float32)


def rainbow(q): y0, y1 = q[:, 1].min(), q[:, 1].max(); h = np.interp((q[:, 1] - y0) / (y1 - y0), [0, .10, .22, .42, .60, .76, .90, 1], [.0, .055, .145, .34, .50, .63, .77, .86]) + np.random.default_rng(4).uniform(-.012, .012, len(q)); return hue_rgb(h % 1).astype(np.float32)


def dusk(q, jaw):
    """В глубине пасти шары темнее: белые зубы видно сразу."""
    a = np.radians(-jaw); d = A.LO - A.HINGE; lo = np.stack([d[:, 0] * np.cos(a) - d[:, 1] * np.sin(a), d[:, 0] * np.sin(a) + d[:, 1] * np.cos(a)], 1) + A.HINGE; M = np.zeros((H, HW), np.uint8); cv2.fillPoly(M, [np.round(np.vstack([A.UP, lo[::-1]]) * RC + C0).astype(np.int32)], 1); p = np.round(q * RC + C0).astype(int); m = M[p[:, 1].clip(0, H - 1), p[:, 0].clip(0, HW - 1)] > 0; return np.where(m, .30 + .42 * A.ss(.30, 1.0, np.hypot(*(q - A.HINGE).T)), 1.0).astype(np.float32)


def half(n, jaw, nod, sway, ball=None):
    """Половина обложки: рыба, круг и n шаров (или один шарик ball)."""
    u = 2 * RC; L = A.layers(u); back, front = A.pose(L, u, jaw, nod, sway); f = ringed(HW, H, C0, RC, 5.0); [A.stamp(f, q, u, C0, RC) for q in back]
    if n:
        m = np.zeros((H, HW, 3), np.float32); [A.stamp(m, front[i][..., 3:].repeat(4, 2), u, C0, RC) for i in A.SKIN]; d = cv2.distanceTransform((m[..., 0] < 128).astype(np.uint8), cv2.DIST_L2, 5)
        fl = lambda p: d[np.clip(p[:, 1], 0, H - 1).astype(int), np.clip(p[:, 0], 0, HW - 1).astype(int)] - 4.0; q, r = heap(n, fl); splat(f, q[:, 0], q[:, 1], np.full(n, r * 1.0), rainbow(q) * dusk((q - C0) / RC, jaw)[:, None])
    else: splat(f, np.array([C0[0] + ball[0] * RC]), np.array([C0[1] + ball[1] * RC]), np.array([44.0]), hue_rgb([.055]).astype(np.float32))
    [A.stamp(f, q, u, C0, RC) for q in front]; return f


def cover(n=4767, name="cover_angler_v2.jpg"):
    im = Image.new("RGB", (W, H), WHITE)
    for f, x in ((half(0, -3, 0, 0, BALL), 0), (half(n, 9, 1.5, 3), W - HW)): im.paste(Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)), (x, 0))
    fat(im, C0[0], 32, "1 BALL", 150, WHITE); fat(im, W - C0[0], 34, f"{n:,} BALLS", 128, YEL); im.save(OUT / name, quality=93); clean_meta.check(OUT / name); print(OUT / name, n)


def scene(name="scene_angler_v2.jpg", jaw=-3, rule=((("IT BITES ", WHITE), ("1.", RED)), (("2", RED), ("COME OUT.", WHITE)), (("HOW MANY", WHITE),), (("CAN IT CHEW?", WHITE),))):
    u = 2 * int(R); L = A.layers(u); back, front = A.pose(L, u, jaw, 0, 0); f = ringed(W, H, (CX, CY), R + 2.5, 5.0); [A.stamp(f, q, u, (CX, CY), R) for q in back]; splat(f, np.array([CX + BALL[0] * R]), np.array([CY + BALL[1] * R]), np.array([40.0]), hue_rgb([.055]).astype(np.float32)); [A.stamp(f, q, u, (CX, CY), R) for q in front]
    y = 40; a = text("01", F2, 54, RED); over(f, a, 66, y); f[y + 25:y + 32, 66 + a.shape[1] + 12:66 + a.shape[1] + 66] = RED; y += 82
    for row in rule:
        x = 66; ft = font(F1, 62 * 3); cap = ft.getbbox("H")[1]
        for t, col in row: a = text(t.strip(), F1, 62, col); over(f, a, int(x + ft.getbbox(t)[0] / 3), int(y + (ft.getbbox(t)[1] - cap) / 3)); x += ft.getlength(t.strip() + " ") / 3
        y += 71
    y += 14; over(f, text("BALLS", F2, 40, (190, 196, 210)), 66, y); over(f, text("1", F2, 150, YEL), 66, y + 58); im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)); im.save(OUT / name, quality=93); clean_meta.check(OUT / name); print(OUT / name)


if __name__ == "__main__": cover(int(sys.argv[2]) if len(sys.argv) > 2 else 4767) if sys.argv[1] == "cover" else scene()
