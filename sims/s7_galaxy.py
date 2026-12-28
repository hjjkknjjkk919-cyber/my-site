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
END = 22.6; SLOW = .50; G = 1.0; CELL = 5.0; NG = 512; X0, Y0 = 1330 - NG * CELL / 2, 540 - NG * CELL / 2; EPS = 9.0      # сетка 2 560 × 2 560 px вокруг середины поля, сглаживание тяжести
NA, NB = 113636, 68182; MA = 1.35e7; MB = MA * NB / NA                              # частиц (вместе с тёмной материей) и масса, px³/с²


def disk(n, M, rd, spin, rg):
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


@njit(cache=True)
def kick(P, V, A, h):
    for i in range(len(P)): V[i, 0] += A[i, 0] * h; V[i, 1] += A[i, 1] * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h


def run(b, v, seed, thin=1):
    """b — насколько мимо летят (px), v — доля скорости убегания."""
    na, nb = NA // thin, NB // thin; rg = np.random.default_rng(seed); g = Gravity(); Pa, ka = disk(na, MA, 62.0, 1, rg); Pb, kb = disk(nb, MB, 48.0, 1, rg); ma, mb = np.full(na, MA / na, np.float32), np.full(nb, MB / nb, np.float32); Va, Vb = settle(Pa, ka, ma, -1, rg, g), settle(Pb, kb, mb, -1, rg, g)
    D = np.array([655.0, 330.0]); L = np.hypot(*D); e = D / L; q = np.array([-e[1], e[0]]); vr = v * math.sqrt(2 * G * (MA + MB) / L); fa, fb = MB / (MA + MB), MA / (MA + MB); vt = vr * b / L; vn = math.sqrt(max(0, vr ** 2 - vt ** 2)); c = np.array([1330.0, 545.0]); u = e * vn + q * vt; P = np.vstack([Pa + c - D * fa, Pb + c + D * fb]).astype(np.float64); V = np.vstack([Va + u * fa, Vb - u * fb]).astype(np.float64); m = np.r_[ma, mb]; kind = np.r_[ka, kb]; own = np.r_[np.zeros(na, np.int8), np.ones(nb, np.int8)]
    see = np.where(kind > 0)[0]; n = int(END * FPS); X = np.zeros((n, len(see), 2), np.int16); A = np.zeros_like(P); core = [np.where((own == j) & (kind == 1))[0] for j in (0, 1)]; C = np.zeros((n, 2, 2)); h = SLOW / FPS
    for f in range(n):
        g(P, m, A); kick(P, V, A, h)
        X[f] = np.clip(np.round((P[see] - (1330, 540)) * 8), -32000, 32000); C[f] = [np.median(P[k], 0) for k in core]
    d = np.hypot(*(C[:, 0] - C[:, 1]).T); lo = [i for i in range(3, n - 3) if d[i] == d[max(0, i - 20):i + 21].min() and d[i] < 200]; print(f"мимо {b:.0f}, скорость {v}: ближе всего", [(round(i / FPS, 2), round(float(d[i]))) for i in lo][:6], "| до 25 px окончательно с", round(float(np.max(np.where(d > 25)[0])) / FPS, 1), flush=True); return X, C, own[see], kind[see], lo


def sim(b=330.0, v=1.0, seed=2):
    X, C, own, kind, lo = run(float(b), float(v), int(seed)); np.save(OUT / "galaxy_X.npy", X[::2]); np.savez(OUT / "galaxy_stars.npz", own=own, kind=kind); finish(C, lo)


