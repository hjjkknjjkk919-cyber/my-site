"""Удильщик s2d07 (27.12.2026). Слова пользователя: «концепт понравился, но всё равно не то: рыба удильщик должен быть рыбой удильщиком с мёртвыми жёлтыми глазами без зрачков и коричневой»,
«как акулу, только не в формате капкана, а голова и челюсти с хаотичными острыми ножами-зубами», «заслонял круг», размер «Б», огонёк. Форма — настоящий чёрный морской чёрт (Melanocetus):
круглое тело, пасть дугой вниз, тяжёлая нижняя челюсть вперёд, удочка изо лба, маленькие плавники-веера. Рисунок свой, плоский, вид сбоку; краски и линии — inkpaint.py.
Единицы: центр круга (0, 0), радиус 1, y вниз. python3 angler.py [пикселей на единицу] [челюсть°] [голова°] [наклон°] → out/s2d07/angler_look.png"""
import math, sys
import cv2
import numpy as np
from angler_ink import cr
from inkpaint import INK, Pt, Rig, V, at, blob, cached, nr, rs, side_of, ss, web

B0, B1, B2, B3, B4, RIM = V(19, 12, 9), V(42, 27, 19), V(76, 50, 33), V(116, 80, 53), V(164, 121, 83), V(222, 182, 136); LIP, LIPL, LIPD = V(98, 47, 36), V(172, 104, 78), V(42, 18, 15)
GUM, GUML, GUMD = V(112, 20, 27), V(206, 88, 86), V(46, 7, 12); IV, IVS, IVR = V(243, 237, 218), V(168, 157, 136), V(116, 84, 54); LAMP = np.array([.475, -.520])
BOX = (-2.32, -.98, .80, 1.16)
UP = cr([(-.620, .520), (-.572, .305), (-.450, .122), (-.278, -.006), (-.086, -.068), (.076, -.076), (.172, -.046)], 20)                 # край верхней губы: от угла рта дугой к носу
LO = cr([(-.620, .520), (-.505, .598), (-.325, .643), (-.105, .638), (.120, .584), (.300, .470), (.430, .300)], 20)                      # нижняя челюсть — ковш, конец выше и дальше носа
MOUTH = np.vstack([UP, [(.62, -.30), (.80, .10)], LO[::-1]])
TOP = [(.172, -.046), (.206, -.062), (.208, -.104), (.174, -.138), (.156, -.192), (.116, -.252), (.050, -.326), (-.030, -.384), (-.130, -.430), (-.270, -.474), (-.450, -.502), (-.660, -.494), (-.880, -.436), (-1.080, -.322), (-1.250, -.162), (-1.370, .010), (-1.460, .150), (-1.560, .250), (-1.670, .300)]
BOT = [(-1.670, .540), (-1.560, .590), (-1.450, .680), (-1.300, .805), (-1.080, .930), (-.820, 1.005), (-.540, 1.036), (-.250, 1.024), (.020, .975), (.220, .892), (.370, .772), (.470, .622), (.516, .468), (.504, .340), (.472, .288), (.430, .300)]
EYE = (-.160, -.262, .112); RIG = Rig(BOX, UP[0], UP, LO, (38, 135), (84, 168)); HINGE = RIG.h; CORE = np.array([-.55, .28])


def mask(p, q): m, b = p.pm(q); f = np.zeros((p.H, p.W), np.float32); f[b[1]:b[3], b[0]:b[2]] = m; return f
def fold(p, q, sd=1, w=.010, dark=.8, ds=.04, light=.42, ls=.028, **k): p.fold(cr(q, 14) if len(q) < 12 else q, sd, w, dark, ds, light, ls, B0, B3, **k)


def outline(rg):
    a, b = rs(cr(TOP, 16), 320), rs(cr(BOT, 16), 320)
    for q, k in ((a, .0055), (b, .0065)): t = np.linspace(0, 1, len(q)); n = np.interp(t, np.linspace(0, 1, 60), rg.standard_normal(60)); q += nr(q) * (n * k * np.clip((t - .10) * 12, 0, 1) * np.clip((.94 - t) * 12, 0, 1))[:, None]
    return a, b


# ---------- кожа ----------
def skin(p):
    rg = p.rg; a, b = outline(rg); full = mask(p, np.vstack([a, [(-1.698, .345), (-1.712, .420), (-1.700, .495)], b])); X, Y = p.grid((0, 0, p.W, p.H)); k = np.clip(.56 + .27 * p.f + .07 * p.n, 0, 1)[..., None]; col = B1 * (1 - k) + B2 * k
    for f, c in ((p.f2, V(98, 42, 30)), (-p.f2, V(66, 58, 36))): k = np.clip(.42 * f, 0, .5)[..., None]; col = col * (1 - k) + c * k
    d = ss(.30, 1.05, np.hypot((X + .35) * .72, (Y - .16)))[..., None]; col = col * (1 - .50 * d); p.put(full, (0, 0, p.W, p.H), col); p.clip = full
    patches(p, rg)
    for q, w, bl, k, c in (([(.02, -.30), (-.22, -.40), (-.52, -.42), (-.84, -.35)], .11, .05, .78, B3), ([(-.30, -.435), (-.55, -.455), (-.80, -.40)], .035, .022, .55, B4), ([(-.98, -.24), (-1.18, -.02), (-1.30, .20)], .10, .06, .35, B3), ([(-.50, -.22), (-.70, -.04), (-.80, .22), (-.81, .46)], .10, .050, .75, B3), ([(-.40, -.115), (-.56, .02), (-.67, .20)], .030, .020, .45, B4), ([(.40, .56), (.24, .71), (.0, .785), (-.28, .785), (-.52, .71)], .05, .022, .85, B3), ([(.36, .585), (.18, .725), (-.06, .775), (-.32, .765)], .014, .010, .60, B4), ([(-1.02, .10), (-1.12, .40)], .20, .08, .30, B3), ([(.42, .72), (.16, .90), (-.24, .96), (-.7, .95), (-1.15, .82)], .12, .05, .62, B0),
                            ([(-.60, -.10), (-.76, .10), (-.90, .34), (-.90, .62), (-.78, .80)], .05, .03, .5, B0), ([(.11, -.150), (-.08, -.158), (-.28, -.098), (-.46, .020), (-.60, .19), (-.68, .40)], .050, .024, .85, B0), ([(.45, .46), (.30, .62), (.10, .72), (-.12, .755), (-.36, .75), (-.58, .66)], .045, .022, .80, B0)): p.air(cr(q, 10), w, bl, c, k)
    wrinkles(p, rg); [p.ink(cr([(-1.71, y), (-1.665, y * .9 + .042), (-1.60, y * .78 + .092)], 8), .013, (.1, .8)) for y in np.linspace(.325, .515, 7)]; rim_lips(p, rg); dead_eye(p, *EYE); scar(p, rg); skin_dots(p, rg); [thorn(p, x, y, r, g) for x, y, r, g in THORNS]
    for q, w, k in ((a[26:300], .0088, .95), (b[70:300], .0070, .70)):
        r = rs(q, 180); n = 180
        for i in range(0, n - 4, 4): v = .45 + .55 * abs(math.cos(i * .21)) if q is not None else 1; p.ink(r[i:i + 6], w * (.6 + .6 * rg.random()), (0, 0), RIM * v + B2 * (1 - v), k, 8, .05)
        p.air(r, .014, .013, RIM, k * .26, .5)
    p.ink(a[10:34], .0085, (.3, .4), V(255, 214, 130), .9); p.ink(b[296:318], .0085, (.4, .2), V(255, 214, 130), .8)                 # отсвет огонька на носу и подбородке
    p.clip = None
    for u, r, g in ((.300, .026, 248), (.392, .036, 240), (.470, .042, 232), (.548, .046, 226)): i = int(u * 319); thorn(p, a[i, 0] + .006, a[i, 1] + r * .55, r, g, 2.5)      # шипы по спине
    m, bb = p.pm(MOUTH); y = slice(bb[1], bb[3]), slice(bb[0], bb[2]); p.a[y] *= 1 - m; p.c[y] *= (1 - m)[..., None]; warm(p, .15)


