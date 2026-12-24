"""Эскизы обложек следующего длинного ролика. Порядок работы — приказ пользователя 24.12.2026: сначала обложка, потом первая сцена ровно по ней.
A — капкан из световых мечей, B — колесо мечей, C — круглая пасть (круг и есть чудовище), D — ножницы. Слева 1 шарик, справа ровно столько, сколько написано.
Запуск: python3 covers_next.py [ABCD]  →  out/next/cover_A.jpg … (1920×1080); кучи шаров считаются один раз и лежат рядом (heap_A.npz …)."""
import colorsys, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from s3_base import hue_rgb
from s3_kit import ball1, glow1, hoop1, seg1
from thumbs_trap import C0, H, HW, RC, W, beads, fat, heap

OUT = Path(__file__).parent / "out" / "next"; K = 3; cx, cy = C0
RED, HOT, CORE = (255, 22, 34), (255, 96, 84), (255, 244, 238)
COUNT = dict(A=16384, B=16384, C=8192, D=16384)
O, OPEN = (cx, 966.0), 61.0                                                    # A: ось капкана и раскрытие от вертикали
MC, MR = (477.0, 624.0), 440.0                                                 # C: центр и радиус пасти (сверху место под глаза и надпись)
PV, SP, SL = (477.0, 882.0), 57.0, 552.0                                       # D: винт ножниц, раскрытие, длина лезвия


def base(P=None, r=0, hue=None, ring=True):
    im = Image.new("RGBA", (HW * K, H * K), (0, 0, 0, 255)); x, y, q = cx * K, cy * K, RC * K
    if ring: ImageDraw.Draw(im).ellipse((x - q, y - q, x + q, y + q), outline=(255, 255, 255), width=int(4.6 * K))
    if P is not None and hue is None: beads(im, P, r, K)
    elif P is not None:                                                        # радуга по углу, а не по высоте
        d = ImageDraw.Draw(im); rg = np.random.default_rng(4)
        for (x, y), h in zip(P * K, hue):
            q = r * K; c = lambda s, v: tuple(int(255 * u) for u in colorsys.hsv_to_rgb((h + rg.uniform(-.012, .012)) % 1, s, v)); d.ellipse((x - q, y - q, x + q, y + q), fill=c(.95, .50)); q *= .90; d.ellipse((x - q, y - q, x + q, y + q), fill=c(.84, .96)); d.ellipse((x - q * .66, y - q * .72, x + q * .22, y + q * .10), fill=c(.52, 1.0))
    return im


fin = lambda im: np.asarray(im.resize((HW, H), Image.LANCZOS).convert("RGB"), np.float32).copy()
img = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
layer = lambda: Image.new("RGBA", (HW * K, H * K), (0, 0, 0, 0))
mix = lambda a, b, t: tuple(int(p + (q - p) * t) for p, q in zip(a, b))


def beam(a, x1, y1, x2, y2, w=20, g=1.0):
    glow1(a, x1, y1, x2, y2, w * 5.2, RED, .62 * g); glow1(a, x1, y1, x2, y2, w * 2.1, RED, .95 * g); seg1(a, x1, y1, x2, y2, w * 1.5, RED); seg1(a, x1, y1, x2, y2, w * 1.12, HOT); seg1(a, x1, y1, x2, y2, w * .66, CORE)


def hilt(a, x1, y1, x2, y2, w=34):
    seg1(a, x1, y1, x2, y2, w + 10, (16, 18, 26)); seg1(a, x1, y1, x2, y2, w, (150, 158, 174)); ux, uy = x2 - x1, y2 - y1; L = math.hypot(ux, uy); ux /= L; uy /= L; nx, ny = -uy, ux
    seg1(a, x1 + nx * w * .2, y1 + ny * w * .2, x2 + nx * w * .2, y2 + ny * w * .2, w * .22, (236, 240, 248))
    for t in (.30, .46, .62): seg1(a, x1 + ux * L * t - nx * w * .42, y1 + uy * L * t - ny * w * .42, x1 + ux * L * t + nx * w * .42, y1 + uy * L * t + ny * w * .42, 7, (26, 28, 38))
    seg1(a, x2 - ux * 8 - nx * w * .55, y2 - uy * 8 - ny * w * .55, x2 - ux * 8 + nx * w * .55, y2 - uy * 8 + ny * w * .55, 13, (214, 168, 60))


def hub(a, x, y, k=1.0):
    hoop1(a, x, y, 0, 66 * k, (14, 16, 24)); hoop1(a, x, y, 0, 58 * k, (128, 136, 152)); hoop1(a, x, y, 0, 44 * k, (34, 37, 48)); glow1(a, x, y, x, y, 80 * k, RED, .9); hoop1(a, x, y, 0, 30 * k, RED); hoop1(a, x, y, 0, 20 * k, HOT); hoop1(a, x, y, 0, 12 * k, CORE)


