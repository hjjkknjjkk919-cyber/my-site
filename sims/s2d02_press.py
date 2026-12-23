"""s2d02 №2 — Гидравлический пресс ×3 (~37 с, 2D). Хук: пара (он — бабочка, она — бантик) вдвоём выпадает из люка
заставки на дно круга, влюблённо смотрит друг на друга → над ними грохает пресс, они ахают → игра. Сверху бьёт пресс:
моти под плитой сплющивается и лопается на 3 таких же (все одного радиуса R). Ритм ускоряется, круг пакуется →
лопается → экран забивается до y=0 ровно на 6,561 (= 3⁸) → люк, масса уходит вниз → заставка «BLENDER #3».
Запуск: python3 s2d02_press.py render [out.mp4] [fps] [t_from]   |   python3 s2d02_press.py probe"""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import audio9d as A
from refrules import HookWorld
from engine import World
from mochi_style import (W, H, CX, CY, R0, C, MOCHI, GOLD, smooth, make_bg, ring_layer, mochi, jelly_mochi, _bend_env,
                         Fireflies, zoom, Transition, LiquidGlass, draw_heart, hud_layer, draw_big_counter, total_count, draw_total, CoupleFinale, NAMES, name_layer, put_hud, PORTRAIT, FALL, SUBPX, dust_at, ring_shake)
import cv2, subpx
PALK = tuple([(255, 112, 50), (255, 172, 60), (255, 222, 120), (150, 168, 192), (196, 86, 60), (255, 140, 110)])   # палитра шаров механики (кузница: огонь, янтарь, искра, сталь, ржавчина, коралл)

import autocam
from chunks import Chunks
HS = autocam.HS                                   # хук бодрый: сценарное время ×1.15
import hook_moves
HV0 = round(hook_moves.enter_hv("stack", R0 - 8, None, autocam.view_top(autocam.HC, autocam.HZ)), 2)     # хук без пустоты: на первом кадре пара уже летит
T0 = (2.3 - HV0) * HS
SHOT = autocam.Shot(HV0, 1.62, 2.3)              # крупно: пара и удар пресса над ней → отъезд, закончен до старта игры
R = 9.15                                         # один радиус для всех моти
TARGET = 6561                                    # 3⁸ — при R=9.15 ровно забивает 1920×1080
V0 = 600.0
GO, PH0 = ((math.sin(math.radians(8)), math.cos(math.radians(8))), 0.7875) if PORTRAIT else ((0.6, 0.8), 0.55)     # куда разлетается пара и фаза пресса на старте; в Shorts плита продолжает ход из хука, а пара летит под неё: первый удар через 0.6 с
FULL_CIRCLE, FULL_SCREEN = 0.80, 0.84
HOLD, DROP, XF = CoupleFinale.HOLD, 1.6, 0.6     # пауза на цели (пара находит друг друга); люк; наплыв заставки
PT = 36                                          # толщина плиты
TOPY = CY - R0                                   # верх круга


