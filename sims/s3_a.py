"""s2d03, сцены 2–6 на чёрном фоне. python3 s3_a.py <номер> sim | sheet [сек…] | render"""
from s3_kit import *
from s3_kit import w_, r_

# ---------- 2. каждый удар добавляет кольцо ----------
K2 = 48; A2 = (R - 24 - 2.2 * K2) / K2; free = lambda k: R - A2 * k; big = lambda k: 24 + 2.2 * k


def sim2():
    rg = np.random.default_rng(5); p = np.array([CX - 30.0, CY - 200]); v = np.array([420.0, 520.0]); k = 0; P, C, ev, bt = [], [], [], []; done = 0; h = 1 / 960; t = 0
    while not done or t < done + 1.7:
        for _ in range(16):
            t += h
            if done: p += (np.array([CX, CY]) - p) * .02; continue
            v[1] += 620 * h; p += v * h; d = p - (CX, CY); q = np.hypot(*d); lim = free(k) - big(k)
            if q >= lim:
                nr = d / max(q, 1e-6); v -= 2 * (v @ nr) * nr; a = rg.uniform(-.55, .55); c, s = math.cos(a), math.sin(a); u = np.array([v[0] * c - v[1] * s, v[0] * s + v[1] * c]); u = u if u @ nr < -60 else -nr * 400; k += 1; v = u / np.hypot(*u) * (985 + 4 * k); ev.append((t, 0, k / K2, nr[0], .8)); bt.append(t); p = np.array([CX, CY]) + nr * max(0, min(q, free(k) - big(k) - .5))
                if k >= K2: done = t
        P.append(p.copy()); C.append(k)
    ev.append((done, 9, 1, 0, 1)); store(2, len(P), done, ev, P=np.array(P), cnt=C, bt=bt)


class S2(Packed):
    def __init__(s):
        super().__init__(2); s.hud = hud(2, [[("EVERY HIT", w_), ("ADDS", w_)], [("A RING.", r_), ("WILL", w_)], [("THE BALL", w_), ("FIT?", r_)]], "RINGS"); s.b = bumps(s.z["cnt"]); y, x = np.mgrid[0:H, 0:W]; s.d = np.hypot(x + .5 - CX, y + .5 - CY)
        s.pal = B.hue_rgb(np.interp(np.arange(K2 + 1), [0, 16, 34, K2], [.90, 1.0, 1.06, 1.145]) % 1).astype(float)

    def frame(s, i):
        f = s.hud.bg.copy(); t = (i + 1) / FPS; k = int(s.z["cnt"][i]); bt = s.z["bt"]; u = t - bt[k - 1] if k else 9; k_ = k - 1 + ease(u / .10) if k else 0; e = R - s.d; a = np.clip(k_ * A2 - e + .5, 0, 1) * (e > -.5)
        z = e / A2; j = np.clip(z.astype(int), 0, K2); c = s.pal[j] * (.80 + .20 * np.clip(np.minimum(z - j, 1 - z + j) * A2 / 1.6, 0, 1))[..., None]
        L = np.exp(-u / .14) * np.clip(1 - np.abs(z - k + .5) / 1.0, 0, 1) if k else 0
        if s.done and t > s.done: w = (t - s.done) * 520; L = L + .75 * np.exp(-((s.d - w % 700) / 60) ** 2)
        c = c + (255 - c) * np.clip(L, 0, 1)[..., None] * .8 if k else c; f += (c - f) * a[..., None]; col = s.pal[k]; r = big(k)
        P = s.z["P"]
        for q in range(14, 0, -1):
            if i - q >= 0 and t < s.done + .1: hoop1(f, *P[i - q], 0, r * (1 - q / 18), col * .5, .16 * (1 - q / 15))
        glow1(f, *P[i], *P[i], r * 2.1, col, .35); ball1(f, *P[i], r, col); B.ring(f); s.hud.count(f, k, s.b[i]); finale(f, t - s.done); return f


# ---------- 3. световые мечи ----------
N3 = 4096; W3 = 2 * math.pi / 2.6; F3 = -.9


