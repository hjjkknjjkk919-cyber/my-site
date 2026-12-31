"""s2d09 «Весы»: сколько шариков для пинг-понга весят как один шар для боулинга? Настоящие веса: шар 16 фунтов = 7,257.5 г, шарик 2.7 г, поэтому ровно 2,688-й перевешивает.
Настоящее: рычаг с равными плечами, доска лежит на упоре, пока груз слева тяжелее; перевесила — шар скатывается по доске и разбивает банку.
python3 s9_scale.py sim | sheet | render"""
import math
import numpy as np
from numba import njit
from s4_fast import near, push, chip
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, W, WHITE, RED, Fast, Rec, Log, main, segs, hues, io, dot, rings, burst, splat, shine, shape, say, line

SPEC = dict(tag="s9_scale", idea="настоящие веса шаров: 1 боулинг = 2,688 пинг-понг; тема «1 против N», кадры свои")
PX, PY = 1330.0, 905.0; ARM = 290.0; SL, SR, HJ, LP = 36.0, 544.0, 1040.0, 552.0; RB = 34.0; N = 2688; R = 6.2; TH = math.radians(10.0); T0, T1 = .30, 13.2; G = 1700.0; FL = 1046.0      # размеры честные: 21.8 см и 4 см


@njit(cache=True)
def play(F, born, X0, sub=7, fps=60):
    P = np.zeros((N + 1, 2)) - 5000.0; V = np.zeros((N + 1, 2)); on = np.zeros(N + 1, np.bool_); Rr = np.full(N + 1, R); Rr[N] = RB; Wt = np.ones(N + 1); Wt[N] = .004; O = np.zeros((F, N + 1, 2), np.float32); A = np.zeros(F); h = 1.0 / fps / sub; th = -TH; om = 0.0; s0 = -ARM; vs = 0.0; roll = 0; crash = -1.0; tip = -1.0; k = 0; HT = np.zeros((9000, 4)); nh = 0; land = np.zeros(N + 1, np.bool_); br = 0.0; BR = np.zeros(F)
    for f in range(F):
        for q in range(sub):
            t = (f + q / sub) / fps
            while k < N and born[k] <= t: P[k] = X0[k]; V[k, 0] = 0.0; V[k, 1] = 560.0; on[k] = True; k += 1
            m = 0
            for i in range(N): m += on[i] and (land[i] or t - born[i] > 1.2)
            # рычаг: момент справа минус слева; упор снизу мягкий, поэтому доска чуть приподнимается, когда веса почти равны
            d = (m * 2.7 - 7257.5) / 7257.5
            if crash < 0:
                if d <= 0 and tip < 0: goal = -TH + math.radians(2.6) * max(0.0, 1 + d / .45) ** 2 * (d > -.45); om += ((goal - th) * 60.0 - 9.0 * om) * h; th += om * h
                else:
                    if tip < 0: tip = t
                    om += (.9 + 3.2 * (th + TH) / TH) * h; th += om * h
                    if th > TH: th = TH; om *= -.25
            ct, st = math.cos(th), math.sin(th)
            if roll == 0:
                if th > math.radians(1.5): roll = 1
            if roll == 1:
                vs += G * math.sin(th) * 5 / 7 * h * 2.2; s0 += vs * h; br += vs * h / RB
                if s0 > SL - RB - 6: roll = 2; crash = t; on[N] = True; P[N, 0] = PX + s0 * ct + (RB + 7) * st; P[N, 1] = PY + s0 * st - (RB + 7) * ct; V[N, 0] = vs * ct; V[N, 1] = vs * st
            Q = P.copy()
            for i in range(N + 1):
                if on[i]: V[i, 1] += G * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
            I, J, rm = near2(P, Rr, on, N + 1)
            for _ in range(4):
                push(P, Rr, I, J, 3.0, Wt)
                for i in range(N + 1):
                    if not on[i]: continue
                    r = Rr[i]
                    if P[i, 1] > FL - r and 786 < P[i, 0] < 1884: P[i, 1] = FL - r; P[i, 0] = Q[i, 0] + (P[i, 0] - Q[i, 0]) * .985
                    x, y = P[i, 0] - PX, P[i, 1] - PY; s = x * ct + y * st; n = -x * st + y * ct
                    if abs(s) > LP + 4: continue
                    x, y = Q[i, 0] - PX, Q[i, 1] - PY; s1 = x * ct + y * st; n1 = -x * st + y * ct; side = crash < 0 and i < N
                    if side and n > -r - 7: n = -r - 7; land[i] = True; s = s1 + (s - s1) * .6
                    elif not side and -r - 7 < n < 34 and n1 < 10: n = -r - 7; land[i] = True; s = s1 + (s - s1) * (.995 if i == N else .97)
                    if side:
                        if s < SL + r: s = SL + r; n = n1 + (n - n1) * .5
                        elif s > SR - r: s = SR - r; n = n1 + (n - n1) * .5
                    P[i, 0] = PX + s * ct - n * st; P[i, 1] = PY + s * st + n * ct
            # трение шаров друг о друга: без него столб лезет вверх вдоль стенки
            for e in range(len(I)):
                a, b = I[e], J[e]; dx, dy = P[b, 0] - P[a, 0], P[b, 1] - P[a, 1]; dd = math.hypot(dx, dy)
                if dd > Rr[a] + Rr[b] + .25 or dd < 1e-6 or b == N: continue
                tx, ty = -dy / dd, dx / dd; w = ((P[b, 0] - Q[b, 0]) - (P[a, 0] - Q[a, 0])) * tx + ((P[b, 1] - Q[b, 1]) - (P[a, 1] - Q[a, 1])) * ty; w *= .16; P[a, 0] += tx * w; P[a, 1] += ty * w; P[b, 0] -= tx * w; P[b, 1] -= ty * w
            for i in range(N + 1):
                if not on[i]: continue
                vx, vy = (P[i, 0] - Q[i, 0]) / h, (P[i, 1] - Q[i, 1]) / h; dv = math.hypot(vx - V[i, 0], vy - V[i, 1])
                if not land[i] and dv > 240: 
                    land[i] = True
                    if nh < len(HT): HT[nh, 0], HT[nh, 1], HT[nh, 2], HT[nh, 3] = t, P[i, 0], min(1.0, dv / 900), i; nh += 1
                fr = .9995 if i == N else .997; V[i, 0] = vx * fr; V[i, 1] = vy * fr; v = math.hypot(V[i, 0], V[i, 1])
                if v > 1900: V[i] *= 1900 / v
                if P[i, 1] > 1300: on[i] = False; P[i] = -5000.0
        O[f] = P; A[f] = th; BR[f] = br
        if roll < 2: O[f, N, 0] = PX + s0 * ct + (RB + 7) * st; O[f, N, 1] = PY + s0 * st - (RB + 7) * ct
    return O, A, HT[:nh], tip, crash, BR, land


