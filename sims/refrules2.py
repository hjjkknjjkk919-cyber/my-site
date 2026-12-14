"""Механики из референса 4:56 (своя графика): шестерёнка растёт до идеальной посадки,
кольцо сжимается с каждым ударом, шар уменьшается и строит клетку."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import CX, CY, R0
from rules import Rule, RULES
from refrules import HookWorld, seg_collide
import neonfx as FX

C = np.array([CX, CY], float)


def gear_poly(cx, cy, r, teeth, rot, depth, inner=False):
    """Контур шестерни: зубья наружу (или внутрь для венца)."""
    pts = []
    for k in range(teeth * 4):
        a = rot + k * 2 * math.pi / (teeth * 4)
        rr = r + (depth if (k % 4) in (1, 2) else 0) * (-1 if inner else 1)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


# --- шестерёнка катится по зубчатому венцу и давит шары; каждый раздавленный делает её больше ---
class Cog(Rule):
    key = "cog"; cap = 1500; R = 8; hud = "crushed"
    q = [["Every ", ("CRUSHED", 1)], ["ball makes the"], ["cog BIGGER…"], ["until it fits."]]
    def make_world(self, rng): return HookWorld(rng, self, v0=0, normalize=False, gravity=lambda t: (0, 900), e_ball=0.6, e_wall=0.75)
    def setup(self, w):
        self.rc = 34.0; self.ang = -math.pi / 2; self.spin = 0.0; self.crushed = 0; self.cd = 0.0
        w.add(C + [60, -120], [260, 0], self.R, 0)
    def cog_c(self):
        d = R0 - 22 - self.rc
        return C + d * np.array([math.cos(self.ang), math.sin(self.ang)])
    def substep(self, w, dt):
        om = 1.15 * (1 - min(1, self.rc / (R0 - 24))) + 0.05
        self.ang += om * dt; self.spin -= om * dt * (R0 - 22) / max(self.rc, 1)
        c = self.cog_c(); dv = w.p - c; dist = np.linalg.norm(dv, axis=1)
        hit = dist < self.rc + 8 + w.r * 0.2
        if hit.any() and self.rc < R0 - 24:
            k = int(hit.sum()); self.crushed += k
            self.rc = min(R0 - 22, math.sqrt(self.rc ** 2 + k * 5)); w.keep(~hit); w.ev("pop", k)
        if self.rc >= R0 - 24:                   # села идеально — оставшиеся шары выдавливает к краю
            dv = w.p - c; dist = np.maximum(np.linalg.norm(dv, axis=1), 1e-6); m = dist < self.rc + 8 + w.r
            if m.any(): w.keep(~m)
    def on_wall(self, w, idx, pts, ns):
        k = min(len(idx), self.cap - w.n)
        if k > 0: w.add(C + w.rng.normal(0, 30, (k, 2)) - [0, 200], w.rand_dir(k) * 300, self.R, w.rng.integers(0, 6, k))
        w.ev("hit", len(idx))
    def value(self, w): return self.crushed
    def milestone(self, w): return self.rc > R0 * 0.5
    def done(self, w): return self.rc >= R0 - 24
    def draw_under(self, im, d, w):
        t = w.t
        ring = gear_poly(CX, CY, R0 - 4, 60, 0.0, 18, inner=True)
        FX.gline(d, ring, t, 4, closed=True)
    def draw_over(self, im, d, w):
        c = self.cog_c(); t = w.t; r = self.rc
        teeth = max(8, int(r / 9)); g = gear_poly(c[0], c[1], r - 10, teeth, self.spin, 16)
        d.polygon(g, fill=FX.gcol(t * FX.SPIN + 0.5) + (70,)); FX.gline(d, g, t, 4, closed=True, c=tuple(c))
        for f, a in ((0.72, 90), (0.45, 140)):
            rr = r * f; d.ellipse((c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr), outline=FX.gcol(t * FX.SPIN + f) + (a,), width=3)
        d.ellipse((c[0] - 12, c[1] - 12, c[0] + 12, c[1] + 12), fill=FX.gcol(t * FX.SPIN) + (255,))


# --- кольцо: каждый удар — кольцо меньше, старое остаётся цветным слоем ---
class RingShrink(Rule):
    key = "ringshrink"; hud = "layers"; static_bowl = False
    q = [["Every hit makes"], ["the ring"], [("SMALLER", 1), "."]]
    def make_world(self, rng): return HookWorld(rng, self, v0=720, R=R0)
    def setup(self, w):
        w.add(C + [80, -60], w.rand_dir(1) * w.v0, 15, 6); self.layers = [R0]; self.pulse = -9.0
    def on_wall(self, w, idx, pts, ns):
        if w.R > 70:
            w.R = max(60, w.R * 0.955); self.layers.append(w.R); self.pulse = w.t
            w.p[0] = C + (w.p[0] - C) * min(1, (w.R - w.r[0] - 1) / max(1, np.linalg.norm(w.p[0] - C)))
        w.ev("hit", len(self.layers))
    def substep(self, w, dt): pass
    def value(self, w): return len(self.layers) - 1
    def milestone(self, w): return len(self.layers) > 20
    def done(self, w): return w.R <= 70
    def draw_under(self, im, d, w):
        t = w.t; n = len(self.layers)
        for k, R in enumerate(self.layers):               # тёплые слои от края к центру
            col = FX.gcol(k / 34 + 0.05)
            d.ellipse((CX - R, CY - R, CX + R, CY + R), fill=col + (255,))
            d.ellipse((CX - R, CY - R, CX + R, CY + R), outline=(0, 0, 0, 60), width=2)
        R = w.R; k = t - self.pulse; s = 1 + 0.05 * math.exp(-k * 5)
        rr = R * s; d.ellipse((CX - rr, CY - rr, CX + rr, CY + rr), fill=(8, 8, 12, 255))
        FX.garc(d, rr, 0, 360, t, 7)
        if k < 0.5:
            q = self.layers[-2] + 140 * k if n > 1 else R0
            d.ellipse((CX - q, CY - q, CX + q, CY + q), outline=(255, 255, 255, int(200 * (1 - k / 0.5))), width=4)
    def draw_balls(self, im, d, w, sprite):
        (x, y), r = w.p[0], w.r[0]
        d.ellipse((x - r * 2, y - r * 2, x + r * 2, y + r * 2), fill=(255, 255, 255, 40))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255))


# --- клетка: каждый удар уменьшает шар и вбивает прут ---
class Cage(Rule):
    key = "cage"; hud = "bars"
    q = [["Every bounce"], [("SHRINKS", 1), " the ball"], ["and builds a"], ["CAGE around it."]]
    def make_world(self, rng): return HookWorld(rng, self, v0=640, no_pairs=True)
    def setup(self, w):
        w.add(C + [40, -30], w.rand_dir(1) * w.v0, 90, 6); self.A = np.zeros((0, 2)); self.B = np.zeros((0, 2)); self.born = []
    def bar(self, w, p):
        if w.t - getattr(self, 'last', -1) < 0.14: return
        self.last = w.t
        u = (C - p) / max(1e-6, np.linalg.norm(C - p)); L = R0 * w.rng.uniform(0.55, 0.88)
        self.A = np.r_[self.A, [p]]; self.B = np.r_[self.B, [p + u * L]]; self.born.append(w.t)
        w.r[0] = max(3.0, w.r[0] * 0.975); w.ev("hit", len(self.born))
    def on_wall(self, w, idx, pts, ns): self.bar(w, pts[0])
    def substep(self, w, dt):
        if not len(self.A): return
        j = seg_collide(w, self.A, self.B, 3, 0)
        if j >= 0:
            a = w.rng.uniform(-0.25, 0.25); v = w.v[0]
            w.v[0] = [v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)]
            q = w.p[0] - C; self.bar(w, C + q / max(1e-6, np.linalg.norm(q)) * R0)
    def value(self, w): return len(self.born)
    def milestone(self, w): return len(self.born) > 40
    def done(self, w): return w.r[0] <= 3.2
    def draw_under(self, im, d, w):
        t = w.t
        for a, b, tb in zip(self.A, self.B, self.born):
            k = min(1, (t - tb) / 0.25); e = a + (b - a) * k; col = FX.acol(a[0], a[1], t)
            d.line((tuple(a), tuple(e)), fill=col + (60,), width=11); d.line((tuple(a), tuple(e)), fill=col + (255,), width=4)
    def draw_balls(self, im, d, w, sprite):
        (x, y), r = w.p[0], w.r[0]
        d.ellipse((x - r * 1.5, y - r * 1.5, x + r * 1.5, y + r * 1.5), fill=(255, 255, 255, 35))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255))


for _c in (Cog, RingShrink, Cage): RULES[_c.key] = _c
