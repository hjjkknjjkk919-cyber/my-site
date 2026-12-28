"""s2d07 №23 «Тысяча кругов, одна линия»: круги крутятся один на другом, последний держит огонёк и рисует. Что получится? Наш удильщик — и он оживает. Откуда: Flag Atlas JL_fpul40XI, 5:02–5:24 (200 кругов рисуют флаг одной линией).
Своё: кругов тысяча (ряд Фурье от настоящего контура героя обложки), перо — его собственный огонёк, в конце линия наливается цветом, рыба щёлкает зубами, а круги осыпаются.
python3 s7_circles.py sim | sheet [сек…] | ref <кадры> | render"""
import math, sys
import cv2
import numpy as np
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, burst, line, dot, circle, shine, hue_rgb, io
from numba import njit
import s7_angler as AF

AF.FH = 1190; AF.maps = njit(AF.maps.py_func)                                     # окно рыбы выше кадра: бахрома подбородка не режется снизу

SPEC = dict(tag="s7_circles", ref="Flag Atlas JL_fpul40XI, 200 кругов рисуют одной линией, 5:02–5:24")
N = 1000; Z, X0, Y0 = .775, 692.0, 62.0; T0, T1, END = .25, 13.6, 19.8; JAW = 5.0; BITE = (15.35, 16.75, 18.15)                 # рисует с T0 до T1; щелчки зубов


def hero(jaw, t, sway=0.0, big=[None]):
    """Герой обложки на чёрном в размере сцены."""
    if big[0] is None: big[0] = AF.Fish()
    g = np.zeros((1240, 1920, 3), np.float32); big[0].back(g, jaw, t); big[0].front(g, jaw, t, sway); return cv2.resize(g, None, fx=Z, fy=Z, interpolation=cv2.INTER_AREA)


def outline():
    """Маска героя и его контур одной линией, по длине равномерно; начало — у хвоста снизу."""
    f = AF.Fish(); A = []
    for bg in (0.0, 255.0): g = np.full((1240, 1920, 3), bg, np.float32); f.back(g, JAW, 0.0); f.front(g, JAW, 0.0, 0.0); A.append(cv2.resize(g, None, fx=Z, fy=Z, interpolation=cv2.INTER_AREA))
    al = np.clip(1 - (A[1] - A[0]).mean(2) / 255, 0, 1); m = cv2.resize((al > .5).astype(np.uint8), None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); P = max(c, key=len)[:, 0].astype(float) / 2
    k = np.exp(-(np.arange(-6, 7) / 2.6) ** 2); k /= k.sum(); P = np.stack([np.convolve(np.r_[P[-6:, a], P[:, a], P[:6, a]], k, "valid") for a in (0, 1)], 1); P = np.r_[P, P[:1]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, s[-1], 8193)[:-1]; P = np.c_[np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])]; a = int(np.argmin(np.hypot(P[:, 0] - .225 * 1920 * Z, P[:, 1] - .93 * 1080 * Z)))
    P = np.roll(P, -a, 0); cx, cy = P.mean(0); area = .5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    if area < 0: P = np.roll(P[::-1], 1, 0)                                       # по часовой: сначала хвост, потом спина, удочка, зубы, брюхо
    return P + (X0, Y0), al, float(s[-1])


