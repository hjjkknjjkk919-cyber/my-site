"""s2d02 №4 — Гигантская шестерня (весна, девочка с зонтом, дождь с молниями). Сюжет: ПРЕДЛОЖЕНИЕ.
Хук: пара падает на дно круга, влюблены → в центре со скрежетом оживает маленькая розово-золотая шестерня → игра.
Шестерня крутится и давит шары зубьями: раздавленный делится на 2, а шестерня РАСТЁТ. Кольцо-шестерня теснит шары →
круг переполняется → лопается; на месте круга — золотой «паз» с зубьями. На 10,000 шестерня встаёт в паз идеально
(щелчок), на ней вспыхивает розовый бриллиант — шестерня стала кольцом; маленькое колечко летит к паре.
Запуск: python3 s2d02_gear.py render [out.mp4] [fps] [t_from]  |  python3 s2d02_gear.py probe"""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import s2d02_base as B
from s2d02_base import BaseSim, sparkle, HS
from mochi_style import W, H, CX, CY, R0, C, GOLD, smooth, draw_heart
from refrules2 import gear_poly

TEETH, DEPTH, RG0 = 22, 18, 62
R_FIT = R0 - 8 - DEPTH                               # зубья шестерни упираются в бывший круг
SPEC = dict(tag="#04", q=[["Will the GEAR"], ["fit at ", ("10,000?", True)]],
            rule=[["Each ball the ", ("GEAR", True), " crushes"], ["splits in 2 — and it grows"]],
            k=4, pal="spring", next_words=["WEDDING", "CAKE"], next_pal="spring", kiss=False, wseed=4)


class Sim(BaseSim):
    R = 6.4; TARGET = 10000; SPEEDK = 1.6
    PAL = [(255, 206, 120), (255, 170, 120), (246, 140, 118), (255, 222, 160), (232, 180, 110), (255, 190, 150)]   # латунь, коралл, золото — в тон шестерне
    def __init__(self):
        self.rg = RG0; self.th = 0.0; self.om = 1.5; self.t_click = None; super().__init__(seed=5)
    def rg_goal(self): return RG0 + (R_FIT - RG0) * (max(0, self.n - 2) / (self.TARGET - 2)) ** 0.45
    def tool_area(self): return math.pi * (self.rg + DEPTH * 0.5) ** 2
    def tool_step(self, dt):
        self.rg += (self.rg_goal() - self.rg) * min(1.0, dt * 6)
        om_t = 0.0 if self.t_done is not None else 1.5 + 0.8 * min(1.0, self.vt / 18)
        self.om += (om_t - self.om) * min(1.0, dt * 2); self.th += self.om * dt
    def collide(self, w, dt):
        rel = w.p - C; dist = np.maximum(np.linalg.norm(rel, axis=1), 1e-6); lim = self.rg + DEPTH * 0.6 + w.r
        m = dist < lim; hit = np.zeros(len(w.p), bool)
        if not m.any(): return hit
        idx = np.where(m)[0]; nrm = rel[idx] / dist[idx][:, None]
        w.p[idx] = C + nrm * lim[idx][:, None]
        vb = self.om * np.c_[-rel[idx, 1], rel[idx, 0]]                       # зубья тянут шар по ходу вращения
        vr = np.einsum("ij,ij->i", w.v[idx] - vb, nrm); g = vr < 0
        w.v[idx[g]] -= ((1.9 if self.phase != "screen" else 1.0) * vr[g])[:, None] * nrm[g]; w.v[idx] += vb * 0.25   # на экране шары «едут» по зубьям
        hit[idx] = True; return hit
    def on_done(self): self.t_click = self.vt; self.rg = R_FIT; self.ev9.append((self.vt, "click", 0, 0, 1))


# ---------------- графика ----------------
ROSE, ROSE_HI, ROSE_LO, PLUM = (238, 170, 160), (255, 222, 206), (170, 96, 104), (54, 26, 46)


