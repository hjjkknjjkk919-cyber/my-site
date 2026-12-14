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
        d.ellipse((CX - 26, CY - 26, CX + 26, CY + 26), fill=(20, 20, 24, 255), outline=FX.gcol(w.t * FX.SPIN) + (255,), width=4)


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
            d.line(pts, fill=(40, 40, 52, 255), width=16, joint="curve"); FX.gline(d, pts, w.t, 6)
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
        a = np.linspace(0, 2 * math.pi, 120); FX.gline(d, list(zip(CX + self.A * np.cos(a), CY + self.B * np.sin(a))), w.t, 5)
        k = w.t - self.flash
        for i, F in enumerate(self.F):
            rr = 6 + (40 * (1 - k / 0.5) if (k < 0.5 and (self.k - 1) % 2 == i) else 0)
            d.ellipse((F[0] - rr, F[1] - rr, F[0] + rr, F[1] + rr), outline=(255, 255, 255, 160), width=3)


for _c in (Saber, Blades3, EatGrow, Ellipse): RULES[_c.key] = _c


# ================= пак 2: треугольник-линии, кольца-побег, лабиринт-гонка, многоугольник =================
class Burst:
    """Взрыв: искры + ударная волна. Живёт внутри правила, рисуется в draw_over."""
    def __init__(self): self.p = np.zeros((0, 2)); self.v = np.zeros((0, 2)); self.life = np.zeros(0); self.c = np.zeros(0, int); self.waves = []
    def boom(self, rng, at, n, cols, spd=(200, 900), wave=True):
        a = rng.uniform(0, 2 * math.pi, n); s = rng.uniform(*spd, n); at = np.atleast_2d(at)
        P = at[rng.integers(0, len(at), n)]
        self.p = np.vstack([self.p, P]); self.v = np.vstack([self.v, np.c_[np.cos(a), np.sin(a)] * s[:, None]])
        self.life = np.r_[self.life, rng.uniform(0.6, 1.4, n)]; self.c = np.r_[self.c, np.asarray(cols)[rng.integers(0, len(cols), n)]].astype(int)
        if wave: self.waves.append([at.mean(0), 0.0, int(cols[0])])
    def update(self, dt):
        self.p += self.v * dt; self.v *= 0.9 ** (dt * 60); self.v[:, 1] += 300 * dt; self.life -= dt
        m = self.life > 0; self.p, self.v, self.life, self.c = self.p[m], self.v[m], self.life[m], self.c[m]
        for w in self.waves: w[1] += dt
        self.waves = [w for w in self.waves if w[1] < 0.6]
    def draw(self, d):
        for (x, y), l, c in zip(self.p, self.life, self.c):
            a = int(255 * min(1, l)); s = 2 + 3 * min(1, l); col = CANDY[c % 6]
            d.ellipse((x - s * 2, y - s * 2, x + s * 2, y + s * 2), fill=col + (a // 5,)); d.ellipse((x - s, y - s, x + s, y + s), fill=col + (a,))
        for (x, y), k, c in self.waves:
            rr = 20 + 380 * k; a = int(200 * (1 - k / 0.6))
            d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 255, 255, a), width=max(1, int(8 * (1 - k / 0.6))))


def poly_verts(c, R, n, phi):
    a = phi + np.arange(n) * 2 * math.pi / n
    return c + R * np.c_[np.cos(a), np.sin(a)]


def poly_collide(w, V, idx=None):
    """Шары внутри выпуклого многоугольника V (по часовой в экранных коорд.). Возвращает [(i, точка, нормаль)] ударов."""
    hits = []; n = len(V); cen = V.mean(0)
    ids = np.where(~w.static)[0] if idx is None else idx
    for k in range(n):
        a, b = V[k], V[(k + 1) % n]; e = b - a; nn = np.array([-e[1], e[0]]) / np.linalg.norm(e)
        if (cen - a) @ nn < 0: nn = -nn                       # нормаль внутрь
        sd = (w.p[ids] - a) @ nn; m = sd < w.r[ids]
        for i in ids[m]:
            w.p[i] += nn * (w.r[i] - (w.p[i] - a) @ nn); vn = w.v[i] @ nn
            if vn < 0: w.v[i] -= 2 * vn * nn; hits.append((i, w.p[i] - nn * w.r[i], nn))
    return hits


def rot(v, a): return np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])


class TriLines(Rule):
    """Шар падает в треугольнике; каждая точка удара привязывает к шару светящуюся нить. В финале — взрыв."""
    key = "trilines"; hud = "threads"; static_bowl = False; N = 120; RP = 480
    q = [["Every bounce"], ["ties a ", ("LINE", 1), "."], ["Can you name"], ["the song?"]]
    def make_world(self, rng): return HookWorld(rng, self, v0=0, normalize=False, gravity=lambda t: (0, 1500))
    def setup(self, w):
        self.pc = np.array([CX, CY + 85.0]); self.V = poly_verts(self.pc, self.RP, 3, -math.pi / 2)
        w.add(self.pc + [-60, -120], [420, 0], 16, 0); self.anch = []; self.burst = Burst(); self.exp = None
    def walls(self, w):
        if self.exp is not None: return
        for i, pt, nn in poly_collide(w, self.V):
            w.v[i] = rot(w.v[i], w.rng.uniform(-0.06, 0.06)) * 1.016
            sp = np.linalg.norm(w.v[i]); w.v[i] *= min(1, 2300 / sp)
            self.anch.append(pt.copy()); w.r[i] = min(44, w.r[i] + 0.25); w.ev("hit", 1)
            if len(self.anch) >= self.N:
                self.exp = w.t; self.burst.boom(w.rng, w.p[i], 260, list(range(6)), (300, 1300)); w.ev("boom", 1)
    def substep(self, w, dt): pass
    def update(self, w, dt): self.burst.update(dt)
    def value(self, w): return len(self.anch)
    def milestone(self, w): return len(self.anch) >= 60
    def done(self, w): return self.exp is not None
    def draw_under(self, im, d, w):
        FX.gline(d, self.V, w.t, 5, closed=True, c=tuple(self.pc))
        fade = 1.0 if self.exp is None else max(0, 1 - (w.t - self.exp) / 0.8)
        if fade > 0:
            bp = tuple(w.p[0])
            for k, a in enumerate(self.anch):
                d.line((tuple(a), bp), fill=FX.acol(a[0], a[1], w.t, tuple(self.pc)) + (int(140 * fade),), width=2)
    def draw_balls(self, im, d, w, sprite):
        if self.exp is None: super().draw_balls(im, d, w, sprite)
    def draw_over(self, im, d, w): self.burst.draw(d)


