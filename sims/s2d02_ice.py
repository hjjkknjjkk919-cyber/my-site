"""s2d02 №13 — Трескающийся лёд (зима, бабушка с дедушкой, снег). Сюжет: ДВОЕ НА ТОНКОМ ЛЬДУ.
Хук: пара плюхается на замёрзшее озеро, оба скользят и врезаются друг в друга → под ними первая трещина.
Каждый удар по льду — новая ветвистая трещина и 2 новых шара; подо льдом плавают карпы кои. Лёд белеет, дрожит, трещина бежит
насквозь — и он ломается: льдины разлетаются по всему кругу, и каждая тоже делит шары. 3,000 — круг полон, всё замерзает,
а вокруг пары вырастает сердце из снежинок.
Запуск: python3 s2d02_ice.py render [out.mp4] [fps] [t_from]  |  python3 s2d02_ice.py probe"""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import s2d02_base as B
from s2d02_base import BaseSim
from mochi_style import W, H, CX, CY, R0, C, smooth

ICE_Y, TH = CY + 34.0, 66.0; ICE_B = ICE_Y + TH                                  # верх льда и толщина
N_BRK, T_BRK, T_CRIT, T_POUR = 1150, 10.8, .8, 6.6                              # сколько шаров выдержит лёд, когда, сколько «держится» и заливка круга
LAND = (CX, ICE_Y); HOOK_C = np.array([CX, ICE_Y - 92.0]); TOOL_ABOVE = 26        # пара стоит на льду; запас спрайта над льдом
T0_, T1_ = 4.5e10, 1.2e11                                                       # общий счётчик TOTAL: от и до
SPEC = dict(tag="#13", name=["CRACKING", "ICE"], q=[["Will the ICE hold"], [("3,000?", True)]], rule=[["Each HIT cracks the ", ("ICE", True)], ["and makes 2 new balls"]],
            k=13, look=16, pal="winter", next_words=["FIRE", "VS", "WATER"], next_num=14, next_look=19, next_pal="stars", kiss=False, wseed=14, snd="crystal", hook="skate", ring="frost", meet=(CX, CY - 20),
            total=lambda n, target: int(round(T0_ * (T1_ / T0_) ** min(1.0, math.log(max(n, 1)) / math.log(target)))))


def half(y): return math.sqrt(max(0.0, 423.0 ** 2 - (y - CY) ** 2))


def cut():
    """Как лёд расколется: заранее известные льдины (многоугольники в координатах мира)."""
    rg = np.random.default_rng(21); w = rg.uniform(.6, 1.5, 13); x = np.r_[0, np.cumsum(w)] / w.sum(); out = []; e = []
    for i, q in enumerate(x):
        a, b = -half(ICE_Y) + 2 * half(ICE_Y) * q, -half(ICE_B) + 2 * half(ICE_B) * q; inner = 0 < i < len(x) - 1; sk = rg.uniform(-15, 15) if inner else 0
        e.append([(CX + a + sk, ICE_Y), (CX + (a + b) / 2 + (rg.uniform(-11, 11) if inner else 0), ICE_Y + TH * .48), (CX + b - sk, ICE_B)])
    for l, r in zip(e[:-1], e[1:]): out.append(np.array(l + r[::-1], float))
    return out, e


FLOES, EDGES = cut()


def crack(rg, x, deep):
    """Трещина: ломаная вниз от точки удара с ветвями. Возвращает [(точки, уровень)]."""
    out = []
    def go(x, y, a, L, lv):
        p = [(x, y)]
        while L > 0:
            a += rg.normal(0, .34); a = a + (math.pi / 2 - a) * .10; st = rg.uniform(6, 12); x += math.cos(a) * st; y += math.sin(a) * st; L -= st
            if not (ICE_Y - 1 <= y <= ICE_B + 1) or abs(x - CX) > half(y) - 3: break
            p.append((x, y))
            if lv < 2 and rg.random() < .24: go(x, y, a + rg.choice([-1, 1]) * rg.uniform(.5, 1.1), L * rg.uniform(.4, .8), lv + 1)
        if len(p) > 1: out.append((p, lv))
    go(x, ICE_Y, math.pi / 2 + rg.normal(0, .55), TH * deep * rg.uniform(.6, 1.7), 0); return out


