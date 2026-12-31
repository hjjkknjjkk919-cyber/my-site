"""Голоса ролика s2d09 «Линии». Правило №1: у каждой механики свой материал, внутри ролика ни один голос не повторяется (сторож — s9_sound.py twins).
Формат лучших роликов: между звуками тишина, тело мягкое, верха чуть-чуть, никакого шипения, мелодий и фона нет. Записи — CC0 (foley/CREDITS.md)."""
import math
import numpy as np
from s3_sound import SR
from s4_voice import fade, hiss, late, live, lp, mix, modes
from s6_voice import bend, warm

rg = np.random.default_rng(99)
jit = lambda s: 2 ** (rg.uniform(-s, s) / 12)
HARM = lambda tau, n=7, p=1.15: tuple((k, k ** -p, tau / k ** .5) for k in range(1, n))


def swell(sec, lo, hi, peak=.5, sharp=1.6):
    """Мягкая волна воздуха без верха: нарастает к доле peak и гаснет."""
    n = int(sec * SR); u = np.arange(n) / n; e = np.where(u < peak, u / peak, (1 - u) / (1 - peak)) ** sharp; x = rg.normal(0, 1, n); x = lp(lp(x, hi), hi) - lp(x, lo); return fade(x / x.std() * .33 * e)


def rumble(sec, lo=45, hi=170, tau=.4, seed=0):
    """Раскат: низкий шум комками, гаснет."""
    q = np.random.default_rng(seed); n = int(sec * SR); t = np.arange(n) / SR; x = q.normal(0, 1, n); x = lp(lp(x, hi), hi) - lp(x, lo); k = np.interp(t, np.linspace(0, sec, int(sec * 11) + 2), q.uniform(.25, 1, int(sec * 11) + 2)); return fade(x / x.std() * .5 * k * np.exp(-t / tau), .05)


# 02 клубок: резинки и струны
def string(u, v=1.0, j=0): return v * mix(.75 * modes(185 * 2 ** (u * 21 / 12) * jit(.4), HARM(.085), .0012, .34), .42 * live("bandr", j % 2, -3 + 10 * u + rg.uniform(-2, 2), .09, 180, 4200))
def untied(): return warm(mix(*[late(.6 * modes(f, HARM(.42), .0015, 1.7), .045 * i) for i, f in enumerate((147, 220, 294, 370, 440, 587))], .5 * bend(110, 73, .03, .12, .5, .004)), 1.3)


# 03 весы: пинг-понг в стакане, доска, боулинг, стекло
def pingpong(u, j): return mix(.85 * live("pingp", j % 10, -3 + 9 * u + rg.uniform(-.7, .7), .06, 260, 7000), .30 * modes(880 * 2 ** (u * .8) * jit(.6), ((1, 1, .018), (2.7, .4, .010)), .0006, .08))
def plankgroan(): return warm(mix(.75 * live("creakw", 1, -7, .33, 110, 3000), .8 * bend(74, 118, .10, .16, .55, .03, (1, .4, .15))), 1.4)
def bowlroll(sec): n = int(sec * SR); u = np.arange(n) / n; x = rg.normal(0, 1, n); x = lp(lp(x, 420), 520) - lp(x, 60); a = (.25 + .75 * u) ** 1.4 * (1 + .45 * np.sin(2 * np.pi * np.cumsum(7 + 16 * u) / SR)); return fade(x / x.std() * .30 * a, .03)
def glasscrash(): return warm(mix(1.15 * bend(92, 38, .03, .13, .7, .003, (1, .45, .15)), .60 * live("plate", 2, -4, .19, 260, 5200), *[late(.42 * live("goblet", k % 6, -3 + 2 * (k % 4), .20, 500, 6000), .03 + .045 * k) for k in range(7)], *[late(.26 * live("plate", (3 + k) % 9, 1 + k % 5, .16, 700, 6000), .10 + .07 * k) for k in range(5)]), 1.5)


