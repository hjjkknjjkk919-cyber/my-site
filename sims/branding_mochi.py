#!/usr/bin/env python3
"""Брендинг TikTok/Instagram в стиле лонга s2d02: ночная сакура, сёгун, лиана-круг, пара моти (бабочка + бантик).
ava.png — 1080×1080 (сеть обрезает в круг). grid_1..3.jpg — баннер-триптих для сетки Instagram (3 × 1080×1440)."""
import math
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import numpy as np
from mochi_style import make_bg, F_TXT
import thumbs_s2d02 as T
from thumbs_s2d02 import our_ring, round_mochi, grad_field, glow, hearts, katana_full, cracks


def soft_text(im, *a, **k):                                             # хелпер обложки считает размер кадра глобально
    T.W, T.H = im.size
    try: T.soft_text(im, *a, **k)
    finally: T.W, T.H = 1920, 1080

OUT = "out/brand"


def base_bg(w, h):
    """Фон лонга (ночь + сёгун справа), растянутый под нужный размер; недостающее слева — зеркальная сакура."""
    bg = make_bg(seed=4, shogun=True, palette="night")[0]
    k = h / bg.height; b = bg.resize((int(bg.width * k), h), Image.LANCZOS)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    if b.width >= w: im.alpha_composite(b.crop((b.width - w, 0, b.width, h))); return im
    ext = w - b.width; im.alpha_composite(b, (ext, 0))
    im.alpha_composite(b.crop((0, 0, ext, h)).transpose(Image.FLIP_LEFT_RIGHT))
    return im


def glass(im, c, R, a=120):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((c[0] - R, c[1] - R, c[0] + R, c[1] + R), fill=(20, 12, 34, a)); im.alpha_composite(g)


def couple(im, c, r, kiss=True):
    glow(im, c[0], c[1], r * 2.4, col=(255, 235, 245), a=130)
    round_mochi(im, c[0] - r * 0.95, c[1], r, "kiss_r" if kiss else "love_r", "tie")
    round_mochi(im, c[0] + r * 0.95, c[1], r, "kiss_l" if kiss else "love_l", "bow")
    hearts(im, [(c[0], c[1] - r * 1.75, r * 0.36), (c[0] - r * 0.62, c[1] - r * 2.4, r * 0.2), (c[0] + r * 0.6, c[1] - r * 2.75, r * 0.16)])


def avatar():
    S = 1080; bg = base_bg(1920, 1080).crop((840, 0, 1920, 1080))     # кусок фона со сёгуном за кругом
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 70)); bg.alpha_composite(sh)
    c, R = (S // 2, S // 2 + 10), 380                                   # круг в безопасной зоне круглой обрезки
    glass(bg, c, R, 140)
    hal = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(hal).ellipse((c[0] - R - 30, c[1] - R - 30, c[0] + R + 30, c[1] + R + 30), outline=(255, 90, 200, 200), width=40)
    bg.alpha_composite(hal.filter(ImageFilter.GaussianBlur(30)))
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); grad_field(lay, c[0], c[1], R, r=9)
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).rectangle((0, c[1] + 120, S, S), fill=255)   # шарики насыпаны снизу
    m = m.filter(ImageFilter.GaussianBlur(20)); lay.putalpha(Image.composite(lay.getchannel("A"), Image.new("L", (S, S), 0), m)); bg.alpha_composite(lay)
    couple(bg, (c[0], c[1] + 40), 120)
    our_ring(bg, c[0], c[1], R)
    bg.convert("RGB").save(f"{OUT}/ava.png")
    p = bg.convert("RGB").resize((400, 400), Image.LANCZOS); mk = Image.new("L", (400, 400), 0); ImageDraw.Draw(mk).ellipse((0, 0, 399, 399), fill=255)
    pv = Image.new("RGB", (400, 400), (18, 18, 18)); pv.paste(p, (0, 0), mk); pv.save(f"{OUT}/ava_preview_circle.png")


