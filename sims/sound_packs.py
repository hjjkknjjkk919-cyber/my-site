"""Звуковые пакеты s2d02: у КАЖДОЙ механики свой инструмент, свой лад, своя подложка и свой эмбиент.
Правило (от пользователя): спокойно, тихо, но до мурашек. Поэтому: мягкие атаки, длинные хвосты, больше реверба,
ноты идут «мелодией» (шаг по ладу, а не случайные скачки), плотность нот ниже, громкость ниже.

Подключение: audio9d.set_pack("koto") перед audio9d.mix(...). Без пакета mix работает как раньше (s2d01 и др.).
Пакет переводит общие события механик (hit / pop / bubble / tynk / chime / furin / pad / cascade / boom / fall / whirr)
в звуки своего инструмента. Остальные события (thump, hiss, whoosh, rain, thunder…) остаются общими, но тише."""
from functools import lru_cache
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000


def hz(m): return 440.0 * 2 ** ((m - 69) / 12)


def _bp(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)
def _lp(x, fc, order=2): return sosfilt(butter(order, fc, "low", fs=SR, output="sos"), x)
def _hp(x, fc, order=2): return sosfilt(butter(order, fc, "high", fs=SR, output="sos"), x)
def _norm(s): m = np.abs(s).max(); return s / m if m > 0 else s


def _modal(f, ratios, amps, taus, dur, att=0.003, detune=0.0, seed=0, phase_rand=True):
    """Модальный синтез: сумма затухающих синусов (обертоны ratios × f). detune — пары с биением (Гц)."""
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n); rg = np.random.default_rng(seed)
    for r, a, tau in zip(ratios, amps, taus):
        ph = rg.uniform(0, 2 * np.pi) if phase_rand else 0.0
        s += a * np.sin(2 * np.pi * f * r * t + ph) * np.exp(-t / tau)
        if detune: s += a * 0.7 * np.sin(2 * np.pi * (f * r + detune * (1 + r * 0.3)) * t + ph + 1.1) * np.exp(-t / tau)
    s *= np.clip(t / att, 0, 1) ** 1.5
    return s


def _tail(s, sec=0.08):
    k = min(len(s), int(sec * SR)); s = s.copy(); s[-k:] *= np.linspace(1, 0, k) ** 2; return s


# ---------------- инструменты (нота m, сила v 0..1) ----------------
@lru_cache(None)
def koto(m, v=0.5):
    """Кото: щипок у края струны (яркие нечётные), лёгкий спуск тона в атаке, хвост ~1.6 с."""
    f = hz(m); dur = 1.9; n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    bend = 1 + 0.012 * np.exp(-t / 0.03)
    for k in range(1, 11):
        a = abs(np.sin(np.pi * k * 0.17)) / k ** 0.9; tau = 1.4 / (1 + 0.55 * (k - 1))
        s += a * np.sin(2 * np.pi * np.cumsum(f * k * bend) / SR) * np.exp(-t / tau)
    pl = _bp(np.random.default_rng(m).normal(0, 1, n), 1500, 6000) * np.exp(-t / 0.004) * (0.15 + 0.15 * v)
    s = _lp(s, 3500 + 2500 * v) + pl; s *= np.clip(t / 0.002, 0, 1)
    return _tail(_norm(s))


@lru_cache(None)
def felt(m, v=0.5):
    """Фортепиано с войлоком: мягкие обертоны, чуть-чуть негармоничности, стук молоточка, хор ±0.5 Гц."""
    f = hz(m); dur = 2.6; n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n); B = 0.0004
    for k in range(1, 7):
        fk = k * f * np.sqrt(1 + B * k * k); a = 1 / k ** 2.1; tau = 1.9 / k ** 0.7
        s += a * (np.sin(2 * np.pi * fk * t) + 0.6 * np.sin(2 * np.pi * (fk + 0.5) * t + 0.7)) * np.exp(-t / tau)
    ham = _lp(np.random.default_rng(m + 7).normal(0, 1, n), 900) * np.exp(-t / 0.01) * 0.25
    s = _lp(s, 1600 + 1200 * v) + ham; s *= np.clip(t / 0.006, 0, 1)
    return _tail(_norm(s))


