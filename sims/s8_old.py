"""Сборник s2d08: 19 сцен из первых роликов (s2d01, lz01) в нынешнем стиле. Физика и рисунок сцен прежние, новые здесь: гладкие шары
без мордочек и без дрожи по целым пикселям, круг справа, наш шрифт и счётчик, без наездов камеры, без надписей поверх и без перемотки назад.
  python3 s8_old.py dry  [имена]           → out/s2d08/o_<имя>.json: события, счётчик по кадрам, когда всё решилось (без картинки)
  python3 s8_old.py look имя [с…]          → out/s2d08/o_<имя>_look.jpg
  python3 s8_old.py go   [имена]           → out/s2d08/o_<имя>.mp4 (почти без потерь, без звука), кадры от входа до выхода"""
import json, math, subprocess, sys
from functools import lru_cache
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFilter
import s3_base as B
from s3_base import FPS, H, HERE, W, WHITE, RED
import s2d as S, s2d_copy as Q, laser_ep as L, mech_a, mech_b

OUT = HERE / "out" / "s2d08"; DX = 275                                          # старый круг стоял посередине (960), нынешний справа (1235)
r_ = lambda *a: [[(t, RED if t != t.strip("*") else WHITE) for t in s.split("|")] for s in a]


def rows(*a):
    """«ONE *RED WORD* HERE» → куски строк с цветом."""
    out = []
    for s in a: out.append([(p, RED if k % 2 else WHITE) for k, p in enumerate(q.strip() for q in s.split("*")) if p])
    return out


# имя: (движок, правило, подпись счётчика, правило на экране)
SC = dict(star=("s", "s2star", "BALLS", rows("THE STAR SPLITS", "EVERY BALL *IN 2.*", "WILL THE LID", "*HOLD?*")), sponge=("s", "s2sponge", "DROPS", rows("EVERY DROP", "MAKES IT *BIGGER.*", "WILL IT FILL", "THE JAR?")),
          gates=("s", "s2gates", "BALLS", rows("EVERY GATE", "*MULTIPLIES* THEM.", "HOW MANY", "WILL LAND?")), strings=("s", "s2strings", "BALLS", rows("EVERY BOUNCE", "*TIGHTENS* IT.", "WILL ALL 10", "STRINGS SNAP?")),
          pebble=("s", "s2pebble", "PEBBLES", rows("SMALLER BALL,", "*THICKER* WALL.", "CAN IT CLOSE", "THE CIRCLE?")), train=("s", "s2train", "BALLS", rows("THE TRAIN TURNS", "1 BALL *INTO 3.*", "HOW MANY", "CAN IT PUSH?")),
          organ=("s", "s2organ", "BALLS", rows("THE BLUE PIPE", "*ADDS 2 BALLS.*", "HOW MANY CAN", "IT JUGGLE?")), funnel=("s", "s2funnel", "PIECES", rows("EVERY BOUNCE", "*CUTS* A CORNER.", "CAN THE CHIPS", "FILL THE CUP?")),
          sort=("l", "sort", "SORTED", rows("360 COLORS", "*OUT OF ORDER.*", "CAN IT MAKE", "A RAINBOW?")), maze=("l", "maze", "DEAD ENDS", rows("WATER", "*FINDS A WAY.*", "WILL IT FILL", "EVERY CORNER?")),
          domino=("l", "domino", "FALLEN", rows("700 DOMINOES.", "*1 TINY PUSH.*", "WILL IT REACH", "THE END?")), jaws=("s", "s2jaws", "BALLS", rows("EVERY CRUSH", "TURNS 1 *INTO 3.*", "WHEN WILL", "IT BURST?")),
          paint=("l", "paint", "PAINTED", rows("3 WET BALLS.", "*NO BRUSH.*", "CAN THEY PAINT", "IT ALL?")), merge=("l", "merge", "BIGGEST BALL", rows("SAME NUMBERS", "*MELT TOGETHER.*", "HOW BIG", "CAN IT GET?")),
          popcorn=("l", "popcorn", "POPPED", rows("200 KERNELS.", "*1 HOT POT.*", "WILL THEY", "ALL POP?")), balloons=("l", "balloons", "POPPED", rows("THEY GROW", "UNTIL THEY *POP.*", "HOW MANY", "WILL GO?")),
          blackhole=("l", "blackhole", "STARS LEFT", rows("3,000 STARS.", "*1 BLACK HOLE.*", "HOW LONG", "WILL THEY LAST?")), panes=("l", "panes", "TILES LEFT", rows("ONE MORE BALL", "*EVERY 3 SECONDS.*", "WILL ANY GLASS", "TILE SURVIVE?")),
          rocket=("l", "rocket", "FUEL", rows("300 FUEL BALLS.", "*1 ROCKET.*", "WILL IT", "TAKE OFF?")))


