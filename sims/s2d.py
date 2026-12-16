"""Стиль Satisfying 2D Sims, скопированный по кадрам (замеры с 1280×720, пересчёт на 1080p):
чёрный фон, вопрос 2 строки (28px, центр 255,463), «Balls: N» (27px, центр 1662,612), серая подпись в центре
снизу (960,687), фиолетовое кольцо (136,74,250) 5px. Шары r≈12.5, скорость ≈650 px/с, шлейф из 4 точек,
без гравитации в круглых механиках. Переполнение: круг набивается до отказа → вспышка → взрыв наружу.
Звук: каждый удар — следующая нота мелодии, тембр «синус + 4-я гармоника −23 дБ», ~0.4 с.
Наше: моти-мордочки на шарах, подпись Mochiverse Sims, свои механики 1–4 (меч, катана, шестерёнка, круг)."""
import math, subprocess, wave
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from engine import W, H, FPS, SUB, CX, CY, R0
from refrules import HookWorld
import thumb_s2d as TH

F_BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
F_REG = "/usr/share/fonts/opentype/inter/InterDisplay-Regular.otf"
SR = 48000
C = np.array([CX, CY], float)
RING = (136, 74, 250)
KW = {"r": (255, 59, 48), "y": (255, 204, 0), "c": (90, 200, 250), "o": (255, 149, 0), "g": (52, 199, 89),
      "m": (255, 80, 200), "p": (191, 110, 255)}
PAL = [(176, 112, 248), (255, 149, 0), (255, 214, 10), (52, 199, 89), (0, 199, 190), (10, 132, 255), (255, 59, 48),
       (191, 90, 242), (255, 105, 180), (130, 220, 40), (255, 180, 0), (30, 110, 255), (245, 245, 248)]
WM = "Mochiverse Sims"


# ---------------- оформление ----------------
_ID_INIT = ImageDraw.ImageDraw.__init__


def _id_init(self, im, mode=None):
    """Кадр (RGBA, непрозрачный, помечен _blend): полупрозрачные линии/заливки смешиваются с фоном, а не затирают его
    (иначе PIL пишет цвет как есть, и после convert("RGB") шлейфы, дым и свечения выходят сплошными)."""
    _ID_INIT(self, im, mode)
    if mode == "RGBA" and getattr(im, "_blend", False):
        self.draw = Image.core.draw(self.im, 1); self.ink = self.draw.draw_ink(-1)


ImageDraw.ImageDraw.__init__ = _id_init


