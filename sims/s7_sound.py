"""Звук сцен ролика s2d07 «Удильщик»: только события из кадра, без музыки и фона, у каждой сцены свои голоса (s7_voice.py). Формат лучших роликов: сухо, тишина между звуками, низкое тело, к концу громче.
python3 s7_sound.py angler | … → out/s2d07/sNN.wav (замер look, барьеры)"""
import math, sys
import numpy as np
import s7_voice as V
from s3_base import CX, CY, HERE, R
from s3_sound import SR
from s4_sound import Track, look
from s6_sound import crowd, front, loudest
from motion_check import runs
from sound_kit import save

FPS = 60; D = HERE / "out" / "s2d07"; rg = np.random.default_rng(72)
pan = lambda x: (np.asarray(x) - CX) / 520


def bounces(z, T, thr=110.0, G=1500.0):
    """Каждое столкновение из записи: шар за кадр сменил скорость не от тяжести, а от удара. → t, x, y, сила, вид (1 круг, 2 рыба, 3 шар о шар), номер."""
    import s7_angler as S
    m = z["m"]; off = np.r_[0, np.cumsum(m)]; o = []; P = z["P"]
    for f in range(1, len(m) - 1):
        n = m[f - 1]; a, b, c = P[off[f - 1]:off[f - 1] + n], P[off[f]:off[f] + n], P[off[f + 1]:off[f + 1] + n]; d = (c - 2 * b + a) * FPS; d[:, 1] -= G / FPS; v = np.hypot(d[:, 0], d[:, 1]); i = np.where(v > thr)[0]
        if len(i): p = b[i]; r = float(z["r"][f]); s = T[int(round(z["ang"][f])) - S.J0, np.clip((p[:, 1] - S.Y0) / 2, 0, S.NY - 1).astype(int), np.clip((p[:, 0] - S.X0) / 2, 0, S.NX - 1).astype(int)]; k = np.where(np.hypot(p[:, 0] - CX, p[:, 1] - CY) > R - r - 6, 1, np.where(s < r + 6, 2, 3)); o.append(np.c_[np.full(len(i), f / FPS) + rg.uniform(0, 1 / FPS, len(i)), p, v[i], k, i])
    return np.vstack(o)


