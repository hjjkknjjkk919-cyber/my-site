"""Механики 10–17: домино-спираль, ракета, воздушный шар, клетка, радужная сортировка, лабиринт, граната."""
import math
import numpy as np
from PIL import Image, ImageDraw
from laser_ep import Mech, reg, Balls, gloss, blit, glow_dot, hsv, stamp, font, C, R0, FPS, W, H, _bp, _lp, _rng, SR
from mech_a import ring, reflect_circle


@reg("domino")
class Domino(Mech):
    q = [[("700", "y"), " dominoes"], ["in a ", ("SPIRAL", "m"), "."], ["Will the chain", " reach the end?"]]; label = "FALLEN"

    def __init__(self, seed=1):
        super().__init__(seed); n = 700; s = np.linspace(0, 1, n); th = 2 * np.pi * 6.2 * np.sqrt(s) + 0.3; r = 30 + 380 * np.sqrt(s)
        self.pos = np.c_[C[0] + r * np.cos(th), C[1] + r * np.sin(th)]
        tg = np.gradient(self.pos, axis=0); self.dir = tg / np.linalg.norm(tg, axis=1)[:, None]
        self.n = n; self.fall = np.zeros(n); self.k = 0; self.speed = 14.0
        # ставим «маленьких мотивированных» доминошек по цвету радуги
        self.col = [hsv(i / n * 2.0, 0.75) for i in range(n)]
        self.dur = 33.0

    def step(self, dt):
        if self.t < 1.0: return
        self.speed = min(60.0, 14 + (self.t - 1) * 2.0)
        i = np.nonzero((self.fall > 0) & (self.fall < 1))[0]
        self.fall[i] = np.minimum(1, self.fall[i] + dt * self.speed)
        nxt = int((self.fall >= 0.55).sum())
        if nxt < self.n and self.fall[nxt] == 0:
            self.fall[nxt] = 1e-3
            if nxt % 2 == 0: self.sound("clack", int(self.rng.integers(0, 12)), 0.8)
        if self.fall[-1] >= 1 and self.end is None: self.end = self.t + 2.5; self.t_done = self.t; self.sound("ding", 0, 1)

    def draw(self, im, d, t):
        for i in range(self.n):
            x, y = self.pos[i]; dx, dy = self.dir[i]; f = self.fall[i]; nx, ny = -dy, dx
            L = 13; Wd = 3 + 3 * f; sh = f * 9                            # стоит поперёк, падает вдоль пути
            cx, cy = x + dx * sh, y + dy * sh; ax = (nx * (1 - f) + dx * f); ay = (ny * (1 - f) + dy * f)
            nn = math.hypot(ax, ay) or 1; ax, ay = ax / nn, ay / nn; bx, by = -ay, ax
            Lx = L * (1 - 0.15 * f)
            pts = [(cx + ax * Lx + bx * Wd, cy + ay * Lx + by * Wd), (cx - ax * Lx + bx * Wd, cy - ay * Lx + by * Wd),
                   (cx - ax * Lx - bx * Wd, cy - ay * Lx - by * Wd), (cx + ax * Lx - bx * Wd, cy + ay * Lx - by * Wd)]
            col = self.col[i] if f > 0 else (90, 90, 100)
            d.polygon(pts, fill=col + (255,), outline=(255, 255, 255, 120 if f == 0 else 200))
        if getattr(self, "t_done", None): stamp(im, "CHAIN DONE!", t, self.t_done, (960, 540), 110)

    def value(self): return int((self.fall >= 1).sum())


