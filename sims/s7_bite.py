"""Обложка «Удильщика» v9 (слова пользователя 29.12.2026: «реальнее сделай что все было в пределах настоящей челюсти», «надписи выровняй ровно по центру», «чтоб все вливалось красиво»).
Третий экран: та же рыба, пасть раскрыта как у настоящего Melanocetus (старинные рисунки johnsonii и murrayi): острый угол рта, верхняя челюсть козырьком, нижняя ковшом, внутри глотка и язык; шар с 6,700 целиком внутри.
Кожа, глаза, шипы и зубы рисуются теми же функциями, что в angler.py, только точки проходят через гладкое отображение phi (тонкая пластина): покой → раскрытая пасть.
Единицы: центр шара (0, 0), 1 = размер рыбы (Rf пикселей), y вниз. python3 s7_bite.py [во сколько раз крупнее рисовать] → out/s2d07/cover_angler_v9.jpg"""
import math, sys
import cv2
import numpy as np
from PIL import Image
import angler as A
from angler_ink import cr
from inkpaint import INK, Pt, V, blob, nr, rs, ss

kf = lambda t, *k: np.interp(t, *zip(*k))


def tps(src, dst, lam=1e-5):
    """Гладкое отображение плоскости по парам точек."""
    src, dst = np.asarray(src, float), np.asarray(dst, float); U = lambda a, b: (lambda d: d * np.log(d + 1e-12))(((a[:, None] - b[None]) ** 2).sum(2)); n = len(src); P = lambda q: np.c_[np.ones(len(q)), q]
    M = np.zeros((n + 3, n + 3)); M[:n, :n] = U(src, src) + lam * np.eye(n); M[:n, n:] = P(src); M[n:, :n] = P(src).T; w = np.linalg.solve(M, np.r_[dst, np.zeros((3, 2))]); return lambda q: (lambda q: U(q, src) @ w[:n] + P(q) @ w[n:])(np.asarray(q, float).reshape(-1, 2))


class Real:
    """Настоящая пасть (по рисункам Melanocetus johnsonii и murrayi): острый угол рта, верхняя челюсть козырьком, нижняя ковшом, обе длиннее шара; шар целиком внутри, вокруг видно глотку.
    Точки — в пикселях обложки, шар в c, 1 единица = Rf пикселей."""
    def __init__(s, up, lo, top, bot, eye, behind, ball, rot=22, es=1.12, Rf=676, bend=.33):
        c = np.array(ball[:2], float); f = lambda q: (np.array(q, float) - c) / Rf; t = np.linspace(0, 1, 121); rg = np.random.default_rng(5); w = lambda k, a: a * np.interp(t, np.linspace(0, 1, k), rg.standard_normal(k)) * np.sin(np.pi * t) ** .5
        q = rs(cr(f(up), 16), 1201); s.UP = q[(1200 * kf(t, (0, 0), (.66, bend), (1, 1))).round().astype(int)]; s.UP = s.UP + nr(s.UP) * w(9, .006)[:, None]; s.LO = rs(cr(f(lo), 16), 121); s.LO = s.LO + nr(s.LO) * w(8, .006)[:, None]; s.LO[0] = s.UP[0]
        s.TOP = np.vstack([s.UP[-1:], f(top)]); s.BOT = np.vstack([f(bot), s.LO[-1:]]); assert len(s.TOP) == len(A.TOP) and len(s.BOT) == len(A.BOT), (len(s.TOP), len(s.BOT)); s.rb = ball[2] / Rf; s.finish(f(eye), rot, es, f(behind))

    def finish(s, eye, rot, es, behind):
        s.eye = np.array(eye, float); s.es, s.rot = es, rot; g = math.radians(-rot); s.Q = es * np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]]); E = np.array(A.EYE[:2]); a = np.linspace(0, 2 * np.pi, 9)[:-1]; ring = E + .132 * np.stack([np.cos(a), np.sin(a)], 1); ring = np.vstack([ring, E[None], E + (ring - E) * .55])
        k = np.linspace(0, 120, 21).round().astype(int); u, l = rs(A.UP, 121)[k], rs(A.LO, 121)[k][1:]; src = np.vstack([u, l, A.TOP[1:], A.BOT[:-1], ring, [(-.80, .50), (-.95, .30), (-.95, .70), (-1.25, .40)]]); dst = np.vstack([s.UP[k], s.LO[k][1:], s.TOP[1:], s.BOT[:-1], (ring - E) @ s.Q.T + s.eye, behind]); s.src, s.dst = src, dst; s.phi, s.inv = tps(src, dst), tps(dst, src)


