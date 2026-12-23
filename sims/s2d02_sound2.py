"""Звук сцен «SHADOW GARDEN» (12), «GOLDEN TREE» (14), «SUN HOURGLASS» (16): тот же движок и то же правило, что у №1–10 —
каждая нота выбита касанием (шар лёг на лист, осколок стукнул о пол, шарик упал на песок), хлопки — отдельно, фоновой музыки нет.
События отдали сами сцены (s2d02_events.harvest). Запуск: python3 s2d02_sound2.py [номера] → out/s2d02/snd/<номер>.wav + .json.
№11 (вода), 13, 15, 17 — темы для других файлов и запаса; прежний звук №11 — в истории git, на новый движок переведём вместе с самой механикой."""
import os; [os.environ.setdefault(q, "1") for q in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")]      # четыре механики сразу: иначе потоки душат друг друга
import math, sys, time
import numpy as np
from s2d02_sound import EV, OUT, boom, bubbles, finish, groove, music, off
from sound_kit import Track, harmony, tune

ROW = "C4:1.5 C4:1.5 | C4 D4:.5 E4:1.5 | E4 D4:.5 E4 F4:.5 | G4:3 | C5:.5 C5:.5 C5:.5 G4:.5 G4:.5 G4:.5 | E4:.5 E4:.5 E4:.5 C4:.5 C4:.5 C4:.5 | G4 F4:.5 E4 D4:.5 | C4:3"
GREEN = "A4 | C5:2 D5 | E5:1.5 F5:.5 E5 | D5:2 B4 | G4:1.5 A4:.5 B4 | C5:2 A4 | A4:1.5 G#4:.5 A4 | B4:2 G#4 | E4:2 A4 | C5:2 D5 | E5:1.5 F5:.5 E5 | D5:2 B4 | G4:1.5 A4:.5 B4 | C5:1.5 B4:.5 A4 | G#4:1.5 F#4:.5 G#4 | A4:3 | A4:2"
TOREADOR = "C5 D5:.75 C5:.25 A4 A4 | A4:.75 G4:.25 A4:.75 Bb4:.25 A4:2 | Bb4 G4:.75 C5:.25 A4:2 | F4 D4:.75 G4:.25 C4:2 | C5 D5:.75 C5:.25 A4 A4 | A4:.75 G4:.25 A4:.75 Bb4:.25 A4:2 | Bb4 G4:.75 C5:.25 A4 F4 | G4 C5 F4:2"
JOY = "E4 E4 F4 G4 | G4 F4 E4 D4 | C4 C4 D4 E4 | E4:1.5 D4:.5 D4:2 | E4 E4 F4 G4 | G4 F4 E4 D4 | C4 C4 D4 E4 | D4:1.5 C4:.5 C4:2 | D4 D4 E4 C4 | D4 E4:.5 F4:.5 E4 C4 | D4 E4:.5 F4:.5 E4 D4 | C4 D4 G4:2 | E4 E4 F4 G4 | G4 F4 E4 D4 | C4 C4 D4 E4 | D4:1.5 C4:.5 C4:2"
BELLS = "Bb4 A4:.5 Bb4:.5 G4 | Bb4 A4:.5 Bb4:.5 G4 | Bb4 A4:.5 Bb4:.5 G4 | Bb4 A4:.5 Bb4:.5 G4 | D5 C5:.5 D5:.5 Bb4 | D5 C5:.5 D5:.5 Bb4 | D5 C5:.5 D5:.5 Bb4 | D5 C5:.5 D5:.5 Bb4"
STAR = "C4 C4 G4 G4 | A4 A4 G4:2 | F4 F4 E4 E4 | D4 D4 C4:2 | G4 G4 F4 F4 | E4 E4 D4:2 | G4 G4 F4 F4 | E4 E4 D4:2 | C4 C4 G4 G4 | A4 A4 G4:2 | F4 F4 E4 E4 | D4 D4 C4:2"
BACH = " | ".join(" ".join((p + " " + " ".join(p.split()[2:])) for _ in (0, 1)) for p in ("C4 E4 G4 C5 E5", "C4 D4 A4 D5 F5", "B3 D4 G4 D5 F5", "C4 E4 G4 C5 E5", "C4 E4 A4 E5 A5", "C4 D4 F#4 A4 D5", "B3 D4 G4 D5 G5", "B3 C4 E4 G4 C5"))

TH = {
    11: dict(name="DOUBLE DROP", inst="waterglass", tune=tune(ROW, up=12), key=0, minor=False, bar=3, bpm=(118, 176), room=1.5, bed="beads", pop="брызги", tau=(.12, .40), cap="вода в стакане · «Row, Row, Row Your Boat» · бульки и стекло"),
    12: dict(name="SHADOW GARDEN", inst="softglass", tune=tune(GREEN), key=9, minor=True, bar=3, pickup=1, bpm=(126, 172), room=2.4, bed="sugar", pop="бутон", tau=(.16, .70), cap="шар лёг на лист — стеклянная челеста · «Зелёные рукава» · раскрылся цветок — «поп»"),
    13: dict(name="FIRE VS WATER", inst="ember", tune=tune(TOREADOR), key=5, minor=False, bar=4, bpm=(104, 144), room=1.5, bed="stick", pop="чмок", tau=(.10, .30), cap="угольки против капель · «Тореадор» · в конце тёплый «пшш»"),
    14: dict(name="GOLDEN TREE", inst="porcelain", tune=tune(JOY, up=12), key=0, minor=False, bar=4, bpm=(120, 160), room=2.2, bed="beads", pop="черепок", tau=(.12, .45), cap="осколок стукнул — фарфор на ноте · «Ода к радости» · кусочек встал на место — «щёлк-поп»"),
    15: dict(name="CRACKING ICE", inst="icebell", tune=tune(BELLS, up=5), key=0, minor=True, bar=3, bpm=(126, 184), room=2.4, bed="stick", pop="наледь", tau=(.15, .60), cap="ледяные колокольчики по краю озера · «Щедрик» · хруст и хлопок льда"),
    16: dict(name="SUN HOURGLASS", inst="vibes", tune=tune(BACH, .25, up=12), key=0, minor=False, bar=4, bpm=(62, 84), room=2.0, bed="sand", pop="зерно", tau=(.14, .50), cap="шарик лёг на горку — вибрафон · прелюдия Баха · стеклянная крупинка"),
    17: dict(name="JELLY", inst="jelly", tune=tune(STAR, up=12), key=0, minor=False, bar=4, bpm=(108, 160), room=2.2, bed="sugar", pop="рот", tau=(.12, .40), cap="желе · «Ты мигай, звезда ночная» · «хлюп» и звёздочки"),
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


def far(ts, t, d=.25):
    """Какие из моментов t дальше d секунд от ts."""
    ts = np.sort(np.asarray(ts, float))
    if not len(ts): return np.ones(len(t), bool)
    i = np.clip(np.searchsorted(ts, t), 1, max(1, len(ts) - 1)); return np.minimum(np.abs(t - ts[i - 1]), np.abs(t - ts[np.minimum(i, len(ts) - 1)])) > d


# ---------------- сцены ----------------
def s12(T, e, th):
    """Сад тени: шар лёг на лист — нота «Зелёных рукавов»; в тени раскрылся цветок — мягкий «поп»; шар разделился — «плип». Ночью цветы хлопают волной вверх, сердца пары допевают."""
    ball, fl, dv, night = e.of("шар"), e.of("цветок"), e.of("деление"), 17.6; end = float(e.t[ball].max()); sun = night + 1.15
    now = music(T, e, th, e.t[ball], e.x[ball], np.minimum(1, e.p[ball]), until=end); a = bubbles(T, e, th, now, dv, "росток", until=end, sem=(1, 7), burst=2, echo=False); i = fl[far(a, e.t[fl], .16)]; bubbles(T, e, th, now, i, "бутон", until=end, sem=(-4, 5), burst=1)
    T.breath(sun); T.low(sun, now(night)[2] + 36, .9, 0, 260); T.fol(sun, "drop", .30, 0, -12, wet=.6, keep=True)                                                                              # солнце коснулось воды
    n = 0; u = night + .42; w = e.t[fl]                                         # волна ночи: раскрываются тысячи цветов — хлопки бегут всё выше и чаще, фразами по пять
    while u < 21.2:
        q = (u - night) / 3.6; j = int(np.argmin(np.abs(w - u)))
        if abs(u - sun) > .12 and n % 6 != 5: T.pop(float(w[j]) if abs(w[j] - u) < .03 else u, "бутон", .72 + .22 * q, .85 * math.sin(n * 1.9), -7 + 2.4 * (n % 6) + 6 * q)
        u += .150 - .050 * q; n += 1
    ns = [m for m, _ in th["tune"] if m]; ns = ns[1:4] + ns[4:7] + ns[-6:]                                                                                                                       # сердца вокруг пары: каждое вспыхнуло — нота песни и «поп»
    for j, b in enumerate(e.steps):
        heart(T, b, .55); T.pop(b + .09, "бутон", .70, .3 * (-1) ** j, 2 + j)
        for d in range(2): T.knock(b + .28 + .42 * d, "softglass", ns[(2 * j + d) % len(ns)], .80, .4 * (-1) ** (j + d), .8, wet=.5)


def s14(T, e, th):
    """Золотое дерево: осколки стучат об пол и друг о друга — «Ода к радости» на фарфоре; кусочки встают на место — «щёлк-поп»; золото каплет; дерево зацвело — почки хлопают."""
    sh, cl, gold, glass, bloom = (e.of(q) for q in ("осколок", "щелчок", "золото", "стекло", "цветок")); rg = T.rg; clang = e.peak; ht = np.unique(np.round(e.t[e.of("удар")], 2)); ht = ht[np.r_[True, np.diff(ht) > .5]]
    pair = e.of("моти"); land = pair[e.p[pair] > .9]; hit = np.sort(np.r_[sh, cl, glass, land]); hush = [(t - .16, t + .34) for t in ht]; end = float(e.t[e.of("готово")].max()) - .1; now = music(T, e, th, e.t[hit], e.x[hit], np.minimum(1, e.p[hit]), until=end, t0=.5, skip=hush)
    i = np.sort(np.r_[sh, cl, gold]); bubbles(T, e, th, now, i, "черепок", until=end, sem=(-4, 4), burst=1, t0=.5, skip=hush)
    for j, t in enumerate(ht):                                                  # тарелка упала: «вдох», живой треск, тёплый удар снизу и осколки врассыпную
        T.breath(t); T.fol(t, "plate", .34, 0, -4 + .4 * j, wet=.4, keep=True); T.low(t, 40, .85, 0, 170); [T.pop(t + .085 + .055 * a, "черепок", .85 - .09 * a, .7 * math.sin(a * 2.3 + j), 5 - 1.6 * a + .5 * j) for a in range(4)]
    for t in np.unique(np.round(e.t[gold], 1)):                                 # золото капает в трещину — тихо, между нотами
        if off(T, t, .07) and min((abs(v - t) for v in T.popt), default=9) > .07: T.fol(t, "drop", .09, rg.uniform(-.4, .4), -4 + rg.uniform(0, 8))
    for t in np.unique(np.round(e.t[e.of("готово")], 2)):                       # склеено: пальцем по краю — короткое трезвучие
        _, m, root = now(t); T.low(t, root + 36, .5, 0, 160); [T.knock(t + .055 * a, "porcelain", root + 60 + v, .62, .4 * (-1) ** a, .4) for a, v in enumerate((0, 4, 7))]
    for i in pair: off(T, e.t[i]) and T.fol(e.t[i], "bounce", .16 * e.p[i], e.x[i], 4)
    for a in np.unique(np.round(e.t[land], 2)):                                 # пара приземлилась на воду: капли падают обратно — «плип-плип» вверх, и снова тишина перед ударом
        d = np.sort(e.t[e.of("капля")]); d = d[(d > a + .06) & (d < a + .62)]; last = -9.0; n = 0
        for v in d:
            if v - last >= .115 and off(T, v): last = v; T.pop(v, "брызги", .74 - .05 * n, .6 * math.sin(n * 2.1 + a), -3 + 3 * n); n += 1
    b = np.sort(e.t[bloom]); u = float(b[0]); n = 0; ns = [m for m, _ in th["tune"] if m]                                                                                                       # дерево цветёт: почки — хлопки вверх, на каждую четвёртую ветка звенит нотой «Оды»
    while u < b[-1] + .05:
        q = (u - b[0]) / max(.1, b[-1] - b[0]); j = int(np.argmin(np.abs(b - u))); t = float(b[j]) if abs(b[j] - u) < .04 else u
        if n % 4 == 0: T.knock(t, "porcelain", ns[(n // 4) % len(ns)], .85, .6 * math.sin(n * .9), .5, wet=.45); T.low(t, ns[(n // 4) % len(ns)], .25, 0, 80)
        elif n % 8 != 7: T.pop(t, "бутон", .80, .8 * math.sin(n * 1.7), -5 + 2.5 * (n % 4) + 6 * q)
        u += .165 - .035 * q; n += 1
    for t in e.t[e.of("сердце")][::2]: heart(T, t, .55); T.pop(t + .10, "бутон", .7, 0, 3)
    T.breath(clang, .2); T.low(clang, 36, 1.0, 0, 320); T.fol(clang, "cup", .42, 0, -7, wet=.6, keep=True); T.fol(clang + .02, "chime", .16, 0, 0, wet=.6, keep=True)                          # не разбилась: чистый звон, а потом лепестки допевают мотив
    for a, m in enumerate((48, 60, 67, 72, 76)): T.knock(clang + .012 * a, "porcelain", m + 12, .8 - .1 * a, .3 * (-1) ** a, 1.0, wet=.6)
    ps = np.sort(e.t[e.of("лепесток", "капля")]); ps = ps[ps > clang + .5]
    for a, m in enumerate(ns[-15:][:10]):
        t = clang + .60 + .31 * a; j = int(np.argmin(np.abs(ps - t))) if len(ps) else -1; t = float(ps[j]) if j >= 0 and abs(ps[j] - t) < .06 else t; T.knock(t, "porcelain", m, .80, .5 * math.sin(a), .6, wet=.5)
        if a % 3 != 2: T.pop(t + .155, "бутон", .62, -.6 * math.sin(a * 1.4), 2 + a % 4)
    T.on.sort(); T.popt.sort(); T.span = (max(e.T0, .6), end)


def s16(T, e, th):
    """Солнечные часы: шарик лёг на горку — нота прелюдии Баха; между нотами — стеклянные крупинки; мир перевернулся — каждый шар «поп-поп-поп» на четыре."""
    ball = e.of("шар"); f = np.sort(e.t[e.of("переворот")]); hush = []; k = e.peak
    for t in e.steps: a = f[(f > t - 2) & (f < t + .5)]; hush.append((float(a.min() if len(a) else t - 1.2) - .02, t + .52))
    now = music(T, e, th, e.t[ball], e.x[ball], np.minimum(1, e.p[ball]), until=k - .5, t0=.02, skip=[(t - .16, t + .52) for t in e.steps], low=.30); bubbles(T, e, th, now, ball, "зерно", until=k - .5, t0=.02, skip=[(t - .16, t + .52) for t in e.steps], sem=(-6, 6), burst=1)
    for (a0, _), t in zip(hush, e.steps):                                       # переворот: глубокий «вжух» и волна деления вверх
        T.low(a0, 41, .55, 0, 220); T.fol(a0 + .02, "wood", .12, 0, -7); T.breath(t); T.low(t, 46, .7, 0, 170)
        for j in range(8): T.pop(t + .056 * j, "росток" if j % 2 else "рот", .95 - .05 * j, .8 * math.sin(j * 1.9 + a0), -5 + 1.7 * j)
    F = dict(th, pop="росток"); boom(T, e, F, now, k, (("kiss", .30, 0), ("cup", .26, 2), ("chime", .12, 0)))                                                                               # поцелуй — и колба разлетается звёздами
    st = np.unique(np.round(np.sort(e.t[e.of("люди", "звезда", "созвездие", "песок вверх")]), 3)); st = st[st > k + 1.05]; ns = [m for m, _ in th["tune"]][-16:] + [60, 72, 76, 79, 84, 88, 91, 96]; u = k + 1.10       # песок взлетел, зажигаются звёзды: каждая — нота Баха, между ними «поп» искры
    for a, m in enumerate(ns):
        if u > e.end - .6: break
        j = int(np.argmin(np.abs(st - u))) if len(st) else -1; t = float(st[j]) if j >= 0 and abs(st[j] - u) < .05 else u; T.knock(t, "vibes", m, .90 * (1 - a / 60), .6 * math.sin(a * .9), .6, wet=.5); a % 4 == 0 and T.low(t, m, .25, 0, 90)
        if a % 2: T.pop(t + .125, "зерно", .60 * (1 - a / 60), -.7 * math.sin(a * 1.3), 2 + a % 5)
        u += .25
    T.on.sort(); T.popt.sort(); T.span = (e.T0, k - .5)


FN = {12: s12, 14: s14, 16: s16}


def make(k):
    e, th = EvH(k), TH[k]; T = Track(e.end, seed=100 + k, room=th["room"]); FN[k](T, e, th); T.span = getattr(T, "span", (e.T0, float(e.t[e.of("шар")].max()) if k == 12 else e.peak)); return T.render(th.get("aim"), T.span), T, e


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); ok = True
    for k in [int(a) for a in sys.argv[1:] if a != "force"] or FN: a = time.time(); o, T, e = make(k); ok &= finish(k, o, T, e, T.span, time.time() - a)
    sys.exit(0 if ok else 1)