class RingEscape(Rule):
    """Радужные кольца с вращающимися щелями. Вышел из кольца — оно взрывается."""
    key = "ringescape"; hud = "rings left"; NR = 16
    q = [["Will the ball"], [("ESCAPE", 1), " all"], ["16 rings?"]]
    def make_world(self, rng): return HookWorld(rng, self, v0=0, normalize=False, gravity=lambda t: (0, 900))
    def setup(self, w):
        self.Rk = np.linspace(70, R0 - 22, self.NR); self.k = 0; self.burst = Burst()
        self.ph = w.rng.uniform(0, 2 * math.pi, self.NR); self.om = np.array([(0.9 + 0.35 * (i % 3)) * (1 if i % 2 else -1) for i in range(self.NR)])
        self.half = 50 / self.Rk + 0.25
        w.add(w.c + [10, -20], [300, -200], 8, 0)
    def gap(self, i, t): return self.ph[i] + self.om[i] * t
    def walls(self, w):
        p, v, r = w.p[0], w.v[0], w.r[0]; d = p - w.c; dist = np.linalg.norm(d); n = d / max(dist, 1e-6)
        if self.k < self.NR:
            R = self.Rk[self.k]
            if dist > R - r - 2:
                ang = math.atan2(d[1], d[0]); ingap = abs((ang - self.gap(self.k, w.t) + math.pi) % (2 * math.pi) - math.pi) < self.half[self.k]
                if not ingap and dist < R + r:
                    w.p[0] = w.c + n * (R - r - 2); vn = v @ n
                    if vn > 0: w.v[0] = v - 2 * vn * n; w.ev("hit", 1); self.half[self.k] = min(1.2, self.half[self.k] + 0.02)  # щель понемногу шире
                elif dist >= R + r:
                    a = self.gap(self.k, w.t) + np.linspace(0, 2 * math.pi, 40)
                    self.burst.boom(w.rng, w.c + R * np.c_[np.cos(a), np.sin(a)], 140, [self.k % 6], (80, 500))
                    self.burst.waves[-1][0] = w.c.copy(); self.k += 1; w.ev("boom", 1)
        elif dist > R0 - r:
            w.p[0] = w.c + n * (R0 - r); vn = v @ n
            if vn > 0: w.v[0] = v - 2 * vn * n; w.ev("hit", 1)
        sp = np.linalg.norm(w.v[0])
        if sp < 700: w.v[0] *= 700 / max(sp, 1)
        if sp > 1300: w.v[0] *= 1300 / sp
    def substep(self, w, dt): pass
    def update(self, w, dt): self.burst.update(dt)
    def value(self, w): return self.NR - self.k
    def milestone(self, w): return self.k >= self.NR // 2
    def done(self, w): return self.k >= self.NR
    def draw_under(self, im, d, w):
        for i in range(self.k, self.NR):
            R = self.Rk[i]; g = math.degrees(self.gap(i, w.t)); h = math.degrees(self.half[i])
            FX.garc(d, R, g + h, g - h + 360, w.t + i * 0.9, 6)
    def draw_over(self, im, d, w): self.burst.draw(d)


class MazeRace(Rule):
    """4 шара в лабиринте; каждый удар трескает стенку, на 3-м она разлетается. Кто выйдет первым?"""
    key = "mazerace"; hud = "walls broken"; static_bowl = False; NC, S, HP = 13, 56, 4
    q = [["Every hit ", ("BREAKS", 1)], ["the wall."], ["Which color"], ["escapes first?"]]
    NAMES = ["RED", "GREEN", "YELLOW", "BLUE"]
    def make_world(self, rng): return HookWorld(rng, self, v0=430)
    def setup(self, w):
        n, S = self.NC, self.S; self.o = np.array([CX - n * S / 2, CY - n * S / 2])
        right = np.ones((n, n), bool); down = np.ones((n, n), bool); seen = np.zeros((n, n), bool)
        st = [(n // 2, n // 2)]; seen[n // 2, n // 2] = True
        while st:
            x, y = st[-1]; nb = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < n and 0 <= y + dy < n and not seen[x + dx, y + dy]]
            if not nb: st.pop(); continue
            nx, ny = nb[w.rng.integers(len(nb))]; seen[nx, ny] = True; st.append((nx, ny))
            if nx != x: right[min(x, nx), y] = False
            else: down[x, min(y, ny)] = False
        seg = []
        for x in range(n):
            for y in range(n):
                if right[x, y]: seg.append(((x + 1) * S, y * S, (x + 1) * S, (y + 1) * S))
                if down[x, y]: seg.append((x * S, (y + 1) * S, (x + 1) * S, (y + 1) * S))
            seg.append((x * S, 0, (x + 1) * S, 0)); seg.append((0, x * S, 0, (x + 1) * S))
        self.A = np.array([s[:2] for s in seg], float) + self.o; self.B = np.array([s[2:] for s in seg], float) + self.o
        self.hp = np.full(len(seg), self.HP); self.broken = 0; self.burst = Burst(); self.win = None
        c0 = self.o + n * S / 2
        for k in range(4): w.add(c0 + 12 * np.array([math.cos(k * 1.57 + .4), math.sin(k * 1.57 + .4)]), w.rand_dir(1) * w.v0, 9, k)
    def walls(self, w):
        alive = self.hp > 0; A, B = self.A[alive], self.B[alive]; ids = np.where(alive)[0]; AB = B - A
        for i in range(len(w.p)):
            p = w.p[i]; s = np.clip(((p - A) * AB).sum(1) / (AB * AB).sum(1), 0, 1); q = A + s[:, None] * AB
            dv = p - q; dist = np.linalg.norm(dv, axis=1); j = int(np.argmin(dist))
            if dist[j] < w.r[i] + 3:
                nn = dv[j] / max(dist[j], 1e-6); w.p[i] = q[j] + nn * (w.r[i] + 3); vn = w.v[i] @ nn
                if vn < 0:
                    w.v[i] -= 2 * vn * nn; wi = ids[j]; self.hp[wi] -= 1; w.ev("hit", 1)
                    if self.hp[wi] == 0:
                        self.broken += 1; self.burst.boom(w.rng, np.linspace(self.A[wi], self.B[wi], 8), 40, [int(w.col[i])], (60, 380), wave=False); w.ev("boom", 1)
            if self.win is None and np.abs(p - (self.o + self.NC * self.S / 2)).max() > self.NC * self.S / 2 + 14:
                self.win = int(w.col[i]); self.wt = w.t; self.burst.boom(w.rng, p, 200, [self.win], (200, 1000))
    def substep(self, w, dt): pass
    def update(self, w, dt): self.burst.update(dt)
    def value(self, w): return self.broken
    def milestone(self, w): return self.broken >= 20
    def done(self, w): return self.win is not None
    def draw_under(self, im, d, w):
        for a, b, h in zip(self.A, self.B, self.hp):
            if h > 0:
                m = (a + b) / 2; col = FX.gcol((m[0] + m[1]) / 1400 + w.t * FX.SPIN)
                d.line((tuple(a), tuple(b)), fill=col + (int(110 + 36 * h),), width=3 + h)
    def draw_over(self, im, d, w):
        self.burst.draw(d)
        if self.win is not None:
            from PIL import ImageFont
            f = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", 96); txt = f"{self.NAMES[self.win]} WINS!"
            k = min(1, (w.t - self.wt) / 0.25); tw = d.textlength(txt, font=f)
            d.text((CX - tw / 2, self.o[1] - 130), txt, font=f, fill=CANDY[self.win] + (int(255 * k),), stroke_width=8, stroke_fill=(0, 0, 0, int(255 * k)))


class PolyGrow(Rule):
    """Шар в крутящемся треугольнике; каждые 5 ударов — новая сторона, пока фигура не станет кругом."""
    key = "polygrow"; hud = "sides"; static_bowl = False; MAXN = 32
    q = [["Every bounce"], ["adds a ", ("SIDE", 1), "."], ["Will it become"], ["a circle?"]]
    def make_world(self, rng): return HookWorld(rng, self, v0=620)
    def setup(self, w):
        self.n = 3; self.hits = 0; self.phi = -math.pi / 2; self.burst = Burst(); self.trail = []
        w.add(w.c + [0, 40], w.rand_dir(1) * w.v0, 14, 4)
    def V(self, w): return poly_verts(w.c, R0 + 10, self.n, self.phi)
    def walls(self, w):
        for i, pt, nn in poly_collide(w, self.V(w)):
            self.hits += 1; w.ev("hit", 1); w.v[i] = rot(w.v[i], w.rng.uniform(-0.05, 0.05))
            if self.n < self.MAXN:
                self.n += 1; self.burst.boom(w.rng, self.V(w), 60, [self.n % 6], (80, 400)); w.ev("boom", 1)
        dd = w.p[0] - w.c; R_in = (R0 + 10) * math.cos(math.pi / self.n) - w.r[0] - 1
        if np.linalg.norm(dd) > R_in + 40: w.p[0] = w.c + dd / np.linalg.norm(dd) * R_in   # не вылетать при смене формы
    def substep(self, w, dt): self.phi += 0.35 * dt
    def update(self, w, dt):
        self.burst.update(dt); self.trail.append((tuple(w.p[0]), self.n)); self.trail = self.trail[-70:]
        self.__dict__["speed"] = 560 + 12 * self.n
    def value(self, w): return self.n
    def milestone(self, w): return self.n >= 12
    def done(self, w): return self.n >= self.MAXN
    def draw_under(self, im, d, w):
        FX.gline(d, self.V(w), w.t, 5, closed=True)
        for k, (p, n) in enumerate(self.trail):
            rr = 14 * k / len(self.trail); d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), fill=CANDY[n % 6] + (int(90 * k / len(self.trail)),))
    def draw_over(self, im, d, w): self.burst.draw(d)


