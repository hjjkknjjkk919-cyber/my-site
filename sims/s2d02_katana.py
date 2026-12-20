"""s2d02 №1 — Сакура-Катана ×2 (30 с, 2D). Честное деление: все моти одного радиуса R, катана режет острой кромкой
пополам, шары толкаются и плотно пакуются в круге → круг лопается → шары забивают весь экран до y=0 ровно на 8,000.
Запуск: python3 s2d02_katana.py render [out.mp4] [fps]   |   python3 s2d02_katana.py probe"""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import audio9d as A
from refrules import HookWorld
from engine import World
from mochi_style import (W, H, CX, CY, R0, C, MOCHI, SAKURA, GOLD, CREAM, smooth, lerp, make_bg, ring_layer, mochi, jelly_mochi, _bend_env,
                         Fireflies, zoom, question_layer, draw_counter, Transition, LiquidGlass,
                         draw_couple_member, draw_heart, hud_layer, draw_big_counter, total_count, draw_total)

DUR = 30.0
HS = 1.5                                         # хук неспешный: сценарное время хука ×1.5
T0 = 2.9 * HS                                    # хук: моти внизу круга → видит катану → разрез → двое влюбляются
TCUT = 1.634                                     # момент разреза в хуке (сценарное время)
HOOK_C = np.array([960.0, 860.0])                # куда смотрит камера в хуке
R = 8.3                                          # один радиус для всех моти (рисуем спрайтом r=8)
TARGET = 8000                                    # честно забивает 1920×1080 при R=8.3 (плотность ~0.84)
V0 = 640.0
FULL_CIRCLE = 0.80                               # доля площади круга → «тесно», дрожь, взрыв
FULL_SCREEN = 0.84
HOLD, DROP = 2.7, 1.6                            # на 8,000: двое находят друг друга в толпе; потом люк — плавный провал вниз
XF = 0.6                                         # заставка наплывает на последние 0.6 с провала (пока падают края)


