"""s2d07 №20 «Ханойская башня»: 10 дисков переехать на другой столб, большой на маленький класть нельзя — 1 023 хода. Откуда: Tranquil Tech ggBgslwJ5ro, башня из колец, 7:09–7:58.
Из примера: правило и разгон. Своё: диски с номерами, ходы ускоряются до сотни в секунду и превращаются в радужный фонтан, самый большой диск едет медленно и один раз.
python3 s7_hanoi.py sim | sheet [сек…] | ref | check | render"""
import math, sys
import numpy as np
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, GREY, DIM, Fast, Rec, main, say, rings, burst, dot, line, box, shine, hue_rgb, io, back

SPEC = dict(tag="s7_hanoi", ref="Tranquil Tech ggBgslwJ5ro, башня из колец переезжает, 7:09–7:58")
N = 10; HD = 53.0; GY = 930.0; PX = np.array([915.0, 1285.0, 1655.0]); WD = np.linspace(92, 338, N); TOP = GY - N * HD - 58; MIN = .0096
COL = hue_rgb(np.linspace(.93, .02, N) % 1).astype(float)


def moves():
    """Кратчайшее решение: (диск, откуда, куда); первый столб → третий."""
    o = []; pos = [0] * N; step = -1 if N % 2 else 1                                     # чётное число дисков: маленький идёт 0 → 1 → 2
    for k in range(1, 2 ** N):
        d = (k & -k).bit_length() - 1; s = step if d % 2 == 0 else -step; a = pos[d]; b = (a + s) % 3; pos[d] = b; o.append((d, a, b))
    return o


def times():
    """Когда начинается и сколько длится каждый ход: медленно, разгон, большой диск — один и не спеша, снова разгон, последние ходы видно."""
    M = 2 ** N - 1; h = 2 ** (N - 1) - 1; d = np.full(M, MIN); k = np.arange(M); d = np.maximum(d, np.where(k < h, .30 * .905 ** np.maximum(0, k - 5), 0)); slow = [.022, .036, .058, .090, .130, .170]; d[h - 6:h] = slow; d[h] = .56; d[h + 1:h + 40] = np.maximum(MIN, .17 * .84 ** np.arange(39)); d[-7:] = [.030, .050, .080, .125, .185, .260, .380]
    s = .10 + np.r_[0, np.cumsum(d)[:-1]]; return s, d


def sim():
    m = moves(); s, d = times(); e = s + d; st = [[N - 1 - i for i in range(N)], [], []]; lev = []                                  # высота, откуда снят и куда лёг
    for q, a, b in m: assert st[a][-1] == q and (not st[b] or st[b][-1] > q); la = len(st[a]) - 1; st[a].pop(); st[b].append(q); lev.append((la, len(st[b]) - 1))
    end = float(e[-1]); n = int((end + .52) * FPS); rec = Rec(); [rec.shot(cnt=int((e <= i / FPS).sum())) for i in range(n)]; rec.save(20, m=np.array(m), lev=np.array(lev), beg=s, d=d, end=end); print("ходов", len(m), "готово на", round(end, 2), "большой диск едет на", round(float(s[2 ** (N - 1) - 1]), 2), "собран на столбе", [len(q) for q in st])


