"""Насыщенный звук s2d07 (слова 28.12.2026: «я бы сделал еще насыщеннее звуки как у конкурентов»).
Замер rich.py, десять сильных роликов против нашего v1: у них удар звенит 0,65–2 с, у нас 0,2; разом слышно 4–6 тонов против 3; звук шире на 6–8 дБ; ниже 120 Гц у нас была треть всей силы, у них сотая.
Поэтому каждый настоящий удар сцены получает ноту своего материала, она гаснет сама; вокруг — маленькая комната; гул снизу превращён в толчок, который слышно и на телефоне.
Мелодии нет: высоту выбирает сам удар (сильный — ниже, слабый — выше, слева и справа разные), все ноты сцены из одного созвучия. Лишнего звука тоже нет: нет удара — нет ноты."""
import bisect, math
import numpy as np
from numba import njit
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt
from s4_sound import Track as Dry, lp
from sound_kit import loudness

SR = 48000
# тоны: (во сколько раз выше основного, сила, во сколько раз короче живёт);  гаснет, с;  нарастание, с;  съезд высоты, полутонов, за сколько с;  дрожь: раз в с, глубина
MAT = dict(
    bubble=(((1, 1, 1), (2.0, .22, .6), (3.0, .08, .4)), .26, .004, -7.0, .050, (0, 0)), kalimba=(((1, 1, 1), (2.0, .16, .7), (6.27, .16, .16), (17.5, .03, .05)), .62, .002, 0, .01, (0, 0)), wood=(((1, 1, 1), (2.57, .42, .5), (4.95, .20, .28), (8.2, .07, .16)), .20, .001, 1.0, .012, (0, 0)),
    plate=(((1, 1, 1), (1.52, .55, .8), (2.41, .40, .62), (3.36, .28, .45), (5.10, .16, .3), (7.6, .08, .2)), .58, .001, 0, .01, (0, 0)), vibes=(((1, 1, 1), (4.0, .30, .42), (10.1, .07, .12)), 1.05, .002, 0, .01, (5.2, .22)), coin=(((1, 1, 1), (1.51, .62, .85), (2.63, .50, .6), (3.88, .32, .45)), .55, .0008, 0, .01, (0, 0)),
    bowl=(((1, 1, 1), (1.004, .7, 1), (2.71, .42, .7), (2.722, .30, .7), (5.2, .16, .4), (8.4, .06, .25)), 1.7, .010, 0, .01, (0, 0)), tube=(((1, 1, 1), (2.0, .50, .7), (3.0, .30, .5), (4.0, .14, .4), (5.0, .08, .3)), .24, .003, 1.5, .020, (0, 0)), glock=(((1, 1, 1), (2.76, .40, .55), (5.40, .20, .32), (8.93, .08, .2)), .75, .0008, 0, .01, (0, 0)),
    hang=(((1, 1, 1), (2.0, .55, .8), (3.01, .30, .6), (4.6, .07, .3)), .85, .003, 0, .01, (0, 0)), coil=(((1, 1, 1), (2.21, .55, .8), (3.52, .40, .62), (5.13, .28, .5), (7.0, .16, .36)), .52, .001, 2.2, .060, (7.0, .30)), pearl=(((1, 1, 1), (2.32, .36, .5), (4.25, .15, .3)), .30, .0008, 0, .01, (0, 0)), gulp=(((1, 1, 1), (2.0, .34, .55), (3.1, .10, .3)), .20, .004, 6.0, .040, (0, 0)),
    harp=(tuple((k, k ** -1.25, 1 / k ** .55) for k in range(1, 9)), .80, .0015, .25, .02, (0, 0)), box=(((1, 1, 1), (3.0, .34, .5), (5.42, .18, .3), (8.2, .07, .2)), .60, .0008, 0, .01, (0, 0)), well=(((1, 1, 1), (2.0, .34, .7), (2.71, .30, .6), (1.005, .5, 1), (4.1, .16, .4)), 1.05, .006, -3.0, .110, (0, 0)), pin=(((1, 1, 1), (1.62, .60, .8), (2.44, .42, .6), (3.31, .30, .5), (4.9, .12, .3)), .15, .0008, 0, .01, (0, 0)),
    toy=(((1, 1, 1), (2.98, .50, .5), (6.10, .22, .3), (9.6, .08, .2)), .40, .0008, 0, .01, (0, 0)), chime=(((1, 1, 1), (2.0, .36, .8), (2.76, .34, .6), (5.4, .16, .4), (8.93, .05, .2)), 1.15, .002, 0, .01, (0, 0)), cave=(((1, 1, 1), (2.0, .12, .5)), .34, .003, -5.0, .030, (0, 0)), pan=(((1, 1, 1), (2.0, .72, .75), (3.0, .34, .5), (4.1, .20, .4), (6.0, .08, .25)), .62, .003, 0, .01, (3.4, .10)), spark=(((1, 1, 1), (2.0, .30, .6), (4.2, .16, .35)), .42, .0008, 0, .01, (0, 0)),
    bottle=(((1, 1, 1), (2.91, .22, .4), (5.7, .10, .2)), .34, .002, 0, .01, (0, 0)), gong=(((1, 1, 1), (1.48, .60, .9), (2.12, .46, .8), (2.9, .34, .7), (4.1, .20, .5), (5.7, .10, .35)), 1.5, .008, .4, .12, (0, 0)), bell=(((1, 1, 1), (2.0, .55, .8), (2.41, .40, .7), (3.0, .30, .6), (4.5, .15, .4)), .95, .001, 0, .01, (0, 0)), felt=(tuple((k * (1 + .0004 * k * k), k ** -1.7, 1 / k ** .5) for k in range(1, 7)), .95, .005, 0, .01, (0, 0)))
