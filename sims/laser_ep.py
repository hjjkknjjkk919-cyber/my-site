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
F_BOLD = S.F_BOLD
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


@lru_cache(None)
def snd(kind, q=0):
    """kind — тип звука, q — квантованная высота/вариант (0..11)."""
    r = np.random.default_rng(100 + q); t = lambda s: np.arange(int(s * SR)) / SR
    if kind == "tink":                         # мягкое «тыньк» стекла
        f = 2200 * 2 ** (q / 12); tt = t(0.5)
        return sum(np.sin(2 * np.pi * f * m * tt) * a for m, a in ((1, 1), (2.76, 0.35), (5.4, 0.12))) * _env(len(tt), 0.0008, 0.09) * 0.5
    if kind == "pam":                          # сухое «пам»: короткий низкий щелчок-удар
        tt = t(0.14); f = 190 * 2 ** (q / 24)
        x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.8 * np.exp(-tt / 0.01))) / SR) * _env(len(tt), 0.0005, 0.035)
        return x + _bp(r.normal(0, 1, len(tt)), 900, 3000) * _env(len(tt), 0.0002, 0.006) * 0.5
    if kind == "puh":                          # мягкое «пух»: тёплый воздушный выдох
        tt = t(0.32); x = _lp(r.normal(0, 1, len(tt)), 700 + 60 * q) * _env(len(tt), 0.02, 0.07) * 2.2
        return x + np.sin(2 * np.pi * 120 * tt) * _env(len(tt), 0.01, 0.05) * 0.3
    if kind == "bloop":                        # слияние: пузырьковое «блуп» с подъёмом высоты
        tt = t(0.22); f0 = 260 * 2 ** (q / 12)
        return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.2 * (1 - np.exp(-tt / 0.03)))) / SR) * _env(len(tt), 0.002, 0.06)
    if kind == "brush":                        # кисть: шорох ворса
        tt = t(0.18); return _bp(r.normal(0, 1, len(tt)), 2500, 7000) * np.sin(np.pi * tt / tt[-1]) * 0.5
    if kind == "wrap":                         # пузырчатая плёнка: резкий «пок» с резонансом
        tt = t(0.06); f = 1300 * 2 ** (q / 18)
        return (_bp(r.normal(0, 1, len(tt)), 1500, 8000) * _env(len(tt), 0.0001, 0.004) * 1.4
                + np.sin(2 * np.pi * f * tt) * _env(len(tt), 0.0003, 0.012) * 0.6)
    if kind == "chime":                        # колокольчик: пентатоника
        pent = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26]; f = 660 * 2 ** (pent[q % 12] / 12); tt = t(1.4)
        return sum(np.sin(2 * np.pi * f * m * tt) * a for m, a in ((1, 1), (2.0, 0.2), (3.01, 0.12), (4.2, 0.06))) * _env(len(tt), 0.001, 0.45) * 0.45
    if kind == "note":                         # мягкая маримба (ноты мелодии)
        return S.note(60 + q)
    if kind == "clack":                        # домино: деревянный «клак»
        tt = t(0.08); f = 1100 * 2 ** (q / 24)
        return (np.sin(2 * np.pi * f * tt) * 0.6 + np.sin(2 * np.pi * f * 1.58 * tt) * 0.4) * _env(len(tt), 0.0002, 0.014) + _bp(r.normal(0, 1, len(tt)), 2000, 6000) * _env(len(tt), 0.0001, 0.003) * 0.5
    if kind == "click":                        # шарик падает в бак: тихий щелчок
        tt = t(0.05); return np.sin(2 * np.pi * (1800 + 120 * q) * tt) * _env(len(tt), 0.0002, 0.008) * 0.7
    if kind == "tyk":                          # сухой «тык»
        tt = t(0.07); f = 700 * 2 ** (q / 12)
        return _lp(np.sin(2 * np.pi * f * tt) + 0.4 * r.normal(0, 1, len(tt)) * np.exp(-tt / 0.002), 4000) * _env(len(tt), 0.0002, 0.016)
    if kind == "tick":                         # сортировка: высокий тик по высоте цвета
        tt = t(0.04); return np.sin(2 * np.pi * (900 + 90 * q) * tt) * _env(len(tt), 0.0002, 0.01) * 0.6
    if kind == "plip":
        return S.plip(72 + q)
    if kind == "squish":                       # граната: сочный «чвяк»
        tt = t(0.25); f = 380 * np.exp(-tt / 0.08) + 120
        return (_lp(r.normal(0, 1, len(tt)), 1500) * 0.8 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5) * _env(len(tt), 0.003, 0.06)
    if kind == "whoosh":
        tt = t(1.4); u = tt / tt[-1]
        return _bp(r.normal(0, 1, len(tt)), 300, 3000) * np.sin(np.pi * u) ** 2 * 0.9
    if kind == "crunch":                       # материал рассыпается
        return S.glass() * 0.8 + _lp(r.normal(0, 1, int(0.9 * SR)), 900) * _env(int(0.9 * SR), 0.002, 0.15) * 0.6
    if kind == "boom":
        return S.boom()
    if kind == "ding":                         # финиш механики: светлый аккорд
        return sum(S.note(m) for m in (72, 76, 79, 84)) * 0.35
    raise KeyError(kind)