def warm(p, a, c=LAMP): X, Y = p.grid((0, 0, p.W, p.H)); k = (a * np.exp(-(np.hypot(X - c[0], Y - c[1]) / .50) ** 1.6) * (1 + .25 * p.n)).clip(0, 1)[..., None]; w = V(255, 190, 90); p.c = p.c + (w * p.a[..., None] - p.c * w / 255) * k


def patches(p, rg):
    """Мёртвая кожа: светлые облезлые пятна с тёмным краем и тёмные подпалины."""
    for x, y, r, sq, rot, c, k in ((-.40, -.38, .085, .5, -.1, B4, .55), (-.62, -.30, .060, .7, .3, B4, .45), (-.86, -.24, .080, .6, .6, B4, .40), (.045, -.235, .045, .7, .9, B4, .50), (-.36, -.17, .050, .6, .6, B4, .40), (-.70, .10, .055, 1.4, .1, B4, .38), (-1.12, .02, .070, 1.2, .3, B4, .32), (.12, .80, .070, .5, -.4, B4, .42), (-.30, .90, .085, .4, .1, B4, .36), (-.74, .86, .070, .5, .3, B4, .30), (.37, .60, .050, 1.2, .5, B4, .42), (-1.22, .46, .065, .8, .2, B4, .28),
                                   (-.98, -.02, .075, .9, .5, B0, .55), (-.52, -.44, .050, .5, 0, B0, .5), (-1.02, .70, .090, .7, .4, B0, .5), (-.02, .90, .070, .5, 0, B0, .5), (-1.30, .22, .060, 1, 0, B0, .5)):
        q = blob(x, y, r, rg, 13, .38, sq, rot); p.soft(q, .009, c, k, .55); j = rg.integers(0, 60); q = np.roll(q, j, 0); n = len(q); p.ink(q[:int(n * .55)], .0058, (.3, .6), B0, .75, 50, .4); p.ink(q[int(n * .62):int(n * .9)], .0045, (.4, .5), B0, .6, 24, .4)


def wrinkles(p, rg):
    F = lambda *v, **k: fold(p, *v, **k)
    F([(.118, -.156), (-.050, -.170), (-.250, -.118), (-.440, -.008), (-.585, .150), (-.680, .335), (-.722, .520), (-.700, .640)], -1, .0135, .95, .050, .60, .026)              # щека нависает над губой
    F([(-.330, -.150), (-.510, -.045), (-.660, .120), (-.765, .330), (-.805, .545), (-.775, .705)], -1, .0110, .85, .045, .50, .026); F([(-.600, -.170), (-.770, .010), (-.880, .240), (-.912, .470), (-.870, .690), (-.765, .850)], -1, .0120, .9, .055, .50, .030)
    F([(-.690, .610), (-.560, .745), (-.340, .815), (-.080, .815), (.140, .752), (.320, .628), (.448, .448)], 1, .0135, .95, .052, .60, .024)                                      # ребро нижней челюсти
    for k, (u0, u1, o) in enumerate(((.02, .62, .052), (.30, .97, .060), (.0, .55, .098), (.42, .93, .112), (.10, .70, .146), (.55, .88, .160), (.05, .45, .188))): q = rs(cr([(-.700, .640), (-.560, .752), (-.340, .822), (-.080, .822), (.140, .760), (.320, .636), (.452, .460)], 14), 100)[int(u0 * 99):int(u1 * 99)]; q = q + nr(q) * (o + .006 * np.sin(np.linspace(0, 5 + k, len(q))))[:, None]; F(q, 1, .0085 - .0004 * k, .62, .026, .34, .015)
    for q, sd, w, d_ in (([(-.655, .500), (-.735, .470), (-.795, .400)], 1, .009, .03), ([(-.660, .545), (-.750, .560), (-.830, .540)], 1, .009, .03), ([(-.640, .600), (-.715, .660), (-.760, .740)], 1, .009, .03), ([(-1.04, -.27), (-1.12, -.08), (-1.13, .12)], 1, .009, .045), ([(-1.20, -.10), (-1.27, .08), (-1.27, .26)], 1, .009, .04), ([(-1.37, .10), (-1.42, .24), (-1.41, .40)], 1, .009, .035), ([(-1.49, .24), (-1.525, .36), (-1.51, .48)], 1, .009, .03), ([(-1.585, .29), (-1.61, .40), (-1.595, .51)], 1, .008, .025), ([(-1.30, .62), (-1.12, .74), (-.92, .80)], -1, .009, .04), ([(-1.22, .74), (-1.05, .84), (-.84, .89)], -1, .008, .035),
                         ([(.020, -.332), (-.012, -.262), (.010, -.190)], 1, .0085, .026), ([(-.068, -.395), (-.040, -.330), (-.052, -.262)], -1, .008, .022), ([(-.300, -.455), (-.355, -.380), (-.345, -.300)], 1, .009, .035), ([(-.480, -.490), (-.550, -.400), (-.545, -.300)], 1, .009, .04), ([(-.690, -.480), (-.770, -.370), (-.780, -.240)], 1, .009, .045), ([(.098, -.236), (.074, -.200), (.082, -.162)], 1, .007, .018)): F(q, sd, w, .75, d_)
    for _ in range(150):                                                                                                                                                            # мелкие морщинки вдоль складок челюсти и по спине
        if rg.random() < .62: u, o = rg.uniform(.02, .95), rg.uniform(.02, .24); g = rs(cr([(-.700, .640), (-.560, .752), (-.340, .822), (-.080, .822), (.140, .760), (.320, .636), (.452, .460)], 14), 100); i = int(u * 88); q = g[i:i + rg.integers(5, 11)]; q = q + nr(q) * o
        else: r, t = rg.uniform(.62, .80), rg.uniform(2.6, 4.9); v = t + np.linspace(0, rg.uniform(.06, .15), 6); q = np.stack([-.52 + r * 1.12 * np.cos(v), .27 + r * .98 * np.sin(v)], 1)
        lt = rg.random() < .4; p.ink(q, .0042 if lt else .0050, (.4, .6), B4 if lt else B0, rg.uniform(.35, .8), 12)
    x, y = .128, -.176; p.soft(blob(x, y, .024, rg, 8, .1, .8), .009, B0, .9); p.fill(blob(x, y, .0105, rg, 8, .1, 1.7, .5), INK); p.ink(cr([(x - .022, y + .012), (x - .012, y - .022), (x + .014, y - .018)], 8), .007)


