"""Общая физика «побега через дыру» для s2d02 №7 (треугольник) и №9 (круг) — как у референса:
вылетел шар → в очередь +3 новых; новые рождаются ПО ОЧЕРЕДИ в свободных местах фигуры (без наложений → без взрыва),
куча плотная и спокойная (упругость падает с ростом толпы), фигура набивается до краёв и ПЕРЕЛИВАЕТСЯ через дыру.
После финиша очередь продолжает доливать до краёв — фигура остаётся полной, лишнее сыплется струёй из дыры.
Счётчик = сколько шаров всего родилось (растёт только вверх). Подкласс задаёт AREA, sample_inside(k), top_spawn(k)."""
import math
import numpy as np
from scipy.spatial import cKDTree
from s2d02_base import BaseSim
from mochi_style import smooth

FULL = 0.80                     # доля площади фигуры, занятая шарами = «переполнилась»
E_HI, E_LO = 0.95, 0.30         # упругость стенок: пока шаров мало — живые отскоки, в толпе — спокойная куча
EB_HI, EB_LO = 0.6, 0.15        # упругость шар-шар


class EscapeSim(BaseSim):
    AREA = 1.0; TARGET_EST = 3000; SPAWN_V = 420.0
    def esc_init(self):
        self.esc = np.zeros(len(self.w.p), bool); self.queue = 0; self.made = 2; self.n_done = None
        self.t_esc = []; self.miss = 0; self.ew = E_HI; self.TARGET = self.TARGET_EST
    @property
    def n(self): return self.n_done if self.n_done is not None else self.made
    def n_in(self): return int(len(self.w.p) - self.esc.sum())
    def fill(self): return self.n_in() * math.pi * self.R ** 2 / self.AREA
    def _add(self, p, v, col):
        super()._add(p, v, col)
        if not hasattr(self, "esc"): return
        if len(self.esc) < len(self.w.p): self.esc = np.r_[self.esc, np.zeros(len(self.w.p) - len(self.esc), bool)]
    # --- подкласс ---
    def sample_inside(self, k): raise NotImplementedError
    def pair_spawn(self): raise NotImplementedError
    def gap_point(self): raise NotImplementedError
    # --- побег ---
    def on_escape(self, idx):
        """idx — индексы, только что вылетевших за стенку через дыру."""
        if not len(idx): return
        w = self.w; idx = np.array(sorted(set(int(i) for i in idx))); pe = idx[idx < 2]; oth = idx[idx >= 2]
        self.esc[oth] = True
        for j in pe:                                                  # пара не теряется: из дыры — обратно наверх
            w.p[j] = self.pair_spawn(); w.v[j] = [self.rng.uniform(-150, 150), -200]
        ex = w.p[oth[0]] if len(oth) else self.gap_point()
        self.queue += 3 * len(oth) + 2 * len(pe)
        if self.t_done is None:
            self.t_esc.append((self.vt, float(ex[0]), float(ex[1]))); self.t_esc = self.t_esc[-40:]
            self.ev9.append((self.vt, "escape", float(np.clip((ex[0] - 960) / 960, -1, 1)), 0.1, min(1.0, len(idx) / 10)))
    def release(self):
        """Рожаем из очереди в свободные места: не больше K за кадр, без наложений."""
        n_in = self.n_in(); cap = int(FULL * self.AREA / (math.pi * self.R ** 2))
        if self.t_done is not None: self.queue = max(self.queue, cap - n_in + 6)   # после финиша — доливаем до краёв
        K = int(min(self.queue, 3 + 0.035 * n_in))
        if K <= 0: return 0
        cand = self.sample_inside(K * 8); P = self.w.p[~self.esc]
        if len(P):
            dd, _ = cKDTree(P).query(cand, k=1); cand = cand[dd > 2.15 * self.R]
        acc = []
        for q in cand:                                                # жадно: новые не налезают друг на друга
            if all((q[0] - a[0]) ** 2 + (q[1] - a[1]) ** 2 > (2.15 * self.R) ** 2 for a in acc[-40:]): acc.append(q)
            if len(acc) >= K: break
        if not acc:
            self.miss += 1; return 0
        acc = np.array(acc); k = len(acc); self.miss = 0 if k >= K // 2 else self.miss + 1
        lively = 1 - smooth(n_in / 250)
        an = self.rng.uniform(0, 2 * math.pi, k); sp = self.SPAWN_V * lively + 40
        vv = np.c_[np.cos(an), np.sin(an)] * sp; vv[:, 1] += 60 * (1 - lively)
        k0 = len(self.w.p); self._add(acc, vv, self.rng.integers(0, len(self.PAL), k)); self.cut_t[k0:] = self.vt - 0.18
        for q in acc[:5]: self.flash.append((float(q[0]), float(q[1]), self.vt))
        self.flash = self.flash[-60:]; self.queue -= k
        if self.t_done is None: self.made += k
        return k
    def update(self, vt, fps=30):
        if self.t_done is None: self.TARGET = max(self.TARGET_EST, self.made + 1)        # базовый «done по TARGET» не срабатывает
        super().update(vt, fps)
        n_in = self.n_in(); kq = smooth(n_in / 500)
        self.ew = E_HI + (E_LO - E_HI) * kq; self.w.e_ball = EB_HI + (EB_LO - EB_HI) * kq
        self.release()
        if self.t_done is None and (self.fill() >= FULL or (self.miss >= 10 and self.fill() >= 0.68)):
            self.t_done = vt; self.n_done = self.made; self.TARGET = self.made
            if __import__("os").environ.get("ESCDBG"): print("DONE", vt, "fill", round(self.fill(), 3), "n_in", self.n_in(), "made", self.made, "miss", self.miss, "q", self.queue, flush=True)
            self.ev9.append((vt, "chime", 0, 0, 0.9)); self.on_done()
        P = self.w.p; gone = self.esc & ((P[:, 1] > 1120) | (P[:, 0] < -40) | (P[:, 0] > 1960))
        if gone.any():
            keep = ~gone; keep[:2] = True; self.w.keep(keep); self.cd = self.cd[keep]; self.cut_t = self.cut_t[keep]; self.esc = self.esc[keep]
