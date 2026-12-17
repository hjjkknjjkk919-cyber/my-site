"""Обложка «Laser Saw»: две половины. Слева обычная пила застряла (3%), справа лазерная прорезала (100%).
Жёлтые надписи с чёрной обводкой, свечение. python3 thumb_laser.py out.jpg"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import s2d as S
import laser_saw as L

W, H, K = 1280, 720, 2                  # рисуем в 2x, потом уменьшаем
F = S.F_BOLD


def disc(cx, cy, rd, rc, cut=None, k=K):
    """Радужный диск с золотым ядром; cut=(x,y,r) список вырезанных кругов (выемка)."""
    n = int(2 * rd * k); yy, xx = np.mgrid[0:n, 0:n]; rr = np.hypot(xx - n / 2, yy - n / 2) / k
    ang = np.arctan2(yy - n / 2, xx - n / 2)
    t = np.zeros((n, n, 3));
    for i, ph in enumerate((0, 2.1, 4.2)): t[..., i] = 128 + 127 * np.cos(ang + ph)
    t *= (0.8 + 0.2 * np.cos(rr / 6))[..., None]                         # концентрические бороздки
    core = rr < rc; g = (0.75 + 0.25 * np.cos((xx + yy) / n * 6))
    t[core] = np.c_[255 * g[core], 190 * g[core], 50 * g[core]]
    a = (rr < rd).astype(float)
    for (x, y, r) in (cut or []):
        a[np.hypot(xx - (x - cx + rd) * k, yy - (y - cy + rd) * k) < r * k] = 0
    hl = np.exp(-(((xx - n * 0.3) / (n * 0.08)) ** 2 + ((yy - n * 0.22) / (n * 0.04)) ** 2)) * 120   # блик
    t = (t + hl[..., None]).clip(0, 255)
    im = Image.fromarray(np.dstack([t, a * 255]).astype(np.uint8), "RGBA")
    rim = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(rim).ellipse((0, 0, n - 1, n - 1), outline=(255, 255, 255, 220), width=3 * k)
    rim.putalpha(Image.fromarray(np.minimum(np.asarray(rim.getchannel("A")), (a * 255).astype(np.uint8))))
    im.alpha_composite(rim)
    return im, (int((cx - rd) * k), int((cy - rd) * k))


def gray_saw(im, x, y, r, k=K):
    d = ImageDraw.Draw(im); pts = []
    for i in range(36):
        a = i * math.pi / 18; rr = r if i % 2 == 0 else r * 0.84
        pts.append(((x + rr * math.cos(a + (0.08 if i % 2 == 0 else 0))) * k, (y + rr * math.sin(a)) * k))
    d.polygon(pts, fill=(200, 202, 210, 255), outline=(255, 255, 255, 255))
    d.ellipse(((x - r * .7) * k, (y - r * .7) * k, (x + r * .7) * k, (y + r * .7) * k), fill=(150, 152, 162, 255))
    d.ellipse(((x - r * .18) * k, (y - r * .18) * k, (x + r * .18) * k, (y + r * .18) * k), fill=(40, 40, 48, 255))


def text(im, xy, s, size, fill=(255, 214, 10), anchor="mm", glow=(255, 196, 40)):
    f = ImageFont.truetype(F, size * K); x, y = xy[0] * K, xy[1] * K
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((x, y), s, font=f, anchor=anchor, fill=glow + (170,), stroke_width=6 * K, stroke_fill=glow + (170,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(12 * K)))
    ImageDraw.Draw(im).text((x, y), s, font=f, anchor=anchor, fill=fill + (255,), stroke_width=6 * K, stroke_fill=(0, 0, 0, 255))


def make(out):
    im = Image.new("RGBA", (W * K, H * K), (11, 12, 22, 255))
    vg = Image.new("L", (W * K, H * K), 0); ImageDraw.Draw(vg).ellipse((-200 * K, -150 * K, (W + 200) * K, (H + 150) * K), fill=255)
    im.paste(Image.new("RGBA", im.size, (3, 3, 8, 255)), (0, 0), Image.eval(vg.filter(ImageFilter.GaussianBlur(150 * K)), lambda v: 255 - v))
    # слева: целый диск, обычная пила еле поцарапала
    dl, pl = disc(320, 440, 215, 95, cut=[(455, 290, 52)]); im.alpha_composite(dl, pl)
    ImageDraw.Draw(im).line((470 * K, 0, 470 * K, 255 * K), fill=(230, 230, 240, 255), width=3 * K)
    gray_saw(im, 470, 270, 56)
    # справа: от диска остался серп, лазер внутри
    cuts = [(960 + 120 * math.cos(a), 440 + 120 * math.sin(a), 120) for a in np.linspace(-2.6, 1.9, 14)]
    dr, pr = disc(960, 440, 215, 95, cut=cuts + [(960, 440, 140)]); im.alpha_composite(dr, pr)
    sim = L.LaserSaw.__new__(L.LaserSaw); sim.P = np.array([985.0 * K, 400.0 * K]); sim.RS = 105 * K; sim.spin = 0.4
    ImageDraw.Draw(im).line((985 * K, 0, 985 * K, 300 * K), fill=(255, 200, 210, 255), width=4 * K)
    sim.draw_saw(im)
    rng = np.random.default_rng(3); d = ImageDraw.Draw(im)
    for _ in range(90):                                                  # искры и осколки
        a = rng.uniform(0, 2 * np.pi); r0 = rng.uniform(110, 260); x, y = 985 + r0 * math.cos(a), 400 + r0 * math.sin(a)
        c = [(255, 80, 90), (255, 200, 60), (120, 220, 255), (180, 120, 255)][rng.integers(4)]
        d.line((x * K, y * K, (x + 14 * math.cos(a)) * K, (y + 14 * math.sin(a)) * K), fill=c + (230,), width=3 * K)
    # раздел: светящаяся жёлтая черта по диагонали
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).line((690 * K, 0, 590 * K, H * K), fill=(255, 214, 10, 255), width=10 * K)
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10 * K))); ImageDraw.Draw(im).line((690 * K, 0, 590 * K, H * K), fill=(255, 240, 160, 255), width=5 * K)
    text(im, (240, 70), "NORMAL SAW", 54, fill=(235, 235, 240), glow=(200, 200, 220))
    text(im, (240, 150), "3%", 92)
    text(im, (1010, 70), "LASER SAW", 62, fill=(255, 214, 10))
    text(im, (1085, 640), "100%", 104)
    im.convert("RGB").resize((W, H), Image.LANCZOS).save(out, quality=92)


if __name__ == "__main__":
    make(sys.argv[1])
