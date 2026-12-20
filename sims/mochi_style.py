"""Единый стиль Mochiverse (s2d02+): фон с золотыми трещинами, арена Liquid Glass + лоза, моти-спрайт,
строгий белый текст (розовым — только цель), счётчик, светлячки, камера, фирменный переход «Simulation N»."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from vine_ring import vine_ring
from liquid_glass import LiquidGlass
from engine import W, H, CX, CY, R0

C = np.array([CX, CY], float)
MOCHI = [(255, 214, 190), (255, 190, 200), (255, 170, 185), (255, 228, 205), (250, 160, 190), (255, 200, 170)]
SAKURA, GOLD, CREAM = (255, 170, 200), (255, 205, 120), (255, 240, 225)
WHITE, PINK = (255, 255, 255), (255, 120, 172)                               # текст белый; розовым — только цель
F_TXT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"                   # строгий геометрический (не Display)
TXT_SIZE, HUD_SIZE = 30, 36                                                # −22% от прежних ~38/46


def smooth(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


def lerp(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def _grad(a, b):
    yy, xx = np.mgrid[0:H, 0:W]; d = np.clip(np.hypot(xx - CX, yy - CY) / 1150, 0, 1)[..., None]
    return Image.fromarray((np.array(a)[None, None] * (1 - d) + np.array(b)[None, None] * d).astype(np.uint8)).convert("RGBA")


BG_IN, BG_OUT = (18, 26, 44), (4, 6, 14)                                      # ночной сад: тёмно-синий


def make_bg(seed=4):
    """«Ночной сад сакуры»: тёмно-синий градиент, ветки-силуэты с цветами по краям, далёкое боке.
    Возвращает (bg, пыль, мерцание): пыль — широкий слой 2W (сдвигается по x), мерцание — крупные звёзды-блики (пульс)."""
    rng = np.random.default_rng(seed); bg = _grad(BG_IN, BG_OUT)
    from shogun import shogun_layer
    bg.alpha_composite(shogun_layer(W, H, cx=1585))                          # сёгун справа (ближе к кругу), за ветками
    from sakura_branch import draw_branch
    K = 2; rb = np.random.default_rng(seed + 11)
    def branches(lst, bloom=1.0):
        l = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
        for x, y, ang, L, w in lst: draw_branch(l, rb, x * K, y * K, ang, L * K, w * K, bloom)
        return l.resize((W, H), Image.LANCZOS)
    m = Image.new("L", (W, H), 255); ImageDraw.Draw(m).ellipse((CX - R0 - 60, CY - R0 - 60, CX + R0 + 60, CY + R0 + 60), fill=0)
    ImageDraw.Draw(m).rectangle((0, 330, 520, 720), fill=0); m = np.array(m.filter(ImageFilter.GaussianBlur(26)))
    def put(l, blur=0, a=1.0, shadow=True):
        l.putalpha(Image.fromarray((np.minimum(np.array(l.getchannel("A")), m) * a).astype(np.uint8)))
        if blur: l = l.filter(ImageFilter.GaussianBlur(blur))
        if shadow:
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(l.getchannel("A").point(lambda v: int(v * 0.5)))
            bg.alpha_composite(ImageChops.offset(sh, 6, 8).filter(ImageFilter.GaussianBlur(6)))
        bg.alpha_composite(l)
    put(branches(((W + 20, 30, math.pi + 0.42, 620, 15), (-20, H - 30, -0.36, 600, 14),                  # дальние углы
                  (W + 30, 640, math.pi - 0.02, 640, 26),                                               # три ветки перед сёгуном:
                  (W + 30, 790, math.pi + 0.16, 500, 15),                                               # толстая, средняя,
                  (W + 30, 470, math.pi + 0.30, 450, 7),                                                # тонкая
                  (1780, H + 20, -math.pi / 2 - 0.8, 380, 12))))  # снизу поперёк сёгуна
    # виньетка из сакуры: ветки по всем краям + размытые ближние ветки в углах (глубина резкости)
    put(branches(((-25, -15, 0.50, 560, 14), (W + 20, H + 15, math.pi + 0.55, 520, 14),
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
    bg.alpha_composite(bk.filter(ImageFilter.GaussianBlur(8)))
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



def ring_layer():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    lay.alpha_composite(vine_ring(CX, CY, R0 + 4, W, H, seed=3))
    return lay



@lru_cache(None)
def mochi(r, ci):
    """Мягкий моти: пастельное тело, тёплый ореол, блик, лёгкая тень снизу."""
    r = max(2, int(r)); n = 2 * r + 10; c = n / 2
    yy, xx = np.mgrid[0:n, 0:n].astype(float) + 0.5
    nx, ny = (xx - c) / r, (yy - c) / r; d = np.sqrt(nx * nx + ny * ny)
    body = np.clip((1 - d) * r * 1.3, 0, 1)
    col = np.array(MOCHI[ci], float)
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
            a = 0.5 + 0.5 * math.sin(t * 2 * s + ph); sp = self.sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * a)))
            im.alpha_composite(sp, (int(xx - 20), int(yy - 20)))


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


class Transition:
    """Фирменный переход ~1.5 с: экран гаснет → крупная «Simulation N» со свечением → маскот-моти (тот, с улыбкой)
    падает и плющится на «S» (тыньк), дугой с влюблёнными глазками прыгает на цифру — цифра пружинит, розовая вспышка,
    золотые искры и сердечки (пуф) → блик пробегает по надписи. draw(im, u, _) — u = время от начала. events — для звука."""
    DUR = 1.5
    def __init__(self, n, dark_bg, seed=7):
        import cozy
        self.n, self.dark = n, dark_bg; self.f = ImageFont.truetype(F_TXT, 200); self.rng = np.random.default_rng(seed)
        d = ImageDraw.Draw(Image.new("RGBA", (8, 8))); self.parts = ["S", "imulation ", str(n)]
        ws = [d.textlength(p, font=self.f) for p in self.parts]; x0 = CX - sum(ws) / 2
        self.x = [x0, x0 + ws[0], x0 + ws[0] + ws[1]]; self.w = ws
        bb = self.f.getbbox("S"); self.cap = bb[3] - bb[1]; self.base = CY + self.cap / 2; self.top = self.base - self.cap
        self.m = {st: self._scale(cozy.mochi(st, False), 230) for st in ("excited", "love", "calm")}
        self.events = [(0.6, "hit", -0.4, 0.2, 1.0), (0.62, "furin", -0.4, 0.3, 0.6), (1.08, "pop", 0.4, 0.2, 1.0),
                       (1.09, "bubble", 0.4, 0.2, 0.9), (1.1, "chime", 0.3, 0.3, 0.7)]
        self.sparks = [(self.rng.uniform(0, 2 * math.pi), self.rng.uniform(160, 420), self.rng.random() < 0.3) for _ in range(40)]
        # мягкое свечение-подложка за надписью
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
        g.ellipse((CX - 620, CY - 150, CX + 620, CY + 150), fill=(255, 140, 180, 70))
        self.glow = gl.filter(ImageFilter.GaussianBlur(70))
    @staticmethod
    def _scale(im, w): return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    def _glyph(self, s, sx=1.0, sy=1.0, glow=0.0, shimmer=None):
        b = self.f.getbbox(s); w, h = b[2] + 40, b[3] + 40
        g = Image.new("RGBA", (w, h), (0, 0, 0, 0)); _shadow_text(g, (20, 20), s, self.f, (255, 246, 236, 255))
        if shimmer is not None:                                          # блик-полоса пробегает по буквам
            m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).polygon([(shimmer, 0), (shimmer + 60, 0), (shimmer - 40, h), (shimmer - 100, h)], fill=200)
            hl = Image.new("RGBA", (w, h), (255, 225, 160, 255)); hl.putalpha(Image.fromarray(np.minimum(np.array(m), np.array(g.getchannel("A")))))
            g.alpha_composite(hl)
        if glow > 0:
            gl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(gl).text((20, 20), s, font=self.f, fill=PINK + (int(255 * glow),))
            g = Image.alpha_composite(gl.filter(ImageFilter.GaussianBlur(16)), g)
        if sx != 1 or sy != 1: g = g.resize((max(1, int(w * sx)), max(1, int(h * sy))), Image.BILINEAR)
        return g
    def draw(self, im, u, _ball=None):
        im.alpha_composite(Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), self.dark, smooth(u / 0.3)))
        ka = smooth((u - 0.18) / 0.22)
        if ka <= 0: return
        gl = self.glow if ka >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), self.glow, ka); im.alpha_composite(gl)
        sqS = max(0.0, 1 - abs(u - 0.64) / 0.1); pop = max(0.0, 1 - abs(u - 1.12) / 0.18)
        sh = None if u < 1.1 else (u - 1.1) / 0.35
        zin = 0.92 + 0.08 * smooth((u - 0.18) / 0.3)
        for i, (x, w0) in enumerate(zip(self.x, self.w)):
            s = self.parts[i]; sx = sy = zin
            if i == 0: sx, sy = zin * (1 + 0.1 * sqS), zin * (1 - 0.2 * sqS)
            if i == 2: sx = sy = zin * (1 + 0.3 * pop)
            SX = self.x[0] - 120 + (self.x[2] + self.w[2] + 240 - self.x[0]) * sh if sh is not None and sh <= 1 else None   # блик в экранных x
            g = self._glyph(s, sx, sy, glow=pop if i == 2 else 0.0, shimmer=None if SX is None else SX - (x - 20))
            if ka < 1: g.putalpha(g.getchannel("A").point(lambda v: int(v * ka)))
            bx = CX + (x + w0 / 2 - CX) * zin
            im.alpha_composite(g, (int(bx - g.width / 2), int(self.base - (self.f.getbbox(s)[3] + 20) * sy)))
        # искры, сердечки и розовая вспышка на цифре
        xN = self.x[2] + self.w[2] / 2
        if 1.08 <= u < 1.5:
            k = (u - 1.08) / 0.42; d = ImageDraw.Draw(im, "RGBA")
            for a, sp, heart in self.sparks:
                x = xN + math.cos(a) * sp * k; y = self.base - self.cap / 2 + math.sin(a) * sp * k + 120 * k * k; al = int(255 * (1 - k))
                if heart:
                    s = 15 * (1 - 0.4 * k); d.ellipse((x - s, y - s * .6, x, y + s * .4), fill=PINK + (al,)); d.ellipse((x, y - s * .6, x + s, y + s * .4), fill=PINK + (al,))
                    d.polygon([(x - s * .95, y), (x + s * .95, y), (x, y + s * 1.1)], fill=PINK + (al,))
                else:
                    r = 5 * (1 - k) + 1.5; d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD + (al,))
        # маскот-моти
        if u < 0.3: return
        xS = self.x[0] + self.w[0] / 2; top = self.top
        if u < 0.6: k = (u - 0.3) / 0.3; bx, by, st, sq = xS, -120 + (top + 120) * k * k, "excited", 0.0
        elif u < 0.74: bx, by, st, sq = xS, top, "excited", sqS
        elif u < 1.08: k = (u - 0.74) / 0.34; bx, by, st, sq = xS + (xN - xS) * k, top - 320 * 4 * k * (1 - k), "love", 0.0
        else: k = min(1.0, (u - 1.08) / 0.42); bx, by, st, sq = xN, top - 40 * math.sin(math.pi * min(1, k * 1.6)) * (1 - k), "excited", pop * 0.8
        sp = self.m[st]
        if sq > 0.05: sp = sp.resize((int(sp.width * (1 + 0.3 * sq)), max(2, int(sp.height * (1 - 0.3 * sq)))), Image.BILINEAR)
        im.alpha_composite(sp, (int(bx - sp.width / 2), int(by - sp.height + 18)))