# 04 опилки: железные крупинки и магнит
def filing(u, j): return mix(.70 * live("key_", j % 8, 4 + 8 * u + rg.uniform(-1.5, 1.5), .03, 900, 7000), .45 * modes(2100 * 2 ** (.9 * u) * jit(1), ((1, 1, .020), (1.48, .6, .014), (2.3, .35, .009)), .0004, .07))
def magneton(v=1.0): return v * warm(mix(1.05 * bend(150, 60, .018, .07, .36, .002, (1, .45, .15)), .55 * live("vault", 3, -9, .05, 150, 4600), .42 * modes(311, ((1, 1, .16), (1.5, .5, .11), (2.44, .35, .07)), .001, .7)), 1.5)
def magnetoff(): return mix(.8 * bend(70, 196, .07, .07, .30, .012, (1, .4, .12)), late(.4 * live("vault", 5, 2, .04, 300, 5000), .11))


# 05 гольф: удар, трава, лунка
def drive(k): return warm(mix(.95 * live("cue", k % 4, -3, .07, 260, 6500), .95 * bend(230, 88, .010, .045, .22, .001, (1, .5, .2)), late(.42 * swell(.42, 220, 1500, .22), .02)), 1.5)
def turf(u, j): return mix(.90 * live("ball_", 0, -1 + 9 * u + rg.uniform(-2, 2), .10, 70, 1700), .26 * live("thumps", j % 2, 1 + 6 * u, .05, 200, 3400))
def holed(j): return mix(.8 * live("cork", j % 2, -1 + rg.uniform(-1.5, 1.5), .12, 120, 3600), late(.5 * modes(622 * jit(1.5), ((1, 1, .05), (2.4, .4, .03)), .001, .25), .03))
def lastputt(): return mix(1.1 * live("cork", 1, -5, .12, 90, 3000), late(.7 * live("cork", 0, -2, .10, 120, 3000), .09), late(.55 * live("cork", 1, 1, .08, 150, 3000), .16), *[late(.42 * modes(f, ((1, 1, .30), (2.76, .2, .12)), .003, 1.2), .24 + .05 * i) for i, f in enumerate((392, 494, 587, 784))])


# 07 три звезды: поющие чаши и воздух
def starpass(q, j): f = (131, 165, 196)[j % 3] * 2 ** (.5 * q); return warm(mix(.80 * bend(f * 1.22, f, .13, .34, 1.1, .05, (1, .34, .12)), .20 * swell(.55, 180, 900, .35)), 1.2)
def newdance(k): return mix(*[late(.5 * modes(262 * 2 ** ((k * 2 + d) / 12), ((1, 1, .36), (1.004, .6, .36), (2.71, .3, .2)), .008, 1.4), .07 * i) for i, d in enumerate((0, 7))])
def alldance(): return warm(mix(1.0 * bend(98, 49, .05, .22, 1.0, .006, (1, .5, .2)), *[late(.40 * modes(f, ((1, 1, .60), (1.004, .6, .6), (2.71, .3, .3)), .01, 2.2), .08 * i) for i, f in enumerate((196, 247, 294, 392, 494, 587))]), 1.3)


# 08 лабиринт: часы и клавиши
def fork(u, j): return mix(.55 * live("stopw", j % 12, -8 + 9 * u + rg.uniform(-1, 1), .04, 500, 6500), .60 * modes(392 * 2 ** (u * 1.3) * jit(.5), ((1, 1, .045), (3.9, .22, .012)), .0008, .2))
def deadend(u, j): return .9 * live("mpop", j % 5, -5 + 7 * u + rg.uniform(-1, 1), .05, 120, 3000)
def exitfound(): return warm(mix(.7 * live("dingb", 0, -5, 1.0, 300, 5200), 1.0 * bend(140, 82, .03, .10, .4, .003)), 1.2)
def footstep(u): return mix(.62 * modes(330 * 2 ** (u * 1.7), ((1, 1, .050), (3.9, .2, .014)), .0008, .22), .30 * live("stopw", int(u * 11), -2 + 6 * u, .03, 700, 6000))


# 09 рукопожатия: стеклянные бусины
def handshake(u, j): return mix(.72 * live("mball", j % 12, -2 + 8 * u + rg.uniform(-1, 1), .09, 260, 5200), .34 * modes(523 * 2 ** (1.1 * u) * jit(.4), ((1, 1, .040), (2.32, .35, .02)), .0008, .16))
def hello(k): return mix(.85 * live("pop", k % 10, -4 + k * .16, .05, 90, 3200), .4 * bend(260 + 5 * k, 420 + 7 * k, .02, .03, .12, .003))
def allhands(k): return mix(.55 * modes(294 * 2 ** (k * .75 / 12), ((1, 1, .34), (2.0, .4, .2), (3.01, .2, .1)), .003, 1.1), .30 * live("mball", k % 12, 5, .08, 400, 5000))


