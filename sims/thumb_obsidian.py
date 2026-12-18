"""Обложка: обычная пила vs лазерная по радужному обсидиану. Слева сломанная стальная пила, обсидиан цел (0%),
справа огромная лазерная пила утоплена в плиту наполовину, рез насквозь, фонтан искр (100%).
python3 thumb_obsidian.py out/thumb_obsidian_v1.jpg"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import laser_saw as LS

W, H, K = 1280, 720, 2
FB = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"
MID = 640
TOP = 430                     # верх плиты (1x)
YEL = (255, 214, 10)


def hsv2rgb(h, s, v):
    """Векторный HSV → RGB (0..1)."""
    h = (h % 1) * 6; i = np.floor(h).astype(int) % 6; f = h - np.floor(h)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    r = np.choose(i, [v, q, p, p, t, v]); g = np.choose(i, [t, v, v, q, p, p]); b = np.choose(i, [p, p, t, v, v, q])
    return np.dstack([r, g, b])


def glow(im, fn, rad, times=1):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(g)); g = g.filter(ImageFilter.GaussianBlur(rad * K))
    for _ in range(times): im.alpha_composite(g)


def text(im, xy, parts, size, gcol=None):
    """Толстый текст из цветных кусков, по центру xy: чёрная обводка, тень, свечение."""
    f = ImageFont.truetype(FB, size * K); d = ImageDraw.Draw(im); sw = max(10, size // 7) * K
    wsum = sum(d.textlength(s, font=f) for s, _ in parts); x = xy[0] * K - wsum / 2; y = xy[1] * K
    pos = []
    for s, col in parts: pos.append((x, s, col)); x += d.textlength(s, font=f)
    glow(im, lambda g: [g.text((px, y), s, font=f, anchor="lm", fill=(gcol or col) + (170,), stroke_width=sw,
                               stroke_fill=(gcol or col) + (170,)) for px, s, col in pos], 16)
    d = ImageDraw.Draw(im)
    for px, s, col in pos: d.text((px, y + 8 * K), s, font=f, anchor="lm", fill=(0, 0, 0, 220), stroke_width=sw, stroke_fill=(0, 0, 0, 220))
    for px, s, col in pos: d.text((px, y), s, font=f, anchor="lm", fill=col + (255,), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    # жёлтым — лёгкий верхний блик на заливке
    return wsum / K


def obsidian(alpha=255, seed=1):
    """Плита радужного обсидиана во весь кадр снизу: чёрное стекло, радужные переливы, глянцевая фаска, блики."""
    h = (H - TOP) * K; w = W * K
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / K; yy = yy + TOP
    rng = np.random.default_rng(seed)
    # «раковистые» волны: несколько синусов + искажение
    warp = 18 * np.sin(xx / 97 + yy / 41) + 11 * np.sin(xx / 53 - yy / 29 + 1.3)
    band = (np.sin((xx + warp) / 38 + (yy - TOP) / 23) * 0.5 + 0.5) ** 3
    band2 = (np.sin((xx * 0.7 - warp * 1.3) / 61 - (yy - TOP) / 17 + 2.0) * 0.5 + 0.5) ** 4
    broad = (np.sin((xx - warp * 2) / 140 + (yy - TOP) / 70 + 0.5) * 0.5 + 0.5) ** 2
    sheen = np.clip(broad * 0.55 + band * 0.35 + band2 * 0.25, 0, 1)
    depth = np.clip((yy - TOP) / (H - TOP), 0, 1)
    sheen *= (0.35 + 0.65 * np.exp(-((depth - 0.35) / 0.4) ** 2))
    hue = (xx / 900 + (yy - TOP) / 380 + 0.08 * np.sin(xx / 120)) % 1
    rain = hsv2rgb(hue, 0.85 * np.ones_like(hue), np.ones_like(hue)) * 255
    base = np.array([15, 12, 22], np.float32)
    rgb = base + rain * sheen[..., None] * 0.42
    # глянцевая фаска сверху
    bev = np.exp(-((yy - TOP - 3) / 3.0) ** 2) + 0.45 * np.exp(-((yy - TOP - 12) / 7.0) ** 2)
    rgb = rgb * (1 - np.clip(bev, 0, 1)[..., None] * 0.6) + np.array([235, 240, 255]) * np.clip(bev, 0, 1)[..., None] * 0.9
    # мягкие белые отражения (вытянутые)
    for _ in range(7):
        cx, cy = rng.uniform(40, W - 40), rng.uniform(TOP + 40, H - 30); sx, sy = rng.uniform(40, 120), rng.uniform(5, 12)
        a = rng.uniform(-0.35, 0.35); dx, dy = xx - cx, yy - cy
        u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a)
        r = np.exp(-((u / sx) ** 2 + (v / sy) ** 2)) * rng.uniform(0.25, 0.5)
        rgb = rgb * (1 - r[..., None]) + 255 * r[..., None]
    # затемнение книзу
    rgb *= (1 - 0.35 * depth)[..., None]
    a = np.full((h, w), alpha, np.float32)
    return Image.fromarray(np.dstack([rgb.clip(0, 255), a]).astype(np.uint8), "RGBA")


def broken_saw(R, spin, missing, seed=3):
    """Сломанная стальная пила: выбиты зубья, трещина, токарный блеск, анизотропный блик. R в пикселях 2x."""
    M = int(R * 1.2); n = 2 * M; c = M; lay = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); pts = []
    T = 24; st = 2 * math.pi / T
    for i in range(T):
        a0 = spin + i * st
        prof = ((0.0, 0.80), (0.35, 0.86), (0.78, 1.0), (0.84, 0.97), (0.92, 0.84)) if i not in missing else \
               ((0.0, 0.80), (0.3, 0.83), (0.5, 0.80), (0.7, 0.84), (0.92, 0.81))                    # обломанный зуб
        for u, rr in prof: pts.append((c + R * rr * math.cos(a0 + u * st), c + R * rr * math.sin(a0 + u * st)))
    mask = Image.new("L", (n, n), 0); ImageDraw.Draw(mask).polygon(pts, fill=255)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - c; rr = np.hypot(xx, yy) / R; ang = np.arctan2(yy, xx)
    rng = np.random.default_rng(seed)
    lathe = 0.5 + 0.5 * np.sin(rr * 260) * 0.35 + 0.15 * np.sin(rr * 41 + 1)            # токарные кольца
    aniso = np.cos(2 * (ang + 0.75)) ** 8 * 1.0 + 0.6 * np.cos(2 * (ang - 0.9)) ** 30     # анизотропные лучи блика
    g = 105 + 55 * lathe + 120 * aniso * (0.35 + 0.65 * rr)
    g = g + rng.normal(0, 4, g.shape)
    rgb = np.dstack([g * 0.97, g * 1.0, g * 1.07])
    edge = np.clip((rr - 0.78) / 0.2, 0, 1)                                              # зубья темнее, чуть синие
    rgb = rgb * (1 - 0.25 * edge[..., None])
    body = Image.fromarray(np.dstack([rgb.clip(0, 255), np.array(mask)]).astype(np.uint8), "RGBA")
    lay.alpha_composite(body); d = ImageDraw.Draw(lay)
    d.line(pts + [pts[0]], fill=(230, 236, 248, 255), width=max(2, int(R * 0.012)))
    # ободок у прорезей и отверстия
    for k in range(4):
        a = spin + 0.4 + k * math.pi / 2; x, y = c + R * 0.5 * math.cos(a), c + R * 0.5 * math.sin(a); hr = R * 0.085
        d.ellipse((x - hr, y - hr, x + hr, y + hr), fill=(20, 22, 30, 255), outline=(200, 205, 215, 255), width=3)
    for k in range(T):                                                                    # прорези-компенсаторы
        if k % 6: continue
        a = spin + k * st + st * 0.15; x0, y0 = c + R * 0.80 * math.cos(a), c + R * 0.80 * math.sin(a)
        x1, y1 = c + R * 0.66 * math.cos(a + 0.03), c + R * 0.66 * math.sin(a + 0.03)
        d.line((x0, y0, x1, y1), fill=(18, 20, 28, 255), width=int(R * 0.022))
    d.ellipse((c - R * .17, c - R * .17, c + R * .17, c + R * .17), fill=(70, 72, 84, 255), outline=(225, 228, 236, 255), width=4)
    d.ellipse((c - R * .07, c - R * .07, c + R * .07, c + R * .07), fill=(12, 12, 18, 255))
    # трещина: от обода к ступице, зигзаг с ответвлением
    ca = spin + 2.35 * st + 0.0
    cpts = []; r = 0.93
    while r > 0.2:
        a = ca + rng.uniform(-0.07, 0.07); cpts.append((c + R * r * math.cos(a), c + R * r * math.sin(a))); r -= rng.uniform(0.06, 0.1)
    d.line(cpts, fill=(8, 8, 12, 255), width=int(R * 0.03), joint="curve")
    d.line([(x + 3, y + 3) for x, y in cpts], fill=(220, 226, 240, 170), width=2)
    bx, by = cpts[3]; b2 = [(bx, by)]; a = ca + 0.35
    for j in range(4): b2.append((b2[-1][0] + R * 0.07 * math.cos(a + j * 0.2), b2[-1][1] + R * 0.07 * math.sin(a + j * 0.2)))
    d.line(b2, fill=(8, 8, 12, 255), width=int(R * 0.016), joint="curve")
    # вырванный кусок у начала трещины
    a = ca; chunk = [(c + R * 1.0 * math.cos(a - 0.09), c + R * 1.0 * math.sin(a - 0.09)), (c + R * 0.84 * math.cos(a - 0.04), c + R * 0.84 * math.sin(a - 0.04)),
                     (c + R * 0.88 * math.cos(a + 0.05), c + R * 0.88 * math.sin(a + 0.05)), (c + R * 1.02 * math.cos(a + 0.1), c + R * 1.02 * math.sin(a + 0.1))]
    m2 = ImageDraw.Draw(lay); m2.polygon(chunk, fill=(0, 0, 0, 0))
    return lay, c


def star(d, x, y, s, a=255):
    for ang, ln in ((0, 1.0), (math.pi / 2, 1.0), (math.pi / 4, 0.4), (-math.pi / 4, 0.4)):
        dx, dy = math.cos(ang) * s * ln, math.sin(ang) * s * ln
        d.line((x - dx, y - dy, x + dx, y + dy), fill=(255, 255, 255, a), width=max(2, int(s * 0.07)))
    d.ellipse((x - s * .12, y - s * .12, x + s * .12, y + s * .12), fill=(255, 255, 255, a))


def make(out):
    rng = np.random.default_rng(7)
    im = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 255))
    yy, xx = np.mgrid[0:H * K, 0:W * K].astype(np.float32) / K
    # фон: слева холодный, справа тёмно-бордовый
    left = np.dstack([10 + 18 * np.exp(-((xx - 320) ** 2 + (yy - 230) ** 2) / 2 / 260 ** 2),
                      16 + 32 * np.exp(-((xx - 320) ** 2 + (yy - 230) ** 2) / 2 / 260 ** 2),
                      28 + 60 * np.exp(-((xx - 320) ** 2 + (yy - 230) ** 2) / 2 / 260 ** 2)])
    right = np.dstack([14 + 70 * np.exp(-((xx - 960) ** 2 + (yy - 380) ** 2) / 2 / 300 ** 2), 6 + 6 * np.exp(-((xx - 960) ** 2) / 2 / 300 ** 2), 10 + 0 * xx])
    bg = np.where((xx < MID)[..., None], left, right)
    im = Image.fromarray(np.dstack([bg.clip(0, 255), np.full(xx.shape, 255)]).astype(np.uint8), "RGBA")

    # ---------------- ЛЕВАЯ ПОЛОВИНА ----------------
    L = Image.new("RGBA", im.size, (0, 0, 0, 0))
    glow(L, lambda d: d.ellipse((120 * K, 40 * K, 520 * K, 440 * K), fill=(90, 150, 255, 70)), 60)       # холодный свет
    L.alpha_composite(obsidian(255, seed=2), (0, TOP * K))
    RL = 200; tilt = -0.16
    saw, c = broken_saw(RL * K, 0.12, missing={3, 4, 9, 15, 16, 20})
    saw = saw.rotate(math.degrees(tilt), resample=Image.BICUBIC)
    sx, sy = 320, TOP - 190
    # тень на плите
    glow(L, lambda d: d.ellipse((150 * K, (TOP - 6) * K, 490 * K, (TOP + 16) * K), fill=(0, 0, 0, 200)), 8)
    L.alpha_composite(saw, (int(sx * K - c), int(sy * K - c)))
    d = ImageDraw.Draw(L)
    # отлетевшие обломки зубьев
    for (fx, fy, fa, fs) in ((95, 395, 0.6, 16), (548, 405, -0.9, 13), (520, 360, 2.1, 10), (130, 418, 1.4, 9)):
        tri = [(fx + fs * math.cos(fa + k * 2.2), fy + fs * math.sin(fa + k * 2.2) * 0.8) for k in range(3)]
        d.polygon([(x * K, y * K) for x, y in tri], fill=(150, 155, 168, 255), outline=(235, 240, 250, 255))
    # царапины-блики в точке контакта (обсидиан цел)
    for x in (300, 322, 344):
        glow(L, lambda g, x=x: g.ellipse(((x - 8) * K, (TOP - 4) * K, (x + 8) * K, (TOP + 4) * K), fill=(255, 255, 255, 220)), 3)
    d = ImageDraw.Draw(L)
    for x, s in ((300, 10), (330, 14), (352, 8)):
        star(d, x * K, (TOP + 2) * K, s * K, 230)
    # звёздочка-отблеск на ободе + блик на ступице
    glow(L, lambda g: g.ellipse((165 * K, 125 * K, 205 * K, 165 * K), fill=(200, 225, 255, 200)), 10)
    d = ImageDraw.Draw(L); star(d, 185 * K, 145 * K, 34 * K); star(d, 400 * K, 315 * K, 16 * K, 220)
    la = np.array(L); la[:, MID * K:, 3] = 0; im.alpha_composite(Image.fromarray(la))

    # ---------------- ПРАВАЯ ПОЛОВИНА ----------------
    Rr = Image.new("RGBA", im.size, (0, 0, 0, 0))
    glow(Rr, lambda d: d.ellipse((700 * K, 120 * K, 1220 * K, 640 * K), fill=(255, 20, 30, 120)), 70)    # красный ореол
    RS = 235; cx, cy = 960, TOP
    lay, lc = LS.saw_sprite(RS * K, 0.3, glow=1.0)
    Rr.alpha_composite(lay, (int(cx * K - lc), int(cy * K - lc)))
    Rr.alpha_composite(obsidian(225, seed=5), (0, TOP * K))
    # раскалённая дуга скрытой половины диска
    bb = ((cx - RS) * K, (cy - RS) * K, (cx + RS) * K, (cy + RS) * K)
    glow(Rr, lambda d: d.arc(bb, 0, 180, fill=(255, 40, 20, 255), width=34 * K), 14, 2)
    glow(Rr, lambda d: d.arc(bb, 0, 180, fill=(255, 150, 40, 255), width=10 * K), 4, 2)
    ImageDraw.Draw(Rr).arc(bb, 0, 180, fill=(255, 240, 200, 255), width=4 * K)
    # рез насквозь — от низа диска до низа плиты
    glow(Rr, lambda d: d.rectangle(((cx - 10) * K, (cy + RS - 4) * K, (cx + 10) * K, H * K), fill=(255, 50, 20, 255)), 10)
    ImageDraw.Draw(Rr).rectangle(((cx - 3) * K, (cy + RS) * K, (cx + 3) * K, H * K), fill=(255, 240, 200, 255))
    # раскалённые точки выхода зубьев
    for ex, s in ((cx + RS, 1.0), (cx - RS, 0.6)):
        glow(Rr, lambda d, ex=ex, s=s: d.ellipse(((ex - 45 * s) * K, (TOP - 30 * s) * K, (ex + 45 * s) * K, (TOP + 30 * s) * K), fill=(255, 200, 80, 255)), 12, 2)
    # искры
    sp = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sp)
    cols = [(255, 255, 240), (255, 240, 150), (255, 200, 60), (255, 140, 30), (255, 70, 20)]
    for i in range(420):
        right_src = rng.random() < 0.78
        ox, oy = (cx + RS - 6, TOP - 4) if right_src else (cx - RS + 6, TOP - 4)
        if right_src: ang = rng.uniform(-math.pi * 0.62, -math.pi * 0.08)     # вверх и вправо/влево
        else: ang = rng.uniform(-math.pi * 0.95, -math.pi * 0.6)
        dist = rng.uniform(10, 380) ** 1.0; L0 = rng.uniform(14, 70)
        x0, y0 = ox + math.cos(ang) * dist, oy + math.sin(ang) * dist + 0.0005 * dist ** 2
        x1, y1 = x0 + math.cos(ang) * L0, y0 + math.sin(ang) * L0
        ci = min(4, int(dist / 90 + rng.uniform(0, 1.3)))
        w = max(1, int(rng.uniform(1.5, 4.5) * K * (1 - ci * 0.12)))
        sd.line((x0 * K, y0 * K, x1 * K, y1 * K), fill=cols[ci] + (255,), width=w)
    Rr.alpha_composite(sp.filter(ImageFilter.GaussianBlur(7 * K)))
    Rr.alpha_composite(sp.filter(ImageFilter.GaussianBlur(2 * K)))
    Rr.alpha_composite(sp)
    # осколки обсидиана
    d = ImageDraw.Draw(Rr)
    for i in range(11):
        src = (cx + RS, TOP) if rng.random() < 0.75 else (cx - RS, TOP)
        a = rng.uniform(-math.pi * 0.55, -math.pi * 0.1) if src[0] > cx else rng.uniform(-math.pi * 0.9, -math.pi * 0.65)
        dist = rng.uniform(50, 200); s = rng.uniform(7, 15)
        x, y = src[0] + math.cos(a) * dist, src[1] + math.sin(a) * dist; r0 = rng.uniform(0, 6)
        tri = [((x + s * rng.uniform(0.5, 1.2) * math.cos(r0 + k * 1.57)) * K, (y + s * rng.uniform(0.4, 1.0) * math.sin(r0 + k * 1.57)) * K) for k in range(4)]
        hh = rng.uniform(0, 1); ec = tuple(int(200 + 55 * v) for v in hsv2rgb(np.array([[hh]]), np.array([[0.5]]), np.array([[1.0]]))[0, 0])
        d.polygon(tri, fill=(14, 10, 22, 255), outline=ec + (255,), width=2 * K)
    ra = np.array(Rr); ra[:, :MID * K, 3] = 0; im.alpha_composite(Image.fromarray(ra))

    # ---------------- РАЗДЕЛИТЕЛЬ ----------------
    glow(im, lambda d: d.rectangle(((MID - 6) * K, 0, (MID + 6) * K, H * K), fill=(255, 220, 30, 255)), 10)
    ImageDraw.Draw(im).rectangle(((MID - 3) * K, 0, (MID + 3) * K, H * K), fill=(255, 245, 160, 255))

    # ---------------- ТЕКСТ ----------------
    text(im, (320, 70), [("NORMAL SAW", (255, 255, 255))], 72, gcol=(120, 190, 255))
    text(im, (960, 70), [("LASER SAW", YEL)], 84)
    text(im, (320, 630), [("0%", YEL)], 130)
    text(im, (960, 630), [("100%", YEL)], 130)

    im.convert("RGB").resize((W, H), Image.LANCZOS).save(out, quality=92)


if __name__ == "__main__":
    make(sys.argv[1] if len(sys.argv) > 1 else "out/thumb_obsidian_v1.jpg")
