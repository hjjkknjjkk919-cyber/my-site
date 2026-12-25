"""s2d04 №10 «Спираль»: каждый заход шар влетает быстрее и прогрызает дальше; дойдёт ли до центра. Откуда: «Лазерный меч» 50qIQSMSgnk, 10-я механика, 4:14–4:44.
С кадров снято: спираль в 4 витка, вход справа, шар идёт по часовой стрелке (вниз, влево, вверх), канал набит плитками, каждая плитка отнимает ход, на подъёме шар встаёт (первый заход ≈ 0,55 витка, второй ≈ 1,65, третий ≈ 2,75),
скатывается назад, плитки восстанавливаются, и он влетает снова, быстрее; четвёртый заход доходит до центра, спираль рассыпается штрихами. Своё: плитки — лёд, шар — уголёк, лёд намерзает волной, скорость настоящая, звук треснувшего льда."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_10", ref="scratchpad/refv/50qIQSMSgnk")
PITCH, WALL, RBALL, TILE = 112.0, 6.0, 35.0, 29.0; G = 900.0; SUB = 40; CORE = 36.0; TURNS = 4.0
TH = np.linspace(0, 2 * np.pi * TURNS, 20001); MID = RI - PITCH * TH / (2 * np.pi) - PITCH / 2; S_ = np.r_[0, np.cumsum(.5 * (MID[1:] + MID[:-1]) * np.diff(TH))]; END = float(np.interp(MID[-1] * 0 + 2 * np.pi * 3.93, TH, S_)); NT = int(END // TILE)


def where(s):
    """Точка на середине канала: s — путь от входа (до входа — по касательной сверху)."""
    s = np.asarray(s, float); th = np.interp(s, S_, TH); r = RI - PITCH * th / (2 * np.pi) - PITCH / 2; return CX + r * np.cos(th), CY + r * np.sin(th), th


def run(v0, tmax=12.0, e=0.0, rec=None):
    """Заход: разгон на спуске, торможение на подъёме, плитка отнимает долю хода. Возвращает дальность (плиток) и время до остановки."""
    s, v, t, k = -60.0, v0, 0.0, 0; h = 1 / FPS / SUB; far = -60.0; stop = None; q = 0; br = []
    while t < tmax:
        if q % SUB == 0 and rec is not None: rec.append((s, v, k))
        th = float(np.interp(s, S_, TH)); v += G * math.cos(th) * (s > 0) * h - (120.0 if v > 0 else -120.0) * h * (stop is not None); s += v * h
        if v > 0 and s + RBALL > k * TILE and k < NT:
            if v * v > e: v = math.sqrt(v * v - e); br.append((t, k, v)); k += 1
            else: s = k * TILE - RBALL; v = -.30 * v
        if v <= 0 and stop is None and s > 0: stop = t
        if stop is not None and t > stop + .80: break
        if s >= END: stop = t; break
        t += h; q += 1
    return k, stop, br, s


def sim():
    e = 10800.0; goal = [int(np.interp(2 * np.pi * a, TH, S_) // TILE) for a in (.555, 1.60, 2.66)]; V0 = []
    for g in goal + [NT + 1]:                                                    # начальная скорость захода — та, что доводит ровно до нужной плитки
        a, b = 200.0, 4000.0
        for _ in range(30):
            m = (a + b) / 2; k, *_ = run(m, e=e)
            if g <= NT: a, b = (m, b) if k < g else (a, m)
            else: a, b = (m, b) if run(m, e=e)[3] < END else (a, m)
        V0.append(b * (1.0 if g <= NT else 1.10))
    rows, brk, rounds = [], [], []; t0 = 0.0
    for j, v in enumerate(V0):
        rec = []; k, stop, br, s = run(v, e=e, rec=rec); m = int(round((stop + (.62 if j < 3 else 0)) * FPS)); rounds.append((t0, v, k, t0 + stop, t0 + m / FPS)); brk += [(t0 + a, b, c, j) for a, b, c in br]; rows += [(*q, j) for q in rec[:m]]; t0 += m / FPS; print(f"заход {j + 1}: скорость {v:.0f}, плиток {k} из {NT}, встал на {stop:.2f} с")
    done = t0; n = len(rows) + int(1.15 * FPS); rows += [(END, 0.0, NT, 3)] * (n - len(rows)); A = np.array(rows, float); np.savez(OUT / "s10.npz", cnt=np.array(V0)[A[:, 3].astype(int)].round(-1), s=A[:, 0], v=A[:, 1], k=A[:, 2], j=A[:, 3], brk=np.array(brk), rounds=np.array(rounds), done=done); print("кадров", n, "=", round(n / FPS, 2), "центр на", round(done, 2))


@njit(cache=True)
def maps(H_, W_, S, N):
    """Для каждой точки экрана: номер плитки (дробный), место поперёк канала, расстояние до стенки, угол."""
    U, Wd, D = np.full((H_, W_), -1.0, np.float32), np.zeros((H_, W_), np.float32), np.full((H_, W_), 999.0, np.float32); m = len(S); dt = 2 * math.pi * TURNS / (m - 1)
    for y in range(H_):
        for x in range(W_):
            dx, dy = x + .5 - CX, y + .5 - CY; r = math.hypot(dx, dy)
            if r > RI + 12: continue
            th = math.atan2(dy, dx); th += 2 * math.pi * (th < 0); base = RI - PITCH * th / (2 * math.pi)
            for k in range(-1, 6):                                              # ближайшая стенка-линия
                a = th + 2 * math.pi * k
                if 0 <= a <= 2 * math.pi * TURNS: D[y, x] = min(D[y, x], abs(r - (RI - PITCH * a / (2 * math.pi))))
            k = math.floor((base - r) / PITCH); a = th + 2 * math.pi * k
            if k < 0 or a >= 2 * math.pi * TURNS: continue
            i = a / dt; q = int(i); s = S[q] + (S[min(m - 1, q + 1)] - S[q]) * (i - q); U[y, x] = s / TILE; Wd[y, x] = base - PITCH * k - r
    ends = ((CX + RI, CY), (CX + RI - PITCH * TURNS, CY))
    for x0, y0 in ends:
        for y in range(int(y0) - 8, int(y0) + 9):
            for x in range(int(x0) - 8, int(x0) + 9): D[y, x] = min(D[y, x], math.hypot(x + .5 - x0, y + .5 - y0))
    return U, Wd, D


@njit(cache=True)
def paint(dst, U, Wd, D, T, tone, front, wave, glow, N):
    """Лёд: брусок с фаской, матовая середина, светлые прожилки; виден там, где ещё не прогрызено (или уже намёрзло)."""
    H_, W_ = U.shape
    for y in range(H_):
        for x in range(W_):
            u = U[y, x]; d = D[y, x]
            if u >= 0 and u < N:
                k = int(u); show = 1.0 if k >= front else 0.0
                if wave > k: show = 1.0
                if show > 0:
                    f = (u - k) * TILE; L = TILE; r_ = 0.0; e = min(f, L - f); w = Wd[y, x]; q = min(e, w - 5.0, PITCH - 5.0 - w); a = cl(q - 1.2 + .5)
                    if a > 0:
                        z = tone[k]; m = w / PITCH; R0, G0, B0 = 78 + 96 * z - 30 * m, 92 + 150 * z - 34 * m, 238 + 14 * z - 14 * m
                        if q < 5.5: j = .42 if (w < 12 or f < 7) else -.24; R0 += (255 - R0) * j if j > 0 else R0 * j; G0 += (255 - G0) * j if j > 0 else G0 * j; B0 += (255 - B0) * j if j > 0 else B0 * j
                        c = abs((f - 14.5) + (w - 30 - 40 * T[k, 0]) * (T[k, 1] - .5) * 1.6)
                        if c < 1.5 and 14 < w < PITCH - 14: v = .40 * (1.5 - c) / 1.5; R0 += (255 - R0) * v; G0 += (255 - G0) * v; B0 += (255 - B0) * v
                        if wave > k and wave - k < 14: v = .85 * (1 - (wave - k) / 14); R0 += (255 - R0) * v; G0 += (255 - G0) * v; B0 += (255 - B0) * v
                        mixp(dst, y, x, R0, G0, B0, a)
            if d < 30: mixp(dst, y, x, 255, 255, 255, cl(WALL / 2 - d + .5) + (glow * (1 - (d - 3) / 27) ** 2 if d > 3 else 0.0))


class Scene(Fast):
    NO = 10; LABEL = "SPEED"; ROWS = [[("EVERY ROUND", WHITE)], [("IT GETS", WHITE), ("FASTER.", RED)], [("CAN IT REACH", WHITE)], [("THE", WHITE), ("CENTER?", RED)]]

    def setup(s):
        z = s.z; s.U, s.Wd, s.D = maps(H, W, S_, NT); r = np.random.default_rng(10); s.T = r.random((NT + 2, 2)); s.tone = np.clip(1.0 - .98 * (np.arange(NT + 2) / NT) ** .85 + r.normal(0, .07, NT + 2), 0, 1.08); s.done = float(z["done"]); s.last(s.done + .05, "CENTER!"); b = z["brk"]; m = 5; s.b = np.repeat(b, m, 0); n = len(s.b); x, y, th = where((s.b[:, 1] + r.random(n)) * TILE); w = r.uniform(-44, 44, n); s.b0 = np.c_[x + w * np.cos(th), y + w * np.sin(th)]
        v = np.clip(s.b[:, 2] * .55, 180, 900); a = th + np.pi / 2 + r.normal(0, .55, n); s.bv = np.c_[v * np.cos(a), v * np.sin(a) - 120] * r.uniform(.3, 1.1, n)[:, None]; s.bs = r.uniform(7, 19, n); s.ba = r.uniform(0, 6.3, n); s.bw = r.uniform(-14, 14, n); q = s.tone[s.b[:, 1].astype(int)][:, None]; s.bc = np.array([110., 130, 244]) + np.array([110., 112, 11]) * np.clip(q + r.normal(.1, .2, (n, 1)), 0, 1)

    def draw(s, f, i, t):
        z = s.z; j = int(z["j"][i]); R = z["rounds"]; front = z["k"][i]; wave = -1.0
        back = j < 3 and t > R[j, 3] + .16                                       # встал — лёд намерзает волной от входа
        if back: wave = min(front, (t - R[j, 3] - .16) / .40 * front)
        if t < s.done: paint(f, s.U, s.Wd, s.D, s.T, s.tone, front, wave, .10, NT)
        d = t - s.b[:, 0]; m = (d > 0) & (d < .9)
        if m.any(): q = d[m]; P = s.b0[m] + s.bv[m] * q[:, None]; P[:, 1] += 850 * q * q; chip(f, P[:, 0], P[:, 1], s.ba[m] + s.bw[m] * q, s.bs[m] * (1 - .35 * q), s.bc[m], np.clip((.9 - q) / .3, 0, 1))
        if t < s.done:
            pulse = 1 + .06 * math.sin(t * 9); shine(f, CX, CY, 90, np.array([255., 190, 60]), .8 * pulse); dot(f, CX, CY, CORE * pulse, (255, 214, 84)); dot(f, CX, CY, CORE * .62 * pulse, (255, 246, 214)); A = z["s"]; v = float(z["v"][i]); fade = 1.0 if not back else cl(1 - (t - R[j, 3] - .30) / .22)
            for g in range(10, 0, -1):
                b = max(int(round(R[j, 0] * FPS)), i - g); x, y, _ = where(A[b])
                if A[b] > -59: dot(f, x, y, RBALL * (1 - .055 * g), (255, 96 - 5 * g, 30), .17 * (1 - g / 11) * fade)
            x, y, th = where(A[i]); y = y + min(0.0, float(A[i])); shine(f, x, y, 110, np.array([255., 110, 30]), .55 * fade)
            if fade > 0: dot(f, x, y, RBALL, (255, 112, 34), fade); dot(f, x - 7, y - 8, RBALL * .60, (255, 176, 74), .8 * fade); dot(f, x - 11, y - 13, RBALL * .22, (255, 248, 226), .95 * fade)
        else:
            u = t - s.done; g = np.random.default_rng(3); n = 118; a = np.linspace(.2, 2 * np.pi * TURNS - .3, n); r = RI - PITCH * a / (2 * np.pi); v = g.uniform(380, 900, n); q = a + g.uniform(-3, 3, n) * u; x = CX + (r + v * u) * np.cos(a); y = CY + (r + v * u) * np.sin(a) + 900 * u * u; L = 15.0
            for k in range(n): c, e = math.cos(q[k] + np.pi / 2), math.sin(q[k] + np.pi / 2); shape(f, [(x[k] - L * c - 3 * e, y[k] - L * e + 3 * c), (x[k] + L * c - 3 * e, y[k] + L * e + 3 * c), (x[k] + L * c + 3 * e, y[k] + L * e - 3 * c), (x[k] - L * c + 3 * e, y[k] - L * e - 3 * c)], WHITE)
            for w, c, d in ((900, (255, 204, 70), 9), (640, (255, 120, 40), 13), (430, (255, 250, 235), 6)): e = 1 - math.exp(-u / .28); dot(f, CX, CY, 40 + w * e, c, .9 * cl(1 - u / .75), max(0.0, 40 + w * e - d - 8 * (1 - e))) if u < .75 else None
            f += 80 * math.exp(-u / .06); shine(f, CX, CY, 420, np.array([255., 220, 150]), 1.2 * math.exp(-u / .10))


if __name__ == "__main__": main(SPEC, sim, Scene, ((255.5, .9), (256.6, 2.0), (263.0, 5.6), (270.8, 11.6), (278.4, 15.6), (281.4, 18.6)), __file__)
