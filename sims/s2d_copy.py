"""Механики Satisfying 2D Sims, скопированные по покадровым замерам их ролика (шаг 0,1 с; см. S2DS_NOTES.md),
с нашими добавками: моти-мордочки на шарах, свои мелодии (общественное достояние), подпись Mochiverse Sims."""
import math, colorsys
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
from engine import W, H, CX, CY, R0
from refrules import HookWorld
import build_long as BL
import s2d as S
from s2d import C, PAL, RING, F_BOLD

# цвета уровней «удвоения»: <1000, THOUSAND, MILLION, BILLION, TRILLION, QUADRILLION, QUINTILLION — индексы VBASE.. в палитре спрайтов
VCOL = [(95, 228, 252), (80, 150, 255), (150, 105, 255), (215, 95, 235), (255, 95, 170), (255, 155, 172), (255, 186, 96)]   # цвета уровней как у образца
VBASE = len(PAL); PAL.extend(VCOL)
BL.TUNES.update({
    # Скотт Джоплин, «The Entertainer» (1902)
    "entertainer": [62, 63, 64, 72, 64, 72, 64, 72, 72, 74, 75, 76, 72, 74, 76, 71, 74, 72,
                    62, 63, 64, 72, 64, 72, 64, 72, 69, 67, 66, 69, 72, 76, 74, 72, 69, 74],
    # Моцарт, «Rondo alla Turca»
    "turca": [71, 69, 68, 69, 72, 74, 72, 71, 72, 76, 77, 76, 75, 76, 83, 81, 80, 81, 83, 81, 80, 81, 84,
              81, 84, 83, 81, 79, 81, 83, 81, 79, 81, 83, 81, 79, 78, 76],
    # Бах, Прелюдия до мажор BWV 846 — арпеджио, каждый такт дважды
    "prelude": sum(([a, b, c, d, e, c, d, e] * 2 for a, b, c, d, e in
                    [(60, 64, 67, 72, 76), (60, 62, 69, 74, 77), (59, 62, 67, 74, 77), (60, 64, 67, 72, 76),
                     (60, 64, 69, 76, 81), (60, 62, 66, 69, 74), (59, 62, 67, 74, 79), (59, 60, 64, 67, 72)]), []),
})


def hsv(h, s=0.85, v=1.0): return tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h % 1.0, s, v))


def smooth(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


def glow_line(im, pts, col, width, blur=6, alpha=140):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line(pts, fill=col + (alpha,), width=width * 3, joint="curve")
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur))); ImageDraw.Draw(im, "RGBA").line(pts, fill=col + (255,), width=width, joint="curve")


def seg_collide(w, segs, vel=None, e=0.9, thick=3.0):
    """Шары против отрезков (лезвия). vel(q) — скорость точки отрезка. Возвращает маску ударов."""
    hit = np.zeros(len(w.p), bool)
    for a, b in segs:
        a = np.asarray(a, float); b = np.asarray(b, float); ab = b - a; L2 = max(ab @ ab, 1e-9)
        s = np.clip((w.p - a) @ ab / L2, 0, 1); q = a + s[:, None] * ab; d = w.p - q; dist = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
        m = dist < w.r + thick
        if not m.any(): continue
        idx = np.where(m)[0]; n = d[idx] / dist[idx][:, None]
        w.p[idx] = q[idx] + n * (w.r[idx] + thick)[:, None]
        vb = vel(q[idx]) if vel is not None else np.zeros((len(idx), 2))
        vr = np.einsum("ij,ij->i", w.v[idx] - vb, n); g = vr < 0
        w.v[idx[g]] -= ((1 + e) * vr[g])[:, None] * n[g]; hit[idx[g]] = True
    return hit


class PBase:
    """Механика на частицах (без движка): своё время, события, шаг."""
    q = [["?"], ["?"]]; tune = "elise"; label = "Balls"; end = None; t_full = None; hud = True
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed); self.t = 0.0; self._ev = []; self.setup()
    def ev(self, kind, val=0): self._ev.append((self.t, kind, val))
    def events(self): return self._ev
    def step(self, dt): self.sub(dt); self.t += dt
    def frame(self, t): pass


class GBase:
    """Механика на движке (шары с гравитацией и столкновениями)."""
    q = [["?"], ["?"]]; tune = "elise"; label = "Balls"; end = None; t_full = None; t_burst = None; hud = True
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed); self.cd = np.zeros(0); self.spark = []; self.make(); self.setup()
    def step(self, dt): self.w.step(self, dt)
    def frame(self, t): pass
    def events(self): return self.w.events
    def substep(self, w, dt):
        if len(self.cd) < len(w.p): self.cd = np.r_[self.cd, np.zeros(len(w.p) - len(self.cd))]
        self.cd = self.cd[: len(w.p)] - dt; self.mech(w, dt)
    def on_wall(self, w, idx, pts, ns): pass
    def add(self, p, v, r, col, cd=0.4):
        self.w.add(p, v, r, col); self.cd = np.r_[self.cd, np.full(len(np.atleast_2d(p)), cd)]
    def colors(self, k): return self.rng.integers(1, 12, k)
    def value(self): return int(self.w.n)
    def burst(self, t, center, speed=(600, 1200)):
        w = self.w; self.t_burst = t; self.burst_c = np.asarray(center, float); self.end = t + 1.35; w.ev("boom"); w.e_ball = 0.0
        d = w.p - self.burst_c; dist = np.maximum(np.linalg.norm(d, axis=1), 1)
        w.v = d / dist[:, None] * (self.rng.uniform(*speed, len(d)) * (0.5 + dist / 600))[:, None]


def crush3(sim, w, idx, spd=300.0, up=0.0, r_new=None, white=True, one_color=False, side=False):
    """Раздавленный шар → 3: сам остаётся + два осколка веером; на миг все трое белые, искры."""
    if not len(idx): return
    if r_new is not None: w.r[idx] = np.maximum(r_new[0], w.r[idx] * r_new[1])
    r = w.r[idx]; n0 = len(w.p)
    for i in idx[:12]: sim.spark.append((float(w.p[i][0]), float(w.p[i][1]), w.t, 12, float(sim.rng.uniform(0, 1))))
    for _ in range(2):
        a = sim.rng.uniform(0, 2 * math.pi, len(idx)); dv = np.c_[np.cos(a), np.sin(a) - up]
        if side: a = sim.rng.choice([0.0, math.pi], len(idx)) + sim.rng.uniform(-0.5, 0.5, len(idx)); dv = np.c_[np.cos(a), 0.4 * np.abs(np.sin(a))]   # под плитой — только вбок
        dv /= np.linalg.norm(dv, axis=1)[:, None]
        sim.add(w.p[idx] + dv * r[:, None] * 1.1, dv * spd, r, sim.colors(len(idx)))
    new = np.r_[idx, np.arange(n0, len(w.p))]; cols = w.col[new].copy(); cols[: len(idx)] = sim.colors(len(idx))
    if one_color: cols[:] = sim.colors(1)[0]                 # как у образца: все раздавленные за одно смыкание — одного нового цвета
    if white and hasattr(sim, "recolor"): w.col[new] = 12; sim.recolor.append((w.t + 0.14, new, cols))
    else: w.col[new] = cols
    w.ev("split", len(idx))


def do_recolor(sim, w):
    due = [x for x in sim.recolor if x[0] <= w.t]
    for _, idx, cols in due:
        ok = idx < len(w.col); w.col[idx[ok]] = cols[ok]
    sim.recolor = [x for x in sim.recolor if x[0] > w.t]