class PressSim:
    def __init__(self, seed=2):
        self.rng = np.random.default_rng(seed)
        self.w = HookWorld(self.rng, self, v0=V0, normalize=True, R=R0)
        self.phase = "circle"; self.vt = 0.0; self.half = 0.0; self.ev9 = []; self.puffs = []; self.speed = V0; self.kmax = 1
        self.cd = np.zeros(0); self.cut_t = np.zeros(0); self.t_full = self.t_burst = self.t_done = None
        self.ph = PH0; self.y = 0.0; self.t_thump = -9; self.vy = 0.0; self.left = 0; self.pw = 300.0; self.lift = 0.0
        yb = CY + R0 - 8 - R                                               # пара (0 — он, 1 — она) после хука: на дне, разлетаются
        self._add(np.array([[CX - 30, yb], [CX + 30, yb]]), np.array([[-GO[0], -GO[1]], [GO[0], -GO[1]]]) * V0, np.array([0, 1])); self.dropping = False; self.y = self.press_y()
    def _add(self, p, v, col):
        p = np.atleast_2d(p); k = len(p)
        self.w.add(p, np.atleast_2d(v) if np.ndim(v) > 1 else np.tile(v, (k, 1)), R, col)
        self.cd = np.r_[self.cd, np.full(k, 0.3)]; self.cut_t = np.r_[self.cut_t, np.full(k, -9.0)]
    @property
    def now(self): return self.vt + self.half                              # half — сдвиг кадра внутри такта (Shorts, 60 к/с); в 30 к/с всегда 0
    @property
    def n(self): return len(self.w.p)
    def fill(self):
        return self.n * R * R / (R0 * R0) if self.phase != "screen" else self.n * math.pi * R * R / (W * H)
    # --- ход пресса ---
    def rest(self): return (TOPY + 64) if self.phase != "screen" else 470.0 if PORTRAIT else 70.0       # Shorts: плита ходит под счётчиком
    def low(self):
        if self.phase == "screen": return H - (330.0 if PORTRAIT else 30.0)
        return float(np.interp(self.vt, [0, 5, 10, 15], [CY + 90, CY + 160, CY + R0 - 80, CY + R0 - 46]))
    def period(self): return float(np.interp(self.vt, [0, 6, 12, 18, 24], [1.3, 1.05, 0.75, 0.52, 0.4]))
    def press_y(self):
        f = self.ph % 1.0; r, lo = self.rest(), self.low()
        if f < 0.24: return r + (lo - r) * (f / 0.24) ** 2                 # разгон вниз
        if f < 0.32: return lo                                             # удар-пауза
        return lo + (r - lo) * smooth((f - 0.32) / 0.68)                   # плавный подъём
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
        if self.dropping:                                                  # моти из люка падает под пресс и ждёт первый удар
            w.v[0] = [0, 0]; w.p[0, 1] = min(w.p[0, 1] + 560 * dt, CY + 70)
            f0 = self.ph % 1.0; self.ph += dt / self.period(); f1 = self.ph % 1.0
            if f0 < 0.24 <= f1: self.ev9.append((self.vt, "thump", 0, 0.2, 1.0)); self.t_thump = self.now
            if f1 < f0: self.left = 1
            y0 = self.y; self.y = self.press_y(); self.vy = (self.y - y0) / dt
            if self.y + R >= w.p[0, 1] and self.vy > 60:
                self.dropping = False; self.crush(np.array([0]))
            elif self.y + R >= w.p[0, 1]: w.p[0, 1] = self.y + R
            return
        f = self.fill() / (FULL_CIRCLE if self.phase != "screen" else FULL_SCREEN)
        self.speed = V0 * min(1.0, max(0.12, 1.15 - f)) * (0.15 if self.phase == "full" else 1.0)
        if f > 0.4:
            for _ in range(2): w._relax()
        if self.phase == "screen": self.walls(w)
        if self.t_done is not None:                                        # цель взята: пресс уходит вверх, след от штока затягивается
            self.lift = min(1.0, self.lift + dt / 0.6)
            dx = w.p[:, 0] - CX; m = np.abs(dx) < 520
            w.v[m, 0] -= np.sign(dx[m]) * 2600 * dt * (1 - np.abs(dx[m]) / 520)
            self.speed = V0 * 0.35; return
        f0 = self.ph % 1.0; self.ph += dt / self.period(); f1 = self.ph % 1.0
        if f1 < f0:                                                        # новый ход
            self.left = int(self.kmax); self.ev9.append((self.vt, "hiss", 0, 0.4, 0.5))
        if f0 < 0.24 <= f1: self.ev9.append((self.vt, "thump", 0, 0.2, 1.0)); self.t_thump = self.now
        y0 = self.y; self.y = self.press_y(); self.vy = (self.y - y0) / dt
        self.collide(w)
    def collide(self, w):
        p, v = w.p, w.v; hw = self.pw / 2; dx = p[:, 0] - CX
        band = (np.abs(dx) < hw + R) & (p[:, 1] > self.y - PT - R) & (p[:, 1] < self.y + R)
        idx = np.where(band)[0]
        if len(idx):
            side = np.abs(dx[idx]) > hw - R * 0.2
            sid = idx[side]; p[sid, 0] = CX + np.sign(dx[sid]) * (hw + R); v[sid, 0] = np.sign(dx[sid]) * np.abs(v[sid, 0])
            rest = idx[~side]; below = p[rest, 1] > self.y - PT / 2
            dn = rest[below]; up = rest[~below]
            p[dn, 1] = self.y + R; v[dn, 1] = np.abs(v[dn, 1]) + max(0.0, self.vy) * 0.5
            sg = np.where(dx[up] >= 0, 1, -1); p[up, 0] = CX + sg * (hw + R); v[up, 0] = sg * np.abs(v[up, 0]) + sg * 80   # над плитой не застревают: в сторону
            if self.vy > 60 and self.phase in ("circle", "screen") and len(dn):
                cand = dn[self.cd[dn] <= 0]
                room = (TARGET - self.n) // 2 if self.phase == "screen" else 10 ** 9
                k = min(len(cand), self.left, max(0, room))
                if k > 0: self.crush(self.rng.choice(cand, k, replace=False) if k < len(cand) else cand)
                elif self.phase == "screen" and TARGET - self.n == 1 and len(cand) and self.left > 0: self.crush(cand[:1], one=True)   # из пары n чётное: последний удар ×2
        rod = (np.abs(dx) < 18 + R) & (p[:, 1] < self.y - PT)                # шток
        r = np.where(rod)[0]; p[r, 0] = CX + np.where(dx[r] >= 0, 1, -1) * (18 + R)
    def crush(self, idx, one=False):
        w = self.w; p0 = w.p[idx].copy(); k = len(idx); self.left -= k
        w.p[idx] = p0 + [0, R * 0.4]; w.v[idx] = np.array([0.0, 1.0]) * V0
        self.cd[idx] = 0.3; self.cut_t[idx] = self.now
        for sx in ((1,) if one else (-1, 1)):                               # ещё двое — веером в стороны
            k0 = self.n; d = np.array([sx * 0.85, 0.55]); d /= np.linalg.norm(d)
            self._add(p0 + [sx * R * 1.9, R * 0.25], np.tile(d * V0, (k, 1)), self.rng.integers(0, len(MOCHI), k))
            self.cut_t[k0:] = self.now
        for q in p0[:5]: self.puffs.append((float(q[0]), float(self.y), self.now))
        self.puffs = self.puffs[-40:]
        self.ev9.append((self.vt, "crush", float(np.clip((p0[:, 0].mean() - CX) / (W / 2), -1, 1)), 0.1, min(1.0, k / 20)))
    def step(self, dt): self.w.step(self, dt)
    def update(self, vt):
        self.vt = vt; n = self.n
        self.kmax = int(np.interp(vt, [0, 3, 7, 11, 15, 18], [1, 2, 6, 16, 40, 80])) if self.phase != "screen" else int(np.interp(vt, [19, 22, 25], [90, 190, 300]))
        if self.phase == "circle" and self.fill() >= FULL_CIRCLE:
            self.phase = "full"; self.t_full = vt; self.ev9.append((vt, "chime", 0, 0, 1))
        if self.phase == "full" and vt >= self.t_full + 0.9:              # давление на пике → круг лопается
            self.phase = "screen"; self.t_burst = vt; w = self.w; w.R = 1e7; w.container = "screen"; self.pw = 460.0
            d = w.p - C; dist = np.maximum(np.linalg.norm(d, axis=1), 1); w.v = d / dist[:, None] * V0
            self.ev9 += [(vt, "cascade", 0, 0, 1.0), (vt, "boom", 0, 0, 1)]
        if self.phase == "screen" and self.t_done is None and n >= TARGET:
            self.t_done = vt; self.ev9.append((vt, "chime", 0, 0, 0.9))