def rim_lips(p, rg):
    """Тонкий мокрый край рта, не «рыбьи губы»."""
    for q, sd in ((UP, -1), (LO, 1)):
        t = np.linspace(0, 1, 140); r = rs(q, 140); e = nr(r) * sd; w = np.interp(t, [0, .12, .85, 1], [.040, .036, .046, .052]); o = r + e * w[:, None]; keep = p.clip; m = mask(p, np.vstack([r - e * .012, o[::-1]])); p.ink(o, .013, (.05, .05), n=140, wob=.25); p.clip = keep * m; p.put(np.ones((p.H, p.W), np.float32), (0, 0, p.W, p.H), LIP); p.air(o, .012, .008, LIPD, .85); p.air(r + e * (w * .55)[:, None], .010, .006, LIPL, .70)
        for i in rg.integers(2, 137, 70): j = int(np.clip(i + rg.integers(-3, 4), 0, 139)); s0, s1 = r[i], o[j]; k = rg.uniform(.3, 1); lt = rg.random() < .35; p.ink(np.array([s1, (s0 + s1) / 2, s1 + (s0 - s1) * k]), .0052, (0, .7), LIPL if lt else INK, rg.uniform(.4, .85), 10)
        p.clip = keep


def dead_eye(p, x, y, R):
    """Мёртвый глаз: мутная жёлтая плёнка, прожилки, без зрачка; запавшая глазница, старые веки."""
    rg = p.rg; c = np.array([x, y]); a = np.linspace(0, 2 * math.pi, 72); circ = lambda k, o=(0, 0), sq=1.0: c + np.array(o) * R + R * k * np.stack([np.cos(a), sq * np.sin(a)], 1)
    p.soft(circ(1.62, (0, .05)), R * .34, B0, .95); p.soft(circ(1.30), R * .16, INK, .75)
    for a0, a1, r0, w in ((18, 160, 1.36, .0095), (24, 150, 1.56, .0085), (34, 132, 1.76, .0075), (196, 340, 1.40, .0095), (205, 325, 1.60, .0080), (150, 205, 1.52, .0070), (-22, 22, 1.50, .0070)): v = np.radians(np.linspace(a0, a1, 16)); fold(p, c + R * r0 * np.stack([np.cos(v) * 1.02, np.sin(v) * .94], 1), -1, w, .65, .020, .55, .013)
    ringo = circ(1.20) + rg.normal(0, .0016, (72, 2)); p.ink(np.vstack([ringo, ringo[:3]]), .014, (0, 0), n=90, wob=.2); p.fill(ringo, LIP * .9); p.air(circ(1.10), .010, .006, LIPL, .55); [p.ink(c + R * np.array([(math.cos(t) * r0, math.sin(t) * r0) for r0 in (1.19, 1.02)]), .0050, (0, .6), a=.8) for t in rg.uniform(0, 6.28, 30)]
    p.fill(circ(1.02), INK); b = p.bb(p.px(circ(1.0)), 2); X, Y = p.grid(b); dx, dy = (X - x) / R, (Y - y) / R; r = np.hypot(dx, dy); n1, n2, g = (q[b[1]:b[3], b[0]:b[2]] for q in (p.f2, p.f3, p.n)); r2 = np.hypot(dx + .16, dy + .20) + .05 * n1
    col = np.stack([np.interp(r2, [0, .35, .70, .95, 1.25], v) for v in ((236, 222, 184, 126, 70), (214, 188, 142, 88, 44), (124, 78, 44, 26, 16))], -1).astype(np.float32); k = (.55 * ss(.1, 1.1, n2 + .10 * g) * (1 - ss(.55, .95, r)))[..., None]; col = col * (1 - k) + V(238, 230, 186) * k; col *= (1 + .05 * g)[..., None]; M, _ = p.pm(circ(.94), b); p.put(M, b, np.clip(col, 0, 255))
    keep = p.clip; m = mask(p, circ(.94)); p.clip = m if keep is None else keep * m; p.air(circ(.90, (.05, .10)), .016, .010, V(74, 40, 16), .55)
    for t in np.r_[rg.uniform(0, 6.28, 13)]:                                                            # засохшие прожилки от края к середине
        q = [np.array([math.cos(t), math.sin(t)]) * .94]
        for _ in range(4): t += rg.uniform(-.22, .22); q.append(np.array([math.cos(t), math.sin(t)]) * (np.hypot(*q[-1]) - rg.uniform(.07, .16)))
        q = c + np.array(q) * R; p.ink(cr(q, 5), .0050, (0, .8), V(128, 46, 24), rg.uniform(.55, .9)); p.ink(np.array([q[2], q[2] + rg.uniform(-.12, .12, 2) * R, q[2] + rg.uniform(-.24, .24, 2) * R]), .0032, (0, .8), V(128, 46, 24), .6)
    p.soft(c + R * (blob(-.30, -.30, .24, rg, 9, .22, .62, -.5)), R * .07, V(255, 250, 222), .62, .3); p.air(c + R * np.stack([.70 * np.cos(np.radians(np.linspace(20, 78, 10))), .70 * np.sin(np.radians(np.linspace(20, 78, 10)))], 1), .007, .005, V(246, 226, 160), .5); p.clip = keep
    lid = rs(cr([(-.84, -.60), (-.36, -.60), (.20, -.45), (.66, -.30), (1.02, -.17)], 10), 26); v = np.radians(np.linspace(-144, -9.5, 26)); top = np.stack([np.cos(v) * 1.13, np.sin(v) * 1.13], 1)[::-1]; q = c + R * np.vstack([lid, top]); p.fill(q, B2); p.soft(q, .006, B2, .7); p.air(c + R * (lid * (1, .55) + top[::-1] * (0, .45) + (0, .02)), .016, .008, B4, .60); p.ink(c + R * lid, .0140, (.08, .08)); p.air(c + R * (lid + (0, .11)), .014, .009, INK, .65)
    for u in np.linspace(.10, .90, 9): i = int(u * 25); p.ink(c + R * np.array([lid[i], lid[i] * .45 + top[25 - i] * .55]), .0050, (0, .7), a=.7)
    br = cr([(-1.36, -.62), (-.96, -1.10), (-.30, -1.26), (.42, -1.04), (1.02, -.62), (1.40, -.22)], 12); up_ = br + nr(br) * (-.44 * np.sin(np.linspace(.15, math.pi - .1, len(br))) ** .7)[:, None]; q = c + R * np.vstack([br, up_[::-1]]); p.soft(q, .010, B2, .9); p.air(c + R * (br * .45 + up_ * .55), .030, .011, B4, .95); fold(p, c + R * br, 1, .0150, .85, .026, .30, .012); p.ink(c + R * up_[3:-6], .0075, (.4, .5), a=.8)      # надбровье
    for u in np.linspace(.16, .84, 7): i = int(u * (len(br) - 1)); p.ink(c + R * np.array([br[i], br[i] * .55 + up_[i] * .45 + (.03, 0)]), .0052, (0, .7), a=.75)


