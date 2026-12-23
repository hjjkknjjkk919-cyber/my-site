"""Единый стиль Mochiverse (s2d02+): фон с золотыми трещинами, арена Liquid Glass + лоза, моти-спрайт,
строгий белый текст (розовым — только цель), счётчик, светлячки, камера, фирменный переход «Simulation N»."""
import math, os
from functools import lru_cache
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from vine_ring import vine_ring
from liquid_glass import LiquidGlass
from engine import W, H, CX, CY, R0, PORTRAIT
import subpx

C = np.array([CX, CY], float)
MOCHI = [(255, 214, 190), (255, 190, 200), (255, 170, 185), (255, 228, 205), (250, 160, 190), (255, 200, 170)]
SAKURA, GOLD, CREAM = (255, 170, 200), (255, 205, 120), (255, 240, 225)
WHITE, PINK = (255, 255, 255), (255, 120, 172)                               # текст белый; розовым — только цель
F_TXT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"                   # строгий геометрический (не Display)
TXT_SIZE, HUD_SIZE = 30, 36                                                # −22% от прежних ~38/46
SUBPX = PORTRAIT or os.environ.get("S2D_SUBPX") == "1"                      # всё, что едет, — в дробных координатах (subpx.py); в готовых ландшафтных сценах картинка прежняя
FALL = 3360 if PORTRAIT else 2100                                          # как быстро масса падает в люк: в высоком кадре путь длиннее, время то же


def smooth(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


def lerp(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def _grad(a, b):
    yy, xx = np.mgrid[0:H, 0:W]; d = np.clip(np.hypot(xx - CX, yy - CY) / 1150, 0, 1)[..., None]
    return Image.fromarray((np.array(a)[None, None] * (1 - d) + np.array(b)[None, None] * d).astype(np.uint8)).convert("RGBA")


BG_IN, BG_OUT = (18, 26, 44), (4, 6, 14)                                      # ночной сад: тёмно-синий


PALETTES = {                                                                 # гамма фона по «временам года» жизни пары:
    # имя: (центр градиента, край, сдвиг оттенка цветов на ветках в градусах, насыщенность цветов)
    "night":  ((18, 26, 44), (4, 6, 14), 0, 1.0),        # 1–3 знакомство: ночь, розовая сакура, сёгун
    "spring": ((70, 40, 92), (16, 8, 30), -18, 1.15),    # 4–6 весна: сиреневый рассвет, всё цветёт, частый дождь с молниями
    "summer": ((34, 104, 110), (8, 30, 36), 70, 1.0),    # 7–9 лето: всё яркое, иногда дождь с молниями
    "sunset": ((96, 50, 36), (26, 10, 10), 28, 1.15),    # 10–12 закат: оранжево-коралловые, фонарик
    "autumn": ((84, 28, 48), (22, 6, 14), 40, 1.25),     # 13–15 осень: бордо, жёлтые листья летят, частый дождь
    "winter": ((38, 56, 88), (10, 16, 30), 0, 0.25),     # 16–18 зима: ледяной синий, белые цветы, гирлянды, иногда снег
    "stars":  ((44, 30, 88), (8, 4, 22), -40, 0.85),     # 19 финал: глубокий индиго, сиреневые
}
BLOOM = {"spring": 1.6, "summer": 1.35}                                       # весной всё расцветает


def _regrade(bg, hue, sat):
    """Сдвиг оттенка/насыщенности только у ярких насыщенных пикселей (цветы, боке), тёмный градиент не трогаем."""
    if hue == 0 and sat == 1.0: return bg
    a = np.asarray(bg.convert("RGB").convert("HSV")).astype(np.int32)
    m = (a[..., 1] > 50) & (a[..., 2] > 90)
    a[..., 0] = np.where(m, (a[..., 0] + int(hue / 360 * 255)) % 256, a[..., 0])
    a[..., 1] = np.where(m, np.clip(a[..., 1] * sat, 0, 255), a[..., 1])
    out = Image.fromarray(a.astype(np.uint8), "HSV").convert("RGBA"); out.putalpha(bg.getchannel("A")); return out


BG = os.environ.get("BG", "season")                                         # фоны: season — тёмный сад по сезонам (20.12), look — свой яркий у каждой механики (21.12)
SEASONS = ["night", "spring", "summer", "sunset", "autumn", "winter", "stars"]   # по три механики на сезон


def make_bg(seed=4, shogun=True, palette="night", look=None):
    """«Ночной сад сакуры»: тёмно-синий градиент, ветки-силуэты с цветами по краям, далёкое боке.
    Возвращает (bg, пыль, мерцание): пыль — широкий слой 2W (сдвигается по x), мерцание — крупные звёзды-блики (пульс).
    look=k — свой фон механики №k (bg_looks: время суток, светило, флора, цветокор)."""
    if look is not None and (BG == "look" or look >= 10):                       # у №10 тёмного сада не было — остаётся закат
        from bg_looks import make_look; return make_look(look, hero=shogun, seed=seed)
    if look is not None: palette = SEASONS[min(6, (look - 1) // 3)]
    rng = np.random.default_rng(seed); P = PALETTES[palette]; bg = _grad(P[0], P[1])
    from shogun import shogun_layer
    if shogun:                                                                 # герой справа (ближе к кругу), за ветками
        if PORTRAIT: assert palette == "night", "вертикальный фон пока есть только у №1–3"; bg.alpha_composite(shogun_layer(W, H, fx=720, foot=H - 26, s=.60, lean=.05))     # Shorts: самурай стоит под кругом
        elif palette == "night": bg.alpha_composite(shogun_layer(W, H))
        else:
            from heroes import HEROES; bg.alpha_composite(HEROES[palette](W, H))
    bk_ = BLOOM.get(palette, 1.0); garl = []
    from sakura_branch import draw_branch
    K = 2; rb = np.random.default_rng(seed + 11)
    def branches(lst, bloom=1.0):
        l = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
        for x, y, ang, L, w in lst: draw_branch(l, rb, x * K, y * K, ang, L * K, w * K, bloom * bk_)
        return l.resize((W, H), Image.LANCZOS)
    m = Image.new("L", (W, H), 255); ImageDraw.Draw(m).ellipse((CX - R0 - 60, CY - R0 - 60, CX + R0 + 60, CY + R0 + 60), fill=0)
    ImageDraw.Draw(m).rectangle((180, 110, 900, 420) if PORTRAIT else (0, 150, 540, 920), fill=0); m = np.array(m.filter(ImageFilter.GaussianBlur(26)))
    def put(l, blur=0, a=1.0, shadow=True):
        l = _regrade(l, P[2], P[3])                                          # гамма: перекрашиваем только цветы на ветках
        l.putalpha(Image.fromarray((np.minimum(np.array(l.getchannel("A")), m) * a).astype(np.uint8)))
        if blur: l = l.filter(ImageFilter.GaussianBlur(blur))
        if shadow:
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(l.getchannel("A").point(lambda v: int(v * 0.5)))
            bg.alpha_composite(ImageChops.offset(sh, 6, 8).filter(ImageFilter.GaussianBlur(6)))
        bg.alpha_composite(l)
        if palette == "winter" and not blur:                                  # гирлянда: огоньки по коре веток
            a_ = np.array(l)[..., :4]; sat = a_[..., :3].max(-1).astype(int) - a_[..., :3].min(-1)
            ys, xs = np.where((a_[..., 3] > 200) & (sat < 40) & (a_[..., :3].max(-1) < 120))
            if len(xs):
                rr = np.random.default_rng(len(garl) + 5); pick = rr.choice(len(xs), min(len(xs), 70), replace=False)
                for i in pick:
                    if all(abs(xs[i] - gx) + abs(ys[i] - gy) > 26 for gx, gy, _ in garl): garl.append((int(xs[i]), int(ys[i]), int(rr.integers(0, 4))))
    if PORTRAIT:                                                              # Shorts: ветки сверху по углам и внизу по бокам; центр, счётчик и круг чистые
        put(branches(((-25, 60, 0.62, 430, 12), (W + 25, 40, math.pi - 0.60, 430, 12), (-25, H - 250, -0.42, 520, 14), (W + 25, H - 420, math.pi + 0.10, 330, 10), (-25, 470, 0.30, 230, 7), (W + 25, 500, math.pi - 0.35, 220, 7)), bloom=1.2))
        put(branches(((-25, H - 60, -0.30, 430, 12), (W + 25, H - 90, math.pi + 0.38, 360, 11), (330, H + 25, -math.pi / 2 - 0.35, 300, 8)), bloom=1.2))
        put(branches(((-60, -40, 0.85, 330, 20), (W + 50, -40, math.pi - 0.85, 330, 20), (-60, H + 40, -0.75, 420, 22), (W + 50, H + 40, math.pi + 0.75, 400, 22)), bloom=1.4), blur=7, a=0.85, shadow=False)
    else: put(branches(((W + 20, 30, math.pi + 0.42, 620, 15), (-20, H - 30, -0.36, 600, 14),                  # дальние углы
                  (1400, H + 25, -math.pi / 2 + 0.55, 300, 6))))                                      # тонкая ветка у ног сёгуна
    # виньетка из сакуры: ветки по всем краям + размытые ближние ветки в углах (глубина резкости)
    if not PORTRAIT:
      put(branches(((-25, -15, 0.50, 560, 14), (1180, H + 25, -math.pi / 2 - 0.2, 260, 8),
                  (700, -25, math.pi / 2 + 0.55, 330, 9), (1240, -25, math.pi / 2 - 0.35, 300, 8),
                  (620, H + 25, -math.pi / 2 - 0.45, 320, 9), (1300, H + 25, -math.pi / 2 + 0.4, 300, 8),
                  (-25, 250, -0.15, 340, 8), (-25, 860, 0.25, 360, 9)), bloom=1.2))
      put(branches(((-60, -40, 0.75, 420, 22), (W + 50, -40, math.pi - 0.75, 420, 22),
                  (-60, H + 40, -0.75, 420, 22), (W + 50, H + 40, math.pi + 0.75, 400, 22)), bloom=1.4),
        blur=7, a=0.85, shadow=False)
    yy, xx = np.mgrid[0:H, 0:W]; v = np.clip((np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) - 0.75) / 0.7, 0, 1)
    vg = Image.new("RGBA", (W, H), (2, 2, 8, 0)); vg.putalpha(Image.fromarray((v ** 1.6 * 150).astype(np.uint8)))
    bg.alpha_composite(vg)                                                    # тёмная виньетка по краям
    bk = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(bk)
    for _ in range(26):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(8, 26)
        if math.hypot(x - CX, y - CY) < R0 + 40: continue
        g.ellipse((x - r, y - r, x + r, y + r), fill=[(255, 170, 200), (255, 220, 230)][rng.integers(2)] + (int(rng.uniform(18, 45)),))
    bg.alpha_composite(_regrade(bk, P[2], P[3]).filter(ImageFilter.GaussianBlur(8)))
    dust = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0)); g = ImageDraw.Draw(dust)      # звёздная пыль: мелкие точки разной яркости
    for _ in range(520):
        x, y = rng.uniform(0, W * 2), rng.uniform(0, H); r = rng.choice([0.7, 1.0, 1.4, 2.0], p=[.45, .3, .17, .08])
        c = [(255, 240, 230), (255, 200, 220), (210, 220, 255), (255, 225, 170)][rng.integers(4)]
        g.ellipse((x - r, y - r, x + r, y + r), fill=c + (int(rng.uniform(60, 200)),))
    dust = dust.filter(ImageFilter.GaussianBlur(0.6))
    tw = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(tw)               # редкие звёзды с лучиками (мерцают)
    for _ in range(22):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if math.hypot(x - CX, y - CY) < R0 + 30: continue
        L = rng.uniform(6, 13); c = (255, 238, 225)
        g.line([(x - L, y), (x + L, y)], fill=c + (200,), width=1); g.line([(x, y - L), (x, y + L)], fill=c + (200,), width=1)
        g.ellipse((x - 2, y - 2, x + 2, y + 2), fill=c + (255,))
    halo = tw.filter(ImageFilter.GaussianBlur(3)); halo.alpha_composite(tw)
    bg.info["garland"] = garl
    return bg, dust, halo


def make_bg_cracks(seed=4):
    """Чёрный фон с тонкими золотыми трещинами (кинцуги), из трещин пробивается тёплый свет. Возвращает (bg, пыль, свет-пульс)."""
    rng = np.random.default_rng(seed); K = 2
    yy, xx = np.mgrid[0:H, 0:W]; d = np.clip(np.hypot(xx - CX, yy - CY) / 1150, 0, 1)[..., None]
    base = np.array([14, 12, 10])[None, None] * (1 - d) + np.array([3, 3, 3])[None, None] * d
    lines = Image.new("L", (W * K, H * K), 0); g = ImageDraw.Draw(lines)
    def crack(x, y, a, L, w, depth):
        pts = [(x, y)]
        for _ in range(int(L / 14)):
            a += rng.normal(0, 0.22); x += math.cos(a) * 14 * K; y += math.sin(a) * 14 * K; pts.append((x, y))
            if depth < 3 and rng.random() < 0.045: crack(x, y, a + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), L * rng.uniform(0.3, 0.6), max(1, w - 1), depth + 1)
        g.line(pts, fill=int(255 * (1 - depth * 0.22)), width=w * K, joint="curve")
    for _ in range(11):                                                   # редкие трещины по всему экрану, мимо центра
        while True:
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            if math.hypot(x - CX, y - CY) > 380: break
        crack(x * K, y * K, rng.uniform(0, 2 * math.pi), rng.uniform(260, 620), 2, 0)
    lines = lines.resize((W, H), Image.LANCZOS); L_ = np.array(lines, np.float32) / 255
    gold = np.array([255, 196, 96], np.float32)
    halo = np.array(lines.filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    wide = np.array(lines.filter(ImageFilter.GaussianBlur(26)), np.float32) / 255
    img = base + (L_[..., None] * 0.45 * gold + halo[..., None] * 0.8 * gold * 0.5 + wide[..., None] * 1.8 * gold * 0.18)
    bg = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    # свет «пробивается»: отдельный слой мягкого сияния — в run пульсирует медленной волной
    glow = np.clip(wide * 3.0 + halo * 1.2, 0, 1)
    shine = Image.fromarray(np.dstack([np.full((H, W), v, np.uint8) for v in (255, 205, 120)] + [(glow * 120).astype(np.uint8)]), "RGBA")
    dust = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0)); g = ImageDraw.Draw(dust)
    for _ in range(140):                                                  # редкие золотые пылинки
        x, y, r = rng.uniform(0, W * 2), rng.uniform(0, H), rng.uniform(0.8, 2.2)
        g.ellipse((x - r, y - r, x + r, y + r), fill=(255, 210, 130, int(rng.uniform(40, 130))))
    dust = dust.filter(ImageFilter.GaussianBlur(0.8))
    return bg, dust, shine



