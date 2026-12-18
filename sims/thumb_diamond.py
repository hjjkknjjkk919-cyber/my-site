"""Новая обложка: огромная светящаяся лазерная пила разрезает гигантский гранёный алмаз пополам,
фонтан искр из реза, осколки, толстый текст LASER vs DIAMOND и 100%. python3 thumb_diamond.py out.jpg"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import laser_saw as LS

W, H, K = 1280, 720, 2
FB = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
CX = 640


def hsv(h, s, v):
    h = (h % 1) * 6; i = int(h); f = h - i; p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    return [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i % 6]


def diamond(rng):
    """Бриллиант в профиль: корона (стол + грани) и павильон до острия; каждая грань своей яркости с дисперсией."""
    lay = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ty, gy, py, tip = 330, 440, 575, 712
    tab = [CX - 200 + 400 * i / 4 for i in range(5)]; gir = [CX - 390 + 780 * i / 8 for i in range(9)]
    mid = [CX - 250 + 500 * i / 8 for i in range(9)]
    def face(pts, base=0.7):
        h = rng.uniform(0, 1); s = rng.uniform(0.12, 0.45); v = rng.uniform(0.55, 1.0) * base + (1 - base) * 0.6
        r, g, b = hsv(h, s, v); col = (int(150 + 90 * r), int(195 + 60 * g), int(230 + 25 * b))
        if rng.random() < 0.18: col = tuple(int(c * 0.45) for c in col)                    # тёмные грани для контраста
        d.polygon([(x * K, y * K) for x, y in pts], fill=col + (255,), outline=(255, 255, 255, 255), width=2 * K)
    face([(tab[0], ty), (tab[4], ty), (tab[3], ty + 6), (tab[1], ty + 6)], 1.0)                 # стол
    for i in range(4):                                                                     # корона: зубцы между столом и рундистом
        face([(tab[i], ty), (gir[2 * i], gy), (gir[2 * i + 1], gy)]); face([(tab[i], ty), (tab[i + 1], ty), (gir[2 * i + 1], gy)])
        face([(tab[i + 1], ty), (gir[2 * i + 1], gy), (gir[2 * i + 2], gy)])
    d.rectangle(((CX - 390) * K, (gy - 3) * K, (CX + 390) * K, (gy + 7) * K), fill=(240, 248, 255, 255))   # рундист
    for i in range(8):                                                                     # павильон
        face([(gir[i], gy + 7), (gir[i + 1], gy + 7), (mid[i + 1] if i >= 4 else mid[i], py)], 0.8)
        face([(mid[i], py), (mid[i + 1], py), (CX, tip)], 0.6)
        face([(gir[i + 1], gy + 7), (mid[i], py), (mid[i + 1], py)], 0.7)
    for _ in range(14):                                                                    # искорки-звёздочки
        x, y = rng.uniform(CX - 330, CX + 330), rng.uniform(ty + 10, 640); s = rng.uniform(10, 26)
        d.line(((x - s) * K, y * K, (x + s) * K, y * K), fill=(255, 255, 255, 230), width=2 * K); d.line((x * K, (y - s) * K, x * K, (y + s) * K), fill=(255, 255, 255, 230), width=2 * K)
    return lay


def glow(im, fn, rad, times=1):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(g)); g = g.filter(ImageFilter.GaussianBlur(rad * K))
    for _ in range(times): im.alpha_composite(g)


def text(im, xy, parts, size):
    """Толстый текст из цветных кусков, по центру xy: чёрная обводка, тень, свечение."""
    f = ImageFont.truetype(FB, size * K); d = ImageDraw.Draw(im); sw = max(11, size // 7) * K
    wsum = sum(d.textlength(s, font=f) for s, _ in parts); x = xy[0] * K - wsum / 2; y = xy[1] * K
    pos = []
    for s, col in parts: pos.append((x, s, col)); x += d.textlength(s, font=f)
    glow(im, lambda g: [g.text((px, y), s, font=f, anchor="lm", fill=col + (160,), stroke_width=sw, stroke_fill=col + (160,)) for px, s, col in pos], 16)
    d = ImageDraw.Draw(im)
    for px, s, col in pos: d.text((px, y + 8 * K), s, font=f, anchor="lm", fill=(0, 0, 0, 220), stroke_width=sw, stroke_fill=(0, 0, 0, 220))
    for px, s, col in pos: d.text((px, y), s, font=f, anchor="lm", fill=col + (255,), stroke_width=sw, stroke_fill=(0, 0, 0, 255))


def make(out):
    rng = np.random.default_rng(21)
    yy, xx = np.mgrid[0:H * K, 0:W * K] / K; rr = np.hypot(xx - CX, yy - 360)
    bg = np.zeros((H * K, W * K, 4)); red = np.exp(-(rr / 520) ** 2)
    bg[..., 0] = 10 + 120 * red; bg[..., 1] = 6 + 14 * red; bg[..., 2] = 18 + 30 * red; bg[..., 3] = 255
    ang = np.arctan2(yy - 380, xx - CX); rays = (np.cos(ang * 14) > 0.85) * np.exp(-rr / 700) * 40     # лучи
    bg[..., 0] += rays; bg[..., 1] += rays * 0.4; bg[..., 2] += rays * 0.4
    im = Image.fromarray(bg.clip(0, 255).astype(np.uint8), "RGBA")

    dia = diamond(rng); half = CX * K                                                           # алмаз разрезан: половинки разъехались
    Lh = dia.crop((0, 0, half, H * K)).rotate(-4, resample=Image.BICUBIC, center=(half, 440 * K))
    Rh = dia.crop((half, 0, W * K, H * K)).rotate(4, resample=Image.BICUBIC, center=(0, 440 * K))
    im.alpha_composite(Lh, (-62 * K, 0)); im.alpha_composite(Rh, (half + 62 * K, 0))
    for sx in (-1, 1):                                                                          # раскалённые плоскости реза
        x = CX + sx * 62; pts = [(x * K, 325 * K), ((x - sx * 4) * K, 700 * K)]
        glow(im, lambda g: g.line(pts, fill=(255, 80, 30, 255), width=34 * K), 14, 2)
        ImageDraw.Draw(im).line(pts, fill=(255, 235, 190, 255), width=7 * K)

    # фонтан искр из точки реза (по обе стороны пилы)
    segs = []
    for _ in range(320):
        sx = rng.choice([-1, 1]); a = (math.pi if sx < 0 else 0) + sx * rng.uniform(0.1, 1.1) * -1
        a = rng.uniform(-2.9, -0.25) if rng.random() < 0.5 else a
        x0, y0 = CX + sx * rng.uniform(40, 90), rng.uniform(470, 545); L = rng.uniform(40, 170); r0 = rng.uniform(0, 420)
        x0 += math.cos(a) * r0; y0 += math.sin(a) * r0 + (r0 / 420) ** 2 * 90
        c = [(255, 250, 230), (255, 200, 80), (255, 120, 40), (255, 60, 50)][rng.integers(4)]
        segs.append(((x0, y0, x0 - math.cos(a) * L * 0.5, y0 - math.sin(a) * L * 0.5), c))
    glow(im, lambda g: [g.line(tuple(v * K for v in s), fill=c + (255,), width=8 * K) for s, c in segs], 6, 2)
    d = ImageDraw.Draw(im)
    for s, c in segs: d.line(tuple(v * K for v in s), fill=c + (255,), width=3 * K)
    for _ in range(22):                                                                         # осколки алмаза
        x, y = rng.uniform(150, 1130), rng.uniform(150, 520)
        if abs(x - CX) < 240 and y < 500: continue
        s = rng.uniform(12, 30); th = rng.uniform(0, 6.3); P = [((x + s * math.cos(th + k * 2.1)) * K, (y + s * 0.85 * math.sin(th + k * 2.1)) * K) for k in range(3)]
        d.polygon(P, fill=(215, 240, 255, 220), outline=(255, 255, 255, 255), width=2 * K)
    lay, c = LS.saw_sprite(232 * K, 0.4, glow=1.35); im.alpha_composite(lay, (int(CX * K - c), int(292 * K - c)))

    text(im, (CX, 64), [("LASER ", (255, 214, 10)), ("vs ", (255, 255, 255)), ("DIAMOND", (150, 230, 255))], 98)
    text(im, (180, 640), [("100%", (255, 214, 10))], 120)
    text(im, (1110, 640), [("CUT?!", (255, 70, 70))], 110)
    im.convert("RGB").resize((W, H), Image.LANCZOS).save(out, quality=92)


if __name__ == "__main__":
    make(sys.argv[1])