@lru_cache(None)
def bowl(m, v=0.5):
    """Поющая чаша: негармоничные моды 1 / 2.76 / 5.4 / 8.9, у каждой пара с медленным биением, хвост 4–5 с."""
    f = hz(m)
    s = _modal(f, (1, 2.76, 5.40, 8.93), (1, .42, .2, .08), (4.2, 2.3, 1.2, .55), 5.0, att=0.012, detune=0.9, seed=m)
    return _tail(_norm(s), 0.4)


@lru_cache(None)
def musicbox(m, v=0.5):
    """Музыкальная шкатулка: язычок гребёнки (моды 1 и 6.27), сухой щелчок штифта, хвост ~1 с."""
    f = hz(m); n = int(1.3 * SR); t = np.arange(n) / SR
    s = _modal(f, (1, 6.27, 17.55), (1, .22, .05), (0.95, .12, .03), 1.3, att=0.0008, seed=m)
    s += _hp(np.random.default_rng(m).normal(0, 1, n), 5000) * np.exp(-t / 0.0012) * 0.12
    return _tail(_norm(s))


@lru_cache(None)
def bell(m, v=0.5):
    """Ручной колокольчик: «гул-удар-терция-квинта», ровный серебристый хвост."""
    f = hz(m)
    s = _modal(f, (0.5, 1, 1.2, 1.5, 2.0, 2.74), (.25, 1, .38, .3, .2, .1), (2.2, 1.7, 1.1, .9, .6, .35), 2.4, att=0.002, seed=m)
    return _tail(_norm(s), 0.2)


@lru_cache(None)
def crystal(m, v=0.5):
    """Кристалл / бокал: высокие негармоничные моды, атака 1 мс, хрустальный «звон» с биением."""
    f = hz(m)
    s = _modal(f, (1, 2.32, 4.25, 6.63), (1, .38, .17, .08), (1.8, .8, .38, .18), 2.2, att=0.001, detune=1.6, seed=m)
    return _tail(_norm(s), 0.2)


@lru_cache(None)
def marimba(m, v=0.5):
    """Деревянная маримба: моды 1 / 3.93 / 9.2, тёплый стук колотушки, короткий бархатный хвост."""
    f = hz(m); n = int(0.9 * SR); t = np.arange(n) / SR
    s = _modal(f, (1, 3.93, 9.2), (1, .32, .07), (0.55, .11, .035), 0.9, att=0.0015, seed=m)
    s += _lp(np.random.default_rng(m).normal(0, 1, n), 600) * np.exp(-t / 0.004) * 0.35
    return _tail(_norm(s))


@lru_cache(None)
def harp(m, v=0.5):
    """Арфа: щипок посередине струны (мягкие чётные), длинный тёплый хвост 2.5 с."""
    f = hz(m); dur = 2.8; n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for k in range(1, 9):
        a = abs(np.sin(np.pi * k * 0.33)) / k ** 1.1; tau = 2.4 / (1 + 0.4 * (k - 1))
        s += a * np.sin(2 * np.pi * f * k * t + k) * np.exp(-t / tau)
    s = _lp(s, 2800); s *= np.clip(t / 0.004, 0, 1)
    return _tail(_norm(s), 0.2)


@lru_cache(None)
def handpan(m, v=0.5):
    """Ханг/хэндпан: основной тон + октава + квинта над октавой, мягкий палец (6 мс), «поющий» хвост."""
    f = hz(m); n = int(3.0 * SR); t = np.arange(n) / SR
    fr = f * (1 - 0.003 * (1 - np.exp(-t / 0.4))); ph = 2 * np.pi * np.cumsum(fr) / SR
    s = np.sin(ph) * np.exp(-t / 2.6) + .45 * np.sin(2 * ph + .5) * np.exp(-t / 1.5) + .22 * np.sin(3 * ph + 1.3) * np.exp(-t / 0.9)
    s += _lp(np.random.default_rng(m).normal(0, 1, n), 700) * np.exp(-t / 0.006) * 0.25
    s *= np.clip(t / 0.006, 0, 1) ** 1.5
    return _tail(_norm(s), 0.3)


