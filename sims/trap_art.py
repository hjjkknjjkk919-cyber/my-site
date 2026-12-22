"""Рисунок капкана №1 «LOVE TRAP» — плоский 2D-вектор (не 3D): дуги-челюсти с зубами вдоль ободка, голова демона, сердечко-приманка на усике.
Координаты — пиксели мира 1080p; всё рисуется сразу в масштабе камеры (view = (зум, x0, y0)), поэтому крупный план резкий.
draw_back — то, что под шарами (дуги, нутро, усик); draw_front — зубы, голова, глаза (поверх шаров)."""
import math
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from mochi_style import CX, CY, smooth, draw_heart

RJ = 408.0; HINGE = (CX, CY + RJ); PHI0, PHI1, THC = 7.0, 74.0, 55.0          # радиус дуги, ось, дуга от/до (градусы от низа), угол закрытия
RIN, ROUT = 367.0, 427.0                                                     # поверхности для шаров: изнутри (десна + низ зубов) и снаружи
TEETH = [(15.5, 38, 13), (22.6, 62, 17.5), (29.7, 42, 13.5), (36.8, 74, 19), (43.9, 46, 14), (51.0, 76, 19), (58.1, 42, 13.5), (65.0, 60, 16)]     # угол, высота, полуширина основания
STEEL, STEEL_L, STEEL_D = (139, 156, 198), (206, 219, 246), (84, 98, 142)
RED, RED_L, RED_D, RED_DD = (226, 44, 88), (255, 116, 146), (166, 26, 72), (92, 12, 50)
GOLD, GOLD_L, GOLD_D = (255, 200, 92), (255, 240, 184), (222, 146, 52)
IVORY, IVORY_D = (255, 250, 238), (240, 212, 196)
S0 = 2.4                                                                    # запас резкости спрайтов дуг


def mix(a, b, k): return tuple(int(u + (w - u) * k) for u, w in zip(a, b))


def pol(ph, rho, sx=1): a = math.radians(ph); return (sx * rho * math.sin(a), rho * math.cos(a))      # от центра круга, y вниз


def rot(p, c, deg): a = math.radians(deg); x, y = p[0] - c[0], p[1] - c[1]; return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))


