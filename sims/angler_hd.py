"""Удильщик в деталях (27.12.2026). Выбор пользователя: рыба №1, размер «Б» (как его красный контур), с огоньком; «но красивее и проработанее в разы», «типо такого» (иллюстрация удильщика:
синяя кожа с зерном, складки тушью, золотые пятна, крапинки, зубы со штрихами). Рисунок свой, плоский, вид сбоку; от нашей акулы: тушь, холодный кант, красные дёсны, огненный глаз, шрамы.
Единицы: центр круга (0, 0), радиус 1, y вниз. Слои отдельно, чтобы пасть потом жевала: back (плавники, усы), lure (удочка), inside (глотка), skin (кожа с губами), low / up (дёсны и зубы).
python3 angler_hd.py [пикселей на единицу] → out/s2d07/hd_look.jpg"""
import math, sys
import cv2
import numpy as np
from angler_ink import cr

V = lambda *c: np.array(c, np.float32)
INK = V(5, 7, 13); T0, T1, T2, T3, T4 = V(13, 18, 30), V(25, 34, 53), V(42, 55, 81), V(66, 84, 114), V(106, 128, 158); RIM = V(160, 206, 240)
LIP, LIPL, LIPD = V(82, 92, 123), V(134, 147, 178), V(38, 46, 68); BONE, BONEL, BONED = V(98, 113, 138), V(170, 186, 206), V(46, 57, 78)
GOLD, GOLDL, GOLDD = V(240, 184, 66), V(255, 236, 170), V(160, 98, 20); GUM, GUML, GUMD = V(164, 16, 42), V(244, 92, 112), V(70, 5, 20); IV, IVS, IVR = V(246, 246, 240), V(176, 182, 200), V(150, 138, 128)
BOX = (-2.50, -.98, .80, 1.12); HINGE = np.array([-.605, .370]); LAMP = (.500, -.342)                     # холст, сустав челюсти, огонёк


def rs(q, n):
    """Кривая равными шагами."""
    q = np.asarray(q, float); g = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.linspace(0, g[-1], n); return np.stack([np.interp(u, g, q[:, k]) for k in (0, 1)], 1)