for _c in (TriLines, RingEscape, MazeRace, PolyGrow): RULES[_c.key] = _c


# ================= пак 3 (неон v2): спираль, сжимающиеся стенки, своя гравитация, пресс, катана =================
import neonfx as FX
from rules import Escape, Shrink, Paint, Race


def seg_collide(w, A, B, bw, i):
    """Шар i против набора отрезков: выталкивает и отражает от ближайшего. Возвращает индекс отрезка или -1."""
    p = w.p[i]; AB = B - A; s = np.clip(((p - A) * AB).sum(1) / np.maximum((AB * AB).sum(1), 1e-9), 0, 1)
    q = A + s[:, None] * AB; dv = p - q; dist = np.linalg.norm(dv, axis=1); j = int(np.argmin(dist))
    if dist[j] >= w.r[i] + bw: return -1
    nn = dv[j] / max(dist[j], 1e-6); w.p[i] = q[j] + nn * (w.r[i] + bw); vn = w.v[i] @ nn
    if vn < 0: w.v[i] -= 2 * vn * nn; return j
    return -1


class Spiral(Rule):
    """Своя версия «Spiral Breakthrough»: ядро тянет шар к центру, спираль из плиток крутится,
    каждая задетая плитка лопается. Дошёл до ядра — оставшиеся плитки осыпаются волной."""
    key = "spiral"; hud = "tiles left"; static_bowl = True; A0, A1, TURNS = 62, 372, 4.0
    q = [["The core ", ("PULLS", 1)], ["the ball. Every"], ["tile it hits"], ["SHATTERS."]]
    def make_world(self, rng): return HookWorld(rng, self, v0=0, normalize=False)
    def setup(self, w):
        th = [0.0]; b = (self.A1 - self.A0) / (2 * math.pi * self.TURNS)
        while th[-1] < 2 * math.pi * self.TURNS: th.append(th[-1] + 24 / (self.A0 + b * th[-1]))
        th = np.array(th); r = self.A0 + b * th; self.pol = (th, r); self.n = len(th) - 1
        self.hp = np.ones(self.n, bool); self.phi = 0.0; self.burst = Burst(); self.core_t = None; self.casc = 0.0
        a = 2.2; w.add(w.c + (R0 - 24) * np.array([math.cos(a), math.sin(a)]), [-420, -300], 11, 0)
    def pts(self):
        th, r = self.pol; P = np.c_[r * np.cos(th + self.phi), r * np.sin(th + self.phi)] + [CX, CY]; return P[:-1], P[1:]
    def walls(self, w):
        A, B = self.pts(); ids = np.where(self.hp)[0]
        if len(ids) and self.core_t is None:
            j = seg_collide(w, A[ids], B[ids], 4, 0)
            if j >= 0:
                k = ids[j]; self.hp[max(0, k - 1): k + 2] = False; w.ev("hit", 1)
                self.burst.boom(w.rng, np.linspace(A[k], B[k], 4), 14, [k % 6], (60, 300), wave=False)
        World._walls(w, self)
        d = w.p[0] - w.c
        if self.core_t is None and np.linalg.norm(d) < self.A0 - 22:
            self.core_t = w.t; self.burst.boom(w.rng, w.c, 160, list(range(6)), (200, 900)); w.ev("boom", 1)
    def substep(self, w, dt):
        self.phi += 0.35 * dt
        d = w.c - w.p[0]; n = d / max(np.linalg.norm(d), 1)
        if self.core_t is None: w.v[0] += n * 2200 * dt
        sp = np.linalg.norm(w.v[0]); w.v[0] *= np.clip(sp, 450, 1150) / max(sp, 1)
    def on_wall(self, w, idx, pts, ns): w.ev("hit", 1)
    def update(self, w, dt):
        self.burst.update(dt)
        if self.core_t is not None:                      # каскад: плитки лопаются от центра наружу
            self.casc += dt * 60; A, B = self.pts()
            for k in np.where(self.hp)[0][:4]:
                self.hp[k] = False; self.burst.boom(w.rng, (A[k] + B[k]) / 2, 5, [k % 6], (60, 250), wave=False)
                if k % 6 == 0: w.ev("pop", 1)
    def value(self, w): return int(self.hp.sum())
    def milestone(self, w): return self.hp.sum() < self.n * 0.85
    def done(self, w): return self.core_t is not None
    def draw_under(self, im, d, w):
        A, B = self.pts(); t = w.t
        for k in np.where(self.hp)[0]:
            col = FX.gcol(k / self.n + t * FX.SPIN); d.line((tuple(A[k]), tuple(B[k])), fill=col + (60,), width=14)
            d.line((tuple(A[k] + (B[k] - A[k]) * 0.08), tuple(B[k] - (B[k] - A[k]) * 0.08)), fill=col + (255,), width=6)
        if self.core_t is None:
            for rr, a in ((34, 40), (22, 255)): d.ellipse((CX - rr, CY - rr, CX + rr, CY + rr), fill=FX.gcol(t * FX.SPIN) + (a,))
    def draw_over(self, im, d, w): self.burst.draw(d)


