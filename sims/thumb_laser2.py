"""Байт-обложка: две стороны. Слева обычная пила не берёт «жидкое стекло» (0%), справа огромная светящаяся
лазерная пила режет его пополам (100%). Толстые жёлтые надписи. python3 thumb_laser2.py out.jpg"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import laser_saw as LS

W, H, K = 1280, 720, 2
FB = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"


def liquid_glass(r, seed=0):
    """Жидкое стекло: переливчатая полупрозрачная капля с френелевой кромкой, каустикой и бликами."""
    n = int(2 * r * K) + 4; yy, xx = (np.mgrid[0:n, 0:n] - n / 2) / K; rr = np.hypot(xx, yy) / r; ang = np.arctan2(yy, xx)
    wob = 1 + 0.025 * np.sin(ang * 5 + seed) + 0.015 * np.sin(ang * 9 + 2 * seed)            # чуть «жидкая» форма
    q = rr / wob; m = q < 1
    hue = (ang / (2 * np.pi) + 0.25 * q + 0.1 * np.sin(xx / r * 3)) % 1
    rgb = np.zeros((n, n, 3))
    for i, ph in enumerate((0, 2.1, 4.2)): rgb[..., i] = 150 + 105 * np.cos(2 * np.pi * hue + ph)
    rgb = rgb * 0.55 + np.array([150, 220, 255]) * 0.45                                          # холодный стеклянный тон
    fres = np.clip((q - 0.62) / 0.38, 0, 1) ** 2
    alpha = (0.42 + 0.5 * fres) * m
    caust = np.exp(-((q - 0.78) / 0.06) ** 2) * np.clip(np.sin(ang), 0, 1) ** 2                   # каустика снизу
    rim = np.exp(-((q - 0.965) / 0.025) ** 2)
    spec = np.exp(-(((xx + r * 0.38) / (r * 0.22)) ** 2 + ((yy + r * 0.42) / (r * 0.12)) ** 2))   # большой мягкий блик
    dot = np.exp(-(((xx + r * 0.18) / (r * 0.05)) ** 2 + ((yy + r * 0.55) / (r * 0.035)) ** 2))
    inner = np.exp(-((q - 0.35) / 0.25) ** 2) * 0.25 * np.clip(-np.sin(ang + 0.6), 0, 1)
    wht = np.clip(caust * 0.9 + rim * 0.95 + spec * 0.85 + dot + inner, 0, 1)
    rgb = rgb * (1 - wht[..., None]) + 255 * wht[..., None]
    alpha = np.clip(alpha + wht * 0.8 * m, 0, 1)
    return Image.fromarray(np.dstack([rgb.clip(0, 255), alpha * 255]).astype(np.uint8), "RGBA")


def paste_c(im, lay, x, y): im.alpha_composite(lay, (int(x * K - lay.size[0] / 2), int(y * K - lay.size[1] / 2)))


def glow(im, fn, rad):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(g)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(rad * K)))


def steel_saw(R, spin):
    """Обычная стальная пила (серая, без свечения) того же силуэта."""
    M = int(R * 1.15); n = 2 * M; c = M; lay = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); pts = []
    for i in range(24):
        a0 = spin + i * 2 * math.pi / 24; st = 2 * math.pi / 24
        for u, rr in ((0.0, 0.80), (0.35, 0.86), (0.78, 1.0), (0.84, 0.97), (0.92, 0.84)):
            pts.append((c + R * rr * math.cos(a0 + u * st), c + R * rr * math.sin(a0 + u * st)))
    d.polygon(pts, fill=(170, 175, 186, 255), outline=(235, 238, 245, 255))
    yy, xx = np.mgrid[0:n, 0:n] - c; rr = np.hypot(xx, yy) / (R * 0.78); m = rr < 1
    g = 120 + 70 * np.cos(np.arctan2(yy, xx) * 2 + 0.7) * (0.6 + 0.4 * rr)
    lay.alpha_composite(Image.fromarray(np.dstack([g, g * 1.02, g * 1.08, m * 255]).clip(0, 255).astype(np.uint8), "RGBA"))
    d = ImageDraw.Draw(lay)
    for k in range(4):
        a = spin + k * math.pi / 2; x, y = c + R * 0.45 * math.cos(a), c + R * 0.45 * math.sin(a); hr = R * 0.09
        d.ellipse((x - hr, y - hr, x + hr, y + hr), fill=(30, 32, 40, 255))
    d.ellipse((c - R * .16, c - R * .16, c + R * .16, c + R * .16), fill=(60, 62, 72, 255), outline=(220, 222, 230, 255), width=3)
    return lay


def text(im, xy, s, size, fill=(255, 214, 10), gcol=(255, 190, 30)):
    f = ImageFont.truetype(FB, size * K); x, y = xy[0] * K, xy[1] * K; sw = max(10, size // 7) * K
    glow(im, lambda d: d.text((x / K * K, y), s, font=f, anchor="mm", fill=gcol + (190,), stroke_width=sw, stroke_fill=gcol + (190,)), 14)
    ImageDraw.Draw(im).text((x, y + 6 * K), s, font=f, anchor="mm", fill=(0, 0, 0, 200), stroke_width=sw, stroke_fill=(0, 0, 0, 200))   # тень
    ImageDraw.Draw(im).text((x, y), s, font=f, anchor="mm", fill=fill + (255,), stroke_width=sw, stroke_fill=(0, 0, 0, 255))


def make(out):
    im = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 255))
    yy, xx = np.mgrid[0:H * K, 0:W * K] / K
    bg = np.zeros((H * K, W * K, 3))
    bg[..., 0] = 14 + 70 * np.exp(-(((xx - 980) / 420) ** 2 + ((yy - 380) / 330) ** 2))           # справа — красный свет лазера
    bg[..., 1] = 12 + 6 * np.exp(-(((xx - 980) / 420) ** 2 + ((yy - 380) / 330) ** 2))
    bg[..., 2] = 30 + 40 * np.exp(-(((xx - 300) / 380) ** 2 + ((yy - 420) / 330) ** 2))           # слева — холодный синий
    im.alpha_composite(Image.fromarray(np.dstack([bg, np.full(bg.shape[:2], 255)]).astype(np.uint8), "RGBA"))

    # ---- слева: целое жидкое стекло, обычная пила только царапнула
    paste_c(im, liquid_glass(180, 1), 300, 525)
    glow(im, lambda d: d.ellipse((270 * K, 340 * K, 335 * K, 358 * K), fill=(255, 255, 255, 170)), 4)  # царапина
    paste_c(im, steel_saw(160 * K, 0.2), 300, 215)
    # ---- справа: стекло разрезано пополам, огромная лазерная пила внутри разреза
    g = liquid_glass(205, 1); n = g.size[0]; half = n // 2
    Lh = g.crop((0, 0, half, n)); Rh = g.crop((half, 0, n, n))
    im.alpha_composite(Lh, (int((975 - 48) * K - half), int(505 * K - n / 2 + 10 * K)))
    im.alpha_composite(Rh, (int((975 + 48) * K), int(505 * K - n / 2 + 10 * K)))
    for sx in (-1, 1):                                                                      # раскалённые кромки разреза
        x0 = 975 + sx * 48; pts = [(x0 * K, (505 + 210) * K), (x0 * K, (505 - 190) * K)]
        glow(im, lambda d: d.line(pts, fill=(255, 60, 40, 255), width=22 * K), 10)
        ImageDraw.Draw(im).line(pts, fill=(255, 220, 160, 255), width=5 * K)
    rng = np.random.default_rng(5); d = ImageDraw.Draw(im)
    for _ in range(26):                                                                     # осколки и капли жидкого стекла
        a = rng.uniform(-np.pi, 0.3); r0 = rng.uniform(200, 330); x, y = 975 + r0 * math.cos(a), 330 + r0 * math.sin(a) * 0.9
        if rng.random() < 0.5:
            s = rng.uniform(10, 26); paste_c(im, liquid_glass(s, int(rng.integers(9))), x, y)
        else:
            s = rng.uniform(12, 24); th = rng.uniform(0, 6.3); P = [((x + s * math.cos(th + k * 2.2)) * K, (y + s * 0.8 * math.sin(th + k * 2.2)) * K) for k in range(3)]
            d.polygon(P, fill=(190, 235, 255, 150), outline=(255, 255, 255, 255), width=2 * K)
    for _ in range(140):                                                                    # красные искры от реза
        a = rng.uniform(-np.pi, np.pi); r0 = rng.uniform(190, 300); x, y = 975 + r0 * math.cos(a), 330 + r0 * math.sin(a)
        c = [(255, 60, 70), (255, 180, 80), (255, 240, 220)][rng.integers(3)]
        d.line((x * K, y * K, (x + 18 * math.cos(a)) * K, (y + 18 * math.sin(a)) * K), fill=c + (230,), width=3 * K)
    lay, c = LS.saw_sprite(205 * K, 0.35, glow=1.3); im.alpha_composite(lay, (int(975 * K - c), int(330 * K - c)))
    # ---- раздел по диагонали
    glow(im, lambda d: d.line((690 * K, 0, 610 * K, H * K), fill=(255, 214, 10, 255), width=14 * K), 10)
    ImageDraw.Draw(im).line((690 * K, 0, 610 * K, H * K), fill=(255, 245, 190, 255), width=6 * K)
    # ---- толстые надписи
    text(im, (300, 62), "NORMAL SAW", 64, fill=(240, 240, 248), gcol=(150, 190, 255))
    text(im, (300, 650), "0%", 110)
    text(im, (985, 62), "LASER SAW", 82)
    text(im, (1095, 650), "100%", 112)
    im.convert("RGB").resize((W, H), Image.LANCZOS).save(out, quality=92)


if __name__ == "__main__":
    make(sys.argv[1])