# 10 дракон: бумага
def fold(k): d = min(k, 9) / 9; return warm(mix(.95 * live("paper", k % 7, -2 - 6 * d, .15, 140, 4200), .35 * live("page", k % 5, -4 - 5 * d, .22, 160, 2600), (.45 + .6 * d) * late(bend(170 - 60 * d, 80 - 25 * d, .014, .040 + .05 * d, .30, .003, (1, .4, .15)), .05)), 1.35)
def corner(u, j): return mix(.55 * live("flipc", j % 3, 1 + 9 * u + rg.uniform(-1, 1), .06, 320, 5200), .50 * modes(294 * 2 ** (1.4 * u) * jit(.3), ((1, 1, .050), (3.0, .3, .02), (5.4, .12, .01)), .0008, .2))
def firebreath(): n = int(1.3 * SR); return warm(mix(.75 * swell(1.3, 130, 1500, .25, 1.2), 1.0 * bend(120, 52, .20, .34, 1.2, .03, (1, .55, .3, .15)), .35 * live("match", 0, -9, .9, 150, 2300)), 1.5)


# 11 пицца: нож, корочка, доска
def knife(q, j): return mix(.38 * live("shuf", j % 12, -4 + rg.uniform(-2, 2), .04, 300, 3800), .55 * bend(300 - 60 * q, 190 - 40 * q, .010, .020, .09, .002, (1, .4)))
def crust(q, j): return warm(mix((.75 - .2 * q) * live("bitef", j % 7, -4 + rg.uniform(-2, 2), .13, 160, 3000), (.55 + .25 * q) * live("knockw", j % 4, -2 + 3 * q + rg.uniform(-1, 1), .07, 110, 3200)), 1.3)
def slicesfly(): return warm(mix(1.05 * bend(118, 46, .03, .12, .6, .003, (1, .5, .2)), .7 * live("burst", 0, -6, .16, 120, 2600), .5 * swell(.7, 200, 1300, .15), *[late(.30 * live("bitef", k % 7, 1 + k, .10, 260, 3200), .02 + .035 * k) for k in range(7)]), 1.5)
def sliceland(q, j): return .95 * mix(.8 * live("knockw", j % 4, -5 + 5 * q, .07, 90, 2600), .5 * bend(150 + 50 * q, 80 + 20 * q, .012, .035, .2, .002))


# 12 маятник: воздух и музыкальная шкатулка
def swung(u, j): return mix(.55 * live("swingr", 0, -4 + 10 * u + rg.uniform(-.8, .8), .13, 90, 2600), .62 * modes(440 * 2 ** (1.2 * u) * jit(.25), ((1, 1, .10), (2.76, .28, .04), (5.4, .10, .015)), .0010, .5))
def stardrawn(): return warm(mix(.9 * bend(130, 65, .05, .16, .8, .006), *[late(.42 * modes(f, ((1, 1, .50), (2.76, .25, .2), (5.4, .08, .06)), .002, 1.9), .055 * i) for i, f in enumerate((440, 554, 659, 880, 1109, 1319))]), 1.2)


# 13 сетка: мячи, верёвка, хлыст
def netball(u, j): return mix(.95 * live("bball", j % 9, -2 + 7 * u + rg.uniform(-1.5, 1.5), .08, 70, 2200), .28 * live("rubb", j % 4, 2 + 5 * u, .05, 300, 3600))
def ropestretch(q, j): return warm(mix(.70 * live("creakm", j % 2, -9 + 9 * q, .42, 100, 2000), .45 * bend(64 + 46 * q, 88 + 70 * q, .12, .12, .42, .03, (1, .5, .3))), 1.4)
def ropesnap(): return warm(mix(1.0 * live("whipr", 1, -2, .21, 140, 5200), 1.2 * bend(180, 44, .025, .14, .7, .001, (1, .5, .22)), late(.5 * live("whipr", 2, -7, .20, 100, 3000), .07)), 1.6)
def floorball(u, j): return .95 * live("bounce", j % 4, -1 + 6 * u + rg.uniform(-2, 2), .16, 60, 1700)