class SpinWalls(Rule):
    """Шар в крутящемся шестиугольнике: каждый отскок оставляет копию, стенки сжимаются, пока всё не забьётся."""
    key = "spinwalls"; hud = "copies"; static_bowl = False; NS = 6
    q = [["Every bounce, the"], ["spinning walls"], [("CLOSE IN", 1), "."]]
    def make_world(self, rng): return HookWorld(rng, self, v0=950)
    def setup(self, w): self.R = R0 + 20; self.phi = 0.0; self.k = 0; w.add(w.c + [30, 40], w.rand_dir(1) * w.v0, 15, 0)
    def V(self): return poly_verts(np.array([CX, CY], float), self.R, self.NS, self.phi)
    def walls(self, w):
        for i, pt, nn in poly_collide(w, self.V(), np.arange(len(w.p))):
            if w.static[i]: w.v[i] = 0; continue
            if self.R > 170:
                self.R *= 0.988; self.k += 1; w.ev("hit", 1)
                w.add(w.p[i].copy(), [0, 0], 15, self.k % 6, static=True)
    def substep(self, w, dt): self.phi += 0.6 * dt; self.R = max(170, self.R - 7 * dt)
    def on_pairs(self, w, i, j):                      # отскок от копии тоже считается
        if (w.static[i] ^ w.static[j]).any() and w.t - getattr(self, "lc", -1) > 0.12 and self.R > 170:
            self.lc = w.t; k = 0 if not w.static[0] else int(np.where(~w.static)[0][0])
            self.R *= 0.992; self.k += 1; w.ev("hit", 1); w.add(w.p[k].copy(), [0, 0], 15, self.k % 6, static=True); return None
        return np.ones(len(i), bool)
    def value(self, w): return self.k
    def milestone(self, w): return self.R < R0 * 0.7
    def done(self, w): return self.R <= 170
    def draw_under(self, im, d, w): FX.gline(d, self.V(), w.t, 6, closed=True)


class OwnGravity(Rule):
    """У каждого шара своя гравитация: направление зависит от «номера» шара и медленно вращается — кольцо закручивается в волны."""
    key = "owngravity"; hud = "balls"; cap = 420; G = 1300
    q = [["Every ball has"], ["its ", ("OWN", 1), " gravity."]]
    def make_world(self, rng): return HookWorld(rng, self, v0=0, normalize=False, e_ball=0.55, e_wall=0.6)
    def setup(self, w): self.ph = np.zeros(0); self.acc = 0.0
    def update(self, w, dt):
        self.acc += dt
        while self.acc > 0.03 and w.n < self.cap:
            self.acc -= 0.03; k = w.n; a = k * 2.39996
            w.add(w.c + 30 * np.array([math.cos(a), math.sin(a)]), 200 * np.array([math.cos(a), math.sin(a)]), 9, k % 6)
            self.ph = np.r_[self.ph, (k % 6) * math.pi / 3]; w.ev("pop", 1)
    def substep(self, w, dt):
        if not len(w.p): return
        a = self.ph[: len(w.p)] + 0.7 * w.t; w.v += self.G * np.c_[np.cos(a), np.sin(a)] * dt; w.v *= 0.999
    def milestone(self, w): return w.n >= 200
    def done(self, w): return w.n >= self.cap and w.t > 15


