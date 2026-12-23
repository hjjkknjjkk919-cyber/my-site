"""Звук сцен s2d03 — по устройству лучшего ролика ниши (замер спектра 23.12.2026), свои ноты и свой синтез. Музыки, звона и треска нет:
укус — короткий «хрум» с низким толчком; вылет — один мягкий «блоп» вверх; дальше каждый слышный хлопок — это шар, который в этот миг ударился и отскочил.
У каждого шара своя высота. Хлопки не ближе GAP. python3 s3_sound.py 1 [hi — ещё звонче] → out/s2d03/snd/s01.wav"""
import json, math, sys
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
from s3_base import CX, OUT, R
from sound_kit import loudness, save

SR = 48000; SND = OUT / "snd"; GAP = .048; rg = np.random.default_rng(7); HI = 2 if "hi" in sys.argv else 1; NOTES = (83, 86, 88, 90, 93, 95, 98, 100)       # высоты шаров: соседние сочетаются, мотива не складывается
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
lp = lambda s, f, k=2: sosfilt(butter(k, f, fs=SR, output="sos"), s)


def bubble(f0, up=.24, bend=.085, tau=.040, att=.0012, crisp=1.0):
    """Чистый звонкий пузырёк: резкое начало с коротким влажным щелчком, светлые обертоны, тон плавно едет вверх и гаснет."""
    t = np.arange(int(tau * 6 * SR)) / SR; p = 2 * np.pi * np.cumsum(f0 * (1 + up * t / bend)) / SR; e = np.exp(-t / tau); s = (np.sin(p) + .13 * crisp * np.sin(2 * p) * e ** .8 + .07 * crisp * np.sin(3 * p) * e ** 2) * e * np.sin(np.minimum(t / att, 1) * np.pi / 2) ** 2; s[-480:] *= np.linspace(1, 0, 480)
    n = int(.006 * SR); c = rg.normal(0, 1, n); c = lp(c, 10000) - lp(c, 2800); s[:n] += .17 * crisp * c / c.std() * np.exp(-np.arange(n) / SR / .0011); return s


def hrum(g):
    """Пасть: два лёгких щелчка зубов, потом «хрум» — низкий толчок и мягкий шорох."""
    n = int(.42 * SR); t = np.arange(n) / SR; x = rg.normal(0, 1, n); x = lp(x, 9500) - lp(x, 700); x /= x.std(); at = lambda d, tau: np.where(t >= d, np.exp(-(t - d) / tau) * np.clip((t - d) / .002, 0, 1), 0.0); u = np.maximum(0, t - .09)
    return np.sin(2 * np.pi * (165 * u + 1.1 * (1 - np.exp(-u / .012)))) * at(.09, .034) * .95 + x * (.05 * at(0, .014) + .07 * at(.045, .014) + (.34 + .04 * g) * at(.09, .045))


class Mix:
    def __init__(s, sec): s.n = int((sec + .5) * SR); s.sec = sec; s.bus = {k: np.zeros((s.n, 2)) for k in ("хлопки", "укус", "пасть")}; s.ev = []

    def add(s, bus, t, a, g, x=0.0):
        i = int(t * SR); a = a[: s.n - i]; q = np.clip(x, -1, 1) * .55; s.bus[bus][i:i + len(a)] += np.c_[a * math.sqrt((1 - q) / 2), a * math.sqrt((1 + q) / 2)] * g * 1.414
        s.ev.append((t, bus, float((a[: int(.03 * SR)] ** 2).sum()) * g * g * 2))

    def out(s):
        """Громкость, мягкий ограничитель пиков, замер чистоты: каждый хлопок против всего остального в его 30 мс."""
        o = sum(s.bus.values()); r = np.random.default_rng(3); L = int(.30 * SR); ir = lp(r.normal(0, 1, (2, L)), 8000).T * (np.exp(-np.arange(L) / SR / .075) * np.clip(np.arange(L) / SR / .010, 0, 1))[:, None]; w = np.c_[fftconvolve(o[:, 0], ir[:, 0]), fftconvolve(o[:, 1], ir[:, 1])][: len(o)]; o = o + w * (np.sqrt((o ** 2).mean() / (w ** 2).mean()) * 10 ** (-14 / 20))      # едва заметный воздух комнаты
        g = 10 ** ((-16.0 - loudness(o[: int(s.sec * SR)])) / 20); o = o * g; lim = .84; pk = np.abs(o).max(1); w = int(.004 * SR); env = np.maximum.reduceat(np.r_[pk, np.zeros(w - len(pk) % w)], np.arange(0, len(pk), w)); need = np.minimum(1, lim / np.maximum(env, 1e-9)); need = np.minimum(np.minimum(need, np.r_[need[1:], 1]), np.r_[1, need[:-1]])
        for i in range(1, len(need)): need[i] = min(need[i], need[i - 1] + (1 - need[i - 1]) * .10)
        k = np.interp(np.arange(len(o)), (np.arange(len(need)) + .5) * w, need); o = np.clip(o * k[:, None], -.89, .89)[: int(s.sec * SR)]; s.red = 20 * math.log10(max(1e-9, need.min())); T = np.cumsum((sum(s.bus.values()) ** 2).sum(1)); n = int(.03 * SR); s.clean = {}
        for b in ("хлопки", "укус"): v = np.array([10 * math.log10(e / max(1e-9 + abs(T[min(s.n - 1, int(t * SR) + n)] - T[int(t * SR)] - e), 1e-9)) for t, q, e in s.ev if q == b]); s.clean[b] = dict(n=len(v), med=round(float(np.median(v)), 1), ok=round(float(np.mean(v > 6)), 2))
        return o


