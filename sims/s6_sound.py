"""Звук сцен ролика s2d06: только события из кадра, без музыки и фона, у каждой сцены свои голоса (s6_voice.py). Формат лучших роликов: сухо, тишина между звуками, низкое тело, к концу громче.
python3 s6_sound.py dragon | … → out/s2d06/sNN.wav (замер look, барьер)   |   python3 s6_sound.py twins — не похожи ли сцены друг на друга"""
import math, sys
import numpy as np
import s6_voice as V
from s3_base import HERE
from s3_sound import SR, lp
from s4_sound import Track, chosen, look, quiet
from motion_check import runs
from sound_kit import save

FPS = 60; D = HERE / "out" / "s2d06"; rg = np.random.default_rng(61); CX, CY, RI = 1235.0, 540.0, 490.0
pan = lambda x: (np.asarray(x) - CX) / 520
def load(no): z = np.load(D / f"s{no:02d}.npz"); return {k: z[k] for k in z.files}


def crowd(t, g, top, n):
    """Разом звучащая тысяча не громче, чем положено толпе: сила ряда g ограничена кривой top (по кадрам)."""
    fr = np.minimum(n - 1, (np.asarray(t) * FPS).astype(int)); E = np.convolve(np.bincount(fr, g ** 2, minlength=n), np.ones(3) / 3, "same"); return g * np.sqrt(np.minimum(1, top ** 2 / np.maximum(E, 1e-12)))[fr]


def front(t, g, gap):
    """Кого слышно отдельно: самые сильные, не чаще чем раз в gap секунд (gap может меняться по времени). Остальные — тихая толпа позади. Возвращает маску."""
    t = np.asarray(t, float); g = np.broadcast_to(np.asarray(g, float), t.shape); m = np.zeros(len(t), bool); gp = np.broadcast_to(np.asarray(gap, float), t.shape); T = []
    for i in np.argsort(-g, kind="stable"):
        k = np.searchsorted(T, t[i])
        if (k == 0 or t[i] - T[k - 1] >= gp[i]) and (k == len(T) or T[k] - t[i] >= gp[i]): T.insert(k, t[i]); m[i] = True
    return m


def loudest(h, k):
    """Не больше k самых сильных ударов за кадр: остальных в толпе всё равно не слышно."""
    f = (h[:, 0] * FPS).astype(int); q = np.lexsort((-h[:, 3], f)); f = f[q]; first = np.r_[0, np.where(np.diff(f))[0] + 1]; rank = np.arange(len(f)) - np.repeat(first, np.diff(np.r_[first, len(f)])); q = np.sort(q[rank < k]); return h[q]


def dragon(z):
    """№1: каждый съеденный шарик — глоток («гу-ап», низкая кожа поднимается), каждый вылетевший — «та» по краю барабанчика, поэтому из хвоста слышно «та-та-та»; когда шаров тысячи — дождь по палатке. Шар о шар — та же кожа, но выше.
    Укус хвоста — щелчок кожи, тишина, вопрос «у-уп?», потом большой барабан и ливень."""
    n = len(z["cnt"]); M = Track(n / FPS, (1.0, 1.8)); T = np.arange(n) / FPS; done, bite, rel = (float(z[k]) for k in ("done", "bite", "rel"))
    w = np.interp(z["cnt"], [1, 3, 9, 27, 71, 225, 627, 1591, 2063, 3767], [0, 1.0, 2.5, 4.5, 6.0, 8.0, 10, 12, 13, 14]) + np.arange(n) * 1e-7; A = lambda *q: np.interp(q, w, T); up = lambda q: np.interp(q, [*A(0, 5, 9, 12), done, bite], [.62, .66, .78, 1.05, 1.0, .8])      # сведение настроено по числу шаров: A переводит его шкалу в секунды сцены
    e, b, h = z["eats"], z["births"], z["hits"]; cnt = np.interp(e[:, 0], T, z["cnt"]); r = lambda q, k=math.log(44 / float(z["R"][-1])) / math.log(z["cnt"].max()): 44 * np.maximum(1, np.interp(q, T, z["cnt"])) ** -k
    own = []; last = -9.0                                                           # глотки: каждый слышен, пока их не больше 8 в секунду; дальше их подхватывает дробь
    for t, x, y, i in e:
        if t - last < np.interp(t, A(0, 6, 10, 13), [.055, .085, .110, .125]): continue
        last = t; own.append(t); M.add("глоток", t, V.ghe(.9, float(np.interp(t, A(0, 12), [0, 1]))), 1.0 * float(up(t)) * rg.uniform(.85, 1), float(pan(x)))
    bank = [V.tap(196 * 2 ** (a / 6), .8) for a in range(12) for _ in range(8)]; cls = lambda t: np.clip(np.round(6 * np.log2(44 / r(t)) * .52), 0, 11).astype(int)
    t = e[:, 0] + rg.uniform(0, 1 / 60, len(e)); M.swarm("съеден", t, cls(t) * 8 + rg.integers(0, 8, len(t)), crowd(t, .55 * rg.uniform(.6, 1, len(t)), np.interp(T, A(0, 8, 11, 13), [.5, .42, .48, .55]), n), pan(e[:, 1]), bank)
    few = b[b[:, 0] < A(9)[0]]; k = 0; last = -9.0
    for t, x, y, i, m in few:                                                       # вылетели трое: три щелчка подряд
        for q in range(int(m)):
            u = max(t + .030 * q, last + .021)
            if u - t > .20: break
            last = u; k += 1; M.add("вылет", u, V.na(330 * (44 / float(r(t))) ** .62, .9, float(np.interp(t, A(0, 7), [.046, .020]))), (.62 - .07 * q) * float(up(t)) * rg.uniform(.85, 1), float(pan(x)))
    lot = b[b[:, 0] >= A(9)[0]]; t = np.repeat(lot[:, 0], 3) + rg.uniform(0, .05, 3 * len(lot)); bank2 = [V.na(520 * 2 ** (a / 8), .7, .012) for a in range(8) for _ in range(8)]; M.swarm("вылет", t, rg.integers(0, 64, len(t)), crowd(t, .40 * rg.uniform(.5, 1, len(t)), np.interp(T, A(9, 11, 13, 14), [.40, .46, .55, .5]), n), pan(np.repeat(lot[:, 1], 3)) + rg.uniform(-.1, .1, len(t)), bank2)
    h = loudest(h[(h[:, 0] < bite - .02)], 45); g = np.minimum(h[:, 3] / 1150, 1.1) ** 1.2 * (r(h[:, 0]) / 44) ** .7 * np.where(h[:, 4] == 3, .8, 1); M.swarm("удары", h[:, 0] + np.where(h[:, 0] > A(6)[0], rg.uniform(0, 1 / 40, len(h)), 0), np.minimum(11, cls(h[:, 0]) + 2 * (h[:, 4] == 3)) * 8 + rg.integers(0, 8, len(h)), crowd(h[:, 0], .62 * g, np.interp(T, A(0, 6, 10), [.6, .30, .25]), n), pan(h[:, 1]), bank)
    c = z["cnt"]; a = np.arange(done + .02, bite - .05, .0032); g = .055 * np.interp(a, [done, bite], [1, .5]) * rg.uniform(.3, 1, len(a)); M.swarm("ползёт", a, (8 + rg.integers(0, 4, len(a))) * 8 + rg.integers(0, 8, len(a)), g, .8 * np.cos(np.interp(a, T, np.radians(z["phi"]))), bank)      # чешуя шуршит по шарам, пока дракон гонится за хвостом
    M.add("укус", bite + .02, V.snap_(), 1.0); M.add("вопрос", bite + .27, V.what(), .62); M.add("взрыв", rel, V.bass(), 1.12); q = 1500; u = rg.random(q) ** 1.35 * (n / FPS - rel - .12) + .03; M.swarm("ливень", rel + u, rg.integers(3, 11, q) * 8 + rg.integers(0, 8, q), .30 * np.interp(u, [0, .15, .8, 1.4], [.5, 1, .55, .10]) * rg.uniform(.3, 1, q), rg.uniform(-1, 1, q), bank)
    return M, dict(глотков=len(own), съедено=len(e), вылетов=int(b[:, 4].sum()), ударов=len(h))


