"""s2d02 №4 — Шестерня на зубчатом венце (весна, девочка с зонтом, дождь с молниями). Сюжет: ПРЕДЛОЖЕНИЕ.
Внутри круга — золотой зубчатый венец (кольцо). Хук: пара падает на зубья внизу, влюблены → маленькая розово-золотая
шестерня внизу слева со скрежетом оживает и КАТИТСЯ ПО ЗУБЬЯМ венца, раскачиваясь маятником. Раздавленный ею шар
делится на 2, а шестерня растёт (+1 зуб). Круг переполняется → лопается; венец остаётся. На 10,000 у шестерни столько же
зубьев, сколько у венца: она встаёт в кольцо идеально (щелчок), на венце вспыхивает розовый бриллиант, колечко летит к паре.
Запуск: python3 s2d02_gear.py render [out.mp4] [fps] [t_from]  |  python3 s2d02_gear.py probe"""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import s2d02_base as B
from s2d02_base import BaseSim, sparkle, HS
from mochi_style import W, H, CX, CY, R0, C, GOLD, smooth, draw_heart

NR, D, N0 = 60, 18, 10                                # зубьев у венца, глубина зуба, зубьев у шестерни на старте
ROUT = R0 - 6; RROOT = R0 - 22; RTIP = RROOT - D; RP = RROOT - D / 2   # венец: обод, впадины, вершины, делительная окружность
AMP, OM, TAU0 = 0.8, 2 * math.pi / 6.5, 1.0 * HS      # маятник по низу венца; TAU0 — сколько он уже катился в хуке
SPEC = dict(tag="#04", q=[["Will the GEAR"], ["fit at ", ("10,000?", True)]],
            rule=[["Each ball the ", ("GEAR", True), " crushes"], ["splits in 2 — and it grows"]],
            k=4, pal="spring", next_words=["WEDDING", "ROAD"], next_pal="spring", kiss=False, wseed=4, snd="musicbox", hook="catch", ring="none")


def rp_of(N): return RP * N / NR
def alpha_at(tau): return math.pi / 2 + AMP * math.cos(OM * tau)          # τ=0 — низ-лево, дальше качается по зубьям
def cog_pose(tau, N, rp):
    """Центр, поворот, скорость центра и угловая скорость шестерни, катящейся без проскальзывания внутри венца."""
    al = alpha_at(tau); ald = -AMP * OM * math.sin(OM * tau); dc = RP - rp; u = np.array([math.cos(al), math.sin(al)])
    th = al * (1 - NR / N) + math.pi / N                                   # +полшага: зуб шестерни входит во ВПАДИНУ венца в точке касания
    return C + u * dc, th, dc * ald * np.array([-u[1], u[0]]), ald * (1 - NR / N), al


def teeth_poly(cx, cy, rp, N, th, dep, inward=False):
    """Трапецеидальные зубья вокруг делительной окружности rp: наружу (шестерня) или внутрь (венец)."""
    st = 2 * math.pi / N; rt, rb = (rp - dep / 2, rp + dep / 2) if inward else (rp + dep / 2, rp - dep / 2); P = []
    for k in range(N):
        a = th + k * st
        for da, r in ((-0.29, rb), (-0.17, rt), (0.17, rt), (0.29, rb)): P.append((cx + r * math.cos(a + da * st), cy + r * math.sin(a + da * st)))
        for f in (0.43, 0.57): P.append((cx + rb * math.cos(a + f * st), cy + rb * math.sin(a + f * st)))
    return P