class Press(Rule):
    """Гидравлический пресс бьёт по верху кучи: каждый прижатый шар становится тремя."""
    key = "press"; cap = 1100; R = 8.5
    q = [["Every ball the"], [("PRESS", 1), " crushes"], ["becomes 3."]]
    def make_world(self, rng): return HookWorld(rng, self, v0=0, normalize=False, gravity=lambda t: (0, 1100), e_ball=0.4, e_wall=0.5)
    def setup(self, w):
        w.add([CX + 40, CY], [180, 0], self.R, 0); self.y = CY - R0 + 40; self.vy = 0.0; self.ph = 0.0; self.low = CY + 200
        self.cd = np.zeros(1); self.popped = False
    def plate(self): return self.y, self.y + 26
    def substep(self, w, dt):
        self.cd = np.r_[self.cd, np.zeros(len(w.p) - len(self.cd))] - dt
        if self.popped: return
        self.ph = (self.ph + dt) % 1.1; top = CY - R0 + 40
        if self.ph < 0.35: ny = top
        elif self.ph < 0.5: ny = top + (self.low - top) * ((self.ph - 0.35) / 0.15) ** 2
        elif self.ph < 0.62: ny = self.low
        else: ny = self.low + (top - self.low) * (self.ph - 0.62) / 0.48
        self.vy = (ny - self.y) / dt; self.y = ny
        y0, y1 = self.plate(); half = math.sqrt(max(0, R0 ** 2 - (y1 - CY) ** 2)) - 6
        m = (w.p[:, 1] - w.r < y1) & (w.p[:, 1] + w.r > y0) & (np.abs(w.p[:, 0] - CX) < half)
        idx = np.where(m)[0]
        if len(idx):
            w.p[idx, 1] = y1 + w.r[idx]; w.v[idx, 1] = np.maximum(w.v[idx, 1], self.vy + 40)
            if self.vy > 300:
                new = idx[self.cd[idx] <= 0][: max(0, (self.cap - w.n) // 2)]
                if len(new):
                    self.cd[new] = 0.3
                    for sx in (-1, 1):
                        w.add(w.p[new] + [sx * 6, 2], np.c_[sx * w.rng.uniform(150, 380, len(new)), w.rng.uniform(0, 120, len(new))], self.R, (w.col[new] + (1 if sx > 0 else 2)) % 6)
                    self.cd = np.r_[self.cd, np.full(2 * len(new), 0.3)]; w.ev("pop", len(new))
        if self.ph < 0.35:                                # куда бить: в верхнюю восьмую часть кучи
            ys = np.sort(w.p[:, 1] - w.r); self.low = float(np.clip(ys[min(len(ys) - 1, 2 + len(ys) // 8)] - 10, CY - R0 * 0.35, CY + R0 - 40))
    def on_wall(self, w, idx, pts, ns): pass
    def milestone(self, w): return w.n >= 300
    def done(self, w): return w.n >= self.cap - 3
    def draw_under(self, im, d, w):
        if self.popped: return
        y0, y1 = self.plate(); half = math.sqrt(max(0, R0 ** 2 - (y1 - CY) ** 2)) - 6
        d.rectangle((CX - 16, CY - R0 - 140, CX + 16, y0), fill=(34, 34, 44, 255))
        d.rounded_rectangle((CX - half, y0, CX + half, y1), 8, fill=(30, 30, 40, 255))
        FX.gline(d, [(CX - half, y0), (CX + half, y0), (CX + half, y1), (CX - half, y1)], w.t, 4, closed=True, glow=False)
        FX.gline(d, [(CX - 16, CY - R0 - 140), (CX - 16, y0)], w.t, 3, glow=False); FX.gline(d, [(CX + 16, CY - R0 - 140), (CX + 16, y0)], w.t, 3, glow=False)


class Katana(Rule):
    """Летающая крутящаяся катана: каждый шар, через который проходит клинок, делится на 2."""
    key = "katana"; cap = 1300; L = 600; R = 8
    q = [["Every cut"], ["makes ", ("2", 1), "."], ["Will they"], ["fill the circle?"]]
    def make_world(self, rng): return HookWorld(rng, self, v0=300)
    def setup(self, w):
        self.kc = w.c + [-60, 50]; self.kv = np.array([260.0, -190.0]); self.th = 0.4; self.cd = np.zeros(1)
        w.add(w.c + [120, -100], w.rand_dir(1) * w.v0, self.R, 0)
    def seg(self):
        """Гарда стоит на оси в центре круга; клинок до стенки, рукоять — противовес с другой стороны."""
        u = np.array([math.cos(self.th), math.sin(self.th)]); a = np.array([CX, CY], float) - u * self.L * 0.68
        return a, a + u * self.L, u
    def substep(self, w, dt):
        self.th += 3.4 * dt
        self.cd = np.r_[self.cd, np.zeros(len(w.p) - len(self.cd))] - dt
        a, b, u = self.seg(); ab = b - a; s = np.clip((w.p - a) @ ab / (ab @ ab), 0, 1)
        hit = np.linalg.norm(w.p - (a + s[:, None] * ab), axis=1) < w.r + 5
        new = np.where(hit & (self.cd <= 0))[0][: max(0, self.cap - w.n)]
        if len(new):
            self.cd[new] = 0.5; nrm = np.array([-u[1], u[0]])
            w.v[new] = nrm * w.v0; w.add(w.p[new] - nrm * 2 * self.R, -nrm * w.v0, self.R, (w.col[new] + 1) % 6)
            self.cd = np.r_[self.cd, np.full(len(new), 0.5)]; w.ev("slice", len(new))
            self.cuts = (getattr(self, "cuts", []) + [(w.p[i].copy(), w.t) for i in new[:6]])[-60:]
    def milestone(self, w): return w.n >= 300
    def done(self, w): return w.n >= self.cap
    def draw_over(self, im, d, w):
        a, b, u = self.seg(); nrm = np.array([-u[1], u[0]]); t = w.t; L = self.L
        hist = getattr(self, "hist", []); hist.append((a.copy(), u.copy())); self.hist = hist[-7:]
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay, "RGBA")
        for k in range(len(self.hist) - 1):                          # след взмаха
            (a0, u0), (a1, u1) = self.hist[k], self.hist[k + 1]; f = (k + 1) / len(self.hist)
            P = [tuple(a0), tuple(a0 + u0 * L * 0.68), tuple(a1 + u1 * L * 0.68), tuple(a1)]
            g.polygon(P, fill=FX.acol(*(a1 + u1 * L * 0.4), t) + (int(70 * f * f),))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3))) if im.mode == "RGBA" else im.paste(lay.filter(ImageFilter.GaussianBlur(3)), (0, 0), lay.filter(ImageFilter.GaussianBlur(3)))
        d = ImageDraw.Draw(im, "RGBA")
        fs = np.linspace(0, 0.68, 16); curve = 9 * np.sin(np.pi * fs / 0.68 * 0.5)          # изгиб клинка
        spine = [a + u * L * f + nrm * c for f, c in zip(fs, curve)]
        wid = 15 * np.clip(fs / 0.07, 0.2, 1)                  # острое остриё
        edge = [p - nrm * wd for p, wd in zip(spine, wid)]
        d.polygon([tuple(p) for p in spine] + [tuple(p) for p in edge[::-1]], fill=(168, 178, 196, 255))
        for k, sh in enumerate((0.25, 0.5, 0.75)):                    # сталь: полосы от тёмной к светлой
            line = [tuple(p - nrm * wd * sh) for p, wd in zip(spine, wid)]
            d.line(line, fill=(190 + 20 * k, 198 + 18 * k, 214 + 14 * k, 255), width=2)
        d.line([tuple(p) for p in spine], fill=(95, 102, 120, 255), width=2)
        hamon = [tuple(p - nrm * wd * (0.62 + 0.12 * math.sin(i * 1.7))) for i, (p, wd) in enumerate(zip(spine, wid))]
        FX.gline(d, hamon, t, 2, glow=True, alpha=230)                # светящаяся линия закалки
        d.line([tuple(p) for p in edge], fill=(250, 252, 255, 255), width=2)
        g0 = a + u * L * 0.68; h1 = b
        d.line((tuple(g0), tuple(h1)), fill=(26, 24, 32, 255), width=20)
        for f in np.linspace(0.14, 0.86, 5):                          # оплётка рукояти ромбами
            p = g0 + (h1 - g0) * f; col = FX.acol(p[0], p[1], t)
            dia = [tuple(p - u * 9), tuple(p + nrm * 8), tuple(p + u * 9), tuple(p - nrm * 8)]
            d.polygon(dia, fill=col + (255,)); d.polygon([tuple(p - u * 4), tuple(p + nrm * 3.5), tuple(p + u * 4), tuple(p - nrm * 3.5)], fill=(26, 24, 32, 255))
        d.ellipse((h1[0] - 7, h1[1] - 7, h1[0] + 7, h1[1] + 7), fill=(26, 24, 32, 255), outline=FX.acol(h1[0], h1[1], t) + (255,), width=2)
        tsb = [tuple(g0 + nrm * 24 * math.cos(q) + u * 9 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 28)]
        d.polygon(tsb, fill=(30, 28, 38, 255)); FX.gline(d, tsb, t, 3, closed=True, glow=False)
        for (cp, ct) in getattr(self, "cuts", [])[-8:]:              # вспышки разрезов
            k = (w.t - ct) / 0.22
            if 0 <= k < 1:
                rr = 16 * (1 - k); col = FX.acol(cp[0], cp[1], t)
                d.line((cp[0] - rr * nrm[0] * 1.6, cp[1] - rr * nrm[1] * 1.6, cp[0] + rr * nrm[0] * 1.6, cp[1] + rr * nrm[1] * 1.6), fill=(255, 255, 255, int(255 * (1 - k))), width=3)
                d.ellipse((cp[0] - rr, cp[1] - rr, cp[0] + rr, cp[1] + rr), outline=col + (int(200 * (1 - k)),), width=2)


class Clone(Rule):
    """Размножение: каждый шар, ударившись о стенку, рождает своего клона. Круг заполняется и лопается."""
    key = "clone"; cap = 2000; R = 8
    q = [["Every bounce"], [("CLONES", 1), " the ball."], ["Will they fill"], ["the circle?"]]
    def make_world(self, rng): return HookWorld(rng, self, v0=290)
    def setup(self, w): w.add([CX + 90, CY - 40], w.rand_dir(1) * w.v0, self.R, 0)
    def substep(self, w, dt): pass
    def on_wall(self, w, idx, pts, ns):
        lc = getattr(self, "lc", np.zeros(0)); lc = np.r_[lc, np.full(len(w.p) - len(lc), -9.0)]
        ok = (w.t - lc[idx]) > 0.45; sel = idx[ok][: max(0, self.cap - w.n)]; w.ev("hit", len(idx))
        if len(sel):                                    # клон летит внутрь круга веером, у родителя пауза 0.45 с
            n_in = -ns[ok][: len(sel)]; a = w.rng.uniform(-1.0, 1.0, len(sel))
            vv = np.c_[n_in[:, 0] * np.cos(a) - n_in[:, 1] * np.sin(a), n_in[:, 0] * np.sin(a) + n_in[:, 1] * np.cos(a)] * w.v0
            lc[sel] = w.t; w.add(w.p[sel] + n_in * 2.2 * self.R, vv, self.R, (w.col[sel] + 1) % 6)
            lc = np.r_[lc, np.full(len(sel), w.t)]
        self.lc = lc
    def milestone(self, w): return w.n >= 300
    def done(self, w): return w.n >= self.cap


# --- неоновая перерисовка контейнеров у старых правил ---
def _escape_draw(self, im, d, w):
    if getattr(self, "popped", False): return
    g0, half = w.gap(w.t); FX.garc(d, R0 + 3, math.degrees(g0 + half), math.degrees(g0 - half) + 360, w.t, 6)
def _shrink_draw(self, im, d, w):
    FX.garc(d, R0, 0, 360, w.t, 2, glow=False); FX.garc(d, w.R + 3, 0, 360, w.t, 6)
def _paint_draw(self, im, d, w):
    step = 360 / self.NS
    for k, c in enumerate(self.seg):
        if c >= 0: d.arc((CX - R0 - 8, CY - R0 - 8, CX + R0 + 8, CY + R0 + 8), k * step, (k + 1) * step + 0.4, fill=CANDY[c] + (255,), width=12)
    FX.garc(d, R0 - 6, 0, 360, w.t, 3, glow=False)
Escape.draw_under, Shrink.draw_under, Paint.draw_under = _escape_draw, _shrink_draw, _paint_draw
for _c in (Spiral, SpinWalls, OwnGravity, Press, Katana, Clone): RULES[_c.key] = _c


class GrowTouch(Rule):
    """Круги появляются в свободных местах и растут, пока не коснутся соседа или стенки — всё мельче, пока круг не заполнится."""
    key = "growtouch"; hud = "circles"; static_bowl = True; CAP = 520
    q = [["Every circle ", ("GROWS", 1)], ["until it touches"], ["another."]]
    def make_world(self, rng): return HookWorld(rng, self, v0=0, normalize=False)
    def setup(self, w): self.c = np.zeros((0, 2)); self.r = np.zeros(0); self.grow = np.zeros(0, bool); self.col = np.zeros(0, int); self.acc = 0.0
    def substep(self, w, dt): pass
    def free(self, p, r):
        if np.linalg.norm(p - [CX, CY]) + r > R0 - 4: return False
        return not len(self.c) or (np.linalg.norm(self.c - p, axis=1) - self.r - r).min() > 2
    def update(self, w, dt):
        rng = w.rng; self.acc += dt * (4 + 0.06 * len(self.r) ** 1.3)
        while self.acc > 1 and len(self.r) < self.CAP:
            self.acc -= 1
            for _ in range(40):
                a, rr = rng.uniform(0, 2 * math.pi), (R0 - 8) * math.sqrt(rng.uniform())
                p = np.array([CX + rr * math.cos(a), CY + rr * math.sin(a)])
                if self.free(p, 3):
                    self.c = np.vstack([self.c, p]); self.r = np.r_[self.r, 3.0]; self.grow = np.r_[self.grow, True]
                    self.col = np.r_[self.col, int(rng.integers(0, 6))]; w.ev("pop", 1); break
        g = np.where(self.grow)[0]
        if len(g):
            self.r[g] += 90 * dt
            for i in g:
                d = np.linalg.norm(self.c - self.c[i], axis=1) - self.r - self.r[i]; d[i] = 1e9
                if d.min() <= 0 or np.linalg.norm(self.c[i] - [CX, CY]) + self.r[i] >= R0 - 4: self.grow[i] = False
    def value(self, w): return len(self.r)
    def milestone(self, w): return len(self.r) >= 150
    def done(self, w): return len(self.r) >= self.CAP
    def draw_balls(self, im, d, w, sprite):
        for (x, y), r, c, g in zip(self.c, self.r, self.col, self.grow):
            col = CANDY[c]; d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(v * 0.55) for v in col) + (255,), outline=col + (255,), width=max(1, int(min(4, r / 6))))
            if r > 10: d.ellipse((x - r * 0.55, y - r * 0.6, x - r * 0.1, y - r * 0.2), fill=(255, 255, 255, 60))


