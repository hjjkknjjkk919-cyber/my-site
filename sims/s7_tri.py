"""s2d07 «Удильщик»: обложка из трёх экранов 1 → 3,350 → 6,700 вместе с другими механиками (приказ 29.12.2026: «я бы обложку сделал из трех экранов… обыграл бы это вместе с другими механиками»).
Рыба — angler.py, шары — та же укладка, что на обложке v6, остальное — кадры готовых сцен ролика. Числа есть в сцене 1: счётчик идёт 1 → 6,700.
python3 s7_tri.py final → out/s2d07/cover_angler_v7.jpg (чистовик: одна рыба, три возраста; шаров нарисовано ровно 1, 3,350 и 6,700)
python3 s7_tri.py bite → out/s2d07/cover_angler_v8.jpg (то же, но на третьем экране рыба сжимает весь шар в челюстях)
python3 s7_tri.py sheet → out/s2d07/cover_tri_sheet.jpg (черновики с номерами и как они видны в телефоне)"""
import functools, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import angler as A
import clean_meta
from s3_base import HERE, hue_rgb, splat
from s7_cover import ANCHOR, WHITE, YEL, rainbow, ringed
from s7_trail import comet
from thumbs_trap import C0, FAT, HW, RC, heap

D = HERE / "out" / "s2d07"; W, H, GAP = 1920, 1080, 12; RU = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