def A(P=None, r=0):
    """Капкан: две челюсти — световые мечи, на них зубы из света."""
    a = fin(base(P, r)); t = math.radians(OPEN)
    for s in (-1, 1):
        X = lambda u, v: (O[0] + s * (u * math.sin(t) - v * math.cos(t)), O[1] - u * math.cos(t) - v * math.sin(t))
        for u in np.arange(170, 462, 58.0):
            h = 116 - u * .085; z = X(u + 9, h); glow1(a, *X(u, 0), *z, 44, RED, .5); [seg1(a, *X(u + j, 5), *z, 8.0, RED) for j in np.linspace(-21, 21, 11)]; [seg1(a, *X(u + j, 5), *X(u + 8, h - 10), 5.0, HOT) for j in np.linspace(-14, 14, 9)]; seg1(a, *X(u, 4), *X(u + 6, h * .74), 9.0, CORE)
        beam(a, *X(112, 0), *X(486, 0), 26); hilt(a, *X(8, 0), *X(112, 0), 44)
    hub(a, *O, 1.08)
    if P is None: ball1(a, cx, 470, 50, hue_rgb([.075])[0]); glow1(a, cx, 520, cx, 520, 60, RED, .18)
    return img(a)


def B(P=None, r=0):
    """Колесо: слева один меч, справа восемь; радуга по кругу."""
    n = 1 if P is None else 8
    if P is not None: d = P - np.array(C0); a = fin(base(P, r, ((np.arctan2(d[:, 1], d[:, 0]) + math.pi / 2) / (2 * math.pi)) % 1))
    else: a = fin(base())
    for i in range(n):
        t = math.radians(-90 + 360 * i / n) if n > 1 else math.radians(-22); X = lambda u: (cx + u * math.cos(t), cy + u * math.sin(t)); beam(a, *X(60), *X(RC - 10), 24 if n == 1 else 16, 1 if n == 1 else .8)
    hub(a, cx, cy, .92)
    if P is None: ball1(a, cx - 165, cy + 205, 50, hue_rgb([.075])[0])
    return img(a)


def maw():
    """Пасть по кругу: кожа, десна с буграми, два ряда зубов разной длины. Только рисунок, без глаз — по нему же считается место для шаров."""
    im = layer(); d = ImageDraw.Draw(im); c = np.array(MC); rg = np.random.default_rng(3); q = lambda R: tuple(v * K for v in (c[0] - R, c[1] - R, c[0] + R, c[1] + R)); INK, SK, DK, GUM, GD = (36, 8, 52), (150, 58, 236), (96, 28, 168), (246, 74, 122), (186, 30, 82)
    f = lambda t, R, s=0.0: (c + np.array([math.cos(t), math.sin(t)]) * R + np.array([-math.sin(t), math.cos(t)]) * s)
    dot = lambda p, R, col: d.ellipse(tuple(v * K for v in (p[0] - R, p[1] - R, p[0] + R, p[1] + R)), fill=col)
    for R1, R0, col in ((MR + 4, MR - 72, INK), (MR, MR - 40, SK), (MR - 26, MR - 40, DK), (MR - 44, MR - 66, GD)): d.ellipse(q(R1), outline=col, width=int((R1 - R0) * K))
    d.arc(q(MR - 7), 200, 340, fill=(206, 150, 255), width=int(7 * K))
    for t in rg.uniform(0, 2 * math.pi, 30): dot(f(t, MR - 16 + rg.uniform(-7, 5)), rg.uniform(4, 9), DK)
    n = 20
    for small in (1, 0):                                                       # сначала задний ряд, потом большие клыки
        for i in range(n):
            t = 2 * math.pi * (i + .5 * small) / n + math.pi / 2; L = (62 if small else 116) + rg.uniform(-9, 9); w = 22 if small else 36; R = MR - 58; lean = rg.uniform(-7, 7); hi, lo = ((214, 220, 236), (166, 176, 200)) if small else ((255, 254, 248), (204, 212, 232))
            g = lambda pts, col: d.polygon([tuple(p * K) for p in pts], fill=col); side = [f(t, R - L * u, s * w * (1 - u) ** .80 + lean * u) for s, us in ((-1, np.linspace(0, 1, 9)), (1, np.linspace(1, 0, 9))) for u in us]; big = [f(t, R + 5 - (L + 13) * u, s * (w + 6) * (1 - u) ** .80 + lean * u) for s, us in ((-1, np.linspace(0, 1, 9)), (1, np.linspace(1, 0, 9))) for u in us]
            g(big, INK); g(side, hi); g([f(t, R, w * .30)] + [f(t, R - L * u, w * .30 * (1 - u) + lean * u) for u in np.linspace(.2, 1, 5)] + [f(t, R - L * u, w * (1 - u) ** .80 + lean * u) for u in np.linspace(1, 0, 9)], lo)
    for i in range(n * 2):                                                     # бугорки десны у корня каждого зуба
        t = math.pi * i / n + math.pi / 2; k = 34 if i % 2 == 0 else 24; dot(f(t, MR - 50), k * .84, GD)
    for i in range(n * 2):
        t = math.pi * i / n + math.pi / 2; k = 34 if i % 2 == 0 else 24; dot(f(t, MR - 47), k * .74, GUM); dot(f(t, MR - 42, -k * .20), k * .22, (255, 158, 186))
    d.ellipse(q(MR), outline=SK, width=int(34 * K)); d.arc(q(MR - 7), 200, 340, fill=(206, 150, 255), width=int(7 * K)); d.ellipse(q(MR - 32), outline=INK, width=int(4 * K))
    for t in rg.uniform(0, 2 * math.pi, 34): dot(f(t, MR - 17 + rg.uniform(-7, 6)), rg.uniform(3.5, 8), DK)
    return im


