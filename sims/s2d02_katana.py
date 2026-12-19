"""s2d02 №1 — Сакура-Катана ×2 (30 с, 2D). Физика — CircleSim из s2d (HookWorld), графика/камера/звук — свои, уютные.
Запуск: python3 s2d02_katana.py render [out.mp4] [fps]   |   python3 s2d02_katana.py probe   (замер роста без рендера)"""
import math, subprocess, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import s2d as S
import audio9d as A
from vine_ring import vine_ring
from liquid_glass import LiquidGlass
from engine import W, H, CX, CY, R0

C = np.array([CX, CY], float)
DUR = 30.0
BG_IN, BG_OUT = np.array([30, 36, 72]), np.array([8, 10, 26])          # тёплый индиго → слива
MOCHI = [(255, 214, 190), (255, 190, 200), (255, 170, 185), (255, 228, 205), (250, 160, 190), (255, 200, 170)]
SAKURA, GOLD, CREAM = (255, 170, 200), (255, 205, 120), (255, 240, 225)
CAP_CIRCLE = 9000                                                      # в круге; дальше — разлив до 99,999


# ---------------- физика ----------------
class KatanaSim(S.CircleSim):
    q = [["Each ball the"], [("KATANA", "m"), " cuts"], ["splits in 2."], ["Can ONE ball make ", ("99,999", "y"), "?"]]
    tune = None; r0 = 22.0; v0 = 720.0; full_frac = 0.8; cap = CAP_CIRCLE
    def setup(self):
        self.th = -math.pi / 2 - 0.55; self.om = 0.0; self.L = R0 - 8; self.vt = 0.0; self.ev9 = []
        self.squash = np.zeros(1); self.sq_n = np.zeros((1, 2)); self.cuts = []
        self.w.add(C + [150, -R0 + 60], [0, 0], self.r0, 0); self.cd = np.zeros(1); self.dropping = True
    def _grow(self, n):
        if len(self.squash) < n:
            k = n - len(self.squash); self.squash = np.r_[self.squash, np.zeros(k)]; self.sq_n = np.r_[self.sq_n, np.zeros((k, 2))]
    def substep(self, w, dt):
        self._grow(len(w.p))
        self.squash = np.maximum(0, self.squash - dt * 5.5)
        if self.dropping:                                              # крючок: моти падает сверху прямо под клинок
            w.v[0] = [0, 0]; w.p[0, 1] += 520 * dt
            if w.p[0, 1] > CY - 150: self.dropping = False; w.v[0] = np.array([-0.15, 1.0]) * self.v0
            self.cd -= dt; return
        super().substep(w, dt)
    def mech(self, w, dt):
        self.om = min(4.6, self.om + 30 * dt); self.th += self.om * dt
        u = np.array([math.cos(self.th), math.sin(self.th)]); n = np.array([-u[1], u[0]])
        rel = w.p - C; al = rel @ u; pe = np.abs(rel @ n)
        hit = np.where((al > 40) & (al < self.L) & (pe < w.r + 6) & (self.cd[: len(w.p)] <= 0))[0][: max(0, self.cap - w.n)]
        if len(hit):
            p0 = w.p[hit].copy()
            S.split_on_blade(self, w, hit, n, k_r=0.8, rmin=3.4)
            for p in p0[:4]: self.cuts.append((float(p[0]), float(p[1]), self.vt))
            x = float(np.clip((p0[:, 0].mean() - CX) / (W / 2), -1, 1))
            self.ev9.append((self.vt, "cut", x, 0.1, min(1.0, len(hit) / 40)))
    def on_wall(self, w, idx, pts, ns):
        if self.phase != "run": return
        self._grow(len(w.p)); self.squash[idx] = 1.0; self.sq_n[idx] = ns
        if len(idx): self.ev9.append((self.vt, "hit", float((pts[:, 0].mean() - CX) / (W / 2)), 0.15, float(np.clip(1.1 - w.r[idx].mean() / 22, 0, 1))))
    def colors(self, k): return self.rng.integers(0, len(MOCHI), k)


