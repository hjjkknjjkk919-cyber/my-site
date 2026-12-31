"""Звук сцен ролика s2d09 «Линии»: только события из кадра, без музыки и фона; у каждой сцены свой материал (s9_voice.py), движок и барьер насыщенности — s7_rich.py.
python3 s9_sound.py web | … → out/s2d09/sNN.wav (замер look, барьеры) | twins — звук не повторяется"""
import math, sys
import numpy as np
import s7_rich
import s9_voice as V
from s3_sound import SR
from s4_sound import look, lp
from s6_sound import crowd, front, loudest
from s7_rich import Track as Rich, full
from motion_check import runs
from s3_base import HERE
from sound_kit import save

FPS = 60; D = HERE / "out" / "s2d09"; rg = np.random.default_rng(909); pan = lambda x: np.clip((np.asarray(x, float) - 1330) / 560, -.95, .95)
# сцена: материал ноты, ноты (MIDI), сила нот, комната: секунд, яркость до (Гц), дБ; не чаще чем раз в … с
s7_rich.CFG.clear(); s7_rich.CFG.update(
    s02=("harp", (50, 55, 57, 62, 64, 67, 69, 74), .40, 1.6, 5200, -16, .11), s03=("bottle", (52, 55, 59, 62, 64, 67, 71, 74), .62, 1.1, 4600, -16, .10), s04=("coin", (50, 53, 57, 60, 62, 65, 69), .46, 1.5, 4400, -17, .13), s05=("well", (50, 53, 57, 60, 62, 65, 69), .62, 1.4, 4400, -16, .12), s07=("bowl", (45, 50, 52, 57, 59, 62, 64), .46, 2.2, 4600, -15, .20), s08=("kalimba", (62, 65, 67, 69, 72, 74, 77, 79), .44, 1.2, 5200, -16, .11),
    s09=("hang", (57, 60, 64, 67, 69, 72, 74, 76), .44, 1.5, 5000, -16, .11), s10=("box", (69, 72, 74, 76, 79, 81, 84), .34, 1.4, 5600, -16, .11), s11=("tilewood", (52, 55, 59, 62, 64, 67, 71), .42, 1.0, 4600, -17, .12), s12=("glock", (76, 79, 81, 83, 86, 88), .34, 1.6, 6000, -15, .11), s13=("tube", (45, 48, 52, 55, 57, 60, 64), .74, 1.0, 4600, -16, .10), s14=("toy", (67, 69, 72, 74, 76, 79), .36, 1.2, 5200, -16, .12), s15=("chime", (52, 57, 59, 64, 67, 69, 71), .80, 2.0, 4600, -18, .15),
    s16=("pan", (50, 53, 57, 60, 62, 65), .55, 1.6, 4600, -16, .14), s17=("felt", (45, 50, 52, 57, 59, 62), .44, 1.4, 4200, -16, .14), s18=("bubble", (64, 67, 69, 72, 74, 76, 79, 81), .48, 1.0, 5000, -16, .11), s19=("gong", (45, 48, 53, 55, 60, 64), .52, 2.2, 4200, -13, .15), s20=("plate", (55, 59, 62, 64, 67, 69), .42, 1.5, 4600, -16, .13), s21=("pin", (57, 60, 62, 64, 67, 69), .40, 1.2, 5000, -15, .11), s22=("wood", (60, 62, 65, 67, 70, 72, 74), .42, 1.0, 5000, -16, .11),
    s23=("vibes", (57, 60, 64, 66, 69, 71, 73), .46, 1.7, 5200, -16, .13), s24=("coil", (45, 50, 52, 57, 59, 62, 64), .52, 1.1, 4400, -16, .12), s25=("glass", (45, 50, 54, 57, 62, 64, 69), .34, 1.5, 5000, -18, .12), s26=("crystal", (65, 69, 72, 74, 76, 79, 81, 84), .38, 1.7, 5600, -15, .11), s27=("bell", (55, 59, 62, 66, 67, 71, 74), .38, 2.2, 5400, -14, .14), s28=("stone", (43, 48, 50, 55, 57, 60, 62), .46, 1.3, 4600, -16, .12))
s7_rich.EQ.clear(); s7_rich.EQ.update(dict(s02=(0, 0, 0, 0, 0), s03=(-1.5, 1.7, 0.2, -1, 1.5), s04=(-0, 0.3, -3, -1.8, 3), s05=(-2.1, -0.1, -1, 1, 3.6), s07=(0, 0, 0, 0, 0), s08=(0, 0, 0, 0, 0), s09=(0, 0, -0, -0, 0), s10=(1.1, -1.2, 1.8, -0.9, -0.7), s11=(-0.8, 1, 1, 0.5, -1.4), s12=(0.5, 2.5, -1.7, -1.8, -0), s13=(-2.4, -1.2, -1.3, 0.5, 3.4), s14=(-0.1, 0.1, 0, -0.1, -0), s15=(0, 0, 0, 0, 0), s16=(-0.2, 0, 0, 0, 0), s17=(-0.3, 0.5, 0.3, 0.1, -0.4), s18=(0.1, 0.5, 0, -0.2, -0), s19=(-2.3, 3, -0.7, 0.1, 0.5), s20=(-0.2, -0.8, -2.5, 0.8, 2), s21=(-0.1, 1.9, 0.2, -2.2, 0.5), s22=(0.5, 0.5, 0.8, -0.4, -1.6), s23=(0.1, -0, 0.1, -0.2, 0.1), s24=(-0.4, -3.7, -2.1, 4.1, 0.3), s25=(1.7, 5.4, 0.4, -3.6, -4.2), s26=(-0.3, -0.4, -0.6, 0.2, 1.2), s27=(0, 0, 0, 0, 0), s28=(-3.6, 4.3, 1.1, 0.1, -0.8)))


CUT = dict(s04=1.0, s05=.3, s14=.6, s18=.3, s20=2.0)                                      # столько секунд с конца сцены срезает склейка: там дыра в звуке не считается


class Track(Rich):
    """Та же дорожка и дуга громкости сцены: спокойно, пока зритель разбирается, громче к развязке (точки: секунда, дБ)."""
    arc = (); side = 1.0
    def mix(s): o = super().mix(); m = o.mean(1, keepdims=True); o = m + (o - m) * s.side; return o * 10 ** (np.interp(np.arange(len(o)) / SR, *zip(*s.arc)) / 20)[:, None] if s.arc else o


def shelf(fn, c=8, v=6): return [fn(k / (c - 1), k * v + j) for k in range(c) for j in range(v)]
def pick(u, c=8, v=6): u = np.atleast_1d(np.asarray(u, float)); return np.clip((u * c).astype(int), 0, c - 1) * v + rg.integers(0, v, len(u))
def by(z): e = z["ev"]; return {int(k): e[e[:, 1] == k] for k in np.unique(e[:, 1])}
def ramp(*p): t, g = zip(*p); return lambda x: np.interp(x, t, g)


def mass(M, bus, T, G, X, K, bank, lone, many, gap, top, n):
    """Самые сильные слышны по одному (не чаще gap), остальные — толпа позади не громче top."""
    T, G, X, K = (np.asarray(v) for v in (T, np.broadcast_to(np.asarray(G, float), np.shape(T)).copy(), np.broadcast_to(np.asarray(X, float), np.shape(T)).copy(), K))
    if not len(T): return 0
    f = front(T, G, gap); M.swarm(bus, T[f], K[f], lone * G[f], X[f], bank); e = ~f
    if e.any(): M.swarm(bus, T[e], K[e], crowd(T[e], many * G[e], np.broadcast_to(np.asarray(top, float), n), n), X[e], bank)
    return int(f.sum())


def soft(a, hz_): return lp(lp(np.asarray(a, float), hz_), hz_)