RULES["growtouch"] = GrowTouch


# ================= пак 4: спираль-раунды, кирпичи, красная линия, пушка =================
class SpiralRounds(Rule):
    """Спиральный коридор, забитый плитками. Шар катится по коридору под гравитацией и бьёт плитки;
    застрял — новый раунд, старт быстрее. В последнем раунде доходит до ядра, ядро взрывается."""
    key = "spiral"; hud = "tiles"; static_bowl = False
    RO, RI, TURNS, BR = 392, 74, 3.3, 15
    q = [["Every round the"], ["ball goes ", ("FURTHER", 1), "."], ["Will it reach"], ["the core?"]]
    def make_world(self, rng): return HookWorld(rng, self, v0=0, normalize=False)
    def geom(self):
        self.b = (self.RO - self.RI) / (2 * math.pi * self.TURNS); self.pitch = 2 * math.pi * self.b; self.TH = 2 * math.pi * self.TURNS
        th = np.linspace(0, self.TH, 4000); r = self.RO - self.b * th
        ds = np.sqrt(r ** 2 + self.b ** 2) * (th[1] - th[0]); self.S = np.r_[0, np.cumsum(ds[:-1])]; self.th_tab = th
        self.L = self.S[-1]; self.NT = int(self.L / 30); self.tile_s = np.linspace(0, self.L, self.NT + 1)
    def th_of(self, s): return np.interp(s, self.S, self.th_tab)
    def P(self, th, dr=0.0):
        r = self.RO - self.b * th + dr; a = -math.pi / 2 + th; return np.array([CX + r * math.cos(a), CY + r * math.sin(a)])
    def run(self, v0, front, dt=1 / 240, rec=None):
        """1D-прогон по коридору. Возвращает (дальность, сломанные плитки, достиг ядра)."""
        s, v, broke = 0.0, v0, []; t = 0.0; last = 0.0
        while t < 14:
            th = self.th_of(s); T = self.P(th + 1e-3) - self.P(th); T /= np.linalg.norm(T)
            v += (900 * T[1] - 0.12 * v) * dt; s_new = s + v * dt
            k = int(s_new // (self.L / self.NT))
            if v > 0 and k >= front and k < self.NT:
                v = math.sqrt(max(0.0, v * v - 260 ** 2)); broke.append((t, k)); front = k + 1; last = t
                if v < 40: v = -40
            s = max(0.0, s_new) if s_new < (front) * (self.L / self.NT) + 1 else front * (self.L / self.NT)
            if rec is not None: rec.append((t, s))
            if s >= self.L - 1: return s, broke, True
            if t - last > 1.1 and t > 0.8: break                     # застрял: раунд окончен
            t += dt
        return s, broke, False
    def setup(self, w):
        self.geom(); self.rounds = []; front = 0
        for target, v0 in ((0.3, 0), (0.58, 0), (0.83, 0), (1.0, 0)):        # подбор стартовой скорости под цель раунда
            lo, hi = 300.0, 6000.0
            for _ in range(28):
                mid = (lo + hi) / 2; s_, br, won = self.run(mid, front)
                if (won if target >= 1 else (front + len(br)) / self.NT >= target): hi = mid
                else: lo = mid
            rec = []; s_, br, won = self.run(hi, front, rec=rec); self.rounds.append((hi, rec, br)); front += len(br)
        self.k = 0; self.t0 = 0.0; self.hp = np.ones(self.NT, bool); self.burst = Burst(); self.core_t = None; self.shards = 0
        self.ball = self.P(0); w.add(self.ball, [0, 0], self.BR, 0)
    def substep(self, w, dt): pass
    def walls(self, w): pass
    def update(self, w, dt):
        self.burst.update(dt)
        if self.k >= len(self.rounds): return
        v0, rec, br = self.rounds[self.k]; tr = w.t - self.t0
        while br and br[0][0] <= tr:
            _, kt = br.pop(0); self.hp[kt] = False; self.shards += 1; w.ev("hit", 1)
            c = self.P(self.th_of((kt + 0.5) * self.L / self.NT)); self.burst.boom(w.rng, c, 7, [kt % 6], (60, 260), wave=False)
        i = min(len(rec) - 1, int(tr * 240)); s = rec[i][1] if rec else 0
        w.p[0] = self.P(self.th_of(s))
        if i >= len(rec) - 1:
            if self.k == len(self.rounds) - 1 and self.core_t is None:
                self.core_t = w.t; self.burst.boom(w.rng, w.c, 220, list(range(6)), (250, 1100)); w.ev("boom", 1); self.k += 1
            elif tr > rec[-1][0] + 0.5: self.k += 1; self.t0 = w.t; w.ev("pop", 1)
    def value(self, w): return int((~self.hp).sum())
    def milestone(self, w): return self.k >= 2
    def done(self, w): return self.core_t is not None
    def draw_under(self, im, d, w):
        t = w.t; hw = self.pitch / 2 - 5
        for k in np.where(self.hp)[0]:
            s0, s1 = k * self.L / self.NT + 1.5, (k + 1) * self.L / self.NT - 1.5; ths = np.linspace(self.th_of(s0), self.th_of(s1), 4)
            poly = [tuple(self.P(th, hw)) for th in ths] + [tuple(self.P(th, -hw)) for th in ths[::-1]]
            col = FX.gcol(k / self.NT * 1.5 + t * FX.SPIN); d.polygon(poly, fill=col + (235,), outline=tuple(int(c * 0.45) for c in col) + (255,))
        ths = np.linspace(-2 * math.pi * 0.0, self.TH + 2 * math.pi, 700)
        FX.gline(d, [self.P(th, self.pitch / 2) for th in ths[ths <= self.TH + 0.02]], t, 4, glow=False)
        FX.gline(d, [self.P(th, -self.pitch / 2) for th in ths[ths <= self.TH]], t, 4, glow=False)
        if self.core_t is None:
            rr = self.RI - self.pitch / 2 - 6; col = FX.gcol(t * FX.SPIN)
            d.ellipse((CX - rr - 10, CY - rr - 10, CX + rr + 10, CY + rr + 10), fill=col + (40,)); d.ellipse((CX - rr, CY - rr, CX + rr, CY + rr), fill=col + (255,))
            FX.mascot(d, t, None, None, pos=(CX, CY), r=rr * 0.62)
    def draw_balls(self, im, d, w, sprite):
        if self.core_t is None and self.k < len(self.rounds): super().draw_balls(im, d, w, sprite)
    def draw_over(self, im, d, w):
        self.burst.draw(d)
        if self.k < len(self.rounds):
            from PIL import ImageFont
            f = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 40); txt = f"ROUND {self.k + 1}"
            d.text((CX - d.textlength(txt, font=f) / 2, CY - R0 - 70), txt, font=f, fill=FX.gcol(w.t * FX.SPIN) + (255,))


