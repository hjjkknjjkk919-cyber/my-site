"""Звук сцен ролика s2d07 «Удильщик»: только события из кадра, без музыки и фона, у каждой сцены свои голоса (s7_voice.py). Формат лучших роликов: сухо, тишина между звуками, низкое тело, к концу громче.
python3 s7_sound.py angler | … → out/s2d07/sNN.wav (замер look, барьеры)"""
import math, sys
import numpy as np
import s7_voice as V
from s3_base import CX, CY, HERE, R
from s3_sound import SR
from s4_sound import look
from s7_rich import Track, full
from s6_sound import crowd, front, loudest
from motion_check import runs
from sound_kit import save

FPS = 60; D = HERE / "out" / "s2d07"; rg = np.random.default_rng(72)
pan = lambda x: (np.asarray(x) - CX) / 520


def bounces(z, T, thr=110.0, G=1500.0):
    """Каждое столкновение из записи: шар за кадр сменил скорость не от тяжести, а от удара. → t, x, y, сила, вид (1 круг, 2 рыба, 3 шар о шар), номер."""
    import s7_angler as S
    m = z["m"]; off = np.r_[0, np.cumsum(m)]; o = []; P = z["P"]
    for f in range(1, len(m) - 1):
        n = m[f - 1]; a, b, c = P[off[f - 1]:off[f - 1] + n], P[off[f]:off[f] + n], P[off[f + 1]:off[f + 1] + n]; d = (c - 2 * b + a) * FPS; d[:, 1] -= G / FPS; v = np.hypot(d[:, 0], d[:, 1]); i = np.where(v > thr)[0]
        if len(i): p = b[i]; r = float(z["r"][f]); s = T[int(round(z["ang"][f])) - S.J0, np.clip((p[:, 1] - S.Y0) / 2, 0, S.NY - 1).astype(int), np.clip((p[:, 0] - S.X0) / 2, 0, S.NX - 1).astype(int)]; k = np.where(np.hypot(p[:, 0] - CX, p[:, 1] - CY) > R - r - 6, 1, np.where(s < r + 6, 2, 3)); o.append(np.c_[np.full(len(i), f / FPS) + rg.uniform(0, 1 / FPS, len(i)), p, v[i], k, i])
    return np.vstack(o)


def angler(z):
    """№1: шары — леденцы. Каждый укус — тяжёлый мягкий удар челюсти и настоящий хруст: у первых укусов слышен каждый раскушенный шар, у полного рта — жевок целиком и треск толпы.
    Отлетевшие леденцы стучат о круг, мягко шлёпаются на губы и друг о друга; чем полнее круг, тем плотнее дождь. В конце рот набит: челюсть давит и не может закрыться."""
    import s7_angler as S
    T, M_ = S.table(); n = len(z["cnt"]); done = float(z["done"]); M = Track(n / FPS, (.50, .30, -.28)); ride = lambda t: float(np.interp(t, [0, 4, 9, 14, done], [.52, .58, .76, .92, 1.06])); t_ = np.arange(n) / FPS; r = lambda t: np.interp(t, t_, z["r"]); size = lambda t: np.log(r(t) / 5.5) / math.log(40 / 5.5); b, s = z["bites"], z["splits"]; own = []
    for k, (t, m, a) in enumerate(b):
        q = min(1.0, k / 16); shut = float(np.clip((a - 12) / 8, 0, 1)); M.add("челюсть", t - .024, V.chomp(q, shut), .80 * ride(t)); e = s[s[:, 3] == k + 1]; c = float(size(t)); w = len(e)
        if m > 4: M.add("жевок", t - .006, V.mouthful(k - 3, q), (.72 + .30 * min(1, (k - 2) / 8)) * ride(t), -.10)
        lead = np.unique(np.linspace(0, w - 1, min(w, 8)).round().astype(int)); u = t - .004; gap = .036 if w < 9 else .017
        for h, i in enumerate(lead):                                              # первые восемь раскушенных слышны по одному, остальные — треском следом
            u = max(e[i, 0], u + gap * rg.uniform(.85, 1.25) if h else e[i, 0]); M.add("хруст", u, V.cracked(k * 3 + h, c, 1.0), (1.30 if w < 3 else 1.05 if w < 9 else .56) * ride(t) * rg.uniform(.85, 1), float(pan(e[i, 1]))); own.append(u)
        if w > 8: rest = np.setdiff1d(np.arange(w), lead); M.swarm("треск", e[rest, 0] + rg.uniform(0, .07 + .05 * q, len(rest)), rg.integers(0, 54, len(rest)), .62 * ride(t) * len(rest) ** -.34 * rg.uniform(.45, 1, len(rest)), pan(e[rest, 1]) + rg.uniform(-.15, .15, len(rest)), crumbs)
    [M.add("огонёк", t, V.bulb(f, 1), g, float(pan(CX + .47 * R))) for t, f, g in ((.03, 392, .26), (.27, 349, .19))]
    h = bounces(z, T); last = np.full(int(z["cnt"].max()), -9.0); j = np.floor(h[:, 0] * FPS).astype(int); busy = np.zeros(n + 8, bool)
    for t, *_ in b: busy[int((t - S.TC) * FPS):int((t + S.TH) * FPS) + 2] = True
    mouth = np.concatenate([S.inmouth(M_, z["ang"][f], h[j == f][:, 1:3]) for f in np.unique(j)]) if len(h) else np.zeros(0, bool); h = h[~(busy[j] & mouth)]; bt = np.r_[s[:, 0], s[:, 0]]; bi = np.r_[s[:, 4], s[:, 5]].astype(int); o = np.argsort(bt); bt, bi = bt[o], bi[o]; k = 0; ok = np.ones(len(h), bool)
    for a, (t, i) in enumerate(zip(h[:, 0], h[:, 5].astype(int))):                       # миг рождения — это укус, а не удар
        while k < len(bt) and bt[k] <= t + .02: last[bi[k]] = bt[k]; k += 1
        ok[a] = t - last[i] > .075
    h = h[ok]; h = loudest(h, 40); c = size(h[:, 0]); v = np.minimum(h[:, 3] / 1000, 1.15); g = v ** 1.15 * (r(h[:, 0]) / 40) ** .62 * np.choose(h[:, 4].astype(int) - 1, (1.0, .85, .62)); cls = np.clip(np.round((1 - c) * 7), 0, 7).astype(int); K = np.where(h[:, 4] == 2, 160, 0) + cls * 20 + rg.integers(0, 20, len(h))
    near = h[:, 0] < 5.2; f_ = front(h[near, 0], g[near], .045); keep = np.ones(len(h), bool); keep[np.where(near)[0][~f_]] = False; h, g, K = h[keep], g[keep], K[keep]        # в начале каждый удар отдельно: ближе 45 мс слышен только сильный
    top = np.interp(t_, [0, 3, 6, 10, 14, done, done + .5, done + 1.5], [.42, .38, .29, .32, .50, .84, .34, .05]); M.swarm("стук", h[:, 0], K, crowd(h[:, 0], .70 * g, top, n), pan(h[:, 1]), taps)
    x = z["ang"]; e = [f for f in range(int((b[-1, 0] + .20) * FPS), n - 2) if x[f] > x[f - 1] and x[f] >= x[f + 1] and x[f] - x[max(0, f - 5):f + 6].min() > .10]
    for i, f in enumerate(e[:6]): M.add("натуга", f / FPS - .02, V.strain(.72 ** i), .60)
    return M, dict(укусов=len(b), раскушено=len(s), ударов=len(h), натуга=[round(f / FPS, 2) for f in e[:6]])


def contacts(z, S, T, thr=130.0, G=1500.0):
    """Удары второй версии: о круг и о рыбу записала сама физика, шар о шар — по скачку скорости, пока вода стоит (поток тоже меняет скорость)."""
    h = z["hits"]; o = [np.c_[h[:, 0], h[:, 1:3], h[:, 3] * 1.35, h[:, 4], h[:, 5]]]; m = z["m"]; off = np.r_[0, np.cumsum(m)]; P = z["P"]; amp = z["amp"]
    for f in range(1, len(m) - 1):
        if amp[f - 1] or amp[f] or amp[f + 1]: continue
        n = m[f - 1]; a, b, c = P[off[f - 1]:off[f - 1] + n], P[off[f]:off[f] + n], P[off[f + 1]:off[f + 1] + n]; d = (c - 2 * b + a) * FPS; d[:, 1] -= G / FPS; v = np.hypot(d[:, 0], d[:, 1]); i = np.where(v > thr)[0]
        if len(i): p = b[i].astype(float); r = float(z["r"][f]); k = (np.hypot(p[:, 0] - CX, p[:, 1] - CY) < R - r - 6) & (S.cells(T, float(z["ang"][f]), p, z["pose"][f][:8]) * z["pose"][f][0] > r + 6); i, p = i[k], p[k]; o.append(np.c_[np.full(len(i), f / FPS) + rg.uniform(0, 1 / FPS, len(i)), p, v[i], np.full(len(i), 3), i])
    h = np.vstack(o); return h[np.argsort(h[:, 0])]


def grow(z):
    """№1, версия 2. Рыба дышит: «ввуп» вдоха тянет шары, челюсть щёлкает и всё обрывается, хрустят раскушенные леденцы, рыба надувается, как резиновая, и выдыхает шары — они стучат о круг.
    С каждым укусом рыба больше, поэтому каждый укус чуть ниже и тяжелее прошлого."""
    import s7_grow as S
    T, M_ = S.table(); n = len(z["cnt"]); done = float(z["done"]); M = Track(n / FPS, (.50, .30, -.28)); ride = lambda t: float(np.interp(t, [0, 4, 9, 14, done], [.47, .50, .64, .88, 1.12])); t_ = np.arange(n) / FPS; r = lambda t: np.interp(t, t_, z["r"]); size = lambda t: np.log(r(t) / 4.6) / math.log(40 / 4.6); b, s = z["bites"], z["splits"]; amp = z["amp"]; own = []
    st = [i for i in range(1, n) if amp[i] > 0 and amp[i - 1] <= 0] + ([0] if amp[0] > 0 else []); ex = [i for i in range(1, n) if amp[i] < 0 and amp[i - 1] >= 0]
    for k, (t, m, a, sz) in enumerate(b):
        q = min(1.0, k / 16); shut = float(np.clip((a - 12) / 8, 0, 1)); M.add("челюсть", t - .022, V.snap(sz, q, shut), .84 * ride(t)); e = s[s[:, 3] == k + 1]; c = float(size(t)); w = len(e)
        i = [q_ for q_ in st if q_ / FPS < t]; t0 = max(i) / FPS + (.10 if k < 7 else .03) if i else 0.0; M.add("вдох", t0, V.sip(sz, float(np.clip(t - .10 - t0, .10, .42))), (.27 if k < 7 else .36) * ride(t), .22)
        if m > 4: M.add("жевок", t - .006, V.mouthful(k - 3, q), (.66 + .30 * min(1, (k - 2) / 8)) * ride(t), -.10)
        lead = np.unique(np.linspace(0, w - 1, min(w, 8)).round().astype(int)); u = t - .004; gap = .036 if w < 9 else .017
        for h, i in enumerate(lead):                                              # первые восемь раскушенных слышны по одному, остальные — треском следом
            u = max(e[i, 0], u + gap * rg.uniform(.85, 1.25) if h else e[i, 0]); M.add("хруст", u, V.cracked(k * 3 + h, c, 1.0), (1.25 if w < 3 else 1.0 if w < 9 else .54) * ride(t) * rg.uniform(.85, 1), float(pan(e[i, 1]))); own.append(u)
        if w > 8: rest = np.setdiff1d(np.arange(w), lead); M.swarm("треск", e[rest, 0] + rg.uniform(0, .07 + .05 * q, len(rest)), rg.integers(0, 54, len(rest)), .60 * ride(t) * len(rest) ** -.34 * rg.uniform(.45, 1, len(rest)), pan(e[rest, 1]) + rg.uniform(-.15, .15, len(rest)), crumbs)
        if k < len(b) - 1:
            M.add("рост", t + .035, V.swell(sz), .46 * ride(t) * (1 - .35 * q), -.25)
            if k < 8: M.add("второй жевок", t + S.TH + .055, V.snap(sz, .5, .4), .26 * ride(t))
            i = [q_ for q_ in ex if q_ / FPS > t]
            if i: M.add("выдох", i[0] / FPS + .01, V.spit(sz), .52 * ride(t), .12)
    M.add("огонёк", .02, V.bulb(392, 1), .22, float(pan(S.screen(S.LAMP, z["pose"][0][:8])[0])))
    ce = np.array([S.screen((S.EX, S.EY), q[:8]) for q in z["pose"]]); pz = z["pose"]; sp = np.hypot(np.gradient(ce[:, 0]), np.gradient(ce[:, 1])) * FPS * (pz[:, 7] > 0); sp = np.convolve(sp, np.ones(5) / 5, "same"); on = sp > 170; e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); swims = [(a, b_) for a, b_ in zip(e[::2], e[1::2]) if b_ - a > 7]; turns = np.flatnonzero(np.diff(np.sign(pz[:, 6])) != 0)
    for a, b_ in swims: M.add("взмах", max(0, a / FPS - .04), V.stroke(float(pz[a, 0]), float(np.clip((b_ - a) / FPS + .16, .30, .75))), .60 * ride(a / FPS) * min(1.0, sp[a:b_].max() / 900), float(pan(ce[a:b_, 0].mean())))
    for f in turns: M.add("разворот", f / FPS - .13, V.stroke(float(pz[f, 0]), .27, 1.0), .74 * ride(f / FPS), float(pan(ce[f, 0])))
    print("заплывы:", [(round(a / FPS, 2), round(b_ / FPS, 2), int(sp[a:b_].max())) for a, b_ in swims], "развороты:", [round(f / FPS, 2) for f in turns])
    h = contacts(z, S, T); last = np.full(int(z["cnt"].max()), -9.0); j = np.minimum(np.floor(h[:, 0] * FPS).astype(int), n - 1); busy = np.zeros(n + 8, bool)
    for t, *_ in b: busy[int((t - S.TC) * FPS):int((t + S.TH) * FPS) + 2] = True
    mouth = np.concatenate([S.cells(M_, float(z["ang"][f]), h[j == f][:, 1:3], z["pose"][f][:8]) > 0 for f in np.unique(j)]); h = h[~(busy[j] & mouth)]; bt = np.r_[s[:, 0], s[:, 0]]; bi = np.r_[s[:, 4], s[:, 5]].astype(int); o = np.argsort(bt); bt, bi = bt[o], bi[o]; k = 0; ok = np.ones(len(h), bool)
    for a, (t, i) in enumerate(zip(h[:, 0], h[:, 5].astype(int))):                       # миг рождения — это укус, а не удар
        while k < len(bt) and bt[k] <= t + .02: last[bi[k]] = bt[k]; k += 1
        ok[a] = t - last[i] > .075
    h = loudest(h[ok], 40); c = size(h[:, 0]); v = np.minimum(h[:, 3] / 1000, 1.15); g = v ** 1.15 * (r(h[:, 0]) / 40) ** .55 * np.choose(h[:, 4].astype(int) - 1, (1.0, .75, .62)); cls = np.clip(np.round((1 - c) * 7), 0, 7).astype(int); K = np.where(h[:, 4] == 2, 160, 0) + cls * 20 + rg.integers(0, 20, len(h))
    near = h[:, 0] < 6.5; f_ = front(h[near, 0], g[near], .045); keep = np.ones(len(h), bool); keep[np.where(near)[0][~f_]] = False; h, g, K = h[keep], g[keep], K[keep]        # в начале каждый удар отдельно: ближе 45 мс слышен только сильный
    top = np.interp(t_, [0, 3, 6, 10, 14, done, done + .5, done + 1.5], [.34, .31, .26, .30, .50, .86, .36, .05]); M.swarm("стук", h[:, 0], K, crowd(h[:, 0], .74 * g, top, n), pan(h[:, 1]), taps)
    x = z["ang"]; e = [f for f in range(int((b[-1, 0] + .20) * FPS), n - 2) if x[f] > x[f - 1] and x[f] >= x[f + 1] and x[f] - x[max(0, f - 5):f + 6].min() > .10]
    for i, f in enumerate(e[:6]): M.add("натуга", f / FPS - .02, V.strain(.72 ** i), .60)
    return M, dict(укусов=len(b), раскушено=len(s), вдохов=len(st), выдохов=len(ex), ударов=len(h), натуга=[round(f / FPS, 2) for f in e[:6]])


