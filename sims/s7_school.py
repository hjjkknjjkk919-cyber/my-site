"""s2d07 №10 «3 000 рыбок против одной акулы»: стая расступается, акула хватает по одной. Откуда: Neon Clash VExo1T82HAM, 0:42–0:59 (стая уходит от акулы, счёт живых и съеденных).
Своё: рыбки собираются в акулу в три раза больше и сами кидаются на охотницу; цвет рыбки — куда она плывёт, поэтому по стае бегут волны.
python3 s7_school.py sim [зерно] | sheet [сек…] | ref <кадры> | render"""
import math, sys
import numpy as np
from numba import njit, prange
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, dot, rings, burst, line, shape, cl, mixp

SPEC = dict(tag="s7_school", ref="Neon Clash VExo1T82HAM, 3 000 рыб против акулы, 0:42–0:59")
N = 3000; X0, X1, Y0, Y1 = 742.0, 1920.0, -10.0, 1090.0; CX, CY = 1330.0, 540.0
FORM, READY, CHASE, SNAP, FREE, END = 9.8, 12.8, 13.3, 14.95, 16.0, 19.3; BIG, SL = 800.0, 262.0       # сбор большой акулы, готова, бросок, щелчок зубов, снова стая, конец; длина большой и охотницы

# ---------------- акула: контур в долях длины, нос в 0, хвост в 1, спина вверх (y < 0) ----------------
TOP = np.array([(0, .012), (.03, -.030), (.09, -.066), (.18, -.098), (.30, -.118), (.42, -.116), (.55, -.092), (.68, -.060), (.80, -.034), (.88, -.024)]); BOT = np.array([(0, .012), (.04, .036), (.10, .058), (.20, .082), (.32, .094), (.45, .088), (.58, .066), (.70, .042), (.80, .026), (.88, .020)])
FIN = np.array([(.33, -.112), (.40, -.170), (.47, -.215), (.485, -.205), (.480, -.150), (.505, -.098)]); PEC = np.array([(.27, .070), (.33, .130), (.41, .190), (.425, .180), (.40, .120), (.385, .075)]); TAIL = np.array([(.865, -.022), (.93, -.105), (1.0, -.185), (1.005, -.170), (.965, -.040), (.955, .0), (.965, .030), (1.0, .118), (.99, .128), (.93, .065), (.865, .020)]); ANAL = np.array([(.66, .048), (.70, .080), (.735, .086), (.735, .036)]); SEC = np.array([(.69, -.056), (.725, -.088), (.75, -.090), (.745, -.046)])
HINGE = np.array([.155, .034]); LIP = .017                                       # угол рта и высота губы


def soft(P, k=12, closed=False):
    P = np.asarray(P, float); Q = np.r_[P[-1:], P, P[:2]] if closed else np.r_[2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]; o = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]): t = np.linspace(0, 1, k, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + ([] if closed else [P[-1:]]))


TOP_, BOT_ = soft(TOP), soft(BOT); PARTS = [soft(q, 8, True) for q in (FIN, PEC, TAIL, ANAL, SEC)]


def inside(P, Q):
    """Точки P внутри многоугольника Q."""
    x, y = P[:, 0], P[:, 1]; o = np.zeros(len(P), bool)
    for (ax, ay), (bx, by) in zip(Q, np.r_[Q[1:], Q[:1]]):
        c = (ay > y) != (by > y); o ^= c & (x < (bx - ax) * (y - ay) / np.where(by == ay, 1e-9, by - ay) + ax)
    return o


