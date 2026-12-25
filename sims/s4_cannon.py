"""s2d04 №24 «Пушка»: коснулись два шарика — пушка стреляет ещё одним. Откуда: «Меч» 50qIQSMSgnk, 17-я механика, 7:53–8:19.
С кадров снято: пушка в центре (круг 0,06 радиуса и короткий ствол) крутится, оборот за 1,6–2 с; тяжесть, шарики очень прыгучие; сначала два шарика, потом каждое столкновение — новый выстрел; струя летит спиралью, внизу копится куча;
в конце круг рвётся на штрихи, шарики сыплются вниз, пушка остаётся. Счёт 2 (6 с), 4, 7, 25, 114, 278, 465, 655, 876, 1 000.
Своё: шарики для пинг-понга (белые и оранжевые), красная хлопушка-пушка с отдачей и конфетти; круг лопается, когда выстрелу больше некуда выйти. Звук — пинг-понг и «туп» пушки."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_24", ref="scratchpad/refv/50qIQSMSgnk")
RB = 14.0; G = 620.0; VM = 700.0; RC = 34.0; MZ = 66.0; TURN = 1.75; SUB = 8; NMAX = 1700; GAP = .0076; WAIT = .055


@njit(cache=True)
def step(P, V, R, on, n, h, hits, nh, t, wall, g, mute):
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
                k = v * (.97 if v > 45 else .5); V[i, 0] -= ux * k; V[i, 1] -= uy * k; V[j, 0] += ux * k; V[j, 1] += uy * k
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
                    k = v * (1.975 if v > 45 else 1.0); V[i, 0] -= ux * k; V[i, 1] -= uy * k
                    if v > 45 and it == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, P[i, 0], P[i, 1], v, 1; nh += 1
    for i in range(n):
        if not on[i]: continue
        mute[i] -= h; dx, dy = P[i, 0] - Q[i, 0], P[i, 1] - Q[i, 1]; d = math.hypot(dx, dy); z = math.hypot(V[i, 0], V[i, 1])
        if d > 7.0: P[i, 0] = Q[i, 0] + dx / d * 7.0; P[i, 1] = Q[i, 1] + dy / d * 7.0
        if z > 1100: V[i, 0] *= 1100 / z; V[i, 1] *= 1100 / z
    return nh, c


@njit(cache=True)
def free(P, R, on, n, x, y, r):
    """Свободно ли у дула."""
    m = 1e9
    for i in range(n):
        if on[i]: m = min(m, math.hypot(P[i, 0] - x, P[i, 1] - y) - R[i] - r)
    return m


def sim(seed=1, cap=23.0, quiet=False):
    r = np.random.default_rng(int(seed)); P, V, R = np.zeros((NMAX, 2)), np.zeros((NMAX, 2)), np.full(NMAX, RB); on = np.zeros(NMAX, bool); mute = np.zeros(NMAX); hits = np.zeros((900000, 5)); nh = n = 0; h = 1 / FPS / SUB; a0 = r.uniform(0, 2 * np.pi); turn = 2 * np.pi / TURN * r.uniform(.92, 1.08) * r.choice([-1, 1]); rec = Rec(); shots = []; owe = []; plan = [.06, .06 + r.uniform(.18, .45)]; last = -9.0; boom = None; stuck = 0.0; big = False
    def fire(t):
        nonlocal n, last
        a = a0 + turn * t; u = np.array([math.cos(a), math.sin(a)]); q = CC + u * MZ
        if n >= NMAX or free(P, R, on, n, q[0], q[1], RB) < -.30 * RB: return False
        P[n] = q; V[n] = u * VM * r.uniform(.97, 1.03) + np.array([-u[1], u[0]]) * turn * MZ; on[n] = True; mute[n] = .02; n += 1; last = t; shots.append((t, a, *q)); return True
    f = 0; end = None
    while end is None or f < end:
        t0 = f / FPS; m = n; rec.shot(P[:n], R[:n], on[:n], cnt=n if boom is None else big, ang=a0 + turn * t0)
        for k in range(SUB):
            t = t0 + k * h
            if plan and t >= plan[0]: fire(t); plan.pop(0)
            if owe and t >= owe[0] + WAIT and t - last >= GAP:
                if fire(t): owe.pop(0); stuck = 0.0
                else: stuck += h
            nh, c = step(P, V, R, on, n, h, hits, nh, t, boom is None, G if boom is None else 1500.0, mute); owe += [t] * min(c, 400 - len(owe)) if c and len(owe) < 400 else []
        f += 1
        if boom is None and (stuck > .30 or f >= cap * FPS):
            boom = f / FPS; big = n; end = f + int(1.35 * FPS); i = np.where(on[:n])[0]; d = P[i] - CC; l = np.hypot(*d.T)[:, None] + 1e-9; V[i] = V[i] * .3 + d / l * (120 + 420 * l / RI) * r.uniform(.6, 1.25, (len(i), 1)) + r.normal(0, 50, (len(i), 2)) - (0, 120)
        on[:n] &= P[:n, 1] < H + 200
    s = np.array(shots); T = s[:, 0]; w = [int((T <= q).sum()) for q in range(2, 23, 2)]
    if not quiet: rec.save(24, shots=s, hits=hits[:nh], boom=boom, turn=turn, a0=a0, seed=seed)
    print(seed, "третий", round(float(T[2]), 2) if len(T) > 2 else None, "счёт через 2 с:", w, "лопнул", round(boom, 2), "шаров", big, "ударов", nh); return boom


if __name__ == "__main__":
    main(SPEC, sim, globals().get("Scene"), ((474.8, 1.5), (479.6, 5.5), (483.6, 9.5), (486.7, 12.5), (491.35, 17.0), (497.55, 22.3)), __file__)