class Sim(BaseSim):
    R = 6.4; TARGET = 10000; SPEEDK = 1.6; FLOOR = RTIP; AIM = 3.0; PULL = 0.4
    PAL = [(255, 210, 77), (242, 150, 120), (160, 220, 255), (224, 110, 84), (150, 232, 200), (255, 176, 70)]   # золото, роза, лёд-бриллиант, коралл, мята, янтарь
    def __init__(self):
        self.N = N0; self.rpv = rp_of(N0); self.tau = TAU0; self.t_click = None; self.t_grow = -9.0
        self.cc, self.th, self.vc, self.omc, self.al = cog_pose(self.tau, self.N, self.rpv); super().__init__(seed=5)
        self.w.R = RTIP + 4
    def n_goal(self): return int(N0 + (NR - 1 - N0) * (max(0, self.n - 2) / (self.TARGET - 2)) ** 0.45)
    def tool_area(self): return math.pi * (self.rpv + D * 0.5) ** 2
    def pull_center(self): return self.cc
    def hit_center(self, p0): return self.cc
    def tool_step(self, dt):
        if self.t_done is None:
            self.tau += dt; ng = self.n_goal()
            if ng > self.N: self.N = ng; self.t_grow = self.vt; self.ev9.append((self.vt, "grow", float((self.cc[0] - CX) / (W / 2)), 0.1, 0.5))
        self.rpv += (rp_of(self.N) - self.rpv) * min(1.0, dt * 10)
        self.cc, self.th, self.vc, self.omc, self.al = cog_pose(self.tau, self.N, self.rpv)
        if self.t_done is not None: self.vc = self.vc * 0; self.omc = 0.0
    def collide(self, w, dt):
        hit = np.zeros(len(w.p), bool); rel = w.p - self.cc; dist = np.maximum(np.linalg.norm(rel, axis=1), 1e-6)
        lim = self.rpv + D * 0.3 + w.r; m = dist < lim
        if not m.any(): return hit
        idx = np.where(m)[0]; nrm = rel[idx] / dist[idx][:, None]; w.p[idx] = self.cc + nrm * lim[idx][:, None]
        if self.phase != "screen":                                         # зажат между шестернёй и зубьями венца → выдавливается вбок
            q = w.p[idx] - C; wr = w.R - w.r[idx]; o = np.linalg.norm(q, axis=1) > wr
            if o.any():
                j = idx[o]; ang = np.arctan2(q[o, 1], q[o, 0]); sg = np.sign((ang - self.al + math.pi) % (2 * math.pi) - math.pi); sg[sg == 0] = 1
                for _ in range(3):
                    pp = C + wr[o][:, None] * np.c_[np.cos(ang), np.sin(ang)]; short = lim[j] - np.linalg.norm(pp - self.cc, axis=1)
                    ang = ang + sg * np.maximum(short, 0) / wr[o] * 1.2
                w.p[j] = C + wr[o][:, None] * np.c_[np.cos(ang), np.sin(ang)]
                nrm[o] = np.c_[-np.sin(ang) * sg, np.cos(ang) * sg] * 0.7 - np.c_[np.cos(ang), np.sin(ang)] * 0.7
        rr = w.p[idx] - self.cc; vb = self.vc + self.omc * np.c_[-rr[:, 1], rr[:, 0]]   # зубья тащат шар по ходу качения
        vr = np.einsum("ij,ij->i", w.v[idx] - vb, nrm); g = vr < 0
        w.v[idx[g]] -= ((1.9 if self.phase != "screen" else 1.0) * vr[g])[:, None] * nrm[g]; w.v[idx] += vb * 0.3
        hit[idx] = True; return hit
    def on_done(self): self.t_click = self.vt; self.N = NR; self.ev9.append((self.vt, "click", 0, 0, 1))


# ---------------- графика ----------------
ROSE, ROSE_HI, ROSE_LO, PLUM = (238, 170, 160), (255, 222, 206), (170, 96, 104), (54, 26, 46)


