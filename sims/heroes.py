"""Герои фона для каждой гаммы (вместо сёгуна): стоят справа, привалившись спиной к правому краю кадра (наклон к стене),
развёрнуты в 3/4 к кругу. Стиль как у сёгуна: приглушённые ночные цвета, тень к стене, контровой свет, мягкое свечение позади.
dawn — девочка в кимоно с бумажным зонтиком-вагаса; spring — мальчик в хаппи запускает воздушного змея;
sunset — девочка в юкате с бумажным фонариком-тётин; autumn — парень в худи с шарфом и кленовой веткой на плече;
winter — бабушка с шалью и дедушка с тростью под снегом; stars — созвездие двух моти, держащихся за руки.
Правила рига: ноги целые, локти сгибаются вперёд, предмет в руке — между ладонью (сзади) и пальцами (спереди),
пальцы — один контур, большой палец сбоку."""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

SKIN, SKIN_LO = (226, 194, 186), (178, 142, 140)
HAIR, HAIR_HI = (30, 24, 40), (70, 58, 90)
DK = (40, 26, 40)


class Fig:
    """Холст героя: локальные координаты (y вверх, 0 = ступни), наклон к стене, 2× сглаживание."""
    K = 2

    def __init__(self, W, H, fx=1690, foot=1074, s=1.0, lean=0.15):
        self.W, self.H, self.fx, self.foot, self.s = W, H, fx, foot, s
        self.c, self.sn = math.cos(lean), math.sin(lean)
        self.L = Image.new("RGBA", (W * self.K, H * self.K), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.L)
        self.glows = []                                                    # (x, y, r, цвет) — тёплый свет предметов

    def T(self, x, y):
        x, y = x * self.s, y * self.s
        return ((self.fx + x * self.c + y * self.sn) * self.K, (self.foot - (-x * self.sn + y * self.c)) * self.K)

    def poly(self, pts, col, out=None, w=1.5):
        self.d.polygon([self.T(*p) for p in pts], fill=col, outline=out, width=int(w * self.K) if out else 0)

    def line(self, pts, col, w):
        self.d.line([self.T(*p) for p in pts], fill=col, width=max(1, int(w * self.s * self.K)), joint="curve")

    def ell(self, x, y, rx, ry, col, n=32, a0=0.0):
        self.poly([(x + rx * math.cos(a), y + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False) + a0], col)

    def arc(self, x, y, rx, ry, a0, a1, col, w, n=16):
        self.line([(x + rx * math.cos(a), y + ry * math.sin(a)) for a in np.linspace(a0, a1, n)], col, w)

    def finish(self, halo=(190, 185, 255), rim=(255, 196, 220), dim=0.78, shade=0.5, tint=(1.0, 1.0, 1.0)):
        W, H = self.W, self.H
        lay = self.L.resize((W, H), Image.LANCZOS); a = np.array(lay.getchannel("A"))
        xx = np.arange(W)[None, :]; ramp = np.clip((xx - (self.fx - 160)) / 300.0, 0, 1) * shade     # тень к стене
        rgb = np.array(lay)[..., :3].astype(float) * dim * np.array(tint) * (1 - ramp[..., None])
        lay = Image.fromarray(np.dstack([rgb.astype(np.uint8), a])); m = Image.fromarray(a)
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(hl).ellipse((self.fx - 420, self.foot - 980, self.fx + 260, self.foot - 300), fill=halo + (40,))
        out.alpha_composite(hl.filter(ImageFilter.GaussianBlur(120)))
        out.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.5)))
        edge = ImageChops.subtract(m, ImageChops.offset(m, 3, 3)).filter(ImageFilter.GaussianBlur(1.2))
        rl = Image.new("RGBA", (W, H), rim + (0,)); rl.putalpha(edge.point(lambda v: int(v * 0.6))); out.alpha_composite(rl)
        if self.glows:
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
            for x, y, r, col in self.glows:
                px, py = self.T(x, y); px, py = px / self.K, py / self.K; g.ellipse((px - r, py - r, px + r, py + r), fill=col + (110,))
            out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)))
        return out

    # ---------- части тела ----------
    def feet(self, sock=(230, 226, 236), sole=(70, 46, 40), xs=(-40, 34), shoe="geta"):
        for x in xs:
            self.poly([(x - 12, 14), (x + 12, 14), (x + 11, 78), (x - 11, 78)], sock)            # лодыжка — нога целая до подола
            if shoe == "geta":
                self.poly([(x - 34, 16), (x + 26, 16), (x + 26, 24), (x - 34, 24)], sole); self.poly([(x - 28, 0), (x - 20, 0), (x - 20, 16), (x - 28, 16)], sole)
                self.poly([(x + 10, 0), (x + 18, 0), (x + 18, 16), (x + 10, 16)], sole); self.ell(x - 10, 26, 22, 10, sock)
            else:                                                                                 # кеды/ботинки
                self.ell(x - 10, 12, 32, 13, sole); self.poly([(x - 40, 2), (x + 22, 2), (x + 22, 8), (x - 40, 8)], (230, 226, 236))

    def head(self, x, y, r, hair="girl", hair_col=HAIR, face="smile", extra=None):
        """Голова в 3/4 к кругу (влево): волосы сзади → лицо → чёлка; глаза, румянец, рот."""
        if hair == "girl_long":                                                          # длинные волосы за спиной
            self.poly([(x - r * .2, y + r * .9), (x + r * 1.1, y + r * .4), (x + r * 1.25, y - r * 3.2), (x + r * .1, y - r * 3.0), (x - r * .4, y)], hair_col)
        if hair == "grandma":
            self.ell(x + r * .75, y + r * .95, r * .42, r * .36, hair_col)                # пучок
        self.ell(x, y, r, r * 1.04, SKIN)                                                 # лицо
        self.ell(x + r * .72, y - r * .05, r * .2, r * .26, SKIN_LO)                     # ухо
        if hair in ("girl", "girl_long", "girl_pony"):
            self.poly([(x - r * 1.02, y + r * .1), (x - r * .7, y + r * .9), (x + r * .2, y + r * 1.18), (x + r * 1.06, y + r * .7), (x + r * 1.1, y - r * .4),
                       (x + r * .78, y - r * .2), (x + r * .6, y + r * .55), (x - r * .05, y + r * .5), (x - r * .55, y + r * .62), (x - r * .9, y - r * .1)], hair_col)
            self.arc(x + r * .1, y + r * .35, r * .8, r * .6, 0.4, 2.4, HAIR_HI, 2.2)
            if hair == "girl":                                                            # пучок + шпилька-канзаси с цветком
                self.ell(x + r * .5, y + r * 1.25, r * .42, r * .36, hair_col); self.line([(x + r * .1, y + r * 1.5), (x + r * 1.1, y + r * 1.1)], (220, 190, 120), 3)
                for k in range(5):
                    a = k * 2 * math.pi / 5; self.ell(x + r * 1.05 + math.cos(a) * 9, y + r * 1.12 + math.sin(a) * 9, 8, 8, (255, 170, 205))
                self.ell(x + r * 1.05, y + r * 1.12, 5, 5, (255, 220, 120))
            if hair == "girl_pony":                                                       # хвостик сзади
                self.poly([(x + r * .9, y + r * .6), (x + r * 1.7, y + r * .3), (x + r * 1.9, y - r * 1.2), (x + r * 1.3, y - r * .4), (x + r * .95, y + r * .1)], hair_col)
                self.ell(x + r * .95, y + r * .45, r * .14, r * .14, (255, 120, 90))
        elif hair == "boy":
            pts = [(x - r * 1.0, y + r * .15)]
            for k in range(9):
                a = math.pi * (0.95 - k * 0.11); rr = r * (1.22 if k % 2 else 1.06); pts.append((x + rr * math.cos(a) * 1.04, y + r * .05 + rr * math.sin(a)))
            pts += [(x + r * 1.06, y - r * .3), (x + r * .7, y + r * .3), (x + r * .1, y + r * .45), (x - r * .5, y + r * .5), (x - r * .95, y - r * .05)]
            self.poly(pts, hair_col); self.arc(x, y + r * .3, r * .8, r * .55, 0.5, 2.3, HAIR_HI, 2.2)
        elif hair == "grandma":
            self.poly([(x - r * .98, y + r * .15), (x - r * .5, y + r * .9), (x + r * .3, y + r * 1.08), (x + r * 1.04, y + r * .6), (x + r * 1.06, y - r * .2),
                       (x + r * .7, y + r * .35), (x - r * .1, y + r * .55), (x - r * .9, y + r * .05)], hair_col)
        # лицо смотрит влево (к кругу)
        ex1, ex2, ey = x - r * .62, x - r * .1, y - r * .05
        if face == "smile":                                                               # ^^ закрытые счастливые глаза
            for ex in (ex1, ex2): self.arc(ex, ey - r * .02, r * .15, r * .13, math.pi * .15, math.pi * .85, DK, 3)
        elif face == "wonder":                                                            # открытые глаза с бликом
            for ex in (ex1, ex2):
                self.ell(ex, ey, r * .1, r * .14, DK); self.ell(ex - r * .03, ey + r * .05, r * .035, r * .045, (255, 255, 255))
        elif face == "old":                                                               # морщинки-улыбки
            for ex in (ex1, ex2): self.arc(ex, ey, r * .14, r * .1, math.pi * .2, math.pi * .8, DK, 2.6); self.line([(ex + r * .14, ey - r * .02), (ex + r * .22, ey - r * .08)], SKIN_LO, 1.6)
        for ex in (ex1 - r * .08, ex2 + r * .12): self.ell(ex, ey - r * .3, r * .15, r * .08, (240, 150, 160))   # румянец
        self.arc(x - r * .4, y - r * .42, r * .12, r * .08, math.pi * 1.15, math.pi * 1.85, (130, 60, 70), 2.6)   # рот-улыбка
        if extra: extra(x, y, r)

    def hand_grip(self, hx, hy, ux, uy, item_fn, skin=SKIN, r=15):
        """Сэндвич-хват: ладонь (сзади) → предмет → пальцы одним контуром (спереди) + большой палец сбоку.
        (ux, uy) — направление предмета через кулак."""
        nx, ny = -uy, ux
        self.ell(hx, hy, r, r * .9, skin)                                                   # ладонь
        item_fn()
        f = []                                                                               # пальцы — единый контур-валик поперёк предмета
        for t in np.linspace(-1, 1, 12): f.append((hx + ux * r * .7 * t - nx * r * .55, hy + uy * r * .7 * t - ny * r * .55))
        for t in np.linspace(1, -1, 12): f.append((hx + ux * r * .62 * t - nx * r * 1.05 - ux * 0, hy + uy * r * .62 * t - ny * r * 1.05))
        self.poly(f, skin, SKIN_LO, 1.0)
        for t in (-0.33, 0.33): self.line([(hx + ux * r * .62 * t - nx * r * .6, hy + uy * r * .62 * t - ny * r * .6), (hx + ux * r * .62 * t - nx * r * .98, hy + uy * r * .62 * t - ny * r * .98)], SKIN_LO, 1.2)
        self.ell(hx + nx * r * .7 + ux * r * .5, hy + ny * r * .7 + uy * r * .5, r * .42, r * .3, skin)   # большой палец сбоку

    def kimono(self, col, lo, obi, obi_lo, collar=(236, 230, 240), hem=70, top=540, wide=1.0, pattern=None):
        w = wide
        self.poly([(-92 * w, hem), (86 * w, hem), (72 * w, 380), (66 * w, top - 20), (-62 * w, top), (-86 * w, 380)], col)
        self.poly([(-92 * w, hem), (86 * w, hem), (84 * w, hem + 18), (-90 * w, hem + 18)], lo)
        for k in range(3): self.line([(-50 + 34 * k, hem + 20), (-40 + 30 * k, 360)], lo, 2.2)
        self.line([(-10, hem + 8), (-4, 370)], lo, 2.6)                                    # запах
        if pattern: pattern()
        self.poly([(-84 * w, 368), (76 * w, 370), (72 * w, 432), (-82 * w, 430)], obi)     # оби
        self.line([(-82 * w, 400), (74 * w, 402)], obi_lo, 3)
        self.poly([(72 * w, 380), (118 * w, 352), (124 * w, 446), (72 * w, 424)], obi_lo)    # бант оби сзади
        self.poly([(-30, top), (2, 470), (30, top - 6), (20, top - 6), (2, 486), (-20, top)], collar)
        self.poly([(-14, top), (14, top - 4), (12, top + 40), (-12, top + 40)], SKIN)     # шея