# 14 обман глаз: деревянный отсчёт, ролик по линии
def countdown(k): return mix(.8 * live("block", k % 4, 3 - .8 * k, .09, 200, 4200), .4 * modes(587 * 2 ** (-k * 1.0 / 12), ((1, 1, .035), (2.57, .4, .02)), .0008, .16))
def appear(k): return warm(mix(.6 * swell(.30, 200, 1500, .7), late(.7 * live("block", k % 4, -7, .10, 100, 2600), .17)), 1.2)
def truth(k): return mix(*[late(.5 * modes(330 * 2 ** ((k * 2 + d) / 12), ((1, 1, .30), (2.0, .36, .2), (2.76, .3, .14)), .003, 1.2), .06 * i) for i, d in enumerate((0, 4, 9))], .55 * bend(120, 74, .03, .08, .35, .003))
def lineroll(u, j): return .7 * live("roll", j % 9, -2 + 10 * u + rg.uniform(-1, 1), .08, 160, 2800)
def lineend(j): return mix(.75 * live("block", j % 4, 1 + j, .09, 200, 4000), .3 * modes(440 * 2 ** (j / 12), ((1, 1, .06), (2.57, .4, .03)), .001, .25))


# 15 ветер
def whirl(v, side): f = 62 + 26 * (side > 0); return warm(mix(.85 * swell(.95, 110, 620 + 500 * v, .38, 1.5), .60 * bend(f * 1.5, f * 1.02, .22, .24, .95, .08, (1, .5, .28, .12)), .16 * live("wingr", 0 if side > 0 else 2, -10, .26, 120, 1500)), 1.3)
def aeolian(v, side): return modes((196.0 if side > 0 else 147.0) * 2 ** (.35 * v), ((1, 1, .62), (2.0, .60, .50), (3.0, .42, .42), (4.0, .28, .34), (5.0, .16, .28), (6.0, .08, .2)), .055, 1.9)
def reshape(k): return warm(mix(.8 * bend(90, 240, .10, .10, .45, .02, (1, .4, .15)), late(.7 * live("latch", 3 + k, -6, .07, 160, 3200), .30)), 1.3)
def airglide(q): return .8 * swell(1.5, 160, 900 - 300 * q, .5, 1.2)


# 16 сердца
def heart(kind, j=0):
    """Два удара сердца: чем больше зверь, тем ниже и медленнее; у колибри — один частый стук."""
    if kind == 1: return mix(.55 * bend(320, 210, .004, .010, .045, .001, (1, .5, .2)), .20 * live("claw", j % 10, -4, .02, 400, 3600))
    f, d, g = {0: (58, .20, 1.0), 2: (84, .16, .95), 3: (43, .42, 1.25), 4: (128, .085, .75)}[kind]; one = lambda q, z: bend(q * 1.7, q, .022, .055 * (84 / f) ** .5, .42 * (84 / f) ** .4, .004, (1, .62, .34, .16)) * z
    return warm(mix(g * one(f, 1.0), late(g * one(f * 1.22, .62), d)), 1.5)
def named(k): return mix(.55 * modes((392, 440, 494, 587, 659)[k], ((1, 1, .32), (2.0, .12, .15)), .004, 1.1), .4 * live("claw", k, -8, .06, 200, 2600))


# 17 узел: пеньковая верёвка
def roperub(q, j): return warm(mix(.62 * live("drawer", j % 2, -5 + 9 * q + rg.uniform(-1.5, 1.5), .26, 110, 2200), .30 * live("shoe", j % 7, 2 + 4 * q, .08, 90, 2200)), 1.35)
def layrope(j): return .9 * live("shoe", j % 7, -4 + rg.uniform(-2, 2), .09, 60, 1500)
def tightened(): return warm(mix(1.05 * bend(210, 96, .02, .07, .36, .002, (1, .5, .22)), .8 * live("drawer", 1, 1, .24, 130, 2600), late(.4 * bend(150, 130, .02, .16, .6, .004, (1, .3, .2)), .03)), 1.5)
def ropefree(): return warm(mix(.7 * live("flagr", 0, -4, .55, 80, 2200), .7 * bend(150, 98, .06, .16, .6, .005, (1, .5, .3, .15))), 1.3)


