"""Звук 19 старых сцен сборника s2d08: прежняя мелодия убрана, вместо неё только события кадра, тихо и мягко, у каждой сцены свой материал.
Голоса — из библиотеки ролика s2d06 (его сцен в сборнике нет, поэтому материал ни с кем не совпадает), своих здесь три: струна, капля побольше, ракета.
  python3 s8_sound.py [имена]   → out/s2d08/o_<имя>.wav (от входа сцены до выхода, WIN из s8_old.py) + замер
  python3 s8_sound.py twins     → насколько состав звука разных сцен отличается, дБ (в лучших роликах соседи ≥ 5,4, у слабых 2,3)"""
import json, math, sys
import numpy as np
import s6_voice as V
from s3_base import HERE
from s3_sound import SR, lp
from s4_sound import Track
from s4_voice import fade, hiss, late, mix, modes
from s6_sound import crowd, front
from s6_voice import at, bend, real, rg
from sound_kit import loudness, save

OUT = HERE / "out" / "s2d08"; FPS = 60


class Ev:
    """События сцены со временем от её входа в сборник."""
    def __init__(s, name):
        from s8_old import WIN
        s.a, s.b = WIN[name]; s.d = json.load(open(OUT / f"o_{name}.json")); s.sec = s.b - s.a; s.n = int(round(s.sec * FPS)); s.name = name; s.v = s.d["value"]
    def __call__(s, kind, col=2):
        r = [(e[0] - s.a, e[col] if len(e) > col else 1.0) for e in s.d["ev"] if e[1] == kind and s.a - .02 <= e[0] < s.b - .01]; return np.array(r, float).reshape(-1, 2)
    def one(s, kind): q = s(kind); return float(q[0, 0]) if len(q) else None
    def u(s, t): return np.clip(np.asarray(t, float) / s.sec, 0, 1)
    def cnt(s, t): return np.interp(np.asarray(t, float) + s.a, np.arange(len(s.v)) / FPS, [float(x) if not isinstance(x, str) else 0.0 for x in s.v])


def wander(n, w=.75, step=.5):
    """Где звук слева направо, когда места нет в записи: плавно бродит, рядом стоящие звуки не прыгают из уха в ухо."""
    x = np.cumsum(rg.normal(0, step, max(n, 1))); return w * np.sin(x)


def lone(M, bus, ev, gap, voice, gain, x=None):
    """Отдельно слышные: самые сильные, не чаще раза в gap. voice(i, t, v) → звук."""
    if not len(ev): return ev[:0]
    k = np.where(front(ev[:, 0], ev[:, 1] + rg.uniform(0, .01, len(ev)), gap))[0]; X = wander(len(k)) if x is None else x[k]
    for j, i in enumerate(k): M.add(bus, ev[i, 0], voice(j, *ev[i]), gain * rg.uniform(.82, 1), float(X[j]))
    return k


def between(M, bus, T, end, voice, gain, gap=.55, step=(.10, .20)):
    """Паузы между сериями ударов заполнены тихо самими шарами: в середине паузы тише, у краёв громче. voice(t, u) → звук."""
    T = np.r_[0.0, np.sort(np.asarray(T, float)), end]; x = rg.uniform(0, 6)
    for a, b in zip(T, T[1:]):
        t = a + .14
        while b - a > gap and t < b - .06: u = (t - a) / (b - a); M.add(bus, t, voice(t, u), gain * (1 - .5 * math.sin(math.pi * u)) * rg.uniform(.7, 1), .75 * math.sin(x)); t += rg.uniform(*step); x += .9