def kicks(O, a, b, G, thr, most=14, top=4000.0):
    """Удары из записи движения: скорость шара за кадр изменилась не от тяжести. → t, x, y, сила."""
    A = O[a:b].astype(np.float64); d = (A[2:] - 2 * A[1:-1] + A[:-2]) * FPS; d[..., 1] -= G / FPS; v = np.hypot(d[..., 0], d[..., 1]); ok = (np.abs(A[1:-1, :, 1]) < 1100) & (np.abs(A[:-2, :, 1]) < 1100) & (np.abs(A[2:, :, 1]) < 1100) & (v > thr) & (v < top); f, i = np.nonzero(ok); h = np.c_[(a + 1 + f) / FPS + rg.uniform(0, 1 / FPS, len(f)), A[1:-1][f, i], v[f, i]]; h = h[np.argsort(h[:, 0])]; return loudest(h, most) if len(h) else h


def web(z):
    """№2: каждая распутанная петля — резинка и короткая струна; чем меньше узлов, тем реже и чище. В конце все нитки встали ровно, и по сети бежит свет."""
    n = len(z["cnt"]); M = Track(n / FPS, (.9, 1.0, -.2)); e = by(z)[0]; done = float(z["done"]); u = e[:, 0] / done; g = .30 + .70 * np.log1p(e[:, 3]) / math.log(700); T = e[:, 0] + rg.uniform(0, 1 / FPS, len(e)); q = np.clip(.10 + .80 * u + rg.uniform(-.14, .14, len(e)), 0, 1); r = ramp((0, .72), (6, .62), (12, .80), (done, 1.0)); extra = np.repeat(np.arange(len(e)), np.minimum(5, (e[:, 3] / 60).astype(int)))
    k = mass(M, "нитки", np.r_[T, e[extra, 0] + rg.uniform(0, .10, len(extra))], np.r_[g, .5 * g[extra]] * r(np.r_[T, e[extra, 0]]), np.r_[pan(e[:, 2] + rg.uniform(-420, 420, len(e))), rg.uniform(-.8, .8, len(extra))], pick(np.r_[q, q[extra]]), shelf(lambda a, j: V.string(a, 1.0, j)), .95, .34, np.interp(np.r_[T, e[extra, 0]], [0, 8, done], [.050, .062, .10]), .34, n)
    M.add("распутана", done - .01, V.untied(), 1.30); [M.add("свет", done + .95 + 1.15 * i + .05 * j, V.string(.35 + .11 * j, 1.0, j), .50 - .05 * i, (-1) ** j * .12 * j) for i in range(3) for j in range(6) if done + .95 + 1.15 * i + .05 * j < n / FPS - .1]; return M, dict(петель=len(e), слышно=k)


def scale(z):
    """№3: пинг-понг сыплется в стакан, чем полнее, тем выше; доска стонет, шар для боулинга катится, стекло бьётся, и шарики скачут по полу."""
    n = len(z["cnt"]); M = Track(n / FPS, (.8, .9, -.2)); b = by(z); e = b[0]; tip, cr = float(z["tip"]), float(z["crash"]); r = ramp((0, .55), (5, .58), (10, .78), (tip, .95)); bank = shelf(V.pingpong, 8, 10); k = mass(M, "пинг-понг", e[:, 0], (.35 + .65 * e[:, 3]) * r(e[:, 0]), pan(e[:, 2]), pick(np.clip(e[:, 4] * .9 + rg.uniform(-.08, .08, len(e)), 0, 1), 8, 10), bank, 1.0, .40, np.interp(e[:, 0], [0, 4, 13], [.050, .055, .070]), .42, n)
    first = np.array([z["X"][i, :2688, 1].max() > -40 for i in range(120)]); M.add("первый", .55, V.pingpong(.0, 0), .75, -.3); M.add("первый", .95, V.pingpong(.05, 1), .6, -.3); M.add("доска", tip - .02, V.plankgroan(), 1.15, 0); M.add("катится", tip + .28, V.bowlroll(cr - tip - .30), .95, .2); M.add("стекло", cr - .01, V.glasscrash(), 1.55, -.3); h = kicks(z["X"][:, :2688], int(cr * FPS) + 2, n - 1, 1700.0, 55, 12); g = np.minimum(1, h[:, 3] / 260) ** .8; mass(M, "по полу", h[:, 0], g, pan(h[:, 1]), pick(np.clip(1.0 - .5 * (h[:, 0] - cr) / 3 + rg.uniform(-.3, .1, len(h)), 0, 1), 8, 10), bank, .95, .36, .040, np.interp(np.arange(n) / FPS, [cr, cr + .8, cr + 3], [.50, .42, .22]), n)
    return M, dict(в_стакане=len(e), слышно=k, по_полу=len(h))


def magnet(z):
    """№4: опилки поворачиваются: чем больше их крутится, тем гуще железная крупа; магнит ложится тяжело, снимается с тягой."""
    n = len(z["cnt"]); M = Track(n / FPS, (.8, .6, -.2)); b = by(z); g = np.asarray(z["g"], float); g = g / np.percentile(g, 99); P, G = z["P"], z["G"]; T, X, A = [], [], []
    for f in range(2, n - 1):
        m = rg.poisson(min(7.0, 9.0 * max(0.0, g[f]) ** .8)); w = np.argsort(-G[f].astype(float) * rg.random(len(P)))[:m]; w = w[G[f][w] > 6]; T += list((f + rg.random(len(w))) / FPS); X += list(P[w, 0]); A += list(G[f][w] / 255)
    T, X, A = np.array(T), np.array(X), np.array(A); u = np.clip(.15 + .6 * A + rg.uniform(-.2, .2, len(A)), 0, 1); r = ramp((0, .8), (8, .85), (12, 1.0), (20, .9)); k = mass(M, "опилки", T, (.35 + .65 * np.clip(A * 2, 0, 1)) * r(T), pan(X), pick(u, 8, 8), [soft(a, 3200) for a in shelf(V.filing, 8, 8)], .62, .20, .052, .24, n); M.arc = ((0, -6.5), (4.3, -5), (8, -3), (12, -.5), (18, 0), (18.1, 2.5))
    [M.add("магнит", float(a[0]) - .01, V.magneton(.9 if i < 3 else .62 + .09 * (i - 3)), (1.15, .85, .85)[i] if i < 3 else .85, float(pan(a[2]))) for i, a in enumerate(b[0])]; [M.add("снят", float(a[0]) - .02, V.magnetoff(), .85) for a in b.get(1, [])]; [M.add("порядок", float(a[0]), V.magneton(1.0), 1.0) for a in b.get(2, [])]
    return M, dict(опилок=len(T), слышно=k)


def golf(z):
    """№5: удар клюшки, мяч стучит о бортики и камни, залп за залпом гуще; попал — «ток-ток» в лунке; последний мяч катится золотой дорожкой."""
    n = len(z["cnt"]); M = Track(n / FPS, (.8, 1.0, -.2)); M.side = .80; M.arc = ((0, -5), (4, -4), (9, -2), (12.4, 0), (16, -3), (17.9, 0), (20, 2)); b = by(z); [M.add("удар", float(a[0]), V.drive(int(a[4])), (.95, .95, 1.05, 1.15, 1.3)[int(a[4])], -.5) for a in b[0]]; e = b[1]; w = e[:, 4].astype(int); bank = shelf(V.turf, 8, 6); g = (.30 + .70 * e[:, 3]) * np.array([1.0, .92, .85, .85, .95])[w]; u = np.clip(.15 + .75 * e[:, 3] + rg.uniform(-.15, .15, len(e)), 0, 1)
    k = mass(M, "бортик", e[:, 0], g, pan(e[:, 2]), pick(u), bank, 1.0, .40, np.array([.05, .05, .05, .055, .060])[w], .46, n); h = b[2]; f = front(h[:, 0], np.ones(len(h)), .10); [M.add("в лунке", float(t), V.holed(j), .70 if q else .16, float(pan(1700))) for j, (t, q) in enumerate(zip(h[:, 0], f))]; win = float(b[3][0, 0]); M.add("золотой", win, V.drive(1), 1.1, -.5); p = z["path"]; s = np.linspace(0, 2.02, len(p)); d = np.diff(p, axis=0); c = np.flatnonzero(np.abs(np.diff(np.arctan2(d[:, 1], d[:, 0]))) > .25); [M.add("золотой", win + float(2.05 * (i / len(p)) ** .8), V.turf(.5 + .06 * (j % 8), j), .85, float(pan(p[i, 0]))) for j, i in enumerate(c[:14])]
    M.add("в лунке", float(b[4][0, 0]) - .02, V.lastputt(), 1.35, .5); return M, dict(отскоков=len(e), слышно=k, лунок=len(h), поворотов=len(c))


