"""«Can the LIGHTSABER cut …?» — световой меч отскакивает внутри круга и режет закреплённый
кусок материала (ячейки Вороного). Материалы по нарастающей прочности, по раунду на материал.
Прототип: python3 saber_cut.py frames <out.jpg>  — физика первой минуты + лист кадров."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.spatial import cKDTree
import s2d as S
import thumb_s2d as TH

W, H, FPS, SUB = 1920, 1080, 60, 4
C = np.array([960.0, 540.0]); R = 430.0
G = 900.0

# имя, цвет подписи, прочность (больше = дольше), стиль
MATS = [("GLASS", (120, 220, 255), 1.0, "glass"), ("WOOD", (205, 140, 70), 1.5, "wood"),
        ("STEEL", (200, 205, 215), 3.2, "steel"), ("TITANIUM", (170, 180, 200), 9.0, "steel"),
        ("DIAMOND", (160, 245, 255), 14.0, "glass"), ("RAINBOW OBSIDIAN", (220, 120, 255), 22.0, "obsidian")]


def rng_tex(style, seed, size=(W, H)):
    """Полноэкранная текстура материала (RGBA), режется на ячейки."""
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if style == "glass":
        base = np.zeros((H, W, 4), np.float32); base[..., :3] = (140, 215, 250); base[..., 3] = 70
        streak = (np.sin((xx + yy) * 0.035) > 0.93) * 60.0
        base[..., 3] += streak; base[..., :3] += streak[..., None] * 1.5
    elif style == "wood":
        g = np.sin(yy * 0.11 + 3.2 * np.sin(xx * 0.008) + 1.4 * np.sin(xx * 0.031)) * 0.5 + 0.5
        base = np.zeros((H, W, 4), np.float32)
        base[..., 0] = 120 + 70 * g; base[..., 1] = 72 + 42 * g; base[..., 2] = 36 + 20 * g; base[..., 3] = 255
    elif style == "steel":
        n = r.standard_normal((H, W)).astype(np.float32); n = np.cumsum(n, axis=1) * 0.0  # без полос по строкам
        brush = r.standard_normal((H, 1)).astype(np.float32) * 6
        g = 120 + 80 * (1 - np.abs((yy - 540) / 260)).clip(0, 1) + brush
        base = np.zeros((H, W, 4), np.float32); base[..., :3] = g[..., None] * np.array([1.0, 1.02, 1.08]); base[..., 3] = 255
    else:  # obsidian: тёмное стекло с радужными разводами
        hue = (np.sin(xx * 0.012) + np.sin(yy * 0.017 + xx * 0.004)) * 0.5
        base = np.zeros((H, W, 4), np.float32)
        base[..., 0] = 40 + 60 * (0.5 + 0.5 * np.sin(hue * 6)); base[..., 1] = 20 + 40 * (0.5 + 0.5 * np.sin(hue * 6 + 2))
        base[..., 2] = 60 + 80 * (0.5 + 0.5 * np.sin(hue * 6 + 4)); base[..., 3] = 255
    return base.clip(0, 255)


class Material:
    def __init__(self, k, seed=1):
        self.name, self.col, self.hard, self.style = MATS[k]
        r = np.random.default_rng(seed + k)
        self.RAD = 175.0                                     # «самоцвет»-восьмиугольник в центре
        ang = np.linspace(0, 2 * np.pi, 9)[:-1] + np.pi / 8
        self.poly = [(C[0] + self.RAD * math.cos(a), C[1] + self.RAD * math.sin(a)) for a in ang]
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(self.poly, fill=255); mask = np.asarray(m) > 0
        ys, xs = np.nonzero(mask); self.box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        n = 150; pts = []
        while len(pts) < n:
            p = C + r.uniform(-self.RAD, self.RAD, 2)
            if mask[int(p[1]), int(p[0])]: pts.append(p)
        self.seeds = np.array(pts)
        lab = cKDTree(self.seeds).query(np.c_[xs, ys])[1]
        self.N = n; self.alive = np.ones(n, bool); self.hp = np.ones(n); self.heat = np.zeros(n)
        tex = rng_tex(self.style, seed + k)
        self.cells = []; self.cen = np.zeros((n, 2)); self.rad = np.zeros(n)
        edge_col = {"glass": (230, 250, 255, 230), "wood": (70, 40, 18, 255), "steel": (70, 74, 84, 255), "obsidian": (255, 200, 255, 160)}[self.style]
        for i in range(n):
            sel = lab == i; cx, cy = xs[sel], ys[sel]
            x0, y0, x1, y1 = cx.min(), cy.min(), cx.max() + 1, cy.max() + 1
            a = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); a[cy - y0, cx - x0] = tex[cy, cx].astype(np.uint8)
            im = Image.fromarray(a, "RGBA")
            ma = Image.fromarray(((a[..., 3] > 0) * 255).astype(np.uint8))       # контур ячейки
            edge = Image.fromarray(np.asarray(ma.filter(ImageFilter.MaxFilter(3))) - np.asarray(ma.filter(ImageFilter.MinFilter(3))))
            el = Image.new("RGBA", im.size, edge_col); im.paste(el, (0, 0), edge.point(lambda v: 255 if v > 0 else 0))
            self.cells.append((im, int(x0), int(y0), ma))
            self.cen[i] = (cx.mean(), cy.mean()); self.rad[i] = math.sqrt(sel.sum() / math.pi)
        self.layer = None; self.dirty = True

    def remaining(self):
        return float(self.alive.mean())


class SaberCut:
    def __init__(self, seed=1):
        self.rng = np.random.default_rng(seed)
        self.L, self.k, self.hl = 175.0, 0.78, 34 * 0.78        # полудлина меча, масштаб, полу-рукоять
        self.round = 0; self.mat = Material(0, seed); self.t_round = 0.0; self.state = "in"   # in → cut → done
        self.p = np.array([960.0, 220.0]); self.v = np.array([260.0, 0.0]); self.th = -0.4; self.om = 7.5
        self.ign = 0.0; self.debris = []; self.sparks = []; self.stamp = None; self.t = 0.0
        self.set_bg()

    def set_bg(self):
        bg, tx = S.make_layers([["Can the ", ("LIGHTSABER", "p"), " cut"], [(self.mat.name, "c"), "?"]], (960, 760))
        bg = bg.convert("RGBA"); bg._blend = True; d = ImageDraw.Draw(bg, "RGBA")
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((C[0] - R, C[1] - R, C[0] + R, C[1] + R), outline=S.RING + (150,), width=12)
        bg.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10)))
        ImageDraw.Draw(bg, "RGBA").ellipse((C[0] - R, C[1] - R, C[0] + R, C[1] + R), outline=S.RING + (255,), width=5)
        bg.alpha_composite(tx); self.bg = bg; self.hud_xy = getattr(tx, "hud_xy", (255, 640))

    def ends(self):
        u = np.array([math.cos(self.th), math.sin(self.th)]); return self.p - u * self.L, self.p + u * self.L, u

    def step(self, dt):
        self.t += dt; self.t_round += dt
        if self.state == "in":
            if self.t_round > 0.9: self.state = "fight"
            self.ign = min(1.0, self.t_round / 0.4)
        if self.state in ("fight", "in"):
            self.v[1] += G * dt; self.p += self.v * dt; self.th += self.om * dt
        a, b, u = self.ends()
        for e in (a, b):                                       # стенка круга
            d = e - C; dist = np.linalg.norm(d)
            if dist > R - 8:
                n = d / dist; self.p -= n * (dist - (R - 8)); vn = self.v @ n
                if vn > 0: self.v -= 2 * vn * n; self.v *= 0.995
                self.om = -self.om if self.rng.random() < 0.25 else self.om
        if self.state != "fight": return
        m = self.mat; idx = np.nonzero(m.alive)[0]
        if len(idx) == 0: return
        q = m.cen[idx]; ab = b - a; s = np.clip((q - a) @ ab / (ab @ ab), 0, 1); cp = a + s[:, None] * ab
        dist = np.linalg.norm(q - cp, axis=1); hit = dist < m.rad[idx] * 0.85 + 7
        if hit.any():
            hi = idx[hit]; r_ = (cp[hit] - self.p); bs = np.linalg.norm(self.v + self.om * np.c_[-r_[:, 1], r_[:, 0]], axis=1)
            dmg = bs * dt / (40.0 * m.hard); m.hp[hi] -= dmg; m.heat[hi] = np.minimum(1.0, m.heat[hi] + dmg * (6 if m.style == 'steel' else 2))
            for j, c in zip(hi[: 3], cp[hit][: 3]):
                if self.rng.random() < 0.5: self.spark(c, m)
            broke = hi[m.hp[hi] <= 0]
            for j in broke: self.break_cell(j, cp[hit][0])
            # отскок от уцелевшего материала (тяжёлые материалы отталкивают меч)
            k = np.argmin(dist[hit] - m.rad[hi] * 0.85); c0 = cp[hit][k]
            n = c0 - C; n /= max(np.linalg.norm(n), 1e-6); vn = self.v @ n
            if vn < 0: self.v -= (1 + 0.9) * vn * n * min(1.0, 0.35 + m.hard / 8)
            pen = (m.rad[hi[k]] * 0.85 + 7) - dist[hit][k]; self.p += n * min(pen, 6) * min(1.0, m.hard / 4)
            if np.linalg.norm(self.v) < 300: self.v = self.v / max(np.linalg.norm(self.v), 1e-6) * 300
            if self.rng.random() < 0.02 * m.hard: self.om = -self.om
        if m.remaining() < 0.04:                              # добивание: остаток рассыпается
            for j in np.nonzero(m.alive)[0]: self.break_cell(j, C)
            self.state = "cut"; self.stamp = self.t

    def spark(self, c, m):
        col = {"glass": (220, 250, 255), "wood": (255, 170, 60), "steel": (255, 220, 120), "obsidian": (255, 140, 255)}[m.style]
        for _ in range(3):
            a = self.rng.uniform(0, 2 * np.pi); sp = self.rng.uniform(150, 650)
            self.sparks.append([c[0], c[1], math.cos(a) * sp, math.sin(a) * sp - 120, self.t, col])

    def break_cell(self, j, cp):
        m = self.mat; m.alive[j] = False; m.dirty = True
        d = m.cen[j] - cp; d = d / max(np.linalg.norm(d), 1e-6)
        v = d * self.rng.uniform(120, 380) + self.v * 0.25 + [0, -160]
        im, x0, y0, _ = m.cells[j]
        self.debris.append([m.cen[j][0], m.cen[j][1], v[0], v[1], self.rng.uniform(-6, 6), 0.0, im, self.t,
                            (m.cen[j][0] - x0, m.cen[j][1] - y0)])

    def frame(self, t):
        if self.state == "cut" and t - self.stamp > 1.6:
            self.round += 1; self.mat = Material(self.round); self.state = "in"; self.t_round = 0.0; self.set_bg()
        dt = 1 / FPS
        for d in self.debris:
            d[3] += G * dt; d[0] += d[2] * dt; d[1] += d[3] * dt; d[5] += d[4] * dt
            rel = np.array([d[0], d[1]]) - C; dist = np.linalg.norm(rel)
            if dist > R - 14:                                  # осколки бьются о стенку и оседают
                n = rel / dist; d[0], d[1] = C + n * (R - 14); vn = d[2] * n[0] + d[3] * n[1]
                if vn > 0: d[2] -= 1.5 * vn * n[0]; d[3] -= 1.5 * vn * n[1]; d[2] *= 0.8; d[3] *= 0.8; d[4] *= 0.6
        self.debris = [d for d in self.debris if t - d[7] < 3.5]
        for s in self.sparks: s[3] += G * 0.6 * dt; s[0] += s[2] * dt; s[1] += s[3] * dt
        self.sparks = [s for s in self.sparks if t - s[4] < 0.45]

    def material_layer(self):
        m = self.mat
        if m.dirty:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for i in np.nonzero(m.alive)[0]:
                im, x0, y0, _ = m.cells[i]; lay.alpha_composite(im, (x0, y0))
            m.layer = lay; m.dirty = False
        return m.layer

    def draw(self, t):
        im = self.bg.copy(); im._blend = True
        m = self.mat; mi = min(1.0, self.t_round / 0.5) if self.state == "in" else 1.0
        ml = self.material_layer()
        if mi < 1: ml = Image.blend(Image.new("RGBA", ml.size, (0, 0, 0, 0)), ml, mi)
        im.alpha_composite(ml)
        hot = np.nonzero(m.alive & (m.heat > 0.05))[0]           # раскалённые края разрезов
        if len(hot):
            glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            hc = {"glass": (200, 245, 255), "wood": (255, 120, 30), "steel": (255, 110, 20), "obsidian": (255, 60, 220)}[m.style]
            for i in hot:
                _, x0, y0, ma = m.cells[i]; a = int(210 * min(1.0, m.heat[i]))
                glow.paste(Image.new("RGBA", ma.size, hc + (a,)), (x0, y0), ma)
            im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(3)))
            m.heat *= 0.93 if m.style != 'steel' else 0.975
        for d in self.debris:                                    # осколки
            sp, a = d[6], 1.0 - max(0.0, (t - d[7] - 2.6) / 0.9)
            r = sp.rotate(math.degrees(d[5]), expand=True, resample=Image.BILINEAR)
            if a < 1: r.putalpha(r.getchannel("A").point(lambda v: int(v * a)))
            im.alpha_composite(r, (int(d[0] - r.width / 2), int(d[1] - r.height / 2)))
        dd = ImageDraw.Draw(im, "RGBA")
        for s in self.sparks:
            u = (t - s[4]) / 0.45; L = 9 * (1 - u)
            dd.line((s[0], s[1], s[0] - s[2] * 0.012, s[1] - s[3] * 0.012), fill=s[5] + (int(255 * (1 - u)),), width=3)
        TH.saber(im, self.p[0], self.p[1], self.L, self.th, k=self.k, ext=self.ign)
        # HUD слева: материал и прочность
        x, y = self.hud_xy; f = ImageFont.truetype(S.F_BOLD, 46); rem = m.remaining() if self.state != "cut" else 0.0
        s_ = f"{m.name}  {rem * 100:.0f}%"
        dd = ImageDraw.Draw(im, "RGBA")
        dd.text((x - dd.textlength(s_, font=f) / 2, y - 28), s_, font=f, fill=m.col + (255,), stroke_width=4, stroke_fill=(0, 0, 0))
        dd.rounded_rectangle((x - 170, y + 34, x + 170, y + 50), 8, fill=(40, 40, 48, 255))
        dd.rounded_rectangle((x - 170, y + 34, x - 170 + 340 * rem, y + 50), 8, fill=m.col + (255,))
        # справа: лестница материалов (прогресс серии)
        fr = ImageFont.truetype(S.F_BOLD, 30); y0 = 540 - len(MATS) * 46 / 2
        for i, (nm, col, _, _) in enumerate(MATS):
            yy = y0 + i * 46; done = i < self.round or (i == self.round and self.state == "cut"); cur = i == self.round
            c = col if cur else ((120, 120, 128) if not done else (90, 200, 110))
            lab = ("✓ " if done else ("▶ " if cur else "   ")) + nm
            dd.text((1500, yy), lab, font=fr, fill=c + (255,), stroke_width=3 if cur else 0, stroke_fill=(0, 0, 0))
        if t < 2.6:                                             # хук: вопрос серии крупно сверху
            a = int(255 * min(1.0, (2.6 - t) / 0.4)); fh = ImageFont.truetype(S.F_BOLD, 64); s_ = "Which one is UNCUTTABLE?"
            dd.text((960 - dd.textlength(s_, font=fh) / 2, 18), s_, font=fh, fill=(255, 214, 10, a), stroke_width=6, stroke_fill=(0, 0, 0, a))
        if self.state == "cut":                                 # штамп «CUT!»
            u = (t - self.stamp); sc = 1.0 + 0.5 * max(0.0, 1 - u / 0.18)
            fs = ImageFont.truetype(S.F_BOLD, int(120 * sc)); s_ = "CUT!"
            a = int(255 * min(1.0, max(0.0, (1.6 - u) / 0.4)))
            dd.text((960 - dd.textlength(s_, font=fs) / 2, 470 - 60 * sc), s_, font=fs, fill=(255, 214, 10, a), stroke_width=8, stroke_fill=(0, 0, 0, a))
        return im.convert("RGB")


def frames(out, times):
    sim = SaberCut(); fi = 0; got = {}; tl = []
    tmax = max(times)
    while fi / FPS <= tmax:
        t = fi / FPS
        for _ in range(SUB): sim.step(1 / FPS / SUB)
        sim.frame(t)
        if sim.state == "cut" and (not tl or tl[-1][0] != sim.round): tl.append((sim.round, round(t, 1)))
        if any(abs(t - x) < 0.5 / FPS for x in times): got[round(t, 1)] = sim.draw(t)
        fi += 1
    print("раунды закончены на (раунд, сек):", tl)
    ks = sorted(got); cols = 2; tw = 600; th = 338
    sheet = Image.new("RGB", (cols * tw, ((len(ks) + cols - 1) // cols) * th))
    for i, k in enumerate(ks):
        fr = got[k].resize((tw, th), Image.LANCZOS); ImageDraw.Draw(fr).text((8, 6), f"{k:.1f} s", fill=(255, 255, 0))
        sheet.paste(fr, ((i % cols) * tw, (i // cols) * th))
    sheet.save(out, quality=75)
    got[ks[len(ks) // 2]].save(out.replace(".jpg", "_full.jpg"), quality=85)


if __name__ == "__main__":
    if sys.argv[1] == "frames":
        frames(sys.argv[2], [float(x) for x in (sys.argv[3].split(",") if len(sys.argv) > 3 else "0.5,4,9,16,24,32,42,58".split(","))])