def star(E):
    """Луч проходит звезду: стеклянный бисер сыплется в чашку, чем больше шаров — тем гуще. Крышка: пружина, и бисер вразлёт."""
    M = Track(E.sec, (.9, .8)); s, h = E("split"), E("hit"); bank = [V.bead(900 * 2 ** (q / 9), 1.0) for q in range(12) for _ in range(5)]; c = E.cnt(s[:, 0])
    lone(M, "бисер", np.c_[s[:, 0], np.log2(1 + s[:, 1])], .085, lambda j, t, v: V.bead(760 * 2 ** (.9 * E.u(t)), 1.6), .95)
    m = np.clip(s[:, 1].astype(int) * 2, 1, 26); t = np.repeat(s[:, 0], m) + rg.uniform(0, .05, m.sum()); M.swarm("россыпь", t, rg.integers(0, 60, len(t)), crowd(t, .9 * rg.uniform(.3, 1, len(t)), np.interp(np.arange(E.n + 9), [0, E.n * .5, E.n], [.6, 1.1, 1.5]), E.n + 9), rg.uniform(-.8, .8, len(t)), bank)
    cup = [V.glassy(.8) for _ in range(8)]; k = lone(M, "чаша", np.c_[h[:, 0], np.log2(1 + h[:, 1])], .17, lambda j, t, v: cup[j % 8], .42)
    b = E.one("boom"); between(M, "в чаше", s[:, 0], b, lambda t, u: V.bead(640 * 2 ** (.9 * E.u(t) + rg.uniform(-.3, .5)), .9), .42, .45, (.07, .16)); M.add("крышка", b, V.snapoff(1, 1.3), 1.1); q = 420; u = rg.random(q) ** 1.7 * .62; M.swarm("вразлёт", b + .04 + u, rg.integers(0, 60, q), 1.2 * (1 - u / .8) * rg.uniform(.4, 1, q), rg.uniform(-1, 1, q), bank); return M


def dropp(f, v=1.0):
    """Капля в тихую воду: круглый «блюп» снизу вверх и мокрая искра."""
    return at(mix(real("bloop", f, j=(0, 2, 6, 8, 10, 12), dur=.09, hi=5200, lo=140), .30 * late(V.drip(f * 4.2), .012)), .34 * v)


def sponge(E):
    """Губка: каждая капля своя, чем больше губка — тем ниже и круглее; в толпе — тёплый дождь. Банка полна: большая капля."""
    M = Track(E.sec, (.5, .6)); d = E("drop"); d[:, 1] = 1; u = E.u(d[:, 0]); lone(M, "капля", d, np.interp(u, [0, .4, 1], [.10, .085, .075]), lambda j, t, v: dropp(720 * 2 ** (-.95 * E.u(t)) * 2 ** rg.uniform(-.35, .35), 1.0), .95)
    bank = [at(V.drip(2600 * 2 ** (-q / 7)), .16) for q in range(10) for _ in range(5)]; t = np.repeat(d[:, 0], 3) + rg.uniform(0, .05, 3 * len(d)); M.swarm("дождь", t, np.clip(rg.integers(0, 24, len(t)) + (26 * E.u(t)).astype(int), 0, 49), crowd(t, .8 * rg.uniform(.2, 1, len(t)), np.interp(np.arange(E.n + 9), [0, E.n * .35, E.n], [.25, .7, .9]), E.n + 9), rg.uniform(-.8, .8, len(t)), bank)
    b = E.one("boom"); M.add("полна", b, V.implode(), 1.5); [M.add("брызги", b + .10 + .07 * k, dropp(500 * 1.16 ** k, .8), .6 * .86 ** k, (-1) ** k * .5) for k in range(6)]; return M