def sim():
    P, al, length = outline(); z = P[:, 0] + 1j * P[:, 1]; C = np.fft.fft(z) / len(z); k = np.fft.fftfreq(len(z), 1 / len(z)).astype(int); on = (np.abs(k) <= N // 2) & (k != 0); K_, C_ = k[on], C[on]; o = np.argsort(-np.abs(C_)); K_, C_ = K_[o], C_[o]; t = np.arange(len(z)) / len(z); Q = np.full(len(z), C[0]); 
    for a, b in zip(K_, C_): Q = Q + b * np.exp(2j * np.pi * a * t)
    e = np.abs(Q - z); n = int(END * FPS); rec = Rec(); u = np.clip((np.arange(n) / FPS - T0) / (T1 - T0), 0, 1); [rec.shot(cnt=int(math.floor(100 * v + 1e-6))) for v in u]; print("линия", round(length), "px; кругов", len(K_), "ошибка рисунка: средняя", round(float(e.mean()), 2), "худшая", round(float(e.max()), 1), "px; рамка", P.min(0).round().tolist(), P.max(0).round().tolist()); rec.save(23, P=np.c_[Q.real, Q.imag], K=K_, C=np.c_[C_.real, C_.imag], c0=np.array([C[0].real, C[0].imag]), mask=(al * 255).astype(np.uint8))


class Scene(Fast):
    NO = 23; ROWS = [[("1,000 CIRCLES,", WHITE)], [("1 LINE.", WHITE)], [("WHAT WILL", WHITE)], [("THEY DRAW?", RED)]]; LABEL = "DRAWN, %"; SIZE = 82; EVERY = 3

    def setup(s):
        z = s.z; s.P, s.K, s.C, s.c0 = z["P"], z["K"].astype(float), z["C"][:, 0] + 1j * z["C"][:, 1], z["c0"][0] + 1j * z["c0"][1]; m = (z["mask"] > 110).astype(np.uint8); s.D = cv2.distanceTransform(m, cv2.DIST_L2, 5); s.last(T1 + .10, "ANGLERFISH!"); s.col = np.array([hue_rgb(v) for v in (np.arange(64) * .031 + .52) % 1.0], float)

    def arms(s, u):
        """Центры кругов при доле пути u → точки (первая — середина рисунка, последняя — перо)."""
        q = np.r_[s.c0, s.c0 + np.cumsum(s.C * np.exp(2j * np.pi * s.K * u))]; return np.c_[q.real, q.imag]

    def jaw(s, t):
        """Пасть: дышит, а в миг щелчка захлопывается."""
        j = JAW + 1.2 * math.sin(2.2 * (t - T1)) * min(1.0, max(0.0, t - T1))
        for b in BITE:
            u = t - b
            if -.55 < u < 0: j += (-5.0 - JAW * .2) * math.sin(math.pi * min(1.0, (u + .55) / .55) / 2) * (1 if u < -.09 else -u / .09) + (0 if u < -.09 else 21.5 * (1 + u / .09))
            elif 0 <= u < .60: j += 21.5 * (1 - io(min(1.0, max(0.0, u - .10) / .5)))
        return float(np.clip(j, 0, 24))

    def draw(s, f, i, t):
        u = min(1.0, max(0.0, (t - T0) / (T1 - T0))); k = int(u * len(s.P)); live = t - T1
        if live > 0:                                                             # линия замкнулась: рыба наливается цветом от контура внутрь
            g = hero(s.jaw(t), live, 2.2 * math.sin(1.9 * live) * min(1.0, live)); h, w = g.shape[:2]; x, y = int(X0), int(Y0); r = np.clip((live * 430 - s.D) / 26, 0, 1)[:, :, None] if live < .75 else 1.0; g = g * r; a = f[y:y + h, x:x + w]; g = g[:a.shape[0], :a.shape[1]]; np.maximum(a, g, out=a)
        fade = 1.0 if live < 0 else max(0.0, 1 - max(0.0, live - .35) / .5)
        if k > 2 and fade > 0:
            Q = s.P[:k:2] if k < len(s.P) else np.r_[s.P[::2], s.P[:1]]; c = (90, 226, 255); fl = max(0.0, 1 - abs(live - .08) / .25) if live > -.2 else 0.0; line(f, Q, 13, c, .16 * fade + .25 * fl); line(f, Q, 5.0, tuple(int(v + (255 - v) * fl) for v in c), fade); n = 220; line(f, s.P[max(0, k - n):k], 6.5, (255, 246, 190), fade if live < 0 else 0.0, a0=0.0)
        A = s.arms(u); rad = np.abs(s.C); m = 64
        if live < 0:
            e = min(1.0, .35 + t / .4)
            for j in range(m - 1, -1, -1):
                if rad[j] > 1.2: circle(f, A[j, 0], A[j, 1], rad[j], 3.6 if j < 6 else 2.4, s.col[j], (.90 if j < 10 else .66) * e, .16 if j < 6 else 0.0)
            line(f, A[:m + 1], 3.6, (236, 240, 250), .92 * e); dot(f, A[0, 0], A[0, 1], 6, WHITE, e)
            for j in range(1, 26): dot(f, A[j, 0], A[j, 1], max(2.0, 4.5 - .1 * j), s.col[j], e)
            x, y = A[-1]; shine(f, x, y, 78.0, np.array([255, 206, 84.0]), .62); shine(f, x, y, 30.0, np.array([255, 240, 190.0]), .8); dot(f, x, y, 9.5, (255, 244, 200)); dot(f, x, y, 6, WHITE)
        else:                                                                    # круги осыпаются
            rg = np.random.default_rng(9)
            for j in range(m):
                vx, vy, d = rg.uniform(-190, 190), rg.uniform(-420, -60), .010 * j; q = live - d
                if q <= 0 or q > 1.9: q = max(0.0, q)
                x, y = A[j, 0] + vx * q, A[j, 1] + vy * q + 950 * q * q
                if y - rad[j] < H + 10 and rad[j] > 1.2: circle(f, x, y, rad[j], 3.4 if j < 6 else 2.4, s.col[j], .8 * max(0.0, 1 - q / 1.9), 0.0)
        for b in BITE:
            v = t - b
            if 0 <= v < .5: x, y = X0 + 1290 * Z, Y0 + 600 * Z; rings(f, x, y, v, 150, WHITE, .4, 7); burst(f, x, y, v, int(b * 10), 16, 520, [(255, 240, 200), (255, 206, 84), (255, 255, 255)], .45, 4, 700)


PAIRS = [(306, .30), (316, .74)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 500)