def gear_layer(rg, th, alpha=1.0, gem=0.0, click=0.0):
    """Розово-золотая шестерня 2× с даунскейлом: тень, металлический градиент с бликом, глубокие зубья, фаска,
    5 изогнутых спиц с окнами-«лепестками», золотая ступица с винтами."""
    K = 2; dep = max(DEPTH, rg * 0.11); S = int((rg + dep + 40) * 2 * K); c = S / 2; L = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    P = gear_poly(c, c, rg * K, TEETH, th, dep * K)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x + 8 * K, y + 12 * K) for x, y in P], fill=(10, 4, 16, 150))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10 * K)))
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).polygon(P, fill=255)
    yy, xx = np.mgrid[0:S, 0:S]; q = np.clip(((xx - c) * 0.6 + (yy - c) * 0.8) / (rg * K * 2) + 0.5, 0, 1)   # металл: светлый верх-лево → тёмный низ-право
    hi, lo = np.array([255, 214, 196]), np.array([196, 112, 118]); body = np.zeros((S, S, 4), np.uint8)
    for ch in range(3): body[..., ch] = (hi[ch] + (lo[ch] - hi[ch]) * q).astype(np.uint8)
    body[..., 3] = np.array(m); L.alpha_composite(Image.fromarray(body)); d = ImageDraw.Draw(L)
    d.polygon(P, outline=(150, 78, 92), width=3 * K)
    for rr_, col, w_ in ((0.86, (176, 96, 106), 4), (0.83, (255, 226, 210), 2)):                   # фаска у корня зубьев
        r_ = rg * rr_ * K; d.ellipse((c - r_, c - r_, c + r_, c + r_), outline=col, width=w_ * K)
    win_o, win_i = rg * 0.74 * K, rg * 0.34 * K
    for j in range(5):                                                    # окна между изогнутыми спицами
        a0 = th + j * 2 * math.pi / 5 + 0.22; a1 = a0 + 2 * math.pi / 5 - 0.44; pts = []
        for s_ in np.linspace(0, 1, 14): a_ = a0 + (a1 - a0) * s_ + 0.12 * math.sin(s_ * math.pi); pts.append((c + win_o * math.cos(a_), c + win_o * math.sin(a_)))
        for s_ in np.linspace(1, 0, 10): a_ = a0 + 0.1 + (a1 - a0 - 0.2) * s_; pts.append((c + win_i * math.cos(a_), c + win_i * math.sin(a_)))
        d.polygon(pts, fill=(92, 42, 64)); d.line(pts[:14], fill=(140, 70, 90), width=3 * K)
    hub = max(16, rg * 0.2) * K
    d.ellipse((c - hub - 5 * K, c - hub - 5 * K, c + hub + 5 * K, c + hub + 5 * K), fill=(150, 90, 60))
    d.ellipse((c - hub, c - hub, c + hub, c + hub), fill=GOLD); d.ellipse((c - hub * 0.5, c - hub * 0.5, c + hub * 0.5, c + hub * 0.5), fill=(255, 236, 180))
    for j in range(4):
        a_ = th + j * math.pi / 2; x, y = c + hub * 0.75 * math.cos(a_), c + hub * 0.75 * math.sin(a_); r_ = hub * 0.12
        d.ellipse((x - r_, y - r_, x + r_, y + r_), fill=(150, 100, 50))
    gl = Image.new("L", (S, S), 0); ImageDraw.Draw(gl).ellipse((c - rg * 0.8 * K, c - rg * 0.95 * K, c + rg * 0.1 * K, c - rg * 0.25 * K), fill=90)
    L.alpha_composite(Image.merge("RGBA", (Image.new("L", (S, S), 255),) * 3 + (ImageChops.multiply(gl.filter(ImageFilter.GaussianBlur(14 * K)), m),)))
    if click > 0:                                                         # щелчок зацепления: зубья вспыхивают золотом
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


