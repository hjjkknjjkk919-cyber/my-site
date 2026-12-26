"""Подписка и лайк внутри «Акулы» (приказы пользователя 26.12.2026: «кнопки подпишись и лайк поставь … где то в каждую 5 механику»; «не так навязчиво и в тему вписать»; «прыгающий шарик оставляй только меньше его сделай соответственно как и кнопки»).
Механики 2, 4, 10, 15 (приказ «добавь еще две на 2 и 4 чуть на 5 убери»): мелкая строка под счётчиком, нарисованная как сама механика; маленький шарик прилетает слева, нажимает SUBSCRIBE, потом лайк и падает за край. Своего звука нет: каждое нажатие попадает в настоящую ноту или удар сцены.
  2  — белые овал и круг; каждый удар добавляет внутрь кольцо, как в сцене;
  4  — белые рамки; удар заливает прямоугольник краской от места касания, а квадрат с лайком делится на 4 в тот же миг, что и большой;
  5  — овал и круг из тонких орбит, шарик со шлейфом; нажатие пускает по орбите огонёк (снята, рисунок остался: вернуть — вписать 5: 6015 в START);
  10 — неоновые рамки с проёмом, малый шестиугольник повторяет поворот большого; нажатие закрывает проём;
  15 — дощечка с клавишами S-U-B-S-C-R-I-B-E и лайк: стальной шарик пробегает по ним прыжками, по букве на каждую ноту сцены.
python3 s3_cta.py look v4.mp4 → лист out/s2d03/cta_look.jpg;   python3 s3_cta.py put v4.mp4 v5.mp4 → пересжаты только три куска по 250 кадров, остальное копируется байт в байт"""
import json, math, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import s3_base as B
from s3_base import F1, FPS, OUT
from shark_dark import sm

K, LEN, GOP = 4, 240, 250; X0, Y0, BW, BH = 0, 860, 700, 220; WHITE = (255, 255, 255); START = {2: 1727, 4: 4015, 10: 14574, 15: 22040}       # окно на кадре; первый кадр каждой вставки — опорный кадр сжатого ролика
THUMB = sm([(36, 53), (46, 37), (51, 21), (52, 10), (60, 6), (67, 12), (68, 24), (63, 40), (85, 40), (92, 46), (89, 53), (92, 60), (86, 66), (88, 73), (81, 78), (81, 86), (73, 91), (50, 92), (36, 86)], 7, True)
rgb = lambda h: tuple(int(v) for v in B.hue_rgb(np.array([h % 1]))[0]); mix = lambda a, b, t: tuple(int(p + (q - p) * t) for p, q in zip(a, b)); fade = lambda u: max(0.0, min(1.0, u / .5, (LEN / FPS - u) / .5)); ease = lambda x: x * x * (3 - 2 * x)
P = lambda q: [((x - X0) * K, (y - Y0) * K) for x, y in q]
master = lambda k, a: (OUT / "full_master.mp4", a)       # где лежит несжатая картинка кадра a: файл и номер кадра в нём (s6_cta.py подставляет файлы своих сцен)
EXTRA = ()                                              # чем ещё был сжат ролик: без тех же настроек заголовки потока не совпадут


@lru_cache(None)
def word(t, size): f = ImageFont.truetype(str(F1), int(size * K)); b = f.getbbox(t); m = Image.new("L", (b[2] - b[0] + 8, b[3] - b[1] + 8), 0); ImageDraw.Draw(m).text((4 - b[0], 4 - b[1]), t, font=f, fill=255); return m


def text(im, t, size, x, y, a=1.0, col=WHITE, rot=0.0):
    m = word(t, size); m = m.rotate(rot, Image.BICUBIC, expand=True) if rot else m; m = m if a >= 1 else m.point(lambda v: int(v * a)); im.paste(Image.new("RGBA", m.size, (*col, 255)), (round((x - X0) * K - m.width / 2), round((y - Y0) * K - m.height / 2)), m)


def thumb(im, x, y, z, col=WHITE, rot=0.0, edge=None):
    c, s = math.cos(rot), math.sin(rot); tr = lambda q: P([(x + ((u - 51) * c - (v - 50) * s) * z, y + ((u - 51) * s + (v - 50) * c) * z) for u, v in q]); d = ImageDraw.Draw(im); A = [tr(THUMB), tr(sm([(10, 50), (27, 50), (27, 91), (10, 91)], 2, True))]
    if edge: [d.line([*q, *q[:2]], fill=edge, width=round(3.6 * K), joint="curve") for q in A]
    [d.polygon(q, fill=col) for q in A]


