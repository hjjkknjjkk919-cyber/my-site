"""Звук сцен №5–№24 ролика s2d04: только события из кадра, без музыки и фона, у каждой сцены свои голоса (s4_voice2.py). Формат лучших роликов: сухо, тишина между звуками, низкое тело, к концу громче.
python3 s4_sound2.py gear | snake | … → out/s2d04/sNN.wav (замер look, барьер)   |   python3 s4_sound.py twins — не похожи ли сцены друг на друга"""
import math, sys
import numpy as np
import s4_voice2 as V
from s3_base import HERE
from s3_sound import SR, lp
from s4_sound import Track, chosen, look, quiet
from sound_kit import save

FPS = 60; D = HERE / "out" / "s2d04"; rg = np.random.default_rng(52); CX, CY, RI = 1235.0, 540.0, 490.0
pan = lambda x: (np.asarray(x) - CX) / 520
def load(no): z = np.load(D / f"s{no:02d}.npz"); return {k: z[k] for k in z.files}
def hear(h, lo=0.0, hi=1e9, top=900.0): h = h[(h[:, 0] >= lo) & (h[:, 0] < hi)]; return np.c_[h[:, 0], np.minimum(h[:, 3] / top, 1.2), h[:, 1], h[:, 4], h[:, 2]]      # t, сила, x, вид, y


def gear(z):
    """№5: зубья тикают, как катушка (чем больше шестерня, тем ниже), каждый раздавленный шар — ячейка плёнки; в конце шорох и «клунк»."""
    n = len(z["cnt"]); M = Track(n / FPS, (.7, .6)); fit = float(z["fit"]); ph, nu = z["ph"], z["nu"]; T = np.arange(n) / FPS; u = ph * 48 / (2 * np.pi); K = np.arange(math.ceil(u[0]), math.floor(u[int(fit * FPS)]) + 1); t = np.interp(K, u[: int(fit * FPS) + 2], T[: int(fit * FPS) + 2])
    up = lambda q: np.interp(q, [0, 4, 9, 13, 17, fit], [.34, .44, .70, 1.02, 1.18, 1.0]); c = z["crush"]; c = c[np.argsort(c[:, 0])]
    f = 430 * (7 / np.interp(t, T, nu)) ** .60; bank = [V.cog(1120 * (7 / v) ** .45, .9) for v in np.linspace(7, 41, 18) for _ in range(5)]; k = np.clip(np.round((np.interp(t, T, nu) - 7) / 2), 0, 17).astype(int) * 5 + rg.integers(0, 5, len(t)); s = ph[np.minimum(n - 1, (t * FPS).astype(int))]; M.swarm("зубья", t, k, .52 * up(t) * np.where(K % 4 == 0, 1.35, .85), .7 * np.cos(s), bank)
    w = c[:, 0].copy(); m = np.array([((w > q - .25) & (w < q + .25)).sum() for q in w]); last = -9.0
    for i in range(len(w)):
        if m[i] <= 9: w[i] = max(w[i], last + .052)
        else: w[i] += rg.uniform(0, .030)
        last = max(last, w[i])
    F = 300 * 1.7 ** rg.random(len(w)); bank = [V.wrap(262 * 1.7 ** (a / 15), .95) for a in range(16) for _ in range(5)]; M.swarm("плёнка", w, np.clip((np.log(F / 300) / math.log(1.7) * 15).round(), 0, 15).astype(int) * 5 + rg.integers(0, 5, len(w)), 1.30 * np.maximum(m, 1) ** -.42 * up(w) * rg.uniform(.75, 1, len(w)), pan(c[:, 1]) * .8, bank)
    e = hear(z["hits"], .05, fit); e = e[(e[:, 1] > np.interp(e[:, 0], [0, 6, 10, 14], [.10, .24, .5, .8]))]; e = quiet(e, [(a - .01, a + .03) for a in w[:400]]); h = 0
    for q in chosen(e, .060, ()): a, v, x, *_ = e[q]; M.add("шарики", a, V.steelball(min(1, v)), .46 * v * up(a), float(pan(x))); h += 1
    M.add("сходятся", fit + .04, V.slide(), .8); M.add("села", fit + .55, V.klunk(), .92); return M, dict(зубьев=len(t), раздавлено=len(c), ударов=h)


