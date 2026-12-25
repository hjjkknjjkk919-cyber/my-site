"""Звук сцен ролика s2d06: только события из кадра, без музыки и фона, у каждой сцены свои голоса (s6_voice.py). Формат лучших роликов: сухо, тишина между звуками, низкое тело, к концу громче.
python3 s6_sound.py dragon | … → out/s2d06/sNN.wav (замер look, барьер)   |   python3 s6_sound.py twins — не похожи ли сцены друг на друга"""
import math, sys
import numpy as np
import s6_voice as V
from s3_base import HERE
from s3_sound import SR, lp
from s4_sound import Track, chosen, look, quiet
from sound_kit import save

FPS = 60; D = HERE / "out" / "s2d06"; rg = np.random.default_rng(61); CX, CY, RI = 1235.0, 540.0, 490.0
pan = lambda x: (np.asarray(x) - CX) / 520
def load(no): z = np.load(D / f"s{no:02d}.npz"); return {k: z[k] for k in z.files}


def crowd(t, g, top, n):
    """Разом звучащая тысяча не громче, чем положено толпе: сила ряда g ограничена кривой top (по кадрам)."""
    fr = np.minimum(n - 1, (np.asarray(t) * FPS).astype(int)); E = np.convolve(np.bincount(fr, g ** 2, minlength=n), np.ones(3) / 3, "same"); return g * np.sqrt(np.minimum(1, top ** 2 / np.maximum(E, 1e-12)))[fr]


def dragon(z):
    """№1: каждый съеденный шарик — глоток («гу-ап», низкая кожа поднимается), каждый вылетевший — «та» по краю барабанчика, поэтому из хвоста слышно «та-та-та»; когда шаров тысячи — дождь по палатке.
    Укус хвоста — щелчок кожи, тишина, вопрос «у-уп?», потом большой барабан и ливень."""
    n = len(z["cnt"]); M = Track(n / FPS, (1.0, 1.8)); T = np.arange(n) / FPS; done, bite, rel = (float(z[k]) for k in ("done", "bite", "rel")); up = lambda q: np.interp(q, [0, 5, 9, 12, done, bite], [.62, .66, .78, 1.05, 1.0, .8])
    e, b, h = z["eats"], z["births"], z["hits"]; cnt = np.interp(e[:, 0], T, z["cnt"]); r = lambda q: 44 * np.maximum(1, np.interp(q, T, z["cnt"])) ** -.2595
    own = []; last = -9.0                                                           # глотки: каждый слышен, пока их не больше 8 в секунду; дальше их подхватывает дробь
    for t, x, y, i in e:
        if t - last < np.interp(t, [0, 6, 10, 13], [.055, .085, .110, .125]): continue
        last = t; own.append(t); M.add("глоток", t, V.ghe(.9, float(np.interp(t, [0, 12], [0, 1]))), 1.0 * float(up(t)) * rg.uniform(.85, 1), float(pan(x)))
    bank = [V.tap(196 * 2 ** (a / 6), .8) for a in range(12) for _ in range(8)]; cls = lambda t: np.clip(np.round(6 * np.log2(44 / r(t)) * .52), 0, 11).astype(int)
    t = e[:, 0] + rg.uniform(0, 1 / 60, len(e)); M.swarm("съеден", t, cls(t) * 8 + rg.integers(0, 8, len(t)), crowd(t, .55 * rg.uniform(.6, 1, len(t)), np.interp(T, [0, 8, 11, 13], [.5, .42, .48, .55]), n), pan(e[:, 1]), bank)
    few = b[b[:, 0] < 9.0]; k = 0; last = -9.0
    for t, x, y, i, m in few:                                                       # вылетели трое: три щелчка подряд
        for q in range(int(m)):
            u = max(t + .030 * q, last + .021)
            if u - t > .20: break
            last = u; k += 1; M.add("вылет", u, V.na(330 * (44 / float(r(t))) ** .62, .9, float(np.interp(t, [0, 7], [.046, .020]))), (.62 - .07 * q) * float(up(t)) * rg.uniform(.85, 1), float(pan(x)))
    lot = b[b[:, 0] >= 9.0]; t = np.repeat(lot[:, 0], 3) + rg.uniform(0, .05, 3 * len(lot)); bank2 = [V.na(520 * 2 ** (a / 8), .7, .012) for a in range(8) for _ in range(8)]; M.swarm("вылет", t, rg.integers(0, 64, len(t)), crowd(t, .40 * rg.uniform(.5, 1, len(t)), np.interp(T, [9, 11, 13, 14], [.40, .46, .55, .5]), n), pan(np.repeat(lot[:, 1], 3)) + rg.uniform(-.1, .1, len(t)), bank2)
    h = h[(h[:, 0] < bite - .02)]; g = np.minimum(h[:, 3] / 900, 1.1) ** 1.2 * (r(h[:, 0]) / 44) ** .7; M.swarm("удары", h[:, 0] + np.where(h[:, 0] > 6, rg.uniform(0, 1 / 40, len(h)), 0), cls(h[:, 0]) * 8 + rg.integers(0, 8, len(h)), crowd(h[:, 0], .62 * g, np.interp(T, [0, 6, 10], [.6, .30, .25]), n), pan(h[:, 1]), bank)
    c = z["cnt"]; a = np.arange(done + .02, bite - .05, .0032); g = .055 * np.interp(a, [done, bite], [1, .5]) * rg.uniform(.3, 1, len(a)); M.swarm("ползёт", a, (8 + rg.integers(0, 4, len(a))) * 8 + rg.integers(0, 8, len(a)), g, .8 * np.cos(np.interp(a, T, np.radians(z["phi"]))), bank)      # чешуя шуршит по шарам, пока дракон гонится за хвостом
    M.add("укус", bite + .02, V.snap_(), 1.0); M.add("вопрос", bite + .27, V.what(), .62); M.add("взрыв", rel, V.bass(), 1.12); q = 1500; u = rg.random(q) ** 1.35 * (n / FPS - rel - .12) + .03; M.swarm("ливень", rel + u, rg.integers(3, 11, q) * 8 + rg.integers(0, 8, q), .30 * np.interp(u, [0, .15, .8, 1.4], [.5, 1, .55, .10]) * rg.uniform(.3, 1, q), rg.uniform(-1, 1, q), bank)
    return M, dict(глотков=len(own), съедено=len(e), вылетов=int(b[:, 4].sum()), ударов=len(h))


