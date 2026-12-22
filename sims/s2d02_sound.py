"""Звук механик №1–10 на движке sound_kit: удары шариков ведут мелодию. Без рендера: события берём из out/s2d02/ev (s2d02_events.py).
Запуск: python3 s2d02_sound.py <номер …>  →  out/s2d02/snd/<номер>.wav + замер. Мелодии — народные и классика без авторских прав."""
import json, math, sys, time
from pathlib import Path
import numpy as np
import autocam
from sound_kit import Track, conduct, harmony, hz, report, save, smooth, tune

HERE = Path(__file__).parent; EV = HERE / "out" / "s2d02" / "ev"; OUT = HERE / "out" / "s2d02" / "snd"

SAKURA = "A4 A4 B4:2 | A4 A4 B4:2 | A4 B4 C5 B4 | A4 B4:.5 A4:.5 F4:2 | E4 C4 E4 F4 | E4 E4:.5 C4:.5 B3:2 | A4 B4 C5 B4 | A4 B4:.5 A4:.5 F4:2 | E4 C4 E4 F4 | E4 E4:.5 C4:.5 B3:2 | A4 A4 B4:2 | A4 A4 B4:2 | E4 F4 B4:.5 A4:.5 F4 | E4:4"
KING = "B3 C#4 D4 E4 F#4 D4 F#4:1 | F4 C#4 F4:1 E4 C4 E4:1 | B3 C#4 D4 E4 F#4 D4 F#4 B4 | A4 F#4 D4 F#4 A4:2 | F#4 G#4 A#4 B4 C#5 A#4 C#5:1 | D5 A#4 D5:1 C#5 A#4 C#5:1 | F#4 G#4 A#4 B4 C#5 A#4 C#5:1 | D5 A#4 D5:1 C#5:2"
DANUBE = "D4 | D4 F#4 A4 | A4:2 A5 | A5:2 F#5 | F#5:2 D4 | D4 F#4 A4 | A4:2 A5 | A5:2 G5 | G5:2 C#4 | C#4 E4 B4 | B4:2 B5 | B5:2 G5 | G5:2 C#4 | C#4 E4 B4 | B4:2 B5 | B5:2 F#5 | F#5:2 D4 | D4 F#4 A4 | D5:2 D6 | D6:2 A5 | A5:2 D4 | D4 F#4 A4 | D5:2 D6 | D6:2 B5 | B5:2"
ELISE = "E5 D#5 | E5 D#5 E5 B4 D5 C5 | A4:.75 C4 E4 A4 | B4:.75 E4 G#4 B4 | C5:.75 E4 E5 D#5 | E5 D#5 E5 B4 D5 C5 | A4:.75 C4 E4 A4 | B4:.75 E4 C5 B4 | A4:1"
BRIDE = "C5:1 F5:.75 F5:.25 F5:2 | C5:1 G5:.75 E5:.25 F5:2 | C5:1 F5:.75 Bb5:.25 Bb5:1 A5:.75 G5:.25 | F5:1 E5:.75 F5:.25 G5:2 | C5:1 F5:.75 F5:.25 F5:2 | C5:1 G5:.75 E5:.25 F5:2 | C5:1 F5:.75 A5:.25 C6:1 A5:.75 F5:.25 | D5:1 G5:.75 E5:.25 F5:2"
BRAHMS = "A4:.5 A4:.5 | C5:2 A4:.5 A4:.5 | C5:2 A4:.5 C5:.5 | F5 E5 D5 | D5 C5 G4:.5 A4:.5 | Bb4 G4 G4:.5 A4:.5 | Bb4:2 G4:.5 Bb4:.5 | E5:.5 D5:.5 C5 E5 | F5:2 F4:.5 F4:.5 | F5:2 D5:.5 Bb4:.5 | C5:2 A4:.5 F4:.5 | Bb4 C5 D5 | C5:2 F4:.5 F4:.5 | F5:2 D5:.5 Bb4:.5 | C5:2 A4:.5 F4:.5 | Bb4 A4 G4 | F4:2"
JACQUES = "C5 D5 E5 C5 | C5 D5 E5 C5 | E5 F5 G5:2 | E5 F5 G5:2 | G5:.5 A5:.5 G5:.5 F5:.5 E5 C5 | G5:.5 A5:.5 G5:.5 F5:.5 E5 C5 | C5 G4 C5:2 | C5 G4 C5:2"
CANON = "F#5 E5 | D5 C#5 | B4 A4 | B4 C#5 | D5 C#5 | B4 A4 | G4 F#4 | G4 E4 | D5 F#5 | A5 G5 | F#5 D5 | F#5 E5 | D5 B4 | D5 A5 | G5 B5 | A5 G5"
WESTMIN = "G#4 F#4 E4 B3:3 | E4 G#4 F#4 B3:3 | E4 F#4 G#4 E4:3 | G#4 E4 F#4 B3:3 | B3 F#4 G#4 E4:3"
MORNING = "G5 E5 D5 C5 D5 E5 | G5 E5 D5 C5 D5:.5 E5:.5 D5:.5 E5:.5 | G5 E5 G5 A5 E5 A5 | G5 E5 D5 C5:3"

