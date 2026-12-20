"""s2d02 №5 — Ромб-торт (весна, девочка с зонтом, дождь). Сюжет: СВАДЬБА.
Хук: пара падает на дно круга, влюблены → в центре свадебный торт-ромб с клубникой на углах начинает вращаться → игра.
Только УГЛЫ считаются: шар, ударивший в угол (клубника), становится 3; удар в бок — просто отскок. Круг переполняется →
лопается → торт вырастает ×1.9, экран забивается до 12,000. Финал: на ней появляется фата, лепестки-конфетти, колокольчики.
Запуск: python3 s2d02_cake.py render [out.mp4] [fps] [t_from]  |  python3 s2d02_cake.py probe"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import s2d02_base as B
from s2d02_base import BaseSim, sparkle, HS
from mochi_style import W, H, CX, CY, R0, C, GOLD, smooth, draw_heart, jelly_mochi

AX, BY = 150.0, 200.0                                 # полудиагонали ромба (в круге); на экране ×1.5
CORNER = 46.0                                         # зона «угла»
SPEC = dict(tag="#05", q=[["Can the CORNERS"], ["make ", ("12,000?", True)]],
            rule=[["Each ball that hits a ", ("CORNER", True)], ["becomes 3"]],
            k=5, pal="spring", next_words=["CRYSTAL", "GEODE"], next_pal="spring", kiss=True, wseed=8)


class Sim(BaseSim):
    R = 6.4; TARGET = 12000; GAIN = 2; SPEEDK = 1.75; CD_CIRCLE = 0.08
    PAL = [(170, 235, 205), (255, 236, 160), (205, 185, 255), (255, 176, 200), (255, 240, 220), (160, 215, 255)]   # макаруны: мята, лимон, лаванда, клубника, крем, голубой
    def __init__(self):
        self.th = 0.35; self.om = 0.0; self.chit = np.full(4, -9.0); super().__init__(seed=7)
    def sc(self): return 1.0 + 0.9 * self.ks
    def tool_area(self): s = self.sc(); return 2 * AX * BY * s * s
    def tool_step(self, dt):
        om_t = 0.0 if self.t_done is not None else (2.3 + 0.6 * min(1.0, self.vt / 18)) * (1 + 0.4 * self.ks)
        self.om += (om_t - self.om) * min(1.0, dt * 1.5); self.th += self.om * dt
    def collide(self, w, dt):
        s = self.sc(); a, b = AX * s, BY * s; L = math.hypot(a, b); ct, st = math.cos(self.th), math.sin(self.th)
        rel = w.p - C; lx = ct * rel[:, 0] + st * rel[:, 1]; ly = -st * rel[:, 0] + ct * rel[:, 1]
        d = (np.abs(lx) * b + np.abs(ly) * a - a * b) / L; m = d < w.r; hit = np.zeros(len(w.p), bool)
        if not m.any(): return hit
        idx = np.where(m)[0]; sx, sy = np.sign(lx[idx]) + (lx[idx] == 0), np.sign(ly[idx]) + (ly[idx] == 0)
        nlx, nly = sx * b / L, sy * a / L; nrm = np.c_[ct * nlx - st * nly, st * nlx + ct * nly]
        w.p[idx] += nrm * (w.r[idx] - d[idx])[:, None]
        vb = self.om * np.c_[-rel[idx, 1], rel[idx, 0]]
        vr = np.einsum("ij,ij->i", w.v[idx] - vb, nrm); g = vr < 0
        w.v[idx[g]] -= (1.9 * vr[g])[:, None] * nrm[g]
        cx_ = np.array([a, 0, -a, 0]); cy_ = np.array([0, b, 0, -b])
        dc = np.hypot(lx[idx][:, None] - cx_[None], ly[idx][:, None] - cy_[None]); near = dc.min(1) < w.r[idx] + CORNER * s
        hit[idx[near]] = True; self._near = (idx[near], dc[near].argmin(1)); return hit
    def hit_fx(self, idx, p0):
        s = self.sc(); ct, st = math.cos(self.th), math.sin(self.th)
        for j in range(4):
            lx_, ly_ = [(AX, 0), (0, BY), (-AX, 0), (0, -BY)][j]; cxw = C + np.array([ct * lx_ - st * ly_, st * lx_ + ct * ly_]) * s
            if (np.linalg.norm(p0 - cxw, axis=1) < (CORNER + 30) * s).any(): self.chit[j] = self.vt


# ---------------- графика ----------------
_SPR = np.random.default_rng(12)
SPRINK = [(float(_SPR.uniform(-1, 1)), float(_SPR.uniform(-1, 1)), float(_SPR.uniform(0, 3.14)), int(_SPR.integers(0, 4))) for _ in range(70)]
SPRCOL = [(255, 255, 255), (255, 214, 120), (150, 220, 255), (190, 255, 170)]


def cake_layer(th, s, alpha=1.0, chit=None, vt=0.0, veil=0.0):
    """Торт-ромб сверху, 2×: тень, бисквитный край, крем, розовая глазурь, бордюр из крема, посыпка, клубника на углах,
    цветок сакуры-топпер. chit — времена последних ударов по углам (клубника вспыхивает)."""
    K = 2; a, b = AX * s * K, BY * s * K; S = int(2 * (BY * s + 60) * K); c = S / 2
    ct, st = math.cos(th), math.sin(th)
    def P(lx, ly): return (c + ct * lx - st * ly, c + st * lx + ct * ly)
    def dia(k, dx=0, dy=0): return [(x + dx, y + dy) for x, y in (P(a * k, 0), P(0, b * k), P(-a * k, 0), P(0, -b * k))]
    L = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon(dia(1.0, 10 * K, 16 * K), fill=(10, 4, 16, 160)); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12 * K)))
    d = ImageDraw.Draw(L); dz = 16 * K * s
    for j in range(6):                                                                                        # боковина торта: ярусы бисквит/крем (объём)
        d.polygon(dia(1.0, 0, dz * (1 - j / 6)), fill=[(178, 96, 120), (255, 236, 240), (196, 112, 132), (255, 236, 240), (214, 128, 150), (230, 150, 170)][j])
    d.polygon(dia(1.0), fill=(196, 110, 132)); d.polygon(dia(0.95), fill=(240, 176, 150))                     # бисквит
    d.polygon(dia(0.9), fill=(255, 238, 242)); d.polygon(dia(0.78), fill=(255, 168, 200)); d.polygon(dia(0.74), fill=(255, 190, 214))
    for k_ in (0.9, 0.62):                                                                                    # бордюры из крема
        pts = dia(k_); n_ = 9 if k_ > 0.8 else 6
        for i in range(4):
            x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % 4]
            for j in range(n_):
                q = (j + 0.5) / n_; x, y = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q; r = (8 if k_ > 0.8 else 6) * K * s
                d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 252)); d.ellipse((x - r * 0.5, y - r * 0.7, x, y - r * 0.2), fill=(255, 255, 255))
    for u, v, ang, ci in SPRINK:                                                                              # посыпка
        lx, ly = u * a * 0.55, v * b * 0.55
        if abs(lx) / a + abs(ly) / b > 0.55: continue
        x, y = P(lx, ly); dx, dy = math.cos(ang + th) * 5 * K * s, math.sin(ang + th) * 5 * K * s
        d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=SPRCOL[ci], width=int(3 * K * s))
    for j, (lx, ly) in enumerate(((a, 0), (0, b), (-a, 0), (0, -b))):                                        # клубника на углах
        x, y = P(lx * 0.9, ly * 0.9); r = 24 * K * math.sqrt(s); hk = 0.0 if chit is None else max(0.0, 1 - (vt - chit[j]) / 0.2)
        if hk > 0:                                                                                            # короткая вспышка только в момент удара
            g = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((x - r * 1.6, y - r * 1.6, x + r * 1.6, y + r * 1.6), fill=(255, 230, 240, int(150 * hk)))
            L.alpha_composite(g.filter(ImageFilter.GaussianBlur(10 * K))); d = ImageDraw.Draw(L)
        rr = r * (1 + 0.15 * hk)
        d.ellipse((x - rr, y - rr * 0.92, x + rr, y + rr * 1.05), fill=(226, 52, 84)); d.ellipse((x - rr * 0.8, y - rr * 0.75, x + rr * 0.4, y + rr * 0.2), fill=(246, 92, 116))
        for q in range(6):
            an = q * 1.05 + 0.4; sx, sy = x + math.cos(an) * rr * 0.55, y + math.sin(an) * rr * 0.55; d.ellipse((sx - 2 * K, sy - 3 * K, sx + 2 * K, sy + 3 * K), fill=(255, 226, 150))
        for q in range(4):
            an = th + q * math.pi / 2 + 0.6; d.polygon([(x, y - rr * 0.8), (x + math.cos(an) * rr * 0.7, y - rr * 0.8 + math.sin(an) * rr * 0.5), (x + math.cos(an + 0.5) * rr * 0.3, y - rr * 0.8)], fill=(90, 170, 90))
        d.ellipse((x - rr * 0.45, y - rr * 0.6, x - rr * 0.15, y - rr * 0.35), fill=(255, 220, 228))
    L = L.resize((S // K, S // K), Image.LANCZOS)
    if alpha < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * alpha)))
    return L


def draw_tool(im, sim, alpha, hook_hv):
    if hook_hv is not None:
        k = max(0.0, hook_hv - 1.3); th = 0.35 + 0.9 * HS * k * min(1.0, k / 0.6) + (0.06 * math.sin(k * 25) * math.exp(-k * 5) if k > 0 else 0)
        L = cake_layer(th, 1.0)
    else: L = cake_layer(sim.th, sim.sc(), alpha, sim.chit, sim.vt)
    im.alpha_composite(L, (int(CX - L.width / 2), int(CY - L.height / 2)))
    s = 1.0 if hook_hv is not None else sim.sc(); r = int(13 * s)                                             # топпер: фигурки жениха и невесты под аркой
    if alpha > 0.05:
        d = ImageDraw.Draw(im, "RGBA"); ar = r * 2.6
        d.arc((CX - ar, CY - ar * 1.15, CX + ar, CY + ar * 0.85), 180, 360, fill=(255, 214, 120, int(255 * alpha)), width=max(3, int(4 * s)))
        for j in range(7):
            an = math.pi + j * math.pi / 6; fx, fy = CX + ar * math.cos(an), CY - ar * 0.15 + ar * math.sin(an); fr = 4 * s
            d.ellipse((fx - fr, fy - fr, fx + fr, fy + fr), fill=(255, 190, 214, int(255 * alpha)))
        for sg, acc in ((-1, "tie"), (1, "bow")):
            sp, ax, ay = jelly_mochi(r, 0, "love_r" if sg < 0 else "love_l", 0, acc, rnd=True)
            if alpha < 1: sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * alpha)))
            im.alpha_composite(sp, (int(CX + sg * r * 1.0 - ax), int(CY + r * 0.9 - ay)))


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
    """Свадьба: колокольный «дзынь», фата появляется на ней, лепестки-конфетти дождём над парой, сердечки."""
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


HOOK_EVENTS = [(0.05, "fall", -0.1, 0.4, 1.0), (0.3, "fall", 0.1, 0.4, 0.8), (0.62, "thump", -0.1, 0.2, 0.5), (0.62, "pop", -0.1, 0.1, 0.8),
               (0.84, "thump", 0.1, 0.2, 0.5), (0.84, "bubble", 0.1, 0.1, 0.8), (1.02, "tynk", -0.2, 0.15, 1), (1.1, "tynk", 0.2, 0.15, 2),
               (1.12, "bubble", 0, 0.3, 0.5), (1.3, "slip", 0, 0.1, 1.0), (1.35, "whoosh", 0, 0.2, 0.6), (1.62, "whoosh", -0.3, 0.2, 0.7), (2.2, "chime", 0, 0.3, 0.6)]


def story_events(th0):
    return [(th0 + 0.2, "chime", 0, 0.2, 1.0), (th0 + 0.35, "chime", 0.3, 0.2, 0.8), (th0 + 0.5, "chime", -0.3, 0.2, 0.7),
            (th0 + 1.45, "furin", 0, 0.2, 0.9), (th0 + 1.5, "tynk", -0.2, 0.1, 3), (th0 + 1.6, "tynk", 0.2, 0.1, 5)]


def sound(kind, t, x, z, p):
    if kind == "split": return [(t, "tynk", x, z, int(2 + 5 * p)), (t + 0.02, "pop", x, z, p)]
    return [(t, kind, x, z, p)]


if __name__ == "__main__":
    import sys; B.main(sys.modules[__name__], "out/s2d02/m05_cake.mp4")
