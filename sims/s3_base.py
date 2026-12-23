"""Общая основа сцен s2d03: чёрный фон, белый круг, слева номер, правило и большой счётчик; шары рисуются аналитически (гладкий край на любом размере).
Сцена даёт frame(fi) → массив 1080×1920×3; render() считает кадры в 4 процесса и пишет мастер без видимых потерь, звук подклеивается отдельно."""
import colorsys, math, subprocess
from functools import lru_cache
from multiprocessing import get_context
from pathlib import Path
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 60
CX, CY, R = 1235.0, 540.0, 506.0                                             # круг: справа, почти во всю высоту
HERE = Path(__file__).parent; OUT = HERE / "out" / "s2d03"; F1, F2 = HERE / "fonts" / "LuckiestGuy-Regular.ttf", HERE / "fonts" / "Anton-Regular.ttf"
RED, WHITE, YELLOW = (255, 66, 72), (255, 255, 255), (255, 219, 74)
font = lru_cache(64)(lambda f, s: ImageFont.truetype(str(f), s))
HUES = np.array([.0, .055, .13, .30, .43, .52, .60, .72, .82, .92])            # свои цвета шаров


@njit(cache=True)
def over(dst, src, x0, y0):
    """Кладёт RGBA (premultiplied, float 0..1) на кадр."""
    h, w = src.shape[:2]
    for y in range(max(0, -y0), min(h, dst.shape[0] - y0)):
        for x in range(max(0, -x0), min(w, dst.shape[1] - x0)):
            a = src[y, x, 3]
            if a > 0:
                for c in range(3): dst[y + y0, x + x0, c] = dst[y + y0, x + x0, c] * (1 - a) + src[y, x, c] * 255


@njit(cache=True)
def _half(a):
    h, w = a.shape[0] // 2, a.shape[1] // 2; o = np.zeros((h, w, 4), np.float32)
    for y in range(h):
        for x in range(w):
            for dy in (0, 1):
                for dx in (0, 1):
                    q = a[2 * y + dy, 2 * x + dx]; k = q[3]
                    if k:
                        for c in range(3): o[y, x, c] += q[c] * k / 260100.0
                        o[y, x, 3] += k / 1020.0
    return o


def premul(im, size=None):
    if size and im.size == (2 * size[0], 2 * size[1]): return _half(np.asarray(im))
    a = np.asarray(im, np.float32) / 255; a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3:]])
    if size: a = np.dstack([np.asarray(Image.fromarray(a[..., c]).resize(size, Image.LANCZOS)) for c in range(4)])
    return np.clip(a, 0, 1).astype(np.float32)


@njit(cache=True)
def _c(d): return 0.0 if d <= -.5 else 1.0 if d >= .5 else d + .5


@njit(cache=True)
def splat(dst, X, Y, Rr, C):
    """Шары: тёмный кант, цвет, светлый бок, блик. Край сглажен по расстоянию — дрожи по целым пикселям нет."""
    HH, WW = dst.shape[:2]
    for i in range(len(X)):
        x, y, r = X[i], Y[i], Rr[i]
        for py in range(max(0, int(y - r - 1)), min(HH, int(y + r + 2))):
            for px in range(max(0, int(x - r - 1)), min(WW, int(x + r + 2))):
                dx, dy = px + .5 - x, py + .5 - y; d = math.sqrt(dx * dx + dy * dy); a = _c(r - d)
                if a <= 0: continue
                b = _c(r * .90 - d); l = _c(r * .56 - math.hypot(dx + .20 * r, dy + .24 * r)) * .38; h = _c(r * .17 - math.hypot(dx + .30 * r, dy + .36 * r)) * .85
                for c in range(3):
                    v = C[i, c] * (.45 + .55 * b); v += (255 - v) * l; v += (255 - v) * h; dst[py, px, c] += (v - dst[py, px, c]) * a


_HSV = np.array([[int(255 * u) for u in colorsys.hsv_to_rgb(k / 720, .82, .98)] for k in range(720)], np.float32)
hue_rgb = lambda h: _HSV[(np.asarray(h) * 720).astype(int) % 720]


