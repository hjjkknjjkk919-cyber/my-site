"""s2d02 №9 — Круг с дырой (лето, мальчик с воздушным змеем). Сюжет: ПЕРВЫЙ ДЕНЬ В ШКОЛЕ.
Неоновый круг, в стенке та же бегущая дыра, что и в треугольнике №7: она едет по кругу. Шары падают под гравитацией.
Кто вылетел в дыру — улетает, а внутри вместо него рождаются 3 новых. Пока круг не ПЕРЕПОЛНИТСЯ (3,000).
Хук: пара и малыш с рюкзачком падают на дно → в стенке прорезается дыра → игра. Финал: звенит школьный звонок,
малыш с рюкзаком машет родителям и вприпрыжку уходит в дыру — в школу. Родители — сердечки. Затем люк.
Запуск: python3 s2d02_circle_hole.py render [out.mp4] [fps] [t_from]  |  python3 s2d02_circle_hole.py probe"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import s2d02_base as B
from s2d02_base import sparkle, HS
from s2d02_escape import EscapeSim
from mochi_style import W, H, CX, CY, R0, smooth, draw_heart, jelly_mochi
from s2d02_triangle import neon_col

RC = float(R0 - 8)                                          # радиус круга (= FLOOR базы)
GAPA = 0.66                                                 # ширина дыры, рад (~ как в треугольнике по длине)
OMG = 1.05                                                  # скорость дыры, рад/с (по часовой на экране)
G = 1000.0
AIM = 2.4
SPEC = dict(tag="#09", q=[["Will the CIRCLE"], [("OVERFLOW?", True)]],
            rule=[["Each ", ("ESCAPED", True), " ball"], ["spawns 3 more inside"]],
            k=9, pal="summer", next_words=["CLIMB", "THE FALLEN"], next_pal="sunset", kiss=False, wseed=19, snd="handpan", hook="piggy")
NO_GLASS = True
LAND = (float(CX), CY + RC - 9.0)
HOOK_C = (960.0, 800.0)


def gap_ang(t):
    """Угол центра дыры (экранный: 0 — вправо, π/2 — вниз). Старт — справа внизу, бежит по часовой."""
    return 0.35 + t * OMG


def ang_diff(a, b):
    return np.abs((a - b + math.pi) % (2 * math.pi) - math.pi)


def circ_pt(a, r=RC):
    return np.array([CX + r * math.cos(a), CY + r * math.sin(a)])


class Sim(EscapeSim):
    R = 6.0; SCREEN = False; T_FULL_C = 18.0; PULL = 0.0; AREA = math.pi * (RC - 4) ** 2; TARGET_EST = 6600
    PAL = [(150, 206, 255), (255, 228, 130), (255, 160, 140), (160, 236, 180), (200, 170, 255), (255, 196, 160)]   # небо, лимон, коралл, мята, сирень, персик
    def __init__(self):
        super().__init__(seed=int(__import__("os").environ.get("SEED", 19))); w = self.w
        w.container = "screen"; w.R = 1e7; w.normalize = False; w.e_ball = 0.6; w.gravity = lambda t: (0.0, G)
        w.p[:2] = [[CX - 22, LAND[1] - self.R], [CX + 22, LAND[1] - self.R]]; w.v[:2] = [[-260, -700], [260, -760]]
        self.esc_init()
    def sample_inside(self, k):
        rr = (RC - self.R - 3) * np.sqrt(self.rng.random(k)); a = self.rng.uniform(0, 2 * math.pi, k)
        return np.c_[CX + rr * np.cos(a), CY + rr * np.sin(a)]
    def pair_spawn(self): return [CX + self.rng.uniform(-40, 40), CY - RC * 0.45]
    def gap_point(self): return circ_pt(gap_ang(self.vt))
    def walls(self, w):
        P, V, r = w.p, w.v, w.r; ins = ~self.esc; ga = gap_ang(self.t_done if self.t_done is not None else self.vt)
        rel = P - [CX, CY]; dist = np.hypot(rel[:, 0], rel[:, 1]); ang = np.arctan2(rel[:, 1], rel[:, 0])
        dg = ang_diff(ang, ga); in_gap = dg < GAPA / 2
        new_esc = list(np.where(ins & in_gap & (dist > RC + r))[0])
        hitw = ins & (dist > RC - r) & ~(in_gap & (dg < GAPA / 2 - r / RC)) & ~(dist > RC + r)
        if hitw.any():
            j = np.where(hitw)[0]; nrm = rel[j] / np.maximum(dist[j], 1e-6)[:, None]        # наружная нормаль
            P[j] = [CX, CY] + nrm * (RC - r[j])[:, None]
            vn = (V[j] * nrm).sum(1); g = vn > 0; V[j[g]] -= ((1 + self.ew) * vn[g])[:, None] * nrm[g]
            ak = AIM * max(0.0, 1 - self.n_in() / 1400)                                    # пока шаров мало — отскок чуть к дыре
            if ak > 0 and g.any():
                jj = j[g]; tg = circ_pt(ga) - P[jj]; tg /= np.maximum(np.linalg.norm(tg, axis=1), 1e-6)[:, None]
                sp = np.linalg.norm(V[jj], axis=1)[:, None]; nv = V[jj] / np.maximum(sp, 1e-6) + tg * ak
                V[jj] = nv / np.maximum(np.linalg.norm(nv, axis=1), 1e-6)[:, None] * np.maximum(sp, 520)
        self.on_escape(new_esc)


# ---------------- графика ----------------
def arc_pts(ga, gap, steps=160):
    a0 = ga + gap / 2; a1 = ga + 2 * math.pi - gap / 2
    return [tuple(map(float, circ_pt(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)]


def draw_tool(im, sim, alpha, hook_hv):
    """Неоновый круг: мягкое свечение, яркая линия, белый блик; дыра бежит по кругу."""
    if alpha <= 0: return
    if hook_hv is not None: t = 0.0; ok = smooth((hook_hv - 1.3) / 0.25); vt = hook_hv * HS
    else: t = sim.t_done if sim.t_done is not None else sim.vt; ok = 1.0; vt = sim.vt + B.T0
    col = neon_col(vt + 4.0); ga = gap_ang(t); A = alpha
    pts = arc_pts(ga, GAPA * ok) if ok > 0 else arc_pts(ga, 0.0)
    fill = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(fill).ellipse((CX - RC, CY - RC, CX + RC, CY + RC), fill=col + (int(20 * A),))
    im.alpha_composite(fill)
    sm = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0)); ImageDraw.Draw(sm).line([(x / 2, y / 2) for x, y in pts], fill=col + (int(210 * A),), width=18, joint="curve")
    im.alpha_composite(sm.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR))
    d = ImageDraw.Draw(im, "RGBA"); d.line(pts, fill=col + (int(255 * A),), width=12, joint="curve")
    d.line(pts, fill=(255, 255, 255, int(200 * A)), width=3, joint="curve")
    if ok > 0:
        for p in (pts[0], pts[-1]): d.ellipse((p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6), fill=(255, 255, 255, int(230 * A)))
    if hook_hv is None:
        for te, x, y in sim.t_esc:
            q = (sim.vt - te) / 0.35
            if 0 <= q < 1: sparkle(d, x, y, 6 + 10 * q, 230 * (1 - q) * A, (255, 255, 240))


KID_R = 13


def _backpack(im, x, y, r, a=1.0, flip=1):
    """Рюкзачок за спиной: коралловый ранец с клапаном и лямкой."""
    d = ImageDraw.Draw(im, "RGBA"); bx = x - flip * r * 0.95; w_, h_ = r * 0.75, r * 0.95
    d.rounded_rectangle((bx - w_ / 2, y - h_ * 0.55, bx + w_ / 2, y + h_ * 0.5), radius=r * 0.22, fill=(240, 110, 100, int(255 * a)), outline=(170, 60, 60, int(255 * a)), width=2)
    d.rounded_rectangle((bx - w_ / 2, y - h_ * 0.55, bx + w_ / 2, y - h_ * 0.12), radius=r * 0.2, fill=(255, 150, 130, int(255 * a)))
    d.ellipse((bx - 2, y - h_ * 0.2, bx + 2, y - h_ * 0.12), fill=(255, 226, 120, int(255 * a)))


def _kid(im, x, y, face="happy", s=0.0, r=KID_R, a=1.0, flip=1):
    _backpack(im, x, y, r, a, flip)
    sp, ax, ay = jelly_mochi(r, s, face, 0, "", rnd=True)
    if a < 1: sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(sp, (int(x - ax), int(y + r - ay)))


def hook_prop(im, hv, poses):
    """Чеховское ружьё: между родителями сидит малыш с рюкзачком; с 1.3 (дыра открылась) смотрит на неё."""
    import hook_moves as HM
    th = HM.LAST.get("third")
    if th is not None and hv < 1.22:                                      # хореография: малыш падает маме на голову и машет
        r_ = max(8, int(th['r'])); _kid(im, th['x'], th['y'] - r_, th['face'], th['s'], r_, 1.0, 1)
        if th['wave']:
            d = ImageDraw.Draw(im, "RGBA"); wv = math.sin(th['hv'] * 22); hx, hy = th['x'] - (r_ + 7), th['y'] - 2 * r_ - 4 + 5 * wv
            d.ellipse((hx - 6, hy - 6, hx + 6, hy + 6), fill=(255, 246, 240, 255), outline=(200, 160, 170, 220))
        return
    a = 1 - smooth((hv - 1.9) / 0.2)
    if a <= 0 or len(poses) < 2: return
    x = (poses[0][0] + poses[1][0]) / 2; y = max(poses[0][1], poses[1][1]); r = max(8, int(poses[0][2] * 0.62))
    face = "look_r" if hv > 1.3 else "happy"; s = 0.25 * math.sin(hv * 14) if hv > 1.3 else 0.0
    _kid(im, x, y - r * 0.8, face, s, r, a)


def _bell(d, x, y, s, a, sw):
    """Школьный звонок: золотой колокольчик качается."""
    c = (255, 214, 90, int(255 * a)); ang = 0.35 * math.sin(sw)
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py): return (x + px * ca - py * sa, y + px * sa + py * ca)
    body = [R(-s * 0.35, -s * 0.5), R(s * 0.35, -s * 0.5), R(s * 0.55, s * 0.25), R(s * 0.7, s * 0.45), R(-s * 0.7, s * 0.45), R(-s * 0.55, s * 0.25)]
    d.polygon(body, fill=c, outline=(190, 140, 40, int(255 * a)))
    hx, hy = R(0, -s * 0.62); d.ellipse((hx - s * 0.14, hy - s * 0.14, hx + s * 0.14, hy + s * 0.14), fill=c)
    kx, ky = R(s * 0.1 * math.sin(sw * 2), s * 0.62); d.ellipse((kx - s * 0.13, ky - s * 0.13, kx + s * 0.13, ky + s * 0.13), fill=(200, 150, 50, int(255 * a)))


def story(im, sim, fin, h):
    """Первый день в школе: звенит звонок, малыш машет родителям и вприпрыжку уходит в дыру; родителям — сердечки."""
    if getattr(fin, "last", None) is None or fin.meet is None or h < 0.4: return
    mid = (np.array(fin.last[0]) + np.array(fin.last[1])) / 2; ga = gap_ang(sim.t_done if sim.t_done else sim.vt)
    gate = circ_pt(ga, RC + 30); start = mid + [0, -2]
    kin = smooth((h - 0.4) / 0.35)                                                  # появился рядом с родителями
    kw = smooth((h - 1.15) / 1.25)                                                  # пошёл к дыре
    p = start + (gate - start) * kw; steps = (h - 1.15) * 6
    hop = abs(math.sin(steps * math.pi)) * 12 * (1 - kw ** 4) if kw > 0 else 0.0; p = p - [0, hop]
    if h > B.HOLD: p = p + [0, 0.5 * 2100 * max(0.0, h - B.HOLD - 0.1) ** 2]
    fa = kin * (1 - smooth((kw - 0.85) / 0.15))
    flip = 1 if gate[0] >= start[0] else -1
    face = "happy" if kw <= 0 else ("look_r" if flip > 0 else "look_l")
    if fa > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((p[0] - 24, p[1] - 24, p[0] + 24, p[1] + 24), fill=(255, 240, 200, int(140 * fa)))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(8)))
        _kid(im, p[0], p[1] - KID_R, face, 0.2 * math.sin(steps * math.pi) * (1 - kw) if kw > 0 else 0.0, KID_R, fa, flip)
    d = ImageDraw.Draw(im, "RGBA")
    if 0.6 < h < 1.6 and fa > 0:                                                    # машет ручкой-ладошкой
        wv = math.sin((h - 0.6) * 18); hx, hy = p[0] + flip * (KID_R + 6), p[1] - KID_R * 2 - 4 + 4 * wv
        d.ellipse((hx - 5, hy - 5, hx + 5, hy + 5), fill=(255, 246, 240, int(255 * fa)), outline=(200, 160, 170, int(200 * fa)))
    ba = smooth((h - 0.5) / 0.2) * (1 - smooth((h - B.HOLD + 0.2) / 0.3))
    if ba > 0:
        bp = circ_pt(ga, RC + 70); _bell(d, bp[0], bp[1], 26, ba, h * 16 * max(0.2, 1 - (h - 0.5) / 1.6))
        for j in range(3):
            q = ((h - 0.5) * 2.5 + j / 3) % 1
            if h < 1.9: rr = 30 + 40 * q; d.arc((bp[0] - rr, bp[1] - rr, bp[0] + rr, bp[1] + rr), -70, 70, fill=(255, 230, 140, int(200 * (1 - q) * ba)), width=3)
    if 1.6 < h < B.HOLD:
        for j in range(4):
            q = (h - 1.65 - 0.15 * j) / 0.8
            if 0 < q < 1:
                hx = mid[0] + (-18 if j % 2 else 18) + 8 * math.sin(q * 6 + j); draw_heart(d, hx, mid[1] - 34 - 50 * q, 4 + 1.5 * (j % 3), 255 * (1 - q))


HOOK_EVENTS = [(0.05, "fall", -0.1, 0.4, 1.0), (0.3, "fall", 0.1, 0.4, 0.8), (0.62, "thump", -0.1, 0.2, 0.5), (0.62, "pop", -0.1, 0.1, 0.8),
               (0.84, "thump", 0.1, 0.2, 0.5), (0.84, "bubble", 0.1, 0.1, 0.8), (1.02, "tynk", -0.2, 0.15, 1), (1.1, "tynk", 0.2, 0.15, 2),
               (1.12, "bubble", 0, 0.3, 0.5), (1.3, "hiss", 0.4, 0.1, 0.6), (1.32, "chime", 0.4, 0.2, 0.6), (1.62, "whoosh", -0.3, 0.2, 0.7), (2.2, "chime", 0, 0.3, 0.6)]


def story_events(th0):
    return ([(th0 + 0.5 + 0.12 * j, "chime", 0.3, 0.15, 0.8 + 0.1 * (j % 2)) for j in range(6)]
            + [(th0 + 1.15 + 0.17 * j, "tynk", 0.1 + 0.04 * j, 0.1, 1 + (j % 3)) for j in range(7)]
            + [(th0 + 1.7, "bubble", 0, 0.2, 0.7), (th0 + 2.3, "whoosh", 0.4, 0.2, 0.5)])


def sound(kind, t, x, z, p):
    if kind == "escape": return [(t, "pop", x, z, 0.35 + 0.5 * p), (t + 0.04, "bubble", 0, z, 0.3 + 0.5 * p)]
    return [(t, kind, x, z, p)]


if __name__ == "__main__":
    import sys; B.main(sys.modules[__name__], "out/s2d02/m09_circle.mp4")