# тема: инструмент, мотив, тональность (0 — до), минор, такт, затакт, темп (в начале, под конец), комната с, «пересыпание», подпись
TH = {
    1: dict(name="KATANA", inst="koto", tune=tune(SAKURA), key=9, minor=True, bar=4, bpm=(92, 132), room=2.0, bed="rice", cap="кото · «Сакура, сакура» · шар разрезан — «чпок-чпок»"),
    2: dict(name="HYDRAULIC PRESS", inst="felt", tune=tune(KING, .5), key=11, minor=True, bar=4, bpm=(84, 168), room=1.5, bed="beads", cap="мягкое пианино · «В пещере горного короля» · пупырка под прессом"),
    3: dict(name="BLENDER", inst="bowl", tune=tune(DANUBE), key=2, minor=False, bar=3, pickup=1, bpm=(120, 172), room=1.7, bed="stick", dur=.42, cap="поющие чаши · «Голубой Дунай» · лёд и капли"),
    4: dict(name="GIANT GEAR", inst="musicbox", tune=tune(ELISE, .25), key=9, minor=True, bar=1.5, pickup=.5, bpm=(58, 84), room=1.3, bed="beads", cap="музыкальная шкатулка · «К Элизе» · щелчки зубьев"),
    5: dict(name="WEDDING ROAD", inst="bell", tune=tune(BRIDE), key=5, minor=False, bar=4, bpm=(96, 124), room=2.6, bed="stick", dur=.7, cap="колокольчики · «Свадебный хор» · липкие «чпок»"),
    6: dict(name="CRYSTAL GEODE", inst="crystal", tune=tune(BRAHMS, up=12), key=5, minor=False, bar=3, pickup=1, bpm=(84, 118), room=2.8, bed="stick", cap="хрусталь · «Колыбельная» Брамса · трещины и сердце малыша"),
    7: dict(name="TRIANGLE ESCAPE", inst="marimba", tune=tune(JACQUES), key=0, minor=False, bar=4, bpm=(108, 156), room=1.0, bed="rice", cap="маримба · «Братец Яков» · деревянные кубики и пробки"),
    8: dict(name="POLYGON TO CIRCLE", inst="harp", tune=tune(CANON), key=2, minor=False, bar=2, bpm=(84, 132), room=2.0, bed="stick", cap="арфа · «Канон» Пахельбеля · каждый отскок — нота"),
    9: dict(name="CIRCLE ESCAPE", inst="handpan", tune=tune(WESTMIN), key=4, minor=False, bar=6, bpm=(100, 152), room=1.8, bed="rice", cap="ханг · бой школьных часов · тик-так"),
    10: dict(name="CLIMB THE FALLEN", inst="kalimba", tune=tune(MORNING, up=-3), key=9, minor=False, bar=6, bpm=(168, 226), room=2.2, bed="sugar", cap="калимба · «Утро» Грига · каждая ступенька — нота выше"),
}