def stack(z):
    """№2: стопка каучуковых шаров бьёт о полочку, толчок бежит по ней вверх быстрой лесенкой, верхний улетает. Чего он достиг, то и отзывается: дверь, листва, бронза, лифт, парашют, снег, самолёт, горелка. В космосе тихо, только звёзды."""
    n = len(z["cnt"]); M = Track(n / FPS, (2.20, 2.80, 0.22)); rel, ap, lit = z["rel"], z["ap"], z["lit"]; ox = float(pan(930.0))
    for k, t in enumerate(rel):
        m = k + 1; q = k / 8; t0 = t + .30; [M.add("стопка", t - .42 + .026 * i + .05, V.place(i), .13 + .11 * q, ox) for i in range(m if k else 0)]
        M.add("удар", t0, V.dribble(m), .30 + .85 * q ** 1.25, ox); [M.add("лесенка", t0 + .017 * i * 1.35 + .012, V.hop(i), (.26 + .52 * q) * (.72 + .28 * i / max(1, k)), ox + .12 * i / 9) for i in range(1, m)]; up = float(ap[k] - t0); M.add("полёт", t0 + .06, V.climb(up * .92, m), .050 + .085 * q, ox)
        M.add("рекорд", float(ap[k]), V.star(523 * 2 ** (min(k, 7) / 12 * 1.0), .055 if k < 8 else .22), .15 + .05 * q, ox)
    for m, (t, x) in enumerate(zip(lit[:8], (1258, 1359, 1446, 1560, 1330, 1778, 1478, 1640))): M.add("вещи", float(t) + .005, V.landmark(m), (.34, .36, .34, .40, .52, .52, .74, .74)[m], float(pan(x)))
    s = float(lit[8]); M.add("космос", s, V.star(330, .30), .42, 0.0); [M.add("звёзды", s + d, V.star(f, .12), g, x) for d, f, g, x in ((.34, 988, .10, .5), (.58, 1319, .08, -.4), (.86, 1175, .09, .7), (1.10, 1568, .07, .1), (1.62, 988, .08, -.6), (1.95, 1319, .07, .5))]
    return M, dict(стопок=len(rel), вещей=len(lit))


def states(z):
    """№3: бумажная карта рвётся по границам, куски картона стучат друг о друга, съеденный штат комкают и глотают. Кто больше, тот глотает ниже; последний — самый большой глоток."""
    n = len(z["cnt"]); M = Track(n / FPS, (1.1, 1.5, -.35)); e, tr, X, A, on = z["eat"], z["tr"], z["X"], z["A"], z["on"]; big = float(A.max()); ride = lambda t: float(np.interp(t, [0, 3, 9, 13, 16], [.40, .40, .56, .90, 1.25]))
    M.add("карта", .02, V.tear(1, 1.0), .52); area = A[0] / A[0].max(); f_ = front(tr, area ** .4, .042)
    for i in np.argsort(tr): M.add("отрыв" if f_[i] else "отрывы", float(tr[i]), V.tear(int(i), float(area[i] ** .5)), (.46 if f_[i] else .16) * (.55 + .45 * float(area[i]) ** .4), float(X[0, i, 0]) / 520)
    for j, (t, a, b, x, y) in enumerate(e): f = min(n - 1, int(t * FPS)); s = float(np.clip((A[f, int(a)] / big) ** .5, 0, 1)); w = float(np.clip((A[max(0, f - 1), int(b)] / big) ** .5, 0, 1)); last = j == len(e) - 1; M.add("глоток", t - .02, V.crumple(j, 1.0 if last else s * .92), (.60 + .42 * s + .30 * w) * ride(t) * (1.25 if last else 1), x / 520); last and M.add("глоток", t + .20, V.bend(84, 46, .05, .13, .55, .012, (1, .45, .18)), .80)
    [M.add("картон", t, V.card(q, .8), g, .15) for t, q, g in ((16.02, 128, .34), (16.40, 142, .25), (16.74, 134, .19))]      # последний штат остался один и углом трётся о круг
    o = []; near = lambda t, i: any(abs(t - q[0]) < .09 and i in (int(q[1]), int(q[2])) for q in e)
    for f in range(1, n - 1):
        d = (X[f + 1] - 2 * X[f] + X[f - 1]) * FPS; v = np.hypot(d[:, 0], d[:, 1]); g = np.where((v > 34) & (on[f - 1] > .5) & (on[f + 1] > .5) & (f / FPS > tr + .12))[0]; o += [(f / FPS + rg.uniform(0, 1 / FPS), X[f, i, 0], float(v[i]), float(A[f, i])) for i in g if not near(f / FPS, i)]
    o = np.array(o); g = np.minimum(o[:, 2] / 170, 1.2) ** .9 * (.45 + .55 * (o[:, 3] / big) ** .35); k = front(o[:, 0], g, np.interp(o[:, 0], [0, 3, 10, 16], [.060, .055, .070, .10])); o, g = o[k], g[k]
    for (t, x, v, a), q in zip(o, g): M.add("картон", t, V.card(262 * 2 ** (-1.15 * (a / big) ** .42), .9), .44 * q * ride(t), x / 520)
    return M, dict(оторвано=len(tr), съедено=len(e), стуков=len(o))


def pins(z):
    """№5: шар катится по доскам, врезается, каждая кегля получает свой деревянный «ток» и ложится на доски ниже. 10 — каждая слышна, 120 — россыпь, 1 275 — волна, которая растёт, и одна последняя кегля в тишине."""
    n = len(z["cnt"]); M = Track(n / FPS, (1.0, 1.2, -.25)); ev, E = z["ev"], z["ends"]; import s7_pins as S
    for r in range(3):
        c = S.CUT[r]; t0, t1, t2 = E[r]; q = ev[ev[:, 1] == r]; T, X = q[:, 0], pan(q[:, 2]); f0 = (470.0, 560.0, 690.0)[r]; tf = z[f"tf{r}"]; O = z[f"o{r}"]; lie = np.argmax(O[:, :, 4] > 1.5, 0) / 60; ok = lie > 0; L = np.sort(t0 + (lie[ok] - c["a"]) / c["sp"]); L = L[L < t2 - .02]; LX = rg.uniform(-.5, .5, len(L))
        roll = float(T[0] - t0); roll > .1 and M.add("шар", t0 + .01, V.rolling(roll, 1.0), (.62, .50, .34)[r]); M.add("удар", float(T[0]) - .012, V.crash(), (1.0, .82, .52)[r], float(X[0]))
        if r < 2:
            g = rg.uniform(.75, 1, len(T)); k = front(T, g, (.030, .034)[r]); [M.add("кегля", t, V.maple(f0 * rg.uniform(.88, 1.16), 1.0, i), (.62, .46)[r] * v if h else (.30, .12)[r] * v, float(x)) for i, (t, x, v, h) in enumerate(zip(T, X, g, k))]
            g = rg.uniform(.6, 1, len(L)); k = front(L, g, (.05, .045)[r]); [M.add("легла", t, V.topple(f0, .9), (.40, .30)[r] * v, float(x)) for t, x, v, h in zip(L, LX, g, k) if h]; M.add("последняя", t1, V.maple(f0 * 1.05, 1.0, 1), (.62, .66)[r], float(X[-1]))
        else:
            u = (T - t0) / (t1 - t0); top = np.interp(np.arange(n) / FPS, [t0, t0 + 1.2, t0 + 4, t0 + 7, t0 + 9.3, t1], [.34, .28, .34, .46, .56, .30]); k = rg.integers(0, 24, len(T)) + 24 * np.minimum(5, (u * 6).astype(int)); a = rg.uniform(.35, 1, len(T)) ** 1.3; fr = front(T, a, np.interp(u, [0, .15, .6, 1], [.050, .040, .030, .040])); M.swarm("волна", T[~fr], k[~fr], crowd(T[~fr], .24 * a[~fr], top * .75, n), X[~fr], toys); M.swarm("ток", T[fr], k[fr], .60 * a[fr] * np.interp(u[fr], [0, .3, .8, 1], [.70, .62, .92, 1.0]), X[fr], toys)
            b = rg.random(len(L)) < .30; M.swarm("легли", L[b], 144 + rg.integers(0, 24, b.sum()), crowd(L[b], .22 * rg.uniform(.5, 1, b.sum()), top * .5, n), LX[b], toys); M.add("последняя", t1, V.maple(520, 1.0, 1), .92, float(X[-1])); M.add("последняя", t1 + .26, V.topple(520, 1.0), .62, float(X[-1]))
    return M, dict(кеглей=len(ev), заходы=np.round(E, 2).tolist())


def sand(z):
    """№9: гора песка осела, край ползёт клетка за клеткой — каждая клетка шуршит; потом узор застывает кристаллами, их всё меньше и слышно каждый; в конце глубокий удар и тишина."""
    n = len(z["cnt"]); M = Track(n / FPS, (0.00, 0.72, 0.42)); rad, hot, stop = z["rad"], z["hot"], float(z["stop"]); M.add("оседает", .02, V.slump(), .62); up = np.flatnonzero(np.diff(rad) > 0) + 1; T = up / FPS + rg.uniform(0, 1 / FPS, len(up)); k = front(T, np.ones(len(T)), .058)
    for j, t in enumerate(T[k]): q = float(np.clip(t / 8, 0, 1)); M.add("край", t, V.trickle(j, 1.0 - .25 * q), .17 + .24 * q, .75 * math.sin(j * 2.4))
    t = 7.7
    while t < stop - .05: q = (t - 7.7) / (stop - 7.7); M.add("кристалл", t, V.crystal(float(rg.choice((392, 466, 523, 622))) * (1 - .30 * q), 1.0), (.34 + .62 * q) * rg.uniform(.6, 1), rg.uniform(-.7, .7) * (1 - .7 * q)); t += float(np.interp(q, [0, .35, .75, 1], [.052, .070, .13, .30])) * rg.uniform(.6, 1.5)
    fr = np.arange(int(7.6 * FPS), int(stop * FPS)); w = np.maximum(0, -np.diff(hot, append=0)[fr]); m = rg.random((len(fr), 3)) < np.minimum(1, w / 60)[:, None] * .5; i, _ = np.where(m); M.swarm("россыпь", fr[i] / FPS + rg.uniform(0, 1 / FPS, len(i)), rg.integers(0, 40, len(i)), crowd(fr[i] / FPS, np.full(len(i), .20), np.full(n, .26), n), rg.uniform(-.8, .8, len(i)), sugar)
    M.add("замер", stop, V.settled(), 1.05); return M, dict(шагов_края=int(k.sum()), застыло=round(stop, 2))


def drum(z):
    """№21: шарики для пинг-понга сыплются в барабане, рёбра мерно гудят внизу всё чаще; чем больше прилипло, тем реже стук, пока не останется один гул. Тормоз — и все падают разом."""
    import s7_drum as S
    n = len(z["cnt"]); M = Track(n / FPS, (.9, 1.1, -.15)); h = z["hits"]; st = z["stuck"]; a = z["spin"]; stop = S.STOP; k = np.floor((a - math.pi / 2) / (2 * math.pi / S.NR)); T = (np.flatnonzero(np.diff(k) > 0) + 1) / FPS
    [M.add("ребро", t, V.rib(), .13 + .44 * float(np.clip((t - 8) / 8, 0, 1))) for t in T if t < stop]
    g = np.minimum(h[:, 3] / 900, 1.15) ** .9 * np.where(h[:, 4] == 1, 1.0, .75); m = (h[:, 3] > 90); h, g = h[m], g[m]; H = np.c_[h[:, 0], h[:, 1], h[:, 2], g]; o = loudest(H, 14); T, X, G_ = o[:, 0], o[:, 1] / 500, o[:, 3]; late_ = T > stop; fr = front(T, G_, np.interp(T, [0, 2, 8, 14, stop, stop + .1], [.200, .180, .080, .070, .090, .030])); K = np.clip((o[:, 2] / 500 * -1.5 + 2.5).astype(int), 0, 4) * 16 + rg.integers(0, 16, len(T)); ride = np.interp(T, [0, 3, 10, 16, stop, stop + .05, 18.6], [.40, .42, .70, .80, .7, .92, .8])
    M.swarm("пок", T[fr], K[fr], .80 * G_[fr] * ride[fr], X[fr], pongs); top = np.interp(np.arange(n) / FPS, [4.8, 5.2, 12, 16, stop, stop + .05, stop + .5, 18.6], [1e-5, .05, .22, .18, .10, .58, .46, .10]); M.swarm("дробь", T[~fr], K[~fr], crowd(T[~fr], .34 * G_[~fr], top, n), X[~fr], pongs); M.add("тормоз", stop, V.brake(), .74)
    return M, dict(ударов=len(h), слышно_отдельно=int(fr.sum()))