def nr(q): d = np.gradient(np.asarray(q, float), axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; return np.stack([-d[:, 1], d[:, 0]], 1)
def at(q, u): q = rs(q, 400); k = np.clip(np.asarray(u) * 399, 0, 399).astype(int); return q[k]
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Pt:
    """Холст с прозрачностью: заливка, аэрограф с зерном, тушь переменной толщины, складка кожи."""
    def __init__(s, u, seed=7, box=BOX):
        s.u, s.o = u, np.array(box[:2]); s.W, s.H = int((box[2] - box[0]) * u), int((box[3] - box[1]) * u); s.c = np.zeros((s.H, s.W, 3), np.float32); s.a = np.zeros((s.H, s.W), np.float32); s.clip = None; s.rg = np.random.default_rng(seed)
        n = s.rg.standard_normal((s.H, s.W)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), max(.45, u / 1012)); s.n = n / n.std()
        s.f, s.f2, s.f3 = [(f - f.mean()) / f.std() for f in (sum(cv2.resize(s.rg.standard_normal((max(3, int(3 * 2 ** k)), max(4, int(5 * 2 ** k)))).astype(np.float32), (s.W, s.H), interpolation=cv2.INTER_CUBIC) * .62 ** k for k in range(6)) for _ in range(3))]
    def px(s, q): return (np.asarray(q, float).reshape(-1, 2) - s.o) * s.u
    def bb(s, p, pad): a = np.floor(p.min(0) - pad).astype(int); b = np.ceil(p.max(0) + pad).astype(int) + 1; x0, y0, x1, y1 = max(0, a[0]), max(0, a[1]), min(s.W, b[0]), min(s.H, b[1]); return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None
    def pm(s, q, b=None, pad=2):
        p = s.px(q); b = b or s.bb(p, pad)
        if b is None: return None, None
        m = np.zeros((b[3] - b[1], b[2] - b[0]), np.uint8); cv2.fillPoly(m, [np.round((p - b[:2]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return m.astype(np.float32) / 255, b
    def sm(s, q, w, b=None, pad=2):
        """Мазок: ширина w — число или массив по точкам."""
        p = s.px(q); w = np.broadcast_to(np.asarray(w, float) * s.u / 2, (len(p),)); b = b or s.bb(p, pad + w.max())
        if b is None: return None, None
        K = 3 if w.max() < 6 else 2; m = np.zeros(((b[3] - b[1]) * K, (b[2] - b[0]) * K), np.uint8); P = (p - b[:2] + .5) * K - .5; W = np.maximum(w * K, .35); e = nr(P) if len(P) > 1 else np.zeros((1, 2))
        for i in range(len(P)):
            cv2.circle(m, tuple(np.round(P[i] * 16).astype(int)), int(W[i] * 16), 255, -1, cv2.LINE_8, 4)
            if i: cv2.fillConvexPoly(m, np.round(np.array([P[i - 1] + e[i - 1] * W[i - 1], P[i] + e[i] * W[i], P[i] - e[i] * W[i], P[i - 1] - e[i - 1] * W[i - 1]]) * 16).astype(np.int32), 255, cv2.LINE_8, 4)
        return cv2.resize(m, (b[2] - b[0], b[3] - b[1]), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, b
    def put(s, m, b, col, a=1.0):
        if m is None: return
        x0, y0, x1, y1 = b; m = m * a
        if s.clip is not None: m = m * s.clip[y0:y1, x0:x1]
        m = np.clip(m, 0, 1); k = m[..., None]; s.c[y0:y1, x0:x1] = s.c[y0:y1, x0:x1] * (1 - k) + col * k; s.a[y0:y1, x0:x1] = s.a[y0:y1, x0:x1] * (1 - m) + m
    def gr(s, m, b, g): return np.clip(m * (1 + g * s.n[b[1]:b[3], b[0]:b[2]]), 0, 1) if g else m
    def fill(s, q, col, a=1.0): m, b = s.pm(q); s.put(m, b, col, a)
    def soft(s, q, blur, col, a, g=.30):
        """Мягкое пятно по форме q."""
        r = blur * s.u; p = s.px(q); b = s.bb(p, 3 * r + 2)
        if b is not None: m, _ = s.pm(q, b); s.put(s.gr(cv2.GaussianBlur(m, (0, 0), r), b, g), b, col, a)
    def air(s, q, w, blur, col, a, g=.30):
        """Аэрограф вдоль линии."""
        r = blur * s.u; q = rs(q, 40) if len(q) > 1 else np.asarray(q, float); m, b = s.sm(q, w, pad=3 * r + 2)
        if m is not None: s.put(s.gr(cv2.GaussianBlur(m, (0, 0), r), b, g), b, col, a)
    def ink(s, q, w, ends=(.35, .45), col=INK, a=1.0, n=None, wob=.12):
        """Тушь: к концам линия сходит на нет."""
        n = n or int(np.clip(len(q) * 1.0, 14, 90)); q = rs(q, n); t = np.linspace(0, 1, n); p = np.ones(n)
        if ends[0]: p *= np.clip(t / ends[0], 0, 1) ** .75
        if ends[1]: p *= np.clip((1 - t) / ends[1], 0, 1) ** .75
        p *= 1 + wob * np.interp(t, np.linspace(0, 1, 7), s.rg.standard_normal(7)); m, b = s.sm(q, w * np.maximum(p, .04)); s.put(m, b, col, a)
    def fold(s, q, side=1, w=.011, dark=.80, ds=.045, light=.42, ls=.030, dc=T0, lc=T3, ends=(.30, .40), fade=(.25, .30)):
        """Складка: линия тушью, с одной стороны мягкая тень, с другой — светлый валик."""
        n = 60; q = rs(q, n); e = nr(q) * side; p = s.px(q); R = max(ds, ls) * 3.0; b = s.bb(p, R * s.u)
        if b is None: return
        z = np.full((b[3] - b[1], b[2] - b[0]), 255, np.uint8); P = np.round((p - b[:2])).astype(np.int32); cv2.polylines(z, [P], False, 0, 1)
        d, lab = cv2.distanceTransformWithLabels(z, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yy, xx = np.nonzero(z == 0); tab = np.zeros(lab.max() + 1, np.float32); tr = np.argmin((xx[:, None] - (p[:, 0] - b[0])) ** 2 + (yy[:, None] - (p[:, 1] - b[1])) ** 2, 1) / (n - 1); tab[lab[yy, xx]] = tr; t = tab[lab]; d = d / s.u
        fd = np.clip(t / fade[0], 0, 1) * np.clip((1 - t) / fade[1], 0, 1); far = q + e * R; m1, _ = s.pm(np.vstack([q, far[::-1]]), b); m2, _ = s.pm(np.vstack([q, (q - e * R)[::-1]]), b)
        s.put(s.gr(m1 * np.exp(-(d / ds) ** 1.25) * fd, b, .30), b, dc, dark); s.put(s.gr(m2 * np.exp(-((d - ls) / (ls * .85)) ** 2) * fd, b, .30), b, lc, light); s.ink(q, w, ends)
    def dots(s, q, r, col, a):
        """Крапинки одной пачкой."""
        p = s.px(q); K = 3; m = np.zeros((s.H, s.W), np.float32)
        for (x, y), v, g in zip(p, np.broadcast_to(r, len(p)) * s.u, np.broadcast_to(a, len(p))):
            x0, y0 = int(x - v - 2), int(y - v - 2); n = int(2 * v + 5)
            if x0 < 0 or y0 < 0 or x0 + n >= s.W or y0 + n >= s.H: continue
            yy, xx = np.mgrid[0:n, 0:n]; k = np.clip(v + .5 - np.hypot(xx + x0 - x, yy + y0 - y), 0, 1) * g; m[y0:y0 + n, x0:x0 + n] = np.maximum(m[y0:y0 + n, x0:x0 + n], k)
        s.put(m, (0, 0, s.W, s.H), col)
    def grid(s, b): yy, xx = np.mgrid[b[1]:b[3], b[0]:b[2]]; return (xx + .5) / s.u + s.o[0], (yy + .5) / s.u + s.o[1]


def blob(x, y, r, rg, n=9, j=.30, sq=1.0, rot=0.0):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False) + rg.uniform(-.2, .2, n); k = r * (1 + rg.uniform(-j, j, n)); q = np.stack([k * np.cos(a), k * np.sin(a) * sq], 1); c, d = math.cos(rot), math.sin(rot); return cr(q @ np.array([[c, d], [-d, c]]) + (x, y), 7, True)


def gold(p, x, y, r, sq=.8, rot=0.0, w=.0065, dim=1.0):
    """Светящееся золотое пятно с обводкой тушью."""
    q = blob(x, y, r, p.rg, 8, .28, sq, rot); c = np.array([x, y]); p.ink(np.vstack([q, q[:3]]), w * 2.4, (0, 0), wob=.25); p.fill(q, GOLDD * dim); p.soft(c + (q - c) * .70, r * .20, GOLD * dim, 1.0, .18); p.soft(c + (q - c) * .34 + (0, -r * .06), r * .20, GOLDL * dim, .95, .12)


def stake(p, b, ang, L, w, bend=0.0, near=1.0, red=True):
    """Зуб-кол: тушь, два тона, карандашные штрихи вдоль, блик, у корня темнее. ang — куда смотрит остриё (0 — вправо, 90 — вниз)."""
    rg = p.rg; b = np.array(b, float); d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))]); e = np.array([-d[1], d[0]]); e = e if e[0] > 0 else -e
    C = lambda t: b + d * L * np.asarray(t)[..., None] + e * bend * L * np.clip(np.asarray(t), 0, 1)[..., None] ** 1.8; Hw = lambda t: w * np.clip(1 - np.asarray(t), 0, 1.2) ** .86 * (1 - .10 * np.sin(math.pi * np.clip(t, 0, 1)))
    t = np.linspace(-.10, 1, 26); m, h = C(t), Hw(t)[:, None]; l, r = m - e * h, m + e * h; q = np.vstack([l, r[::-1]]); dk = lambda c: c * near
    ow = p.u and .0125; p.ink(np.vstack([l, r[::-1]]), ow * 1.9, (0, 0), wob=.10, n=80); M, bb = p.pm(q); X, Y = p.grid(bb); T = ((X - b[0]) * d[0] + (Y - b[1]) * d[1]) / L; S = ((X - b[0]) * e[0] + (Y - b[1]) * e[1] - bend * L * np.clip(T, 0, 1) ** 1.8) / np.maximum(Hw(T), .002)
    g = p.n[bb[1]:bb[3], bb[0]:bb[2]]; k = ss(-.05, .55, T + .05 * g)[..., None]; col = IVR * (1 - k) + IV * k; sh = ss(.02, .34, S + .10 * g)[..., None] * .86; col = col * (1 - sh) + (IVS * (.62 + .38 * k)) * sh; p.put(M, bb, dk(col) if near < 1 else col)
    for _ in range(int(9 + 60 * w)):                                                               # штрихи карандашом вдоль зуба
        u0 = rg.uniform(-.86, .86); a0 = rg.uniform(.0, .55); a1 = min(.93, a0 + rg.uniform(.18, .55)); v = np.linspace(a0, a1, 10); p.ink(C(v) + e * (Hw(v) * u0)[:, None], .0040, (.3, .7), dk(V(92, 92, 108)), rg.uniform(.18, .52), 12)
    v = np.linspace(.10, .80, 12); p.ink(C(v) - e * (Hw(v) * .52)[:, None], .0085 + .06 * w, (.2, .8), dk(V(255, 255, 252)), .92, 14)
    if near == 1 and rg.random() < .30: v = rg.uniform(.22, .74); c0 = C(np.array([v]))[0]; hh = float(Hw(v)); p.ink(np.array([c0 + e * hh, c0 + e * hh * .35 + d * .010, c0 + e * hh * .1 - d * .006, c0 - e * hh * .25 + d * .008]), .0050, (0, .8), a=.75)       # трещинка
    if red: p.air(np.array([C(np.array([-.06]))[0] - e * w, C(np.array([-.06]))[0] + e * w]), .05, .018, V(92, 14, 26) * near, .55)
    return b, d, e


def collar(p, b, d, e, w):
    """Десна у корня зуба: блестящий красный валик."""
    a = np.linspace(0, math.pi, 18); f = lambda kx, ky, o=0: b + (np.cos(a) * w * kx)[:, None] * e + (np.sin(a) * w * ky + o)[:, None] * d; q = f(1.52, .92); root = b - d * w * .55; p.ink(q, .017, (0, 0), n=40); p.fill(np.vstack([q, [root - e * w * 1.5, root + e * w * 1.5]]), GUM); p.air(f(1.35, .30, -w * .20), w * .5, w * .22, GUMD, .75); p.air(f(1.10, .62), w * .20, w * .10, GUML, .60); p.ink(f(1.12, .66)[9:16], w * .20, (.4, .5), V(255, 214, 220), .95, 12)


# ---------- форма ----------
UP = cr([(-.605, .370), (-.578, .262), (-.480, .168), (-.335, .104), (-.170, .070), (.0, .058), (.165, .066)], 20)                  # край верхней губы от угла рта к носу
LO = cr([(-.605, .370), (-.578, .462), (-.475, .552), (-.300, .604), (-.100, .606), (.120, .572), (.290, .508), (.418, .440)], 20)   # край нижней губы
UPO = cr([(.165, .066), (.202, .050), (.214, .013), (.188, -.020), (.120, -.026), (.0, -.012), (-.170, .004), (-.335, .042), (-.482, .106), (-.590, .198), (-.660, .300), (-.682, .384)], 18)
LOO = cr([(-.682, .384), (-.650, .486), (-.554, .592), (-.410, .666), (-.216, .698), (.0, .690), (.176, .652), (.322, .592), (.418, .560), (.460, .518), (.456, .470), (.418, .440)], 18)
MOUTH = np.vstack([UP, LO[::-1]]); TOP = [(.120, -.030), (.150, -.064), (.148, -.118), (.106, -.180), (.030, -.228), (-.070, -.260), (-.170, -.306), (-.285, -.352), (-.410, -.384), (-.550, -.394), (-.740, -.356), (-.960, -.258), (-1.220, -.086), (-1.560, .152), (-1.960, .425), (-2.600, .860)]
BOT = [(-2.600, 1.500), (-1.600, 1.260), (-1.100, 1.120), (-.700, 1.030), (-.350, .966), (-.080, .916), (.130, .850), (.290, .768), (.380, .680), (.402, .600), (.418, .560)]; EYE = (-.368, -.130, .104)


def outline(rg):
    a = rs(cr(TOP, 16), 260); b = rs(cr(BOT, 16), 200)
    for q, k in ((a, .0050), (b, .0060)): t = np.linspace(0, 1, len(q)); n = np.interp(t, np.linspace(0, 1, 46), rg.standard_normal(46)); q += nr(q) * (n * k * np.clip(t * 12, 0, 1) * np.clip((1 - t) * 12, 0, 1))[:, None]
    return a, b


def skin(p):
    """Кожа, губы, кость, пятна, шрамы, глаз."""
    rg = p.rg; a, b = outline(rg); body = np.vstack([a, b, LOO[::-1][:40], [(0, .3)], UPO[60:80][::-1]]); m, bb = p.pm(np.vstack([a, b, [(.418, .560), (.418, .440), (.165, .066), (.188, -.020)]])); full = np.zeros((p.H, p.W), np.float32); full[bb[1]:bb[3], bb[0]:bb[2]] = m
    for q in (np.vstack([UPO, [(-.4, .3)]]), np.vstack([LOO, [(-.4, .5)]])): m, bb = p.pm(q); full[bb[1]:bb[3], bb[0]:bb[2]] = np.maximum(full[bb[1]:bb[3], bb[0]:bb[2]], m)
    X, Y = p.grid((0, 0, p.W, p.H)); f = p.f; k = np.clip(.52 + .26 * f + .07 * p.n, 0, 1)[..., None]; col = T1 * (1 - k) + T2 * k; f2 = p.f2; tq = np.clip(.5 * f2, 0, .55)[..., None]; vi = np.clip(-.5 * f2, 0, .55)[..., None]; col = col * (1 - tq) + V(28, 62, 82) * tq; col = col * (1 - vi) + V(50, 46, 88) * vi; dep = ss(.55, 2.30, -X)[..., None]; col = col * (1 - .60 * dep); p.put(full, (0, 0, p.W, p.H), col); p.clip = full
    # крупная светотень аэрографом
    for q, w, bl, a_, c in (([(-.10, -.20), (-.30, -.30), (-.55, -.335), (-.80, -.27)], .10, .055, .55, T3), ([(-1.0, -.13), (-1.4, .14), (-1.9, .48)], .12, .07, .42, T3), ([(-.86, .02), (-.90, .24), (-.86, .46)], .13, .07, .50, T3), ([(.20, .74), (-.05, .82), (-.35, .87), (-.62, .88)], .09, .05, .50, T3), ([(-1.38, .42), (-1.45, .66)], .24, .11, .30, T3),
                            ([(-.52, .02), (-.66, .12), (-.76, .26)], .10, .05, .30, T3), ([(-2.3, 1.0), (-1.5, 1.06), (-.8, .98), (-.3, .93)], .12, .06, .70, T0), ([(-1.02, -.16), (-1.10, .15), (-1.06, .52), (-.92, .78)], .10, .05, .80, T0), ([(.36, .66), (.10, .755), (-.20, .79), (-.50, .75), (-.70, .60)], .055, .028, .85, T0), ([(.16, -.095), (-.05, -.085), (-.25, -.05), (-.45, .02), (-.62, .12)], .050, .026, .70, T0)): p.air(cr(q, 10), w, bl, c, a_)
    folds(p, rg); plate(p, rg); cheek(p, rg); lips(p, rg); eye(p, *EYE); brow(p, rg); studs(p, a); scars(p, rg); scutes(p); spots(p, rg)
    # холодный кант и тёплый свет огонька
    for q, w, a0 in ((a[3:215], .0085, .95), (b[70:], .0065, .62)): n = nr(q); s_ = 1 if n[len(n) // 2, 1] > 0 else -1; s_ = s_ if q is not b[70:] else -s_; rimline(p, q, w, a0)
    p.ink(cr([(.030, -.222), (.106, -.174), (.143, -.116), (.146, -.068)], 10), .0075, (.4, .3), V(255, 190, 96), .85); p.ink(cr([(.140, -.020), (.186, -.012), (.207, .013), (.194, .044)], 10), .0080, (.3, .3), V(255, 196, 108), .85); p.ink(cr([(.404, .450), (.448, .474), (.452, .518), (.414, .552)], 10), .0070, (.3, .5), V(255, 190, 96), .7)
    p.clip = None; m, bb = p.pm(np.vstack([UP, [(.40, .02), (.62, .30)], LO[::-1]])); y = slice(bb[1], bb[3]), slice(bb[0], bb[2]); p.a[y] *= 1 - m; p.c[y] *= (1 - m)[..., None]
    warm(p, .13)


def rimline(p, q, w, a):
    q = rs(q, 160); n = 160
    for k in range(0, n - 4, 4): t = 1 - k / n; v = .35 + .65 * t; p.ink(q[k:k + 6], w * (.7 + .5 * p.rg.random()), (0, 0), RIM * v + T2 * (1 - v), a * (.55 + .45 * t), 8, .05)
    p.air(q, .012, .012, RIM, a * .28, .5)


def warm(p, a, c=LAMP):
    """Отсвет огонька на том, что к нему ближе."""
    X, Y = p.grid((0, 0, p.W, p.H)); d = np.hypot(X - c[0], Y - c[1]); k = (a * np.exp(-(d / .42) ** 1.6) * (1 + .25 * p.n)).clip(0, 1)[..., None]; w = V(255, 176, 72); A = p.a[..., None]; p.c = p.c + (w * A - p.c * w / 255) * k


def folds(p, rg):
    for q, sd, w, dk, d_ in ((((-.735, .34), (-.79, .26), (-.80, .15), (-.76, .05)), 1, .012, .85, .045), (((-.75, .45), (-.82, .40), (-.865, .30), (-.86, .19)), 1, .010, .75, .040), (((-.70, .56), (-.79, .54), (-.86, .47)), 1, .009, .7, .035),
                             (((.345, .735), (.18, .795), (-.05, .835), (-.32, .838), (-.58, .78), (-.74, .66)), -1, .012, .85, .040), (((.16, .845), (-.06, .884), (-.32, .902), (-.60, .872), (-.80, .78)), -1, .011, .80, .036), (((-.25, .952), (-.52, .955), (-.80, .905), (-.98, .81)), -1, .010, .8, .036), (((-.62, 1.0), (-.90, .985), (-1.12, .90)), -1, .009, .7, .034),
                             (((-.90, -.27), (-1.00, -.10), (-1.02, .06)), 1, .010, .7, .045), (((-1.86, .38), (-1.98, .58), (-2.0, .80)), 1, .010, .6, .055),
                             (((.085, -.175), (.060, -.120), (.075, -.075)), 1, .008, .7, .026), (((.0, -.222), (-.030, -.150), (-.012, -.082)), 1, .008, .65, .028), (((-.085, -.225), (-.115, -.160), (-.100, -.075)), 1, .0075, .6, .028), (((-1.25, .86), (-1.55, .92), (-1.90, .90)), -1, .010, .6, .05)): p.fold(cr(q, 14), sd, w, dk, d_)
    for q, sd, w, d_ in ((((-.505, -.095), (-.575, -.105), (-.640, -.150)), 1, .0065, .018), (((-.515, -.060), (-.590, -.052), (-.655, -.075)), 1, .0060, .018), (((-.735, .205), (-.770, .120), (-.755, .030)), 1, .0085, .030), (((-.700, .175), (-.722, .110), (-.708, .050)), 1, .0060, .020), (((-.72, -.10), (-.75, -.155), (-.735, -.215)), 1, .0065, .024)): p.fold(cr(q, 12), sd, w, .60, d_, .35, .018)
    for q in (((-.66, .70), (-.70, .77), (-.69, .83)), ((-.52, .80), (-.55, .85), (-.53, .90)), ((-.20, .80), (-.215, .845), (-.20, .885)), ((.05, .775), (.045, .815), (.06, .85)), ((-.36, .845), (-.375, .88), (-.365, .915)), ((.20, .735), (.20, .765), (.215, .79))): p.fold(cr(q, 10), 1, .0065, .5, .020, .3, .016)
    x, y = .092, -.118; p.soft(blob(x, y, .030, rg, 8, .1, .8), .012, T0, .9); p.fill(blob(x, y, .0125, rg, 8, .1, 1.5, .5), INK); p.ink(cr([(x - .030, y + .014), (x - .018, y - .024), (x + .016, y - .022)], 8), .008)       # ноздря


def plate(p, rg):
    """Жаберная крышка: костяная пластина с рёбрами; за ней красные жабры."""
    for k, x in enumerate((-1.135, -1.215, -1.295)):
        q = cr([(x + .05, .045 + .05 * k), (x - .025, .19 + .03 * k), (x - .02, .35 + .01 * k), (x + .045, .49 - .01 * k)], 12); p.air(q, .050, .022, T0, .85); p.ink(q, .040, (.35, .35), INK); p.ink(q + (.002, 0), .021, (.35, .35), GUMD); p.ink(q + (.005, 0), .010, (.35, .4), GUM); p.ink(q[8:24] + (.010, 0), .0035, (.4, .4), GUML, .8)
    e = cr([(-.800, -.170), (-.925, -.095), (-.990, .060), (-.985, .260), (-.930, .450), (-.820, .610), (-.690, .715)], 16); inn = cr([(-.690, .715), (-.740, .560), (-.800, .380), (-.800, .180), (-.770, .0), (-.800, -.170)], 14); q = np.vstack([e, inn]); p.soft(q, .030, BONE, .26, .20); p.soft(np.vstack([rs(e, 40), rs(e, 40)[::-1] + (.052, 0)]), .010, BONE, .80, .18); p.soft(np.vstack([rs(e, 40) + (.006, 0), rs(e, 40)[::-1] + (.026, 0)]), .006, BONEL, .55, .18)
    for u in np.linspace(.07, .95, 17):                                                                 # рёбра пластины веером
        a, c = at(e, u + rg.uniform(-.02, .02)), at(inn[::-1], u); c = a + (c - a) * (rg.uniform(.75, 1.15) if rg.random() < .5 else rg.uniform(.28, .45)); mid = (a + c) / 2 + (0, .012); p.ink(cr([a, mid, c], 8), .0075, (0, .9), a=.85); p.ink(cr([a, mid, c], 8) + (0, .009), .0045, (.1, .9), BONEL, .40)
    p.fold(e, 1, .017, .95, .060, .60, .018, INK, BONEL, (.12, .15), (.10, .12))
    for u in (.16, .30, .47, .60, .78): x, y = at(e, u) + (.030, .0); p.fill(blob(x, y, .0085, rg, 7, .2), INK, .9); p.ink(cr([(x - .008, y + .009), (x + .001, y + .012), (x + .009, y + .007)], 6), .0035, col=BONEL, a=.7)
    q = at(e, .36); p.ink(np.array([q, q + (.030, .018), q + (.044, .004), q + (.075, .030), q + (.092, .022)]), .010, (0, .8)); p.ink(np.array([q + (.044, .004), q + (.056, -.020)]), .006, (0, .9))         # трещина


def cheek(p, rg):
    """Мелкий рельеф кожи: бугорки с тенью снизу и светом сверху."""
    n = 0
    for _ in range(900):
        x, y = rg.uniform(-2.3, .36), rg.uniform(-.36, 1.02); i, j = int((y - p.o[1]) * p.u), int((x - p.o[0]) * p.u)
        if not (0 <= i < p.H and 0 <= j < p.W) or p.clip[i, j] < 1 or p.f[i, j] < .35 or math.hypot(x - EYE[0], y - EYE[1]) < .16 or (-.72 < x < .5 and -.06 < y < .74): continue
        r = rg.uniform(.004, .0115); a = np.linspace(.15, math.pi - .15, 8); p.ink(np.stack([x + r * np.cos(a), y + r * np.sin(a) * .9], 1), .0042, (.4, .4), INK, .8, 8, 0); a = a + math.pi; p.ink(np.stack([x + r * .7 * np.cos(a), y + r * .7 * np.sin(a)], 1), .0036, (.4, .4), T4, .55, 8, 0); n += 1
        if n > 170: break


def lips(p, rg):
    """Мясистые губы: светлее кожи, поперечные морщинки, блик, крапинки."""
    loop = np.vstack([UPO, LOO]); q = np.vstack([loop, MOUTH[::-1][::1]]); keep = p.clip; band = np.vstack([loop, LO[::-1], UP]); p.ink(loop, .030, (0, 0), wob=.18, n=220); p.fill(np.vstack([loop, LO[::-1], UP]), LIP); m, bb = p.pm(band); c = np.zeros_like(keep); c[bb[1]:bb[3], bb[0]:bb[2]] = m; p.clip = c * keep
    p.air(loop, .020, .012, LIPD, .85); p.air(np.vstack([UP[::-1], LO]), .022, .012, LIPD, .80); mid = np.vstack([(rs(UP[::-1], 80) + rs(UPO, 80)) / 2, (rs(LO, 80) + rs(LOO[::1], 80)) / 2]); p.air(mid + (0, -.006), .016, .012, LIPL, .75); p.air(cr([(-.640, .25), (-.650, .375), (-.615, .48)], 8), .022, .012, LIPL, .60)
    I, O = np.vstack([rs(UP[::-1], 200), rs(LO, 200)]), np.vstack([rs(UPO, 200), rs(LOO, 200)])
    for k in np.r_[rg.integers(4, 396, 120)]:                                                           # морщинки поперёк губы
        a0, a1 = sorted(rg.uniform(.0, 1, 2));
        if a1 - a0 < .2: continue
        j = int(np.clip(k + rg.integers(-5, 6), 0, 399)); A, B = I[k] + (O[k] - I[k]) * a0, I[j] + (O[j] - I[j]) * a1; mm = (A + B) / 2 + rg.uniform(-.006, .006, 2); lt = rg.random() < .42; p.ink(cr([A, mm, B], 6), .0048 if lt else .0058, (.3, .6), LIPL * 1.15 if lt else INK, rg.uniform(.35, .75))
    for k in (12, 30, 47, 372, 356, 338, 388): A, B = I[k], O[k]; p.ink(cr([A + (B - A) * .08, (A + B) / 2 + (.008, 0), A + (B - A) * .95], 8), .0052, (.2, .3), V(214, 226, 244), .75)
    p.clip = keep; p.fold(cr([(-.640, .285), (-.612, .330), (-.606, .372), (-.614, .420), (-.645, .462)], 10), 1, .010, .7, .022, .3, .016, LIPD, LIPL)


def eye(p, x, y, R):
    """Огненный глаз: волокна радужки, щель, блик, тёмная глазница, морщины."""
    rg = p.rg; c = np.array([x, y]); a = np.linspace(0, 2 * math.pi, 60); circ = lambda k, o=(0, 0): c + np.array(o) * R + R * k * np.stack([np.cos(a), np.sin(a)], 1)
    p.soft(circ(1.55), R * .42, T0, .95); p.soft(circ(1.22), R * .16, INK, .9)
    for k, (a0, a1, r0) in enumerate(((20, 150, 1.36), (28, 140, 1.60), (165, 235, 1.42), (172, 228, 1.68), (40, 118, 1.86))): v = np.radians(np.linspace(a0, a1, 14)); p.fold(c + R * r0 * np.stack([np.cos(v) * 1.04, np.sin(v) * .95], 1), -1 if k != 9 else 1, .0085, .6, .020, .50, .014)
    p.soft(circ(1.34), R * .16, V(255, 74, 14), .30, .5); p.fill(circ(1.10), INK); p.fill(circ(.97), V(34, 6, 12)); b = p.bb(p.px(circ(1.0)), 2); X, Y = p.grid(b); g = np.array([.13, .10]) * R; dx, dy = (X - x - g[0]) / R, (Y - y - g[1]) / R; r = np.hypot(dx, dy); th = np.arctan2(dy, dx)
    tab = np.interp(np.linspace(0, 1, 721), np.linspace(0, 1, 150), rg.standard_normal(150)); tb2 = np.interp(np.linspace(0, 1, 721), np.linspace(0, 1, 61), rg.standard_normal(61)); i = ((th + math.pi) / (2 * math.pi) * 720).astype(int); fib = tab[i] * .55 + tb2[i] * .45
    rr = np.clip(r / .80 + .055 * fib * ss(.15, .7, r), 0, 1.2); st = np.array([0, .30, .52, .74, .92, 1.0, 1.2]); cs = np.array([(255, 246, 176), (255, 214, 84), (255, 146, 32), (236, 62, 14), (140, 14, 10), (40, 4, 8), (34, 6, 12)], float); col = np.stack([np.interp(rr, st, cs[:, k]) for k in range(3)], -1).astype(np.float32) * (1 + .16 * fib * ss(.1, .5, r))[..., None].astype(np.float32)
    M, _ = p.pm(circ(.94), b); p.put(M * (r < .84), b, np.clip(col, 0, 255)); C2 = c + g; v = np.linspace(-1, 1, 24); sl = np.vstack([np.stack([.115 * (1 - v ** 2) ** .8, v * .66], 1), np.stack([-.115 * (1 - v ** 2) ** .8, v * .66], 1)[::-1]]) @ np.array([[math.cos(.16), math.sin(.16)], [-math.sin(.16), math.cos(.16)]]); p.ink(C2 + sl * R, .0075, (0, 0), V(255, 236, 130), .8, 50); p.fill(C2 + sl * R, INK)
    for _ in range(9): t = rg.uniform(2.2, 4.4); q = np.array([(math.cos(t + s_ * .10 * rg.uniform(-1, 1)), math.sin(t + s_ * .10 * rg.uniform(-1, 1))) for s_ in (0, .5, 1)]) * np.array([[.95], [.86], [.76]]); p.ink(c + q * R, .0038, (0, .9), V(214, 30, 30), .8)
    p.fill(cr([C2 + R * np.array(v) for v in ((-.40, -.44), (-.22, -.52), (-.14, -.36), (-.28, -.24), (-.42, -.30))], 6, True), V(255, 252, 240)); p.fill(blob(*(C2 + R * np.array([.30, .34])), R * .07, rg, 7, .1), V(255, 230, 190), .85)
    v = np.radians(np.linspace(14, 168, 24)); lo = c + R * np.stack([np.cos(v) * 1.02, np.sin(v) * 1.00], 1); li = c + R * np.stack([np.cos(v) * 1.02, .40 + np.sin(v) * .34], 1); p.fill(np.vstack([lo, li[::-1]]), T2); p.air(li, .010, .006, T4, .8); p.ink(li, .013, (.1, .1)); p.ink(lo, .015, (.1, .1))


def brow(p, rg):
    """Костяная бровь с шипами: тяжёлая, злая, со сколами."""
    up_ = cr([(-.050, -.150), (-.110, -.215), (-.215, -.268), (-.345, -.318), (-.480, -.318), (-.585, -.262)], 14); lo_ = cr([(-.585, -.262), (-.505, -.240), (-.420, -.222), (-.330, -.190), (-.235, -.140), (-.140, -.108), (-.050, -.150)], 14); q = np.vstack([up_, lo_])
    p.soft(lo_ + (0, .018), .014, INK, .9);
    for u, L, w in ((.36, .080, .026), (.53, .118, .031), (.70, .105, .028), (.86, .070, .022)): x, y = at(up_, u); horn(p, (x, y + .016), -122 + 26 * u - 18, L, w)
    p.ink(np.vstack([q, q[:4]]), .024, (0, 0), n=140); p.fill(q, BONE); keep = p.clip; m, bb = p.pm(q); c = np.zeros_like(keep); c[bb[1]:bb[3], bb[0]:bb[2]] = m; p.clip = c * keep
    p.air(lo_, .045, .018, BONED, .9); p.air(up_ + (0, .016), .016, .008, BONEL, .85);
    for u in np.linspace(.05, .95, 16): a, c_ = at(up_, u), at(lo_[::-1], u + rg.uniform(-.06, .06)); k = rg.uniform(.35, .9); f = rg.random() < .5; s0, s1 = (a, a + (c_ - a) * k) if f else (c_, c_ + (a - c_) * k); p.ink(cr([s0, (s0 + s1) / 2 + rg.uniform(-.008, .008, 2), s1], 6), .0065, (0, .9), a=.8); p.ink(cr([s0, (s0 + s1) / 2, s1], 6) + (.006, .002), .0035, (.1, .9), BONEL, .5)
    p.clip = keep


def studs(p, a):
    """Костяные шипы по лбу и носу: ломают гладкий силуэт."""
    for x, L, w, g in ((-.335, .085, .026, -74), (-.235, .110, .030, -66), (-.135, .088, .026, -60), (-.045, .066, .022, -54), (.040, .046, .018, -46)): k = int(np.argmin(abs(a[:, 0] - x))); b = a[k] + (0, .016); p.soft(blob(b[0], b[1] + .012, w * 1.5, p.rg, 9, .1, .6), .008, T0, .8); horn(p, b, g, L, w); v = np.linspace(.1, math.pi - .1, 12); q = b + np.stack([np.cos(v) * w * 1.35, np.sin(v) * w * .55 + .004], 1); p.ink(q, .0085, (.2, .2)); p.ink(q + (0, .009), .004, (.3, .3), T4, .8)


def horn(p, b, ang, L, w):
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))]); e = np.array([-d[1], d[0]]); t = np.linspace(0, 1, 18)[:, None]; m = np.array(b) + d * L * t + e * .16 * L * t ** 2; h = w * (1 - t) ** .8; q = np.vstack([m - e * h, (m + e * h)[::-1]]); k = p.clip; p.clip = None; p.ink(q, .018, (0, 0), n=50); p.fill(q, BONE); p.fill(np.vstack([m + e * h * .1, (m + e * h)[::-1]]), BONED); p.ink((m - e * h * .55)[2:14], .006, (.1, .8), BONEL, .95)
    for v in (.12, .26, .42): i = int(v * 17); p.ink(np.array([(m - e * h)[i], m[i] + d * .006, (m + e * h)[i]]), .0045, (0, 0), a=.8)
    p.clip = k