# 18 соты: пузыри, воск, мёд
def cellpop(u, j): return mix(.90 * live("bloop", j % 16, -5 + 11 * u + rg.uniform(-1, 1), .08, 120, 2600), .20 * bend(240 * 2 ** u, 420 * 2 ** u, .012, .02, .08, .002))
def waxmelt(u, j): return .75 * live("sticky", j % 5, -9 + 5 * u + rg.uniform(-1.5, 1.5), .13, 160, 2400)
def honeydrop(u, j): return mix(.85 * live("drop", j % 5, -6 + 9 * u + rg.uniform(-1, 1), .14, 120, 2800), .30 * bend(340 + 200 * u, 190 + 90 * u, .02, .05, .2, .003))
def warmwave(): return warm(mix(.6 * swell(1.6, 110, 700, .55, 1.2), .7 * bend(82, 130, .5, .5, 1.6, .2, (1, .5, .25))), 1.2)


# 19 молния
def spit(u, j): return mix(.60 * live("fire", j % 14, -5 + 6 * u + rg.uniform(-2, 2), .05, 260, 4200), .30 * live("twig", j % 6, -6 + 5 * u, .04, 400, 4200))
def thunder(k, kind): return warm(mix(1.25 * bend(112, 40, .03, .16, .9, .001, (1, .6, .3, .12)), .85 * live("fallb", 0, -5, .6, 50, 1600), 1.10 * rumble(1.9, 48, 210, .55, k), .45 * live("fire", (3 * k) % 14, -9, .06, 200, 3600), late(.5 * (live("woodx", k % 2, -4, .34, 120, 2600) if kind == 2 else live("brick", k % 3, -5, .05, 150, 3000)), .03)), 1.7)
def gathers(k): return .7 * bend(58, 116, .30, .30, .8, .10, (1, .5, .3, .15))


# 20 мосты: сталь
def steelball(u, j): return mix(.70 * live("rim", j % 4, 1 + 7 * u + rg.uniform(-1.5, 1.5), .13, 200, 4600), .40 * modes(466 * 2 ** (.8 * u) * jit(.8), ((1, 1, .07), (1.52, .5, .05), (2.41, .3, .03)), .0008, .3))
def steelgroan(q, k): return warm(mix(.60 * live("crankr", k % 2, -17 + 6 * q, .5, 80, 1500), .75 * bend(70 + 60 * q, 96 + 80 * q, .16, .15, .5, .04, (1, .62, .4, .2))), 1.5)
def bridgedown(k): g = (.85, .92, 1.25)[k]; return g * warm(mix(1.2 * bend(100 - 12 * k, 40, .03, .15, .8, .001, (1, .5, .25)), .6 * live("chainr", k, -8, .28, 160, 3600), .55 * modes((233, 196, 165)[k], ((1, 1, .40), (1.52, .6, .3), (2.41, .45, .2), (3.36, .3, .12)), .001, 1.5), late(.5 * live("links", 2 * k, -7, .10, 200, 3800), .06), late(.4 * live("links", 2 * k + 1, -4, .10, 200, 3800), .13)), 1.6)
def pileball(u, j): return .85 * live("links", j % 8, -10 + 6 * u + rg.uniform(-2, 2), .07, 180, 3000)


# 21 решётка: кинопроектор
def framegate(k, j): return mix(.52 * live("crank", j % 18, -9 + rg.uniform(-1, 1), .025, 300, 4600), .55 * live("shutr", 0, (-5, 0, 4)[k] + rg.uniform(-.6, .6), .06, 220, 3600))
def gridslide(): return warm(mix(.75 * live("skate", 1, -6, .75, 160, 2600), .5 * bend(110, 190, .3, .30, .85, .08, (1, .4, .2))), 1.2)
def newstrip(k): return warm(mix(.8 * live("punchr", k % 4, -3, .12, 120, 3000), .5 * bend(180, 100, .02, .05, .22, .002)), 1.3)
def onscreen(k, j): return (.8 * live("punchr", j % 4, -7 + 2 * (j % 2), .10, 90, 2000) if k == 0 else .95 * bend(150 + 60 * (j % 2), 82 + 30 * (j % 2), .02, .05, .22, .002, (1, .4, .15)) if k == 1 else .9 * swell(.26, 140, 900, .4))