# сцена: материал, ноты (номера MIDI), сила нот, комната: сколько секунд, яркость до (Гц), сила в дБ;  не чаще чем раз в … с
NEED = dict(tail=(400, 9999), tones=(4, 99), wide=(-17.5, -7), busy=(74, 101), b0=(-60, -8.5))      # барьер насыщенности: сколько звенит, сколько тонов разом, ширина, сколько времени слышно, гул
CFG = dict(s01g=("bubble", (62, 65, 69, 72, 74, 77, 81, 84), .50, .9, 5200, -17, .105), s30=("wood", (57, 60, 64, 67, 69, 72, 76), .46, .8, 4200, -16, .10), s18=("plate", (55, 59, 62, 64, 69, 71), .44, 1.5, 4200, -16, .16), s03=("vibes", (52, 56, 59, 63, 66, 68, 71), .50, 1.5, 5200, -16, .12), s08=("coin", (81, 84, 86, 88, 91, 93, 96), .50, 1.4, 7000, -15, .09), s23=("bowl", (54, 57, 61, 66, 69, 73), .42, 2.0, 4600, -16, .22),
           s02=("tube", (48, 55, 60, 62, 67, 72, 74), .52, 1.0, 5000, -16, .12), s15=("glock", (79, 81, 84, 86, 88, 91), .36, 1.5, 6500, -16, .12), s21=("hang", (57, 60, 62, 64, 67, 69, 72), .44, 1.2, 4800, -17, .11), s29=("coil", (50, 55, 58, 62, 65, 70), .44, 1.1, 5000, -16, .14), s09=("pearl", (88, 91, 93, 96, 98, 100, 103), .30, 1.2, 7500, -16, .07), s06=("gulp", (55, 58, 62, 65, 67, 70), .68, .7, 4200, -17, .12), s14=("harp", (50, 55, 57, 60, 62, 67, 69, 74), .46, 1.4, 5500, -16, .10),
           s10=("box", (74, 76, 79, 81, 83, 86, 88), .30, 1.4, 6000, -16, .11), s16=("well", (50, 53, 57, 60, 62, 65), .74, 1.9, 4000, -14, .15), s05=("pin", (64, 67, 69, 72, 76, 79), .42, 1.8, 4600, -13, .075), s07=("toy", (72, 74, 76, 79, 81, 84), .34, .8, 6000, -17, .11), s22=("kalimba", (60, 62, 65, 67, 69, 72, 74, 77), .48, 1.1, 5200, -16, .10), s20=("chime", (55, 60, 62, 64, 67, 71, 72), .34, 1.5, 5600, -17, .12), s13=("cave", (69, 72, 74, 76, 79, 81), .46, 2.6, 4200, -12, .13), s12=("pan", (57, 59, 62, 64, 66, 69, 71), .42, 1.1, 5600, -17, .10),
           s24=("spark", (81, 84, 86, 88, 91, 93, 96), .28, 1.5, 7000, -16, .08), s17=("bottle", (62, 64, 67, 69, 71, 74, 76, 79), .48, .9, 5200, -17, .09), s25=("gong", (50, 55, 57, 62, 65, 69), .50, 2.0, 3800, -14, .25), s19=("felt", (45, 52, 57, 60, 64, 67), .5, 1.8, 4200, -15, .15), s28=("bell", (57, 64, 66, 69, 73, 76), .4, 2.0, 5200, -15, .15))
