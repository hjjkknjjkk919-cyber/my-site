"""Единый стиль Mochiverse (s2d02+): фон с золотыми трещинами, арена Liquid Glass + лоза, моти-спрайт,
строгий белый текст (розовым — только цель), счётчик, светлячки, камера, фирменный переход «Simulation N»."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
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


def make_bg(seed=4):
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


class Transition:
    """Фирменный переход ~1.4 с: экран гаснет → «Simulation N» → моти падает, плющится на «S» (тыньк),
    дугой прыгает на цифру (цифра пружинит, «пуф»). draw(im, u) — u = время от начала перехода. events — для звука."""
    DUR = 1.4
    def __init__(self, n, dark_bg):
        self.n, self.dark = n, dark_bg; self.f = ImageFont.truetype(F_TXT, 84)
        d = ImageDraw.Draw(Image.new("RGBA", (8, 8))); self.parts = ["S", "imulation ", str(n)]
        ws = [d.textlength(p, font=self.f) for p in self.parts]; x0 = CX - sum(ws) / 2; self.y = CY - 50
        self.x = [x0, x0 + ws[0], x0 + ws[0] + ws[1]]; self.w = ws
        self.events = [(0.62, "hit", 0.0, 0.2, 1.0), (1.05, "pop", 0.3, 0.2, 1.0), (1.06, "bubble", 0.3, 0.2, 0.8)]
    def _glyph(self, s, sx=1.0, sy=1.0, glow=0.0):
        b = self.f.getbbox(s); w, h = b[2] + 20, b[3] + 20
        g = Image.new("RGBA", (w, h), (0, 0, 0, 0)); _shadow_text(g, (10, 10), s, self.f, CREAM)
        if glow > 0:
            gl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(gl).text((10, 10), s, font=self.f, fill=PINK + (int(255 * glow),))
            g = Image.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10)), g)
        if sx != 1 or sy != 1: g = g.resize((max(1, int(w * sx)), max(1, int(h * sy))), Image.BILINEAR)
        return g
    def draw(self, im, u, ball):
        im.alpha_composite(Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), self.dark, smooth(u / 0.3)))
        ka = smooth((u - 0.2) / 0.2)
        if ka <= 0: return
        sqS = max(0.0, 1 - abs(u - 0.66) / 0.1); pop = max(0.0, 1 - abs(u - 1.1) / 0.16)
        gS = self._glyph("S", 1 + 0.08 * sqS, 1 - 0.16 * sqS); gM = self._glyph(self.parts[1]); gN = self._glyph(self.parts[2], 1 + 0.25 * pop, 1 + 0.25 * pop, glow=pop)
        for g, x, w0 in ((gS, self.x[0], self.w[0]), (gM, self.x[1], self.w[1]), (gN, self.x[2], self.w[2])):
            if ka < 1: g.putalpha(g.getchannel("A").point(lambda v: int(v * ka)))
            base = self.y + 10 + self.f.getbbox("S")[3]                       # буквы стоят на базовой линии (проседают вниз)
            im.alpha_composite(g, (int(x + w0 / 2 - g.width / 2), int(base - g.height + 10)))
        # моти: падение на «S» (0.3→0.62), сплющивание, дуга на цифру (0.7→1.05), отскок вверх и уход
        top_S = self.y + 8; sxS = self.x[0] + self.w[0] / 2; sxN = self.x[2] + self.w[2] / 2; r = 18
        if u < 0.3: return
        if u < 0.62: k = (u - 0.3) / 0.32; bx, by = sxS, -40 + (top_S - r + 40) * k * k; sq = 0
        elif u < 0.72: bx, by = sxS, top_S - r + 4 * sqS; sq = sqS
        elif u < 1.05: k = (u - 0.72) / 0.33; bx = sxS + (sxN - sxS) * k; by = top_S - r - 150 * 4 * k * (1 - k); sq = 0
        else: k = min(1.0, (u - 1.05) / 0.35); bx = sxN + 60 * k; by = top_S - r - 220 * k + 300 * k * k; sq = pop
        sp = ball
        if sq > 0.05: sp = sp.resize((int(sp.width * (1 + 0.35 * sq)), max(2, int(sp.height * (1 - 0.35 * sq)))), Image.BILINEAR)
        im.alpha_composite(sp, (int(bx - sp.width / 2), int(by - sp.height / 2 + 0.17 * sq * ball.height)))
