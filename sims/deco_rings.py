"""Ободки круга s2d02: у каждой механики свой (пожелание: «декорацию шара сделай везде разную»).
deco_ring(style, cx, cy, R, W, H, seed) -> RGBA-слой W×H; R — радиус середины ободка (как у лозы: R0 + 4).
Рисуем в 2× и уменьшаем — края гладкие. Все заливки непрозрачные (ImageDraw на RGBA заменяет пиксели, а не смешивает).
Стили (по отчёту критика — у каждой механики свой): sakura — лоза с сакурой (#1); iron — кованое железо с заклёпками (#2, пресс);
porcelain — фарфор сомэцукэ: белая глазурь и кобальтовые волны сэйгайха (#3, блендер); amethyst — гнездо из прутьев, мох и аметисты (#6);
daisy — ромашки и подсолнухи (#8, финал многоугольника); bamboo — бамбуковый обруч с алым шнуром (катана); про запас: shimenawa, wisteria, ivy. none — без ободка."""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from vine_ring import vine_ring, _poly_line

K = 2
DOWN = np.array([0.0, 1.0])


class _Cv:
    """Холст 2× вокруг круга. Радиусы и размеры в аргументах — в пикселях кадра (1×)."""
    def __init__(self, cx, cy, R, pad=120):
        self.cx, self.cy, self.R = cx, cy, R
        self.x0, self.y0 = int(cx - R - pad), int(cy - R - pad); self.S = int(2 * (R + pad))
        self.big = Image.new("RGBA", (self.S * K, self.S * K), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.big)
        self.c = self.S * K / 2

    def xy(self, r, t): return (self.c + r * K * math.cos(t), self.c + r * K * math.sin(t))

    def circle(self, r, w, col, wob=None):
        th = np.linspace(0, 2 * math.pi, 1441)
        _poly_line(self.d, [self.xy(r + (wob(t) if wob else 0), t) for t in th], col, max(1, int(round(w * K))))

    def dot(self, x, y, s, col): self.d.ellipse((x - s * K, y - s * K, x + s * K, y + s * K), fill=col)

    def finish(self, W, H, glow, ga, gw=22, gb=16):
        small = self.big.resize((self.S, self.S), Image.LANCZOS)
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse((self.cx - self.R, self.cy - self.R, self.cx + self.R, self.cy + self.R), outline=glow + (ga,), width=gw)
        out.alpha_composite(g.filter(ImageFilter.GaussianBlur(gb))); out.alpha_composite(small, (self.x0, self.y0))
        return out


def _leaf(d, bx, by, a, L, Wd, col, vein=None, pw=0.8):
    """Лист-лодочка в координатах холста 2× (L, Wd — уже в 2×)."""
    dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx; us = np.linspace(0, 1, 14)
    side = lambda s_: [(bx + dx * L * u + s_ * nx * Wd * math.sin(math.pi * u) ** pw, by + dy * L * u + s_ * ny * Wd * math.sin(math.pi * u) ** pw) for u in us]
    d.polygon(side(1) + side(-1)[::-1], fill=col)
    if vein: d.line([(bx, by), (bx + dx * L * 0.85, by + dy * L * 0.85)], fill=vein, width=max(1, K))


def _twist_vine(cv, r, amp, n, col_f, col_b, wf=3.5, wb=2.5, ph=0.0):
    """Тонкая лоза спиралью вокруг основного стебля: передние куски светлее и толще."""
    for seg in range(n * 2):
        a0, a1 = seg * math.pi / n, (seg + 1) * math.pi / n; tt = np.linspace(a0, a1, 14)
        front = math.cos(n * (a0 + a1) / 2 + ph) > 0
        _poly_line(cv.d, [cv.xy(r + amp * math.sin(n * t + ph), t) for t in tt], col_f if front else col_b, int((wf if front else wb) * K))


