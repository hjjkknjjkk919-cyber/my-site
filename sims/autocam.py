"""Единственная камера всех механик s2d02 (движок + катана/пресс/блендер).

ПРАВИЛО КАМЕРЫ (от пользователя: «приближение поломалось — такого ни в коем случае нигде не допускать»):
  1. Крупный план: пара стоит по оси фигуры, по центру экрана, камера чуть-чуть наезжает.
  2. Один плавный отъезд. Он закончен к первой секунде игры; пара не превращается в точки, пока камера близко.
  3. Вся игра — общий план (z = 1): фигура целиком, по центру, не под текстом. Камера стоит, за шарами не ездит.
Замок: Guard проверяет настоящий вид каждого кадра (его же получает zoom) и останавливает рендер ошибкой CameraFault.
Проверка без рендера, за секунды, все механики: python3 camcheck.py

«Хук без пустоты»: хук стартует не с нуля, а с hv0 — пара уже в воздухе на первом кадре; сценарное время
хука идёт в HS раз медленнее реального. hv = hv0 + vt / HS, vt = (hv - hv0) * HS."""
import math
import numpy as np
from mochi_style import W, H, C, CX, CY, R0, PORTRAIT, smooth

HS = 1.15                                          # сценарное время хука ×1.15 (было ×1.5 — «пустое» начало)
HUD_X = 500.0                                      # правый край левой колонки текста
HUD_Y = 408.0                                      # Shorts: нижний край счётчика (он сверху по центру)
HZ, HC = (1.90, (CX, CY + 330.0)) if PORTRAIT else (1.8, (CX, 780.0))         # крупный план хука: зум и центр
VFPS = 60 if PORTRAIT else 30                       # кадров в секунду у готового ролика: Shorts — 60 (быстрые шары не «шагают»), длинный — 30
LOOP, LOOP_IN = 1.75, 0.62                         # Shorts: столько секунд после люка до конца; с LOOP_IN камера едет к первому кадру — ролик замкнут в петлю
FULL = (0.0, 0.0, float(W))                        # общий план: левый верхний угол вида и его ширина
RING = (CX - R0 - 22.0, CY - R0 - 22.0, CX + R0 + 22.0, CY + R0 + 22.0)     # круг вместе с ободком


class CameraFault(Exception):
    """Камера нарушила правило — рендерить нельзя."""


def rect(z, c):
    """Вид при зуме z в точку c — ровно так, как его обрежет mochi_style.zoom."""
    w, h = W / z, H / z
    return (min(max(c[0] - w / 2, 0.0), W - w), min(max(c[1] - h / 2, 0.0), H - h), w)


def blend(a, b, k):
    """Переход между видами: масштаб меняется равномерно для глаза, вся картинка растёт из одной неподвижной точки."""
    w = a[2] * (b[2] / a[2]) ** k; q = k if abs(a[2] - b[2]) < 1e-6 else (a[2] - w) / (a[2] - b[2])
    return (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, w)


class Shot:
    """Камера хука. pair — где стоит пара (точка касания пола); out — когда начинать отъезд, play — старт игры (время hv)."""

    def __init__(self, hv0, out, play, z=HZ, c=HC, pair=(CX, CY + R0 - 8.0), push=1.12, end=0.05):
        self.hv0, self.out, self.play, self.end = hv0, out, play, play - end
        self.a = rect(z, c); w = self.a[2] / push; f = 1 - w / self.a[2]; py = pair[1] - 34.0    # наезд: пара остаётся на своём месте экрана
        self.b = rect(z * push, (self.a[0] + (pair[0] - self.a[0]) * f + w / 2, self.a[1] + (py - self.a[1]) * f + w * H / W / 2))

    def view(self, hv):
        """(зум, центр) для mochi_style.zoom."""
        if hv < self.out: x, y, w = blend(self.a, self.b, smooth((hv - self.hv0) / max(1e-6, self.out - self.hv0)))
        else: x, y, w = blend(self.b, FULL, smooth((hv - self.out) / (self.end - self.out)))
        return W / w, np.array([x + w / 2, y + w * H / W / 2])

    def loop(self, u):
        """Shorts: один плавный наезд с общего плана ровно в первый кадр ролика (u — секунды от люка)."""
        x, y, w = blend(FULL, self.a, smooth((u - LOOP_IN) / (LOOP - LOOP_IN))); return W / w, np.array([x + w / 2, y + w * H / W / 2])

    @property
    def top(self): return self.a[1]                 # верхний край мира в первом кадре: откуда влетает пара


def hud_in(vt, t0):
    """Название и счётчик появляются вместе, в конце отъезда: на крупном плане текста нет, ободок по нему не едет."""
    return smooth((vt - (t0 - 0.18)) / 0.25) if PORTRAIT else smooth((vt - (t0 - 0.34)) / 0.3)      # в вертикали счётчик над кругом: ждёт, пока ободок встанет


