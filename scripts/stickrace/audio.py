"""Procedural SFX (numpy) mixed from a Scene's event lists and written with the wave module."""
import math
import wave

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
_rng = np.random.default_rng(11)


def tv(d):
    return np.arange(int(d * SR)) / SR


def noise(d):
    return _rng.uniform(-1, 1, int(d * SR))


def _f(x, kind, fc, order=2):
    return sosfilt(butter(order, fc, kind, fs=SR, output='sos'), x)


def lp(x, fc):
    return _f(x, 'low', fc)


def hp(x, fc):
    return _f(x, 'high', fc)


def bp(x, lo, hi):
    return _f(x, 'band', [lo, hi])


def env(d, tau, att=0.003):
    t = tv(d)
    return np.minimum(1.0, t / att) * np.exp(-t / tau)


def sweep(f0, f1, d, shape='exp'):
    t = tv(d)
    f = f0 * (f1 / f0) ** (t / d) if shape == 'exp' else f0 + (f1 - f0) * t / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def partials(freqs, taus, d, amps=None):
    t = tv(d)
    out = np.zeros_like(t)
    for i, (f, tau) in enumerate(zip(freqs, taus)):
        a = 1.0 if amps is None else amps[i]
        out += a * np.sin(2 * np.pi * f * t + i) * np.exp(-t / tau)
    return out


def fade(x, fi=0.03, fo=0.08):
    n = len(x)
    a, b = min(n, int(fi * SR)), min(n, int(fo * SR))
    x = x.copy()
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if b:
        x[-b:] *= np.linspace(1, 0, b)
    return x


def norm(x, peak=1.0):
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak


# ---------------------------------------------------------------- one-shots
def s_sub():
    d = 1.6
    return norm(sweep(72, 26, d) * env(d, 0.5) + 0.4 * lp(noise(d), 180) * env(d, 0.08))


def s_hit():
    d = 1.8
    return norm(sweep(60, 24, d) * env(d, 0.6) + 0.5 * lp(noise(d), 900) * env(d, 0.25) +
                0.2 * hp(noise(d), 3000) * env(d, 0.5))


def s_thud():
    d = 0.4
    return norm(sweep(110, 50, d) * env(d, 0.1) + 0.6 * lp(noise(d), 300) * env(d, 0.06))


def s_land():
    return 0.6 * s_thud()


def s_bonk():
    d = 0.5
    t = sweep(560, 300, d) + 0.5 * sweep(1350, 760, d) + 0.25 * sweep(2300, 1300, d)
    return norm(t * env(d, 0.12) + 0.5 * bp(noise(d), 800, 3000) * env(d, 0.012))


def s_metal():
    d = 1.2
    return norm(partials([430, 1093, 1780, 2610, 3320], [0.6, 0.45, 0.3, 0.2, 0.15], d,
                         [1, 0.7, 0.5, 0.35, 0.25]) + 0.5 * hp(noise(d), 2000) * env(d, 0.01))


def s_clank():
    d = 0.6
    th = s_thud()
    return norm(0.7 * partials([380, 950, 1570, 2480], [0.18, 0.12, 0.09, 0.06], d) +
                np.pad(th, (0, int(d * SR) - len(th))))


def s_piston():
    d = 0.5
    hiss = bp(noise(d), 2500, 9000) * np.exp(-((tv(d) - 0.05) / 0.05) ** 2)
    return norm(0.5 * hiss + s_clank()[:int(d * SR)])


def s_press():
    d = 1.0
    return norm(s_metal()[:int(d * SR)] * 0.6 + np.pad(s_thud(), (0, int(d * SR) - len(s_thud()))) +
                0.5 * lp(noise(d), 400) * env(d, 0.25))


def s_squish():
    d = 0.4
    t = tv(d)
    return norm(lp(noise(d), 500) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) * env(d, 0.15))


def s_zap():
    d = 0.6
    t = tv(d)
    buzz = np.sign(np.sin(2 * np.pi * 95 * t)) * (0.5 + 0.5 * lp(noise(d), 30) * 4)
    gate = (lp(noise(d), 40) > -0.02).astype(float)
    crack = bp(noise(d), 1500, 9000) * gate
    return norm((0.5 * lp(buzz, 3000) + crack) * env(d, 0.25))