# ---------------- гладкие шары вместо прежних ----------------
@lru_cache(20000)
def ball(col, d4, fx, fy, glow=0.0):
    """Шар диаметром d4/4 со сдвигом (fx, fy) четвертей точки: тёмный кант, цвет, светлый бок, блик — как в новых сценах."""
    r = d4 / 8; pad = int(math.ceil(r * (1 + 1.2 * glow))) + 2; N = 2 * pad + 1; y, x = np.mgrid[0:N, 0:N] + .5; dx, dy = x - pad - .5 - fx / 4, y - pad - .5 - fy / 4; d = np.hypot(dx, dy); c = lambda q: np.clip(q + .5, 0, 1)[..., None]
    v = np.array(col, float) * (.45 + .55 * c(r * .90 - d)); v = v + (255 - v) * c(r * .56 - np.hypot(dx + .2 * r, dy + .24 * r)) * .38; v = v + (255 - v) * c(r * .17 - np.hypot(dx + .3 * r, dy + .36 * r)) * .85; a = c(r - d) * 255
    if glow: g = np.clip(1 - (d / r - 1) / (glow * 1.2), 0, 1)[..., None] ** 2 * 105 * (d >= r)[..., None]; v = np.where(a >= g, v, np.array(col, float)); a = np.maximum(a, g)
    return Image.fromarray(np.dstack([v, a]).clip(0, 255).astype(np.uint8), "RGBA"), pad


def put(im, col, d, x, y, glow=0.0):
    ix, iy = math.floor(x), math.floor(y); fx, fy = int((x - ix) * 4), int((y - iy) * 4); s, p = ball(tuple(int(v) for v in col), max(10, int(round(d * 4))), fx, fy, glow); X, Y = ix - p, iy - p
    if X >= W or Y >= H or X + s.width <= 0 or Y + s.height <= 0: return
    if X < 0 or Y < 0: s = s.crop((max(0, -X), max(0, -Y), s.width, s.height)); X, Y = max(0, X), max(0, Y)
    im.alpha_composite(s, (X, Y))


class Tok:                                                                      # то, что прежний код держит как «картинку шара»
    def __init__(s, col, dd, glow): s.col, s.dd, s.glow, s.size = col, dd, glow, (int(dd), int(dd))


old_blit = L.blit
def gloss(col, dd, glow=0.0): return Tok(col, max(3, dd), glow)
def blit(im, spr, x, y): put(im, spr.col, spr.dd, x, y, spr.glow) if isinstance(spr, Tok) else old_blit(im, spr, x, y)


def draw_balls(im, p, r, ci, hist=None, wk=0, streak=None):
    d = ImageDraw.Draw(im, "RGBA"); P = S.PAL
    if streak is not None:
        for (x, y), rr, c, (vx, vy) in zip(p, r, ci, streak):
            if -60 < x < W + 60 and -60 < y < H + 60: d.line((x - vx * .012, y - vy * .012, x, y), fill=P[c % len(P)] + (120,), width=max(2, int(1.5 * rr)))
    elif hist:
        for k, (hp, al) in enumerate(zip(hist[::-1], (.42, .26, .15, .07))):
            m = min(len(hp), len(p)); mv = np.linalg.norm(p[:m] - hp[:m], axis=1) > r[:m] * .6 * (k + 1)
            for i in np.where(mv)[0]: x, y = hp[i]; q = r[i] * .92; d.ellipse((x - q, y - q, x + q, y + q), fill=P[int(ci[i]) % len(P)] + (int(255 * al),))
    for (x, y), rr, c in zip(p, r, ci):
        if -40 < x < W + 40 and -40 < y < H + 40: put(im, P[int(c) % len(P)], 2 * rr, x, y)


