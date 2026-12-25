"""s2d04 №13 «Пресс-подъёмник»: поршень поднимает шары и давит их о потолок; раздавлен один — стало три; бак лопнет. Откуда: «Мухоловка» u6MChROLaZk, 13-я механика, 5:37–6:16 (раскадровка раз в 5 с); ход пресса — «Цветок», 1:58–2:28 (≈ 2,7 с).
С кадров снято: бак-шестиугольник (ширина 1,14 высоты, потолок и дно — треть ширины), поршень такой же ширины идёт со дна до потолка и обратно, шары падают, скатываются по стенкам на поршень; 1, 3, 15, 43, 129, 281, 521, 2 007 — бак лопается, поршень
остаётся стоять. Своё: белый бак, полосатая головка поршня, цвета по поколениям, раздавленный шар рассыпается под потолком на три зёрнышка, и они дождём падают, вырастая; звук пневматики и пробок."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_13", ref="scratchpad/scan/sb/u6MChROLaZk.mhtml")
YT, YB, HB, HM = 84.0, 996.0, 292.0, 452.0; YM = (YT + YB) / 2; PW = 282.0; RB = 15.0; G = 1900.0; SUB = 8; NMAX = 6000
LN = math.hypot(HM - HB, YM - YT); NX, NY = (YM - YT) / LN, (HM - HB) / LN          # нормаль верхней правой стенки (внутрь: −NX, +NY)


@njit(cache=True)
def walls(x, y, r, yh, bulge, hole):
    """Бак и поршень: сдвиг шара наружу из стенки и её вид (1 — бак, 2 — головка, 3 — потолок, 4 — бок поршня)."""
    px = py = 0.0; k = 0; b = 1.0 if x >= CX else -1.0; a = abs(x - CX)
    d = (HM - a) * NX - abs(y - YM) * NY + bulge - r                            # до наклонной стенки
    if d < 0: px += b * NX * d; py += (NY if y < YM else -NY) * -d; k = 1
    if y - YT < r: py += r - (y - YT); k = 3
    if YB - y < r and a > PW: py -= r - (YB - y); k = 1
    dx, dy = max(0.0, a - PW), max(0.0, yh - y)                                 # ближайшая точка поршня
    if dx > 0 or dy > 0:
        q = dx * dx + dy * dy
        if q < r * r: q = math.sqrt(q); px += b * dx / q * (r - q); py -= dy / q * (r - q); k = 2 if dy > dx else 4
    elif y - yh < 60 or PW - a > 40: py -= y - yh + r; k = 2
    else: px += b * (PW - a + r); k = 4
    return px, py, k


@njit(cache=True)
def step(P, V, R, on, st, n, h, yh, bulge, its, hits, nh, t, res):
    Q = P[:n].copy(); K = np.zeros(n, np.int64); N = np.zeros((n, 2)); ones = np.ones(n)
    for i in range(n):
        if on[i]: V[i, 1] += G * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
    I, J, rm = near(P, R, on, n)
    for it in range(its):
        push(P, R, I, J, .5 * rm, ones)
        for i in range(n):
            if not on[i]: continue
            x, y, k = walls(P[i, 0], P[i, 1], R[i], yh, bulge, 0)
            if k: z = math.hypot(x, y); g = min(1.0, 1.0 * RB / (z + 1e-9)); P[i, 0] += x * g; P[i, 1] += y * g; K[i] = k; N[i, 0], N[i, 1] = x / (z + 1e-9), y / (z + 1e-9)
    res[:n] = 0
    for m in range(len(I)):
        i, j = I[m], J[m]; o = R[i] + R[j] - math.hypot(P[i, 0] - P[j, 0], P[i, 1] - P[j, 1])
        if o > 0: res[i] += o; res[j] += o
    nh = settle(P, V, Q, K, N, on, st, n, h, .9994, .34, 8.0, 1e9, 1800.0, hits, nh, t, 120.0)
    for i in range(n):
        if K[i] == 2: V[i, 0] *= .90                                            # головка поршня резиновая — шары с неё не соскальзывают
    return nh


def stroke(u, T):
    """Ход поршня: пауза внизу, плавно вверх, миг под потолком, вниз. Доля пути 0…1."""
    w, up, hold, dn = .30 * T, .37 * T, .035 * T, .295 * T; u = u % T
    if u < w: return 0.0
    if u < w + up: k = (u - w) / up; return k * k * (3 - 2 * k)
    if u < w + up + hold: return 1.0
    k = (u - w - up - hold) / dn; return 1 - k * k * (3 - 2 * k)


def sim(seed=1, cap=26):
    r = np.random.default_rng(int(seed)); P, V, R = np.zeros((NMAX, 2)), np.zeros((NMAX, 2)), np.full(NMAX, RB); on = np.zeros(NMAX, bool); st = np.zeros(NMAX, np.int64); res = np.zeros(NMAX); tb = np.full(NMAX, -9.0); gen = np.zeros(NMAX, int); hits = np.zeros((600000, 6)); nh = 0; n = 1; P[0] = CX - 60, YT + 260; V[0] = 60, 500; on[0] = True
    TT = [2.5, 2.75, 2.75, 2.7, 2.65, 2.6, 2.6] + [2.55] * 8; A = np.r_[-.55, np.cumsum(TT) - .55]; rec = Rec(); crush = []; h = 1 / FPS / SUB; boom = None; fi = 0; area = (HB + HM) * (YB - YT); slope = (HM - HB) / (YM - YT); bul = 0.0; tops = []
    while fi < cap * FPS:
        t = fi / FPS
        for q in range(SUB):
            tq = t + q * h; k = int(np.searchsorted(A, tq, "right")) - 1; s = stroke(tq - A[k], TT[k]); yh = YB + (YT - YB) * s if boom is None else yh; g = yh - YT; age = tq - tb[:n]; f = .30 + .70 * np.clip((age - .10) / .34, 0, 1); zone = on[:n] & (P[:n, 1] < yh) & (P[:n, 1] - YT < g + 1) & (np.abs(P[:n, 0] - CX) < HB + slope * np.maximum(0, P[:n, 1] - YT) + 4); R[:n] = RB * f; R[:n] = np.where(zone, np.minimum(R[:n], max(.20 * RB, .46 * g)), R[:n]) if g < 2.2 * RB else R[:n]
            nh = step(P, V, R, on, st, n, h, yh, bul, 8 if n < 400 else 7, hits, nh, tq, res)
            if boom is None and s > .25 and (tq - A[k]) / TT[k] < .72:           # потолок близко: тесно — лопаются те, кого сжало сильнее
                room = g * (2 * HB + slope * g) * .845; z = np.where(zone & (age > .5))[0]; full = math.pi * RB * RB * len(z); one = g < 1.55 * RB
                while len(z) and (full > room or one) and n + 3 < NMAX:
                    i = z[np.argmax(res[z] + 3 * r.random(len(z)))]; z = z[z != i]; full -= math.pi * RB * RB; on[i] = False; crush.append((tq, P[i, 0], P[i, 1], i, gen[i]))
                    for w in range(3): a = r.uniform(0, 6.283); P[n] = P[i] + 3.0 * np.array([math.cos(a), .4 * math.sin(a)]); V[n] = r.normal(0, 260), r.uniform(-40, 60); on[n] = True; tb[n] = tq; gen[n] = gen[i] + 1; st[n] = 0; n += 1
        m = int(on[:n].sum()); fill = math.pi * float((R[:n][on[:n]] ** 2).sum()) / (area - 2 * PW * (YB - yh)); bul += (np.clip((fill - .60) / .30, 0, 1) * 16 - bul) * .12
        if boom is None and m > 700 and fill > .93: boom = t; break
        rec.shot(P[:n], R[:n], on[:n], cnt=m, yh=yh, bul=bul, fill=fill); fi += 1
        if s > .999: tops.append((round(t, 2), m))
    if boom:                                                                    # бак лопнул: стенки разлетелись, шары свободны
        i = np.where(on[:n])[0]; p, v = P[i].copy(), V[i].copy(); e = p - (CX, YM); v = v * .3 + e / 300 * 760 + r.normal(0, 150, v.shape); v[:, 1] -= 330
        for q in range(int(1.15 * FPS)):
            v[:, 1] += 2300 / FPS; p = p + v / FPS; P[i] = p; rec.shot(P[:n], R[:n], on[:n], cnt=len(i), yh=yh, bul=bul, fill=fill)
    rec.save(13, crush=np.array(crush), gen=gen[:n], hits=hits[:nh], boom=boom or -1.0, A=A, TT=np.array(TT)); u = sorted({a[1]: a for a in tops}.values()); print("под потолком:", u[:14], "лопнул на", boom and round(boom, 2), "раздавлено", len(crush), "ударов", nh)


HUE = (.135, .055, .97, .90, .82, .73, .64, .56, .50)


@njit(cache=True)
def tube(dst, x0, x1, y0, y1, c, k0):
    """Цилиндр: тень по краям, блик у левого края."""
    for y in range(max(0, int(y0)), min(dst.shape[0], int(math.ceil(y1)))):
        ay = cl(y + 1 - y0) * cl(y1 - y)
        for x in range(int(x0), int(x1) + 1):
            u = (x + .5 - x0) / (x1 - x0)
            if 0 <= u <= 1: s = k0 * (.34 + .66 * math.sin(math.pi * (.06 + .88 * u)) ** .8); w = .42 * math.exp(-((u - .27) / .07) ** 2); mixp(dst, y, x, c[0] * s + (255 - c[0] * s) * w, c[1] * s + (255 - c[1] * s) * w, c[2] * s + (255 - c[2] * s) * w, ay)


@njit(cache=True)
def hazard(dst, x0, x1, y0, y1, sh):
    """Полосатая плита: жёлтое и чёрное наискосок."""
    for y in range(max(0, int(y0)), min(dst.shape[0], int(math.ceil(y1)))):
        ay = cl(y + 1 - y0) * cl(y1 - y); sd = 1.0 - .28 * (y - y0) / (y1 - y0)
        for x in range(int(x0), int(x1) + 1):
            q = ((x + y + sh) / 44.0) % 1.0; d = min(q, abs(q - .5), 1 - q) * 44 * .707; a = cl(d + .5) if q < .5 else cl(.5 - d); a = a if d > .5 else .5; mixp(dst, y, x, (255 * a + 24 * (1 - a)) * sd, (204 * a + 24 * (1 - a)) * sd, (44 * a + 30 * (1 - a)) * sd, ay * cl(x + 1 - x0) * cl(x1 - x))


def tank(b, w=0.0):
    """Контур бака с выпуклыми стенками."""
    q = np.array([(HB, YT), (HM, YM), (HB, YB), (-HB, YB), (-HM, YM), (-HB, YT)]); L = []
    for k in range(6):
        a, c = q[k], q[(k + 1) % 6]; u = np.linspace(0, 1, 13)[:-1]; e = c - a; nn = np.array([e[1], -e[0]]) / np.hypot(*e); nn = -nn if nn @ ((a + c) / 2 - (0, YM)) < 0 else nn; flat = k in (2, 5); bow = 0 if flat else b * 1.5; L.append(a + u[:, None] * e + nn * (w + (0 if flat else 0) + bow * np.sin(np.pi * u)[:, None]))
    return np.concatenate(L) + (CX, 0)


class Scene(Fast):
    NO = 13; LABEL = "BALLS"; ROWS = [[("EVERY CRUSHED", WHITE)], [("BALL BECOMES", WHITE), ("3.", RED)], [("WILL THE", WHITE)], [("TANK", WHITE), ("BURST?", RED)]]

    def setup(s):
        r = np.random.default_rng(13); g = s.z["gen"].astype(int); s.col = hue_rgb((np.array(HUE)[g % len(HUE)] + r.normal(0, .016, len(g))) % 1).astype(np.float32); s.c = s.z["crush"]; s.boom = float(s.z["boom"]) if s.z["boom"] > 0 else 1e9; s.last(s.boom + .06, "BOOM!")

    def draw(s, f, i, t):
        z = s.z; b, yh = float(z["bul"][i]), float(z["yh"][i]); yh += s.gone * (YB + 70 - yh); top = YT - 260 * s.gone; e = s.c[(s.c[:, 0] <= t) & (s.c[:, 0] > t - .14)]; sh = min(5.0, .5 * len(e)) * math.sin(t * 190); burst = t > s.boom; hot = np.clip((z["fill"][i] - .70) / .3, 0, 1); col = tuple(np.array(WHITE) * (1 - .55 * hot * (.5 + .5 * math.sin(t * 34))) + np.array([255, 60, 60]) * .55 * hot * (.5 + .5 * math.sin(t * 34)))
        if not burst: o, q = tank(b, 9.0), tank(b, 0.0); shape(f, np.r_[o, q], col, ends=[len(o), len(o) + len(q)])
        tube(f, CX - PW + 12, CX + PW - 12, yh + 20, YB + 9, np.array([150., 166, 204]), 1.0)
        for k in (.30, .62): y = yh + 20 + (YB - yh) * k; (tube(f, CX - PW + 6, CX + PW - 6, y, y + 9, np.array([96., 110, 150]), 1.0) if y + 9 < YB else None)
        p, r, j = s.at(i); splat(f, p[:, 0], p[:, 1], r, s.col[j]); hazard(f, CX - PW, CX + PW, yh, yh + 26, 0); hazard(f, CX - HB - 26, CX + HB + 26, top - 34 + sh, top + sh * .3, 22)
        if len(e): u = (t - e[:, 0]) / .14; disc(f, e[:, 1], e[:, 2], 7 + 24 * u, 7 + 24 * u + 4 * (1 - u) + .5, np.full((len(e), 3), 255.), .9 * (1 - u))
        if burst: u = t - s.boom; pieces(f, u, tank(b, 4.5)); f += 70 * math.exp(-u / .06)


def pieces(f, u, L, w=9.0, seed=4):
    """Стенки бака кусками."""
    q = np.random.default_rng(seed); n = len(L)
    for k in range(0, n, 2):
        a, c = L[k], L[(k + 2) % n]; m = (a + c) / 2; d = (m - (CX, YM)) / np.hypot(*(m - (CX, YM))); v = q.uniform(420, 1150); m = m + d * v * u + (0, -q.uniform(60, 420) * u + 1100 * u * u); g = math.atan2(*(c - a)[::-1]) + q.uniform(-8, 8) * u; h = np.hypot(*(c - a)) / 2 - 2; x, y = np.array([math.cos(g), math.sin(g)]), np.array([-math.sin(g), math.cos(g)]); shape(f, [m - x * h - y * w / 2, m + x * h - y * w / 2, m + x * h + y * w / 2, m - x * h + y * w / 2], WHITE)


if __name__ == "__main__": main(SPEC, sim, Scene, ((338.6, 1.0), (343.6, 2.6), (353.6, 7.8), (358.5, 11.2), (368.5, 17.0), (373.5, 20.6)), __file__, 493)