def scar(p, rg):
    q = rs(cr([(-.640, -.360), (-.720, -.255), (-.750, -.120), (-.815, .010)], 14), 60); p.air(q, .030, .014, V(70, 18, 16), .75); p.ink(q, .021, (.25, .3)); p.ink(q, .0092, (.25, .3), V(188, 84, 76)); e = nr(q)
    for u in np.linspace(.12, .88, 7): i = int(u * 59); k = rg.uniform(.022, .032); s0, s1 = q[i] - e[i] * k + (0, rg.uniform(-.006, .006)), q[i] + e[i] * k; p.ink(np.array([s0, (s0 + s1) / 2, s1]), .0095, (.1, .1)); p.ink(np.array([s0, (s0 + s1) / 2, s1]) + (-.002, -.003), .0032, (.2, .2), V(214, 196, 166), .75); [p.fill(blob(*v, .0060, rg, 6, .1), INK) for v in (s0, s1)]
    for x, y, a, L in ((-.20, .905, 172, .12), (-.17, .925, 174, .16), (-.21, .945, 172, .10), (-1.05, .22, 70, .13), (-1.01, .20, 72, .17), (-.97, .21, 70, .11), (.385, .690, 120, .08), (.41, .695, 122, .10)): d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * L; q = np.array([(x, y), np.array([x, y]) + d * .5 + (.004, 0), np.array([x, y]) + d]); p.ink(q, .0095, (.3, .6)); p.ink(q + (.004, .001), .0040, (.3, .6), B4, .85)


THORNS = ((-.470, -.335, .030, 216), (-.925, -.300, .040, 208), (-.935, -.085, .046, 200), (-.560, -.235, .024, 212), (-1.120, -.175, .036, 200), (-1.190, .085, .042, 192), (-.985, .165, .036, 196), (-1.330, .270, .034, 186), (-1.455, .400, .026, 180), (-.880, .300, .028, 192), (-1.140, .700, .040, 168), (-.905, .765, .042, 164), (-1.340, .560, .030, 172), (-.690, .905, .034, 160), (-1.020, .870, .026, 164), (-.450, .935, .026, 158), (-.200, .985, .020, 158))


def thorn(p, x, y, r, ang, L=2.1):
    """Костяная бляшка с шипом, как у настоящего рыбы-футбола: круглое основание с бороздками, кривой шип назад."""
    rg = p.rg; c = np.array([x, y]); base = blob(x, y, r, rg, 12, .13); p.soft(base + (-.004, r * .42), .012, INK, .85); p.ink(np.vstack([base, base[:3]]), .0125, (0, 0), n=60, wob=.25); p.fill(base, B2 * 1.10); p.air(c + r * .72 * np.stack([np.cos(np.radians(np.linspace(195, 345, 12))), np.sin(np.radians(np.linspace(195, 345, 12)))], 1), r * .30, r * .14, B4, .85)
    for t in np.linspace(0, 6.28, 12)[:-1] + rg.uniform(-.15, .15, 11): p.ink(c + r * np.array([(math.cos(t) * k, math.sin(t) * k) for k in (.98, .52)]), .0052, (0, .7), a=.85)
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))]); e = np.array([-d[1], d[0]]); e = e if e[1] < 0 else -e; t = np.linspace(0, 1, 18); m = c + d * r * L * t[:, None] - e * r * .55 * (t[:, None] ** 2) + e * r * .10; h = r * .40 * (1 - t) ** .85; q = np.vstack([m + e * h[:, None], (m - e * h[:, None])[::-1]]); p.ink(np.vstack([q, q[:2]]), .0125, (0, 0), n=70, wob=.12); p.fill(q, V(176, 138, 96)); p.fill(np.vstack([m, (m - e * h[:, None])[::-1]]), V(104, 72, 48)); p.ink((m + e * h[:, None] * .55)[1:14], .0060, (.1, .5), V(246, 222, 182), .95); p.fill(blob(*(c - d * r * .22), r * .42, rg, 9, .15), V(116, 80, 53)); p.ink(c + r * .50 * np.stack([np.cos(np.radians(np.linspace(ang + 95, ang + 265, 12))), np.sin(np.radians(np.linspace(ang + 95, ang + 265, 12)))], 1) - d * r * .05, .0062, (.3, .3), a=.9)


