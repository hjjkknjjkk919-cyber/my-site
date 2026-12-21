"""9D-звук для симуляций: тёплая калимба по пентатонике, водные «бульки», стерео с ITD и тенью головы,
широкий стерео-реверб, ограничение плотности и мягкий лимитер. Основной движок не трогает — отдельный модуль.

Событие: (t, kind, x, z, p) — kind: "hit" | "bubble" | "cascade";
x ∈ [-1, 1] — позиция по экрану слева направо; z ∈ [0, 1] — дальность (0 = близко, сухо; 1 = далеко, больше реверба);
p ∈ [0, 1] — «размер/сила»: меньше шарик или быстрее удар → выше нота и ярче атака."""
from functools import lru_cache
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
PENT = [60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84]           # пентатоника C4–C6


def hz(m): return 440.0 * 2 ** ((m - 69) / 12)


def _lp(x, fc, order=2):
    return sosfilt(butter(order, fc, "low", fs=SR, output="sos"), x)


@lru_cache(None)
def kalimba(m, bright=0.5):
    """Удар: синус + мягкая 2-я гармоника (×0.25) + щелчок атаки 4 мс; затухание 180–350 мс (ярче удар — короче)."""
    f = hz(m); dur = 0.35 - 0.17 * bright; n = int((dur + 0.15) * SR); t = np.arange(n) / SR
    tau = dur / 3.2
    att = np.clip(t / 0.004, 0, 1)
    body = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t + 0.3) * np.exp(-t / (tau * 0.55))
    body *= att * np.exp(-t / tau)
    rng = np.random.default_rng(m)
    click = _lp(rng.normal(0, 1, n), 2500 + 3500 * bright) * np.exp(-t / 0.0015) * (0.25 + 0.35 * bright)
    s = body + click
    return s / np.abs(s).max()


@lru_cache(None)
def bubble(f0, T_ms=45, dec_ms=65):
    """Пузырёк: синус с экспоненциальным подъёмом частоты f0 → 1.8·f0 за T, атака 3 мс, затухание 50–80 мс."""
    T = T_ms / 1000; n = int((T + dec_ms / 1000 * 5) * SR); t = np.arange(n) / SR
    k = np.log(1.8) / T
    ph = np.where(t < T, f0 * (np.exp(k * t) - 1) / k, f0 * (1.8 - 1) / k + 1.8 * f0 * (t - T))
    s = np.sin(2 * np.pi * ph) * np.clip(t / 0.003, 0, 1) * np.exp(-t / (dec_ms / 1000))
    return s / np.abs(s).max()


