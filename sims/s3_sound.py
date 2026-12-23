"""Звук сцен s2d03. Чистота прежде всего (правка пользователя 23.12.2026: «всё ещё не чистые хлопки»): хлопок — один голос, пузырёк с тоном снизу вверх, сухой,
и вокруг него пусто. Никакой музыки, звона, треска и эха. Соседние хлопки не ближе GAP. Удар о стенку — короткий глухой «ток», только там, где нет хлопка.
Остальные шары того же залпа звучат тихой мягкой пеной под чистыми хлопками. python3 s3_sound.py 1 → out/s2d03/snd/s01.wav"""
import json, math, sys
import numpy as np
from scipy.signal import butter, sosfilt
from s3_base import CX, OUT, R
from sound_kit import loudness, save

SR = 48000; SND = OUT / "snd"; GAP = .040; rg = np.random.default_rng(7)
lp = lambda s, f, k=2: sosfilt(butter(k, f, fs=SR, output="sos"), s)


def bubble(f0, up=1.9, ms=34, click=.05):
    """Чистый «блоп»: синус быстро взлетает и гаснет; вторая гармоника — чуть, щелчка почти нет."""
    t = np.arange(int(ms * 5e-3 * SR)) / SR; f = f0 * (1 + (up - 1) * (1 - np.exp(-t / (ms * .9e-3)))); p = 2 * np.pi * np.cumsum(f) / SR; s = (np.sin(p) + .10 * np.sin(2 * p)) * np.exp(-t / (ms * 1e-3)) * np.sin(np.minimum(t / .0022, 1) * np.pi / 2) ** 2
    s[-240:] *= np.linspace(1, 0, 240); n = int(.003 * SR); s[:n] += click * lp(rg.normal(0, 1, n), 5000) * np.hanning(n); return s


def tok(f0, ms=15):
    """Удар о стенку: короткий глухой стук вниз по тону, без звона."""
    t = np.arange(int(ms * 5e-3 * SR)) / SR; p = 2 * np.pi * np.cumsum(f0 * (1 + .5 * np.exp(-t / .006))) / SR; s = np.sin(p) * np.exp(-t / (ms * 1e-3)) * np.minimum(t / .0012, 1); s[-120:] *= np.linspace(1, 0, 120); return s


def hap(g):
    """Пасть захлопнулась: один плотный «хап» — низкий толчок и короткий мягкий шорох зубов."""
    t = np.arange(int(.22 * SR)) / SR; p = 2 * np.pi * np.cumsum(88 + 120 * np.exp(-t / .018)) / SR; b = np.sin(p) * np.exp(-t / .050) * np.minimum(t / .0015, 1); x = rg.normal(0, 1, len(t)); x = lp(x, 2600) - lp(x, 500); return b + (.30 + .12 * g) * x / np.abs(x).max() * np.exp(-t / .016) * np.minimum(t / .001, 1)


class Mix:
    def __init__(s, sec): s.n = int((sec + .5) * SR); s.sec = sec; s.bus = {k: np.zeros((s.n, 2)) for k in ("хлопки", "стуки", "пасть", "пена")}; s.ev = []

    def add(s, bus, t, a, g, x=0.0):
        i = int(t * SR); a = a[: s.n - i]; q = np.clip(x, -1, 1) * .55; s.bus[bus][i:i + len(a)] += np.c_[a * math.sqrt((1 - q) / 2), a * math.sqrt((1 + q) / 2)] * g * 1.414
        if bus != "пена": s.ev.append((t, bus, float((a[: int(.03 * SR)] ** 2).sum()) * g * g * 2))

    def out(s):
        """Громкость, мягкий ограничитель пиков, замер чистоты: каждый хлопок против всего остального в его 30 мс."""
        o = sum(s.bus.values()); g = 10 ** ((-16.0 - loudness(o[: int(s.sec * SR)])) / 20); o = o * g; lim = .84; pk = np.abs(o).max(1); w = int(.004 * SR); env = np.maximum.reduceat(np.r_[pk, np.zeros(w - len(pk) % w)], np.arange(0, len(pk), w)); need = np.minimum(1, lim / np.maximum(env, 1e-9)); need = np.minimum(np.minimum(need, np.r_[need[1:], 1]), np.r_[1, need[:-1]])
        for i in range(1, len(need)): need[i] = min(need[i], need[i - 1] + (1 - need[i - 1]) * .10)
        k = np.interp(np.arange(len(o)), (np.arange(len(need)) + .5) * w, need); o = np.clip(o * k[:, None], -.89, .89)[: int(s.sec * SR)]; s.red = 20 * math.log10(max(1e-9, need.min())); T = np.cumsum((sum(s.bus.values()) ** 2).sum(1)); n = int(.03 * SR); s.clean = {}
        for b in ("хлопки", "стуки"): v = np.array([10 * math.log10(e / max(1e-9 + abs(T[min(s.n - 1, int(t * SR) + n)] - T[int(t * SR)] - e), 1e-9)) for t, q, e in s.ev if q == b]); s.clean[b] = dict(n=len(v), med=round(float(np.median(v)), 1), ok=round(float(np.mean(v > 6)), 2))
        return o


