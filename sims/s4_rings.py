"""s2d04 №23 «Бамбуковые кольца»: двенадцать колец, в каждом один проём, все крутятся; шарик бьётся изнутри и ищет выход, пройденное кольцо рассыпается. Откуда: «Змея» 9rIpGvxLe84, 5-я механика, 1:47–2:11.
С раскадровки снято: 12 колец от 0,21 до 1,0 радиуса, шаг 0,073; проём 60–100°, крутятся в разные стороны и с разной скоростью; шарик стартует в середине, летит без тяжести с постоянной скоростью; кольцо, из которого он вышел, рассыпается.
Осталось колец: 12 (1,4 с), 8 (6,3 с), 5 (11,2 с), 3 (16,2 с), 0 (21 с, шарик улетел вправо вверх).
Своё: кольца — согнутые стволы бамбука с узлами, от молодого зелёного к медовому; лопаются по узлам, волной от места выхода, щепки падают. Звук — полый бамбук «ток»: чем больше кольцо, тем ниже и громче."""
import math
import numpy as np
from numba import njit, prange
from s4_fast import *

SPEC = dict(tag="s4_23", ref="scratchpad/scan/sb/9rIpGvxLe84")
NR = 12; R0, DR = 105.0, 35.0; WB = 6.5; RB = 12.0; SUB = 24; GAP = .90; V0, V1 = 820.0, 1650.0
RAD = R0 + DR * np.arange(NR); NODE = np.round(2 * np.pi * RAD / 64).astype(int)


@njit(cache=True)
def run(seed, gap, cap, full):
    """Полёт шарика. Возвращает мгновения выхода, углы выхода, удары (t, x, y, кольцо, 0 стенка / 1 край проёма, насколько близко к проёму) и, если full, положение по кадрам."""
    r = np.random; r.seed(seed); A = r.uniform(0, 2 * math.pi, 12); O = np.array([(1 if k % 2 else -1) * r.uniform(.55, 1.2) for k in range(12)]); a = r.uniform(0, 2 * math.pi); x, y = 0.0, 0.0; ux, uy = math.cos(a), math.sin(a)
    out = np.full(12, -1.0); ang = np.zeros(12); hits = np.zeros((600, 6)); nh = 0; k = 0; h = 1 / 60 / 24; F = int(cap * 60); pos = np.zeros((F, 2)); last = -1.0
    for f in range(F):
        pos[f, 0], pos[f, 1] = x, y
        for q in range(24):
            t = f / 60 + q * h; v = V0 + (V1 - V0) * min(k, 11) / 11; x += ux * v * h; y += uy * v * h
            if k > 11:
                if math.hypot(x, y) > 1300: return out, ang, hits[:nh], pos[:f + 1], A, O, k
                continue
            d = math.hypot(x, y); R = 105.0 + 35.0 * k
            if d < R - 18.5: continue
            th = math.atan2(y, x); g = A[k] + O[k] * t; e = (th - g + math.pi) % (2 * math.pi) - math.pi     # угол от середины проёма
            if d > R + 2 and abs(e) < gap / 2 + .1: out[k] = t; ang[k] = th; k += 1; continue
            nx = ny = 0.0; kind = 0
            if abs(e) >= gap / 2: nx, ny = -x / d, -y / d; pen = d - (R - 18.5)
            else:
                pen = -1.0
                for s in (-1, 1):
                    b = g + s * gap / 2; cx, cy = R * math.cos(b), R * math.sin(b); dx, dy = x - cx, y - cy; z = math.hypot(dx, dy)
                    if z < 18.5: nx, ny = dx / z, dy / z; pen = 18.5 - z; kind = 1
                if pen < 0: continue
            x += nx * pen; y += ny * pen; vn = ux * nx + uy * ny
            if vn < 0:
                ux -= 2 * vn * nx; uy -= 2 * vn * ny; tx, ty = -ny, nx
                if kind == 0:                                                   # вращение кольца чуть подкручивает
                    w = O[k] * R / v; tx, ty = -y / d, x / d; vt = ux * tx + uy * ty; vt += .14 * (w - vt); vt = min(.90, max(-.90, vt)); vr = -math.sqrt(1 - vt * vt); ux, uy = vt * tx + vr * x / d, vt * ty + vr * y / d
                if nh < 600: hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, x, y, k, kind, abs(e) - gap / 2; nh += 1
    return out, ang, hits[:nh], pos, A, O, k


