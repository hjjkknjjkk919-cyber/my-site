"""15 разных механик для «Cozy Candy ASMR». Каждое правило — своя физика, а не перекраска."""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
from engine import CX, CY, R0, World

CANDY = [(255, 143, 171), (126, 224, 195), (185, 165, 255), (255, 179, 138), (255, 224, 122), (143, 211, 255)]
COLORS = CANDY + [(255, 240, 230), (215, 236, 255), (160, 104, 78)]
MARSH, CRYSTAL, CHOC = 6, 7, 8
FLAVORS = [("strawberry", 0), ("mint", 1), ("lemon", 4), ("blueberry", 5)]


class Rule:
    hud = "candies"; static_bowl = True; cap = 10 ** 9; world_kw = {}
    def make_world(self, rng): return World(rng, **self.world_kw)
    def setup(self, w): pass
    def on_wall(self, w, idx, pts, ns): pass
    def update(self, w, dt): pass
    def value(self, w): return w.n
    def done(self, w): return False
    def milestone(self, w): return False
    def draw_under(self, im, d, w): pass
    def draw_over(self, im, d, w): pass
    def draw_balls(self, im, d, w, sprite):
        for (x, y), r, c in zip(w.p, w.r, w.col):
            s = sprite(c, int(2 * r + 1)); im.paste(s, (int(x - r), int(y - r)), s)
    def end_text(self, w): return None


def spawn_center(w, k, r, col, speed=None):
    w.add(w.c + w.rng.normal(0, 3, (k, 2)), w.rand_dir(k) * (speed or w.v0), r, col)


# 1 — каждый удар: +1 конфета
class Multiply(Rule):
    key = "multiply"; cap = 2400; world_kw = dict(v0=255)
    q = [["every bounce"], ["drops a new"], [("candy.", 1)], ["can it fill"], ["the bowl?"]]
    def setup(self, w): w.add([CX + 120, CY - 60], w.rand_dir(1) * w.v0, 8, 0)
    def on_wall(self, w, idx, pts, ns):
        k = min(len(idx), self.cap - w.n)
        if k > 0:
            spawn_center(w, k, 8, w.rng.integers(0, 6, k)); w.ev("hit", len(idx))
        else: w.ev("hit", len(idx))
    def milestone(self, w): return w.n >= 100
    def done(self, w): return w.n >= self.cap


# 2 — конфета раскалывается надвое
class Split(Rule):
    key = "split"; hud = "pieces"; world_kw = dict(v0=330)
    q = [["every bounce"], [("splits", 1), "the candy"], ["in two."], ["how many"], ["pieces?"]]
    def setup(self, w): w.add([CX, CY], w.rand_dir(1) * w.v0, 170, 0)
    def on_wall(self, w, idx, pts, ns):
        big = idx[w.r[idx] > 8.5]
        if not len(big): w.ev("hit", len(idx)); return
        nr = w.r[big] / math.sqrt(2)
        perp = np.c_[-ns[w.r[idx] > 8.5][:, 1], ns[w.r[idx] > 8.5][:, 0]]
        w.r[big] = nr; w.p[big] += perp * nr[:, None]
        nn = (w.p[big] - w.c); nn /= np.linalg.norm(nn, axis=1)[:, None]
        def turn(vv, a): return np.c_[vv[:, 0] * math.cos(a) - vv[:, 1] * math.sin(a), vv[:, 0] * math.sin(a) + vv[:, 1] * math.cos(a)]
        w.v[big] = turn(-nn, 0.5) * w.v0                         # оба куска летят внутрь чаши, веером
        w.add(w.p[big] - 2 * perp * nr[:, None], turn(-nn, -0.5) * w.v0, nr, (w.col[big] + 1) % 6)
        w.ev("pop", len(big))
    def milestone(self, w): return w.n >= 64
    def done(self, w): return w.n >= 270


