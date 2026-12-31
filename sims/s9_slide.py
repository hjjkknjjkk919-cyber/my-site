"""s2d09 «Самая быстрая линия»: пять горок из одной точки в другую, пять шаров стартуют разом. Прямая короче всех, но не быстрее: выигрывает циклоида (задача о брахистохроне, Бернулли, 1696).
Потом второе чудо той же линии: с какой высоты ни отпусти, до низа шары едут одинаково (таутохрона, Гюйгенс, 1659). Время считается по энергии, трения нет.
python3 s9_slide.py sim | sheet | render"""
import math
import numpy as np
from scipy.optimize import brentq
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, MX, WHITE, RED, YELLOW, Fast, Rec, Log, main, segs, hues, io, dot, rings, splat, shine, line, say, streak

SPEC = dict(tag="s9_slide", idea="брахистохрона и таутохрона; слова пользователя «линии»")
AX, AY, BX, BY = 812.0, 112.0, 1850.0, 742.0; G = 400.0; GO = 1.25; T2 = 7.3; END = 19.9; YEL = (255, 219, 71); COL = hues([.0, .09, .15, .36, .60]); NAMES = ["STRAIGHT", "ARC", "CURVE", "DEEP CURVE", "STEEP DROP"]


def roads():
    """Пять линий A → B и время проезда каждой точки."""
    dx, dy = BX - AX, BY - AY; u = np.linspace(0, 1, 6001); L = []; L.append(np.stack([AX + dx * u, AY + dy * u], 1))
    f = lambda th: (th - math.sin(th)) / (1 - math.cos(th)) - dx / dy; th = brentq(f, .1, 6.2); r = dy / (1 - math.cos(th)); a = th * u; cyc = np.stack([AX + r * (a - np.sin(a)), AY + r * (1 - np.cos(a))], 1)
    m = np.array([dx, dy]) / 2; d = math.hypot(dx, dy); n = np.array([-dy, dx]) / d; h = .095 * d; R = (d * d / 4 + h * h) / (2 * h); c = np.array([AX, AY]) + m - n * (R - h); a0, a1 = math.atan2(AY - c[1], AX - c[0]), math.atan2(BY - c[1], BX - c[0]); w = a0 + ((a1 - a0 + math.pi) % (2 * math.pi) - math.pi) * u; L.append(np.stack([c[0] + R * np.cos(w), c[1] + R * np.sin(w)], 1)); L.append(cyc)
    q = lambda e, g: np.stack([AX + dx * (1 - (1 - u) ** e) if False else AX + dx * u ** g, AY + dy * (1 - (1 - u) ** e)], 1); L.append(q(4.6, 1.5)); z = np.minimum(1, u / .47); v = np.clip((u - .47) / .53, 0, 1); rr = 60.0; P = np.stack([AX + 3 * z + (dx - 3) * v, AY + dy * z], 1); k = 260
    for _ in range(k): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    for _ in range(3): P = np.vstack([P[:1], np.apply_along_axis(lambda c_: np.convolve(np.r_[np.full(260, c_[0]), c_, np.full(260, c_[-1])], np.hanning(521) / np.hanning(521).sum(), "valid"), 0, P)[1:-1], P[-1:]])
    L.append(P); O = []
    for P in L: ds = np.hypot(*np.diff(P, axis=0).T); v = np.sqrt(2 * G * np.maximum(1e-9, P[:, 1] - AY)); t = np.r_[0, np.cumsum(2 * ds / (v[1:] + v[:-1] + 1e-9))]; O.append((P, t))
    return O, r, th


def sim():
    O, r, th = roads(); T = [float(t[-1]) for _, t in O]; print("время", dict(zip(NAMES, np.round(T, 3))), "циклоида до", round(math.degrees(th)), "°"); F = int(END * FPS); L = Log(); f = np.arange(F) / FPS; best = np.sort(T); cnt = sum((f >= GO + v).astype(int) for v in T); [L(GO + v, 0, BX, 1, k) for k, v in enumerate(T)]; L(GO, 1, AX)
    per = 2 * math.pi * math.sqrt(4 * RR / G2); [L(T2 + 1.5 + per * (.25 + .5 * k), 2, MX, 1, k) for k in range(int((END - T2 - 1.5) / per * 2)) if T2 + 1.5 + per * (.25 + .5 * k) < END]; rec = Rec(); m = np.maximum(0, np.floor((f - T2 - 1.5) / per * 2 + .5)); [rec.shot(cnt=c) for c in np.where(f < T2, cnt, 5 + NB * m)]; rec.save(23, T=np.array(T), ev=L.arr()); print("встреч внизу", int(m.max()), "период", round(per, 2))


RR = 172.0; G2 = 2350.0; NB = 40; BOT = 772.0


