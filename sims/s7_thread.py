"""s2d07 «Картина одной ниткой»: шарик скачет от гвоздя к гвоздю и тянет за собой одну нитку; прямых линий всё больше, и из них проступает зверь. Слова пользователя 28.12.2026: «сделай лучше и больше таких… не стыкуется с реальностью… новое и приятное»; чертёж №6 одобрен.
Своё: настоящий стринг-арт. Линии подобраны расчётом (спуск по ошибке: добавить или убрать нитку, пока картина становится ближе к рисунку), потом сложены в ОДИН непрерывный путь (эйлеров обход), поэтому шарик ни разу не отрывается от нитки. Рисунок льва свой.
python3 s7_thread.py sim [зерно] | sheet [сек…] | check | render | art (проба рисунка)"""
import math, sys
import cv2
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, hue_rgb, line, splat, circle, dot, ease

SPEC = dict(tag="s7_thread", idea="чертёж №6 пользователя (28.12.2026): картина из одной нитки на гвоздях; настоящее ремесло (стринг-арт), в примерах ниши не встречалось")
CX, CY, RI = 1317.0, 537.0, 478.0; NN = 300; ANG = -math.pi / 2 + 2 * math.pi * np.arange(NN) / NN; NAIL = np.c_[CX + RI * np.cos(ANG), CY + RI * np.sin(ANG)]; S_ = 240; ALPHA, WIDE = .155, 1.35; GOLD = np.array((255.0, 206.0, 118.0)); END = 18.55; T0, T1 = .12, 15.7; EYE = (.268, -.098, .152, .098)                        # глаз: место и размах в долях круга


def lion(n=960):
    """Морда льва прямо: 1 — нитки густо, 0 — доска. Рисунок свой."""
    f = np.zeros((n, n), np.float32); k = n / 2; P = lambda q: (np.asarray(q, float) * k + k).astype(np.int32)
    def blob(q, v, m=True):
        for s in ((1, -1) if m else (1,)): cv2.fillPoly(f, [P(np.asarray(q, float) * (s, 1))], float(v), cv2.LINE_AA)
    def oval(x, y, a, b, v, t=0.0, m=True):
        w = np.linspace(0, 2 * np.pi, 60); q = np.c_[a * np.cos(w), b * np.sin(w)] @ np.array(((math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t)))) + (x, y); blob(q, v, m)
    def lash(q, w, v):                                                            # полоса: толстая в начале, острая на конце
        q = np.asarray(q, float); u = np.linspace(0, 1, 40); m = len(q) - 1; B_ = [math.comb(m, i) * u ** i * (1 - u) ** (m - i) for i in range(m + 1)]; c = sum(b[:, None] * p for b, p in zip(B_, q)); d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; h = (w * np.sin(np.pi * (.16 + .84 * u)) ** .8)[:, None] * np.c_[-d[:, 1], d[:, 0]]; blob(np.vstack([c + h, (c - h)[::-1]]), v)
    y, x = np.mgrid[0:n, 0:n] / k - 1; w = np.arctan2(x, -y); d = np.hypot(x, y - .06); f[:] = np.clip(.30 + .42 * np.cos(19 * w + 1.3 * np.sin(3 * w)), 0, .72)                            # грива: лучи
    face = np.array([(0, -.60), (.20, -.59), (.36, -.50), (.46, -.33), (.50, -.08), (.505, .14), (.46, .36), (.38, .54), (.24, .70), (0, .78)]); oval(.50, -.57, .20, .20, 0); oval(.50, -.57, .150, .150, .85); oval(.495, -.55, .075, .085, 0); blob(face * 1.10 + (0, .005), 0); blob(face, .66)
    oval(.262, -.285, .175, .085, 1.0, .16); blob([(0, -.46), (.075, -.40), (.10, -.05), (.155, .15), (0, .17)], .97); oval(.195, .405, .215, .175, 1.0); oval(0, .665, .16, .10, 1.0, m=False); oval(.30, .065, .15, .045, .97, .16)        # светлое: брови, спинка носа, усы, подбородок, под глазом
    lash([(.50, .12), (.42, .20), (.40, .40)], .038, 0); lash([(.0, -.60), (0, -.53), (0, -.47)], .020, 0); lash([(.12, -.58), (.10, -.50), (.055, -.44)], .018, 0)
    oval(EYE[0], EYE[1], EYE[2], EYE[3], 0, .24); blob([(.135, -.02), (.175, .01), (.150, .13), (.118, .13)], 0)                                                                            # глазницы: сюда лягут два стеклянных шарика
    blob([(0, .155), (.145, .15), (.160, .195), (.075, .295), (0, .315)], 0); lash([(0, .29), (0, .38), (0, .47)], .019, 0); lash([(0, .455), (.13, .56), (.33, .475)], .028, 0); [oval(x, y, .016, .016, 0) for x, y in ((.19, .335), (.285, .35), (.235, .415), (.145, .40))]
    return np.clip(cv2.GaussianBlur(f, (0, 0), n * .0022), 0, 1)


