"""Механики 2–9: стёкла, попкорн, лава/лёд, слияние, покраска, шарики, чёрная дыра, стороны."""
import math
import numpy as np
from PIL import Image, ImageDraw
from laser_ep import Mech, reg, Balls, gloss, blit, glow_dot, hsv, stamp, C, R0, FPS, W, H


def ring(d, R=R0, col=(150, 90, 255), w=5, c=C):
    d.ellipse((c[0] - R, c[1] - R, c[0] + R, c[1] + R), outline=col + (255,), width=w)


def reflect_circle(p, v, r, R=R0, c=C):
    dd = p - c; dist = math.hypot(*dd)
    if dist + r > R:
        n = dd / dist; p[:] = c + n * (R - r); vn = v @ n
        if vn > 0: v -= 2 * vn * n; return True
    return False


@reg("panes")
class Panes(Mech):
    q = [["Can one ball break"], [("500", "y"), " ", ("GLASS", "c"), " panes?"]]; label = "PANES"

    def __init__(self, seed=1):
        super().__init__(seed); s = 34; self.s = s
        gx = np.arange(C[0] - R0, C[0] + R0, s); gy = np.arange(C[1] - R0, C[1] + R0, s)
        X, Y = np.meshgrid(gx, gy); m = np.hypot(X + s / 2 - C[0], Y + s / 2 - C[1]) < R0 - s * 0.75
        self.gx0, self.gy0 = gx[0], gy[0]; self.alive = m.copy(); self.inside = m; self.n0 = m.sum()
        self.balls = [[C + [0, 300.0], np.array([420.0, -880.0])]]; self.shards = []; self.next_add = 6.0

    def step(self, dt):
        if self.t > self.next_add and len(self.balls) < 9:
            a = self.rng.uniform(0, 2 * np.pi); self.balls.append([C + [0, 300.0], np.array([math.cos(a), math.sin(a)]) * 950]); self.next_add += 3.0
            self.sound("tink", 11, 0.6)
        s = self.s; r = 14
        for p, v in self.balls:
            p += v * dt
            if reflect_circle(p, v, r): self.sound("tyk", 3, 0.25)
            ci, cj = int((p[1] - self.gy0) // s), int((p[0] - self.gx0) // s)
            for i in range(ci - 1, ci + 2):
                for j in range(cj - 1, cj + 2):
                    if 0 <= i < self.alive.shape[0] and 0 <= j < self.alive.shape[1] and self.alive[i, j]:
                        x0, y0 = self.gx0 + j * s + 2, self.gy0 + i * s + 2; x1, y1 = x0 + s - 4, y0 + s - 4
                        qx, qy = min(max(p[0], x0), x1), min(max(p[1], y0), y1)
                        if (p[0] - qx) ** 2 + (p[1] - qy) ** 2 < r * r:
                            self.alive[i, j] = False
                            dx = min(abs(p[0] - x0), abs(p[0] - x1)); dy = min(abs(p[1] - y0), abs(p[1] - y1))
                            if dx < dy: v[0] = -v[0]
                            else: v[1] = -v[1]
                            self.sound("tink", self.rng.integers(0, 12), 0.7)
                            for _ in range(5):
                                a = self.rng.uniform(0, 2 * np.pi); sp = self.rng.uniform(80, 320)
                                self.shards.append([(x0 + x1) / 2, (y0 + y1) / 2, math.cos(a) * sp, math.sin(a) * sp, self.t, self.rng.uniform(0, np.pi)])
        if self.alive.sum() == 0 and self.end is None:
            self.end = self.t + 2.0; self.t_done = self.t; self.sound("ding", 0, 1.0)

    def frame(self, t):
        for sh in self.shards: sh[3] += 700 / FPS; sh[0] += sh[2] / FPS; sh[1] += sh[3] / FPS
        self.shards = [sh for sh in self.shards if t - sh[4] < 1.0]

    def draw(self, im, d, t):
        s = self.s; ring(d, col=(120, 200, 255))
        for i, j in zip(*np.nonzero(self.alive)):
            x0, y0 = self.gx0 + j * s + 2, self.gy0 + i * s + 2; h = (i * 0.031 + j * 0.017) % 1
            d.rectangle((x0, y0, x0 + s - 4, y0 + s - 4), fill=(120, 200, 255, 120), outline=(215, 245, 255, 255), width=2)
            d.line((x0 + 5, y0 + s - 12, x0 + s - 12, y0 + 5), fill=(255, 255, 255, 90), width=2)
        for x, y, vx, vy, t0, a in self.shards:
            u = (t - t0); al = int(220 * (1 - u)); L = 7
            d.polygon([(x + L * math.cos(a + k * 2.1), y + L * math.sin(a + k * 2.1)) for k in range(3)], fill=(200, 240, 255, al))
        for p, v in self.balls: blit(im, gloss((255, 70, 90), 28, 0.6), *p)
        if getattr(self, "t_done", None): stamp(im, "ALL BROKEN!", t, self.t_done, (960, 540), 110)

    def value(self): return int(self.alive.sum())


@reg("popcorn")
class Popcorn(Mech):
    q = [["How long until"], [("200", "y"), " kernels"], ["fill the ", ("POT", "o"), "?"]]; label = "POPPED"

    def __init__(self, seed=1):
        super().__init__(seed); self.b = Balls(g=1200, e=0.25, ew=0.3); n = 200
        a = self.rng.uniform(0, np.pi, n); rr = self.rng.uniform(0, 380, n)
        self.b.add(np.c_[C[0] + np.cos(a) * rr * 0.9, C[1] + 330 - self.rng.uniform(0, 60, n)], (0, 0), 7, 0)
        self.tpop = np.sort(self.rng.gamma(4, 3.2, n) + 2.0)[self.rng.permutation(n)]; self.popped = np.zeros(n, bool); self.n = n

    def step(self, dt):
        b = self.b; due = (~self.popped) & (self.t > self.tpop)
        for i in np.nonzero(due)[0][:3]:
            self.popped[i] = True; b.r[i] = self.rng.uniform(19, 25); b.k[i] = 1; b.v[i] += [self.rng.normal(0, 250), -self.rng.uniform(600, 1000)]
            self.sound("pam", self.rng.integers(0, 12), 0.9); self.fx.burst(*b.p[i], 6, 300, self.t, 0.3, hue=0.12, rng=self.rng)
        heat = min(1.0, self.t / 8); b.v[b.k == 0] += self.rng.normal(0, 140 * heat, (int((b.k == 0).sum()), 2)) * dt * 10
        b.step(dt)
        if self.popped.all() and self.end is None: self.end = self.t + 3.0; self.t_done = self.t; self.sound("ding", 0, 1)

    def draw(self, im, d, t):
        heat = min(1.0, t / 8)
        for k in range(3):                                         # жар снизу
            rr = R0 - k * 6; d.arc((C[0] - rr, C[1] - rr, C[0] + rr, C[1] + rr), 20, 160, fill=(255, 80 + 40 * k, 30, int(120 * heat)), width=8)
        ring(d, col=(255, 160, 60))
        b = self.b
        for i in range(len(b.p)):
            x, y = b.p[i]
            if b.k[i] == 0: blit(im, gloss((235, 170, 40), 14), x, y)
            else:
                r = b.r[i]; ph = i * 1.7
                for k in range(5):
                    a = ph + k * 1.26; ox, oy = math.cos(a) * r * 0.42, math.sin(a) * r * 0.42
                    blit(im, gloss((255, 248, 225), int(r * 1.15)), x + ox, y + oy)
                blit(im, gloss((240, 200, 110), int(r * 0.5)), x, y + r * 0.1)
        self.fx.draw(d, t, 3, 0.6)
        if getattr(self, "t_done", None): stamp(im, "FULL POT!", t, self.t_done, (960, 300), 110)

    def value(self): return f"{int(self.popped.sum())}/{self.n}"


def hex_grid(R=R0, hr=24):
    dx = hr * math.sqrt(3); pts = []
    for row in range(-30, 31):
        y = C[1] + row * hr * 1.5
        for col in range(-30, 31):
            x = C[0] + col * dx + (row % 2) * dx / 2
            if math.hypot(x - C[0], y - C[1]) < R - hr: pts.append((x, y))
    return np.array(pts)


@reg("lavaice")
class LavaIce(Mech):
    q = [[("LAVA", "o"), " vs ", ("ICE", "c")], ["Who takes"], ["the whole circle?"]]; label = "LAVA"; dur = 30.0

    def __init__(self, seed=1):
        super().__init__(seed); self.hr = 24; self.P = hex_grid(R0, self.hr); self.own = (self.P[:, 0] > C[0]).astype(int)   # 0 лава, 1 лёд
        self.balls = [[np.array([C[0] + 180, C[1] - 60.0]), np.array([520.0, 610.0]), 0], [np.array([C[0] - 180, C[1] + 60.0]), np.array([-560.0, -580.0]), 1]]
        self.flash = np.full(len(self.P), -9.0); self.puffs = []

    def step(self, dt):
        sp = 800 + 22 * self.t
        for p, v, k in self.balls:
            v *= sp / np.linalg.norm(v); p += v * dt; reflect_circle(p, v, 18)
            d = np.hypot(*(self.P - p).T); hit = np.nonzero((d < 18 + self.hr * 0.9) & (self.own != k))[0]
            if len(hit):
                j = hit[np.argmin(d[hit])]; self.own[j] = k; self.flash[j] = self.t
                n = (p - self.P[j]) / (d[j] + 1e-9); vn = v @ n
                if vn < 0: v -= 2 * vn * n
                self.sound("puh" if k == 0 else "tink", self.rng.integers(0, 10), 0.7 if k == 0 else 0.45)
                if k == 0: self.puffs.append([*self.P[j], self.t])
        self.puffs = [p for p in self.puffs if self.t - p[2] < 0.8]

    def hexpoly(self, x, y, r):
        return [(x + r * math.cos(math.pi / 6 + k * math.pi / 3), y + r * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]

    def draw(self, im, d, t):
        for i, (x, y) in enumerate(self.P):
            f = max(0.0, 1 - (t - self.flash[i]) / 0.4)
            if self.own[i] == 0: col = (255, int(90 + 60 * math.sin(t * 2 + x * 0.02)), 20)
            else: col = (140, 220, 255)
            col = tuple(int(c + (255 - c) * f) for c in col)
            d.polygon(self.hexpoly(x, y, self.hr - 2), fill=col + (235,), outline=(0, 0, 0, 255))
        for x, y, t0 in self.puffs:
            u = (t - t0) / 0.8; r = 10 + 40 * u; d.ellipse((x - r, y - r - 30 * u, x + r, y + r - 30 * u), fill=(230, 230, 240, int(120 * (1 - u))))
        ring(d, col=(255, 255, 255), w=4)
        blit(im, gloss((255, 120, 20), 36, 0.8), *self.balls[0][0]); blit(im, gloss((120, 220, 255), 36, 0.8), *self.balls[1][0])

    def value(self):
        lv = int((self.own == 0).sum()); return f"{lv} vs {len(self.own) - lv} ICE"


@reg("merge")
class Merge(Mech):
    q = [["Can merging orbs"], ["reach the ", ("MEGA ORB", "y"), "?"]]; label = "LEVEL"
    COLS = [(255, 90, 90), (255, 150, 50), (255, 214, 10), (130, 220, 60), (40, 200, 170), (60, 150, 255), (140, 100, 255), (220, 80, 220), (255, 120, 170), (255, 255, 255), (255, 214, 10)]

    def __init__(self, seed=1):
        super().__init__(seed); self.b = Balls(g=1300, e=0.15, ew=0.25); self.next = 0.3; self.best = 0; self.pops = []

    def rad(self, l): return 18 * 1.26 ** l

    def step(self, dt):
        b = self.b
        if self.t > self.next and self.t < self.dur - 4:
            l = int(self.rng.choice([0, 1, 1, 2, 2, 3, 4])); b.add([C[0] + self.rng.uniform(-150, 150), C[1] - 360], (self.rng.normal(0, 60), 0), self.rad(l), l)
            self.next += max(0.07, 0.16 - self.t * 0.004)
        b.step(dt)
        if len(b.p) > 1:
            from scipy.spatial import cKDTree
            pr = cKDTree(b.p).query_pairs(2 * b.r.max() + 1, output_type="ndarray"); gone = set()
            for i, j in pr:
                if i in gone or j in gone or b.k[i] != b.k[j] or b.k[i] >= 9: continue
                if np.hypot(*(b.p[i] - b.p[j])) < b.r[i] + b.r[j] + 1.5:
                    l = b.k[i] + 1; b.p[i] = (b.p[i] + b.p[j]) / 2; b.v[i] = (b.v[i] + b.v[j]) / 2 - [0, 120]; b.k[i] = l; b.r[i] = self.rad(l); gone.add(j)
                    self.best = max(self.best, l); self.sound("bloop", l * 2, 0.9); self.pops.append([*b.p[i], self.t, l])
                    if l == 9 and not hasattr(self, "t_done"): self.t_done = self.t; self.sound("ding", 0, 1); self.end = self.t + 2.5
            if gone: b.keep(np.array([k not in gone for k in range(len(b.p))]))
        self.pops = [p for p in self.pops if self.t - p[2] < 0.4]

    def draw(self, im, d, t):
        ring(d, col=(255, 214, 10), w=4); b = self.b
        for i in np.argsort(b.r):
            l = b.k[i]; blit(im, gloss(self.COLS[l], int(2 * b.r[i]), 0.25 if l >= 6 else 0), *b.p[i])
            if l >= 3:
                f = __import__("laser_ep").font(int(b.r[i] * 0.8)); s = str(2 ** l); w = d.textlength(s, font=f)
                ImageDraw.Draw(im, "RGBA").text((b.p[i][0] - w / 2, b.p[i][1] - b.r[i] * 0.5), s, font=f, fill=(255, 255, 255, 230), stroke_width=2, stroke_fill=(0, 0, 0, 160))
        for x, y, t0, l in self.pops:
            u = (t - t0) / 0.4; r = self.rad(l) * (1 + u); d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, int(200 * (1 - u))), width=4)
        if getattr(self, "t_done", None): stamp(im, "MEGA ORB!", t, self.t_done, (960, 250), 110)

    def value(self): return int(self.best)