class Ev:
    """События механики + удобства: прогресс 0..1, частота ударов."""

    def __init__(s, k):
        z = np.load(EV / f"{k}.npz"); s.t, s.kind, s.x, s.z, s.p = z["t"], z["kind"], z["x"], z["z"], z["p"]; s.nt, s.n, s.T0, s.HV0 = z["nt"], z["n"].astype(float), float(z["T0"]), float(z["HV0"])
        s.burst, s.done, s.tr = float(z["t_burst"]), float(z["t_done"]), float(z["t_tr"]); s.peak = s.burst if s.burst > 0 else s.done; s.end = s.tr + 1.2
        a, b = max(2.0, s.n[0]), np.interp(s.peak, s.nt, s.n); s._lg = np.clip(np.log(np.maximum(s.n, 2) / a) / max(.1, math.log(b / a)), 0, 1)
        for kd in np.unique(s.kind): m = s.kind == kd; s.p[m] = np.clip(s.p[m] / max(1e-6, np.percentile(s.p[m], 95)), 0, 1.2)     # силу — к шкале 0..1 внутри вида

    def prog(s, t): return float(np.interp(t, s.nt, s._lg, left=0.0))
    def of(s, *kinds): return np.where(np.isin(s.kind, kinds))[0]

    def rate(s, idx, w=.25):
        g = np.arange(0, s.end, .05); h = np.histogram(s.t[idx], bins=np.r_[g, g[-1] + .05])[0] / .05; k = np.hanning(int(w / .05) * 2 + 1); return g, np.convolve(h, k / k.sum(), "same")


def thin(e, idx, per=12.0, rg=None):
    """Прореживание: не чаще per в секунду — самый сильный в окне; остальные слышны «пересыпанием»."""
    out = []; w = 1 / per
    if not len(idx): return out
    t = e.t[idx]; i = 0
    while i < len(idx):
        j = i
        while j < len(idx) and t[j] < t[i] + w * .72: j += 1
        c = idx[i:j]; out.append(int(c[np.argmax(e.p[c] + 1e-3 * np.arange(len(c)))])); i = j
    return out


def score(T, e, th, idx, until=1e9, t0=None, gain=.52, low=.34, inst=None):
    """Мелодия по ударам idx: нота инструмента, на сильной доле — бас и мягкий аккорд. Возвращает функцию «какая нота звучит сейчас»."""
    ch = harmony(th["tune"], th["bar"], th["key"], th["minor"], th.get("pickup", 0)); idx = np.asarray(idx); rise = th.get("rise", ((.30, 2), (.55, 4), (.80, 7)))
    ns = conduct(e.t[idx], e.p[idx], e.prog, th["tune"], th["bpm"], rise, th["bar"], th.get("pickup", 0), e.T0 if t0 is None else t0, until); dur = th.get("dur", 1.0); hist = [(-1.0, 60 + th["key"], 0)]
    for j, m, strong, step, b in ns:
        i = idx[j]; t, x, q = e.t[i], e.x[i], e.prog(e.t[i]); tr = max([v for a, v in rise if q >= a], default=0); g = gain * (.86 + .22 * q) * (1.12 if strong else 1.0)
        T.note(t, inst(i) if inst else th["inst"], m, g, x * .5, wet=.40, dur=dur); c = ch[min(b, len(ch) - 1)]; root = c[0] + tr
        if strong:
            T.low(t, root + 36, low * (.9 + .3 * q), 0, ms=110)
            for a, v in enumerate(c[1:]):
                mm = v + tr + 48
                while mm > m - 3: mm -= 12
                while mm < m - 16: mm += 12
                T.note(t + .055 * (a + 1), th["inst"], mm, g * .34, .5 * (-1) ** a, wet=.5, dur=dur, tag="аккорд")
        hist.append((t, m, root))
    ht = np.array([h[0] for h in hist])
    def now(t): return hist[max(0, int(np.searchsorted(ht, t + 1e-6)) - 1)]
    T.notes = len(ns); return now


