"""s2d09 «Таблица кругов»: колёса сверху водят шар влево-вправо, колёса слева вверх-вниз, вместе они рисуют 64 фигуры Лиссажу. Скорости колёс 1…8; фигура замыкается через 1/НОД оборота, все 64 — ровно к концу круга.
python3 s9_table.py sim | sheet | render"""
import math
import numpy as np
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, MX, WHITE, RED, Fast, Rec, Log, main, segs, hues, io, dot, rings, splat, shine

SPEC = dict(tag="s9_table", idea="таблица Лиссажу: два колеса водят один шар; слова пользователя «линии»")
N = 8; CEL = 117.0; X0, Y0 = MX - 4.5 * CEL + 6, 18.0; RD = 47.0; T0, T1, END = .1, 14.2, 18.2; M = 900; YEL = (255, 219, 71)
cx = lambda k: X0 + CEL * (k + .5); cy = lambda k: Y0 + CEL * (k + .5)


def turn(t): u = np.clip((t - T0) / (T1 - T0), 0, 1); return u ** 1.18 if np.ndim(t) == 0 else u ** 1.18


def sim():
    G = np.array([[math.gcd(a, b) for b in range(1, N + 1)] for a in range(1, N + 1)]); F = int(END * FPS); L = Log(); rec = Rec(); done = np.sort((1 / G).ravel()); inv = lambda u: T0 + (T1 - T0) * u ** (1 / 1.18)
    for f in range(F): rec.shot(cnt=int((done <= turn(f / FPS) + 1e-9).sum()))
    [L(inv(1 / G[a, b]), 0, cx(a + 1), 1, a * 8 + b) for a in range(N) for b in range(N)]; [L(inv((k + .0) / (a + 1)), 1, cx(a + 1), 1, a) for a in range(N) for k in range(a + 1)]; rec.save(25, ev=L.arr())


class Scene(Fast):
    NO = 25; ROWS = [[("2 WHEELS", YEL)], [("MOVE EACH BALL.", WHITE)], [("WHAT WILL", WHITE)], [("64 BALLS DRAW?", RED)]]; LABEL = "FINISHED"; SIZE = 82; EVERY = 1

    def setup(s): s.last(T1, "ALL 64 AT ONCE!"); s.th = np.linspace(0, 1, M + 1); s.C = hues(np.array([[((a + b) / (2 * N - 1) * .92) for b in range(N)] for a in range(N)]).ravel()).reshape(N, N, 3); s.W1 = hues(np.arange(N) / (2 * N - 1) * .92); s.bg = np.zeros((1080, 1920, 3), np.float32); K_ = tint(s.C.reshape(-1, 3), 62, .36).reshape(N, N, 3); [box(s.bg, cx(p + 1), cy(q + 1), CEL / 2 - 4, CEL / 2 - 4, 12, K_[p, q]) for p in range(N) for q in range(N)]

    def draw(s, f, i, t):
        f += s.bg; u = float(turn(t)); e = t - T1; v = u if e < 0 else 1 + .20 * e + .05 * e * e; w = 2 * np.pi * s.th; m = int(u * M); k = np.arange(1, N + 1); ang = 2 * np.pi * v * k - np.pi / 2; bx, by = np.cos(ang) * RD, np.sin(ang) * RD; fl = max(0.0, 1 - e / .6) if e > 0 else 0.0
        segs(f, np.concatenate([np.stack([cx(k) + bx, cy(0) + by, cx(k) + bx, np.full(N, cy(N) + RD)], 1), np.stack([cx(0) + bx, cy(k) + by, np.full(N, cx(N) + RD), cy(k) + by], 1)]), 1.8, (120, 128, 150), .50)
        a = np.linspace(0, 2 * np.pi, 61); R_ = np.stack([RD * np.cos(a), RD * np.sin(a)], 1); S, C = [], []
        for j in range(N):
            for x, y in ((cx(j + 1), cy(0)), (cx(0), cy(j + 1))): S.append(np.hstack([R_[:-1] + (x, y), R_[1:] + (x, y)])); C.append(np.tile(s.W1[j] * .8, (60, 1)))
        segs(f, np.concatenate(S), 3.2, np.concatenate(C)); S, W_, C = [], [], []
        for p in range(N):
            for q in range(N):
                X = cx(p + 1) + RD * np.cos(w[: m + 1] * (p + 1) - np.pi / 2); Y = cy(q + 1) + RD * np.sin(w[: m + 1] * (q + 1) - np.pi / 2); g = math.gcd(p + 1, q + 1); z = min(m, M // g + 2); fr = np.exp(-(m - np.arange(m)) / 26.0)[:z] if e < 0 else np.full(z, fl); S.append(np.stack([X[:-1], Y[:-1], X[1:], Y[1:]], 1)[:z]); W_.append(3.4 + 1.7 * fr); C.append(s.C[p, q] + (255 - s.C[p, q]) * (.55 * fr)[:, None])
        if m: segs(f, np.concatenate(S), np.concatenate(W_), np.concatenate(C))
        P, Q = np.meshgrid(k, k, indexing="ij"); x, y = (cx(P) + bx[P - 1]).ravel(), (cy(Q) + by[Q - 1]).ravel(); splat(f, x, y, np.full(64, 8.2), np.full((64, 3), 250.0)); x, y = np.r_[cx(k) + bx, cx(0) + bx], np.r_[cy(0) + by, cy(k) + by]; splat(f, x, y, np.full(16, 10.5), np.full((16, 3), 250.0))
        if e > 0: [rings(f, cx(p), cy(q), e - .018 * (p + q), 74, WHITE, .4, 5) for p in k for q in k]


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
