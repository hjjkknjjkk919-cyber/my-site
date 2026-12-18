"""Раунды красной лазерной пилы: материал за материалом, остаток рассыпается, «CUT!», лестница материалов справа."""
import math
import numpy as np
from PIL import ImageDraw
import laser_saw as LS
from laser_ep import Mech, reg, stamp, font, laser_bed, FPS

LS.MATS.update({"ICE": (1.4, "glass", (220, 250, 255)), "DIAMOND": (6.0, "diamond", (255, 255, 255)), "CONCRETE": (3.6, "stone", (255, 200, 150)),
                "TITANIUM": (5.2, "titanium", (200, 220, 255)), "BRICK": (2.4, "wood", (255, 140, 90))})


class SawRounds(Mech):
    mats = ["GLASS"]; boost = 4.0; tlim = 20.0; thr = 0.86; sub = 8

    def __init__(self, seed=1):
        super().__init__(seed); self.ls = LS.LaserSaw(self.mats[0], seed); self.ls.boost = self.boost
        self.mi = 0; self.t_round = 0.0; self.t_cut = None; self.contact = []; self.stamps = []; self._c0 = 0.0
        self.dur = len(self.mats) * (self.tlim + 2.6) + 1.0; self.side = 1.0

    def park(self, dt):
        """Пила плавно поднимается на «парковку» сбоку над диском (гасим скорость, нить и штанга следуют)."""
        ls = self.ls; ls.boost = 0.0; ls.step(dt); ls.boost = self.boost
        tgt = np.array([960 + 300 * self.side, 110.0]); k = min(1.0, dt * 2.5)
        ls.P += (tgt - ls.P) * k; ls.Po = ls.P - (ls.P - ls.Po) * 0.96

    def step(self, dt):
        if getattr(self, "done", False): self.park(dt); return
        if self.t_cut is not None:
            u = self.t - self.t_cut
            if u >= 1.3 and self.mi + 1 >= len(self.mats): self.done = True; self.end = self.t + 1.0; return
            if u >= 1.3 and not getattr(self, "next_set", False):          # следующий материал проявляется плавно
                self.next_set = True; self.mi += 1; self.ls.set_mat(self.mats[self.mi]); self.ls.dmg[:] = 0; self.sound("puh", 2, 0.5)
            if getattr(self, "next_set", False): self.ls.mat_alpha = min(1.0, (u - 1.3) / 0.8)
            if u < 2.4: self.park(dt); return
            self.t_cut = None; self.next_set = False; self.t_round = self.t; self.ls.mat_alpha = 1.0     # отпускаем — пила падает на диск
        n0 = self.ls.ncut; self.ls.step(dt)
        if self.ls.ncut - n0 > 0 and self.rng.random() < 0.08: self.sound("tink" if self.ls.style == "glass" else "tyk", self.rng.integers(0, 8), 0.25)
        cut = 1 - self.ls.remaining()
        if cut >= self.thr or self.t - self.t_round > self.tlim: self.crumble()

    def crumble(self):
        ls = self.ls; ys, xs = np.nonzero(ls.mask); x0, y0 = ls.box[0], ls.box[1]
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
    q = [["Can the ", ("LASER SAW", "r"), " cut"], [("STEEL", "y"), " and ", ("TITANIUM", "c"), "?"]]; mats = ["STEEL", "TITANIUM"]; boost = 26.0; tlim = 11.0


@reg("saw_wood")
class SawWood(SawRounds):
    q = [["Can the ", ("LASER SAW", "r"), " cut"], [("WOOD", "o"), " and ", ("BRICK", "r"), "?"]]; mats = ["WOOD", "BRICK"]; boost = 6.5; tlim = 11.0


@reg("saw_final")
class SawFinal(SawRounds):
    q = [["Can the ", ("LASER SAW", "r"), " cut"], [("EVERYTHING", "y"), "?"]]
    mats = ["GOLD", "CONCRETE", "DIAMOND", "RAINBOW OBSIDIAN"]; boost = 30.0; tlim = 9.5


