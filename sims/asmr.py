"""ASMR-звуки для симуляций: только короткие «живые» события, никакого фона (правило от пользователя: «без фонового шума,
только разнообразные асмр звуки шариков»). Ни подкладов, ни шороха волн, ни свиста: между событиями — тишина.
Mix(sec): add(звук, когда, громкость, x от -1 до 1, реверб) → save(path). Панорама бинауральная (дальнее ухо слышит чуть позже и тише)."""
import math
from functools import lru_cache
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
_t = lambda d: np.arange(int(d * SR)) / SR
_n = lambda s: s / max(1e-9, np.abs(s).max())
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)


def _modes(f, parts, d, att=.0004, seed=0):
    """Удар по твёрдому телу: сумма затухающих тонов (кратность, громкость, затухание в секундах)."""
    t = _t(d); r = np.random.default_rng(seed); s = sum(a * np.sin(2 * np.pi * f * m * t + r.uniform(0, 6.28)) * np.exp(-t / q) for m, a, q in parts if f * m < 20000)
    return s * np.clip(t / att, 0, 1) * np.clip((d - t) / .01, 0, 1)


@lru_cache(4000)
def marble(size=.5, v=0):
    """Стеклянный шарик о шарик: size 0 — бусина (тонко «тик»), 1 — большой шар (глухо «тук»)."""
    r = np.random.default_rng(900 + v); f = 5200 * 2 ** (-2.3 * size) * r.uniform(.93, 1.08); q = .008 + .020 * size
    return _n(_modes(f, ((1, 1, q), (1.52, .55, q * .7), (2.31, .35, q * .5), (.36, .45 * size, q * 1.6)), .05 + .16 * size, seed=v))


@lru_cache(4000)
def glass(m=84, v=0):
    """Звонкое стекло на ноте m: «тинь» с хвостом 0.5–0.9 с."""
    f = hz(m); return _n(_modes(f, ((1, 1, .34), (2.32, .34, .14), (4.25, .16, .06), (6.63, .08, .03)), 1.1, seed=v))


@lru_cache(4000)
def ceramic(size=.5, v=0):
    """Фарфор: осколок стукнул о дно. size 1 — тяжёлый кусок («ток»), 0 — крошка («цинь»)."""
    r = np.random.default_rng(300 + v); f = 3900 * 2 ** (-2.2 * size) * r.uniform(.88, 1.14); q = .022 + .030 * size
    return _n(_modes(f, ((1, 1, q), (1.62, .62, q * .75), (2.41, .42, q * .5), (3.35, .24, q * .35)), .10 + .22 * size, seed=v))


@lru_cache(4000)
def wood(m=60, v=0):
    """Деревянный «ток» — шар о доску."""
    f = hz(m); return _n(_modes(f, ((1, 1, .050), (2.57, .42, .020), (4.9, .18, .009)), .26, att=.0008, seed=v))


@lru_cache(4000)
def plip(f0=1100, up=.5, v=0):
    """Капля: пузырёк под водой, тон чуть ползёт вверх. f0 400 — «бульк», 2500 — «плинь»."""
    q = 10.5 / (f0 + 260); d = min(.24, q * 7); t = _t(d); ph = 2 * np.pi * f0 * (t + up * t * t / (2 * d) * 2.2); s = np.sin(ph) * np.exp(-t / q) * np.clip(t / .0012, 0, 1) + .18 * np.sin(2 * ph) * np.exp(-t / (q * .5))
    return _n(s * np.clip((d - t) / .006, 0, 1))


@lru_cache(400)
def splash(n=12, low=420, high=2400, spread=.16, v=0):
    """Всплеск без шума: горсть капель разного размера."""
    r = np.random.default_rng(v); o = np.zeros(int((spread * 3 + .3) * SR))
    for j in range(n):
        d = min(spread * 3, r.exponential(spread * .6)) if j else 0.0; f = low if j == 0 else math.exp(r.uniform(math.log(low), math.log(high))); s = plip(round(f, -1), round(r.uniform(.2, .9), 1), int(r.integers(6))); i = int(d * SR); s = s[:len(o) - i]; o[i:i + len(s)] += s * (1.0 if j == 0 else r.uniform(.2, .6) * math.exp(-d * 3))
    return _n(o)


@lru_cache(4000)
def pop(f=900, v=0):
    """Лопнул пузырёк упаковки: щелчок и короткий провал тона."""
    t = _t(.07); fr = f * (1 + 1.1 * np.exp(-t / .0035)); s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / .011) * np.clip(t / .0003, 0, 1); r = np.random.default_rng(v)
    return _n(s + .30 * _modes(f * 4.7 * r.uniform(.9, 1.1), ((1, 1, .002),), .07))