def scutes(p):
    """Костяная броня вдоль спины: гранёные щитки с шипом назад, крупные вперемежку с мелкими."""
    T = np.array(TOP); rg = np.random.default_rng(4)
    for k, x in enumerate(-np.array([.80, .895, 1.005, 1.10, 1.215, 1.32, 1.44, 1.545, 1.675, 1.785, 1.92, 2.04, 2.18, 2.31])):
        y = float(np.interp(-x, -T[5:, 0], T[5:, 1])); y2 = float(np.interp(-x + .08, -T[5:, 0], T[5:, 1])); g = math.atan2(y2 - y, -.08); d = np.array([math.cos(g), math.sin(g)]); e = np.array([d[1], -d[0]]); e = e if e[1] > 0 else -e; big = k % 2 == 0; r = (.064 if big else .036) * (1 - .012 * k); c = np.array([x, y]) + e * (.074 if big else .062) ; dm = 1 - .038 * k
        P = [c + d * r * u + e * r * v for u, v in ((1.05, .10), (.35, -.82), (-.55, -.70), (-1.0, .02), (-.45, .78), (.45, .74))]; P = [q + rg.uniform(-.10, .10, 2) * r for q in P]; tip = c + d * r * .95 - e * r * .15 if False else c + d * r * .42 - e * r * .10; p.soft(np.array(P) + e * r * .30, .012, INK, .95); p.ink(np.array(P + P[:2]), .017 if big else .013, (0, 0), n=60, wob=.1)
        for i, t in enumerate((.98, 1.34, 1.12, .74, .46, .58)): p.fill(np.array([P[i], P[(i + 1) % 6], tip]), BONE * t * .86 * dm)
        for i in range(6): p.ink(np.array([P[i], P[i] * .4 + tip * .6, tip]), .0052, (0, .3), a=.9); 
        p.ink(np.array([P[1], P[1] * .4 + tip * .6, tip]) + d * .004, .0042, (.1, .3), BONEL * dm, .95); p.ink(np.array([P[1] * .92 + tip * .08, P[2] * .92 + tip * .08]), .0050, (.1, .2), RIM * dm, .8); p.fill(blob(*tip, r * .10, rg, 7, .1), BONEL * dm)
        for _ in range(3 if big else 1): i = rg.integers(0, 6); q = P[i] * .45 + P[(i + 1) % 6] * .25 + tip * .30; p.ink(np.array([q, q + rg.uniform(-.25, .25, 2) * r]), .0042, (.1, .7), a=.7)