def gates(E):
    """Ворота: дверца «кла-ток», каждая следующая ниже. Дальше поток — шарики по столу; куча легла — мягкий тяжёлый «пум»."""
    M = Track(E.sec, (.6, .6)); s = E("split"); T = s[:, 0]; g = np.r_[0, np.where(np.diff(T) > .16)[0] + 1]; bank = [V.pip(420 * 2 ** (-q / 8), 1.0) for q in range(12) for _ in range(5)]
    v = np.array([x for x in E.v], float); jump = [k / FPS - E.a for k in range(1, len(v)) if v[k] > v[k - 1] * 1.45]; top = [t for i, t in enumerate(jump) if i == 0 or t - jump[i - 1] > .12]
    for i, t in enumerate(top[:9]): M.add("ворота", t, V.flap(1.22 * .90 ** i, 1.0, True), 1.0, .3 * (-1) ** i)
    n = np.clip(s[:, 1] * np.interp(E.cnt(T), [1, 100, 4e4], [1, 2, 9]), 1, 90).astype(int); t = np.repeat(T, n) + rg.uniform(0, .07, n.sum()); M.swarm("поток", t, np.clip(rg.integers(0, 22, len(t)) + (38 * E.u(t)).astype(int), 0, 59), crowd(t, .8 * rg.uniform(.3, 1, len(t)), np.interp(np.arange(E.n + 9), [0, 250, 520, E.n], [.4, .7, 1.3, 1.3]), E.n + 9), rg.uniform(-.9, .9, len(t)), bank)
    for t in (.55, 1.05, 1.55, 2.05): M.add("падает", t, V.heave(1.0 + .25 * t), .55 + .15 * t)      # первый шар летит до первых ворот
    b = E.one("boom"); fall = np.linspace(E("split")[-1, 0], b, 900); M.swarm("летят", fall, rg.integers(30, 60, 900), .20 * np.linspace(.4, 1, 900) * rg.uniform(.2, 1, 900), rg.uniform(-.9, .9, 900), bank)
    M.add("легли", b, V.plump(1.3), 1.2); q = 1500; u = rg.random(q) ** 1.9 * 1.5; M.swarm("куча", b + u, rg.integers(24, 60, q), .75 * np.exp(-u / .42) * rg.uniform(.3, 1, q), rg.uniform(-1, 1, q), bank); return M


def pluck(f, v=1.0, tau=.16):
    """Нейлоновая струна подушечкой пальца: Карплус — Стронг, верх гаснет первым."""
    n = int(.42 * SR); p = max(4, int(SR / f)); b = rg.normal(0, 1, p); b = lp(np.tile(b, 3), 3400)[p:2 * p]; b -= b.mean(); o = np.empty(n); d = .5 + .5 * math.exp(-1 / (tau * f)); o[:p] = b
    for i in range(p, n, p): m = min(p, n - i); q = o[i - p:i]; o[i:i + m] = ((q * .56 + np.roll(q, 1) * .44) * (2 * d - 1))[:m]
    return at(mix(lp(fade(o, .05), 5200), .10 * hiss(900, 4200, .003, .0004)), .26 * v)


def strings(E):
    """Струны: каждый удар подтягивает струну, поэтому тон ползёт вверх, пока она не лопнет; следующая струна толще и ниже."""
    M = Track(E.sec, (.35, .5)); h, s = E("tone"), E("snap"); S = np.r_[0, s[:, 0]]; k = np.clip(np.searchsorted(S, h[:, 0], "right") - 1, 0, 9); lo = S[k]; hi = np.r_[S[1:], E.sec][k]; u = np.clip((h[:, 0] - lo) / np.maximum(hi - lo, .2), 0, 1); f = 392 * 2 ** (-k / 8) * 2 ** (.62 * u)
    h[:, 1] = 1 + u; i = 0
    keep = front(h[:, 0], h[:, 1], .078); X = wander(int(keep.sum()), .8, .7)
    for j, q in enumerate(np.where(keep)[0]): M.add("щипок", h[q, 0], pluck(float(f[q]) * V.jit(.006), 1.0), .95 * rg.uniform(.8, 1), float(X[j]))
    bank = [V.rollby(1.0) for _ in range(24)]; t = h[~keep, 0]; M.swarm("шары", t, rg.integers(0, 24, len(t)), crowd(t, .7 * rg.uniform(.3, 1, len(t)), np.full(E.n + 9, .5), E.n + 9), rg.uniform(-.8, .8, len(t)), bank)
    for i, t in enumerate(s[:, 0]): M.add("лопнула", t, mix(at(bend(420 * .93 ** i, 150 * .93 ** i, .030, .085, .34, up=(1, .55, .30, .15)), .40), at(hiss(700, 5200, .006, .0004), .10)), .95 + .03 * i, .25 * (-1) ** i)
    b = E.one("boom"); M.add("последняя", b, at(bend(190, 62, .05, .16, .9, up=(1, .5, .25)), .42), 1.0); return M