# =============== «Every CRUSHED ball becomes 3» — круг и две дуги-челюсти на штоке (B160–A11) ===============
class JawsSim(S.CircleSim):
    q = [["Every ", ("CRUSHED", "r"), " ball becomes 3"], ["How many until it ", ("BURSTS", "y"), "?"]]
    tune = "elise"; r0 = 12.5; cap = 2060; full_frac = 0.8; hold = 2.4   # у образца: полный ≈967 → взрыв на 2,059
    RA = 168.0; REST = 229.0; SWAP = 294.0; START = (-190.0, 90.0); DIR = 0.0; SCOOP = 6.0
    # профиль как у образца: стоят 1.5 с → рывок 0.7 с (сквозь друг друга) → стоят 0.3 с → рывок назад 0.6 с; цикл 3.1 с
    PROF = [(0.0, 1.5, -1, -1), (1.5, 2.2, -1, 1), (2.2, 2.5, 1, 1), (2.5, 3.1, 1, -1)]
    def setup(self):
        self.w.add(C + np.array(self.START), np.array([math.cos(self.DIR), math.sin(self.DIR)]) * self.v0, self.r0, 1)
        self.cd = np.zeros(1); self.sgn_prev = -1.0; self.recolor = []
    def off(self, t):
        """Смещение голубой ∩ от центра (−: вверху), её скорость; розовая ∪ — зеркально."""
        tc = (t + 0.9) % 3.1                      # первое смыкание через ~1 с после старта
        for a, b, s0, s1 in self.PROF:
            if a <= tc < b:
                y0 = -self.REST if s0 < 0 else self.SWAP; y1 = -self.REST if s1 < 0 else self.SWAP
                u = (tc - a) / (b - a); e = smooth(u); de = 6 * u * (1 - u) / (b - a)
                return y0 + (y1 - y0) * e, (y1 - y0) * de
        return -self.REST, 0.0
    def ys(self, t):
        o, v = self.off(t); return CY + o, CY - o, v
    def mech(self, w, dt):
        do_recolor(self, w)
        yc, yr, vy = self.ys(w.t)
        for ya, top, vya in ((yc, True, vy), (yr, False, -vy)):
            ctr = np.array([CX, ya]); dv = w.p - ctr; dist = np.maximum(np.linalg.norm(dv, axis=1), 1e-6)
            dome = (dv[:, 1] <= 3) if top else (dv[:, 1] >= -3)
            band = dome & (np.abs(dist - self.RA) < w.r + 4)
            if band.any():                                  # сама дуга — твёрдая стенка с обеих сторон
                idx = np.where(band)[0]; sg = np.sign(dist[idx] - self.RA); sg[sg == 0] = 1; n = dv[idx] / dist[idx][:, None] * sg[:, None]
                w.p[idx] = ctr + dv[idx] / dist[idx][:, None] * (self.RA + sg * (w.r[idx] + 4))[:, None]
                vr = w.v[idx] - np.array([0, vya]); vn = np.einsum("ij,ij->i", vr, n); g = vn < 0
                w.v[idx[g]] -= (2 * vn[g])[:, None] * n[g]
            if abs(vya) > 40 and self.phase in ("run", "full"):   # рывок: как у образца, шары в «ковше» едут вместе с дугой
                dv = w.p - ctr; dist = np.maximum(np.linalg.norm(dv, axis=1), 1e-6)
                ins = np.where(np.where(dome, dist < self.RA - 2, dist < self.RA + self.SCOOP))[0]
                if len(ins):
                    w.p[ins, 1] += vya * dt; lim = self.RA - w.r[ins] - 4; o = dist[ins] > lim
                    if o.any():                                 # открытая сторона ковша держит шары, пока он едет
                        jj = ins[o]; nn = dv[jj] / dist[jj][:, None]; w.p[jj] = ctr + nn * lim[o][:, None]
                        vn = np.einsum("ij,ij->i", w.v[jj], nn); g = vn > 0; w.v[jj[g]] -= (2 * vn[g])[:, None] * nn[g]
        sgn = 1.0 if yc > yr else -1.0
        if sgn != self.sgn_prev:                     # центры дуг совпали: «О» сомкнулось — всё внутри раздавлено в 3
            mid = np.array([CX, (yc + yr) / 2])
            inside = np.where((np.linalg.norm(w.p - mid, axis=1) < self.RA + 10) & (self.cd[: len(w.p)] <= 0))[0][: max(0, (self.cap - w.n) // 2)]
            self.cd[inside] = 0.8; crush3(self, w, inside, spd=self.v0, one_color=True)
            for sx in (-1, 1):
                for k in range(3): self.spark.append((CX + sx * self.RA, mid[1] + self.rng.uniform(-8, 8), w.t, 12, 0.25 * k))
        self.sgn_prev = sgn
    def draw_over(self, im, d, t):
        if self.phase == "burst" and t - self.t_burst > 0.3: return
        yc, yr, _ = self.ys(self.w.t); d = ImageDraw.Draw(im, "RGBA")
        d.line((CX, CY - R0 - 14, CX, CY + R0 + 14), fill=(225, 225, 235, 255), width=4)
        for yy in (CY - R0 - 16, CY + R0 + 16): d.rectangle((CX - 9, yy - 13, CX + 9, yy + 13), outline=RING + (255,), width=3)
        for ya, col, a0, a1 in ((yc, (40, 220, 255), 180, 360), (yr, (255, 60, 110), 0, 180)):
            box = (CX - self.RA, ya - self.RA, CX + self.RA, ya + self.RA)
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).arc(box, a0, a1, fill=col + (150,), width=22)
            im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(7))); ImageDraw.Draw(im, "RGBA").arc(box, a0, a1, fill=col + (255,), width=7)


# =============== «The STAR splits every ball in two» — парабола, звезда в фокусе, крышка (B115–B157) ===============
class StarSim(PBase):
    q = [["The ", ("STAR", "y"), " splits every ball in two"], ["How many until the ", ("LID", "c"), " breaks?"]]
    tune = "twinkle"; target = 16384; SPD = 700.0; draw_all = True                 # у образца ~700 px/с, удвоение раз в ~2.9 с
    y0, yj, yv, hw = 76, 525, 985, 430
    def setup(self):
        self.a = (self.yv - self.yj) / self.hw ** 2; self.F = np.array([CX, self.yv - 1 / (4 * self.a)])
        self.p = np.array([[CX + 150.0, self.y0 + 24]]); self.v = np.array([[0.0, self.SPD]]); self.cd = np.zeros(1)
        self.prev = self.p.copy(); self.trail = np.zeros((H, W, 3), np.float32); self.broken = None; self.flash = -9.0
    def sub(self, dt):
        if self.t < 0.5: return
        p, v = self.p, self.v; p += v * dt; self.cd -= dt
        m = np.where((p[:, 1] < self.yj) & (np.abs(p[:, 0] - CX) > self.hw))[0]
        v[m, 0] = 0.0; v[m, 1] = np.where(v[m, 1] < 0, -self.SPD, self.SPD); p[m, 0] = CX + np.sign(p[m, 0] - CX) * (self.hw - 1)   # в угол — выпрямляем в вертикаль
        if self.broken is None:
            m = np.where(p[:, 1] < self.y0)[0]
            if len(m): v[m, 1] = np.abs(v[m, 1]); p[m, 1] = self.y0; self.ev("hit", len(m))
        yb = self.yv - self.a * (p[:, 0] - CX) ** 2; m = np.where((p[:, 1] > yb) & (p[:, 1] > self.yj))[0]
        if len(m):                                   # оптика параболы: вертикальный луч → в фокус, луч из фокуса → вертикально вверх
            p[m, 1] = yb[m] - 0.5
            toF = self.F - p[m]; toF /= np.maximum(np.linalg.norm(toF, axis=1), 1e-6)[:, None]
            fromF = -np.einsum("ij,ij->i", toF, v[m]) / self.SPD > 0.9
            v[m] = np.where(fromF[:, None], np.array([0.0, -self.SPD]), toF * self.SPD)
        dF = np.linalg.norm(p - self.F, axis=1); s = np.where((dF < 14) & (self.cd <= 0))[0][: max(0, self.target - len(p))]
        if len(s):
            self.cd[s] = 0.3; d = self.rng.uniform(0.08, 0.42, len(s))            # как у образца: оба осколка расходятся ±δ → радужный занавес на всю ширину
            phi = np.arctan2(v[s, 0], v[s, 1]); v[s] = self.fold(phi + d); nv = self.fold(-phi + self.rng.uniform(-0.3, 0.3, len(s)))   # второй — зеркально: обе половины сразу
            self.p = np.vstack([p, p[s]]); self.v = np.vstack([v, nv]); self.cd = np.r_[self.cd, np.full(len(s), 0.3)]
            self.prev = np.vstack([self.prev, self.prev[s]]); self.flash = self.t; self.ev("split", len(s))
        if self.broken is None and len(self.p) >= self.target:
            self.broken = self.t; self.t_full = self.t; self.end = self.t + 1.9; self.ev("boom")
    def fold(self, phi):
        """Направление из фокуса только в «рабочий» сектор параболы: |u| от 4f²/hw до hw (иначе луч уйдёт мимо стенок)."""
        f = 1 / (4 * self.a); lo = 2 * np.arctan(4 * f * f / self.hw / (2 * f)) + 0.02; hi = 2 * np.arctan(self.hw / (2 * f)) - 0.04
        sg = np.where(phi < 0, -1.0, 1.0); m = np.abs((phi + np.pi) % (2 * np.pi) - np.pi)
        for _ in range(3): m = np.where(m > hi, 2 * hi - m, m); m = np.where(m < lo, 2 * lo - m, m)
        ph = sg * m; return np.c_[np.sin(ph), np.cos(ph)] * self.SPD
    def value(self): return int(len(self.p))
    def hue(self, x): return ((x - (CX - self.hw)) / self.hw) % 1.0 * 0.92      # две радуги: левая и правая половина
    def draw(self, im, d, t, hist):
        tl = Image.new("RGB", (W, H)); g = ImageDraw.Draw(tl)
        for (x0, y0), (x1, y1) in zip(self.prev, self.p): g.line((x0, y0, x1, y1), fill=hsv(self.hue(x1)), width=2)
        self.prev = self.p.copy()
        self.trail = np.maximum(self.trail * 0.986, np.asarray(tl, np.float32))  # насыщенный радужный «занавес» во всю высоту, не белый
        base = np.asarray(im.convert("RGB"), np.float32); out = np.maximum(base, self.trail).astype(np.uint8)
        im.paste(Image.fromarray(out).convert("RGBA")); d = ImageDraw.Draw(im, "RGBA")
        rb = 5.0 if len(self.p) <= 512 else 3.5
        for x, y in self.p[:9000]:
            c = hsv(self.hue(x), 0.35, 1.0); d.ellipse((x - rb, y - rb, x + rb, y + rb), fill=c + (255,))
        a, yj, yv, hw, y0 = self.a, self.yj, self.yv, self.hw, self.y0
        xs = np.linspace(CX - hw, CX + hw, 140); pts = [(CX - hw, y0 - 10)] + [(x, yv - a * (x - CX) ** 2) for x in xs] + [(CX + hw, y0 - 10)]
        glow_line(im, pts, RING, 4, blur=5, alpha=90); d = ImageDraw.Draw(im, "RGBA")
        if self.broken is None:
            d.line((CX - hw, y0 - 3, CX + hw, y0 - 3), fill=(150, 110, 255, 255), width=3); d.line((CX - hw, y0 - 10, CX + hw, y0 - 10), fill=(150, 110, 255, 255), width=3)
            if not hasattr(self, "cracks"):                                  # трещины крышки копятся с числом шаров (как у образца)
                rc = np.random.default_rng(3); self.cracks = []
                for _ in range(48):
                    x = rc.uniform(CX - hw + 10, CX + hw - 10); pts = [(x, y0 - 6.5)]
                    for _k in range(rc.integers(3, 7)): x += rc.uniform(-26, 26); pts.append((x, y0 - 6.5 + rc.uniform(-3, 3)))
                    self.cracks.append(pts)
            kc = int(len(self.cracks) * max(0.0, math.log2(max(1, len(self.p))) - 4) / 10)
            for pts in self.cracks[:kc]: d.line(pts, fill=(235, 235, 255, 210), width=1)
        else:
            k = t - self.broken
            for j in range(6):
                sg = -1 if j < 3 else 1; L = hw / 3; cx_ = CX + (j - 2.5) * L + sg * 170 * k; cy_ = y0 - 6 - (420 - 70 * (j % 3)) * k + 700 * k * k; ang = sg * (1.5 + 0.4 * j) * k
                d.line((cx_ - L / 2 * math.cos(ang), cy_ - L / 2 * math.sin(ang), cx_ + L / 2 * math.cos(ang), cy_ + L / 2 * math.sin(ang)), fill=(150, 110, 255, 255), width=4)
        fl = max(0.0, 1 - (t - self.flash) / 0.2); big = 0 if self.broken is None else max(0.0, 1 - (t - self.broken) / 1.2)
        star(im, self.F[0], self.F[1], 11 + 4 * fl + 10 * big, (255, 214, 10), 0.35 + 0.65 * max(fl, big))