def egg(z):
    """№2: каждая монета слышна отдельно — звон и «ток» скорлупы, который поднимается, пока яйцо наполняется; мимо — по маминой чешуе; четыре трещины, каждая сильнее; тишина, верх отлетает, монеты сыплются наружу, малыш пищит."""
    n = len(z["cnt"]); M = Track(n / FPS, (.35, .25)); T = np.arange(n) / FPS; tb = float(z["tb"]); h = z["hits"]; N = float(z["cnt"].max()); fill = lambda t: np.interp(t, T, z["cnt"]) / N; up = lambda t: np.interp(t, [0, 1.0, 1.6, 4, 9, 13, tb], [.90, .78, .60, .51, .60, .90, 1.06]); own = []
    ts = z["first"]; h = h[np.argsort(h[:, 0])]; idx = {}                               # миг, когда монета впервые обо что-то ударилась внутри яйца
    for i in np.flatnonzero(np.isfinite(ts) & (ts > 0) & (ts < tb)):
        q = h[(h[:, 5].astype(int) == i) & (h[:, 0] > ts[i] - .03) & (h[:, 3] > 55)]; idx[i] = (float(q[0, 0]), float(q[0, 1])) if len(q) else (float(ts[i]) + .20, EX_)
    a = np.array(sorted(idx.values())); cl = 5 * 8; dense = np.interp(a[:, 0], [3.5, 9], [0, 1]); bank = [V.coin(j * 5 + c, c / 4, 1.0, s) for s in (0, 1) for c in range(5) for j in range(8)]
    for k, (t, x) in enumerate(a[a[:, 0] < 5.0]): own.append(t); M.add("монета", t, V.coin(k * 7 + 1, float(fill(t)), 1.0, float(np.interp(t, [3.5, 9], [0, 1]))), .95 * float(up(t)) * rg.uniform(.82, 1) * np.interp(t, [0, 3, 5], [1, .85, .70]), float(pan(x)))
    b = a[a[:, 0] >= 5.0]; K = (dense[a[:, 0] >= 5.0] > rg.random(len(b))) * cl + np.clip((fill(b[:, 0]) * 4.99).astype(int), 0, 4) * 8 + rg.integers(0, 8, len(b)); M.swarm("монета", b[:, 0], K, .66 * up(b[:, 0]) * rg.uniform(.62, 1, len(b)), pan(b[:, 1]), bank); own += list(b[:, 0])
    c = h[(h[:, 4] == 3) & (h[:, 0] < tb) & (h[:, 3] > 110)]; c = loudest(c, 3); g = np.minimum(c[:, 3] / 900, 1.0) ** 1.15; bk = [V.clink(j, 1.0, s) for s in (0, 1) for j in range(24)]; M.swarm("звяк", c[:, 0] + rg.uniform(0, 1 / 60, len(c)), (c[:, 0] > 7) * 24 + rg.integers(0, 24, len(c)), crowd(c[:, 0], .60 * g * up(c[:, 0]), np.interp(T, [0, 5, 12, tb], [.40, .22, .24, .36]), n), pan(c[:, 1]), bk)
    e = h[(h[:, 4] == 2) & (h[:, 3] > 120)]; e = loudest(e, 2)
    for k, (t, x, y, v, *_) in enumerate(e): M.add("спина", t, V.back_(k), .55 * min(1.0, v / 900) * rg.uniform(.8, 1), float(pan(x)))
    for k, (t, _) in enumerate(z["kicks"]): M.add("трещина", float(t), V.cracks(k + 1), .74 + .12 * k, float(pan(EX_)))
    M.add("верх", tb, V.hatch(), 1.25, float(pan(EX_))); M.add("россыпь", tb + .10, V.spill(), .46, .1); c = h[(h[:, 4] == 3) & (h[:, 0] >= tb) & (h[:, 3] > 130)]; c = loudest(c, 5); g = np.minimum(c[:, 3] / 1000, 1.0) ** 1.1; M.swarm("звяк", c[:, 0] + rg.uniform(0, 1 / 60, len(c)), 24 + rg.integers(0, 24, len(c)), crowd(c[:, 0], .55 * g, np.interp(T, [tb, tb + .3, tb + 1.2, tb + 2], [.80, .72, .36, .22]), n), pan(c[:, 1]), bk)
    M.add("писк", tb + 1.36, V.peep_(), .62, float(pan(EX_))); d = np.sort(own); return M, dict(монет=len(own), мимо=len(e), звяков=len(c), наибольшая_пауза=round(float(np.diff(np.r_[0, d]).max()), 2))


def eyes(z):
    """№3: у каждой пары век свой стук (большие ниже); сначала россыпь, потом волны, потом все 300 глаз — один удар сердца. Темнота, тишина, вспышка: глаза распахиваются волной от середины."""
    n = len(z["cnt"]); M = Track(n / FPS, (.70, .50)); T = np.arange(n) / FPS; q = np.load(D / "s03_nest.npz"); P, r = q["P"], q["r"]; f = 196 * (62 / r) ** 1.02; x = pan(P[:, 0]); E = z["E"]; i = E[:, 1].astype(int); ta, td, tl = (float(z[k]) for k in ("ta", "td", "tl")); up = lambda t: np.interp(t, [0, 1.2, 3, 8, ta, td], [.95, .50, .31, .42, .80, 1.0])
    cls = np.clip(np.round(np.log(r / 26) / np.log(62 / 26) * 9), 0, 9).astype(int); bank = [V.lid(196 * (62 / (26 * (62 / 26) ** (c / 9))) ** 1.02) for c in range(10) for _ in range(14)]; t = E[:, 0] + .062 + rg.uniform(0, 1 / 45, len(E)); g = .50 * (r[i] / 40) ** .55 * up(E[:, 0]) * rg.uniform(.75, 1, len(E)); M.swarm("веки", t, cls[i] * 14 + rg.integers(0, 14, len(E)), crowd(t, g, np.interp(T, [0, 3, 7, ta, td], [.70, .27, .31, .40, .42]), n), x[i], bank)
    for k in np.argsort(z["op"]): u = float(z["op"][k]); u >= 0 and M.add("открылся", u + .03, V.wake_(f[k] * 1.5), .40 * (r[k] / 44) ** .4 * float(np.interp(u, [0, .3, .8, 1.6], [1, .55, .24, .15])) * rg.uniform(.75, 1), float(x[k]))
    psi = z["psi"]; b = [float(v) / FPS for v in np.where(np.diff(psi) < -.5)[0]]; c = [float(z["c"][min(n - 1, int((v + .1) * FPS))]) for v in b]; own = [(v, h) for v, h in zip(b, c) if h > .42 and v < td - .3]
    for v, h in own: M.add("сердце", v + .070, V.pulse_(h), .80 * max(0.0, (h - .36) / .64) ** 1.2)
    M.add("темнота", td + .070, V.hush_(), .86); M.add("вспышка", tl - .005, V.flare(), .95); d = np.hypot(P[:, 0] - CX - 6, P[:, 1] - CY + 30) / 2900
    for k in np.argsort(d): M.add("распахнулся", tl + .02 + float(d[k]) * 1.7 + rg.uniform(0, .07), V.wake_(f[k] * 1.5), .12 * (r[k] / 40) ** .5 * rg.uniform(.7, 1), float(x[k]))
    for k, u in enumerate((.30, .41, .57)): M.add("писк", tl + u, V.glee(k), .26 - .03 * k, (-.5, .45, .05)[k])
    M.add("подмигнул", tl + .80 + .075, V.lid(300, 1.0), .62, .1); M.add("подмигнул", tl + 1.12, V.wake_(430), .50, .1); return M, dict(морганий=len(E), ударов=len(own), первый_удар=round(own[0][0], 1), глаз=2 * len(P))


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
    for k in range(len(tg)): M.add("второй свет", u + 1.12 + .78 * (float(mid[k] @ (.83, .56)) / 482 + .95) / 1.9 - .03, V.ting(f[k] * 1.25), .11 + .08 * big[k], mid[k, 0] / 482)      # как в s6_glass.sweep
    return M, dict(ударов=own, стёкол=len(tg))