# ---------------- графика ----------------
def lerp(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def make_bg(seed=4):
    """Чёрный фон с тонкими золотыми трещинами (кинцуги), из трещин пробивается тёплый свет. Возвращает (bg, пыль, свет-пульс)."""
    rng = np.random.default_rng(seed); K = 2
    yy, xx = np.mgrid[0:H, 0:W]; d = np.clip(np.hypot(xx - CX, yy - CY) / 1150, 0, 1)[..., None]
    base = np.array([14, 12, 10])[None, None] * (1 - d) + np.array([3, 3, 3])[None, None] * d
    lines = Image.new("L", (W * K, H * K), 0); g = ImageDraw.Draw(lines)
    def crack(x, y, a, L, w, depth):
        pts = [(x, y)]
        for _ in range(int(L / 14)):
            a += rng.normal(0, 0.22); x += math.cos(a) * 14 * K; y += math.sin(a) * 14 * K; pts.append((x, y))
            if depth < 3 and rng.random() < 0.045: crack(x, y, a + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), L * rng.uniform(0.3, 0.6), max(1, w - 1), depth + 1)
        g.line(pts, fill=int(255 * (1 - depth * 0.22)), width=w * K, joint="curve")
    for _ in range(11):                                                   # редкие трещины по всему экрану, мимо центра
        while True:
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            if math.hypot(x - CX, y - CY) > 380: break
        crack(x * K, y * K, rng.uniform(0, 2 * math.pi), rng.uniform(260, 620), 2, 0)
    lines = lines.resize((W, H), Image.LANCZOS); L_ = np.array(lines, np.float32) / 255
    gold = np.array([255, 196, 96], np.float32)
    halo = np.array(lines.filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    wide = np.array(lines.filter(ImageFilter.GaussianBlur(26)), np.float32) / 255
    img = base + (L_[..., None] * 0.45 * gold + halo[..., None] * 0.8 * gold * 0.5 + wide[..., None] * 1.8 * gold * 0.18)
    bg = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    # свет «пробивается»: отдельный слой мягкого сияния — в run пульсирует медленной волной
    glow = np.clip(wide * 3.0 + halo * 1.2, 0, 1)
    shine = Image.fromarray(np.dstack([np.full((H, W), v, np.uint8) for v in (255, 205, 120)] + [(glow * 120).astype(np.uint8)]), "RGBA")
    dust = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0)); g = ImageDraw.Draw(dust)
    for _ in range(140):                                                  # редкие золотые пылинки
        x, y, r = rng.uniform(0, W * 2), rng.uniform(0, H), rng.uniform(0.8, 2.2)
        g.ellipse((x - r, y - r, x + r, y + r), fill=(255, 210, 130, int(rng.uniform(40, 130))))
    dust = dust.filter(ImageFilter.GaussianBlur(0.8))
    return bg, dust, shine


def ring_layer():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    lay.alpha_composite(vine_ring(CX, CY, R0 + 4, W, H, seed=3))
    return lay


@lru_cache(None)
def mochi(r, ci):
    """Мягкий моти: пастельное тело, тёплый ореол, блик, лёгкая тень снизу."""
    r = max(2, int(r)); n = 2 * r + 10; c = n / 2
    yy, xx = np.mgrid[0:n, 0:n].astype(float) + 0.5
    nx, ny = (xx - c) / r, (yy - c) / r; d = np.sqrt(nx * nx + ny * ny)
    body = np.clip((1 - d) * r * 1.3, 0, 1)
    col = np.array(MOCHI[ci], float)
    shade = 0.78 + 0.22 * np.clip(-nx * 0.5 - ny * 0.8 + 0.4, -1, 1)
    spec = np.clip(1 - np.hypot(nx + 0.36, ny + 0.42) / 0.33, 0, 1) ** 2
    rgb = col[None, None] * shade[..., None] + spec[..., None] * 90
    halo = np.clip(1 - (d - 1) / 0.35, 0, 1) * (d > 1) * 0.35
    a = np.clip(body + halo, 0, 1)
    rgb = np.where((d > 1)[..., None], np.array(col)[None, None], rgb)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8), "RGBA")