def sim3():
    rg = np.random.default_rng(3); P, V = np.zeros((N3, 2)), np.zeros((N3, 2)); hue = np.zeros((N3, 2)); on = np.zeros(N3, bool); st = np.zeros(N3, np.int64); cool = np.zeros(N3); born = np.full(N3, -9.0); hits = np.zeros((300000, 6)); nh = 0; n = 1; on[0] = True; P[0] = CX + 120, CY - 330; V[0] = -60, 0; hue[0] = 0, .82
    pw = math.log(34 / 6.6) / math.log(N3); rr = 34.0; F, m, C, ev, cuts, done = [], [], [], [], [], 0; h = 1 / 240; fi = 0
    while not done or fi / FPS < done + 1.8:
        for sb in range(4):
            t = fi / FPS + sb * h; a = F3 + W3 * t; rr += (34 * n ** -pw - rr) * .02; r = np.full(N3, rr); g = 1500 if n < 500 else 1900
            nh = pbd(P, V, r, on, st, n, h, 0, g, np.array([CX, CY, R]), NOSEG, NOPIN, 5 if n < 1500 else 7, .2, 400 if n < 8 else 60, .35 if n < 30 else .1, .9985 if n < 30 else .994, hits, nh, t, 90)
            if n < N3:
                s = (P[:n, 0] - CX) * math.sin(a) - (P[:n, 1] - CY) * math.cos(a); s2 = (P[:n, 0] - CX) * math.sin(a + W3 * h) - (P[:n, 1] - CY) * math.cos(a + W3 * h)
                for i in np.where((s * s2 <= 0) & (cool[:n] < t))[0]:
                    if n >= N3: break
                    ux, uy = -math.sin(a), math.cos(a); sg = 1 if ux > 0 else -1; lo, hi = hue[i]; mid = (lo + hi) / 2; hue[n] = mid, hi; hue[i] = lo, mid; P[n] = P[i] + np.array([ux, uy]) * sg * rr * .5; P[i] -= np.array([ux, uy]) * sg * rr * .5; k = 110 * (1 if n < 60 else .3); V[n] = V[i] + np.array([ux * sg * k, uy * sg * k - k * .6]); V[i] -= np.array([ux * sg * k, uy * sg * k + k * .6]); on[n] = True; cool[n] = cool[i] = t + .7; cuts.append((t, *((P[i] + P[n]) / 2), lo / .82)); born[n] = born[i] = t; n += 1
                if n == N3: done = t
        F.append(P[:n].astype(np.float32).copy()); m.append(n); C.append(rr); fi += 1
    q = np.array(cuts); ev = [(c[0], 0, c[3], (c[1] - CX) / R, .9) for c in q] + [(x[0], 1, (x[5] * 7 % 10) / 10, (x[1] - CX) / R, min(1, x[3] / 800)) for x in hits[:nh]] + [(.02, 5, 0, 0, 1), (done + .35, 6, 0, 0, 1)]
    store(3, fi, done, ev, m=m, P=np.concatenate(F), hue=hue, r=C, cuts=q)
    