def hanoi(z):
    """№20: каждый диск — своя нота фарфора, большой ниже и громче. Сначала слышно каждый ход, в разгоне маленькие диски сливаются в тихий треск, а средние и большие отбивают поверх него ритм сами собой: 1-2-1-3-1-2-1-4."""
    n = len(z["cnt"]); M = Track(n / FPS, (0.30, 0.90, 0.25)); m, s, d = z["m"], z["beg"], z["d"]; e = s + d; q = m[:, 0]; H = 511; px = np.array([-.55, .10, .75]); slow = d > .055; ride = np.interp(e, [0, 3, 6, 9, 10.2, 13, float(e[-1])], [.62, .60, .66, .80, .72, .92, 1.0])
    for k in np.flatnonzero(slow):
        if k == H: continue
        M.add("снял", float(s[k]) + .01, V.lift(q[k]), .20 * ride[k], px[m[k, 1]]); M.add("лёг", float(e[k]) - .004, V.tile(q[k]), (.62 + .035 * q[k]) * ride[k], px[m[k, 2]])
    f = np.flatnonzero(~slow); g = np.array([.10, .16, .27, .40, .52, .64, .76, .88, 1.0, 1.1])[q[f]]; fr = (q[f] >= 3) | ((q[f] == 2) & (d[f] > .014)); K = q[f] * 6 + rg.integers(0, 6, len(f)); a = f[fr]; M.swarm("ритм", e[a], K[fr], .74 * g[fr] * ride[a], px[m[a, 2]], tiles); b = f[~fr]
    top = np.interp(np.arange(n) / FPS, [0, 3.5, 6, 9, 9.7, 10.6, 13, 16], [.20, .22, .26, .22, .10, .20, .30, .20]); M.swarm("треск", e[b], K[~fr], crowd(e[b], .60 * g[~fr], top, n), px[m[b, 2]], tiles)
    M.add("большой едет", float(s[H]) + .01, V.heavy(float(d[H]) - .02), .62, .10); M.add("большой сел", float(e[H]) - .006, V.seat(), 1.02, px[2]); M.add("собрана", float(e[-1]) + .05, V.seat(), .80, px[2]); return M, dict(ходов=len(m), слышно_отдельно=int(slow.sum() + fr.sum()))


def sparks(z):
    """№24: ракета, круглый бум, потом три, девять… Каждое поколение выше и легче: от одного удара до мягкой дроби, волна за волной и тишина между ними. В конце лопаются все сразу, и целый дождь угольков щёлкает всё реже."""
    n = len(z["cnt"]); M = Track(n / FPS, (0.45, 0.42, -0.55)); A = z["A"]; boom = float(z["boom"]); g, t, x = A[:, 0].astype(int), A[:, 6], pan(A[:, 3]); M.add("ракета", .0, V.launch(1.05), .36, .15); M.add("бутон", 1.045, V.bloom(0), .98, .15)
    for k, v in ((1, .72), (2, .50), (3, .36)):
        for i in np.flatnonzero(g == k): M.add("бутон", float(t[i]) - .004, V.bloom(k), v * rg.uniform(.85, 1), float(x[i]))
    i = np.flatnonzero(g == 4); f = front(t[i], rg.uniform(.7, 1, len(i)), .030); M.swarm("четвёртые", t[i], rg.integers(0, 24, len(i)), np.where(f, .32, .12) * rg.uniform(.8, 1, len(i)), x[i], blooms)
    top = np.interp(np.arange(n) / FPS, [0, 6.4, 7.8, 9.2, 10.6, 11.6], [.2, .30, .34, .40, .50, .50])
    for k in (5, 6, 7): i = np.flatnonzero(g == k); q = rg.uniform(.4, 1, len(i)); f = front(t[i], q, (.040, .036, .032)[k - 5]); K = (k - 5) * 24 + rg.integers(0, 24, len(i)); M.swarm("искры", t[i][f], K[f], (.42, .46, .50)[k - 5] * q[f], x[i][f], pops); M.swarm("искры", t[i][~f], K[~f], crowd(t[i][~f], .20 * q[~f], top * .55, n), x[i][~f], pops)
    full = float(z["full"]); [M.add("блик", full - .04 + .55 * (k + .5) / 12, V.spark(k % 3), .15 + .010 * k, .5 * math.sin(k * 2.1)) for k in range(12)]; M.add("вдох", boom - .86, V.draw_in(.82), .42); M.add("все", boom - .006, V.finale(), 1.12); m = 900; e = boom + .25 + 3.6 * rg.beta(1.5, 2.3, m); q = rg.uniform(.35, 1, m) ** 1.4; f = front(e, q, np.interp(e, [boom, boom + 1.5, boom + 3.8], [.030, .045, .10])); fall = np.interp(np.arange(n) / FPS, [boom, boom + .3, boom + 1.4, boom + 3.9], [.05, .30, .26, .05]); X = rg.uniform(-.9, .9, m)
    M.swarm("угольки", e[f], rg.integers(0, 40, f.sum()), .46 * q[f] * np.interp(e[f], [boom, boom + 1, boom + 3.9], [.8, 1, .55]), X[f], embers); M.swarm("угольки", e[~f], rg.integers(0, 40, (~f).sum()), crowd(e[~f], .20 * q[~f], fall, n), X[~f], embers); return M, dict(взрывов=int((g < 8).sum()) + 1, угольков=m)


def rails(z):
    """№17: стеклянный шарик катится, проваливается между рельсами — «дзынь», через полсекунды стучит по донышку. Восемь размеров — восемь высот. К концу поток: слышны большие, мелочь тихо сыплется позади."""
    n = len(z["cnt"]); M = Track(n / FPS, (.60, .30, -.25)); k, tin, h = z["k"].astype(int), z["tin"], z["hits"]; import s7_rails as S; big = lambda q: .42 + .58 * (q / 7) ** .8; ride = lambda t: np.interp(t, [0, 3, 8, 14, 18], [.40, .42, .62, .98, 1.20])
    f = front(tin, big(k), np.interp(tin, [0, 4, 10, 18], [.03, .05, .085, .10])); [M.add("щель", float(tin[i]), V.through(k[i]), (.42 if f[i] else .13) * big(k[i]) * float(ride(tin[i])), float(pan(S.XD[k[i]]))) for i in range(len(k))]
    q = h[:, 4].astype(int); g = np.minimum(h[:, 3] / 1100, 1.1) ** .9 * big(q) * np.choose(h[:, 5].astype(int) - 1, (.80, .62, 1.0)); down = (h[:, 5] == 3) & (h[:, 3] > 700); [M.add("донышко", t, V.thud(int(a)), .80 * v * float(ride(t)), float(pan(x))) for t, x, a, v in zip(h[down, 0], h[down, 1], q[down], g[down])]
    h, q, g = h[~down], q[~down], g[~down]; m = g > .05; h, q, g = h[m], q[m], g[m]; f = front(h[:, 0], g, np.interp(h[:, 0], [0, 3, 8, 14, 18], [.055, .050, .042, .040, .050])); K = q * 12 + rg.integers(0, 12, len(q)); M.swarm("стекло", h[f, 0], K[f], .66 * g[f] * ride(h[f, 0]), pan(h[f, 1]), glass)
    top = np.interp(np.arange(n) / FPS, [0, 4, 9, 14, 18.4, 19], [.03, .06, .14, .28, .34, .06]); M.swarm("мелочь", h[~f, 0], K[~f], crowd(h[~f, 0], .34 * g[~f], top, n), pan(h[~f, 1]), glass); M.add("собрано", float(z["end"]) + .02, V.topped(), .82, .2); [M.add("собрано", float(z["end"]) + S.BACK + .06 * (7 - q), V.glassy(q, .5), .24, float(pan(S.XC[q]))) for q in range(8)]; return M, dict(шаров=len(k), ударов=len(h) + int(down.sum()), слышно_отдельно=int(f.sum()))


def magnets(z):
    """№12: тик — магнит отпустили, щёлк — он прыгнул к соседу. Чем больше кусок, тем ниже щелчок; слияние кусков — тяжёлый «клац». К концу щелчков всё меньше, и последний самый громкий."""
    n = len(z["cnt"]); M = Track(n / FPS, (.70, .55, -.25)); h, sz, hold, one = z["hits"], z["sz"], z["hold"], float(z["one"]); X0 = z["X"][0]; import s7_magnets as S; px = lambda x: np.asarray(x) / 520
    for t, x in zip(hold, X0[:, 0]): M.add("тик", float(t), V.pin(), .115, float(px(x)))
    lab = z["lab"]; f = np.minimum((h[:, 0] * FPS).astype(int), n - 1); a, b = h[:, 4].astype(int), h[:, 5].astype(int); e = np.maximum(0, f - 8); was = lab[e, a] != lab[e, b]; s0, s1 = sz[e, a], sz[e, b]; small = np.minimum(s0, s1); tot = s0 + s1; big = was & (small >= 5); ride = lambda t: float(np.interp(t, [0, 3, 9, 14, one], [.60, .58, .72, .95, 1.15]))
    g = np.minimum(h[:, 3] / 420, 1.1) ** .8 * np.where(was, 1.0, .40); k = front(h[:, 0], g + big * 2, .045)
    for i in np.flatnonzero(k):
        q = float(min(1.0, tot[i] / 90)); M.add("клац" if big[i] else "щёлк", float(h[i, 0]) - .003, V.clunk(q) if big[i] else V.snapon(q * .6), (.98 if big[i] else .66 * g[i]) * ride(h[i, 0]), float(px(h[i, 1])))
    for i in np.flatnonzero(~k): M.add("щёлки", float(h[i, 0]), V.snapon(.1, .7), .16 * g[i], float(px(h[i, 1])))
    M.add("один", one + .03, V.whole(), .92); return M, dict(щелчков=int(k.sum()), слияний=int(big.sum()))


def moon(z):
    """№19: каждый виток — низкое «вуум», каждая тысяча километров — камешек. Перед разрывом куча скрежещет, потом разлом, лавина гальки, удары о Землю. Обломки остывают и щёлкают всё реже, кольцо смыкается."""
    import s7_moon as S
    n = len(z["cnt"]); M = Track(n / FPS, (1.15, 0.90, -0.50)); b = float(z["brk"]); X, ON = z["X"], z["on"]; s = S.Scene(); d = z["cnt"]; c = X[0].mean(0); a = []
    for f in range(int((b + .5) * FPS)): k = np.hypot(*(X[f] - c).T) < 1.3 * S.RM; c = X[f][k].mean(0) if k.sum() > 30 else c; a.append(math.atan2(c[1], c[0]))
    a = np.unwrap(a); k = np.floor((a - .25 * math.pi) / (math.pi / 2)); P = (np.flatnonzero(np.diff(k) != 0) + 1) / FPS; P = [t for t in P if t < b - .15]; [M.add("виток", max(0.0, float(t) - .45), V.pass_by(float(t / b)), .40 + .22 * float(t / b), .55 * math.cos(a[int(t * FPS)])) for t in P]; M.add("виток", .0, V.pass_by(0), .34, -.3)
    k = np.floor(d / 1000); T = (np.flatnonzero(np.diff(k) < 0) + 1) / FPS; [M.add("километры", float(t), V.step_down(i), .66 + .030 * i, .55 * math.cos(a[min(len(a) - 1, int(t * FPS))])) for i, t in enumerate(T) if t < b - .1]
    t = 4.35
    for i in range(9): M.add("скрежет", t, V.strainrock(i), .16 + .062 * i, .4 * math.cos(a[min(len(a) - 1, int(t * FPS))])); t += .46 - .032 * i
    M.add("разлом", b - .01, V.split(), 1.10, .1); go = s.go; o = np.flatnonzero((go > b - .3) & (go < 90)); T = np.sort(go[o] + rg.uniform(0, 1 / FPS, len(o))); q = rg.uniform(.35, 1, len(T)) ** 1.3; f = front(T, q, np.interp(T, [b, b + .5, b + 1.5, b + 3], [.030, .034, .050, .08])); K = np.clip(np.interp(T, [b, b + 1.4], [0, 3]) + rg.normal(0, .6, len(T)), 0, 3).astype(int) * 20 + rg.integers(0, 20, len(T)); u = np.interp(T, [b, b + .6, b + 2], [.80, .62, .40]); ang = rg.uniform(-.5, .5, len(T)); M.swarm("лавина", T[f], K[f], .88 * q[f] * u[f], ang[f], scree); M.swarm("лавина", T[~f], K[~f], crowd(T[~f], .22 * q[~f], np.interp(np.arange(n) / FPS, [b, b + .3, b + 1.2, b + 3], [.42, .46, .28, .06]), n), ang[~f], scree)
    h = z["hits"]; g = rg.uniform(.55, 1, len(h)); f = front(h[:, 0], g, np.interp(h[:, 0], [b, b + 1, b + 3, 17], [.060, .075, .10, .16])); [M.add("на Землю", float(t), V.crater(float(np.clip((t - b) / 3, 0, 1))), (.52 if m else .12) * v * float(np.interp(t, [b, b + 1.5, 12, 17], [1.0, .80, .55, .45])), float(x) / 400) for (t, x, y, _), v, m in zip(h, g, f)]
    e = go[o] + s.cool[o] * 1.35; m = e < n / FPS - .1; e = np.sort(e[m]); q = rg.uniform(.35, 1, len(e)) ** 1.2; f = front(e, q, np.interp(e, [b + 2, b + 4, 13, 17], [.050, .060, .10, .26])); M.swarm("остыл", e[f], rg.integers(0, 40, f.sum()), .74 * q[f] * np.interp(e[f], [b + 2, 11, 14, 17], [.55, .95, .85, .6]), rg.uniform(-.8, .8, f.sum()), cool); M.swarm("остыл", e[~f], rg.integers(0, 40, (~f).sum()), crowd(e[~f], .14 * q[~f], np.full(n, .10), n), rg.uniform(-.8, .8, (~f).sum()), cool)
    for t, g in ((11.2, .30), (12.9, .30), (14.6, .40), (16.05, .44)): M.add("кольцо", t, V.ringed(), g)
    [M.add("остыл", t, V.cooled(), g, x) for t, g, x in ((15.62, .42, -.5), (15.90, .34, .4), (16.13, .38, .1), (16.47, .30, -.3), (16.74, .26, .6))]
    return M, dict(витков=len(P) + 1, обломков=len(o), упало=len(h))


def strings(z):
    """№14: удар о круг — низкая струна под пальцем, порванная нитка — сухой щипок (короткая выше), шар о шар — глухо. Вылет — удар и россыпь обрывков; круг краснеет — два тяжёлых удара; победитель перебирает по три струны."""
    import s7_strings as S
    n = len(z["cnt"]); M = Track(n / FPS, (.55, .45, -.25)); H, Q, win, X = z["hits"], z["S"], float(z["win"]), z["X"]; px = lambda x: np.asarray(x) / 520; ride = lambda t: float(np.interp(t, [0, 3, 8, S.STOP, 12, win], [.34, .40, .60, .80, 1.05, 1.25])); w = H[H[:, 4] == 1]; g = np.full(len(w), .8); f = front(w[:, 0], g, np.interp(w[:, 0], [0, 6, 9], [.20, .16, .10]))
    for j, (h, m) in enumerate(zip(w, f)):
        if h[0] < win: M.add("узел", float(h[0]) - .002, V.knot(.5 + .5 * h[2] / 490, 1.0), (.58 if m else .10) * ride(h[0]) * (.55 if h[0] > S.STOP else 1.0), float(px(h[1])))
    T = Q[Q[:, 3] < 90]; T = T[np.argsort(T[:, 3])]; g = rg.uniform(.75, 1, len(T)); f = front(T[:, 3], g, np.interp(T[:, 3], [0, 3, 8], [.110, .100, .060])); L = np.hypot(np.cos(T[:, 1]) * 490 - T[:, 4], np.sin(T[:, 1]) * 490 - T[:, 5]) / 900
    for q, m, v, l in zip(T, f, g, L): M.add("щипок", float(q[3]) - .002, V.twang(float(np.clip(l, 0, 1)), 1.0, not m), (.86 if m else .16) * v * ride(q[3]), float(px(q[4])))
    b = H[(H[:, 4] == 2) & (H[:, 0] < win)]; [M.add("шар о шар", float(h[0]), V.bump(), .46 * ride(h[0]), float(px(h[1]))) for h, m in zip(b, front(b[:, 0], np.ones(len(b)), .12)) if m]
    for t in np.sort(z["out"])[:5]: j = int(np.argmin(np.abs(z["out"] - t))); M.add("вылет", float(t) + .012, V.unstrung(), .98, float(px(X[min(n - 1, int(t * FPS)), j, 0])))
    M.add("последний раунд", S.STOP, V.last_round(), .92); e = w[w[:, 0] >= win]; [M.add("перебор", float(h[0]) - .002, V.strum(i / max(1, len(e) - 1)), .80 + .24 * i / len(e), float(px(h[1]))) for i, h in enumerate(e)]
    return M, dict(порвано=len(T), ударов=len(w), перебор=len(e))