def draw_mochi(im, sim, hist_fade=1.0):
    w = sim.w; p, r, col = w.p, w.r, w.col; sim._grow(len(p)); sq, sn = sim.squash, sim.sq_n
    small = r < 6.5
    if small.any():                                                     # тысячи мелких — быстрый сплэт точками
        arr = np.zeros((H, W, 4), np.float32); idx = np.where(small)[0]
        xs, ys = p[idx, 0].astype(int), p[idx, 1].astype(int); ok = (xs > 2) & (xs < W - 3) & (ys > 2) & (ys < H - 3)
        cs = np.array(MOCHI, np.float32)[col[idx][ok] % len(MOCHI)]
        for dx, dy, k in ((0, 0, 1.0), (1, 0, .8), (-1, 0, .8), (0, 1, .8), (0, -1, .8), (1, 1, .5), (-1, -1, .5), (1, -1, .5), (-1, 1, .5), (2, 0, .25), (-2, 0, .25), (0, 2, .25), (0, -2, .25)):
            np.add.at(arr, (ys[ok] + dy, xs[ok] + dx), np.c_[cs * k, np.full(ok.sum(), 255 * k)])
        a = np.clip(arr[..., 3], 0, 255); rgb = arr[..., :3] / np.maximum(arr[..., 3:4] / 255, 1e-3)
        lay = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a]).astype(np.uint8), "RGBA"); im.alpha_composite(lay)
    for i in np.where(~small)[0]:
        sp = mochi(round(float(r[i])), int(col[i]) % len(MOCHI))
        if sq[i] > 0.05:                                                # сплющивание о стенку и пружинка
            k = sq[i]; nx, ny = sn[i]; ang = math.degrees(math.atan2(ny, nx))
            s = sp.rotate(-ang, resample=Image.BILINEAR, expand=False)
            s = s.resize((max(2, int(sp.width * (1 - 0.38 * k))), max(2, int(sp.height * (1 + 0.22 * k)))), Image.BILINEAR)
            sp = s.rotate(ang, resample=Image.BILINEAR, expand=True)
        im.alpha_composite(sp, (int(p[i, 0] - sp.width / 2), int(p[i, 1] - sp.height / 2)))


def katana_poly(th, L):
    """Изогнутый лунный клинок от гарды к стенке + рукоять-противовес. Возвращает (клинок, кромка, гарда, рукоять)."""
    u = np.array([math.cos(th), math.sin(th)]); n = np.array([-u[1], u[0]])
    blade, edge = [], []
    for i in range(41):
        s = i / 40; x = 46 + (L - 46) * s; bend = 26 * math.sin(math.pi * s * 0.9) * s
        wdt = 15 * (1 - s ** 3) + 2
        back = C + u * x - n * bend; front = back + n * wdt
        blade.append(tuple(back)); edge.append(tuple(front))
    tip = C + u * (L + 6) - n * 4
    guard = [tuple(C + u * 34 + n * 26 + u * 0), tuple(C + u * 46 + n * 26), tuple(C + u * 46 - n * 26), tuple(C + u * 34 - n * 26)]
    handle = [tuple(C - u * 6 + n * 9), tuple(C - u * 120 + n * 8), tuple(C - u * 124 - n * 8), tuple(C - u * 6 - n * 9)]
    return blade + [tuple(tip)] + edge[::-1], edge, guard, handle


