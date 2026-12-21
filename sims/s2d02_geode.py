"""s2d02 №6 — Хрустальный геод (весна, девочка с зонтом, дождь). Сюжет: ЯЙЦО → МАЛЫШ.
Хук: пара падает на дно круга, влюблены → каменное «яйцо»-геод в центре вздрагивает и трещит → игра.
Каждый удар по геоду откалывает кусочек скорлупы и выбивает 2 новых шара; под камнем открываются кристаллы аметиста.
Круг переполняется → лопается → геод подрастает ×1.8, экран забивается до 12,000. Финал: геод раскалывается пополам,
изнутри свет и вылупляется малыш-моти — прыгает к родителям.
Запуск: python3 s2d02_geode.py render [out.mp4] [fps] [t_from]  |  python3 s2d02_geode.py probe"""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import s2d02_base as B
from s2d02_base import BaseSim, sparkle, HS
from mochi_style import W, H, CX, CY, R0, C, GOLD, smooth, draw_heart, jelly_mochi

RG = 140.0
SPEC = dict(tag="#06", q=[["Will the EGG crack"], ["at ", ("2,500?", True)]],
            rule=[["Each HIT on the ", ("GEODE", True)], ["breaks off 2 new balls"]],
            k=6, pal="spring", next_words=["TRIANGLE", "ESCAPE"], next_pal="summer", kiss=False, wseed=11, snd="crystal", hook="float", ring="amethyst")


class Sim(BaseSim):
    R = 7.3; TARGET = 2500; GAIN = 2; SPEEDK = 1.6; CD_CIRCLE = 0.12; SCREEN = False; T_FULL_C = 17.0   # финал В КРУГЕ: забит → давление колет яйцо
    PAL = [(166, 108, 255), (255, 201, 74), (79, 216, 255), (155, 227, 107), (224, 95, 255), (255, 138, 92)]   # самоцветы: аметист, цитрин, топаз, перидот, орхидея, солнечный камень
    def __init__(self):
        self.shake = -9.0; self.chips = []; super().__init__(seed=9)
    def sc(self): return 1.0 + 0.8 * self.ks
    def prog(self): return min(1.0, (self.n / self.TARGET) ** 0.5)
    def tool_area(self): return math.pi * RG * RG * EGGX * self.sc() ** 2
    def collide(self, w, dt):
        ax, by = RG * EGGX * self.sc() * 0.97, RG * self.sc() * 0.97; rel = w.p - C          # яйцо-эллипс
        q = rel / [ax, by]; dq = np.maximum(np.linalg.norm(q, axis=1), 1e-6); gap = (dq - 1) * min(ax, by)
        m = gap < w.r; hit = np.zeros(len(w.p), bool)
        if not m.any(): return hit
        idx = np.where(m)[0]; nrm = q[idx] / [ax, by]; nrm /= np.maximum(np.linalg.norm(nrm, axis=1), 1e-6)[:, None]
        w.p[idx] = C + (q[idx] / dq[idx][:, None]) * [ax, by] + nrm * w.r[idx][:, None]
        vr = np.einsum("ij,ij->i", w.v[idx], nrm); g = vr < 0; w.v[idx[g]] -= ((2.0 if self.phase != "screen" else 1.0) * vr[g])[:, None] * nrm[g]
        hit[idx] = True; return hit
    def hit_fx(self, idx, p0):
        self.shake = self.vt
        for q in p0[:6]:                                                  # осколки скорлупы разлетаются
            d = q - C; d /= max(np.linalg.norm(d), 1); a = math.atan2(d[1], d[0]) + self.rng.uniform(-0.6, 0.6)
            sp = self.rng.uniform(160, 320); self.chips.append([C[0] + d[0] * RG * self.sc(), C[1] + d[1] * RG * self.sc(), math.cos(a) * sp, math.sin(a) * sp, self.vt, self.rng.uniform(4, 8), self.rng.uniform(0, 6.28)])
        self.chips = self.chips[-90:]


# ---------------- графика ----------------
_rg = np.random.default_rng(31)
NV = 44; ROUGH = 1 + 0.02 * np.sin(np.arange(NV) * 0.9 + 1) + _rg.uniform(-0.018, 0.018, NV)
EGGX = 0.84                                                               # яйцо: уже по ширине, верх острее
PATCH = [(float(_rg.uniform(0, 6.283)), float(_rg.uniform(0.15, 0.6)), float(_rg.uniform(0.12, 0.22)), _rg.uniform(0.55, 1.25, 7)) for _ in range(40)]   # окна скорлупы: угол, радиус, размер
_CACHE = {}