def marble(z):
    """№16: большая капля — низкий «бульп», чем меньше, тем выше; венок из двенадцати — короткая гроздь по кругу. Иглы — мягкий плеск, который разгоняется вместе с ними. В конце круги по всей воде."""
    import s7_marble as S
    n = len(z["cnt"]); M = Track(n / FPS, (0.50, 0.30, 0.10)); L = len(S.WAVES)
    for k, (w, rr, rad, _) in enumerate(S.WAVES):
        t = S.DROP[k]; q = float(np.clip(1 - math.log2(rad / 13) / math.log2(190 / 13), 0, 1)); up = .52 + .40 * k / L
        if k == L - 1: M.add("круги", t - .01, V.spread(), 1.10); M.add("круги", t + .98, V.gather(), .62); continue
        if w == 0: M.add("капля", t - .01, V.blot(q * .9), .95 * up + (.12 if k > 8 else 0)); continue
        for j in rg.permutation(12): b = (0, 0, S.SEC)[w] + 2 * S.SEC * j; M.add("венок", t - .015 + .085 * rg.random(), V.blot(q, .9), .34 * up * rg.uniform(.75, 1.1), .8 * math.cos(b))
        M.add("венок", t - .012, V.blot(q * .8), .42 * up)
    for i, (ax, r0, r1, t0, d, wd) in enumerate(S.PULLS): M.add("иглы", t0, V.swirl(d, .3 * i), .50 + .07 * i, (-.25, .25, -.15, .15)[i])
    return M, dict(капель=int(z["cnt"][-1]))


def jam(z):
    """№7: игрушечные машинки. Кто-то тронул тормоз — визг, и по кругу назад бежит «ток… ток…»: встаёт одна за другой. Впереди трогаются — «врум». В пробке гудят. Автобус вздыхает и держит скорость; стук всё реже, последняя тронулась — всё едет."""
    import s7_jam as S
    n = len(z["cnt"]); M = Track(n / FPS, (1.2, .9, -.45)); V_, X, ln = z["V"], z["X"], z["ln"]; Sc = S.Scene(); at = lambda j, f: float((Sc.where(X[f, j] - ln[j] / 2)[0][0] - 1319) / 520); st = []; go = []
    for j in range(S.N):
        stood = False
        for f in range(n):
            if not stood and V_[f, j] < S.STOP: stood = True; st.append((f / FPS, j))
            elif stood and V_[f, j] > 75: stood = False; go.append((f / FPS, j))
    st, go = np.array(sorted(st)), np.array(sorted(go)); ride = lambda t: float(np.interp(t, [0, 2, 5, 7.5, 10, 13, 16.6], [.34, .36, .50, .66, .80, 1.0, 1.15])); M.add("поток", .0, V.cruise(.9), .34); M.add("тормоз", S.TAP, V.skid(), .92, at(19, int(S.TAP * FPS)))
    for q, v, bus_, g in ((st, V.halt, "встала", .90), (go, V.pull_off, "тронулась", .40)):
        f = front(q[:, 0], np.ones(len(q)), .15); [M.add(bus_, float(t), v(), (g if m else .12 * g) * ride(t), at(int(j), int(t * FPS))) for (t, j), m in zip(q, f)]
    t = 4.4; k = 0
    while t < 13.6:                                                              # гудят те, кто стоит
        f = int(t * FPS); w = np.flatnonzero(V_[f] < S.STOP)
        if len(w) and abs(t - S.BUS - .3) > .7: j = int(rg.choice(w)); two = k % 3 == 1; M.add("гудок", t, V.honk(k, .09 if two else .15), .30 * ride(t), at(j, f)); two and M.add("гудок", t + .15, V.honk(k, .11), .30 * ride(t), at(j, f)); k += 1
        t += rg.uniform(.75, 1.25)
    M.add("автобус", S.BUS, V.bus_horn(), .66, at(Sc.bus, int(S.BUS * FPS))); e = float(z["free"]); M.add("поехали", e + .05, V.cruise(1.5), .60); [M.add("поехали", e + .18 + d, V.honk(a, .10), .42, x) for d, a, x in ((0, 0, -.5), (.16, 0, -.5), (.44, 2, .5), (.60, 2, .5))]
    return M, dict(остановок=len(st), стартов=len(go), гудков=k)


def loop(z):
    """№15: стеклянный шар считает шпалы — «так-так-так», всё быстрее вниз и всё медленнее к верху петли. Сорвался — тишина полёта и звон осколков. Домик щёлкает по рейке на фут выше. В финале радуга шаров отбивает ровную дробь."""
    import s7_loop as S
    n = len(z["cnt"]); M = Track(n / FPS, (.35, .35, -.10)); T = z["T"]; st = 104.0; ride = lambda t: float(np.interp(t, [0, 3, 8, 11.4, 14, 20], [.34, .40, .56, .72, .84, 1.12]))
    def run(o, t0, g, until=99.0, gap=.0):
        q = o[:, 3] - o[0, 3]; k = np.arange(1, int(q[o[:, 4] > .5].max() / st)); i = np.array([int(np.argmax(q >= v * st)) for v in k]); i = i[(i > 0) & (o[i, 4] > .5) & (o[i, 0] < S.W) & (t0 + i / FPS < until)]
        for j in i: v = float(np.hypot(*(o[j, :2] - o[j - 1, :2])) * FPS / 1050); M.add("шпалы", t0 + j / FPS, V.sleeper(min(1.0, v), .5 + .5 * v), g * (.45 + .6 * v) * ride(t0 + j / FPS), float((o[j, 0] - 1319) / 520))
    for k, t0 in enumerate(T):
        h = [q for q in z["hits"] if q[4] == k]; end = h[0][0] if h else 99.0; M.add("щиток", t0 - .01, V.let_go(), .52 * ride(t0), -.6); run(z["runs"][k], t0, .82, end)
        if h: M.add("разбился", end - .004, V.smash(k), 1.0 * ride(t0 + 2) + .12, float((h[0][1] - 1319) / 520)); [M.add("осколки", end + .22 + .5 * rg.random(), V.shard(i, .5), .20 * ride(t0), rg.uniform(-.1, .5)) for i in range(7)]
        if k + 1 < len(T): [M.add("рейка", t0 + .75 + 1.1 * (.12 + .76 * (i + .5) / 7), V.cog(i), .40 * ride(t0), -.6) for i in range(7)]
    ok = float(T[-1]) + float(np.argmax(z["runs"][-1][:, 3] > 2 * math.pi * S.A) / FPS); M.add("прошёл", ok, V.made_it(), .66, .3); o = z["runs"][-1]; i0 = int(np.argmax(o[:, 3] > 0)); i1 = int(np.argmax(o[:, 3] > math.pi * S.A)); i2 = int(np.argmax(o[:, 3] > 2 * math.pi * S.A)); M.add("щиток", S.TRAIN - .01, V.let_go(), .7, -.6)
    for j in range(S.NT):
        t = S.TRAIN + S.STEP * j
        for i, g, q, x in ((i0, .74, .9, .15), (i1, .40, .15, .3), (i2, .52, .6, .3)):
            if t + i / FPS < n / FPS - .06: M.add("радуга", t + i / FPS + rg.uniform(-.006, .006), V.sleeper(q + .12 * math.sin(j * .33), .9), g * ride(t + i / FPS) * rg.uniform(.85, 1), x)
        if t + 1.2 < n / FPS and j % 3 == 0: M.add("блеск", t + i1 / FPS, V.shard(j, .4), .14 * ride(t), .3)
    return M, dict(попыток=len(T), шаров_в_потоке=S.NT)


def school(z):
    """№10: слышен только хвост акулы и укусы — глухие взмахи под водой, на рывке чаще и ближе; каждая схваченная рыбка чмокает. Стая собирается — тысячи пузырьков густеют в тишину. Пасть открывается низким подъёмом и щёлкает разом."""
    import s7_school as S
    n = len(z["cnt"]); M = Track(n / FPS, (1.5, 1.1, -.62)); K, e = z["K"], z["eat"]; ride = lambda t: float(np.interp(t, [0, 4, 9.8, 13, 15, 19], [.14, .21, .48, .80, 1.5, 1.7])); ph = np.floor(K[:, 4] / (2 * np.pi)); on = np.flatnonzero(np.diff(ph) > 0); near = lambda f: float((K[f, 0] - 1319) / 520); last = -1.0
    for f in on:
        t = f / FPS; v = min(1.0, K[f, 5] / 640)
        if t > 14.8 or t - last < .20 or v < .32: continue
        last = t; M.add("хвост", t - .10, V.sweep(v), (.20 + .50 * v) * ride(t), near(f))
    T = np.repeat(e[:, 0], e[:, 1].astype(int)); X = np.repeat(e[:, 2], e[:, 1].astype(int)); T = np.sort(T + rg.uniform(0, .05, len(T))); f = front(T, rg.uniform(.5, 1, len(T)), .075); [M.add("укус", float(t), V.nip(int(rg.integers(8))), 1.0 * ride(t) * rg.uniform(.7, 1), float((x - 1319) / 520)) for t, x, g in zip(T, X, f) if g]; g = ~f; M.swarm("мелочь", T[g], rg.integers(0, 40, g.sum()), crowd(T[g], .30 * np.ones(g.sum()), np.full(n, .20), n), (X[g] - 1319) / 520, bubbles)
    m = 900; q = S.FORM + .25 + (S.READY - S.FORM - .5) * rg.beta(2.2, 1.7, m); f = front(q, rg.uniform(.4, 1, m), .034); M.swarm("сборка", q[f], rg.integers(0, 40, f.sum()), .34 * rg.uniform(.6, 1, f.sum()), rg.uniform(-.6, .7, f.sum()), bubbles); M.swarm("сборка", q[~f], rg.integers(0, 40, (~f).sum()), crowd(q[~f], .20 * np.ones((~f).sum()), np.full(n, .22), n), rg.uniform(-.6, .7, (~f).sum()), bubbles)
    M.add("пасть", S.CHASE + .02, V.maw(), .50, .4); M.add("щелчок", S.SNAP - .02, V.clap_(), .66, .5); [M.add("хвост", S.CHASE + .78 + .13 * i, V.sweep(.9), .62, .7) for i in range(6)]; M.add("рассыпались", S.FREE, V.freed(1.5), 1.05, .2)
    [M.add("стая", S.FREE + 1.35 + .42 * i, V.sweep(.25 + .1 * (i % 2)), .42, .5 * math.sin(i)) for i in range(5)]; return M, dict(укусов=len(e), рыбок=int(e[:, 1].sum()), взмахов=len(on))


bubbles = [V.in_place() for _ in range(40)]
def drip(z):
    """№13: каждая капля слышна; чем ближе сосулька к сталагмиту, тем короче полёт — капли звонче и чаще. Пара срослась — глухой «ток» камня и тихий звон. В самом конце — тишина, гулкий удар и крылья летучих мышей."""
    import s7_drip as S
    n = len(z["cnt"]); M = Track(n / FPS, (.10, .20, .05)); D = z["D"]; fall = D[:, 1] - D[:, 0]; h = np.clip(fall / .95, 0, 1); tm = np.array([S.COL[int(c)][4] for c in D[:, 2]]); left = np.clip((tm - D[:, 1]) / 3.0, 0, 1); ride = np.interp(D[:, 1], [0, 3, 8, 13, 17], [.40, .46, .62, .80, .95]); w = (.45 + .55 * (1 - left)) * rg.uniform(.8, 1, len(D)); f = front(D[:, 1], w, .135)
    for i in range(len(D)): x = float((D[i, 3] - 1319) / 520); M.add("капли", float(D[i, 1]), V.plip(float(h[i]), i, 1.0 if f[i] else .4), (.95 if f[i] else .20) * float(w[i] * ride[i]), x)
    for c, (x, _, _, _, t, _) in enumerate(S.COL): big = c == 4; M.add("срослись", t, V.grown(1.0 if big else .2 + .05 * c), 1.35 if big else .62 + .035 * t, float((x - 1319) / 520))
    M.add("крылья", S.LAST + .28, V.flutter(1.9), .62, .2); M.add("крылья", S.LAST + S.LATE, V.flutter(1.25), .50, .35); [M.add("кристаллы", S.LAST + .16 + .10 * k, V.mix(.5 * V.live("chime", k % 2, -6 + 3 * k, .9, 400, 5000)), .16 - .018 * k, .6 * math.sin(k * 2.2)) for k in range(6)]; m = [S.LAST + .75 + .31 * k + .06 * math.sin(k * 5) for k in range(6)]; [M.add("капли", t, V.plip(.35, k, .8), .30 * .86 ** k, .6 * math.sin(k * 1.7)) for k, t in enumerate(m)]
    return M, dict(капель=len(D), встреч=S.NC)


