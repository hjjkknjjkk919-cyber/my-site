"""Движок залипалок: частицы разного радиуса, статичные тела, чаша-круг / кружка-прямоугольник,
гравитация, притяжение к центру, разрыв в стенке. Правила (rules.py) вешаются хуками."""
import math, os
import numpy as np
from scipy.spatial import cKDTree

PORTRAIT = os.environ.get("S2D_PORTRAIT") == "1"                             # вертикальный кадр 1080×1920 для Shorts (shorts.py); без переменной всё как в длинном ролике
W, H, FPS, SUB = (1080, 1920, 60, 3) if PORTRAIT else (1920, 1080, 60, 3)
CX, CY, R0 = (540, 880, 430) if PORTRAIT else (960, 540, 430)
if PORTRAIT:                                                                # numba запоминает W, H, CX, CY внутри собранного кода: у вертикали свой кэш, иначе стенки останутся от широкого кадра
    import sys
    assert "numba" not in sys.modules, "engine надо импортировать раньше numba"; os.environ["NUMBA_CACHE_DIR"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "__pycache__", "portrait")


class World:
    def __init__(self, rng, v0=360.0, normalize=True, gravity=None, e_ball=1.0, e_wall=1.0,
                 container="circle", R=R0, rect=None, attract=0.0, gap=None, hit_v=0.0):
        self.rng, self.v0, self.normalize, self.gravity = rng, v0, normalize, gravity
        self.e_ball, self.e_wall, self.container, self.R, self.rect = e_ball, e_wall, container, R, rect
        self.attract, self.gap, self.hit_v = attract, gap, hit_v
        self.c = np.array([CX, CY], float)
        self.p = np.zeros((0, 2)); self.v = np.zeros((0, 2)); self.r = np.zeros(0)
        self.col = np.zeros(0, int); self.static = np.zeros(0, bool); self.lvl = np.zeros(0, int)
        self.t, self.events, self.n_hits = 0.0, [], 0

    # ---- состав ----
    def add(self, p, v, r, col, static=False, lvl=0):
        p = np.atleast_2d(np.asarray(p, float)); k = len(p)
        v = np.broadcast_to(np.asarray(v, float), (k, 2))
        self.p = np.vstack([self.p, p]); self.v = np.vstack([self.v, v])
        self.r = np.r_[self.r, np.broadcast_to(r, k)]; self.col = np.r_[self.col, np.broadcast_to(col, k)].astype(int)
        self.static = np.r_[self.static, np.broadcast_to(static, k)].astype(bool); self.lvl = np.r_[self.lvl, np.broadcast_to(lvl, k)].astype(int)

    def keep(self, m):
        for a in ("p", "v", "r", "col", "static", "lvl"):
            setattr(self, a, getattr(self, a)[m])

    def rand_dir(self, k):
        a = self.rng.uniform(0, 2 * math.pi, k)
        return np.c_[np.cos(a), np.sin(a)]

    @property
    def n(self): return int((~self.static).sum())

    def ev(self, kind, val=0): self.events.append((self.t, kind, val))

    # ---- шаг ----
    def step(self, rule, dt):
        dyn = ~self.static
        if self.gravity is not None:
            self.v[dyn] += np.asarray(self.gravity(self.t)) * dt
        if self.attract:
            d = self.c - self.p[dyn]; dist = np.maximum(np.linalg.norm(d, axis=1), 60)[:, None]
            self.v[dyn] += d / dist * (self.attract / dist * 60) * dt
        self.p[dyn] += self.v[dyn] * dt
        if len(self.p) > 1:
            self._pairs(rule)
        self._walls(rule)
        if self.gravity is not None and len(self.p) > 1:      # реализм: доп. итерации разрешения контактов — плотные кучи без «желе»
            for _ in range(self.iters - 1): self._relax()
        if self.normalize:
            dyn = ~self.static
            sp = np.maximum(np.linalg.norm(self.v[dyn], axis=1), 1e-6)
            target = getattr(rule, "speed", None)
            self.v[dyn] *= ((target if target is not None else self.v0) / sp)[:, None]
        self.t += dt

    def _pairs(self, rule):
        pr = cKDTree(self.p).query_pairs(2 * float(self.r.max()), output_type="ndarray")
        if not len(pr):
            return
        i, j = pr[:, 0], pr[:, 1]
        d = self.p[j] - self.p[i]; dist = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
        m = (dist < self.r[i] + self.r[j]) & ~(self.static[i] & self.static[j])
        i, j, d, dist = i[m], j[m], d[m], dist[m]
        if not len(i):
            return
        if hasattr(rule, "on_pairs"):
            ok = rule.on_pairs(self, i, j)
            if ok is None:                       # правило перестроило мир — пропускаем физику в этот шаг
                return
            i, j, d, dist = i[ok], j[ok], d[ok], dist[ok]
        n = d / dist[:, None]
        wi = np.where(self.static[i], 0, 1 / self.r[i] ** 2); wj = np.where(self.static[j], 0, 1 / self.r[j] ** 2)
        ws = wi + wj
        ov = (self.r[i] + self.r[j] - dist)
        np.add.at(self.p, i, -(ov * wi / ws)[:, None] * n); np.add.at(self.p, j, (ov * wj / ws)[:, None] * n)
        vn = np.einsum("ij,ij->i", self.v[j] - self.v[i], n)
        mm = vn < 0
        jimp = (-(1 + self.e_ball) * vn[mm] / ws[mm])[:, None] * n[mm]
        np.add.at(self.v, i[mm], -jimp * wi[mm][:, None]); np.add.at(self.v, j[mm], jimp * wj[mm][:, None])

    iters = 3

    def _relax(self):
        """Только позиционная коррекция (без событий и импульсов): шары не проваливаются друг в друга."""
        pr = cKDTree(self.p).query_pairs(2 * float(self.r.max()), output_type="ndarray")
        if len(pr):
            i, j = pr[:, 0], pr[:, 1]; d = self.p[j] - self.p[i]; dist = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
            m = (dist < self.r[i] + self.r[j]) & ~(self.static[i] & self.static[j]); i, j, d, dist = i[m], j[m], d[m], dist[m]
            if len(i):
                n = d / dist[:, None]; wi = np.where(self.static[i], 0, 1.0); wj = np.where(self.static[j], 0, 1.0); ws = np.maximum(wi + wj, 1e-9)
                ov = (self.r[i] + self.r[j] - dist) * 0.8
                np.add.at(self.p, i, -(ov * wi / ws)[:, None] * n); np.add.at(self.p, j, (ov * wj / ws)[:, None] * n)
        if self.container == "circle" and self.R < 1e6 and self.gap is None:
            dyn = np.where(~self.static)[0]; d = self.p[dyn] - self.c; dist = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
            out = dist > self.R - self.r[dyn]
            if out.any(): self.p[dyn[out]] = self.c + d[out] / dist[out][:, None] * (self.R - self.r[dyn[out]])[:, None]

    def _walls(self, rule):
        dyn = np.where(~self.static)[0]
        if self.container == "circle":
            d = self.p[dyn] - self.c; dist = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
            out = dist > self.R - self.r[dyn]
            if self.gap is not None and out.any():
                ang = np.arctan2(d[:, 1], d[:, 0]); g0, half = self.gap(self.t)
                ingap = np.abs((ang - g0 + math.pi) % (2 * math.pi) - math.pi) < half
                esc = out & ingap & (dist > self.R - self.r[dyn] * 0.2)
                if esc.any() and hasattr(rule, "on_escape"):
                    rule.on_escape(self, dyn[esc]); return
                out &= ~ingap
            if not out.any():
                return
            idx = dyn[out]; n = d[out] / dist[out][:, None]
            vn = np.einsum("ij,ij->i", self.v[idx], n)
            hit = vn > 0
            self.v[idx[hit]] -= ((1 + self.e_wall) * vn[hit])[:, None] * n[hit]
            if self.gravity is not None and hit.any():          # трение о стенку: шар катится, а не скользит
                vt = self.v[idx[hit]] - np.einsum("ij,ij->i", self.v[idx[hit]], n[hit])[:, None] * n[hit]
                self.v[idx[hit]] -= vt * 0.04
            self.p[idx] = self.c + n * (self.R - self.r[idx])[:, None]
            strong = hit & (vn > self.hit_v)
            if strong.any():
                self.n_hits += int(strong.sum())
                rule.on_wall(self, idx[strong], self.c + n[strong] * self.R, n[strong])
        else:  # кружка: стенки слева/справа/снизу, верх открыт
            x0, x1, yb = self.rect
            hits, pts, ns = [], [], []
            for side in ("l", "r", "b"):
                if side == "l": m = self.p[dyn, 0] < x0 + self.r[dyn]; nn = np.array([-1.0, 0])
                elif side == "r": m = self.p[dyn, 0] > x1 - self.r[dyn]; nn = np.array([1.0, 0])
                else: m = self.p[dyn, 1] > yb - self.r[dyn]; nn = np.array([0, 1.0])
                if self.p.size and side != "b":
                    m &= self.p[dyn, 1] > self.rect_top
                idx = dyn[m]
                if not len(idx): continue
                vn = self.v[idx] @ nn
                if side == "l": self.p[idx, 0] = x0 + self.r[idx]
                elif side == "r": self.p[idx, 0] = x1 - self.r[idx]
                else: self.p[idx, 1] = yb - self.r[idx]
                h = vn > 0
                self.v[idx[h]] -= ((1 + self.e_wall) * vn[h])[:, None] * nn
                s = h & (vn > self.hit_v)
                hits.append(idx[s]); pts.append(self.p[idx[s]]); ns.append(np.repeat(nn[None], s.sum(), 0))
            if hits and sum(len(h) for h in hits):
                idx = np.concatenate(hits); self.n_hits += len(idx)
                rule.on_wall(self, idx, np.concatenate(pts), np.concatenate(ns))
