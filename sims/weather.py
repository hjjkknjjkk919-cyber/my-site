"""Погода по сезонам (анимированная, поверх фона, за кругом).
spring — частый дождь с молниями (~65% времени); summer — иногда дождь с молниями (одна полоса ~35%);
autumn — летят пожелтевшие листья всегда + частый дождь (~60%), без молний; winter — иногда снег (полосы ~50%),
снег не копится внизу (уходит за край), гирлянды на ветках мерцают (точки из make_bg: bg.info["garland"]).
back(im, t) — рисует слой погоды; flash(t) — альфа вспышки молнии (белый оверлей поверх всего кадра);
events() — звуки для audio9d: rain (p = длительность), thunder."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1920, 1080
RAIN = {"spring": (0.65, True), "summer": (0.35, True), "autumn": (0.6, False)}


def _episodes(rg, dur, share, n=None):
    """Полосы (t0, t1), покрывающие ~share длительности, с паузами; первая начинается не раньше 2 с."""
    n = n or max(1, int(round(share * dur / 9)))
    L = share * dur / n; gap = (dur - 2 - share * dur) / (n + 1); out = []; t = 2 + gap * rg.uniform(0.3, 1.0)
    for _ in range(n):
        out.append((t, min(dur, t + L * rg.uniform(0.85, 1.15)))); t = out[-1][1] + gap * rg.uniform(0.6, 1.4)
    return out


class Weather:
    def __init__(self, season, dur, garland=(), seed=3, rain=None):
        """rain — доля дождя из фона механики (bg_looks): 0 — сухо, None — по сезону."""
        self.s = season; rg = np.random.default_rng(seed); self.garland = list(garland); self.dur = dur
        self.rain, self.bolts, self.snow = [], [], []
        if season in RAIN and rain != 0:
            share, light = RAIN[season]; share = share if rain is None else rain
            self.rain = _episodes(rg, dur, share, 1 if season == "summer" else None)
            if light:
                for t0, t1 in self.rain:
                    t = t0 + rg.uniform(1.5, 3.0)
                    while t < t1 - 1:
                        self.bolts.append((t, self._bolt(rg))); t += rg.uniform(3.5, 7.0)
        if season == "winter": self.snow = _episodes(rg, dur, 0.5)
        n = 260; self.rx, self.ry, self.rv, self.rl = rg.uniform(-200, W + 200, n), rg.uniform(0, H, n), rg.uniform(1500, 2100, n), rg.uniform(26, 48, n)
        m = 170; self.sx, self.sy, self.sv, self.sr, self.sp = rg.uniform(0, W, m), rg.uniform(0, H, m), rg.uniform(50, 120, m), rg.choice([1.6, 2.4, 3.4], m), rg.uniform(0, 6.3, m)
        k = 34; self.lx, self.ly, self.lv, self.lr, self.lw = rg.uniform(0, W, k), rg.uniform(0, H, k), rg.uniform(70, 140, k), rg.uniform(0, 360, k), rg.uniform(-140, 140, k)
        self.lsz = rg.choice([0, 1, 2], k); self.leaf = [self._leaf(r, c) for r, c in ((18, (238, 196, 60)), (23, (242, 160, 50)), (28, (226, 120, 44)))]

    @staticmethod
    def _bolt(rg):
        x = rg.uniform(1080, 1320) if rg.random() < 0.5 else rg.uniform(120, 460); pts = [(x, -10)]; y = -10   # мимо героя справа
        while y < rg.uniform(380, 640):
            y += rg.uniform(30, 60); x += rg.uniform(-40, 40); pts.append((x, y))
        br = pts[len(pts) // 2]; branch = [br, (br[0] + rg.uniform(40, 90) * rg.choice([-1, 1]), br[1] + rg.uniform(60, 120))]
        return pts, branch

    @staticmethod
    def _leaf(r, col):
        S = 4; im = Image.new("RGBA", (r * 2 * S, r * 2 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r * S
        pts = []                                                               # кленовый лист: 5 лопастей с зубцами
        for k in range(40):
            a = -math.pi / 2 + k * 2 * math.pi / 40; lobe = abs(math.cos(2.5 * (a + math.pi / 2)))
            rr = r * S * (0.42 + 0.5 * lobe ** 0.6) * (0.55 if math.sin(a) > 0.75 else 1) * (1.06 if k % 2 else 0.94)
            pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
        d.polygon(pts, fill=col + (240,)); dk = tuple(int(v * .7) for v in col) + (255,)
        for k in range(5): a = -math.pi / 2 + k * 2 * math.pi / 5; d.line([(c, c), (c + r * S * .8 * math.cos(a), c + r * S * .8 * math.sin(a))], fill=dk, width=S)
        d.line([(c, c), (c, c + r * S * .95)], fill=dk, width=S * 2)
        return im.resize((r * 2, r * 2), Image.LANCZOS)

    def _k(self, eps, t, fade=1.5):
        for t0, t1 in eps:
            if t0 <= t <= t1: return min(1.0, (t - t0) / fade, (t1 - t) / fade)
        return 0.0

    def back(self, im, t):
        lay = None
        kr = self._k(self.rain, t)
        if kr > 0:                                                             # косые струи, две глубины
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            n = int(len(self.rx) * kr)
            for i in range(n):
                y = (self.ry[i] + self.rv[i] * t) % (H + 100) - 50; x = (self.rx[i] + 0.22 * self.rv[i] * t) % (W + 400) - 200
                a = 70 if i % 3 else 120; L = self.rl[i]
                d.line([(x, y), (x - 0.22 * L, y - L)], fill=(200, 215, 255, int(a * kr)), width=1 if i % 3 else 2)
            im.alpha_composite(Image.new("RGBA", (W, H), (10, 14, 30, int(50 * kr))))   # пасмурно
        for tb, (pts, br) in self.bolts:                                       # молния вдали
            a = t - tb
            if 0 <= a < 0.28:
                if lay is None: lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                al = 1.0 if a < 0.06 or 0.12 < a < 0.16 else 0.35
                g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
                gd.line(pts, fill=(200, 200, 255, int(200 * al)), width=10); gd.line(br, fill=(200, 200, 255, int(150 * al)), width=6)
                lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
                d = ImageDraw.Draw(lay); d.line(pts, fill=(255, 255, 255, int(255 * al)), width=3); d.line(br, fill=(255, 255, 255, int(220 * al)), width=2)
        if self.s == "autumn":                                                 # жёлтые листья кружат
            if lay is None: lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for i in range(len(self.lx)):
                y = (self.ly[i] + self.lv[i] * t) % (H + 80) - 40; x = (self.lx[i] + self.lw[i] * math.sin(t * 0.9 + i) + 30 * t) % (W + 80) - 40
                s = self.leaf[self.lsz[i]].rotate(self.lr[i] + 120 * t * (1 if i % 2 else -1), resample=Image.BILINEAR, expand=True)
                lay.alpha_composite(s, (int(x - s.width / 2), int(y - s.height / 2)))
        ks = self._k(self.snow, t, 2.0)
        if ks > 0:                                                             # снег: падает и уходит за нижний край (не копится)
            if lay is None: lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            for i in range(int(len(self.sx) * ks)):
                y = (self.sy[i] + self.sv[i] * t) % (H + 40) - 20; x = (self.sx[i] + 26 * math.sin(t * 0.8 + self.sp[i])) % W; r = self.sr[i]
                d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 244, 255, 200))
        if self.garland:                                                       # гирлянды мерцают
            if lay is None: lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g); d = ImageDraw.Draw(lay)
            cols = [(255, 214, 120), (255, 150, 190), (150, 220, 255), (190, 255, 170)]
            for j, (x, y, c) in enumerate(self.garland):
                tw = 0.55 + 0.45 * math.sin(t * 2.2 + j * 1.7); col = cols[c]
                gd.ellipse((x - 18, y - 18, x + 18, y + 18), fill=col + (int(170 * tw),)); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=col + (int(255 * (0.6 + 0.4 * tw)),))
            lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)), (0, 0)) if False else im.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)))
        if lay is not None: im.alpha_composite(lay)

    def flash(self, t):
        for tb, _ in self.bolts:
            a = t - tb
            if 0 <= a < 0.28: return 0.16 if a < 0.06 or 0.12 < a < 0.16 else 0.05
        return 0.0

    def events(self):
        ev = [(t0, "rain", 0, 0.6, round(t1 - t0, 1)) for t0, t1 in self.rain]
        ev += [(tb + 0.25, "thunder", 0.6 if pts[0][0] > 960 else -0.6, 0.7, 1.0) for tb, (pts, _) in self.bolts]
        return ev