def scars(p, rg):
    for q, n in ((((-.600, -.120), (-.655, -.030), (-.690, .080), (-.735, .190)), 7), (((-1.46, .30), (-1.60, .43), (-1.68, .62)), 6)):
        q = rs(cr(q, 14), 60); p.air(q, .030, .014, V(74, 24, 38), .7); p.ink(q, .021, (.25, .3)); p.ink(q, .0095, (.25, .3), V(206, 104, 112)); e = nr(q)
        for u in np.linspace(.12, .88, n): i = int(u * 59); k = rg.uniform(.022, .032); s0, s1 = q[i] - e[i] * k + (0, rg.uniform(-.006, .006)), q[i] + e[i] * k; p.ink(np.array([s0, (s0 + s1) / 2, s1]), .0095, (.1, .1)); p.ink(np.array([s0, (s0 + s1) / 2, s1]) + (-.002, -.003), .0032, (.2, .2), V(196, 206, 220), .7); [p.fill(blob(*v, .0060, rg, 6, .1), INK) for v in (s0, s1)]
    for x, y, a, L in ((-.86, -.225, 115, .10), (-.82, -.235, 112, .13), (-.785, -.245, 116, .09), (-1.95, .66, 60, .16), (-1.91, .645, 62, .20), (-1.865, .64, 61, .13), (-.30, .775, 170, .10), (-.28, .795, 172, .13)): d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * L; q = np.array([(x, y), np.array([x, y]) + d * .5 + (.004, 0), np.array([x, y]) + d]); p.ink(q, .0095, (.3, .6)); p.ink(q + (.004, .001), .0040, (.3, .6), T4, .8)