def snake(z):
    """№6: каждая четвёртая бусина тикает янтарём, каждый удар — чётки о ладонь (чем выше на круге, тем выше звук); в конце бусины сыплются дробью всё чаще — и кулак сжался."""
    n = len(z["laid"]); M = Track(n / FPS, (.5, .5)); b, B, NN, done, tb = z["born"], z["B"], int(z["NN"]), float(z["done"]), float(z["tb"]); up = lambda q: np.interp(q, [0, 4, 9, tb, done, done + 1], [.62, .68, .80, .92, 1.25, 1.2]); hi = lambda y: 2 ** (np.clip((1010 - y) / 940, 0, 1) * .75)
    h = z["hits"]; h = h[h[:, 0] < tb]; own = []; last = -9
    for t, x, y, v, k, _ in h:
        if t - last < .045: continue
        last = t; own.append(t); M.add("удары", t, V.beadtok(232 * float(hi(y)) * (1.0 if k == 1 else 1.18), min(1, v / 1300)), (.55 + .55 * min(1, v / 1500)) * float(up(t)), float(pan(x)))
    k = np.arange(0, NN, 4); bank = [V.amber(560 * 2 ** (a / 10), .9) for a in range(11) for _ in range(6)]; q = np.clip(np.round(10 * np.log2(hi(B[k, 1]))), 0, 10).astype(int) * 6 + rg.integers(0, 6, len(k)); M.swarm("нить", b[k], q, .30 * up(b[k]) * rg.uniform(.7, 1, len(k)), pan(B[k, 0]) * .8, bank)
    k = np.arange(NN, len(b), 3); u = (b[k] - tb) / (done - tb); q = np.clip(np.round(10 * np.log2(hi(B[k, 1])) * .4 + 6 * u), 0, 10).astype(int) * 6 + rg.integers(0, 6, len(k)); M.swarm("дробь", b[k], q, (.42 + .34 * u) * up(b[k]) * rg.uniform(.6, 1, len(k)), pan(B[k, 0]) * .8, bank)
    j = np.where(np.hypot(*np.diff(B[NN:], axis=0).T) > 60)[0]; t0 = -9.0      # перескочила в другую пустоту — «ток»
    for a in j:
        t = b[NN + a + 1]
        if t - t0 > .085: t0 = t; M.add("удары", t, V.beadtok(250 * float(hi(B[NN + a + 1, 1])) * (1 + .4 * (t - tb) / (done - tb)), .9), .74 * float(up(t)), float(pan(B[NN + a + 1, 0])))
    M.add("кулак", done + .01, V.handful(), 1.0); return M, dict(ударов=len(own), бусин=len(b), скачков=len(j))


def clear(z):
    """№7: удар о круг — чашка с водой (внизу круга ниже, вверху выше), каждая лопнувшая бусина — капля; сначала ливень, под конец капли по одной."""
    n = len(z["cnt"]); M = Track(n / FPS + .6, (.4, .8)); done = float(z["done"]); up = lambda q: np.interp(q, [0, 2.5, 6, 11, done, done + 1], [.26, .34, .58, .95, 1.34, 1.3]); S = (0, 2, 5, 7, 9, 12, 14); last = -9.0; own = []
    for t, x, y, b, _ in z["hits"]:
        if t > done + .02 or t - last < .055: continue
        last = t; own.append(t); q = int(round(np.clip((1030 - y) / 980, 0, 1) * 6)); M.add("чаши", t, V.bowl(146.8 * 2 ** (S[q] / 12), min(1, b / 1800)), (.40 + .72 * min(1, b / 1900)) * float(up(t)), float(pan(x)))
    k = np.argsort(z["pop"]); t, B = z["pop"][k], z["B"][k]; m = np.array([((t > q - .10) & (t < q + .10)).sum() for q in t]); w = t.copy()
    bank = [V.drip(430 * 2 ** (a / 9), .95) for a in range(12) for _ in range(6)]; keep = rg.random(len(t)) < np.minimum(1, 7 / m); t, B, m, w = t[keep], B[keep], np.minimum(m, 7)[keep], w[keep]; q = np.clip(np.round(9 * (1010 - B[:, 1]) / 940 + rg.normal(0, 1.3, len(t))), 0, 11).astype(int) * 6 + rg.integers(0, 6, len(t)); M.swarm("капли", w + rg.uniform(0, .006, len(t)), q, 1.25 * m ** -.50 * up(t) * rg.uniform(.6, 1, len(t)), pan(B[:, 0]) * .9, bank)
    M.add("чисто", done + .03, V.splashout(), 1.15); return M, dict(ударов=len(own), капель=len(t))


def nest(z):
    """№8: каждый удар — бронзовое «дзень», кольцо меньше — звук выше и чаще, как монета перед тем как лечь; село — «клонк», с каждым слоем ниже; десятое — гонг."""
    n = len(z["cnt"]); M = Track(n / FPS + .4, (.5, .5)); L = z["lock"]; up = lambda q: np.interp(q, [0, 5, 10, 15, L[-1], L[-1] + 1], [.30, .40, .62, .95, 1.30, 1.4]); E = z["ev"]
    for k in range(10):
        e = E[E[:, 5] == k]; rho = 50 + 44 * k + 420; gaps = np.r_[np.nan, e[:-1, 4]]; last = -9.0
        for i, (t, x, y, b, g, _) in enumerate(e):
            if t - last < .038: continue
            last = t; w = 50 + 44 * k + (420 if i == 0 else gaps[i]); v = min(1, b / 1500); M.add("бронза", max(0, t), V.bronze(236 * (640 / w) ** .62, v), (.34 + .70 * v) * float(up(t)), float(pan(x)))
        if k < 9: M.add("клонк", L[k], V.clonk(150 * .945 ** k), .86 * float(up(L[k])))
    M.add("клонк", L[-1], V.gong(), 1.25); return M, dict(ударов=len(E))