def neck(z):
    """№4: поделился — «пок» пробирки (мельче — выше), зёрна в горлышке — палка дождя; в конце одно последнее зерно."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.3, -0, -0)); T = np.arange(n) / FPS; sp = z["split"]; th = np.sort(z["thru"]); f = lambda k: 300 * 2 ** (k * .19); up = lambda t: np.interp(t, [0, 5, 9.5, 14, 18], [.62, .8, 1.0, .95, .55]); a = sp[sp[:, 3] < 5]
    for t, x, y, k in a: M.add("пок", t, V.tube(f(k)), (.80 - .05 * k) * rg.uniform(.85, 1), float(pan(x)))
    b = sp[sp[:, 3] >= 5]; bank = [V.tube(f(k)) for k in range(5, 11) for _ in range(12)]; t = b[:, 0] + rg.uniform(0, 1 / 50, len(b)); w = front(t, rg.random(len(t)), np.interp(t, [5, 8, 11], [.075, .062, .070])); K = (b[:, 3].astype(int) - 5) * 12 + rg.integers(0, 12, len(b)); X = pan(b[:, 1])
    M.swarm("пок", t[w], K[w], .78 * up(t[w]) * rg.uniform(.75, 1, w.sum()), X[w], bank); w = ~w; M.swarm("дробь", t[w], K[w], crowd(t[w], .30 * rg.uniform(.5, 1, w.sum()), np.full(n, .17), n), X[w], bank)
    g = [V.bead(v) for v in (430, 560, 720, 930) for _ in range(24)]; t = th + rg.uniform(-.01, .02, len(th)); M.swarm("зерно", t, rg.integers(0, 96, len(t)), .46 * up(t) * rg.uniform(.35, 1, len(t)), rg.uniform(-.35, .35, len(t)), g); u = t + np.interp(t, [4, 18], [.62, .42]); m = u < n / FPS - .03; M.swarm("куча", u[m], rg.integers(0, 48, m.sum()), .40 * up(u[m]) * rg.uniform(.35, 1, m.sum()), rg.uniform(-.6, .6, m.sum()), g)
    M.add("последнее", float(th[-1]) + .40, V.bead(820, 1.0), 1.0); return M, dict(делений=len(sp), зёрен=len(th))


def holes(z):
    """№5: проглотила — «ффуп» задом наперёд, выплюнула двоих — «пфу-пфу» (синяя дыра ниже, оранжевая выше); сходятся — «вум-вум-вум» всё чаще; слились — тишина, удар и перекраска-трещотка от середины к краю."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.1, -0.4, -0)); T = np.arange(n) / FPS; e, o, me, wv = z["eats"], z["outs"], float(z["meet"]), float(z["wave"]); px = lambda t, k: float(pan(np.interp(t, T, z["hx"] if k == 0 else z["gx"]))); up = lambda t: np.interp(t, [0, 5, 10, me - 1.7, me], [.50, .55, .90, .85, .30]); last = -9.0; own = 0
    for t, x, y, k, c in e:
        if t - last < np.interp(t, [0, 7, 11], [.07, .115, .150]): continue
        last = t; own += 1; q = (.86, 1.22)[int(k)]; g = float(up(t)) * rg.uniform(.8, 1); M.add("глоток", max(0, t - .115), V.suck(q), .95 * g, px(t, k)); M.add("двое", t + .030, V.spat(q), 1.05 * g, px(t, k) - .15); M.add("двое", t + .078, V.spat(q * 1.26), .95 * g, px(t, k) + .15)
    bank = [V.spat(f) for f in (.86, 1.22) for _ in range(30)]; r = np.repeat(o, 2, 0); t = r[:, 0] + np.tile([0, .042], len(o)) + rg.uniform(0, .012, len(r)); M.swarm("выдох", t, r[:, 3].astype(int) * 30 + rg.integers(0, 30, len(r)), crowd(t, .50 * up(t) * rg.uniform(.6, 1, len(r)), np.interp(T, [0, 7, 10, me], [.16, .15, .15, .10]), n), pan(r[:, 1]), bank)
    M.add("сходятся", me - 1.7, V.chirp(1.7), .95); M.add("слились", wv - .02, V.implode(), 1.15); q = len(z["I"][-int(z["m"][-1]):]); d = 486 * np.sqrt(rg.random(q)); u = wv + d / 1250 + rg.uniform(0, .05, q); M.swarm("перекраска", u, rg.integers(0, 60, q), .30 * rg.uniform(.3, 1, q), rg.uniform(-1, 1, q), [V.flip() for _ in range(60)])
    return M, dict(глотков=own, съедено=len(e), выдохов=len(r))


def gems(z):
    """№6: камень на игле — тяжёлое «ток» с хрустом, осколки сыплются кварцевой галькой (чем полнее, тем короче и глуше), полон — крышка «ток» и волна звона снизу вверх."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.3, -0.4, -0.6)); T = np.arange(n) / FPS; br, full = z["br"], float(z["full"]); K = len(br); up = lambda q: np.interp(q, [0, 7, K - 1], [.28, .56, 1.0]); bank = [V.shard(f) for f in (900, 1080, 1290, 1540) for _ in range(20)]
    for t, x, y, k in br:
        M.add("раскол", t, V.cleave(k / K), 1.0 * float(up(k)), float(pan(x)))
        m = 54; d = np.interp(k / K, [0, 1], [.62, .20]); u = t + .05 + d * (.12 + .88 * rg.beta(1.6, 2.0, m)) + rg.exponential(.05, m); a = rg.uniform(-1, 1, m); M.swarm("крошка", u, rg.integers(0, 80, m), .42 * up(k) * rg.uniform(.25, 1, m) ** 1.6 * np.interp(u - t, [0, .2, .9], [1, .9, .35]), a, bank)
    M.add("крышка", full + .20, V.cleave(1.0), .60); q = 240; d = rg.random(q); f = rg.choice([660, 830, 990, 1240], q); ge = [V.gleam(v) for v in (660, 830, 990, 1240) for _ in range(8)]; M.swarm("блеск", full + .10 + d * .55 + rg.uniform(0, .05, q), np.searchsorted([660, 830, 990, 1240], f) * 8 + rg.integers(0, 8, q), .11 * rg.uniform(.4, 1, q), rg.uniform(-1, 1, q), ge)
    return M, dict(камней=K, осколков=int(z["m"][-1]))


def clock(z):
    """№7: ход часов «тик-так», каждое новое колесо — латунное «клац», всё ниже; крутят последнее — тугой скрип; первые раскручиваются до воя; одно за другим лопаются."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.2, 0.4, -0.2)); ta, tu, bk, bg, O = z["ta"], float(z["turn"]), float(z["back"]), z["bang"], z["O"]; x = pan(O[:, 0])
    for q, t in enumerate(np.arange(.02, tu - .1, .25)): M.add("ход", t, V.tock(1.0 - q % 2), .55, float(x[0]))
    for k in range(1, len(ta)): M.add("колесо", ta[k], V.cog(k), .66 * rg.uniform(.92, 1), float(x[k]))
    M.add("скрип", tu, V.strain(bg[0] - tu - .10), .62, float(x[-1])); s0 = bk + 1.05; M.add("вой", s0, V.whirl(bg[0] - s0), .72, float(x[1]))
    for k, t in enumerate(bg): M.add("лопнула", t, V.snapoff(k), (1.15 if k == 0 else .74) * rg.uniform(.9, 1), float(x[k]))
    q = 150; u = bg[0] + .25 + rg.random(q) ** .8 * (n / FPS - bg[0] - .45); M.swarm("зубья", u, rg.integers(0, 40, q), .30 * rg.uniform(.2, 1, q) * np.interp(u, [bg[-1], n / FPS], [1, .3]), rg.uniform(-1, 1, q), [V.tock(rg.uniform(-.6, 1.4)) for _ in range(40)]); return M, dict(колёс=len(ta))


