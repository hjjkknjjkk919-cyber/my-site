"""Неон v2: у каждой симуляции своя мягкая переливающаяся градиентная обводка, хвост у одиночного шара,
контурный смайлик-маскот в цвет обводки. Палитра выставляется на симуляцию через set_pal()."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, CX, CY, R0

# мягкие тройки (не вырвиглазные): переливаются по кругу
PALS = [
    [(255, 140, 170), (170, 140, 255), (120, 200, 255)],   # роза → лаванда → небо
    [(120, 230, 200), (120, 170, 255), (200, 150, 255)],   # мята → синий → сирень
    [(255, 190, 120), (255, 130, 160), (190, 140, 255)],   # персик → роза → фиолет
    [(140, 220, 255), (150, 255, 200), (255, 240, 160)],   # лёд → мята → лимон
    [(255, 160, 200), (255, 210, 150), (160, 230, 210)],   # зефир
    [(170, 160, 255), (110, 210, 255), (130, 255, 210)],   # аврора
    [(255, 170, 120), (255, 220, 130), (150, 230, 160)],   # закат
    [(220, 150, 255), (255, 150, 190), (255, 200, 160)],   # сирень → коралл
]
CUR = PALS[0]
SPIN = 0.06   # скорость перелива, оборотов в секунду


def set_pal(k): global CUR; CUR = PALS[k % len(PALS)]


def gcol(u, cur=None):
    p = cur or CUR; u = (u % 1.0) * len(p); i = int(u); f = u - i
    f = (1 - math.cos(math.pi * f)) / 2; a, b = p[i % len(p)], p[(i + 1) % len(p)]
    return tuple(int(a[k] + (b[k] - a[k]) * f) for k in range(3))


def acol(x, y, t, c=(CX, CY)):
    return gcol(math.atan2(y - c[1], x - c[0]) / (2 * math.pi) + t * SPIN)


def gline(d, pts, t, width=5, closed=False, c=(CX, CY), glow=True, alpha=255):
    pts = [tuple(map(float, p)) for p in pts]
    if closed: pts = pts + [pts[0]]
    segs = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 14))
        for k in range(n):
            a, b = k / n, (k + 1) / n
            segs.append(((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)))
    cols = [acol((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, t, c) for p, q in segs]
    if glow:
        for (p, q), col in zip(segs, cols): d.line((p, q), fill=col + (int(alpha * 0.16),), width=int(width * 2.4))
    for (p, q), col in zip(segs, cols): d.line((p, q), fill=col + (alpha,), width=width)
    for p, col in zip([s[0] for s in segs], cols):
        r = width / 2 - 0.5; d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col + (alpha,))


def garc(d, R, a0, a1, t, width=6, c=(CX, CY), glow=True):
    """Дуга по градусам (PIL: по часовой от 3 часов)."""
    if a1 < a0: a1 += 360
    n = max(2, int((a1 - a0) / 3)); a = np.radians(np.linspace(a0, a1, n + 1))
    gline(d, list(zip(c[0] + R * np.cos(a), c[1] + R * np.sin(a))), t, width, c=c, glow=glow)


@lru_cache(None)
def _ring_base(R):
    box = (CX - R - 40, CY - R - 40, CX + R + 40, CY + R + 40); w, h = box[2] - box[0], box[3] - box[1]
    g = Image.new("L", (w, h), 0); d = ImageDraw.Draw(g); c = (w / 2, h / 2)
    d.ellipse((c[0] - R - 4, c[1] - R - 4, c[0] + R + 4, c[1] + R + 4), outline=110, width=16)
    glow = np.asarray(g.filter(ImageFilter.GaussianBlur(11)), float)
    core = Image.new("L", (w, h), 0); ImageDraw.Draw(core).ellipse((c[0] - R - 3, c[1] - R - 3, c[0] + R + 3, c[1] + R + 3), outline=255, width=6)
    core = np.asarray(core, float)
    yy, xx = np.mgrid[0:h, 0:w]; ang = (np.arctan2(yy - c[1], xx - c[0]) / (2 * math.pi)) % 1
    return box, np.maximum(glow, core), core / 255, ((ang * 720).astype(int)) % 720


def ring_frame(im, t, R=R0):
    """Статичный круг с переливающимся градиентом (быстро, через LUT по углу)."""
    box, A, core, idx = _ring_base(R)
    lut = np.array([gcol(k / 720 + t * SPIN) for k in range(720)], float)
    rgb = lut[idx]; rgb = rgb + (255 - rgb) * (core[..., None] * 0.35)
    lay = Image.fromarray(np.dstack([rgb, A]).astype(np.uint8), "RGBA")
    im.paste(lay, box[:2], lay)


class Trail:
    """Хвост-комета для одиночных шаров (≤3)."""
    def __init__(self): self.h = []
    def draw(self, im, d, w, t):
        if w.n > 3 or not len(w.p) or w.r[:3].max() > 30: self.h = []; return
        self.h.append([(tuple(p), r) for p, r in zip(w.p[:3], w.r[:3])]); self.h = self.h[-26:]
        n = len(self.h)
        for k, fr in enumerate(self.h[:-1]):
            f = (k + 1) / n
            for (x, y), r in fr:
                rr = r * (0.35 + 0.65 * f); col = acol(x, y, t)
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (int(110 * f * f),))
        for (x, y), r in self.h[-1]:
            for k in (2.6, 1.8):
                rr = r * k; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=acol(x, y, t) + (26,))


def mascot(d, t, mile_t, done_t, pos=(170, 790), r=40):
    """Контурный смайлик в текущий цвет обводки: круг, глаза, улыбка. Без заливки."""
    col = gcol(t * SPIN) + (235,); x, y = pos; wd = 4
    state = "calm"
    if done_t is not None and t >= done_t: state = "happy"
    elif mile_t is not None and mile_t <= t < mile_t + 1.3: state = "wow"
    k = (t - (done_t if state == "happy" else mile_t if state == "wow" else 0))
    s = 1 + (0.12 * math.exp(-k * 7) * math.cos(k * 28) if state != "calm" else 0)
    R = r * s; d.ellipse((x - R, y - R, x + R, y + R), outline=col, width=wd)
    ex, ey = R * 0.36, R * 0.22
    if state == "happy":
        for sx in (-1, 1): d.arc((x + sx * ex - 8, y - ey - 6, x + sx * ex + 8, y - ey + 8), 200, 340, fill=col, width=wd)
    elif state == "calm" and (t % 3.4) < 0.12:
        for sx in (-1, 1): d.line((x + sx * ex - 6, y - ey, x + sx * ex + 6, y - ey), fill=col, width=wd)
    else:
        er = 5 if state == "calm" else 7
        for sx in (-1, 1): d.ellipse((x + sx * ex - er, y - ey - er, x + sx * ex + er, y - ey + er), outline=col, width=wd)
    if state == "wow": d.ellipse((x - 8, y + R * 0.28 - 8, x + 8, y + R * 0.28 + 8), outline=col, width=wd)
    else:
        m = R * (0.42 if state == "happy" else 0.34)
        d.arc((x - m, y - m * 0.55, x + m, y + m * 1.05), 25, 155, fill=col, width=wd)


class RingPop:
    """Лопнувший «резиновый» круг: дуги-осколки разлетаются и падают, плюс ударная волна."""
    def __init__(self, rng, t, R=R0, n=44):
        self.t0 = t; self.R = R; a = np.arange(n) * 2 * math.pi / n + rng.uniform(0, 0.1, n)
        self.a = a; self.span = 2 * math.pi / n * 0.8; self.v = rng.uniform(380, 900, n); self.vy = rng.uniform(-250, 50, n)
        self.spin = rng.uniform(-6, 6, n)
    def draw(self, d, t):
        k = t - self.t0
        if k > 1.6: return
        fade = int(255 * max(0, 1 - k / 1.6))
        for a, v, vy, sp in zip(self.a, self.v, self.vy, self.spin):
            cx = CX + (self.R + v * k) * math.cos(a); cy = CY + (self.R + v * k) * math.sin(a) + vy * k + 700 * k * k
            th = a + math.pi / 2 + sp * k; L = self.R * self.span / 2
            p, q = (cx - L * math.cos(th), cy - L * math.sin(th)), (cx + L * math.cos(th), cy + L * math.sin(th))
            col = gcol(a / (2 * math.pi) + self.t0 * SPIN)
            d.line((p, q), fill=col + (fade // 4,), width=16); d.line((p, q), fill=col + (fade,), width=6)
        if k < 0.5:
            rr = self.R + 600 * k; d.ellipse((CX - rr, CY - rr, CX + rr, CY + rr), outline=(255, 255, 255, int(180 * (1 - k / 0.5))), width=max(1, int(10 * (1 - k / 0.5))))
