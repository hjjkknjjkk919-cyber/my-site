"""s2d07, сцена 1 «Удильщик». Приказ 28.12.2026: «мне нужно чтоб он стоял в статичном положении жевал шары до заполнения».
Рыба стоит в левом нижнем углу круга и только жуёт: каждый шар, попавший под зубы, делится надвое, лишние высыпаются изо рта, круг наполняется до 6 700 (приказ 28.12). Начало и конец — картинки обложки.
Преграда для шаров — сам рисунок рыбы (поле расстояний до её контура для каждого угла челюсти), поэтому шары лежат ровно на губах, голове и спине.
python3 s7_angler.py sim [зерно] | sheet [сек…] | check | render"""
import hashlib, math, sys, time
import cv2
import numpy as np
from numba import njit
from PIL import Image
import angler as A
import inkpaint as K
import s3_base as B
from s3_base import CX, CY, FPS, H, R, W

OUT = B.HERE / "out" / "s2d07"; SIM = OUT / "s01.npz"; N = 6700; SUB = 4; G = 1500.0; X0, Y0, NX, NY = 720, 28, 516, 513; J0, J1 = -4, 23      # окно поля расстояний (половинный размер) и углы челюсти, градусы
OPEN, SHUT, STUCK = -3.0, 21.0, 9.0                                              # рот открыт / сомкнут / набит до отказа (как справа на обложке)
R1 = 40.0; START = (CX + .470 * R, CY - .115 * R); V0 = (-180.0, -200.0)         # первый шар: под огоньком, уже летит в рот


def lower(j): a = math.radians(-j); d = A.LO - A.HINGE; return np.stack([d[:, 0] * math.cos(a) - d[:, 1] * math.sin(a), d[:, 0] * math.sin(a) + d[:, 1] * math.cos(a)], 1) + A.HINGE


def table():
    """Поле расстояний до тела рыбы (плюс — свободно) и маска рта для каждого угла челюсти."""
    key = hashlib.md5(b"".join((B.HERE / q).read_bytes() for q in ("angler.py", "inkpaint.py"))).hexdigest(); f = OUT / "s01_sdf.npz"
    if f.exists():
        z = np.load(f)
        if str(z["key"]) == key: return z["T"], z["M"]
    u = int(R); L = A.layers(u); T, M = [], []; w = slice(Y0, Y0 + 2 * NY), slice(X0, X0 + 2 * NX)
    for j in range(J0, J1 + 1):
        m = np.zeros((H, W, 3), np.float32); [A.stamp(m, A.RIG.bend(L[k], u, j, 0)[..., 3:].repeat(4, 2), u, (CX, CY), R) for k in ("skin", "far")]; b = (m[..., 0] > 128).astype(np.uint8)
        d = cv2.distanceTransform(1 - b, cv2.DIST_L2, 5) - cv2.distanceTransform(b, cv2.DIST_L2, 5); T.append((d - .5 * np.sign(d))[w][::2, ::2].astype(np.float32)); q = np.zeros((H, W), np.uint8); cv2.fillPoly(q, [np.round(np.vstack([A.UP, lower(j)[::-1]]) * R + (CX, CY)).astype(np.int32)], 1); M.append(q[w][::2, ::2])
    T, M = np.stack(T), np.stack(M); np.savez(f, T=T, M=M, key=key); return T, M


@njit(cache=True)
def sd(T, j, x, y):
    """Расстояние до рыбы и направление от неё."""
    u = min(max((x - X0) / 2, 0.0), NX - 2.001); v = min(max((y - Y0) / 2, 0.0), NY - 2.001); k, i = int(u), int(v); fu, fv = u - k, v - i; j = min(max(j - J0, 0.0), J1 - J0 - .001); a = int(j); fa = j - a; g = 1 - fa
    c0 = g * T[a, i, k] + fa * T[a + 1, i, k]; c1 = g * T[a, i, k + 1] + fa * T[a + 1, i, k + 1]; c2 = g * T[a, i + 1, k] + fa * T[a + 1, i + 1, k]; c3 = g * T[a, i + 1, k + 1] + fa * T[a + 1, i + 1, k + 1]
    d = (c0 * (1 - fu) + c1 * fu) * (1 - fv) + (c2 * (1 - fu) + c3 * fu) * fv; gx = (c1 - c0) * (1 - fv) + (c3 - c2) * fv; gy = (c2 - c0) * (1 - fu) + (c3 - c1) * fu; q = math.sqrt(gx * gx + gy * gy) + 1e-9; return d, gx / q, gy / q