@lru_cache(None)
def splash(seed=0, dur=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    s = _lp(np.random.default_rng(seed).normal(0, 1, n), 1800, 4) * np.clip(t / 0.006, 0, 1) * np.exp(-t / 0.07)
    return s / np.abs(s).max()


@lru_cache(None)
def pop(seed=0):
    """Пупырчатая плёнка «пуф-чпок»: спад синуса 500→110 Гц за 15 мс + микро-шум 1.5–4.5 кГц 10 мс."""
    rng = np.random.default_rng(seed); n = int(0.09 * SR); t = np.arange(n) / SR
    f = 110 + 390 * np.exp(-t / 0.006); ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.clip(t / 0.001, 0, 1) * np.exp(-t / 0.022)
    nz = rng.normal(0, 1, n); nz = sosfilt(butter(2, [1500, 4500], "band", fs=SR, output="sos"), nz) * np.exp(-t / 0.0035) * 0.6
    s = body + nz; return s / np.abs(s).max()


@lru_cache(None)
def whoosh(seed=0, dur=0.22):
    """Шёлковый «вжух»: полосовой шум с ползущей частотой и мягкой огибающей."""
    rng = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    nz = rng.normal(0, 1, n); out = np.zeros(n); seg = n // 8
    for i in range(8):
        fc = 700 + 2200 * (i / 7); a, b = i * seg, min(n, (i + 1) * seg + seg // 2)
        out[a:b] += sosfilt(butter(2, [fc * 0.7, fc * 1.3], "band", fs=SR, output="sos"), nz[a:b])
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5; s = out * env; return s / np.abs(s).max()


@lru_cache(None)
def furin(m=84):
    """Стеклянный колокольчик-фурин: неровные обертоны, долгий мягкий хвост."""
    f = hz(m); n = int(1.6 * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for k, (r, a, tau) in enumerate(((1, 1, .5), (2.76, .35, .25), (5.4, .18, .12), (8.9, .08, .06))):
        s += a * np.sin(2 * np.pi * f * r * t + k) * np.exp(-t / tau)
    s *= np.clip(t / 0.002, 0, 1); return s / np.abs(s).max()


@lru_cache(None)
def soft_boom():
    n = int(1.2 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (55 + 40 * np.exp(-t / 0.08)) * t) * np.exp(-t / 0.35) * np.clip(t / 0.004, 0, 1)
    s += _lp(np.random.default_rng(9).normal(0, 1, n), 900, 2) * np.exp(-t / 0.12) * 0.5
    return s / np.abs(s).max()


@lru_cache(None)
def jelly_tink(m):
    """Бархатный «тыньк» желе/калимбы: тон съезжает сверху на место за 25 мс (упругость), стеклянный 3-й обертон, хвост 0.4 с."""
    f = hz(m); n = int(0.7 * SR); t = np.arange(n) / SR
    fr = f * (1 + 0.06 * np.exp(-t / 0.012)); ph = 2 * np.pi * np.cumsum(fr) / SR
    s = np.sin(ph) * np.exp(-t / 0.16) + 0.22 * np.sin(3 * ph + 0.4) * np.exp(-t / 0.05) + 0.12 * np.sin(2 * ph) * np.exp(-t / 0.09)
    s *= np.clip(t / 0.003, 0, 1); return s / np.abs(s).max()


@lru_cache(None)
def fall_whistle():
    """Плавный нисходящий свист «вжууух»: 1500 → 260 Гц за 0.32 с + мягкий шумовой воздух."""
    n = int(0.42 * SR); t = np.arange(n) / SR
    fr = 260 + 1240 * np.exp(-t / 0.11); ph = 2 * np.pi * np.cumsum(fr) / SR
    env = np.sin(np.pi * np.clip(t / 0.4, 0, 1)) ** 1.2
    air = sosfilt(butter(2, [500, 2500], "band", fs=SR, output="sos"), np.random.default_rng(4).normal(0, 1, n)) * 0.35
    s = (np.sin(ph) * 0.8 + air) * env; return s / np.abs(s).max()


@lru_cache(None)
def puff():
    """Глухой сочный «хлоп/пуф»: низкий удар 140→55 Гц + тёплый шумовой выдох, плавный спад без щелчков."""
    n = int(0.6 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(55 + 85 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.11)
    br = _lp(np.random.default_rng(7).normal(0, 1, n), 700, 2) * np.exp(-t / 0.07) * 0.7
    s = (body + br) * np.clip(t / 0.004, 0, 1) * np.clip((0.6 - t) / 0.15, 0, 1); return s / np.abs(s).max()


@lru_cache(None)
def thump():
    """Мягкий тяжёлый «тумп» пресса: 90→48 Гц, короткий войлочный щелчок, без жёсткого металла."""
    n = int(0.5 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * np.cumsum(48 + 42 * np.exp(-t / 0.025)) / SR) * np.exp(-t / 0.12)
    s += _lp(np.random.default_rng(3).normal(0, 1, n), 1200, 2) * np.exp(-t / 0.012) * 0.6
    s *= np.clip(t / 0.002, 0, 1); return s / np.abs(s).max()


@lru_cache(None)
def hiss():
    """Гидравлическое «пшш»: полосовой шум 2–6 кГц, мягкая атака, спад 0.3 с."""
    n = int(0.4 * SR); t = np.arange(n) / SR
    s = sosfilt(butter(2, [2000, 6000], "band", fs=SR, output="sos"), np.random.default_rng(6).normal(0, 1, n))
    s *= np.clip(t / 0.04, 0, 1) * np.exp(-t / 0.12); return s / np.abs(s).max()


@lru_cache(None)
def pad(sec):
    """Тёплая подложка-«дыхание» на всю механику + заставку: мягкий пентатонический аккорд из синусов с медленным
    вибрато и тремоло, срез верхов, атака 1.5 с, затухание 2.5 с — звук никогда не обрывается в тишину."""
    n = int(sec * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for k, (m, a) in enumerate(((57, 1.0), (64, 0.7), (69, 0.55), (76, 0.28), (81, 0.14))):
        f = hz(m) * (1 + 0.0025 * np.sin(2 * np.pi * (0.13 + 0.05 * k) * t + k))
        s += a * np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.75 + 0.25 * np.sin(2 * np.pi * (0.09 + 0.03 * k) * t + k * 1.7))
    s = _lp(s, 1800, 2) * np.clip(t / 1.5, 0, 1) * np.clip((sec - t) / 2.5, 0, 1)
    return s / np.abs(s).max()


@lru_cache(None)
def rain(sec):
    """Дождь-подложка: розовый шум, полоса 500–7000 Гц, редкие крупные капли, плавный вход 1.2 с / выход 1.5 с."""
    n = int(sec * SR); t = np.arange(n) / SR; rg = np.random.default_rng(12)
    s = sosfilt(butter(2, [500, 7000], "band", fs=SR, output="sos"), np.cumsum(rg.normal(0, 1, n)) * 0.02 + rg.normal(0, 1, n))
    for k in rg.uniform(0, sec, int(sec * 9)):                               # отдельные капли
        i = int(k * SR); m = min(n - i, int(0.02 * SR)); s[i:i + m] += rg.uniform(1.5, 4) * np.exp(-np.arange(m) / (0.003 * SR)) * np.sin(np.arange(m) * rg.uniform(0.3, 0.6))
    s *= np.clip(t / 1.2, 0, 1) * np.clip((sec - t) / 1.5, 0, 1); return s / np.abs(s).max()


@lru_cache(None)
def whirr(sec):
    """Мотор блендера: гул-пила 70→190 Гц (разгон 6 с), срез верхов, лёгкое биение; плавные вход/выход."""
    n = int(sec * SR); t = np.arange(n) / SR
    f = 70 + 120 * np.clip(t / 6, 0, 1) ** 0.7; ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * ph) / k for k in range(1, 7)) * (0.85 + 0.15 * np.sin(2 * np.pi * 7 * t))
    s = _lp(s, 900, 2) * np.clip(t / 0.8, 0, 1) * np.clip((sec - t) / 1.2, 0, 1); return s / np.abs(s).max()


@lru_cache(None)
def thunder(seed=0):
    """Гром: треск-раскат + низкий перекатывающийся гул 2.5 с (бурый шум, ФНЧ 180 Гц, неровная огибающая)."""
    n = int(3.2 * SR); t = np.arange(n) / SR; rg = np.random.default_rng(30 + seed)
    br = np.cumsum(rg.normal(0, 1, n)); br -= _lp(br, 20, 1); low = _lp(br, 180, 2)
    env = np.exp(-t / 1.1) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 1.3 * t + rg.uniform(0, 3)))) * np.clip(t / 0.05, 0, 1)
    crack = sosfilt(butter(2, [300, 3000], "band", fs=SR, output="sos"), rg.normal(0, 1, n)) * np.exp(-t / 0.15)
    s = low / np.abs(low).max() * env + 0.25 * crack / np.abs(crack).max(); return s / np.abs(s).max()