def make_layers(q, wm_xy=(960, 687)):
    """Фон с подписью (масштабируется вместе с симуляцией) и прозрачный слой текста вопроса (не масштабируется)."""
    bg = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(bg)
    fw = ImageFont.truetype(F_REG, 28); d.text((wm_xy[0] - d.textlength(WM, font=fw) / 2, wm_xy[1] - 16), WM, font=fw, fill=(66, 66, 70))
    tx = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(tx)
    # крупный читаемый вопрос: перенос по словам в левой колонке (x 40..470, не заходит на сцену)
    COLW, TCX = 430, 255
    toks_l = []
    for line in q:
        toks = []
        for p in line:
            t, k = (p, None) if isinstance(p, str) else p
            for j, w in enumerate(t.split(" ")):
                if not w: continue
                if j == 0 and toks and not t.startswith(" ") and w[0] in "?!.,:;":
                    toks.append(("\0" + w, k))                 # знак препинания прилипает к слову
                else: toks.append((w, k))
        toks_l.append(toks)
    for size in range(46, 30, -2):
        f = ImageFont.truetype(F_BOLD, size); sp = d.textlength(" ", font=f); rows = []
        for toks in toks_l:
            row, rw = [], 0.0
            for w, k in toks:
                g = w.startswith("\0"); ww = d.textlength(w.lstrip("\0"), font=f)
                if row and not g and rw + sp + ww > COLW: rows.append(row); row, rw = [], 0.0
                rw += (sp if row and not g else 0) + ww; row.append((w, k))
            if row: rows.append(row)
        if len(rows) <= 5: break
    lh = int(size * 1.22); hud_gap = 34; hud_h = 50
    y = 520 - (lh * len(rows) + hud_gap + hud_h) / 2
    for row in rows:
        rw = sum(d.textlength(w.lstrip("\0"), font=f) + (0 if w.startswith("\0") or i == 0 else sp) for i, (w, _) in enumerate(row))
        x = TCX - rw / 2
        for i, (w, k) in enumerate(row):
            if i and not w.startswith("\0"): x += sp
            w = w.lstrip("\0")
            d.text((x, y), w, font=f, fill=KW[k] if k else (255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
            x += d.textlength(w, font=f)
        y += lh
    tx.hud_xy = (TCX, int(y + hud_gap + hud_h / 2))
    return bg, tx


def make_bg(q, wm_xy=(960, 687)):
    bg, tx = make_layers(q, wm_xy); bg = bg.convert("RGBA"); bg.alpha_composite(tx); return bg.convert("RGB")


def draw_hud(d, val, label="Balls", xy=(1662, 612), size=27, fill=(255, 255, 255)):
    sep = "  " if label.isupper() else ": "                 # как у образца: «SOAKED  1,836», «Balls: 967»
    s = f"{label}{sep}{val:,}" if isinstance(val, (int, np.integer)) else f"{label}{sep}{val}"
    f = ImageFont.truetype(F_BOLD, size); d.text((xy[0] - d.textlength(s, font=f) / 2, xy[1] - size * 0.6), s, font=f, fill=fill,
                                                stroke_width=max(3, size // 12), stroke_fill=(0, 0, 0))


@lru_cache(None)
def sprite(ci, dd, wk=0):
    """Плоский яркий шарик (как у образца) + моти-мордочка у крупных; wk — доля «вспышки» белым (0..5)."""
    dd = max(3, dd); s = 5; N = dd * s; col = np.array(PAL[ci % len(PAL)], float)
    col = col + (255 - col) * wk / 8
    yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1; rr = np.sqrt(xx * xx + yy * yy)
    a = np.clip((1 - rr) * N / 2, 0, 1); rgb = col * (1 - 0.14 * np.clip((rr - 0.75) / 0.25, 0, 1))[..., None]
    im = Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), "RGBA")
    if dd >= 12:
        d = ImageDraw.Draw(im); ink = (28, 18, 30, 255); er = max(0.062 * N, 0.8 * s)
        for sx in (-1, 1):
            ex = N / 2 + sx * N * 0.2; d.ellipse((ex - er, N * .5 - er, ex + er, N * .5 + er), fill=ink)
            if dd >= 20: bx = N / 2 + sx * N * 0.31; d.ellipse((bx - N * .07, N * .6 - N * .035, bx + N * .07, N * .6 + N * .035), fill=(255, 120, 150, 110))
        if dd >= 16: w_ = N * 0.07; d.arc((N / 2 - w_, N * .55 - w_, N / 2 + w_, N * .55 + w_), 25, 155, fill=ink, width=max(2, int(N * 0.03)))
    return im.resize((dd, dd), Image.LANCZOS)


@lru_cache(None)
def dot(ci, dd, a):
    """Точка шлейфа: тот же цвет, прозрачнее."""
    dd = max(2, dd); N = dd * 4; yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1; rr = np.sqrt(xx * xx + yy * yy)
    al = np.clip((1 - rr) * N / 2, 0, 1) * a; col = np.array(PAL[ci % len(PAL)], float)
    return Image.fromarray(np.dstack([np.broadcast_to(col, (N, N, 3)), al * 255]).astype(np.uint8), "RGBA").resize((dd, dd), Image.LANCZOS)


def draw_balls(im, p, r, ci, hist=None, wk=0, streak=None):
    d = ImageDraw.Draw(im)
    if streak is not None:                           # взрыв: шары летят наружу смазанными штрихами
        for (x, y), rr, c, (vx, vy) in zip(p, r, ci, streak):
            if -60 < x < W + 60 and -60 < y < H + 60:
                d.line((x - vx * 0.014, y - vy * 0.014, x, y), fill=PAL[c % len(PAL)], width=max(2, int(1.6 * rr)))
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=PAL[c % len(PAL)])
        return
    if hist:
        for k, (hp, al) in enumerate(zip(hist[::-1], (0.42, 0.26, 0.15, 0.07))):
            m = min(len(hp), len(p)); mv = np.linalg.norm(p[:m] - hp[:m], axis=1) > r[:m] * 0.6 * (k + 1)
            for i in np.where(mv)[0]:
                s = dot(int(ci[i]), int(2 * r[i] * 0.92), al); x, y = hp[i]; im.alpha_composite(s, (int(x - s.width / 2), int(y - s.width / 2)))
    for (x, y), rr, c in zip(p, r, ci):
        if -30 < x < W + 30 and -30 < y < H + 30:
            s = sprite(int(c), int(round(2 * rr)), wk); im.alpha_composite(s, (int(round(x - s.width / 2)), int(round(y - s.width / 2))))


def ring(d, R=R0, col=RING, w=5):
    d.ellipse((CX - R - 3, CY - R - 3, CX + R + 3, CY + R + 3), outline=col, width=w)


def sparks(d, lst, t, life=0.3):
    for (x, y, t0, c, a0) in lst:
        k = (t - t0) / life
        if 0 <= k < 1:
            col = PAL[c % len(PAL)] + (int(230 * (1 - k)),)
            for j in range(8):
                a = a0 + j * math.pi / 4; r1, r2 = 6 + 26 * k, 14 + 34 * k
                d.line((x + r1 * math.cos(a), y + r1 * math.sin(a), x + r2 * math.cos(a), y + r2 * math.sin(a)), fill=col, width=2)


# ---------------- общая база круговой механики ----------------
class CircleSim:
    """Круг без гравитации, шары с постоянной скоростью. Фазы: run → full (набит, давит дальше) → flash → burst."""
    q = [["?"], ["?"]]; tune = "elise"; r0 = 12.5; v0 = 650.0; full_frac = 0.8; hold = 2.2; cap = 2600; label = "Balls"
    wall_R = R0; riser = True; zoom_burst = True

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.w = HookWorld(self.rng, self, v0=self.v0, normalize=True, R=self.wall_R)
        self.phase = "run"; self.t_full = self.t_burst = self.end = None; self.spark = []; self.cd = np.zeros(0)
        self.setup()

    # хуки движка
    def substep(self, w, dt):
        if len(self.cd) < len(w.p): self.cd = np.r_[self.cd, np.zeros(len(w.p) - len(self.cd))]
        self.cd -= dt
        if self.phase in ("run", "full"): self.mech(w, dt)
        if self.phase == "run":                          # как у образца: чем плотнее круг, тем медленнее шары — укладка без дыр
            f = self.fill() / self.full_frac; self.speed = self.v0 * min(1.0, max(0.14, 1.12 - f))
            if f > 0.45: w._relax()
        if self.phase in ("full", "flash"):
            self.speed = self.v0 * (0.12 if self.phase == "full" else 0.05); w._relax()
    def on_wall(self, w, idx, pts, ns):
        if self.phase == "run": w.ev("hit", len(idx))

    def step(self, dt): self.w.step(self, dt)
    def events(self): return self.w.events
    def setup(self): pass
    def mech(self, w, dt): pass
    def colors(self, k): return self.rng.integers(1, 12, k)

    def add(self, p, v, r, col):
        self.w.add(p, v, r, col); self.cd = np.r_[self.cd, np.full(len(np.atleast_2d(p)), 0.35)]

    def fill(self): return float((self.w.r ** 2).sum()) / (self.wall_R ** 2)

    def frame(self, t):
        w = self.w
        if self.phase == "run" and (self.fill() >= self.full_frac or w.n >= self.cap):
            self.phase = "full"; self.t_full = t; w.ev("chime")
        if self.phase == "full" and t >= self.t_full + self.hold:
            self.phase = "flash"; self.t_flash = t
        if self.phase == "flash" and t >= self.t_flash + 0.4:
            self.phase = "burst"; self.t_burst = t; self.end = t + 1.3; w.ev("boom")
            w.R = 1e7; w.normalize = False; w.e_ball = 0.0; d = w.p - C; dist = np.maximum(np.linalg.norm(d, axis=1), 1)
            w.v = d / dist[:, None] * (self.rng.uniform(700, 1300, len(d)) * (0.45 + dist / R0))[:, None]

    def draw_under(self, im, d, t): pass
    def draw_over(self, im, d, t): pass

    def draw(self, im, d, t, hist):
        w = self.w
        self.draw_under(im, d, t)
        wk = 0 if self.phase != "flash" else int(min(5, (t - self.t_flash) / 0.4 * 6))
        draw_balls(im, w.p, w.r, w.col, hist if self.phase == "run" else None, wk, w.v if self.phase == "burst" else None)
        if self.phase != "burst" or t - self.t_burst < 0.25:               # кольцо поверх шаров, как у образца
            a = 255 if self.phase != "burst" else int(255 * (1 - (t - self.t_burst) / 0.25))
            ring(ImageDraw.Draw(im, "RGBA"), self.wall_R, RING + (a,))
        sparks(ImageDraw.Draw(im, "RGBA"), self.spark, t); self.spark = [s for s in self.spark if t - s[2] < 0.3][-300:]
        self.draw_over(im, ImageDraw.Draw(im, "RGBA"), t)

    def value(self): return int(self.w.n)


def split_on_blade(sim, w, idx, nrm, k_r=1.0, rmin=4.0, kids=1):
    """Шары idx режутся по линии с нормалью nrm: половинки разлетаются по разные стороны клинка."""
    if not len(idx): return
    t = w.t; r_new = np.maximum(rmin, w.r[idx] * k_r)
    side = np.sign(((w.p[idx] - C) @ nrm)); side[side == 0] = 1
    off = (nrm[None, :] * side[:, None]) * r_new[:, None] * 0.95
    vin = w.v[idx]; sp = np.maximum(np.linalg.norm(vin, axis=1), 1)[:, None]
    va = vin / sp + nrm[None, :] * side[:, None] * 0.9; vb = vin / sp - nrm[None, :] * side[:, None] * 0.9
    va /= np.maximum(np.linalg.norm(va, axis=1), 1e-6)[:, None]; vb /= np.maximum(np.linalg.norm(vb, axis=1), 1e-6)[:, None]
    p0 = w.p[idx].copy()
    w.p[idx] = p0 + off; w.v[idx] = va * w.v0; w.r[idx] = r_new; sim.cd[idx] = 0.3
    for _ in range(kids):
        sim.add(p0 - off, vb * w.v0, r_new, sim.colors(len(idx)))
    for j in range(min(6, len(idx))):
        sim.spark.append((float(p0[j][0]), float(p0[j][1]), t, int(w.col[idx[j]]), float(sim.rng.uniform(0, 1))))
    w.ev("split", len(idx))


# ---------------- 1. световой меч (наш, первый кадр = превью) ----------------
class SaberSim(CircleSim):
    q = [["Every ball the ", ("LIGHTSABER", "p"), " cuts splits in 2"], ["Can ONE ball make ", ("10,000", "y"), "?"]]
    tune = "king"; cap = 12500; full_frac = 0.84; hold = 2.4
    def setup(self):
        k = 430 / 282                                  # превью: R=282 при 1280 → у нас R0=430
        self.sk = k; self.L = (282 - 12) * k; self.th = math.radians(-28); self.om = 0.0; self.ign = (0.12, 0.42)
        self.w.add(C + np.array([70, -175]) * k, [0, 0], 15 * k, 0); self.cd = np.zeros(1); self.started = False
    def mech(self, w, dt):
        t = w.t
        if not self.started:
            w.v[:] = 0
            if t >= 0.55: self.started = True; w.v[0] = np.array([-0.42, 0.907]) * w.v0
            return
        self.om = max(-2.1, self.om - 6 * dt); self.th += self.om * dt
        u = np.array([math.cos(self.th), math.sin(self.th)]); n = np.array([-u[1], u[0]])
        rel = w.p - C; al = np.abs(rel @ u); pe = np.abs(rel @ n)
        hit = np.where((al > 34 * self.sk * 0.8) & (al < self.L) & (pe < w.r + 6) & (self.cd[: len(w.p)] <= 0))[0]
        hit = hit[: max(0, self.cap - w.n)]
        split_on_blade(self, w, hit, n, k_r=0.8, rmin=3.9)
    def ext(self, t):
        a, b = self.ign; x = min(1, max(0, (t - a) / (b - a))); return 1 - (1 - x) ** 3
    def draw_over(self, im, d, t):
        if self.phase == "burst" and t - self.t_burst > 0.35: return
        e = self.ext(t) if self.phase != "burst" else max(0, 1 - (t - self.t_burst) / 0.35)
        TH.saber(im, CX, CY, self.L, self.th, k=self.sk, ext=e)


# ---------------- 2. катана (наша) ----------------
class KatanaSim(CircleSim):
    q = [["Every ball the ", ("KATANA", "r"), " cuts splits in 2"], ["How many until it ", ("BURSTS", "y"), "?"]]
    tune = "tetris"; r0 = 12.0; full_frac = 0.8
    def setup(self):
        from refrules import Katana
        self.kt = Katana(); self.kt.th = -2.2; self.kt.L = 600; self.om = -3.3
        self.w.add(C + [90, 60], np.array([-0.6, -0.8]) * self.v0, self.r0, 0); self.cd = np.zeros(1)
    def mech(self, w, dt):
        self.kt.th += self.om * dt; u = np.array([math.cos(self.kt.th), math.sin(self.kt.th)]); n = np.array([-u[1], u[0]])
        rel = w.p - C; al = rel @ (-u); pe = np.abs(rel @ n)
        hit = np.where((al > 10) & (al < R0) & (pe < w.r + 5) & (self.cd[: len(w.p)] <= 0))[0][: max(0, self.cap - w.n)]
        split_on_blade(self, w, hit, n)
    def draw_over(self, im, d, t):
        if self.phase == "burst" and t - self.t_burst > 0.2: return
        self.kt.draw_over(im, d, self.w)


# ---------------- 3. шестерёнка (наша): катится по зубчатому венцу, раздавленный шар → 3 ----------------
def gear_poly(cx, cy, r, teeth, rot, depth, inner=False):
    pts = []
    for i in range(teeth * 4):
        a = rot + i * 2 * math.pi / (teeth * 4); k = i % 4
        rr = (r + depth if k in (1, 2) else r) if not inner else (r - depth if k in (1, 2) else r)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


class CogSim(CircleSim):
    q = [["Every ball the ", ("COG", "o"), " crushes becomes 3"], ["How many until it ", ("BURSTS", "y"), "?"]]
    tune = "cancan"; r0 = 11.0; wall_R = R0 - 16; full_frac = 0.8
    def setup(self):
        self.rc = 205.0; self.ang = -math.pi / 2; self.spin = 0.0; self.crushed = 0
        self.w.add(C + [60, 150], self.w.rand_dir(1) * self.v0, self.r0, 3); self.cd = np.zeros(1)
    def cog_c(self):
        dd = self.wall_R - 6 - self.rc; return C + dd * np.array([math.cos(self.ang), math.sin(self.ang)])
    def mech(self, w, dt):
        om = 1.0; self.ang += om * dt; self.spin -= om * dt * (self.wall_R - 6) / self.rc
        c = self.cog_c(); dv = w.p - c; dist = np.maximum(np.linalg.norm(dv, axis=1), 1e-6); nn = dv / dist[:, None]
        hit = dist < self.rc + 10 + w.r
        if hit.any():                                                    # отскок от шестерёнки
            idx = np.where(hit)[0]; w.p[idx] = c + nn[idx] * (self.rc + 10 + w.r[idx])[:, None]
            vn = np.einsum("ij,ij->i", w.v[idx], nn[idx]); m = vn < 0; w.v[idx[m]] -= (2 * vn[m])[:, None] * nn[idx[m]]
            cr = idx[self.cd[idx] <= 0][: max(0, (self.cap - w.n) // 2)]
            if len(cr):                                                  # зубья давят: шар → 3
                self.cd[cr] = 0.4; t = w.t
                for i in cr: self.spark.append((float(w.p[i][0]), float(w.p[i][1]), t, int(w.col[i]), 0.2))
                for s in (-1, 1):
                    a = s * 0.9; nx = nn[cr]; rot = np.c_[nx[:, 0] * math.cos(a) - nx[:, 1] * math.sin(a), nx[:, 0] * math.sin(a) + nx[:, 1] * math.cos(a)]
                    self.add(w.p[cr] + rot * w.r[cr][:, None] * 2.1, rot * w.v0, self.r0, self.colors(len(cr)))
                self.crushed += len(cr); w.ev("split", len(cr))
    def draw_under(self, im, d, t):
        dd = ImageDraw.Draw(im, "RGBA")
        g = gear_poly(CX, CY, R0 + 2, 64, 0.0, 14, inner=True); dd.polygon(g, outline=RING + (255,), width=4)
    def draw_over(self, im, d, t):
        if self.phase == "burst": return
        c = self.cog_c(); r = self.rc
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
        P = gear_poly(c[0], c[1], r - 4, 14, self.spin, 16); g.polygon(P, outline=(255, 149, 0, 200), width=12)
        lay = lay.filter(ImageFilter.GaussianBlur(8)); im.alpha_composite(lay); d = ImageDraw.Draw(im, "RGBA")
        d.polygon(P, fill=(26, 18, 10, 255), outline=(255, 170, 40, 255), width=5)
        for f, wd in ((0.62, 4), (0.3, 4)):
            rr = r * f; d.ellipse((c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr), outline=(255, 170, 40, 255), width=wd)
        for j in range(5):
            a = self.spin + j * 2 * math.pi / 5
            d.line((c[0] + r * 0.3 * math.cos(a), c[1] + r * 0.3 * math.sin(a), c[0] + r * 0.62 * math.cos(a), c[1] + r * 0.62 * math.sin(a)), fill=(255, 170, 40, 255), width=6)
        d.ellipse((c[0] - 9, c[1] - 9, c[0] + 9, c[1] + 9), fill=(255, 214, 10, 255))


# ---------------- 4. круг: каждый отскок добавляет шар ----------------
class MultiplySim(CircleSim):
    q = [["Every bounce ", ("ADDS", "g"), " a ball"], ["Can they ", ("FILL", "c"), " the circle?"]]
    tune = "joy"; r0 = 12.5
    def setup(self):
        self.w.add(C + [120, -60], self.w.rand_dir(1) * self.v0, self.r0, 5); self.cd = np.zeros(1)
    def on_wall(self, w, idx, pts, ns):
        if self.phase != "run": return
        w.ev("hit", len(idx)); ok = idx[self.cd[idx] <= 0][: max(0, self.cap - w.n)]
        if len(ok):
            self.cd[ok] = 0.5; nin = -(w.p[ok] - C) / np.maximum(np.linalg.norm(w.p[ok] - C, axis=1), 1)[:, None]
            a = self.rng.uniform(-0.9, 0.9, len(ok)); v = np.c_[nin[:, 0] * np.cos(a) - nin[:, 1] * np.sin(a), nin[:, 0] * np.sin(a) + nin[:, 1] * np.cos(a)]
            self.add(w.p[ok] + nin * self.r0 * 2.2, v * w.v0, self.r0, self.colors(len(ok)))
            for i in ok[:3]: self.spark.append((float(w.p[i][0]), float(w.p[i][1]), w.t, int(w.col[i]), 0.0))


SIMS = {"s2saber": SaberSim, "s2katana": KatanaSim, "s2cog": CogSim, "s2multiply": MultiplySim}


# ---------------- звук ----------------
def hz(m): return 440 * 2 ** ((m - 69) / 12)


@lru_cache(None)
def note(m):
    """Тембр образца: синус + 4-я гармоника −23 дБ, полка ~0.3 с и мягкий спад."""
    f = hz(m); t = np.arange(int(0.62 * SR)) / SR
    s = np.sin(2 * math.pi * f * t) + 0.07 * np.sin(2 * math.pi * 4 * f * t) + 0.04 * np.sin(2 * math.pi * 2 * f * t)
    env = (1 - np.exp(-t * 700)) * np.exp(-t * 2.4) * np.clip((0.6 - t) / 0.25, 0, 1)
    return s * env


def boom():
    t = np.arange(int(1.2 * SR)) / SR
    tone = np.sin(2 * math.pi * np.cumsum(130 * np.exp(-t * 7) + 42) / SR) * np.exp(-t * 4)
    nz = np.convolve(np.random.default_rng(5).normal(0, 1, len(t)), np.ones(30) / 30, mode="same") * np.exp(-t * 7) * 1.6
    return (tone + nz) * (1 - np.exp(-t * 900))


def saber_audio(n, ign, th_t, t_off):
    """Световой меч: включение «кшшш-вжжж» + гудение с «вуум» на каждом проходе клинка, выключение при взрыве."""
    from scipy.signal import butter, sosfilt
    t = np.arange(n) / SR; rng = np.random.default_rng(7)
    f0 = 92 * (1 + 0.035 * np.sin(th_t * 2)); f0 = f0 * (1 + 2.2 * np.exp(-np.maximum(0, t - ign[0]) / 0.09) * (t >= ign[0]))
    ph = 2 * math.pi * np.cumsum(f0) / SR
    hum = sum(np.sin(k * ph + 0.3 * k) / k ** 1.2 for k in range(1, 14)) + 0.5 * np.sin(2 * math.pi * np.cumsum(f0 * 1.012) / SR)
    hum = sosfilt(butter(2, 1400, fs=SR, output="sos"), hum)
    on = np.clip((t - ign[0]) / 0.06, 0, 1) * (1 if t_off is None else np.clip((t_off + 0.3 - t) / 0.3, 0, 1))
    swing = 0.62 + 0.38 * np.abs(np.cos(th_t))                          # клинок проходит — громче («вуум»)
    out = hum * on * swing * 0.5
    nz = rng.normal(0, 1, n); nz = sosfilt(butter(2, [1800, 6000], btype="band", fs=SR, output="sos"), nz)
    ig = np.exp(-np.maximum(0, t - ign[0]) / 0.16) * (t >= ign[0]); out += nz * ig * 0.55
    if t_off is not None:
        k = (t >= t_off) & (t < t_off + 0.35); out[k] += nz[k] * np.exp(-(t[k] - t_off) / 0.12) * 0.4
    return out


@lru_cache(None)
def plip(m):
    """Капля: короткий синус с быстрым подъёмом высоты (как капля в воду)."""
    f0 = hz(m); t = np.arange(int(0.16 * SR)) / SR
    f = f0 * (1 + 0.55 * (1 - np.exp(-t / 0.012)))
    return np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / 0.045) * (1 - np.exp(-t * 3000))


@lru_cache(None)
def twang(m=45):
    """Лопнувшая струна: щипок Карплуса — Стронга + сухой треск."""
    f0 = hz(m); N = int(SR / f0); rng = np.random.default_rng(4); L = int(0.9 * SR)
    y = np.zeros(L + N + 2); y[:N] = rng.uniform(-1, 1, N)
    for s0 in range(N, L, N):
        idx = np.arange(s0, min(s0 + N, L)); y[idx] = 0.497 * (y[idx - N] + y[idx - N - 1])
    out = y[:L] * np.exp(-np.arange(L) / SR / 0.5); c = int(0.03 * SR)
    out[:c] += rng.normal(0, 1, c) * np.exp(-np.arange(c) / SR / 0.006) * 0.6
    return out


@lru_cache(None)
def thump():
    t = np.arange(int(0.6 * SR)) / SR
    return np.sin(2 * math.pi * np.cumsum(55 + 60 * np.exp(-t * 18)) / SR) * np.exp(-t * 6) * (1 - np.exp(-t * 800))


@lru_cache(None)
def glass():
    """Разбитое стекло: хруст 2.5–9 кГц + звон осколков."""
    from scipy.signal import butter, sosfilt
    rng = np.random.default_rng(9); L = int(0.9 * SR); t = np.arange(L) / SR
    out = sosfilt(butter(2, [2500, 9000], btype="band", fs=SR, output="sos"), rng.normal(0, 1, L)) * np.exp(-t / 0.035) * 1.4
    for _ in range(9):
        t0 = rng.uniform(0, 0.25); f = rng.uniform(2600, 6200); k = t >= t0
        out[k] += np.sin(2 * math.pi * f * (t[k] - t0)) * np.exp(-(t[k] - t0) / rng.uniform(0.06, 0.2)) * rng.uniform(0.15, 0.35)
    return out


def riser(dur):
    """Мягкий подъём перед взрывом: квинта скользит на октаву вверх, громкость нарастает."""
    from scipy.signal import butter, sosfilt
    t = np.arange(int(dur * SR)) / SR; u = t / dur
    ph = 2 * math.pi * np.cumsum(220 * 2 ** u) / SR
    s = np.sin(ph) + 0.6 * np.sin(1.5 * ph) + 0.25 * np.sin(2 * ph)
    nz = sosfilt(butter(2, [800, 3000], btype="band", fs=SR, output="sos"), np.random.default_rng(3).normal(0, 1, len(t))) * 0.25
    return (s * 0.5 + nz) * u ** 2 * np.clip((dur - t) / 0.004, 0, 1)


def whoosh_rev(dur):
    """Перемотка назад: тихий «обратный» вжух."""
    from scipy.signal import butter, sosfilt
    t = np.arange(int(dur * SR)) / SR; u = t / dur
    nz = sosfilt(butter(2, [300, 2500], btype="band", fs=SR, output="sos"), np.random.default_rng(6).normal(0, 1, len(t)))
    return nz * u ** 2.5 * np.clip((dur - t) / 0.03, 0, 1)


def build_audio(sec, sim, events):
    """Звук по образцу: событие → следующая нота мелодии (зазор ≥ 0.085 с: при частых ударах ровный поток ~10 нот/с);
    капли, натяжение струны, щипок, стекло — свои звуки; перед взрывом мягкий подъём, на взрыве ноты летят дальше и гаснут."""
    import build_long as BL
    n = int(sec * SR); buf = np.zeros(n + SR * 3)
    def add(sig, t0, g):
        s0 = int(t0 * SR)
        if 0 <= s0 < len(buf): e = min(len(buf), s0 + len(sig)); buf[s0:e] += sig[: e - s0] * g
    notes = BL.tune_notes(sim.tune, 0) if getattr(sim, "tune", None) else [72]
    k = 0; last = -1.0; lastd = -1.0; GAP = getattr(sim, "note_gap", 0.085)
    for t, kind, val in sorted(events, key=lambda e: e[0]):
        if kind == "boom":
            add(boom(), t, 0.3)
            for i in range(9): add(note(notes[(k + i) % len(notes)] + (12 if i % 2 else 0)), t + 0.02 + i * 0.075, 0.26 * (1 - i / 11))
            k += 9; last = t + 0.7; continue
        if kind == "chime":
            for i in range(3): add(note(notes[(k + 2 * i) % len(notes)] + 12), t + i * 0.06, 0.16)
            continue
        if kind == "snap": add(twang(), t, 0.45); add(thump(), t, 0.4); continue
        if kind == "glass": add(glass(), t, 0.42); continue
        if kind == "drop":
            if t - lastd < 0.06: continue
            lastd = t; add(plip(int(val)), t, 0.22); continue
        if kind == "tone":
            if t - last < GAP: continue
            last = t; add(note(int(val)), t, 0.3); continue
        if t - last < GAP: continue
        last = t; add(note(notes[k % len(notes)]), t, 0.3); k += 1
    tf, tb = getattr(sim, "t_full", None), getattr(sim, "t_burst", None)
    if getattr(sim, "riser", False) and tf is not None and tb is not None and tb > tf + 0.3: add(riser(tb - tf), tf, 0.14)
    ir_t = np.arange(int(1.2 * SR)) / SR
    ir = np.random.default_rng(2).normal(0, 1, len(ir_t)) * np.exp(-ir_t / 0.3); ir /= np.abs(ir).sum() ** 0.5 * 9
    from scipy.signal import fftconvolve
    buf = buf * 0.85 + fftconvolve(buf, ir)[: len(buf)] * 0.35
    if hasattr(sim, "audio_extra"): buf[:n] += sim.audio_extra(n)
    out = BL.lowpass(buf, 6000)[:n] * np.clip((sec - np.arange(n) / SR) / 0.05, 0, 1)
    pk = float(np.abs(out).max()) if n else 0.0
    return out * (0.89 / pk) if pk > 0.89 else out                   # без клиппинга: пик не выше −1 dBFS


def _saber_extra(self, n):
    th = np.interp(np.arange(n) / SR, np.array(self.th_log)[:, 0], np.array(self.th_log)[:, 1])
    return saber_audio(n, self.ign, th, self.t_burst)
SaberSim.audio_extra = _saber_extra


# ---------------- рендер ----------------
def _zoom(im, z, c):
    """Наезд камеры на слой симуляции: масштаб z вокруг точки c, кадр остаётся 1920×1080."""
    if z <= 1.001: return im
    w, h = W / z, H / z; x0 = min(max(c[0] - w / 2, 0), W - w); y0 = min(max(c[1] - h / 2, 0), H - h)
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.BILINEAR)


def first_frame(entry):
    """Стартовый кадр механики (им «разбивается стекло» в начале следующей)."""
    fr, _ = render(0, entry, None, preview=[0.0])
    return fr[min(fr)]


def shatter_plan(img, seed=5, n=60):
    """Переход «разбитое стекло», как у образца: вороной-осколки старого кадра + белые трещины."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed); arr = np.asarray(img.convert("RGBA"))
    pts = np.r_[rng.normal([CX, CY], [330, 220], (n // 2, 2)), rng.uniform([0, 0], [W, H], (n - n // 2, 2))]
    sc = 4; gy, gx = np.mgrid[0:H // sc, 0:W // sc]; _, lab = cKDTree(pts / sc).query(np.c_[gx.ravel(), gy.ravel()])
    lab = np.kron(lab.reshape(H // sc, W // sc), np.ones((sc, sc), int))
    edge = np.zeros((H, W), bool); edge[:, 1:] |= lab[:, 1:] != lab[:, :-1]; edge[1:, :] |= lab[1:, :] != lab[:-1, :]
    crack = Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    shards = []
    for i in range(len(pts)):
        ys, xs = np.nonzero(lab == i)
        if not len(xs): continue
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        sp = arr[y0:y1, x0:x1].copy(); sp[..., 3] = (lab[y0:y1, x0:x1] == i) * 255
        c = np.array([(x0 + x1) / 2, (y0 + y1) / 2]); dv = c - C; dist = np.linalg.norm(dv) + 1
        v = dv / dist * rng.uniform(450, 1000) + rng.normal(0, 120, 2) + [0, -180]
        shards.append((Image.fromarray(sp, "RGBA"), c, v, rng.uniform(-7, 7)))
    return shards, crack


def draw_shatter(im, plan, tt, T1=0.13, T2=0.56):
    shards, crack = plan
    if tt < T1:                                         # трещины по целому кадру
        for sp, c, v, om in shards: im.paste(sp, (int(c[0] - sp.width / 2), int(c[1] - sp.height / 2)), sp)
        im.paste(Image.new("RGBA", (W, H), (236, 236, 246, 255)), (0, 0), crack.point(lambda p: int(p * min(1.0, tt / 0.05))))
        return
    k = tt - T1; a = max(0.0, 1 - k / (T2 - T1))
    for sp, c, v, om in shards:
        x = c[0] + v[0] * k; y = c[1] + v[1] * k + 1400 * k * k
        r = sp.rotate(om * k * 57.3, expand=True, resample=Image.BILINEAR)
        if a < 1: r.putalpha(r.getchannel("A").point(lambda p: int(p * a)))
        im.paste(r, (int(x - r.width / 2), int(y - r.height / 2)), r)


def render(num, entry, outdir, preview=None, tmax=45.0, tail=True):
    """preview: список времён — рисуются только эти кадры (проверка), видео не пишется.
    Полный рендер: механика → наезд камеры и затухание на взрыве → перемотка назад к старту (петля, как у образца)."""
    import build_long as BL, io
    sim = SIMS[entry["rule"]](entry.get("seed", 1))
    if getattr(sim, "bg", None) is not None: bgw, tx = sim.bg, None
    else: bgw, tx = make_layers(sim.q, getattr(sim, "wm_xy", (960, 687)))
    sim.hud_xy = getattr(tx, "hud_xy", (1662, 612))                   # счётчик — слева под вопросом
    plan = shatter_plan(first_frame(entry["shatter_from"]), seed=num) if entry.get("shatter_from") and not preview else None
    ff = None if preview else BL.ffmpeg_video(outdir / f"sim{num:02d}.mp4")
    hist = []; frames = {}; fi = 0; sim.th_log = []; keys = []; pv = sorted(preview or [])
    while True:
        t = fi / FPS
        for _ in range(SUB): sim.step(1 / FPS / SUB)
        sim.frame(t)
        if hasattr(sim, "th"): sim.th_log.append((t, sim.th))
        if fi % 2 == 0 and hasattr(sim, "w"): hist = (hist + [sim.w.p.copy()])[-4:]
        keep = preview is None or any(abs(t - x) < 0.5 / FPS for x in pv)
        if keep or getattr(sim, "draw_all", False):          # у механик со следами (звезда) кадр рисуется всегда
            im = bgw.convert("RGBA"); im._blend = True; d = ImageDraw.Draw(im, "RGBA"); sim.draw(im, d, t, hist)
            tb = getattr(sim, "t_burst", None)
            if tb is not None and getattr(sim, "zoom_burst", False) and t > tb:
                u = min(1.0, (t - tb) / 0.6); im = _zoom(im, 1 + getattr(sim, "zoom_amt", 0.85) * (1 - (1 - u) ** 2), getattr(sim, "burst_c", C))
                if sim.end is not None and sim.end - t < 0.6:
                    im = Image.blend(Image.new("RGBA", im.size, (0, 0, 0, 255)), im, float(max(0.0, (sim.end - t) / 0.6)))
            if tx is not None: im.alpha_composite(tx)
            if getattr(sim, "hud", True): draw_hud(ImageDraw.Draw(im), sim.value(), sim.label, sim.hud_xy, 50)
            if plan is not None and t < 0.56: draw_shatter(im, plan, t)
            rgb = im.convert("RGB")
            if preview:
                if keep: frames[round(t, 2)] = rgb
            else:
                ff.stdin.write(rgb.tobytes())
                if fi % 4 == 0 and (tb is None or t <= tb):
                    b = io.BytesIO(); rgb.save(b, "JPEG", quality=88); keys.append(b.getvalue())
        fi += 1
        if (sim.end is not None and t >= sim.end) or t >= max(tmax, getattr(sim, "tmax", 0)) or (preview and t > pv[-1]): break
    sec = fi / FPS
    if preview: return frames, sim
    tail_sec = 0.0
    if tail and keys:                                    # петля как у образца: быстрая перемотка назад к старту
        nt, hold, nk = int(1.25 * FPS), int(0.22 * FPS), len(keys)
        for j in range(nt + hold):
            u = min(1.0, j / nt); e = u * u * (3 - 2 * u)
            fr = Image.open(io.BytesIO(keys[int(round((nk - 1) * (1 - e)))])).convert("RGB")
            if j < 7 and getattr(sim, "zoom_burst", False): fr = Image.blend(Image.new("RGB", fr.size), fr, j / 7)
            ff.stdin.write(fr.tobytes())
        tail_sec = (nt + hold) / FPS
    ff.stdin.close(); ff.wait()
    ev = list(sim.events()) + ([(0.0, "glass", 0)] if plan is not None else [])
    a = build_audio(sec, sim, ev)
    if tail_sec:
        tl = np.zeros(int(round(tail_sec * SR))); wr = whoosh_rev(1.25); tl[:len(wr)] += wr * 0.1; a = np.r_[a, tl]
    BL.write_wav(outdir / f"sim{num:02d}.wav", a)
    return sec + tail_sec, sim.value(), sim.t_full