@lru_cache(None)
def kalimba10(m, v=0.5):
    """Калимба: язычок (1 / 5.4 / 14), ноготь, тёплый деревянный ящик, лёгкое биение."""
    f = hz(m); n = int(1.6 * SR); t = np.arange(n) / SR
    s = _modal(f, (1, 1.004, 5.4, 14.1), (1, .5, .16, .05), (0.95, .8, .09, .03), 1.6, att=0.0012, seed=m)
    s += _bp(np.random.default_rng(m).normal(0, 1, n), 180, 900) * np.exp(-t / 0.012) * 0.3
    return _tail(_norm(s), 0.2)


@lru_cache(None)
def droplet(f0=900, seed=0):
    """Капля в тишине: короткий восходящий «плинк» + еле слышный всплеск."""
    rg = np.random.default_rng(seed); T = 0.03; n = int(0.35 * SR); t = np.arange(n) / SR
    k = np.log(1.6) / T; ph = np.where(t < T, f0 * (np.exp(k * t) - 1) / k, f0 * 0.6 / k + 1.6 * f0 * (t - T))
    s = np.sin(2 * np.pi * ph) * np.clip(t / 0.002, 0, 1) * np.exp(-t / 0.07)
    s += _bp(rg.normal(0, 1, n), 2500, 7000) * np.exp(-t / 0.01) * 0.08
    return _tail(_norm(s))


@lru_cache(None)
def tick(kind=0):
    """Тик-так часов: сухой деревянный щелчок с маленьким резонансом корпуса (tock ниже)."""
    n = int(0.25 * SR); t = np.arange(n) / SR; f = 2400 if kind == 0 else 1700
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.006) + 0.5 * np.sin(2 * np.pi * f * 0.47 * t) * np.exp(-t / 0.02)
    s += _hp(np.random.default_rng(kind).normal(0, 1, n), 3000) * np.exp(-t / 0.0008) * 0.5
    return _tail(_norm(s))


@lru_cache(None)
def cricket(seed=0):
    """Сверчок: 3 коротких трели 4.6 кГц (по 4 импульса), тихо и далеко."""
    rg = np.random.default_rng(seed); n = int(0.6 * SR); t = np.arange(n) / SR; s = np.zeros(n); f = 4400 + 400 * rg.random()
    for c in range(3):
        for p_ in range(4):
            t0 = c * 0.16 + p_ * 0.022; s += np.sin(2 * np.pi * f * t) * np.exp(-((t - t0) / 0.006) ** 2)
    return _norm(s)


@lru_cache(None)
def breath_note(m, seed=0):
    """Сякухати: дыхание + тон с вибрато, «выдох» 1.6 с (мурашки)."""
    rg = np.random.default_rng(seed); f = hz(m); n = int(1.8 * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / 1.7, 0, 1)) ** 1.6
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.4) / 0.5, 0, 1)
    tone = np.sin(2 * np.pi * np.cumsum(f * vib) / SR) + 0.15 * np.sin(2 * np.pi * np.cumsum(2 * f * vib) / SR)
    air = _bp(rg.normal(0, 1, n), f * 0.8, min(f * 6, 9000)) * 0.55
    return _tail(_norm((tone * 0.8 + air) * env), 0.2)