@lru_cache(4000)
def click(m=88, v=0):
    """Деталь встала на место: двойной сухой щелчок «к-тк»."""
    f = hz(m); a = _modes(f, ((1, 1, .010), (1.71, .6, .006), (2.9, .4, .004)), .09, seed=v); b = np.zeros(len(a) + int(.013 * SR)); b[:len(a)] += a * .45; b[-len(a):] += a; return _n(b)


@lru_cache(400)
def boop(m=62, v=0):
    """Моти: мягкое «буп» — резиновый прыжок."""
    t = _t(.30); f = hz(m) * (1 + .42 * np.exp(-t / .030) + .05 * np.sin(2 * np.pi * 11 * t) * np.exp(-t / .1)); ph = 2 * np.pi * np.cumsum(f) / SR; return _n((np.sin(ph) + .22 * np.sin(2 * ph)) * np.exp(-t / .070) * np.clip(t / .003, 0, 1))


@lru_cache(400)
def squish(v=0):
    """Моти приземлился: влажное «чпок» из трёх пузырьков."""
    r = np.random.default_rng(50 + v); o = np.zeros(int(.3 * SR))
    for j in range(4): s = plip(round(r.uniform(240, 620), -1), .8, j); i = int((.016 * j + r.uniform(0, .006)) * SR); o[i:i + len(s)] += s[:len(o) - i] * (1 - .18 * j)
    return _n(o)


@lru_cache(400)
def thump(f=62, d=.16):
    """Низкий мягкий удар (тело, сердце)."""
    t = _t(d * 3); return _n(np.sin(2 * np.pi * (f * t + f * .03 * (1 - np.exp(-t / .02)))) * np.exp(-t / d * 1.6) * np.clip(t / .004, 0, 1))


@lru_cache(400)
def fwip(a=240, b=720, d=.14):
    """Подбросило: короткий скользящий тон вместо свиста."""
    t = _t(d); f = a * (b / a) ** (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2


def crackle(d, n, v=0, a=1.0):
    """Трещина бежит: россыпь сухих щелчков, чаще к концу."""
    r = np.random.default_rng(v); o = np.zeros(int((d + .12) * SR))
    for j in range(n): s = ceramic(round(r.uniform(0, .45), 1), int(r.integers(12)))[:int(.05 * SR)]; i = int(d * (r.random() ** .7) * SR); s = s * np.linspace(1, 0, len(s)); o[i:i + len(s)] += s[:len(o) - i] * r.uniform(.25, 1)
    return _n(o) * a


class Mix:
    def __init__(self, sec): self.N = int((sec + 1.5) * SR); self.sec = sec; self.dry = np.zeros((self.N, 2)); self.wet = np.zeros((self.N, 2)); self.count = {}

    def add(self, s, t, g=1.0, x=0.0, w=.18, tag="?"):
        i = int(t * SR)
        if i < 0 or i >= self.N - 40 or g <= 0: return
        x = float(np.clip(x, -1, 1)); self.count[tag] = self.count.get(tag, 0) + 1; dl = int(abs(x) * 24); far = 1 - .62 * abs(x)                   # до 0.5 мс задержки на дальнее ухо
        for ch in (0, 1):
            f = (x > 0) == (ch == 0) and x != 0; j = i + (dl if f else 0); q = s[:self.N - j] * g * (far if f else 1.0); self.dry[j:j + len(q), ch] += q
            if w > 0: self.wet[j:j + len(q), ch] += q * w

    def save(self, path, gain=1.0, room=.9):
        """Небольшая комната (короткий хвост), мягкий потолок, без нормализации шума: тишина остаётся тишиной."""
        r = np.random.default_rng(4); t = _t(room * 1.6); ir = r.normal(0, 1, (len(t), 2)) * np.exp(-t / (room * .22))[:, None]; sos = butter(2, [300, 6500], "band", fs=SR, output="sos"); ir = np.c_[sosfilt(sos, ir[:, 0]), sosfilt(sos, ir[:, 1])]; ir /= np.sqrt((ir ** 2).sum(0))
        o = self.dry + np.c_[fftconvolve(self.wet[:, 0], ir[:, 0])[:self.N], fftconvolve(self.wet[:, 1], ir[:, 1])[:self.N]]; o = o[:int(self.sec * SR)]; p = np.percentile(np.abs(o).max(1).reshape(-1)[:len(o) // 480 * 480].reshape(-1, 480).max(1), 99.5); o = np.tanh(o / p * 1.1 * gain); f = int(.4 * SR); o[-f:] *= np.linspace(1, 0, f)[:, None]
        from scipy.io import wavfile; wavfile.write(path, SR, (o / np.abs(o).max() * .92 * 32767).astype(np.int16)); return self.count


def mux(video, wav, out, target=-17.0, extra=()):
    """Видео без перекодирования + звук: линейное усиление до target LUFS и лимитер на пиках (без «накачки» тишины)."""
    import re, subprocess
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; g = target - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *video, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:attack=2:release=60:level=false", "-ar", "48000", "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", *extra, out], check=True); return g
