"""Рисование тушью и аэрографом для наших персонажей (27.12.2026): плоская иллюстрация, вид сбоку, без объёмного света. Линия тушью переменной толщины, мягкая тень с зерном, складка кожи,
крапинки, рваные плавники, зубы-ножи; Rig — складывание готовых слоёв: челюсть вокруг сустава, вся фигура целиком. Единицы свои (у удильщика: центр круга 0, радиус 1, y вниз)."""
import math
import cv2
import numpy as np
from angler_ink import cr

V = lambda *c: np.array(c, np.float32)
INK = V(8, 6, 6)


def rs(q, n):
    """Кривая равными шагами."""
    q = np.asarray(q, float); g = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.linspace(0, g[-1], n); return np.stack([np.interp(u, g, q[:, k]) for k in (0, 1)], 1)


def nr(q): d = np.gradient(np.asarray(q, float), axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; return np.stack([-d[:, 1], d[:, 0]], 1)
def at(q, u): q = rs(q, 400); k = np.clip(np.asarray(u) * 399, 0, 399).astype(int); return q[k]
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Pt:
    """Холст с прозрачностью: заливка, аэрограф с зерном, тушь переменной толщины, складка кожи."""
    def __init__(s, u, box, seed=7):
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
    def fold(s, q, side=1, w=.011, dark=.80, ds=.045, light=.42, ls=.030, dc=INK, lc=V(120, 120, 120), ends=(.30, .40), fade=(.25, .30)):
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


def web(p, B, T, seed=3, streaks=22, holes=(), spine=.034, dark=.13, body=V(120, 88, 32), tip=V(214, 170, 82), root=V(16, 20, 32), pale=V(250, 226, 160), mid_=V(176, 128, 44), bone=V(66, 84, 114), rim=V(160, 206, 240), tears=(.34, .58)):
    """Рваный плавник: лучи, перепонка со штрихами, у корня темно, край в лохмотьях. B — корни лучей, T — концы."""
    rg = np.random.default_rng(seed); B, T = np.array(B, float), np.array(T, float); n = len(B); out = []
    for k in range(n - 1):
        a, b = T[k], T[k + 1]; ba, bb_ = B[k], B[k + 1]; deep = rg.uniform(*tears); j = rg.integers(5, 8)
        for i in range(j): u = i / j; v = 1 - deep * math.sin(math.pi * min(1, u * 1.02)) ** .8 + (rg.uniform(-.13, .07) if i % 2 else rg.uniform(.0, .10)) * (i > 0) * min(1, deep * 2.4); r0 = ba * (1 - u) + bb_ * u; r1 = a * (1 - u) + b * u; out.append(r0 + (r1 - r0) * v)
    edge_ = np.vstack([out, [T[-1]]]); poly = np.vstack([edge_, B[::-1]]); p.ink(np.vstack([poly, poly[:1]]), .017, (0, 0), n=max(200, 40 * n), wob=.2); p.fill(poly, body); m, bb = p.pm(poly); c = np.zeros((p.H, p.W), np.float32); c[bb[1]:bb[3], bb[0]:bb[2]] = m; p.clip = c
    p.air(edge_, .070, .030, tip, .75, .35); p.air(B, dark * 2.0, dark * .42, root, 1.0, .25); p.air((B * .62 + T * .38), .05, .035, body * .5, .55)
    for k in range(n - 1):
        for i in range(streaks):
            u = (i + rg.uniform(.1, .9)) / streaks; v0, v1 = sorted(rg.uniform(.05, 1.0, 2)); v1 = max(v1, min(1, v0 + .3)); r0 = B[k] * (1 - u) + B[k + 1] * u; r1 = T[k] * (1 - u) + T[k + 1] * u; s0, s1 = r0 + (r1 - r0) * v0, r0 + (r1 - r0) * v1; w_ = rg.random(); mid = (s0 + s1) / 2 + rg.uniform(-.007, .007, 2)
            p.ink(cr([s0, mid, s1], 6), .0062 if w_ < .5 else .0048, (.25, .6), INK if w_ < .5 else pale if w_ < .78 else mid_, rg.uniform(.45, .95))
    p.clip = None
    for k, u, v, r in holes: r0 = B[k] * (1 - u) + B[k + 1] * u; r1 = T[k] * (1 - u) + T[k + 1] * u; h = r0 + (r1 - r0) * v; g = math.atan2(*(r1 - r0)[::-1]); q = blob(*h, r, rg, 9, .35, .55, g); m, bb = p.pm(q); y = slice(bb[1], bb[3]), slice(bb[0], bb[2]); p.a[y] *= 1 - m; p.c[y] *= (1 - m)[..., None]; p.ink(np.vstack([q, q[:3]]), .0095, (0, 0), wob=.3, n=40)
    for a, b in zip(B, T): d = b - a; e = np.array([-d[1], d[0]]) / np.hypot(*d); q = cr([a, a + d * .5 + e * .020, b + d * .10 + e * .004], 12); p.ink(q, spine, (0, .95), wob=.04); p.ink(q, spine * .60, (0, .95), bone, wob=.04); p.ink(q - e * spine * .10, spine * .20, (.05, .9), rim, .85); [p.ink(np.array([q[i] - e * spine * .28 * (1 - i / len(q)), q[i] + e * spine * .28 * (1 - i / len(q))]), .0045, (0, 0), a=.7) for i in range(4, len(q) - 8, 4)]


def side_of(p, q, side, far=3.0):
    """Маска: всё, что внутри пасти от края губы q (от угла рта к носу)."""
    reg = np.vstack([q, [q[-1] + (.5, -.10 * side), (1.5, far * side), (-2.4, far * side), (-2.4, q[0][1])]]); m, bb = p.pm(reg); lim = np.zeros((p.H, p.W), np.float32); lim[bb[1]:bb[3], bb[0]:bb[2]] = m; return lim


class Rig:
    """Слои одной фигуры: box — холст, hinge — сустав челюсти, up / lo — края губ от угла рта, low1..low2 — на каких углах горло перестаёт тянуться за челюстью."""
    def __init__(s, box, hinge, up, lo, low=(46, 135), top=(82, 168)):
        s.box, s.h, s.low, s.top = box, np.array(hinge, float), low, top; f = lambda q: (np.hypot(*(q - s.h).T), np.degrees(np.arctan2(*(q - s.h).T[::-1]))); (ru, tu), (rl, tl) = f(np.asarray(up)[2:]), f(np.asarray(lo)[2:]); i, j = np.argsort(ru), np.argsort(rl); s.bu, s.bl = (ru[i], tu[i]), (rl[j], tl[j])
    def bend(s, im, u, jaw=0.0, nod=0.0):
        """Кожа гнётся веером вокруг сустава: jaw — на сколько градусов поднята нижняя челюсть, nod — на сколько запрокинута голова. Горло сжимается, спина стоит."""
        if not jaw and not nod: return im
        H, W = im.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x = ((xx + .5) / u + s.box[0] - s.h[0]).astype(np.float32); y = ((yy + .5) / u + s.box[1] - s.h[1]).astype(np.float32); r = np.hypot(x, y); th = np.degrees(np.arctan2(y, x)); ts = np.linspace(-180, 180, 1441); lut = np.zeros((181, 1441), np.float32)
        for i, v in enumerate(np.linspace(0, 3, 181)):
            a, b = np.interp(v, *s.bu) + 1.5, np.interp(v, *s.bl) - 1.5; D = np.where(ts >= b, -jaw * (1 - ss(*s.low, ts)), np.where(ts <= a, -nod * (1 - ss(*s.top, -ts)), np.interp(ts, [a, b], [-nod, -jaw]))); lut[i] = np.interp(ts, ts + D, ts)
        g = np.radians(cv2.remap(lut, (th + 180) * 4, r * 60, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)); return cv2.remap(im, ((s.h[0] + r * np.cos(g) - s.box[0]) * u - .5).astype(np.float32), ((s.h[1] + r * np.sin(g) - s.box[1]) * u - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    def spin(s, im, u, deg, c=None, move=(0, 0)):
        """Поворот слоя целиком (против часовой) вокруг c и сдвиг."""
        if not deg and not any(move): return im
        x, y = (np.array(s.h if c is None else c) - s.box[:2]) * u - .5; M = cv2.getRotationMatrix2D((float(x), float(y)), deg, 1); M[:, 2] += np.array(move) * u; return cv2.warpAffine(im, M, im.shape[1::-1], flags=cv2.INTER_LINEAR)
    def stamp(s, f, im, u, c, R, a=1.0, turn=0.0, core=(0, 0), move=(0, 0)):
        """Слой → кадр f: центр круга c, радиус R (крупный слой сводится с усреднением). turn — вся фигура носом вниз (градусы) вокруг core, move — сдвиг в своих единицах."""
        k = R / u; g = math.radians(turn); A = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]]); o, q0 = np.array(s.box[:2], float), np.array(core, float); t = R * (A @ (o + .5 / u - q0) + q0 + np.array(move, float)) + np.array(c, float) - .5; M = cv2.invertAffineTransform(np.hstack([A * k, t[:, None]]).astype(np.float64)); src = cv2.GaussianBlur(im, (0, 0), .30 / k) if k < .8 else im
        q = cv2.warpAffine(src, M, f.shape[1::-1], flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); m = q[..., 3:] / 255 * a; f[:] = f * (1 - m) + q[..., :3] * a; return f


def cached(name, src, u, seed, draw, keys, keep=True):
    """Готовые слои (цвет умножен на прозрачность) лежат в out/cache, пока код рисунка src не менялся. draw(key, seed) → Pt."""
    from pathlib import Path; import hashlib
    here = Path(__file__).parent; h = hashlib.md5(b"".join(Path(q).read_bytes() for q in (__file__, src)) + f"{u} {seed}".encode()).hexdigest()[:10]; f = here / "out" / "cache" / f"{name}_{u}_{h}.npz"
    if keep and f.exists(): z = np.load(f); return {k: z[k].astype(np.float32) for k in keys}
    L = {}
    for k in keys: p = draw(k); L[k] = np.dstack([np.clip(p.c, 0, 255), p.a * 255])
    L = {k: np.clip(v + .5, 0, 255).astype(np.uint8) for k, v in L.items()}          # и в первый раз те же целые числа, что потом из кэша: иначе контур рыбы (преграда для шаров) чуть другой и симуляция не повторяется
    if keep: f.parent.mkdir(exist_ok=True); [g.unlink() for g in f.parent.glob(f"{name}_{u}_*.npz")]; np.savez(f, **L)
    return {k: v.astype(np.float32) for k, v in L.items()}