class Scene(Fast):
    NO = 23; ROWS = [[("5 SLIDES,", WHITE)], [("SAME START AND END.", WHITE)], [("WHICH LINE", YEL)], [("IS THE FASTEST?", RED)]]; LABEL = "FINISHED"; SIZE = 74; EVERY = 1

    def setup(s): s.O, _, _ = roads(); s.T = s.z["T"]; s.w = int(np.argmin(s.T)); s.rank = np.argsort(np.argsort(s.T)); s.last(T2 + 4.2, "ALWAYS TOGETHER!"); a = np.linspace(-np.pi, np.pi, 400); s.B = np.stack([MX + RR * (a + np.sin(a)), BOT - RR * (1 - np.cos(a))], 1); s.amp = np.r_[np.linspace(-1, -.12, NB // 2), np.linspace(.12, 1, NB // 2)] * 4 * RR * .985; s.C = hues(np.linspace(0, .86, NB)); s.low = np.argsort([P[:, 1].mean() for P, _ in s.O]); s.K = tint(COL, 84, .62); s.H = [np.vstack([P[::20], P[-1:], [(BX, BY + 10), (AX, BY + 10)]]) for P, _ in s.O]

    def race(s, f, t, a):
        for k in s.low: q = float(io((t - GO - s.T.max() - .25) / .4)); shape(f, s.H[k], s.K[k] * (1 - .55 * q * (s.w != k)), None, a)      # горки — сплошные, одна за другой, а не нитки в пустоте
        for k, (P, tt) in enumerate(s.O):
            e = t - GO - s.T[k]; w = s.w == k; q = float(io((t - GO - s.T.max() - .25) / .4)); al = a * (1 - .72 * q * (not w)); segs(f, np.hstack([P[:-40:40], P[40::40]]), 7 + 5 * q * w, COL[k] * (.92 + .08 * (q * w)), al)
            m = np.searchsorted(tt, t - GO); n = min(len(P) - 1, max(0, m)); p = P[n]; Q = P[max(0, np.searchsorted(tt, t - GO - .30)): n + 1: 12]; len(Q) > 2 and line(f, Q - (0, 0), 20, COL[k], .85 * al, 3, COL[k], 0.0)
            if e < 1.2 or w: x, y = p; x = x + (k - 2) * 9 * (1 - min(1.0, max(0.0, t - GO) / .25)); shine(f, float(x), float(y) - 17, 62.0, COL[k], .7 * al); dot(f, x, y - 17, 21, WHITE, al); dot(f, x, y - 17, 16, COL[k], al)
            if e > 0: rings(f, BX, BY - 17, e, 120, COL[k], .45, 8)
            y0 = 836 + 0; j = s.rank[k]; v = float(np.clip(e / .15, 0, 1)); say(f, ("1ST", "2ND", "3RD", "4TH", "5TH")[j], 800 + 220 * j, y0 + 60, 54, WHITE if j else YELLOW, v * a, "lm"); say(f, NAMES[k], 800 + 220 * j, y0 + 112, 34, COL[k], v * a, "lm")
        dot(f, AX, AY, 12, WHITE, a); dot(f, BX, BY, 12, WHITE, a)

    def bowl(s, f, t, a):
        u = t - T2; c = np.sqrt(G2 / (4 * RR)); ph = np.cos(c * max(0.0, u - 1.5)); S = s.amp * ph; x_ = lambda S_: (lambda th: (MX + RR * (th + np.sin(th)), BOT - RR * (1 - np.cos(th))))(2 * np.arcsin(np.clip(S_ / (4 * RR), -1, 1))); shape(f, np.vstack([s.B[::4] + (0, 18), s.B[-1:] + (0, 18), [(s.B[-1, 0], BOT + 62), (s.B[0, 0], BOT + 62)]]), s.K[2], None, a); segs(f, np.hstack([s.B[:-1], s.B[1:]]) + (0, 18, 0, 18), 12, COL[2] * .8, a); X, Y = x_(S)
        if u > 1.5:
            for d in range(9, 0, -1): x1, y1 = x_(s.amp * np.cos(c * max(0.0, u - 1.5 - d * .012))); x0, y0 = x_(s.amp * np.cos(c * max(0.0, u - 1.5 - (d - 1) * .012))); segs(f, np.stack([x0, y0, x1, y1], 1), 15 * (1 - d / 10), s.C, .30 * a * (1 - d / 10))
        g = min(1.0, u / .9) * NB; z = np.arange(NB) < g; splat(f, X[z], Y[z], np.full(int(z.sum()), 17.0), np.full((int(z.sum()), 3), 250.0)); splat(f, X[z], Y[z], np.full(int(z.sum()), 13.5), s.C[z].astype(np.float32)); per = 2 * math.pi / c; b = (u - 1.5) - per * .25; k = math.floor(b / (per / 2)) if b > 0 else -1
        if k >= 0: e = b - k * per / 2; rings(f, MX, BOT, e, 210, WHITE, .5, 9)
        say(f, "40 BALLS ON THE FASTEST LINE" if u < 2.6 else "ANY HEIGHT. SAME TIME!", MX, 930, 62, WHITE if u < 2.6 else YELLOW, a)

    def draw(s, f, i, t):
        a = 1 - float(io((t - T2 + .2) / .2)); a > 0 and s.race(f, t, a); b = float(io((t - T2) / .2)); b > 0 and s.bowl(f, t, b)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
