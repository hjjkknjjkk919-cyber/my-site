"""Дракончики-дети в красках главного дракона (dragon_art): зелёное тело, жёлтое пузо, оранжевые шипы, большие жёлтые глаза. Анфас, без когтей.
Мера: рост ≈ 100, (0, 0) — лапки, вверх — минус. Всё рисуется заранее картинками (тело, крылья, веки), на кадре их ставит stamp из s6_kit, зрачки — отдельно: они смотрят куда угодно."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from dragon_art import BL, BD, BOD, BONE, INK, OD, OR, YE2, YEL

K = 1.4; SS = 4; X0, Y0, X1, Y1 = -92.0, -132.0, 92.0, 32.0                      # K — точек на единицу рисунка; поле рисунка; середина поля — (0, -50)
SKIN = {"green": ((30, 190, 106), (12, 124, 84), (146, 248, 172)), "teal": ((24, 188, 196), (10, 118, 136), (150, 246, 246)), "blue": ((58, 132, 255), (26, 72, 188), (170, 208, 255)), "violet": ((156, 96, 255), (92, 44, 190), (216, 188, 255)), "red": ((240, 70, 74), (160, 28, 52), (255, 176, 164)), "lime": ((150, 212, 44), (88, 142, 16), (224, 250, 150)), "pink": ((255, 104, 172), (190, 44, 116), (255, 198, 224))}
EYE = 13.5, -70.0, 13.0                                                         # глаза: ± по x, y, радиус


class Pen:
    def __init__(s): s.k = K * SS; s.im = Image.new("RGBA", (int((X1 - X0) * s.k), int((Y1 - Y0) * s.k)), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def xy(s, q): return [((x - X0) * s.k, (y - Y0) * s.k) for x, y in q]
    def poly(s, q, c, e=3.4, ink=INK):
        q = s.xy(q)
        if e: s.d.line(q + q[:2], fill=ink, width=int(2 * e * s.k), joint="curve")
        s.d.polygon(q, fill=c)
    def oval(s, x, y, a, b, c, e=3.4, t=0.0, ink=INK): u = np.linspace(0, 2 * math.pi, 72, endpoint=False); p = np.c_[a * np.cos(u), b * np.sin(u)]; r = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]); s.poly([tuple(v) for v in p @ r + (x, y)], c, e, ink)
    def line(s, q, c, w):
        q = s.xy(q); w = w * s.k; s.d.line(q, fill=c, width=int(w), joint="curve"); [s.d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=c) for x, y in (q[0], q[-1])]
    def out(s): a = np.asarray(s.im, np.float32) / 255; a[..., :3] *= a[..., 3:]; h, w = a.shape[0] // SS, a.shape[1] // SS; return a[:h * SS, :w * SS].reshape(h, SS, w, SS, 4).mean((1, 3)).astype(np.float32)


@lru_cache(None)
def body(c):
    """Тело с головой и пустыми глазами (зрачки и веки — отдельно)."""
    G, GD, GH = SKIN[c]; p = Pen(); u = np.linspace(0, 1, 30); tx, ty = 14 + 46 * u, -9 - 4 * np.sin(u * 3.2) - 30 * u ** 3; w = 8.5 * (1 - u) + 2.4; top = np.c_[tx, ty - w]; bot = np.c_[tx, ty + w][::-1]; p.poly([tuple(v) for v in np.r_[top, bot]], G); p.poly([(48, -41), (72, -35), (66, -62)], OR)                       # хвост со стрелкой
    for x, h, a in ((0, 15, 0), (-13, 11, -.35), (13, 11, .35)): p.poly([(x - 7, -89), (x + 16 * a, -92 - h), (x + 7, -89)], OR)                                                                                              # гребешок
    for s in (-1, 1): p.oval(12 * s, -4, 10.5, 6.6, G)                          # лапки держатся за ветку
    p.oval(0, -28, 25, 28, G); p.oval(0, -23, 16.5, 21, BL, 0)
    for y in (-34, -25, -16, -8): p.line([(-11 + abs(y + 23) * .22, y), (11 - abs(y + 23) * .22, y)], BD, 2.6)
    for s in (-1, 1): p.oval(22 * s, -33, 6, 11, G, 3.0, .42 * s)               # ручки
    for s in (-1, 1): p.poly([(9 * s, -88), (21 * s, -111), (25 * s, -82)], BONE); p.poly([(31 * s, -76), (48 * s, -83), (33 * s, -61)], OR)                                                                                  # рожки и ушки
    p.oval(0, -67, 35, 27, G); p.oval(0, -86, 15, 4.2, GH, 0); p.oval(0, -53.5, 20, 11, GH, 0); [p.oval(5.5 * s, -58, 1.9, 1.6, GD, 0) for s in (-1, 1)]; u = np.linspace(-1, 1, 18); p.line([(9 * a, -51 + 3.8 * (1 - a * a)) for a in u], INK, 2.3)
    for s in (-1, 1): p.oval(EYE[0] * s, EYE[1], EYE[2], EYE[2] + .6, YEL, 2.8); p.oval(EYE[0] * s, EYE[1] + 1, EYE[2] - 2, EYE[2] - 1.6, YE2, 0)
    return p.out()


@lru_cache(None)
def lid(c, k):
    """Веки: k = 0 — нет, 1 — спокойный прищур, 2 — закрыты, 3 — радость (дужки вверх)."""
    G, GD, GH = SKIN[c]; p = Pen()
    for s in (-1, 1):
        x, y, r = EYE[0] * s, EYE[1], EYE[2] + .9
        if k in (1, 2): h = -.36 if k == 1 else 1.0; t = np.linspace(-1, 1, 40); lo = np.minimum(h + .10 * (1 - t * t), np.sqrt(np.maximum(0, 1 - t * t))); hi = -np.sqrt(np.maximum(0, 1 - t * t)); m = lo > hi; p.poly([(x + r * a, y + r * b) for a, b in zip(t[m], hi[m])] + [(x + r * a, y + r * b) for a, b in zip(t[m][::-1], lo[m][::-1])], G, 0); p.line([(x + r * a, y + r * b) for a, b in zip(t[m], lo[m])], INK, 2.6)
        if k == 3: p.oval(x, y, r + 1.6, r + 2.0, G, 0); t = np.linspace(-1, 1, 24); p.line([(x + 10 * a, y + 4 - 10 * (1 - a * a)) for a in t], INK, 4.0)
    return p.out()


@lru_cache(None)
def wings(a, q):
    """Пара крыльев: a — взмах (градусы, минус — вверх), q — 1 раскрыты, 0 сложены за спиной."""
    p = Pen(); a = math.radians(a * q + 62 * (1 - q)); L = .52 + .48 * q
    for s in (-1, 1):
        o = np.array([14.0, -47.0]); T = [o + L * l * np.array([math.cos(a + b * (.55 + .45 * q)), math.sin(a + b * (.55 + .45 * q))]) for l, b in ((70, 0.0), (62, .52), (47, 1.10))]; E = np.array([13.0, -22.0]); P = [o]; X = T + [E]
        for i, t in enumerate(X):
            P.append(t)
            if i < 3: m = (t + X[i + 1]) / 2; P += [t * .5 + m * .5 + (o - m) * .20, m + (o - m) * .30, X[i + 1] * .5 + m * .5 + (o - m) * .20]
        f = lambda v: (v[0] * s, v[1]); p.poly([f(v) for v in P], (255, 158, 66)); [p.line([f(o), f(t)], OD, 3.4) for t in T[1:]]; p.line([f(o), f(T[0])], OR, 6.0)
    return p.out()
