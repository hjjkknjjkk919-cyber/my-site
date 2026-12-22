"""s2d02 №14 — Огонь против воды (звёздная ночь, пара звёзд). Сюжет: ПРОТИВОПОЛОЖНОСТИ.
Он — огонёк, она — капелька. Бегут навстречу, чмок — «пшш», облачко пара. Дальше каждый удар огня о воду: победитель
перекрашивает проигравшего, и рождаются ещё два шара. Сначала берёт верх огонь, потом вода, а к 3,000 — ничья:
из толпы сам собой складывается живой инь-ян 50:50, и пара встречается точно на его границе в сердце из пара.
Запуск: python3 s2d02_fire.py render [out.mp4] [fps] [t_from]  |  python3 s2d02_fire.py probe"""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
import s2d02_base as B
from s2d02_base import BaseSim
from mochi_style import W, H, CX, CY, R0, C, smooth

RF = 423.0; S_ = 880; O_ = (int(CX - 440), int(CY - 440))                       # радиус поля и квадрат слоя вокруг круга
T_FIRE, T_WATER, T_YIN = 7.6, 10.6, 11.4                                        # до какой секунды давит огонь, потом вода, с какой складывается инь-ян
T0_, T1_ = 1.2e11, 2.7e11                                                       # общий счётчик TOTAL: от и до
SPEC = dict(tag="#14", name=["FIRE", "VS", "WATER"], q=[["Who will win?"], [("FIRE", True), " or ", ("WATER?", True)]], rule=[["Each CLASH makes ", ("2 new balls", True)], ["the winner repaints the loser"]],
            k=14, look=19, pal="stars", next_words=["SUN", "HOURGLASS"], next_num=15, next_look=16, next_pal="sunset", kiss=True, wseed=15, snd="crystal", hook="steam", ring="embertide", meet=(CX, CY),
            total=lambda n, target: int(round(T0_ * (T1_ / T0_) ** min(1.0, math.log(max(n, 1)) / math.log(target)))))


def yin(p, phi, R=RF):
    """True — точка в «огненной» половине инь-яна, повёрнутого на phi."""
    c, s = math.cos(phi), math.sin(phi); x, y = p[:, 0] - CX, p[:, 1] - CY; u, v = x * c + y * s, -x * s + y * c; a, b = np.hypot(u, v + R / 2), np.hypot(u, v - R / 2)
    f = u < 0; f = np.where(a < R / 2, True, f); f = np.where(b < R / 2, False, f); f = np.where(a < R * .135, False, f); return np.where(b < R * .135, True, f)