_RINGS = {}
def ring_layer(style="sakura"):
    """Ободок круга механики (кэш по стилю): sakura — лоза с сакурой; другие стили — deco_rings."""
    if style not in _RINGS:
        from deco_rings import deco_ring
        _RINGS[style] = deco_ring(style, CX, CY, R0 + 4, W, H, seed=3)
    return _RINGS[style]



@lru_cache(None)
def mochi(r, ci, pal=None):
    """Мягкий моти: пастельное тело, тёплый ореол, блик, лёгкая тень снизу. pal — своя палитра механики."""
    r = max(2, int(r)); n = 2 * r + 10; c = n / 2
    yy, xx = np.mgrid[0:n, 0:n].astype(float) + 0.5
    nx, ny = (xx - c) / r, (yy - c) / r; d = np.sqrt(nx * nx + ny * ny)
    body = np.clip((1 - d) * r * 1.3, 0, 1)
    col = np.array((pal or MOCHI)[ci], float)
    shade = 0.78 + 0.22 * np.clip(-nx * 0.5 - ny * 0.8 + 0.4, -1, 1)
    spec = np.clip(1 - np.hypot(nx + 0.36, ny + 0.42) / 0.33, 0, 1) ** 2
    rgb = col[None, None] * shade[..., None] + spec[..., None] * 90
    halo = np.clip(1 - (d - 1) / 0.35, 0, 1) * (d > 1) * 0.35
    a = np.clip(body + halo, 0, 1)
    rgb = np.where((d > 1)[..., None], np.array(col)[None, None], rgb)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8), "RGBA")



