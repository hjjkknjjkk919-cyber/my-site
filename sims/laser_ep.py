"""Ролик «лазерная пила + гибриды»: каркас механик, свои звуки на каждую, рендер и превью.
python3 laser_ep.py preview <out.jpg> <name> [t1,t2,...]   — кадры одной механики коллажем
python3 laser_ep.py render <name> <outdir>                — одна механика в mp4+wav"""
import math, sys, io
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.spatial import cKDTree
import s2d as S
import build_long as BL

W, H, FPS = 1920, 1080, 60
SR = S.SR
C = np.array([960.0, 540.0]); R0 = 430.0
F_BOLD = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"   # красивый моноширинный шрифт
S.F_BOLD = F_BOLD
_FONTS = {}


def font(sz):
    if sz not in _FONTS: _FONTS[sz] = ImageFont.truetype(F_BOLD, sz)
    return _FONTS[sz]


def hsv(h, s=0.85, v=1.0):
    h = (h % 1.0) * 6; i = int(h); f = h - i; p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    r, g, b = [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i % 6]
    return (int(r * 255), int(g * 255), int(b * 255))


@lru_cache(None)
def gloss(col, dd, glow=0.0):
    """Глянцевый шарик своего цвета: мягкий блик сверху-слева, тёмная кромка, по желанию — свечение."""
    dd = max(3, int(dd)); pad = int(dd * glow * 0.6) + 1; N = dd + 2 * pad; s = 4; M = N * s
    yy, xx = (np.mgrid[0:M, 0:M] + 0.5) / s - N / 2; rr = np.hypot(xx, yy) / (dd / 2)
    c = np.array(col, float)
    a = np.clip((1 - rr) * dd * 0.5, 0, 1)
    hl = np.exp(-((xx + dd * 0.18) ** 2 + (yy + dd * 0.2) ** 2) / (dd * 0.16) ** 2)
    rgb = c * (1 - 0.35 * np.clip((rr - 0.6) / 0.4, 0, 1))[..., None] + (255 - c) * 0.75 * hl[..., None]
    out = np.dstack([rgb, a * 255])
    if glow:
        ga = np.clip(1 - (rr - 1) / (glow * 1.2), 0, 1) ** 2 * (rr >= 1) * 110
        out[..., 3] = np.maximum(out[..., 3], ga); m = rr >= 1; out[m, :3] = c
    im = Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA").resize((N, N), Image.LANCZOS)
    return im


def blit(im, spr, x, y):
    w = spr.size[0]; im.alpha_composite(spr, (int(round(x - w / 2)), int(round(y - w / 2))))


@lru_cache(None)
def glow_dot(col, rad):
    n = int(rad * 4) + 2; yy, xx = np.mgrid[0:n, 0:n] - n / 2; rr = np.hypot(xx, yy) / rad
    a = np.clip(np.exp(-rr * rr * 1.6), 0, 1) * 255
    return Image.fromarray(np.dstack([np.broadcast_to(np.array(col, np.uint8), (n, n, 3)), a.astype(np.uint8)]), "RGBA")