@njit(cache=True)
def cells(n, N, R, L0):
    """Каких клеток касается каждая хорда и сколько в них нитки (в долях клетки)."""
    m = N * (N - 1) // 2; J = np.zeros((m, 2), np.int32); C = np.zeros((m, L0), np.int32); A = np.zeros((m, L0), np.float32); K = np.zeros(m, np.int32); o = 0
    for a in range(N):
        for b in range(a + 1, N):
            ta, tb = -math.pi / 2 + 2 * math.pi * a / N, -math.pi / 2 + 2 * math.pi * b / N; x0, y0, x1, y1 = n / 2 + R * math.cos(ta), n / 2 + R * math.sin(ta), n / 2 + R * math.cos(tb), n / 2 + R * math.sin(tb); q = max(1, int(math.hypot(x1 - x0, y1 - y0) * 1.0)); k = 0; J[o, 0], J[o, 1] = a, b
            for i in range(q):
                u = (i + .5) / q; x, y = x0 + (x1 - x0) * u - .5, y0 + (y1 - y0) * u - .5; ix, iy = int(math.floor(x)), int(math.floor(y)); fx, fy = x - ix, y - iy
                for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
                    if 0 <= ix + dx < n and 0 <= iy + dy < n and w > .02 and k < L0: C[o, k] = (iy + dy) * n + ix + dx; A[o, k] = w; k += 1
            K[o] = k; o += 1
    return J, C, A, K


@njit(cache=True)
def fit(C, A, K, T, Wt, X, S, order, top):
    """Проход по всем хордам: добавить нитку, если картина станет ближе; убрать, если лишняя."""
    ch = 0
    for o in order:
        num = 0.0; den = 0.0
        for k in range(K[o]): c = C[o, k]; w = Wt[c] * A[o, k]; num += w * (T[c] - S[c]); den += w * A[o, k]
        if den <= 0: continue
        d = 0
        if num > .5 * den and X[o] < top: d = 1
        elif num < -.5 * den and X[o] > 0: d = -1
        if d:
            X[o] += d; ch += 1
            for k in range(K[o]): S[C[o, k]] += d * A[o, k]
    return ch


def trail(J, X, g):
    """Один непрерывный путь по всем хордам: чётность гвоздей чинят короткие ходы по ободу, порядок случайный — картина проступает вся сразу."""
    adj = [[] for _ in range(NN)]; E = []
    for o in np.repeat(np.arange(len(X)), X): a, b = map(int, J[o]); adj[a].append(len(E)); adj[b].append(len(E)); E.append((a, b, 0))
    odd = [i for i in range(NN) if len(adj[i]) % 2]
    for a, b in zip(odd[::2], odd[1::2]): adj[a].append(len(E)); adj[b].append(len(E)); E.append((a, b, 1))
    [g.shuffle(q) for q in adj]; used = np.zeros(len(E), bool); st = [(int(np.argmax([len(q) for q in adj])), -1)]; out = []
    while st:
        v = st[-1][0]
        while adj[v] and used[adj[v][-1]]: adj[v].pop()
        if adj[v]: e = adj[v].pop(); used[e] = True; a, b, _ = E[e]; st.append((b if a == v else a, e))
        else: out.append(st.pop())
    out = out[::-1]; q = [(out[i][0], out[i + 1][0], E[out[i + 1][1]][2]) for i in range(len(out) - 1)]; assert used.all() and all(a[1] == b[0] for a, b in zip(q, q[1:])), "нитка порвалась"; return np.array(q)


def solve(seed=1, sweeps=14, say_=True):
    g = np.random.default_rng(int(seed)); T = cv2.resize(lion(), (S_, S_), interpolation=cv2.INTER_AREA); y, x = np.mgrid[0:S_, 0:S_] + .5; d = np.hypot(x - S_ / 2, y - S_ / 2) / (S_ / 2); a = ALPHA * WIDE / (2 * RI / S_); K_ = np.log(1 - np.clip(T, 0, .93)) / math.log(1 - a); Wt = np.where(d < .985, 1.0, 0.0) * np.where(T < .2, 2.2, 1.0) * np.where(d > .72, .40, 1.0); u, v = np.abs(x / S_ * 2 - 1), y / S_ * 2 - 1; Wt = Wt * np.where(np.hypot((u - EYE[0]) / .22, (v - EYE[1]) / .15) < 1, 2.6, 1.0) * np.where(np.hypot(u / .20, (v - .22) / .13) < 1, 2.6, 1.0); J, C, A, K = cells(S_, NN, S_ / 2 - .5, 4 * S_ + 8); X = np.zeros(len(J), np.int64); S = np.zeros(S_ * S_)
    for q in range(sweeps): n = fit(C, A, K, K_.ravel(), Wt.ravel(), X, S, g.permutation(len(J)), 4)
    if say_: print("хорд взято", int(X.sum()), "правок в последнем проходе", n, "средняя ошибка", round(float(np.sqrt((Wt.ravel() * (K_.ravel() - S) ** 2).mean())), 3), "нужно ниток на клетку до", round(float(K_.max()), 1))
    return J, X, S.reshape(S_, S_), T


