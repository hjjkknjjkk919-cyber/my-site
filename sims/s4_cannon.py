"""s2d04 №24 «Пушка»: коснулись два шарика — пушка стреляет ещё одним. Откуда: «Меч» 50qIQSMSgnk, 17-я механика, 7:53–8:19.
С кадров снято: пушка в центре (круг 0,06 радиуса и короткий ствол) крутится, оборот за 2,4 с; выстрел 2,4 радиуса в секунду, в струе шарики идут вплотную; тяжесть, шарики очень прыгучие; сначала два шарика, потом каждое столкновение — новый выстрел; струя летит спиралью, внизу копится куча;
в конце круг рвётся на штрихи, шарики сыплются вниз, пушка остаётся. Счёт 2 (6 с), 4, 7, 25, 114, 278, 465, 655, 876, 1 000.
Своё: у пушки три ствола, стреляют по очереди — три струи; шарики для пинг-понга (белые и оранжевые), отдача и конфетти; круг лопается, когда выстрелу больше некуда выйти. Звук — пинг-понг и «туп» пушки."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_24", ref="scratchpad/refv/50qIQSMSgnk")
RB = 14.0; G = 620.0; VM = 1170.0; RC = 34.0; MZ = 66.0; TURN = 2.4; ARMS = 3; SUB = 8; NMAX = 1700; GAP = .0076; WAIT = .055; EB, EW, FREE = .995, 1.99, 1.15; TIGHT = .012


@njit(cache=True)
def step(P, V, R, on, n, h, hits, nh, t, wall, g, mute, eb, ew):
    """Тяжесть, шар о шар и о круг почти упруго; мелкие касания в куче не отскакивают и столкновением не считаются. Возвращает число ударов и столкновений."""
    Q = P[:n].copy(); c = 0
    for i in range(n):
        if on[i]: V[i, 1] += g * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
    I, J, rm = near(P, R, on, n, .20)
    for it in range(6):
        for m in range(len(I)):
            i, j = I[m], J[m]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = R[i] + R[j]; d2 = dx * dx + dy * dy
            if d2 >= s * s: continue
            d = math.sqrt(d2) + 1e-6; ux, uy = dx / d, dy / d; e = min(3.0, (s - d) / 2); P[i, 0] -= ux * e; P[i, 1] -= uy * e; P[j, 0] += ux * e; P[j, 1] += uy * e; v = -((V[j, 0] - V[i, 0]) * ux + (V[j, 1] - V[i, 1]) * uy)
            if v > 0:
                k = v * (eb if v > 45 else .5); V[i, 0] -= ux * k; V[i, 1] -= uy * k; V[j, 0] += ux * k; V[j, 1] += uy * k
                if v > 45 and it == 0:
                    if mute[i] <= 0 and mute[j] <= 0: c += 1
                    if nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, (P[i, 0] + P[j, 0]) / 2, (P[i, 1] + P[j, 1]) / 2, v, 0; nh += 1
        for i in range(n):
            if not on[i]: continue
            dx, dy = P[i, 0] - 1235.0, P[i, 1] - 540.0; d = math.hypot(dx, dy)
            if d < 34.0 + R[i] and d > 1e-6:
                ux, uy = dx / d, dy / d; e = min(4.0, 34.0 + R[i] - d); P[i, 0] += ux * e; P[i, 1] += uy * e; v = -(V[i, 0] * ux + V[i, 1] * uy)
                if v > 0:
                    k = v * (1.8 if v > 45 else 1.0); V[i, 0] += ux * k; V[i, 1] += uy * k
                    if v > 45 and it == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, P[i, 0], P[i, 1], v, 2; nh += 1
            elif wall and d > 490.0 - R[i]:
                ux, uy = dx / d, dy / d; P[i, 0] = 1235.0 + ux * (490.0 - R[i]); P[i, 1] = 540.0 + uy * (490.0 - R[i]); v = V[i, 0] * ux + V[i, 1] * uy
                if v > 0:
                    k = v * (ew if v > 45 else 1.0); V[i, 0] -= ux * k; V[i, 1] -= uy * k
                    if v > 45 and it == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, P[i, 0], P[i, 1], v, 1; nh += 1
    for i in range(n):
        if not on[i]: continue
        mute[i] -= h; dx, dy = P[i, 0] - Q[i, 0], P[i, 1] - Q[i, 1]; d = math.hypot(dx, dy); z = math.hypot(V[i, 0], V[i, 1])
        if d > 7.0: P[i, 0] = Q[i, 0] + dx / d * 7.0; P[i, 1] = Q[i, 1] + dy / d * 7.0
        if z > 1500: V[i, 0] *= 1500 / z; V[i, 1] *= 1500 / z
    return nh, c


@njit(cache=True)
def squeeze(P, R, on, n):
    """Насколько шарики вжаты друг в друга и в круг (среднее, в частях диаметра) — давление в круге."""
    I, J, rm = near(P, R, on, n, .02); w = np.zeros(n)
    for m in range(len(I)):
        i, j = I[m], J[m]; s = R[i] + R[j]; d = math.hypot(P[j, 0] - P[i, 0], P[j, 1] - P[i, 1])
        if d < s: e = (s - d) / s; w[i] = max(w[i], e); w[j] = max(w[j], e)
    return w[on[:n]].mean() if n else 0.0


@njit(cache=True)
def free(P, R, on, n, x, y, r):
    """Свободно ли у дула."""
    m = 1e9
    for i in range(n):
        if on[i]: m = min(m, math.hypot(P[i, 0] - x, P[i, 1] - y) - R[i] - r)
    return m


def sim(seed=4, cap=23.0, quiet=False):
    r = np.random.default_rng(int(seed)); P, V, R = np.zeros((NMAX, 2)), np.zeros((NMAX, 2)), np.full(NMAX, RB); on = np.zeros(NMAX, bool); mute = np.zeros(NMAX); hits = np.zeros((900000, 5)); nh = n = 0; h = 1 / FPS / SUB; a0 = r.uniform(0, 2 * np.pi); turn = 2 * np.pi / TURN * r.uniform(.92, 1.08) * r.choice([-1, 1]); rec = Rec(); shots = []; owe = []; plan = [.06, .06 + r.uniform(.18, .45)]; last = -9.0; boom = None; stuck = tight = 0.0; far = []; big = False
    def fire(t):
        nonlocal n, last
        for k in range(ARMS):                                                   # очередь за следующим стволом; закрыт кучей — стреляет другой
            b = (n + k) % ARMS; a = a0 + turn * t + 2 * math.pi / ARMS * b; u = np.array([math.cos(a), math.sin(a)]); q = CC + u * MZ
            if n < NMAX and free(P, R, on, n, q[0], q[1], RB) > -FREE * RB: break
        else: return False
        P[n] = q; V[n] = u * VM * r.uniform(.98, 1.02) + np.array([-u[1], u[0]]) * turn * MZ; on[n] = True; mute[n] = .02; n += 1; last = t; shots.append((t, a, *q, b)); return True
    f = 0; end = None
    while end is None or f < end:
        t0 = f / FPS; m = n; rec.shot(P[:n], R[:n], on[:n], cnt=n, ang=a0 + turn * t0)
        for k in range(SUB):
            t = t0 + k * h
            if plan and t >= plan[0]: fire(t); plan.pop(0)
            if owe and t >= owe[0] + WAIT and t - last >= GAP:
                if fire(t): owe.pop(0); stuck = 0.0
                else: stuck += h
            nh, c = step(P, V, R, on, n, h, hits, nh, t, boom is None, G if boom is None else 1500.0, mute, EB, EW); owe += [t] * min(c, 400 - len(owe)) if c and len(owe) < 400 else []
        f += 1; tight += (squeeze(P, R, on, n) - tight) * .15; far.append(tight)
        if boom is None and (tight > TIGHT or f >= cap * FPS):                    # тесно так, что круг не выдержал
            boom = f / FPS; big = n; end = f + int(1.35 * FPS); i = np.where(on[:n])[0]; d = P[i] - CC; l = np.hypot(*d.T)[:, None] + 1e-9; V[i] = V[i] * .3 + d / l * (120 + 420 * l / RI) * r.uniform(.6, 1.25, (len(i), 1)) + r.normal(0, 50, (len(i), 2)) - (0, 120)
        on[:n] &= P[:n, 1] < H + 200
    s = np.array(shots); T = s[:, 0]; w = [int((T <= q).sum()) for q in range(2, 23, 2)]
    if not quiet: rec.save(24, shots=s, hits=hits[:nh], boom=boom, turn=turn, a0=a0, seed=seed)
    print(seed, "третий", round(float(T[2]), 2) if len(T) > 2 else None, "счёт через 2 с:", w, "лопнул", round(boom, 2), "шаров", big, "ударов", nh, "давление", [round(float(far[min(len(far) - 1, int(q * 60))]), 3) for q in (12, 14, 16, 18, 19, 20, 21, 22)]); return boom


COL = np.array([(250, 250, 244), (255, 146, 38), (255, 212, 66)], float); CONF = np.array([(255, 82, 92), (255, 206, 70), (74, 190, 255), (120, 222, 120), (244, 130, 214), (250, 250, 250)], float)


@njit(cache=True)
def pong(dst, X, Y, R, C):
    """Шарик для пинг-понга: матовый, мягкая тень снизу, тонкий тёмный край, чтобы в куче каждый был виден."""
    for i in range(len(X)):
        r = R[i]
        for py in range(max(0, int(Y[i] - r - 1)), min(dst.shape[0], int(Y[i] + r + 2))):
            for px in range(max(0, int(X[i] - r - 1)), min(dst.shape[1], int(X[i] + r + 2))):
                dx, dy = (px + .5 - X[i]) / r, (py + .5 - Y[i]) / r; d = math.sqrt(dx * dx + dy * dy); v = cl((1 - d) * r + .5)
                if v <= 0: continue
                k = (.56 + .44 * cl((.90 - d) * r)) * (1.0 - .20 * max(0.0, dx * .45 + dy * .85) * d); h = .55 * cl((.24 - math.hypot(dx + .32, dy + .40)) * r + .5)
                for c in range(3): u = C[i, c] * k; dst[py, px, c] += (u + (255 - u) * h - dst[py, px, c]) * v


class Scene(Fast):
    NO = 24; LABEL = "BALLS"; ROWS = [[("TWO BALLS", WHITE), ("TOUCH?", RED)], [("ONE MORE SHOT.", WHITE)], [("CAN IT EVER", WHITE)], [("STOP?", WHITE)]]

    def setup(s):
        z = s.z; s.q = z["shots"]; s.boom = float(z["boom"]); s.last(s.boom + .06, "NOPE!"); r = np.random.default_rng(24); h = z["hits"]; s.h = h[h[:, 4] == 0]; s.C = COL[s.q[:, 4].astype(int)]; B = []
        T = s.q[:, 0]; m = np.searchsorted(T, T + .15) - np.searchsorted(T, T - .15)
        for i, (t, a, x, y, b) in enumerate(s.q):                               # конфетти из ствола, на скорострельности — реже
            for _ in range(5 if m[i] < 4 else 1): v = r.uniform(90, 420); w = a + r.normal(0, .34); B.append((t, x, y, v * math.cos(w), v * math.sin(w) - 60, r.uniform(0, 6.3), r.uniform(-9, 9), r.uniform(4, 7.5), r.integers(6), r.uniform(.7, 1.25)))
        for _ in range(260): w = r.uniform(0, 6.283); v = r.uniform(60, 760); B.append((s.boom + r.uniform(0, .05), CX + RI * math.cos(w), CY + RI * math.sin(w), v * math.cos(w), v * math.sin(w) - r.uniform(100, 620), r.uniform(0, 6.3), r.uniform(-9, 9), r.uniform(6, 13), r.integers(6), 1.6))
        B = np.array(B); s.B = B[np.argsort(B[:, 0])]

    def draw(s, f, i, t):
        z = s.z; ok = t < s.boom; u = t - s.boom
        if ok: circle(f, CX, CY, RI, 8.0, np.array(WHITE, float))
        else: broken(f, u, 7, 30, WHITE, 640.0, 200.0, 1700.0)
        a, b = np.searchsorted(s.B[:, 0], [t - 1.6, t], "right"); q = s.B[a:b]; w = t - q[:, 0]; q, w = q[w < q[:, 9]], w[w < q[:, 9]]
        if len(q): e = (1 - np.exp(-w * 2.6)) / 2.6; chip(f, q[:, 1] + q[:, 3] * e + 9 * np.sin(w * 7 + q[:, 5]), q[:, 2] + q[:, 4] * e + 210 * w * w, q[:, 5] + q[:, 6] * w, q[:, 7] * (.45 + .55 * np.abs(np.cos(w * 6 + q[:, 5]))), CONF[q[:, 8].astype(int)], np.clip((q[:, 9] - w) / .3, 0, 1))
        p, r, j = s.at(i); pong(f, p[:, 0], p[:, 1], r, s.C[j])
        a, b = np.searchsorted(s.h[:, 0], [t - .22, t], "right")
        for h in s.h[max(a, b - 14):b]: k = (t - h[0]) / .22; g = 1.0 if b - a < 5 else .55; dot(f, h[1], h[2], 6 + 30 * k * g, (255, 255, 255), .9 * g * (1 - k) ** 1.4, max(0.0, 6 + 30 * k * g - 3.6 * (1 - k)))
        A = float(z["ang"][i]); k = np.searchsorted(s.q[:, 0], t, "right") - 1; back = np.zeros(ARMS)
        for m in range(max(0, k - 5), k + 1): v = (t - s.q[m, 0]) / .10; back[int(s.q[m, 4])] = max(back[int(s.q[m, 4])], 1 - v if v < 1 else 0.0)
        for m in range(ARMS):
            c, n = math.cos(A + 2 * math.pi / ARMS * m), math.sin(A + 2 * math.pi / ARMS * m); o = -9 * back[m]; at = lambda x, y: (CX + c * (x + o) - n * y, CY + n * (x + o) + c * y)
            shape(f, [at(18, -15), at(58, -19), at(58, 19), at(18, 15)], (70, 14, 20)); shape(f, [at(20, -12.5), at(56, -16.5), at(56, 16.5), at(20, 12.5)], (236, 52, 60), (196, 30, 44)); shape(f, [at(40, -14.9), at(47, -15.6), at(47, 15.6), at(40, 14.9)], COL[m]); shape(f, [at(56, -19), at(62, -19.5), at(62, 19.5), at(56, 19)], (255, 226, 190))
        dot(f, CX, CY, 34, (70, 14, 20)); dot(f, CX, CY, 31.5, (236, 52, 60)); dot(f, CX, CY, 20, (255, 226, 190)); dot(f, CX, CY, 16.5, (196, 30, 44)); dot(f, CX - 5, CY - 6, 4.2, (255, 190, 180), .8)


if __name__ == "__main__":
    main(SPEC, sim, globals().get("Scene"), ((474.8, 1.5), (479.6, 5.5), (483.6, 9.5), (486.7, 12.5), (491.35, 17.0), (497.55, 22.3)), __file__)