@reg("paint")
class Paint(Mech):
    q = [["Can 3 balls paint"], ["the ", ("WHOLE", "y"), " circle?"]]; label = "PAINTED"

    def __init__(self, seed=1):
        super().__init__(seed); self.sc = 4; n = int(2 * R0 / self.sc); yy, xx = np.mgrid[0:n, 0:n]
        self.inside = np.hypot((xx + 0.5) * self.sc - R0, (yy + 0.5) * self.sc - R0) < R0 - 2; self.n_in = self.inside.sum()
        self.canvas = np.zeros((n, n, 3), np.float32); self.cov = np.zeros((n, n), bool); self.yy, self.xx = yy, xx
        self.balls = []; hues = (0.97, 0.55, 0.13)
        for k in range(3):
            a = self.rng.uniform(0, 2 * np.pi); self.balls.append([C + [math.cos(k * 2.1) * 150, math.sin(k * 2.1) * 150], np.array([math.cos(a), math.sin(a)]) * 1000, hues[k]])
        self.pct = 0.0; self.brush = 24.0

    def step(self, dt):
        self.brush = 24 + max(0.0, self.t - 12) * 3.2
        for p, v, h in self.balls:
            p += v * dt
            if reflect_circle(p, v, 16):
                a = self.rng.normal(0, 0.25); ca, sa = math.cos(a), math.sin(a); v[:] = [v[0] * ca - v[1] * sa, v[0] * sa + v[1] * ca]
                self.sound("brush", 0, 0.8)

    def frame(self, t):
        sc = self.sc; n = self.canvas.shape[0]
        for p, v, h in self.balls:
            cx, cy = (p[0] - C[0] + R0) / sc, (p[1] - C[1] + R0) / sc; r = self.brush / sc
            i0, i1, j0, j1 = int(max(0, cy - r)), int(min(n, cy + r + 1)), int(max(0, cx - r)), int(min(n, cx + r + 1))
            m = np.hypot(self.xx[i0:i1, j0:j1] - cx, self.yy[i0:i1, j0:j1] - cy) < r
            col = np.array(hsv(h + 0.05 * math.sin(t * 0.7), 0.75)) ; self.canvas[i0:i1, j0:j1][m] = self.canvas[i0:i1, j0:j1][m] * 0.3 + col * 0.7
            self.cov[i0:i1, j0:j1] |= m
        self.pct = (self.cov & self.inside).sum() / self.n_in * 100
        if self.pct >= 99.9 and self.end is None:
            self.cov[:] = True; self.pct = 100; self.end = t + 2.2; self.t_done = t; self.sound("ding", 0, 1)

    def draw(self, im, d, t):
        a = ((self.cov & self.inside) * 255).astype(np.uint8)
        lay = Image.fromarray(np.dstack([self.canvas.clip(0, 255).astype(np.uint8), a]), "RGBA").resize((int(2 * R0), int(2 * R0)), Image.BILINEAR)
        im.alpha_composite(lay, (int(C[0] - R0), int(C[1] - R0))); d = ImageDraw.Draw(im, "RGBA"); ring(d, col=(255, 255, 255), w=4)
        for p, v, h in self.balls: blit(im, gloss(hsv(h, 0.9), 34, 0.5), *p)
        if getattr(self, "t_done", None): stamp(im, "100%!", t, self.t_done, (960, 540), 150)

    def value(self): return f"{self.pct:.1f}%"

    def beds(self, n):
        from laser_ep import _bp, _rng, SR
        x = _bp(_rng.normal(0, 1, n), 3000, 8000) * (0.5 + 0.5 * np.sin(np.arange(n) / SR * 13) ** 2) * 0.08; return [x]