def maple_leaf(f, x, y, r, rot, col):
    """Кленовый лист: 5 зубчатых лопастей (центральная длиннее), черенок и прожилки."""
    lobes = ((90, 1.0), (40, .82), (140, .82), (-8, .55), (188, .55))
    for ang, ln in lobes:
        a = math.radians(ang + rot); L = r * ln; w = math.radians(22)
        tip = (x + L * math.cos(a), y + L * math.sin(a))
        sl = (x + L * .62 * math.cos(a - w), y + L * .62 * math.sin(a - w)); sr = (x + L * .62 * math.cos(a + w), y + L * .62 * math.sin(a + w))
        tl = (x + L * .82 * math.cos(a - w * .55), y + L * .82 * math.sin(a - w * .55)); tr = (x + L * .82 * math.cos(a + w * .55), y + L * .82 * math.sin(a + w * .55))
        f.poly([(x, y), sl, tl, (x + L * .78 * math.cos(a - .05), y + L * .78 * math.sin(a - .05)), tip,
                (x + L * .78 * math.cos(a + .05), y + L * .78 * math.sin(a + .05)), tr, sr], col)
        f.line([(x, y), tip], tuple(int(c * .7) for c in col), 1.2)
    a = math.radians(rot - 90); f.line([(x, y), (x + r * .45 * math.cos(a), y + r * .45 * math.sin(a))], (110, 60, 40), 2)