def grid():
    W3, H3 = 3240, 1440; im = base_bg(W3, H3); im.alpha_composite(Image.new("RGBA", (W3, H3), (0, 0, 0, 30)))
    R = 400; L, Mc, Rc = (540, 820), (1620, 820), (2700, 820)
    # 1: одна моти и катана
    glass(im, L, R); katana_full(im, L, R, -0.6); round_mochi(im, L[0] + 40, L[1] + R - 110, 70, "shock")
    # 2: пара целуется — наш сюжет
    glass(im, Mc, R, 140); couple(im, (Mc[0], Mc[1] + 60), 110)
    # 3: триллион
    hal = Image.new("RGBA", (W3, H3), (0, 0, 0, 0)); ImageDraw.Draw(hal).ellipse((Rc[0] - R - 40, Rc[1] - R - 40, Rc[0] + R + 40, Rc[1] + R + 40), fill=(255, 90, 200, 170))
    im.alpha_composite(hal.filter(ImageFilter.GaussianBlur(40)))
    lay = Image.new("RGBA", (W3, H3), (0, 0, 0, 0)); grad_field(lay, *Rc, R, r=5.5); im.alpha_composite(lay); cracks(im, *Rc, R)
    for c in (L, Mc, Rc): our_ring(im, c[0], c[1], R)
    soft_text(im, (L[0], 150), "1 BALL", 150, ((255, 226, 238), (255, 168, 204)))
    soft_text(im, (Mc[0], 120), "MOCHIVERSE", 150, ((255, 236, 246), (255, 150, 200)))
    soft_text(im, (Mc[0], 280), "SIMS", 110, ((255, 226, 238), (255, 168, 204)))
    soft_text(im, (Rc[0], 150), "1 TRILLION", 150, ((255, 240, 168), (255, 190, 96)))
    soft_text(im, (Mc[0], 1270), "two mochi • one love story", 62, ((255, 236, 246), (255, 190, 220)), stroke=4)
    for i in range(3):
        im.crop((i * 1080, 0, (i + 1) * 1080, H3)).convert("RGB").save(f"{OUT}/grid_{i + 1}.jpg", quality=93)
    im.convert("RGB").resize((1620, 720), Image.LANCZOS).save(f"{OUT}/grid_preview.jpg", quality=80)