def pebble(E):
    """Шарики садятся в стенку: деревянные бусины ложатся в деревянную чашу, чем мельче — тем выше. Последний закрыл круг: вдох и щелчок."""
    M = Track(E.sec, (.4, .5)); h = E("hit"); h[:, 1] += 1; lone(M, "бусина", h, .052, lambda j, t, v: at(real("clave", 620 * 2 ** (1.35 * E.u(t)) * V.jit(.10), dur=.07, hi=6500, lo=260), .28 if v > 1.5 else .15), .95)
    c = E.one("chime"); M.add("закрыт", max(0, c - .62), V.seat(), 1.0); return M


def train(E):
    """Поезд: стыки рельсов «ту-тук», каждый тройник — деревянный кубик о стенку, к концу целая горка кубиков."""
    M = Track(E.sec, (.5, .6)); s, h = E("split"), E("hit"); s[:, 1] = 1; t = .05
    while t < E.sec - 1.0: g = .30 * (1 - .25 * E.u(t)); M.add("рельсы", t, V.seam(1.0), .80, -.3); M.add("рельсы", t + .085, V.seam(.8), .62, .3); t += g * 1.9
    lone(M, "кубик", s, np.interp(E.u(s[:, 0]), [0, .5, 1], [.10, .085, .070]), lambda j, t, v: at(real("block", 430 * 2 ** (.9 * E.u(t)) * V.jit(.09), j=(0, 1, 2, 3), dur=.085, hi=5600, lo=220), .30), .95)
    bank = [V.dok(.8) for _ in range(20)]; t = np.repeat(s[:, 0], 2) + rg.uniform(.01, .09, 2 * len(s)); M.swarm("горка", t, rg.integers(0, 20, len(t)), crowd(t, .55 * rg.uniform(.3, 1, len(t)), np.interp(np.arange(E.n + 9), [0, E.n], [.25, .6]), E.n + 9), rg.uniform(-.8, .8, len(t)), bank)
    for t, _ in h: M.add("упёрся", t, V.gate_in(0, .9), .7)
    b = E.one("boom"); M.add("вытолкнул", b, V.stomp(1.0), 1.1); u = rg.random(160) ** 1.6 * .8; M.swarm("кубики", b + .05 + u, rg.integers(0, 20, 160), .9 * (1 - u / .95) * rg.uniform(.4, 1, 160), rg.uniform(-1, 1, 160), bank); return M


def organ(E):
    """Трубы: шар упал на трубу — стеклянная бутылочка «пок», у каждой трубы своя высота; золотая добавляет двух — колокольчик из бутылочки. Уронил: глухо."""
    M = Track(E.sec, (.5, .5)); h = E("hit"); h[:, 1] = 1; P = 300 * 2 ** (np.array([0, 3, 5, 8, 10, 13, 15]) / 12.0); keep = lone(M, "труба", h, .062, lambda j, t, v: V.tube(float(P[rg.integers(7)]) * V.jit(.01), 1.0), .95)
    v = np.array(E.v, float); a = int(E.a * FPS)
    for k in range(a + 1, min(len(v), int(E.b * FPS))):
        if v[k] > v[k - 1]: t = k / FPS - E.a; M.add("ещё два", t, V.tube(720, .8), .7, .2); M.add("ещё два", t + .06, V.tube(900, .8), .6, .4)
    between(M, "летят", h[h[:, 0] < E.one("drop"), 0], E.one("drop"), lambda t, u: V.swing(1.0 + .5 * E.u(t)), .62, .50, (.13, .24))      # шары в воздухе: короткое дыхание
    d = E.one("drop"); M.add("мимо", d, V.pumpf(2.0), 1.4); M.add("мимо", d + .22, V.pumpf(1.2), 1.0); return M


