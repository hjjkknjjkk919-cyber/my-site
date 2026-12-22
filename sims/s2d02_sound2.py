"""Звук №11–17: те же правила, что у №1–10 (sound_kit, s2d02_sound), но события готовые — №11, 12, 14, 16 отдали их сами
(s2d02_events.harvest), №13, 15, 17 — из эскизов (sketches.py). Запуск: python3 s2d02_sound2.py [номера] → out/s2d02/snd/<номер>.wav + замер."""
import json, math, sys, time
import numpy as np
from s2d02_sound import EV, OUT, boom, score, thin
from sound_kit import Track, harmony, report, save, tune

ROW = "C4:1.5 C4:1.5 | C4 D4:.5 E4:1.5 | E4 D4:.5 E4 F4:.5 | G4:3 | C5:.5 C5:.5 C5:.5 G4:.5 G4:.5 G4:.5 | E4:.5 E4:.5 E4:.5 C4:.5 C4:.5 C4:.5 | G4 F4:.5 E4 D4:.5 | C4:3"
GREEN = "A4 | C5:2 D5 | E5:1.5 F5:.5 E5 | D5:2 B4 | G4:1.5 A4:.5 B4 | C5:2 A4 | A4:1.5 G#4:.5 A4 | B4:2 G#4 | E4:2 A4 | C5:2 D5 | E5:1.5 F5:.5 E5 | D5:2 B4 | G4:1.5 A4:.5 B4 | C5:1.5 B4:.5 A4 | G#4:1.5 F#4:.5 G#4 | A4:3 | A4:2"
TOREADOR = "C5 D5:.75 C5:.25 A4 A4 | A4:.75 G4:.25 A4:.75 Bb4:.25 A4:2 | Bb4 G4:.75 C5:.25 A4:2 | F4 D4:.75 G4:.25 C4:2 | C5 D5:.75 C5:.25 A4 A4 | A4:.75 G4:.25 A4:.75 Bb4:.25 A4:2 | Bb4 G4:.75 C5:.25 A4 F4 | G4 C5 F4:2"
JOY = "E4 E4 F4 G4 | G4 F4 E4 D4 | C4 C4 D4 E4 | E4:1.5 D4:.5 D4:2 | E4 E4 F4 G4 | G4 F4 E4 D4 | C4 C4 D4 E4 | D4:1.5 C4:.5 C4:2 | D4 D4 E4 C4 | D4 E4:.5 F4:.5 E4 C4 | D4 E4:.5 F4:.5 E4 D4 | C4 D4 G4:2 | E4 E4 F4 G4 | G4 F4 E4 D4 | C4 C4 D4 E4 | D4:1.5 C4:.5 C4:2"
BELLS = "Bb4 A4:.5 Bb4:.5 G4 | Bb4 A4:.5 Bb4:.5 G4 | Bb4 A4:.5 Bb4:.5 G4 | Bb4 A4:.5 Bb4:.5 G4 | D5 C5:.5 D5:.5 Bb4 | D5 C5:.5 D5:.5 Bb4 | D5 C5:.5 D5:.5 Bb4 | D5 C5:.5 D5:.5 Bb4"
STAR = "C4 C4 G4 G4 | A4 A4 G4:2 | F4 F4 E4 E4 | D4 D4 C4:2 | G4 G4 F4 F4 | E4 E4 D4:2 | G4 G4 F4 F4 | E4 E4 D4:2 | C4 C4 G4 G4 | A4 A4 G4:2 | F4 F4 E4 E4 | D4 D4 C4:2"
BACH = " | ".join(" ".join((p + " " + " ".join(p.split()[2:])) for _ in (0, 1)) for p in ("C4 E4 G4 C5 E5", "C4 D4 A4 D5 F5", "B3 D4 G4 D5 F5", "C4 E4 G4 C5 E5", "C4 E4 A4 E5 A5", "C4 D4 F#4 A4 D5", "B3 D4 G4 D5 G5", "B3 C4 E4 G4 C5"))

