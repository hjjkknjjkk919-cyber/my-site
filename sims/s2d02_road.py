"""s2d02 №5 — Свадебная дорога: липкий шар катится с весеннего холма (катамари). Сюжет: СВАДЬБА.
«Всё, чего он касается, ПРИЛИПАЕТ». Хук: пара падает на склон, сверху стоит розовый жемчужный шар → он оживает и катится на
них → пара прилипает ПЕРВОЙ и едет на шаре до конца (не теряются). По дороге — гости-моти (счётчик), цветы, подарки, бокалы,
стулья, кусты сакуры, фонари, торт, деревья, арка; шар растёт, камера отъезжает. На 500 гостей шар подбирает ЧАСОВНЮ →
останавливается; пара встречается на вершине шара: колокольчики, фата, поцелуй, конфетти → всё осыпается в люк.
Запуск: python3 s2d02_road.py render [out.mp4] [fps] [t_from]  |  python3 s2d02_road.py probe"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import s2d02_base as B
from s2d02_base import BaseSim, sparkle, HS
from mochi_style import W, H, CX, CY, C, smooth, draw_heart, mochi

TH = math.radians(25); U = np.array([math.cos(TH), math.sin(TH)]); NUP = np.array([math.sin(TH), -math.cos(TH)])   # склон вниз-вправо, нормаль вверх
BX, BY = 880.0, 470.0                                 # где на экране держим центр шара (камера едет за ним)
R0, R_END, SC0, VS = 44.0, 330.0, 1.2, 250.0          # радиус шара (мир), масштаб камеры, скорость по экрану, px/с
T_ROLL, TARGET, FIN_R, DT = 20.0, 500, 13, 1 / 180
S_HOOK = VS / SC0 * 0.75                              # сколько шар прокатился в хуке (разгон без рывка)
S_LAND = 150.0                                        # где пара стоит на склоне (мир, от старта шара)
PAL = [(142, 197, 255), (255, 226, 122), (198, 168, 255), (255, 179, 138), (127, 216, 176), (108, 140, 255)]   # гости: небо, масло, сирень, персик, мята, васильки
MEET = [BX, BY - 120.0]                               # точка встречи пары — заполняется на финале (вершина шара)
SPEC = dict(tag="#06", q=[["Can it pick up"], ["the ", ("CHAPEL?", True)]],
            rule=[["Everything it touches ", ("STICKS", True)], ["500 guests → the chapel"]],
            k=5, pal="spring", next_words=["CRYSTAL", "GEODE"], next_pal="spring", kiss=True, fin_r=FIN_R, wseed=7, meet=MEET, snd="bells", hook="tumble")
NO_GLASS = True


def R_at(t): return R0 * (R_END / R0) ** (min(1.0, max(0.0, t / T_ROLL)) ** 0.85)
def sc_of(R): return SC0 * (R0 / R) ** 0.55


def _kin():
    """Кинематика качения (детерминированная): t → s (путь по склону), R, масштаб, угол поворота φ."""
    ts = np.arange(0, T_ROLL + 8, DT); R = np.array([R_at(t) for t in ts]); sc = sc_of(R)
    v = VS / sc * np.clip(1 - (ts - T_ROLL) / 0.55, 0, 1) ** 2
    s = np.concatenate([[0.0], np.cumsum(v[:-1] * DT)]); ph = np.concatenate([[0.0], np.cumsum(v[:-1] / R[:-1] * DT)])
    return ts, R, sc, s, ph


KT, KR, KSC, KS, KPH = _kin()
def kin(t): i = int(min(len(KT) - 1, max(0, round(t / DT)))); return KS[i], KR[i], KSC[i], KPH[i]


PROPS = [("flower", 0.6, 9.0, 0.42, 0.55), ("gift", 3.0, 13.0, 1.1, 0.62), ("glass", 5.2, 12.0, 1.7, 0.72), ("bush", 6.0, 18.0, 1.5, 0.9),
         ("chair", 8.0, 17.0, 1.25, 0.85), ("lantern", 10.0, 19.0, 1.8, 1.15), ("tree", 12.6, 19.0, 2.1, 1.45)]
SINGLE = [("cake", 15.3, 1.15), ("arch", 18.4, 1.35), ("chapel", T_ROLL - 0.05, 1.7)]


def _items():
    """Раскладка дороги: пропсы по расписанию (размер ~ радиусу шара в момент встречи) и толпы гостей-моти —
    счётчик растёт ускоряясь (p^1.3), гости кучками лежат на склоне."""
    rng = np.random.default_rng(17); it = []
    def ahead(t, r): s, R, _, _ = kin(t); return s + 2.0 * math.sqrt(R * r) + R * 0.15
    for kind, t0, t1, st, f in PROPS:
        for t in np.arange(t0, t1, st):
            t = t + rng.uniform(-0.15, 0.15); hgt = f * R_at(t) * rng.uniform(0.9, 1.1); it.append([kind, ahead(t, hgt * 0.4), hgt, int(rng.integers(0, 3))])
    for kind, t, f in SINGLE:
        hgt = f * R_at(t); it.append([kind, ahead(t, hgt * 0.4), hgt, 0])
    s_ch = it[-1][1] - it[-1][2] * 0.3; bins = {}
    for k in range(TARGET - 2):                                            # гости: позиции по кривой счёта, кучками
        t = T_ROLL * 0.985 * ((k + 1) / (TARGET - 2)) ** (1 / 1.3); R = R_at(t); r = R / 11 * rng.uniform(0.85, 1.15)
        s = min(ahead(t, r) + rng.uniform(-R * 0.6, R * 0.6), s_ch - r * 2)
        for _ in range(60):
            b0, b1 = int((s - r * 0.8) // 4), int((s + r * 0.8) // 4); h0 = max([bins.get(b, 0.0) for b in range(b0, b1 + 1)])
            if h0 < 0.75 * R: break
            s -= r * 0.9
        for b in range(b0, b1 + 1): bins[b] = max(bins.get(b, 0.0), h0 + r * 1.55)
        it.append(["guest", s, r, int(rng.integers(0, len(PAL))), h0 + r])
    return it


ITEMS = _items()


class Sim(BaseSim):
    R = FIN_R; TARGET = TARGET; SCREEN = False; T_FULL_C = T_ROLL; PULL = 0.0
    def __init__(self):
        self.count = 2; super().__init__(seed=9); self.tk = 0.0; it = ITEMS
        self.kind = [x[0] for x in it] + ["pair", "pair"]
        self.si = np.array([x[1] for x in it] + [S_LAND - 22 / SC0, S_LAND + 22 / SC0])
        self.sz = np.array([x[2] for x in it] + [FIN_R / SC0, FIN_R / SC0]); self.var = [x[3] for x in it] + [0, 1]
        hc = [x[4] if x[0] == "guest" else x[2] * 0.5 for x in it] + [FIN_R / SC0, FIN_R / SC0]
        self.hc = np.array(hc, float)                                     # высота центра над склоном (гость — по нормали, пропс — вертикально)
        self.is_guest = np.array([k == "guest" for k in self.kind]); self.picked = np.zeros(len(self.kind), bool)
        self.order = np.argsort(self.si); self.ptr = 0; self.stuck = []        # (индекс, d, угол, φ при подборе)
        self.i_pair = (len(self.kind) - 2, len(self.kind) - 1); self.i_chapel = len(it) - (TARGET - 2) - 1
        self.cs, self.cR, self.csc, self.cph = kin(0.0); self.t_chapel = None; self._sync_pair()
    @property
    def n(self): return self.count
    def fill(self): return 0.0
    def item_world(self, j):
        base = self.si[j] * U
        if self.kind[j] in ("guest", "pair"): return base + NUP * self.hc[j]
        return base + np.array([0.0, -self.hc[j]])
    def ball_world(self): return self.cs * U + NUP * self.cR
    def to_screen(self, p): return np.array([BX, BY]) + (np.asarray(p) - self.ball_world()) * self.csc
    def stuck_pos(self, j, d, a):
        return self.ball_world() + d * np.array([math.cos(a + self.cph), math.sin(a + self.cph)])
    def _sync_pair(self):
        for q, j in enumerate(self.i_pair):
            st = [x for x in self.stuck if x[0] == j]
            if st: _, d, a, _ = st[0]; p = self.stuck_pos(j, self.cR + FIN_R / self.csc * 0.55, a)
            else: p = self.item_world(j)
            self.w.p[q] = self.to_screen(p)
    def step(self, dt):
        self.tk += dt; self.cs, self.cR, self.csc, self.cph = kin(self.tk); Cw = self.ball_world(); new = []
        while self.ptr < len(self.order):                                 # окно кандидатов впереди шара
            j = self.order[self.ptr]
            if self.si[j] > self.cs + self.cR * 2.2 + self.sz[j]: break
            self.ptr += 1; new.append(j)
        self.pending = getattr(self, "pending", []) + new; keep = []; got = []
        for j in self.pending:
            Q = self.item_world(j); r = self.sz[j] * (0.5 if self.kind[j] not in ("guest", "pair") else 1.0)
            if np.linalg.norm(Q - Cw) < self.cR + r * 0.7 or self.si[j] < self.cs: got.append(j)
            else: keep.append(j)
        self.pending = keep
        for j in got:
            Q = self.item_world(j); rel = Q - Cw; a = math.atan2(rel[1], rel[0]) - self.cph
            r = self.sz[j] * (0.5 if self.kind[j] not in ("guest", "pair") else 1.0)
            self.stuck.append((j, self.cR + r * 0.35, a, self.cph)); self.picked[j] = True
        if got:
            g = int(self.is_guest[got].sum()); x = float((BX - CX) / (W / 2))
            self.count = min(TARGET - 1, self.count + g) if self.t_chapel is None else TARGET
            if g: self.ev9.append((self.vt, "stick", x, 0.15, min(1.0, g / 10)))
            for j in got:
                k = self.kind[j]
                if k == "chapel": self.t_chapel = self.vt; self.count = TARGET; self.ev9.append((self.vt, "chapel", x, 0.1, 1.0))
                elif k not in ("guest", "pair"): self.ev9.append((self.vt, "prop_big" if self.sz[j] > self.cR else "prop", x, 0.15, 0.5))
                elif k == "pair": self.ev9.append((self.vt, "pairstick", x, 0.1, 1.0))
        self._sync_pair()
    def on_done(self):
        MEET[0], MEET[1] = BX, BY - self.cR * self.csc - FIN_R * 1.6


# ---------------- графика ----------------
@lru_cache(maxsize=4096)
def guest_spr(r, ci):
    """Гость-моти: мягкий шарик палитры + глазки и румянец (с r ≥ 5)."""
    im = mochi(r, ci, tuple(tuple(c) for c in PAL)).copy()
    if r >= 5:
        d = ImageDraw.Draw(im); c = im.width / 2; e = max(1.0, r * 0.13)
        for sg in (-1, 1):
            x, y = c + sg * r * 0.36, c - r * 0.05; d.ellipse((x - e, y - e * 1.2, x + e, y + e * 1.2), fill=(70, 40, 60))
            if r >= 8: d.ellipse((x + sg * r * 0.12 - e, y + r * 0.22, x + sg * r * 0.12 + e * 1.4, y + r * 0.3), fill=(255, 150, 170, 150))
    return im


def _sup(w, h): K = 3; return K, Image.new("RGBA", (int(w * K), int(h * K)), (0, 0, 0, 0))


@lru_cache(maxsize=2048)
def prop_spr(kind, hp, var):
    """Пропс высотой hp px (низ по центру = точка опоры). Рисуется с 3× запасом и сглаживается."""
    hp = max(6, int(hp)); wr = {"flower": 0.5, "gift": 0.9, "glass": 0.45, "bush": 1.5, "chair": 0.62, "lantern": 0.55, "tree": 0.9, "cake": 0.95, "arch": 1.0, "chapel": 0.85}[kind]
    K, im = _sup(hp * wr + 8, hp + 8); d = ImageDraw.Draw(im); w_, h_ = im.size; cx, by = w_ / 2, h_ - 4 * K; S = hp * K
    pinks = [(255, 182, 206), (214, 184, 240), (255, 230, 240)][var]
    if kind == "flower":
        d.line([(cx, by), (cx, by - S * 0.6)], fill=(96, 170, 100), width=max(1, int(S * 0.07)))
        d.ellipse((cx - S * 0.22, by - S * 0.42, cx, by - S * 0.3), fill=(110, 186, 110)); d.ellipse((cx, by - S * 0.36, cx + S * 0.22, by - S * 0.24), fill=(110, 186, 110))
        col = [(255, 140, 180), (255, 250, 245), (200, 160, 240)][var]
        for q in range(5):
            a = q * 1.2566 - 1.57; px, py = cx + math.cos(a) * S * 0.13, by - S * 0.78 + math.sin(a) * S * 0.13; rr = S * 0.13
            d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=col)
        d.ellipse((cx - S * 0.07, by - S * 0.85, cx + S * 0.07, by - S * 0.71), fill=(255, 214, 120))
    elif kind == "gift":
        col = [(255, 160, 190), (190, 170, 240), (150, 220, 200)][var]; x0, x1 = cx - S * 0.42, cx + S * 0.42
        d.rounded_rectangle((x0, by - S * 0.72, x1, by), S * 0.05, fill=col); d.rectangle((x0 - S * 0.04, by - S * 0.8, x1 + S * 0.04, by - S * 0.66), fill=tuple(min(255, c + 25) for c in col))
        d.rectangle((cx - S * 0.07, by - S * 0.8, cx + S * 0.07, by), fill=(255, 248, 236))
        for sg in (-1, 1): d.ellipse((cx + sg * S * 0.2 - S * 0.14, by - S * 1.0, cx + sg * S * 0.2 + S * 0.14, by - S * 0.8), outline=(255, 248, 236), width=int(S * 0.06))
    elif kind == "glass":
        d.polygon([(cx - S * 0.18, by - S), (cx + S * 0.18, by - S), (cx + S * 0.1, by - S * 0.5), (cx - S * 0.1, by - S * 0.5)], fill=(255, 226, 150, 230))
        d.line([(cx - S * 0.18, by - S), (cx - S * 0.1, by - S * 0.5), (cx + S * 0.1, by - S * 0.5), (cx + S * 0.18, by - S)], fill=(255, 255, 255), width=int(S * 0.03))
        d.line([(cx, by - S * 0.5), (cx, by - S * 0.06)], fill=(255, 255, 255), width=int(S * 0.04)); d.ellipse((cx - S * 0.16, by - S * 0.08, cx + S * 0.16, by), fill=(255, 255, 255))
        for q in range(3): d.ellipse((cx - S * 0.05 + q * S * 0.04, by - S * (0.65 + q * 0.09), cx - S * 0.02 + q * S * 0.04, by - S * (0.62 + q * 0.09)), fill=(255, 255, 255))
    elif kind == "bush":
        d.ellipse((cx - S * 0.7, by - S * 0.35, cx + S * 0.7, by + S * 0.02), fill=(80, 140, 100))
        for q, (dx, dy, rr) in enumerate(((-0.45, -0.35, 0.32), (0.4, -0.38, 0.33), (0, -0.6, 0.38), (-0.2, -0.3, 0.3), (0.2, -0.28, 0.3))):
            c_ = [(255, 182, 206), (255, 206, 222), (246, 160, 190)][(q + var) % 3]
            d.ellipse((cx + (dx - rr) * S, by + (dy - rr) * S, cx + (dx + rr) * S, by + (dy + rr) * S), fill=c_)
        for q in range(6): x, y = cx + (q - 2.5) * S * 0.2, by - S * (0.5 + 0.2 * math.sin(q * 2.3)); d.ellipse((x - S * 0.04, y - S * 0.04, x + S * 0.04, y + S * 0.04), fill=(255, 250, 250))
    elif kind == "chair":
        wd = int(S * 0.045); col = (252, 248, 244); d.line([(cx - S * 0.25, by), (cx - S * 0.22, by - S * 0.48)], fill=col, width=wd); d.line([(cx + S * 0.25, by), (cx + S * 0.22, by - S * 0.48)], fill=col, width=wd)
        d.rectangle((cx - S * 0.28, by - S * 0.52, cx + S * 0.28, by - S * 0.45), fill=col); d.line([(cx - S * 0.25, by - S * 0.5), (cx - S * 0.25, by - S)], fill=col, width=wd); d.line([(cx + S * 0.25, by - S * 0.5), (cx + S * 0.25, by - S)], fill=col, width=wd)
        for q in range(3): y = by - S * (0.65 + q * 0.12); d.line([(cx - S * 0.25, y), (cx + S * 0.25, y)], fill=col, width=max(1, wd // 2))
        d.ellipse((cx - S * 0.12, by - S * 0.92, cx, by - S * 0.82), fill=pinks); d.ellipse((cx, by - S * 0.92, cx + S * 0.12, by - S * 0.82), fill=pinks)
    elif kind == "lantern":
        d.line([(cx - S * 0.1, by), (cx - S * 0.1, by - S)], fill=(70, 50, 60), width=int(S * 0.05)); d.line([(cx - S * 0.1, by - S * 0.98), (cx + S * 0.12, by - S * 0.98)], fill=(70, 50, 60), width=int(S * 0.04))
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((cx + S * 0.12 - S * 0.3, by - S * 0.78 - S * 0.3, cx + S * 0.12 + S * 0.3, by - S * 0.78 + S * 0.3), fill=(255, 200, 140, 150))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(S * 0.08))); d = ImageDraw.Draw(im)
        d.ellipse((cx + S * 0.12 - S * 0.16, by - S * 0.92, cx + S * 0.12 + S * 0.16, by - S * 0.62), fill=(255, 150, 160)); d.line([(cx + S * 0.12, by - S * 0.98), (cx + S * 0.12, by - S * 0.92)], fill=(70, 50, 60), width=int(S * 0.02))
        for q in range(3): y = by - S * (0.86 - q * 0.07); d.line([(cx + S * 0.0, y), (cx + S * 0.24, y)], fill=(230, 110, 130), width=max(1, int(S * 0.012)))
    elif kind == "tree":
        d.polygon([(cx - S * 0.07, by), (cx + S * 0.07, by), (cx + S * 0.04, by - S * 0.5), (cx + S * 0.12, by - S * 0.62), (cx - S * 0.02, by - S * 0.55), (cx - S * 0.05, by - S * 0.5)], fill=(120, 80, 80))
        for q, (dx, dy, rr) in enumerate(((-0.25, -0.62, 0.24), (0.22, -0.66, 0.25), (0, -0.82, 0.27), (-0.1, -0.58, 0.2), (0.12, -0.55, 0.2), (0.32, -0.8, 0.17), (-0.3, -0.82, 0.18))):
            c_ = [(255, 186, 210), (255, 210, 226), (244, 160, 192)][(q + var) % 3]
            d.ellipse((cx + (dx - rr) * S, by + (dy - rr) * S, cx + (dx + rr) * S, by + (dy + rr) * S), fill=c_)
    elif kind == "cake":
        for q, (wf, y0, y1) in enumerate(((0.46, 0.0, 0.34), (0.34, 0.34, 0.62), (0.22, 0.62, 0.86))):
            d.rounded_rectangle((cx - S * wf, by - S * y1, cx + S * wf, by - S * y0), S * 0.04, fill=(255, 248, 244)); d.rectangle((cx - S * wf, by - S * y1, cx + S * wf, by - S * (y1 - 0.05)), fill=(255, 196, 214))
            for k in range(5): x = cx - S * wf + (k + 0.5) * 2 * S * wf / 5; d.ellipse((x - S * 0.035, by - S * (y1 - 0.02), x + S * 0.035, by - S * (y1 - 0.09)), fill=(255, 196, 214))
        for k in range(3): x = cx + (k - 1) * S * 0.28; d.ellipse((x - S * 0.05, by - S * 0.42, x + S * 0.05, by - S * 0.32), fill=(240, 60, 90))
        draw_heart(d, cx, by - S * 0.94, S * 0.07, 255)
    elif kind == "arch":
        wd = int(S * 0.09); col = (252, 248, 242); R_ = S * 0.42
        for sg in (-1, 1): d.line([(cx + sg * R_, by), (cx + sg * R_, by - S * 0.58)], fill=col, width=wd)
        d.arc((cx - R_, by - S * 0.58 - R_, cx + R_, by - S * 0.58 + R_), 180, 360, fill=col, width=wd)
        rng = np.random.default_rng(3)
        for a_ in np.linspace(math.pi, 2 * math.pi, 11):
            x, y = cx + R_ * math.cos(a_), by - S * 0.58 + R_ * math.sin(a_); rr = S * rng.uniform(0.05, 0.07); c_ = [(255, 186, 206), (255, 250, 244), (246, 150, 186)][int(rng.integers(0, 3))]
            d.ellipse((x - rr * 1.6, y - rr * 0.7, x + rr * 1.6, y + rr * 0.7), fill=(110, 170, 110)); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c_)
    elif kind == "chapel":
        x0, x1 = cx - S * 0.36, cx + S * 0.36
        d.rectangle((x0, by - S * 0.5, x1, by), fill=(252, 246, 242)); d.polygon([(x0 - S * 0.05, by - S * 0.5), (cx, by - S * 0.78), (x1 + S * 0.05, by - S * 0.5)], fill=(246, 150, 180))
        d.rectangle((cx - S * 0.1, by - S * 0.92, cx + S * 0.1, by - S * 0.68), fill=(252, 246, 242)); d.polygon([(cx - S * 0.13, by - S * 0.92), (cx, by - S * 1.0 - S * 0.06), (cx + S * 0.13, by - S * 0.92)], fill=(246, 150, 180))
        d.pieslice((cx - S * 0.06, by - S * 0.9, cx + S * 0.06, by - S * 0.76), 180, 360, fill=(255, 214, 120)); d.rectangle((cx - S * 0.06, by - S * 0.83, cx + S * 0.06, by - S * 0.8), fill=(236, 180, 90))
        d.rounded_rectangle((cx - S * 0.09, by - S * 0.3, cx + S * 0.09, by), S * 0.09, fill=(170, 110, 90)); draw_heart(d, cx, by - S * 0.42, S * 0.06, 255)
        for sg in (-1, 1): d.rounded_rectangle((cx + sg * S * 0.24 - S * 0.05, by - S * 0.38, cx + sg * S * 0.24 + S * 0.05, by - S * 0.22), S * 0.05, fill=(190, 220, 250))
        d.line([(x0, by - S * 0.5), (x1, by - S * 0.5)], fill=(230, 214, 220), width=int(S * 0.02)); draw_heart(d, cx, by - S * 1.1, S * 0.05, 255)
    return im.resize((max(1, w_ // K), max(1, h_ // K)), Image.LANCZOS)


@lru_cache(maxsize=512)
def core_spr(rp, q):
    """Ядро шара — розовый жемчуг: объём, блик, ободок. q — фаза узора-сердечек (квантуется)."""
    n = 2 * rp + 6; c = n / 2; yy, xx = np.mgrid[0:n, 0:n].astype(float) + 0.5; nx, ny = (xx - c) / rp, (yy - c) / rp; dd = np.hypot(nx, ny)
    sh = np.clip(0.62 + 0.38 * (-nx * 0.5 - ny * 0.75) / 1.0, 0.25, 1.0); col = np.array([246, 176, 214.0]); col2 = np.array([196, 150, 236.0])
    k = np.clip(dd, 0, 1)[..., None]; rgb = (col * (1 - k * 0.5) + col2 * k * 0.5) * sh[..., None] + 120 * np.clip(1 - np.hypot(nx + 0.35, ny + 0.4) / 0.35, 0, 1)[..., None] ** 2
    a = np.clip((1 - dd) * rp * 1.2, 0, 1); arr = np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8); im = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    for j in range(5):
        an = q / 32 * 2 * math.pi + j * 1.2566; x, y = c + math.cos(an) * rp * 0.55, c + math.sin(an) * rp * 0.55; draw_heart(d, x, y, rp * 0.1, 70)
    return im


def _rot(spr, deg):
    deg = round(deg / 3) * 3
    return spr if deg % 360 == 0 else spr.rotate(deg, resample=Image.BICUBIC, expand=True)


def _fall(sim, x, y):
    """Люк: всё на шаре осыпается вниз (центр раньше), как шары в других механиках."""
    if sim.t_done is None: return y
    u = sim.vt - sim.t_done - B.HOLD
    if u <= 0: return y
    dl = 0.45 * abs(x - CX) / (W / 2) + 0.12 * (1 - y / H); tt = max(0.0, u - dl); return y + 0.5 * 2100 * tt * tt


def draw_world(im, sim, alpha, hook_hv=None):
    """Холм, дорога с гостями и пропсами, шар с прилипшим. В хуке камера стоит, шар скатывается к паре."""
    if hook_hv is not None:
        k = max(0.0, hook_hv - 1.3) * HS; s_b = -S_HOOK + S_HOOK * (k / 1.5) ** 2 if k < 1.5 else 0.0
        s_b += 0.0 if hook_hv < 1.3 else 3 * math.sin((hook_hv - 1.3) * 30) * math.exp(-(hook_hv - 1.3) * 8)
        cam = NUP * R0; sc = SC0; bw = s_b * U + NUP * R0; ph = s_b / R0; Rb = R0; stuck = []; picked = None; s_cam = 0.0
    else:
        cam = sim.ball_world(); sc = sim.csc; bw = cam; ph = sim.cph; Rb = sim.cR; stuck = sim.stuck; picked = sim.picked; s_cam = sim.cs
    def scr(p): return np.array([BX, BY]) + (np.asarray(p) - cam) * sc
    o = scr(np.zeros(2)); tn = math.tan(TH); y_at = lambda x: o[1] + (x - o[0]) * tn
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)       # холм: полосы глубины + трава + пыльца
    for q, (dep, col) in enumerate(((0, (96, 170, 120)), (26, (82, 156, 112)), (90, (70, 138, 104)), (210, (58, 120, 96)), (380, (46, 100, 86)))):
        dd = dep / math.cos(TH); d.polygon([(-10, y_at(-10) + dd), (W + 10, y_at(W + 10) + dd), (W + 10, H + 10), (-10, H + 10)], fill=col + (255,))
    d.line([(-10, y_at(-10) + 3), (W + 10, y_at(W + 10) + 3)], fill=(150, 214, 150, 255), width=6)   # светлая кромка травы
    st0 = 18.0; s_lo = (( -10 - o[0]) / sc / U[0]); s_hi = ((W + 10 - o[0]) / sc / U[0])
    for s_ in np.arange(math.floor(s_lo / st0) * st0, s_hi, st0):
        p = scr(s_ * U); h_ = (6 + 5 * ((s_ * 0.37) % 1)) * max(0.6, sc)
        d.polygon([(p[0] - 3, p[1] + 1), (p[0] + 1 + 2 * math.sin(s_), p[1] - h_), (p[0] + 3, p[1] + 1)], fill=(140, 206, 140, 255))
    for s_ in np.arange(math.floor(s_lo / 37) * 37, s_hi, 37.0):
        hsh = (s_ * 12.9898) % 1.0; p = scr(s_ * U) + np.array([0, (40 + 500 * hsh) * sc]); r_ = 1.5 + 1.5 * ((s_ * 7.1) % 1)
        d.ellipse((p[0] - r_, p[1] - r_, p[0] + r_, p[1] + r_), fill=(220, 250, 210, 120))
    if alpha < 1: g.putalpha(g.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(g)
    if sim is not None and hook_hv is None: idx = [j for j in range(len(sim.kind) - 2) if not picked[j]]
    else: idx = list(range(len(ITEMS)))
    xs_lo, xs_hi = -220, W + 220; props, guests = [], []
    for j in idx:                                                         # дорога (неподобранное)
        sj = ITEMS[j][1]; px = o[0] + sj * U[0] * sc
        if px < xs_lo or px > xs_hi: continue
        (guests if ITEMS[j][0] == "guest" else props).append(j)
    for j in props:
        kind, sj, hgt, var = ITEMS[j][:4]; spr = prop_spr(kind, int(hgt * sc), var); p = scr(sj * U)
        L = spr if alpha >= 1 else _alpha(spr, alpha); im.alpha_composite(L, (int(p[0] - spr.width / 2), int(p[1] - spr.height + 4)))
    for j in guests:
        _, sj, r, ci, hc = ITEMS[j]; spr = guest_spr(max(2, int(round(r * sc))), ci); p = scr(sj * U + NUP * hc)
        L = spr if alpha >= 1 else _alpha(spr, alpha); im.alpha_composite(L, (int(p[0] - spr.width / 2), int(p[1] - spr.height / 2)))
    bc = scr(bw); rp = max(4, int(round(Rb * sc)))                        # шар
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((bc[0] - rp * 0.9, bc[1] + rp * 0.7, bc[0] + rp * 1.1, bc[1] + rp * 1.15), fill=(10, 30, 20, int(90 * alpha)))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    cy_ = _fall(sim, bc[0], bc[1]) if sim is not None and hook_hv is None else bc[1]
    cs = core_spr(rp, int(ph / (2 * math.pi) * 32) % 32); im.alpha_composite(cs, (int(bc[0] - cs.width / 2), int(cy_ - cs.height / 2)))
    for j, dj, a, ph0 in stuck:                                           # прилипшее: крутится с шаром, старое тонет под новым
        kind = sim.kind[j]
        if kind == "pair": continue
        r = sim.sz[j] * (0.5 if kind != "guest" else 1.0)
        if dj < Rb - r * 0.7: continue
        q = bw + dj * np.array([math.cos(a + ph), math.sin(a + ph)]); p = scr(q); y = _fall(sim, p[0], p[1])
        if y > H + 200: continue
        if kind == "guest": spr = guest_spr(max(2, int(round(sim.sz[j] * sc))), ITEMS[j][3]); spr = _rot(spr, -math.degrees(ph - ph0)); im.alpha_composite(spr, (int(p[0] - spr.width / 2), int(y - spr.height / 2)))
        else:
            spr = prop_spr(kind, int(sim.sz[j] * sc), ITEMS[j][3]); spr = _rot(spr, -math.degrees(ph - ph0)); im.alpha_composite(spr, (int(p[0] - spr.width / 2), int(y - spr.height / 2)))


def _alpha(spr, a): L = spr.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v * a))); return L


def draw_under(im, sim, alpha):
    if sim.tk <= 0: return                                                # в хуке мир рисует draw_tool (камера стоит)
    draw_world(im, sim, alpha)


def draw_tool(im, sim, alpha, hook_hv):
    if hook_hv is not None: draw_world(im, sim, 1.0, hook_hv)


def _land():
    p = np.array([BX, BY]) + (S_LAND * U - NUP * R0) * SC0; return (float(p[0]), float(p[1]), TH)


LAND = _land()
HOOK_C = (962.0, 500.0); CAM_AXIS = 0.08             # в кадре и шар на склоне, и пара (она чуть правее центра)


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
    """Свадьба на вершине шара: над парой качаются два золотых колокольчика, фата, лепестки-конфетти, сердечки."""
    fa = 1 - smooth((h - B.HOLD) / 0.35); d = ImageDraw.Draw(im, "RGBA")
    if fin.meet is not None and fa > 0:
        M = fin.meet[2]
        for sg in (-1, 1):
            sw = 0.5 * math.sin(h * 9) * math.exp(-h * 1.5) * sg; bx, by = M[0] + sg * 30, M[1] - 70
            ex, ey = bx + math.sin(sw) * 18, by + math.cos(sw) * 18; a = int(255 * fa * smooth(h / 0.3))
            d.line([(bx, by), (ex, ey)], fill=(200, 160, 90, a), width=2)
            d.pieslice((ex - 11, ey - 12, ex + 11, ey + 12), 180, 360, fill=(255, 214, 120, a)); d.rectangle((ex - 11, ey - 1, ex + 11, ey + 3), fill=(236, 180, 90, a))
            d.ellipse((ex - 3, ey + 2, ex + 3, ey + 8), fill=(200, 140, 70, a))
        d.line([(M[0] - 30, M[1] - 70), (M[0] + 30, M[1] - 70)], fill=(255, 200, 220, int(200 * fa * smooth(h / 0.3))), width=3)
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


HOOK_EVENTS = [(0.05, "fall", -0.1, 0.4, 1.0), (0.3, "fall", 0.1, 0.4, 0.8), (0.62, "thump", -0.1, 0.2, 0.5), (0.62, "pop", -0.1, 0.1, 0.8),
               (0.84, "thump", 0.1, 0.2, 0.5), (0.84, "bubble", 0.1, 0.1, 0.8), (1.02, "tynk", -0.2, 0.15, 1), (1.1, "tynk", 0.2, 0.15, 2),
               (1.12, "bubble", 0, 0.3, 0.5), (1.3, "thump", -0.2, 0.2, 0.8), (1.35, "whoosh", -0.2, 0.2, 0.6), (1.62, "whoosh", -0.3, 0.2, 0.7), (2.2, "chime", 0, 0.3, 0.6)]


def story_events(th0):
    return [(th0 + 0.2, "chime", 0, 0.2, 1.0), (th0 + 0.35, "chime", 0.3, 0.2, 0.8), (th0 + 0.5, "chime", -0.3, 0.2, 0.7),
            (th0 + 1.45, "furin", 0, 0.2, 0.9), (th0 + 1.5, "tynk", -0.2, 0.1, 3), (th0 + 1.6, "tynk", 0.2, 0.1, 5)]


def sound(kind, t, x, z, p):
    if kind == "stick": return [(t, "pop", x, z, 0.3 + 0.5 * p), (t + 0.01, "tynk", x, z, int(1 + 4 * p))]
    if kind == "prop": return [(t, "thump", x, z, 0.5), (t + 0.02, "tynk", x, z, 3)]
    if kind == "prop_big": return [(t, "thump", x, z, 0.9), (t + 0.03, "chime", x, z, 0.5)]
    if kind == "pairstick": return [(t, "pop", x, z, 1.0), (t + 0.05, "chime", x, z, 0.7)]
    if kind == "chapel": return [(t, "boom", x, z, 0.8), (t + 0.05, "chime", x, z, 1.0), (t + 0.3, "chime", x, z, 0.8)]
    return [(t, kind, x, z, p)]


if __name__ == "__main__":
    import sys; B.main(sys.modules[__name__], "out/s2d02/m05_road.mp4")