@njit(cache=True, fastmath=True)
def threads(f, P, a, col, wide):
    """Нитки поверх доски: прямые со сглаженным краем, каждая чуть закрывает то, что под ней."""
    h, w = f.shape[:2]
    for q in range(len(P)):
        x0, y0, x1, y1 = P[q]; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy)
        if L < 1: continue
        if abs(dx) >= abs(dy):
            if dx < 0: x0, y0, x1, y1 = x1, y1, x0, y0; dx, dy = -dx, -dy
            s = dy / dx; m = wide / 2 * L / dx
            for x in range(max(0, int(math.ceil(x0 - .5))), min(w, int(math.floor(x1 - .5)) + 1)):
                y = y0 + s * (x + .5 - x0)
                for j in range(max(0, int(y - m - .5)), min(h, int(y + m + .5) + 1)):
                    c = min(j + 1.0, y + m) - max(float(j), y - m)
                    if c > 0:
                        c = min(1.0, c) * a[q]
                        for k in range(3): f[j, x, k] += (col[q, k] - f[j, x, k]) * c
        else:
            if dy < 0: x0, y0, x1, y1 = x1, y1, x0, y0; dx, dy = -dx, -dy
            s = dx / dy; m = wide / 2 * L / dy
            for y in range(max(0, int(math.ceil(y0 - .5))), min(h, int(math.floor(y1 - .5)) + 1)):
                x = x0 + s * (y + .5 - y0)
                for i in range(max(0, int(x - m - .5)), min(w, int(x + m + .5) + 1)):
                    c = min(i + 1.0, x + m) - max(float(i), x - m)
                    if c > 0:
                        c = min(1.0, c) * a[q]
                        for k in range(3): f[y, i, k] += (col[q, k] - f[y, i, k]) * c


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); DIST = np.hypot(xx + .5 - CX, yy + .5 - CY); INK = np.clip(RI + 6 - DIST + .5, 0, 1)[..., None]; BOARD = (np.array((18, 44, 84), np.float32) * (1 - .45 * (DIST / RI)[..., None].clip(0, 1) ** 2) + np.array((8, 6, 14), np.float32)) * INK


def speed_(t): return np.interp(t, [0, 1.2, 2.6, 5.0, 7.5, 10.0, 13.4, 14.5, 15.2, T1 - T0], [7.5, 12, 34, 84, 170, 420, 420, 100, 18, 7])


def sim(seed=1):
    J, X, S, T = solve(seed); q = trail(J, X, np.random.default_rng(int(seed))); real = q[:, 2] == 0; L = int(real.sum()); F = int(END * FPS); u = np.linspace(0, T1 - T0, 20001); r = speed_(u); lo, hi = 0.0, 5.0
    for _ in range(50):                                                              # медленный старт и финал — как есть, середина разгоняется ровно до нужного числа линий
        k = (lo + hi) / 2; z = np.where(r > 26, 26 + (r - 26) * k, r); c = np.r_[0, np.cumsum((z[1:] + z[:-1]) / 2 * np.diff(u))]; lo, hi = (k, hi) if c[-1] < L else (lo, k)
    tm = T0 + np.interp(np.arange(L + 1), c * L / c[-1], u); t0 = np.zeros(len(q)); t1 = np.zeros(len(q)); t0[real] = tm[:-1]; t1[real] = tm[1:]; i = 0
    for k in range(len(q)):
        if not real[k]: t0[k] = t1[k] = t1[k - 1] if k else T0                         # ход по ободу занимает миг
    rec = Rec(); [rec.shot(cnt=int((t1[real] <= f / FPS).sum())) for f in range(F)]; rec.save(36, path=q[real][:, :2], t0=t0[real], t1=t1[real]); print("линий", L, "ходов по ободу", int((~real).sum()), "быстрее всего линий в секунду", round(float(np.diff(np.searchsorted(tm, np.arange(0, T1, 1.0))).max())), "готово", round(float(tm[-1]), 2))