def star(im, x, y, r, col, glow=0.4):
    """Звезда в фокусе + четырёхлучевой блик (как у образца при вспышке)."""
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    for L, wd in ((r * 4.5 * glow, 3), (r * 3 * glow, 5)):
        g.line((x - L, y, x + L, y), fill=col + (200,), width=wd); g.line((x, y - L, x, y + L), fill=col + (200,), width=wd)
    g.ellipse((x - r * 1.8, y - r * 1.8, x + r * 1.8, y + r * 1.8), fill=col + (int(110 * glow),))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
    pts = [(x + (r if k % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + k * math.pi / 5), y + (r if k % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    ImageDraw.Draw(im, "RGBA").polygon(pts, fill=col + (255,))


# =============== «Every bounce DOUBLES it / A QUINTILLION before it falls?» — перевёрнутый треугольник (C13–C36) ===============
LEVELS = [("THOUSAND", 10 ** 3), ("MILLION", 10 ** 6), ("BILLION", 10 ** 9), ("TRILLION", 10 ** 12), ("QUADRILLION", 10 ** 15), ("QUINTILLION", 10 ** 18)]


class DoublesSim(PBase):
    """Копия S2DS C13–C35 по кадрам: перевёрнутый треугольник из толстых балок с заклёпками и шарнирами, шар падает из люка,
    слабая гравитация, отскоки гаснут, к концу дребезг на красной перекладине; на квинтиллионе перекладина гаснет — шар падает."""
    q = [["Every bounce ", ("DOUBLES", "c"), " it"], ["A ", ("QUINTILLION", "y"), " before it falls?"]]
    wm_xy = (1664, 702); tune = "greensleeves"; hud = False; r = 22.0; g = 630.0; E = 0.84; VMIN = 60.0; X0 = 1238.0; V0 = (0.0, 380.0); GOAL = 60
    TL, TR = np.array([532.0, 90.0]), np.array([1388.0, 90.0]); BL, BR = np.array([920.0, 790.0]), np.array([1000.0, 790.0]); BAND = 26.0
    LAD0, LADK = np.array([668.0, 425.0]), np.array([3.2, 5.7])                      # лесенка: точка N=1 и шаг на одно удвоение
    def setup(self):
        self.segs = [(self.TL, self.BL), (self.TR, self.BR), (self.TL, self.TR)]
        self.p = np.array([self.X0, self.TL[1] + self.r + 8.0]); self.v = np.array(self.V0, float)
        self.N = 1; self.bounces = 0; self.fell = None; self.t_q = None; self.lv_t = -9.0; self.lv = 0
        self.hit_t = -9.0; self.hit_n = np.array([0.0, 1.0]); self.rings = []; self.apex = []; self._vy = 0.0
        rs = np.random.default_rng(5); self.stars = [(rs.uniform(0, W), rs.uniform(0, H), rs.uniform(0.6, 1.6), int(rs.uniform(25, 75))) for _ in range(140)]
    def floor_open(self): return self.t_q is not None and self.t >= self.t_q + 0.55
    def sub(self, dt):
        if self.t < 0.6: return
        self.v[1] += self.g * dt; self.p = self.p + self.v * dt
        if self._vy < 0 <= self.v[1]: self.apex.append((round(self.t, 2), round(float(self.p[1]))))
        self._vy = self.v[1]
        segs = self.segs if self.floor_open() else self.segs + [(self.BL, self.BR)]
        for a, b in segs:
            ab = b - a; s = min(1.0, max(0.0, (self.p - a) @ ab / (ab @ ab))); q = a + s * ab; dv = self.p - q; dist = float(np.hypot(*dv))
            if dist < self.r and dist > 1e-6:
                n = dv / dist; self.p = q + n * self.r; vn = self.v @ n
                if vn < 0:
                    self.v -= (vn - max(self.E * -vn, min(-vn * 1.6, self.VMIN))) * n          # к концу не замирает: дребезжит, как у образца
                    if -vn > 30 and self.fell is None:                                  # микроконтакты в покое не считаем
                        self.bounces += 1; self.hit_t = self.t; self.hit_n = n.copy()
                        if self.bounces <= self.GOAL + 2: self.N *= 2
                        self.rings.append((float(q[0]), float(q[1]), self.t)); self.ev("hit", 1)
                        lv = self.level()
                        if lv != self.lv: self.lv = lv; self.lv_t = self.t
                        if self.bounces == self.GOAL: self.t_q = self.t
        if self.fell is None and self.p[1] > self.BL[1] + self.r + 12:
            self.fell = self.t; self.end = self.t + 2.2; self.t_full = self.t; self.ev("boom")
    def value(self): return int(self.N)
    def level(self): return sum(1 for _, v in LEVELS if self.N >= v)
    def lad(self, k): return self.LAD0 + self.LADK * k                                     # k — число удвоений (log2 N)
    def band(self, im, a, b, out, col):
        """Толстая балка: тёмная заливка, две светящиеся кромки, заклёпки."""
        a = np.asarray(a, float); b = np.asarray(b, float); u = (b - a) / np.linalg.norm(b - a); n = np.array([-u[1], u[0]])
        if n @ (np.asarray(out, float) - a) < 0: n = -n
        A2, B2 = a + n * self.BAND, b + n * self.BAND; d = ImageDraw.Draw(im, "RGBA")
        d.polygon([tuple(a), tuple(b), tuple(B2), tuple(A2)], fill=(14, 20, 34, 255))
        L = float(np.linalg.norm(b - a)); k = 0
        while k * 30 + 18 < L:
            c = a + u * (k * 30 + 18) + n * self.BAND * 0.5; d.ellipse((c[0] - 2, c[1] - 2, c[0] + 2, c[1] + 2), fill=(150, 160, 185, 150)); k += 1
        glow_line(im, [tuple(a), tuple(b)], col, 3, blur=5, alpha=150); glow_line(im, [tuple(A2), tuple(B2)], col, 2, blur=4, alpha=90)
        d = ImageDraw.Draw(im, "RGBA"); d.line([tuple(a), tuple(b)], fill=(235, 245, 255, 200), width=1)
    def pivot(self, d, c, red):
        x, y = c; d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(26, 30, 44, 255), outline=(175, 185, 205, 255), width=3)
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(235, 60, 80, 255) if red else (200, 205, 220, 255))
    def draw(self, im, d, t, hist):
        lv = self.level(); col = VCOL[min(lv, 6)] if self.fell is None else (255, 228, 140); fl = max(0.0, 1 - (t - self.lv_t) / 0.5)
        for x, y, rr, al in self.stars: d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(200, 210, 255, al))
        mid = (self.TL + self.TR + (self.BL + self.BR) / 2) / 3
        self.band(im, self.TL, self.BL, self.TL + np.array([-50.0, 0.0]), col); self.band(im, self.TR, self.BR, self.TR + np.array([50.0, 0.0]), col)
        self.band(im, self.TL + np.array([0.0, -self.BAND * 0.62]), self.TR + np.array([0.0, -self.BAND * 0.62]), mid, col)
        d = ImageDraw.Draw(im, "RGBA")
        for x0 in (1150, 1270):                                                           # люк: две «осы» и красная заслонка
            d.rectangle((x0, 76, x0 + 56, 94), fill=(30, 26, 14, 255))
            for k in range(-2, 7): d.polygon([(x0 + k * 10, 94), (x0 + k * 10 + 6, 94), (x0 + k * 10 + 24, 76), (x0 + k * 10 + 18, 76)], fill=(235, 180, 40, 255))
            d.rectangle((x0 - 30, 60, x0 + 86, 76), fill=(0, 0, 0, 255)); d.rectangle((x0 - 30, 94, x0 + 86, 110), fill=(0, 0, 0, 0))
        hopen = max(0.0, 1 - abs(t - 0.6) / 0.35)
        d.line((1206, 88, 1270, 88), fill=(230, 60, 70, int(255 * (1 - hopen))), width=3)
        flo = 0.0 if self.t_q is None else min(1.0, (t - self.t_q) / 0.55)               # перекладина белеет и гаснет
        fc = tuple(int(c0 + (c1 - c0) * flo) for c0, c1 in zip((225, 55, 70), (255, 240, 210)))
        if not (self.t_q is not None and t > self.t_q + 0.9):
            d.line((self.BL[0], self.BL[1], self.BR[0], self.BR[1]), fill=fc + (int(255 * (1 - max(0.0, (t - (self.t_q or 9e9) - 0.55) / 0.35))),), width=4)
        for c, red in ((self.TL, False), (self.TR, False), (self.BL, True), (self.BR, True)): self.pivot(d, c, red)
        # лесенка порядков вдоль левой балки
        f = ImageFont.truetype(F_BOLD, 21); kN = math.log2(max(1, self.N)); kmax = math.log2(10 ** 18)
        P0, P1 = self.lad(0), self.lad(kmax); d.line((P0[0], P0[1], P1[0], P1[1]), fill=(70, 76, 92, 255), width=2)
        Pk = self.lad(min(kN, kmax)); glow_line(im, [tuple(P0), tuple(Pk)], col, 3, blur=4, alpha=160); d = ImageDraw.Draw(im, "RGBA")
        for k, (nm, v) in enumerate(LEVELS):
            c = self.lad(math.log2(v)); on = self.N >= v; cc = VCOL[min(k + 1, 6)] if on else ((200, 165, 60) if k == 5 else (96, 98, 110))
            hx = [(c[0] + 10 * math.cos(math.pi / 6 + j * math.pi / 3), c[1] + 10 * math.sin(math.pi / 6 + j * math.pi / 3)) for j in range(6)]
            d.polygon(hx, fill=cc + (255,) if on else (20, 22, 30, 255), outline=cc + (255,))
            tw = d.textlength(nm, font=f); d.text((c[0] - 18 - tw, c[1] - 12), nm, font=f, fill=cc)
        # кольца на местах ударов
        self.rings = [z for z in self.rings if t - z[2] < 0.6]
        for x, y, t0 in self.rings:
            u = (t - t0) / 0.6; rr = self.r * (0.8 + 1.1 * u); d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=col + (int(170 * (1 - u)),), width=2)
            if u < 0.3:
                for j in range(5):
                    a_ = j * 2 * math.pi / 5 + t0 * 7; L0 = 6 + 30 * u; L1 = L0 + 12 * (1 - u / 0.3)
                    d.line((x + math.cos(a_) * L0, y + math.sin(a_) * L0, x + math.cos(a_) * L1, y + math.sin(a_) * L1), fill=(255, 255, 255, int(230 * (1 - u / 0.3))), width=2)
        # шар: свечение, приплюскивание при ударе, тонкое кольцо с бликом
        x, y = self.p; sq = max(0.0, 1 - (t - self.hit_t) / 0.14)
        glow = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); g = ImageDraw.Draw(glow); g.ellipse((80 - self.r - 12, 80 - self.r - 12, 80 + self.r + 12, 80 + self.r + 12), fill=col + (int(90 + 120 * fl),))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)), (int(x - 80), int(y - 80)))
        dd = int(2 * self.r); sp = S.sprite(VBASE + min(lv, 6), dd, int(round(5 * fl)))
        if sq > 0.02:
            sp = sp.resize((max(4, int(dd * (1 + 0.14 * sq))), max(4, int(dd * (1 - 0.24 * sq)))), Image.BILINEAR)
            sp = sp.rotate(math.degrees(math.atan2(self.hit_n[0], self.hit_n[1])), resample=Image.BILINEAR, expand=True)
        im.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height / 2))); d = ImageDraw.Draw(im, "RGBA")
        rr = self.r + 5; d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 255, 255, 70), width=1)
        d.arc((x - rr, y - rr, x + rr, y + rr), -60, -25, fill=(255, 255, 255, 220), width=2)
        # табло с числом (как у образца: тёмная плашка с подсветкой снизу)
        s = f"{self.N:,}"; size = 44 if len(s) < 14 else (38 if len(s) < 20 else 33); fb = ImageFont.truetype(F_BOLD, size)
        tw = d.textlength(s, font=fb); xc = min(1664, W - 50 - tw / 2); yt = 606 - size * 0.62; bw = tw / 2 + 26
        k = 0.0 if self.fell is None else (t - self.fell)
        if k < 0.45:
            d.rounded_rectangle((xc - bw, 568, xc + bw, 644), 10, fill=(24, 30, 48, 220)); d.line((xc - bw + 6, 644, xc + bw - 6, 644), fill=col + (255,), width=3)
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay); g.text((xc - tw / 2, yt), s, font=fb, fill=col + (255,), stroke_width=3, stroke_fill=col + (255,))
            im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5 + 7 * fl))); d = ImageDraw.Draw(im, "RGBA")
            d.text((xc - tw / 2, yt), s, font=fb, fill=(226, 234, 255))
        if self.fell is not None:
            rr = 30 + 420 * k; d = ImageDraw.Draw(im, "RGBA")
            d.ellipse((xc - rr, 606 - rr, xc + rr, 606 + rr), outline=col + (int(255 * max(0, 1 - k / 0.8)),), width=4)
            if 0.3 < k < 1.6:
                rng = np.random.default_rng(int(self.N % 1000))
                for j in range(140):
                    a = rng.uniform(0, 2 * math.pi); sp_ = rng.uniform(120, 560); ox = rng.uniform(-tw / 2, tw / 2)
                    px = xc + ox + math.cos(a) * sp_ * (k - 0.3); py = 606 + math.sin(a) * sp_ * (k - 0.3) + 300 * (k - 0.3) ** 2
                    al = int(255 * max(0, 1 - (k - 0.3) / 1.2)); d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(255, 255, 255, al) if j % 2 else col + (al,))