def draw_katana(im, half, sim, hist):
    L = sim.L
    tr = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0)); g = ImageDraw.Draw(tr)   # акварельный шлейф (полуразмер, мягко)
    for k in range(1, len(hist)):
        f = k / len(hist); a0, a1 = hist[k - 1], hist[k]
        pts = []
        for s in np.linspace(0.25, 1.0, 9): pts.append(tuple((C + L * s * np.array([math.cos(a0), math.sin(a0)])) / 2))
        for s in np.linspace(1.0, 0.25, 9): pts.append(tuple((C + L * s * np.array([math.cos(a1), math.sin(a1)])) / 2))
        g.polygon(pts, fill=lerp(GOLD, SAKURA, f) + (int(70 * f * f),))
    tr = tr.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR); im.alpha_composite(tr)
    blade, edge, guard, handle = katana_poly(sim.th, L)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.polygon(blade, fill=(255, 190, 215, 150)); gl = lay.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(gl)
    d = ImageDraw.Draw(im)
    d.polygon(blade, fill=(236, 228, 240, 255)); d.line(edge, fill=(255, 250, 252, 255), width=3)
    sp = blade[:41]; d.line(sp, fill=GOLD + (255,), width=3)                   # золотой обух
    d.polygon(handle, fill=(70, 34, 52, 255))
    u = np.array([math.cos(sim.th), math.sin(sim.th)]); n = np.array([-u[1], u[0]])
    for j in range(6):                                                    # обмотка рукояти
        c0 = C - u * (14 + j * 18); d.line((tuple(c0 + n * 8), tuple(c0 - u * 9 - n * 8)), fill=(255, 175, 200, 255), width=3)
    d.polygon(guard, fill=(255, 205, 120, 255), outline=(255, 238, 190, 255))
    d.ellipse((CX - 9, CY - 9, CX + 9, CY + 9), fill=(255, 225, 150, 255))


class Petals:
    def __init__(self, rng): self.rng, self.p = rng, []
    def burst(self, x, y, t, k=6, sp=260):
        if len(self.p) > 320: return
        for _ in range(k):
            a = self.rng.uniform(0, 2 * math.pi); v = self.rng.uniform(0.3, 1) * sp
            self.p.append([x, y, math.cos(a) * v, math.sin(a) * v - 60, t, self.rng.uniform(0.9, 1.6), self.rng.uniform(0, 6.28), self.rng.uniform(-6, 6), self.rng.random() < 0.3])
    def draw(self, im, t, dt):
        d = ImageDraw.Draw(im, "RGBA"); keep = []
        for q in self.p:
            age = t - q[4]
            if age > q[5]: continue
            q[0] += q[2] * dt; q[1] += q[3] * dt; q[2] *= 0.96; q[3] = q[3] * 0.96 + 140 * dt; q[6] += q[7] * dt
            a = int(230 * (1 - age / q[5])); s = 7 if not q[8] else 3.5
            ca, sa = math.cos(q[6]), math.sin(q[6])
            pts = [(q[0] + ca * s * 1.6 * kx - sa * s * ky, q[1] + sa * s * 1.6 * kx + ca * s * ky) for kx, ky in ((1, 0), (0, .55), (-1, 0), (0, -.55))]
            d.polygon(pts, fill=(GOLD if q[8] else SAKURA) + (a,)); keep.append(q)
        self.p = keep


class Fireflies:
    def __init__(self, rng, n=26):
        self.q = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0, 6.28), rng.uniform(0.2, 0.5)) for _ in range(n)]
        sp = Image.new("RGBA", (40, 40), (0, 0, 0, 0)); g = ImageDraw.Draw(sp); g.ellipse((14, 14, 26, 26), fill=GOLD + (255,))
        self.sp = sp.filter(ImageFilter.GaussianBlur(5)); g = ImageDraw.Draw(self.sp); g.ellipse((18, 18, 22, 22), fill=(255, 245, 210, 255))
    def draw(self, im, t):
        for x, y, ph, s in self.q:
            xx = (x + 25 * math.sin(t * s + ph)) % W; yy = (y - 14 * t * s + 18 * math.cos(t * s * 1.3 + ph)) % H
            if math.hypot(xx - CX, yy - CY) < R0 + 10: continue
            a = 0.5 + 0.5 * math.sin(t * 2 * s + ph); sp = self.sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * a)))
            im.alpha_composite(sp, (int(xx - 20), int(yy - 20)))