def ship(z):
    """№8: мах — «вжух» внизу, скрип мачты наверху, врр колеса. Монеты в трюме перекатываются тихо; за девяносто градусов — первые звонкие удары, потом золотой дождь и редкие монетки вдогонку."""
    n = len(z["cnt"]); M = Track(n / FPS, (.55, .45, -.15)); th, om, h = z["th"], z["om"], z["hits"]; e = th - 2 * np.pi * np.round(th / (2 * np.pi)); low = [i for i in range(1, n) if e[i - 1] * e[i] <= 0 and abs(e[i]) < .5]; ride = lambda t: float(np.interp(t, [0, 4, 8.5, 11, 14, 18], [.42, .50, .66, .84, 1.0, 1.0])); X = lambda x: (x - 1319) / 520
    for i in low: v = min(1.0, abs(float(om[i])) / 7.0); M.add("мах", i / FPS - .22, V.swing(v), (.42 + .60 * v) * ride(i / FPS)); i / FPS < 15 and M.add("колесо", i / FPS - .02, V.tyre(), .30 * ride(i / FPS))
    for k, i in enumerate(z["pk"]): M.add("скрип", i / FPS - .12, V.timber(k, k / 11), .46 * ride(i / FPS), .75 * (1 if th[i] < 0 else -1))
    v = np.clip(h[:, 3] / 1500, .12, 1.0); kind = h[:, 4].astype(int); g = v ** .8 * np.choose(kind - 1, (.55, 1.0, .40)); T = h[:, 0]; f = front(T, g, np.interp(T, [0, 9, 11, 15, 18], [.13, .12, .075, .060, .11])); K = np.where(kind == 2, 24, 0) + rg.integers(0, 24, len(T))
    M.swarm("золото", T[f], K[f], 1.05 * g[f] * np.array([ride(t) for t in T[f]]), X(h[f, 1]), gold); M.swarm("золото", T[~f], K[~f], crowd(T[~f], .26 * g[~f], np.interp(np.arange(n) / FPS, [0, 9, 12, 15, 18], [.05, .07, .30, .34, .10]), n), X(h[~f, 1]), gold)
    [M.add("монетка", t, V.doubloon(k * 7 + 3, .8, .4), .34 * .93 ** k, .6 * math.sin(k * 2.3)) for k, t in enumerate((16.72, 17.18, 17.41, 17.92, 18.16, 18.55))]; t0 = float(np.sort(z["out"])[8]); [M.add("первые", t0 + .02 + .16 * k, V.doubloon(k * 5, 1.0), .55 - .06 * k, .4) for k in range(3)]; return M, dict(махов=len(low), ударов=len(h))


gold = [V.doubloon(k, .9, 0.0) for k in range(24)] + [V.doubloon(k, 1.0, 1.0) for k in range(24)]
def circles(z):
    """№23: часовой механизм рисует. Тикает только на поворотах линии: у зубцов хвоста и бахромы — частая дробь, на гладкой спине — тишина. Замкнул — большая пружина бьёт, рыба ворчит и трижды клацает зубами."""
    import s7_circles as S
    n = len(z["cnt"]); M = Track(n / FPS, (.55, .45, -.12)); P = z["P"]; m = len(P); q = 11; a = P - np.roll(P, q, 0); b = np.roll(P, -q, 0) - P; g = np.abs(np.angle(np.exp(1j * (np.arctan2(b[:, 1], b[:, 0]) - np.arctan2(a[:, 1], a[:, 0]))))); I = [i for i in range(q, m - q) if g[i] > .62 and g[i] == g[i - q:i + q + 1].max()]; T = S.T0 + (S.T1 - S.T0) * np.array(I) / m; v = np.clip(g[I] / 2.6, 0, 1); ride = np.interp(T, [0, 4, 9, 13.6], [.52, .60, .78, 1.0]); f = front(T, v, .062)
    for t, u, r, on, i in zip(T, v, ride, f, I): M.add("колёсики", float(t), V.gear(float(u), int(rg.integers(36))), (.92 if on else .22) * (.35 + .65 * float(u)) * float(r), float((P[i, 0] - 1319) / 520))
    M.add("замкнул", S.T1, V.closed(), .95, .1); M.add("ворчит", S.T1 + .55, V.growl(.9), .62, .3)
    for k, b_ in enumerate(S.BITE): M.add("клац", b_ - .012, V.snap_shut(k), 1.08 + .08 * k, .55); M.add("ворчит", b_ - .62, V.growl(.5), .30, .4)
    M.add("ворчит", S.BITE[2] + .62, V.growl(.8), .46, .35); return M, dict(поворотов=len(I), слышно=int(f.sum()))


def leaf(z):
    """№22: каждая съеденная росинка — свой влажный «бульк» (крупная ниже), большая капля накатывает на край — «уомп», коровка топочет и стрекочет крыльями; в конце капля срывается, лист пружинит, коровка садится."""
    n = len(z["cnt"]); M = Track(n / FPS, (0.10, 0.08, -0.05)); q = z["path"]; e = z["eat"].astype(float); r = z["E"][:, 2]; fell = float(z["fell"]) / FPS; off = float(q[:, 13].max()); t_ = np.arange(n) / FPS; ride = lambda t: np.interp(t, [0, 4, 8, 12, fell], [.24, .34, .62, .98, 1.25]); T = e + rg.uniform(0, 1 / FPS, len(e)); u = np.clip((r - 3.4) / 6, 0, 1); f = front(T, .3 + u, np.interp(T, [0, 5, 9, 16], [.200, .125, .070, .052])); X = pan(z["E"][:, 0])
    for t, a, x in zip(T[f], u[f], X[f]): M.add("росинки", float(t), V.dewy(float(a), int(rg.integers(40))), (.66 + .44 * float(a)) * float(ride(t)), float(x) * .8)
    b = ~f; M.swarm("роса гурьбой", T[b], rg.integers(0, 48, int(b.sum())), crowd(T[b], .22 * ride(T[b]), np.interp(t_, [0, 5.5, 6.5, 9, 16], [.0, .0, .10, .20, .34]), n), X[b] * .8, dews)
    v = q[:, 2:4]; a = np.hypot(*np.diff(v, axis=0).T); hit = []
    for k in np.argsort(-a):
        if a[k] < 75 or k / FPS > fell: break
        if all(abs(k - j) > 26 for j in hit): hit.append(int(k))
    for k in hit: M.add("край", k / FPS, V.gloop(float(min(1, a[k] / 420) * min(1, math.sqrt(q[k, 4]) / 170))), .95 * float(ride(k / FPS)), float(pan(q[k, 0])) * .8)
    air = q[:, 8] > 0; up = [k for k in range(1, n) if air[k] and not air[k - 1]] + ([0] if air[0] else [])
    for k in up: M.add("крылья", k / FPS, V.wings(.55 if q[k, 8] < 50 else fell + 1.5 - off), .50 * float(ride(k / FPS)), .3)
    P = z["rim"][np.floor(q[:, 5]).astype(int) % len(z["rim"])]; d = np.cumsum(np.r_[0, np.hypot(*np.diff(P, axis=0).T)] * ~air); s = [int(np.searchsorted(d, x)) for x in np.arange(44, d[-1], 44)]
    for i, k in enumerate(s):
        if k < n and k / FPS < off: M.add("лапки", k / FPS, V.tiptoe(i), .050 * float(np.interp(k / FPS, [0, 6, 11, 12.6, 14], [.4, 1, 4.0, 4.0, 2.4])), float(pan(P[k, 0])) * .8)
    M.add("сорвалась", fell - .02, V.lets_go(), 1.10, .1); [M.add("лист", fell + .20 + .546 * j, V.springy(j), .80, .05) for j in range(4)]; M.add("села", fell + 1.55, V.gloop(.12), .40, .1); [M.add("лапки", fell + 1.62 + .09 * j, V.tiptoe(j), .34, .1) for j in range(3)]; import s7_leaf as S; w = np.linspace(0, 1, 400); y = 132 * w * w * (3 - 2 * w); [M.add("лапки", fell + S.WALK + 1.36 * float(np.interp(d_, y, w)), V.tiptoe(j), .40 - .012 * j, .08) for j, d_ in enumerate(np.arange(4, 130, 13.0))]; return M, dict(росинок=len(T), отдельно=int(f.sum()), ударов=len(hit), взлётов=len(up), шагов=len(s))


def truck(z):
    """№18: железо складывается там, где колесо на самом деле давит (по потере высоты кузовов); каждая машина кончается рыком мотора — колёса выросли; в каньоне два провала, стон рамы и выезд."""
    import s7_truck as S
    n = len(z["cnt"]); M = Track(n / FPS, (.45, .35, -.12)); o, hs, ev, xc = z["out"], z["hs"].astype(float), z["ev"], float(z["xc"]); loss = np.r_[0, np.maximum(0, -np.diff(hs.sum(1)))]; sm = np.convolve(loss, np.ones(3) / 3, "same"); t_ = np.arange(n) / FPS; ride = lambda t: float(np.interp(t, [0, 5, 10, 15, 18.7], [.30, .44, .66, .92, 1.15])); K = []; top = np.interp(t_, [0, 6, 12, 18], [sm[:360].max(), sm[:720].max(), sm[:900].max(), sm.max()])
    for f in np.argsort(-sm / top):
        if sm[f] / top[f] < .16: break
        if all(abs(f - g) >= (12 if f > 400 else 15) for g in K): K.append(int(f))
    for j, f in enumerate(sorted(K)): q = float(np.clip(sm[f] / top[f], 0, 1)); M.add("железо", f / FPS - .012, V.crunch(q, j), (.50 + .55 * q) * ride(f / FPS), .12)
    for k, (a, b) in enumerate(ev): M.add("мотор", b, V.rev(k / 13), .62 * ride(b) * (1.0 if k else .8), .05)
    x, w, y1, y2 = o[:, 0], o[:, 8], o[:, 3], o[:, 4]; low = lambda y, a, b: a + int(np.argmax(y[a:b])); a1 = int(np.argmax(x + w / 2 > xc)); a2 = int(np.argmax(x - w / 2 > xc)); D1, D2 = low(y1, a1, a1 + 70), low(y2, a2, a2 + 70)
    for i, d in enumerate((D1, D2)): M.add("провал", d / FPS - .03, V.plunge(1.0), 1.15 + .1 * i, .25 - .5 * i); M.add("рама", d / FPS + .16, V.frame_creak(i), .62, .1); M.add("мотор", d / FPS + .30, V.rev(1.0, .72), .84, .0)
    an = o[:, 7] * 24 / (2 * np.pi); N_ = np.floor(an).astype(int); U = [f for f in np.where(np.diff(N_) > 0)[0] + 1 if f / FPS > ev[-1, 1] + .25 and not xc - 60 < x[f] - w[f] / 2 < xc + S.GAP + 60 and not xc - 60 < x[f] + w[f] / 2 < xc + S.GAP + 60]
    for j, f in enumerate(U): M.add("шины", f / FPS, V.lug(j), .34, -.2 + .4 * (j % 2))
    e = float(np.argmax(x - w / 2 > xc + S.GAP)) / FPS; M.add("выехал", e - .10, V.plunge(.55), .80, -.2); [M.add("мотор", e + .24 + .27 * j, V.rev(.5 + .25 * j, .34), .70 + .12 * j) for j in range(2)]; return M, dict(складок=len(K), провалы=[round(d / FPS, 2) for d in (D1, D2)], выехал=round(e, 2))


def cham(z):
    """№6: взмахи каждого гостя, выстрел языка, шлепок, глоток; потом волна листает чешую от пасти до кончика хвоста. Последний жучок зажигает свет."""
    import s7_cham as S
    n = len(z["cnt"]); M = Track(n / FPS, (1.65, 1.74, 0.27)); E = z["eat"]; ride = lambda t: float(np.interp(t, [0, 5, 10, 15, 18.2, 22], [.40, .50, .66, .84, 1.06, 1.06])); rg = np.random.default_rng(6); m = 0
    for k, e in enumerate(E):
        v = ride(e); w = {1: 60, 2: 13, 3: 17, 4: 12, 5: 14}.get(k + 1, 0); a = max(.10, e - 1.02)
        if k + 1 in (2, 3, 4, 5):
            for j in range(int(np.ceil(a * w / np.pi)), int(np.floor((e - .16) * w / np.pi)) + 1): M.add("крылья", j * np.pi / w - .01, V.flap(j), .52 * v * (.55 + .45 * min(1, (j * np.pi / w - a) / .4)), .5)
        elif k < 7: M.add("жужжит", a, V.buzz({0: 204, 5: 150, 6: 128}[k], e - .24 - a), .46 * v, .5); M.add("жужжит", a + .30, V.buzz({0: 224, 5: 168, 6: 140}[k], .34), .22 * v, .6)
        else: [M.add("огонёк", t, V.wink(.35), .60 * v, .5) for t in ((np.pi / 2 + 2 * np.pi * j) / 9 for j in range(int(9 * a / 2 / np.pi), 40)) if a < t < e - .1]
        M.add("язык", e - .115, V.thwip(k), .66 * v, .30); M.add("шлёп", e - .008, V.smack(k), .98 * v, .55); M.add("тянет", e + .05, V.slurp(.23), .56 * v, .35); M.add("глоток", e + S.REEL + .015, V.swallow(k), .92 * v, .12); q = 15 + 1.6 * k; J = int(.95 * q)
        for j in range(J + 1): u = j / J; M.add("чешуя", e + S.WAVE + .95 * u, V.flip(u, m, k / 7), (.60 + .30 * np.sin(np.pi * min(1, u * 1.4))) * v * (1 - .35 * u), .22 - .5 * u); m += 1
    t0 = E[-1] + S.WAVE + .10; M.add("свет", t0, V.alight(), 1.10, .0); T = np.sort(np.r_[t0 + 1.30 + np.cumsum(rg.uniform(.10, .26, 11))]); [M.add("огоньки", t, V.wink(rg.uniform(.1, 1)), .62 * (1 - .4 * i / 11), rg.uniform(-.6, .8)) for i, t in enumerate(T) if t < n / FPS - .12]; return M, dict(чешуек=m, свет=round(t0, 2))


def bigger(z):
    """№25: вода перед охотником, «глом», щелчок челюстей, пузыри; взмахи хвоста держат паузы. Чем больше рыба, тем ниже. В конце лампа, рывок и зубы удильщика."""
    import s7_bigger as S
    n = len(z["cnt"]); M = Track(n / FPS, (0.45, 2.00, 0.00)); E = z["eat"]; ride = lambda t: float(np.interp(t, [0, 5, 10, 15, 19.9, 23], [.40, .52, .68, .88, 1.10, 1.10])); beats = 0; last = -1; busy = [(e - .30, e + .75) for e in E]
    for j, e in enumerate(E[:7]):
        q = (j + 1) / 7; v = ride(e); x = .35 * S.DIR[j + 1] * -1; M.add("вода", e - .74, V.rush(q, .76), .46 * v, x); M.add("глом", e - .075, V.glomp(q, j), 1.0 * v, 0); M.add("челюсти", e + S.SHUT - .03, V.bony(q, j), .90 * v, -x * .4); M.add("пузыри", e + .46, V.bubbles(5 + j, q, .50 + .03 * j), .74 * v, .1)
    for f in range(12, n):
        t = f / FPS; k = next((j for j, e in enumerate(E) if t < e - .2), None)
        if k is None: break
        a, b = (math.floor((S.spine(k, u)[2] - 5.6) / math.pi) for u in (t - 1 / FPS, t))
        if a != b and t - last > .30 and not any(p < t < q for p, q in busy): last = t; q = k / 7; M.add("хвост", t - .02, V.fluke(q, f), (.34 + .22 * q) * ride(t), -.3 * S.DIR[k]); beats += 1
    e = float(E[7]); [M.add("лампа", t, V.lantern(s), g, .55) for t, s, g in ((17.32, 1.2, .62), (18.45, .9, .46))]; M.add("рывок", e - .68, V.ambush(), 1.0, .3); M.add("глом", e - .02, V.glomp(1.12, 1), 1.20, .1); M.add("зубы", e + .47, V.guillotine(), 1.25, 0); [M.add("жуёт", e + c + .20, V.gnaw(i), .92 - .10 * i, .1) for i, c in enumerate((1.02, 1.62))]; M.add("пузыри", e + .75, V.bubbles(14, .8, 1.1), .72, 0); M.add("пузыри", e + 2.05, V.bubbles(8, .6, .5), .62, .1)
    M.add("табличка", S.TB - .02, V.signrope(), .92, -.4); M.add("доска", S.T1 - .003, V.signhit(0), .98, -.5); M.add("доска", S.T2 - .003, V.signhit(1), 1.10, -.35); M.add("вода", S.TS - .66, V.rush(.72, .74), .66, .1); M.add("зубы", S.TS - .02, V.guillotine(), 1.20, .05); M.add("пузыри", S.TS + .10, V.bubbles(12, .7, .9), .66, 0); [M.add("жуёт", S.TS + c + .20, V.gnaw(i + 2), .88 - .12 * i, .1) for i, c in enumerate((.66, 1.26))]; return M, dict(взмахов=beats)


