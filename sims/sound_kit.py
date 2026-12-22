"""Звуковой движок s2d02 (вместо подложек audio9d): звук рождается только из событий механики — ударов, делений, лопнувших шаров.

Правила (список приёмов от пользователя + его же «без фонового шума, спокойно, тихо, до мурашек»):
  • мелодия вместо случайных «тыньк»: удар запускает следующую ноту узнаваемого мотива (conduct), остальные удары — мягкие, без ноты;
  • анти-«пулемёт»: у каждого удара свой питч ±15–25 центов, своя атака 0–4 мс, свой срез верха ±10 %;
  • чем полнее круг, тем выше тональность (ступенями по фразам) и живее темп;
  • «вдох»: за 0.14 с до взрыва гаснут реверб и верха, потом удар и лавина;
  • два слоя: живой транзиент (foley, 25–40 %) + тёплое тело 85–140 Гц в тон мелодии;
  • рой: не больше 16 голосов сразу, при лавине — мягкое гранулярное «пересыпание бусин», а не сотни щелчков;
  • частоты: срез ниже 65 Гц, −3 дБ на 3.5 кГц; 9D мягкий: панорама ±70 %, задержка 0.35–0.65 мс, дальнее ухо глуше выше 4 кГц;
  • звук на 12 мс раньше кадра; тишины нет — хвост реверба; −15 LUFS, пик −1 dBTP.
Все мелодии — народные или классика без авторских прав; живые звуки — CC0 (foley/CREDITS.md)."""
import math
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, resample_poly, sosfilt
import sound_packs as SP

SR = 48000; LEAD = 0.012; VOICES = 16
TONAL = {"нота": "мелодия", "аккорд": "аккорды", "перелив": "аккорды", "арпеджио": "аккорды", "рост": "аккорды", "прыжок": "аккорды", "тело": "тело"}
_F = {}


def foley():
    if not _F:
        z = np.load(Path(__file__).parent / "foley" / "foley.npz")
        for k in z.files: a, b = k.rsplit("_", 1); _F.setdefault(a, []).append(z[k].astype(np.float32) / 32000) if a != "bed" else _F.setdefault("bed_" + b, z[k].astype(np.float32) / 30000)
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