def wake(z):
    """№9: проснулся — речная галька щёлкнула о соседнюю; волна ширится — щелчки ниже и гуще, к концу круга россыпь; белый шар о круг — камень потяжелее; лопнул круг — горсть гальки на землю."""
    n = len(z["cnt"]); M = Track(n / FPS + .3, (.35, .3)); done = float(z["done"]); up = lambda q: np.interp(q, [0, 3, 7, 12, done, done + 1], [.42, .50, .70, .98, 1.20, 1.2]); h = z["hits"]; w = h[h[:, 4] == 1]; w = w[np.argsort(w[:, 0])]; T = w[:, 0]; m = np.searchsorted(T, T + .1) - np.searchsorted(T, T - .1); keep = rg.random(len(T)) < np.minimum(1, 6.5 / m); w, T, m = w[keep], T[keep], np.minimum(m, 7)[keep]
    bank = [V.pebble(262 * 2 ** (a / 10), .9) for a in range(15) for _ in range(7)]; q = np.clip(np.round(12 - 9 * (w[:, 2] - 60) / 960 + rg.normal(0, 1.6, len(T))), 0, 14).astype(int) * 7 + rg.integers(0, 7, len(T)); M.swarm("галька", T, q, 1.30 * np.maximum(m, 1) ** -.42 * up(T) * rg.uniform(.55, 1, len(T)), pan(w[:, 1]) * .9, bank); last = -9
    for t, x, y, b, k, _ in h[h[:, 4] == 2]:
        if t - last > .12 and t < done: last = t; M.add("белый", t, V.cobble(min(1, b / 260)), .60 * float(up(t)), float(pan(x)))
    M.add("россыпь", done + .33, V.scree(), 1.05); return M, dict(щелчков=len(T))


def spiral(z):
    """№10: каждая плитка — свой хруст льда (к центру выше, на скорости гуще), встал — «тук», лёд намерзает — хруст бежит вверх, влетел — «вж-ух»; центр — раскололось всё."""
    n = len(z["cnt"]); M = Track(n / FPS + .3, (.25, .2)); R, b, done = z["rounds"], z["brk"], float(z["done"]); up = lambda q: np.interp(q, [0, 3, 8, 14, done, done + 1], [.46, .60, .76, .92, 1.25, 1.2]); last = -9
    for t, k, v, j in b:
        if t - last < .017: continue
        last = t; a = 6.283 * k / 182 * 3.2; M.add("лёд", t, V.icetile(262 * 2 ** (1.05 * k / 182), min(1, .45 + v / 1500)), (.44 + .30 * min(1, v / 1300)) * float(up(t)) * rg.uniform(.75, 1), .7 * math.cos(a) * (1 - k / 230))
    for j in range(4):
        M.add("вход", R[j, 0] + .01, V.whoof(.7 + .12 * j), .46 + .10 * j, .7)
        if j < 3: M.add("встал", R[j, 3], V.icebump(), .85 * float(up(R[j, 3]))); M.add("мороз", R[j, 3] + .16, V.freeze(), .75 * float(up(R[j, 3])))
    M.add("центр", done, V.shatter(), 1.0); return M, dict(плиток=len(b))


def focus(z):
    """№11: каждый удар о стенку — искра (их вдвое больше с каждым залётом), каждая встреча — удар сердца, всё сильнее; перед встречей — короткий вдох."""
    n = len(z["cnt"]); M = Track(n / FPS + .3, (.35, .3)); at, h = z["at"], z["hits"]; h = h[np.argsort(h[:, 0])]; T = h[:, 0]; m = np.searchsorted(T, T + .06) - np.searchsorted(T, T - .06); keep = rg.random(len(T)) < np.minimum(1, 5.5 / m); h, T, m = h[keep], T[keep], np.minimum(m, 6)[keep]; up = lambda k: .40 + .075 * k
    for t, x, y, k, N in h[h[:, 3] < 3]: M.add("искры", max(0, t), V.spark(1), .95 * up(k), float(pan(x)))
    a = h[:, 3] >= 3; bank = [V.spark(.9) for _ in range(90)]; M.swarm("искры", T[a], rg.integers(0, 90, a.sum()), .95 * m[a] ** -.35 * up(h[a, 3]) * rg.uniform(.5, 1, a.sum()), pan(h[a, 1]) * .9, bank)
    for k in range(1, len(at)):
        g = up(k) * 1.05; M.add("сердце", at[k], V.heart(1), g, .45 if k % 2 else -.45)
        if k > 3: M.add("вдох", at[k] - .30, V.breath(), .30 + .05 * k, .45 if k % 2 else -.45)
    return M, dict(искр=len(T), встреч=len(at) - 1)


