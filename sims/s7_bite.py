"""Три обложки «Удильщика» v12 (слова 29.12.2026: «шар больше, типо он кусает шар который не вмещается впасть и он как бы сжимается по принципу мягкого шарика для собак»; «3 варианта обложек: самую первую с двумя вариантами, эту, и с двумы вариантами но с 6700 из второй»).
v12: «шары типо вылетает из треснувшей стороны и цыфру давай сделаем 9670», «должно потоком большим выходить»; разметка: первый экран «МЕНЬШЕ», второй «КРАСИВЕЕ» и шире.
1 — два экрана: 1 BALL | 9,670 BALLS, рыба в углу полного круга (первая обложка). 2 — три экрана: 1 BALL | 3,350 | 9,670. 3 — два экрана: 1 BALL | 9,670 из второй.
Рыба на всех экранах одна и та же (angler.py): голова, оба глаза, шипы, шов и зубы не меняются. Там, где она огромная, нижняя челюсть открыта шире и голова поднята, а круг с шарами — мягкий мешок (s7_soft.py): зубы его сдавили, он выпирает наружу, треснул, и из трещины хлещет большой поток шаров. Вместе с вылетевшими нарисовано ровно 9,670.
Рисуют те же функции, что в angler.py, только точки проходят через гладкое отображение phi (тонкая пластина): покой → раскрытая пасть.
Единицы: середина шара (0, 0), 1 = размер рыбы (RF пикселей), y вниз. python3 s7_bite.py [1 2 3] [ss=2] → out/s2d07/cover_angler_v12_N.jpg"""
import math, sys
import cv2
import numpy as np
from PIL import Image
import angler as A
from angler_ink import cr
from inkpaint import INK, Pt, V, blob, nr, rs, ss
ss_ = ss

kf = lambda t, *k: np.interp(t, *zip(*k))


def tps(src, dst, lam=1e-5):
    """Гладкое отображение плоскости по парам точек."""
    src, dst = np.asarray(src, float), np.asarray(dst, float); U = lambda a, b: (lambda d: d * np.log(d + 1e-12))(((a[:, None] - b[None]) ** 2).sum(2)); n = len(src); P = lambda q: np.c_[np.ones(len(q)), q]
    M = np.zeros((n + 3, n + 3)); M[:n, :n] = U(src, src) + lam * np.eye(n); M[:n, n:] = P(src); M[n:, :n] = P(src).T; w = np.linalg.solve(M, np.r_[dst, np.zeros((3, 2))]); return lambda q: (lambda q: U(q, src) @ w[:n] + P(q) @ w[n:])(np.asarray(q, float).reshape(-1, 2))


class Same:
    """Та же рыба с широко открытой пастью. th — насколько нижняя челюсть опущена вокруг угла рта, up — насколько поднята вся рыба (градусы). Голова и спина жёсткие: форма как в покое; тянутся только щека и горло.
    Шар — самый большой, который целиком помещается между губами и концами челюстей (rb, в единицах рыбы); fill < 1 — чуть меньше."""
    HEAD = [(-.30, -.20), (-.45, -.30), (-.62, -.30), (-.85, -.25), (-1.05, -.10), (-.62, -.05), (-.80, .05), (-1.00, .15), (-1.20, .10), (-1.35, .30), (-1.15, .42), (-1.50, .45), (-1.30, .60), (.06, -.22), (-.45, -.05)]; CHIN = [(-.25, .82), (.0, .80), (.18, .74), (.34, .62), (.42, .48)]
    def __init__(s, th=30, up=24, fill=1.0):
        h = np.array(A.HINGE); turn = lambda q, a, c: (lambda a: (np.asarray(q, float) - c) @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]).T + c)(math.radians(a)); T, B = np.array(A.TOP), np.array(A.BOT); u, l = rs(A.UP, 121), rs(A.LO, 121)
        L = turn(l, th, h); w = [0, 0, 0, .02, .08, .22, .46, .76] + [1] * 8; B2 = np.array([turn(q, th * k, h) for q, k in zip(B, w)]); P = np.vstack([u, L[::-1]]).astype(np.float32); X, Y = np.meshgrid(np.linspace(-.6, .7, 300), np.linspace(-.4, 1.5, 300)); d = np.array([cv2.pointPolygonTest(P, (float(a), float(b)), True) for a, b in zip(X.ravel(), Y.ravel())]); i = int(d.argmax()); s.c, s.rb = np.array([X.ravel()[i], Y.ravel()[i]]), float(d[i]) * fill
        f = s.put = lambda q: turn(q, -up, s.c) - s.c; s.back = lambda q: turn(np.asarray(q, float) + s.c, up, s.c); s.UP, s.LO, s.TOP, s.BOT, s.H = f(u), f(L), f(T), f(B2), f(h[None])[0]; g = math.radians(-up); s.Q = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]]); s.eye = f(np.array(A.EYE[:2])[None])[0]
        s.th, s.up, s.low = th, up, lambda q: f(turn(q, th, h))
        s.mouth = np.vstack([s.UP, f([u[-1] + (.45, -.25)]), f([turn(l[-1] + (.37, -.20), th, h)]), s.LO[::-1]])
        a = np.linspace(0, 2 * np.pi, 13)[:-1]; E = np.array(A.EYE[:2]); ring = np.vstack([E + .15 * np.stack([np.cos(a), np.sin(a)], 1), E[None], E + .075 * np.stack([np.cos(a), np.sin(a)], 1)]); H = np.array(s.HEAD); C = np.array(s.CHIN); k = np.linspace(0, 120, 21).round().astype(int); ck = np.array([(-.80, .55, .16), (-.95, .72, .10), (-.72, .72, .34), (-.60, .84, .50)]); cd = np.array([turn(q[:2], th * q[2], h) for q in ck])
        src = np.vstack([u[k], l[k][1:], T[1:], B[:-1], ring, H, C, ck[:, :2]]); dst = np.vstack([u[k], L[k][1:], T[1:], B2[:-1], ring, H, turn(C, th, h), cd]); s.phi, inv = tps(src, f(dst)), tps(f(dst), src); s.inv = inv


