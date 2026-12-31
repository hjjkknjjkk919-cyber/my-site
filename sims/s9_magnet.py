"""s2d09 «Опилки»: 10,000 железных опилок лежат как попало. Каждый новый магнит — и все разом поворачиваются вдоль его поля.
Настоящее: опилка — маленькая стрелка, поле крутит её вдоль себя тем быстрее, чем сильнее поле; трение гасит качание. Своё: счёт тех, кто уже встал в линию; в конце шесть магнитов шестиугольником крутят весь узор.
python3 s9_magnet.py sim | sheet | render"""
import math
import numpy as np
from numba import njit
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, W, WHITE, RED, Fast, Rec, Log, main, segs, hues, io, dot, rings, shape, say

SPEC = dict(tag="s9_magnet", idea="слова пользователя 31.12 «линии на обложку»; школьный опыт с магнитом")
N = 10000; X0, X1, Y0, Y1 = 762.0, 1916.0, 4.0, 1076.0; CX, CY = 1339.0, 540.0; RM = 34.0; HEX = 262.0
DROP = [(.55, 0.0, 0.0), (4.1, -300.0, 0.0), (4.1, 300.0, 0.0), (7.7, None, None)]      # когда падает магнит и куда (от середины); потом шестеро шестиугольником


def poses(F):
    """Где магниты и куда смотрит их север в каждый миг: x, y, угол, сила."""
    M = np.zeros((F, 6, 4)); t = np.arange(F) / FPS; a6 = np.arange(6) * np.pi / 3
    def fall(k, t0, x, y, a, t1):                                                  # упал сверху, лёг, а в t1 его убрали
        u = np.clip((t - t0) / .30, 0, 1); on = (t >= t0) & (t < t1); M[on, k, 0] = CX + x; M[on, k, 1] = (CY + y - 760 * (1 - u ** 2))[on]; M[on, k, 2] = a; M[on, k, 3] = 1
    fall(0, .55, 0, 0, 0.0, 4.0); fall(0, 4.1, -300, 0, 0.0, 7.6); fall(1, 4.25, 300, 0, np.pi, 7.6)
    for k in range(6): fall(k, 7.7 + .13 * k, HEX * math.cos(a6[k]), HEX * math.sin(a6[k]), 0.0, 99)
    stop = 1 - io((t - 17.7) / .45); s = np.cumsum((1 - np.exp(-np.clip(t - 10.4, 0, None) / 1.1)) * stop) / FPS      # раскрутились, а в конце разом встали — и вся толпа опилок ложится в линии
    for k in range(6): q = t >= 7.7; M[q, k, 2] = (a6[k] + .95 * s)[q]
    z = np.clip(t - 13.8, 0, None); ph = np.cumsum(.62 * (1 - np.exp(-z / 1.2)) * stop) / FPS; r = HEX * (1 - .42 * np.sin(np.pi * np.clip(z / 4.2, 0, 1)) ** 2); m = t >= 13.8      # потом весь шестиугольник поворачивается, сжимается и расходится
    for k in range(6): M[m, k, 0] = (CX + r * np.cos(a6[k] + ph))[m]; M[m, k, 1] = (CY + r * np.sin(a6[k] + ph))[m]
    sp = (t > 1.75) & (t < 4.0); M[sp, 0, 2] = 2.2 * np.maximum(0, t[sp] - 1.75) ** 1.5      # первый магнит поворачивается сам на месте
    return M


@njit(cache=True)
def play(P, A0, M, fps=60, sub=6):
    """Опилка — палочка без знака: момент ~ B² sin 2Δ, вязкое трение; слабое поле не сдвинет (сухое трение)."""
    F, n = len(M), len(P); O = np.zeros((F, n), np.float32); G = np.zeros((F, n), np.float32); C = np.zeros(F); A = A0.copy(); w = np.zeros(n); h = 1.0 / fps / sub
    for f in range(F):
        c = 0; live = False
        for k in range(6): live = live or M[f, k, 3] > 0
        for i in range(n):
            bx = by = 0.0
            for k in range(6):
                if M[f, k, 3] <= 0: continue
                ca, sa = math.cos(M[f, k, 2]) * 30.0, math.sin(M[f, k, 2]) * 30.0
                for s in (1.0, -1.0): dx, dy = P[i, 0] - M[f, k, 0] - s * ca, P[i, 1] - M[f, k, 1] - s * sa; d2 = dx * dx + dy * dy + 160.0; bx += s * dx / d2; by += s * dy / d2
            b = math.hypot(bx, by); B = min(b * 900.0, 3.2); th = math.atan2(by, bx) if b > 0 else 0.0
            for _ in range(sub):
                q = B * B * 150.0 * math.sin(2 * (th - A[i])) if b > 0 else 0.0
                if abs(q) < 1.2 and abs(w[i]) < .05: w[i] = 0.0; continue
                w[i] = (w[i] + q * h) * (1 - 9.0 * h); A[i] += w[i] * h
            d = (A[i] - th + math.pi / 2) % math.pi - math.pi / 2; c += b > 0 and live and abs(d) < .30; O[f, i] = A[i]; G[f, i] = min(1.0, abs(w[i]) / 9.0)
        C[f] = c
    return O, G, C