class KatanaSim:
    def __init__(self, seed=1):
        self.rng = np.random.default_rng(seed)
        self.w = HookWorld(self.rng, self, v0=V0, normalize=True, R=R0)
        self.phase = "circle"; self.vt = 0.0; self.th = math.pi / 2 + 0.2; self.om = 0.0; self.L = R0 - 6
        self.ev9 = []; self.flash = []; self.drops = []; self.speed = V0; self.kmax = 1
        self.cd = np.zeros(0); self.cut_t = np.zeros(0); self.cut_n = np.zeros((0, 2)); self.t_full = self.t_burst = self.t_done = None
        yb = CY + R0 - 8 - R                                           # двое после разреза в хуке: внизу круга, разлетаются
        self._add(np.array([[CX - 30, yb], [CX + 30, yb]]), np.array([[-0.6, -0.8], [0.6, -0.8]]) * V0, np.array([0, 1])); self.dropping = False   # 0 — он, 1 — она: при разрезе остаются собой, отрезанное — обычный шарик
    def _add(self, p, v, col):
        p = np.atleast_2d(p); k = len(p)
        self.w.add(p, v, R, col); self.cd = np.r_[self.cd, np.full(k, 0.25)]
        self.cut_t = np.r_[self.cut_t, np.full(k, -9.0)]; self.cut_n = np.r_[self.cut_n, np.zeros((k, 2))]
    @property
    def n(self): return len(self.w.p)
    def fill(self):
        return self.n * R * R / (R0 * R0) if self.phase != "screen" else self.n * math.pi * R * R / (W * H)
    # --- хуки движка ---
    def walls(self, w):
        if self.phase != "screen": World._walls(w, self); return
        for ax, lo, hi in ((0, R, W - R), (1, R, H - R)):             # экран — коробка 1920×1080, шары упираются в y=0
            m = w.p[:, ax] < lo; w.p[m, ax] = lo; w.v[m, ax] = np.abs(w.v[m, ax])
            m = w.p[:, ax] > hi; w.p[m, ax] = hi; w.v[m, ax] = -np.abs(w.v[m, ax])
    def on_wall(self, w, idx, pts, ns):
        if len(idx) and self.phase == "circle":
            self.ev9.append((self.vt, "hit", float((pts[:, 0].mean() - CX) / (W / 2)), 0.15, 0.6))
    def substep(self, w, dt):
        self.cd -= dt
        if self.dropping:                                              # крючок: моти падает сверху прямо под клинок
            w.v[0] = [0, 0]; w.p[0, 1] += 520 * dt
            if w.p[0, 1] > CY - 150: self.dropping = False; w.v[0] = np.array([-0.15, 1.0]) * V0
            return
        f = self.fill() / (FULL_CIRCLE if self.phase != "screen" else FULL_SCREEN)
        self.speed = V0 * min(1.0, max(0.12, 1.15 - f)) * (0.15 if self.phase == "full" else 1.0)
        if f > 0.4:
            for _ in range(2): w._relax()
        if self.phase == "screen": self.walls(w)
        if self.phase in ("circle", "screen") and self.t_done is None: self.cut(w, dt)
    def cut(self, w, dt):
        self.om = min(4.4, self.om + 30 * dt); self.th += self.om * dt
        u = np.array([math.cos(self.th), math.sin(self.th)]); nrm = np.array([-u[1], u[0]])
        rel = w.p - C; al = rel @ u; pe = rel @ nrm
        room = TARGET - self.n if self.phase == "screen" else 10 ** 9
        hit = np.where((al > 40) & (al < self.L) & (np.abs(pe) < R + 5) & (self.cd <= 0))[0]
        if len(hit) > self.kmax: hit = self.rng.choice(hit, self.kmax, replace=False)
        hit = hit[: max(0, room)]
        if not len(hit): return
        side = np.sign(pe[hit]); side[side == 0] = 1; sn = nrm[None, :] * side[:, None]
        p0 = w.p[hit].copy(); sp = np.maximum(np.linalg.norm(w.v[hit], axis=1), 1)[:, None]
        va = w.v[hit] / sp + sn * 1.1; vb = w.v[hit] / sp - sn * 1.1
        va /= np.linalg.norm(va, axis=1)[:, None]; vb /= np.linalg.norm(vb, axis=1)[:, None]
        w.p[hit] = p0 + sn * R * 0.55; w.v[hit] = va * V0; self.cd[hit] = 0.25; self.cut_t[hit] = self.vt; self.cut_n[hit] = sn
        k0 = self.n; self._add(p0 - sn * R * 0.55, vb * V0, self.rng.integers(0, len(MOCHI), len(hit))); self.cut_t[k0:] = self.vt; self.cut_n[k0:] = -sn
        for p in p0[:6]:
            self.flash.append((float(p[0]), float(p[1]), float(u[0]), float(u[1]), self.vt))
            for s in (-1, 1):
                if self.rng.random() < 0.6: self.drops.append([float(p[0]), float(p[1]), *(s * nrm * self.rng.uniform(120, 260) + u * self.rng.uniform(-60, 60)), self.vt])
        self.flash = self.flash[-120:]; self.drops = self.drops[-160:]
        self.ev9.append((self.vt, "cut", float(np.clip((p0[:, 0].mean() - CX) / (W / 2), -1, 1)), 0.1, min(1.0, len(hit) / 30)))
    def step(self, dt): self.w.step(self, dt)
    def update(self, vt):
        """Фазы и темп. vt — время симуляции."""
        self.vt = vt; n = self.n
        self.kmax = int(np.interp(vt, [0, 6, 10, 14, 17], [2, 6, 18, 40, 70])) if self.phase == "circle" else int(np.interp(vt, [17, 20, 24], [60, 120, 160]))
        if self.phase == "circle" and self.fill() >= FULL_CIRCLE:
            self.phase = "full"; self.t_full = vt; self.ev9.append((vt, "chime", 0, 0, 1))
        if self.phase == "full" and vt >= self.t_full + 0.9:         # давление на пике → круг лопается
            self.phase = "screen"; self.t_burst = vt; w = self.w; w.R = 1e7; w.container = "screen"
            d = w.p - C; dist = np.maximum(np.linalg.norm(d, axis=1), 1); w.v = d / dist[:, None] * V0
            self.ev9 += [(vt, "cascade", 0, 0, 1.0), (vt, "boom", 0, 0, 1)]
        if self.phase == "screen" and self.t_done is None and n >= TARGET:
            self.t_done = vt; self.ev9.append((vt, "chime", 0, 0, 0.9))


