"""Механики Satisfying 2D Sims, скопированные по покадровым замерам их ролика (шаг 0,1 с; см. S2DS_NOTES.md),
с нашими добавками: моти-мордочки на шарах, свои мелодии (общественное достояние), подпись Mochiverse Sims."""
import math, colorsys
from functools import lru_cache
import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage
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
            d.rectangle((x0 - 30, 60, x0 + 86, 76), fill=(0, 0, 0, 255)); d.rectangle((x0 - 30, 94, x0 + 86, 110), fill=(0, 0, 0, 255))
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
        hx, hy = getattr(self, "hud_xy", (255, 640)); hy += 8       # табло слева под вопросом
        tw = d.textlength(s, font=fb); xc = hx; yt = hy - size * 0.62; bw = tw / 2 + 26
        k = 0.0 if self.fell is None else (t - self.fell)
        if k < 0.45:
            d.rounded_rectangle((xc - bw, hy - 38, xc + bw, hy + 38), 10, fill=(24, 30, 48, 220)); d.line((xc - bw + 6, hy + 38, xc + bw - 6, hy + 38), fill=col + (255,), width=3)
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
        bx, by = getattr(self, "hud_xy", (255, 640)); by += 40; fr = min(1.0, self.value() / 2800)
        d.rectangle((bx - 110, by, bx + 110, by + 6), fill=(70, 70, 76, 255)); d.rectangle((bx - 110, by, bx - 110 + 220 * fr, by + 6), fill=(255, 59, 48, 255))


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


# =============== «Every bounce adds a SIDE / Can it fit through the GAP?» — многоугольник в V-щели, сверху желе-кубик (C55–C73) ===============
PNAMES = {3: "TRIANGLE", 4: "SQUARE", 5: "PENTAGON", 6: "HEXAGON", 7: "HEPTAGON", 8: "OCTAGON", 9: "NONAGON", 10: "DECAGON", 11: "HENDECAGON",
          12: "DODECAGON", 13: "TRIDECAGON", 14: "TETRADECAGON", 15: "PENTADECAGON", 16: "HEXADECAGON", 17: "HEPTADECAGON", 18: "OCTADECAGON",
          19: "ENNEADECAGON", 20: "ICOSAGON", 21: "ICOSIHENAGON", 22: "ICOSIDIGON", 23: "ICOSITRIGON", 24: "ICOSITETRAGON", 25: "ICOSIPENTAGON",
          26: "ICOSIHEXAGON", 27: "ICOSIHEPTAGON", 28: "ICOSIOCTAGON", 29: "ICOSIENNEAGON", 30: "TRIACONTAGON", 31: "TRIACONTAHENAGON", 32: "TRIACONTADIGON"}


class SidesSim(PBase):
    """Копия S2DS C55–C73: V под 45° со щелью 90 px; желе-кубик прыгает на многоугольнике — каждый удар +1 сторона,
    фигура круглеет и худеет («Too wide by N px»), на 32 сторонах пролезает в щель; за ней протискивается кубик."""
    q = [["Every bounce adds a ", ("SIDE", "p"), ""], ["Can it fit through the ", ("GAP", "y"), "?"]]
    tune = "morning"; hud = False; wm_xy = (960, 990); g = 900.0; RC = 70.0; GAP = 90.0
    L0, L1, R0_, R1 = np.array([525.0, 420.0]), np.array([915.0, 816.0]), np.array([1395.0, 420.0]), np.array([1005.0, 816.0])
    EXC = [(4, 150.0), (5, 128.0), (9, 87.0), (14, 60.0), (20, 35.0), (29, 7.0), (32, -2.0)]       # «Too wide by» по замерам образца
    def setup(self):
        self.n = 4; self.R = self.rad(4); self.yp = self.rest(); self.vp = 0.0; self.th = math.pi / 4; self.om = 0.0
        self.c = np.array([CX - 6.0, self.yp - self.R - self.RC - 170]); self.vc = np.array([0.0, 0.0]); self.hit_t = -9.0; self.fit_t = None; self.done = None
        self.n_t = -9.0
    def exc(self, n):
        xs, ys = zip(*self.EXC); return float(np.interp(n, xs, ys))
    def rad(self, n): return self.GAP / 2 + 0.31 * self.exc(n)                 # на экране как у образца: девятиугольник ~144 px при «87 px»
    def rest(self): return 861.0 - math.sqrt(2) * self.R                  # круг радиуса R упирается в обе стенки под 45°
    def sub(self, dt):
        if self.t < 0.4: return
        self.th += self.om * dt; self.om *= math.exp(-2.5 * dt)
        if self.fit_t is None:
            self.yp += (self.rest() - self.yp) * min(1.0, dt * 14)
        else:                                                                 # пролезла: падает в щель
            self.vp += self.g * dt; self.yp += self.vp * dt
        self.vc[1] += self.g * dt; self.c = self.c + self.vc * dt
        P = np.array([CX, self.yp]); d = self.c - P; dist = float(np.hypot(*d))
        if self.yp < 1200 and dist < self.R + self.RC and dist > 1e-6:
            nrm = d / dist; self.c = P + nrm * (self.R + self.RC); vn = float(self.vc @ nrm)
            if vn < self.vp * nrm[1]:
                self.vc = np.array([0.9 * (CX - self.c[0]) + self.rng.normal(0, 14), -235.0])   # кубик подпрыгивает прямо вверх, ровный ритм
                if self.fit_t is None and self.t - self.hit_t > 0.15:
                    self.hit_t = self.t; self.n += 1; self.n_t = self.t; self.R = self.rad(self.n); self.om += self.rng.uniform(-1.2, 1.2); self.ev("hit", 1)
                    if self.exc(self.n) <= 0: self.fit_t = self.t; self.ev("chime")
        for a, b in ((self.L0, self.L1), (self.R0_, self.R1)):               # стенки V держат кубик
            ab = b - a; s = min(1.0, max(0.0, float((self.c - a) @ ab / (ab @ ab)))); q = a + s * ab; dv = self.c - q; dd = float(np.hypot(*dv))
            lim = self.RC * (0.6 if self.fit_t is not None else 1.0)            # в щель протискивается, сминаясь
            if dd < lim and dd > 1e-6:
                nrm = dv / dd; self.c = q + nrm * lim; vn = float(self.vc @ nrm)
                if vn < 0: self.vc -= 1.6 * vn * nrm
        if self.done is None and self.c[1] > 1000:
            self.done = self.t; self.t_full = self.t; self.end = self.t + 0.7; self.ev("boom")
    def value(self): return int(self.n)
    def col(self):
        return hsv(0.92 + min(1.0, (self.n - 4) / 28) * 0.36, 0.78, 1.0)
    def draw(self, im, d, t, hist):
        col = self.col(); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
        for a, b in ((self.L0, self.L1), (self.R0_, self.R1)): g.line((a[0], a[1], b[0], b[1]), fill=(200, 170, 255, 255), width=7)
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im, "RGBA")
        for a, b in ((self.L0, self.L1), (self.R0_, self.R1)): d.line((a[0], a[1], b[0], b[1]), fill=(236, 226, 255, 255), width=4)
        # многоугольник: тёмная заливка + яркий контур со свечением
        if self.yp < 1300:
            pts = [(CX + self.R * math.cos(self.th + 2 * math.pi * k / self.n), self.yp + self.R * math.sin(self.th + 2 * math.pi * k / self.n)) for k in range(self.n)]
            fl = max(0.0, 1 - (t - self.n_t) / 0.25)
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay); g.polygon(pts, outline=col + (255,), width=9)
            im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(7 + 5 * fl))); d = ImageDraw.Draw(im, "RGBA")
            d.polygon(pts, fill=tuple(int(c * 0.32) for c in col) + (235,), outline=tuple(int(c + (255 - c) * fl) for c in col) + (255,), width=4)
        # желе-кубик с моти-мордочкой (у образца — точки, как на кубике)
        sq = max(0.0, 1 - (t - self.hit_t) / 0.16); sx, sy = 1 + 0.12 * sq, 1 - 0.16 * sq
        if self.fit_t is not None and abs(self.c[1] - 816) < 90: k_ = 1 - abs(self.c[1] - 816) / 90; sx, sy = 1 - 0.36 * k_, 1 + 0.3 * k_   # протискивается в щель
        x, y = self.c; hw, hh = self.RC * sx, self.RC * sy
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
        g.rounded_rectangle((x - hw, y - hh, x + hw, y + hh), 28, outline=(90, 220, 255, 255), width=10); im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(7)))
        d = ImageDraw.Draw(im, "RGBA"); d.rounded_rectangle((x - hw, y - hh, x + hw, y + hh), 28, fill=(40, 150, 200, 170), outline=(140, 235, 255, 255), width=4)
        d.rounded_rectangle((x - hw + 10, y - hh + 9, x + hw - 34, y - hh + 21), 6, fill=(220, 250, 255, 110))
        ink = (14, 52, 74, 255)
        for s_ in (-1, 1):
            d.ellipse((x + s_ * 22 * sx - 8, y - 6 * sy - 8, x + s_ * 22 * sx + 8, y - 6 * sy + 8), fill=ink)
            d.ellipse((x + s_ * 38 * sx - 10, y + 14 * sy - 5, x + s_ * 38 * sx + 10, y + 14 * sy + 5), fill=(255, 140, 170, 120))
        d.arc((x - 11, y + 2 * sy, x + 11, y + 20 * sy), 20, 160, fill=ink, width=4)
        # табло: название фигуры, число сторон, «Too wide by N px»
        nm = PNAMES.get(self.n, f"{self.n}-GON"); f1 = ImageFont.truetype(F_BOLD, 50); f2 = ImageFont.truetype(F_BOLD, 24); f3 = ImageFont.truetype(F_BOLD, 34)
        pop = 1.0 + 0.0 * max(0.0, 1 - (t - self.n_t) / 0.2)
        tw = d.textlength(nm, font=f1); d.text((1664 - tw / 2, 470), nm, font=f1, fill=col)
        s2 = f"{self.n} SIDES"; d.text((1664 - d.textlength(s2, font=f2) / 2, 532), s2, font=f2, fill=(150, 150, 160))
        e = self.exc(self.n)
        if e > 0:
            a_, b_, c_ = "Too wide by ", f"{int(round(e))}", " px"; tw = sum(d.textlength(z, font=f3) for z in (a_, b_, c_)); x0 = 1664 - tw / 2
            d.text((x0, 600), a_, font=f3, fill=(255, 255, 255)); x0 += d.textlength(a_, font=f3); d.text((x0, 600), b_, font=f3, fill=col); x0 += d.textlength(b_, font=f3); d.text((x0, 600), c_, font=f3, fill=(255, 255, 255))
        else:
            s3 = "It fits!"; d.text((1664 - d.textlength(s3, font=f3) / 2, 600), s3, font=f3, fill=(120, 255, 140))


S.SIMS["s2sides"] = SidesSim