@reg("hook_diamond")
class HookDiamond(SawRounds):
    """Хук: камера вплотную к точке касания — лазерная пила давит на бриллиант, трясётся, искры, едва надрезает;
    плавный отъезд камеры, вопрос."""
    q = [[" "]]; mats = ["DIAMOND"]; boost = 0.0; tlim = 99.0; sub = 4; dur = 7.2

    def __init__(self, seed=1):
        super().__init__(seed); self.dur = 7.2; ls = self.ls
        self.base = np.array([960.0, 540 - 340 - ls.RS * 0.62]); ls.P = self.base.copy(); ls.Po = ls.P.copy()
        ls.J = ls.P + [0, -190.0]; ls.Jo = ls.J.copy(); self.depth = 0.0

    def step(self, dt):
        ls = self.ls; t = self.t; rng = self.rng
        self.depth = min(16.0, t * 2.6)                                   # медленно, с трудом, на пару миллиметров
        strain = 1 + 0.6 * math.sin(t * 3.1) ** 2
        shake = rng.normal(0, 2.6 * strain, 2) + [3 * math.sin(t * 47), 2 * math.sin(t * 61)]
        ls.P = self.base + [0, self.depth] + shake; ls.Po = ls.P.copy(); ls.J = ls.P + [math.sin(t * 2) * 6, -190.0]; ls.Jo = ls.J.copy()
        ls.spin += dt * (9 + 5 * math.sin(t * 7)); ls.t = t
        # выемка: только там, куда реально вошли зубья
        x0, y0 = ls.box[0], ls.box[1]; cx, cy = (ls.P[0] - x0) / LS.SC, (ls.P[1] - y0) / LS.SC; r = ls.RS / LS.SC * 0.97
        i0, i1, j0, j1 = int(max(0, cy - r)), int(min(ls.mask.shape[0], cy + r)), int(max(0, cx - r)), int(min(ls.mask.shape[1], cx + r))
        yy, xx = np.mgrid[i0:i1, j0:j1]; inside = ls.mask[i0:i1, j0:j1] & (np.hypot(xx - cx, yy - cy) < r)
        if inside.any():
            ls.mask[i0:i1, j0:j1][inside & (rng.random(inside.shape) < 0.25)] = False; ls.contact += dt
            ls.dmg[i0:i1, j0:j1][inside] = np.minimum(1, ls.dmg[i0:i1, j0:j1][inside] + dt * 0.8)
        cp = np.array([960.0, 200.0])                                    # верх диска — точка контакта
        for _ in range(7):                                               # струя по касательной (вращение по часовой → влево)
            a = math.pi + rng.normal(0, 0.09) - 0.05; sp = rng.uniform(700, 1500)
            ls.sparks.append([cp[0] + rng.uniform(-6, 6), cp[1] + self.depth, math.cos(a) * sp, math.sin(a) * sp, t, rng.uniform(0.3, 0.7), int(rng.random() < 0.4)])
        if rng.random() < dt * 9: self.sound("tink", int(rng.integers(5, 12)), 0.35)
        if rng.random() < dt * 3: self.sound("tyk", int(rng.integers(0, 4)), 0.4)

    def cam(self, t):
        u = min(1.0, max(0.0, (t - 3.6) / 2.4)); e = u * u * (3 - 2 * u)            # плавный отъезд
        z = 3.0 - 0.25 * min(1.0, t / 3.6); z = z + (1.0 - z) * e
        c = np.array([960.0, 215.0]) * (1 - e) + np.array([960.0, 540.0]) * e
        return z, c

    def overlay(self, im, t):
        a = min(1.0, max(0.0, (t - 5.0) / 0.6))
        if a <= 0: return
        from PIL import ImageDraw
        d = ImageDraw.Draw(im, "RGBA"); f = font(96); txt = "CAN IT CUT A DIAMOND?"
        d.text((960 - d.textlength(txt, font=f) / 2, 60), txt, font=f, fill=(255, 214, 10, int(255 * a)), stroke_width=5, stroke_fill=(0, 0, 0, int(255 * a)))

    def value(self): return None

    def draw(self, im, d, t): self.ls.draw_scene(im, t)

    def beds(self, n):
        from laser_ep import _lp, _bp, _rng, SR
        t = np.arange(n) / SR
        grind = _bp(_rng.normal(0, 1, n), 500, 2600) * (0.6 + 0.4 * np.sin(2 * np.pi * 17 * t)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.45 * t)) * 0.18
        return [laser_bed(n, np.ones(int(n / SR * FPS) + 2) * 0.8) * 0.7, grind]
