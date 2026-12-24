"""Звук первых сцен «Зубастый» и «Ножницы»: только события из кадра, без музыки и фона; у каждой сцены свой материал.
Пасть — фарфоровый стук зубов, мягкий хруст, деревянные зубы вылетают лесенкой вверх. Ножницы — тихий металлический «чик», стеклянные хлопки бегут от винта к остриям.
python3 s4_sound.py maw | shears → out/s2d04|s2d05/s01.wav"""
import math, sys
import numpy as np
from s3_base import CX, CY, HERE, R
from s3_sound import SR, Mix, ball, bubble, hz, lp, rg, sweet
from s3_voice import celesta, cork, drop, glass, mix, puff, thump, tick, tone, wood
from sound_kit import foley, loudness, pitch, save, trim

GAP = .050


def live(kind, j, semi=0.0, dur=.12, hi=9500, lo=180):
    """Живая запись CC0: сдвиг высоты, чистый хвост, пик 1."""
    s = trim(pitch(np.asarray(foley()[kind][j], float), semi))[: int(dur * SR)]; s = lp(s - lp(s, lo), hi); k = min(480, len(s) // 3); s[-k:] *= np.linspace(1, 0, k); return s / np.abs(s).max()


def late(a, sec): return np.r_[np.zeros(int(sec * SR)), a]


def clack(big):
    """Челюсть захлопнулась: зубы встречаются почти разом — три лёгких фарфоровых касания, потом общий «клац» с мягким низом; большая куча добавляет хруст."""
    f = [late(live("plate", j, s, .07, 8500, 600) * g, d) for j, s, g, d in ((6, 5, .16, 0), (6, 8, .20, .014), (2, 3, .16, .027))]
    n = int(.20 * SR); t = np.arange(n) / SR; low = np.sin(2 * np.pi * (118 * t + 1.6 * (1 - np.exp(-t / .014)))) * np.exp(-t / .040) * np.clip(t / .0015, 0, 1); low[-480:] *= np.linspace(1, 0, 480)
    x = rg.normal(0, 1, n); x = lp(x, 4200) - lp(x, 500); x = x / x.std() * np.exp(-t / .028) * np.clip(t / .003, 0, 1)
    return mix(*f, late(mix(.42 * live("plate", 6, 0, .10, 8000, 400), .34 * wood(76, .9), .62 * low, (.035 + .10 * big) * x), .040))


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


def maw(M, z):
    S = [74, 76, 78, 81, 83, 86, 88, 90, 93, 95]; UP = [74, 78, 81, 83, 86, 88, 90, 93, 95, 98, 100, 102, 105]; b = z["births"]; C = (1235.0, 556.0); own = []; busy = []; heard = 0
    for k, (t0, tc) in enumerate(zip(z["bites"], z["closed"])):
        n = 2 ** k; g = k / 12; M.add("пасть", tc - .040, clack(g), .80); q = b[(b[:, 0] >= tc) & (b[:, 0] < tc + .5)]; q = q[np.argsort(q[:, 0], kind="stable")]; m = min(n, 8)
        it = [(t, (x - C[0]) / 440 + .3 * (-1) ** i, min(1, (k * .35 + i * min(1, 8 / len(q)) * 1.1) / 12)) for i, (t, x, *_) in enumerate(q)]; o = pops(M, tc + .022, it, UP, lambda p, v: ball(p, v, True), .92); own += o; heard += len(o)
        r = max(o[-1] + .055, tc + .16); M.add("хлопки", r, bubble(hz(64 + 4 * g), .60, .090, .055, .003, .4), .85); own.append(r); busy.append((tc - .05, r + .11))
    h = z["hits"]; h = h[(h[:, 0] > .03) & (h[:, 0] < float(z["done"]) + .55)]; e = quiet(np.c_[h[:, 0], np.minimum(h[:, 3] / 420, 1), (h[:, 1] - C[0]) / 440, (h[:, 2] - C[1]) / 440, h[:, 4], h[:, 5]], busy); e = e[e[:, 1] > np.interp(e[:, 0], [0, 8, 14], [.12, .22, .30])]; keep = chosen(e, GAP, own); prev, tp = None, -1
    for q in keep:                                                                 # о зуб — деревянный «тук», о десну — мягкая капля
        t, v, x, y, kd, i = e[q]; g = min(1, t / 15); m = S[(int(i) * 5 + 1) % (5 + int(round(5 * g)))]; m = sweet(m, prev if t - tp < .16 else None, S); prev, tp = m, t; own.append(t)
        M.add("хлопки", t, mix(.80 * wood(m, v), .55 * ball(m, v)) if kd == 2 else ball(m - 5, v), (.42 + .5 * v) * (.88 if m > 90 else 1), x)
    P = z["pops"]; L = [57 + 12 * (i // 7) + (0, 2, 4, 5, 7, 9, 11)[i % 7] for i in range(28)]                # зубы вылетают: лесенка вверх, каждый — пробка и дерево
    for i, (t, x, y, a, _) in enumerate(P): m = L[5 + i]; M.add("укус", t, mix(.62 * wood(m + 12, .9), .75 * cork(m, .9)), .78 + .012 * i, (x - C[0]) / 440); own.append(t)
    d = float(z["done"]); n = np.linspace(d + .36, float(P[0, 0]) - .05, 3); [M.add("хлопки", t, bubble(hz(55 + 3 * i), .18, .05, .030, .008, .3), .42) for i, t in enumerate(n)]
    B = float(z["burst"]); n = int(.5 * SR); t = np.arange(n) / SR; boom = np.sin(2 * np.pi * (62 * t + 3.4 * (1 - np.exp(-t / .030)))) * np.exp(-t / .11) * np.clip(t / .002, 0, 1); boom[-2400:] *= np.linspace(1, 0, 2400); M.add("пасть", B, mix(.95 * boom, .6 * late(cork(62, 1), .004), .30 * puff(500, 5200, .040)), 1.0); t = B + .15
    for i in range(22): M.add("хлопки", t, (glass if i % 3 else drop)(sweet(S[::-1][min(9, i // 2)] + (5 if i % 2 else 0), None, S + [98, 100, 102]), .8 * (1 - i / 30)), .80 * (1 - i / 30), .8 * math.sin(i * 2.4)); own.append(t); t += .052 + .0052 * i + rg.uniform(0, .012)
    return heard, len(b), len(keep), len(e), own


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


if __name__ == "__main__":
    k = sys.argv[1]; D = HERE / "out" / dict(maw="s2d04", shears="s2d05")[k]; z = np.load(D / "s01.npz"); z = {q: z[q] for q in z.files}; M = Mix(len(z["cnt"]) / 60); a, b, c, d, own = globals()[k](M, z); own = np.sort(own); o = M.out(); lu = loudness(o); s = o.mean(1); F = np.abs(np.fft.rfft(s)) ** 2; f = np.fft.rfftfreq(len(s), 1 / SR); per = max(np.searchsorted(own, t + 1) - np.searchsorted(own, t) for t in own)
    bad = [q for q, v in M.clean.items() if v["ok"] < .75] + (["ограничитель давит"] if M.red < -5 else []); print(f"{k}: чистота {M.clean} | делений слышно {a} из {b}, ударов {c} из {d}, в секунду до {per}, пауза до {np.diff(np.r_[0, own]).max():.2f} с | {lu:.1f} LUFS, ограничитель {M.red:.1f} дБ, центр {(F * f).sum() / F.sum():.0f} Гц, низ {F[f < 200].sum() / F.sum():.2f}, выше 5 кГц {F[f > 5000].sum() / F.sum():.3f}\nбарьер:", bad or "пройден")
    save(D / "s01.wav", o); sys.exit(bool(bad))