def stamp(im, txt, t, t0, xy=(960, 540), size=120, col=(255, 214, 10)):
    """Крупная жёлтая надпись с чёрной обводкой и «пружинкой» появления."""
    u = t - t0
    if u < 0 or u > 1.6: return
    k = min(1.0, u / 0.18); sc = 1.25 - 0.25 * k + 0.06 * math.sin(min(u, 0.6) * 20) * (1 - k)
    a = int(255 * min(1.0, (1.6 - u) / 0.3))
    f = font(int(size * sc)); d = ImageDraw.Draw(im, "RGBA"); tw = d.textlength(txt, font=f)
    d.text((xy[0] - tw / 2, xy[1] - size * sc * 0.6), txt, font=f, fill=col + (a,), stroke_width=max(6, size // 14), stroke_fill=(0, 0, 0, a))


# ---------------- частицы и шары ----------------
class Balls:
    """Шары с гравитацией: столкновения (cKDTree), круг или прямоугольник-контейнер."""

    def __init__(self, g=1100.0, R=R0, c=C, e=0.35, ew=0.45, rect=None, drag=0.0):
        self.p = np.zeros((0, 2)); self.v = np.zeros((0, 2)); self.r = np.zeros(0); self.k = np.zeros(0, int)
        self.g, self.R, self.c, self.e, self.ew, self.rect, self.drag = g, R, np.array(c, float), e, ew, rect, drag
        self.imp = []                                   # (сила удара) за шаг — для звука

    def add(self, p, v, r, k=0):
        p = np.atleast_2d(np.asarray(p, float)); n = len(p)
        self.p = np.vstack([self.p, p]); self.v = np.vstack([self.v, np.broadcast_to(np.asarray(v, float), (n, 2))])
        self.r = np.r_[self.r, np.broadcast_to(r, n)]; self.k = np.r_[self.k, np.broadcast_to(k, n)].astype(int)

    def keep(self, m):
        self.p, self.v, self.r, self.k = self.p[m], self.v[m], self.r[m], self.k[m]

    def step(self, dt):
        n = len(self.p); self.imp = []
        if not n: return
        self.v[:, 1] += self.g * dt
        if self.drag: self.v *= (1 - self.drag * dt)
        self.p += self.v * dt
        if n > 1:
            pr = cKDTree(self.p).query_pairs(2 * self.r.max(), output_type="ndarray")
            if len(pr):
                i, j = pr[:, 0], pr[:, 1]; d = self.p[j] - self.p[i]; dist = np.hypot(d[:, 0], d[:, 1]) + 1e-9
                ov = self.r[i] + self.r[j] - dist; m = ov > 0
                if m.any():
                    i, j, d, dist, ov = i[m], j[m], d[m], dist[m], ov[m]; nn = d / dist[:, None]
                    corr = nn * (ov * 0.5)[:, None]; np.add.at(self.p, i, -corr); np.add.at(self.p, j, corr)
                    vn = np.einsum("ij,ij->i", self.v[j] - self.v[i], nn); mm = vn < 0
                    imp = (-(1 + self.e) * vn * mm * 0.5)[:, None] * nn
                    np.add.at(self.v, i, -imp); np.add.at(self.v, j, imp)
                    self.imp += list(-vn[mm])
        if self.rect is not None:
            x0, y0, x1, y1 = self.rect
            for ax, lo, hi in ((0, x0, x1), (1, y0, y1)):
                a = self.p[:, ax] - self.r < lo; b = self.p[:, ax] + self.r > hi
                if a.any(): self.imp += list(np.abs(self.v[a, ax])); self.p[a, ax] = lo + self.r[a]; self.v[a, ax] = np.abs(self.v[a, ax]) * self.ew
                if b.any() and not (ax == 1 and getattr(self, "open_top", False) and False):
                    self.imp += list(np.abs(self.v[b, ax])); self.p[b, ax] = hi - self.r[b]; self.v[b, ax] = -np.abs(self.v[b, ax]) * self.ew
        elif self.R:
            d = self.p - self.c; dist = np.hypot(d[:, 0], d[:, 1]) + 1e-9; out = dist + self.r > self.R
            if out.any():
                nn = d[out] / dist[out, None]; self.p[out] = self.c + nn * (self.R - self.r[out, None])
                vn = np.einsum("ij,ij->i", self.v[out], nn); vv = self.v[out]
                vv -= ((1 + self.ew) * np.maximum(vn, 0))[:, None] * nn; self.v[out] = vv; self.imp += list(np.maximum(vn, 0))


class Sparks:
    def __init__(self, g=900.0): self.a = np.zeros((0, 7)); self.g = g          # x y vx vy t0 life hue

    def burst(self, x, y, n, sp, t, life=0.5, hue=None, rng=np.random, up=0.0):
        a = rng.uniform(0, 2 * np.pi, n); s = rng.uniform(0.3, 1, n) * sp
        h = rng.uniform(0, 1, n) if hue is None else np.full(n, hue)
        self.a = np.vstack([self.a, np.c_[np.full(n, x), np.full(n, y), np.cos(a) * s, np.sin(a) * s - up, np.full(n, t), np.full(n, life) * rng.uniform(0.6, 1.2, n), h]])

    def update(self, t, dt):
        if not len(self.a): return
        self.a[:, 3] += self.g * dt; self.a[:, 0:2] += self.a[:, 2:4] * dt; self.a = self.a[t - self.a[:, 4] < self.a[:, 5]]

    def draw(self, d, t, w=3, sat=0.8, cols=None):
        for x, y, vx, vy, t0, life, h in self.a:
            u = (t - t0) / life; al = int(255 * (1 - u))
            col = hsv(h, sat) if cols is None else cols
            d.line((x, y, x - vx * 0.018, y - vy * 0.018), fill=col + (al,), width=w)


# ---------------- звуки (у каждой механики свой) ----------------
_rng = np.random.default_rng(11)


def _env(n, a, dec):
    t = np.arange(n) / SR; return (1 - np.exp(-t / max(a, 1e-4))) * np.exp(-t / dec)


def _bp(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)


def _lp(x, f):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, f, fs=SR, output="sos"), x)


