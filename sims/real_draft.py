"""Чертежи новых сцен «Удильщика» вместо тех, что спорят с реальностью. Слова пользователя 28.12.2026: «сделай лучше и больше таких… не стыкуется с реальностью… хочу нести людям что-то новое и приятное». Каждая идея — вещь из жизни, посчитана грубо, но честно.
python3 real_draft.py → out/next/plan_real.jpg"""
import math, sys
import cv2
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont
from s7_kit import H, HERE, RED, W, WHITE, YELLOW, box, circle, hue_rgb, line, say, shape, splat

OUT = HERE / "out" / "next"; new = lambda: np.zeros((H, W, 3), np.float32); rg = np.random.default_rng(7); RU = lambda s, b="-Bold": ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf", s)


def words(f, rows, label, num):
    for i, (s, c) in enumerate(rows): say(f, s, 60, 330 + i * 92, 78, c, at="lm", face=1)
    y = 330 + len(rows) * 92; say(f, label, 60, y + 10, 40, (150, 156, 170), at="lm"); say(f, num, 60, y + 80, 92, YELLOW, at="lm")


def rain():
    """Капли наперегонки по стеклу машины: за стеклом вечерний город не в фокусе, в каждой капле он виден вверх ногами."""
    f = new(); bg = new(); x0, y0, x1, y1 = 800, 40, 1860, 1040; bg[:] = (8, 12, 26); C = np.array([(255, 170, 60), (255, 90, 50), (70, 200, 255), (120, 110, 255), (255, 215, 120), (60, 230, 170)], float)
    for _ in range(80): x, y, r = rg.uniform(x0, x1), y0 + 1000 * rg.beta(3, 2.2), rg.uniform(20, 78); q = bg.copy(); cv2.circle(q, (int(x), int(y)), int(r), tuple(map(float, C[rg.integers(6)])), -1, cv2.LINE_AA); bg = bg + (q - bg) * float(rg.uniform(.16, .5))
    soft = cv2.GaussianBlur(bg, (0, 0), 9) * .72; f[y0:y1, x0:x1] = soft[y0:y1, x0:x1]; P = []
    path = lambda k, y: 930 + 200 * k + 26 * math.sin(y / 97 + k * 2.1) + 12 * math.sin(y / 41 + k)
    end = [610, 850, 470, 930, 700]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    def drop(x, y, r, tint=None, tall=1.0):
        a, b = max(y0, int(y - r * tall - 2)), min(y1, int(y + r * tall + 3)); c, d = max(x0, int(x - r - 2)), min(x1, int(x + r + 3)); u, v = (xx[a:b, c:d] - x) / r, (yy[a:b, c:d] - y) / (r * tall); q = np.hypot(u, v); m = np.clip((1 - q) * r + .5, 0, 1)[..., None]; k = 1 + 3.2 * q ** 2
        s = cv2.remap(bg, np.clip(x - u * r * k * 1.7, x0, x1 - 1).astype(np.float32), np.clip(y - v * r * k * 1.7, y0, y1 - 1).astype(np.float32), cv2.INTER_LINEAR) * 1.35 + 14
        if tint is not None: s = s * .45 + np.array(tint, np.float32) * .62
        s = s * (1 - .55 * np.clip(q[..., None], 0, 1) ** 3) + 95 * np.clip(v, 0, 1)[..., None] ** 2 * np.clip(q, 0, 1)[..., None] ** 2; s += 235 * np.exp(-((u + .36) ** 2 + (v + .42) ** 2) / .03)[..., None]; f[a:b, c:d] = f[a:b, c:d] * (1 - m) + np.clip(s, 0, 255) * m
    for _ in range(9000):
        r = float(rg.choice([3, 4, 5, 6, 8, 11], p=[.3, .26, .2, .13, .08, .03])); x, y = rg.uniform(x0 + r, x1 - r), rg.uniform(y0 + r, y1 - r)
        if any(y < end[k] and abs(x - path(k, y)) < 25 + r for k in range(5)) or any((x - p) ** 2 + (y - q) ** 2 < (r + s + 1.5) ** 2 for p, q, s in P[-2600:]): continue
        P.append((x, y, r)); drop(x, y, r)
    for k in range(5):
        for y in np.arange(y0 + 30, end[k] - 70, 38): drop(path(k, y) + rg.uniform(-4, 4), y + rg.uniform(-9, 9), rg.uniform(3, 6.5))
        drop(path(k, end[k]), end[k], 38, hue_rgb(np.array([(0, .14, .33, .56, .80)[k]]))[0], 1.16); say(f, str(k + 1), path(k, end[k]), end[k] + 4, 46, WHITE, stroke=5)
    line(f, [(x0, y1 - 26), (x1, y1 - 26)], 5, WHITE, .9); box(f, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, 26, (0, 0, 0), a=0.0); line(f, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 9, WHITE); words(f, [("YOU DID THIS", WHITE), ("AS A KID.", WHITE), ("WHICH DROP", WHITE), ("WINS?", RED)], "FINISH IN", "12 CM"); return f