def mower(z):
    """№12: каждые 28 пикселей по нескошенной траве — «чик-хрум» пучка (косилка больше — звук ниже), по скошенному едет молча; стенка — картонная коробка; мешок полон — бумажный «пуф»; цветок — лепестковое «пок»."""
    p, done, n = z["path"], float(z["done"]), len(z["cnt"]); M = Track(n / FPS + .3, (.5, .3)); t = np.arange(n) / FPS; up = lambda q: np.interp(q, [0, 4, 9, 14, done, done + 1], [.27, .40, .64, .98, 1.32, 1.2]); w = np.r_[0, np.cumsum(np.maximum(0, np.diff(p[:, 4])) * 940 * 940 / p[1:, 2] / 1.15)]; K = np.arange(1, int(w[-1] / 28)); T = np.interp(K * 28.0, w, t); last = -9; c = 0
    for q in T:
        if q - last < .046: continue
        i = min(n - 1, int(q * FPS)); s = p[i, 2]; last = q; c += 1; M.add("трава", q, V.snip(740 * (112 / s) ** .28), .74 * float(up(q)) * rg.uniform(.7, 1), float(pan(765 + p[i, 0])) * .8)
    for q, x, y, b, s in z["hits"]:
        if q < done: M.add("коробка", q, V.carton(200 * (112 / s) ** .30), .44 * float(up(q)), float(pan(765 + x)))
    for k, q in enumerate(z["bags"][:-1]): M.add("мешок", q, V.paperbag(k / 24), .50 * float(up(q)), float(pan(765 + p[min(n - 1, int(q * FPS)), 0])))
    r = np.random.default_rng(12); own = z["bags"]; T = z["T"]; f = [(T[int(y), int(x)], x) for x, y in r.uniform(22, 918, (74, 2))]; last = -9
    for q, x in sorted(f):
        if q - last > .07 and q < done - .05: last = q; M.add("цветы", q, V.petal(), .46 * float(up(q)), float(pan(765 + x)))
    M.add("крышка", done + .20, V.lid(), .66); return M, dict(срезов=c, отскоков=len(z["hits"]))


def lift(z):
    """№13: поршень пошёл — «пш-ш», дошёл — «бумп», каждый раздавленный шар — пробка (с каждым поколением выше), упавшие на резину — «пум»; бак лопнул — шампанское."""
    n = len(z["cnt"]); boom = float(z["boom"]); M = Track(n / FPS + .3, (.7, .4)); up = lambda q: np.interp(q, [0, 4, 9, 14, boom, boom + 1], [.44, .54, .72, .96, 1.20, 1.2]); A, TT = z["A"], z["TT"]; own = []
    for a, T in zip(A, TT):
        for w, f, g in ((.30, lambda: V.air(True), .60), (.665, lambda: V.press(), .62), (.72, lambda: V.air(False), .42)):
            t = a + w * T
            if 0 < t < boom: M.add("поршень", t, f(), g * float(up(t))); own.append(t)
    c = z["crush"]; c = c[np.argsort(c[:, 0])]; T = c[:, 0]; m = np.searchsorted(T, T + .06) - np.searchsorted(T, T - .06); w = T + np.where(m > 3, rg.uniform(0, .03 + .0050 * np.minimum(m, 90), len(T)), 0); w = np.array([max(w[i], w[i - 1] + .03) if i and m[i] <= 3 else w[i] for i in range(len(w))]); keep = rg.random(len(T)) < np.minimum(1, 17 / m); k = np.clip(c[:, 4], 0, 8).astype(int); bank = [V.corkpop(330 * 2 ** (a / 7.5), .9) for a in range(9) for _ in range(7)]; M.swarm("пробки", w[keep], k[keep] * 7 + rg.integers(0, 7, keep.sum()), 1.50 * np.minimum(m, 17)[keep] ** -.42 * up(w[keep]) * rg.uniform(.7, 1, keep.sum()), pan(c[keep, 1]), bank)
    e = hear(z["hits"], .05, boom); e = e[(e[:, 1] > np.interp(e[:, 0], [0, 6, 12, 18], [.18, .30, .55, .9]))]; e = quiet(e, [(a - .01, a + .03) for a in w[:300]]); h = 0
    for q in chosen(e, .075, own): t, v, x, *_ = e[q]; M.add("резина", t, V.rubber(min(1, v)), .46 * min(1, v) * float(up(t)), float(pan(x))); h += 1
    M.add("взрыв", boom, V.champagne(), .72); return M, dict(пробок=int(keep.sum()), ударов=h)


def onion(z):
    """№14: каждый удар — язычок барабана, шар растёт — тон ниже; сел — плотное «тунк»; чем меньше полость, тем выше весь ряд; ядро — низкий гул."""
    n = len(z["cnt"]); M = Track(n / FPS + .4, (.5, .5)); L, E = z["lock"], z["ev"]; up = lambda q: np.interp(q, [0, 5, 10, 15, L[-1], L[-1] + 1], [.42, .52, .70, .96, 1.22, 1.2])
    for t, x, y, b, a, k in E:
        C = 490 * (1 - k / 11); v = min(1, b / 1500); near = np.abs(L - t).min()
        if t > 0: M.add("язычки", t, V.tongue(300 * .5 ** (.95 * min(1, a / C)) * 1.045 ** k, .4 + .6 * v), (.36 + .56 * v) * (.55 if near < .05 else 1) * float(up(t)), float(pan(x)))
    for k, t in enumerate(L[:-1]): M.add("сел", t, V.seat(k), .95 * float(up(t)))
    M.add("сел", L[-1], V.core(), 1.05); return M, dict(ударов=len(E))