# 22 сто роботов: палочки
def stickfall(u, j): return mix(.72 * live("cane", j % 2, -3 + 9 * u + rg.uniform(-2, 2), .09, 200, 4200), .40 * live("husk", j % 8, -9 + 4 * u, .04, 300, 4200), .3 * modes(330 * 2 ** u * jit(1), ((1, 1, .03), (2.57, .4, .02)), .0008, .12))
def reboot(k): return mix(*[late(.42 * modes(f, ((1, 1, .07), (2, .3, .04), (3, .2, .03)), .002, .3), .07 * i) for i, f in enumerate((294 * 2 ** (k / 12), 392 * 2 ** (k / 12), 587 * 2 ** (k / 12)))], .6 * bend(130, 88, .02, .05, .2, .002))
def gust(side): return warm(mix(.95 * swell(1.0, 130, 900, .30, 1.3), .4 * bend(150, 90, .3, .3, .9, .06, (1, .4, .2))), 1.2)
def balancing(q, j): return .7 * live("cane", j % 2, 4 + 5 * q + rg.uniform(-1, 1), .05, 300, 3600)


# 23 горки: качение и мрамор
def rollrun(sec, k): n = int(sec * SR); u = np.arange(n) / n; f = 5 + (16 + 2 * k) * u; x = rg.normal(0, 1, n); x = lp(lp(x, 900), 900) - lp(x, 130); a = (.12 + .88 * u ** .8) * (1 + .5 * np.sin(2 * np.pi * np.cumsum(f) / SR + k)); return fade(x / x.std() * .22 * a, .02)
def arrive(k): return mix(.6 * live("vial", k % 5, 2 + 2 * k, .11, 160, 4200), .5 * modes((523, 587, 659, 784, 880)[4 - k], ((1, 1, .22), (4.0, .25, .06)), .002, .9))
def released(): return warm(mix(.8 * live("latch", 1, -3, .07, 180, 4200), .5 * bend(170, 110, .02, .05, .2, .002)), 1.3)
def meet(j): return warm(mix(1.0 * bend(140, 78, .03, .09, .5, .008, (1, .4, .15)), *[late(.34 * live("marble", (j * 5 + k) % 14, -5 + k % 7, .07, 240, 4600), .006 * k) for k in range(9)], .45 * swell(.6, 140, 900, .45)), 1.35)
def placed(u, j): return .8 * live("marble", j % 14, -6 + 11 * u + rg.uniform(-.6, .6), .07, 240, 5000)


# 24 слизевик
def squish(u, j): return warm(mix(.95 * live("slime", j % 8, -3 + 7 * u + rg.uniform(-1.5, 1.5), .18, 70, 2200), .25 * bend(200 * 2 ** u, 330 * 2 ** u, .02, .03, .12, .004)), 1.25)
def ooze(q, j): return .75 * live("gulp", j % 2, -7 + 8 * q + rg.uniform(-1.5, 1.5), .22, 70, 1700)
def highway(u, j): return mix(.55 * live("leaf", j % 3, -8 + 5 * u, .20, 260, 3000), .55 * modes(262 * 2 ** (1.2 * u), ((1, 1, .10), (2, .3, .06)), .002, .4))
def netdone(): return warm(mix(.9 * bend(110, 60, .05, .15, .7, .006, (1, .5, .2)), *[late(.38 * modes(f, ((1, 1, .4), (2, .34, .24), (3, .1, .1)), .004, 1.5), .06 * i) for i, f in enumerate((220, 277, 330, 440))]), 1.25)


# 25 таблица колёс: шестерёнки и настоящий интервал фигуры a : b
def wheel(a, j): return mix(.70 * live("latch", j % 9, -7 + 1.2 * a + rg.uniform(-.5, .5), .06, 200, 4200), .35 * live("tick", j % 9, -5, .04, 500, 5000))
def closing(a, b): m = max(a, b) + 1; f = 98.0 * 2 ** (1 + (8 - m) * .06); g = lambda k: (lambda q: q / 2 ** max(0, math.floor(math.log2(q / 6.0)) + 1) if q > 6 else q)(k); return mix(.5 * modes(f * g(a + 1), ((1, 1, .26), (2.32, .25, .1)), .0025, 1.0), .5 * modes(f * g(b + 1), ((1, 1, .26), (2.32, .25, .1)), .0025, 1.0))