def gate(z):
    """№8: дверца «кла-ток» на каждого, кто попал домой (у трёх стенок высота своя), остальные тыкаются в доски «туп»; последние дверцы громче — их ждёшь; все дома — девять щеколд разом."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.4, -0.4, 1)); T = np.arange(n) / FPS; e, h, end = z["ev"], z["hits"], float(z["end"]); up = lambda t: np.interp(t, [0, 4, 11, end], [.13, .17, .46, 1.0]); f = (1.0, .84, 1.17); last = -9.0; nx = np.r_[e[1:, 0], 99.0]
    for (t, x, y, i, k), g in zip(e, nx): t = max(t, last + .045); last = t; M.add("дверца", t, V.flap(f[int(k)], 1.0, g - t > .30), float(up(t)) * rg.uniform(.85, 1), float(pan(x + CX)))
    q = h[(h[:, 3] < 3) & (h[:, 2] > 500)]; q = q[chosen(np.c_[q[:, 0], q[:, 2]], .120, last=list(e[:, 0]))]
    for t, x, w, k in q: M.add("доска", t, V.bump(), float(np.interp(t, [0, 6, 14], [.16, .28, .46])) * min(1, w / 800), float(pan(x + CX)))
    M.add("щеколды", end + .10, V.latch(), .70); return M, dict(дверец=len(e), досок=len(q))


def portal(z):
    """№9: вошёл — «вжип» вверх, вышли двое — «ву-ву» вниз, шаров больше — всё ниже и чаще; дальше порталы стрекочут; круг полон — захлопнулись."""
    n = len(z["cnt"]); M = Track(n / FPS, (0.1, -0, -0.6)); T = np.arange(n) / FPS; o, full, h = z["outs"], float(z["full"]), z["hits"]; c = lambda t: np.interp(t, T, z["cnt"]); up = lambda t: np.interp(t, [0, 5, 10, full], [.50, .55, .80, 1.0]); last = -9.0; own = 0
    for t, x, m, k in o:
        if t - last < np.interp(t, [0, 6, 10, 14], [.07, .110, .125, .16]): continue
        last = t; own += 1; g = float(np.interp(math.log2(max(2, c(t))), [1, 6, 11], [1.15, 1.0, .72])); M.add("вжип", t, V.zwip(g), .46 * float(up(t)) * rg.uniform(.8, 1), float(pan(x))); M.add("ву", t + .055, V.woo(g), .92 * float(up(t)) * rg.uniform(.85, 1), float(pan(x)))
    q = o[o[:, 0] > 4.5]; t = q[:, 0] + rg.uniform(0, 1 / 60, len(q)); bank = [V.pip(f) for f in (300, 390, 500, 640) for _ in range(20)]; M.swarm("стрёкот", t, rg.integers(0, 80, len(t)), crowd(t, .50 * rg.uniform(.5, 1, len(t)), np.interp(T, [4, 8, 11, full], [.10, .16, .22, .26]), n), rg.uniform(-.4, .4, len(t)), bank)
    M.add("хлоп", full + .06, V.slam(), 1.15); return M, dict(проходов=len(o), слышно=own)


def hoop(z):
    """№10: пушка «пумф», сетка «шшух», мяч о паркет «бум»; мимо — железный «дон»; гора растёт — удары всё глуше, в кольцо уже не пролезть."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.3, -0.4, -0.2)); T = np.arange(n) / FPS; h, sh, se, end = z["hits"], z["shots"], z["seen"], float(z["end"]); up = lambda t: np.interp(t, [0, 5, 12, end], [.46, .50, .80, 1.0]); d = lambda t, a, b: float(np.interp(t, [0, 6, 14], [a, b, b]))
    s = sh[sh[:, 0] > 0]; [M.add("пушка", t, V.pumpf(), d(t, .62, .30) * float(up(t)) * rg.uniform(.8, 1), -.75) for t, _ in s[chosen(np.c_[s[:, 0], np.ones(len(s))], .085)]]
    q = se[chosen(np.c_[se, np.ones(len(se))], .075)]; [M.add("сетка", t, V.swish(), d(t, .70, .42) * float(up(t)) * rg.uniform(.8, 1), .55) for t in q]
    f = h[(h[:, 4] == 1) & (h[:, 3] > 160)]; f = f[chosen(np.c_[f[:, 0], f[:, 3]], .050)]; [M.add("паркет", t, V.dribble(min(1, w / 900) ** .8), .95 * float(up(t)), float(pan(x))) for t, x, y, w, *_ in f]
    r = h[(h[:, 4] >= 2) & (h[:, 3] > 170)]; r = r[chosen(np.c_[r[:, 0], r[:, 3]], .16)]; [M.add("дужка", t, V.iron(min(1, w / 700)), .60 * float(up(t)), .6) for t, x, y, w, *_ in r]
    P, m = z["P"], np.r_[0, np.cumsum(z["m"].astype(int))]; I = z["I"]; old = {}; k = []                          # мяч упал на мячи: резко потерял скорость вниз
    for i in range(1, n):
        a, b = m[i], m[i + 1]; now = dict(zip(I[a:b].tolist(), P[a:b, 1].tolist())); [k.append((i / FPS, vy, P[a + e, 0])) for e, j in enumerate(I[a:b].tolist()) if j in old and old[j][1] is not None and (vy := old[j][1] - (now[j] - old[j][0])) > 5.5 and now[j] > 470]; old = {j: (y, (y - old[j][0]) if j in old else None) for j, y in now.items()}
    k = np.array(k); k = k[chosen(k[:, :2], .040, last=list(f[:, 0]))]; [M.add("гора", t, V.dribble(min(1, w / 12), .84), .62 * float(up(t)), float(pan(x))) for t, w, x in k]
    return M, dict(бросков=len(s), голов=len(se), паркет=len(f), дужка=len(r), гора=len(k))


def pause(z):
    """№11: слышно того, кого не видно: кроссовки, лапы, крылья; клавиша кассетника — пауза, шаги обрываются, ещё раз — побежал дальше; показали целиком — та же клавиша."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0, 0.1, -0.2)); ph, pa, k = z["ph"], z["pa"].astype(bool), z["k"].astype(int); at = [(math.pi / 2 + .35, math.pi), (math.pi / 2 + .5, math.pi), (.25 * math.pi, 2 * math.pi)]; up = lambda t: float(np.interp(t, [0, 5.4, 6, 11.4, 12, 17.4], [.42, .52, .78, .95, .80, 1.0])); own = [0, 0, 0]; e = 0
    for i in range(1, n):
        if k[i] != k[i - 1] or pa[i]: continue
        a, b = at[k[i]]; j = math.floor((ph[i] - a) / b)
        if j > math.floor((ph[i - 1] - a) / b): t = i / FPS; own[k[i]] += 1; e = -e or 1; M.add("шаг", t, (V.sole, V.stomp, V.wing)[k[i]](), up(t) * rg.uniform(.9, 1), .16 * e)
        if k[i] == 2 and math.floor((ph[i] - a - math.pi) / b) > math.floor((ph[i - 1] - a - math.pi) / b): M.add("шаг", i / FPS, V.wing(.62, True), up(i / FPS), -.16)      # крыло вверх
    for i in np.where(np.diff(pa.astype(int)))[0] + 1: M.add("клавиша", i / FPS, V.deck(bool(pa[i])), .66)
    for i in np.where(np.diff((z["show"] > 0).astype(int)) > 0)[0] + 1: M.add("клавиша", i / FPS, V.deck(), .60)
    return M, dict(шагов=own[0], топотов=own[1], взмахов=own[2])


def jars(z):
    """№12: банка трещит под весом — «крик-крик», лопается — глухой «пок» и осколки, шарики сыплются «чк-чк-чк», стальной шар гудит по полкам; большая банка держится дольше всех и лопается ниже и длиннее."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.35, -0.4, 0.6)); h, b, D, own = z["hits"], z["brk"], z["D"], z["own"].astype(int); end = float(z["end"]); up = lambda t: np.interp(t, [0, 4, 9, end], [.50, .56, .82, 1.0])
    for t, j, x, y, i in b: M.add("банка", t, V.smash(float(j == 12)), (.62 if j == 12 else .70) * float(up(t)), float(pan(x + CX)))
    for j in range(13):
        m = 4 if j < 12 else 9; tb = b[b[:, 1] == j][0, 0]
        for e in range(m):
            i = int(np.argmax(D[:, j] * m > e * .9 + .02)); t = i / FPS
            if i and t < tb - .05: M.add("трещина", t, V.crick(), (.40 + .10 * e / m) * float(up(t)), float(pan(CX + b[b[:, 1] == j][0, 2])))
    q = h[(h[:, 5] > 0) & (h[:, 3] > 60)]; g = np.minimum(q[:, 3] / 520, 1.0) ** 1.1; bank = [V.clack(f) for f in (470, 560, 660, 780, 920) for _ in range(16)]; w = front(q[:, 0], g, .055); K = rg.integers(0, 80, len(q)); X = pan(q[:, 1] + CX); M.swarm("шарик", q[w, 0], K[w], 1.25 * np.minimum(1, .35 + .75 * g[w]) * up(q[w, 0]), X[w], bank); w = ~w; M.swarm("россыпь", q[w, 0], K[w], crowd(q[w, 0], .40 * g[w], np.interp(np.arange(n) / FPS, [0, 9, end], [.16, .20, .28]), n), X[w], bank)
    s = h[(h[:, 5] == 0) & (h[:, 3] > 120)]; s = s[chosen(np.c_[s[:, 0], s[:, 3]], .12)]; [M.add("сталь", r[0], V.bowl(min(1, r[3] / 600)), .85 * float(up(r[0])), float(pan(r[1] + CX))) for r in s]
    p = np.c_[z["sx"], z["sy"]]; L = np.cumsum(np.r_[0, np.hypot(*np.diff(p, axis=0).T)]); T = np.arange(n) / FPS
    for d in np.arange(20, L[-1], 34.0): t = float(np.interp(d, L, T)); v = float(np.interp(t, T[1:], np.diff(L) * FPS)); v > 60 and M.add("катится", t, V.grind(), .30 * min(1, v / 300) * float(up(t)), float(pan(np.interp(t, T, p[:, 0]))))
    return M, dict(банок=len(b), ударов=len(q), стали=len(s))


