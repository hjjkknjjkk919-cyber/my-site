"""s2d06 №25 «Ветка»: сколько дракончиков она выдержит? Откуда: 2D Physics sHwyyvWlyI, «How many birds land before the branch snaps?», 7:30–7:52.
С кадров снято: ветка торчит из ствола, на неё одна за другой садятся птицы, счётчик 4 → 14, ветка гнётся всё ниже и ломается. Своё: не птицы, а дети нашего дракона, сидят в два ряда; ветка — цепочка из 44 звеньев с пружинами, гнётся от веса каждого (плечо × вес), трещина растёт у ствола; всё выдержала — и ломается от самого маленького, севшего на кончик; а дракончики умеют летать.
python3 s6_birds.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from numba import njit
import baby_hd as A
from dragon_rope import reach
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, Fast, Rec, main, dot, shape, chip, plate, lay, cl, ease

SPEC = dict(tag="s6_birds", ref="2D Physics sHwyyvWlyI, «How many birds land before the branch snaps?», 7:30–7:52")
NL, DS, B0, IB, G = 44, 23.4, np.array([1834.0, 420.0]), 3, 1500.0; ROW1, ROW2 = 14, 10; ND = ROW1 + ROW2 + 1
S_ = np.arange(NL + 1) * DS; LEN = NL * DS; THK = 19.5 * (1 - S_ / LEN) ** .75 + 5.5                                            # полутолщина ветки
REST = np.radians(np.interp(S_[:-1], [0, 200, 520, 800, LEN], [13, 9, 5, 7, 12]) + 2.2 * np.sin(S_[:-1] / 61.0))                      # природный изгиб: угол каждого звена вверх
STIFF = ((1 - S_[:-1] / LEN) * .92 + .08) ** 1.75
NAMES = ["green", "teal", "blue", "violet", "red", "lime"]


def chain(al, rest=REST, base=B0): psi = rest - np.cumsum(al); d = np.stack([-np.cos(psi), -np.sin(psi)], 1) * DS; return np.r_[[base], base + np.cumsum(d, 0)], psi


def on_branch(X, psi, s): k = min(NL - 1, int(s / DS)); u = s / DS - k; p = X[k] + (X[k + 1] - X[k]) * u; a = psi[k] if k + 1 >= NL else psi[k] * (1 - u) + psi[k + 1] * u; h = np.interp(s, S_, THK); return p + np.array([math.sin(a), -math.cos(a)]) * h * .86, a


def sim(k0=.0037, seed=5, f0=2.3, zeta=.12, kick=5.5):
    rg = np.random.default_rng(int(seed)); R_ = lambda k: ROW1 + k; order = [6, 3, 9, 5, 7, 4, R_(4), 8, 2, R_(6), 10, R_(2), 1, R_(8), 11, R_(5), 0, R_(7), R_(3), 12, R_(1), R_(9), R_(0), 13, ND - 1]; slot = np.array([104 + 66.5 * k for k in range(ROW1)] + [0.0] * ROW2 + [LEN - 12]); z = rg.uniform(.86, 1.02, ND); z[-1] = .60; W_ = z ** 2 / .9; W_[-1] = .40
    gap = np.linspace(.74, .52, 23); gap *= (15.0 - .36) / gap.sum(); T = np.zeros(ND); T[order[:-1]] = .36 + np.r_[0, np.cumsum(gap)]; T[-1] = 18.05; D = np.full(ND, 1.15); D[-1] = 2.0; tb = 18.72; tout = 21.35; crack = [(float(T[order[k]]) + .20, d) for k, d in ((10, .24), (16, .46), (21, .68))]      # трещина растёт после 11-го, 17-го и 22-го
    col = np.array([k % 6 for k in range(ROW1)] + [(k + 3) % 6 for k in range(ROW2)] + [0]); al, va = np.zeros(NL), np.zeros(NL); ex = 0.0; start = np.stack([rg.uniform(800, 1760, ND), rg.uniform(-150, -110, ND)], 1); start[-1] = (770, -90); P, V = start.copy(), np.zeros((ND, 2)); rot = np.zeros(ND); sq, vq = np.zeros(ND), np.zeros(ND); q = np.ones(ND); ph = rg.uniform(0, 6.28, ND); look = np.zeros((ND, 2)); pup = np.full(ND, 6.4); lid = np.zeros(ND, int); sat = np.zeros(ND, bool); bl = rg.uniform(.4, 3.0, ND); opn = rg.uniform(.30, .50, ND); goal = None; out = rg.uniform(0, .30, ND); prev = P.copy(); rec = Rec(); O = {k: [] for k in ("X", "st", "dep")}; land = []; back = []; dep = 0.0; h = 1 / FPS / 4
    for i in range(int(23.0 * FPS)):
        t = i / FPS; n = int(sat.sum()); want = next((d for u, d in crack[::-1] if t >= u), 0.0) + (.10 * cl((t - 18.2) / .5) if t > 18.2 else 0); dep += (want - dep) * .35
        for _ in range(4):                                                      # цепочка: каждый сустав тянется к углу «плечо × вес / жёсткость» и качается
            X, psi = chain(al); M = np.zeros(NL)
            if t < tb:
                for j in range(ND):
                    if sat[j]: x = P[j, 0]; M += W_[j] * np.maximum(0, X[:-1, 0] - x)
            w = 2 * math.pi * f0 / math.sqrt(1 + .11 * n) if t < tb else 2 * math.pi * .5; aim = M / 1000 * k0 / STIFF; aim[IB] += .16 * dep if t < tb else 0; va += (w * w * (aim - al) - 2 * (zeta if t < tb else .6) * w * va) * h; al += va * h
        X, psi = chain(al)
        if t >= tb:                                                             # сломалась: дальняя часть падает целиком и распрямляется, пенёк отпружинил
            u = t - tb; Y = X[IB + 1:] - X[IB + 1]; c = Y.mean(0); a = .30 * u + .55 * u * u; cs, sn = math.cos(a), math.sin(a); Y = (Y - c) @ np.array([[cs, sn], [-sn, cs]]) + c; X = np.r_[X[:IB + 1], Y + broke + (-26 * u, .5 * G * u * u)]
        else: broke = X[IB + 1].copy()
        nxt = [j for j in order if not sat[j] and T[j] - D[j] <= t]; cr = [u for u, _ in crack if 0 <= t - u < .80]; prev = P.copy()
        for j in range(ND):
            if j < ROW1 or j == ND - 1: perch, a = on_branch(X if t < tb else chain(al)[0], psi, slot[j])
            else: m = j - ROW1; e = [P[k] + np.array([math.sin(rot[k]), -math.cos(rot[k])]) * 84 * z[k] * (1 + sq[k]) for k in (m, m + 1)]; perch = (e[0] + e[1]) / 2; a = (rot[m] + rot[m + 1]) / 2 / .72
            if t < tb:
                u = (t - T[j] + D[j]) / D[j]
                if u <= 0: continue
                if u < 1: e = 1 - (1 - u) ** 2.2; b = np.array([26 * math.sin(3 * math.pi * u + j), -64 * math.sin(math.pi * min(1, u * 1.04)) * (1 if j < ND - 1 else 1.5)]); P[j] = start[j] * (1 - e) + perch * e + b * (1 - u) ** .5; rot[j] = np.clip((P[j, 0] - prev[j, 0]) * .02, -.3, .3) * (1 - u) + .72 * a * u
                else:
                    if not sat[j]:                                              # сел: ветка получает вес и толчок
                        sat[j] = True; land.append((t, *perch, j, W_[j], len(land) + 1)); vq[j] = -5.2; lev = np.maximum(0, X[:-1, 0] - perch[0]); va += kick * W_[j] * lev / 1000 * k0 / STIFF
                        if j >= ROW1 and j < ND - 1: vq[j - ROW1] -= 2.6; vq[j - ROW1 + 1] -= 2.6
                    P[j] = perch; rot[j] = .72 * a
            else:
                u = t - tb
                if goal is None:                                                # места в воздухе: никто никого не задевает
                    goal = P.copy(); goal[:, 1] += rg.uniform(-260, 150, ND); goal[:, 0] += rg.uniform(-60, 60, ND)
                    for _ in range(900):
                        for a1 in range(ND):
                            d = goal[a1] - goal; r = np.hypot(*d.T); r[a1] = 1e9; k = r < 172; goal[a1] += (d[k] / r[k, None] * ((172 - r[k]) * .25)[:, None]).sum(0); goal[a1] = np.clip(goal[a1], (820, 170), (1755, 1010))
                    goal[-1] = (850, 760)
                if j == ND - 1 and t > 19.3:                                    # малыш облетает всех, остаётся один и садится на пенёк
                    e = ease((t - 19.3) / 2.35); goal[-1] = (850 + 800 * e, 760 - 455 * e - 90 * math.sin(math.pi * e)); home = np.array([1776.0, 398.0])
                    if t > 21.75: goal[-1] += (home - goal[-1]) * ease((t - 21.75) / .55)
                    if t > 22.36 or back:
                        if not back: back.append(t); vq[j] = -5.2
                        P[j] += (home - P[j]) * .5; V[j] = 0; rot[j] *= .7; continue_ = True
                    else: continue_ = False
                else: continue_ = False
                for _ in range(0 if continue_ else 4):
                    if u < opn[j]: V[j, 1] += G * h
                    elif t < tout + out[j] or j == ND - 1: g = goal[j] + (9 * math.sin(4.4 * t + j), 11 * math.sin(5.7 * t + 2 * j)); V[j] += (34 * (g - P[j]) - 9.6 * V[j]) * h
                    else: V[j] += np.array([(goal[j, 0] - 1300) * .9, -2900.0]) * h
                    P[j] += V[j] * h
                rot[j] += (np.clip(V[j, 0] * .0011, -.35, .35) - rot[j]) * .16
            q[j] += ((0.0 if sat[j] and t < tb or t >= tb and t - tb < opn[j] or j == ND - 1 and back else 1.0) - q[j]) * .30
            for _ in range(4): vq[j] += (-520 * sq[j] - 17 * vq[j]) * h; sq[j] += vq[j] * h
            sq[j] = np.clip(sq[j], -.34, .24)
            if t < tb:                                                          # куда смотрят: на трещину, на того, кто летит, на малыша
                aim_ = X[IB] if cr and sat[j] else (perch if not sat[j] else P[nxt[0]] if nxt else P[-1] if sat[-1] and j != ND - 1 else P[j] + (120 * math.sin(.9 * t + j), 40)); scared = bool(cr) or T[-1] < t and j != ND - 1 and t > 18.35
            else: aim_ = P[j] + ((0, 200) if u < opn[j] + .1 else (0, -52) if j == ND - 1 and back else (140 * math.sin(2 * t + j), -60)); scared = u < opn[j] + .22
            v = aim_ - (P[j] + (0, -70 * z[j])); v = v / (np.hypot(*v) + 60); look[j] += (v - look[j]) * .24; pup[j] += ((3.9 if scared else 6.6) - pup[j]) * .30; blink = (t - bl[j]) % (2.6 + .13 * j) < .10
            lid[j] = 0 if scared or j == ND - 1 and back and t < back[0] + .20 else 3 if t >= tb or j == ND - 1 and sat[j] and t > T[j] + .18 else 2 if blink else 1 if sat[j] and (j + int(t / 2.3)) % 3 == 0 and not nxt else 0
        if t < tb: V = (P - prev) * FPS * .8
        fly = 2 * math.pi * 5.0 * t + ph; wing = -14 + 48 * np.cos(fly); vis = np.array([t > T[j] - D[j] for j in range(ND)])
        C = P + np.stack([np.sin(rot), -np.cos(rot)], 1) * (50 * z)[:, None]; rec.shot(C, 40 * z, vis, cnt=int(sat.sum()), dep=dep); O["X"].append(X.astype(np.float32)); O["st"].append(np.c_[P, rot, sq, wing, q, lid, look, pup, vis].astype(np.float32))
    print("сели", len(land), "кончик ветки y", [round(float(O["X"][int(a * 60)][-1, 1])) for a in (0, 3, 6, 9, 12, 15.5, 17.9, 18.6)], "сломалась", tb, "угол кончика", round(math.degrees(float(REST[-1] - al.sum()))), "трещины", [round(c[0], 1) for c in crack])
    rec.save(25, X=np.array(O["X"]), st=np.array(O["st"]), land=np.array(land), z=z, col=col, crack=np.array(crack), tb=tb, tout=tout, opn=opn, back=back[0])


@njit(cache=True)
def pose(dst, src, px, py, zx, zy, rot):
    """Картинка дракончика (premultiplied): (px, py) — лапки; можно сплющить и наклонить."""
    h, w = src.shape[:2]; c, s = math.cos(rot), math.sin(rot); ox, oy = w / 2, h * (132.0 / 164.0); e = math.hypot(w * zx, h * zy) * .82
    for y in range(max(0, int(py - e)), min(dst.shape[0], int(py + e * .5))):
        for x in range(max(0, int(px - e)), min(dst.shape[1], int(px + e))):
            dx, dy = x + .5 - px, y + .5 - py; u, v = (dx * c + dy * s) / zx + ox - .5, (-dx * s + dy * c) / zy + oy - .5; i, j = int(math.floor(u)), int(math.floor(v))
            if i < -1 or j < -1 or i >= w or j >= h: continue
            fu, fv = u - i, v - j; q0 = q1 = q2 = q3 = 0.0
            for jj in range(2):
                for ii in range(2):
                    X, Y = i + ii, j + jj
                    if 0 <= X < w and 0 <= Y < h: k = (fu if ii else 1 - fu) * (fv if jj else 1 - fv); q0 += src[Y, X, 0] * k; q1 += src[Y, X, 1] * k; q2 += src[Y, X, 2] * k; q3 += src[Y, X, 3] * k
            if q3 > 0: dst[y, x, 0] = dst[y, x, 0] * (1 - q3) + q0 * 255; dst[y, x, 1] = dst[y, x, 1] * (1 - q3) + q1 * 255; dst[y, x, 2] = dst[y, x, 2] * (1 - q3) + q2 * 255


BARK, BARK2, BARKH, WOOD, WOOD2, LEAF, LEAF2 = (128, 82, 48), (84, 50, 30), (184, 128, 78), (242, 204, 146), (206, 154, 94), (74, 200, 92), (32, 132, 66)


@njit(cache=True, fastmath=True)
def wood(f, best, seg, x0, y0, X, Y, R, U, bk, a0, a1):
    """Ветка по точкам: круглая, кора тянется вдоль и гнётся вместе с ней, свет слева сверху. a0, a1 — ровно срезать этот конец."""
    H, W = best.shape; bh, bw = bk.shape
    for y in range(H):
        for x in range(W):
            v = best[y, x]; a = A.c01(v + 3.6)
            if a <= 0: continue
            i = seg[y, x]; dx, dy = X[i + 1] - X[i], Y[i + 1] - Y[i]; px, py = x + .5 - X[i], y + .5 - Y[i]; t = (px * dx + py * dy) / (dx * dx + dy * dy + 1e-9)
            if (a0 and i == 0 and t < 0) or (a1 and i == len(X) - 2 and t > 1): continue
            t = A.c01(t); L = math.sqrt(dx * dx + dy * dy); tx, ty = dx / L, dy / L; r = R[i] + (R[i + 1] - R[i]) * t; c = ((px - t * dx) * -ty + (py - t * dy) * tx) / r; c = -1.0 if c < -1 else 1.0 if c > 1 else c; u = (U[i] + (U[i + 1] - U[i]) * t) * 2; j = min(bh - 2, int((math.asin(c) / math.pi + .5) * (bh - 1))); k = int(u) % (bw - 1); q = bk[j, k]; gc, gu = (bk[j + 1, k] - q) * 1.5, (bk[j, k + 1] - q) * 1.6
            nc = c * .93 - gc; nx, ny = -ty * nc - tx * gu, tx * nc - ty * gu; m = nx * nx + ny * ny
            if m > .97: m = math.sqrt(.97 / m); nx *= m; ny *= m; m = .97
            D, sp, ri = A.lit(nx, ny, math.sqrt(1 - m), 12.0); g = (.30 + .92 * D) * (1 + .22 * q); e = A.c01(v + .5); f[y + y0, x + x0, 0] = f[y + y0, x + x0, 0] * (1 - a) + (26 + (150 * g + 26 * sp - 26) * e) * a; f[y + y0, x + x0, 1] = f[y + y0, x + x0, 1] * (1 - a) + (14 + (98 * g + 22 * sp - 14) * e) * a; f[y + y0, x + x0, 2] = f[y + y0, x + x0, 2] * (1 - a) + (10 + (58 * g + 17 * sp - 10) * e) * a


def bark(h, w, seed, sx, sy):
    """Высота коры: вытянутые борозды и мелкая рябь (0…1)."""
    from scipy.ndimage import gaussian_filter
    r = np.random.default_rng(seed); n = lambda a, b: (lambda q: (q - q.mean()) / q.std())(gaussian_filter(r.normal(0, 1, (h, w)), (a, b), mode="wrap")); q = n(sy, sx); return np.exp(-(q / .42) ** 2) * -1.0 + .28 * n(sy * .35, sx * .5) + .10 * n(2.2, 1.2)


def trunk():
    """Ствол у правого края рельефом: кора бороздами, сучок, воротник, из которого растёт ветка."""
    from scipy.ndimage import gaussian_filter
    k = 2; x0, y0, x1, y1 = 1700, 0, 1920, 1080; h, w = (y1 - y0) * k, (x1 - x0) * k; Y, X = np.mgrid[0:h, 0:w]; X = x0 + (X + .5) / k; Y = y0 + (Y + .5) / k; e = 1838 + 10 * np.sin(Y / 130) - 24 * np.clip((Y - 760) / 320, 0, 1) ** 2 - 20 * np.exp(-((Y - 424) / 74) ** 2); d = X - e; u = np.clip(d / 150, 0, 1); q = np.hypot((X - 1884) / 17, (Y - 700) / 30); ring = np.exp(-((q - 1) / .22) ** 2) - 1.3 * np.exp(-(q / .72) ** 4)
    H = 46 * np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1)) + 5.2 * bark(h, w, 4, 7.5, 74) * np.clip(d / 10, 0, 1) + 7 * ring; gy, gx = np.gradient(gaussian_filter(H, 1.2), 1 / k); n = np.sqrt(1 + gx ** 2 + gy ** 2); D = np.maximum(0, (-gx * A.LX - gy * A.LY + A.LZ) / n); S = np.maximum(0, (-gx * A.HX - gy * A.HY + A.HZ) / n) ** 14; dp = np.clip((gaussian_filter(H, 9) - H) / 5, 0, 1)[..., None]
    C = np.array((150, 98, 58.0)) * (1 - dp) + np.array((70, 38, 24.0)) * dp; C = C * (.34 + .90 * D)[..., None] + (S * 26)[..., None] * np.array((1, .86, .66)); al = np.clip((d + 5) * k + .5, 0, 1)[..., None]; f = np.clip(d * k + .5, 0, 1)[..., None]; C = np.array((26, 14, 10.0)) * (1 - f) + C * f; q = np.dstack([np.clip(C, 0, 255) / 255 * al, al]).reshape(h // k, k, w // k, k, 4).mean((1, 3)); return x0, y0, q.astype(np.float32)


class Scene(Fast):
    NO = 25; ROWS = [[("HOW MANY", WHITE)], [("BABY DRAGONS", WHITE)], [("CAN IT HOLD?", RED)]]; LABEL = "DRAGONS"; SIZE = 88; EVERY = 1

    def setup(s):
        s.who = [(NAMES[int(s.z["col"][j])], (1, 3, 2)[(j * 5 + j // 3) % 3]) if j < ND - 1 else ("pink", 2) for j in range(ND)]; s.art = A.ready(s.who); s.tr = trunk(); s.bk = bark(96, 2 * int(LEN) + 8, 9, 46, 4.6).astype(np.float64); s.tb = float(s.z["tb"]); s.last(s.tb + .68, "THEY CAN FLY!"); r = np.random.default_rng(8); s.lv = [(float(a), 1 if k % 2 else -1, float(r.uniform(.8, 1.2)), float(r.uniform(-.4, .4))) for k, a in enumerate(np.linspace(150, LEN - 6, 17))]; X = s.z["X"]; T = np.arange(s.n) / FPS; s.sw = np.zeros((s.n, len(s.lv))); v = np.gradient(X[:, :, 1], axis=0) * FPS
        for m, (a, *_) in enumerate(s.lv):                                      # листья качаются вслед за веткой
            y = u = 0.0; k = min(NL, int(a / DS)); w = v[:, k]
            for i in range(s.n):
                for _ in range(2): u += (-170 * y - 7 * u - np.clip(w[i], -900, 900) * .22) / 120; y += u / 120
                s.sw[i, m] = np.clip(y, -1.1, 1.1)
        s.fall = [(float(t) + .04 * k, float(r.uniform(900, 1700)), float(r.uniform(-60, 60)), float(r.uniform(0, 6)), float(r.uniform(.8, 1.2))) for t in [c for c, _ in s.z["crack"]] + [s.tb] for k in range(4 if t < s.tb else 9)]

    def leaf(s, f, x, y, a, z, k=1.0):
        u = np.linspace(0, 1, 12); w = 11.5 * z * np.sin(np.pi * u ** .8); c, d = math.cos(a), math.sin(a); g = lambda e: np.c_[np.r_[u * 40 * z, u[::-1] * 40 * z], np.r_[-w - e, (w + e)[::-1]]] @ np.array([[c, d], [-d, c]]) + (x, y); shape(f, g(2.6), (10, 34, 26), a=k); shape(f, g(0), LEAF, LEAF2, a=k); shape(f, np.array([[4, -1.1], [35, -.5], [35, .5], [4, 1.1]]) * z @ np.array([[c, d], [-d, c]]) + (x, y), (160, 240, 150), a=k)

    def limb(s, f, X, h, left, right):
        """Кусок ветки: контур, кора, светлый верх, борозды; left/right — рваный край на изломе."""
        d = np.gradient(X, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; n *= np.sign(-n[:, 1:2]) if n[0, 1] > 0 else 1; up, dn = lambda e: X + n * (h + e)[:, None], lambda e: (X - n * (h + e)[:, None])[::-1]
        if left is not None or right is not None:                                                             # рваное светлое дерево
            for on_, k, sg in ((right, 0, -1), (left, len(X) - 1, 1)):
                if on_ is None: continue
                b, t, m = X[k], d[k] * sg, n[k]; J = [(1, 6), (.72, 30), (.45, 10), (.18, 42), (-.12, 14), (-.42, 34), (-.70, 8), (-1, 20)]; shape(f, np.array([b + m * h[k] * a + t * (e + 3) for a, e in J] + [b - m * h[k] - t * 6, b + m * h[k] - t * 6]), (26, 14, 10)); shape(f, np.array([b + m * h[k] * a * .92 + t * e for a, e in J] + [b - m * h[k] * .92 - t * 6, b + m * h[k] * .92 - t * 6]), WOOD, WOOD2)
        x0, y0 = np.maximum(0, (X.min(0) - 30).astype(int)); x1, y1 = np.minimum((1920, 1080), (X.max(0) + 32).astype(int))
        if x1 - x0 < 4 or y1 - y0 < 4: return
        best = np.full((y1 - y0, x1 - x0), np.float32(-1e9)); seg = np.zeros((y1 - y0, x1 - x0), np.int32); P = X - (x0, y0); reach(best, seg, P[:, 0], P[:, 1], h, 5.0); u = S_[:len(X)] if left is not None or len(X) == NL + 1 else S_[-len(X):]; wood(f, best, seg, x0, y0, P[:, 0], P[:, 1], h, u, s.bk, right is not None, left is not None)

    def baby(s, f, j, q, part):
        """part 0 — крылья, хвост и грива (позади всех голов своего ряда), 1 — тело, голова, живые глаза."""
        x, y, rot, sq, wa, wq, ld, lx, ly, pu, vis = map(float, q); z = float(s.z["z"][j]); c, kd = s.who[j]; zx, zy = z * (1 - .55 * sq), z * (1 + sq); k = 1 / A.K
        if part == 0: [A.flap(f, s.art["wing", c], x, y, zx, zy, rot, wa, wq, sd) for sd in (-1, 1)]; pose(f, s.art["mane", c, kd], x, y, zx * k, zy * k, rot)
        else: pose(f, s.art["body", c, kd], x, y, zx * k, zy * k, rot); A.eyes(f, x, y, zx, zy, rot, lx, ly, pu, int(ld), *A.COL[c])

    def draw(s, f, i, t):
        X = s.z["X"][i].astype(float); st = s.z["st"][i]; tb = s.tb; dep = float(s.z["dep"][i]); gone = t >= tb
        for m, (a, sg, zz, o) in enumerate(s.lv):
            k = min(NL - 1, int(a / DS)); u = a / DS - k; p = X[k] * (1 - u) + X[k + 1] * u; d = X[k + 1] - X[k]; b = math.atan2(d[1], d[0]); h = np.interp(a, S_, THK); n = np.array([math.sin(b), -math.cos(b)]) * -1; e = p + n * (h - 3) * -sg * (1 if sg < 0 else 1)
            if not (gone and k <= IB): s.leaf(f, *(p + np.array([0, sg * (h - 3)])), b + sg * (-.85 + o) + float(s.sw[i, m]), zz)
        if gone: s.limb(f, X[IB + 1:], THK[IB + 1:], None, 1); s.limb(f, X[:IB + 1], THK[:IB + 1], 1, None)
        else:
            s.limb(f, X, THK, None, None)
            if dep > .02:                                                       # трещина сверху: зубчатая тёмная щель, по краям светлое дерево
                p = X[IB] * .5 + X[IB + 1] * .5; d = X[IB + 1] - X[IB]; d = d / np.hypot(*d); n = np.array([-d[1], d[0]]); n = n if n[1] < 0 else -n; h = float(THK[IB]); U = np.array([0, .20, .42, .63, .84, 1.0]); J = np.array([0, 4.5, -4.0, 4.0, -3.0, 0]) * min(1, dep * 2.2)
                side = lambda sg, e, k: [p + n * (h + 1.5 - (2 * h * dep + k) * u) + d * (sg * ((3 + 19 * dep) * (1 - u) + e * (1 - .6 * u)) + j) for u, j in zip(U, J)]; shape(f, np.array(side(1, 6.5, 7) + side(-1, 6.5, 7)[::-1]), WOOD, WOOD2); shape(f, np.array(side(1, 0, 0) + side(-1, 0, 0)[::-1]), (22, 10, 8))
        x0, y0, q = s.tr; g = f[y0:y0 + q.shape[0], x0:x0 + q.shape[1]]; g[:] = g * (1 - q[..., 3:]) + q[..., :3] * 255; O = [j for j in range(ND) if st[j, 10] > 0]; row = lambda j: 2 if j == ND - 1 else int(j >= ROW1); [s.baby(f, j, st[j], p) for r in (0, 1, 2) for p in (0, 1) for j in O if row(j) == r]
        for u0, d in list(s.z["crack"]) + [(tb, 1.0)]:                           # щепки
            u = t - u0
            if 0 <= u < .8: r = np.random.default_rng(int(u0 * 100)); m = int(10 + 26 * d); a = r.uniform(-2.9, -.2, m); v = r.uniform(120, 620, m) * (.6 + .6 * d); c = s.z["X"][int(u0 * FPS)][IB]; chip(f, c[0] + v * np.cos(a) * u, c[1] - 14 + v * np.sin(a) * u + 900 * u * u, a + r.uniform(-9, 9, m) * u, r.uniform(3.5, 8.5, m), np.array([WOOD, BARKH, WOOD2], float)[r.integers(0, 3, m)], np.full(m, min(1.0, (.8 - u) / .3)))
        for u0, x, vx, a, zz in s.fall:
            u = t - u0
            if 0 <= u < 4: y = 430 + 40 * math.sin(a) + 90 * u + 46 * u * u; y < 1110 and s.leaf(f, x + vx * u + 34 * math.sin(3.1 * u + a), y, a + 1.6 * math.sin(2.7 * u + a), zz)


PAIRS = [(451, .8), (455, 4.0), (459, 8.0), (462, 14.0), (465, 18.4), (466, 20.6)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 525.0)