def gear_layer(rp, N, th, alpha=1.0, click=0.0, grow=0.0):
    """Розово-золотая шестерня 2× с даунскейлом: тень, металл с бликом, зубья под шаг венца, фаска,
    5 изогнутых спиц с окнами-«лепестками», золотая ступица с винтами. Центр слоя = центр шестерни."""
    K = 2; rg = rp - D / 2; S = int((rp + D / 2 + 40) * 2 * K); c = S / 2; L = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    P = teeth_poly(c, c, rp * K, N, th, D * K)
    wins = []
    for j in range(3):                                                    # сплошной диск с тремя сквозными сердечками (вместо спиц «колеса телеги»)
        a_ = th + j * 2 * math.pi / 3; cx_, cy_ = c + rg * 0.53 * K * math.cos(a_), c + rg * 0.53 * K * math.sin(a_)
        sc = rg * 0.2 * K / 16; up = (math.cos(a_), math.sin(a_)); rt = (-up[1], up[0]); pts = []
        for t_ in np.linspace(0, 2 * math.pi, 48, endpoint=False):
            hx = 16 * math.sin(t_) ** 3; hy = 13 * math.cos(t_) - 5 * math.cos(2 * t_) - 2 * math.cos(3 * t_) - math.cos(4 * t_) + 2
            pts.append((cx_ + (rt[0] * hx + up[0] * hy) * sc, cy_ + (rt[1] * hx + up[1] * hy) * sc))
        wins.append(pts)
    m = Image.new("L", (S, S), 0); md = ImageDraw.Draw(m); md.polygon(P, fill=255)
    for pts in wins: md.polygon(pts, fill=0)
    sh = Image.new("RGBA", (S, S), (10, 4, 16, 0)); sh.putalpha(ImageChops.offset(m, 8 * K, 12 * K).point(lambda v: int(v * 0.6)))   # тень — со сквозными окнами
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10 * K)))
    yy, xx = np.mgrid[0:S, 0:S]; q = np.clip(((xx - c) * 0.6 + (yy - c) * 0.8) / (rg * K * 2) + 0.5, 0, 1)   # металл: светлый верх-лево → тёмный низ-право
    hi, lo = np.array([255, 214, 196]), np.array([196, 112, 118]); body = np.zeros((S, S, 4), np.uint8)
    for ch in range(3): body[..., ch] = (hi[ch] + (lo[ch] - hi[ch]) * q).astype(np.uint8)
    body[..., 3] = np.array(m); L.alpha_composite(Image.fromarray(body)); d = ImageDraw.Draw(L)
    d.polygon(P, outline=(150, 78, 92), width=3 * K)
    for rr_, col, w_ in ((0.86, (176, 96, 106), 4), (0.83, (255, 226, 210), 2)):                   # фаска у корня зубьев
        r_ = rg * rr_ * K; d.ellipse((c - r_, c - r_, c + r_, c + r_), outline=col, width=w_ * K)
    for pts in wins:                                                      # кромка окон: тёмная фаска + светлый блик
        d.line(pts + pts[:1], fill=(150, 78, 92), width=3 * K); d.line(pts[16:], fill=(255, 226, 210), width=K)
    hub = max(16, rg * 0.2) * K
    d.ellipse((c - hub - 5 * K, c - hub - 5 * K, c + hub + 5 * K, c + hub + 5 * K), fill=(150, 90, 60))
    d.ellipse((c - hub, c - hub, c + hub, c + hub), fill=GOLD); d.ellipse((c - hub * 0.5, c - hub * 0.5, c + hub * 0.5, c + hub * 0.5), fill=(255, 236, 180))
    for j in range(4):
        a_ = th + j * math.pi / 2; x, y = c + hub * 0.75 * math.cos(a_), c + hub * 0.75 * math.sin(a_); r_ = hub * 0.12
        d.ellipse((x - r_, y - r_, x + r_, y + r_), fill=(150, 100, 50))
    gl = Image.new("L", (S, S), 0); ImageDraw.Draw(gl).ellipse((c - rg * 0.8 * K, c - rg * 0.95 * K, c + rg * 0.1 * K, c - rg * 0.25 * K), fill=90)
    L.alpha_composite(Image.merge("RGBA", (Image.new("L", (S, S), 255),) * 3 + (ImageChops.multiply(gl.filter(ImageFilter.GaussianBlur(14 * K)), m),)))
    click = max(click, grow * 0.6)
    if click > 0:                                                         # щелчок / новый зуб: зубья вспыхивают золотом
        g = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(g).polygon(P, outline=(255, 230, 150, int(255 * click)), width=10 * K)
        L.alpha_composite(g.filter(ImageFilter.GaussianBlur(8 * K))); L.alpha_composite(g)
    L = L.resize((S // K, S // K), Image.LANCZOS)
    if alpha < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * alpha)))
    return L