@reg("balloons")
class Balloons(Mech):
    q = [["Every balloon grows"], ["until it ", ("POPS", "r"), ". How many?"]]; label = "POPPED"

    def __init__(self, seed=1):
        super().__init__(seed); self.b = Balls(g=-90, e=0.2, ew=0.2, drag=1.5); self.popped = 0; self.conf = []
        for _ in range(10): self.spawn()

    def spawn(self):
        a = self.rng.uniform(0, 2 * np.pi); rr = self.rng.uniform(0, 250)
        self.b.add([C[0] + math.cos(a) * rr, C[1] + math.sin(a) * rr], (0, 0), 12, int(self.rng.integers(0, 12)))
        self.b.lim = getattr(self.b, "lim", []) + [self.rng.uniform(70, 150)]; self.dur = 30.0

    def step(self, dt):
        b = self.b; rate = 18 + self.t * 2.2; b.r += rate * dt * self.rng.uniform(0.6, 1.4, len(b.r)); b.step(dt)
        lim = np.array(b.lim); dist = np.hypot(*(b.p - C).T); squeeze = dist + b.r > R0 + 4
        pop = (b.r > lim) | squeeze
        for i in np.nonzero(pop)[0]:
            self.popped += 1; self.sound("wrap", self.rng.integers(0, 12), 1.0); self.conf.append([*b.p[i], b.r[i], self.t, b.k[i]])
            self.fx.burst(*b.p[i], 14, b.r[i] * 6, self.t, 0.5, hue=b.k[i] / 12, rng=self.rng)
        if pop.any():
            keep = ~pop; b.keep(keep); b.lim = list(lim[keep])
            for _ in range(int(pop.sum())): self.spawn()

    def draw(self, im, d, t):
        ring(d, col=(255, 120, 200), w=4); b = self.b
        for i in range(len(b.p)):
            x, y = b.p[i]; r = b.r[i]; col = hsv(b.k[i] / 12, 0.7)
            d.line((x, y + r, x + 6 * math.sin(t * 3 + i), y + r + 34), fill=(230, 230, 240, 160), width=2)
            d.polygon([(x - 6, y + r + 6), (x + 6, y + r + 6), (x, y + r - 3)], fill=col + (255,))
            blit(im, gloss(col, int(2 * r)), x, y)
        for x, y, r, t0, k in self.conf:
            u = (t - t0) / 0.25
            if u < 1: d.ellipse((x - r * (1 + u * 0.4), y - r * (1 + u * 0.4), x + r * (1 + u * 0.4), y + r * (1 + u * 0.4)), outline=(255, 255, 255, int(200 * (1 - u))), width=3)
        self.conf = [c for c in self.conf if t - c[3] < 0.3]
        self.fx.draw(d, t, 4, 0.7)

    def value(self): return self.popped


