"""s2d04 №22 «Два ковша»: ковши сходятся, складывают створки в коробку и давят всё, что внутри; раздавлен один — стало четыре. Откуда: «Меч» 50qIQSMSgnk, 6-я механика, 2:27–3:00.
С кадров снято (в радиусах круга): верхняя планка едет справа, нижняя слева (зеркально через центр); полка на ±0,45 → ±0,66, конец доезжает до −0,96; полки сходятся до ±0,26, створка длиной 0,46 складывается на 90°, коробка сжимается почти до нуля;
потом раскрывается до ±0,46, створки поднимаются, планки прижимают новых к дугам и уезжают. Шар 0,039 радиуса, без тяжести. Счёт 1, 4, 7, 16, 25, 37, 70, 124, 226, 385, 490 — круг лопнул.
Своё: круглый бильярдный стол — сукно, деревянный борт, шары с полосами и номерным пятном катятся по-настоящему; планки — кленовые с латунной петлёй. Звук бильярда."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_22", ref="scratchpad/refv/50qIQSMSgnk")
RB = 19.0; HWB = 13.0; LF = 226.0; SUB = 8; LV = 1100.0; NMAX = 2600; YB = 127.0; CAP = (166, 166, 66, 66); TIGHT = 4; WAIT = .30
KEY = np.array([(0, .45, .62, 0), (.13, .62, .30, 0), (.30, .665, -.50, 0), (.455, .26, -.40, 90), (.565, .26, -.036, 90), (.60, .26, -.036, 90), (.725, .26, -.46, 90), (.87, .68, -.50, 0), (1.0, .45, .62, 0)], float)


@njit(cache=True)
def pose(u, K):
    """Верхняя планка: полка y, петля x, угол створки (0 — вытянута влево, 90° — вниз)."""
    i = 0
    while i < len(K) - 2 and u >= K[i + 1, 0]: i += 1
    k = (u - K[i, 0]) / (K[i + 1, 0] - K[i, 0]); k = k * k * (3 - 2 * k); return -(K[i, 1] + (K[i + 1, 1] - K[i, 1]) * k) * RI, (K[i, 2] + (K[i + 1, 2] - K[i, 2]) * k) * RI, math.radians(K[i, 3] + (K[i + 1, 3] - K[i, 3]) * k)


@njit(cache=True)
def step(P, V, R, on, n, h, a, b, res, hits, nh, t, wall):
    """a, b — положение планок в начале и в конце подшага (y, x петли, угол). Удары упругие, поправка мест скорости не добавляет."""
    Q = P[:n].copy(); res[:n] = 0
    for i in range(n):
        if on[i]: V[i] *= 1 - .03 * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
    I, J, rm = near(P, R, on, n, .20)
    for it in range(6):
        for m in range(len(I)):
            i, j = I[m], J[m]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = R[i] + R[j]; d2 = dx * dx + dy * dy
            if d2 >= s * s: continue
            d = math.sqrt(d2) + 1e-6; ux, uy = dx / d, dy / d; e = min(3.0, (s - d) / 2); P[i, 0] -= ux * e; P[i, 1] -= uy * e; P[j, 0] += ux * e; P[j, 1] += uy * e; res[i] += e; res[j] += e; v = (V[j, 0] - V[i, 0]) * ux + (V[j, 1] - V[i, 1]) * uy
            if v < 0:
                g = -v * .985; V[i, 0] -= ux * g; V[i, 1] -= uy * g; V[j, 0] += ux * g; V[j, 1] += uy * g
                if -v > 90 and it == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, (P[i, 0] + P[j, 0]) / 2, (P[i, 1] + P[j, 1]) / 2, -v, 0; nh += 1
        for i in range(n):
            if not on[i]: continue
            for w in range(2):                                                  # верхняя и нижняя (зеркало через центр)
                g = 1.0 if w == 0 else -1.0; x, y = g * (P[i, 0] - 1235.0), g * (P[i, 1] - 540.0)
                for p in range(2):
                    if p == 0: qx, qy = max(x, b[1]), b[0]; sx, sy = (b[1] - a[1]) / h if x < b[1] else 0.0, (b[0] - a[0]) / h
                    else:
                        cx, cy = -math.cos(b[2]), math.sin(b[2]); l = min(LF, max(0.0, (x - b[1]) * cx + (y - b[0]) * cy)); qx, qy = b[1] + cx * l, b[0] + cy * l; w_ = (b[2] - a[2]) / h; sx, sy = (b[1] - a[1]) / h + math.sin(b[2]) * w_ * l, (b[0] - a[0]) / h + math.cos(b[2]) * w_ * l
                    dx, dy = x - qx, y - qy; d = math.hypot(dx, dy); s = R[i] + HWB
                    if d < s:
                        if d < 1e-6: dx, dy, d = 0.0, 1.0, 1.0
                        ux, uy = dx / d, dy / d; e = min(6.0, s - d); P[i, 0] += g * ux * e; P[i, 1] += g * uy * e; res[i] += e; v = (g * V[i, 0] - sx) * ux + (g * V[i, 1] - sy) * uy
                        if v < 0:
                            V[i, 0] -= g * 1.7 * v * ux; V[i, 1] -= g * 1.7 * v * uy
                            if -v > 150 and nh < len(hits) and it == 0: hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, P[i, 0], P[i, 1], -v, 2; nh += 1
            if wall:
                dx, dy = P[i, 0] - 1235.0, P[i, 1] - 540.0; d = math.hypot(dx, dy)
                if d > RI - R[i]:
                    ux, uy = dx / d, dy / d; res[i] += min(6.0, d - RI + R[i]); P[i, 0] = 1235.0 + ux * (RI - R[i]); P[i, 1] = 540.0 + uy * (RI - R[i]); v = V[i, 0] * ux + V[i, 1] * uy
                    if v > 0:
                        V[i, 0] -= 1.95 * v * ux; V[i, 1] -= 1.95 * v * uy
                        if v > 90 and nh < len(hits) and it == 0: hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, P[i, 0], P[i, 1], v, 1; nh += 1
    for i in range(n):
        if not on[i]: continue
        dx, dy = P[i, 0] - Q[i, 0], P[i, 1] - Q[i, 1]; d = math.hypot(dx, dy); z = math.hypot(V[i, 0], V[i, 1])
        if d > 7.0: P[i, 0] = Q[i, 0] + dx / d * 7.0; P[i, 1] = Q[i, 1] + dy / d * 7.0
        if z > 900: V[i, 0] *= 900 / z; V[i, 1] *= 900 / z
    return nh


@njit(cache=True)
def lap(P, R, on, n):
    """Насколько шары налезают друг на друга: средняя и худшая десятая доля, в частях диаметра."""
    I, J, rm = near(P, R, on, n, .02); w = np.zeros(n); k = 0
    for m in range(len(I)):
        i, j = I[m], J[m]; s = R[i] + R[j]; d = math.hypot(P[j, 0] - P[i, 0], P[j, 1] - P[i, 1])
        if d < s: e = (s - d) / s; w[i] = max(w[i], e); w[j] = max(w[j], e)
    q = np.sort(w[on[:n]]); return q.mean(), q[int(len(q) * .9)]


YS = np.arange(100.0, 420.0); _c = np.minimum(1, (YS + HWB) / RI); ROOM = RI * RI * (np.arccos(_c) - _c * np.sqrt(1 - _c * _c)) * .80 / (math.pi * RB * RB)       # сколько шаров помещается между планкой на высоте YS и дугой
def limit(P, on, n, y): d = P[:n, 1][on[:n]] - CY; k = max(int((d < -y).sum()), int((d > y).sum())); return float(np.interp(-k, -ROOM, YS))
def held(p, lim): return np.array([-min(-p[0], max(lim, .26 * RI)), p[1], p[2]])      # тесно — планка упирается в шары и дальше не идёт


TT = [2.30, 2.25, 2.2, 2.15, 2.1, 2.05, 2.0, 2.0, 1.95, 1.95, 1.9, 1.9, 1.9]; U0 = .16
A = np.r_[-U0 * TT[0], np.cumsum(TT) - U0 * TT[0]]


def sim(seed=7, cap=23):
    r = np.random.default_rng(int(seed)); P, V, R = np.zeros((NMAX, 2)), np.zeros((NMAX, 2)), np.full(NMAX, RB); on = np.zeros(NMAX, bool); res = np.zeros(NMAX); tb = np.full(NMAX, -9.0); gen = np.zeros(NMAX, int); hits = np.zeros((900000, 5)); nh = 0; n = 1; P[0] = CX + 20, CY - 10; V[0] = 210, 260; on[0] = True
    rec = Rec(); crush = []; h = 1 / FPS / SUB; boom = None; fi = 0; tops = []; area = math.pi * RI * RI; lim = 400.0; laps = []; tight = 0; stuck = None
    def at(t): k = int(np.searchsorted(A, t, "right")) - 1; return (t - A[k]) / TT[k]
    while fi < cap * FPS:
        t = fi / FPS
        for q in range(SUB):
            tq = t + q * h; u = at(tq); a = held(pose(u, KEY), lim); lim += np.clip(limit(P, on, n, -a[0]) - lim, -3.0, 1.5); b = held(pose(at(tq + h - 1e-9), KEY), lim); R[:n] = RB * (.36 + .64 * np.clip((tq - tb[:n]) / .34, 0, 1)); nh = step(P, V, R, on, n, h, a, b, res, hits, nh, tq, boom is None)
            if .40 < u < .60 and boom is None:                                  # коробка закрыта и сжимается
                w = -b[1] - HWB; z = np.where(on[:n] & (np.abs(P[:n, 0] - CX) < w + 9) & (np.abs(P[:n, 1] - CY) < YB))[0]; room = max(0, 4 * w * (YB - HWB)) * .84; need = math.pi * RB * RB * len(z)
                while len(z) and (need > room or 2 * w < 2.05 * RB) and n + 4 < NMAX and b[2] > 1.5 and tight < TIGHT:
                    i = z[np.argmax(res[z] + 2 * r.random(len(z)) + .03 * np.abs(P[z, 0] - CX))]; z = z[z != i]; need -= math.pi * RB * RB; on[i] = False; crush.append((tq, P[i, 0], P[i, 1], i, gen[i]))
                    dy, dx = P[:n, 1] - CY, P[:n, 0] - CX; o_ = on[:n]; m_ = np.abs(dy) <= YB; got = [int((o_ & (dy < -YB)).sum()), int((o_ & (dy > YB)).sum()), int((o_ & m_ & (dx < -w)).sum()), int((o_ & m_ & (dx > w)).sum())]
                    for m in range(4):                                          # выскакивают туда, где есть место: за полки, а когда там полно — вбок
                        k = m // 2
                        if got[k] >= CAP[k]: k = int(np.argmax(np.array(CAP) - got)); tight += got[k] >= CAP[k]
                        got[k] += 1; g = -1 if k % 2 == 0 else 1; side = k > 1; o = P[:n][on[:n]]; ro = R[:n][on[:n]]; best = None
                        for c in range(16):                                     # из нескольких мест — самое свободное
                            q = np.array([CX + g * (w + 2 * HWB + RB * .6 + r.uniform(0, 8 + 14 * c)), CY + r.uniform(-90, 90)]) if side else np.array([P[i, 0] + (m % 2 - .5) * 16 + r.normal(0, 4 + 5 * c), CY + g * (YB + HWB + RB * .5 + r.uniform(0, 7 + 4 * c))])
                            z_ = float((np.hypot(*(o - q).T) - ro).min()) if len(o) else 99.0
                            if best is None or z_ > best[0]: best = (z_, q)
                            if z_ > .8 * RB: break
                        P[n] = best[1]; V[n] = (g * r.uniform(LV * .5, LV * 1.1), r.normal(0, LV * .3)) if side else (r.normal(0, LV * .4) + (m % 2 - .5) * LV * .5, g * r.uniform(LV * .5, LV * 1.1))
                        R[n] = RB * .36
                        on[n] = True; tb[n] = tq; gen[n] = gen[i] + 1; n += 1
        m = int(on[:n].sum()); fill = math.pi * float((R[:n][on[:n]] ** 2).sum()) / area; u = at(t)
        if tight >= TIGHT and stuck is None: stuck = t
        if stuck is not None and t >= stuck + WAIT: boom = t; break                       # новым шарам некуда деться — борт не выдержал
        y, x, g = held(pose(u, KEY), lim); rec.shot(P[:n], R[:n], on[:n], cnt=m, py=y, px=x, pa=g, fill=fill); fi += 1; laps.append(lap(P, R, on, n))
        if .60 < u < .63: tops.append((round(t, 1), m))
    if boom:                                                                    # борт лопнул — шары раскатились
        i = np.where(on[:n])[0]; d = P[i] - CC; l = np.hypot(*d.T)[:, None] + 1e-9; V[i] = d / l * (240 + 700 * l / RI) * r.uniform(.6, 1.25, (len(i), 1)) + r.normal(0, 70, (len(i), 2)); c = len(i)
        for k in range(int(1.20 * FPS)):
            t = boom + k / FPS; a = held(pose(at(t), KEY), lim); y, x, g = a; rec.shot(P[:n], R[:n], on[:n], cnt=c, py=y, px=x, pa=g, fill=fill)
            for q in range(SUB): tq = t + q * h; R[:n] = RB * (.36 + .64 * np.clip((tq - tb[:n]) / .34, 0, 1)); a = held(pose(at(tq), KEY), lim); lim = min(400.0, lim + 1.0); b = held(pose(at(tq + h - 1e-9), KEY), lim); nh = step(P, V, R, on, n, h, a, b, res, hits, nh, tq, False)
            on[:n] &= ~(np.abs(P[:n, 0] - 960) > 1500)
    F = len(rec.F); off = np.r_[0, np.cumsum([len(q[0]) for q in rec.F])]; M = np.concatenate([q[2] for q in rec.F]); PP = np.concatenate([q[0] for q in rec.F]).astype(float); rec.save(22, crush=np.array(crush), gen=gen[:n], hits=hits[:nh], boom=boom or -1.0, rot=roll(PP, M.astype(np.int64), off, n, RB).astype(np.float32)); u = sorted({round(a, 0): (a, b) for a, b in tops}.values()); laps = np.array(laps); q = int(laps[:, 0].argmax()); print("нахлёст средний", round(float(laps[q, 0]), 3), "у худших", round(float(laps[:, 1].max()), 3), "на", round(q / FPS, 2), "после ударов:", u, "лопнул на", boom and round(boom, 2), "раздавлено", len(crush), "ударов", nh)


@njit(cache=True)
def roll(P, I, off, n, rb):
    """Качение: сколько проехал, столько и повернулся. Для каждой записи — матрица поворота 3×3."""
    r = np.random; r.seed(5); M = np.zeros((n, 3, 3)); old = np.full((n, 2), np.nan); o = np.zeros((len(P), 9))
    for i in range(n):
        q = r.normal(0, 1, 4); q /= math.sqrt((q ** 2).sum()); w, x, y, z = q[0], q[1], q[2], q[3]; M[i] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    for f in range(len(off) - 1):
        for k in range(off[f], off[f + 1]):
            i = I[k]
            if not np.isnan(old[i, 0]):
                dx, dy = P[k, 0] - old[i, 0], P[k, 1] - old[i, 1]; d = math.hypot(dx, dy)
                if d > 1e-6:
                    a = d / rb; ax, ay = -dy / d, dx / d; c, s = math.cos(a), math.sin(a); K = np.array([[c + ax * ax * (1 - c), ax * ay * (1 - c), ay * s], [ax * ay * (1 - c), c + ay * ay * (1 - c), -ax * s], [-ay * s, ax * s, c]]); M[i] = K @ M[i]
            old[i, 0], old[i, 1] = P[k, 0], P[k, 1]
            for q in range(9): o[k, q] = M[i, q // 3, q % 3]
    return o


POOL = np.array([(250, 250, 246), (252, 204, 44), (44, 104, 236), (232, 48, 56), (152, 76, 210), (252, 134, 36), (120, 208, 76), (176, 40, 72), (44, 44, 52), (70, 200, 220)], float)


@njit(cache=True)
def table(dst, cx, cy, r, a):
    """Сукно: тёмно-зелёный круг, к краю темнее."""
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            d = math.hypot(x + .5 - cx, y + .5 - cy); v = cl(r - d + .5) * a
            if v > 0: k = 1 - .42 * (d / r) ** 2; w = 1 + .035 * (((x * 7 + y * 13) % 5) / 2.0 - 1); mixp(dst, y, x, 13 * k * w, 74 * k * w, 55 * k * w, v)


@njit(cache=True)
def poolballs(dst, X, Y, R, M, C, S, white):
    """Шары катятся: полоса и белое пятно поворачиваются вместе с шаром."""
    for i in range(len(X)):
        r = R[i]
        for py in range(max(0, int(Y[i] - r - 1)), min(dst.shape[0], int(Y[i] + r + 2))):
            for px in range(max(0, int(X[i] - r - 1)), min(dst.shape[1], int(X[i] + r + 2))):
                dx, dy = (px + .5 - X[i]) / r, (py + .5 - Y[i]) / r; q = dx * dx + dy * dy; d = math.sqrt(q); v = cl((1 - d) * r + .5)
                if v <= 0: continue
                z = math.sqrt(max(0.0, 1 - q)); b1 = M[i, 1] * dx + M[i, 4] * dy + M[i, 7] * z; b2 = M[i, 2] * dx + M[i, 5] * dy + M[i, 8] * z; w = cl((abs(b2) - .84) * r * 1.9 + .5); k = cl((abs(b1) - .52) * r * 1.2 + .5) if S[i] else 0.0; n = cl((abs(b2) - .965) * r * 2.6 + .5); w = max(w, k); sh = (.50 + .50 * cl((.93 - d) * r)) * (1.0 - .16 * (dx * .5 + dy * .8)); h = .75 * cl((.20 - math.hypot(dx + .34, dy + .42)) * r + .5)
                for c in range(3): u = C[i, c] + (white[c] - C[i, c]) * w; u += ((30.0 if S[i] < 2 else C[9, c] * 0 + (225.0 if c == 0 else 40.0)) - u) * n * .9; u = u * sh; u += (255 - u) * h; dst[py, px, c] += (min(255.0, u) - dst[py, px, c]) * v


class Scene(Fast):
    NO = 22; LABEL = "BALLS"; ROWS = [[("SQUASH ONE BALL,", WHITE)], [("GET", WHITE), ("FOUR.", RED)], [("HOW MANY FIT", WHITE)], [("ON THE TABLE?", WHITE)]]

    def setup(s):
        g = s.z["gen"].astype(int); r = np.random.default_rng(22); s.col = POOL[np.where(g == 0, 0, (g - 1) % 9 + 1)]; s.str = np.where(g == 0, 2, r.random(len(g)) < .5).astype(int); s.c = s.z["crush"]; s.boom = float(s.z["boom"]) if s.z["boom"] > 0 else 1e9; s.last(s.boom + .06, f"IT BROKE AT {int(s.z['cnt'].max())}!"); s.p = r.uniform(0, 1, (len(s.c), 8, 4)); r = np.random.default_rng(3); s.sight = np.arange(18) * math.pi / 9 + math.pi / 18

    def bar(s, f, g, y, x, a):
        """Планка с петлёй и створкой; g = 1 — верхняя, −1 — нижняя."""
        at = lambda px, py: (CX + g * px, CY + g * py); far = 760.0 + 1200 * s.gone; x += 1200 * s.gone; w = HWB; B = [at(x, y - w), at(far, y - w), at(far, y + w), at(x, y + w)]; cx, cy = -math.cos(a), math.sin(a); nx, ny = -cy, cx; F = [at(x + nx * w, y + ny * w), at(x + cx * LF + nx * w, y + cy * LF + ny * w), at(x + cx * LF - nx * w, y + cy * LF - ny * w), at(x - nx * w, y - ny * w)]
        for q in (B, F): shape(f, np.array(q) + (7, 10), (0, 0, 0), a=.38)
        wood, dark = np.array([240., 200, 140]), np.array([186., 132, 78])
        for q in (B, F): shape(f, q, (92, 56, 30)); m = np.mean(q, 0); e = np.array(q); e = e + np.sign(m - e) * np.minimum(2.2, np.abs(m - e)); shape(f, e, wood, dark)
        e = 1 if g > 0 else 1; I = [at(x + cx * 26 - nx * w * e, y + cy * 26 - ny * w * e), at(x + cx * (LF - 5) - nx * w * e, y + cy * (LF - 5) - ny * w * e), at(x + cx * (LF - 5) - nx * (w - 5) * e, y + cy * (LF - 5) - ny * (w - 5) * e), at(x + cx * 26 - nx * (w - 5) * e, y + cy * 26 - ny * (w - 5) * e)]; shape(f, I, (214, 44, 52)); X, Y = at(x, y); dot(f, X, Y, 17.5, (110, 70, 24)); dot(f, X, Y, 15.5, (240, 196, 92)); dot(f, X, Y, 5.5, (120, 78, 30))

    def draw(s, f, i, t):
        z = s.z; u = t - s.boom; ok = u < 0; al = 1.0 if ok else max(0.0, 1 - u / .28); wood = (112, 62, 34)
        if al > 0: table(f, CX, CY, RI + 2, al)
        if ok: circle(f, CX, CY, RI + 8, 25.0, np.array(wood, float), 1.0, 0.0, 1.0); [dot(f, CX + (RI + 21) * math.cos(q), CY + (RI + 21) * math.sin(q), 3.6, (244, 226, 190)) for q in s.sight]
        a, b = s.off[i], s.off[i + 1]; p, r, j = s.at(i); disc(f, p[:, 0] + 4, p[:, 1] + 5, np.zeros(len(p)), r, np.zeros((len(p), 3)), np.full(len(p), .34 * al)); poolballs(f, p[:, 0], p[:, 1], r, z["rot"][a:b].astype(float), np.r_[s.col[j], np.zeros((10, 3))], s.str[j], np.array([248., 246, 238]))
        e0, e1 = np.searchsorted(s.c[:, 0], [t - .42, t], "right")
        y, x, g = float(z["py"][i]), float(z["px"][i]), float(z["pa"][i]); lo = f[:, :760].copy(); s.bar(f, -1, y, x, g); s.bar(f, 1, y, x, g); k = np.clip((np.arange(760) + .5 - 690) / 50, 0, 1).astype(np.float32)[None, :, None]; f[:, :760] = lo + (f[:, :760] - lo) * k
        for m in range(e0, e1):
            te, X, Y, k, gg = s.c[m]; v = (t - te) / .42; w = s.p[m]; c = s.col[int(k)]; an = w[:, 0] * 6.28; d = (30 + 170 * w[:, 1]) * (1 - (1 - v) ** 3); chip(f, X + d * np.cos(an), Y + d * np.sin(an) * .8, w[:, 2] * 6 + 7 * v * (w[:, 3] - .5), (5 + 6 * w[:, 3]) * (1 - .5 * v), np.repeat(c[None], 8, 0), np.full(8, 1 - v ** 2))
            if v < .5: q = v * 2; dot(f, X, Y, 12 + 26 * q, (255, 255, 255), .8 * (1 - q), 12 + 26 * q - 4 * (1 - q) - .5)
        if ok: circle(f, CX, CY, RI, 8.0, np.array(WHITE, float)); 
        else: broken(f, u, 5, 22, wood, 760.0, 0.0, 0.0, RI + 8, 25.0); broken(f, u, 9, 26, WHITE, 980.0, 0.0, 0.0, RI, 8.0)
        lo = f[:, 640:760]; k = np.clip((np.arange(640, 760) + .5 - 690) / 50, 0, 1)[None, :, None]; lo *= k.astype(np.float32) if ok else 1; f[:, :640] *= 0 if ok else 1


if __name__ == "__main__": main(SPEC, sim, Scene, ((148.0, .5), (149.0, 1.2), (154.7, 5.5), (163.5, 13.6), (172.3, 19.4), (176.7, 20.6)), __file__)