def wall(z):
    """№15: удар — «чвак» слайма, следом горб тянется — тихое «ввып»; чем теснее, тем выше и чаще; в конце слизь смыкается."""
    n = len(z["cnt"]); done = float(z["done"]); M = Track(n / FPS + .3, (.4, .3)); up = lambda q: np.interp(q, [0, 5, 10, 15, done, done + 1], [.42, .55, .75, .96, 1.20, 1.2]); h = z["hits"]; last = -9.0
    for i, (t, a, A, x, y, b) in enumerate(h):
        if t - last < .040: continue
        last = t; near = 1 - math.hypot(x, y) / 490; v = min(1, b / 1200); M.add("чвак", t, V.splat_(.5 + .5 * v, 1 + .75 * near), (.50 + .45 * v) * float(up(t)), float(x / 520))
        if i + 1 == len(h) or h[i + 1, 0] - t > .20: M.add("горб", t + .055, V.ooze(), .50 * float(up(t)), float(x / 520))
    M.add("конец", done + .02, V.swallow(), 1.25); return M, dict(ударов=len(h))


def stars(z):
    """№16: каждая звезда — крупинка шипучего леденца (шар больше — ниже и гуще), о круг — стеклянное «тум»; в конце круг полон — «бум» и шипучка затихает."""
    n = len(z["cnt"]); done = float(z["done"]); M = Track(n / FPS + .4, (.3, .3)); up = lambda q: np.interp(q, [0, 4, 9, 13, done, done + 1], [.44, .56, .74, .96, 1.20, 1.2]); P = z["path"]; te = np.sort(z["te"]); te = te[te < done]; m = np.searchsorted(te, te + .06) - np.searchsorted(te, te - .06); keep = rg.random(len(te)) < np.minimum(1, 6.0 / m); T, m = te[keep], np.minimum(m, 7)[keep]; i = np.minimum(n - 1, (T * FPS).astype(int)); R = P[i, 2] / 490
    bank = [V.fizz(800 * 2 ** (-a / 10), .95) for a in range(12) for _ in range(9)]; k = np.clip(np.round(11 * R ** .6 + rg.normal(0, 1.3, len(T))), 0, 11).astype(int) * 9 + rg.integers(0, 9, len(T)); M.swarm("шипучка", T + rg.uniform(0, .010, len(T)), k, 1.30 * np.maximum(m, 1) ** -.40 * up(T) * rg.uniform(.5, 1, len(T)), P[i, 0] / 520, bank)
    x, y, r = P[:, 0], P[:, 1], P[:, 2]; d = np.hypot(x, y); hit = np.where((d[1:-1] >= 490 - r[1:-1] - 6) & (d[1:-1] >= d[:-2]) & (d[1:-1] > d[2:]))[0] + 1; last = -9; h = 0
    for j in hit:
        t = j / FPS
        if t - last > .22 and t < done - .4: last = t; h += 1; M.add("стекло", t, V.glassroll()(r[j] / 490), .80 * float(up(t)), float(x[j] / 520))
    M.add("конец", done, V.candyburst(), 1.05); return M, dict(хлопков=len(T), ударов=h)


def mirror(z):
    """№17: удар о круг — ладонь по глушёным струнам «чк», у середины — басовое «дум»; между ними шарик бежит по уже натянутым нитям: сколько пересёк — столько струн, к концу сплошная застёжка."""
    n = len(z["cnt"]); b = z["beats"]; done = float(z["done"]); M = Track(n / FPS + .5, (.5, .4)); up = lambda q: np.interp(q, [0, 4, 9, 14, done, done + 1], [.46, .56, .74, .98, 1.18, 1.2]); X = z["cross"]
    for j, t in enumerate(b[:-1]): g = float(up(t)); M.add("удар", t, V.chop(min(1, .4 + j / 24), 142 + 10 * (j % 3), .0062 - .0001 * j), 1.02 * g, .25 * (-1) ** j); M.add("середина", (t + b[j + 1]) / 2 - .012, V.hollow(), .74 * g)
    T = X[:, 0]; m = np.searchsorted(T, T + .05) - np.searchsorted(T, T - .05); keep = (rg.random(len(T)) < np.minimum(1, 4.6 / m)); T, r, m = T[keep], X[keep, 1], np.minimum(m, 6)[keep]; bank = [V.gutstr(330 * 2 ** (1.15 * a / 11), .0105 - .0003 * a) for a in range(12) for _ in range(8)]; k = np.clip(np.round(11 * (r - .2) / .8 + rg.normal(0, .8, len(T))), 0, 11).astype(int) * 8 + rg.integers(0, 8, len(T)); M.swarm("нити", T, k, .62 * np.maximum(m, 1) ** -.35 * up(T) * rg.uniform(.6, 1, len(T)), .55 * np.sin(T * 5.0), bank)
    M.add("цветок", done, V.bloom(), 1.25); return M, dict(ударов=len(b) - 1, нитей=len(T), из=len(X))


