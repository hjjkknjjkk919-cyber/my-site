"""Чертежи на замену №1 и №3 (слова пользователя 28.12.2026: «эти заменить чем то»): фигуры, линии, шары, и всё настоящее.
python3 real_draft2.py → out/next/plan_real2.jpg"""
import math
import cv2
import numpy as np
from PIL import Image, ImageDraw
from glow_view import halo
from real_draft import OUT, RU, new, words
from s7_kit import RED, WHITE, YELLOW, circle, hue_rgb, line, say, shape, splat

rg = np.random.default_rng(11); Q3 = math.sqrt(3); XJ = 1.5 - math.sqrt(Q3 - .75)
A, B_, C_, D_, E_ = map(np.array, ((0.0, 0), (1.0, Q3), (2.0, 0), (.5, Q3 / 2), (1.5, Q3 / 2))); J_, K_ = np.array((XJ, 0.0)), np.array((XJ + 1, 0.0)); foot = lambda p: E_ + (J_ - E_) * np.dot(p - E_, J_ - E_) / np.dot(J_ - E_, J_ - E_); L_, M_ = foot(D_), foot(K_)
rot = lambda P, c, a: (np.asarray(P) - c) @ np.array(((math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)))) + c


def dudeney(u):
    """Четыре куска треугольника на петлях (Дьюдени, 1907): u 0 — треугольник, 1 — квадрат той же площади."""
    a = math.pi * u; p1 = np.array((D_, B_, E_, L_)); p2 = rot((A, D_, L_, J_), D_, -a); p4 = rot((K_, C_, E_, M_), E_, a); p3 = rot(rot((J_, K_, M_), K_, a), E_, a); return [p1, p2, p4, p3]


def folds():
    f = new(); S = 100.0; k = S / 3 ** .25; X0, Y0, nx, ny = 850, 430, 10, 6; sq = dudeney(1.0); V = np.vstack(sq); e = J_ - E_; an = math.atan2(e[1], e[0])
    def put(u, x, y, k, c, spin=0.0):
        P = dudeney(u); m = np.vstack(P); o = (m.min(0) + m.max(0)) / 2; R = np.array(((math.cos(spin), -math.sin(spin)), (math.sin(spin), math.cos(spin))))
        for i, p in enumerate(P): q = (p - o) @ R.T * (k, -k) + (x, y); d = (1.0, .80, .62, .90)[i]; shape(f, q, c * d + 18, c * d * .72); line(f, np.vstack([q, q[:1]]), 2.5, (0, 0, 0))
    m = V @ np.array(((math.cos(-an), -math.sin(-an)), (math.sin(-an), math.cos(-an)))).T
    for j in range(ny):
        for i in range(nx):
            if j == 0 and i > 5: continue
            put(1.0, X0 + (i + .5) * S, Y0 + (j + .5) * S, k, hue_rgb(np.array([((i + j * 1.7) / 17) % 1]))[0].astype(float), -an)
    line(f, [(X0 - 6, Y0 - 60), (X0 - 6, Y0 + ny * S + 6), (X0 + nx * S + 6, Y0 + ny * S + 6), (X0 + nx * S + 6, Y0 - 60)], 10, WHITE)
    for u, x, y, h, s in ((0, 900, 130, .02, 0), (.22, 1120, 150, .12, .2), (.52, 1350, 150, .36, .1), (.80, 1570, 210, .56, -.5), (1, 1770, 300, .80, -an)): put(u, x, y, k * 1.12, hue_rgb(np.array([h]))[0].astype(float), s)
    words(f, [("EVERY TRIANGLE", WHITE), ("FOLDS INTO", WHITE), ("A SQUARE.", WHITE), ("ANY GAPS LEFT?", RED)], "TRIANGLES", "56 OF 60"); return f


def holes():
    f = new(); x0, y0, s, n = 850, 70, 47, 20; box = lambda a, b, c, d, w, col: line(f, [(a, b), (c, b), (c, d), (a, d), (a, b)], w, col); shape(f, np.array([(x0, y0), (x0 + n * s, y0), (x0 + n * s, y0 + n * s), (x0, y0 + n * s)], float), (44, 30, 78), (24, 18, 48)); P = []
    for j in range(n):
        for i in range(n):
            x, y = x0 + (i + .5) * s, y0 + (j + .5) * s; u, v = (i - 9.5) / 8.2, (9.0 - j) / 8.2 + .12; heart = (u * u + v * v - .62) ** 3 - 1.35 * u * u * v ** 3 < 0; c = np.array((255, 60, 92) if heart else (64, 150, 255), float); on = rg.random() < .84; splat(f, np.array([x]), np.array([y]), np.array([17.5]), np.array([c * (.95 if on else .20)], np.float32)); on and P.append((x, y))
    P = np.array(P); splat(f, P[:, 0], P[:, 1], np.full(len(P), 10.5), np.full((len(P), 3), 245, np.float32)); F = np.array([(x0 + rg.uniform(30, n * s - 30), y0 + rg.uniform(.35, 1) * (n * s - 26)) for _ in range(60)]); [line(f, [(x - 34, y - 58), (x, y)], 9, WHITE, .35) for x, y in F]; splat(f, F[:, 0], F[:, 1], np.full(len(F), 14.0), np.full((len(F), 3), 255, np.float32)); box(x0 - 7, y0 - 7, x0 + n * s + 7, y0 + n * s + 7, 13, WHITE)
    words(f, [("400 BALLS,", WHITE), ("400 HOLES.", WHITE), ("CAN EVERY BALL", WHITE), ("GET HOME?", RED)], "BALLS HOME", "337"); return f