def spots(p, rg):
    """Золотые огоньки кожи: под глазом, на лбу и цепочкой по боку. Плюс крапинки двух видов."""
    for x, y, r, sq, rot in ((-.500, .018, .020, .8, .3), (-.452, -.002, .013, .9, 0), (-.408, .003, .018, .75, -.4), (-.352, -.006, .011, .9, 0), (-.300, -.020, .019, .8, -.5), (-.250, -.036, .012, .9, 0), (-.205, -.050, .017, .75, -.3), (-.155, -.063, .010, .9, 0), (-.560, .062, .014, .8, .6), (-.545, -.020, .010, .9, 0), (-.610, .118, .018, .75, .9), (-.655, .195, .012, .8, .9),
                             (-.640, -.268, .024, .75, .1), (-.705, -.232, .014, .85, 0), (-.600, -.310, .012, .9, 0), (-.728, -.292, .017, .8, .2), (-.668, -.205, .010, .9, 0), (.035, -.178, .010, .85, .6), (.010, -.120, .008, .9, 0)): gold(p, x, y, r, sq, rot)
    for k, x in enumerate(np.linspace(-1.06, -2.30, 12)): y = float(np.interp(-x, -np.array(TOP)[5:, 0], np.array(TOP)[5:, 1])); gold(p, x, y + .185 + .020 * math.sin(k * 2.3), (.034, .017, .028, .015, .038, .020)[k % 6] * (1 - .02 * k), .72, .55, dim=1 - .035 * k)
    for x, y, r in ((-1.30, .74, .030), (-1.38, .80, .017), (-1.22, .82, .020), (-1.75, .82, .026), (-1.84, .77, .014), (-.86, .86, .020), (-.93, .90, .012)): gold(p, x, y, r, .75, .3, dim=.88)
    n = 2600; q = np.stack([rg.uniform(-2.45, .45, n), rg.uniform(-.40, 1.08, n)], 1); i = ((q[:, 1] - p.o[1]) * p.u).astype(int).clip(0, p.H - 1); j = ((q[:, 0] - p.o[0]) * p.u).astype(int).clip(0, p.W - 1); f = p.f3[i, j]; keep = (f + rg.normal(0, .5, n) > .55) & (np.hypot(q[:, 0] - EYE[0], q[:, 1] - EYE[1]) > .15); q = q[keep]; h = len(q) // 2
    p.dots(q[:h], rg.uniform(.0028, .0068, h), V(150, 172, 204), rg.uniform(.18, .46, h)); k = len(q) - h; p.dots(q[h:], rg.uniform(.0014, .0030, k), V(196, 226, 255), rg.uniform(.55, 1, k))