class BPt(Pt):
    """Тот же холст, но точки идут через phi."""
    phi = inv = None
    def pm(s, *a, **k): m, b = Pt.pm(s, *a, **k); return (m, b) if m is not None else (np.zeros((1, 1), np.float32), (0, 0, 1, 1))                       # фигура целиком за краем экрана
    def sm(s, *a, **k): m, b = Pt.sm(s, *a, **k); return (m, b) if m is not None else (np.zeros((1, 1), np.float32), (0, 0, 1, 1))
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


def rows(g, k=1.0):
    """Те же зубы, что в angler.py: стоят на тех же местах губы и повёрнуты вместе с челюстью; k — длина."""
    q = lambda R, move, a: [(move(np.array(b, float)[None])[0], ang + a, L * k, w * k ** .5, c, n) for b, ang, L, w, c, n in R]; return (q(A.NEAR_U, g.put, -g.up), q(A.MID_U, g.put, -g.up)), (q(A.NEAR_L, g.low, g.th - g.up), q(A.MID_L, g.low, g.th - g.up))


def layers(g, u, box, lamp=None, line=None, lampr=.080, seed=11, k=1.0):
    """back — за шаром; front — перед шаром. Картинки RGBA (цвет умножен на прозрачность)."""
    new = lambda s=0, bend=True: (lambda p: (setattr(p, "phi", g.phi if bend else None), setattr(p, "inv", g.inv if bend else None), p)[2])(BPt(u, box, seed + s)); out = lambda p: np.dstack([np.clip(p.c, 0, 255), p.a * 255]).astype(np.float32); (nu_, mu), (nl_, ml) = rows(g, k); glow = lambda p, a: lamp is not None and A.warm(p, a, np.array(lamp))
    eye = A.dead_eye; keep = A.dead_eye, A.skin_dots, A.warm, A.MOUTH
    def gold(p, x, y, R): f3 = p.f3; p.f3 = f3 * .35 - .55; rigid(p, (x, y), g.put(np.array([[x, y]], float))[0], g.Q, lambda: eye(p, x, y, R)); p.f3 = f3                                       # глаз всегда золотой: белёсой плёнки мало при любой крупности
    back, front = [], []
    try:
        A.dead_eye, A.skin_dots, A.warm, A.MOUTH = gold, dots, lambda *a, **k: None, np.array([(-.10, .30), (-.08, .30), (-.09, .32)])
        for f in (A.back, A.inside): p = new(len(back)); f(p); back.append(out(p))
        p = new(3, False); [p.air(q, .150, .040, V(6, 3, 4), .62) for q in (g.UP[8:], g.LO[8:])]; m, _ = p.pm(g.E, (0, 0, p.W, p.H)); p.a *= m; p.c *= m[..., None]; front.append(out(p))                                                                              # тень челюстей на шаре
        p = new(4); A.far(p); front.append(out(p))
        if line is not None: p = new(5, False); rod(p, line, lamp, lampr); front.append(out(p))
        p = new(6); A.skin(p); p.phi = p.inv = None; m, bb = p.pm(g.mouth); y = slice(bb[1], bb[3]), slice(bb[0], bb[2]); p.a[y] *= 1 - m; p.c[y] *= (1 - m)[..., None]; keep[2](p, .15, np.array(lamp)) if lamp is not None else None; front.append(out(p)); p = new(7); A.paw(p); front.append(out(p))
    finally: A.dead_eye, A.skin_dots, A.warm, A.MOUTH = keep
    for q, side, R in ((g.LO, -1, (nl_, ml)), (g.UP, 1, (nu_, mu))): p = new(8, False); A.jaw(p, q, side, *R); glow(p, .12); front.append(out(p))
    return back, front