# ---------------- графика ----------------
def katana_poly(th, L, sg=1.0):
    """Изогнутый лунный клинок от гарды к стенке + рукоять-противовес. Возвращает (клинок, кромка, гарда, рукоять)."""
    u = np.array([math.cos(th), math.sin(th)]); n = np.array([-u[1], u[0]])
    blade, edge = [], []
    for i in range(41):
        s = i / 40; x = 46 + (L - 46) * s; bend = 26 * math.sin(math.pi * s * 0.9) * s
        wdt = 15 * (1 - s ** 3) + 2
        front = C + u * x + sg * n * bend; back = front - sg * n * wdt      # выпуклая острая кромка — вперёд по вращению, обух сзади
        blade.append(tuple(back)); edge.append(tuple(front))
    tip = C + u * (L + 6) - sg * n * 3                                     # кончик чуть загнут назад
    guard = [tuple(C + u * 34 + n * 26 + u * 0), tuple(C + u * 46 + n * 26), tuple(C + u * 46 - n * 26), tuple(C + u * 34 - n * 26)]
    handle = [tuple(C - u * 6 + n * 9), tuple(C - u * 120 + n * 8), tuple(C - u * 124 - n * 8), tuple(C - u * 6 - n * 9)]
    return blade + [tuple(tip)] + edge[::-1], edge, guard, handle


def draw_katana(im, half, sim, hist, intro=False, only_blade=True, alpha=1.0):
    if alpha < 1:
        if alpha <= 0: return
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_katana(lay, half, sim, hist, intro)
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha))); im.alpha_composite(lay); return
    L = sim.L
    tr = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0)); g = ImageDraw.Draw(tr)   # акварельный шлейф (полуразмер, мягко)
    for k in range(1, len(hist)):
        f = k / len(hist); a0, a1 = hist[k - 1], hist[k]
        pts = []
        s0 = 0.62 if intro else 0.25                                        # интро: тонкая дуга-росчерк у кончика, а не веер
        for s in np.linspace(s0, 1.0, 9): pts.append(tuple((C + L * s * np.array([math.cos(a0), math.sin(a0)])) / 2))
        for s in np.linspace(1.0, s0, 9): pts.append(tuple((C + L * s * np.array([math.cos(a1), math.sin(a1)])) / 2))
        g.polygon(pts, fill=(lerp(GOLD, SAKURA, f) + (int(130 * f),)) if intro else (lerp(GOLD, SAKURA, f) + (int(70 * f * f),)))
    tr = tr.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR); im.alpha_composite(tr)
    blade, edge, guard, handle = katana_poly(sim.th, L)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.polygon(blade, fill=(255, 190, 215, 150)); gl = lay.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(gl)
    d = ImageDraw.Draw(im)
    d.polygon(blade, fill=(236, 228, 240, 255)); d.line(edge, fill=(255, 250, 252, 255), width=3)
    sp = blade[:41]; d.line(sp, fill=GOLD + (255,), width=3)                   # золотой обух
    d.polygon(handle, fill=(70, 34, 52, 255))
    u = np.array([math.cos(sim.th), math.sin(sim.th)]); n = np.array([-u[1], u[0]])
    for j in range(6):                                                    # обмотка рукояти
        c0 = C - u * (14 + j * 18); d.line((tuple(c0 + n * 8), tuple(c0 - u * 9 - n * 8)), fill=(255, 175, 200, 255), width=3)
    d.polygon(guard, fill=(255, 205, 120, 255), outline=(255, 238, 190, 255))
    d.ellipse((CX - 9, CY - 9, CX + 9, CY + 9), fill=(255, 225, 150, 255))