def bridge(T, e, th):
    """Название и счётчик появились, а первый удар ещё впереди: тихий затакт инструмента вместо провала (правило «без мёртвой тишины»)."""
    t = np.sort([q[0] for q in T.ev if q[0] > e.T0 - .5]); t = np.r_[e.T0 - .4, t[t < e.T0 + 2.5]]; m0 = next(m for m, _ in th["tune"] if m); tri = (0, 3 if th["minor"] else 4, 7)
    for a, b in zip(t[:-1], t[1:]):
        if b - a > .5:
            n = int((b - a) / .27); lad = [v for v in range(m0 - 24, m0) if (v - th["key"]) % 12 in tri][-n:]
            for j, m in enumerate(lad): T.note(b - .27 * (len(lad) - j), th["inst"], m, .20 + .03 * j, .4 * (-1) ** j, wet=.55, tag="перелив", dur=th.get("dur", 1.0)); T.fol(b - .27 * (len(lad) - j), "drop", .08, .4 * (-1) ** j, 2 + 2 * j)


def boom(T, e, th, now, tb, layers=()):
    """Взрыв: «вдох» → тёплый удар → живые слои → перелив инструмента вверх по аккорду → лавина бусин."""
    T.breath(tb); _, m, root = now(tb - .2); T.low(tb, root + 36, .95, 0, 260); T.low(tb + .012, root + 43, .5, 0, 200)
    for kind, g, sm in layers: T.fol(tb + .004, kind, g, 0, sm, wet=.5, keep=True)
    ch = harmony(th["tune"], th["bar"], th["key"], th["minor"], th.get("pickup", 0))[0]; lad = sorted({12 * o + (v + root - ch[0]) % 12 for o in range(4, 8) for v in ch}); lad = [v for v in lad if m - 7 <= v <= m + 26][:13]
    for a, v in enumerate(lad): T.note(tb + .05 + .058 * a + .004 * a * a * .5, th["inst"], v, .40 * (1 - a / 30), .8 * math.sin(a * 1.1), wet=.6, dur=th.get("dur", 1.0), tag="перелив")


# ---------------- слои ударов у каждой механики ----------------
def s1(T, e, th):
    cut, hit = e.of("cut"), e.of("hit"); lead = np.sort(np.r_[cut, hit]); now = score(T, e, th, lead, until=e.done); rg = T.rg
    for i in thin(e, cut, 11):
        t, x, q = e.t[i], e.x[i], e.prog(e.t[i]); T.fol(t, "pop", .24, x, -2 + 5 * q); T.fol(t + .046, "pop", .19, x + .12, 2 + 5 * q); T.low(t, now(t)[1], .22, x)      # один шар стал двумя: «чпок-чпок»
        if rg.random() < .16: T.fol(t, "marble", .10, x, 5, bright=.8)
    for i in thin(e, hit, 9): T.fol(e.t[i], "wood", .10, e.x[i], -1 + 4 * e.prog(e.t[i]), bright=.6)
    T.swarm(*e.rate(lead), th["bed"], .20, 3); boom(T, e, th, now, e.burst, (("stone", .55, -4), ("cork", .5, -3), ("blade", .10, 0)))