TH = {
    11: dict(name="DOUBLE DROP", inst="waterglass", tune=tune(ROW, up=12), key=0, minor=False, bar=3, bpm=(118, 176), room=1.5, bed="beads", cap="вода в стакане · «Row, Row, Row Your Boat» · бульки и стекло"),
    12: dict(name="SHADOW GARDEN", inst="softglass", tune=tune(GREEN), key=9, minor=True, bar=3, pickup=1, bpm=(108, 150), room=2.4, bed="sugar", cap="стеклянная челеста · «Зелёные рукава» · цветок раскрылся — «поп»"),
    13: dict(name="FIRE VS WATER", inst="ember", tune=tune(TOREADOR), key=5, minor=False, bar=4, bpm=(104, 144), room=1.5, bed="stick", cap="угольки против капель · «Тореадор» · в конце тёплый «пшш»"),
    14: dict(name="GOLDEN TREE", inst="porcelain", tune=tune(JOY, up=12), key=0, minor=False, bar=4, bpm=(120, 160), room=2.2, bed="beads", cap="фарфор · «Ода к радости» · золото клеит трещины"),
    15: dict(name="CRACKING ICE", inst="icebell", tune=tune(BELLS, up=5), key=0, minor=True, bar=3, bpm=(126, 184), room=2.4, bed="stick", cap="ледяные колокольчики · «Щедрик» · хруст льда и коньки"),
    16: dict(name="SUN HOURGLASS", inst="vibes", tune=tune(BACH, .25, up=12), key=0, minor=False, bar=4, bpm=(62, 84), room=2.0, bed="sand", dur=.6, cap="вибрафон · прелюдия Баха · пересыпание шариков"),
    17: dict(name="JELLY", inst="jelly", tune=tune(STAR, up=12), key=0, minor=False, bar=4, bpm=(108, 160), room=2.2, bed="sugar", cap="желе · «Ты мигай, звезда ночная» · «хлюп» и звёздочки"),
}


class EvH:
    """События, собранные с готовой механики или эскиза; тот же вид, что у s2d02_sound.Ev."""

    def __init__(s, k):
        z = np.load(EV / f"{k}.npz"); s.t, s.kind, s.x, s.p = z["t"], z["kind"], z["x"], z["p"].astype(float).copy(); s.T0, s.peak, s.kiss, s.end = (float(z[q]) for q in ("T0", "peak", "kiss", "end")); s.steps = z["steps"]; s.done = float(z["done"]) if "done" in z.files else s.peak
        q = np.unique(np.r_[s.T0, s.steps[(s.steps > s.T0) & (s.steps < s.peak)], s.peak]); s._k = (q, np.linspace(0, 1, len(q)))
        for kd in np.unique(s.kind): m = s.kind == kd; s.p[m] = np.clip(s.p[m] / max(1e-6, np.percentile(s.p[m], 95)), 0, 1.2)

    def prog(s, t): return float(np.interp(t, *s._k))
    def of(s, *kinds): return np.where(np.isin(s.kind, kinds))[0]

    def rate(s, idx, w=.25):
        g = np.arange(0, s.end, .05); h = np.histogram(s.t[idx], bins=np.r_[g, g[-1] + .05])[0] / .05; k = np.hanning(int(w / .05) * 2 + 1); return g, np.convolve(h, k / k.sum(), "same")


def lad(e, th, now, t, n=12, up=26):
    """Ступени аккорда от звучащей ноты вверх — для переливов."""
    _, m, root = now(t); ch = harmony(th["tune"], th["bar"], th["key"], th["minor"], th.get("pickup", 0))[0]; q = sorted({12 * o + (v + root - ch[0]) % 12 for o in range(4, 9) for v in ch}); return [v for v in q if m - 7 <= v <= m + up][:n]


def heart(T, t, g=.5): T.low(t, 43, g, 0, 90); T.low(t + .19, 41, g * .68, 0, 80)


