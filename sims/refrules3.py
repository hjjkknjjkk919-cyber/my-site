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
    ORBS = [(0.12, 3), (0.24, 6), (0.38, 4), (0.52, 10), (0.62, 8), (0.75, 5), (0.9, 10)]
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
        self.filled_t = None; self.st = dict(t=0.0, balls=np.zeros(0), hues=np.zeros(0), pend=[], front=0.0, cons_t=-1.0, c=1.0)
        self.hit_t = -9.0; self.wall_h = 0.0; self.flash = -9.0
        self.font = ImageFont.truetype(neon.F_BOLD, 22); self.font_g = ImageFont.truetype(neon.F_BOLD, 26)
        w.add(np.array([CX, CY], float), [0, 0], 1, 0)
    def drop_pos(self, k):
        a = math.radians(-25) + (math.radians(90) - math.radians(-25)) * k; r = self.RO + self.PITCH * 0.32
        return CX + r * math.cos(a), CY + r * math.sin(a)
    V = 1550.0; RATE = 0.022
    TARGET = {2: 0.035, 3: 0.068, 4: 0.095, 5: 0.111, 6: 0.2, 7: 0.229, 8: 0.33, 9: 0.368, 10: 0.5, 11: 0.66, 12: 0.84, 13: 1.0}
    def core(self, st, dt, fx=None):
        """Один шаг поезда (используется и для показа, и для подбора силы попытки)."""
        BR, L = self.BR, self.L; st["t"] += dt; t = st["t"]
        b = st["balls"]
        if len(b):
            o = np.argsort(-b); b = b[o]; st["hues"] = st["hues"][o]
            glass = st["front"] < L; lim = (st["front"] - BR) if glass else (L - BR); new = b + self.V * dt
            for i in range(len(new)):
                new[i] = min(new[i], lim); lim = new[i] - 2 * BR
            for j, (so, m) in enumerate(self.ORBS):
                if st["front"] >= so * L:
                    cross = (b < so * L) & (new >= so * L)
                    room = (self.cap if st.get("big") else 46) - len(b) - sum(q[1] for q in st["pend"])
                    if cross.any() and room > 0:
                        st["pend"].append([so * L, min(room, int(cross.sum()) * (m - 1)), j * 0.14])
                        if fx is not None: fx.append(("orb", m, so * L))
            b = new
            if glass and b[0] >= st["front"] - BR - 0.5 and t - st["cons_t"] >= self.RATE:
                st["cons_t"] = t; f0 = st["front"]; k = 1 + len(b) // 14; b = b[k:]; st["hues"] = st["hues"][k:]
                st["front"] = min(L, f0 + st["c"] * k)
                if fx is not None: fx.append(("glass", 1, f0))
        st["balls"] = b
        if st["front"] >= L:
            tot = sum(q[1] for q in st["pend"] if q[0] > 0)
            st["pend"] = [q for q in st["pend"] if q[0] == 0] + ([[0.0, tot, 0.3]] if tot else [])
            need = self.cap - len(st["balls"]) - sum(q[1] for q in st["pend"])
            if need > 0: st["pend"].append([0.0, need, 0.6])
        for q in st["pend"]:
            if q[1] <= 0: continue
            bb = st["balls"]; busy = len(bb) and (np.abs(bb - q[0]) < 2 * BR).any()
            if not busy and len(bb) < self.cap:
                st["balls"] = np.r_[bb, q[0]]; st["hues"] = np.r_[st["hues"], (q[2] + 0.11 * q[1] + 0.03 * (len(bb) % 3)) % 1]; q[1] -= 1
        st["pend"] = [q for q in st["pend"] if q[1] > 0 and len(st["balls"]) < self.cap]
    def attempt_end(self, st): return not st["pend"] and not len(st["balls"])
    def plan_c(self, N):
        """Подбор силы попытки, чтобы поезд xN остановился ровно у цели (почти дотянулся до орба и т.п.)."""
        goal = self.TARGET[N] * self.L
        def run(c):
            st = dict(t=0.0, balls=np.zeros(0), hues=np.zeros(0), pend=[[0.0, N, 0.0]], front=self.front, cons_t=-1.0, c=c, big=N >= 13)
            for _ in range(60 * 12):
                self.core(st, 1 / 60)
                if self.attempt_end(st) or st["front"] >= self.L: break
            return st["front"]
        lo, hi = 0.0, 600.0
        for _ in range(26):
            mid = (lo + hi) / 2
            if run(mid) >= goal: hi = mid
            else: lo = mid
        return hi if N == 13 else lo
    def update(self, w, dt):
        t = w.t; st = self.st
        if self.phase == "drop" and t - self.pt >= 0.6:
            self.phase = "run"; st["c"] = self.plan_c(self.N); st["big"] = self.N >= 13; st["pend"].append([0.0, self.N, self.drop_h]); w.ev("gate", self.N)
        if self.phase == "run":
            fx = []; st["t"] = t - dt; self.core(st, dt, fx)
            for kind, val, s_ in fx:
                if kind == "orb": w.ev("orb", val); self.flash = t
                else:
                    w.ev("glass", 1); self.hit_t = t; self.wall_h += 0.045
                    x, y = self.P(self.th_of(s_)); hue = math.atan2(y - CY, x - CX) / (2 * math.pi) + 0.08
                    for _ in range(6):
                        a = w.rng.uniform(0, 2 * math.pi); sp = w.rng.uniform(90, 380)
                        self.shards.append([x, y, sp * math.cos(a), sp * math.sin(a) - 160, w.rng.uniform(0, 6.3), w.rng.uniform(-10, 10),
                                            hsv(hue + w.rng.uniform(-0.12, 0.12), 0.7, 0.95), t, w.rng.uniform(4, 8)])
            if st["front"] >= self.L and self.clear_t is None: self.clear_t = t; w.ev("clear", 1)
            if self.attempt_end(st) and self.N < 13:
                self.N += 1; self.phase = "drop"; self.pt = t + 0.25; self.drop_h = w.rng.uniform(0, 1)
        self.front, self.balls, self.hues = st["front"], st["balls"], st["hues"]
        if self.clear_t is not None and self.filled_t is None and (len(self.balls) >= self.cap - 2 or t - self.clear_t > 4.0):
            self.filled_t = t; w.ev("win", 1)
        g = 900 * dt; keep = []
        for sh in self.shards:
            sh[0] += sh[2] * dt; sh[1] += sh[3] * dt; sh[3] += g; sh[4] += sh[5] * dt
            if t - sh[7] < 1.6: keep.append(sh)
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
        kv = math.exp(-(t - self.hit_t) * 14); wc = hsv(self.wall_h + t * 0.08, 0.55 - 0.25 * kv, 1.0)
        th = np.linspace(math.pi / 2, self.T1 + 2 * math.pi, 1800); r = self.rl(th); m = r > self.RI - 6; th, r = th[m], r[m]
        r = r + 2.2 * kv * np.sin(th * 9 + t * 90)                                          # дрожь от удара
        for off in (-3.5, 3.5):
            pts = list(zip(CX + (r + off) * np.cos(th), CY + (r + off) * np.sin(th)))
            d.line(pts, fill=wc + (60,), width=7, joint="curve"); d.line(pts, fill=wc + (255,), width=2, joint="curve")
        ar = self.RO + self.PITCH * 0.62; g0 = t * 40                                     # внешняя дуга с вращающимся зазором
        aa = np.radians(np.linspace(g0 + 25, g0 + 335, 220))
        d.line(list(zip(CX + ar * np.cos(aa), CY + ar * np.sin(aa))), fill=wc + (70,), width=9); d.line(list(zip(CX + ar * np.cos(aa), CY + ar * np.sin(aa))), fill=wc + (255,), width=3)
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
            x, y = self.drop_pos(min(1, max(0, t - self.pt) / 0.6)); c = hsv(self.drop_h, 0.6, 0.95)
            d.ellipse((x - R, y - R, x + R, y + R), fill=c + (230,), outline=(255, 255, 255, 200), width=2)
        if len(self.balls):
            xs, ys = self.P(self.th_of(self.balls))
            for x, y, h in zip(xs, ys, self.hues):
                c = hsv(h, 0.62, 0.95); d.ellipse((x - R, y - R, x + R, y + R), fill=c + (190,), outline=hsv(h, 0.35, 1.0) + (255,), width=2)
        gx, gy = CX, CY + self.RO + 6; G = 27; k = max(0.0, 1 - (t - self.pt - 0.6) / 0.3) if self.phase == "run" else 0
        d.ellipse((gx - G - 6 - 8 * k, gy - G - 6 - 8 * k, gx + G + 6 + 8 * k, gy + G + 6 + 8 * k), outline=(255, 214, 60, 255), width=4)
        d.ellipse((gx - G, gy - G, gx + G, gy + G), fill=(90, 175, 235, 255))
        txt = f"x{self.N}"; tw = d.textlength(txt, font=self.font_g); d.text((gx - tw / 2, gy - 15), txt, font=self.font_g, fill=(15, 20, 30, 255))


RULES["spiral"] = SpiralX13