def chain(z):
    """№18: каждый взрыв — «пок» попкорна, у стенки — «донк» о крышку; пока цепь висит на волоске, слышны одиночные хлопки и сухие зёрна; потом кастрюля грохочет, и последнее зерно."""
    n = len(z["cnt"]); e = z["ev"]; done = float(z["done"]); M = Track(n / FPS + .3, (.4, .4)); up = lambda q: np.interp(q, [0, 4, 8, 12, done, done + 1], [.62, .62, .70, .96, 1.15, 1.2]); T = e[:-1, 0]; m = np.searchsorted(T, T + .06) - np.searchsorted(T, T - .06); x = e[:-1, 2] / 520; far = np.hypot(e[:-1, 2], e[:-1, 3]) / 490; w = T + rg.uniform(0, .012, len(T)) * (m > 2)
    bank = [V.popk(250 * 2 ** (1.15 * a / 13), 1.0) for a in range(14) for _ in range(9)] + [V.potlid(rg.uniform(.7, 1)) for _ in range(40)]; k = np.where((far > .80) & (rg.random(len(T)) < .7), 126 + rg.integers(0, 40, len(T)), rg.integers(0, 14, len(T)) * 9 + rg.integers(0, 9, len(T))); M.swarm("хлопки", w, k, 1.35 * np.maximum(m, 1) ** -.40 * up(T) * rg.uniform(.65, 1, len(T)), x, bank)
    h = z["tk"]; h = np.c_[h[:, 0], np.minimum(h[:, 3] / 260, 1.1), h[:, 1]]; h = quiet(h, [(a - .012, a + .035) for a in T]); c = 0
    for q in chosen(h, .055, ()): t, v, xx = h[q]; M.add("зёрна", t, V.kernel(min(1, v)), .55 * v ** .8, float(xx / 520)); c += 1
    M.add("последнее", done, V.flakes(), 1.25); return M, dict(хлопков=len(T), зёрен=c)


def domino(z):
    """№19: волна костяшек, каждая чуть ниже прежней; у каждого витка свой материал, звук едет по кругу вместе с волной; пять тяжёлых «док», скрип великана — и «БУМ»."""
    n = len(z["cnt"]); t = z["t"]; done = float(z["done"]); M = Track(n / FPS + .3, (.4, .3)); L = z["L"]; X, Y = z["X"], z["Y"]; q = np.arctan2(Y, X); turn = np.floor((np.unwrap(q[:-1]) - q[0]) / (2 * np.pi) + 1e-6).astype(int); up = lambda v: np.interp(v, [0, 4, 9, 14, done, done + 1], [.36, .50, .74, 1.0, 1.15, 1.2]); K = np.arange(len(t) - 6); d = np.diff(t)[: len(K)]; keep = rg.random(len(K)) < np.minimum(1, d / np.interp(t[K], [0, 5, 9], [.034, .030, .0225])); keep[:6] = True; k = K[keep]
    F = 1230 * (14 / L[k]) ** .62; lo, hi = math.log2(F.min()), math.log2(F.max()); bank = [V.tile_(2 ** (lo + (hi - lo) * a / 11), m) for m in range(5) for a in range(12) for _ in range(6)]; a = np.clip(np.round((np.log2(F) - lo) / (hi - lo) * 11), 0, 11).astype(int); acc = np.where(rg.random(len(k)) < .22, 1.0, rg.uniform(.45, .75, len(k))); M.swarm("костяшки", t[k] + rg.uniform(0, .004, len(k)), (turn[k] % 5) * 72 + a * 6 + rg.integers(0, 6, len(k)), .95 * up(t[k]) * acc * (d[keep] / .02) ** .25, X[k] / 520, bank)
    for j, i in enumerate(range(len(t) - 6, len(t) - 1)): M.add("тяжёлые", t[i], V.big_(j), .80 * float(up(t[i])), X[i] / 520)
    M.add("великан", t[-1], V.big_(6), .95, -.2); M.add("скрип", t[-1] + .10, V.groan(done - t[-1] - .10), .85, -.1); M.add("рухнул", done, V.slam_(), 1.10); return M, dict(костяшек=len(k), из=len(t) - 1)


def cut(z):
    """№20: каждый удар ножа — хруст и доска: первые большие и редкие, потом дробь повара; в конце нож сгребает кубики — сухая россыпь."""
    n = len(z["cnt"]); E = z["E"]; end = float(z["end"]); M = Track(n / FPS + .2, (.3, .3)); up = lambda q: np.interp(q, [0, 5, 10, 15, end], [.74, .74, .84, 1.0, 1.05])
    for q in E: t, k = float(q[0]), int(q[1]); size = 2.0 ** (-k / 3.2); x = (q[3] / 64 - .5) * 1.1 if q[2] == 0 else 0.0; M.add("нож", t - (.10 if k == 0 else 0), V.rockdown() if k == 0 else V.crisp(size), (1.05 - .035 * k) * float(up(t)) * rg.uniform(.88, 1.06), x)
    h = z["hits"]; T = end + h[:, 0]; m = np.searchsorted(np.sort(T), np.sort(T) + .05) - np.searchsorted(np.sort(T), np.sort(T) - .05); o = np.argsort(T); keep = rg.random(len(T)) < np.minimum(1, 4.2 / np.maximum(1, m)); i = o[keep]; bank = [V.cube_(rg.uniform(.5, 1)) for _ in range(60)]; M.swarm("кубики", T[i] + rg.uniform(0, .012, len(i)), rg.integers(0, 60, len(i)), .85 * rg.uniform(.45, 1, len(i)) * np.interp(T[i], [end, end + .5, n / FPS - .5, n / FPS], [.7, 1, .9, .2]), (h[i, 1] - CX) / 560, bank); w = np.sort(end + z["tf"]); m = np.searchsorted(w, w + .05) - np.searchsorted(w, w - .05); w = w[rg.random(len(w)) < np.minimum(1, 3.4 / m)]; M.swarm("с доски", w + rg.uniform(0, .012, len(w)), rg.integers(0, 60, len(w)), .80 * rg.uniform(.4, 1, len(w)), rg.uniform(-.1, 1, len(w)), bank)
    M.add("доска", end + .05, V.scrape_(n / FPS - end - .15), .9, .3); return M, dict(ударов=len(E), кубиков=len(i) + len(w))