@lru_cache(None)
def air_fall(seed=0):
    """Тихое падение: мягкий воздушный «фьюу» вниз (без мультяшного свиста)."""
    rg = np.random.default_rng(seed); n = int(0.55 * SR); t = np.arange(n) / SR
    nz = rg.normal(0, 1, n); out = np.zeros(n); seg = n // 10
    for i in range(10):
        fc = 2600 - 2000 * i / 9; a, b = i * seg, min(n, (i + 1) * seg + seg // 2)
        out[a:b] += _bp(nz[a:b], fc * 0.7, fc * 1.3)
    env = np.sin(np.pi * np.clip(t / 0.55, 0, 1)) ** 1.3
    return _tail(_norm(out * env))


@lru_cache(None)
def birds(seed=0):
    """Утренние птицы: 2–5 коротких щебетов (свип 2.6–4.6 кГц), тихо и далеко."""
    rg = np.random.default_rng(seed); n = int(0.9 * SR); s = np.zeros(n); t0 = 0.0
    for _ in range(int(rg.integers(2, 6))):
        d = rg.uniform(0.045, 0.09); k = int(d * SR); tt = np.arange(k) / SR; f0, f1 = rg.uniform(2600, 3400), rg.uniform(3600, 4600)
        if rg.random() < 0.4: f0, f1 = f1, f0
        f = f0 + (f1 - f0) * (tt / d) ** 0.7; ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2 * (1 + 0.3 * np.sin(2 * np.pi * 60 * tt))
        i = int(t0 * SR); e = min(n, i + k); s[i:e] += ch[: e - i]; t0 += d + rg.uniform(0.06, 0.13)
    return _tail(_norm(s))


def _heartbeat(t, sec, bpm0=64, bpm1=100):
    """Сердцебиение «тук-тук» с ускорением (ждём малыша): низкий толчок ~52 Гц + второй тише через 0.22 с."""
    bpm = bpm0 + (bpm1 - bpm0) * np.clip(t / max(1.0, sec - 4), 0, 1); ph = np.cumsum(bpm / 60.0) / SR
    s = np.zeros(len(t)); beats = np.where(np.diff(np.floor(ph)) > 0)[0]
    for i in beats:
        for dl, a in ((0, 1.0), (0.22, 0.6)):
            j = i + int(dl * SR); k = min(len(t) - j, int(0.25 * SR))
            if k <= 0: continue
            tt = np.arange(k) / SR; s[j:j + k] += a * np.sin(2 * np.pi * (52 - 14 * tt) * tt) * np.exp(-tt / 0.07) * np.clip(tt / 0.006, 0, 1)
    return s


# ---------------- подложки (длительность sec) ----------------
def _swells(t, period, seed, depth=0.45):
    rg = np.random.default_rng(seed); ph = rg.uniform(0, 6.28)
    return (1 - depth) + depth * (0.5 + 0.5 * np.sin(2 * np.pi * t / period + ph)) ** 1.5


def _fade(s, t, sec, a=2.0, r=2.5): return s * np.clip(t / a, 0, 1) * np.clip((sec - t) / r, 0, 1)


@lru_cache(None)
def bed(name, sec):
    n = int(sec * SR); t = np.arange(n) / SR; rg = np.random.default_rng(len(name)); s = np.zeros(n)
    def tone(m, a=1.0, harm=(1,), vib=0.0, ph=0.0):
        f = hz(m) * (1 + vib * np.sin(2 * np.pi * 0.17 * t + ph))
        return a * sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR + ph * h) / h ** 1.5 for h in harm)
    if name == "shaku":            # ночь, кото: дыхание флейты + низкая ре, вдохи-выдохи по 6 с
        air = _bp(rg.normal(0, 1, n), 250, 1400) * 0.35 * _swells(t, 6.2, 1, 0.8)
        s = tone(38, 1.0, (1, 2), 0.002) + tone(50, 0.35, (1,), 0.003, 1.0) * _swells(t, 9.0, 2) + air
        s = _lp(s, 1400)
    elif name == "cello":          # ночь, пресс: тёплая виолончель ля+ми, медленные волны
        for m, a, ph in ((33, 1.0, 0.0), (40, 0.7, 1.3), (45, 0.35, 2.1)):
            s += tone(m, a, (1, 2, 3, 4, 5, 6), 0.003, ph) * _swells(t, 8.0 + ph, int(ph * 10))
        s = _lp(s, 520)
    elif name == "bowls":          # ночь, блендер: гул чаш с биением + далёкий ветер
        for m, a in ((41, 1.0), (48, 0.6), (53, 0.3)):
            f = hz(m); s += a * (np.sin(2 * np.pi * f * t) + 0.8 * np.sin(2 * np.pi * (f + 0.7) * t + 1)) * _swells(t, 7.0 + m * 0.05, m)
        s += _bp(rg.normal(0, 1, n), 300, 1200) * 0.25 * _swells(t, 5.0, 4, 0.9)
    elif name == "clock":          # весна, шестерня: мягкий орган до-соль, как в часовой мастерской
        s = tone(48, 1.0, (1, 2, 3), 0.0) + tone(55, 0.6, (1, 2), 0.0, 1.0) + tone(64, 0.25, (1,), 0.0, 2.0)
        s = _lp(s * _swells(t, 10.0, 3, 0.3), 900)
    elif name == "choir":          # весна, свадьба: хор «ааа» соль-си-ре (форманты 730 / 1090 / 2440 Гц)
        raw = sum(tone(m, 1.0, tuple(range(1, 16)), 0.004, i) for i, m in enumerate((55, 59, 62)))
        s = sum(_bp(raw, fc * 0.85, fc * 1.15) * g for fc, g in ((730, 1.0), (1090, 0.5), (2440, 0.18)))
        s *= _swells(t, 7.5, 5, 0.5)
    elif name == "crystal":        # весна, геод: суб-гул + мерцающие хрустальные обертоны
        s = tone(28, 1.0, (1, 2)) * 0.8
        for m in (88, 95, 100, 104):
            s += 0.06 * np.sin(2 * np.pi * hz(m) * t + m) * _swells(t, 2.0 + (m % 7) * 0.6, m, 0.95)
    elif name == "crystal_heart":  # весна, яйцо: хрустальный гул + сердцебиение малыша, к трещине чаще
        s = tone(28, 0.7, (1, 2)) * 0.8
        for m in (88, 95, 100, 104):
            s += 0.05 * np.sin(2 * np.pi * hz(m) * t + m) * _swells(t, 2.0 + (m % 7) * 0.6, m, 0.95)
        s = _norm(s) * 0.55 + _lp(_heartbeat(t, sec), 300) * 0.9
    elif name == "school":         # лето, школьные часы: деревянное «тик-так» раз в секунду + тёплый гул ре
        s = (tone(38, 0.8, (1, 2)) + tone(45, 0.4, (1, 2), 0.0, 1.0)) * _swells(t, 8.5, 9) * 0.6
        for k_ in range(1, int(sec)):
            c = tick(k_ % 2); i = int(k_ * SR); e = min(n, i + len(c)); s[i:e] += c[: e - i] * 0.55
    elif name == "summer":         # лето, треугольник: тёплый фа-мажорный пэд + утренние птицы вдалеке
        s = tone(53, 1.0, (1, 2), 0.002) + tone(57, 0.7, (1, 2), 0.002, 1) + tone(60, 0.6, (1, 2), 0.002, 2)
        s = _lp(s * _swells(t, 9.0, 6, 0.4), 1100)
        for k in rg.uniform(0, sec, int(sec * 0.35)):
            c = birds(int(k * 10) % 7); i = int(k * SR); e = min(n, i + len(c)); s[i:e] += c[: e - i] * 0.22   # утро: птицы вместо сверчков
    elif name == "strings":        # лето, многоугольник: струнный пэд ре-мажор, атака 3 с
        for i, m in enumerate((50, 54, 57, 62)):
            s += tone(m, 1.0 - 0.15 * i, tuple(range(1, 9)), 0.004, i * 0.7)
        s = _lp(s * _swells(t, 11.0, 7, 0.35), 1300)
    elif name == "stream":         # лето, круг с дырой: ручей + низкая ре хэндпана
        w = _bp(np.cumsum(rg.normal(0, 1, n)) * 0.03 + rg.normal(0, 1, n), 350, 3200)
        s = w * (0.6 + 0.4 * _swells(t, 1.7, 8, 0.9)) * 0.5 + tone(38, 0.8, (1, 2)) * _swells(t, 8.5, 9)
    elif name == "shore":          # закат, ступеньки: волны накатывают раз в 6 с, ля-ми-гул, мягкий тайко раз в 3 с (к воротам чаще)
        w = _bp(rg.normal(0, 1, n), 200, 1500) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 6.3 - 1.5)) ** 2 * 0.5
        s = (tone(33, 0.8, (1, 2, 3), 0.002) + tone(40, 0.45, (1, 2), 0.002, 1.0) + tone(49, 0.25, (1,), 0.003, 2.0)) * _swells(t, 9.5, 10, 0.35) * 0.5 + w
        tk = 1.5
        while tk < sec - 1:
            i = int(tk * SR); L = min(n - i, int(0.6 * SR)); q = np.arange(L) / SR
            s[i:i + L] += np.sin(2 * np.pi * (62 * q - 14 * 0.05 * np.exp(-q / 0.05))) * np.exp(-q / 0.16) * 0.8; tk += 3.0 - 1.6 * min(1.0, tk / 22)
    s = _fade(_norm(s), t, sec, 2.5 if name != "clock" else 1.5)
    return _norm(s)