def funnel(E):
    """Каждый удар срезает уголок: кубик льда о стекло — «цок», крошка сыплется в чашу. Полна: чаша глухо звякнула."""
    M = Track(E.sec, (.6, .4)); s = E("split"); lone(M, "цок", s, np.interp(E.u(s[:, 0]), [0, 1], [.085, .070]), lambda j, t, v: V.shard(720 * 2 ** (1.0 * E.u(t)), 1.5), 1.0)
    bank = [V.shard(1500 * 2 ** (q / 10), .7) for q in range(8) for _ in range(5)]; n = np.clip(2 * s[:, 1], 2, 8).astype(int); t = np.repeat(s[:, 0], n) + rg.uniform(.05, .34, n.sum()); M.swarm("крошка", t, rg.integers(0, 40, len(t)), crowd(t, .7 * rg.uniform(.2, 1, len(t)), np.interp(np.arange(E.n + 9), [0, E.n], [.35, .7]), E.n + 9), rg.uniform(-.7, .7, len(t)), bank)
    b = E.one("boom"); M.add("полна", b, V.bowl(1.1), 1.0); u = rg.random(110) ** 1.5 * .7; M.swarm("осыпь", b + u, rg.integers(0, 40, 110), .8 * (1 - u / .8) * rg.uniform(.3, 1, 110), rg.uniform(-.8, .8, 110), bank); return M


def jaws(E):
    """Челюсти давят: шаг по морозному снегу, с каждым разом глубже. Шары о стенку — тонкий лёд. Лопнуло: барабан и ливень льдинок."""
    M = Track(E.sec, (.5, .5)); h, s = E("hit"), E("split"); h[:, 1] = np.minimum(h[:, 1], 6)
    for i, (t, n) in enumerate(s): g = min(1.0, math.log2(1 + n) / 8); M.add("хрум", t - .03, V.crunch(1.2, .20 + .16 * g, 24 + int(70 * g)), .9 + .35 * g)
    lone(M, "ледок", h, np.interp(E.u(h[:, 0]), [0, .4, 1], [.11, .085, .08]), lambda j, t, v: V.rime(1.0, 660 * 2 ** (-.8 * E.u(t)) * V.jit(.14)), .80)
    bank = [V.rime(.8) for _ in range(30)]; n = np.clip(h[:, 1] * 2, 1, 9).astype(int); t = np.repeat(h[:, 0], n) + rg.uniform(0, .07, n.sum()); M.swarm("льдинки", t, rg.integers(0, 30, len(t)), crowd(t, .5 * rg.uniform(.2, 1, len(t)), np.interp(np.arange(E.n + 9), [0, E.n], [.2, .6]), E.n + 9), rg.uniform(-.9, .9, len(t)), bank)
    b = E.one("boom"); q = np.sort(np.r_[h[:, 0], s[:, 0]]); between(M, "скользят", q[q < b], b, lambda t, u: V.rime(.8, 900 * 2 ** rg.uniform(-.4, .5)), .40, .60, (.10, .20)); M.add("давят", s[-2, 0] + .35, V.strain(max(.3, s[-1, 0] - s[-2, 0] - .45)), .55)
    M.add("лопнуло", b, at(V.bass(), .50), 1.0); u = rg.random(900) ** 1.6 * .95; M.swarm("ливень", b + .03 + u, rg.integers(0, 30, 900), .85 * np.exp(-u / .35) * rg.uniform(.3, 1, 900), rg.uniform(-1, 1, 900), bank); return M


def sort(E):
    """Полоски встают по местам: карта ложится на стол; порядок полный — пробежали пальцем по всей колоде."""
    M = Track(E.sec, (.7, .4)); s = E("tick"); s[:, 1] = 1; lone(M, "карта", s, .058, lambda j, t, v: V.card(1.0 + .25 * (j % 5 == 0)), 1.0)
    b = E.one("ding"); u = np.linspace(0, .60, 34)
    for i, t in enumerate(u): M.add("колода", b - .62 + t, V.riffle(1, 1.0 + .5 * i / 34), .55 + .45 * i / 34, -.8 + 1.6 * i / 34)
    M.add("стопка", b + .02, V.stamp(0.2), .9); return M


def maze(E):
    """Вода ищет выход: пузырьки бегут по коридорам, тупик залит — «плюм». Полно: бутылка допивает себя."""
    M = Track(E.sec, (.4, .5)); p = E("plip"); b = E.one("ding"); t = .05; j = 0
    while t < b - 1.55:
        u = t / b; M.add("пузырёк", t, V.spat(.62 * 2 ** (.8 * u) * 2 ** rg.uniform(-.30, .30), 1.0), .62 * rg.uniform(.5, 1), .7 * math.sin(j * .55)); t += rg.uniform(.07, .19) * (1.15 - .35 * u); j += 1
    for i, (t, _) in enumerate(p):
        if t < b - .5: M.add("тупик", t, V.kerplunk(1.0), .52, .6 * math.sin(i * 1.7))
    M.add("полно", max(0, b - 1.62), V.chirp(1.6), 1.0); M.add("полно", b, V.kerplunk(1.0), .75); return M