@njit(cache=True)
def near2(P, R_, on, n):
    """Пары соседей: мелкие шары по сетке, большой шар — со всеми, кто рядом."""
    I, J, rm = near(P[: n - 1], R_[: n - 1], on[: n - 1], n - 1); m = len(I); I2, J2 = np.empty(m + 900, np.int32), np.empty(m + 900, np.int32); I2[:m] = I; J2[:m] = J
    if on[n - 1]:
        for i in range(n - 1):
            if on[i] and m < len(I2) and math.hypot(P[i, 0] - P[n - 1, 0], P[i, 1] - P[n - 1, 1]) < R_[n - 1] + R_[i] + 6: I2[m] = i; J2[m] = n - 1; m += 1
    return I2[:m], J2[:m], rm


def sim(seed=1):
    q = np.random.default_rng(int(seed)); u = np.arange(N) / (N - 1); born = T0 + (T1 - T0) * np.where(np.arange(N) < 2, np.arange(N) * .02, u ** .52); th = -TH; s = (SL + SR) / 2 + -150 + 300 * ((np.arange(N) * .6180339887 + q.uniform()) % 1); X = np.stack([PX + s * math.cos(th) + 900 * math.sin(th), np.full(N, -30.0)], 1); F = int(20.6 * FPS)
    O, A, HT, tip, crash, BR, land = play(F, born, X); print('легло', int(land[:N].sum()), 'не легло', np.flatnonzero(~land[:N])[:8], 'ниже доски', int((O[840, :N, 1] > 900).sum()), 'верх кучи', O[840, :N, 1].min()); t = np.arange(F) / FPS; c = np.searchsorted(born, t, "right"); print("перевесило на", round(tip, 2), "удар о банку", round(crash, 2)); L = Log(); [L(h, 0, x, v, i / N) for h, x, v, i in HT[q.random(len(HT)) < .55]]; L(tip, 1, PX); L(tip + .3, 2, PX); L(crash, 3, PX + SL)
    end = int((crash + 3.1) * FPS) if crash > 0 else F; rec = Rec(); [rec.shot(cnt=max(1, v)) for v in c[:end]]; rec.save(3, X=O[:end], A=A[:end], br=BR[:end], tip=tip, crash=crash, ev=L.arr())