def dot(d, x, y, r, c): d.ellipse(((x - r - X0) * K, (y - r - Y0) * K, (x + r - X0) * K, (y + r - Y0) * K), fill=c)


def bead(d, x, y, r, c):
    dot(d, x, y, r, mix(c, (0, 0, 0), .42)); dot(d, x, y, r * .86, c); dot(d, x - r * .22, y - r * .26, r * .42, mix(c, WHITE, .55)); dot(d, x - r * .26, y - r * .32, r * .18, WHITE)


def pill(cx, cy, hw, hh, s):
    """Точка на овале: доля пути s от верха по часовой стрелке."""
    st, ar = 2 * (hw - hh), math.pi * hh; p = (s % 1) * 2 * (st + ar)
    for ln, f in ((st / 2, lambda q: (cx + q, cy - hh)), (ar, lambda q: (cx + st / 2 + hh * math.sin(q / hh), cy - hh * math.cos(q / hh))), (st, lambda q: (cx + st / 2 - q, cy + hh)), (ar, lambda q: (cx - st / 2 - hh * math.sin(q / hh), cy + hh * math.cos(q / hh))), (st / 2, lambda q: (cx - st / 2 + q, cy - hh))):
        if p <= ln: return f(p)
        p -= ln
    return cx, cy - hh


@lru_cache(None)
def data(k): z = np.load(OUT / f"s{k:02d}.npz"); return {q: z[q] for q in z.files}


@lru_cache(None)
def t0(k): return (START[k] - sum(q["frames"] for q in json.loads((OUT / "full.json").read_text())[: k - 1])) / FPS       # время сцены в первом кадре вставки


@lru_cache(None)
def path(k):
    """Удары шарика по кнопкам: когда (настоящие ноты и удары сцены), где, тяготение, скорость прилёта и отлёта, радиус."""
    z = data(k); near = lambda a, v: float(a[np.argmin(np.abs(a - v))])
    if k == 2: n = z["bt"] - t0(k); T, X, g, vi, vo, r = (near(n, 1.61), near(n, 2.25)), (188, 353), 1000, 325, 270, 10.0; Y = [YB[2] - 29.5 - r] * 2
    if k == 4: e = z["ev"]; n = e[e[:, 1] == 0, 0] - t0(k); q = e[e[:, 1] == 2, 0] - t0(k); T, X, g, vi, vo, r = (near(n, 1.10), near(q, 1.80)), (188, 353), 850, 300, 250, 10.0; Y = [YB[4] - 29.5 - r] * 2
    if k == 5: n = z["tm"][:, 0] - t0(k); T, X, g, vi, vo, r = (near(n, 1.18), near(n, 1.68)), (188, 353), 1300, 330, 260, 10.0; Y = [YB[5] - 29 - r] * 2
    if k == 10:
        e = z["ev"]; h = e[(e[:, 1] == 1) & (e[:, 4] > .7), 0] - t0(k); o = e[e[:, 1] == 0, 0] - t0(k); T, X, g, vi, vo, r = (near(h, .90), near(o, 1.49)), (200, 377), 1200, 360, 300, 9.0
        a = float(z["a"][round((t0(k) + T[1]) * FPS)]); f = (-math.pi / 2 - a) % (math.pi / 3) - math.pi / 6; Y = [YB[10] - 30.7 - r, YB[10] - 34 * math.cos(math.pi / 6) / math.cos(f) - 2.7 - r]       # верх повёрнутого шестиугольника
    if k == 15: n = z["lit"][:, 0] - t0(k); T = tuple(float(v) for v in n[n > .6][:10]); X, g, vi, vo, r = (79, 422), 5000, 500, 380, 9.0; Y = None
    vx = (X[1] - X[0]) / (T[-1] - T[0]); X = [X[0] + vx * (t - T[0]) for t in T]; Y = Y or [top15(x) - r for x in X]; return T, X, Y, g, vi, vo, r, vx


def ball_at(k, u):
    """Центр шарика: от удара к удару обычный полёт — одна горизонтальная скорость и одно тяготение."""
    T, X, Y, g, vi, vo, r, vx = path(k); x = X[0] + vx * (u - T[0])
    if u < T[0]: w = T[0] - u; return x, Y[0] - vi * w + g * w * w / 2
    j = int(np.searchsorted(T, u, "right")) - 1; w = u - T[j]; v = vo if j == len(T) - 1 else (Y[j] - Y[j + 1] + g * (T[j + 1] - T[j]) ** 2 / 2) / (T[j + 1] - T[j]); return x, Y[j] - v * w + g * w * w / 2


