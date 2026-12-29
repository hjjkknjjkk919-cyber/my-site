"""s2d07 «Две галактики», переработка (слова 29.12.2026: «верни галактики и луну на прежние места просто переработай их»; раньше: «не нравится что мало шариков… это скучно»).
Физика та же (s7_galaxy.py: 181 818 частиц вместе с тёмной материей, тяжесть всех ко всем на сетке), но звёзды теперь — 15,000 крупных шаров. Новый вопрос, ответ на который видно и слышно: сколько звёзд вырвет навсегда.
Навсегда — это по-честному: скорость звезды больше скорости убегания (энергия выше нуля) и до конца сцены такой остаётся. Оторвавшаяся звезда белеет и тянет хвост.
python3 s7_crash.py sim [мимо скорость зерно] | sheet [сек…] | render"""
import math, sys
import cv2
import numpy as np
import scipy.fft as fft
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, OUT, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, dot, shine, io, line
import s7_galaxy as G_

SPEC = dict(tag="s7_crash", idea="две галактики из 15 000 шаров сталкиваются (задача N тел), считаем звёзды, которые улетают навсегда")
N = 15000; END = 17.8; RD = (84.0, 66.0); EPS = G_.EPS; X0, Y0, NG, CELL = G_.X0, G_.Y0, G_.NG, G_.CELL
lapse = lambda t: float(np.interp(t, [0, 2.5, 3.4, 6.4, 7.4, 9.6, 10.4, 18], [.82, .82, .50, .50, .78, .78, .60, .62]))      # ход времени: подлёт быстрее, столкновение медленнее, разлёт снова быстрее
GOLD, SPEED = 12.7, 330.0                 # миг, когда две середины стали одной, и скорость золотой волны, px/с


def potential(g):
    n = 2 * NG; k = np.minimum(np.arange(n), n - np.arange(n)) * CELL; q = (k[None] ** 2 + k[:, None] ** 2 + EPS ** 2) ** -.5; F = fft.rfft2(g, s=(n, n), workers=2) * fft.rfft2(-G_.G * q.astype(np.float32), workers=2); return fft.irfft2(F, s=(n, n), workers=2)[:NG, :NG]


def run(b, v, seed, spin=(-1, -1), secs=END, look=False):
    """b — насколько мимо летят (px), v — доля скорости убегания. Возвращает путь каждого шара-звезды и его энергию раз в 6 кадров."""
    na, nb = G_.NA, G_.NB; MA, MB = G_.MA, G_.MB; rg = np.random.default_rng(int(seed)); g = G_.Gravity(); Pa, ka = G_.disk(na, MA, RD[0], rg); Pb, kb = G_.disk(nb, MB, RD[1], rg); ma, mb = np.full(na, MA / na, np.float32), np.full(nb, MB / nb, np.float32); Va, Vb = G_.settle(Pa, ka, ma, spin[0], rg, g), G_.settle(Pb, kb, mb, spin[1], rg, g); (Pa, Va), (Pb, Vb) = G_.calm(Pa, Va, ma, g, 150), G_.calm(Pb, Vb, mb, g, 150); (qa, ta), (qb, tb) = G_.arms(Pa, Va, ka, RD[0], .6, rg), G_.arms(Pb, Vb, kb, RD[1], 2.0, rg)
    D = np.array([600.0, 330.0]); L = np.hypot(*D); e = D / L; q = np.array([-e[1], e[0]]); vr = v * math.sqrt(2 * G_.G * (MA + MB) / L); fa, fb = MB / (MA + MB), MA / (MA + MB); vt = vr * b / L; vn = math.sqrt(max(0, vr ** 2 - vt ** 2)); c = np.array([1322.0, 545.0]); u = e * vn + q * vt; P = np.vstack([Pa + c - D * fa, Pb + c + D * fb]).astype(np.float64); V = np.vstack([Va + u * fa, Vb - u * fb]).astype(np.float64); m = np.r_[ma, mb]; kind = np.r_[ka, kb]; own = np.r_[np.zeros(na, np.int8), np.ones(nb, np.int8)]; arm = np.r_[qa, qb]; nest = np.r_[ta, tb]
    w = np.where(kind == 2, 1 + 1.6 * np.clip(arm, 0, 1) + 1.2 * (nest > 0), .55) * (kind > 0); see = np.sort(rg.choice(len(P), N, replace=False, p=w / w.sum())); n = int(secs * FPS); X = np.zeros((n, N, 2), np.int16); A = np.zeros_like(P); core = [np.where((own == j) & (kind == 1))[0] for j in (0, 1)]; C = np.zeros((n, 2, 2)); E = []; one = np.zeros((N, 2))
    for f in range(n):
        d = g(P, m, A); o = np.where((np.abs(P - (1330, 540)) > NG * CELL / 2 - 3 * CELL).any(1))[0]; mid = np.median(P, 0)            # за краем сетки тяжесть считается от общей массы в середине
        if len(o): w = P[o] - mid; A[o] = -G_.G * (MA + MB) * w / (np.hypot(*w.T)[:, None] ** 3)
        X[f] = np.clip(np.round((P[see] - (1330, 540)) * 8), -32000, 32000); C[f] = [np.median(P[k], 0) for k in core]
        if f % 6 == 0: F = potential(d).astype(np.float32); G_.gather(P[see], F, F, X0, Y0, CELL, one); w = P[see] - mid; far = (np.abs(P[see] - (1330, 540)) > NG * CELL / 2 - 3 * CELL).any(1); E.append(.5 * (V[see] ** 2).sum(1) + np.where(far, -G_.G * (MA + MB) / np.hypot(*w.T), one[:, 0]))
        G_.kick(P, V, A, lapse(f / FPS) / FPS)
    d = np.hypot(*(C[:, 0] - C[:, 1]).T); lo = [i for i in range(3, n - 3) if d[i] == d[max(0, i - 20):i + 21].min() and d[i] < 200]; return X, C, own[see], kind[see], arm[see], nest[see], lo, np.array(E, np.float32)