def shark(M, z):
    c = z["cnt"].astype(float); prog = lambda t: math.log(c[min(len(c) - 1, int(t * 60))]) / math.log(8192); own = []; B = z["births"]; E = z["eats"]; busy = []; eaten = 0
    for k, t0 in enumerate(z["bites"], 1):
        g = prog(t0); M.add("пасть", t0 + .16 - .09, hrum(g), .62); busy.append((t0 + .16, .13, .27)); e = E[E[:, 3] == k]; e = e[np.argsort(e[:, 0], kind="stable")]; n = len(e); m = min(n, 9); last = 0.0
        for a, w in enumerate(np.unique(np.linspace(0, n - 1, m).round().astype(int))):       # зубы сомкнулись: лопается каждый съеденный (до девяти — все до одного, дальше девять чётких подряд)
            t = max(e[w, 0], last + (.025 if m > 5 else .036) + rg.uniform(0, .006)); last = t; M.add("укус", t, bubble(hz(NOTES[(a * 3 + k) % 8] - 2) * 2 ** (rg.uniform(-.4, .4) / 12), 1.0, .050, .021, .0008, 2.2), 1.15 - .02 * a, (e[w, 1] - CX) / R * 1.5 + .35 * (-1) ** a); eaten += 1
        i = np.where(B[:, 3] == k)[0][0]; t = B[i, 0] + .02; M.add("хлопки", t, bubble(hz(71 + 3 * g), .85, .080, .046), 1.05); busy.append((t, .05, .10)); own.append(t)      # облако вылетело: один «блоп»
    h = z["hits"]; h = h[(h[:, 0] > .03) & (h[:, 0] < float(z["done"]) + 1.0)]; last = []
    for q in np.lexsort((h[:, 0], -np.minimum(h[:, 3] / 300, 1).round(1))):        # сначала сильные удары; слишком близкие друг к другу молчат — иначе снова треск
        t, x, y, v, kd, i = h[q]; g = prog(t)
        if v < 110 or any(-a < t - u < b for u, a, b in busy): continue
        k = np.searchsorted(last, t); d = GAP + .020 * ((int(i) * 7) % 5) / 4
        if (k and t - last[k - 1] < d) or (k < len(last) and last[k] - t < d): continue
        last.insert(k, t); m = NOTES[(int(i) * 5 + 1) % (4 + int(round(4 * min(1, g * 2.6))))]; M.add("хлопки", t, bubble(hz(m + 3 * (HI - 1)) * 2 ** (rg.uniform(-.15, .15) / 12), crisp=1.0 if HI == 1 else 1.9), (.62 + .38 * min(1, v / 700)) * (.92 if m > 93 else 1.0), (x - CX) / R); own.append(t)
    M.add("пасть", float(z["done"]) + 1.25, bubble(180, .5, .2, .10, .01), .8); print("лопнуло на зубах отдельно:", eaten, "из", len(E)); return len(last), len(h), sorted(own)


def main(k):
    z = np.load(OUT / f"s{k:02d}.npz"); z = {q: z[q] for q in z.files}; M = Mix(len(z["cnt"]) / 60); heard, born, own = {1: shark}[k](M, z); o = M.out(); d = np.diff(own); lu = loudness(o)
    print(f"сцена {k}: чистота {M.clean} | хлопки не ближе {d.min() * 1000:.0f} мс, в секунду до {max(np.searchsorted(own, t + 1) - np.searchsorted(own, t) for t in own)} | ударов слышно {heard} из {born} | {lu:.1f} LUFS, ограничитель до {M.red:.1f} дБ"); bad = [q for q, v in M.clean.items() if v["ok"] < .75 and q == "хлопки" or v["med"] < 3] + (["ограничитель давит"] if M.red < -5 else [])
    print("барьер:", bad or "пройден")
    if bad: return 1
    SND.mkdir(exist_ok=True); w = SND / f"s{k:02d}{'_hi' if HI == 2 else ''}.wav"; save(w, o); w.with_suffix(".json").write_text(json.dumps(dict(clean=M.clean, heard=heard, born=born, lufs=round(float(lu), 1)), ensure_ascii=False)); return 0


if __name__ == "__main__": sys.exit(main(int(sys.argv[1])))