def foam(M, t, f, x, power=.10):
    """Все остальные шары залпа: каждый — свой крошечный пузырёк без щелчка; вместе это тихая мягкая пена на 20 дБ ниже чистого хлопка."""
    if not len(t): return 0
    dens = max(1.0, len(t) * .02 / max(.05, t.max() - t.min())); g = power / math.sqrt(dens); B = [bubble(q, 1.6, 12, 0) for q in np.geomspace(500, 1900, 40)]
    for a, b, c in zip(t, f, x): M.add("пена", a, B[int(np.clip(40 * math.log(b / 500) / math.log(3.8), 0, 39))], g, c)
    return len(t)


def shark(M, z):
    b = z["births"]; E = z["eats"]; bt = z["bites"]; c = z["cnt"].astype(float); prog = lambda t: math.log(c[min(len(c) - 1, int(t * 60))]) / math.log(8192); used = []; heard = 0; B = b[:, 3].astype(int); own = []
    for k, t0 in enumerate(bt, 1):
        g = prog(t0); M.add("пасть", t0 + .165, hap(g), .95); used.append((t0 + .165, .07)); i = np.where(E[:, 3] == k)[0]; heard += foam(M, E[i, 0] + rg.uniform(0, 1 / 240, len(i)), np.full(len(i), 520.0), (E[i, 1] - CX) / R, .06)
        i = np.where(B == k)[0]; f = lambda u: 430 + 330 * g + (260 + 340 * g) * u; last = -1.0; rest = []; gap = GAP; prev = 0.0
        for a, q in enumerate(i):
            t = b[q, 0]; u = a / max(1, len(i) - 1)
            if t - last >= gap - 1e-6:
                w = rg.uniform(-7, 7)
                while abs(w - prev) < 2.5: w = rg.uniform(-7, 7)                # соседние хлопки всегда заметно разной высоты: крупный — ниже и длиннее, мелкий — выше и короче
                prev = w; gap = rg.uniform(GAP, .074); M.add("хлопки", t, bubble(f(.35 + .3 * u) * 2 ** (w / 12), rg.uniform(1.55, 2.15), (36 - 12 * g) * 2 ** (-w / 24)), rg.uniform(.72, 1.0), (b[q, 1] - CX) / R * 2 + rg.uniform(-.25, .25)); used.append((t, .09)); last = t; heard += 1; own.append(t)
            else: rest.append(q)
        rest = np.array(rest, int); heard += foam(M, b[rest, 0] + rg.uniform(0, 1 / 240, len(rest)), f(np.linspace(0, 1, len(rest))) * 1.3, (b[rest, 1] - CX) / R * 2) if len(rest) else 0
    h = z["hits"]; o = np.argsort(-h[:, 3]); last = []
    for q in o:                                                                # сильные удары — первыми; рядом с хлопком или другим стуком удар молчит
        t, x, y, v, kd = h[q]; g = prog(t)
        if any(-.045 < t - u < d for u, d in used) or any(abs(t - u) < .085 + .05 * g for u in last): continue
        last.append(t); M.add("стуки", t, tok((230 + 230 * g + 60 * (540 - y) / 506) * 2 ** (rg.uniform(-1.5, 1.5) / 12) * (.85 if kd == 2 else 1.0), 17 - 6 * g), .30 + .30 * min(1, v / 1100), (x - CX) / R)
    f = float(z["done"]) + .62; M.add("пасть", f, np.r_[bubble(210, 1.5, 60, 0)], .8); return heard, len(b) + len(E), own


def main(k):
    z = np.load(OUT / f"s{k:02d}.npz"); z = {q: z[q] for q in z.files}; M = Mix(len(z["cnt"]) / 60); heard, born, own = {1: shark}[k](M, z); o = M.out(); d = np.diff(own); lu = loudness(o)
    print(f"сцена {k}: чистота {M.clean} | хлопки не ближе {d.min() * 1000:.0f} мс | звучит {heard} из {born} | {lu:.1f} LUFS, ограничитель до {M.red:.1f} дБ"); bad = [q for q, v in M.clean.items() if v["ok"] < .92] + (["не все шары звучат"] if heard != born else []) + (["ограничитель давит"] if M.red < -5 else [])
    print("барьер:", bad or "пройден")
    if bad: return 1
    SND.mkdir(exist_ok=True); w = SND / f"s{k:02d}.wav"; save(w, o); w.with_suffix(".json").write_text(json.dumps(dict(clean=M.clean, heard=heard, born=born, lufs=round(float(lu), 1)), ensure_ascii=False)); return 0


if __name__ == "__main__": sys.exit(main(int(sys.argv[1])))