def angler(z):
    """№1: шары — леденцы. Каждый укус — тяжёлый мягкий удар челюсти и настоящий хруст: у первых укусов слышен каждый раскушенный шар, у полного рта — жевок целиком и треск толпы.
    Отлетевшие леденцы стучат о круг, мягко шлёпаются на губы и друг о друга; чем полнее круг, тем плотнее дождь. В конце рот набит: челюсть давит и не может закрыться."""
    import s7_angler as S
    T, M_ = S.table(); n = len(z["cnt"]); done = float(z["done"]); M = Track(n / FPS, (.50, .30, -.28)); ride = lambda t: float(np.interp(t, [0, 4, 9, 14, done], [.52, .58, .76, .92, 1.06])); t_ = np.arange(n) / FPS; r = lambda t: np.interp(t, t_, z["r"]); size = lambda t: np.log(r(t) / 5.5) / math.log(40 / 5.5); b, s = z["bites"], z["splits"]; own = []
    for k, (t, m, a) in enumerate(b):
        q = min(1.0, k / 16); shut = float(np.clip((a - 12) / 8, 0, 1)); M.add("челюсть", t - .024, V.chomp(q, shut), .80 * ride(t)); e = s[s[:, 3] == k + 1]; c = float(size(t)); w = len(e)
        if m > 4: M.add("жевок", t - .006, V.mouthful(k - 3, q), (.72 + .30 * min(1, (k - 2) / 8)) * ride(t), -.10)
        lead = np.unique(np.linspace(0, w - 1, min(w, 8)).round().astype(int)); u = t - .004; gap = .036 if w < 9 else .017
        for h, i in enumerate(lead):                                              # первые восемь раскушенных слышны по одному, остальные — треском следом
            u = max(e[i, 0], u + gap * rg.uniform(.85, 1.25) if h else e[i, 0]); M.add("хруст", u, V.cracked(k * 3 + h, c, 1.0), (1.30 if w < 3 else 1.05 if w < 9 else .56) * ride(t) * rg.uniform(.85, 1), float(pan(e[i, 1]))); own.append(u)
        if w > 8: rest = np.setdiff1d(np.arange(w), lead); M.swarm("треск", e[rest, 0] + rg.uniform(0, .07 + .05 * q, len(rest)), rg.integers(0, 54, len(rest)), .62 * ride(t) * len(rest) ** -.34 * rg.uniform(.45, 1, len(rest)), pan(e[rest, 1]) + rg.uniform(-.15, .15, len(rest)), crumbs)
    [M.add("огонёк", t, V.bulb(f, 1), g, float(pan(CX + .47 * R))) for t, f, g in ((.03, 392, .26), (.27, 349, .19))]
    h = bounces(z, T); last = np.full(int(z["cnt"].max()), -9.0); j = np.floor(h[:, 0] * FPS).astype(int); busy = np.zeros(n + 8, bool)
    for t, *_ in b: busy[int((t - S.TC) * FPS):int((t + S.TH) * FPS) + 2] = True
    mouth = np.concatenate([S.inmouth(M_, z["ang"][f], h[j == f][:, 1:3]) for f in np.unique(j)]) if len(h) else np.zeros(0, bool); h = h[~(busy[j] & mouth)]; bt = np.r_[s[:, 0], s[:, 0]]; bi = np.r_[s[:, 4], s[:, 5]].astype(int); o = np.argsort(bt); bt, bi = bt[o], bi[o]; k = 0; ok = np.ones(len(h), bool)
    for a, (t, i) in enumerate(zip(h[:, 0], h[:, 5].astype(int))):                       # миг рождения — это укус, а не удар
        while k < len(bt) and bt[k] <= t + .02: last[bi[k]] = bt[k]; k += 1
        ok[a] = t - last[i] > .075
    h = h[ok]; h = loudest(h, 40); c = size(h[:, 0]); v = np.minimum(h[:, 3] / 1000, 1.15); g = v ** 1.15 * (r(h[:, 0]) / 40) ** .62 * np.choose(h[:, 4].astype(int) - 1, (1.0, .85, .62)); cls = np.clip(np.round((1 - c) * 7), 0, 7).astype(int); K = np.where(h[:, 4] == 2, 160, 0) + cls * 20 + rg.integers(0, 20, len(h))
    near = h[:, 0] < 5.2; f_ = front(h[near, 0], g[near], .045); keep = np.ones(len(h), bool); keep[np.where(near)[0][~f_]] = False; h, g, K = h[keep], g[keep], K[keep]        # в начале каждый удар отдельно: ближе 45 мс слышен только сильный
    top = np.interp(t_, [0, 3, 6, 10, 14, done, done + .5, done + 1.5], [.42, .38, .29, .32, .50, .84, .34, .05]); M.swarm("стук", h[:, 0], K, crowd(h[:, 0], .70 * g, top, n), pan(h[:, 1]), taps)
    x = z["ang"]; e = [f for f in range(int((b[-1, 0] + .20) * FPS), n - 2) if x[f] > x[f - 1] and x[f] >= x[f + 1] and x[f] - x[max(0, f - 5):f + 6].min() > .10]
    for i, f in enumerate(e[:6]): M.add("натуга", f / FPS - .02, V.strain(.72 ** i), .60)
    return M, dict(укусов=len(b), раскушено=len(s), ударов=len(h), натуга=[round(f / FPS, 2) for f in e[:6]])


def contacts(z, S, T, thr=130.0, G=1500.0):
    """Удары второй версии: о круг и о рыбу записала сама физика, шар о шар — по скачку скорости, пока вода стоит (поток тоже меняет скорость)."""
    h = z["hits"]; o = [np.c_[h[:, 0], h[:, 1:3], h[:, 3] * 1.35, h[:, 4], h[:, 5]]]; m = z["m"]; off = np.r_[0, np.cumsum(m)]; P = z["P"]; amp = z["amp"]
    for f in range(1, len(m) - 1):
        if amp[f - 1] or amp[f] or amp[f + 1]: continue
        n = m[f - 1]; a, b, c = P[off[f - 1]:off[f - 1] + n], P[off[f]:off[f] + n], P[off[f + 1]:off[f + 1] + n]; d = (c - 2 * b + a) * FPS; d[:, 1] -= G / FPS; v = np.hypot(d[:, 0], d[:, 1]); i = np.where(v > thr)[0]
        if len(i): p = b[i].astype(float); r = float(z["r"][f]); k = (np.hypot(p[:, 0] - CX, p[:, 1] - CY) < R - r - 6) & (S.cells(T, float(z["ang"][f]), p, z["pose"][f][:6]) * z["pose"][f][0] > r + 6); i, p = i[k], p[k]; o.append(np.c_[np.full(len(i), f / FPS) + rg.uniform(0, 1 / FPS, len(i)), p, v[i], np.full(len(i), 3), i])
    h = np.vstack(o); return h[np.argsort(h[:, 0])]