def s2(T, e, th):
    cr, hit, th_, hs = e.of("crush"), e.of("hit"), e.of("thump"), e.of("hiss"); now = score(T, e, th, np.sort(np.r_[cr, hit, th_]), until=e.done)
    for i in th_:
        t = e.t[i]; T.low(t, now(t)[2] + 36, .62, 0, 150); T.fol(t, "wood", .24, 0, -9, bright=.5, keep=True); T.fol(t + .02, "slime", .12, 0, -3)                             # плита легла: глубокий мягкий «тум»
    for i in hs: T.fol(e.t[i], "hydro", .05, 0, -2, wet=.3, bright=.35)
    for i in cr:                                                                # пупырка: от одного «пык» до горсти
        t, x, p, q = e.t[i], e.x[i], e.p[i], e.prog(e.t[i])
        for j in range(1 + int(5 * p)): T.fol(t + .021 * j + T.rg.uniform(0, .012), "pop", .27 * (1 - .1 * j), x + T.rg.uniform(-.3, .3), -4 + 7 * q + T.rg.uniform(-2, 3))
    for i in thin(e, hit, 8): T.fol(e.t[i], "marble", .07, e.x[i], -4 + 5 * e.prog(e.t[i]), bright=.6)
    T.swarm(*e.rate(hit), th["bed"], .15, 1); boom(T, e, th, now, e.burst, (("plate", .28, -7), ("cork", .6, -4), ("hydro", .16, -3)))


def s3(T, e, th):
    ch, hit = e.of("chop"), e.of("hit"); now = score(T, e, th, np.sort(np.r_[ch, hit]), until=e.done, gain=.62)
    for i in thin(e, ch, 10):
        t, x, q = e.t[i], e.x[i], e.prog(e.t[i]); T.fol(t, "ice", .24, x, -3 + 4 * q, bright=.75); T.fol(t + .03, "drop", .16, x + .1, -1 + 5 * q); T.low(t, now(t)[1], .2, x)       # нож задел шар: хруст льдинки и капля
    for i in thin(e, hit, 9): T.fol(e.t[i], "marble", .08, e.x[i], 1 + 5 * e.prog(e.t[i]), bright=.65)
    T.swarm(*e.rate(hit), th["bed"], .15, 2); boom(T, e, th, now, e.burst, (("cup", .35, -3), ("ice", .5, -6), ("slime", .4, -5)))


def s4(T, e, th):
    sp, gr, hit = e.of("split"), e.of("grow"), e.of("hit"); now = score(T, e, th, np.sort(np.r_[sp, hit, gr]), until=e.done)
    for i in thin(e, sp, 11): t, x, q = e.t[i], e.x[i], e.prog(e.t[i]); T.fol(t, "tick", .20, x, -5 + 4 * q, bright=.7); T.fol(t + .02, "pop", .22, x, -3 + 6 * q); T.low(t, now(t)[1], .18, x)
    for i in gr:                                                                # шестерня подросла: два щелчка храповика и терция вверх
        t = e.t[i]; m = now(t)[1]; T.fol(t, "tick", .30, e.x[i], -8); T.fol(t + .07, "tick", .24, e.x[i], -6); T.note(t + .05, "musicbox", m + 7, .22, e.x[i], tag="рост"); T.low(t, m, .34, 0, 100)
    for i in thin(e, hit, 7): T.fol(e.t[i], "marble", .07, e.x[i], 2 + 4 * e.prog(e.t[i]), bright=.7)
    T.swarm(*e.rate(np.r_[sp, hit]), th["bed"], .16, 4); boom(T, e, th, now, e.burst, (("tick", .5, -12), ("plate", .25, -5), ("chime", .10, 0)))


def s5(T, e, th):
    st, pr, big = e.of("stick", "pairstick"), e.of("prop"), e.of("prop_big"); now = score(T, e, th, np.sort(np.r_[st, pr, big]), until=e.done)
    for i in thin(e, st, 10): t, x, q = e.t[i], e.x[i], e.prog(e.t[i]); T.fol(t, "sticky", .15, x, 1 + 4 * q, bright=.7); T.fol(t + .014, "pop", .24, x, -3 + 6 * q); T.low(t, now(t)[1], .18, x)       # гость прилип
    for i in pr: t = e.t[i]; T.fol(t, "slime", .22, e.x[i], -2); T.fol(t + .01, "wood", .16, e.x[i], -3); T.low(t, now(t)[1], .32, 0, 90)
    for i in big: t = e.t[i]; T.fol(t, "bounce", .3, e.x[i], -4); T.fol(t + .02, "plate", .14, e.x[i], 0); T.low(t, now(t)[2] + 36, .5, 0, 140)
    T.swarm(*e.rate(st), th["bed"], .10, 3); c = e.of("chapel")
    if len(c): boom(T, e, th, now, float(e.t[c[0]]), (("stone", .4, -5), ("sticky", .3, -6), ("chime", .22, -2)))