def draw_balls(im, sim):
    w = sim.w; p = w.p; col = w.col % len(MOCHI); age = sim.vt - sim.cut_t
    fresh = np.where(age < 0.15)[0][:260]; fm = np.zeros(len(p), bool); fm[fresh] = True
    sprites = [mochi(8, c) for c in range(len(MOCHI))]; off = sprites[0].width / 2
    fm[:2] = True                                                       # пару рисуем отдельно
    ok = np.where(~fm & (p[:, 0] > -20) & (p[:, 0] < W + 20) & (p[:, 1] > -20) & (p[:, 1] < H + 20))[0]
    for i in ok: im.alpha_composite(sprites[col[i]], (int(p[i, 0] - off), int(p[i, 1] - off)))
    for i in fresh[fresh > 1]:                                          # половинка округляется: сжата вдоль нормали разреза → 1
        k = age[i] / 0.15; sp = sprites[col[i]]; nx, ny = sim.cut_n[i]; ang = math.degrees(math.atan2(ny, nx))
        s = sp.rotate(-ang, resample=Image.BILINEAR)
        s = s.resize((max(2, int(sp.width * (0.55 + 0.45 * k))), max(2, int(sp.height * (1.18 - 0.18 * k)))), Image.BILINEAR)
        s = s.rotate(ang, resample=Image.BILINEAR, expand=True)
        im.alpha_composite(s, (int(p[i, 0] - s.width / 2 - nx * 3 * (1 - k)), int(p[i, 1] - s.height / 2 - ny * 3 * (1 - k))))


def draw_cut_fx(im, sim, fps):
    d = ImageDraw.Draw(im, "RGBA"); t = sim.vt
    for x, y, ux, uy, tc in sim.flash:                                  # вспышка линии реза вдоль клинка, 4 кадра
        a = 1 - (t - tc) / (4 / fps)
        if a <= 0: continue
        L = R * 1.9; d.line([(x - ux * L, y - uy * L), (x + ux * L, y + uy * L)], fill=(255, 250, 245, int(240 * a)), width=2)
    sim.flash = [f for f in sim.flash if t - f[4] < 4 / fps]
    keep = []
    for q in sim.drops:                                                 # 2–3 микро-капли
        a = t - q[4]
        if a > 0.28: continue
        x, y = q[0] + q[2] * a, q[1] + q[3] * a + 300 * a * a; r = 2.2 * (1 - a / 0.28) + 0.6
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 200, 215, int(220 * (1 - a / 0.28)))); keep.append(q)
    sim.drops = keep


# ---------------- хук ----------------
def hook_th(vt):
    """Клинок: стоит справа и поблёскивает → крадётся к моти → резкий взмах (проходит низ круга в TCUT)."""
    if vt < 0.45: return -0.12 + 0.03 * math.sin(vt * 6)
    if vt < 1.5: return -0.12 + 0.9 * smooth((vt - 0.45) / 1.05)
    k = min(1.0, (vt - 1.5) / 0.15); return 0.78 + (math.pi / 2 + 0.2 - 0.78) * k * k


_heart = draw_heart