@njit(cache=True)
def step(T, P, V, Rr, st, n, a0, a1, h, t, bounce, damp, its, hits, nh, g):
    """Один подшаг: падение, шары не перекрываются, круг держит снаружи, рыба — изнутри; челюсть идёт от a0 к a1 и толкает шары собой."""
    Q = P[:n].copy(); rm = 0.0
    for i in range(n): rm = max(rm, Rr[i])
    cell = 2 * rm * 1.02; x0, y0 = CX - R - 8, CY - R - 8; nx = int((2 * R + 16) / cell) + 2; ny = nx; kd = np.zeros(n, np.int64); wx, wy = np.zeros(n), np.zeros(n)
    for i in range(n): V[i, 1] += g * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
    head = np.full(nx * ny, -1); nxt = np.full(n, -1)
    for i in range(n): c = min(nx - 1, max(0, int((P[i, 0] - x0) / cell))) + nx * min(ny - 1, max(0, int((P[i, 1] - y0) / cell))); nxt[i] = head[c]; head[c] = i
    for it in range(its):
        for i in range(n):
            cx, cy = min(nx - 1, max(0, int((P[i, 0] - x0) / cell))), min(ny - 1, max(0, int((P[i, 1] - y0) / cell)))
            for gy in range(max(0, cy - 1), min(ny, cy + 2)):
                for gx in range(max(0, cx - 1), min(nx, cx + 2)):
                    j = head[gx + nx * gy]
                    while j >= 0:
                        if j > i:
                            dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = Rr[i] + Rr[j]; d2 = dx * dx + dy * dy
                            if d2 < s * s: d = math.sqrt(d2) + 1e-6; q = min(.22 * rm, .5 * (s - d)) / d; P[i, 0] -= dx * q; P[i, 1] -= dy * q; P[j, 0] += dx * q; P[j, 1] += dy * q
                        j = nxt[j]
        a = a0 + (a1 - a0) * (it + 1) / its
        for i in range(n):
            d, gx_, gy_ = sd(T, a, P[i, 0], P[i, 1]); e = Rr[i] - d
            if e > 0: q = min(e, 3.0); P[i, 0] += gx_ * q; P[i, 1] += gy_ * q; kd[i] = 2; wx[i], wy[i] = gx_, gy_
            dx, dy = P[i, 0] - CX, P[i, 1] - CY; d = math.hypot(dx, dy); lim = R - Rr[i] - 1
            if d > lim: P[i, 0] = CX + dx / d * lim; P[i, 1] = CY + dy / d * lim; kd[i] = 1; wx[i], wy[i] = -dx / d, -dy / d
    for i in range(n):
        dx, dy = P[i, 0] - Q[i, 0], P[i, 1] - Q[i, 1]; d = math.hypot(dx, dy)
        if d > 9.0: P[i, 0] = Q[i, 0] + dx / d * 9.0; P[i, 1] = Q[i, 1] + dy / d * 9.0      # не дальше 36 точек за кадр: никто не прыгает
        vx, vy = V[i, 0], V[i, 1]; V[i, 0] = (P[i, 0] - Q[i, 0]) / h * damp; V[i, 1] = (P[i, 1] - Q[i, 1]) / h * damp
        if kd[i]:
            vn = -(vx * wx[i] + vy * wy[i])
            if vn > 80:
                V[i, 0] += wx[i] * vn * bounce; V[i, 1] += wy[i] * vn * bounce
                if st[i] == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], vn, kd[i], i; nh += 1
            st[i] = 6
        elif st[i] > 0: st[i] -= 1
    return nh


