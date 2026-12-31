"""s2d09 «Маятник рисует»: один маятник висит на другом, и у пера выходит звезда. Настоящий гармонограф с двойным маятником: два круговых качания навстречу, частоты 2 : 3.0045, оба затухают. 365 качаний.
python3 s9_swing.py sim | sheet | render"""
import math
import numpy as np
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, MX, MY, WHITE, RED, Fast, Rec, Log, main, segs, hues, io, dot, rings, shine, line

SPEC = dict(tag="s9_swing", idea="гармонограф (двойной маятник с пером); слова пользователя «линии на обложку», черновик №4")
NS = 365; A_, B_, K_ = 2.0, 3.0045, .52; T_ = NS * math.pi; M = NS * 52; SEC = 16.0; C_ = .36; RAD = 462.0; Y0 = MY + 42; YEL = (255, 219, 71)


def joint(t): e = np.exp(-2.3 * t / T_) / (1 + K_) * RAD; return np.stack([MX + e * np.sin(A_ * t), Y0 - e * np.cos(A_ * t)], -1)
def pen(t): e = np.exp(-2.3 * t / T_) / (1 + K_) * RAD * K_; return joint(t) + np.stack([e * np.sin(B_ * t), e * np.cos(B_ * t)], -1)
def when(sec): return np.clip((np.exp(C_ * np.clip(sec, 0, SEC)) - 1) / (math.exp(C_ * SEC) - 1), 0, 1)


def sim():
    F = int((SEC + 2.0) * FPS); rec = Rec(); L = Log(); u = when(np.arange(F) / FPS); [rec.shot(cnt=max(1, int(round(v * NS)))) for v in u]
    for k in range(NS): t = math.log(1 + k / NS * (math.exp(C_ * SEC) - 1)) / C_; p = pen(np.array((k + .25) * math.pi)); L(t, 0, float(p[0]), math.exp(-2.3 * k / NS), k / NS)
    L(SEC, 1, MX); rec.save(12, u=u, ev=L.arr())


class Scene(Fast):
    NO = 12; ROWS = [[("1 PENDULUM", YEL)], [("HANGS FROM", WHITE)], [("ANOTHER ONE.", WHITE)], [("WHAT DO THEY DRAW?", RED)]]; LABEL = "SWINGS"; SIZE = 76; EVERY = 2

    def setup(s): t = np.linspace(0, T_, M + 1); q = pen(t); s.S = np.hstack([q[:-1], q[1:]]); s.h = np.arange(M) / M; s.last(SEC - .1, "A STAR!")

    def draw(s, f, i, t):
        u = float(s.z["u"][i]); m = int(u * M); n = u * NS; e = max(0.0, t - SEC); w = 1.9 + 4.6 * math.exp(-n / 9)
        dot(f, MX, Y0, 486, (92, 112, 164)); dot(f, MX, Y0, 480, (46, 64, 112))      # круглый лист бумаги под пером
        if m: age = (m - np.arange(m)) / 52; fresh = np.exp(-age / (.35 + n * .010)) if e < .05 else np.zeros(m); C = hues((.13 - 1.1 * s.h[:m] + .55 * e) % 1); C = C + (255 - C) * (.6 * fresh)[:, None]; segs(f, s.S[:m], w + 1.6 * fresh, C, .86)
        a = float(np.clip(1.25 - (C_ * u * NS + .5) / 7, 0, 1)); T = u * T_; p, j = pen(np.array(T)), joint(np.array(T))
        if a > 0: line(f, [(MX, Y0), j], 6, (150, 160, 186), a); line(f, [j, p], 6, (214, 222, 240), a); dot(f, MX, Y0, 9, WHITE, a); dot(f, *j, 15, (150, 160, 186), a)
        k = (1 - float(io(e / .4))) * float(np.clip(1.5 - C_ * (n + NS / (math.exp(C_ * SEC) - 1)) / 10, 0, 1))      # быстрое перо глаз не видит: иначе точка мигает по всей звезде
        shine(f, float(p[0]), float(p[1]), 80.0, np.array([255., 240, 200]), .7 * k); dot(f, *p, 19, WHITE, k); rings(f, MX, Y0, e if e else -1, 470, WHITE, .6, 12)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