def skin_dots(p, rg):
    """Бугорки, чувствительные точки цепочками (как у настоящего удильщика) и мелкая пыль."""
    n = 0
    for _ in range(1500):
        x, y = rg.uniform(-1.6, .5), rg.uniform(-.48, 1.0); i, j = int((y - p.o[1]) * p.u), int((x - p.o[0]) * p.u)
        if not (0 <= i < p.H and 0 <= j < p.W) or p.clip[i, j] < 1 or p.f3[i, j] < .15 or math.hypot(x - EYE[0], y - EYE[1]) < .19: continue
        r = rg.uniform(.004, .0125); a = np.linspace(.15, math.pi - .15, 8); p.ink(np.stack([x + r * np.cos(a), y + r * np.sin(a) * .9], 1), .0044, (.4, .4), INK, .85, 8, 0); a = a + math.pi; p.ink(np.stack([x + r * .7 * np.cos(a), y + r * .7 * np.sin(a)], 1), .0040, (.4, .4), B4, .7, 8, 0); n += 1
        if n > 260: break
    for q, m in (([(.070, -.205), (-.06, -.140 - .06), (-.27, -.160), (-.455, -.055), (-.61, .100), (-.715, .300)], 15), ([(-.29, -.23), (-.40, -.17), (-.56, -.055), (-.70, .09)], 9), ([(-.62, .765), (-.36, .862), (-.08, .866), (.17, .795), (.36, .655), (.475, .480)], 17), ([(-.72, -.40), (-.95, -.27), (-1.14, -.06), (-1.26, .17), (-1.40, .38), (-1.58, .42)], 14)):
        for x, y in rs(cr(q, 12), m) + rg.normal(0, .007, (m, 2)): r = rg.uniform(.0030, .0062); p.soft(blob(x, y + r * .7, r * 1.7, rg, 8, .2), .003, INK, .85, .2); p.fill(blob(x, y, r, rg, 7, .22), V(196, 158, 112)); p.fill(blob(x - r * .2, y - r * .3, r * .45, rg, 6, .1), V(240, 218, 180), .9)
    n = 1700; q = np.stack([rg.uniform(-1.7, .52, n), rg.uniform(-.50, 1.04, n)], 1); i = ((q[:, 1] - p.o[1]) * p.u).astype(int).clip(0, p.H - 1); j = ((q[:, 0] - p.o[0]) * p.u).astype(int).clip(0, p.W - 1); q = q[(p.f[i, j] + rg.normal(0, .5, n) > .6) & (np.hypot(q[:, 0] - EYE[0], q[:, 1] - EYE[1]) > .13)]; h = len(q) // 2; p.dots(q[:h], rg.uniform(.0026, .0058, h), V(196, 158, 116), rg.uniform(.16, .40, h)); k = len(q) - h; p.dots(q[h:], rg.uniform(.0014, .0028, k), V(244, 224, 190), rg.uniform(.45, .9, k))


# ---------- зубы-ножи ----------
def knife(p, b, ang, L, w, bend=0.0, tone=1.0, needle=False, clean=1.0):
    """Нож: спинка, лезвие со светлой кромкой, острый кончик, грязь у корня. ang: 0 — вправо, 90 — вниз."""
    rg = p.rg; b = np.array(b, float); d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))]); e = np.array([-d[1], d[0]]); s = 1 if bend >= 0 else -1; t = np.linspace(-.10, 1, 30); C = lambda t: b + d * L * np.asarray(t)[..., None] + e * bend * L * np.clip(np.asarray(t), 0, 1)[..., None] ** 2
    H = (lambda t: w * np.clip(1 - np.asarray(t), 0, 1.1) ** .82) if needle else (lambda t: w * np.where(np.asarray(t) < .50, 1 - .16 * np.clip(t, 0, 1), .92 * (np.clip(1 - np.asarray(t), 0, 1) / .50) ** .80)); h = H(t)[:, None]; m = C(t); l, r = m - e * h * (.78 if s > 0 else 1.0), m + e * h * (1.0 if s > 0 else .78); q = np.vstack([l, r[::-1]])      # выпуклая сторона — лезвие
    p.ink(q, .0205 if tone > .9 else .015, (0, 0), n=90, wob=.12); M, bb = p.pm(q); X, Y = p.grid(bb); T = ((X - b[0]) * d[0] + (Y - b[1]) * d[1]) / L; S = ((X - b[0]) * e[0] + (Y - b[1]) * e[1] - bend * L * np.clip(T, 0, 1) ** 2) / np.maximum(H(T), .0015); g = p.n[bb[1]:bb[3], bb[0]:bb[2]]
    k = ss(-.08, .62 - .25 * (clean - 1), T + .06 * g)[..., None]; col = IVR * (1 - k) + IV * k; sh = (ss(-.06, .10, S * s * -1 + .10 * g) * .80)[..., None]; col = col * (1 - sh) + IVS * (.55 + .45 * k) * sh; p.put(M, bb, col * tone); D = lambda c: V(*c) * tone                                                                                       # спинка в тени, лезвие светлое
    v = np.linspace(.02, .93, 22); lo = C(v) + e * s * (H(v) * .66)[:, None]; p.ink(lo, .0060 + .05 * w, (.15, .5), D((255, 253, 244)), .95, 22, .05); p.ink(C(v[:19]) - e * s * (H(v[:19]) * .10)[:, None], .0042, (.1, .6), D((104, 88, 70)), .75, 18)
    for _ in range(int(5 + 50 * w)): u0 = rg.uniform(-.8, .5) * -s * -1; a0 = rg.uniform(0, .5); v = np.linspace(a0, min(.92, a0 + rg.uniform(.15, .45)), 9); p.ink(C(v) + e * (H(v) * u0 * .8)[:, None], .0036, (.3, .7), D((96, 78, 60)), rg.uniform(.2, .5), 10)
    p.air(np.array([b - e * w * .8 - d * w * .2, b + e * w * .8 - d * w * .2]), .045, .020, V(70, 24, 16) * tone, .75); return b, d, e, w


def teeth(q, side, U, seed, spread, lens, lean, k0=.42, wk=.055, w0=.0135):
    """Хаотичный ряд вдоль губы q: у каждого зуба своя длина, наклон и толщина."""
    rg = np.random.default_rng(seed); r = rs(q, 400); e = nr(r) * side; o = []
    for k, u in enumerate(U):
        i = int(np.clip(u + rg.uniform(-.012, .012), 0, 1) * 399); n = math.degrees(math.atan2(e[i, 1], e[i, 0])); v = 90 * side; g = n + (((v - n + 180) % 360) - 180) * (lean + (.94 - lean) * float(ss(.58, .84, u)) * (side < 0)) + rg.uniform(-spread, spread); L = lens[k % len(lens)] * (k0 + (1 - k0) * min(1, u / .55)) * rg.uniform(.88, 1.14); o.append((r[i] + e[i] * rg.uniform(-.004, .014), g, L, w0 + wk * L * rg.uniform(.85, 1.2), rg.uniform(.04, .20) * rg.choice([-1, 1]), rg.random() < .45))
    return o