def grow(z):
    """№1, версия 2. Рыба дышит: «ввуп» вдоха тянет шары, челюсть щёлкает и всё обрывается, хрустят раскушенные леденцы, рыба надувается, как резиновая, и выдыхает шары — они стучат о круг.
    С каждым укусом рыба больше, поэтому каждый укус чуть ниже и тяжелее прошлого."""
    import s7_grow as S
    T, M_ = S.table(); n = len(z["cnt"]); done = float(z["done"]); M = Track(n / FPS, (.50, .30, -.28)); ride = lambda t: float(np.interp(t, [0, 4, 9, 14, done], [.47, .50, .64, .88, 1.12])); t_ = np.arange(n) / FPS; r = lambda t: np.interp(t, t_, z["r"]); size = lambda t: np.log(r(t) / 4.6) / math.log(40 / 4.6); b, s = z["bites"], z["splits"]; amp = z["amp"]; own = []
    st = [i for i in range(1, n) if amp[i] > 0 and amp[i - 1] <= 0] + ([0] if amp[0] > 0 else []); ex = [i for i in range(1, n) if amp[i] < 0 and amp[i - 1] >= 0]
    for k, (t, m, a, sz) in enumerate(b):
        q = min(1.0, k / 16); shut = float(np.clip((a - 12) / 8, 0, 1)); M.add("челюсть", t - .022, V.snap(sz, q, shut), .84 * ride(t)); e = s[s[:, 3] == k + 1]; c = float(size(t)); w = len(e)
        i = [q_ for q_ in st if q_ / FPS < t]; t0 = max(i) / FPS + (.10 if k < 7 else .03) if i else 0.0; M.add("вдох", t0, V.sip(sz, float(np.clip(t - .10 - t0, .10, .42))), (.27 if k < 7 else .36) * ride(t), .22)
        if m > 4: M.add("жевок", t - .006, V.mouthful(k - 3, q), (.66 + .30 * min(1, (k - 2) / 8)) * ride(t), -.10)
        lead = np.unique(np.linspace(0, w - 1, min(w, 8)).round().astype(int)); u = t - .004; gap = .036 if w < 9 else .017
        for h, i in enumerate(lead):                                              # первые восемь раскушенных слышны по одному, остальные — треском следом
            u = max(e[i, 0], u + gap * rg.uniform(.85, 1.25) if h else e[i, 0]); M.add("хруст", u, V.cracked(k * 3 + h, c, 1.0), (1.25 if w < 3 else 1.0 if w < 9 else .54) * ride(t) * rg.uniform(.85, 1), float(pan(e[i, 1]))); own.append(u)
        if w > 8: rest = np.setdiff1d(np.arange(w), lead); M.swarm("треск", e[rest, 0] + rg.uniform(0, .07 + .05 * q, len(rest)), rg.integers(0, 54, len(rest)), .60 * ride(t) * len(rest) ** -.34 * rg.uniform(.45, 1, len(rest)), pan(e[rest, 1]) + rg.uniform(-.15, .15, len(rest)), crumbs)
        if k < len(b) - 1:
            M.add("рост", t + .035, V.swell(sz), .46 * ride(t) * (1 - .35 * q), -.25)
            if k < 8: M.add("второй жевок", t + S.TH + .055, V.snap(sz, .5, .4), .26 * ride(t))
            i = [q_ for q_ in ex if q_ / FPS > t]
            if i: M.add("выдох", i[0] / FPS + .01, V.spit(sz), .52 * ride(t), .12)
    M.add("огонёк", .02, V.bulb(392, 1), .22, float(pan(S.screen(S.LAMP, z["pose"][0][:6])[0])))
    h = contacts(z, S, T); last = np.full(int(z["cnt"].max()), -9.0); j = np.minimum(np.floor(h[:, 0] * FPS).astype(int), n - 1); busy = np.zeros(n + 8, bool)
    for t, *_ in b: busy[int((t - S.TC) * FPS):int((t + S.TH) * FPS) + 2] = True
    mouth = np.concatenate([S.cells(M_, float(z["ang"][f]), h[j == f][:, 1:3], z["pose"][f][:6]) > 0 for f in np.unique(j)]); h = h[~(busy[j] & mouth)]; bt = np.r_[s[:, 0], s[:, 0]]; bi = np.r_[s[:, 4], s[:, 5]].astype(int); o = np.argsort(bt); bt, bi = bt[o], bi[o]; k = 0; ok = np.ones(len(h), bool)
    for a, (t, i) in enumerate(zip(h[:, 0], h[:, 5].astype(int))):                       # миг рождения — это укус, а не удар
        while k < len(bt) and bt[k] <= t + .02: last[bi[k]] = bt[k]; k += 1
        ok[a] = t - last[i] > .075
    h = loudest(h[ok], 40); c = size(h[:, 0]); v = np.minimum(h[:, 3] / 1000, 1.15); g = v ** 1.15 * (r(h[:, 0]) / 40) ** .55 * np.choose(h[:, 4].astype(int) - 1, (1.0, .75, .62)); cls = np.clip(np.round((1 - c) * 7), 0, 7).astype(int); K = np.where(h[:, 4] == 2, 160, 0) + cls * 20 + rg.integers(0, 20, len(h))
    near = h[:, 0] < 6.5; f_ = front(h[near, 0], g[near], .045); keep = np.ones(len(h), bool); keep[np.where(near)[0][~f_]] = False; h, g, K = h[keep], g[keep], K[keep]        # в начале каждый удар отдельно: ближе 45 мс слышен только сильный
    top = np.interp(t_, [0, 3, 6, 10, 14, done, done + .5, done + 1.5], [.34, .31, .26, .30, .50, .86, .36, .05]); M.swarm("стук", h[:, 0], K, crowd(h[:, 0], .74 * g, top, n), pan(h[:, 1]), taps)
    x = z["ang"]; e = [f for f in range(int((b[-1, 0] + .20) * FPS), n - 2) if x[f] > x[f - 1] and x[f] >= x[f + 1] and x[f] - x[max(0, f - 5):f + 6].min() > .10]
    for i, f in enumerate(e[:6]): M.add("натуга", f / FPS - .02, V.strain(.72 ** i), .60)
    return M, dict(укусов=len(b), раскушено=len(s), вдохов=len(st), выдохов=len(ex), ударов=len(h), натуга=[round(f / FPS, 2) for f in e[:6]])