# ---------------- графика ----------------
LAC, LAC_HI, LAC_LO = (26, 28, 46), (60, 60, 92), (12, 13, 22)
STEEL, STEEL_HI = (62, 66, 90), (150, 156, 190)
PAD = (255, 138, 178)


def plate_img(pw, big=False):
    """Плита пресса: сталь с фаской и бликом, золотые болты, розовая резиновая подушка снизу (2× сглаживание)."""
    K = 2; w, h = int(pw * K), PT * K; im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w + 4, h - 16 + 4), 10, fill=STEEL)
    d.rounded_rectangle((4, 4, w + 4, 14), 8, fill=STEEL_HI); d.rectangle((4, 12, w + 4, 18), fill=STEEL)
    d.line([(16, h - 22), (w - 8, h - 22)], fill=LAC_LO, width=3)
    d.rounded_rectangle((10, h - 20, w - 2, h + 4), 8, fill=PAD); d.line([(18, h - 16), (w - 10, h - 16)], fill=(255, 200, 220), width=3)
    for x in (34, w - 26, w // 2 - 60, w // 2 + 68):
        d.ellipse((x - 9, 22, x + 9, 40), fill=GOLD); d.ellipse((x - 4, 27, x + 2, 33), fill=(255, 230, 170))
    return im if big else im.resize(((w + 8) // K, (h + 8) // K), Image.LANCZOS)


def draw_plate(im, sim, y, dy):
    """Плита в дробной точке; на быстром ходу смазана вдоль пути dy (пикселей за кадр) — летит, а не прыгает."""
    k = int(sim.pw); b = sim.plate_cache.get(k)
    if b is None: b = sim.plate_cache[k] = subpx.pre(plate_img(sim.pw, True), 2)
    L = int(min(260, abs(dy) * .55) * 2); q, o = b, 0
    if L >= 4: o = L // 2 + 2; q = cv2.blur(np.pad(b, ((o, o), (0, 0), (0, 0))), (1, L), borderType=cv2.BORDER_CONSTANT)
    subpx.place(im, q, 2, b.shape[1] / 2, o, CX, y - PT - 4 - math.copysign(L / 4, dy))


def draw_press(im, sim, top, dy=0.0):
    """Цилиндр над кругом (лак + золотые кольца), хромированный шток, плита. top — верх цилиндра на экране."""
    y = sim.y - 560 * smooth(sim.lift); d = ImageDraw.Draw(im, "RGBA")
    cyl_b = (TOPY - 6) if sim.phase != "screen" else 26
    cyl_b -= 560 * smooth(sim.lift); top -= 560 * smooth(sim.lift)              # в финале пресс целиком уезжает вверх
    if cyl_b < -40: return
    rod_t = cyl_b - 4
    if y - PT > rod_t:                                                        # шток: хром с бликом
        d.rectangle((CX - 16, rod_t, CX + 16, y - PT + 4), fill=(120, 126, 156))
        d.rectangle((CX - 9, rod_t, CX - 3, y - PT + 4), fill=(225, 232, 255)); d.rectangle((CX + 8, rod_t, CX + 14, y - PT + 4), fill=(70, 74, 100))
    d.rounded_rectangle((CX - 74, top, CX + 74, cyl_b), 12, fill=LAC)        # цилиндр
    d.rectangle((CX - 62, top, CX - 46, cyl_b), fill=LAC_HI)
    for yy in np.arange(cyl_b - 18, top, -34):
        d.rectangle((CX - 78, yy, CX + 78, yy + 7), fill=GOLD); d.line([(CX - 76, yy + 1), (CX + 76, yy + 1)], fill=(255, 226, 160), width=1)
    d.rounded_rectangle((CX - 86, cyl_b - 10, CX + 86, cyl_b + 6), 6, fill=LAC_LO)
    if SUBPX: draw_plate(im, sim, y, dy); return
    pl = sim.plate_cache.get(int(sim.pw))
    if pl is None: pl = sim.plate_cache[int(sim.pw)] = plate_img(sim.pw)
    im.alpha_composite(pl, (int(CX - pl.width / 2), int(y - PT - 4)))


def draw_balls(im, sim, off_=None, pos=None):
    w = sim.w; p = w.p if pos is None else pos; p = p if off_ is None else p + off_; col = w.col % len(PALK); age = sim.now - sim.cut_t
    fresh = np.where(age < 0.14)[0][:300]; fresh = fresh[fresh > 1]; fm = np.zeros(len(p), bool); fm[fresh] = True; fm[:2] = True   # пару рисуем отдельно
    sprites = [mochi(9, c, PALK) for c in range(len(PALK))]; off = sprites[0].width / 2
    ok = np.where(~fm & (p[:, 0] > -20) & (p[:, 0] < W + 20) & (p[:, 1] > -20) & (p[:, 1] < H + 20))[0]
    if SUBPX:                                                                 # плавно: дробные места, тысячи шаров разом
        a = np.array(im); subpx.blit(a, 9, PALK, col[ok], p[ok, 0], p[ok, 1]); k = age[fresh] / 0.14
        subpx.squash(a, 9, PALK, col[fresh], p[fresh, 0], p[fresh, 1] + 7 * (1 - k), .5 + .5 * k, 1.45 - .45 * k, 0.0, 1.0); im.paste(Image.fromarray(a, "RGBA")); return
    for i in ok: im.alpha_composite(sprites[col[i]], (int(p[i, 0] - off), int(p[i, 1] - off)))
    for i in fresh:                                                           # раздавлен: плоский блин → круглый
        k = age[i] / 0.14; sp = sprites[col[i]]
        s = sp.resize((max(2, int(sp.width * (1.45 - 0.45 * k))), max(2, int(sp.height * (0.5 + 0.5 * k)))), Image.BILINEAR)
        im.alpha_composite(s, (int(p[i, 0] - s.width / 2), int(p[i, 1] - s.height / 2 + sp.height * 0.25 * (1 - k))))


def draw_puffs(im, sim):
    d = ImageDraw.Draw(im, "RGBA"); keep = []
    for x, y, t0 in sim.puffs:                                                # мягкие кольца-«пуфы» под плитой
        a = (sim.now - t0) / 0.3
        if a >= 1: continue
        keep.append((x, y, t0)); r = 6 + 16 * a; al = int(70 * (1 - a) ** 1.5)            # тёплое облачко окалины (было: белые кольца-«глюки»)
        d.ellipse((x - r * 1.4, y + 4 - r * 0.5, x + r * 1.4, y + 4 + r * 0.5), fill=(255, 176, 110, al))
    sim.puffs = keep


# ---------------- хук ----------------
def hook_press_y(sim, hv):
    """Пресс в хуке: стоит наверху → на 1.4 шипит и грохает вниз до своего нижнего хода (над парой) → медленно вверх."""
    r, lo = sim.rest(), sim.low()
    if hv < 1.4: return r
    if hv < 1.62: return r + (lo - r) * ((hv - 1.4) / 0.22) ** 2
    if hv < 1.75: return lo
    return lo + (r - lo) * smooth((hv - 1.75) / 0.8)


def hook_poses(hv):
    import hook_moves as HM; return HM.hook_poses(hv, R, "stack", floor=R0 - 8)


def draw_hook(im, hv):
    """Пара вдвоём выпадает из люка сверху на дно круга (он, потом она) → плюх, смотрят друг на друга глазами-сердечками,
    сердечки → над ними грохает пресс — оба ахают, глядя вверх → уменьшаются до шариков (старт игры)."""
    import hook_moves as HM                                            # хореография «она падает ему на голову»
    HM.pair_hook(im, hv, R, "stack", floor=R0 - 8, land=None, shock=(1.62, 9.0))


# ---------------- рендер ----------------
def run(out, fps=autocam.VFPS, probe=False, t_from=0.0, rec=None):
    if SUBPX and not probe: raw = []; run(None, fps, probe=True, rec=raw); calm = subpx.calm(raw, fps / 20); raw = [float(q.sum()) for q in raw]      # репетиция: места всех шаров наперёд → показ толпы без дрожи
    sim = PressSim(); sim.plate_cache = {}; DF = 2 if fps == 60 else 1; TICK = fps // DF      # физика идёт тактами 1/30 с; в 60 к/с такт рисуется дважды — после 3-го и 6-го шага
    bg, dust, shine = (None, None, None) if probe else make_bg(look=2); ring = None if probe else ring_layer("iron")
    glass = None if probe else LiquidGlass(CX, CY, R0, W, H); flies = None if probe else Fireflies(np.random.default_rng(3))
    tx, hud_xy = name_layer("#03", NAMES[2])
    trans = None if probe or PORTRAIT else Transition(["BLENDER"], 4, make_bg(shogun=False, look=3)[0], pair=True)
    TDUR = Transition.R(2.06 + Transition.DL) + 0.5; fin = CoupleFinale(r=12)
    guard = autocam.Guard("2", SHOT)                                   # замок: камера с ошибкой — рендер не идёт
    t_tr, end, fall = None, 40.0, None; log = []
    import os; stills = [float(v) for v in os.environ.get("STILLS", "").split(",") if v]   # STILLS=t1,t2 — только кадры-проверки
    class _Still:
        def __init__(s_): s_.stdin = s_; s_.vt = 0.0
        def write(s_, b): Image.frombytes("RGB", (W, H), b).save(f"{out}_{s_.vt:05.2f}.jpg", quality=88)
    ff = None if probe else (Chunks(out + ".v.mp4", W, H, fps) if PORTRAIT and not stills else _Still() if stills else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                                            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", out + ".v.mp4"], stdin=subprocess.PIPE))
    fi = k_ = -1; on = False; h_ = DF - 1
    while True:
        fi += 1; vt = fi / fps; st = vt - T0; h_ = 0 if not on else (h_ + 1) % DF; on = on or st >= 0; h0 = h_ == 0      # h_ — который кадр такта
        if vt >= end - 1e-6: break
        if t_tr is None and sim.t_done is not None: t_tr = sim.t_done + T0 + HOLD; end = math.ceil((t_tr + autocam.LOOP) * fps) / fps if PORTRAIT else t_tr + DROP - XF + TDUR
        u = None if t_tr is None else vt - t_tr
        y_was = sim.y - 560 * smooth(sim.lift)
        if st >= 0 and (u is None or u < (0.5 if PORTRAIT else 0)):              # Shorts: пока масса падает, она всё ещё живая — перед люком нет стоп-кадра
            sim.half = h_ / fps
            if h0: sim.update(st)
            for _ in range(6 // DF): sim.step(1 / TICK / 6)
        log.append((round(vt, 2), sim.n, sim.phase))
        if rec is not None and on: rec.append(sim.w.p.astype(np.float32))
        lp = PORTRAIT and u is not None and u > 0; hl = HV0 - (end - vt) / HS     # Shorts: после люка доигрываем то, что было до первого кадра, — ролик замкнут в петлю
        hv = HV0 + vt / HS; z_, c_ = SHOT.view(hv) if st < 0 else SHOT.loop(u) if lp and u > autocam.LOOP_IN else (1.0, C)   # одна камера на все механики
        if u is None or u < 0: guard.frame(hv, z_, c_, [] if st >= 0 else hook_poses(hv), autocam.hud_in(vt, T0), st >= 0)
        if probe: continue
        if on: k_ += 1; Q = sim.w.p if not SUBPX else calm[k_][: sim.n].astype(float); assert not SUBPX or raw[k_] == float(sim.w.p.astype(np.float32).sum()), "репетиция разошлась с рендером"
        if vt < t_from: continue
        if fall is None and u is not None and u >= 0:                         # люк: масса уходит вниз от центра к краям (считает и главный процесс — иначе куски рендера разойдутся)
            y0 = sim.w.p[:, 1].copy(); rg = np.random.default_rng(5); fall = (y0, 0.45 * np.abs(sim.w.p[:, 0] - CX) / (W / 2) + 0.12 * (1 - y0 / H) + rg.uniform(0, 0.05, sim.n), rg.uniform(0.92, 1.08, sim.n) * FALL)
        if lp and u > 0.5: sim.phase, sim.pw, sim.lift = "circle", 300.0, 1 - min(1.0, (u - 0.5) / 0.8); sim.y = sim.rest()      # пресс опускается на место
        if isinstance(ff, Chunks) and not ff.tick(fi):                        # этот кадр рисует копия, здесь — только физика
            if on: fin.skip(Q[0], Q[1], u)
            continue
        if stills:
            if not any(abs(vt - s_) < 0.5 / fps for s_ in stills): continue
            ff.vt = vt
        u2 = None if u is None else u - (DROP - XF)
        if u2 is not None and u2 >= 0.35 and not PORTRAIT:                    # заставка-переход
            im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); trans.draw(im, u2); ff.stdin.write(im.convert("RGB").tobytes()); continue
        if u is not None and u >= 0:                                          # люк: масса уходит вниз от центра к краям
            y0, dl, g = fall; tt = np.maximum(0.0, u - dl)
            if PORTRAIT: drop = np.c_[np.zeros(sim.n), 0.5 * g * tt * tt]
            else: sim.w.p[:, 1] = y0 + 0.5 * g * tt * tt
        else: drop = None
        def back(t):
            im = bg.copy()
            im.alpha_composite(Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), shine, 0.55 + 0.45 * math.sin(t * 1.3) ** 2)); im.alpha_composite(dust_at(dust, t))
            flies.draw(im, t); return im
        im = back(vt)
        if lp and u > autocam.LOOP_IN: im = Image.blend(im, back(vt - end), smooth((u - autocam.LOOP_IN) / (autocam.LOOP - autocam.LOOP_IN)))
        gk = 1.0 if sim.t_burst is None else max(0.0, 1 - (st - sim.t_burst) / 0.25)
        if lp: gk = smooth((u - 0.40) / 0.45)                                  # круг возвращается, пресс опускается на место
        if gk > 0:
            glass.refract(im)
            jit = 0.0 if lp or sim.phase == "screen" else max(0.0, sim.fill() / FULL_CIRCLE - 0.72) / 0.28 * (2.5 if sim.phase == "circle" else 5.0)
            rl = ring if gk >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), ring, gk)
            im.alpha_composite(rl, ring_shake(jit, vt) if SUBPX else (int(np.random.uniform(-jit, jit)), int(np.random.uniform(-jit, jit))) if jit > 0.3 else (0, 0))
        zf, zc = 1.0, C
        if st >= 0:
            draw_balls(im, sim, drop if PORTRAIT else None, Q); zf, zc = fin.draw(im, Q[0], Q[1], u); zc = C if zc is None else zc
        draw_puffs(im, sim)
        if gk > 0: im.alpha_composite(glass.shine if gk >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), glass.shine, gk))
        hv = HV0 + vt / HS
        if st < 0: y_was = hook_press_y(sim, hv - 1 / fps / HS); sim.y = hook_press_y(sim, hv)      # хук: пресс грохает над парой
        dy = sim.y - 560 * smooth(sim.lift) - y_was; draw_press(im, sim, 402 if PORTRAIT and sim.phase != "screen" else -20, dy if abs(dy) < 420 else 0.0)
        if st < 0: draw_hook(im, hv)
        elif lp: draw_hook(im, hl)
        tth = (st - sim.t_thump) if st >= 0 else (hv - 1.62) * HS
        shk = max(0.0, 1 - tth / 0.12) * (3 if sim.phase != "screen" else 5) if tth >= 0 else 0.0
        if SUBPX:                                                              # удар: камера один раз мягко качнулась вниз; в быстром темпе стоит — иначе картинка «дёргается»
            b = 3.2 * math.exp(-tth / .05) * (1.0 if st < 0 else min(1.0, max(0.0, (sim.period() - .55) / .35)) * (sim.phase == "circle")) if 0 <= tth < .3 else 0.0
            if z_ > 1.001: im = zoom(im, z_, c_ + np.array([0.0, -b]))
            elif round(b): q = im.copy(); q.paste(im, (0, int(round(b)))); im = q
        else:
            cz = c_ + (np.random.uniform(-shk, shk, 2) if shk > 0.3 else 0)
            im = zoom(im, z_ + 0.004 * shk, cz)
        if zf > 1.001: im = zoom(im, zf, zc)
        ktx = kc = autocam.hud_in(vt, T0)                                  # название и счётчик — вместе, в конце отъезда
        if ktx > 0:
            hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            hud.alpha_composite(tx)
            if kc > 0: draw_big_counter(hud, sim.n, hud_xy, a=kc); draw_total(hud, 16000 + round(sim.n * (total_count(2, TARGET, TARGET) - 16000) / TARGET), hud_xy, a=kc)
            if u is not None and u > 0: ktx *= 1 - smooth(u / 0.8)
            if ktx < 1: hud.putalpha(hud.getchannel("A").point(lambda v: int(v * ktx)))
            put_hud(im, hud)
        if u2 is not None and u2 >= 0 and not PORTRAIT: trans.draw(im, u2)
        ff.stdin.write(im.convert("RGB").tobytes())
    if rec is not None: return
    if probe:
        for t in (1, 3, 5, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28):
            print(t, [(c, ph) for tt, c, ph in log if abs(tt - t) < 0.02][:1])
        print("full", sim.t_full, "burst", sim.t_burst, "done", sim.t_done, "end", round(end, 2), "(sim time; +T0 for video)"); return
    if stills: return
    ff.stdin.close(); ff.wait()
    if PORTRAIT: print(out, "кадров", fi); return                              # звук Shorts — свой: s2d02_sound.py
    ev = []
    for t, kind, x, z, p in sim.ev9:
        t += T0
        if t >= t_tr: continue
        if kind == "crush":
            ev += [(t, "pop", x - 0.05, z, p), (t + 0.03, "bubble", x + 0.05, z, p), (t + 0.06, "pop", x, z, p)]
        else: ev.append((t, kind, x, z, p))
    hk = [(0.05, "fall", -0.1, 0.4, 1.0), (0.3, "fall", 0.1, 0.4, 0.8), (0.62, "thump", -0.1, 0.2, 0.5), (0.62, "pop", -0.1, 0.1, 0.8),
          (0.84, "thump", 0.1, 0.2, 0.5), (0.84, "bubble", 0.1, 0.1, 0.8), (1.02, "tynk", -0.2, 0.15, 1), (1.1, "tynk", 0.2, 0.15, 2),
          (1.12, "bubble", 0, 0.3, 0.5), (1.3, "bubble", 0, 0.3, 0.6), (1.4, "hiss", 0, 0.4, 0.6), (1.62, "thump", 0, 0.2, 1.0),
          (1.65, "pop", -0.1, 0.1, 1.0), (1.68, "pop", 0.1, 0.1, 1.0), (2.2, "chime", 0, 0.3, 0.6)]   # хук
    import hook_moves; hk = hook_moves.hook_events("stack") + [e for e in hk if e[0] >= 1.25]     # звуки пары — из хореографии
    ev += autocam.remap(hk, HV0) + CoupleFinale.events(t_tr - HOLD)
    t0 = t_tr + DROP - XF
    ev += [(t0 + t, kd, x, z, p) for t, kd, x, z, p in trans.events]
    ev += [(t_tr, "boom", 0, 0.4, 0.6), (t_tr + 0.05, "cascade", 0, 0.3, 1.0), (t_tr + 0.4, "cascade", -0.5, 0.4, 0.8), (t_tr + 0.75, "cascade", 0.5, 0.5, 0.6), (t_tr + 0.1, "fall", 0, 0.5, 1.0)]
    for t in np.arange(1.1, 20, 0.9): ev.append((t, "furin", math.sin(t * 1.3) * 0.8, 0.5, 0.5))
    ev.append((0.0, "pad", 0, 0.6, round(end, 1)))                             # подложка: механика → заставка без обрыва
    td = t_tr - HOLD; rg = np.random.default_rng(9)                            # на цели звук не обрывается: шары оседают
    for k in range(26):
        tt = td + 0.05 + (k / 26) ** 1.4 * (HOLD + 0.2); ev.append((tt, "bubble" if k % 2 else "pop", float(rg.uniform(-0.8, 0.8)), 0.3, 0.8 * (1 - k / 26)))
    A.set_pack("felt"); stw = A.mix(end, ev); nf = int(0.3 * A.SR); stw[-nf:] *= np.linspace(1, 0, nf)[:, None] ** 2
    A.write_wav(out + ".wav", stw)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out + ".v.mp4", "-ss", str(t_from), "-i", out + ".wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print(out)


if __name__ == "__main__":
    if sys.argv[1] == "probe": run(None, autocam.VFPS, probe=True)
    else: run(sys.argv[2] if len(sys.argv) > 2 else "out/s2d02/m02_press.mp4", int(sys.argv[3]) if len(sys.argv) > 3 else autocam.VFPS,
              t_from=float(sys.argv[4]) if len(sys.argv) > 4 else 0.0)