PENT = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26, 28, 31]


def _pf(base, q): return base * 2 ** (PENT[int(q) % len(PENT)] / 12)


@lru_cache(None)
def snd(kind, q=0):
    """Нежные звуки: мягкая атака (1–15 мс), пентатоника, без резких щелчков. kind — тип, q — высота/вариант."""
    r = np.random.default_rng(100 + int(q)); t = lambda s: np.arange(int(s * SR)) / SR
    if kind == "tink":                         # стеклянный колокольчик «тыньк»
        f = _pf(1046, q); tt = t(0.6)
        return sum(np.sin(2 * np.pi * f * m * tt) * a for m, a in ((1, 1), (2.0, 0.12), (3.0, 0.04))) * _env(len(tt), 0.003, 0.16) * 0.32
    if kind == "pam":                          # мягкое сухое «пам»: войлочный молоточек
        tt = t(0.2); f = _pf(196, q) * (1 + 0.25 * np.exp(-tt / 0.012))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.15 * np.sin(4 * np.pi * np.cumsum(f) / SR)
        return _lp(x * _env(len(tt), 0.003, 0.05) + _lp(r.normal(0, 1, len(tt)), 1200) * _env(len(tt), 0.002, 0.01) * 0.3, 2500) * 0.55
    if kind == "puh":                          # «пух»: тёплый выдох
        tt = t(0.35); return _lp(r.normal(0, 1, len(tt)), 450 + 30 * (q % 8)) * _env(len(tt), 0.018, 0.08) * 1.4
    if kind == "bloop":                        # пузырёк
        tt = t(0.25); f0 = _pf(262, q)
        return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.6 * (1 - np.exp(-tt / 0.04)))) / SR) * _env(len(tt), 0.004, 0.07) * 0.6
    if kind == "brush":                        # шорох кисти
        tt = t(0.28); return _bp(r.normal(0, 1, len(tt)), 1200, 3500) * np.sin(np.pi * tt / tt[-1]) ** 2 * 0.22
    if kind == "wrap":                         # пузырчатая плёнка, но мягкая
        tt = t(0.08); f = 900 * 2 ** ((q % 12) / 24)
        return _lp(_bp(r.normal(0, 1, len(tt)), 700, 3000) * _env(len(tt), 0.0006, 0.006) * 1.1 + np.sin(2 * np.pi * f * tt) * _env(len(tt), 0.001, 0.02) * 0.5, 3200) * 0.6
    if kind == "chime":                        # звёздный колокольчик
        f = _pf(784, q); tt = t(1.3)
        return sum(np.sin(2 * np.pi * f * m * tt) * a for m, a in ((1, 1), (2.0, 0.15), (3.01, 0.06))) * _env(len(tt), 0.004, 0.5) * 0.3
    if kind == "note":                         # маримба (ноты мелодии)
        return S.note(60 + q) * 0.7
    if kind == "clack":                        # домино: деревянное «ток» калимбы
        tt = t(0.12); f = _pf(523, q)
        return _lp(np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 2.4 * tt), 3000) * _env(len(tt), 0.0012, 0.03) * 0.5
    if kind == "click":                        # топливо в ракете: калимба
        tt = t(0.4); f = _pf(659, q)
        return (np.sin(2 * np.pi * f * tt) + 0.12 * np.sin(2 * np.pi * f * 5.1 * tt) * np.exp(-tt / 0.02)) * _env(len(tt), 0.002, 0.12) * 0.35
    if kind == "tyk":                          # мягкий деревянный «тык»
        tt = t(0.1); f = _pf(392, q)
        return _lp(np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 3 * tt), 2200) * _env(len(tt), 0.0015, 0.035) * 0.55
    if kind == "tick":                         # сортировка: музыкальная шкатулка
        tt = t(0.5); f = _pf(1046, q)
        return (np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(2 * np.pi * f * 3 * tt) * np.exp(-tt / 0.05)) * _env(len(tt), 0.002, 0.14) * 0.25
    if kind == "plip":
        return S.plip(72 + q) * 0.5
    if kind == "squish":                       # граната: мягкий «чвяк»
        tt = t(0.3); f = 300 * np.exp(-tt / 0.08) + 110
        return _lp(_lp(r.normal(0, 1, len(tt)), 800) * 0.7 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5, 1500) * _env(len(tt), 0.006, 0.07) * 0.8
    if kind == "whoosh":
        tt = t(1.4); u = tt / tt[-1]
        return _bp(r.normal(0, 1, len(tt)), 200, 1500) * np.sin(np.pi * u) ** 2 * 0.5
    if kind == "crunch":                       # материал рассыпается: каскад стеклянных колокольчиков
        out = np.zeros(int(1.4 * SR))
        for k in range(9):
            x = snd("tink", (k * 3 + int(q)) % 14); i = int(k * 0.07 * SR); out[i:i + len(x)] += x[: len(out) - i] * (1 - k * 0.07)
        return out + _lp(r.normal(0, 1, len(out)), 700) * _env(len(out), 0.01, 0.12) * 0.25
    if kind == "boom":                         # мягкий низкий «бум»
        tt = t(1.0); return _lp(np.sin(2 * np.pi * np.cumsum(70 + 50 * np.exp(-tt * 10)) / SR), 300) * _env(len(tt), 0.01, 0.3) * 0.7
    if kind == "ding":                         # финиш: мягкий аккорд арпеджио
        out = np.zeros(int(1.6 * SR))
        for k, m in enumerate((72, 76, 79, 84)):
            x = S.note(m) * 0.3; i = int(k * 0.06 * SR); out[i:i + len(x)] += x[: len(out) - i]
        return out
    raise KeyError(kind)