def galaxy(z):
    """№28: каждая вспышка новой звезды — стеклянная искра, четверть оборота галактики — дыхание, проход ядер — глубокая волна; волны всё чаще и сильнее, пока два ядра не станут одним."""
    n = len(z["cnt"]); M = Track(n / FPS, (2.15, 2.25, -0.10)); E, C, N = z["nova"], z["core"], z["near"] / FPS; ride = lambda t: float(np.interp(t, [0, 5, 9, 14, 17.6, 22.6], [.34, .52, .52, .80, 1.12, 1.05])); st = np.load(D / "galaxy_stars.npz")["own"]; X = np.load(D / "galaxy_X.npy", mmap_mode="r")
    t, k = E[:, 0] / FPS, E[:, 1].astype(int); q = E[:, 2]; f = front(t, q, np.full(len(t), .13)); [M.add("звезда", float(a), V.newborn(float(b), i), (.40 + .62 * b) * (1.0 if m else .42) * ride(a), float(np.clip(X[min(len(X) - 1, int(a * 30)), j, 0] / 8 / 560, -.85, .85))) for i, (a, j, b, m) in enumerate(zip(t, k, q, f))]
    big = {0: .55, 1: .62, 2: .74, 3: .86, 4: .95}; [M.add("волна", float(a) - .34, V.tide(big.get(i, .5)), (.82, .84, .92, 1.0, 1.06)[i] * ride(a) ** .55, 0) for i, a in enumerate(N[:5])]; M.add("слились", float(N[5]) - .24, V.united(), 1.30, 0); M.add("хвосты", float(N[0]) + .35, V.flung(1.5), .74 * ride(6), -.3); M.add("хвосты", float(N[1]) + .30, V.flung(1.3), .62 * ride(13), .35)
    for i, (a, j) in enumerate(quarters()):
        if min(abs(a - N)) > .55 and a < N[5]: M.add("оборот", a - .40, V.turned(float(np.clip(a / 18, 0, 1)), i), .78 * ride(a) ** .8, float((C[int(a * FPS), j, 0] - 1330) / 420))
    for i, a in enumerate(np.arange(float(N[5]) + 1.25, n / FPS - .5, .98)): M.add("оборот", a - .40, V.turned(1.0, i), .95, 0)
    return M, dict(вспышек=len(E))


def spring(z):
    """№29: каждая вещь падает своим материалом, пружины «боинг» на дне каждой качки. Потом тишина, крылышки, два крошечных «тк» — и всё рушится."""
    import s7_spring as S
    n = len(z["cnt"]); M = Track(n / FPS, (1.00, 1.35, -0.80)); land, fail = z["land"], z["fail"]; c = z["comp"][:, 1] - (S.FY - S.FREE); v = np.gradient(c); ride = lambda t: float(np.interp(t, [0, 4, 8, 13.4, 18], [.50, .62, .78, 1.02, .90])); ups = 0
    for a, voice, g in zip(land, (V.plap, V.iron, V.jangle, V.stomp, V.homefall, V.bronze), (.95, 1.02, 1.0, 1.05, 1.05, 1.15)): M.add("удар", float(a) - .004, voice(), g * ride(a), -.1)
    for f in np.flatnonzero((v[:-1] > 0) & (v[1:] <= 0)):
        t = f / FPS; amp = float(c[f] - c[max(0, f - 40):f + 1].min())
        if t < fail.min() and amp > 3.0: q = float(np.clip(c[f] / 195, 0, 1)); M.add("пружина", t - .05, V.boingy(q, 1.0), min(1.0, .30 + amp / 90) * .92 * ride(t), (.35, -.35)[ups % 2]); ups += 1
    [M.add("витки", float(land[5]) + .02 + .021 * i, V.shutcoil(i), .62, .5 * (-1) ** i) for i in range(9)]; [M.add("слон", float(t) + .06, V.toot(q), .52, .3) for t, q in ((land[4], 0), (land[5], .6))]
    [M.add("стонет", t, V.groan(i), g, .4 * (-1) ** i) for i, (t, g) in enumerate(((14.30, .62), (15.12, .54), (16.02, .46), (16.95, .38)))]; [M.add("крылья", t, V.ladywings(.62, 70 + 5 * (i % 3)), .34 + .03 * i, x) for i, (t, x) in enumerate(zip(np.arange(14.55, 17.9, .72), (.9, .6, .35, .1, -.1)))]; M.add("лапки", S.LAND, V.sixlegs(), .85, -.1)
    for k, j in enumerate((2, 1, 0)):
        M.add("лопнула", float(fail[j]) - .004, V.snapped(k), (1.25, 1.10, .95)[k], (.4, .1, -.4)[k])
    h = z["hits"]; H = [(float(a), int(i), float(w), float(x)) for a, i, j, w, x, y in h if a > fail.min() and w > 110]
    for a, i, w, x in H: g = min(1.25, .45 + w / 1500); M.add("крах", a - .004, {1: V.iron, 3: V.iron, 4: V.jangle, 5: V.stomp, 6: V.homefall, 7: lambda: V.bronze(.8, .5)}.get(i, V.stomp)(), g, float(np.clip((x - 1330) / 600, -.8, .8)))
    M.add("слон", 20.80, V.toot(.3, .55), .74, .2); [M.add("скачет", t, V.coilhop(i), g, x) for i, (t, g, x) in enumerate(S.hops())]; [M.add("крылья", t, V.ladywings(.60, 72), .36, -.1) for t in (19.30, 21.98 - .62)]; return M, dict(качек=ups, ударов=len(H))


def ants(z):
    """№30: тишина и скрип ветки на краю каждого маха, щелчки челюстей мимо, «клац!» — и по мосту горохом бегут остальные, каждый защёлкивается выше прежнего. Лягушка сглатывает."""
    import s7_ants as S
    n = len(z["cnt"]); M = Track(n / FPS, (1.30, 1.05, .10)); f0 = int(z["f0"]); J = f0 / FPS; N = z["num"]; X = z["X"]; sw = 0
    for k, ax in enumerate((S.XL, S.XR)):                                           # махи: внизу — верёвка пролетела, на краю — скрип
        tip = np.array([X[i, k, N[i, k]] for i in range(f0)]).astype(float); L = N[:f0, k] * S.S0; a = np.arctan2(tip[:, 0] - ax, tip[:, 1] - S.YT); v = np.gradient(a); x = -.55 if k == 0 else .55
        for f in np.flatnonzero((v[:-1] * v[1:] <= 0) & (np.abs(a[1:]) > .30)):
            g = min(1.0, abs(a[f]) * 1.1); M.add("скрип", max(0.0, f / FPS - .16), V.barkcreak(sw % 5, .22 * k + .12 * g, .17 + .07 * g), (.10 + .22 * g), x); sw += 1
        for f in np.flatnonzero(a[:-1] * a[1:] < 0): q = min(1.0, abs(v[f]) * FPS / 3.2); f > 40 and M.add("мах", max(0.0, f / FPS - .13), V.chainwhoom(q), .10 + .26 * q, x)
        for i in range(S.A[k] + 1, N[-1, k] + 1): t = float(np.argmax(N[:, k] >= i)) / FPS; M.add("вцепился", t, V.linkup(.10 + .045 * i, i), .40, x); [M.add("лапки", max(0.0, t - .62 + .062 * j), V.tinyfoot(i + j), .09 + .015 * (j % 3), x * (1.1 - .05 * j)) for j in range(9)]
    for j, (f, d) in enumerate([(q[0], q[1]) for q in z["miss"] if q[1] < 130]): M.add("мимо", float(f) / FPS - .03, V.jawclick(j), .70 if d < 60 else .40, .1 * (-1) ** j)
    M.add("поймали", J - .004, V.clasp(), 1.62, .05); [M.add("скрип", J + t, V.barkcreak(i, .1, .34), g, x) for i, (t, g, x) in enumerate(((.42, .50, -.5), (.86, .42, .5), (1.35, .34, -.4)))]
    T, U, Y, D, T0 = S.arrive(J); o = np.argsort(T); x = lambda u: (np.asarray(u) - .5) * 1.1
    for r, k in enumerate(o): q = r / len(o); M.add("вцепился", float(T[k]), V.linkup(.12 + .88 * q, r), .62 + .50 * q, float(x(U[k])))
    st = np.concatenate([np.arange(T0[k] - .35, T[k], .062) for k in range(len(T))]); w = np.concatenate([np.full(len(np.arange(T0[k] - .35, T[k], .062)), k) for k in range(len(T))]); feet = [V.tinyfoot(i) for i in range(30)]; M.swarm("топот", st + rg.uniform(0, .03, len(st)), rg.integers(0, 30, len(st)), .115 * rg.uniform(.5, 1, len(st)), np.where(D[w] == 0, -1, 1) * (.75 - .5 * np.clip((st - T0[w]) / 1.0, 0, 1)), feet)
    stop = S.GO + (1806 - 874.5) / S.CARRY; px = lambda t: float(np.clip((S.pizza_x(t) - 1330) / 620, -.8, .8))
    s2 = np.arange(S.GO, stop, .088); M.swarm("несут", s2 + rg.uniform(0, .02, len(s2)), rg.integers(0, 30, len(s2)), .30 * rg.uniform(.6, 1, len(s2)), [px(t) for t in s2], feet)
    Z = z["Z"]; sag = Z[:, :, 1].max(1)
    for i, t in enumerate(np.arange(16.45, stop - .4, .62)): u = 1 - abs(S.pizza_x(t) - 1335) / 400; M.add("гнётся", float(t), V.barkcreak(i, .30 + .42 * max(0, u), .40), .46 + .60 * max(0.0, u), px(t))
    on = [t for t in np.arange(S.GO, stop, 1 / FPS) if 1 - abs(S.pizza_x(t) - S.CXF) / 210 > .18]; M.add("лягушка", on[0] - .03, V.froggulp(0), 1.05, .05); M.add("лягушка", on[-1], V.froggulp(1), 1.0, .05); [M.add("лягушка", t, V.ribbit(0), g, .05) for t, g in ((4.62, .34), (10.55, .40))]
    M.add("пицца", stop - .01, V.slicedown(), 1.62, -.6); M.add("лягушка", stop + .46, V.ribbit(1), 1.15, .05); return M, dict(махов=sw, муравьёв=len(T), шагов=len(st))


def quarters():
    """Когда каждая галактика проворачивается на четверть: по положению звёзд внутри, а не на глаз → [(секунда, какая)]."""
    X = np.load(D / "galaxy_X.npy", mmap_mode="r"); own = np.load(D / "galaxy_stars.npz")["own"]; C = np.load(D / "s28.npz")["core"]; g = np.random.default_rng(1); O = []
    for j in (0, 1):
        k = g.choice(np.where(own == j)[0], 6000, replace=False); a = []
        for f in range(len(X)): P = np.asarray(X[f][k]) / 8.0 + (1330, 540) - C[f * 2, j]; r2 = (P ** 2).sum(1); P, r2 = P[(r2 > 36) & (r2 < (95, 74)[j] ** 2)], r2[(r2 > 36) & (r2 < (95, 74)[j] ** 2)]; a.append(.5 * math.atan2(np.mean(2 * P[:, 0] * P[:, 1] / r2), np.mean((P[:, 0] ** 2 - P[:, 1] ** 2) / r2)))
        t = np.unwrap(np.array(a) * 2) / 2; O += [((i + 1) / 30, j) for i in np.flatnonzero(np.diff(np.floor(t / (math.pi / 2))) != 0)]
    o = []
    for a, j in sorted(O):
        if a > .5 and (not o or a - o[-1][0] > .40): o.append((float(a), j))
    return o