def eyes(im, full):
    """Глаза сидят на ободке: слева голодный прищур на шарик, справа выпучены — объелся."""
    d = ImageDraw.Draw(im); dot = lambda x, y, R, col: d.ellipse(tuple(v * K for v in (x - R, y - R, x + R, y + R)), fill=col); INK, SK, HI = (36, 8, 52), (150, 58, 236), (206, 150, 255)
    for s in (-1, 1):
        a = math.radians(27); x, y = MC[0] + s * math.sin(a) * (MR - 14), MC[1] - math.cos(a) * (MR - 14); R = 66 if full else 60
        dot(x, y, R + 18, INK); dot(x, y, R + 13, SK); dot(x, y, R + 3, INK); dot(x, y, R, (255, 222, 58)); dot(x, y + 3, R - 9, (255, 236, 120))
        u = np.array([MC[0] - x, MC[1] - y]); u /= np.hypot(*u); g = R * (.30 if full else .36); p = 15 if full else 27; dot(x + u[0] * g, y + u[1] * g, p, (16, 6, 24)); dot(x + u[0] * g - p * .34, y + u[1] * g - p * .40, p * .30, (255, 255, 255))
        if not full:                                                           # веко с наклоном к переносице
            m = Image.new("L", im.size, 0); e = ImageDraw.Draw(m); q = R + 4; e.ellipse(tuple(v * K for v in (x - q, y - q, x + q, y + q)), fill=255); cut = Image.new("L", im.size, 0); X0, X1 = x - s * q, x + s * q; y0, y1 = y + 4, y - q * .74; ImageDraw.Draw(cut).polygon([(X0 * K, y0 * K), (X1 * K, y1 * K), (X1 * K, (y - 2 * q) * K), (X0 * K, (y - 2 * q) * K)], fill=255)
            m = Image.fromarray(np.minimum(np.asarray(m), np.asarray(cut))); im.paste(Image.new("RGBA", im.size, SK + (255,)), (0, 0), m); w = .985; d.line([((x - s * q * w) * K, (y0 - 1) * K), ((x + s * q * .80) * K, (y1 + 9) * K)], fill=INK, width=int(9 * K))


def C(P=None, r=0):
    """Круглая пасть: сам круг и есть чудовище; зубы сжимаются со всех сторон."""
    im = base(ring=False); yy, xx = np.mgrid[0:H, 0:HW]; q = np.hypot(xx - MC[0], yy - MC[1]); g = np.clip((q - 150) / (MR - 190), 0, 1) ** 1.5; th = np.zeros((H, HW, 4), np.uint8); th[..., :3] = (g[..., None] * np.array([120, 10, 44])).astype(np.uint8); th[..., 3] = 255 * (q < MR - 30); im.alpha_composite(Image.fromarray(th).resize(im.size, Image.BILINEAR))
    if P is not None: beads(im, P, r, K)
    im.alpha_composite(maw()); eyes(im, P is not None); a = fin(im)
    if P is None: ball1(a, *MC, 50, hue_rgb([.075])[0])
    return img(a)