def spiro():
    f = new(); R, r = 470.0, 470.0 * 45 / 105
    for k, d in enumerate((.92, .74, .56, .38, .20)):
        t = np.linspace(0, 2 * np.pi * 3 * (1 if k else .72), 2600); q = np.c_[1317 + (R - r) * np.cos(t) + d * r * np.cos((R - r) / r * t), 540 + (R - r) * np.sin(t) - d * r * np.sin((R - r) / r * t)]; line(f, q, 5, hue_rgb(np.array([(.02, .12, .36, .56, .80)[k]]))[0].astype(float))
    tooth = lambda cx, cy, r, n, a, s: [line(f, [(cx + (r - s * 8) * math.cos(a + 2 * math.pi * i / n), cy + (r - s * 8) * math.sin(a + 2 * math.pi * i / n)), (cx + (r + s * 5) * math.cos(a + 2 * math.pi * i / n), cy + (r + s * 5) * math.sin(a + 2 * math.pi * i / n))], 6, WHITE) for i in range(n)]
    circle(f, 1317, 540, R + 22, 14.0, np.array([255.0, 255, 255])); tooth(1317, 540, R + 6, 105, 0, -1); t = 2 * math.pi * 3 * .72; cx, cy = 1317 + (R - r) * math.cos(t), 540 + (R - r) * math.sin(t); circle(f, cx, cy, r - 14, 5.0, np.array([255.0, 255, 255])); tooth(cx, cy, r - 6, 45, -(R - r) / r * t, 1); x, y = cx + .92 * r * math.cos((R - r) / r * t), cy - .92 * r * math.sin((R - r) / r * t); splat(f, np.array([x]), np.array([y]), np.array([17.0]), np.array([[255, 255, 255]], np.float32))
    words(f, [("1 WHEEL.", WHITE), ("5 PENS.", WHITE), ("WHEN WILL THE", WHITE), ("LINE CLOSE?", RED)], "TURNS", "128"); return f


def times():
    f = new(); n = 240; a = -np.pi / 2 + 2 * np.pi * np.arange(n) / n; P = np.c_[1317 + 480 * np.cos(a), 540 + 480 * np.sin(a)]; m = 2.0
    for i in range(n): b = -np.pi / 2 + 2 * np.pi * ((i * m) % n) / n; line(f, [P[i], (1317 + 480 * math.cos(b), 540 + 480 * math.sin(b))], 2.6, hue_rgb(np.array([(i / n) % 1]))[0].astype(float), .92)
    circle(f, 1317, 540, 490, 7.0, np.array([255.0, 255, 255])); splat(f, P[:, 0], P[:, 1], np.full(n, 5.0), np.full((n, 3), 255, np.float32)); words(f, [("240 STRAIGHT LINES.", WHITE), ("TIMES 2 =", WHITE), ("A HEART.", WHITE), ("WHAT IS TIMES 34?", RED)], "TIMES", "2"); return f


T = [(7, folds, "Треугольник → квадрат", "настоящая головоломка на петлях"), (8, holes, "400 шаров и 400 лунок", "наклоняем доску, как в игрушке"), (9, spiro, "Спирограф", "колесо и ручка из детства"), (10, times, "Таблица умножения рисует", "×2 сердце, дальше цветы")]
if __name__ == "__main__":
    q = np.vstack(dudeney(1.0)); hull = cv2.convexHull(q.astype(np.float32))[:, 0]; print("квадрат: площадь оболочки", round(float(cv2.contourArea(hull)), 4), "должно быть", round(Q3, 4))
    S = Image.new("RGB", (1200, 800), (16, 16, 18)); D = ImageDraw.Draw(S); D.text((20, 12), "ВМЕСТО №1 И №3: выберите два номера", font=RU(27), fill="#8fe08a")
    for i, (no, fn, a, b) in enumerate(T): x, y = 12 + (i % 2) * 594, 58 + (i // 2) * 370; im = Image.fromarray(np.clip(halo(fn()), 0, 255).astype(np.uint8)).resize((582, 327), Image.LANCZOS); S.paste(im, (x, y)); w = 46 if no < 10 else 62; D.rectangle((x, y, x + w, y + 46), fill="#ffd92e"); D.text((x + w / 2, y + 23), str(no), font=RU(32), fill="#000", anchor="mm"); D.text((x + 6, y + 330), a, font=RU(18), fill="#fff"); D.text((x + 6 + D.textlength(a, RU(18)) + 10, y + 333), b, font=RU(14, ""), fill="#b9b9b9")
    S.save(OUT / "plan_real2.jpg", quality=84); print(OUT / "plan_real2.jpg", S.size)