def s_zap_s():
    d = 0.25
    return norm(s_zap()[:int(d * SR)] * env(d, 0.08))


def s_boom(d=2.4):
    n = noise(d)
    out = lp(n, 3000) * env(d, 0.12) + lp(n, 700) * env(d, 0.5) + 1.2 * lp(n, 150) * env(d, 1.0)
    return norm(out + 0.8 * sweep(55, 30, d) * env(d, 0.9))


def s_boom_s():
    return 0.7 * s_boom(1.0)


def s_crash():
    d = 0.9
    out = np.zeros(int(d * SR))
    for i in range(14):
        st = int(_rng.uniform(0, 0.45) * SR)
        gd = _rng.uniform(0.04, 0.14)
        g = bp(noise(gd), _rng.uniform(300, 900), _rng.uniform(1500, 4000)) * env(gd, gd / 3)
        out[st:st + len(g)] += g[:len(out) - st] * _rng.uniform(0.4, 1.0)
    th = s_thud()
    out[:len(th)] += th
    return norm(out)


def s_boing():
    d = 0.8
    t = tv(d)
    f = 170 + 240 * t / d + 80 * np.sin(2 * np.pi * 13 * t) * np.exp(-t / 0.3)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return norm((np.sin(ph) + 0.3 * np.sin(2 * ph)) * env(d, 0.35))


def s_whoosh():
    d = 0.6
    t = tv(d)
    g = np.exp(-((t - 0.25) / 0.12) ** 2)
    return norm(bp(noise(d), 300, 3500) * g)


def s_teleport():
    d = 0.5
    z = s_zap_s()
    return norm(sweep(300, 3200, d) * env(d, 0.2) * 0.6 + np.pad(z, (0, int(d * SR) - len(z))))


def s_charge():
    d = 0.7
    t = tv(d)
    return norm(sweep(200, 1400, d) * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * t)) * np.minimum(1, t / 0.6))


def s_portal():
    d = 1.4
    t = tv(d)
    sh = sum(np.sin(2 * np.pi * f * t) for f in (440, 554, 659, 880)) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))
    w = bp(noise(d), 200, 2500) * np.exp(-((t - 0.3) / 0.2) ** 2)
    return norm(0.25 * sh * np.minimum(1, t / 0.15) * np.exp(-t / 0.7) + w)


def s_squeak():
    d = 0.22
    t = tv(d)
    f = 900 + 1700 * t / d + 120 * np.sin(2 * np.pi * 30 * t)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.12, 0.01))


def s_pop():
    d = 0.08
    return norm(sweep(900, 450, d) * env(d, 0.03))


def s_ding():
    d = 1.6
    return norm(partials([1320, 2650, 3560, 5280], [0.9, 0.5, 0.35, 0.2], d, [1, 0.5, 0.35, 0.2]))


def s_chime():
    d = 1.4
    out = np.zeros(int(d * SR))
    for i, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0)):
        st = int(i * 0.07 * SR)
        x = partials([f, 2 * f], [0.5, 0.25], d - i * 0.07, [1, 0.3])
        out[st:st + len(x)] += x
    return norm(out)


def s_victory():
    d = 2.2
    t = tv(d)
    out = np.zeros_like(t)
    for f in (523.25, 659.25, 783.99, 1046.5):
        for h in range(1, 6):
            out += np.sin(2 * np.pi * f * h * t) / (h * h)
    out *= np.minimum(1, t / 0.01) * np.exp(-t / 0.9)
    arp = np.zeros_like(t)
    for i, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0, 2637.0)):
        st = int((0.05 + i * 0.06) * SR)
        x = partials([f], [0.3], d - st / SR)
        arp[st:st + len(x)] += x[:len(arp) - st]
    return norm(out + 0.6 * arp)