class Fireflies:
    def __init__(self, rng, n=26):
        self.q = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0, 6.28), rng.uniform(0.2, 0.5)) for _ in range(n)]
        sp = Image.new("RGBA", (40, 40), (0, 0, 0, 0)); g = ImageDraw.Draw(sp); g.ellipse((14, 14, 26, 26), fill=GOLD + (255,))
        self.sp = sp.filter(ImageFilter.GaussianBlur(5)); g = ImageDraw.Draw(self.sp); g.ellipse((18, 18, 22, 22), fill=(255, 245, 210, 255))
    def draw(self, im, t):
        for x, y, ph, s in self.q:
            xx = (x + 25 * math.sin(t * s + ph)) % W; yy = (y - 14 * t * s + 18 * math.cos(t * s * 1.3 + ph)) % H
            if math.hypot(xx - CX, yy - CY) < R0 + 10: continue
            a = 0.5 + 0.5 * math.sin(t * 2 * s + ph)
            if SUBPX: subpx.place(im, _pre(self.sp), 1, 20, 20, xx, yy, al=a); continue
            sp = self.sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * a)))
            im.alpha_composite(sp, (int(xx - 20), int(yy - 20)))


_PRE = {}
def _pre(im, K=1):
    """Картинка для subpx.place: готовится один раз."""
    q = _PRE.get((id(im), K))
    if q is None or q[0] is not im: q = _PRE[(id(im), K)] = (im, subpx.pre(im, K))
    return q[1]


_DUST = {}
def dust_at(dust, t, v=14):
    """Звёздная пыль плывёт влево со скоростью v пикселей в секунду. Возвращает слой размером с кадр."""
    if not SUBPX: off = int(t * v) % W; return dust.crop((off, 0, off + W, H))
    if id(dust) not in _DUST: _DUST[id(dust)] = subpx.shifts(dust)
    q = (t * v) % W; off = int(q); return _DUST[id(dust)][int((q - off) * 4)].crop((off, 0, off + W, H))


def ring_shake(j, t):
    """Дрожь ободка от тесноты: плавное качание вместо случайного прыжка на каждом кадре."""
    return (0, 0) if j <= .3 else (int(round(j * math.sin(71 * t))), int(round(j * math.sin(97 * t + 1))))


def zoom(im, z, c):
    if z <= 1.001: return im
    w, h = W / z, H / z; x0 = min(max(c[0] - w / 2, 0), W - w); y0 = min(max(c[1] - h / 2, 0), H - h)
    return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))





def _shadow_text(lay, xy, s, font, fill):
    """Текст с мягкой тенью вместо жирной обводки."""
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 2, xy[1] + 3), s, font=font, fill=(0, 0, 0, 190))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3))); ImageDraw.Draw(lay).text(xy, s, font=font, fill=fill)


def question_layer(lines, tcx=255, cy=520, size=TXT_SIZE):
    """lines: [[str | (str, True)]] — (str, True) красится розовым (цель). Колонка слева по центру x=tcx. Возвращает (слой, hud_xy)."""
    f = ImageFont.truetype(F_TXT, size); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    lh = int(size * 1.3); hud_gap = 30; y = cy - (lh * len(lines) + hud_gap + HUD_SIZE) / 2
    for line in lines:
        parts = [(p, False) if isinstance(p, str) else p for p in line]
        tw = sum(d.textlength(t, font=f) for t, _ in parts); x = tcx - tw / 2
        for t, pink in parts:
            _shadow_text(lay, (x, y), t, f, PINK if pink else WHITE); x += d.textlength(t, font=f)
        y += lh
    return lay, (tcx, int(y + hud_gap + HUD_SIZE / 2))


def draw_counter(im, s, xy, size=HUD_SIZE):
    f = ImageFont.truetype(F_TXT, size); lay = Image.new("RGBA", (520, size * 2), (0, 0, 0, 0))
    tw = ImageDraw.Draw(lay).textlength(s, font=f); _shadow_text(lay, (260 - tw / 2, size * 0.3), s, f, WHITE)
    im.alpha_composite(lay, (int(xy[0] - 260), int(xy[1] - size * 0.9)))


def plain_dark():
    """Тот же тёмный градиент, что у фона, но без веток и пыли — для заставки-перехода."""
    return _grad(BG_IN, BG_OUT)