def pick_doubles(lo=60, hi=63, tmax=26.0):
    """Подбор старта: шар падает в щель после 60–63 отскоков (≥ квинтиллиона), к концу дребезжит внизу."""
    best = None
    for x0 in (-150.0, -60.0, 60.0, 150.0):
        for y0 in (260.0, 330.0, 400.0):
            for vx in np.linspace(-320, 320, 161):
                sim = DoublesSim.__new__(DoublesSim); sim.rng = None; sim.t = 0.0; sim._ev = []; sim.X0, sim.Y0 = x0, y0; sim.setup(vx)
                while sim.fell is None and sim.t < tmax + 1: sim.step(1 / 180)
                if sim.fell is not None and lo <= sim.bounces <= hi and 17 < sim.fell <= tmax:
                    tl = [e[0] for e in sim._ev]; burst = sum(1 for x in tl if x > sim.fell - 1.0)    # дребезг в последнюю секунду
                    sc = abs(sim.fell - 22) - 0.6 * burst
                    if best is None or sc < best[0]: best = (sc, x0, y0, float(vx), sim.bounces, sim.fell, burst)
    return best


# =============== «Every gate MULTIPLIES the balls / Can ONE ball make 40,000?» — пирамида ×2…×8 с наездом камеры (C115–C128) ===============
class GatesSim(PBase):
    q = [["Every gate ", ("MULTIPLIES", "c"), " the balls"], ["Can ONE ball make ", ("40,000", "y"), "?"]]
    tune = "prelude"; note_gap = 0.062; apex, base, hb = 64.0, 1016.0, 470.0; GF = [0.07, 0.12, 0.18, 0.25, 0.34, 0.46, 0.62]; M = 40320
    def setup(self):
        Hh = self.base - self.apex; self.gy = [self.apex + f * Hh for f in self.GF]
        self.p = np.array([[CX + 4.0, self.apex + 0.028 * Hh]]); self.v = np.array([[35.0, 0.0]]); self.st = np.zeros(1, int); self.ci = np.array([5])
        self.n_set = 0; self.z = 8.5; self.done_t = None; self.cam = np.array([CX, 0.0]); self.update_cam(); self.gfl = [-9.0] * 7
        rng = np.random.default_rng(11); ytop = self.gy[6] + 14; n = self.M      # «песок» внизу: точки заполняются снизу вверх
        y = rng.uniform(ytop, self.base - 2, n * 2); x = CX + rng.uniform(-1, 1, n * 2) * self.half(y)
        keep = np.abs(x - CX) < self.half(y) - 3; x, y = x[keep][:n], y[keep][:n]
        order = np.argsort(-(y + rng.normal(0, 18, len(y)))); self.pile = np.c_[x[order], y[order]]; self.pile_c = rng.integers(1, 12, len(order))
    def half(self, y): return (y - self.apex) / (self.base - self.apex) * self.hb
    def rad(self, st): return 6.0 * 0.7 ** np.asarray(st)
    def update_cam(self):
        a_s = 64 + 76 * min(1.0, (self.z - 1) / 3); self.cam = np.array([CX, self.apex + (540 - a_s) / self.z])
    def scr(self, q): return (np.asarray(q, float) - self.cam) * self.z + np.array([CX, CY])
    def sub(self, dt):
        yf = self.p[:, 1].max() if len(self.p) else self.base
        nxt = next((g for g in self.gy if g > yf + 2), self.base)
        zt = max(1.0, 1080 / min(1080.0, (nxt - self.apex) * 1.3 + 70))
        self.z = math.exp(math.log(self.z) + (math.log(zt) - math.log(self.z)) * min(1.0, dt * 2.2)); self.update_cam()
        if self.t < 0.8 or not len(self.p): return
        dts = dt / self.z; p, v = self.p, self.v                     # время мира идёт медленнее при наезде: на экране шары падают ровно
        v[:, 1] += (1500 - 1500 / 320 * v[:, 1]) * dts; p += v * dts
        hx = self.half(p[:, 1]); r = self.rad(self.st); m = np.abs(p[:, 0] - CX) > hx - r
        if m.any():
            sg = np.sign(p[m, 0] - CX); p[m, 0] = CX + sg * (hx[m] - r[m]); vm = v[m]; o = vm[:, 0] * sg > 0; vm[o, 0] *= -1; v[m] = vm
        for k in range(7):
            cr = np.where((self.st == k) & (p[:, 1] >= self.gy[k]))[0]
            if len(cr):
                mult = k + 2; new_p = np.repeat(p[cr], mult - 1, 0); new_v = np.repeat(v[cr], mult - 1, 0)
                new_v[:, 0] = self.rng.normal(0, 120 + 15 * k, len(new_v)); new_v[:, 1] *= self.rng.uniform(0.5, 1.0, len(new_v)); v[cr, 0] += self.rng.normal(0, 60, len(cr))
                self.st[cr] = k + 1; self.gfl[k] = self.t
                self.p = p = np.vstack([p, new_p]); self.v = v = np.vstack([v, new_v]); self.st = np.r_[self.st, np.full(len(new_p), k + 1)]
                self.ci = np.r_[self.ci, self.rng.integers(1, 12, len(new_p))]; self.ev("split", len(cr))
        ytop = self.pile[min(self.n_set, self.M - 1), 1] if self.n_set else self.base
        land = p[:, 1] >= min(ytop, self.base - 2)
        if land.any():
            self.n_set = min(self.M, self.n_set + int(land.sum())); keep = ~land
            self.p, self.v, self.st, self.ci = p[keep], v[keep], self.st[keep], self.ci[keep]
            self.ev("hit", 1)
        if not len(self.p) and self.done_t is None:
            self.n_set = self.M; self.done_t = self.t; self.t_full = self.t; self.end = self.t + 2.2; self.ev("boom")
    def value(self): return int(len(self.p) + self.n_set)
    def draw(self, im, d, t, hist):
        z = self.z; a = np.asarray(im).copy()
        if self.n_set:
            q = self.scr(self.pile[: self.n_set]).astype(int); ok = (q[:, 0] > 2) & (q[:, 0] < W - 3) & (q[:, 1] > 2) & (q[:, 1] < H - 3)
            q = q[ok]; cols = np.array(PAL)[self.pile_c[: self.n_set][ok]]; s = max(1, int(round(1.1 * z)))
            for dx in range(-s, s):
                for dy in range(-s, s): a[q[:, 1] + dy, q[:, 0] + dx, :3] = cols
        sp = self.scr(self.p) if len(self.p) else np.zeros((0, 2)); sr = self.rad(self.st) * z; big = sr >= 3.0
        if (~big).any():
            q = sp[~big].astype(int); ok = (q[:, 0] > 1) & (q[:, 0] < W - 2) & (q[:, 1] > 1) & (q[:, 1] < H - 2); q = q[ok]
            cols = np.array(PAL)[self.ci[~big][ok] % 13]
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1): a[q[:, 1] + dy, q[:, 0] + dx, :3] = cols
        im.paste(Image.fromarray(a))
        if big.any(): S.draw_balls(im, sp[big], sr[big], self.ci[big])
        d = ImageDraw.Draw(im, "RGBA"); lw = int(np.clip(3 * z ** 0.5, 3, 9))
        A = self.scr([CX, self.apex]); BLc = self.scr([CX - self.hb, self.base]); BRc = self.scr([CX + self.hb, self.base])
        d.line([tuple(BLc), tuple(A), tuple(BRc), tuple(BLc)], fill=(215, 215, 225, 255), width=lw, joint="curve")
        fs = int(np.clip(24 * z ** 0.5, 24, 64)); f = ImageFont.truetype(F_BOLD, fs)
        for k, gy in enumerate(self.gy):
            y = self.scr([CX, gy])[1]
            if not -80 < y < H + 80: continue
            fl = max(0.0, 1 - (t - self.gfl[k]) / 0.3); col = tuple(int(c + (255 - c) * fl) for c in (255, 204, 0))
            hx = self.half(gy) * z; d.line((CX - hx + lw, y, CX + hx - lw, y), fill=col + (255,), width=max(3, lw - 1))
            s = f"×{k + 2}"; tw = d.textlength(s, font=f); pad = fs * 0.45
            d.rounded_rectangle((CX - tw / 2 - pad, y - fs * 0.72, CX + tw / 2 + pad, y + fs * 0.72), int(fs * 0.4), fill=(0, 0, 0, 255), outline=col + (255,), width=max(3, lw - 1))
            d.text((CX - tw / 2, y - fs * 0.62), s, font=f, fill=col)