def flock_shape(n, L):
    """Ровно n мест внутри силуэта акулы длиной L: сетка со сдвигом рядов, шаг подобран под число. → места в долях длины, вид (0 тело, 1 брюхо, 2 зуб, 3 вокруг глаза)."""
    body = np.r_[TOP_, BOT_[::-1]]
    def grid(h):
        yy = np.arange(-.23, .21, h * .87); P = np.array([(x + (h / 2 if k % 2 else 0), y) for k, y in enumerate(yy) for x in np.arange(-.01, 1.02, h)]); m = inside(P, body)
        for q in PARTS: m |= inside(P, q)
        gap = (P[:, 0] < HINGE[0]) & (np.abs(P[:, 1] - (LIP + (HINGE[1] - LIP) * P[:, 0] / HINGE[0])) < .0045); eye = np.hypot(P[:, 0] - .105, P[:, 1] + .026) < .0275; return P[m & ~gap & ~eye]
    lip = lambda u: LIP + (HINGE[1] - LIP) * u / HINGE[0]; Z = np.array([(u + dx * w, lip(u) + sg * (.004 + .0085 * r), sg) for e in range(8) for sg in (1, -1) for u in [.014 + .0165 * e + (.008 if sg < 0 else 0)] for r, w in ((0, 1), (1, .6), (2, .25), (3, 0)) for dx in ((-.0055, 0, .0055) if r < 2 else (-.004, .004) if r == 2 else (0,))]); q = np.arange(13) * 2 * np.pi / 13; E = np.c_[.105 + .0185 * np.cos(q), -.026 + .0185 * np.sin(q)]; n -= len(Z) + len(E)
    a, b = .002, .03
    for _ in range(40):
        c = (a + b) / 2
        if len(grid(c)) > n: a = c
        else: b = c
    P = grid(a); rg = np.random.default_rng(3); P = P[np.sort(rg.permutation(len(P))[:n])]; kind = np.where(P[:, 1] > np.interp(P[:, 0], BOT_[:, 0], BOT_[:, 1]) * .42, 1, 0); return np.r_[P, Z[:, :2], E], np.r_[kind, np.where(Z[:, 2] > 0, 2, 4), np.full(len(E), 3)], np.r_[np.zeros(len(P)), np.where(Z[:, 2] > 0, np.pi / 2, -np.pi / 2), np.pi / 2 - q]


@njit(cache=True)
def swim(P, V, on, sh, sv, mouth, h, rad, push, seed_, ax, ay, flee):
    """Один шаг стаи: держаться рядом, плыть как соседи, не толкаться, прочь от акулы (sh, скорость sv)."""
    n = len(P); C = 44.0; nx, ny = int((X1 - X0) / C) + 5, int((Y1 - Y0) / C) + 5; head = np.full(nx * ny, -1, np.int64); nxt = np.full(n, -1, np.int64); A = np.zeros((n, 2)); cell = np.zeros(n, np.int64)
    for i in range(n):
        if not on[i]: continue
        cx = min(nx - 1, max(0, int((P[i, 0] - X0) / C) + 2)); cy = min(ny - 1, max(0, int((P[i, 1] - Y0) / C) + 2)); cell[i] = cy * nx + cx; nxt[i] = head[cell[i]]; head[cell[i]] = i
    for i in range(n):
        if not on[i]: continue
        x, y = P[i]; cx, cy = cell[i] % nx, cell[i] // nx; m = 0; mx = my = vx = vy = sx = sy = 0.0
        for b in range(max(0, cy - 1), min(ny, cy + 2)):
            for a in range(max(0, cx - 1), min(nx, cx + 2)):
                j = head[b * nx + a]
                while j >= 0:
                    if j != i:
                        dx, dy = P[j, 0] - x, P[j, 1] - y; d = dx * dx + dy * dy
                        if d < C * C:
                            m += 1; mx += dx; my += dy; vx += V[j, 0]; vy += V[j, 1]
                            if d < 17.0 * 17.0: q = 1 - math.sqrt(d) / 17.0; d = math.sqrt(d) + .1; sx -= dx / d * q; sy -= dy / d * q
                    j = nxt[j]
        fx = fy = 0.0
        if m: fx += 5.5 * (vx / m - V[i, 0]) + 2.6 * mx / m; fy += 5.5 * (vy / m - V[i, 1]) + 2.6 * my / m
        fx += 1500 * sx; fy += 1500 * sy; dx, dy = ax - x, ay - y; d = math.hypot(dx, dy) + 1; e = min(1.0, max(0.0, (d - 170) / 260)); fx += 520 * e * dx / d - 210 * dy / d; fy += 520 * e * dy / d + 210 * dx / d          # вся стая ходит кругом вокруг середины
        sp = 205.0
        if flee:
            dx, dy = x - sh[0], y - sh[1]; d = math.hypot(dx, dy) + 1; f = max(0.0, 1 - d / rad)
            if f > 0:
                s = math.hypot(sv[0], sv[1]) + 1; ux, uy = sv[0] / s, sv[1] / s; side = 1.0 if ux * dy - uy * dx > 0 else -1.0; k = push * f * (.35 + .65 * f); fx += k * (dx / d * .55 - uy * side * .85); fy += k * (dy / d * .55 + ux * side * .85); sp += 430 * f
        for w, o, sg in ((x - X0 - 40, 0, 1.0), (X1 - 30 - x, 0, -1.0), (y - Y0 - 40, 1, 1.0), (Y1 - 40 - y, 1, -1.0)):
            if w < 60:
                if o == 0: fx += sg * (60 - w) * 26
                else: fy += sg * (60 - w) * 26
        A[i, 0] = fx + (np.random.random() - .5) * 700; A[i, 1] = fy + (np.random.random() - .5) * 700; q = math.hypot(V[i, 0], V[i, 1]) + 1e-6; k = (sp / q - 1) * 5.0; A[i, 0] += V[i, 0] * k; A[i, 1] += V[i, 1] * k
    ate = 0
    for i in range(n):
        if not on[i]: continue
        a = math.hypot(A[i, 0], A[i, 1]); q = min(1.0, 5200 / (a + 1e-9)); V[i, 0] += A[i, 0] * q * h; V[i, 1] += A[i, 1] * q * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        if flee and (P[i, 0] - mouth[0]) ** 2 + (P[i, 1] - mouth[1]) ** 2 < mouth[2] ** 2: on[i] = False; ate += 1
    return ate