# ---------------- готовые механики ----------------
def s11(T, e, th):
    tch, bed, bb = e.of("касание"), e.of("дно", "шарики"), e.of("капля"); plop = e.t[e.of("моти")]; now = score(T, e, th, np.sort(np.r_[tch, bed, bb, e.of("моти", "стенка")]), until=e.kiss - .3, t0=.7, gain=.56); rg = T.rg
    for j, t in enumerate((plop.min(), plop[plop > plop.min() + 1].min())):                                  # пара плюхается: тяжёлый «бульк» и горсть капель
        T.fol(t, "slime", .30, .2 * (-1) ** j, -2, keep=True); T.low(t, 45 + 5 * j, .75, 0, 170); T.fol(t + .05, "drop", .50, .2 * (-1) ** j, -9 + 3 * j, keep=True)
        for a in range(8): T.fol(t + .16 + .055 * a + rg.uniform(0, .03), "drop", .20 * (1 - .08 * a), rg.uniform(-.6, .6), rg.uniform(-3, 8))
    for i in thin(e, tch, 11): t, x, q = e.t[i], e.x[i], e.prog(e.t[i]); T.fol(t, "marble", .05, x, 6, bright=.6); T.fol(t + .045, "drop", .30, x, -6 + 9 * q, spread=4); T.low(t, now(t)[1], .20, x)          # шарик вошёл в воду: касание — и бульк
    for i in thin(e, bed, 8): T.fol(e.t[i], "marble", .15, e.x[i], -7 + 5 * e.prog(e.t[i]), bright=.30)                                                                                # под водой глухо
    for i in thin(e, e.of("стенка"), 6): T.fol(e.t[i], "cup", .11, e.x[i], 3, bright=.6, wet=.4)
    for i in thin(e, bb, 7): T.fol(e.t[i], "drop", .12, e.x[i], rg.uniform(3, 10))
    for i in e.of("пол"): T.fol(e.t[i], "wood", .30, e.x[i], 0); T.fol(e.t[i] + .01, "marble", .16, e.x[i], 0)
    for i in thin(e, e.of("о моти"), 4): T.fol(e.t[i], "bounce", .10, e.x[i], 4)
    T.swarm(*e.rate(np.r_[tch, bed]), th["bed"], .22, -4); T.breath(e.kiss); T.fol(e.kiss, "kiss", .34, 0, keep=True); T.low(e.kiss, 48, .5, 0, 120)
    for a, v in enumerate(lad(e, th, now, e.kiss, 9)): T.note(e.kiss + .06 + .075 * a, "waterglass", v, .34, .5 * math.sin(a * 1.3), wet=.6, tag="перелив"); T.fol(e.kiss + .06 + .075 * a, "drop", .10, -.5 * math.sin(a * 1.3), 2 + a)
    heart(T, e.kiss + .75)


def s12(T, e, th):
    ball, fl, night = e.of("шар"), e.of("цветок"), 17.6; now = score(T, e, th, np.sort(np.r_[ball, fl]), until=e.kiss - .4, gain=.50); rg = T.rg
    for i in thin(e, ball, 9): t, q = e.t[i], e.prog(e.t[i]); T.fol(t, "drop", .22 + .1 * e.p[i], e.x[i], -5 + 6 * q); T.fol(t + .006, "stone", .06, e.x[i], 0, bright=.5); T.low(t, now(t)[1], .24, e.x[i])     # шар лёг на лист кувшинки
    for i in thin(e, e.of("деление"), 8): T.fol(e.t[i], "marble", .15, e.x[i], 4); T.fol(e.t[i] + .045, "marble", .11, -e.x[i], 7)
    for i in thin(e, fl, 9): T.fol(e.t[i] + .02, "pop", .10 + .12 * e.p[i], e.x[i], 8 - 9 * min(1, e.p[i]), bright=.75)                                                                                          # бутон раскрылся: дальний — выше и тише
    for i in thin(e, e.of("шаг"), 5): T.fol(e.t[i], "wood", .06, e.x[i], 2, bright=.6)
    T.breath(night + 1.15); T.low(night + 1.15, now(night)[2] + 36, .9, 0, 260); T.fol(night + 1.15, "drop", .35, 0, -12, wet=.6, keep=True)                                                                     # солнце коснулось воды
    for a, v in enumerate(reversed(lad(e, th, now, night, 9))): T.note(night + .12 + .115 * a, "softglass", v, .32, -.6 + .15 * a, wet=.6, tag="перелив")
    g, r = e.rate(fl); T.swarm(g, r * 6 * np.clip((g - night) / .6, 0, 1), th["bed"], .20, 4)                                                                                                                 # волна ночи: тысячи цветов
    ns = [m for m, _ in th["tune"] if m]; ns = ns[1:4] + ns[4:7] + ns[-6:]                                                                                                                                       # сердца вокруг пары: удар и три ноты песни
    for j, b in enumerate(e.steps):
        heart(T, b, .55)
        for d in range(2): T.note(b + .28 + .42 * d, "softglass", ns[(2 * j + d) % len(ns)], .42, .4 * (-1) ** (j + d), wet=.6)
    for i in thin(e, e.of("звезда"), 7): T.note(e.t[i], "softglass", 84 + (0, 3, 7, 12)[int(rg.integers(4))] + 9 - 12, .07, e.x[i], wet=.7, tag="аккорд", dur=.5)