def unmix(z):
    """№13: всё задом наперёд: каждый удар набухает и обрывается — «вуп, вуп»; чем ближе к началу, тем реже и ровнее; в нуле все шары встают на места одним «так», тишина — и глаз скосился на зрителя."""
    n = len(z["cnt"]); M = Track(n / FPS, (0.3, -0.4, -0)); back, h = z["back"], z["hits"]; T = np.arange(n) / FPS; i0 = int(np.argmax(back <= 0)); at = lambda s: np.interp(-s, -back[:i0 + 1], T[:i0 + 1]); t = at(h[:, 0]); o = np.argsort(t); t, h = t[o], h[o]; end = i0 / FPS; up = lambda q: np.interp(q, [0, 5, 11, end], [.30, .42, .80, 1.0]); L = .105
    k = [i for j, g in ((0, .17), (6, .125), (11.5, .10)) for i in np.where((t >= j) & (t < {0: 6, 6: 11.5, 11.5: 99}[j]))[0][chosen(np.c_[t, h[:, 3]][(t >= j) & (t < {0: 6, 6: 11.5, 11.5: 99}[j])], g)]]; q = [i for i in k if L + .02 < t[i] < end - .75]; f = lambda y: 300 * 2 ** (-(y / 486) * .8)
    for i in q: M.add("вуп", t[i] - L, V.unpop(float(f(h[i, 2])), min(1, h[i, 3] / 700)), .62 * float(up(t[i])) * rg.uniform(.75, 1), float(pan(h[i, 1] + CX)))
    m = (t > 5.5) & (t < end - .5) & (h[:, 3] > 190); u, g = t[m], np.minimum(h[m, 3] / 700, 1); s = rg.random(len(u)) < np.interp(u, [0, 9, end], [.20, .34, .6]); u, g, x = u[s], g[s], h[m, 1][s]; bank = [V.unpop(v, 1.0) for v in (520, 640, 800, 990) for _ in range(16)]; M.swarm("рой", np.maximum(0, u - L), rg.integers(0, 64, len(u)), crowd(u, .30 * g, np.interp(T, [0, 9, end], [.03, .06, .11]), n), pan(x + CX), bank)
    M.add("так", end - .62, V.seat(), .56); M.add("зрачок", end + .11, V.squint(), .55); M.add("взгляд", end + .38, V.glance(), .62, -.35); M.add("взгляд", end + .79, V.glance(1.14), .52, .1); return M, dict(вупов=len(q), рой=len(u), конец=round(end, 2))


def tail(z):
    """№14: чешуя идёт через дыру — «трр-трррр», чем быстрее, тем чаще; кольца ложатся мягкими шлепками; под конец реже и реже, щелчок хвоста — и тихо."""
    n = len(z["cnt"]); M = Track(n / FPS, (0.2, 0.4, -0.8)); T = np.arange(n) / FPS; F, h, sp, end = z["fed"], z["hits"], z["sp"], float(z["end"]); up = lambda t: np.interp(t, [0, 3, 9, end], [.52, .50, .80, 1.0]); d = [F[0] + 6]
    while d[-1] < F.max() - 10: d.append(d[-1] + float(np.interp(d[-1], [0, 900, 3000, 9000], [112, 84, 56, 42])))
    d = np.array(d[:-1]); t = np.interp(d, F, T); v = np.interp(t, T, sp); q = np.arange(len(d)); bank = [V.ridge(f) for f in (820, 930, 1060, 1200, 1360, 1540) for _ in range(12)]
    k = np.clip(np.interp(v, [350, 1500], [0, 5]) + .8 * np.sin(t * 2.1), 0, 5); K = np.round(k).astype(int) * 12 + rg.integers(0, 12, len(t)); g = np.interp(v, [380, 900, 1400], [.50, .34, .27]) * np.where(q % 3 == 0, 1.25, .8) * up(t); M.swarm("тёрка", t, K, g, np.zeros(len(t)), bank)
    e = h[(h[:, 0] < end + .5) & (h[:, 4] > 6)]; e = e[chosen(np.c_[e[:, 0], e[:, 3]], .115)]; [M.add("шлепок", a, V.plump(), .80 * min(1, w / 1100) * float(up(a)) * rg.uniform(.8, 1), float(pan(x + CX))) for a, x, y, w, i in e]
    M.add("хвост", end - .10, V.flick(), .62); G = z["G"][:, -1].astype(float); w = np.hypot(*np.diff(G, axis=0).T); q = int(end * FPS) + 12; q += int(np.argmax(w[q:])); [M.add("хвост", q / FPS + a, V.plump(), b) for a, b in ((.05, .50), (.21, .20), (.35, .11))]      # кончик хвоста выпал из дыры и лёг
    return M, dict(зубцов=len(t), шлепков=len(e))


def cells(z):
    """№15: каждое деление — чистый «поп» губами, у каждого поколения чуть выше; первые клетки перед этим тянутся; ткань готова — два удара сердца."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0, -0, -0)); b, end = z["born"], float(z["end"]); up = lambda t: float(np.interp(t, [0, 4, 9, end], [.44, .50, .78, 1.0])); last = -9.0; own = 0
    for t, x, y, g, *_ in b:
        t = max(t + rg.uniform(0, .016), last + .036)
        if t > end + .02: continue
        last = t; own += 1; M.add("поп", t, V.lip(.78 * 1.045 ** g * rg.uniform(.94, 1.06), 1.0), .92 * up(t) * rg.uniform(.72, 1), float((x - 185.5) / 200))
        if own < 34: M.add("тянется", max(0, t - .165), V.pull(1.09 ** g), .42 * up(t), float((x - 185.5) / 200))
    M.add("сердце", end + .10, V.heart(), 1.05); M.add("сердце", end + .36, V.heart(.8), .95); return M, dict(попов=own, делений=len(b))


def pi(z):
    """№16: каждый удар слышен: «клак» о блок, «док» о стенку; у миллиона килограммов удары сливаются в дрожь, как у монеты на столе, и расходятся обратно; ответ — печать."""
    n = len(z["cnt"]); M = Track(n / FPS, (0.24, -0.3, -0.2)); h = z["hits"]; lock = z["lock"]; up = (.13, .22, .62, 1.0)
    for k in range(4):
        q = h[h[:, 1] == k]; t = q[:, 0]; g = np.minimum(np.diff(np.r_[-9, t]), np.diff(np.r_[t, 99])); slow = g > .020; last = -9.0
        for a, w in q[slow][:, [0, 2]]:
            if a - last < .028: continue
            last = a; M.add("удар", a, V.dok() if w else V.klak(k), (.78 if w else .92) * up[k], -.75 if w else -.55)
        r = t[~slow]
        if len(r): f = np.interp(r, np.linspace(r[0], r[-1], 7), [2, 3, 5, 7, 5, 3, 2]); d = np.maximum(1e-4, np.gradient(r)); bank = [V.spin(330 * 2 ** (a / 5)) for a in range(8) for _ in range(12)]; M.swarm("дрожь", r + rg.uniform(0, .004, len(r)), np.round(f).astype(int) * 12 + rg.integers(0, 12, len(r)), np.minimum(.42, .42 * np.sqrt(d / .02)) * up[k], np.full(len(r), -.6), bank)
        M.add("печать", lock[k] + .02, V.stamp(float(k == 3)), .80 + .24 * (k == 3), .35)
    v = np.where((z["k"] < 4) & (z["slow"] < 1), np.abs(z["R"][:, 3]), 0); s = np.cumsum(v) / FPS / 36; i = np.flatnonzero(np.diff(np.floor(s))) + 1; w = z["k"][i].astype(int); bank = [V.skid(q) for q in range(4) for _ in range(12)]      # большой брусок едет: стык доски каждые 36 px
    M.swarm("едет", i / FPS + rg.uniform(0, .012, len(i)), w * 12 + rg.integers(0, 12, len(i)), .19 * np.array(up)[w] ** .4 * np.sqrt(np.minimum(1, v[i] / 640)) * rg.uniform(.7, 1, len(i)), np.clip((z["R"][i, 1] - 400) / 900, -.6, .6), bank); return M, dict(ударов=len(h), едет=len(i))


def angle(z):
    """№17: ищем угол, как код сейфа: каждое деление — щелчок диска, у 137° деления мельче и щелчки реже; новые семечки шуршат шелухой; код подошёл — ригель, и лепестки раскрываются веером."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.6, -0.2, -0)); a, g, end = z["a"], z["g"], float(z["end"]); T = np.arange(n) / FPS; up = lambda t: float(np.interp(t, [0, 5, 10, end], [.16, .27, .66, 1.0])); c = 0; last = -9.0
    for d in np.r_[np.arange(90.5, 134.9, .5), np.arange(135.0, 137.5, .1)]:
        t = float(np.interp(d, a, T)) if d > a[0] else 0
        if t - last < .046 or t > end - .12: continue
        last = t; c += 1; M.add("диск", t, V.dial(1.0, float(d > 135)), .84 * up(t) * rg.uniform(.82, 1), .12 * (-1) ** c)
    for k in range(2, 19): M.add("диск", float(np.interp(k, g, T)), V.dial(1.0, 0.0), .24 + .010 * k, .5 * math.cos(k * math.pi / 2 - math.pi / 2)); c += 1      # крест: каждое семечко — щелчок
    k = np.arange(int(g[0]) + 1, int(g.max())); t = np.interp(k, g, T); m = (t < end - .2) | (t > end + .7); k, t = k[m], t[m]; r = np.gradient(t) * np.interp(t, [end, end + .7, end + 1.2, end + 2.4], [1, .02, .32, .20]); M.swarm("шелуха", t + rg.uniform(0, .012, len(t)), rg.integers(0, 40, len(t)), .30 * np.minimum(1, np.sqrt(r / .02)) * rg.uniform(.5, 1, len(t)) * np.array([up(q) for q in t]), rg.uniform(-.7, .7, len(t)), [V.husk() for _ in range(40)])
    w = np.abs(np.interp(t, T, a) - 120) < .45; [M.add("диск", float(q), v, g, .4 * math.cos(2.4 * float(j))) for q, j in zip(t[w], k[w]) for v, g in ((V.dial(1.0, 0.0), .34), (V.husk(), .80))]; c += int(w.sum())      # диск стоит на ложном угле: слышно каждое семечко
    M.add("ригель", end - .04, V.unlock(), .62); [M.add("лепесток", end + .02 + .58 * p / 34 + .16 * h + .07, V.petal(rg.uniform(.85, 1.2)), (.58 + .10 * h) * rg.uniform(.7, 1), float(np.cos(-math.pi / 2 + 2 * math.pi * p / 34)) * .8) for h in (0, 1) for p in range(0, 34, 2)]
    return M, dict(щелчков=c, семечек=len(t))