# =============== «Every bounce CUTS OFF a corner / Can the pieces FILL the funnel?» (C96–C113) ===============
class FunnelSim(GBase):
    """Копия S2DS C96–C113 (замер по кадрам 0.1 с): V-воронка 45° (низ 960,928; верх y=478); многоугольник прыгает,
    каждый удар срезает угол (+1 сторона, новый цвет) — уголок-треугольничек летит в воронку; осколки при ударах тоже
    теряют уголки → лавина; слои радугой по времени (низ фиолетовый → красный → жёлтый → зелёный → голубой);
    1 → ~1 000 осколков за ~17.5 с; на 100% стенки распахиваются, всё высыпается."""
    q = [["Every bounce ", ("CUTS OFF", "o"), " a corner"], ["Can the pieces ", ("FILL", "c"), " the funnel?"]]
    tune = "london"; hud = False; zoom_burst = True; zoom_amt = 0.1; riser = True; note_gap = 0.2; wm_xy = (1664, 752)
    V0 = np.array([960.0, 928.0]); TOPY = 478.0; RS = 8.5
    EB, EW, THP, CDP, SIG, KV, KICK, DIV, THW = 0.3, 0.75, 110.0, 0.15, 130.0, 0.45, (120.0, 200.0), 0.76, 60.0
    SPR = 520.0
    TT = [0, 1.1, 2.25, 3.4, 4.5, 5.6, 6.75, 7.9, 9, 10.1, 11.25, 12.4, 13.5, 14.6, 15.75, 16.9, 17.6, 19, 22]
    NN = [1, 5, 25, 61, 78, 88, 113, 132, 151, 174, 227, 317, 411, 476, 557, 775, 1020, 1300, 1900]
    def make(self):
        self.w = HookWorld(self.rng, self, v0=0, normalize=False, gravity=lambda t: (0, 950), e_ball=self.EB, e_wall=self.EW, container="rect", rect=(0, W, 3000))
        self.w.rect_top = -1e9
    def setup(self):
        self.recolor = []; self.n = 3; self.fill_s = 0.0; self.whit = []; self.lastb = 0.0; self.sides = np.array([0]); self.ay0 = None; self.pall = np.zeros((0, 2)); self.sub_k = 0; self.pprev = np.array([975.0, 430.0]); self.th = -math.pi / 2; self.flash = -9.0; self.fill = 0.0; self.t_open = None
        self.add([975.0, 430.0], [-30.0, 0.0], self.rcol(3), 0, 0.0); self.vprev = np.zeros((1, 2)); self.born = [0.0]; self.rot = np.zeros(1)
        H = self.V0[1] - self.TOPY; self.area = H * H
    def R(self, n): return 88.0 + 52.0 * (3.0 / n) ** 1.5                     # треугольник 140 → «круг» 90
    def rcol(self, n): return self.R(n) * (1 + math.cos(math.pi / n)) / 2
    def walls(self, w):
        if self.t_burst is not None: return
        p, v, r = w.p, w.v, w.r
        for n in (np.array([1.0, -1.0]) / math.sqrt(2), np.array([-1.0, -1.0]) / math.sqrt(2)):
            sd = (p - self.V0) @ n; m = (p[:, 1] > self.TOPY - r * 0.7) & (sd < r)
            if m.any():
                ii = np.where(m)[0]; p[ii] += (r[ii] - sd[ii])[:, None] * n; vn = v[ii] @ n; o = vn < 0
                v[ii[o]] -= ((1 + w.e_wall) * vn[o])[:, None] * n; self.whit.extend(ii[o][-vn[o] > self.THW].tolist())
    def mech(self, w, dt):
        n_ = len(w.p)
        if len(self.vprev) < n_: self.vprev = np.r_[self.vprev, w.v[len(self.vprev):]]
        if self.t_burst is not None: self.vprev = w.v.copy(); return
        self.th += w.v[0, 0] / max(60.0, w.r[0]) * dt * 0.6
        dv = np.linalg.norm(w.v - self.vprev[:n_], axis=1); wh = np.zeros(n_, bool); wh[[i for i in self.whit if i < n_]] = True; self.whit = []
        bounced = ((dv > self.THP) | wh) & (self.cd[:n_] <= 0); rv = (w.p[0] - self.pprev) / dt; self.pprev = w.p[0].copy()                # настоящая скорость по смещению (контакт с кучей гасит её позиционно)
        p0 = w.p[0]; r0 = w.r[0]; under = np.any((np.abs(w.p[1:, 0] - p0[0]) < r0 * 0.8) & (w.p[1:, 1] > p0[1]) & (np.linalg.norm(w.p[1:] - p0, axis=1) < r0 + self.RS + 3))
        onwall = min((p0 - self.V0) @ (np.array([1.0, -1.0]) / math.sqrt(2)), (p0 - self.V0) @ (np.array([-1.0, -1.0]) / math.sqrt(2))) < r0 + 3
        land = (under or onwall) and ((w.t - self.lastb > 0.3 and np.linalg.norm(rv) < 70) or w.t - self.lastb > 0.75)   # лежит на куче/стенке → подпрыгивает
        bounced[0] = (dv[0] > 110 or land) and self.cd[0] <= 0 and w.t < 8.0
        if bounced[0] and w.t > 0.25:                                             # многоугольник: −уголок, +1 сторона, новый цвет; прыгает дальше
            self.n += 1; self.flash = w.t; self.cd[0] = 0.25; self.lastb = w.t; w.r[0] = self.rcol(self.n)
            w.v[0, 1] = min(w.v[0, 1], -self.rng.uniform(*self.KICK)); w.v[0, 0] += self.rng.normal(0, 70) - (w.p[0, 0] - CX) * 0.9
        if self.t_burst is None: w.v[0, 0] += (-(w.p[0, 0] - CX) * 8.0 - w.v[0, 0] * 2.5) * dt      # многоугольник держится по центру воронки, как в оригинале
        if self.t_burst is None and w.t > 8.0:                                    # с ~8 с круг лежит в куче и не прыгает — осколки засыпают его (как в оригинале)
            bounced[0] = False; w.e_wall = 0.5
            if self.sub_k % 2 == 0 and n_ > 40:                                   # куча не «кипит»: осколки внутри кучи гасят скорость
                cnt = np.array([len(x) for x in cKDTree(w.p[1:]).query_ball_point(w.p[1:], 2.5 * self.RS)]) - 1
                inb = np.where(cnt >= 4)[0] + 1; w.v[inb] *= (1.0 - 10.0 * dt)
        self.sub_k += 1
        idx = np.where(bounced)[0]
        if len(idx) and n_ > 30:                                                  # уголки теряют только осколки сверху кучи — слои радуги не перемешиваются
            pi = idx[idx > 0]
            if len(pi):                                                         # «сверху кучи» = над осколком никого нет
                P1 = w.p[1:]; nb = cKDTree(P1).query_ball_point(w.p[pi], 2.8 * self.RS)
                free = np.array([not np.any((P1[j, 1] < w.p[i, 1] - 0.8 * self.RS) & (np.abs(P1[j, 0] - w.p[i, 0]) < 1.6 * self.RS)) for i, j in zip(pi, [np.array(x, int) for x in nb])])
                pi = pi[free]
            idx = np.r_[idx[idx == 0], pi].astype(int)
        allow = int(np.interp(w.t, self.TT, self.NN) * 1.04 + 2) - n_   # темп роста — по замеру оригинала
        if len(idx) > max(0, allow):
            rest = idx[idx > 0]; keep = self.rng.choice(rest, min(len(rest), max(0, allow)), replace=False) if len(rest) else rest
            idx = np.r_[idx[idx == 0], keep].astype(int)
        idx = idx[: max(0, 2600 - n_)]
        if len(idx):
            dirn = self.vprev[idx] - w.v[idx]; dn = np.linalg.norm(dirn, axis=1)[:, None] + 1e-6; k = len(idx)
            pos = w.p[idx] + np.c_[self.rng.normal(0, 3, k), -2.0 * np.minimum(w.r[idx], 12.0)]                       # осколок выпрыгивает над кучей
            vel = w.v[idx] * 0.3 + np.c_[self.rng.normal(0, 190, k), -self.rng.uniform(150, 330 + self.SPR * min(1.0, n_ / 700), k)]   # фонтан над воронкой
            if idx[0] == 0: pos[0] = w.p[0] + dirn[0] / dn[0] * (w.r[0] + self.RS + 1); vel[0] = (self.rng.normal(0, 220), -self.rng.uniform(150, 400))
            rad = np.where(idx == 0, self.rng.uniform(8.5, 11.0, k), self.rng.uniform(7.0, 9.5, k))
            self.add(pos, vel, rad, np.zeros(len(idx), int), self.CDP); self.sides = np.r_[self.sides, np.full(k, 3)]
            pc = idx[idx > 0]; self.sides[pc] = np.minimum(self.sides[pc] + 1, 7); w.r[pc] = np.maximum(6.5, w.r[pc] * 0.97)   # у осколка тоже срезан уголок
            self.cd[idx[idx > 0]] = self.CDP; self.born.extend([w.t] * len(idx)); w.ev("split", len(idx))
        if len(self.rot) < len(w.p): self.rot = np.r_[self.rot, self.rng.uniform(0, 6.3, len(w.p) - len(self.rot))]
        self.vprev = w.v.copy()
        pin = (w.p[:, 1] > self.TOPY) & (np.abs(w.p[:, 0] - CX) < (self.V0[1] - w.p[:, 1]))
        if len(self.pall) < len(w.p): self.pall = np.r_[self.pall, w.p[len(self.pall):]]
        self.pall += (w.p - self.pall) * (dt / 0.1); slow = np.linalg.norm(w.p - self.pall, axis=1) / 0.1 < 700;   # скорость по сглаженному смещению (дрожь решателя не в счёт)
        pin &= slow; pin[0] = pin[0] or (w.p[0, 1] > self.TOPY and abs(w.p[0, 0] - CX) < self.V0[1] - w.p[0, 1])
        a = float((np.pi * w.r[1:][pin[1:]] ** 2).sum()) / self.DIV + (np.pi * self.R(self.n) ** 2 * 0.9 if pin[0] and n_ > 60 else 0.0)
        self.fill_s += (a / self.area - self.fill_s) * min(1.0, dt / 0.35); self.fill = max(self.fill * (self.t_burst is None), self.fill_s) if self.t_burst is None else self.fill_s
        out = np.where(w.p[:, 1] > 1300)[0]
        if len(out): w.v[out] = 0.0; w.p[out, 1] = 1300
        if self.t_full is None and self.fill >= 1.0: self.t_full = w.t; w.ev("chime")
        if self.t_full is not None and self.t_burst is None and w.t > self.t_full + 0.35:
            self.t_open = w.t; self.burst(w.t, (CX, 760), (20, 110)); w.gravity = lambda t: (0, 1300)
    def value(self): return int(len(self.w.p))
    def hue(self, tb): return (0.76 + min(1.0, tb / 17.0) * 0.78) % 1.0              # фиолетовый → красный → жёлтый → зелёный → голубой
    def draw(self, im, d, t, hist):
        w = self.w; H = self.V0[1] - self.TOPY; L = H * math.sqrt(2)
        if self.t_open is None: arms = [((CX - H, self.TOPY), tuple(self.V0)), ((CX + H, self.TOPY), tuple(self.V0))]
        else:                                                                      # стенки на петлях сверху распахиваются наружу
            u = min(1.0, (t - self.t_open) / 0.5); a = math.radians(45 + 70 * (1 - (1 - u) ** 2))
            arms = [((CX - H, self.TOPY), (CX - H + L * math.cos(a), self.TOPY + L * math.sin(a))),
                    ((CX + H, self.TOPY), (CX + H - L * math.cos(a), self.TOPY + L * math.sin(a)))]
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
        for s0, s1 in arms: g.line([s0, s1], fill=(255, 255, 255, 120), width=10)
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im, "RGBA")
        for s0, s1 in arms: d.line([s0, s1], fill=(255, 255, 255, 255), width=5); d.ellipse([s0[0] - 3, s0[1] - 3, s0[0] + 3, s0[1] + 3], fill=(255, 255, 255))
        P = w.p; m = np.where(P[1:, 1] < 1150)[0] + 1; glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); gg = ImageDraw.Draw(glow); polys = []
        for k in m:                                                                # осколки: многоугольники 3–7 сторон, цвет по номеру (радуга слоями)
            x, y = P[k]; ns = int(self.sides[k]) if k < len(self.sides) else 3; rr = w.r[k] * 1.45; a0 = self.rot[k] + x / (rr * 1.6)
            c = hsv((0.67 + k * 0.0022) % 1.0, 0.85, 1.0); pts = [(x + rr * math.cos(a0 + j * 6.2832 / ns), y + rr * math.sin(a0 + j * 6.2832 / ns)) for j in range(ns)]
            polys.append((pts, c)); gg.polygon(pts, outline=c + (255,), width=4)
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(4))); d = ImageDraw.Draw(im, "RGBA")
        for pts, c in polys: d.polygon(pts, fill=tuple(int(cc * 0.3) for cc in c) + (215,), outline=c + (255,), width=2)
        x, y = P[0]; R = self.R(self.n); col = hsv((0.5 + 0.105 * (self.n - 3)) % 1.0, 0.82, 1.0); fl = max(0.0, 1 - (t - self.flash) / 0.18)
        pts = [(x + R * math.cos(self.th + 2 * math.pi * k / self.n), y + R * math.sin(self.th + 2 * math.pi * k / self.n)) for k in range(self.n)]
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay); g.polygon(pts, outline=col + (255,), width=12)
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(im, "RGBA")
        d.polygon(pts, fill=tuple(int(c * 0.42) for c in col) + (235,), outline=tuple(int(c + (255 - c) * fl) for c in col) + (255,), width=5)
        f1 = ImageFont.truetype(F_BOLD, 50); f2 = ImageFont.truetype(F_BOLD, 32); nn_ = len(P)
        s1 = f"{nn_:,} piece" + ("" if nn_ == 1 else "s"); s2 = f"funnel {min(100, int(self.fill * 100))}% full"
        d.text((1664 - d.textlength(s1, font=f1) / 2, 575), s1, font=f1, fill=(255, 255, 255)); d.text((1664 - d.textlength(s2, font=f2) / 2, 652), s2, font=f2, fill=(235, 235, 240))


