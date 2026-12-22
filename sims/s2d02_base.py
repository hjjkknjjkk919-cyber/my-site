"""Общий движок механик s2d02 (#4+): сезонный фон + герой гаммы, погода (дождь/молнии/листья/снег/гирлянды), стекло + лоза,
хук пары, темп роста по кривой, переполнение → взрыв → экран → люк (ПРАВИЛО из плана), HUD + TOTAL, финал пары
с сюжетной вставкой, заставка следующей механики, 9D-звук.
Механика = класс-наследник BaseSim (инструмент: tool_step / collide / draw_tool / story) + словарь SPEC."""
import math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import audio9d as A
from refrules import HookWorld
from engine import World
from weather import Weather
from mochi_style import (W, H, CX, CY, R0, C, MOCHI, smooth, make_bg, ring_layer, mochi, jelly_mochi, _bend_env,
                         Fireflies, zoom, Transition, LiquidGlass, draw_heart, hud_layer, draw_big_counter, total_count, draw_total, CoupleFinale,
                         NAMES, name_layer, put_hud)

import autocam
HS = autocam.HS                                  # хук бодрый: сценарное время ×1.15
HV0 = 0.42                                       # хук стартует с середины падения (уточняется в run по хореографии)
def hv2vt(hv): return (hv - HV0) * HS
T0 = hv2vt(2.3)
HOOK_C = np.array([960.0, 780.0])          # крупный план хука: видно и дно круга (пара), и инструмент в центре
V0 = 600.0
FULL_CIRCLE, FULL_SCREEN = 0.80, 0.84
HOLD, DROP, XF = CoupleFinale.HOLD, 1.6, 0.6
T_FULL, T_SCREEN = 15.5, 4.6                     # темп: круг полон к ~15.5 с, после взрыва до цели ~4.6 с


def _ease(x): return min(1.0, max(0.0, x)) ** 0.75          # быстрее в начале: середина не пустая