@reg("blackhole")
class BlackHole(Mech):
    q = [["Can a ", ("BLACK HOLE", "p")], ["eat ", ("3,000", "y"), " stars?"]]; label = "STARS"

    def __init__(self, seed=1):
        super().__init__(seed); n = 3000; r = self.rng.uniform(80, R0 - 10, n) ** 1.0; a = self.rng.uniform(0, 2 * np.pi, n)
        self.p = np.c_[C[0] + np.cos(a) * r, C[1] + np.sin(a) * r]; vt = np.sqrt(4e6 / r) * self.rng.uniform(0.9, 1.05, n)
        self.v = np.c_[-np.sin(a) * vt, np.cos(a) * vt]; self.h = self.rng.uniform(0, 1, n); self.eaten = 0; self.n0 = n; self.br = 18.0; self.sub = 2; self.dur = 28.0
        self.col = np.array([hsv(h, 0.55) for h in self.h], np.uint8); self.lastq = 0; self.spd = self.rng.uniform(0.75, 1.25, n)

    def step(self, dt):
        if not len(self.p): return
        d = self.p - C; r = np.hypot(d[:, 0], d[:, 1]) + 1e-6; a = np.arctan2(d[:, 1], d[:, 0])
        r = r - dt * (3 + 1.15 * self.t) * np.sqrt(420 / r) * self.spd          # спираль внутрь, ускоряется
        a = a + dt * np.sqrt(1.4e6 * (1 + self.eaten / 1500) / r ** 3)
        self.p = np.c_[C[0] + np.cos(a) * r, C[1] + np.sin(a) * r]
        eat = r < self.br
        if eat.any():
            k = int(eat.sum()); self.eaten += k; m = ~eat; self.p, self.v, self.h, self.col, self.spd = self.p[m], self.v[m], self.h[m], self.col[m], self.spd[m]
            self.br = 18 + math.sqrt(self.eaten) * 0.9
            if self.rng.random() < 0.35: self.lastq = (self.lastq + int(self.rng.integers(1, 4))) % 12; self.sound("chime", self.lastq, 0.5)
        if not len(self.p) and self.end is None: self.end = self.t + 2.5; self.t_done = self.t; self.sound("boom", 0, 0.8)

    def draw(self, im, d, t):
        arr = np.zeros((H, W, 4), np.uint8)
        if len(self.p):
            x = self.p[:, 0].astype(int); y = self.p[:, 1].astype(int); m = (x > 1) & (x < W - 2) & (y > 1) & (y < H - 2)
            for ox, oy in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (0, -1)):
                arr[y[m] + oy, x[m] + ox, :3] = self.col[m]; arr[y[m] + oy, x[m] + ox, 3] = 255
        im.alpha_composite(Image.fromarray(arr, "RGBA"))
        r = self.br
        for k in range(4):
            rr = r * (1.6 + k * 0.5); d.ellipse((C[0] - rr, C[1] - rr * 0.45, C[0] + rr, C[1] + rr * 0.45), outline=hsv(0.08 - k * 0.02, 0.8) + (int(180 - 35 * k),), width=max(2, int(r * 0.12)))
        blit(im, glow_dot((255, 140, 60), r * 1.3), *C); d = ImageDraw.Draw(im, "RGBA")
        d.ellipse((C[0] - r, C[1] - r, C[0] + r, C[1] + r), fill=(0, 0, 0, 255), outline=(255, 200, 120, 255), width=2)
        if getattr(self, "t_done", None): stamp(im, "ALL EATEN!", t, self.t_done, (960, 250), 110)

    def value(self): return len(self.p)


