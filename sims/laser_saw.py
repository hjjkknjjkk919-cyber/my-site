"""Лазерная «хаос-пила»: двойной маятник (нить → шарнир → штанга → пила), диск-лазер красного свечения
выгрызает материал (маска пикселей) с плавной воронкой. Материал задаёт прочность, искры, цвет.
Прототип: python3 laser_saw.py frames <out.jpg> [t1,t2,...]"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import s2d as S

W, H, FPS, SUB = 1920, 1080, 60, 8
SC = 2                                   # маска материала в половинном разрешении
G = 1500.0

MATS = {  # имя: (прочность, стиль, цвет искр)
    "GLASS": (1.0, "glass", (210, 245, 255)), "WOOD": (2.0, "wood", (255, 170, 60)),
    "STEEL": (4.5, "steel", (255, 215, 120)), "GOLD": (3.0, "gold", (255, 230, 120)),
    "RAINBOW OBSIDIAN": (9.0, "rainbow", (255, 255, 255))}


def texture(style, w, h, seed=3):
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.zeros((h, w, 3), np.float32)
    if style == "steel":
        brush = r.standard_normal((1, w)).astype(np.float32) * 10
        g = 150 + 60 * np.cos((xx / w - 0.55) * 7) * np.exp(-((xx / w - 0.62) ** 2) * 18) + brush
        t[:] = g[..., None] * np.array([0.92, 0.96, 1.05])
    elif style == "wood":
        g = np.sin(yy * 0.09 + 3 * np.sin(xx * 0.01) + 1.2 * np.sin(xx * 0.037)) * 0.5 + 0.5
        t[..., 0] = 125 + 75 * g; t[..., 1] = 75 + 45 * g; t[..., 2] = 38 + 22 * g
    elif style == "gold":
        g = 0.75 + 0.25 * np.cos((xx + yy * 0.6) / w * 9)
        t[..., 0] = 255 * g; t[..., 1] = 196 * g; t[..., 2] = 60 * g
    elif style == "glass":
        t[:] = (150, 215, 245); t += (np.sin((xx + yy) * 0.03) > 0.92)[..., None] * 60
    else:                                                     # радужный: вертикальная радуга как у образца
        hue = xx / w
        for k, ph in enumerate((0, 2.1, 4.2)): t[..., k] = 128 + 127 * np.cos(2 * np.pi * hue + ph)
    return t.clip(0, 255)


class LaserSaw:
    def __init__(self, mat="STEEL", seed=1):
        self.rng = np.random.default_rng(seed)
        self.A = np.array([960.0, -300.0])                     # точка подвеса нити (за кадром сверху)
        self.L1, self.L2 = 1010.0, 190.0; self.RS = 78.0           # нить, штанга, радиус пилы
        self.J = self.A + [self.L1 * math.sin(0.9), self.L1 * math.cos(0.9)]
        self.P = self.J + [self.L2 * math.sin(1.6), self.L2 * math.cos(1.6)]
        self.Jo, self.Po = self.J.copy(), self.P.copy(); self.spin = 0.0; self.sdir = 1.0; self.KICK = 2600.0
        self.set_mat(mat); self.t = 0.0; self.parts = []; self.sparks = []; self.blade = 1.0; self.boost = 1.0; self.contact = 0.0; self.ncut = 0

    def set_mat(self, name):
        self.mat = name; self.hard, self.style, self.scol = MATS[name]
        RD, RC, cxy = 255, 105, (960, 775)                       # диск материала с твёрдым ядром (как у образца)
        x0, y0, x1, y1 = cxy[0] - RD, cxy[1] - RD, cxy[0] + RD, cxy[1] + RD
        self.box = (x0, y0, x1, y1)
        w, h = (x1 - x0) // SC, (y1 - y0) // SC
        yy, xx = np.mgrid[0:h, 0:w]; rr = np.hypot((xx + 0.5) * SC - RD, (yy + 0.5) * SC - RD)
        self.mask = rr < RD; self.core = rr < RC; self.dmg = np.zeros((h, w), np.float32)
        self.hmap = np.where(self.core, 3.0, 1.0).astype(np.float32)          # ядро втрое прочнее
        self.tex = texture(self.style, w, h)
        ct = texture("gold", w, h); self.tex[self.core] = ct[self.core]
        ring = (np.abs(rr - RC) < 4 / SC * 2) | (np.abs(rr - RD) < 3)          # тонкие кромки
        self.tex[ring] = self.tex[ring] * 0.6 + 255 * 0.4
        self.full = self.mask.sum()

    def remaining(self):
        return self.mask.sum() / self.full

    def step(self, dt):
        self.t += dt
        J, P = self.J, self.P
        vJ, vP = (J - self.Jo), (P - self.Po)                      # Верле
        self.Jo, self.Po = J.copy(), P.copy()
        J += vJ * 0.9995 + np.array([0, G]) * dt * dt
        P += vP * 0.9995 + np.array([0, G]) * dt * dt
        for _ in range(4):                                         # связи: нить и штанга
            d = J - self.A; L = np.linalg.norm(d); J -= d * (L - self.L1) / L
            d = P - J; L = np.linalg.norm(d); c = d * (L - self.L2) / L * 0.5; J += c; P -= c
        # контакт пилы с материалом
        x0, y0, x1, y1 = self.box
        if x0 - self.RS < P[0] < x1 + self.RS and P[1] > y0 - self.RS:
            cx, cy = (P[0] - x0) / SC, (P[1] - y0) / SC; r = self.RS / SC
            i0, i1 = int(max(0, cy - r - 2)), int(min(self.mask.shape[0], cy + r + 3))
            j0, j1 = int(max(0, cx - r - 2)), int(min(self.mask.shape[1], cx + r + 3))
            if i1 > i0 and j1 > j0:
                sub = self.mask[i0:i1, j0:j1]; yy, xx = np.mgrid[i0:i1, j0:j1]
                dd = np.hypot(xx + 0.5 - cx, yy + 0.5 - cy); inside = sub & (dd < r)
                if inside.any():
                    self.contact += dt
                    sp = np.linalg.norm(P - self.Po) / dt
                    self.dmg[i0:i1, j0:j1][inside] += dt * self.boost * (30.0 + sp / 20) / self.hard / self.hmap[i0:i1, j0:j1][inside]
                    cut = inside & (self.dmg[i0:i1, j0:j1] >= 1.0)
                    if cut.any():
                        ys, xs = np.nonzero(cut); self.mask[i0 + ys, j0 + xs] = False; self.ncut += len(ys)
                        for k in self.rng.choice(len(ys), min(len(ys), 3), replace=False):
                            gy, gx = i0 + ys[k], j0 + xs[k]
                            self.parts.append([x0 + gx * SC, y0 + gy * SC, *(self.rng.normal(0, 260, 2) + [0, -260]), self.t, tuple(int(v) for v in self.tex[gy, gx])])
                        self.blade = max(0.0, self.blade - cut.sum() * 1e-6 * self.hard)
                    # выталкивание и отдача (пила «отскакивает» от твёрдого)
                    ys, xs = np.nonzero(inside); c = np.array([xs.mean() + j0 + 0.5, ys.mean() + i0 + 0.5])
                    n = np.array([cx, cy]) - c; ln = np.linalg.norm(n)
                    if ln > 1e-6:
                        n /= ln; pen = max(0.0, (r - np.min(dd[inside])) - 3.0) * SC * 0.5
                        if pen > 0:
                            P += n * pen; v = P - self.Po; vn = v @ n
                            if vn < 0: self.Po = P - (v - (1 + 0.15) * vn * n)
                        # отдача вращения: пила «едет» по кромке и карабкается по стенке воронки
                        tg = np.array([-n[1], n[0]]) * self.sdir
                        self.Po = self.Po - tg * self.KICK * dt * dt
                        if self.rng.random() < dt * 0.35: self.sdir = -self.sdir
                    if self.rng.random() < 0.6:
                        a = self.rng.uniform(0, 2 * np.pi); s = self.rng.uniform(300, 900)
                        self.sparks.append([P[0] + math.cos(a) * self.RS, P[1] + math.sin(a) * self.RS, math.cos(a) * s, math.sin(a) * s, self.t])
        self.spin += dt * 14 * self.sdir
        # «мотор»: держим энергию, чтобы хаос не затухал
        v = (P - self.Po) / dt; e = 0.5 * (v @ v) + G * (self.A[1] + self.L1 + self.L2 - P[1])

    def frame(self, t):
        dt = 1 / FPS
        for p in self.parts: p[3] += G * 0.8 * dt; p[0] += p[2] * dt; p[1] += p[3] * dt
        self.parts = [p for p in self.parts if t - p[4] < 1.3 and p[1] < H + 20]
        for s in self.sparks: s[3] += G * 0.4 * dt; s[0] += s[2] * dt; s[1] += s[3] * dt
        self.sparks = [s for s in self.sparks if t - s[4] < 0.35]

    def draw_saw(self, im):
        P = self.P; R = self.RS; M = int(R * 2.4)
        lay = Image.new("RGBA", (2 * M, 2 * M), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = M
        teeth = 22; pts = []
        for i in range(teeth * 2):
            a = self.spin + i * math.pi / teeth; rr = R if i % 2 == 0 else R * 0.84
            a2 = a + (0.09 if i % 2 == 0 else 0)
            pts.append((c + rr * math.cos(a2), c + rr * math.sin(a2)))
        gl = Image.new("RGBA", lay.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((c - R * 1.25, c - R * 1.25, c + R * 1.25, c + R * 1.25), fill=(255, 30, 60, 150))
        lay.alpha_composite(gl.filter(ImageFilter.GaussianBlur(R * 0.35)))
        d.polygon(pts, fill=(255, 45, 70, 255), outline=(255, 170, 180, 255))
        d.ellipse((c - R * 0.74, c - R * 0.74, c + R * 0.74, c + R * 0.74), fill=(200, 20, 45, 255))
        for k in range(3):                                          # лазерные кольца
            rr = R * (0.32 + 0.14 * k); d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=(255, 120, 140, 255), width=3)
        for k in range(4):                                          # вращающиеся прорези
            a = self.spin * 0.6 + k * math.pi / 2
            d.line((c + R * 0.2 * math.cos(a), c + R * 0.2 * math.sin(a), c + R * 0.6 * math.cos(a), c + R * 0.6 * math.sin(a)), fill=(255, 210, 215, 255), width=4)
        d.ellipse((c - R * 0.13, c - R * 0.13, c + R * 0.13, c + R * 0.13), fill=(255, 245, 248, 255))
        im.alpha_composite(lay, (int(P[0] - c), int(P[1] - c)))

    def draw(self, t, q):
        im = q.copy(); im._blend = True; self.draw_scene(im, t); d = ImageDraw.Draw(im, "RGBA")
        self._hud(im, d); return im.convert("RGB")

    def draw_scene(self, im, t):
        d = ImageDraw.Draw(im, "RGBA")
        x0, y0, x1, y1 = self.box
        a = (self.mask * 255).astype(np.uint8)
        heat = np.clip(self.dmg, 0, 1)[..., None] * self.mask[..., None]
        rgb = self.tex * (1 - heat * 0.6) + np.array([255, 60, 40]) * heat * 0.6      # раскалённая кромка
        blk = Image.fromarray(np.dstack([rgb.clip(0, 255).astype(np.uint8), a]), "RGBA").resize((x1 - x0, y1 - y0), Image.BILINEAR)
        im.alpha_composite(blk, (x0, y0))
        d = ImageDraw.Draw(im, "RGBA")
        for p in self.parts:
            d.rectangle((p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3), fill=p[5] + (230,))
        for s in self.sparks:
            u = (t - s[4]) / 0.35; d.line((s[0], s[1], s[0] - s[2] * 0.02, s[1] - s[3] * 0.02), fill=(255, 90 + int(120 * (1 - u)), 80, int(255 * (1 - u))), width=3)
        d.line((tuple(self.A), tuple(self.J)), fill=(235, 235, 245, 200), width=2)       # нить
        d.line((tuple(self.J), tuple(self.P)), fill=(240, 240, 250, 255), width=6)       # штанга
        d.ellipse((self.J[0] - 9, self.J[1] - 9, self.J[0] + 9, self.J[1] + 9), fill=(250, 250, 255, 255))
        self.draw_saw(im)

    def _hud(self, im, d):
        # HUD слева под вопросом: процент и износ лазера
        x, y = self.hud_xy; f = ImageFont.truetype(S.F_BOLD, 64); f2 = ImageFont.truetype(S.F_BOLD, 30)
        cut = 1 - self.remaining(); s_ = f"{cut * 100:.0f}%"
        d = ImageDraw.Draw(im, "RGBA")
        d.text((x - d.textlength(s_, font=f) / 2, y - 36), s_, font=f, fill=(255, 214, 10, 255), stroke_width=5, stroke_fill=(0, 0, 0))
        s2 = f"{self.mat} CUT"; d.text((x - d.textlength(s2, font=f2) / 2, y + 36), s2, font=f2, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
        d.text((x - 150, y + 84), "LASER", font=f2, fill=(255, 80, 100, 255))
        d.rounded_rectangle((x - 30, y + 92, x + 150, y + 108), 6, fill=(50, 50, 58, 255))
        d.rounded_rectangle((x - 30, y + 92, x - 30 + 180 * self.blade, y + 108), 6, fill=(255, 50, 80, 255))


def frames(out, times):
    sim = LaserSaw("STEEL")
    bg, tx = S.make_layers([["Can the ", ("LASER SAW", "r"), " cut"], [("STEEL", "y"), "?"]], (960, 1050))
    sim.hud_xy = tx.hud_xy; q = bg.convert("RGBA"); q.alpha_composite(tx)
    got = {}; fi = 0
    while fi / FPS <= max(times):
        t = fi / FPS
        for _ in range(SUB): sim.step(1 / FPS / SUB)
        sim.frame(t)
        if any(abs(t - x) < 0.5 / FPS for x in times): got[round(t, 1)] = sim.draw(t, q)
        fi += 1
    print("cut %:", round((1 - sim.remaining()) * 100, 1))
    ks = sorted(got); tw, th = 600, 338
    sheet = Image.new("RGB", (2 * tw, ((len(ks) + 1) // 2) * th))
    for i, k in enumerate(ks):
        fr = got[k].resize((tw, th), Image.LANCZOS); ImageDraw.Draw(fr).text((8, 6), f"{k:.1f} s", fill=(255, 255, 0))
        sheet.paste(fr, ((i % 2) * tw, (i // 2) * th))
    sheet.save(out, quality=75); got[ks[-1]].save(out.replace(".jpg", "_full.jpg"), quality=85)


if __name__ == "__main__":
    frames(sys.argv[2], [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "1,4,8,14,20,30").split(",")])