# 26 одна линия: рельсы и ракушки
def crease(u, j): return mix(.62 * live("track", j % 14, -4 + 9 * u + rg.uniform(-.6, .6), .06, 260, 5200), .42 * modes(349 * 2 ** (1.3 * u) * jit(.2), ((1, 1, .06), (2.41, .3, .03)), .0008, .22))
def pour_in(u, j): return mix(.50 * live("shell", j % 13, -2 + 8 * u + rg.uniform(-1, 1), .07, 300, 4600), .30 * modes(330 * 2 ** (1.6 * u) * jit(.3), ((1, 1, .05), (2.4, .3, .03)), .001, .2))
def foldup(k): return warm(mix(.7 * bend(130 + 14 * k, 210 + 26 * k, .12, .12, .5, .03, (1, .4, .15)), .5 * swell(.55, 200, 1500, .6)), 1.2)
def packed(): return warm(mix(1.2 * bend(104, 46, .04, .18, .9, .003, (1, .55, .25)), .6 * live("vault", 1, -12, .06, 90, 2600), *[late(.36 * modes(f, ((1, 1, .5), (1.002, .5, .5), (2.41, .3, .2)), .004, 1.9), .05 * i) for i, f in enumerate((174, 262, 349, 440, 523))]), 1.4)
def lightrun(u): return .6 * modes(523 * 2 ** (u * 1.0), ((1, 1, .12), (2.41, .25, .05)), .004, .5)


# 27 салют
def rocket(sec): n = int(sec * SR); u = np.arange(n) / n; F = 320 + 760 * u ** .7; w = .22 * np.sin(2 * np.pi * np.cumsum(F * (1 + .012 * np.sin(2 * np.pi * 9 * u * sec))) / SR) * np.sin(np.pi * np.clip(u, 0, 1)) ** .8 * (1 - .5 * u); x = rg.normal(0, 1, n); x = lp(x, 1500) - lp(x, 300); return fade(w + x / x.std() * .10 * np.sin(np.pi * u) ** .7, .04)
def skyburst(q, k): return warm(mix(1.3 * bend(96 - 10 * q, 38, .035, .20, 1.1, .002, (1, .55, .28, .1)), .55 * live("stampr", 0, -5, .28, 60, 1400), .55 * rumble(1.3, 50, 260, .34, 40 + k), .32 * live("burst", 0, -8, .15, 120, 2200)), 1.6)
def glitter(u, j): return mix(.50 * live("grain", j % 26, -5 + 8 * u + rg.uniform(-2, 2), .04, 500, 5200), .30 * modes(988 * 2 ** (.8 * u) * jit(1), ((1, 1, .04), (2.7, .3, .02)), .0008, .14))
def digit(k): return warm(mix(1.2 * bend(110, 44, .03, .18, 1.0, .002, (1, .55, .25)), .5 * live("stampr", 0, -3, .28, 60, 1600), *[late(.45 * modes(f * 2 ** (0 / 12), ((1, 1, .6), (2.0, .5, .4), (2.41, .3, .3), (3, .25, .2)), .003, 2.0), .02 * i) for i, f in enumerate(((196, 294), (247, 370), (294, 440), (392, 587))[k])]), 1.4)


# 28 землетрясение
def groundshake(q): return warm(mix(1.0 * bend(70 + 20 * q, 44 + 10 * q, .04, .10 - .04 * q, .42 - .14 * q, .012, (1, .6, .35, .15)), .30 * live("thumps", 0, -9, .06, 60, 1200)), 1.5)
def rattle(u, j): return mix(.72 * live("pebble", j % 12, -3 + 8 * u + rg.uniform(-1.5, 1.5), .05, 240, 4400), .22 * modes(698 * 2 ** (.7 * u) * jit(1), ((1, 1, .02), (2.7, .4, .012)), .0006, .08))
def towerfall(k): return (1.25, 1.1, .95)[k] * warm(mix(1.2 * bend(88 + 10 * k, 36, .05, .22, 1.1, .002, (1, .55, .3, .12)), .9 * rumble(1.6, 50, 300, .5, 70 + k), .5 * live("snowx", k % 2, -8, .5, 90, 1500)), 1.7)
def slab(v, j): return warm(mix(.85 * live("tilew", j % 14, -9 + rg.uniform(-2, 2), .06, 140, 3400), .75 * v * bend(140, 66, .015, .045, .24, .002, (1, .45, .2))), 1.35)
