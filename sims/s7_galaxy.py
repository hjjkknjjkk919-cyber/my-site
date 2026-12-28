"""s2d07 №28 «Две галактики»: 100 000 звёзд притягивают друг друга (настоящая задача N тел: сетка масс и преобразование Фурье), две спирали сталкиваются трижды и сливаются в одну. Откуда: тема Satisfying Physics dcLT3myk7UY, «2 Galaxies», 5:43 (кадров самой сцены нет: смотрели только название главы).
Своё: вопрос с неожиданным ответом (сколько звёзд столкнулось — ни одной), цвет звезды — из какой она галактики, вспышки новых звёзд там, где сжимается газ.
python3 s7_galaxy.py sim | sheet [сек…] | render"""
import math, sys
import cv2
import numpy as np
import scipy.fft as fft
from numba import njit, prange
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, OUT, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, dot, shine, io, cl

SPEC = dict(tag="s7_galaxy", idea="две галактики сталкиваются: задача N тел на сетке, тема Satisfying Physics dcLT3myk7UY 5:43")
END = 22.6; SLOW = .44; G = 1.0; CELL = 5.0; NG = 512; X0, Y0 = 1330 - NG * CELL / 2, 540 - NG * CELL / 2; EPS = 9.0      # сетка 2 560 × 2 560 px вокруг середины поля, сглаживание тяжести
BETA = 60.0; NA, NB = 113636, 68182; MA = 1.35e7; MB = MA * NB / NA                              # частиц (вместе с тёмной материей) и масса, px³/с²


def disk(n, M, rd, rg):
    """Галактика в равновесии: 45 % — тёмный шар, 12 % — ядро, 43 % — тонкий диск, который крутится."""
    nh, nb = int(.45 * n), int(.12 * n); nd = n - nh - nb
    def plummer(k, a, rmax): u = rg.uniform(0, 1, k); r = a / np.sqrt(np.clip(u, 1e-6, 1) ** (-2 / 3) - 1 + 1e-9); r = np.where(r > rmax, rmax * np.sqrt(rg.uniform(0, 1, k)), r); f = rg.uniform(0, 2 * np.pi, k); return np.c_[r * np.cos(f), r * np.sin(f)] * np.sqrt(rg.uniform(.35, 1, (k, 1)))
    r = rd * np.array([]); u = rg.uniform(0, 1, nd); g = np.linspace(0, 5.2, 600); c = 1 - (1 + g) * np.exp(-g); r = rd * np.interp(u * c[-1], c, g); f = rg.uniform(0, 2 * np.pi, nd); D = np.c_[r * np.cos(f), r * np.sin(f)]
    P = np.vstack([plummer(nh, 2.3 * rd, 6.5 * rd), plummer(nb, .30 * rd, 2 * rd), D]); kind = np.r_[np.zeros(nh, np.int8), np.ones(nb, np.int8), np.full(nd, 2, np.int8)]; return P, kind


@njit(cache=True)
def deposit(P, m, x0, y0, n, cell):
    g = np.zeros((n, n), np.float32)
    for i in range(len(P)):
        a, b = (P[i, 0] - x0) / cell - .5, (P[i, 1] - y0) / cell - .5; j, k = int(math.floor(a)), int(math.floor(b))
        if j < 0 or k < 0 or j >= n - 1 or k >= n - 1: continue
        u, v = a - j, b - k; g[k, j] += m[i] * (1 - u) * (1 - v); g[k, j + 1] += m[i] * u * (1 - v); g[k + 1, j] += m[i] * (1 - u) * v; g[k + 1, j + 1] += m[i] * u * v
    return g