def full(o, k):
    """Барьер: насыщенность как у сильных роликов ниши (rich.py)."""
    import rich
    q = rich.window(np.asarray(o, float)); bad = [n for n, (a, b) in NEED.items() if not a <= q[n] <= b]; print(k, "насыщенность:", " ".join(f"{h} {q[n]:.0f}" if n not in ("on",) else f"{h} {q[n]:.1f}" for h, n in zip(rich.HEAD, rich.KEY)), "| барьер:", bad or "пройден"); return bad


# окрас сцены: усиление в дБ на 90, 250, 800, 2500 и 8000 Гц; подбирает s7_eq.py, чтобы соседние сцены отличались не меньше чем на 5,4 дБ, любые две — на 3,4
EQ = dict(s01g=(-0.2, 0.5, 0.6, -1.3, 0.4), s19=(0, 0.1, 0.1, 0.1, 0), s30=(-0.3, -0.2, 0.1, -0.2, 0.2), s18=(-0.6, -0.2, -0.4, 0.3, -0.1), s28=(0, 0, -0.1, 0.1, 0.2), s03=(0.2, 3.1, -1.8, -0.9, -0.2), s23=(0.8, 0.1, -1.5, 0.3, 0.1), s02=(-0.9, 0.5, 3, -1, -0.7), s15=(0, -0.2, -0.4, 0.2, 0.3), s21=(-0.2, 0.2, 0.7, -0.4, -0.2), s29=(0.7, -0.1, -2.1, 1, -0.5), s09=(-0.1, -1.1, 0, 0.4, 0.4), s06=(-1.6, 2.1, 1.6, -0.3, 1.4),
          s05=(-0.4, -0.3, 0.1, 0.3, 0.4), s07=(0.8, -0.1, 0.3, 0.6, -0.8), s22=(-0.1, 0.5, 0, -0.2, 0), s20=(1.4, -2, -0.5, 2.5, -0.9), s13=(-5.8, -0.3, -0.4, -0.2, 0.8), s12=(-0.1, 0.3, -0.3, 0.2, -0.2), s24=(0.6, 0, -0.5, -2.1, 0.3), s25=(-1.0, -2.1, -1.2, 1.3, 0.9))


def tint(o, g):
    if not any(g): return o
    f = np.fft.rfftfreq(len(o), 1 / SR); q = np.interp(np.log(np.maximum(f, 20)), np.log((90, 250, 800, 2500, 8000)), g); return np.fft.irfft(np.fft.rfft(o, axis=0) * 10 ** (q[:, None] / 20), len(o), axis=0)


hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def tone(mat, f, v, rg):
    """Одна нота: сильнее удар — ярче; слева и справа чуть разная высота, поэтому звук широкий."""
    P, tau, up, semi, gt, (vr, vd) = MAT[mat]; tau = tau * (440 / f) ** .42; n = int(min(4.6 * tau + .05, 3.6) * SR); t = np.arange(n) / SR; o = np.zeros((n, 2)); fall = semi * gt * (1 - np.exp(-t / gt)) if semi else 0.0; a = 1 - np.exp(-t / up); wob = 1 - vd * (.5 - .5 * np.cos(2 * np.pi * vr * t)) if vr else 1.0
    for c, d in enumerate((-1, 1)):
        for i, (r, g, m) in enumerate(P):
            q = f * r * (1 + d * .0007)
            if q > 15000: continue
            ph = 2 * np.pi * q * (t + (math.log(2) / 12 * fall if semi else 0.0)) + rg.uniform(0, 2 * np.pi) * (i > 0); o[:, c] += g * (.55 + .45 * v) ** (i * .9) * np.exp(-t / (tau * m)) * np.sin(ph)
    k = np.minimum(1, (n - np.arange(n)) / (.02 * SR)); return o * (a * wob * k)[:, None] / sum(g for _, g, _ in P) ** .55