hit = lambda w, q=.18: math.exp(-w / q) if w >= 0 else 0.0; dip = lambda w, a=8.0: a * math.exp(-w / .10) * math.sin(2 * math.pi * w / .26) if w > 0 else 0.0       # вспышка и упругий прогиб нажатой кнопки
canvas = lambda: Image.new("RGBA", (BW * K, BH * K), (0, 0, 0, 0)); YB = {2: 985.0, 4: 985.0, 5: 1002.0, 10: 985.0}; SL = .055; top15 = lambda x: 952 + (x - 66) * SL


def like(im, x, y, z, w, col=WHITE, rot=0.0, b=.5, edge=None): thumb(im, x, y, z * (1 + dip(w, b)), col, rot - dip(w, .55), edge)


def rings(u, i):
    """Один удар — одно кольцо внутрь, толщиной с кольцо сцены."""
    im = canvas(); d = ImageDraw.Draw(im); T = path(2)[0]
    for (cx, hw, hh), h, t in (((188, 122, 28), .92, T[0]), ((353, 28, 28), .975, T[1])):
        w = u - t; on, e, y, c = w >= 0, hit(w), YB[2] + dip(w), rgb(h); o = lambda q: P([pill(cx, y, hw - q, hh - q, k / 160) for k in range(161)])
        if on:
            b = 7.0 * ease(min(1, w / .12)); d.polygon(o(0), fill=(*mix(c, WHITE, .75 * e), 255)); d.polygon(o(b), fill=(0, 0, 0, 255)); d.polygon(o(b), fill=(*mix((0, 0, 0), c, .16 + .25 * e), 255))
        d.line(o(0), fill=(*((255,) * 3 if on else (170,) * 3), 255), width=round(2.2 * K), joint="curve"); text(im, "SUBSCRIBE", 33, cx, y + 1.5, 1.0 if on else .72) if hw > hh else like(im, cx, y, .30, w, WHITE if on else (184, 184, 184))
    return im


def squares(u, i):
    """Прямоугольник заливает краска от места касания; квадрат делится на 4 вместе с большим."""
    im = canvas(); T = path(4)[0]; pink, dark = [tuple(int(v * .72) for v in rgb(B.HUES[9])), (12, 10, 18)]
    for (cx, hw), t in ((188, 122), T[0]), ((353, 28), T[1]):
        w = u - t; on, e, y = w >= 0, hit(w), YB[4] + dip(w); q = lambda x0, y0, x1, y1: P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); box = q(cx - hw, y - 28, cx + hw, y + 28); d = ImageDraw.Draw(im); d.polygon(box, fill=(*dark, 255))
        if on and hw > 28:                                                                     # краска
            m = Image.new("L", im.size, 0); dot(ImageDraw.Draw(m), cx, y - 28, 8 + 135 * ease(min(1, w / .30)), 255); f = Image.new("L", im.size, 0); ImageDraw.Draw(f).polygon(box, fill=255); im.paste(Image.new("RGBA", im.size, (*mix(pink, WHITE, .5 * e), 255)), (0, 0), ImageChops.multiply(m, f)); d = ImageDraw.Draw(im)
        if on and hw == 28:                                                                    # четыре квадрата, цвета сцены
            g = 1.6 * ease(min(1, w / .15)); [d.polygon(q(cx + a * 14 - 14 + g * (a > 0), y + b * 14 - 14 + g * (b > 0), cx + a * 14 + 14 - g * (a < 0), y + b * 14 + 14 - g * (b < 0)), fill=(*mix(tuple(int(v * .88) for v in rgb(B.HUES[n])), WHITE, .7 * e), 255)) for a, b, n in ((-1, -1, 9), (1, -1, 2), (-1, 1, 6), (1, 1, 9))]
        d.line([*box, box[0], box[1]], fill=(*((255,) * 3 if on else (170,) * 3), 255), width=round(2.4 * K), joint="curve")
        if hw > 28: text(im, "SUBSCRIBE", 35, cx, y + 1.5, 1.0 if on else .72)
        else: like(im, cx, y, .32, w, WHITE if on else (184, 184, 184), edge=(26, 10, 22) if on else None)
    return im


