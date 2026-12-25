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


NAMES = dict(dragon=1)
if __name__ == "__main__":
    bad = []
    for k in sys.argv[1:]: M, info = globals()[k](load(NAMES[k])); o = M.out(); print(info); bad += look(o, M, k); save(D / f"s{NAMES[k]:02d}.wav", o)
    sys.exit(bool(bad))
