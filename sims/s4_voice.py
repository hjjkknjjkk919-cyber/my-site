"""Голоса ролика «Зубастый» — в формате лучших роликов ниши (замер 24.12.2026, PUBLISH.md «Звук: лучшие против слабых»):
сухо, между звуками тишина, тело звука низкое и мягкое (большая часть силы ниже 700 Гц), громче там, где больше шаров. Мелодий и фона нет.
У каждой сцены свои голоса, чужие брать нельзя (сторож — s4_sound.py twins)."""
import math
import numpy as np
from s3_sound import SR, lp
from sound_kit import foley, pitch, trim

rg = np.random.default_rng(11)


def modes(f, parts, att=.0015, dur=None):
    """Звон тела: (частота во сколько раз выше, громкость, затухание с)."""
    T = dur or min(1.6, 7 * max(q[2] for q in parts)); t = np.arange(int(T * SR)) / SR; s = sum(a * np.sin(2 * np.pi * f * r * t + rg.uniform(0, .5)) * np.exp(-t / d) for r, a, d in parts if f * r < 14000); s *= np.sin(np.minimum(t / att, 1) * np.pi / 2) ** 2; return fade(s)


def fade(s, sec=.012): s = np.array(s, float); k = min(int(sec * SR), len(s) // 3); s[-k:] *= np.linspace(1, 0, k) ** 2; return s


def hiss(lo, hi, tau, att=.001, dur=None):
    """Шорох в полосе."""
    t = np.arange(int((dur or 7 * tau) * SR)) / SR; x = rg.normal(0, 1, len(t)); x = lp(x, hi) - lp(x, lo); return fade(x / x.std() * .33 * np.exp(-t / tau) * np.clip(t / att, 0, 1))


def glide(F, env):
    """Тон с плывущей высотой F (по отсчётам) и огибающей."""
    ph = 2 * np.pi * np.cumsum(F) / SR; return fade((np.sin(ph) + .22 * np.sin(2 * ph) + .07 * np.sin(3 * ph)) * env)


def late(a, sec): return np.r_[np.zeros(int(sec * SR)), a]


def mix(*a):
    o = np.zeros(max(map(len, a)))
    for q in a: o[: len(q)] += q
    return o


def live(kind, j, semi=0.0, dur=.2, lo=60, hi=9000):
    """Живая запись CC0, сдвинутая на semi полутонов."""
    s = trim(pitch(np.asarray(foley()[kind][j], float), semi))[: int(dur * SR)]; s = lp(s - lp(s, lo), hi); s = fade(s); return s / max(1e-9, np.abs(s).max())


# ---------------- №1 «Пасть»: пустое дерево и ореховая скорлупа ----------------
def knock(f0, v):
    """Шар стукнул о шар или десну: костяшкой по пустой деревянной шкатулке. Каждый удар чуть другой, слабый глуше; сверху сухое касание — чтобы не было глухо."""
    q = rg.uniform(.45, 1.25, 9); d = np.exp(rg.normal(0, .035, 9)); f0 = f0 * math.exp(rg.normal(0, .09)); P = ((1, .85, .021), (1.63, 1.0, .016), (1.97, .85, .014), (2.41, .65, .011), (3.17, .42, .008), (4.7, .36 * v, .0055), (6.9, .30 * v, .0042), (9.8, .22 * v, .0032), (14.1, .14 * v, .0024))
    return mix(modes(f0, [(r * e, a * g, t) for (r, a, t), e, g in zip(P, d, q)], .0022 - .0012 * v, .17), (.10 + .34 * v) * hiss(1100, 9500, .0021, .0004), .26 * v * live(("wood", "stone", "marble")[int(rg.integers(3))], int(rg.integers(6)), float(rg.uniform(-7, 2)), .06, 300, 9000))


def nut(f, v):
    """Скорлупа треснула: два-три сухих надлома и короткий деревянный отзвук."""
    f = f * math.exp(rg.normal(0, .10)); o = [mix(.62 * modes(f, ((1, 1, .013), (1.52, .55, .009), (2.36, .36, .006), (3.7, .22, .004), (6.2, .12, .003)), .0009, .09), .66 * hiss(1500, 10500, .0030, .0004))]; t = 0
    for k in range(int(rg.integers(2, 4))): t += rg.uniform(.004, .012); o.append(late((.62 - .13 * k) * mix(.5 * modes(f * rg.uniform(1.15, 1.7), ((1, 1, .008), (1.9, .4, .004)), .0008, .05), .80 * hiss(1800, 11000, .0022, .0004)), t))
    return mix(*o) * (.6 + .4 * v)


def crumb(f, v):
    """Та же скорлупа для большой толпы, но без верха (приказ 24.12.2026: «убери резкое шипение… сделай мягче»): хруст остаётся в середине, а выше 2,5 кГц почти тихо, поэтому тысячи вместе не шипят."""
    s = nut(f, v); s = lp(lp(s, 2300), 2600); n = min(len(s), int(.0012 * SR)); s[:n] *= np.linspace(0, 1, n); return s * 1.25


def jaw(big):
    """Челюсть сошлась: две толстые колоды — «клом», низ мягкий; чем больше шаров, тем тяжелее."""
    n = int(.34 * SR); t = np.arange(n) / SR; low = np.sin(2 * np.pi * ((92 - 14 * big) * t + 1.9 * (1 - np.exp(-t / .016)))) * np.exp(-t / (.045 + .035 * big)) * np.clip(t / .003, 0, 1); return mix(.56 * fade(low), .70 * modes(236 - 40 * big, ((1, 1, .024), (1.46, .7, .017), (2.2, .42, .012), (3.4, .22, .007), (6.1, .10, .004)), .0018, .2), .20 * hiss(400, 5200, .011, .0015))


def creak(sec, f0=26.0, f1=74.0):
    """Скрип: дерево тянут всё сильнее — щелчки волокон всё чаще, короткие и глухие, с живой неровностью."""
    n = int(sec * SR); o = np.zeros(n + SR // 4); t = 0.0
    while t < sec:
        k = t / sec; f = f0 * (f1 / f0) ** k; a = (.25 + .75 * k) * rg.uniform(.6, 1); g = modes(310 + 260 * k + rg.normal(0, 14), ((1, 1, .007), (1.9, .55, .005), (3.1, .25, .003)), .0008, .05) * a; i = int(t * SR); o[i:i + len(g)] += g[: len(o) - i]; t += (1 / f) * rg.uniform(.82, 1.22)
    return o


def tooth(k):
    """Зуб вылетел: пробка из дерева — «пок», каждый следующий чуть выше и туже."""
    n = int(.12 * SR); t = np.arange(n) / SR; f = (215 + 17 * k) * (1 + .9 * (1 - np.exp(-t / .016))); return mix(.9 * glide(f, np.exp(-t / .021) * np.clip(t / .0012, 0, 1)), .30 * live("cork", k % 2, -7 + .5 * k, .10, 120, 5200), .22 * hiss(700, 3600, .006))


def boom():
    """Пасть лопнула: мягкий глубокий удар и выдох."""
    n = int(.9 * SR); t = np.arange(n) / SR; low = np.sin(2 * np.pi * (47 * t + 4.2 * (1 - np.exp(-t / .034)))) * np.exp(-t / .16) * np.clip(t / .003, 0, 1); return mix(fade(low, .1), .30 * hiss(120, 1500, .055, .004), .20 * late(hiss(900, 5200, .10, .03), .02))


# ---------------- №2 «Только меньших»: резина, кожа барабана и глоток ----------------
def tom(r, v):
    """Мячик отскочил: натянутая кожа, чем крупнее, тем ниже (босс — большой барабан)."""
    f = 292 * (29 / r) ** .42; q = .024 + .062 * min(1, r / 190); n = int(min(.9, 6 * q) * SR); t = np.arange(n) / SR; F = f * (1 + (.20 + .25 * v) * np.exp(-t / .016)); ph = 2 * np.pi * np.cumsum(F) / SR; s = np.sin(ph) * np.exp(-t / q) + .34 * v * np.sin(1.593 * ph) * np.exp(-t / (q * .5)) + .20 * v * np.sin(2.136 * ph) * np.exp(-t / (q * .34)); return fade(mix(s * np.clip(t / (.0042 - .0022 * v), 0, 1), .26 * v * hiss(700, 6500, .0028, .0004), .20 * v * live("slime", int(rg.integers(4)), float(rg.uniform(-3, 4)), .05, 300, 8000)), .03)


def hoop(r, v):
    """О белый круг: тонкий тростниковый обруч — короткое «ток»."""
    f = 520 * (29 / r) ** .30; return mix(modes(f, ((1, 1, .024), (2.41, .34 * v, .010), (4.2, .12 * v, .005)), .0016, .15), .10 * v * hiss(900, 4000, .002))


def gulp(r, big):
    """Глоток: губы сомкнулись, «глык» вниз и вверх, крупный — ниже и дольше. Тон чистый, живая запись глотка едва подмешана."""
    f = 455 * (29 / r) ** .52; T = .085 + .11 * min(1, r / 190); n = int(T * 2.1 * SR); t = np.arange(n) / SR; k = t / T; F = f * (1.45 - .85 * np.sin(np.pi * np.clip(k, 0, 1)) + .75 * np.clip(k - .55, 0, .8)); e = np.clip(t / .004, 0, 1) * np.exp(-np.maximum(0, t - .55 * T) / (.26 * T)); return mix(.92 * glide(F, e), .15 * live("gulp", 1 if r < 75 else 0, float(np.clip(8 - 13 * math.log2(max(1, r / 29)) / 2.7, -6, 8)), .13, 90, 2600), .22 * hiss(900, 5200, .0026, .0004))


def mark(n):
    """Число выросло: мягкая колотушка; чем больше число, тем выше — слышно, как он набирает."""
    S = (0, 2, 4, 7, 9); k = int(round(11 * math.log2(n / 2) / math.log2(500))); w = .060 + .110 * min(1, k / 11); m = 50 + 12 * (k // 5) + S[k % 5]; f = 440 * 2 ** ((m - 69) / 12); return mix(modes(f, ((1, 1, w), (2.0, .20, w * .6), (3.0, .07, w * .4), (3.93, .22, w * .34), (9.2, .07, .012)), .0022, .9), .05 * hiss(1500, 7000, .002, .0004))


def ready():
    """1 000: теперь босс по зубам — две ступеньки вверх и ясный отзвук."""
    f = lambda m: 440 * 2 ** ((m - 69) / 12); q = ((1, 1, .22), (2.0, .20, .10), (2.76, .10, .06)); return mix(.8 * modes(f(74), q, .003, .9), late(modes(f(81), q, .003, 1.1), .10))


def feast():
    """Проглотил босса: вдох, тяжёлый глоток."""
    n = int(.62 * SR); t = np.arange(n) / SR; F = np.interp(t, (0, .10, .26, .44, .62), (190, 128, 62, 104, 74)); e = np.interp(t, (0, .012, .30, .46, .62), (0, .9, 1, .45, 0)); return mix(glide(F, e), .55 * late(live("gulp", 0, -8, .30, 40, 3000), .05), .26 * hiss(250, 1900, .07, .02), .35 * late(hiss(300, 1400, .02, .004), .24))


def munch(k):
    """Дожёвывает: мягкое «хрум»."""
    return mix(.7 * modes(150 + 14 * k, ((1, 1, .026), (1.7, .5, .016)), .003, .16), .30 * hiss(500, 3400, .016, .002), .20 * late(hiss(800, 4200, .010, .001), .028))


def slurp(sec):
    """Втягивает круг, как лапшу: мокрый шорох бежит вверх и дрожит, под ним тонкий свист, в конце — «чмок»."""
    n = int(sec * SR); t = np.arange(n) / SR; k = t / sec; x = rg.normal(0, 1, n); a, b, c = (lp(x, hi) - lp(x, lo) for lo, hi in ((420, 1300), (900, 2600), (1900, 5200))); w = [np.interp(k, q, y) for q, y in (((0, .5, 1), (1, .4, 0)), ((0, .5, 1), (.3, 1, .5)), ((0, .6, 1), (0, .3, 1)))]; s = sum(u / u.std() * v for u, v in zip((a, b, c), w)) * .20; s *= (.55 + .45 * np.sin(2 * np.pi * np.cumsum(14 + 22 * k) / SR)) * np.clip(t / .03, 0, 1); F = 250 * 4.6 ** (k ** 1.2); y = glide(F, .34 * np.clip(t / .05, 0, 1) * (.7 + .3 * np.sin(2 * np.pi * 17 * t))); m = int(.10 * SR); q = np.arange(m) / SR; smack = mix(.9 * glide(330 * (1 + 1.4 * q / .03 * np.exp(-q / .03)), np.exp(-q / .020)), .5 * live("kiss", 0, -3, .12, 150, 6000)); return mix(fade(s) + y, late(smack, sec))


def swallow_all(sec):
    """Рот накрывает экран: тёплая волна вниз и тишина."""
    n = int(sec * SR); t = np.arange(n) / SR; k = t / sec; x = rg.normal(0, 1, n); a, b = lp(x, 520) - lp(x, 90), lp(x, 1900) - lp(x, 380); s = (a / a.std() * k + b / b.std() * np.sin(np.pi * k) * .5) * .24 * np.sin(np.pi * np.clip(k, 0, 1) ** 1.6) ** 1.2; F = 118 * (1 - .62 * k); return mix(fade(s, .05), glide(F, .8 * np.sin(np.pi * k ** 1.5)))


# ---------------- №3 «Клин»: лопаются пузырьки, стеклянные бусины, плитка, тяжёлый упор ----------------
_POP = (694, 1266, 898, 562, 1052, 430, 839, 840)


def plop(f, v, up=1.0, tau=.0125):
    """Чистый хлопок пузырька: короткий круглый тон, который прыгает вверх, и сухая живая искорка сверху."""
    n = int(max(.05, 5 * tau) * SR); t = np.arange(n) / SR; F = f * (1 + .50 * up * (1 - np.exp(-t / .010))); j = int(np.argmin([abs(math.log2(f * 1.35 / q)) + .25 * rg.random() for q in _POP])); return mix(glide(F, np.exp(-t / tau) * np.clip(t / .0010, 0, 1)), .50 * v * live("pop", j, 12 * math.log2(f * 1.35 / _POP[j]), .045, 250, 8500), .13 * v * hiss(2200, 9000, .0016, .0003))


def one_two(f, v=1.0):
    """Раздавили один — вылетели два: «пок» и сразу «плик-плик» вверх."""
    n = int(.05 * SR); t = np.arange(n) / SR; k = glide(f * .74 * (1 + .7 * np.exp(-t / .007)), np.exp(-t / .013) * np.clip(t / .0010, 0, 1)); return mix(.80 * k, .22 * v * hiss(900, 6000, .0030, .0005), late(.95 * plop(f, v), .058), late(.85 * plop(f * 1.335, v), .058 + rg.uniform(.060, .074)))


def bead(v):
    """Стеклянная бусина о бусину: короткое прозрачное «тинь», без звона."""
    f = 780 * math.exp(rg.normal(0, .17)); q = rg.uniform(.6, 1.3, 5); return mix(modes(f, ((1, 1.0 * q[0], .0135), (1.62, .40 * q[1], .0100), (2.71, .34 * q[2], .0075), (4.6, .20 * q[3] * v, .0050), (7.3, .10 * q[4] * v, .003)), .0010, .11), .30 * v * live("marble", int(rg.integers(14)), float(rg.uniform(-6, 0)), .05, 500, 9000))


def tile3(v, f=None):
    """Бусина о плитку круга: фарфоровое «цок»."""
    f = f or 580 * math.exp(rg.normal(0, .12)); return mix(modes(f, ((1, 1, .019), (1.79, .60, .014), (3.05, .34, .009), (5.2, .20 * v, .006), (8.1, .10 * v, .004)), .0009, .16), .34 * v * live("cup", int(rg.integers(3)), float(rg.uniform(-5, 0)), .08, 350, 8000))


def stopper(side, g):
    """Клин лёг на упор — фарфоровый метроном: «тик» справа, «так» слева, под ним мягкий вес."""
    n = int(.30 * SR); t = np.arange(n) / SR; b = 1.335 if side > 0 else 1.0; low = np.sin(2 * np.pi * np.cumsum(82 + 60 * np.exp(-t / .016)) / SR) * np.exp(-t / (.040 + .025 * g)) * np.clip(t / .0025, 0, 1); return mix(.78 * fade(low, .05), .80 * modes(430 * b, ((1, 1, .026), (1.52, .42, .017), (2.74, .30, .011), (5.1, .12, .005)), .0010, .2), .16 * hiss(900, 6500, .0030, .0006), .22 * live("cup", 0, -4 + (3 if side > 0 else 0), .1, 400, 8000))


def shatter():
    """Круг лопнул: глубокий мягкий удар и три фарфоровых надлома подряд."""
    n = int(1.0 * SR); t = np.arange(n) / SR; low = np.sin(2 * np.pi * (43 * t + 3.4 * (1 - np.exp(-t / .040)))) * np.exp(-t / .19) * np.clip(t / .003, 0, 1); o = [fade(low, .1)]
    for k, d in enumerate((.0, .021, .047)): o.append(late((.80 - .14 * k) * mix(modes((760, 1010, 890)[k], ((1, 1, .028), (1.41, .7, .020), (2.27, .5, .013), (3.9, .3, .008), (6.4, .16, .005)), .0008, .22), .5 * live("plate", (1, 7, 5)[k], -3, .16, 350, 9000)), d))
    return mix(*o)


def sweep3(sec, side):
    """Быстрый взмах: мягкий воздух, без свиста."""
    n = int(sec * SR); t = np.arange(n) / SR; k = t / sec; x = rg.normal(0, 1, n); a = lp(x, 760) - lp(x, 170); return fade(a / a.std() * .30 * np.sin(np.pi * k ** 1.3) ** 2, .02) + .30 * glide((150 if side < 0 else 172) * (1 + .5 * np.sin(np.pi * k)), np.sin(np.pi * k) ** 2)


def gold():
    """Золотой шар вырос, сжался и сел на клин: «вуп» и круглое «ток»."""
    n = int(.46 * SR); t = np.arange(n) / SR; F = np.interp(t, (0, .11, .46), (260, 470, 1040)); e = np.interp(t, (0, .03, .11, .37, .46), (0, .7, 1, .30, 0)); return mix(.80 * glide(F, e), late(.8 * tile3(.6, 784), .465))


# ---------------- №4 «Лопасти»: мягкая клавиатура — клавиша, тяжёлый пробел, защёлка, храповик ----------------
def clack(v=1.0, f=2250.0, tau=.0027):
    """Щёлк пластика: три коротких призвука и капля шороха — ясно, но без шипения."""
    f = f * math.exp(rg.normal(0, .07)); q = rg.uniform(.7, 1.25, 3); return mix(v * modes(f, ((1, 1.0 * q[0], tau), (1.44, .75 * q[1], tau * .8), (2.07, .42 * q[2], tau * .6)), .0004, .03), .42 * v * hiss(2400, 6200, .0011, .0003))


def keycap(f, v=1.0, rel=True):
    """Клавиша: мягкое короткое «ток» с пластиковым щелчком и чуть погодя тихий щелчок отпускания — по нему и слышно, что это клавиатура."""
    f = f * math.exp(rg.normal(0, .030)); down = mix(.84 * modes(f, ((1, 1, .016), (1.58, .42, .010)), .0014, .11), .40 * clack(v))
    if not rel: return down
    return mix(down, late(mix(.26 * modes(f * 1.62, ((1, 1, .008),), .0010, .05), .24 * clack(v, 2750, .0020)), rg.uniform(.052, .070)))


def spacebar(v=1.0, f=112.0):
    """Раздавили шар: тяжёлое бархатное «тук» пробела, под ним мягкий вес, сверху щелчок и два крошечных касания стабилизатора."""
    n = int(.24 * SR); t = np.arange(n) / SR; F = f * (1 + .55 * np.exp(-t / .011)); low = np.sin(2 * np.pi * np.cumsum(F) / SR) * np.exp(-t / .034) * np.clip(t / .0022, 0, 1)
    return mix(.94 * fade(low, .05), .42 * modes(f * 2.05, ((1, 1, .018), (1.7, .30, .009)), .0018, .12), .50 * clack(v, 1950, .0032), late(.20 * clack(v, 2500, .0018), .012), late(.13 * clack(v, 2800, .0016), .023))


def trio(f, v=1.0):
    """Один раздавлен — три новых: пробел и сразу три клавиши лесенкой вверх."""
    g = rg.uniform(.050, .060); return mix(spacebar(v), late(.70 * keycap(f, v, False), g), late(.70 * keycap(f * 1.19, v, False), g + .046), late(.78 * keycap(f * 1.42, v), g + .092))


def latch(g):
    """Кончики лопастей сошлись: рычаг переключился — «ка-чк» и низкий толчок, с каждым разом тяжелее."""
    n = int(.42 * SR); t = np.arange(n) / SR; low = np.sin(2 * np.pi * np.cumsum(56 + 34 * np.exp(-t / .030)) / SR) * np.exp(-t / (.050 + .055 * g)) * np.clip(t / .004, 0, 1); a = mix(.7 * modes(268, ((1, 1, .013), (1.46, .5, .009)), .0012, .1), .62 * clack(1.0, 1800, .0034)); b = mix(.6 * modes(356, ((1, 1, .010), (1.46, .5, .007)), .0010, .1), .58 * clack(1.0, 2350, .0028)); return mix((.50 + .42 * g) * fade(low, .06), .55 * a, late(.50 * b, .044))


def ratchet(q):
    """Лопасти упёрлись: зубья храповика, всё реже и ниже (q от 0 до 1)."""
    f = 330 * (1 - .32 * q); return mix(.8 * modes(f, ((1, 1, .010), (1.51, .5, .007)), .0010, .08), .52 * clack(1.0, 2300 * (1 - .22 * q), .0026))


def lock():
    """Встали: глубокое «дум» и щелчок замка."""
    n = int(.70 * SR); t = np.arange(n) / SR; low = np.sin(2 * np.pi * np.cumsum(47 + 46 * np.exp(-t / .034)) / SR) * np.exp(-t / .125) * np.clip(t / .003, 0, 1); return mix(.92 * fade(low, .1), .60 * spacebar(1.0, 96.0), late(.62 * keycap(236, 1.0), .085))


def spring():
    """Шар вылетает из ступицы: коротко взвели пружину и отпустили."""
    o = [late((.30 + .10 * k) * mix(.8 * modes(250 * 1.12 ** k, ((1, 1, .008), (1.6, .4, .005)), .0010, .05), .5 * clack(1.0, 1900 * 1.06 ** k, .0022)), .045 * k) for k in range(5)]; return mix(*o, late(.9 * keycap(300, 1.0), .285))