# =============== «Every ball CRUSHED splits into 3 / Can they BREAK the waffle iron?» — кастрюля и вафельница на пружине (C75–C95) ===============
class WaffleSim(GBase):
    q = [["Every ball ", ("CRUSHED", "c"), " splits into 3"], ["Can they ", ("BREAK", "r"), " the waffle iron?"]]
    tune = "entertainer"; R = 13.0; x0, x1, ytop, yb, rc = 510, 1410, 132, 990, 110
    PW, PH, YHI, YLO = 300, 70, 172.0, 900.0; zoom_burst = True; riser = True
    def make(self):
        self.w = HookWorld(self.rng, self, v0=0, normalize=False, gravity=lambda t: (0, 1000), e_ball=0.5, e_wall=0.9, container="rect", rect=(self.x0, self.x1, self.yb))
        self.w.rect_top = -1e9
    def setup(self):
        self.add([700.0, 760.0], [240.0, -420.0], self.R, 6, 0.0); self.y = self.YHI; self.vy = 0.0; self.P = np.zeros(1)
        self.pst, self.pt0, self.pcyc, self.ystart, self.blocked, self.depth = "top", 0.0, 0, self.YHI, False, 0.0
        self.broke = None; self.chips = []; self.recolor = []; self.squeeze = 0.0
    def walls(self, w):
        if self.t_burst is not None: return
        p, v, r = w.p, w.v, w.r; e = w.e_wall; hit = np.zeros(len(p), bool)
        for side, lim in ((-1, self.x0), (1, self.x1)):
            m = (p[:, 0] - lim) * side > -r
            if m.any():
                ii = np.where(m)[0]; p[ii, 0] = lim - side * r[ii]; o = v[ii, 0] * side > 0; hit[ii[o]] = np.abs(v[ii[o], 0]) > 130; v[ii[o], 0] *= -e
        m = p[:, 1] > self.yb - r
        if m.any():
            ii = np.where(m)[0]; p[ii, 1] = self.yb - r[ii]; o = v[ii, 1] > 0; hit[ii[o]] |= v[ii[o], 1] > 150; v[ii[o], 1] *= -e; v[ii, 0] *= 0.99
        for cx_ in (self.x0 + self.rc, self.x1 - self.rc):                  # скруглённые углы дна
            cy_ = self.yb - self.rc; dv = p - [cx_, cy_]; zone = ((p[:, 0] - cx_) * np.sign(cx_ - CX) > 0) & (p[:, 1] > cy_)
            dist = np.maximum(np.linalg.norm(dv, axis=1), 1e-6); m = zone & (dist > self.rc - r)
            if m.any():
                ii = np.where(m)[0]; n = dv[ii] / dist[ii][:, None]; p[ii] = np.array([cx_, cy_]) + n * (self.rc - r[ii])[:, None]
                vn = np.einsum("ij,ij->i", v[ii], n); o = vn > 0; v[ii[o]] -= ((1 + e) * vn[o])[:, None] * n[o]
        if hit.any(): w.ev("hit", int(hit.sum()))
    def pile_top(self, w):
        m = (np.abs(w.p[:, 0] - CX) < self.PW + 60) & (np.linalg.norm(w.v, axis=1) < 350)
        h = float((np.pi * w.r[m] ** 2).sum()) / (2 * (self.PW + 60) * 0.78); return self.yb - h
    def ytarget(self, t):
        """Пресс как у образца (C74–C92): вверху 0.1 с → вниз ~810 px/с 1.05 с → стоит внизу 0.2 с → вверх ~1150 px/с 0.65 с; цикл 2 с."""
        tc = (t - 0.5) % 2.0
        if t < 0.5 or tc < 0.1: return self.YHI, 0.0
        if tc < 1.15: u = (tc - 0.1) / 1.05; e = u * u * (3 - 2 * u) * 0.35 + u * 0.65; de = (6 * u * (1 - u) * 0.35 + 0.65) / 1.05; return self.YHI + (self.YLO - self.YHI) * e, (self.YLO - self.YHI) * de
        if tc < 1.35: return self.YLO, 0.0
        u = (tc - 1.35) / 0.65; e = u * u * (3 - 2 * u); return self.YLO + (self.YHI - self.YLO) * e, (self.YHI - self.YLO) * 6 * u * (1 - u) / 0.65
    def mech(self, w, dt):
        n = len(w.p)
        if len(self.P) < n: self.P = np.r_[self.P, np.zeros(n - len(self.P))]
        self.P = self.P[:n]; do_recolor(self, w)
        if self.t_burst is not None: return
        t = w.t
        foot = (np.abs(w.p[:, 0] - CX) < self.PW - 4) & (np.linalg.norm(w.v, axis=1) < 300) & (w.p[:, 1] > self.y + self.PH * 0.5)
        top = float((w.p[foot, 1] - w.r[foot]).min()) if foot.any() else float(self.yb)
        lim = top - self.PH + 8                                               # куча под плитой: дальше только ползком, давя верхний слой
        ny = self.y; self.blocked = False
        if self.broke is None:                                                # пресс-автомат как у образца (C74–C92)
            st, el = self.pst, t - self.pt0
            if st == "top" and el > (0.5 if self.pcyc == 0 else 0.1): self.pst, self.pt0 = "down", t
            elif st == "down":
                vf = min(810.0, 250.0 + el * 2600.0, max(90.0, (self.YLO - self.y) * 7.0))
                self.depth = depth = self.yb - top                               # толщина кучи под плитой: тонкую продавливает, в толстой вязнет
                crawl = 160.0 * max(0.14, 1 - depth / 140.0)
                ny = self.y + vf * dt
                if ny > lim: ny = max(lim, self.y + crawl * dt) if self.y + crawl * dt > lim else max(lim, self.y); self.blocked = True
                ny = min(ny, self.YLO)
                if ny >= self.YLO - 0.5: self.pst, self.pt0 = "bottom", t; w.ev("hit", 1)        # удар плиты о дно — тоже нота
            elif st == "bottom" and el > 0.2: self.pst, self.pt0, self.ystart = "up", t, self.y
            elif st == "up":
                u = min(1.0, el / 0.65); ny = self.ystart + (self.YHI - self.ystart) * u * u * (3 - 2 * u)
                if u >= 1.0: self.pst, self.pt0 = "top", t; self.pcyc += 1
        self.squeeze = 10.0 if self.blocked else 0.0
        self.vy = (ny - self.y) / dt; self.y = ny; y0, y1 = self.y, self.y + self.PH
        under = (np.abs(w.p[:, 0] - CX) < self.PW + w.r) & (w.p[:, 1] + w.r > y0) & (w.p[:, 1] - w.r < y1)
        crush = []
        if under.any():
            idx = np.where(under)[0]; below = w.p[idx, 1] > y0 + 4                # пресс не «проходит сквозь» кучу: всё, что под верхней кромкой, давится вниз
            dn = idx[below]; w.p[dn, 1] = y1 + w.r[dn]; w.v[dn, 1] = np.maximum(w.v[dn, 1], max(0.0, self.vy) + 60)
            edge = np.abs(w.p[dn, 0] - CX) > self.PW - 18                          # краем плиты шары отбрасывает к стенкам
            w.v[dn[edge], 0] += np.sign(w.p[dn[edge], 0] - CX) * 140
            if len(dn):                                                           # зажат между плитой и дном/кучей — раздавлен
                ok = w.p[dn, 1] + w.r[dn] > self.yb - 3
                if not (self.vy > 30 or self.squeeze > 4): ok[:] = ok; dn_pile = False
                else: dn_pile = True
                tree = cKDTree(w.p); nb = tree.query_ball_point(w.p[dn], 2 * float(w.r.max()) + 2)
                for k, (i, js) in enumerate(zip(dn, nb)):
                    if ok[k] or not dn_pile: continue
                    for j in js:
                        if j != i and w.p[j, 1] > w.p[i, 1] + 0.3 * (w.r[i] + w.r[j]) and np.hypot(*(w.p[j] - w.p[i])) < w.r[i] + w.r[j] + 2: ok[k] = True; break
                crush.append(dn[ok & (self.cd[dn] <= 0)])
            upi = idx[~below]; w.p[upi, 1] = y0 - w.r[upi]; w.v[upi, 1] = np.minimum(w.v[upi, 1], min(0.0, self.vy) * 0.55 - 60)
        if self.blocked:                                                      # увязла в куче: давление идёт по всему столбу — лавина, как у образца
            col_ = np.where((np.abs(w.p[:, 0] - CX) < self.PW) & (w.p[:, 1] > y1) & (self.cd[:n] <= 0))[0]
            pr = 2.0 * min(1.0, self.depth / 90.0) * dt; crush.append(col_[self.rng.random(len(col_)) < pr])
        cr = np.unique(np.concatenate(crush)) if crush else np.zeros(0, int)
        cr = cr[: max(0, (2900 - w.n) // 2)]
        if len(cr) and self.broke is None:
            self.cd[cr] = 0.5; crush3(self, w, cr, 430.0, r_new=(8.0, 0.92), side=True); self.P = np.r_[self.P, np.zeros(len(w.p) - len(self.P))]
        sp = np.linalg.norm(w.v, axis=1); f = sp > 1500
        if f.any(): w.v[f] *= (1500 / sp[f])[:, None]
        hi = w.p[:, 1] < 40 + w.r
        if hi.any(): w.p[hi, 1] = 40 + w.r[hi]; w.v[hi, 1] = np.abs(w.v[hi, 1]) * 0.5
        over = int(((w.p[:, 1] - w.r < self.ytop + 10) & (np.linalg.norm(w.v, axis=1) < 300)).sum())   # лежат выше края — перелилось
        fill = float((np.pi * w.r ** 2).sum()) / ((self.x1 - self.x0) * (self.yb - self.ytop))
        if self.broke is None and (fill > 0.68 or w.n >= 2800):
            self.broke = t; self.t_full = t; w.ev("chime")
        if self.broke is not None and self.t_burst is None and t > self.broke + 0.75:
            self.burst(t, (CX, (self.ytop + self.yb) / 2), (450, 1100))
            self.chips = [(self.rng.uniform(self.x0, self.x1), self.rng.uniform(150, 1000), self.rng.uniform(-900, 900), self.rng.uniform(-1100, 100), self.rng.uniform(-8, 8), self.rng.uniform(10, 26)) for _ in range(46)]
    def draw(self, im, d, t, hist):
        d = ImageDraw.Draw(im, "RGBA"); x0, x1, yb, yt = self.x0, self.x1, self.yb, self.ytop
        brk = 0.0 if self.broke is None else min(1.0, (t - self.broke) / 0.75)
        if self.t_burst is None:
            for gx in range(int(x0) + 40, int(x1), 40): d.line((gx, yt, gx, yb), fill=(78, 50, 24, 255), width=1)
            for gy in range(int(yt) + 40, int(yb), 40): d.line((x0, gy, x1, gy), fill=(78, 50, 24, 255), width=1)
            arcL = [(x0 + self.rc - (self.rc + 4) * math.cos(k * math.pi / 24), yb - self.rc + (self.rc + 4) * math.sin(k * math.pi / 24)) for k in range(13)]
            arcR = [(x1 - self.rc + (self.rc + 4) * math.cos((12 - k) * math.pi / 24), yb - self.rc + (self.rc + 4) * math.sin((12 - k) * math.pi / 24)) for k in range(13)]
            pc = tuple(int(c + (255 - c) * brk * (0.5 + 0.5 * math.sin(t * 40))) for c in (205, 140, 60))
            glow_line(im, [(x0 - 4, yt)] + arcL + arcR + [(x1 + 4, yt)], pc, 5, blur=6, alpha=90 + int(120 * brk))
            d = ImageDraw.Draw(im, "RGBA")
            for xx in (x0 - 4, x1 + 4): d.line((xx - 12, yt, xx + 12, yt), fill=pc + (255,), width=5)
        S.draw_balls(im, self.w.p, self.w.r, self.w.col, None, 0, self.w.v if self.t_burst is not None else None)
        S.sparks(ImageDraw.Draw(im, "RGBA"), self.spark, self.w.t); self.spark = [s for s in self.spark if self.w.t - s[2] < 0.3][-200:]
        d = ImageDraw.Draw(im, "RGBA")
        if self.t_burst is None:
            y0, y1 = self.y, self.y + self.PH; top = 70; PW = self.PW; sh = self.rng.uniform(-3, 3, 2) * brk
            d.rectangle((CX - 62, top - 14, CX + 62, top + 8), fill=(70, 72, 82, 255), outline=(160, 160, 170, 255), width=2)
            for bx in (CX - 44, CX + 44): d.ellipse((bx - 5, top - 8, bx + 5, top + 2), fill=(180, 180, 190, 255))
            nz = 28; L = y0 - 12 - (top + 8)
            for k in range(nz):                                               # пружина-катушка: передние витки светлее
                ya, yb_ = top + 8 + L * k / nz, top + 8 + L * (k + 1) / nz
                d.line((CX - 30, ya, CX + 30, (ya + yb_) / 2), fill=(240, 240, 245, 255), width=4); d.line((CX + 30, (ya + yb_) / 2, CX - 30, yb_), fill=(150, 150, 160, 255), width=3)
            d.rectangle((CX - PW + 30 + sh[0], y0 - 12, CX + PW - 30 + sh[0], y0 - 4), fill=(235, 235, 240, 255))
            d.rectangle((CX - PW + sh[0], y0 + sh[1], CX + PW + sh[0], y1 + sh[1]), fill=(104, 62, 30, 255), outline=(50, 28, 12, 255), width=3)
            for gx in range(int(CX - PW) + 10, int(CX + PW) - 10, 19):
                for gy in range(int(y0) + 9, int(y1) - 9, 15): d.rectangle((gx + sh[0], gy + sh[1], gx + 11 + sh[0], gy + 8 + sh[1]), fill=(74, 42, 18, 255))
            gy = (y0 + y1) / 2; d.ellipse((CX - 26, gy - 26, CX + 26, gy + 26), fill=(30, 30, 34, 255), outline=(230, 230, 235, 255), width=3)
            fr = min(1.0, len(self.w.p) / 2800 + brk); d.arc((CX - 20, gy - 20, CX + 20, gy + 20), 180, 360, fill=(255, 70, 50, 255), width=4)
            a = math.pi + fr * math.pi; d.line((CX, gy, CX + 17 * math.cos(a), gy + 17 * math.sin(a)), fill=(255, 255, 255, 255), width=3)
        else:
            k = t - self.t_burst
            for (cx_, cy_, vx, vy, om, s) in self.chips:
                x = cx_ + vx * k; y = cy_ + vy * k + 700 * k * k; a = om * k
                pts = [(x + s * math.cos(a + q), y + s * 0.6 * math.sin(a + q)) for q in (0.5, 2.6, 3.6, 5.7)]
                d.polygon(pts, fill=(122, 74, 34, 255), outline=(60, 35, 15, 255))
        bx = 1662; fr = min(1.0, self.value() / 2800)
        d.rectangle((bx - 80, 640, bx + 80, 644), fill=(70, 70, 76, 255)); d.rectangle((bx - 80, 640, bx - 80 + 160 * fr, 644), fill=(255, 59, 48, 255))


# =============== «Every drop makes the sponge BIGGER / Can it fill the whole JAR?» (A12–A31) ===============
class SpongeSim(PBase):
    q = [["Every drop makes the sponge ", ("BIGGER", "y")], ["Can it fill the whole ", ("JAR", "c"), "?"]]
    tune = "lamb"; label = "SOAKED"; target = 1836; RJ = R0
    SCALE = [72, 74, 76, 79, 81, 84, 86, 88, 91, 93]                         # капли звенят выше по мере намокания (как наполняется бутылка)
    def setup(self):
        self.p = np.zeros((0, 2)); self.v = np.zeros((0, 2)); self.soaked = 0; self.acc = 0.0; self.done_t = None
        hr = np.random.default_rng(3); self.holes = [(hr.uniform(-0.88, 0.88), hr.uniform(-0.85, 0.85), hr.uniform(0.035, 0.085), hr.uniform(0.7, 1.4)) for _ in range(80)]
        self.noz = [(-142, 1), (-38, -1)]
    def s(self): return min(1.0, self.soaked / self.target) ** 0.75
    def rect(self):
        s = self.s(); w = 240 + (2 * self.RJ - 240) * s; h = 185 + (2 * self.RJ - 185) * s; rc = 26 + (self.RJ - 26) * s ** 2.4
        cy = CY + self.RJ - h / 2 - 6 * (1 - s); return CX - w / 2, cy - h / 2, CX + w / 2, cy + h / 2, rc
    def sub(self, dt):
        if self.done_t is None and self.t > 0.5:
            rate = 7 + 240 * min(1, (self.t - 0.5) / 19) ** 1.7; self.acc += rate * dt; k = int(self.acc); self.acc -= k
            for _ in range(k):
                a_deg, sg = self.noz[self.rng.integers(0, 2)]; a = math.radians(a_deg); pos = C + (self.RJ - 30) * np.array([math.cos(a), math.sin(a)])
                dirv = (C - pos) / np.linalg.norm(C - pos); ang = self.rng.normal(0, 0.2) + sg * 0.3
                vv = np.array([dirv[0] * math.cos(ang) - dirv[1] * math.sin(ang), dirv[0] * math.sin(ang) + dirv[1] * math.cos(ang)]) * self.rng.uniform(300, 520)
                self.p = np.vstack([self.p, pos]); self.v = np.vstack([self.v, vv])
        if not len(self.p): return
        self.v[:, 1] += 900 * dt; self.p += self.v * dt
        d = self.p - C; dist = np.maximum(np.linalg.norm(d, axis=1), 1e-6); ang = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
        wall = (dist > self.RJ - 6) & ~((ang > -112) & (ang < -68))
        if wall.any():
            n = d[wall] / dist[wall][:, None]; self.p[wall] = C + n * (self.RJ - 6); vn = np.einsum("ij,ij->i", self.v[wall], n)
            vw = self.v[wall]; vw -= (1.4 * np.maximum(vn, 0))[:, None] * n; self.v[wall] = vw * 0.9
        x0, y0, x1, y1, rc = self.rect(); inside = (self.p[:, 0] > x0) & (self.p[:, 0] < x1) & (self.p[:, 1] > y0) & (self.p[:, 1] < y1)
        gone = inside | (self.p[:, 1] > H + 50) | (dist > self.RJ + 60)
        if inside.any():
            self.soaked += int(inside.sum()); i = min(9, int(self.s() * 9.99)); i = int(np.clip(i + self.rng.integers(-1, 2), 0, 9)); self.ev("drop", self.SCALE[i])
        self.p, self.v = self.p[~gone], self.v[~gone]
        if self.done_t is None and self.soaked >= self.target:
            self.soaked = self.target; self.done_t = self.t; self.t_full = self.t; self.end = self.t + 2.0; self.ev("boom")
    def value(self): return int(self.soaked)
    def draw(self, im, d, t, hist):
        s = self.s(); x0, y0, x1, y1, rc = self.rect()
        yel, blu = np.array((236, 200, 76), float), np.array((146, 206, 180), float); hy, hb = np.array((120, 92, 30), float), np.array((40, 80, 64), float)
        wl = y1 - (y1 - y0) * min(1.15, s * 1.35 + 0.05)                # линия намокания поднимается снизу
        ys = np.arange(H, dtype=float)[:, None]; k = np.clip((ys - wl) / 90 + 0.5, 0, 1)
        col = (yel * (1 - k) + blu * k); hol = (hy * (1 - k) + hb * k)
        body = Image.fromarray(np.ascontiguousarray(np.broadcast_to(col[:, None, :], (H, W, 3))).astype(np.uint8))
        holes = Image.fromarray(np.ascontiguousarray(np.broadcast_to(hol[:, None, :], (H, W, 3))).astype(np.uint8))
        hm = Image.new("L", im.size, 0); g = ImageDraw.Draw(hm)
        for hx, hy_, hr, asp in self.holes:
            cx_, cy_ = (x0 + x1) / 2 + hx * (x1 - x0) / 2, (y0 + y1) / 2 + hy_ * (y1 - y0) / 2; rr = hr * min(x1 - x0, y1 - y0) * 0.5
            g.ellipse((cx_ - rr * asp, cy_ - rr, cx_ + rr * asp, cy_ + rr), fill=255)
        body.paste(holes, (0, 0), hm)
        msk = Image.new("L", im.size, 0); ImageDraw.Draw(msk).rounded_rectangle((x0, y0, x1, y1), rc, fill=255)
        cm = Image.new("L", im.size, 0); ImageDraw.Draw(cm).ellipse((CX - self.RJ + 4, CY - self.RJ + 4, CX + self.RJ - 4, CY + self.RJ - 4), fill=255)
        mm = ImageChops.multiply(msk, cm); im.paste(body.convert("RGBA"), (0, 0), mm)
        edge = ImageChops.subtract(mm.filter(ImageFilter.MaxFilter(5)), mm)
        im.paste(Image.new("RGBA", im.size, (240, 240, 220, 255)), (0, 0), edge.point(lambda v: int(v * 0.5)))
        if self.done_t is not None:                                           # банка заполнена — мягкое сияние
            k2 = max(0.0, 1 - (t - self.done_t) / 1.2); lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).ellipse((CX - self.RJ, CY - self.RJ, CX + self.RJ, CY + self.RJ), outline=(190, 235, 255, int(200 * k2)), width=18)
            im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(im, "RGBA")
        for (x, y), (vx, vy) in zip(self.p, self.v):
            sp = math.hypot(vx, vy) + 1e-6; ux, uy = vx / sp, vy / sp
            d.polygon([(x - uy * 4, y + ux * 4), (x + uy * 4, y - ux * 4), (x - ux * 11, y - uy * 11)], fill=(110, 205, 255, 255)); d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(110, 205, 255, 255))
        RJ = self.RJ; d.arc((CX - RJ, CY - RJ, CX + RJ, CY + RJ), -68, 248, fill=(165, 185, 205, 255), width=5)
        d.arc((CX - RJ + 10, CY - RJ + 10, CX + RJ - 10, CY + RJ - 10), -66, 246, fill=(165, 185, 205, 90), width=2)   # стекло: второй, бледный контур
        for a in (-68, -112):
            q = C + RJ * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); d.line((q[0], q[1], q[0], q[1] - 22), fill=(160, 180, 200, 255), width=4)
        for a_deg, _ in self.noz:
            a = math.radians(a_deg); q = C + (RJ + 8) * np.array([math.cos(a), math.sin(a)]); u = (C - q) / np.linalg.norm(C - q); n = np.array([-u[1], u[0]])
            body_ = [q + n * 13 - u * 14, q - n * 13 - u * 14, q - n * 13 + u * 14, q + n * 13 + u * 14]
            d.polygon([tuple(p) for p in body_], fill=(150, 175, 200, 255), outline=(90, 210, 255, 255))
            noz = [q + n * 6 + u * 14, q - n * 6 + u * 14, q - n * 3 + u * 34, q + n * 3 + u * 34]
            d.polygon([tuple(p) for p in noz], fill=(120, 150, 180, 255), outline=(90, 210, 255, 255))
            e = q + u * 36; d.ellipse((e[0] - 5, e[1] - 5, e[0] + 5, e[1] + 5), fill=(90, 215, 255, 255))