# ---------------- пакеты ----------------
INSTR = dict(koto=koto, felt=felt, bowl=bowl, musicbox=musicbox, bell=bell, crystal=crystal, marimba=marimba, harp=harp, handpan=handpan, kalimba=kalimba10)
PACKS = {
    # №1 катана, ночь: японский лад Ин (ре), кото + сякухати, дыхание флейты
    "koto":     dict(inst="koto", scale=[62, 63, 67, 69, 70, 74, 75, 79, 81, 82, 86], bed="shaku", amb="breath", drop="inst_hi", wet=0.42, ir=2.4),
    # №2 пресс, ночь: войлочное пианино в ля-миноре, низко, виолончель
    "felt":     dict(inst="felt", scale=[45, 48, 52, 55, 57, 60, 62, 64, 67, 69, 72], bed="cello", amb="inst_top", drop="inst_hi", wet=0.40, ir=2.6),
    # №3 блендер, ночь: поющие чаши, фа-лидийский, ветер
    "bowl":     dict(inst="bowl", scale=[53, 57, 60, 64, 65, 69, 72, 76, 77, 81], bed="bowls", amb="inst_top", drop="inst_hi", wet=0.45, ir=3.0),
    # №4 шестерня, весна: музыкальная шкатулка до-мажор, тик-так часов
    "musicbox": dict(inst="musicbox", scale=[72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96], bed="clock", amb="tick", drop="inst_hi", wet=0.36, ir=2.0),
    # №5 свадебная дорога, весна: колокольчики соль-мажор, хор «ааа»
    "bells":    dict(inst="bell", scale=[67, 71, 74, 76, 79, 83, 86, 88, 91], bed="choir", amb="inst_top", drop="inst_hi", wet=0.44, ir=2.8),
    # №6 геод, весна: хрусталь ми-лидийский, суб-гул и мерцание
    "crystal":  dict(inst="crystal", scale=[76, 78, 80, 83, 85, 88, 90, 92, 95, 97], bed="crystal_heart", amb="inst_top", drop="inst_hi", wet=0.46, ir=3.0),
    # №7 треугольник, лето: маримба фа-пентатоника, тёплый вечер и сверчки
    "marimba":  dict(inst="marimba", scale=[53, 55, 57, 60, 62, 65, 67, 69, 72, 74, 77], bed="summer", amb="birds", drop="inst_hi", wet=0.34, ir=2.0),
    # №8 многоугольник, лето: арфа ре-мажор, каждая сторона — нота выше, струнный пэд
    "harp":     dict(inst="harp", scale=[50, 54, 57, 59, 62, 66, 69, 71, 74, 78, 81, 83, 86, 90, 93], bed="strings", amb="inst_top", drop="inst_hi", wet=0.40, ir=2.6),
    # №9 круг с дырой, лето: хэндпан ре-курд, ручей и капли
    "handpan":  dict(inst="handpan", scale=[50, 57, 58, 60, 62, 64, 65, 67, 69, 72], bed="school", amb="drop", drop="droplet", bell=[69, 72, 67, 60], wet=0.40, ir=2.4),
    # №10 ступеньки, закат: калимба ля-миксолидийский (чем выше гора — тем выше ноты), прибой и далёкий тайко
    "kalimba":  dict(inst="kalimba", scale=[45, 49, 52, 54, 57, 59, 61, 64, 66, 69, 71, 73, 76], bed="shore", amb="inst_top", drop="inst_hi", wet=0.40, ir=2.6),
}