def s6(T, e, th):
    sp, hit = e.of("split"), e.of("hit"); now = score(T, e, th, np.sort(np.r_[sp, hit]), until=e.done, gain=.46); rg = T.rg
    for i in thin(e, sp, 10): t, x, q = e.t[i], e.x[i], e.prog(e.t[i]); T.fol(t, "stone", .20, x, 1 + 4 * q, bright=.65); T.fol(t + .02, "marble", .12, x, 6); T.low(t, now(t)[1], .16, x)
    for i in thin(e, hit, 8): T.fol(e.t[i], "marble", .08, e.x[i], 4 + 4 * e.prog(e.t[i]), bright=.75)
    t = e.T0 + .4                                                               # сердце малыша внутри яйца: «тук-тук», всё чаще
    while t < e.done + .4: q = e.prog(t); T.low(t, 43, .30 + .22 * q, 0, 80); T.low(t + .19, 41, .20 + .16 * q, 0, 70); t += 60 / (56 + 44 * q)
    T.swarm(*e.rate(hit), th["bed"], .12, 6); boom(T, e, th, now, e.done + .5, (("stone", .7, -3), ("plate", .3, -2), ("chime", .16, 0)))


def s7(T, e, th):
    tap, es = e.of("tap"), e.of("escape"); now = score(T, e, th, np.sort(np.r_[tap, es]), until=e.done, gain=.60)
    for i in thin(e, tap, 9): t, q = e.t[i], e.prog(e.t[i]); T.fol(t, "wood", .16 + .08 * e.p[i], e.x[i], -1 + 5 * q, bright=.7); T.low(t, now(t)[1], .16, e.x[i], 50)                     # шар о кубик
    for i in thin(e, es, 9):                                                    # вылетел — «пум», внутри родились трое: «тик-тик-тик»
        t, x, q = e.t[i], e.x[i], e.prog(e.t[i]); m = now(t)[1]; T.fol(t, "cork", .26, x, 2 + 4 * q); T.low(t, m, .26, x)
        for j in range(3): T.fol(t + .06 + .055 * j, "pop", .15, -x * .5 + .2 * (j - 1), 2 * j + 5 * q)
    T.swarm(*e.rate(tap), th["bed"], .15, 0); boom(T, e, th, now, e.done, (("cork", .7, -5), ("wood", .5, -7), ("slime", .3, -4)))


def s8(T, e, th):
    b = e.of("bounce"); now = score(T, e, th, b, until=e.done + .1, gain=.56, low=.42)
    for n, i in enumerate(b):                                                   # малыш отскочил: мягкий резиновый «бум» и арпеджио — столько нот, сколько он вырос
        t, x, q = e.t[i], e.x[i], e.prog(e.t[i]); m = now(t)[1]; T.fol(t, "bounce", .24 * (.7 + .4 * q), x, 4 - 7 * q, keep=True); T.fol(t + .01, "drop", .16, x, 4, keep=True); T.low(t, m, .40, x, 100)
        for j, v in enumerate((-5, 0, 4, 7, 12)[: 2 + int(3 * q)]): T.note(t + .07 * (j + 1), "harp", m + v - 12, .20, .6 * math.sin(j * 1.7 + n), wet=.55, tag="арпеджио")
        T.fol(t + .05, "cup", .10, -x, 5, wet=.5, bright=.8, keep=True)                    # щёлкнула новая сторона
    boom(T, e, th, now, e.done, (("cup", .2, 0), ("bounce", .4, -5), ("chime", .20, 0)))


