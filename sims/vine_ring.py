"""Ободок-лоза для любого круга s2d02: толстый стебель, две тонкие лозы обвивают его, листья и розовые цветочки.
vine_ring(cx, cy, R, W, H, seed) -> RGBA-слой (W×H). Рисуется в 2× и уменьшается, чтобы края были гладкими."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

STEM, STEM_D, STEM_L = (28, 100, 62), (12, 56, 34), (72, 150, 98)     # тёмный изумруд
LEAF, LEAF_D = (36, 128, 74), (16, 72, 42)
PETAL, PETAL_D, CORE = (255, 150, 185), (225, 95, 140), (255, 214, 110)


def _poly_line(d, pts, col, w):
    d.line(pts, fill=col, width=w, joint="curve")
    r = w / 2
    for x, y in (pts[0], pts[-1]): d.ellipse((x - r, y - r, x + r, y + r), fill=col)


def vine_ring(cx, cy, R, W, H, seed=1, flowers=14, k=2):
    rng = np.random.default_rng(seed)
    pad = 60; x0, y0 = int(cx - R - pad), int(cy - R - pad); S = int(2 * (R + pad))
    big = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    c = S * k / 2; Rk = R * k
    th = np.linspace(0, 2 * math.pi, 721)

    def ring(off_fn, w, col):
        pts = [(c + (Rk + off_fn(t)) * math.cos(t), c + (Rk + off_fn(t)) * math.sin(t)) for t in th]
        _poly_line(d, pts, col, w)

    # тень и основной стебель
    ring(lambda t: 3 * k, 15 * k, (10, 20, 12, 150))
    ring(lambda t: 0, 13 * k, STEM_D)
    ring(lambda t: -1.5 * k, 8 * k, STEM)
    ring(lambda t: -3.5 * k, 2 * k, STEM_L + (200,))
    # две тонкие лозы спиралью обвивают стебель (передняя часть поверх, задняя темнее)
    for ph, col in ((0.0, STEM), (math.pi, (40, 118, 74))):
        n = 22
        for seg in range(n * 2):
            a0, a1 = seg * math.pi / n, (seg + 1) * math.pi / n
            tt = np.linspace(a0, a1, 14)
            off = lambda t: 11 * k * math.sin(n * t + ph)
            front = math.cos(n * (a0 + a1) / 2 + ph) > 0
            pts = [(c + (Rk + off(t)) * math.cos(t), c + (Rk + off(t)) * math.sin(t)) for t in tt]
            _poly_line(d, pts, (col if front else STEM_D), (4 if front else 3) * k)
    # усики-завитки наружу: выход от стебля и спираль-кудряшка
    for t0 in np.linspace(0, 2 * math.pi, 9, endpoint=False) + rng.uniform(0, 0.3):
        ox, oy = math.cos(t0), math.sin(t0); tx_, ty_ = -oy, ox; sgn = rng.choice([-1, 1])
        ccx, ccy = c + (Rk + 24 * k) * ox + sgn * 8 * k * tx_, c + (Rk + 24 * k) * oy + sgn * 8 * k * ty_
        pts = [(c + (Rk + 6 * k) * ox, c + (Rk + 6 * k) * oy)]
        for u in np.linspace(0, 1, 40):
            ph = math.atan2(-oy, -ox) + sgn * u * 2.6 * math.pi; rho = 9 * k * (1 - 0.75 * u)
            pts.append((ccx + rho * math.cos(ph), ccy + rho * math.sin(ph)))
        _poly_line(d, pts, STEM_L, 2 * k)
    # листья по обе стороны стебля
    for t0 in np.linspace(0, 2 * math.pi, 44, endpoint=False) + rng.uniform(0, 0.1, 44):
        side = 1 if rng.random() < 0.5 else -1; L = rng.uniform(16, 24) * k; Wd = L * 0.45
        bx, by = c + (Rk + side * 6 * k) * math.cos(t0), c + (Rk + side * 6 * k) * math.sin(t0)
        a = t0 + side * 0 + rng.uniform(-0.6, 0.6) + (0 if side > 0 else math.pi)
        dirx, diry = math.cos(a), math.sin(a)
        nx, ny = -diry, dirx
        pts = [(bx + dirx * L * u + nx * Wd * math.sin(math.pi * u) * s_, by + diry * L * u + ny * Wd * math.sin(math.pi * u) * s_)
               for s_ in (1, -1) for u in (np.linspace(0, 1, 12) if s_ == 1 else np.linspace(1, 0, 12))]
        d.polygon(pts, fill=LEAF if rng.random() < 0.6 else (52, 148, 88))
        d.line([(bx, by), (bx + dirx * L * 0.85, by + diry * L * 0.85)], fill=LEAF_D, width=max(1, k))
    # розовые цветочки (5 лепестков, жёлтая серединка)
    for t0 in np.linspace(0, 2 * math.pi, flowers, endpoint=False) + rng.uniform(0, 0.25, flowers):
        rr = Rk + rng.uniform(-4, 6) * k; fx, fy = c + rr * math.cos(t0), c + rr * math.sin(t0)
        s = rng.uniform(6.5, 9) * k; rot = rng.uniform(0, 2 * math.pi)
        for j in range(5):
            a = rot + j * 2 * math.pi / 5; px, py = fx + math.cos(a) * s * 0.62, fy + math.sin(a) * s * 0.62
            d.ellipse((px - s * 0.52, py - s * 0.52, px + s * 0.52, py + s * 0.52), fill=PETAL_D)
            d.ellipse((px - s * 0.44, py - s * 0.48, px + s * 0.40, py + s * 0.36), fill=PETAL)
        d.ellipse((fx - s * 0.3, fy - s * 0.3, fx + s * 0.3, fy + s * 0.3), fill=CORE)
        d.ellipse((fx - s * 0.12, fy - s * 0.2, fx + s * 0.02, fy - s * 0.06), fill=(255, 250, 220))
        if rng.random() < 0.6:                                            # бутон рядом
            b = t0 + rng.choice([-1, 1]) * 0.07; bx, by = c + (Rk + 9 * k) * math.cos(b), c + (Rk + 9 * k) * math.sin(b)
            d.ellipse((bx - 3 * k, by - 4 * k, bx + 3 * k, by + 4 * k), fill=PETAL_D)
    small = big.resize((S, S), Image.LANCZOS)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(90, 200, 140, 55), width=22)
    out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16)))
    out.alpha_composite(small, (x0, y0))
    return out


if __name__ == "__main__":
    im = Image.new("RGBA", (1920, 1080), (24, 26, 52, 255))
    im.alpha_composite(vine_ring(960, 540, 430, 1920, 1080))
    im.convert("RGB").save("/tmp/claude-0/s/436718148641/scratchpad/vine.jpg", quality=85)
