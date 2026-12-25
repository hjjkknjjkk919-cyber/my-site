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
    up = lambda q: np.interp(q, [0, 4, 9, 13, 17, fit], [.62, .66, .80, 1.05, 1.15, 1.0]); c = z["crush"]; c = c[np.argsort(c[:, 0])]
    f = 430 * (7 / np.interp(t, T, nu)) ** .60; bank = [V.cog(430 * (7 / v) ** .60, .9) for v in np.linspace(7, 41, 18) for _ in range(5)]; k = np.clip(np.round((np.interp(t, T, nu) - 7) / 2), 0, 17).astype(int) * 5 + rg.integers(0, 5, len(t)); s = ph[np.minimum(n - 1, (t * FPS).astype(int))]; M.swarm("зубья", t, k, .34 * up(t) * np.where(K % 4 == 0, 1.35, .85), .7 * np.cos(s), bank)
    w = c[:, 0].copy(); m = np.array([((w > q - .25) & (w < q + .25)).sum() for q in w]); last = -9.0
    for i in range(len(w)):
        if m[i] <= 9: w[i] = max(w[i], last + .052)
        else: w[i] += rg.uniform(0, .030)
        last = max(last, w[i])
    F = 300 * 1.7 ** rg.random(len(w)); bank = [V.wrap(300 * 1.7 ** (a / 15), .95) for a in range(16) for _ in range(5)]; M.swarm("плёнка", w, np.clip((np.log(F / 300) / math.log(1.7) * 15).round(), 0, 15).astype(int) * 5 + rg.integers(0, 5, len(w)), 1.75 * np.maximum(m, 1) ** -.40 * up(w) * rg.uniform(.75, 1, len(w)), pan(c[:, 1]) * .8, bank)
    e = hear(z["hits"], .05, fit); e = e[(e[:, 1] > np.interp(e[:, 0], [0, 6, 10, 14], [.10, .24, .5, .8]))]; e = quiet(e, [(a - .01, a + .03) for a in w[:400]]); h = 0
    for q in chosen(e, .060, ()): a, v, x, *_ = e[q]; M.add("шарики", a, V.steelball(min(1, v)), .62 * v * up(a), float(pan(x))); h += 1
    M.add("сходятся", fit + .04, V.slide(), .8); M.add("села", fit + .55, V.klunk(), 1.35); return M, dict(зубьев=len(t), раздавлено=len(c), ударов=h)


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
    n = len(z["cnt"]); M = Track(n / FPS + .6, (.4, .8)); done = float(z["done"]); up = lambda q: np.interp(q, [0, 2.5, 6, 11, done, done + 1], [.30, .38, .62, .95, 1.32, 1.3]); S = (0, 2, 5, 7, 9, 12, 14); last = -9.0; own = []
    for t, x, y, b, _ in z["hits"]:
        if t > done + .02 or t - last < .055: continue
        last = t; own.append(t); q = int(round(np.clip((1030 - y) / 980, 0, 1) * 6)); M.add("чаши", t, V.bowl(146.8 * 2 ** (S[q] / 12), min(1, b / 1800)), (.40 + .72 * min(1, b / 1900)) * float(up(t)), float(pan(x)))
    k = np.argsort(z["pop"]); t, B = z["pop"][k], z["B"][k]; m = np.array([((t > q - .10) & (t < q + .10)).sum() for q in t]); w = t.copy()
    bank = [V.drip(430 * 2 ** (a / 9), .95) for a in range(12) for _ in range(6)]; keep = rg.random(len(t)) < np.minimum(1, 9 / m); t, B, m, w = t[keep], B[keep], np.minimum(m, 9)[keep], w[keep]; q = np.clip(np.round(9 * (1010 - B[:, 1]) / 940 + rg.normal(0, 1.3, len(t))), 0, 11).astype(int) * 6 + rg.integers(0, 6, len(t)); M.swarm("капли", w + rg.uniform(0, .006, len(t)), q, 1.25 * m ** -.50 * up(t) * rg.uniform(.6, 1, len(t)), pan(B[:, 0]) * .9, bank)
    M.add("чисто", done + .03, V.splashout(), 1.15); return M, dict(ударов=len(own), капель=len(t))


def nest(z):
    """№8: каждый удар — бронзовое «дзень», кольцо меньше — звук выше и чаще, как монета перед тем как лечь; село — «клонк», с каждым слоем ниже; десятое — гонг."""
    n = len(z["cnt"]); M = Track(n / FPS + .4, (.5, .5)); L = z["lock"]; up = lambda q: np.interp(q, [0, 5, 10, 15, L[-1], L[-1] + 1], [.52, .62, .78, .98, 1.15, 1.2]); E = z["ev"]
    for k in range(10):
        e = E[E[:, 5] == k]; rho = 50 + 44 * k + 420; gaps = np.r_[np.nan, e[:-1, 4]]; last = -9.0
        for i, (t, x, y, b, g, _) in enumerate(e):
            if t - last < .038: continue
            last = t; w = 50 + 44 * k + (420 if i == 0 else gaps[i]); v = min(1, b / 1500); M.add("бронза", max(0, t), V.bronze(236 * (640 / w) ** .62, v), (.34 + .70 * v) * float(up(t)), float(pan(x)))
        if k < 9: M.add("клонк", L[k], V.clonk(150 * .945 ** k), .86 * float(up(L[k])))
    M.add("клонк", L[-1], V.gong(), 1.25); return M, dict(ударов=len(E))


NAMES = dict(gear=5, snake=6, clear=7, nest=8, wake=9, spiral=10, focus=11, mower=12, lift=13, onion=14, wall=15, stars=16, mirror=17, chain=18, domino=19, cut=20, bricks=21, scoop=22, rings=23, cannon=24)
if __name__ == "__main__":
    bad = []
    for k in sys.argv[1:]: M, info = globals()[k](load(NAMES[k])); o = M.out(); print(info); bad += look(o, M, k); save(D / f"s{NAMES[k]:02d}.wav", o)
    sys.exit(bool(bad))