for m in (L, mech_a, mech_b): m.gloss, m.blit, m.stamp = gloss, blit, (lambda *a, **k: None)
S.draw_balls = draw_balls; S.draw_hud = Q.S.draw_hud = lambda *a, **k: None
S.sprite = lambda ci, dd, wk=0: ball(tuple(int(v + (255 - v) * wk / 8) for v in S.PAL[int(ci) % len(S.PAL)]), int(dd * 4), 0, 0)[0]


@njit(cache=True)
def turn(a, M):
    """Поворот цвета по тону, яркость прежняя."""
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            r, g, b = a[y, x, 0], a[y, x, 1], a[y, x, 2]
            if r + g + b > 1:
                for c in range(3): v = M[c, 0] * r + M[c, 1] * g + M[c, 2] * b; a[y, x, c] = 0. if v < 0 else 255. if v > 255 else v


@lru_cache(None)
def wheel(deg):
    F = np.array([[.2126, .7152, .0722], [-.1146, -.3854, .5], [.5, -.4542, -.0458]]); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return (np.linalg.inv(F) @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]]) @ F).astype(np.float32)


@njit(cache=True)
def rays(T, X0, Y0, X1, Y1, C, w):
    """След каждого шара за кадр: отрезок с гладким краем, ярче прежнего не бывает (max)."""
    for i in range(len(X0)):
        ax, ay, bx, by = X0[i], Y0[i], X1[i], Y1[i]; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy + 1e-9
        for y in range(max(0, int(min(ay, by) - w - 1)), min(T.shape[0], int(max(ay, by) + w + 2))):
            for x in range(max(0, int(min(ax, bx) - w - 1)), min(T.shape[1], int(max(ax, bx) + w + 2))):
                k = ((x + .5 - ax) * dx + (y + .5 - ay) * dy) / L2; k = 0. if k < 0 else 1. if k > 1 else k; q = math.hypot(x + .5 - ax - k * dx, y + .5 - ay - k * dy); a = w + .5 - q
                if a <= 0: continue
                a = 1. if a > 1 else a
                for c in range(3): T[y, x, c] = max(T[y, x, c], C[i, c] * a)