def inmouth(M, j, p): k = int(round(min(max(j, J0), J1))) - J0; u = ((p[:, 0] - X0) / 2).astype(int).clip(0, NX - 1); v = ((p[:, 1] - Y0) / 2).astype(int).clip(0, NY - 1); return M[k, v, u] > 0


def room(T, M, j):
    """Свободное место: всего в круге и только во рту (точек)."""
    y, x = np.mgrid[0:NY, 0:NX]; c = np.hypot(x * 2 + X0 - CX, y * 2 + Y0 - CY) < R; f = (T[int(j) - J0] > 0) & c; return int(f.sum()) * 4, int((f & (M[int(j) - J0] > 0)).sum()) * 4


GAP = ([0, 3, 7, 12, 30], [.84, .82, .78, .72, .68]); AIM = np.array([CX - .10 * R, CY + .17 * R])                             # ритм жевания: сначала медленно и видно каждый укус, к концу чаще
TC, TH, TO = .15, .07, .24                                                        # сомкнуть, прижать, открыть


def sim(seed=1180, out=SIM, end=26.0, fill=.915, show=True):
    T, M = table(); rg = np.random.default_rng(seed); free, mouth = room(T, M, STUCK); RF = math.sqrt(free * fill / (math.pi * N)); kn = np.log([1, 8, 32, 128, 512, N]), np.log([R1, 35, 26, 16.5, 10.6, RF]); rad = lambda n: float(np.exp(np.interp(math.log(n), *kn)))      # сначала шары крупные: их видно за зубами
    P, V = np.zeros((N, 2)), np.zeros((N, 2)); st = np.zeros(N, np.int64); born = np.full(N, -9.0); hue = np.zeros(N); hue[0] = .055; P[0], V[0] = START, V0; n = 1; r = R1; hits = np.zeros((600000, 6)); nh = 0; h = 1 / FPS / SUB; a = OPEN; ph = 0; tb = 0.0; nxt = .56; due = []; bites = []; splits = []; F = []; ang = []; cnt = []; done = 0.0; k_ = 0; shut = SHUT; opn = OPEN
    for fi in range(int(end * FPS)):
        for sb in range(SUB):
            t = fi / FPS + sb * h; a0 = a
            if ph == 0 and t >= nxt and n < N:
                i = inmouth(M, a, P[:n]); w = i.sum()
                if w >= min(n, 40) * .9 or t > nxt + .30:                          # рот закрывается, когда добыча на месте
                    ph = 1; tb = t; stuff = min(1.0, w * math.pi * r * r / (.80 * mouth)); shut = SHUT + (STUCK + 1.5 - SHUT) * stuff ** 2.2; af = a
            if ph == 1:
                k = min(1, (t - tb) / TC); a = af + (shut - af) * k ** 1.7
                if k >= 1:
                    ph = 2; i = np.where(inmouth(M, a, P[:n]))[0]; share = np.interp(n, [250, 700, 4000], [1.0, .62, .50]); i = i if share >= 1 else i[rg.random(len(i)) < share]; m = min(len(i), N - n); i = rg.permutation(i)[:m]; x = np.hypot(*(P[i] - (CX + A.HINGE[0] * R, CY + A.HINGE[1] * R)).T); o = np.argsort(-x); i = i[o]; bites.append((t, m, a)); due = list(zip(t + np.linspace(0, .10 if m > 6 else 0, m), i)) if m else []; k_ += 1
            if ph == 2:
                a = shut - 1.2 * math.sin(math.pi * min(1, (t - tb - TC) / TH))
                if t >= tb + TC + TH: ph = 4 if n + len(due) >= N else 3; af = a; opn = OPEN
            if ph == 4: x = t - tb - TC - TH; a = STUCK + (af - STUCK) * math.exp(-x / .06) + 1.3 * math.exp(-x / .45) * math.sin(2 * math.pi * 8 * x)                 # рот набит: пробует закрыться и не может
            if ph == 3:
                k = min(1, (t - tb - TC - TH) / TO); a = af + (opn - af) * (.5 - .5 * math.cos(math.pi * k))
                if k >= 1 and not due: ph = 0; nxt = tb + float(np.interp(k_, *GAP))
            while due and t >= due[0][0]:                                         # раскушен: из одного шара два, сразу рядом
                _, i = due.pop(0); g = rg.uniform(0, 2 * math.pi); e = np.array([math.cos(g), math.sin(g)]); kick = float(np.interp(n, [1, 32, 150, 400, 1500], [420, 380, 260, 150, 60])); c = AIM - P[i]; c = c / max(np.hypot(*c), 1) + (0, -.35); j = n; n += 1; P[j] = P[i] + e * r * .33; P[i] = P[i] - e * r * .33; u = c * kick * .8; V[j] = V[i] * .3 + e * kick * .55 + u; V[i] = V[i] * .3 - e * kick * .55 + u; born[i] = born[j] = t; side, dh = rg.choice([-1, 1]), rg.uniform(.06, .16); hue[j] = (hue[i] + (side * dh if n > 16 else .07 + dh)) % 1; splits.append((t, P[i, 0], P[i, 1], k_, i, j))
                if n == N: done = t
            r += (rad(n) - r) * (1 - math.exp(-h / .07)); w = np.clip((t - born[:n]) / .18, 0, 1); Rr = r * (.60 + .40 * (1 - (1 - w) ** 2)); late = n > 2500
            nh = step(T, P, V, Rr, st, n, a0, a, h, t, .52 if n < 60 else .34 if n < 600 else .12, .9992 if n < 300 else .996 if not done else .97, 5 if n < 900 else 8, hits, nh, G)
        F.append((P[:n].astype(np.float32).copy(), np.round(255 * Rr / r).astype(np.uint8), r)); ang.append(a); cnt.append(n)
        if done and t > done + .95: break                                 # круг полон, рот не закрывается — сразу следующая сцена
    m = [len(f[0]) for f in F]; np.savez(out, P=np.concatenate([f[0] for f in F]), w=np.concatenate([f[1] for f in F]), m=m, r=[f[2] for f in F], cnt=cnt, ang=ang, hue=hue, hits=hits[:nh], splits=np.array(splits), bites=np.array(bites), done=done)
    if show: print("место", free, "рот", mouth, "радиус в конце", round(RF, 2), "| зерно", seed, "кадров", len(F), "укусов", len(bites), "готово", round(done, 2)); print([(round(b[0], 2), int(b[1]), round(b[2], 1), cnt[min(len(cnt) - 1, int(b[0] * FPS) + 9)]) for b in bites]); print("на 8-й секунде", cnt[min(len(cnt) - 1, 480)], "ударов", nh)


