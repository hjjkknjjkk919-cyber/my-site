"""Мягкое свечение фона для готовых кусков ролика. Слова пользователя 28.12.2026: «сделай еще свечение на задных фонах приятное не навязчивое».
Свет берёт цвет от ближнего края самой картины (glow_view.light), поэтому у каждой сцены он свой; за ударами и вспышками не прыгает: догоняет картину за полсекунды. Без полос: переход тёмных тонов рассыпан мелким зерном меньше одной ступени.
python3 s7_glow.py <вход.mp4> <выход.mp4>"""
import math, subprocess, sys, time
import cv2
import numpy as np
from numba import njit
from glow_view import light

W, H, FPS = 1920, 1080, 60; SLOW = .45                                             # за сколько секунд свет догоняет картину
KEEP = 1 - math.exp(-1 / (FPS * SLOW)); BOX = (0, 12, 46, 52)
def _grain():
    q = np.random.default_rng(3).random((256, 256)).astype(np.float32); q = np.tile(q, (3, 3)); q = (q - cv2.GaussianBlur(q, (0, 0), 1.6))[256:512, 256:512]; return (np.argsort(np.argsort(q.ravel())).reshape(256, 256) / 65536.0).astype(np.float32)
GRAIN = _grain()


@njit(cache=True, fastmath=True)
def _y(y, g, n):
    for i in range(y.shape[0]):
        for j in range(y.shape[1]): v = y[i, j]; a = v + g[i, j] * (1 - (v - 16) / 219.0) + n[i & 255, j & 255]; y[i, j] = 235 if a > 235 else int(a)


@njit(cache=True, fastmath=True)
def _c(c, g, y, n):
    for i in range(c.shape[0]):
        for j in range(c.shape[1]): a = c[i, j] + g[i, j] * (1 - (y[2 * i, 2 * j] - 16) / 219.0) + n[(i + 91) & 255, (j + 37) & 255]; c[i, j] = 16 if a < 16 else 240 if a > 240 else int(a)


class Light:
    """Состояние света между кадрами; run(кадр yuv420p) светит прямо в нём."""
    def __init__(s, box=BOX): s.g = None; s.box = box
    def see(s, b):
        Y = b[:W * H].reshape(H, W); U = b[W * H:W * H * 5 // 4].reshape(H // 2, W // 2); V = b[W * H * 5 // 4:].reshape(H // 2, W // 2); A = lambda c: cv2.resize(c, (120, 68), interpolation=cv2.INTER_AREA).astype(np.float32); y, u, v = 1.1644 * (A(Y) - 16), A(U) - 128, A(V) - 128; q = np.clip(np.dstack([y + 1.7927 * v, y - .2132 * u - .5329 * v, y + 2.1124 * u]) / 255, 0, 1).astype(np.float32); x0, y0, x1, y1 = s.box; q[y0:y1, x0:x1] = 0; g = light(q); s.g = g if s.g is None else s.g + (g - s.g) * KEEP; return Y, U, V
    def run(s, b):
        Y, U, V = s.see(b); r, g, u = s.g[..., 0], s.g[..., 1], s.g[..., 2]; up = lambda q, w, h: cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC)
        _c(U, up(-.1006 * r - .3386 * g + .4392 * u, W // 2, H // 2), Y, GRAIN); _c(V, up(.4392 * r - .3989 * g - .0403 * u, W // 2, H // 2), Y, GRAIN); _y(Y, up(np.maximum(0, .1826 * r + .6142 * g + .0620 * u), W, H), GRAIN); return b


def frames(src, a=None, b=None):
    """Кадры yuv420p подряд; a, b — номера кадров."""
    cut = ["-vf", f"trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS"] if a is not None else []; p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-i", str(src), *cut, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], stdout=subprocess.PIPE, bufsize=W * H * 3); n = W * H * 3 // 2
    while len(q := p.stdout.read(n)) == n: yield np.frombuffer(bytearray(q), np.uint8)
    p.wait(); assert p.returncode == 0, (src, "не читается")


def apply(src, dst, box=BOX, warm=None, extra=()):
    """warm = (файл, с какого кадра, по какой): конец прошлой сцены — чтобы на стыке свет не прыгнул."""
    cv2.setNumThreads(1); L = Light(box); n = 0
    if warm: [L.see(b) for b in frames(*warm)]
    o = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", str(FPS), "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-threads", "3", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", "15360", *extra, str(dst)], stdin=subprocess.PIPE, bufsize=W * H * 3)
    for b in frames(src): o.stdin.write(L.run(b).data); n += 1
    o.stdin.close(); o.wait(); assert o.returncode == 0; return n


if __name__ == "__main__":                                                        # вход выход [box=x0,y0,x1,y1] [warm=файл,с какого кадра,по какой] [stitch]
    t = time.time(); q = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a); w = q["warm"].rsplit(",", 2) if "warm" in q else None
    n = apply(sys.argv[1], sys.argv[2], tuple(map(int, q["box"].split(","))) if "box" in q else BOX, (w[0], int(w[1]), int(w[2])) if w else None, ("-x264-params", "stitchable=1") if "stitch" in sys.argv else ()); print(sys.argv[2], "кадров", n, "за", round(time.time() - t, 1), "с")