def spatial(sig, x, z=0.0):
    """Равномощное панорамирование ±0.9 + ITD (дальнее ухо позже на 0.3–0.6 мс) + тень головы (срез верхов дальнего уха)."""
    pan = float(np.clip(x, -1, 1)) * 0.9
    a = (pan + 1) * np.pi / 4; gl, gr = np.cos(a), np.sin(a)
    g = 1.0 - 0.45 * z
    near = sig * g; far = sig * g
    if abs(pan) > 0.02:
        d = int(round((0.0003 + 0.0003 * abs(pan)) * SR))
        far = np.r_[np.zeros(d), _lp(far, 9000 - 5500 * abs(pan), 1)][: len(sig) + d]
        near = np.r_[near, np.zeros(d)]
    else: far = far.copy()
    if pan >= 0: L, R = far * gl, near * gr                    # звук справа → левое ухо дальнее
    else: L, R = near * gl, far * gr
    return L, R


def _ir(seed, sec=1.3):
    n = int(sec * SR); t = np.arange(n) / SR
    ir = np.random.default_rng(seed).normal(0, 1, n) * np.exp(-t / 0.26) * np.clip(t / 0.012, 0, 1)
    ir = _lp(ir, 3500, 2); ir[: int(0.018 * SR)] *= 0.3     # мягкий пре-дилей, без «песка» на хвосте
    return ir / np.sqrt((ir ** 2).sum())


