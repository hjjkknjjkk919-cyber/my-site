"""Спираль «Can x13 fill the entire spiral?» по референсу: спиральный коридор залит радужным стеклом,
сверху по дуге падает шар, в воротах становится xN шаров (каждая попытка N+1), поезд шаров бьёт стекло,
открытые орбы-множители размножают поезд. x13 пробивает всё и заполняет спираль."""
import math
import numpy as np
from PIL import Image, ImageFont
from engine import CX, CY
from rules import Rule, RULES
from refrules import HookWorld
import neon


def hsv(h, s, v):
    h = (h % 1.0) * 6; i = int(h); f = h - i; p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    r, g, b = [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i % 6]
    return int(r * 255), int(g * 255), int(b * 255)


class SpiralX13(Rule):
    key = "spiral"; hud = "attempt"; static_bowl = False
    RO, RI, PITCH, BR = 405, 34, 84, 15
    ORBS = [(0.115, 3), (0.2, 6), (0.31, 4), (0.43, 10), (0.55, 8), (0.68, 5), (0.82, 10)]
    q = [["Can ", ("x13", 1), " fill"], ["the entire spiral?"]]
    def make_world(self, rng): return HookWorld(rng, self, v0=0, normalize=False, no_pairs=True)
    def substep(self, w, dt): pass
    def walls(self, w): pass
    # --- геометрия: стенка r = RO - b(θ-π/2), коридор внутри неё, θ растёт по часовой от низа ---
    def rl(self, th): return self.RO - self.b * (th - math.pi / 2)
    def P(self, th, off=0.0):
        r = self.rl(th) - self.PITCH / 2 + off; return CX + r * np.cos(th), CY + r * np.sin(th)
    def th_of(self, s): return np.interp(s, self.S, self.TT)
    def setup(self, w):
        self.b = self.PITCH / (2 * math.pi); self.T1 = math.pi / 2 + (self.RO - self.RI - self.PITCH) / self.b
        TT = np.linspace(math.pi / 2, self.T1, 4000); rc = self.rl(TT) - self.PITCH / 2
        self.S = np.r_[0, np.cumsum(rc[:-1] * (TT[1] - TT[0]))]; self.TT = TT; self.L = float(self.S[-1])
        self.cap = int(self.L / (2 * self.BR + 1))
        # стекло: карта s для каждого пикселя коридора + конический радужный цвет
        h = int(self.RO + 12); self.box = (int(CX - h), int(CY - h)); n = 2 * h
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); dx = xx + self.box[0] - CX; dy = yy + self.box[1] - CY
        r = np.hypot(dx, dy); ph = np.arctan2(dy, dx)
        u = (self.RO - r) / self.b + math.pi / 2; ph0 = (ph - math.pi / 2) % (2 * math.pi) + math.pi / 2
        th = ph0 + 2 * math.pi * np.floor((u - ph0) / (2 * math.pi)); th = np.where(th < math.pi / 2, np.nan, th)
        dist = r - (self.rl(th) - self.PITCH / 2); ok = (np.abs(dist) < self.PITCH / 2 - 4) & (th <= self.T1) & (r > self.RI)
        s = np.interp(np.nan_to_num(th, nan=0), TT, self.S); rng = np.random.default_rng(3)
        jag = np.kron(rng.uniform(-1, 1, (n // 6 + 1, n // 6 + 1)), np.ones((6, 6)))[:n, :n] * 16
        self.smap = np.where(ok, s + jag, -1e9).astype(np.float32)
        hue = (ph / (2 * math.pi) + 0.08) % 1.0; sat = 0.62; val = 0.42 + 0.12 * np.clip(r / self.RO, 0, 1)
        k = hue * 6; i = k.astype(int) % 6; f = k - np.floor(k); p_ = val * (1 - sat); q_ = val * (1 - sat * f); t_ = val * (1 - sat * (1 - f))
        R = np.choose(i, [val, q_, p_, p_, t_, val]); G = np.choose(i, [t_, val, val, q_, p_, p_]); B = np.choose(i, [p_, p_, t_, val, val, q_])
        self.glass = (np.dstack([R, G, B]) * 255).astype(np.uint8)
        # состояние
        self.N = 2; self.front = 0.0; self.balls = np.zeros(0); self.hues = np.zeros(0); self.pend = []   # pend: [s, count, hue]
        self.phase = "drop"; self.pt = 0.0; self.drop_h = 0.0; self.shards = []; self.cons_t = -1; self.clear_t = None
        self.filled_t = None; self.c = self.ORBS[0][0] * self.L * 0.985 / 77.0
        self.font = ImageFont.truetype(neon.F_BOLD, 22); self.font_g = ImageFont.truetype(neon.F_BOLD, 26)
        w.add(np.array([CX, CY], float), [0, 0], 1, 0)
    def drop_pos(self, k):
        a = math.radians(-25) + (math.radians(90) - math.radians(-25)) * k; r = self.RO + self.PITCH * 0.32
        return CX + r * math.cos(a), CY + r * math.sin(a)
    def update(self, w, dt):
        t = w.t; V = 1250.0
        if self.phase == "drop" and t - self.pt >= 0.42:
            self.phase = "run"; self.pend.append([0.0, self.N, self.drop_h]); w.ev("gate", self.N)
        # движение поезда: лидер упирается в стекло, остальные — в шар впереди
        if len(self.balls):
            o = np.argsort(-self.balls); self.balls = self.balls[o]; self.hues = self.hues[o]
            glass = self.front < self.L
            lim = (self.front - self.BR) if glass else (self.L - self.BR)
            new = self.balls + V * dt
            for i in range(len(new)):
                new[i] = min(new[i], lim); lim = new[i] - 2 * self.BR
            for j, (so, m) in enumerate(self.ORBS):                      # орб-множитель (если стекло над ним разбито)
                if self.front >= so * self.L:
                    cross = (self.balls < so * self.L) & (new >= so * self.L)
                    if cross.any() and len(self.balls) + sum(p[1] for p in self.pend) < self.cap:
                        k = int(cross.sum()) * (m - 1); self.pend.append([so * self.L, k, j * 0.14]); w.ev("orb", m)
            self.balls = new
            if glass and self.balls[0] >= self.front - self.BR - 0.5 and t - self.cons_t >= 0.018:
                self.cons_t = t; x, y = self.P(self.th_of(self.front)); self.balls = self.balls[1:]; self.hues = self.hues[1:]
                self.front = min(self.L, self.front + self.c * (4.0 if self.N >= 13 else 1.0)); w.ev("glass", 1)
                hue = math.atan2(y - CY, x - CX) / (2 * math.pi) + 0.08
                for _ in range(5):
                    a = w.rng.uniform(0, 2 * math.pi); sp = w.rng.uniform(80, 420)
                    self.shards.append([x, y, sp * math.cos(a), sp * math.sin(a) - 140, w.rng.uniform(0, 6.3), w.rng.uniform(-10, 10),
                                        hsv(hue + w.rng.uniform(-0.05, 0.05), 0.6, 0.85), t, w.rng.uniform(4, 9)])
                if self.front >= self.L and self.clear_t is None: self.clear_t = t; w.ev("clear", 1)
        # выпуск шаров из ворот и орбов, когда есть место
        if self.clear_t is not None:                            # стекла нет: всё, что ждёт, втекает из ворот и добивает спираль
            tot = sum(p[1] for p in self.pend if p[0] > 0)
            self.pend = [p for p in self.pend if p[0] == 0] + ([[0.0, tot, 0.3]] if tot else [])
            need = self.cap - len(self.balls) - sum(p[1] for p in self.pend)
            if need > 0: self.pend.append([0.0, need, 0.6])
        for p in self.pend:
            if p[1] <= 0: continue
            busy = len(self.balls) and (np.abs(self.balls - p[0]) < 2 * self.BR).any()
            if not busy and len(self.balls) < self.cap:
                self.balls = np.r_[self.balls, p[0]]; self.hues = np.r_[self.hues, (p[2] + 0.11 * p[1] + w.rng.uniform(0, 0.05)) % 1]; p[1] -= 1
        self.pend = [p for p in self.pend if p[1] > 0 and len(self.balls) < self.cap]
        if self.phase == "run" and not self.pend and not len(self.balls) and self.N < 13:
            self.N += 1; self.phase = "drop"; self.pt = t; self.drop_h = w.rng.uniform(0, 1)
        if self.clear_t is not None and self.filled_t is None and (len(self.balls) >= self.cap - 2 or t - self.clear_t > 3.5):
            self.filled_t = t; w.ev("win", 1)
        g = 900 * dt; keep = []
        for sh in self.shards:
            sh[0] += sh[2] * dt; sh[1] += sh[3] * dt; sh[3] += g; sh[4] += sh[5] * dt
            if t - sh[7] < 1.5: keep.append(sh)
        self.shards = keep[-1500:]
    def value(self, w): return f"x{self.N}"
    def milestone(self, w): return self.N >= 13
    def done(self, w): return self.filled_t is not None
    def draw_under(self, im, d, w):
        t = w.t; vis = self.smap >= self.front
        if vis.any():
            a = np.where(vis, 205, 0).astype(np.uint8); rgb = self.glass.copy()
            edge = vis & (self.smap < self.front + 5); rgb[edge] = (235, 245, 255); a[edge] = 255
            lay = Image.fromarray(np.dstack([rgb, a]), "RGBA"); im.paste(lay, self.box, lay)
        wc = hsv(t * 0.45, 0.55, 1.0)
        th = np.linspace(math.pi / 2, self.T1 + 2 * math.pi, 1800); r = self.rl(th); m = r > self.RI - 6; th, r = th[m], r[m]
        for off in (-3.5, 3.5):
            pts = list(zip(CX + (r + off) * np.cos(th), CY + (r + off) * np.sin(th)))
            d.line(pts, fill=wc + (60,), width=7, joint="curve"); d.line(pts, fill=wc + (255,), width=2, joint="curve")
        ar = self.RO + self.PITCH * 0.62; aa = np.radians(np.linspace(-28, 95, 120))     # внешняя дуга-жёлоб
        d.line(list(zip(CX + ar * np.cos(aa), CY + ar * np.sin(aa))), fill=wc + (255,), width=3)
        for j, (so, m_) in enumerate(self.ORBS):                                           # орбы
            x, y = self.P(self.th_of(so * self.L)); hidden = self.front < so * self.L; c = hsv(0.13 * j + 0.05, 0.55, 0.95)
            al = 120 if hidden else 235; R = 21
            d.ellipse((x - R, y - R, x + R, y + R), fill=c + (al,)); txt = f"x{m_}"
            tw = d.textlength(txt, font=self.font); d.text((x - tw / 2, y - 13), txt, font=self.font, fill=(30, 30, 40, al))
    def draw_balls(self, im, d, w, sprite):
        t = w.t
        for sh in self.shards:                                                              # осколки стекла
            x, y, _, _, a, _, col, tb, sz = sh; k = (t - tb) / 1.5; al = int(255 * (1 - k))
            pts = [(x + sz * math.cos(a + q), y + sz * math.sin(a + q)) for q in (0, 2.3, 4.1)]
            d.polygon(pts, fill=col + (al,), outline=(255, 255, 255, al))
        R = self.BR
        if self.phase == "drop":
            x, y = self.drop_pos(min(1, (t - self.pt) / 0.42)); c = hsv(self.drop_h, 0.6, 0.95)
            d.ellipse((x - R, y - R, x + R, y + R), fill=c + (230,), outline=(255, 255, 255, 200), width=2)
        if len(self.balls):
            xs, ys = self.P(self.th_of(self.balls))
            for x, y, h in zip(xs, ys, self.hues):
                c = hsv(h, 0.62, 0.95); d.ellipse((x - R, y - R, x + R, y + R), fill=c + (190,), outline=hsv(h, 0.35, 1.0) + (255,), width=2)
        gx, gy = CX, CY + self.RO + 6; G = 27; k = max(0.0, 1 - (t - self.pt - 0.42) / 0.3) if self.phase == "run" else 0
        d.ellipse((gx - G - 6 - 8 * k, gy - G - 6 - 8 * k, gx + G + 6 + 8 * k, gy + G + 6 + 8 * k), outline=(255, 214, 60, 255), width=4)
        d.ellipse((gx - G, gy - G, gx + G, gy + G), fill=(90, 175, 235, 255))
        txt = f"x{self.N}"; tw = d.textlength(txt, font=self.font_g); d.text((gx - tw / 2, gy - 15), txt, font=self.font_g, fill=(15, 20, 30, 255))


RULES["spiral"] = SpiralX13