def laser_bed(n, contact, ign=0.0):
    """Звук лазерной пилы: гул «светового меча» + шипение реза по силе контакта (contact — по кадрам)."""
    t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(96 * (1 + 0.03 * np.sin(t * 2.3))) / SR
    hum = sum(np.sin(k * ph + 0.3 * k) / k ** 1.25 for k in range(1, 12)); hum = _lp(hum, 900) * 0.16
    on = np.clip((t - ign) / 0.08, 0, 1)
    ignite = _bp(_rng.normal(0, 1, n), 1800, 6000) * np.exp(-np.maximum(0, t - ign) / 0.18) * (t >= ign) * 0.2
    c = np.interp(t, np.arange(len(contact)) / FPS, contact)
    sizzle = _lp(_bp(_rng.normal(0, 1, n), 1200, 5000), 4000) * _lp(c, 12).clip(0, 1) * 0.16
    return hum * on + ignite + sizzle


def mix(sec, events, beds=()):
    """События (t, kind, q, gain) с ограничением плотности: не больше 2 одинаковых за 30 мс."""
    n = int(sec * SR) + SR; out = np.zeros(n); last = {}
    for t, kind, q, g in sorted(events, key=lambda e: e[0]):
        key = kind; tl = last.get(key, [])
        tl = [x for x in tl if t - x < 0.06]
        if len(tl) >= 2: continue
        last[key] = tl + [t]
        s = snd(kind, int(q)); i = int(t * SR)
        if i >= n: continue
        out[i:i + len(s)] += s[: n - i] * g * (0.75 + 0.25 * _rng.random())
    for b in beds: out[:len(b)] += b[:n]
    from scipy.signal import fftconvolve
    tt = np.arange(int(0.9 * SR)) / SR; ir = _lp(_rng.normal(0, 1, len(tt)), 3500) * np.exp(-tt / 0.22); ir /= np.sqrt((ir ** 2).sum())
    out = _lp(out + fftconvolve(out, ir)[:n] * 0.35, 9000)            # мягкий зал + срез резких верхов
    return out[: int(sec * SR)]


