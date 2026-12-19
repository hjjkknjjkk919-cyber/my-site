"""Тестовый кадр s2d02 №1: 3D-мухоловка в стеклянной сфере (псевдо-3D на PIL/numpy).
Запуск: python3 test3d_flytrap.py [out.jpg]"""
import math, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import s2d as S
from engine import W, H, CX, CY, R0

RNG = np.random.default_rng(7)
PAL = [(255, 120, 200), (191, 110, 255), (90, 200, 250), (120, 240, 200), (255, 200, 120), (255, 150, 150), (160, 150, 255)]
LIGHT = np.array([-0.55, -0.7, 0.55]); LIGHT /= np.linalg.norm(LIGHT)


@lru_cache(None)
def ball(r, ci, fog=1.0, face=False):
    """Объёмный моти-шарик: диффуз, мягкий rim-свет неона, блик, лёгкая приплюснутость снизу."""
    r = max(2, int(r)); n = 2 * r + 4; c = n / 2
    yy, xx = np.mgrid[0:n, 0:n].astype(float) + 0.5
    nx = (xx - c) / r; ny = (yy - c) / (r * 0.93)                 # моти чуть приплюснут
    d2 = nx * nx + ny * ny; m = np.clip((1.0 - np.sqrt(d2)) * r * 1.2, 0, 1)
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    dif = np.clip(nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2], 0, 1)
    rz = 2 * dif * nz - LIGHT[2]; spec = np.clip(rz, 0, 1) ** 28
    rim = (1 - nz) ** 2.5
    col = np.array(PAL[ci], float)
    rgb = col[None, None] * (0.22 + 0.9 * dif[..., None]) + rim[..., None] * np.array([200, 120, 255]) * 0.45
    rgb = rgb * fog + (1 - fog) * np.array([20, 18, 40]) + spec[..., None] * 255 * (0.6 + 0.4 * fog)
    a = np.clip(rgb, 0, 255).astype(np.uint8)
    im = Image.fromarray(np.dstack([a, (m * 255).astype(np.uint8)]), "RGBA")
    if face and r >= 9:                                             # рожица моти, как у маскота
        d = ImageDraw.Draw(im); e = r * 0.28; y = c + r * 0.02
        for s in (-1, 1): d.ellipse((c + s * e - r * 0.09, y - r * 0.12, c + s * e + r * 0.09, y + r * 0.12), fill=(30, 20, 40, 255))
        d.arc((c - r * 0.16, y + r * 0.05, c + r * 0.16, y + r * 0.3), 20, 160, fill=(30, 20, 40, 255), width=max(1, r // 9))
    return im


def grad_circle(R, w, c1=(191, 110, 255), c2=(60, 210, 255)):
    """Неоновое кольцо с градиентом по углу."""
    n = 2 * R + 80; lay = np.zeros((n, n, 4), np.uint8); c = n / 2
    yy, xx = np.mgrid[0:n, 0:n] - c; d = np.hypot(xx, yy); ang = (np.arctan2(yy, xx) + math.pi) / (2 * math.pi)
    k = (np.sin(ang * 2 * math.pi + 0.6) + 1) / 2
    col = np.array(c1)[None, None] * k[..., None] + np.array(c2)[None, None] * (1 - k[..., None])
    a = np.clip(1 - np.abs(d - R) / (w / 2), 0, 1)
    lay[..., :3] = col.astype(np.uint8); lay[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(lay, "RGBA"), int(c)


def glass_sphere(im, R):
    """Стеклянная сфера: тёмная внутренность, френелевский край, неоновый градиент-обод, блики."""
    n = 2 * R + 80; c = n / 2
    yy, xx = np.mgrid[0:n, 0:n] - c; d = np.hypot(xx, yy) / R
    inside = d < 1
    lay = np.zeros((n, n, 4), float)
    fres = np.where(inside, np.clip(d, 0, 1) ** 7, 0)
    ang = (np.arctan2(yy, xx) + math.pi) / (2 * math.pi); k = (np.sin(ang * 2 * math.pi + 0.6) + 1) / 2
    tint = np.array([191, 110, 255])[None, None] * k[..., None] + np.array([60, 210, 255])[None, None] * (1 - k[..., None])
    lay[..., :3] = tint; lay[..., 3] = fres * 150 + np.where(inside, 18, 0)
    L = Image.fromarray(np.clip(lay, 0, 255).astype(np.uint8), "RGBA")
    x0, y0 = int(CX - c), int(CY - c); im.alpha_composite(L, (x0, y0))
    ring, rc = grad_circle(R, 7)
    glow = ring.filter(ImageFilter.GaussianBlur(16)); im.alpha_composite(glow, (CX - rc, CY - rc)); im.alpha_composite(glow, (CX - rc, CY - rc))
    im.alpha_composite(ring, (CX - rc, CY - rc))
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(hl)     # блики стекла
    d.arc((CX - R * 0.86, CY - R * 0.86, CX + R * 0.86, CY + R * 0.86), 200, 255, fill=(255, 255, 255, 150), width=14)
    d.ellipse((CX - R * 0.55 - 16, CY - R * 0.62 - 10, CX - R * 0.55 + 16, CY - R * 0.62 + 10), fill=(255, 255, 255, 220))
    d.arc((CX - R * 0.9, CY - R * 0.9, CX + R * 0.9, CY + R * 0.9), 20, 50, fill=(160, 230, 255, 90), width=8)
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(5)))


def floor(im, R):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((CX - R * 0.9, CY + R + 8, CX + R * 0.9, CY + R + 60), fill=(150, 90, 255, 90))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(26)))