def text(s, f, size, col, stroke=0):
    """Строка с тройным сглаживанием → premultiplied RGBA и отступ слева/сверху."""
    k = 3; ft = font(f, size * k); x0, y0, x1, y1 = ft.getbbox(s, stroke_width=stroke * k); im = Image.new("RGBA", ((x1 - x0) // k * k + 4 * k, (y1 - y0) // k * k + 4 * k), (*col, 0)); ImageDraw.Draw(im).text((k - x0, k - y0), s, font=ft, fill=col, stroke_width=stroke * k, stroke_fill=(0, 0, 0)); return premul(im, (im.width // k, im.height // k))


class Hud:
    """Номер, правило (строки из кусков (текст, цвет)), подпись и счётчик."""

    def __init__(s, no, rule, label="BALLS", size=62, x=66):
        s.x = x; s.bg = np.zeros((H, W, 3), np.float32); s.rows(no, rule, label, size)

    def rows(s, no, rule, label, size):
        y = 540 - (len(rule) * int(size * 1.18) + 400) // 2; a = text(no, F2, 60, RED); over(s.bg, a, s.x, y); s.bg[y + 28:y + 36, s.x + a.shape[1] + 12:s.x + a.shape[1] + 70] = RED; y += 94
        for row in rule:
            x = s.x; ft = font(F1, size * 3); cap = ft.getbbox("H")[1]
            for t, col in row:
                a = text(t, F1, size, col); over(s.bg, a, int(x + ft.getbbox(t)[0] / 3), int(y + (ft.getbbox(t)[1] - cap) / 3)); x += ft.getlength(t + " ") / 3
            assert x < CX - R - 8, f"правило не помещается: {x}"; y += int(size * 1.18)
        y += 26; over(s.bg, text(label, F2, 40, (190, 196, 210)), s.x, y); s.cy = y + 62

    @staticmethod
    @lru_cache(256)
    def num(v, size): return text(f"{v:,}", F2, size, YELLOW)

    def count(s, dst, v, bump=0.0):
        a = s.num(v, int(196 + 2 * round(12 * bump))); over(dst, a, s.x, int(s.cy + (s.num(v, 196).shape[0] - a.shape[0]) * .5))


def ring(dst, w=5.0, col=(255, 255, 255)):
    y, x = np.mgrid[0:H, 0:W]; a = np.clip(w / 2 + .5 - np.abs(np.hypot(x + .5 - CX, y + .5 - CY) - R - w / 2), 0, 1)[..., None]; dst[:] = dst * (1 - a) + np.array(col) * a


def disc(f, x, y, r, c):
    x0, x1, y0, y1 = max(0, int(x - r - 1)), int(x + r + 2), max(0, int(y - r - 1)), int(y + r + 2); yy, xx = np.mgrid[y0:y1, x0:x1]; a = np.clip(r + .5 - np.hypot(xx + .5 - x, yy + .5 - y), 0, 1)[..., None]; f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - a) + np.array(c) * a


def pink(f, x, y, r, look=(0, 1)):
    """Моти из пары: всегда розовый, с белой обводкой."""
    from thumbs_trap import mochi
    x, y = float(x), float(y); x0, x1, y0, y1 = max(0, int(x - r * 1.5) - 2), int(x + r * 1.5) + 3, max(0, int(y - r * 1.5) - 2), int(y + r * 1.5) + 3; g = f[y0:y1, x0:x1].copy(); disc(f, x, y, r, (255, 226, 236)); mochi(f, x, y, r, look); t = f[y0:y1, x0:x1] * np.array([1.0, .70, .84]); f[y0:y1, x0:x1] = g; disc(f, x, y, r * 1.15, (255, 255, 255))
    yy, xx = np.mgrid[y0:min(y1, f.shape[0]), x0:min(x1, f.shape[1])]; a = np.clip(r + .5 - np.hypot(xx + .5 - x, yy + .5 - y), 0, 1)[..., None]; f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - a) + t * a


_S = None
def _job(fi): return np.clip(_S.frame(fi) + .5, 0, 255).astype(np.uint8).tobytes()


def render(scene, out, n, procs=4):
    global _S
    _S = scene; e = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", str(out)], stdin=subprocess.PIPE)
    with get_context("fork").Pool(procs) as p:
        for b in p.imap(_job, range(n), 4): e.stdin.write(b)
    e.stdin.close(); assert e.wait() == 0