class BPt(Pt):
    """Тот же холст, но точки идут через phi."""
    phi = inv = None
    def px(s, q): q = np.asarray(q, float).reshape(-1, 2); return ((s.phi(q) if s.phi else q) - s.o) * s.u
    def grid(s, b):
        X, Y = Pt.grid(s, b)
        if s.inv is None: return X, Y
        k = max(1, int(s.u / 60)); h, w = X.shape; x, y = np.meshgrid(np.linspace(0, w - 1, max(2, w // k)), np.linspace(0, h - 1, max(2, h // k))); q = s.inv(np.stack([x.ravel() / s.u + X[0, 0], y.ravel() / s.u + Y[0, 0]], 1)).astype(np.float32); f = lambda v: cv2.remap(v.reshape(x.shape), *[a.astype(np.float32) for a in np.meshgrid(np.linspace(0, x.shape[1] - 1, w), np.linspace(0, x.shape[0] - 1, h))], cv2.INTER_LINEAR); return f(q[:, 0]), f(q[:, 1])


def rigid(p, src, dst, M, f):
    """Нарисовать f жёстко: без изгиба, только поворот и размер."""
    keep = p.phi, p.inv; N = np.linalg.inv(M); src, dst = np.array(src, float), np.array(dst, float); p.phi = lambda q: (np.asarray(q, float) - src) @ M.T + dst; p.inv = lambda q: (np.asarray(q, float) - dst) @ N.T + src; r = f(); p.phi, p.inv = keep; return r


def dots(p, rg):
    """Бугорки и пыль на коже: как в angler.skin_dots, но место проверяется после изгиба."""
    n = 0; inside = lambda q: (lambda i, j: (i >= 0) & (i < p.H) & (j >= 0) & (j < p.W) & (p.clip[i.clip(0, p.H - 1), j.clip(0, p.W - 1)] > .98))(*(p.px(q)[:, ::-1].astype(int).T)); P = np.stack([rg.uniform(-1.6, .5, 2600), rg.uniform(-.48, 1.0, 2600)], 1); P = P[inside(P) & (np.hypot(*(P - A.EYE[:2]).T) > .19)]; ij = p.px(P)[:, ::-1].astype(int); P = P[p.f3[ij[:, 0], ij[:, 1]] > .1][:420]
    for x, y in P: r = rg.uniform(.004, .0115); a = np.linspace(.15, math.pi - .15, 8); p.ink(np.stack([x + r * np.cos(a), y + r * np.sin(a) * .9], 1), .0044, (.4, .4), INK, .85, 8, 0); a = a + math.pi; p.ink(np.stack([x + r * .7 * np.cos(a), y + r * .7 * np.sin(a)], 1), .0040, (.4, .4), A.B4, .7, 8, 0)
    for q, m in (([(.10, -.150), (-.06, -.190), (-.27, -.150), (-.455, -.055), (-.61, .100), (-.715, .300)], 22), ([(-.62, .765), (-.36, .862), (-.08, .866), (.17, .795), (.36, .655), (.475, .480)], 22), ([(-.60, .700), (-.36, .740), (-.08, .740), (.15, .680), (.33, .560)], 16), ([(-.72, -.40), (-.95, -.27), (-1.14, -.06)], 9)):
        for x, y in rs(cr(q, 12), m) + rg.normal(0, .007, (m, 2)): r = rg.uniform(.0030, .0062); p.soft(blob(x, y + r * .7, r * 1.7, rg, 8, .2), .003, INK, .85, .2); p.fill(blob(x, y, r, rg, 7, .22), V(196, 158, 112)); p.fill(blob(x - r * .2, y - r * .3, r * .45, rg, 6, .1), V(240, 218, 180), .9)
    P = np.stack([rg.uniform(-1.4, .52, 2600), rg.uniform(-.50, 1.04, 2600)], 1); P = P[inside(P) & (np.hypot(*(P - A.EYE[:2]).T) > .15)]; h = len(P) // 2; p.dots(P[:h], rg.uniform(.0026, .0058, h), V(196, 158, 116), rg.uniform(.16, .40, h)); k = len(P) - h; p.dots(P[h:], rg.uniform(.0014, .0028, k), V(244, 224, 190), rg.uniform(.45, .9, k))


def rod(p, q, c, r=.080, w0=1.0):
    """Удочка по своей кривой q, огонёк в c (рисунок из angler.lure)."""
    old = A.cr, A.lamp; rg = p.rg; q = rs(cr(q, 16), 120); n = len(q); t = np.linspace(0, 1, n); w = w0 * np.interp(t, [0, .05, .16, 1], [.082, .062, .038, .021]) * (1 + .07 * np.sin(t * 70)); e = nr(q); B0, B2, B3, B4 = A.B0, A.B2, A.B3, A.B4
    m, bb = p.sm(q, w + .020); p.put(m, bb, INK); m, bb = p.sm(q, w); p.put(m, bb, B2); full = np.zeros((p.H, p.W), np.float32); full[bb[1]:bb[3], bb[0]:bb[2]] = m; p.clip = full; p.air(q - e * (w * .42)[:, None], .016, .007, B0, .9); p.air(q + e * (w * .22)[:, None], .009, .005, B4, .75)
    for i in range(3, n - 4, 5): k = q[i] + e[i] * w[i] * .5, q[i] - e[i] * w[i] * .5; mid = (k[0] + k[1]) / 2 + (q[i + 1] - q[i]) * .9; p.ink(cr([k[0], mid, k[1]], 6), .0058, (.1, .4), a=.85)
    p.clip = None; p.ink(q[6:] + (e * (w * .46)[:, None])[6:], .0052, (.05, .1), A.RIM, .85, 90); A.lamp(p, np.array(c, float), r)


NU = dict(U=(.07, .125, .18, .235, .29, .345, .40, .45, .505, .555, .61, .66, .715, .765, .82, .875, .925, .97), lens=(.09, .13, .08, .19, .11, .24, .10, .30, .13, .20, .34, .12, .26, .15, .36, .12, .22, .17), seed=21, lean=.30)
NL = dict(U=(.07, .125, .18, .235, .29, .34, .395, .45, .50, .555, .61, .665, .715, .77, .825, .875, .925, .97), lens=(.08, .13, .09, .20, .11, .27, .10, .17, .32, .12, .23, .10, .34, .14, .22, .30, .12, .20), seed=34, lean=.34)


def rows(g, nu=NU, nl=NL, k=1.0):
    f = lambda q, side, n: A.teeth(q, side, n["U"], n["seed"], 15, [v * k for v in n["lens"]], n["lean"], .8); m = lambda q, side, s: A.teeth(q, side, np.linspace(.09, .95, 13), s, 20, (.07, .10, .06, .12, .08), .4, .8); return (f(g.UP, 1, nu), m(g.UP, 1, 5)), (f(g.LO, -1, nl), m(g.LO, -1, 6))


def layers(g, u, box, lamp=None, line=None, seed=11, nu=NU, nl=NL, k=1.0, lampr=.080):
    """back — за шаром; front — перед шаром. Картинки RGBA (цвет умножен на прозрачность)."""
    new = lambda s=0, bend=False: (lambda p: (setattr(p, "phi", g.phi if bend else None), setattr(p, "inv", g.inv if bend else None), p)[2])(BPt(u, box, seed + s)); out = lambda p: np.dstack([np.clip(p.c, 0, 255), p.a * 255]).astype(np.float32); (nu_, mu), (nl_, ml) = rows(g, nu, nl, k); glow = lambda p, a: lamp is not None and A.warm(p, a, np.array(lamp))
    p = new(1, True); A.inside(p); back = [out(p)]
    p = new(2, True); b = rs(cr(A.BOT, 16), 400); rg = p.rg
    for v, L in ((.905, .07),  (.868, .12), (.832, .08), (.798, .13), (.762, .09), (.728, .12), (.692, .07), (.658, .11), (.622, .08), (.585, .10), (.548, .06)):                                           # лоскутки на подбородке
        i = int(v * 399); o = b[i]; w = .016 + .06 * L; e = nr(b)[i]; e = e if e @ (o - A.CORE) > 0 else -e; d = e * .75 + (-.18, .55); d /= np.hypot(*d); m = cr([o - d * .03, o + d * L * .5 + (.010, 0), o + d * L + (-.012, 0)], 9); h = w * np.interp(np.linspace(0, 1, len(m)), [0, .45, .8, 1], [.7, 1, .62, .0]) * (1 + .18 * np.sin(np.linspace(0, 11, len(m)) + v * 50)); n_ = nr(m); q = np.vstack([m - n_ * h[:, None], (m + n_ * h[:, None])[::-1]]); p.ink(np.vstack([q, q[:2]]), .016, (0, 0), n=60, wob=.2); p.fill(q, A.B2); p.fill(np.vstack([m, (m + n_ * h[:, None])[::-1]]), A.B1); p.ink(m, .0050, (.1, .6)); p.ink((m - n_ * h[:, None] * .7)[3:-3], .0052, (.3, .5), A.RIM, .8)
    back.append(out(p)); front = []; p = new(3); [p.air(q, .150, .040, V(6, 3, 4), .62) for q in (g.UP[8:], g.LO[8:])]; X, Y = p.grid((0, 0, p.W, p.H)); m = np.clip((g.rb - np.hypot(X, Y)) * p.u, 0, 1); p.a *= m; p.c *= m[..., None]; front.append(out(p))                                                                              # тень челюстей на шаре
    if line is not None: p = new(5); rod(p, line, lamp, lampr); front.append(out(p))
    p = new(6, True); keep = A.dead_eye, A.skin_dots, A.warm, A.MOUTH, A.rim_lips, A.UP, A.LO; eye, lips = A.dead_eye, A.rim_lips
    def native(p, rg): old = p.phi, p.inv, A.UP, A.LO; p.phi = p.inv = None; A.UP, A.LO = g.UP, g.LO; lips(p, rg); p.phi, p.inv, A.UP, A.LO = old
    def gold(p, x, y, R): f3 = p.f3; p.f3 = f3 * .35 - .55; rigid(p, (x, y), g.eye, g.Q, lambda: eye(p, x, y, R)); p.f3 = f3                                       # глаз всегда золотой: белёсой плёнки мало при любой крупности
    try: A.dead_eye = gold; A.skin_dots = dots; A.warm = lambda *a, **k: None; A.MOUTH = np.array([(-.10, .30), (-.08, .30), (-.09, .32)]); A.rim_lips = native; thorn = A.thorn; A.thorn = lambda p, x, y, r, a, L=2.1: None if L > 2.2 else thorn(p, x, y, r, a, L); A.skin(p); A.thorn = thorn
    finally: A.dead_eye, A.skin_dots, A.warm, A.MOUTH, A.rim_lips, A.UP, A.LO = keep
    p.phi = p.inv = None; [(p.ink(cr(q, 12), .019, (.1, .1), n=60, wob=.1), p.ink(cr(q, 12), .0088, (.15, .1), A.RIM, .92, 60)) for q in (g.TOP[:5], g.BOT[:-6:-1])]; [p.ink(np.array([q[-1], q[-1] + nr(q)[-1] * sd * .030, q[-1] + nr(q)[-1] * sd * .060]), .016, (0, .3)) for q, sd in ((g.UP, -1), (g.LO, 1))]; m, bb = p.pm(np.vstack([g.UP, [(.783, -.166), (.792, .111)], g.LO[::-1]])); y = slice(bb[1], bb[3]), slice(bb[0], bb[2]); p.a[y] *= 1 - m; p.c[y] *= (1 - m)[..., None]; glow(p, .15); front.append(out(p))
    p = new(7); A.jaw(p, g.LO, -1, nl_, ml); glow(p, .12); front.append(out(p)); p = new(8); A.jaw(p, g.UP, 1, nu_, mu); glow(p, .12); front.append(out(p)); return back, front


def ball(u, rb, lw=5.0):
    """Круг ровно с 6,700 шарами, радиус rb * u, своя белая черта."""
    import s7_tri as T; R = rb * u; lw = lw * u / 700; S = int(2 * R + 14); c = S / 2; q, r = T.pile(); k = (R - lw / 2 - 1) / T.RC; assert len(q) == 6700; yy, xx = np.mgrid[0:S, 0:S]; d = np.hypot(xx + .5 - c, yy + .5 - c); f = np.repeat((np.clip(lw / 2 + .5 - np.abs(d - R), 0, 1) * 255)[..., None], 3, 2).astype(np.float32); T.splat(f, (q[:, 0] - T.C0[0]) * k + c, (q[:, 1] - T.C0[1]) * k + c, np.full(len(q), r * k), T.rainbow(q)); a = np.clip(R + lw / 2 + .5 - d, 0, 1) * 255; return np.dstack([f.clip(0, 255) * (a / 255)[..., None], a]).astype(np.float32)


def scene(u, box, g, **k):
    """Вся третья картинка: глотка, круг с шарами, тени, рыба. RGBA, цвет умножен на прозрачность."""
    back, front = layers(g, u, box, **k); f = np.zeros_like(back[0]); add = lambda q: f.__setitem__(slice(None), np.dstack([f[..., :3] * (1 - q[..., 3:] / 255) + q[..., :3], 255 - (255 - f[..., 3]) * (1 - q[..., 3] / 255)])); [add(q) for q in back]
    d = ball(u, g.rb); s = d.shape[0]; x, y = int(round(-box[0] * u - s / 2)), int(round(-box[1] * u - s / 2)); q = np.zeros_like(f); H, W = f.shape[:2]; x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + s), min(H, y + s); q[y0:y1, x0:x1] = d[y0 - y:y1 - y, x0 - x:x1 - x]; add(q); [add(v) for v in front]; return f


CUTS = ((0, 404), (416, 876), (888, 1920)); LINE = 112                                       # LINE — общая высота середины всех надписей
JAW = dict(up=((-435, 50), (-412, -40), (-348, -150), (-245, -245), (-115, -305), (30, -335), (170, -342), (270, -328)), lo=((-435, 50), (-402, 155), (-322, 250), (-200, 318), (-50, 345), (110, 325), (235, 260), (320, 175)),
           top=((300, -344), (292, -382), (235, -406), (140, -416), (20, -424), (-110, -428), (-240, -432), (-372, -468), (-470, -452), (-570, -400), (-680, -340), (-830, -220), (-930, -120), (-1030, -40), (-1110, 20), (-1180, 60), (-1230, 80), (-1280, 100)),
           bot=((-1180, 220), (-1030, 260), (-880, 340), (-710, 440), (-550, 510), (-390, 550), (-230, 565), (-70, 560), (90, 530), (210, 485), (300, 425), (360, 345), (382, 260), (376, 190), (350, 160)), eye=(-380, -328), behind=((-545, 60), (-640, -50), (-640, 190), (-830, 40)), ball=(0, 0, 296))                                                          # пиксели обложки от середины шара
LAMP = dict(lamp=(-452, -528), line=((-372, -462), (-344, -520), (-352, -578), (-392, -603), (-432, -580)), r=42)


def small(cuts, R=(264, 318), cy=(668, 664), dx=(-4, 4)):
    """Экраны 1 и 2 — как на обложке v7: летит один шар; полкруга, 3,350."""
    import s7_tri as T; mid = [(a + b) / 2 for a, b in cuts[:2]]; a, b = T.blank(), T.blank(); c, r = (mid[0] + dx[0], cy[0]), R[0]; e = (c[0] + .10 * r, c[1] - .38 * r); T.stage(a, c, r, 0, .47, ball=(e, r * .165, T.arc((c[0] + .72 * r, c[1] - .04 * r), e, .32 * r)), jaw=-8.0, nod=0.0, sway=0.0); T.stage(b, (mid[1] + dx[1], cy[1]), R[1], 3350, .74, jaw=2.0); return a, b


def label(im, x0, x1, s, size, col, y=LINE):
    """Надпись ровно посередине экрана x0..x1: середина меряется по нарисованным буквам, запятая по высоте не считается."""
    import s7_tri as T; box = lambda q: (lambda a: (np.flatnonzero(a.any(0))[[0, -1]], np.flatnonzero(a.any(1))[[0, -1]]))(np.asarray(q)[..., 3] > 127); t = Image.new("RGBA", (T.W, T.H)); T.num(t, 960, 400, s, size, col, edge=0); u = Image.new("RGBA", (T.W, T.H)); T.num(u, 960, 400, s.replace(",", ""), size, col, edge=0); (a, b), _ = box(t); _, (c, d) = box(u)
    dx, dy = (x0 + x1 - 1 - a - b) / 2, y - (c + d) / 2; T.num(im, 960 + round(dx), 400 + round(dy), s, size, col, edge=.03); return int(a + round(dx) - x0), int(x1 - 1 - b - round(dx))


def soften(f, sig=105, k=.75, top=30):
    """Лёгкий отсвет самой картинки на чёрном (как в ролике): фон не бывает темнее отсвета, краёв и колец нет. f — картинка экрана, float."""
    q = cv2.GaussianBlur(f, (0, 0), sig, borderType=cv2.BORDER_REFLECT) * k; m = q.max(2); q *= (top * (1 - np.exp(-m / top)) / np.maximum(m, 1e-3))[..., None]; q = np.maximum(q - 3.0, 0); q += np.random.default_rng(3).uniform(-.7, .7, q.shape[:2])[..., None] * (q.max(2) > .3)[..., None]; return np.maximum(f, q)


def cover(name="cover_angler_v9.jpg", ss=2, c=(None, 654), Rf=676, cuts=CUTS, R=(240, 296), size=(122, 160, 216), glow=True):
    """Обложка v9: 1 BALL → 3,350 → 6,700. Надписи, круги и шар в пасти стоят ровно посередине своих экранов; челюсть настоящая, шар целиком внутри (правки пользователя 29.12.2026)."""
    import clean_meta; import s7_tri as T; mid = [(a + b) / 2 for a, b in cuts]; a, b = cuts[2]; cb = np.array([c[0] or mid[2], c[1]]); g = Real(**{k: tuple(np.array(v, float) + cb) if k == "eye" else (*cb, v[2]) if k == "ball" else [tuple(np.array(q, float) + cb) for q in v] for k, v in JAW.items()}, Rf=Rf); f = lambda q: tuple(np.array(q, float) / Rf)
    box = (a - cb[0]) / Rf, -cb[1] / Rf, (b - cb[0]) / Rf, (T.H - cb[1]) / Rf; q = scene(Rf * ss, box, g, lamp=f(LAMP["lamp"]), line=[f(v) for v in LAMP["line"]], lampr=LAMP["r"] / Rf)[..., :3]; q = cv2.resize(q, (b - a, T.H), interpolation=cv2.INTER_AREA)
    P = [np.asarray(im.convert("RGB")).astype(np.float32)[:, x0:x1] for im, (x0, x1) in zip(small(cuts, R, dx=(0, 0)), cuts)] + [q.clip(0, 255)]; im = Image.new("RGBA", (T.W, T.H), (255, 255, 255, 255)); [im.paste(Image.fromarray((soften(v) if glow else v).clip(0, 255).astype(np.uint8)).convert("RGBA"), (x0, 0)) for v, (x0, x1) in zip(P, cuts)]
    print("поля слева и справа от надписей:", [label(im, *cut, t, z, col) for cut, t, z, col in zip(cuts, ("1 BALL", "3,350", "6,700"), size, (T.WHITE, T.WHITE, T.YEL))]); im = im.convert("RGB"); im.save(T.D / name, quality=93); clean_meta.check(T.D / name); print(T.D / name, im.size, (T.D / name).stat().st_size // 1024, "КБ"); return im


if __name__ == "__main__": cover(ss=int(sys.argv[1]) if len(sys.argv) > 1 else 2)