def pose(p, ang, L, bend, jaw, side):
    """Точки акулы (доли длины) → экран: p — середина головы у глаз, ang — куда плывёт, bend — волна по телу, jaw — раскрытие рта, side = ±1, чтобы спина была сверху."""
    c, s = math.cos(ang), math.sin(ang)
    def go(Q, low=False):
        Q = np.array(Q, float)
        if low: d = Q - HINGE; a = -jaw; Q = HINGE + np.c_[d[:, 0] * math.cos(a) - d[:, 1] * math.sin(a), d[:, 0] * math.sin(a) + d[:, 1] * math.cos(a)]
        x = (.12 - Q[:, 0]) * L; y = Q[:, 1] * L * side; u = np.clip((Q[:, 0] - .22) / .78, 0, None); y = y + L * .085 * u ** 1.5 * np.sin(bend - 2.6 * u); return np.c_[p[0] + x * c - y * s, p[1] + x * s + y * c]
    return go


def sim(seed=9.0, rad=130.0, push=4500.0, dash=440.0, quick=0.0):
    rg = np.random.default_rng(int(seed)); n = int((FORM if quick else END) * FPS); th = rg.uniform(0, 2 * np.pi, N); r = 330 * np.sqrt(rg.uniform(.10, 1, N)); P = np.c_[CX + 40 + 1.15 * r * np.cos(th), CY + r * np.sin(th)]; V = 200 * np.c_[-np.sin(th), np.cos(th)]; on = np.ones(N, bool); L = SL
    np.random.seed(int(seed)); _seed(int(seed)); s = np.array([800.0, 700.0]); v = np.array([300.0, -60.0]); jaw = .0; O = np.zeros((n, N, 2), np.float32); U = np.zeros((n, N, 2), np.float32); A = np.zeros((n, N), bool); K = np.zeros((n, 6)); G = np.zeros((n, 4)); eat = []; goal = None; tgt = None; g = np.array([CX, CY]); big = 0.0; rec = Rec(); phase = 0.0; hold = 0.0
    for f in range(n):
        t = f / FPS; O[f] = P; U[f] = V; A[f] = on; ang = math.atan2(v[1], v[0]); K[f] = (*s, ang, jaw, phase, np.hypot(*v)); G[f] = (*g, big, 0.0)
        for q in range(4):
            h = 1 / (FPS * 4); tt = t + q * h
            if tt < FORM:                                                        # охотится: плывёт туда, где впереди гуще всего
                if goal is None or tt > hold:
                    a = math.atan2(v[1], v[0]); I = np.flatnonzero(on); D = P[I] - s; d = np.hypot(*D.T); w = np.exp(-((d - 230) / 170) ** 2) * (1.15 + np.cos(np.arctan2(D[:, 1], D[:, 0]) - a)) ; goal = (P[I] * w[:, None]).sum(0) / w.sum(); hold = tt + .16
                d = goal - s; want = d / (np.hypot(*d) + 1e-6); sp = 300 + dash * max(0.0, math.sin(2 * math.pi * tt / 1.7 - .5)) ** .7
                for lo, hi, ax in ((X0 + 150, X1 - 130, 0), (110, H - 110, 1)):
                    if s[ax] < lo: want[ax] += (lo - s[ax]) / 60
                    if s[ax] > hi: want[ax] -= (s[ax] - hi) / 60
                turn = 4.2
            elif tt < CHASE: e = np.array([1690.0, 628.0]) - s; want = e / (np.hypot(*e) + 1e-6); sp = min(300, 50 + 1.6 * np.hypot(*e)); turn = 2.6      # стая ушла: акула осматривается справа
            else: want = np.array([1.0, -.10]); sp = 60 + 760 * min(1.0, (tt - CHASE - .75) / .7) if tt > CHASE + .75 else 30.0; turn = 9.0
            a = math.atan2(v[1], v[0]); b = math.atan2(want[1], want[0]); e = (b - a + math.pi) % (2 * math.pi) - math.pi; a += max(-turn * h, min(turn * h, e)); c = np.hypot(*v); c += (sp - c) * min(1.0, 4 * h); v = c * np.array([math.cos(a), math.sin(a)]); s = s + v * h; phase += h * (5 + c / 42)
            m = s + np.array([math.cos(a), math.sin(a)]) * L * .085; I = on & (np.hypot(*(P - m - np.array([math.cos(a), math.sin(a)]) * 34).T) < 62); near = I.sum(); jaw += ((.62 if near and tt < FORM else .0) - jaw) * min(1.0, 14 * h)
            if tt < FORM: k = swim(P, V, on, s, v, np.array([m[0], m[1], 24.0]), h, rad, push, 0, CX + 40, CY, True); k and eat.append((tt, k, *m))
            elif tt > FREE: swim(P, V, on, s, v, np.array([0, 0, 0.0]), h, rad, push, 0, CX, CY, False); g = np.array([gx, gy])                       # победа: снова живая стая
            else:
                if tgt is None:                                                   # каждой рыбке своё место в большой акуле: столбик к столбику, чтобы пути не путались
                    I = np.flatnonzero(on); Q, kind, rot = flock_shape(len(I), 1.0); ro = np.zeros(N); big = BIG; at = pose((0, 0), 0.0, 1.0, 0.0, 0.0, 1); X = at(Q); a_ = np.argsort(X[:, 0]); b_ = np.argsort(P[I, 0]); c_ = max(1, int(math.sqrt(len(I)) * 1.4)); tgt = np.zeros(N, int); kd = np.zeros(N, int); slot = np.full((N, 2), .5)
                    for k in range(0, len(I), c_): u, w = a_[k:k + c_], b_[k:k + c_]; u, w = u[np.argsort(X[u, 1])], w[np.argsort(P[I[w], 1])]; slot[I[w]] = Q[u]; kd[I[w]] = kind[u]; ro[I[w]] = rot[u]
                e = min(1.0, (tt - FORM) / (READY - FORM)); gx = 1478.0 + 10 * math.sin(1.3 * (tt - FORM)); gy = CY + 14 * math.sin(1.7 * (tt - FORM)); ja = .10 + .05 * math.sin(3 * tt)
                if tt > CHASE: z = min(1.0, (tt - CHASE) / (SNAP - CHASE)); ja = .15 + .62 * min(1.0, (tt - CHASE) / .7) if tt < SNAP - .10 else max(.0, .77 * (1 - (tt - SNAP + .10) / .12)); gx += 230 * z * z * (3 - 2 * z); gy += 14 * z
                g = np.array([gx, gy]); T = pose(g, 0.0, big, 2 * math.pi * .85 * (tt - FORM), 0.0, 1)(slot); lowjaw = ((slot[:, 0] < HINGE[0]) & (slot[:, 1] > LIP + (HINGE[1] - LIP) * slot[:, 0] / HINGE[0]) & (kd != 2)) | (kd == 4); T[lowjaw] = pose(g, 0.0, big, 2 * math.pi * .85 * (tt - FORM), ja, 1)(slot[lowjaw], True); up = (slot[:, 0] < HINGE[0]) & ~lowjaw; T[up] = pose(g, 0.0, big, 2 * math.pi * .85 * (tt - FORM), -ja * .45, 1)(slot[up], True)
                k = 26 + 210 * e ** 2; c = 2 * math.sqrt(k) * .92; F = k * (T - P) - c * V + (0 if e < .02 else 0); w = np.hypot(*F.T); lim = 3800 + 26000 * e ** 2; F *= np.minimum(1, lim / (w + 1e-9))[:, None]; V[on] += F[on] * h; w = np.hypot(*V.T); V *= np.minimum(1, (620 + 900 * e) / (w + 1e-9))[:, None]; P[on] += V[on] * h
        rec.shot(cnt=int(on.sum()))
    eat = np.array(eat)
    if quick: print(int(seed), rad, push, dash, "съедено", int(N - on.sum()), np.histogram(eat[:, 0], np.arange(0, FORM + 1), weights=eat[:, 1])[0].astype(int).tolist()); return
    print("съедено", int(N - on.sum()), "осталось", int(on.sum()), "укусов по секундам", np.histogram(eat[:, 0], np.arange(0, FORM + 1), weights=eat[:, 1])[0].astype(int).tolist()); rec.save(10, X=O, U=U, on=A, K=K, G=G, eat=eat, kind=kd, rot=ro)


