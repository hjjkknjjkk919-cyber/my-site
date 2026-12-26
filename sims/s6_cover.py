"""Обложка ролика s2d06: слева начало первой сцены (1 шарик перед пастью), справа её последний кадр — те же шары, ровно столько, сколько насчитал счётчик.
Дракон — тот же рельефный рисунок, что в сцене (dragon_hd), только голова крупнее. python3 s6_cover.py [имя.jpg] [расцветка] → out/s2d06/имя.jpg (без метаданных)"""
import math, sys
import numpy as np
from PIL import Image
import clean_meta
import dragon_hd as HD
import s6_dragon as S
from dragon_art import LH
from s3_base import hue_rgb, splat
from s6_sketch import K, OUT, Pen
from thumbs_trap import C0, H, HW, RC, W, beads, fat

BIG = 1.62                                                                     # голова крупнее, чем в сцене: обложку смотрят размером с ноготь
fr = lambda p: np.asarray(p.out(), np.float32).copy()


def left(pal):
    p = Pen(); p.ring(); f = fr(p); z = 2.17 * BIG * RC / 492; splat(f, np.array([C0[0] + 292.0]), np.array([C0[1] + 196.0]), np.array([54.0]), hue_rgb([.055]).astype(np.float32))
    HD.Dragon(C0, RC, 121, 880, 46, z, 1.0, .34, 1.0, (.85, -.35), .25, pal=pal, t=.62, v=2200.0, hot=.85).paint(f, box=(0, 0, HW, H), ss=3); return f


def right(pal):
    s = S.Scene(); i = int((s.bite + .30) * 60); q, r, j = s.at(i); n = int(round(float(s.z["cnt"][i]))); assert len(q) == n == S.N; k = RC / S.RI; q = np.array(C0) + (q - S.C) * k; p = Pen(); beads(p.im, q, float(r.mean()) * k, K); p.ring(); f = fr(p)
    z = float(s.z["z"][i]) * BIG * k; lead = LH * z * .92; L = 2 * math.pi * RC - lead * .56; HD.Dragon(C0, RC, math.degrees(math.radians(90) + lead * .62 / RC), L, float(s.z["W"][i]) * k * 1.10, z, .30, 0.0, 0.0, (0, 0), 1.0, lift=62 * BIG * k, pal=pal, t=.4, v=900.0).paint(f, box=(0, 0, HW, H), ss=3); return f, n


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "cover_dragon_v2.jpg"; pal = sys.argv[2] if len(sys.argv) > 2 else "ruby"; b, n = right(pal); im = Image.new("RGB", (W, H), (255, 255, 255)); [im.paste(Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)), (x, 0)) for f, x in ((left(pal), 0), (b, W - HW))]
    fat(im, C0[0], 32, "1 BALL", 150, (255, 255, 255)); fat(im, W - C0[0], 34, f"{n:,} BALLS", 128, (255, 219, 74)); im.save(OUT / name, quality=93); clean_meta.check(OUT / name); print(OUT / name, "шаров нарисовано", n)
