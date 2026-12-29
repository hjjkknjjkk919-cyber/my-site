"""Черновики s2d07 v3: Луна (место 2) и галактики (место 5) переработаны. Слова 29.12.2026: «верни галактики и луну на прежние места просто переработай их».
python3 s7_draft3.py → out/s2d07/plan_4.jpg"""
import colorsys, math
import numpy as np
import s7_draft as D
from s7_draft import A, G, S, W, Y, Pen, arc
pi = math.pi; rg = np.random.default_rng(7); hue = lambda h, v=1.0, s=.78: tuple(int(255 * c) for c in colorsys.hsv_to_rgb(h % 1, s, v))
dot = lambda p, x, y, r, c: p.C(x, y, r, c, 1, c)


def pack(R, r):
    """Соты внутри круга."""
    return [(x, y) for k in range(-40, 41) for i in range(-40, 41) for x, y in [((i + (k % 2) * .5) * 2 * r, k * r * 1.74)] if x * x + y * y < (R - r) ** 2]


def earth(p, x, y, r):
    p.C(x, y, r, W, 2.2, (28, 92, 190)); [p.P([(x + r * a, y + r * b) for a, b in q], (70, 176, 84), 1, (70, 176, 84)) for q in ([(-.62, -.52), (-.10, -.66), (.02, -.36), (-.22, -.16), (-.34, .06), (-.56, -.14)], [(-.16, .14), (.20, .20), (.16, .52), (-.04, .80), (-.16, .46)], [(.44, -.56), (.76, -.30), (.70, .02), (.46, -.12)])]


def pic1(p):                                                                     # Луна рвётся в кольцо
    for k in range(9):
        R = 60 + k * 6.6; n = int(2 * pi * R / 8.2)
        for i in range(n): a = 2 * pi * i / n + k; dot(p, 268 + R * math.cos(a), 154 + R * math.sin(a) * .98, 2.5, hue(k / 10.5))
    earth(p, 268, 154, 40)
    for x, y in pack(33, 3.1): dot(p, 58 + x, 96 + y, 2.6, hue(math.hypot(x, y) / 36))
    for t in np.linspace(0, 1, 26): a = pi * 1.06 + .85 * t; R = 176 - 62 * t; dot(p, 268 + R * math.cos(a) + rg.normal(0, 2.4), 154 + R * math.sin(a) + rg.normal(0, 2.4), 2.4, hue(t * .9))
    p.bend([(58, 142), (76, 190), (128, 224)], A, 2.8, 9)


def pic2(p):                                                                     # Как родилась Луна
    for x, y in pack(60, 3.6): q = math.hypot(x, y) / 60; dot(p, 128 + x, 172 + y, 3.0, hue(.13 - .13 * q) if q < .80 else (52, 128, 220))
    for x, y in pack(29, 3.6): q = math.hypot(x, y) / 29; dot(p, 196 + x, 104 + y, 3.0, hue(.80 + .10 * q))
    p.R((262, 62), (228, 82), W, 2.6, 9)
    for _ in range(70): a = rg.uniform(-.75, .45); r = rg.uniform(70, 200) ** 1.0; dot(p, 128 + r * math.cos(a) * 1.02, 172 + r * math.sin(a) * .62, rg.uniform(1.8, 3.2), hue(rg.uniform(.0, .14)) if rg.random() < .6 else hue(.84))
    for x, y in pack(27, 3.4): dot(p, 352 + x, 200 + y, 2.9, (214, 214, 220) if (x + 6) ** 2 + (y + 5) ** 2 > 90 else (134, 136, 146))
    p.T(352, 242, "Луна", 14, Y); p.R((292, 200), (318, 200), A, 2.8, 9)