@njit(cache=True)
def _seed(k): np.random.seed(k)


@njit(cache=True, parallel=False)
def fishes(dst, P, D, S, C, on, wag):
    """Рыбки: тело-капля с хвостом, повёрнуты по ходу; край гладкий."""
    for i in range(len(P)):
        if not on[i]: continue
        x, y, c, s, L = P[i, 0], P[i, 1], D[i, 0], D[i, 1], S[i]; m = L * .62 + 2
        for v in range(max(0, int(y - m)), min(dst.shape[0], int(y + m) + 1)):
            for u in range(max(0, int(x - m)), min(dst.shape[1], int(x + m) + 1)):
                dx, dy = u + .5 - x, v + .5 - y; a = (dx * c + dy * s) / L; b = (-dx * s + dy * c) / L; b -= .10 * math.sin(wag[i]) * max(0.0, -a - .05) * 2
                if a > .5 or a < -.56: continue
                w = .165 * math.sqrt(max(0.0, 1 - ((a - .12) / .38) ** 2)) if a > -.26 else 0.0
                if a < -.20: w = max(w, .035 + .42 * (-.20 - a) if a > -.52 else 0.0)
                e = cl((w - abs(b)) * L + .5)
                if e > 0: k = .74 + .5 * max(0.0, -b / .165) if b < 0 else .74 - .22 * b / .165; mixp(dst, v, u, min(255.0, C[i, 0] * k + 26 * (k > .9)), min(255.0, C[i, 1] * k + 26 * (k > .9)), min(255.0, C[i, 2] * k + 26 * (k > .9)), e)


