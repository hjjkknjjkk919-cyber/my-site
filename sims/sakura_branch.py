"""Детальная ветка сакуры: сужающийся ствол с корой и бликом, отростки, цветы из 5 лепестков с тычинками, бутоны.
draw_branch(layer, rng, x, y, ang, length, width, bloom=1.0) — рисует на RGBA-слое (лучше в 2× и потом уменьшить)."""
import math
import numpy as np
from PIL import Image, ImageDraw

BARK, BARK_HI, BARK_LO = (44, 28, 36), (96, 66, 78), (22, 14, 20)
PETAL, PETAL_EDGE, PETAL_IN, CORE = (255, 186, 208), (255, 222, 232), (238, 130, 165), (255, 214, 120)


def _path(rng, x, y, ang, length, step, curl):
    pts = [(x, y)]; a = ang; bend = rng.normal(0, curl)
    for _ in range(int(length / step)):
        a += bend + rng.normal(0, curl * 0.8); bend *= 0.92
        x += math.cos(a) * step; y += math.sin(a) * step; pts.append((x, y))
    return pts


def _taper(d, pts, w0, w1, col, hi=None):
    n = len(pts)
    for i in range(n - 1):
        w = w0 + (w1 - w0) * i / (n - 1)
        d.line([pts[i], pts[i + 1]], fill=col, width=max(1, int(w)))
        d.ellipse((pts[i][0] - w / 2, pts[i][1] - w / 2, pts[i][0] + w / 2, pts[i][1] + w / 2), fill=col)
    if hi is not None:                                                    # блик коры по верхнему краю
        for i in range(n - 1):
            w = w0 + (w1 - w0) * i / (n - 1); off = -w * 0.28
            d.line([(pts[i][0], pts[i][1] + off), (pts[i + 1][0], pts[i + 1][1] + off)], fill=hi, width=max(1, int(w * 0.18)))


def flower(d, x, y, r, rot, a=255, open_=1.0):
    for j in range(5):
        t = rot + j * 2 * math.pi / 5; px, py = x + math.cos(t) * r * 0.55 * open_, y + math.sin(t) * r * 0.55 * open_
        pr = r * 0.52
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=PETAL_IN + (a,))
        d.ellipse((px - pr * 0.86 + math.cos(t) * pr * .12, py - pr * 0.86 + math.sin(t) * pr * .12, px + pr * 0.86 + math.cos(t) * pr * .12, py + pr * 0.86 + math.sin(t) * pr * .12), fill=PETAL + (a,))
        ex, ey = x + math.cos(t) * r * 0.95, y + math.sin(t) * r * 0.95           # вырезка-сердечко на кончике
        d.ellipse((ex - r * .1, ey - r * .1, ex + r * .1, ey + r * .1), fill=PETAL_EDGE + (a,))
    d.ellipse((x - r * .28, y - r * .28, x + r * .28, y + r * .28), fill=(250, 120, 150, a))
    for j in range(7):                                                    # тычинки
        t = rot * 1.7 + j * 2 * math.pi / 7; sx, sy = x + math.cos(t) * r * .38, y + math.sin(t) * r * .38
        d.line([(x, y), (sx, sy)], fill=(255, 235, 240, a), width=max(1, int(r * .05)))
        d.ellipse((sx - r * .07, sy - r * .07, sx + r * .07, sy + r * .07), fill=CORE + (a,))


def bud(d, x, y, r, rot):
    c, s = math.cos(rot), math.sin(rot)
    pts = [(x + c * r * 1.3 * math.cos(t) - s * r * .8 * math.sin(t), y + s * r * 1.3 * math.cos(t) + c * r * .8 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14)]
    d.polygon(pts, fill=(226, 96, 136, 255)); d.ellipse((x - r * .4, y - r * .4, x + r * .3, y + r * .3), fill=(255, 170, 196, 255))


def draw_branch(lay, rng, x, y, ang, length, width, bloom=1.0, depth=0):
    d = ImageDraw.Draw(lay)
    pts = _path(rng, x, y, ang, length, step=max(6, width * 0.7), curl=0.05 + 0.04 * depth)
    _taper(d, pts, width, max(1.5, width * 0.22), BARK, BARK_HI if width > 6 else None)
    if width > 10:                                                        # кора: тёмные штрихи-чешуйки
        for i in range(0, len(pts) - 1, 3):
            w = width * (1 - 0.78 * i / len(pts)); px, py = pts[i]
            d.line([(px - w * .2, py - w * .1), (px + w * .2, py + w * .15)], fill=BARK_LO, width=max(1, int(w * .12)))
    n_tw = int(length / max(60, width * 6)) if depth < 2 else 0          # отростки
    for _ in range(n_tw):
        i = int(rng.uniform(0.2, 0.9) * (len(pts) - 1)); px, py = pts[i]
        a0 = math.atan2(pts[i + 1][1] - py, pts[i + 1][0] - px) + rng.choice([-1, 1]) * rng.uniform(0.45, 1.0)
        draw_branch(lay, rng, px, py, a0, length * rng.uniform(0.25, 0.45), max(2.0, width * (1 - i / len(pts)) * 0.55), bloom, depth + 1)
    if depth >= 1 or width < 8:                                           # цветы гроздьями ближе к кончикам + бутоны
        for i in range(len(pts) // 2, len(pts), 2):
            if rng.random() > 0.55 * bloom: continue
            px, py = pts[i]; r = rng.uniform(9, 15) * (1.2 if depth == 0 else 1)
            ox, oy = rng.normal(0, r * .8, 2)
            if rng.random() < 0.22: bud(d, px + ox, py + oy, r * .45, rng.uniform(0, 6.28))
            else: flower(d, px + ox, py + oy, r, rng.uniform(0, 6.28), open_=rng.uniform(.85, 1.05))
    elif width >= 8:                                                      # на толстой ветке — редкие цветы прямо на коре
        for i in range(len(pts) // 3, len(pts), 5):
            if rng.random() < 0.35 * bloom:
                px, py = pts[i]; flower(d, px + rng.normal(0, 6), py - width * .4, rng.uniform(10, 14), rng.uniform(0, 6.28))