def flail(z):
    """№18: каждый удар — тугой «твак» с железом, цепь звенит на ударах, упавшие шары глухо «пуд»; к концу удары вязнут, мотор стонет и цепь опадает."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.1, -0.4, -0)); h, end = z["hits"], float(z["end"]); up = lambda t: np.interp(t, [0, 4, 9, end], [.34, .42, .78, 1.0]); q = h[h[:, 4] == 9]; k = q[chosen(np.c_[q[:, 0], q[:, 3]], .030)]; last = -9.0
    for t, x, y, w, *_ in k:
        M.add("твак", t, V.thwack(min(1, .45 + w / 1500)), .92 * float(up(t)) * rg.uniform(.85, 1), float(pan(x + CX)))
        if t - last > .30: last = t; M.add("цепь", t + .012, V.rattle(), .62 * float(up(t)), float(pan(x * .5 + CX)))
    e = h[(h[:, 4] == 1) & (h[:, 5] > 0)]; g = np.minimum(e[:, 3] / 900, 1); M.swarm("пуд", e[:, 0], rg.integers(0, 40, len(e)), crowd(e[:, 0], .40 * g, np.interp(np.arange(n) / FPS, [0, 5, 10, end], [.20, .22, .30, .36]), n), pan(e[:, 1] + CX), [V.pud() for _ in range(40)])
    F, sp = z["F"], z["sp"]; o = np.flatnonzero(np.diff(np.sign(F[:, 0])) != 0) + 1; [M.add("вум", max(0, i / FPS - .14), V.heave(), .62 * min(1.0, sp[i] / 1300) * float(np.interp(i / FPS, [0, 3, 9, end], [1, .8, .6, .5])), float(np.sign(F[i, 1])) * .25) for i in o if sp[i] > 260]      # шар проходит низ или верх круга
    [M.add("цепь", end + d, V.rattle(), g, -.1) for d, g in ((-1.12, .34), (-.88, .30), (-.62, .36), (-.40, .44))]                  # застрял: цепь дёргается
    M.add("стон", end - .16, V.groan(), 1.0); return M, dict(ударов=len(q), слышно=len(k), упало=len(e), вумов=len(o))


def escape(z):
    """№19: бильярд: шары стукаются — «клок», борт — «туп», железный край щели — «дзинь»; каждый сбежавший гремит по желобу в лузу, чем позже, тем выше; последнему закрыли дверцу."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0, -0.4, -0)); h, o, end = z["hits"], z["order"], float(z["end"]); up = lambda t: float(np.interp(t, [0, 5, 10, end], [.12, .20, .58, 1.0])); C = {}
    for kind, name, V_, top, g, gap in ((1, "клок", V.ivory, 900, .88, .040), (2, "борт", V.cushion, 1100, .60, .060), (3, "край", V.lip_, 900, .90, .10)):
        q = h[(h[:, 4] == kind) & (h[:, 3] > np.interp(h[:, 0], [0, 6, 9], [420, 300, 90])) & (h[:, 0] < end)]; q = q[chosen(np.c_[q[:, 0], q[:, 3]], gap)] if len(q) else q; C[name] = len(q)
        for t, x, y, v, *_ in q: M.add(name, t, V_(), g * up(t) * min(1, .30 + v / top) * rg.uniform(.85, 1), float(pan(x + 1205)))
    for k, (t, i) in enumerate(o): M.add("луза", t + .03, V.pocket(k), .74 * up(t), .55)
    q = h[(h[:, 0] >= end) & (h[:, 4] == 2) & (h[:, 3] > 60)]; [M.add("борт", t, V.cushion(), .5 * min(1, .3 + v / 1100), float(pan(x + 1205))) for t, x, y, v, *_ in q]
    M.add("дверца", end + .10, V.shutter(), .66); return M, C


def three(z):
    """№20: надувные шарики: удар — «бомп», второй удар натягивает резину до скрипа, третий — «пых»; у каждого из 1 365 хлопков свой звук; последний шарик остаётся один, и слышно каждый его удар."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.6, 0.4, 0.2)); T = np.arange(n) / FPS; h, e, end = z["hits"], z["ev"], float(z["end"]); F = np.array([120, 158, 208, 272, 355, 455.0]); up = lambda t: np.interp(t, [0, 4, 8, 11, end], [.50, .56, .72, .92, .80]); H = h[h[:, 5] > 0]; big = H[H[:, 4] < 3]; sm = H[H[:, 4] >= 3]; last = -9.0
    for t, x, y, v, g, k in big:
        if t - last < .022: continue
        last = t; M.add("бомп", t, V.bomp(F[int(g)]), .92 * float(up(t)) * min(1, .45 + v / 1200), float(pan(x + CX))); k == 1 and g < 2 and M.add("скрип", t + .035, V.squeal(760 * (1 + .35 * g)), .26 * float(up(t)), float(pan(x + CX)))
    [M.add("бомп", t + a, V.bomp(F[0] * f), b * float(up(t)), float(pan(x + CX))) for t, x, y, v, g, k in big if g == 0 and k > 0 for a, b, f in ((.17, .34, 1.04), (.32, .22, 1.08), (.46, .14, 1.12), (.59, .09, 1.15))]      # первый, самый большой, ещё дрожит в полёте
    bank = [V.bomp(F[g]) for g in (3, 4, 5) for _ in range(24)]; g = sm[:, 4].astype(int); w = .34 * np.minimum(1, .4 + sm[:, 3] / 500) * (F[g] / 400) ** -.4; M.swarm("бомп", sm[:, 0], (g - 3) * 24 + rg.integers(0, 24, len(sm)), crowd(sm[:, 0], w, np.interp(T, [0, 6, 9, 11, 14, end], [.22, .20, .16, .16, .16, .26]), n), pan(sm[:, 1] + CX), bank)
    g = e[:, 4].astype(int); few = g < 3
    for t, x, y, r, k in e[few]: M.add("пых", t, V.poof(F[int(k)] * 1.25), 1.0 * float(up(t)), float(pan(x + CX)))
    lot = e[~few][:-1]; g = lot[:, 4].astype(int); bank = [V.poof(F[k] * 1.15) for k in (3, 4, 5) for _ in range(32)]; w = front(lot[:, 0], -g + rg.random(len(g)), .062); K = (g - 3) * 32 + rg.integers(0, 32, len(lot)); X = pan(lot[:, 1] + CX); M.swarm("пых", lot[w, 0], K[w], .84 * up(lot[w, 0]) * rg.uniform(.75, 1, w.sum()), X[w], bank); w = ~w; M.swarm("хлопки вдали", lot[w, 0], K[w], crowd(lot[w, 0], .34 * rg.uniform(.6, 1, w.sum()), np.interp(T, [0, 9, 11, 13, end], [.16, .18, .22, .20, .16]), n), X[w], bank)
    M.add("пых", end - 1 / 60, V.sigh(), 1.0, float(pan(e[-1, 1] + CX))); return M, dict(ударов=len(H), хлопков=len(e))


def chaos(z):
    """№21: каждый маятник, проходя середину, стукает своей бамбуковой трубочкой. Пока все вместе — один чистый «ток», потом стук расслаивается в трещотку и в дождь: расхождение слышно. В конце отпустили — и сто бусин сыплются в кучку."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.4, -0.4, 0.2)); A = z["A"].astype(float); m = len(A); cut = float(z["cut"]); x = np.sin(A[..., 0]) + np.sin(A[..., 1]); y = np.cos(A[..., 0]) + np.cos(A[..., 1]); T = np.arange(n) / FPS; w = np.interp(T[:m], T, np.abs(x - x[:, :1]).mean(1)[np.arange(n).clip(0, m - 1)]); E = []
    for j in range(x.shape[1]):
        i = np.where(np.sign(x[1:, j]) != np.sign(x[:-1, j]))[0]; q = x[i, j] / (x[i, j] - x[i + 1, j] + 1e-12); E += [(float((a + b) / FPS), j, float(np.hypot(x[a + 1, j] - x[a, j], y[a + 1, j] - y[a, j]) * FPS)) for a, b in zip(i, q)]
    E = np.array(sorted(E)); t, j, v = E.T; k = np.clip(np.interp(t, T[:m], w) / .35, 0, 1); up = lambda q: np.interp(q, [0, 6, 9, 13, cut], [.50, .60, .85, 1.0, .95]); c = np.round(12 + 12 * k * (2 * j / 99 - 1)).astype(int); bank = [V.bamboo(590 * 2 ** ((a - 12) / 13)) for a in range(25) for _ in range(4)]
    g = np.clip(v / 6, .25, 1); same = np.array([np.sum(np.abs(t - q) < .010) for q in t]); g = g / np.maximum(1, same) ** .62; w = front(t, g, np.interp(k, [.15, .6], [.004, .058])); K = c * 4 + rg.integers(0, 4, len(t)); X = np.clip((2 * j / 99 - 1) * k, -1, 1) * .8; M.swarm("ток", t[w], K[w], .78 * g[w] * up(t[w]), X[w], bank); w = ~w; M.swarm("дождь", t[w], K[w], .72 * g[w] * up(t[w]) * np.interp(k[w], [.15, .7], [1, .30]), X[w], bank)
    M.add("отпустили", .02, V.unhook(), .36); last = -9.0
    for q, i, s in E[t < 8.5]:
        if q - last > .30: last = q; M.add("воздух", max(0, q - .085), V.swing(), .58 * min(1, s / 9), 0)
    for a in range(2):      # пока все вместе, в тишине между «токами» скрипит петля: рука замерла и пошла назад
        d = np.sign(np.diff(A[:, 0, a])); i = np.where((d[1:] != d[:-1]) & (np.arange(len(d) - 1) > 12) & (np.arange(len(d) - 1) < 8.6 * FPS))[0]
        for q in i / FPS: M.add("петля", q - .02, V.hinge(-1 if a else 1), .34 if a else .46, .25 * (-1 if a else 1))
    M.add("отпустили", cut, V.unhook(), .90); h = z["hits"]; h = h[h[:, 3] > 110]; M.swarm("бусины", h[:, 0], rg.integers(0, 60, len(h)), crowd(h[:, 0], .62 * np.minimum(1, h[:, 3] / 900), np.full(n, .62), n), pan(h[:, 1] + CX), [V.bead_() for _ in range(60)])
    P = z["P"].reshape(n, 100, 2)[int((cut + .55) * FPS):]; s = np.cumsum(np.hypot(*np.moveaxis(np.diff(P, axis=0), -1, 0)), 0) / 40 + rg.random(100); a, b = np.nonzero(np.diff(np.floor(s), axis=0)); q = cut + .55 + (a + 1) / FPS; M.swarm("катятся", q + rg.uniform(0, .016, len(q)), rg.integers(0, 40, len(q)), crowd(q, .30 * rg.uniform(.5, 1, len(q)), np.full(n, .20), n), pan(P[a, b, 0]), [V.rollby() for _ in range(40)])      # бусины ещё перекатываются по чаше
    return M, dict(стуков=len(t), бусин=len(h), катятся=len(q))