@lru_cache(None)
def jaw(side, layer):
    """Спрайт дуги (side 1 — правая, −1 — левая; layer band | teeth), открытое положение. Начало координат — центр круга."""
    K = S0 * 2; w, h = int(500 * K), int(470 * K); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ox = 40 if side > 0 else 460
    P = lambda q: ((q[0] + ox) * K, q[1] * K); T = lambda ph: 1.0 - .24 * (ph - PHI0) / (PHI1 - PHI0)
    def arc(r0, r1, a0, a1, col, n=90):                                       # полоса между радиусами (от середины дуги), сужается к кончику
        A = np.linspace(a0, a1, n); d.polygon([P(pol(a, RJ + r1 * T(a), side)) for a in A] + [P(pol(a, RJ + r0 * T(a), side)) for a in A[::-1]], fill=col)
    def dot(q, r, col): x, y = P(q); r *= K; d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    if layer == "band":
        arc(-38, -14, PHI0, PHI1 - .4, RED); arc(-38, -33, PHI0, PHI1 - .4, RED_L)                      # десна и её блик
        for a, hh, r in TEETH: q = pol(a + (0 if side > 0 else 3.55), RJ - 36 * T(a), side); dot(q, r * .98, RED); dot(pol(a + (0 if side > 0 else 3.55), RJ - 37.5 * T(a), side), r * .80, RED_L)
        arc(-20, 18, PHI0 - 1.5, PHI1, STEEL_D); arc(-18, 11, PHI0 - 1.5, PHI1, STEEL); arc(-17, -9, PHI0 - 1.5, PHI1, STEEL_L); arc(5.5, 8.5, PHI0, PHI1 - 1, GOLD_D)
        for a in np.arange(PHI0 + 7, PHI1 - 3, 7.1): q = pol(a, RJ - 2, side); dot((q[0], q[1] + 1.2), 6.2, GOLD_D); dot(q, 5.6, GOLD); dot((q[0] - 1.6, q[1] - 1.8), 2.0, GOLD_L)
        horn = lambda t: pol(PHI1 - 1.5 + 17.5 * t, RJ - 2 - 66 * t ** 2.0, side)                         # золотой крюк на конце дуги
        for col, sh, k in ((GOLD_D, 0, 1.0), (GOLD, -2.6, .80), (GOLD_L, -6.0, .22)):
            L, R = [], []
            for t in np.linspace(0, 1, 40):
                p = np.array(horn(t)); q = np.array(horn(min(1, t + .01))) - np.array(horn(max(0, t - .01))); q /= np.linalg.norm(q); nrm = np.array([q[1], -q[0]]) * side; rr = 17.5 * (1 - t) ** .66; c = p + nrm * -sh * (1 - t)
                L.append(P(c + nrm * rr * k)); R.append(P(c - nrm * rr * k))
            d.polygon(L + R[::-1], fill=col)
        for t in (.02, .17):
            p = np.array(horn(t)); q = np.array(horn(t + .02)) - p; q /= np.linalg.norm(q); nrm = np.array([q[1], -q[0]]); rr = 17.5 * (1 - t) ** .66 + 3.5; d.line([P(p - nrm * rr), P(p + nrm * rr)], fill=RED_D, width=int(8 * K)); d.line([P(p - nrm * rr - q), P(p + nrm * rr - q)], fill=RED_L, width=int(2.4 * K))
    else:
        for a, hh, r in TEETH:
            a += 0 if side > 0 else 3.55; b = RJ - 31 * T(a); L, M, R = [], [], []                         # клык: выпуклые бока, кончик чуть загнут к оси
            for t in np.linspace(0, 1, 30):
                c = np.array(pol(a - math.degrees(7.0 * t * t / 380), b - hh * t, side)); tg = np.array(pol(a + 90, 1.0, side)); wd = r * (1 - t ** 1.5) ** .78
                L.append(P(c - tg * wd)); R.append(P(c + tg * wd)); M.append(P(c + tg * wd * .18))
            d.polygon(L + R[::-1], fill=IVORY); s = R if side > 0 else L; d.polygon(M + s[::-1], fill=IVORY_D)
            c0 = pol(a, b - hh * .20, side); c1 = pol(a - .3, b - hh * .52, side); off = np.array(pol(a + 90, -r * .42, side)); d.line([P(np.array(c0) + off), P(np.array(c1) + off * .8)], fill=(255, 255, 255), width=int(3.2 * K))
    a = np.asarray(im.resize((w // 2, h // 2), Image.LANCZOS), np.float32).copy(); a[..., :3] *= a[..., 3:] / 255
    return a, ox * S0


def _rgba(im): a = np.asarray(im, np.float32).copy(); a[..., :3] *= a[..., 3:] / 255; return a


def over(dst, src, x, y, al=1.0):
    """Предумноженный RGBA src поверх float RGB dst в точке (x, y)."""
    h, w = src.shape[:2]; x, y = int(x), int(y); x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]; q = dst[y0:y1, x0:x1]; a = s[..., 3:] * (al / 255); q *= 1 - a; q += s[..., :3] * al


def warp(sp, ox, side, ths, view, size, bulge=0.0):
    """Дуга, повёрнутая вокруг оси на углы ths (несколько — смаз движения), в координатах экрана. Возвращает (слой, x, y)."""
    z, vx, vy = view; hx, hy = HINGE; out = None; pts = []
    for th in (min(ths), max(ths)):
        for a in (PHI0 - 4, 30, 50, PHI1, PHI1 + 17):
            for r in (RJ - 125, RJ + 24): q = pol(a, r, side); q = rot((CX + q[0], CY + q[1]), HINGE, -th * side); pts.append(((q[0] - vx) * z, (q[1] - vy) * z))
    pts = np.array(pts); x0, y0 = np.floor(pts.min(0) - 14 * z).astype(int); x1, y1 = np.ceil(pts.max(0) + 14 * z).astype(int); x0, y0 = max(x0, -8), max(y0, -8); x1, y1 = min(x1, size[0] + 8), min(y1, size[1] + 8)
    if x1 <= x0 or y1 <= y0: return None
    k = z / S0; src = sp
    if k < .6: src = _half(id(sp), sp); k *= 2
    f = S0 * (z / S0) / k                                                      # масштаб исходника: пикселей на единицу мира
    for th in ths:
        a = math.radians(-th * side); c, s = math.cos(a), math.sin(a); u0 = (HINGE[0] - CX) * f + ox * f / S0; v0 = (HINGE[1] - CY) * f
        M = np.array([[c * k * (1 + bulge), -s * k * (1 + bulge), 0], [s * k, c * k, 0]], np.float64); M[0, 2] = (hx - vx) * z - x0 - (M[0, 0] * u0 + M[0, 1] * v0); M[1, 2] = (hy - vy) * z - y0 - (M[1, 0] * u0 + M[1, 1] * v0)
        w = cv2.warpAffine(src, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); out = w if out is None else out + w
    return out / len(ths), x0, y0


_H = {}
def _half(k, a):
    if k not in _H: _H[k] = cv2.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA)
    return _H[k]


class Pad:
    """Маленький холст в координатах мира с суперсэмплом: рисуем вектор и кладём на кадр."""
    def __init__(s, x0, y0, x1, y1, view, ss=2.0): s.z = view[0]; s.q = s.z * ss; s.x0, s.y0 = x0, y0; s.v = view; s.w, s.h = int((x1 - x0) * s.q), int((y1 - y0) * s.q); s.im = Image.new("RGBA", (s.w, s.h), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.ss = ss
    def p(s, x, y): return ((x - s.x0) * s.q, (y - s.y0) * s.q)
    def poly(s, pts, col): s.d.polygon([s.p(*q) for q in pts], fill=col)
    def line(s, pts, col, w): s.d.line([s.p(*q) for q in pts], fill=col, width=max(1, int(w * s.q)), joint="curve"); [s.dot(*q, w / 2, col) for q in (pts[0], pts[-1])]
    def dot(s, x, y, r, col, ry=None): a, b = s.p(x, y); r1, r2 = r * s.q, (ry or r) * s.q; s.d.ellipse((a - r1, b - r2, a + r1, b + r2), fill=col)
    def put(s, dst, al=1.0):
        fx, fy = (s.x0 - s.v[1]) * s.z, (s.y0 - s.v[2]) * s.z; ix, iy = math.floor(fx), math.floor(fy); a = _rgba(s.im); w, h = int(s.w / s.ss) + 2, int(s.h / s.ss) + 2
        M = np.array([[1 / s.ss, 0, fx - ix], [0, 1 / s.ss, fy - iy]]); a = cv2.GaussianBlur(a, (0, 0), .42 * s.ss); over(dst, cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_LINEAR), ix, iy, al)


@lru_cache(None)
def halo(r, col, k=.5): n = int(r * 6); g = Image.new("L", (n, n), 0); ImageDraw.Draw(g).ellipse((n / 2 - r, n / 2 - r, n / 2 + r, n / 2 + r), fill=255); a = np.asarray(g.filter(ImageFilter.GaussianBlur(r * .75)), np.float32) / 255 * k; return a[..., None] * np.array(col, np.float32)


def glow(dst, x, y, r, col, k, view):
    if k <= .01: return
    z, vx, vy = view; g = halo(max(2, int(r * z)), col); h, w = g.shape[:2]; X, Y = int((x - vx) * z - w / 2), int((y - vy) * z - h / 2); x0, y0, x1, y1 = max(0, X), max(0, Y), min(dst.shape[1], X + w), min(dst.shape[0], Y + h)
    if x1 > x0 and y1 > y0: dst[y0:y1, x0:x1] += g[y0 - Y:y1 - Y, x0 - X:x1 - X] * k


def ell(cx, cy, rx, ry, a0=0, a1=360, n=60, p=1.0): return [(cx + rx * math.copysign(abs(math.cos(a)) ** p, math.cos(a)), cy + ry * math.copysign(abs(math.sin(a)) ** p, math.sin(a))) for a in np.radians(np.linspace(a0, a1, n))]


REST = dict(thL=0.0, thR=0.0, blur=(), lid=.62, brow=.6, gx=0.0, gy=-.5, pup=.34, happy=0.0, love=0.0, dizzy=0.0, puff=0.0, sq=0.0, lure=1.0, sway=0.0, on=1.0, mouth=0.0, inner=0.0, y=0.0)


def draw_back(dst, S, view, seeds=None):
    """Под шарами: тень, пружины, нутро, дуги с десной, пластина, усик с сердечком."""
    size = (dst.shape[1], dst.shape[0]); z = view[0]; Y = S["y"]; v = (view[0], view[1], view[2] - Y)
    thL, thR = S["thL"], S["thR"]; cl = min(thL, thR) / THC
    if cl > .35:                                                             # нутро закрытой пасти: тёмный бархат, виден в щелях зубов
        L = [];
        for side, th in ((-1, thL), (1, thR)):
            e = [rot((CX + pol(a, RJ - 24, side)[0], CY + pol(a, RJ - 24, side)[1]), HINGE, -th * side) for a in np.linspace(PHI0, PHI1, 26)]; L += e if side < 0 else e[::-1]
        xs, ys = [q[0] for q in L], [q[1] for q in L]; p = Pad(min(xs) - 4, min(ys) - 4, max(xs) + 4, max(ys) + 4, v, 1.5); p.poly(L, RED_DD + (int(255 * min(1, (cl - .35) / .3)),)); p.put(dst)
        if S["inner"] > 0: glow(dst, CX, CY + 175, 74, (255, 120, 150), S["inner"], v)
    p = Pad(CX - 152, CY + 392, CX + 152, CY + 470, v)                           # пружины по бокам головы
    for s in (-1, 1):
        for i in range(5)[::-1]:
            x = CX + s * (86 + 11.5 * i * (1 - .30 * cl)); u = 1 - .10 * i
            for w_, c_, o_ in ((13, STEEL_D, 0), (9.5, STEEL, -.8), (3.4, STEEL_L, -2.4)): p.line([(x - 3 * s + o_, CY + 432 - 17 * u), (x + 3 * s + o_, CY + 432 + 17 * u)], c_, w_)
    p.put(dst)
    for side, th, bl in ((-1, thL, [b[0] for b in S["blur"]]), (1, thR, [b[1] for b in S["blur"]])):
        sp, ox = jaw(side, "band"); r = warp(sp, ox, side, [*bl, th] if bl else [th], v, size, S["puff"] * .10)
        if r is not None: over(dst, *r)
    p = Pad(CX - 74, CY + 352, CX + 74, CY + 392, v)                             # золотая пластина-спуск
    p.poly(ell(CX, CY + 374, 62, 13, p=.6), GOLD_D); p.poly(ell(CX, CY + 370, 62, 10, p=.6), GOLD); p.line([(CX - 44, CY + 365.5), (CX + 22, CY + 365.5)], GOLD_L, 2.6); p.put(dst)
    if S["lure"] > .03: draw_lure(dst, S, v)


def lure_pos(S):
    k = S["lure"]; a = S["sway"]; return CX + 64 * math.sin(a) * k + 26 * k, CY + 372 - 150 * k


def draw_lure(dst, S, v):
    """Усик удильщика: золотая дуга из пластины, на конце — сердечко-приманка."""
    k = S["lure"]; hx, hy = lure_pos(S); bx, by = CX - 2, CY + 368; top = None
    c0, c1, c2, c3 = np.array([bx, by]), np.array([bx - 62 * k, hy + 40 * k]), np.array([hx - 60 * k, hy - 96 * k]), np.array([hx - 2, hy - 74 * k]); T_ = np.linspace(0, 1, 44)
    pts = [tuple((1 - t) ** 3 * c0 + 3 * t * (1 - t) ** 2 * c1 + 3 * t * t * (1 - t) * c2 + t ** 3 * c3) for t in T_]; pts += [(hx - 2 + 11 * k * math.sin(a), hy - 74 * k + 11 * k * (1 - math.cos(a))) for a in np.linspace(.2, math.pi * .95, 12)]
    end = pts[-1]; b = S["on"]; glow(dst, hx, hy + 4, 40, (255, 70, 130), 1.25 * b, v)
    p = Pad(min(q[0] for q in pts) - 40, min(q[1] for q in pts) - 40, max(q[0] for q in pts) + 46, by + 12, v); p.line(pts, GOLD_D, 6.4); p.line([(x - .9, y - .9) for x, y in pts], GOLD, 4.2); p.line([end, (hx, hy - 16)], GOLD_D, 2.6)
    s = 29 * (.55 + .45 * k); c = tuple(int(u + (w - u) * b) for u, w in zip((120, 26, 66), (255, 62, 122)))
    for dx, dy, ss, col in ((0, 2, s * 1.13, GOLD_L if b > .5 else GOLD_D), (0, 2, s, c)):
        x, y = hx + dx, hy + dy; p.dot(x - ss / 2, y - ss * .12, ss * .52, col); p.dot(x + ss / 2, y - ss * .12, ss * .52, col); p.poly([(x - ss * .97, y + ss * .08), (x + ss * .97, y + ss * .08), (x, y + ss * 1.08)], col)
    p.dot(hx - s * .5, hy - s * .18, s * .17, (255, 226, 236)); p.put(dst)


def draw_front(dst, S, view):
    """Поверх шаров: зубы и голова с живыми глазами."""
    size = (dst.shape[1], dst.shape[0]); Y = S["y"]; v = (view[0], view[1], view[2] - Y)
    for side, th, bl in ((-1, S["thL"], [b[0] for b in S["blur"]]), (1, S["thR"], [b[1] for b in S["blur"]])):
        sp, ox = jaw(side, "teeth"); r = warp(sp, ox, side, [*bl, th] if bl else [th], v, size, S["puff"] * .10)
        if r is not None: over(dst, *r)
    jaw_eyes(dst, S, v); axis(dst, S, v)


# ---------------- демон вживлён в капкан: голова — ось посередине, на каждой челюсти — по жёлтому глазу, рот — сама пасть ----------------
EYE = dict(ph=21.0, rho=401.0, er=37.0)                                       # глаз сидит на стальной дуге: угол от низа, радиус от центра круга, размер
AXIS = dict(rho=437.0, r=73.0)                                                # голова-ось: центр и размер


def eye(p, ex, ey, er, s, S, k, tilt=0.0):
    """Один глаз с веком и бровью-пламенем. s — сторона (−1 левый), k — масштаб, tilt — наклон брови вслед за дугой."""
    up, br = S["lid"], S["brow"]; p.dot(ex, ey, er + 5 * k, RED_DD); im = Image.new("RGBA", p.im.size, (0, 0, 0, 0)); e = Pad.__new__(Pad); e.__dict__.update(p.__dict__); e.im = im; e.d = ImageDraw.Draw(im)
    e.dot(ex, ey, er, (255, 176, 40)); e.dot(ex, ey - 1.5 * k, er * .93, (255, 214, 66)); e.dot(ex - 4 * k, ey - 7 * k, er * .62, (255, 236, 130)); gx, gy = ex + S["gx"] * 10 * k, ey + S["gy"] * 10 * k
    if S["love"] > .5: draw_heart(e.d, *e.p(ex, ey - 1 * k), 23 * k * e.q, 255, (255, 48, 112)); e.dot(ex - 9 * k, ey - 8 * k, 4 * k, (255, 200, 220))
    elif S["dizzy"] > .5: e.line([(ex + r * math.cos(a) * s, ey + r * math.sin(a)) for a, r in zip(np.linspace(0, 15, 70) + S["sway"] * 9, np.linspace(1, 24 * k, 70))], RED_DD, 4.6 * k)
    else: pw = er * (.12 + .62 * S["pup"]); ph = er * (.74 - .10 * S["pup"]); e.poly(ell(gx, gy, pw, ph, p=1.0 + .35 * (1 - S["pup"])), (44, 8, 36)); e.dot(gx - er * .20 - 2 * k, gy - er * .34, er * .17, (255, 255, 255)); e.dot(gx + er * .18, gy + er * .30, er * .085, (255, 255, 255, 210))
    if S["happy"] > .5: e.dot(ex, ey, er, RED); e.line([(ex + er * .74 * u, ey + er * (.10 - .52 * (1 - u * u)) + 6 * k) for u in np.linspace(-1, 1, 24)], RED_DD, 7.2 * k)
    elif S["love"] < .5:
        yl = lambda u: ey - er + 2 * er * (1 - up) - 5 * k * (1 - u * u) + br * 11 * k * -u * s * (1 if up < .97 else .4); L = [(ex + er * 1.1 * u, yl(u)) for u in np.linspace(-1, 1, 22)]; e.poly(L + [(ex + er * 1.2, ey - er * 1.4), (ex - er * 1.2, ey - er * 1.4)], RED_D); e.line(L, GOLD, 4.0 * k)
        if up < .9: e.poly([(ex + er * 1.1 * u, ey + er - 9 * k * (1 - up) - 4 * k * u * u) for u in np.linspace(-1, 1, 14)] + [(ex + er * 1.2, ey + er * 1.3), (ex - er * 1.2, ey + er * 1.3)], RED_D)
    mk = Image.new("L", p.im.size, 0); a, b = p.p(ex, ey); r_ = er * p.q; ImageDraw.Draw(mk).ellipse((a - r_, b - r_, a + r_, b + r_), fill=255); im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel("A")), np.asarray(mk)))); p.im.alpha_composite(im); p.d = ImageDraw.Draw(p.im); q = []
    for t in np.linspace(0, 1, 24):                                           # бровь — язычок золотого пламени
        x = -30 + 66 * t; y = -34 - 12 * math.sin(math.pi * t * .8) - 15 * t ** 2.2 - 9 * br * (t - .35) * 1.5 + (4 * br if br > 0 else 7 * br) * (1 - t); x, y = rot((x, y), (0, 0), -tilt); q.append((ex + s * x * k * er / (33 * k), ey + y * k * er / (33 * k), (9.8 * (4 * min(.5, .12 + t) * (1 - min(.5, .12 + t))) ** .7 * (1 - max(0, t - .38) / .62) ** .8 + .5) * k))
    for col, dy, kk in ((GOLD_D, 1.6, 1.0), (GOLD, -.8, .82)): p.poly([(x, y + dy - r * kk) for x, y, r in q] + [(x, y + dy + r * kk) for x, y, r in q[::-1]], col); p.dot(q[0][0], q[0][1] + dy, q[0][2] * kk, col)