# ---------- картинка ----------
FX, FY, FW, FH = 56, 40, 1592, 1040; TOPS = np.array([.0, .10, .22, .42, .60, .76, .90, 1]), np.array([.0, .055, .145, .34, .50, .63, .77, .86])      # окно рыбы на экране; радуга по высоте — как на обложке
RULE = ((("IT BITES ", B.WHITE), ("1.", B.RED)), (("2", B.RED), ("COME OUT.", B.WHITE)), (("HOW MANY", B.WHITE),), (("CAN IT CHEW?", B.WHITE),)); LROOT = np.array([-.010, -.360]); PROOT = np.array([-1.005, .500])


@njit(cache=True)
def maps(lut, hx, hy, bx, by, u, wave, wt):
    """Откуда брать точку рисунка: челюсть сгибает кожу веером вокруг сустава, хвост чуть колышется."""
    mx, my = np.empty((FH, FW), np.float32), np.empty((FH, FW), np.float32)
    for y in range(FH):
        for x in range(FW):
            qx, qy = (x + FX + .5 - CX) / R, (y + FY + .5 - CY) / R
            if qx < -.9: k = (-.9 - qx) / 1.3; qy -= wave * k * k * math.sin(wt + 2.4 * qx)
            dx, dy = qx - hx, qy - hy; r = math.sqrt(dx * dx + dy * dy); th = math.atan2(dy, dx) * 57.29577951; a = min(max(r * 60, 0.0), 179.999); b = min(max((th + 180) * 4, 0.0), 1439.999); i, j = int(a), int(b); fa, fb = a - i, b - j
            g = ((lut[i, j] * (1 - fb) + lut[i, j + 1] * fb) * (1 - fa) + (lut[i + 1, j] * (1 - fb) + lut[i + 1, j + 1] * fb) * fa) / 57.29577951
            if abs(g * 57.29577951 - th) > 90: g = th / 57.29577951
            mx[y, x] = (hx + r * math.cos(g) - bx) * u - .5; my[y, x] = (hy + r * math.sin(g) - by) * u - .5
    return mx, my