scree = [V.rubble(k) for k in range(4) for _ in range(20)]
cool = [V.cooled() for _ in range(40)]
glass = [V.glassy(a, .9) for a in range(8) for _ in range(12)]
blooms = [V.bloom(4) for _ in range(24)]
pops = [V.spark(k) for k in range(3) for _ in range(24)]
embers = [V.ember() for _ in range(40)]
tiles = [V.tile(a, .8) for a in range(10) for _ in range(6)]
sugar = [V.crystal(700, .8) for _ in range(40)]
pongs = [V.pong(360 * 2 ** (.17 * a), .9) for a in range(5) for _ in range(16)]
toys = [V.maple(690 * 2 ** (-.09 * a), .8, i) for a in range(6) for i in range(24)] + [V.topple(600, .6) for _ in range(24)]
crumbs = [V.live("crk", V.CRISP[i % 18], -4 + 3 * (i // 18), .040, 130, 5200) for i in range(54)]
dews = [V.dewy(k % 6 / 5, k, .8) for k in range(48)]
taps = [V.candy(262 * 2 ** (a * .20), .9, .05 + .035 * a) for a in range(8) for _ in range(20)] + [V.lip(176 * 2 ** (a * .20), .9, .06 + .03 * a) for a in range(8) for _ in range(20)]
def poly(z):
    """№31: удар в стекло — у каждой комнаты свой голос, ниже и ниже; трещина; стена сыплется струёй сахара и ложится с мягким «пуф». Пока песок по-настоящему течёт, слышно, как он течёт: сила — по скорости зёрен в кадре, сторона — где течёт. Затих песок — тишина."""
    n = len(z["cnt"]); M = Track(n / FPS, (.34, .16, .25)); H, Q, F, done = z["hit"], z["brk"], z["flow"], float(z["done"]); px = lambda x: float(np.clip((x - 1317) / 490, -1, 1)); ride = lambda t: float(np.interp(t, [0, 3, 7, 11, done], [.50, .56, .70, .84, 1.0])); K = np.repeat(np.arange(8), np.arange(3, 11)); T = H[:, 0]; f = front(T, H[:, 3], .075)
    for j, (h, m) in enumerate(zip(H, f)):
        if h[0] > done + .02: continue
        if h[4] >= 0: k = int(K[int(h[4])]); M.add("стекло", float(h[0]) - .002, V.pane(k, min(1.0, h[3] / 900)), (.80 if m else .3) * ride(h[0]), px(h[1])); M.add("трещина", float(h[0]) + .012, V.crackled(min(1.0, h[3] / 900), j), .40 * ride(h[0]), px(h[1]))
        else: M.add("круг", float(h[0]) - .002, V.pane(8.6, .35), (.46 if m else .16) * ride(h[0]), px(h[1]))
    for j, (t, x, y, k, _, m) in enumerate(Q): M.add("осыпь", float(t), V.crumbled(float(m), j), (.34 + .0024 * m) * ride(t), px(x)); M.add("легла", float(t) + .20 + .0010 * m, V.heapdown(float(m), j), (.46 + .0022 * m) * ride(t), px(x))
    w = np.convolve(F[:, 1], np.ones(7) / 7, "same"); w = np.sqrt(np.clip(w / np.percentile(w, 97), 0, 1.15)); w = np.where(w < .10, 0, w); a = np.resize(V._sugar(-13.0, 150, 3000, 3), int(n / FPS * SR)); b = np.resize(V._sugar(-12.0, 150, 3000, 8), len(a)); tt = np.arange(len(a)) / SR; g = np.interp(tt, np.arange(n) / FPS, w * np.array([ride(i / FPS) for i in range(n)])); x = np.interp(tt, np.arange(n) / FPS, np.clip((np.convolve(np.pad(F[:, 2], 15, mode="edge"), np.ones(31) / 31, "valid") - 1317) / 490, -.8, .8)); o = M.bus.setdefault("течёт", np.zeros((M.n, 2))); o[:len(a), 0] += a * g * .33 * np.sqrt(1 - x); o[:len(a), 1] += b * g * .33 * np.sqrt(1 + x)
    P = z["P"]; off = np.r_[0, np.cumsum(z["m"].astype(int))]; y0 = np.array([P[off[i], 1] for i in range(int(done * FPS), n)]); v = np.diff(y0); i = int(np.argmin(v[int(np.argmax(v)):int(np.argmax(v)) + 30]) + np.argmax(v)); M.add("упал", done + i / FPS - .03, V.buried(), 1.10, px(P[off[int(done * FPS) + i], 0])); return M, dict(ударов=len(H), стен=len(Q), упал=round(done + i / FPS, 2))


def lines(z):
    """№32: каждый обмен — зуб гребёнки, высота по месту линии: полёт вправо — «вжик» вверх, влево — вниз. Чем меньше неверных линий, тем реже зубья. Собралось — по радуге пробегает свет и звенят все двести."""
    n = len(z["cnt"]); M = Track(n / FPS, (.50, .55, -.10)); E, B, T0, done = z["ev"], z["bo"], z["T0"], float(z["done"]); u = E[:, 1] / 199; K = np.clip(u * 24, 0, 23).astype(int) * 4 + rg.integers(0, 4, len(E)); top = np.interp(np.arange(n) / FPS, [0, 3, 7, 11, 15, done], [.15, .18, .27, .40, .58, .68]); M.swarm("гребёнка", E[:, 0], K, crowd(E[:, 0], .26 * rg.uniform(.75, 1, len(E)), top, n), (u - .5) * 1.5, teeth)
    g = np.where(B[:, 0] < done, 1.0, .55); f = front(B[:, 0], g, .10); [M.add("рамка", float(b[0]) - .002, V.frame_tap(float((b[1] - 802) / 1000), 1.0), (.50 if m else .14) * float(np.interp(b[0], [0, 4, 9, 14], [.72, .74, .72, .66])) * float(q), float((b[1] - 1302) / 560)) for b, m, q in zip(B, f, g)]
    for k, t in enumerate(sorted(set(T0[1:]))): m = int((T0 == t).sum()); [M.add("ещё шар", float(t) + .021 * j, V.twin_ball(k + .25 * j), .62 * min(1, 2.2 / (j + 1)), .5 * math.sin(j * 2.4 + k)) for j in range(min(m, 6))]
    M.add("радуга", done + .06, V.rainbow_run(), .95); return M, dict(обменов=len(E), ударов=len(B))


teeth = [V.comb_tooth((a + .5) / 24, .7 + .1 * i, a * 4 + i) for a in range(24) for i in range(4)]
rattle = [V.traybead(k, j) for k in range(3) for j in range(18)]
road = [V.roadtock(k, j) for k in range(3) for j in range(14)]
dunes = [V.sandgrain(j) for j in range(52)]
gems = [V.bauble(k, .9, j) for k in range(4) for j in range(16)]
strands = [V.strung((a + .5) / 24, .72 + .08 * i, a * 4 + i) for a in range(24) for i in range(4)]
smalls = [V.clap4(2.0 ** -k, .8, 7 * k + j) for k in range(2, 6) for j in range(14)]
pivots = [V.hinge(j / 23, j) for j in range(24)]
hammers = [V.nodule((a + .5) / 16, a * 3 + i) for a in range(16) for i in range(3)]


def wheels(z):
    """№33: на волнах каждое колесо шагает своим деревянным «ток» — квадрат реже и ниже, шестиугольник чаще и выше, вместе выходит ровный перестук. Дорога стала плоской — колесо валится на грань тяжёлой доской, шары гремят и сыплются на дорогу. Вернулись волны — снова мягкий перестук."""
    n = len(z["cnt"]); M = Track(n / FPS, (.42, .30, -.20)); T, H = z["tick"], z["hit"]; seen = {}
    for t, x, y, l, fl, v in T: seen.setdefault((round(float(t), 3), int(l)), []).append((x, fl, v))
    for j, ((t, l), q) in enumerate(sorted(seen.items())):
        x = float(np.mean([a[0] for a in q])); w = float(pan(x)) * .5 + (l - 1) * .38; fl = q[0][1]; v = min(1.0, max(a[2] for a in q) / 430)
        if fl: M.add("доска", t - .002, V.plankslap(l, .8 + .4 * v, j), (.62, .56, .50)[l] * (.72 + .45 * v), w)
        else: M.add("шаг", t - .002, V.woodstep(l, .7 + .5 * v), (.58, .52, .46)[l] * (.70 + .45 * v), w)
    a = H[H[:, 5] == 0]; g = np.minimum(1.2, a[:, 3] / 420) ** .9; top = np.full(n, .46); M.swarm("шары в тележке", a[:, 0] + rg.uniform(0, 1 / FPS, len(a)), a[:, 4].astype(int) * 18 + rg.integers(0, 18, len(a)), crowd(a[:, 0], .40 * g, top, n), pan(a[:, 1]) * .9 + (a[:, 4] - 1) * .2, rattle)
    b = H[H[:, 5] == 1]; g = np.minimum(1.2, b[:, 3] / 500) ** .8; f = front(b[:, 0], g, .05); M.swarm("на дорогу", b[:, 0], b[:, 4].astype(int) * 14 + rg.integers(0, 14, len(b)), np.where(f, .62, .22) * g, pan(b[:, 1]), road); return M, dict(шагов=len(seen), плашмя=sum(1 for q in seen.values() if q[0][1]), упало=len(b))


def plate(z):
    """№34: пластина поёт ту самую высоту, что на экране: 140 Гц … 2 044 Гц. Между нотами песок вскипает и шуршит, нашёл новый узор — лёг, и пластина звучит полнее. Песок слышно ровно столько, сколько его летит."""
    import s7_plate as S
    n = len(z["cnt"]); M = Track(n / FPS, (.18, .10, .30)); L = int(n / FPS * SR); tt = np.arange(L) / SR; fr = np.arange(0, n / FPS + .01, .005); F = np.interp(tt, fr, [S.tone(float(t)) for t in fr]); mv = np.convolve(np.pad(z["move"].astype(float), 3, mode="edge"), np.ones(7) / 7, "valid"); mv = np.sqrt(np.clip(mv / np.percentile(mv, 98), 0, 1.1)); A = []
    for t in fr:
        k = min(S.K - 1, max(0, int((t - S.START) / S.STEP))); u = t - S.beg(k); up = .20 + .80 * S.ease((u - S.GLIDE * .6) / .75); A.append(up * (.15 + .092 * k) * (1 - .15 * S.ease((u - 1.35) / .45)) if t > S.START else .06)
    A = np.interp(tt, fr, A); o = M.bus.setdefault("поёт", np.zeros((M.n, 2))); s, a, b = [V.singing(F, A, d) for d in (0.0, -.0011, .0011)]; o[:L, 0] += .30 * (.88 * s + .24 * a); o[:L, 1] += .30 * (.88 * s + .24 * b); g = np.interp(tt, np.arange(n) / FPS, mv); q = M.bus.setdefault("песок", np.zeros((M.n, 2)))
    e = [np.resize(V.desert(-9, 170, 2800, u), L) for u in (.13, .53, .83)]; w = np.interp(tt, [0, 8, 19], [.46, .80, 1.25])
    for c in (0, 1): q[:L, c] += (.80 * e[0] + .42 * e[1 + c]) * g ** 1.25 * .50 * w
    J = np.repeat(np.arange(n), np.maximum(0, np.round(mv ** 2 * 5)).astype(int)); T = J / FPS + rg.uniform(0, 1 / FPS, len(J)); M.swarm("песчинки", T, rg.integers(0, 52, len(T)), .13 * mv[J] * rg.uniform(.4, 1, len(T)), rg.uniform(-.9, .9, len(T)), dunes); [M.add("узор лёг", S.beg(k) + S.GLIDE + .22, V.locked(float(S.HZ[k])), .36 + .105 * k, .25 * math.sin(k * 2.1)) for k in range(S.K)]; return M, dict(нот=S.K, песчинок=len(T))


def kaleido(z):
    """№35: стёклышки стучат о зеркала картонной трубы, крупные ниже, мелкие звонче; отражение отвечает тише с другой стороны. Каждый новый шар вылетает из середины со своим «плип». Потом отражения гаснут по одному, и остаётся один настоящий кусочек."""
    n = len(z["cnt"]); M = Track(n / FPS, (.46, .50, -.05)); H = z["hit"]; H = H[H[:, 0] > .02]; k = np.searchsorted([7.5, 10, 13], H[:, 4]); k = 3 - k; g = np.minimum(1.0, H[:, 3] / 900) ** .62; f = front(H[:, 0], g, .055); K = k * 16 + rg.integers(0, 16, len(H)); G = np.where(f, .60, .22) * g * np.interp(H[:, 0], [0, 3, 8, 13, 16], [.46, .52, .78, 1.0, 1.05]); x = H[:, 1] / 480; m = np.interp(H[:, 0], [0, 14, 16.6], [1, 1, 0]); M.swarm("стёклышки", H[:, 0], K, G, x, gems); M.swarm("отражение", H[:, 0] + .019, K, G * .42 * m, -x, gems)
    B = np.sort(z["born"][z["born"] > .02]); [M.add("новый", float(t) - .002, V.petal(j / max(1, len(B) - 1)), .30 + .30 * j / len(B), .55 * math.sin(j * 2.4)) for j, t in enumerate(B)]; Z = z["gone"]; [M.add("погасло", float(t) - .004, V.mirror_off(j), .62 + .045 * j, .8 * math.sin(math.radians(30 * (j + 1)))) for j, t in enumerate(Z)]; M.add("настоящий", float(Z[-1]) + .10, V.onlyone(), .95); return M, dict(ударов=len(H), новых=len(B), погасло=len(Z))


def thread(z):
    """№36: нитка натягивается от гвоздя к гвоздю — каждая прямая звенит щипком, длинная ниже, короткая выше. Сначала слышно каждую, потом тысячи сливаются в мурчащий перебор. Готово — в глазницы вкатываются стеклянные глаза, и лев тихо урчит."""
    import s7_thread as S
    n = len(z["cnt"]); M = Track(n / FPS, (.34, .42, .05)); P, T = z["path"], z["t1"]; A, B = S.NAIL[P[:, 0]], S.NAIL[P[:, 1]]; u = np.clip(np.hypot(*(B - A).T) / (2 * S.RI), .02, .999); K = (u * 24).astype(int) * 4 + rg.integers(0, 4, len(T)); done = float(T[-1]); g = rg.uniform(.72, 1, len(T)); f = front(T, g, .062); top = np.interp(np.arange(n) / FPS, [0, 4, 8, 12, done], [.24, .25, .32, .50, .82]); G = crowd(T, np.where(f, .50, .20) * g * np.interp(T, [0, 4, 9, done], [.50, .56, .80, 1.1]), top, n); M.swarm("струны", T, K, G, (B[:, 0] - S.CX) / S.RI * .85, strands); M.add("последняя", done, V.strung(.93, 1.2, 1), .95, .1)
    for i, d in enumerate((.66, .94)): M.add("катится", done + d - .56, V.eyeroll(.56, i), .60, (-.35, .35)[i]); M.add("глаз", done + d - .004, V.socket(i), .92, (-.35, .35)[i])
    M.add("моргнул", done + 1.25, V.blinked(), .42); M.add("урчит", done + 1.42, V.purring(1.25), .62); return M, dict(прямых=len(T), конец=round(done, 2))


def folds(z):
    """№37: куски раскрываются с шелестом, и четыре плитки смыкаются «кл-клак» — один большой низко, 1,024 маленьких рассыпным каскадом от середины к краям. Разрез — три быстрых надреза. В конце блик проходит по ровному квадрату."""
    n = len(z["cnt"]); M = Track(n / FPS, (.40, .42, .10)); C = z["close"]; k = C[:, 3].astype(int); sz = np.array([400, 262, 150, 82, 43, 22])
    for i in range(6):
        a, b, c = float(z["beg"][i]), float(z["fold"][i]), float(z["back"][i]); q = i / 5
        if i: M.add("разрез", a - .01, V.cutin4(i), .56, 0)
        M.add("летят", a + .06, V.pieces(q, b - a - .10, i), .34 + .10 * q); m = int(np.interp(i, [0, 1, 2, 5], [3, 9, 20, 60])); T = np.sort(rg.uniform(a + .04, a + .58 * (b - a), m)); M.swarm("петли", T, np.clip((q * 20 + rg.integers(-3, 4, m)), 0, 23).astype(int), rg.uniform(.16, .36, m), rg.uniform(-.7, .7, m), pivots)
        if i < 5: M.add("раскрылись", c + .02, V.pieces(q, .62, i + 7), .26 + .06 * q); m = int(np.interp(i, [0, 1, 2, 4], [3, 8, 16, 34])); M.swarm("петли", np.sort(rg.uniform(c, c + .5, m)), np.clip((q * 20 + rg.integers(-3, 4, m)), 0, 23).astype(int), rg.uniform(.14, .30, m), rg.uniform(-.7, .7, m), pivots)
    [M.add("сомкнулись", float(t) - .002 + .012 * j * (kk == 1), V.clap4(sz[int(kk)] / 400, 1.0, j), (1.0, .66)[int(kk)], float(pan(x))) for j, (t, x, y, kk) in enumerate(C[k < 2])]; c = C[k >= 2]; q = k[k >= 2] - 2; g = np.array([.42, .30, .20, .15])[q] * rg.uniform(.75, 1, len(c)); T = c[:, 0] + rg.uniform(0, 1 / FPS, len(c)); f = front(T, g, .040); top = np.interp(np.arange(n) / FPS, [0, 8, 12, 16], [.62, .56, .60, .74]); M.swarm("каскад", T, q * 14 + rg.integers(0, 14, len(c)), crowd(T, np.where(f, 1.25, .7) * g, top, n), pan(c[:, 1]), smalls); e = float(z["fold"][5]); M.add("ровный", e + .02, V.clap4(1.0, 1.1, 5), .85); M.add("блик", e + .22, V.glazed(), .50); M.add("блик", e + 1.45, V.glazed(), .32); return M, dict(сомкнулись=len(C))


def times(z):
    """№38: 360 шаров летят по прямым через весь круг — каждый задевает войлочным молоточком середину, поэтому перелёт переливается. Все нитки натянулись разом — глубокий мягкий аккорд, у каждого числа свой. Блик обегает круг с еле слышным «тц». В конце листья клевера."""
    import s7_times as S
    n = len(z["cnt"]); M = Track(n / FPS, (.30, .36, .12)); E = []
    for k in range(S.K):
        a = S.HOME if k == 0 else S.spot(S.I_ * S.MUL[k - 1] % S.N); b = S.spot(S.I_ * S.MUL[k] % S.N); u = np.linspace(0, 1, 240); e = np.array([S.ease(v) for v in u])
        for ax, c in ((0, S.CX), (1, S.CY)):
            d = b[:, ax] - a[:, ax]; ok = np.abs(d) > 40; q = np.where(ok, (c - a[:, ax]) / np.where(ok, d, 1), -1); i = np.where(ok & (q > .03) & (q < .97))[0]; p = a[i] + (b[i] - a[i]) * q[i, None]; E += [(S.BEG[k] + S.FLY[k] * float(np.interp(v, e, u)), x, y, k) for v, (x, y) in zip(q[i], p)]
    E = np.array(E); E = E[np.argsort(E[:, 0])]; near = 1 - np.clip(np.hypot(E[:, 1] - S.CX, E[:, 2] - S.CY) / S.RI, .001, .999); g = rg.uniform(.6, 1, len(E)); f = front(E[:, 0], g, .034); top = np.interp(np.arange(n) / FPS, [0, 6, 12, 17.3, 19], [.24, .34, .52, .76, .6]); M.swarm("перелёт", E[:, 0], (near * 16).astype(int) * 3 + rg.integers(0, 3, len(E)), crowd(E[:, 0], np.where(f, .44, .17) * g * np.interp(E[:, 0], [0, 6, 12, 17], [.50, .66, .88, 1.1]), top, n), (E[:, 1] - S.CX) / S.RI * .9, hammers)
    for k in range(S.K): t = float(z["land"][k]); M.add("натянулись", t - .010, V.tautened(k), .40 + .058 * k, .3 * math.sin(k * 1.9)); w = np.arange(t + .10, t + S.STAY[k] - .04, .062); [M.add("блик", float(v), V.glintick(((.55 * v) % 1)), .15 + .012 * k, -math.sin(2 * math.pi * ((.55 * v) % 1)) * .8) for v in w]
    t = float(z["land"][-1]); [M.add("клевер", t + .16 + .19 * j, V.cloverleaf(j), .40, (-.5, .5, 0)[j]) for j in range(3)]; return M, dict(пролётов=len(E), узоров=S.K)


sticks = [V.stick(k, j) for k in range(6) for j in range(14)]; china = [V.porcelain(k, j) for k in range(6) for j in range(12)]; beads_ = [V.mingled(k, j) for k in range(6) for j in range(12)]; gilt = [V.gilded(k, j) for k in range(6) for j in range(12)]


def accrete(z):
    """№39: каждое слипание — каменное «ток», чем больше кусок, тем ниже; большие комья падают с тяжёлым «бумм». Потом один шар — глубокий удар, и свет бежит по камням фарфоровым дождём: моря ниже, горы выше."""
    import s7_accrete as S
    n = len(z["cnt"]); M = Track(n / FPS, (.55, .40, -.20)); J = S.joins(); sc = S.Scene(); t, k, x = J[:, 0] + rg.uniform(0, 1 / FPS, len(J)), J[:, 1], J[:, 2] / 640; o = np.argsort(t); t, k, x = t[o], k[o], x[o]; ride = lambda q: np.interp(q, [0, 2, 6, 9, 11.8, 15.5], [.62, .66, .86, 1.0, 1.0, 1.0]); big = k >= 40
    c = np.clip(np.log2(np.maximum(k, 1)) * .95, 0, 5).astype(int); g = (.42 + .11 * np.log2(np.maximum(k, 1))) * rg.uniform(.7, 1, len(k)) * ride(t); f = front(t, g, np.interp(t, [0, 1, 3, 6, 9], [.030, .036, .052, .080, .110])) & ~big; e = ~f & ~big; top = np.interp(np.arange(n) / FPS, [0, .8, 2, 4, 8, 11.5, 11.8], [.52, .50, .40, .34, .30, .22, .0]); K = lambda w: c[w] * 14 + rg.integers(0, 14, int(w.sum()))
    M.swarm("слиплись", t[f], K(f), 1.02 * g[f], x[f], sticks); M.swarm("слиплись", t[e], K(e), crowd(t[e], .30 * g[e], top, n), x[e], sticks); w = np.flatnonzero(big); q = np.clip(np.log2(k[w] / 40) / 5.5, 0, 1); h = front(t[w], q, np.interp(t[w], [0, 5, 9], [.16, .22, .34])); [M.add("комья", float(t[i]) - .004, V.clod(float(a), j), (.60 + .58 * float(a) if b else .16) * float(ride(t[i])), float(np.clip(x[i], -.8, .8))) for j, (i, a, b) in enumerate(zip(w, q, h))]
    one = float((np.where(z["cnt"] > 1)[0][-1] + 1) / FPS); M.add("один шар", one - .01, V.rounded(), 1.22, 0); on, xx, kk = sc.lit(); a = rg.uniform(.45, 1, len(on)); f = front(on, a, .034); top = np.interp(np.arange(n) / FPS, [S.TW, S.TW + .5, S.TF - .7, S.TF, S.TF + .2], [.10, .40, .56, .42, 0]); K = kk * 12 + rg.integers(0, 12, len(kk)); M.swarm("свет по камням", on[f], K[f], .62 * a[f], xx[f], china); M.swarm("свет по камням", on[~f], K[~f], crowd(on[~f], .20 * a[~f], top, n), xx[~f], china); M.add("полная Луна", S.TF - .30, V.fullmoon(), 2.10, 0)
    return M, dict(слипаний=len(t), комьев=int(big.sum()), слышно=int(h.sum()), один_шар=round(one, 2), лунных=len(on))


def crash(z):
    """№40: рукава дышат, проход середин — волна, звёзды чужой галактики пролетают насквозь бусинками; у каждой потерянной звезды свой стеклянный звон; слияние — глубокий удар, и по звёздам бежит золотой перезвон."""
    import s7_crash as S
    n = len(z["cnt"]); M = Track(n / FPS, (.75, .70, -.20)); X = np.load(D / "crash_X.npy", mmap_mode="r"); C = z["core"] - (1330, 540); own = z["own"].astype(int); near = z["near"] / FPS; ride = lambda t: np.interp(t, [0, 2.6, 3.3, 5.0, 7.5, 9.6, 10.3, 11.4, 12.7, 14.6, 17.8], [.95, .95, 1.08, .78, .50, .48, .90, .62, 1.30, 1.0, .75]); px = lambda i, f: np.clip(X[f, i, 0] / 8 / 560, -.9, .9)
    for t, j, k in S.swings(z, X):
        if min(abs(t - near)) > .40 and t < near[3]: M.add("рукав", max(0.0, t - .42), V.breeze(float(np.clip(t / 12, 0, 1)), j), (1.10, .90)[j] * float(ride(t)), float(np.clip(C[int(t * FPS), j, 0] / 420, -.8, .8)))
    [M.add("волна", max(0.0, float(t) - .34), V.tide(q), g, 0) for t, q, g in zip(near[:3], (.70, .80, .90), (1.30, 1.16, 1.10))]; M.add("рукава сорвало", float(near[0]) + .30, V.flung(1.7), .62, -.3); M.add("слились", S.GOLD - .32, V.merger(), 1.55, 0)
    T, I = S.mingle(z, X); g = rg.uniform(.4, 1, len(T)); f = front(T, g, .060); top = np.interp(np.arange(n) / FPS, [0, 2.0, 3.2, 5, 8, 10.2, 12.6, 13.2], [.30, .30, .30, .15, .07, .20, .20, .05]); K = rg.integers(0, 72, len(T)); u = np.array([px(i, int(t * FPS)) for t, i in zip(T, I)]); M.swarm("насквозь", T[f], K[f], .34 * g[f] * ride(T[f]), u[f], beads_); M.swarm("насквозь", T[~f], K[~f], crowd(T[~f], .16 * g[~f], top, n), u[~f], beads_)
    i = np.flatnonzero(z["out"] >= 0); fr = z["out"][i].astype(int); t = fr / FPS + rg.uniform(0, 1 / FPS, len(i)); v = np.hypot(*(X[np.minimum(fr + 3, n - 1), i].astype(float) - X[np.maximum(fr - 3, 0), i]).T) / 8 / 6 * FPS; q = np.argsort(np.argsort(v)) / len(v); g = .45 + .55 * q; f = front(t, g, np.interp(t, [3, 5, 9, 12, 14], [.042, .055, .080, .060, .055])); u = np.array([px(a, b) for a, b in zip(i, fr)])
    [M.add("потеряна", float(a), V.lost(float(b), j), (.86 if m else .17) * (.6 + .4 * float(b)) * float(ride(a)), float(c)) for j, (a, b, c, m) in enumerate(zip(t, q, u, f))]
    a, b, c = S.gilding(z, X); g = rg.uniform(.4, 1, len(a)); f = front(a, g, .040); top = np.interp(np.arange(n) / FPS, [S.GOLD, S.GOLD + .5, S.GOLD + 1.6, S.GOLD + 2.6], [.30, .50, .34, .0]); K = c * 12 + rg.integers(0, 12, len(c)); M.swarm("золото", a[f], K[f], .44 * g[f], b[f], gilt); M.swarm("золото", a[~f], K[~f], crowd(a[~f], .17 * g[~f], top, n), b[~f], gilt)
    [M.add("рукав", max(0.0, float(t) - .42), V.breeze(1.0, 0), .66, .3 * (-1) ** j) for j, t in enumerate(np.arange(S.GOLD + 1.9, n / FPS - .5, 1.05))]
    return M, dict(взмахов=len(M.bus.get('рукав', [])) and sum(1 for t, j, k in S.swings(z, X) if t < near[3]), потеряно=len(i), слышно_отдельно=int(f.sum()), насквозь=len(T), золотых=len(a))


NAMES = dict(wheels="s33", plate="s34", kaleido="s35", thread="s36", folds="s37", times="s38", poly="s31", lines="s32", ants="s30", spring="s29", galaxy="s28", bigger="s25", cham="s06", truck="s18", leaf="s22", circles="s23", ship="s08", drip="s13", school="s10", loop="s15", jam="s07", marble="s16", strings="s14", moon="s19", magnets="s12", rails="s17", sparks="s24", hanoi="s20", angler="s01", accrete="s39", crash="s40", grow="s01h", stack="s02", states="s03", pins="s05", sand="s09", drum="s21")

def order():
    """Порядок сцен в готовом ролике (s7_join.py, если он уже есть), иначе по номерам файлов."""
    try: from s7_join import ORDER; return [k for k in ORDER if (D / f"{k}.wav").exists()]
    except ImportError: return ["s01h"] + sorted(v for k, v in NAMES.items() if v not in ("s01", "s01h") and (D / f"{v}.wav").exists())


def twins(near=5.4, far=3.4):
    """Правило №1: звук каждой сцены свой. Голоса не повторяются (по коду), состав звука у соседей отличается не меньше чем на 5,4 дБ (как у лучших роликов), у любых двух — на 3,4."""
    import inspect, re
    from scipy import signal
    from scipy.io import wavfile
    back = {v: k for k, v in NAMES.items()}; K = order(); tool = {"mix", "late", "modes", "hiss", "fade", "glide", "env", "live", "lp", "bend", "warm", "rg", "Q"}; use = {k: set(re.findall(r"\bV\.(\w+)", inspect.getsource(globals()[back[k]]))) - tool for k in K}; ed = np.geomspace(60, 14000, 25); mel = {}; cen = {}; R = []; bad = []
    for k in K: r, a = wavfile.read(D / f"{k}.wav"); a = a.astype(float) / (32768 if a.dtype == np.int16 else 1); f, _, Z = signal.stft(a.mean(1), r, nperseg=1536, noverlap=1296, boundary=None, padded=False); p = (np.abs(Z) ** 2).mean(1); v = np.array([p[(f >= u) & (f < w)].sum() for u, w in zip(ed, ed[1:])]); mel[k] = 10 * np.log10(v / v.sum() + 1e-6); cen[k] = int((p * f).sum() / p.sum())
    for i, a in enumerate(K):
        for j, b in enumerate(K[:i]): d = float(np.sqrt(((mel[a] - mel[b]) ** 2).mean())); same = use[a] & use[b]; R.append((round(d, 1), b, a, i - j == 1)); (d < (near if i - j == 1 else far) or same) and bad.append((b, a, round(d, 1), sorted(same)))
    print("центр, Гц:", cen); print("соседи:", " ".join(f"{b[1:]}–{a[1:]} {d}" for d, b, a, n in R if n)); print("самые похожие:", " ".join(f"{b[1:]}–{a[1:]} {d}" for d, b, a, _ in sorted(R)[:12])); print("барьер «звук не повторяется»:", bad or "пройден"); return bad


if __name__ == "__main__":
    bad = []
    if sys.argv[1] == "twins": sys.exit(bool(twins()))
    for k in sys.argv[1:]:
        z = np.load(D / f"{NAMES[k]}.npz"); z = {q: z[q] for q in z.files}; M, info = globals()[k](z); M.key = NAMES[k]; lu = -15.6; o = M.out(lu)
        while M.red < -4.5 and lu > -19.5: lu -= .5; o = M.out(lu)                      # редкие короткие удары: лучше на пару децибел тише, чем задавить им атаку
        print(info); q = [w for w in look(o, M, k) if w not in ("в начале нет тишины", "звонко")] + full(o, NAMES[k]); d = [(round(i / SR, 1), round(w / SR, 2)) for i, w in runs(np.sqrt(np.convolve((o ** 2).max(1), np.ones(960) / 960, "same")) < .01, .9 * SR)]
        if d: print("пусто дольше 0,9 с:", d); q = q + ["дыра в звуке"]
        bad += q; save(D / f"{NAMES[k]}.wav", o)
    sys.exit(bool(bad))