def leave(X, C, E, lo):
    """Миг, когда звезда потеряна навсегда: энергия стала выше нуля и до конца уже не опускалась (раньше первого столкновения никто не потерян)."""
    n = len(X); up = E > 0; k = len(E) - np.argmax(~up[::-1], 0); k[up.all(0)] = 0; t = np.maximum(k * 6 - 5 + np.random.default_rng(3).integers(0, 6, N), (lo[0] if lo else 0) - 8); return np.where(up[-1] & (t < 15.9 * FPS), t, -1)      # позже 15.9 с порог переходят единицы и на волосок: это уже погрешность счёта


def sim(b=300.0, v=.78, seed=2, sa=-1, sb=-1):
    X, C, own, kind, arm, nest, lo, E = run(b, v, seed, (sa, sb)); np.save(OUT / "crash_X.npy", X); np.save(OUT / "crash_E.npy", E); finish(X, C, E, lo, own, kind, arm, nest)


def finish(X, C, E, lo, own, kind, arm, nest):
    out = leave(X, C, E, lo); n = len(X); r = Rec(); c = np.array([((out >= 0) & (out <= f)).sum() for f in range(n)]); [r.shot(cnt=int(q)) for q in c]; print("ближе всего:", [round(i / FPS, 2) for i in lo][:6], "| улетело навсегда", int(c[-1]), "| по секундам", c[::60].tolist()); r.save(40, core=C, near=np.array(lo[:8]), own=own, kind=kind, arm=arm, nest=nest, out=out)


# ---------------- картинка ----------------
@njit(cache=True)
def haze(b, X, Y, C, K):
    for i in range(len(X)):
        u, v = int(X[i] / 4), int(Y[i] / 4)
        if 0 <= u < b.shape[1] and 0 <= v < b.shape[0]:
            for c in range(3): b[v, u, c] += C[i, c] * K[i]


@njit(cache=True)
def balls(f, X, Y, R, C, x0, x1):
    """Плоские шары с тонкой тёмной каймой: в толпе видно каждый. Слева, под надписью, они тают."""
    h, w = f.shape[:2]
    for i in range(len(X)):
        x, y, r = X[i], Y[i], R[i]; q = min(1.0, (x - x0) / (x1 - x0)); m = r + 1.0
        if q <= 0: continue
        for v in range(max(0, int(y - m - 1)), min(h, int(y + m + 2))):
            for u in range(max(0, int(x - m - 1)), min(w, int(x + m + 2))):
                d = math.hypot(u + .5 - x, v + .5 - y); a = min(1.0, m + .5 - d); b = min(1.0, max(0.0, r + .5 - d))
                if a > 0:
                    for c in range(3): f[v, u, c] += (C[i, c] * (.16 + .84 * b) - f[v, u, c]) * a * q