def draw_gem(d, x, y, s, a=255):
    """Огранённый розовый бриллиант: корона + павильон, грани, блик."""
    top = [(x - s, y), (x - s * 0.55, y - s * 0.55), (x + s * 0.55, y - s * 0.55), (x + s, y)]
    d.polygon(top + [(x, y + s * 1.25)], fill=(255, 120, 180, a)); d.polygon(top, fill=(255, 170, 210, a))
    d.polygon([(x - s * 0.55, y - s * 0.55), (x, y), (x + s * 0.55, y - s * 0.55)], fill=(255, 205, 230, a))
    d.line([(x - s, y), (x, y + s * 1.25), (x + s, y)], fill=(200, 70, 130, a), width=max(1, int(s / 8)))
    d.line([(x - s * 0.3, y), (x, y + s * 1.25), (x + s * 0.3, y)], fill=(230, 100, 160, a), width=max(1, int(s / 12)))
    d.polygon([(x - s * 0.4, y - s * 0.45), (x - s * 0.15, y - s * 0.45), (x - s * 0.5, y - s * 0.05)], fill=(255, 245, 250, a))


_RING = {}


def ring_layer_gear():
    """Золотой зубчатый венец (2× → даунскейл, кэш): тень внутрь круга, металл, гравировка-канавка, фаска зубьев.
    Возвращает (слой, свечение зубьев для щелчка); левый верх слоя = (CX - ROUT - 30, CY - ROUT - 30)."""
    if "L" in _RING: return _RING["L"], _RING["G"]
    K = 2; S = int((ROUT + 30) * 2 * K); c = S / 2; L = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    P = teeth_poly(c, c, RP * K, NR, 0.0, D * K, inward=True)
    m = Image.new("L", (S, S), 0); md = ImageDraw.Draw(m); md.ellipse((c - ROUT * K, c - ROUT * K, c + ROUT * K, c + ROUT * K), fill=255); md.polygon(P, fill=0)
    sh = Image.new("RGBA", (S, S), (10, 4, 16, 0)); sh.putalpha(m.point(lambda v: int(v * 0.6)))
    L.alpha_composite(ImageChops.offset(sh, 6 * K, 10 * K).filter(ImageFilter.GaussianBlur(9 * K)))
    yy, xx = np.mgrid[0:S, 0:S]; rr = np.hypot(xx - c, yy - c) / K
    q = np.clip(((xx - c) * 0.55 + (yy - c) * 0.8) / (ROUT * K * 2) + 0.5, 0, 1)
    band = np.clip(1 - np.abs(rr - (RROOT + 6)) / 14, 0, 1) ** 2                       # блик по середине обода
    teeth = rr < RROOT + 3; body = np.zeros((S, S, 4), np.uint8)        # обод — розовое золото, зубья — жёлтое (помолвочное кольцо)
    hiR, loR, hiY, loY = np.array([255, 214, 200]), np.array([176, 104, 100]), np.array([255, 236, 150]), np.array([206, 146, 46])
    for ch in range(3): body[..., ch] = np.clip(np.where(teeth, hiY[ch] + (loY[ch] - hiY[ch]) * q, hiR[ch] + (loR[ch] - hiR[ch]) * q) + 40 * band, 0, 255).astype(np.uint8)
    body[..., 3] = np.array(m); L.alpha_composite(Image.fromarray(body)); d = ImageDraw.Draw(L)
    d.polygon(P, outline=(140, 86, 40), width=3 * K)
    for r_, col, w_ in ((ROUT - 1, (140, 78, 80), 3), (RROOT + 7, (168, 100, 96), 2), (RROOT + 9, (255, 232, 222), 1)):
        d.ellipse((c - r_ * K, c - r_ * K, c + r_ * K, c + r_ * K), outline=col, width=w_ * K)
    Pi = teeth_poly(c, c, (RP + 2) * K, NR, 0.0, D * K, inward=True)                  # фаска: светлая кромка по зубьям
    d.line(Pi + Pi[:1], fill=(255, 238, 190), width=K)
    G = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(G).polygon(P, outline=(255, 226, 140, 255), width=10 * K)
    G = Image.alpha_composite(G.filter(ImageFilter.GaussianBlur(8 * K)), G)
    _RING["L"] = L.resize((S // K, S // K), Image.LANCZOS); _RING["G"] = G.resize((S // K, S // K), Image.LANCZOS)
    return _RING["L"], _RING["G"]


def draw_under(im, sim, alpha):
    """Венец — под шарами (шары после взрыва пролетают поверх него)."""
    if alpha <= 0: return
    L, G = ring_layer_gear(); o = (int(CX - ROUT - 30), int(CY - ROUT - 30))
    if alpha < 1: L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(L, o)
    d = ImageDraw.Draw(im, "RGBA"); gx, gy = CX, CY - ROUT + 4                 # бриллиант на 12 часах виден сразу (тусклый), вспыхнет на «fit»
    for dx in (-15, 15): d.line([(gx + dx * 0.5, gy + 4), (gx + dx, gy - 15)], fill=(240, 200, 120, int(235 * alpha)), width=4)
    draw_gem(d, gx, gy - 12, 16, int(165 * alpha))
    ck = 0.0 if sim.t_click is None else max(0.0, 1 - (sim.vt - sim.t_click) / 0.8)
    if ck > 0: G2 = G.copy(); G2.putalpha(G.getchannel("A").point(lambda v: int(v * ck * alpha))); im.alpha_composite(G2, o)


def draw_tool(im, sim, alpha, hook_hv):
    if hook_hv is not None:                                               # хук: стоит внизу слева → с 1.3 оживает и катится
        k = max(0.0, hook_hv - 1.3); tau = k * HS
        cc, th, *_ = cog_pose(tau, N0, rp_of(N0)); th += 0.0 if k <= 0 else 0.12 * math.sin(k * 30) * math.exp(-k * 6)
        L = gear_layer(rp_of(N0), N0, th); im.alpha_composite(L, (int(cc[0] - L.width / 2), int(cc[1] - L.height / 2))); return
    ck = 0.0 if sim.t_click is None else max(0.0, 1 - (sim.vt - sim.t_click) / 0.6)
    gr = max(0.0, 1 - (sim.vt - sim.t_grow) / 0.25)
    L = gear_layer(sim.rpv, sim.N, sim.th, alpha, click=ck, grow=gr); im.alpha_composite(L, (int(sim.cc[0] - L.width / 2), int(sim.cc[1] - L.height / 2)))


def hook_prop(im, hv, poses):
    """Чеховское ружьё: у него за спиной красная бархатная коробочка с кольцом (видна до уменьшения)."""
    a = 1 - smooth((hv - 1.9) / 0.2)
    if a <= 0: return
    for x, y, r, sg in poses:
        if sg > 0: continue
        d = ImageDraw.Draw(im, "RGBA"); bx, by, s = x - r * 1.35, y - r * 0.45, r * 0.42
        d.rounded_rectangle((bx - s, by - s * 0.7, bx + s, by + s * 0.7), radius=s * 0.3, fill=(190, 30, 60, int(255 * a)), outline=(120, 10, 40, int(255 * a)), width=2)
        d.rectangle((bx - s, by - s * 0.15, bx + s, by + s * 0.05), fill=(150, 20, 50, int(255 * a)))
        d.ellipse((bx - s * 0.4, by - s * 1.35, bx + s * 0.4, by - s * 0.65), outline=(255, 214, 120, int(255 * a)), width=3)
        draw_gem(d, bx, by - s * 1.5, s * 0.28, int(255 * a)); sparkle(d, bx + s * 0.6, by - s * 1.6, 6 + 3 * math.sin(hv * 9), 230 * a)


def story(im, sim, fin, h):
    """Предложение: на шестерне-кольце вспыхивает бриллиант → маленькое колечко летит к паре и висит над ними."""
    d = ImageDraw.Draw(im, "RGBA"); gx, gy = CX, CY - ROUT + 4                  # бриллиант садится на верх венца
    fa = 1 - smooth((h - B.HOLD) / 0.35)                                  # люк: бриллиант гаснет вместе с шестернёй
    kp = smooth(h / 0.35); s = 46 * (kp + 0.25 * math.sin(math.pi * min(1, h / 0.35))) * fa
    if s > 1:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((gx - s * 2.2, gy - s * 2.2, gx + s * 2.2, gy + s * 2.2), fill=(255, 150, 200, 130))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(26))); d = ImageDraw.Draw(im, "RGBA"); draw_gem(d, gx, gy, s)
        for j in range(4): a = h * 3 + j * 1.57; sparkle(d, gx + math.cos(a) * s * 1.7, gy + math.sin(a) * s * 1.2, 9 + 5 * math.sin(h * 8 + j), 220)
    if fin.meet is None or h < 0.8: return
    M = (np.array(fin.last[0]) + np.array(fin.last[1])) / 2 if getattr(fin, "last", None) is not None else fin.meet[2]   # колечко летит за парой (и падает с ней)
    kf = smooth((h - 0.8) / 0.7); tgt = np.array([M[0], M[1] - 34.0]); src = np.array([gx, gy])
    p = src + (tgt - src) * kf; p[1] -= 120 * math.sin(math.pi * kf); x, y = p
    sc = 1.0 + 0.4 * (1 - kf)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((x - 22, y - 22, x + 22, y + 22), fill=(255, 220, 140, 150))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((x - 9 * sc, y - 6 * sc, x + 9 * sc, y + 8 * sc), outline=(255, 214, 120, 255), width=max(2, int(3 * sc)))
    d.arc((x - 9 * sc, y - 6 * sc, x + 9 * sc, y + 8 * sc), 200, 320, fill=(255, 248, 220, 255), width=1)
    draw_gem(d, x, y - 9 * sc, 5 * sc)
    if h > 1.5:
        for j in range(3): a = h * 4 + j * 2.1; sparkle(d, x + math.cos(a) * 20, y - 4 + math.sin(a) * 14, 5, 230)


