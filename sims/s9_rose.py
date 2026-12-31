"""s2d09 «Рукопожатия»: 64 друга, каждый жмёт руку каждому. Правило из жизни и из школы: 64 · 63 / 2 = 2,016 рукопожатий, по 63 на каждого.
python3 s9_rose.py sim | sheet | render"""
import math
import numpy as np
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, MX, MY, WHITE, RED, Fast, Rec, Log, main, segs, hues, io, dot, rings, shine, splat

SPEC = dict(tag="s9_rose", idea="рукопожатия 64 друзей, каждый с каждым; слова пользователя «линии на обложку», черновик №1")
N = 64; RAD = 458.0; FLY = .26; GROW = .10; YEL = (255, 219, 71)


def sim():
    d = np.maximum(.13, .80 * .9 ** np.arange(N - 1)); ta = np.r_[-1.0, .42 + np.r_[0, np.cumsum(d[:-1])]]; te = float(ta[-1] + d[-1] + GROW); F = int((te + 4.6) * FPS); L = Log()
    I, J, T = [], [], []                                                                 # гость k жмёт руки всем, кто уже в круге: сначала соседу
    for k in range(1, N):
        for q in range(k): I.append(k); J.append(k - 1 - q); T.append(ta[k] + .72 * d[k - 1] * q / k)
    a = -math.pi / 2 + 2 * math.pi * np.arange(N) / np.maximum(1, np.arange(N) + 1); v = np.zeros(N); A = np.zeros((F, N)); S = np.zeros(F); ns = 1.0; T = np.array(T); cnt = np.searchsorted(np.sort(T + GROW), np.arange(F) / FPS, "right")
    for f in range(F):
        t = f / FPS; n = int((ta - .16 <= t).sum()); ns += (n - ns) * .16; g = -math.pi / 2 + 2 * math.pi * np.arange(N) / n
        for _ in range(4): v[:n] += (260 * (g[:n] - a[:n]) - 26 * v[:n]) / FPS / 4; a[:n] += v[:n] / FPS / 4
        A[f] = a; S[f] = ns
    [L(t + GROW, 0, MX + RAD * math.cos(A[min(F - 1, int(t * FPS)), j]), 1, j / N) for t, j in zip(T, J)]; [L(t, 1, MX, 1, k) for k, t in enumerate(ta) if t > 0]; [L(te + .55 + .068 * m, 2, MX, 1, m) for m in range(32)]
    rec = Rec(); [rec.shot(cnt=c) for c in cnt]; rec.save(9, A=A, S=S, ta=ta, I=np.array(I), J=np.array(J), T=T, te=te, ev=L.arr()); print("рукопожатий", len(T), "последнее", round(te, 2))


class Scene(Fast):
    NO = 9; ROWS = [[("64 FRIENDS.", YEL)], [("EVERYONE SHAKES", WHITE)], [("EVERY HAND.", WHITE)], [("HOW MANY SHAKES?", RED)]]; LABEL = "HANDSHAKES"; SIZE = 80; EVERY = 2

    def setup(s): s.te = float(s.z["te"]); s.last(s.te + .10, "63 FOR EACH!"); s.dk = s.z["I"] - s.z["J"]

    def draw(s, f, i, t):
        a = s.z["A"][i] + .30 * max(0.0, t - s.te) ** 2 / (1 + max(0.0, t - s.te)); ta = s.z["ta"]; ns = float(s.z["S"][i]); k = io((t - ta + FLY) / FLY); r = RAD + (1 - k) ** 1.6 * 380; X = np.stack([MX + r * np.cos(a), MY + r * np.sin(a)], 1); on = t >= ta - FLY
        u = np.clip((t - s.z["T"]) / GROW, 0, 1); m = np.flatnonzero(u > 0); c = np.minimum(s.dk[m], np.maximum(.5, ns - s.dk[m])) / max(1.0, ns / 2); o = np.argsort(-c, kind="stable"); m = m[o]; c = np.clip(c[o], 0, 1); p, q = X[s.z["I"][m]], X[s.z["J"][m]]
        w = max(2.1, 13 / math.sqrt(max(1.0, ns - 1))); C = hues(.86 - .92 * (1 - c)); al = np.full(len(m), .92 if ns < 24 else .86); e = t - s.te - .55; W_ = np.full(len(m), w)
        if 0 < e < 2.6:                                                                   # волна по звёздам: от самых длинных рукопожатий к соседям
            g = np.exp(-((np.round(c * 32) - (32 - e / .068)) / 1.1) ** 2); h = min(1.0, e / .2, (2.6 - e) / .3); al = al * (1 - .72 * h) + g * h; W_ = w + 1.6 * g * h; C = C + (255 - C) * (.45 * g * h)[:, None]
        b = 1 - float(io((ns - 14) / 34)); b > 0 and (dot(f, MX, MY, RAD - 40, (82, 100, 152), b), dot(f, MX, MY, RAD - 48, (46, 60, 104), b))      # круглый стол, вокруг которого встали гости; линии его закрывают
        segs(f, np.hstack([p, p + (q - p) * u[m][:, None]]), W_, C, np.clip(al, 0, 1)); j = np.flatnonzero(on); R = 21.0 - 7.5 * min(1.0, ns / 40)
        [rings(f, *X[v], t - ta[v], 70 - .4 * v, WHITE, .3, 5) for v in j if 0 <= t - ta[v] < .3]; splat(f, X[j, 0], X[j, 1], np.full(len(j), R + 2.5), hues(j / N) * .55); splat(f, X[j, 0], X[j, 1], np.full(len(j), R), np.full((len(j), 3), 248.0))


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