def soften_ball(g, k):
    """Мягкий шар в пасти g: край по красной линии пользователя, у каждого зуба вмятина, шарики раздвинуты зубами (s7_soft.py). Кладёт в g край E, места P, радиус r (в единицах рыбы) и цвета."""
    import s7_soft as F; E0 = F.edge([]); fangs, bites = [], []; (nu_, _), (nl_, _) = rows(g, k)
    for b, a, L, w, c, n in nu_ + nl_:
        q = np.array(b) * RF, a, L * RF, w * RF, c, n; d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); m = q[0] + d * np.linspace(0, q[2], 60)[:, None]; e = np.hypot(*(m[:, None] - E0[None, ::4]).transpose(2, 0, 1)); i = np.unravel_index(e.argmin(), e.shape)[0]
        if e.min() < 6 and q[2] > 60 and m[i][0] > -229: fangs.append(q); bites.append((m[i], d, min(34.0, 8 + .17 * q[2] * (1 - i / 60))))
    z = F.squash(fangs, bites, out=OUT_); F.report(z["P"], float(z["r"])); print("в мешке", len(z["P"]), "вылетело", len(z["JP"]), "всего", len(z["P"]) + len(z["JP"])); assert len(z["P"]) + len(z["JP"]) == N; g.P, g.r, g.C, g.E = z["P"] / RF, float(z["r"]) / RF, z["C"], z["E"] / RF; g.J = z["JP"] / RF, z["JR"] / RF, z["JC"], z["JD"], z["JS"]