TU = ((.10, .070, 77), (.195, .115, 82), (.295, .190, 86), (.400, .135, 92), (.505, .270, 94), (.610, .165, 90), (.715, .330, 96), (.825, .190, 92), (.930, .300, 89))
TL = ((.09, .070, -72), (.180, .125, -76), (.275, .200, -82), (.375, .135, -88), (.470, .275, -85), (.575, .165, -83), (.675, .335, -80), (.775, .205, -77), (.872, .360, -76), (.962, .440, -72))
WD = lambda L: .0165 + .088 * L


def gums(p, q, side, T):
    """Дёсны одним мясистым валиком: у корня каждого зуба бугор, губа лежит сверху. T — зубы (корень, куда растёт, поперёк, толщина)."""
    rg = p.rg; e = nr(q) * side; lim = side_of(p, q, side)
    a = np.linspace(0, 2 * math.pi, 30); mound = lambda b, d, e_, w, k=1.0: b + (np.cos(a) * w * 1.42 * k)[:, None] * e_ + (np.sin(a) * w * 1.02 * k)[:, None] * d - d * w * .10
    U = np.zeros((p.H, p.W), np.float32); m, bb = p.sm(q + e * .010, np.interp(np.linspace(0, 1, len(q)), [0, .08, .95, 1], [.020, .046, .050, .040])); U[bb[1]:bb[3], bb[0]:bb[2]] = m
    for t in T: m, bb = p.pm(mound(*t)); y = slice(bb[1], bb[3]), slice(bb[0], bb[2]); U[y] = np.maximum(U[y], m)
    U = np.minimum(U, lim); d = cv2.distanceTransform((U < .5).astype(np.uint8), cv2.DIST_L2, 5) / p.u; full = 0, 0, p.W, p.H; keep = p.clip; p.clip = lim; p.put(np.clip((.0125 - d) * p.u + .5, 0, 1), full, INK); p.clip = None; p.put(U, full, GUM); p.clip = U
    n = np.interp(p.f, [-2, 2], [0, 1])[..., None].astype(np.float32); p.put(np.full((p.H, p.W), .35, np.float32), full, V(118, 8, 34) * (1 - n) + V(206, 34, 62) * n); p.air(q + e * .002, .020, .012, GUMD, .95)
    for b, d_, e_, w in T:
        v = np.linspace(.12, math.pi - .12, 18); ar = lambda kx, ky, o=0.0: b + (np.cos(v) * w * kx)[:, None] * e_ + (np.sin(v) * w * ky + o * w)[:, None] * d_
        p.air(ar(1.36, .95), .012, .007, GUMD, .75); p.air(ar(.95, .52), w * .34, w * .16, GUML, .62); p.ink(ar(1.02, .60)[10:17], w * .24, (.4, .5), V(255, 226, 230), .95, 12); p.ink(ar(1.02, .60)[4:7], w * .14, (.5, .5), V(255, 200, 208), .7, 8)
        for s_ in (-1, 1): p.ink(np.array([b + e_ * s_ * w * 1.46 + d_ * w * .5, b + e_ * s_ * w * 1.50 - d_ * w * .1, b + e_ * s_ * w * 1.42 - d_ * w * .9]), .0075, (.2, .7), V(40, 2, 10))
    p.clip = keep; p.ink(q, .0125, (.05, .02), wob=.15, n=120)


def side_of(p, q, side):
    """Маска: всё, что внутри пасти от края губы q."""
    reg = np.vstack([q, [q[-1] + (.5, -.10 * side), (1.5, 3.0 * side), (-2.4, 3.0 * side), (-2.4, q[0][1])]]); m, bb = p.pm(reg); lim = np.zeros((p.H, p.W), np.float32); lim[bb[1]:bb[3], bb[0]:bb[2]] = m; return lim


def jaw(p, q, T, side, off, bend):
    """Зубы одной челюсти, поверх корней — десна."""
    p.clip = side_of(p, q, side); R = [stake(p, at(q, u) + (0, off), a, L, WD(L), bend * (-1 if k % 3 else 1)) + (WD(L),) for k, (u, L, a) in enumerate(T)]; p.clip = None; gums(p, q, side, R)


def up(p): jaw(p, UP, TU, 1, .012, .055); warm(p, .16)
def low(p): jaw(p, LO, TL, -1, -.012, .065); warm(p, .16)


def inside(p):
    """Глотка: красное из глубины уходит в чёрное; рёбра нёба, язык, дальний ряд зубов."""
    rg = p.rg; m, bb = p.pm(np.vstack([UP - (0, .02), LO[::-1] + (0, .02)])); full = np.zeros((p.H, p.W), np.float32); full[bb[1]:bb[3], bb[0]:bb[2]] = m; X, Y = p.grid((0, 0, p.W, p.H)); r = np.hypot(X + .60, (Y - .37) * 1.05); fade = (1 - ss(.36, .80, r)); g = p.n
    k = ss(.06, .34, r + .012 * g)[..., None]; c1 = V(18, 2, 7) * (1 - k) + V(118, 10, 30) * k; k2 = ss(.34, .95, r)[..., None]; col = c1 * (1 - k2) + V(22, 3, 8) * k2; p.put(full * fade, (0, 0, p.W, p.H), col); p.clip = full * fade
    for r0 in np.linspace(.17, .80, 10): a = np.linspace(-.62, .62, 26); q = np.stack([-.60 + r0 * np.cos(a), .37 + r0 * np.sin(a) / 1.05], 1); p.ink(q, .013, (.25, .25), V(30, 2, 8), .9); p.ink(q + (.009, 0), .0052, (.3, .3), V(196, 34, 54), .55)
    p.clip = full; [stake(p, at(UP, u) + (0, .004), 86, L, .013 + .085 * L, .05, .46, False) for u, L in ((.25, .10), (.36, .13), (.47, .15), (.585, .16), (.70, .15), (.815, .17), (.92, .13))]; [stake(p, at(LO, u) - (0, .004), -78, L, .013 + .085 * L, .05, .46, False) for u, L in ((.235, .11), (.34, .15), (.44, .15), (.545, .18), (.65, .17), (.755, .19), (.86, .19))]
    t = cr([(-.60, .43), (-.44, .425), (-.27, .455), (-.10, .455), (.05, .420), (.16, .375)], 12); n = len(t); w = np.interp(np.linspace(0, 1, n), [0, .3, .75, 1], [.085, .070, .048, .008]); e = nr(t); q = np.vstack([t - e * w[:, None], (t + e * w[:, None])[::-1]]); p.ink(np.vstack([q, q[:3]]), .020, (0, 0), n=120); p.fill(q, V(134, 16, 36)); m, bb = p.pm(q); c = np.zeros((p.H, p.W), np.float32); c[bb[1]:bb[3], bb[0]:bb[2]] = m; p.clip = c * full; p.air(t + e * (w * .6)[:, None], .035, .014, V(66, 4, 16), .85); p.air(t - e * (w * .55)[:, None], .014, .008, V(232, 84, 98), .6); p.ink(t[4:-6], .0075, (.2, .5), V(52, 2, 12)); p.ink((t - e * (w * .62)[:, None])[8:-10], .0065, (.4, .6), V(255, 190, 196), .8)
    for _ in range(46): i = rg.integers(3, n - 8); v = t[i] + e[i] * w[i] * rg.uniform(-.75, .75); p.fill(blob(*v, rg.uniform(.003, .0055), rg, 6, .1), V(204, 56, 74), .8)
    p.clip = None