def s_buzzer():
    d = 0.6
    t = tv(d)
    tone = np.sign(np.sin(2 * np.pi * 150 * t)) + np.sign(np.sin(2 * np.pi * 157 * t))
    gate = ((t % 0.3) < 0.22).astype(float)
    return norm(lp(tone, 2200) * gate * np.exp(-t / 1.0))


def s_beep():
    d = 0.07
    return norm(np.sin(2 * np.pi * 1900 * tv(d)) * env(d, 0.05, 0.002))


def s_chirp():
    d = 0.1
    return norm(sweep(1200, 2600, d) * env(d, 0.06))


def s_clink():
    d = 0.35
    return norm(partials([1800, 3100, 4700], [0.1, 0.07, 0.05], d) + 0.6 * lp(noise(d), 1500) * env(d, 0.06))


def s_click():
    d = 0.12
    return norm(bp(noise(d), 1500, 6000) * env(d, 0.01) + 0.5 * np.sin(2 * np.pi * 800 * tv(d)) * env(d, 0.03))


def s_fall():
    d = 0.75
    return norm(sweep(1800, 500, d) * np.minimum(1, tv(d) / 0.05) * np.exp(-tv(d) / 0.8))


def s_snap():
    d = 0.4
    return norm(hp(noise(d), 1500) * env(d, 0.03) + 0.6 * np.pad(s_thud(), (0, 0))[:int(d * SR)])


def s_riser():
    d = 0.95
    t = tv(d)
    return norm(hp(noise(d), 2000) * (t / d) ** 2 + 0.4 * sweep(200, 1500, d) * (t / d) ** 2)


def s_heart():
    d = 0.4
    t = tv(d)
    beat = np.sin(2 * np.pi * 58 * t) * (np.exp(-t / 0.05) + 0.7 * np.exp(-np.maximum(0, t - 0.16) / 0.05) * (t > 0.16))
    return norm(lp(beat, 200))


def s_step():
    d = 0.08
    return norm(lp(noise(d), 500) * env(d, 0.02) + 0.6 * np.sin(2 * np.pi * 90 * tv(d)) * env(d, 0.03))


def s_tick():
    d = 0.03
    return norm(hp(noise(d), 6000) * env(d, 0.008))


def s_pulse():
    d = 0.25
    return norm(sweep(70, 45, d) * env(d, 0.08))


def s_slide_door():
    d = 0.5
    return norm(lp(noise(d), 900) * np.minimum(1, tv(d) / 0.05) * np.exp(-tv(d) / 0.3) + 0.4 * s_clank()[:int(d * SR)])


def s_scrape():
    return s_slide(0.35)


ONE = {k[2:]: v for k, v in globals().items() if k.startswith('s_') and callable(v)}


# ---------------------------------------------------------------- beds (length-dependent)
def s_slide(d):
    return fade(lp(noise(d), 700) * 0.8)


def b_rocket(d):
    t = tv(d)
    n = noise(d)
    sput = 0.55 + 0.45 * (lp(noise(d), 12) * 6 > -0.3)
    late = np.where(t > 3.6, 0.45 + 0.55 * (np.sin(2 * np.pi * 9 * t) > -0.2), 1.0)
    return fade(norm((lp(n, 900) + 0.6 * bp(n, 80, 300)) * sput * late))


def b_crackle(d):
    n = noise(d)
    g = (np.abs(lp(noise(d), 60)) > 0.012).astype(float)
    return fade(norm(bp(n, 2000, 9000) * g))


def b_hum(d):
    t = tv(d)
    x = sum(np.sin(2 * np.pi * 120 * h * t) / h for h in range(1, 6))
    return fade(norm(x * (0.8 + 0.2 * np.sin(2 * np.pi * 25 * t))), 0.3, 0.3)


def b_scribble(d):
    t = tv(d)
    g = (np.sin(2 * np.pi * 11 * t) > 0.2).astype(float) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.1 * t) ** 2)
    return fade(norm(bp(noise(d), 3000, 9000) * lp(g, 60)))


def b_flame(d):
    n = noise(d)
    cr = (np.abs(lp(noise(d), 80)) > 0.015).astype(float)
    return fade(norm(lp(n, 1100) + 0.4 * hp(n, 3000) * cr), 0.3, 0.4)


