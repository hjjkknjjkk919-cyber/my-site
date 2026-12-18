"""Финальная обложка по ТЗ «NORMAL SAW vs LASER SAW»: 50/50, тонкая жёлтая светящаяся черта.
Слева обычная стальная циркулярка (реалистичный металл) едва поцарапала кристалл — 3%.
Справа лазерная циркулярка того же размера прорезала такой же кристалл насквозь — 100%.
Шрифт Anton (OFL). python3 thumb_final.py out.jpg"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import laser_saw as LS
import thumb_diamond as TD

W, H, K = 1280, 720, 2
FONT = str(Path(__file__).parent / "fonts" / "Anton-Regular.ttf")
SAW_R, SAW_Y, GEM_TOP = 172, 290, 455          # одинаковые пилы и кристаллы на обеих половинах


def glow(im, fn, rad, times=1):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(g)); g = g.filter(ImageFilter.GaussianBlur(rad * K))
    for _ in range(times): im.alpha_composite(g)


def teeth(c, R, spin, n=24):
    pts = []
    for i in range(n):
        a0 = spin + i * 2 * math.pi / n; st = 2 * math.pi / n
        for u, rr in ((0.0, 0.80), (0.35, 0.86), (0.78, 1.0), (0.84, 0.97), (0.92, 0.84)):
            pts.append((c + R * rr * math.cos(a0 + u * st), c + R * rr * math.sin(a0 + u * st)))
    return pts


def steel_saw(R, spin=0.15):
    """Реалистичная стальная циркулярка: токарные кольца, анизотропные блики, твердосплавные напайки,
    компенсационные прорези, фланец с гайкой на оси, мягкая тень. R — в пикселях 2x."""
    M = int(R * 1.15); n = 2 * M; c = M
    lay = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = teeth(c, R, spin)
    sh = Image.new("RGBA", (n, n), (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x + R * 0.03, y + R * 0.05) for x, y in pts], fill=(0, 0, 0, 170))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(R * 0.04)))
    yy, xx = np.mgrid[0:n, 0:n] - c; rr = np.hypot(xx, yy); ang = np.arctan2(yy, xx)
    mask = Image.new("L", (n, n), 0); ImageDraw.Draw(mask).polygon(pts, fill=255); m = np.asarray(mask) / 255.0
    rng = np.random.default_rng(4); ring = np.interp(rr, np.arange(int(rr.max()) + 2), rng.standard_normal(int(rr.max()) + 2))
    spec = np.abs(np.cos(ang + 0.85)) ** 14 * 0.9 + np.abs(np.cos(ang - 0.7)) ** 30 * 0.35
    v = 0.42 + 0.5 * spec + 0.05 * ring + 0.04 * np.sin(rr * 0.35)
    v = np.where(rr > R * 0.83, 0.55 + 0.35 * spec, v)                                   # кромка у зубьев светлее
    rgb = np.dstack([v * 205, v * 214, v * 228])
    body = Image.fromarray(np.dstack([rgb, m * 255]).clip(0, 255).astype(np.uint8), "RGBA"); lay.alpha_composite(body)
    d = ImageDraw.Draw(lay)
    for i in range(24):                                                                  # твердосплавные напайки на остриях
        a = spin + (i + 0.78) * 2 * math.pi / 24; x, y = c + R * 0.985 * math.cos(a), c + R * 0.985 * math.sin(a); s = R * 0.03
        d.ellipse((x - s, y - s, x + s, y + s), fill=(120, 124, 134, 255))
    d.line(pts + [pts[0]], fill=(245, 248, 255, 255), width=max(2, int(R * 0.008)))
    for k in range(4):                                                                   # компенсационные прорези
        a = spin + 0.4 + k * math.pi / 2; r0, r1 = R * 0.62, R * 0.8
        d.line((c + r0 * math.cos(a), c + r0 * math.sin(a), c + r1 * math.cos(a), c + r1 * math.sin(a)), fill=(25, 27, 33, 255), width=max(3, int(R * 0.02)))
        d.ellipse((c + r0 * math.cos(a) - R * .022, c + r0 * math.sin(a) - R * .022, c + r0 * math.cos(a) + R * .022, c + r0 * math.sin(a) + R * .022), fill=(25, 27, 33, 255))
    fr = R * 0.27                                                                        # фланец, гайка, ось
    fl = np.clip(1 - rr / fr, 0, 1) > 0; fv = (0.55 + 0.4 * np.abs(np.cos(ang + 0.85)) ** 6)
    lay.alpha_composite(Image.fromarray(np.dstack([fv * 190, fv * 196, fv * 206, fl * 255]).clip(0, 255).astype(np.uint8), "RGBA"))
    d = ImageDraw.Draw(lay); d.ellipse((c - fr, c - fr, c + fr, c + fr), outline=(235, 238, 245, 255), width=max(2, int(R * 0.01)))
    hx = [(c + R * 0.13 * math.cos(k * math.pi / 3 + 0.2), c + R * 0.13 * math.sin(k * math.pi / 3 + 0.2)) for k in range(6)]
    d.polygon(hx, fill=(90, 94, 104, 255), outline=(225, 228, 236, 255)); d.ellipse((c - R * .055, c - R * .055, c + R * .055, c + R * .055), fill=(35, 37, 44, 255))
    for a, s in ((-2.3, 0.12), (0.9, 0.06)):                                             # блики-звёздочки на металле
        x, y = c + R * 0.9 * math.cos(a), c + R * 0.9 * math.sin(a); L = R * s
        g = Image.new("RGBA", (n, n), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.line((x - L, y, x + L, y), fill=(255, 255, 255, 255), width=max(2, int(R * .012))); gd.line((x, y - L, x, y + L), fill=(255, 255, 255, 255), width=max(2, int(R * .012)))
        lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(R * 0.006))); lay.alpha_composite(g)
    return lay


def crystal():
    """Кристалл из thumb_diamond без радужных оттенков: холодный бело-голубой, как требует палитра."""
    lay = TD.diamond(np.random.default_rng(21)); g = lay.crop((240 * K, 322 * K, 1040 * K, 716 * K))
    s = 0.62; g = g.resize((int(g.size[0] * s), int(g.size[1] * s)), Image.LANCZOS)
    a = np.asarray(g).astype(float); lum = a[..., :3].mean(-1)
    a[..., 0] = lum * 0.84; a[..., 1] = lum * 0.94; a[..., 2] = np.minimum(255, lum * 1.06 + 8)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def text(im, xy, s, size, col, gcol, stroke=None):
    f = ImageFont.truetype(FONT, size * K); x, y = xy[0] * K, xy[1] * K; sw = (stroke or max(8, size // 9)) * K
    glow(im, lambda g: g.text((x, y), s, font=f, anchor="mm", fill=gcol + (150,), stroke_width=sw + 6 * K, stroke_fill=gcol + (110,)), 14)
    d = ImageDraw.Draw(im); d.text((x + 3 * K, y + 7 * K), s, font=f, anchor="mm", fill=(0, 0, 0, 230), stroke_width=sw, stroke_fill=(0, 0, 0, 230))
    d.text((x, y), s, font=f, anchor="mm", fill=col + (255,), stroke_width=sw, stroke_fill=(0, 0, 0, 255))


def clip(lay, x0, x1):
    a = np.asarray(lay.getchannel("A")).copy(); a[:, :int(x0 * K)] = 0; a[:, int(x1 * K):] = 0; lay.putalpha(Image.fromarray(a)); return lay


def make(out):
    rng = np.random.default_rng(12)
    yy, xx = np.mgrid[0:H * K, 0:W * K] / K
    bg = np.zeros((H * K, W * K, 3))
    lft = xx < 640
    cold = np.exp(-(((xx - 320) / 330) ** 2 + ((yy - 330) / 300) ** 2))                  # слева: графит + холодный свет
    bg[..., 0] = np.where(lft, 8 + 22 * cold, 0); bg[..., 1] = np.where(lft, 9 + 28 * cold, 0); bg[..., 2] = np.where(lft, 12 + 42 * cold, 0)
    hot = np.exp(-(((xx - 960) / 300) ** 2 + ((yy - SAW_Y) / 280) ** 2))                  # справа: бордовый + красное радиальное свечение
    edge = np.clip(1 - np.hypot((xx - 960) / 520, (yy - 360) / 470), 0, 1)
    bg[..., 0] = np.where(lft, bg[..., 0], 28 + 60 * edge + 150 * hot); bg[..., 1] = np.where(lft, bg[..., 1], 4 + 6 * edge + 22 * hot)
    bg[..., 2] = np.where(lft, bg[..., 2], 8 + 10 * edge + 20 * hot)
    im = Image.fromarray(np.dstack([bg, np.full(bg.shape[:2], 255)]).clip(0, 255).astype(np.uint8), "RGBA")
    gem = crystal(); gw, gh = gem.size

    # ---------- ЛЕВО: обычная пила, царапина, мало частиц
    L = Image.new("RGBA", im.size, (0, 0, 0, 0))
    L.alpha_composite(gem, (int(320 * K - gw / 2), GEM_TOP * K))
    d = ImageDraw.Draw(L)
    d.polygon([((300) * K, (GEM_TOP + 1) * K), (340 * K, (GEM_TOP + 1) * K), (322 * K, (GEM_TOP + 9) * K)], fill=(40, 46, 58, 255))   # неглубокая выемка
    glow(L, lambda g: g.line((296 * K, (GEM_TOP + 2) * K, 344 * K, (GEM_TOP + 2) * K), fill=(220, 235, 255, 220), width=3 * K), 3)
    saw = steel_saw(SAW_R * K); L.alpha_composite(saw, (int(320 * K - saw.size[0] / 2), int((GEM_TOP - SAW_R + 6) * K - saw.size[1] / 2) + 0))
    d = ImageDraw.Draw(L)
    for _ in range(9):                                                                   # металлическая стружка
        x, y, s = 320 + rng.uniform(-70, 70), GEM_TOP - rng.uniform(4, 60), rng.uniform(3, 6)
        d.polygon([((x + s * math.cos(t)) * K, (y + s * math.sin(t)) * K) for t in (0.2, 2.3, 4.3)], fill=(205, 212, 224, 255))
    for _ in range(6):                                                                   # пара слабых искр
        a = -math.pi / 2 + rng.uniform(-1.1, 1.1); x0, y0 = 322, GEM_TOP - 2; Ls = rng.uniform(14, 30)
        d.line((x0 * K, y0 * K, (x0 + math.cos(a) * Ls) * K, (y0 + math.sin(a) * Ls) * K), fill=(255, 225, 150, 220), width=2 * K)
    im.alpha_composite(clip(L, 0, 638))

    # ---------- ПРАВО: лазерная пила, кристалл прорезан насквозь
    R = Image.new("RGBA", im.size, (0, 0, 0, 0)); gx = int(960 * K - gw / 2); half = gw // 2; gap = 18
    for part, dx, rot in ((gem.crop((0, 0, half, gh)), -gap, 3), (gem.crop((half, 0, gw, gh)), gap, -3)):
        p = part.rotate(rot, resample=Image.BICUBIC, expand=False, center=(half if dx < 0 else 0, 0))
        R.alpha_composite(p, (gx + (0 if dx < 0 else half) + dx * K, GEM_TOP * K + 6 * K))
    tint = Image.new("RGBA", im.size, (0, 0, 0, 0))                                       # красный отсвет на гранях у разреза
    ImageDraw.Draw(tint).ellipse(((960 - 170) * K, (GEM_TOP - 40) * K, (960 + 170) * K, (GEM_TOP + 260) * K), fill=(255, 40, 30, 90))
    tint = tint.filter(ImageFilter.GaussianBlur(40 * K)); ta = np.minimum(np.asarray(tint.getchannel("A")), np.asarray(R.getchannel("A"))); tint.putalpha(Image.fromarray(ta)); R.alpha_composite(tint)
    seam = [(960 * K, (GEM_TOP + 4) * K), (960 * K, (GEM_TOP + gh / K + 6) * K)]
    glow(R, lambda g: g.line(seam, fill=(255, 60, 25, 255), width=30 * K), 12, 2)
    ImageDraw.Draw(R).line(seam, fill=(255, 235, 200, 255), width=6 * K)
    cy = GEM_TOP - SAW_R + 6
    for k in range(3):                                                                    # световые следы вращения
        r = SAW_R * (1.07 + 0.05 * k); a0 = -150 + k * 40
        glow(R, lambda g: g.arc(((960 - r) * K, (cy - r) * K, (960 + r) * K, (cy + r) * K), a0, a0 + 95, fill=(255, 90, 50, 200), width=5 * K), 4)
        ImageDraw.Draw(R).arc(((960 - r) * K, (cy - r) * K, (960 + r) * K, (cy + r) * K), a0, a0 + 95, fill=(255, 200, 170, 200), width=2 * K)
    segs = []
    for _ in range(170):                                                                  # искры из точки контакта (умеренно)
        side = 1 if rng.random() < 0.72 else -1; a = -math.pi / 2 + side * rng.uniform(0.35, 1.5)
        r0 = rng.uniform(8, 290); x0 = 960 + side * 10 + math.cos(a) * r0; y0 = GEM_TOP - 2 + math.sin(a) * r0 + (r0 / 290) ** 2 * 110
        Ls = rng.uniform(26, 95); col = [(255, 248, 225), (255, 205, 90), (255, 140, 40), (255, 75, 40)][rng.integers(4)]
        segs.append(((x0, y0, x0 - math.cos(a) * Ls * 0.5, y0 - math.sin(a) * Ls * 0.5), col))
    glow(R, lambda g: [g.line(tuple(v * K for v in s), fill=c + (255,), width=6 * K) for s, c in segs], 4, 1)
    d = ImageDraw.Draw(R)
    for s, c in segs: d.line(tuple(v * K for v in s), fill=c + (255,), width=2 * K)
    for _ in range(9):                                                                    # светящиеся осколки кристалла
        x, y, s = 960 + rng.choice([-1, 1]) * rng.uniform(150, 280), rng.uniform(360, 520), rng.uniform(8, 16); th = rng.uniform(0, 6.3)
        P = [((x + s * math.cos(th + k * 2.1)) * K, (y + s * 0.85 * math.sin(th + k * 2.1)) * K) for k in range(3)]
        glow(R, lambda g: g.polygon(P, fill=(255, 120, 80, 200)), 3); d = ImageDraw.Draw(R); d.polygon(P, fill=(235, 240, 250, 240), outline=(255, 255, 255, 255))
    lay, c = LS.saw_sprite(SAW_R * K, 0.4, glow=1.0); R.alpha_composite(lay, (int(960 * K - c), int(cy * K - c)))
    im.alpha_composite(clip(R, 642, W))

    # ---------- центральная черта: тонкое яркое ядро + золотистое свечение
    glow(im, lambda g: g.line((640 * K, 0, 640 * K, H * K), fill=(255, 200, 40, 255), width=10 * K), 7, 2)
    ImageDraw.Draw(im).line((640 * K, 0, 640 * K, H * K), fill=(255, 245, 190, 255), width=3 * K)

    # ---------- надписи (Anton): заголовки одного размера, проценты огромные
    text(im, (320, 66), "NORMAL SAW", 92, (255, 255, 255), (200, 220, 255))
    text(im, (960, 66), "LASER SAW", 92, (255, 214, 10), (255, 140, 30))
    text(im, (320, 652), "3%", 128, (255, 214, 10), (255, 190, 40))
    text(im, (960, 652), "100%", 128, (255, 214, 10), (255, 190, 40))
    im.convert("RGB").resize((W, H), Image.LANCZOS).save(out, quality=93)


if __name__ == "__main__":
    make(sys.argv[1])
