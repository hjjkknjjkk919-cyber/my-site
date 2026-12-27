"""Черновые чертежи линиями на выбор (27.12.2026: «не спеши сразу делать, предлагай… меня нужно закидывать примерными чертежами линиями или вопросами»).
Плоско, вид сбоку, мел по чёрному; ориентир по духу — чудовища из игры Barotrauma, рисунок свой.
python3 s7_lines.py → out/s2d07/lines_kto.jpg (4 чудовища) и lines_kak.jpg (размер и огонёк)"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from s3_base import F1, HERE

OUT = HERE / "out" / "s2d07"; BG, CH, DIM, RED, YEL, ORA, BONE = (10, 11, 14), (236, 238, 240), (120, 128, 138), (226, 56, 60), (255, 206, 74), (255, 128, 44), (232, 224, 198)
FT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; K = 2


def cr(q, n=14, closed=False):
    """Гладкая линия через точки."""
    q = np.array(q, float); q = np.vstack([q[-1:], q, q[:2]]) if closed else np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.vstack(o + ([] if closed else [q[-2:-1]]))


class Pad:
    """Лист: центр круга — (0, 0), радиус круга — 1, вниз — плюс."""
    def __init__(s, n=760, r=.455, seed=1): s.n, s.R = n, r * n * K; s.c = n * K / 2; s.im = Image.new("RGB", (n * K, n * K), BG); s.d = ImageDraw.Draw(s.im); s.g = np.random.default_rng(seed)
    def px(s, q): return [(s.c + a * s.R, s.c + b * s.R) for a, b in np.atleast_2d(q)]
    def fill(s, q, col=BG): s.d.polygon(s.px(q), fill=col)
    def line(s, q, w=3.0, col=CH, n=2, wob=.0040, taper=False):
        """Штрих мелом: две неровные линии поверх друг друга; taper — тоньше к концу."""
        q = np.array(q, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; m = max(3, int(L[-1] / .02)); u = np.linspace(0, L[-1], m); p = np.stack([np.interp(u, L, q[:, k]) for k in (0, 1)], 1)
        for i in range(n):
            f = s.g.uniform(0, 6.28, 4); e = np.stack([np.sin(u * 9 + f[0]) + .6 * np.sin(u * 23 + f[1]), np.sin(u * 8 + f[2]) + .6 * np.sin(u * 27 + f[3])], 1) * wob; z = s.px(p + e); ww = w * K * (1 if i == 0 else .5)
            for j in range(m - 1): v = ww * ((1 - .82 * j / (m - 2)) if taper else 1); s.d.line([z[j], z[j + 1]], fill=col, width=max(1, int(round(v)))); r = v / 2; s.d.ellipse((z[j][0] - r, z[j][1] - r, z[j][0] + r, z[j][1] + r), fill=col) if v > 2 else None
    def dot(s, x, y, r, col=None, ring=CH, w=2.5):
        X, Y = s.px((x, y))[0]; r *= s.R
        if col: s.d.ellipse((X - r, Y - r, X + r, Y + r), fill=col)
        if ring: s.d.ellipse((X - r, Y - r, X + r, Y + r), outline=ring, width=int(w * K))
    def tooth(s, b, d, L, w, bend=0.0, col=BONE, back=False):
        """Кол: широкий корень, острый конец, лёгкий изгиб."""
        b, d = np.array(b, float), np.array(d, float); d /= np.hypot(*d); e = np.array([-d[1], d[0]]); t = np.linspace(0, 1, 12)[:, None]; mid = b + d * L * t + e * bend * L * (t ** 2); h = w * (1 - t) ** .85 * (1 + .25 * t); q = np.vstack([mid + e * h, (mid - e * h)[::-1]])
        s.fill(q, (44, 46, 50) if back else (58, 56, 50)); s.line(np.vstack([q, q[:1]]), 1.6 if back else 2.4, (112, 112, 106) if back else col, 1, .0015)
        if not back: s.line(np.vstack([mid[1:7] + e * h[1:7] * .30]), 1.2, (150, 144, 122), 1, .001)
    def hatch(s, poly, ang, step=.030, w=1.2, col=(74, 80, 88)):
        """Штриховка внутри контура: тень без объёма."""
        q = np.array(poly); a = np.array([math.cos(ang), math.sin(ang)]); e = np.array([-a[1], a[0]]); v = q @ e; m = Image.new("L", s.im.size, 0); ImageDraw.Draw(m).polygon(s.px(q), fill=255); lay = s.im.copy(); keep, s.d = s.d, ImageDraw.Draw(lay)
        for k in np.arange(v.min(), v.max(), step): z = q.mean(0) + e * (k - q.mean(0) @ e); s.line([z - a * 1.4, z + a * 1.4], w, col, 1, .004)
        s.d = keep; s.im.paste(lay, (0, 0), m); s.d = ImageDraw.Draw(s.im)
    def clip(s):
        """Всё, что вышло за круг, стереть и обвести круг."""
        m = Image.new("L", s.im.size, 0); r = s.R; ImageDraw.Draw(m).ellipse((s.c - r, s.c - r, s.c + r, s.c + r), fill=255); s.im = Image.composite(s.im, Image.new("RGB", s.im.size, BG), m); s.d = ImageDraw.Draw(s.im); s.d.ellipse((s.c - r, s.c - r, s.c + r, s.c + r), outline=(255, 255, 255), width=5 * K)
    def rod(s, q, r=.075, face=0):
        s.line(cr(q), 5.0, (190, 176, 150), 2, .003); x, y = q[-1]
        for k in range(10): a = k * math.pi / 5; s.line([(x + math.cos(a) * r * 1.5, y + r + math.sin(a) * r * 1.5), (x + math.cos(a) * r * 1.9, y + r + math.sin(a) * r * 1.9)], 1.8, YEL, 1, 0)
        s.dot(x, y + r, r, YEL, (120, 74, 10), 2)
        if face:
            c = (96, 40, 4)
            for a in (-1, 1): s.dot(x + a * r * .36, y + r * .82, r * .12, c, None)
            s.line([(x + r * .55 * math.cos(t), y + r * 1.02 + r * .5 * math.sin(t)) for t in np.linspace(.15, 2.99, 14)], 2.4, c, 1, 0)
    def balls(s, q, r=.052):
        for x, y in q: s.dot(x, y, r, ORA, (120, 48, 8), 2)
    def out(s): return s.im.resize((s.n, s.n), Image.LANCZOS)


def row(s, lip, us, Ls, W, d, bend=0.0, back=False, turn=0.0):
    """Ряд кольев вдоль губы: us — место 0…1, Ls — длины; d — куда растут; turn — разворот веером."""
    lip = np.array(lip); g = np.r_[0, np.cumsum(np.hypot(*np.diff(lip, axis=0).T))]; g /= g[-1]
    for u, L in zip(us, Ls): b = [np.interp(u, g, lip[:, k]) for k in (0, 1)]; a = math.atan2(d[1], d[0]) + turn * (u - .5); s.tooth(b, (math.cos(a), math.sin(a)), L, W * (.62 + L * 1.5), bend, back=back)


def skull(s, z=1.0, o=(0, 0), face=0, lure=True, food=True, skin=BG, hat=(74, 80, 88)):
    """1. Череп: костяная голова, трещины, жилы в углу рта, нижние колья выше носа."""
    T = lambda q: np.array(q, float) * z + np.array(o); back = [(-1.05, .02), (-.90, -.10), (-.74, -.25), (-.54, -.36), (-.32, -.38), (-.12, -.29), (.03, -.14), (.13, .02)]; up = [(.13, .02), (.10, .10), (-.06, .11), (-.24, .15), (-.40, .23), (-.52, .33)]; lo = [(-.52, .33), (-.42, .46), (-.24, .56), (-.02, .60), (.20, .55), (.36, .42)]; chin = [(.36, .42), (.43, .50), (.41, .64), (.28, .80), (.05, .90), (-.24, .95), (-.55, .92), (-.8, .75)]
    head = np.vstack([cr(T(back)), cr(T(up)), T([(-.8, .5), (-1.1, .5)])]); jaw = np.vstack([cr(T(lo)), cr(T(chin)), T([(-1.1, .8), (-.9, .4)])]); s.fill(T([(-.1, .1), (-.55, .3), (-.3, .6), (.3, .5)]), (44, 8, 14))
    row(s, cr(T(up)), [.12, .34, .56], [.24 * z, .18 * z, .16 * z], .050 * z, (-.05, 1), .05, True); row(s, cr(T(lo)), [.40, .62, .82], [.26 * z, .30 * z, .24 * z], .050 * z, (.1, -1), -.05, True)
    for k in range(9): u = k / 8; a, b = T([(-.51 + .17 * u, .31 - .07 * u)])[0], T([(-.50 + .22 * u, .36 + .19 * u)])[0]; m = (a + b) / 2 + np.array([.030, 0]) * z; s.line(cr([a, m, b]), 2.0, RED, 1, .002)      # жилы между челюстями
    s.fill(head, skin); s.hatch(np.vstack([cr(T(back)), T([(-.1, .02), (-.5, .1), (-1.05, .3)])]), 1.0, col=hat); s.fill(jaw, skin); s.hatch(np.vstack([cr(T(chin)), T([(-.7, .74), (-.2, .74), (.2, .64)])]), .5, col=hat)
    row(s, cr(T(up)), [.03, .17, .31, .47, .62, .78, .92], np.array([.20, .40, .17, .29, .13, .19, .09]) * z, .052 * z, (.05, 1), .06, turn=.35); row(s, cr(T(lo)), [.10, .24, .38, .53, .67, .82, .97], np.array([.10, .18, .13, .32, .17, .44, .26]) * z, .052 * z, (.06, -1), -.06, turn=.30)
    for q, w in ((back, 5), (up, 4), (lo, 4), (chin, 5)): s.line(cr(T(q)), w)
    for q in ([(-.60, -.33), (-.55, -.18), (-.62, -.02), (-.56, .14), (-.60, .30)], [(-.20, -.32), (-.16, -.20), (-.24, -.12)], [(-.02, -.18), (-.10, -.08), (-.06, .02)], [(-.80, -.18), (-.76, .02), (-.84, .22), (-.78, .42)], [(-.10, .88), (-.14, .76), (-.06, .68)], [(.24, .82), (.18, .72), (.24, .64)]): s.line(cr(T(q)), 2.2, DIM, 1)      # швы и трещины кости
    e = T([(-.33, -.13)])[0]; s.fill(cr(T([(-.46, -.17), (-.34, -.25), (-.19, -.13), (-.24, -.04), (-.38, -.03)]), closed=True), (0, 0, 0)); s.dot(*e, .042 * z, (255, 255, 255), None); s.dot(e[0] + .012 * z, e[1] + .004, .014 * z, (0, 0, 0), None); s.line(cr(T([(-.50, -.24), (-.34, -.25), (-.17, -.10)])), 6)
    if food: s.balls(T([(.02, .34), (-.16, .37)]))
    if lure: s.rod(T([(-.20, -.34), (-.14, -.58), (.12, -.70), (.36, -.58), (.46, -.36)]), face=face)


def ball(s):
    """2. Настоящий удильщик: круглое тело целиком, пасть вверх, плавники, крошечный глаз."""
    back = [(-.80, .30), (-.76, .04), (-.60, -.14), (-.38, -.22), (-.16, -.16), (.0, -.02)]; up = [(.0, -.02), (-.03, .05), (-.16, .10), (-.30, .20), (-.38, .30)]; lo = [(-.38, .30), (-.28, .42), (-.10, .47), (.10, .40), (.24, .22)]; chin = [(.24, .22), (.31, .32), (.28, .52), (.12, .72), (-.12, .84), (-.40, .86), (-.64, .74), (-.78, .54), (-.80, .30)]
    for k in range(7): a = 2.55 + .20 * k; s.line(cr([(-.78, .40), (-.78 + .16 * math.cos(a), .40 + .20 * math.sin(a)), (-.80 + .34 * math.cos(a), .42 + .40 * math.sin(a))]), 2.6, DIM, 1)      # хвост
    for k in range(7): x = -.72 + .085 * k; y = -.02 - .19 * math.sin((k + .8) / 7.4 * 2.2); s.tooth((x, y + .05), (-.5, -1), .15 + .05 * (k % 2), .020, col=CH)      # шипы на спине
    s.fill(np.vstack([cr(back), cr(up), cr(lo), cr(chin)])); s.fill([(-.03, .05), (-.36, .28), (-.1, .46), (.22, .24)], (44, 8, 14)); row(s, cr(up), [.25, .55], [.15, .13], .045, (.1, 1), 0, True); row(s, cr(lo), [.45, .7], [.18, .2], .045, (0, -1), 0, True); s.hatch(np.vstack([cr(chin), [(-.6, .3), (-.3, .6), (.1, .5)]]), .8); s.hatch(np.vstack([cr(back), [(-.2, .05), (-.5, .1)]]), 1.2)
    row(s, cr(up), [.05, .24, .44, .64, .84], [.24, .14, .20, .10, .12], .046, (.12, 1), .05, turn=.4); row(s, cr(lo), [.14, .32, .50, .68, .84, .98], [.10, .19, .13, .30, .18, .34], .046, (0, -1), -.05, turn=.5)
    for q, w in ((back, 5), (up, 4), (lo, 4), (chin, 5)): s.line(cr(q), w)
    s.dot(-.30, -.04, .062, (0, 0, 0), CH, 3); s.dot(-.285, -.035, .022, (255, 255, 255), None); s.line(cr([(-.42, -.10), (-.30, -.12), (-.18, -.05)]), 5)
    for k in range(6): a = .5 + .22 * k; s.line(cr([(-.42, .48), (-.42 - .14 * math.sin(a), .52 + .12 * math.cos(a)), (-.44 - .28 * math.sin(a), .54 + .24 * math.cos(a))]), 2.4, CH, 1)      # грудной плавник
    for x, y in ((-.6, .15), (-.52, .3), (-.66, .4), (-.2, .66), (-.05, .7), (-.3, .74), (.1, .6)): s.dot(x, y, .016, None, DIM, 1.4)
    s.balls([(-.02, .22), (-.16, .28)]); s.rod([(-.12, -.15), (-.10, -.40), (.10, -.56), (.32, -.46), (.42, -.26)])


def maw(s):
    """3. Харибда-удильщик: длинные костяные челюсти, жилы, язык, щупальца вдоль круга."""
    for q, w in (([(-.62, -.10), (-.80, -.30), (-.78, -.52), (-.58, -.66), (-.44, -.84)], 12), ([(-.52, -.14), (-.62, -.34), (-.52, -.50), (-.34, -.56), (-.26, -.72)], 10), ([(-.74, .0), (-.90, -.16), (-.94, -.34)], 11), ([(-.60, .56), (-.70, .70), (-.50, .82), (-.26, .92), (.02, .95)], 11), ([(-.44, .66), (-.40, .80), (-.12, .90), (.20, .93), (.40, .86)], 9)):      # щупальца
        s.line(cr(q), w, (150, 156, 164), 1, .006, True); s.line(cr(q) + (.012, -.004), w * .35, (64, 70, 78), 1, .004, True)
    back = [(-1.05, .02), (-.82, -.06), (-.60, -.18), (-.34, -.24), (-.06, -.20), (.20, -.08), (.42, .10)]; up = [(.42, .10), (.40, .17), (.20, .15), (-.06, .12), (-.30, .16), (-.50, .27)]; lo = [(-.50, .27), (-.40, .46), (-.22, .62), (.02, .72), (.24, .72), (.38, .62)]; chin = [(.38, .62), (.43, .70), (.34, .82), (.10, .88), (-.18, .84), (-.44, .70), (-.62, .54), (-.80, .46), (-1.05, .46)]
    s.fill([(.35, .15), (-.48, .28), (-.2, .62), (.36, .64)], (44, 8, 14)); row(s, cr(up), [.2, .45, .65], [.12, .12, .1], .04, (0, 1), 0, True); row(s, cr(lo), [.4, .6, .8], [.12, .14, .13], .04, (0, -1), 0, True)
    for k in range(12): u = k / 11; a, b = np.array([-.49 + .22 * u, .26 - .09 * u]), np.array([-.48 + .27 * u, .33 + .29 * u]); s.line(cr([a, (a + b) / 2 + (.035, 0), b]), 2.0, RED, 1, .002)
    tg = cr([(-.34, .50), (-.10, .50), (.12, .42), (.32, .44), (.50, .34)]); s.line(tg, 15, (150, 30, 40), 1, .003, True); s.line(tg + (0, -.012), 3, (240, 110, 110), 1, .003, True)
    head = np.vstack([cr(back), cr(up), [(-.8, .4), (-1.05, .4)]]); jaw = np.vstack([cr(lo), cr(chin), [(-.7, .3)]]); s.fill(head); s.hatch(np.vstack([cr(back), [(.1, .04), (-.4, .04), (-1.05, .22)]]), 1.1); s.fill(jaw); s.hatch(np.vstack([cr(chin), [(-.4, .6), (.1, .80)]]), .4)
    row(s, cr(up), [.05, .16, .27, .38, .50, .62, .74, .86], [.22, .11, .17, .10, .15, .09, .12, .07], .040, (-.08, 1), .06); row(s, cr(lo), [.16, .28, .40, .52, .64, .76, .88, .98], [.08, .11, .09, .15, .11, .20, .12, .26], .040, (-.05, -1), -.06)
    for q, w in ((back, 5), (up, 4), (lo, 4), (chin, 5)): s.line(cr(q), w)
    for q in ([(-.60, -.17), (-.56, .02), (-.64, .20), (-.58, .40), (-.64, .53)], [(-.72, -.11), (-.68, .06), (-.76, .24), (-.70, .48)], [(-.10, -.20), (-.02, -.06), (-.08, .06)], [(.16, -.08), (.12, .04)], [(-.12, .84), (-.06, .76)], [(.14, .87), (.16, .78)]): s.line(cr(q), 2.4, DIM, 1)
    s.dot(-.02, .02, .030, (255, 255, 255), None); s.fill(cr([(-.10, -.02), (.0, -.06), (.08, .0)]), (0, 0, 0)); s.line(cr([(-.12, -.03), (.0, -.05), (.09, .03)]), 5); s.balls([(.10, .33), (.55, .30)]); s.rod([(-.30, -.23), (-.22, -.46), (.06, -.60), (.36, -.54), (.54, -.34)])


def pit(s):
    """4. Пасть-яма: круглый рот вверх, колья по всему краю, десятки белых глаз."""
    c, a, b, t = np.array([-.17, .36]), .47, .215, math.radians(-24); u, v = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]); E = lambda k, w, h=None: c + u * a * w * math.cos(k) + v * b * (h or w) * math.sin(k)
    body = [(-1.0, .05), (-.84, .10), (-.72, .24), (-.66, .46), (-.52, .52), (-.40, .66), (-.16, .70), (.06, .66), (.22, .50), (.36, .34), (.42, .40), (.44, .60), (.34, .82), (.10, .98), (-.5, 1.0), (-1.05, .8)]; s.fill(cr(body)); s.hatch(cr([(-.9, .3), (-.6, .62), (-.2, .82), (.3, .66), (.4, .7), (.1, 1), (-.6, 1), (-1, .7)]), .7); s.line(cr(body[:14]), 5)
    for k in np.linspace(0, 2 * math.pi, 30, endpoint=False): s.line(cr([E(k, 1.0), E(k, 1.16, 1.26), E(k, 1.26, 1.52)]), 2.2, DIM, 1)      # валик вокруг рта
    o = np.array([E(k, 1.24, 1.5) for k in np.linspace(0, 2 * math.pi, 60)]); s.line(o, 4); hole = np.array([E(k, 1.0) for k in np.linspace(0, 2 * math.pi, 60)]); s.fill(hole, (52, 8, 14))
    for k in np.linspace(math.pi, 2 * math.pi, 12)[1:-1]: q = E(k, 1.0); s.tooth(q, (c + v * .16 - q) * (.5, 1), .17 + .05 * math.sin(5 * k), .020, back=True)
    s.balls([E(1.2, .42), E(2.6, .5), E(.2, .52)]); s.line(hole, 4, RED)
    for i, k in enumerate(np.linspace(0, math.pi, 11)): q = E(k, 1.03); d = -v * 1.0 + u * .55 * math.cos(k); s.tooth(q, d, (.20, .36, .24)[i % 3], .030, .05 * math.cos(k))
    for x, y, r in ((-.78, .40, .042), (-.68, .62, .05), (-.52, .72, .036), (-.40, .84, .05), (-.22, .80, .034), (-.08, .90, .046), (.10, .80, .038), (.24, .70, .046), (.33, .56, .03), (-.60, .86, .034), (-.84, .58, .032), (.06, .95, .028)): s.dot(x, y, r, (236, 240, 242), DIM, 2); s.dot(x + r * .3, y - r * .3, r * .42, (0, 0, 0), None)
    s.rod([(-.82, .12), (-.74, -.22), (-.42, -.44), (-.06, -.40), (.10, -.22)])


def label(im, s, y=None, size=40, x=None, col=CH):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FT, size); w = d.textlength(s, font=f); d.text((im.width / 2 - w / 2 if x is None else x, y), s, font=f, fill=col)


def num(im, s): d = ImageDraw.Draw(im); d.text((26, 16), s, font=ImageFont.truetype(str(F1), 92), fill=(255, 219, 74), stroke_width=5, stroke_fill=(0, 0, 0))


def sheet_who(n=760):
    S = Image.new("RGB", (2 * n + 10, 2 * (n + 64) + 10), (60, 64, 70)); N = (("Череп", skull), ("Круглый удильщик", ball), ("Длинные челюсти и щупальца", maw), ("Пасть-яма, много глаз", pit))
    for k, (name, f) in enumerate(N): p = Pad(n, seed=k + 3); f(p); p.clip(); im = Image.new("RGB", (n, n + 64), BG); im.paste(p.out(), (0, 0)); num(im, str(k + 1)); label(im, name, n + 2, 38); S.paste(im, ((k % 2) * (n + 10), (k // 2) * (n + 74)))
    return S


def sheet_how(n=500):
    """Три вопроса по три ответа: размер, что на удочке, цвет."""
    Q = (("РАЗМЕР", (("А  маленький", dict(z=.52, o=(-.43, .40))), ("Б  как твой красный контур", dict()), ("В  огромный", dict(z=1.36, o=(.30, -.13))))), ("НА УДОЧКЕ", (("А  просто огонёк", dict()), ("Б  огонёк с улыбкой", dict(face=1)), ("В  ничего", dict(lure=False)))),
         ("ЦВЕТ", (("А  серый, пасть красная", dict(skin=(70, 74, 78), hat=(28, 30, 34))), ("Б  тёмно-синий", dict(skin=(16, 44, 74), hat=(60, 120, 160))), ("В  жёлтый", dict(skin=(196, 140, 16), hat=(110, 66, 4))))))
    hh = n + 48 + 62; S = Image.new("RGB", (3 * n, 3 * hh), BG)
    for j, (t, R) in enumerate(Q):
        im = Image.new("RGB", (3 * n, hh), BG); label(im, t, 10, 40, col=(255, 219, 74))
        for i, (name, kw) in enumerate(R): p = Pad(n, seed=5); skull(p, **kw); p.clip(); c = Image.new("RGB", (n, n + 48), BG); c.paste(p.out(), (0, 0)); label(c, name, n + 4, 27); im.paste(c, (i * n, 62))
        ImageDraw.Draw(im).line([(0, hh - 2), (3 * n, hh - 2)], fill=(60, 64, 70), width=4); S.paste(im, (0, j * hh))
    return S


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); a = sheet_who(); a.save(OUT / "lines_kto.jpg", quality=88); b = sheet_how(); b.save(OUT / "lines_kak.jpg", quality=88); print(a.size, b.size)