def penguin(z):
    """№2: нырнул — «плюм», выскочили двое — «шлёп-шлёп» и «меп»; столкнулись — «пуф»; каждая трещина — «пиу» озёрного льда; в конце льдина с гулом расходится."""
    n = len(z["cnt"]); M = Track(n / FPS, (.8, .8)); T = np.arange(n) / FPS; tb = float(z["tb"]); F, O, h = z["falls"], z["outs"], z["hits"]; c = lambda t: np.interp(t, T, z["cnt"]); up = lambda t: np.interp(t, [0, 6, 11, tb], [.75, .72, .85, 1.0]); own = []
    g = lambda t, k: k * np.maximum(1, c(t) / 34) ** -.42
    for t, x, *_ in F: M.add("нырнул", t + .02, V.kerplunk(), float(g(t, 1.0) * up(t)) * rg.uniform(.85, 1), float(pan(x)))
    last = -9.0
    for k, (t, x, y, *_) in enumerate(O):
        M.add("шлёп", t + rg.uniform(0, .012), V.pat(.9), float(g(t, .62) * up(t)) * rg.uniform(.8, 1), float(pan(x)))
        if t - last > (.30 if k < 14 else .55) and rg.random() < (.9 if k < 14 else .35): last = t; own.append(t); M.add("меп", t + .10, V.mep(rg.uniform(370, 520)), .42 * float(up(t)), float(pan(x)))
    e = h[(h[:, 0] < tb)]; q = np.minimum(e[:, 3] / 800, 1.0) ** 1.1; bank = [V.pof(v) for v in (.5, 1.0) for _ in range(40)]; M.swarm("пуф", e[:, 0], (q > .5) * 40 + rg.integers(0, 40, len(e)), crowd(e[:, 0], .55 * q, np.interp(T, [0, 5, 10, tb], [.45, .30, .34, .40]), n), pan(e[:, 1]), bank)
    import s6_penguin as S; s = S.Scene(); tc = [t for t in s.tc if .3 < t < tb]
    for k, t in enumerate(tc): M.add("трещина", t, V.lake(1, rg.uniform(.75, 1.25)), .34 + .30 * k / len(tc), float(pan((s.E[s.tc.index(t)][0][0] + C_[0]))))
    M.add("льдина", tb, V.floe(), 1.0); e = h[h[:, 0] >= tb][:600]; M.swarm("брызги", tb + rg.random(260) ** 1.2 * (n / FPS - tb - .12), rg.integers(0, 40, 260), .22 * rg.uniform(.4, 1, 260), rg.uniform(-1, 1, 260), [.8 * V.kerplunk(.7) for _ in range(40)])
    return M, dict(нырков=len(F), вынырков=len(O), мепов=len(own), трещин=len(tc), столкновений=int((h[:, 0] < tb).sum()))


