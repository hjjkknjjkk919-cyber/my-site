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
        V = [tuple(v) for v in self.V] + [tuple(self.V[0])]
        d.line(V, fill=(150, 170, 255, 70), width=12, joint="curve"); d.line(V, fill=(240, 244, 255, 255), width=4, joint="curve")
        fade = 1.0 if self.exp is None else max(0, 1 - (w.t - self.exp) / 0.8)
        if fade > 0:
            bp = tuple(w.p[0])
            for k, a in enumerate(self.anch):
                d.line((tuple(a), bp), fill=CANDY[k % 6] + (int(150 * fade),), width=2)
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
            R = self.Rk[i]; g = math.degrees(self.gap(i, w.t)); h = math.degrees(self.half[i]); col = CANDY[i % 6]
            box = (CX - R, CY - R, CX + R, CY + R)
            d.arc(box, g + h, g - h + 360, fill=col + (60,), width=11); d.arc(box, g + h, g - h + 360, fill=col + (255,), width=7)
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
            if h > 0: d.line((tuple(a), tuple(b)), fill=(int(120 + 45 * h), int(120 + 45 * h), int(140 + 38 * h), 255), width=4 + h)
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
        V = [tuple(v) for v in self.V(w)]; V.append(V[0])
        d.line(V, fill=CANDY[self.n % 6] + (70,), width=14, joint="curve"); d.line(V, fill=(240, 244, 255, 255), width=4, joint="curve")
        for k, (p, n) in enumerate(self.trail):
            rr = 14 * k / len(self.trail); d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), fill=CANDY[n % 6] + (int(90 * k / len(self.trail)),))
    def draw_over(self, im, d, w): self.burst.draw(d)


for _c in (TriLines, RingEscape, MazeRace, PolyGrow): RULES[_c.key] = _c