NEAR_U = teeth(UP, 1, (.055, .11, .165, .215, .28, .335, .39, .455, .51, .575, .63, .69, .755, .80, .865, .92, .97), 21, 24, (.14, .20, .09, .34, .15, .24, .42, .11, .29, .15, .46, .13, .22, .40, .12, .34, .20), .42)
NEAR_L = teeth(LO, -1, (.05, .105, .155, .215, .265, .325, .385, .44, .50, .565, .615, .68, .735, .80, .855, .915, .975), 34, 24, (.12, .24, .10, .30, .15, .40, .12, .27, .16, .46, .20, .33, .14, .52, .18, .42, .50), .40)
MID_U = teeth(UP, 1, np.linspace(.10, .95, 11), 5, 26, (.12, .18, .10, .22, .15), .5); MID_L = teeth(LO, -1, np.linspace(.08, .94, 11), 6, 26, (.14, .20, .11, .24, .16), .5); FAR_U = teeth(UP, 1, np.linspace(.13, .90, 12), 8, 18, (.10, .15, .08, .13), .6); FAR_L = teeth(LO, -1, np.linspace(.12, .90, 12), 9, 18, (.12, .17, .10, .15), .6)
STRAY = (((.462, .372), -58, .20, .0190, .16), ((.300, .560), -118, .15, .0165, -.14), ((-.180, .690), -74, .13, .0150, .12), ((.196, -.090), 52, .15, .0165, -.12), ((-.330, .012), 122, .12, .0145, .12))            # выросли куда попало, мимо десны


def gums(p, q, side, T):
    """Рваная десна: у корня каждого зуба надорванный валик, край губы сверху."""
    rg = p.rg; e = nr(q) * side; lim = side_of(p, q, side); a = np.linspace(0, 2 * math.pi, 26); full = 0, 0, p.W, p.H; mound = lambda b, d, e_, w: b + (np.cos(a) * w * 1.55 * (1 + .10 * np.sin(5 * a + b[0] * 40)))[:, None] * e_ + (np.sin(a) * w * 1.05)[:, None] * d - d * w * .15
    U = np.zeros((p.H, p.W), np.float32); m, bb = p.sm(q + e * .006, np.interp(np.linspace(0, 1, len(q)), [0, .08, .95, 1], [.016, .034, .038, .030]) * (1 + .22 * np.sin(np.linspace(0, 60, len(q))))); U[bb[1]:bb[3], bb[0]:bb[2]] = m
    for t in T: m, bb = p.pm(mound(*t)); y = slice(bb[1], bb[3]), slice(bb[0], bb[2]); U[y] = np.maximum(U[y], m)
    U = np.minimum(U, lim); d = cv2.distanceTransform((U < .5).astype(np.uint8), cv2.DIST_L2, 5) / p.u; p.clip = lim; p.put(np.clip((.0110 - d) * p.u + .5, 0, 1), full, INK); p.clip = None; p.put(U, full, GUM); p.clip = U
    n = np.interp(p.f3, [-2, 2], [0, 1])[..., None].astype(np.float32); p.put(np.full((p.H, p.W), .45, np.float32), full, GUMD * 1.4 * (1 - n) + V(150, 34, 38) * n); p.air(q + e * .001, .016, .010, GUMD, .95)
    for b, d_, e_, w in T:
        v = np.linspace(.2, math.pi - .2, 16); ar = lambda kx, ky: b + (np.cos(v) * w * kx)[:, None] * e_ + (np.sin(v) * w * ky)[:, None] * d_; p.air(ar(1.0, .52), w * .30, w * .16, GUML, .45); p.ink(ar(1.12, .62)[9:15], w * .17, (.4, .5), V(255, 208, 200), .85, 10); [p.ink(np.array([b + e_ * s_ * w * 1.5 + d_ * w * .45, b + e_ * s_ * w * 1.45 - d_ * w * .9]), .0062, (.2, .7), V(30, 2, 6)) for s_ in (-1, 1)]
    p.clip = None; p.ink(q, .0110, (.05, .02), wob=.2, n=120)


def jaw(p, q, side, near, mid): p.clip = side_of(p, q, side); [knife(p, b, g, L, w, c, .66, True) for b, g, L, w, c, n in mid]; o = sorted(near, key=lambda t: t[2]); R = [knife(p, b, g, L, w, c, 1.0, n) for b, g, L, w, c, n in o]; p.clip = None; gums(p, q, side, R)


def stray(p, I):
    for i in I: b, g, L, w, c = STRAY[i]; b_, d, e, w = knife(p, b, g, L, w, c); a = np.linspace(0, 2 * math.pi, 26); q = b_ + (np.cos(a) * w * 1.7)[:, None] * e + (np.sin(a) * w * 1.0)[:, None] * d - d * w * .25; low_ = q[(q - b_) @ d < w * .55]; p.ink(np.vstack([q[14:], q[:1]]), .013, (.1, .1)); p.fill(np.vstack([b_ + e * w * 1.6 + d * w * .2, q[13:], b_ + e * w * 1.6 + d * w * .2]), GUM); p.ink(q[16:23] + d * w * .18, w * .22, (.4, .5), GUML, .8, 10)


def up(p): jaw(p, UP, 1, NEAR_U, MID_U); stray(p, (3, 4)); warm(p, .14)
def low(p): jaw(p, LO, -1, NEAR_L, MID_L); stray(p, (0, 1, 2)); warm(p, .14)


def inside(p):
    """Глотка: мясо уходит в черноту; рёбра нёба, язык, дальние ряды зубов."""
    rg = p.rg; full = mask(p, np.vstack([UP - (0, .02), LO[::-1] + (0, .02)])); X, Y = p.grid((0, 0, p.W, p.H)); r = np.hypot(X + .60, (Y - .46) * 1.02); fade = 1 - ss(.50, .92, r); k = ss(.08, .36, r + .012 * p.n)[..., None]; c1 = V(12, 2, 4) * (1 - k) + V(88, 12, 20) * k; k2 = ss(.36, .85, r)[..., None]; col = c1 * (1 - k2) + V(16, 4, 5) * k2; p.put(full * fade, (0, 0, p.W, p.H), col); p.clip = full * fade
    for r0 in np.linspace(.18, .80, 10): a = np.linspace(-1.25, .35, 34); q = np.stack([-.60 + r0 * np.cos(a), .46 + r0 * np.sin(a)], 1); p.ink(q, .013, (.25, .25), V(20, 2, 5), .9); p.ink(q + (.008, .002), .0050, (.3, .3), V(160, 38, 44), .5)
    p.clip = full; [knife(p, b, g, L, w, c, .40, True) for b, g, L, w, c, n in FAR_U + FAR_L]
    t = cr([(-.61, .535), (-.48, .530), (-.31, .545), (-.12, .530), (.05, .475), (.17, .400)], 12); n = len(t); w = np.interp(np.linspace(0, 1, n), [0, .3, .75, 1], [.075, .082, .056, .010]); e = nr(t); q = np.vstack([t - e * w[:, None], (t + e * w[:, None])[::-1]]); p.ink(np.vstack([q, q[:3]]), .018, (0, 0), n=120); p.fill(q, V(104, 22, 30)); p.clip = full * mask(p, q); p.air(t + e * (w * .6)[:, None], .035, .014, V(44, 5, 12), .85); p.air(t - e * (w * .55)[:, None], .014, .008, V(190, 82, 84), .55); p.ink(t[4:-6], .0075, (.2, .5), V(36, 2, 8)); p.ink((t - e * (w * .62)[:, None])[8:-10], .0060, (.4, .6), V(248, 190, 184), .75)
    for _ in range(60): i = rg.integers(3, n - 8); v = t[i] + e[i] * w[i] * rg.uniform(-.75, .75); p.fill(blob(*v, rg.uniform(.003, .0055), rg, 6, .1), V(168, 62, 68), .8)
    p.clip = None