def three(z):
    """№7: звёзды проходят друг мимо друга — чаша поёт и воздух проносится; новый танец — два чистых тона; в конце все шесть разом."""
    n = len(z["cnt"]); M = Track(n / FPS, (.5, .4, -.2)); M.arc = ((0, -6), (6, -4.5), (12, -1), (17.4, 1.5)); b = by(z); [M.add("танец", float(a[0]) + .01, V.newdance(int(a[4])), .85) for a in b[0]]; a = b[1][0]; M.add("все шесть", float(a[0]), V.alldance(), 1.35); e = b[2]; g = np.clip(e[:, 3] / 7, .15, 1) ** .55; f = front(e[:, 0], g, .16); r = ramp((0, .8), (12, .9), (17.5, .75), (21, .85)); [M.add("рядом", max(0, float(t) - .07), V.starpass(float(q), int(k) + j), float(q) * float(r(t)) * (1.0 if w else .2), float(pan(x))) for j, (t, _, x, _, k, q, w) in enumerate(np.c_[e, g, f])]
    K = z["K"]; o = [z[f"o{k}"] for k in range(6)]; T, X, U = [], [], []; st = 0                                  # повороты: звезда проходит верх, низ, левый или правый край своей петли
    for k in range(6):
        m = int((K == k).sum()); q = o[k][::4][:m]
        for s in range(3):
            for c in (0, 1): v = np.diff(q[:, s, c]); i = np.flatnonzero(np.sign(v[1:]) != np.sign(v[:-1])) + 1; T += list((st + i) / FPS); X += list(q[i, s, 0]); U += [s / 3 + .15 * c] * len(i)
        st += m
    T = np.array(T); k = mass(M, "поворот", T, .8, np.array(X) * .8, pick(np.array(U)), shelf(lambda u, j: V.starpass(.2 + u, j) * .5, 6, 3) if False else [V.starpass(.9 * a, j)[: int(.5 * SR)] * np.linspace(1, 0, int(.5 * SR)) for a in np.linspace(0, 1, 8) for j in range(6)], .30, .10, .17, .16, n); return M, dict(сближений=len(e), поворотов=len(T), слышно=k)


def maze(z):
    """№8: развилка — тик часов и клавиша, тупик — мягкий хлопок; нашёл выход — звонок, и 116 шагов бегут по дороге гаммой."""
    n = len(z["cnt"]); M = Track(n / FPS, (.8, .7, -.2)); b = by(z); r = ramp((0, .62), (6, .62), (12, .82), (15.5, 1.0)); e, d = b[1], b[2]; k = mass(M, "развилка", e[:, 0], rg.uniform(.6, 1, len(e)) * r(e[:, 0]), pan(e[:, 2]), pick(np.clip(e[:, 4] * .85 + rg.uniform(-.08, .12, len(e)), 0, 1)), shelf(V.fork), .92, .40, .055, .36, n); q = mass(M, "тупик", d[:, 0], rg.uniform(.6, 1, len(d)) * r(d[:, 0]), pan(d[:, 2]), pick(np.clip(d[:, 4] * .85 + rg.uniform(-.1, .1, len(d)), 0, 1)), shelf(V.deadend), .72, .30, .080, .26, n)
    M.add("старт", .33, V.deadend(.2, 1), .8, float(pan(b[0][0, 2]))); t3, t4, t5 = (float(b[i][0, 0]) for i in (3, 4, 5)); M.add("выход", t3 - .01, V.exitfound(), 1.35, float(pan(b[3][0, 2]))); m = len(z["way"]) - 1; T = t4 + (t5 - t4) * (np.arange(m) / m); f = front(T, np.ones(m), .034); [M.add("дорога", float(t), V.footstep(1 - i / m), .62 if w else .22, .8 * (1 - 2 * i / m)) for i, (t, w) in enumerate(zip(T, f))]; [M.add("дорога", t5 + .02 + .12 * i, V.footstep(.2 + .16 * i), .7, -.2 + .1 * i) for i in range(6)]
    [M.add("бежит", t, V.footstep(float(u)), .40, float(p)) for t, u, p in zip(np.arange(t5 + 1.0, n / FPS - .15, .17), rg.uniform(.1, .9, 60), rg.uniform(-.7, .7, 60))]; return M, dict(развилок=len(e), тупиков=len(d), слышно=k + q, шагов=m)


def rose(z):
    """№9: каждый гость — хлопок пробки, каждое рукопожатие — стеклянная бусина; к концу 63 бусины за раз. Потом волна по всем звёздам."""
    n = len(z["cnt"]); M = Track(n / FPS, (.8, .8, -.2)); b = by(z); e, a, w = b[0], b[1], b[2]; r = ramp((0, .60), (5, .62), (10, .85), (13.2, 1.05)); T = e[:, 0] + rg.uniform(-.008, .02, len(e)); k = mass(M, "рукопожатие", np.maximum(0, T), rg.uniform(.55, 1, len(e)) * r(T), pan(e[:, 2]), pick(np.clip(e[:, 4] * .7 + .3 * T / 13 + rg.uniform(-.1, .1, len(e)), 0, 1), 8, 8), shelf(V.handshake, 8, 8), .92, .42, np.interp(T, [0, 4, 13], [.050, .050, .042]), .46, n)
    f = front(a[:, 0], np.ones(len(a)), .09); [M.add("гость", float(t), V.hello(i), (.78 if q else .3) * float(r(t)), float(pan(x))) for i, (t, x, q) in enumerate(zip(a[:, 0], a[:, 2], f))]; [M.add("волна", float(t), V.allhands(i), .52, .7 * math.sin(i * 1.9)) for i, t in enumerate(w[:, 0])]; [M.add("волна", float(t), V.allhands(8 + 3 * i), .5, (-1) ** i * .4) for i, t in enumerate(np.arange(w[-1, 0] + .22, n / FPS - .2, .26))]
    return M, dict(рукопожатий=len(e), слышно=k)


def dragon(z):
    """№10: сгиб бумаги — шелест и мягкий удар, чем больше слоёв, тем ниже; шар бежит по 4,096 линиям — карточки щёлкают всё чаще; дракон выдыхает огонь."""
    n = len(z["cnt"]); M = Track(n / FPS, (.8, .8, -.2)); b = by(z); [M.add("сгиб", float(a[0]) + .03, V.fold(int(a[4])), .82 + .035 * i, .25 * (-1) ** i) for i, a in enumerate(b[0])]; ts = z["ts"]
    for k in range(12):                                                                   # после сгиба раскрываются все прежние: по щелчку на каждый, самое большее девять
        m = min(9, 2 ** k) if k else 1; [M.add("раскрылся", float(ts[k]) + .16 + (float(ts[k + 1] - ts[k]) - .24) * j / m, V.corner(j / 9 * .6 + k / 30, j + k), .30 + .02 * k, rg.uniform(-.6, .6)) for j in range(m)]
    e = b[1]; r = ramp((9.7, .62), (13, .75), (16.2, 1.05)); k = mass(M, "линия", e[:, 0], rg.uniform(.7, 1, len(e)) * r(e[:, 0]), pan(e[:, 2]), pick(np.clip(e[:, 4] * .85 + rg.uniform(-.06, .14, len(e)), 0, 1)), shelf(V.corner), .95, .38, np.interp(e[:, 0], [9, 13, 16.2], [.055, .045, .036]), .40, n); t = float(b[2][0, 0]); M.add("дракон", t - .06, V.firebreath(), 1.45); return M, dict(сгибов=len(b[0]), линий=len(e), слышно=k)


