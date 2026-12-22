"""Общая сцена симуляций на закатной воде: спрайты, сложение света, текст, моти, рендер в 4 процесса.
Кадр каждой симуляции — чистая функция номера: frame(fi) → uint8 1080×1920×3 (всё тяжёлое считается заранее)."""
import math, os, subprocess, sys
import cv2, numba as nb, numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from mochi_style import jelly_mochi, draw_heart, F_TXT

cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, 60
sm = lambda u: (lambda q: q * q * (3 - 2 * q))(np.clip(u, 0.0, 1.0))
NOISE = np.random.default_rng(6).normal(0, 1.3, (701, 701)).astype(np.float32)


@nb.njit(cache=True, fastmath=True)
def blit(dst, tex, px, py, x, y, ang, sc, al, flat, fr, fg, fb):
    """Спрайт (предумноженный RGBA) с поворотом и масштабом, билинейно; flat>0 — силуэт одним цветом; dst может быть RGBA-слоем."""
    H_, W_, C_ = dst.shape; h, w, _ = tex.shape; c, s = math.cos(ang), math.sin(ang); xs0 = 1e9; xs1 = -1e9; ys0 = 1e9; ys1 = -1e9
    for u, v in ((-px, -py), (w - px, -py), (-px, h - py), (w - px, h - py)):
        X = x + (u * c - v * s) * sc; Y = y + (u * s + v * c) * sc; xs0 = min(xs0, X); xs1 = max(xs1, X); ys0 = min(ys0, Y); ys1 = max(ys1, Y)
    ic, is_ = c / sc, s / sc
    for j in range(max(0, int(ys0)), min(H_, int(ys1) + 2)):
        for i in range(max(0, int(xs0)), min(W_, int(xs1) + 2)):
            dx = i - x; dy = j - y; u = dx * ic + dy * is_ + px; v = -dx * is_ + dy * ic + py
            if u < 0 or v < 0 or u >= w - 1 or v >= h - 1: continue
            a = int(u); b = int(v); fu = u - a; fv = v - b; w0 = (1 - fu) * (1 - fv); w1 = fu * (1 - fv); w2 = (1 - fu) * fv; w3 = fu * fv
            A = (tex[b, a, 3] * w0 + tex[b, a + 1, 3] * w1 + tex[b + 1, a, 3] * w2 + tex[b + 1, a + 1, 3] * w3) * al
            if A <= .002: continue
            if flat > 0: r_, g_, b_ = fr * A, fg * A, fb * A
            else:
                r_ = (tex[b, a, 0] * w0 + tex[b, a + 1, 0] * w1 + tex[b + 1, a, 0] * w2 + tex[b + 1, a + 1, 0] * w3) * al
                g_ = (tex[b, a, 1] * w0 + tex[b, a + 1, 1] * w1 + tex[b + 1, a, 1] * w2 + tex[b + 1, a + 1, 1] * w3) * al
                b_ = (tex[b, a, 2] * w0 + tex[b, a + 1, 2] * w1 + tex[b + 1, a, 2] * w2 + tex[b + 1, a + 1, 2] * w3) * al
            q = 1 - A; dst[j, i, 0] = dst[j, i, 0] * q + r_; dst[j, i, 1] = dst[j, i, 1] * q + g_; dst[j, i, 2] = dst[j, i, 2] * q + b_
            if C_ == 4: dst[j, i, 3] = dst[j, i, 3] * q + A


@nb.njit(cache=True, fastmath=True)
def add3(im, g, s):
    for j in range(im.shape[0]):
        for i in range(im.shape[1]):
            for c in range(3): im[j, i, c] += g[j, i, c] * s


@nb.njit(cache=True, fastmath=True)
def add1(im, g, s, r, q, b):
    for j in range(im.shape[0]):
        for i in range(im.shape[1]):
            v = g[j, i] * s
            if v > 0: im[j, i, 0] += v * r; im[j, i, 1] += v * q; im[j, i, 2] += v * b


