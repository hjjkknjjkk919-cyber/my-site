"""Обложка v3: чёрный фон, две половины. Сверху циркулярные пилы еле касаются бриллианта.
Слева сломанная обычная пила, бриллиант целый (0%); справа светящаяся лазерная пила, бриллиант
распилен пополам, искры (100%). Надписи тоньше (JetBrains Mono Bold). python3 thumb_diamond2.py out.jpg"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import laser_saw as LS
import thumb_diamond as TD
import thumb_obsidian as TO

W, H, K = 1280, 720, 2
FONT = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"
TOP = 430                                   # верх бриллианта (стол)


def gem(seed):
    """Бриллиант из thumb_diamond, вырезанный и уменьшенный до половины кадра."""
    lay = TD.diamond(np.random.default_rng(seed))
    box = (240 * K, 322 * K, 1040 * K, 716 * K); g = lay.crop(box); s = 0.66
    return g.resize((int(g.size[0] * s), int(g.size[1] * s)), Image.LANCZOS)   # 528 × 260 при 1x


def clip(lay, x0, x1):
    a = np.asarray(lay.getchannel("A")).copy(); a[:, :x0 * K] = 0; a[:, x1 * K:] = 0
    lay.putalpha(Image.fromarray(a)); return lay


def text(im, xy, s, size, col, gcol):
    f = ImageFont.truetype(FONT, size * K); x, y = xy[0] * K, xy[1] * K; sw = max(3, size // 18) * K
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((x, y), s, font=f, anchor="mm", fill=gcol + (150,), stroke_width=sw, stroke_fill=gcol + (150,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(12 * K)))
    ImageDraw.Draw(im).text((x, y), s, font=f, anchor="mm", fill=col + (255,), stroke_width=sw, stroke_fill=(0, 0, 0, 255))


def make(out):
    rng = np.random.default_rng(8)
    im = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 255))
    g = gem(21); gw, gh = g.size

    # ---- слева: целый бриллиант, сломанная пила сверху еле касается
    L = Image.new("RGBA", im.size, (0, 0, 0, 0))
    L.alpha_composite(g, (int(320 * K - gw / 2), TOP * K))
    R0 = 165; saw = TO.broken_saw(R0 * K, 0.25, missing=[2, 3, 9, 15, 16, 21], seed=3); saw = saw[0] if isinstance(saw, tuple) else saw
    L.alpha_composite(saw, (int(320 * K - saw.size[0] / 2), int((TOP - R0 + 4) * K - saw.size[1] / 2)))
    d = ImageDraw.Draw(L)
    for k in range(5): TO.star(d, (300 + k * 12 + rng.uniform(-4, 4)) * K, (TOP + rng.uniform(-2, 6)) * K, rng.uniform(6, 12) * K, 230)   # царапины
    TO.star(d, 205 * K, 190 * K, 34 * K, 240)                                             # блик металла
    for _ in range(4):
        x, y, s = rng.uniform(150, 500), rng.uniform(330, 420), rng.uniform(8, 16)
        d.polygon([((x + s * math.cos(t)) * K, (y + s * math.sin(t)) * K) for t in (0.3, 2.4, 4.4)], fill=(170, 175, 186, 255), outline=(240, 240, 245, 255))
    im.alpha_composite(clip(L, 0, 636))

    # ---- справа: бриллиант распилен, лазерная пила сверху на линии реза, искры
    Rl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gx = int(960 * K - gw / 2); half = gw // 2
    R1 = 190; cy = TOP - R1 + 6
    TD.glow(Rl, lambda dd: dd.ellipse(((960 - 330) * K, (cy - 330) * K, (960 + 330) * K, (cy + 330) * K), fill=(255, 20, 50, 70)), 60)
    Rl.alpha_composite(g.crop((0, 0, half, gh)), (gx - 16 * K, TOP * K))
    Rl.alpha_composite(g.crop((half, 0, gw, gh)), (gx + half + 16 * K, TOP * K))
    seam = [(960 * K, (TOP + 4) * K), (960 * K, (TOP + gh / K - 2) * K)]
    TD.glow(Rl, lambda dd: dd.line(seam, fill=(255, 70, 30, 255), width=30 * K), 12, 2)
    ImageDraw.Draw(Rl).line(seam, fill=(255, 230, 190, 255), width=6 * K)
    R1 = 190; cy = TOP - R1 + 6
    segs = []
    for _ in range(330):                                                                  # искры из точки касания
        side = 1 if rng.random() < 0.75 else -1; a = -math.pi / 2 + side * rng.uniform(0.25, 1.45)
        r0 = rng.uniform(10, 330); x0 = 960 + math.cos(a) * r0 + side * 8; y0 = TOP - 2 + math.sin(a) * r0 + (r0 / 330) ** 2 * 120
        L_ = rng.uniform(30, 120); c = [(255, 250, 230), (255, 210, 90), (255, 140, 40), (255, 70, 50)][rng.integers(4)]
        segs.append(((x0, y0, x0 - math.cos(a) * L_ * 0.5, y0 - math.sin(a) * L_ * 0.5), c))
    TD.glow(Rl, lambda dd: [dd.line(tuple(v * K for v in s), fill=c + (255,), width=7 * K) for s, c in segs], 5, 2)
    d = ImageDraw.Draw(Rl)
    for s, c in segs: d.line(tuple(v * K for v in s), fill=c + (255,), width=3 * K)
    for _ in range(12):                                                                   # осколки бриллианта
        x, y, s = rng.uniform(700, 1240), rng.uniform(300, 470), rng.uniform(9, 20); th = rng.uniform(0, 6.3)
        d.polygon([((x + s * math.cos(th + k * 2.1)) * K, (y + s * 0.85 * math.sin(th + k * 2.1)) * K) for k in range(3)], fill=(215, 240, 255, 230), outline=(255, 255, 255, 255), width=2 * K)
    lay, c = LS.saw_sprite(R1 * K, 0.4, glow=1.2); Rl.alpha_composite(lay, (int(960 * K - c), int(cy * K - c)))
    im.alpha_composite(clip(Rl, 644, W))

    # ---- раздел и надписи
    TD.glow(im, lambda dd: dd.line((640 * K, 0, 640 * K, H * K), fill=(255, 214, 10, 255), width=10 * K), 8)
    ImageDraw.Draw(im).line((640 * K, 0, 640 * K, H * K), fill=(255, 240, 170, 255), width=4 * K)
    text(im, (320, 52), "NORMAL SAW", 58, (240, 240, 248), (140, 180, 255))
    text(im, (960, 52), "LASER SAW", 58, (255, 214, 10), (255, 150, 30))
    text(im, (320, 668), "0%", 92, (255, 214, 10), (255, 190, 30))
    text(im, (960, 668), "100%", 92, (255, 214, 10), (255, 190, 30))
    im.convert("RGB").resize((W, H), Image.LANCZOS).save(out, quality=92)


if __name__ == "__main__":
    make(sys.argv[1])