SEA = ((-.34, -.40, .30), (.12, -.44, .20), (.42, -.18, .22), (-.50, .06, .26), (.30, .16, .17), (-.18, .30, .20))
def pic3(p):                                                                     # Луна из 10 000 камней
    for _ in range(330):
        x, y = rg.uniform(10, 176), rg.uniform(52, 256); dot(p, x, y, rg.uniform(1.7, 3.0), hue(rg.uniform(0, 1), .95, .62))
    for a in np.arange(0, 2 * pi, pi / 3) + .5: c = np.array([92, 154]); v = np.array([math.cos(a), math.sin(a)]); p.R(c + v * 74, c + v * 42, W, 2.6, 9)
    p.R((184, 154), (212, 154), A, 3.2, 11)
    for x, y in pack(84, 3.5): u, v = x / 84, y / 84; m = min(math.hypot(u - a, v - b) / r for a, b, r in SEA); dot(p, 304 + x, 154 + y, 3.0, (112, 114, 126) if m < 1 else (240, 238, 228) if math.hypot(u - .02, v - .72) < .09 else (204, 203, 200))


def spiral(p, cx, cy, R, cols, turn=1.0, n=620, a0=0.0, rot=1, sq=1.0):
    for i in range(n):
        q = rg.random() ** .62; arm = rg.integers(2); a = a0 + arm * pi + rot * q * turn * 2 * pi + rg.normal(0, .30 * (1 - q * .45)); r = R * (q * .96 + .02); dot(p, cx + r * math.cos(a), cy + r * math.sin(a) * sq, rg.uniform(1.5, 2.6), hue(cols[0] + (cols[1] - cols[0]) * q, 1, .25 + .6 * q))


def pic4(p):                                                                     # Две галактики
    spiral(p, 112, 118, 86, (.13, -.04), .85, 640, .4); spiral(p, 290, 190, 74, (.48, .78), .85, 520, 2.2, 1); p.R((206, 66), (236, 92), W, 2.8, 10); p.R((196, 244), (166, 220), W, 2.8, 10); p.T(352, 86, "2 → ?", 24, Y)


def pic5(p):                                                                     # Чёрная дыра
    spiral(p, 200, 156, 130, (.06, .72), 1.25, 1150, .8, 1, .70); p.C(200, 156, 27, A, 5, (0, 0, 0)); p.C(200, 156, 34, (255, 206, 96), 1.6)
    for a, r in ((.4, 74), (2.5, 80), (4.4, 70)): q = [(200 + (r - 11 * k) * math.cos(a + k * .42), 156 + (r - 11 * k) * math.sin(a + k * .42) * .8) for k in range(4)]; p.bend(q, W, 2.8, 9)
    p.T(390, 60, "10 000 звёзд", 14, W, "rm"); p.T(390, 80, "сколько съест?", 14, Y, "rm")


def oval(p, cx, cy, a, k, rot, c, w=1.5): t = np.linspace(0, 2 * pi, 70); x, y = a * np.cos(t), a * k * np.sin(t); p.L(np.stack([cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)], 1), c, w); [dot(p, cx + a * math.cos(u) * math.cos(rot) - a * k * math.sin(u) * math.sin(rot), cy + a * math.cos(u) * math.sin(rot) + a * k * math.sin(u) * math.cos(rot), 1.9, c) for u in rg.uniform(0, 2 * pi, max(3, int(a / 7)))]


def pic6(p):                                                                     # Галактика из овалов
    for i in range(17): a = 11 + i * 4.5; oval(p, 94, 154, a, .66, 0, hue(i / 20)); oval(p, 300, 154, a * 1.14, .66, i * .205, hue(i / 20))
    p.R((184, 154), (208, 154), A, 3.2, 11)


NAMES = {1: ("Луна рвётся в кольцо", "та же сцена, но Луна из 5 000 цветных шаров"), 2: ("Как родилась Луна", "планета бьёт в Землю, из осколков лепится Луна"), 3: ("Луна из 10 000 камней", "камни слипаются сами, и проступает лицо Луны"), 4: ("Две галактики", "та же сцена, но 15 000 крупных звёзд-шариков"), 5: ("Чёрная дыра и 10 000 звёзд", "ест тех, кто подлетел близко, и растёт"), 6: ("Галактика из овалов", "каждый овал чуть повернули, и вышла спираль")}

if __name__ == "__main__":
    D.NAMES.clear(); D.NAMES.update(NAMES); [setattr(D, f"pic{k}", globals()[f"pic{k}"]) for k in NAMES]; D.sheet(list(NAMES), "plan_4.jpg", "Выбери две: Луна 1, 2 или 3 · галактики 4, 5 или 6")