def race(z):
    """№22: слышно, кто как едет: доски жёлоба отстукивают каждый стык, упал — «ток», столкнулись — стеклянное «дзик»; первый жмёт на звонок, каждый следующий встаёт в очередь с «тунк»."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.5, -0, -0)); P = z["P"].reshape(n, 10, 2).astype(float); fin = z["fin"]; win = float(fin[0]); up = lambda t: np.interp(t, [0, 5, 10, win, win + .5], [.34, .46, .74, 1.0, .85]); d = np.diff(P, axis=0); E = []
    for i in range(10):                                                              # стыки через каждые 86 px, только пока катится по доске
        x, vx, vy = P[:, i, 0], d[:, i, 0], d[:, i, 1]; k = np.where(np.floor(x[1:] / 86) != np.floor(x[:-1] / 86))[0]; E += [((a + .5) / FPS, x[a], abs(vx[a])) for a in k if abs(vy[a]) < .5 * abs(vx[a]) and abs(vx[a]) > 1.2]
    E = np.array(E); M.swarm("стык", E[:, 0], rg.integers(0, 40, len(E)), .42 * np.minimum(1, E[:, 2] / 9) * up(E[:, 0]) * rg.uniform(.7, 1, len(E)), pan(E[:, 1]), [V.seam() for _ in range(40)])
    h = z["hits"]; q = h[(h[:, 3] > 105)]; q = q[chosen(np.c_[q[:, 0], q[:, 3]], .036)]; [M.add("ток", t, V.plank(), .92 * float(up(t)) * min(1, .30 + v / 620), float(pan(x))) for t, x, y, v, *_ in q]; c = 0; last = -9.0; G = []
    for a in range(10):
        for b in range(a): r = np.hypot(*(P[:, a] - P[:, b]).T); k = np.where((r[1:] < 60) & (r[:-1] >= 60))[0]; G += [((j + 1) / FPS, (P[j, a, 0] + P[j, b, 0]) / 2, (r[j] - r[j + 1]) * FPS) for j in k if (r[j] - r[j + 1]) * FPS > 45]
    for t, x, v in sorted(G):
        if t - last < .045: continue
        last = t; c += 1; M.add("дзик", t, V.glassy(), .90 * float(up(t)) * min(1, .35 + v / 420), float(pan(x)))
    M.add("звонок", win, V.desk_bell(), .92, -.2); [M.add("тунк", float(t) + .30, V.gate_in(k), .90, .5) for k, t in enumerate(fin) if t + .5 < n / FPS]
    return M, dict(стыков=len(E), падений=len(q), встреч=c)


def land(z):
    """№23: каждая плитка переворачивается, как карта; ударился о чужую землю — «фр-рт», сразу несколько; война всё гуще; последние пять секунд тикает метроном, на нуле разворачивается флаг победителя."""
    n = len(z["cnt"]); M = Track(n / FPS, (0.2, -0.2, -0.4)); e = z["ev"]; T = np.arange(n) / FPS; up = lambda t: np.interp(t, [0, 3, 8, 14, 20], [.20, .30, .48, .88, 1.0]); key = np.round(e[:, 0], 5) * 10 + e[:, 4]; first = np.r_[True, np.abs(np.diff(key)) > 1e-6]; war = e[first & (e[:, 3] > 0)]; own = e[e[:, 3] == 0]
    def thin(q, gap):
        o = []; last = -9.0
        for r in q:
            if r[0] - last > float(np.interp(r[0], [0, 4, 9, 14, 20], gap)) * rg.uniform(.7, 1.3): last = r[0]; o.append(r)
        return np.array(o)
    A, B_ = thin(own, [.17, .13, .09, .09, .09]), thin(war, [.20, .15, .095, .055, .045]); [M.add("карта", r[0], V.card(), .86 * float(up(r[0])) * rg.uniform(.7, 1), float(pan(r[1] + CX))) for r in A]; [M.add("фр-рт", r[0], V.riffle(3 + int(r[0] > 9)), .80 * float(up(r[0])) * rg.uniform(.75, 1), float(pan(r[1] + CX))) for r in B_]
    r = war[war[:, 0] > 9]; M.swarm("фр-рт", r[:, 0] + .010, rg.integers(0, 24, len(r)), crowd(r[:, 0], .26 * up(r[:, 0]), np.interp(T, [0, 9, 14, 20], [0, .04, .13, .17]), n), pan(r[:, 1] + CX), [V.riffle(3) for _ in range(24)])
    [M.add("метроном", 20 - k, V.metro(1.0, 1 + .04 * (5 - k)), .74 + .05 * (5 - k)) for k in range(5, 0, -1)]; M.add("флаг", 19.98, V.banner(), 1.0); return M, dict(карт=len(A), отскоков=len(B_))


def snow(z):
    """№24: каждая примёрзшая капля — крупинка инея под ногтем; погода сменилась — шаг по морозному снегу и рывок потрескивания; в конце лучи дошли до круга: снег сорвался с ветки, по инею пробежал блик."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.6, -0.2, -0.8)); c, tk, end = z["cap"], z["tk"], float(z["end"]); up = lambda t: np.interp(t, [0, 2, 6, 11, 16, end], [.40, .20, .24, .44, .80, 1.05]); last = -9.0; m = 0; M.add("хруст", .03, V.crunch(1.0, .12, 16), .55)
    for t, x, y, r in c[c[:, 0] < end]:
        near_ = min([t - q for q in tk if q <= t] or [9.0]); gap = float(np.interp(t, [0, 3, 8, 14, end], [.16, .15, .105, .080, .058])) * (.42 if near_ < .55 else 1.0)
        if t - last > gap * rg.uniform(.6, 1.5): last = t; m += 1; M.add("иней", t, V.rime(1.0), float(up(t)) * rg.uniform(.45, 1.0) * (.9 if near_ < .55 else .72), float(pan(x + CX)))
    for k, t in enumerate(tk): v = .46 + .085 * k; M.add("хруст", t, V.crunch(1.0, .20 + .012 * k, 30 + 3 * k), v); M.add("хруст", t + .27, V.crunch(1.0, .16, 22), v * .52)
    M.add("снег", end - .01, V.bough(), .78); M.add("хруст", end + .02, V.crunch(1.0, .24, 40), .60); [M.add("блик", end + .10 + t, a, .74, -.8 + 1.6 * t / .86) for t, a in V.hoar()]; return M, dict(инея=m, шагов=len(tk) * 2 + 2)