INK = (40, 14, 44)


def peek(dst, S, v, at, k=1.0):
    """Капкан выглядывает (из воды, из-за края): голова-ось и два глаза по бокам, челюсти под водой."""
    S = {**S, "thL": 0.0, "thR": 0.0}; jaw_eyes(dst, S, v, er=EYE["er"] * k, at=(at[0], at[1] - 26 * k, 122 * k)); axis(dst, S, v, at[1] - CY, AXIS["r"] * k)


def eye_at(side, th=0.0, ph=EYE["ph"], rho=EYE["rho"], **_):
    """Где глаз челюсти: едет вместе с ней вокруг оси капкана."""
    q = pol(ph, rho, side); return rot((CX + q[0], CY + q[1]), HINGE, -th * side)


def jaw_eyes(dst, S, v, ph=EYE["ph"], rho=EYE["rho"], er=EYE["er"], at=None):
    """По жёлтому глазу на каждой челюсти: красный бугор на стальной дуге, веко, золотая бровь; при закрытии пасти глаза сходятся в мордочку."""
    k = er / 33.0
    for s, th in ((-1, S["thL"]), (1, S["thR"])):
        ex, ey = eye_at(s, th, ph, rho) if at is None else (at[0] + s * at[2], at[1]); q = er * 1.9; p = Pad(ex - q, ey - q * 1.25, ex + q, ey + q, v, 2.5); w = 1 + .06 * S["puff"]
        p.dot(ex, ey, (er + 17 * k) * w, INK); p.dot(ex, ey, (er + 13.5 * k) * w, RED_D); p.dot(ex, ey - 2.5 * k, (er + 11.5 * k) * w, RED); p.line([(ex + (er + 8.5 * k) * math.cos(a), ey - 2 * k + (er + 8.5 * k) * math.sin(a)) for a in np.radians(np.linspace(196, 262, 14))], RED_L, 3.6 * k)
        eye(p, ex, ey, er, s, S, k, ph * .45 - th * .55); p.put(dst)


