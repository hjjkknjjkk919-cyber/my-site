"""Сёгун для фона «Ночной сад»: стоит справа, привалившись спиной к правому краю кадра (наклон к стене),
развёрнут в 3/4 к кругу. Детальный доспех: кабуто с золотым полумесяцем-маэдатэ, фукигаэси и сикоро,
маска-мэмпо со светящимися глазами, наплечники-содэ и кираса из пластин-кодзанэ с розовой шнуровкой-одоси,
юбка-кусадзури, хакама со складками, наручи. В ближней руке обнажённая катана остриём в землю (блик луны),
на дальнем бедре пустые ножны. Контровой свет слева, тень к стене."""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

LAC, LAC_HI, LAC_LO = (24, 26, 44), (52, 52, 82), (10, 11, 20)              # лак доспеха
ODO, ODO_LO = (196, 86, 128), (112, 44, 76)                                 # шнуровка-одоси (розовая)
GOLD, GOLD_HI = (196, 150, 82), (255, 222, 150)
HAK, HAK_LO = (30, 26, 44), (14, 12, 24)                                    # хакама
STEEL, EDGE = (128, 138, 170), (232, 238, 255)
EYE = (255, 150, 190)


def shogun_layer(W, H, fx=1688, foot=1074, s=1.0, lean=0.15, halo=(190, 185, 255), rim=(255, 190, 215), raw=False):
    K = 2                                         # raw — только фигура, без тени к стене, ореола и контрового (для других сцен)
    L = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c, sn = math.cos(lean), math.sin(lean)

    XF = [None]                                   # локальная подгрупповая трансформация (голова крупнее)

    def T(x, y):                                  # локальные (y вверх, 0 = ступни) → экран, с наклоном к стене
        if XF[0]: x, y = XF[0](x, y)
        x, y = x * s, y * s
        return ((fx + x * c + y * sn) * K, (foot - (-x * sn + y * c)) * K)

    def poly(pts, col, out=None, w=1.5):
        d.polygon([T(*p) for p in pts], fill=col, outline=out, width=int(w * K) if out else 0)

    def line(pts, col, w):
        d.line([T(*p) for p in pts], fill=col, width=max(1, int(w * s * K)), joint="curve")

    def ell(x, y, rx, ry, col, n=28):
        poly([(x + rx * math.cos(a), y + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)], col)

    def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    def plates(q, rows, cols, lace=True):
        """Четырёхугольник q = (лв, пв, пн, лн) из рядов пластин-кодзанэ: светлая кромка, тёмный шов, шнуровка."""
        lt, rt, rb, lb = q
        for i in range(rows):
            t0, t1 = i / rows, (i + 1) / rows
            a, b = lerp(lt, lb, t0), lerp(rt, rb, t0); a2, b2 = lerp(lt, lb, t1), lerp(rt, rb, t1)
            line([lerp(a, a2, 0.08), lerp(b, b2, 0.08)], LAC_HI, 2.0)
            line([lerp(a, a2, 0.96), lerp(b, b2, 0.96)], LAC_LO, 2.2)
            if lace:
                for j in range(cols):
                    u = (j + 0.5) / cols
                    p, p2 = lerp(a, b, u), lerp(a2, b2, u)
                    line([lerp(p, p2, 0.18), lerp(p, p2, 0.82)], ODO if j % 2 == 0 else ODO_LO, 2.4)
        line([lt, rt], GOLD, 2.6)                                              # золотая кромка сверху

    # --- задний план фигуры: ножны, дальняя рука, дальнее содэ, дальняя нога
    poly([(52, 440), (66, 452), (236, 330), (224, 318)], LAC); line([(58, 446), (230, 324)], LAC_HI, 1.4)
    poly([(48, 436), (70, 456), (78, 448), (56, 428)], GOLD)                  # койгути
    poly([(86, 590), (118, 592), (126, 484), (104, 480)], LAC_LO)             # дальнее плечо → локоть
    poly([(104, 488), (128, 486), (118, 404), (96, 404)], LAC_LO); ell(106, 396, 16, 14, LAC_LO)
    poly([(62, 614), (140, 604), (152, 482), (80, 488)], LAC)
    plates([(62, 614), (140, 604), (152, 482), (80, 488)], 6, 5)
    poly([(-4, 322), (96, 330), (142, 12), (14, 12)], HAK)                       # дальняя штанина
    for k in range(3): line([(26 + 26 * k, 318), (32 + 30 * k, 18)], HAK_LO, 2.2)
    ell(84, 8, 50, 11, LAC_LO); line([(40, 14), (104, 14)], (60, 50, 60), 2)

    # --- ближняя нога
    poly([(-104, 332), (-4, 322), (-30, 12), (-176, 12)], HAK)
    for k in range(4): line([(-88 + 24 * k, 326), (-128 + 28 * k, 18)], HAK_LO, 2.2)
    line([(-60, 300), (-84, 120), (-80, 20)], (44, 40, 64), 1.6)               # блик складки
    ell(-112, 8, 54, 11, LAC_LO); line([(-150, 14), (-60, 14)], (60, 50, 60), 2)

    # --- кусадзури (5 пластин веером)
    for x0, sk in ((92, 1), (50, 1), (-110, -1), (-62, -1), (-14, 0)):
        q = [(x0 - 24, 448), (x0 + 24, 448), (x0 + 30 + 14 * sk, 296), (x0 - 30 + 14 * sk, 296)]
        poly(q, LAC, LAC_LO, 1.4); plates(q, 5, 4)

    # --- кираса-до, оби
    torso = [(-72, 438), (66, 438), (104, 604), (-112, 604)]
    poly(torso, LAC); plates(torso, 7, 9)
    line([(-100, 590), (-80, 450)], LAC_HI, 3)                                 # блик по ближнему ребру
    poly([(-84, 430), (76, 430), (78, 452), (-86, 452)], (92, 34, 58)); line([(-84, 441), (76, 441)], (150, 60, 96), 2)
    ell(-2, 520, 20, 20, LAC_LO); ell(-2, 520, 13, 13, GOLD); ell(-2, 520, 6, 6, LAC_LO)   # мон на груди

    # --- шея, мэмпо, шлем (голова крупнее на 35%)
    XF[0] = lambda x, y: (-14 + (x + 14) * 1.35, 606 + (y - 606) * 1.35)
    poly([(-46, 600), (40, 600), (34, 640), (-42, 640)], LAC_LO)
    plates([(-58, 640), (40, 640), (52, 608), (-70, 608)], 2, 6)               # нодова
    for i in range(4):                                                         # сикоро — расходящиеся пластины
        y = 700 - i * 20; w0, w1 = 52 + i * 14, 70 + i * 16
        q = [(-30 - w0 * 0.2, y), (24 + w0, y), (30 + w1, y - 22), (-36 - w1 * 0.25, y - 22)]
        poly(q, LAC, LAC_LO, 1.2); line([lerp(q[3], q[2], 0.0), q[2]], ODO, 2.0); line([q[0], q[1]], LAC_HI, 1.4)
    poly([(-58, 646), (-14, 640), (8, 676), (-30, 690), (-70, 684), (-82, 670), (-68, 660)], (50, 44, 68))   # мэмпо
    line([(-74, 664), (-58, 656), (-40, 660)], (90, 80, 110), 2)               # усы маски
    line([(-62, 650), (-40, 646)], LAC_LO, 3)                                  # рот
    poly([(-84, 668), (-96, 676), (-78, 682)], (50, 44, 68))                   # нос маски
    poly([(-78, 684), (18, 684), (18, 698), (-82, 698)], (6, 6, 12))            # прорезь глаз
    ell(-58, 691, 6, 3.4, EYE); ell(-28, 691, 5, 3, EYE)
    poly([(-70, 698), (58, 700), (52, 740), (20, 760), (-20, 762), (-52, 744)], LAC)   # чаша кабуто
    for k in range(7):
        x = -50 + k * 16; line([(x, 702), (x * 0.7 + 2, 756)], LAC_HI if k % 2 else LAC_LO, 1.6)   # рёбра-судзи
    ell(4, 762, 10, 6, GOLD)                                                   # тэхэн
    poly([(-96, 696), (60, 700), (60, 708), (-88, 708)], LAC_LO); line([(-96, 702), (60, 704)], GOLD, 2)   # козырёк
    poly([(-72, 708), (-106, 724), (-112, 690), (-80, 684)], LAC, GOLD, 1.4)  # фукигаэси ближнее
    poly([(54, 708), (84, 722), (90, 690), (58, 684)], LAC_LO)
    cy, R, cy2, r = 806, 84, 824, 79                                          # маэдатэ — золотой полумесяц
    oa = np.linspace(math.pi + 0.32, 2 * math.pi - 0.32, 26)
    outer = [(-10 + R * math.cos(a), cy + R * math.sin(a)) for a in oa]
    inner = [(-10 + r * math.cos(a), cy2 + r * math.sin(a)) for a in oa[::-1]]
    poly(outer + inner, GOLD); line(outer[3:14], GOLD_HI, 2.2)
    XF[0] = None

    # --- содэ ближнее поверх плеча, ближняя рука с катаной
    hx, hy = -152, 402                                                         # кисть на рукояти
    poly([(-84, 594), (-112, 600), (-136, 484), (-112, 476)], LAC_LO)         # плечо → локоть
    poly([(-110, 492), (-144, 480), (-170, 404), (-136, 396)], (40, 40, 64))   # предплечье-котэ
    for k in range(5): line([(-116 - 6 * k, 482 - 16 * k), (-142 - 6 * k, 474 - 16 * k)], (78, 78, 112), 1.6)
    line([(-126, 488), (-154, 400)], GOLD, 1.6); ell(-128, 486, 16, 11, GOLD)   # шина и налокотник
    q = [(-60, 616), (-160, 604), (-176, 466), (-82, 478)]
    poly(q, LAC, LAC_LO, 1.4); plates(q, 6, 6)
    tip = (-344, 14); ux, uy = tip[0] - hx, tip[1] - hy; ln = math.hypot(ux, uy); ux, uy = ux / ln, uy / ln
    nx, ny = -uy, ux                                                           # нормаль (спинка клинка)
    ell(hx, hy, 22, 19, (30, 30, 50))                                          # ладонь (сзади)
    pm = (hx - ux * 52, hy - uy * 52); tb = (hx + ux * 24, hy + uy * 24)
    line([pm, tb], (40, 14, 28), 10); line([pm, lerp(pm, tb, 0.15)], GOLD, 10)  # рукоять + каширa
    for k in range(5):                                                         # обмотка-ито ромбами
        p = lerp(pm, tb, 0.2 + k * 0.15); line([(p[0] - nx * 5 - ux * 4, p[1] - ny * 5 - uy * 4), (p[0] + nx * 5 + ux * 4, p[1] + ny * 5 + uy * 4)], ODO, 1.4)
    ell(tb[0], tb[1], 15, 15, GOLD); ell(tb[0], tb[1], 9, 9, LAC_LO)           # цуба
    bl = [(tb[0] + ux * ln * f + nx * (6 * math.sin(math.pi * f) + 5.5 * (1 - f)), tb[1] + uy * ln * f + ny * (6 * math.sin(math.pi * f) + 5.5 * (1 - f))) for f in np.linspace(0, 0.94, 18)]
    be = [(tb[0] + ux * ln * f + nx * (6 * math.sin(math.pi * f) - 4 * (1 - f)), tb[1] + uy * ln * f + ny * (6 * math.sin(math.pi * f) - 4 * (1 - f))) for f in np.linspace(0.94, 0, 18)]
    poly(bl + [tip] + be, STEEL); line(be[::-1] + [tip], EDGE, 1.6)            # клинок + режущая кромка
    line([lerp(bl[2], be[-3], 0.5), lerp(bl[12], be[-13], 0.5)], (190, 200, 230), 1.2)   # хамон
    for k in range(4):                                                         # фаланги спереди (сэндвич-хват)
        p = lerp((hx - ux * 14, hy - uy * 14), (hx + ux * 14, hy + uy * 14), k / 3)
        ell(p[0] - nx * 8, p[1] - ny * 8, 11, 8.5, (44, 42, 66))
    ell(hx + nx * 14, hy + ny * 14, 10, 7, (44, 42, 66))                        # большой палец сбоку

    lay = L.resize((W, H), Image.LANCZOS)
    if raw: return lay
    a = np.array(lay.getchannel("A")); m = Image.fromarray(a)
    # тень к стене: чем правее, тем темнее
    xx = np.arange(W)[None, :]; ramp = np.clip((xx - (fx - 160)) / 300.0, 0, 1) * 0.55
    rgb = np.array(lay)[..., :3].astype(float) * (1 - ramp[..., None]); lay = Image.fromarray(np.dstack([rgb.astype(np.uint8), a]))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(hl).ellipse((fx - 420 * s, foot - 980 * s, fx + 260 * s, foot - 300 * s), fill=halo + (40,))
    out.alpha_composite(hl.filter(ImageFilter.GaussianBlur(120)))             # лунное свечение позади
    out.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.5)))
    edge = ImageChops.subtract(m, ImageChops.offset(m, 3, 3)).filter(ImageFilter.GaussianBlur(1.2))   # контровой свет слева-сверху
    rl = Image.new("RGBA", (W, H), rim + (0,)); rl.putalpha(edge.point(lambda v: int(v * 0.6))); out.alpha_composite(rl)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)       # блик луны на клинке + свечение глаз
    bx, by = T(-300, 104); g.ellipse((bx / K - 3, by / K - 3, bx / K + 3, by / K + 3), fill=(255, 255, 255, 230))
    for L2 in (16, 9): g.line([(bx / K - L2, by / K), (bx / K + L2, by / K)], fill=(255, 245, 255, 150), width=1); g.line([(bx / K, by / K - L2), (bx / K, by / K + L2)], fill=(255, 245, 255, 150), width=1)
    XF[0] = lambda x, y: (-14 + (x + 14) * 1.35, 606 + (y - 606) * 1.35)
    for ex, ey in ((-58, 691), (-28, 691)):
        px, py = T(ex, ey); g.ellipse((px / K - 9, py / K - 6, px / K + 9, py / K + 6), fill=EYE + (70,))
    out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(2))); out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(0.4)))
    return out


if __name__ == "__main__":
    import mochi_style as M
    bg = M._grad(M.BG_IN, M.BG_OUT); bg.alpha_composite(shogun_layer(M.W, M.H))
    bg.convert("RGB").crop((1240, 160, 1920, 1080)).save("/tmp/claude-0/s/436718148641/scratchpad/shogun.jpg", quality=88)