def shears():
    """Ножницы: полотна V, под ними красные кольца; рисунок без шаров — по нему же считается место."""
    im = layer(); d = ImageDraw.Draw(im); t = math.radians(SP); INK = (18, 20, 28)
    for s in (-1, 1):
        X = lambda u, v: ((PV[0] + s * (u * math.sin(t) - v * math.cos(t))) * K, (PV[1] - u * math.cos(t) - v * math.sin(t)) * K); g = lambda pts, col: d.polygon(pts, fill=col); L = SL
        back = lambda u: np.interp(u / L, [-.02, .10, .40, .75, .93, 1.0], [54, 70, 72, 52, 26, 3]); us = np.linspace(-.02 * L, L, 40); strip = lambda a, b: [X(u, -a * back(u)) for u in us] + [X(u, -b * back(u)) for u in us[::-1]]
        a, b = X(-20, -26), X(-126, -26); d.line([a, b], fill=INK, width=int(58 * K)); d.line([a, b], fill=(214, 28, 44), width=int(46 * K)); e = X(-172, -30); dot = lambda R, col: d.ellipse((e[0] - R * K, e[1] - R * K, e[0] + R * K, e[1] + R * K), fill=col); dot(68, INK); dot(62, (232, 36, 52)); d.arc((e[0] - 54 * K, e[1] - 54 * K, e[0] + 54 * K, e[1] + 54 * K), 190, 290, fill=(255, 138, 140), width=int(9 * K)); dot(42, INK); d.ellipse((e[0] - 36 * K, e[1] - 36 * K, e[0] + 36 * K, e[1] + 36 * K), fill=(0, 0, 0))
        g([X(u, 6) for u in us] + [X(u, -back(u) - 7) for u in us[::-1]], INK)
        for i in range(14): k0, k1 = i / 14, (i + 1.15) / 14; g(strip(k0, min(k1, 1)), mix((206, 214, 230), (112, 122, 144), (i / 13) ** .8))
        g([X(u, 0) for u in us] + [X(u, -.26 * back(u)) for u in us[::-1]], (246, 250, 255)); d.line([X(u, -.27 * back(u)) for u in us], fill=(150, 160, 182), width=int(2.4 * K)); d.line([X(u, -.60 * back(u)) for u in us[4:-6]], fill=(232, 238, 248), width=int(5 * K))
    dot = lambda R, col: d.ellipse(((PV[0] - R) * K, (PV[1] + 26 - R) * K, (PV[0] + R) * K, (PV[1] + 26 + R) * K), fill=col); dot(34, INK); dot(28, (176, 186, 204)); dot(20, (222, 228, 240)); d.line([((PV[0] - 14) * K, (PV[1] + 38) * K), ((PV[0] + 14) * K, (PV[1] + 14) * K)], fill=(60, 66, 82), width=int(7 * K))
    return im


def D(P=None, r=0):
    """Ножницы: каждый щелчок режет все шарики пополам."""
    im = base(P, r); im.alpha_composite(shears()); a = fin(im)
    if P is None: ball1(a, cx, 500, 50, hue_rgb([.075])[0])
    return img(a)


def room(art, c, R, seed):
    """Место для шаров: всё внутри круга, что не закрыто рисунком и связано с точкой seed; значение — расстояние до преграды."""
    m = np.asarray(art.resize((HW, H), Image.LANCZOS).getchannel("A")) < 128; yy, xx = np.mgrid[0:H, 0:HW]; m &= np.hypot(xx - c[0], yy - c[1]) < R; lab = nd.label(m)[0]; e = nd.distance_transform_edt(lab == lab[int(seed[1]), int(seed[0])]).astype(np.float32)
    return lambda p: nd.map_coordinates(e, [p[:, 1], p[:, 0]], order=1, mode="constant") - .6


def floor(k):
    if k == "A":
        def f(q): t = math.radians(OPEN); x = np.abs(q[:, 0] - O[0]); y = O[1] - q[:, 1]; v = -x * math.cos(t) + y * math.sin(t); return np.minimum(v - 30, np.hypot(x, y) - 80)
        return f
    if k == "B":
        def f(q): d = q - np.array(C0); r = np.hypot(*d.T); a = (np.arctan2(d[:, 1], d[:, 0]) + math.pi / 2) % (math.pi / 4); a = np.minimum(a, math.pi / 4 - a); return np.minimum(r * np.sin(a) - 9, r - 61)
        return f
    return room(maw(), MC, MR - 30, MC) if k == "C" else room(shears(), C0, RC, (cx, 400))


def pile(k):
    p = OUT / f"heap_{k}.npz"
    if not p.exists(): P, r = heap(COUNT[k], floor(k), it=7); np.savez(p, P=P, r=r)
    z = np.load(p); assert len(z["P"]) == COUNT[k]; return z["P"], float(z["r"])


def cover(l, r, n):
    im = Image.new("RGB", (W, H), (255, 255, 255)); im.paste(l, (0, 0)); im.paste(r, (W - HW, 0)); fat(im, cx, 32, "1 BALL", 150, (255, 255, 255)); fat(im, W - cx, 34, f"{n:,} BALLS", 128 if n < 10000 else 118, (255, 219, 74)); return im


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for k in (sys.argv[1] if len(sys.argv) > 1 else "ABCD"): f = globals()[k]; cover(f(), f(*pile(k)), COUNT[k]).save(OUT / f"cover_{k}.jpg", quality=93); print(k, COUNT[k], flush=True)