def glass(z):
    """№3: удар — «тк» ногтем по стеклу, линия стала стенкой — лист садится в свинец (большой ниже и тяжелее); шарик зажат — дробь всё чаще, тишина, и всё окно вспыхивает звоном."""
    n = len(z["cnt"]); M = Track(n / FPS, (.32, .8)); tt = float(z["tt"]); tg = z["tg"]; Q = [q[~np.isnan(q[:, 0])] for q in z["Q"]]; ar = np.array([.5 * abs(np.dot(q[:, 0], np.roll(q[:, 1], -1)) - np.dot(q[:, 1], np.roll(q[:, 0], -1))) for q in Q]) / (math.pi * 482 ** 2); mid = np.array([q.mean(0) for q in Q]); f = np.clip(405 * (np.maximum(ar, 1e-4) / .08) ** -.17, 340, 1050); big = np.clip(ar / .12, 0, 1); up = lambda t: np.interp(t, [0, 6, tt], [.75, .80, 1.0]); last = -9.0; own = 0
    for t, x, y, _ in z["hits"]:
        if t - last < .034: continue
        last = t; own += 1; M.add("удар", t + rg.uniform(0, .004), V.peck(), .58 * float(up(t)) * rg.uniform(.8, 1), x / 482)
    for k, t in enumerate(tg): M.add("стекло", t, V.pane(f[k], 1.0, big[k]), (.62 + .40 * big[k]) * float(up(t)) * rg.uniform(.88, 1), mid[k, 0] / 482)
    u = tt + .32; M.add("свет", u - .02, V.sun(), .62)
    for k in np.argsort(np.hypot(*mid.T)): M.add("звон", u + np.hypot(*mid[k]) / 482 * .75 + rg.uniform(.02, .16), V.ting(f[k] * 1.25), .20 + .16 * big[k], mid[k, 0] / 482)
    return M, dict(ударов=own, стёкол=len(tg))


def neck(z):
    """№4: поделился — «пок» пробирки (мельче — выше), зёрна в горлышке — палка дождя; в конце одно последнее зерно."""
    n = len(z["cnt"]); M = Track(n / FPS, (.25, .0)); T = np.arange(n) / FPS; sp = z["split"]; th = np.sort(z["thru"]); f = lambda k: 104 * 2 ** (k * .265); up = lambda t: np.interp(t, [0, 5, 9.5, 14, 18], [.62, .8, 1.0, .95, .55]); a = sp[sp[:, 3] < 5]
    for t, x, y, k in a: M.add("пок", t, V.tube(f(k)), (.80 - .05 * k) * rg.uniform(.85, 1), float(pan(x)))
    b = sp[sp[:, 3] >= 5]; bank = [V.tube(f(k)) for k in range(5, 11) for _ in range(12)]; t = b[:, 0] + rg.uniform(0, 1 / 50, len(b)); M.swarm("дробь", t, (b[:, 3].astype(int) - 5) * 12 + rg.integers(0, 12, len(b)), crowd(t, .55 * rg.uniform(.6, 1, len(b)), np.interp(T, [0, 6, 9, 11], [.45, .50, .62, .5]), n), pan(b[:, 1]), bank)
    g = [V.bead(v) for v in (430, 560, 720, 930) for _ in range(24)]; t = th + rg.uniform(-.01, .02, len(th)); M.swarm("зерно", t, rg.integers(0, 96, len(t)), .46 * up(t) * rg.uniform(.35, 1, len(t)), rg.uniform(-.35, .35, len(t)), g); u = t + np.interp(t, [4, 18], [.62, .42]); m = u < n / FPS - .03; M.swarm("куча", u[m], rg.integers(0, 48, m.sum()), .40 * up(u[m]) * rg.uniform(.35, 1, m.sum()), rg.uniform(-.6, .6, m.sum()), g)
    M.add("последнее", float(th[-1]) + .40, V.bead(820, 1.0), 1.0); return M, dict(делений=len(sp), зёрен=len(th))