def birds(z):
    """№25: крылья «фп-фп» — прилетел, лапки «пум», листья вздрогнули, ветка скрипит всё ниже; три трещины; тишина, «пи» — и хруст. Потом у каждого раскрылись крылья."""
    n = len(z["cnt"]); M = Track(n / FPS, (-0.5, 0.4, 1)); st, L, tb, tout = z["st"], z["land"], float(z["tb"]), float(z["tout"]); T = np.arange(n) / FPS; Z = z["z"]; ND = len(Z); w = st[:, :, 4]; beat = (w[1:-1] < w[:-2]) & (w[1:-1] <= w[2:]) & (st[1:-1, :, 5] > .5) & (st[1:-1, :, 10] > 0); m = 0
    for j in range(ND):
        t_ = L[L[:, 3] == j, 0][0]
        for i in np.where(beat[:, j])[0] + 1:
            if T[i] < tb: u = 1 - np.clip((t_ - T[i]) / 1.2, 0, 1); m += 1; M.add("крылья", T[i], V.flutter(max(.62, Z[j]) if j < ND - 1 else .62), (.16 + .20 * u) * float(np.interp(T[i], [0, 10, 16, 18], [.7, 1, 1, 1.2])), float(pan(st[i, j, 0])))
    for k, (t, x, y, j, wt, c) in enumerate(L):
        j = int(j); f = float(np.interp(c, [1, 6, 25], [.34, .36, 1.0])); M.add("лапки", t, V.paws(Z[j]), (.34 + .42 * f) * (1 if j < ND - 1 else .62), float(pan(x))); M.add("листья", t + .03, V.rustle(1.0), .20 + .34 * f, float(pan(x - 60)))
        if j < ND - 1: M.add("скрип", t + .07, V.creaky(1.0, 390 - 130 * f + 14 * (k % 3), .17 + .16 * f, 1.16 + .10 * (k % 2)), .10 + .52 * f, .55)
    for t, d in z["crack"]: M.add("треск", t, V.splint(float(d)), .52 + .30 * d, .6); M.add("скрип", t + .10, V.creaky(1.0, 236, .34, .80), .52, .6); M.add("листья", t + .05, V.rustle(1.4), .8)
    for t, g in ((15.55, .34), (16.30, .26), (17.05, .20)): M.add("скрип", t, V.creaky(1.0, 250 - 22 * (t - 15.5), .40, .86), g, .6)
    M.add("пи", float(L[-1, 0]) + .20, V.peep(), .30, -.55); M.add("скрип", 18.36, V.creaky(1.0, 262, .32, 1.7), .56, .6); M.add("излом", tb, V.timber(), .60, .45); M.add("листья", tb + .05, V.rustle(1.6), .9)
    for j in range(ND): M.add("раскрылись", tb + float(z["opn"][j]), V.flutter(1.25 if j < ND - 1 else .8, 1.3), .50, float(pan(st[int((tb + .4) * FPS), j, 0])))
    a, b = np.where(beat); a = a + 1; k = T[a] > tb + .55; a, b = a[k], b[k]; g = crowd(T[a], .30 * np.interp(T[a], [tb, tb + .9, tout, tout + .3, tout + .9], [1, .62, .62, 1.0, .5]), np.full(n, .42), n); M.swarm("крылья", T[a] + rg.uniform(0, 1 / FPS, len(a)), rg.integers(0, 40, len(a)), g, pan(st[a, b, 0]), [V.flutter(rg.uniform(.85, 1.1)) for _ in range(40)]); M.add("пи", 20.15, V.peep(1.06), .20, -.6); b = float(z["back"]); M.add("лапки", b, V.paws(.62), .50, .9); M.add("листья", b + .03, V.rustle(.8), .30, .9); M.add("пи", b + .22, V.peep(1.12), .26, .9); return M, dict(взмахов=m + len(a), сели=len(L))


C_ = (CX, CY); EX_ = 1205.0
NAMES = dict(dragon=1, egg=2, eyes=3, neck=4, holes=5, gems=6, clock=7, gate=8, portal=9, hoop=10, pause=11, jars=12, unmix=13, tail=14, cells=15, pi=16, angle=17, flail=18, escape=19, three=20, chaos=21, race=22, land=23, snow=24, birds=25)


CALM = {"eyes"}                                                                # здесь порядок обратный: сначала дождь, тишина нарастает — меряем её по всей сцене


def calm(o):
    """Доля времени тише самого громкого на 40 дБ — по всей сцене."""
    m = o.mean(1); w = SR // 100; e = 10 * np.log10((m[: len(m) // w * w].reshape(-1, w) ** 2).mean(1) + 1e-12); return round(float((e < np.percentile(e, 99) - 40).mean()), 2)


def twins(near=5.4, far=3.4):
    """Правило №1: звук каждой сцены свой. Голоса не повторяются (по коду), состав звука у соседей отличается не меньше чем на 5,4 дБ (как у лучших роликов), у любых двух — на 3,4."""
    import inspect, re
    from scipy import signal
    from scipy.io import wavfile
    S = {f"s{n:02d}": globals()[k] for k, n in NAMES.items() if (D / f"s{n:02d}.wav").exists()}; tool = {"mix", "late", "modes", "hiss", "fade", "glide", "env", "live", "lp", "bend", "warm"}; use = {k: set(re.findall(r"\bV\.(\w+)", inspect.getsource(f))) - tool for k, f in S.items()}; ed = np.geomspace(60, 14000, 25); mel = {}; cen = {}; R = []; bad = []
    for k in S: r, a = wavfile.read(D / f"{k}.wav"); a = a.astype(float) / (32768 if a.dtype == np.int16 else 1); f, _, Z = signal.stft(a.mean(1), r, nperseg=1536, noverlap=1296, boundary=None, padded=False); p = (np.abs(Z) ** 2).mean(1); v = np.array([p[(f >= u) & (f < w)].sum() for u, w in zip(ed, ed[1:])]); mel[k] = 10 * np.log10(v / v.sum() + 1e-6); cen[k] = int((p * f).sum() / p.sum())
    K = list(S)
    for i, a in enumerate(K):
        for b in K[:i]: d = float(np.sqrt(((mel[a] - mel[b]) ** 2).mean())); same = use[a] & use[b]; j = int(a[1:]) - int(b[1:]) == 1; R.append((round(d, 1), b, a, j)); (d < (near if j else far) or same) and bad.append((b, a, round(d, 1), sorted(same)))
    print("центр, Гц:", cen); print("соседи:", " ".join(f"{b[1:]}–{a[1:]} {d}" for d, b, a, n in R if n)); print("самые похожие:", " ".join(f"{b[1:]}–{a[1:]} {d}" for d, b, a, _ in sorted(R)[:12])); print("барьер «звук не повторяется»:", bad or "пройден"); return bad


if __name__ == "__main__":
    bad = []
    if sys.argv[1] == "twins": sys.exit(bool(twins()))
    for k in sys.argv[1:]:
        M, info = globals()[k](load(NAMES[k])); lu = -18.0 if k in CALM else -16.0; o = M.out(lu)
        while M.red < -4.5 and lu > -19.5: lu -= .5; o = M.out(lu)                      # редкие короткие удары: лучше на пару децибел тише, чем задавить им атаку
        print(info); b = look(o, M, k); d = [(round(i / SR, 1), round(q / SR, 2)) for i, q in runs(np.sqrt(np.convolve((o ** 2).max(1), np.ones(960) / 960, "same")) < .01, .9 * SR) if i + q < len(o) - SR // 10]       # тишину в самом конце закрывает следующая сцена, её меряет склейка
        if d: print('пусто дольше 0,9 с:', d); b = b + ['дыра в звуке']         # раньше это всплывало только при склейке всего ролика
        if k in CALM: h = calm(o); print('тишина по всей сцене', h, '(в этой сцене россыпь сначала, а паузы растут к концу)'); b = [v for v in b if v != 'в начале нет тишины'] + ([] if h > .20 else ['нет тишины'])
        bad += b; save(D / f"s{NAMES[k]:02d}.wav", o)
    sys.exit(bool(bad))
