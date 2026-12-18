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
    "RAINBOW OBSIDIAN": (9.0, "obsidian", (255, 200, 255))}


def texture(style, w, h, seed=3):
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.zeros((h, w, 3), np.float32)
    cx0, cy0 = w / 2, h / 2; rad = np.hypot(xx - cx0, yy - cy0); ang = np.arctan2(yy - cy0, xx - cx0)
    lathe = np.interp(rad, np.arange(int(rad.max()) + 2), r.standard_normal(int(rad.max()) + 2)).astype(np.float32)   # токарные кольца
    aniso = lambda a0, p: np.cos(ang - a0) ** 2 ** 0 * 0 + np.abs(np.cos(ang - a0)) ** p      # анизотропный блик металла
    if style in ("steel", "gold", "titanium"):
        spec = 0.75 * aniso(-0.8, 10) + 0.45 * aniso(-0.8 + np.pi / 2, 16)
        base = 0.62 + 0.38 * spec + 0.035 * lathe + 0.04 * np.sin(rad * 0.9)
        if style == "steel": t[:] = (base * 215)[..., None] * np.array([0.93, 0.97, 1.04])
        elif style == "gold":
            t[..., 0] = 255 * base ** 0.6; t[..., 1] = 205 * base ** 0.9; t[..., 2] = 80 * base ** 1.6
        else:                                                   # титан: анодированный перелив синий → фиолетовый → золотистый
            hue = 0.70 + 0.14 * np.sin(rad / max(w, h) * 9 + ang * 0.5)
            for k, ph in enumerate((0, 2.1, 4.2)): t[..., k] = (150 + 70 * np.cos(2 * np.pi * hue + ph)) * base
        t += (spec > 0.97)[..., None] * 40
    elif style == "wood":
        g = np.sin(yy * 0.09 + 3 * np.sin(xx * 0.01) + 1.2 * np.sin(xx * 0.037)) * 0.5 + 0.5
        t[..., 0] = 125 + 75 * g; t[..., 1] = 75 + 45 * g; t[..., 2] = 38 + 22 * g
    elif style == "gold":
        g = 0.75 + 0.25 * np.cos((xx + yy * 0.6) / w * 9)
        t[..., 0] = 255 * g; t[..., 1] = 196 * g; t[..., 2] = 60 * g
    elif style == "diamond":                                  # грани: треугольники разной яркости + искорки
        u, v = xx * 0.06, (xx * 0.5 + yy * 0.866) * 0.06; w = (xx * 0.5 - yy * 0.866) * 0.06
        f = (np.floor(u) * 7.1 + np.floor(v) * 3.3 + np.floor(w) * 5.7) % 1
        t[:] = (200 + 55 * f)[..., None] * np.array([0.86, 0.96, 1.0])
        t += (np.abs(np.sin(xx * 0.31) * np.sin(yy * 0.27)) > 0.985)[..., None] * 120
        hue = (f * 0.5 + xx / w.shape[1] * 0) if False else f
        t[..., 0] += 30 * np.cos(2 * np.pi * f); t[..., 2] += 30 * np.sin(2 * np.pi * f)
    elif style == "stone":                                    # бетон: серый с крапом и порами
        n0 = r.random((h // 4 + 1, w // 4 + 1)); n0 = np.kron(n0, np.ones((4, 4)))[:h, :w]
        g = 118 + 30 * n0 + 18 * r.standard_normal((h, w))
        g -= (r.random((h, w)) > 0.992) * 60
        t[:] = g[..., None] * np.array([1.0, 0.98, 0.94])
    elif style == "obsidian":                                 # радужный обсидиан: чёрное стекло с переливом
        sheen = np.sin(xx * 0.035 + 4 * np.sin(yy * 0.02) + 2 * np.sin(rad * 0.05)) * 0.5 + 0.5
        hue = (xx / w * 0.8 + yy / h * 0.3 + 0.3 * np.sin(rad * 0.03)) % 1
        for k, ph in enumerate((0, 2.1, 4.2)): t[..., k] = 18 + sheen ** 2 * (110 + 100 * np.cos(2 * np.pi * hue + ph))
        t += (np.exp(-((ang + 2.3) ** 2) * 6) * np.exp(-((rad / (w / 2) - 0.8) ** 2) * 30))[..., None] * 160
    elif style == "glass":
        t[:] = (150, 215, 245); t += (np.sin((xx + yy) * 0.03) > 0.92)[..., None] * 60
    else:                                                     # радужный: вертикальная радуга как у образца
        hue = xx / w
        for k, ph in enumerate((0, 2.1, 4.2)): t[..., k] = 128 + 127 * np.cos(2 * np.pi * hue + ph)
    return t.clip(0, 255)


def saw_sprite(R, spin, glow=1.0):
    """Детальная светящаяся лазерная пила: широкий ореол, раскалённая бело-розовая кромка зубьев,
    светящиеся прорези в диске, гравированные кольца, ступица с болтами. Возвращает (слой, центр)."""
    M = int(R * 2.6); n = 2 * M; c = M
    lay = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    def blurred(draw_fn, rad):
        g = Image.new("RGBA", (n, n), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(g)); return g.filter(ImageFilter.GaussianBlur(rad))
    teeth = 24; pts = []
    for i in range(teeth):                                   # зуб с крючком: впадина → подъём → острие
        a0 = spin + i * 2 * math.pi / teeth; st = 2 * math.pi / teeth
        for u, rr in ((0.0, 0.80), (0.35, 0.86), (0.78, 1.0), (0.84, 0.97), (0.92, 0.84)):
            pts.append((c + R * rr * math.cos(a0 + u * st), c + R * rr * math.sin(a0 + u * st)))
    # 1) широкий ореол и средний огонь
    lay.alpha_composite(blurred(lambda d: d.ellipse((c - R * 1.9, c - R * 1.9, c + R * 1.9, c + R * 1.9), fill=(255, 20, 50, int(110 * glow))), R * 0.55))
    lay.alpha_composite(blurred(lambda d: d.polygon(pts, fill=(255, 40, 70, int(230 * glow))), R * 0.16))
    d = ImageDraw.Draw(lay)
    d.polygon(pts, fill=(235, 25, 55, 255))
    # 2) раскалённая кромка зубьев
    lay.alpha_composite(blurred(lambda dd: dd.line(pts + [pts[0]], fill=(255, 210, 225, 255), width=max(3, int(R * 0.06))), R * 0.035))
    d = ImageDraw.Draw(lay); d.line(pts + [pts[0]], fill=(255, 245, 248, 255), width=max(2, int(R * 0.022)))
    # 3) диск: тёмно-красная пластина с градиентом
    pr = R * 0.76; yy, xx = (np.mgrid[0:n, 0:n] - c); rr = np.hypot(xx, yy) / pr
    plate = np.zeros((n, n, 4), np.uint8); m = rr < 1
    shade = (0.55 + 0.45 * np.clip(1 - rr, 0, 1)) * (0.85 + 0.15 * np.cos(np.arctan2(yy, xx) * 2 - spin * 2))
    plate[..., 0] = (200 * shade).clip(0, 255); plate[..., 1] = (18 * shade).clip(0, 255); plate[..., 2] = (45 * shade).clip(0, 255); plate[..., 3] = m * 255
    lay.alpha_composite(Image.fromarray(plate, "RGBA")); d = ImageDraw.Draw(lay)
    # 4) светящиеся прорези-лопасти (6 штук) и гравированные кольца
    def slots(dd, w):
        for k in range(6):
            a = spin * 1.0 + k * math.pi / 3
            arc = [(c + R * (0.3 + 0.32 * u) * math.cos(a + 0.55 * u), c + R * (0.3 + 0.32 * u) * math.sin(a + 0.55 * u)) for u in np.linspace(0, 1, 10)]
            dd.line(arc, fill=(255, 235, 240, 255), width=w, joint="curve")
    lay.alpha_composite(blurred(lambda dd: slots(dd, max(4, int(R * 0.12))), R * 0.06)); d = ImageDraw.Draw(lay); slots(d, max(2, int(R * 0.05)))
    for k, rk in enumerate((0.70, 0.26)):
        d.ellipse((c - R * rk, c - R * rk, c + R * rk, c + R * rk), outline=(255, 140, 160, 255), width=max(2, int(R * 0.025)))
    # 5) ступица с болтами и белым горячим центром
    hr = R * 0.2; d.ellipse((c - hr, c - hr, c + hr, c + hr), fill=(70, 8, 20, 255), outline=(255, 190, 200, 255), width=max(2, int(R * 0.02)))
    for k in range(5):
        a = -spin * 0.5 + k * 2 * math.pi / 5; bx, by = c + hr * 0.62 * math.cos(a), c + hr * 0.62 * math.sin(a); br = R * 0.028
        d.ellipse((bx - br, by - br, bx + br, by + br), fill=(255, 220, 225, 255))
    lay.alpha_composite(blurred(lambda dd: dd.ellipse((c - R * .12, c - R * .12, c + R * .12, c + R * .12), fill=(255, 255, 255, 255)), R * 0.05))
    d = ImageDraw.Draw(lay); d.ellipse((c - R * .07, c - R * .07, c + R * .07, c + R * .07), fill=(255, 255, 255, 255))
    # 6) блик по диску
    lay.alpha_composite(blurred(lambda dd: dd.ellipse((c - R * 0.55, c - R * 0.62, c - R * 0.05, c - R * 0.38), fill=(255, 255, 255, 70)), R * 0.06))
    return lay, c


class LaserSaw:
    def __init__(self, mat="STEEL", seed=1):
        self.rng = np.random.default_rng(seed)
        self.A = np.array([960.0, -260.0])                     # точка подвеса нити (за кадром сверху)
        self.L1, self.L2 = 610.0, 190.0; self.RS = 92.0           # нить, штанга, радиус пилы
        self.J = self.A + [self.L1 * math.sin(0.9), self.L1 * math.cos(0.9)]
        self.P = self.J + [self.L2 * math.sin(1.6), self.L2 * math.cos(1.6)]
        self.Jo, self.Po = self.J.copy(), self.P.copy(); self.spin = 0.0; self.sdir = 1.0; self.KICK = 2600.0
        self.set_mat(mat); self.t = 0.0; self.parts = []; self.sparks = []; self.blade = 1.0; self.boost = 1.0; self.contact = 0.0; self.ncut = 0; self.contact_glow = 0.0; self._cprev = 0.0

    def set_mat(self, name):
        self.mat = name; self.hard, self.style, self.scol = MATS[name]
        RD, RC, cxy = 340, 140, (960, 540)                       # диск материала с твёрдым ядром (как у образца)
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
                        # фонтан искр из точки реза: по касательной вращения + отскок от материала
                        cp = P - n * self.RS * 0.95; k = 7 if len(self.sparks) < 1400 else 2
                        for _ in range(k):
                            # как у настоящей циркулярки: узкая струя по касательной к ободу в сторону вращения зубьев
                            sp = self.rng.uniform(700, 1500) * (0.85 + 0.08 * self.hard ** 0.5); da = self.rng.normal(0, 0.1)
                            tv = np.array([n[1], -n[0]]) * np.sign(self.sdir); ca, sa = math.cos(da), math.sin(da)
                            dv = np.array([tv[0] * ca - tv[1] * sa, tv[0] * sa + tv[1] * ca]) * sp
                            self.sparks.append([cp[0], cp[1], dv[0], dv[1], self.t, self.rng.uniform(0.25, 0.7), int(self.rng.random() < 0.35)])
        self.spin += dt * 14 * self.sdir
        # «мотор»: держим энергию, чтобы хаос не затухал
        v = (P - self.Po) / dt; e = 0.5 * (v @ v) + G * (self.A[1] + self.L1 + self.L2 - P[1])

    def frame(self, t):
        dt = 1 / FPS
        self.contact_glow = self.contact_glow * 0.85 + 0.15 * min(1.0, (self.contact - self._cprev) * FPS * 1.5); self._cprev = self.contact
        for p in self.parts: p[3] += G * 0.8 * dt; p[0] += p[2] * dt; p[1] += p[3] * dt
        self.parts = [p for p in self.parts if t - p[4] < 1.3 and p[1] < H + 20]
        for s in self.sparks: s[3] += G * 0.55 * dt; s[2] *= 0.985; s[0] += s[2] * dt; s[1] += s[3] * dt
        self.sparks = [s for s in self.sparks if t - s[4] < s[5]]

    def draw_sparks(self, im, t):
        """Искры: размытое свечение (в половинном разрешении) + чёткие штрихи: белый жар → цвет материала → красный."""
        if not self.sparks: return
        Wi, Hi = im.size; gl = Image.new("RGBA", (Wi // 2, Hi // 2), (0, 0, 0, 0)); dg = ImageDraw.Draw(gl); d = ImageDraw.Draw(im, "RGBA")
        sc = np.array(self.scol, float); segs = []
        for x, y, vx, vy, t0, life, k in self.sparks:
            u = min(1.0, (t - t0) / life); hot = 1 - u
            col = sc * hot + np.array([255, 50, 40]) * (1 - hot) if k == 0 else np.array([255, 245, 225]) * hot + sc * (1 - hot)
            col = tuple(int(c) for c in col); a = int(255 * (1 - u * u)); L = 0.028 * (1.3 - u)
            seg = (x, y, x - vx * L, y - vy * L); segs.append((seg, col, a))
            dg.line(tuple(v / 2 for v in seg), fill=col + (int(a * 0.8),), width=4)
        g = gl.filter(ImageFilter.GaussianBlur(5)).resize((Wi, Hi), Image.BILINEAR); im.alpha_composite(g); im.alpha_composite(g)
        d = ImageDraw.Draw(im, "RGBA")
        for seg, col, a in segs: d.line(seg, fill=col + (a,), width=4)
        for seg, col, a in segs[::3]: d.line(seg[:2] + ((seg[0] + seg[2]) / 2, (seg[1] + seg[3]) / 2), fill=(255, 255, 255, a), width=2)
        # красный отсвет от точки реза на материал
        if self.contact_glow > 0:
            P = self.P; r = self.RS * 1.6; gg = Image.new("RGBA", (int(4 * r), int(4 * r)), (0, 0, 0, 0))
            ImageDraw.Draw(gg).ellipse((r, r, 3 * r, 3 * r), fill=(255, 70, 40, int(110 * self.contact_glow)))
            im.alpha_composite(gg.filter(ImageFilter.GaussianBlur(r * 0.4)), (int(P[0] - 2 * r), int(P[1] - 2 * r)))

    def draw_saw(self, im):
        lay, c = saw_sprite(self.RS, self.spin)
        P = self.P; im.alpha_composite(lay, (int(P[0] - c), int(P[1] - c)))

    def draw(self, t, q):
        im = q.copy(); im._blend = True; self.draw_scene(im, t); d = ImageDraw.Draw(im, "RGBA")
        self._hud(im, d); return im.convert("RGB")

    def draw_scene(self, im, t):
        d = ImageDraw.Draw(im, "RGBA")
        x0, y0, x1, y1 = self.box
        a = (self.mask * 255 * getattr(self, "mat_alpha", 1.0)).astype(np.uint8)
        heat = np.clip(self.dmg, 0, 1)[..., None] * self.mask[..., None]
        rgb = self.tex * (1 - heat * 0.6) + np.array([255, 60, 40]) * heat * 0.6      # раскалённая кромка
        blk = Image.fromarray(np.dstack([rgb.clip(0, 255).astype(np.uint8), a]), "RGBA").resize((x1 - x0, y1 - y0), Image.BILINEAR)
        im.alpha_composite(blk, (x0, y0))
        d = ImageDraw.Draw(im, "RGBA")
        for p in self.parts:
            d.rectangle((p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3), fill=p[5] + (230,))
        self.draw_sparks(im, t)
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