class Bricks(Rule):
    """Кольцо кирпичей; каждый разбитый кирпич становится новым шаром."""
    key = "bricks"; R = 9
    q = [["Every brick it"], [("BREAKS", 1), " becomes"], ["a new ball."]]
    def make_world(self, rng): return HookWorld(rng, self, v0=380)
    def setup(self, w):
        br = []
        for row, rr in enumerate(np.arange(150, R0 - 20, 34)):
            n = int(2 * math.pi * rr / 46); off = row * 0.3
            for k in range(n): br.append((rr, off + k * 2 * math.pi / n, 2 * math.pi / n * 0.82, row))
        self.br = np.array(br); self.alive = np.ones(len(br), bool); self.hp = np.full(len(br), 3); self.burst = Burst(); self.lc = {}
        w.add(w.c.copy(), w.rand_dir(1) * w.v0, self.R, 0)
    def substep(self, w, dt): pass
    def update(self, w, dt):
        self.burst.update(dt)
        al = np.where(self.alive)[0]
        if not len(al): return
        rr, a, sp = self.br[al, 0], self.br[al, 1], self.br[al, 2]
        d = w.p - w.c; dist = np.linalg.norm(d, axis=1); ang = np.arctan2(d[:, 1], d[:, 0])
        for i in range(len(w.p)):
            if dist[i] < 120: continue
            m = (np.abs(dist[i] - rr) < 13 + w.r[i]) & (np.abs((ang[i] - a + math.pi) % (2 * math.pi) - math.pi) < sp / 2 + w.r[i] / rr)
            if m.any():
                if w.t - self.lc.get(i, -9) < 0.12: continue
                self.lc[i] = w.t; j = al[np.where(m)[0][0]]; n = d[i] / max(dist[i], 1)
                vn = w.v[i] @ n; w.v[i] -= 2 * vn * n * (1 if (vn > 0) == (dist[i] < rr[np.where(m)[0][0]]) else 0)
                self.hp[j] -= 1; w.ev("hit", 1)
                if self.hp[j] > 0: continue
                self.alive[j] = False
                pc = w.c + self.br[j, 0] * np.array([math.cos(self.br[j, 1]), math.sin(self.br[j, 1])])
                w.add(w.c + w.rng.normal(0, 4, 2), w.rand_dir(1) * w.v0, self.R, int(self.br[j, 3]) % 6); w.ev("pop", 1)
                self.burst.boom(w.rng, pc, 8, [int(self.br[j, 3]) % 6], (60, 240), wave=False)
                al = np.where(self.alive)[0]
                if not len(al): return
                rr, a, sp = self.br[al, 0], self.br[al, 1], self.br[al, 2]
    def on_wall(self, w, idx, pts, ns): w.ev("hit", len(idx))
    def value(self, w): return w.n
    def milestone(self, w): return self.alive.mean() < 0.5
    def done(self, w): return not self.alive.any()
    def draw_under(self, im, d, w):
        for (rr, a, sp, row), al in zip(self.br, self.alive):
            if not al: continue
            ths = np.linspace(a - sp / 2, a + sp / 2, 5)
            poly = [(CX + (rr + 12) * math.cos(q), CY + (rr + 12) * math.sin(q)) for q in ths] + [(CX + (rr - 12) * math.cos(q), CY + (rr - 12) * math.sin(q)) for q in ths[::-1]]
            col = FX.gcol(row / 7 + a / (2 * math.pi) * 0.3 + w.t * FX.SPIN)
            d.polygon(poly, fill=col + (230,), outline=tuple(int(c * 0.5) for c in col) + (255,))
    def draw_over(self, im, d, w): self.burst.draw(d)