# ---------------- #2 симэнава: соломенная верёвка + бумажные молнии-сидэ ----------------
def shimenawa(cv, rng):
    R = cv.R; r0 = R + 3; hw = 10.5
    RD, RM, RL, RH = (104, 74, 34), (190, 152, 84), (222, 190, 122), (246, 226, 168)
    cv.circle(r0 + 3, 2 * hw + 5, (8, 6, 2, 150))
    cv.circle(r0, 2 * hw + 2, RD)
    N = 128; da = 2 * math.pi / N; sl = 17.0 / r0                             # пряди под ~45°
    for i in range(N):
        a = i * da; us = np.linspace(0, 1, 8)
        inner = [cv.xy(r0 - hw + 2 * hw * u, a + sl * u) for u in us]
        outer = [cv.xy(r0 - hw + 2 * hw * u, a + sl * u + da * 0.84) for u in us[::-1]]
        cv.d.polygon(inner + outer, fill=RM)
        cv.d.line([cv.xy(r0 - hw * 0.7 + 1.4 * hw * u, a + sl * (0.15 + 0.7 * u) + da * 0.30) for u in np.linspace(0, 1, 6)], fill=RL, width=int(3 * K))
        cv.d.line([cv.xy(r0 - hw * 0.4 + 0.8 * hw * u, a + sl * (0.3 + 0.4 * u) + da * 0.22) for u in np.linspace(0, 1, 4)], fill=RH, width=int(1.2 * K))
    for _ in range(90):                                                    # торчащие соломинки
        t = rng.uniform(0, 2 * math.pi); s = rng.choice([-1, 1]); r1 = r0 + s * (hw + 1); L = rng.uniform(3, 7)
        cv.d.line([cv.xy(r1, t), cv.xy(r1 + s * L, t + rng.uniform(-0.01, 0.01))], fill=RL, width=K)
    for deg in (262, 270, 278):                                            # красно-белая обвязка наверху
        t = math.radians(deg); col = (200, 36, 48) if deg != 270 else (250, 246, 238)
        cv.d.line([cv.xy(r0 - hw - 2, t), cv.xy(r0 + hw + 2, t)], fill=col, width=int(5 * K))
    for deg in (205, 335):                                                 # кисти-фуса по бокам сверху
        t = math.radians(deg); ax, ay = cv.xy(r0 + hw, t); L1 = 34 * K
        cv.d.line([(ax, ay), (ax, ay + L1)], fill=(200, 36, 48), width=int(3 * K))
        cv.d.ellipse((ax - 6 * K, ay + L1 - 4 * K, ax + 6 * K, ay + L1 + 6 * K), fill=(232, 184, 76))
        cv.d.polygon([(ax - 5 * K, ay + L1 + 4 * K), (ax + 5 * K, ay + L1 + 4 * K), (ax + 9 * K, ay + L1 + 30 * K), (ax - 9 * K, ay + L1 + 30 * K)], fill=(206, 40, 52))
        for j in range(-3, 4): cv.d.line([(ax + j * 2.2 * K, ay + L1 + 8 * K), (ax + j * 2.9 * K, ay + L1 + 30 * K)], fill=(150, 20, 34), width=K)
    for deg in (22, 56, 90, 124, 158):                                     # сидэ: бумажные молнии висят вниз
        t = math.radians(deg); ax, ay = cv.xy(r0 + hw - 3, t)
        out = np.array([math.cos(t), math.sin(t)]); dv = out * 0.22 + DOWN * 0.78; dv /= np.linalg.norm(dv); nv = np.array([-dv[1], dv[0]])
        w_, h_ = 12 * K, 15 * K; P = lambda u, v: (ax + dv[0] * u + nv[0] * v, ay + dv[1] * u + nv[1] * v)
        cv.d.line([P(-6 * K, 0), P(4 * K, 0)], fill=(200, 196, 186), width=int(2 * K))
        for j in range(4):
            o = (-0.5 + 0.55 * (j % 2)) * w_; u0, u1 = j * h_, (j + 1) * h_ + K
            cv.d.polygon([P(u0, o), P(u0, o + w_), P(u1, o + w_), P(u1, o)], fill=(204, 204, 214))
            cv.d.polygon([P(u0 + K, o + K), P(u0 + K, o + w_ - K), P(u1 - K * 0.5, o + w_ - K), P(u1 - K * 0.5, o + K)], fill=(250, 249, 244))
            cv.d.polygon([P(u0 + K, o + w_ * 0.55), P(u0 + K, o + w_ - K), P(u1 - K * 0.5, o + w_ - K), P(u1 - K * 0.5, o + w_ * 0.55)], fill=(232, 232, 238))
    return (255, 204, 130), 48