@lru_cache(None)
def _knock(v):
    """Сухой деревянный щелчок удара (2–4 кГц, 25 мс) — частоты, где фона нет: удар не тонет."""
    from scipy.signal import butter, sosfilt
    rg = np.random.default_rng(40 + v); n = int(0.03 * SR); t = np.arange(n) / SR
    f0 = (2300, 2700, 3100, 2500)[v]; sig = rg.normal(0, 1, n) * np.exp(-t / 0.004) * 0.6 + np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.007)
    sig = sosfilt(butter(2, [1500, 6000], "bandpass", fs=SR, output="sos"), sig); return np.r_[sig / (np.abs(sig).max() + 1e-9), np.zeros(int(0.01 * SR))]


@lru_cache(None)
def _split(v):
    """Деление шара: короткий «чпок» с подъёмом тона вверх (500→1400 Гц, 60 мс) — слышно как отдельное событие."""
    n = int(0.07 * SR); t = np.arange(n) / SR; f = 520 + 900 * (t / t[-1]) ** 0.6 + v * 60
    sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.022) * (1 - np.exp(-t / 0.0015))
    return np.r_[sig / (np.abs(sig).max() + 1e-9), np.zeros(int(0.01 * SR))]


class Player:
    """Переводит события механики в звуки пакета. play(kind, t, x, z, p, put) → True, если событие обработано."""
    LIMIT = {"hit": (1, 0.085), "pop": (1, 0.085), "bubble": (1, 0.11), "tynk": (2, 0.06)}
    def __init__(self, name, seed=1):
        self.P = PACKS[name]; self.inst = INSTR[self.P["inst"]]; self.sc = self.P["scale"]; self.rg = np.random.default_rng(seed)
        self.idx = {"hit": len(self.sc) // 2, "pop": len(self.sc) // 2, "bubble": len(self.sc) - 3}; self.n_amb = 0
    def _walk(self, key, p):
        """Мелодия: шаг ±1/±2 по ладу, с тягой к высоте, заданной силой p."""
        tgt = p * (len(self.sc) - 1); i = self.idx.get(key, len(self.sc) // 2)
        st = int(self.rg.choice([-2, -1, -1, 1, 1, 2])); st += int(np.sign(tgt - i)) if abs(tgt - i) > 2.5 else 0
        i = int(np.clip(i + st, 0, len(self.sc) - 1)); self.idx[key] = i; return self.sc[i]
    def note(self, m, v=0.5): return self.inst(int(m), round(float(np.clip(v, 0, 1)), 1))
    def play(self, kind, t, x, z, p, put):
        P, sc, rg = self.P, self.sc, self.rg
        if kind == "hit":                                           # удар о стенку: нота октавой выше фона + сухой щелчок поверх
            put(self.note(self._walk("hit", min(1.0, p)) + 12, p), t, x, max(0.0, z - 0.2), 0.36)
            put(_knock(int(rg.integers(0, 4))), t, x, max(0.0, z - 0.3), 0.30); return True
        if kind == "pop":
            put(_split(int(rg.integers(0, 4))), t, x, max(0.0, z - 0.3), 0.34)          # деление: звонкий «чпок» поверх фона
            s = self.note(self._walk("pop", 0.35 + 0.5 * min(1.0, p)) + 12, 0.4); k = int(0.35 * SR)
            put(_tail(s[:k] * np.exp(-np.arange(min(k, len(s))) / SR / 0.12), 0.05), t, x, z, 0.30); return True
        if kind == "bubble":
            if P["drop"] == "droplet": put(droplet(int(700 + 700 * min(1.0, p) + rg.integers(-60, 60)), int(rg.integers(0, 4))), t, x, z, 0.22)
            else: put(self.note(self._walk("bubble", 0.75 + 0.25 * min(1.0, p)), 0.3), t, x, min(1.0, z + 0.3), 0.14)
            return True
        if kind == "tynk":
            i = int(np.clip(len(sc) // 2 + int(p) * 2, 0, len(sc) - 1)); put(self.note(sc[i], 0.6), t, x, z, 0.42); return True
        if kind == "chime":
            if "bell" in P:                                          # школьный звонок: четыре медленные ноты (как вестминстерские куранты)
                for j, m in enumerate(P["bell"]): put(self.note(m, 0.7), t + j * 0.42, (j - 1.5) * 0.3, min(1.0, z + 0.2), 0.30)
                return True
            for j in range(3): put(self.note(sc[-4 + j], 0.6), t + j * 0.11, (j - 1) * 0.5, min(1.0, z + 0.2), 0.24)
            return True
        if kind == "furin":                                         # эмбиент раз в 0.9 с — у каждого пакета свой
            self.n_amb += 1; a = P["amb"]
            if a == "tick": put(tick(self.n_amb % 2), t, 0.35 if self.n_amb % 2 else -0.35, 0.6, 0.10); return True
            if self.rg.random() < 0.45: return True                     # реже — тише и спокойнее
            if a == "breath": put(breath_note(int(rg.choice(sc[4:9])), self.n_amb % 4), t, x, 0.8, 0.10)
            elif a == "cricket": put(cricket(self.n_amb % 5), t, x, 0.9, 0.06)
            elif a == "birds": put(birds(self.n_amb % 7), t, x, 0.85, 0.07)
            elif a == "drop": put(droplet(int(rg.integers(900, 1500)), self.n_amb % 4), t, x, 0.8, 0.10)
            else: put(self.note(int(rg.choice(sc[-5:])), 0.3), t, x, 0.9, 0.09)
            return True
        if kind == "pad": put(bed(P["bed"], round(float(p), 1)), t, 0, 0.6, 0.20); return True
        if kind == "whirr": return True                              # мотор не нужен: в пакете «чаши» гудит сама подложка
        if kind == "cascade":                                       # люк: нисходящий перелив по ладу
            k = int(5 + 6 * min(1.0, p)); i0 = len(sc) - 1
            for j in range(k):
                put(self.note(sc[max(0, i0 - j)], 0.5), t + j * 0.075, float(np.clip(x + (j - k / 2) * 0.12, -1, 1)), min(1.0, z + 0.2), 0.16)
            return True
        if kind == "boom": put(self.note(sc[0], 0.7), t, x, z, 0.32); return True
        if kind == "fall": put(air_fall(int(rg.integers(0, 3))), t, x, z, 0.18); return True
        return False


def ir2(seed, sec=2.4, tau=0.55):
    n = int(sec * SR); t = np.arange(n) / SR
    ir = np.random.default_rng(seed).normal(0, 1, n) * np.exp(-t / tau) * np.clip(t / 0.02, 0, 1)
    ir = _lp(ir, 3200, 2); ir[: int(0.025 * SR)] *= 0.25
    return ir / np.sqrt((ir ** 2).sum())
