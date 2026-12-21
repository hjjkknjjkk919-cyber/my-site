"""s2d02 №3 — Лопасти-блендер ×3 (~37 с, 2D). Хук: пара (он — бабочка, она — бантик) вдвоём выпадает из люка заставки
на дно круга, влюблённо смотрит друг на друга → в центре раскручивается ротор, вихрь подхватывает их → игра.
В центре круга крутится ротор с 4 лопастями и закручивает вихрь: шар, по которому ударила лопасть, делится на 3
(все одного радиуса R). Из двух — n всегда чётное, цель 13,122 = 2·3⁸ честно забивает 1920×1080 при R=6.5.
Круг лопается → экран; ротор не пропадает, лопасти длиннее. На цели — первое свидание: находят друг друга и целуются
→ люк → заставка «GIANT GEAR #4» (уже весенняя гамма).
Запуск: python3 s2d02_blender.py render [out.mp4] [fps] [t_from]   |   python3 s2d02_blender.py probe"""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import audio9d as A
from refrules import HookWorld, blade_collide
from engine import World
from mochi_style import (W, H, CX, CY, R0, C, MOCHI, GOLD, SAKURA, smooth, make_bg, ring_layer, mochi, jelly_mochi, _bend_env,
                         Fireflies, zoom, Transition, LiquidGlass, draw_heart, hud_layer, draw_big_counter, total_count, draw_total, CoupleFinale)

HS = 1.5                                         # хук неспешный: сценарное время ×1.5
T0 = 2.3 * HS                                    # хук: пара падает из люка → влюблены → ротор раскручивается → вихрь
HOOK_C = np.array([960.0, 860.0])
R = 6.5                                          # один радиус для всех моти
TARGET = 13122                                   # 2·3⁸ — при R=6.5 ровно забивает 1920×1080 (плотность ~0.84)
V0 = 600.0
FULL_CIRCLE, FULL_SCREEN = 0.80, 0.84
HOLD, DROP, XF = CoupleFinale.HOLD, 1.6, 0.6     # на цели пара находит друг друга и целуется; люк; наплыв заставки
HUB = 30                                         # ступица ротора