# ---------------- #3 глициния: древесная лоза, перистые листья, свисающие кисти ----------------
def wisteria(cv, rng):
    R = cv.R; BD, BM, BL = (44, 28, 24), (86, 60, 46), (132, 98, 76)
    cv.circle(R + 3, 15, (6, 4, 8, 140)); cv.circle(R, 11, BD); cv.circle(R - 0.5, 7, BM); cv.circle(R - 2, 1.8, BL)
    _twist_vine(cv, R, 9, 17, BM, BD)
    for t0 in np.linspace(0, 2 * math.pi, 30, endpoint=False) + rng.uniform(0, 0.12, 30):     # перистые веточки листьев
        out = t0 + rng.uniform(-0.7, 0.7); bx, by = cv.xy(R + 2, t0); L = rng.uniform(26, 36) * K
        ex, ey = bx + math.cos(out) * L, by + math.sin(out) * L; cv.d.line([(bx, by), (ex, ey)], fill=(52, 96, 56), width=int(1.6 * K))
        for j in range(4):
            u = 0.25 + 0.22 * j; px, py = bx + (ex - bx) * u, by + (ey - by) * u
            for s_ in (1, -1):
                col = (84, 150, 88) if rng.random() < 0.6 else (64, 126, 74)
                _leaf(cv.d, px, py, out + s_ * 0.95, (9 - j) * K, 3.0 * K, col)
        _leaf(cv.d, ex, ey, out, 9 * K, 3.0 * K, (84, 150, 88))
    angs = np.linspace(0, 2 * math.pi, 19, endpoint=False) + rng.uniform(0, 0.15, 19)
    for t0 in sorted(angs, key=lambda t: -math.sin(t)):                     # кисти: сверху вниз, нижние поверх
        out = np.array([math.cos(t0), math.sin(t0)]); tg = np.array([-out[1], out[0]]) * rng.choice([-1, 1])
        p = np.array(cv.xy(R + 5, t0), float); dv = out + tg * 0.45; dv /= np.linalg.norm(dv)
        L = rng.uniform(62, 86); n = int(L / 3.2); path = []
        for i in range(n):
            path.append(p.copy()); dv = dv + DOWN * 0.11; dv /= np.linalg.norm(dv); p = p + dv * 3.2 * K
        for i in range(n - 1, -1, -1):                                     # от кончика к основанию: крупные цветки сверху
            s = i / (n - 1); rf = (6.4 - 4.2 * s) * K; x, y = path[i]
            for _ in range(2):
                jx, jy = rng.normal(0, 3.2 * (1 - s) + 0.8, 2) * K
                c0 = tuple(int(a + (b - a) * s ** 0.8) for a, b in zip((214, 176, 250), (116, 66, 184)))
                c1 = tuple(int(a + (b - a) * s ** 0.8) for a, b in zip((242, 226, 255), (150, 96, 214)))
                cv.d.ellipse((x + jx - rf, y + jy - rf * 0.85, x + jx + rf, y + jy + rf * 0.85), fill=c0)
                cv.d.ellipse((x + jx - rf * 0.62, y + jy - rf * 0.72, x + jx + rf * 0.42, y + jy + rf * 0.22), fill=c1)
    return (206, 166, 255), 58


# ---------------- #4 плющ и незабудки (под латунный венец шестерни) ----------------
def _ivy_leaf(d, bx, by, a, L, col, vein):
    pts = []
    for ph in np.linspace(-math.pi, math.pi, 61):
        rho = L * (0.55 + 0.45 * math.cos(ph)) * (0.62 + 0.38 * abs(math.cos(2.5 * ph)) ** 0.6)
        pts.append((bx + rho * math.cos(a + ph), by + rho * math.sin(a + ph)))
    d.polygon(pts, fill=col)
    for va in (0.0, 1.25, -1.25):
        rr = L * (0.9 if va == 0 else 0.55); d.line([(bx, by), (bx + rr * math.cos(a + va), by + rr * math.sin(a + va))], fill=vein, width=max(1, int(K * 0.8)))


def ivy(cv, rng):
    R = cv.R; VD, VM, VL = (24, 60, 36), (46, 100, 58), (96, 156, 96)
    cv.circle(R + 2, 10, (6, 12, 8, 130)); cv.circle(R, 7, VD); cv.circle(R, 4, VM); cv.circle(R - 1, 1.4, VL)
    cv.circle(R, 3, VM, wob=lambda t: 6 * math.sin(5 * t + 1) + 3 * math.sin(13 * t))
    for t0 in np.linspace(0, 2 * math.pi, 44, endpoint=False) + rng.uniform(0, 0.1, 44):
        a = t0 + rng.uniform(-1.0, 1.0); bx, by = cv.xy(R + rng.uniform(-1, 3), t0); pl = rng.uniform(4, 9) * K
        px, py = bx + math.cos(a) * pl, by + math.sin(a) * pl; cv.d.line([(bx, by), (px, py)], fill=VM, width=int(1.5 * K))
        col = [(36, 92, 54), (52, 118, 66), (70, 142, 80)][rng.integers(3)]
        _ivy_leaf(cv.d, px, py, a, rng.uniform(13, 20) * K, col, (120, 182, 120))
    for t0 in np.linspace(0, 2 * math.pi, 15, endpoint=False) + rng.uniform(0, 0.3, 15):    # кустики незабудок
        for _ in range(rng.integers(3, 6)):
            t = t0 + rng.uniform(-0.035, 0.035); fx, fy = cv.xy(R + rng.uniform(-4, 12), t); s = rng.uniform(4.2, 5.8) * K; rot = rng.uniform(0, 6.28)
            for j in range(5):
                q = rot + j * 2 * math.pi / 5; px, py = fx + math.cos(q) * s * 0.55, fy + math.sin(q) * s * 0.55
                cv.d.ellipse((px - s * 0.52, py - s * 0.52, px + s * 0.52, py + s * 0.52), fill=(84, 128, 226))
                cv.d.ellipse((px - s * 0.42, py - s * 0.46, px + s * 0.38, py + s * 0.34), fill=(140, 186, 255))
            cv.d.ellipse((fx - s * 0.34, fy - s * 0.34, fx + s * 0.34, fy + s * 0.34), fill=(252, 250, 236))
            cv.d.ellipse((fx - s * 0.2, fy - s * 0.2, fx + s * 0.2, fy + s * 0.2), fill=(255, 210, 80))
        bx, by = cv.xy(R + 10, t0 + 0.06); cv.dot(bx, by, 2.2, (236, 160, 206))
    return (150, 204, 255), 46