def orbits(u, i):
    im = canvas(); d = ImageDraw.Draw(im); T = path(5)[0]
    for (cx, hw, hh), h, t in (((188, 122, 28), .53, T[0]), ((353, 28, 28), .77, T[1])):
        w = u - t; on, e, y, c = w >= 0, hit(w), YB[5] + dip(w), rgb(h); per = 4 * (hw - hh) + 2 * math.pi * hh; o = P([pill(cx, y, hw, hh, k / 160) for k in range(161)])
        if on: d.polygon(o, fill=(*c, int(40 + 70 * e)))
        d.line(o, fill=(*mix(mix((0, 0, 0), c, .95 if on else .55), WHITE, .5 * e), 255), width=round((2.4 + 1.6 * e if on else 1.9) * K), joint="curve")
        if on and w < .8:                                                                      # огонёк по орбите: один оборот от места удара
            s = 1 - (1 - w / .8) ** 2; tail = min(s, 1 - s, .22)
            for j in range(20): a, b, q = s - tail * (1 - j / 20), s - tail * (1 - (j + 1) / 20), (j + 1) / 20; d.line(P([pill(cx, y, hw, hh, a), pill(cx, y, hw, hh, b)]), fill=(*mix(c, WHITE, .6 * q), 255), width=round((2.4 + 3.4 * q * min(1, tail / .1)) * K))
        text(im, "SUBSCRIBE", 35, cx, y + 1.5, 1.0 if on else .72) if hw > hh else like(im, cx, y, .33, w, WHITE if on else (184, 184, 184))
    return im