S.SIMS["s2funnel"] = FunnelSim


# =============== «Every bounce SHRINKS the ball and GROWS the wall» (C130–C158) ===============
@lru_cache(None)
def pebble_sprite(hb, dd, sat=0.42, val=0.97, face=False):
    """Объёмный камушек-шарик (блик сверху-слева, тень снизу-справа, тёмный ободок) в пастельном цвете оттенка hb/64."""
    dd = max(4, dd); s = 3; N = dd * s; c = np.array(colorsys.hsv_to_rgb(hb / 64.0, sat, val)) * 255
    yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1; rr = np.sqrt(xx * xx + yy * yy)
    a = np.clip((1 - rr) * N / 2, 0, 1)
    lam = np.clip(0.68 + 0.36 * (-0.45 * xx - 0.55 * yy + 0.7 * np.sqrt(np.clip(1 - rr * rr, 0, 1))), 0, 1.12)
    rgb = c[None, None, :] * lam[..., None] * (1 - 0.28 * np.clip((rr - 0.82) / 0.18, 0, 1))[..., None]
    hl = np.exp(-(((xx + 0.38) ** 2 + (yy + 0.42) ** 2) / 0.045)) * 0.55; rgb = rgb + (255 - rgb) * hl[..., None]
    im = Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), "RGBA")
    if face and dd >= 14:
        d = ImageDraw.Draw(im); ink = (40, 22, 48, 255); er = N * 0.065
        for sx in (-1, 1):
            ex = N / 2 + sx * N * 0.19; d.ellipse((ex - er, N * .48 - er * 1.2, ex + er, N * .48 + er * 1.2), fill=ink)
        w_ = N * 0.08; d.arc((N / 2 - w_, N * .54 - w_, N / 2 + w_, N * .54 + w_), 25, 155, fill=ink, width=max(2, int(N * 0.035)))
    return im.resize((dd, dd), Image.LANCZOS)