def finish(C, lo):
    """Вспышки новых звёзд: там, где звёзды двух галактик теснят друг друга; место вспышки — настоящая звезда и летит вместе с ней."""
    X = np.load(OUT / "galaxy_X.npy", mmap_mode="r"); z = np.load(OUT / "galaxy_stars.npz"); own, d = z["own"], z["kind"] == 2; n = int(END * FPS); rg = np.random.default_rng(8); E = []; load = 0.0; ia, ib = np.where(d & (own == 0))[0], np.where(d & (own == 1))[0]; Q = []
    for f in range(0, n, 6):
        P = X[f // 2]; c = lambda i: (np.clip((P[i] // 176) + 60, 0, 119).astype(np.int64) @ (1, 120)); a, b = np.bincount(c(ia), minlength=14400), np.bincount(c(ib), minlength=14400); w = np.minimum(a, 60) * np.minimum(b, 60) * 1.0; w[(a + b) > 320] *= .25; Q.append((w.sum(), w, c(ia) if rg.random() < .5 else c(ib)))
    top = np.percentile([q[0] for q in Q], 90)
    for j, (tot, w, cell) in enumerate(Q):
        load += 1.9 * min(1.4, tot / top) + .10
        while load >= 1 and tot > 0: load -= 1; k = rg.choice(14400, p=w / tot); m = np.where(cell == k)[0]; same = ia if len(cell) == len(ia) else ib; len(m) and E.append((j * 6 + rg.integers(6), same[rg.choice(m)], rg.uniform(.35, 1) ** 1.4))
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


@njit(cache=True)
def tone(f, I, D):
    """Свет → экран: яркое белеет, как на снимке."""
    h, w = I.shape[:2]; hh, ww = D.shape[:2]
    for y in range(h):
        b = min(max((y + .5) / 4 - .5, 0.0), hh - 1.001); j = int(b); v = b - j
        for x in range(w):
            a = min(max((x + .5) / 4 - .5, 0.0), ww - 1.001); i = int(a); u = a - i; m = 0.0
            for c in range(3): I[y, x, c] += (D[j, i, c] * (1 - u) + D[j, i + 1, c] * u) * (1 - v) + (D[j + 1, i, c] * (1 - u) + D[j + 1, i + 1, c] * u) * v; m += I[y, x, c]
            if m > .004:
                m /= 3
                for c in range(3): q = I[y, x, c] + .16 * max(0.0, m - .8); f[y, x, c] += (255 - f[y, x, c]) * (1 - math.exp(-q))


class Scene(Fast):
    NO = 28; ROWS = [[("2 GALAXIES CRASH.", WHITE)], [("HOW MANY OF THE", WHITE)], [("100,000 STARS", YELLOW)], [("HIT EACH OTHER?", RED)]]; LABEL = "MILLION YEARS"; SIZE = 72; EVERY = 3

    def setup(s):
        s.X = np.load(OUT / "galaxy_X.npy", mmap_mode="r"); z = np.load(OUT / "galaxy_stars.npz"); own, kind = z["own"], z["kind"]; n = len(own); rg = np.random.default_rng(5); P = s.X[0] / 8.0; C = s.z["core"][0] - (1330, 540); r = np.hypot(*(P - C[own.astype(int)]).T) / np.where(own == 0, 62, 48); V = lambda *c: np.array(c, np.float32) / 255; mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]
        a = mix(np.tile(V(255, 222, 160), (n, 1)), np.tile(V(70, 150, 255), (n, 1)), (r - .35) / 1.3); b = mix(np.tile(V(255, 226, 190), (n, 1)), np.tile(V(255, 74, 104), (n, 1)), (r - .30) / 1.3); col = np.where((own == 0)[:, None], a, b); q = rg.uniform(0, 1, n); d = kind == 2; hot = d & (q < .16); col[hot] = np.where((own[hot] == 0)[:, None], V(170, 225, 255), V(255, 190, 120)); pink = d & (q > .955); col[pink] = np.where((own[pink] == 0)[:, None], V(60, 255, 235), V(255, 120, 235)); s.col = col.astype(np.float32); s.flux = (np.exp(rg.normal(0, .55, n)) * np.where(d, .40, .30)).astype(np.float32); s.big = (rg.uniform(0, 1, n) < .011) & d; s.flux[s.big] *= 2.6; s.last(18.35, "NOT ONE!"); s.far = np.c_[rg.uniform(760, 1915, 420), rg.uniform(4, 1076, 420), np.exp(rg.normal(-1.9, .7, 420)), rg.uniform(0, 1, 420)]; s.ev = s.z["nova"]

    def at(s, i, t): j = min(int(t * 30), len(s.X) - 2); u = t * 30 - j; return s.X[j], s.X[j + 1], float(np.clip(u, 0, 1))

    def draw(s, f, i, t):
        A, B2, u = s.at(i, t); A, B2 = np.asarray(A), np.asarray(B2); I = np.zeros((H, W, 3), np.float32); pour(I, A, B2, u, s.col, s.flux, s.big, 742.0, 850.0)
        for x, y, g, h in s.far: I[int(y), int(x)] += np.float32(g) * np.array([.8 + .2 * h, .85, 1.0 - .2 * h], np.float32)
        D = cv2.resize(I, (W // 4, H // 4), interpolation=cv2.INTER_AREA); D = cv2.GaussianBlur(D, (0, 0), 3) * .22 + cv2.GaussianBlur(D, (0, 0), 14) * .20; tone(f, I, D)
        for e, k, q in s.ev[(s.ev[:, 0] <= t * FPS) & (s.ev[:, 0] > t * FPS - 60)]:
            v = t - e / FPS; k = int(k); x, y = (A[k] * (1 - u) + B2[k] * u) / 8.0 + (1330, 540); c = s.col[k] * 255; w = c + (255 - c) * .55
            if x > 800: g = min(1, v / .05) * math.exp(-v * 5.5); shine(f, x, y, (26 + 40 * q) * (.6 + .4 * min(1, v * 6)), w, .95 * g); dot(f, x, y, (2.2 + 3.4 * q) * g ** .5, WHITE, g); rings(f, x, y, v, 16 + 26 * q, tuple(w), .55, 2.4)


def novas(): z = np.load(OUT / "s28.npz"); finish(z["core"], z["near"].tolist())


if __name__ == "__main__":
    if sys.argv[1:2] == ["probe"]: run(float(sys.argv[2]), float(sys.argv[3]), 2, 6)
    elif sys.argv[1:2] == ["novas"]: novas()
    else: main(SPEC, sim, Scene, [], __file__)
