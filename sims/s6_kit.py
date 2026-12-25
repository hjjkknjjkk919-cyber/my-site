"""Каркас ролика s2d06 («Дракон»): всё из s4_fast, но файлы лежат в out/s2d06. Плюс неподвижные рисунки (plate, lay) и разноцветные счётчики (tally)."""
import numpy as np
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