def neon(u, i):
    """Цвет, вспышка и поворот — из самой сцены."""
    z = data(10); t = i / FPS; esc = z["ev"][z["ev"][:, 1] == 0, 0]; k = np.searchsorted(esc, t, "right"); e0 = math.exp(-(t - esc[k - 1]) / .15) if k else 0.0; base = rgb(.70 + .45 * min(1, t / float(z["done"]))); T = path(10)[0]; w = [u - v for v in T]; y = [YB[10] + dip(v) for v in w]; e = [max(.45 * e0, .8 * hit(v)) for v in w]; gap = [1 - ease(min(1, max(0, v / .25))) for v in w]
    q = np.array([(200, -28), (304, -28), (332, 0), (304, 28), (96, 28), (68, 0), (96, -28), (200, -28)], float) + (0, y[0]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; g = u * 70 + 60; at = lambda s: (float(np.interp(s % L[-1], L, q[:, 0])), float(np.interp(s % L[-1], L, q[:, 1]))); S = [[at(v) for v in np.linspace(g + 17 * gap[0], g + L[-1] - 17 * gap[0], 260)]]       # проём медленно едет по рамке
    a = float(z["a"][i]); p = [(377 + 34 * math.cos(a + n * math.pi / 3), y[1] + 34 * math.sin(a + n * math.pi / 3)) for n in range(7)]; m = .5 - .2 * gap[1]; to = lambda b, c: (p[b][0] + (p[c][0] - p[b][0]) * m, p[b][1] + (p[c][1] - p[b][1]) * m); S.append([to(0, 1), *p[1:6], to(0, 5)] if gap[1] > 0 else p)       # уменьшенный шестиугольник сцены, проём там же
    im = canvas()
    for s, v, e_ in zip(S, w, e):
        c = mix(base, WHITE, e_ * .6); gl = Image.new("L", (BW, BH), 0); ImageDraw.Draw(gl).line([(x - X0, y_ - Y0) for x, y_ in s], fill=255, width=9, joint="curve"); gl = gl.filter(ImageFilter.GaussianBlur(6)).resize(im.size, Image.BILINEAR).point(lambda q_: int(q_ * (.38 + .3 * e_)))
        if v >= 0: f = Image.new("L", im.size, 0); ImageDraw.Draw(f).polygon(P(s), fill=int(40 + 70 * hit(v))); gl = ImageChops.lighter(gl, f)
        im = Image.alpha_composite(im, Image.merge("RGBA", (*(Image.new("L", im.size, n) for n in c), gl))); d = ImageDraw.Draw(im)
        for h, col in ((5.4, c), (2.0, mix(c, WHITE, .62))): d.line(P(s), fill=(*col, 255), width=round(h * K), joint="curve"); [dot(d, *s[n], h / 2, (*col, 255)) for n in (0, -1)]
    text(im, "SUBSCRIBE", 34, 200, y[0] + 1.5, 1.0 if w[0] >= 0 else .72); like(im, 377, y[1], .32, w[1], WHITE if w[1] >= 0 else (184, 184, 184)); return im


KEY = [(66 + 37 * j, 37) for j in range(9)] + [(66 + 37 * 9 + 9, 44)]; HUE = np.interp(np.arange(10) / 9, np.linspace(0, 1, 9), [-.02, .05, .11, .17, .33, .47, .58, .68, .77])


def keys(u, i):
    """Букву зажигает удар шарика, а удары стоят на настоящих нотах сцены; наклон дощечки — как у ската."""
    T = path(15)[0]; im = canvas(); d = ImageDraw.Draw(im); box = lambda a, b, u0, u1: P([(a, top15(a) + u0), (b, top15(b) + u0), (b, top15(b) + u1), (a, top15(a) + u1)]); x1 = sum(KEY[-1]); d.polygon(box(63, x1 + 3, 34, 48), fill=(206, 142, 78, 255)); d.polygon(box(63, x1 + 3, 34, 37), fill=(250, 200, 132, 255))
    for j, (x, w) in enumerate(KEY):
        v = u - T[j]; on, hot, s = v >= 0, hit(v, .22), max(0.0, dip(v, 5)); c = rgb(HUE[j]); c = mix(c, WHITE, .5 * hot) if on else mix((26, 20, 34), c, .30); d.polygon(box(x + 1.5, x + w - 1.5, s, 34), fill=(*c, 255)); d.polygon(box(x + 1.5, x + w - 1.5, s, 7 + s), fill=(*mix(c, WHITE, .38 if on else .12), 255)); m = x + w / 2; ink = WHITE if on else (150, 142, 164)
        text(im, "SUBSCRIBE"[j], 25, m, top15(m) + 21 + s / 2, 1.0, ink, -math.degrees(math.atan(SL))) if j < 9 else like(im, m, top15(m) + 20 + s / 2, .27, v, ink, math.atan(SL), .12)
    return im


THEME = {k: f for k, f in {2: rings, 4: squares, 5: orbits, 10: neon, 15: keys}.items() if k in START}; SKIN = {2: rgb(.965), 4: mix(rgb(.95), WHITE, .62), 5: rgb(.93), 10: rgb(.36), 15: (196, 200, 210)}


def ball(k, u):
    x, y = ball_at(k, u); r = path(k)[6]
    if not (-r - 40 < x < BW + r and Y0 - r < y < Y0 + BH + r): return None
    im = canvas(); d = ImageDraw.Draw(im); c = SKIN[k]
    if k in (2, 5): q = [ball_at(k, u - .13 * j / 18) for j in range(19)]; [d.line(P([q[j], q[j - 1]]), fill=(*c, int(200 * (1 - j / 18) ** 1.5)), width=round(2 * r * (.75 - .6 * j / 18) * K)) for j in range(18, 0, -1)]       # шлейф, как у шаров на орбитах
    bead(d, x, y, r, c); return im


def frame(a):
    """Кадр n вставки в механику k: RGBA с обычной прозрачностью, размер BW×BH. Кнопки появляются и гаснут плавно, шарик влетает и улетает сам."""
    k, n = a; u = n / FPS
    def flat(im): q = np.asarray(im, np.float32); al = q[..., 3:] / 255; return np.concatenate([q[..., :3] * al, al], 2).reshape(BH, K, BW, K, 4).mean((1, 3))
    q = flat(THEME[k](u, round(t0(k) * FPS) + n)) * ease(fade(u)); b = ball(k, u)
    if b is not None: b = flat(b); q = b + q * (1 - b[..., 3:])
    al = q[..., 3:]; return np.concatenate([np.clip(q[..., :3] / np.maximum(al, 1e-6), 0, 255), al * 255], 2).round().astype(np.uint8)


def look(src):
    """Пять мгновений каждой вставки, шестое — весь путь шарика сразу."""
    s = Image.new("RGB", (6 * 384, len(THEME) * 222), (90, 90, 96))
    for a, k in enumerate(THEME):
        T = path(k)[0]
        for b, u in enumerate((T[0] - .2, T[0] + .05, (T[-2] + T[-1]) / 2, T[-1] + .07, 3.0, T[-1] + .3)):
            n = round(u * FPS); raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{(START[k] + n) / FPS - .004:.4f}", "-i", str(src), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
            f = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3)).convert("RGBA"); L = [Image.fromarray(frame((k, n)))]
            if b == 5: L += [Image.fromarray(np.asarray(q.resize((BW, BH), Image.BOX))) for q in (ball(k, m / FPS) for m in range(0, LEN, 3)) if q]
            for q in L: w = Image.new("RGBA", f.size, (0, 0, 0, 0)); w.paste(q, (X0, Y0)); f = Image.alpha_composite(f, w)
            s.paste(f.convert("RGB").crop((0, 640, 760, 1080)).resize((380, 220), Image.LANCZOS), (b * 384, a * 222))
    s.save(OUT / "cta_look.jpg", quality=86)