@reg("rocket")
class Rocket(Mech):
    q = [["Fill the ", ("ROCKET", "r")], ["with ", ("300", "y"), " fuel balls"], ["to launch it!"]]; label = "FUEL"

    def __init__(self, seed=1):
        super().__init__(seed); self.rect = (850, 330, 1070, 900); self.b = Balls(g=1300, e=0.2, ew=0.3, rect=self.rect)
        self.next = 0.5; self.need = 300; self.dy = 0.0; self.launch = None; self.flame = []; self.dur = 27.0

    def step(self, dt):
        if self.launch is None:
            if self.t > self.next and len(self.b.p) < self.need:
                for _ in range(2 if self.t > 8 else 1):
                    self.b.add([960 + self.rng.uniform(-60, 60), 345], (self.rng.normal(0, 80), 300), 9.5, int(self.rng.integers(0, 3)))
                self.next += max(0.035, 0.11 - self.t * 0.005)
                self.sound("click", int(self.rng.integers(0, 10)), 0.6)
            self.b.step(dt)
            if len(self.b.p) >= self.need and self.t > self.next + 0.8: self.launch = self.t + 3.0; self.sound("tyk", 0, 1)
        else:
            u = self.t - self.launch
            if u > 0:
                if not hasattr(self, "woosh"): self.woosh = 1; self.sound("whoosh", 0, 1.0); self.sound("boom", 0, 0.7)
                self.dy = -0.5 * 900 * u * u
                self.b.p[:, 1] += 0  # шарики едут вместе с ракетой (сдвиг в отрисовке)
                if self.end is None and self.dy < -1500: self.end = self.t + 0.6

    def rocket_poly(self, oy):
        x0, y0, x1, y1 = self.rect; cx = (x0 + x1) / 2
        body = [(x0 - 10, y0 + oy), (x1 + 10, y0 + oy), (x1 + 10, y1 + 10 + oy), (x0 - 10, y1 + 10 + oy)]
        nose = [(x0 - 10, y0 + oy), (cx, y0 - 170 + oy), (x1 + 10, y0 + oy)]
        finl = [(x0 - 10, y1 - 120 + oy), (x0 - 90, y1 + 60 + oy), (x0 - 10, y1 + 10 + oy)]
        finr = [(x1 + 10, y1 - 120 + oy), (x1 + 90, y1 + 60 + oy), (x1 + 10, y1 + 10 + oy)]
        return body, nose, finl, finr

    def draw(self, im, d, t):
        oy = self.dy; shake = 0
        if self.launch is not None and t > self.launch - 1.5: shake = math.sin(t * 90) * (3 if t < self.launch else 6)
        oy += 0; body, nose, finl, finr = self.rocket_poly(oy)
        body = [(x + shake, y) for x, y in body]
        if self.launch is not None and t > self.launch - 0.6:                           # пламя
            x0, y0, x1, y1 = self.rect
            for k in range(14):
                fl = (t * 7 + k * 0.37) % 1; w_ = 60 * (1 - fl); yy = y1 + 30 + oy + fl * (260 + 200 * (t > self.launch))
                d.ellipse((960 - w_ + shake, yy - w_, 960 + w_ + shake, yy + w_), fill=hsv(0.02 + fl * 0.12, 0.9) + (int(200 * (1 - fl)),))
        for P, col in ((finl, (255, 60, 80)), (finr, (255, 60, 80)), (nose, (255, 60, 80))):
            d.polygon(P, fill=col + (255,), outline=(255, 255, 255, 255))
        d.polygon(body, outline=(255, 255, 255, 255), fill=(20, 22, 34, 255), width=6)
        x0, y0, x1, y1 = self.rect
        fill = len(self.b.p) / self.need
        for i in range(len(self.b.p)):
            x, y = self.b.p[i]; blit(im, gloss(((255, 150, 40), (255, 214, 10), (255, 90, 60))[self.b.k[i]], 19), x + shake, y + oy)
        d = ImageDraw.Draw(im, "RGBA"); d.ellipse((935 + shake, 230 + oy, 985 + shake, 280 + oy), fill=(120, 210, 255, 255), outline=(255, 255, 255, 255), width=4)
        if self.launch is not None and self.launch - 3 < t < self.launch:
            stamp(im, str(int(math.ceil(self.launch - t))), t, self.launch - math.ceil(self.launch - t), (1450, 540), 170)
        if self.launch is not None: stamp(im, "LIFTOFF!", t, self.launch, (1450, 540), 110)
        if self.launch is None and len(self.b.p) < 2: d.polygon([(930, 200), (990, 200), (960, 250)], fill=(255, 214, 10, 200))

    def value(self): return f"{min(100, int(len(self.b.p) / self.need * 100))}%"