class Petals:
    """Лепестки сакуры на заднем плане: падают, покачиваются, вращаются; крупные — размытые (ближе к камере)."""
    def __init__(self, n=54, seed=5):
        r = np.random.default_rng(seed)
        self.x0, self.y0 = r.uniform(-60, W + 60, n), r.uniform(-80, H + 80, n)
        self.vy, self.vx = r.uniform(60, 150, n), r.uniform(-40, 10, n)
        self.amp, self.fq, self.ph = r.uniform(14, 50, n), r.uniform(0.5, 1.4, n), r.uniform(0, 6.3, n)
        self.rot, self.rs = r.uniform(0, 360, n), r.uniform(-160, 160, n)
        self.sz = r.choice([0, 0, 0, 1, 1, 2], n); self.al = r.uniform(0.55, 0.95, n)
        self.sp = []
        for k, (L, blur) in enumerate(((28, 0), (40, 0.6), (64, 2.8))):        # капля-лепесток с выемкой
            S = 4; im = Image.new("RGBA", (L * S, L * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            pts = [(L * S * (0.5 + 0.34 * math.sin(a) * (0.45 + 0.55 * (1 + math.cos(a)) / 2)), L * S * (0.5 - 0.42 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 36)]
            d.polygon(pts, fill=(255, 190, 212, 255)); d.polygon([(L * S * .42, L * S * .06), (L * S / 2, L * S * .2), (L * S * .58, L * S * .06)], fill=(0, 0, 0, 0))
            d.line([(L * S / 2, L * S * .3), (L * S / 2, L * S * .85)], fill=(255, 160, 192, 255), width=S)
            im = im.resize((L, L), Image.LANCZOS)
            self.sp.append(im.filter(ImageFilter.GaussianBlur(blur)) if blur else im)
    def draw(self, im, t, a=1.0, front=None):
        for i in range(len(self.x0)):
            if front is not None and (self.sz[i] == 2) != front: continue   # крупные размытые — передний план
            y = (self.y0[i] + self.vy[i] * t + 80) % (H + 160) - 80
            x = (self.x0[i] + self.vx[i] * t + self.amp[i] * math.sin(self.fq[i] * t * 6.28 + self.ph[i])) % (W + 120) - 60
            s = self.sp[self.sz[i]].rotate(self.rot[i] + self.rs[i] * t, resample=Image.BILINEAR, expand=True)
            k = self.al[i] * a
            if k < 0.99: s.putalpha(s.getchannel("A").point(lambda v: int(v * k)))
            im.alpha_composite(s, (int(x - s.width / 2), int(y - s.height / 2)))


def _lf(a, b, k): return a + (b - a) * k


def _bend_env(tau):
    """Батут: быстрый прогиб (пик через 0.06 с) → 1–2 мягких затухающих колебания."""
    if tau < 0: return 0.0
    if tau < 0.06: return math.sin(math.pi / 2 * tau / 0.06)
    return math.cos(2 * math.pi * (tau - 0.06) / 0.2) * math.exp(-(tau - 0.06) / 0.11)


def _press_glyph(size, ch, font, col):
    """Буква «впечатана» в фон: ровная заливка без жирной тени, внутренняя тень сверху-слева (вдавлена),
    тонкий светлый край снизу-справа, едва заметная мягкая тень снаружи."""
    A = Image.new("L", size, 0); ImageDraw.Draw(A).text((20, 20), ch, font=font, fill=255)
    g = Image.new("RGBA", size, (0, 0, 0, 0))
    sh = Image.new("RGBA", size, (0, 0, 0, 0)); sh.putalpha(ImageChops.offset(A, 2, 3).point(lambda v: int(v * 0.35)))
    g.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    body = Image.new("RGBA", size, col + (0,)); body.putalpha(A); g.alpha_composite(body)
    inn = ImageChops.subtract(A, ImageChops.offset(A, 3, 4)).filter(ImageFilter.GaussianBlur(2.2))
    dk = Image.new("RGBA", size, (70, 40, 70, 0)); dk.putalpha(ImageChops.multiply(inn, A).point(lambda v: int(v * 0.55))); g.alpha_composite(dk)
    hi = ImageChops.subtract(A, ImageChops.offset(A, -2, -2)).filter(ImageFilter.GaussianBlur(0.8))
    lt = Image.new("RGBA", size, (255, 255, 255, 0)); lt.putalpha(ImageChops.multiply(hi, A).point(lambda v: int(v * 0.5))); g.alpha_composite(lt)
    return g


def _bend_glyph(g, d, base, cap):
    """Батутный прогиб буквы: верх по центру опускается на d px (по краям меньше, косинус), базовая линия неподвижна."""
    from scipy.ndimage import map_coordinates
    a = np.asarray(g).astype(np.float32); h, w = a.shape[:2]
    xs = np.arange(w); bump = np.cos(np.clip((xs - w / 2) / (w * 1.0), -1, 1) * math.pi / 2) ** 2
    sy = 1 - d * bump / cap                                                   # коэффициент сжатия столбца
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    src = base - (base - yy) / sy[None, :]
    out = np.stack([map_coordinates(a[..., c], [src, xx], order=1, mode="constant") for c in range(4)], -1)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def draw_face(d, kind, look, cx, cy, fy, ex, R, K, rx, ry):
    """Лицо моти (румянец, глаза, рот): общее для плоских спрайтов и для текстуры 3D-моти (water_box.py)."""
    DK = (52, 30, 50, 255); MO = (70, 36, 56, 255)
    for sg in (-1, 1): d.ellipse((cx + sg * ex * 1.45 - R * .2, fy + R * .1, cx + sg * ex * 1.45 + R * .2, fy + R * .26), fill=(255, 150, 182, 150 if kind == "love" else 110))   # румянец
    if kind == "shock":
        for sg in (-1, 1):
            ex0 = cx + sg * ex; d.ellipse((ex0 - R * .17, fy - R * .3, ex0 + R * .17, fy + R * .04), fill=(255, 255, 255, 255), outline=(60, 40, 60, 255), width=int(2.2 * K))
            px = ex0 + look * R * .07; d.ellipse((px - R * .05, fy - R * .17, px + R * .05, fy - R * .07), fill=(40, 26, 44, 255))
        d.ellipse((cx - R * .07, fy + R * .12, cx + R * .07, fy + R * .3), fill=MO)
        sx_ = cx + rx * .78 * (1 if look >= 0 else -1); d.ellipse((sx_ - R * .06, cy - ry * .62, sx_ + R * .07, cy - ry * .62 + R * .2), fill=(130, 190, 255, 220))   # капля пота
    elif kind == "meh":                                                         # смирился: -_- и ровный рот
        for sg in (-1, 1):
            ex0 = cx + sg * ex; d.line([(ex0 - R * .12, fy - R * .1), (ex0 + R * .12, fy - R * .1)], fill=DK, width=int(3 * K))
        d.line([(cx - R * .08, fy + R * .16), (cx + R * .08, fy + R * .16)], fill=MO, width=int(2.4 * K))
        d.ellipse((cx + rx * .7 - R * .06, cy - ry * .6, cx + rx * .7 + R * .07, cy - ry * .6 + R * .2), fill=(130, 190, 255, 220))
    elif kind == "kiss":                                                        # поцелуй: глаза закрыты ^^, губы трубочкой
        for sg in (-1, 1):
            ex0 = cx + sg * ex; d.arc((ex0 - R * .13, fy - R * .2, ex0 + R * .13, fy + R * .02), 200, 340, fill=DK, width=int(2.6 * K))
        mx = cx + look * R * .16; d.ellipse((mx - R * .07, fy + R * .1, mx + R * .07, fy + R * .24), fill=(220, 70, 110, 255))
        d.ellipse((mx - R * .03, fy + R * .14, mx + R * .02, fy + R * .19), fill=(255, 160, 190, 255))
    elif kind == "love":                                                        # глаза-сердечки
        for sg in (-1, 1):
            ex0 = cx + sg * ex; hs = R * .13; yy = fy - R * .1
            d.ellipse((ex0 - hs, yy - hs * .7, ex0, yy + hs * .3), fill=(255, 70, 130, 255)); d.ellipse((ex0, yy - hs * .7, ex0 + hs, yy + hs * .3), fill=(255, 70, 130, 255))
            d.polygon([(ex0 - hs * .97, yy - hs * .1), (ex0 + hs * .97, yy - hs * .1), (ex0, yy + hs * 1.05)], fill=(255, 70, 130, 255))
        d.arc((cx - R * .14, fy - R * .02, cx + R * .14, fy + R * .22), 20, 160, fill=MO, width=int(2.4 * K))
    elif kind == "dizzy":                                                       # голова кружится: глаза-спирали, рот волной
        for sg in (-1, 1):
            ex0 = cx + sg * ex; ey = fy - R * .1
            for j, rr in enumerate((R * .15, R * .095, R * .045)):
                d.arc((ex0 - rr, ey - rr, ex0 + rr, ey + rr), 40 + 120 * j, 40 + 120 * j + 300, fill=DK, width=int(2.0 * K))
        pts_ = [(cx - R * .14 + R * .28 * q, fy + R * .17 + R * .04 * math.sin(q * 3 * math.pi)) for q in np.linspace(0, 1, 9)]
        d.line(pts_, fill=MO, width=int(2.2 * K))
    elif kind == "joy":                                                         # восторг: глаза ^^ и открытая улыбка с язычком
        for sg in (-1, 1):
            ex0 = cx + sg * ex; d.arc((ex0 - R * .13, fy - R * .22, ex0 + R * .13, fy + R * .04), 200, 340, fill=DK, width=int(2.8 * K))
        d.chord((cx - R * .15, fy + R * .0, cx + R * .15, fy + R * .3), 0, 180, fill=MO)
        d.chord((cx - R * .08, fy + R * .15, cx + R * .08, fy + R * .3), 0, 180, fill=(240, 110, 140, 255))
    elif kind == "squish":                                                      # >_< — зажмурился от удара
        for sg in (-1, 1):
            ex0 = cx + sg * ex; yy = fy - R * .1; w_ = R * .12
            d.line([(ex0 - sg * w_, yy - w_ * .8), (ex0 + sg * w_ * .4, yy), (ex0 - sg * w_, yy + w_ * .8)], fill=DK, width=int(2.8 * K), joint="curve")
        d.ellipse((cx - R * .05, fy + R * .13, cx + R * .05, fy + R * .23), fill=MO)
    elif kind == "blush":                                                       # смущён: глаза закрыты, яркий румянец, улыбка
        for sg in (-1, 1):
            ex0 = cx + sg * ex; d.arc((ex0 - R * .12, fy - R * .14, ex0 + R * .12, fy + R * .06), 20, 160, fill=DK, width=int(2.6 * K))
            d.ellipse((cx + sg * ex * 1.45 - R * .22, fy + R * .08, cx + sg * ex * 1.45 + R * .22, fy + R * .28), fill=(255, 110, 150, 170))
        d.arc((cx - R * .1, fy + R * .04, cx + R * .1, fy + R * .2), 20, 160, fill=MO, width=int(2.2 * K))
    else:                                                                       # happy / look: зрачки смещены по взгляду
        for sg in (-1, 1):
            ex0 = cx + sg * ex; px = ex0 + look * R * .04; d.ellipse((px - R * .1, fy - R * .24, px + R * .1, fy + R * .02), fill=DK)
            d.ellipse((px - R * .05 + look * R * .03, fy - R * .2, px + R * .01 + look * R * .03, fy - R * .12), fill=(255, 255, 255, 255))
        d.arc((cx - R * .14, fy - R * .02, cx + R * .14, fy + R * .22), 20, 160, fill=MO, width=int(2.4 * K))


@lru_cache(None)
def _jelly3(r, s, face, acc="", rnd=False):
    """Аккуратный желе-моти: тело мягко деформируется (s>0 — сплющен: плоское дно, раздаётся у низа; s<0 — вытянут),
    объём сохраняется, лицо не искажается (рисуется поверх по центру тела). Возвращает (спрайт, anchor_x, anchor_y) — точка
    касания дна. Рисунок в 3 раза крупнее; обычный размер и наклон — _jelly."""
    K = 3; R = r * K; rx = R * (1 + 0.42 * s); ry = rx if rnd else R * 0.88 * (1 - 0.32 * s)   # rnd — круглый моти (обложки)
    pad = int(R * 0.9); w = int(2 * rx + 2 * pad); h = int(2 * ry + 2 * pad); cx, cy = w / 2, pad + ry
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    flat = 1.0 if rnd else 0.78 - 0.22 * max(s, 0)                                           # доля полуоси, ниже которой дно плоское
    pts = []
    for t in np.linspace(0, 2 * math.pi, 90, endpoint=False):
        x, y = math.cos(t), math.sin(t)
        if y > 0: x *= 1 + 0.16 * max(s, 0) * y                             # раздаётся у низа
        y = min(y, flat + (1 - flat) * 0.35) if y > flat else y
        pts.append((cx + rx * x, cy + ry * y))
    bot = max(p[1] for p in pts)
    d.polygon(pts, fill=(255, 236, 242, 255))                                # без обводки: форму держит мягкая тень снизу
    sh = Image.new("L", (w, h), 0); ImageDraw.Draw(sh).ellipse((cx - rx * .9, cy + ry * .1, cx + rx * .9, bot + ry * .3), fill=60)
    shade = Image.new("RGBA", (w, h), (240, 170, 196, 0)); shade.putalpha(ImageChops.multiply(sh.filter(ImageFilter.GaussianBlur(R * .25)), im.getchannel("A")))
    im.alpha_composite(shade); ov = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)   # лицо/блик — отдельным слоем поверх
    d.ellipse((cx - rx * .55, cy - ry * .74, cx - rx * .12, cy - ry * .46), fill=(255, 255, 255, 200))      # блик
    fy = cy + ry * 0.05; ex = R * 0.36 * (1 + 0.25 * s)
    look = 1 if face.endswith("_r") else -1 if face.endswith("_l") else 0; kind = face.split("_")[0]
    cx = cx + look * R * 0.13                                                  # лицо поворачивается в сторону взгляда
    draw_face(d, kind, look, cx, cy, fy, ex, R, K, rx, ry)
    cx = cx - look * R * 0.13
    if acc == "bow":                                                            # она: бантик на макушке справа
        bx, by = cx + rx * .42, cy - ry * .86; b = R * .2; BC = (255, 78, 128, 255)
        d.polygon([(bx, by), (bx - b * 1.3, by - b * .8), (bx - b * 1.3, by + b * .8)], fill=BC)
        d.polygon([(bx, by), (bx + b * 1.3, by - b * .8), (bx + b * 1.3, by + b * .8)], fill=BC)
        d.ellipse((bx - b * .38, by - b * .38, bx + b * .38, by + b * .38), fill=(255, 140, 175, 255))
    elif acc == "tie":                                                          # он: бабочка под лицом
        bx, by = cx, fy + R * .5; b = R * .16; TC = (58, 40, 72, 255)
        d.polygon([(bx, by), (bx - b * 1.4, by - b * .75), (bx - b * 1.4, by + b * .75)], fill=TC)
        d.polygon([(bx, by), (bx + b * 1.4, by - b * .75), (bx + b * 1.4, by + b * .75)], fill=TC)
        d.ellipse((bx - b * .35, by - b * .35, bx + b * .35, by + b * .35), fill=(90, 66, 110, 255))
    ov.putalpha(ImageChops.multiply(ov.getchannel("A"), Image.new("L", (w, h), 255))); im.alpha_composite(ov)
    return im, cx, bot


@lru_cache(None)
def _jelly(r, s, face, ang, acc="", rnd=False):
    """Моти обычного размера; ang — наклон вокруг точки касания."""
    im, cx, bot = _jelly3(r, s, face, acc, rnd); im = im.resize((im.width // 3, im.height // 3), Image.LANCZOS); ax, ay = cx / 3, bot / 3
    if ang:
        im = im.rotate(ang, resample=Image.BICUBIC, center=(ax, ay))
    return im, ax, ay


@lru_cache(96)
def _jelly_pre(r, s, face, acc): im, cx, bot = _jelly3(r, s, face, acc); return subpx.pre(im, 3), cx, bot


def jelly_at(im, x, y, r, s=0.0, face="happy", ang=0.0, acc=""):
    """Моти касается дна в точке (x, y). Место, размер и наклон — дробные: движется без прыжков по пикселям."""
    b = max(6, math.ceil(r / 4 - 1e-6) * 4); q, ax, ay = _jelly_pre(b, round(float(np.clip(s, -0.3, 0.45)) * 50) / 50, face, acc); subpx.place(im, q, 3, ax, ay, x, y, r / b, ang)


def jelly_mochi(r, s, face="happy", ang=0.0, acc="", rnd=False):
    return _jelly(int(r), round(float(np.clip(s, -0.3, 0.45)) * 50) / 50, face, round(ang / 2) * 2, acc, rnd)


@lru_cache(64)
def _member(r):
    """Ореол и белая обводка одного из пары (рисунок в 4×)."""
    g = Image.new("RGBA", (r * 6, r * 6), (0, 0, 0, 0)); c = r * 3; ImageDraw.Draw(g).ellipse((c - r * 1.9, c - r * 1.9, c + r * 1.9, c + r * 1.9), fill=(255, 120, 172, 120)); g = g.filter(ImageFilter.GaussianBlur(r * 0.6))
    K = 4; q = r * 1.32; wq = max(2, int(r * 0.16)); n = int(2 * (q + wq + 3)); o = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(o); m = n * K / 2; e = lambda a, f, w: d.ellipse((m - a * K, m - a * K, m + a * K, m + a * K), outline=f, width=int(w * K)); e(q + wq, (43, 18, 48, 140), 2); e(q, (255, 255, 255, 225), wq)
    return subpx.pre(g), subpx.pre(o, K), m


_HALO = {}
def draw_couple_member(im, x, y, r, face, acc, halo=1.0, s=0.0, ang=0.0, outline=False):
    """Один из пары: моти с лицом и аксессуаром (bow/tie), центр (x, y), мягкое розовое сияние — видно среди тысяч.
    outline — белая обводка-кольцо (видно даже на мелком экране телефона)."""
    if SUBPX:
        b = max(6, math.ceil(r - 1e-6)); g, o, m = _member(b)
        if halo > 0: subpx.place(im, g, 1, b * 3, b * 3, x, y, r / b, al=min(1.0, halo))
        if outline: subpx.place(im, o, 4, m, m, x, y, r / b)
        jelly_at(im, x, y + r * 0.8, r, s, face, ang, acc); return
    if halo > 0:
        if r not in _HALO:
            g = Image.new("RGBA", (int(r * 6), int(r * 6)), (0, 0, 0, 0)); c = r * 3
            ImageDraw.Draw(g).ellipse((c - r * 1.9, c - r * 1.9, c + r * 1.9, c + r * 1.9), fill=(255, 120, 172, 120))
            _HALO[r] = g.filter(ImageFilter.GaussianBlur(r * 0.6))
        h = _HALO[r]
        if halo < 1: h = h.copy(); h.putalpha(h.getchannel("A").point(lambda v: int(v * halo)))
        im.alpha_composite(h, (int(x - h.width / 2), int(y - h.height / 2)))
    if outline:
        d = ImageDraw.Draw(im, "RGBA"); q = r * 1.32; wq = max(2, int(r * 0.16))
        d.ellipse((x - q - wq, y - q - wq, x + q + wq, y + q + wq), outline=(43, 18, 48, 140), width=2)       # тёмный кант: видно и на светлой толпе
        d.ellipse((x - q, y - q, x + q, y + q), outline=(255, 255, 255, 225), width=wq)
    sp, ax, ay = jelly_mochi(r, s, face, ang, acc); im.alpha_composite(sp, (int(x - ax), int(y + r * 0.8 - ay)))


def draw_heart(d, x, y, s, a, col=(255, 90, 145)):
    c = col + (int(a),)
    d.ellipse((x - s, y - s * .6, x, y + s * .4), fill=c); d.ellipse((x, y - s * .6, x + s, y + s * .4), fill=c)
    d.polygon([(x - s * .95, y), (x + s * .95, y), (x, y + s * 1.1)], fill=c)


class CoupleFinale:
    """Сквозная сцена всех механик: на цели (HOLD с) толпа темнеет, прожекторы на паре, они перепрыгивают через толпу
    друг к другу, камера наезжает, сердечки; потом люк — падают вместе. draw(im, P0, P1, u) → (zoom, центр);
    u — время от открытия люка (на паузе отрицательное, до цели None). events(th0) — звуки, th0 = начало паузы."""
    HOLD = 2.7

    def __init__(self, r=11, kiss=False, zmax=0.9, outline=False): self.r = int(round(r * 1.25)); self.meet = None; self.kiss = kiss; self.zmax = zmax; self.outline = outline; self.dtk = .5 if PORTRAIT else 1               # шаг покачивания сердечек за кадр: у Shorts кадров вдвое больше

    def fix(self, P0, P1):
        """Где они встретятся: решается один раз — в первый кадр после цели."""
        A0, B0 = np.array(P0, float), np.array(P1, float); M = (A0 + B0) / 2; M = np.array([min(max(M[0], 640), 1300), min(max(M[1], 150), H - 140)]) if not PORTRAIT else np.array([min(max(M[0], 330), 750), min(max(M[1], 640), 1240)])
        if getattr(self, "meet_at", None) is not None: M = np.array(self.meet_at, float)   # встреча в сюжетном месте (арка)
        self.meet = (A0, B0, M, 0 if A0[0] <= B0[0] else 1)

    def skip(self, P0, P1, u):
        """Кадр не рисуется (chunks.py), но память сцены идёт дальше: место встречи и покачивание сердечек."""
        if u is not None and u > -self.HOLD and self.meet is None: self.fix(P0, P1)
        if self.outline and (u is None or u < -self.HOLD + 0.05): self.tk = getattr(self, "tk", 0) + self.dtk

    def draw(self, im, P0, P1, u):
        H_ = self.HOLD; hpos = [np.array(P0, float), np.array(P1, float)]; faces = ["happy", "happy"]; zf, zc = 1.0, None
        if u is not None and u > -H_:
            h = u + H_
            if self.meet is None: self.fix(*hpos)
            A0, B0, M, lft = self.meet; gap = self.r * (0.95 if self.kiss and h > 1.5 else 1.3)
            dst = [M + [(-gap if lft == 0 else gap), 0], M + [(gap if lft == 0 else -gap), 0]]
            kk = smooth((h - 0.35) / 1.15); hop = math.sin(math.pi * kk)
            for j, S0 in enumerate((A0, B0)):
                hpos[j] = S0 + (dst[j] - S0) * kk; hpos[j][1] -= (40 + 0.08 * np.linalg.norm(B0 - A0)) * hop
                oth = (B0 if j == 0 else A0)[0] - S0[0]
                fk = "kiss" if self.kiss and 1.5 < h < 2.15 else "love"
                faces[j] = (fk + "_r" if dst[j][0] < M[0] else fk + "_l") if h > 1.5 else ("look_r" if oth > 0 else "look_l") if h > 0.2 else "happy"
            if u >= 0:                                                      # люк: падают вместе
                tt = max(0.0, u - (0.45 * abs(M[0] - CX) / (W / 2) + 0.12 * (1 - M[1] / H)))
                for j in range(2): hpos[j] = dst[j] + [0, 0.5 * FALL * tt * tt]
            elif h > 0.05:                                                  # толпа темнеет, прожекторы на двоих
                dk = Image.new("L", (W, H), int(getattr(self, "dim", 130) * min(1.0, h / 0.35) * (1 - smooth((h - 2.3) / 0.4)))); g_ = ImageDraw.Draw(dk)
                for q in hpos: g_.ellipse((q[0] - 46, q[1] - 46, q[0] + 46, q[1] + 46), fill=0)
                dl_ = Image.new("RGBA", (W, H), getattr(self, "dim_col", (6, 4, 14)) + (0,)); dl_.putalpha(dk.filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(dl_)
            zz = smooth((h - 1.3) / 0.5) * (1 - smooth((h - 2.2) / 0.45)); zf, zc = 1 + self.zmax * zz, M
        self.last = hpos                                                    # позиции пары — для сюжетных вставок (фата, малыш)
        if self.outline and (u is None or u < 0): self._thread(im, hpos[0], hpos[1])   # красная нить судьбы: поверх толпы, под парой
        for j in range(2): draw_couple_member(im, hpos[j][0], hpos[j][1], self.r, faces[j], "tie" if j == 0 else "bow", outline=self.outline)
        if self.outline and (u is None or u < -H_ + 0.05):                  # в игре над каждым — крошечное сердечко: «вот они»
            d_ = ImageDraw.Draw(im, "RGBA")
            self.tk = getattr(self, "tk", 0) + self.dtk; bob = 5 * math.sin(self.tk * 0.21)
            for j in range(2): draw_heart(d_, hpos[j][0], hpos[j][1] - self.r * 2.1 - 6 + (bob if j == 0 else -bob), 13, 240)
        if u is not None and -H_ + 1.5 < u < 0:                            # сердечки над встретившимися
            d_ = ImageDraw.Draw(im, "RGBA"); h = u + H_; M = self.meet[2]
            for j in range(3):
                q = (h - 1.55 - 0.18 * j) / 0.8
                if 0 < q < 1: draw_heart(d_, M[0] + 6 * math.sin(q * 6 + j), M[1] - 26 - 60 * q, (5 + 2 * j) * (1.8 if self.kiss and j == 0 else 1), 255 * (1 - q))
        return zf, zc

    def _thread(self, im, A, B):
        A = np.asarray(A, float); B = np.asarray(B, float); dd = float(np.linalg.norm(B - A))
        if dd < 1: return
        near = 1 - smooth((dd - 70) / 160)                                  # рядом — нить ярче и с сердечком
        M = (A + B) / 2 + np.array([0.0, 0.12 * dd]); pts = []
        for k in np.linspace(0, 1, 28): pts.append(tuple((1 - k) ** 2 * A + 2 * k * (1 - k) * M + k * k * B))
        d = ImageDraw.Draw(im, "RGBA"); d.line(pts, fill=(232, 38, 79, int(140 + 115 * near)), width=3, joint="curve")
        if near > 0.3: c = pts[14]; draw_heart(d, c[0], c[1] - 4, 6 + 3 * near, int(255 * near), col=(232, 38, 79))

    @staticmethod
    def events(th0):
        return [(th0 + 0.4, "whoosh", -0.4, 0.3, 0.5), (th0 + 0.55, "whoosh", 0.4, 0.3, 0.5), (th0 + 1.5, "tynk", -0.2, 0.15, 1), (th0 + 1.6, "tynk", 0.2, 0.15, 2),
                (th0 + 1.65, "bubble", 0, 0.3, 0.6), (th0 + 1.85, "bubble", 0, 0.3, 0.6), (th0 + 2.05, "bubble", 0, 0.3, 0.6)]


def hud_layer(tag, q_lines, rule_lines, tcx=265, top=215):
    """Левая колонка в духе аутлайера: тег #NN (розовая плашка) → вопрос-заголовок крупно (цель розовым) →
    строка правила (ключевое слово золотом) → место под гигантский счётчик. Возвращает (слой, (x, y) центра счётчика)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ft = ImageFont.truetype(F_TXT, 34); tw = d.textlength(tag, font=ft)
    d.rounded_rectangle((tcx - tw / 2 - 20, top, tcx + tw / 2 + 20, top + 52), 26, fill=PINK + (255,)); d.text((tcx - tw / 2, top + 6), tag, font=ft, fill=WHITE)
    y = top + 82
    for lines, size, keyc, base in ((q_lines, 58, PINK, WHITE), (rule_lines, 32, GOLD, (236, 226, 234))):
        f = ImageFont.truetype(F_TXT, size); lh = int(size * 1.22)
        for line in lines:
            parts = [(p, False) if isinstance(p, str) else p for p in line]
            w_ = sum(d.textlength(t, font=f) for t, _ in parts); x = tcx - w_ / 2
            for t, k in parts: _shadow_text(lay, (x, y), t, f, keyc if k else base); x += d.textlength(t, font=f)
            y += lh
        y += 22
    return lay, (tcx, int(y + 95))


NAMES = {1: "LOVE TRAP", 2: "HYDRAULIC PRESS", 3: "BLENDER", 4: "GIANT GEAR", 5: "WEDDING ROAD", 6: "CRYSTAL GEODE",
         7: "TRIANGLE ESCAPE", 8: "POLYGON TO CIRCLE", 9: "CIRCLE ESCAPE", 10: "CLIMB THE FALLEN", 11: "DOUBLE DROP"}


def name_layer(tag, name, tcx=265, top=270):
    """Минимальный HUD (пожелание: без кучи текста и без тёмной плашки): розовый тег #NN + название механики.
    Возвращает (слой, (x, y) центра счётчика под ним)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if PORTRAIT: f = ImageFont.truetype(F_TXT, 62); _shadow_text(lay, (CX - d.textlength(name, font=f) / 2, 126), name, f, WHITE); return lay, (CX, 290)      # Shorts: название и счётчик сверху по центру, номера нет
    ft = ImageFont.truetype(F_TXT, 34); tw = d.textlength(tag, font=ft)
    d.rounded_rectangle((tcx - tw / 2 - 20, top, tcx + tw / 2 + 20, top + 52), 26, fill=PINK + (255,)); d.text((tcx - tw / 2, top + 6), tag, font=ft, fill=WHITE)
    f = ImageFont.truetype(F_TXT, 58); lines, cur = [], ""
    for wd in name.split():
        t = (cur + " " + wd).strip()
        if cur and d.textlength(t, font=f) > 470: lines.append(cur); cur = wd
        else: cur = t
    lines.append(cur); y = top + 76
    for ln in lines: _shadow_text(lay, (tcx - d.textlength(ln, font=f) / 2, y), ln, f, WHITE); y += 70
    return lay, (tcx, int(y + 120))


def put_hud(im, hud, w=720):
    """HUD без плашки: под текстом — только мягкая тёмная тень по форме букв (читается на любом фоне)."""
    w = W if PORTRAIT else w; a = hud.crop((0, 0, w, H)).getchannel("A").filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(min(255, v * 2.2) * 0.6))
    sh = Image.new("RGBA", (w, H), (8, 6, 18, 0)); sh.putalpha(a); im.alpha_composite(sh); im.alpha_composite(hud)


TOTAL_END, TOTAL_N, TOTAL_FIRST = 1e12, 19, 8000                         # общий счётчик ролика: к финалу — как на обложке


def total_count(k, n, target):
    """Общий счётчик TOTAL на механике k (1..19): стартует там, где кончилась прошлая, растёт синхронно с её счётчиком
    (по логарифму n/target) и к последней механике доходит до TOTAL_END. В #1 — честный n."""
    if k <= 1: return int(n)
    end = lambda j: 1.0 if j < 1 else TOTAL_FIRST * (TOTAL_END / TOTAL_FIRST) ** ((j - 1) / (TOTAL_N - 1))
    f = min(1.0, math.log(max(n, 1)) / math.log(target)); lo, hi = end(k - 1), end(k)
    return int(round(lo * (hi / lo) ** f))


def draw_total(im, v, xy, a=1.0):
    """Строка под гигантским счётчиком: золотое TOTAL-число и подпись."""
    if PORTRAIT: return                                                      # Shorts — отдельный ролик: общего счёта нет
    f = ImageFont.truetype(F_TXT, 52); fu = ImageFont.truetype(F_TXT, 24); s = f"{v:,}"
    lay = Image.new("RGBA", (560, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    while d.textlength(s, font=f) > 520: f = ImageFont.truetype(F_TXT, f.size - 2)
    tw = d.textlength(s, font=f); _shadow_text(lay, (280 - tw / 2, 0), s, f, GOLD)
    u = "TOTAL IN THIS VIDEO"; uw = d.textlength(u, font=fu); _shadow_text(lay, (280 - uw / 2, 66), u, fu, (236, 214, 170))
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(lay, (int(xy[0] - 280), int(xy[1] + 175)))


def draw_big_counter(im, n, xy, unit="BALLS", a=1.0):
    """Гигантский счётчик: число 150 px + подпись единиц под ним."""
    f = ImageFont.truetype(F_TXT, 150); fu = ImageFont.truetype(F_TXT, 34); s = f"{n:,}"
    lay = Image.new("RGBA", (560, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    tw = d.textlength(s, font=f); _shadow_text(lay, (280 - tw / 2, 0), s, f, WHITE)
    uw = d.textlength(unit, font=fu); _shadow_text(lay, (280 - uw / 2, 166 if PORTRAIT else 190), unit, fu, (255, 190, 212))
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(lay, (int(xy[0] - 280), int(xy[1] - 95)))


class Transition:
    """Фирменная заставка-переход (общая для всех механик), ~2.55 с.
    Тьма с ветками сакуры и летящими лепестками наплывает на кадр → по центру «TITLE #N» (#N розовый) →
    моти размером с букву прилетает слева сверху и прыгает по первым буквам слов к цифре: буква под ним упруго
    прогибается (squash + вниз 16 px, соседи тянутся следом, 1–2 затухающих колебания), в пик прогиба — «тыньк»
    (тон растёт, 9D слева направо) → на цифре моти спотыкается и соскальзывает с края («чпок-плюх») → под ним
    открывается люк со светящимся ободком → моти проваливается (свист вниз) → люк схлопывается с искрами («пуф»)
    → 0.45 с хвост: надпись плавно гаснет. draw(im, u) — u = время от начала; events — для audio9d."""
    SLOW = 1.8                                                           # моти прыгает неспешно: сценарное время ×1.8
    T_LAND = (0.65, 1.0, 1.35)

    @classmethod
    def R(cls, t): return t if t < 0.35 else 0.35 + (t - 0.35) * cls.SLOW   # сценарное → реальное время

    @classmethod
    def S(cls, t): return t if t < 0.35 else 0.35 + (t - 0.35) / cls.SLOW

    DL = 0.16                                                            # пара: она прыгает следом с задержкой

    def __init__(self, words, n, bg, seed=7, size=140, pair=False):
        self.pair = pair; dl = self.DL if pair else 0.0; self.hc = 1.93 + dl; self.dur = self.R(2.06 + dl) + 0.5
        self.f = ImageFont.truetype(F_TXT, size); self.rng = np.random.default_rng(seed); self.bg = bg
        self.petals = Petals()
        full = " ".join(words) + " #" + str(n); tw = self.f.getlength(full); x0 = CX - tw / 2
        bb = self.f.getbbox("H"); self.cap = bb[3] - bb[1]; self.oy = bb[1]; self.base = CY + self.cap / 2
        self.gl = []                                                      # буквы: (x центра, глиф, пиксельная ширина)
        firsts, pos = [], 0
        for wi, wd in enumerate(words + ["#" + str(n)]):
            for ci, ch in enumerate(wd):
                xl = x0 + self.f.getlength(full[:pos]); cw = self.f.getlength(ch)
                pink = wi == len(words)
                b = self.f.getbbox(ch); g = Image.new("RGBA", (int(b[2]) + 40, int(b[3]) + 40), (0, 0, 0, 0))
                g = _press_glyph(g.size, ch, self.f, PINK if pink else (244, 236, 240))
                if ci == 0 and wi < len(words): firsts.append(len(self.gl))
                self.gl.append((xl + cw / 2, g, cw)); pos += 1
            pos += 1                                                      # пробел
        firsts.append(len(self.gl) - 1)                                   # цифра
        if len(firsts) == 2: firsts = [firsts[0], (firsts[0] + firsts[1]) // 2, firsts[1]]   # одно слово: средняя буква
        elif len(firsts) > 3: firsts = [firsts[0], firsts[len(firsts) // 2], firsts[-1]]
        self.firsts = firsts
        self.bends = [(self.R(t), j, 1.0) for t, j in zip(self.T_LAND, firsts)] + [(self.R(1.58), firsts[-1], 0.55)]
        if pair: self.bends += [(self.R(t + dl), j, 0.7) for t, j in zip(self.T_LAND, firsts)] + [(self.R(1.58 + dl), firsts[-1], 0.4)]
        self.mr = self.cap * 0.54                                           # тело моти ≈ высота буквы
        xN, gN, wN = self.gl[firsts[-1]]
        self.hx, self.hy = xN + wN * 0.5 + 92, self.base + 70             # люк справа-снизу от цифры
        X = lambda x: float(np.clip((x - CX) / (W / 2), -1, 1))
        self.events = [(0.36, "whoosh", -0.9, 0.3, 0.6)]
        self.events += [(t + 0.05, "tynk", X(self.gl[j][0]), 0.15, k) for k, (t, j) in enumerate(zip(self.T_LAND, firsts))]
        self.events = [(t, *e) for t, *e in self.events]
        if pair: self.events += [(t + 0.05 + dl, "tynk", X(self.gl[j][0]), 0.15, k + 1) for k, (t, j) in enumerate(zip(self.T_LAND, firsts))]
        self.events += [(1.6, "slip", X(xN + 30), 0.2, 1.0), (1.74, "fall", X(self.hx), 0.3, 1.0), (1.97 + dl, "puff", X(self.hx), 0.6, 1.0)]
        self.events = [(self.R(t), *e) for t, *e in self.events]
        self.sparks = [(self.rng.uniform(math.pi * 1.05, math.pi * 1.95), self.rng.uniform(140, 380), self.rng.random() < 0.4) for _ in range(30)]
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((CX - tw / 2 - 80, CY - 130, CX + tw / 2 + 80, CY + 130), fill=(255, 150, 190, 30))
        self.glow = gl.filter(ImageFilter.GaussianBlur(80))
        self.dark = Image.new("RGBA", (W, H), (0, 0, 0, 0)); self.dark.alpha_composite(bg); self.dark.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 80)))

    @staticmethod
    def _scale(im, w): return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)

    def _disp(self, i, u):
        d = 0.0
        for t, j, amp in self.bends:
            if i == j: d += 12 * amp * _bend_env(u - t)                      # прогибается только буква под моти, чуть
        return d

    def _top(self, i, u):
        return self.base - self.cap + self._disp(i, u)                       # верх буквы по центру (там стоит моти)

    def _mochi_pos(self, u):
        """(x, низ-y, лицо, s, угол): s>0 — сплющен, s<0 — вытянут. Растяжение в полёте: max на взлёте, 0 в верхней точке
        и мягко сходит перед касанием; на букве s повторяет прогиб (батут), отскок буквы сам даёт натяжку перед взлётом."""
        F = self.firsts; T = self.T_LAND; gx = lambda j: self.gl[j][0]
        air = lambda k: -0.2 * abs(2 * k - 1) * (1 - smooth((k - 0.8) / 0.2))
        if u < 0.35: return None
        if u < T[0]:
            k = (u - 0.35) / (T[0] - 0.35); x = _lf(-90, gx(F[0]), k); y = _lf(-40, self._top(F[0], self.R(u)), k) - 140 * 4 * k * (1 - k) * (1 - k)
            return x, y, "happy", -0.18 * (1 - smooth((k - 0.8) / 0.2)), 0
        for a in range(3):
            ta = T[a]; tb = T[a + 1] if a < 2 else None
            if tb is None or u < tb:
                if u < ta + 0.09 or tb is None and u < 1.43:              # сидит на букве: плющится вместе с прогибом
                    e = _bend_env(self.R(u) - self.R(ta)); return gx(F[a]), self._top(F[a], self.R(u)), "happy", 0.34 * e, 0
                if tb is not None:
                    k = (u - ta - 0.09) / (tb - ta - 0.09); x = _lf(gx(F[a]), gx(F[a + 1]), k)
                    y = _lf(self._top(F[a], self.R(u)), self._top(F[a + 1], self.R(u)), k) - 170 * 4 * k * (1 - k)
                    return x, y, "happy", air(k), 0
                break
        xN, _, wN = self.gl[F[-1]]; edge = xN + wN * 0.42
        if u < 1.58:                                                      # подпрыгивает к краю цифры
            k = (u - 1.43) / 0.15; return _lf(xN, edge, k), self._top(F[-1], self.R(u)) - 48 * 4 * k * (1 - k), "happy", air(k) * 0.6, 0
        if u < 1.74:                                                      # спотыкается: кренится с края, балансирует
            k = (u - 1.58) / 0.16; e = max(0.0, _bend_env(self.R(u) - self.R(1.58)))
            ang = -6 - 20 * smooth(k) - 6 * math.sin(k * math.pi * 3) * (1 - k)
            return edge + 20 * smooth(k), self._top(F[-1], self.R(u)), "shock", 0.08 + 0.22 * e, ang
        if u < 1.93:                                                      # срывается и проваливается в люк
            k = (u - 1.74) / 0.19; x = _lf(edge + 20, self.hx, min(1, k * 1.4)); y = _lf(self._top(F[-1], self.R(u)), self.hy + self.cap * 1.3, k * k)
            return x, y, "shock", -0.16 * smooth(k / 0.5), -26 - 24 * k
        return None

    def draw(self, im, u, _ball=None):
        fa = smooth(u / 0.32)
        im.alpha_composite(self.dark if fa >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), self.dark, fa))
        us = self.S(u)
        out = 1 - smooth((u - self.R(2.06 + (self.DL if self.pair else 0))) / 0.45)                                # хвост: надпись плавно гаснет
        self.petals.draw(im, u + 3.0, fa, front=False)
        ka = smooth((u - 0.15) / 0.3) * out
        if ka <= 0: self.petals.draw(im, u + 3.0, fa, front=True); return
        im.alpha_composite(self.glow if ka >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), self.glow, ka))
        # люк
        ho = smooth((us - 1.62) / 0.12) * (1 - smooth((us - self.hc) / 0.11)); rx = 78 * ho; ry = rx * 0.3
        if rx > 1:
            hl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(hl)
            g.ellipse((self.hx - rx - 16, self.hy - ry - 8, self.hx + rx + 16, self.hy + ry + 8), fill=(255, 140, 190, 120))
            hl = hl.filter(ImageFilter.GaussianBlur(10)); g = ImageDraw.Draw(hl)
            g.ellipse((self.hx - rx, self.hy - ry, self.hx + rx, self.hy + ry), fill=(6, 4, 14, 255), outline=(255, 214, 160, 255), width=3)
            g.ellipse((self.hx - rx * .8, self.hy - ry * .55, self.hx + rx * .8, self.hy + ry * .9), fill=(0, 0, 0, 255))
            im.alpha_composite(hl)
        zin = 0.94 + 0.06 * smooth((u - 0.15) / 0.3)
        for i, (x, g, cw) in enumerate(self.gl):                            # буквы с упругим прогибом
            d = self._disp(i, u)
            gg = g if abs(d) < 0.3 else _bend_glyph(g, d, self.oy + self.cap + 20, self.cap)   # прогиб: верх по центру вниз, низ на месте
            if zin < 0.999: gg = gg.resize((max(1, int(gg.width * zin)), max(1, int(gg.height * zin))), Image.BILINEAR)
            if ka < 1: gg = gg.copy(); gg.putalpha(gg.getchannel("A").point(lambda v: int(v * ka)))
            bx = CX + (x - CX) * zin; by = self.base - (self.oy + self.cap + 20) * zin
            im.alpha_composite(gg, (int(bx - gg.width / 2), int(by)))
        # моти (пара: он впереди с бабочкой, она следом с бантиком)
        who = [(us, "tie" if self.pair else "")] + ([(us - self.DL, "bow")] if self.pair else [])
        for uu, acc in who[::-1]:
          mp = self._mochi_pos(uu)
          if mp is not None and out > 0:
            x, y, face, sq, ang = mp; sp, ax, ay = jelly_mochi(self.mr, sq, face, ang, acc)
            px, py = int(round(x - ax)), int(round(y - ay - 2))                 # дно касается верха буквы
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(sp, (px, py), sp)
            if uu >= 1.74:                                                  # маска люка: виден только над люком или внутри него
                mk = Image.new("L", (W, H), 0); g = ImageDraw.Draw(mk); g.rectangle((0, 0, W, int(self.hy)), fill=255)
                if rx > 1: g.ellipse((self.hx - rx, self.hy - ry, self.hx + rx, self.hy + ry), fill=255)
                lay.putalpha(ImageChops.multiply(lay.getchannel("A"), mk))
            im.alpha_composite(lay)
        # искры при схлопывании люка (без сердечек)
        t5 = self.R(1.95 + (self.DL if self.pair else 0))
        if t5 <= u < t5 + 0.6:
            k = (u - t5) / 0.6; d = ImageDraw.Draw(im, "RGBA")
            fl = max(0.0, 1 - (u - t5) / 0.12)
            if fl > 0:
                fg = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(fg).ellipse((self.hx - 90, self.hy - 50, self.hx + 90, self.hy + 50), fill=(255, 236, 205, int(200 * fl)))
                im.alpha_composite(fg.filter(ImageFilter.GaussianBlur(18)))
            for a, sp_, white in self.sparks:
                x = self.hx + math.cos(a) * sp_ * k; y = self.hy + math.sin(a) * sp_ * k + 260 * k * k; al = int(255 * (1 - k) ** 1.4)
                r = 4.2 * (1 - k) + 1.2; c = (255, 248, 236) if white else GOLD
                d.ellipse((x - r, y - r, x + r, y + r), fill=c + (al,))

        self.petals.draw(im, u + 3.0, fa, front=True)                       # крупные лепестки проплывают перед надписью

Transition.DUR = Transition.R(2.06) + 0.5
render_transition = Transition                                         # синоним: render_transition(["HYDRAULIC", "PRESS"], 2, bg)