@reg("sides")
class Sides(Mech):
    q = [["Every bounce adds"], ["a ", ("SIDE", "y"), ". Can it become"], ["a ", ("CIRCLE", "c"), "?"]]; label = "SIDES"

    def __init__(self, seed=1):
        super().__init__(seed); self.N = 3; self.p = C + [0.0, -60]; self.v = np.array([260.0, 0]); self.trail = []; self.rot = 0.0; self.flash = -9; self.mel = [0, 4, 7, 12, 7, 4, 2, 5, 9, 12, 9, 5]

    def poly(self, N=None):
        N = N or self.N; R = 420; return [(C[0] + R * math.cos(self.rot + -math.pi / 2 + k * 2 * math.pi / N), C[1] + R * math.sin(self.rot - math.pi / 2 + k * 2 * math.pi / N)) for k in range(N)]

    def step(self, dt):
        self.rot += dt * 0.15; self.v[1] += 1000 * dt; self.p += self.v * dt; r = 22
        P = self.poly()
        for k in range(self.N):
            a, b = np.array(P[k]), np.array(P[(k + 1) % self.N]); e = b - a; n = np.array([e[1], -e[0]]) / np.linalg.norm(e)
            if n @ (C - a) < 0: n = -n                                         # нормаль внутрь
            dist = (self.p - a) @ n
            if dist < r:
                self.p += n * (r - dist); vn = self.v @ n
                if vn < 0:
                    self.v -= 2 * vn * n; sp = np.linalg.norm(self.v); self.v *= max(sp, 900) / sp
                    if self.N < 100:
                        self.N += 1
                    self.sound("note", self.mel[self.N % 12] + 12 * ((self.N // 12) % 2), 1.0); self.flash = self.t
                    if self.N == 100 and self.end is None: self.end = self.t + 2.5; self.t_done = self.t; self.sound("ding", 0, 1)
                break

    def frame(self, t): self.trail = (self.trail + [tuple(self.p)])[-26:]

    def draw(self, im, d, t):
        f = max(0.0, 1 - (t - self.flash) / 0.25); col = tuple(int(c + (255 - c) * f) for c in hsv(self.N / 40, 0.75))
        P = self.poly(); d.polygon(P, outline=col + (255,), width=6)
        for i, q in enumerate(self.trail):
            u = i / len(self.trail); rr = 22 * u; d.ellipse((q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr), fill=hsv(self.N / 40 + 0.5, 0.6) + (int(120 * u),))
        blit(im, gloss((255, 255, 255), 44, 0.7), *self.p)
        if getattr(self, "t_done", None): stamp(im, "CIRCLE!", t, self.t_done, (960, 540), 130)

    def value(self): return self.N
