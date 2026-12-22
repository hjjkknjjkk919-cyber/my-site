"""Контуры-инструменты s2d02 в стиле сюжета (по отчёту критика) — вместо одинаковой неоновой трубки в #7–#9:
blocks — рёбра треугольника из детских кубиков-азбуки (#7 «первые шаги»); crayon — стороны многоугольника восковыми мелками,
каждая своим цветом, на «бумаге» (#8 «малыш растёт»); clock — школьные часы: циферблат, риски, цифры, стрелки, красный обод (#9 «школа»)."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
from mochi_style import W, H, CX, CY, F_TXT, BG
DARK = (4, 20, 26, 104) if BG == "season" else None                        # на тёмном саду нутро фигуры — тёмное стекло (без белёсой дымки)
INK = (255, 236, 208) if DARK else (84, 56, 60)                            # риски и цифры часов
HAND = (255, 228, 196) if DARK else (70, 46, 50)                           # стрелки

BLOCK_COLS = [(240, 83, 63), (255, 201, 60), (58, 134, 255), (59, 196, 107), (255, 150, 60), (150, 100, 240)]
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
CRAYON = [(255, 107, 107), (255, 169, 77), (255, 212, 59), (105, 219, 124), (77, 171, 247), (151, 117, 250)]


def _fade(sp, a):
    if a >= 1: return sp
    sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * a))); return sp


# ---------------- #7 кубики-азбука ----------------
@lru_cache(maxsize=512)
def block_sprite(ci, ch, s, ang):
    K = 2; S = int(s * K * 1.6); im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2; h = s * K / 2
    col = BLOCK_COLS[ci]; dk = tuple(int(v * 0.6) for v in col); lt = tuple(min(255, int(v * 1.15 + 40)) for v in col)
    d.rounded_rectangle((c - h + 2 * K, c - h + 3 * K, c + h + 2 * K, c + h + 3 * K), radius=7 * K, fill=(0, 0, 0, 70))     # тень
    d.rounded_rectangle((c - h, c - h, c + h, c + h), radius=7 * K, fill=dk)
    d.rounded_rectangle((c - h + 2 * K, c - h + 2 * K, c + h - 2 * K, c + h - 3.5 * K), radius=6 * K, fill=col)
    d.rounded_rectangle((c - h + 5.5 * K, c - h + 5.5 * K, c + h - 5.5 * K, c + h - 7 * K), radius=4 * K, outline=lt, width=int(1.6 * K))
    f = ImageFont.truetype(F_TXT, int(s * 0.54 * K)); bb = d.textbbox((0, 0), ch, font=f)
    d.text((c - (bb[0] + bb[2]) / 2, c - (bb[1] + bb[3]) / 2 - 0.5 * K), ch, font=f, fill=(255, 255, 255))
    im = im.rotate(ang, resample=Image.BICUBIC)
    return im.resize((S // K, S // K), Image.LANCZOS)


def _arc_hit(c, hw, g0, g1):
    """Центр слота c (периметр 0..3) внутри дыры [g0, g1] (с переходом через 3)?"""
    for sh in (-3.0, 0.0, 3.0):
        if g0 <= c + sh <= g1: return True
    return False


def draw_blocks(im, sides, inn, gap_c, gap_w, alpha=1.0, s=38, pitch=42, fill=True):
    """Кубики снаружи стенок (внутренняя грань = линия стенки); слоты, чей центр в дыре, пустые."""
    if fill:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon([tuple(map(float, a)) for a, _ in sides], fill=(DARK or (255, 248, 232, 64))[:3] + (int((DARK or (0, 0, 0, 64))[3] * alpha),))
        im.alpha_composite(lay)
    g0, g1 = gap_c - gap_w / 2, gap_c + gap_w / 2
    for i, (a, b) in enumerate(sides):
        L = float(np.linalg.norm(b - a)); n = int(L // pitch); nx, ny = inn[i]; ang = round(math.degrees(math.atan2(-nx, -ny)))
        for j in range(n):
            u = (j + 0.5) / n; c = i + u
            if gap_w > 0 and _arc_hit(c, 0.5 / n, g0, g1): continue
            p = a + (b - a) * u - np.array([nx, ny]) * (s / 2 + 1)
            sp = _fade(block_sprite((i * 5 + j * 2) % 6, LETTERS[(i * 9 + j) % 26], s, ang), alpha)
            im.alpha_composite(sp, (int(p[0] - sp.width / 2), int(p[1] - sp.height / 2)))
    for i in range(3):                                                    # угловые кубики
        a = sides[i][0]; bis = np.array(inn[i]) + np.array(inn[i - 1]); bis /= np.linalg.norm(bis)
        p = a - bis * (s * 0.95); ang = round(math.degrees(math.atan2(-bis[0], -bis[1])))
        sp = _fade(block_sprite((i * 3 + 1) % 6, LETTERS[(i * 7 + 3) % 26], s, ang), alpha)
        im.alpha_composite(sp, (int(p[0] - sp.width / 2), int(p[1] - sp.height / 2)))


# ---------------- #8 восковые мелки ----------------
_NOISE = {}
def _grain():
    if "g" not in _NOISE:
        rg = np.random.default_rng(3); n = rg.random((H, W)); _NOISE["g"] = Image.fromarray(np.where(n < 0.22, 110, 255).astype(np.uint8), "L")
    return _NOISE["g"]


_CRAY = {}
def crayon_poly(V, alpha=1.0, seed=0):
    """Слой W×H: бумажная заливка, тёмная подводка (для контраста с небом), 3 дрожащих штриха мелка на сторону, зерно воска.
    Кэш по числу сторон: рисунок «перерисовывается» только когда добавляется сторона."""
    key = (len(V), seed)
    if key not in _CRAY:
        _CRAY.clear(); n = len(V); rg = np.random.default_rng(seed + n * 17)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        ImageDraw.Draw(lay).polygon([tuple(map(float, v)) for v in V], fill=DARK or (255, 250, 238, 70))
        strokes = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(strokes)
        for i in range(n):
            a, b = np.array(V[i], float), np.array(V[(i + 1) % n], float); L = float(np.linalg.norm(b - a)); t = (b - a) / L; nn = np.array([-t[1], t[0]])
            col = CRAYON[i % len(CRAYON)]; m = max(4, int(L / 12))
            d.line([tuple(a - t * 3), tuple(b + t * 3)], fill=(40, 30, 60, 140), width=19)
            for w_, off, al in ((15, 0.0, 255), (8, 3.6, 255), (6, -3.8, 240)):
                pts = [tuple(a + (b - a) * (j / m) + nn * (off + rg.normal(0, 0.9)) + t * (rg.uniform(-5, 5) if j in (0, m) else 0)) for j in range(m + 1)]
                ds.line(pts, fill=col + (al,), width=w_, joint="curve")
        strokes.putalpha(ImageChops.multiply(strokes.getchannel("A"), _grain()))
        lay.alpha_composite(strokes); _CRAY[key] = lay
    return _fade(_CRAY[key], alpha)


# ---------------- #9 школьные часы ----------------
_DIAL = {}
def clock_dial(RC):
    """Циферблат под шарами: бумажный круг, 60 рисок, 12 цифр."""
    if RC not in _DIAL:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.ellipse((CX - RC, CY - RC, CX + RC, CY + RC), fill=DARK or (252, 248, 238, 64))
        for k in range(60):
            a = -math.pi / 2 + k * math.pi / 30; big = k % 5 == 0; r0, r1 = RC - (26 if big else 16), RC - 6
            d.line([(CX + r0 * math.cos(a), CY + r0 * math.sin(a)), (CX + r1 * math.cos(a), CY + r1 * math.sin(a))], fill=INK + (170 if big else 110,), width=5 if big else 2)
        f = ImageFont.truetype(F_TXT, 44)
        for k in range(1, 13):
            a = -math.pi / 2 + k * math.pi / 6; x, y = CX + (RC - 62) * math.cos(a), CY + (RC - 62) * math.sin(a); bb = d.textbbox((0, 0), str(k), font=f)
            d.text((x - (bb[0] + bb[2]) / 2, y - (bb[1] + bb[3]) / 2), str(k), font=f, fill=INK + (130,))
        _DIAL[RC] = lay
    return _DIAL[RC]


def clock_hands(im, ga, RC, alpha=1.0):
    """Минутная стрелка смотрит на дыру (дыра ходит как стрелка), часовая — на 8 (в школу к восьми)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); A = alpha
    for a, L, w_ in ((-math.pi / 2 + 8 * math.pi / 6, RC * 0.5, 16), (ga, RC * 0.8, 10)):
        x, y = CX + L * math.cos(a), CY + L * math.sin(a); bx, by = CX - 0.12 * L * math.cos(a), CY - 0.12 * L * math.sin(a)
        d.line([(bx, by), (x, y)], fill=HAND + (int(120 * A),), width=w_)
        d.ellipse((x - w_ / 2, y - w_ / 2, x + w_ / 2, y + w_ / 2), fill=HAND + (int(120 * A),))
    d.ellipse((CX - 16, CY - 16, CX + 16, CY + 16), fill=(214, 58, 58, int(210 * A))); d.ellipse((CX - 6, CY - 6, CX + 6, CY + 6), fill=(255, 236, 220, int(230 * A)))
    im.alpha_composite(lay)