class S3(Packed):
    def __init__(s): super().__init__(3); s.hud = hud(3, [[("THE", w_), ("SABERS", r_)], [("CUT EVERY", w_)], [("BALL IN", w_), ("2", r_)]], "BALLS"); s.bg = s.hud.bg.copy(); B.ring(s.bg); s.c = calm(s.z["m"]); s.b = bumps(s.c); s.col = None

    def frame(s, i):
        f = s.bg.copy(); t = i / FPS; P, = s.at(i, "P"); n = len(P); h = s.z["hue"]; q = s.z["cuts"]
        k = np.searchsorted(q[:, 0], t, "right"); lo = np.zeros(n); lo[:] = 0
        hu = s.hues(i, n); B.splat(f, P[:, 0].astype(float), P[:, 1].astype(float), np.full(n, float(s.z["r"][i])), B.hue_rgb(hu)); a = F3 + W3 * min(t, 99); on = 1 - ease((t - s.done - .35) / .45); L0, L1 = 62, 62 + (R - 66) * on * ease((t + .12) / .3)
        ux, uy = math.cos(a), math.sin(a)
        for sg, col in ((1, (60, 255, 120)), (-1, (190, 80, 255))):
            if on > .02:
                x1, y1, x2, y2 = CX + sg * ux * L0, CY + sg * uy * L0, CX + sg * ux * L1, CY + sg * uy * L1; fl = 1 + .06 * math.sin(i * 1.9 + sg); glow1(f, x1, y1, x2, y2, 44, col, .55 * fl); seg1(f, x1, y1, x2, y2, 13, col); seg1(f, x1, y1, x2, y2, 7, (255, 255, 255))
        seg1(f, CX - ux * 62, CY - uy * 62, CX + ux * 62, CY + uy * 62, 26, (52, 58, 70)); seg1(f, CX - ux * 56, CY - uy * 56, CX + ux * 56, CY + uy * 56, 15, (150, 160, 176))
        for d in (-44, -26, 26, 44): seg1(f, CX + ux * d - uy * 9, CY + uy * d + ux * 9, CX + ux * d + uy * 9, CY + uy * d - ux * 9, 6, (40, 44, 54))
        hoop1(f, CX, CY, 0, 11, (255, 219, 74))
        c = q[max(0, k - 160):k]; c = c[c[:, 0] > t - .22]
        if len(c):
            rg = np.random.default_rng(len(q[:k]) // 1); S, C, A = [], [], []
            for tt, x, y, hh in c[-60:]:
                g = np.random.default_rng(int(tt * 1e5) % 99991 + int(x)); u = (t - tt) / .22
                for _ in range(5 if len(c) < 30 else 2): th, v = g.uniform(0, 6.28), g.uniform(60, 190); S.append((x + math.cos(th) * v * u, y + math.sin(th) * v * u + 60 * u * u, x + math.cos(th) * v * max(0, u - .18), y + math.sin(th) * v * max(0, u - .18) + 60 * u * u)); C.append((255, 236, 190)); A.append(1 - u)
            line(f, np.array(S), np.full(len(S), 2.4), np.array(C, float), np.array(A))
        s.hud.count(f, int(s.c[i]), s.b[i]); finale(f, t - s.done - .3); return f

    def hues(s, i, n):
        """Радуга делится вместе с шарами: у половинок соседние цвета."""
        if not hasattr(s, "tab"):
            q = s.z["cuts"]; N = len(q) + 1; par = np.zeros(N, int); s.tb = np.r_[0, q[:, 0]]; h = s.z["hue"]; s.tab = h.mean(1)
        full = min(1, max(0, (math.log2(n) - 1) / 3)); return (.07 + (s.tab[:n] - .07) * full) % 1


# ---------- 4. закрашенный квадрат делится на 4 ----------
S4 = 960; X4, Y4 = int(CX - 480), 60; r4 = .20; LV = 5; D4 = (6.0, 5.2, 4.6, 4.2, 3.8)


DL = .02


@njit(cache=True)
def route(seed, r, goal, M, out):
    """Путь шара в клетке 1×1: летит прямо, от стенки отскакивает почти зеркально — в ту сторону, где больше незакрашенного."""
    np.random.seed(seed); g = np.zeros((M, M), np.bool_); c = 0; x, y = .5, .5; a = np.random.random() * 6.283; k = 0; vx, vy = math.cos(a), math.sin(a)
    while k < len(out):
        out[k, 0], out[k, 1] = x, y; k += 1
        for yy in range(max(0, int((y - r) * M)), min(M, int((y + r) * M) + 1)):
            for xx in range(max(0, int((x - r) * M)), min(M, int((x + r) * M) + 1)):
                if not g[yy, xx] and ((xx + .5) / M - x) ** 2 + ((yy + .5) / M - y) ** 2 <= r * r: g[yy, xx] = True; c += 1
        if c >= goal * M * M: return k
        x += vx * DL; y += vy * DL; hit = False
        if x < r or x > 1 - r: x = min(1 - r, max(r, x)); vx = -vx; hit = True
        if y < r or y > 1 - r: y = min(1 - r, max(r, y)); vy = -vy; hit = True
        if hit:
            best = -1.0; bx, by = vx, vy
            for q in range(13):
                t = (q - 6) * .13; ux, uy = vx * math.cos(t) - vy * math.sin(t), vx * math.sin(t) + vy * math.cos(t)
                if (x <= r + 1e-6 and ux < .12) or (x >= 1 - r - 1e-6 and ux > -.12) or (y <= r + 1e-6 and uy < .12) or (y >= 1 - r - 1e-6 and uy > -.12): continue
                sc, X, Y, n = 0.0, x, y, 0
                while r - 1e-6 <= X <= 1 - r + 1e-6 and r - 1e-6 <= Y <= 1 - r + 1e-6:
                    for d in (-.8, -.4, 0.0, .4, .8):
                        xx, yy = int((X - uy * r * d) * M), int((Y + ux * r * d) * M)
                        if 0 <= xx < M and 0 <= yy < M and not g[yy, xx]: sc += 1
                    X += ux * .04; Y += uy * .04; n += 1
                sc *= .8 + .4 * np.random.random()
                if sc > best: best = sc; bx, by = ux, uy
            vx, vy = bx, by
    return -1


@njit(cache=True)
def stamp(T, xs, ys, ts, r):
    """Когда каждая точка была закрашена (время первого касания)."""
    h, w = T.shape
    for k in range(len(xs)):
        for y in range(max(0, int(ys[k] - r)), min(h, int(ys[k] + r) + 1)):
            for x in range(max(0, int(xs[k] - r)), min(w, int(xs[k] + r) + 1)):
                if T[y, x] > ts[k] and (x + .5 - xs[k]) ** 2 + (y + .5 - ys[k]) ** 2 <= r * r: T[y, x] = ts[k]


def sim4():
    rg = np.random.default_rng(11); cand = []; buf = np.zeros((2000, 2))
    for q in range(1500):
        k = route(q, r4, .925, 60, buf)
        if k > 0: cand.append((k, buf[:k].copy()))
    cand.sort(key=lambda c: c[0]); print("путь до полного, в сторонах:", [round(cand[q][0] * DL, 1) for q in (0, 10, 60, 200)]); ev = []; t0 = .1; T0, spd, fin, maps, pid, sy = [], [], [], [], [], []
    turn = lambda p, z: (lambda x, y: np.c_[y, x] if z & 4 else np.c_[x, y])(p[:, 0] if z & 1 else 1 - p[:, 0], p[:, 1] if z & 2 else 1 - p[:, 1])
    for l in range(LV):
        n = 2 ** l; ids = [0] if l == 0 else [int(q) for q in rg.integers(0, 20 + 40 * l, n * n)]; zs = rg.integers(0, 8, n * n); D = D4[l]; v = max(cand[q][0] for q in ids) * DL / (D - .55); T = np.full((2 * S4, 2 * S4), 1e9, np.float32); c = 2 * S4 / n; fi = np.zeros(n * n)
        for q in range(n * n):
            p = turn(cand[ids[q]][1], zs[q]); gx, gy = q % n, q // n; k = np.arange(0, len(p) - 1, .4 if l < 3 else 1.0); X, Y = np.interp(k, np.arange(len(p)), p[:, 0]), np.interp(k, np.arange(len(p)), p[:, 1]); sub = T[int(gy * c):int((gy + 1) * c), int(gx * c):int((gx + 1) * c)]; stamp(sub, X * c, Y * c, t0 + k * DL / v, r4 * c); fi[q] = t0 + len(p) * DL / v; yy, xx = np.nonzero(sub >= 1e8); sub[yy, xx] = fi[q] + .02 + .12 * (np.hypot(xx - c / 2, yy - c / 2) / (.71 * c)); ev.append((fi[q], 1, (q * 7 % (n * n)) / (n * n), ((gx + .5) / n * 2 - 1) * .8, .9))
            for ax in (0, 1): d = np.sign(np.diff(p[:, ax])); b = np.where(d[1:] * d[:-1] < 0)[0]; ev += [(t0 + (j + 1) * DL / v, 0, (q * 5 % 9) / 9, ((gx + .5) / n * 2 - 1) * .8, .75 - .1 * l) for j in b]
        maps.append(T); T0.append(t0); pid += ids; sy += list(zs); spd.append(v); fin.append(fi); t0 += D; ev.append((t0 - .12, 2, l / 4, 0, 1))
    done = float(max(fin[-1])) + .15; n = int((done + 1.5) * FPS); np.save(OUT / "s04_maps.npy", np.stack(maps)); mx = max(len(c[1]) for c in cand[:200]); store(4, n, done, ev, T0=T0, spd=spd, pid=pid, sy=sy, fin=np.concatenate(fin), path=np.stack([np.r_[c[1], np.repeat(c[1][-1:], mx - len(c[1]), 0)] for c in cand[:200]]))


@njit(cache=True)
def paint(dst, T, t, x0, y0, S, col, base, n):
    """Два подпикселя на пиксель: закрашено, если время точки уже наступило."""
    c = S / n
    for y in range(S):
        cy = int(y / c)
        for x in range(S):
            k = cy * n + int(x / c); a = 0.0
            for yy in (0, 1):
                for xx in (0, 1):
                    if T[2 * y + yy, 2 * x + xx] <= t: a += .25
            for q in range(3): dst[y + y0, x + x0, q] = base[k, q] * (1 - a) + col[k, q] * a


class S4_(Packed):
    def __init__(s):
        super().__init__(4); s.hud = hud(4, [[("A FULL", w_), ("SQUARE", w_)], [("SPLITS", r_), ("INTO", w_), ("4", r_)]], "SQUARES"); s.T = np.load(OUT / "s04_maps.npy", mmap_mode="r"); s.col = []; o = 0; rg = np.random.default_rng(4); s.pid, s.sy, s.fin = [], [], []
        for l in range(LV):
            n = 4 ** l; s.pid.append(s.z["pid"][o:o + n]); s.sy.append(s.z["sy"][o:o + n]); s.fin.append(s.z["fin"][o:o + n]); o += n; h = np.array([.95]) if l == 0 else B.HUES[((np.arange(n) % 2 ** l) * 3 + (np.arange(n) // 2 ** l) * (7 if l == 1 else 4) + (np.arange(n) % 2 ** l) // 4 + 9) % 10]; s.col.append(B.hue_rgb(h).astype(float) * .88)
        c = np.array([4 ** max(0, sum((i / FPS) >= q for q in s.z["T0"]) - 1) for i in range(s.n)]); s.c = c; s.b = bumps(c)

    def frame(s, i):
        f = s.hud.bg.copy(); t = i / FPS; l = max(0, int(sum(t >= s.z["T0"])) - 1); n = 2 ** l; t0 = float(s.z["T0"][l]); u = max(0, t - t0); col = s.col[l]; par = np.array([[12, 10, 18]], float) if l == 0 else s.col[l - 1][[(q // n // 2) * (n // 2) + (q % n) // 2 for q in range(n * n)]]; k = 1 if l == 0 else .20 + .80 * math.exp(-u / .10)
        fin = s.fin[l]; wh = np.exp(-np.maximum(0, t - fin) / .12) * (t >= fin); C = col + (255 - col) * wh[:, None] * .7
        if t > s.done: y = np.arange(n * n) // n; x = np.arange(n * n) % n; C = C + (255 - C) * (.75 * np.exp(-(((x + y) / (2 * n) - (t - s.done) * 1.3) / .10) ** 2))[:, None]
        paint(f, s.T[l], t, X4, Y4, S4, C, np.repeat(par, n * n, 0) * k if l == 0 else par * k, n); c = S4 / n; v = float(s.z["spd"][l]); go = t < fin; q = np.nonzero(go)[0]
        for w in range(1, n if n <= 8 else 0): p = w * c; g = (255, 255, 255); seg1(f, X4 + p, Y4, X4 + p, Y4 + S4, 2, g, .16); seg1(f, X4, Y4 + p, X4 + S4, Y4 + p, 2, g, .16)
        if len(q):
            k = u * v / DL; k0 = int(k); pp = s.z["path"][s.pid[l][q]]; m = pp.shape[1] - 1; w = pp[:, min(m, k0)] + (pp[:, min(m, k0 + 1)] - pp[:, min(m, k0)]) * (k - k0); z = s.sy[l][q]; wx, wy = np.where(z & 1, w[:, 0], 1 - w[:, 0]), np.where(z & 2, w[:, 1], 1 - w[:, 1]); wx, wy = np.where(z & 4, wy, wx), np.where(z & 4, wx, wy); x = X4 + (q % n + wx) * c; y = Y4 + (q // n + wy) * c; B.splat(f, x, y, np.full(len(q), r4 * c * (.55 + .45 * ease(u / .2))), (col[q] + (255 - col[q]) * .62).astype(np.float32))
        for p, d in ((X4 - 3, Y4 - 3),): S = np.array([[p, d, p + S4 + 6, d], [p + S4 + 6, d, p + S4 + 6, d + S4 + 6], [p + S4 + 6, d + S4 + 6, p, d + S4 + 6], [p, d + S4 + 6, p, d]], float); line(f, S, np.full(4, 5.0), np.full((4, 3), 255.0), np.ones(4))
        s.hud.count(f, int(s.c[i]), s.b[i]); finale(f, t - s.done); return f


# ---------- 5. шары разной скорости: сойдутся ли снова ----------
N5 = 26; T5 = 33.0; T05 = 1.0; laps = lambda i: 6 + (N5 - 1 - i); r5 = np.linspace(104, 482, N5)


def sim5():
    ev, tm = [], []
    for i in range(N5):
        for k in range(1, laps(i) + 1): t = T05 + T5 * k / laps(i); ev.append((t, 0, 1 - i / (N5 - 1), .5 * math.sin(i * 2.4), .55 if k < laps(i) else .9)); tm.append((t, i))
    done = T05 + T5; ev += [(T05, 3, 0, 0, 1), (done, 9, 1, 0, 1)]; tm = np.array(sorted(tm)); store(5, int((done + 1.6) * FPS), done, ev, tm=tm)


class S5(Packed):
    def __init__(s): super().__init__(5); s.hud = hud(5, [[("EACH BALL IS", w_)], [("FASTER.", r_), ("WILL", w_)], [("THEY", w_), ("LINE UP", r_)], [("AGAIN?", w_)]], "NOTES PLAYED"); s.bg = s.hud.bg.copy(); s.col = B.hue_rgb(np.linspace(.15, .93, N5)).astype(float); s.c = np.array([np.searchsorted(s.z["tm"][:, 0], (i + 1) / FPS) for i in range(s.n)]); s.b = bumps(s.c); s.last = [s.z["tm"][s.z["tm"][:, 1] == i, 0] for i in range(N5)]

    def frame(s, i):
        f = s.bg.copy(); t = (i + 1) / FPS; u = min(1, max(0, (t - T05) / T5)); X, Y, HI = [], [], []
        for q in range(N5):
            k = np.searchsorted(s.last[q], t, "right"); e = math.exp(-(t - s.last[q][k - 1]) / .35) if k else 0; HI.append(e); hoop1(f, CX, CY, r5[q] - .9 - .9 * e, r5[q] + .9 + .9 * e, s.col[q], .42 + .55 * e)
        S, C, A, Wd = [], [], [], []
        for q in range(N5):
            a = 2 * math.pi * laps(q) * u - math.pi / 2; X.append(CX + r5[q] * math.cos(a)); Y.append(CY + r5[q] * math.sin(a)); ln = min(.9, 2 * math.pi * laps(q) * min(u, .06)) if u < 1 else 0; m = 12
            for j in range(m): a1, a2 = a - ln * j / m, a - ln * (j + 1) / m; S.append((CX + r5[q] * math.cos(a1), CY + r5[q] * math.sin(a1), CX + r5[q] * math.cos(a2), CY + r5[q] * math.sin(a2))); C.append(s.col[q]); A.append(.75 * (1 - j / m) ** 1.5); Wd.append(9 * (1 - j / m) + 1)
        line(f, np.array(S), np.array(Wd), np.array(C), np.array(A)); fl = min(1, sum(HI) * .22); glow1(f, CX, CY - r5[0] + 20, CX, CY - R, 34, (255, 255, 255), .10 + .25 * fl); seg1(f, CX, CY - r5[0] + 20, CX, CY - R, 4, (255, 255, 255)); X, Y, HI = map(np.array, (X, Y, HI)); B.splat(f, X, Y, 10.5 + 3.5 * HI, (s.col + (255 - s.col) * .45 * HI[:, None]).astype(np.float32)); B.ring(f)
        if t >= s.done:
            v = t - s.done
            for q in range(3): g = (v - .12 * q) * 900; hoop1(f, CX, CY, max(0, g - 14), max(.1, g), (255, 255, 255), .5 * math.exp(-v / .4)) if 0 < g < R else None
            glow1(f, CX, CY - r5[0], CX, CY - R, 150, (255, 240, 200), .8 * math.exp(-v / .5))
        s.hud.count(f, int(s.c[i]), s.b[i]); finale(f, t - s.done); return f


# ---------- 6. клетки делятся, пока круг не полон ----------
N6 = 2900


def sim6():
    rg = np.random.default_rng(8); P, V = np.zeros((N6, 2)), np.zeros((N6, 2)); hue = np.zeros(N6); born = np.full(N6, -9.0); nx = np.full(N6, 1e9); on = np.zeros(N6, bool); st = np.zeros(N6, np.int64); P[0] = CX, CY; hue[0] = .44; on[0] = True; nx[0] = .9; n = 1; rF = R * math.sqrt(.895 / N6); pw = math.log(58 / rF) / math.log(N6); rr = 58.0; hits = np.zeros((10, 6)); F, m, C, ev, B_ = [], [], [], [], []; done = 0; fi = 0; h = 1 / 240
    while not done or fi / FPS < done + 1.7:
        for sb in range(4):
            t = fi / FPS + sb * h
            for i in np.where(nx[:n] <= t)[0]:
                if n >= N6: break
                a = rg.uniform(0, 6.283); d = np.array([math.cos(a), math.sin(a)]) * rr * .12; P[n] = P[i] + d; P[i] -= d; V[n] = V[i] = 0; hue[n] = np.clip(hue[i] + rg.normal(0, .022), .30, .66); hue[i] = np.clip(hue[i] + rg.normal(0, .010), .30, .66); on[n] = True; born[n] = born[i] = t; p = np.interp(t, [0, 6, 16, 22], [1.85, 1.95, 1.85, 1.5]); nx[n] = t + p * rg.uniform(.75, 1.25); nx[i] = t + p * rg.uniform(.75, 1.25); ev.append((t, 0, float((hue[n] - .3) / .36), (P[n, 0] - CX) / R, .9)); n += 1
                if n == N6: done = t
            rr += (58 * n ** -pw - rr) * .015; r = rr * (.74 + .26 * np.minimum(1, (t - born) / .45)); V[:n] += ((CX, CY) - P[:n]) * (2.2 if n < 1200 else .8) * h
            pbd(P, V, r, on, st, n, h, 0, 0, np.array([CX, CY, R]), NOSEG, NOPIN, 5 if n < 1500 else 8, .16 if n < 300 else .2, 60, 0, .90, hits, 0, t, 1e9)
        F.append(np.c_[P[:n], r[:n]].astype(np.float32)); m.append(n); C.append(hue[:n].astype(np.float32).copy()); fi += 1
    ev.append((done + .1, 9, 1, 0, 1)); store(6, fi, done, ev, m=m, P=np.concatenate(F), hue=np.concatenate(C))


class S6(Packed):
    def __init__(s): super().__init__(6); s.hud = hud(6, [[("EVERY", w_), ("CELL", w_)], [("DIVIDES", r_), ("UNTIL", w_)], [("IT IS", w_), ("FULL", r_)]], "CELLS"); s.bg = s.hud.bg.copy(); B.ring(s.bg); s.c = calm(s.z["m"]); s.b = bumps(s.c)

    def frame(s, i):
        f = s.bg.copy(); t = i / FPS; q, h = s.at(i, "P", "hue"); q = q.astype(float); X, Y, r = q.T; c = B.hue_rgb(h).astype(float); o = np.ones(len(X)); z = np.zeros(len(X))
        if t > s.done: d = np.hypot(X - CX, Y - CY); k = .8 * np.exp(-((d - (t - s.done) * 620) / 60) ** 2); c = c + (255 - c) * k[:, None]
        if len(X) < 60: glow(f, np.c_[X, Y, X, Y], r * 1.7, c, o * .22)
        w = np.maximum(1.2, r * .15); hoop(f, X, Y, z, r, c, o); hoop(f, X, Y, z, r - w, c * .26, o); hoop(f, X, Y, z, r * .36, c + (255 - c) * .55, o); s.hud.count(f, int(s.c[i]), s.b[i]); finale(f, t - s.done - .1); return f


if __name__ == "__main__": main({2: sim2, 3: sim3, 4: sim4, 5: sim5, 6: sim6}, {2: S2, 3: S3, 4: S4_, 5: S5, 6: S6})