def bricks(z):
    """№21: каждая плитка — глиняный «ток» с хрустом (внутренний ряд выше, край ниже), о голый край — «дун», новый шарик — «ту-дук»; последняя плитка крутится и ложится."""
    n = len(z["cnt"]); e = z["ev"]; done = float(z["done"]); M = Track(n / FPS + .4, (.3, .3)); up = lambda q: np.interp(q, [0, 4, 9, 14, done, done + 1], [.54, .60, .78, 1.0, 1.12, 1.2]); T = e[:-1, 0]; d = np.hypot(e[:-1, 2], e[:-1, 3]) / 490; m = np.searchsorted(T, T + .05) - np.searchsorted(T, T - .05); bank = [V.crock(880 * 2 ** (-.80 * a / 11), .9) for a in range(12) for _ in range(10)]; k = np.clip(np.round((d - .36) / .62 * 11), 0, 11).astype(int) * 10 + rg.integers(0, 10, len(T)); M.swarm("плитки", T, k, 1.20 * np.maximum(m, 1) ** -.34 * up(T) * rg.uniform(.7, 1, len(T)), e[:-1, 2] / 520, bank)
    for q in e[:-1]:
        if q[6]: M.add("новый шар", q[0] + .05, V.newball(), .80 * float(up(q[0])), q[2] / 520)
    w = z["wall"]; h = np.c_[w[:, 0], np.ones(len(w)), w[:, 1]]; h = quiet(h[h[:, 0] < done - .1], [(a - .020, a + .035) for a in T]); c = 0
    for q in chosen(h, .070, ()): t, _, x = h[q]; M.add("край", t, V.rimclay(), .80 * float(up(t)), x / 520); c += 1
    M.add("последняя", done, V.platespin(), 1.10); return M, dict(плиток=len(T), о_край=c)


def scoop(z):
    """№22: щелчки шаров, борт «дуб», кленовые планки «тонк» на каждом сжатии, раздавленный шар — «крок» и четыре щелчка; толпой — хруст застёжкой; в конце борт лопается, как разбой."""
    from s4_scoop import A, TT
    n = len(z["cnt"]); boom = float(z["boom"]); M = Track(n / FPS + .3, (.3, .3)); up = lambda q: np.interp(q, [0, 4, 9, 14, 18, boom, boom + 1], [.26, .34, .54, .84, 1.06, 1.12, 1.2]); c = z["crush"]; T = c[:, 0]
    for k, a in enumerate(A[:len(TT)]):
        t = a + .455 * TT[k]
        if .05 < t < boom - .2: g = float(up(t)); M.add("створки", t, V.maple(), .50 * g); M.add("планки", a + .565 * TT[k], V.maple(.6), .42 * g)
    w = T.copy(); g = np.split(np.arange(len(T)), np.where(np.diff(T) > .3)[0] + 1)
    for q in g:                                                                 # волна одного сжатия: растянута, чтобы слышать каждого
        m = len(q); w[q] = T[q[0]] + (T[q] - T[q[0]]) * 1.35 + np.arange(m) * min(.045, .30 / m)
    m = np.array([len(q) for q in g for _ in q]); bank = [V.squash(rg.uniform(.7, 1)) for _ in range(40)]; M.swarm("раздавлены", w, rg.integers(0, 40, len(w)), 1.25 * m ** -.36 * up(w) * rg.uniform(.75, 1, len(w)), pan(c[:, 1]), bank)
    h = z["hits"]; h = h[(h[:, 0] < boom - .02)]; e = np.c_[h[:, 0], np.minimum(h[:, 3] / 900, 1.1), h[:, 1], h[:, 4]]; e = quiet(e, [(a - .012, b + .05) for a, b in ((w[q[0]], w[q[-1]]) for q in g)]); lo = np.interp(e[:, 0], [0, 8, 12, 16, boom], [.10, .16, .34, .50, .62]); e = e[e[:, 1] > lo]; k = 0
    for i in chosen(e, .050, ()): t, v, x, kd = e[i]; M.add("борт" if kd == 1 else "шары", t, V.cushion(min(1, v)) if kd == 1 else V.clack(min(1, v), rg.uniform(-.3, .6)), (.80 if kd == 1 else .66) * min(1, v) ** .9 * float(np.interp(t, [0, 6, 10, 14, 20], [.46, .56, .64, .74, .80])), float(pan(x))); k += 1
    M.add("разбой", boom, V.breakshot(), .52); return M, dict(раздавлено=len(c), ударов=k, из=len(h))