def s9(T, e, th):
    tap, es = e.of("tap"), e.of("escape"); now = score(T, e, th, np.sort(np.r_[tap, es]), until=e.done, gain=.60)
    for i in thin(e, tap, 9): t, q = e.t[i], e.prog(e.t[i]); T.fol(t, "marble", .12 + .05 * e.p[i], e.x[i], -1 + 5 * q, bright=.7); T.low(t, now(t)[1], .14, e.x[i], 50)
    for i in thin(e, es, 9): t, x, q = e.t[i], e.x[i], e.prog(e.t[i]); T.fol(t, "pop", .30, x, -4 + 5 * q); T.fol(t + .07, "drop", .16, 0, 3 + 4 * q); T.low(t, now(t)[1], .26, x)
    t = math.ceil(e.T0); n = 0                                                  # часы: тик — так, ровно раз в полсекунды, слева — справа
    while t < e.done: T.fol(t, "tick", .10, .5 * (-1) ** n, -3 if n % 2 else 1, spread=.4, bright=.6); t += .5; n += 1
    T.swarm(*e.rate(tap), th["bed"], .15, 1); boom(T, e, th, now, e.done, (("cork", .6, -5), ("cup", .3, -4), ("chime", .15, 0)))


def s10(T, e, th):
    sl, bo, hop, out = e.of("sleep"), e.of("born"), e.of("pairhop"), e.of("out"); now = score(T, e, th, np.sort(np.r_[sl, hop]), until=e.done + .3)
    for i in thin(e, sl, 9): t, q = e.t[i], e.prog(e.t[i]); T.fol(t, "stone", .13, e.x[i], -2 + 5 * q, bright=.6); T.low(t, now(t)[1], .15, e.x[i], 50)                                 # шар лёг ступенькой
    for i in thin(e, bo, 6): T.fol(e.t[i], "drop", .13, e.x[i], 1 + 5 * e.prog(e.t[i]))
    for i in hop: t = e.t[i]; m = now(t)[1]; T.fol(t, "bounce", .22, e.x[i], 3); T.note(t + .02, "kalimba", m + 12, .24, e.x[i], tag="прыжок"); T.low(t, m, .3, 0, 90)                  # пара прыгнула выше
    T.swarm(*e.rate(np.r_[sl, bo]), th["bed"], .10, 1)
    if len(out): boom(T, e, th, now, float(e.t[out[-1]]), (("bounce", .4, 0), ("cork", .4, 0), ("chime", .25, 0)))


# ---------------- хук и финал — общие для всех ----------------
def hook(T, e, k, th):
    """Пара падает, плюхается, влюбляется; инструмент оживает. Ноты — трезвучие механики, чтобы мотив вошёл мягко."""
    import hook_moves as HM
    STY = {2: "stack", 3: "bonk", 4: "catch", 5: "tumble", 6: "float", 7: "baby", 8: "apex", 9: "piggy", 10: "tower"}; key = th["key"]; tri = [0, 3 if th["minor"] else 4, 7, 12]; base = min((m for m, _ in th["tune"] if m), key=lambda m: abs(m - 68 - key % 12 + 6)); base = 60 + key + (12 if base > 76 else 0)
    V = lambda hv: (hv - e.HV0) * autocam.HS; up = 0
    if k == 1:
        evs = [(.92, "hop", .1, .8), (1.10, "land", .1, .7)] + [(1.98 + .22 * j, "heart", 0, j) for j in range(3)]; t = V(1.634); T.fol(t - .10, "blade", .16, .5, 0, wet=.5, keep=True); T.fol(t, "pop", .5, -.1, -3, keep=True); T.fol(t + .06, "pop", .42, .1, 1, keep=True); T.low(t, base, .6, 0, 120)
        for a, v in enumerate(tri): T.note(t + .03 + .06 * a, th["inst"], base + v, .34, .4 * (-1) ** a, wet=.5)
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
        t = V(1.32); T.low(t, base - 12, .5, 0, 120); T.fol(t, {2: "hydro", 3: "tick", 4: "tick", 5: "wood", 6: "stone", 7: "cork", 8: "cup", 9: "tick", 10: "chime"}[k], .16, 0, -4, wet=.4); T.fol(t + .12, {2: "wood", 3: "ice", 4: "tick", 5: "sticky", 6: "stone", 7: "wood", 8: "drop", 9: "tick", 10: "cup"}[k], .2, 0, -2)
    for hv, kd, x, p in evs:
        t = V(hv)
        if t < 0: continue
        if kd == "land": T.fol(t, "slime", .34, x, 2); T.low(t, base, .5, x, 100); T.note(t + .01, th["inst"], base + tri[up % 4], .36, x, wet=.45); up += 1
        elif kd == "hop": T.fol(t, "bounce", .26, x, 5); T.fol(t + .01, "pop", .16, x, 4)
        elif kd == "bonk": T.fol(t, "wood", .4, x, 2); T.low(t, base, .5, 0, 90)
        elif kd == "squash": T.fol(t, "slime", .4, x, -2)
        elif kd == "star": T.note(t, th["inst"], base + 12 + tri[(up + 1) % 3], .2, .5 * (-1) ** up, wet=.6); up += 1
        elif kd == "heart": T.note(t, th["inst"], base + tri[p + 1], .30, .3 * (p - 1), wet=.55); T.fol(t, "drop", .16, .3 * (p - 1), 3 + 2 * p)