def put(old, new, only=()):
    """only — перерисовать лишь эти механики, готовые куски остальных взять из out/s2d03/cta."""
    import clean_meta
    from s3_swap import ask, head, run
    from shrink import shrink
    T = OUT / "cta"; T.mkdir(exist_ok=True); pk = [v.split(",") for v in ask(old, "-show_entries", "packet=pts,flags").split()]; key = sorted(int(v[0]) // 256 for v in pk if "K" in v[1]); N = len(pk); files, at = [], 0
    for k, a in START.items(): assert a in key and key[key.index(a) + 1] == a + GOP, f"механика {k}: вставка должна занимать ровно один кусок между опорными кадрами"
    def copy(a, b): f = T / f"copy_{a}.mp4"; run("-ss", f"{math.ceil(a / FPS * 1e6) / 1e6:.6f}", "-i", old, "-map", "0:v", "-c", "copy", "-frames:v", b - a, "-video_track_timescale", "15360", f); files.append(f)
    with Pool(4) as pool:
        for k, a in START.items():
            src, dst = T / f"m{k}_src.mp4", T / f"m{k}.mp4"; fmt = "setpts=N/(60*TB)"
            if only and k not in only: assert head(dst) == head(old); copy(at, a); files.append(dst); at = a + GOP; continue
            m, q0 = master(k, a); p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{(q0 - .5) / FPS:.6f}", "-i", str(m), "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{BW}x{BH}", "-r", str(FPS), "-i", "-", "-filter_complex", f"[0:v]{fmt}[m];[1:v]{fmt},scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[w];[m][w]overlay={X0}:{Y0}:format=yuv420:eof_action=pass[v]", "-map", "[v]", "-frames:v", str(GOP), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-video_track_timescale", "15360", str(src)], stdin=subprocess.PIPE)
            [p.stdin.write(q.tobytes()) for q in pool.imap(frame, [(k, n) for n in range(LEN)], 4)]; p.stdin.close(); assert p.wait() == 0
            r = shrink(src, dst, extra=EXTRA); assert (EXTRA or r["crf"] == 25) and head(dst) == head(old), "сжалось иначе: заголовки потока не совпадут"; copy(at, a); files.append(dst); at = a + GOP
    copy(at, N); (T / "l.txt").write_text("".join(f"file '{f.name}'\n" for f in files)); run("-f", "concat", "-safe", "0", "-i", T / "l.txt", "-i", old, "-map", "0:v", "-map", "1:a", "-c", "copy", *clean_meta.NO_META, "-movflags", "+faststart", "-video_track_timescale", "15360", new); clean_meta.hush(new); clean_meta.check(new)
    sums = lambda f: [v.split(",")[-1].strip() for v in subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-map", "0:v", "-c", "copy", "-f", "framemd5", "-"], capture_output=True, text=True, check=True).stdout.splitlines() if v[0] != "#"]; x, y = sums(old), sums(new); ours = {n for a in START.values() for n in range(a, a + GOP)}
    p = sorted(int(v.strip(",")) for v in ask(new, "-show_entries", "packet=pts").split()); print("кадров", len(p), "было", N, "| шаг", {b - a for a, b in zip(p, p[1:])}, "| изменилось вне вставок:", sum(q != w for n, (q, w) in enumerate(zip(x, y)) if n not in ours), "| внутри:", sum(x[n] != y[n] for n in ours), "из", len(ours), "|", round(new.stat().st_size / 2 ** 20), "МБ")


if __name__ == "__main__":
    if sys.argv[1] == "look": look(OUT / sys.argv[2])
    if sys.argv[1] == "put": put(OUT / sys.argv[2], OUT / sys.argv[3], [int(v) for v in sys.argv[4:]])