def domino(E):
    """Костяшки — бамбуковые трубочки: чем ближе к середине спирали, тем короче и выше; последняя — самая большая."""
    M = Track(E.sec, (.4, .4)); c = E("clack"); b = E.one("ding"); c[:, 1] = 1; k = front(c[:, 0], c[:, 1], .040); ph = np.arange(len(c))
    for i in np.where(k)[0]: t = c[i, 0]; M.add("бамбук", t, V.bamboo(330 * 2 ** (1.35 * t / b) * V.jit(.035), .62), .85 * (1.0 if i % 4 == 0 else .72), .75 * math.sin(t * 2.6 * (1 + 1.6 * t / b)))
    M.add("последняя", b, V.bamboo(170, 1.0), 1.1); M.add("последняя", b + .14, V.bamboo(170, .7), .6); M.add("последняя", b + .24, V.bamboo(170, .5), .4); return M


def paint(E):
    """Мокрый шар прокатился по стенке: короткое влажное «вжк», краска шлёпнула. Всё закрашено: холст натянули."""
    M = Track(E.sec, (.4, .5)); s = E("brush")
    for i, (t, _) in enumerate(s): M.add("кисть", t, V.glance(rg.uniform(.75, 1.35)), 1.7 * rg.uniform(.7, 1), .7 * math.sin(i * 1.3)); M.add("шлёп", t, V.pat(.8) if i % 3 == 0 else V.pof(1.0), .42, .7 * math.sin(i * 1.3))
    t = .10; roll = [at(hiss(320, 1500, .030, .030), .05) for _ in range(12)]; j = 0
    while t < E.one("ding") - .1: M.add("катится", t, roll[j % 12], 1.0, .6 * math.sin(t * 2.1)); t += rg.uniform(.05, .09); j += 1
    M.add("холст", E.one("ding"), V.banner(), 1.0); return M


def merge(E):
    """Одинаковые слились: «поп» губами, чем больше шар — тем ниже. Новый рекорд: надутая резина."""
    M = Track(E.sec, (.4, .5)); s = E("bloop"); s[:, 1] = np.maximum(0, s[:, 1]); v = s.copy(); lone(M, "поп", v, .060, lambda j, t, k: V.lip(2.7 * 2 ** (-k / 5.5), 1.0), .95)
    V_ = np.array(E.v, float); a = int(E.a * FPS)
    for k in range(a + 1, min(len(V_), int(E.b * FPS))):
        if V_[k] > V_[k - 1]: M.add("рекорд", k / FPS - E.a, V.bomp(520 * .92 ** math.log2(V_[k]), 1.4), .8)      # на шаре число 2…512, тон — по шагам
    return M


def popcorn(E):
    """Попкорн: зерно прыгнуло — мягкое воздушное «пумф», шелуха хрустнула; зёрна на дне дрожат от жара."""
    M = Track(E.sec, (.5, .7)); s = E("pam"); b = E.one("ding"); s[:, 1] = 1; k = front(s[:, 0], s[:, 1], .045); X = rg.uniform(-.7, .7, len(s))
    for i in range(len(s)): t = s[i, 0]; g = .95 if k[i] else .5; f = 300 * 2 ** rg.uniform(-.5, .6); M.add("пумф", t, mix(at(real("punchr", f, j=(1, 3), dur=.06, hi=3600, lo=130), .24), late(V.husk(1.3), .012), late(V.husk(.9), .040), .5 * at(bend(f * .9, f * 1.7, .012, .020, .09, up=(1, .2)), .16)), g * rg.uniform(.8, 1.05), float(X[i]))
    t = .03; j = 0
    while t < b: r = 1 - .75 * t / b; M.add("зёрна", t, V.husk(.9), .55 * r * rg.uniform(.4, 1), rg.uniform(-.5, .5)); t += rg.uniform(.03, .10) / max(.35, r); j += 1
    M.add("крышка", b + .16, V.gate_in(-6, .9), .9); return M