@njit(cache=True)
def score(seed, gap):
    """Хороший запуск: счёт падает как в примере, последнее кольцо держит дольше всех, есть промахи рядом с проёмом."""
    out, ang, h, p, A, O, k = run(seed, gap, 24.0, False)
    if k < 12: return 1e9, 0.0
    T = out; w = np.empty(12); w[0] = T[0]
    for i in range(1, 12): w[i] = T[i] - T[i - 1]
    s = 0.0
    if not 20.9 < T[11] < 21.9: s += 50 + 20 * abs(T[11] - 21.4)
    s += 6 * max(0.0, w.max() - 3.8) + 8 * max(0.0, 2.6 - w[11]) + 5 * max(0.0, .5 - T[0]); goal = np.array([1.5, 2.6, 3.9, 5.4, 7.2, 9.0, 11.0, 13.2, 15.2, 17.2, 19.0, 21.4])
    for i in range(12): s += .5 * abs(T[i] - goal[i])
    m = 0
    for i in range(len(h)):
        if h[i, 3] == 11 and (h[i, 4] == 1 or h[i, 5] < .13): m += 1
    return s - 1.2 * min(m, 3) + (9.0 if math.cos(ang[11]) < .1 else 0.0), float(m)      # вылетает не в надпись


@njit(cache=True, parallel=True)
def scan(n, gap):
    o = np.zeros(n)
    for i in prange(n): o[i] = score(i + 1, gap)[0]
    return o


def sim(seed=0, gap=GAP):
    if not seed:
        S = scan(60000, gap); j = np.argsort(S)[:6]; print("лучшие:", [(int(i) + 1, round(float(S[i]), 2)) for i in j]); seed = int(j[0]) + 1
    out, ang, h, p, A, O, k = run(int(seed), gap, 24.0, True); F = int((out[11] + 1.05) * FPS); p = np.r_[p, np.repeat(p[-1:], max(0, F - len(p)), 0)][:F]; cnt = 12 - np.searchsorted(out, np.arange(F) / FPS, "right")
    np.savez(OUT / "s23.npz", cnt=cnt, p=p, out=out, ang=ang, hits=h, A=A, O=O, gap=gap, seed=seed); print("№23:", F, "кадров =", round(F / FPS, 2), "с; выходы", out.round(2), "ударов", len(h), "в последнем кольце", int((h[:, 3] == 11).sum()), "по краям", int(h[:, 4].sum()))


WAVE = .17                                                                       # за столько трещина обегает кольцо
PAL = np.array([(214, 232, 128), (150, 206, 92), (84, 168, 88), (146, 164, 74), (222, 178, 86), (206, 128, 66)], float)
COL = np.array([[np.interp(k / (NR - 1) * 5, range(6), PAL[:, q]) for q in range(3)] for k in range(NR)])


@njit(cache=True)
def hoops(dst, G, gap, brk, ex, ox, oy, C, N):
    """Все кольца разом: ствол круглый в сечении, узлы чуть толще и темнее; у лопнувшего видно только то, куда трещина ещё не дошла."""
    for y in range(max(0, int(540 - 512)), min(dst.shape[0], int(540 + 512))):
        for x in range(int(1235 - 512), min(dst.shape[1], int(1235 + 512))):
            dx, dy = x + .5 - 1235.0, y + .5 - 540.0; d = math.hypot(dx, dy); k = int((d - 105.0) / 35.0 + .5)
            if k < 0 or k > 11 or brk[k] > .17: continue
            R = 105.0 + 35.0 * k; dx -= ox[k]; dy -= oy[k]; d = math.hypot(dx, dy); u = d - R
            if abs(u) > 9.5: continue
            th = math.atan2(dy, dx)
            if brk[k] >= 0 and abs((th - ex[k] + math.pi) % (2 * math.pi) - math.pi) < brk[k] / .17 * math.pi: continue
            e = (th - G[k] + math.pi) % (2 * math.pi) - math.pi; s = (abs(e) - gap / 2) * R; v = cl(s + .5)
            if v <= 0: continue
            L = (2 * math.pi - gap) * R; a = ((e - gap / 2) % (2 * math.pi)) * R; sp = L / N[k]; q = a % sp; j = int(a / sp); dn = min(q, sp - q); w = 6.5 + 1.7 * math.exp(-(dn / 2.6) ** 2); v *= cl(w - abs(u) + .5)
            if v <= 0: continue
            n = max(-1.0, min(1.0, u / w)); m = -.55 * dx / d - .83 * dy / d; sh = .46 + .50 * math.sqrt(1 - n * n) + .13 * n * m; sh *= 1.0 + .05 * (((j * 7) % 5) / 2.0 - 1)
            if dn < 1.3: sh *= .52
            elif dn < 3.6: sh *= 1.16
            if s < 3.2: sh = 1.25 - .25 * abs(n)
            hi = .42 * math.exp(-((n - .42 * m) / .24) ** 2) * (1.0 if dn > 3 else .3); mixp(dst, y, x, min(255.0, C[k, 0] * sh + (255 - C[k, 0]) * hi), min(255.0, C[k, 1] * sh + (255 - C[k, 1]) * hi), min(255.0, C[k, 2] * sh + (255 - C[k, 2]) * hi), v)


