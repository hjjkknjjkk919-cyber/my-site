"""s2d09, последний ролик 2026 года: шесть черновиков обложки (= первой механики) с линиями, без монстров.
Слова пользователя 31.12.2026: «давай без монстриков, мб линии на обложку». Геометрия на всех шести настоящая, посчитана.
Слова 31.12.2026: «2 стороны на обложку» — у всех шести две стороны.   python3 s9_draft.py → out/s2d09/plan_2.jpg"""
import colorsys, math
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from s3_base import HERE

OUT = HERE / "out" / "s2d09"; pi = math.pi; K = 2; CW, CH = 590, 332; W, Y, G = (245, 245, 245), (255, 219, 71), (150, 156, 172)
ANT = str(HERE / "fonts" / "Anton-Regular.ttf"); BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
hue = lambda h, v=1.0, s=.82: np.array([255 * c for c in colorsys.hsv_to_rgb(h % 1, s, v)])


class Pic:
    """Поле обложки, рисует светом (линии складываются)."""
    def __init__(s): s.f = np.zeros((CH * K, CW * K, 3), np.float32)
    def lines(s, seg, col, w=1.0, a=1.0):
        """Отрезки (n, 4) одним цветом."""
        m = np.zeros(s.f.shape[:2], np.uint8); q = np.round(np.asarray(seg, float) * K * 16).astype(int)
        for x0, y0, x1, y1 in q: cv2.line(m, (x0, y0), (x1, y1), 255, max(1, round(w * K)), cv2.LINE_AA, 4)
        s.f += m[..., None].astype(np.float32) / 255 * (np.asarray(col, np.float32) * a)
    def over(s, seg, col, w=1.0, a=1.0):
        """Отрезки кладутся поверх, а не складываются светом: тысячи линий не выгорают в белое."""
        m = np.zeros(s.f.shape[:2], np.uint8); q = np.round(np.asarray(seg, float) * K * 16).astype(int)
        for x0, y0, x1, y1 in q: cv2.line(m, (x0, y0), (x1, y1), 255, max(1, round(w * K)), cv2.LINE_AA, 4)
        k = m[..., None].astype(np.float32) / 255 * a; s.f = s.f * (1 - k) + np.asarray(col, np.float32) * k
    def path(s, p, col, w=2.0, a=1.0, closed=False): m = np.zeros(s.f.shape[:2], np.uint8); cv2.polylines(m, [np.round(np.asarray(p, float) * K * 16).astype(np.int32)], closed, 255, max(1, round(w * K)), cv2.LINE_AA, 4); k = m[..., None].astype(np.float32) / 255 * a; s.f = s.f * (1 - k) + np.asarray(col, np.float32) * k
    def fill(s, p, col, a=1.0): m = np.zeros(s.f.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(np.asarray(p, float) * K * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); k = m[..., None].astype(np.float32) / 255 * a; s.f = s.f * (1 - k) + np.asarray(col, np.float32) * k
    def dot(s, x, y, r, col, a=1.0): m = np.zeros(s.f.shape[:2], np.uint8); cv2.circle(m, (round(x * K * 16), round(y * K * 16)), round(r * K * 16), 255, -1, cv2.LINE_AA, 4); k = m[..., None].astype(np.float32) / 255 * a; s.f = s.f * (1 - k) + np.asarray(col, np.float32) * k
    def dots(s, X, Y_, r, C):
        for x, y, c in zip(X, Y_, C): cv2.circle(s.f, (round(x * K * 16), round(y * K * 16)), round(r * K * 16), tuple(float(v) for v in c), -1, cv2.LINE_AA, 4)
    def ring(s, x, y, r, col=W, w=2.6): t = np.linspace(0, 2 * pi, 200); s.path(np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1), col, w)
    def image(s, caps, bars):
        g = cv2.GaussianBlur(s.f, (0, 0), 9 * K); im = Image.fromarray(np.clip(s.f + .35 * g, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for x in bars: d.rectangle([x * K - 3, 0, x * K + 3, CH * K], fill=W)
        for x, t, z, c in caps: d.text((x * K, 27 * K), t, font=ImageFont.truetype(ANT, z * K), fill=c, anchor="mm", stroke_width=3 * K, stroke_fill=(0, 0, 0))
        return im.resize((CW, CH), Image.LANCZOS)


def ring_pts(n, x, y, r, a0=-pi / 2): a = a0 + 2 * pi * np.arange(n) / n; return np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1)


def every(p, n, x, y, r, w, a, rb):
    """Каждый шар связан с каждым: n (n − 1) / 2 линий; цвет — направление линии."""
    q = ring_pts(n, x, y, r); i, j = np.triu_indices(n, 1)
    if n < 12: [p.lines(np.hstack([q[i[k]], q[j[k]]]), hue(d / n), w, a) for d in range(n) for k in [(i + j) % n == d]]
    else:                                                                        # цвет — длина линии: длинные через центр, короткие у края
        s = np.minimum(j - i, n - (j - i)); [p.over(np.hstack([q[i[k]], q[j[k]]]), hue(.86 - .92 * (1 - c / (n / 2))), w, a) for c in range(n // 2, 0, -1) for k in [s == c]]
    p.dots(q[:, 0], q[:, 1], rb, [np.array(W, float)] * n); return len(i)


def pic1():
    p = Pic(); every(p, 2, 126, 190, 74, 3.6, 1, 15); n = every(p, 64, 424, 190, 134, .45, .55, 4.2)
    return p.image([(126, "1 LINE", 40, W), (424, f"{n:,} LINES", 42, Y)], [258])


def dragon(k):
    t = np.array([[0, 0], [1, 0]], float)
    for _ in range(k): c = t[-1]; t = np.vstack([t, (np.array([[0, -1], [1, 0]]) @ (t[-2::-1] - c).T).T + c])
    return t


def fit(t, x0, y0, x1, y1): lo, hi = t.min(0), t.max(0); k = min((x1 - x0) / max(1e-6, hi[0] - lo[0]), (y1 - y0) / max(1e-6, hi[1] - lo[1])); return (t - (lo + hi) / 2) * k + ((x0 + x1) / 2, (y0 + y1) / 2)


def worm(p, t, w, r=.30):
    """Ломаная со скруглёнными углами, цвет — радуга вдоль линии."""
    n = len(t) - 1; a = np.vstack([t[:1], (t[1:-1] + (t[:-2] - t[1:-1]) * r), t[-1:]]); q = []
    for i in range(n):
        s, e = t[i], t[i + 1]; q.append((s + (e - s) * (r if i else 0), e + (s - e) * (r if i < n - 1 else 0)))
    m = max(1, n // 256)
    for k in range(0, n, m):
        c = hue(.86 * k / n); s_ = []
        for i in range(k, min(n, k + m)):
            s_.append([*q[i][0], *q[i][1]])
            if i < n - 1: s_.append([*q[i][1], *q[i + 1][0]])
        p.lines(s_, c, w)


def pic2():
    p = Pic(); p.lines([[46, 190, 206, 190]], np.array(W, float), 6); t = dragon(12); worm(p, fit(t, 270, 62, 580, 324), 1.6)
    return p.image([(126, "1 LINE", 40, W), (424, f"{len(t) - 1:,} LINES", 42, Y)], [258])


def cuts(n, x, y, r, seed):
    """n прямых разрезов круга: цвет каждого куска, число кусков по формуле Эйлера."""
    rg = np.random.default_rng(seed); a = rg.uniform(0, 2 * pi, n); b = a + rg.uniform(.75, 1.25, n) * pi * rg.uniform(.75, 1, n); P = np.stack([np.cos(a), np.sin(a), np.cos(b), np.sin(b)], 1); c = 0
    for i in range(n):
        x1, y1, x2, y2 = P[i]; q = P[i + 1:]; s = lambda px, py: (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1); c += int(((s(q[:, 0], q[:, 1]) > 0) != (s(q[:, 2], q[:, 3]) > 0)).sum())
    return P * r + (x, y, x, y), 1 + n + c


def pic3():
    p = Pic(); N, best = next((n, s) for n in (74, 73, 75, 72) for s in range(1500) if cuts(n, 0, 0, 1, s)[1] == 2027); P, k = cuts(N, 424, 190, 134, best)
    m = np.zeros((CH * K, CW * K), np.uint8); cv2.circle(m, (424 * K, 190 * K), 134 * K, 255, -1); [cv2.line(m, (round(a * K), round(b * K)), (round(c * K), round(d * K)), 0, 1) for a, b, c, d in P]
    n, L = cv2.connectedComponents(m, connectivity=4); yy, xx = np.mgrid[0:CH * K, 0:CW * K]; cn = np.maximum(1, np.bincount(L.ravel(), minlength=n)); cx, cy = np.bincount(L.ravel(), xx.ravel(), n) / cn, np.bincount(L.ravel(), yy.ravel(), n) / cn; rg = np.random.default_rng(3)
    C = np.array([hue(math.atan2(b / K - 190, a / K - 424) / 2 / pi + rg.normal(0, .035), rg.uniform(.62, 1)) for a, b in zip(cx, cy)]); C[0] = 0; p.f += C[L].astype(np.float32); p.lines(P, np.array((255, 255, 255.)), .55, .55); p.ring(424, 190, 134)
    p.ring(126, 190, 104); t = np.linspace(0, 1, 40); a, b = np.array([52, 118.]), np.array([196, 262.]); p.lines([[*a, *b]], np.array(W, float), 3); p.dot(172, 238, 15, W); p.fill(np.array([[126 + 101 * math.cos(u), 190 + 101 * math.sin(u)] for u in np.linspace(pi * .25, pi * 1.25, 60)]), hue(.56), .30); p.fill(np.array([[126 + 101 * math.cos(u), 190 + 101 * math.sin(u)] for u in np.linspace(-pi * .75, pi * .25, 60)]), hue(.06), .30)
    print("кусков", k, "разрезов", N); return p.image([(126, "2 PIECES", 38, W), (424, f"{k:,} PIECES", 42, Y)], [258])


def swing(t, d, a=2.0, b=3.0045, k=.52): e = np.exp(-d * t); return np.stack([e * (np.sin(a * t) + k * np.sin(b * t)), e * (-np.cos(a * t) + k * np.cos(b * t))], 1) / (1 + k)      # гармонограф: два круговых качания навстречу


def pic4():
    p = Pic(); p.lines([[126, 58, 74, 214]], np.array(G, float), 2.4, .8); p.dot(74, 224, 17, W); t = np.linspace(-.5, .5, 40); p.path(np.stack([126 + 118 * t, 268 - 34 * (4 * t * t - 1) * -.5], 1), W, 4)
    T = np.linspace(0, 520, 26000); q = swing(T, .0042) * 138 + (424, 192)
    g = np.hstack([q[:-1], q[1:]]); [p.over(g[k:k + 100], hue(.52 + 1.0 * k / 26000), .7, .8) for k in range(0, 25999, 100)]
    return p.image([(126, "1 SWING", 40, W), (424, "1,000 SWINGS", 42, Y)], [258])


def bag(cx, top, w, h, n=80): t = np.linspace(0, 1, n); s = np.sin(pi * t ** .80) ** .62; L = np.stack([cx - w * s, top + h * t], 1); return L, np.stack([2 * cx - L[:, 0], L[:, 1]], 1)


def net(p, cx, top, w, h, m, rows, col0, lw, a):
    L, R = bag(cx, top, w, h); X = np.interp
    def at(u, v): y = top + h * v; hw = float(X(v, np.linspace(0, 1, 80), cx - L[:, 0])); return cx + hw * math.sin(u * pi / 2), y
    for d in (-1, 1):
        for k in range(-m * 2, m * 3):
            q = [at(np.clip(-1 + 2 * (k + d * s * rows / 2) / m, -1, 1), s) for s in np.linspace(.02, .985, 90) if -1 <= -1 + 2 * (k + d * s * rows / 2) / m <= 1]
            if len(q) > 1: p.path(q, col0, lw, a)
    p.path(np.vstack([L, R[::-1]]), col0, lw * 1.8, 1, True); return L


def pic5():
    p = Pic(); r = 4.1; L = bag(424, 70, 128, 252)[0]; q = [(x, y) for j, y in enumerate(np.arange(86, 318, r * 1.76)) for x in np.arange(290 + (j % 2) * r, 560, 2 * r) if abs(x - 424) < np.interp(y, L[:, 1], 424 - L[:, 0]) - r]; q = np.array(q); rg = np.random.default_rng(5); q += rg.normal(0, .35, q.shape)
    p.dots(q[:, 0], q[:, 1], r * .96, [hue(.0 + .80 * (y - 80) / 240 + rg.normal(0, .012)) for y in q[:, 1]]); net(p, 424, 70, 128, 252, 12, 12, W, 1.5, .85); p.lines([[424, 52, 424, 72]], np.array(W, float), 3)
    p.dot(126, 214, 15, hue(.055)); net(p, 126, 150, 27, 84, 4, 5, W, 1.4, .9); p.lines([[126, 52, 126, 152]], np.array(W, float), 3); print("шаров нарисовано", len(q))
    return p.image([(126, "1 BALL", 40, W), (424, "2,027 BALLS", 42, Y)], [258])


def pic6():
    p = Pic(); rg = np.random.default_rng(8); n = 2300; x, y = rg.uniform(4, 254, n), rg.uniform(4, 328, n); a = rg.uniform(0, pi, n)
    for k in range(12): s = np.arange(n) % 12 == k; p.lines(np.stack([x[s] - 5 * np.cos(a[s]), y[s] - 5 * np.sin(a[s]), x[s] + 5 * np.cos(a[s]), y[s] + 5 * np.sin(a[s])], 1), hue(k / 12, .9, .55), 1.1, .85)
    n = 3400; x, y = rg.uniform(264, 588, n), rg.uniform(4, 328, n); P = np.array([[424, 128.], [424, 262.]]); bx = by = 0
    for (u, v), s in zip(P, (1, -1)): d = np.hypot(x - u, y - v) + 3; bx = bx + s * (x - u) / d ** 2; by = by + s * (y - v) / d ** 2
    a = np.arctan2(by, bx); s = (np.hypot(x - 424, y - 128) > 24) & (np.hypot(x - 424, y - 262) > 24) & ~((abs(x - 424) < 19) & (y > 128) & (y < 262)); x, y, a = x[s], y[s], a[s]; h = np.floor((a % (2 * pi)) / (2 * pi) * 40)
    for k in range(40): s = h == k; p.lines(np.stack([x[s] - 6.5 * np.cos(a[s]), y[s] - 6.5 * np.sin(a[s]), x[s] + 6.5 * np.cos(a[s]), y[s] + 6.5 * np.sin(a[s])], 1), hue(k / 40), 1.2, .95)
    p.fill([(406, 112), (442, 112), (442, 195), (406, 195)], (226, 60, 62)); p.fill([(406, 195), (442, 195), (442, 278), (406, 278)], (70, 128, 240)); im = p.image([(126, "CHAOS", 44, W), (424, "1 MAGNET", 44, Y)], [258]); d = ImageDraw.Draw(im); [d.text((424, v), t, font=ImageFont.truetype(ANT, 32), fill=W, anchor="mm") for v, t in ((152, "N"), (238, "S"))]; return im


NAMES = [("Каждый с каждым", "влетает шар — и от него линия к КАЖДОМУ. 64 шара = 2,016"), ("Линия складывается пополам", "сложи 12 раз: 1 → 4,096, и вырастет завиток-дракон"), ("Один шар режет круг", "каждый отскок — прямой разрез. 74 разреза = 2,027 кусков"),
         ("Маятник рисует", "качнулся 1 раз — дуга, 1,000 раз — цветок из одной линии"), ("Сетка с шарами", "сыплем шары, нитки тянутся и краснеют. Лопнет на 2,027"), ("10,000 железных опилок", "полный хаос, подносим магнит — все встают в линии")]

if __name__ == "__main__":
    I = [f() for f in (pic1, pic2, pic3, pic4, pic5, pic6)]; LH = 62; S = Image.new("RGB", (2 * CW + 20, 3 * (CH + LH)), (16, 17, 21)); d = ImageDraw.Draw(S)
    for k, (im, (a, b)) in enumerate(zip(I, NAMES)):
        x, y = (k % 2) * (CW + 20), k // 2 * (CH + LH); S.paste(im, (x, y)); d.ellipse([x + 8, y + CH + 9, x + 52, y + CH + 53], fill=Y); d.text((x + 30, y + CH + 31), str(k + 1), font=ImageFont.truetype(BOLD, 27), fill=(0, 0, 0), anchor="mm"); d.text((x + 62, y + CH + 20), a, font=ImageFont.truetype(BOLD, 20), fill=W, anchor="lm"); d.text((x + 62, y + CH + 44), b, font=ImageFont.truetype(REG, 15), fill=G, anchor="lm")
    S.save(OUT / "plan_2.jpg", quality=80); print(OUT / "plan_2.jpg", S.size)
