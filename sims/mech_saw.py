"""Раунды красной лазерной пилы: материал за материалом, остаток рассыпается, «CUT!», лестница материалов справа."""
import math
import numpy as np
from PIL import ImageDraw
import laser_saw as LS
from laser_ep import Mech, reg, stamp, font, laser_bed, FPS

LS.MATS.update({"ICE": (1.4, "glass", (220, 250, 255)), "DIAMOND": (6.0, "diamond", (255, 255, 255)), "CONCRETE": (3.6, "stone", (255, 200, 150)),
                "TITANIUM": (5.2, "titanium", (200, 220, 255)), "BRICK": (2.4, "wood", (255, 140, 90))})


class SawRounds(Mech):
    mats = ["GLASS"]; boost = 4.0; tlim = 20.0; thr = 0.72; sub = 8

    def __init__(self, seed=1):
        super().__init__(seed); self.ls = LS.LaserSaw(self.mats[0], seed); self.ls.boost = self.boost
        self.mi = 0; self.t_round = 0.0; self.t_cut = None; self.contact = []; self.stamps = []; self._c0 = 0.0
        self.dur = len(self.mats) * (self.tlim + 3.2) + 1.0; self.side = 1.0

    def park(self, dt):
        """Пила плавно поднимается на «парковку» сбоку над диском (гасим скорость, нить и штанга следуют)."""
        ls = self.ls; ls.boost = 0.0; ls.step(dt); ls.boost = self.boost
        ls.L1 += (610.0 - ls.L1) * min(1.0, dt * 2.0)                   # трос сматывается обратно
        tgt = np.array([960 + 300 * self.side, 110.0]); k = min(1.0, dt * 2.5)
        ls.P += (tgt - ls.P) * k; ls.Po = ls.P - (ls.P - ls.Po) * 0.96

    def step(self, dt):
        if getattr(self, "done", False): self.park(dt); return
        if self.t_cut is not None:
            u = self.t - self.t_cut
            if u >= 1.7 and not getattr(self, "next_set", False) and self.mi + 1 >= len(self.mats): self.done = True; self.end = self.t + 1.0; return
            if u >= 1.7 and not getattr(self, "next_set", False):          # следующий материал проявляется плавно
                self.next_set = True; self.mi += 1; self.ls.set_mat(self.mats[self.mi]); self.ls.dmg[:] = 0; self.sound("puh", 2, 0.5)
            if getattr(self, "next_set", False): self.ls.mat_alpha = min(1.0, (u - 1.7) / 0.8)
            if u < 3.0: self.park(dt); return
            self.t_cut = None; self.next_set = False; self.t_round = self.t; self.ls.mat_alpha = 1.0     # отпускаем — пила падает на диск
        cut0 = 1 - self.ls.remaining(); tl = 610.0 + 380.0 * min(1.0, cut0 / 0.5)     # трос разматывается — пила опускается в материал
        self.ls.L1 += (tl - self.ls.L1) * min(1.0, dt * 0.7)
        n0 = self.ls.ncut; self.ls.step(dt)
        if self.ls.ncut - n0 > 0 and self.rng.random() < 0.08: self.sound("tink" if self.ls.style == "glass" else "tyk", self.rng.integers(0, 8), 0.25)
        cut = 1 - self.ls.remaining()
        if cut >= self.thr or self.t - self.t_round > self.tlim: self.crumble()

    def crumble(self):
        ls = self.ls; ys, xs = np.nonzero(ls.mask); x0, y0 = ls.box[0], ls.box[1]
        self.cutlog = getattr(self, "cutlog", []) + [round(1 - ls.remaining(), 2)]
        for k in self.rng.choice(len(ys), min(len(ys), 500), replace=False) if len(ys) else []:
            gx, gy = x0 + xs[k] * LS.SC, y0 + ys[k] * LS.SC; a = math.atan2(gy - 540, gx - 960)
            ls.parts.append([gx, gy, math.cos(a) * self.rng.uniform(100, 700), math.sin(a) * self.rng.uniform(100, 500) - 500, ls.t, tuple(int(v) for v in ls.tex[ys[k], xs[k]])])
        ls.mask[:] = False; self.t_cut = self.t; self.stamps.append((self.t, "CUT!")); self.side = 1.0 if ls.P[0] < 960 else -1.0
        self.sound("crunch", 0, 1.0); self.sound("ding", 0, 0.8)

    def frame(self, t):
        super().frame(t); ls = self.ls
        dt = 1 / FPS
        for p in ls.parts: p[3] += 1500 * 0.8 * dt; p[0] += p[2] * dt; p[1] += p[3] * dt
        ls.parts = [p for p in ls.parts if t - p[4] < 1.6 and p[1] < 1100]
        for s in ls.sparks: s[3] += 820 * dt; s[2] *= 0.985; s[0] += s[2] * dt; s[1] += s[3] * dt
        ls.sparks = [s for s in ls.sparks if t - s[4] < s[5]]
        ls.contact_glow = ls.contact_glow * 0.85 + 0.15 * min(1.0, (ls.contact - self._c0) * FPS * 1.5)
        self.contact.append(min(1.0, (ls.contact - self._c0) * FPS)); self._c0 = ls.contact

    def draw(self, im, d, t):
        self.ls.draw_scene(im, t)
        d = ImageDraw.Draw(im, "RGBA")
        if len(self.mats) > 1:                                            # лестница материалов справа
            x, y0 = 1470, 300
            for i, m in enumerate(self.mats):
                y = y0 + i * 70; cur = i == self.mi; done = i < self.mi or (i == self.mi and self.t_cut is not None)
                col = (255, 214, 10) if cur else ((120, 230, 120) if done else (130, 130, 140))
                f = font(40 if cur else 32)
                d.text((x, y), m, font=f, fill=col + (255,), stroke_width=3, stroke_fill=(0, 0, 0))
                if done: d.line((x - 40, y + 20, x - 30, y + 32, x - 12, y + 6), fill=(120, 230, 120, 255), width=6)
        for t0, s in self.stamps: stamp(im, s, t, t0, (960, 420), 150)

    def value(self):
        return f"{(1 - self.ls.remaining()) * 100:.0f}%" if self.t_cut is None else "100%"

    @property
    def label(self): return self.mats[self.mi].split()[-1]

    hud_col = (255, 214, 10)

    def beds(self, n): return [laser_bed(n, np.array(self.contact)) * 0.7]