def draw_slot(im, th, k):
    """Золотой «паз» — куда шестерня должна встать: виден с первой секунды, пульсирует."""
    if k <= 0: return
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    P = gear_poly(CX, CY, R_FIT, TEETH, th, DEPTH); pul = 0.65 + 0.35 * math.sin(th * 3) ** 2
    seg = [P[i:i + 3] for i in range(0, len(P), 4)]                       # пунктир по зубьям
    for s_ in seg: gd.line(s_, fill=(255, 214, 120, int(220 * k * pul)), width=9)
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(9)))
    g2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd2 = ImageDraw.Draw(g2)
    for s_ in seg: gd2.line(s_, fill=(255, 240, 190, int(240 * k * pul)), width=4)
    im.alpha_composite(g2)


def draw_tool(im, sim, alpha, hook_hv):
    if hook_hv is not None:                                               # хук: стоит → с 1.3 оживает рывком
        k = max(0.0, hook_hv - 1.3); th = 0.2 + (0.0 if k <= 0 else 0.25 * math.sin(k * 30) * math.exp(-k * 6) + 1.5 * HS * k * min(1, k / 0.5))
        draw_slot(im, hook_hv * 2, smooth((hook_hv - 1.3) / 0.4))
        L = gear_layer(RG0, th); im.alpha_composite(L, (int(CX - L.width / 2), int(CY - L.height / 2))); return
    if sim.t_done is None: draw_slot(im, sim.vt * 3 / HS + 2.6 * HS, alpha)
    ck = 0.0 if sim.t_click is None else max(0.0, 1 - (sim.vt - sim.t_click) / 0.6)
    L = gear_layer(sim.rg, sim.th, alpha, click=ck); im.alpha_composite(L, (int(CX - L.width / 2), int(CY - L.height / 2)))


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
    d = ImageDraw.Draw(im, "RGBA"); gx, gy = CX, CY - sim.rg - max(DEPTH, sim.rg * 0.11) - 30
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


HOOK_EVENTS = [(0.05, "fall", -0.1, 0.4, 1.0), (0.3, "fall", 0.1, 0.4, 0.8), (0.62, "thump", -0.1, 0.2, 0.5), (0.62, "pop", -0.1, 0.1, 0.8),
               (0.84, "thump", 0.1, 0.2, 0.5), (0.84, "bubble", 0.1, 0.1, 0.8), (1.02, "tynk", -0.2, 0.15, 1), (1.1, "tynk", 0.2, 0.15, 2),
               (1.12, "bubble", 0, 0.3, 0.5), (1.3, "thump", 0, 0.1, 1.0), (1.33, "hit", 0, 0.1, 1.0), (1.4, "hit", 0, 0.1, 0.7),
               (1.62, "whoosh", -0.3, 0.2, 0.7), (2.2, "chime", 0, 0.3, 0.6)]


def story_events(th0):
    return [(1.3 * HS, "whirr", 0, 0.4, round(th0 + 0.4 - 1.3 * HS, 1)), (th0 + 0.05, "chime", 0, 0.2, 1.0), (th0 + 0.1, "tynk", 0, 0.1, 3),
            (th0 + 0.9, "whoosh", 0, 0.2, 0.6), (th0 + 1.5, "chime", 0, 0.2, 0.8), (th0 + 1.55, "tynk", 0.2, 0.1, 4)]


def sound(kind, t, x, z, p):
    if kind == "split": return [(t, "thump", x, z, 0.35 + 0.4 * p), (t + 0.02, "pop", x, z, p)]
    if kind == "click": return [(t, "hit", 0, 0.1, 1.0), (t + 0.04, "thump", 0, 0.1, 1.0), (t + 0.1, "chime", 0, 0.2, 1.0)]
    return [(t, kind, x, z, p)]


if __name__ == "__main__":
    import sys; B.main(sys.modules[__name__], "out/s2d02/m04_gear.mp4")