def bag(u, box, g, lw=6.0):
    """Мягкий шар: шарики, белая черта с дырой на месте трещины, рваный край, тонкие трещины и большой поток вылетевших шариков. RGBA во весь холст."""
    from s3_base import splat; import s7_soft as F; W_, H_ = int(round((box[2] - box[0]) * u)), int(round((box[3] - box[1]) * u)); o = np.array(box[:2]); k = u / RF; X = lambda q: (np.asarray(q, float) - o) * u; Z = lambda q: X(np.asarray(q, float) / RF); I = lambda q: np.round(np.asarray(q) * 16).astype(np.int32); th = lambda v: max(1, int(round(v * k))); f = np.zeros((H_, W_, 3), np.float32); m = np.zeros((H_, W_), np.uint8); cv2.fillPoly(m, [I(X(g.E))], 255, cv2.LINE_AA, 4); cv2.fillPoly(m, [I(Z(F.window()))], 0, cv2.LINE_AA, 4)
    def ink(q, w, col, closed=False):
        l = np.zeros((H_, W_), np.uint8); cv2.polylines(l, [I(q)], closed, 255, th(w), cv2.LINE_AA, 4); a = l[..., None].astype(np.float32) / 255; f[:] = f * (1 - a) + np.array(col, np.float32) * a; m[:] = np.maximum(m, l)
    p = X(g.P); E = g.E * RF; A_, B_ = np.array(F.TEAR[0], float), np.array(F.TEAR[-1], float); i, j = int(np.hypot(*(E - A_).T).argmin()), int(np.hypot(*(E - B_).T).argmin()); ring = np.roll(E, -j, 0); cut = (i - j) % len(E); up = ring[:cut + 1]; ring = up if np.hypot(*(up - (0, 194)).T).min() < np.hypot(*(ring[cut:] - (0, 194)).T).min() else ring[cut:]                      # белая черта без отколотого куска: та часть, что идёт низом
    ink(Z(ring), lw, (255, 255, 255)); splat(f, p[:, 0], p[:, 1], np.full(len(p), g.r * u * 1.02), g.C)
    for q in CRACKS: ink(Z(q), 4.6, (8, 6, 10)); ink(Z(np.array(q) + (-1.2, 1.2)), 1.7, (255, 255, 255))
    ink(Z(np.array(F.TEAR) + (1.5, -3.5)), 8.5, (0, 0, 0)); ink(Z(F.TEAR), 5.0, (255, 255, 255)); P, r, C, D, S = g.J; q, r = X(P), r * u; n = np.arange(len(q))
    if TRAIL:
        G_, a = np.zeros_like(f), np.zeros((H_, W_), np.float32)
        for x, y, w, c, d, s_ in zip(q[n, 0], q[n, 1], r[n], C[n], D[n], S[n]):
            L = w * TRAIL * np.clip(s_ / 500, 0, 1)
            if L > 2: b = np.array([[x, y], [x - d[0] * L, y - d[1] * L]]); l = (int(b[:, 0].min() - w - 2), int(b[:, 1].min() - w - 2), int(b[:, 0].max() + w + 3), int(b[:, 1].max() + w + 3)); l = (max(0, l[0]), max(0, l[1]), min(W_, l[2]), min(H_, l[3])); yy, xx = np.mgrid[l[1]:l[3], l[0]:l[2]]; t = np.clip(((x - xx - .5) * d[0] + (y - yy - .5) * d[1]) / L, 0, 1); h = np.hypot(xx + .5 - x + d[0] * L * t, yy + .5 - y + d[1] * L * t); v = np.clip(w * (1 - .75 * t) - h + .5, 0, 1) * .55 * (1 - t) ** 1.3; R_ = slice(l[1], l[3]), slice(l[0], l[2]); f[R_] = f[R_] * (1 - v[..., None]) + c * v[..., None]; m[R_] = np.maximum(m[R_], (v * 255).astype(np.uint8))
    splat(f, q[n, 0], q[n, 1], r[n], C[n]); [cv2.circle(m, (int(x * 16), int(y * 16)), int(w * 16), 255, -1, cv2.LINE_AA, 4) for x, y, w in zip(q[:, 0], q[:, 1], r)]; a = m.astype(np.float32); return np.dstack([f.clip(0, 255) * (a / 255)[..., None], a])


def scene(u, box, g, **k):
    """Вся третья картинка: глотка, мягкий шар, тени, рыба. RGBA, цвет умножен на прозрачность."""
    soften_ball(g, k.get("k", 1.0)); back, front = layers(g, u, box, **k); f = np.zeros_like(back[0]); add = lambda q: f.__setitem__(slice(None), np.dstack([f[..., :3] * (1 - q[..., 3:] / 255) + q[..., :3], 255 - (255 - f[..., 3]) * (1 - q[..., 3] / 255)])); [add(q) for q in back + [bag(u, box, g)] + front]; return f


N, OUT_ = 9670, 1950; TRAIL = 0.0                                                             # сколько шаров всего и сколько из них вылетело; длина хвостика в радиусах
CRACKS = [((127, -239), (104, -228), (97, -203), (68, -190), (60, -168)), ((118, -176), (103, -152), (116, -128), (98, -100), (104, -78)), ((218, -187), (226, -160), (211, -138), (224, -108)), ((272, -220), (291, -200), (283, -176), (306, -150), (300, -128))]          # тонкие трещины от рваного края вглубь
CUTS = ((0, 316), (328, 978), (990, 1920)); LINE = 104                                       # LINE — общая высота середины всех надписей
POSE = dict(th=30, up=24); RF, CY = 584, 712                                                 # раствор пасти, наклон головы; пикселей в единице рыбы, высота середины шара
LAMP = dict(lamp=(-452, -590), line=((-292, -455), (-306, -560), (-342, -636), (-398, -664), (-446, -640)), r=42)                 # пиксели от середины шара