@functools.cache
def shot(f, t):
    """Кадр готовой сцены."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(D / f"{f}_master.mp4"), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; return np.frombuffer(r, np.uint8).reshape(H, W, 3)


@functools.cache
def pile():
    f = D / "tri_pile.npz"
    if not f.exists(): q, r = heap(6700, lambda p: np.full(len(p), 9.0)); np.savez_compressed(f, q=q, r=r)
    z = np.load(f); return z["q"], float(z["r"])


@functools.cache
def ring(n):
    """Круг ниши радиуса RC: n шаров той же величины; неполный круг засыпан снизу, поверхность волной."""
    f = ringed(HW, H, C0, RC, 6.0); q, r = pile(); c = rainbow(q)
    if n < len(q): i = np.argsort(-(q[:, 1] + 26 * np.sin(q[:, 0] / 74)), kind="stable")[:n]; q, c = q[i], c[i]
    if n: splat(f, q[:, 0], q[:, 1], np.full(len(q), r), c)
    y, x = np.mgrid[0:H, 0:HW]; a = np.clip(RC + 3.5 - np.hypot(x + .5 - C0[0], y + .5 - C0[1]), 0, 1) * 255; return cut(np.dstack([f.clip(0, 255), a]), C0, RC + 4)


def cut(q, c, r): x, y, r = int(round(c[0])), int(round(c[1])), int(round(r)); return Image.fromarray(q[max(0, y - r):y + r, max(0, x - r):x + r].astype(np.uint8), "RGBA")


@functools.cache
def round_shot(f, t, c, r):
    """Круг из кадра сцены с прозрачными углами."""
    y, x = np.mgrid[0:H, 0:W]; return cut(np.dstack([shot(f, t), np.clip(r + .5 - np.hypot(x + .5 - c[0], y + .5 - c[1]), 0, 1) * 255]), c, r)


@functools.cache
def fish(R, jaw=9.0, nod=1.5, sway=3.0, lure=True):
    """Рыба с прозрачным фоном; центр круга — точка (2.32 R, .98 R)."""
    u = 1012; L = A.layers(u); a, b = A.pose(L, u, jaw, nod, sway); b = b if lure else b[:1] + b[2:]; w, h = int(3.12 * R), int(2.14 * R); c = (2.32 * R, .98 * R); q = []
    for v in (0.0, 255.0): f = np.full((h, w, 3), v, np.float32); [A.stamp(f, k, u, c, R) for k in a + b]; q.append(f)
    al = np.clip(1 - (q[1] - q[0]).mean(2) / 255, 0, 1); return Image.fromarray(np.dstack([(q[0] / np.maximum(al, 1e-3)[..., None]).clip(0, 255), al * 255]).astype(np.uint8), "RGBA")


def put(im, q, c, r=None, at=(.5, .5), flip=False):
    """Картинка q так, чтобы её точка at легла в c; r — половина новой ширины."""
    if flip: q = q.transpose(Image.FLIP_LEFT_RIGHT); at = (1 - at[0], at[1])
    if r: k = 2 * r / q.width; q = q.resize((int(round(q.width * k)), int(round(q.height * k))), Image.LANCZOS)
    im.alpha_composite(Image.new("RGBA", im.size), (0, 0)); lay = Image.new("RGBA", im.size); lay.paste(q, (int(round(c[0] - at[0] * q.width)), int(round(c[1] - at[1] * q.height)))); im.alpha_composite(lay)


FA = (2.32 / 3.12, .98 / 2.14)                                                    # где у рисунка рыбы центр круга
def swim(im, c, R, s=1.0, flip=False, **k):
    """Рыба на круге (c, R), размером s от круга, стоит у нижнего края круга."""
    a = ANCHOR * (1 if not flip else np.array([-1, 1])); put(im, fish(int(round(R * s)), **k), np.array(c, float) + a * R * (1 - s), at=FA, flip=flip)


def num(im, x, y, s, size, col, gap=5, edge=.13):
    """Надпись ниши: толстые буквы с чёрным кантом."""
    f = ImageFont.truetype(str(FAT), size); d = ImageDraw.Draw(im); w = [f.getlength(c) + gap for c in s]; x0 = x - (sum(w) - gap) / 2; yb = y + size * .74
    for wd, c0 in ((int(size * edge), (0, 0, 0, 255)), (1, (*col, 255))):
        q = x0
        for c, g in zip(s, w): d.text((q, yb), c, font=f, fill=c0, anchor="ls", stroke_width=wd, stroke_fill=c0); q += g


def one(im, c, r, path=None, hue=.055):
    """Один шар со следом."""
    a = np.asarray(im.convert("RGB")).astype(np.float32).copy()
    if path is not None: comet(a, np.asarray(path, float), r, hue, style=3)
    splat(a, np.array([c[0]], float), np.array([c[1]], float), np.array([float(r)]), hue_rgb(np.array([hue])).astype(np.float32)); im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA"))


def arc(p, q, up, n=70): t = np.linspace(0, 1, n)[:, None]; m = (np.array(p, float) + q) / 2 + (0, -up); return (1 - t) ** 2 * np.array(p, float) + 2 * t * (1 - t) * m + t * t * np.array(q, float)
def panels(P, bars=(255, 255, 255)):
    """Экраны рядом: P — [(картинка 1920×1080, x0, x1)], между ними белая черта."""
    im = Image.new("RGBA", (W, H), (*bars, 255)); [im.paste(p.crop((a, 0, b, H)), (a, 0)) for p, a, b in P]; return im
def blank(): return Image.new("RGBA", (W, H), (0, 0, 0, 255))


CUT = ((0, 500), (512, 1090), (1102, 1920)); MID = [sum(c) / 2 for c in CUT]; POLY = ("s31", 9.38, (1316, 540), 497)


def d1():
    """Одна рыба, три возраста."""
    A_, B_, C_ = blank(), blank(), blank(); c, R = (MID[0], 640), 236; put(A_, ring(0), c, R); one(A_, (c[0] + 40, c[1] - 92), 34, arc((c[0] + 215, c[1] - 20), (c[0] + 40, c[1] - 92), 70)); swim(A_, c, R, .50, jaw=-8.0, nod=0.0, sway=0.0)
    c, R = (MID[1] + 6, 640), 276; put(B_, ring(3350), c, R); swim(B_, c, R, .74, jaw=2.0); c, R = (1500, 650), 412; put(C_, ring(6700), c, R); swim(C_, c, R)
    im = panels(list(zip((A_, B_, C_), *zip(*CUT)))); num(im, MID[0], 60, "1", 190, WHITE); num(im, MID[1], 70, "3,350", 160, WHITE); num(im, MID[2], 40, "6,700", 220, YEL); return im


def d2():
    """Три разные механики, один растущий счёт."""
    A_, B_, C_ = blank(), blank(), blank(); q = Image.fromarray(shot("s05", .7)[0:860, 1035:1535]).convert("RGBA"); A_.paste(q, (0, 220)); put(B_, round_shot(*POLY), (MID[1], 650), 276); c, R = (1500, 650), 412; put(C_, ring(6700), c, R); swim(C_, c, R)
    im = panels(list(zip((A_, B_, C_), *zip(*CUT)))); num(im, MID[0], 40, "1", 190, WHITE); num(im, MID[1], 70, "3,350", 160, WHITE); num(im, MID[2], 40, "6,700", 220, YEL); return im


def rod(im, P, w0, w1):
    """Длинная удочка через экраны: чёрный кант, коричневое тело, поперечные чёрточки."""
    d = ImageDraw.Draw(im); n = len(P); w = np.linspace(w0, w1, n)
    for k, col in ((9, (0, 0, 0, 255)), (0, (92, 62, 42, 255)), (-w0 * .30, (134, 98, 68, 255))): [d.ellipse([x - (v + k) / 2, y - (v + k) / 2, x + (v + k) / 2, y + (v + k) / 2], fill=col) for (x, y), v in zip(P, w) if v + k > 1]


def bulb(R):
    """Фонарик рыбы отдельно: вырезан из рисунка."""
    q = fish(R, jaw=0.0, nod=0.0, sway=0.0); x, y = (2.32 + A.LAMP[0]) * R, (.98 + A.LAMP[1]) * R; r = .20 * R; return q.crop((int(x - r), int(y - r * .8), int(x + r), int(y + r * 1.2)))


def d3():
    """Удочка тянется через все экраны и светит на первый шар."""
    A_, B_, C_ = blank(), blank(), blank(); put(A_, ring(0), (MID[0], 660), 236); one(A_, (318, 770), 40, arc((92, 806), (318, 770), 60)); put(B_, round_shot(*POLY), (MID[1], 660), 270); c, R = (1545, 650), 412; put(C_, ring(6700), c, R)
    im = panels(list(zip((A_, B_, C_), *zip(*CUT)))); swim(im, c, R, 1.0, flip=True, lure=False); p, q, e = np.array([c[0] - .06 * R, c[1] - .40 * R]), np.array([760.0, 150.0]), np.array([MID[0] - 40, 486.0]); t = np.linspace(0, 1, 900)[:, None]; k = np.array([330.0, 210.0]); rod(im, (1 - t) ** 3 * p + 3 * t * (1 - t) ** 2 * (q + (420, 60)) + 3 * t * t * (1 - t) * k + t ** 3 * e, 40, 14); put(im, bulb(900), (e[0], e[1] + 74), 130)
    num(im, MID[0], 40, "1", 170, WHITE); num(im, MID[1], 60, "3,350", 150, WHITE); num(im, MID[2] + 20, 36, "6,700", 200, YEL); return im


def d4():
    """Модульная картина: одна огромная рыба на трёх экранах, за ней экраны заполняются."""
    cut3 = ((0, 632), (644, 1276), (1288, 1920)); A_, B_, C_ = blank(), blank(), blank(); q, r = pile(); k = 1.62; P = (q - C0) * k; c = rainbow(q)
    for im, o, lev in ((B_, (960, 700), 420), (C_, (1600, 640), -999)): f = np.zeros((H, W, 3), np.float32); p = P * (1, 1.0) + o; m = p[:, 1] > lev + 30 * np.sin(p[:, 0] / 90); splat(f, p[m, 0], p[m, 1], np.full(m.sum(), r * k), c[m]); im.paste(Image.fromarray(f.clip(0, 255).astype(np.uint8)).convert("RGBA"))
    one(A_, (300, 330), 62, arc((40, 560), (300, 330), 120)); im = panels(list(zip((A_, B_, C_), *zip(*cut3)))); a = np.asarray(im).copy(); swim(im, (1130, 700), 600); b = np.asarray(im).copy(); b[:, 632:644] = b[:, 1276:1288] = 255; im = Image.fromarray(b, "RGBA")
    num(im, 316, 40, "1", 200, WHITE); num(im, 960, 50, "3,350", 180, WHITE); num(im, 1604, 50, "6,700", 180, YEL); return im


def d5():
    """Без черты: три круга растут, шар летит из круга в круг."""
    im = blank(); put(im, round_shot("s31", .4, (1316, 540), 497), (190, 800), 165); put(im, round_shot(*POLY), (620, 720), 262); c, R = (1420, 640), 430; put(im, ring(6700), c, R); swim(im, c, R)
    num(im, 190, 470, "1", 150, WHITE); num(im, 600, 270, "3,350", 170, WHITE); num(im, 1440, 30, "6,700", 220, YEL); return im


def d6():
    """Шар пролетает сквозь все экраны прямо в пасть."""
    A_, B_, C_ = blank(), blank(), blank(); q = Image.fromarray(shot("s15", 3.0)[150:1080, 1000:1500]).convert("RGBA"); A_.paste(q, (0, 220)); put(B_, round_shot(*POLY), (MID[1], 660), 270); c, R = (1545, 650), 412; put(C_, ring(6700), c, R)
    im = panels(list(zip((A_, B_, C_), *zip(*CUT)))); swim(im, c, R, 1.0, flip=True, jaw=-8.0, nod=0.0, sway=0.0); e = (1290, 640); one(im, e, 58, arc((60, 900), e, 760, 150)); num(im, MID[0], 40, "1", 170, WHITE); num(im, MID[1], 60, "3,350", 150, WHITE); num(im, MID[2] + 20, 36, "6,700", 200, YEL); return im


def stage(im, c, R, n, s, lw=6.0, ball=None, **k):
    """Экран чистовика: круг со своей чертой, ровно n шаров, рыба размером s от круга."""
    f = np.asarray(im.convert("RGB")).astype(np.float32).copy(); yy, xx = np.mgrid[0:H, 0:W]; f = np.maximum(f, (np.clip(lw / 2 + .5 - np.abs(np.hypot(xx + .5 - c[0], yy + .5 - c[1]) - R), 0, 1) * 255)[..., None]); q, r = pile(); col = rainbow(q); g = (R - lw / 2 - 1) / RC
    if n < len(q): i = np.argsort(-(q[:, 1] + 26 * np.sin(q[:, 0] / 74)), kind="stable")[:n]; q, col = q[i], col[i]
    if n: assert len(q) == n; splat(f, (q[:, 0] - C0[0]) * g + c[0], (q[:, 1] - C0[1]) * g + c[1], np.full(n, r * g), col)
    if ball: (x, y), v, tail = ball; comet(f, np.asarray(tail, float), v, .055, style=3); splat(f, np.array([x], float), np.array([y], float), np.array([float(v)]), hue_rgb(np.array([.055])).astype(np.float32))
    im.paste(Image.fromarray(f.clip(0, 255).astype(np.uint8)).convert("RGBA")); s and swim(im, c, R, s, **k)


def final(cuts=((0, 480), (492, 1090), (1102, 1920)), R=(282, 346, 408), cy=(668, 664, 660), size=(150, 180, 240), sc=(.47, .74, 1.0), dx=(-4, 4, -14), name="cover_angler_v7.jpg"):
    """Чистовик №1 «Одна рыба растёт» (выбор пользователя 29.12.2026): 1 BALL → 3,350 → 6,700."""
    P = [blank() for _ in cuts]; mid = [(a + b) / 2 for a, b in cuts]; c = [(m + d, y) for m, d, y in zip(mid, dx, cy)]; v = R[0] * .165; e = (c[0][0] + .10 * R[0], c[0][1] - .38 * R[0])
    stage(P[0], c[0], R[0], 0, sc[0], ball=(e, v, arc((c[0][0] + .76 * R[0], c[0][1] - .04 * R[0]), e, .32 * R[0])), jaw=-8.0, nod=0.0, sway=0.0); stage(P[1], c[1], R[1], 3350, sc[1], jaw=2.0); stage(P[2], c[2], R[2], 6700, sc[2])
    im = panels([(p, a, b) for p, (a, b) in zip(P, cuts)])
    for m, t, z, col in zip(mid, ("1 BALL", "3,350", "6,700"), size, (WHITE, WHITE, YEL)): num(im, m, 122 - z * .37, t, z, col, edge=.03)
    im = im.convert("RGB"); im.save(D / name, quality=93); clean_meta.check(D / name); print(D / name, im.size, (D / name).stat().st_size // 1024, "КБ"); return im


NAMES = {1: "Одна рыба растёт", 2: "Три механики, один счёт", 3: "Удочка через все экраны", 4: "Одна рыба на трёх экранах", 5: "Три круга растут", 6: "Шар летит через экраны в пасть"}


def sheet(ks=tuple(NAMES)):
    w, h, t = 588, 331, 34; ks = list(ks); I = [globals()[f"d{k}"]().convert("RGB") for k in ks]; r = -(-len(ks) // 2); mw = 188; mh = 106; im = Image.new("RGB", (1200, r * (h + t + 8) + mh + 46), (38, 38, 38)); d = ImageDraw.Draw(im); f = ImageFont.truetype(RU, 21)
    for i, (k, q) in enumerate(zip(ks, I)): x, y = 8 + (i % 2) * (w + 8), (i // 2) * (h + t + 8); d.text((x + 2, y + 6), f"№{k}  {NAMES[k]}", font=f, fill=(255, 219, 74)); im.paste(q.resize((w, h), Image.LANCZOS), (x, y + t)); q.save(D / f"cover_tri_{k}.jpg", quality=88)
    y = r * (h + t + 8); d.text((10, y + 6), "Так видно в телефоне:", font=f, fill=(230, 230, 230)); [(im.paste(q.resize((mw, mh), Image.LANCZOS), (8 + i * (mw + 11), y + 36)), d.text((12 + i * (mw + 11), y + 36 + mh - 26), f"№{k}", font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))) for i, (k, q) in enumerate(zip(ks, I))]
    im.save(D / "cover_tri_sheet.jpg", quality=76); print(D / "cover_tri_sheet.jpg", im.size)


if __name__ == "__main__": final() if sys.argv[1] == "final" else sheet([int(x) for x in sys.argv[2:]] or tuple(NAMES))
