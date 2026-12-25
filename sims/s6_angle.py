"""s2d06 №17 «Подсолнух»: семечки встают без щелей только при одном угле — 137,5°. Откуда: tooba 9rIpGvxLe84, 17-я механика, 6:16–6:41 («Only ONE angle fits PERFECTLY»).
С кадров снято: круг из точек, угол медленно ползёт 134,7° → 137,5°, рукава спирали закручиваются и пропадают, счёт — градусы. Своё: настоящий подсолнух растёт из середины, начинаем с 90° (крест), дальше 120°, 135°, семечек всё больше; когда угол найден, раскрываются лепестки, а цветок продолжает расти и поворачивается, как к солнцу.
Правило цветка: каждое новое семечко повёрнуто на один и тот же угол от прошлого и отодвинуто на √n.
python3 s6_angle.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, Fast, Rec, main, circle, ease, cl, mixp

SPEC = dict(tag="s6_angle", ref="tooba 9rIpGvxLe84, «Only ONE angle fits PERFECTLY», 6:16–6:41")
C0 = np.array([1235.0, 540.0]); RI = 486.0; N = 900; RS = 336.0; GOLD = 137.50776; END = 17.0; DUR = 19.4; NP = 34
KEY = [(0, 90.0), (.62, 90.0), (3.2, 108.0), (5.2, 120.0), (5.9, 120.0), (8.2, 129.0), (10.2, 135.0), (10.9, 135.0), (12.9, 136.6), (14.8, 137.25), (16.3, 137.46), (END, GOLD), (99, GOLD)]
GROW = [(0, 1.4), (.62, 19), (.9, 20), (3.2, 25), (5.9, 34), (8.2, 46), (10.2, 72), (10.9, 104), (12.9, 420), (14.8, 720), (16.3, N), (END, N + 30), (DUR, N + 190)]; TURN = math.radians(30)


def sim():
    from scipy.interpolate import PchipInterpolator as Pc
    a = Pc(*np.array(KEY).T); g = Pc(*np.array(GROW).T); rec = Rec(); A, G = [], []
    for i in range(int(DUR * FPS)): t = i / FPS; A.append(float(a(t))); G.append(float(g(t))); rec.shot(cnt=int(round(A[-1] * 100)))
    A, G = np.array(A), np.array(G); v = np.abs(np.gradient(A)) * G * math.pi / 180 * RS; print("крайнее семечко, самое быстрое:", round(float(v.max())), "px за кадр в", round(float(v.argmax() / FPS), 1), "с"); rec.save(17, a=A, g=G, end=END)


@njit(cache=True)
def seeds(dst, X, Y, L, Wd, T, C, S):
    """Семечко — капля остриём к середине, с белыми полосками."""
    for i in range(len(X)):
        l, w = L[i], Wd[i]
        if l < .6: continue
        c, s = math.cos(T[i]), math.sin(T[i])
        for y in range(max(0, int(Y[i] - l - 2)), min(dst.shape[0], int(Y[i] + l + 3))):
            for x in range(max(0, int(X[i] - l - 2)), min(dst.shape[1], int(X[i] + l + 3))):
                dx, dy = x + .5 - X[i], y + .5 - Y[i]; u, v = (dx * c + dy * s) / l, (-dx * s + dy * c) / w; b = 1 - .30 * (1 - u) * .5 * 1.3; d = math.hypot(u, v / max(.35, b)); a = cl((1 - d) * w * .92 + .5)
                if a <= 0: continue
                q = 1.0 - .50 * cl((d - .52) / .48); z = cl(1 - abs(abs(v) - .36) / .17) * cl((.72 - abs(u)) / .2) * S[i]; h = .30 * cl(1 - math.hypot(u - .30, v + .34) / .42); mixp(dst, y, x, min(255.0, C[i, 0] * q + 255 * h + (236 - C[i, 0] * q) * z), min(255.0, C[i, 1] * q + 255 * h + (228 - C[i, 1] * q) * z), min(255.0, C[i, 2] * q + 255 * h + (206 - C[i, 2] * q) * z), a)


@njit(cache=True)
def petals(dst, n, r0, L, wd, ph, K, dark):
    """Лепестки: веером вокруг корзинки, каждый со своей долей раскрытия K."""
    for y in range(20, 1062):
        for x in range(716, 1756):
            dx, dy = x + .5 - 1235.0, y + .5 - 540.0; r = math.hypot(dx, dy)
            if r < r0 - 24 or r > r0 + L + 4: continue
            th = math.atan2(dy, dx); g = 2 * math.pi / n; k0 = math.floor((th - ph) / g + .5)
            for o in (-1, 1, 0):
                k = int(k0 + o) % n; q = K[k]
                if q <= .01: continue
                e = th - ph - (k0 + o) * g; u = (r * math.cos(e) - (r0 - 24)) / ((L + 24) * q); v = r * math.sin(e)
                if u <= 0 or u >= 1: continue
                w = wd * math.sin(math.pi * u ** .78) ** .8 * (.35 + .65 * q); a = cl(w - abs(v) + .5)
                if a <= 0: continue
                m = 1 - .34 * cl(1 - abs(v) / 2.2) * (1 - u) - .42 * cl(1 - (w - abs(v)) / 3.0); m *= dark * (.80 + .20 * u); mixp(dst, y, x, 255 * m, (214 - 62 * (1 - u)) * m, 34 * m, a)


class Scene(Fast):
    NO = 17; ROWS = [[("ONE ANGLE", RED)], [("BUILDS EVERY", WHITE)], [("SUNFLOWER.", WHITE)], [("WHICH ONE?", WHITE)]]; LABEL = "DEGREES"; SIZE = 88; EVERY = 1; fmt = staticmethod(lambda v: f"{v / 100:.1f}°")

    def setup(s): s.end = None; s.o = np.random.default_rng(4).uniform(-.03, .03, 200)

    def draw(s, f, i, t):
        a, g, end = float(s.z["a"][i]), float(s.z["g"][i]), float(s.z["end"]); n = int(math.ceil(g)); k = np.arange(n); born = np.clip(g - k, 0, 1); u = np.sqrt((g - k) / g); sp = RS / math.sqrt(g); r = RS * u * .985; e = t - end; tw = TURN * float(ease(np.clip(e / 2.6, 0, 1)))
        if e > -.05:
            for m, (off, L, wd, d, late) in enumerate(((.5, 122.0, 27.0, .72, .0), (0, 104.0, 26.0, 1.0, .16))): p = np.arange(NP) / NP; q = np.clip((e - late - .55 * p) / .30, 0, 1); K = 1 + 2.3 * (q - 1) ** 3 + 1.3 * (q - 1) ** 2; petals(f, NP, RS + 8, L, wd, -math.pi / 2 + tw + off * 2 * math.pi / NP, np.where(q > 0, K, 0.0), d)
        w = float(ease(np.clip(e / .5, 0, 1))); z = np.minimum(1.0, .30 + r / RS); inn = np.array([(104, 196, 74)], float); mid = np.array([(214, 128, 44)], float); out = np.array([(116, 62, 40)], float); q = np.clip(r / RS, 0, 1)[:, None]; C = np.where(q < .5, inn + (mid - inn) * q * 2, mid + (out - mid) * (q - .5) * 2); C = C * (1 + .10 * np.cos(k * 2.4))[:, None]
        L = np.minimum(24.0, sp * .92) * born ** .5 * z ** .25; da = float(s.z["a"][min(i + 1, s.n - 1)] - a); v = abs(da) * n * math.pi / 180 * RS; K = int(np.clip(math.ceil(v * .6 / 5), 1, 6)); F = [f] if K == 1 else [np.zeros_like(f) for _ in range(K)]      # быстрые рукава смазаны, как на плёнке: иначе семечки мигают
        for j, o in enumerate(F): th = np.radians(a + da * .6 * (j / K)) * k - math.pi / 2 + tw; seeds(o, (C0[0] + r * np.cos(th))[::-1], (C0[1] + r * np.sin(th))[::-1], L[::-1], (L * .62)[::-1], (th + math.pi)[::-1], np.minimum(255, C * (1.0 + .18 * w))[::-1], np.clip((q[::-1, 0] - .30) / .3, 0, 1))
        if K > 1: f += sum(F) / K
        circle(f, C0[0], C0[1], RI, 8.0, np.array(WHITE, float), 1.0)


PAIRS = [(378, .5), (383, 5.0), (388, 9.8), (393, 13.0), (397, 16.0), (400, 18.8)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 489.0)