def pearl(f, c, r, path, col=(228, 231, 236), a=(.74, .10)):
    """Первый шар нейтральный, жемчужно-белый; след такой же, как был (уменьшенные копии шара), но того же нейтрального цвета и полупрозрачный: к хвосту тает (правка 29.12.2026). f — картинка экрана, float."""
    from s3_base import splat; P = np.asarray(path, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; yy, xx = np.mgrid[0:f.shape[0], 0:f.shape[1]]; o = []; x = r * .62
    while x < L[-1]: t = x / L[-1]; q = r * (1 - t) ** .75; q > 1.5 and o.append((*[np.interp(L[-1] - x, L, P[:, k]) for k in (0, 1)], q, t)); x += max(q, 1.5) * .62
    T, M = np.zeros_like(f), np.zeros(f.shape[:2], np.float32)
    for x, y, q, t in o[::-1]: splat(T, np.array([x]), np.array([y]), np.array([q]), np.array([col], np.float32)); m = np.clip(q - np.hypot(xx + .5 - x, yy + .5 - y), 0, 1); M = M * (1 - m) + m * (a[1] + (a[0] - a[1]) * (1 - t) ** 1.2)
    f += (T - f) * M[..., None]; splat(f, np.array([c[0]], float), np.array([c[1]], float), np.array([float(r)]), np.array([col], np.float32)); return f


def first(x0, x1, R=138, cy=672):
    """Экран 1: узкий, маленький круг целиком, крошечная рыба и летит один шар (разметка 29.12.2026: «МЕНЬШЕ»)."""
    import s7_tri as T; c = ((x0 + x1) / 2, cy); e = (c[0] + .10 * R, c[1] - .38 * R); f = np.zeros((T.H, T.W, 3), np.float32); pearl(f, e, R * .165, T.arc((c[0] + .72 * R, c[1] - .04 * R), e, .32 * R)); a = Image.fromarray(f.clip(0, 255).astype(np.uint8)).convert("RGBA"); T.stage(a, c, R, 0, .47, jaw=-8.0, nod=0.0, sway=0.0); return np.asarray(a.convert("RGB")).astype(np.float32)[:, x0:x1]


def middle(x0, x1, ss=2, R=300, cy=672, at=11):
    """Экран 2: шире и красивее (разметка 29.12.2026: «КРАСИВЕЕ», граница вправо): круг целиком, рыба среднего роста, 3,350 шаров радужной волной взлетают по стенке (s7_wave.py, физика сцены 1; at — кадр волны)."""
    import s7_cover as C; import s7_tri as T; import s7_grow as G; import s7_wave as Q; from s3_base import hue_rgb, splat
    if not Q.F.exists(): Q.wave()
    z = np.load(Q.F); s, jaw = float(z["s"]), float(z["jaw"]); w, h = (x1 - x0) * ss, T.H * ss; c = np.array([w / 2, cy * ss]); k = R * ss / G.R; f = C.ringed(w, h, c, R * ss, 6.0 * ss); L = A.layers(1012); back, front = A.pose(L, 1012, jaw, 0.0, 0.0); o, r = c + C.ANCHOR * R * ss * (1 - s), R * ss * s; [A.stamp(f, q, 1012, o, r) for q in back]; P = z["P"][at].astype(float); assert len(P) == 3350; _, M = G.table(); X, Y = G.local(P[:, 0], P[:, 1], G.pose(s)); m = G.cells(M, jaw, P, G.pose(s)); dim = .34 + .44 * ss_(.30, 1.0, np.hypot(X - A.HINGE[0], Y - A.HINGE[1])); q = (P - (G.CX, G.CY)) * k + c
    splat(f, q[:, 0], q[:, 1], np.full(len(q), float(z["r"]) * k * 1.01), (hue_rgb(z["hue"] % 1).astype(np.float32) * np.where(m > 0, dim, 1.0)[:, None]).astype(np.float32)); [A.stamp(f, q, 1012, o, r) for q in front]; return cv2.resize(f.clip(0, 255), (x1 - x0, T.H), interpolation=cv2.INTER_AREA)


def label(im, x0, x1, s, size, col, y=LINE):
    """Надпись ровно посередине экрана x0..x1: середина меряется по нарисованным буквам, запятая по высоте не считается."""
    import s7_tri as T; box = lambda q: (lambda a: (np.flatnonzero(a.any(0))[[0, -1]], np.flatnonzero(a.any(1))[[0, -1]]))(np.asarray(q)[..., 3] > 127); t = Image.new("RGBA", (T.W, T.H)); T.num(t, 960, 400, s, size, col, edge=0); u = Image.new("RGBA", (T.W, T.H)); T.num(u, 960, 400, s.replace(",", ""), size, col, edge=0); (a, b), _ = box(t); _, (c, d) = box(u)
    dx, dy = (x0 + x1 - 1 - a - b) / 2, y - (c + d) / 2; T.num(im, 960 + round(dx), 400 + round(dy), s, size, col, edge=.03); return int(a + round(dx) - x0), int(x1 - 1 - b - round(dx))


def soften(f, sig=105, k=.75, top=30):
    """Лёгкий отсвет самой картинки на чёрном (как в ролике): фон не бывает темнее отсвета, краёв и колец нет. f — картинка экрана, float."""
    q = cv2.GaussianBlur(f, (0, 0), sig, borderType=cv2.BORDER_REFLECT) * k; m = q.max(2); q *= (top * (1 - np.exp(-m / top)) / np.maximum(m, 1e-3))[..., None]; q = np.maximum(q - 3.0, 0); q += np.random.default_rng(3).uniform(-.7, .7, q.shape[:2])[..., None] * (q.max(2) > .3)[..., None]; return np.maximum(f, q)


def third(x0, x1, ss=2, dx=0, lamp=LAMP, k=.82):
    """Огромная рыба кусает мягкий шар: экран x0..x1, середина шара в середине экрана + dx."""
    import s7_tri as T; cb = (x0 + x1) / 2 + dx; f = lambda q, d=0: ((q[0] + d) / RF, q[1] / RF); box = (x0 - cb) / RF, -CY / RF, (x1 - cb) / RF, (T.H - CY) / RF; q = scene(RF * ss, box, Same(**POSE), lamp=f(lamp["lamp"]), line=[f(v) for v in lamp["line"]], lampr=lamp["r"] / RF, k=k)[..., :3]; return cv2.resize(q, (x1 - x0, T.H), interpolation=cv2.INTER_AREA)


def halves(n, rc=None, cy=None):
    """Половины первой обложки: маленькая рыба и один шар, или рыба в углу полного круга с n шарами."""
    import s7_cover as C; keep = C.RC, C.C0
    if n: return C.half(n, 9, 1.5, 3)
    if rc: C.RC, C.C0 = rc, (C.C0[0], cy)                                       # круг пониже, чтобы надпись его не задевала
    f = np.zeros((C.H, C.HW, 3), np.float32); k = C.RC / 506; q = C.C0[0] + C.BALL[0] * C.RC, C.C0[1] + C.BALL[1] * C.RC; pearl(f, q, 60, C.flown(q, (C.FLY[0] * k, C.FLY[1] * k), 1500 * k, .80)); g = C.half(0, -8, 0, 0, None, C.SMALL); C.RC, C.C0 = keep; return np.maximum(f, g)


TWO = ((0, 954), (966, 1920)); NAME = "cover_angler_v12_{}.jpg"; SHIFT = dict(dx=16, lamp=dict(LAMP, lamp=(-424, -590), line=((-288, -455), (-298, -560), (-326, -636), (-376, -664), (-419, -640))))


def cover(no=2, ss=2):
    import clean_meta; import s7_tri as T; W_, Y = T.WHITE, T.YEL
    if no == 1: cuts, P, words = TWO, [halves(0), halves(N)], (("1 BALL", 150, W_), (f"{N:,} BALLS", 132, Y))
    elif no == 2: cuts = CUTS; P = [first(*cuts[0]), middle(*cuts[1], ss), third(*cuts[2], ss, **SHIFT)]; words = (("1 BALL", 92, W_), ("3,350", 164, W_), (f"{N:,}", 204, Y))
    else: cuts, P, words = TWO, [halves(0, 444.0, 628.0), third(*TWO[1], ss, **SHIFT)], (("1 BALL", 150, W_), (f"{N:,}", 204, Y))
    im = Image.new("RGBA", (T.W, T.H), (255, 255, 255, 255)); [im.paste(Image.fromarray(soften(v.clip(0, 255)).clip(0, 255).astype(np.uint8)).convert("RGBA"), (c[0], 0)) for v, c in zip(P, cuts)]; y = 76 if no == 1 else LINE; f = T.D / NAME.format(no)
    print("поля слева и справа от надписей:", [label(im, *c, t, z, col, y) for c, (t, z, col) in zip(cuts, words)]); im = im.convert("RGB"); im.save(f, quality=93); clean_meta.check(f); print(f, im.size, f.stat().st_size // 1024, "КБ"); return im


if __name__ == "__main__":
    a = sys.argv[1:]; z = [int(v[3:]) for v in a if v.startswith("ss=")] or [2]; [cover(int(v), z[0]) for v in ([v for v in a if not v.startswith("ss=")] or "123")]