def room(sec, top, seed):
    """Маленькая комната: первые отражения и ровно гаснущий хвост, слева и справа разные; ни низа, ни шипения."""
    rg = np.random.default_rng(seed); n = int(sec * 1.1 * SR); t = np.arange(n) / SR; o = np.zeros((n, 2))
    for lo, hi, k in ((240, 900, 1.0), (900, 2600, .78), (2600, top, .50)):
        s = butter(2, (lo, hi), "band", fs=SR, output="sos"); q = sosfilt(s, rg.normal(size=(n, 2)), axis=0); o += q / np.sqrt((q ** 2).mean()) * np.exp(-6.9 * t / (sec * k))[:, None] * (1.0, .72, .40)[0 if k == 1 else 1 if k > .6 else 2]
    o *= (1 - np.exp(-t / .012))[:, None]; e = np.sqrt((o ** 2).sum(0)); o /= e; i = (rg.uniform(.007, .042, 9) * SR).astype(int); p = rg.uniform(-1, 1, 9); g = .30 * np.exp(-i / SR / .025)
    for a, b, c in zip(i, p, g): o[a, 0] += c * math.sqrt((1 - b) / 2); o[a, 1] += c * math.sqrt((1 + b) / 2)
    return o


@njit(cache=True)
def follow(e, up, down):
    o = np.empty_like(e); v = e[0]
    for i in range(len(e)): v += (e[i] - v) * (up if e[i] > v else down); o[i] = v
    return o


def thick(o, crest=3.4, k=.55):
    """Плотнее: прижаты только пики, которые торчат над громкостью вокруг (1,5 с), а рост громкости к концу сцены остаётся."""
    p = np.abs(o).max(1); loc = np.sqrt(np.maximum(1e-9, lp2((o ** 2).mean(1)))); e = follow(p, 1 - math.exp(-1 / (.0012 * SR)), 1 - math.exp(-1 / (.075 * SR))); g = np.minimum(1, (crest * np.maximum(loc, .10 * loc.max()) / np.maximum(e, 1e-9)) ** k); d = int(.0015 * SR); return o * np.r_[g[d:], np.full(d, g[-1])][:, None]