# ======================= герои =======================
def girl_umbrella(W, H):
    """Рассвет: девочка в сиреневом кимоно с бумажным зонтиком-вагаса над головой."""
    f = Fig(W, H, s=1.08)
    KIM, KIM_LO, OBI, OBI_LO = (120, 86, 150), (82, 56, 110), (230, 120, 160), (160, 70, 110)
    f.feet()
    f.poly([(50, 520), (102, 500), (112, 300), (62, 310)], KIM_LO)                         # дальний рукав висит
    f.kimono(KIM, KIM_LO, OBI, OBI_LO, pattern=lambda: [f.ell(-40 + 40 * (k % 3), 140 + 70 * (k // 3), 9, 9, (230, 180, 220)) for k in range(9)])
    f.head(-4, 628, 64, hair="girl")
    # зонтик: древко из кулака вверх-влево, купол над головой
    hx, hy = -76, 470; top = (-140, 850); ux, uy = top[0] - hx, top[1] - hy; L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
    f.poly([(-40, 530), (-60, 540), (-92, 470), (-70, 456)], KIM)                          # предплечье (локоть вперёд-вниз)
    f.poly([(-30, 536), (-64, 548), (-100, 452), (-58, 440)], KIM_LO)                      # рукав-фурисодэ
    def stick():
        f.line([(hx - ux * 40, hy - uy * 40), top], (120, 80, 60), 6)
    f.hand_grip(hx, hy, ux, uy, stick)
    cx, cy = top; R = 225; tilt = math.atan2(uy, ux) - math.pi / 2
    def P(a, rr, h=0.0):                                                                    # купол: эллипс в плоскости, наклон по древку
        x0, y0 = rr * math.cos(a), rr * 0.32 * math.sin(a) + h
        return (cx + x0 * math.cos(tilt) - y0 * math.sin(tilt), cy + x0 * math.sin(tilt) + y0 * math.cos(tilt))
    rim = [P(a, R, -60) for a in np.linspace(math.pi, 2 * math.pi, 24)]
    dome = rim + [P(a, R * 0.2, 40) for a in np.linspace(2 * math.pi, math.pi, 10)]
    f.poly(dome, (220, 90, 130));
    for k in range(9): a = math.pi + k * math.pi / 8; f.line([P(a, R, -60), (cx, cy + 40)], (250, 200, 215), 2)   # спицы
    f.line(rim, (255, 220, 230), 3)
    for k in range(4): a = math.pi * (1.2 + k * 0.2); f.ell(*P(a, R * 0.62, -20), 16, 7, (255, 200, 222))           # цветы на бумаге
    f.ell(cx, cy + 40, 9, 9, (240, 200, 150))
    return f.finish(halo=(220, 170, 255))


def boy_kite(W, H):
    """Мятная ночь: мальчик в хаппи держит леер воздушного змея, змей с хвостом-бантиками в небе слева вверху."""
    f = Fig(W, H, s=0.95)
    JK, JK_LO, PANTS = (54, 120, 118), (30, 80, 80), (40, 40, 64)
    f.feet(sock=(220, 220, 230), sole=(200, 90, 80), xs=(-38, 34), shoe="kicks")
    f.poly([(-62, 300), (-8, 300), (-22, 18), (-58, 18)], PANTS); f.poly([(6, 300), (62, 300), (54, 18), (16, 18)], PANTS)   # ноги целые
    f.poly([(-80, 290), (76, 290), (70, 560), (-70, 570)], JK); f.line([(-6, 296), (0, 560)], JK_LO, 3)                     # хаппи
    for k in range(4): f.line([(-70, 320 + 60 * k), (-30, 340 + 60 * k)], (240, 240, 240), 2.5)                            # узор-волны
    f.poly([(-82, 290), (78, 290), (78, 312), (-82, 312)], JK_LO)
    f.poly([(-30, 566), (-2, 500), (26, 560), (14, 560), (-2, 518), (-18, 566)], (236, 236, 240))
    f.poly([(-12, 566), (12, 562), (10, 600), (-10, 600)], SKIN)
    f.poly([(56, 550), (92, 540), (96, 400), (66, 400)], JK_LO); f.ell(80, 392, 14, 13, SKIN)                              # дальняя рука опущена
    f.head(-4, 668, 68, hair="boy", face="wonder")
    hx, hy = -118, 560                                                                                                    # ближняя рука вперёд-вверх (локоть вперёд)
    f.poly([(-40, 556), (-60, 574), (-104, 548), (-90, 530)], JK)
    kite = (-430, 1000); ux, uy = kite[0] - hx, kite[1] - hy; L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
    def string():
        pts = [(hx + (kite[0] - hx) * t, hy + (kite[1] - hy) * t - 60 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 20)]
        f.line(pts, (240, 236, 220), 1.6)
    f.hand_grip(hx, hy, ux, uy, string)
    kx, ky = kite; ks = 70
    f.poly([(kx, ky + ks * 1.3), (kx + ks, ky), (kx, ky - ks * 1.5), (kx - ks, ky)], (240, 200, 90))
    f.poly([(kx, ky + ks * 1.3), (kx + ks, ky), (kx, ky)], (230, 110, 120)); f.poly([(kx, ky - ks * 1.5), (kx - ks, ky), (kx, ky)], (230, 110, 120))
    f.line([(kx, ky + ks * 1.3), (kx, ky - ks * 1.5)], (120, 80, 60), 2); f.line([(kx - ks, ky), (kx + ks, ky)], (120, 80, 60), 2)
    tail = [(kx + 30 * math.sin(t * 2.4), ky - ks * 1.5 - 60 * t) for t in np.linspace(0, 3.2, 20)]
    f.line(tail, (240, 236, 220), 1.6)
    for k in (5, 10, 15): x, y = tail[k]; f.poly([(x - 12, y + 7), (x, y), (x - 12, y - 7)], (255, 150, 190)); f.poly([(x + 12, y + 7), (x, y), (x + 12, y - 7)], (255, 150, 190))
    return f.finish(halo=(160, 240, 220), rim=(200, 255, 230))


def girl_lantern(W, H):
    """Закат: девочка в оранжевой юкате с бумажным фонариком на палочке — тёплый свет."""
    f = Fig(W, H, s=1.0)
    KIM, KIM_LO, OBI, OBI_LO = (196, 104, 70), (140, 66, 46), (250, 210, 120), (190, 140, 70)
    f.feet()
    f.poly([(50, 520), (98, 506), (106, 320), (60, 326)], KIM_LO)
    f.kimono(KIM, KIM_LO, OBI, OBI_LO, pattern=lambda: [f.line([(-70 + 30 * k, 120 + 40 * (k % 2)), (-60 + 30 * k, 200 + 40 * (k % 2))], (250, 190, 150), 3) for k in range(5)])
    f.head(-4, 628, 64, hair="girl_pony", face="smile")
    hx, hy = -108, 420                                                                    # рука с фонариком опущена вперёд (локоть вперёд)
    f.poly([(-40, 530), (-62, 540), (-104, 430), (-84, 414)], KIM); f.poly([(-30, 536), (-66, 548), (-110, 452), (-76, 430)], KIM_LO)
    lx, ly = -240, 330; ux, uy = lx - hx, ly + 70 - hy; L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
    def stick(): f.line([(hx - ux * 20, hy - uy * 20), (lx, ly + 70)], (110, 70, 50), 5)
    f.hand_grip(hx, hy, ux, uy, stick)
    f.line([(lx, ly + 70), (lx, ly + 50)], (60, 40, 40), 2)
    f.poly([(lx - 30, ly + 50), (lx + 30, ly + 50), (lx + 30, ly + 42), (lx - 30, ly + 42)], (60, 40, 40))
    f.ell(lx, ly, 46, 52, (255, 150, 90)); f.ell(lx - 8, ly + 6, 30, 36, (255, 205, 140))
    for k in range(5): f.arc(lx, ly, 46, 52 - k * 0, math.pi * .5, math.pi * 1.5, (220, 110, 70), 1.4) if k == 0 else f.line([(lx - 44, ly - 40 + 20 * k), (lx + 44, ly - 40 + 20 * k)], (230, 130, 80), 1.4)
    f.poly([(lx - 30, ly - 52), (lx + 30, ly - 52), (lx + 30, ly - 60), (lx - 30, ly - 60)], (60, 40, 40))
    f.line([(lx, ly - 60), (lx - 4, ly - 90)], (255, 120, 120), 3)
    f.glows.append((lx, ly, 150, (255, 170, 90)))
    return f.finish(halo=(255, 170, 120), rim=(255, 200, 160), dim=1.0, shade=0.26, tint=(1.0, 0.88, 0.80))   # тёплый свет заката и фонарика


def boy_maple(W, H):
    """Бордо: парень в худи с длинным шарфом, кленовая ветка с красными листьями на плече."""
    f = Fig(W, H, s=1.06)
    HD, HD_LO, PANTS, SCF = (70, 56, 80), (44, 34, 54), (36, 34, 52), (196, 60, 70)
    f.feet(sock=(210, 210, 220), sole=(80, 60, 50), xs=(-40, 36), shoe="kicks")
    f.poly([(-66, 330), (-6, 330), (-24, 18), (-62, 18)], PANTS); f.poly([(4, 330), (64, 330), (56, 18), (16, 18)], PANTS)
    f.poly([(-84, 320), (80, 320), (74, 570), (-74, 580)], HD)
    f.poly([(-84, 320), (80, 320), (80, 344), (-84, 344)], HD_LO); f.poly([(-50, 380), (40, 380), (34, 440), (-44, 440)], HD_LO)   # карман
    f.poly([(58, 556), (94, 544), (100, 380), (68, 380)], HD_LO); f.ell(84, 372, 15, 14, SKIN)
    f.poly([(-12, 576), (12, 572), (10, 610), (-10, 610)], SKIN)
    f.head(-4, 676, 66, hair="boy", face="smile")
    f.poly([(-56, 600), (54, 600), (60, 560), (-64, 560)], SCF)                                                 # шарф
    f.poly([(30, 570), (64, 560), (80, 400), (50, 404)], SCF); for_ = [f.line([(54, 420 + 10 * k), (78, 418 + 10 * k)], (240, 140, 140), 2) for k in range(3)]
    # ветка в руке: кулак у пояса спереди, ветка уходит вперёд-вверх мимо лица (к кругу)
    hx, hy = -92, 470; tipb = (-300, 920); ux, uy = tipb[0] - hx, tipb[1] - hy; L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
    f.poly([(-40, 560), (-66, 570), (-98, 482), (-74, 466)], HD)                         # локоть вперёд-вниз
    leaves = []
    def branch():
        f.line([(hx - ux * 40, hy - uy * 40), tipb], (90, 56, 44), 7)
        for t, sd in ((0.3, 1), (0.5, -1), (0.7, 1), (0.88, -1)):
            bx, by = hx + (tipb[0] - hx) * t, hy + (tipb[1] - hy) * t; ex, ey = bx + sd * 62, by + 40 + 10 * sd
            f.line([(bx, by), (ex, ey)], (90, 56, 44), 3); leaves.append((ex, ey, sd * 25))
        leaves.append((tipb[0], tipb[1], -20))
    f.hand_grip(hx, hy, ux, uy, branch)
    for i, (x, y, rot) in enumerate(leaves): maple_leaf(f, x, y, 44, rot, [(232, 70, 50), (246, 150, 48), (250, 196, 60)][i % 3])
    return f.finish(halo=(255, 140, 150), rim=(255, 180, 170))


def grandparents(W, H):
    """Зима: бабушка в шали (ближе к кругу) держит дедушку под руку; дедушка с тростью и в шапке, на плечах снег."""
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = Fig(W, H, fx=1740, s=1.02)                                                          # дедушка у стены
    CO, CO_LO = (64, 70, 96), (40, 44, 66)
    g.feet(sock=(60, 60, 80), sole=(50, 40, 40), xs=(-36, 32), shoe="kicks")
    g.poly([(-60, 300), (-6, 300), (-22, 18), (-58, 18)], (52, 48, 64)); g.poly([(4, 300), (58, 300), (50, 18), (14, 18)], (52, 48, 64))
    g.poly([(-90, 240), (84, 240), (76, 560), (-72, 572)], CO); g.line([(-8, 246), (-2, 566)], CO_LO, 3)
    for k in range(4): g.ell(-18, 300 + 70 * k, 6, 6, (200, 170, 110))
    g.poly([(-60, 560), (60, 560), (64, 600), (-66, 600)], (110, 140, 190))                 # шарф
    g.poly([(-10, 596), (12, 594), (10, 620), (-8, 620)], SKIN)
    def beard(x, y, r):
        g.poly([(x - r * .95, y - r * .2), (x - r * .1, y - r * .4), (x + r * .3, y - r * .2), (x + r * .1, y - r * 1.05), (x - r * .6, y - r * 1.1)], (236, 236, 244))
        g.poly([(x - r * 1.04, y + r * .2), (x + r * 1.0, y + r * .3), (x + r * .9, y + r * 1.05), (x - r * .1, y + r * 1.25), (x - r * .9, y + r * .9)], (150, 70, 80))   # вязаная шапка
        g.ell(x - r * .05, y + r * 1.35, r * .26, r * .22, (236, 236, 244))
    g.head(-4, 686, 62, hair="none", face="old", extra=beard)
    hx, hy = -120, 300; ux, uy = 0.08, -1.0
    g.poly([(-60, 548), (-86, 556), (-128, 330), (-100, 322)], CO)
    g.hand_grip(hx, hy, ux, uy, lambda: (g.line([(hx + 4, hy + 30), (hx - 8, 0)], (110, 74, 54), 7), g.arc(hx + 24, hy + 30, 24, 24, 0, math.pi, (110, 74, 54), 7)))
    for x, y in ((-60, 572), (40, 570), (-70, 248), (60, 246)): g.ell(x, y, 26, 9, (240, 244, 255))   # снег на плечах
    out.alpha_composite(g.finish(halo=(190, 210, 255), rim=(220, 235, 255)))
    b = Fig(W, H, fx=1580, s=0.94, lean=0.06)                                               # бабушка
    SH, SH_LO, DR = (150, 110, 140), (110, 74, 104), (80, 70, 100)
    b.feet(sock=(70, 60, 80), sole=(60, 44, 44), xs=(-34, 30), shoe="kicks")
    b.poly([(-86, 40), (82, 40), (70, 420), (-74, 420)], DR)
    b.poly([(-96, 330), (92, 330), (70, 580), (-70, 590)], SH)                              # шаль
    b.poly([(-96, 330), (-30, 260), (30, 262), (92, 330)], SH_LO)
    for k in range(9): b.line([(-90 + 22 * k, 290 - abs(k - 4) * 6), (-90 + 22 * k, 260 - abs(k - 4) * 6)], SH_LO, 2)   # бахрома
    b.poly([(-12, 586), (12, 582), (10, 616), (-10, 616)], SKIN)
    def glasses(x, y, r):
        for ex in (x - r * .62, x - r * .1): b.arc(ex, y - r * .05, r * .2, r * .17, 0, 2 * math.pi, (200, 180, 140), 2.2, n=20)
        b.line([(x - r * .42, y), (x - r * .3, y)], (200, 180, 140), 2)
    b.head(-4, 670, 60, hair="grandma", hair_col=(220, 220, 232), face="old", extra=glasses)
    b.poly([(60, 560), (96, 556), (150, 440), (124, 424)], SH)                              # рука под руку с дедушкой
    b.ell(150, 432, 14, 13, SKIN)
    for x, y in ((-60, 590), (40, 584)): b.ell(x, y, 24, 8, (240, 244, 255))
    out.alpha_composite(b.finish(halo=(190, 210, 255), rim=(220, 235, 255)))
    d = ImageDraw.Draw(out, "RGBA"); rg = np.random.default_rng(3)                          # снежинки
    for _ in range(70):
        x, y, r = rg.uniform(1440, 1920), rg.uniform(0, 1080), rg.choice([1.5, 2.2, 3.2])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 244, 255, int(rg.uniform(90, 220))))
    return out


def star_couple(W, H):
    """Финал: созвездие двух моти, держащихся за руки (точки-звёзды + тонкие линии)."""
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(out, "RGBA")
    def mochi_c(cx, cy, r, n=11):
        return [(cx + r * 1.1 * math.cos(a), cy - r * 0.95 * math.sin(a) * (0.8 if math.sin(a) < 0 else 1)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    stars = []
    for cx in (1620, 1800):
        pts = mochi_c(cx, 560, 90); stars += pts
        d.line(pts + [pts[0]], fill=(200, 190, 255, 90), width=2)
    d.line([(1700, 600), (1720, 590)], fill=(200, 190, 255, 120), width=2); stars += [(1700, 600), (1720, 590)]   # руки
    stars += [(1710, 420)]                                                                   # сердце-звезда над ними
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
    for x, y in stars: g.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(220, 210, 255, 160))
    out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(8)))
    for i, (x, y) in enumerate(stars):
        r = 5 if i == len(stars) - 1 else 3; d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 255, 255))
        if i % 4 == 0 or i == len(stars) - 1:
            L = 14 if i == len(stars) - 1 else 8; d.line([(x - L, y), (x + L, y)], fill=(255, 250, 255, 200)); d.line([(x, y - L), (x, y + L)], fill=(255, 250, 255, 200))
    return out


HEROES = {"spring": girl_umbrella, "summer": boy_kite, "sunset": girl_lantern, "autumn": boy_maple, "winter": grandparents, "stars": star_couple}


if __name__ == "__main__":
    import mochi_style as M
    tiles = []
    for name, fn in HEROES.items():
        P = M.PALETTES[name]; bg = M._grad(P[0], P[1]); bg.alpha_composite(fn(M.W, M.H))
        tiles.append(bg.convert("RGB").crop((1200, 0, 1920, 1080)).resize((360, 540)))
    sheet = Image.new("RGB", (360 * 6, 540))
    for i, t in enumerate(tiles): sheet.paste(t, (360 * i, 0))
    sheet.save("/tmp/claude-0/s/436718148641/scratchpad/hk/heroes.jpg", quality=78)