def balloons(E):
    """Шар надулся: палец пискнул по резине, хлоп; крупный — ниже. Последний: хлопок и воздух вышел."""
    M = Track(E.sec, (.3, .4)); s = E("wrap"); f = 190 * 2 ** rg.uniform(-.45, .75, len(s)); X = rg.uniform(-.75, .75, len(s)); last = len(s) - 1
    for i, (t, _) in enumerate(s):
        if i == last: M.add("последний", t, V.sigh(), 1.2); continue
        M.add("хлоп", t, V.poof(float(f[i]), 1.0), .95 * rg.uniform(.85, 1), float(X[i]))
        if i % 3 == 0 and t > .2: M.add("писк", t - .15, V.squeal(float(f[i]) * 2.4, .7), .42, float(X[i]))
    t = .04; j = 0
    while t < s[-1, 0]: M.add("трутся", t, V.bomp(rg.uniform(150, 330), .7), .50 * rg.uniform(.4, 1), rg.uniform(-.7, .7)); t += rg.uniform(.10, .30); j += 1
    return M


def blackhole(E):
    """Звезда ушла за край: край бокала вспыхнул и погас. Последние — всё ниже и реже. Дыра закрылась: глубокая капля."""
    M = Track(E.sec, (.4, .7)); s = E("chime"); b = E.one("boom"); s[:, 1] = 1; T = np.interp(E.u(s[:, 0]), [0, .5, 1], [.17, .13, .20]); lone(M, "блик", s, T, lambda j, t, v: V.gleam(1500 * 2 ** (-1.1 * t / b) * 2 ** (rg.integers(-3, 4) / 12)), .85)
    bank = [V.ting(2400 * 2 ** (-q / 7), .10) for q in range(14) for _ in range(3)]; t = np.repeat(s[:, 0], 3) + rg.uniform(0, .12, 3 * len(s)); M.swarm("искры", t, np.clip((rg.integers(0, 12, len(t)) + 30 * t / b).astype(int), 0, 41), crowd(t, .6 * rg.uniform(.2, 1, len(t)), np.full(E.n + 9, .55), E.n + 9), rg.uniform(-.9, .9, len(t)), bank)
    t = .1
    while t < b - .3: M.add("тянет", t, V.heave(1.3), .8, .6 * math.sin(t * 2.4)); t += .46 - .16 * t / b
    M.add("закрылась", b, V.implode(), 1.6); return M


def panes(E):
    """Стекло: плитка треснула и звякнула; шар о раму — ногтем по окну. Последняя: толстое стекло и тихий звон."""
    M = Track(E.sec, (.4, .5)); s, w = E("tink"), E("tyk"); b = E.one("ding"); s = s[s[:, 0] < b - .01]; s[:, 1] = 1; lone(M, "плитка", s, .066, lambda j, t, v: V.pane(560 * 2 ** rg.uniform(-.35, .65), 1.0, .3) if j % 3 else V.crick(1.5), .50)
    bank = [V.ting(1500 * 2 ** (q / 8), .10) for q in range(12) for _ in range(3)]; t = np.repeat(s[:, 0], 3) + rg.uniform(.02, .16, 3 * len(s)); M.swarm("осколки", t, rg.integers(0, 36, len(t)), crowd(t, .55 * rg.uniform(.2, 1, len(t)), np.full(E.n + 9, .45), E.n + 9), rg.uniform(-.9, .9, len(t)), bank)
    for t, _ in w[w[:, 0] < b]: M.add("рама", t, V.peck(.5), .55, rg.uniform(-.6, .6))
    M.add("последняя", b, V.pane(330, 1.0, 1.0), .95); M.add("последняя", b + .03, V.ting(660, .32), .8); M.add("последняя", b + .20, V.ting(990, .20), .7); return M


