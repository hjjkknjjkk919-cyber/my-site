"""Каркас ролика s2d06 («Дракон»): всё из s4_fast, но файлы лежат в out/s2d06. Плюс неподвижные рисунки (plate, lay) и разноцветные счётчики (tally)."""
import math
import numpy as np
from numba import njit
from PIL import Image, ImageDraw
import s4_fast
from s4_fast import *            # noqa: F401,F403
from s4_fast import B, FPS, H, HERE, RED, W, WHITE, YELLOW, digits, near, over, push, settle, text

OUT = s4_fast.OUT = HERE / "out" / "s2d06"; GREY = (190, 196, 210)


def plate(fn, box=(620, 0, W, H), k=3):
    """Неподвижный рисунок: fn(рисовалка, перевод точек) чертит втрое крупнее → (x0, y0, цвет premultiplied, прозрачность)."""
    x0, y0, x1, y1 = box; im = Image.new("RGBA", ((x1 - x0) * k, (y1 - y0) * k), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), lambda p: [((float(x) - x0) * k, (float(y) - y0) * k) for x, y in p], k); a = np.asarray(im, np.float32); c = a[..., :3] * a[..., 3:] / 255; n, m = y1 - y0, x1 - x0; f = lambda u: u.reshape(n, k, m, k, -1).mean((1, 3)); c, a = f(c), f(a[..., 3:]) / 255; ys, xs = np.where(a[..., 0] > 0); p, q, r, s = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; return x0 + r, y0 + p, c[p:q, r:s].astype(np.float32), a[p:q, r:s].astype(np.float32)


def lay(f, p, a=1.0): x, y, c, m = p; v = f[y:y + c.shape[0], x:x + c.shape[1]]; v *= 1 - m * a; v += c * a


def tally(f, x, y, parts, size=64, gap=18):
    """Счёт из кусков разного цвета в одну строку: [(строка, цвет)]."""
    for s, c in parts: a = digits(s, size, tuple(c)); over(f, a, int(x), int(y)); x += a.shape[1] + gap
    return x


@njit(cache=True)
def stamp(dst, src, cx, cy, z=1.0, a=1.0, rot=0.0):
    """Картинка RGBA (premultiplied) с дробным местом, размером и поворотом: не прыгает по целым пикселям."""
    h, w = src.shape[:2]; c, s = math.cos(rot), math.sin(rot); e = math.hypot(w, h) * z / 2
    for y in range(max(0, int(cy - e - 1)), min(dst.shape[0], int(cy + e + 2))):
        for x in range(max(0, int(cx - e - 1)), min(dst.shape[1], int(cx + e + 2))):
            dx, dy = x + .5 - cx, y + .5 - cy; u, v = (dx * c + dy * s) / z + w / 2 - .5, (-dx * s + dy * c) / z + h / 2 - .5; i, j = int(math.floor(u)), int(math.floor(v))
            if i < -1 or j < -1 or i >= w or j >= h: continue
            fu, fv = u - i, v - j; q0 = q1 = q2 = q3 = 0.0
            for jj in range(2):
                for ii in range(2):
                    X, Y = i + ii, j + jj
                    if 0 <= X < w and 0 <= Y < h: k = (fu if ii else 1 - fu) * (fv if jj else 1 - fv) * a; q0 += src[Y, X, 0] * k; q1 += src[Y, X, 1] * k; q2 += src[Y, X, 2] * k; q3 += src[Y, X, 3] * k
            if q3 > 0: dst[y, x, 0] = dst[y, x, 0] * (1 - q3) + q0 * 255; dst[y, x, 1] = dst[y, x, 1] * (1 - q3) + q1 * 255; dst[y, x, 2] = dst[y, x, 2] * (1 - q3) + q2 * 255