class Sim(BaseSim):
    R = 6.8; TARGET = 3000; GAIN = 2; SPEEDK = 1.30; CD_CIRCLE = .14; SCREEN = False; PULL = 0.0; AIM = 1.0; T_FULL_C = 18.0
    PAL = [(98, 190, 255), (255, 92, 128), (150, 236, 220), (178, 150, 255), (255, 208, 104), (214, 238, 255)]                       # лёд, клюква, мята, сирень, мёд, иней
    def __init__(self):
        self.t_crit = self.t_brk = None; self.cracks = []; self.crumbs = []; self.drops = []; self.hc = None; self.ix = None; super().__init__(seed=14); w = self.w
        w.p[:2] = [[CX - 22, ICE_Y - self.R], [CX + 22, ICE_Y - self.R]]; w.v[:2] = np.array([[-.35, -1], [.35, -1]]) / math.hypot(.35, 1) * self.V
        self.fp = np.array([q.mean(0) for q in FLOES]); self.f0 = self.fp.copy(); self.fv = np.zeros_like(self.fp); self.fa = np.zeros(len(FLOES)); self.fo = np.zeros(len(FLOES)); self.fw = np.array([(np.ptp(q[:, 0]) - 12) / 2 * .90 for q in FLOES]); self.fh = np.full(len(FLOES), TH / 2 * .92); self.fr = np.hypot(self.fw, self.fh)
        rg = np.random.default_rng(8); a = rg.permutation(len(FLOES)) * 2.399; r = 330 * np.sqrt((np.arange(len(FLOES)) + .5) / len(FLOES)); self.home = C + np.c_[np.cos(a) * r, np.sin(a) * r]; o = np.argsort(self.home[:, 0]); self.home = self.home[o]; self.spin = rg.uniform(.25, .6, len(FLOES)) * rg.choice([-1, 1], len(FLOES))
    # --- рост: лёд держит N_BRK шаров, пауза «держится», потом круг заливает доверху ---
    def n_des(self, t):
        if self.t_brk is None: return 2 * (N_BRK / 2) ** B._ease(t / T_BRK)
        return N_BRK * (self.TARGET / N_BRK) ** min(1.0, max(0.0, (t - self.t_brk - .15) / T_POUR))
    def tool_area(self): return 261000.0 if self.t_brk is None else float((4 * self.fw * self.fh).sum())
    def pull_center(self): return np.array([CX + self.rng.uniform(-330, 330), ICE_Y + 20]) if self.t_brk is None else C
    def damage(self): return min(1.0, (self.n / N_BRK) ** .55) if self.t_brk is None else 1.0
    def update(self, vt, fps=30):
        super().update(vt, fps)
        if self.t_brk is None and self.t_crit is None and self.n >= N_BRK: self.t_crit = vt; self.ev9.append((vt, "crit", 0, .1, 1.0))
        if self.t_crit is not None and self.t_brk is None:
            self.left = 0
            if vt >= self.t_crit + T_CRIT: self.smash()
    def smash(self):
        """Лёд ломается: льдины разлетаются, крошка и брызги, шары проваливаются в воду."""
        self.t_brk = self.vt; g = self.rng; self.ev9.append((self.vt, "crash", 0, .1, 1.0)); s = np.sign(self.fp[:, 0] - CX); self.fv = np.c_[s * g.uniform(20, 170, len(s)), -g.uniform(120, 460, len(s))]; self.fo = g.uniform(-3.4, 3.4, len(s))
        for _ in range(110): x = CX + g.uniform(-400, 400); self.crumbs.append((x, g.uniform(ICE_Y, ICE_B), g.uniform(-190, 190), -g.uniform(120, 620), self.vt, g.uniform(3, 10), g.uniform(0, 6.28)))
        for _ in range(120): x = CX + g.uniform(-390, 390); self.drops.append((x, ICE_B, g.uniform(-150, 150), -g.uniform(200, 760), self.vt, g.uniform(2, 5.5)))
        w = self.w; w.v[:, 1] += self.V * 1.3; w.v *= (self.V / np.maximum(np.linalg.norm(w.v, axis=1), 1))[:, None]
    def tool_step(self, dt):
        w = self.w
        if self.t_brk is None: w.v[:, 1] += self.V * 1.6 * dt; return              # ко льду: лёгкая «тяжесть»
        f = min(1.0, self.fill() / .8); self.fv += (self.home - self.fp) * (5.0 * (1 - .7 * f)) * dt + np.array([0, 420.0]) * dt * max(0.0, 1 - (self.vt - self.t_brk) / 1.1); self.fv *= math.exp(-dt * (1.5 + 5 * f)); self.fp += self.fv * dt; self.fo += (self.spin * (1 - f) - self.fo) * 1.4 * dt; self.fa += self.fo * dt
        d = self.fp - C; L = np.maximum(np.linalg.norm(d, axis=1), 1e-6); lim = 420 - self.fr; m = L > lim
        if m.any(): n = d[m] / L[m, None]; self.fp[m] = C + n * lim[m, None]; vr = np.maximum(0, np.einsum("ij,ij->i", self.fv[m], n)); self.fv[m] -= 1.5 * vr[:, None] * n
        for i in range(len(self.fp)):                                         # льдины не лезут друг на друга
            q = self.fp - self.fp[i]; L = np.linalg.norm(q, axis=1); r = (self.fr + self.fr[i]) * .82; m = (L < r) & (L > 1e-6)
            if m.any(): n = q[m] / L[m, None]; o = ((r[m] - L[m]) * .25)[:, None] * n; self.fp[m] += o; self.fp[i] -= o.sum(0); self.fv[m] += o * 4
    def collide(self, w, dt):
        n = len(w.p); hit = np.zeros(n, bool)
        if self.t_brk is None:
            m = w.p[:, 1] > ICE_Y - w.r; g = m & (w.v[:, 1] > 0); w.p[m, 1] = ICE_Y - w.r[m]; w.v[g, 1] *= -1; hit[g] = True; self.hc = np.c_[w.p[:, 0] + self.rng.uniform(-80, 80, n), np.full(n, ICE_Y + 80)]; return hit
        self.hc = np.zeros((n, 2))
        for i in range(len(self.fp)):                                         # шар о льдину: повёрнутый прямоугольник
            r = w.p - self.fp[i]; k = np.where((np.abs(r[:, 0]) < self.fr[i] + self.R) & (np.abs(r[:, 1]) < self.fr[i] + self.R))[0]
            if not len(k): continue
            c, s = math.cos(self.fa[i]), math.sin(self.fa[i]); u, v = r[k, 0] * c + r[k, 1] * s, -r[k, 0] * s + r[k, 1] * c; hw, hh = self.fw[i], self.fh[i]; cu, cv = np.clip(u, -hw, hw), np.clip(v, -hh, hh); du, dv = u - cu, v - cv; d = np.hypot(du, dv); ins = d < 1e-6; m = d < self.R
            if not m.any(): continue
            nu, nv = np.where(ins, 0, du / np.maximum(d, 1e-6)), np.where(ins, 0, dv / np.maximum(d, 1e-6)); fx = (hw - np.abs(u)) < (hh - np.abs(v)); nu = np.where(ins & fx, np.sign(u), nu); nv = np.where(ins & ~fx, np.sign(v), nv); cu = np.where(ins & fx, np.sign(u) * hw, cu); cv = np.where(ins & ~fx, np.sign(v) * hh, cv)
            j = k[m]; nu, nv, cu, cv = nu[m], nv[m], cu[m], cv[m]; N = np.c_[nu * c - nv * s, nu * s + nv * c]; w.p[j] = self.fp[i] + np.c_[cu * c - cv * s, cu * s + cv * c] + N * self.R; vr = np.einsum("ij,ij->i", w.v[j] - self.fv[i], N); g = vr < 0; w.v[j[g]] -= 2 * vr[g][:, None] * N[g]; hit[j[g]] = True; self.hc[j] = self.fp[i]
        return hit
    def split(self, idx): self.ix = idx; super().split(idx)
    def hit_center(self, p0): return self.hc[self.ix]
    def hit_fx(self, idx, p0):
        if self.t_brk is None:
            for x, _ in p0[:3]: self.cracks += crack(self.rng, float(x), .45 + .9 * self.damage())
            self.ev9.append((self.vt, "crack", float((p0[0, 0] - CX) / (W / 2)), .1, .35 + .65 * self.damage())); k = 2
        else: self.ev9.append((self.vt, "floe", float((p0[0, 0] - CX) / (W / 2)), .1, .5)); k = 1
        for x, y in p0[:3]:
            for _ in range(k): self.crumbs.append((float(x), float(y) + 4, self.rng.uniform(-130, 130), -self.rng.uniform(60, 240), self.vt, self.rng.uniform(1.6, 4), self.rng.uniform(0, 6.28)))
        self.crumbs = self.crumbs[-220:]