@reg("saw_steel")
class SawSteel(SawRounds):
    q = [["Can the ", ("LASER SAW", "r"), " cut"], [("STEEL", "y"), " and ", ("TITANIUM", "c"), "?"]]; mats = ["STEEL", "TITANIUM"]; boost = 50.0; tlim = 16.0


@reg("saw_wood")
class SawWood(SawRounds):
    q = [["Can the ", ("LASER SAW", "r"), " cut"], [("GLASS", "c"), ", ", ("WOOD", "o"), ", ", ("ICE", "c"), " and ", ("BRICK", "r"), "?"]]; mats = ["GLASS", "WOOD", "ICE", "BRICK"]; boost = 22.0; tlim = 16.0


@reg("saw_final")
class SawFinal(SawRounds):
    q = [["Can the ", ("LASER SAW", "r"), " cut"], [("EVERYTHING", "y"), "?"]]
    mats = ["GOLD", "CONCRETE", "DIAMOND", "RAINBOW OBSIDIAN"]; boost = 70.0; tlim = 14.0


PULSES = (0.7, 1.9, 3.1)


def pulse(t):
    t = np.asarray(t, float); return sum(np.exp(-((t - p) / 0.22) ** 2) for p in PULSES)


@reg("hook_diamond")
class HookDiamond(SawRounds):
    """Хук: камера вплотную к линии касания. Гидравлический шток давит на лазерную пилу рывками,
    пила проседает, тормозит, трясётся, сыплет искрами — и едва надрезает бриллиант. Плавный отъезд, вопрос снизу."""
    q = [[" "]]; mats = ["DIAMOND"]; boost = 0.0; tlim = 99.0; sub = 4; dur = 7.6

    def __init__(self, seed=1):
        super().__init__(seed); self.dur = 7.6; ls = self.ls
        self.base = np.array([960.0, 540 - 340 - ls.RS * 0.62]); ls.P = self.base.copy(); self.depth = 0.0; self.spin = 0.0

    def step(self, dt):
        ls = self.ls; t = self.t; rng = self.rng; pu = float(pulse(t))
        self.depth = min(14.0, t * 1.9) + 5 * pu                         # давят рывками — проседает и упирается
        amp = 1.6 + 4.5 * pu
        ls.P = self.base + [0, self.depth] + rng.normal(0, amp, 2) + [2 * math.sin(t * 53), 1.5 * math.sin(t * 71)]
        ls.spin += dt * (10 - 7 * min(1.0, pu)) ; ls.t = t
        x0, y0 = ls.box[0], ls.box[1]; cx, cy = (ls.P[0] - x0) / LS.SC, (ls.P[1] - y0) / LS.SC; r = ls.RS / LS.SC * 0.97
        i0, i1, j0, j1 = int(max(0, cy - r)), int(min(ls.mask.shape[0], cy + r)), int(max(0, cx - r)), int(min(ls.mask.shape[1], cx + r))
        yy, xx = np.mgrid[i0:i1, j0:j1]; inside = ls.mask[i0:i1, j0:j1] & (np.hypot(xx - cx, yy - cy) < r)
        if inside.any():
            ls.mask[i0:i1, j0:j1][inside & (rng.random(inside.shape) < 0.2)] = False; ls.contact += dt
            ls.dmg[i0:i1, j0:j1][inside] = np.minimum(1, ls.dmg[i0:i1, j0:j1][inside] + dt * 0.9)
        cp = np.array([960.0, 200.0 + self.depth])
        for _ in range(int(5 + 14 * pu)):                                # струя по касательной (по часовой → влево)
            a = math.pi + rng.normal(0, 0.08 + 0.06 * pu) - 0.04; sp = rng.uniform(600, 1400) * (1 + 0.3 * pu)
            ls.sparks.append([cp[0] + rng.uniform(-5, 5), cp[1], math.cos(a) * sp, math.sin(a) * sp, t, rng.uniform(0.3, 0.75), int(rng.random() < 0.45)])
        for p in PULSES:
            if p - dt / 2 <= t < p + dt / 2: self.sound("pam", 0, 1.0); self.sound("crunch", 3, 0.35)
        if rng.random() < dt * 8: self.sound("tink", int(rng.integers(5, 12)), 0.3)

    def frame(self, t):
        ls = self.ls; dt = 1 / FPS
        for s in ls.sparks: s[3] += 820 * dt; s[2] *= 0.985; s[0] += s[2] * dt; s[1] += s[3] * dt
        ls.sparks = [s for s in ls.sparks if t - s[4] < s[5]]

    def camz(self, t):
        u = min(1.0, max(0.0, (t - 4.2) / 2.4)); e = u * u * (3 - 2 * u)
        z = 4.5 - 0.3 * min(1.0, t / 4.2); z = z + (1.0 - z) * e
        c = np.array([960.0, 203.0 + self.depth]) + self.rng.normal(0, 3.5 * float(pulse(t)), 2)
        return z, c * (1 - e) + np.array([960.0, 540.0]) * e

    def draw(self, im, d, t):
        from PIL import Image, ImageDraw, ImageFilter
        ls = self.ls; z, c = self.camz(t)
        lay = im.copy(); x0b, y0b, x1b, y1b = ls.box
        a = (ls.mask * 255).astype(np.uint8); heat = np.clip(ls.dmg, 0, 1)[..., None] * ls.mask[..., None]
        rgb = ls.tex * (1 - heat * 0.7) + np.array([255, 90, 40]) * heat * 0.7
        mat = Image.fromarray(np.dstack([rgb.clip(0, 255).astype(np.uint8), a]), "RGBA"); al = mat.getchannel("A").filter(ImageFilter.GaussianBlur(0.9)); mat.putalpha(al)
        lay.alpha_composite(mat.resize((x1b - x0b, y1b - y0b), Image.BICUBIC), (x0b, y0b))
        w, h = 1920 / z, 1080 / z; cx0 = min(max(c[0] - w / 2, 0), 1920 - w); cy0 = min(max(c[1] - h / 2, 0), 1080 - h)
        im.paste(lay.crop((int(cx0), int(cy0), int(cx0 + w), int(cy0 + h))).resize((1920, 1080), Image.LANCZOS))
        T = lambda p: ((p[0] - cx0) * z, (p[1] - cy0) * z)
        P = T(ls.P); R = ls.RS * z; pu = float(pulse(t))
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); cp = T((960, 200 + self.depth)); gr = 40 * z * (1 + 0.5 * pu)   # раскалённая точка касания
        ImageDraw.Draw(g).ellipse((cp[0] - gr, cp[1] - gr * 0.5, cp[0] + gr, cp[1] + gr * 0.5), fill=(255, 120, 40, 200))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(gr * 0.4)))
        sv = ls.sparks; ls.sparks = [[*T((s[0], s[1])), s[2] * z * 0.55, s[3] * z * 0.55, *s[4:]] for s in sv]
        ls.contact_glow = 0.0; ls.draw_sparks(im, t); ls.sparks = sv
        lay2, cc = LS.saw_sprite(R, ls.spin); im.alpha_composite(lay2, (int(P[0] - cc), int(P[1] - cc)))
        # гидравлический шток давит на ось пилы: хромированный цилиндр + прижимная шайба
        rw = R * 0.2; top = -20
        n = max(2, int(2 * rw)); xs = np.linspace(-1, 1, n); prof = 0.45 + 0.55 * np.abs(np.cos((xs + 0.35) * 1.6)) ** 3
        col = np.stack([prof * 215, prof * 222, prof * 235, np.full(n, 255)], -1).clip(0, 255).astype(np.uint8)
        hgt = max(2, int(P[1] - top))
        rod = Image.fromarray(np.repeat(col[None], hgt, 0), "RGBA"); im.alpha_composite(rod, (int(P[0] - rw), top))
        dd = ImageDraw.Draw(im, "RGBA")
        dd.rounded_rectangle((P[0] - R * 0.34, P[1] - R * 0.13, P[0] + R * 0.34, P[1] + R * 0.1), radius=R * 0.04, fill=(70, 74, 84, 255), outline=(230, 233, 240, 255), width=max(2, int(R * 0.012)))
        for k in range(3):                                               # стрелки давления, пульсируют на рывках
            yk = P[1] - R * (0.55 + 0.32 * k) + (t * 120 * z) % (R * 0.32); al = int(150 + 105 * min(1.0, pu))
            for sx in (-1, 1):
                xk = P[0] + sx * R * 0.48; s_ = R * 0.09 * (1 + 0.4 * pu)
                dd.polygon([(xk - s_, yk - s_ * 0.6), (xk + s_, yk - s_ * 0.6), (xk, yk + s_ * 0.6)], fill=(255, 214, 10, al), outline=(0, 0, 0, al))

    def overlay(self, im, t):
        a = min(1.0, max(0.0, (t - 5.6) / 0.6))
        if a <= 0: return
        from PIL import ImageDraw
        d = ImageDraw.Draw(im, "RGBA"); f = font(92); txt = "CAN IT CUT A DIAMOND?"
        d.text((960 - d.textlength(txt, font=f) / 2, 1080 - 175), txt, font=f, fill=(255, 214, 10, int(255 * a)), stroke_width=5, stroke_fill=(0, 0, 0, int(255 * a)))

    def value(self): return None

    def beds(self, n):
        from laser_ep import _lp, _bp, _rng, SR
        t = np.arange(n) / SR; pu = pulse(t)
        grind = _bp(_rng.normal(0, 1, n), 400, 2200) * (0.5 + 0.5 * np.sin(2 * np.pi * 17 * t) ** 2) * (0.35 + 0.65 * np.clip(pu, 0, 1)) * 0.22
        return [laser_bed(n, np.ones(int(n / SR * FPS) + 2) * 0.8) * 0.6, grind]