def clock_rim(im, ga, gap, RC, alpha=1.0):
    """Красный обод снаружи стенки (внутренняя кромка = стенка), без дуги-дыры; круглые торцы."""
    a0 = ga + gap / 2; a1 = ga + 2 * math.pi - gap / 2; th = np.linspace(a0, a1, 240); A = alpha
    P = lambda r: [(CX + r * math.cos(t), CY + r * math.sin(t)) for t in th]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for r, col, w_ in ((RC + 11, (30, 8, 12, int(90 * A)), 26), (RC + 10, (150, 30, 36, int(255 * A)), 22), (RC + 10, (214, 58, 58, int(255 * A)), 16),
                       (RC + 6, (240, 110, 104, int(255 * A)), 4), (RC + 1, (255, 246, 236, int(230 * A)), 2)):
        d.line(P(r), fill=col, width=w_, joint="curve")
    if gap > 0:
        for a in (a0, a1):
            x, y = CX + (RC + 10) * math.cos(a), CY + (RC + 10) * math.sin(a); d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(214, 58, 58, int(255 * A)))
            d.ellipse((x - 4, y - 6, x + 3, y + 1), fill=(255, 190, 180, int(200 * A)))
    hl = [p for p, t in zip(P(RC + 12), th) if math.cos(t - math.radians(225)) > 0.6]   # блик сверху слева
    if len(hl) > 1: d.line(hl, fill=(255, 196, 186, int(200 * A)), width=3, joint="curve")
    im.alpha_composite(lay)