def laser_bed(n, contact, ign=0.0):
    """Звук лазерной пилы: гул «светового меча» + шипение реза по силе контакта (contact — по кадрам)."""
    t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(96 * (1 + 0.03 * np.sin(t * 2.3))) / SR
    hum = sum(np.sin(k * ph + 0.3 * k) / k ** 1.25 for k in range(1, 12)); hum = _lp(hum, 1500) * 0.32
    on = np.clip((t - ign) / 0.08, 0, 1)
    ignite = _bp(_rng.normal(0, 1, n), 1800, 6000) * np.exp(-np.maximum(0, t - ign) / 0.18) * (t >= ign) * 0.5
    c = np.interp(t, np.arange(len(contact)) / FPS, contact)
    sizzle = _bp(_rng.normal(0, 1, n), 2500, 9000) * (0.2 + 0.8 * _lp(c, 20).clip(0, 1)) * c.clip(0, 1) * 0.55
    return hum * on + ignite + sizzle


def mix(sec, events, beds=()):
    """События (t, kind, q, gain) с ограничением плотности: не больше 2 одинаковых за 30 мс."""
    n = int(sec * SR) + SR; out = np.zeros(n); last = {}
    for t, kind, q, g in sorted(events, key=lambda e: e[0]):
        key = kind; tl = last.get(key, [])
        tl = [x for x in tl if t - x < 0.03]
        if len(tl) >= 2: continue
        last[key] = tl + [t]
        s = snd(kind, int(q)); i = int(t * SR)
        if i >= n: continue
        out[i:i + len(s)] += s[: n - i] * g
    for b in beds: out[:len(b)] += b[:n]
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


def reg(name):
    def f(cls): REG[name] = cls; return cls
    return f


def run(name, outdir=None, preview=None, seed=1):
    sim = REG[name](seed)
    bg, tx = S.make_layers(sim.q, sim.wm); sim.hud_xy = tx.hud_xy
    base = bg.convert("RGBA")
    ff = None if preview else BL.ffmpeg_video(Path(outdir) / f"{name}.mp4")
    pv = sorted(preview or []); frames = {}; fi = 0
    while True:
        t = fi / FPS; sim.t = t
        for _ in range(sim.sub):
            sim.step(1 / FPS / sim.sub); sim.t += 1 / FPS / sim.sub
        sim.t = t; sim.frame(t)
        tend = sim.end if sim.end is not None else sim.dur
        keep = preview is None or any(abs(t - x) < 0.5 / FPS for x in pv)
        if keep:
            im = base.copy(); im._blend = True; d = ImageDraw.Draw(im, "RGBA"); sim.draw(im, d, t)
            im.alpha_composite(tx); d = ImageDraw.Draw(im, "RGBA")
            v = sim.value()
            if v is not None: S.draw_hud(d, v, sim.label, sim.hud_xy, 50, getattr(sim, "hud_col", (255, 255, 255)))
            if hasattr(sim, "overlay"): sim.overlay(im, t)
            fade = min(1.0, t / 0.25, max(0.0, (tend - t) / 0.3))
            if fade < 1: im = Image.blend(Image.new("RGBA", im.size, (0, 0, 0, 255)), im, fade)
            rgb = im.convert("RGB")
            if preview: frames[round(t, 2)] = rgb
            else: ff.stdin.write(rgb.tobytes())
        fi += 1
        if t >= tend or (preview and t > pv[-1]): break
    sec = fi / FPS
    if preview: return frames, sim
    ff.stdin.close(); ff.wait()
    n = int(sec * SR); a = mix(sec, sim.ev, sim.beds(n))
    pk = np.abs(a).max() or 1; a = a / pk * 0.8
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