# =============== «Every bounce TIGHTENS the string / Can the balls SNAP all 10?» (A54–A72) ===============
class StringsSim(GBase):
    q = [["Every bounce ", ("TIGHTENS", "o"), " the string"], ["Can the balls ", ("SNAP", "r"), " all 10?"]]
    tune = "canon"; x0, x1, ytop, yb = CX - 462, CX + 462, 32, 1006; BV = 520.0
    SCALE = [69, 71, 72, 74, 76, 77, 79, 81, 83, 84, 86, 88]                 # натяжение растёт — нота выше (как у образца)
    def make(self):
        self.w = HookWorld(self.rng, self, v0=0, normalize=False, gravity=lambda t: (0, 1300), e_ball=0.4, e_wall=0.8, container="rect", rect=(self.x0, self.x1, self.yb))
        self.w.rect_top = -1e9
    def setup(self):
        self.sy = [243 + k * 79 for k in range(10)]; self.k = 0; self.hits = 0; self.need = 5; self.snaps = []; self.r = 24.0
        self.add([CX + 40, 70], [60, 0], self.r, 12, 0.0); self.done_t = None; self.hcd = np.zeros(1)
    def mech(self, w, dt):
        if len(self.hcd) < len(w.p): self.hcd = np.r_[self.hcd, np.zeros(len(w.p) - len(self.hcd))]
        self.hcd -= dt
        if self.k >= 10:
            if self.done_t is None: self.done_t = w.t; self.t_full = w.t; self.end = w.t + 2.4; w.ev("boom")
            if w.t > self.done_t + 0.35: w.rect = (self.x0, self.x1, 3000.0)          # золотое дно открылось — шары уходят вниз
            return
        y = self.sy[self.k]; m = (w.p[:, 1] + w.r > y) & (w.p[:, 1] < y + 6) & (w.v[:, 1] > 0)
        if m.any():
            idx = np.where(m)[0]; w.p[idx, 1] = y - w.r[idx]; w.v[idx, 1] = -self.BV * self.rng.uniform(0.85, 1.1, len(idx))
            w.v[idx, 0] += self.rng.normal(0, 45, len(idx)); cnt = idx[self.hcd[idx] <= 0]; self.hcd[cnt] = 0.12
            if len(cnt):
                self.hits += len(cnt); f = min(1.0, self.hits / max(1, self.need)); w.ev("tone", self.SCALE[min(11, int(f * 11.99))])
            if self.hits >= self.need:                                           # струна лопнула: шаров вдвое больше, все падают ниже
                self.snaps.append((self.k, w.t)); w.ev("snap"); self.k += 1; self.hits = 0
                self.r = max(6.0, self.r * 0.92); n0 = len(w.p); w.r[:] = self.r
                self.add(w.p + np.c_[self.rng.uniform(-1, 1, n0) * self.r * 2.2, -self.r * 0.5 * np.ones(n0)], w.v * np.c_[-np.ones(n0), np.ones(n0)] + [0, 80], self.r, 12, 0.0)
                self.hcd = np.r_[self.hcd[:n0], np.zeros(n0)]; self.need = int(3 + 2 * len(w.p))
    def draw(self, im, d, t, hist):
        d = ImageDraw.Draw(im, "RGBA"); x0, x1 = self.x0, self.x1
        for xx in (x0 - 12, x1 + 2):
            d.rectangle((xx, self.ytop, xx + 10, self.yb + 4), fill=(26, 26, 44, 255), outline=(80, 80, 130, 255), width=2)
        for y in range(self.ytop + 8, self.yb - 10, 26):
            d.polygon([(x1 + 3, y), (x1 + 11, y - 8), (x1 + 11, y + 4), (x1 + 3, y + 12)], fill=(255, 204, 0, 255))
        gold = self.k >= 10
        d.rounded_rectangle((x0 - 12, self.yb + 2, x1 + 12, self.yb + 24), 4, fill=(232, 192, 96, 255) if gold else (32, 32, 50, 255), outline=(255, 230, 150, 255) if gold else (80, 80, 130, 255), width=2)
        for k, y in enumerate(self.sy):
            d.ellipse((x0 - 11, y - 6, x0 - 1, y + 4), outline=(190, 190, 205, 255), width=2)
            if k < self.k:
                st = [s for s in self.snaps if s[0] == k][0][1]; a = (t - st) * 5
                if a < 1.5:
                    for sg, xa in ((1, x0), (-1, x1)):
                        L = (x1 - x0) / 2; d.line((xa, y, xa + sg * L * math.cos(a), y + L * math.sin(a)), fill=(255, 70, 70, int(255 * (1 - a / 1.5))), width=4)
                continue
            if k == self.k:
                f = min(1.0, self.hits / max(1, self.need)); stops = [(0, (52, 199, 89)), (0.35, (180, 220, 40)), (0.6, (255, 204, 0)), (0.8, (255, 149, 0)), (1.0, (255, 59, 48))]
                col = stops[-1][1]
                for (fa, ca), (fb, cb) in zip(stops, stops[1:]):
                    if fa <= f <= fb: u = (f - fa) / (fb - fa); col = tuple(int(a_ + (b_ - a_) * u) for a_, b_ in zip(ca, cb)); break
                xs = np.linspace(x0, x1, 80); ys = np.full(80, float(y)); near = np.abs(self.w.p[:, 1] + self.w.r - y) < 10
                for px in self.w.p[near][:80, 0]: ys += 9 * (1 - 0.6 * f) * np.exp(-((xs - px) / 34) ** 2)
                ys = np.minimum(ys, y + 26); glow_line(im, list(zip(xs, ys)), col, 4, blur=4, alpha=90); d = ImageDraw.Draw(im, "RGBA")
            else: d.line((x0, y, x1, y), fill=(50, 105, 255, 255), width=3)
        S.draw_balls(im, self.w.p, self.w.r, self.w.col)