NEW = {   # инструменты №11–17: у каждого свой материал, а нота — та же, что в мелодии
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


class Track:
    """Собирает события, потом render() сводит: голоса, 9D, реверб, «вдох», мастер."""

    def __init__(self, sec, seed=7, room=1.9, wet=1.0, air=1.0):
        self.sec = sec; self.ev = []; self.rg = np.random.default_rng(seed); self.room, self.wetk, self.air = room, wet, air; self.breaths = []; self.lastv = {}; self.bus = []; self.count = {}

    # --- слои ---
    def pick(self, kind):
        """Живой звук вида kind: каждый раз другой вариант (не повторяется подряд)."""
        a = foley()[kind]; j = int(self.rg.integers(len(a)))
        if len(a) > 1 and self.lastv.get(kind) == j: j = (j + 1) % len(a)
        self.lastv[kind] = j; return a[j]

    def put(self, t, s, g=1.0, x=0.0, wet=.2, prio=None, tag="?", keep=False):
        if g > 0: self.ev.append((t, s, g, float(np.clip(x, -1, 1)), wet, g if prio is None else prio, tag, keep))

    def fol(self, t, kind, g=.3, x=0.0, semis=0.0, wet=.22, spread=1.0, bright=1.0, tag=None, keep=False):
        """Живой транзиент: случайный питч ±25 центов (spread — шире), срез верха ±10 %, атака ±."""
        r = self.rg; s = pitch(self.pick(kind), semis + r.uniform(-.25, .25) * spread); s = lowpass(s, 11000 * bright * r.uniform(.9, 1.1)); a = int(r.uniform(0, .004) * SR)
        if a > 8: s = s.copy(); s[:a] *= np.linspace(.35, 1, a)
        self.put(t, s, g * r.uniform(.86, 1.1), x, wet, tag=tag or kind, keep=keep)

    def low(self, t, m, g=.4, x=0.0, ms=70): self.put(t, body(low_root(m), ms), g, x * .4, .06, prio=g * 1.4, tag="тело")

    def note(self, t, inst, m, g=.5, x=0.0, wet=.42, cutoff=None, dur=1.0, cents=7, tag="нота"):
        r = self.rg; s = pitch(tone(inst, m, 1.0, dur), r.uniform(-cents, cents) / 100); s = lowpass(s, (cutoff or 7500) * r.uniform(.9, 1.1)); self.put(t, s, g * r.uniform(.92, 1.06), x, wet, prio=g * 2.2, tag=tag)

    def breath(self, tb, d=.14): self.breaths.append((tb, d))

    def swarm(self, t, rate, bed="beads", g=.12, semis=0.0, x=None):
        """Гранулярное «пересыпание»: t — сетка времени, rate — ударов в секунду. Зёрна 40–110 мс, мягкие, без щелчков."""
        r = self.rg; b = foley()["bed_" + bed]; N = int((self.sec + 1) * SR); o = np.zeros((N, 2)); tt = float(t[0]); n = 0
        while tt < t[-1]:
            q = float(np.interp(tt, t, rate)); dens = min(70.0, q * .35)
            if dens < 2.0: tt += .05; continue
            tt += r.exponential(1 / dens); L = int(r.uniform(.04, .11) * SR); i0 = int(r.integers(len(b) - L)); s = b[i0:i0 + L] * np.hanning(L); s = pitch(s, semis + r.uniform(-5, 4)); s = lowpass(lowpass(s, 5200), 6000)
            i = int(tt * SR)
            if i + len(s) >= N: break
            px = r.uniform(-.7, .7) if x is None else np.clip(x + r.normal(0, .25), -.7, .7); a = g * min(1.0, (q / 60) ** .5) * r.uniform(.5, 1.1); o[i:i + len(s), 0] += s * a * math.sqrt((1 - px) / 2); o[i:i + len(s), 1] += s * a * math.sqrt((1 + px) / 2); n += 1
        self.bus.append(o); self.count["зёрна"] = self.count.get("зёрна", 0) + n

    CRISP = .016                                                               # доля энергии выше 4.5 кГц: в одобренных «золотом дереве» и «саду тени» 0.4–3.6 %

    def _crisp(self, d, mix, cut):
        """Прибавка верха живым ударам (хруст, щелчок, капля вблизи — от них и мурашки), сколько нужно до CRISP, но не больше +11 дБ."""
        h = np.c_[d[:, 0] - lowpass(d[:, 0], 4800), d[:, 1] - lowpass(d[:, 1], 4800)]; F = lambda x: np.abs(np.fft.rfft(x[cut].mean(1))) ** 2; f = np.fft.rfftfreq(len(mix[cut]), 1 / SR); hi = f > 4500; tot = F(mix).sum() + 1e-12
        for g in (0, .4, .8, 1.2, 1.7, 2.3, 3.0):
            if F(mix + h * g)[hi].sum() / tot >= self.CRISP: break
        self.crisp = g; return h * g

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
        self.maxv = max((sum(1 for o in out[max(0, i - 60):i + 1] if o[0] + .02 > out[i][0] - 1e-9) for i in range(0, len(out), 7)), default=0); return out

    AIM = {"живые": -6.5, "тело": -6.0, "аккорды": -8.0, "зёрна": -12.0, "реверб": -9.0}      # громкость слоёв относительно мелодии, дБ

    def render(self, aim=None, span=None):
        """Сводит слои к целевому балансу (замер на участке span — обычно от старта игры до взрыва), потом «вдох» и мастер."""
        N = int((self.sec + 1.2) * SR); G = {}; A = dict(self.AIM, **(aim or {})); cut = slice(int(span[0] * SR), int(span[1] * SR)) if span else slice(0, N)
        for t, s, g, x, w, pr, tag, keep, stop in self._voices():
            i = int(round((t - LEAD) * SR))
            if i < 0: s = s[-i:]; i = 0
            if stop is not None:
                n = int((stop - t) * SR) + 480
                if n < len(s): s = s[:n].copy(); s[-min(n, 480):] *= np.linspace(1, 0, min(n, 480))
            s = s[:N - i - 40]
            if len(s) < 8: continue
            self.count[tag] = self.count.get(tag, 0) + 1; grp = TONAL.get(tag, "живые"); dry, wet = G.setdefault(grp, (np.zeros((N, 2)), np.zeros((N, 2))))
            px = .7 * x; near, far = math.sqrt((1 + abs(px)) / 2), math.sqrt((1 - abs(px)) / 2); dl = int((.35 + .30 * abs(x)) * abs(x) ** .25 * 1e-3 * SR) if abs(x) > .02 else 0
            fs = s if abs(x) < .05 else s * (1 - .75 * abs(x)) + lowpass(s, 4000) * .75 * abs(x)                                              # тень головы: дальнее ухо глуше выше 4 кГц
            a, b = (0, 1) if x < 0 else (1, 0); dry[i:i + len(s), a] += s * g * near; dry[i + dl:i + dl + len(s), b] += fs * g * far
            if w > 0: ww = w * self.wetk; wet[i:i + len(s), a] += s * g * ww * near; wet[i:i + len(s), b] += s * g * ww * far
        if self.bus: o = sum(q[:N] if len(q) >= N else np.r_[q, np.zeros((N - len(q), 2))] for q in self.bus); G["зёрна"] = (o, o * .35 * self.wetk)
        ref = loudness(G["мелодия"][0][cut]) if "мелодия" in G else -20.0; dry = np.zeros((N, 2)); wet = np.zeros((N, 2)); self.lv = {}
        for k, (d, w) in G.items():
            lv = loudness(d[cut]) if k != "мелодия" else ref; q = 1.0 if k == "мелодия" or lv < -69 else 10 ** ((ref + A.get(k, -8.0) - lv) / 20); q = min(q, 8.0); dry += d * q; wet += w * q; self.lv[k] = (round(lv - ref, 1), round(20 * math.log10(q), 1))
        self.groups = G
        if "живые" in G: dry += self._crisp(G["живые"][0] * 10 ** (self.lv["живые"][1] / 20), dry, cut)
        r = np.random.default_rng(5); L = int(self.room * 1.25 * SR); t = np.arange(L) / SR; ir = r.normal(0, 1, (L, 2)) * (np.exp(-t / (self.room * .20)) * np.clip(t / .012, 0, 1))[:, None]
        sos = butter(2, [260, 5200 * self.air], "band", fs=SR, output="sos"); ir = np.c_[sosfilt(sos, ir[:, 0]), sosfilt(sos, ir[:, 1])]
        wv = np.c_[fftconvolve(wet[:, 0], ir[:, 0])[:N], fftconvolve(wet[:, 1], ir[:, 1])[:N]]; lv = loudness(wv[cut]); wv *= 10 ** ((ref + A["реверб"] - lv) / 20)
        for tb, d in self.breaths:                                          # «вдох»: реверб и верха гаснут, потом удар
            i0, i1 = int((tb - LEAD - d) * SR), int((tb - LEAD) * SR)
            if i0 < 0 or i1 >= N: continue
            k = np.ones(N); n = i1 - i0; k[i0:i1] = np.linspace(1, .28, n); rel = min(N - i1, int(.03 * SR)); k[i1:i1 + rel] = np.linspace(.28, 1, rel); wv *= k[:, None]
            h = 1 - (1 - k) * .9; lo = np.c_[lowpass(dry[:, 0], 1800), lowpass(dry[:, 1], 1800)]; dry = lo + (dry - lo) * h[:, None]; dry *= (1 - (1 - k) * .55)[:, None]
        return master(dry + wv, self.sec)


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