def zoom(im, z, c):
    if z <= 1.001: return im
    w, h = W / z, H / z; x0 = min(max(c[0] - w / 2, 0), W - w); y0 = min(max(c[1] - h / 2, 0), H - h)
    return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))


def smooth(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


# ---------------- разлив после прорыва круга: точные удвоения до 99,999 ----------------
class Flood:
    """Шарики вываливаются из лопнувшего круга, каждое касание низа/краёв экрана → ×2. Счёт точный."""
    def __init__(self, sim, rng, target=99_999):
        w = sim.w; d = w.p - C; dist = np.maximum(np.linalg.norm(d, axis=1), 1)
        self.p = w.p.copy(); self.v = d / dist[:, None] * rng.uniform(250, 900, len(d))[:, None] + [0, -120]
        self.col = w.col.copy(); self.rng = rng; self.target = target; self.n = len(self.p); self.cd = np.zeros(self.n)
        self.n0 = self.n; self.pile = None
    def floor(self):
        u = max(0.0, (self.n - self.n0) / (self.target - self.n0))
        return H - 6 - 0.86 * H * u ** 0.75
    def step(self, dt, ev, vt):
        fl = self.floor()
        self.v[:, 1] += 900 * dt; self.p += self.v * dt; self.cd -= dt
        hit = ((self.p[:, 1] > fl) | (self.p[:, 0] < 4) | (self.p[:, 0] > W - 4)) & (self.cd <= 0)
        self.p[:, 0] = np.clip(self.p[:, 0], 4, W - 4); self.p[:, 1] = np.minimum(self.p[:, 1], fl)
        bot = self.p[:, 1] >= fl; self.v[bot, 1] = -np.abs(self.v[bot, 1]) * 0.62; self.v[bot, 0] *= 0.9
        side = (self.p[:, 0] <= 4) | (self.p[:, 0] >= W - 4); self.v[side, 0] *= -0.7
        idx = np.where(hit & (self.rng.random(self.n) < 0.12))[0][: max(0, self.target - self.n)]
        if len(idx):
            self.cd[idx] = 0.7; nv = self.v[idx] * [-0.8, 0.9] + self.rng.normal(0, 120, (len(idx), 2))
            self.p = np.r_[self.p, self.p[idx]]; self.v = np.r_[self.v, nv]; self.col = np.r_[self.col, self.rng.integers(0, len(MOCHI), len(idx))]
            self.cd = np.r_[self.cd, np.full(len(idx), 0.7)]; self.n = len(self.p)
            ev.append((vt, "bubble", float((self.p[idx, 0].mean() - CX) / (W / 2)), 0.2, self.rng.uniform(0.2, 1)))
    def make_pile(self):
        # плотная «гора» моти на весь экран: кружки r=5 с бликом, рисуем раз и потом показываем снизу до уровня пола
        g = Image.new("RGBA", (W, H), (196, 118, 140, 255)); d = ImageDraw.Draw(g); rr = self.rng   # подложка — без чёрных дыр
        for _ in range(70000):
            x, y = rr.uniform(-6, W + 6), rr.uniform(-6, H + 6); c = MOCHI[rr.integers(len(MOCHI))]; r = rr.uniform(4, 6.5)
            sh = tuple(int(v * 0.72) for v in c)
            d.ellipse((x - r, y - r, x + r, y + r), fill=sh + (255,)); d.ellipse((x - r * .8, y - r * .9, x + r * .7, y + r * .6), fill=c + (255,))
            d.ellipse((x - r * .45, y - r * .6, x - r * .05, y - r * .25), fill=(255, 250, 245, 200))
        self.pile = g
    def draw(self, im, vt):
        if self.pile is None: self.make_pile()
        fl = self.floor()
        if fl < H - 7:
            xs_ = np.arange(W); top = fl + 6 + 10 * np.sin(xs_ / 70 + vt * 2.0) + 6 * np.sin(xs_ / 23 - vt * 3.1)
            m = (np.arange(H)[:, None] > top[None, :]).astype(np.uint8) * 255
            im.paste(self.pile, (0, 0), Image.fromarray(np.minimum(np.array(self.pile.getchannel("A")), m)))
        arr = np.zeros((H, W, 4), np.float32); xs, ys = self.p[:, 0].astype(int), self.p[:, 1].astype(int)
        ok = (xs > 2) & (xs < W - 3) & (ys > 2) & (ys < H - 3); cs = np.array(MOCHI, np.float32)[self.col[ok] % len(MOCHI)]
        for dx, dy, k in ((0, 0, 1.0), (1, 0, .8), (-1, 0, .8), (0, 1, .8), (0, -1, .8), (1, 1, .6), (-1, -1, .6), (1, -1, .6), (-1, 1, .6), (2, 0, .3), (-2, 0, .3), (0, 2, .3), (0, -2, .3)):
            np.add.at(arr, (ys[ok] + dy, xs[ok] + dx), np.c_[cs * k, np.full(ok.sum(), 255 * k)])
        a = np.clip(arr[..., 3], 0, 255); rgb = arr[..., :3] / np.maximum(arr[..., 3:4] / 255, 1e-3)
        im.alpha_composite(Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a]).astype(np.uint8), "RGBA"))