class Scene(Fast):
    NO = 3; ROWS = [[("HOW MANY", WHITE)], [("PING PONG BALLS", (255, 219, 71))], [("WEIGH AS MUCH AS", WHITE)], [("1 BOWLING BALL?", RED)]]; LABEL = "PING PONG BALLS"; SIZE = 76; EVERY = 2

    def setup(s): s.C = hues(np.linspace(.0, .86, N)).astype(np.float32); s.tc = float(s.z["crash"]); s.last(float(s.z["tip"]) + .25, "EXACTLY 2,688!"); q = np.random.default_rng(4); s.sh = q.uniform(0, 1, (90, 7))

    def draw(s, f, i, t):
        a = float(s.z["A"][i]); c, d = math.cos(a), math.sin(a); at = lambda u, v: (PX + u * c - v * d, PY + u * d + v * c); X = s.z["X"][i].astype(float)
        shape(f, [(PX, PY + 4), (PX + 84, 1046), (PX - 84, 1046)], (255, 122, 60), (196, 60, 30)); line(f, [(790, 1050), (1880, 1050)], 8, WHITE); m = (X[:N, 1] > -40) & (X[:N, 1] < 1100)
        if t < s.tc: shape(f, [at(SL - 4, -10), at(SR + 4, -10), at(SR + 4, -HJ), at(SL - 4, -HJ)], (40, 66, 92), (50, 76, 100))      # стекло стакана: крупный светлый предмет с первой секунды
        splat(f, X[:N][m, 0], X[:N][m, 1], np.full(int(m.sum()), R + .15), s.C[m]); line(f, [at(-LP, 0), at(LP, 0)], 14, (236, 190, 120)); dot(f, PX, PY, 15, WHITE); dot(f, PX, PY, 8, (40, 44, 60)); e = t - s.tc
        if e < 0:
            for p, q in ((SL - 4, 1), (SR + 4, -1)): line(f, [at(p, -9), at(p, -HJ)], 9, (206, 232, 255), .92)
            line(f, [at(SL - 4, -12), at(SR + 4, -12)], 9, (206, 232, 255), .92); pass
        else:
            a1 = float(s.z["A"][int(s.tc * FPS)]); c1, d1 = math.cos(a1), math.sin(a1); g = s.sh; w = np.where(g[:, 0] < .5, SL, SR); v = -760 * g[:, 1]; sd = np.where(g[:, 0] < .5, -1, 1); x = PX + w * c1 - v * d1 + sd * (60 + 520 * g[:, 2]) * e; y = PY + w * d1 + v * c1 - (120 + 260 * g[:, 3]) * e + 900 * e * e; chip(f, x, y, g[:, 4] * 6.3 + (g[:, 5] - .5) * 16 * e, 9 + 22 * g[:, 6], np.tile([206., 232, 255], (90, 1)), np.full(90, .85)); rings(f, *at(SL, -RB), e, 200, WHITE, .4, 9)
        x, y = X[N]; b = float(s.z["br"][i]) if e < 0 else float(s.z["br"][int(s.tc * FPS)]) + 5 * e; dot(f, x, y, RB + 3, WHITE); dot(f, x, y, RB, (34, 46, 110)); shine(f, float(x - 10), float(y - 12), 30.0, np.array([150., 170, 255]), .75); [dot(f, x + 15 * math.cos(b + o) + 2, y + 15 * math.sin(b + o), 4.4, (8, 10, 26)) for o in (-2.1, -1.35, -.6)]; dot(f, x - 13, y - 15, 5, WHITE, .75)
        k = 1 - float(io((t - float(s.z["tip"])) / .3)); say(f, "16 LB", *at(-ARM, -RB * 2 - 44), 44, WHITE, k)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
