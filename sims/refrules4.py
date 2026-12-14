"""Катана v2 по разбору светового меча из референса: гравитация, куча внизу, клинок вращается на оси в центре,
каждый задетый шар делится на 2 (счёт идёт степенями двойки), каждое поколение — свой сплошной цвет,
за клинком тянется раскалённый белый след. Шары плоские, плотная укладка, тонкое белое кольцо."""
import math
import numpy as np
from engine import CX, CY, R0
from rules import RULES
from refrules import HookWorld, Katana


def hsv(h, s, v):
    h = (h % 1.0) * 6; i = int(h); f = h - i; p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    r, g, b = [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i % 6]
    return int(r * 255), int(g * 255), int(b * 255)


GEN = [hsv(0.14 + 0.115 * k, 0.78 if k % 2 else 0.72, 0.97) for k in range(40)]   # жёлтый → зелёный → голубой → синий → ...


class Katana2(Katana):
    key = "katana"; cap = 1024; R = 11; overflow = True; tail = 11.0; final = 8364
    q = [["Every ball the"], [("KATANA", 1), " cuts"], ["splits in 2."]]
    def make_world(self, rng):
        return HookWorld(rng, self, v0=0, normalize=False, gravity=lambda t: (0, 1100), e_ball=0.15, e_wall=0.35)
    def setup(self, w):
        self.th = -2.2; self.om = 2.7; self.ct = np.full(1, -9.0); self.cd = np.zeros(1)
        w.add(np.array([CX + 60, CY - 120.0]), np.array([140.0, 0.0]), self.R, 0)
    def seg(self):
        u = np.array([math.cos(self.th), math.sin(self.th)]); a = np.array([CX, CY], float) - u * self.L * 0.68
        return a, a + u * self.L, u
    def start_overflow(self, w):
        """Как в рефе: круг полон — шары продолжают делиться и выдавливаются за кольцо, заливая экран."""
        self.ovf = True; self.cap = self.final; self.walls = lambda w_: None
        w.R = 1e7; w.gap = None; w.gravity = lambda tt: (0, 0); w.e_ball = 0.0; w.v[:] = 0
    def substep(self, w, dt):
        if getattr(self, "popped", False): return
        ovf = getattr(self, "ovf", False)
        if ovf: w.v *= max(0.0, 1 - 6 * dt); self.om = min(8.0, self.om + 0.9 * dt)
        if len(w.v):                                   # без «взрывов» от перекрытий: шары выдавливаются, а не разлетаются
            sp = np.linalg.norm(w.v, axis=1); lim = 160.0 if ovf else 900.0
            k = sp > lim; w.v[k] *= (lim / sp[k])[:, None]
        self.th += self.om * dt; n = len(w.p)
        if len(self.ct) < n: self.ct = np.r_[self.ct, np.full(n - len(self.ct), -9.0)]; self.cd = np.r_[self.cd, np.zeros(n - len(self.cd))]
        self.cd -= dt
        u = np.array([math.cos(self.th), math.sin(self.th)]); C = np.array([CX, CY], float)
        rel = w.p - C; along = rel @ (-u); perp = np.abs(rel @ np.array([-u[1], u[0]]))
        hit = (along > 0) & (along < R0) & (perp < w.r + 4) & (self.cd <= 0)
        idx = np.where(hit)[0][: max(0, self.cap - w.n)]
        if len(idx):
            nrm = np.array([-u[1], u[0]]); g = w.col[idx] + 1; t = w.t
            w.p[idx] += nrm * w.r[idx][:, None] * 0.55
            w.add(w.p[idx] - nrm * w.r[idx][:, None] * 1.1, w.v[idx] - nrm * 60, self.R, g)
            w.col[idx] = g; w.v[idx] += nrm * 60
            cdv = 0.3 if getattr(self, "ovf", False) else 0.7; self.ct[idx] = t; self.cd[idx] = cdv
            self.ct = np.r_[self.ct, np.full(len(idx), t)]; self.cd = np.r_[self.cd, np.full(len(idx), cdv)]
            w.ev("slice", len(idx))
            self.cuts = (getattr(self, "cuts", []) + [(w.p[i].copy(), t) for i in idx[:4]])[-40:]
    def milestone(self, w): return w.n >= 256
    def done(self, w): return w.n >= self.cap
    def full(self, w): return getattr(self, "ovf", False) and w.n >= self.final
    def draw_balls(self, im, d, w, sprite):
        t = w.t; k = np.exp(-(t - self.ct[: len(w.p)]) * 5.0) if len(self.ct) >= len(w.p) else np.zeros(len(w.p))
        for (x, y), r, c, hk in zip(w.p, w.r, w.col, k):
            col = GEN[int(c) % len(GEN)]
            if hk > 0.02: col = tuple(int(cc + (255 - cc) * hk * 0.9) for cc in col)
            d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,))


    def draw_under(self, im, d, w):
        pass
    def draw_over(self, im, d, w):
        """Красный световой меч от серой втулки до кольца + бледный след, как в референсе."""
        if getattr(self, "popped", False): return
        C = np.array([CX, CY], float); t = w.t
        hist = getattr(self, "hist2", []); hist.append(self.th); self.hist2 = hist[-6:]
        for k, th in enumerate(self.hist2[:-1]):
            u = np.array([math.cos(th), math.sin(th)]); a = (k + 1) / len(self.hist2)
            d.line((tuple(C - u * 40), tuple(C - u * (R0 - 8))), fill=(255, 60, 60, int(38 * a)), width=14)
        u = np.array([math.cos(self.th), math.sin(self.th)]); p0, p1 = tuple(C - u * 40), tuple(C - u * (R0 - 8))
        for wd, col in ((30, (255, 30, 30, 34)), (20, (255, 40, 40, 70)), (12, (255, 50, 50, 255)), (5, (255, 200, 200, 255)), (2, (255, 255, 255, 255))):
            d.line((p0, p1), fill=col, width=wd)
        d.ellipse((CX - 46, CY - 46, CX + 46, CY + 46), fill=(58, 58, 64, 235), outline=(110, 110, 118, 255), width=3)
        d.ellipse((CX - 14, CY - 14, CX + 14, CY + 14), fill=(28, 28, 32, 255))