def rocket(E):
    """Топливо: шарики падают в бак, чем полнее — тем выше. Люк закрыт: замок. Старт: тёплый гул и долгий выдох вверх."""
    M = Track(E.sec, (.4, .4)); s = E("click"); k = E.one("tyk"); b = E.one("boom"); s[:, 1] = 1; lone(M, "бак", s, .062, lambda j, t, v: V.gate_in(-3 + 13 * t / k, 1.15), .90)
    bank = [V.clack(620 * 2 ** (q / 9), .8) for q in range(8) for _ in range(3)]; t = np.repeat(s[:, 0], 2) + rg.uniform(.02, .20, 2 * len(s)); M.swarm("катятся", t, rg.integers(0, 24, len(t)), .34 * rg.uniform(.2, 1, len(t)), rg.uniform(-.5, .5, len(t)), bank)
    M.add("люк", k - .10, V.unlock(), 1.0); q = [k + (b - k) * v for v in (.22, .48, .74)]; [M.add("отсчёт", t, V.metro(.8, 1.0 + .12 * i), .8) for i, t in enumerate(q)]
    n = int((E.sec - b) * SR); t = np.arange(n) / SR; T = n / SR; x = rg.normal(0, 1, n); low = lp(lp(x, 260), 260); mid = lp(x, 1500) - lp(x, 420); low /= low.std(); mid /= mid.std(); e = np.clip(t / .18, 0, 1) * np.clip((T - t) / .5, 0, 1) ** .7; M.add("старт", b, (low * .16 + mid * .055 * (1 - .4 * t / T)) * e, .95); M.add("старт", b, at(bend(70, 118, .5, .55, 1.4, .02, (1, .5, .2)), .30), 1.0); return M


NAMES = "star sponge gates strings pebble train organ funnel sort maze domino jaws paint merge popcorn balloons blackhole panes rocket".split()


def make(name):
    rg.bit_generator.state = np.random.default_rng(800 + NAMES.index(name)).bit_generator.state; E = Ev(name); M = globals()[name](E); o = M.out(-20.0); save(OUT / f"o_{name}.wav", o)
    m = np.abs(o).max(1); w = int(.02 * SR); e = np.sqrt(np.add.reduceat((o ** 2).mean(1), np.arange(0, len(o), w)) / w); q = e < 10 ** (-52 / 20); r = np.diff(np.flatnonzero(np.r_[True, ~q, True])).max() * .02
    k = int(.4 * SR); c = np.r_[0, np.cumsum((o ** 2).sum(1))]; st = np.sqrt((c[k:] - c[:-k]) / k); P = np.abs(np.fft.rfft(o.mean(1))) ** 2; F = np.fft.rfftfreq(len(o), 1 / SR); cen = (P * F).sum() / P.sum()
    return name, f"{E.sec:.1f} с, звуков {len(M.ev)}, громкость {loudness(o):.1f}, самые громкие 0,4 с {20 * math.log10(st.max()) - .7:.1f}, пик {m.max():.2f}, тишина до {r:.2f} с, центр {cen:.0f} Гц, выше 5 кГц {P[F > 5000].sum() / P.sum():.3f}, ограничитель {M.red:.1f} дБ"


def spectrum(a):
    from scipy import signal
    ed = np.geomspace(60, 14000, 25); f, _, Z = signal.stft(a.mean(1), SR, nperseg=1536, noverlap=1024, boundary=None, padded=False); p = (np.abs(Z) ** 2).mean(1); v = np.array([p[(f >= u) & (f < w)].sum() for u, w in zip(ed, ed[1:])]); return 10 * np.log10(v / v.sum() + 1e-6)


def twins():
    from scipy.io import wavfile
    S = {}
    for k in NAMES: _, a = wavfile.read(OUT / f"o_{k}.wav"); S[k] = spectrum(a.astype(float) / (32768 if a.dtype == np.int16 else 1))
    R = sorted((float(np.sqrt(((S[a] - S[b]) ** 2).mean())), a, b) for i, a in enumerate(NAMES) for b in NAMES[:i]); print("самые похожие:", " | ".join(f"{a}–{b} {d:.1f}" for d, a, b in R[:12])); return R


if __name__ == "__main__":
    if sys.argv[1:] == ["twins"]: twins(); sys.exit()
    from multiprocessing import Pool
    with Pool(2) as p:
        for r in p.imap_unordered(make, sys.argv[1:] or NAMES, chunksize=1): print(*r, sep=": ", flush=True)