@reg("hotair")
class HotAir(Mech):
    q = [["Heat ", ("400", "y"), " gas balls."], ["Will the ", ("BALLOON", "r")], ["take off?"]]; label = "TEMP"

    def __init__(self, seed=1):
        super().__init__(seed); n = 400; self.R = 190.0; self.c = np.array([960.0, 470.0]); a = self.rng.uniform(0, 2 * np.pi, n); r = np.sqrt(self.rng.uniform(0, 1, n)) * (self.R - 10)
        self.p = np.c_[self.c[0] + np.cos(a) * r, self.c[1] + np.sin(a) * r]; ang = self.rng.uniform(0, 2 * np.pi, n); self.v = np.c_[np.cos(ang), np.sin(ang)] * 120
        self.burn = []; self.lift = 0.0; self.vy = 0.0; self.temp = 20.0; self.sub = 2; self.burner = 0.0; self.blog = []

    def step(self, dt):
        on = (self.t % 3.0) < 1.9 and self.t > 1.0; self.burner = 1.0 if on else 0.0
        sp = np.hypot(*self.v.T); self.temp = 20 + (sp.mean() - 120) * 0.45
        self.R = 190 + max(0, self.temp - 20) * 0.55; self.R = min(self.R, 330)
        self.p += self.v * dt; d = self.p - self.c; dist = np.hypot(*d.T); out = dist > self.R - 5
        if out.any():
            n = d[out] / dist[out, None]; vn = np.einsum("ij,ij->i", self.v[out], n); vv = self.v[out]; vv -= (2 * np.maximum(vn, 0))[:, None] * n; self.v[out] = vv
            self.p[out] = self.c + n * (self.R - 5)
        if on:
            hot = (self.p[:, 1] > self.c[1] + self.R * 0.55) & (np.abs(self.p[:, 0] - self.c[0]) < 90)
            self.v[hot] *= 1 + 1.1 * dt
        self.v *= 1 - 0.015 * dt
        if self.temp > 140: self.vy -= (self.temp - 140) * 0.7 * dt
        self.vy *= 1 - 0.3 * dt; self.lift += self.vy * dt
        if self.lift < -900 and self.end is None: self.end = self.t + 0.5
        if self.temp > 140 and not hasattr(self, "t_up"): self.t_up = self.t; self.sound("ding", 0, 1)

    def frame(self, t): self.blog.append(self.burner)

    def draw(self, im, d, t):
        oy = self.lift; c = self.c + [0, oy]; R = self.R
        for k in range(8):                                           # дольки купола
            a0 = -90 + (k - 4) * 22.5
        d.ellipse((c[0] - R, c[1] - R * 1.08, c[0] + R, c[1] + R), fill=(40, 10, 20, 160), outline=(255, 80, 90, 255), width=6)
        for k in range(-3, 4):
            w_ = R * abs(math.cos(k * 0.42)); d.arc((c[0] - w_, c[1] - R * 1.08, c[0] + w_, c[1] + R), -90 - 90, -90 + 90 if False else 270, fill=(255, 80, 90, 70), width=2)
        sp = np.hypot(*self.v.T)
        for i in range(len(self.p)):
            h = 0.62 - min(0.62, (sp[i] - 80) / 900); x, y = self.p[i]
            blit(im, gloss(hsv(h, 0.85), 12), x, y + oy)
        by = c[1] + R + 90; d = ImageDraw.Draw(im, "RGBA")
        for sx in (-1, 1): d.line((c[0] + sx * R * 0.55, c[1] + R * 0.82, c[0] + sx * 45, by), fill=(220, 200, 170, 255), width=3)
        d.rounded_rectangle((c[0] - 50, by, c[0] + 50, by + 60), 8, fill=(150, 95, 50, 255), outline=(255, 210, 160, 255), width=3)
        if self.burner:
            for k in range(6):
                fl = (t * 8 + k / 6) % 1; ww = 26 * (1 - fl); yy = c[1] + R - 10 - fl * 120
                d.ellipse((c[0] - ww, yy - ww, c[0] + ww, yy + ww), fill=hsv(0.03 + 0.1 * fl, 0.9) + (int(220 * (1 - fl)),))
        if getattr(self, "t_up", None): stamp(im, "LIFTOFF!", t, self.t_up, (1450, 400), 100)

    def value(self): return f"{max(20, int(self.temp))}°C"

    def beds(self, n):
        b = np.repeat(np.array(self.blog), int(SR / FPS) + 1)[:n]; b = np.r_[b, np.zeros(max(0, n - len(b)))]
        roar = _lp(_rng.normal(0, 1, n), 500) * 2.0 + _bp(_rng.normal(0, 1, n), 800, 2500) * 0.3
        return [roar * _lp(b, 8) * 0.35]