# ---------------- графика ----------------
X0, Y0 = int(CX - 440), int(ICE_Y - TOOL_ABOVE); SW, SH = 880, int(TH + TOOL_ABOVE + 40); K = 2
_G = {}


def disc_mask(r=424.0):
    m = Image.new("L", (W * 2, H * 2), 0); ImageDraw.Draw(m).ellipse(((CX - r) * 2, (CY - r) * 2, (CX + r) * 2, (CY + r) * 2), fill=255); return m.resize((W, H), Image.LANCZOS)


def slab():
    """Лёд: прозрачная голубая плита со светом внутри, пузырьками, снегом сверху и сосульками снизу."""
    if "slab" in _G: return _G["slab"]
    rg = np.random.default_rng(3); w, h = SW * K, SH * K; yy, xx = np.mgrid[0:h, 0:w]; t = np.clip((yy / K - TOOL_ABOVE) / TH, 0, 1)[..., None]; a = np.zeros((h, w, 4), np.float32)
    top, mid, bot = np.array([236, 249, 255.]), np.array([164, 214, 246.]), np.array([86, 158, 222.]); a[..., :3] = np.where(t < .5, top + (mid - top) * t * 2, mid + (bot - mid) * (t * 2 - 1)); n = np.asarray(Image.fromarray(rg.uniform(0, 255, (h // 24 + 1, w // 60 + 1)).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255 - .5
    a[..., :3] += n[..., None] * 34; body = (yy / K >= TOOL_ABOVE) & (yy / K <= TOOL_ABOVE + TH); a[..., 3] = np.where(body, 214 - 46 * t[..., 0], 0); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA"); P = lambda x, y: ((x - X0) * K, (y - Y0) * K); im0, im = im, Image.new("RGBA", (w, h), (255, 255, 255, 0)); d = ImageDraw.Draw(im)
    for _ in range(9):                                                         # косые лучи света в толще
        x = rg.uniform(CX - 420, CX + 400); q = rg.uniform(8, 34); d.polygon([P(x, ICE_Y), P(x + q, ICE_Y), P(x + q - 34, ICE_B), P(x - 34, ICE_B)], fill=(255, 255, 255, int(rg.uniform(46, 104))))
    for _ in range(150): x, y, r = rg.uniform(CX - 418, CX + 418), rg.uniform(ICE_Y + 10, ICE_B - 5), rg.choice([1.2, 1.8, 2.8, 4.0], p=[.4, .3, .2, .1]); a_, b_ = P(x, y); d.ellipse((a_ - r * K, b_ - r * K, a_ + r * K, b_ + r * K), fill=(255, 255, 255, 80), outline=(255, 255, 255, 190), width=1)
    im0.alpha_composite(im.filter(ImageFilter.GaussianBlur(1.2))); im = im0; d = ImageDraw.Draw(im)
    for x in np.arange(CX - 414, CX + 414, 9.0):                               # сосульки
        if rg.random() < .72: L, q = rg.uniform(5, 26), rg.uniform(3, 6); d.polygon([P(x - q, ICE_B - 1), P(x + q, ICE_B - 1), P(x + rg.uniform(-1, 1), ICE_B + L)], fill=(196, 230, 252, 214)); d.line([P(x - q * .4, ICE_B), P(x, ICE_B + L * .7)], fill=(255, 255, 255, 190), width=2)
    d.line([P(CX - 440, ICE_B - 1), P(CX + 440, ICE_B - 1)], fill=(226, 244, 255, 230), width=3); d.line([P(CX - 440, ICE_Y + 8), P(CX + 440, ICE_Y + 8)], fill=(255, 255, 255, 120), width=2)
    x = np.arange(CX - 440, CX + 441, 5.0); s = 5.5 + 2.6 * np.sin(x / 31) + 1.8 * np.sin(x / 12.7 + 1) + rg.uniform(-.8, .8, len(x)); d.polygon([P(a_, ICE_Y - b_) for a_, b_ in zip(x, s)] + [P(a_, ICE_Y + 4.5 + 2 * math.sin(a_ / 17)) for a_ in x[::-1]], fill=(250, 253, 255, 255))     # снег
    d.line([P(a_, ICE_Y + 5 + 2 * math.sin(a_ / 17)) for a_ in x], fill=(176, 212, 242, 210), width=3); m = disc_mask().crop((X0, Y0, X0 + SW, Y0 + SH)).resize((w, h), Image.BILINEAR); im.putalpha(ImageChops.multiply(im.getchannel("A"), m)); _G["slab"] = im; return im


def cracked(sim):
    """Плита с трещинами: дорисовываем только новые, вокруг них лёд белеет."""
    if _G.get("sim") is not sim: _G.update(sim=sim, nc=0, crk=Image.new("RGBA", (SW * K, SH * K), (0, 0, 0, 0)), out=None)
    if _G["out"] is None or _G["nc"] < len(sim.cracks):
        d = ImageDraw.Draw(_G["crk"], "RGBA")
        for p, lv in sim.cracks[_G["nc"]:]: q = [((x - X0) * K, (y - Y0) * K) for x, y in p]; d.line([(x + 2, y + 2) for x, y in q], fill=(40, 100, 172, 150), width=3 - lv + 1); d.line(q, fill=(255, 255, 255, 235 - 60 * lv), width=(4, 2, 1)[lv])
        _G["nc"] = len(sim.cracks); im = slab().copy(); a = im.getchannel("A"); g = _G["crk"].filter(ImageFilter.GaussianBlur(9)); g = np.asarray(g.getchannel("A"), np.float32); fog = np.clip(g * .75 + 46 * sim.damage() ** 2, 0, 100) * (np.asarray(a) > 0); im.alpha_composite(Image.merge("RGBA", (Image.new("L", im.size, 244), Image.new("L", im.size, 251), Image.new("L", im.size, 255), Image.fromarray(fog.astype(np.uint8))))); im.alpha_composite(_G["crk"])
        im.putalpha(ImageChops.lighter(a, ImageChops.multiply(a, im.getchannel("A")))); _G["out"] = im; _G["small"] = im.resize((SW, SH), Image.LANCZOS)
    return _G["out"], _G["small"]


def water():
    """Озеро подо льдом: глубина, лучи света и блики у поверхности."""
    if "water" in _G: return _G["water"]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); t = np.clip((yy - ICE_Y) / (CY + 424 - ICE_Y), 0, 1)[..., None]; a = np.zeros((H, W, 4), np.float32); a[..., :3] = np.array([72, 170, 222]) * (1 - t) ** 1.5 + np.array([8, 30, 84]) * (1 - (1 - t) ** 1.5); ray = np.zeros((H, W), np.float32)
    for x, q, s in ((CX - 250, 46, .30), (CX - 90, 70, .16), (CX + 110, 54, -.14), (CX + 270, 40, -.30)): ray += np.exp(-(((xx - x) - (yy - ICE_Y) * s) / (q * (1 + np.clip(yy - ICE_Y, 0, 900) / 500))) ** 2)
    ray *= np.clip(1 - (yy - ICE_Y) / 330, 0, 1); a[..., :3] += (ray * 62)[..., None] * np.array([.8, 1, 1]); a[..., 3] = np.where(yy > ICE_Y + 6, 226, 0); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); im.putalpha(ImageChops.multiply(im.getchannel("A"), disc_mask())); _G["water"] = im; return im


KOI = [((255, 252, 246), (255, 112, 44), 1.0, 0.0, .52, 1), ((255, 250, 244), (232, 44, 58), .82, 2.3, .44, -1), ((255, 206, 92), (255, 150, 40), .66, 4.2, .60, 1)]     # тело, пятна, размер, фаза, скорость, сторона


def koi(im, t, al=1.0, dive=0.0):
    """Карпы кои плавают подо льдом по кругу; когда лёд ломается — уходят в глубину."""
    for body, spot, k, ph, sp, sd in KOI:
        a = ph + sd * sp * t; x, y = CX + 250 * math.cos(a) * (1 + .3 * dive), ICE_B + 118 + 62 * math.sin(a) + 40 * (1 - k) + 160 * dive; th = math.atan2(62 * math.cos(a) * sd, -250 * math.sin(a) * sd); L = 104 * k; n = 150; S = Image.new("RGBA", (n * 2 * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(S, "RGBA"); T = np.linspace(0, 1, 26)
        sx = L * (.5 - T); sy = L * .16 * np.sin(t * 7.5 * (1 + dive) + ph - 4.2 * T) * T ** 1.4; wd = L * .15 * np.sin(math.pi * np.clip(T, .02, 1) ** .62) ** .8 + .6; P = lambda u, v: ((n + u) * K, (n / 2 + v) * K)
        tx, ty = sx[-1], sy[-1]; an = math.atan2(sy[-1] - sy[-4], sx[-1] - sx[-4]); fin = body + (150,)
        for s in (-1, 1): d.polygon([P(tx + 4, ty), P(tx + L * .27 * math.cos(an + .55 * s), ty + L * .27 * math.sin(an + .55 * s)), P(tx + L * .15 * math.cos(an), ty + L * .15 * math.sin(an))], fill=fin); d.polygon([P(sx[7], sy[7] + s * wd[7] * .8), P(sx[11], sy[11] + s * (wd[7] + L * .15)), P(sx[12], sy[12] + s * wd[12] * .7)], fill=fin)
        side = lambda i, j, q: [P(sx[c], sy[c] - wd[c] * q) for c in range(i, j)] + [P(sx[c], sy[c] + wd[c] * q) for c in range(j - 1, i - 1, -1)]; d.polygon(side(0, 26, 1), fill=body + (255,)); M_ = Image.new("L", S.size, 0); ImageDraw.Draw(M_).polygon(side(0, 26, 1), fill=255); Q = Image.new("RGBA", S.size, spot + (0,)); g = ImageDraw.Draw(Q); rg = np.random.default_rng(int(ph * 10) + 5)
        for c, u, q in ((3, .1, .92), (9, -.45, .80), (11, .1, .95), (13, .5, .72), (18, -.2, .85), (20, .3, .60)): r_ = max(3.0, wd[c] * q); z = P(sx[c], sy[c] + u * wd[c]); g.ellipse((z[0] - r_ * 1.35 * K, z[1] - r_ * K, z[0] + r_ * 1.35 * K, z[1] + r_ * K), fill=spot + (255,))
        Q.putalpha(ImageChops.multiply(Q.getchannel("A"), M_)); S.alpha_composite(Q); Z = Image.new("RGBA", S.size, (255, 255, 255, 0)); ImageDraw.Draw(Z).line([P(sx[c], sy[c] - wd[c] * .25) for c in range(3, 23)], fill=(255, 255, 255, 120), width=int(5 * k) + 2); S.alpha_composite(Z.filter(ImageFilter.GaussianBlur(2)))
        for s in (-1, 1): q = P(sx[2], sy[2] + s * wd[2] * .72); d.ellipse((q[0] - 3.4 * k * K / 2, q[1] - 3.4 * k * K / 2, q[0] + 3.4 * k * K / 2, q[1] + 3.4 * k * K / 2), fill=(26, 20, 40, 255))
        S = S.rotate(-math.degrees(th), resample=Image.BICUBIC, expand=True); S = S.resize((S.width // K, S.height // K), Image.LANCZOS); blue = Image.new("RGBA", S.size, (40, 120, 190, 0)); blue.putalpha(S.getchannel("A").point(lambda v: int(v * .26))); S.alpha_composite(blue); S.putalpha(S.getchannel("A").point(lambda v: int(v * .92 * al))); im.alpha_composite(S, (max(0, int(x - S.width / 2)), max(0, int(y - S.height / 2))))


def draw_under(im, sim, alpha):
    t = getattr(sim, "clock", 0.0); tb = 0.0 if sim.t_brk is None else sim.vt - sim.t_brk; al = alpha * (1 - .45 * smooth(tb / 5)); wt = water()
    if tb > 0:                                                                 # поверхность качается там, где был лёд
        d = Image.new("RGBA", (W, H), (0, 0, 0, 0)); x = np.arange(CX - 424, CX + 425, 8.0); a = 20 * math.exp(-tb * .55); y = ICE_Y + 26 + a * np.sin(x / 58 + tb * 5.2) + a * .5 * np.sin(x / 23 - tb * 7); g = ImageDraw.Draw(d); g.polygon([(p, q) for p, q in zip(x, y)] + [(CX + 424, ICE_B + 10), (CX - 424, ICE_B + 10)], fill=(98, 188, 232, 200)); g.line([(p, q) for p, q in zip(x, y)], fill=(226, 246, 255, 230), width=3)
        if "dm" not in _G: _G["dm"] = disc_mask()
        d.putalpha(ImageChops.multiply(d.getchannel("A"), _G["dm"])); low = wt.copy(); low.paste((0, 0, 0, 0), (0, 0, W, int(ICE_Y + 44))); wt = low; wt.alpha_composite(d)
    im.alpha_composite(wt if al >= .999 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), wt, al)); T = t + sim.vt
    if tb < 1.6: koi(im, T, alpha * (1 - smooth((tb - .5) / 1.1)), smooth(tb / 1.4))
    bub = Image.new("RGBA", (900, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(bub); ox, oy = int(CX - 450), int(CY + 60)
    for i in range(16):                                                        # пузырьки
        x = CX + 330 * math.sin(i * 2.4) + 8 * math.sin(T * 2 + i); L = CY + 400 - ICE_B; y = CY + 400 - ((T * (34 + 7 * (i % 5)) + i * 71) % L); r = 2 + i % 4
        if math.hypot(x - CX, y - CY) < 410: d.ellipse((x - r - ox, y - r - oy, x + r - ox, y + r - oy), outline=(214, 240, 255, int(190 * al)), width=1)
    im.alpha_composite(bub, (ox, oy))


def draw_tool(im, sim, alpha, hook_hv):
    if hook_hv is not None:                                                    # хук: под парой пробегает первая трещина
        sim.clock = hook_hv * B.HS
        if hook_hv >= 1.32 and not sim.cracks: rg = np.random.default_rng(2); sim.cracks += crack(rg, CX - 6, 1.5) + crack(rg, CX + 34, .9)
        ox = 2.5 * math.sin(hook_hv * 60) * math.exp(-(hook_hv - 1.32) * 5) if hook_hv > 1.32 else 0; im.alpha_composite(cracked(sim)[1], (X0, int(Y0 + abs(ox)))); return
    sim.clock = B.T0; big, small = cracked(sim) if sim.t_brk is None or "floes" not in _G or _G.get("fs") is not sim else (None, None); d = None
    if sim.t_brk is None:
        q = 0.0 if sim.t_crit is None else min(1.0, (sim.vt - sim.t_crit) / T_CRIT); j = (1.2 * sim.damage() ** 3 + 4 * q) * math.sin(sim.vt * 83); im.alpha_composite(small, (int(X0 + j), int(Y0 + j * .6)))
        if q > 0:                                                              # трещина бежит насквозь по будущим льдинам, снизу бьёт свет
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(L)
            for e in EDGES[1:-1]:
                u = min(1.0, max(0.0, q * 1.7 - abs(e[1][0] - CX) / 620)) * 2
                if u > 0: pts = [e[0], (e[0][0] + (e[1][0] - e[0][0]) * min(1, u), e[0][1] + (e[1][1] - e[0][1]) * min(1, u))]; pts += [(e[1][0] + (e[2][0] - e[1][0]) * (u - 1), e[1][1] + (e[2][1] - e[1][1]) * (u - 1))] if u > 1 else []; g.line(pts, fill=(255, 255, 255, 255), width=6)
            im.alpha_composite(L.crop((X0, Y0 - 40, X0 + SW, Y0 + SH + 40)).filter(ImageFilter.GaussianBlur(9)), (X0, Y0 - 40)); im.alpha_composite(L)
    else:
        if _G.get("fs") is not sim or "floes" not in _G:                         # льдины: вырезаны из той же плиты со всеми трещинами
            _G["fs"] = sim; out = []
            for q in FLOES:
                c = q.mean(0); e = int(max(np.ptp(q[:, 0]), np.ptp(q[:, 1])) / 2 + 26); m = Image.new("L", (2 * e * K, 2 * e * K), 0); z = c + (q - c) * .95; pt = [((x - c[0] + e) * K, (y - c[1] + e) * K) for x, y in z]; ImageDraw.Draw(m).polygon(pt, fill=255); s = Image.new("RGBA", m.size, (0, 0, 0, 0)); s.paste(big, (int((X0 - c[0] + e) * K), int((Y0 - c[1] + e) * K))); s.putalpha(ImageChops.multiply(s.getchannel("A").point(lambda v: min(255, int(v * 1.32))), m)); g = ImageDraw.Draw(s); g.line(pt + pt[:2], fill=(255, 255, 255, 255), width=5, joint="curve"); out.append(s)
            _G["floes"] = out
        for s, p, a in zip(_G["floes"], sim.fp, sim.fa): r = s.rotate(-math.degrees(a), resample=Image.BICUBIC, expand=True); r = r.resize((r.width // K, r.height // K), Image.LANCZOS); alpha < 1 and r.putalpha(r.getchannel("A").point(lambda v: int(v * alpha))); im.alpha_composite(r, (int(p[0] - r.width / 2), int(p[1] - r.height / 2)))
        f = 1 - (sim.vt - sim.t_brk) / .28
        if f > 0: im.alpha_composite(Image.new("RGBA", (W, H), (232, 246, 255, int(150 * f * f))))
    L = Image.new("RGBA", (900, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(L); keep = []; ox, oy = CX - 450, CY - 450
    for c in sim.crumbs:                                                      # ледяная крошка
        x, y, vx, vy, t0, sz, ro = c; tt = sim.vt - t0; a = tt / 1.1
        if a >= 1: continue
        keep.append(c); px, py, ro = x + vx * tt, y + vy * tt + 460 * tt * tt, ro + tt * 7
        if sim.t_brk is None or t0 < sim.t_brk: py = min(py, ICE_Y - 5)
        d.polygon([(px - ox + sz * math.cos(ro + k * 2.1), py - oy + sz * math.sin(ro + k * 2.1)) for k in range(3)], fill=(226, 244, 255, int(240 * (1 - a) * alpha)))
    sim.crumbs = keep; keep = []
    for c in sim.drops:                                                       # брызги
        x, y, vx, vy, t0, r = c; tt = sim.vt - t0; a = tt / 1.2
        if a >= 1: continue
        keep.append(c); px, py = x + vx * tt - ox, y + vy * tt + 560 * tt * tt - oy; d.ellipse((px - r, py - r, px + r, py + r), fill=(150, 220, 255, int(230 * (1 - a) * alpha)))
    sim.drops = keep
    if sim.crumbs or sim.drops: im.alpha_composite(L, (int(ox), int(oy)))


def flake(d, x, y, r, a, rot=0.0, w=2):
    for k in range(6):
        t = rot + k * math.pi / 3; c, s = math.cos(t), math.sin(t); d.line([(x, y), (x + c * r, y + s * r)], fill=(255, 255, 255, a), width=w)
        for q, l in ((.55, .30), (.80, .20)):
            for sg in (-1, 1): d.line([(x + c * r * q, y + s * r * q), (x + c * r * q + math.cos(t + sg * .9) * r * l, y + s * r * q + math.sin(t + sg * .9) * r * l)], fill=(226, 244, 255, a), width=max(1, w - 1))


def frost():
    """Морозный узор: ледяные перья растут от ободка внутрь."""
    if "frost" in _G: return _G["frost"]
    rg = np.random.default_rng(6); L = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for t in np.linspace(0, 2 * math.pi, 74, endpoint=False):
        t += rg.uniform(-.03, .03); a = t + math.pi + rg.uniform(-.55, .55); x, y = CX + 424 * math.cos(t), CY + 424 * math.sin(t); n = int(rg.uniform(5, 15)); st = 9.0
        for i in range(n):
            x2, y2 = x + math.cos(a) * st, y + math.sin(a) * st; al = int(235 * (1 - i / n) ** .7); d.line([(x * K, y * K), (x2 * K, y2 * K)], fill=(236, 248, 255, al), width=4); b = (n - i) * 2.6 + 3
            for s in (-1, 1): d.line([(x * K, y * K), ((x + math.cos(a + s * .95) * b) * K, (y + math.sin(a + s * .95) * b) * K)], fill=(214, 238, 255, int(al * .8)), width=2)
            x, y = x2, y2; a += rg.normal(0, .07)
    L = L.resize((W, H), Image.LANCZOS); g = L.filter(ImageFilter.GaussianBlur(7)); g.alpha_composite(L); g.putalpha(ImageChops.multiply(g.getchannel("A"), disc_mask())); _G["frost"] = g; return g


def story(im, sim, fin, h):
    """Всё замерзает от ободка внутрь, а вокруг пары по одной загораются снежинки — сердце."""
    k = smooth((h - .15) / 1.1); im.alpha_composite(Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), frost(), k * (1 - smooth((h - B.HOLD) / .5))))
    if h < .75 or getattr(fin, "last", None) is None: return
    m = (np.array(fin.last[0]) + np.array(fin.last[1])) / 2 if h < B.HOLD else getattr(sim, "hm", C); sim.hm = m; L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); al = 1 - smooth((h - B.HOLD) / .4); n = 22; tt = np.linspace(0, 2 * math.pi, 721); hx = np.c_[16 * np.sin(tt) ** 3, -(13 * np.cos(tt) - 5 * np.cos(2 * tt) - 2 * np.cos(3 * tt) - np.cos(4 * tt))]; s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(hx, axis=0), axis=1))]; q_ = np.arange(n) / n * s_[-1]; hp = np.c_[np.interp(q_, s_, hx[:, 0]), np.interp(q_, s_, hx[:, 1])]
    for i in range(n):
        q = (h - .8 - .035 * (i if i <= n // 2 else n - i)) / .28
        if q <= 0: continue
        t = i * .8; x, y = hp[i]; e = 1 + .5 * math.exp(-5 * q) * math.sin(9 * q); r = (8.5 if i % 2 else 11.5) * min(1, q) * e; flake(d, m[0] + x * 5.1, m[1] - 4 + y * 5.0, r, int(255 * al), t + h * .5, 2)
    g = L.filter(ImageFilter.GaussianBlur(5)); im.alpha_composite(g); im.alpha_composite(L)


HOOK_EVENTS = [(1.3, "hit", 0, .1, 1.0), (1.36, "hit", 0, .1, .6), (1.62, "whoosh", -.3, .2, .7), (2.2, "chime", 0, .3, .6)]


def story_events(th0): return [(th0 + .8, "chime", 0, .2, .8)]


def sound(kind, t, x, z, p):
    if kind in ("split", "crack", "floe", "crit"): return [(t, "hit", x, z, .3 + .4 * p)]
    if kind == "crash": return [(t, "boom", 0, .1, 1.0), (t, "cascade", 0, .1, 1.0)]
    return [(t, kind, x, z, p)]


if __name__ == "__main__":
    import sys; B.main(sys.modules[__name__], "out/s2d02/v3/m13_ice.mp4")