class StarArt:
    """Рисунок «звезды» заново: гладкие лучи, мелкие яркие шары, чаша, крышка с трещинами и звезда в фокусе."""
    def __init__(s, q):
        s.T = np.zeros((H, W, 3), np.float32); s.F = q.F + [DX, 0]; im = Image.new("RGB", (2 * W, 2 * H)); d = ImageDraw.Draw(im); xs = np.linspace(-q.hw, q.hw, 200); cx = B.CX
        P = [(cx - q.hw, q.y0 - 10)] + [(cx + x, q.yv - q.a * x * x) for x in xs] + [(cx + q.hw, q.y0 - 10)]; d.line([(2 * x, 2 * y) for x, y in P], fill=(235, 235, 245), width=10, joint="curve"); s.cup = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)
        g = Image.fromarray(s.cup.astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)); s.cup = np.maximum(s.cup, np.asarray(g, np.float32) * (.55, .45, 1.)).astype(np.float32); y, x = np.mgrid[0:H, 0:W]; dd = np.hypot(x - s.F[0], y - s.F[1]); th = np.arctan2(y - s.F[1], x - s.F[0])
        rr = 13 * (.72 + .28 * np.cos(5 * (th + np.pi / 2))); s.star = np.clip(rr - dd + .5, 0, 1)[..., None] * np.array((255, 222, 80.)); s.halo = (np.exp(-(dd / 26) ** 2) + .55 * np.exp(-(np.abs(y - s.F[1]) / 2.2 + np.abs(x - s.F[0]) / 60)) + .55 * np.exp(-(np.abs(x - s.F[0]) / 2.2 + np.abs(y - s.F[1]) / 60)))[..., None] * np.array((255, 214, 70.))
    def __call__(s, q, t):
        n = len(q.p); pv = q.prev if len(q.prev) == n else q.p; X = q.p[:, 0] + DX; h = ((q.p[:, 0] - (B.CX - DX - q.hw)) / q.hw) % 1. * .92; col = B.hue_rgb(h).astype(np.float64); s.T *= .986; far = np.hypot(*(q.p - pv).T) < 60
        rays(s.T, pv[far, 0] + DX, pv[far, 1], X[far], q.p[far, 1], col[far], 1.0); q.prev = q.p.copy(); o = np.maximum(s.T, s.cup); r = np.full(n, 4.6 if n <= 512 else 3.4 if n <= 4096 else 2.7); c = (col * .55 + 255 * .45).astype(np.float32); B.splat(o, X, q.p[:, 1], r, c)
        im = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA"); x0, x1, y0 = B.CX - q.hw, B.CX + q.hw, q.y0
        if q.broken is None:
            for y in (y0 - 3, y0 - 10): d.line((x0, y, x1, y), fill=(235, 235, 245, 255), width=4)
            if not hasattr(s, "cr"):
                g = np.random.default_rng(3); s.cr = []
                for _ in range(48):
                    x = g.uniform(x0 + 10, x1 - 10); P = [(x, y0 - 6.5)]
                    for _k in range(g.integers(3, 7)): x += g.uniform(-26, 26); P.append((x, y0 - 6.5 + g.uniform(-4, 4)))
                    s.cr.append(P)
            for P in s.cr[: int(len(s.cr) * max(0., math.log2(max(1, n)) - 4) / 10)]: d.line(P, fill=(255, 90, 96, 230), width=2)
        else:
            k = t - q.broken
            for j in range(6): sg = -1 if j < 3 else 1; L_ = q.hw / 3; a, b = B.CX + (j - 2.5) * L_ + sg * 170 * k, y0 - 6 - (420 - 70 * (j % 3)) * k + 700 * k * k; g = sg * (1.5 + .4 * j) * k; d.line((a - L_ / 2 * math.cos(g), b - L_ / 2 * math.sin(g), a + L_ / 2 * math.cos(g), b + L_ / 2 * math.sin(g)), fill=(235, 235, 245, 255), width=6)
        fl = max(0., 1 - (t - q.flash) / .25); return np.maximum(np.asarray(im, np.float32), np.maximum(s.star, s.halo * (.35 + .65 * fl))).astype(np.float32)


WIN = dict(star=(20.4, 40.5), sponge=(1.0, 20.6), gates=(0.0, 10.7), strings=(5.5, 24.9), pebble=(6.0, 25.9), train=(9.8, 29.9), organ=(13.3, 33.4), funnel=(0.0, 18.6), sort=(3.6, 23.7), maze=(.8, 20.9), domino=(.5, 17.0),
           jaws=(1.2, 21.3), paint=(0.0, 17.9), merge=(6.4, 27.3), popcorn=(0.0, 19.2), balloons=(4.9, 25.0), blackhole=(3.2, 23.0), panes=(3.0, 23.4), rocket=(.6, 19.2))      # с какой по какую секунду сцена идёт в сборник: обрезан только разгон, финал целый
# девять сцен s2d01 сделаны когда-то по чужому образцу (докстринги s2d_copy.py): цвета здесь свои — весь рисунок повёрнут по тону; надпись, счётчик, место на экране и звук тоже свои
HUE = dict(star=60, sponge=120, gates=120, strings=240, pebble=240, train=240, organ=180, funnel=300, jaws=100)
RATE = dict(paint=1.4)                                                          # шары бегут быстрее: последние проценты не тянутся