def sim(seed=5, sec=20.4):
    q = np.random.default_rng(int(seed)); nx = int(round(math.sqrt(N * (X1 - X0) / (Y1 - Y0)))); ny = -(-N // nx); gx, gy = np.meshgrid(np.arange(nx), np.arange(ny)); P = np.stack([X0 + (gx.ravel() + .5) * (X1 - X0) / nx, Y0 + (gy.ravel() + .5) * (Y1 - Y0) / ny], 1); P = P[np.sort(q.permutation(len(P))[:N])] + q.uniform(-5.2, 5.2, (N, 2))
    F = int(sec * FPS); M = poses(F); O, G, C = play(P, q.uniform(0, np.pi, N), M); L = Log(); [L(t + .30, 0, x, v, k) for t, x, v, k in ((.55, CX, 1, 0), (4.1, CX - 300, 1, 1), (4.25, CX + 300, 1, 2))]; [L(7.7 + .13 * k + .30, 0, CX + HEX * math.cos(k * math.pi / 3), .9, 3 + k) for k in range(6)]; L(4.0, 1, CX); L(7.6, 1, CX); L(18.05, 2, CX)
    g = G.mean(1); print("в линии:", [int(C[int(t * 60)]) for t in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 18, 20)]); rec = Rec(); [rec.shot(cnt=c) for c in np.convolve(np.pad(C, 45, mode="edge"), np.hanning(93)[1:-1] / np.hanning(93)[1:-1].sum(), "valid")]; rec.save(4, P=P.astype(np.float32), A=O, G=(G * 255).astype(np.uint8), M=M, g=g, ev=L.arr())


class Scene(Fast):
    NO = 4; ROWS = [[("10,000", YELLOW_ := (255, 219, 71)), (" BITS OF IRON", WHITE)], [("NO RULES, NO ORDER", WHITE)], [("NOW DROP", WHITE)], [("ONE MAGNET", RED)]]; LABEL = "IN LINE"; SIZE = 74; EVERY = 3

    def setup(s): s.P = s.z["P"].astype(float); s.L = 8.2; s.last(18.9, "PERFECT ORDER!")

    def draw(s, f, i, t):
        a = s.z["A"][i].astype(float); g = s.z["G"][i] / 255.0; c, d = s.L * np.cos(a), s.L * np.sin(a); C = hues(a / np.pi); segs(f, np.stack([s.P[:, 0] - c, s.P[:, 1] - d, s.P[:, 0] + c, s.P[:, 1] + d], 1), 4.0, C + (255 - C) * (.55 * g)[:, None], .92)
        for x, y, an, on in s.z["M"][i]:
            if on: ball2(f, x, y, an)
        for e in s.z["ev"]:
            if e[1] == 0: rings(f, e[2], CY if e[4] < 3 else CY + HEX * math.sin((e[4] - 3) * math.pi / 3), t - e[0], 300, sec=.6, w=7)


def ball2(f, x, y, a):
    """Шар-магнит: красная половина — север, синяя — юг."""
    dot(f, x, y, RM + 7, (0, 0, 0)); t = np.linspace(-np.pi / 2, np.pi / 2, 28); [shape(f, np.stack([x + RM * np.cos(t + a + s), y + RM * np.sin(t + a + s)], 1), c, c2) for s, c, c2 in ((0, (255, 84, 84), (214, 34, 44)), (np.pi, (84, 156, 255), (34, 92, 220)))]; dot(f, x, y, RM + 3, WHITE, 1, RM - 1); dot(f, x - RM * .34, y - RM * .40, RM * .20, WHITE, .75)
    [say(f, w, x + s * RM * .50 * math.cos(a), y + s * RM * .50 * math.sin(a), 27, WHITE) for w, s in (("N", 1), ("S", -1))]


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