class RedLine(Rule):
    """Линия поперёк круга: каждый шар, пересёкший её, удваивается."""
    key = "redline"; cap = 1800; R = 8
    q = [["Every ball that"], ["crosses the ", ("LINE", 1)], ["doubles."]]
    def make_world(self, rng): return HookWorld(rng, self, v0=400)
    def setup(self, w): w.add([CX - 120, CY - 150], w.rand_dir(1) * w.v0, self.R, 0); self.side = np.array([True]); self.lc = np.array([-9.0])
    def substep(self, w, dt):
        n = len(w.p); self.side = np.r_[self.side, np.zeros(n - len(self.side), bool)]; self.lc = np.r_[self.lc, np.full(n - len(self.lc), -9.0)]
        now = w.p[:, 1] < CY; cross = (now != self.side[:n]) & (w.t - self.lc[:n] > 0.2)
        new = np.where(cross)[0][: max(0, self.cap - w.n)]; self.side = now.copy()
        if len(new):
            a = w.rng.uniform(-0.6, 0.6, len(new)); v = w.v[new]
            vv = np.c_[v[:, 0] * np.cos(a) - v[:, 1] * np.sin(a), v[:, 0] * np.sin(a) + v[:, 1] * np.cos(a)]
            self.lc[new] = w.t; w.add(w.p[new].copy(), vv, self.R, (w.col[new] + 1) % 6)
            self.side = np.r_[self.side, now[new]]; self.lc = np.r_[self.lc, np.full(len(new), w.t)]; w.ev("pop", len(new))
    def on_wall(self, w, idx, pts, ns): pass
    def milestone(self, w): return w.n >= 300
    def done(self, w): return w.n >= self.cap
    def draw_under(self, im, d, w):
        if not getattr(self, "popped", False): FX.gline(d, [(CX - R0 + 4, CY), (CX + R0 - 4, CY)], w.t, 5)


class Shooter(Rule):
    """Пушка в центре: каждое столкновение шаров — ещё один выстрел. Сначала медленно, потом лавина."""
    key = "shooter"; cap = 1300; R = 8
    q = [["Every collision"], ["makes the cannon"], [("FIRE", 1), " again."]]
    def make_world(self, rng): return HookWorld(rng, self, v0=330)
    def setup(self, w): self.th = 0.0; self.queue = 3; self.cool = 0.0; self.lc = -1; self.recoil = 0.0; w.add(w.c.copy(), [0, 0], 34, 6, static=True)
    def substep(self, w, dt):
        self.th += 2.2 * dt; self.cool -= dt; self.recoil = max(0, self.recoil - dt * 6)
        if self.queue >= 1 and self.cool <= 0 and w.n < self.cap:
            u = np.array([math.cos(self.th), math.sin(self.th)]); w.add(w.c + u * 62, u * w.v0, self.R, w.n % 6)
            self.queue -= 1; self.cool = 0.35 / (1 + w.n / 25); self.recoil = 1; w.ev("pop", 1)
    def on_pairs(self, w, i, j):
        both = ~w.static[i] & ~w.static[j]
        if both.any() and w.t - self.lc > 0.03: self.lc = w.t; self.queue = min(self.queue + int(both.sum()), 60)
        return np.ones(len(i), bool)
    def on_wall(self, w, idx, pts, ns): self.queue += 0.5 * len(idx); w.ev("hit", len(idx))
    def milestone(self, w): return w.n >= 200
    def done(self, w): return w.n >= self.cap
    def draw_balls(self, im, d, w, sprite):
        dyn = ~w.static
        for (x, y), r, c in zip(w.p[dyn], w.r[dyn], w.col[dyn]):
            s = sprite(c, int(2 * r + 1)); im.paste(s, (int(x - r), int(y - r)), s)
    def draw_over(self, im, d, w):
        if getattr(self, "popped", False): return
        u = np.array([math.cos(self.th), math.sin(self.th)]); nrm = np.array([-u[1], u[0]]); c = w.c; L = 62 - 8 * self.recoil
        P = [c + nrm * 13, c + nrm * 13 + u * L, c - nrm * 13 + u * L, c - nrm * 13]
        d.polygon([tuple(p) for p in P], fill=(30, 30, 40, 255)); FX.gline(d, P, w.t, 3, closed=True, glow=False)
        d.ellipse((CX - 34, CY - 34, CX + 34, CY + 34), fill=(30, 30, 40, 255)); FX.garc(d, 34, 0, 360, w.t, 4, glow=False)
        FX.mascot(d, w.t, None, None, pos=(CX, CY), r=20)


for _c in (SpiralRounds, Bricks, RedLine, Shooter): RULES[_c.key] = _c