@nb.njit(cache=True, fastmath=True)
def finish(im, noise, ox, oy, out):
    n = noise.shape[0]
    for j in range(im.shape[0]):
        for i in range(im.shape[1]):
            q = noise[(j // 2 + oy) % n, (i // 2 + ox) % n]
            for c in range(3): v = im[j, i, c] + q; out[j, i, c] = 0 if v < 0 else 255 if v > 255 else int(v)


@nb.njit(cache=True, fastmath=True)
def scale(im, m, k):
    for j in range(im.shape[0]):
        for i in range(im.shape[1]):
            q = m[j, i]
            for c in range(3): im[j, i, c] = im[j, i, c] * q + k


def sprite(im): a = np.asarray(im.convert("RGBA"), np.float32).copy(); a[..., 3] /= 255; a[..., :3] *= a[..., 3:]; return np.ascontiguousarray(a)


@lru_cache(None)
def mo(face, s, acc, r=62): im, ax, ay = jelly_mochi(r, s, face, 0, acc, rnd=False); return sprite(im), float(ax), float(ay)


@lru_cache(None)
def heart(): im = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); draw_heart(ImageDraw.Draw(im), 32, 28, 24, 255); return sprite(im)


@lru_cache(None)
def font(s): return ImageFont.truetype(F_TXT, s)


@lru_cache(400)
def text(lines, size, align="l", sh_col=(54, 14, 60)):
    """Строки (текст, золото?) → спрайт с мягкой тенью, без плашек."""
    f = font(size); w = int(max(f.getlength(s) for s, _ in lines)) + 80; lh = int(size * 1.18); im = Image.new("RGBA", (w, lh * len(lines) + 80), (0, 0, 0, 0)); sh = im.copy(); d, e = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    for i, (s, g) in enumerate(lines):
        x = 40 if align == "l" else (w - f.getlength(s)) / 2; c = (255, 222, 112) if g else (255, 249, 240)
        e.text((x, 40 + i * lh + 3), s, font=f, fill=(*sh_col, 235), stroke_width=3, stroke_fill=(*sh_col, 235)); d.text((x, 40 + i * lh), s, font=f, fill=c)
    o = sh.filter(ImageFilter.GaussianBlur(8)); o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3))); o.alpha_composite(im); return sprite(o)


def put(im, lines, size, x, y, a, align="l", s=1.0):
    if a > .01: sp = text(tuple(lines), size, align); blit(im, sp, 40. if align == "l" else sp.shape[1] / 2, 40., float(x), float(y), 0., float(s), float(a), 0, 0., 0., 0.)


def win(t, a, b): return float(sm((t - a) / .22) * (1 - sm((t - b) / .3)))


@lru_cache(None)
def vignette(k=.22): yy, xx = np.mgrid[0:H, 0:W]; return (1 - k * np.clip((np.hypot((xx - W / 2) / W, (yy - H / 2) / H) - .40) / .4, 0, 1) ** 1.6).astype(np.float32)


def fork(job, n=4):
    ids = []
    for w in range(n):
        i = os.fork()
        if i == 0:
            try: job(w); os._exit(0)
            except BaseException: import traceback; traceback.print_exc(); os._exit(1)
        ids.append(i)
    if any([os.waitpid(i, 0)[1] for i in ids]): sys.exit("ошибка в процессе рендера")


def stills(frame, ts, folder):
    os.makedirs(folder, exist_ok=True)
    def job(w):
        for t in ts[w::4]: Image.fromarray(frame(int(round(t * FPS)))).save(f"{folder}/f_{t:05.2f}.jpg", quality=88)
    fork(job)


def render(frame, sec, audio, out, M=16, crf=19):
    """16 кусков в 4 процесса → склейка без перекодирования + звук."""
    from asmr import mux
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True); N = int(sec * FPS); lim = [N * i // M for i in range(M + 1)]
    def job(w):
        if w == 0: audio(out + ".wav")
        for m in range(w, M, 4):
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-threads", "1", "-pix_fmt", "yuv420p", f"{out}.{m:02d}.mp4"], stdin=subprocess.PIPE)
            for f in range(lim[m], lim[m + 1]): ff.stdin.write(frame(f).tobytes())
            ff.stdin.close(); assert ff.wait() == 0
    fork(job); open(out + ".txt", "w").write("".join(f"file '{os.path.abspath(out)}.{m:02d}.mp4'\n" for m in range(M)))
    mux(["-f", "concat", "-safe", "0", "-i", out + ".txt"], out + ".wav", out)
    for m in range(M): os.remove(f"{out}.{m:02d}.mp4")
    os.remove(out + ".txt"); print(out)