def axis(dst, S, v, rho=AXIS["rho"], r=AXIS["r"]):
    """Голова демона — ось капкана: рога, стальное кольцо с заклёпками, красная морда, нос-сердечко и ухмылка с клыками."""
    k = r / 73.0; cx, cy = CX, CY + rho; w, h = (1 + .06 * S["sq"] + .10 * S["puff"]), (1 - .08 * S["sq"] + .06 * S["puff"]); X, Y = (lambda x: cx + x * w * k), (lambda y: cy + (y - 73) * h * k + 73 * k); p = Pad(cx - 130 * k, cy - 175 * k, cx + 130 * k, cy + 90 * k, v, 2.5)
    for s in (-1, 1):                                                          # рога
        horn = lambda t: np.array([X(s * (34 + 30 * t + 16 * t * t)), Y(-50 - 86 * t + 8 * t * t)])
        for col, kk, sh, e in ((INK, 1.0, 0, 4.0), (IVORY_D, 1.0, 0, 0), (IVORY, .70, -3.0, 0)):
            L, R = [], []
            for t in np.linspace(0, 1, 26):
                q = horn(min(1, t + .01)) - horn(max(0, t - .01)); q /= np.linalg.norm(q); nn = np.array([q[1], -q[0]]); c_ = horn(t) + np.array([0, sh * (1 - t)]) + q * e * 1.6 * t; rr = (19 * (1 - t) ** .72 * kk + e) * k; L.append(tuple(c_ + nn * rr)); R.append(tuple(c_ - nn * rr))
            p.poly(L + R[::-1], col)
        for t in (.30, .46): a_, b_ = horn(t), horn(t + .02); q = (b_ - a_) / np.linalg.norm(b_ - a_); nn = np.array([q[1], -q[0]]) * (19 * (1 - t) ** .72 + 2.4) * k; p.line([tuple(a_ - nn), tuple(a_ + nn)], GOLD_D, 6.6 * k); p.line([tuple(a_ - nn * .9 - [0, 1.2]), tuple(a_ + nn * .9 - [0, 1.2])], GOLD, 3.6 * k)
    ring = lambda q, col, dy=0.0: p.poly([(X(x), Y(y + dy)) for x, y in ell(0, 0, q, q, n=90)], col)
    ring(77, INK); ring(73, STEEL_D); ring(71, STEEL, -1.5); p.line([(X(66 * math.cos(a)), Y(66 * math.sin(a) - 1)) for a in np.radians(np.linspace(190, 350, 40))], STEEL_L, 5.5 * k); ring(59, INK); ring(56, RED_D); ring(54.5, RED, -2.0); p.line([(X(47 * math.cos(a)), Y(47 * math.sin(a) - 3)) for a in np.radians(np.linspace(200, 262, 20))], RED_L, 5.5 * k)
    for a in np.radians(np.arange(0, 360, 36) + 18): x, y = X(65.5 * math.cos(a)), Y(65.5 * math.sin(a)); p.dot(x, y + 1.1 * k, 5.4 * k, GOLD_D); p.dot(x, y, 4.8 * k, GOLD); p.dot(x - 1.4 * k, y - 1.5 * k, 1.7 * k, GOLD_L)
    for kk, col in ((1.36, INK), (1.18, GOLD), (1.0, (255, 62, 112))):          # нос-сердечко
        q = 20 * kk; nx, ny = 0, -14; p.dot(X(nx - q * .48), Y(ny - q * .16), q * .54 * k, col); p.dot(X(nx + q * .48), Y(ny - q * .16), q * .54 * k, col); p.poly([(X(nx - q * .98), Y(ny + q * .04)), (X(nx + q * .98), Y(ny + q * .04)), (X(nx), Y(ny + q * 1.02))], col)
    p.dot(X(-9.5), Y(-20), 3.7 * k, (255, 214, 226)); mo = S["mouth"]
    if mo > .5: p.dot(X(0), Y(29), 12 * k, RED_DD, 13 * k)                       # «о» — удивился или объелся
    else:
        lip = [(34 * u, 17 + 15 * (1 - u * u)) for u in np.linspace(-1, 1, 24)]; low = [(34 * u, 17 + 25 * (1 - u * u) + 1) for u in np.linspace(1, -1, 24)]; p.poly([(X(x), Y(y)) for x, y in lip + low], RED_DD); p.line([(X(x), Y(y)) for x, y in lip], RED_DD, 4.4 * k)
        for x, q in ((-21, 1), (21, 1), (-7.5, .62), (7.5, .62)): y0 = 17 + 15 * (1 - (x / 34) ** 2) - 1; p.poly([(X(x - 6.6 * q), Y(y0)), (X(x + 6.6 * q), Y(y0)), (X(x + .6), Y(y0 + 17 * q))], IVORY)
    p.put(dst)