def s14(T, e, th):
    sh, cl, gold, hit, bloom = e.of("осколок"), e.of("щелчок"), e.of("золото", "стекло"), e.of("удар"), e.of("цветок"); rg = T.rg; clang = e.peak; now = score(T, e, th, np.sort(np.r_[sh, cl, gold, hit, bloom, e.of("капля")]), until=clang - 1.6, t0=.5, gain=.50)
    ht = np.unique(np.round(e.t[hit], 2)); ht = ht[np.r_[True, np.diff(ht) > .5]]
    for j, t in enumerate(ht):                                                  # тарелка упала: «вдох», живой треск и тёплый удар снизу
        T.breath(t); T.fol(t, "plate", .40, 0, -4 + .4 * j, wet=.45, keep=True); T.low(t, 40, .85, 0, 170)
        for a in range(5 + j): T.fol(t + .03 + .28 * rg.random() ** .7, "ice", .13, rg.uniform(-.6, .6), rg.uniform(0, 6))
    for i in thin(e, sh, 10): T.fol(e.t[i], "cup", .10 + .06 * e.p[i], e.x[i], rg.uniform(1, 8), bright=.8); rg.random() < .3 and T.fol(e.t[i] + .02, "marble", .08, -e.x[i], 6)                                 # осколки
    for i in thin(e, cl, 10): T.fol(e.t[i], "tick", .20, e.x[i], -5 + 8 * e.prog(e.t[i]), bright=.8)                                                                                                         # кусочек встал на место
    for i in thin(e, e.of("золото"), 9): T.fol(e.t[i], "drop", .15, e.x[i], -4 + rg.uniform(0, 8)); T.low(e.t[i], now(e.t[i])[1], .10, 0, 50)                                                              # золото капает в трещину
    for t in np.unique(np.round(e.t[e.of("готово")], 2)):                       # склеено: аккорд
        _, m, root = now(t); T.low(t, root + 36, .5, 0, 160); [T.note(t + .05 * a, "porcelain", root + 60 + v, .26, .4 * (-1) ** a, wet=.6, tag="аккорд") for a, v in enumerate((0, 4, 7))]
    for i in e.of("моти"): T.fol(e.t[i], "bounce", .16 * e.p[i], e.x[i], 4)
    for i in thin(e, bloom, 9): T.fol(e.t[i], "pop", .20, e.x[i], 2 + rg.uniform(0, 7))
    for i in thin(e, e.of("капля"), 5): T.fol(e.t[i], "drop", .07, e.x[i], rg.uniform(4, 10))
    T.swarm(*e.rate(sh), th["bed"], .12, 6)
    for t in e.t[e.of("сердце")][::2]: heart(T, t, .55)
    T.breath(clang, .2); T.low(clang, 36, 1.0, 0, 320); T.fol(clang, "cup", .5, 0, -7, wet=.7, keep=True); T.fol(clang + .02, "chime", .22, 0, 0, wet=.6, keep=True)                                            # не разбилась: долгий чистый звон
    for a, (m, g) in enumerate(((48, .5), (60, .5), (67, .34), (72, .3), (76, .24))): T.note(clang + .012 * a, "bowl", m, g, .3 * (-1) ** a, wet=.6)
    ns = [m for m, _ in th["tune"] if m][-15:]                                  # лепестки летят, мотив допевает
    for a, m in enumerate(ns[:11]): T.note(clang + .55 + .31 * a, "porcelain", m, .44, .5 * math.sin(a), wet=.6)
    g = np.arange(clang, clang + 3.5, .05); T.swarm(g, 200 * np.exp(-(g - clang - .2) / .9) * (g > clang), "sugar", .16, 5)
    for i in thin(e, e.of("лепесток"), 8): T.fol(e.t[i], "pop", .10, e.x[i], 7, bright=.8)