def draw_hook(im, vt):
    """Моти внизу круга: улыбка → смотрит вправо → ахает от катаны → смиряется -_- → разрез пополам →
    две половинки округляются, смотрят друг на друга глазами-сердечками, над ними всплывают сердечки → уменьшаются до шариков."""
    yb = CY + R0 - 8; r0 = 40
    if vt < TCUT:
        face = "happy" if vt < 0.55 else "look_r" if vt < 0.9 else "shock_r" if vt < 1.3 else "meh"
        s = 0.04 * math.sin(vt * 7); dy = 0.0
        if 0.9 <= vt < 1.1: k = (vt - 0.9) / 0.2; dy = -20 * 4 * k * (1 - k); s = -0.14 * (1 - k)
        elif 1.1 <= vt < 1.4: s = 0.26 * _bend_env(vt - 1.1)
        sp, ax, ay = jelly_mochi(r0, s, face, 0); im.alpha_composite(sp, (int(CX - ax), int(yb + dy - ay)))
        return
    k = smooth((vt - TCUT) / 0.3); sh = smooth((vt - 2.55) / 0.3); r1 = r0 / math.sqrt(2); r = r1 + (R - r1) * sh
    for sg in (-1, 1):
        face = "happy" if vt < 1.95 else ("love_r" if sg < 0 else "love_l"); acc = "" if vt < 2.0 else ("tie" if sg < 0 else "bow")
        x = CX + sg * (5 + 25 * k); s = -0.22 * (1 - k) + (0.18 * _bend_env(vt - TCUT - 0.3) if vt > TCUT + 0.3 else 0)
        sp, ax, ay = jelly_mochi(max(8, int(round(r))), s, face, -sg * 10 * (1 - k), acc)
        im.alpha_composite(sp, (int(x - ax), int(yb - ay)))
    d = ImageDraw.Draw(im, "RGBA"); a = vt - TCUT
    if a < 0.14: d.line([(CX, yb - r0 * 2.2), (CX, yb + 4)], fill=(255, 250, 245, int(255 * (1 - a / 0.14))), width=3)
    rg = np.random.default_rng(4)
    for j in range(6):                                                    # капельки разреза
        vx, vy = rg.uniform(-160, 160), rg.uniform(-260, -120)
        if a < 0.45: x = CX + vx * a; y = yb - r0 + vy * a + 600 * a * a; rr = 3.2 * (1 - a / 0.45) + 1; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 200, 215, int(230 * (1 - a / 0.45))))
    for j in range(3):                                                    # сердечки между влюблёнными
        t0 = 1.98 + 0.22 * j
        if t0 < vt < t0 + 0.9:
            q = (vt - t0) / 0.9; _heart(d, CX + 10 * math.sin(q * 6 + j * 2), yb - 70 - 100 * q, 9 + 3 * j, int(255 * (1 - q) ** 1.2))