def b_sizzle(d):
    n = noise(d)
    return fade(norm(hp(n, 2500) * (0.5 + 0.5 * (lp(noise(d), 40) * 8 > 0))))


def b_saw(d):
    t = tv(d)
    f = 1650 + 40 * np.sin(2 * np.pi * 7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1.0) - 1
    return fade(norm(lp(saw, 5000) + 0.4 * hp(noise(d), 4000)), 0.1, 0.5)


def b_hover(d):
    t = tv(d)
    return fade(norm((np.sin(2 * np.pi * 160 * t) + 0.5 * np.sin(2 * np.pi * 321 * t)) *
                     (0.7 + 0.3 * np.sin(2 * np.pi * 4 * t)) + 0.15 * bp(noise(d), 400, 1800)))


def b_scrape(d):
    t = tv(d)
    return fade(norm(lp(noise(d), 600) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 1.6 * t)))))


def b_rumble(d):
    t = tv(d)
    return fade(norm(lp(noise(d), 300) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3 * t)))))


def b_portal_hum(d):
    t = tv(d)
    x = np.sin(2 * np.pi * 70 * t) + 0.6 * np.sin(2 * np.pi * 105 * t + np.sin(2 * np.pi * 0.7 * t))
    return fade(norm(x * (0.8 + 0.2 * np.sin(2 * np.pi * 1.3 * t)) + 0.2 * bp(noise(d), 500, 2000)), 0.2, 0.3)


def b_whistle(d):
    notes = [(784, .25), (880, .25), (988, .5), (784, .25), (659, .5), (0, .25), (698, .25), (784, .25), (880, .5),
             (784, .25), (659, .25), (587, .5), (0, .25)]
    out = []
    i = 0
    while sum(len(o) for o in out) < d * SR:
        f, nd = notes[i % len(notes)]
        t = tv(nd)
        if f:
            x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.012 * np.sin(2 * np.pi * 6 * t))) / SR)
            x = fade(x * (0.9 + 0.1 * hp(noise(nd), 3000)), 0.02, 0.05)
        else:
            x = np.zeros_like(t)
        out.append(x)
        i += 1
    return fade(np.concatenate(out)[:int(d * SR)])


BED = {k[2:]: v for k, v in globals().items() if k.startswith('b_') and callable(v)}
BED['slide'] = s_slide
_cache = {}


def one(name):
    if name not in _cache:
        _cache[name] = ONE[name]().astype(np.float64)
    return _cache[name]


def build(scene, steps, path):
    n = int(round(scene.dur * SR))
    L = np.zeros(n)
    R = np.zeros(n)

    def put(x, t, g, xpos=960.0):
        i = int(round(t * SR))
        if i >= n or i < 0:
            return
        j = min(n, i + len(x))
        pan = max(-0.8, min(0.8, (xpos - 960.0) / 960.0))
        a = (pan + 1) * math.pi / 4
        L[i:j] += x[:j - i] * g * math.cos(a)
        R[i:j] += x[:j - i] * g * math.sin(a)

    for t, name, g, x in scene.sfx:
        put(one(name), t, g, x)
    for t0, t1, name, g in scene.beds:
        put(BED[name](t1 - t0), t0, g)
    heavy = {'march': 0.2, 'stomp': 0.22, 'carry': 0.2, 'push': 0.2, 'limp': 0.16, 'headbutt': 0.2}
    for t, x, kind, ti in steps:
        if t < scene.end_t:
            put(one('step'), t, heavy.get(kind, 0.11), x)
    t = 0.0
    while t < scene.end_t - 0.05:
        put(one('tick'), t, 0.05)
        if abs(t * 2 - round(t * 2)) < 1e-6 and int(round(t * 2)) % 2 == 0:
            put(one('pulse'), t, 0.12)
        t += 0.25
    mix = np.stack([L, R], axis=1)
    mix = np.tanh(1.3 * mix) / np.tanh(1.3)
    mix = mix / (np.max(np.abs(mix)) or 1.0) * 0.89
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path