def cute_mochi(S, cx, cy, a, b):
    """Крупная проработанная моти для авы: мягкое желе, глянец, блики-искры в глазах, румянец, ротик «ω», цветок сакуры."""
    K = 3; L = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 0)); cx, cy, a, b = cx * K, cy * K, a * K, b * K
    def shape(ax, by, n_top=2.0, n_bot=3.0, dx=0, dy=0):
        pts = []
        for i in range(360):
            t = math.radians(i); c, s = math.cos(t), math.sin(t); n = n_top if s < 0 else n_bot
            pts.append((cx + dx + ax * math.copysign(abs(c) ** (2 / n), c), cy + dy + by * math.copysign(abs(s) ** (2 / n), s)))
        return pts
    full = (S * K, S * K)
    sh = Image.new("L", full, 0); ImageDraw.Draw(sh).ellipse((cx - a * 1.02, cy + b * 0.82, cx + a * 1.02, cy + b * 1.16), fill=150)    # тень на шариках
    L.paste((40, 10, 40, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(14 * K)))
    m = Image.new("L", full, 0); ImageDraw.Draw(m).polygon(shape(a, b), fill=255)
    ys = np.clip((np.arange(S * K) - (cy - b)) / (2 * b), 0, 1)[:, None]                                  # тело: молочно-розовый градиент
    top, bot = np.array([255, 250, 252]), np.array([255, 206, 226])
    body = np.zeros((S * K, S * K, 4), np.uint8)
    for ch in range(3): body[..., ch] = (top[ch] + (bot[ch] - top[ch]) * ys ** 1.4).astype(np.uint8)
    body[..., 3] = np.array(m); B = Image.fromarray(body)
    ins = Image.new("L", full, 0); ImageDraw.Draw(ins).polygon(shape(a * 0.9, b * 0.86, dx=-a * 0.08, dy=-b * 0.12), fill=255)
    shade = ImageChops.subtract(m, ins.filter(ImageFilter.GaussianBlur(26 * K))).filter(ImageFilter.GaussianBlur(10 * K))   # объём: тень по краю снизу-справа
    B.alpha_composite(Image.merge("RGBA", (Image.new("L", full, 236), Image.new("L", full, 150), Image.new("L", full, 196), ImageChops.multiply(shade, m).point(lambda v: int(v * 0.75)))))
    rim = ImageChops.subtract(m, Image.new("L", full, 0)).filter(ImageFilter.GaussianBlur(3 * K)); edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(9)))
    B.alpha_composite(Image.merge("RGBA", (Image.new("L", full, 255), Image.new("L", full, 150), Image.new("L", full, 205), edge.filter(ImageFilter.GaussianBlur(4 * K)).point(lambda v: int(v * 0.8)))))
    d = ImageDraw.Draw(B)
    gl = Image.new("L", full, 0); ImageDraw.Draw(gl).ellipse((cx - a * 0.62, cy - b * 0.86, cx - a * 0.08, cy - b * 0.5), fill=210)   # глянец
    B.alpha_composite(Image.merge("RGBA", (Image.new("L", full, 255),) * 3 + (ImageChops.multiply(gl.filter(ImageFilter.GaussianBlur(16 * K)), m),)))
    d.ellipse((cx - a * 0.5, cy - b * 0.76, cx - a * 0.38, cy - b * 0.66), fill=(255, 255, 255, 240))
    d.ellipse((cx - a * 0.32, cy - b * 0.8, cx - a * 0.26, cy - b * 0.75), fill=(255, 255, 255, 220))
    bl = Image.new("RGBA", full, (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)                                    # румянец
    for sg in (-1, 1): bd.ellipse((cx + sg * a * 0.5 - a * 0.17, cy + b * 0.2, cx + sg * a * 0.5 + a * 0.17, cy + b * 0.38), fill=(255, 120, 160, 170))
    B.alpha_composite(bl.filter(ImageFilter.GaussianBlur(9 * K))); d = ImageDraw.Draw(B)
    for sg in (-1, 1):
        for j in range(3):
            x0 = cx + sg * a * 0.5 - a * 0.09 + j * a * 0.07; d.line((x0, cy + b * 0.33, x0 + a * 0.04, cy + b * 0.25), fill=(255, 245, 250, 200), width=3 * K)
    for sg in (-1, 1):                                                                                     # глаза-бусины с искрами
        ex, ey, rx, ry = cx + sg * a * 0.36, cy + b * 0.06, a * 0.13, b * 0.17
        d.ellipse((ex - rx, ey - ry, ex + rx, ey + ry), fill=(52, 24, 50, 255))
        ir = Image.new("L", full, 0); ImageDraw.Draw(ir).ellipse((ex - rx * 0.8, ey + ry * 0.1, ex + rx * 0.8, ey + ry * 0.95), fill=170)
        B.alpha_composite(Image.merge("RGBA", (Image.new("L", full, 150), Image.new("L", full, 80), Image.new("L", full, 170), ir.filter(ImageFilter.GaussianBlur(6 * K)))))
        d = ImageDraw.Draw(B)
        d.ellipse((ex - rx * 0.1, ey - ry * 0.75, ex + rx * 0.62, ey - ry * 0.12), fill=(255, 255, 255, 255))
        d.ellipse((ex - rx * 0.62, ey + ry * 0.3, ex - rx * 0.28, ey + ry * 0.58), fill=(255, 255, 255, 235))
        d.arc((ex - rx * 1.15, ey - ry * 1.12, ex + rx * 1.15, ey + ry * 0.9), 200 if sg < 0 else 250, 290 if sg < 0 else 340, fill=(52, 24, 50, 255), width=5 * K)
    mw = a * 0.07; my = cy + b * 0.3                                                                       # ротик ω с язычком
    d.ellipse((cx - mw * 0.8, my - mw * 0.1, cx + mw * 0.8, my + mw * 1.3), fill=(255, 110, 140, 255))
    d.rectangle((cx - mw * 1.0, my - mw * 0.6, cx + mw * 1.0, my + mw * 0.25), fill=None)
    B2 = Image.new("RGBA", full, (0, 0, 0, 0)); B2.paste(B, (0, 0), m); d = ImageDraw.Draw(B2)
    d.arc((cx - mw * 2, my - mw * 1.2, cx, my + mw * 0.6), 20, 160, fill=(52, 24, 50, 255), width=5 * K)
    d.arc((cx, my - mw * 1.2, cx + mw * 2, my + mw * 0.6), 20, 160, fill=(52, 24, 50, 255), width=5 * K)
    fx, fy, fr = cx + a * 0.42, cy - b * 0.78, a * 0.15                                                     # цветок сакуры на макушке
    for j in range(5):
        an = -math.pi / 2 + j * 2 * math.pi / 5 + 0.3; px, py = fx + math.cos(an) * fr * 0.9, fy + math.sin(an) * fr * 0.9
        d.ellipse((px - fr * 0.68, py - fr * 0.68, px + fr * 0.68, py + fr * 0.68), fill=(255, 170, 205, 255), outline=(240, 120, 170, 255), width=2 * K)
    for j in range(5):
        an = -math.pi / 2 + j * 2 * math.pi / 5 + 0.3; d.line((fx, fy, fx + math.cos(an) * fr * 0.7, fy + math.sin(an) * fr * 0.7), fill=(235, 100, 150, 255), width=2 * K)
    d.ellipse((fx - fr * 0.28, fy - fr * 0.28, fx + fr * 0.28, fy + fr * 0.28), fill=(255, 214, 120, 255))
    L.alpha_composite(B2)
    return L.resize((S, S), Image.LANCZOS)


def sparkle(im, x, y, r, a=230):
    d = ImageDraw.Draw(im, "RGBA")
    d.polygon([(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y), (x + r * 0.22, y + r * 0.22), (x, y + r), (x - r * 0.22, y + r * 0.22), (x - r, y), (x - r * 0.22, y - r * 0.22)], fill=(255, 240, 250, a))


def avatar_solo():
    S = 1080; bg = base_bg(1920, 1080).crop((840, 0, 1920, 1080)); bg.alpha_composite(Image.new("RGBA", (S, S), (0, 0, 0, 60)))
    c, R = (S // 2, S // 2 + 10), 400
    glass(bg, c, R, 140)
    hal = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(hal).ellipse((c[0] - R - 30, c[1] - R - 30, c[0] + R + 30, c[1] + R + 30), outline=(255, 90, 200, 200), width=40)
    bg.alpha_composite(hal.filter(ImageFilter.GaussianBlur(30)))
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); grad_field(lay, c[0], c[1], R, r=10)
    mk = Image.new("L", (S, S), 0); ImageDraw.Draw(mk).rectangle((0, c[1] + 210, S, S), fill=255)
    lay.putalpha(ImageChops.multiply(lay.getchannel("A"), mk.filter(ImageFilter.GaussianBlur(6)))); bg.alpha_composite(lay)
    glow(bg, c[0], c[1] + 20, 330, col=(255, 225, 240), a=110)
    bg.alpha_composite(cute_mochi(S, c[0], c[1] + 30, 260, 225))
    for x, y, r in ((c[0] - 300, c[1] - 200, 26), (c[0] + 290, c[1] - 120, 18), (c[0] - 250, c[1] + 40, 12), (c[0] + 230, c[1] - 260, 12)): sparkle(bg, x, y, r)
    hearts(bg, [(c[0] + 250, c[1] - 250, 30)])
    our_ring(bg, c[0], c[1], R)
    bg.convert("RGB").save(f"{OUT}/ava.png")
    p = bg.convert("RGB").resize((400, 400), Image.LANCZOS); m2 = Image.new("L", (400, 400), 0); ImageDraw.Draw(m2).ellipse((0, 0, 399, 399), fill=255)
    pv = Image.new("RGB", (400, 400), (18, 18, 18)); pv.paste(p, (0, 0), m2); pv.save(f"{OUT}/ava_preview_circle.png")


if __name__ == "__main__":
    import os; os.makedirs(OUT, exist_ok=True); avatar_solo(); print("ok")