# ---------------- рендер ----------------
def run(out, fps=30, probe=False):
    rng = np.random.default_rng(5); sim = KatanaSim(1)
    bg, boke, wave = (None, None, None) if probe else make_bg(); ring = None if probe else ring_layer(); glass = None if probe else LiquidGlass(CX, CY, R0, W, H)
    _, tx = S.make_layers(sim.q); bgw = Image.new("RGBA", (W, H))
    petals, flies = Petals(rng), (None if probe else Fireflies(rng))
    f_v = ImageFont.truetype(S.F_BOLD, 120); hist = []; flood = None; t_burst = t_full = t99 = None; first_cut = None
    ff = None if probe else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                                            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out + ".v.mp4"], stdin=subprocess.PIPE)
    nf = int(DUR * fps); log = []
    for fi in range(nf):
        vt = fi / fps; sim.vt = vt
        slow = first_cut is not None and vt - first_cut < 0.45                # короткое замедление на первом разрезе
        sdt = (0.3 if slow else 1.0) / fps
        if flood is None:
            for _ in range(6): sim.step(sdt / 6)
            if sim.cuts and first_cut is None: first_cut = vt
            if t_full is None and (sim.fill() >= sim.full_frac or sim.w.n >= sim.cap or vt >= 21.5): t_full = vt; sim.phase = "full"; sim.ev9.append((vt, "chime", 0, 0, 1))
            if t_full is not None and vt >= t_full + 0.9 and flood is None:
                t_burst = vt; flood = Flood(sim, rng); sim.ev9.append((vt, "cascade", 0, 0, 1.0)); sim.ev9.append((vt, "boom", 0, 0, 1))
                for a in np.linspace(0, 2 * math.pi, 40, endpoint=False): petals.burst(CX + R0 * math.cos(a), CY + R0 * math.sin(a), vt, k=3, sp=420)
        else:
            for _ in range(3): flood.step(1 / fps / 3, sim.ev9, vt)
        count = flood.n if flood is not None else sim.w.n
        log.append((round(vt, 2), int(count)))
        fresh = [c for c in sim.cuts if c[2] >= vt - 1 / fps]
        kk = 5 if len(fresh) <= 2 else 2
        for x, y, tc in (fresh if len(fresh) <= 6 else [fresh[i] for i in rng.choice(len(fresh), 6, replace=False)]):
            petals.burst(x, y, vt, k=kk)
        sim.cuts = [c for c in sim.cuts if c[2] >= vt - 1 / fps]
        if probe: continue
        hist = (hist + [sim.th])[-9:]
        im = bg.copy(); off = int(vt * 14) % W
        pul = 0.55 + 0.45 * math.sin(vt * 1.3) ** 2                         # свет из трещин мягко дышит
        im.alpha_composite(Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), wave, pul)); im.alpha_composite(boke.crop((off, 0, off + W, H)))
        flies.draw(im, vt)
        gk = 1.0 if flood is None else max(0.0, 1 - (vt - t_burst) / 0.25)    # стекло исчезает вместе с ободком при взрыве
        if gk > 0: glass.refract(im)
        if flood is None or vt - t_burst < 0.25:
            rl = ring
            if flood is not None: rl = ring.copy(); rl.putalpha(rl.getchannel("A").point(lambda v: int(v * max(0, 1 - (vt - t_burst) / 0.25))))
            im.alpha_composite(rl)
        if flood is None: draw_mochi(im, sim)
        else: flood.draw(im, vt)
        if flood is None or vt - t_burst < 0.3: draw_katana(im, None, sim, hist)
        if gk > 0:
            sh = glass.shine if gk >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), glass.shine, gk)
            im.alpha_composite(sh)
        petals.draw(im, vt, 1 / fps)
        z = 1.0 + 0.75 * (1 - smooth((vt - 1.4) / 4.5))                      # кино-камера: близко у клинка → отъезд
        zc = C * (1 - (1 - smooth((vt - 1.4) / 4.5))) + np.array([CX + 60, CY - 150]) * (1 - smooth((vt - 1.4) / 4.5))
        im = zoom(im, z, zc)
        im.alpha_composite(tx); d = ImageDraw.Draw(im)
        S.draw_hud(d, int(count), "Balls", tx.hud_xy, 50, fill=CREAM)
        if flood is not None and count >= 99_999 and t99 is None: t99 = vt
        if t99 is not None:
            k = smooth((vt - t99) / 0.4); txt = "99,999+!"
            if k > 0:
                fs = int(120 * (0.8 + 0.2 * k)); f = ImageFont.truetype(S.F_BOLD, fs)
                d.text((CX - d.textlength(txt, font=f) / 2, H - 230), txt, font=f, fill=GOLD + (int(255 * k),), stroke_width=6, stroke_fill=(40, 20, 40))
        if vt > DUR - 0.6:                                                   # вихрь лепестков — переход в №2
            u = (vt - (DUR - 0.6)) / 0.6
            for _ in range(30): a = rng.uniform(0, 6.28); rr = rng.uniform(0, 900) * u; petals.burst(CX + rr * math.cos(a), CY + rr * math.sin(a), vt, k=1, sp=600)
        ff.stdin.write(im.convert("RGB").tobytes())
    if probe:
        for t in (1, 3, 5, 8, 10, 12, 15, 18, 20, 21.5, 23, 25, 27, 29.9):
            print(t, [c for tt, c in log if abs(tt - t) < 0.02][:1])
        print("full", t_full, "burst", t_burst); return
    ff.stdin.close(); ff.wait()
    # 9D-звук: тыньк+фурин на ударах, вжух клинка по орбите, пупырка/бульк по очереди на разрезах
    ev = []; k = 0
    for t, kind, x, z, p in sim.ev9:
        if kind == "cut":
            k += 1; ev.append((t, "whoosh", math.cos(sim.th), z, p)); ev.append((t + 0.01, "pop" if k % 2 else "bubble", x, z, p))
        elif kind == "hit": ev.append((t, "hit", x, z, p))
        else: ev.append((t, kind, x, z, p))
    for t in np.arange(0.5, 21, 0.9): ev.append((t, "furin", math.sin(t * 1.3) * 0.8, 0.5, 0.5))
    st = A.mix(DUR, ev); A.write_wav(out + ".wav", st)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out + ".v.mp4", "-i", out + ".wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print(out)


if __name__ == "__main__":
    if sys.argv[1] == "probe": run(None, 30, probe=True)
    else: run(sys.argv[2] if len(sys.argv) > 2 else "out/s2d02/m01_katana.mp4", int(sys.argv[3]) if len(sys.argv) > 3 else 30)
