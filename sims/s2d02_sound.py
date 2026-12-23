"""Звук механик №1–10 на движке sound_kit: всю музыку выбивают удары шариков о стенку, фоновой музыки нет, хлопки — отдельно и впереди.
Без рендера: события берём из out/s2d02/ev (s2d02_events.py). Мелодии — народные и классика без авторских прав.
Запуск: python3 s2d02_sound.py <номер …>  →  out/s2d02/snd/<номер>.wav + .json с замером. Если хлопки или стуки тонут (GATE) — ошибка, а не файл."""
import os; [os.environ.setdefault(q, "1") for q in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")]      # четыре механики сразу: иначе потоки душат друг друга
import hashlib, json, math, sys, time
from pathlib import Path
import numpy as np
import autocam
from mochi_style import PORTRAIT
from sound_kit import Track, air, harmony, inflate, report, save, tune

HERE = Path(__file__).parent; ROOT = HERE / "out" / ("shorts" if PORTRAIT else "s2d02"); EV = ROOT / "ev"; OUT = ROOT / "snd"      # S2D_PORTRAIT=1 — вертикальные версии

SAKURA = "A4 A4 B4:2 | A4 A4 B4:2 | A4 B4 C5 B4 | A4 B4:.5 A4:.5 F4:2 | E4 C4 E4 F4 | E4 E4:.5 C4:.5 B3:2 | A4 B4 C5 B4 | A4 B4:.5 A4:.5 F4:2 | E4 C4 E4 F4 | E4 E4:.5 C4:.5 B3:2 | A4 A4 B4:2 | A4 A4 B4:2 | E4 F4 B4:.5 A4:.5 F4 | E4:4"
HAB = ("D5 C#5 C5:.667 C5:.667 C5:.666 | B4 Bb4 A4:1.5 A4:.5 | Ab4 G4 F4 E4:.5 F4:.5 | G4 F4 E4:2 | D5 C#5 C5:.667 C5:.667 C5:.666 | B4 Bb4 A4:1.5 A4:.5 | G4 F4 E4 D4:.5 E4:.5 | F4 E4 D4:2",
       "D4 E4 F#4:1.5 A4:.5 | F#4 E4 D4:1.5 E4:.5 | F#4 G4 A4:2")                       # «Хабанера» Бизе (1875): минорный куплет «любовь — вольная птица» и мажорный припев; один укус капкана = один такт
KING = "B3 C#4 D4 E4 F#4 D4 F#4:1 | F4 C#4 F4:1 E4 C4 E4:1 | B3 C#4 D4 E4 F#4 D4 F#4 B4 | A4 F#4 D4 F#4 A4:2 | F#4 G#4 A#4 B4 C#5 A#4 C#5:1 | D5 A#4 D5:1 C#5 A#4 C#5:1 | F#4 G#4 A#4 B4 C#5 A#4 C#5:1 | D5 A#4 D5:1 C#5:2"
DANUBE = "D4 | D4 F#4 A4 | A4:2 A5 | A5:2 F#5 | F#5:2 D4 | D4 F#4 A4 | A4:2 A5 | A5:2 G5 | G5:2 C#4 | C#4 E4 B4 | B4:2 B5 | B5:2 G5 | G5:2 C#4 | C#4 E4 B4 | B4:2 B5 | B5:2 F#5 | F#5:2 D4 | D4 F#4 A4 | D5:2 D6 | D6:2 A5 | A5:2 D4 | D4 F#4 A4 | D5:2 D6 | D6:2 B5 | B5:2"
ELISE = "E5 D#5 | E5 D#5 E5 B4 D5 C5 | A4:.75 C4 E4 A4 | B4:.75 E4 G#4 B4 | C5:.75 E4 E5 D#5 | E5 D#5 E5 B4 D5 C5 | A4:.75 C4 E4 A4 | B4:.75 E4 C5 B4 | A4:1"
BRIDE = "C5:1 F5:.75 F5:.25 F5:2 | C5:1 G5:.75 E5:.25 F5:2 | C5:1 F5:.75 Bb5:.25 Bb5:1 A5:.75 G5:.25 | F5:1 E5:.75 F5:.25 G5:2 | C5:1 F5:.75 F5:.25 F5:2 | C5:1 G5:.75 E5:.25 F5:2 | C5:1 F5:.75 A5:.25 C6:1 A5:.75 F5:.25 | D5:1 G5:.75 E5:.25 F5:2"
BRAHMS = "A4:.5 A4:.5 | C5:2 A4:.5 A4:.5 | C5:2 A4:.5 C5:.5 | F5 E5 D5 | D5 C5 G4:.5 A4:.5 | Bb4 G4 G4:.5 A4:.5 | Bb4:2 G4:.5 Bb4:.5 | E5:.5 D5:.5 C5 E5 | F5:2 F4:.5 F4:.5 | F5:2 D5:.5 Bb4:.5 | C5:2 A4:.5 F4:.5 | Bb4 C5 D5 | C5:2 F4:.5 F4:.5 | F5:2 D5:.5 Bb4:.5 | C5:2 A4:.5 F4:.5 | Bb4 A4 G4 | F4:2"
JACQUES = "C5 D5 E5 C5 | C5 D5 E5 C5 | E5 F5 G5:2 | E5 F5 G5:2 | G5:.5 A5:.5 G5:.5 F5:.5 E5 C5 | G5:.5 A5:.5 G5:.5 F5:.5 E5 C5 | C5 G4 C5:2 | C5 G4 C5:2"
CANON = "F#5 E5 | D5 C#5 | B4 A4 | B4 C#5 | D5 C#5 | B4 A4 | G4 F#4 | G4 E4 | D5 F#5 | A5 G5 | F#5 D5 | F#5 E5 | D5 B4 | D5 A5 | G5 B5 | A5 G5"
WESTMIN = "G#4 F#4 E4 B3:3 | E4 G#4 F#4 B3:3 | E4 F#4 G#4 E4:3 | G#4 E4 F#4 B3:3 | B3 F#4 G#4 E4:3"
MORNING = "G5 E5 D5 C5 D5 E5 | G5 E5 D5 C5 D5:.5 E5:.5 D5:.5 E5:.5 | G5 E5 G5 A5 E5 A5 | G5 E5 D5 C5:3"

# тема: чем звучит стенка (inst), мотив, тональность (0 — до), минор, такт, затакт, темп (в начале, под конец), комната с, набор хлопков, сколько звенит удар (густо, редко), подпись
TH = {
    1: dict(name="LOVE TRAP", inst="pizz", tune=tune(HAB[0]), key=2, minor=True, bar=4, bpm=(140, 190), room=1.3, bed="rice", pop="рот", tau=(.15, .42), cap="струна челюсти · «Хабанера» из «Кармен» · «пом-блоп» изо рта"),
    "katana": dict(name="KATANA", inst="bamboo", tune=tune(SAKURA), key=9, minor=True, bar=4, bpm=(104, 144), room=1.5, bed="rice", pop="клинок", tau=(.11, .30), cap="бамбуковое кольцо · «Сакура, сакура» · сухой «чпок»"),
    2: dict(name="HYDRAULIC PRESS", inst="steel", tune=tune(KING, .5, up=-7), key=4, minor=True, bar=4, bpm=(92, 164), room=1.4, bed="beads", pop="пупырка", tau=(.14, .55), cap="железное кольцо · «В пещере горного короля» · пузырчатая плёнка"),
    3: dict(name="BLENDER", inst="crystal", tune=tune(DANUBE), key=2, minor=False, bar=3, pickup=1, bpm=(156, 208), room=1.5, bed="stick", pop="брызги", tau=(.16, .60), cap="стеклянная чаша · «Голубой Дунай» · капли"),
    4: dict(name="GIANT GEAR", inst="musicbox", tune=tune(ELISE, .25, up=12), key=9, minor=True, bar=1.5, pickup=.5, bpm=(56, 78), room=1.0, bed="beads", pop="защёлка", tau=(.12, .50), cap="латунный венец · «К Элизе» · щёлк-поп"),
    5: dict(name="WEDDING ROAD", inst="bell", tune=tune(BRIDE), key=5, minor=False, bar=4, bpm=(104, 132), room=1.8, bed="stick", pop="чмок", tau=(.22, .70), cap="колокольчики гостей · «Свадебный хор» · липкий «чмок»"),
    6: dict(name="CRYSTAL GEODE", inst="litho", tune=tune(BRAHMS), key=5, minor=False, bar=3, pickup=1, bpm=(116, 156), room=2.0, bed="stick", pop="скол", tau=(.16, .60), cap="каменная стенка · «Колыбельная» Брамса · треск скорлупы"),
    7: dict(name="TRIANGLE ESCAPE", inst="xylo", tune=tune(JACQUES, up=7), key=7, minor=False, bar=4, bpm=(112, 156), room=.8, bed="rice", pop="пробка", tau=(.09, .22), cap="деревянные стенки · «Братец Яков» · пробки"),
    8: dict(name="POLYGON TO CIRCLE", inst="harp", tune=tune(CANON), key=2, minor=False, bar=2, bpm=(84, 132), room=1.8, bed="stick", pop="грань", tau=(.30, .62), cap="сторона — струна · «Канон» Пахельбеля · щёлкает новая грань"),
    9: dict(name="CIRCLE ESCAPE", inst="clock", tune=tune(WESTMIN), key=4, minor=False, bar=6, bpm=(112, 160), room=1.6, bed="rice", pop="люк", tau=(.20, .80), cap="бой часов · «Вестминстер» · «бульк» из дырки"),
    10: dict(name="CLIMB THE FALLEN", inst="kalimba", tune=tune(MORNING, up=-3), key=9, minor=False, bar=6, bpm=(168, 226), room=1.6, bed="sugar", pop="росток", tau=(.14, .45), cap="калимба-ступенька · «Утро» Грига · родился — «плип»"),
}
GATE = {"хлопки": (6.0, .85), "стуки": (6.0, .85), "гуща": (3.0, .70)}                               # во сколько раз звук громче всего остального: обычно ≥ 6 дБ и не меньше чем у 85 % — явно (≥ 3 дБ)


class Ev:
    """События механики + удобства: прогресс 0..1, удары о стенку (wt, wx, wp) отдельно от прочих событий."""

    def __init__(s, k):
        z = np.load(EV / f"{k}.npz"); s.t, s.kind, s.x, s.z, s.p = z["t"], z["kind"], z["x"], z["z"], z["p"]; s.nt, s.n, s.T0, s.HV0 = z["nt"], z["n"].astype(float), float(z["T0"]), float(z["HV0"])
        s.wt, s.wx, s.wp = (z[q] for q in ("wt", "wx", "wp")) if "wt" in z.files else (np.zeros(0),) * 3
        s.bt, s.bx, s.by, s.bk = (z[q] if q in z.files else np.zeros(0) for q in ("bt", "bx", "by", "bk"))      # каждый новый шар: когда, где, как родился
        s.burst, s.done, s.tr = float(z["t_burst"]), float(z["t_done"]), float(z["t_tr"]); s.peak = s.burst if s.burst > 0 else s.done; s.end = math.ceil((s.tr + autocam.LOOP) * autocam.VFPS - 1e-6) / autocam.VFPS if PORTRAIT else s.tr + 1.2      # Shorts: ровно длина ролика вместе с возвратом к первому кадру
        a, b = max(2.0, s.n[0]), np.interp(s.peak, s.nt, s.n); s._lg = np.clip(np.log(np.maximum(s.n, 2) / a) / max(.1, math.log(b / a)), 0, 1)
        for kd in np.unique(s.kind): m = s.kind == kd; s.p[m] = np.clip(s.p[m] / max(1e-6, np.percentile(s.p[m], 95)), 0, 1.2)     # силу — к шкале 0..1 внутри вида

    ymid = 880.0 if PORTRAIT else 540.0

    def prog(s, t): return float(np.interp(t, s.nt, s._lg, left=0.0))
    def of(s, *kinds): return np.where(np.isin(s.kind, kinds))[0]

    def born(s):
        """Кадры, где шаров стало больше: рождение видно, но отдельным событием не записано (№7, №9)."""
        i = np.where(np.diff(s.n) > 0)[0] + 1; return s.nt[i], np.minimum(1.0, np.diff(s.n)[i - 1] / 10)


# ---------------- музыка из ударов ----------------
def music(T, e, th, t=None, x=None, p=None, until=1e9, skip=(), gain=1.0, low=.30, t0=None):
    """Вся музыка механики. Редкие удары: каждый удар о стенку — следующая нота мотива. Частые: из них берём тот, что попал в ритм.
    Нота звучит в сам момент удара и с той стороны, где он был; удар послабее — тише. Возвращает now(t) → (когда, нота, бас)."""
    if t is None: t, x, p = e.wt, e.wx, e.wp
    t0 = e.T0 - .3 if t0 is None else t0; o = np.lexsort((-p, t)); t, x, p = t[o], x[o], p[o]; ok = (t >= t0) & (t <= until) & np.r_[True, np.diff(t) > 1e-4]
    for a, b in skip: ok &= (t < a) | (t > b)
    t, x, p = t[ok], x[ok], p[ok]; T.wall = (t, x, p); tn, bar, pk = th["tune"], th["bar"], th.get("pickup", 0); ch = harmony(tn, bar, th["key"], th["minor"], pk); rise = th.get("rise", ((.30, 2), (.55, 4), (.80, 7))); nb = max(1, int(round((sum(d for _, d in tn) - pk) / bar)))
    rate = lambda q: np.searchsorted(t, q + .5) - np.searchsorted(t, q - .5); out = []; i = 0; beat = -pk; k = 0; g = None; tr = 0
    while k < len(t):
        m, d = tn[i]; strong = abs(beat % bar) < 1e-6 or i == 0; q = e.prog(t[k]); step = d * 60 / (th["bpm"][0] + (th["bpm"][1] - th["bpm"][0]) * q)
        if strong: tr = max([v for a, v in rise if q >= a], default=0)
        if m is not None:
            j = k
            if g is not None and rate(t[k]) >= 9:                              # ударов много: ближайший к доле; пусто — мелодия ждёт удара
                lo, hi = max(k, int(np.searchsorted(t, g - min(.05, .15 * step)))), int(np.searchsorted(t, g + max(.10, .25 * step))); c = np.arange(lo, hi); j = int(c[np.argmin(np.abs(t[c] - g) - .012 * np.minimum(p[c], 1))]) if len(c) else lo
                if j >= len(t): break
            out.append((j, m + tr, strong, int(max(0, beat) // bar) % nb, tr)); g = (g if g is not None and abs(t[j] - g) < .06 else t[j]) + step; k = int(np.searchsorted(t, t[j] + .11))
        elif g is not None: g += step
        i += 1; beat += d
        if i == len(tn): i = 0; beat = -pk if pk else 0.0
    ta = np.array([t[q[0]] for q in out] + [until if until < 1e8 else e.end]); lo_, hi_ = th["tau"]; hist = [(-1.0, 60 + th["key"], th["key"])]
    for n, (j, m, strong, b, tr) in enumerate(out):
        gap = ta[n + 1] - ta[n]; a = gain * (1.0 if strong else .84) * (.80 + .22 * min(1.0, p[j])); root = ch[min(b, len(ch) - 1)][0] + tr; T.knock(t[j], th["inst"], m, a, x[j], min(hi_, max(lo_, .8 * gap))); (strong or gap > .25) and T.low(t[j], root + 36 if strong else m, low * (1.5 if strong else .8), x[j], 100 if strong else 60); hist.append((t[j], m, root))
    T.used = {q[0] for q in out}; T.notes = len(out); ht = np.array([h[0] for h in hist]); return lambda q: hist[max(0, int(np.searchsorted(ht, q + 1e-6)) - 1)]


# рисунок хлопков между двумя соседними нотами: доли промежутка; «big» — один низкий и большой, () — передышка, слышно только стенку
SOFT = [(.5,), (.34, .67), (.5,), (.5, .75), "big", (.34, .67), (), (.5, .63, .76)]
BUSY = [(.34, .67), (.5, .75), (.27, .5, .75), (.34, .67), "big", (.5, .63, .76), (.34, .67), (), (.5, .75), (.27, .5)]
MEL = (0, 3, -2, 5, 1, -4, 4, 2)
# ноты идут часто — хлопок не в каждой паузе, а рисунком из восьми (x — хлопок): ровное «тик-так» снова стало бы фоном; чем полнее круг, тем гуще
MASK = ["x..x..x.", "x...x.x.", "..x..xx.", "x.xx....", "x..x..xx", ".xx..x.x", "x.xx.x..", "xx..x.x.", "x.xx.xx.", "xx.xx..x", ".xx.xx.x", "xxx.x.x."]


def groove(T, e, th, now, t, x, p, name, until=1e9, sem=(-3, 5), burst=2, skip=(), gain=1.0, side=1.0, t0=None, echo=True, sung=None):
    """Хлопки (t, x, p — настоящие деления) и тихие призвуки стенки — между нотами, никогда не поверх них.
    Пока делений мало, хлопает каждое: «поп-поп», один стал двумя. Когда их сотни, из них берутся те, что попадают в рисунок:
    один, пара, горсть, большой низкий, передышка (sung — отметить их: остальным хлопок даст every()). Чем мельче шары, тем выше хлопок. Остальные удары о стенку — тихие призвуки на нотах аккорда."""
    t0 = e.T0 - .3 if t0 is None else t0; until = min(until, e.end); cut = lambda v: np.logical_and.reduce([(v >= t0) & (v <= until)] + [(v < a) | (v > b) for a, b in skip]); o = np.argsort(t, kind="stable"); t, x, p = t[o], x[o], p[o]; ok = cut(t); t, x, p = t[ok], x[ok], p[ok]; ids = o[ok]
    wt, wx, _ = T.wall; free = np.array([j not in T.used for j in range(len(wt))], bool) & cut(wt) if len(wt) else np.zeros(0, bool); fw, fx = wt[free], wx[free]; on = np.array(sorted(v for v in T.on if t0 < v < until)); walls = [t0, *on, until]; out = []; n = c = 0; tri = (0, 3 if th["minor"] else 4, 7)
    for a_, b_ in skip: walls = [v for v in walls if not a_ < v < b_] + [a_, b_]
    walls = sorted(set(walls)); near = lambda arr, v, d: (lambda j: j if len(arr) and abs(arr[j] - v) <= d else None)(int(np.argmin(np.abs(arr - v))) if len(arr) else 0)
    def P(v, X, s, g, j=None):
        X = float(np.clip(X * side, -1, 1)); T.pop(v, name, g * gain, X, s); out.append(v)
        if sung is not None and j is not None: sung[ids[j]] = True
    def W(v, X, g):
        nonlocal c
        _, m, root = now(v); q = [w for w in (root + 12 * k + i for k in range(2, 8) for i in tri) if m - 14 <= w <= m - 3]; c += 1; T.knock(v, th["inst"], q[(0, 2, 1, 3, 2, 1)[c % 6] % len(q)], g, X, min(.16, th["tau"][0]), tag="призвук", keep=False)
    for a, b in zip(walls[:-1], walls[1:]):
        if any(a >= u - 1e-9 and b <= v + 1e-9 for u, v in skip): continue
        L = b - a; i = np.arange(np.searchsorted(t, a - 1e-6), np.searchsorted(t, b - 1e-6)); q = e.prog(a); base = sem[0] + (sem[1] - sem[0]) * q; u = np.unique(np.round(t[i], 2)); w = np.arange(np.searchsorted(fw, a + .075), np.searchsorted(fw, b - .06))
        if len(u) <= max(2, 4.5 * L):                                           # мало делений — слышно каждое
            last = -9.0; mine = []
            for j in i:
                if t[j] - last < .10 or (q > .3 and min(t[j] - a, b - t[j]) < .05): continue
                nx = min([b] + [v for v in t[i] if v > t[j] + .10]) - t[j]; s = base + MEL[n % 8]; n += 1; last = t[j]; mine.append(t[j]); P(t[j], x[j], s, 1.0, j)
                if burst >= 2 and nx > .13: P(t[j] + .066, x[j] + .15, s + 4, .86); mine.append(t[j] + .066)
                if burst >= 3 and nx > .19: P(t[j] + .125, x[j] - .2, s + 7, .74); mine.append(t[j] + .125)
            if echo and len(w) and L > .42:                                     # призвук — не чаще одного на паузу и только в длинной: сплошной ряд — это уже фон
                j = w[int(np.argmin(np.abs(fw[w] - a - .55 * L)))]
                if all(abs(fw[j] - v) > .07 for v in mine): W(fw[j], fx[j], .40)
            continue
        k = 1 if L < .62 else int(round(L / .46)); l = L / k
        for z in range(k):
            a0 = a + z * l; pat = (SOFT if q < .45 else BUSY); pat = pat[n % len(pat)]
            if l < .27: hit_ = MASK[4 * min(2, int(q * 3)) + (n // 8) % 4][n % 8] == "x"; pat = () if not hit_ else "big" if n % 16 == 0 else (.5,)
            big = pat == "big"; pat = (.5,) if big else pat; s = base + MEL[n % 8] - 6 * big; n += 1; busy = [(a0, 0)]
            for y, f in enumerate(pat):
                j = near(t[i], a0 + f * l, min(.065 if q < .45 else .04, .2 * l))
                if j is not None: P(t[i][j], x[i][j], s + 3 * y, 1.18 if big else 1.0 - .11 * y, i[j]); busy.append((t[i][j], 1))
            if echo and l >= .34 and n % 3 == 0:
                j = near(fw[w], a0 + .25 * l, .04)
                if j is not None and all(abs(fw[w][j] - v) > .07 for v, h in busy if h): W(fw[w][j], fx[w][j], .38)
    T.popt.sort(); return out


def every(T, e, sung, name, sem=(-3, 5), low=0.0, **k):
    """Каждый родившийся шарик — свой хлопок, без пропусков (приказ пользователя 23.12.2026). Те, что отмечены в sung, уже прозвучали отдельно и ведут рисунок;
    остальные — все до одного — ложатся гущей вокруг них. Чем полнее круг и чем выше на экране, тем выше звук. Рождения одного шага расчёта рассыпаны
    по этому шагу (1/180 с): иначе сотня хлопков в один момент сливается в один."""
    i = np.where(~sung)[0]; t, y = e.bt[i], e.by[i]; q = np.interp(t, e.nt, e._lg); T.made += int(sung.sum()); T.crowd(t + T.rg.uniform(0, 1 / 180, len(t)), e.bx[i], name, sem[0] + (sem[1] - sem[0]) * q + 2.0 * np.clip((e.ymid - y) / 700, -1, 1) + np.broadcast_to(low, sung.shape)[i], **k)


def each(T, e, th, now, name, until, skip=(), sem=(-3, 5), pair=0.0, burst=2, side=1.0, gain=1.0):
    """Всё вместе: часть рождений ведёт рисунок громко и отдельно (groove), остальные — все до одного — вокруг них (every), редкие тихие отзвуки стенки (echoes)."""
    sung = np.zeros(len(e.bt), bool); groove(T, e, th, now, e.bt, e.bx, np.ones(len(e.bt)), name, until=until, skip=skip, sem=sem, burst=burst, side=side, gain=gain, echo=False, sung=sung); every(T, e, sung, name, sem=sem, pair=pair, g=gain); echoes(T, e, th, now, until, skip)


def solo(T, e, i, n, gap=.042):
    """Кто из рождений i прозвучит отдельно и громко: не больше n, ровно по всей длине, не ближе gap друг к другу и не поверх ноты."""
    o = []; last = -9.0
    for q in i[np.unique(np.linspace(0, len(i) - 1, n).round().astype(int))] if len(i) else []:
        if e.bt[q] - last >= gap and off(T, e.bt[q]): o.append(int(q)); last = e.bt[q]
    return o


def echoes(T, e, th, now, until, skip=()):
    """Остальные удары о стенку — тихие призвуки на нотах аккорда, и только в длинных паузах, где почти никто не лопается."""
    wt, wx, _ = T.wall; on = np.array(sorted([e.T0 - .3, *T.on, until])); tri = (0, 3 if th["minor"] else 4, 7); n = 0; busy = np.sort(np.r_[e.bt, T.popt])
    for a, b in zip(on[:-1], on[1:]):
        if b - a <= .42 or any(a < v and b > u for u, v in skip): continue
        c = [j for j in range(int(np.searchsorted(wt, a + .075)), int(np.searchsorted(wt, b - .06))) if j not in T.used and np.searchsorted(busy, wt[j] + .07) == np.searchsorted(busy, wt[j] - .07)]
        if not c: continue
        j = c[int(np.argmin(np.abs(wt[c] - a - .55 * (b - a))))]; _, m, root = now(wt[j]); q = [w for w in (root + 12 * k + i for k in range(2, 8) for i in tri) if m - 14 <= w <= m - 3]; n += 1; T.knock(wt[j], th["inst"], q[(0, 2, 1, 3, 2, 1)[n % 6] % len(q)], .40, wx[j], min(.16, th["tau"][0]), tag="призвук", keep=False)


def bubbles(T, e, th, now, i, name, **k): return groove(T, e, th, now, e.t[i], e.x[i], e.p[i], name, **k)


def boom(T, e, th, now, tb, layers=(), run=7):
    """Взрыв: «вдох» → тёплый удар → живые слои → лавина хлопков вверх; перелив играют шары, долетевшие до края экрана."""
    T.breath(tb); _, m, root = now(tb - .2); T.low(tb, root + 36, .95, 0, 260); T.low(tb + .012, root + 43, .5, 0, 200); wt = T.wall[0] if hasattr(T, "wall") else np.zeros(0); wt = e.wt if hasattr(e, "wt") and len(e.wt) else wt
    for kind, g, sm in layers: T.fol(tb + .004, kind, g, 0, sm, wet=.4, keep=True)
    ch = harmony(th["tune"], th["bar"], th["key"], th["minor"], th.get("pickup", 0))[0]; lad = sorted({12 * o + (v + root - ch[0]) % 12 for o in range(4, 8) for v in ch}); lad = [v for v in lad if m - 5 <= v <= m + 24][:run]
    for a, v in enumerate(lad):                                                 # по очереди: шар о край — нота, шар лопнул — хлопок; всё выше
        t = tb + .15 + .124 * a; j = int(np.argmin(np.abs(wt - t))) if len(wt) else -1; t = float(wt[j]) if j >= 0 and abs(wt[j] - t) < .04 else t; T.knock(t, th["inst"], v, .95 * (1 - a / 24), .8 * math.sin(a * 1.1), .24, wet=.4); T.pop(t + .062, th["pop"], .80 * (1 - a / 26), -.8 * math.sin(a * 1.3), -5 + 1.8 * a)
    T.popt.sort(); T.on.sort()


def off(T, t, d=.062):
    """Рядом с этим моментом стенка не звучит — посторонний звук не ляжет поверх ноты."""
    return not any(abs(v - t) < d for v in T.on)


def drop(T, e):
    """Пара прыгнула в круг и летит до первой стенки: вместо пустоты — её сердце «тук-тук»."""
    a = min([t for t in T.on if t > e.T0 + .1], default=e.T0); t = e.T0 + .34
    while t < a - .28: T.low(t, 43, .50, 0, 90); T.low(t + .17, 41, .34, 0, 80); t += .62


def quiet(tb): return ((tb - .16, tb + 1.0),)                                   # вокруг взрыва мелодия и хлопки молчат: там звучит он сам


# ---------------- механики ----------------
def chomp(T, t, p, m, ratchet=True):
    """Хлоп капкана: три щелчка пружины → зубы, дерево о дерево, тёплый удар. Мягко: не пугает, а «ставит точку»."""
    if ratchet: [T.fol(t - d, "tick", .07 + .03 * a, 0, -7 + 3 * a, bright=.7) for a, d in enumerate((.21, .13, .06))]
    T.fol(t, "wood", .16 * p, 0, -6, bright=.6, keep=True); T.fol(t + .004, "cork", .11 * p, 0, -6, keep=True); T.low(t, m, .85 * p, 0, 130)


def s1(T, e, th):
    """Капкан: хлоп челюстей — сильная доля, шарики вылетают изо рта «пом-блоп-блоп» всё выше, падают на челюсти и кольцо — и выбивают «Хабанеру»."""
    sn, ch, op, out = (e.of(q) for q in ("snap", "chew", "open", "out")); one = lambda q: float(e.t[e.of(q)[0]]); suck, bub, hush, pop, hrt = (one(q) for q in ("suck", "bubble", "hush", "pop", "heart")); B = np.r_[e.t[sn][1:12], suck]; gulp = float(e.t[sn][12]); rg = T.rg
    ok = np.ones(len(e.wt), bool)
    for t in e.t[sn]: ok &= (e.wt < t - .02) | (e.wt > t + .09)                  # касание закрывающихся зубов — это сам хлоп
    t = np.r_[e.wt[ok], B[:-1]]; x = np.r_[e.wx[ok], np.zeros(len(B) - 1)]; p = np.r_[e.wp[ok], np.full(len(B) - 1, 2.0)]; now = music(T, e, th, t, x, p, until=e.done - .1, skip=[(suck - .05, pop + .9)] + [(a + .26, min(b - .05, a + .70)) for a, b in zip(B[:-1], B[1:])], low=.26)
    for j, (a, z) in enumerate(zip(B[:-1], B[1:])):
        chomp(T, a, .85 + .03 * j, now(a)[2] + 36); v = (e.bt >= a) & (e.bt < (z if j < len(B) - 2 else suck + .3)); q = e.prog(a)
        i = np.where(v & (e.bk == 0))[0]; T.crowd(e.bt[i], e.bx[i], "рот", -9 + 3 * q, g=.80, dark=2600)                                             # сомкнулись зубы: каждый съеденный хрустнул внутри, глухо
        i = np.where(v & (e.bk == 1))[0]; r = -5 + 9 * np.arange(len(i)) / max(1, len(i) - 1) + 4 * q; c = solo(T, e, i, 10)                          # вылетают: каждый — «блоп», всё выше и выше
        for y, u in enumerate(c): T.pop(e.bt[u], "рот", .92 + .02 * y, e.bx[u] * .9 + .25 * (-1) ** y, r[u - i[0]] if len(i) == i[-1] - i[0] + 1 else np.interp(e.bt[u], e.bt[i], r))
        k = ~np.isin(i, c); T.made += len(c); T.crowd(e.bt[i[k]], e.bx[i[k]], "рот", r[k], spread=2.4)
    busy = np.sort(e.bt)
    for j, (a, z) in enumerate(zip(B[:-1], B[1:])):                             # шарики зависли в воздухе, пасть ждёт: стучит сердечко-приманка, пружина взводится всё быстрее — пока ударов мало, это и есть напряжение перед укусом
        a0, z0 = a + .74, z - .26; near = lambda u, d: any(abs(v - u) < d for v in T.on + T.popt) or np.searchsorted(busy, u + d) > np.searchsorted(busy, u - d)
        if z0 - a0 < .3 or sum(a0 < v < z0 for v in T.on) > 2: continue
        n = max(3, int((z0 - a0) / .10))
        for y in range(n):
            u = a0 + (z0 - a0) * (1 - (1 - y / n) ** 1.7)
            if not near(u, .06): T.fol(u, "tick", .10 + .07 * y / n, .25 * (-1) ** y, -8 + 6 * y / n, bright=.7)
        for y in range(1 + int(z0 - a0 > .62)): u = a0 + .02 + .46 * y; T.low(u, 43, .50, 0, 90); T.low(u + .16, 41, .34, 0, 80)
    for i in ch:
        t = e.t[i]
        if t > 2 and (t > suck or off(T, t, .09)): T.fol(t, "slime", (.14 if off(T, t, .20) else .07) if t < gulp else .24, .15 * (-1) ** int(i), -3 + 2 * e.prog(t), bright=.7)                                                                            # жуёт: «ням-ням»
    for i in op[1:]: off(T, e.t[i]) and T.fol(e.t[i], "bounce", .13, 0, -4 + 5 * e.prog(e.t[i]))                                                                                                                  # распахнулся: «боинг»
    echoes(T, e, th, now, suck); d = gulp - suck; T.put(suck, air(d + .02, 240, 2100) * np.linspace(.15, 1, int((d + .02) * 48000)) ** 1.4, .055, 0, .2, prio=1.0, tag="вихрь", keep=True)   # втягивает: шарики летят всё быстрее и выше
    i = np.where(e.bk == 2)[0]; r = -7 + 18 * np.clip((e.bt[i] - suck) / d, 0, 1); c = solo(T, e, i, 18); k = ~np.isin(i, c); T.made += len(c); T.crowd(e.bt[i[k]], np.sin(np.arange(k.sum()) * 1.9) * .8, "рот", r[k], g=.85)      # каждый втянутый — свой «ап», всё выше
    for a, u in enumerate(c): T.pop(e.bt[u], "рот", .75 + .02 * a, .7 * math.sin(a * 1.9), float(np.interp(e.bt[u], e.bt[i], r)))
    chomp(T, gulp, 1.05, 43, False); T.fol(gulp + .05, "gulp", .50, 0, -2, wet=.2, keep=True); T.put(bub, inflate(hush - bub, 55, 71), .10, 0, .3, prio=1.0, tag="надув", keep=True)           # проглотил всех и надувает пузырь; внутри две волны деления
    for w, a in enumerate(e.of("split")):                                       # в пузыре делится каждый: две волны, обе вверх
        z = e.t[e.of("split")[1]] if w == 0 else 1e9; i = np.where((e.bk == 3) & (e.bt >= e.t[a] - .05 * (w == 0) - .02) & (e.bt < z - .02))[0]; r = -4 + 4 * w + 11 * np.linspace(0, 1, len(i)); c = solo(T, e, i, 14); k = ~np.isin(i, c); T.made += len(c); T.crowd(e.bt[i[k]], np.clip(e.bx[i[k]] * 1.8, -1, 1), "рот", r[k], spread=2.6)
        for y, u in enumerate(c): T.pop(e.bt[u], "рот", .95 - .02 * y, (.15 + .055 * y) * (-1) ** y, float(np.interp(e.bt[u], e.bt[i], r)))
    T.made += int((e.bt < B[0]).sum())                                          # самый первый укус — в хуке: хруст и два «блопа» там уже поставлены
    F = dict(th, inst="lovebox", tune=tune("G5 A5 B5 D6"), key=7, minor=False); boom(T, e, F, lambda t: (t, 67, 7), pop, (("cork", .36, -6), ("slime", .14, -6), ("chime", .06, 0))); T.breaths[-1] = (pop, min(.30, pop - hush))
    for a in range(9): T.knock(hrt + .06 + .085 * a, "lovebox", (67, 71, 74, 79, 83, 86, 91, 95, 98)[a], .55 * (1 - a / 24), (.1 + .1 * a) * (-1) ** a, .40, wet=.5, tag="призвук")            # шары по очереди встают на место: волна цвета, сердце
    T.fol(hrt + .06, "chime", .12, 0, 0, wet=.5, keep=True); T.low(hrt + .05, 43, .55, 0, 200); T.fol(hrt + .55, "bounce", .18, 0, -6); T.fin = F; return now                                 # капкан влюбился: выглянул


def s_katana(T, e, th):
    """Катана: шар ударился о бамбук — нота «Сакуры»; каждый разрезанный шар — свой «чпок-чпок», один стал двумя."""
    now = music(T, e, th, until=e.done, skip=quiet(e.burst)); each(T, e, th, now, "клинок", e.done, quiet(e.burst), pair=.066)
    for a in range(8): T.put(e.T0 + .15 + .714 * a, air(.34, 700, 2600, .7, a) * np.hanning(int(.34 * 48000)), .055 * (1 - a / 10), .7 * (-1) ** a, .1, prio=.1, tag="взмах")                 # клинок проходит круг: лёгкий взмах, пока шаров мало
    boom(T, e, th, now, e.burst, (("stone", .40, -4), ("cork", .36, -3), ("blade", .07, 0))); return now


def s2(T, e, th):
    """Пресс: плита давит — «пр-р-хлоп», каждая пупырка лопается сама; стенка отвечает нотами в паузах между нажатиями."""
    t = e.bt; g = np.r_[0, np.where(np.diff(t) > .15)[0] + 1, len(t)]; run = [(float(t[a]), float(t[b - 1]), a, b) for a, b in zip(g[:-1], g[1:])]; sung = np.zeros(len(t), bool); low = np.zeros(len(t))
    now = music(T, e, th, until=e.done, skip=quiet(e.burst) + tuple((a0 - .05, max(b0 + .05, a0 + .046 * min(5, 1 + round(math.log2(b - a + 1))) + .02)) for a0, b0, a, b in run))
    for j, (a0, b0, a, b) in enumerate(run):                                    # один ход плиты: «пр-р-хлоп» — до пяти сочных хлопков подряд, а вокруг них лопаются все остальные
        q = e.prog(a0); n = min(5, b - a, 1 + round(math.log2(b - a + 1))); low[a:b] = -4.0 * np.linspace(0, 1, b - a)      # плита идёт вниз — и звук сползает вниз
        if abs(a0 - e.burst) > .2:
            for i, u in enumerate(a + np.linspace(0, b - a - 1, n).round().astype(int)): sung[u] = True; T.pop(a0 + .046 * i, "пупырка", (.96 - .05 * i) if i < n - 1 else 1.08, np.clip(e.bx[u] * .8 + .4 * (-1) ** (i + j) * (i > 0), -1, 1), -3 + 7 * q + (0, 4, 1, 6, 3)[(i * 2 + j) % 5] - 5 * (i == n - 1))      # последний — самый сочный и низкий
    d = np.zeros(len(t))
    for a0, b0, a, b in run:                                                    # каждый раздавленный шар даёт двоих: первый хлопает сразу, второй вдогонку; большой ряд рассыпается «пр-р-р»
        if b - a > 4: d[a:b] = T.rg.uniform(0, min(.045, .0011 * (b - a)), b - a)
        else: d[a:b] = .05 * (np.arange(b - a) // 2)
    e.bt = t + d; every(T, e, sung, "пупырка", (-2, 5), low, spread=3.6); e.bt = t; echoes(T, e, th, now, e.done, quiet(e.burst))
    for i in e.of("thump"):                                                     # плита легла: глубокий мягкий «тум»
        if abs(e.t[i] - e.burst) > .3: T.low(e.t[i], now(e.t[i])[2] + 36, .62, 0, 140); off(T, e.t[i]) and T.fol(e.t[i], "wood", .09, 0, -9, bright=.5, keep=True)
    for i in e.of("hiss")[:7]: T.fol(e.t[i], "hydro", .03, 0, -2, wet=.2, bright=.35)
    T.popt.sort(); boom(T, e, th, now, e.burst, (("plate", .16, -7), ("cork", .45, -4), ("hydro", .07, -3))); return now


def s3(T, e, th):
    now = music(T, e, th, until=e.done, skip=quiet(e.burst)); bubbles(T, e, th, now, e.of("chop"), "брызги", until=e.done, skip=quiet(e.burst), burst=3, sem=(-4, 4))
    boom(T, e, th, now, e.burst, (("cup", .26, -3), ("ice", .30, -6), ("slime", .30, -5))); return now


def s4(T, e, th):
    now = music(T, e, th, until=e.done, skip=quiet(e.burst)); bubbles(T, e, th, now, e.of("split"), "защёлка", until=e.done, skip=quiet(e.burst), sem=(-4, 3))
    for i in e.of("grow"): t = e.t[i]; T.fol(t, "tick", .09, e.x[i], -8); T.fol(t + .07, "tick", .07, e.x[i], -6)                                                                            # шестерня подросла: два щелчка храповика
    boom(T, e, th, now, e.burst, (("tick", .36, -12), ("plate", .14, -5), ("chime", .07, 0))); return now


def s5(T, e, th):
    """Стенки нет: гость влетел в шар и прилип — это и есть стук; ноты — на одних гостях, «чмок» — на других."""
    st, pr, big = e.of("stick", "pairstick"), e.of("prop"), e.of("prop_big"); c = e.of("chapel"); tc = float(e.t[c[0]]) if len(c) else e.done; now = music(T, e, th, e.t[st], e.x[st], np.minimum(1.0, e.p[st]), until=e.done, skip=quiet(tc)); on = np.array(T.on); st = st[np.min(np.abs(e.t[st][:, None] - on[None]), 1) > .05]; bubbles(T, e, th, now, st, "чмок", until=e.done, skip=quiet(tc), side=2.5, burst=1)
    for i in pr: off(T, e.t[i]) and T.fol(e.t[i], "wood", .09, e.x[i], -3); T.low(e.t[i], now(e.t[i])[1], .30, 0, 90)
    for i in big: a = e.t[i] + (0 if off(T, e.t[i]) else .075); T.fol(a, "bounce", .20, e.x[i], -4); T.fol(a + .02, "plate", .05, e.x[i], 0); T.low(e.t[i], now(e.t[i])[2] + 36, .5, 0, 140)
    if len(c): boom(T, e, th, now, tc, (("stone", .28, -5), ("sticky", .18, -6), ("chime", .12, -2)))
    return now


def s6(T, e, th):
    tb = e.done + .5; now = music(T, e, th, until=e.done, low=.26); bubbles(T, e, th, now, e.of("split"), "скол", until=e.done, sem=(-3, 5)); t = e.T0 + .4     # сердце малыша внутри яйца: «тук-тук», всё чаще
    while t < e.done + .4: q = e.prog(t); T.low(t, 43, .16 + .14 * q, 0, 80); T.low(t + .19, 41, .11 + .10 * q, 0, 70); t += 60 / (56 + 44 * q)
    boom(T, e, th, now, tb, (("stone", .5, -3), ("plate", .16, -2), ("chime", .09, 0))); return now


def escape(T, e, th, name, small):
    """Побег (№7, №9): стук о стенки — музыка, вылетел — большой хлопок, внутри родились новые — маленькие, повыше."""
    now = music(T, e, th, until=e.done); big = bubbles(T, e, th, now, e.of("escape"), name, until=e.done, burst=1, sem=(-4, 2)); bt, bp = e.born(); far = np.array([min((abs(b - v) for v in big), default=9) for b in bt]); ok = far > .25
    groove(T, e, th, now, bt[ok], .5 * np.sin(bt[ok] * 9), bp[ok], name, until=e.done, burst=3, sem=(small, small + 4), gain=.80, echo=False); return now


def s7(T, e, th): now = escape(T, e, th, "пробка", 7); boom(T, e, th, now, e.done, (("cork", .5, -5), ("wood", .34, -7), ("slime", .2, -4))); return now


def s8(T, e, th):
    """Один шар, стенок всё больше: сторона — струна. Чем больше сторон, тем полнее аккорд в самом ударе; следом щёлкает новая грань."""
    b = e.of("bounce"); now = music(T, e, th, e.t[b], e.x[b], np.full(len(b), .8), until=e.done + .1, low=.42)
    hit = sorted({now(v + .001) for v in e.t[b]})                               # каждая нота — один раз, даже если стенок под конец касаются чаще, чем поёт мелодия
    for n, (t, m, root) in enumerate(hit):
        q = e.prog(t); gap = (hit[n + 1][0] if n + 1 < len(hit) else e.done) - t; [T.knock(t + .011 * (j + 1), "harp", m + v, .40, .5 * (-1) ** j, .45, wet=.35) for j, v in enumerate((-12, -5, 4, 7)[: 1 + int(3.2 * q)])]; T.fol(t, "bounce", .07, 0, 4 - 7 * q, keep=True)
        if t < e.done - .2 and gap > .16:                                       # встала новая сторона: «щёлк», а в длинной паузе ещё «поп» малыша — он подрос
            a = min(.24, .5 * gap); T.pop(t + a, "грань", 1.25, -.6 * math.sin(n * 1.3), -4 + 8 * q)
            if gap > .55: T.pop(t + a + .085, "грань", 1.0, .6 * math.sin(n * 1.3), -4 + 8 * q + (5, 3, 7)[n % 3])
    boom(T, e, th, now, e.done, (("cup", .14, 0), ("bounce", .3, -5), ("chime", .12, 0))); return now


def s9(T, e, th):
    now = escape(T, e, th, "люк", 8); t = math.ceil(e.T0); n = 0                 # часы: тик — так, пока шаров мало; дальше время слышно по самим ударам
    while t < e.done and e.prog(t) < .55: T.fol(t, "tick", .075 * (1 - e.prog(t)), .5 * (-1) ** n, -3 if n % 2 else 1, spread=.4, bright=.6); t += .5; n += 1
    boom(T, e, th, now, e.done, (("cork", .42, -5), ("cup", .18, -4), ("chime", .10, 0))); return now


def s10(T, e, th):
    hop, out = e.of("pairhop"), e.of("out"); tb = float(e.t[out[-1]]) if len(out) else e.done; now = music(T, e, th, until=tb - .1); bubbles(T, e, th, now, e.of("born"), "росток", until=tb - .1, sem=(-3, 6), burst=1)
    for i in hop: T.fol(e.t[i], "bounce", .09, e.x[i], 3); T.low(e.t[i], now(e.t[i])[1], .3, 0, 90)                                                                                          # пара прыгнула выше
    boom(T, e, th, now, tb, (("bounce", .3, 0), ("cork", .3, 0), ("chime", .14, 0))); return now


# ---------------- хук и финал — общие для всех ----------------
def hook(T, e, k, th):
    """Пара падает, плюхается, влюбляется; инструмент оживает. Каждая нота — видимое касание: плюхнулся, стукнулись лбами, лопнуло сердечко."""
    import hook_moves as HM
    STY = {2: "stack", 3: "bonk", 4: "catch", 5: "tumble", 6: "float", 7: "baby", 8: "apex", 9: "piggy", 10: "tower", "ice": "skate", "fire": "steam"}; key = th["key"]; tri = [0, 3 if th["minor"] else 4, 7, 12]; base = min((m for m, _ in th["tune"] if m), key=lambda m: abs(m - 68 - key % 12 + 6)); base = 60 + key + (12 if base > 76 else 0)
    V = lambda hv: (hv - e.HV0) * autocam.HS; up = 0; N = lambda t, m, g=.8, x=0.0: T.knock(t, th["inst"], m, g, x, min(.5, th["tau"][1])); P = lambda t, g=.9, x=0.0, sm=0: T.pop(t, th["pop"], g, x, sm)
    if k == 1:                                                                  # капкан: одинокий моти плюхнулся → увидел сердечко → прыг → ХЛОП → «ням-ням» → вылетели двое
        evs = [(1.86 / autocam.HS + .20 * j, "heart", 0, j) for j in range(3)]; T.fol(.31, "slime", .30, -.05, 2); T.low(.31, 62, .50, 0, 100); N(.315, 62, .9); P(.60, .8, .15, 5); N(.66, 74, .6, .15); T.fol(.80, "bounce", .24, 0, 5); P(.82, .7, 0, 2); s_ = e.t[e.of("snap")][0]; chomp(T, s_, .95, 38); N(s_ + .005, 50, .9); o_ = np.sort(e.t[e.of("out")])[:2]
        for t in e.t[e.of("chew")][:2]: T.fol(t, "slime", .24, 0, -2, bright=.7)
        T.fol(e.t[e.of("open")][0], "bounce", .20, 0, -4)
        for a, t in enumerate((o_[0], o_[0] + .11)): P(t, 1.2, .3 * (-1) ** (a + 1), -3 + 5 * a); T.low(t, 62, .35, 0, 90)
    elif k == "katana":                                                         # клинок крадётся → взмах → один моти стал двумя → сердечки
        evs = [(.92, "hop", .1, .8), (1.10, "land", .1, .7)] + [(1.98 + .22 * j, "heart", 0, j) for j in range(3)]; t = V(1.634); T.fol(t - .10, "blade", .10, .5, 0, wet=.3, keep=True); P(t, 1.2, -.1, -4); P(t + .075, 1.0, .1, 2); T.low(t, base, .6, 0, 120)
    else:
        evs = []
        for t, kd, x, z, p in HM.hook_events(STY[k]):
            if t < e.HV0 - .02: continue
            if kd == "thump": evs.append((t, "land", x, p))
            elif kd == "pop" and p < .7: evs.append((t, "hop", x, p))
            elif kd in ("hit",): evs.append((t, "bonk", x, p))
            elif kd == "slip": evs.append((t, "squash", x, p))
            elif kd == "tynk": evs.append((t, "star", x, p))
        evs += [(1.0 + .12 * j, "heart", 0, j) for j in range(3)]
        t = V(1.32); T.low(t, base - 12, .5, 0, 120); T.fol(t, {2: "hydro", 3: "tick", 4: "tick", 5: "wood", 6: "stone", 7: "cork", 8: "cup", 9: "tick", 10: "chime", "ice": "ice", "fire": "hydro"}[k], .11, 0, -4, wet=.3); T.fol(t + .12, {2: "wood", 3: "ice", 4: "tick", 5: "sticky", 6: "stone", 7: "wood", 8: "drop", 9: "tick", 10: "cup", "ice": "ice", "fire": "drop"}[k], .14, 0, -2)
    for hv, kd, x, p in evs:
        t = V(hv)
        if t < 0: continue
        if kd == "land": T.fol(t, "slime", .24, x, 2); T.low(t, base, .5, x, 100); N(t + .004, base + tri[up % 4], .85, x); up += 1
        elif kd == "hop": T.fol(t, "bounce", .22, x, 5)
        elif kd == "bonk": T.fol(t, "wood", .34, x, 2); T.low(t, base, .5, 0, 90); N(t + .004, base + 7, .8)
        elif kd == "squash": T.fol(t, "slime", .30, x, -2)
        elif kd == "star": N(t, base + 12 + tri[(up + 1) % 3], .45, .5 * (-1) ** up); up += 1
        elif kd == "heart": P(t, .85, .3 * (p - 1), 2 + 3 * p); N(t + .05, base + tri[p + 1], .5, .3 * (p - 1))
    if k != 1: P(e.T0 - .06, .80, -.12, 4); P(e.T0 + .03, .80, .12, 8)               # уменьшились до шариков и прыгнули в круг
    T.on.sort(); T.popt.sort()


def finale(T, e, k, th, now):
    """Двое находят друг друга: прыгнули — «пум-пум», приземлились рядом — нота, над ними лопаются три сердечка — мотив допевает конец фразы; люк — шарики падают вниз."""
    t0 = e.done; ns = [q for q in th["tune"] if q[0]][-4:]; key = th["key"]; tri = (0, 3 if th["minor"] else 4, 7); far = abs(e.peak - e.done) > 1; up = lambda m: m + (0 if m > 70 else 12); N = lambda t, m, g, x: T.knock(t, th["inst"], m, g, x, min(.6, th["tau"][1] * 1.3), wet=.45)
    if far: T.low(t0, key + 36, .6, 0, 180)
    if far and k != 1: [N(t0 + .03 * a, 60 + key % 12 + v, .5, .3 * (-1) ** a) for a, v in enumerate(tri)]
    for a, d in ((.36, -1), (.44, 1)): T.fol(t0 + a, "bounce", .20, .5 * d, 4)
    for a in (.62, 1.02): T.low(t0 + a, 43, .42, 0, 90); T.low(t0 + a + .17, 41, .30, 0, 80)
    T.fol(t0 + 1.50, "slime", .20, 0, 4); T.low(t0 + 1.50, key + 36, .45, 0, 120); N(t0 + 1.505, up(ns[0][0]), .95, 0)
    for a, (m, _) in enumerate(ns[1:]): t = t0 + 1.72 + .24 * a; T.pop(t, th["pop"], .80, .3 * (a - 1), 3 + 3 * a); N(t + .055, up(m), .80 + .1 * (a == 2), .3 * (a - 1))
    if k in (3, 5, "fire"): T.fol(t0 + 1.62, "kiss", .20, 0, 0, wet=.2, keep=True)
    for a in range(11): T.pop(e.tr + .02 + .078 * a, th["pop"], .85 * (1 - a / 15), .7 * math.sin(a * 1.7), 7 - 1.5 * a)                                                                    # люк: «блоп-блоп-блоп» вниз
    T.low(e.tr, key + 36, .7, 0, 260); g = np.arange(e.tr - .05, e.tr + 1.0, .05); T.swarm(g, 220 * np.exp(-((g - e.tr - .4) / .3) ** 2), th["bed"], .12, -3)


def again(T, e, k, th):
    """Shorts: после люка всё возвращается к первому кадру. Инструмент встаёт на место, моти плюхается (касание — нота), сердце «тук-тук» — и ролик пошёл заново."""
    key = th["key"]; base = min((m for m, _ in th["tune"] if m), key=lambda m: abs(m - 68 - key % 12 + 6)); base = 60 + key + (12 if base > 76 else 0); N = lambda t, m, g=.8, x=0.0: T.knock(t, th["inst"], m, g, x, min(.5, th["tau"][1])); beat = lambda t: (T.low(t, 43, .50, 0, 90), T.low(t + .17, 41, .34, 0, 80))
    if k == 1:                                                                  # капкан поднялся на пружине, моти упал на него и подпрыгнул
        T.fol(e.tr + .56, "bounce", .16, 0, -5); [T.fol(e.tr + .80 + .09 * a, "tick", .09, .25 * (-1) ** a, -6 + 2 * a, bright=.7) for a in range(3)]; t = e.end - .32; T.fol(t, "slime", .30, -.05, 3); T.low(t, 62, .50, 0, 100); N(t + .005, 69, .9)
    elif k == "katana":                                                         # клинок проявился, моти плюхнулся на дно
        t = e.end - (e.HV0 - .12) * autocam.HS; T.fol(t - .22, "blade", .05, .5, 0, wet=.3); T.fol(t, "slime", .24, 0, 2); T.low(t, base, .5, 0, 100); N(t + .004, base, .85); beat(t + .32)
    elif k == 2:                                                                # пресс съехал на место и защёлкнулся
        T.fol(e.tr + .60, "hydro", .05, 0, -2, wet=.2, bright=.35); t = e.tr + 1.24; T.fol(t, "tick", .12, 0, -6, bright=.7); T.fol(t + .01, "wood", .12, 0, -6); T.low(t, base - 12, .5, 0, 120); beat(t + .20)
    T.on.sort(); T.loop = True


FN = {1: s1, "katana": s_katana, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10}


def make(k):
    e, th = Ev(k), TH[k]; T = Track(e.end, seed=101 if k == "katana" else 100 + k, room=th["room"]); T.born = len(e.bt); assert len(e.bt) or k not in (1, "katana", 2), f"№{k}: в событиях нет рождений шаров — пересчитай: python3 s2d02_events.py {k}"; hook(T, e, k, th); now = FN[k](T, e, th); drop(T, e); finale(T, e, k, getattr(T, "fin", th), now); PORTRAIT and again(T, e, k, th); o = T.render(th.get("aim"), (e.T0, e.done)); return o, T, e


def gate(T, span):
    """Барьер: фоновой музыки в игре нет, каждый вид звука слышен отдельно. Иначе файл не пишем."""
    bad = [f"{q}: обычно {T.clear[q]['med']:+.0f} дБ, явно слышно {T.clear[q]['ok']:.0%} (надо ≥ {a:+.0f} и ≥ {b:.0%})" for q, (a, b) in GATE.items() if q in T.clear and (T.clear[q]["med"] < a or T.clear[q]["ok"] < b)]
    if T.crowds or T.made: bad += [f"рождений {T.born}, а хлопков {T.made}: у каждого шарика должен быть свой"] if T.made != T.born else []
    free = [round(v[0], 2) for v in T.ev if v[6] in ("нота", "аккорд", "перелив", "рост") and span[0] < v[0] < span[1]]
    return bad + ([f"ноты без удара шарика: {len(free)}, первые {free[:5]}"] if free else [])


def finish(k, o, T, e, span, sec):
    """Замер, барьер, запись wav и json (по json сборка проверяет, что звук прошёл барьер)."""
    r = report(o, f"№{k}"); bad = gate(T, span); c = "; ".join(f"{q} {v['n']} шт: громче остального на {v['med']:.0f} дБ, явно слышно {v['ok']:.0%}" for q, v in T.clear.items()); print(f"№{k}: {c}; лопнуло шариков {T.made} из {T.born}; нот {getattr(T, 'notes', 0)} · {r['lufs']} LUFS, пик {r['tp']}, тихо до {r['silence']} с, верх {r['air']}, резкое {r['harsh']}, низ {r['body']} · {sec:.0f} с" + ("   НЕ ПРОШЁЛ: " + " | ".join(bad) if bad else ""), flush=True)
    if bad and "force" not in sys.argv: return False
    save(OUT / f"{k}.wav", o); (OUT / f"{k}.json").write_text(json.dumps(dict(r, clear=T.clear, bad=bad, born=T.born, popped=T.made, md5=hashlib.md5((OUT / f"{k}.wav").read_bytes()).hexdigest()), ensure_ascii=False, default=float)); return True


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); ok = True
    for k in [int(a) if a.isdigit() else a for a in sys.argv[1:] if a != "force"] or FN: a = time.time(); o, T, e = make(k); ok &= finish(k, o, T, e, (e.T0 + .1, e.done), time.time() - a)
    sys.exit(0 if ok else 1)