def lobe(cx, cy, ang, side, w=380, h=190, open_=0.42):
    """Створка ловушки: половина эллипса от шарнира; side=+1 верхняя, −1 нижняя. Возвращает внешний контур и край."""
    a0 = ang + side * open_
    pts = []
    for i in range(41):
        t = math.pi * i / 40; x = w / 2 * (1 - math.cos(t)); y = -side * h * math.sin(t) * (0.55 + 0.45 * math.sin(t))
        pts.append((cx + x * math.cos(a0) - y * math.sin(a0), cy + x * math.sin(a0) + y * math.cos(a0)))
    return pts


def fill_grad(lay, poly, c_in, c_out, center):
    m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    bx = m.getbbox();
    if not bx: return
    x0, y0, x1, y1 = bx; yy, xx = np.mgrid[y0:y1, x0:x1]
    dd = np.hypot(xx - center[0], yy - center[1]); k = np.clip(dd / max(1, dd.max()), 0, 1)[..., None]
    rgb = np.array(c_in)[None, None] * (1 - k) + np.array(c_out)[None, None] * k
    g = Image.fromarray(np.dstack([rgb.astype(np.uint8), np.array(m.crop(bx))]), "RGBA")
    lay.alpha_composite(g, (x0, y0))


def shell(hx, hy, ang, side, w, h, k=1.0):
    """Контур створки: дуга-«D» от шарнира, side=+1 вверх, -1 вниз; k — масштаб (внутренняя часть)."""
    pts = []
    for i in range(41):
        t = math.pi * i / 40; x = w * k * (1 - math.cos(t)) / 2; y = -side * h * k * math.sin(t) ** 0.8
        pts.append((hx + x * math.cos(ang) - y * math.sin(ang), hy + x * math.sin(ang) + y * math.cos(ang)))
    return pts


def lashes(d, pts, side, ang):
    for j in range(4, len(pts) - 4, 2):
        (px, py), (nx, ny) = pts[j - 1], pts[j + 1]; tx, ty = nx - px, ny - py; L = math.hypot(tx, ty) or 1
        ox, oy = ty / L * side, -tx / L * side; x, y = pts[j]
        d.line((x, y, x + ox * 30, y + oy * 30), fill=(190, 255, 170, 235), width=4)