@njit(cache=True, parallel=True)
def gather(P, ax, ay, x0, y0, cell, A):
    n = ax.shape[0]
    for i in prange(len(P)):
        a, b = (P[i, 0] - x0) / cell - .5, (P[i, 1] - y0) / cell - .5; j, k = int(math.floor(a)), int(math.floor(b))
        if j < 0 or k < 0 or j >= n - 1 or k >= n - 1:
            A[i, 0], A[i, 1] = 0.0, 0.0; continue
        u, v = a - j, b - k; w0, w1, w2, w3 = (1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v
        A[i, 0] = ax[k, j] * w0 + ax[k, j + 1] * w1 + ax[k + 1, j] * w2 + ax[k + 1, j + 1] * w3; A[i, 1] = ay[k, j] * w0 + ay[k, j + 1] * w1 + ay[k + 1, j] * w2 + ay[k + 1, j + 1] * w3


class Gravity:
    """Притяжение всех ко всем: массы на сетку, свёртка с 1/r через Фурье (поле вдвое шире, чтобы края не притягивали)."""
    def __init__(s):
        n = 2 * NG; k = np.minimum(np.arange(n), n - np.arange(n)) * CELL; sg = np.where(np.arange(n) <= NG, 1, -1); r2 = k[None] ** 2 + k[:, None] ** 2 + EPS ** 2; q = r2 ** -1.5; dx = (k * sg)[None] * q; dy = (k * sg)[:, None] * q; dx[:, NG] = 0; dy[NG] = 0; s.kx, s.ky = fft.rfft2(-G * dx.astype(np.float32), workers=4), fft.rfft2(-G * dy.astype(np.float32), workers=4); s.n = n
    def __call__(s, P, m, A): g = deposit(P, m, X0, Y0, NG, CELL); F = fft.rfft2(g, s=(s.n, s.n), workers=4); ax = fft.irfft2(F * s.kx, s=(s.n, s.n), workers=4)[:NG, :NG]; ay = fft.irfft2(F * s.ky, s=(s.n, s.n), workers=4)[:NG, :NG]; gather(P, ax, ay, X0, Y0, CELL, A); return g


def settle(P, kind, m, spin, rg, grav, Q=1.15):
    """Скорости: диск — по кругу с небольшим разбросом, ядро и тёмный шар — в стороны."""
    A = np.zeros((len(P), 2)); c = np.array([1330.0, 540.0]); grav((P + c).astype(np.float64), m, A); r = np.hypot(*P.T) + 1e-6; e = P / r[:, None]; ar = np.maximum(0, -(A * e).sum(1)); vc = np.sqrt(ar * r); t = np.stack([-e[:, 1], e[:, 0]], 1) * spin; b = np.linspace(0, r.max(), 80); ix = np.digitize(r, b); V = np.zeros_like(P); d = kind == 2; s = .16 * Q * vc; V[d] = (t * np.sqrt(np.maximum(0, vc ** 2 - 1.2 * s ** 2))[:, None] + rg.normal(0, 1, P.shape) * s[:, None])[d]; h = ~d; V[h] = (rg.normal(0, 1, P.shape) * (.60 * vc)[:, None] + t * (.25 * vc)[:, None])[h]; return V


def calm(P, V, m, grav, n=230):
    """Галактика крутится одна, пока не успокоится: иначе по диску бежит кольцо."""
    c = np.array([1330.0, 540.0]); P = (P + c).astype(np.float64); V = V.astype(np.float64); A = np.zeros_like(P)
    for _ in range(n): grav(P, m, A); kick(P, V, A, .5 / 60)
    return P - np.median(P, 0), V - V.mean(0)


def arms(P, V, kind, rd, tilt, rg):
    """Два рукава (отстают от вращения): звёзды диска сдвигаются по кругу вместе со своей скоростью, равновесие не ломается; в рукавах — тесные гнёзда молодых звёзд."""
    d = np.where(kind == 2)[0]; r = np.hypot(*P[d].T); f = np.arctan2(P[d, 1], P[d, 0]); k = .78 * np.clip((r / rd - .30) / .5, 0, 1); psi = tilt + 1.55 * np.log(np.maximum(r, .25 * rd) / rd); a = -k / 2 * np.sin(2 * (f - psi)); c, s = np.cos(a), np.sin(a)
    for Q in (P, V): x, y = Q[d, 0].copy(), Q[d, 1].copy(); Q[d, 0], Q[d, 1] = x * c - y * s, x * s + y * c
    arm = np.zeros(len(P), np.float32); arm[d] = np.cos(2 * (f + a - psi)) * np.clip((r / rd - .30) / .5, 0, 1); nest = np.zeros(len(P), np.int8); good = d[(arm[d] > .55) & (r > .7 * rd) & (r < 3.6 * rd)]; rest = d.copy(); rg.shuffle(rest); q = 0
    for j, i in enumerate(rg.choice(good, 74, replace=False)):
        n = int(rg.integers(14, 46)); w = rest[q:q + n]; q += n; P[w] = P[i] + rg.normal(0, 1, (n, 2)) * rg.uniform(1.6, 3.6); V[w] = V[i] + rg.normal(0, 3.0, (n, 2)); arm[w] = 1.0; nest[w] = 1 + j % 3
    return arm, nest


@njit(cache=True)
def kick(P, V, A, h):
    for i in range(len(P)): V[i, 0] += A[i, 0] * h; V[i, 1] += A[i, 1] * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h


def run(b, v, seed, thin=1):
    """b — насколько мимо летят (px), v — доля скорости убегания."""
    na, nb = NA // thin, NB // thin; rg = np.random.default_rng(seed); g = Gravity(); Pa, ka = disk(na, MA, 62.0, rg); Pb, kb = disk(nb, MB, 48.0, rg); ma, mb = np.full(na, MA / na, np.float32), np.full(nb, MB / nb, np.float32); Va, Vb = settle(Pa, ka, ma, -1, rg, g), settle(Pb, kb, mb, -1, rg, g); (Pa, Va), (Pb, Vb) = calm(Pa, Va, ma, g), calm(Pb, Vb, mb, g); (qa, ta), (qb, tb) = arms(Pa, Va, ka, 62.0, .6, rg), arms(Pb, Vb, kb, 48.0, 2.0, rg)
    D = np.array([612.0, 330.0]); L = np.hypot(*D); e = D / L; q = np.array([-e[1], e[0]]); vr = v * math.sqrt(2 * G * (MA + MB) / L); fa, fb = MB / (MA + MB), MA / (MA + MB); vt = vr * b / L; vn = math.sqrt(max(0, vr ** 2 - vt ** 2)); c = np.array([1322.0, 545.0]); u = e * vn + q * vt; P = np.vstack([Pa + c - D * fa, Pb + c + D * fb]).astype(np.float64); V = np.vstack([Va + u * fa, Vb - u * fb]).astype(np.float64); m = np.r_[ma, mb]; kind = np.r_[ka, kb]; own = np.r_[np.zeros(na, np.int8), np.ones(nb, np.int8)]
    see = np.where(kind > 0)[0]; n = int(END * FPS); X = np.zeros((n, len(see), 2), np.int16); A = np.zeros_like(P); core = [np.where((own == j) & (kind == 1))[0] for j in (0, 1)]; C = np.zeros((n, 2, 2)); h = SLOW / FPS
    for f in range(n):
        g(P, m, A); kick(P, V, A, h)
        X[f] = np.clip(np.round((P[see] - (1330, 540)) * 8), -32000, 32000); C[f] = [np.median(P[k], 0) for k in core]
    d = np.hypot(*(C[:, 0] - C[:, 1]).T); lo = [i for i in range(3, n - 3) if d[i] == d[max(0, i - 20):i + 21].min() and d[i] < 200]; print(f"мимо {b:.0f}, скорость {v}: ближе всего", [(round(i / FPS, 2), round(float(d[i]))) for i in lo][:6], "| до 25 px окончательно с", round(float(np.max(np.where(d > 25)[0])) / FPS, 1), flush=True); return X, C, own[see], kind[see], np.r_[qa, qb][see], np.r_[ta, tb][see], lo


def sim(b=330.0, v=1.0, seed=2):
    X, C, own, kind, arm, nest, lo = run(float(b), float(v), int(seed)); np.save(OUT / "galaxy_X.npy", X[::2]); np.savez(OUT / "galaxy_stars.npz", own=own, kind=kind, arm=arm, nest=nest); finish(C, lo)


def finish(C, lo):
    """Вспышки новых звёзд: там, где звёзды двух галактик теснят друг друга; место вспышки — настоящая звезда и летит вместе с ней."""
    X = np.load(OUT / "galaxy_X.npy", mmap_mode="r"); z = np.load(OUT / "galaxy_stars.npz"); own, d = z["own"], z["kind"] == 2; n = int(END * FPS); rg = np.random.default_rng(8); E = []; load = 0.0; ia, ib = np.where(d & (own == 0))[0], np.where(d & (own == 1))[0]; Q = []
    for f in range(0, n, 6):
        P = X[f // 2]; c = lambda i: (np.clip((P[i] // 176) + 60, 0, 119).astype(np.int64) @ (1, 120)); a, b = np.bincount(c(ia), minlength=14400), np.bincount(c(ib), minlength=14400); w = np.minimum(a, 60) * np.minimum(b, 60) * 1.0; w[(a + b) > 320] *= .25; Q.append((w.sum(), w, c(ia) if rg.random() < .5 else c(ib)))
    top = np.percentile([q[0] for q in Q], 90); near = []
    for j, (tot, w, cell) in enumerate(Q):
        load += .62 * min(1.5, tot / top) + .10; f = j * 6
        for _ in range(12):
            if load < 1 or tot <= 0: break
            k = rg.choice(14400, p=w / tot); same = ia if len(cell) == len(ia) else ib; m = np.where(cell == k)[0]
            if not len(m): continue
            i = same[rg.choice(m)]; p = X[f // 2, i] / 8.0; near = [q for q in near if f - q[0] < 80]
            if abs(p[0]) > 520 or abs(p[1]) > 500 or any(np.hypot(*(p - q[1])) < 74 for q in near): continue
            load -= 1; near.append((f, p)); E.append((f + rg.integers(6), i, rg.uniform(.30, 1) ** 1.3))
    E = np.array(sorted(E), float); r = Rec(); [r.shot(cnt=int(f / FPS * 100)) for f in range(n)]; print("вспышек", len(E), "по секундам", np.bincount((E[:, 0] / FPS).astype(int)).tolist()); r.save(28, core=C, near=np.array(lo[:6]), nova=E)


# ---------------- картинка ----------------
@njit(cache=True)
def pour(I, X0_, X1_, u, col, flux, big, x0, x1):
    """Свет звёзд складывается: обычная — точка в четырёх пикселях, крупная — пятнышко."""
    h, w = I.shape[:2]
    for i in range(len(flux)):
        x = (X0_[i, 0] * (1 - u) + X1_[i, 0] * u) * .125 + 1330 - .5; y = (X0_[i, 1] * (1 - u) + X1_[i, 1] * u) * .125 + 540 - .5
        if x < x0 or x > w - 3 or y < 2 or y > h - 3: continue
        g = flux[i] * min(1.0, (x - x0) / (x1 - x0)); j, k = int(x), int(y); a, b = x - j, y - k
        if big[i]:
            for yy in range(k - 1, k + 3):
                for xx in range(j - 1, j + 3):
                    q = g * math.exp(-((xx - x) ** 2 + (yy - y) ** 2) * .85)
                    for c in range(3): I[yy, xx, c] += col[i, c] * q
        else:
            for yy, xx, q in ((k, j, (1 - a) * (1 - b)), (k, j + 1, a * (1 - b)), (k + 1, j, (1 - a) * b), (k + 1, j + 1, a * b)):
                for c in range(3): I[yy, xx, c] += col[i, c] * q * g


@njit(cache=True, parallel=True)
def tone(f, I, D, ws):
    """Свет → экран, как проявляют снимки телескопов: слабые хвосты видно, ядро не слепит, цвет сохраняется (растяжка asinh)."""
    h, w = I.shape[:2]; hh, ww = D.shape[:2]; top = math.asinh(BETA * 14.0)
    for y in prange(h):
        b = min(max((y + .5) / 4 - .5, 0.0), hh - 1.001); j = int(b); v = b - j; q = np.zeros(3)
        for x in range(700, w):
            a = min(max((x + .5) / 4 - .5, 0.0), ww - 1.001); i = int(a); u = a - i; m = 0.0
            for c in range(3): q[c] = I[y, x, c] * ws + (D[j, i, c] * (1 - u) + D[j, i + 1, c] * u) * (1 - v) + (D[j + 1, i, c] * (1 - u) + D[j + 1, i + 1, c] * u) * v; m += q[c]
            m /= 3
            if m < .0006: continue
            g = math.asinh(BETA * m) / top; sat = 1.55 - 1.0 * min(1.0, g * g * 1.25)
            for c in range(3):
                e = max(0.0, 1 + (q[c] / m - 1) * sat) * g; e = e if e < .72 else .72 + .28 * (1 - math.exp(-(e - .72) / .28)); f[y, x, c] += (255 - f[y, x, c]) * e


@njit(cache=True)
def glint(f, x, y, L, w, col, a):
    """Звезда на снимке телескопа: яркая точка и четыре тонких луча."""
    h, ww = f.shape[:2]; R = int(L * 3)
    for yy in range(max(0, int(y) - R), min(h, int(y) + R + 1)):
        for xx in range(max(0, int(x) - R), min(ww, int(x) + R + 1)):
            dx, dy = abs(xx - x), abs(yy - y); q = math.exp(-dx / L - (dy / w) ** 2) + math.exp(-dy / L - (dx / w) ** 2) + 1.2 * math.exp(-(dx * dx + dy * dy) / (6.2 * w * w)) + .16 * math.exp(-math.sqrt(dx * dx + dy * dy) / (L * .55)); q = min(1.0, q * a)
            if q > .004:
                for c in range(3): f[yy, xx, c] += (255 - f[yy, xx, c]) * q * (col[c] / 255 + (1 - col[c] / 255) * q * q)


class Scene(Fast):
    NO = 28; ROWS = [[("2 GALAXIES CRASH.", WHITE)], [("HOW MANY OF THE", WHITE)], [("100,000 STARS", YELLOW)], [("HIT EACH OTHER?", RED)]]; LABEL = "MILLION YEARS"; SIZE = 72; EVERY = 3

    def setup(s):
        s.X = np.load(OUT / "galaxy_X.npy", mmap_mode="r"); z = np.load(OUT / "galaxy_stars.npz"); own, kind = z["own"], z["kind"]; n = len(own); rg = np.random.default_rng(5); P = s.X[0] / 8.0; C = s.z["core"][0] - (1330, 540); r = np.hypot(*(P - C[own.astype(int)]).T) / np.where(own == 0, 62, 48); V = lambda *c: np.array(c, np.float32) / 255; mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]
        arm = z["arm"]; d = kind == 2; q = rg.uniform(0, 1, n); a = mix(np.tile(V(255, 206, 122), (n, 1)), np.tile(V(52, 128, 255), (n, 1)), (r - .25) / 1.0); b = mix(np.tile(V(255, 214, 140), (n, 1)), np.tile(V(255, 46, 96), (n, 1)), (r - .20) / 1.0); col = np.where((own == 0)[:, None], a, b)
        hot = d & (arm > .2) & (q < .30); col[hot] = np.where((own[hot] == 0)[:, None], V(120, 205, 255), V(255, 128, 92)); pink = d & (arm > .35) & (q > .90); col[pink] = np.where((own[pink] == 0)[:, None], V(196, 108, 255), V(255, 92, 214)); nest = z["nest"]
        for k, ca, cb in ((1, V(255, 96, 190), V(255, 150, 210)), (2, V(120, 235, 255), V(255, 176, 96)), (3, V(190, 220, 255), V(255, 120, 235))): e = nest == k; col[e] = np.where((own[e] == 0)[:, None], ca, cb)
        s.col = col.astype(np.float32)
        s.flux = (np.exp(rg.normal(0, .60, n)) * np.where(d, .40 * (1 + .55 * arm), .30)).astype(np.float32); s.big = (rg.uniform(0, 1, n) < .012) & d; s.flux[s.big] *= 3.2; s.flux[nest > 0] *= 1.7; s.last(20.0, "NOT ONE!"); s.far = np.c_[rg.uniform(760, 1915, 420), rg.uniform(4, 1076, 420), np.exp(rg.normal(-3.2, .9, 420)), rg.uniform(0, 1, 420)]; s.ev = s.z["nova"]

    def at(s, i, t): j = min(int(t * 30), len(s.X) - 2); u = t * 30 - j; return s.X[j], s.X[j + 1], float(np.clip(u, 0, 1))

    def draw(s, f, i, t):
        A, B2, u = s.at(i, t); A, B2 = np.asarray(A), np.asarray(B2); I = np.zeros((H, W, 3), np.float32); pour(I, A, B2, u, s.col, s.flux, s.big, 742.0, 850.0)
        for x, y, g, h in s.far: I[int(y), int(x)] += np.float32(g) * np.array([.8 + .2 * h, .85, 1.0 - .2 * h], np.float32)
        D = cv2.resize(I, (W // 4, H // 4), interpolation=cv2.INTER_AREA); D = cv2.GaussianBlur(D, (0, 0), 1.1) * .34 + cv2.GaussianBlur(D, (0, 0), 3.2) * .24 + cv2.GaussianBlur(D, (0, 0), 12) * .12; tone(f, I, D, .30)
        for e, k, q in s.ev[(s.ev[:, 0] <= t * FPS) & (s.ev[:, 0] > t * FPS - 60)]:
            v = t - e / FPS; k = int(k); x, y = (A[k] * (1 - u) + B2[k] * u) / 8.0 + (1330, 540)
            if x > 800: g = min(1, v / .05) * math.exp(-v * 4.6); glint(f, x, y, (9 + 26 * q) * (.55 + .45 * min(1, v * 7)), 1.3 + 1.5 * q, np.array(s.col[k] * 255, float), g)


def novas(): z = np.load(OUT / "s28.npz"); finish(z["core"], z["near"].tolist())


if __name__ == "__main__":
    if sys.argv[1:2] == ["probe"]: run(float(sys.argv[2]), float(sys.argv[3]), 2, 6)
    elif sys.argv[1:2] == ["novas"]: novas()
    else: main(SPEC, sim, Scene, [], __file__)