def finale(T, e, k, th, now):
    """Двое находят друг друга: мотив допевает последнюю фразу медленно, сердце «тук-тук», поцелуй; потом люк — всё мягко уходит вниз."""
    t0 = e.done; ns = [q for q in th["tune"] if q[0]][-4:]; tr = 7; key = th["key"]; tri = (0, 3 if th["minor"] else 4, 7); far = 0 if abs(e.peak - e.done) > 1 else .55
    for a, d in ((.42, -1), (.58, 1)): T.fol(t0 + a, "bounce", .24, .5 * d, 4); T.fol(t0 + a + .9, "slime", .22, .2 * d, 4)
    if not far:
        T.low(t0, key + 36, .6, 0, 180)
        for a, v in enumerate(tri + (12,)): T.note(t0 + .07 * a, th["inst"], 60 + key % 12 + v, .36, .4 * (-1) ** a, wet=.6)
    for a, (m, _) in enumerate(ns): T.note(t0 + .95 + .34 * a, th["inst"], m + (0 if m > 70 else 12), .40, .3 * (-1) ** a, wet=.6)
    for a in (1.5, 2.2): T.low(t0 + a, 43, .5, 0, 90); T.low(t0 + a + .19, 41, .34, 0, 80)
    if k in (3, 5): T.fol(t0 + 1.75, "kiss", .30, 0, 0, wet=.35, keep=True)
    lad = [60 + key % 12 + v + 12 * o for o in (2, 1, 0, -1) for v in reversed(tri)]                                                                  # люк: перелив вниз
    for a, m in enumerate(lad): T.note(e.tr + .07 * a, th["inst"], m, .30 * (1 - a / 16), .7 * math.sin(a), wet=.6, dur=.6)
    T.low(e.tr, key + 36, .7, 0, 260); g = np.arange(e.tr - .1, e.tr + 1.2, .05); T.swarm(g, 220 * np.exp(-((g - e.tr - .45) / .35) ** 2), th["bed"], .20, -3)


FN = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10}


def make(k):
    e, th = Ev(k), TH[k]; T = Track(e.end, seed=100 + k, room=th["room"]); hook(T, e, k, th); now = FN[k](T, e, th); bridge(T, e, th); finale(T, e, k, th, now); o = T.render(th.get("aim"), (e.T0, e.peak)); return o, T, e


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for k in [int(a) for a in sys.argv[1:]] or FN:
        a = time.time(); o, T, e = make(k); save(OUT / f"{k}.wav", o); r = report(o, f"№{k}"); print(json.dumps(r, ensure_ascii=False), f"нот мелодии {T.notes}, {time.time() - a:.0f} с\n    слой: (как вышло, дБ к мелодии; поправка)", T.lv, "верх ×", T.crisp, flush=True)