def flytrap(im, t_close=0.42, behind=True):
    """Ловушка: стебель, две объёмные створки (зелёная оболочка + розовая внутренность), реснички без когтей."""
    hx, hy = CX - 230, CY + 70; w, h = 400, 175; up, dn = -0.5, 0.42        # шарнир слева, пасть открыта вправо
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if behind:
        stem = [(hx - 20 + 140 * (i / 30) ** 1.5 + 18 * math.sin(i / 5), hy + 30 + (CY + R0 - 40 - hy) * i / 30) for i in range(31)]
        for wd, col in ((34, (18, 80, 40, 255)), (22, (60, 175, 85, 255)), (7, (160, 255, 170, 210))):
            d.line(stem, fill=col, width=wd, joint="curve")
        for sd in (-1, 1):
            p = [(CX - 60, CY + R0 - 34), (CX - 60 + sd * 170, CY + R0 - 110), (CX - 60 + sd * 250, CY + R0 - 80), (CX - 60 + sd * 130, CY + R0 - 44)]
            fill_grad(lay, p, (120, 235, 135), (20, 80, 40), (CX - 60, CY + R0 - 34))
        o = shell(hx, hy, up, +1, w, h); fill_grad(lay, o, (70, 200, 95), (15, 60, 30), (hx + 120, hy - 80))
        i_ = shell(hx + 12, hy + 4, up, +1, w * 0.95, h * 0.78); fill_grad(lay, i_, (255, 110, 150), (110, 15, 55), (hx + 40, hy))
        d.line(o, fill=(180, 255, 150, 255), width=5); lashes(d, o, +1, up)
        for j in range(3):                                           # прожилки-«триггеры» внутри
            x, y = i_[12 + j * 8]; d.line((hx + 40, hy - 4, (x + hx) / 2 + 30, (y + hy) / 2), fill=(255, 190, 210, 120), width=3)
    else:
        o = shell(hx, hy, dn, -1, w, h); fill_grad(lay, o, (80, 210, 100), (12, 55, 28), (hx + 140, hy + 90))
        i_ = shell(hx + 12, hy - 4, dn, -1, w * 0.95, h * 0.55); fill_grad(lay, i_, (255, 130, 165), (120, 20, 60), (hx + 60, hy))
        d.line(o, fill=(180, 255, 150, 255), width=5); lashes(d, o, -1, dn)
        d.arc((hx + 60, hy + 40, hx + 330, hy + 200), 20, 150, fill=(220, 255, 210, 110), width=4)   # блик на оболочке
    g = lay.filter(ImageFilter.GaussianBlur(12)); im.alpha_composite(g); im.alpha_composite(lay)
    return hx, hy


def place_balls(n):
    """Точки внутри сферы: куча снизу + летящие; перспектива с камерой на расстоянии 3R."""
    pts = []
    while len(pts) < n:
        p = RNG.uniform(-1, 1, 3)
        if np.linalg.norm(p) > 0.9: continue
        if RNG.random() < (0.25 + 0.75 * (p[1] + 1) / 2) ** 2: pts.append(p)
    P = np.array(pts) * R0
    D = 3.0 * R0; s = D / (D + P[:, 2])
    return np.c_[CX + P[:, 0] * s, CY + P[:, 1] * s, s, P[:, 2]]