class Sim(BaseSim):
    R = 7.1; TARGET = 3000; GAIN = 2; SPEEDK = 1.25; CD_CIRCLE = .16; SCREEN = False; PULL = 0.0; AIM = .25; T_FULL_C = 19.2
    PAL = [(255, 96, 44), (255, 150, 48), (255, 206, 96), (46, 126, 255), (84, 190, 255), (176, 234, 255)]                             # огонь: жар, пламя, искра; вода: глубина, волна, пена
    def __init__(self):
        self.puffs = []; self.con = None; self.mate = np.zeros(0, int); super().__init__(seed=15); w = self.w; y = CY + self.FLOOR - self.R
        w.p[:2] = [[CX - 22, y], [CX + 22, y]]; w.v[:2] = np.array([[1, -.25], [-1, -.25]]) / math.hypot(1, .25) * self.V; w.col[:2] = [0, 3]; self.cd[:2] = 0
    def n_des(self, t): return 2 * (self.TARGET / 2) ** (min(1.0, max(0.0, t / self.T_FULL_C)) ** .61)          # в начале быстрее: середина не пустая
    def phi(self): return -.24 * max(0.0, self.T_FULL_C - self.vt)               # узор медленно поворачивается и встаёт ровно к концу
    def q(self): return smooth((self.vt - T_YIN) / 5.0) if self.t_done is None else 1.0
    def fire_wins(self, p):
        """Кто победит в точке: сначала перевес огня, потом воды, к концу — по узору инь-ян."""
        t, q = self.vt, self.q(); b = .5 + .27 * smooth(t / 2.5) * (1 - smooth((t - T_FIRE) / .8)) - .30 * smooth((t - T_FIRE - .4) / .8) * (1 - smooth((t - T_WATER) / 1.2)); return self.rng.random(len(p)) < (1 - q) * b + q * np.where(yin(p, self.phi()), .99, .01)
    def paint(self, i, j, f):
        """Победитель перекрашивает проигравшего (саму пару не трогаем)."""
        w = self.w; fi = w.col[i] < 3; lo = np.where(f == fi, j, i); ok = lo > 1; lo, f = lo[ok], f[ok]; w.col[lo] = np.where(f, 0, 3) + self.rng.integers(0, 3, len(lo)); self.cut_t[lo] = self.vt - .03
    def on_pairs(self, w, i, j): m = (w.col[i] < 3) != (w.col[j] < 3); self.con = (i[m], j[m]); return np.ones(len(i), bool)
    def pull_center(self): return C
    def tool_step(self, dt):
        w = self.w; n = len(w.p)
        if n < 320 and self.t_done is None:                                     # пока их мало — огонь и вода сами ищут друг друга
            f = w.col < 3; free = self.cd <= .02; k = min(1.0, 11 * (1 - n / 320) * dt)
            for a, b in ((np.where(f & free)[0], np.where(~f)[0]), (np.where(~f & free)[0], np.where(f)[0])):
                if len(a) and len(b): d, j = cKDTree(w.p[b]).query(w.p[a]); w.v[a] += ((w.p[b[j]] - w.p[a]) / np.maximum(d, 1e-6)[:, None] * self.V - w.v[a]) * k
    def collide(self, w, dt):
        n = len(w.p); hit = np.zeros(n, bool); self.mate = np.full(n, -1); con, self.con = self.con, None
        if con is None or self.t_done is not None: return hit
        i, j = con; ok = (self.cd[i] <= 0) & (self.cd[j] <= 0); i, j = i[ok], j[ok]
        if not len(i): return hit
        k = min(len(i), 1 + n // 160)                                           # перекраска без прироста — бой не останавливается
        if self.left <= 0 and k: s = self.rng.choice(len(i), k, replace=False); a, b = i[s], j[s]; self.paint(a, b, self.fire_wins((w.p[a] + w.p[b]) / 2)); self.cd[a] = self.cd[b] = .10; self.puff((w.p[a] + w.p[b])[:2] / 2, .7); return hit
        hit[i] = True; self.mate[i] = j; return hit
    def split(self, idx):
        w = self.w; j = self.mate[idx]; a, b = w.p[idx].copy(), w.p[j].copy(); m = (a + b) / 2; self.paint(idx, j, self.fire_wins(m)); d = b - a; d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]; tg = np.c_[-d[:, 1], d[:, 0]]; self.cd[idx] = self.cd[j] = self.CD_CIRCLE; k = len(idx)
        for sg, team in ((1, 0), (-1, 3)): k0 = self.n; self._add(m + tg * sg * self.R * 2.0, tg * sg * self.V, team + self.rng.integers(0, 3, k)); self.cut_t[k0:] = self.vt; self.cd[k0:] = self.CD_CIRCLE
        self.puff(m, 1.0); self.ev9.append((self.vt, "split", float(np.clip((m[:, 0].mean() - CX) / (W / 2), -1, 1)), .1, min(1.0, k / 12)))
    def puff(self, pts, s): self.puffs += [(float(x), float(y), self.vt, s * float(self.rng.uniform(.8, 1.25)), float(self.rng.uniform(-14, 14))) for x, y in pts[:4]]; self.puffs = self.puffs[-70:]
    def share(self): f = self.w.col[:self.n] < 3; return float(f.mean())
    def update(self, vt, fps=30):
        super().update(vt, fps); w = self.w
        if self.t_done is not None:                                             # волна от середины: каждый шар занимает свою сторону
            m = np.where(np.linalg.norm(w.p - C, axis=1) < (vt - self.t_done) * 1100)[0]; m = m[m > 1]; f = yin(w.p[m], self.phi()); bad = (w.col[m] < 3) != f; w.col[m[bad]] = np.where(f[bad], 0, 3) + self.rng.integers(0, 3, int(bad.sum()))