def lp2(x, sec=1.5): n = int(sec * SR); c = np.cumsum(np.r_[0, np.pad(x, (n // 2, n - n // 2), mode="reflect")]); return (c[n:] - c[:-n])[:len(x)] / n


class Track(Dry):
    """Та же дорожка, но помнит все удары: когда, как сильно, где."""
    def __init__(s, sec, air=(0, 0)): super().__init__(sec, air); s.hit = []; s.key = None; s.pre = None
    def add(s, bus, t, a, g=1.0, x=0.0):
        super().add(bus, t, a, g, x); a = np.abs(np.asarray(a, float))
        if len(a) < 200: return
        p = int(a.argmax()); e = np.cumsum(a * a); (p < .075 * SR and e[min(len(a) - 1, p + int(.085 * SR))] > .52 * e[-1]) and s.hit.append((t + p / SR, float(g * a[p]), float(np.clip(x, -1, 1))))
    def swarm(s, bus, T, K, G, X, bank):
        super().swarm(bus, T, K, G, X, bank); pk = np.array([np.abs(q).max() for q in bank]); s.hit += [(float(t), float(g * pk[int(k)]), float(np.clip(x, -1, 1))) for t, k, g, x in zip(T, K, G, X)]

    def notes(s, mat, scale, lvl, gap, n):
        """Самые сильные удары, не чаще gap: их и слышно по одному; остальная толпа остаётся сухой дробью."""
        h = np.array(sorted(s.hit, key=lambda q: -q[1])); T = []; o = np.zeros((n, 2)); rg = np.random.default_rng(sum(map(ord, mat))); keep = []
        for t, g, x in h[h[:, 0] < s.sec - .05]:
            i = bisect.bisect(T, t)
            if g < .03 * h[0, 1] or (i and t - T[i - 1] < gap) or (i < len(T) and T[i] - t < gap): continue
            T.insert(i, t); keep.append((t, g, x))
        if not keep: return o, 0
        k = np.array(sorted(keep)); ref = np.percentile(k[:, 1], 85); rk = np.argsort(np.argsort(k[:, 1])) / max(1, len(k) - 1); last = -1; m = len(scale) - 1
        for (t, g, x), r in zip(k, rk):
            q = int(np.clip(round((1 - r) * m * .8 + .5 * x + rg.uniform(-1.3, 1.3)), 0, m)); q = q if q != last else (q + (1 if q < m and (q == 0 or rg.random() < .5) else -1)); last = q; v = min(1.0, g / ref); a = tone(mat, hz(scale[q]), v, rg) * lvl * v ** .80; i = int(t * SR); a = a[: n - i]; w = float(np.clip(x * .9 + rg.uniform(-.22, .22), -.92, .92)); o[i:i + len(a), 0] += a[:, 0] * math.sqrt(1 - w); o[i:i + len(a), 1] += a[:, 1] * math.sqrt(1 + w)
        return o, len(k)

    def mix(s):
        n = int(s.sec * SR); o = sum(s.bus.values())[:n]; a, b, *l = s.air; l = l[0] if l else 0.0; o = np.stack([c + a * (c - lp(c, 1300)) + b * (c - lp(c, 5000)) + (l * lp(lp(c, 260), 260) if l > 0 else 0) for c in o.T], 1); mat, scale, lvl, sec, top, wet, gap = CFG[s.key]
        sub = sosfiltfilt(butter(2, 118, fs=SR, output="sos"), o, axis=0); pk = np.percentile(np.abs(sub), 99.9) + 1e-9; q = np.clip(sub / pk, -1.4, 1.4); body = sosfilt(butter(2, (125, 640), "band", fs=SR, output="sos"), q * np.abs(q) * .9 + np.tanh(2.6 * q) * .55, axis=0) * pk; o = sosfilt(butter(2, 46, "high", fs=SR, output="sos"), o - .86 * sub, axis=0) + .55 * body      # гул → толчок, который слышно на телефоне
        e = np.sqrt((o ** 2).mean()); N, s.cnt = s.notes(mat, scale, 1.0, gap, n); r = np.sqrt((N ** 2).mean()) + 1e-12; N *= lvl * e * 1.30 / r; send = sosfilt(butter(2, 230, "high", fs=SR, output="sos"), .62 * o + N, axis=0); ir = room(sec, top, sum(map(ord, s.key))); W = np.stack([fftconvolve(send[:, c], ir[:, c])[:n] for c in (0, 1)], 1); W *= 10 ** ((wet - 3) / 20) * np.sqrt(((o + N) ** 2).mean()) / (np.sqrt((W ** 2).mean()) + 1e-12); return thick(tint(o + N + W, EQ.get(s.key, (0,) * 5)))

    def out(s, lufs=-16.0):
        if s.pre is None: s.pre = s.mix()
        o = s.pre * 10 ** ((lufs - loudness(s.pre)) / 20); w = int(.003 * SR); lim = .86; pk = np.abs(o).max(1); env = np.maximum.reduceat(np.r_[pk, np.zeros(w - len(pk) % w)], np.arange(0, len(pk), w)); need = np.minimum(1, lim / np.maximum(env, 1e-9)); need = np.minimum(np.minimum(need, np.r_[need[1:], 1]), np.r_[1, need[:-1]])
        for i in range(1, len(need)): need[i] = min(need[i], need[i - 1] + (1 - need[i - 1]) * .06)
        s.red = 20 * math.log10(need.min()); s.act = float((need < .98).mean()); return np.clip(o * np.interp(np.arange(len(o)), (np.arange(len(need)) + .5) * w, need)[:, None], -.89, .89)