def web(p, B, T, seed=3, streaks=22, holes=(), spine=.034, dark=.13):
    """Рваный плавник: лучи-шипы, золотистая перепонка со штрихами, у корня темно, край в лохмотьях. B — корни лучей, T — концы."""
    rg = np.random.default_rng(seed); B, T = np.array(B, float), np.array(T, float); n = len(B); out = []
    for k in range(n - 1):
        a, b = T[k], T[k + 1]; ba, bb_ = B[k], B[k + 1]; deep = rg.uniform(.34, .58); j = rg.integers(5, 8)
        for i in range(j): u = i / j; v = 1 - deep * math.sin(math.pi * min(1, u * 1.02)) ** .8 + (rg.uniform(-.13, .07) if i % 2 else rg.uniform(.0, .10)) * (i > 0); r0 = ba * (1 - u) + bb_ * u; r1 = a * (1 - u) + b * u; out.append(r0 + (r1 - r0) * v)
    edge_ = np.vstack([out, [T[-1]]]); poly = np.vstack([edge_, B[::-1]]); p.ink(np.vstack([poly, poly[:1]]), .017, (0, 0), n=max(200, 40 * n), wob=.2); p.fill(poly, V(120, 88, 32)); m, bb = p.pm(poly); c = np.zeros((p.H, p.W), np.float32); c[bb[1]:bb[3], bb[0]:bb[2]] = m; p.clip = c
    p.air(edge_, .070, .030, V(214, 170, 82), .75, .35); p.air(B, dark * 2.0, dark * .42, V(16, 20, 32), 1.0, .25); p.air((B * .62 + T * .38), .05, .035, V(64, 46, 22), .55)
    for k in range(n - 1):
        for i in range(streaks):
            u = (i + rg.uniform(.1, .9)) / streaks; v0, v1 = sorted(rg.uniform(.05, 1.0, 2)); v1 = max(v1, min(1, v0 + .3)); r0 = B[k] * (1 - u) + B[k + 1] * u; r1 = T[k] * (1 - u) + T[k + 1] * u; s0, s1 = r0 + (r1 - r0) * v0, r0 + (r1 - r0) * v1; w_ = rg.random(); mid = (s0 + s1) / 2 + rg.uniform(-.007, .007, 2)
            p.ink(cr([s0, mid, s1], 6), .0062 if w_ < .5 else .0048, (.25, .6), INK if w_ < .5 else V(250, 226, 160) if w_ < .78 else V(176, 128, 44), rg.uniform(.45, .95))
    p.clip = None
    for k, u, v, r in holes: r0 = B[k] * (1 - u) + B[k + 1] * u; r1 = T[k] * (1 - u) + T[k + 1] * u; h = r0 + (r1 - r0) * v; g = math.atan2(*(r1 - r0)[::-1]); q = blob(*h, r, rg, 9, .35, .55, g); m, bb = p.pm(q); y = slice(bb[1], bb[3]), slice(bb[0], bb[2]); p.a[y] *= 1 - m; p.c[y] *= (1 - m)[..., None]; p.ink(np.vstack([q, q[:3]]), .0095, (0, 0), wob=.3, n=40)
    for a, b in zip(B, T): d = b - a; e = np.array([-d[1], d[0]]) / np.hypot(*d); q = cr([a, a + d * .5 + e * .020, b + d * .10 + e * .004], 12); p.ink(q, spine, (0, .95), wob=.04); p.ink(q, spine * .60, (0, .95), T3, wob=.04); p.ink(q - e * spine * .10, spine * .20, (.05, .9), RIM, .85); [p.ink(np.array([q[i] - e * spine * .28 * (1 - i / len(q)), q[i] + e * spine * .28 * (1 - i / len(q))]), .0045, (0, 0), a=.7) for i in range(4, len(q) - 8, 4)]


def back(p):
    """Спинной плавник с порванной перепонкой и усы под подбородком."""
    X = -np.array([.64, .75, .87, 1.0, 1.14, 1.29, 1.45]); T = np.array(TOP); B = np.stack([X, np.interp(-X, -T[5:, 0], T[5:, 1])], 1); H = np.array([(-.085, -.200), (-.135, -.315), (-.165, -.300), (-.180, -.250), (-.180, -.195), (-.170, -.140), (-.150, -.085)]); web(p, B + (0, .035), B + H, 5, 15, ((1, .55, .55, .020), (3, .45, .50, .017)), .032, .055)
    for x, y, L, k in ((.255, .765, .13, 0), (.150, .820, .20, 1), (.030, .866, .15, 0), (-.090, .895, .22, 1), (-.215, .925, .15, 0), (-.340, .945, .19, 1)):
        q = cr([(x, y - .03), (x - .018, y + L * .35), (x - .062, y + L * .72), (x - .046, y + L)], 10); p.ink(q, .038, (0, .9), wob=.05); p.ink(q, .024, (0, .9), T2, wob=.05); p.ink(q + (-.004, 0), .0055, (.05, .9), RIM, .75); [p.ink(np.array([q[i] - (.010, 0), q[i] + (.010, .002)]) , .0045, (0, 0), a=.7) for i in (4, 8, 12, 16)]; p.fill(blob(*q[-1], .0085, p.rg, 7, .05), GOLD); p.fill(blob(*q[-1], .0045, p.rg, 7, .05), GOLDL)


def paw(p):
    """Грудной плавник поверх бока: веер золотистых лучей."""
    n = 9; A = np.radians(np.linspace(176, 106, n)); L = np.array((.42, .56, .50, .60, .52, .57, .46, .47, .33)); B = cr([(-1.075, .545), (-1.045, .620), (-1.005, .690), (-.950, .745)], 8); B = rs(B, n); T = B + np.stack([np.cos(A), np.sin(A)], 1) * L[:, None]
    p.soft(np.vstack([B, T[::-1]]) + (.02, .045), .030, V(3, 5, 10), .70); web(p, B, T, 9, 13, ((2, .5, .62, .022), (5, .4, .66, .018), (6, .6, .50, .014)), .026, .075); q = rs(B, 40) + (.012, -.004); p.fold(q, -1, .014, .9, .030, .7, .016)


def drool(p, S=((2, .085), (4, .130), (6, .060), (8, .100))):
    """Слюна стекает с верхних клыков: тонкая струйка и капля на конце."""
    for k, h in S:
        u, L, a = TU[k]; g = math.radians(a); t = at(UP, u) + (0, .012) + L * .97 * np.array([math.cos(g), math.sin(g)]); q = rs(np.array([t - (0, .010), t + (.003, h * .5), t + (.001, h)]), 24); w = np.interp(np.linspace(0, 1, 24), [0, .25, .8, 1], [.0085, .0036, .0030, .0060]); x, bb = p.sm(q, w); p.put(x, bb, V(196, 214, 234), .72); p.ink(q - (.0012, 0), .0022, (.1, .1), V(255, 255, 255), .8)
        y = q[-1] + (0, .008); v = np.linspace(0, 2 * math.pi, 26); d = np.stack([y[0] + .0085 * np.sin(v) * (1 - .35 * np.cos(v)), y[1] - .0135 * np.cos(v)], 1); p.ink(np.vstack([d, d[:2]]), .0045, (0, 0), V(40, 48, 66), .8); p.fill(d, V(196, 214, 234), .92); p.fill(blob(y[0] - .0028, y[1] + .001, .0030, p.rg, 6, .05), V(255, 255, 255))


def lure(p, c=LAMP, r=.076):
    """Удочка из костяных члеников с шипами и огонёк."""
    rg = p.rg; q = rs(cr([(-.500, -.340), (-.525, -.500), (-.455, -.648), (-.290, -.738), (-.070, -.746), (.170, -.690), (.375, -.584), (.482, -.452)], 16), 120); n = len(q); t = np.linspace(0, 1, n); w = np.interp(t, [0, .06, .2, 1], [.085, .066, .047, .020]); e = nr(q); e = e * (1 if e[60, 1] < 0 else -1)
    for u, L in ((.10, .045), (.20, .050), (.31, .046), (.43, .042), (.56, .036), (.70, .030), (.84, .024)): i = int(u * n); d = e[i] * .9 - (q[i + 1] - q[i]) / np.hypot(*(q[i + 1] - q[i])) * .45; b = q[i] + e[i] * w[i] * .35; k = np.array([b, b + d * L * .55 + (.002, 0), b + d * L]); p.ink(k, .030, (0, .95), wob=0); p.ink(k, .016, (0, .95), BONE, wob=0)
    p.ink(q, .001 + 0, (0, 0)) if False else None; m, bb = p.sm(q, w + .020); p.put(m, bb, INK); m, bb = p.sm(q, w); p.put(m, bb, T2); full = np.zeros((p.H, p.W), np.float32); full[bb[1]:bb[3], bb[0]:bb[2]] = m; p.clip = full; p.air(q - e * (w * .42)[:, None], .018, .007, T0, .9); p.air(q + e * (w * .22)[:, None], .010, .005, T4, .75)
    for i in range(5, n - 4, 6): k = q[i] + e[i] * w[i] * .5, q[i] - e[i] * w[i] * .5; mid = (k[0] + k[1]) / 2 + (q[i + 1] - q[i]) * .9; p.ink(cr([k[0], mid, k[1]], 6), .0070, (0, 0), a=.95); p.ink(cr([k[0], mid, k[1]], 6) + (q[i + 1] - q[i]) * .9, .0032, (.2, .5), RIM, .55)
    p.clip = None; p.ink(q[6:] + (e * (w * .46)[:, None])[6:], .0055, (.05, .1), RIM, .85, 90)
    for a, L in ((-150, .09), (-172, .12), (-120, .07), (-60, .07), (-32, .10), (-12, .085)): d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); s0 = q[3] + d * .03 + (0, .02); k = cr([s0, s0 + d * L * .45 + (0, -.012), s0 + d * L * .75 + (0, .008), s0 + d * L + (0, -.020)], 8); p.ink(k, .022, (0, .9), wob=.05); p.ink(k, .012, (0, .9), T3, wob=.05)
    lamp(p, np.array(c), r)