# ---------- плавники, бахрома, удочка ----------
FIN = dict(body=V(94, 62, 40), tip=V(150, 106, 68), root=V(26, 17, 12), pale=V(230, 194, 146), mid_=V(150, 102, 60), bone=V(122, 84, 56), rim=RIM)


def ontop(x): T = np.array(TOP)[6:]; return float(np.interp(-x, -T[:, 0], T[:, 1]))


def back(p):
    """Хвост, спинной и нижний плавники, бахрома по челюсти."""
    x = np.linspace(-1.00, -1.40, 8); B = np.array([(v, ontop(v) + .03) for v in x]); A = np.radians(np.linspace(-112, -158, 8)); web(p, B, B + np.stack([np.cos(A), np.sin(A)], 1) * np.array((.20, .27, .30, .29, .30, .26, .25, .19))[:, None], 5, 10, ((2, .5, .60, .018), (5, .5, .55, .015)), .024, .045, tears=(.12, .34), **FIN)
    B = np.array([(-1.24, .80), (-1.31, .755), (-1.375, .70), (-1.435, .645), (-1.49, .60)]); A = np.radians(np.linspace(108, 146, 5)); web(p, B, B + np.stack([np.cos(A), np.sin(A)], 1) * np.array((.17, .24, .26, .23, .18))[:, None], 6, 10, (), .022, .04, tears=(.12, .30), **FIN)
    n = 9; B = np.stack([np.full(n, -1.655) - .02 * np.sin(np.linspace(0, math.pi, n)), np.linspace(.315, .525, n)], 1); A = np.radians(np.linspace(-138, -222, n)); web(p, B, B + np.stack([np.cos(A), np.sin(A)], 1) * np.array((.36, .47, .50, .46, .52, .47, .50, .44, .34))[:, None], 7, 11, ((2, .5, .5, .020), (6, .5, .6, .022)), .026, .07, tears=(.26, .58), **FIN)
    rg = p.rg; b = rs(cr(BOT, 16), 400)
    for u, L in ((.985, .07), (.945, .11), (.905, .08), (.868, .13), (.832, .09), (.798, .14), (.762, .10), (.728, .13), (.692, .08), (.658, .12), (.622, .09), (.585, .11), (.548, .07)):                     # лоскутки кожи, как у морского чёрта
        i = int(u * 399); o = b[i]; w = .016 + .06 * L; e = nr(b)[i]; e = e if e @ (o - CORE) > 0 else -e; d = e * .75 + (-.18, .55); d /= np.hypot(*d); m = cr([o - d * .03, o + d * L * .5 + (.010, 0), o + d * L * 1.0 + (-.012, 0)], 9); h = w * np.interp(np.linspace(0, 1, len(m)), [0, .45, .8, 1], [.7, 1, .62, .0]) * (1 + .18 * np.sin(np.linspace(0, 11, len(m)) + u * 50)); n_ = nr(m); q = np.vstack([m - n_ * h[:, None], (m + n_ * h[:, None])[::-1]]); p.ink(np.vstack([q, q[:2]]), .016, (0, 0), n=60, wob=.2); p.fill(q, B2); p.fill(np.vstack([m, (m + n_ * h[:, None])[::-1]]), B1); p.ink(m, .0050, (.1, .6)); p.ink((m - n_ * h[:, None] * .7)[3:-3], .0052, (.3, .5), RIM, .8)


def far(p): dead_eye(p, .098, -.300, .080); warm(p, .14)                                    # второй глаз выглядывает из-за лба


def paw(p):
    """Грудной плавник: короткая культя и веер лучей."""
    n = 12; A = np.radians(np.linspace(158, 262, n)); o = np.array([-1.005, .500]); B = o + np.stack([np.cos(A) * .085, -np.abs(np.sin(A)) * 0 + np.where(np.sin(A) > 0, -np.sin(A), -np.sin(A)) * .085], 1); D = np.stack([np.cos(A), -np.sin(A)], 1); T = B + D * np.array((.24, .30, .33, .35, .36, .37, .36, .36, .34, .32, .28, .22))[:, None]
    p.soft(np.vstack([B, T[::-1]]) + (.02, .05), .030, V(5, 3, 2), .75); web(p, B, T, 9, 9, ((3, .5, .60, .020), (7, .5, .55, .018)), .022, .055, tears=(.08, .22), **FIN); c = blob(o[0] + .045, o[1] - .005, .098, p.rg, 12, .10, .95); p.soft(c, .016, B2, 1.0, .25); p.air(cr([o + (-.05, -.075), o + (.01, -.098), o + (.09, -.080), o + (.135, -.03)], 8), .024, .012, B4, .65); p.air(cr([o + (-.03, .06), o + (.05, .080), o + (.13, .04)], 8), .034, .016, B0, .9)
    for k, (x, sg) in enumerate(((-.052, 1), (-.020, 1), (.018, 1), (.062, 1), (.112, 1))): fold(p, [o + (x + .030, -.088 + .008 * k), o + (x - .006, -.030), o + (x - .004, .030), o + (x + .034, .080 - .006 * k)], 1, .0085, .7, .020, .5, .012)