def rings(z):
    """№23: каждый удар — полое «ток», у каждого кольца своя высота (больше кольцо — ниже и громче), край проёма — «тик»; кольцо вскрылось — «дунк» и треск волной по коленам; в конце щепки сыплются дробью."""
    from s4_rings import NODE, NR
    n = len(z["cnt"]); T = z["out"]; M = Track(n / FPS + .3, (.3, .3)); up = lambda q: np.interp(q, [0, 4, 9, 14, 18, T[-1], T[-1] + 1], [.25, .34, .54, .82, 1.06, 1.16, 1.2]); f = 1280 * (500 / 1280) ** (np.arange(NR) / (NR - 1)); h = z["hits"]; bank = [V.splint(900 * 2 ** (-1.1 * a / 11), .9) for a in range(12) for _ in range(12)]
    for t, x, y, k, kind, e in h: k = int(k); M.add("кольцо", t, V.stalk(f[k], 1.0) if not kind else mixed(V.knot(), .55 * V.stalk(f[k], .5)), .86 * float(up(t)), x / 520)
    for k in range(NR):
        N = NODE[k]; two = .58 if any(0 < abs(T[k] - q) < .12 for q in T) else 1.0; g = z["A"][k] + z["O"][k] * T[k]; w = g + float(z["gap"]) / 2 + (np.arange(N) + .5) * (2 * np.pi - float(z["gap"])) / N; d = (w - z["ang"][k] + np.pi) % (2 * np.pi) - np.pi; t = T[k] + np.abs(d) / np.pi * (.17 + .05 * k / NR); M.swarm("треск", t, k * 12 + rg.integers(0, 12, N), 1.75 * two * N ** -.37 * up(t) * rg.uniform(.6, 1, N), np.cos(w) * (105 + 35 * k) / 520, bank); M.add("вскрылось", T[k], V.caneset(f[k] * .5), .52 * two * float(up(T[k])), math.cos(z["ang"][k]) * .4)
    M.add("щепки", T[-1] + .26, V.sticks(34, .75), .55); return M, dict(ударов=len(h), по_краю=int(h[:, 4].sum()), колен=int(NODE.sum()))


def mixed(*a): return V.mix(*a)


def cannon(z):
    """№24: выстрел — «туп», шарик о шарик — пустой «ток», о круг — «пок»; сначала слышен каждый, потом рой из тысяч разных; перед концом тишина на вдох и большая хлопушка."""
    n = len(z["cnt"]); boom = float(z["boom"]); M = Track(n / FPS + .3, (.3, .3)); up = lambda q: np.interp(q, [0, 4, 8, 10, 12, 16, boom, boom + 1.5], [.80, .80, .78, .60, .56, .66, .92, .9]); T = z["shots"][:, 0]; x = z["shots"][:, 2]; ok = T < boom - .06; T, x = T[ok], x[ok]
    m = np.searchsorted(T, T + .10) - np.searchsorted(T, T - .10); keep = rg.random(len(T)) < np.minimum(1, 7.0 / m); bank = [V.puff(1.0, a / 8) for a in range(9) for _ in range(8)]; k = np.clip(np.interp(T, [9, boom], [0, 8]) + rg.normal(0, .7, len(T)), 0, 8).round().astype(int) * 8 + rg.integers(0, 8, len(T))
    M.swarm("пушка", T[keep], k[keep], (1.0 * np.minimum(m, 7) ** -.62 * up(T) * rg.uniform(.8, 1, len(T)))[keep], pan(x[keep]), bank); info = dict(выстрелов=int(keep.sum()))
    h = z["hits"]; h = h[h[:, 0] < boom - .06]
    for kd, name, voice, top, g in ((0, "шарики", lambda: V.pong(rg.uniform(.6, 1), rg.uniform(-.4, .8)), 11.0, 1.65), (1, "круг", lambda: V.bat(rg.uniform(.6, 1)), 5.0, 1.0)):
        q = h[h[:, 4] == kd]; q = q[q[:, 3] > np.interp(q[:, 0], [0, 9, 13, 18, boom], [60, 120, 420, 520, 420])]; t = q[:, 0]; m = np.maximum(1, np.searchsorted(t, t + .08) - np.searchsorted(t, t - .08)); keep = rg.random(len(t)) < np.minimum(1, top / m * .5); q, t, m = q[keep], t[keep], np.minimum(m[keep], top); bank = [voice() for _ in range(60)]
        M.swarm(name, t, rg.integers(0, 60, len(t)), g * m ** -.34 * np.minimum(1, q[:, 3] / 900) ** .7 * up(t) * rg.uniform(.6, 1, len(t)), pan(q[:, 1]), bank); info[name] = len(t)
    M.add("хлопушка", boom, V.popper(), .74); late_ = z["shots"][z["shots"][:, 0] > boom + .25]
    for q in late_[::4]: M.add("ещё стреляет", q[0], V.puff(1.0, .5), .34, float(pan(q[2])))
    return M, info


NAMES = dict(gear=5, snake=6, clear=7, nest=8, wake=9, spiral=10, focus=11, mower=12, lift=13, onion=14, wall=15, stars=16, mirror=17, chain=18, domino=19, cut=20, bricks=21, scoop=22, rings=23, cannon=24)
if __name__ == "__main__":
    bad = []
    for k in sys.argv[1:]: M, info = globals()[k](load(NAMES[k])); o = M.out(); print(info); bad += look(o, M, k); save(D / f"s{NAMES[k]:02d}.wav", o)
    sys.exit(bool(bad))