class BlenderSim:
    def __init__(self, seed=3):
        self.rng = np.random.default_rng(seed)
        self.w = HookWorld(self.rng, self, v0=V0, normalize=True, R=R0)
        self.phase = "circle"; self.vt = 0.0; self.ev9 = []; self.speed = V0; self.kmax = 1
        self.cd = np.zeros(0); self.cut_t = np.zeros(0); self.t_full = self.t_burst = self.t_done = None
        self.th = 0.0; self.om = 5.0; self.flash = []; self.left = 1
        yb = CY + R0 - 8 - R                                               # пара (0 — он, 1 — она) после хука: на дне, вихрь их уносит
        self._add(np.array([[CX - 22, yb], [CX + 22, yb]]), np.array([[-0.9, -0.4], [-0.9, 0.4]]) * V0, np.array([0, 1]))
    def _add(self, p, v, col):
        p = np.atleast_2d(p); k = len(p)
        self.w.add(p, np.atleast_2d(v) if np.ndim(v) > 1 else np.tile(v, (k, 1)), R, col)
        self.cd = np.r_[self.cd, np.full(k, 0.25)]; self.cut_t = np.r_[self.cut_t, np.full(k, -9.0)]
    @property
    def n(self): return len(self.w.p)
    def fill(self):
        return self.n * R * R / (R0 * R0) if self.phase != "screen" else self.n * math.pi * R * R / (W * H)
    def blade_len(self): return 200.0 if self.phase != "screen" else 300.0
    def omega_target(self):
        if self.t_done is not None: return 0.0
        return float(np.interp(self.vt, [0, 4, 10, 18], [5.5, 6.5, 8.0, 9.0]))
    # --- хуки движка ---
    def walls(self, w):
        if self.phase != "screen": World._walls(w, self); return
        for ax, lo, hi in ((0, R, W - R), (1, R, H - R)):
            m = w.p[:, ax] < lo; w.p[m, ax] = lo; w.v[m, ax] = np.abs(w.v[m, ax])
            m = w.p[:, ax] > hi; w.p[m, ax] = hi; w.v[m, ax] = -np.abs(w.v[m, ax])
    def on_wall(self, w, idx, pts, ns):
        if len(idx) and self.phase == "circle":
            self.ev9.append((self.vt, "hit", float((pts[:, 0].mean() - CX) / (W / 2)), 0.15, 0.6))
    def substep(self, w, dt):
        self.cd -= dt
        self.om += (self.omega_target() - self.om) * min(1.0, dt * 1.5); self.th += self.om * dt
        f = self.fill() / (FULL_CIRCLE if self.phase != "screen" else FULL_SCREEN)
        self.speed = V0 * min(1.0, max(0.12, 1.15 - f)) * (0.15 if self.phase == "full" else 1.0)
        if self.t_done is not None: self.speed = V0 * 0.3
        if f > 0.4:
            for _ in range(2): w._relax()
        if self.phase == "screen": self.walls(w)
        rel = w.p - C; dist = np.maximum(np.linalg.norm(rel, axis=1), 1)    # вихрь: закрутка по ходу ротора
        tang = np.c_[-rel[:, 1], rel[:, 0]] / dist[:, None]
        kv = 0.55 * min(1.0, self.om / 6) * np.clip(1.2 - dist / (R0 * (2.2 if self.phase == "screen" else 1.0)), 0.2, 1)
        ki = 3.2 * min(1.0, self.om / 6) * (dist > self.blade_len() * 0.6)                # воронка тянет к лопастям
        if self.phase == "screen": kv = kv * 0.12; ki = ki * 0.0                          # после взрыва масса растекается по всему экрану, как в катане
        w.v += (tang * kv[:, None] - rel / dist[:, None] * ki[:, None]) * (V0 * dt)
        L = self.blade_len(); segs = []
        for k in range(4):
            a = self.th + k * math.pi / 2; u = np.array([math.cos(a), math.sin(a)]); segs.append((C + u * HUB, C + u * L))
        hit = blade_collide(w, segs, self.om, 7)
        if self.phase in ("circle", "screen") and self.t_done is None:
            cand = np.where(hit & (self.cd <= 0))[0]
            room = (TARGET - self.n) // 2 if self.phase == "screen" else 10 ** 9
            k = min(len(cand), self.left, max(0, room))
            if k > 0: self.left -= k; self.chop(self.rng.choice(cand, k, replace=False) if k < len(cand) else cand)
    def chop(self, idx):
        w = self.w; p0 = w.p[idx].copy(); k = len(idx)
        rel = p0 - C; dist = np.maximum(np.linalg.norm(rel, axis=1), 1)[:, None]; out = rel / dist; tg = np.c_[-out[:, 1], out[:, 0]]
        w.v[idx] = out * V0; self.cd[idx] = 0.25; self.cut_t[idx] = self.vt
        for sg in (-1, 1):                                                  # ещё двое — веером по бокам лопасти
            k0 = self.n; v = out * 0.6 + tg * sg * 0.8; v /= np.linalg.norm(v, axis=1)[:, None]
            self._add(p0 + tg * sg * R * 2.0, v * V0, self.rng.integers(0, len(MOCHI), k)); self.cut_t[k0:] = self.vt
        for q in p0[:5]: self.flash.append((float(q[0]), float(q[1]), self.vt))
        self.flash = self.flash[-60:]
        self.ev9.append((self.vt, "chop", float(np.clip((p0[:, 0].mean() - CX) / (W / 2), -1, 1)), 0.1, min(1.0, k / 20)))
    def step(self, dt): self.w.step(self, dt)
    def update(self, vt):
        self.vt = vt; n = self.n
        self.kmax = int(np.interp(vt, [0, 8, 11, 14, 17], [1, 2, 4, 10, 16])) if self.phase != "screen" else int(np.interp(vt, [17, 20, 23], [20, 35, 50]))
        self.left = self.kmax                                              # бюджет разрезов на кадр
        if self.phase == "circle" and self.fill() >= FULL_CIRCLE:
            self.phase = "full"; self.t_full = vt; self.ev9.append((vt, "chime", 0, 0, 1))
        if self.phase == "full" and vt >= self.t_full + 0.9:              # давление на пике → круг лопается
            self.phase = "screen"; self.t_burst = vt; w = self.w; w.R = 1e7; w.container = "screen"
            d = w.p - C; dist = np.maximum(np.linalg.norm(d, axis=1), 1); w.v = d / dist[:, None] * V0
            self.ev9 += [(vt, "cascade", 0, 0, 1.0), (vt, "boom", 0, 0, 1)]
        if self.phase == "screen" and self.t_done is None and n >= TARGET:
            self.t_done = vt; self.ev9.append((vt, "chime", 0, 0, 0.9))