class Scene(Fast):
    NO = 23; LABEL = "RINGS TO GO"; ROWS = [[("ONE", WHITE), ("GAP", RED)], [("IN EVERY RING.", WHITE)], [("HOW LONG", WHITE)], [("TO GET OUT?", WHITE)]]

    def setup(s):
        z = s.z; s.A, s.O, s.gap, s.out, s.ex = z["A"], z["O"], float(z["gap"]), z["out"], z["ang"]; s.last(s.out[-1] + .10, f"OUT IN {s.out[-1]:.0f} SECONDS!"); r = np.random.default_rng(23); s.S = []
        for k in range(NR):                                                     # щепки: каждое колено колется вдоль надвое
            T, R, N = s.out[k], RAD[k], NODE[k]; g = s.A[k] + s.O[k] * T; sp = (2 * np.pi - s.gap) / N; w = g + s.gap / 2 + (np.arange(N) + .5) * sp; d = (w - s.ex[k] + np.pi) % (2 * np.pi) - np.pi
            for j in range(N):
                for h in (-1, 1):
                    a = w[j]; rad = np.array([np.cos(a), np.sin(a)]); tan = np.array([-rad[1], rad[0]]); kick = math.exp(-(d[j] / .42) ** 2); L = sp * R * r.uniform(.42, .56); c = r.uniform(-.25, .25) * L
                    s.S.append((T + abs(d[j]) / np.pi * WAVE, *(rad * (R + h * 2.6) + tan * c), *(rad * r.uniform(-60, 190) + tan * (s.O[k] * R + r.uniform(-90, 90)) + rad * kick * r.uniform(150, 620) - (0, r.uniform(0, 150))), a + np.pi / 2, r.normal(0, 6.5), L, r.uniform(1.6, 3.4), k, r.uniform(.72, 1.12), r.uniform(-.5, .5)))
        s.S = np.array(sorted(s.S)); s.h = z["hits"]

    def draw(s, f, i, t):
        z = s.z; G = s.A + s.O * t; brk = np.where(t >= s.out, t - s.out, -1.0); ox, oy = np.zeros(NR), np.zeros(NR); j = np.searchsorted(s.h[:, 0], t, "right") - 1
        while j >= 0 and t - s.h[j, 0] < .30:                                   # от удара кольцо вздрагивает
            u = t - s.h[j, 0]; k = int(s.h[j, 3]); q = s.h[j, 1:3] / np.hypot(*s.h[j, 1:3]); a = 5.0 * math.exp(-u / .07) * math.sin(min(u / .022, 1) * math.pi / 2) * math.cos(u * 46); ox[k] += q[0] * a; oy[k] += q[1] * a; j -= 1
        a, b = np.searchsorted(s.S[:, 0], [t - 1.15, t], "right")
        for q in s.S[a:b]:                                                      # щепки падают за кольцами
            u = t - q[0]; x, y = CX + q[1] + q[3] * u, CY + q[2] + q[4] * u + 850 * u * u; an = q[5] + q[6] * u; al = min(1.0, (1.15 - u) / .35)
            if y > H + 40 or al <= 0: continue
            c, n = np.array([math.cos(an), math.sin(an)]) * q[7], np.array([-math.sin(an), math.cos(an)]) * q[8]; o = np.array([x, y]); col = COL[int(q[9])] * q[10]; shape(f, [o - c, o - c * .55 + n, o + c * (.6 + .3 * q[11]) + n * .8, o + c, o + c * .5 - n, o - c * .7 - n * .8], np.minimum(255, col * 1.18 + 14), col * .72, al)
        hoops(f, G, s.gap, brk, s.ex, ox, oy, COL, NODE.astype(np.int64))
        p = z["p"]; m = 15; q = np.arange(max(0, i - m), i); g = np.array([(p[max(0, w - 1)] * (1 - v) + p[w] * v) for w in range(max(1, i - m), i + 1) for v in (0, .34, .67)]).reshape(-1, 2)
        if len(g): n = np.linspace(0, 1, len(g)); disc(f, CX + g[:, 0], CY + g[:, 1], np.zeros(len(g)), 2 + (RB - 3) * n, np.repeat(np.array([[255., 214, 170]]), len(g), 0), .11 * n ** 1.6)
        j = np.searchsorted(s.h[:, 0], t, "right") - 1
        while j >= 0 and t - s.h[j, 0] < .24: u = (t - s.h[j, 0]) / .24; e = s.h[j]; w = np.hypot(e[1], e[2]); k = (w + RB) / w; dot(f, CX + e[1] * k, CY + e[2] * k, 5 + 24 * u, (255, 250, 230), .85 * (1 - u) ** 1.5, max(0, 5 + 24 * u - 3.4 * (1 - u))); j -= 1
        x, y = CX + p[i, 0], CY + p[i, 1]; shine(f, x, y, 40.0, np.array([120., 70, 50]), .55); ball(f, x, y, RB, (240, 62, 46))


if __name__ == "__main__":
    main(SPEC, sim, globals().get("Scene"), ((108.2, .8), (108.7, 1.3), (113.6, 6.2), (118.5, 11.2), (123.5, 16.2), (128.4, 21.9)), __file__, 489)