CAM_BOX = (CX - 300, CY + 40, CX + 300, CY + R0)                     # камера: низ венца, где катится шестерёнка
HOOK_EVENTS = [(0.05, "fall", -0.1, 0.4, 1.0), (0.3, "fall", 0.1, 0.4, 0.8), (0.62, "thump", -0.1, 0.2, 0.5), (0.62, "pop", -0.1, 0.1, 0.8),
               (0.84, "thump", 0.1, 0.2, 0.5), (0.84, "bubble", 0.1, 0.1, 0.8), (1.02, "tynk", -0.2, 0.15, 1), (1.1, "tynk", 0.2, 0.15, 2),
               (1.12, "bubble", 0, 0.3, 0.5), (1.3, "thump", 0, 0.1, 1.0), (1.33, "hit", 0, 0.1, 1.0), (1.4, "hit", 0, 0.1, 0.7),
               (1.62, "whoosh", -0.3, 0.2, 0.7), (2.2, "chime", 0, 0.3, 0.6)]


def story_events(th0):
    return [(B.hv2vt(1.3), "whirr", 0, 0.4, round(th0 + 0.4 - B.hv2vt(1.3), 1)), (th0 + 0.05, "chime", 0, 0.2, 1.0), (th0 + 0.1, "tynk", 0, 0.1, 3),
            (th0 + 0.9, "whoosh", 0, 0.2, 0.6), (th0 + 1.5, "chime", 0, 0.2, 0.8), (th0 + 1.55, "tynk", 0.2, 0.1, 4)]


def sound(kind, t, x, z, p):
    if kind == "split": return [(t, "thump", x, z, 0.35 + 0.4 * p), (t + 0.02, "pop", x, z, p)]
    if kind == "grow": return [(t, "hit", x, z, 0.35), (t + 0.03, "tynk", x, z, 1)]
    if kind == "click": return [(t, "hit", 0, 0.1, 1.0), (t + 0.04, "thump", 0, 0.1, 1.0), (t + 0.1, "chime", 0, 0.2, 1.0)]
    return [(t, kind, x, z, p)]


if __name__ == "__main__":
    import sys; B.main(sys.modules[__name__], "out/s2d02/m04_gear.mp4")