# ---------------- графика ----------------
_G = {}


def disc(r=424.0):
    if "disc" not in _G: m = Image.new("L", (S_ * 2, S_ * 2), 0); ImageDraw.Draw(m).ellipse((S_ - r * 2, S_ - r * 2, S_ + r * 2, S_ + r * 2), fill=255); _G["disc"] = m.resize((S_, S_), Image.LANCZOS)
    return _G["disc"]


def swirl():
    """Фон круга: слева тлеют угли, справа колышется вода, граница — изгиб инь-яна."""
    if "swirl" in _G: return _G["swirl"]
    rg = np.random.default_rng(4); yy, xx = np.mgrid[0:S_, 0:S_].astype(np.float32); P = np.c_[(xx + O_[0]).ravel(), (yy + O_[1]).ravel()]; f = yin(P, 0.0, 430.0).reshape(S_, S_).astype(np.float32); F = np.asarray(Image.fromarray((f * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    noise = lambda a, b: np.asarray(Image.fromarray(rg.uniform(0, 255, (a, b)).astype(np.uint8)).resize((S_, S_), Image.BICUBIC), np.float32) / 255
    n1, n2 = noise(9, 22) * .6 + noise(26, 60) * .4, noise(16, 7) * .5 + .5 * (np.sin((yy + 26 * np.sin(xx / 70)) / 13 + noise(7, 7) * 7) * .5 + .5); a = np.zeros((S_, S_, 4), np.float32)
    ember = np.array([58, 14, 20.]) + np.array([170, 62, 14.]) * np.clip(n1 - .30, 0, 1)[..., None] ** 1.2 * 1.5; sea = np.array([8, 26, 74.]) + np.array([26, 96, 150.]) * np.clip(n2 - .25, 0, 1)[..., None] ** 1.3 * 1.2
    e = np.clip(1 - np.abs(F - .5) * 2, 0, 1) ** .8; a[..., :3] = ember * F[..., None] + sea * (1 - F[..., None]) + e[..., None] * np.array([190, 170, 180.]); a[..., 3] = 235; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); _G["swirl"] = im; return im


def soft(r, col):
    """Мягкий кружок с размытым краем."""
    k = ("soft", r, col)
    if k not in _G: n = 2 * r + 2; y, x = np.mgrid[0:n, 0:n] - n / 2 + .5; q = np.clip(1 - np.hypot(x, y) / r, 0, 1); a = np.zeros((n, n, 4), np.uint8); a[..., :3] = col; a[..., 3] = (255 * q ** 1.4 * .9).astype(np.uint8); _G[k] = Image.fromarray(a)
    return _G[k]


def draw_under(im, sim, alpha):
    p = 0.0 if sim.n <= 2 else min(1.0, sim.n / 1500); s = swirl().rotate(-math.degrees(sim.phi()), resample=Image.BILINEAR); k = (.50 + .38 * p) * alpha; s.putalpha(ImageChops.multiply(s.getchannel("A"), disc()).point(lambda v: int(v * k))); im.alpha_composite(s, O_)
    L = Image.new("RGBA", (S_, S_), (0, 0, 0, 0)); d = ImageDraw.Draw(L); t = sim.vt + getattr(sim, "clock", B.T0)                                  # искры вверх, пузырьки вверх
    for i in range(44):
        x = 380 * math.sin(i * 2.399) * math.sqrt((i + .5) / 44) + 9 * math.sin(t * 2.1 + i); y = 400 - ((t * (46 + 9 * (i % 6)) + i * 97) % 800)
        if math.hypot(x, y) > 408: continue
        f = bool(yin(np.array([[CX + x, CY + y]]), sim.phi())[0]); r = 1.4 + i % 3 * .8; al = int(alpha * 170 * (.6 + .4 * math.sin(t * 5 + i))); x, y = x + 440, y + 440
        if f: d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 196, 96, al))
        else: d.ellipse((x - r - 1.5, y - r - 1.5, x + r + 1.5, y + r + 1.5), outline=(170, 226, 255, al), width=1)
    im.alpha_composite(L, O_)


