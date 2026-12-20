"""s2d02 №5 — Свадебная дорога (весна, девочка с зонтом). Сюжет: СВАДЬБА.
Стеклянная башня-трасса: ледяная горка → батут → мраморный спуск с лужей лавы → батут → ковровая дорожка к свадебной арке.
Батут и лава делят шар на 2. Через арку шары возвращаются сверху (портал-сердце) — бег по кругу, пока их не 3,000.
Хук: пара падает на стартовую площадку, видит арку внизу → трасса оживает (лава булькает, батуты пружинят) → поехали.
Финал: на 3,000 портал гаснет, шары копятся у арки, на ней звенят колокольчики; пара встречается — фата, поцелуй, конфетти.
Запуск: python3 s2d02_road.py render [out.mp4] [fps] [t_from]  |  python3 s2d02_road.py probe"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import s2d02_base as B
from s2d02_base import BaseSim, sparkle, HS
from mochi_style import W, H, CX, CY, C, smooth, draw_heart

COLL, COLR, TOP, BOT = 604, 1336, 62, 1040            # внутренние стенки стеклянной башни
TH, G = 9.0, 3000.0                                   # полутолщина плит, гравитация
SEGS = [("stone", (606, 238), (770, 246)), ("ice", (770, 246), (1190, 326)), ("tramp", (1214, 490), (1334, 448)),
        ("stone", (1334, 588), (960, 645)), ("lava", (960, 645), (820, 666)), ("stone", (820, 666), (700, 684)),
        ("tramp", (606, 820), (724, 862)), ("carpet", (606, 905), (1194, 1000)), ("stone", (1194, 1000), (1334, 1004))]
SEGS = [(k, np.array(a, float), np.array(b, float)) for k, a, b in SEGS]
KEEP = {"stone": 0.9975, "ice": 1.0, "lava": 1.0, "carpet": 0.997, "tramp": 1.0}     # «трение»: доля скорости за подшаг
EB = {"stone": 0.15, "ice": 0.05, "carpet": 0.12}
LAUNCH = {2: np.array([-0.85, -0.53]), 6: np.array([0.86, -0.51])}                 # батут → куда кидает
LAVA_X = (820, 960)
ENTRY = np.array([800.0, 196.0])                      # портал-сердце: шары возвращаются на верх ледяной горки
ARCH = (1269.0, 872.0, 55.0)                          # центр дуги арки, радиус
LAND = (700.0, 233.0)                                 # хук: пара стоит на стартовой площадке
HOOK_C = (900.0, 360.0)
NO_GLASS = True
SPEC = dict(tag="#05", q=[["Will they reach"], ["the altar at ", ("3,000?", True)]],
            rule=[["Every ", ("BOUNCE", True), " or lava splash"], ["splits a ball in 2"]],
            k=5, pal="spring", next_words=["CRYSTAL", "GEODE"], next_pal="spring", kiss=True, fin_r=13, wseed=7)


class Sim(BaseSim):
    R = 6.0; TARGET = 3000; SCREEN = False; T_FULL_C = 22.0; PULL = 0.0; CD_CIRCLE = 0.3
    PAL = [(255, 248, 240), (255, 192, 208), (246, 214, 160), (214, 184, 240), (190, 226, 255), (255, 156, 186)]   # жемчуг, румянец, шампань, сирень, лёд, роза
    def __init__(self):
        super().__init__(seed=9); w = self.w
        w.container = "screen"; w.R = 1e7; w.normalize = False; w.e_ball = 0.25; w.gravity = lambda t: (0.0, G)
        w.p[:2] = [[LAND[0] - 22, LAND[1] - self.R], [LAND[0] + 22, LAND[1] - self.R]]; w.v[:2] = [[320, 0], [320, 0]]
        self.hit_st = np.full(2, -1); self.tramp_t = {2: -9.0, 6: -9.0}; self.lava_t = -9.0; self.portal_t = -9.0; self.t_port_ev = -9.0
    def fill(self): return self.n * math.pi * self.R ** 2 / ((COLR - COLL) * (BOT - TOP))
    def _add(self, p, v, col):
        super()._add(p, v, col)
        if hasattr(self, "hit_st"): self.hit_st = np.r_[self.hit_st, np.full(len(np.atleast_2d(p)), -1)]
    def walls(self, w):
        P, V, r = w.p, w.v, w.r; n = len(P); hit = np.zeros(n, bool); st = np.full(n, -1)
        for si, (kind, a, b) in enumerate(SEGS):
            ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); q = a + t[:, None] * ab; d = P - q
            dist = np.maximum(np.linalg.norm(d, axis=1), 1e-6); m = dist < r + TH
            if not m.any(): continue
            idx = np.where(m)[0]; nrm = d[idx] / dist[idx][:, None]; P[idx] = q[idx] + nrm * (r[idx] + TH)[:, None]
            if kind == "tramp":                                            # батут: подкидывает по своей траектории
                sp = self.rng.uniform(400, 560, len(idx)); an = self.rng.uniform(-0.15, 0.15, len(idx)); L = LAUNCH[si]
                V[idx] = np.c_[L[0] * np.cos(an) - L[1] * np.sin(an), L[0] * np.sin(an) + L[1] * np.cos(an)] * sp[:, None]
                hit[idx] = True; st[idx] = si; self.tramp_t[si] = self.vt; continue
            if kind == "lava":                                             # лава: горячо! шар подпрыгивает
                V[idx, 1] = -self.rng.uniform(420, 520, len(idx)); V[idx, 0] = np.minimum(V[idx, 0], -140)
                hit[idx] = True; st[idx] = si; self.lava_t = self.vt; continue
            vn = np.einsum("ij,ij->i", V[idx], nrm); g = vn < 0
            V[idx[g]] -= ((1 + EB[kind]) * vn[g])[:, None] * nrm[g]
            if KEEP[kind] < 1:
                vn2 = np.einsum("ij,ij->i", V[idx], nrm)[:, None]; vt = V[idx] - vn2 * nrm; V[idx] = vn2 * nrm + vt * KEEP[kind]
        for ax, lo, hi in ((0, COLL, COLR), (1, TOP, BOT)):
            m = P[:, ax] < lo + r; P[m, ax] = lo + r[m]; V[m, ax] = np.abs(V[m, ax]) * 0.3
            m = P[:, ax] > hi - r; P[m, ax] = hi - r[m]; V[m, ax] = -np.abs(V[m, ax]) * 0.3
        if self.t_done is None:                                            # через арку → обратно наверх через портал-сердце
            m = (P[:, 0] > ARCH[0] - 43) & (P[:, 1] > 905)
            if m.any():
                k = int(m.sum()); ex = self.rng.uniform(790, 1060, k); P[m] = np.c_[ex, 246 + (ex - 770) * 80 / 420 - 44 + self.rng.uniform(-10, 10, k)]
                V[m] = np.c_[self.rng.uniform(160, 300, k), self.rng.uniform(0, 80, k)]; self.portal_t = self.vt
                if self.vt - self.t_port_ev > 0.45: self.t_port_ev = self.vt; self.ev9.append((self.vt, "portal", 0.3, 0.2, min(1.0, k / 6)))
        self._hit = hit; self.hit_st = st
    def collide(self, w, dt): return self._hit if hasattr(self, "_hit") and len(self._hit) == len(w.p) else np.zeros(len(w.p), bool)
    def split(self, idx):
        w = self.w; p0 = w.p[idx].copy(); k = len(idx); st = self.hit_st[idx]
        dirs = np.where((st == 2)[:, None], LAUNCH[2], np.where((st == 6)[:, None], LAUNCH[6], np.array([-0.26, -0.97])))
        sp = np.where(st == 4, self.rng.uniform(440, 540, k), self.rng.uniform(420, 560, k))[:, None]
        def rot(v, a): return np.c_[v[:, 0] * np.cos(a) - v[:, 1] * np.sin(a), v[:, 0] * np.sin(a) + v[:, 1] * np.cos(a)]
        w.v[idx] = rot(dirs, -0.2) * sp; self.cd[idx] = self.CD_CIRCLE; self.cut_t[idx] = self.vt
        k0 = self.n; nv = rot(dirs, 0.2) * sp; tg = np.c_[-dirs[:, 1], dirs[:, 0]]
        self._add(p0 + tg * self.R * 2.1 - dirs * 1.0, nv, self.rng.integers(0, len(self.PAL), k)); self.cut_t[k0:] = self.vt; self.cd[k0:] = self.CD_CIRCLE
        for q in p0[:5]: self.flash.append((float(q[0]), float(q[1]), self.vt))
        self.flash = self.flash[-60:]
        for s_, kind in ((2, "tramp"), (6, "tramp"), (4, "lava")):
            mm = st == s_
            if mm.any(): self.ev9.append((self.vt, kind, float(np.clip((p0[mm, 0].mean() - CX) / (W / 2), -1, 1)), 0.1, min(1.0, mm.sum() / 20)))


# ---------------- графика ----------------
_ST = {}


def up_normal(a, b):
    u = (b - a) / np.linalg.norm(b - a); n = np.array([u[1], -u[0]]); return n if n[1] < 0 else -n
ROSES = [(255, 186, 206), (255, 250, 244), (255, 214, 190), (246, 150, 186)]


def _flowers(d, pts, K, rng, size=7):
    for x, y in pts:
        for _ in range(2):
            lx, ly = x + rng.uniform(-9, 9), y + rng.uniform(-9, 9); a = rng.uniform(0, 6.28)
            d.ellipse(((lx - 6) * K, (ly - 3) * K, (lx + 6) * K, (ly + 3) * K), fill=(110, 170, 110))
        c = ROSES[int(rng.integers(0, len(ROSES)))]; s = size * rng.uniform(0.8, 1.2)
        d.ellipse(((x - s) * K, (y - s) * K, (x + s) * K, (y + s) * K), fill=c)
        d.arc(((x - s * 0.6) * K, (y - s * 0.6) * K, (x + s * 0.6) * K, (y + s * 0.6) * K), 30, 300, fill=tuple(int(v * 0.85) for v in c), width=2 * K)
        d.ellipse(((x - s * 0.25) * K, (y - s * 0.25) * K, (x + s * 0.25) * K, (y + s * 0.25) * K), fill=tuple(int(v * 0.8) for v in c))


def track_static():
    """Статичный слой трассы (2× → даунскейл, кэш): стеклянная башня, плиты из льда/мрамора/ковра, рамы батутов, арка в цветах."""
    if "L" in _ST: return _ST["L"]
    K = 2; L = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(L); rng = np.random.default_rng(4)
    d.rounded_rectangle(((COLL - 10) * K, (TOP - 10) * K, (COLR + 10) * K, (BOT + 10) * K), 34 * K, fill=(24, 12, 40, 96))   # стекло-задник
    sh = Image.new("RGBA", L.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for kind, a, b in SEGS:                                                # мягкие тени плит
        if kind == "tramp": continue
        sd.line([((a[0] + 6) * K, (a[1] + 14) * K), ((b[0] + 6) * K, (b[1] + 14) * K)], fill=(8, 2, 16, 150), width=int(2 * TH * K))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * K))); d = ImageDraw.Draw(L)
    MAT = {"stone": ((176, 128, 158), (238, 208, 224), (255, 242, 248)), "ice": ((110, 176, 226), (186, 230, 255), (246, 252, 255)),
           "carpet": ((186, 150, 170), (246, 230, 236), (255, 248, 250)), "lava": ((150, 90, 110), (214, 170, 186), (240, 214, 224))}
    for kind, a, b in SEGS:
        if kind == "tramp": continue
        lo, mid, hi = MAT[kind]; u = (b - a) / np.linalg.norm(b - a); nup = up_normal(a, b)
        for col, wd, off in ((lo, 2 * TH, 0.0), (mid, 2 * TH - 5, 1.5), (hi, 3, TH - 2)):
            A = a + nup * off; Bp = b + nup * off
            d.line([tuple(A * K), tuple(Bp * K)], fill=col, width=int(wd * K))
            for p in (A, Bp): d.ellipse(((p[0] - wd / 2) * K, (p[1] - wd / 2) * K, (p[0] + wd / 2) * K, (p[1] + wd / 2) * K), fill=col)
        if kind == "ice":                                                  # сосульки снизу
            for s_ in np.arange(0.06, 0.97, 0.07):
                p = a + (b - a) * s_ + np.array([0, TH - 1]); ln = rng.uniform(8, 17)
                d.polygon([((p[0] - 4) * K, p[1] * K), ((p[0] + 4) * K, p[1] * K), (p[0] * K, (p[1] + ln) * K)], fill=(206, 238, 255, 230))
        if kind == "carpet":                                               # ковровая дорожка + золотой кант + лепестки
            A = a + nup * (TH - 3); Bp = b + nup * (TH - 3)
            d.line([tuple(A * K), tuple(Bp * K)], fill=(214, 64, 100), width=int(7 * K))
            for o in (TH + 0.5, TH - 6.5):
                d.line([tuple((a + nup * o) * K), tuple((b + nup * o) * K)], fill=(255, 214, 120), width=int(1.5 * K))
            for s_ in rng.uniform(0.03, 0.97, 22):
                p = a + (b - a) * s_ + nup * (TH - 3); d.ellipse(((p[0] - 3) * K, (p[1] - 1.6) * K, (p[0] + 3) * K, (p[1] + 1.6) * K), fill=(255, 196, 214))
        if kind == "stone":                                                # прожилки мрамора
            for s_ in rng.uniform(0.05, 0.95, int(np.linalg.norm(b - a) / 60)):
                p = a + (b - a) * s_; q = p + u * rng.uniform(14, 30) + nup * rng.uniform(-5, 5)
                d.line([tuple(p * K), tuple(q * K)], fill=(214, 170, 196), width=K)
    for si in (2, 6):                                                      # рамы батутов: ножки + дуга
        a, b = SEGS[si][1], SEGS[si][2]
        for p in (a, b):
            d.line([(p[0] * K, (p[1] + 4) * K), (p[0] * K, (p[1] + 30) * K)], fill=(246, 236, 244), width=5 * K)
            d.ellipse(((p[0] - 7) * K, (p[1] + 27) * K, (p[0] + 7) * K, (p[1] + 34) * K), fill=(214, 190, 214))
        d.line([(a[0] * K, (a[1] + 16) * K), (b[0] * K, (b[1] + 16) * K)], fill=(255, 200, 220), width=6 * K)
    x0, y0, R_ = ARCH                                                      # свадебная арка
    for x in (x0 - R_, x0 + R_):
        d.line([(x * K, (y0 - 2) * K), (x * K, 1004 * K)], fill=(250, 246, 240), width=12 * K)
        d.line([((x - 3) * K, y0 * K), ((x - 3) * K, 1000 * K)], fill=(255, 255, 255), width=3 * K)
    d.arc(((x0 - R_) * K, (y0 - R_) * K, (x0 + R_) * K, (y0 + R_) * K), 180, 360, fill=(250, 246, 240), width=12 * K)
    pts = [(x0 + R_ * math.cos(a_), y0 + R_ * math.sin(a_)) for a_ in np.linspace(math.pi, 2 * math.pi, 9)]
    pts += [(x0 + sg * R_, y) for sg in (-1, 1) for y in np.linspace(y0 + 14, 990, 6)]
    _flowers(d, pts, K, rng)
    d.line([((COLL - 6) * K, (TOP + 24) * K), ((COLL - 6) * K, (BOT - 24) * K)], fill=(255, 255, 255, 60), width=8 * K)   # стенки башни
    d.line([((COLR + 6) * K, (TOP + 24) * K), ((COLR + 6) * K, (BOT - 24) * K)], fill=(255, 255, 255, 60), width=8 * K)
    d.rounded_rectangle(((COLL - 10) * K, (TOP - 10) * K, (COLR + 10) * K, (BOT + 10) * K), 34 * K, outline=(255, 236, 246, 150), width=3 * K)
    d.rounded_rectangle(((COLL - 40) * K, (BOT + 10) * K, (COLR + 40) * K, (BOT + 34) * K), 10 * K, fill=(236, 214, 226))       # мраморный цоколь
    d.line([((COLL - 34) * K, (BOT + 14) * K), ((COLR + 34) * K, (BOT + 14) * K)], fill=(255, 246, 250), width=2 * K)
    _ST["L"] = L.resize((W, H), Image.LANCZOS)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)                                          # кэш свечения лавы
    a, b = SEGS[4][1], SEGS[4][2]; gd.line([tuple(a + [0, -6]), tuple(b + [0, -6])], fill=(255, 120, 90, 200), width=30)
    _ST["G"] = g.filter(ImageFilter.GaussianBlur(16))
    return _ST["L"]


def draw_under(im, sim, alpha):
    L = track_static()
    if alpha < 1: L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(L)


def draw_tool(im, sim, alpha, hook_hv):
    """Живые части поверх шаров: лава с пузырями, мембраны батутов, порталы, искры льда, блики стекла."""
    if alpha <= 0: return
    if hook_hv is not None: t = hook_hv * HS; alive = smooth((hook_hv - 1.3) / 0.3); tr = {2: -9.0, 6: -9.0}; lt = -9.0; pt = -9.0; tt = t
    else: t = sim.vt + B.T0; alive = 1.0; tr = sim.tramp_t; lt = sim.lava_t; pt = sim.portal_t; tt = sim.vt
    track_static(); A = int(255 * alpha)
    gk = (0.55 + 0.25 * math.sin(t * 3.1) + 0.3 * max(0.0, 1 - (tt - lt) / 0.3)) * (0.5 + 0.5 * alive) * alpha
    G = _ST["G"].copy(); G.putalpha(G.getchannel("A").point(lambda v: int(v * min(1.0, gk)))); im.alpha_composite(G)
    d = ImageDraw.Draw(im, "RGBA"); a, b = SEGS[4][1], SEGS[4][2]; nup = up_normal(a, b)
    poly = []
    for s_ in np.linspace(0, 1, 18): p = a + (b - a) * s_ + nup * (TH - 2 + 2.5 * math.sin(t * 5 + s_ * 9) * (0.4 + 0.6 * alive)); poly.append(tuple(p))
    for s_ in np.linspace(1, 0, 6): p = a + (b - a) * s_ - nup * 3; poly.append(tuple(p))
    d.polygon(poly, fill=(255, 112, 84, A)); d.line(poly[:18], fill=(255, 210, 120, A), width=3)
    for j in range(7):                                                     # пузыри лавы
        ph = (t * (0.9 + 0.13 * j) + j * 0.37) % 1.0; s_ = (j + 0.5) / 7; p = a + (b - a) * s_ + nup * (TH + 2 + 16 * ph)
        r = (2.5 + 3 * ph) * (0.5 + 0.5 * alive); d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), outline=(255, 170, 110, int(A * (1 - ph))), width=2)
    for si in (2, 6):                                                      # мембраны батутов: прогиб после удара
        a, b = SEGS[si][1], SEGS[si][2]; k = max(0.0, 1 - (tt - tr[si]) / 0.18); wob = 0.0 if hook_hv is None else alive * 4 * math.sin(t * 14) * math.exp(-max(0, hook_hv - 1.3) * 3)
        m = (a + b) / 2 + np.array([0, 7 * k + wob]); pts = [tuple(a), tuple(m), tuple(b)]
        d.line(pts, fill=(250, 96, 140, A), width=8, joint="curve"); d.line(pts, fill=(255, 226, 236, A), width=2)
    x0, y0, R_ = ARCH; pk = (0.45 + 0.2 * math.sin(t * 4)) * (0.4 + 0.6 * alive) + 0.35 * max(0.0, 1 - (tt - pt) / 0.25)
    if sim is not None and sim.t_done is not None: pk *= max(0.0, 1 - (sim.vt - sim.t_done) / 0.5)
    if pk > 0.01:                                                          # портал в арке и портал-сердце наверху
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.ellipse((x0 - R_ + 12, y0 - R_ + 14, x0 + R_ - 12, 1000), fill=(255, 150, 200, int(150 * pk * alpha)))
        draw_heart(gd, ENTRY[0], ENTRY[1] - 10, 30, 170 * pk * alpha); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(im, "RGBA")
        for j in range(6):
            an = t * 2.2 + j * 1.047; sparkle(d, x0 + math.cos(an) * 30, 930 + math.sin(an) * 50, 5, 200 * pk * alpha)
            an = -t * 2.6 + j * 1.047; sparkle(d, ENTRY[0] + math.cos(an) * 34, ENTRY[1] - 10 + math.sin(an) * 26, 4, 200 * pk * alpha)
    a, b = SEGS[1][1], SEGS[1][2]                                          # искры льда
    for j in range(5):
        ph = (t * 0.8 + j * 0.23) % 1.0; p = a + (b - a) * ((j * 0.21 + 0.1) % 1.0) - np.array([0, TH + 2])
        sparkle(d, p[0], p[1], 3 + 5 * math.sin(ph * math.pi), 230 * math.sin(ph * math.pi) * alpha)
    for x in (COLL + 12, COLR - 16):                                       # блики стекла поверх шаров
        d.line([(x, TOP + 40), (x, BOT - 60)], fill=(255, 255, 255, int(26 * alpha)), width=4)


def hook_prop(im, hv, poses):
    """Чеховское ружьё: у неё букетик (3 цветка сакуры на стебельках) — до уменьшения."""
    a = 1 - smooth((hv - 1.9) / 0.2)
    if a <= 0: return
    for x, y, r, sg in poses:
        if sg < 0: continue
        d = ImageDraw.Draw(im, "RGBA"); bx, by = x + r * 1.25, y - r * 0.35
        for j, (dx, dy) in enumerate(((-6, -14), (4, -18), (10, -9))):
            fx, fy = bx + dx * r / 30, by + dy * r / 30; d.line([(bx, by + r * 0.35), (fx, fy)], fill=(90, 170, 90, int(255 * a)), width=3)
            fr = r * 0.17
            for q in range(5):
                an = q * 1.2566 + j; px, py = fx + math.cos(an) * fr, fy + math.sin(an) * fr; d.ellipse((px - fr * 0.75, py - fr * 0.75, px + fr * 0.75, py + fr * 0.75), fill=(255, 200, 225, int(255 * a)))
            d.ellipse((fx - fr * 0.4, fy - fr * 0.4, fx + fr * 0.4, fy + fr * 0.4), fill=(255, 214, 120, int(255 * a)))
        d.polygon([(bx - r * 0.2, by + r * 0.1), (bx + r * 0.2, by + r * 0.1), (bx, by + r * 0.45)], fill=(255, 255, 255, int(230 * a)))


def draw_veil(im, x, y, r, k, side):
    """Фата: полупрозрачный тюль от макушки назад-вниз (в сторону от жениха) + жемчужный ободок."""
    if k <= 0: return
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    top = (x + side * r * 0.1, y - r * 1.1); L_ = r * 3.4 * k
    poly = [(top[0] - side * r * 0.5, top[1]), top, (top[0] + side * r * 1.9, top[1] + L_ * 0.3), (top[0] + side * r * 2.7, top[1] + L_), (top[0] + side * r * 0.9, top[1] + L_ * 1.05), (x + side * r * 1.0, y - r * 0.1)]
    d.polygon(poly, fill=(255, 255, 255, int(140 * k))); d.line(poly[2:5], fill=(255, 255, 255, int(220 * k)), width=2)
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(1.2))); d = ImageDraw.Draw(im, "RGBA")
    for j in range(5):
        an = math.pi * (1.1 + 0.2 * j) if side < 0 else math.pi * (1.9 - 0.2 * j)
        px, py = x + math.cos(an) * r * 0.95, y - r * 0.15 + math.sin(an) * r * 0.95; d.ellipse((px - 1.8, py - 1.8, px + 1.8, py + 1.8), fill=(255, 250, 240, int(255 * k)))


_CONF = np.random.default_rng(21)
CONF = [(float(_CONF.uniform(-1, 1)), float(_CONF.uniform(0.6, 1.2)), float(_CONF.uniform(0, 6.28)), int(_CONF.integers(0, 3))) for _ in range(40)]


def story(im, sim, fin, h):
    """Свадьба: колокольчики на арке звенят и арка расцветает светом, на ней фата, лепестки-конфетти над парой."""
    x0, y0, R_ = ARCH; fa = 1 - smooth((h - B.HOLD) / 0.35); d = ImageDraw.Draw(im, "RGBA")
    if fa > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).arc((x0 - R_ - 6, y0 - R_ - 6, x0 + R_ + 6, y0 + R_ + 6), 180, 360, fill=(255, 230, 160, int(200 * fa * smooth(h / 0.3))), width=22)
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im, "RGBA")
        for sg in (-1, 1):                                                 # два золотых колокольчика качаются
            sw = 0.5 * math.sin(h * 9) * math.exp(-h * 1.5) * sg; bx, by = x0 + sg * 13, y0 - R_ + 6
            ex, ey = bx + math.sin(sw) * 22, by + math.cos(sw) * 22; d.line([(bx, by), (ex, ey)], fill=(200, 160, 90, int(255 * fa)), width=2)
            d.pieslice((ex - 11, ey - 12, ex + 11, ey + 12), 180, 360, fill=(255, 214, 120, int(255 * fa))); d.rectangle((ex - 11, ey - 1, ex + 11, ey + 3), fill=(236, 180, 90, int(255 * fa)))
            d.ellipse((ex - 3, ey + 2, ex + 3, ey + 8), fill=(200, 140, 70, int(255 * fa)))
    if getattr(fin, "last", None) is None: return
    her, him = fin.last[1], fin.last[0]
    draw_veil(im, her[0], her[1], fin.r, smooth((h - 0.25) / 0.4), 1 if her[0] >= him[0] else -1)
    if fin.meet is None or h < 1.45: return
    M = fin.meet[2]; d = ImageDraw.Draw(im, "RGBA"); q = h - 1.45
    for u, sp, ph, ci in CONF:
        x = M[0] + u * 90 + 10 * math.sin(q * 3 + ph); y = M[1] - 110 + sp * 90 * q + 30 * q * q
        a = 255 * min(1, q / 0.2) * (1 - smooth((q - 0.9) / 0.35))
        if a <= 0: continue
        col = [(255, 255, 255), (255, 190, 214), (255, 226, 150)][ci]; r = 3.2
        d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=col + (int(a),))


HOOK_EVENTS = [(0.05, "fall", -0.1, 0.4, 1.0), (0.3, "fall", 0.1, 0.4, 0.8), (0.62, "thump", -0.1, 0.2, 0.5), (0.62, "pop", -0.1, 0.1, 0.8),
               (0.84, "thump", 0.1, 0.2, 0.5), (0.84, "bubble", 0.1, 0.1, 0.8), (1.02, "tynk", -0.2, 0.15, 1), (1.1, "tynk", 0.2, 0.15, 2),
               (1.12, "bubble", 0, 0.3, 0.5), (1.3, "hiss", 0, 0.2, 0.8), (1.32, "bubble", 0, 0.2, 1.0), (1.4, "thump", 0.3, 0.1, 0.6),
               (1.62, "whoosh", -0.3, 0.2, 0.7), (2.2, "slip", 0, 0.3, 0.8)]


def story_events(th0):
    return [(th0 + 0.2, "chime", 0, 0.2, 1.0), (th0 + 0.35, "chime", 0.3, 0.2, 0.8), (th0 + 0.5, "chime", -0.3, 0.2, 0.7),
            (th0 + 1.45, "furin", 0, 0.2, 0.9), (th0 + 1.5, "tynk", -0.2, 0.1, 3), (th0 + 1.6, "tynk", 0.2, 0.1, 5)]


def sound(kind, t, x, z, p):
    if kind == "tramp": return [(t, "thump", x, z, 0.3 + 0.4 * p), (t + 0.02, "tynk", x, z, int(1 + 4 * p))]
    if kind == "lava": return [(t, "hiss", x, z, 0.25 + 0.4 * p), (t + 0.03, "bubble", x, z, p)]
    if kind == "portal": return [(t, "whoosh", x, z, 0.25 * p)]
    return [(t, kind, x, z, p)]


if __name__ == "__main__":
    import sys; B.main(sys.modules[__name__], "out/s2d02/m05_road.mp4")