@njit(cache=True)
def lay(f, q, x0, y0):
    for y in range(max(0, -y0), min(q.shape[0], f.shape[0] - y0)):
        for x in range(max(0, -x0), min(q.shape[1], f.shape[1] - x0)):
            a = q[y, x, 3]
            if a:
                k = 1 - a / 255.0
                for c in range(3): f[y + y0, x + x0, c] = f[y + y0, x + x0, c] * k + q[y, x, c]


class Fish:
    """Рыба в размере кадра: слои вдвое крупнее, одна таблица сгиба на кадр."""
    def __init__(s):
        s.u = 2 * int(R); L = A.layers(s.u); s.L = {k: np.clip(cv2.GaussianBlur(v, (0, 0), .60) + .5, 0, 255).astype(np.uint8) for k, v in L.items()}; g = A.RIG; ts = np.linspace(-180, 180, 1441); s.ts = ts; v = np.linspace(0, 3, 181); s.ab = np.interp(v, *g.bu) + 1.5, np.interp(v, *g.bl) - 1.5; s.low = 1 - K.ss(*g.low, ts); s.top = 1 - K.ss(*g.top, -ts)
    def lut(s, jaw, nod=0.0): a, b = s.ab; ts = s.ts; return np.stack([np.interp(ts, ts + np.where(ts >= b[i], -jaw * s.low, np.where(ts <= a[i], -nod * s.top, np.interp(ts, [a[i], b[i]], [-nod, -jaw]))), ts) for i in range(181)]).astype(np.float32)
    def turned(s, k, deg, core):
        g = math.radians(-deg); M = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]]); o = np.array(A.BOX[:2]); t = R * (M @ (o + .5 / s.u - core) + core) + (CX, CY) - .5 - (FX, FY); return cv2.warpAffine(s.L[k], cv2.invertAffineTransform(np.hstack([M * R / s.u, t[:, None]])), (FW, FH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    def back(s, f, jaw, t): s.m = maps(s.lut(jaw), *A.HINGE, *A.BOX[:2], s.u, .022, 2 * math.pi * .42 * t); [lay(f, cv2.remap(s.L[k], *s.m, cv2.INTER_LINEAR), FX, FY) for k in ("back", "inside")]
    def front(s, f, jaw, t, sway): b = lambda k: lay(f, cv2.remap(s.L[k], *s.m, cv2.INTER_LINEAR), FX, FY); b("far"); lay(f, s.turned("lure", sway, LROOT), FX, FY); b("skin"); lay(f, s.turned("paw", 3.2 * math.sin(2 * math.pi * .42 * t + .8), PROOT), FX, FY); [lay(f, s.turned(k, g, A.HINGE), FX, FY) for k, g in (("low", jaw), ("up", 0.0))]


class Scene:
    def __init__(s):
        z = np.load(SIM); s.z = {k: z[k] for k in z.files}; s.off = np.r_[0, np.cumsum(s.z["m"])]; s.n = len(s.z["m"]); s.fish = Fish(); _, M = table(); s.M = np.stack([cv2.GaussianBlur(m.astype(np.float32), (0, 0), 5) for m in M]); s.bg = np.zeros((H, W, 3), np.float32); B.ring(s.bg); y = 40; a = B.text("01", B.F2, 54, B.RED); B.over(s.bg, a, 66, y); s.bg[y + 25:y + 32, 66 + a.shape[1] + 12:66 + a.shape[1] + 66] = B.RED; y += 82
        for row in RULE:
            x = 66; ft = B.font(B.F1, 62 * 3); cap = ft.getbbox("H")[1]
            for w, col in row: a = B.text(w.strip(), B.F1, 62, col); B.over(s.bg, a, int(x + ft.getbbox(w)[0] / 3), int(y + (ft.getbbox(w)[1] - cap) / 3)); x += ft.getlength(w.strip() + " ") / 3
            y += 71
        y += 14; B.over(s.bg, B.text("BALLS", B.F2, 40, (190, 196, 210)), 66, y); s.cy = y + 58; c = np.array(s.z["cnt"], float); g = np.clip((np.log2(c) - 9.2) / 2.2, 0, 1); k = np.exp(-np.arange(40) / 9); s.mix = np.convolve(np.r_[np.zeros(39), g], k / k.sum(), "valid")
        v = s.z["cnt"].copy(); last, lc = v[0], -9; s.bump = []; b = 0.0
        for i in range(s.n):                                                    # цифры меняются не чаще раза в 3 кадра: читается, а не мельтешит
            if v[i] != last and (i - lc >= 3 or v[i] < 9): b = min(1, b + .5); last, lc = v[i], i
            else: b *= .84
            v[i] = last; s.bump.append(b)
        s.show = v; a = s.z["ang"]; w = np.gradient(a) * FPS; x, v_ = 0.0, 60.0; s.sway = []                                     # удочка — маятник на пружине: в начале рыба подманивает огоньком, потом её качает каждое сжатие челюсти
        for i in range(s.n):
            for _ in range(4): v_ += (-170 * x - 5.0 * v_ + .55 * (w[i] - (w[i - 1] if i else 0)) * FPS / 4 * .18) / 240; x += v_ / 240
            s.sway.append(float(np.clip(x, -6, 6)) + .7 * math.sin(2 * math.pi * .31 * i / FPS))
        rg = np.random.default_rng(5); s.crumbs = []; last = (-1, 0)                                                          # крошки от раскушенных шаров
        for t, x, y, k, i, j in s.z["splits"]:
            last = (k, last[1] + 1) if last[0] == k else (k, 1)
            if last[1] > 34: continue
            for _ in range(5 if k < 6 else 2): g = rg.uniform(-math.pi, .3); q = rg.uniform(160, 460); s.crumbs.append((t, x, y, q * math.cos(g), q * math.sin(g) - 90, rg.uniform(1.6, 3.6) * (1.35 if k < 6 else 1), s.z["hue"][int(i)] + rg.normal(0, .02), rg.uniform(.35, .62)))
        s.crumbs = np.array(s.crumbs)

    def balls(s, i): a, b = s.off[i], s.off[i + 1]; return s.z["P"][a:b].astype(float), float(s.z["r"][i]) * s.z["w"][a:b] / 255.0

    def colors(s, i, p):
        hue = s.z["hue"][:len(p)]; y = np.interp((p[:, 1] - CY + R) / (2 * R * .975), *TOPS); d = (y - hue + .5) % 1 - .5; c = B.hue_rgb((hue + d * s.mix[i]) % 1).astype(np.float32); j = min(max(float(s.z["ang"][i]) - J0, 0), J1 - J0 - .001); a = int(j); u = np.clip((p[:, 0] - X0) / 2, 0, NX - 1).astype(int); v = np.clip((p[:, 1] - Y0) / 2, 0, NY - 1).astype(int); m = s.M[a, v, u] * (1 - j + a) + s.M[a + 1, v, u] * (j - a)
        q = (p - (CX, CY)) / R; dim = .32 + .42 * A.ss(.30, 1.0, np.hypot(q[:, 0] - A.HINGE[0], q[:, 1] - A.HINGE[1])); return (c * (1 - m * (1 - dim) * np.interp(len(p), [1, 64, 700], [.10, .25, 1.0]))[:, None]).astype(np.float32)                 # в глубине рта темнее: белые зубы видно сразу

    def frame(s, i):
        f = s.bg.copy(); t = i / FPS; jaw = float(s.z["ang"][i]); s.fish.back(f, jaw, t); p, r = s.balls(i); B.splat(f, p[:, 0], p[:, 1], r, s.colors(i, p))
        c = s.crumbs; te = t + 1 / FPS; c = c[(c[:, 0] <= te) & (te - c[:, 0] < c[:, 7])]
        if len(c): x = (te - c[:, 0])[:, None]; q = c[:, 1:3] + c[:, 3:5] * x + np.array([0, .5 * G]) * x * x; B.splat(f, q[:, 0], q[:, 1], c[:, 5] * (1 - (x[:, 0] / c[:, 7]) ** 2), B.hue_rgb(c[:, 6] % 1))
        s.fish.front(f, jaw, t, s.sway[i]); a = B.Hud.num(int(s.show[i]), int(DIG + 2 * round(DIG * .05 * s.bump[i]))); B.over(f, a, 66, int(s.cy + (B.Hud.num(int(s.show[i]), DIG).shape[0] - a.shape[0]) * .5)); return f


DIG = B.MID


def probe(v): f = OUT / f"s01_p{v}.npz"; sim(v, f, 9.0, show=False); z = np.load(f); c, b = z["cnt"], z["bites"]; q = [int(c[min(len(c) - 1, int(x * FPS) + 9)]) for x in b[:, 0]]; f.unlink(); return v, sum(np.log2(q[:8])), q, round(float(b[-1, 0]), 2)


def check():
    """Барьер сцены: никто не прыгает, шары рождаются только во рту, все внутри круга и снаружи рыбы, число в конце — как на обложке, рыба стоит на месте."""
    T, M = table(); z = np.load(SIM); z = {k: z[k] for k in z.files}; off = np.r_[0, np.cumsum(z["m"])]; F = len(z["m"]); jump = out_ = into = 0.0; bad = []; s = z["splits"]
    for f in range(1, F):
        n = z["m"][f - 1]; a, b = z["P"][off[f - 1]:off[f - 1] + n], z["P"][off[f]:off[f + 1]]; new = np.unique(s[(s[:, 0] > (f - 1.5) / FPS) & (s[:, 0] < (f + 1.5) / FPS)][:, 4:6].astype(int)); d = np.hypot(*(b[:n] - a).T); d[new[new < n]] = 0; jump = max(jump, float(d.max())); rr = z["r"][f] * z["w"][off[f]:off[f + 1]] / 255.0; out_ = max(out_, float((np.hypot(b[:, 0] - CX, b[:, 1] - CY) + rr).max() - R))
        if f % 6 == 0: j = float(z["ang"][f]); free = np.where((np.hypot(b[:, 0] - CX, b[:, 1] - CY) + rr < R - 3) & ~((b[:, 1] > CY + .86 * R) & (b[:, 0] < CX + .33 * R)))[0]; into = max([into] + [float(rr[i] - sd(T, j, float(b[i, 0]), float(b[i, 1]))[0]) for i in free[::1 if len(b) < 900 else 3]])      # под подбородком между рыбой и кругом шару тесно: там он лежит за челюстью
    k = (s[:, 0] * FPS).astype(int).clip(0, F - 1); born = np.array([inmouth(M, z["ang"][a], p[None])[0] for a, p in zip(k, s[:, 1:3])]).mean(); c = z["cnt"]
    S = Scene(); q = [S.frame(i)[330:470, 900:1080] for i in (0, F // 2, F - 1)]; still = max(float(np.abs(v - q[0]).mean()) for v in q[1:])                         # глаз и лоб: рыба не сдвинулась
    r_ = dict(прыжок_за_кадр=round(jump, 1), за_круг=round(out_, 1), в_рыбу=round(into, 1), родились_во_рту=round(float(born), 3), число=int(c[-1]), число_растёт=bool((np.diff(c) >= 0).all()), сдвиг_рыбы=round(still, 2), секунд=round(F / FPS, 2))
    for n, ok in (("прыжок", jump <= 37), ("вылез за круг", out_ < 2), ("залез в рыбу", into < 4), ("родился не во рту", born > .995), ("число", c[-1] == N and (np.diff(c) >= 0).all()), ("рыба сдвинулась", still < 1.0), ("длина", 17 <= F / FPS <= 23)): ok or bad.append(n)
    print(r_, "| барьер:", bad or "пройден"); return bad


def rough(ts, f="s01_rough.jpg", cols=5):
    """Черновой лист: шары и контур рыбы."""
    T, _ = table(); z = np.load(SIM); off = np.r_[0, np.cumsum(z["m"])]; w = 1240 // cols; im = Image.new("RGB", (w * cols, w * math.ceil(len(ts) / cols)))
    for q, t in enumerate(ts):
        i = min(len(z["m"]) - 1, int(t * FPS)); g = np.zeros((H, W, 3), np.float32); B.ring(g); k = int(round(z["ang"][i])) - J0; b = cv2.resize(T[k], (2 * NX, 2 * NY)) < 0; g[Y0:Y0 + 2 * NY, X0:X0 + 2 * NX][b] = (84, 56, 38); p = z["P"][off[i]:off[i + 1]].astype(float); B.splat(g, p[:, 0], p[:, 1], z["r"][i] * z["w"][off[i]:off[i + 1]] / 255.0, B.hue_rgb(z["hue"][:len(p)])); a = B.Hud.num(int(z["cnt"][i]), 90); B.over(g, a, 740, 40); im.paste(Image.fromarray(np.clip(g[:, 700:1780], 0, 255).astype(np.uint8)).resize((w, w), Image.LANCZOS), (q % cols * w, q // cols * w))
    im.save(OUT / f, quality=80); print(OUT / f)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); t0 = time.time(); c = sys.argv[1]
    if c == "sim": sim(*[int(v) for v in sys.argv[2:3]])
    if c == "seeds":                                                             # короткие пробы: у какого зерна первые укусы удваивают всё без потерь
        from multiprocessing import Pool
        table(); q = Pool(4).starmap(probe, [(v,) for v in range(int(sys.argv[2]), int(sys.argv[3]))]); [print(*v) for v in sorted(q, key=lambda v: -v[1])[:8]]
    if c == "sheet":
        S = Scene(); ts = [float(v) for v in sys.argv[2:]] or list(np.linspace(0, S.n / FPS - .02, 12)); w, h = 400, 225; im = Image.new("RGB", (w * 3, h * math.ceil(len(ts) / 3)))
        for a, t in enumerate(ts): im.paste(Image.fromarray(np.clip(S.frame(min(S.n - 1, int(t * FPS))), 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), (a % 3 * w, a // 3 * h))
        im.save(OUT / "s01_sheet.jpg", quality=80)
    if c == "still":
        S = Scene(); [Image.fromarray(np.clip(S.frame(min(S.n - 1, int(float(t) * FPS))), 0, 255).astype(np.uint8)).save(OUT / f"s01_{float(t):05.2f}.jpg", quality=92) for t in sys.argv[2:]]
    if c == "check": sys.exit(bool(check()))
    if c == "render": S = Scene(); B.render(S, OUT / "s01_master.mp4", S.n)
    if c == "rough": rough([float(v) for v in sys.argv[2:]])
    print(c, round(time.time() - t0, 1), "с")