class Guard:
    """Смотрит на каждый кадр. fig — фигура (круг, треугольник…) с ободком; None — механика без фигуры (дорога).
    axis — допустимый увод пары от центра экрана (доля ширины); near — наименьший радиус моти на экране в крупном плане."""

    def __init__(self, name, shot, fig=RING, axis=0.05, near=62.0, far_ok=0.0):
        self.name, self.shot, self.fig, self.axis, self.near, self.far_ok = name, shot, fig, axis, near, far_ok
        self.jmax = 74.0 if VFPS == 30 else 38.5                             # больше стольких пикселей за кадр камера не прыгает (в 60 к/с пик скорости не усредняется, запас 4 %)
        self.prev = None; self.n = 0; self.best = 0.0; self.zmax = 0.0; self.play_view = None

    def bad(self, hv, why): raise CameraFault(f"КАМЕРА №{self.name}: hv={hv:.2f} — {why}. Рендер остановлен, см. правило в autocam.py")

    def frame(self, hv, z, c, poses=(), hud=0.0, on=False):
        """z, c — то, что уходит в zoom; poses — [(x, y касания, r, …)] моти хука; hud — прозрачность текста; on — игра идёт."""
        x0, y0, w = rect(max(1.0, z), c); s = W / w; h = w * H / W; self.n += 1
        if on:                                                              # --- игра: общий план стоит на месте ---
            if s > 1.002: self.bad(hv, f"игра уже идёт, а камера ещё близко (зум {s:.2f})")
            if self.play_view is None: self.play_view = (x0, y0, w)
            if max(abs(a - b) for a, b in zip(self.play_view, (x0, y0, w))) > 0.5: self.bad(hv, "камера уплыла во время игры")
        if self.prev is not None:                                           # --- без рывков и «качелей» ---
            px, py, pw, ph_ = self.prev; jump = max(abs(x0 - px), abs(y0 - py), abs(x0 + w - px - pw), abs(y0 + h - py - pw * H / W)) * s
            if jump > self.jmax: self.bad(hv, f"рывок {jump:.0f} px за кадр")
            if ph_ == "out" and w < pw - 0.5: self.bad(hv, "после отъезда камера снова поехала вперёд")
        phase = "out" if self.prev is not None and (self.prev[3] == "out" or w > self.prev[2] + 0.5) else "in"
        self.prev = (x0, y0, w, phase); self.zmax = max(self.zmax, s)
        f = self.fig
        if f is not None and (on or hud > 0.05):
            l, t, r, b = (f[0] - x0) * s, (f[1] - y0) * s, (f[2] - x0) * s, (f[3] - y0) * s
            if on and (l < 4 or t < 4 or r > W - 4 or b > H - 4): self.bad(hv, f"фигура обрезана краем экрана ({l:.0f}, {t:.0f}, {r:.0f}, {b:.0f})")
            if on and not PORTRAIT and l < HUD_X - 6: self.bad(hv, f"фигура залезла под текст (левый край {l:.0f} px)")
            if on and PORTRAIT and t < HUD_Y: self.bad(hv, f"фигура залезла под счётчик (верхний край {t:.0f} px)")
            if on and abs((l + r) / 2 - W / 2) > 0.02 * W: self.bad(hv, f"фигура не по центру ({(l + r) / 2:.0f} px)")
            if not on and (t < 372 if PORTRAIT else l < 380): self.bad(hv, f"текст появился, пока ободок ещё под ним (край {t if PORTRAIT else l:.0f} px)")
        ps = [((p[0] - x0) * s, (p[1] - y0) * s, p[2] * s) for p in poses]
        if self.n == 1 and not on and not any(q[2] < q[0] < W - q[2] and 1.7 * q[2] < q[1] < H for q in ps): self.bad(hv, "первый кадр пустой: героя ещё не видно")
        if ps and not on:
            near = max(p[2] for p in ps); inside = all(p[0] - p[2] > 6 and p[0] + p[2] < W - 6 and p[1] - 1.7 * p[2] > 0 and p[1] < H - 2 for p in ps)
            if hv >= 1.22 and not inside: self.bad(hv, "пара не целиком в кадре")
            if hv >= 1.22 and hv <= self.shot.out:                          # крупный план: пара большая и по центру
                mx = sum(p[0] for p in ps) / len(ps)
                if near < self.near: self.bad(hv, f"крупный план не крупный: радиус моти {near:.0f} px, надо ≥ {self.near:.0f}")
                if abs(mx - W / 2) > self.axis * W: self.bad(hv, f"пара не по центру: {mx:.0f} px")
            if inside: self.best = max(self.best, near)
            if near < 0.42 * self.near and s > 1.16 + self.far_ok: self.bad(hv, f"пара уже точка ({near:.0f} px), а камера ещё близко (зум {s:.2f})")

    def done(self):
        if self.play_view is None: self.bad(9.9, "игра так и не началась")
        return f"№{self.name}: крупно ×{self.zmax:.2f}, моти до {self.best:.0f} px, отъезд закончен до старта, игра — общий план"


def view_top(hc, hz):
    """Верхний край мира, видимый в кадре хука (зум hz в точку hc) — как его обрежет mochi_style.zoom."""
    return min(max(hc[1] - H / (2 * hz), 0.0), H - H / hz)


def remap(hev, hv0, hs=HS, lead=0.6):
    """Звуки хука из «хук-секунд» в секунды ролика. То, что было до старта (свист падения), — на 0; совсем раннее — убрать."""
    out = []
    for t, *e in hev:
        if t < hv0 - lead: continue
        out.append((max(0.0, (t - hv0) * hs), *e))
    return out
