"""Звуковой движок s2d02: звук рождается только из событий механики — ударов о стенку и лопнувших шаров.

Приказ пользователя (сказан трижды): «чтоб звук лопающихся шариков и стука их о стенки круга не сливался с фоновой музыкой, чтобы они были
приятными и разнообразными»; «музыка должна выбиваться из стуков шариков о стенки круга». Поэтому:
  • фоновой музыки нет: каждая нота — настоящий удар шарика о стенку, в тот же момент и с той же стороны (knock); материал стенки — инструмент;
  • пока ударов мало, каждый удар — следующая нота мотива; когда много, из ударов берутся те, что попали в ритм (conduct);
  • хлопок (pop) — другой звук: сухой, короткий, без тона-хвоста и реверба, встаёт МЕЖДУ нотами, хвосты нот под ним приседают на 7 дБ;
  • КАЖДЫЙ разрезанный, раздавленный, разделившийся шарик хлопает сам (приказ 23.12.2026: «даже если это превратится в звуковую кашу») — ничего не
    прореживать; гущу собирает Track.crowd: каждый хлопок короче и тише, но все до одного, а на каждой ноте каша на миг приседает — мелодию слышно;
  • все звуки приведены к одной слышимой громкости (unit), render() мерит, на сколько дБ каждый хлопок и стук громче всего остального, —
    сборка не пропускает микс, где они тонут (GATE в s2d02_sound.py);
Остальные правила («без фонового шума, спокойно, тихо, до мурашек»):
  • чем полнее круг, тем выше тональность (ступенями по фразам) и живее темп;
  • «вдох»: за 0.14 с до взрыва гаснут реверб и верха, потом удар; «пересыпание бусин» — только в короткой лавине;
  • частоты: срез ниже 65 Гц, −3 дБ на 3.5 кГц; 9D мягкий: панорама ±70 %, задержка 0.35–0.65 мс, дальнее ухо глуше выше 4 кГц;
  • звук на 12 мс раньше кадра; тишины нет — хвост реверба; −15 LUFS, пик −1 dBTP.
Все мелодии — народные или классика без авторских прав; живые звуки — CC0 (foley/CREDITS.md)."""
import os; [os.environ.setdefault(q, "1") for q in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")]      # четыре механики сразу: иначе потоки душат друг друга
import math
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, resample_poly, sosfilt
import sound_packs as SP

SR = 48000; LEAD = 0.012; VOICES = 16; N60 = int(.06 * SR)
TONAL = {"стук": "стуки", "призвук": "призвуки", "хлопок": "хлопки", "тело": "тело", "нота": "ноты", "аккорд": "ноты", "перелив": "ноты", "рост": "ноты"}      # остальное — «события»
_F = {}


def foley():
    if not _F:
        z = np.load(Path(__file__).parent / "foley" / "foley.npz")
        for k in z.files: a, b = k.rsplit("_", 1); _F.setdefault(a, []).append(z[k].astype(np.float32) / 32000) if a != "bed" else _F.setdefault("bed_" + b, z[k].astype(np.float32) / 30000)
        for more in ("foley2.npz", "foley3.npz", "foley4.npz"):                           # второй, третий и четвёртый наборы: только новые виды, старые голоса не меняются
            z = np.load(Path(__file__).parent / "foley" / more); have = set(_F)
            for k in z.files: a = k.rsplit("_", 1)[0]; assert a not in have, a; _F.setdefault(a, []).append(z[k].astype(np.float32) / 32000)
    return _F


def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def smooth(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def pitch(s, semis):
    """Питч сменой скорости (коротким ударам это и нужно: выше — короче)."""
    r = 2 ** (semis / 12); n = int(len(s) / r)
    return s if abs(semis) < .01 or n < 8 else np.interp(np.arange(n) * r, np.arange(len(s)), s)


def lowpass(s, fc): a = math.exp(-2 * math.pi * min(fc, 20000) / SR); return lfilter([1 - a], [1, -a], s)


@lru_cache(600)
def body(f=110, ms=70, drop=1.35):
    """Тёплое тело удара: синус 85–140 Гц, в первые миллисекунды чуть выше — плотный мягкий «тум»."""
    t = np.arange(int(ms * 5e-3 * SR)) / SR; fr = f * (1 + (drop - 1) * np.exp(-t / .012)); ph = 2 * np.pi * np.cumsum(fr) / SR
    s = (np.sin(ph) + .16 * np.sin(2 * ph)) * np.exp(-t / (ms * 1e-3)) * np.clip(t / .0025, 0, 1); k = int(.2 * len(s)); s[-k:] *= np.linspace(1, 0, k); return s


def _mod(m, parts, dur, att=.002, bend=0.0, bt=.02, trem=0.0, noise=0.0, seed=0):
    """Нота из затухающих обертонов: parts — (кратность, громкость, затухание с). bend — насколько выше (полутонов) начинается тон, bt — за сколько садится."""
    t = np.arange(int(dur * SR)) / SR; r = np.random.default_rng(seed + int(m)); ph = 2 * np.pi * np.cumsum(hz(m) * 2 ** (bend * np.exp(-t / bt) / 12)) / SR
    s = sum(a * np.sin(k * ph + r.uniform(0, .6)) * np.exp(-t / q) for k, a, q in parts if hz(m) * k < 16000) * np.clip(t / att, 0, 1)
    if trem: s = s * (1 - trem * .5 * (1 - np.cos(2 * np.pi * 5.2 * t)))
    if noise: s = s + noise * lowpass(r.normal(0, 1, len(t)), 5000) * np.exp(-t / .004)
    k = int(.25 * len(s)); s[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2; return s


NEW = {   # стенки: у каждой механики свой материал, а нота — та же, что в мелодии
    "bamboo": lambda m: _mod(m, ((1, 1, .26), (2.78, .34, .075), (5.1, .13, .03), (.5, .10, .12)), .9, .0012, bend=.35, bt=.008, noise=.22),               # бамбук: полый тёплый «ток»
    "steel": lambda m: _mod(m, ((1, 1, .80), (2.0, .20, .40), (2.76, .30, .26), (5.40, .16, .09), (8.93, .05, .03)), 1.8, .0015, noise=.06),              # железо пресса: глуховатое «донг»
    "litho": lambda m: _mod(m, ((1, 1, .15), (2.76, .42, .055), (5.4, .22, .02), (3.0, .10, .55), (6.0, .05, .30)), 1.4, .0010, noise=.30),              # камень с кристаллом внутри: «тук» и искра следом
    "xylo": lambda m: _mod(m, ((1, 1, .17), (3.0, .34, .06), (6.1, .14, .022)), .7, .0008, noise=.26),                                                      # деревянный кубик: сухое звонкое «тик»
    "clock": lambda m: _mod(m, ((1, 1, 1.0), (1.003, .5, .9), (2.76, .42, .42), (5.40, .22, .16), (.5, .25, .8)), 2.2, .0015),                              # бой часов: стержень с глубоким хвостом
    "waterglass": lambda m: _mod(m, ((1, 1, .36), (2.32, .16, .16), (3.1, .06, .07)), 1.1, .003, bend=-3.2, bt=.022),                    # пузырёк в стакане: тон чуть снизу вверх, «плинь»
    "softglass": lambda m: _mod(m, ((1, 1, .95), (1.004, .5, .9), (2, .15, .42), (3, .06, .2), (5.4, .03, .06)), 2.2, .004),              # челеста: стеклянный молоточек
    "porcelain": lambda m: _mod(m, ((1, 1, .34), (.5, .22, .2), (2.76, .34, .10), (5.4, .15, .035)), 1.0, .0012, noise=.10),            # чашка на ноте: звонкое «тон»
    "vibes": lambda m: _mod(m, ((1, 1, 1.15), (4, .20, .22), (9.9, .05, .04)), 2.0, .002, trem=.22),                                      # вибрафон: мягко качается
    "ember": lambda m: _mod(m, ((1, 1, .26), (2.0, .20, .08), (3.93, .16, .03), (6.8, .05, .012)), .75, .0015, bend=1.2, bt=.008, noise=.22),   # полено: тёплый «ток»
    "waterdrop": lambda m: _mod(m, ((1, 1, .13), (2, .12, .06)), .5, .0018, bend=-5.0, bt=.030),                                          # капля: короткое «плюнь» вверх
    "icebell": lambda m: _mod(m, ((1, 1, .75), (1.005, .4, .7), (2.76, .36, .30), (5.4, .20, .12), (8.93, .08, .05)), 1.9, .0012),        # ледяной колокольчик
    "pizz": lambda m: _mod(m, ((1, 1, .30), (2, .52, .15), (3, .28, .085), (4, .17, .055), (5, .09, .04), (6.03, .05, .03)), 1.0, .003, bend=.4, bt=.010, noise=.10),   # щипок виолончели: крадущийся капкан
    "lovebox": lambda m: _mod(m, ((1, 1, .34), (2, .36, .14), (3, .18, .07), (1.004, .42, .95), (4.01, .10, .30)), 1.9, .0025, bend=.3, bt=.010, noise=.05),               # тот же щипок со стеклянным хвостом: капкан влюбился
    "jelly": lambda m: _mod(m, ((1, 1, .22), (2, .18, .09), (4.02, .10, .5), (6.0, .04, .35)), 1.0, .006, bend=4.5, bt=.035),              # желе: «блюп» сверху вниз и звёздочка следом
}


@lru_cache(600)
def tone(inst, m, cutoff=1.0, dur=1.0):
    """Нота инструмента механики; dur < 1 — короче хвост (стаккато). Регистр ниже/выше — тот же тембр."""
    s = np.asarray(NEW[inst](int(m)) if inst in NEW else SP.INSTR[inst](int(m), .5), float)
    if dur < 1: n = int(len(s) * dur); s = s[:n].copy(); k = int(n * .6); s[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    return s / max(1e-9, np.abs(s).max())


def air(sec, f0, f1, width=.55, seed=3):
    """Воздух: шум, полоса которого едет от f0 к f1 (Гц) — вихрь втягивания, дуновение."""
    from scipy.signal import istft, stft
    r = np.random.default_rng(seed); n = int(sec * SR); f, t, Z = stft(r.normal(0, 1, n), SR, nperseg=1024); k = np.clip(t / sec, 0, 1); c = np.log2(f0) + (np.log2(f1) - np.log2(f0)) * k ** .8; Z *= np.exp(-.5 * ((np.log2(np.maximum(f, 20))[:, None] - c[None]) / width) ** 2); s = istft(Z, SR)[1][:n]; return s / (np.abs(s).max() + 1e-9)


def inflate(sec, m0, m1, seed=5):
    """Надувается пузырь: мягкий тон ползёт вверх, под конец плёнка дрожит от натяжения."""
    t = np.arange(int(sec * SR)) / SR; k = t / sec; r = np.random.default_rng(seed); m = m0 + (m1 - m0) * (k * k * (3 - 2 * k)) + .25 * k ** 3 * np.sin(2 * np.pi * (6 + 7 * k) * t); ph = 2 * np.pi * np.cumsum(hz(m)) / SR
    s = (np.sin(ph) + .22 * np.sin(2 * ph) + .07 * np.sin(3 * ph)) * (.25 + .75 * k ** 1.3) * (1 - .22 * k ** 2 * (1 - np.cos(2 * np.pi * (6 + 7 * k) * t))) + .10 * lowpass(r.normal(0, 1, len(t)), 1800) * k; a = int(.05 * SR); s[:a] *= np.linspace(0, 1, a); b = int(.03 * SR); s[-b:] *= np.linspace(1, 0, b); return s / np.abs(s).max()


def low_root(m):
    """Та же нота внизу, в плотной зоне 85–150 Гц: удар звучит в тон мелодии."""
    f = hz(m)
    while f > 158: f /= 2
    while f < 80: f *= 2
    return round(f, 1)


# ---------------- мелодия, которую ведут удары ----------------
_NN = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def tune(txt, unit=1.0, up=0):
    """«A4 B4:2 -:.5 | …» → [(нота MIDI | None, доли)]; черта — только для глаза; unit — длина ноты по умолчанию; up — сдвиг."""
    o = []
    for w in txt.replace("|", " ").split():
        n, _, d = w.partition(":"); d = float(d) if d else unit
        if n == "-": o.append((None, d)); continue
        a = 1 if "#" in n else -1 if n[1:2] == "b" else 0; o.append((12 * (int(n[-1]) + 1) + _NN[n[0]] + a + up, d))
    return o


def harmony(notes, bar, key, minor=False, pickup=0.0):
    """Аккорд на каждый такт — тот, в который попадает больше всего нот мелодии: (бас, терция, квинта) от key (0 — до)."""
    T = [(0, 3, 7), (5, 8, 0), (7, 11, 2), (8, 0, 3), (3, 7, 10)] if minor else [(0, 4, 7), (5, 9, 0), (7, 11, 2), (9, 0, 4)]; tot = sum(d for _, d in notes); N = int(math.ceil((tot - pickup) / bar - 1e-6)); W = [[0.0] * len(T) for _ in range(max(1, N))]; b = -pickup
    for m, d in notes:
        if m is not None and b >= -1e-6:
            q = min(len(W) - 1, int(b / bar + 1e-6)); pc = (m - key) % 12
            for i, c in enumerate(T):
                if pc in c: W[q][i] += d * (1.25 if abs(b % bar) < 1e-6 else 1.0) * (1.15 if i == 0 else 1.0)
        b += d
    return [tuple((key + v) % 12 for v in T[int(np.argmax(w))]) for w in W]


def conduct(t, pw, prog, notes, bpm=(84, 108), rise=((.35, 2), (.6, 4), (.82, 7)), bar=4.0, pickup=0.0, t0=0.0, until=1e9):
    """Раздаёт ноты ударам. t, pw — время и сила ударов; prog(t) — заполнение 0..1. Нота ждёт удара; когда ударов много,
    держится ровный темп (берём удар, ближайший к доле). Возвращает [(номер удара, нота, сильная доля, длина с, номер такта)]."""
    out = []; i = 0; beat = -pickup; g = t0; key = 0; t = np.asarray(t); used = -1; loop = sum(d for _, d in notes); nb = int(round((loop - pickup) / bar))
    if not len(t): return out
    while True:
        m, d = notes[i]; first = abs(beat % bar) < 1e-6 or i == 0; p = prog(g)
        if first: key = max([k for q, k in rise if p >= q], default=0)
        step = d * 60 / (bpm[0] + (bpm[1] - bpm[0]) * p)
        if m is None: g += step
        else:
            lo = np.searchsorted(t, g - .12 * step); lo = max(lo, used + 1); hi = np.searchsorted(t, g + .22 * step)
            if hi > lo: c = np.arange(lo, hi); j = int(c[np.argmin(np.abs(t[c] - g) / (.2 * step + .01) - .5 * pw[c])])
            else: j = lo                                                                         # ударов нет — мелодия ждёт следующего
            if j >= len(t) or t[j] > until: return out
            out.append((j, m + key, abs(beat % bar) < 1e-6, step, int(max(0, beat) // bar) % max(1, nb))); used = j
            g = (g if abs(t[j] - g) < .22 * step + .012 else t[j]) + step                       # ровная сетка, а после паузы — от удара
        i += 1; beat += d
        if i == len(notes): i = 0; beat = -pickup if pickup else 0.0


# ---------------- стук, который звучит нотой, и сухой хлопок ----------------
def kw(s):
    """К-взвешивание BS.1770: сигнал так, как его громкость слышит ухо."""
    return lfilter([1.0, -2.0, 1.0], [1.0, -1.99004745483398, .99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, .73248077421585], s, axis=0), axis=0)


def unit(s):
    """Приводит звук к одной слышимой громкости (самые громкие 60 мс): тогда g = 1 у ноты и g = 1 у хлопка звучат одинаково громко."""
    q = np.r_[0, np.cumsum(kw(np.r_[s[:16800], np.zeros(N60)]) ** 2)]; return s * (.1 / math.sqrt(max(1e-12, (q[N60:] - q[:-N60]).max() / N60)))


def trim(s):
    """Звук начинается ровно с удара: всё, что до первого громкого отсчёта, срезано."""
    i = max(0, int(np.argmax(np.abs(s) > .12 * np.abs(s).max())) - 40); s = s[i:].copy(); n = min(40, len(s)); s[:n] *= np.linspace(0, 1, n); return s


def db(v): return 10 ** (v / 20)


# чем стучит шарик: живой удар материала стенки (вид, полутоны, дБ к ноте) — он приклеен к началу каждой ноты
HITS = dict(pizz=("cork", -2, -7), bamboo=("wood", -1, -3), steel=("tick", -9, -7), crystal=("cup", 0, -6), musicbox=("tick", 1, -6), bell=("marble", -3, -8), litho=("stone", -4, -3), xylo=("wood", 4, -3), harp=("bounce", 6, -7), clock=("marble", -7, -6),
            kalimba=("stone", -7, -6), softglass=("drop", 0, -6), porcelain=("cup", 3, -4), icebell=("ice", 0, -5), vibes=("marble", 0, -5), waterglass=("drop", -3, -4), ember=("cork", 0, -4), lovebox=("cork", -2, -8), jelly=("slime", 0, -6))


@lru_cache(6000)
def struck(inst, m, tau, j):
    """Стук о стенку на ноте m: удар материала (вариант j) + тон, который гаснет за tau секунд. Это один звук, а не «нота поверх стука»."""
    s = np.asarray(tone(inst, m), float); n = min(len(s), int(5.5 * tau * SR)); t = np.arange(n) / SR; s = unit(s[:n] * np.exp(-t / tau)); k = int(.2 * n); s[-k:] *= np.linspace(1, 0, k); kind, sm, d = HITS.get(inst, ("wood", 0, -5))
    a = foley()[kind]; h = trim(pitch(np.asarray(a[j % len(a)], float), sm + ((j * 5) % 7 - 3) * .5))[: int(.055 * SR)]; h = lowpass(h, 9000); h = h - lowpass(h, 180); c = min(len(h), 600); h[-c:] *= np.linspace(1, 0, c); h = unit(h) * db(d); o = np.zeros(max(n, len(h))); o[:n] = s; o[:len(h)] += h; return unit(o)


def blip(f0, up=2.1, ms=48, click=.3, seed=0):
    """Лопнул пузырёк: тон быстро взлетает вверх и обрывается, в самом начале — щелчок плёнки."""
    t = np.arange(int(ms * 3.2e-3 * SR)) / SR; f = f0 * up ** (1 - np.exp(-t / (ms * .5e-3))); ph = 2 * np.pi * np.cumsum(f) / SR; s = (np.sin(ph) + .2 * np.sin(2 * ph)) * np.exp(-t / (ms * .42e-3)) * np.clip(t / .0010, 0, 1); k = int(.2 * len(s)); s[-k:] *= np.linspace(1, 0, k)
    c = np.random.default_rng(seed).normal(0, 1, len(t)); c = c - lowpass(c, 2600); return s + click * lowpass(c, 9000) * np.exp(-t / .0014)


# хлопки: у каждой механики свой набор голосов; голос — слои (источник, дБ, задержка мс); источник: «запись:полутоны» или число — пузырёк с этой частоты (вверх, мс)
POPS = {
    "рот":      [[((360, 2.3, 62), 0, 0)], [((470, 2.2, 52), 0, 0)], [((300, 2.0, 72), 0, 0), ("pop:-3", -6, 0)], [("pop:-2", 0, 0), ((420, 1.9, 44), -5, 3)], [("slime:5", -3, 0), ((520, 2.0, 42), 0, 4)]],                       # капкан: сочное «пом-блоп»
    "клинок":   [[("pop:2", 0, 0), ("tick:4", -9, 0)], [("pop:0", 0, 0), ((640, 1.7, 34), -6, 2)], [("pop:4", 0, 0)], [((560, 1.9, 38), 0, 0), ("pop:1", -4, 0)], [("pop:-1", 0, 0), ("paper:7", -10, 0)]],                         # катана: сухой чёткий «чпок»
    "пупырка":  [[("pop:-5", 0, 0), ("tick:-2", -7, 4)], [("pop:-3", 0, 0), ("pop:1", -6, 22)], [("cork:2", 0, 0), ("pop:-6", -3, 0)], [("pop:-7", 0, 0), ((240, 2.0, 60), -4, 0)], [("pop:-4", 0, 0), ("tick:0", -6, 14), ("tick:3", -9, 27)]],   # пресс: пузырчатая плёнка
    "брызги":   [[("drop#0:0", 0, 0)], [("drop#4:-2", 0, 0)], [((820, 2.1, 36), 0, 0), ("ice#5:0", -10, 0)], [("drop#1:2", 0, 0), ((620, 2.4, 40), -4, 6)], [("drop#0:5", 0, 0), ((980, 1.8, 26), -5, 10)]],                             # блендер: капли
    "защёлка":  [[("tick#0:-2", 0, 0), ((980, 1.5, 24), -3, 5)], [("pop:7", 0, 0), ("tick#3:0", -5, 0)], [((1150, 1.4, 22), 0, 0), ("tick:2", -4, 0)], [("pop:5", 0, 0), ("tick#0:4", -4, 12)]],                                        # шестерня: щёлк-поп
    "чмок":     [[("sticky#1:-3", -5, 0), ((440, 2.1, 46), 0, 6)], [("pop:-1", 0, 0), ("sticky#2:0", -9, 0)], [((350, 2.4, 58), 0, 0), ("slime#1:0", -6, 0)], [("sticky#4:-2", -4, 0), ("pop:2", 0, 8)]],                                 # свадьба: липкий поцелуй
    "скол":     [[("stone#0:2", 0, 0), ("pop:3", -4, 3)], [("ice#5:-2", -2, 0), ((700, 1.6, 30), 0, 3)], [("stone#2:5", -2, 0), ("marble#1:4", -5, 5), ("pop:0", 0, 2)], [("ice#8:-4", 0, 0), ("stone#10:3", -5, 8)]],                       # жеода: треснул камень
    "пробка":   [[("cork:1", 0, 0)], [("cork:4", 0, 0), ((520, 2.0, 44), -5, 3)], [("cork:-1", 0, 0), ("pop:2", -5, 0)], [("cork:3", 0, 0), ("wood#0:5", -7, 0)]],                                                                      # треугольник: вылетела пробка
    "грань":    [[("cup#0:0", 0, 0), ((900, 1.6, 30), -4, 4)], [("pop:3", 0, 0), ("cup#0:-3", -5, 0)], [((700, 1.8, 36), 0, 0), ("cup#1:7", -5, 0)]],                                                                                   # многоугольник: встала новая сторона
    "люк":      [[("pop:-2", 0, 0), ((330, 2.5, 64), -3, 2)], [((280, 2.6, 70), 0, 0)], [("pop:1", 0, 0), ("drop#0:1", -5, 30)], [((390, 2.2, 56), 0, 0), ("pop:-4", -4, 0)]],                                                          # круг: выскочил в дырку
    "росток":   [[((760, 2.0, 36), 0, 0)], [("drop#0:2", 0, 0)], [((960, 1.8, 30), 0, 0), ("marble#1:0", -11, 0)], [("pop:6", 0, 0), ((640, 2.2, 40), -4, 4)]],                                                                          # ступени: родился новый
    "бутон":    [[((620, 2.2, 44, .12), 0, 0)], [((780, 2.0, 38, .10), 0, 0)], [("pop:3", 0, 0)], [((520, 2.3, 50, .12), 0, 0), ("paper:5", -12, 0)], [((690, 1.9, 42, .10), 0, 0), ("drop#0:4", -7, 16)]],                              # сад: раскрылся цветок
    "черепок":  [[("cup#0:3", 0, 0), ("tick:2", -7, 0)], [("tick#0:3", 0, 0), ((900, 1.5, 24), -5, 4)], [("cup#0:6", 0, 0), ("pop:5", -4, 2)], [("tick#3:5", 0, 0), ("cup#0:-2", -6, 6)]],                                                # дерево: осколок встал на место
    "наледь":   [[("ice#2:0", 0, 0), ("pop:2", -2, 2)], [("ice#8:-3", 0, 0), ((420, 1.9, 46), -2, 3)], [("ice#5:2", 0, 0), ("tick:0", -6, 0)], [("ice#9:-2", 0, 0), ("pop:4", -3, 4)], [("ice#12:0", 0, 0), ((520, 1.8, 40), -1, 4)]],         # лёд: треск и хлопок
    "зерно":    [[("marble#1:2", 0, 0)], [("marble#6:-3", 0, 0), ((500, 1.7, 34), -5, 2)], [("marble#11:0", 0, 0)], [("pop:5", 0, 0), ("marble#1:6", -6, 3)]],                                                                            # часы: стеклянная крупинка
}


@lru_cache(8)
def bank(name, takes=4):
    """Заготовки хлопков набора name для гущи: [голос × живая запись][полутон −14…+22] — те же звуки, что в Track.pop, приведены к одной громкости."""
    o = []
    for j, voice in enumerate(POPS[name]):
        for v in range(takes):
            row = []
            for sm in range(-14, 23):
                a = np.zeros(int(.20 * SR))
                for src, d, ms in voice:
                    if isinstance(src, tuple): f0, up, ln, *c = src; q = blip(f0 * 2 ** (sm / 12), up, ln, c[0] if c else .3, 13 * j + v)
                    else: k, _, u = src.partition(":"); k, _, n = k.partition("#"); w = foley()[k]; q = trim(pitch(np.asarray(w[int(n) if n else (5 * j + 3 * v) % len(w)], float), float(u) + sm + (v - 1.5) * .3))
                    i = int(ms * 1e-3 * SR); q = unit(q)[: len(a) - i] * db(d); a[i:i + len(q)] += q
                a = unit(lowpass(a, 11000)); n = np.where(np.abs(a) > 2e-3 * np.abs(a).max())[0]; row.append(a[: int(n[-1]) + 1].astype(np.float32))
            o.append(row)
    return o


class Track:
    """Собирает события, потом render() сводит. Главное правило (приказ пользователя, дважды): ФОНОВОЙ МУЗЫКИ НЕТ.
    Музыку выбивают шарики: knock() — удар о стенку и нота одним звуком, в момент удара; pop() — сухой хлопок впереди, без реверба;
    под каждый хлопок хвосты нот приседают. render() сам мерит, слышны ли хлопки и стуки (self.clear), сборка тихий микс не пропускает."""

    def __init__(self, sec, seed=7, room=1.9, wet=1.0, air=1.0):
        self.sec = sec; self.ev = []; self.rg = np.random.default_rng(seed); self.room, self.wetk, self.air = room, wet, air; self.breaths = []; self.lastv = {}; self.bus = []; self.count = {}; self.on = []; self.popt = []; self.free = 0; self.loop = False; self.crowds = []; self.made = 0

    # --- слои ---
    def pick(self, kind):
        """Живой звук вида kind: каждый раз другой вариант (не повторяется подряд). «kind#3» — именно третий."""
        kind, _, n = kind.partition("#"); a = foley()[kind]
        if n: return np.asarray(a[int(n)], float)
        j = int(self.rg.integers(len(a)))
        if len(a) > 1 and self.lastv.get(kind) == j: j = (j + 1) % len(a)
        self.lastv[kind] = j; return np.asarray(a[j], float)

    def put(self, t, s, g=1.0, x=0.0, wet=.2, prio=None, tag="?", keep=False, ref=.25):
        """g / ref = 1 — громкость обычной ноты: звуки приведены к одной слышимой громкости."""
        if g > 0 and len(s) > 8: self.ev.append((t, unit(np.asarray(s, float)), g / ref, float(np.clip(x, -1, 1)), wet, (g / ref) if prio is None else prio, tag, keep))

    def fol(self, t, kind, g=.3, x=0.0, semis=0.0, wet=.16, spread=1.0, bright=1.0, tag=None, keep=False):
        """Живой звук события (не хлопок и не стук-нота): случайный питч ±25 центов, срез верха ±10 %."""
        r = self.rg; s = pitch(self.pick(kind), semis + r.uniform(-.25, .25) * spread); self.put(t, lowpass(s, 11000 * bright * r.uniform(.9, 1.1)), g * r.uniform(.88, 1.1), x, wet, tag=tag or kind.partition("#")[0], keep=keep)

    def low(self, t, m, g=.4, x=0.0, ms=70): self.put(t, body(low_root(m), ms), g, x * .4, .04, prio=1.4 * g, tag="тело", ref=.9)

    def note(self, t, inst, m, g=.5, x=0.0, wet=.42, cutoff=None, dur=1.0, cents=7, tag="нота"):
        """Нота НЕ от удара шарика: только для заставок, встречи пары и титров. В игре звучит knock()."""
        r = self.rg; s = pitch(tone(inst, m, 1.0, dur), r.uniform(-cents, cents) / 100); self.free += 1; self.put(t, lowpass(s, (cutoff or 7500) * r.uniform(.9, 1.1)), g * r.uniform(.92, 1.06), x, wet, prio=g * 4, tag=tag, ref=.5)

    def knock(self, t, inst, m, g=1.0, x=0.0, tau=.35, wet=.30, tag="стук", keep=True):
        """Шарик ударился о стенку — и стенка прозвучала нотой m. Каждый удар берёт другой вариант стука."""
        j = int(self.rg.integers(0, 24)); j = (j + 1) % 24 if j == self.lastv.get("j") else j; self.lastv["j"] = j; tau = round(max(.05, tau) * 50) / 50
        self.ev.append((t, struck(inst, int(m), tau, j), g * self.rg.uniform(.93, 1.07), float(np.clip(x, -1, 1)), wet, 3 * g, tag, keep)); tag == "стук" and self.on.append(t)

    def pop(self, t, name, g=1.0, x=0.0, semis=0.0, tag="хлопок"):
        """Шарик лопнул: сухой хлопок впереди микса. Голоса набора чередуются и не повторяются подряд."""
        a = POPS[name]; r = self.rg; j = int(r.integers(len(a))); j = (j + 1) % len(a) if j == self.lastv.get("п" + name) else j; self.lastv["п" + name] = j; o = np.zeros(int(.30 * SR)); sm = semis + r.uniform(-.3, .3)
        for src, d, ms in a[j]:
            if isinstance(src, tuple): f0, up, ln, *c = src; s = blip(f0 * 2 ** (sm / 12), up, ln, c[0] if c else .3, int(r.integers(99)))
            else: k, _, v = src.partition(":"); s = trim(pitch(self.pick(k), float(v) + sm))
            i = int(ms * 1e-3 * SR); s = unit(s)[: len(o) - i] * db(d); o[i:i + len(s)] += s
        n = np.where(np.abs(o) > 1e-4)[0]; o = o[: int(n[-1]) + 1] if len(n) else o; self.ev.append((t, unit(lowpass(o, 12000)), g * r.uniform(.94, 1.06), float(np.clip(x, -1, 1)), .05, 4 * g, tag, True)); self.popt.append(t)

    RARE = 2                                                                    # столько делений в окне ±0.1 с ещё слышно каждое целиком

    def crowd(self, t, x, name, semis, g=1.0, amp=None, pair=0.0, dark=0.0, spread=3.2, mel=(0, 3, -2, 5, 1, -4, 4, 2)):
        """Каждому делению — свой хлопок, ни одно не пропущено. t, x — когда и где лопнул каждый шарик, semis — его высота, amp — во сколько раз громче.
        Редкие деления звучат целиком (pop) и ведут рисунок mel; pair — через сколько секунд отзывается вторая половинка. В гуще (больше RARE за 0.2 с) хлопок
        короче (160 → 14 мс) и тише, зато разброс громкости шире: из каши всё время выскакивают отдельные «поп». dark — срез верха, Гц (хруст внутри закрытой пасти)."""
        t = np.asarray(t, float); o = np.argsort(t, kind="stable"); full = lambda v: np.broadcast_to(np.asarray(v, float), t.shape)[o]; x, semis, amp = full(x), full(semis), full(1.0 if amp is None else amp) * g; t = t[o]; c = np.searchsorted(t, t + .1) - np.searchsorted(t, t - .1); r = self.rg; m = 0
        for i in np.where(c <= self.RARE)[0]:
            s = float(semis[i]) + mel[m % len(mel)]; m += 1; self.pop(float(t[i]), name, float(amp[i]), float(x[i]), s)
            if pair and (i + 1 == len(t) or t[i + 1] - t[i] > 2 * pair): self.pop(float(t[i]) + pair, name, .86 * float(amp[i]), float(x[i]) + .15, s + 4)
        k = np.where(c > self.RARE)[0]; self.made += len(t)
        if len(k): self.crowds.append(dict(t=t[k], x=x[k], name=name, sm=semis[k] + r.normal(0, spread, len(k)), g=amp[k], rho=c[k] / .2, dark=dark))
        self.popt.sort(); return len(t)

    def _crowd(self, N):
        """Сумма всех хлопков гущи: (стерео, густота по времени). Каждый — со своим голосом, записью, высотой, стороной и громкостью."""
        o = np.zeros((N, 2)); r = np.random.default_rng(23); a = np.sort(np.concatenate([c["t"] for c in self.crowds]))
        for c in self.crowds:
            B = bank(c["name"]); lg = np.log10(np.maximum(c["rho"], 10)); sg = np.interp(lg, (1, 2.5), (1.0, 6.0)); dbs = -2.0 - 7.5 * (lg - 1) - .115 * sg ** 2 + r.normal(0, 1, len(lg)) * sg; ln = np.exp(np.interp(lg, (1.1, 2.5), (math.log(.16), math.log(.014)))); j = r.integers(0, len(B), len(lg)); j = np.where(np.r_[False, j[1:] == j[:-1]], (j + 1) % len(B), j)
            for t, x, sm, g, d, l, q in zip(c["t"], c["x"], c["sm"], c["g"], dbs, ln, j):
                s = B[q][int(np.clip(round(sm), -14, 22)) + 14]; n = min(len(s), int(l * SR)); s = s[:n] * (g * 10 ** (min(d, .5) / 20))
                if n < len(B[q][int(np.clip(round(sm), -14, 22)) + 14]): f = n // 2; s[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
                if c["dark"]: s = lowpass(lowpass(s, c["dark"]), c["dark"])
                i = int(round((t - LEAD) * SR))
                if i < 0 or i + n + 50 >= N: continue
                p = .75 * min(1.0, abs(x)); fs = s if p < .04 else s * (1 - .75 * p) + lowpass(s, 4000) * .75 * p; w = int((.35 + .30 * p) * p ** .25 * 1e-3 * SR) if p > .02 else 0; e, f = (0, 1) if x < 0 else (1, 0); o[i:i + n, e] += s * math.sqrt((1 + p) / 2); o[i + w:i + w + n, f] += fs * math.sqrt((1 - p) / 2)
        rho = lambda u: (np.searchsorted(a, u + .06) - np.searchsorted(a, u - .06)) / .12; dip = np.zeros(N); on = np.array(sorted(self.on)); D = 8.0 * np.clip((np.log10(np.maximum(rho(on), 1)) - 1.2) / .7, 0, 1) if len(on) else []      # на каждой ноте каша приседает на 8 дБ и за 0.1 с возвращается
        m = np.arange(int(.17 * SR)) / SR; e = np.where(m < .062, np.minimum(1, m / .005), np.maximum(0, 1 - (m - .062) / .10)) ** .8
        for u, v in zip(on, D):
            i = max(0, int((u - LEAD - .005) * SR)); j = min(N, i + len(e))
            if v > 0 and j > i: dip[i:j] = np.maximum(dip[i:j], v * e[: j - i])
        return o * db(-dip)[:, None], rho

    def breath(self, tb, d=.14): self.breaths.append((tb, d))

    def swarm(self, t, rate, bed="beads", g=.12, semis=0.0, x=None):
        """«Пересыпание» бусин — только короткие лавины (взрыв, люк). Под игру не кладём: это и есть фоновый шум."""
        r = self.rg; b = foley()["bed_" + bed]; N = int((self.sec + 1) * SR); o = np.zeros((N, 2)); tt = float(t[0]); n = 0
        while tt < t[-1]:
            q = float(np.interp(tt, t, rate)); dens = min(70.0, q * .35)
            if dens < 2.0: tt += .05; continue
            tt += r.exponential(1 / dens); L = int(r.uniform(.04, .11) * SR); i0 = int(r.integers(len(b) - L)); s = b[i0:i0 + L] * np.hanning(L); s = pitch(s, semis + r.uniform(-5, 4)); s = lowpass(lowpass(s, 5200), 6000)
            i = int(tt * SR)
            if i + len(s) >= N: break
            px = r.uniform(-.7, .7) if x is None else np.clip(x + r.normal(0, .25), -.7, .7); a = g * min(1.0, (q / 60) ** .5) * r.uniform(.5, 1.1); o[i:i + len(s), 0] += s * a * math.sqrt((1 - px) / 2); o[i:i + len(s), 1] += s * a * math.sqrt((1 + px) / 2); n += 1
        e = np.convolve((o ** 2).sum(1), np.ones(19200) / 19200, "same").max(); self.bus.append(o * (g / .20) * db(-13) * .1 / math.sqrt(e + 1e-12)); self.count["зёрна"] = self.count.get("зёрна", 0) + n

    @staticmethod
    def _band(q, mix, duck):
        """Слышна ли нота сквозь остальное: её самый сильный тон против всего, что звучит в той же полосе слуха (ERB) первые 80 мс, дБ."""
        _, i, s = q; n = 3840; w = np.r_[np.ones(n // 2), np.cos(np.linspace(0, np.pi / 2, n // 2)) ** 2]; f = np.fft.rfftfreq(n, 1 / SR); S = np.abs(np.fft.rfft(np.r_[s, np.zeros(n - len(s))] * w)) ** 2; ok = (f > 140) & (f < 4500); c = f[ok][np.argmax(S[ok])]; b = np.abs(f - c) <= max(13.0, 12.35 * (4.37 * c / 1000 + 1)); m = mix[i:i + n]
        if len(m) < n: return 99.0
        me = S[b].sum() * float(duck[min(len(duck) - 1, i + 480), 0]) ** 2; al = (np.abs(np.fft.rfft(m * w[:, None], axis=0)) ** 2)[b].sum(); return 10 * math.log10(max(1e-9, me / max(al - me, 1e-3 * me)))

    # --- сведение ---
    def _voices(self):
        """Не больше VOICES звуков сразу: лишний тихий не берём, старый тихий мягко гасим."""
        ev = sorted(self.ev, key=lambda e: e[0]); act = []; out = []
        for e in ev:
            t, s, g, x, w, pr, tag, keep = e; act = [a for a in act if a[1] > t]; dur = len(s) / SR
            q = np.abs(s[::96]); k = np.where(q > .25 * q.max())[0]; life = (k[-1] * 96 / SR) if len(k) else dur                        # «занимает голос», пока громче −12 дБ: тихие хвосты не в счёт
            if len(act) >= VOICES:
                j = min(range(len(act)), key=lambda i: act[i][2] * (.35 + .65 * (act[i][1] - t) / max(.05, act[i][3]))); weak = act[j]
                if weak[2] > pr and not keep: continue
                out[weak[0]][8] = t; act.pop(j)
            out.append([t, s, g, x, w, pr, tag, keep, None]); act.append((len(out) - 1, t + life, pr, life))
        return out

    AIM = {"стуки": 0.0, "призвуки": 0.0, "хлопки": 0.0, "события": -3.0, "тело": 0.0, "ноты": -1.0, "реверб": -18.0}      # дБ к «обычной громкости»; реверб — к сумме

    def render(self, aim=None, span=None):
        """Сводит слои, приседает хвосты нот под хлопки, мерит слышимость каждого хлопка и стука, потом «вдох» и мастер."""
        N = int((self.sec + 1.2) * SR); G = {}; A = dict(self.AIM, **(aim or {})); cut = slice(int(span[0] * SR), int(span[1] * SR)) if span else slice(0, N); own = []; heard = []
        kt = np.sort(np.array([v[0] for v in self.ev if v[6] == "стук"] or [1e9]))
        for t, s, g, x, w, pr, tag, keep, stop in self._voices():
            if tag == "стук":                                                   # стенку ударили снова — прошлый звон глушится, новый удар чистый
                q = int(np.searchsorted(kt, t + .035))
                if q < len(kt) and int((kt[q] - t) * SR) < len(s): c = int((kt[q] - t) * SR); s = s.copy(); s[c:] *= .16 + .84 * np.exp(-np.arange(len(s) - c) / (.012 * SR))
            i = int(round((t - LEAD) * SR)); grp = TONAL.get(tag, "события"); g = g * db(A.get(grp, 0.0))
            if i < 0: s = s[-i:]; i = 0
            if stop is not None:
                n = int((stop - t) * SR) + 480
                if n < len(s): s = s[:n].copy(); s[-min(n, 480):] *= np.linspace(1, 0, min(n, 480))
            s = s[:N - i - 40]
            if len(s) < 8: continue
            self.count[tag] = self.count.get(tag, 0) + 1; dry, wet = G.setdefault(grp, (np.zeros((N, 2)), np.zeros((N, 2))))
            if grp == "стуки": heard.append((t, i, s[:3840] * g))
            if grp in ("хлопки", "стуки"): own.append((t, i, grp, float((kw(np.r_[s[:N60], np.zeros(max(0, N60 - len(s)))]) ** 2).sum()) * g * g))
            px = .7 * x; near, far = math.sqrt((1 + abs(px)) / 2), math.sqrt((1 - abs(px)) / 2); dl = int((.35 + .30 * abs(x)) * abs(x) ** .25 * 1e-3 * SR) if abs(x) > .02 else 0
            fs = s if abs(x) < .05 else s * (1 - .75 * abs(x)) + lowpass(s, 4000) * .75 * abs(x)                                              # тень головы: дальнее ухо глуше выше 4 кГц
            a, b = (0, 1) if x < 0 else (1, 0); dry[i:i + len(s), a] += s * g * near; dry[i + dl:i + dl + len(s), b] += fs * g * far
            if w > 0: ww = w * self.wetk; wet[i:i + len(s), a] += s * g * ww * near; wet[i:i + len(s), b] += s * g * ww * far
        rho = None
        if self.crowds: o, rho = self._crowd(N); o = o * db(A.get("хлопки", 0.0)); G["гуща"] = (o, o * .04)
        if self.bus: o = sum(q[:N] if len(q) >= N else np.r_[q, np.zeros((N - len(q), 2))] for q in self.bus); G["зёрна"] = (o, o * .2 * self.wetk)
        duck = np.zeros(N)                                                      # под хлопок хвосты нот приседают на 7 дБ и мягко возвращаются
        for t in self.popt:
            i = max(0, int((t - LEAD - .004) * SR)); m = np.arange(int(.17 * SR)) / SR; e = np.where(m < .055, np.minimum(1, m / .003), np.maximum(0, 1 - (m - .055) / .115)); j = min(N, i + len(e)); duck[i:j] = np.maximum(duck[i:j], e[: j - i])
        duck = db(-7.0 * duck)[:, None]; dry = np.zeros((N, 2)); wet = np.zeros((N, 2))
        for k, (d, w) in G.items(): q = duck if k in ("стуки", "призвуки", "ноты", "зёрна") else 1.0; dry += d * q; wet += w * q
        self.groups = G; self.duck = duck
        r = np.random.default_rng(5); L = int(self.room * 1.25 * SR); t = np.arange(L) / SR; ir = r.normal(0, 1, (L, 2)) * (np.exp(-t / (self.room * .20)) * np.clip(t / .012, 0, 1))[:, None]
        sos = butter(2, [260, 5200 * self.air], "band", fs=SR, output="sos"); ir = np.c_[sosfilt(sos, ir[:, 0]), sosfilt(sos, ir[:, 1])]
        wv = np.c_[fftconvolve(wet[:, 0], ir[:, 0])[:N], fftconvolve(wet[:, 1], ir[:, 1])[:N]]; wv *= db(loudness(dry[cut]) + A["реверб"] - loudness(wv[cut])); wv = wv * duck
        en = lambda v: np.r_[0, np.cumsum((kw(v) ** 2).sum(1))]; Z = np.zeros((N, 2)); st = lambda q: G[q][0] if q in G else Z; W_ = lambda P, i: P[min(N, i + N60)] - P[i]                     # слышен ли каждый звук: его первые 60 мс против ВСЕГО остального
        pops = st("хлопки") + st("гуща"); Pp = en(pops); Po = en(dry + wv - pops - st("тело")); Pk = en(dry + wv - st("тело")); K_ = [(i, e * float(duck[min(N - 1, i + 480), 0]) ** 2) for t, i, g_, e in own if g_ == "стуки"]; ki, ke = np.array([q[0] for q in K_] or [0]), np.array([q[1] for q in K_] or [0.0]); self.events = []; self.clear = {}
        for t, i, g_, e in own:                                                 # хлопок — против стуков, нот, реверба и прочего; стук — против хлопков и хвостов прошлых нот («тело» — часть самого удара)
            if g_ == "хлопки": c = W_(Pp, i) / max(W_(Po, i), 1e-9)
            else: me = ke[np.abs(ki - i) < .06 * SR].sum(); c = me / max(W_(Pk, i) - me, 1e-9)
            self.events.append((t, g_, 10 * math.log10(max(c, 1e-9))))
        for g_ in ("хлопки", "стуки"):
            v = np.array([c for t, q, c in self.events if q == g_ and (span is None or span[0] <= t <= span[1])])
            if len(v): self.clear[g_] = dict(n=len(v), med=round(float(np.median(v)), 1), ok=round(float(np.mean(v >= 3)), 2))
        if self.crowds:                                                         # гуща: хлопки все вместе против всего остального; ноты — каждая в своей полосе частот (так их и слышит ухо сквозь кашу)
            a, b = span or (0, self.sec); w = np.sort(np.concatenate([c["t"] for c in self.crowds])); w = w[(w >= a) & (w <= b)]; i = ((w[:: max(1, len(w) // 1500)] - LEAD) * SR).astype(int); v = np.array([10 * math.log10(max(1e-9, W_(Pp, q) / max(W_(Po, q), 1e-9))) for q in i]); len(v) and self.clear.update({"гуща": dict(n=len(w), med=round(float(np.median(v)), 1), ok=round(float(np.mean(v >= 0)), 2), top=int(rho(w).max()))})
            v = [self._band(q, dry + wv - st("тело"), duck) for q in heard if a <= q[0] <= b]; len(v) and self.clear.update({"стуки": dict(n=len(v), med=round(float(np.median(v)), 1), ok=round(float(np.mean(np.array(v) >= 3)), 2))}); self.band = [(round(q[0], 2), round(z, 1)) for q, z in zip([q for q in heard if a <= q[0] <= b], v)]
        for tb, d in self.breaths:                                          # «вдох»: реверб и верха гаснут, потом удар
            i0, i1 = int((tb - LEAD - d) * SR), int((tb - LEAD) * SR)
            if i0 < 0 or i1 >= N: continue
            k = np.ones(N); n = i1 - i0; k[i0:i1] = np.linspace(1, .28, n); rel = min(N - i1, int(.03 * SR)); k[i1:i1 + rel] = np.linspace(.28, 1, rel); wv *= k[:, None]
            h = 1 - (1 - k) * .9; lo = np.c_[lowpass(dry[:, 0], 1800), lowpass(dry[:, 1], 1800)]; dry = lo + (dry - lo) * h[:, None]; dry *= (1 - (1 - k) * .55)[:, None]
        o = dry + wv
        if self.loop:                                                           # Shorts крутится по кругу: всё, что ещё звенит за концом, дозвучивает в начале — стыка не слышно
            n = int(self.sec * SR); m = N - n; o[:m] += o[n:]; f = np.linspace(0, 1, 192)[:, None]; o[:192] *= f; o[n - 192:n] *= f[::-1]
        return master(o, self.sec)


def _peq(x, f, gain, q):
    """Параметрический эквалайзер (RBJ)."""
    A = 10 ** (gain / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)


def loudness(o):
    """Громкость по BS.1770 (LUFS) с гейтом."""
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, .73248077421585]; b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, .99007225036621]
    y = lfilter(b2, a2, lfilter(b1, a1, o, axis=0), axis=0) ** 2; n = int(.4 * SR); h = n // 4; c = np.r_[np.zeros((1, 2)), np.cumsum(y, 0)]; st = np.arange(0, max(1, len(o) - n), h); P = ((c[np.minimum(st + n, len(o))] - c[st]) / n).sum(1)
    L = -.691 + 10 * np.log10(P + 1e-12); g = P[L > -70]
    if not len(g): return -70.0
    rel = -.691 + 10 * np.log10(g.mean()) - 10; g = P[(L > -70) & (L > rel)]; return float(-.691 + 10 * np.log10(g.mean()))


def true_peak(o): return float(max(np.abs(resample_poly(o[:, c], 4, 1)).max() for c in (0, 1)))


def master(o, sec, target=-15.0, ceil=-1.0):
    """Срез ниже 65 Гц, −3 дБ на 3.5 кГц, мягкое сглаживание громких мест, −15 LUFS, истинный пик −1 дБ."""
    n = int(sec * SR); o = o[:n]; sos = butter(2, 65, "high", fs=SR, output="sos"); o = np.c_[sosfilt(sos, o[:, 0]), sosfilt(sos, o[:, 1])]; o = _peq(o, 3500, -3.0, .9)
    o = o * 10 ** ((target - loudness(o)) / 20)
    for _ in range(3):
        e = np.sqrt(lfilter([1 / 2400], [1, -(1 - 1 / 2400)], (o ** 2).max(1)))                                     # сглаженный уровень ~50 мс
        db = 20 * np.log10(e + 1e-6); over = np.maximum(0, db + 13.0) * .5; k = 10 ** (-lfilter([1 / 1200], [1, -(1 - 1 / 1200)], over) / 20); o = o * k[:, None]
        c = 10 ** (ceil / 20) * .985; up = np.maximum(np.abs(resample_poly(o[:, 0], 4, 1)), np.abs(resample_poly(o[:, 1], 4, 1))); pk = up[:len(o) * 4].reshape(-1, 4).max(1) if len(up) >= len(o) * 4 else np.abs(o).max(1)
        need = np.minimum(1.0, c / np.maximum(pk, 1e-9)); w = 240
        if need.min() < 1:
            from scipy.ndimage import minimum_filter1d, uniform_filter1d
            o = o * np.minimum(uniform_filter1d(minimum_filter1d(need, 2 * w + 1), w), need)[:, None]
        d = target - loudness(o)
        if abs(d) < .15: break
        o = o * 10 ** (d / 20)
    tp = true_peak(o); c = 10 ** (ceil / 20); return o * (c / tp) if tp > c else o


def report(o, name=""):
    """Замер (я не слышу — проверяю числами): громкость, пик, доля резкой зоны 3–4.5 кГц, баланс, самые длинные тихие места."""
    m = o.mean(1); S = np.abs(np.fft.rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR); tot = S.sum() + 1e-12; band = lambda a, b: S[(f >= a) & (f < b)].sum() / tot
    e = np.sqrt(np.convolve(m * m, np.ones(960) / 960, "same"))[::480]; db = 20 * np.log10(e + 1e-7); q = db < -58; best = run = 0
    for v in q: run = run + 1 if v else 0; best = max(best, run)
    return dict(name=name, lufs=round(loudness(o), 1), tp=round(20 * math.log10(true_peak(o) + 1e-9), 1), low=round(band(0, 65), 3), body=round(band(65, 160), 2), mid=round(band(160, 3000), 2), harsh=round(band(3000, 4500), 3), air=round(band(4500, 20000), 3),
                lr=round(float(np.sqrt((o[:, 0] ** 2).mean() / ((o[:, 1] ** 2).mean() + 1e-12))), 2), silence=round(best * .01, 2))


def save(path, o):
    from scipy.io import wavfile
    wavfile.write(path, SR, np.round(np.clip(o, -1, 1) * 32767).astype(np.int16))