def cuts(z):
    """№11: нож скользит, корочка хрустит, лезвие стучит о доску; больше новых кусков — звонче хруст. В конце пицца разлетается и куски стучат по столу."""
    n = len(z["cnt"]); M = Track(n / FPS, (1.0, .9, -.2)); b = by(z); r = ramp((0, .72), (6, .72), (11, .88), (14.5, 1.05)); [M.add("нож", float(a[0]), V.knife(i / 74, i), .55 * float(r(a[0])), float(pan(a[2]))) for i, a in enumerate(b[0])]; [M.add("корочка", float(a[0]) - .01, V.crust(min(1, a[4] / 55), i), (.62 + .42 * min(1, a[4] / 50)) * float(r(a[0])), float(pan(a[2]))) for i, a in enumerate(b[1])]
    e = b[1]; T = np.repeat(e[:, 0], np.minimum(10, e[:, 4] // 4 + 1).astype(int)); i = np.repeat(np.arange(len(e)), np.minimum(10, e[:, 4] // 4 + 1).astype(int)); T = T - .05 * rg.random(len(T)); mass(M, "крошки", np.maximum(0, T), rg.uniform(.5, 1, len(T)), pan(e[i, 2]) * .6, pick(rg.random(len(T)), 6, 6), [V.crust(k / 5, j)[: int(.05 * SR)] * np.linspace(1, 0, int(.05 * SR)) for k in range(6) for j in range(6)], .34, .16, .022, .22, n)
    tb = float(z["tb"]); M.add("разлёт", tb - .02, V.slicesfly(), 1.5); h = kicks(z["O"].astype(float), 1, len(z["O"]) - 1, 1500.0, 240, 10); g = np.minimum(1, h[:, 3] / 1200) ** .7; k = mass(M, "куски", tb + h[:, 0], g, pan(h[:, 1]), pick(rg.random(len(h)), 8, 6), shelf(V.sliceland), .92, .36, .046, np.interp(np.arange(n) / FPS, [tb, tb + .7, tb + 2, tb + 4], [.3, .5, .4, .2]), n); return M, dict(разрезов=74, ударов=len(h), слышно=k)


def swing(z):
    """№12: каждый взмах маятника — воздух и пластинка музыкальной шкатулки; взмахи чаще и мельче — выше; в конце звезда."""
    n = len(z["cnt"]); M = Track(n / FPS, (.7, .7, -.2)); b = by(z); e = b[0]; q = e[:, 4]; r = ramp((0, .80), (6, .70), (12, .80), (16, 1.0)); k = mass(M, "взмах", np.maximum(.02, e[:, 0] - .03), (.45 + .55 * e[:, 3] ** .4) * r(e[:, 0]), pan(e[:, 2]), pick(np.clip(.05 + .85 * q ** .7 + rg.uniform(-.08, .10, len(e)), 0, 1)), shelf(V.swung), .98, .40, np.interp(e[:, 0], [0, 8, 16], [.05, .055, .062]), .36, n); M.add("звезда", float(b[1][0, 0]) - .02, V.stardrawn(), 1.35); return M, dict(взмахов=len(e), слышно=k)


def net(z):
    """№13: мячи шлёпаются в сетку, верёвка тянется и стонет всё выше, нитка лопается хлыстом — и всё сыплется на пол."""
    n = len(z["cnt"]); M = Track(n / FPS, (1.1, 1.3, -.2)); M.arc = ((0, -4.5), (6, -3.5), (12, -.5), (14.4, 1)); b = by(z); e = b[0]; tb = float(z["tb"]); r = ramp((0, .62), (5, .62), (10, .80), (tb, .95)); k = mass(M, "мяч", e[:, 0], (.35 + .65 * e[:, 3]) * r(e[:, 0]), pan(e[:, 2]), pick(np.clip(.1 + .6 * e[:, 0] / tb + rg.uniform(-.1, .25, len(e)), 0, 1)), shelf(V.netball), 1.0, .42, .052, .44, n)
    TS = z["TS"]; T = np.array([.9, 2.3, 3.8, 5.3, 6.7, 8.0, 9.2, 10.3, 11.3, 12.2, 13.0, 13.7, 14.2]); [M.add("верёвка", float(t), V.ropestretch(float(i / 12), i), .42 + .06 * i, .5 * (-1) ** i) for i, t in enumerate(T)]; M.add("лопнула", tb - .01, V.ropesnap(), 1.65); h = kicks(z["O"][:, :2027], int(tb * FPS) + 6, n - 1, 1500.0, 60, 12); g = np.minimum(1, h[:, 3] / 420) ** .75; j = mass(M, "на пол", h[:, 0], g, pan(h[:, 1]), pick(np.clip(.2 + .5 * rg.random(len(h)), 0, 1)), shelf(V.floorball), 1.05, .44, .044, np.interp(np.arange(n) / FPS, [tb, tb + .5, tb + 1.5, tb + 4], [.3, .60, .50, .22]), n); return M, dict(в_сетке=len(e), слышно=k, на_полу=j)


def tricks(z):
    """№14: рисунок встаёт на место, пять точек гаснут — деревянный отсчёт; потом шары катятся по линиям и показывают правду."""
    from s9_tricks import T, SEE
    n = len(z["cnt"]); M = Track(n / FPS, (.8, .8, -.2)); q = 0; M.arc = [p for k in range(5) for p in ((T[k] + .05, -6 + .8 * k), (T[k] + SEE[k] - .05, -5 + .8 * k), (T[k] + SEE[k] + .1, -1 + .6 * k), (T[k] + SEE[k] + 1.8, -1.5 + .6 * k))]
    for k in range(5):
        t0, s = float(T[k]), float(SEE[k]); M.add("рисунок", max(0, t0 - .08), V.appear(k), .85); [M.add("отсчёт", t0 + s * (j + 1) / 5 - .01, V.countdown(j), .52 + .06 * j, .16 * (j - 2)) for j in range(5)]; a = t0 + s; M.add("правда", a + .02, V.truth(k), 1.05)
        if k < 4:
            m = (8, 8, 6, 2)[k]; R = np.sort(rg.uniform(0, 1, 26 + 4 * m)); u = np.arcsin(np.sqrt(R)) / (np.pi / 2) * 1.15; mass(M, "катится", a + .35 + u, .5 + .5 * np.sin(np.pi * R), rg.uniform(-.8, .8, len(R)), pick(np.clip(R * .8 + .1 * k + rg.uniform(-.1, .1, len(R)), 0, 1)), shelf(V.lineroll), .62, .26, .040, .30, n); [M.add("доехал", a + 1.50 + .016 * j, V.lineend(j), .60 if j % 3 == 0 else .3, (-1) ** j * .7) for j in range(m)]
        else:
            for m in range(4): R = np.sort(rg.uniform(0, 1, 16)); u = np.arcsin(np.sqrt(R)) / (np.pi / 2) * 1.5; mass(M, "катится", a + .3 + .42 * m + u, .5 + .5 * np.sin(np.pi * R), rg.uniform(-.8, .8, len(R)), pick(np.clip(R * .7 + .08 * m, 0, 1)), shelf(V.lineroll), .60, .26, .05, .30, n); M.add("доехал", a + 1.8 + .42 * m, V.lineend(2 * m), .72, .3 * (m - 1.5))
        q += 1
    return M, dict(обманов=q)


def wind(z):
    """№15: каждый вихрь — волна воздуха: вверх светлее, вниз темнее, большие громче; фигура меняется — мягкий поворот; за крылом тихий ровный воздух."""
    n = len(z["cnt"]); M = Track(n / FPS, (.6, .3, -.2)); M.side = .72; b = by(z); e = b[0]; w = e[:, 3] / e[:, 3].max(); [M.add("вихрь", max(0.0, float(t) - .30), V.whirl(float(v), float(s)), .46 + .40 * float(v), .28 * float(s)) for t, v, s in zip(e[:, 0], w, e[:, 4])]; M.hit += [(float(t) + .06 + .19 * j, (.45 + .55 * float(v)) * (1, .62, .40)[j], (.22, -.10, .05)[j] * float(s)) for t, v, s in zip(e[:, 0], w, e[:, 4]) for j in range(3)]; [M.add("поёт", float(t), V.aeolian(float(v), float(s)), .16 + .16 * float(v), .16 * float(s)) for t, v, s in zip(e[:, 0], w, e[:, 4])]; [M.add("фигура", float(a[0]) + .02, V.reshape(int(a[4])), 1.0) for a in b[1]]
    O, N_ = z["O"], z["n"]; t2 = float(b[1][-1, 0]); [M.add("ровный воздух", float(t), V.airglide(float((t - t2) / 7)), .60, .15 * (-1) ** i) for i, t in enumerate(np.arange(t2 + .9, n / FPS - 1.2, .92))]; M.hit += [(float(t) + .45 * j, .42 - .10 * j, .18 * (-1) ** (i + j)) for i, t in enumerate(np.arange(t2 + 1.2, n / FPS - .8, .92)) for j in range(2)]; return M, dict(вихрей=len(e))


def hearts(z):
    """№16: пять сердец бьются вместе: у кита медленный глубокий удар, у слона ниже человека, у кошки быстрый, у колибри — дрожь. Назвали сердце — светлая нота; твоё в конце громче всех."""
    n = len(z["cnt"]); M = Track(n / FPS, (.6, .6, -.1)); M.arc = ((0, -8), (3.5, -6), (8, -3.5), (14.9, 0), (15.1, 2.5)); b = by(z); s = {int(a[4]): float(a[0]) for a in b[9]}; you = s[2]
    for k, g in ((0, .82), (2, .80), (3, 1.05), (4, .60)):
        for j, t in enumerate(b[k][:, 0]): q = (.85 if t < s[k] else 1.15 if t < s[k] + 2.2 else .80); q *= (1.45 if k == 2 else .45) if t > you else 1; M.add("сердце", float(t), V.heart(k, j), g * q, (-.35, 0, 0, .2, .45)[k])
    e = b[1]; bank = [V.heart(1, j) for j in range(12)]; g = np.where(np.abs(e[:, 0] - s[1] - 1.1) < 1.2, .60, .24) * np.where(e[:, 0] > you, .4, 1); M.swarm("колибри", e[:, 0], rg.integers(0, 12, len(e)), g * rg.uniform(.85, 1, len(e)), np.full(len(e), -.5), bank); [M.add("назвали", t, V.named(i), .85 if k != 2 else 1.25, .1) for i, (t, k) in enumerate(sorted((t, k) for k, t in s.items()))]; return M, dict(ударов=len(z["ev"]))


def knot(z):
    """№17: верёвка ложится, концы тянут — пенька трётся и скрипит всё туже; узел затянулся — глухой крепкий «тум», свободная верёвка распрямилась хлопком."""
    from s9_knot import ONE, LOOK, PULL
    n = len(z["cnt"]); M = Track(n / FPS, (.9, .9, -.2)); b = by(z); st = z["stop"]
    for k in range(3):
        t0 = k * ONE; M.add("легла", t0 + .03, V.layrope(k), .95); M.add("легла", t0 + .16, V.layrope(k + 3), .7, .3); [M.add("отсчёт", t0 + LOOK * j / 3, V.layrope(j + 1), .55, .2 * (j - 1)) for j in (1, 2)]
        for w in (0, 1):
            R = z[f"r{k}{w}"][:, :, :2].astype(float); v = np.hypot(*np.diff(R, axis=0).transpose(2, 0, 1)).mean(1) * FPS; c = np.cumsum(v) / FPS; step = 7.5; g = np.flatnonzero(np.diff(np.floor(c / step)) > 0); T = g / FPS; ok = T > LOOK - .1; T = T[ok]; T = T[front(T, np.ones(len(T)), .085)]; end = float(st[k, w]) if st[k, w] > 0 else LOOK + PULL; [M.add("трётся", t0 + float(t), V.roperub(float(np.clip((t - LOOK) / max(.3, end - LOOK), 0, 1)), j + w), .40 + .42 * float(np.clip((t - LOOK) / PULL, 0, 1)), (-.3, .3)[w]) for j, t in enumerate(T)]
    [M.add("узел", float(a[0]) - .01, V.tightened(), 1.35, -.15) for a in b[2]]; [M.add("свободна", float(a[0]) - .03, V.ropefree(), 1.05, .2) for a in b[3]]; return M, dict(узлов=3)


def honey(z):
    """№18: пчела лепит круглую ячейку — пузырёк; воск греется и течёт — мягкое липкое; потом капля мёда в каждую."""
    n = len(z["cnt"]); M = Track(n / FPS, (.8, .9, -.2)); M.arc = ((0, -5), (8, -3.5), (9, -2), (12, 0), (16, 1.5)); b = by(z); c, m, h = b[0], b[1], b[2]; k = mass(M, "ячейка", c[:, 0], rg.uniform(.7, 1, len(c)) * ramp((0, .8), (8.6, .95))(c[:, 0]), pan(c[:, 2]), pick(np.clip(c[:, 4] * .75 + rg.uniform(-.05, .2, len(c)), 0, 1)), shelf(V.cellpop), .95, .36, np.interp(c[:, 0], [0, 4, 8.6], [.05, .055, .045]), .38, n); M.add("тепло", float(m[0, 0]) - .15, V.warmwave(), 1.05); mass(M, "воск", m[:, 0], rg.uniform(.6, 1, len(m)), pan(m[:, 2]), pick(m[:, 4]), shelf(V.waxmelt), .55, .24, .055, .30, n)
    mass(M, "мёд", h[:, 0], rg.uniform(.7, 1, len(h)) * ramp((12, .85), (16.5, 1.15))(h[:, 0]), pan(h[:, 2]), pick(np.clip(.1 + .6 * h[:, 4] + .3 * (h[:, 0] - 12) / 4.5, 0, 1)), shelf(V.honeydrop), 1.05, .42, .058, .44, n); [M.add("мёд", float(h[-1, 0]) + .22 + .24 * i, V.honeydrop(.9 - .15 * i, i), .7 - .1 * i, .3 * (-1) ** i) for i in range(5) if float(h[-1, 0]) + .22 + .24 * i < n / FPS - .2]; return M, dict(ячеек=len(c), слышно=k)


def bolt(z):
    """№19: молния растёт с сухим треском, каждая ветка отдельно; удар — гром, каждый раз другой: крыша, дерево или мачта."""
    n = len(z["cnt"]); M = Track(n / FPS, (.7, .7, -.1)); M.side = .85; M.arc = ((0, -7), (6, -4.5), (12, -1), (20, 1)); b = by(z); e = b[2]; [M.add("копится", max(0, float(a[0]) - .05), V.gathers(i), .62 + .03 * i, float(pan(a[2]))) for i, a in enumerate(b[0])]; k = mass(M, "треск", e[:, 0], (.45 + .55 * e[:, 4]) * rg.uniform(.7, 1, len(e)), pan(e[:, 2]), pick(np.clip(.1 + .75 * e[:, 4] + rg.uniform(-.1, .1, len(e)), 0, 1)), shelf(V.spit), .62, .28, .036, .30, n); [M.add("гром", float(a[0]) - .01, V.thunder(i, int(a[4])), 1.15 + .05 * i, float(pan(a[2])) * .6) for i, a in enumerate(b[1])]; return M, dict(молний=len(b[1]), веток=len(e), слышно=k)


def bridge(z):
    """№20: шары стучат по стали трёх мостов, балки стонут всё выше; мост ломается — цепь, лист и тяжёлый удар; последний — самый громкий."""
    n = len(z["cnt"]); M = Track(n / FPS, (.9, .8, -.2)); b = by(z); tb = z["tb"]; r = ramp((0, .62), (6, .66), (12, .85), (13.3, 1.0)); H = [kicks(z[f"O{k}"], 2, n - 1, 1500.0, 90, 5) for k in range(3)]; bank, bank2 = shelf(V.steelball), shelf(V.pileball); c = 0; [M.add("лоток", .03 + .07 * k, V.steelball(.12 + .1 * k, k), .62, (-.6, 0, .6)[k]) for k in range(3)]; B = .15 + 13.25 * (np.arange(1090) / 1089) ** .55; [M.add("лоток", float(t), V.pileball(.35 + .1 * (j % 5), j), .30, (-.6, 0, .6)[j % 3]) for j, t in enumerate(B[B < 1.5][1:])]
    for k, h in enumerate(H):
        on = h[:, 0] < tb[k]; g = np.minimum(1, h[:, 3] / 700) ** .8; early = h[:, 0] < 4.5; q = on & (early | (rg.random(len(h)) < .55)); c += mass(M, f"сталь{k}", h[q, 0], g[q] * r(h[q, 0]), pan(h[q, 1]), pick(np.clip(.1 + .28 * k + rg.uniform(0, .3, q.sum()), 0, 1)), bank, .72, .22, .105, .24, n); q = ~on; mass(M, f"куча{k}", h[q, 0], g[q], pan(h[q, 1]), pick(np.clip(.2 + .25 * k + rg.uniform(0, .3, q.sum()), 0, 1)), bank2, .55 if k < 2 else 1.0, .22 if k < 2 else .40, .10 if k < 2 else .05, .22 if k < 2 else .44, n)
        [M.add("балка", float(t), V.steelgroan(float(np.clip(t / tb[k], 0, 1)), k), .40 + .50 * float(np.clip(t / tb[k], 0, 1)) ** 2, (-.6, 0, .6)[k]) for t in ((tb[k] * np.array([.35, .62, .82, .94])) if k < 2 else np.array([3.4, 7.9, 9.4, 10.7, 11.8, 12.6, 13.0]))]; M.add("сломался", float(tb[k]) - .01, V.bridgedown(k), (1.05, 1.05, 1.65)[k], (-.6, 0, .5)[k])
    return M, dict(ударов=[len(h) for h in H], слышно=c)


def slit(z):
    """№21: полоски встают на экран, решётка едет с тихим скольжением, и кинопроектор щёлкает кадр за кадром; на экране шестерни стучат, мячи прыгают, птицы машут."""
    from s9_slit import ONE, IN0, IN1, SW, V as SPEED, P_
    n = len(z["cnt"]); M = Track(n / FPS, (.9, .8, -.2)); M.arc = ((0, -9), (1.6, -6.5), (6.4, -5.5), (12.8, -3), (14.4, 0), (19, 2)); b = by(z); [M.add("полоски", float(a[0]) + .02, V.newstrip(i), 1.0) for i, a in enumerate(b[0])]; [M.add("решётка", float(a[0]) + .02, V.gridslide(), 1.0, .2) for a in b[1]]; T = []
    for k in range(3):
        [M.add("полоски", k * ONE + .35 + .24 * j, V.framegate(k, j), .20 + .03 * j, .5 * math.sin(2.1 * j)) for j in range(max(0, int((IN0 - .35) / .24)))]; m = int((ONE - IN0) * SPEED / SW); gap = SW / SPEED
        for j in range(m):
            t = k * ONE + IN0 + .12 + j * gap; q = min(1.0, (t - k * ONE - IN0) / max(.1, IN1 - IN0)); T.append(t)
            if t > n / FPS - .1: continue
            M.add("кадр", t, V.framegate(k, j), (.34 + .30 * q) * (1.0 if j % P_ == 0 else .55), .35 * math.sin(1.7 * j)); q > .7 and (j % P_ == 0 or (k == 0 and j % P_ == P_ // 2)) and M.add("кино", t + .01, V.onscreen(k, j // P_), .85, .4 * (-1) ** (j // P_))
    M.add("титр", 2 * ONE + IN1, V.newstrip(3), .8); return M, dict(кадров=len(T))


def ai(z):
    """№22: сто палочек: упала — деревянный стук, чем позже, тем выше; новая попытка — три ноты робота; к концу все сто стоят и мягко пощёлкивают, ветер их не роняет."""
    n = len(z["cnt"]); M = Track(n / FPS, (.9, .9, -.2)); M.arc = ((0, -8), (6, -5.5), (11, -3), (14, 0), (19, 1.5)); b = by(z); [M.add("попытка", float(a[0]) + .02, V.reboot(i * 2), .95) for i, a in enumerate(b[0])]; e = b[1]; k = mass(M, "упала", e[:, 0], rg.uniform(.65, 1, len(e)), pan(e[:, 2]), pick(np.clip(.1 + .8 * rg.random(len(e)), 0, 1)), shelf(V.stickfall), .92, .40, .048, .42, n); [M.add("ветер", float(a[0]) - .20, V.gust(float(a[4])), 1.25, -.5 * float(a[4])) for a in b[2]]; T0 = b[0][:, 0]; O = z["O4"]
    for i, t0 in enumerate(T0):                                                             # тележки ездят: щёлкает та, что повернула
        o = z[f"O{i}"]; q = np.diff(np.sign(np.diff(o[:, :, 0], axis=0)), axis=0) != 0; f, j = np.nonzero(q); T = t0 + (f + 1) / FPS; w = (T < n / FPS - .05) & (rg.random(len(T)) < .12); mass(M, "тележка", T[w], rg.uniform(.5, 1, w.sum()), ((j[w] % 10) - 4.5) / 6, pick(np.clip((j[w] // 10) / 10 + rg.uniform(0, .1, w.sum()), 0, 1), 6, 6), [V.balancing(a / 5, c) for a in range(6) for c in range(6)], .46 if i == 4 else .26, .12, .085, .18, n)
    M.add("все", float(T0[-1]) + 5.9, V.reboot(9), 1.15); return M, dict(упало=len(e), слышно=k)


def slide(z):
    """№23: пять шаров катятся — у каждой горки свой тон качения, финиш — стеклянный тик; потом сорок шаров раз за разом встречаются внизу в один миг."""
    from s9_slide import T2, RR, G2, NB
    n = len(z["cnt"]); M = Track(n / FPS, (.8, .8, -.2)); M.arc = ((0, -9), (4.8, -8), (6, -6), (9.5, -1), (19, 1.5)); b = by(z); go = float(b[1][0, 0]); T = z["T"]; [M.add("ждут", t, V.placed(.2 + .15 * i, i), .5, -.6) for i, t in enumerate((.12, .30, .48, .66, .84))]; M.add("старт", go - .02, V.released(), 1.1, -.6); [M.add("катится", go, V.rollrun(float(v), k), .50, -.5 + .2 * k) for k, v in enumerate(T)]; [M.add("финиш", go + float(v) - .01, V.arrive(j), .95 if j == 0 else .72, .55) for j, v in enumerate(np.sort(T))]
    t = go + float(T.max()); m = np.arange(NB); [M.add("встали", T2 + .9 * i / NB, V.placed(i / NB, i), .55, -.8 + 1.6 * i / NB) for i in m]; [M.add("встреча", float(a[0]) - .02, V.meet(i), 1.0 + .05 * i, .15 * (-1) ** i) for i, a in enumerate(b[2])]; h = 2 * math.pi * math.sqrt(4 * RR / G2) / 2
    for i, a in enumerate(b[2]):                                                            # между встречами шары замирают на высоте и катятся назад
        for j in range(9): q = float(a[0]) + h * (.22 + .56 * j / 8); q < n / FPS - .1 and M.add("назад", q, V.placed(.15 + .7 * abs(j - 4) / 4 if i % 2 else .85 - .7 * abs(j - 4) / 4, i * 9 + j), .30, rg.uniform(-.8, .8))
    [M.add("места", q, V.arrive(j), .34, -.5 + .25 * j) for j, q in enumerate(np.arange(t + .5, T2 - .3, .62))]; return M, dict(встреч=len(b[2]))


def slime(z):
    """№24: слизевик нашёл город — сочное «чвяк», трубки сжимаются и гонят сок; потом шоссе ложатся поверх штрихами."""
    from s9_slime import ROAD
    n = len(z["cnt"]); M = Track(n / FPS, (.9, 1.0, -.2)); b = by(z); e = b[0]; f = front(e[:, 0], np.ones(len(e)), .075); [M.add("город", max(.02, float(a[0])), V.squish(float(np.clip(.1 + .8 * a[0] / 7.2 + rg.uniform(-.1, .1), 0, 1)), j), (.98 if w else .38) * (.72 + .3 * a[0] / 7.2), float(pan(a[2]))) for j, (a, w) in enumerate(zip(e, f))]
    O = z["O"]; d = np.array([np.abs(O[k + 3].astype(np.int16) - O[k]).reshape(-1, 366 * 560 // 366 // 4, 366 * 4 // 1).sum() if False else np.abs(O[k + 3].astype(np.int16) - O[k])[:, :].sum() for k in range(0, len(O) - 3, 3)], float); d /= np.percentile(d, 95); c = np.cumsum(np.repeat(d, 6))[: n]; T = np.flatnonzero(np.diff(np.floor(c / 8.2)) > 0) / FPS; T = T[T < ROAD + .2]; [M.add("сок", float(t), V.ooze(float(np.clip(t / 14, 0, 1)), j), .40 + .22 * float(t > 7), .7 * math.sin(2.3 * j)) for j, t in enumerate(T)]
    M.add("все", ROAD - .28, V.netdone(), 1.25); R = np.arange(16) / 16; [M.add("шоссе", ROAD + .10 + 1.75 * float(r) ** 1.0, V.highway(float(r), j), .72, .8 * math.sin(1.9 * j)) for j, r in enumerate(R)]; [M.add("сок", float(t), V.ooze(.5 + .1 * (j % 4), j), .48, .5 * (-1) ** j) for j, t in enumerate(np.arange(ROAD + 2.1, n / FPS - .3, .42))]; M.add("все", ROAD + 2.0, V.highway(1.0, 1), .9); return M, dict(городов=len(e), сока=len(T))


def table(z):
    """№25: шестерёнка щёлкает каждый оборот; фигура замкнулась — звучит её настоящий интервал: 2 : 3 — квинта, 1 : 2 — октава; в конце все сразу."""
    n = len(z["cnt"]); M = Track(n / FPS, (.7, .6, -.2)); M.arc = ((0, -4), (5, -3), (10, -.5), (14, 1), (18, 0)); b = by(z); [M.add("колесо", float(a[0]), V.wheel(int(a[4]), j), .50, float(pan(a[2]))) for j, a in enumerate(b[1])]; e = b[0]; t1 = e[:, 0].max(); o = np.lexsort((e[:, 4], e[:, 0])); last = 0
    for j, (t, _, x, _, k) in enumerate(e[o]): p, q = int(k) // 8, int(k) % 8; end = t > t1 - .02; t = t + (.018 * (p + q) if end else 0); M.add("фигура", float(t), V.closing(p, q), .20 if end else .74 * (.75 + .25 * t / t1), float(pan(x)))
    from s9_table import T0, T1, turn
    v = np.array([float(turn(i / FPS)) for i in range(n)]); T, A = [], []                    # зубья: чем быстрее колесо, тем чаще
    for a in range(8): c = np.floor(v * (a + 1) * 6); i = np.flatnonzero(np.diff(c) > 0); T += list(i / FPS); A += [a] * len(i)
    T, A = np.array(T), np.array(A); mass(M, "зубья", T, .5 + .06 * A, (A - 3.5) / 5, A * 6 + rg.integers(0, 6, len(A)), [V.wheel(a, j)[: int(.05 * SR)] for a in range(8) for j in range(6)], .30, .10, .075, .16, n); [M.add("после", float(t1) + .5 + .30 * i, V.closing(*q), .42, .3 * (-1) ** i) for i, q in enumerate(((0, 1), (1, 2), (2, 3), (3, 4), (0, 2), (1, 4), (2, 4), (4, 5), (0, 3))) if t1 + .5 + .30 * i < n / FPS - .3]; return M, dict(фигур=len(e), зубьев=len(T))


def hilbert(z):
    """№26: линия складывается — на каждом повороте щелчок рельсы, всё чаще; потом она толстеет и заливает квадрат ракушечной россыпью; полный — глубокий удар, и по ней бежит свет."""
    from s9_hilbert import FILL, FULL, MOR, H_, curve
    n = len(z["cnt"]); M = Track(n / FPS, (.8, .7, -.2)); b = by(z); bank = shelf(V.crease); x = lambda k, i: (H_[k][i, 0] - .5) * 1.5; tot = 0
    for k, a in enumerate(b[0]):
        t0 = float(a[0]); m = min(220, 4 ** (k + 2)); i = np.linspace(0, 4 ** (k + 2) - 1, m).astype(int); R = np.sort(rg.uniform(0, 1, m)); u = np.arcsin(np.sqrt(R)) / (np.pi / 2); T = t0 + .05 + MOR * u; M.add("складка", t0, V.foldup(k), .72 + .04 * k); tot += mass(M, "поворот", T, rg.uniform(.6, 1, m) * (.75 + .05 * k), x(k + 1, i), pick(np.clip(i / 4 ** (k + 2) * .9, 0, 1)), bank, .92, .36, np.interp(k, [0, 5], [.045, .036]), .36, n)
    for t in np.arange(.06, FILL - .1, .118):                                                # шар катится по линии: щёлкает на поворотах
        k = sum(t >= float(a[0]) for a in b[0]); j = int(((t * .16) % 1) * 4 ** (k + 1)); M.add("шар", float(t), bank[int(pick(((t * .16) % 1))[0])], .34, float(np.clip(x(k, j), -.8, .8)))
    R = np.sort(rg.uniform(0, 1, 420)); T = FILL + (FULL - FILL) * R; i = rg.integers(0, 4 ** 7, 420); mass(M, "заливает", T, .45 + .55 * R, x(6, i), pick(np.clip(.1 + .8 * R + rg.uniform(-.1, .1, 420), 0, 1)), shelf(V.pour_in), .86, .42, np.interp(T, [FILL, FULL], [.055, .034]), np.interp(np.arange(n) / FPS, [FILL, FULL], [.20, .52]), n); M.add("полный", FULL - .02, V.packed(), 1.55)
    [M.add("свет", float(t), V.lightrun(float(((t - FULL) * .42) % 1)), .62, float(np.clip(x(6, int((((t - FULL) * .42) % 1) * 4 ** 7)), -.8, .8))) for t in np.arange(FULL + .34, n / FPS - .15, .105)]; return M, dict(поворотов_слышно=tot)


def final(z):
    """№27: ракета взлетает со свистом, купол — мягкий тяжёлый «бумм», искры мерцают и гаснут; четыре последних пишут 2027."""
    n = len(z["cnt"]); M = Track(n / FPS, (.6, .5, -.1)); b = by(z); R_ = z["R_"]; [M.add("ракета", max(0, float(a)), V.rocket(float(c - max(0, a))), .42, float(pan(x))) for a, x, y, c, h in R_ if c > .3]; [M.add("купол", float(a[0]) + .01, V.skyburst(float((a[4] - 90) / 90), j), 1.0 + .03 * j, float(pan(a[2]))) for j, a in enumerate(b[0])]; T, A, X = z["T"], z["A"], z["X"]; d = A > 50; bank = shelf(V.glitter, 8, 8); i = np.flatnonzero(~d); t = T[i] + rg.uniform(.35, 2.5, len(i)) ; ok = (t > .05) & (t < n / FPS - .1); i, t = i[ok], t[ok]; e = np.exp(-(t - T[i]) / 1.4)
    k = mass(M, "мерцают", t, (.35 + .65 * e) * rg.uniform(.6, 1, len(i)), pan(X[i, 0] + z["V"][i, 0] * .3), pick(np.clip(.2 + .5 * e + rg.uniform(-.2, .3, len(i)), 0, 1), 8, 8), bank, .55, .22, .040, .24, n); [M.add("цифра", float(a[0]) + .01, V.digit(int(a[4])), 1.30 + .08 * j, float(pan(a[2]))) for j, a in enumerate(b[2])]; i = np.flatnonzero(d); end = n / FPS; t = T[i] + rg.uniform(.25, end - T[i] - .1); mass(M, "горит", t, rg.uniform(.5, 1, len(i)), pan(X[i, 0]), pick(np.clip(rg.uniform(.3, 1, len(i)), 0, 1), 8, 8), bank, .60, .26, .055, np.interp(np.arange(n) / FPS, [11, 13, 17], [.30, .24, .16]), n); return M, dict(куполов=len(b[0]), искр=k)


def quake(z):
    """№28: каждый толчок земли — глухой удар, всё чаще; шары в комнатах стучат о стены; башня падает — рёв, плиты и камнепад шаров."""
    n = len(z["cnt"]); M = Track(n / FPS, (.9, 1.0, -.2)); b = by(z); s = b[0]; q = np.clip((s[:, 4] - .36) / 3.2, 0, 1); [M.add("толчок", float(t), V.groundshake(float(v)), .72 - .16 * float(v), .25 * (-1) ** j) for j, (t, v) in enumerate(zip(s[:, 0], q))]; h = kicks(z["BO"], 1, n - 1, 1500.0, 150, 9); g = np.minimum(1, h[:, 3] / 900) ** .75; tb = np.sort(z["tb"]); r = lambda t: .62 + .5 * sum(np.exp(-np.clip(t - v, 0, 9) / 1.1) * (t >= v) for v in tb)
    k = mass(M, "шары", h[:, 0], g * r(h[:, 0]), pan(h[:, 1]), pick(np.clip(.9 - (h[:, 2] - 150) / 1000 + rg.uniform(-.1, .1, len(h)), 0, 1), 8, 8), shelf(V.rattle, 8, 8), .98, .40, .046, .46, n); [M.add("башня", float(a[0]) + .02, V.towerfall(int(a[4])), 1.25, float(pan(a[2]))) for a in b[1]]; e = b[2]; f = front(e[:, 0], e[:, 3], .045); [M.add("плита", float(t), V.slab(float(v), j), (.80 if w else .22) * (.5 + .5 * float(v)), float(pan(x))) for j, (t, x, v, w) in enumerate(zip(e[:, 0], e[:, 2], e[:, 3], f))]; return M, dict(толчков=len(s), шаров=len(h), слышно=k)


NAMES = dict(web="s02", scale="s03", magnet="s04", golf="s05", three="s07", maze="s08", rose="s09", dragon="s10", cuts="s11", swing="s12", net="s13", tricks="s14", wind="s15", hearts="s16", knot="s17", honey="s18", bolt="s19", bridge="s20", slit="s21", ai="s22", slide="s23", slime="s24", table="s25", hilbert="s26", final="s27", quake="s28")


def order():
    try: from s9_join import ORDER; return [k for k in ORDER if (D / f"{k}.wav").exists()]
    except ImportError: return sorted(v for v in NAMES.values() if (D / f"{v}.wav").exists())


def twins(near=5.4, far=3.4):
    """Правило №1: голоса не повторяются (по коду), состав звука у соседей отличается не меньше чем на 5,4 дБ, у любых двух — на 3,4."""
    import inspect, re
    from scipy import signal
    from scipy.io import wavfile
    back = {v: k for k, v in NAMES.items()}; K = order(); use = {k: set(re.findall(r"\bV\.(\w+)", inspect.getsource(globals()[back[k]]))) for k in K}; ed = np.geomspace(60, 14000, 25); mel, cen, R, bad = {}, {}, [], []
    for k in K: r, a = wavfile.read(D / f"{k}.wav"); a = a.astype(float) / 32768; f, _, Z = signal.stft(a.mean(1), r, nperseg=1536, noverlap=1296, boundary=None, padded=False); p = (np.abs(Z) ** 2).mean(1); v = np.array([p[(f >= u) & (f < w)].sum() for u, w in zip(ed, ed[1:])]); mel[k] = 10 * np.log10(v / v.sum() + 1e-6); cen[k] = int((p * f).sum() / p.sum())
    for i, a in enumerate(K):
        for j, b in enumerate(K[:i]): d = float(np.sqrt(((mel[a] - mel[b]) ** 2).mean())); same = use[a] & use[b]; R.append((round(d, 1), b, a, i - j == 1)); (d < (near if i - j == 1 else far) or same) and bad.append((b, a, round(d, 1), sorted(same)))
    print("центр, Гц:", cen); print("соседи:", " ".join(f"{b[1:]}–{a[1:]} {d}" for d, b, a, m in R if m)); print("самые похожие:", " ".join(f"{b[1:]}–{a[1:]} {d}" for d, b, a, _ in sorted(R)[:12])); print("барьер «звук не повторяется»:", bad or "пройден"); return bad


if __name__ == "__main__":
    bad = []
    if sys.argv[1] == "twins": sys.exit(bool(twins()))
    for k in sys.argv[1:]:
        z = np.load(D / f"{NAMES[k]}.npz"); z = {q: z[q] for q in z.files}; M, info = globals()[k](z); M.key = NAMES[k]; lu = -15.6; o = M.out(lu)
        while M.red < -4.5 and lu > -19.5: lu -= .5; o = M.out(lu)                      # редкие короткие удары: лучше на пару децибел тише, чем задавить им атаку
        print(k, info); q = [w for w in look(o, M, k) if w not in ("в начале нет тишины", "звонко")] + full(o, NAMES[k]); d = [(round(i / SR, 1), round(w / SR, 2)) for i, w in runs(np.sqrt(np.convolve((o ** 2).max(1), np.ones(960) / 960, "same")) < .01, .9 * SR)]
        if d: print("пусто дольше 0,9 с:", d); q = q + ["дыра в звуке"]
        print(k, "ИТОГ:", q or "чисто"); bad += q; save(D / f"{NAMES[k]}.wav", o)
    sys.exit(bool(bad))