def lamp(p, c, r):
    """Огонёк: живая капля — золото у горлышка, белый жар внизу, прожилки, усики со светом."""
    rg = p.rg; a = np.linspace(0, 2 * math.pi, 70); X, Y = p.grid((0, 0, p.W, p.H)); d = np.hypot(X - c[0], Y - c[1] - r * .1)
    for R_, k in ((2.7, .055), (2.0, .10), (1.45, .22)): p.put(np.clip((r * R_ - d) * p.u + .5, 0, 1), (0, 0, p.W, p.H), V(255, 158, 44), k)
    q = np.stack([c[0] + r * np.sin(a) * (1 - .30 * np.cos(a) * (np.cos(a) > 0)), c[1] - r * 1.06 * np.cos(a) - r * .22 * np.maximum(np.cos(a), 0) ** 3], 1); p.ink(np.vstack([q, q[:2]]), .024, (0, 0), wob=.05, n=90); m, bb = p.pm(q); X, Y = p.grid(bb); v = (Y - c[1]) / r; g = p.n[bb[1]:bb[3], bb[0]:bb[2]]; k = np.clip(ss(-1.15, .35, v + .06 * g), 0, 1)[..., None]; col = V(206, 116, 16) * (1 - k) + V(255, 214, 96) * k; k = ss(-.25, .80, v + .06 * g)[..., None]; p.put(m, bb, col * (1 - k) + V(255, 253, 236) * k)
    f = np.zeros((p.H, p.W), np.float32); f[bb[1]:bb[3], bb[0]:bb[2]] = m; p.clip = f
    for _ in range(26): y = rg.uniform(-1.0, .9); x0 = rg.uniform(-.9, .3); L = rg.uniform(.25, .7); p.ink(cr([c + r * np.array([x0, y]), c + r * np.array([x0 + L / 2, y + .07]), c + r * np.array([x0 + L, y + .02])], 5), .0038, (.4, .6), V(166, 84, 8), rg.uniform(.35, .8) * (1 if y < .2 else .45))
    p.air(np.array([c + r * np.array(v) for v in ((-.62, -.30), (-.66, .10), (-.44, .52))]), .014, .005, V(255, 255, 250), .9); p.clip = None
    b = c + (0, -r * 1.10)
    for a_ in (-62, -26, 8, 40, 68): d = np.array([math.sin(math.radians(a_)), math.cos(math.radians(a_))]); k = cr([b + (0, -.012), b + d * r * .42, b + d * r * .80 + (d[0] * .010, .004)], 8); p.ink(k, .030, (0, .9), wob=0); p.ink(k, .017, (0, .9), T2, wob=0); p.ink(k + (-.002, 0), .0045, (.1, .8), RIM, .8)
    for x, L, s_ in ((-.46, .080, -1), (-.16, .125, -1), (.16, .105, 1), (.46, .070, 1)): s0 = c + r * np.array([x, .96]); k = cr([s0, s0 + (s_ * .010, L * .35), s0 + (s_ * .004, L * .7), s0 + (s_ * .016, L)], 8); p.ink(k, .0115, (0, .5), INK); p.ink(k, .0062, (0, .5), V(255, 196, 84)); p.fill(blob(*k[-1], .0075, rg, 7, .05), V(255, 240, 180))


LAYERS = ("back", "lure", "inside", "skin", "paw", "low", "up", "drool")


def layers(u, seed=11, keep=True):
    """Слои рыбы (цвет уже умножен на прозрачность). Готовое лежит в out/cache, пока код рисунка не менялся."""
    from pathlib import Path; import hashlib
    h = hashlib.md5(Path(__file__).read_bytes().split(b"def layers(")[0] + f"{u} {seed}".encode()).hexdigest()[:10]; f = Path(__file__).parent / "out" / "cache" / f"angler_{u}_{h}.npz"
    if keep and f.exists(): z = np.load(f); return {k: z[k].astype(np.float32) for k in LAYERS}
    L = {}
    for k in LAYERS: p = Pt(u, seed); globals()[k](p); L[k] = np.dstack([np.clip(p.c, 0, 255), p.a * 255])
    if keep: f.parent.mkdir(exist_ok=True); [g.unlink() for g in f.parent.glob(f"angler_{u}_*.npz")]; np.savez(f, **{k: np.clip(v + .5, 0, 255).astype(np.uint8) for k, v in L.items()})
    return L


_q = lambda q: (np.hypot(*(q - HINGE).T), np.degrees(np.arctan2(*(q - HINGE).T[::-1])))


def bend(im, u, jaw=0.0, nod=0.0):
    """Кожа гнётся веером вокруг сустава: jaw — на сколько градусов поднята нижняя челюсть, nod — на сколько запрокинута голова. Горло сжимается, спина стоит."""
    if not jaw and not nod: return im
    H, W = im.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x = ((xx + .5) / u + BOX[0] - HINGE[0]).astype(np.float32); y = ((yy + .5) / u + BOX[1] - HINGE[1]).astype(np.float32); r = np.hypot(x, y); th = np.degrees(np.arctan2(y, x)); R = np.linspace(0, 3, 181); ts = np.linspace(-180, 180, 1441); lut = np.zeros((181, 1441), np.float32)
    (ru, tu), (rl, tl) = _q(UP[2:]), _q(LO[2:]); iu, il = np.argsort(ru), np.argsort(rl)
    for i, v in enumerate(R):
        a, b = np.interp(v, ru[iu], tu[iu]) + 1.5, np.interp(v, rl[il], tl[il]) - 1.5; D = np.where(ts >= b, -jaw * (1 - ss(46, 135, ts)), np.where(ts <= a, -nod * (1 - ss(82, 168, -ts)), np.interp(ts, [a, b], [-nod, -jaw]))); lut[i] = np.interp(ts, ts + D, ts)
    g = cv2.remap(lut, (th + 180) * 4, r * 60, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); g = np.radians(g); return cv2.remap(im, ((HINGE[0] + r * np.cos(g) - BOX[0]) * u - .5).astype(np.float32), ((HINGE[1] + r * np.sin(g) - BOX[1]) * u - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def spin(im, u, deg, c=HINGE):
    if not deg: return im
    x, y = (np.array(c) - BOX[:2]) * u - .5; return cv2.warpAffine(im, cv2.getRotationMatrix2D((float(x), float(y)), deg, 1), im.shape[1::-1], flags=cv2.INTER_LINEAR)


def pose(L, u, jaw=0.0, nod=0.0, sway=0.0):
    """Два набора слоёв: за шарами и перед шарами."""
    b = lambda k: bend(L[k], u, jaw, nod); return [b("back"), b("inside")], [spin(spin(L["lure"], u, nod), u, sway, (-.50, -.36)), b("skin"), b("paw"), spin(L["low"], u, jaw), spin(L["up"], u, nod), spin(L["drool"], u, nod)]


def stamp(f, im, u, c, R, a=1.0):
    """Слой рыбы → кадр f: центр круга c, радиус R (кратный размер сводится с усреднением)."""
    k = R / u; x0, y0 = c[0] + BOX[0] * R, c[1] + BOX[1] * R; M = np.array([[1 / k, 0, -(x0) / k + .5 / k - .5], [0, 1 / k, -(y0) / k + .5 / k - .5]], np.float32); src = cv2.GaussianBlur(im, (0, 0), .30 / k) if k < .8 else im
    q = cv2.warpAffine(src, M, f.shape[1::-1], flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); m = q[..., 3:] / 255 * a; f[:] = f * (1 - m) + q[..., :3] * a; return f


def look(u=560, f=None, **kw):
    import time; from PIL import Image; t = time.time(); L = layers(u); A, B = pose(L, u, **kw); h, w = A[0].shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; d = np.abs(np.hypot((xx + .5) / u + BOX[0], (yy + .5) / u + BOX[1]) - 1.004); bg = np.repeat((np.clip((.0052 - d) * u + .5, 0, 1) * 255)[..., None], 3, 2).astype(np.float32)
    for q in A + B: m = q[..., 3:] / 255; bg = bg * (1 - m) + q[..., :3]
    im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)); im.save(f or "out/s2d07/hd_look.png"); print(im.size, round(time.time() - t, 1), "c"); return im


if __name__ == "__main__": look(int(sys.argv[1]) if len(sys.argv) > 1 else 560, jaw=float(sys.argv[2]) if len(sys.argv) > 2 else 0.0, nod=float(sys.argv[3]) if len(sys.argv) > 3 else 0.0)