# ---------------- #6 мох и кристаллы аметиста (геода) ----------------
CRYST = {"amethyst": ((96, 52, 170), (146, 92, 218), (194, 156, 250), (236, 216, 255)),
         "teal":     ((34, 128, 140), (66, 186, 194), (140, 228, 230), (214, 252, 250)),
         "rose":     ((170, 70, 140), (218, 118, 186), (246, 170, 220), (255, 222, 240))}


def _crystal(d, bx, by, a, L, bw, pal):
    dk, md, lt, tp = pal; dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    P = lambda u, v: (bx + dx * u + nx * v, by + dy * u + ny * v)
    d.polygon([P(0, -bw / 2 - K), P(L * 0.72, -bw / 2 - K), P(L + K * 1.5, 0), P(L * 0.72, bw / 2 + K), P(0, bw / 2 + K)], fill=dk)
    d.polygon([P(0, 0), P(L * 0.72, 0), P(L * 0.72, bw / 2), P(0, bw / 2)], fill=md)
    d.polygon([P(0, -bw / 2), P(L * 0.72, -bw / 2), P(L * 0.72, 0), P(0, 0)], fill=lt)
    d.polygon([P(L * 0.72, 0), P(L, 0), P(L * 0.72, bw / 2)], fill=lt)
    d.polygon([P(L * 0.72, -bw / 2), P(L, 0), P(L * 0.72, 0)], fill=tp)
    d.line([P(L * 0.1, -bw * 0.28), P(L * 0.62, -bw * 0.28)], fill=tp, width=max(1, int(K * 1.2)))


def amethyst(cv, rng):
    R = cv.R
    cv.circle(R + 4, 19, (6, 8, 10, 150)); cv.circle(R + 1, 15, (22, 52, 36))
    for _ in range(150):                                                   # гнездо: прутья вдоль обода
        t0 = rng.uniform(0, 2 * math.pi); L = rng.uniform(0.06, 0.16); r1 = R + 1 + rng.uniform(-9, 9); dr = rng.uniform(-8, 8)
        col = [(123, 85, 53), (180, 138, 90), (96, 64, 42), (150, 110, 70)][rng.integers(4)]
        _poly_line(cv.d, [cv.xy(r1 + dr * u, t0 + L * u) for u in np.linspace(0, 1, 10)], col, int(rng.uniform(1.6, 3.2) * K))
    for t0 in np.linspace(0, 2 * math.pi, 18, endpoint=False) + rng.uniform(0, 0.15, 18):
        pal = CRYST[rng.choice(["amethyst"] * 6 + ["teal"] * 2 + ["rose"] * 2)]; m = rng.integers(3, 6)
        spread = np.sort(rng.uniform(-0.75, 0.75, m)); spread = spread[np.argsort(-np.abs(spread))]   # крайние — первыми (позади)
        for sp_ in spread:
            t = t0 + rng.uniform(-0.03, 0.03); bx, by = cv.xy(R + 2, t)
            L = (60 - 36 * abs(sp_)) * rng.uniform(0.75, 1.1) * K; bw = rng.uniform(10, 15) * K
            _crystal(cv.d, bx, by, t + sp_, L, bw, pal)
            if rng.random() < 0.35:                                        # искра на кончике
                ex, ey = bx + math.cos(t + sp_) * (L + 3 * K), by + math.sin(t + sp_) * (L + 3 * K); s = 4 * K
                cv.d.line([(ex - s, ey), (ex + s, ey)], fill=(255, 255, 255), width=K); cv.d.line([(ex, ey - s), (ex, ey + s)], fill=(255, 255, 255), width=K)
    for _ in range(1500):                                                  # пушистый мох поверх оснований
        t = rng.uniform(0, 2 * math.pi); r = R + 1 + rng.normal(0, 5.0); s = rng.uniform(1.3, 3.2)
        col = [(40, 92, 54), (58, 120, 66), (86, 150, 84), (32, 76, 46)][rng.integers(4)]
        x, y = cv.xy(r, t); cv.dot(x, y, s, col)
    for _ in range(60):                                                    # крошечные цветочки во мху
        t = rng.uniform(0, 2 * math.pi); x, y = cv.xy(R + rng.uniform(-3, 6), t); cv.dot(x, y, 1.6, (255, 236, 160))
    return (186, 136, 255), 62


# ---------------- #8 ромашки и подсолнухи (лето) ----------------
def _flower(d, fx, fy, s, n, rot, petal, petal_d, core, core_d, pl=1.0, pw=0.2):
    for j in range(n):
        a = rot + j * 2 * math.pi / n
        _leaf(d, fx + math.cos(a) * s * 0.2, fy + math.sin(a) * s * 0.2, a, s * pl + K, s * pw + K * 0.6, petal_d, pw=0.7)
    for j in range(n):
        a = rot + (j + 0.5) * 2 * math.pi / n
        _leaf(d, fx + math.cos(a) * s * 0.2, fy + math.sin(a) * s * 0.2, a, s * pl, s * pw, petal, pw=0.7)
    d.ellipse((fx - s * 0.42, fy - s * 0.42, fx + s * 0.42, fy + s * 0.42), fill=core_d)
    d.ellipse((fx - s * 0.34, fy - s * 0.36, fx + s * 0.3, fy + s * 0.28), fill=core)


