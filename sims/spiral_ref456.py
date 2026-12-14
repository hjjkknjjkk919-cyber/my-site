"""Спираль 1-в-1 по референсу: спиральный коридор с плитками заката, белая спиральная линия,
шар пробивает плитки (осколки-иголки), каждый раунд стартует быстрее, ядро с черепом взрывается."""
import math
import numpy as np
from PIL import ImageDraw
from engine import CX, CY
from rules import Rule, RULES
from refrules import HookWorld

PAL = [(247, 181, 58), (245, 140, 55), (251, 88, 91), (236, 60, 140), (205, 55, 175), (137, 43, 217)]


def pcol(u):
    """Пинг-понг по закатной палитре (жёлтый → оранжевый → коралл → розовый → фиолетовый → обратно)."""
    n = len(PAL) - 1; x = (u % 2.0); x = x if x <= 1 else 2 - x; x *= n; i = min(n - 1, int(x)); f = x - i
    a, b = PAL[i], PAL[i + 1]; return tuple(int(a[k] + (b[k] - a[k]) * f) for k in range(3))


class SpiralRef(Rule):
    key = "spiral"; hud = "initial velocity"; static_bowl = False
    RO, RI, PITCH, NPT = 430, 62, 98, 104             # внешний радиус линии, ядро, шаг витка, плиток на виток
    q = [["Every round the"], ["ball goes"], [("FURTHER", 1)]]
    def make_world(self, rng): return HookWorld(rng, self, v0=0, normalize=False, no_pairs=True)
    def setup(self, w):
        self.b = self.PITCH / (2 * math.pi); self.TH = (self.RO - self.RI) / self.b      # линия: r = RO - b·θ
        self.THT = self.TH - 2 * math.pi                                                 # коридор с плитками
        self.NT = int(self.THT / (2 * math.pi) * self.NPT); self.dth = self.THT / self.NT
        th = np.linspace(0, self.THT, 3000); r = self.RO - self.b * th - self.PITCH / 2
        self.S = np.r_[0, np.cumsum(r[:-1] * (th[1] - th[0]))]; self.th_tab = th; self.L = self.S[-1]
        self.tile_s = np.interp(np.arange(self.NT + 1) * self.dth, th, self.S)
        self.A = 650.0; self.fr = [0.17, 0.33, 0.5, 0.68, 0.85, 1.0]
        self.v0s = [math.sqrt(2 * self.A * f * (self.L + 60) * 1.01) for f in self.fr]
        self.k = 0; self.state = "run"; self.s = -40.0; self.v = self.v0s[0]; self.tst = 0.0
        self.hp = np.ones(self.NT, bool); self.front = 0; self.shards = []; self.core_t = None; self.hist = []
        self.refill_t = None; self.dash = None; w.add(np.array([CX, CY], float), [0, 0], 1, 0)
    def substep(self, w, dt): pass
    def walls(self, w): pass
    def P(self, th, off=0.0):
        r = self.RO - self.b * th - self.PITCH / 2 + off; return CX + r * np.cos(th), CY + r * np.sin(th)
    def th_of(self, s): return float(np.interp(s, self.S, self.th_tab)) if s >= 0 else s / (self.RO - self.PITCH / 2)
    def tile_col(self, k): return pcol(k / self.NPT * 0.9 + 0.15)
    def update(self, w, dt):
        t = w.t
        if self.state == "run":
            self.v = max(0.0, self.v - self.A * dt); self.s += self.v * dt
            while self.front < self.NT and self.s + 22 >= self.tile_s[self.front]:
                k = self.front; self.hp[k] = False; self.front += 1; w.ev("tile", k)
                x, y = self.P((k + 0.5) * self.dth); col = self.tile_col(k)
                for _ in range(3):
                    a = w.rng.uniform(0, 2 * math.pi); sp = w.rng.uniform(120, 420)
                    self.shards.append([x, y, sp * math.cos(a), sp * math.sin(a) - 120, w.rng.uniform(0, 6.3), w.rng.uniform(-9, 9), col, t])
            if self.front >= self.NT and self.core_t is None:
                self.core_t = t; self.state = "boom"; w.ev("boom", 1); self.explode(w)
            elif self.v <= 0: self.state = "stop"; self.tst = t
        elif self.state == "stop" and t - self.tst > 0.7:
            self.k += 1; self.state = "refill"; self.refill_t = t; w.ev("refill", 1)
        elif self.state == "refill" and t - self.refill_t > 0.45:
            self.hp[:] = True; self.front = 0; self.s = -40.0; self.v = self.v0s[min(self.k, 5)]; self.state = "run"; self.hist = []
        g = 900 * dt; keep = []
        for sh in self.shards:
            sh[0] += sh[2] * dt; sh[1] += sh[3] * dt; sh[3] += g; sh[4] += sh[5] * dt
            if t - sh[7] < 1.3: keep.append(sh)
        self.shards = keep[-900:]
        if self.dash is not None:
            self.dash[:, 0:2] += self.dash[:, 2:4] * dt; self.dash[:, 4] += self.dash[:, 5] * dt
    def explode(self, w):
        th = np.arange(0, self.TH, 0.11); r = self.RO - self.b * th; seg = []
        for a in th:
            rr = self.RO - self.b * a; x, y = CX + rr * math.cos(a), CY + rr * math.sin(a); sp = w.rng.uniform(300, 900) * (0.4 + rr / self.RO)
            seg.append([x, y, sp * math.cos(a), sp * math.sin(a), a + math.pi / 2, w.rng.uniform(-5, 5), min(34, rr * 0.11)])
        self.dash = np.array(seg)
    def value(self, w): return f"{self.v0s[min(self.k, 5)] / 60:.2f} px/f"
    def milestone(self, w): return self.k >= 2
    def done(self, w): return self.core_t is not None
    def draw_under(self, im, d, w):
        t = w.t; boom = self.core_t is not None; kb = t - self.core_t if boom else 0
        if not boom:
            vis = self.hp.copy()
            if self.state == "refill":                         # плитки вырастают от ядра наружу
                f = (t - self.refill_t) / 0.45; vis = np.arange(self.NT) >= int(self.NT * (1 - f))
            for k in np.where(vis)[0]:
                ths = np.linspace(k * self.dth, (k + 1) * self.dth, 3); h = self.PITCH / 2 - 3
                xo, yo = self.P(ths, h); xi, yi = self.P(ths[::-1], -h)
                poly = list(zip(xo, yo)) + list(zip(xi, yi)); col = self.tile_col(k)
                d.polygon(poly, fill=col + (255,), outline=(70, 20, 40, 255))
            ths = np.linspace(0, self.TH, 1400); r = self.RO - self.b * ths
            pts = list(zip(CX + r * np.cos(ths), CY + r * np.sin(ths))); d.line(pts, fill=(255, 255, 255, 255), width=4, joint="curve")
            d.ellipse((CX - self.RI + 8, CY - self.RI + 8, CX + self.RI - 8, CY + self.RI - 8), fill=(0, 0, 0, 255))
        else:
            for x, y, _, _, a, _, L in self.dash:
                d.line((x - L * math.cos(a), y - L * math.sin(a), x + L * math.cos(a), y + L * math.sin(a)), fill=(255, 255, 255, int(255 * max(0, 1 - kb / 1.4))), width=4)
            for R0_, col, sp in ((40, (150, 60, 225), 620), (30, (230, 30, 40), 460)):
                rr = R0_ + sp * kb; a = int(255 * max(0, 1 - kb / 1.8)); wd = max(2, int(14 - kb * 6))
                d.ellipse((CX - rr, CY - rr, CX + rr, CY + rr), outline=col + (a,), width=wd)
        for x, y, _, _, a, _, col, tb in self.shards:                         # осколки-иголки
            k = (t - tb) / 1.3; L = 11 * (1 - k * 0.4); al = int(255 * (1 - k))
            d.line((x - L * math.cos(a), y - L * math.sin(a), x + L * math.cos(a), y + L * math.sin(a)), fill=col + (al,), width=3)
        if not boom: self.skull(d, t)
    def skull(self, d, t):
        R = 34; d.ellipse((CX - R, CY - R, CX + R, CY + R), fill=(225, 20, 30, 255))
        d.ellipse((CX - 15, CY - 17, CX + 15, CY + 9), fill=(255, 255, 255, 255)); d.rectangle((CX - 9, CY + 2, CX + 9, CY + 15), fill=(255, 255, 255, 255))
        for sx in (-1, 1): d.ellipse((CX + sx * 7 - 5, CY - 9, CX + sx * 7 + 5, CY + 1), fill=(225, 20, 30, 255))
        d.polygon([(CX, CY + 2), (CX - 3, CY + 7), (CX + 3, CY + 7)], fill=(225, 20, 30, 255))
        for x in (-5, 0, 5): d.line((CX + x, CY + 10, CX + x, CY + 15), fill=(225, 20, 30, 255), width=2)
    def draw_balls(self, im, d, w, sprite):
        if self.core_t is not None or self.state == "refill": return
        th = self.th_of(self.s); x, y = self.P(th); col = self.tile_col(max(0, min(self.NT - 1, self.front)))
        self.hist = (self.hist + [(x, y)])[-7:]; R = 25
        for i, (hx, hy) in enumerate(self.hist[:-1]):                      # смаз движения
            f = (i + 1) / len(self.hist); d.ellipse((hx - R, hy - R, hx + R, hy + R), fill=col + (int(70 * f),))
        d.ellipse((x - R, y - R, x + R, y + R), fill=col + (255,))
        d.ellipse((x - R * 0.55, y - R * 0.7, x + R * 0.1, y - R * 0.1), fill=(255, 255, 255, 60))


RULES["spiral456"] = SpiralRef  # архив: спираль по ролику 4:56
