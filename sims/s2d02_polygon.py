"""s2d02 №8 — Многоугольник → круг (лето, мальчик со змеем). Сюжет: МАЛЫШ РАСТЁТ.
Неоновый многоугольник, внутри прыгает их малыш-моти. Каждый отскок: +1 сторона, малыш подрастает и меняет цвет.
Треугольник → квадрат → … → 48 сторон = КРУГ (наше стеклянное кольцо проявляется). Родители сидят на крыше фигуры и смотрят.
Финал: малыш вырос и заполнил круг, на нём появляется школьная шапочка (задел на №9 «Школа»), родители встречаются — сердечки.
Запуск: python3 s2d02_polygon.py render [out.mp4] [fps] [t_from]  |  python3 s2d02_polygon.py probe"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import s2d02_base as B
from s2d02_base import BaseSim, sparkle, HS
from mochi_style import W, H, CX, CY, C, R0, smooth, draw_heart, jelly_mochi, ring_layer
import tool_styles as TS
KID_COL = (255, 201, 214)

RP = R0 - 14.0                                           # радиус описанной окружности фигуры
N0, NMAX = 3, 48
KR0, KR1 = 30.0, 300.0                                   # радиус малыша: старт → финал
V = 650.0
HUES = [(255, 150, 70), (255, 214, 70), (110, 226, 120), (70, 220, 200), (90, 160, 255), (140, 120, 255), (196, 110, 255), (255, 110, 200), (255, 96, 110)]
SPEC = dict(tag="#08", q=[["Will it become"], ["a ", ("CIRCLE?", True)]],
            rule=[["Every ", ("BOUNCE", True), " adds a side"], ["and the kid grows"]],
            k=8, pal="summer", next_words=["CIRCLE", "ESCAPE"], next_pal="summer", kiss=False, wseed=15, unit="SIDES", meet=[float(CX), CY - RP - 17.0], snd="harp", hook="apex")
NO_GLASS = True


def verts(N, R=RP):
    """Правильный N-угольник с ровным дном (нижняя сторона горизонтальна)."""
    return np.array([[CX + R * math.cos(math.pi / 2 + math.pi / N + 2 * math.pi * k / N), CY + R * math.sin(math.pi / 2 + math.pi / N + 2 * math.pi * k / N)] for k in range(N)])


def top_y(N): return CY - RP * (1.0 if N % 2 == 0 else math.cos(math.pi / N))
def kid_r(N): return KR0 + (KR1 - KR0) * ((N - N0) / (NMAX - N0)) ** 0.95


LAND = (float(CX), float(top_y(3)))
HOOK_C = (960.0, 400.0)
HOOK_Z = 1.35; CAM_NEAR = 48.0                    # видно и пару на вершине, и малыша внизу
FIG = (CX - RP - 22.0, CY - RP - 22.0, CX + RP + 22.0, CY + RP + 22.0)     # рамка фигуры для проверки камеры


class Sim(BaseSim):
    R = 13; TARGET = NMAX; SCREEN = False; T_FULL_C = 20.0; PULL = 0.0
    def __init__(self):
        super().__init__(seed=21); self.N = N0; self.kr = kid_r(N0); self.krv = self.kr
        self.kp = np.array([CX, CY + RP * math.cos(math.pi / 3) - KR0 - 2]); a = -math.pi / 2 + 0.55; self.kv = np.array([math.cos(a), math.sin(a)]) * V
        self.bounces = [(self.kp.copy(), 0.0)]; self.t_b = -9.0; self.hue = 0; self.tk = 0.0; self._pair()
    @property
    def n(self): return self.N
    def fill(self): return 0.0
    def _pair(self):
        y = top_y(self.N) - self.R
        self.w.p[:2] = [[CX - 20, y], [CX + 20, y]]; self.w.v[:2] = 0
    def step(self, dt):
        self.tk += dt; self.krv += (self.kr - self.krv) * min(1.0, dt * 14)
        if self.t_done is not None:                                        # вырос: мягко встаёт в центр
            self.kp += (C - self.kp) * min(1.0, dt * 2.5); self.kr += (RP * math.cos(math.pi / NMAX) - 22 - self.kr) * min(1.0, dt * 2); self._pair(); return
        self.kp += self.kv * dt; Vt = verts(self.N); hit = False
        for _ in range(3):
            for i in range(self.N):
                a, b = Vt[i], Vt[(i + 1) % self.N]; t_ = (b - a) / np.linalg.norm(b - a); n_ = np.array([-t_[1], t_[0]])
                if (C - a) @ n_ < 0: n_ = -n_
                d = (self.kp - a) @ n_
                if d < self.krv:
                    self.kp += (self.krv - d) * n_
                    if self.kv @ n_ < 0:
                        self.kv -= 2 * (self.kv @ n_) * n_; an = self.rng.normal(0, 0.09); c_, s_ = math.cos(an), math.sin(an)
                        self.kv = np.array([self.kv[0] * c_ - self.kv[1] * s_, self.kv[0] * s_ + self.kv[1] * c_]); hit = True
        if hit:
            self.bounces.append((self.kp.copy(), self.vt)); self.bounces = self.bounces[-14:]; self.t_b = self.vt; self.hue += 1
            if self.N < NMAX: self.N += 1; self.kr = kid_r(self.N)
            self.ev9.append((self.vt, "bounce", float((self.kp[0] - CX) / (W / 2)), 0.1, self.N / NMAX))
        self._pair()


# ---------------- графика ----------------
def hue(i): return HUES[i % len(HUES)]


@lru_cache(maxsize=1024)
def kid_spr(r, hi, face):
    """Малыш: наш желе-моти с лицом, перекрашенный в цвет отскока (умножение) + лёгкий блик сверху."""
    sp, ax, ay = jelly_mochi(max(6, r), 0.0, face, 0, "", rnd=True)
    col = Image.new("RGBA", sp.size, KID_COL + (255,)); body = ImageChops.multiply(sp, col)   # цвет малыша постоянный — герой не теряется
    body = Image.blend(body, sp, 0.25); body.putalpha(sp.getchannel("A")); return body, ax, ay


def neon_poly(im, pts, col, A):
    """Теперь — детский рисунок восковыми мелками (каждая сторона своим цветом), а не неон."""
    im.alpha_composite(TS.crayon_poly(pts, A)); return
    pts = [tuple(map(float, p)) for p in pts] + [tuple(map(float, pts[0]))]
    sm = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0)); ImageDraw.Draw(sm).line([(x / 2, y / 2) for x, y in pts], fill=col + (int(210 * A),), width=18, joint="curve")
    im.alpha_composite(sm.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR))
    d = ImageDraw.Draw(im, "RGBA"); d.line(pts, fill=col + (int(255 * A),), width=12, joint="curve"); d.line(pts, fill=(255, 255, 255, int(190 * A)), width=3, joint="curve")


_RING = {}


def draw_tool(im, sim, alpha, hook_hv):
    if alpha <= 0: return
    if hook_hv is not None:                                               # хук: треугольник, малыш сидит на дне; с 1.3 подпрыгивает
        N = N0; col = hue(0); kp = np.array([CX, CY + RP * math.cos(math.pi / 3) - KR0 - 2]); k = max(0.0, hook_hv - 1.3)
        kp[1] -= 60 * abs(math.sin(k * 5)) * math.exp(-k * 1.5) if k > 0 else 0; neon_poly(im, verts(N), col, alpha)
        face = "shock" if 1.3 <= hook_hv < 1.62 else "happy"; sp, ax, ay = kid_spr(int(KR0), 0, face)
        im.alpha_composite(sp, (int(kp[0] - sp.width / 2), int(kp[1] - sp.height / 2))); return
    col = hue(sim.hue); A = alpha; fk = 0.0 if sim.t_done is None else smooth((sim.vt - sim.t_done) / 0.8)
    d = ImageDraw.Draw(im, "RGBA")
    for j in range(max(1, len(sim.bounces) - 3), len(sim.bounces)):       # след трёх последних отскоков цветом мелка
        (p0, t0), (p1, t1) = sim.bounces[j - 1], sim.bounces[j]; a = max(0.0, 1 - (sim.vt - t1) / 1.2) * (1 - fk)
        if a > 0: d.line([tuple(p0), tuple(p1)], fill=TS.CRAYON[j % len(TS.CRAYON)] + (int(150 * a * A),), width=3)
    if sim.t_done is None or fk < 1: neon_poly(im, verts(sim.N), col, A * (1 - fk))
    if fk > 0:                                                            # 48 сторон → наше стеклянное кольцо
        if "L" not in _RING: _RING["L"] = ring_layer("daisy")               # рисунок «ожил»: мелки → живой венок из ромашек
        L = _RING["L"] if fk * A >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), _RING["L"], fk * A); im.alpha_composite(L)
    kb = max(0.0, 1 - (sim.vt - sim.t_b) / 0.25); r = int(round(sim.krv * (1 + 0.08 * kb)))
    face = "love_r" if sim.t_done is not None and (sim.vt * 2) % 2 < 1 else ("love_l" if sim.t_done is not None else ("shock" if kb > 0.5 else "happy"))
    sp, ax, ay = kid_spr(r, sim.hue, face); kp = sim.kp.copy()
    if sim.t_done is not None:
        u = sim.vt - sim.t_done - B.HOLD
        if u > 0: kp[1] += 0.5 * 2100 * max(0.0, u - 0.05) ** 2
    im.alpha_composite(sp, (int(kp[0] - sp.width / 2), int(kp[1] - sp.height / 2)))
    if kb > 0:
        p0 = sim.bounces[-1][0]; sparkle(d, p0[0], p0[1], 8 + 14 * (1 - kb), 230 * kb * A, (255, 255, 240))


def hook_prop(im, hv, poses):
    pass


def story(im, sim, fin, h):
    """Вырос: на малыше появляется школьная шапочка с кисточкой (задел на «Школу»), над ним сердечки."""
    if sim.t_done is None: return
    kp = sim.kp.copy(); r = sim.krv; u = h - B.HOLD
    if u > 0: kp[1] += 0.5 * 2100 * max(0.0, u - 0.05) ** 2
    k = smooth((h - 0.6) / 0.4); d = ImageDraw.Draw(im, "RGBA")
    if k > 0:
        y0 = kp[1] - r * 0.98 - 40 * (1 - k); s = r * 0.55; a = int(255 * k)
        d.polygon([(kp[0] - s, y0), (kp[0], y0 - s * 0.35), (kp[0] + s, y0), (kp[0], y0 + s * 0.35)], fill=(40, 40, 60, a))
        d.rectangle((kp[0] - s * 0.45, y0, kp[0] + s * 0.45, y0 + s * 0.35), fill=(40, 40, 60, a))
        d.line([(kp[0], y0), (kp[0] + s * 0.8, y0 + s * 0.2), (kp[0] + s * 0.8, y0 + s * 0.6)], fill=(255, 214, 120, a), width=max(2, int(s * 0.06)))
        d.ellipse((kp[0] + s * 0.8 - s * 0.08, y0 + s * 0.6 - s * 0.05, kp[0] + s * 0.8 + s * 0.08, y0 + s * 0.6 + s * 0.11), fill=(255, 214, 120, a))
    if 1.4 < h < B.HOLD:
        for j in range(4):
            q = (h - 1.45 - 0.15 * j) / 0.8
            if 0 < q < 1: draw_heart(d, kp[0] + (j - 1.5) * 50 + 10 * math.sin(q * 6), kp[1] - r * 0.6 - 60 * q, 8 + 3 * j, 255 * (1 - q))


HOOK_EVENTS = [(0.05, "fall", -0.1, 0.4, 1.0), (0.3, "fall", 0.1, 0.4, 0.8), (0.62, "thump", -0.1, 0.2, 0.5), (0.62, "pop", -0.1, 0.1, 0.8),
               (0.84, "thump", 0.1, 0.2, 0.5), (0.84, "bubble", 0.1, 0.1, 0.8), (1.02, "tynk", -0.2, 0.15, 1), (1.1, "tynk", 0.2, 0.15, 2),
               (1.12, "bubble", 0, 0.3, 0.5), (1.3, "pop", 0, 0.1, 1.0), (1.35, "tynk", 0, 0.1, 2), (1.62, "whoosh", -0.3, 0.2, 0.7), (2.2, "chime", 0, 0.3, 0.6)]


def story_events(th0):
    return [(th0 + 0.6, "chime", 0, 0.2, 1.0), (th0 + 0.7, "tynk", 0, 0.1, 3), (th0 + 1.5, "bubble", 0, 0.2, 0.8), (th0 + 1.7, "tynk", 0.2, 0.1, 2)]


def sound(kind, t, x, z, p):
    if kind == "bounce": return [(t, "hit", x, z, p), (t + 0.02, "bubble", x, z, p)]          # каждая сторона — нота арфы выше
    return [(t, kind, x, z, p)]


if __name__ == "__main__":
    import sys; B.main(sys.modules[__name__], "out/s2d02/m08_polygon.mp4")