class PebbleSim(PBase):
    """Копия S2DS C130–C158 (замер по кадрам 0.1 с): круг R 450; шар без гравитации 1350 px/с; каждый удар — шар меньше,
    а стенка в точке удара вспухает «шишкой» из камушков (растёт ~1 с); свободная область — звезда вокруг центра с тонкими
    лучами: 95% → 48% (7 с) → 14% (14 с) → 3% (20 с) → 0.4% (27 с); цвет камушков по времени: розовый → сиреневый →
    голубой → бирюзовый → мятный; к центру мельче."""
    q = [["Every bounce ", ("SHRINKS", "m"), " the ball"], ["and ", ("GROWS", "g"), " the wall"]]
    tune = "frere"; hud = False; note_gap = 0.11; wm_xy = (960, 687)
    FT = [0, 0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5, 9.5, 10.5, 11.5, 12.5, 13.5, 14.5, 15.5, 16.5, 17.5, 18.5, 19.5, 20.5, 21.5, 22.5, 23.5, 24.5, 25.5, 26.5, 27.5]
    FF = [1.0, .954, .907, .845, .749, .685, .622, .538, .48, .431, .365, .323, .246, .206, .164, .14, .101, .081, .064, .052, .041, .034, .029, .023, .016, .012, .009, .006, .004]
    CC = np.array([960.0, 540.0]); RIN = 450.0; V = 1350.0; K = 0.12; CS = 2; NA = 1440; TAU = 0.35
    def setup(self):
        a = self.rng.uniform(0, 2 * math.pi); self.b = self.CC + np.array([0.0, 30.0]); self.v = self.V * np.array([math.cos(a), math.sin(a)])
        self.r = 20.0; self.lastb = -1.0; self.nb = 0; self.phi = np.arange(self.NA) * 2 * math.pi / self.NA
        self.rho = np.full(self.NA, self.RIN); self.tgt = self.rho.copy(); self.free = 1.0; self.done = None; self.A0 = math.pi * self.RIN ** 2
        ng = int(2 * self.RIN / self.CS) + 2; self.ng = ng; self.org = self.CC - self.RIN - self.CS
        gx = self.org[0] + (np.arange(ng) + 0.5) * self.CS; gy = self.org[1] + (np.arange(ng) + 0.5) * self.CS
        GX, GY = np.meshgrid(gx, gy); self.GX, self.GY = GX, GY; dx, dy = GX - self.CC[0], GY - self.CC[1]
        self.Gd = np.hypot(dx, dy); self.Gk = (np.round(np.arctan2(dy, dx) % (2 * math.pi) / (2 * math.pi) * self.NA).astype(int)) % self.NA
        self.inside = self.Gd < self.RIN; self.filled = ~self.inside
        self.hash = {}; self.layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); self.trail = []; self.ft = 0.0
    def hue_t(self, t): return float(np.interp(t, [0, 4, 10, 16, 22, 28], [0.935, 0.79, 0.68, 0.53, 0.44, 0.38]))
    def bpts(self, k):
        return self.CC[0] + self.rho[k] * np.cos(self.phi[k]), self.CC[1] + self.rho[k] * np.sin(self.phi[k])
    def sub(self, dt):
        t = self.t; self.rho += (self.tgt - self.rho) * min(1.0, dt / self.TAU)          # шишки растут плавно
        self.b = self.b + self.v * dt; rel = self.b - self.CC; d = float(np.hypot(*rel)); ph = math.atan2(rel[1], rel[0]) % (2 * math.pi)
        k0 = int(round(ph / (2 * math.pi) * self.NA)) % self.NA; span = int(min(self.NA // 2, (self.r * 2.2 / max(d, 6.0)) / (2 * math.pi) * self.NA)) + 3
        ks = (k0 + np.arange(-span, span + 1)) % self.NA; bx, by = self.bpts(ks); dx, dy = self.b[0] - bx, self.b[1] - by; dd = np.hypot(dx, dy)
        out = d > float(self.rho[k0]); m = int(np.argmin(dd))
        if out or dd[m] < self.r:                                                  # удар о стенку (нормаль от ближайшей точки границы)
            if out: n = -rel / max(d, 1e-6); self.b = self.CC + rel / max(d, 1e-6) * max(0.0, float(self.rho[k0]) - self.r)
            else: n = np.array([dx[m], dy[m]]) / max(dd[m], 1e-6); self.b = self.b + n * (self.r - dd[m])
            if float(self.v @ n) < 0:
                self.v = self.v - 2 * float(self.v @ n) * n; ang = self.rng.normal(0, 0.06); c, s_ = math.cos(ang), math.sin(ang)
                self.v = np.array([c * self.v[0] - s_ * self.v[1], s_ * self.v[0] + c * self.v[1]]); self.v *= self.V / np.hypot(*self.v)
                if t - self.lastb > 0.03 and self.done is None: self.bump(int(ks[m]) if not out else k0, t)
    def bump(self, k, t):
        """Удар: шар меньше, стенка у точки удара вспухает (профиль-«шишка» по углу)."""
        fr = float(np.interp(t, self.FT, self.FF)); gain = min(2.2, max(0.45, (self.free / fr) ** 1.6))
        G = max(2.0, self.K * math.sqrt(self.free * self.A0) * gain); r0 = float(self.tgt[k])
        P = self.CC + r0 * np.array([math.cos(self.phi[k]), math.sin(self.phi[k])]); c = P - (P - self.CC) / max(r0, 1e-6) * 0.25 * G   # диск-«шишка» за стенкой
        cr = c - self.CC; L = float(np.hypot(*cr)); ca = math.atan2(cr[1], cr[0])
        da = np.abs((self.phi - ca + math.pi) % (2 * math.pi) - math.pi); sn = L * np.sin(da); hit = (da < math.pi / 2) & (sn < G)
        s1 = L * np.cos(da) - np.sqrt(np.clip(G * G - sn * sn, 0, None))           # вход луча из центра в диск: дальше — стенка
        core = 0.5 * math.sqrt(float(np.interp(t + 1.0, self.FT, self.FF)) * self.A0 / math.pi)   # ядро звезды сжимается по замеру образца
        floor = max(2.6 * self.r, core); s1 = np.maximum(s1, floor); self.tgt = np.where(hit & (s1 < self.tgt), s1, self.tgt)
        op = ndimage.maximum_filter1d(ndimage.minimum_filter1d(self.tgt, 7, mode="wrap"), 7, mode="wrap"); self.tgt = np.minimum(self.tgt, op)   # без иголок-пикселей
        self.lastb = t; self.nb += 1; self.r = max(2.5, 20.0 * self.free ** 0.3); self.ev("hit", 1)
    def frame(self, t):
        self.free = float(0.5 * np.sum(self.rho ** 2) * (2 * math.pi / self.NA)) / self.A0
        nw = self.inside & ~self.filled & (self.Gd > self.rho[self.Gk])               # новые занятые клетки → камушки
        if nw.any():
            self.filled |= nw; ii, jj = np.where(nw); sel = self.rng.random(len(ii)) < 0.5
            self.place(np.c_[self.GX[ii[sel], jj[sel]], self.GY[ii[sel], jj[sel]]], t)
        if self.done is None and t > 1.0 and self.free < 0.0045: self.done = t; self.end = t + 1.1; self.ev("chime")
        self.trail = (self.trail + [self.b.copy()])[-16:]
    def place(self, pts, t):
        """Камушки в только что заполненных клетках: дротики без наложения (хэш 40 px); цвет и размер — по времени."""
        pts = pts[self.rng.permutation(len(pts))] + self.rng.uniform(-2, 2, (len(pts), 2)); hb = int(round(self.hue_t(t) * 64)) % 64
        base = 4.0 + 12.0 * self.free ** 0.45; got = 0; L = self.layer
        for x, y in pts:
            rp = base * (self.rng.uniform(0.5, 1.0) if self.rng.random() < 0.55 else self.rng.uniform(1.0, 1.38)); hx, hy = int(x // 40), int(y // 40); ok = True
            for ax in (hx - 1, hx, hx + 1):
                for ay in (hy - 1, hy, hy + 1):
                    for (qx, qy, qr) in self.hash.get((ax, ay), ()):
                        if (qx - x) ** 2 + (qy - y) ** 2 < ((qr + rp) * 0.86) ** 2: ok = False; break
                    if not ok: break
                if not ok: break
            if not ok: continue
            self.hash.setdefault((hx, hy), []).append((x, y, rp)); dd = int(round(2 * rp))
            hv = (hb + int(self.rng.integers(-2, 3))) % 64; sp = pebble_sprite(hv, dd, 0.30 + 0.12 * float(self.rng.random()), 0.95 + 0.05 * float(self.rng.random()))
            L.alpha_composite(sp, (int(x - dd / 2), int(y - dd / 2))); got += 1
        if got and t - self.ft > 0.09: self.ft = t; self.ev("hit", 0)              # камушки «щёлкают» мелодией, как у образца
    def value(self): return int(self.nb)
    def draw(self, im, d, t, hist):
        R = self.RIN; S4 = 2; mk = Image.new("L", (W // S4, H // S4), 255); px = (self.CC[0] + self.rho * np.cos(self.phi)) / S4; py = (self.CC[1] + self.rho * np.sin(self.phi)) / S4
        ImageDraw.Draw(mk).polygon(list(zip(px.tolist(), py.tolist())), fill=0); mask = mk.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(0.8))
        hb = self.hue_t(t); mort = (104, 60, 116)
        comp = Image.new("RGBA", (W, H), mort + (255,)); comp.alpha_composite(self.layer)
        cm = Image.new("L", (W, H), 0); ImageDraw.Draw(cm).ellipse((self.CC[0] - R - 2, self.CC[1] - R - 2, self.CC[0] + R + 2, self.CC[1] + R + 2), fill=255)
        im.paste(comp, (0, 0), ImageChops.multiply(mask, cm)); d = ImageDraw.Draw(im, "RGBA")
        for k, p in enumerate(self.trail[:-1:2]):                                  # шлейф — пустые кружочки, тают
            a = int(40 + 120 * k / 8); rr = max(1.5, self.r * 0.28); d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), outline=(235, 225, 255, a), width=1)
        if self.done is None or t < self.done + 0.4:
            dd = max(5, int(round(2 * self.r))); sp = pebble_sprite(int(round(hb * 64)) % 64, dd, 0.55, 1.0, True)
            im.alpha_composite(sp, (int(self.b[0] - dd / 2), int(self.b[1] - dd / 2)))
        d = ImageDraw.Draw(im, "RGBA"); c = self.CC
        d.ellipse((c[0] - R - 16, c[1] - R - 16, c[0] + R + 16, c[1] + R + 16), outline=(70, 64, 92, 255), width=3)
        d.ellipse((c[0] - R - 13, c[1] - R - 13, c[0] + R + 13, c[1] + R + 13), outline=(232, 228, 246, 255), width=13)
        d.ellipse((c[0] - R - 6, c[1] - R - 6, c[0] + R + 6, c[1] + R + 6), outline=(255, 255, 255, 140), width=2)
        d.ellipse((c[0] - R - 1, c[1] - R - 1, c[0] + R + 1, c[1] + R + 1), outline=(120, 110, 150, 255), width=2)


S.SIMS["s2pebble"] = PebbleSim


# =============== «Every ball CRUSHED splits into 3 / How many can it HANDLE?» — паровозик в коробке (B84–B113) ===============
class TrainSim(GBase):
    """Копия S2DS B84–B113 (замер по кадрам 0.1 с): фиолетовая коробка 878×848, на полу рельс и полосатые упоры;
    паровозик ездит туда-сюда ~460 px/с (цикл ~2.6 с); шар, зажатый паровозиком (об упор или о другие шары),
    вспыхивает белым и делится на 3; рост 1 → 3 → 7 → 23 → 43 → 99 → 231 → 579 → 1 379 → 2 533 (каждые 3 с);
    коробка забита — лопается: рамка разлетается палками, паровозик кувыркается в дыму."""
    q = [["Every ball ", ("CRUSHED", "r"), " splits into 3"], ["How many can it ", ("HANDLE", "r"), "?"]]
    tune = "macdonald"; zoom_burst = True; zoom_amt = 0.45; riser = True; R = 14.0
    X0, X1, YT, YB = 521.0, 1399.0, 136.0, 984.0; BW, BH = 16.0, 46.0; TW, TH = 210.0, 168.0; VT = 460.0; VIMP = 400.0; EB, EW, SPD = 0.5, 0.7, 200.0; RMIN, RK = 8.0, 0.95; CDC = 0.08
    TT = [0, 2.0, 3.0, 6.0, 9.0, 12.0, 15.0, 18.0, 21.0, 24.0, 26.5, 28.5, 32.0]
    NN = [1, 1, 3, 7, 23, 43, 99, 231, 579, 1379, 2533, 3400, 4200]
    def make(self):
        self.w = HookWorld(self.rng, self, v0=0, normalize=False, gravity=lambda t: (0, 1250), e_ball=self.EB, e_wall=self.EW, container="rect", rect=(self.X0, self.X1, self.YB))
    def setup(self):
        self.recolor = []; self.add([1230.0, 700.0], [-160.0, -380.0], self.R, 8, 0.0)
        self.xt = self.X0 + 0.32 * (self.X1 - self.X0); self.dir = 1.0; self.bounce_t = -9.0; self.wa = 0.0
        self.sticks = None; self.tr = None; self.smoke = []; self.squeeze = np.zeros(1, bool)
    def tbox(self):                                                              # корпус паровозика (для столкновений)
        return self.xt, self.YB - self.TH, self.xt + self.TW, self.YB
    def walls(self, w):
        p, v, r = w.p, w.v, w.r
        if self.t_burst is not None:
            return
        if len(self.squeeze) < len(p): self.squeeze = np.r_[self.squeeze, np.zeros(len(p) - len(self.squeeze), bool)]
        x0, y0, x1, y1 = self.tbox(); vt = self.dir * self.VT
        cx = np.clip(p[:, 0], x0, x1); cy = np.clip(p[:, 1], y0 + 26, y1); dx = p[:, 0] - cx; dy = p[:, 1] - cy   # кабина скруглена сверху
        dist = np.hypot(dx, dy); m = dist < r
        if m.any():
            ii = np.where(m)[0]; dd = np.maximum(dist[ii], 1e-6); n = np.c_[dx[ii], dy[ii]] / dd[:, None]
            inside = dist[ii] < 1e-6
            if inside.any():
                k = ii[inside]; n[inside] = np.c_[np.where(p[k, 0] < (x0 + x1) / 2, -1.0, 1.0), np.zeros(len(k))]; dd[inside] = 0
            pen = r[ii] - dd; front = (n[:, 0] * self.dir > 0.6) & (p[ii, 1] > y0 + 20)
            gap = np.where(self.dir > 0, (self.X1 - self.BW) - p[ii, 0], p[ii, 0] - (self.X0 + self.BW)) - r[ii]
            vrel = np.einsum("ij,ij->i", v[ii] - np.c_[np.full(len(ii), vt), np.zeros(len(ii))], n)
            sq = front & ((gap < 0.6 * r[ii]) | (pen > 0.42 * r[ii]) | (-vrel > self.VIMP))                  # зажат: упор, шары впереди или удар в лоб
            fi = ii[front & ~sq]
            if len(fi) and len(p) > 1:                                                                  # шар впереди касается другого — тоже зажат
                tr = cKDTree(p); nb = tr.query_ball_point(p[fi], 2.0 * self.R + 2.5)
                for q, js in zip(fi, nb):
                    for j in js:
                        if j != q and (p[j, 0] - p[q, 0]) * self.dir > 0.4 * r[q]: self.squeeze[q] = True; break
            self.squeeze[ii[sq]] = True
            p[ii] += n * pen[:, None]; vr = np.einsum("ij,ij->i", v[ii] - np.c_[np.full(len(ii), vt), np.zeros(len(ii))], n); g = vr < 0
            v[ii[g]] -= ((1 + 0.55) * vr[g])[:, None] * n[g]
        lo, hi = self.X0 + r, self.X1 - r
        bl = (p[:, 1] > self.YB - self.BH) ; lo = np.where(bl, lo + self.BW, lo); hi = np.where(bl, hi - self.BW, hi)
        for side, lim, sg in ((0, lo, 1), (1, hi, -1)):
            mm = (p[:, 0] < lim) if sg > 0 else (p[:, 0] > lim)
            if mm.any(): p[mm, 0] = lim[mm]; vv = v[mm, 0] * sg; v[mm, 0] = np.where(vv < 0, -vv * w.e_wall * sg, v[mm, 0])
        mm = p[:, 1] > self.YB - r
        if mm.any(): p[mm, 1] = self.YB - r[mm]; v[mm, 1] = np.where(v[mm, 1] > 0, -v[mm, 1] * w.e_wall, v[mm, 1])
        mm = p[:, 1] < self.YT + r
        if mm.any(): p[mm, 1] = self.YT + r[mm]; v[mm, 1] = np.where(v[mm, 1] < 0, -v[mm, 1] * w.e_wall, v[mm, 1])
    def substep(self, w, dt):
        if len(self.squeeze) < len(w.p): self.squeeze = np.r_[self.squeeze, np.zeros(len(w.p) - len(self.squeeze), bool)]
        super().substep(w, dt)
    def mech(self, w, dt):
        do_recolor(self, w); n_ = len(w.p)
        if self.t_burst is not None:
            self.squeeze = np.zeros(n_, bool); return
        self.xt += self.dir * self.VT * dt; self.wa += self.dir * self.VT * dt / 22.0
        if self.xt + self.TW > self.X1 - self.BW: self.xt = self.X1 - self.BW - self.TW; self.dir = -1.0; self.bounce_t = w.t; w.ev("hit", 0)
        if self.xt < self.X0 + self.BW: self.xt = self.X0 + self.BW; self.dir = 1.0; self.bounce_t = w.t; w.ev("hit", 0)
        sp = np.hypot(*w.v.T); fast = sp > 1500                                    # без «накачки» энергии в зажатых шарах
        if fast.any(): w.v[fast] *= (1500 / sp[fast])[:, None]
        cr = np.where(self.squeeze[:n_] & (self.cd[:n_] <= 0))[0]; self.squeeze = np.zeros(n_, bool)
        allow = int(np.interp(w.t, self.TT, self.NN) * 1.04 + 1) - n_               # темп роста — по замеру образца
        cr = cr[: max(0, min(allow // 2, 3500 - n_) )]
        if len(cr):
            self.cd[cr] = self.CDC; crush3(self, w, cr, self.SPD, r_new=(self.RMIN, self.RK))
            self.cd[n_:] = self.CDC
        if self.t_full is None and n_ >= 3300: self.t_full = w.t; w.ev("chime")
        if self.t_full is not None and self.t_burst is None and w.t > self.t_full + 0.9: self.boom(w)
    def boom(self, w):
        self.burst(w.t, (960.0, 600.0), (500.0, 1150.0)); w.gravity = lambda t: (0, 900)
        pts = []; per = [(self.X0, self.YT), (self.X1, self.YT), (self.X1, self.YB), (self.X0, self.YB), (self.X0, self.YT)]
        for (ax, ay), (bx, by) in zip(per[:-1], per[1:]):
            n = max(2, int(math.hypot(bx - ax, by - ay) / 110))
            for k in range(n): pts.append(((ax + (bx - ax) * k / n, ay + (by - ay) * k / n), (ax + (bx - ax) * (k + 1) / n, ay + (by - ay) * (k + 1) / n)))
        self.sticks = []
        for (a, b) in pts:
            c = np.array([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]); dv = c - np.array([960.0, 600.0]); dv = dv / max(1.0, np.hypot(*dv))
            self.sticks.append([c, dv * self.rng.uniform(500, 1000) + self.rng.normal(0, 120, 2), math.atan2(b[1] - a[1], b[0] - a[0]), self.rng.normal(0, 7), math.hypot(b[0] - a[0], b[1] - a[1])])
        self.tr = [np.array([self.xt + self.TW / 2, self.YB - self.TH / 2]), np.array([self.dir * 260.0 + self.rng.normal(0, 60), -620.0]), 0.0, self.rng.choice([-1, 1]) * 4.5]
    def value(self): return int(len(self.w.p))
    def train_img(self, t):
        """Паровозик: красный корпус, кабина с окном, чёрный перед с фонарём, труба, 4 колеса со спицами (крутятся)."""
        Wd, Hd = int(self.TW) + 20, int(self.TH) + 34; im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ox = 10
        red, dk, blk = (206, 34, 40, 255), (140, 18, 26, 255), (30, 26, 30, 255)
        d.rounded_rectangle((ox, 30, ox + 120, Hd - 26), 14, fill=red, outline=dk, width=3)                     # кабина
        d.rounded_rectangle((ox + 4, 20, ox + 124, 44), 10, fill=dk)                                          # крыша
        d.rectangle((ox + 22, 56, ox + 98, 104), fill=(255, 196, 70, 255), outline=blk, width=4)               # окно (тёплый свет)
        d.line((ox + 60, 56, ox + 60, 104), fill=blk, width=4)
        d.rounded_rectangle((ox + 110, 70, ox + 200, Hd - 26), 12, fill=red, outline=dk, width=3)               # котёл
        for xx in (ox + 135, ox + 165): d.line((xx, 72, xx, Hd - 28), fill=dk, width=3)
        d.rectangle((ox + 176, 50, ox + 196, 74), fill=blk)                                                    # труба
        d.ellipse((ox + 186, 86, ox + 204, 104), fill=(255, 250, 220, 255), outline=blk, width=2)            # фонарь
        d.rectangle((ox + 6, Hd - 32, ox + 204, Hd - 22), fill=blk)
        for k, cxw in enumerate((ox + 36, ox + 84, ox + 140, ox + 182)):                                        # колёса со спицами
            rw = 17; cyw = Hd - 18; d.ellipse((cxw - rw, cyw - rw, cxw + rw, cyw + rw), fill=(220, 40, 46, 255), outline=(245, 245, 245, 255), width=3)
            for s in range(3):
                a = self.wa + s * math.pi / 3; d.line((cxw - 13 * math.cos(a), cyw - 13 * math.sin(a), cxw + 13 * math.cos(a), cyw + 13 * math.sin(a)), fill=(245, 245, 245, 255), width=2)
        a = self.wa; d.line((ox + 36 + 9 * math.cos(a), Hd - 18 + 9 * math.sin(a), ox + 140 + 9 * math.cos(a), Hd - 18 + 9 * math.sin(a)), fill=(200, 200, 205, 255), width=4)
        if t - self.bounce_t < 0.12:                                                                          # удар об упор — лёгкая встряска
            im = im.transform(im.size, Image.AFFINE, (1, 0, 0, 0, 1, -2), resample=Image.BILINEAR)
        return im
    def draw(self, im, d, t, hist):
        w = self.w; d = ImageDraw.Draw(im, "RGBA")
        if self.t_burst is None:
            glow_line(im, [(self.X0, self.YT), (self.X1, self.YT), (self.X1, self.YB), (self.X0, self.YB), (self.X0, self.YT)], (150, 92, 255), 3, blur=5, alpha=110)
            d = ImageDraw.Draw(im, "RGBA")
            d.rectangle((self.X0 - 6, self.YB + 2, self.X1 + 6, self.YB + 14), fill=(70, 70, 76, 255))       # рельс
            for xx in range(int(self.X0), int(self.X1), 26): d.rectangle((xx, self.YB + 14, xx + 12, self.YB + 20), fill=(46, 40, 38, 255))
            for bx in (self.X0, self.X1 - self.BW):                                                             # упоры в полоску
                for k in range(int(self.BH // 8)):
                    d.rectangle((bx, self.YB - self.BH + k * 8, bx + self.BW, self.YB - self.BH + k * 8 + 8), fill=(235, 40, 46, 255) if k % 2 == 0 else (250, 250, 250, 255))
        else:
            dt_ = t - self.t_burst
            for c, v, a, om, L in self.sticks or []:
                cc = c + v * dt_ + np.array([0, 450.0]) * dt_ * dt_; aa = a + om * dt_; ex, ey = math.cos(aa) * L / 2, math.sin(aa) * L / 2
                d.line((cc[0] - ex, cc[1] - ey, cc[0] + ex, cc[1] + ey), fill=(150, 92, 255, 255), width=5)
        S.draw_balls(im, w.p, w.r, w.col, None, 0, w.v if self.t_burst is not None else None)
        ti = self.train_img(t)
        if self.tr is None: im.alpha_composite(ti, (int(self.xt - 10), int(self.YB - ti.size[1] + 12)))
        else:
            dt_ = t - self.t_burst; c0, v0, a0, om = self.tr; cc = c0 + v0 * dt_ + np.array([0, 700.0]) * dt_ * dt_
            for k in range(int(dt_ / 0.08)):                                                                   # дым клубами
                ts_ = k * 0.08; pc = c0 + v0 * ts_ + np.array([0, 700.0]) * ts_ * ts_; age = dt_ - ts_; rr = 18 + 46 * age
                d.ellipse((pc[0] - rr, pc[1] - rr - 30 * age, pc[0] + rr, pc[1] + rr - 30 * age), fill=(175, 175, 180, int(max(0, 80 * (1 - age / 1.0)))))
            rt = ti.rotate(math.degrees(a0 + om * dt_), resample=Image.BICUBIC, expand=True); im.alpha_composite(rt, (int(cc[0] - rt.size[0] / 2), int(cc[1] - rt.size[1] / 2)))


S.SIMS["s2train"] = TrainSim


# =============== «It gets FASTER until it hits the CENTER» (A76–A128) ===============
@lru_cache(None)
def sun_sprite(dd, kind=0):
    """Ретро-солнце (градиент жёлтый → оранжевый → розовый, снизу тёмные прорези).
    kind 0 — наш шар: бирюзовый ободок + моти-мордочка; 1 — солнце в центре; 2 — мелкий шар взрыва; 3 — серый «призрак»."""
    dd = max(6, int(dd)); s = 3; N = dd * s
    yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1; rr = np.sqrt(xx * xx + yy * yy); u = ((yy + 1) / 2)[..., None]
    top, mid, bot = np.array([255, 238, 120.]), np.array([255, 152, 52.]), np.array([255, 64, 132.])
    rgb = np.where(u < 0.5, top + (mid - top) * (u / 0.5), mid + (bot - mid) * ((u - 0.5) / 0.5))
    gap = np.zeros(rr.shape, bool)
    for u0, w_ in ((0.60, 0.035), (0.70, 0.05), (0.80, 0.065), (0.905, 0.08)):
        gap |= (u[..., 0] > u0) & (u[..., 0] < u0 + w_)
    rgb[gap] = (40, 16, 52)
    hl = np.exp(-(((xx + 0.35) ** 2 + (yy + 0.45) ** 2) / 0.06)) * (0.35 if kind != 1 else 0.18); rgb = rgb + (255 - rgb) * hl[..., None]
    a = np.clip((1 - rr) * N / 2, 0, 1)
    if kind in (0, 3):                                                          # бирюзовый ободок, как у образца
        ring = rr > 1 - 2 * 2.6 / dd; rgb[ring] = (70, 214, 232)
    if kind == 3: g_ = rgb.mean(axis=2, keepdims=True) * 0.55 + 40; rgb = np.repeat(g_, 3, axis=2)
    im = Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), "RGBA")
    if kind in (0, 3) and dd >= 20:                                             # моти-мордочка (наша добавка)
        d = ImageDraw.Draw(im); ink = (46, 20, 52, 255) if kind == 0 else (60, 60, 66, 255); er = N * 0.07
        for sx in (-1, 1):
            ex = N / 2 + sx * N * 0.2; d.ellipse((ex - er, N * .40 - er * 1.25, ex + er, N * .40 + er * 1.25), fill=ink)
            if kind == 0: d.ellipse((ex - er * 0.45 - er * 0.2, N * .40 - er * 0.9, ex + er * 0.25, N * .40 - er * 0.2), fill=(255, 255, 255, 230))
        w_ = N * 0.085; d.arc((N / 2 - w_, N * .47 - w_, N / 2 + w_, N * .47 + w_), 25, 155, fill=ink, width=max(2, int(N * 0.04)))
        if kind == 0:
            for sx in (-1, 1):
                cx_ = N / 2 + sx * N * 0.31; d.ellipse((cx_ - N * .07, N * .5 - N * .035, cx_ + N * .07, N * .5 + N * .035), fill=(255, 110, 150, 120))
    return im.resize((dd, dd), Image.LANCZOS)


class SpiralSim(PBase):
    """Копия S2DS A76–A128 (замер по кадрам 0.1 с): вертикальная спираль-дорога (4 витка, неоновая бирюза с жёлтой
    разметкой), с внутренней стороны — фиолетовые шипы-пирамидки остриём к центру; шар-«ретро-солнце» падает из
    треугольника справа сверху и катится по спирали с гравитацией (760 px/с²): внизу витка быстрее, наверху медленнее;
    прижатый к внешней стенке, ломает шипы (каждый забирает энергию); не вытянул подъём — откатывается и гаснет
    (глитч), шипы отрастают со вспышкой, следующий шар стартует БЫСТРЕЕ; попытки ~12 с, прогресс 49% → 60% → 87% → 100%;
    в центре солнце ×100 — взрыв на 100 шаров. Справа скорость «N px/s», полоса PROGRESS и точки попыток."""
    q = [["It gets ", ("FASTER", "m")], ["until it hits the CENTER"]]
    tune = "jingle"; hud = False; note_gap = 0.085; wm_xy = (960, 650); zoom_burst = True; zoom_amt = 0.0; tmax = 60.0
    CC = np.array([960.0, 542.0]); R0S = 470.0; P = 97.0; TH = 8 * math.pi; G = 760.0; RB = 18.0; RS = 50.0
    SW, SH = 34.0, 27.0; XD = 960.0 + 470.0 - 48.5; Y0 = 96.0
    V0 = (460.0, 630.0, 645.0, 700.0); K = 3500.0; KMIN = 0.5; CF = 0.05; DBACK = 650.0
    def road(self, th): return self.R0S - self.P * th / (2 * math.pi)
    def setup(self):
        self.drop = self.CC[1] - self.Y0; self.rho0 = self.R0S - self.P / 2; self.bq = self.P / (4 * math.pi)
        th = np.linspace(0, self.TH, 40000); r = self.road(th); x = self.CC[0] + r * np.cos(th); y = self.CC[1] + r * np.sin(th)
        arc = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
        sa = np.arange(self.SW / 2, arc[-1] - self.SW / 3, self.SW); self.sth = np.interp(sa, arc, th)      # шипы через 34 px
        self.alive_s = np.ones(len(self.sth), bool); self.sbt = np.full(len(self.sth), -9.0)
        self.psi_hit = 7.45 * math.pi; self.Lhit = self.L(self.psi_hit)
        self.att = 0; self.state = "wait"; self.t_launch = 0.15; self.t_dead = None; self.t_regrow = -9.0; self.ver = 0
        self.s = -self.drop; self.v = 0.0; self.smax = self.s; self.side = 1; self.rv = None; self.vd = 0.0
        self.trail = []; self.deb = []; self.ghost = None; self.burst_b = None; self.t_burst = None; self.bpos = np.array([self.XD, self.Y0])
        self.maxp = []; self.lt = 0.0; self.rgw = np.zeros(len(self.sth), bool); self.cache = (None, None); self.sprites = None
    def L(self, psi): return self.rho0 * psi - self.bq * psi * psi
    def psi_of(self, s):
        s = min(s, self.L(self.rho0 / (2 * self.bq)) - 1); return (self.rho0 - math.sqrt(self.rho0 ** 2 - 4 * self.bq * s)) / (2 * self.bq)
    def prog(self): return float(np.clip((self.s + self.drop) / (self.Lhit + self.drop), 0, 1))
    def contact(self, psi):
        """Радиусы центра шара у внешней стенки (на шипах) и у внутренней (или у солнца на последнем витке)."""
        j = int(np.clip(np.searchsorted(self.sth, psi), 0, len(self.sth) - 1)); spk = self.alive_s[j] or self.alive_s[max(0, j - 1)]
        ro = self.road(psi) - 5 - self.RB - (self.SH * 0.5 if spk else 2.0)
        ri = self.road(psi + 2 * math.pi) + 5 + self.RB + 1 if psi + 2 * math.pi <= self.TH else self.RS + self.RB
        return ro, ri
    def sub(self, dt):
        t = self.t
        if self.state == "wait":
            if self.t_dead is not None and t >= self.t_dead + 1.25 and self.t_regrow < self.t_dead:
                self.rgw = ~self.alive_s; self.t_regrow = t; self.alive_s[:] = True; self.ver += 1; self.ev("chime")
            if t >= self.t_launch:
                self.state = "run"; self.s = -self.drop; self.v = self.V0[self.att]; self.smax = self.s; self.rv = None; self.trail = []; self.ev("drop", 3 + self.att)
            return
        if self.state != "run": return
        s0 = self.s
        if self.s < 0: a = self.G; psi = None
        else:
            psi = self.psi_of(self.s); rho = self.rho0 - self.P / (2 * math.pi) * psi; rp = -self.P / (2 * math.pi)
            tx, ty = rp * math.cos(psi) - rho * math.sin(psi), rp * math.sin(psi) + rho * math.cos(psi); nn = math.hypot(tx, ty)
            a = self.G * ty / nn; N = self.v * self.v / rho + self.G * math.sin(psi)
            if self.side > 0 and N < -60: self.side = -1
            elif self.side < 0 and N > 60: self.side = 1
        self.v += a * dt; self.v *= math.exp(-self.CF * dt); self.s += self.v * dt
        if self.s >= 0 and s0 >= 0:                                              # шипы, пересечённые за шаг
            p0, p1 = self.psi_of(s0), self.psi_of(self.s); lo, hi = min(p0, p1), max(p0, p1)
            i0, i1 = np.searchsorted(self.sth, lo), np.searchsorted(self.sth, hi)
            for j in (range(i0, i1) if p1 >= p0 else range(i1 - 1, i0 - 1, -1)):
                self.ev("hit")
                if self.side > 0 and self.alive_s[j]:
                    if self.v * self.v > self.K * self.KMIN:
                        self.alive_s[j] = False; self.sbt[j] = t; self.ver += 1; self.shards(j, t)
                        self.v = math.copysign(math.sqrt(max(0.0, self.v * self.v - self.K)), self.v)
                    else: self.v = -0.3 * self.v; self.s = s0; break
        self.smax = max(self.smax, self.s)
        if self.s >= 0:
            psi = self.psi_of(self.s); ro, ri = self.contact(psi); tgt = ro if self.side > 0 else ri
            self.rv = tgt if self.rv is None else self.rv + (tgt - self.rv) * min(1.0, dt / 0.06)
            self.bpos = self.CC + self.rv * np.array([math.cos(psi), math.sin(psi)])
            if (psi > 6 * math.pi and self.rv <= self.RS + self.RB + 2) or psi >= self.psi_hit: self.hit_center(t); return
        else: self.bpos = np.array([self.XD, self.CC[1] + self.s])
        if self.v < 0 and self.smax - self.s > self.DBACK: self.die(t)
    def die(self, t):
        self.state = "wait"; self.t_dead = t; self.ghost = (self.bpos.copy(), t, self.v); self.maxp.append(self.smax)
        self.att = min(self.att + 1, len(self.V0) - 1); self.t_launch = t + 1.75; self.ev("drop", 0)
    def hit_center(self, t):
        self.state = "done"; self.t_burst = t; self.burst_c = self.CC.copy(); self.end = t + 1.3; self.ev("boom"); self.maxp.append(self.smax)
        a = self.rng.uniform(0, 2 * math.pi, 100); sp = self.rng.uniform(380, 1100, 100)
        self.burst_b = (np.c_[np.cos(a), np.sin(a)] * (self.RS * 0.6), np.c_[np.cos(a), np.sin(a)] * sp[:, None])
    def shards(self, j, t):
        th = self.sth[j]; r = self.road(th) - 5 - self.SH * 0.5; p = self.CC + r * np.array([math.cos(th), math.sin(th)])
        tv = np.array([-math.sin(th), math.cos(th)]) * math.copysign(1, self.v)
        for _ in range(4):
            vel = tv * abs(self.v) * self.rng.uniform(0.15, 0.5) + self.rng.normal(0, 160, 2)
            self.deb.append((p[0], p[1], vel[0], vel[1], self.rng.uniform(0, 6.28), self.rng.normal(0, 9), t, self.rng.uniform(5, 11), int(self.rng.integers(0, 3))))
        if len(self.deb) > 500: self.deb = self.deb[-500:]
    def frame(self, t):
        if self.state == "run": self.vd = abs(self.v)
        else: self.vd *= math.exp(-(1 / 60) / 0.09)
        self.trail = (self.trail + [self.bpos.copy()])[-14:] if self.state == "run" else self.trail[1:]
    def value(self): return self.att + 1

    # ---------- рисование ----------
    def _spike_geom(self, j):
        th = self.sth[j]; er = np.array([math.cos(th), math.sin(th)]); tv = np.array([-math.sin(th), math.cos(th)])
        b = self.CC + (self.road(th) - 4.5) * er; return b - tv * self.SW / 2, b - er * self.SH, b + tv * self.SW / 2, b, tv
    def _make_sprites(self):
        """Каждый шип — заранее отрисованный спрайт (сглаживание ×3, неоновое свечение), обычный и белый (вспышка отрастания)."""
        out = []; Lg = np.array([-0.55, -0.83]); S3 = 3
        for j in range(len(self.sth)):
            bl, tp, br, b, tv = self._spike_geom(j); pts = np.array([bl, tp, br, b]); x0, y0 = np.floor(pts.min(0)) - 9; x1, y1 = np.ceil(pts.max(0)) + 9
            wdt, hgt = int(x1 - x0), int(y1 - y0); sp = []
            for white in (False, True):
                im = Image.new("RGBA", (wdt * S3, hgt * S3), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
                P_ = lambda p: (float((p[0] - x0) * S3), float((p[1] - y0) * S3))
                lit = float(np.dot(-tv, Lg)) > 0
                c1, c2 = ((176, 78, 198), (86, 32, 110)) if lit else ((86, 32, 110), (176, 78, 198))
                if white: c1, c2 = (236, 226, 244), (196, 186, 210)
                d.polygon([P_(bl), P_(tp), P_(b)], fill=c1 + (255,)); d.polygon([P_(b), P_(tp), P_(br)], fill=c2 + (255,))
                oc = (246, 104, 232, 255) if not white else (255, 255, 255, 255)
                d.line([P_(bl), P_(tp), P_(br)], fill=oc, width=2 * S3, joint="curve"); d.line([P_(b), P_(tp)], fill=(214, 132, 236, 200) if not white else (255, 255, 255, 220), width=S3)
                im = im.resize((wdt, hgt), Image.LANCZOS)
                gl = Image.new("RGBA", (wdt, hgt), (0, 0, 0, 0)); ImageDraw.Draw(gl).line([(bl[0] - x0, bl[1] - y0), (tp[0] - x0, tp[1] - y0), (br[0] - x0, br[1] - y0)], fill=(238, 70, 220, 170), width=4)
                gl = gl.filter(ImageFilter.GaussianBlur(3.5)); gl.alpha_composite(im); sp.append(gl)
            out.append((sp[0], sp[1], int(x0), int(y0)))
        return out
    def _road_layer(self):
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        th = np.linspace(-0.02, self.TH + 0.02, 5000); r = self.road(th); er = np.c_[np.cos(th), np.sin(th)]; P0 = self.CC + r[:, None] * er
        lines = [[tuple(p) for p in (self.CC + (r + o)[:, None] * er)] for o in (-4.5, 4.5)]
        dg = ImageDraw.Draw(g)
        for ln in lines: dg.line(ln, fill=(50, 200, 255, 210), width=5)
        g = g.filter(ImageFilter.GaussianBlur(6)); L.alpha_composite(g); L.alpha_composite(g)
        d = ImageDraw.Draw(L)
        for ln in lines: d.line(ln, fill=(104, 228, 255, 255), width=2)
        arc = np.r_[0, np.cumsum(np.hypot(*np.diff(P0, axis=0).T))]; on = (arc // 7.5).astype(int) % 2 == 0
        k = 0
        while k < len(P0) - 1:
            if on[k]:
                j = k
                while j < len(P0) - 1 and on[j]: j += 1
                d.line([tuple(p) for p in P0[k:j + 1]], fill=(255, 198, 76, 235), width=2); k = j
            k += 1
        for p in (P0[0], P0[-1]): d.ellipse((p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6), outline=(104, 228, 255, 255), width=2)
        return L
    def _static(self):
        if self.sprites is None: self.sprites = self._make_sprites(); self.road_l = self._road_layer()
        if self.cache[0] != self.ver:
            L = self.road_l.copy()
            for j in np.nonzero(self.alive_s & ~self.rgw)[0]: sp = self.sprites[j]; L.alpha_composite(sp[0], (sp[2], sp[3]))
            self.cache = (self.ver, L)
        return self.cache[1]
    def draw(self, im, d, t, hist):
        im.alpha_composite(self._static())
        if self.rgw.any():                                                   # шипы отрастают волной от края к центру со вспышкой
            n = len(self.sth); done_all = True
            for j in np.nonzero(self.rgw)[0]:
                u = (t - self.t_regrow - 0.45 * j / n) / 0.32
                if u <= 0: done_all = False; continue
                sp = self.sprites[j]
                if u >= 1: continue
                done_all = False
                a_ = sp[0].copy(); a_.putalpha(a_.getchannel("A").point(lambda v, k=u: int(v * k))); im.alpha_composite(a_, (sp[2], sp[3]))
                b_ = sp[1].copy(); b_.putalpha(b_.getchannel("A").point(lambda v, k=1 - u: int(v * k))); im.alpha_composite(b_, (sp[2], sp[3]))
            if done_all: self.rgw[:] = False; self.ver += 1; im.alpha_composite(self._static()) if False else None
        d = ImageDraw.Draw(im, "RGBA")
        keep = []
        for (x, y, vx, vy, a0, om, t0, sz, kc) in self.deb:                 # осколки шипов
            dt_ = t - t0
            if dt_ < 0 or dt_ > 0.9: continue
            keep.append((x, y, vx, vy, a0, om, t0, sz, kc)); fx = x + vx * dt_; fy = y + vy * dt_ + 450 * dt_ * dt_; an = a0 + om * dt_; al = int(255 * (1 - dt_ / 0.9))
            col = [(246, 104, 232), (170, 74, 196), (255, 170, 240)][kc]
            if kc == 2: d.line((fx - sz * math.cos(an), fy - sz * math.sin(an), fx + sz * math.cos(an), fy + sz * math.sin(an)), fill=col + (al,), width=2)
            else: d.polygon([(fx + sz * math.cos(an + k * 2.094), fy + sz * math.sin(an + k * 2.094)) for k in range(3)], fill=col + (al,))
        self.deb = keep
        c = self.CC                                                          # солнце ×100 в центре
        if self.t_burst is None or t - self.t_burst < 0.16:
            sc = 1.0 if self.t_burst is None else 1 + 2.5 * (t - self.t_burst)
            d.ellipse((c[0] - 64 * sc, c[1] - 64 * sc, c[0] + 64 * sc, c[1] + 64 * sc), fill=(52, 14, 32, 255))
            dd = int(100 * sc); im.alpha_composite(sun_sprite(dd, 1), (int(c[0] - dd / 2), int(c[1] - dd / 2))); d = ImageDraw.Draw(im, "RGBA")
            f = ImageFont.truetype(F_BOLD, int(25 * sc)); s_ = "x100"; d.text((c[0] - d.textlength(s_, font=f) / 2, c[1] - 30 * sc), s_, font=f, fill=(255, 255, 255, 255))
        if len(self.trail) > 2 and self.state == "run":                     # розовый шлейф-комета
            pts = self.trail; n = len(pts)
            for k in range(1, n):
                w_ = 2 + 12 * k / n; al = int(30 + 170 * k / n)
                d.line((pts[k - 1][0], pts[k - 1][1], pts[k][0], pts[k][1]), fill=(255, 84, 176, al), width=int(w_))
        if self.state == "run":
            sp = sun_sprite(int(2 * self.RB), 0); im.alpha_composite(sp, (int(self.bpos[0] - self.RB), int(self.bpos[1] - self.RB)))
        if self.ghost is not None and t - self.ghost[1] < 0.9:              # не вытянул — серый «призрак» и глитч-полоски
            (gx, gy), tg, _ = self.ghost; u = (t - tg) / 0.9
            if u < 0.6:
                sp = sun_sprite(int(2 * self.RB), 3).copy(); sp.putalpha(sp.getchannel("A").point(lambda v, k=1 - u / 0.6: int(v * k)))
                im.alpha_composite(sp, (int(gx - self.RB), int(gy - self.RB + 30 * u)))
            d = ImageDraw.Draw(im, "RGBA"); rg = np.random.default_rng(int(t * 60))
            for col in ((255, 70, 170), (70, 220, 255), (240, 240, 255)):
                yy = gy + rg.uniform(-22, 22); xx = gx + rg.uniform(-30, 10); ln = rg.uniform(30, 70)
                d.line((xx, yy, xx + ln, yy), fill=col + (int(220 * (1 - u)),), width=3)
        d = ImageDraw.Draw(im, "RGBA"); X, Y = self.XD, self.Y0                     # треугольник-пусковая
        tri = lambda R_, a_: [(X + R_ * math.cos(a_ + k * 2.0944), Y + 6 + R_ * math.sin(a_ + k * 2.0944)) for k in range(3)]
        d.polygon(tri(40, -math.pi / 2), outline=(238, 76, 196, 255), width=3)
        d.polygon(tri(28, -math.pi / 2 + t * 0.9), outline=(92, 220, 255, 230), width=2)
        if self.state == "wait" and (self.t_dead is None or t >= self.t_dead + 1.25):
            sp = sun_sprite(28, 0); im.alpha_composite(sp, (int(X - 14), int(Y - 8)))
        d = ImageDraw.Draw(im, "RGBA"); xc = 1662                                   # скорость, полоса прогресса, попытки
        f = ImageFont.truetype(F_BOLD, 46); s_ = f"{int(round(self.vd / 10.0)) * 10:,} px/s"; d.text((xc - d.textlength(s_, font=f) / 2, 588), s_, font=f, fill=(255, 255, 255, 255))
        x0, x1, yb = 1452, 1872, 652; p = self.prog() if self.state != "done" else 1.0
        d.line((x0, yb, x1, yb), fill=(56, 56, 64, 255), width=6); xe = x0 + (x1 - x0) * p
        for k in range(int(x0), int(xe), 3):
            u = (k - x0) / (x1 - x0); c0 = np.array([236, 96, 206]) if u < 0.5 else np.array([190, 162, 240]); c1_ = np.array([190, 162, 240]) if u < 0.5 else np.array([96, 214, 255])
            cc = c0 + (c1_ - c0) * ((u % 0.5) / 0.5); d.line((k, yb, min(k + 3, xe), yb), fill=tuple(int(v) for v in cc) + (255,), width=6)
        sp = sun_sprite(24, 0); im.alpha_composite(sp, (int(xe - 12), int(yb - 12))); d = ImageDraw.Draw(im, "RGBA")
        f = ImageFont.truetype(F_BOLD, 17); s_ = f"PROGRESS {int(round(p * 100))}%"; d.text((xc - d.textlength(s_, font=f) / 2, 668), s_, font=f, fill=(232, 232, 240, 255))
        for i in range(4):
            cx_ = xc + (i - 1.5) * 20; cy_ = 704
            if i < self.att or (self.state == "done" and i < 3): d.ellipse((cx_ - 4, cy_ - 4, cx_ + 4, cy_ + 4), fill=(236, 96, 206, 255))
            elif i == self.att: d.ellipse((cx_ - 4, cy_ - 4, cx_ + 4, cy_ + 4), fill=(255, 255, 255, 255))
            else: d.ellipse((cx_ - 4, cy_ - 4, cx_ + 4, cy_ + 4), outline=(120, 120, 130, 255), width=2)
        if self.burst_b is not None:                                         # ×100: сто шариков-солнышек разлетаются кольцом
            dt_ = t - self.t_burst; p0, v0 = self.burst_b; pos = c + p0 + v0 * dt_ + np.array([0, 260.0]) * dt_ * dt_
            sp = sun_sprite(18, 2)
            for q in pos: im.alpha_composite(sp, (int(q[0] - 9), int(q[1] - 9)))
            d = ImageDraw.Draw(im, "RGBA"); rg = np.random.default_rng(5)
            for k in range(48):
                a_ = rg.uniform(0, 6.283); sv = rg.uniform(300, 900); q = c + np.array([math.cos(a_), math.sin(a_)]) * sv * dt_ + np.array([0, 300.0]) * dt_ * dt_
                al = int(255 * max(0, 1 - dt_ / 1.1)); cl = [(255, 196, 60), (255, 120, 60), (255, 90, 170)][k % 3]
                d.rectangle((q[0] - 3, q[1] - 7, q[0] + 3, q[1] + 7), fill=cl + (al,))


S.SIMS["s2spiral"] = SpiralSim


# =============== «The GOLD pipe blows out 2 balls / How many can the organ JUGGLE?» (B62–B82) ===============
class OrganSim(PBase):
    """Копия S2DS B62–B82 (замер по кадрам 0.1 с): орган из 13 металлических труб (выше к центру, центральная — золотая)
    на ступенчатом тёмном корпусе; шар падает в трубу, та вспыхивает его цветом и выдувает его обратно вверх (дуга ~2 с,
    прицел в другую трубу); золотая труба выдувает ДВА шара («+1»); рост как у образца 5 → 8 → 13 → 19 → 28 за 19 с;
    в конце один шар пролетает мимо органа — счётчик краснеет, конец. Наше: моти-мордочки на шарах, своя мелодия."""
    q = [["The ", ("GOLD", "y"), " pipe blows out 2 balls"], ["How many can the organ ", ("JUGGLE", "c"), "?"]]
    tune = "wishxmas"; hud = False; note_gap = 0.075; wm_xy = (960, 982); tmax = 50.0
    NP = 13; PIT = 71.0; PW = 56.0; RB = 12.0; G = 1000.0; BOT = 968.0
    TT = [0, 1.2, 3.5, 5.8, 7.6, 9.6, 12.1, 14.6, 17.6, 19.6, 20.6, 21.6, 22.1, 24.0, 26.0, 28.0, 30.0]
    NN = [1, 2, 4, 8, 9, 11, 13, 15, 19, 21, 24, 26, 28, 31, 35, 39, 44]
    COLS = [(255, 84, 170), (196, 96, 255), (255, 206, 64), (84, 140, 255), (255, 128, 206), (110, 214, 255)]
    def setup(self):
        k = np.arange(self.NP); self.px = 960.0 + (k - 6) * self.PIT; self.top = 573.0 + 29.5 * np.abs(k - 6)
        self.p = np.zeros((0, 2)); self.v = np.zeros((0, 2)); self.st = np.zeros(0, int); self.pk = np.zeros(0, int); self.tin = np.zeros(0)
        self.col = np.zeros(0, int); self.tgt = np.zeros(0, int); self.trails = []
        self.glow = np.full(self.NP, -9.0); self.gcol = np.zeros(self.NP, int); self.air = []; self.plus = []; self.drop_t = None; self.dropping = False
        self.addball(np.array([960.0, -30.0]), np.array([0.0, 300.0]), 0, 6); self.layer = None
    def addball(self, p, v, c, tg):
        self.p = np.r_[self.p, [p]]; self.v = np.r_[self.v, [v]]; self.st = np.r_[self.st, 0]; self.pk = np.r_[self.pk, -1]; self.tin = np.r_[self.tin, 0.0]
        self.col = np.r_[self.col, c]; self.tgt = np.r_[self.tgt, tg]; self.trails.append([])
    def target(self, t): return float(np.interp(t, self.TT, self.NN))
    def aim(self, i, k, t, gold_ok):
        """Новая цель для шара i из трубы k: золото — только когда счётчик отстаёт от кривой образца."""
        n = len(self.p); ng = int(np.sum((self.tgt == 6) & (self.st == 0))) - int(self.tgt[i] == 6 and self.st[i] == 0)
        want = self.target(t + 2.2) - n - ng > 0.3
        if self.drop_t is None and t > self.TT[-1] and n >= self.NN[-1] and not self.dropping:
            self.dropping = True; j = None
        elif gold_ok and want and self.rng.random() < 0.85: j = 6
        else:
            cand = [j for j in range(self.NP) if j != k and j != 6 and abs(j - k) <= 5]; j = int(self.rng.choice(cand))
        vy = -self.rng.uniform(900.0, 1010.0); y0 = self.top[k] - 6
        tx, ty = (self.px[j], self.top[j]) if j is not None else (self.px[-1] + 150.0, self.top[-1])
        T = (-vy + math.sqrt(vy * vy + 2 * self.G * (ty - y0))) / self.G
        self.p[i] = (self.px[k], y0); self.v[i] = ((tx - self.px[k]) / T + self.rng.normal(0, 5), vy); self.st[i] = 0; self.tgt[i] = -1 if j is None else j
    def sub(self, dt):
        t = self.t; fl = self.st == 0
        self.v[fl, 1] += self.G * dt; self.p[fl] += self.v[fl] * dt
        for i in np.nonzero(fl)[0]:
            x, y = self.p[i]; vx, vy = self.v[i]
            if vy > 0:
                k = int(np.argmin(np.abs(self.px - x)))
                if abs(x - self.px[k]) < self.PW / 2 and y - vy * dt <= self.top[k] < y:          # влетел в трубу
                    self.st[i] = 1; self.pk[i] = k; self.tin[i] = t; self.glow[k] = t; self.gcol[k] = self.col[i]; continue
            for k in range(self.NP):                                                            # бока и края труб
                dx = x - self.px[k]
                if abs(dx) < self.PW / 2 + self.RB and y > self.top[k] - self.RB * 0.3 and not (abs(dx) < self.PW / 2 and y < self.top[k] + 4):
                    if y < self.top[k] + self.RB and abs(dx) >= self.PW / 2 - 2: self.v[i, 1] = -abs(vy) * 0.45
                    s_ = 1 if dx > 0 else -1; self.p[i, 0] = self.px[k] + s_ * (self.PW / 2 + self.RB); self.v[i, 0] = s_ * max(abs(vx) * 0.6, 60.0)
            if y > 1150 and self.drop_t is None: self.drop_t = t; self.end = t + 1.1; self.ev("drop", 0); self.st[i] = 2
        for i in np.nonzero(self.st == 1)[0]:                                                   # выдув через 0.32 с
            if t - self.tin[i] >= 0.32:
                k = int(self.pk[i]); self.aim(i, k, t, True); self.air.append((k, t)); self.glow[k] = t; self.ev("hit")
                if k == 6 and self.drop_t is None:                                                  # золотая труба: +1 шар
                    c = int(self.rng.integers(0, len(self.COLS))); self.addball(self.p[i].copy(), self.v[i].copy(), c, -1)
                    self.aim(len(self.p) - 1, 6, t, True); self.plus.append(t)
    def frame(self, t):
        for i in range(len(self.p)):
            tr = self.trails[i]
            if self.st[i] == 0: tr.append(self.p[i].copy()); del tr[:-9]
            else: tr.clear()
    def value(self): return len(self.p)
    def _layer(self):
        S2 = 2; L = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(L); hw = self.PIT / 2
        poly = [(self.px[0] - hw - 18, self.BOT)]
        for k in range(self.NP): ct = self.top[k] - 26; poly += [(self.px[k] - hw, ct), (self.px[k] + hw, ct)]
        poly += [(self.px[-1] + hw + 18, self.BOT)]; poly2 = [poly[0]] + [poly[1]] + poly[1:-1] + [poly[-2]] + [poly[-1]]
        d.polygon([(x * S2, y * S2) for x, y in poly], fill=(30, 18, 11, 255), outline=(126, 86, 46, 255), width=2 * S2)
        for k in range(self.NP):
            x0, x1, yt = self.px[k] - self.PW / 2, self.px[k] + self.PW / 2, self.top[k]; gold = k == 6
            xs = np.linspace(-1, 1, int(self.PW * S2)); lum = 0.42 + 0.58 * np.exp(-((xs + 0.32) / 0.42) ** 2) - 0.18 * np.abs(xs) ** 3
            base = np.array([255, 205, 96.]) if gold else np.array([228, 230, 238.])
            colr = (np.clip(lum, 0.15, 1.05)[:, None] * base).clip(0, 255).astype(np.uint8)
            hgt = int((self.BOT - yt) * S2); body = np.repeat(colr[None, :, :], hgt, axis=0); a = np.full((hgt, len(xs), 1), 255, np.uint8)
            L.alpha_composite(Image.fromarray(np.concatenate([body, a], 2), "RGBA"), (int(x0 * S2), int(yt * S2)))
            d = ImageDraw.Draw(L); eh = 7
            d.ellipse((x0 * S2, (yt - eh) * S2, x1 * S2, (yt + eh) * S2), fill=(22, 20, 26, 255), outline=(250, 250, 255, 255), width=2 * S2)
            my = self.BOT - 46; mw = self.PW * 0.26                                                # «рот» трубы
            xk = self.px[k]; d.polygon([((xk - mw) * S2, (my + 20) * S2), ((xk - mw) * S2, (my + 6) * S2), (xk * S2, (my - 9) * S2), ((xk + mw) * S2, (my + 6) * S2), ((xk + mw) * S2, (my + 20) * S2)], fill=(16, 13, 18, 255))
            d.line(((xk - mw - 2) * S2, (my + 21) * S2, (xk + mw + 2) * S2, (my + 21) * S2), fill=(245, 245, 250, 200) if not gold else (255, 236, 170, 210), width=2 * S2)
        d.rectangle(((self.px[0] - 60) * S2, self.BOT * S2, (self.px[-1] + 60) * S2, (self.BOT + 26) * S2), fill=(72, 40, 20, 255), outline=(140, 94, 50, 255), width=2 * S2)
        f = ImageFont.truetype(S.F_REG, 19 * S2); wm = S.WM; d.text((960 * S2 - d.textlength(wm, font=f) / 2, (self.BOT + 2) * S2), wm, font=f, fill=(168, 124, 80, 255))
        return L.resize((W, H), Image.LANCZOS)
    def draw(self, im, d, t, hist):
        if self.layer is None: self.layer = self._layer()
        im.alpha_composite(self.layer); d = ImageDraw.Draw(im, "RGBA")
        for k in range(self.NP):                                                                # вспышка трубы цветом шара
            u = (t - self.glow[k]) / 0.45
            if 0 <= u < 1:
                c = self.COLS[self.gcol[k]]; al = 1 - u; x0, x1, yt = self.px[k] - self.PW / 2, self.px[k] + self.PW / 2, self.top[k]
                d.rectangle((x0, yt, x1, self.BOT), fill=c + (int(52 * al),))
                for g_, w_ in ((10, 1), (6, 2), (3, 3)): d.rectangle((x0 - g_, yt - g_ * 0.5, x1 + g_, self.BOT), outline=c + (int(60 * al * w_ / 3 + 20 * al),), width=2)
                d.rectangle((x0, yt, x1, self.BOT), outline=c + (int(255 * al),), width=3)
        keep = []
        for (k, t0) in self.air:                                                                  # струи воздуха и кольцо на срезе
            u = (t - t0) / 0.45
            if not 0 <= u < 1: continue
            keep.append((k, t0)); rg = np.random.default_rng(int(t0 * 1000) % 100000); yt = self.top[k]
            for _ in range(5):
                xx = self.px[k] + rg.uniform(-18, 18); ln = rg.uniform(40, 110) * (0.5 + u)
                d.line((xx, yt - 10 - u * 40, xx, yt - 10 - u * 40 - ln), fill=(255, 255, 255, int(150 * (1 - u))), width=1)
            ew = self.PW / 2 + 22 * u; d.ellipse((self.px[k] - ew, yt - 8 - 6 * u, self.px[k] + ew, yt + 8 + 6 * u), outline=(255, 244, 200, int(200 * (1 - u))), width=2)
        self.air = keep
        for i in range(len(self.p)):                                                              # шлейфы-кометы и шары
            if self.st[i] != 0: continue
            tr = self.trails[i]; c = self.COLS[self.col[i]]
            for k in range(1, len(tr)):
                d.line((tr[k - 1][0], tr[k - 1][1], tr[k][0], tr[k][1]), fill=c + (int(40 + 180 * k / len(tr)),), width=max(1, int(2 + 14 * k / len(tr))))
        for i in range(len(self.p)):
            if self.st[i] != 0: continue
            sp = pebble_sprite(int(round(colorsys.rgb_to_hsv(*[v / 255 for v in self.COLS[self.col[i]]])[0] * 64)) % 64, 24, 0.13, 1.0, True)
            im.alpha_composite(sp, (int(self.p[i, 0] - 12), int(self.p[i, 1] - 12)))
        d = ImageDraw.Draw(im, "RGBA")
        for t0 in self.plus:                                                                      # «+1» над золотой трубой
            u = (t - t0) / 0.7
            if 0 <= u < 1:
                f = ImageFont.truetype(F_BOLD, 30); d.text((960 - 16, self.top[6] - 70 - 50 * u), "+1", font=f, fill=(255, 210, 80, int(255 * (1 - u))))
        S.draw_hud(d, len(self.p), "Balls", getattr(self, "hud_xy", (255, 640)), 50,
                   (255, 64, 64, 255) if self.drop_t is not None else (255, 255, 255, 255))


S.SIMS["s2organ"] = OrganSim