def main(out):
    q = [["Every ball the ", ("FLYTRAP", "g"), " eats becomes 3"], ["Can it ", ("BURST", "y"), " the sphere?"]]
    bg, tx = S.make_layers(q)
    im = bg.convert("RGBA"); floor(im, R0)
    B = place_balls(430); B = B[np.argsort(-B[:, 3])]                # дальние первыми
    keep = ~((np.abs(B[:, 0] - (CX - 40)) < 230) & (B[:, 1] > CY - 150) & (B[:, 1] < CY + 300))   # пасть и стебель не закрываем
    B = B[keep | (B[:, 3] > 80)]
    far, near = B[B[:, 3] > 40], B[B[:, 3] <= 40]
    def draw(arr):
        for x, y, s, z in arr:
            fog = round(float(np.clip(1.15 - (z / R0 + 1) * 0.42, 0.45, 1.0)), 1)
            r = int(15 * s); ci = int(RNG.integers(len(PAL))); sp = ball(r, ci, fog, face=RNG.random() < 0.04)
            sh = Image.new("RGBA", sp.size, (0, 0, 0, 0)); im.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height / 2)))
    clip = Image.new("L", im.size, 0); ImageDraw.Draw(clip).ellipse((CX - R0 + 8, CY - R0 + 8, CX + R0 - 8, CY + R0 - 8), fill=255)
    base = im.copy(); draw(far); hx, hy = flytrap(im, behind=True)
    vic = ball(30, 0, 1.0, face=True)                               # раздавливаемый шарик — сплющен между створками
    vic = vic.resize((int(vic.width * 1.5), int(vic.height * 0.6)), Image.LANCZOS); im.alpha_composite(vic, (int(hx + 215 - vic.width / 2), int(hy - 2 - vic.height / 2)))
    flytrap(im, behind=False)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)   # 3 новых шарика вылетают со шлейфом
    cx0, cy0 = hx + 250, hy - 5
    for k, (dx, dy) in enumerate(((150, -190), (250, -60), (40, -260))):
        for j in range(8):
            u = j / 8; d.ellipse((cx0 + dx * u - 10 * u, cy0 + dy * u - 10 * u, cx0 + dx * u + 10 * u, cy0 + dy * u + 10 * u), fill=PAL[k + 1] + (int(90 * u),))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))
    for k, (dx, dy) in enumerate(((150, -190), (250, -60), (40, -260))):
        sp = ball(16, k + 1, 1.0); im.alpha_composite(sp, (int(cx0 + dx - sp.width / 2), int(cy0 + dy - sp.height / 2)))
    sp = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sp)       # искры хруста
    for _ in range(40):
        a = RNG.uniform(-2.6, 0.4); L = RNG.uniform(20, 90); x0, y0 = hx + 240, hy + 2
        d.line((x0 + math.cos(a) * L * 0.4, y0 + math.sin(a) * L * 0.4, x0 + math.cos(a) * L, y0 + math.sin(a) * L), fill=(255, 240, 200, 220), width=3)
    im.alpha_composite(sp.filter(ImageFilter.GaussianBlur(1.2))); im.alpha_composite(sp.filter(ImageFilter.GaussianBlur(6)))
    draw(near)
    inner = Image.composite(im, base, clip); im = inner
    glass_sphere(im, R0)
    im.alpha_composite(tx)
    d = ImageDraw.Draw(im); S.draw_hud(d, 431, "Balls", tx.hud_xy, 50)
    bx, by = tx.hud_xy[0] - 150, tx.hud_xy[1] + 78                  # шкала перегрузки
    f = ImageFont.truetype(S.F_BOLD, 22); d.text((bx, by - 30), "OVERLOAD", font=f, fill=(200, 200, 210))
    bar = np.zeros((22, 300, 4), np.uint8); kx = np.linspace(0, 1, 300)
    cols = np.array([[52, 199, 89], [255, 204, 0], [255, 59, 48]]); seg = np.clip(kx * 2, 0, 2)
    i0 = np.minimum(seg.astype(int), 1); fr = (seg - i0)[:, None]; rgb = cols[i0] * (1 - fr) + cols[i0 + 1] * fr
    bar[..., :3] = rgb[None].astype(np.uint8); bar[..., 3] = 255; bar[:, int(300 * 0.64):, 3] = 40
    im.alpha_composite(Image.fromarray(bar, "RGBA"), (bx, by)); d.rounded_rectangle((bx - 2, by - 2, bx + 302, by + 24), 6, outline=(255, 255, 255, 180), width=2)
    im.convert("RGB").save(out, quality=92)
    sm = im.convert("RGB"); sm.thumbnail((1200, 1200)); sm.save(out.replace(".jpg", "_1200.jpg"), quality=75)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out/s2d02/test3d_flytrap.jpg")
