"""Звук сцен 2–18: у каждой механики свой материал (калимба, дерево, вода, латунь, пробка…). Без музыки и фона: каждый звук — событие из кадра.
События берутся из out/s2d03/sNN.npz (t, вид, высота, x, сила). python3 s3_voice.py <k|all> → out/s2d03/snd/sNN.wav"""
import json, math, sys
import numpy as np
from s3_sound import SR, SND, Mix, ball, bubble, hz, lp, real, rg
from s3_base import OUT
from sound_kit import loudness, save

PENTA = (0, 2, 4, 7, 9); MAJOR = (0, 2, 4, 5, 7, 9, 11, 12)
def scale(base, n, steps=PENTA): return [base + 12 * (i // len(steps)) + steps[i % len(steps)] for i in range(n)]
def note(p, S): return S[int(round(min(1, max(0, p)) * (len(S) - 1)))]
def tone(f, parts, att=.0015, up=0.0, dur=None):
    """Тело звука: обертоны (во сколько раз выше, громкость, затухание)."""
    T = dur or min(1.2, 6 * max(q[2] for q in parts)); t = np.arange(int(T * SR)) / SR; ph = 2 * np.pi * f * (t + up * (t - .03 * (1 - np.exp(-t / .03)))); s = sum(a * np.sin(r * ph) * np.exp(-t / d) for r, a, d in parts if f * r < 15000); s *= np.sin(np.minimum(t / att, 1) * np.pi / 2) ** 2; k = min(960, len(s) // 3); s[-k:] *= np.linspace(1, 0, k); return s / np.abs(s).max()
def puff(lo, hi, tau, att=.002, n=None):
    """Мягкий выдох — короткий шорох в полосе."""
    t = np.arange(int(6 * tau * SR)) / SR; x = rg.normal(0, 1, len(t)); x = lp(x, hi) - lp(x, lo); return x / x.std() * .3 * np.exp(-t / tau) * np.clip(t / att, 0, 1) * np.linspace(1, 0, len(t)) ** .3
def tick(hi=6500, tau=.0016): t = np.arange(int(.012 * SR)) / SR; x = rg.normal(0, 1, len(t)); x = lp(x, hi) - lp(x, 1500); return x / x.std() * .3 * np.exp(-t / tau)
def mix(*a): o = np.zeros(max(map(len, a))); [o.__setitem__(slice(0, len(q)), o[: len(q)] + q) for q in a]; return o
def sweep(f0, f1, T, lo=0.0):
    t = np.arange(int(T * SR)) / SR; f = f0 * (f1 / f0) ** (t / T); ph = 2 * np.pi * np.cumsum(f) / SR; e = np.sin(np.pi * np.minimum(1, t / T) ** .7) ** 2; return (np.sin(ph) + .35 * np.sin(2 * ph) + .15 * np.sin(3 * ph)) * e * .6
det = lambda m: hz(m) * 2 ** (rg.uniform(-.06, .06) / 12)

kalimba = lambda m, v: mix(tone(det(m), [(1, 1, .080), (2, .10, .035), (5.4, .12 * v, .010)]), .35 * v * tick())
marimba = lambda m, v: mix(tone(det(m), [(1, 1, .075), (3.93, .20 * v, .022), (9.2, .08 * v, .007)]), .30 * v * tick(5000))
celesta = lambda m, v: tone(det(m), [(1, 1, .075), (3, .12, .035), (4.2, .07 * v, .014)])
brass = lambda m, v: mix(tone(det(m), [(1, 1, .055), (2.32, .42, .045), (3.87, .26 * v, .028), (5.95, .14 * v, .012)]), .5 * v * tick(9000))
xylo = lambda m, v: mix(tone(det(m), [(1, 1, .105), (2.756, .28 * v, .045), (5.40, .14 * v, .020)]), .3 * v * tick(7000))
wood = lambda m, v: mix(tone(det(m), [(1, 1, .020), (2.63, .45, .010), (4.9, .2 * v, .005)]), .5 * v * tick(6000))
steel = lambda m, v: mix(tone(det(m), [(1, 1, .16), (1.504, .32, .11), (2.9, .22 * v, .05), (6.1, .10 * v, .014)], up=-.02), .4 * v * tick(8000))
drop = lambda m, v: mix(.75 * real("drop", int(rg.integers(3)), int(np.clip(m, 66, 98))), .5 * bubble(det(m), .30, .05, .026, .0012, .6))
pop = lambda m, v: mix(.62 * real("pop", int(rg.integers(4)), int(np.clip(m, 66, 96))), .5 * tone(det(m), [(1, 1, .030), (2, .12, .012)], up=.10))
glass = lambda m, v: mix(tone(det(m), [(1, 1, .040), (2.76, .22 * v, .018), (5.4, .08 * v, .008)]), .3 * real("marble", int(rg.integers(3)), int(np.clip(m, 74, 98))))
blup = lambda m, v: .8 * bubble(det(m), .45, .07, .036, .0014, .7)
cork = lambda m, v: mix(bubble(det(m), 1.1, .05, .030, .001, 1.2), .22 * tone(hz(m - 12), [(1, 1, .03)]), .4 * puff(900, 5000, .010))
thump = lambda m, v: tone(hz(m), [(1, 1, .07), (2, .25, .03)], up=-.3)
def zip_(m, v): n = int(.075 * SR); t = np.arange(n) / SR; x = rg.normal(0, 1, n); a, b = lp(x, 7500) - lp(x, 3200), lp(x, 3000) - lp(x, 1100); k = t / t[-1]; w = (a * (1 - k) + b * k); w = w / w.std() * .22 * np.sin(np.pi * k ** .6) ** 1.2; o = np.zeros(int(.25 * SR)); o[:n] += w; q = pop(m, v); i = int(.022 * SR); L = min(len(q), len(o) - i); o[i:i + L] += .95 * q[:L]; return o

# сцена: {вид: (голос, ноты, громкость, зазор между ТАКИМИ звуками, порог силы, главный?)}
MAPS = {
    2: {0: (kalimba, scale(69, 13), .9, .04, 0, 1)},
    3: {0: (zip_, scale(74, 9), .95, .066, 0, 1), 1: (glass, scale(81, 6), .40, .09, .16, 0)},
    4: {0: (marimba, scale(72, 9), .85, .056, 0, 1), 2: (cork, scale(74, 6), 1.0, .05, 0, 2)},
    5: {0: (celesta, scale(67, 14), .8, .012, 0, 1)},
    6: {0: (blup, scale(71, 10), .85, .058, 0, 1)},
    7: {0: (pop, [74, 76, 79], .85, .085, 0, 1), 1: (drop, [81, 84, 86], .85, .085, 0, 1), 2: (wood, [88, 91, 93], .85, .085, 0, 1)},
    8: {0: (blup, scale(62, 13), .95, .056, 0, 1), 1: (glass, scale(86, 5), .22, .12, .30, 0)},
    9: {0: (wood, scale(74, 8), .80, .075, 0, 1), 1: (glass, scale(88, 6)[::-1], .34, .062, .25, 0)},
    10: {0: (cork, scale(69, 6), .95, .095, 0, 1), 2: (lambda m, v: glass(m, v), scale(81, 7), .50, .10, 0, 0), 1: (wood, scale(76, 5), .18, .20, .35, 0)},
    11: {0: (lambda m, v: mix(blup(m, v), .35 * wood(m + 12, v)), scale(64, 16), .9, .056, 0, 1)},
    12: {0: (steel, scale(62, 12), .95, .05, 0, 2), 1: (lambda m, v: mix(*[np.r_[np.zeros(int(q * .021 * SR)), .5 * wood(m + q, v)] for q in range(3)]), [93, 95, 98], .30, .05, 0, 0)},
    13: {0: (brass, scale(74, 11), .9, .058, 0, 1), 1: (thump, [47, 50, 52], .8, .12, 0, 0)},
    14: {0: (drop, scale(72, 11), .95, .058, 0, 1)},
    15: {0: (xylo, [72 + q for q in MAJOR], .9, .045, 0, 2), 1: (wood, [64, 66], .55, .10, 0, 0)},
    16: {0: (lambda m, v: mix(1.0 * puff(300, 2600, .05, .012), .8 * thump(m - 24, v)), scale(74, 8), .32, .05, 0, 1), 1: (cork, scale(69, 8), .33, .05, 0, 2), 2: (lambda m, v: mix(thump(45, v), .5 * puff(200, 1800, .06)), [50], .20, .05, 0, 2), 3: (lambda m, v: mix(.55 * puff(500, 3200, .022, .010), .55 * bubble(det(m), .5, .06, .024, .004, .3)), scale(72, 8), .80, .05, 0, 0)},
    17: {0: (lambda m, v: mix(.8 * puff(1800, 9000, .11, .006), .55 * thump(m - 24, v)), scale(76, 6)[::-1], .30, .05, 0, 2), 1: (cork, scale(67, 6), .55, .05, 0, 2), 2: (lambda m, v: mix(1.1 * tick(9000, .0022), .55 * wood(m + int(rg.integers(-5, 6)), v)), scale(84, 6)[::-1], .42, .07, 0, 0)},
    18: {0: (lambda m, v: mix(.6 * blup(m, v), .7 * glass(m + 7, v)), scale(66, 13), .9, .056, 0, 1), 1: (glass, scale(83, 4), .32, .11, .30, 0), 7: (drop, scale(76, 8), .30, .05, 0, 1)},
}


def pick(e, k):
    """Кого слышно: сначала главные события, потом остальные; ближе зазора друг к другу звуки не стоят — каждый слышен отдельно."""
    P = MAPS[k]; keep = []; T = []; own = {q: [] for q in P}; o = np.array([(-P[int(r[1])][5], -round(r[4], 1), r[0]) if int(r[1]) in P else (9, 0, 0) for r in e])
    for q in np.lexsort((o[:, 2], o[:, 1], o[:, 0])):
        t, kd, p, x, v = e[q]; kd = int(kd)
        if kd not in P: continue
        _, _, _, gap, thr, main_ = P[kd]
        if v < (thr if not (k == 18 and t > 21) else .1): continue
        j = np.searchsorted(own[kd], t); g = gap * (1 + .35 * ((q * 7) % 5) / 4)
        if (j and t - own[kd][j - 1] < g) or (j < len(own[kd]) and own[kd][j] - t < g): continue
        i = np.searchsorted(T, t); g = .010 if main_ == 2 or k == 5 else .040
        if (i and t - T[i - 1] < g) or (i < len(T) and T[i] - t < g): continue
        own[kd].insert(j, t); T.insert(i, t); keep.append(q)
    return np.sort(np.array(keep)), T


def make(k):
    pass
    z = np.load(OUT / f"s{k:02d}.npz"); e = z["ev"]; e = e[np.argsort(e[:, 0], kind="stable")]; done = float(z["done"]); sec = int(z["n"]) / 60; M = Mix(sec)
    if k == 18:                                                                    # заставка: редкие тихие капли
        r = np.random.default_rng(1); q = np.cumsum(r.uniform(.45, 1.3, 40)) + 32.0; q = np.r_[np.cumsum(r.uniform(.28, .62, 40)) + 21.6, q]; q = q[(q < 25.2) | ((q > 26) & (q < 29.7)) | ((q > 32) & (q < sec - 1.2))]; d = np.sort(30.0 + 1.7 * r.random(26) ** 1.3); e = np.r_[e, np.c_[q, np.full(len(q), 7), r.random(len(q)), r.uniform(-1, 1, len(q)), np.full(len(q), .5)], np.c_[d, np.zeros(26), 1 - (d - 30.0) / 1.9, r.uniform(-1, 1, 26), np.full(26, .6)]]; e = e[np.argsort(e[:, 0])]
    if k in (6, 11, 18): e[:, 2] = np.clip(e[:, 2] + np.random.default_rng(3).normal(0, .07, len(e)), 0, 1)
    if k == 16:                                                                    # пока шар втиснут в дырку, он тихо кряхтит всё выше
        a, b = e[e[:, 1] == 0], e[e[:, 1] == 1]; q = [(t, 3, .15 + .8 * (t - u[0]) / (w[0] - u[0]), .3 * (-1) ** i, .4 + .5 * (t - u[0]) / (w[0] - u[0])) for u, w in zip(a, b) for i, t in enumerate(np.arange(u[0] + .30, w[0] - .12, .27) + rg.uniform(-.05, .05, len(np.arange(u[0] + .30, w[0] - .12, .27))))]; e = np.r_[e, np.array(q)]; e = e[np.argsort(e[:, 0])]
    if k == 6: e[:, 2] = np.clip(.05 + .85 * e[:, 0] / done + np.random.default_rng(3).normal(0, .10, len(e)), 0, 1)
    K, T = pick(e, k)
    for q in K:
        t, kd, p, x, v = e[q]; f, S, g, *_ = MAPS[k][int(kd)]; a = np.asarray(f(note(p, S), min(1, v)), float); M.add("хлопки", t, a, g * (.55 + .45 * v), x)
    f, S = MAPS[k][0][:2]; S = sorted(S)
    if k == 3: M.add("пасть", .05, sweep(110, 330, .55), .55); M.add("пасть", done + .30, sweep(300, 90, .5), .5)
    if k == 6: M.add("пасть", .30, blup(69, .7), .6); M.add("пасть", .95, blup(71, .7), .5)                 # первая клетка появляется и готовится делиться
    if k == 5: M.add("пасть", 0.45, sweep(180, 420, .35), .3)
    if k not in (3, 15, 17):                                                       # развязка: тем же голосом сцены, короткая россыпь вверх
        ch = {2: (0, 2, 4, 7), 4: (0, 2, 3, 5), 5: (0, 3, 5, 8, 10), 6: (1, 3, 5, 6), 7: (0, 1, 2), 8: (0, 2, 5), 9: (0, 2, 4, 6), 10: (0, 2, 3, 5), 11: (0, 3, 6, 9), 12: (0, 4, 7), 13: (2, 4, 6, 9), 14: (3, 5, 7, 9), 16: (0, 2, 4), 18: (2, 4, 7, 9, 11)}[k]; v7 = {7: glass, 9: glass}.get(k, f)
        for j, c in enumerate(ch): M.add("пасть", done + .10 + .075 * j, np.asarray(v7(S[min(len(S) - 1, c)] + (12 if k in (7, 16) else 0), .8), float), .72 if k != 16 else .30, (-1) ** j * .4)
    if k == 17:
        for j, c in enumerate((93, 98, 88, 95)): M.add("пасть", done + .15 + (.0, .22, .61, 1.3)[j], glass(c, .7), .5, (-1) ** j * .3)
    if k == 15:
        for j in range(8): M.add("пасть", done + .10 + j / 9, xylo(72 + MAJOR[j], .8), .7, j / 4 - 1)
    o = M.out(); lu = loudness(o); c = M.clean["хлопки"]; n = np.array(T); per = max(np.searchsorted(n, t + 1) - np.searchsorted(n, t) for t in n); s = o.mean(1) if o.ndim > 1 else o; F = np.abs(np.fft.rfft(s)) ** 2; fr = np.fft.rfftfreq(len(s), 1 / SR); cen = float((F * fr).sum() / F.sum()); low = float(F[fr < 200].sum() / F.sum()); gaps = np.diff(np.r_[0, n, min(done, sec)]).max(); ok = c["ok"] >= (.75 if k not in (5, 15) else .55) and M.red > -5
    SND.mkdir(exist_ok=True); save(SND / f"s{k:02d}.wav", o); print(f"{k:2d} {'пройден' if ok else 'НЕТ'} чистых {c['ok']:.2f} (медиана {c['med']} дБ) слышно {len(K)} из {len(e)}, в сек до {per}, пауза до {gaps:.2f} с, {lu:.1f} LUFS, пик {np.abs(o).max():.2f}, огр {M.red:.1f}, центр {cen:.0f} Гц, низ {low:.2f}", flush=True)


if __name__ == "__main__":
    ks = list(MAPS) if sys.argv[1] == "all" else [int(q) for q in sys.argv[1:]]
    for k in ks: make(k)