def s16(T, e, th):
    ball, flip = e.of("шар"), e.of("переворот"); lead = np.sort(np.r_[ball, e.of("мелодия")]); now = score(T, e, th, lead, until=e.peak - .1, t0=.4, gain=.50, low=.36); rg = T.rg; st = np.r_[e.steps, 1e9]
    for i in thin(e, ball, 10): t = e.t[i]; k = int(np.searchsorted(st, t)); T.fol(t, "marble", .17 - .02 * k, e.x[i], (-7, -3, 1, 5, 8)[k] + rg.uniform(-1, 1), bright=(.55, .65, .75, .85, .9)[k]); k < 2 and T.low(t, now(t)[1], .22, e.x[i], 60)                 # шарики мельчают — звук тоньше
    f = e.t[flip]
    for t in e.steps:                                                           # мир переворачивается, каждый шар делится на 4
        a = f[(f > t - 2) & (f < t + .5)]; a0 = a.min() if len(a) else t - 1.2; T.low(a0, 41, .55, 0, 220); T.fol(a0 + .02, "wood", .16, 0, -7); T.breath(t)
        for j in range(8): T.fol(t + .028 * j, "pop", .26 * (1 - .07 * j), rg.uniform(-.7, .7), -3 + 1.6 * j)
        T.low(t, 46, .6, 0, 150)
    T.swarm(*e.rate(ball), th["bed"], .26, 0); k = e.peak; T.breath(k); T.fol(k, "kiss", .34, 0, keep=True); T.low(k + .01, 36, .9, 0, 280); T.fol(k + .03, "chime", .24, 0, 0, wet=.6, keep=True); T.fol(k + .02, "cup", .34, 0, 2, wet=.6, keep=True)     # поцелуй — и колба разлетается звёздами
    for a, v in enumerate(lad(e, th, now, k, 13, 30)): T.note(k + .05 + .062 * a, "vibes", v, .36, .7 * math.sin(a * 1.1), wet=.6, tag="перелив")
    g = np.arange(k, k + 3.4, .05); T.swarm(g, 260 * np.exp(-(g - k) / 1.1), "sand", .24, 6)                                                             # песок улетает вверх
    pat = [m for m, _ in th["tune"]][-16:] + [60, 72, 76, 79, 84, 88, 91, 96]
    for a, m in enumerate(pat[:22]): T.note(k + 1.0 + .24 * a, "vibes", m, .34 * (1 - a / 60), .5 * math.sin(a * .9), wet=.6)
    for i in thin(e, e.of("звезда", "созвездие"), 7): T.fol(e.t[i], "marble", .08, e.x[i], 9, wet=.5)


FN = {11: s11, 12: s12, 14: s14, 16: s16}


def make(k):
    import sketch_sound as SS
    e, th = EvH(k), TH[k]; T = Track(e.end, seed=100 + k, room=th["room"]); (FN.get(k) or SS.FN[k])(T, e, th); return T.render(th.get("aim"), (e.T0, e.peak)), T, e


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for k in [int(a) for a in sys.argv[1:]] or TH:
        a = time.time(); o, T, e = make(k); save(OUT / f"{k}.wav", o); r = report(o, f"№{k}"); print(json.dumps(r, ensure_ascii=False), f"нот мелодии {getattr(T, 'notes', 0)}, {time.time() - a:.0f} с\n    слой: (как вышло, дБ к мелодии; поправка)", T.lv, "верх ×", T.crisp, flush=True)
