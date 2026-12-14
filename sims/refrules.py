"""Механики из роликов-образцов (неон-формат): световой меч-клонер, вращающиеся лопасти «на 3»,
шар растёт от сфер, эллипс «попадут ли все в одну точку»."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import CX, CY, R0, World
from rules import Rule, RULES, CANDY


class HookWorld(World):
    """Мир, который после каждого подшага зовёт rule.substep (лопасти, эллипс)."""
    def __init__(self, rng, rule, no_pairs=False, **kw):
        super().__init__(rng, **kw); self._rule, self._np = rule, no_pairs
    def _pairs(self, rule):
        if not self._np: super()._pairs(rule)
    def _walls(self, rule):
        if hasattr(rule, "walls"): rule.walls(self)
        else: super()._walls(rule)
    def step(self, rule, dt):
        super().step(rule, dt); rule.substep(self, dt)


def blade_collide(w, segs, omega, bw, e=0.9):
    """segs: [(a, b)] отрезки в мировых координатах; лопасть вращается вокруг центра с omega.
    Возвращает индексы шаров, которых лопасть ударила (с подлётом)."""
    dyn = np.where(~w.static)[0]; hit = np.zeros(len(w.p), bool)
    if not len(dyn): return hit
    for a, b in segs:
        ab = b - a; L2 = ab @ ab
        rel = w.p[dyn] - a; s = np.clip(rel @ ab / L2, 0, 1)
        q = a + s[:, None] * ab; d = w.p[dyn] - q; dist = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
        m = dist < w.r[dyn] + bw
        if not m.any(): continue
        idx = dyn[m]; nrm = d[m] / dist[m][:, None]
        w.p[idx] = q[m] + nrm * (w.r[idx] + bw)[:, None]
        qc = q[m] - w.c; vb = omega * np.c_[-qc[:, 1], qc[:, 0]]
        vr = np.einsum("ij,ij->i", w.v[idx] - vb, nrm); g = vr < 0
        w.v[idx[g]] -= ((1 + e) * vr[g])[:, None] * nrm[g]
        hit[idx[g]] = True
    return hit


def glow_line(im, pts, col, width):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.line(pts, fill=col + (200,), width=width * 3, joint="curve")
    lay = lay.filter(ImageFilter.GaussianBlur(width * 1.4)); g = ImageDraw.Draw(lay)
    g.line(pts, fill=col + (255,), width=width, joint="curve")
    g.line(pts, fill=(255, 235, 235, 255), width=max(2, width // 3), joint="curve")
    im.paste(lay, (0, 0), lay)


# --- световой меч: каждый шар, которого он коснулся, делится на 2 (гравитация) ---
class Saber(Rule):
    key = "saber"; cap = 1800; R = 6.5
    q = [["Every ball the"], [("LIGHTSABER", 1)], ["cuts splits in 2."]]
    def make_world(self, rng):
        return HookWorld(rng, self, v0=0, normalize=False, gravity=lambda t: (0, 900), e_ball=0.85, e_wall=0.9)
    def setup(self, w):
        w.add([CX - 120, CY + 200], [260, -300], self.R, 1); self.cd = np.zeros(1); self.th = -math.pi / 2; self.om = 3.0
    def segs(self, w):
        u = np.array([math.cos(self.th), math.sin(self.th)]); return [(w.c + u * 26, w.c + u * (R0 - 6))]
    def substep(self, w, dt):
        self.th += self.om * dt; self.cd = np.r_[self.cd, np.zeros(len(w.p) - len(self.cd))] - dt
        (a, b), = self.segs(w); ab = b - a; s_ = np.clip((w.p - a) @ ab / (ab @ ab), 0, 1)
        hit = np.linalg.norm(w.p - (a + s_[:, None] * ab), axis=1) < w.r + 8   # меч режет насквозь, не толкает
        new = np.where(hit & (self.cd <= 0))[0][: max(0, self.cap - w.n)]
        if len(new):
            self.cd[new] = 0.6
            kick = np.c_[w.rng.normal(0, 90, len(new)), -w.rng.uniform(150, 380, len(new))]
            w.add(w.p[new] + w.rng.normal(0, 1, (len(new), 2)), w.v[new] + kick, self.R, 1)
            self.cd = np.r_[self.cd, np.full(len(new), 0.6)]; w.ev("slice", len(new))
    def on_wall(self, w, idx, pts, ns): pass
    def milestone(self, w): return w.n >= 300
    def done(self, w): return w.n >= self.cap
    def draw_over(self, im, d, w):
        (a, b), = self.segs(w); glow_line(im, [tuple(a), tuple(b)], (255, 40, 50), 9)
        d.ellipse((CX - 26, CY - 26, CX + 26, CY + 26), fill=(20, 20, 24, 255), outline=(120, 120, 130, 255), width=4)


# --- три изогнутые лопасти: каждый удар — шар делится на 3 ---
class Blades3(Rule):
    key = "blades3"; cap = 1000; R = 8.0; world_kw = {}
    q = [["Every ball the"], ["blades ", ("CRUSH", 1)], ["splits in 3."]]
    def make_world(self, rng): return HookWorld(rng, self, v0=380)
    def setup(self, w):
        w.add([CX + 200, CY + 160], w.rand_dir(1) * w.v0, self.R, 3); self.cd = np.zeros(1); self.th = 0.0; self.om = 1.1
    def polys(self, w):
        out = []
        for k in range(3):
            s = np.linspace(0.08, 0.93, 8); a = self.th + k * 2 * math.pi / 3 + 0.9 * s
            out.append(w.c + (s * R0)[:, None] * np.c_[np.cos(a), np.sin(a)])
        return out
    def substep(self, w, dt):
        self.th += self.om * dt; self.cd = np.r_[self.cd, np.zeros(len(w.p) - len(self.cd))] - dt
        segs = [(P[i], P[i + 1]) for P in self.polys(w) for i in range(len(P) - 1)]
        hit = blade_collide(w, segs, self.om, 6, e=1.0)
        new = np.where(hit & (self.cd <= 0))[0][: max(0, (self.cap - w.n) // 2)]
        if len(new):
            self.cd[new] = 0.5
            for sgn in (-1, 1):
                a = 0.6 * sgn; v = w.v[new]
                vv = np.c_[v[:, 0] * math.cos(a) - v[:, 1] * math.sin(a), v[:, 0] * math.sin(a) + v[:, 1] * math.cos(a)]
                w.add(w.p[new] + w.rng.normal(0, 1, (len(new), 2)), vv, self.R, (w.col[new] + (1 if sgn > 0 else 2)) % 6)
            self.cd = np.r_[self.cd, np.full(2 * len(new), 0.5)]; w.ev("pop", len(new))
    def on_wall(self, w, idx, pts, ns): w.ev("hit", len(idx))
    def milestone(self, w): return w.n >= 200
    def done(self, w): return w.n >= self.cap - 2
    def draw_under(self, im, d, w):
        for P in self.polys(w):
            pts = [tuple(p) for p in P]
            d.line(pts, fill=(150, 150, 160, 255), width=16, joint="curve"); d.line(pts, fill=(235, 235, 240, 255), width=8, joint="curve")
        d.ellipse((CX - 18, CY - 18, CX + 18, CY + 18), fill=(150, 120, 60, 255), outline=(230, 200, 120, 255), width=4)


# --- шар растёт от каждой съеденной сферы ---
class EatGrow(Rule):
    key = "eatgrow"; hud = "radius px"; world_kw = dict(v0=520)
    q = [["The ball ", ("GROWS", 1)], ["every time it"], ["eats an orb."]]
    def setup(self, w):
        w.add([CX + 100, CY - 80], w.rand_dir(1) * w.v0, 14, 0); self.orbs = []; self.k = 0
        for _ in range(18): self.orbs.append(self.new_orb(w))
    def new_orb(self, w):
        for _ in range(200):
            a, rr = w.rng.uniform(0, 2 * math.pi), R0 * math.sqrt(w.rng.uniform(0, 0.85))
            p = w.c + rr * np.array([math.cos(a), math.sin(a)])
            if np.linalg.norm(p - w.p[0]) > w.r[0] + 40: return p
        return w.c.copy()
    def update(self, w, dt):
        keep = []
        for o in self.orbs:
            if np.linalg.norm(o - w.p[0]) < w.r[0] + 9:
                w.r[0] = min(R0 * 0.93, w.r[0] + 5); self.k += 1; w.ev("merge", self.k % 15)

            else: keep.append(o)
        self.orbs = keep
        while len(self.orbs) < min(18, 950 / w.r[0]) and w.r[0] < R0 * 0.9: self.orbs.append(self.new_orb(w))
    def on_wall(self, w, idx, pts, ns):
        a = w.rng.uniform(-0.2, 0.2); v = w.v[0].copy()   # лёгкий разброс — шар не ходит по одной хорде
        w.v[0] = [v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)]; w.ev("hit", 1)
    def value(self, w): return int(w.r[0])
    def milestone(self, w): return w.r[0] >= R0 * 0.45
    def done(self, w): return w.r[0] >= R0 * 0.92
    def draw_under(self, im, d, w):
        for o in self.orbs:
            d.ellipse((o[0] - 11, o[1] - 11, o[0] + 11, o[1] + 11), fill=(255, 50, 60, 70))
            d.ellipse((o[0] - 7, o[1] - 7, o[0] + 7, o[1] + 7), fill=(255, 60, 70, 255))
    def draw_balls(self, im, d, w, sprite):
        (x, y), r = w.p[0], w.r[0]; t = w.t
        for k in range(14, 0, -1):  # радужная спираль-мишень
            rr = r * k / 14; c = CANDY[(k + int(t * 6)) % 6]
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c + (255,))
        d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, 200), width=2)


# --- эллипс: каждый удар добавляет шар из фокуса; все пролетают через второй фокус ---
class Ellipse(Rule):
    """Все шары стартуют из фокуса F1; путь F1→стенка→F2 одинаковый у всех, поэтому рой каждые T
    схлопывается в фокусе. В момент встречи шаров становится вдвое больше."""
    key = "ellipse"; cap = 512; static_bowl = False; A, B = 480, 330
    q = [["balls double"], ["at every meeting."], ["will they ", ("ALL", 1)], ["meet again?"]]
    def make_world(self, rng): return HookWorld(rng, self, no_pairs=True, v0=640)
    def setup(self, w):
        self.f = math.sqrt(self.A ** 2 - self.B ** 2); self.F = [w.c + [-self.f, 0], w.c + [self.f, 0]]
        self.T = 2 * self.A / w.v0; self.next = 0.4; self.k = 0; self.flash = -9.0
        self.prev = np.zeros((0, 2))
        self.layer = Image.new("RGBA", (2 * self.A + 40, 2 * self.B + 40), (0, 0, 0, 0)); self.ld = ImageDraw.Draw(self.layer, "RGBA")
    def walls(self, w):
        if not len(w.p): return
        d = w.p - w.c; s = (d[:, 0] / self.A) ** 2 + (d[:, 1] / self.B) ** 2; out = np.where(s > 1)[0]
        if not len(out): return
        w.p[out] = w.c + d[out] / np.sqrt(s[out])[:, None]
        dd = w.p[out] - w.c; n = np.c_[dd[:, 0] / self.A ** 2, dd[:, 1] / self.B ** 2]; n /= np.linalg.norm(n, axis=1)[:, None]
        vn = np.einsum("ij,ij->i", w.v[out], n); g = vn > 0
        w.v[out[g]] -= (2 * vn[g])[:, None] * n[g]
        if g.any(): w.ev("tink", int(g.sum()))
    def substep(self, w, dt):
        if w.t >= self.next:   # рой в фокусе: удваиваем
            F = self.F[self.k % 2]; m = max(1, w.n) if w.n < self.cap else 0
            if w.n: w.p[:] = F                       # снимаем накопленный дрейф: все точно в фокусе
            if m:
                a = w.rng.uniform(0, 2 * math.pi, m); w.add(np.repeat(F[None], m, 0), np.c_[np.cos(a), np.sin(a)] * w.v0, 7, (self.k + np.arange(m)) % 6)
                w.ev("merge", self.k % 15)
            self.flash = w.t; self.k += 1; self.next += self.T
    def update(self, w, dt):
        o = np.array([CX - self.A - 20, CY - self.B - 20]); m = min(len(self.prev), len(w.p))
        for a, b, c in zip(self.prev[:m], w.p[:m], w.col[:m]):
            if np.linalg.norm(a - b) < 60: self.ld.line([tuple(a - o), tuple(b - o)], fill=CANDY[c] + (22,), width=2)
        self.prev = w.p.copy()
    def milestone(self, w): return w.n >= 64
    def done(self, w): return w.n >= self.cap and w.t > self.flash + 0.05
    def draw_under(self, im, d, w):
        im.paste(self.layer, (CX - self.A - 20, CY - self.B - 20), self.layer)
        box = (CX - self.A, CY - self.B, CX + self.A, CY + self.B)
        d.ellipse((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6), outline=(150, 170, 255, 70), width=10)
        d.ellipse(box, outline=(240, 244, 255, 255), width=4)
        k = w.t - self.flash
        for i, F in enumerate(self.F):
            rr = 6 + (40 * (1 - k / 0.5) if (k < 0.5 and (self.k - 1) % 2 == i) else 0)
            d.ellipse((F[0] - rr, F[1] - rr, F[0] + rr, F[1] + rr), outline=(255, 255, 255, 160), width=3)


for _c in (Saber, Blades3, EatGrow, Ellipse): RULES[_c.key] = _c