class Scene(Fast):
    NO = 10; ROWS = [[("3,000 FISH", WHITE)], [("VS 1 SHARK.", WHITE)], [("WHO WINS?", RED)]]; LABEL = "FISH LEFT"; SIZE = 88; EVERY = 4

    def setup(s):
        z = s.z; s.X, s.U, s.on, s.K, s.G, s.eat, s.kind, s.rot = (z[k] for k in ("X", "U", "on", "K", "G", "eat", "kind", "rot")); rg = np.random.default_rng(4); s.len = rg.uniform(19, 25, N); s.ph = rg.uniform(0, 6.28, N); s.sh = rg.uniform(.86, 1.12, N); s.last(SNAP, "THE FISH WIN!"); s.key = np.array([(255, 176, 40), (255, 112, 60), (246, 66, 120), (188, 74, 220), (84, 110, 255), (40, 178, 255), (60, 230, 200), (180, 232, 90), (255, 176, 40)], float)
        c = np.cos(s.K[:, 2]); q = np.ones(len(c)); k = 1.0
        for j in range(len(c)):                                                  # спина всегда сверху: переворот с запасом, чтобы не дрожал
            if c[j] * k < -.28: k = -k
            q[j] = k
        s.side = np.convolve(np.pad(q, 6, mode="edge"), np.hanning(15)[1:-1] / np.hanning(15)[1:-1].sum(), "valid")

    def draw(s, f, i, t):
        k = i; U = s.U[max(0, i - 2):i + 3].astype(float).mean(0); a = np.arctan2(U[:, 1], U[:, 0]); form = float(np.clip((t - FORM - .7) / 1.7, 0, 1) * np.clip(1 - (t - FREE) / .8, 0, 1)); on = s.on[i]
        if t > FORM: a = np.arctan2(np.sin(a) * (1 - form), np.cos(a) * (1 - form) + 1.25 * form + 1e-6)
        u = (a / (2 * math.pi) + .30) % 1.0 * 8; j = np.minimum(u.astype(int), 7); C = s.key[j] + (s.key[j + 1] - s.key[j]) * (u - j)[:, None]
        if form > 0: T = np.array([(64, 132, 214), (196, 224, 244), (255, 255, 255), (255, 214, 60), (255, 255, 255)], float)[s.kind]; C = C + (T - C) * form; a = a + s.rot * form
        C = C * s.sh[:, None]; sp = np.hypot(*U.T); fishes(f, s.X[i].astype(float), np.c_[np.cos(a), np.sin(a)], s.len * (1 - .06 * form), np.minimum(C, 255), on, s.ph + 2 * math.pi * 6.0 * t)
        s.shark(f, i, t)
        for q in s.eat:
            e = t - q[0]
            if 0 <= e < .30: burst(f, q[2], q[3], e, int(q[0] * 997) % 9973, 5 + int(q[1]), 260, [(255, 214, 90), (255, 130, 90), (255, 255, 255)], .30, 3.4, 300)
        u = t - SNAP
        if 0 <= u < .5: x, y = s.G[i][:2]; rings(f, x + 120, y + 26, u, 170, WHITE, .42, 8)

    def shark(s, f, i, t):
        """Охотница: наш рисунок тушью — тёмная спина, светлое брюхо, жабры, зубы; тело идёт волной."""
        x, y, ang, jaw, ph, v = s.K[i]; L = SL; side = float(s.side[i]); go = pose((x, y), ang, L, ph, jaw, side); ink, back_, skin, pale = (10, 14, 24), (58, 78, 108), (112, 138, 170), (226, 236, 244)
        if x > W + 330: return
        line_ = np.array([(u, LIP + (HINGE[1] - LIP) * u / HINGE[0]) for u in np.linspace(0, HINGE[0], 8)]); upper = np.r_[TOP_, BOT_[BOT_[:, 0] >= HINGE[0]][::-1], line_[::-1]]; low = np.r_[line_, BOT_[BOT_[:, 0] < HINGE[0]][::-1]]
        U_ = go(upper); J = go(low, True)
        if jaw > .06: shape(f, np.r_[go(line_), go(line_, True)[::-1]], (96, 10, 24), (150, 20, 34))
        for p in (PARTS[1],): Q = go(p); shape(f, Q, back_); line(f, np.r_[Q, Q[:1]], 4, ink)
        for p in (PARTS[0], PARTS[2], PARTS[3], PARTS[4]): Q = go(p); shape(f, Q, back_); line(f, np.r_[Q, Q[:1]], 4, ink)
        shape(f, U_, skin); shape(f, J, pale); mid = np.c_[TOP_[:, 0], np.interp(TOP_[:, 0], [0, .1, .3, .6, .88], [.006, -.022, -.034, -.022, -.008])]; shape(f, go(np.r_[TOP_, mid[::-1]]), back_); b0 = BOT_[BOT_[:, 0] >= HINGE[0]]; w0 = np.c_[b0[:, 0], np.interp(b0[:, 0], [HINGE[0], .3, .6, .88], [.034, .040, .026, .012])]; shape(f, go(np.r_[b0, w0[::-1]]), pale)
        line(f, np.r_[U_, U_[:1]], 5, ink); line(f, np.r_[J, J[:1]], 5, ink)
        for e in range(4): g = .205 + .018 * e; line(f, go([(g, -.030), (g + .010, .002), (g + .004, .034)]), 3.2, ink)
        for up_, S_ in ((True, line_), (False, line_)):                           # зубы — ножи
            for e in range(9):
                u = .012 + e * .0155; a = u + .0065; yl = LIP + (HINGE[1] - LIP) * u / HINGE[0]; h = (.024 if e % 2 else .017) * (1 if up_ else -1); T = [(u - .0062, yl), (u + .0062, yl), (u + .001, yl + h)]
                if jaw > .06: shape(f, go(T, not up_), (250, 250, 252))
        ex, ey = go([(.105, -.026)])[0]; dot(f, ex, ey, 8.5, ink); dot(f, ex, ey, 5.6, (255, 255, 255)); d = 1.6 if t < CHASE else 0; dot(f, ex + d * math.cos(ang), ey, 3.0 if t < CHASE else 1.9, (0, 0, 0)); a, b = go([(.080, -.052), (.130, -.040)]); t < CHASE and line(f, [a, b], 5, ink)


PAIRS = [(0, .3), (0, 4.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
