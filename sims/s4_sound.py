"""Звук роликов «Зубастый» и «Ножницы»: только события из кадра, без музыки и фона; у каждой сцены свои голоса (s4_voice.py).
Формат — по замеру лучших роликов ниши: сухо, между звуками тишина, тело низкое, к концу громче. Ножницы пока на старом движке (Mix).
python3 s4_sound.py maw | eat | wedge | blades → out/s2d04/s01.wav … s04.wav | shears → out/s2d05/s01.wav | twins — не похожи ли сцены друг на друга"""
import math, sys
import numpy as np
from numba import njit
import s4_voice as Q
from s3_base import CX, CY, HERE, R
from s3_sound import SR, Mix, ball, bubble, hz, lp, rg, sweet
from s3_voice import celesta, cork, drop, glass, mix, puff, thump, tick, tone, wood
from sound_kit import foley, loudness, pitch, save, trim

GAP = .050


def live(kind, j, semi=0.0, dur=.12, hi=9500, lo=180):
    """Живая запись CC0: сдвиг высоты, чистый хвост, пик 1."""
    s = trim(pitch(np.asarray(foley()[kind][j], float), semi))[: int(dur * SR)]; s = lp(s - lp(s, lo), hi); k = min(480, len(s) // 3); s[-k:] *= np.linspace(1, 0, k); return s / np.abs(s).max()


def late(a, sec): return np.r_[np.zeros(int(sec * SR)), a]


def shkk(q=1.0, back=False):
    """Лезвие скользит по лезвию: шелест стали, яснее к концу; закрылись — тихий «тик» с коротким звоном."""
    T = .15 if not back else .13; n = int(T * SR); t = np.arange(n) / SR; x = rg.normal(0, 1, n); a, b = lp(x, 6200) - lp(x, 2600), lp(x, 11000) - lp(x, 5200); k = t / T; w = a * (1 - k) + b * k if not back else b * (1 - k) + a * k; w = w / w.std() * .085 * (k ** 1.5 if not back else np.sin(np.pi * k) ** 1.5 * .6); w[-120:] *= np.linspace(1, 0, 120)
    if back: return w * q
    ring = tone(3130, [(1, 1, .035), (1.58, .6, .026), (2.37, .3, .016)], att=.0006); return mix(w * q, late(mix(.17 * ring, .30 * tick(9500, .0012), .20 * live("tick", 5, 2, .05, 9000, 900)), T))


def chosen(ev, gap, last=()):
    """Кого слышно: сначала сильные; ближе gap друг к другу и к уже занятым моментам не ставим."""
    T = sorted(last); keep = []
    for q in np.lexsort((ev[:, 0], -ev[:, 1].round(1))):
        t = ev[q, 0]; i = np.searchsorted(T, t); g = gap * (1 + .4 * ((q * 7) % 5) / 4)
        if (i and t - T[i - 1] < g) or (i < len(T) and T[i] - t < g): continue
        T.insert(i, t); keep.append(q)
    return np.sort(np.array(keep, int))


def quiet(ev, busy): return ev[[not any(a <= t <= b for a, b in busy) for t in ev[:, 0]]]


def pops(M, t0, items, scale, voice, gain, gap=.041):
    """Разрезанные шары: до восьми — каждый со своим хлопком, дальше восемь чётких подряд по всей волне. items: (миг, x от −1 до 1, доля высоты)."""
    n = len(items); o = []; last = t0 - gap
    for a, w in enumerate(np.unique(np.linspace(0, n - 1, min(n, 8)).round().astype(int))):
        t, x, p = items[w]; t = max(t, last + gap + rg.uniform(0, .005)); last = t; M.add("укус", t, voice(scale[int(round(p * (len(scale) - 1)))], .95), gain * (1 - .02 * a), x); o.append(t)
    return o


class Track:
    """Сухая дорожка: ни комнаты, ни фона — между звуками настоящая тишина, как у лучших роликов."""
    def __init__(s, sec, air=(0, 0)): s.sec = sec; s.air = air; s.n = int((sec + 2) * SR); s.bus = {}; s.ev = []

    def add(s, bus, t, a, g=1.0, x=0.0):
        i = int(round(t * SR)); a = np.asarray(a, float)[: s.n - i]; q = float(np.clip(x, -1, 1)) * .5; o = s.bus.setdefault(bus, np.zeros((s.n, 2))); o[i:i + len(a), 0] += a * g * math.sqrt(1 - q); o[i:i + len(a), 1] += a * g * math.sqrt(1 + q); s.ev.append((t, bus, g))

    def swarm(s, bus, T, K, G, X, bank):
        """Тысячи событий, каждое со своим звуком: K — какой голос из bank."""
        m = max(map(len, bank)); L = np.array([len(q) for q in bank]); A = np.zeros((len(bank), m)); [A.__setitem__((i, slice(0, len(q))), q) for i, q in enumerate(bank)]; _swarm(s.bus.setdefault(bus, np.zeros((s.n, 2))), (np.asarray(T) * SR).astype(np.int64), np.asarray(K, np.int64), np.asarray(G, float), np.clip(X, -1, 1) * .5, A, L); s.ev += [(float(t), bus, float(g)) for t, g in zip(T, G)]

    def out(s, lufs=-16.0):
        """air — на сколько ярче верх (от 1,3 и от 5 кГц) и, третьим числом, больше или меньше низа (до 260 Гц): касания слышны ясно, у каждой сцены свой окрас."""
        o = sum(s.bus.values())[: int(s.sec * SR)]; a, b, *l = s.air; l = l[0] if l else 0.0; o = np.stack([c + a * (c - lp(c, 1300)) + b * (c - lp(c, 5000)) + (l * lp(lp(c, 260), 260) if l else 0) for c in o.T], 1); o = o * 10 ** ((lufs - loudness(o)) / 20); w = int(.003 * SR); lim = .86; pk = np.abs(o).max(1); env = np.maximum.reduceat(np.r_[pk, np.zeros(w - len(pk) % w)], np.arange(0, len(pk), w)); need = np.minimum(1, lim / np.maximum(env, 1e-9)); need = np.minimum(np.minimum(need, np.r_[need[1:], 1]), np.r_[1, need[:-1]])
        for i in range(1, len(need)): need[i] = min(need[i], need[i - 1] + (1 - need[i - 1]) * .06)
        s.red = 20 * math.log10(need.min()); s.act = float((need < .98).mean()); return np.clip(o * np.interp(np.arange(len(o)), (np.arange(len(need)) + .5) * w, need)[:, None], -.89, .89)


@njit(cache=True)
def _swarm(o, T, K, G, X, A, L):
    for e in range(len(T)):
        i, k = T[e], K[e]; l, r = G[e] * math.sqrt(1 - X[e]), G[e] * math.sqrt(1 + X[e])
        for j in range(min(L[k], len(o) - i)): v = A[k, j]; o[i + j, 0] += v * l; o[i + j, 1] += v * r


def impacts(z, g, thr=70.0):
    """Все столкновения из записи: шар за кадр сменил скорость не от тяжести, а от удара. Время внутри кадра — случайное. → t, x, сила, радиус, номер."""
    off = np.r_[0, np.cumsum(z["m"].astype(int))]; F, N = len(z["m"]), len(z["hue"]); X = np.full((F, N, 2), np.nan, np.float32); Q = np.zeros((F, N), np.float32)
    for f in range(F): i = z["I"][off[f]:off[f + 1]]; X[f, i] = z["P"][off[f]:off[f + 1]]; Q[f, i] = z["R"][off[f]:off[f + 1]]
    V = np.diff(X, axis=0) * 60; D = np.diff(V, axis=0); D[..., 1] -= g / 60; d = np.hypot(D[..., 0], D[..., 1]); f, i = np.where(np.nan_to_num(d) > thr); return np.c_[(f + 1 + rg.random(len(f))) / 60, X[f + 1, i, 0], d[f, i], Q[f + 1, i], i]


def maw(z):
    """Крепкая деревянная пасть. Стук всех шаров друг о друга и о дёсны (каждое столкновение из физики), «клом» челюстей, треск скорлупы — свой у каждого разрезанного шара,
    скрип от натуги, зубы-пробки, мягкий взрыв и осыпь."""
    M = Track(len(z["cnt"]) / 60, (.9, 1.6)); C = 1235.0; done, burst = float(z["done"]), float(z["burst"]); pan = lambda x: (np.asarray(x) - C) / 520; b = z["births"]; e = impacts(z, 1500.0); shut = z["closed"]
    ph = z["ph"]; op = np.where((ph[1:] == 3) & (ph[:-1] == 2))[0] + 1; quiet = np.isin(ph, (1, 2)); [quiet.__setitem__(slice(i - 1, i + 4), True) for i in op]; e = e[~quiet[np.minimum((e[:, 0] * 60).astype(int), len(ph) - 1)]]      # пока челюсть давит и в миг, когда раскрывается, слышны челюсть и треск
    e = e[e[:, 0] < burst - .04]; r = e[:, 3]; v = np.minimum(e[:, 2] / 900, 1.2); cls = np.clip(np.round(4.2 * np.log2(44 / np.maximum(r, 4.4)) / math.log2(10)).astype(int), 0, 4); bank = [Q.knock(152 * 1.11 ** k, u) for k in range(5) for u in (.4, 1.0) for _ in range(30)]; K = cls * 60 + (v > .40) * 30 + rg.integers(0, 30, len(e)); dull = [lp(q, 2600) for q in bank]; K += np.where(rg.random(len(e)) < np.interp(e[:, 0], [7, 9.5], [0, .85]), len(bank), 0); bank = bank + dull; far = np.interp(e[:, 0], [0, done, done + .5], [1, 1, .45]); G = 1.0 * v ** 1.25 * (r / 44) ** .95 * far; fr = (e[:, 0] * 60).astype(int); E = np.bincount(fr, G ** 2, minlength=len(ph)); top = np.interp(np.arange(len(ph)) / 60, [0, 5, 10, 15, done, done + .6], [.5, .22, .10, .12, .14, .07]); G *= np.sqrt(np.minimum(1, top / np.maximum(E, 1e-9)))[fr]      # разом ударившая тысяча не громче, чем положено толпе
    M.swarm("стук", e[:, 0], K, G, pan(e[:, 1]), bank)
    cracks = [Q.nut(320 * 1.14 ** k, .9) for k in range(6) for _ in range(20)] + [Q.crumb(560 * 1.13 ** (k % 6), .9) for k in range(90)]      # последние 90 — мягкие, для большой толпы
    for k, t in enumerate(shut):
        g = k / 12; q = b[(b[:, 0] >= t) & (b[:, 0] < t + .5)]; q = q[np.argsort(q[:, 0], kind="stable")]; n = len(q); M.add("челюсть", t - .010, Q.jaw(g), .62 + .22 * g); w = t + .018 + (q[:, 0] - t) * (1 + 1.9 * g); w = np.maximum(w, w[0] + np.arange(n) * .021) if n < 9 else w + rg.uniform(0, .02, n); soft = rg.random(n) < min(.90, max(0, (k - 3) / 4)); M.swarm("треск", w, np.where(soft, 120 + rg.integers(0, 90, n), min(4, int(round(4 * g))) * 20 + rg.integers(0, 40, n)), np.full(n, 2.1 * n ** -.40) * rg.uniform(.7, 1, n) * np.where(soft, 1.25, 1.0 if k < 7 else .72), pan(q[:, 1]) + rg.uniform(-.2, .2, n), cracks)
    P = z["pops"]; a = done + .42; c = Q.creak(float(P[-1, 0]) - a); M.add("скрип", a, c, .85)
    for i, (t, x, *_) in enumerate(P): M.add("зубы", t, Q.tooth(i), .80 + .012 * i, float(pan(x)))
    M.add("взрыв", burst, Q.boom(), 1.15); n = 230; u = np.sort(rg.random(n) ** 1.9) * 1.55 + .05; M.swarm("осыпь", burst + u, 60 * rg.integers(2, 5, n) + 30 * (u < .7) + rg.integers(0, 30, n), .24 * (1 - u / 1.7) ** 1.3 * rg.uniform(.4, 1, n), rg.uniform(-1, 1, n), bank)
    return M, dict(столкновений=len(e), разрезано=len(b))


def eat(z):
    """Маленький Зубастый: мячики (каждый удар — натянутая кожа, крупный ниже), глоток на каждого съеденного, мягкая колотушка отмечает новое число, «готов» на 1 000,
    большой барабан — удары о босса, пир, втянутый круг-лапша и волна, когда рот накрывает экран."""
    import s4_eat as W2
    S = W2.Scene(); ev, num = z["ev"], z["num"]; R = W2.size(num); M = Track(S.n / 60, (.9, 1.8)); C = 1235.0; pan = lambda x: (x - C) / 520; B = len(num) - 1; end = S.grab; hero = lambda c: float(W2.size(max(2, c))); own = np.sort(ev[ev[:, 1] == 0][:, 0]); last = {}; heard = 0; body = lambda c: (hero(c) / 190) ** .55; tl = -9.0
    for i, u in enumerate(S.pop[1:], 1): M.add("появились", float(u) + .05, Q.tom(R[i], .7), .04 + .10 * (R[i] / 190) ** .8, float(pan(z["rec"][0, i, 0])))
    h = ev[(ev[:, 1] == 1) | (ev[:, 1] == 2)]; h = h[(h[:, 6] > 160) & (h[:, 0] < end)]; mine = set(h[chosen(h[:, [0, 6]], .125, own), 0])      # свои удары героя: два ближе 0,13 с сливаются в один, у самого укуса слышен укус
    for t, k, i, j, x, y, v, c in ev:
        k, i, j = int(k), int(i), int(j)
        if t > end or k == 0 or (k < 3 and t not in mine): continue
        if k in (1, 2):                                                        # сам Зубастый: о того, кто больше, и о круг
            g = min(1, v / 1100); M.add("мячик", t, Q.tom(max(R[j], hero(c)), g) if k == 1 else Q.hoop(hero(c), g), (.05 + .75 * g ** 1.6) * body(c) * (1.5 if j == B and k == 1 else 1), float(pan(x))); heard += 1
        else:                                                                  # остальных слышно, когда их сильно толкнули
            r = R[i] if k == 4 else min(R[i], R[j]); g = min(1, v / 700)
            if g < .50 or t - tl < .22: continue                                 # тихая возня молчит: между ударами должна быть тишина
            tl = t; M.add("соседи", t, Q.tom(r, g * .8) if k == 3 else Q.hoop(r, g * .8), .26 * g * body(c), float(pan(x))); heard += 1
    for t, j, F, d, r, c in S.fly:
        x = float(pan(S.hp[min(S.n - 1, int(t * 60)), 0]))
        if num[j] == W2.BOSS: M.add("глоток", t + .02, Q.feast(), 1.15, x * .4); [M.add("глоток", t + F + q, Q.munch(a), .80, x * .4) for a, q in enumerate((.03, .33, .58))]; M.add("число", t + F + .10, Q.mark(1000), .75); continue
        near = own[(own > t)]; tight = len(near) and near[0] - t < .10; M.add("глоток", t + .015, Q.gulp(r, 0), (.54 + .34 * min(1, r / 110)) * (.45 + .55 * body(c)), x)
        if c >= 1000: M.add("число", t + F + .06, Q.ready(), .95)
        elif not tight: M.add("число", t + F + .05, Q.mark(c), .36 + .34 * body(c), x)
    M.add("глоток", S.grab - .01, Q.munch(3), .7); M.add("лапша", S.grab + .02, Q.slurp(S.pull), .95); M.add("экран", S.leap - .02, Q.swallow_all(S.t_end - S.leap + .02), 1.0); return M, dict(съедено=len(S.fly), ударов_слышно=heard, из=int((ev[:, 1] > 0).sum()))


def wedge(z):
    """№3 «Клин»: каждый раздавленный шар — «пок» и два пузырька вверх; за взмах они бегут застёжкой от оси к краю, всё выше. Клин ложится на упор — «дум» справа, «дом» слева.
    Между ними — стеклянные бусины и плитка круга: каждый удар взят из физики. Конец: круг лопнул, плитки, два мягких взмаха."""
    from s4_wedge import FPS, PV, T0
    n = len(z["cnt"]); M = Track(n / FPS, (.6, .4)); C = 1235.0; pan = lambda x: (np.asarray(x) - C) / 520; burst = float(z["burst"]); b = z["born"]; S = z["shut"]; h = z["hits"]; h = h[(h[:, 0] > T0) & (h[:, 0] < n / FPS)]
    M.add("шар", .02, Q.gold(), .42); full = float(z["cnt"].max()); size = lambda t: np.interp(t, np.arange(n) / FPS, z["cnt"]); g = lambda t: np.log2(np.maximum(1, size(t))) / math.log2(full); up = lambda t: float(np.interp(t, [0, 4, 8, 13, burst - .1, burst + 1], [.40, .50, .62, .95, 1.55, 1.3]))      # к концу громче
    for t, sd, c in S[:-2]: M.add("упор", t, Q.stopper(sd, float(g(t))), .92 * up(t) * (.5 if abs(t - burst) < .1 else 1), .35 * sd)      # два последних — просто остановка, упора там нет; в миг, когда круг лопается, главный звук — круг
    heard = hits = 0; busy = []
    for k in np.unique(b[:, 9]):
        q = b[b[:, 9] == k]; q = q[np.argsort(q[:, 0], kind="stable")]; m = len(q); t0 = q[0, 0]; r = np.hypot(q[:, 1] - PV[0], PV[1] - q[:, 2]); G0 = float(g(t0)); sx = pan(q[:, 1])
        if m <= 9:                                                              # по одному: слышно каждого
            for a, w in enumerate(q): t = max(w[0], t0 + .075 * a); M.add("пузырьки", t, Q.one_two(490 * 1.09 ** (a + (int(k) % 3)), .9), (1.10 - .03 * m) * up(t), float(sx[a]) * .8)
        else:                                                                   # застёжка: у каждого своя пара, высота — от места
            w = t0 + (q[:, 0] - t0) * 1.9 + np.arange(m) * .0016; u = np.clip((r - 130) / 510, 0, 1); base = 430 if S[int(k) - 1][1] > 0 else 383; bank = [Q.plop(base * 2 ** (1.05 * i / 11), .95, 1.0, .0080) for i in range(12) for _ in range(5)]; K = np.minimum(11, np.round(u * 11)).astype(int) * 5; A = 1.75 * m ** -.36 * up(t0); M.swarm("пузырьки", w, K + rg.integers(0, 5, m), A * rg.uniform(.75, 1, m), sx * .8, bank); M.swarm("пузырьки", w + .026 + rg.uniform(0, .008, m), np.minimum(K + 20, 55) + rg.integers(0, 5, m), .38 * A * rg.uniform(.75, 1, m), -sx * .3, bank)
            busy.append((float(w.min()), float(w.max()) + .03))
        heard += m
    own = np.sort(np.r_[S[:, 0], [w[0] for w in busy], [w[1] for w in busy]]); e = np.c_[h[:, 0], np.minimum(h[:, 3] / 900, 1.2) * np.where(h[:, 4] == 1, 1.25, 1), h[:, 1], h[:, 4]]; e = quiet(e, [(a - .012, z1 + .03) for a, z1 in busy] + [(t - .02, t + .07) for t in S[:, 0]]); e = e[e[:, 1] > np.interp(e[:, 0], [0, 5, 8, burst], [.07, .16, .34, .40])]
    for q in chosen(e, .046, own): t, v, x, kd = e[q]; M.add("плитка" if kd == 1 else "бусины", t, Q.tile3(min(1, v)) if kd == 1 else Q.bead(min(1, v)), 1.05 * min(1.1, v) ** 1.1 * (.50 + .50 * up(t)) * float(np.interp(t, [0, 6, 9], [.85, .75, .55])), float(pan(x))); hits += 1
    M.add("круг", burst, Q.shatter(), .85); w = np.sort(rg.random(34) ** 1.7) * .95 + .06; [M.add("плитки", burst + t, Q.tile3(.9, float(rg.choice((587, 698, 784, 880, 1047)))), .34 * (1 - t) ** 1.2 + .05, float(rg.uniform(-1, 1))) for t in w]
    M.add("взмах", S[-3][0] - .24, Q.sweep3(.30, -1), .55, -.3); M.add("взмах", S[-2][0] - .20, Q.sweep3(.30, 1), .50, .3); return M, dict(ударов=len(h), слышно=hits, раздавлено=heard)


def blades(z):
    """№4 «Лопасти»: мягкая клавиатура. Кончики сошлись — рычаг «ка-чк» и низкий толчок; раздавленный шар — тяжёлый пробел и три клавиши вверх, толпой — дробь по клавишам, у каждого своя, от края к оси всё выше;
    между смыканиями шары тихо печатают: у каждого места круга своя клавиша. Конец: храповик всё реже — и «дум», встали."""
    from s4_blades import FPS, RI, T0
    n = len(z["cnt"]); M = Track(n / FPS, (.9, 1.1)); C = np.array([1235.0, 540.0]); pan = lambda x: (np.asarray(x) - C[0]) / 520; stop = float(z["stop"]); b = z["born"]; b = b[np.argsort(b[:, 0], kind="stable")]; h = z["hits"]; L = [t for t, e, c in z["shut"] if e == 0]
    up = lambda t: float(np.interp(t, [0, 3, 6, 10, 15, stop, stop + 1], [.62, .64, .70, .84, 1.05, 1.25, 1.1])); M.add("пружина", .03, Q.spring(), .70)
    for i, t in enumerate(L): M.add("рычаг", t, Q.latch(min(1, i / 6)), .95 * up(t))
    heard = hits = 0; busy = []
    for k, q in enumerate(np.split(b, np.where(np.diff(b[:, 0]) > .30)[0] + 1)):  # раздавленные идут волнами: пауза больше 0,3 с — новая волна
        m = len(q); t0 = float(q[0, 0]); sx = pan(q[:, 1]) * .8; r = np.hypot(q[:, 1] - C[0], q[:, 2] - C[1]) / RI
        if m <= 9:                                                              # по одному: пробел и лесенка
            w = -9.0
            for a, v in enumerate(q): w = max(float(v[0]), w + min(.105, .42 / m)); M.add("пробел", w, Q.trio(228 * 1.075 ** (a + k % 2), .95), (1.12 - .050 * m) * up(t0), float(sx[a]))
            busy.append((t0, w + .20))
        else:                                                                   # дробь: каждый — своя клавиша, раз в 0,08 с под ней пробел
            w = t0 + (q[:, 0] - t0) * 1.35 + np.arange(m) * .0012 + rg.uniform(0, .008, m); F = 168 * 2 ** (np.clip(1.05 - r, 0, 1) * 1.1); bank = [Q.keycap(150 * 2 ** (1.15 * i / 9), .9, j % 2 == 0) for i in range(10) for j in range(6)]; K = np.clip(np.round(9 * np.log2(F / 150) / 1.15), 0, 9).astype(int) * 6 + rg.integers(0, 6, m); A = 2.1 * m ** -.36 * up(t0); M.swarm("дробь", w, K, A * rg.uniform(.75, 1, m), sx, bank); last = -1.0
            for i in np.argsort(w):
                if w[i] - last > .078: last = w[i]; M.add("пробел", w[i], Q.spacebar(1.0, float(rg.choice((104, 112, 121)))), .60 * up(t0), float(sx[i]) * .6)
            busy.append((t0, float(w.max()) + .05))
        heard += m
    own = np.sort(np.r_[L, [w for q in busy for w in q]]); e = np.c_[h[:, 0], np.minimum(h[:, 3] / 1500, 1.2) * np.array([.62, 1.0, .85, .7])[h[:, 4].astype(int)], h[:, 1], h[:, 4], h[:, 2]]; e = e[(e[:, 0] > T0 + .05) & (e[:, 0] < stop + .75)]; e = quiet(e, [(a - .015, z1 + .02) for a, z1 in busy] + [(t - .02, t + .09) for t in L]); e = e[e[:, 1] > np.interp(e[:, 0], [0, 6, 9, 12], [.10, .22, .45, .55])]
    for q in chosen(e, .078, own): t, v, x, kd, y = e[q]; a = math.atan2(y - C[1], x - C[0]); f = 196 * 2 ** (((round((a + math.pi) / (2 * math.pi) * 14) * 5) % 14) / 14 * .62); M.add("клавиши", t, Q.keycap(f if kd == 1 else f * .86, min(1, v), kd == 1), 1.0 * min(1, v) ** .9 * (.60 + .40 * up(t)) * float(np.interp(t, [0, 6, 11], [1, .95, .82])), float(pan(x))); hits += 1
    w = stop - .02; g = .030
    for i in range(9): M.add("храповик", w, Q.ratchet(1 - i / 9), (.62 - .045 * i) * up(stop), .1 * (-1) ** i); w -= g + .012 * (8 - i) ** 1.15
    M.add("замок", stop, Q.lock(), 1.0 * up(stop)); return M, dict(ударов=len(h), слышно=hits, раздавлено=heard)


def shears(M, z):
    S = [76, 79, 81, 83, 86, 88, 91, 93, 95, 98]; UP = [71, 74, 76, 79, 81, 83, 86, 88, 91, 93, 95, 98, 100, 103]; b = z["births"]; own = []; busy = []; heard = 0; L = 640.0; py = CY + 279 * R / 464
    for k, (t0, tc) in enumerate(zip(z["snips"], z["shut"])):
        g = k / 13; a = shkk(.9); M.add("пасть", tc - .15, a, .85); M.add("пасть", tc, thump(48, .6), .36 + .16 * g); q = b[(b[:, 0] >= t0) & (b[:, 0] < tc + .4)]; q = q[np.argsort(q[:, 0], kind="stable")]; it = [(t, (x - CX) / R + .35 * (-1) ** i, min(1, max(0, (py - y) / L) * .55 + .45 * (i / max(1, len(q) - 1)) * min(1, k / 3) + .05 * g)) for i, (t, x, y, *_) in enumerate(q)]
        o = pops(M, min(it[0][0], tc + .012), it, UP, lambda p, v: mix(.72 * glass(p, v), .62 * ball(p, v, True)), .95); own += o; heard += len(o); r = o[-1] + .06; M.add("хлопки", r, shkk(1.0, True), .55); busy.append((t0 + .05, o[-1] + .06))
    h = z["hits"]; h = h[(h[:, 0] > .03) & (h[:, 0] < float(z["cut"]))]; e = quiet(np.c_[h[:, 0], np.minimum(h[:, 3] / 650, 1), (h[:, 1] - CX) / R, (h[:, 2] - CY) / R, h[:, 4], h[:, 5]], busy); e = e[e[:, 1] > np.interp(e[:, 0], [0, 8, 14], [.10, .22, .34])]; keep = chosen(e, GAP + .004, own); prev, tp = None, -1
    for q in keep:                                                                 # о лезвие — стеклянный шарик по стали, о круг — тонкая капля
        t, v, x, y, kd, i = e[q]; g = min(1, t / 15); m = sweet(S[(int(i) * 5 + 1) % (5 + int(round(5 * g)))], prev if t - tp < .16 else None, S); prev, tp = m, t; own.append(t); M.add("хлопки", t, mix(glass(m, v), .14 * v * tone(hz(m) * 2.76, [(1, 1, .05), (1.5, .4, .03)])) if kd == 2 else drop(m, v), (.45 + .5 * v) * (.88 if m > 90 else 1), x)
    d, c, l = float(z["done"]), float(z["cut"]), float(z["last"])
    for i, t in enumerate(d + .46 + np.arange(5) / 9): M.add("хлопки", t, mix(.5 * tone(hz(86 + i), [(1, 1, .022), (2.3, .5, .012)]), .4 * tick(9000)), .34 + .05 * i, (-1) ** i * .6); own.append(t)      # дрожат от натуги: металл дребезжит всё выше
    n = int(.55 * SR); t = np.arange(n) / SR; f = 210 * (1 + .55 * np.exp(-t / .06)) * (1 + .035 * np.sin(2 * np.pi * 23 * t) * np.exp(-t / .2)); ph = 2 * np.pi * np.cumsum(f) / SR; tw = sum(np.sin(j * ph) / j ** 1.25 * np.exp(-t * (6 + 3.4 * j)) for j in range(1, 9)) * np.clip(t / .0012, 0, 1); tw[-2400:] *= np.linspace(1, 0, 2400); tw /= np.abs(tw).max()
    M.add("пасть", c, mix(.80 * tw, .42 * late(glass(98, .9), .004), .34 * late(glass(103, .9), .034)), .95); own.append(c)      # круг лопнул, как струна
    P, I, off = z["P"], z["I"], np.r_[0, np.cumsum(z["m"].astype(int))]; X = {}; ev = []; tip = 552 * R / 464 * math.sin(math.radians(57))           # лавина: шар перевалил через остриё — событие
    for f in range(int(c * 60), len(z["m"])):
        x, i = P[off[f]:off[f + 1], 0], I[off[f]:off[f + 1]]; o = np.abs(x - CX) > tip + 6; p = X.get("o"); a = np.zeros(16384, bool); a[i[o]] = True
        if p is not None: w = np.where(o & ~p[i])[0]; ev += [(f / 60, .5 + .5 * ((int(i[j]) * 13) % 7) / 6, (x[j] - CX) / R, 0, 2, i[j]) for j in w[:6]]; a |= p
        X["o"] = a
    ev = np.array(ev); ev = quiet(ev, [(0, c + .16), (l + .02, l + .56), (l + 1.75, 99)]); K = chosen(ev, .062, own); a0, a1 = ev[:, 0].min(), l + 1.7
    for q in K: t, v, x, _, _, i = ev[q]; p = (t - a0) / (a1 - a0); m = sweet(S[int(np.clip(round(8.5 * (1 - p) + rg.normal(0, 1.6)), 0, 9))], prev, S); prev = m; own.append(t); M.add("хлопки", t, (glass if i % 3 else drop)(m, v), (.80 - .45 * p) * (.6 + .4 * v), np.clip(x, -1.4, 1.4))
    M.add("пасть", l + .27, shkk(1.1), 1.0)                                      # последний щелчок: остаток выстреливает вверх — хлопки взбегают
    for i in range(9): t = l + .10 + .046 * i; M.add("укус", t, mix(.72 * glass(UP[3 + i], .95), .62 * ball(UP[3 + i], .95, True)), .90, .5 * (-1) ** i); own.append(t)
    M.add("хлопки", l + .82, mix(.75 * celesta(100, .8), .35 * late(celesta(107, .7), .09)), .70); own.append(l + .82); return heard, len(b), len(K) + len(keep), len(e) + len(ev), own


def look(o, M, k):
    """Замер по формату лучших роликов: тишина между звуками (у них в начале сцены 0,08–0,58 времени), где сила звука, размах громкости, звуков в секунду."""
    from scipy import signal
    m = o.mean(1); f, t, Z = signal.stft(m, SR, nperseg=2048, noverlap=2048 - 480, boundary=None, padded=False); P = np.abs(Z) ** 2; e = 10 * np.log10(P.sum(0) + 1e-12); ref = np.percentile(e, 99); T = np.arange(len(e)) / 100; p = P.mean(1); p = p / p.sum(); cen = (P * f[:, None]).sum(0) / (P.sum(0) + 1e-12); q = np.array([10 * np.log10((m[int(a * SR):int(a * SR + 3 * SR)] ** 2).mean() + 1e-12) for a in np.arange(0, len(m) / SR - 3, 1)]); on = np.sort([x[0] for x in M.ev if x[2] > .12]); first = T < T[-1] * .33
    d = dict(тише40=round(float((e[first] < ref - 40).mean()), 2), центр=int(np.median(cen[e > ref - 30])), ниже700=round(float(p[f < 700].sum()), 2), выше3к=round(float(p[f > 3000].sum()), 3), размах=round(float(np.percentile(q, 95) - np.percentile(q, 10)), 1), ограничитель=round(M.red, 1), сжат=round(M.act, 2), LUFS=round(float(loudness(o)), 1)); bad = [n for n, ok in (("в начале нет тишины", d["тише40"] > .075), ("звонко", d["центр"] < 900), ("мало низа", d["ниже700"] > .45), ("громкость ровная", d["размах"] > 6), ("ограничитель давит", d["ограничитель"] > -6)) if not ok]; print(k, d, "| барьер:", bad or "пройден"); return bad


def twins(near=5.4, far=3.4, ok=(('s01', 's02'),)):
    """Правило №1: звук каждой сцены свой. Голоса не повторяются (проверка по коду), а состав звука отличается: у соседних сцен не меньше, чем у ближайших сцен лучших роликов (5,4 дБ; у слабых 2,3), у любых двух — не меньше 3,4. ok — пары, которые пользователь велел не трогать."""
    import inspect, re
    from scipy import signal
    from scipy.io import wavfile
    import s4_sound2 as T
    tool = {"mix", "late", "modes", "hiss", "sub", "fade", "glide", "env", "live", "lp"}; S = dict(s01=maw, s02=eat, s03=wedge, s04=blades, **{f"s{n:02d}": getattr(T, k) for k, n in T.NAMES.items() if hasattr(T, k)}); use = {k: set(q for q in re.findall(r"\b([QV]\.\w+)", inspect.getsource(f)) if q[2:] not in tool) for k, f in S.items()}; ed = np.geomspace(60, 14000, 25); mel = {}; bad = []; cen = {}
    for k in S:
        r, a = wavfile.read(HERE / "out" / "s2d04" / f"{k}.wav"); a = a.astype(float) / (32768 if a.dtype == np.int16 else 1); f, _, Z = signal.stft(a.mean(1), r, nperseg=1536, noverlap=1296, boundary=None, padded=False); p = (np.abs(Z) ** 2).mean(1); v = np.array([p[(f >= u) & (f < w)].sum() for u, w in zip(ed, ed[1:])]); mel[k] = 10 * np.log10(v / v.sum() + 1e-6); cen[k] = int((p * f).sum() / p.sum())
    K = list(S); R = []
    for i, a in enumerate(K):
        for b in K[:i]:
            d = float(np.sqrt(((mel[a] - mel[b]) ** 2).mean())); same = use[a] & use[b]; R.append((round(d, 1), b, a, i - K.index(b) == 1, sorted(same))); (d < (near if R[-1][3] else far) or same) and (b, a) not in ok and bad.append((b, a, round(d, 1), sorted(same)))
    print("центр, Гц:", cen); print("соседи:", " ".join(f"{b[1:]}–{a[1:]} {d}" for d, b, a, n, _ in R if n)); print("самые похожие:", " ".join(f"{b[1:]}–{a[1:]} {d}" for d, b, a, *_ in sorted(R, key=lambda q: q[0])[:14])); print("барьер «звук не повторяется»:", bad or "пройден"); return bad

if __name__ == "__main__":
    k = sys.argv[1]
    if k == "twins": sys.exit(bool(twins()))
    if k in ("maw", "eat", "wedge", "blades"):
        D = HERE / "out" / "s2d04"; f = {"maw": "s01", "eat": "s02", "wedge": "s03", "blades": "s04"}[k]; z = np.load(D / f"{f}.npz"); z = {q: z[q] for q in z.files}; M, info = globals()[k](z); o = M.out(); print(info); bad = look(o, M, k); save(D / f"{f}.wav", o); sys.exit(bool(bad))
    D = HERE / "out" / "s2d05"; z = np.load(D / "s01.npz"); z = {q: z[q] for q in z.files}; M = Mix(len(z["cnt"]) / 60); a, b, c, d, own = shears(M, z); own = np.sort(own); o = M.out(); lu = loudness(o); s = o.mean(1); F = np.abs(np.fft.rfft(s)) ** 2; f = np.fft.rfftfreq(len(s), 1 / SR); per = max(np.searchsorted(own, t + 1) - np.searchsorted(own, t) for t in own)
    bad = [q for q, v in M.clean.items() if v["ok"] < .75] + (["ограничитель давит"] if M.red < -5 else []); print(f"{k}: чистота {M.clean} | делений слышно {a} из {b}, ударов {c} из {d}, в секунду до {per}, пауза до {np.diff(np.r_[0, own]).max():.2f} с | {lu:.1f} LUFS, ограничитель {M.red:.1f} дБ, центр {(F * f).sum() / F.sum():.0f} Гц, низ {F[f < 200].sum() / F.sum():.2f}, выше 5 кГц {F[f > 5000].sum() / F.sum():.3f}\nбарьер:", bad or "пройден")
    save(D / "s01.wav", o); sys.exit(bool(bad))