# ---------------- графика ----------------
STEEL, STEEL_HI, STEEL_LO = (150, 156, 190), (226, 232, 255), (80, 84, 112)


def draw_rotor(im, th, om, L, alpha=1.0):
    """Ротор: размытый диск скорости, 4 изогнутые лопасти (сталь, розовая кромка), золотая ступица, хром-колпачок,
    едва заметные спирали вихря вокруг."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sp = min(1.0, om / 8)
    if sp > 0.05:                                                           # диск размытия + спирали вихря
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.ellipse((CX - L, CY - L, CX + L, CY + L), fill=(255, 220, 236, int(46 * sp)))
        for k in range(3):
            pts = []
            for s in np.linspace(0, 1, 40):
                a = -th * 0.35 + k * 2 * math.pi / 3 + s * 3.2; r = L * 0.9 + s * (R0 * 0.85 - L * 0.9)
                pts.append((CX + r * math.cos(a), CY + r * math.sin(a)))
            gd.line(pts, fill=(255, 200, 225, int(40 * sp)), width=3)
        lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)))
    ghosts = [(0.0, 1.0)] + ([(-0.16, 0.35), (-0.32, 0.15)] if sp > 0.3 else [])
    for off, ga in ghosts[::-1]:
        for k in range(4):
            a = th + off * sp + k * math.pi / 2; u = np.array([math.cos(a), math.sin(a)]); nrm = np.array([-u[1], u[0]])
            back, front = [], []
            for s in np.linspace(0, 1, 16):
                r = HUB * 0.8 + (L - HUB * 0.8) * s; wdt = 24 * (1 - s) + 7; bend = 18 * s * s
                c0 = C + u * r - nrm * bend; front.append(tuple(c0 + nrm * wdt / 2)); back.append(tuple(c0 - nrm * wdt / 2))
            poly = front + [tuple(C + u * (L + 6) - nrm * 18)] + back[::-1]
            al = int(255 * ga * alpha)
            d.polygon(poly, fill=STEEL + (al,)); d.line(front, fill=(255, 150, 190, al), width=3); d.line(back[2:], fill=STEEL_LO + (al,), width=2)
            d.line([front[3], front[11]], fill=STEEL_HI + (al,), width=2)
    a_ = int(255 * alpha)
    d.ellipse((CX - HUB - 6, CY - HUB - 6, CX + HUB + 6, CY + HUB + 6), fill=(60, 50, 70, a_))
    d.ellipse((CX - HUB, CY - HUB, CX + HUB, CY + HUB), fill=GOLD + (a_,))
    d.ellipse((CX - 14, CY - 14, CX + 14, CY + 14), fill=(200, 206, 230, a_)); d.ellipse((CX - 9, CY - 11, CX - 1, CY - 4), fill=(255, 255, 255, a_))
    for k in range(6):
        a = th + k * math.pi / 3; d.ellipse((CX + 22 * math.cos(a) - 3, CY + 22 * math.sin(a) - 3, CX + 22 * math.cos(a) + 3, CY + 22 * math.sin(a) + 3), fill=(120, 90, 50, a_))
    im.alpha_composite(lay)


def draw_balls(im, sim):
    w = sim.w; p = w.p; col = w.col % len(MOCHI); age = sim.vt - sim.cut_t
    fresh = np.where(age < 0.12)[0][:300]; fresh = fresh[fresh > 1]; fm = np.zeros(len(p), bool); fm[fresh] = True; fm[:2] = True   # пару рисуем отдельно
    sprites = [mochi(6, c) for c in range(len(MOCHI))]; off = sprites[0].width / 2
    ok = np.where(~fm & (p[:, 0] > -20) & (p[:, 0] < W + 20) & (p[:, 1] > -20) & (p[:, 1] < H + 20))[0]
    for i in ok: im.alpha_composite(sprites[col[i]], (int(p[i, 0] - off), int(p[i, 1] - off)))
    for i in fresh:                                                           # отрубленный: вспух → круглый
        k = age[i] / 0.12; sp = sprites[col[i]]; sc = 1.35 - 0.35 * k
        s = sp.resize((max(2, int(sp.width * sc)), max(2, int(sp.height * sc))), Image.BILINEAR)
        im.alpha_composite(s, (int(p[i, 0] - s.width / 2), int(p[i, 1] - s.height / 2)))


def draw_flash(im, sim):
    d = ImageDraw.Draw(im, "RGBA"); keep = []
    for x, y, t0 in sim.flash:                                                # искорка удара лопасти
        a = (sim.vt - t0) / 0.18
        if a >= 1: continue
        keep.append((x, y, t0)); r = 3 + 10 * a; al = int(220 * (1 - a))
        d.line([(x - r, y), (x + r, y)], fill=(255, 245, 250, al), width=2); d.line([(x, y - r), (x, y + r)], fill=(255, 245, 250, al), width=2)
    sim.flash = keep


# ---------------- хук ----------------
def hook_rotor(hv):
    """Ротор в хуке: стоит → с 1.3 раскручивается. Возвращает (угол, ω)."""
    if hv < 1.3: return 0.3, 0.0
    k = hv - 1.3; om = 6 * min(1.0, k / 0.8); return 0.3 + 3.75 * k * min(1.0, k / 0.8) * HS, om


def draw_hook(im, hv):
    """Пара выпадает из люка на дно круга (он, потом она) → смотрят друг на друга, сердечки → в центре загудел ротор:
    оба ахают и оглядываются на него → вихрь подхватывает их, кружит по дну — «вииии» → уменьшаются до шариков."""
    yb = CY + R0 - 8; r0 = 40; sh = smooth((hv - 1.95) / 0.3); r = r0 + (R - r0) * sh
    sw = smooth((hv - 1.62) / 0.4)                                           # вихрь уносит их по дуге дна влево
    for j, (sg, t0, acc) in enumerate(((-1, 0.05, "tie"), (1, 0.3, "bow"))):
        if hv < t0: continue
        tl = t0 + 0.55
        if hv < tl:
            k = (hv - t0) / 0.55; x = CX + sg * (r0 * 0.95 + 4); y = -80 + (yb + 80) * k * k; s = -0.22 * min(1, k * 1.5); ang = 0
        else:
            a = math.pi / 2 + sw * 0.55 + sg * (r0 * 0.95 + 4) / (R0 - 8) * (1 - sh) + sg * 22 / (R0 - 8) * sh
            x = CX + (R0 - 8) * math.cos(a); y = CY + (R0 - 8) * math.sin(a); s = 0.38 * _bend_env(hv - tl); ang = -math.degrees(a - math.pi / 2)
        face = "happy"
        if hv >= 1.62: face = "happy"
        elif hv >= 1.3: face = "shock"
        elif hv >= 0.95: face = "love_r" if sg < 0 else "love_l"
        elif hv >= tl: face = "look_r" if sg < 0 else "look_l"
        sp, ax, ay = jelly_mochi(max(7, int(round(r))), s, face, ang, acc); im.alpha_composite(sp, (int(x - ax), int(y - ay)))
    d = ImageDraw.Draw(im, "RGBA")
    for j in range(3):
        t0 = 1.0 + 0.12 * j
        if t0 < hv < min(t0 + 0.6, 1.3):
            q = (hv - t0) / 0.6; draw_heart(d, CX + 8 * math.sin(q * 6 + j * 2), yb - 70 - 90 * q, 8 + 3 * j, 255 * (1 - q) ** 1.2)


# ---------------- рендер ----------------
def run(out, fps=30, probe=False, t_from=0.0):
    sim = BlenderSim()
    bg, dust, shine = (None, None, None) if probe else make_bg(); ring = None if probe else ring_layer()
    glass = None if probe else LiquidGlass(CX, CY, R0, W, H); flies = None if probe else Fireflies(np.random.default_rng(3))
    tx, hud_xy = hud_layer("#03", [["Can TWO balls"], ["make ", ("13,122?", True)]], [["Each ball the ", ("BLADES", True), " hit"], ["becomes 3"]], top=170)
    trans = None if probe else Transition(["GIANT", "GEAR"], 4, make_bg(shogun=False, palette="spring")[0], pair=True)   # дальше — весна
    TDUR = Transition.R(2.06 + Transition.DL) + 0.5; fin = CoupleFinale(r=10, kiss=True)
    plate = None
    if not probe:
        x0, y0, x1, y1 = tx.getbbox(); x0, x1 = min(x0, hud_xy[0] - 250), max(x1, hud_xy[0] + 250); y1 = max(y1, hud_xy[1] + 300)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(pl).rounded_rectangle((x0 - 40, y0 - 34, x1 + 40, y1 + 34), 40, fill=(4, 6, 14, 175))
        plate = pl.filter(ImageFilter.GaussianBlur(26))
    t_tr, end, fall = None, 44.0, None; log = []
    ff = None if probe else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                                            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", out + ".v.mp4"], stdin=subprocess.PIPE)
    fi = -1
    while True:
        fi += 1; vt = fi / fps; st = vt - T0
        if vt >= end: break
        if t_tr is None and sim.t_done is not None: t_tr = sim.t_done + T0 + HOLD; end = t_tr + DROP - XF + TDUR
        u = None if t_tr is None else vt - t_tr
        if st >= 0 and (u is None or u < 0):
            sim.update(st)
            for _ in range(6): sim.step(1 / fps / 6)
        log.append((round(vt, 2), sim.n, sim.phase))
        if probe or vt < t_from: continue
        u2 = None if u is None else u - (DROP - XF)
        if u2 is not None and u2 >= 0.35:                                     # заставка-переход
            im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); trans.draw(im, u2); ff.stdin.write(im.convert("RGB").tobytes()); continue
        if u is not None and u >= 0:                                          # люк: масса уходит вниз от центра к краям
            if fall is None:
                y0 = sim.w.p[:, 1].copy(); rg = np.random.default_rng(5)
                fall = (y0, 0.45 * np.abs(sim.w.p[:, 0] - CX) / (W / 2) + 0.12 * (1 - y0 / H) + rg.uniform(0, 0.05, sim.n), rg.uniform(0.92, 1.08, sim.n) * 2100)
            y0, dl, g = fall; tt = np.maximum(0.0, u - dl); sim.w.p[:, 1] = y0 + 0.5 * g * tt * tt
        hv = vt / HS
        im = bg.copy(); off = int(vt * 14) % W
        im.alpha_composite(Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), shine, 0.55 + 0.45 * math.sin(vt * 1.3) ** 2)); im.alpha_composite(dust.crop((off, 0, off + W, H)))
        flies.draw(im, vt)
        gk = 1.0 if sim.t_burst is None else max(0.0, 1 - (st - sim.t_burst) / 0.25)
        if gk > 0:
            glass.refract(im)
            jit = 0.0 if sim.phase == "screen" else max(0.0, sim.fill() / FULL_CIRCLE - 0.72) / 0.28 * (2.5 if sim.phase == "circle" else 5.0)
            rl = ring if gk >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), ring, gk)
            im.alpha_composite(rl, (int(np.random.uniform(-jit, jit)), int(np.random.uniform(-jit, jit))) if jit > 0.3 else (0, 0))
        zf, zc = 1.0, C
        if st >= 0:
            draw_balls(im, sim); draw_flash(im, sim)
            ra = 1.0 if u is None or u < 0 else 1 - smooth(u / 0.7)             # ротор не пропадает до люка
            draw_rotor(im, sim.th, sim.om, sim.blade_len(), ra)
            zf, zc = fin.draw(im, sim.w.p[0], sim.w.p[1], u); zc = C if zc is None else zc
        else:
            th, om = hook_rotor(hv); draw_rotor(im, th, om, 200); draw_hook(im, hv)
        if gk > 0: im.alpha_composite(glass.shine if gk >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), glass.shine, gk))
        if vt < 0.5:                                                          # тьма заставки уходит
            im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - smooth(vt / 0.5))))))
        zk = 1 - smooth((hv - 1.95) / 1.1); im = zoom(im, 1.0 + 0.8 * zk, C * (1 - zk) + HOOK_C * zk)
        if zf > 1.001: im = zoom(im, zf, zc)
        ktx = smooth((vt - (T0 - 0.2)) / 0.45)
        if ktx > 0:
            kp = 0.0 if sim.t_burst is None else smooth((st - sim.t_burst) / 1.0)
            hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if kp > 0: hud.alpha_composite(plate if kp >= 1 else Image.blend(hud, plate, kp))
            hud.alpha_composite(tx); draw_big_counter(hud, sim.n, hud_xy); draw_total(hud, total_count(3, sim.n, TARGET), hud_xy)
            if u is not None and u > 0: ktx *= 1 - smooth(u / 0.8)
            if ktx < 1: hud.putalpha(hud.getchannel("A").point(lambda v: int(v * ktx)))
            im.alpha_composite(hud)
        if u2 is not None and u2 >= 0: trans.draw(im, u2)
        ff.stdin.write(im.convert("RGB").tobytes())
    if probe:
        for t in (5, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30):
            print(t, [(c, ph) for tt, c, ph in log if abs(tt - t) < 0.02][:1])
        print("full", sim.t_full, "burst", sim.t_burst, "done", sim.t_done, "end", round(end, 2), "(sim time; +T0 for video)"); return
    ff.stdin.close(); ff.wait()
    ev = []
    for t, kind, x, z, p in sim.ev9:
        t += T0
        if t >= t_tr: continue
        if kind == "chop": ev += [(t, "pop", x - 0.05, z, p), (t + 0.04, "bubble", x + 0.05, z, p)]
        else: ev.append((t, kind, x, z, p))
    hk = [(0.05, "fall", -0.1, 0.4, 1.0), (0.3, "fall", 0.1, 0.4, 0.8), (0.62, "thump", -0.1, 0.2, 0.5), (0.62, "pop", -0.1, 0.1, 0.8),
          (0.84, "thump", 0.1, 0.2, 0.5), (0.84, "bubble", 0.1, 0.1, 0.8), (1.02, "tynk", -0.2, 0.15, 1), (1.1, "tynk", 0.2, 0.15, 2),
          (1.12, "bubble", 0, 0.3, 0.5), (1.32, "pop", 0, 0.1, 1.0), (1.62, "whoosh", -0.4, 0.2, 1.0), (1.75, "whoosh", -0.7, 0.3, 0.8),
          (2.2, "chime", 0, 0.3, 0.6)]   # хук
    ev += [(t * HS, *e) for t, *e in hk] + CoupleFinale.events(t_tr - HOLD)
    ev.append((1.3 * HS, "whirr", 0, 0.3, round(t_tr - HOLD + 1.0 - 1.3 * HS, 1)))     # мотор: от раскрутки до цели
    t0 = t_tr + DROP - XF
    ev += [(t0 + t, kd, x, z, p) for t, kd, x, z, p in trans.events]
    ev += [(t_tr, "boom", 0, 0.4, 0.6), (t_tr + 0.05, "cascade", 0, 0.3, 1.0), (t_tr + 0.4, "cascade", -0.5, 0.4, 0.8), (t_tr + 0.75, "cascade", 0.5, 0.5, 0.6), (t_tr + 0.1, "fall", 0, 0.5, 1.0)]
    for t in np.arange(1.1, 20, 0.9): ev.append((t, "furin", math.sin(t * 1.3) * 0.8, 0.5, 0.5))
    ev.append((0.0, "pad", 0, 0.6, round(end, 1)))
    td = t_tr - HOLD; rg = np.random.default_rng(9)
    for k in range(26):
        tt = td + 0.05 + (k / 26) ** 1.4 * 1.2; ev.append((tt, "bubble" if k % 2 else "pop", float(rg.uniform(-0.8, 0.8)), 0.3, 0.8 * (1 - k / 26)))
    A.set_pack("bowl"); stw = A.mix(end, ev); nf = int(0.3 * A.SR); stw[-nf:] *= np.linspace(1, 0, nf)[:, None] ** 2
    A.write_wav(out + ".wav", stw)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out + ".v.mp4", "-ss", str(t_from), "-i", out + ".wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print(out)


if __name__ == "__main__":
    if sys.argv[1] == "probe": run(None, 30, probe=True)
    else: run(sys.argv[2] if len(sys.argv) > 2 else "out/s2d02/m03_blender.mp4", int(sys.argv[3]) if len(sys.argv) > 3 else 30,
              t_from=float(sys.argv[4]) if len(sys.argv) > 4 else 0.0)