def daisy(cv, rng):
    R = cv.R; SD, SM, SL = (30, 84, 40), (54, 130, 62), (106, 184, 98)
    cv.circle(R + 3, 14, (8, 14, 8, 130)); cv.circle(R, 11, SD); cv.circle(R - 0.5, 7, SM); cv.circle(R - 2, 1.8, SL)
    _twist_vine(cv, R, 10, 20, SM, SD)
    for t0 in np.linspace(0, 2 * math.pi, 46, endpoint=False) + rng.uniform(0, 0.1, 46):    # узкие листья-травинки
        a = t0 + rng.uniform(-0.9, 0.9) + (0 if rng.random() < 0.75 else math.pi); bx, by = cv.xy(R + rng.uniform(-2, 4), t0)
        _leaf(cv.d, bx, by, a, rng.uniform(18, 28) * K, 3.4 * K, (70, 150, 72) if rng.random() < 0.6 else (48, 118, 58), (36, 92, 46))
    sun = set(rng.choice(17, 4, replace=False).tolist())
    for i, t0 in enumerate(np.linspace(0, 2 * math.pi, 17, endpoint=False) + rng.uniform(0, 0.2, 17)):
        fx, fy = cv.xy(R + rng.uniform(-2, 6), t0); rot = rng.uniform(0, 6.28)
        if i in sun: _flower(cv.d, fx, fy, rng.uniform(15, 17) * K, 18, rot, (255, 200, 44), (230, 146, 24), (128, 76, 34), (84, 48, 22), 1.0, 0.24)
        else: _flower(cv.d, fx, fy, rng.uniform(9.5, 12) * K, 15, rot, (252, 252, 255), (206, 210, 226), (255, 206, 52), (226, 150, 26), 1.0, 0.18)
        if rng.random() < 0.6:                                             # бутон рядом
            bx, by = cv.xy(R + 10, t0 + rng.choice([-1, 1]) * 0.07); cv.dot(bx, by, 3.2, (96, 170, 90)); cv.dot(bx, by - 1.5 * K, 2.0, (246, 246, 236))
    return (255, 230, 150), 46


# ---------------- #2 кованое железо (пресс) ----------------
def iron(cv, rng):
    R = cv.R; r0 = R + 1; hw = 12
    cv.circle(r0 + 4, 2 * hw + 6, (4, 4, 8, 170))
    cv.circle(r0, 2 * hw + 2, (26, 28, 36))
    for i, (dr, w, col) in enumerate(((0, 2 * hw - 2, (74, 80, 96)), (-hw * 0.45, 5, (108, 118, 138)), (-hw * 0.62, 1.8, (182, 192, 210)), (hw * 0.55, 3, (46, 50, 62)))):
        cv.circle(r0 + dr, w, col)
    cv.circle(r0 - hw + 0.5, 2.2, (232, 118, 52)); cv.circle(r0 - hw - 0.6, 1.0, (255, 196, 120))   # внутренняя кромка раскалена
    for _ in range(700):                                                   # кованая фактура: вмятины молота
        t = rng.uniform(0, 2 * math.pi); r = r0 + rng.uniform(-hw + 3, hw - 3); s = rng.uniform(1.0, 2.6)
        x, y = cv.xy(r, t); cv.dot(x, y, s, (88, 96, 112) if rng.random() < 0.5 else (60, 66, 80))
    for k in range(24):                                                    # заклёпки через 15°
        t = k * math.pi / 12; x, y = cv.xy(r0, t)
        cv.dot(x, y, 6.2, (22, 24, 30)); cv.dot(x, y, 5.0, (118, 128, 146)); cv.dot(x - 1.4 * K, y - 1.6 * K, 2.4, (196, 206, 222)); cv.dot(x - 1.8 * K, y - 2.0 * K, 1.0, (250, 252, 255))
    for k in range(4):                                                     # скобы-хомуты по диагоналям
        t = math.pi / 4 + k * math.pi / 2
        for dt_ in (-0.035, 0.035):
            cv.d.line([cv.xy(r0 - hw - 3, t + dt_), cv.xy(r0 + hw + 3, t + dt_)], fill=(30, 32, 40), width=int(6 * K))
            cv.d.line([cv.xy(r0 - hw - 2, t + dt_), cv.xy(r0 + hw + 2, t + dt_)], fill=(96, 104, 120), width=int(3 * K))
    return (255, 150, 80), 40


