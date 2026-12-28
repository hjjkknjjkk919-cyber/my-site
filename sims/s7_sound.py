"""Звук сцен ролика s2d07 «Удильщик»: только события из кадра, без музыки и фона, у каждой сцены свои голоса (s7_voice.py). Формат лучших роликов: сухо, тишина между звуками, низкое тело, к концу громче.
python3 s7_sound.py angler | … → out/s2d07/sNN.wav (замер look, барьеры)"""
import math, sys
import numpy as np
import s7_voice as V
from s3_base import CX, CY, HERE, R
from s3_sound import SR
from s4_sound import Track, look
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
        if len(i): p = b[i].astype(float); r = float(z["r"][f]); k = (np.hypot(p[:, 0] - CX, p[:, 1] - CY) < R - r - 6) & (S.cells(T, float(z["ang"][f]), p, z["pose"][f][:6]) * z["pose"][f][0] > r + 6); i, p = i[k], p[k]; o.append(np.c_[np.full(len(i), f / FPS) + rg.uniform(0, 1 / FPS, len(i)), p, v[i], np.full(len(i), 3), i])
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
    M.add("огонёк", .02, V.bulb(392, 1), .22, float(pan(S.screen(S.LAMP, z["pose"][0][:6])[0])))
    h = contacts(z, S, T); last = np.full(int(z["cnt"].max()), -9.0); j = np.minimum(np.floor(h[:, 0] * FPS).astype(int), n - 1); busy = np.zeros(n + 8, bool)
    for t, *_ in b: busy[int((t - S.TC) * FPS):int((t + S.TH) * FPS) + 2] = True
    mouth = np.concatenate([S.cells(M_, float(z["ang"][f]), h[j == f][:, 1:3], z["pose"][f][:6]) > 0 for f in np.unique(j)]); h = h[~(busy[j] & mouth)]; bt = np.r_[s[:, 0], s[:, 0]]; bi = np.r_[s[:, 4], s[:, 5]].astype(int); o = np.argsort(bt); bt, bi = bt[o], bi[o]; k = 0; ok = np.ones(len(h), bool)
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
    n = len(z["cnt"]); M = Track(n / FPS, (1.0, 1.4, -.18)); rel, ap, lit = z["rel"], z["ap"], z["lit"]; ox = float(pan(930.0))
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
    n = len(z["cnt"]); M = Track(n / FPS, (.55, .35, -.20)); rad, hot, stop = z["rad"], z["hot"], float(z["stop"]); M.add("оседает", .02, V.slump(), .62); up = np.flatnonzero(np.diff(rad) > 0) + 1; T = up / FPS + rg.uniform(0, 1 / FPS, len(up)); k = front(T, np.ones(len(T)), .058)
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


sugar = [V.crystal(700, .8) for _ in range(40)]
pongs = [V.pong(360 * 2 ** (.17 * a), .9) for a in range(5) for _ in range(16)]
toys = [V.maple(690 * 2 ** (-.09 * a), .8, i) for a in range(6) for i in range(24)] + [V.topple(600, .6) for _ in range(24)]
crumbs = [V.live("crk", V.CRISP[i % 18], -4 + 3 * (i // 18), .040, 130, 5200) for i in range(54)]
taps = [V.candy(262 * 2 ** (a * .20), .9, .05 + .035 * a) for a in range(8) for _ in range(20)] + [V.lip(176 * 2 ** (a * .20), .9, .06 + .03 * a) for a in range(8) for _ in range(20)]
NAMES = dict(angler="s01", grow="s01g", stack="s02", states="s03", pins="s05", sand="s09", drum="s21")

def order():
    """Порядок сцен в готовом ролике (s7_join.py, если он уже есть), иначе по номерам файлов."""
    try: from s7_join import ORDER; return [k for k in ORDER if (D / f"{k}.wav").exists()]
    except ImportError: return ["s01g"] + sorted(v for k, v in NAMES.items() if v not in ("s01", "s01g") and (D / f"{v}.wav").exists())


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
        z = np.load(D / f"{NAMES[k]}.npz"); z = {q: z[q] for q in z.files}; M, info = globals()[k](z); lu = -16.0; o = M.out(lu)
        while M.red < -4.5 and lu > -19.5: lu -= .5; o = M.out(lu)                      # редкие короткие удары: лучше на пару децибел тише, чем задавить им атаку
        print(info); q = look(o, M, k); d = [(round(i / SR, 1), round(w / SR, 2)) for i, w in runs(np.sqrt(np.convolve((o ** 2).max(1), np.ones(960) / 960, "same")) < .01, .9 * SR) if i + w < len(o) - SR // 10]
        if d: print("пусто дольше 0,9 с:", d); q = q + ["дыра в звуке"]
        bad += q; save(D / f"{NAMES[k]}.wav", o)
    sys.exit(bool(bad))