if __name__ == "__main__":                                                   # лист-проба: общий план и крупно
    from mochi_style import make_bg, ring_layer, W, H, zoom
    bg, dust, sh = make_bg(look=1); base = bg.copy(); base.alpha_composite(sh); base.alpha_composite(ring_layer("sakura")); out = []
    poses = [((1.0, 0, 0), {}), ((1.8, 427, 480), {}), ((1.0, 0, 0), dict(thL=THC, thR=THC, happy=1, lure=.2, puff=.6)), ((1.8, 427, 480), dict(thL=26, thR=26, lid=1.0, brow=-.8, pup=.9, mouth=1, blur=((14, 14), (18, 18), (22, 22))))]
    for v, q in poses:
        b = base.convert("RGB"); b = b if v[0] == 1 else b.resize((W, H), Image.LANCZOS, box=(v[1], v[2], v[1] + W / v[0], v[2] + H / v[0])); a = np.asarray(b, np.float32).copy(); S = {**REST, **q}; draw_back(a, S, v); draw_front(a, S, v); out.append(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    sheet = Image.new("RGB", (1200, 676)); [sheet.paste(o.resize((600, 338), Image.LANCZOS), ((i % 2) * 600, (i // 2) * 338)) for i, o in enumerate(out)]; sheet.save("/tmp/claude-0/s/436718148641/scratchpad/style/trap.jpg", quality=88); out[1].save("/tmp/claude-0/s/436718148641/scratchpad/style/trap_big.jpg", quality=90)
