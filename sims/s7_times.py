"""s2d07 «Таблица умножения рисует»: 360 шаров на круге, каждый тянет прямую нитку к своему номеру, умноженному на 2, на 3, на 4… Прямые сами складываются в сердце, в цветы, а на 52 — в клевер. Чертёж №10 из листа 28.12.2026, взят после слов «сразу делай ролик».
Своё: чистая арифметика (номер × число по модулю 360), ни одной кривой не нарисовано. Между числами все 360 шаров разом перелетают по прямой к новому месту, и узор перетекает.
python3 s7_times.py sim | sheet [сек…] | check | render"""
import math
import numpy as np
from s7_kit import *            # noqa: F401,F403
from s7_kit import FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, hue_rgb, splat, circle, ease
from s7_thread import threads

SPEC = dict(tag="s7_times", idea="чертёж №10 из листа 28.12.2026: таблица умножения на круге (известный математический узор), в примерах ниши не встречался")
CX, CY, RI = 1317.0, 537.0, 480.0; N = 360; MUL = np.array([2, 3, 4, 5, 7, 10, 16, 31, 46, 52]); K = len(MUL); FLY = np.array([1.15, .92, .90, .90, .92, .95, 1.0, 1.0, 1.0, 1.15]); STAY = np.array([.98, .86, .80, .76, .74, .74, .78, .80, .80, 1.75]); BEG = .12 + np.r_[0, np.cumsum(FLY + STAY)[:-1]]; END = float(.12 + (FLY + STAY).sum()); I_ = np.arange(N); spot = lambda n: np.c_[CX - RI * np.sin(2 * np.pi * n / N), CY + RI * np.cos(2 * np.pi * n / N)]; HOME = spot(I_)


def balls(t):
    """Где шары в миг t, какой шаг идёт и сколько он уже длится."""
    k = int(np.searchsorted(BEG, t, "right")) - 1
    if k < 0: return HOME.copy(), 0, -1.0
    a = HOME if k == 0 else spot(I_ * MUL[k - 1] % N); b = spot(I_ * MUL[k] % N); return a + (b - a) * ease((t - BEG[k]) / FLY[k]), k, t - BEG[k]


def sim(seed=1):
    F = int(END * FPS); rec = Rec(); [rec.shot(cnt=int(MUL[max(0, balls(f / FPS)[1])])) for f in range(F)]; V = np.array([[np.hypot(*(balls((f + 1) / FPS)[0] - balls(f / FPS)[0]).T)] for f in range(F - 1)]); rec.save(38, beg=BEG, land=BEG + FLY, mul=MUL, speed=V[:, 0].mean(1)); print("узоров", K, "самый быстрый шар за кадр", round(float(V.max()), 1), "разных мест у ×52:", len(np.unique(I_ * 52 % N)))


class Scene(Fast):
    NO = 38; ROWS = [[("TIMES 2 DRAWS", WHITE)], [("A HEART.", WHITE)], [("WHAT DOES", WHITE)], [("TIMES 52 ", RED), ("DRAW?", WHITE)]]; LABEL = "TIMES"; SIZE = 74; EVERY = 1

    def setup(s): s.col = hue_rgb(I_ / N).astype(np.float64); s.last(BEG[-1] + FLY[-1] + .05, "A CLOVER!"); y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot(x + .5 - CX, y + .5 - CY); s.bg = ((np.array((40, 22, 66), np.float32) * (1 - .55 * (d / RI)[..., None].clip(0, 1)) + np.array((6, 10, 22), np.float32)) * np.clip(RI + 8 - d + .5, 0, 1)[..., None]).astype(np.float32)

    def draw(s, f, i, t):
        f[:] = s.bg; Q, k, u = balls(t); g = max(0.0, u - FLY[k]); on = math.exp(-g / .22) if u >= FLY[k] else 0.0; still = ease((u - FLY[k] + .25) / .25) if u > 0 else 0.0; z = (I_ / N - .55 * t) % 1; z = np.exp(-(np.minimum(z, 1 - z) / .045) ** 2) * still; a = np.minimum(1, .40 + .30 * still + .25 * on + .30 * z); col = s.col + (255 - s.col) * (.10 + .35 * on + .45 * z)[:, None]                # по кругу бежит мягкий блик
        threads(f, np.c_[HOME, Q], a, col, 1.7 + .5 * on); circle(f, CX, CY, RI + 12, 8.0, np.array([255.0, 255, 255])); c = (s.col * .75 + 64).clip(0, 255).astype(np.float32); splat(f, HOME[:, 0], HOME[:, 1], np.full(N, 2.6), (c * .8).astype(np.float32)); splat(f, Q[:, 0], Q[:, 1], np.full(N, 6.2), c); np.minimum(f, 255, out=f)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