def draw_balls(im, sim):
    w = sim.w; n = sim.n; g = max(0.0, 1 - n / 900)
    if g > 0:                                                                  # кометы: огонь с язычком пламени, вода с хвостом капли
        L = Image.new("RGBA", (S_, S_), (0, 0, 0, 0)); d = ImageDraw.Draw(L); v = w.v / np.maximum(np.linalg.norm(w.v, axis=1), 1e-6)[:, None]; q = w.p - np.array(O_); r = sim.R * .92
        for i in range(2, n):
            u, z = v[i], (-v[i][1], v[i][0]); x, y = q[i]; f = w.col[i] < 3; ln = (22 + 7 * math.sin(sim.vt * 31 + i * 1.7)) * (.35 + .65 * g) if f else 17 * (.35 + .65 * g); e = (x - u[0] * (r + ln), y - u[1] * (r + ln))
            d.polygon([(x + z[0] * r, y + z[1] * r), e, (x - z[0] * r, y - z[1] * r)], fill=(255, 112, 36, int(200 * g + 30)) if f else (86, 176, 255, int(170 * g + 30)))
            if f: e = (x - u[0] * (r + ln * .55), y - u[1] * (r + ln * .55)); d.polygon([(x + z[0] * r * .55, y + z[1] * r * .55), e, (x - z[0] * r * .55, y - z[1] * r * .55)], fill=(255, 222, 120, int(220 * g + 30)))
        im.alpha_composite(L, O_)
    B.draw_balls(im, sim); keep = []
    for x, y, t0, s, dx in sim.puffs:                                          # пар от каждого столкновения
        a = (sim.vt - t0) / .55
        if a >= 1: continue
        keep.append((x, y, t0, s, dx)); r = max(4, int((9 + 20 * a ** .6) * s)); sp = soft(r, (246, 248, 255)); al = .62 * (1 - a) ** 1.2; sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v_: int(v_ * al))); im.alpha_composite(sp, (max(0, int(x + dx * a - r)), max(0, int(y - 34 * a - r))))
    sim.puffs = keep