def fix(name, q):
    """Исход у каждой сцены должен случиться до конца куска: правлю только силу и сроки, физика прежняя."""
    if name == "panes": q.next_add = 3.0
    if name == "popcorn": q.tpop = np.interp(q.tpop, (q.tpop.min(), np.quantile(q.tpop, .5), q.tpop.max()), (.9, 8.5, 18.2)); q.dur = 60
    if name in ("panes", "merge"): q.dur = 60
    if name == "rocket": o = q.b.add; q.b.add = lambda p, v, r, c: o(p, v, 13.4, c)      # 300 шаров правда заполняют бак: при 100 % он полон, а не до половины
    if name == "pebble":                                                        # круг закрывается до конца: последняя дырка зарастает за 0,4 с, шарик остаётся в ней пробкой
        from s2d_copy import pebble_sprite
        old, shut = q.frame, []
        def frame(t):
            if q.done is None and t > 1 and q.free < .005: q.done, q.end, q.TAU = t, t + 1.6, .095
            if q.done is not None: q.tgt[:] = 0
            old(t)
            if q.done is not None and not shut and q.rho.max() < 8:
                shut.append(t); q.rho[:] = 0; q.ev("chime"); d = max(5, int(round(2 * q.r))); q.layer.alpha_composite(pebble_sprite(int(round(q.hue_t(t) * 64)) % 64, d, .55, 1.0, True), (int(q.b[0] - d / 2), int(q.b[1] - d / 2)))
        q.frame = frame
    if name == "balloons":                                                      # на 23-й секунде новых шаров больше нет: лопаются все до последнего
        old, sp = q.step, q.spawn; q.spawn = lambda: sp() if q.t < 23.0 or len(q.b.p) < 1 and q.t < 1 else setattr(q, "dur", 60)
        def step(dt):
            if len(q.b.p): old(dt)
            if q.t > 23.0 and len(q.b.p): q.b.r += 34 * dt
        q.step = step
    return q


@lru_cache(64)
def digit(n, size): return B.text(str(n), B.F2, size, (255, 255, 255), 12)