# ---------------- рендер ----------------
def run(out, fps=30, probe=False, t_from=0.0):
    sim = KatanaSim(1)
    bg, dust, shine = (None, None, None) if probe else make_bg(); ring = None if probe else ring_layer()
    glass = None if probe else LiquidGlass(CX, CY, R0, W, H); flies = None if probe else Fireflies(np.random.default_rng(3))
    tx, hud_xy = hud_layer("#01", [["Can ONE ball"], ["make ", ("8,000?", True)]], [["Each ball the ", ("KATANA", True)], ["cuts splits in 2"]], top=170)
    trans = None if probe else Transition(["HYDRAULIC", "PRESS"], 2, make_bg(shogun=False)[0], pair=True)
    TDUR = Transition.R(2.06 + Transition.DL) + 0.5; meet = None
    plate = None
    if not probe:                                                         # мягкая тёмная подложка под текстом (без рамки)
        x0, y0, x1, y1 = tx.getbbox(); x0, x1 = min(x0, hud_xy[0] - 250), max(x1, hud_xy[0] + 250); y1 = max(y1, hud_xy[1] + 300)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(pl).rounded_rectangle((x0 - 40, y0 - 34, x1 + 40, y1 + 34), 40, fill=(4, 6, 14, 175))
        plate = pl.filter(ImageFilter.GaussianBlur(26))
    t_tr, end, fall_v = None, 36.0, None
    hist = []; log = []
    ff = None if probe else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                                            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", out + ".v.mp4"], stdin=subprocess.PIPE)
    first_cut = None
    fi = -1
    while True:
        fi += 1; vt = fi / fps; st = vt - T0; on = st >= 0
        if vt >= end: break
        if t_tr is None and sim.t_done is not None: t_tr = sim.t_done + T0 + HOLD; end = t_tr + DROP - XF + TDUR
        u = None if t_tr is None else vt - t_tr
        hv = vt / HS                                                      # сценарное время хука
        if not on: sim.th = hook_th(hv)                                   # хук: клинок крадётся и взмахивает
        elif u is None or u < 0:
            slow = first_cut is not None and st - first_cut < 0.45           # короткое замедление на первом разрезе
            sdt = (0.3 if slow else 1.0) / fps
            sim.update(st)
            for _ in range(6): sim.step(sdt / 6)
            if first_cut is None and len(sim.ev9) and any(e[1] == "cut" for e in sim.ev9): first_cut = st
        log.append((round(vt, 2), sim.n, sim.phase))
        if probe: continue
        hist = (hist + [sim.th])[-9:]
        if vt < t_from: continue                                          # лёгкое превью: только хвост
        u2 = None if u is None else u - (DROP - XF)                       # время заставки
        if u2 is not None and u2 >= 0.35:                                 # заставка-переход
            im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); trans.draw(im, u2); ff.stdin.write(im.convert("RGB").tobytes()); continue
        if u is not None and u >= 0:                                      # масса проваливается вниз гравитацией
            if fall_v is None:                                            # люк раскрывается от центра к краям: центр падает первым
                y0 = sim.w.p[:, 1].copy(); rg = np.random.default_rng(5)
                dl = 0.45 * np.abs(sim.w.p[:, 0] - CX) / (W / 2) + 0.12 * (1 - y0 / H) + rg.uniform(0, 0.05, sim.n)
                fall_v = (y0, dl, rg.uniform(0.92, 1.08, sim.n) * 2100)
            y0, dl, g = fall_v; tt = np.maximum(0.0, u - dl); sim.w.p[:, 1] = y0 + 0.5 * g * tt * tt
        im = bg.copy(); off = int(vt * 14) % W
        pul = 0.55 + 0.45 * math.sin(vt * 1.3) ** 2
        im.alpha_composite(Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), shine, pul)); im.alpha_composite(dust.crop((off, 0, off + W, H)))
        flies.draw(im, vt)
        gk = 1.0 if sim.t_burst is None else max(0.0, 1 - (st - sim.t_burst) / 0.25)
        if gk > 0:
            glass.refract(im)
            jit = 0.0 if sim.phase == "screen" else max(0.0, sim.fill() / FULL_CIRCLE - 0.72) / 0.28 * (2.5 if sim.phase == "circle" else 5.0)
            rl = ring if gk >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), ring, gk)
            im.alpha_composite(rl, (int(np.random.uniform(-jit, jit)), int(np.random.uniform(-jit, jit))) if jit > 0.3 else (0, 0))
        if on: draw_balls(im, sim); draw_cut_fx(im, sim, fps)
        else: draw_hook(im, hv)
        if on: draw_katana(im, None, sim, hist, alpha=1.0 if u is None or u < 0 else 1 - smooth(u / 0.7))   # катана остаётся и после взрыва
        else: draw_katana(im, None, sim, hist, intro=hv > 1.45)
        zf, zc = 1.0, C
        if on:                                                            # пара: всегда видна с сиянием; на цели — находят друг друга
            P = sim.w.p; hpos = [P[0].copy(), P[1].copy()]; faces = ["happy", "happy"]; hl = 1.0
            if u is not None and u > -HOLD:
                h = u + HOLD
                if meet is None:
                    A0, B0 = hpos; M = (A0 + B0) / 2; M = np.array([min(max(M[0], 640), 1300), min(max(M[1], 150), H - 140)])
                    lft = 0 if A0[0] <= B0[0] else 1; meet = (A0, B0, M, lft)
                A0, B0, M, lft = meet; dst = [M + [(-14 if lft == 0 else 14), 0], M + [(14 if lft == 0 else -14), 0]]
                sp_ = min(1.0, h / 0.35)                                   # затемнение толпы, прожекторы на двоих
                kk = smooth((h - 0.35) / 1.15); hop = math.sin(math.pi * kk)
                for j, S0 in enumerate((A0, B0)):
                    hpos[j] = S0 + (dst[j] - S0) * kk; hpos[j][1] -= (40 + 0.08 * np.linalg.norm(B0 - A0)) * hop
                    oth = (B0 if j == 0 else A0)[0] - S0[0]
                    faces[j] = ("love_r" if dst[j][0] < M[0] else "love_l") if h > 1.5 else ("look_r" if oth > 0 else "look_l") if h > 0.2 else "happy"
                if u >= 0:                                                # люк: падают вместе, держась рядом
                    tt = max(0.0, u - (0.45 * abs(M[0] - CX) / (W / 2) + 0.12 * (1 - M[1] / H)))
                    for j in range(2): hpos[j] = dst[j] + [0, 0.5 * 2100 * tt * tt]
                elif h > 0.05:
                    dk = Image.new("L", (W, H), int(130 * sp_ * (1 - smooth((h - 2.3) / 0.4))))
                    g_ = ImageDraw.Draw(dk)
                    for q in hpos: g_.ellipse((q[0] - 46, q[1] - 46, q[0] + 46, q[1] + 46), fill=0)
                    dl_ = Image.new("RGBA", (W, H), (6, 4, 14, 0)); dl_.putalpha(dk.filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(dl_)
                zz = smooth((h - 1.3) / 0.5) * (1 - smooth((h - 2.2) / 0.45)); zf, zc = 1 + 0.9 * zz, M
            for j in range(2):
                draw_couple_member(im, hpos[j][0], hpos[j][1], 11, faces[j], "tie" if j == 0 else "bow", hl)
            if u is not None and -HOLD + 1.5 < u < 0:                    # сердечки над встретившимися
                d_ = ImageDraw.Draw(im, "RGBA"); h = u + HOLD
                for j in range(3):
                    q = (h - 1.55 - 0.18 * j) / 0.8
                    if 0 < q < 1: draw_heart(d_, M[0] + 6 * math.sin(q * 6 + j), M[1] - 26 - 60 * q, 5 + 2 * j, 255 * (1 - q))
        if gk > 0: im.alpha_composite(glass.shine if gk >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), glass.shine, gk))
        fl = max(0.0, 1 - abs(vt - TCUT) / 0.1)                           # вспышка разреза
        if fl > 0: im.alpha_composite(Image.new("RGBA", (W, H), (255, 236, 205, int(26 * fl))))
        if vt < 0.3: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - smooth(vt / 0.3))))))
        zk = 1 - smooth((hv - 2.45) / 1.6); im = zoom(im, 1.0 + 0.8 * zk, C * (1 - zk) + HOOK_C * zk)
        if zf > 1.001: im = zoom(im, zf, zc)
        ktx = smooth((vt - (T0 - 0.2)) / 0.45)
        if ktx > 0:
            kp = 0.0 if sim.t_burst is None else smooth((st - sim.t_burst) / 1.0)
            hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if kp > 0: hud.alpha_composite(plate if kp >= 1 else Image.blend(hud, plate, kp))
            hud.alpha_composite(tx); draw_big_counter(hud, sim.n, hud_xy); draw_total(hud, total_count(1, sim.n, TARGET), hud_xy)
            if u is not None and u > 0: ktx *= 1 - smooth(u / 0.8)
            if ktx < 1: hud.putalpha(hud.getchannel("A").point(lambda v: int(v * ktx)))
            im.alpha_composite(hud)
        if u2 is not None and u2 >= 0: trans.draw(im, u2)                               # наплыв тьмы заставки поверх провала
        ff.stdin.write(im.convert("RGB").tobytes())
    if probe:
        for t in (1, 3, 5, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28):
            print(t, [(c, ph) for tt, c, ph in log if abs(tt - t) < 0.02][:1])
        print("full", sim.t_full, "burst", sim.t_burst, "done", sim.t_done, "(sim time; +T0 for video)"); return
    ff.stdin.close(); ff.wait()
    ev = []; k = 0
    for t, kind, x, z, p in sim.ev9:
        t += T0
        if t >= t_tr: continue
        if kind == "cut":
            k += 1; ev.append((t, "whoosh", math.cos(sim.th), z, p)); ev.append((t + 0.01, "pop" if k % 2 else "bubble", x, z, p))
        else: ev.append((t, kind, x, z, p))
    hk = [(0.1, "furin", 0, 0.4, 0.8), (0.56, "tynk", 0.2, 0.15, 0), (0.92, "pop", 0.1, 0.1, 1.0), (0.95, "whoosh", 0.7, 0.3, 0.6),
           (1.32, "bubble", 0, 0.2, 0.3), (1.5, "whoosh", 0.6, 0.2, 1.0), (TCUT, "pop", 0, 0.1, 1.0), (TCUT + 0.01, "whoosh", 0, 0.1, 1.0),
           (TCUT + 0.08, "bubble", -0.2, 0.2, 0.8), (1.96, "tynk", -0.3, 0.15, 1), (2.06, "tynk", 0.3, 0.15, 2),
           (2.0, "bubble", 0, 0.3, 0.5), (2.22, "bubble", 0, 0.3, 0.6), (2.44, "bubble", 0, 0.3, 0.7), (2.75, "chime", 0, 0.3, 0.6)]   # хук
    ev += [(t * HS, *e) for t, *e in hk]
    t0 = t_tr + DROP - XF
    ev += [(t0 + t, kd, x, z, p) for t, kd, x, z, p in trans.events]
    ev += [(t_tr, "boom", 0, 0.4, 0.6), (t_tr + 0.05, "cascade", 0, 0.3, 1.0), (t_tr + 0.4, "cascade", -0.5, 0.4, 0.8), (t_tr + 0.75, "cascade", 0.5, 0.5, 0.6),
           (t_tr + 0.1, "fall", 0, 0.5, 1.0)]                             # люк открылся — масса уходит вниз
    for t in np.arange(1.1, 20, 0.9): ev.append((t, "furin", math.sin(t * 1.3) * 0.8, 0.5, 0.5))
    ev.append((0.0, "pad", 0, 0.6, round(end, 1)))                             # подложка: механика → заставка без обрыва
    td = t_tr - HOLD; rg = np.random.default_rng(9)                            # на цели звук не обрывается: шары оседают
    for k in range(26):
        tt = td + 0.05 + (k / 26) ** 1.4 * (HOLD + 0.2); ev.append((tt, "bubble" if k % 2 else "pop", float(rg.uniform(-0.8, 0.8)), 0.3, 0.8 * (1 - k / 26)))
    th0 = t_tr - HOLD                                                      # пара находит друг друга
    ev += [(th0 + 0.4, "whoosh", -0.4, 0.3, 0.5), (th0 + 0.55, "whoosh", 0.4, 0.3, 0.5), (th0 + 1.5, "tynk", -0.2, 0.15, 1), (th0 + 1.6, "tynk", 0.2, 0.15, 2),
           (th0 + 1.65, "bubble", 0, 0.3, 0.6), (th0 + 1.85, "bubble", 0, 0.3, 0.6), (th0 + 2.05, "bubble", 0, 0.3, 0.6)]
    stw = A.mix(end, ev); nf = int(0.3 * A.SR); stw[-nf:] *= np.linspace(1, 0, nf)[:, None] ** 2   # хвост: плавно в тишину
    A.write_wav(out + ".wav", stw)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out + ".v.mp4", "-ss", str(t_from), "-i", out + ".wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print(out)


if __name__ == "__main__":
    if sys.argv[1] == "probe": run(None, 30, probe=True)
    else: run(sys.argv[2] if len(sys.argv) > 2 else "out/s2d02/m01_katana.mp4", int(sys.argv[3]) if len(sys.argv) > 3 else 30,
              t_from=float(sys.argv[4]) if len(sys.argv) > 4 else 0.0)