RULES["katana"] = Katana2


# --- пресс v2: шар под плитой сплющивается как воздушный шарик и под нагрузкой лопается на два ---
from refrules import Press
import neonfx as FX


class Press2(Press):
    key = "press"; cap = 1200; R = 11
    q = [["Every ball the"], [("PRESS", 1), " squeezes"], ["pops into 2."]]
    def make_world(self, rng): return HookWorld(rng, self, v0=0, normalize=False, gravity=lambda t: (0, 1300), e_ball=0.2, e_wall=0.3)
    def setup(self, w):
        w.add([CX + 30, CY + 100], [160, 0], self.R, 0); self.top = CY - R0 + 30; self.y = self.top; self.vy = 0.0
        self.state = "up"; self.st = 0.0; self.P = np.zeros(1); self.cd2 = np.zeros(1); self.popped = False; self.pops = []
    def substep(self, w, dt):
        n = len(w.p)
        if len(self.P) < n: self.P = np.r_[self.P, np.zeros(n - len(self.P))]
        if len(self.cd2) < n: self.cd2 = np.r_[self.cd2, np.zeros(n - len(self.cd2))]
        self.cd2 -= dt
        if self.popped: return
        t = w.t; y0, y1 = self.plate(); tops = w.p[:, 1] - w.r
        if self.state == "up" and t - self.st > 0.15: self.state = "down"; self.st = t
        if self.state == "down":                                   # быстро опускается до кучи
            ny = self.y + 2300 * dt
            if (tops < ny + 26 + 2).any() or ny > CY + R0 - 50: self.state = "squeeze"; self.st = t; ny = self.y
        elif self.state == "squeeze":                              # медленно давит — шары сплющиваются
            ny = self.y + 150 * dt
            ny = min(ny, CY + R0 - 26 - 13)
            if t - self.st > 0.42: self.state = "lift"; self.st = t
        elif self.state == "lift":
            ny = max(self.top, self.y - 2000 * dt)
            if ny <= self.top: self.state = "up"; self.st = t
        else: ny = self.top
        self.vy = (ny - self.y) / dt; self.y = ny; y0, y1 = self.plate()
        o = (y1 + w.r) - w.p[:, 1]; m = o > 0
        if m.any():
            w.p[m, 1] = y1 + w.r[m]; w.v[m, 1] = np.maximum(w.v[m, 1], max(0.0, self.vy))
            if self.state == "squeeze": self.P[m & (self.cd2[:n] <= 0)] += o[m & (self.cd2[:n] <= 0)] * 0.5
        if self.state == "squeeze":                                # давление уходит вглубь кучи: верхние слои жмёт сильнее
            dep = w.p[:, 1] - w.r - y1; ok = (dep >= 0) & (dep < 8 * self.R) & (self.cd2[:n] <= 0)
            self.P[ok] += (1 - dep[ok] / (8 * self.R)) * 0.6
            m = m | ok
        self.P[~m] *= 0.97
        pop = np.where(self.P > w.r * 0.9)[0][: max(0, self.cap - w.n)]
        if len(pop):
            for i in pop:                                          # лопнул: две половинки разъезжаются в стороны
                x, y = w.p[i]; g = int(w.col[i]) + 1; self.pops.append((x, y, t, g))
                w.p[i] = [x - w.r[i] * 0.6, y + 2]; w.v[i] = [-w.rng.uniform(160, 320), w.rng.uniform(-40, 60)]; w.col[i] = g
                w.add(np.array([[x + w.r[i] * 0.6, y + 2]]), np.array([[w.rng.uniform(160, 320), w.rng.uniform(-40, 60)]]), self.R, g)
            self.P[pop] = 0; self.cd2[pop] = 1.0; self.P = np.r_[self.P, np.zeros(len(w.p) - len(self.P))]; self.cd2 = np.r_[self.cd2, np.full(len(w.p) - len(self.cd2), 1.0)]
            w.ev("pop", len(pop)); self.pops = self.pops[-120:]
    def milestone(self, w): return w.n >= 300
    def done(self, w): return w.n >= self.cap - 3
    def draw_balls(self, im, d, w, sprite):
        from refrules4 import GEN
        t = w.t; P = self.P[: len(w.p)]
        for (x, y), r, c, p in zip(w.p, w.r, w.col, P):
            s = max(0.55, 1 - p / (w.r[0] * 0.9) * 0.45)                       # сплющивание
            rx, ry = r / math.sqrt(s), r * s; col = GEN[int(c) % len(GEN)]
            d.ellipse((x - rx, y + r - 2 * ry, x + rx, y + r), fill=col + (255,))
            d.ellipse((x - rx * 0.45, y + r - 2 * ry * 0.85, x - rx * 0.05, y + r - 2 * ry * 0.55), fill=(255, 255, 255, 70))
        for x, y, tp, g in self.pops:                                          # хлопок: кольцо + брызги
            k = (t - tp) / 0.3
            if 0 <= k < 1:
                rr = 6 + 22 * k; col = GEN[g % len(GEN)]
                d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=col + (int(230 * (1 - k)),), width=3)
                for a in range(0, 360, 60):
                    q = math.radians(a + 15); d.line((x + rr * math.cos(q), y + rr * math.sin(q), x + (rr + 7) * math.cos(q), y + (rr + 7) * math.sin(q)), fill=(255, 255, 255, int(220 * (1 - k))), width=2)


RULES["press"] = Press2
