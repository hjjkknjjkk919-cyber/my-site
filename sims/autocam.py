"""Общее для всех механик s2d02 (движок + катана/пресс/блендер).

1) «Хук без пустоты»: хук стартует не с нуля, а с hv0 — пара уже в воздухе на первом кадре; сценарное время
   хука идёт в HS раз медленнее реального. hv = hv0 + vt / HS, vt = (hv - hv0) * HS.
2) Камера «по шарам» (AutoCam): пока шаров мало — близко к действию, с ростом заполнения плавно отъезжает.
   Кадр держит в зоне SAFE (правее колонки HUD) все шары + бокс инструмента; отъезд быстрый, наезд медленный.
"""
import math
import numpy as np
from mochi_style import W, H, C, smooth

HS = 1.15                                          # сценарное время хука ×1.15 (было ×1.5 — «пустое» начало)
SAFE = (575.0, 26.0, W - 26.0, H - 26.0)           # экран без левой колонки HUD (плашка до ~550 px)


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


def fit(box, z):
    """Центр вида при зуме z: бокс целиком в SAFE, по возможности по центру экрана; вид не выходит за мир."""
    bx0, by0, bx1, by1 = box
    x0 = (bx0 + bx1) / 2 - W / (2 * z); y0 = (by0 + by1) / 2 - H / (2 * z)
    x0 = max(min(x0, bx0 - SAFE[0] / z), bx1 - SAFE[2] / z); y0 = max(min(y0, by0 - SAFE[1] / z), by1 - SAFE[3] / z)
    x0 = min(max(x0, 0.0), W - W / z); y0 = min(max(y0, 0.0), H - H / z)
    return np.array([x0 + W / (2 * z), y0 + H / (2 * z)])


class AutoCam:
    """box — что всегда в кадре (инструмент); zmax — ближе не подъезжать; rel — заполнение, на котором камера
    начинает и заканчивает отъезд к общему плану (zoom 1)."""

    def __init__(self, box, zmax=1.6, rel=(0.10, 0.45)):
        self.box = tuple(float(v) for v in box); self.zmax = zmax; self.rel = rel; self.z = None; self.c = None; self.b = list(self.box)

    def target(self, pts, fill, R=6.5):
        b = list(self.box)
        if pts is not None and len(pts):
            q = pts[(pts[:, 0] > -30) & (pts[:, 0] < W + 30) & (pts[:, 1] > -30) & (pts[:, 1] < H + 30)]
            if len(q):
                if len(q) > 80: lo, hi = np.percentile(q, 1.5, axis=0), np.percentile(q, 98.5, axis=0)
                else: lo, hi = q.min(0), q.max(0)
                m = 3 * R + 26; b = [min(b[0], lo[0] - m), min(b[1], lo[1] - m), max(b[2], hi[0] + m), max(b[3], hi[1] + m)]
        zf = min(self.zmax, (SAFE[2] - SAFE[0]) / max(1.0, b[2] - b[0]), (SAFE[3] - SAFE[1]) / max(1.0, b[3] - b[1]))
        k = smooth((fill - self.rel[0]) / (self.rel[1] - self.rel[0]))
        return 1.0 + (max(1.0, zf) - 1.0) * (1 - k), b

    def update(self, pts, fill, dt, R=6.5):
        zt, self.b = self.target(pts, fill, R)
        if self.z is None: self.z = zt
        else: self.z += (zt - self.z) * (1 - math.exp(-dt / (0.22 if zt < self.z else 0.9)))   # отъезд быстрый, наезд медленный
        ct = fit(self.b, self.z)
        self.c = ct if self.c is None else self.c + (ct - self.c) * (1 - math.exp(-dt / 0.3))
        return self.z, self.c

    def view(self, hook_z, hook_c, zk):
        """Смешать с кадром хука (zk: 1 — хук, 0 — камера). До первой update — только хук."""
        hc = np.asarray(hook_c, float)
        if self.z is None: return hook_z, hc
        return self.z + (hook_z - self.z) * zk, self.c + (hc - self.c) * zk


def hook_safe(hook_z, hook_c, R0=430.0, CX=960.0, CY=540.0):
    """Кадр хука, в котором круг по ширине целиком правее колонки HUD (название видно с первого кадра)."""
    hc = np.asarray(hook_c, float); box = (CX - R0 - 8, min(hc[1] - 120, CY + R0 - 300), CX + R0 + 8, CY + R0 + 14)
    z = max(1.0, min(hook_z, (SAFE[2] - SAFE[0]) / (box[2] - box[0]), (SAFE[3] - SAFE[1]) / (box[3] - box[1])))
    return z, fit(box, z)
