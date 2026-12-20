"""Силуэт сёгуна для фона «Ночной сад»: стоит в анфас, обе руки на рукояти катаны (клинок в землю),
шлем-кабуто с рогами-кувагата и сикоро, наплечники-содэ, доспех, юбка-кусадзури, хакама, знамя за спиной.
Тёмная заливка, тонкие внутренние линии доспеха, контровой лунный свет сверху-слева и мягкое свечение позади."""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter


def shogun_layer(W, H, cx=1700, foot=1085, s=0.64, body=(8, 10, 20), detail=(30, 28, 52), rim=(255, 185, 210), halo=(190, 185, 255)):
    K = 2
    M = Image.new("L", (W * K, H * K), 0); g = ImageDraw.Draw(M)              # силуэт
    D = Image.new("L", (W * K, H * K), 0); gd = ImageDraw.Draw(D)             # внутренние линии
    def P(pts): return [((cx + x * s) * K, (foot - y * s) * K) for x, y in pts]
    def poly(pts, dr=g, f=255): dr.polygon(P(pts), fill=f)
    def ell(x, y, rx, ry, dr=g, f=255): a = P([(x - rx, y + ry), (x + rx, y - ry)]); dr.ellipse((a[0][0], a[0][1], a[1][0], a[1][1]), fill=f)
    def line(pts, w, dr=gd, f=255): dr.line(P(pts), fill=f, width=int(w * s * K), joint="curve")
    # знамя-сасимоно
    poly([(-92, 520), (-84, 520), (-96, 900), (-104, 900)])
    flag = [(-104, 890)] + [(-104 - 105 * u, 890 - 8 * math.sin(u * 3)) for u in np.linspace(0, 1, 10)] + [(-209 + 4 * math.sin(v * 5), 890 - 190 * v) for v in np.linspace(0, 1, 8)] + [(-104, 700)]
    poly(flag); ell(-156, 800, 30, 30, dr=gd)                                   # мон-герб на знамени
    # хакама и ступни
    poly([(-125, 0), (-10, 0), (-20, 240), (-100, 240)]); poly([(125, 0), (10, 0), (20, 240), (100, 240)])
    ell(-80, 6, 52, 10); ell(80, 6, 52, 10)
    # юбка-кусадзури (3 пластины)
    poly([(-158, 225), (158, 225), (112, 395), (-112, 395)])
    # корпус
    poly([(-108, 385), (108, 385), (124, 470), (118, 565), (-118, 565), (-124, 470)])
    # наплечники
    poly([(-112, 595), (-196, 578), (-222, 452), (-140, 462)]); poly([(112, 595), (196, 578), (222, 452), (140, 462)])
    # руки к рукояти: плечо → локоть → кисти у центра
    for sg in (-1, 1):
        poly([(sg * 128, 545), (sg * 168, 520), (sg * 112, 430), (sg * 60, 468), (sg * 30, 500), (sg * 70, 520)])
    ell(0, 478, 46, 30)                                                        # кисти на рукояти
    poly([(-9, 500), (9, 500), (9, 560), (-9, 560)]); ell(0, 566, 13, 8)        # рукоять над кистями + навершие
    poly([(-150, 540), (150, 540), (118, 600), (-118, 600)])                   # плечевой пояс без «окон»
    # шея, сикоро, шлем, маска
    poly([(-40, 560), (40, 560), (36, 600), (-36, 600)])
    poly([(-118, 592), (118, 592), (78, 650), (-78, 650)])
    ell(0, 655, 70, 52)
    ell(0, 704, 15, 14)                                                        # герб-диск
    for sg in (-1, 1):                                                         # рога-кувагата
        outer = [(sg * (8 + 92 * u + 22 * math.sin(u * math.pi)), 700 + 150 * u - 30 * u * u) for u in np.linspace(0, 1, 16)]
        inner = [(x - sg * 24 * (1 - i / 15) - sg * 4, y - 6) for i, (x, y) in enumerate(outer)]
        poly(outer + inner[::-1])
    # внутренние линии: швы пластин, клинок перед юбкой, края рук, полосы сикоро
    line([(-38, 225), (-30, 395)], 3); line([(38, 225), (30, 395)], 3)
    for y in (420, 455, 490, 525): line([(-110, y), (110, y)], 2.2)
    for y in (610, 628): line([(-100 + (y - 592) * .6, y), (100 - (y - 592) * .6, y)], 2.2)
    for sg in (-1, 1): line([(sg * 200, 560), (sg * 214, 470)], 2.2); line([(sg * 176, 570), (sg * 190, 466)], 2.2)
    line([(0, 452), (0, 12)], 7)                                               # клинок в землю
    ell(0, 452, 30, 7, dr=gd)                                                  # цуба
    m = M.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.4))   # лёгкая глубина резкости
    dm = ImageChops.multiply(D.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6)), m)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(hl).ellipse((cx - 360 * s * 1.4, foot - 1000 * s, cx + 360 * s * 1.4, foot - 200 * s), fill=halo + (46,))
    out.alpha_composite(hl.filter(ImageFilter.GaussianBlur(120)))             # лунное свечение позади
    bd = Image.new("RGBA", (W, H), body + (0,)); bd.putalpha(m); out.alpha_composite(bd)
    dl = Image.new("RGBA", (W, H), detail + (0,)); dl.putalpha(dm); out.alpha_composite(dl)
    sh = ImageChops.offset(m, 3, 4)                                            # контровой свет сверху-слева
    edge = ImageChops.subtract(m, sh).filter(ImageFilter.GaussianBlur(1.3))
    rl = Image.new("RGBA", (W, H), rim + (0,)); rl.putalpha(edge.point(lambda v: int(v * 0.5))); out.alpha_composite(rl)
    return out


if __name__ == "__main__":
    import mochi_style as M
    bg = M._grad(M.BG_IN, M.BG_OUT); bg.alpha_composite(shogun_layer(M.W, M.H))
    bg.convert("RGB").crop((1300, 300, 1920, 1080)).save("/tmp/claude-0/s/436718148641/scratchpad/shogun.jpg", quality=85)
