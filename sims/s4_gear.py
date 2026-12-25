"""s2d04 №5 «Шестерня»: каждый раздавленный шар делает её больше, пока она не сядет в круг. Откуда: «Лазерный меч» 50qIQSMSgnk, 5-я механика, 1:54–2:27.
С кадров примера снято: в круге 48 зубьев внутрь, у малой шестерни 7; катится внутри по часовой стрелке, круг за 3,5 с; шары падают, лежат во впадинах, у точки зацепления их давит, новые вылетают за шестернёй вверх;
тесно — уже не размножаются, шестерня съедает всех и встаёт зуб в зуб. Своё: шестерня собрана из раздавленных шаров (площадь честная: сколько раздавила, на столько выросла), счёт зубьев, цвета, звук."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_05", ref="scratchpad/refv/50qIQSMSgnk")
Z = 48; RR, RT, RP = 468.0, 426.0, 447.0; MO = 2 * RP / Z; ADD, DED = 19.0, 23.0; HT = 42.0; WR, WT = .30, .17; RB = 12.0; G = 1700.0; SUB = 8; LAP = 2.75; OM = 2 * math.pi / LAP; NMAX = 5000; NU0 = 7


@njit(cache=True)
def trap(s, q, wr, wt, h, r):
    """Зуб-трапеция: корень на q = 0 (полуширина wr), вершина на q = −h (wt). Сдвиг, который выводит шар r наружу."""
    sg = 1.0 if s >= 0 else -1.0; a = abs(s); ex, ey = wt - wr, -h; L2 = ex * ex + ey * ey; u = min(1.0, max(0.0, ((a - wr) * ex + q * ey) / L2)); dx, dy = a - wr - u * ex, q - u * ey; d = math.sqrt(dx * dx + dy * dy)
    tx = min(a, wt); ex2, ey2 = a - tx, q + h; d2 = math.sqrt(ex2 * ex2 + ey2 * ey2); ln = math.sqrt(L2); nx, ny = h / ln, (wt - wr) / ln; side = (a - wr) * nx + q * ny
    if q > -h and side < 0 and q < 6:                                          # внутри зуба: наружу через ближайший бок или вершину
        if -side < q + h: k = r - side; return sg * nx * k, ny * k
        return 0.0, -(q + h + r)
    if d <= d2:
        if d >= r or d < 1e-9: return 0.0, 0.0
        return sg * dx / d * (r - d), dy / d * (r - d)
    if d2 >= r or d2 < 1e-9: return 0.0, 0.0
    return sg * ex2 / d2 * (r - d2), ey2 / d2 * (r - d2)


@njit(cache=True)
def step(P, V, R, on, st, n, h, ph, nu, its, hits, nh, t, sq):
    Q = P[:n].copy(); K = np.zeros(n, np.int64); N = np.zeros((n, 2)); ones = np.ones(n); pr, pg = np.zeros(n), np.zeros(n)
    for i in range(n):
        if on[i]: V[i, 1] += G * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
    I, J, rm = near(P, R, on, n); rg = MO * nu / 2; dd = RP - rg; gx, gy = CX + dd * math.cos(ph), CY + dd * math.sin(ph); u0 = ph * Z / (2 * math.pi) + .5
    for it in range(its):
        push(P, R, I, J, .5 * rm, ones)
        for i in range(n):
            if not on[i]: continue
            r = R[i]; pg[i] = pr[i] = 0.0
            dx, dy = P[i, 0] - gx, P[i, 1] - gy; rho = math.hypot(dx, dy) + 1e-9                 # шестерня
            if rho < rg + ADD + r:
                th = math.atan2(dy, dx); a = th - ph; a -= 2 * math.pi * math.floor((a + math.pi) / (2 * math.pi)); v = u0 + a * nu / (2 * math.pi); e0, e1 = dx / rho, dy / rho; pt = 2 * math.pi * max(rho, .5 * rg) / nu; q = -(rho - rg + DED); ps = pq = 0.0
                if q > -r: pq = -(r + q)
                for k in (math.floor(v), math.floor(v) + 1):
                    a1, a2 = trap((v - k) * pt, q + pq, WR * pt, WT * pt, HT, r)
                    if a1 or a2: ps += a1; pq += a2
                z = math.hypot(ps, pq)
                if z > 0: g = min(1.0, .6 * r / z); mx, my = -e1 * ps * g - e0 * pq * g, e0 * ps * g - e1 * pq * g; P[i, 0] += mx; P[i, 1] += my; pg[i] = z; K[i] = 2; w = math.hypot(mx, my) + 1e-9; N[i, 0], N[i, 1] = mx / w, my / w
            dx, dy = P[i, 0] - CX, P[i, 1] - CY; rho = math.hypot(dx, dy) + 1e-9                  # круг с зубьями внутрь
            if rho > RT - r:
                v = math.atan2(dy, dx) * Z / (2 * math.pi); e0, e1 = dx / rho, dy / rho; pt = 2 * math.pi * rho / Z; q = rho - RR; ps = pq = 0.0
                if q > -r: pq = -(r + q)
                for k in (math.floor(v), math.floor(v) + 1):
                    a1, a2 = trap((v - k) * pt, q + pq, WR * pt, WT * pt, HT, r)
                    if a1 or a2: ps += a1; pq += a2
                z = math.hypot(ps, pq)
                if z > 0: g = min(1.0, .8 * r / z); mx, my = -e1 * ps * g + e0 * pq * g, e0 * ps * g + e1 * pq * g; P[i, 0] += mx; P[i, 1] += my; pr[i] = z; K[i] = 1; w = math.hypot(mx, my) + 1e-9; N[i, 0], N[i, 1] = mx / w, my / w
    for i in range(n): sq[i] = min(pg[i], pr[i]) / RB if on[i] else 0.0
    return settle(P, V, Q, K, N, on, st, n, h, .9995, .35, 9.0, 1e9, 1500.0, hits, nh, t, 90.0)


@njit(cache=True)
def free(P, R, on, n, x, y, r, gx, gy, rg):
    """Есть ли место для нового шара: не ближе касания к другим, к шестерне и к зубьям круга."""
    if math.hypot(x - CX, y - CY) > RT - r - 2 or math.hypot(x - gx, y - gy) < rg + ADD + r + 2: return False
    for i in range(n):
        if on[i] and (P[i, 0] - x) ** 2 + (P[i, 1] - y) ** 2 < (R[i] + r) ** 2: return False
    return True


def sim(seed=3, cap=26, show=0):
    rg_ = np.random.default_rng(int(seed)); P, V, R = np.zeros((NMAX, 2)), np.zeros((NMAX, 2)), np.full(NMAX, RB); on = np.zeros(NMAX, bool); st = np.zeros(NMAX, np.int64); sq = np.zeros(NMAX); tb = np.full(NMAX, -9.0); gen = np.zeros(NMAX, int); hits = np.zeros((400000, 6)); nh = 0; n = 3
    P[:3] = [(CX - 40, CY - 250), (CX + 26, CY - 330), (CX - 6, CY - 420)]; V[:3, 1] = 500; on[:3] = True; ph = math.radians(-62); nu = float(NU0); psi = 0.0; mass = 0; rec = Rec(); crush = []; fi = 0; t = 0.0; fit = None; h = 1 / FPS / SUB; A0 = math.pi * (MO * NU0 / 2) ** 2; ex = np.zeros(NMAX)
    while fi < cap * FPS:
        t = fi / FPS
        if fit is None:
            for q in range(SUB):
                R[:n] = RB * (.45 + .55 * np.clip((t + q * h - tb[:n]) / .12, 0, 1)); goal = min(41, int(2 * math.sqrt((A0 + mass * math.pi * RB ** 2 * 1.10) / math.pi) / MO)); w = 6.0 + 1.5 * max(0, goal - nu)
                if nu < goal: k = nu - math.floor(nu + 1e-9); nu = min(goal, nu + h * w * (.25 + 1.5 * math.sin(math.pi * min(1, max(.04, k)))))
                ph += OM * h; psi += OM * (1 - Z / nu) * h; nh = step(P, V, R, on, st, n, h, ph, nu, 9, hits, nh, t + q * h, sq); rg = MO * nu / 2; gx, gy = CX + (RP - rg) * math.cos(ph), CY + (RP - rg) * math.sin(ph)
                ex[:n] = np.where(sq[:n] > .30, ex[:n] + h, 0)
                for i in np.where((ex[:n] > .010) & on[:n])[0]:                  # зажало между зубьями дольше сотой доли секунды — раздавлен
                    on[i] = False; mass += 1; a = math.atan2(P[i, 1] - gy, P[i, 0] - gx); crush.append((t + q * h, P[i, 0], P[i, 1], i, a - psi, math.sqrt((MO * NU0 / 2) ** 2 + mass * RB ** 2 * 1.10) - DED - 6 + rg_.uniform(-5, 5), gen[i])); room = math.pi * (RT ** 2 - rg ** 2) * .80 / (math.pi * RB ** 2) - on[:n].sum(); left = 3
                    if mass > 340 or (room < 40 and goal > 15): continue
                    for w_ in range(140):                                       # тесно — ищем место всё дальше за шестернёй
                        b = ph - rg_.uniform(.05, .34 + .008 * w_) - .55 * rg / RP * rg_.random(); rr = RT - RB - 3 - rg_.uniform(0, 40 + .5 * rg + 2.2 * w_); x, y = CX + rr * math.cos(b), CY + rr * math.sin(b)
                        if n < NMAX and free(P, R, on, n, x, y, RB * .75, gx, gy, rg): u = b + math.pi + rg_.normal(0, .34); s = rg_.uniform(560, 980); P[n] = x, y; V[n] = s * math.cos(u), s * math.sin(u) - 130; on[n] = True; tb[n] = t + q * h; gen[n] = gen[i] + 1; ex[n] = 0; n += 1; left -= 1
                        if not left: break
            if nu >= 40.99 and not on[:n].any(): fit = (t, ph, psi, nu)
            sc, cen, tee = 1.0, RP - MO * nu / 2, nu
        else:                                                                   # встаёт на ось, зубьев становится 48, и садится в круг
            u = t - fit[0]; k = ease(u / .42); s2 = ease((u - .40) / .16); ph = fit[1] + OM * .42 * (1 - (1 - min(1, u / .42)) ** 2) / 2; nu = 41 + 7 * k; cen = (RP - MO * 41 / 2) * (1 - k); sc = (41 + 7 * k) ** -1 * (41 + 3.6 * k + 3.4 * s2 * 1.0); tee = nu; psi = fit[2] + OM * (1 - Z / 41) * .42 * (1 - (1 - min(1, u / .42)) ** 2) / 2
            if u > 1.22: break
        rec.shot(P[:n], R[:n], on[:n], cnt=int(nu + .02), ph=ph, nu=tee, psi=psi, cen=cen, sc=sc); fi += 1
        if show and fi % 60 == 0: print(fi // 60, "шаров", on[:n].sum(), "раздавлено", mass, "зубьев", round(nu, 1), flush=True)
    rec.save(5, crush=np.array(crush), gen=gen[:n], hits=hits[:nh], fit=fit[0] if fit else -1); print("раздавлено", mass, "сели", fit and round(fit[0], 2), "ударов", nh)


def ringteeth():
    a = []
    for k in range(Z):
        for v, r in ((k - WR, RR), (k - WT, RT), (k + WT, RT), (k + WR, RR)): b = v * 2 * math.pi / Z; a.append((CX + r * math.cos(b), CY + r * math.sin(b)))
        b = (k + .5) * 2 * math.pi / Z; a.append((CX + RR * math.cos(b), CY + RR * math.sin(b)))
    return np.array(a)


def gearpts(gx, gy, ph, nu, sc):
    """Контур: зубья отсчитываются от точки зацепления; новый зуб прорезается с дальней стороны."""
    u0 = ph * Z / (2 * math.pi) + .5; v0, v1 = u0 - nu / 2, u0 + nu / 2; rg = MO * nu / 2; ra, rb = (rg - DED), (rg + ADD); L = []
    def rad(v): d = abs(v - round(v)); return rb if d <= WT else ra if d >= WR else rb + (ra - rb) * (d - WT) / (WR - WT)
    q = [v0]
    for k in range(math.floor(v0), math.ceil(v1) + 1): q += [v for v in (k - .5, k - .4, k - WR, k - WT, k - WT / 2, k, k + WT / 2, k + WT, k + WR, k + .4) if v0 < v < v1]
    for v in q + [v1]: b = ph + (v - u0) * 2 * math.pi / nu; r = rad(v) * sc; L.append((gx + r * math.cos(b), gy + r * math.sin(b)))
    return np.array(L)


@njit(cache=True)
def chips(dst, X, Y, A, C, r):
    """Раздавленные шары в теле шестерни: плоские лепёшки вдоль обода."""
    for i in range(len(X)):
        ca, sa = math.cos(A[i]), math.sin(A[i]); e = 1.75 * r + 2
        for y in range(max(0, int(Y[i] - e)), min(dst.shape[0], int(Y[i] + e) + 1)):
            for x in range(max(0, int(X[i] - e)), min(dst.shape[1], int(X[i] + e) + 1)):
                dx, dy = x + .5 - X[i], y + .5 - Y[i]; u, v = dx * ca + dy * sa, -dx * sa + dy * ca; m = max(0.0, abs(u) - r * .85); d = math.sqrt(m * m + v * v) - r * .74; a = cl(.5 - d)
                if a > 0: k = 1.0 if d < -2.2 else .62; w = .30 * cl(.5 - (math.hypot(max(0.0, abs(u + 2) - r * .5), v + r * .28) - r * .20)); mixp(dst, y, x, C[i, 0] * k + (255 - C[i, 0] * k) * w, C[i, 1] * k + (255 - C[i, 1] * k) * w, C[i, 2] * k + (255 - C[i, 2] * k) * w, a)


HUE = (.125, .02, .92, .80, .62, .53, .43, .30, .13, .04, .90, .74); STEEL = (226, 234, 246)


class Scene(Fast):
    NO = 5; LABEL = "TEETH"; ROWS = [[("EVERY CRUSH", WHITE)], [("GROWS THE", WHITE)], [("GEAR.", RED), ("WILL IT", WHITE)], [("EVER", WHITE), ("FIT?", RED)]]

    def setup(s):
        s.base = np.zeros((H, W, 3), np.float32); circle(s.base, CX, CY, RI, 8.0, np.array(WHITE, float)); a = np.linspace(0, 2 * np.pi, 720, endpoint=False); o = np.c_[CX + (RI + .5) * np.cos(a), CY + (RI + .5) * np.sin(a)]; q = ringteeth(); shape(s.base, np.r_[o, q], (232, 238, 248), (196, 206, 226), ends=[720, 720 + len(q)])
        r = np.random.default_rng(5); g = s.z["gen"].astype(int); s.hue = (np.array(HUE)[g % len(HUE)] + r.normal(0, .014, len(g))) % 1; s.col = hue_rgb(s.hue).astype(float); c = s.z["crush"]; s.c = c[np.argsort(c[:, 0])]; s.last(float(s.z["fit"]) + .58, "PERFECT FIT"); s.fit = float(s.z["fit"])

    def draw(s, f, i, t):
        z = s.z; f += s.base; ph, nu, sc, cen, psi = (float(z[k][i]) for k in ("ph", "nu", "sc", "cen", "psi")); gx, gy = CX + cen * math.cos(ph), CY + cen * math.sin(ph); p, r, j = s.at(i)
        if len(j): splat(f, p[:, 0], p[:, 1], r, s.col[j].astype(np.float32))
        rg = MO * nu / 2; q = gearpts(gx, gy, ph, nu, sc); m = int(np.searchsorted(s.c[:, 0], t)); c = s.c[:m]; now = s.col[c[-1, 3].astype(int)] if m else np.array([255, 205, 60.]); recent = s.col[c[max(0, m - 40):m, 3].astype(int)].mean(0) if m else now; shape(f, q, np.minimum(255, recent * .55 + 118), np.minimum(255, recent * .55 + 88))
        body = max(20.0, (rg - DED - 1) * sc); dot(f, gx, gy, body, (22, 26, 44))
        if m:
            k = body / (MO * 41 / 2 - DED - 1) if s.fit > 0 and t > s.fit else 1.0; rr = np.minimum(c[:, 5] * k, body - 9); a = c[:, 4] + psi; ok = rr > 24; age = np.clip((t - c[:, 0]) / .10, 0, 1); chips(f, gx + (rr * np.cos(a))[ok], gy + (rr * np.sin(a))[ok], (a + np.pi / 2)[ok], s.col[c[ok, 3].astype(int)], RB)
            e = c[t - c[:, 0] < .16]
            if len(e): u = (t - e[:, 0]) / .16; disc(f, e[:, 1], e[:, 2], 8 + 20 * u, 8 + 20 * u + 4 * (1 - u) + .5, np.full((len(e), 3), 255.), .85 * (1 - u))
        dot(f, gx, gy, 26, (240, 244, 252)); dot(f, gx, gy, 20, (30, 34, 56)); dot(f, gx, gy, 8, (240, 244, 252))
        if s.fit > 0 and t > s.fit + .54: u = t - s.fit - .54; circle(f, CX, CY, RI, 8 + 5 * math.exp(-u / .1), np.array([255., 255, 255]), 1.0, .20 + .55 * math.exp(-u / .22), 60.0)


if __name__ == "__main__": main(SPEC, sim, Scene, ((118.1, .55), (131.4, 6.6), (136.4, 10.6), (139.7, 14.2), (141.3, 16.0), (146.4, 21.2)), __file__)
