#!/usr/bin/env python3
"""Брендинг TikTok/Instagram в стиле лонга s2d02: ночная сакура, сёгун, лиана-круг, пара моти (бабочка + бантик).
ava.png — 1080×1080 (сеть обрезает в круг). grid_1..3.jpg — баннер-триптих для сетки Instagram (3 × 1080×1440)."""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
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


if __name__ == "__main__":
    import os; os.makedirs(OUT, exist_ok=True); avatar(); grid(); print("ok")