def holes(z):
    """№5: проглотила — «ффуп» задом наперёд, выплюнула двоих — «пфу-пфу» (синяя дыра ниже, оранжевая выше); сходятся — «вум-вум-вум» всё чаще; слились — тишина, удар и перекраска-трещотка от середины к краю."""
    n = len(z["cnt"]); M = Track(n / FPS, (.05, .0)); T = np.arange(n) / FPS; e, o, me, wv = z["eats"], z["outs"], float(z["meet"]), float(z["wave"]); px = lambda t, k: float(pan(np.interp(t, T, z["hx"] if k == 0 else z["gx"]))); up = lambda t: np.interp(t, [0, 5, 10, me - 1.7, me], [.50, .55, .90, .85, .30]); last = -9.0; own = 0
    for t, x, y, k, c in e:
        if t - last < np.interp(t, [0, 7, 11], [.05, .085, .115]): continue
        last = t; own += 1; M.add("глоток", max(0, t - .115), V.suck((.86, 1.22)[int(k)]), float(up(t)) * rg.uniform(.75, 1) * .95, px(t, k))
    bank = [V.spat(f) for f in (.86, 1.22) for _ in range(30)]; r = np.repeat(o, 2, 0); t = r[:, 0] + np.tile([0, .042], len(o)) + rg.uniform(0, .012, len(r)); M.swarm("выдох", t, r[:, 3].astype(int) * 30 + rg.integers(0, 30, len(r)), crowd(t, .50 * up(t) * rg.uniform(.6, 1, len(r)), np.interp(T, [0, 7, 10, me], [.55, .42, .36, .2]), n), pan(r[:, 1]), bank)
    M.add("сходятся", me - 1.7, V.chirp(1.7), .95); M.add("слились", wv - .02, V.implode(), 1.15); q = len(z["I"][-int(z["m"][-1]):]); d = 486 * np.sqrt(rg.random(q)); u = wv + d / 1250 + rg.uniform(0, .05, q); M.swarm("перекраска", u, rg.integers(0, 60, q), .30 * rg.uniform(.3, 1, q), rg.uniform(-1, 1, q), [V.flip() for _ in range(60)])
    return M, dict(глотков=own, съедено=len(e), выдохов=len(r))


C_ = (CX, CY)
NAMES = dict(dragon=1, penguin=2, glass=3, neck=4, holes=5)


def twins(near=5.4, far=3.4):
    """Правило №1: звук каждой сцены свой. Голоса не повторяются (по коду), состав звука у соседей отличается не меньше чем на 5,4 дБ (как у лучших роликов), у любых двух — на 3,4."""
    import inspect, re
    from scipy import signal
    from scipy.io import wavfile
    S = {f"s{n:02d}": globals()[k] for k, n in NAMES.items() if (D / f"s{n:02d}.wav").exists()}; tool = {"mix", "late", "modes", "hiss", "fade", "glide", "env", "live", "lp", "bend"}; use = {k: set(re.findall(r"\bV\.(\w+)", inspect.getsource(f))) - tool for k, f in S.items()}; ed = np.geomspace(60, 14000, 25); mel = {}; cen = {}; R = []; bad = []
    for k in S: r, a = wavfile.read(D / f"{k}.wav"); a = a.astype(float) / (32768 if a.dtype == np.int16 else 1); f, _, Z = signal.stft(a.mean(1), r, nperseg=1536, noverlap=1296, boundary=None, padded=False); p = (np.abs(Z) ** 2).mean(1); v = np.array([p[(f >= u) & (f < w)].sum() for u, w in zip(ed, ed[1:])]); mel[k] = 10 * np.log10(v / v.sum() + 1e-6); cen[k] = int((p * f).sum() / p.sum())
    K = list(S)
    for i, a in enumerate(K):
        for b in K[:i]: d = float(np.sqrt(((mel[a] - mel[b]) ** 2).mean())); same = use[a] & use[b]; j = int(a[1:]) - int(b[1:]) == 1; R.append((round(d, 1), b, a, j)); (d < (near if j else far) or same) and bad.append((b, a, round(d, 1), sorted(same)))
    print("центр, Гц:", cen); print("соседи:", " ".join(f"{b[1:]}–{a[1:]} {d}" for d, b, a, n in R if n)); print("самые похожие:", " ".join(f"{b[1:]}–{a[1:]} {d}" for d, b, a, _ in sorted(R)[:12])); print("барьер «звук не повторяется»:", bad or "пройден"); return bad


if __name__ == "__main__":
    bad = []
    if sys.argv[1] == "twins": sys.exit(bool(twins()))
    for k in sys.argv[1:]: M, info = globals()[k](load(NAMES[k])); o = M.out(); print(info); bad += look(o, M, k); save(D / f"s{NAMES[k]:02d}.wav", o)
    sys.exit(bool(bad))
