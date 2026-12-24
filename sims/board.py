"""Доска эскизов: что будет в двух роликах после первой сцены. Пользователь выбирает номера, потом сцена делается ровно по эскизу.
«Зубастый» — всё, что жуёт, давит и держит; «Ножницы» — всё, что режет и бьёт. Простая геометрия на чёрном, на экране вопрос.
python3 board.py [maw|shears] → out/next/board_maw.jpg, board_shears.jpg (1200 точек в ширину)"""
import colorsys, math, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree
import maw_art as MA
import shears_art as SA
from s3_base import HERE

S, K, C, R = 600, 3, 300.0, 262.0; OUT = HERE / "out" / "next"; INK, WHITE, YEL, RED = (18, 20, 28), (255, 255, 255), (255, 219, 74), (244, 56, 66); FAT, NAR, DJV = HERE / "fonts" / "LuckiestGuy-Regular.ttf", None, "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
mix = lambda a, b, t: tuple(int(p + (q - p) * t) for p, q in zip(a, b)); HB = ([0, .10, .22, .42, .60, .76, .90, 1], [.0, .055, .145, .34, .50, .63, .77, .86])


class Pic:
    def __init__(s, ring=True):
        s.im = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 255)); s.d = ImageDraw.Draw(s.im)
        if ring: s.ring(C, C, R + 2, 4)
    def dot(s, x, y, r, col): s.d.ellipse(((x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K), fill=col)
    def ring(s, x, y, r, w, col=WHITE): r += w / 2; s.d.ellipse(((x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K), outline=col, width=int(w * K))
    def arc(s, x, y, r, a, b, w, col=WHITE): r += w / 2; s.d.arc(((x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K), a, b, fill=col, width=int(w * K))
    def line(s, pts, w, col=WHITE):
        p = [(x * K, y * K) for x, y in pts]; s.d.line(p, fill=col, width=max(1, int(w * K)), joint="curve"); q = w * K / 2
        for x, y in (p[0], p[-1]): s.d.ellipse((x - q, y - q, x + q, y + q), fill=col)
    def poly(s, pts, col, edge=None, w=0):
        p = [(float(x) * K, float(y) * K) for x, y in pts]
        if edge: s.d.line(p + [p[0], p[1]], fill=edge, width=int(2 * w * K), joint="curve")
        s.d.polygon(p, fill=col)
    def ball(s, x, y, r, h, sat=1.0, v=1.0):
        c = lambda a, b: tuple(int(255 * u) for u in colorsys.hsv_to_rgb(h % 1, a * sat, b * v)); s.dot(x, y, r, c(.95, .50)); q = r * .90; s.dot(x, y, q, c(.84, .96)); s.dot(x - q * .22, y - q * .31, q * .42, c(.52, 1.0)); s.dot(x - q * .27, y - q * .37, q * .19, WHITE)
    def balls(s, P, r, hue=None, seed=4):
        g = np.random.default_rng(seed); P = np.asarray(P, float); r = np.broadcast_to(r, len(P)); h = np.interp((P[:, 1] - P[:, 1].min()) / max(1, np.ptp(P[:, 1])), *HB) if hue is None else np.broadcast_to(hue, len(P))
        for (x, y), q, u in zip(P, r, h): s.ball(x, y, q, u + g.uniform(-.012, .012))
    def layer(s, f, *a): im = Image.new("RGBA", s.im.size, (0, 0, 0, 0)); f(im, *a); s.im.alpha_composite(im); s.d = ImageDraw.Draw(s.im)
    def text(s, x, y, t, size, col=WHITE, f=None, anchor="mm", edge=0): s.d.text((x * K, y * K), t, font=ImageFont.truetype(str(f or FAT), int(size * K)), fill=col, anchor=anchor, stroke_width=int(edge * K), stroke_fill=(0, 0, 0))
    def glow(s, x, y, r, col, a=.6):
        q = int(r * K); y0, x0 = np.mgrid[-q:q, -q:q]; m = np.clip(1 - np.hypot(x0, y0) / q, 0, 1) ** 2 * a * 255; im = Image.new("RGBA", (2 * q, 2 * q), col + (0,)); im.putalpha(Image.fromarray(m.astype(np.uint8))); s.im.alpha_composite(im, (max(0, int(x * K) - q), max(0, int(y * K) - q))); s.d = ImageDraw.Draw(s.im)


def pack(inside, r, seed=1, n=None, relax=6):
    """Куча: плотная решётка со стыком зёрен; inside(p) — сколько места от точки до ближайшей преграды."""
    g = np.random.default_rng(seed); st = 2.03 * r; a = g.uniform(0, 1); m = int(S / st) + 4; u, v = np.meshgrid(np.arange(-m, m), np.arange(-m, m)); q = np.stack([(u + v * .5).ravel(), (v * math.sqrt(3) / 2).ravel()], 1) * st; P = []
    for k, (cx, cy) in enumerate(g.uniform(120, 480, (4, 2))): b = a + k * .45; w = q @ np.array([[math.cos(b), math.sin(b)], [-math.sin(b), math.cos(b)]]) + (cx, cy); P.append((w, cx, cy))
    c = np.array([(x, y) for _, x, y in P]); T = cKDTree(c); o = np.concatenate([w[(T.query(w)[1] == k) & (inside(w) > r * .92)] for k, (w, _, _) in enumerate(P)]); keep = np.ones(len(o), bool)
    for i, j in sorted(cKDTree(o).query_pairs(1.72 * r)): keep[j] &= not keep[i]
    o = o[keep]; return o if n is None else o[g.permutation(len(o))[:n]]


rin = lambda p: R - np.hypot(p[:, 0] - C, p[:, 1] - C)
def gas(n, r, ok, seed=2, gap=2.4):
    g = np.random.default_rng(seed); P = np.zeros((0, 2))
    for _ in range(60000):
        if len(P) >= n: break
        q = g.uniform(40, 560, (1, 2))
        if ok(q)[0] > r and (len(P) == 0 or np.hypot(*(P - q).T).min() > gap * r): P = np.vstack([P, q])
    return P


def roller(s, x, y, r0, r1, n, a0, flip=1, look=(0, 0)):
    """Зубастый валик: фиолетовый кругляш с глазом, зубы наружу."""
    k = lambda t, q, o=0.0: ((x + math.cos(t) * q - math.sin(t) * o), (y + math.sin(t) * q + math.cos(t) * o))
    for i in range(n):
        t = a0 + 2 * math.pi * i / n; w = r0 * math.tan(math.pi / n) * .96; s.poly([k(t, r0 - 4, -w - 2), k(t, r1 + 4), k(t, r0 - 4, w + 2)], MA.INK); s.poly([k(t, r0 - 4, -w), k(t, r1), k(t, r0 - 4, w)], (255, 254, 248)); s.poly([k(t, r0 - 4, w * .25), k(t, r1), k(t, r0 - 4, w)], (204, 212, 232))
    for i in range(2 * n): t = a0 + math.pi * i / n; s.dot(*k(t, r0 - 6), 9 if i % 2 == 0 else 7, MA.GUM)
    s.dot(x, y, r0 - 6, MA.INK); s.dot(x, y, r0 - 9, MA.SK); s.arc(x, y, r0 - 17, 200, 320, 4, MA.HI); s.layer(MA.eye, K, x, y, r0 * .46, look, .34, .7, flip, .42)


# ——— «Зубастый»
def shredder():
    s = Pic(); g = lambda p: np.minimum(rin(p), np.minimum(np.hypot(p[:, 0] - 172, p[:, 1] - 300), np.hypot(p[:, 0] - 428, p[:, 1] - 300)) - 128); f = lambda p: np.where(p[:, 1] > 300, g(p), -1); P = pack(lambda p: np.where(p[:, 1] > 372 + 12 * np.sin(p[:, 0] / 40), f(p), -1), 5.4)
    s.balls(P, 5.4); s.balls(pack(lambda p: np.where((p[:, 1] < 285) & (p[:, 1] > 150 + .1 * abs(p[:, 0] - 300)), g(p), -1), 15), 15, seed=8); roller(s, 172, 300, 96, 128, 14, 0.0, -1, (.5, .3)); roller(s, 428, 300, 96, 128, 14, math.pi / 14, 1, (-.5, .3)); s.ball(300, 268, 15, .02); return s.im


def duel():
    s = Pic(False); a, b = Image.new("RGBA", s.im.size, (0, 0, 0, 0)), Image.new("RGBA", s.im.size, (0, 0, 0, 0)); MA.body(a, K, (196, 330), .425); MA.eyes(a, K, (196, 330), .425, (.7, .1), .40, .9); MA.body(b, K, (468, 286), .262); MA.eyes(b, K, (468, 286), .262, (-.7, .2), .10, .2, .8)
    q = np.asarray(b.convert("RGB").convert("HSV")).copy(); h = q[..., 0].astype(int); m = (h > 170) & (h < 215); q[..., 0] = np.where(m, 84, h); b = Image.merge("RGBA", (*Image.fromarray(q, "HSV").convert("RGB").split(), b.getchannel("A")))
    for (x, y), rr, im, sd in (((196, 330), 118, a, 3), ((468, 286), 68, b, 5)): s.balls(pack(lambda p: rr - np.hypot(p[:, 0] - x, p[:, 1] - y) + 14, 7.5, sd), 7.5, seed=sd); s.im.alpha_composite(im); s.d = ImageDraw.Draw(s.im)
    for i, t in enumerate(np.linspace(0, 1, 9)): s.ball(300 + 158 * t, 172 - 96 * math.sin(math.pi * (.12 + .80 * t)), 8, .05 + .1 * i)
    s.text(300, 545, "VS", 46, YEL); return s.im


def nested():
    s = Pic(False);
    for z, rho in ((.60, 382), (.385, 300), (.20, 382)): s.layer(lambda im: MA.body(im, K, (300, 312), z, rho * z))
    s.layer(lambda im: MA.eyes(im, K, (300, 312), .60, (0, .6), .42, 1.0)); s.ball(300, 312, 13, .06); return s.im


def chain():
    s = Pic(); sag = lambda x: 214 + 226 * (1 - ((x - 300) / 246) ** 2) ** .92; y = lambda p: sag(np.clip(p[:, 0], 56, 544)) - p[:, 1] - 12; P = pack(lambda p: np.where(p[:, 1] > 150 + 16 * np.sin(p[:, 0] / 55), np.minimum(rin(p), y(p) * .86), -1), 8.0); s.balls(P, 8.0); X = np.linspace(55, 545, 1200); Y = sag(X); L = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]; m = 38; T = np.linspace(0, L[-1], m + 1)
    for i in range(m):
        t = (T[i] + T[i + 1]) / 2; x, yy = np.interp(t, L, X), np.interp(t, L, Y); a = math.atan2(np.interp(t + 4, L, Y) - np.interp(t - 4, L, Y), np.interp(t + 4, L, X) - np.interp(t - 4, L, X)); h = (L[-1] / m) * .74; bad = i == 23; col = (255, 70, 60) if bad else (206, 214, 230)
        if bad: s.glow(x, yy, 66, (255, 60, 40), .9)
        w = 8.5 if i % 2 == 0 else 3.0; e = [(x + math.cos(a) * h * math.cos(q) - math.sin(a) * w * math.sin(q), yy + math.sin(a) * h * math.cos(q) + math.cos(a) * w * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 30)]; s.line(e, 6.4, INK); s.line(e, 4.0, col)
    for x in (52, 548): s.dot(x, 216, 13, INK); s.dot(x, 216, 10, (176, 186, 204)); s.dot(x, 216, 4, INK)
    return s.im


def sorter():
    s = Pic(); ok = lambda sd: lambda p: np.minimum(rin(p), sd * (p[:, 0] - 300) - 6); A, B = gas(120, 10, ok(-1), 2), gas(120, 10, ok(1), 3); s.balls(A, 10, np.where(np.arange(len(A)) % 29 == 7, .60, .99)); s.balls(B, 10, np.where(np.arange(len(B)) % 31 == 5, .99, .60)); s.line([(300, 38), (300, 246)], 9); s.line([(300, 354), (300, 562)], 9); s.line([(300, 354), (352, 268)], 17, INK); s.line([(300, 354), (352, 268)], 11, YEL); s.dot(300, 354, 12, INK); s.dot(300, 354, 8, WHITE); s.ball(292, 300, 10, .60); return s.im


def piston():
    s = Pic(False); x0, x1 = 176, 424; s.poly([(x0 - 26, 72), (x1 + 26, 72), (x1 + 26, 372), (x1 + 8, 372), (x1 + 8, 92), (x0 - 8, 92), (x0 - 8, 372), (x0 - 26, 372)], (150, 160, 182), INK, 3); s.poly([(x0 - 26, 72), (x0 - 18, 72), (x0 - 18, 372), (x0 - 26, 372)], (222, 228, 240)); P = pack(lambda p: np.minimum(np.minimum(p[:, 0] - x0 + 7, x1 + 7 - p[:, 0]), np.minimum(p[:, 1] - 93, 236 - p[:, 1])), 5.2); s.balls(P, 5.2); a = -.62; cx, cy = 300, 486; px, py = cx + 62 * math.sin(a) * -1, cy - 62 * math.cos(a); s.dot(cx, cy, 92, INK); s.dot(cx, cy, 87, (112, 122, 144)); s.dot(cx, cy, 74, (150, 160, 182))
    s.poly([(cx + 74 * math.cos(t), cy + 74 * math.sin(t)) for t in np.linspace(.35, 2.05, 20)] + [(cx + 34 * math.cos(t), cy + 34 * math.sin(t)) for t in np.linspace(2.05, .35, 20)], (84, 92, 112)); s.line([(px, py), (300, 288)], 34, INK); s.line([(px, py), (300, 288)], 26, (206, 214, 230)); s.poly([(x0 - 5, 240), (x1 + 5, 240), (x1 + 5, 322), (x0 - 5, 322)], (206, 214, 230), INK, 3)
    for y in (252, 264): s.poly([(x0 - 5, y), (x1 + 5, y), (x1 + 5, y + 5), (x0 - 5, y + 5)], (70, 78, 96))
    s.poly([(x0 + 10, 280), (x1 - 10, 280), (x1 - 10, 312), (x0 + 10, 312)], (150, 160, 182)); s.dot(300, 296, 13, INK); s.dot(300, 296, 8, (232, 238, 248)); s.dot(px, py, 21, INK); s.dot(px, py, 16, (232, 36, 52)); s.dot(cx, cy, 15, INK); s.dot(cx, cy, 10, (232, 238, 248))
    for x in np.linspace(x0 - 4, x1 + 4, 7): s.dot(x, 62, 11, INK); s.dot(x, 62, 7, (232, 36, 52))
    return s.im


def domino():
    s = Pic(False); t = np.linspace(0, 2 * math.pi * 5.15, 9000); r = 256 - 41.5 * t / (2 * math.pi); X, Y = 300 + r * np.cos(t - 1.9), 300 + r * np.sin(t - 1.9); L = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]; n = 250; cut = 150; hue = lambda i: np.interp(i / n, [0, 1], [.98, .10]) if False else (i / n * .86) % 1
    for i in range(n - 1, -1, -1):
        q = L[-1] * (i + .5) / n; x, y = np.interp(q, L, X), np.interp(q, L, Y); a = math.atan2(np.interp(q + 3, L, Y) - np.interp(q - 3, L, Y), np.interp(q + 3, L, X) - np.interp(q - 3, L, X)); k = min(1, max(0, (cut + 7 - i) / 8)); l, w = 5.0 + 23 * k, 13.5; c = [tuple(int(255 * v) for v in colorsys.hsv_to_rgb(hue(i), sa, va)) for sa, va in ((.80, 1.0), (.9, .62))]; f = lambda u, v: (x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v)
        s.poly([f(-3, -w), f(l, -w), f(l, w), f(-3, w)], c[1] if k > .5 else c[0], INK, 1.6); k > .5 and s.poly([f(l - 6, -w), f(l, -w), f(l, w), f(l - 6, w)], c[0])
    s.ball(210, 34, 19, .06); return s.im


def floors():
    s = Pic(False); x0, x1 = 176, 470; ys = [118, 196, 274, 356, 446, 566]; s.line([(x0 - 8, 30), (x0 - 8, 572)], 6); s.line([(x1 + 8, 30), (x1 + 8, 572)], 6); g = np.random.default_rng(3)
    for i, y in enumerate(ys):
        n = 4 ** i; s.text(x0 - 26, y - 8, f"{n:,}", 25, YEL if i < 4 else WHITE, anchor="rm")
        if i < 3:                                                              # уже проломлены: половинки пола висят
            for sd in (-1, 1): a = 1.15 - .12 * i; x = x0 if sd < 0 else x1; s.line([(x, y), (x - sd * 70 * math.cos(a), y + 70 * math.sin(a))], 9, (232, 36, 52))
        else: s.line([(x0, y), (x1, y)], 10, (232, 36, 52) if i > 3 else (255, 150, 60))
    P = pack(lambda p: np.where((p[:, 1] < 350) & (p[:, 1] > 246 + 10 * np.sin(p[:, 0] / 26)), np.minimum(np.minimum(p[:, 0] - x0 + 4, x1 + 4 - p[:, 0]), 350 - p[:, 1]), -1), 9.5); s.balls(P, 9.5); q = np.linspace(x0 + 40, x1 - 40, 3); [s.ball(x, 92 + 60 * k, 9.5, .05 + .12 * k) for k, x in enumerate(q)]
    s.line([(x0, 356), ((x0 + x1) / 2, 366), (x1, 356)], 10, (255, 150, 60)); return s.im


def scales():
    s = Pic(False); a = math.radians(11); px, py = 300, 384; f = lambda u, v=0: (px + u * math.cos(a) - v * math.sin(a), py + u * math.sin(a) + v * math.cos(a)); s.poly([(300, 396), (232, 548), (368, 548)], (112, 122, 144), INK, 4); s.line([(120, 552), (480, 552)], 8); s.line([f(-262), f(262)], 22, INK); s.line([f(-262), f(262)], 15, (206, 214, 230)); x, y = f(-178, -98); s.dot(x, y, 91, INK); s.dot(x, y, 87, (62, 68, 84)); s.dot(x - 8, y - 9, 74, (92, 100, 120)); s.dot(x - 24, y - 30, 34, (150, 160, 182)); s.dot(x - 30, y - 38, 13, (236, 240, 248)); s.text(x + 6, y + 26, "?", 78, YEL, edge=3)
    b0, b1 = f(66, -8), f(256, -8); s.line([f(60, -76), b0, b1, f(262, -76)], 9, WHITE); P = pack(lambda p: (lambda u, v: np.minimum(np.minimum(u - 66, 256 - u), np.minimum(-v - 12, 92 + 40 * np.sin(np.clip((u - 66) / 190, 0, 1) * math.pi) + v)))((p[:, 0] - px) * math.cos(a) + (p[:, 1] - py) * math.sin(a), -(p[:, 0] - px) * math.sin(a) + (p[:, 1] - py) * math.cos(a)), 7.2); s.balls(P, 7.2); s.dot(px, py, 15, INK); s.dot(px, py, 10, (232, 36, 52)); return s.im


# ——— «Ножницы»
def blade(s, x, y, a, L, w0, col=((206, 214, 230), (246, 250, 255), (112, 122, 144)), tail=30):
    f = lambda u, v=0: (x + u * math.sin(a) + v * math.cos(a), y - u * math.cos(a) + v * math.sin(a)); s.poly([f(-tail, -w0 * .6), f(L * .72, -w0), f(L), f(L * .72, w0), f(-tail, w0 * .6)], col[0], INK, 3); s.poly([f(-tail, 0), f(L), f(L * .72, w0), f(-tail, w0 * .6)], col[2]); s.line([f(0, -w0 * .35), f(L * .74, -w0 * .5)], 3, col[1])


def clock():
    s = Pic(); a1, a2 = math.radians(8), math.radians(74); an = lambda p: (np.arctan2(p[:, 0] - C, C - p[:, 1]) + 2 * math.pi) % (2 * math.pi); P = pack(lambda p: (lambda r, t: np.minimum(np.minimum(R - 6 - r, r - 34), np.where((t > a1) & (t < a2), np.minimum(r * np.sin(t - a1) - 11, r * np.sin(a2 - t) - 13), -1)))(np.hypot(p[:, 0] - C, p[:, 1] - C), an(p)), 5.0)
    for i in range(60): t = math.pi * i / 30; r1 = R - (30 if i % 5 == 0 else 13); s.line([(C + r1 * math.sin(t), C - r1 * math.cos(t)), (C + (R - 6) * math.sin(t), C - (R - 6) * math.cos(t))], 6 if i % 5 == 0 else 2.4, WHITE if i % 5 == 0 else (120, 126, 140))
    for i in (12, 3, 6, 9): t = math.pi * i / 6; s.text(C + 202 * math.sin(t), C - 202 * math.cos(t), str(i), 44) if i not in (12, 3) else None
    s.balls(P, 5.0); blade(s, C, C, a2, 238, 15); blade(s, C, C, a1, 250, 13); s.dot(C, C, 24, INK); s.dot(C, C, 19, (232, 36, 52)); s.dot(C, C, 8, WHITE); return s.im


def axe():
    s = Pic(); a = math.radians(24); hx, hy = 300, 60; L = 352; bx, by = hx - L * math.sin(a), hy + L * math.cos(a); cut = lambda p: np.abs(np.hypot(p[:, 0] - hx, p[:, 1] - hy) - 0); top = lambda p: p[:, 1] - 330 - 12 * np.sin(p[:, 0] / 38); hole = lambda p: np.where((p[:, 0] > bx - 40) & (p[:, 0] < 430), np.hypot(p[:, 0] - hx, p[:, 1] - hy) - 408, 99); P = pack(lambda p: np.where(top(p) > 0, np.minimum(rin(p), np.maximum(hole(p), -1)), -1), 6.2); s.balls(P, 6.2)
    for q in range(12): t0, t1 = [math.pi / 2 + a - .10 - u * .72 for u in (q / 12, (q + 1) / 12)]; s.poly([(hx + r * math.cos(t), hy + r * math.sin(t)) for r, t in ((300, t0), (404, t0), (404, t1), (300, t1))], tuple(int(v * (1 - q / 12) ** 1.5 * .34) for v in (190, 210, 250)))
    f = lambda u, v: (hx - u * math.sin(a) + v * math.cos(a), hy + u * math.cos(a) + v * math.sin(a)); s.line([f(0, 0), f(L - 30, 0)], 20, INK); s.line([f(0, 0), f(L - 30, 0)], 13, (176, 110, 60)); e = [f(L - 60, -30), f(L - 60, 30)] + [f(L - 26 + 76 * math.cos(t) * .92, 104 * math.sin(t)) for t in np.linspace(1.18, -1.18, 30)]; s.poly(e, (206, 214, 230), INK, 4); s.poly([f(L - 26 + q * math.cos(t) * .92, q * 1.37 * math.sin(t)) for q, r in ((76, 0),) for t in np.linspace(1.18, -1.18, 30)] + [f(L - 26 + 60 * math.cos(t) * .92, 94 * math.sin(t)) for t in np.linspace(-1.18, 1.18, 30)], (248, 252, 255)); s.dot(hx, hy, 17, INK); s.dot(hx, hy, 12, (232, 36, 52)); return s.im


def iris():
    s = Pic(); n = 8; r0 = 104; tw = .52; P = pack(lambda p: np.min([r0 - ((p[:, 0] - C) * math.cos(2 * math.pi * i / n + tw) + (p[:, 1] - C) * math.sin(2 * math.pi * i / n + tw)) for i in range(n)], 0), 5.0); s.balls(P, 5.0)
    for i in range(n):
        t = 2 * math.pi * i / n + tw; nx, ny = math.cos(t), math.sin(t); tx, ty = -ny, nx; h = r0 * math.tan(math.pi / n); f = lambda u, v: (C + nx * u + tx * v, C + ny * u + ty * v); far = math.sqrt(R ** 2 - r0 ** 2); arc = [(C + (R - 1) * math.cos(q), C + (R - 1) * math.sin(q)) for q in np.linspace(t + math.atan2(far, r0), t + math.atan2(far, r0) - 2 * math.pi / n * 1.0, 24)]; t2 = t + 2 * math.pi / n; a, b = f(r0, h), f(r0, far)
        q2 = 2 * math.pi * (i - 1) / n + tw; p2 = (C + math.cos(q2) * r0 - math.sin(q2) * far, C + math.sin(q2) * r0 + math.cos(q2) * far); pts = [f(r0, -h), a, b] + arc + [p2]; s.poly(pts, mix((206, 214, 230), (104, 114, 136), .5 + .5 * math.cos(t - .8)), INK, 2.4); s.line([f(r0 + 3, -h + 4), f(r0 + 3, far - 26)], 3.2, (246, 250, 255))
    s.ring(C, C, R + 2, 4); return s.im


def shuriken():
    s = Pic(); g = np.random.default_rng(5); P = gas(86, 12, lambda p: np.minimum(rin(p), np.hypot(p[:, 0] - 320, p[:, 1] - 280) - 118), 6, 2.2); s.balls(P, 12, g.random(len(P))); t0 = .35
    for i in range(4):
        t = t0 + math.pi / 2 * i; f = lambda r, a: (320 + r * math.cos(t + a), 280 + r * math.sin(t + a)); s.poly([f(112, 0), f(34, .78), (320, 280), f(34, -.78)], (206, 214, 230), INK, 4); s.poly([f(112, 0), f(34, .78), (320, 280)], (112, 122, 144)); s.line([f(104, 0), f(38, -.70)], 3, (250, 252, 255))
    s.dot(320, 280, 19, INK); s.dot(320, 280, 11, (0, 0, 0))
    for (x, y, h) in ((196, 214, .06), (446, 336, .55), (300, 424, .33)):         # половинки разлетаются
        for sd in (-1, 1): s.d.pieslice(((x + sd * 8 - 17) * K, (y - 17) * K, (x + sd * 8 + 17) * K, (y + 17) * K), -80 if sd > 0 else 100, 100 if sd > 0 else 280, fill=tuple(int(255 * v) for v in colorsys.hsv_to_rgb(h, .84, .96))); s.line([(x + sd * 8 - 3, y - 15), (x + sd * 8 + 3, y + 15)], 3, (255, 250, 240))
    return s.im


def wires():
    s = Pic(); y0 = 292; P = pack(lambda p: np.where(p[:, 1] < y0 - 16, np.where(p[:, 1] > 118 + 10 * np.sin(p[:, 0] / 30), rin(p), -1), -1), 15.5); s.balls(P, 15.5); g = np.random.default_rng(2)
    for x in np.arange(82, 530, 33.0):                                         # под решёткой каждый шар — уже три
        for k in range(5):
            for j in (-1, 0, 1): px, py = x + j * 9 + g.uniform(-2, 2), y0 + 26 + 40 * k + g.uniform(-8, 8); math.hypot(px - C, py - C) < R - 10 and s.ball(px, py, 7.0, np.interp((py - 300) / 230, [0, 1], [.45, .86]) + g.uniform(-.02, .02))
    for x in np.arange(64, 545, 11.0): h = math.sqrt(max(0, R ** 2 - (x - C) ** 2)); s.line([(x, y0 - 15), (x, y0 + 15)], 2.4, (236, 242, 252))
    for y in (y0 - 17, y0 + 17): h = math.sqrt(R ** 2 - (y - C) ** 2); s.line([(C - h, y), (C + h, y)], 12, INK); s.line([(C - h, y), (C + h, y)], 8, (232, 36, 52))
    return s.im


def needle():
    s = Pic(); g = np.random.default_rng(11); P, Q = np.zeros((0, 2)), np.zeros(0)
    for r in (62, 50, 44, 36, 30, 26, 22, 18, 15, 12, 10, 8):
        for _ in range(900):
            q = g.uniform(60, 540, 2)
            if q[1] > 215 and R - math.hypot(*(q - C)) > r + 1 and (len(P) == 0 or (np.hypot(*(P - q).T) - Q - r).min() > 1) and not (abs(q[0] - 300) < r + 20 and q[1] < 300 + r): P = np.vstack([P, q]); Q = np.r_[Q, r]
    s.balls(P, Q, g.random(len(P)), 3); s.poly([(300 - 13, 20), (300 + 13, 20), (300 + 9, 190), (300, 286), (300 - 9, 190)], (206, 214, 230), INK, 4); s.poly([(300, 20), (313, 20), (309, 190), (300, 286)], (112, 122, 144)); s.line([(293, 40), (295, 190)], 3, (250, 252, 255)); s.glow(300, 292, 84, (255, 240, 200), .8)
    for i in range(11): a = 2 * math.pi * i / 11 + .2; s.line([(300 + 22 * math.cos(a), 292 + 22 * math.sin(a)), (300 + (40 + 10 * (i % 2)) * math.cos(a), 292 + (40 + 10 * (i % 2)) * math.sin(a))], 4.5, YEL)
    return s.im


def flippers():
    s = Pic();
    for sd in (-1, 1):
        x, y = 300 + sd * 150, 430; a = math.radians(-24 if sd < 0 else 22); L = 126; tx, ty = x - sd * L * math.cos(a), y - (L * math.sin(a) * (1 if sd > 0 else -1)); s.line([(300 + sd * 236, 372), (x, y)], 12, (120, 126, 140)); n = np.array([-(ty - y), tx - x]) / L; pts = [(x + n[0] * 21, y + n[1] * 21), (tx + n[0] * 10, ty + n[1] * 10), (tx - n[0] * 10, ty - n[1] * 10), (x - n[0] * 21, y - n[1] * 21)]
        s.dot(x, y, 25, INK); s.dot(tx, ty, 14, INK); s.poly(pts, (232, 36, 52), INK, 4); s.dot(x, y, 21, (232, 36, 52)); s.dot(tx, ty, 10, (232, 36, 52)); s.dot(x, y, 10, WHITE)
    g = np.random.default_rng(9); P = gas(130, 10.5, lambda p: np.where(p[:, 1] < 372 - .0 * p[:, 0], rin(p), -1), 9, 2.25); s.balls(P, 10.5); s.ball(300, 470, 10.5, .99); s.ball(296, 520, 10.5, .60); s.line([(300, 492), (300, 498)], 3, (120, 126, 140)); return s.im


def maze():
    s = Pic(); g = np.random.default_rng(4); W = [214, 166, 118, 70]; gaps = [1.2, 3.6, 5.6, 2.4];
    for r, a in zip(W, gaps): d = math.degrees(a); wd = math.degrees(44 / r); s.arc(C, C, r, d + wd / 2, d - wd / 2 + 360, 6)
    for r0, r1, a in ((214, 262, 2.5), (214, 262, 5.2), (166, 214, .55), (166, 214, 4.6), (118, 166, 2.9), (118, 166, .9), (70, 118, 4.2)): s.line([(C + r0 * math.cos(a), C + r0 * math.sin(a)), (C + r1 * math.cos(a), C + r1 * math.sin(a))], 6)
    rr = R + 0; P = []
    for r0, r1, a0, a1 in ((217, 262, .02, 2.42), (169, 211, 1.0, 3.75), (121, 163, 3.3, 5.75), (73, 115, 4.9, 7.6)):
        for r in np.arange(r0 + 8, r1 - 6, 13.2): P += [(C + r * math.cos(t), C + r * math.sin(t)) for t in np.arange(a0 + 9 / r, a1, 13.6 / r)]
    P = np.array(P); P += g.normal(0, .7, P.shape); u = np.argsort(np.arange(len(P))) / len(P); s.balls(P, 6.4, .02 + .80 * u); s.glow(C, C, 60, (255, 219, 74), .8); s.poly([(C + (26 if i % 2 == 0 else 11) * math.cos(math.pi * i / 5 - math.pi / 2), C + (26 if i % 2 == 0 else 11) * math.sin(math.pi * i / 5 - math.pi / 2)) for i in range(10)], YEL, INK, 2); return s.im


def billiard():
    s = Pic(False); s.dot(C, C, R + 22, (120, 70, 34)); s.ring(C, C, R + 20, 4, (176, 112, 60)); s.dot(C, C, R + 3, INK); s.dot(C, C, R, (14, 104, 70));
    for i in range(6): t = math.pi / 3 * i + math.pi / 6; s.dot(C + (R - 2) * math.cos(t), C + (R - 2) * math.sin(t), 27, (0, 0, 0))
    P = [(330 + 17.6 * i * .5 * math.sqrt(3) - 80, 300 + 17.6 * (j - i / 2)) for i in range(15) for j in range(i + 1)]; g = np.random.default_rng(3); P = np.array(P); d = np.hypot(P[:, 0] - 250, P[:, 1] - 300); k = np.exp(-d / 62)[:, None]; P = P + (P - np.array([236, 300])) * k * .9 + g.normal(0, 5, P.shape) * k; s.balls(P, 8.6, g.random(len(P))); s.line([(74, 300), (196, 300)], 5, (190, 226, 210)); s.dot(214, 300, 13, (170, 176, 190)); s.dot(214, 300, 11.6, (246, 248, 252)); s.dot(210, 296, 4, WHITE); s.line([(20, 300), (62, 300)], 9, (214, 168, 100)); return s.im


V1 = [("ЗУБАСТЫЕ ВАЛИКИ", "Каждый проход — вдвое больше", shredder), ("ДУЭЛЬ ПАСТЕЙ", "Кто кого съест?", duel), ("ПАСТЬ В ПАСТИ", "Выберется ли шарик наружу?", nested), ("ЦЕПЬ", "Сколько шаров её порвут?", chain), ("ДВЕРЦА", "Рассортирует ли 1 000 шаров?", sorter), ("ПОРШЕНЬ", "Когда сорвёт крышку?", piston), ("ДОМИНО", "Упадут ли все 2 000?", domino), ("ЭТАЖИ", "Каждый держит в 4 раза больше", floors), ("ВЕСЫ", "Сколько мелких поднимут его?", scales)]
V2 = [("ЧАСЫ-ЛЕЗВИЯ", "Могут ли шары остановить время?", clock), ("ТОПОР-МАЯТНИК", "Когда он застрянет?", axe), ("8 ЛЕЗВИЙ", "Сколько влезет, пока закроются?", iris), ("СЮРИКЕН", "Чего коснулся — то пополам", shuriken), ("СТРУНЫ", "Каждый проход — втрое больше", wires), ("ИГЛА", "Шары растут, пока не лопнут", needle), ("ФЛИППЕРЫ", "Удержат ли они тысячу шаров?", flippers), ("ЛАБИРИНТ", "Кто первым дойдёт до звезды?", maze), ("БИЛЬЯРД", "Один удар. Сколько упадёт?", billiard)]


def one(f): return f().convert("RGB").resize((392, 392), Image.LANCZOS)


def board(items, title, out):
    w, h = 400, 470; im = Image.new("RGB", (3 * w, 78 + math.ceil(len(items) / 3) * h), (22, 23, 30)); d = ImageDraw.Draw(im); F = lambda n: ImageFont.truetype(DJV, n); d.text((600, 40), title, font=F(30), fill=WHITE, anchor="mm")
    with ProcessPoolExecutor(4) as p: pics = list(p.map(one, [q[2] for q in items]))
    for i, ((name, ask, _), q) in enumerate(zip(items, pics)): x, y = i % 3 * w, 78 + i // 3 * h; im.paste(q, (x + 4, y)); d.text((x + 14, y + 398), str(i + 2), font=F(46), fill=YEL); t = 14 + d.textlength(str(i + 2), font=F(46)) + 14; d.text((x + t, y + 402), name, font=F(23), fill=WHITE); d.text((x + t, y + 433), ask, font=F(16), fill=(186, 192, 208))
    im.save(out, quality=80); print(out, im.size)


if __name__ == "__main__":
    a = sys.argv[1:] or ("maw", "shears")
    if "maw" in a: board(V1, "Ролик «ЗУБАСТЫЙ»: что идёт после первой сцены", OUT / "board_maw.jpg")
    if "shears" in a: board(V2, "Ролик «НОЖНИЦЫ»: что идёт после первой сцены", OUT / "board_shears.jpg")
