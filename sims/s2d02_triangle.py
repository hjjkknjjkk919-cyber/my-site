"""s2d02 №7 — Треугольник с дырой (лето, мальчик с воздушным змеем). Сюжет: МАЛЫШ УЧИТСЯ ХОДИТЬ.
Стеклянный неоновый треугольник, в стенке дыра — она бежит по периметру. Шары падают под гравитацией. Кто вылетел в дыру —
улетает, а внутри вместо него рождаются 3 новых. Цвет треугольника переливается. Пока треугольник не ПЕРЕПОЛНИТСЯ (2,500).
Хук: пара с малышом падает на дно → в стенке открывается дыра (оживает) → игра. Финал: малыш, который «сбежал» в дыру,
топает обратно к родителям своими первыми шагами — сердечки. Затем люк.
Запуск: python3 s2d02_triangle.py render [out.mp4] [fps] [t_from]  |  python3 s2d02_triangle.py probe"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import s2d02_base as B
from s2d02_base import BaseSim, sparkle, HS
from mochi_style import W, H, CX, CY, C, smooth, draw_heart, jelly_mochi

TOP, BASE_Y, HALF = 150.0, 895.0, 430.0                  # вершина, основание, полуширина основания
VERT = np.array([[CX, TOP], [CX + HALF, BASE_Y], [CX - HALF, BASE_Y]])   # по часовой (экран y вниз)
SIDES = [(VERT[i], VERT[(i + 1) % 3]) for i in range(3)]
SLEN = float(np.linalg.norm(VERT[1] - VERT[0]))
CENT = VERT.mean(axis=0)
INN = []
for a_, b_ in SIDES:                                       # внутренние нормали сторон
    t_ = (b_ - a_) / np.linalg.norm(b_ - a_); n_ = np.array([-t_[1], t_[0]])
    INN.append(n_ if (CENT - a_) @ n_ > 0 else -n_)
AREA = 0.5 * 2 * HALF * (BASE_Y - TOP)
GAP = 0.27                                                 # длина дыры, доля стороны
G, EB, EW = 1000.0, 0.6, 0.98
AIM = 0.9
NEON = [(90, 230, 220), (255, 140, 120), (255, 226, 110), (140, 240, 170), (120, 200, 255), (255, 180, 140)]
SPEC = dict(tag="#07", q=[["Will the TRIANGLE"], ["hold ", ("2,500?", True)]],
            rule=[["Each ", ("ESCAPED", True), " ball"], ["spawns 3 more inside"]],
            k=7, pal="summer", next_words=["POLYGON", "TO CIRCLE"], next_pal="summer", kiss=False, wseed=12)
NO_GLASS = True
LAND = (float(CX), BASE_Y - 9.0)
HOOK_C = (960.0, 770.0)


def gap_pos(t):
    """Центр дыры по периметру: 0..3 (номер стороны + доля). Старт — на правой стороне, бежит по часовой."""
    return (0.55 + t * 0.6) % 3.0


class Sim(BaseSim):
    R = 6.0; TARGET = 2500; SCREEN = False; T_FULL_C = 18.0; PULL = 0.0
    PAL = [(120, 226, 214), (255, 160, 140), (255, 228, 130), (160, 236, 180), (150, 206, 255), (255, 196, 160)]   # бирюза, коралл, лимон, мята, небо, персик
    def __init__(self):
        self.esc = np.zeros(2, bool); super().__init__(seed=13); w = self.w
        w.container = "screen"; w.R = 1e7; w.normalize = False; w.e_ball = EB; w.gravity = lambda t: (0.0, G)
        w.p[:2] = [[CX - 22, BASE_Y - 9 - self.R], [CX + 22, BASE_Y - 9 - self.R]]; w.v[:2] = [[-260, -700], [260, -760]]
        self.t_esc = []; self.gk = 0.0; self.n_done = None
    @property
    def n(self): return self.n_done if self.n_done is not None else int(len(self.w.p) - self.esc.sum())
    def fill(self): return self.n * math.pi * self.R ** 2 / AREA
    def _add(self, p, v, col):
        super()._add(p, v, col); k = len(np.atleast_2d(p))
        if len(self.esc) < len(self.w.p): self.esc = np.r_[self.esc, np.zeros(len(self.w.p) - len(self.esc), bool)]
    def walls(self, w):
        P, V, r = w.p, w.v, w.r; ins = ~self.esc; gp = gap_pos(self.vt); new_esc = []
        for i, (a, b) in enumerate(SIDES):
            tv = (b - a) / SLEN; n_in = INN[i]
            d = (P - a) @ n_in; t = (P - a) @ tv / SLEN
            m = ins & (d < r + 8) & (t > -0.02) & (t < 1.02)
            if not m.any(): continue
            c = i + np.clip(t, 0, 1); dg = np.abs((c - gp + 1.5) % 3.0 - 1.5)
            in_gap = dg < GAP / 2
            esc = m & in_gap & (d < 0)
            if esc.any(): new_esc += list(np.where(esc)[0])
            hitw = m & ~(in_gap & (d < r + 8) & (dg < GAP / 2 - r / SLEN))
            hitw &= ~esc
            if hitw.any():
                j = np.where(hitw)[0]; P[j] += ((r[j] + 8 - d[j]))[:, None] * n_in
                vn = V[j] @ n_in; g = vn < 0; V[j[g]] -= ((1 + EW) * vn[g])[:, None] * n_in
                ak = AIM * max(0.0, 1 - self.n / 700)                     # пока шаров мало — отскок чуть к дыре (как AIM в круге)
                if ak > 0 and g.any():
                    jj = j[g]; tg = perim_point(gp) - P[jj]; tg /= np.maximum(np.linalg.norm(tg, axis=1), 1e-6)[:, None]
                    sp = np.linalg.norm(V[jj], axis=1)[:, None]; nv = V[jj] / np.maximum(sp, 1e-6) + tg * ak
                    V[jj] = nv / np.maximum(np.linalg.norm(nv, axis=1), 1e-6)[:, None] * np.maximum(sp, 520)
        if new_esc and self.t_done is None:
            new_esc = np.array(sorted(set(new_esc))); k = len(new_esc); pe = new_esc[new_esc < 2]; oth = new_esc[new_esc >= 2]
            self.esc[oth] = True; ex = P[new_esc[0]].copy()
            for j in pe:                                                   # пара не теряется: из дыры — сразу обратно сверху
                P[j] = [CX + self.rng.uniform(-40, 40), TOP + 230]; V[j] = [self.rng.uniform(-200, 200), -300]
            extra = int(min(2 * k, max(0, self.left), max(0, self.TARGET - self.n - len(oth))))
            self.left -= extra; tot = len(oth) + extra
            sp = np.c_[CX + self.rng.uniform(-90, 90, tot), TOP + 230 + self.rng.uniform(-40, 40, tot)]
            an = self.rng.uniform(-math.pi * 0.85, -math.pi * 0.15, tot); vv = np.c_[np.cos(an), np.sin(an)] * self.rng.uniform(450, 800, tot)[:, None]
            k0 = len(self.w.p); self._add(sp, vv, self.rng.integers(0, len(self.PAL), tot)); self.cut_t[k0:] = self.vt - 0.22   # короткий «поп», без длинных хвостов
            for q in sp[:6]: self.flash.append((float(q[0]), float(q[1]), self.vt))
            self.flash = self.flash[-60:]
            self.t_esc.append((self.vt, float(ex[0]), float(ex[1]))); self.t_esc = self.t_esc[-40:]
            self.ev9.append((self.vt, "escape", float(np.clip((ex[0] - CX) / (W / 2), -1, 1)), 0.1, min(1.0, tot / 12)))
        elif new_esc:
            ne = np.array(sorted(set(new_esc))); ne = ne[ne >= 2]; self.esc[ne] = True
    def update(self, vt, fps=30):
        super().update(vt, fps)
        if self.t_done is not None and self.n_done is None: self.n_done = self.TARGET
        P = self.w.p; gone = self.esc & ((P[:, 1] > H + 40) | (P[:, 0] < -40) | (P[:, 0] > W + 40))
        if gone.any():
            keep = ~gone; keep[:2] = True; self.w.keep(keep); self.cd = self.cd[keep]; self.cut_t = self.cut_t[keep]; self.esc = self.esc[keep]


# ---------------- графика ----------------
def neon_col(t):
    k = (t / 2.2) % len(NEON); i = int(k); f = smooth(k - i); a, b = np.array(NEON[i]), np.array(NEON[(i + 1) % len(NEON)])
    return tuple(int(v) for v in a + (b - a) * f)


def perim_point(c):
    i = int(c) % 3; f = c - int(c); a, b = SIDES[i]; return a + (b - a) * f


def outline_pts(gp, steps=90):
    """Контур треугольника без дыры: от конца дыры по часовой до её начала (с вершинами)."""
    c0 = gp + GAP / 2; c1 = gp + 3 - GAP / 2; pts = [perim_point(c0)]
    k = math.floor(c0) + 1
    while k < c1: pts.append(perim_point(k)); k += 1
    pts.append(perim_point(c1)); return pts


def draw_tool(im, sim, alpha, hook_hv):
    """Неоновый стеклянный треугольник: мягкое свечение, яркая линия, белый блик; дыра бежит по периметру."""
    if alpha <= 0: return
    if hook_hv is not None: t = 0.0; ok = smooth((hook_hv - 1.3) / 0.25); vt = hook_hv * HS
    else: t = sim.vt; ok = 1.0; vt = t + B.T0
    col = neon_col(vt); gp = gap_pos(t); A = alpha
    pts = outline_pts(gp) if ok > 0 else [tuple(VERT[0]), tuple(VERT[1]), tuple(VERT[2]), tuple(VERT[0])]
    if 0 < ok < 1:                                                        # хук: дыра «прорезается» в стенке
        g2 = GAP * ok; pts = [perim_point(gp + g2 / 2)] + [perim_point(k) for k in range(math.floor(gp + g2 / 2) + 1, math.floor(gp + 3 - g2 / 2) + 1)] + [perim_point(gp + 3 - g2 / 2)]
    pts = [tuple(map(float, p)) for p in pts]
    fill = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(fill).polygon([tuple(v) for v in VERT], fill=col + (int(20 * A),))
    im.alpha_composite(fill)
    sm = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0)); ImageDraw.Draw(sm).line([(x / 2, y / 2) for x, y in pts], fill=col + (int(210 * A),), width=18, joint="curve")
    im.alpha_composite(sm.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR))
    d = ImageDraw.Draw(im, "RGBA"); d.line(pts, fill=col + (int(255 * A),), width=12, joint="curve")
    d.line(pts, fill=(255, 255, 255, int(200 * A)), width=3, joint="curve")
    for p in (pts[0], pts[-1]): d.ellipse((p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6), fill=(255, 255, 255, int(230 * A)))
    if hook_hv is None:                                                   # искры у дыры при побеге
        for te, x, y in sim.t_esc:
            q = (sim.vt - te) / 0.35
            if 0 <= q < 1: sparkle(d, x, y, 6 + 10 * q, 230 * (1 - q) * A, (255, 255, 240))


BABY_R = 10


def _baby(im, x, y, face="happy", s=0.0, r=BABY_R):
    sp, ax, ay = jelly_mochi(r, s, face, 0, "", rnd=True); im.alpha_composite(sp, (int(x - ax), int(y + r - ay)))


def hook_prop(im, hv, poses):
    """Чеховское ружьё: между родителями сидит малыш; с 1.3 (дыра открылась) смотрит на неё и пританцовывает."""
    a = 1 - smooth((hv - 1.9) / 0.2)
    if a <= 0 or len(poses) < 2: return
    x = (poses[0][0] + poses[1][0]) / 2; y = max(poses[0][1], poses[1][1]); r = poses[0][2] * 0.55
    face = "look_r" if hv > 1.3 else "happy"; s = 0.25 * math.sin(hv * 14) if hv > 1.3 else 0.0
    sp, ax, ay = jelly_mochi(max(7, int(r)), s, face, 0, "", rnd=True)
    if a < 1: sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(sp, (int(x - ax), int(y - ay + r * 0.2)))


def story(im, sim, fin, h):
    """Первые шаги: малыш выходит из дыры и топает к родителям вперевалку — шажки, пыль, сердечки."""
    if getattr(fin, "last", None) is None or fin.meet is None or h < 0.5: return
    mid = (np.array(fin.last[0]) + np.array(fin.last[1])) / 2; gp = gap_pos(sim.t_done if sim.t_done else sim.vt)
    src = perim_point(gp); kb = smooth((h - 0.5) / 1.3); p = src + (mid + [0, 4] - src) * kb
    steps = (h - 0.5) * 6; hop = abs(math.sin(steps * math.pi)) * 10 * (1 - kb ** 4); p = p - [0, hop]
    tilt = 0.18 * math.sin(steps * math.pi) * (1 - kb)
    if h > B.HOLD: p = p + [0, 0.5 * 2100 * max(0.0, h - B.HOLD - 0.1) ** 2]
    face = "happy" if kb < 1 else ("love_r" if (h * 2) % 2 < 1 else "love_l")
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((p[0] - 20, p[1] - 20, p[0] + 20, p[1] + 20), fill=(255, 240, 200, 140))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(8))); _baby(im, p[0], p[1], face, tilt)
    d = ImageDraw.Draw(im, "RGBA")
    for j in range(4):                                                    # пыль от шажков
        q = (steps - j - math.floor(steps - j)); ph = math.floor(steps - j)
        if kb < 1 and ph >= 0 and q < 0.6:
            sx = src[0] + (mid[0] - src[0]) * smooth((ph / 6 + 0.5 - 0.5) / 1.3); d.ellipse((p[0] - 10 - 8 * q, p[1] + 8, p[0] - 4, p[1] + 12), fill=(255, 255, 255, int(120 * (1 - q / 0.6))))
    if 1.9 < h < B.HOLD:
        for j in range(3):
            q = (h - 1.95 - 0.15 * j) / 0.7
            if 0 < q < 1: draw_heart(d, p[0] + 10 * math.sin(q * 6 + j), p[1] - 20 - 46 * q, 4 + 1.5 * j, 255 * (1 - q))


HOOK_EVENTS = [(0.05, "fall", -0.1, 0.4, 1.0), (0.3, "fall", 0.1, 0.4, 0.8), (0.62, "thump", -0.1, 0.2, 0.5), (0.62, "pop", -0.1, 0.1, 0.8),
               (0.84, "thump", 0.1, 0.2, 0.5), (0.84, "bubble", 0.1, 0.1, 0.8), (1.02, "tynk", -0.2, 0.15, 1), (1.1, "tynk", 0.2, 0.15, 2),
               (1.12, "bubble", 0, 0.3, 0.5), (1.3, "hiss", 0.4, 0.1, 0.6), (1.32, "chime", 0.4, 0.2, 0.6), (1.62, "whoosh", -0.3, 0.2, 0.7), (2.2, "chime", 0, 0.3, 0.6)]


def story_events(th0):
    return [(th0 + 0.5 + 0.17 * j, "tynk", 0.2 - 0.05 * j, 0.1, 1 + (j % 3)) for j in range(8)] + [(th0 + 1.9, "chime", 0, 0.2, 1.0), (th0 + 2.0, "bubble", 0, 0.2, 0.7)]


def sound(kind, t, x, z, p):
    if kind == "escape": return [(t, "pop", x, z, 0.35 + 0.5 * p), (t + 0.04, "bubble", 0, z, 0.3 + 0.5 * p)]
    return [(t, kind, x, z, p)]


if __name__ == "__main__":
    import sys; B.main(sys.modules[__name__], "out/s2d02/m07_triangle.mp4")