class Scene(Fast):
    NO = 20; ROWS = [[("MOVE THE TOWER.", WHITE)], [("NEVER", RED), ("PUT BIG", WHITE)], [("ON SMALL.", WHITE)], [("HOW MANY MOVES?", WHITE)]]; LABEL = "MOVES"; SIZE = 84; EVERY = 2; off = None

    def __init__(s): super().__init__(); s.off = None
    def setup(s):
        z = s.z; s.off = None; s.m, s.lv, s.t0, s.d = z["m"].astype(int), z["lev"].astype(int), z["beg"], z["d"]; s.e = s.t0 + s.d; s.stop = float(z["end"]); s.last(s.stop + .02, "ALL 10 MOVED!"); n = len(s.m); P = np.zeros((n + 1, N, 2), np.int32); P[0] = [(0, N - 1 - q) for q in range(N)]
        for k, (q, a, b) in enumerate(s.m): P[k + 1] = P[k]; P[k + 1, q] = (b, s.lv[k, 1])
        s.P = P; s.by = [np.flatnonzero(s.m[:, 0] == q) for q in range(N)]

    def path(s, k, u):
        """Дуга хода k: вверх со столба, перелёт, вниз."""
        q, a, b = s.m[k]; y0, y1 = GY - (s.lv[k, 0] + .5) * HD, GY - (s.lv[k, 1] + .5) * HD; up = TOP - 24 - 34 * abs(a - b); u = np.asarray(u, float); x = PX[a] + (PX[b] - PX[a]) * io((u - .26) / .48); y = np.where(u < .5, y0 + (up - y0) * np.sin(np.clip(u / .5, 0, 1) * np.pi / 2) ** .8, y1 + (up - y1) * np.sin(np.clip((1 - u) / .5, 0, 1) * np.pi / 2) ** .8); return x, y

    def disk(s, f, q, x, y, a=1.0, fl=0.0):
        c = COL[q] + (255 - COL[q]) * fl; w = WD[q] / 2; box(f, x, y, w, HD / 2 - 1.5, 17, c * 1.04, c * .60, a); box(f, x, y - HD * .27, w - 14, 3.2, 3, c + (255 - c) * .62, None, .85 * a); say(f, str(q + 1), x, y + 3, 30, (12, 14, 24), .9 * a)

    def draw(s, f, i, t):
        for j in range(3): box(f, PX[j], (TOP + GY) / 2 + 4, 8, (GY - TOP) / 2 + 4, 8, (150, 158, 178), (84, 92, 112)); box(f, PX[j], TOP + 4, 5, 10, 5, (232, 236, 246))
        box(f, 1285, GY + 15, 575, 13, 9, (190, 198, 216), (96, 104, 124))
        k = int(np.searchsorted(s.e, t, "right")); live = k < len(s.m) and t >= s.t0[k]; ps = s.P[min(k, len(s.m))]; mv = s.m[k, 0] if live else -1
        a = int(np.searchsorted(s.e, t - .13, "right")); w = np.arange(a, k)                                            # следы последних ходов — радужные дуги
        fast = float(np.clip((.045 - (s.d[min(k, len(s.d) - 1)])) / .035, 0, 1))
        for j in w[-16:]:
            u = np.linspace(.0, 1, 26); x, y = s.path(j, u); g = 1 - (t - s.e[j]) / .13; line(f, np.c_[x, y], 6 + .10 * WD[s.m[j, 0]], COL[s.m[j, 0]], .62 * g * (.35 + .65 * fast), w0=3, a0=.10 * g)
        if k < len(s.m) and s.d[k] < .034:                                             # разгон: ходов больше, чем кадров, — каждый диск показан там, где он провёл последние два кадра
            Z = {}
            for tt in t - np.arange(10) / 300:
                c = int(np.searchsorted(s.e, tt, "right")); go = c < len(s.m) and tt >= s.t0[c] + .3 * s.d[c]
                for q in range(N):
                    if not (go and s.m[c, 0] == q): a = (q, *s.P[min(c, len(s.m)), q]); Z[a] = Z.get(a, 0) + .1
            for (q, j, l), g in sorted(Z.items(), reverse=True): s.disk(f, q, PX[j], GY - (l + .5) * HD, min(1.0, 1.15 * g))
            return
        for q in range(N - 1, -1, -1):
            if q == mv: continue
            j, l = ps[q]; c = s.by[q]; b = int(np.searchsorted(s.e[c], t, "right")) - 1; u = t - float(s.e[c[b]]) if b >= 0 else 9.0; fl = .55 * max(0.0, 1 - u / .12) * (1 - .6 * fast); hop = 5 * math.exp(-16 * u) * (1 - fast) if u < .4 else 0.0; s.disk(f, q, PX[j], GY - (l + .5) * HD + hop, 1.0, fl)
        if live:
            u = (t - s.t0[k]) / s.d[k]; x, y = s.path(k, u); v = np.linspace(max(0, u - .16), u, 9); X, Y = s.path(k, v); s.d[k] > .03 and line(f, np.c_[X, Y], .8 * HD, COL[mv], .34, w0=6, a0=0.0); s.disk(f, mv, float(x), float(y))
        big = s.t0[2 ** (N - 1) - 1]; u = t - big
        if -.12 < u < .9: g = float(io((u + .12) / .14)) * (1 - float(io((u - .62) / .22))); say(f, "HALFWAY: 512", 1285, 92, 62, WHITE, g)
        if t > s.stop: u = t - s.stop; rings(f, PX[2], GY - N * HD / 2, u, 420, WHITE, .5, 9); burst(f, PX[2], TOP - 20, u, 5, 46, 900, COL, .52, 7, 1500)


PAIRS = [(0, .6), (0, 4.0), (0, 9.0), (0, 13.0), (0, 17.2)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