class Scene(Fast):
    NO = 40; ROWS = [[("2 GALAXIES CRASH.", WHITE)], [("HOW MANY STARS", WHITE)], [("FLY AWAY", WHITE)], [("FOREVER?", RED)]]; LABEL = "LOST STARS"; SIZE = 72; EVERY = 2

    def setup(s):
        z = s.z; s.X = np.load(OUT / "crash_X.npy", mmap_mode="r"); own, kind, arm, nest = z["own"], z["kind"], z["arm"], z["nest"]; rg = np.random.default_rng(5); P = s.X[0] / 8.0 + (1330, 540); r = np.hypot(*(P - z["core"][0][own.astype(int)]).T) / np.where(own == 0, *RD); V = lambda *c: np.array(c, float); mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]
        a = mix(np.tile(V(255, 226, 150), (N, 1)), np.tile(V(64, 170, 255), (N, 1)), (r - .35) / 1.1); a = mix(a, np.tile(V(92, 86, 255), (N, 1)), (r - 2.4) / 2.0); b = mix(np.tile(V(255, 232, 160), (N, 1)), np.tile(V(255, 92, 132), (N, 1)), (r - .30) / 1.1); b = mix(b, np.tile(V(226, 62, 236), (N, 1)), (r - 2.4) / 2.0); col = np.where((own == 0)[:, None], a, b); hot = nest > 0; col[hot] = np.where((own[hot] == 0)[:, None], V(150, 246, 255), V(255, 196, 96)); s.col = np.clip(col * (1 - rg.uniform(0, .16, N))[:, None], 0, 255); s.r = np.clip(3.35 * np.exp(rg.normal(0, .14, N)) * np.where(hot, 1.18, 1.0), 2.2, 5.0); s.gold = np.array([[255, 214, 116], [255, 184, 78], [255, 238, 186], [255, 152, 66], [255, 224, 150]], float)[rg.choice(5, N, p=(.34, .24, .16, .14, .12))]; s.lag = rg.uniform(0, 60, N); s.out = z["out"]; s.od = rg.permutation(N); s.last(16.1, "OUT OF 15,000!")

    def draw(s, f, i, t):
        P = s.X[i] / 8.0; X, Y = 1330 + P[:, 0], 540 + P[:, 1]; go = s.out; u = np.where(go >= 0, (i - go) / FPS, -1.0); w = np.clip(u / .18, 0, 1); C_ = s.col; m = s.z["core"][i].mean(0); edge = np.zeros(N)
        if t > GOLD: d = SPEED * (t - GOLD) * (1 + .5 * (t - GOLD)) - np.hypot(X - m[0], Y - m[1]) - s.lag; on = np.clip(d / 26, 0, 1); C_ = C_ + (s.gold - C_) * on[:, None]; edge = np.exp(-(np.maximum(d, 0) / 46) ** 2) * (d > 0); C_ = C_ + (np.array([255, 250, 226.0]) - C_) * (.85 * edge)[:, None]
        C_ = C_ + (np.array([255, 255, 255.0]) - C_) * w[:, None]; R = s.r * (1 + .35 * edge + .30 * w + .9 * np.exp(-np.maximum(u, 0) / .10) * (u >= 0)); k = np.clip((X - 742) / 108, 0, 1)
        g = np.zeros((H // 4, W // 4, 3), np.float32); haze(g, X, Y, C_ / 255, k); g = cv2.GaussianBlur(g, (0, 0), 3.0) * .55 + cv2.GaussianBlur(g, (0, 0), 14.0) * 1.25; g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR); f += 150 * (1 - np.exp(-1.15 * g))
        o = s.od[X[s.od] > 744]; balls(f, X[o], Y[o], R[o], C_[o], 742.0, 850.0)
        for j in np.where((u >= 0) & (X > 760) & (X < W + 40) & (Y > -40) & (Y < H + 40))[0]:
            a = max(0, i - 14); q = s.X[a:i + 1, j] / 8.0 + (1330, 540); line(f, q[::2] if len(q) > 6 else q, 3.4, (255, 255, 255), .55, w0=.5, a0=0.0)


def swings(z, X):
    """Рукав прошёл пол-оборота: когда и у какой галактики (0 — большая, 1 — малая)."""
    own, kind = z["own"], z["kind"]; C = z["core"] - (1330, 540); o = []
    for j in (0, 1):
        i = np.flatnonzero((own == j) & (kind == 2)); a = np.zeros(len(X))
        for f in range(1, len(X), 3):
            p = X[f, i] / 8.0 - C[f, j]; v = (X[min(f + 1, len(X) - 1), i].astype(float) - X[f - 1, i]) / 16 - (C[min(f + 1, len(X) - 1), j] - C[f - 1, j]) / 2; r = np.hypot(*p.T); k = (r > .7 * RD[j]) & (r < 1.8 * RD[j]); a[f:f + 3] = abs(float(np.median((p[k, 0] * v[k, 1] - p[k, 1] * v[k, 0]) / r[k] ** 2))) if k.sum() > 20 else 0
        q = np.floor(np.cumsum(a) / np.pi + .5); o += [(float(f) / FPS, j, n) for n, f in enumerate(np.flatnonzero(np.diff(q) > 0))]
    return sorted(o)


def mingle(z, X, R=70.0):
    """Звезда пролетела сквозь середину чужой галактики: когда и какая."""
    own = z["own"].astype(int); C = z["core"] - (1330, 540); was = np.zeros(N, bool); done = np.zeros(N, bool); T, I = [], []
    for f in range(0, int(GOLD * FPS)):
        d = np.hypot(*(X[f] / 8.0 - C[f, 1 - own]).T) < R; k = np.flatnonzero(d & ~was & ~done); was = d; done[k] = f > 9 * FPS; T += [f / FPS] * len(k); I += k.tolist()
    T = np.array(T) + np.random.default_rng(5).uniform(0, 1 / FPS, len(T)); return T, np.array(I)


def gilding(z, X):
    """Когда золотая волна дошла до каждой звезды, где та была и насколько далеко (0 — середина, 5 — край)."""
    s = Scene(); t = np.full(N, 99.0); x = np.zeros(N); k6 = np.zeros(N, int); n = len(X)
    for i in range(int(GOLD * FPS) + 1, n):
        P = X[i] / 8.0 + (1330, 540); m = z["core"][i].mean(0); u = i / FPS - GOLD; r = np.hypot(*(P - m).T); k = (t > 90) & (SPEED * u * (1 + .5 * u) - r - s.lag > 0); t[k] = i / FPS; x[k] = np.clip((P[k, 0] - 1330) / 560, -.9, .9); k6[k] = np.clip(r[k] / 90, 0, 5).astype(int)
    k = t < 90; return t[k] + np.random.default_rng(7).uniform(0, 1 / FPS, int(k.sum())), x[k], k6[k]


PAIRS = []
if __name__ == "__main__":
    if sys.argv[1:2] == ["probe"]:
        a = [float(v) for v in sys.argv[2:]]; X, C, own, kind, arm, nest, lo, E = run(a[0], a[1], a[2], (a[3], a[4])); o = leave(X, C, E, lo); print(a, "ближе всего:", [round(i / FPS, 2) for i in lo][:7], "| навсегда", int((o >= 0).sum()), "| по секундам", [int(((o >= 0) & (o <= f)).sum()) for f in range(0, len(X), 120)], flush=True); np.savez(OUT / ("cr_" + "_".join(sys.argv[2:]) + ".npz"), X=X[::20], own=own, out=o)
    elif sys.argv[1:2] == ["again"]: z = np.load(OUT / "s40.npz"); finish(np.load(OUT / "crash_X.npy", mmap_mode="r"), z["core"], np.load(OUT / "crash_E.npy"), z["near"].tolist(), z["own"], z["kind"], z["arm"], z["nest"])
    else: main(SPEC, sim, Scene, PAIRS, __file__)