class BaseSim:
    R = 6.5; TARGET = 10000; GAIN = 1            # GAIN — сколько новых шаров даёт один удар
    SCREEN = True                                # False: финал внутри круга (круг забит под завязку, без взрыва)
    PAL = MOCHI                                  # палитра шаров механики (в тон фону)
    T_FULL_C = 18.0                              # темп для финала в круге
    FLOOR = R0 - 8                                                       # радиус «пола» круга (у шестерни — вершины зубьев венца)
    SPEEDK = 1.0; AIM = 1.2; PULL = 1.0; CD_CIRCLE = 0.25; CD_SCREEN = 0.05                                   # лёгкое притяжение к инструменту — только в круге (на экране нельзя, ПРАВИЛО)
    def __init__(self, seed=3):
        self.rng = np.random.default_rng(seed); self.V = V0 * self.SPEEDK
        self.w = HookWorld(self.rng, self, v0=V0*self.SPEEDK, normalize=True, R=self.FLOOR + 8)
        self.phase = "circle"; self.vt = 0.0; self.ev9 = []; self.speed = self.V; self.left = 0
        self.cd = np.zeros(0); self.cut_t = np.zeros(0); self.t_full = self.t_burst = self.t_done = None
        self.flash = []; self.n_b = None; self.ks = 0.0                     # ks — 0..1 «инструмент вырос под экран»
        yb = CY + self.FLOOR - self.R
        p0 = np.array([[CX - 22, yb], [CX + 22, yb]]); dv = self.pull_center() - p0; dv /= np.linalg.norm(dv, axis=1)[:, None]   # сразу к инструменту: первый удар без паузы
        dv = dv + np.array([[-0.18, 0], [0.18, 0]]); dv /= np.linalg.norm(dv, axis=1)[:, None]
        self._add(p0, dv * self.V, np.array([0, 1]))
    # --- инструмент (переопределяется) ---
    def tool_area(self): return 0.0
    def tool_step(self, dt): pass
    def collide(self, w, dt): return np.zeros(len(w.p), bool)
    def hit_fx(self, idx, p0): pass
    def pull_center(self): return C
    # --- общее ---
    def _add(self, p, v, col):
        p = np.atleast_2d(p); k = len(p)
        self.w.add(p, v, self.R, col); self.cd = np.r_[self.cd, np.full(k, 0.25)]; self.cut_t = np.r_[self.cut_t, np.full(k, -9.0)]
    @property
    def n(self): return len(self.w.p)
    def fill(self):
        A_ = (math.pi * (self.FLOOR + 8) ** 2 if self.phase != "screen" else W * H) - self.tool_area()
        return self.n * math.pi * self.R * self.R / max(A_, 1.0)
    def n_full_est(self): return FULL_CIRCLE * (math.pi * (self.FLOOR + 8) ** 2 - self.tool_area()) / (math.pi * self.R ** 2) * 1.04
    def n_des(self, t):
        if not self.SCREEN: return 2 * (self.TARGET / 2) ** _ease(t / self.T_FULL_C)
        if self.phase != "screen": return 2 * (self.n_full_est() / 2) ** _ease(t / T_FULL)
        k = min(1.0, max(0.0, (t - self.t_burst) / T_SCREEN)); return self.n_b * (self.TARGET / self.n_b) ** k
    def walls(self, w):
        if self.phase != "screen": World._walls(w, self); return
        for ax, lo, hi in ((0, self.R, W - self.R), (1, self.R, H - self.R)):
            m = w.p[:, ax] < lo; w.p[m, ax] = lo; w.v[m, ax] = np.abs(w.v[m, ax])
            m = w.p[:, ax] > hi; w.p[m, ax] = hi; w.v[m, ax] = -np.abs(w.v[m, ax])
    def on_wall(self, w, idx, pts, ns):
        if len(idx) and self.phase == "circle":                           # отскок чуть к центру: ломает «вечные хорды» бильярда
            v = w.v[idx]; sp = np.maximum(np.linalg.norm(v, axis=1), 1e-6)[:, None]
            tg = self.pull_center() - w.p[idx]; tg /= np.maximum(np.linalg.norm(tg, axis=1), 1e-6)[:, None]
            nv = v / sp + tg * self.AIM + self.rng.normal(0, 0.18, (len(idx), 2)); w.v[idx] = nv / np.maximum(np.linalg.norm(nv, axis=1), 1e-6)[:, None] * sp
            self.ev9.append((self.vt, "hit", float((pts[:, 0].mean() - CX) / (W / 2)), 0.15, 0.5))
    def substep(self, w, dt):
        self.cd -= dt; self.tool_step(dt)
        f = self.fill() / (FULL_CIRCLE if self.phase != "screen" else FULL_SCREEN)
        self.speed = self.V * min(1.0, max(0.12, 1.15 - f)) * (0.15 if self.phase == "full" else 1.0)
        if self.t_done is not None: self.speed = self.V * 0.3
        if f > 0.4:
            for _ in range(2): w._relax()
        if self.phase == "screen": self.walls(w)
        if self.phase != "screen" and self.PULL > 0:
            rel = w.p - self.pull_center(); dist = np.maximum(np.linalg.norm(rel, axis=1), 1)[:, None]; w.v -= rel / dist * (self.PULL * self.V * dt)
        hit = self.collide(w, dt)
        if self.phase in ("circle", "screen") and self.t_done is None:
            cand = np.where(hit & (self.cd <= 0))[0]
            k = min(len(cand), self.left, max(0, (self.TARGET - self.n) // self.GAIN))
            if k > 0:
                self.left -= k; idx = self.rng.choice(cand, k, replace=False) if k < len(cand) else cand; self.split(idx)
    def split(self, idx):
        w = self.w; p0 = w.p[idx].copy(); k = len(idx)
        rel = p0 - self.hit_center(p0); dist = np.maximum(np.linalg.norm(rel, axis=1), 1)[:, None]; out = rel / dist; tg = np.c_[-out[:, 1], out[:, 0]]
        w.v[idx] = out * self.V; self.cd[idx] = self.CD_CIRCLE if self.phase != "screen" else self.CD_SCREEN; self.cut_t[idx] = self.vt
        for g in range(self.GAIN):
            k0 = self.n; sg = 1 if g % 2 == 0 else -1; v = out * 0.7 + tg * sg * 0.7; v /= np.linalg.norm(v, axis=1)[:, None]
            self._add(p0 + (out * 0.5 + tg * sg) * self.R * 2.0, v * self.V, self.rng.integers(0, len(self.PAL), k)); self.cut_t[k0:] = self.vt
        for q in p0[:5]: self.flash.append((float(q[0]), float(q[1]), self.vt))
        self.flash = self.flash[-60:]; self.hit_fx(idx, p0)
        self.ev9.append((self.vt, "split", float(np.clip((p0[:, 0].mean() - CX) / (W / 2), -1, 1)), 0.1, min(1.0, k / 20)))
    def hit_center(self, p0): return C
    def step(self, dt): self.w.step(self, dt)
    def update(self, vt, fps=30):
        self.vt = vt; n = self.n
        self.left = int(max(0, math.ceil((self.n_des(vt + 1.0 / fps) - n) / self.GAIN)))
        if not self.SCREEN:                                                # финал в круге: цель = круг забит
            if self.t_done is None and n >= self.TARGET: self.t_done = vt; self.ev9.append((vt, "chime", 0, 0, 0.9)); self.on_done()
            return
        if self.phase == "circle" and self.fill() >= FULL_CIRCLE:
            self.phase = "full"; self.t_full = vt; self.ev9.append((vt, "chime", 0, 0, 1))
        if self.phase == "full" and vt >= self.t_full + 0.9:                 # давление на пике → круг лопается
            self.phase = "screen"; self.t_burst = vt; self.n_b = max(2, n); w = self.w; w.R = 1e7; w.container = "screen"
            d = w.p - C; dist = np.maximum(np.linalg.norm(d, axis=1), 1); w.v = d / dist[:, None] * self.V
            self.ev9 += [(vt, "cascade", 0, 0, 1.0), (vt, "boom", 0, 0, 1)]
        if self.t_burst is not None: self.ks = smooth((vt - self.t_burst) / 1.0)
        if self.phase == "screen" and self.t_done is None and n >= self.TARGET:
            self.t_done = vt; self.ev9.append((vt, "chime", 0, 0, 0.9)); self.on_done()
    def on_done(self): pass


# ---------------- общая графика ----------------
def draw_balls(im, sim):
    w = sim.w; p = w.p; col = w.col % len(sim.PAL); age = sim.vt - sim.cut_t
    tr = np.where((age < 0.3) & (np.arange(len(p)) > 1))[0][:400]
    if len(tr):                                                               # «разбрызгиватель»: новорождённые летят со шлейфом
        d = ImageDraw.Draw(im, "RGBA")
        for i in tr:
            k = 1 - age[i] / 0.3; v = w.v[i]; c_ = sim.PAL[col[i]]
            d.line([(p[i, 0] - v[0] * 0.05 * k, p[i, 1] - v[1] * 0.05 * k), (p[i, 0], p[i, 1])], fill=c_ + (int(150 * k),), width=max(2, int(sim.R * 0.8)))
    fresh = np.where(age < 0.12)[0][:300]; fresh = fresh[fresh > 1]; fm = np.zeros(len(p), bool); fm[fresh] = True; fm[:2] = True   # пару рисуем отдельно
    pal = tuple(tuple(c_) for c_ in sim.PAL); sprites = [mochi(int(round(sim.R)), c, pal) for c in range(len(pal))]; off = sprites[0].width / 2
    ok = np.where(~fm & (p[:, 0] > -20) & (p[:, 0] < W + 20) & (p[:, 1] > -20) & (p[:, 1] < H + 20))[0]
    for i in ok: im.alpha_composite(sprites[col[i]], (int(p[i, 0] - off), int(p[i, 1] - off)))
    for i in fresh:                                                           # новорождённый: вспух → круглый
        k = age[i] / 0.12; sp = sprites[col[i]]; sc = 1.35 - 0.35 * k
        s = sp.resize((max(2, int(sp.width * sc)), max(2, int(sp.height * sc))), Image.BILINEAR)
        im.alpha_composite(s, (int(p[i, 0] - s.width / 2), int(p[i, 1] - s.height / 2)))


def draw_flash(im, sim, col=(255, 245, 250)):
    d = ImageDraw.Draw(im, "RGBA"); keep = []
    for x, y, t0 in sim.flash:
        a = (sim.vt - t0) / 0.18
        if a >= 1: continue
        keep.append((x, y, t0)); r = 3 + 10 * a; al = int(220 * (1 - a))
        d.line([(x - r, y), (x + r, y)], fill=col + (al,), width=2); d.line([(x, y - r), (x, y + r)], fill=col + (al,), width=2)
    sim.flash = keep


def sparkle(d, x, y, r, a=230, col=(255, 248, 252)):
    d.polygon([(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y), (x + r * 0.22, y + r * 0.22), (x, y + r), (x - r * 0.22, y + r * 0.22),
               (x - r, y), (x - r * 0.22, y - r * 0.22)], fill=col + (int(a),))


def draw_hook_pair(im, hv, sim_R, faces=None, floor=R0 - 8, land=None, style=None):
    if style is not None:                                                  # своя хореография падения (hook_moves)
        import hook_moves; return hook_moves.pair_hook(im, hv, sim_R, style, floor, land)
    """Пара выпадает из люка заставки на дно круга (он, потом она) → смотрят друг на друга, сердечки → инструмент
    оживает (1.3): ахают → 1.62 решимость → 1.95 уменьшаются до шариков игры. faces(hv, sg) может переопределить лицо."""
    yb = CY + floor; r0 = 40; sh = smooth((hv - 1.95) / 0.3); r = r0 + (sim_R - r0) * sh; poses = []
    for sg, t0, acc in ((-1, 0.05, "tie"), (1, 0.3, "bow")):
        if hv < t0: continue
        tl = t0 + 0.55
        if hv < tl:
            k = (hv - t0) / 0.55; th_ = 0.0 if land is None or len(land) < 3 else land[2]; x = (CX if land is None else land[0]) + sg * (r0 * 0.95 + 4) * math.cos(th_); y = -80 + ((yb if land is None else land[1] + sg * (r0 * 0.95 + 4) * math.sin(th_)) + 80) * k * k; s = -0.22 * min(1, k * 1.5); ang = 0
        else:
            a = math.pi / 2 - sg * (r0 * 0.95 + 4) / floor * (1 - sh) - sg * 22 / floor * sh
            x = CX + floor * math.cos(a); y = CY + floor * math.sin(a); s = 0.38 * _bend_env(hv - tl); ang = -math.degrees(a - math.pi / 2)
            if land is not None:                                              # площадка трассы: ровная или склон (land[2] — угол спуска вправо)
                th_ = land[2] if len(land) > 2 else 0.0; off_ = sg * ((r0 * 0.95 + 4) * (1 - sh) + 22 * sh)
                x = land[0] + off_ * math.cos(th_); y = land[1] + off_ * math.sin(th_); ang = -math.degrees(th_)
        face = "happy"
        if hv >= 1.62: face = "happy"
        elif hv >= 1.3: face = "shock"
        elif hv >= 0.95: face = "love_r" if sg < 0 else "love_l"
        elif hv >= tl: face = "look_r" if sg < 0 else "look_l"
        if faces: face = faces(hv, sg) or face
        sp, ax, ay = jelly_mochi(max(7, int(round(r))), s, face, ang, acc); im.alpha_composite(sp, (int(x - ax), int(y - ay)))
        poses.append((x, y, r, sg))
    d = ImageDraw.Draw(im, "RGBA")
    for j in range(3):
        t0 = 1.0 + 0.12 * j
        if t0 < hv < min(t0 + 0.6, 1.3):
            q = (hv - t0) / 0.6; hx_, hy_ = (CX, yb) if land is None else land[:2]; draw_heart(d, hx_ + 8 * math.sin(q * 6 + j * 2), hy_ - 70 - 90 * q, 8 + 3 * j, 255 * (1 - q) ** 1.2)
    return poses


# ---------------- камера ----------------
def make_shot(M):
    """Камера хука механики M и замок к ней. Настройки модуля (необязательно): HOOK_C, HOOK_Z — крупный план, CAM_OUT — когда
    отъезд (время hv), FIG — рамка фигуры (по умолчанию круг с ободком), CAM_AXIS, CAM_NEAR — допуски проверки."""
    global HV0, T0                                                       # хук без пустоты: старт, когда пара уже в кадре
    S = M.SPEC; land = getattr(M, "LAND", None); fl = M.Sim.FLOOR; kw = dict(z=getattr(M, "HOOK_Z", 1.8), c=getattr(M, "HOOK_C", HOOK_C), pair=(land[0], land[1]) if land is not None else (CX, CY + fl))
    if S.get("hook"):
        import hook_moves; HV0 = max(0.0, hook_moves.enter_hv(S["hook"], fl, land, autocam.view_top(kw["c"], kw["z"])))
    T0 = hv2vt(2.3)
    shot = autocam.Shot(HV0, getattr(M, "CAM_OUT", 1.5), 2.3, **kw)
    fig = getattr(M, "FIG", None if getattr(M, "NO_GLASS", False) else autocam.RING)
    return shot, autocam.Guard(str(S["k"]), shot, fig, axis=getattr(M, "CAM_AXIS", 0.05), near=getattr(M, "CAM_NEAR", 62.0))


def hook_poses(M, hv):
    import hook_moves; return hook_moves.hook_poses(hv, M.Sim.R, M.SPEC.get("hook"), M.Sim.FLOOR, getattr(M, "LAND", None))


# ---------------- рендер ----------------
def run(M, out, fps=30, probe=False, t_from=0.0):
    """M — модуль механики: Sim, SPEC (tag, q, rule, k, pal, next_words, next_pal, kiss, fin_r),
    draw_tool(im, sim, alpha, hook_hv), story(im, sim, fin, h), hook_events, story_events(th0), sound(kind, t, x, z, p)."""
    S = M.SPEC; sim = M.Sim()
    if not probe: import refgate; refgate.check(S, M.__file__)       # копия референса — только со свежим листом сравнения
    global HV0, T0                                                       # хук без пустоты: старт, когда пара уже в кадре
    shot, guard = make_shot(M)                                           # одна камера на все механики + замок (autocam.py)
    if probe: bg = dust = shine = ring = glass = flies = wth = None
    else:
        bg, dust, shine = make_bg(shogun=True, palette=S["pal"], look=S.get("look", S["k"])); ring = ring_layer(S.get("ring", "sakura"))
        glass = LiquidGlass(CX, CY, R0, W, H); flies = Fireflies(np.random.default_rng(3))
        wth = Weather(S["pal"], 50.0, garland=bg.info.get("garland", ()), seed=S.get("wseed", 3), rain=bg.info.get("rain"))
    tx, hud_xy = name_layer(S["tag"], NAMES.get(S["k"], " ".join(S.get("name", []))))
    trans = None if probe else Transition(S["next_words"], S.get("next_num", S["k"] + 2), make_bg(shogun=False, palette=S["next_pal"], look=S.get("next_look", S["k"] + 1))[0], pair=True)
    TDUR = Transition.R(2.06 + Transition.DL) + 0.5; fin = CoupleFinale(r=S.get("fin_r", 13), kiss=S.get("kiss", False), zmax=1.6, outline=True); fin.meet_at = S.get("meet"); fin.dim_col = S.get("dim_col", (6, 4, 14))
    if glass is not None and hasattr(M, "glass_edit"): M.glass_edit(glass)
    t_tr, end, fall = None, 46.0, None; log = []
    import os; stills = [float(v) for v in os.environ.get("STILLS", "").split(",") if v]   # STILLS=t1,t2 — только кадры-проверки (jpg), без видео
    class _Still:
        def __init__(s_): s_.stdin = s_; s_.vt = 0.0
        def write(s_, b): Image.frombytes("RGB", (W, H), b).save(f"{out}_{s_.vt:05.2f}.jpg", quality=88)
    # SEG=a,b — только кадры [a, b) секунд в отдельный файл (b пусто — до конца + звук): параллельный рендер, см. fast_render.py
    seg = os.environ.get("SEG"); fa, fb = 0, 10 ** 9
    if seg: a_, b_ = seg.split(","); fa = round(float(a_) * fps); fb = round(float(b_) * fps) if b_ else fb
    vout = out + (f".seg{fa:05d}.mp4" if seg else ".v.mp4") if out else None
    ff = None if probe else (_Still() if stills else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                                            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", vout], stdin=subprocess.PIPE))
    fi = -1
    while True:
        fi += 1; vt = fi / fps; st = vt - T0
        if vt >= end: break
        if fi >= fb: ff.stdin.close(); ff.wait(); return sim
        if t_tr is None and sim.t_done is not None: t_tr = sim.t_done + T0 + HOLD; end = t_tr + DROP - XF + TDUR
        u = None if t_tr is None else vt - t_tr
        if st >= 0 and (u is None or u < 0):
            sim.update(st, fps)
            for _ in range(6): sim.step(1 / fps / 6)
        log.append((round(vt, 2), sim.n, sim.phase))
        hv = HV0 + vt / HS; z_, c_ = shot.view(hv) if st < 0 else (1.0, C)       # крупно на пару → отъезд → общий план стоит
        if u is None or u < 0: guard.frame(hv, z_, c_, [] if st >= 0 else hook_poses(M, hv), autocam.hud_in(vt, T0), st >= 0)
        if probe or vt < t_from or fi < fa: continue
        fin.tk = fi
        if stills:
            if not any(abs(vt - s_) < 0.5 / fps for s_ in stills): continue
            ff.vt = vt
        u2 = None if u is None else u - (DROP - XF)
        if u2 is not None and u2 >= 0.35:                                     # заставка-переход
            im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); trans.draw(im, u2); ff.stdin.write(im.convert("RGB").tobytes()); continue
        if u is not None and u >= 0:                                          # люк: центр уходит первым (ПРАВИЛО)
            if fall is None:
                y0 = sim.w.p[:, 1].copy(); rg = np.random.default_rng(5)
                fall = (y0, 0.45 * np.abs(sim.w.p[:, 0] - CX) / (W / 2) + 0.12 * (1 - y0 / H) + rg.uniform(0, 0.05, len(sim.w.p)), rg.uniform(0.92, 1.08, len(sim.w.p)) * 2100)
            y0, dl, g = fall; tt = np.maximum(0.0, u - dl); sim.w.p[:, 1] = y0 + 0.5 * g * tt * tt
        hv = HV0 + vt / HS
        im = bg.copy(); off = int(vt * 14) % W
        im.alpha_composite(Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), shine, 0.55 + 0.45 * math.sin(vt * 1.3) ** 2)); im.alpha_composite(dust.crop((off, 0, off + W, H)))
        wth.back(im, vt); flies.draw(im, vt)
        gk = 1.0 if sim.t_burst is None else max(0.0, 1 - (st - sim.t_burst) / 0.25)
        if u is not None and u >= 0: gk *= 1 - smooth(u / 0.6)                # финал в круге: круг тает вместе с люком
        if getattr(M, "NO_GLASS", False): gk = 0.0                          # механика без круга (трасса)
        if gk > 0:
            glass.refract(im)
            jit = 0.0 if sim.phase == "screen" else max(0.0, sim.fill() / FULL_CIRCLE - 0.72) / 0.28 * (2.5 if sim.phase == "circle" else 5.0)
            rl = ring if gk >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), ring, gk)
            im.alpha_composite(rl, (int(np.random.uniform(-jit, jit)), int(np.random.uniform(-jit, jit))) if jit > 0.3 else (0, 0))
        zf, zc = 1.0, C
        ta = 1.0 if u is None or u < 0 else 1 - smooth(u / 0.7)                # инструмент не пропадает до люка
        if st >= 0:
            if hasattr(M, "draw_under"): M.draw_under(im, sim, ta)
            if getattr(M, "TOOL_UNDER", False): M.draw_tool(im, sim, ta, None)
            getattr(M, "draw_balls", draw_balls)(im, sim); draw_flash(im, sim)
            if not getattr(M, "TOOL_UNDER", False): M.draw_tool(im, sim, ta, None)
            zf, zc = fin.draw(im, sim.w.p[0], sim.w.p[1], u); zc = C if zc is None else zc
            if u is not None and u > -HOLD: M.story(im, sim, fin, u + HOLD)
        else:
            if hasattr(M, "draw_under"): M.draw_under(im, sim, 1.0)
            M.draw_tool(im, sim, 1.0, hv); poses = draw_hook_pair(im, hv, sim.R, getattr(M, "hook_faces", None), floor=sim.FLOOR, land=getattr(M, "LAND", None), style=S.get("hook"))
            if hasattr(M, "hook_prop"): M.hook_prop(im, hv, poses)     # «чеховское ружьё» сюжета в руках пары
        if gk > 0: im.alpha_composite(glass.shine if gk >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), glass.shine, gk))
        fl = wth.flash(vt)
        if fl > 0: im.alpha_composite(Image.new("RGBA", (W, H), (230, 235, 255, int(255 * fl))))
        im = zoom(im, z_, c_)
        if zf > 1.001: im = zoom(im, zf, zc)
        ktx = kc = autocam.hud_in(vt, T0)                                      # название и счётчик — вместе, в конце отъезда
        if ktx > 0:
            hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            hud.alpha_composite(tx)
            if kc > 0: draw_big_counter(hud, sim.n, hud_xy, unit=S.get("unit", "BALLS"), a=kc); draw_total(hud, S["total"](sim.n, sim.TARGET) if "total" in S else total_count(S["k"], sim.n, sim.TARGET), hud_xy, a=kc)
            if u is not None and u > 0: ktx *= 1 - smooth(u / 0.8)
            if ktx < 1: hud.putalpha(hud.getchannel("A").point(lambda v: int(v * ktx)))
            put_hud(im, hud)
        if u2 is not None and u2 >= 0: trans.draw(im, u2)
        ff.stdin.write(im.convert("RGB").tobytes())
    if probe:
        for t in (5, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28):
            print(t, [(c, ph) for tt, c, ph in log if abs(tt - t) < 0.02][:1])
        print("full", sim.t_full, "burst", sim.t_burst, "done", sim.t_done, "end", round(end, 2), "(sim time; +T0 for video)"); return sim
    if stills: return sim
    ff.stdin.close(); ff.wait()
    ev = []
    for t, kind, x, z, p in sim.ev9:
        t += T0
        if t >= t_tr: continue
        ev += M.sound(kind, t, x, z, p)
    if S.get("hook"):                                                    # звуки пары — из хореографии, инструмент — свои (после 1.25)
        import hook_moves; hev = hook_moves.hook_events(S["hook"]) + [e for e in M.HOOK_EVENTS if e[0] >= 1.25]
    else: hev = M.HOOK_EVENTS
    ev += autocam.remap(hev, HV0) + CoupleFinale.events(t_tr - HOLD) + M.story_events(t_tr - HOLD)
    t0 = t_tr + DROP - XF
    ev += [(t0 + t, kd, x, z, p) for t, kd, x, z, p in trans.events]
    ev += [(t_tr, "boom", 0, 0.4, 0.6), (t_tr + 0.05, "cascade", 0, 0.3, 1.0), (t_tr + 0.4, "cascade", -0.5, 0.4, 0.8), (t_tr + 0.75, "cascade", 0.5, 0.5, 0.6), (t_tr + 0.1, "fall", 0, 0.5, 1.0)]
    for t in np.arange(1.1, 20, 0.9): ev.append((t, "furin", math.sin(t * 1.3) * 0.8, 0.5, 0.5))
    ev += [e for e in wth.events() if e[0] < t_tr + 1.0]
    ev.append((0.0, "pad", 0, 0.6, round(end, 1)))
    td = t_tr - HOLD; rg = np.random.default_rng(9)
    for k in range(26):
        tt = td + 0.05 + (k / 26) ** 1.4 * 1.2; ev.append((tt, "bubble" if k % 2 else "pop", float(rg.uniform(-0.8, 0.8)), 0.3, 0.8 * (1 - k / 26)))
    A.set_pack(S.get("snd")); stw = A.mix(end, ev); nf = int(0.3 * A.SR); stw[-nf:] *= np.linspace(1, 0, nf)[:, None] ** 2
    A.write_wav(out + ".wav", stw)
    if seg: return sim                                                   # склейка и звук — в fast_render.py
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out + ".v.mp4", "-ss", str(t_from), "-i", out + ".wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print(out)


def main(M, default_out):
    import sys
    if sys.argv[1] == "probe": run(M, None, 30, probe=True)
    else: run(M, sys.argv[2] if len(sys.argv) > 2 else default_out, int(sys.argv[3]) if len(sys.argv) > 3 else 30,
              t_from=float(sys.argv[4]) if len(sys.argv) > 4 else 0.0)