def wheels():
    """Квадратные колёса едут ровно, если дорога из перевёрнутых цепных линий (настоящий музейный опыт)."""
    f = new(); x0, x1 = 790, 1880
    for j, (n, yc, R, ph) in enumerate(((4, 260, 120, .35), (5, 590, 112, .9), (6, 900, 106, .55))):
        a = R * math.cos(math.pi / n); L = 2 * a * math.asinh(math.tan(math.pi / n)); X = np.arange(x0, x1 + 1, 3.0); base = x0 + 60 + ph * L; road = lambda x: yc + a * np.cosh((((x - base) / L + .5) % 1 - .5) * L / a); c = hue_rgb(np.array([(.02, .36, .60)[j]]))[0].astype(float); y = road(X)
        shape(f, np.vstack([np.c_[X, y], [(x1, yc + R + 46), (x0, yc + R + 46)]]), c * .45, c * .16); line(f, np.c_[X, y], 6, c)
        k = 2 + (j > 0); w = [base + L * .30, base + L * (k + .30)]; g = lambda x: math.atan(math.sinh((((x - base) / L + .5) % 1 - .5) * L / a)); top = yc - R - 16; line(f, [(x0, yc), (x1, yc)], 2.5, WHITE, .35)
        shape(f, np.array([(w[0] - 80, top - 8), (w[1] + 80, top - 8), (w[1] + 80, top + 8), (w[0] - 80, top + 8)]), (235, 238, 245)); [line(f, [(x, top), (x, yc)], 9, (200, 206, 220)) for x in w]
        for x in w: an = g(x) + math.pi / 2 + math.pi / n + 2 * math.pi * np.arange(n) / n; q = np.c_[x + R * np.cos(an), yc + R * np.sin(an)]; shape(f, q, c * .92 + 10, c * .62); line(f, np.vstack([q, q[:1]]), 5, np.minimum(255, c * .5 + 128)); splat(f, np.array([x]), np.array([yc]), np.array([11.0]), np.array([[255, 255, 255]], np.float32))
        m = int((w[1] - w[0] + 150) // 24); P = [(w[0] - 74 + 12 + 24 * i + 12 * r, top - 20 - 20.8 * r) for r in range(3) for i in range(m - r)]; P = np.array(P); splat(f, P[:, 0], P[:, 1], np.full(len(P), 11.6), hue_rgb(rg.uniform(0, 1, len(P))).astype(np.float32))
    words(f, [("SQUARE WHEELS,", WHITE), ("A WAVY ROAD.", WHITE), ("HOW MANY BALLS", WHITE), ("WILL FALL?", RED)], "BALLS LOST", "0"); return f


@njit(cache=True)
def fall(G, S, steps, seed):
    np.random.seed(seed); h, w = G.shape
    for t in range(steps):
        for y in range(h - 2, -1, -1):
            for q in range(w):
                x = q if (t + y) % 2 else w - 1 - q; c = G[y, x]
                if c < 0: continue
                if G[y + 1, x] < 0 and not S[y + 1, x]: G[y + 1, x] = c; G[y, x] = -1; continue
                d = 1 if np.random.random() < .5 else -1
                for e in (d, -d):
                    if 0 <= x + e < w and G[y + 1, x + e] < 0 and not S[y + 1, x + e] and G[y, x + e] < 0 and not S[y, x + e]: G[y + 1, x + e] = c; G[y, x] = -1; break


def sand():
    """Песочная картина в рамке: перевернул — песок течёт между пузырями и рисует новые горы."""
    f = new(); x0, y0, z = 800, 60, 4; w, h = 260, 240; G = np.full((h, w), -1, np.int64); S = np.zeros((h, w), bool); y, x = np.mgrid[0:h, 0:w]; B = [(17, 104, 18), (57, 99, 19), (104, 105, 25), (153, 100, 20), (195, 106, 19), (238, 101, 21)]; [S.__ior__(np.hypot(x - a, y - b) < r) for a, b, r in B]; lay = (y + 5 * np.sin(x / 21.0) + 3 * np.sin(x / 9.0)) / 92 * 8; G[:88] = np.clip(lay, 0, 7.99).astype(int)[:88]; fall(G, S, 760, 3); c = hue_rgb(np.array([.60, .52, .44, .33, .15, .09, .02, .88])).astype(float); I = np.zeros((h, w, 3)); m = G >= 0; I[m] = c[G[m]] * rg.uniform(.66, 1.08, (m.sum(), 1)); f[y0:y0 + h * z, x0:x0 + w * z] = np.kron(np.clip(I, 0, 255), np.ones((z, z, 1))); [circle(f, x0 + a * z, y0 + b * z, r * z, 3.0, np.array([190.0, 220, 255])) for a, b, r in B]
    x1, y1 = x0 + w * z, y0 + h * z; line(f, [(x0 - 7, y0 - 7), (x1 + 7, y0 - 7), (x1 + 7, y1 + 7), (x0 - 7, y1 + 7), (x0 - 7, y0 - 7)], 13, (232, 196, 128)); words(f, [("FLIP IT TWICE.", WHITE), ("WILL THE SAME", WHITE), ("MOUNTAINS", WHITE), ("COME BACK?", RED)], "GRAINS", "22,880"); return f


def sound():
    """Песок на железной пластине: звук всё выше, песок сам собирается в узор (фигуры Хладни)."""
    f = new(); x0, y0, a = 860, 60, 960; f[y0:y0 + a, x0:x0 + a] = (20, 27, 44); n, m = 7, 4; p = rg.uniform(0, 1, (26000, 2)); u = lambda q: np.cos(n * np.pi * q[:, 0]) * np.cos(m * np.pi * q[:, 1]) - np.cos(m * np.pi * q[:, 0]) * np.cos(n * np.pi * q[:, 1])
    for _ in range(420): p = np.abs(p + rg.normal(0, .016, p.shape) * np.abs(u(p))[:, None]); p = 1 - np.abs(1 - p)
    d = np.hypot(*(p - .5).T); C = hue_rgb(.10 + .52 * np.clip(d / .70, 0, 1)).astype(np.float32); splat(f, x0 + p[:, 0] * a, y0 + p[:, 1] * a, np.full(len(p), 2.5), C); line(f, [(x0, y0), (x0 + a, y0), (x0 + a, y0 + a), (x0, y0 + a), (x0, y0)], 9, (205, 212, 226)); words(f, [("SAND ON A PLATE.", WHITE), ("THE SOUND", WHITE), ("GETS HIGHER.", WHITE), ("WHAT WILL IT DRAW?", RED)], "HERTZ", "2,041"); return f


def kaleido():
    """Калейдоскоп: шары пересыпаются между зеркалами, и ни один узор не повторится."""
    f = new(); q = np.zeros((560, 560, 3), np.float32); P = []; th = math.pi / 6
    for _ in range(60000):
        r = float(rg.choice([13, 18, 25, 34])); d, a = 500 * math.sqrt(rg.uniform(0, 1)), rg.uniform(-.06, th + .06); x, y = d * math.cos(a), d * math.sin(a)
        if d + r < 492 and all((x - u) ** 2 + (y - v) ** 2 > (r + s + .5) ** 2 for u, v, s in P): P.append((x, y, r))
    P = np.array(P); C = hue_rgb(rg.choice([.02, .08, .14, .36, .50, .60, .78, .90], len(P))).astype(np.float32); splat(q, P[:, 0], P[:, 1] + 20, P[:, 2] - 1.2, C); splat(q, P[:, 0] - P[:, 2] * .3, P[:, 1] + 20 - P[:, 2] * .3, P[:, 2] * .22, np.full((len(P), 3), 255, np.float32)); y, x = np.mgrid[0:H, 0:W]; dx, dy = x - 1317.0, y - 537.0; d = np.hypot(dx, dy); a = np.arctan2(dy, dx) % (2 * th); a = np.where(a > th, 2 * th - a, a); g = cv2.remap(q, (d * np.cos(a)).astype(np.float32), (d * np.sin(a) + 20).astype(np.float32), cv2.INTER_LINEAR); f[d < 488] = g[d < 488]; circle(f, 1317, 537, 490, 8.0, np.array([255.0, 255, 255])); words(f, [("KALEIDOSCOPE.", WHITE), ("EVERY SHAKE =", WHITE), ("NEW PATTERN.", WHITE), ("EVER THE SAME?", RED)], "PATTERNS", "128"); return f


@njit(cache=True)
def thread(T, X, Y, n, L):
    N = len(X); o = np.zeros(L + 1, np.int64); k = 0
    for q in range(L):
        best, w = -1e9, 0
        for j in range(N):
            g = abs(j - k)
            if min(g, N - g) < 14: continue
            s = 0.0
            for i in range(n): u = i / (n - 1); s += T[int(Y[k] + (Y[j] - Y[k]) * u), int(X[k] + (X[j] - X[k]) * u)]
            if s > best: best, w = s, j
        for i in range(n): u = i / (n - 1); T[int(Y[k] + (Y[w] - Y[k]) * u), int(X[k] + (X[w] - X[k]) * u)] -= .13
        o[q + 1] = w; k = w
    return o


def string():
    """Картина из одной нитки: 260 гвоздей, нитка ходит от одного к другому, и из линий проступает лицо."""
    f = new(); n = 260; s = 330; a = 2 * np.pi * np.arange(n) / n; T = np.zeros((s, s)); y, x = np.mgrid[0:s, 0:s]; u, v = (x - s / 2) / (s / 2), (y - s / 2) / (s / 2)
    e = lambda cx, cy, rx, ry, t=0: np.clip(1.4 - np.hypot(((u - cx) * math.cos(t) + (v - cy) * math.sin(t)) / rx, (-(u - cx) * math.sin(t) + (v - cy) * math.cos(t)) / ry), 0, .4) / .4; w = np.abs(u)      # морда тигра прямо: симметрична, узнаётся сразу
    ear = np.clip(1.4 - np.hypot((w - .50) / .20, (v + .60) / .22), 0, .4) / .4; T = np.maximum(.62 * e(0, .02, .62, .70), .62 * ear) - .55 * np.clip(1.4 - np.hypot((w - .50) / .09, (v + .60) / .11), 0, .4) / .4; T += .45 * np.clip(1.4 - np.hypot((w - .16) / .17, (v - .36) / .15), 0, .4) / .4
    for k in range(3): T -= .75 * np.exp(-((v + .50 - .13 * k + .55 * w) / .026) ** 2) * (w < .30 - .05 * k) * (w > .02)                                  # полосы на лбу
    for k in range(4): T -= .75 * np.exp(-((v - .02 - .15 * k - .22 * (w - .6)) / .028) ** 2) * (w > .42 - .02 * k)                                       # полосы на щеках
    T -= .9 * np.clip(1.4 - np.hypot((w - .27) / .13, (v + .12 + .3 * (w - .27)) / .075), 0, .4) / .4; T += 1.3 * np.clip(1.4 - np.hypot((w - .27) / .060, (v + .12) / .060), 0, .4) / .4; T -= 1.0 * np.clip(1.4 - np.hypot((w - .27) / .018, (v + .12) / .05), 0, .4) / .4; T -= .8 * np.clip(1.3 - (w / .13 + np.abs(v - .20) / .08), 0, .3) / .3; T -= .7 * np.exp(-((v - .40 + .4 * (w - .11) ** 2 * 8 - .03) / .022) ** 2) * (w < .24); T -= .6 * (w < .014) * (v > .24) * (v < .42)
    T = np.clip(T, 0, 1.1); q = thread(T.copy() * 1.5, s / 2 + (s / 2 - 2) * np.cos(a), s / 2 + (s / 2 - 2) * np.sin(a), 120, 2600); P = np.c_[1317 + 480 * np.cos(a), 537 + 480 * np.sin(a)]
    M = np.zeros((1000, 1000), np.float32); o = np.array((817, 37))
    for i, j in zip(q, q[1:]): b = np.zeros((1000, 1000), np.uint8); cv2.line(b, tuple(int(v * 16) for v in P[i] - o), tuple(int(v * 16) for v in P[j] - o), 255, 1, cv2.LINE_AA, 4); M += b * (.20 / 255)
    f[37:1037, 817:1817] += np.clip(M, 0, 1)[..., None] * np.array((255, 214, 140), np.float32); splat(f, P[:, 0], P[:, 1], np.full(n, 4.0), np.full((n, 3), 235, np.float32)); words(f, [("1 THREAD.", WHITE), ("260 NAILS.", WHITE), ("WHO IS HIDING", WHITE), ("INSIDE?", RED)], "LINES", "2,600"); return f


T = [(rain, "Гонка капель по стеклу", "как в детстве: чья первая?"), (wheels, "Квадратные колёса", "на волнах едут ровно, шары целы"), (sand, "Песочная картина", "перевернули рамку, песок сам рисует горы"), (sound, "Звук рисует песком", "чем выше звук, тем сложнее узор"), (kaleido, "Калейдоскоп из шаров", "каждое встряхивание даёт новый узор"), (string, "Картина из одной нитки", "из линий понемногу проступает зверь")]
OUTS = [(3, "муравьи и пицца"), (4, "колёса растут сами"), (9, "мяч до космоса"), (12, "слон на пианино"), (14, "ящерица-зебра"), (15, "три правила сразу")]
if __name__ == "__main__":
    sys.path.insert(0, str(HERE)); from glow_view import halo
    S = Image.new("RGB", (1200, 1412), (16, 16, 18)); D = ImageDraw.Draw(S); src = Image.open(HERE / "out" / "s2d07" / "s2d07_scenes.jpg"); D.text((20, 12), "УБРАТЬ: в жизни так не бывает", font=RU(27), fill="#ff6b62")
    for i, (n, s) in enumerate(OUTS): c, r = (n - 1) % 5, (n - 1) // 5; q = src.crop((c * 240 + 1, r * 209 + 1, c * 240 + 239, r * 209 + 207)).resize((184, 159), Image.LANCZOS); x = 20 + i * 196; S.paste(q, (x, 54)); D.line((x + 6, 60, x + 178, 207), fill="#ff4d45", width=5); D.line((x + 178, 60, x + 6, 207), fill="#ff4d45", width=5); D.text((x + 2, 218), s, font=RU(15), fill="#e8e8e8")
    D.text((20, 256), "ВМЕСТО НИХ: настоящие вещи из жизни (чертежи)", font=RU(27), fill="#8fe08a")
    for i, (fn, a, b) in enumerate(T): x, y = 12 + (i % 2) * 594, 302 + (i // 2) * 370; q = Image.fromarray(np.clip(halo(fn()), 0, 255).astype(np.uint8)).resize((582, 327), Image.LANCZOS); S.paste(q, (x, y)); D.rectangle((x, y, x + 46, y + 46), fill="#ffd92e"); D.text((x + 23, y + 23), str(i + 1), font=RU(32), fill="#000", anchor="mm"); D.text((x + 6, y + 330), a, font=RU(18), fill="#fff"); D.text((x + 6 + D.textlength(a, RU(18)) + 10, y + 333), b, font=RU(14, ""), fill="#b9b9b9")
    S.save(OUT / "plan_real.jpg", quality=82); print(OUT / "plan_real.jpg", S.size)