@reg("cage")
class Cage(Mech):
    q = [["Each hit shrinks"], ["the ", ("CIRCLE", "c"), ". Can it"], [("TRAP", "r"), " the ball?"]]; label = "RADIUS"

    def __init__(self, seed=1):
        super().__init__(seed); self.R = R0; self.p = C + [80.0, -150]; self.v = np.array([380.0, 0.0]); self.r = 22.0; self.hits = 0; self.trail = []; self.flash = -9

    def step(self, dt):
        if self.end is not None: return
        self.v[1] += 1500 * dt; self.p += self.v * dt
        dd = self.p - C; dist = math.hypot(*dd)
        if dist + self.r > self.R:
            n = dd / dist; self.p[:] = C + n * (self.R - self.r); vn = self.v @ n
            if vn > 0:
                self.v -= 2 * vn * n; sp = np.linalg.norm(self.v); self.v *= max(sp, 950) / sp
                self.hits += 1; self.R = max(self.r + 4, self.R * 0.988 - 0.4); self.r += 0.08; self.flash = self.t
                self.sound("tyk", min(23, self.hits // 4), 1.0)
                if self.R <= self.r + 6: self.end = self.t + 2.5; self.t_done = self.t; self.sound("ding", 0, 1)

    def frame(self, t): self.trail = (self.trail + [tuple(self.p)])[-20:]

    def draw(self, im, d, t):
        f = max(0.0, 1 - (t - self.flash) / 0.2); col = tuple(int(c + (255 - c) * f) for c in (90, 200, 250))
        for k in range(1, 4): rr = self.R + k * 14; d.ellipse((C[0] - rr, C[1] - rr, C[0] + rr, C[1] + rr), outline=col + (60 // k,), width=3)
        ring(d, self.R, col, 7)
        for i, q in enumerate(self.trail):
            u = i / len(self.trail); rr = self.r * u; d.ellipse((q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr), fill=(255, 90, 120, int(110 * u)))
        blit(im, gloss((255, 70, 100), int(2 * self.r), 0.5), *self.p)
        if getattr(self, "t_done", None): stamp(im, "TRAPPED!", t, self.t_done, (960, 300), 120)

    def value(self): return int(self.R)


@reg("sort")
class RainbowSort(Mech):
    q = [["Can it sort"], [("360", "y"), " colors into"], ["a ", ("RAINBOW", "m"), "?"]]; label = "SORTED"

    def __init__(self, seed=1):
        super().__init__(seed); self.n = 360; self.a = self.rng.permutation(self.n); self.i = 0; self.lo, self.hi = 0, self.n - 1; self.dirn = 1
        self.active = 0; self.done = False; self.swaps = 0; self.sub = 1; self.gap = self.n

    def step(self, dt):
        if self.done or self.t < 1.0: return
        for _ in range(5):                                                # «расчёска»: зазор сжимается до 1
            if self.i + self.gap >= self.n:
                self.i = 0
                if self.gap == 1 and not getattr(self, "sw_pass", 0):
                    self.done = True; self.t_done = self.t; self.end = self.t + 3.0; self.sound("ding", 0, 1); return
                self.gap = max(1, int(self.gap / 1.25)); self.sw_pass = 0
            j = self.i + self.gap
            if self.a[self.i] > self.a[j]:
                self.a[self.i], self.a[j] = self.a[j], self.a[self.i]; self.swaps += 1; self.sw_pass = 1
                if self.swaps % 3 == 0: self.sound("tick", int(self.a[self.i] / self.n * 12), 0.5)
            self.active = self.i; self.i += 1

    def draw(self, im, d, t):
        for k in range(self.n):
            ang = -math.pi / 2 + k * 2 * math.pi / self.n; v = self.a[k]; col = hsv(v / self.n, 0.85)
            r0, r1 = 110, 200 + 220 * (0.35 + 0.65 * v / self.n)
            hi = abs(k - self.active) < 2 and not self.done
            d.line((C[0] + r0 * math.cos(ang), C[1] + r0 * math.sin(ang), C[0] + r1 * math.cos(ang), C[1] + r1 * math.sin(ang)), fill=(255, 255, 255, 255) if hi else col + (255,), width=5)
        if self.done:
            u = min(1.0, (t - self.t_done) / 1.2); a0 = -90; d.pieslice((C[0] - 100, C[1] - 100, C[0] + 100, C[1] + 100), a0, a0 + 360 * u, fill=(255, 255, 255, 40))
            stamp(im, "RAINBOW!", t, self.t_done, (960, 540), 90)

    def value(self):
        s = int((self.a == np.arange(self.n)).sum()) if self.done else int((np.diff(self.a) > 0).sum() / (self.n - 1) * 100)
        return "100%" if self.done else f"{s}%"


@reg("maze")
class Maze(Mech):
    q = [[("WATER", "c"), " finds its way."], ["Will it fill"], ["every ", ("DEAD END", "y"), "?"]]; label = "DEAD ENDS"

    def __init__(self, seed=1):
        super().__init__(seed); N = 29; self.N = N; g = np.ones((N, N), bool)   # True = стена
        st = [(1, 1)]; g[1, 1] = False; rng = self.rng
        while st:
            y, x = st[-1]; nb = [(y + dy, x + dx, dy, dx) for dy, dx in ((0, 2), (2, 0), (0, -2), (-2, 0)) if 0 < y + dy < N - 1 and 0 < x + dx < N - 1 and g[y + dy, x + dx]]
            if not nb: st.pop(); continue
            ny, nx, dy, dx = nb[rng.integers(len(nb))]; g[y + dy // 2, x + dx // 2] = False; g[ny, nx] = False; st.append((ny, nx))
        self.g = g; cell = 26; self.cell = cell; self.x0, self.y0 = C[0] - N * cell / 2, C[1] - N * cell / 2
        from collections import deque
        dist = np.full((N, N), -1); s = (1, N // 2 if (N // 2) % 2 == 1 else N // 2 - 1); g[0, s[1]] = False; s0 = (0, s[1]); dist[s0] = 0; q = deque([s0])
        while q:
            y, x = q.popleft()
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < N and 0 <= xx < N and not g[yy, xx] and dist[yy, xx] < 0: dist[yy, xx] = dist[y, x] + 1; q.append((yy, xx))
        self.dist = dist; self.dmax = dist.max()
        free = (~g) & (dist >= 0); deg = sum(np.roll(free, sh, ax) for sh, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)))
        self.dead = [(y, x) for y, x in zip(*np.nonzero(free & (deg == 1))) if (y, x) != s0]; self.filled = set(); self.front = 0.0

    def step(self, dt):
        if self.t < 0.8: return
        self.front += dt * (self.dmax / 19.0)
        for y, x in self.dead:
            if (y, x) not in self.filled and self.dist[y, x] <= self.front:
                self.filled.add((y, x)); self.sound("plip", int(self.rng.integers(0, 12)), 0.9)
        if self.front > self.dmax + 2 and self.end is None: self.end = self.t + 2.5; self.t_done = self.t; self.sound("ding", 0, 1)

    def draw(self, im, d, t):
        c = self.cell; N = self.N
        arr = np.zeros((N, N, 4), np.uint8); fr = self.front
        wet = (self.dist >= 0) & (self.dist <= fr)
        hue = (self.dist / max(1, self.dmax)) * 0.8 + 0.5
        for y, x in zip(*np.nonzero(wet)):
            col = hsv(hue[y, x], 0.75, 1.0 if fr - self.dist[y, x] < 2 else 0.85); arr[y, x] = col + (255,)
        arr[self.g] = (40, 42, 60, 255)
        lay = Image.fromarray(arr, "RGBA").resize((N * c, N * c), Image.NEAREST); im.alpha_composite(lay, (int(self.x0), int(self.y0)))
        for y, x in self.dead:
            cx, cy = self.x0 + (x + 0.5) * c, self.y0 + (y + 0.5) * c
            if (y, x) in self.filled: d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(255, 255, 255, 230))
            else: d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), outline=(255, 214, 10, 255), width=2)
        d.rectangle((self.x0 - 4, self.y0 - 4, self.x0 + N * c + 4, self.y0 + N * c + 4), outline=(120, 200, 255, 255), width=4)
        if getattr(self, "t_done", None): stamp(im, "ALL FILLED!", t, self.t_done, (960, 540), 110)

    def value(self): return f"{len(self.filled)}/{len(self.dead)}"

    def beds(self, n):
        x = _lp(_rng.normal(0, 1, n), 900) * 0.6 + _bp(_rng.normal(0, 1, n), 1500, 4000) * 0.15
        t = np.arange(n) / SR; env = np.clip((t - 0.8) / 0.5, 0, 1) * np.clip(((self.t_done if hasattr(self, "t_done") else 99) + 0.5 - t) / 0.5, 0, 1)
        return [x * env * 0.12]


@reg("pomegranate")
class Pomegranate(Mech):
    q = [["Slice a ", ("POMEGRANATE", "r")], ["with a ", ("LASER", "r"), "."], ["How many seeds?"]]; label = "SEEDS"

    def __init__(self, seed=1):
        super().__init__(seed); self.b = Balls(g=1300, e=0.2, ew=0.3); self.fr = 230.0; self.cuts = [2.0, 5.0, 8.0, 11.0, 14.0]; self.ci = 0
        self.inner = 420; self.burst = None; self.slashes = []; self.halves = 0

    def step(self, dt):
        if self.ci < len(self.cuts) and self.t > self.cuts[self.ci]:
            ang = self.rng.uniform(0, np.pi); self.slashes.append((self.t, ang)); self.ci += 1
            self.sound("squish", 0, 1.0); n = 50 if self.ci < len(self.cuts) else 220
            k = np.arange(n); a = ang + self.rng.choice([0, np.pi], n) + self.rng.normal(0, 0.25, n)
            r = self.rng.uniform(0, self.fr * 0.8, n); pos = np.c_[C[0] + np.cos(ang) * self.rng.uniform(-150, 150, n), C[1] - 60 + np.sin(ang) * self.rng.uniform(-150, 150, n)]
            self.b.add(pos, np.c_[np.cos(a + np.pi / 2), np.sin(a + np.pi / 2)] * self.rng.uniform(200, 700, (n, 1)), 9, 0)
            if self.ci == len(self.cuts): self.burst = self.t; self.sound("boom", 0, 0.5)
        if len(self.b.p):
            n0 = len(self.b.imp); self.b.step(dt)
            if self.b.imp and self.rng.random() < 0.15: self.sound("pam", int(self.rng.integers(6, 12)), 0.25)
        if self.burst and self.t > self.burst + 6 and self.end is None: self.end = self.t + 1.5

    def draw(self, im, d, t):
        ring(d, col=(255, 90, 120), w=4)
        if self.burst is None or t - self.burst < 0.4:
            k = 1.0 if self.burst is None else 1 - (t - self.burst) / 0.4; R = self.fr * (0.6 + 0.4 * k)
            if k > 0:
                blit(im, gloss((200, 30, 60), int(2 * R)), C[0], C[1] - 60); d = ImageDraw.Draw(im, "RGBA")
                for j in range(5):
                    a = -math.pi / 2 + (j - 2) * 0.28; d.polygon([(C[0] + math.cos(a) * 30, C[1] - 60 - R + 10), (C[0] + math.cos(a) * 60 + math.sin(a) * 20, C[1] - 60 - R - 50), (C[0] + math.cos(a) * 60 + 18, C[1] - 60 - R + 6)], fill=(170, 30, 50, 255))
                for t0, ang in self.slashes:
                    dx, dy = math.cos(ang) * R, math.sin(ang) * R; d.line((C[0] - dx, C[1] - 60 - dy, C[0] + dx, C[1] - 60 + dy), fill=(255, 230, 200, 255), width=4)
        for t0, ang in self.slashes:                                     # вспышка лазерного разреза
            u = (t - t0) / 0.35
            if 0 <= u < 1:
                L = 520; dx, dy = math.cos(ang) * L, math.sin(ang) * L; s = -1 + 2 * min(1, u * 2.5)
                d.line((C[0] - dx, C[1] - 60 - dy, C[0] + dx * s, C[1] - 60 + dy * s), fill=(255, 40, 70, int(255 * (1 - u))), width=10)
                d.line((C[0] - dx, C[1] - 60 - dy, C[0] + dx * s, C[1] - 60 + dy * s), fill=(255, 230, 235, int(255 * (1 - u))), width=3)
        for i in range(len(self.b.p)): blit(im, gloss((230, 25, 60), 18), *self.b.p[i])

    def value(self): return len(self.b.p)
