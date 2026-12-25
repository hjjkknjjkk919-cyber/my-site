"""s2d06 №11 «Пауза»: силуэт виден, только пока движется — поставь на паузу, и останется шум. Откуда: «Lull Loops» rf8lQc8Zzkc, 11-я механика, 5:07–5:50.
С кадров снято: весь экран в цветных зёрнах, на стоп-кадре фигуры нет, вопрос «что бежит? напиши в комментариях». Своё: шум в круге, цвет радугой по месту, фигур три (бегун, тираннозавр, дракон), две первые в конце показываются целиком, третья — нет: её пишут в комментариях.
Сами жмём паузу дважды — на 2,8 с и в самом конце: фигура пропадает на глазах.
Как работает: фон — неподвижные зёрна, внутри силуэта — такие же случайные зёрна, но едут; на любом кадре они неотличимы.
python3 s6_pause.py sim | shapes | sheet [сек…] | ref <раскадровка> | check | render"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, OUT, RED, WHITE, YELLOW, Fast, Rec, main, circle, box, hue_rgb

WA = np.array([255.0, 255.0, 255.0])

SPEC = dict(tag="s6_pause", ref="Lull Loops rf8lQc8Zzkc, «Pause it and it's gone», 5:07–5:50")
CX, CY, RI = 1235.0, 540.0, 486.0; Z = 9; M = 108; T = [0.0, 6.0, 12.0, 18.2]; SHOW = .62; STOP = ((2.75, 3.45), (17.45, 99.0)); CAD = [2.9, 1.75, 1.55]                     # зерно 9 px, 108×108; шагов (взмахов) в секунду
rot = lambda a: np.array([math.sin(math.radians(a)), math.cos(math.radians(a))])                                             # угол от вертикали вниз, вперёд — вправо


class Pen:
    """Чертит в клетках от центра круга, вчетверо крупнее."""
    def __init__(s): s.k = 4; s.im = Image.new("L", (M * s.k, M * s.k), 0); s.d = ImageDraw.Draw(s.im)
    def p(s, q): return [((x + M / 2) * s.k, (y + M / 2) * s.k) for x, y in q]
    def cap(s, a, b, r0, r1):
        a, b = np.array(a, float), np.array(b, float); d = b - a; n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9); s.d.polygon(s.p([a + n * r0, b + n * r1, b - n * r1, a - n * r0]), fill=255)
        for c, r in ((a, r0), (b, r1)): (x, y), = s.p([c]); r *= s.k; s.d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    def poly(s, q): s.d.polygon(s.p(q), fill=255)
    def mask(s): return np.asarray(s.im, np.float32).reshape(M, s.k, M, s.k).mean((1, 3)) > 120


def man(f):
    """Бегун: колено гнётся только назад, рука — только вперёд."""
    o = Pen(); hip = np.array([-3.0, 7 - 2.4 * abs(math.sin(f + .5))]); sh = hip + rot(180 - 13) * 25; o.cap(hip, sh, 6.4, 7.6); o.cap(sh, sh + (3.2, -8), 3.4, 3.2); (o.cap(sh + (4.6, -12.5), sh + (5.4, -13.5), 6.4, 6.2))
    for j in (0, 1):
        q = f + j * math.pi; a = 14 + 42 * math.sin(q); b = a - (16 + 88 * max(0.0, math.cos(q - .25)) ** 1.1); k = hip + rot(a) * 19; n = k + rot(b) * 19; o.cap(hip, k, 6.0, 4.4); o.cap(k, n, 4.3, 2.8); o.cap(n, n + rot(b + 82) * 6.5, 2.7, 2.1)
        c = -4 - 46 * math.sin(q); e = sh + rot(c) * 13.5; o.cap(sh, e, 3.9, 3.1); o.cap(e, e + rot(c + 88) * 12, 3.0, 2.5)
    return o.mask()


def trex(f):
    """Тираннозавр: тяжёлая голова, хвост противовесом, крошечные руки."""
    o = Pen(); b = 2.2 * math.sin(2 * f); P = lambda x, y: np.array([x - 2.0, y + 4 + b]); t = np.array([P(-6 - 42 * u, -2 - 9 * u + 4.5 * math.sin(f - 3.0 * u) * u) for u in np.linspace(0, 1, 9)]); [o.cap(t[k], t[k + 1], 11.5 * (1 - k / 8.6), 11.5 * (1 - (k + 1) / 8.6)) for k in range(8)]
    o.cap(P(-6, -2), P(11, -9), 12.5, 10.5); o.cap(P(11, -10), P(21, -25), 9.0, 7.0); j = 2.5 + 3.5 * max(0, math.sin(f)); n = lambda q: [P(x, y + .6 * b) for x, y in q]
    o.poly(n([(13, -34), (20, -41), (28, -41.5), (33, -39), (46, -36.5), (48.5, -32), (47, -28.5), (30, -28), (17, -24)])); o.poly(n([(17, -27), (31, -26), (45.5, -25 + j), (45, -21.5 + j), (31, -20 + .6 * j), (19, -19)])); o.cap(P(18, -8), P(23.5, -3.5), 2.6, 1.8); o.cap(P(23.5, -3.5), P(27.5, -6.5), 1.7, 1.3)
    for k in (0, 1):
        q = f + k * math.pi; a = 24 + 30 * math.sin(q); c = a - (46 + 44 * max(0.0, math.cos(q - .2))); e = c + 52 + 18 * max(0.0, math.cos(q)); h = P(-5, 1); u = h + rot(a) * 16; v = u + rot(c) * 15; w = v + rot(e - 14) * 9; o.cap(h, u, 9.2, 6.0); o.cap(u, v, 5.4, 3.2); o.cap(v, w, 3.1, 2.7); o.cap(w, w + (8.5, .6), 2.5, 1.5)
    return o.mask()


def drake(f):
    """Дракон летит: волна по телу, взмах крыльев, хвост со стрелкой."""
    o = Pen(); y0 = 5 - 4.5 * math.cos(f); S = lambda u: np.array([-46 + 64 * u, y0 + 9 - 12 * u + 5.0 * math.sin(f * 1.0 - 5.2 * u) * (1 - .55 * u)]); U = np.linspace(0, 1, 17); q = [S(u) for u in U]; r = np.interp(U, [0, .25, .72, 1], [1.2, 3.6, 8.2, 6.4]); [o.cap(q[k], q[k + 1], r[k], r[k + 1]) for k in range(16)]
    d = q[0] - q[1]; d /= np.hypot(*d); n = np.array([-d[1], d[0]]); o.poly([q[0] + d * 9, q[0] - d * 1 + n * 6.5, q[0] + d * 1, q[0] - d * 1 - n * 6.5]); c = q[-1]; h = c + (15, -15); o.cap(c, h, 6.6, 5.0); H_ = lambda x, y: h + (x, y); g = 2.0 + 2.2 * math.sin(f)
    o.poly([H_(-6, -5), H_(2, -7), H_(9, -5), H_(18, -3), H_(18.5, 0), H_(4, 1.5), H_(-3, 5)]); o.poly([H_(0, 1), H_(8, 3), H_(16, 3.5 + g), H_(15, 6 + g), H_(3, 6)]); o.poly([H_(-3, -5), H_(-16, -13), H_(-7, -1)]); o.poly([H_(1, -6), H_(-9, -17), H_(-4, -4)])
    a = 58 * math.cos(f) + 6; sh = S(.72) + (0, -3); L = 40; e = lambda x, y: sh + np.array([x, -y * math.sin(math.radians(a)) + (3.0 if a < 0 else -1.0)]); o.poly([sh + (9, 2), e(5, .45 * L), e(-3, L), e(-9, L + 5), e(-13, .74 * L), e(-22, .84 * L), e(-24, .52 * L), e(-33, .50 * L), e(-29, .22 * L), sh + (-21, 6)])
    for x in (.42, .74): p = S(x) + (0, 5); o.cap(p, p + (-5, 6), 2.8, 2.0); o.cap(p + (-5, 6), p + (-1, 9), 1.9, 1.5)
    return o.mask()


FIG = (man, trex, drake)


def sim():
    n = int(T[-1] * FPS); q = np.random.default_rng(11); A = q.random((M, M)); C = q.random((M, M * 40)); rec = Rec(); G = []; Q = []; ph = []; pa = []; go = 0; u = 0.0; k0 = -1
    for i in range(n):
        t = i / FPS; k = min(2, int(np.searchsorted(T, t, "right")) - 1); stop = any(x <= t < y for x, y in STOP)
        if k != k0: k0 = k; u = 0.0
        if not stop: go += 1; u += 1 / FPS
        w = 0.0 if k == 2 else float(np.clip((t - (T[k + 1] - SHOW)) / .10, 0, 1)); f = math.pi * CAD[k] * u + (0, .6, 0)[k]; m = FIG[k](f); rec.shot(cnt=k + 1, k=k, show=w)
        G.append((np.where(m, C[np.arange(M)[:, None], (np.arange(M)[None] - go // 2) % C.shape[1]], A) * 255).astype(np.uint8)); Q.append(np.packbits(m)); ph.append(f); pa.append(stop)   # зёрна внутри фигуры едут вперёд, фон стоит
    rec.save(11, G=np.array(G), Q=np.array(Q), ph=np.array(ph), pa=np.array(pa))


def shapes():
    S = Image.new("L", (8 * 150, 3 * 150)); [S.paste(Image.fromarray(FIG[r](k * 2 * math.pi / 8).astype(np.uint8) * 255).resize((146, 146)), (k * 150, r * 150)) for r in range(3) for k in range(8)]; S.save(OUT / "s11_shapes.jpg", quality=80)


class Scene(Fast):
    NO = 11; ROWS = [[("PAUSE IT", RED)], [("AND IT'S GONE.", WHITE)], [("WHO IS", WHITE)], [("RUNNING?", WHITE)]]; LABEL = "HIDDEN"; SIZE = 90; EVERY = 1; fmt = staticmethod(lambda v: f"{v} OF 3")

    def setup(s):
        y, x = np.mgrid[0:M * Z, 0:M * Z]; c = M * Z / 2; r = np.hypot(x + .5 - c, y + .5 - c); s.a = np.clip(RI - r + .5, 0, 1)[..., None].astype(np.float32); k = np.ones((Z, Z), np.float32); k[0] = k[-1] = .35; k[:, 0] = k[:, -1] = .35; k[0, 0] = k[0, -1] = k[-1, 0] = k[-1, -1] = 0; s.t = np.tile(k, (M, M))[..., None]; g = np.mgrid[0:M, 0:M]; s.c = hue_rgb((.985 + (g[0] + g[1] * .35) / M * .62) % 1).astype(np.float32); s.y, s.x = int(CY - c), int(CX - c); s.last(T[2] + .35, "TELL ME IN THE COMMENTS")

    def draw(s, f, i, t):
        g = s.z["G"][i].astype(np.float32) / 255; b = np.where(g < .40, .05, np.where(g < .62, .34, np.where(g < .82, .68, 1.0))).astype(np.float32); v = s.c * b[..., None] + (b == 1)[..., None] * 60; w = float(s.z["show"][i])
        if w > 0: m = np.unpackbits(s.z["Q"][i])[:M * M].reshape(M, M).astype(bool); v = np.where(m[..., None], v * (1 - w) + 255 * w, v * (1 - .72 * w))
        p = np.repeat(np.repeat(v, Z, 0), Z, 1) * s.t; f[s.y:s.y + M * Z, s.x:s.x + M * Z] = np.minimum(255, p) * s.a; circle(f, CX, CY, RI, 8.0, np.array(WHITE, float), 1.0)
        if s.z["pa"][i]: [box(f, 1800.0 + 34 * e, 112.0, 11.0, 34.0, 5.0, WA, WA, 1.0, 0.0, WA) for e in (-.7, .7)]


PAIRS = [(310, .8), (316, 3.0), (322, 5.8), (328, 8.0), (336, 11.8), (346, 15.0)]
if __name__ == "__main__": shapes() if sys.argv[1] == "shapes" else main(SPEC, sim, Scene, PAIRS, __file__, 494.0)