def draw_tool(im, sim, alpha, hook_hv):
    """Перетягивание каната по ободку: дуга огня слева, дуга воды справа — сразу видно, кто побеждает."""
    if hook_hv is not None: sim.clock = hook_hv * B.HS; f = .5; al = alpha * smooth((hook_hv - 1.2) / .4)
    else: sim.clock = B.T0; f = sim.share(); al = alpha
    if al <= 0: return
    L = Image.new("RGBA", (S_ * 2, S_ * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = 421 * 2; bb = (S_ - r, S_ - r, S_ + r, S_ + r); k = 360 * f
    d.arc(bb, -90, 270 - k, fill=(70, 170, 255, 255), width=13); d.arc(bb, 270 - k, 270, fill=(255, 128, 44, 255), width=13)
    for deg in (-90, 270 - k): t = math.radians(deg); x, y = S_ + (r - 6) * math.cos(t), S_ + (r - 6) * math.sin(t); d.ellipse((x - 17, y - 17, x + 17, y + 17), fill=(255, 255, 255, 255))
    L = L.resize((S_, S_), Image.LANCZOS); g = L.resize((S_ // 4, S_ // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)).resize((S_, S_), Image.BILINEAR); g.alpha_composite(L)
    if al < 1: g.putalpha(g.getchannel("A").point(lambda v: int(v * al)))
    im.alpha_composite(g, O_)


def hat(d, x, y0, s, fire, wob=0.0):
    """Язычок пламени или капелька над головой: y0 — низ фигуры, s — масштаб (1 — для моти радиусом 40)."""
    if fire:
        for q, c in ((1.0, (255, 92, 36)), (.68, (255, 164, 52)), (.38, (255, 232, 150))): u = np.linspace(0, 1, 24); a = 15 * s * q; h = 40 * s * q; w = lambda v: a * math.sin(math.pi * min(1, .28 + v * .72)) ** .8 * (1 - v ** 2.4); d.polygon([(x + w(v) + wob * v, y0 - h * v) for v in u] + [(x - w(v) + wob * v, y0 - h * v) for v in u[::-1]], fill=c + (255,))
    else: a = 12 * s; cy = y0 - a * 1.1; d.polygon([(x, cy - a * 2.3), (x + a * .92, cy - a * .38), (x - a * .92, cy - a * .38)], fill=(74, 164, 255, 255)); d.ellipse((x - a, cy - a, x + a, cy + a), fill=(74, 164, 255, 255)); d.ellipse((x - a * .55, cy - a * .35, x - a * .05, cy + a * .25), fill=(226, 246, 255, 255))


def hook_prop(im, hv, poses):
    """Над ним огонёк, над ней капелька — до поцелуя; потом только пар и сердечки."""
    k = (1 - smooth((hv - .84) / .22)) * smooth((hv - .1) / .15)
    if k <= 0: return
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for x, y, r, sg in poses: s = r / 40 * k; hat(d, x, y - 2 * r - 6 * s, s, sg < 0, math.sin(hv * 34) * 3 * s)
    g = L.filter(ImageFilter.GaussianBlur(9)); im.alpha_composite(g); im.alpha_composite(L)


def story(im, sim, fin, h):
    """Сердце из пара вокруг пары — на границе огня и воды."""
    if h < .7 or getattr(fin, "last", None) is None: return
    m = (np.array(fin.last[0]) + np.array(fin.last[1])) / 2 if h < B.HOLD else getattr(sim, "hm", C); sim.hm = m; al = 1 - smooth((h - B.HOLD) / .4); n = 30; tt = np.linspace(0, 2 * math.pi, 721); hx = np.c_[16 * np.sin(tt) ** 3, -(13 * np.cos(tt) - 5 * np.cos(2 * tt) - 2 * np.cos(3 * tt) - np.cos(4 * tt))]; s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(hx, axis=0), axis=1))]; q_ = np.arange(n) / n * s_[-1]; hp = np.c_[np.interp(q_, s_, hx[:, 0]), np.interp(q_, s_, hx[:, 1])]
    if al <= 0: return
    for i in range(n):
        q = (h - .75 - .03 * (i if i <= n // 2 else n - i)) / .35
        if q <= 0: continue
        x, y = m[0] + hp[i][0] * 5.2, m[1] - 4 + hp[i][1] * 5.1; r = int((15 + 4 * math.sin(h * 3 + i * 1.9)) * min(1, q)) + 2; c = (255, 226, 206) if hp[i][0] < 0 else (214, 236, 255); s = soft(r, c)
        if al < 1: s = s.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * al)))
        im.alpha_composite(s, (int(x - r + 2 * math.sin(h * 2 + i)), int(y - r - 2 * math.sin(h * 2.4 + i * 2))))


HOOK_EVENTS = [(1.3, "whoosh", -.3, .2, .7), (2.2, "chime", 0, .3, .6)]


def story_events(th0): return [(th0 + .8, "chime", 0, .2, .8)]


def sound(kind, t, x, z, p):
    if kind == "split": return [(t, "hit", x, z, .3 + .4 * p)]
    return [(t, kind, x, z, p)]


if __name__ == "__main__":
    import sys; B.main(sys.modules[__name__], "out/s2d02/v3/m14_fire.mp4")
