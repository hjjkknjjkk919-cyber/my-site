"""s2d04 №11 «Две точки»: все вылетают из одной точки в разные стороны, а встречаются всегда в другой — и каждый раз их вдвое больше. Откуда: «Лазерный меч» 50qIQSMSgnk, 11-я механика, 4:44–5:12 (второй пример — «Крокодил», там же ×4).
С кадров снято: эллипс с наклоном 36°, фокусы отмечены колечками, шарик летит из нижнего фокуса, отражается от стенки и приходит точно во второй за 1,7 с; тут же разлетаются новые, равномерно по кругу; когда их сотни — видно волну-линзу;
хвосты тают за 0,3 с, в точке встречи вспыхивает кольцо. Своё: удвоение 1 → 4 096, огненные цвета, искры на стенке, шаг чуть ускоряется, звук сердца и искр. Геометрия точная: путь до стенки и до второго фокуса у всех один и тот же (2a)."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_11", ref="scratchpad/refv/50qIQSMSgnk")
AA, CF = 548.0, 416.0; BB = math.sqrt(AA * AA - CF * CF); TILT = math.radians(-36); NP = 13; T_ = np.linspace(1.60, 1.30, NP); AT = np.r_[0, np.cumsum(T_)] - .12
FO = np.array([[CX - CF * math.cos(TILT), CY - CF * math.sin(TILT)], [CX + CF * math.cos(TILT), CY + CF * math.sin(TILT)]])
PAL = np.array([(255, 226, 120), (255, 168, 48), (255, 92, 52), (255, 54, 120), (198, 74, 255)], float)


def fan(k):
    """Залёт k: 2^k шаров, направления равномерно; угол отсчитан от оси к другой точке. Возвращает угол, путь до стенки, точку стенки."""
    n = 2 ** k; a = 2 * np.pi * (np.arange(n) + .5) / n + (1.35 - np.pi if k == 0 else .27 * k); a = (a + np.pi) % (2 * np.pi) - np.pi; r = BB * BB / (AA - CF * np.cos(a)); d = TILT + (0 if k % 2 == 0 else np.pi) + a; F = FO[k % 2]; return a, r, np.c_[F[0] + r * np.cos(d), F[1] + r * np.sin(d)], np.c_[np.cos(d), np.sin(d)]


def paint(a): u = np.abs(a) / np.pi * (len(PAL) - 1); i = np.minimum(len(PAL) - 2, u.astype(int)); return PAL[i] + (PAL[i + 1] - PAL[i]) * (u - i)[:, None]


def sim():
    n = int((AT[-1] + .55) * FPS); hit = []
    for k in range(NP): a, r, w, _ = fan(k); hit.append(np.c_[AT[k] + r / (2 * AA) * T_[k], w, np.full(len(a), k), np.full(len(a), len(a))])
    np.savez(OUT / "s11.npz", cnt=2.0 ** np.clip(np.searchsorted(AT[1:-1], np.arange(n) / FPS, "right"), 0, NP - 1), hits=np.concatenate(hit), at=AT); print("кадров", n, "=", round(n / FPS, 2), "встречи", AT[1:].round(2))


@njit(cache=True)
def trails(dst, F0, F1, U, R, W_, C, s1, back, amp, two):
    """Хвосты: свет вдоль пройденного пути, тает к концу; точный излом у стенки."""
    ds = 1.5; M = int(back / ds)
    for j in range(len(R)):
        r = R[j]; ex, ey = (F1[0] - W_[j, 0]) / (two - r), (F1[1] - W_[j, 1]) / (two - r)
        for q in range(M):
            s = s1 - (q + .5) * ds
            if s < 0: break
            if s > two: continue
            if s < r: x, y = F0[0] + U[j, 0] * s, F0[1] + U[j, 1] * s
            else: x, y = W_[j, 0] + ex * (s - r), W_[j, 1] + ey * (s - r)
            k = amp * (1 - q / M) ** 2; x -= .5; y -= .5; ix, iy = int(math.floor(x)), int(math.floor(y)); fx, fy = x - ix, y - iy
            if ix < 0 or iy < 0 or ix + 1 >= dst.shape[1] or iy + 1 >= dst.shape[0]: continue
            for c in range(3): v = C[j, c] * k; dst[iy, ix, c] += v * (1 - fx) * (1 - fy); dst[iy, ix + 1, c] += v * fx * (1 - fy); dst[iy + 1, ix, c] += v * (1 - fx) * fy; dst[iy + 1, ix + 1, c] += v * fx * fy


@njit(cache=True)
def oval(dst, a, b, tilt, w, glow, gw):
    """Белый эллипс: расстояние до линии через градиент (на ширине линии точное)."""
    ct, st = math.cos(tilt), math.sin(tilt)
    for y in range(dst.shape[0]):
        for x in range(700, dst.shape[1]):
            dx, dy = x + .5 - CX, y + .5 - CY; u, v = dx * ct + dy * st, -dx * st + dy * ct; q = math.sqrt((u / a) ** 2 + (v / b) ** 2)
            if q < .7 or q > 1.3: continue
            g = math.sqrt((u / (a * a)) ** 2 + (v / (b * b)) ** 2) / q; d = (q - 1) / g
            if -1 < d < w + gw: mixp(dst, y, x, 255, 255, 255, cl(d + .5) * cl(w - d + .5) + (glow * (1 - (d - w) / gw) ** 2 if d > w else 0.0))


class Scene(Fast):
    NO = 11; LABEL = "BALLS"; ROWS = [[("THEY ALL START", WHITE)], [("AT", WHITE), ("ONE POINT.", RED)], [("WHERE WILL", WHITE)], [("THEY", WHITE), ("MEET?", RED)]]

    def setup(s):
        s.fans = [fan(k) for k in range(NP)]; s.col = [paint(q[0]) for q in s.fans]; s.ov = [np.zeros((H, W, 3), np.float32) for _ in range(2)]; oval(s.ov[0], AA, BB, TILT, 8.0, .20, 22.0); oval(s.ov[1], AA, BB, TILT, 11.0, .62, 46.0); s.last(AT[-1], "SAME POINT")

    def way(s, k, w):
        a, r, W_, U = s.fans[k]; F0, F1 = FO[k % 2], FO[1 - k % 2]; w = min(w, 2 * AA); q = (w - r) / (2 * AA - r); return np.where((w < r)[:, None], F0 + U * w, W_ + (F1 - W_) * q[:, None])

    def draw(s, f, i, t):
        k = min(NP, int(np.searchsorted(AT, t, "right")) - 1); u = t - AT[k]; beat = math.exp(-u / .16) if k else 0.0; f += s.ov[0] + (s.ov[1] - s.ov[0]) * beat
        for q in range(2): on = q == 1 - k % 2 and k < NP; dot(f, *FO[q], 12 + (3 * math.sin(t * 9) if on else 0), (255, 214, 120) if on else (120, 124, 140), 1.0, 8.5)
        for j in (k - 1, k):
            if not 0 <= j < NP or (j == k - 1 and u > .50): continue
            a, r, W_, U = s.fans[j]; n = len(a); v = 2 * AA / T_[j]; w = (t - AT[j]) * v; c = s.col[j]; rb = max(2.7, 27 * n ** -.30); F0, F1 = FO[j % 2], FO[1 - j % 2]
            if n <= 64:
                for g in range(26, 0, -1):
                    b = w - g * v * .011
                    if 0 < b <= 2 * AA: p = s.way(j, b); disc(f, p[:, 0], p[:, 1], np.zeros(n), np.full(n, rb * (.88 - .024 * g)), c * .9, np.full(n, .20 * (1 - g / 27) ** 1.3))
            else: trails(f, F0, F1, U, r, W_, c, w, v * .52, 1.8 * min(1.0, (110 / n) ** .68), 2 * AA)
            h = t - (AT[j] + r / v); m = (h > 0) & (h < .15)
            if m.any():
                for x, y, e, g in zip(W_[m, 0][:: 1 + n // 700], W_[m, 1][:: 1 + n // 700], h[m][:: 1 + n // 700], c[m][:: 1 + n // 700]): shine(f, x, y, 34, g, (.9 if n < 32 else .9 * (32 / n) ** .55) * (1 - e / .15) ** 2)
            if j == k: p = s.way(j, w); (splat(f, p[:, 0], p[:, 1], np.full(n, rb), c.astype(np.float32)) if rb > 4 else disc(f, p[:, 0], p[:, 1], np.zeros(n), np.full(n, rb), np.minimum(255, c * .75 + 64), np.full(n, .92)))
        if k and u < .5:                                                        # встреча: вспышка и кольцо в этой точке
            x, y = FO[k % 2]; e = 1 - math.exp(-u / .13); g = .55 + .45 * k / NP; shine(f, x, y, 120 + 190 * g, np.array([255., 200, 110]), 1.5 * g * math.exp(-u / .09)); dot(f, x, y, 20 + 120 * g * e, (255, 214, 130), .95 * cl(1 - u / .36), max(0.0, 20 + 120 * g * e - 6))
        if k == NP: r = 30 + 9 * math.sin(u * 30) * math.exp(-u / .2); shine(f, *FO[k % 2], 170, np.array([255., 190, 90]), .8); ball(f, *FO[k % 2], r, (255, 226, 130))


if __name__ == "__main__": main(SPEC, sim, Scene, ((284.8, .35), (286.3, 1.65), (291.5, 6.1), (295.5, 9.9), (306.4, 15.4), (308.0, 16.6)), __file__)