# 3 — гонка вкусов
class Race(Rule):
    key = "race"; cap = 2000; world_kw = dict(v0=250)
    q = [["4 flavors."], ["each bounce"], [("clones", 1), "itself."], ["which flavor"], ["wins?"]]
    def setup(self, w):
        for k, (_, c) in enumerate(FLAVORS):
            a = k * math.pi / 2 + 0.4
            w.add(w.c + 140 * np.array([math.cos(a), math.sin(a)]), w.rand_dir(1) * w.v0, 8, c)
    def on_wall(self, w, idx, pts, ns):
        k = min(len(idx), self.cap - w.n); w.ev("hit", len(idx))
        if k > 0:
            sel = idx[:k]; w.add(w.c + w.rng.normal(0, 3, (k, 2)), w.rand_dir(k) * w.v0, 8, w.col[sel])
    def counts(self, w): return [int((w.col == c).sum()) for _, c in FLAVORS]
    def milestone(self, w): return w.n >= 300
    def done(self, w): return w.n >= self.cap
    def end_text(self, w):
        return FLAVORS[int(np.argmax(self.counts(w)))][0] + " wins!"
    def draw_over(self, im, d, w):
        cs = self.counts(w); tot = max(1, sum(cs)); x0, yb, hmax = 1690, 930, 560
        for k, ((name, c), n) in enumerate(zip(FLAVORS, cs)):
            x = x0 + k * 52; h = hmax * n / tot
            d.rounded_rectangle((x, yb - hmax, x + 36, yb), 18, fill=(255, 255, 255, 18))
            if h > 4: d.rounded_rectangle((x, yb - h, x + 36, yb), 18, fill=CANDY[c] + (255,))


# 4 — леденец-джоубрейкер нарастает слоями
class Jawbreaker(Rule):
    key = "jawbreaker"; hud = "layers"; world_kw = dict(v0=820)
    q = [["every bounce"], ["adds a"], [("layer.", 1)], ["how big can"], ["it get?"]]
    def setup(self, w): w.add([CX + 60, CY], w.rand_dir(1) * w.v0, 12, 0); self.layers = [0]
    def on_wall(self, w, idx, pts, ns):
        if w.r[0] < R0 - 4:
            w.r[0] = min(R0 - 3, w.r[0] + 7.5); self.layers.append(len(self.layers) % 6); w.ev("hit", 1)
    def value(self, w): return len(self.layers)
    def milestone(self, w): return w.r[0] > R0 * 0.5
    def done(self, w): return w.r[0] >= R0 - 4
    def draw_balls(self, im, d, w, sprite):
        x, y = w.p[0]; r = w.r[0]; L = len(self.layers)
        for k in range(L):
            rr = r * (L - k) / L
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=CANDY[self.layers[L - 1 - k]] + (255,))
        d.ellipse((x - r * 0.55, y - r * 0.62, x - r * 0.2, y - r * 0.3), fill=(255, 255, 255, 110))


# 5 — побег через щель
class Escape(Rule):
    key = "escape"; hud = "inside"; cap = 1500; static_bowl = False
    world_kw = dict(v0=260, gap=lambda t: (t * 0.7, 0.36))
    q = [["the bowl has"], ["a ", ("gap.", 1)], ["every bounce"], ["adds a candy."], ["can they escape?"]]
    def setup(self, w): w.add([CX - 80, CY], w.rand_dir(1) * w.v0, 8, 3); self.fall = []; self.escaped = 0
    def on_wall(self, w, idx, pts, ns):
        k = min(len(idx), self.cap - w.n); w.ev("hit", len(idx))
        if k > 0: spawn_center(w, k, 8, w.rng.integers(0, 6, k))
    def on_escape(self, w, idx):
        for i in idx: self.fall.append([w.p[i].copy(), w.v[i].copy(), w.col[i]])
        self.escaped += len(idx); m = np.ones(len(w.p), bool); m[idx] = False; w.keep(m); w.ev("glide", len(idx))
    def update(self, w, dt):
        for f in self.fall: f[1][1] += 900 * dt; f[0] += f[1] * dt
        self.fall = [f for f in self.fall if f[0][1] < 1150 and -50 < f[0][0] < 1970][-600:]
    def milestone(self, w): return self.escaped >= 20
    def done(self, w): return w.n >= self.cap
    def end_text(self, w): return f"{self.escaped:,} got away"
    def draw_under(self, im, d, w):
        g0, half = w.gap(w.t); a0, a1 = math.degrees(g0 + half), math.degrees(g0 - half) + 360
        d.ellipse((CX - R0, CY - R0, CX + R0, CY + R0), fill=(200, 190, 255, 22))
        d.arc((CX - R0 - 6, CY - R0 - 6, CX + R0 + 6, CY + R0 + 6), a0, a1, fill=(235, 230, 255, 170), width=8)
    def draw_over(self, im, d, w):
        for p, v, c in self.fall:
            d.ellipse((p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8), fill=CANDY[c] + (230,))