crumbs = [V.live("crk", V.CRISP[i % 18], -4 + 3 * (i // 18), .040, 130, 5200) for i in range(54)]
taps = [V.candy(262 * 2 ** (a * .20), .9, .05 + .035 * a) for a in range(8) for _ in range(20)] + [V.lip(176 * 2 ** (a * .20), .9, .06 + .03 * a) for a in range(8) for _ in range(20)]
NAMES = dict(angler="s01", grow="s01g")

if __name__ == "__main__":
    bad = []
    for k in sys.argv[1:]:
        z = np.load(D / f"{NAMES[k]}.npz"); z = {q: z[q] for q in z.files}; M, info = globals()[k](z); lu = -16.0; o = M.out(lu)
        while M.red < -4.5 and lu > -19.5: lu -= .5; o = M.out(lu)                      # редкие короткие удары: лучше на пару децибел тише, чем задавить им атаку
        print(info); q = look(o, M, k); d = [(round(i / SR, 1), round(w / SR, 2)) for i, w in runs(np.sqrt(np.convolve((o ** 2).max(1), np.ones(960) / 960, "same")) < .01, .9 * SR) if i + w < len(o) - SR // 10]
        if d: print("пусто дольше 0,9 с:", d); q = q + ["дыра в звуке"]
        bad += q; save(D / f"{NAMES[k]}.wav", o)
    sys.exit(bool(bad))