class Scene(Fast):
    NO = 36; ROWS = [[("1 BALL PULLS", WHITE)], [("1 THREAD.", WHITE)], [("WHO IS HIDING", WHITE)], [("INSIDE?", RED)]]; LABEL = "STRAIGHT LINES"; SIZE = 74; EVERY = 2

    def setup(s): s.A, s.B = NAIL[s.z["path"][:, 0]], NAIL[s.z["path"][:, 1]]; s.t0, s.t1 = s.z["t0"], s.z["t1"]; s.done = float(s.t1[-1]); s.last(s.done + 1.12, "A LION!")

    def eyes(s, f, u):
        """Два стеклянных шарика закатываются с краёв в глазницы, глаза открываются и смотрят по сторонам."""
        for k, side in enumerate((-1, 1)):
            v = (u - .06 - .28 * k) / .62
            if v <= 0: continue
            e = ease(v); q = np.array((CX + side * EYE[0] * RI, CY + EYE[1] * RI)); b = np.array((CX + side * 1.05 * RI, CY - .34 * RI)); p = b + (q - b) * e + np.array((0, 46.0)) * math.sin(math.pi * e) * (1 - e); r = 40.0; splat(f, p[:1], p[1:], np.array([r + 5]), np.array([[34, 16, 8]], np.float32)); splat(f, p[:1], p[1:], np.array([r]), np.array([[255, 168, 26]], np.float32)); o = ease((u - .06 - .28 * k - .60) / .14)
            if o > 0: z = u - 1.25; look = 11 * (math.sin(2 * math.pi * z / 1.5) if 0 < z < 1.5 else 0.0); a, c = p[0] + look, p[1] + 1; dot(f, a, c, 25 * o, np.array([104.0, 44, 4]), .55); dot(f, a, c, 18.5 * o, np.array([8.0, 6, 6])); dot(f, a - 8 * o, c - 9 * o, 6.5 * o, np.array([255.0, 255, 255]))

    def draw(s, f, i, t):
        f[:] = BOARD; n = int(np.searchsorted(s.t1, t, "right")); m = int(np.searchsorted(s.t0, t, "right")); A = s.A[:m].copy(); Q = s.B[:m].copy(); g = np.tile(GOLD, (m, 1)); a = np.full(m, ALPHA + .42 * math.exp(-m / 150))                # пока ниток мало, каждая видна ярче
        if m > n: k = (t - s.t0[n]) / max(1e-6, s.t1[n] - s.t0[n]); Q[n] = A[n] + (Q[n] - A[n]) * k
        e = np.exp(-np.maximum(0, t - s.t1[:m]) / .10); rate = max(1.0, float(m - np.searchsorted(s.t0, t - .10))) / 6; a += (.75 - ALPHA) * e / rate ** .8; g += (255 - g) * (e * .7)[:, None]
        if t > s.done:                                                                # блик по ниткам: свет проходит слева направо
            u = ((t - s.done) / 1.25) % 1; mid = ((A + Q) / 2 - (CX, CY)) @ np.array((.86, .5)) / RI; a += .16 * np.exp(-((mid - (-1.5 + 3 * u)) / .22) ** 2)
        threads(f, np.c_[A, Q], a, g, WIDE); circle(f, CX, CY, RI + 11, 11.0, np.array([214.0, 164, 104])); splat(f, NAIL[:, 0], NAIL[:, 1], np.full(NN, 3.6), np.full((NN, 3), 240, np.float32))
        s.eyes(f, t - s.done)
        if m and t < s.done + .4:
            p = Q[-1]; v = min(1.0, 1.6 / rate ** .5) if t < s.done else 1.0
            for k in (30.0, 22.0): dot(f, p[0], p[1], k, GOLD, .16 * v)
            dot(f, p[0], p[1], 13.5, np.array([255.0, 252, 240]), v)
        np.minimum(f, 255, out=f)


PAIRS = []
if __name__ == "__main__":
    if sys.argv[1:] == ["art"]:
        J, X, S, T = solve(); f = BOARD.copy(); q = np.repeat(np.arange(len(X)), X); P = np.c_[NAIL[J[q, 0]], NAIL[J[q, 1]]]; threads(f, P, np.full(len(P), ALPHA), np.tile(GOLD, (len(P), 1)), WIDE); a = f[50:1030, 830:1810]; b = cv2.resize(lion(), (980, 980))[..., None] * 255 * np.ones(3); cv2.imwrite("/tmp/claude-0/s/436718148641/scratchpad/wh/art.jpg", np.clip(np.hstack([a, b]), 0, 255).astype(np.uint8)[..., ::-1], [1, 82])
    else: main(SPEC, sim, Scene, PAIRS, __file__)