# 6 — струнный мандала-рисунок
class StringArt(Rule):
    key = "stringart"; hud = "threads"; world_kw = dict(v0=2000)
    q = [["every bounce"], ["pulls a"], [("thread.", 1)], ["what will"], ["it draw?"]]
    def setup(self, w):
        w.add([CX + 260, CY], np.array([[math.cos(1.75), math.sin(1.75)]]) * w.v0, 9, 4)
        self.last = None; self.k = 0; self.layer = Image.new("RGBA", (2 * R0 + 40, 2 * R0 + 40), (0, 0, 0, 0)); self.ld = ImageDraw.Draw(self.layer, "RGBA")
        self.speed = 2000.0
    def on_wall(self, w, idx, pts, ns):
        pt = pts[0] - w.c + R0 + 20
        if self.last is not None:
            col = CANDY[(self.k // 12) % 6]
            self.ld.line([tuple(self.last), tuple(pt)], fill=col + (110,), width=2)
        self.last = pt; self.k += 1; self.speed = min(9000, self.speed * 1.02)
        if self.k % 25 == 0:  # лёгкий сдвиг угла — новый слой узора
            v = w.v[0]; a = 0.09; w.v[0] = [v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)]
        w.ev("hit", 1)
    @property
    def speed_(self): return self.speed
    def value(self, w): return self.k
    def update(self, w, dt): self.__dict__["speed"] = self.speed
    def milestone(self, w): return self.k >= 100
    def done(self, w): return self.k >= 200
    def draw_under(self, im, d, w): im.paste(self.layer, (CX - R0 - 20, CY - R0 - 20), self.layer)


# 7 — пожиратель посыпки
class Eater(Rule):
    key = "eater"; hud = "% eaten"; world_kw = dict(v0=520)
    q = [["the bowl is full"], ["of ", ("sprinkles.", 1)], ["can 1 candy"], ["eat them all?"]]
    def setup(self, w):
        pts = []; s = 11
        for yy in np.arange(CY - R0 + 8, CY + R0 - 8, s * 0.87):
            off = (int((yy - CY) / (s * 0.87)) % 2) * s / 2
            for xx in np.arange(CX - R0 + 8 + off, CX + R0 - 8, s):
                if (xx - CX) ** 2 + (yy - CY) ** 2 < (R0 - 10) ** 2: pts.append((xx, yy))
        self.sp = np.array(pts); self.alive = np.ones(len(pts), bool); self.tree = cKDTree(self.sp)
        self.spc = w.rng.integers(0, 6, len(pts)); self.ang = w.rng.uniform(0, math.pi, len(pts))
        w.add([CX + 150, CY - 60], w.rand_dir(1) * w.v0, 14, 0); self.hits = 0
    def on_wall(self, w, idx, pts, ns):
        self.hits += len(idx); w.ev("hit", len(idx))
        if self.hits % 3 == 0 and w.n < 12: w.add(w.c.copy(), w.rand_dir(1) * w.v0, 14, w.n % 6)
    def update(self, w, dt):
        for p, r in zip(w.p, w.r):
            ids = [i for i in self.tree.query_ball_point(p, r + 4) if self.alive[i]]
            if ids:
                self.alive[ids] = False; w.ev("crunch", len(ids))
        w.r[:] = np.minimum(34, w.r + 0.0)
    def value(self, w): return int(100 * (1 - self.alive.mean()))
    def milestone(self, w): return self.value(w) >= 50
    def done(self, w): return self.alive.mean() < 0.02
    def draw_under(self, im, d, w):
        for (x, y), c, a in zip(self.sp[self.alive], self.spc[self.alive], self.ang[self.alive]):
            dx, dy = 5 * math.cos(a), 5 * math.sin(a)
            d.line((x - dx, y - dy, x + dx, y + dy), fill=CANDY[c] + (255,), width=4)


# 8 — крутящаяся гравитация, куча-песок
class GravitySpin(Rule):
    key = "gravityspin"; cap = 1200
    world_kw = dict(v0=300, normalize=False, gravity=lambda t: (900 * math.sin(t * 0.55), 900 * math.cos(t * 0.55)), e_ball=0.6, e_wall=0.75, hit_v=235)
    q = [["gravity", ("spins.", 1)], ["every hard"], ["bounce adds"], ["a candy."], ["will it fill up?"]]
    def setup(self, w): w.add([CX, CY - 200], [0, 0], 9, 2)
    def on_wall(self, w, idx, pts, ns):
        k = min(len(idx), self.cap - w.n); w.ev("hit", len(idx))
        if k > 0: spawn_center(w, k, 9, w.rng.integers(0, 6, k), speed=360)
    def milestone(self, w): return w.n >= 200
    def done(self, w): return w.n >= self.cap


# 9 — чаша сжимается
class Shrink(Rule):
    key = "shrink"; hud = "bounces"; static_bowl = False; world_kw = dict(v0=560)
    q = [["every bounce"], [("shrinks", 1), "the bowl."], ["how long"], ["until it's stuck?"]]
    def setup(self, w): w.add([CX + 50, CY], w.rand_dir(1) * w.v0, 20, 1); self.b = 0
    def on_wall(self, w, idx, pts, ns):
        if w.R > 34:
            w.R = max(33, w.R * 0.945); self.b += 1; w.ev("hit", 1)
    def value(self, w): return self.b
    def milestone(self, w): return w.R < R0 * 0.4
    def done(self, w): return w.R <= 34
    def draw_under(self, im, d, w):
        d.ellipse((CX - R0, CY - R0, CX + R0, CY + R0), outline=(235, 230, 255, 45), width=3)
        d.ellipse((CX - w.R, CY - w.R, CX + w.R, CY + w.R), fill=(200, 190, 255, 26), outline=(235, 230, 255, 190), width=7)


# 10 — мармеладный червяк
class Worm(Rule):
    key = "worm"; hud = "cm long"; world_kw = dict(v0=420)
    q = [["every bounce"], ["makes the"], [("gummy worm", 1)], ["longer."], ["how long?"]]
    def setup(self, w): w.add([CX + 160, CY + 90], np.array([[math.cos(2.1), math.sin(2.1)]]) * w.v0, 11, 0); self.trail = []; self.L = 180.0
    def on_wall(self, w, idx, pts, ns): self.L = min(60000, self.L * 1.3 + 40); w.ev("hit", 1)
    def update(self, w, dt):
        self.trail.append(tuple(w.p[0])); n = int(self.L / (w.v0 / 60)) + 2; self.trail = self.trail[-n:]
    def value(self, w): return int(self.L / 10)
    def milestone(self, w): return self.L > 4000
    def done(self, w): return self.L >= 12000
    def draw_balls(self, im, d, w, sprite):
        tr = self.trail; seg = 5
        for k in range(0, len(tr) - seg, seg):
            col = CANDY[(k // (seg * 4)) % 6]
            d.line(tr[k:k + seg + 1], fill=col + (255,), width=18, joint="curve")
        x, y = w.p[0]; d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=CANDY[0] + (255,))
        d.ellipse((x - 5, y - 5, x - 1, y - 1), fill=(52, 34, 58, 255)); d.ellipse((x + 1, y - 5, x + 5, y - 1), fill=(52, 34, 58, 255))


# 11 — сахарная звезда притягивает
class Orbit(Rule):
    key = "orbit"; cap = 1600; world_kw = dict(v0=300, attract=520)
    q = [["a ", ("sugar star", 1)], ["pulls every"], ["candy. each"], ["bounce adds one."], ["what shape?"]]
    def setup(self, w):
        w.add([CX, CY], [0, 0], 42, 4, static=True); w.add([CX + 200, CY], [0, -w.v0], 8, 0)
    def on_wall(self, w, idx, pts, ns):
        k = min(len(idx), self.cap - w.n); w.ev("hit", len(idx))
        if k > 0:
            a = w.rng.uniform(0, 2 * math.pi, k); rr = 120
            pos = w.c + np.c_[np.cos(a), np.sin(a)] * rr; vel = np.c_[-np.sin(a), np.cos(a)] * w.v0
            w.add(pos, vel, 8, w.rng.integers(0, 6, k))
    def milestone(self, w): return w.n >= 200
    def done(self, w): return w.n >= self.cap
    def draw_under(self, im, d, w):
        for k in range(6, 0, -1):
            rr = 42 + k * 12; d.ellipse((CX - rr, CY - rr, CX + rr, CY + rr), fill=(255, 224, 122, 14))
    def draw_balls(self, im, d, w, sprite):
        super().draw_balls(im, d, w, sprite)


# 12 — раскраска чаши
class Paint(Rule):
    key = "paint"; hud = "% painted"; static_bowl = False; world_kw = dict(v0=300)
    q = [["every bounce"], [("paints", 1), "the bowl."], ["how long to"], ["paint it all?"]]
    NS = 240
    def setup(self, w): w.add([CX, CY], w.rand_dir(1) * w.v0, 9, 0); self.seg = -np.ones(self.NS, int)
    def on_wall(self, w, idx, pts, ns):
        ang = np.arctan2(ns[:, 1], ns[:, 0]) % (2 * math.pi); s = (ang / (2 * math.pi) * self.NS).astype(int)
        for si, i in zip(s, idx):
            for o in range(-2, 3): self.seg[(si + o) % self.NS] = w.col[i]
        k = min(len(idx), 26 - w.n)
        if k > 0: spawn_center(w, k, 9, w.rng.integers(0, 6, k))
        w.ev("hit", len(idx))
    def value(self, w): return int(100 * (self.seg >= 0).mean())
    def milestone(self, w): return self.value(w) >= 50
    def done(self, w): return (self.seg >= 0).all()
    def draw_under(self, im, d, w):
        d.ellipse((CX - R0, CY - R0, CX + R0, CY + R0), fill=(200, 190, 255, 18))
        step = 360 / self.NS
        for k, c in enumerate(self.seg):
            col = CANDY[c] + (255,) if c >= 0 else (120, 110, 140, 160)
            d.arc((CX - R0 - 10, CY - R0 - 10, CX + R0 + 10, CY + R0 + 10), k * step, (k + 1) * step + 0.4, fill=col, width=14)


# 13 — какао-кружка: прыгучее какао-зерно, каждый его удар роняет маршмеллоу
class Mug(Rule):
    key = "mug"; hud = "marshmallows"; cap = 440; static_bowl = False
    world_kw = dict(v0=300, normalize=False, gravity=lambda t: (0, 1000), e_ball=0.3, e_wall=0.55, hit_v=0,
                    container="rect", rect=(CX - 270, CX + 270, CY + 400))
    q = [["every bounce of"], ["the ", ("cocoa bean", 1)], ["drops a"], ["marshmallow."], ["will it overflow?"]]
    def setup(self, w):
        w.rect_top = CY - 330; w.add([CX, CY], [500, -300], 16, CHOC); self.cool = -1; self.k = 0
    def _drop(self, w):
        if w.t - self.cool < 0.05 or self.k >= self.cap: return
        self.cool = w.t; m = min(2, self.cap - self.k); self.k += m; w.ev("hit", 1)
        w.add(np.c_[CX + w.rng.uniform(-220, 220, m), np.full(m, CY - 430)], np.c_[w.rng.uniform(-120, 120, m), np.full(m, 300)], 15, MARSH)
    def on_wall(self, w, idx, pts, ns):
        if (idx == 0).any(): self._drop(w)
    def on_pairs(self, w, i, j):
        if ((i == 0) | (j == 0)).any(): self._drop(w)
        return np.ones(len(i), bool)
    def update(self, w, dt):
        sp = np.linalg.norm(w.v[0]) + 1e-6; w.v[0] *= 950 / sp          # зерно не устаёт прыгать
        m = w.p[:, 1] < 1200; m[0] = True; w.keep(m)
    def value(self, w): return self.k
    def milestone(self, w): return self.k >= 150
    def done(self, w): return self.k >= self.cap
    def draw_under(self, im, d, w):
        x0, x1, yb = w.rect
        d.rounded_rectangle((x0 - 30, CY - 345, x1 + 30, yb + 30), 60, fill=(255, 244, 236, 255))
        d.rounded_rectangle((x0, CY - 345, x1, yb), 40, fill=(120, 72, 58, 255))
        d.arc((x1 + 5, CY - 160, x1 + 190, CY + 140), -80, 80, fill=(255, 244, 236, 255), width=34)
        for k in range(3):
            xs = CX - 120 + k * 120; ph = (w.t * 0.6 + k * 0.33) % 1
            d.arc((xs - 20, CY - 470 - ph * 60, xs + 20, CY - 400 - ph * 60), 90, 270, fill=(255, 255, 255, int(90 * (1 - ph))), width=6)


# 14 — сахарные кристаллы (иней)
class Crystal(Rule):
    key = "crystal"; hud = "crystals"; world_kw = dict(v0=1000)
    q = [["every bounce"], ["grows a sugar"], [("crystal.", 1)], ["will the candy"], ["get trapped?"]]
    def setup(self, w):
        for k in range(10): w.add(w.c + [k * 24 - 108, 0], w.rand_dir(1) * w.v0, 9, k % 6)
        self.cool = {}; self.nc = 0
    def _grow(self, w, pt):
        if self.nc < 900: w.add(pt, [0, 0], 8, CRYSTAL, static=True); self.nc += 1; w.ev("tink", 1)
    def on_wall(self, w, idx, pts, ns):
        for i, pt, n in zip(idx, pts, ns):
            if w.t - self.cool.get(int(i), -1) > 0.015:
                self.cool[int(i)] = w.t; self._grow(w, pt - n * 9)
    def on_pairs(self, w, i, j):
        st = w.static[i] ^ w.static[j]
        for a, b in zip(i[st], j[st]):
            ball, cr = (a, b) if not w.static[a] else (b, a)
            if w.t - self.cool.get(int(ball), -1) > 0.015:
                self.cool[int(ball)] = w.t; n = w.p[ball] - w.p[cr]; n = n / (np.linalg.norm(n) + 1e-6)
                self._grow(w, w.p[cr] + n * 15)
        return np.ones(len(i), bool) if len(w.p) == len(w.static) else None
    def value(self, w): return self.nc
    def milestone(self, w): return self.nc >= 300
    def done(self, w): return self.nc >= 900
    def draw_balls(self, im, d, w, sprite):
        for (x, y), r, c, s in zip(w.p, w.r, w.col, w.static):
            if s: d.regular_polygon((x, y, r + 1), 6, rotation=30, fill=(215, 236, 255, 235))
        for (x, y), r, c, s in zip(w.p, w.r, w.col, w.static):
            if not s: sp = sprite(c, int(2 * r + 1)); im.paste(sp, (int(x - r), int(y - r)), sp)


# 15 — слияние в гигантскую конфету (финал)
class Merge(Rule):
    key = "merge"; hud = "biggest level"; TARGET = 9
    world_kw = dict(v0=0, normalize=False, gravity=lambda t: (0, 1100), e_ball=0.15, e_wall=0.3)
    q = [["same candies"], [("merge.", 1)], ["can they make"], ["the GIANT one?"]]
    @staticmethod
    def rad(l): return 9 * 1.35 ** l
    def setup(self, w): self.acc = 0.0; self.best = 0
    def update(self, w, dt):
        self.acc += dt
        while self.acc > 0.06 and w.n < 500 and self.best < self.TARGET:
            self.acc -= 0.06; l = int(w.rng.choice([0, 0, 1, 1, 2, 3]))
            w.add([CX + w.rng.uniform(-110, 110), CY - R0 + 70], [w.rng.uniform(-80, 80), 200], self.rad(l), l % 6, lvl=l)
        w.v *= 0.995
    def on_pairs(self, w, i, j):
        same = (w.lvl[i] == w.lvl[j]) & ~w.static[i] & ~w.static[j] & (w.lvl[i] < 13)
        if not same.any(): return np.ones(len(i), bool)
        used, kill = set(), []
        for a, b in zip(i[same], j[same]):
            if a in used or b in used: continue
            used |= {a, b}; L = w.lvl[a] + 1
            w.p[a] = (w.p[a] + w.p[b]) / 2; w.v[a] = (w.v[a] + w.v[b]) / 2; w.lvl[a] = L; w.r[a] = self.rad(L); w.col[a] = L % 6
            kill.append(b); self.best = max(self.best, L); w.ev("merge", L)
        m = np.ones(len(w.p), bool); m[kill] = False; w.keep(m)
        return None
    def value(self, w): return self.best
    def milestone(self, w): return self.best >= 6
    def done(self, w): return self.best >= self.TARGET


RULES = {c.key: c for c in [Multiply, Split, Race, Jawbreaker, Escape, StringArt, Eater, GravitySpin, Shrink, Worm, Orbit, Paint, Mug, Crystal, Merge]}


# 16 — меч режет конфеты: настоящие многоугольники, разрез по линии клинка
def _split_poly(P, c, u):
    """Режет многоугольник P (N×2) прямой через c с направлением u. Возвращает (A, B, flagsA, flagsB, tmin, tmax) или None."""
    nrm = np.array([-u[1], u[0]]); s = (P - c) @ nrm
    if (s > 0).all() or (s < 0).all(): return None
    A, B, ts = [], [], []
    n = len(P)
    for k in range(n):
        a, b = P[k], P[(k + 1) % n]; sa, sb = s[k], s[(k + 1) % n]
        (A if sa >= 0 else B).append(a)
        if (sa >= 0) != (sb >= 0):
            q = a + (b - a) * (sa / (sa - sb)); A.append(q); B.append(q); ts.append((q - c) @ u)
    if len(A) < 3 or len(B) < 3: return None
    return np.array(A), np.array(B), min(ts), max(ts)


def _area_centroid(P):
    x, y = P[:, 0], P[:, 1]; x1, y1 = np.roll(x, -1), np.roll(y, -1); cr = x * y1 - x1 * y
    A = cr.sum() / 2
    if abs(A) < 1e-6: return 0.0, P.mean(0)
    return abs(A), np.array([((x + x1) * cr).sum(), ((y + y1) * cr).sum()]) / (6 * A)


class Sword(Rule):
    key = "sword"; hud = "slices"; world_kw = dict(v0=240)
    q = [["a ", ("sword", 1), " spins."], ["every swing"], ["slices the candy."], ["how many"], ["pieces?"]]
    MIN_AREA = 140.0

    def setup(self, w):
        self.loc, self.ang, self.om, self.cut = [], [], [], []
        self.th = 0.0; self.spd = 2.0; self.n_cuts = 0
        a = np.linspace(0, 2 * math.pi, 56, endpoint=False)
        for k, (cx, cy, rr, col) in enumerate([(CX - 150, CY - 60, 120, 0), (CX + 140, CY + 110, 105, 4), (CX + 40, CY - 210, 85, 1)]):
            P = np.c_[np.cos(a), np.sin(a)] * rr
            if k == 1: P *= (0.75 + 0.25 * np.cos(5 * a))[:, None]          # звёздочка
            if k == 2: P[:, 1] *= 0.62                                        # драже-овал
            self._add(w, P, np.array([cx, cy]), w.rand_dir(1)[0] * w.v0, col)

    def _add(self, w, P_local, pos, vel, col, om=0.0, ang=0.0, cut=None):
        area, cen = _area_centroid(P_local); P_local = P_local - cen
        w.add(pos + cen, vel, max(5.0, 0.92 * math.sqrt(area / math.pi)), col)
        self.loc.append(P_local); self.ang.append(ang); self.om.append(om); self.cut.append(-1.0 if cut is None else cut)

    def _world(self, i, w):
        a = self.ang[i]; R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        return self.loc[i] @ R.T + w.p[i]

    def update(self, w, dt):
        self.th += self.spd * dt; u = np.array([math.cos(self.th), math.sin(self.th)])
        for i in range(len(self.loc)): self.ang[i] += self.om[i] * dt
        nrm = np.array([-u[1], u[0]]); N = len(self.loc)
        for i in range(N):
            if w.t - self.cut[i] < 0.15: continue
            rel = w.p[i] - w.c; rb = float(np.abs(self.loc[i]).max()) * 1.5
            if abs(rel @ nrm) > rb or rel @ u < -rb: continue
            P = self._world(i, w); res = _split_poly(P, w.c, u)
            if res is None: continue
            A, B, tmin, tmax = res
            if tmax < 0 or tmin > R0: continue                                  # клинок только от центра к краю
            aA, cA = _area_centroid(A); aB, cB = _area_centroid(B)
            if min(aA, aB) < self.MIN_AREA: continue
            v = w.v[i].copy(); col = int(w.col[i])
            # кусок A остаётся на месте индекса i, B — новый
            self.loc[i] = A - cA; self.ang[i] = 0.0; self.cut[i] = w.t; self.om[i] = float(w.rng.uniform(-2.5, 2.5))
            w.p[i] = cA; w.r[i] = max(5.0, 0.92 * math.sqrt(aA / math.pi)); w.v[i] = v + nrm * 140
            self._add(w, B - cB, cB, v - nrm * 140, (col + 1) % 6, float(w.rng.uniform(-2.5, 2.5)), 0.0, w.t)
            self.n_cuts += 1; self.spd = min(9.0, self.spd * 1.012); w.ev("slice", 1)
        if int(self.th / math.pi) != int((self.th - self.spd * dt) / math.pi): w.ev("swish", 1)

    def value(self, w): return len(self.loc)
    def milestone(self, w): return len(self.loc) >= 60
    def done(self, w): return len(self.loc) >= 330

    def draw_balls(self, im, d, w, sprite):
        for i in range(len(self.loc)):
            P = [tuple(q) for q in self._world(i, w)]; c = CANDY[int(w.col[i])]
            d.polygon(P, fill=c + (255,), outline=tuple(int(v * 0.75) for v in c) + (255,))
            if len(P) > 4 and self.loc[i].shape[0] < 40:                       # блик на кусочке
                x, y = w.p[i]; rr = w.r[i] * 0.35
                d.ellipse((x - rr - w.r[i] * 0.3, y - rr - w.r[i] * 0.3, x + rr - w.r[i] * 0.3, y + rr - w.r[i] * 0.3), fill=(255, 255, 255, 70))
        # меч: клинок от центра к краю, гарда и рукоять у центра
        u = np.array([math.cos(self.th), math.sin(self.th)]); nrm = np.array([-u[1], u[0]]); c = w.c
        L0, L1, bw = 70, R0 - 18, 13
        tip = c + u * L1; b0 = c + u * L0
        blade = [tuple(b0 + nrm * bw), tuple(c + u * (L1 - 40) + nrm * bw), tuple(tip), tuple(c + u * (L1 - 40) - nrm * bw * 0.2), tuple(b0 - nrm * bw * 0.2)]
        d.polygon(blade, fill=(214, 222, 236, 255))
        d.polygon([tuple(b0 - nrm * bw * 0.2), tuple(c + u * (L1 - 40) - nrm * bw * 0.2), tuple(tip), tuple(c + u * (L1 - 40) - nrm * bw), tuple(b0 - nrm * bw)], fill=(160, 172, 196, 255))
        d.line([tuple(b0 + nrm * bw * 0.9), tuple(c + u * (L1 - 40) + nrm * bw * 0.9), tuple(tip)], fill=(255, 255, 255, 220), width=3)
        for k in range(1, 4):                                                    # шлейф взмаха
            a = self.th - k * 0.07 * min(3, self.spd / 2)
            uu = np.array([math.cos(a), math.sin(a)])
            d.line([tuple(c + uu * L0), tuple(c + uu * L1)], fill=(235, 240, 255, 60 - k * 15), width=10)
        g = [tuple(c + u * L0 + nrm * 30), tuple(c + u * (L0 + 12) + nrm * 30), tuple(c + u * (L0 + 12) - nrm * 30), tuple(c + u * L0 - nrm * 30)]
        d.polygon(g, fill=(255, 210, 90, 255))
        d.line([tuple(c - u * 10), tuple(c + u * L0)], fill=(120, 60, 80, 255), width=20)
        for k in range(5):
            p0 = c + u * (k * 13) ; d.line([tuple(p0 + nrm * 9), tuple(p0 + u * 6 - nrm * 9)], fill=(255, 143, 171, 255), width=4)
        d.ellipse((c[0] - 16, c[1] - 16, c[0] + 16, c[1] + 16), fill=(255, 224, 122, 255), outline=(200, 150, 60, 255), width=3)


RULES["sword"] = Sword