# ---------------- каркас механики ----------------
class Mech:
    q = [["?"]]; label = "SCORE"; dur = 28.0; sub = 4; wm = (960, 1052)

    def __init__(self, seed=1):
        self.rng = np.random.default_rng(seed); self.t = 0.0; self.ev = []; self.end = None; self.fx = Sparks()

    def sound(self, kind, q=0, g=1.0): self.ev.append((self.t, kind, q, g))

    def step(self, dt): pass

    def frame(self, t): self.fx.update(t, 1 / FPS)

    def draw(self, im, d, t): pass

    def value(self): return 0

    def beds(self, n): return []


REG = {}
LAST = {}


def reg(name):
    def f(cls): REG[name] = cls; return cls
    return f


def run(name, outdir=None, preview=None, seed=1, audio_only=False):
    sim = REG[name](seed)
    bg, tx = S.make_layers(sim.q, sim.wm); sim.hud_xy = tx.hud_xy
    base = bg.convert("RGBA")
    ff = None if (preview or audio_only) else BL.ffmpeg_video(Path(outdir) / f"{name}.mp4")
    pv = sorted(preview or []); frames = {}; fi = 0
    while True:
        t = fi / FPS; sim.t = t
        for _ in range(sim.sub):
            sim.step(1 / FPS / sim.sub); sim.t += 1 / FPS / sim.sub
        sim.t = t; sim.frame(t)
        tend = sim.end if sim.end is not None else sim.dur
        keep = preview is None or any(abs(t - x) < 0.5 / FPS for x in pv)
        if keep and not audio_only:
            im = base.copy(); im._blend = True; d = ImageDraw.Draw(im, "RGBA"); sim.draw(im, d, t)
            if hasattr(sim, "cam"): z, cc = sim.cam(t); im = S._zoom(im, z, cc); im._blend = True
            im.alpha_composite(tx); d = ImageDraw.Draw(im, "RGBA")
            v = sim.value()
            if v is not None:
                lab = sim.label; sep = "  " if lab.isupper() else ": "; txt = f"{lab}{sep}{v:,}" if isinstance(v, (int, np.integer)) else f"{lab}{sep}{v}"
                sz = 50
                while sz > 26 and d.textlength(txt, font=font(sz)) > 430: sz -= 2       # счётчик всегда влезает в колонку
                S.draw_hud(d, v, lab, sim.hud_xy, sz, getattr(sim, "hud_col", (255, 255, 255)))
            if hasattr(sim, "overlay"): sim.overlay(im, t)
            fade = min(1.0, t / 0.25, max(0.0, (tend - t) / 0.3))
            if fade < 1: im = Image.blend(Image.new("RGBA", im.size, (0, 0, 0, 255)), im, fade)
            rgb = im.convert("RGB")
            if preview: frames[round(t, 2)] = rgb
            else: ff.stdin.write(rgb.tobytes())
        fi += 1
        if t >= tend or (preview and t > pv[-1]): break
    sec = fi / FPS; LAST[name] = sim
    if preview: return frames, sim
    if ff: ff.stdin.close(); ff.wait()
    n = int(sec * SR); a = mix(sec, sim.ev, sim.beds(n))
    rms = np.sqrt((a ** 2).mean()) or 1; a = np.tanh(a / rms * 0.07 / 0.8) * 0.8
    BL.write_wav(Path(outdir) / f"{name}.wav", a)
    return sec, sim.value()


def preview(out, name, times):
    frames, sim = run(name, preview=times)
    ks = sorted(frames); tw, th = 600, 338
    sheet = Image.new("RGB", (2 * tw, ((len(ks) + 1) // 2) * th))
    for i, k in enumerate(ks):
        fr = frames[k].resize((tw, th), Image.LANCZOS); ImageDraw.Draw(fr).text((8, 6), f"{name} {k:.1f}s", fill=(255, 255, 0))
        sheet.paste(fr, ((i % 2) * tw, (i // 2) * th))
    sheet.save(out, quality=75); print(name, "value:", sim.value(), "events:", len(sim.ev))


import mech_saw, mech_a, mech_b  # noqa: E402,F401  (регистрация механик)

if __name__ == "__main__":
    import laser_ep as L                              # реестр механик живёт в модуле, не в __main__
    if sys.argv[1] == "preview":
        L.preview(sys.argv[2], sys.argv[3], [float(x) for x in (sys.argv[4] if len(sys.argv) > 4 else "1,5,10,15,20,24").split(",")])
    else:
        Path(sys.argv[3]).mkdir(parents=True, exist_ok=True); print(L.run(sys.argv[2], sys.argv[3]))
