"""Превью «1 BALL | 9999+ BALLS»: слева лазерный меч в круге и один моти-шарик, справа круг, плотно набитый шариками;
цвета шариков складываются в фиолетовый градиент, а в нём читается силуэт дамы в купальнике."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2                                         # рисуем в 2x, потом уменьшаем
W, H = 1280 * S, 720 * S
F_BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
R = 282 * S; CY = 410 * S; LX, RX = 320 * S, 960 * S


def catmull(pts, n=10):
    P = np.array(pts, float); P = np.vstack([P[-1], P, P[0], P[1]]); out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out


BODY = [(-1.8, 12), (-2.4, 15), (-6.5, 16.2), (-8.6, 17.6), (-8.0, 21), (-8.3, 24), (-7.8, 28), (-6.6, 32), (-5.8, 36), (-6.8, 41),
        (-8.8, 46), (-9.2, 50), (-8.6, 56), (-7.4, 63), (-6.0, 71), (-5.6, 76), (-5.2, 84), (-4.2, 92), (-3.6, 96), (-4.8, 99.2), (-1.6, 99.6),
        (-1.8, 95), (-2.3, 86), (-2.0, 76), (-1.0, 66), (-0.2, 57.5), (0.6, 57.5), (1.6, 66), (2.0, 75), (1.1, 85), (0.6, 94), (0.8, 99.6),
        (3.8, 99.2), (3.0, 95), (4.0, 86), (5.3, 76), (6.9, 68), (8.7, 58), (10.1, 50), (10.2, 46), (9.0, 41), (6.6, 36), (7.2, 32),
        (8.4, 28), (8.9, 24), (8.4, 21), (9.2, 18.4), (7.0, 16.2), (2.4, 15), (1.8, 12)]
HAIR = [(-5.4, 6), (-4.4, 0.4), (-0.2, -1.0), (3.8, 0.2), (6.2, 3.4), (7.0, 8.5), (7.4, 14), (8.8, 19), (10.6, 24.5), (11.4, 29.5),
        (9.4, 28.5), (8.0, 25.5), (6.4, 21), (5.0, 16.5), (4.0, 12.5), (2.6, 9.0), (-1.0, 4.6), (-3.4, 6.6), (-4.4, 9.0)]


def figure_masks(size, cx, top, sc, kx=1.38):
    """Маски силуэта (тело/волосы/купальник) в координатах холста; высота фигуры = 100 единиц * sc, ширина ×kx."""
    sy = sc; sc = sc * kx
    def tp(p): return (cx + p[0] * sc, top + p[1] * sy)
    body = Image.new("L", size, 0); d = ImageDraw.Draw(body)
    d.polygon([tp(p) for p in catmull(BODY, 8)], fill=255)
    hx, hy = tp((0.3, 7.0)); d.ellipse((hx - 3.6 * sc, hy - 5.6 * sy, hx + 3.6 * sc, hy + 5.6 * sy), fill=255)
    def limb(a, b, wd):
        A, B = tp(a), tp(b); d.line([A, B], fill=255, width=int(wd * sc))
        for P in (A, B): d.ellipse((P[0] - wd * sc / 2, P[1] - wd * sc / 2, P[0] + wd * sc / 2, P[1] + wd * sc / 2), fill=255)
    limb((-7.6, 18.5), (-13.2, 6.0), 3.4); limb((-13.2, 6.0), (-4.0, 2.6), 2.7)          # рука за головой
    limb((8.4, 18.8), (15.2, 30.5), 3.2); limb((15.2, 30.5), (10.2, 42.5), 2.6)          # рука на бедре
    hair = Image.new("L", size, 0); ImageDraw.Draw(hair).polygon([tp(p) for p in catmull(HAIR, 8)], fill=255)
    suit = Image.new("L", size, 0); g = ImageDraw.Draw(suit)
    for sx in (-1, 1):
        cx_, cy_ = tp((sx * 3.7 + 0.2, 24.6)); g.ellipse((cx_ - 3.9 * sc, cy_ - 3.0 * sc, cx_ + 3.9 * sc, cy_ + 3.0 * sc), fill=255)
    g.polygon([tp(p) for p in catmull([(-8.7, 45.6), (10.0, 45.6), (6.4, 50.5), (1.4, 57.0), (-0.9, 57.0), (-6.2, 50.5)], 6)], fill=255)
    face = Image.new("L", size, 0); hx, hy = tp((0.0, 7.6))
    ImageDraw.Draw(face).ellipse((hx - 2.9 * sc, hy - 4.4 * sy, hx + 2.9 * sc, hy + 4.6 * sy), fill=255)
    m = np.asarray(body, float) / 255; h = np.asarray(hair, float) / 255 * (1 - np.asarray(face, float) / 255); s = np.asarray(suit, float) / 255 * m
    blur = lambda a, k=0.6: np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sy * k)), float) / 255
    fig = np.maximum(m, h); ring = np.clip(blur(fig, 2.2) * 3, 0, 1) * (1 - fig)        # тёмная кайма вокруг силуэта
    return blur(fig), blur(h), blur(s), blur(ring, 0.8)


def lerp(a, b, t): return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def grad(stops, t):
    t = min(1, max(0, t))
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1: return lerp(c0, c1, (t - t0) / (t1 - t0 + 1e-9))
    return stops[-1][1]


BG = [(0, (125, 95, 255)), (0.45, (165, 90, 245)), (1, (235, 105, 210))]          # фон: сине-фиолетовый → лиловый → розовый
SKIN = [(0, (255, 236, 246)), (1, (255, 196, 222))]                               # кожа: почти белый → нежно-розовый
HAIRC = (58, 22, 96); SUITC = (255, 50, 140)


def ball_sprite(r, col):
    N = int(2 * r * 4); yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1; rr = np.sqrt(xx * xx + yy * yy)
    a = np.clip((1 - rr) * N / 2, 0, 1); sh = 1 - 0.22 * np.clip((rr - 0.6) / 0.4, 0, 1) + 0.18 * np.exp(-((xx + 0.35) ** 2 + (yy + 0.35) ** 2) / 0.08)
    rgb = np.clip(np.array(col, float)[None, None] * sh[..., None], 0, 255)
    return Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), "RGBA").resize((int(2 * r), int(2 * r)), Image.LANCZOS)


def glow_ring(im, cx, cy, r, col, w=4 * S):
    halo = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(halo).ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (125,), width=w * 7)
    im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(20 * S)))                       # лёгкое свечение круга
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (150,), width=w * 4); lay = lay.filter(ImageFilter.GaussianBlur(10 * S))
    d = ImageDraw.Draw(lay); d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 255), width=w)
    im.alpha_composite(lay)


def saber(im, cx, cy, L, ang, c1=(190, 90, 255), c2=(60, 210, 255), k=S, ext=1.0):
    """Двойной световой меч с рукоятью в центре; ext — доля выдвинутого клинка (0..1, анимация включения)."""
    u = np.array([math.cos(ang), math.sin(ang)]); M = int(L + 60 * k); ox, oy = int(cx) - M, int(cy) - M
    lay = Image.new("RGBA", (2 * M, 2 * M), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); C = np.array([cx - ox, cy - oy], float)
    hl = 34 * k; segs = [(C + sg * u * hl, C + sg * u * (hl + (L - hl) * ext), c) for sg, c in ((1, c1), (-1, c2))] if ext > 0.01 else []
    bl = Image.new("RGBA", (2 * M, 2 * M), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)                # лёгкое свечение клинка вокруг
    for a, b, c in segs: bd.line([tuple(a), tuple(b)], fill=c + (105,), width=int(64 * k))
    bl = bl.filter(ImageFilter.GaussianBlur(26 * k))
    im.alpha_composite(bl, (ox, oy)) if ox >= 0 and oy >= 0 else im.alpha_composite(bl.crop((max(0, -ox), max(0, -oy), 2 * M, 2 * M)), (max(0, ox), max(0, oy)))
    for a, b, c in segs: d.line([tuple(a), tuple(b)], fill=c + (255,), width=int(26 * k))
    lay = lay.filter(ImageFilter.GaussianBlur(14 * k)); d = ImageDraw.Draw(lay)
    for a, b, c in segs:
        d.line([tuple(a), tuple(b)], fill=lerp(c, (255, 255, 255), 0.35) + (255,), width=int(13 * k))
        d.line([tuple(a), tuple(b)], fill=(255, 255, 255, 255), width=max(2, int(6 * k)))
        d.ellipse((b[0] - 6 * k, b[1] - 6 * k, b[0] + 6 * k, b[1] + 6 * k), fill=(255, 255, 255, 255))
    n = np.array([-u[1], u[0]]); P = [C + s1 * u * hl + s2 * n * 9 * k for s1, s2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
    d.polygon([tuple(p) for p in P], fill=(150, 156, 172, 255), outline=(60, 62, 72, 255))
    for f in np.linspace(-0.7, 0.7, 6):
        q = C + u * hl * f; d.line([tuple(q - n * 9 * k), tuple(q + n * 9 * k)], fill=(70, 72, 84, 255), width=max(1, int(3 * k)))
    im.alpha_composite(lay, (ox, oy)) if ox >= 0 and oy >= 0 else im.alpha_composite(lay.crop((max(0, -ox), max(0, -oy), 2 * M, 2 * M)), (max(0, ox), max(0, oy)))


def mochi_ball(im, x, y, r, col):
    sp = ball_sprite(r, col); d = ImageDraw.Draw(sp); N = sp.width; ink = (30, 18, 34, 255)
    for sx in (-1, 1):
        ex = N / 2 + sx * N * 0.2; d.ellipse((ex - N * .07, N * .47 - N * .07, ex + N * .07, N * .47 + N * .07), fill=ink)
        bx = N / 2 + sx * N * 0.31; d.ellipse((bx - N * .08, N * .6 - N * .04, bx + N * .08, N * .6 + N * .04), fill=(255, 120, 150, 120))
    d.arc((N / 2 - N * .08, N * .5 - N * .08, N / 2 + N * .08, N * .5 + N * .08), 25, 155, fill=ink, width=max(2, N // 22))
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.ellipse((x - r * 1.8, y - r * 1.8, x + r * 1.8, y + r * 1.8), fill=col + (110,)); lay = lay.filter(ImageFilter.GaussianBlur(r * 0.6))
    im.alpha_composite(lay); im.alpha_composite(sp, (int(x - r), int(y - r)))


def label(im, cx, txt, fill, glow=None, stroke=3, ga=170):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(F_BLACK, 86 * S); w = d.textlength(txt, font=f); x = cx - w / 2; y = 22 * S
    if glow:                                                                                   # лёгкое свечение за обводкой
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text((x, y), txt, font=f, fill=glow + (ga,), stroke_width=(stroke + 3) * S, stroke_fill=glow + (ga,))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(13 * S)))
    ImageDraw.Draw(im).text((x, y), txt, font=f, fill=fill, stroke_width=stroke * S, stroke_fill=(0, 0, 0))


def make(out, saber_right=True, br=7.0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    # --- правая сторона: шарики плотной укладкой, цвет из градиента + силуэт ---
    top = CY - R + 30 * S; sc = (2 * R - 60 * S) / 100.0; fx = RX - 1.6 * sc
    body, hair, suit, ring = figure_masks((W, H), fx, top, sc)
    r = br * S; dx = 2 * r * 1.005; dy = dx * math.sqrt(3) / 2; rng = np.random.default_rng(4); cache = {}
    j = 0
    for yy in np.arange(CY - R, CY + R, dy):
        off = (j % 2) * dx / 2; j += 1
        for xx in np.arange(RX - R + off, RX + R, dx):
            if (xx - RX) ** 2 + (yy - CY) ** 2 > (R - r - 3 * S) ** 2: continue
            x_, y_ = xx + rng.normal(0, 0.4 * S), yy + rng.normal(0, 0.4 * S); ix, iy = int(x_), int(y_)
            t = (y_ - (CY - R)) / (2 * R) * 0.8 + (x_ - (RX - R)) / (2 * R) * 0.2
            c = grad(BG, t + rng.normal(0, 0.035))
            mb, mh, ms = body[iy, ix], hair[iy, ix], suit[iy, ix]
            mb = min(1, max(0, (mb - 0.3) / 0.35)); mh = min(1, max(0, (mh - 0.3) / 0.35)); ms = min(1, max(0, (ms - 0.3) / 0.35))
            c = lerp(c, (40, 18, 80), 0.55 * ring[iy, ix])
            if mb > 0.02:
                fc = grad(SKIN, (y_ - top) / (100 * sc))
                fc = lerp(fc, HAIRC, mh); fc = lerp(fc, SUITC, ms); c = lerp(c, fc, mb)
            c = tuple(int(min(255, max(0, v * rng.uniform(0.95, 1.05)))) for v in c)
            key = (c[0] // 6, c[1] // 6, c[2] // 6)
            if key not in cache: cache[key] = ball_sprite(r, (key[0] * 6 + 3, key[1] * 6 + 3, key[2] * 6 + 3))
            im.alpha_composite(cache[key], (int(x_ - r), int(y_ - r)))
    glow_ring(im, RX, CY, R + 4 * S, (190, 120, 255))
    if saber_right: saber(im, RX, CY, R - 12 * S, math.radians(-28))
    # --- левая сторона ---
    glow_ring(im, LX, CY, R + 4 * S, (150, 170, 255))
    saber(im, LX, CY, R - 12 * S, math.radians(-28))
    mochi_ball(im, LX + 70 * S, CY - 175 * S, 22 * S, (255, 80, 120))
    d = ImageDraw.Draw(im); d.rectangle((W / 2 - 4 * S, 0, W / 2 + 4 * S, H), fill=(255, 255, 255, 255))
    label(im, LX, "1  BALL", (255, 255, 255))
    label(im, RX, "9999+ BALLS", (236, 214, 255), glow=(170, 90, 255))
    im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out, quality=92)


if __name__ == "__main__":
    o = sys.argv[1] if len(sys.argv) > 1 else "thumb_s2d.jpg"
    make(o.replace(".jpg", "_A.jpg"), saber_right=True); make(o.replace(".jpg", "_B.jpg"), saber_right=False)


# ---------- вариант 2: много мелких шариков, в градиенте проступает объёмный бюст (верх тела, топ с вырезом) ----------
def bust_field(N):
    """Карта цвета N×N для круга (u,v ∈ [-1,1]): плечи выходят за край, грудь — два освещённых эллипсоида, топ с V-вырезом.
    Все границы мягкие (smoothstep), цвета — сдвиг от того же градиента, чтобы рисунок сливался с фоном."""
    v, u = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1; au = np.abs(u)
    ss = lambda e0, e1, x: np.clip((x - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((x - e0) / (e1 - e0), 0, 1))
    L = np.array([-0.45, -0.6, 0.66]); L /= np.linalg.norm(L)
    tg = np.clip((v + 1) / 2 * 0.8 + (u + 1) / 2 * 0.2, 0, 1); g = np.zeros((N, N, 3))
    for (t0, c0), (t1, c1) in zip(BG, BG[1:]):
        k = np.clip((tg - t0) / (t1 - t0), 0, 1); m = (tg >= t0) & (tg <= t1)
        g[m] = (np.array(c0) + (np.array(c1) - np.array(c0)) * k[..., None])[m]
    sh = -0.64 + 0.26 * np.clip((au - 0.2) / 0.85, 0, 1) ** 0.75 - 0.7 / (1 + np.exp((au - 0.2) / 0.03))   # шея → плечи
    body = ss(-0.012, 0.012, v - sh)
    zt = np.sqrt(np.clip(1 - (u / 1.15) ** 2, 0.02, 1)); nt = np.dstack([u / 1.15, np.full_like(u, -0.2), zt]); nt /= np.linalg.norm(nt, axis=2)[..., None]
    I = np.clip(nt @ L, 0, 1) * 0.7 + 0.3
    for cx in (-0.34, 0.34):
        dx, dy = (u - cx) / 0.38, (v - 0.2) / 0.35; q = 1 - dx * dx - dy * dy
        nb = np.dstack([dx, dy, np.sqrt(np.clip(q, 0, 1))]); nb /= np.linalg.norm(nb, axis=2)[..., None]
        Ib = np.clip(nb @ L, 0, 1) * 0.8 + 0.2; wgt = ss(0.0, 0.12, q); I = I * (1 - wgt) + np.minimum(1, Ib) * wgt
        I = I * (1 - 0.32 * np.exp(-(q / 0.05) ** 2) * (dy > 0.2))                                          # тень под грудью
    I = I * (1 - 0.22 * np.exp(-(((v - (-0.5 + 0.08 * au)) / 0.025) ** 2)) * ss(0.06, 0.12, au) * (1 - ss(0.55, 0.7, au)))   # ключицы
    nl = np.where(au < 0.37, 0.12 - 1.55 * au, np.where(au < 0.52, sh + 0.02, -0.2 + 0.75 * (au - 0.52) ** 1.1))   # вырез, бретели, пройма
    top = ss(-0.015, 0.015, v - nl) * body * ss(0.0, 0.02, v - sh)
    skin = body * (1 - top)
    sk = (g + (np.array([255, 224, 240]) - g) * 0.52) * (0.52 + 0.55 * I)[..., None]
    tp = (g + (np.array([118, 40, 168]) - g) * 0.4) * (0.5 + 0.62 * I)[..., None]
    out = g * (1 - body)[..., None] + sk * skin[..., None] + tp * top[..., None]
    return np.clip(out, 0, 255)


MOCHI = (176, 112, 248)


def make_bust(out, saber_right=True, br=3.1, blur=1.6, partial=False):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); N = 2 * R; F = bust_field(N); rng = np.random.default_rng(4); cache = {}
    r = br * S; dx = 2 * r * 1.01; dy = dx * math.sqrt(3) / 2; j = 0
    for yy in np.arange(CY - R, CY + R, dy):
        off = (j % 2) * dx / 2; j += 1
        for xx in np.arange(RX - R + off, RX + R, dx):
            if (xx - RX) ** 2 + (yy - CY) ** 2 > (R - r - 3 * S) ** 2: continue
            x_, y_ = xx + rng.normal(0, 0.35 * S), yy + rng.normal(0, 0.35 * S)
            c = F[min(N - 1, int(y_ - (CY - R))), min(N - 1, int(x_ - (RX - R)))]
            c = tuple(int(min(255, max(0, v * rng.uniform(0.96, 1.04)))) for v in c); key = (c[0] // 5, c[1] // 5, c[2] // 5)
            if key not in cache: cache[key] = ball_sprite(r, (key[0] * 5 + 2, key[1] * 5 + 2, key[2] * 5 + 2))
            im.alpha_composite(cache[key], (int(x_ - r), int(y_ - r)))
    box = (RX - R, CY - R, RX + R, CY + R); reg = im.crop(box).filter(ImageFilter.GaussianBlur(blur * S))   # блюр поверх рисунка
    msk = Image.new("L", reg.size, 0); md = ImageDraw.Draw(msk)
    if partial:                                      # только центр груди, края чёткие, мягкий переход
        md.ellipse((0.22 * R, 0.55 * R, 1.78 * R, 1.6 * R), fill=255); msk = msk.filter(ImageFilter.GaussianBlur(0.16 * R))
        cm = Image.new("L", reg.size, 0); ImageDraw.Draw(cm).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
        from PIL import ImageChops; msk = ImageChops.multiply(msk, cm)
    else: md.ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
    im.paste(reg, box[:2], msk)
    glow_ring(im, RX, CY, R + 4 * S, (190, 120, 255))
    if saber_right: saber(im, RX, CY, R - 12 * S, math.radians(-28))
    glow_ring(im, LX, CY, R + 4 * S, (150, 170, 255)); saber(im, LX, CY, R - 12 * S, math.radians(-28))
    mochi_ball(im, LX + 70 * S, CY - 175 * S, 15 * S, MOCHI)
    ImageDraw.Draw(im).rectangle((W / 2 - 4 * S, 0, W / 2 + 4 * S, H), fill=(255, 255, 255, 255))
    label(im, LX, "1  BALL", (255, 255, 255), glow=(205, 190, 255))
    label(im, RX, "9999+ BALLS", (255, 214, 10), glow=(255, 196, 40), stroke=5)                # жёлтая с чёрной обводкой
    im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out, quality=92)