def _textures(S):
    """Камень (скорлупа) и аметист под ней, S — размер текстуры (диаметр 2·RG·K)."""
    if S in _CACHE: return _CACHE[S]
    c = S / 2; r = S / 2 - 4; rng = np.random.default_rng(5)
    poly = [(c + r * EGGX * ROUGH[i] * (1 + 0.1 * math.sin(i * 2 * math.pi / NV)) * math.cos(i * 2 * math.pi / NV), c + r * 0.98 * ROUGH[i] * math.sin(i * 2 * math.pi / NV)) for i in range(NV)]
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    yy, xx = np.mgrid[0:S, 0:S]; q = np.clip(((xx - c) * 0.6 + (yy - c) * 0.8) / S + 0.5, 0, 1)
    noise = Image.fromarray((rng.uniform(0, 255, (S // 6, S // 6))).astype(np.uint8)).resize((S, S), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    nz = np.array(noise, float) / 255 - 0.5
    rock = np.zeros((S, S, 4), np.uint8); hi, lo = np.array([244, 226, 194]), np.array([178, 140, 104])   # песочная скорлупа в крапинку (было: серый камень)
    for ch in range(3): rock[..., ch] = np.clip(hi[ch] + (lo[ch] - hi[ch]) * q + nz * 40, 0, 255).astype(np.uint8)
    rock[..., 3] = np.array(m); R_ = Image.fromarray(rock); d = ImageDraw.Draw(R_)
    for _ in range(260):                                                  # крапинки
        a, rr = rng.uniform(0, 6.28), r * math.sqrt(rng.uniform()) * 0.9; x, y = c + rr * math.cos(a), c + rr * math.sin(a); s = rng.uniform(1, 3) * S / 600
        d.ellipse((x - s, y - s, x + s, y + s), fill=(122, 86, 60, 170) if rng.uniform() < 0.6 else (255, 246, 228, 150))
    d.polygon(poly, outline=(112, 82, 62), width=max(3, S // 120))
    gl = Image.new("L", (S, S), 0); ImageDraw.Draw(gl).ellipse((c - r * 0.75, c - r * 0.9, c + r * 0.05, c - r * 0.25), fill=70)
    R_.alpha_composite(Image.merge("RGBA", (Image.new("L", (S, S), 255),) * 3 + (ImageChops.multiply(gl.filter(ImageFilter.GaussianBlur(S / 30)), m),)))
    rd = np.hypot(xx - c, yy - c) / r; base = np.zeros((S, S, 4), np.uint8)   # аметист: тёмная глубина → светлый центр, щётка кристаллов
    A_, B_ = np.array([255, 214, 244]), np.array([70, 26, 100])
    for ch in range(3): base[..., ch] = np.clip(A_[ch] + (B_[ch] - A_[ch]) * np.clip(rd * 1.1, 0, 1) ** 0.8, 0, 255).astype(np.uint8)
    base[..., 3] = np.array(m); cr = Image.fromarray(base); cd = ImageDraw.Draw(cr)
    cols = [(196, 120, 236), (226, 150, 240), (160, 90, 214), (255, 170, 220), (210, 140, 255)]
    for j in range(220):                                                  # кристаллы от стенки к центру, внешние первыми
        a = rng.uniform(0, 2 * math.pi); r0_ = r * rng.uniform(0.62, 0.95) * (1 - 0.35 * j / 220); ln = r * rng.uniform(0.12, 0.3); w_ = ln * rng.uniform(0.18, 0.3)
        base_c = np.array([c + r0_ * math.cos(a), c + r0_ * math.sin(a)]); u = -np.array([math.cos(a), math.sin(a)]); n_ = np.array([-u[1], u[0]])
        tip = base_c + u * ln; l0 = base_c - n_ * w_; r0p = base_c + n_ * w_; col = np.array(cols[j % len(cols)])
        cd.polygon([tuple(l0), tuple(tip), tuple(base_c)], fill=tuple(int(min(255, v * 1.15)) for v in col) + (235,))   # светлая грань
        cd.polygon([tuple(base_c), tuple(tip), tuple(r0p)], fill=tuple(int(v * 0.72) for v in col) + (235,))           # тёмная грань
        cd.line([tuple(base_c), tuple(tip)], fill=(255, 236, 255, 180), width=max(1, S // 400))
    g_ = Image.new("L", (S, S), 0); ImageDraw.Draw(g_).ellipse((c - r * 0.35, c - r * 0.35, c + r * 0.35, c + r * 0.35), fill=150)
    cr.alpha_composite(Image.merge("RGBA", (Image.new("L", (S, S), 255), Image.new("L", (S, S), 236), Image.new("L", (S, S), 250), g_.filter(ImageFilter.GaussianBlur(S / 14)))))
    rim = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(max(3, S // 28) | 1)))                                  # каменный срез-ободок у кристаллов
    cr.alpha_composite(Image.merge("RGBA", (Image.new("L", (S, S), 120), Image.new("L", (S, S), 104), Image.new("L", (S, S), 118), rim)))
    _CACHE[S] = (R_, cr, m); return _CACHE[S]


def geode_layer(s, prog, alpha=1.0, open_k=0.0):
    """Геод: камень с окнами в аметист по мере прогресса (+ трещины вокруг окон). open_k — раскол пополам (финал)."""
    K = 2; S = int(2 * RG * s * K) // 2 * 2; rock, cry, m = _textures(int(2 * RG * 1.8 * K))
    if rock.width != S: rock, cry, m = rock.resize((S, S), Image.LANCZOS), cry.resize((S, S), Image.LANCZOS), m.resize((S, S), Image.LANCZOS)
    c = S / 2; r = S / 2; win = Image.new("L", (S, S), 0); wd = ImageDraw.Draw(win); cr_ = Image.new("RGBA", (S, S), (0, 0, 0, 0)); kd = ImageDraw.Draw(cr_)
    nwin = int(len(PATCH) * prog)
    for a, rr, sz, ks_ in PATCH[:nwin]:
        x, y = c + r * rr * EGGX * math.cos(a), c + r * rr * math.sin(a); z = r * sz
        wd.polygon([(x + z * ks_[k] * math.cos(a + k * 0.8976), y + z * ks_[k] * math.sin(a + k * 0.8976)) for k in range(7)], fill=255)   # рваное окно скорлупы
        for k in range(3):                                                # трещины от окна
            an = a + k * 2.1 + 0.4; L_ = z * 1.6; kd.line([(x, y), (x + L_ * math.cos(an), y + L_ * math.sin(an)), (x + L_ * 1.5 * math.cos(an + 0.4), y + L_ * 1.5 * math.sin(an + 0.4))], fill=(40, 30, 46, 200), width=max(2, S // 250))
    L = rock.copy(); L.alpha_composite(cr_); L.putalpha(m)
    if nwin:
        cut = Image.composite(cry, L, win); edge = ImageChops.subtract(win.filter(ImageFilter.MaxFilter(5)), win)
        L = cut; L.alpha_composite(Image.merge("RGBA", (Image.new("L", (S, S), 50),) * 3 + (edge,))); L.putalpha(m)
    pd = 40 + int(r * 0.7)                                                # поля: половинкам есть куда разъехаться
    sh = Image.new("RGBA", (S + 2 * pd, S + 2 * pd), (0, 0, 0, 0)); sm = Image.new("RGBA", (S, S), (10, 4, 16, 160)); sm.putalpha(m.point(lambda v: int(v * 0.6)))
    sh.alpha_composite(sm, (pd + 12, pd + 20)); out = sh.filter(ImageFilter.GaussianBlur(14))
    if open_k <= 0: out.alpha_composite(L, (pd, pd))
    else:                                                                 # раскол пополам: зигзаг, половинки разъезжаются
        zz = [(c + 0.08 * r * math.sin(k * 2.2) * (1 if k % 2 else -1), -2 + k * S / 9) for k in range(10)]
        lm = Image.new("L", (S, S), 0); ImageDraw.Draw(lm).polygon([(0, 0)] + zz + [(0, S)], fill=255); rm = ImageChops.invert(lm)
        cav = cry.copy(); cav.putalpha(ImageChops.multiply(m, Image.new("L", (S, S), int(255 * min(1, open_k * 2.5)))))   # внутри — аметистовая полость
        out.alpha_composite(cav, (pd, pd)); dx = int(r * 0.42 * open_k)
        shell = rock.copy(); shell.putalpha(m)                             # половинки — чистая каменная скорлупа (без «призраков»)
        for msk, sg in ((lm, -1), (rm, 1)):
            half = Image.new("RGBA", (S + 2 * pd, S + 2 * pd), (0, 0, 0, 0)); hp = shell.copy(); hp.putalpha(ImageChops.multiply(m, msk)); half.alpha_composite(hp, (pd, pd))
            hd = ImageDraw.Draw(half); hd.line([(pd + x_, pd + y_) for x_, y_ in zz], fill=(230, 200, 245, 255), width=max(3, S // 160))   # свежий скол
            half = half.rotate(-sg * 12 * open_k, center=(pd + c, pd + S), resample=Image.BICUBIC); out.alpha_composite(half, (sg * dx, 0))
    out = out.resize(((S + 2 * pd) // K, (S + 2 * pd) // K), Image.LANCZOS)
    if alpha < 1: out.putalpha(out.getchannel("A").point(lambda v: int(v * alpha)))
    return out


def draw_tool(im, sim, alpha, hook_hv):
    if hook_hv is not None:                                               # хук: «яйцо» вздрагивает с 1.3
        k = max(0.0, hook_hv - 1.3); ox = 9 * math.sin(k * 38) * math.exp(-k * 3.5) if k > 0 else 0
        L = geode_layer(1.0, 0.0 if k < 0.15 else 0.03); im.alpha_composite(L, (int(CX - L.width / 2 + ox), int(CY - L.height / 2))); return
    sk = max(0.0, 1 - (sim.vt - sim.shake) / 0.15) if sim.t_done is None else 0.0
    ok = 0.0 if getattr(sim, "open_k", None) is None else sim.open_k
    L = geode_layer(sim.sc(), sim.prog(), alpha, ok); ox = 3 * sk * math.sin(sim.vt * 90)
    im.alpha_composite(L, (int(CX - L.width / 2 + ox), int(CY - L.height / 2)))
    d = ImageDraw.Draw(im, "RGBA"); keep = []
    for ch in sim.chips:                                                  # осколки
        x, y, vx, vy, t0, sz, rot = ch; a = (sim.vt - t0) / 0.6
        if a >= 1: continue
        keep.append(ch); tt = sim.vt - t0; px, py = x + vx * tt, y + vy * tt + 300 * tt * tt; ro = rot + tt * 8
        d.polygon([(px + sz * math.cos(ro + k * 2.1), py + sz * math.sin(ro + k * 2.1)) for k in range(3)], fill=(120, 104, 118, int(255 * (1 - a) * alpha)))
    sim.chips = keep


BABY_R = 10


def story(im, sim, fin, h):
    """Малыш: геод вздрагивает → раскалывается пополам, изнутри свет → малыш-моти выпрыгивает к родителям, сердечки."""
    sim.open_k = smooth((h - 0.45) / 0.5) if h < B.HOLD else 1.0
    if h < 0.85 or getattr(fin, "last", None) is None: return
    mid = (np.array(fin.last[0]) + np.array(fin.last[1])) / 2; src = C.copy()
    kb = smooth((h - 0.85) / 0.75); p = src + (mid + [0, 2] - src) * kb; p[1] -= (90 + 0.15 * np.linalg.norm(mid - src)) * math.sin(math.pi * kb)
    face = "happy" if kb < 1 else ("love_r" if (h * 2) % 2 < 1 else "love_l")
    sp, ax, ay = jelly_mochi(BABY_R, 0.25 * _bounce(h - 1.6), face, 0, "", rnd=True)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((p[0] - 20, p[1] - 20, p[0] + 20, p[1] + 20), fill=(255, 220, 240, 150))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(8))); im.alpha_composite(sp, (int(p[0] - ax), int(p[1] + BABY_R - ay)))
    if 1.6 < h < B.HOLD:
        d = ImageDraw.Draw(im, "RGBA")
        for j in range(3):
            q = (h - 1.65 - 0.15 * j) / 0.7
            if 0 < q < 1: draw_heart(d, p[0] + 10 * math.sin(q * 6 + j), p[1] - 20 - 46 * q, 4 + 1.5 * j, 255 * (1 - q))


def _bounce(t): return 0.0 if t < 0 or t > 0.5 else math.sin(t * 20) * math.exp(-t * 6)


CAM_BOX = (CX - 200, CY - 170, CX + 200, CY + R0)                     # камера: яйцо и дно круга
HOOK_EVENTS = [(0.05, "fall", -0.1, 0.4, 1.0), (0.3, "fall", 0.1, 0.4, 0.8), (0.62, "thump", -0.1, 0.2, 0.5), (0.62, "pop", -0.1, 0.1, 0.8),
               (0.84, "thump", 0.1, 0.2, 0.5), (0.84, "bubble", 0.1, 0.1, 0.8), (1.02, "tynk", -0.2, 0.15, 1), (1.1, "tynk", 0.2, 0.15, 2),
               (1.12, "bubble", 0, 0.3, 0.5), (1.3, "hit", 0, 0.1, 1.0), (1.36, "hit", 0, 0.1, 0.6), (1.45, "thump", 0, 0.1, 0.6),
               (1.62, "whoosh", -0.3, 0.2, 0.7), (2.2, "chime", 0, 0.3, 0.6)]


def story_events(th0):
    return [(th0 + 0.2, "hit", 0, 0.1, 0.8), (th0 + 0.45, "hit", 0, 0.1, 1.0), (th0 + 0.5, "puff", 0, 0.2, 1.0), (th0 + 0.55, "chime", 0, 0.2, 1.0),
            (th0 + 0.9, "pop", 0, 0.1, 1.0), (th0 + 1.55, "bubble", 0, 0.2, 0.8), (th0 + 1.65, "tynk", 0, 0.1, 3), (th0 + 1.8, "tynk", 0.2, 0.1, 4)]


def sound(kind, t, x, z, p):
    if kind == "split": return [(t, "hit", x, z, 0.3 + 0.5 * p), (t + 0.02, "pop", x, z, p)]
    return [(t, kind, x, z, p)]


if __name__ == "__main__":
    import sys; B.main(sys.modules[__name__], "out/s2d02/m06_geode.mp4")