def lure(p, c=LAMP, r=.080):
    """Удочка изо лба: тонкий мясистый прут, на конце светится приманка."""
    rg = p.rg; q = rs(cr([(-.004, -.345), (-.040, -.480), (-.012, -.625), (.105, -.735), (.262, -.762), (.392, -.712), (.462, -.622)], 16), 120); n = len(q); t = np.linspace(0, 1, n); w = np.interp(t, [0, .05, .16, 1], [.082, .062, .038, .021]) * (1 + .07 * np.sin(t * 70)); e = nr(q); e = e * (1 if e[60, 1] < 0 else -1)
    m, bb = p.sm(q, w + .020); p.put(m, bb, INK); m, bb = p.sm(q, w); p.put(m, bb, B2); full = np.zeros((p.H, p.W), np.float32); full[bb[1]:bb[3], bb[0]:bb[2]] = m; p.clip = full; p.air(q - e * (w * .42)[:, None], .016, .007, B0, .9); p.air(q + e * (w * .22)[:, None], .009, .005, B4, .75)
    for i in range(3, n - 4, 5): k = q[i] + e[i] * w[i] * .5, q[i] - e[i] * w[i] * .5; mid = (k[0] + k[1]) / 2 + (q[i + 1] - q[i]) * .9; p.ink(cr([k[0], mid, k[1]], 6), .0058, (.1, .4), a=.85)
    p.clip = None; p.ink(q[6:] + (e * (w * .46)[:, None])[6:], .0052, (.05, .1), RIM, .85, 90)
    for i, L in ((14, .030), (26, .024), (41, .028), (57, .022), (74, .026), (90, .020)): d = e[i] * (1 if i % 2 else -1); k = np.array([q[i] + d * w[i] * .4, q[i] + d * (w[i] * .5 + L * .6) + (.004, 0), q[i] + d * (w[i] * .5 + L)]); p.ink(k, .0165, (0, .9), wob=0); p.ink(k, .0080, (0, .9), B3, wob=0)
    lamp(p, np.array(c), r)


def lamp(p, c, r):
    """Огонёк: живая капля — золото у горлышка, белый жар внизу, прожилки, усики со светом."""
    rg = p.rg; a = np.linspace(0, 2 * math.pi, 70); X, Y = p.grid((0, 0, p.W, p.H)); d = np.hypot(X - c[0], Y - c[1] - r * .1)
    for R_, k in ((2.7, .055), (2.0, .10), (1.45, .22)): p.put(np.clip((r * R_ - d) * p.u + .5, 0, 1), (0, 0, p.W, p.H), V(255, 176, 60), k)
    q = np.stack([c[0] + r * np.sin(a) * (1 - .30 * np.cos(a) * (np.cos(a) > 0)), c[1] - r * 1.06 * np.cos(a) - r * .22 * np.maximum(np.cos(a), 0) ** 3], 1); p.ink(np.vstack([q, q[:2]]), .024, (0, 0), wob=.05, n=90); m, bb = p.pm(q); X, Y = p.grid(bb); v = (Y - c[1]) / r; g = p.n[bb[1]:bb[3], bb[0]:bb[2]]; k = np.clip(ss(-1.15, .35, v + .06 * g), 0, 1)[..., None]; col = V(196, 112, 22) * (1 - k) + V(255, 220, 106) * k; k = ss(-.25, .80, v + .06 * g)[..., None]; p.put(m, bb, col * (1 - k) + V(255, 253, 232) * k); f = np.zeros((p.H, p.W), np.float32); f[bb[1]:bb[3], bb[0]:bb[2]] = m; p.clip = f
    for _ in range(26): y = rg.uniform(-1.0, .9); x0 = rg.uniform(-.9, .3); L = rg.uniform(.25, .7); p.ink(cr([c + r * np.array([x0, y]), c + r * np.array([x0 + L / 2, y + .07]), c + r * np.array([x0 + L, y + .02])], 5), .0038, (.4, .6), V(160, 84, 12), rg.uniform(.35, .8) * (1 if y < .2 else .45))
    p.air(np.array([c + r * np.array(v) for v in ((-.62, -.30), (-.66, .10), (-.44, .52))]), .014, .005, V(255, 255, 250), .9); p.clip = None; b = c + (0, -r * 1.10)
    for a_ in (-62, -26, 8, 40, 68): d = np.array([math.sin(math.radians(a_)), math.cos(math.radians(a_))]); k = cr([b + (0, -.012), b + d * r * .42, b + d * r * .80 + (d[0] * .010, .004)], 8); p.ink(k, .030, (0, .9), wob=0); p.ink(k, .017, (0, .9), B2, wob=0); p.ink(k + (-.002, 0), .0045, (.1, .8), RIM, .8)
    for x, L, s_ in ((-.46, .080, -1), (-.16, .125, -1), (.16, .105, 1), (.46, .070, 1)): s0 = c + r * np.array([x, .96]); k = cr([s0, s0 + (s_ * .010, L * .35), s0 + (s_ * .004, L * .7), s0 + (s_ * .016, L)], 8); p.ink(k, .0115, (0, .5), INK); p.ink(k, .0062, (0, .5), V(255, 204, 100)); p.fill(blob(*k[-1], .0075, rg, 7, .05), V(255, 244, 196))


LAYERS = ("back", "far", "lure", "inside", "skin", "paw", "low", "up"); SKIN = (0, 2)      # какие слои перед шарами — тело (преграда для шаров)
def layers(u, seed=11, keep=True): return cached("angler", __file__, u, seed, lambda k: (lambda p: (globals()[k](p), p)[1])(Pt(u, BOX, seed)), LAYERS, keep)


def pose(L, u, jaw=0.0, nod=0.0, sway=0.0):
    """Слои за шарами и перед шарами. jaw — челюсть вверх, nod — голова вверх, sway — удочка (градусы). Наклон и сдвиг всей рыбы — в stamp(turn=, move=)."""
    b = lambda k: RIG.bend(L[k], u, jaw, nod); A_ = [b("back"), b("inside")]; B_ = [b("far"), RIG.spin(RIG.spin(L["lure"], u, nod), u, sway, (-.01, -.36)), b("skin"), b("paw"), RIG.spin(L["low"], u, jaw), RIG.spin(L["up"], u, nod)]; return A_, B_


def stamp(f, im, u, c, R, a=1.0, turn=0.0, move=(0, 0)): return RIG.stamp(f, im, u, c, R, a, turn, CORE, move)


def look(u=560, f="out/s2d07/angler_look.png", turn=0.0, **kw):
    import time; from PIL import Image; t = time.time(); L = layers(u); A, B = pose(L, u, **kw); h, w = A[0].shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; d = np.abs(np.hypot((xx + .5) / u + BOX[0], (yy + .5) / u + BOX[1]) - 1.004); bg = np.repeat((np.clip((.0052 - d) * u + .5, 0, 1) * 255)[..., None], 3, 2).astype(np.float32)
    for q in A + B: stamp(bg, q, u, (-BOX[0] * u, -BOX[1] * u), u, 1.0, turn)
    im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)); im.save(f); print(im.size, round(time.time() - t, 1), "c"); return im


if __name__ == "__main__": g = [float(v) for v in sys.argv[1:]] + [0] * 4; look(int(g[0]) if len(sys.argv) > 1 else 560, jaw=g[1], nod=g[2], turn=g[3])