# ---------------- #3 фарфор сомэцукэ (блендер) ----------------
def porcelain(cv, rng):
    R = cv.R; r0 = R + 2; hw = 13; COB, COB_D, GLZ = (36, 74, 172), (22, 46, 120), (243, 246, 251)
    cv.circle(r0 + 4, 2 * hw + 6, (6, 8, 20, 150))
    cv.circle(r0, 2 * hw + 2, (196, 206, 226)); cv.circle(r0 - 0.5, 2 * hw - 2, GLZ)
    pat = Image.new("RGBA", cv.big.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(pat)    # сэйгайха: веера концентрических дуг
    n = 64; step = 2 * math.pi / n
    for row, (rr, off) in enumerate(((r0 + hw * 0.55, 0.0), (r0 - hw * 0.15, 0.5), (r0 - hw * 0.85, 0.0))):
        for i in range(n):
            x, y = cv.xy(rr, (i + off) * step); R1 = 0.62 * step * rr * K
            q = R1; pd.ellipse((x - q, y - q, x + q, y + q), fill=GLZ + (255,))
            for kk in (1.0, 0.74, 0.48, 0.24):
                q = R1 * kk; pd.ellipse((x - q, y - q, x + q, y + q), outline=COB + (255,), width=int(1.7 * K))
    m = Image.new("L", cv.big.size, 0); md = ImageDraw.Draw(m); c = cv.c
    md.ellipse((c - (r0 + hw - 2.5) * K, c - (r0 + hw - 2.5) * K, c + (r0 + hw - 2.5) * K, c + (r0 + hw - 2.5) * K), fill=255)
    md.ellipse((c - (r0 - hw + 2.5) * K, c - (r0 - hw + 2.5) * K, c + (r0 - hw + 2.5) * K, c + (r0 - hw + 2.5) * K), fill=0)
    pat.putalpha(ImageChops.multiply(pat.getchannel("A"), m)); cv.big.alpha_composite(pat)
    cv.circle(r0 + hw - 1.5, 2.6, COB_D); cv.circle(r0 - hw + 1.5, 2.6, COB_D)
    cv.circle(r0 + hw * 0.2, 1.2, (255, 255, 255), wob=None)
    th = np.linspace(math.radians(200), math.radians(300), 200)           # блик глазури сверху слева
    _poly_line(cv.d, [cv.xy(r0 - hw * 0.35, t) for t in th], (255, 255, 255), int(3 * K))
    return (150, 190, 255), 50


# ---------------- лёд (№13): ледяная верёвка в инее, снежные шапки, сосульки, цветные огоньки ----------------
def frost(cv, rng):
    R = cv.R; r0 = R + 3; hw = 9.0; down = lambda x, y, w, L, col: cv.d.polygon([(x - w * K, y), (x + w * K, y), (x + rng.uniform(-.6, .6) * K, y + L * K)], fill=col)
    for deg in np.arange(8, 173, 3.1):                                       # сосульки висят вниз снаружи нижней половины
        t = math.radians(deg + rng.uniform(-1, 1)); x, y = cv.xy(r0 + hw - 2, t); L = rng.uniform(7, 30) * (.55 + .45 * abs(math.sin(t)))
        down(x, y, rng.uniform(3, 5.5), L, (150, 200, 240)); down(x - 1.2 * K, y, 1.6, L * .72, (246, 252, 255))
    cv.circle(r0 + 3, 2 * hw + 5, (8, 18, 44, 160)); cv.circle(r0, 2 * hw + 2, (84, 128, 186)); N = 116; da = 2 * math.pi / N; sl = 15.0 / r0
    for i in range(N):                                                       # пряди верёвки, покрытые льдом
        a = i * da; us = np.linspace(0, 1, 8); cv.d.polygon([cv.xy(r0 - hw + 2 * hw * u, a + sl * u) for u in us] + [cv.xy(r0 - hw + 2 * hw * u, a + sl * u + da * .84) for u in us[::-1]], fill=(176, 212, 242))
        cv.d.line([cv.xy(r0 - hw * .7 + 1.4 * hw * u, a + sl * (.15 + .7 * u) + da * .3) for u in np.linspace(0, 1, 6)], fill=(236, 247, 255), width=int(3 * K))
    for _ in range(170):                                                     # иглы инея
        t = rng.uniform(0, 2 * math.pi); s = rng.choice([-1, 1], p=[.3, .7]); L = rng.uniform(3, 8 if s < 0 else 13); r1 = r0 + s * (hw - 1); cv.d.line([cv.xy(r1, t), cv.xy(r1 + s * L, t + rng.uniform(-.012, .012))], fill=(232, 245, 255), width=int(1.5 * K))
    for deg in np.arange(-162, -17, 2.2):                                    # снежные шапки сверху
        t = math.radians(deg + rng.uniform(-.8, .8)); q = math.sin(-t) ** 1.5; x, y = cv.xy(r0 + hw * .6 + 4 * q, t); s = 4.5 + 7.5 * q * rng.uniform(.7, 1.1); cv.dot(x, y + 2 * K, s, (170, 204, 236)); cv.dot(x, y, s, (250, 253, 255))
    bulbs = [(255, 92, 110), (255, 206, 92), (120, 232, 190), (130, 196, 255), (214, 150, 255)]
    for i in range(30):                                                      # гирлянда огоньков
        t = 2 * math.pi * (i + .5) / 30; x, y = cv.xy(r0 - 1, t); c = bulbs[i % 5]; cv.dot(x, y, 7.4, tuple(int(v * .45) for v in c)); cv.dot(x, y, 6.2, c); cv.dot(x - 1.8 * K, y - 2 * K, 2.2, (255, 255, 255))
    for i in range(10):                                                      # крупные снежинки
        t = 2 * math.pi * i / 10 + .16; x, y = cv.xy(r0 + 4, t); q = rng.uniform(15, 21) * K; r = rng.uniform(0, 1)
        for col, w in (((70, 116, 178), 5), ((252, 254, 255), 2.6)):
            for k in range(6):
                a = r + k * math.pi / 3; c, s = math.cos(a), math.sin(a); cv.d.line([(x, y), (x + c * q, y + s * q)], fill=col, width=int(w * K))
                for u, l in ((.5, .32), (.78, .22)):
                    for sg in (-1, 1): cv.d.line([(x + c * q * u, y + s * q * u), (x + c * q * u + math.cos(a + sg * .95) * q * l, y + s * q * u + math.sin(a + sg * .95) * q * l)], fill=col, width=max(1, int(w * K * .8)))
    return (150, 212, 255), 60


# ---------------- огонь и вода (№14): слева угли и язычки пламени, справа волна и капли ----------------
def embertide(cv, rng):
    R = cv.R; r0 = R + 3; hw = 9.5; mix = lambda a, b, k: tuple(int(p + (q - p) * k) for p, q in zip(a, b)); cv.circle(r0 + 3, 2 * hw + 6, (10, 6, 22, 165)); th = np.linspace(0, 2 * math.pi, 361)
    side = lambda t: .5 - .5 * math.tanh(math.cos(t) * 3.2)                     # 1 — огонь (слева), 0 — вода (справа)
    for a, b in zip(th[:-1], th[1:]):
        k = side((a + b) / 2); cv.d.line([cv.xy(r0, a), cv.xy(r0, b + .004)], fill=mix((20, 74, 168), (104, 26, 22), k), width=int((2 * hw + 2) * K)); cv.d.line([cv.xy(r0 - .5, a), cv.xy(r0 - .5, b + .004)], fill=mix((52, 146, 236), (226, 78, 30), k), width=int((2 * hw - 4) * K)); cv.d.line([cv.xy(r0 - hw * .45, a), cv.xy(r0 - hw * .45, b + .004)], fill=mix((170, 226, 255), (255, 190, 84), k), width=int(3.4 * K))
    for t in np.linspace(math.radians(112), math.radians(248), 46):            # язычки пламени наружу, тянутся вверх
        t += rng.uniform(-.012, .012); x, y = cv.xy(r0 + hw - 3, t); q = rng.uniform(13, 34)
        for col, w, l in (((206, 48, 26), 8.5, 1.0), ((255, 138, 40), 6.0, .74), ((255, 226, 130), 3.2, .44)):
            ax, ay = math.cos(t) * .75, math.sin(t) * .75 - .8; n = math.hypot(ax, ay); ax, ay = ax / n, ay / n; L = q * l * K; b = rng.uniform(-.25, .25); pts = [(x + (-ay) * s * w * K * (1 - u) ** .7 * (1 + .5 * u) + ax * L * u + (-ay) * b * L * u * u, y + ax * s * w * K * (1 - u) ** .7 * (1 + .5 * u) + ay * L * u + ax * b * L * u * u) for s, us in ((1, np.linspace(0, 1, 9)), (-1, np.linspace(1, 0, 9))) for u in us]; cv.d.polygon(pts, fill=col)
    for i, t in enumerate(np.linspace(math.radians(-64), math.radians(64), 21)):   # гребни волн
        x, y = cv.xy(r0 + hw - 2, t); s = rng.uniform(8, 13)
        for col, q in (((24, 92, 196), 1.0), ((86, 178, 250), .74), ((226, 246, 255), .40)): cv.dot(x + math.cos(t) * (1 - q) * s * K * .4, y + math.sin(t) * (1 - q) * s * K * .4, s * q, col)
    for _ in range(46):                                                       # капли и искры
        w = rng.random() < .5; t = rng.uniform(-1.05, 1.05) + (0 if w else math.pi); x, y = cv.xy(r0 + rng.uniform(18, 44), t); s = rng.uniform(1.4, 3.4); cv.dot(x, y, s, (150, 214, 255) if w else (255, 190, 90)); cv.dot(x - s * .3 * K, y - s * .3 * K, s * .4, (255, 255, 255))
    return (255, 200, 210), 46


def bamboo(cv, rng):
    """Катана (№2): обруч из бамбука — на нём и проверяют клинок. Коленца, узкие листья наружу, алый шнур с золотыми бусинами."""
    R = cv.R; hw = 8.0; r0 = R + 2; D_, M_, L_, H_ = (22, 52, 30), (88, 152, 72), (134, 192, 92), (206, 236, 150)
    cv.circle(r0 + 3, 2 * hw + 6, (4, 10, 6, 140)); N = 24; at = np.sort(np.linspace(0, 2 * math.pi, N, endpoint=False) + rng.uniform(-.05, .05, N))
    def leaves(t, n, L0):
        bx, by = cv.xy(r0 + hw - 1, t)
        for j in range(n):
            a = t + (j - (n - 1) / 2) * .62 + rng.uniform(-.12, .12); L = L0 * rng.uniform(.75, 1.1) * K; g = rng.uniform(.8, 1.15)
            _leaf(cv.d, bx, by, a, L, 4.6 * K, tuple(int(min(255, v * g)) for v in ((58, 122, 62) if j % 2 else (92, 164, 80))), (168, 216, 124), pw=.7)
    for i, t in enumerate(at):
        if i % 2 == 0 or rng.random() < .35: leaves(t, int(rng.integers(2, 5)), 17 if abs(math.cos(t) + 1) < .12 else 29)
    cv.circle(r0, 2 * hw + 3, D_)
    for i in range(N):                                                       # коленца: каждый отрезок чуть своего тона, свет по внутреннему краю
        a, b = at[i], at[(i + 1) % N] + (2 * math.pi if i == N - 1 else 0); us = np.linspace(a + .006, b - .006, 20); g = rng.uniform(.88, 1.12); y = rng.uniform(0, 26); c = lambda q: tuple(int(min(255, v * g + (y if k == 0 else 0))) for k, v in enumerate(q))
        _poly_line(cv.d, [cv.xy(r0, u) for u in us], c(M_), int(2 * hw * K)); _poly_line(cv.d, [cv.xy(r0 - 2.6, u) for u in us], c(L_), int(6.4 * K)); _poly_line(cv.d, [cv.xy(r0 - 4.2, u) for u in us[2:-2]], c(H_), int(2.0 * K)); _poly_line(cv.d, [cv.xy(r0 + 5.8, u) for u in us], c((58, 112, 56)), int(3.0 * K))
        for q, w, col in ((0, 5.5, (196, 222, 140)), (.0075, 1.8, D_), (-.0075, 1.8, D_)): cv.d.line([cv.xy(r0 - hw - 1.5, a + q), cv.xy(r0 + hw + 1.5, a + q)], fill=col, width=int(w * K))
    for deg in (28, 152, 212, 270, 328):                                     # алый шнур; сверху по бокам — кисти
        t = math.radians(deg)
        for j in range(-2, 3): cv.d.line([cv.xy(r0 - hw - 2.5, t + j * .0098), cv.xy(r0 + hw + 2.5, t + j * .0098 + .006)], fill=(216, 44, 54) if j % 2 == 0 else (168, 24, 40), width=int(4.4 * K))
        x, y = cv.xy(r0, t); cv.dot(x, y, 5.6, (150, 96, 30)); cv.dot(x, y, 4.6, (240, 190, 84)); cv.dot(x - 1.5 * K, y - 1.5 * K, 1.5, (255, 244, 200))
        if deg in (212, 328):
            ax, ay = cv.xy(r0 + hw + 1, t); L1 = 20 * K; cv.d.line([(ax, ay), (ax, ay + L1)], fill=(216, 44, 54), width=int(3 * K)); cv.d.ellipse((ax - 5 * K, ay + L1 - 3 * K, ax + 5 * K, ay + L1 + 6 * K), fill=(240, 190, 84))
            cv.d.polygon([(ax - 4 * K, ay + L1 + 4 * K), (ax + 4 * K, ay + L1 + 4 * K), (ax + 7 * K, ay + L1 + 26 * K), (ax - 7 * K, ay + L1 + 26 * K)], fill=(216, 44, 54)); [cv.d.line([(ax + j * 1.7 * K, ay + L1 + 7 * K), (ax + j * 2.3 * K, ay + L1 + 26 * K)], fill=(150, 20, 34), width=K) for j in range(-2, 3)]
    return (150, 230, 150), 34


STYLES = {"bamboo": bamboo, "frost": frost, "embertide": embertide, "iron": iron, "porcelain": porcelain, "shimenawa": shimenawa, "wisteria": wisteria, "ivy": ivy, "amethyst": amethyst, "daisy": daisy}


def deco_ring(style, cx, cy, R, W, H, seed=3):
    if style == "none": return Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if style in (None, "sakura"): return vine_ring(cx, cy, R, W, H, seed=seed)
    cv = _Cv(cx, cy, R); glow, ga = STYLES[style](cv, np.random.default_rng(seed))
    return cv.finish(W, H, glow, ga)


if __name__ == "__main__":
    import sys
    from mochi_style import CX, CY, R0
    names = sys.argv[1:] or ["sakura", "iron", "porcelain", "amethyst", "daisy", "wisteria"]
    for n in names:
        im = Image.new("RGBA", (1920, 1080), (20, 24, 46, 255)); im.alpha_composite(deco_ring(n, CX, CY, R0 + 4, 1920, 1080))
        im.convert("RGB").save(f"/tmp/claude-0/s/436718148641/scratchpad/ring_{n}.jpg", quality=85)