class Old:
    """Прежняя сцена: шаг за шагом, в кадр идёт только картинка симуляции."""
    def __init__(s, name):
        s.name, (s.kind, key, s.label, s.rows) = name, SC[name]; s.sim = fix(name, (S.SIMS if s.kind == "s" else L.REG)[key](1)); s.fi = 0; s.art = StarArt(s.sim) if name == "star" else None; s.hist = []; s.base = Image.new("RGBA", (W, H), (0, 0, 0, 255))

    def step(s):
        q, t = s.sim, s.fi / FPS; q.t = t if s.kind == "l" else getattr(q, "t", 0)
        if s.kind == "s":
            for _ in range(S.SUB): q.step(1 / FPS / S.SUB)
            q.frame(t)
            if s.fi % 2 == 0 and hasattr(q, "w"): s.hist = (s.hist + [q.w.p.copy()])[-4:]
        else:
            k = RATE.get(s.name, 1.0); q.t = t * k
            for _ in range(q.sub): q.step(k / FPS / q.sub); q.t += k / FPS / q.sub
            q.t = t * k; q.frame(t * k)
        s.t = t; s.fi += 1; e = (q.end if q.end is not None else (getattr(q, "dur", 1e9) if s.kind == "l" else 1e9)) / RATE.get(s.name, 1.0); return t < min(e, 75)

    def picture(s):
        o = s.plain()
        if s.name in HUE: turn(o, wheel(HUE[s.name]))
        if s.name == "rocket" and s.sim.launch is not None:                     # отсчёт 3-2-1 на баке: цифра приходит ровно со своим щелчком в звуке
            for q, dt in ((3, 2.34), (2, 1.56), (1, .78)):
                u = s.t - (s.sim.launch - dt)
                if 0 <= u < .78: g = digit(q, round(300 * (1 + .25 * max(0, 1 - u / .13)) / 6) * 6); B.over(o, g * np.float32(min(1, (.78 - u) / .16)), 1235 - g.shape[1] // 2, 625 - g.shape[0] // 2)
        return o

    def plain(s):
        if s.art: return s.art(s.sim, s.t)
        if s.name == "strings": s.sim.w.col[:] = np.arange(len(s.sim.w.col)) * 7 % len(S.PAL)      # были белые, теперь разноцветные
        im = s.base.copy(); im._blend = True; d = ImageDraw.Draw(im, "RGBA"); q = s.sim
        q.draw(im, d, s.t, s.hist) if s.kind == "s" else q.draw(im, d, s.t * RATE.get(s.name, 1.0)); a = np.asarray(im.convert("RGB"), np.float32); o = np.zeros_like(a); o[:, DX:] = a[:, :W - DX]
        if s.name in ("funnel", "organ"): o[:, 1235 + 480:] = 0 if s.name == "funnel" else o[:, 1235 + 480:]      # прежние подписи справа
        return o

    def value(s): v = s.sim.value(); return v if isinstance(v, str) else 2 ** int(v) if s.name == "merge" else int(v)      # у «слияния» на шарах 2, 4 … 512: счётчик показывает то же число
    def events(s): k = RATE.get(s.name, 1.0); return [(float(e[0]) / k, *[float(x) if isinstance(x, (int, float, np.floating, np.integer)) else x for x in e[1:]]) for e in (s.sim.events() if s.kind == "s" else s.sim.ev)]


def dry(name):
    s = Old(name); V = []
    while True:
        go = s.step(); V.append(s.value())
        if not go: break
    q = s.sim; done = next((getattr(q, k) for k in ("t_burst", "broken", "t_done", "launch", "t_full") if getattr(q, k, None) is not None), None)
    json.dump(dict(sec=s.fi / FPS, done=None if done is None else float(done), end=None if q.end is None else float(q.end), value=V, ev=s.events()), open(OUT / f"o_{name}.json", "w"))
    from collections import Counter
    return name, round(s.fi / FPS, 2), done, V[-1], {k: V[min(len(V) - 1, int(k * FPS))] for k in (0, 3, 6, 10, 15, 20, 30, 40) if k * FPS < len(V)}, dict(Counter(e[1] for e in s.events()))


class Head(B.Hud):
    """Правило и счётчик, номер ставит сборка."""
    def __init__(s, label, rws):
        for size in (62, 60, 58, 56, 54, 52):
            try: super().__init__(" ", rws, label, size=size, dig=B.MID); break
            except AssertionError: continue
        s.bg[:, :] = np.where((s.bg == np.array(RED, np.float32)).all(-1)[..., None] & (np.arange(W)[None, :, None] < 160) & (np.arange(H)[:, None, None] < s.top + 60), 0, s.bg)
    def rows(s, no, rule, label, size): s.top = 540 - (len(rule) * int(size * 1.18) + 204 + s.dig) // 2; super().rows(no, rule, label, size)
    @staticmethod
    @lru_cache(4000)
    def pic(t): return B.text(t, B.F2, B.MID, B.YELLOW)
    def on(s, f, v): np.maximum(f, s.bg, out=f); B.over(f, s.pic(v if isinstance(v, str) else f"{v:,}"), s.x, int(s.cy)); return f


def go(name):
    """Кадры от входа до выхода → почти без потерь; рядом события и счётчик."""
    s = Old(name); h = Head(s.label, s.rows); a, b = WIN[name]; V = []; warm = 5.0 if name == "star" else 0.0; out = OUT / f"o_{name}.mp4"
    e = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-threads", "2", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", str(out)], stdin=subprocess.PIPE)
    while True:
        go_ = s.step(); V.append(s.value())
        if s.t >= a - 1e-6: e.stdin.write(np.clip(h.on(s.picture(), s.value()) + .5, 0, 255).astype(np.uint8).tobytes())
        elif s.t >= a - warm and s.art: s.picture()
        if not go_ or s.t >= b - 1 / FPS - 1e-6: break
    e.stdin.close(); assert e.wait() == 0; q = s.sim
    json.dump(dict(a=a, b=s.t + 1 / FPS, value=V, ev=s.events()), open(OUT / f"o_{name}.json", "w")); return name, round(s.t + 1 / FPS - a, 2), V[-1]


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); cmd, a = sys.argv[1], sys.argv[2:]
    if cmd in ("dry", "go"):
        from multiprocessing import Pool
        with Pool(4) as p:
            for r in p.imap_unordered(dict(dry=dry, go=go)[cmd], a or list(SC), chunksize=1): print(*r, sep=" | ", flush=True)