PACK = {"name": None}


def set_pack(name):
    """Звуковой пакет механики (sound_packs.PACKS): свой инструмент, лад, подложка, эмбиент. None — как раньше."""
    PACK["name"] = name


def mix(sec, events, wet=0.3, limit=(2, 0.06), seed=1):
    """events: (t, kind, x, z, p). Ограничение плотности: не больше limit[0] событий одного вида за limit[1] с."""
    n = int(sec * SR) + SR * 2; L = np.zeros(n); R = np.zeros(n); sendL = np.zeros(n); sendR = np.zeros(n)
    rng = np.random.default_rng(seed); last = {}
    pl = None
    if PACK["name"]:
        import sound_packs as SP
        pl = SP.Player(PACK["name"], seed); wet = SP.PACKS[PACK["name"]]["wet"]
    calm = 0.7 if pl else 1.0                                     # общие звуки в пакете — тише
    def put(sig, t, x, z, gain):
        l, r = spatial(sig, x, z); i = int(t * SR); e = min(n, i + len(l))
        if i >= n or e <= i: return
        L[i:e] += l[: e - i] * gain; R[i:e] += r[: e - i] * gain
        s = gain * (0.35 + 0.65 * z); sendL[i:e] += l[: e - i] * s; sendR[i:e] += r[: e - i] * s
    BL = np.zeros(n); BR = np.zeros(n)                            # отдельная шина фона: ниже по частоте и «приседает» на ударах
    def put_bed(sig, t, x, z, gain):
        l, r = spatial(sig, x, z); i = int(t * SR); e = min(n, i + len(l))
        if i >= n or e <= i: return
        BL[i:e] += l[: e - i] * gain; BR[i:e] += r[: e - i] * gain
    for t, kind, x, z, p in sorted(events, key=lambda e: e[0]):
        lim = pl.LIMIT.get(kind, limit) if pl else limit
        q = [u for u in last.get(kind, []) if t - u < lim[1]]
        if len(q) >= lim[0]: continue
        last[kind] = q + [t]
        if pl and pl.play(kind, t, x, z, p, put_bed if kind in ("pad", "furin") else put): continue
        if kind == "hit":
            idx = int(np.clip(round(p * (len(PENT) - 1) + rng.integers(-1, 2)), 0, len(PENT) - 1))
            put(kalimba(PENT[idx], round(min(1.0, p), 1)), t, x, z, 0.5)
        elif kind == "bubble":
            f0 = int(300 + 600 * p + rng.integers(-40, 41)); put(bubble(f0, int(rng.integers(35, 61)), int(rng.integers(50, 81))), t, x, z, 0.32)
        elif kind == "pop": put(pop(int(rng.integers(0, 6))), t, x, z, 0.42 * calm)
        elif kind == "whoosh": put(whoosh(int(rng.integers(0, 4))), t, x, z, 0.16 * calm)
        elif kind == "furin": put(furin(PENT[int(rng.integers(6, len(PENT)))]), t, x, z, 0.14)
        elif kind == "chime":
            for j, m in enumerate((79, 84, 88)): put(furin(m), t + j * 0.07, (j - 1) * 0.6, z, 0.22)
        elif kind == "boom": put(soft_boom(), t, x, z, 0.5)
        elif kind == "tynk": put(jelly_tink((76, 79, 83, 86)[int(min(p, 3))]), t, x, z, 1.0)       # тон растёт на каждом слове
        elif kind == "slip":                                                                      # «чпок-плюх»
            put(pop(2), t, x, z, 0.75 * calm); put(bubble(210, 55, 90), t + 0.09, x + 0.08, z, 0.7 * calm)
        elif kind == "fall": put(fall_whistle(), t, x, z, 0.6)
        elif kind == "pad": put_bed(pad(round(float(p), 1)), t, x, z, 0.16)
        elif kind == "thump": put(thump(), t, x, z, 0.55 * calm)
        elif kind == "hiss": put(hiss(), t, x, z, 0.07 * calm)
        elif kind == "puff": put(puff(), t, x, z, 0.9 * calm)
        elif kind == "rain": put(rain(round(float(p), 1)), t, x, z, 0.09 * calm)                     # p — длительность ливня
        elif kind == "whirr": put(whirr(round(float(p), 1)), t, x, z, 0.06)
        elif kind == "thunder": put(thunder(int(rng.integers(0, 3))), t, x, z, 0.5 * calm)
        elif kind == "cascade":                                    # 5–15 микро-бульков с задержками 10–25 мс + всплеск
            k = int(5 + 10 * p); tt = t
            for j in range(k):
                tt += rng.uniform(0.010, 0.025); xx = float(np.clip(x + rng.normal(0, 0.25), -1, 1))
                put(bubble(int(rng.integers(300, 901)), int(rng.integers(35, 61)), int(rng.integers(50, 81))), tt, xx, z, 0.22)
            put(splash(int(rng.integers(0, 4))), t, x, z, 0.18 + 0.12 * p)
    ev_ = np.abs(L) + np.abs(R)                                   # огибающая событий → фон уступает ударам и делениям
    env = sosfilt(butter(1, 8, "lowpass", fs=SR, output="sos"), ev_); ref = np.percentile(env[env > 1e-6], 90) if (env > 1e-6).any() else 1.0
    duck = 1 - 0.45 * np.clip(env / (ref + 1e-9), 0, 1)
    lp = butter(2, 1800, "lowpass", fs=SR, output="sos"); BL = sosfilt(lp, BL) * duck * 0.75; BR = sosfilt(lp, BR) * duck * 0.75
    L += BL; R += BR; sendL += BL * 0.5; sendR += BR * 0.5
    if pl: irl, irr = SP.ir2(11, SP.PACKS[PACK['name']]['ir']), SP.ir2(23, SP.PACKS[PACK['name']]['ir'])
    else: irl, irr = _ir(11), _ir(23)
    wl = fftconvolve(sendL, irl)[:n]; wr = fftconvolve(sendR, irr)[:n]     # разные хвосты слева/справа = ширина
    L = L * (1 - wet) + wl * wet * 2.2; R = R * (1 - wet) + wr * wet * 2.2
    st = np.stack([L, R], 1)[: int(sec * SR)]
    rms = np.sqrt((st ** 2).mean()) + 1e-9; st = np.tanh(st / rms * 0.12) / 0.12 * rms        # мягкий лимитер
    pk = np.abs(st).max()
    return st * (0.891 / pk) if pk > 0 else st                      # нормализация до −1 dBFS


def write_wav(path, st):
    import wave
    a = (np.clip(st, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(a.tobytes())