# =============== «It drops LOWER every swing / Can it reach the FLOOR?» — секира-веер в секторе (B1–B25) ===============
class PendulumSim(GBase):
    q = [["It drops ", ("LOWER", "y"), " every swing"], ["Can it reach the ", ("FLOOR", "r"), "?"]]
    tune = "turca"; label = "Pieces"; P = np.array([CX, 89.0]); RS = 880.0; HA = math.atan2(480, 729); RB = 64.0
    def make(self):
        self.w = HookWorld(self.rng, self, v0=0, normalize=False, gravity=lambda t: (0, 1300), e_ball=0.25, e_wall=0.3, R=self.RS)
        self.w.c = self.P.copy()
    def setup(self):
        rng = self.rng; self.shape = np.zeros(0, int); self.ang = np.zeros(0)
        pts = []
        for _ in range(4000):                                                   # как у образца: ~46 крупных шаров разного размера, куча ~430 px
            if len(pts) >= 46: break
            r = rng.uniform(30, 46); y = rng.uniform(330, 960 - r); hx = (y - self.P[1]) * math.tan(self.HA) - r - 6; x = CX + rng.uniform(-1, 1) * max(0.0, hx)
            if np.hypot(x - self.P[0], y - self.P[1]) > self.RS - r - 4 or hx <= 0: continue
            if all(np.hypot(x - a, y - b) > r + rb + 3 for a, b, rb in pts): pts.append((x, y, r))
        for x, y, r in pts: self.add([x, y], [0, 0], r, self.colors(1)[0], 0.0)
        self.L = 0.5 * self.RS; self.Amp = 0.47; self.Tp = 2.3; self.th = 0.0; self.omg = 0.0; self.last_sw = 0; self.reached = None
        self.settle = True
        for _ in range(1400): self.w.step(self, 1 / 240)                    # куча улеглась до старта (секира пока не работает)
        self.settle = False
        self.w.t = 0.0; self.w.events = []; self.cd[:] = 0
    def add(self, p, v, r, col, cd=0.4, shape=0, ang=None):
        k = len(np.atleast_2d(p)); super().add(p, v, r, col, cd)
        self.shape = np.r_[self.shape, np.broadcast_to(shape, k)].astype(int)
        self.ang = np.r_[self.ang, np.broadcast_to(0.0 if ang is None else ang, k)]
    def walls(self, w):
        p, v, r = w.p, w.v, w.r; d = p - self.P; dist = np.maximum(np.linalg.norm(d, axis=1), 1e-6); e = w.e_wall
        m = dist > self.RS - r
        if m.any():
            ii = np.where(m)[0]; n = d[ii] / dist[ii][:, None]; p[ii] = self.P + n * (self.RS - r[ii])[:, None]; vn = np.einsum("ij,ij->i", v[ii], n)
            o = vn > 0; v[ii[o]] -= ((1 + e) * vn[o])[:, None] * n[o]; v[ii[o]] *= 0.985
        c, s = math.cos(self.HA), math.sin(self.HA)
        for n in (np.array([-c, -s]), np.array([c, -s])):
            sd = (p - self.P) @ n + r; m = sd > 0
            if m.any():
                ii = np.where(m)[0]; p[ii] -= sd[ii][:, None] * n; vn = v[ii] @ n; o = vn > 0; v[ii[o]] -= ((1 + e) * vn[o])[:, None] * n
    def blade(self):
        u = np.array([math.sin(self.th), math.cos(self.th)]); n = np.array([math.cos(self.th), -math.sin(self.th)]); tip = self.P + u * self.L
        arc = [tip + self.RB * (math.cos(f) * n + math.sin(f) * u) for f in np.linspace(0, math.pi, 13)]
        return tip, u, n, arc
    def mech(self, w, dt):
        if len(self.ang) == len(w.p): self.ang += np.clip(w.v[:, 0] / np.maximum(w.r, 3), -30, 30) * dt * 0.6
        if w.t < 0.5 or getattr(self, "settle", False): return
        tt = w.t - 0.5; sw = int(tt / (self.Tp / 2))
        if sw > self.last_sw: self.last_sw = sw; self.L = min(self.L + 17.0, self.RS - self.RB - 16)
        self.th = self.Amp * math.sin(2 * math.pi * tt / self.Tp); self.omg = self.Amp * 2 * math.pi / self.Tp * math.cos(2 * math.pi * tt / self.Tp)
        tip, u, n, arc = self.blade()
        segs = [(arc[i], arc[i + 1]) for i in range(len(arc) - 1)] + [(arc[-1], arc[0]), (self.P, tip)]
        vel = lambda q: self.omg * np.c_[(q[:, 1] - self.P[1]), -(q[:, 0] - self.P[0])]
        hit = seg_collide(w, segs, vel, e=0.5, thick=5)
        idx = np.where(hit & (self.cd[: len(w.p)] <= 0) & (w.r > 5.2))[0][:150]
        if len(idx):                                                         # удар секиры режет кусок на два осколка
            self.cd[idx] = 0.3; r2 = np.maximum(5.0, w.r[idx] * 0.72); w.r[idx] = r2
            for i in idx[:6]: self.spark.append((float(w.p[i][0]), float(w.p[i][1]), w.t, 12, 0.0))
            sgn = 1.0 if self.omg >= 0 else -1.0; cut = math.atan2(n[1], n[0])
            self.shape[idx] = self.rng.integers(1, 4, len(idx)); self.ang[idx] = cut
            self.add(w.p[idx] + n * r2[:, None] * sgn, w.v[idx] + n * 260 * sgn, r2, self.colors(len(idx)), 0.3, self.rng.integers(1, 4, len(idx)), cut + math.pi)
            w.ev("split", len(idx))
        if self.reached is None and self.L + self.RB >= self.RS - 18:
            self.reached = w.t; self.t_full = w.t; w.ev("boom"); self.end = w.t + 2.4
    SH = {1: [(-90 + 15 * k) for k in range(13)], 2: [-70, 0, 70], 3: [-110, -30, 40, 120]}   # половинка, клин, неровный осколок
    def draw(self, im, d, t, hist):
        c, s = math.cos(self.HA), math.sin(self.HA); BLp = self.P + self.RS * np.array([-s, c]); BRp = self.P + self.RS * np.array([s, c])
        d = ImageDraw.Draw(im, "RGBA"); d.line([tuple(BLp), tuple(self.P), tuple(BRp)], fill=(200, 200, 212, 255), width=3)
        box = (self.P[0] - self.RS, self.P[1] - self.RS, self.P[0] + self.RS, self.P[1] + self.RS); a0 = 90 - math.degrees(self.HA); a1 = 90 + math.degrees(self.HA)
        gl = 0.0 if self.reached is None else max(0.0, 1 - (t - self.reached) / 1.5); fc = tuple(int(a + (b - a) * gl) for a, b in zip((255, 80, 50), (255, 225, 120)))
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).arc(box, a0, a1, fill=fc + (160,), width=20 + int(20 * gl)); im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(7 + 6 * gl)))
        ImageDraw.Draw(im, "RGBA").arc(box, a0, a1, fill=fc + (255,), width=6)
        w = self.w; circ = self.shape[: len(w.p)] == 0
        if circ.any(): S.draw_balls(im, w.p[circ], w.r[circ], w.col[circ])
        d = ImageDraw.Draw(im, "RGBA")
        for i in np.where(~circ)[0]:                                          # осколки — плоские многоугольники с тёмной кромкой, как у образца
            x, y = w.p[i]; r = w.r[i] * 1.15; a = self.ang[i]; col = PAL[int(w.col[i]) % len(PAL)]
            pts = [(x + r * math.cos(a + math.radians(q)), y + r * math.sin(a + math.radians(q))) for q in self.SH[int(self.shape[i])]]
            d.polygon(pts, fill=col + (255,), outline=tuple(int(cc * 0.55) for cc in col) + (255,))
        S.sparks(ImageDraw.Draw(im, "RGBA"), self.spark, self.w.t); self.spark = [x for x in self.spark if self.w.t - x[2] < 0.3][-200:]
        d = ImageDraw.Draw(im, "RGBA"); tip, u, n, arc = self.blade()
        d.line((self.P[0], self.P[1], tip[0], tip[1]), fill=(150, 152, 165, 255), width=10)
        poly = [tuple(q) for q in arc]; d.polygon(poly, fill=(160, 166, 182, 255), outline=(90, 94, 108, 255))
        for q in arc[1:-1:2]: d.line((tip[0], tip[1], q[0], q[1]), fill=(120, 124, 140, 255), width=2)       # рёбра веера
        d.line(poly, fill=(240, 244, 252, 255), width=4, joint="curve"); d.line((arc[0][0], arc[0][1], arc[-1][0], arc[-1][1]), fill=(110, 114, 128, 255), width=5)
        d.ellipse((tip[0] - 7, tip[1] - 7, tip[0] + 7, tip[1] + 7), fill=(200, 202, 214, 255))
        g = [(self.P[0] + (24 if k % 2 else 16) * math.cos(k * math.pi / 10 + t * 2), self.P[1] + (24 if k % 2 else 16) * math.sin(k * math.pi / 10 + t * 2)) for k in range(20)]
        d.polygon(g, fill=(225, 225, 232, 255), outline=(120, 120, 130, 255)); d.ellipse((self.P[0] - 6, self.P[1] - 6, self.P[0] + 6, self.P[1] + 6), fill=(30, 30, 36, 255))


S.SIMS.update({"s2jaws": JawsSim, "s2star": StarSim, "s2doubles": DoublesSim, "s2gates": GatesSim, "s2waffle": WaffleSim,
               "s2sponge": SpongeSim, "s2strings": StringsSim, "s2pendulum": PendulumSim})
