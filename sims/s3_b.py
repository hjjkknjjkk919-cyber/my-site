"""s2d03, сцены 7–11 на чёрном фоне. python3 s3_b.py <номер> sim | sheet [сек…] | render"""
from s3_kit import *
from s3_kit import w_, r_

# ---------- 7. красный ест зелёного, зелёный синего, синий красного ----------
N7, r7 = 450, 15.0; C7 = np.array([[255, 62, 74], [70, 235, 96], [70, 150, 255]], float)


@njit(cache=True)
def aim7(P, c, n, J):
    """Кого догонять, от кого бежать, где свои."""
    for i in range(n):
        bp, bq = 1e18, 1e18; jp = jq = -1; sx = sy = 0.0; m = 0
        for j in range(n):
            if j == i: continue
            dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = dx * dx + dy * dy
            if c[j] == (c[i] + 1) % 3 and d < bp: bp = d; jp = j
            elif c[j] == (c[i] + 2) % 3 and d < bq: bq = d; jq = j
            elif c[j] == c[i] and d < 8100: sx += dx; sy += dy; m += 1
        J[i, 0], J[i, 1], J[i, 2], J[i, 3] = jp, jq, sx / max(m, 1), sy / max(m, 1)


@njit(cache=True)
def step7(P, V, c, cool, n, r, h, t, ev, ne, A, F, J):
    acc = np.zeros((n, 2))
    for i in range(n):
        jp, jq = int(J[i, 0]), int(J[i, 1])
        if jp >= 0: dx, dy = P[jp, 0] - P[i, 0], P[jp, 1] - P[i, 1]; d = math.hypot(dx, dy) + 1; acc[i, 0] += dx / d * A; acc[i, 1] += dy / d * A
        if jq >= 0:
            dx, dy = P[jq, 0] - P[i, 0], P[jq, 1] - P[i, 1]; d = math.hypot(dx, dy) + 1
            if d < 210: acc[i, 0] -= dx / d * F; acc[i, 1] -= dy / d * F
        acc[i, 0] += J[i, 2] * 1.2 + (CX - P[i, 0]) * .35; acc[i, 1] += J[i, 3] * 1.2 + (CY - P[i, 1]) * .35
    for i in range(n):
        V[i] = V[i] * (1 - 1.5 * h) + acc[i] * h; s = math.hypot(V[i, 0], V[i, 1])
        if s > 330: V[i] *= 330 / s
        P[i] += V[i] * h
    Q = P.copy(); idx = np.argsort(P[:, 0])
    for it in range(3):
        for a_ in range(n):
            i = idx[a_]
            for b_ in range(a_ + 1, n):
                j = idx[b_]; dx = P[j, 0] - P[i, 0]
                if dx > 2 * r + 14: break
                dy = P[j, 1] - P[i, 1]; d2 = dx * dx + dy * dy
                if it == 0 and d2 < (2 * r + 1.5) ** 2 and c[i] != c[j]:
                    a, b = (i, j) if c[j] == (c[i] + 1) % 3 else (j, i)
                    if cool[b] < t and cool[a] < t + .3 and ne < len(ev): c[b] = c[a]; cool[b] = t + .55; ev[ne, 0], ev[ne, 1], ev[ne, 2], ev[ne, 3] = t, c[a], P[b, 0], b; ne += 1
                if d2 < 4 * r * r: d = math.sqrt(d2) + 1e-6; q = min(.3 * r, .5 * (2 * r - d)) / d; P[i, 0] -= dx * q; P[i, 1] -= dy * q; P[j, 0] += dx * q; P[j, 1] += dy * q
        for i in range(n):
            dx, dy = P[i, 0] - CX, P[i, 1] - CY; d = math.hypot(dx, dy)
            if d > R - r - 1: P[i, 0] = CX + dx / d * (R - r - 1); P[i, 1] = CY + dy / d * (R - r - 1)
    for i in range(n): V[i] += (P[i] - Q[i]) / h * .25
    return ne


def run7(seed, keep=False, end=42):
    rg = np.random.default_rng(int(seed)); a = np.repeat(np.array([-90, 30, 150]) * math.pi / 180, 150); q = np.sqrt((np.tile(np.arange(150), 3) + .5) / 150) * 205; th = np.tile(np.arange(150), 3) * 2.399963; P = np.c_[CX + 285 * np.cos(a) + q * np.cos(th), CY + 285 * np.sin(a) + q * np.sin(th)] + rg.normal(0, 1.5, (N7, 2)); c = np.repeat([0, 1, 2], 150); V = rg.normal(0, 14, (N7, 2)); cool = np.zeros(N7); ev = np.zeros((60000, 4)); ne = 0; J = np.zeros((N7, 4)); F, C, L, done = [], [], [], 0
    for fi in range(int(end * FPS)):
        for sb in range(2):
            t = (fi + sb / 2) / FPS
            if sb == 0 and fi % 2 == 0: aim7(P, c, N7, J)
            ne = step7(P, V, c, cool, N7, r7, 1 / 120, t, ev, ne, 620.0 * min(1, .25 + t / 3) + 25 * max(0, t - 14), 330.0 - 14 * min(24, max(0, t - 14)), J)
        if keep: F.append(P.astype(np.float32).copy()); C.append(c.astype(np.int8).copy()); L.append(np.maximum(0, cool - t - .15).astype(np.float32))
        if not done and len(np.unique(c)) == 1: done = t
        if done and t > done + 1.6: break
    return done, c[0], ev[:ne], F, C, L


def _r7(k): d, w, ev, *_ = run7(k); return round(d, 1), int(w), k, len(ev)


def sim7(seed=-1):
    if seed < 0:
        from multiprocessing import Pool
        with Pool(4) as p: L = p.map(_r7, range(24))
        print(L); ok = sorted((abs(d - 32), k) for d, w, k, e in L if d > 0); seed = ok[0][1]
    d, w, ev, F, C, L = run7(seed, True); cnt = np.array([[int((c == k).sum()) for k in range(3)] for c in C]); store(7, len(F), d, [(e[0], int(e[1]), e[1] / 2 * .6 + (e[3] % 5) / 12, (e[2] - CX) / R, .8) for e in ev] + [(d + .05, 9, 1, 0, 1)], P=np.array(F), c=np.array(C), l=np.array(L), cnt=cnt); print("победил", ("красный", "зелёный", "синий")[w], cnt[::240].tolist())


class S7(Packed):
    def __init__(s): super().__init__(7); s.hud = hud(7, [[("RED", tuple(C7[0].astype(int))), ("EATS", w_), ("GREEN", tuple(C7[1].astype(int)))], [("GREEN", tuple(C7[1].astype(int))), ("EATS", w_), ("BLUE", tuple(C7[2].astype(int)))], [("BLUE", tuple(C7[2].astype(int))), ("EATS", w_), ("RED", tuple(C7[0].astype(int)))], [("WHO", w_), ("WINS?", B.YELLOW)]], "RED      GREEN      BLUE"); s.bg = s.hud.bg.copy(); B.ring(s.bg); s.t = {}
    def frame(s, i):
        f = s.bg.copy(); t = i / FPS; P = s.z["P"][i].astype(float); c = C7[s.z["c"][i]]; k = np.clip(s.z["l"][i] / .4, 0, 1)[:, None]; c = c + (255 - c) * k
        if t > s.done: d = np.hypot(P[:, 0] - CX, P[:, 1] - CY); c = c + (255 - c) * (.8 * np.exp(-((d - (t - s.done) * 620) / 70) ** 2))[:, None]
        B.splat(f, P[:, 0], P[:, 1], np.full(N7, r7), c.astype(np.float32)); x = s.hud.x
        for q in range(3):
            v = int(s.z["cnt"][i][q]); key = (v, q)
            if key not in s.t: s.t[key] = B.text(str(v), B.F2, 118, tuple(C7[q].astype(int)))
            a = s.t[key]; B.over(f, a, int(x), int(s.hud.cy)); x += a.shape[1] + 26
        finale(f, t - s.done); return f


# ---------- 8. одинаковые сливаются: 1024 → 1 ----------
rad8 = lambda k: 11.2 * (238 / 11.2) ** (np.asarray(k) / 9)


@njit(cache=True)
def step8(P, V, r, lv, on, cool, born, n, h, t, sp, att, out, no, mg):
    for i in range(n):
        if not on[i]: continue
        if att > 0:
            b, j0 = 1e18, -1
            for j in range(n):
                if on[j] and j != i and lv[j] == lv[i]: d = (P[j, 0] - P[i, 0]) ** 2 + (P[j, 1] - P[i, 1]) ** 2
                else: continue
                if d < b: b = d; j0 = j
            if j0 >= 0: d = math.sqrt(b) + 1; V[i, 0] += (P[j0, 0] - P[i, 0]) / d * att * h; V[i, 1] += (P[j0, 1] - P[i, 1]) / d * att * h
        s = math.hypot(V[i, 0], V[i, 1]) + 1e-6; w = sp * (12.0 / r[i]) ** .22; k = 1 + (w / s - 1) * 1.2 * h; V[i] *= k; P[i] += V[i] * h
    for i in range(n):
        if not on[i]: continue
        for j in range(i + 1, n):
            if not on[j]: continue
            dx = P[j, 0] - P[i, 0]; s = r[i] + r[j]
            if dx > s or dx < -s: continue
            dy = P[j, 1] - P[i, 1]; d2 = dx * dx + dy * dy
            if d2 >= s * s: continue
            if lv[i] == lv[j] and cool[i] < t and cool[j] < t and mg:
                P[i] = (P[i] + P[j]) / 2; V[i] = (V[i] + V[j]) / 2 + np.array([dy, -dx]) * .3; lv[i] += 1; on[j] = False; born[i] = t; cool[i] = t + .22 + .05 * lv[i]; out[no, 0], out[no, 1], out[no, 2], out[no, 3], out[no, 4], out[no, 5] = t, P[i, 0], P[i, 1], lv[i], i, 0; no += 1; continue
            d = math.sqrt(d2) + 1e-6; mi, mj = r[i] ** 2, r[j] ** 2; q = min(s - d, 3.0) / d / (mi + mj); P[i, 0] -= dx * q * mj; P[i, 1] -= dy * q * mj; P[j, 0] += dx * q * mi; P[j, 1] += dy * q * mi; nx, ny = dx / d, dy / d; vn = (V[j, 0] - V[i, 0]) * nx + (V[j, 1] - V[i, 1]) * ny
            if vn < 0:
                a = 1.95 * vn / (mi + mj); V[i, 0] += a * mj * nx; V[i, 1] += a * mj * ny; V[j, 0] -= a * mi * nx; V[j, 1] -= a * mi * ny
                if vn < -90 and no < len(out): out[no, 0], out[no, 1], out[no, 2], out[no, 3], out[no, 4], out[no, 5] = t, P[i, 0], P[i, 1], min(lv[i], lv[j]), -vn, 1; no += 1
        dx, dy = P[i, 0] - CX, P[i, 1] - CY; d = math.hypot(dx, dy); lim = R - r[i] - 1
        if d > lim and d > 1e-6:
            nx, ny = dx / d, dy / d; q = max(0.0, d - max(lim, 0.0)); P[i, 0] -= nx * min(q, 4.0); P[i, 1] -= ny * min(q, 4.0); vn = V[i, 0] * nx + V[i, 1] * ny
            if vn > 0:
                V[i, 0] -= 1.97 * vn * nx; V[i, 1] -= 1.97 * vn * ny
                if vn > 90 and no < len(out): out[no, 0], out[no, 1], out[no, 2], out[no, 3], out[no, 4], out[no, 5] = t, P[i, 0], P[i, 1], lv[i], vn, 2; no += 1
    return no


def run8(seed, keep=False):
    rg = np.random.default_rng(int(seed)); n = 1024; q = R * .965 * np.sqrt((np.arange(n) + .5) / n); th = np.arange(n) * 2.399963; P = np.c_[CX + q * np.cos(th), CY + q * np.sin(th)]; a = rg.uniform(0, 6.283, n); V = np.c_[np.cos(a), np.sin(a)] * 150; lv = np.zeros(n, np.int64); on = np.ones(n, bool); cool = rg.uniform(.7, 5.5, n); born = np.full(n, -9.0); out = np.zeros((400000, 6)); no = 0; F, m, done = [], [], 0; last = 1024; tl = 0
    for fi in range(44 * FPS):
        for sb in range(4):
            t = fi / FPS + sb / 240; c = int(on.sum()); r = np.where(born > 0, rad8(np.maximum(lv - 1, 0)) + (rad8(lv) - rad8(np.maximum(lv - 1, 0))) * np.minimum(1, (t - born) / .16), rad8(lv)); r[(born > 0) & (lv == 10)] = rad8(9) + (480 - rad8(9)) * ease((t - born[(born > 0) & (lv == 10)][0]) / .9) if done else rad8(10)
            if c != last: last = c; tl = t
            no = step8(P, V, r, lv, on, cool, born, n, 1 / 240, t, np.interp(c, [1, 4, 40, 400, 1024], [430, 430, 380, 230, 170]), np.interp(c, [2, 60, 300, 1024], [420, 420, 260, 60]) + 700 * max(0, t - tl - .6), out, no, True)
            if c > 1 and on.sum() == 1: done = t
        if keep: j = np.where(on)[0]; F.append(np.c_[P[j], r[j], lv[j], np.minimum(9, t - born[j])].astype(np.float32)); m.append(len(j))
        if (done and t > done + 2.4) or (not keep and done): break
    return done, out[:no], F, m


def _r8(k): return round(run8(k)[0], 1), k


def sim8(seed=-1):
    if seed < 0:
        
        from multiprocessing import Pool
        with Pool(4) as p: L = p.map(_r8, range(16))
        print(L); L = [q for q in L if q[0] > 0]; seed = min(L, key=lambda q: abs(q[0] - 31.5))[1]
    d, o, F, m = run8(seed, True); ev = [(e[0], 0, 1 - e[3] / 10, (e[1] - CX) / R, .6 + .04 * e[3]) for e in o if e[5] == 0] + [(e[0], 1, 1 - e[3] / 10, (e[1] - CX) / R, min(1, e[4] / 700)) for e in o if e[5] > 0] + [(d + .5, 9, 0, 0, 1)]; store(8, len(F), d, ev, m=m, P=np.concatenate(F), mg=o[o[:, 5] == 0]); print("осталось по секундам", m[::120])


H8 = np.array([.58, .50, .43, .36, .28, .16, .09, .02, .93, .84, .14])
class S8(Packed):
    def __init__(s): super().__init__(8); s.hud = hud(8, [[("TWINS", w_), ("MERGE.", r_)], [("CAN", w_), ("1,024", r_), ("BALLS", w_)], [("BECOME", w_), ("ONE?", r_)]], "BALLS LEFT"); s.bg = s.hud.bg.copy(); B.ring(s.bg); s.c = calm(s.z["m"]); s.b = bumps(s.c)
    def frame(s, i):
        f = s.bg.copy(); t = i / FPS; q, = s.at(i, "P"); q = q.astype(float); q = q[np.argsort(-q[:, 2])]; c = B.hue_rgb(H8[q[:, 3].astype(int)]).astype(float); k = np.exp(-q[:, 4] / .10)[:, None] * .7; c = c + (255 - c) * k; mg = s.z["mg"]; a = mg[(mg[:, 0] <= t) & (mg[:, 0] > t - .35)]
        if t > s.done: glow1(f, q[0, 0], q[0, 1], q[0, 0], q[0, 1], min(R * 1.25, q[0, 2] * 1.5), c[0], .5)
        B.splat(f, q[:, 0], q[:, 1], q[:, 2] * (1 + .10 * np.sin(np.minimum(q[:, 4], .35) / .35 * 9.4) * np.exp(-q[:, 4] / .1)), c.astype(np.float32)); S, C, A = [], [], []
        for e in a[-70:]:
            g = np.random.default_rng(int(e[0] * 1e4) + int(e[4])); u = (t - e[0]) / .35; r = float(rad8(e[3])); col = B.hue_rgb(np.array([H8[int(e[3])]]))[0]
            for _ in range(4 if len(a) > 30 else 9): th = g.uniform(0, 6.283); v = g.uniform(.5, 1.3) * (40 + r * .7); x, y = e[1] + math.cos(th) * (r + v * u), e[2] + math.sin(th) * (r + v * u); S.append((x, y, x + .1, y)); C.append(col); A.append(1 - u)
        if S: line(f, np.array(S), np.full(len(S), 5.0), np.array(C, float), np.array(A))
        s.hud.count(f, int(s.c[i]), s.b[i]); finale(f, t - s.done - .8); return f


# ---------- 9. доска Гальтона: 1650 шаров ----------
N9, r9 = 1650, 4.2; X9, W9, Y9, YB = CX - 480, 960, 60, 1034; BN = 19; BW = W9 / BN; ROW = 11; PY = 112; DY = 41
PIN9 = np.array([(X9 + BW * (c + (.5 if q % 2 else 0)), PY + DY * q, 5.0) for q in range(ROW) for c in range(0 if q % 2 else 1, BN)])
SEG9 = np.array([(X9 + BW * k, PY + DY * ROW + 6, X9 + BW * k, YB, 1.5) for k in range(1, BN)] + [(X9 - 3, 0, X9 - 3, YB, 3), (X9 + W9 + 3, 0, X9 + W9 + 3, YB, 3), (X9 - 6, YB + 4, X9 + W9 + 6, YB + 4, 4)] + [(CX - 60, 0, CX - 17, 62, 3), (CX + 60, 0, CX + 17, 62, 3)])


@njit(cache=True)
def step9(P, V, on, slow, st, n, h, t, hits, nh, g, top, BO, DR):
    """Как pbd, но гвозди и стенки ищутся по месту: 1650 шаров считаются быстро. Уснувшие в ячейках шары только держат остальных."""
    r = r9; cell = 2 * r * 1.02; nx, ny = int(W9 / cell) + 8, 130; x0 = X9 - 20; head = np.full(nx * ny, -1); nxt = np.full(n, -1); Q = P[:n].copy(); K = np.zeros((n, 3))
    for i in range(n):
        if on[i] and not slow[i]: V[i, 1] += g * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        if on[i]: c = min(nx - 1, max(0, int((P[i, 0] - x0) / cell))) + nx * min(ny - 1, max(0, int((P[i, 1] + 60) / cell))); nxt[i] = head[c]; head[c] = i
    for it in range(4):
        for i in range(n):
            if not on[i] or slow[i]: continue
            cx, cy = min(nx - 1, max(0, int((P[i, 0] - x0) / cell))), min(ny - 1, max(0, int((P[i, 1] + 60) / cell)))
            for yy in range(max(0, cy - 1), min(ny, cy + 2)):
                for xx in range(max(0, cx - 1), min(nx, cx + 2)):
                    j = head[xx + nx * yy]
                    while j >= 0:
                        if j != i:
                            dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d2 = dx * dx + dy * dy
                            if 1e-9 < d2 < 4 * r * r:
                                d = math.sqrt(d2); q = (2 * r - d) / d
                                if slow[j]: P[i, 0] -= dx * q; P[i, 1] -= dy * q
                                else: P[i, 0] -= dx * q * .5; P[i, 1] -= dy * q * .5; P[j, 0] += dx * q * .5; P[j, 1] += dy * q * .5
                        j = nxt[j]
            for k in range(len(PIN9)):
                if abs(PIN9[k, 1] - P[i, 1]) > 11: continue
                dx, dy = P[i, 0] - PIN9[k, 0], P[i, 1] - PIN9[k, 1]; d = math.hypot(dx, dy); lim = r + 5.0
                if d < lim: P[i, 0] += dx / d * (lim - d); P[i, 1] += dy / d * (lim - d); K[i] = np.array([1.0, dx / d, dy / d])
            for k in range(len(SEG9)):
                ax, ay, bx, by, w = SEG9[k]
                if min(ax, bx) - 12 > P[i, 0] or max(ax, bx) + 12 < P[i, 0]: continue
                ex, ey = bx - ax, by - ay; u = min(1.0, max(0.0, ((P[i, 0] - ax) * ex + (P[i, 1] - ay) * ey) / (ex * ex + ey * ey))); dx, dy = P[i, 0] - ax - u * ex, P[i, 1] - ay - u * ey; d = math.hypot(dx, dy); lim = r + w
                if d < lim and d > 1e-9: P[i, 0] += dx / d * (lim - d); P[i, 1] += dy / d * (lim - d); K[i] = np.array([2.0, dx / d, dy / d])
    for i in range(n):
        if not on[i] or slow[i]: continue
        vx, vy = V[i, 0], V[i, 1]; V[i, 0] = (P[i, 0] - Q[i, 0]) / h; V[i, 1] = (P[i, 1] - Q[i, 1]) / h
        V[i, 0] *= DR
        if P[i, 1] > top: V[i] *= .985
        if K[i, 0] > 0:
            vn = -(vx * K[i, 1] + vy * K[i, 2])
            if vn > 40:
                V[i, 0] += K[i, 1] * vn * BO; V[i, 1] += K[i, 2] * vn * BO
                if st[i] == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, P[i, 0], P[i, 1], vn, K[i, 0]; nh += 1
            st[i] = 8
        elif st[i] > 0: st[i] -= 1
        s = math.hypot(V[i, 0], V[i, 1])
        if s > 620: V[i] *= 620 / s
    return nh


def sim9(BO=.32, DR=.985):
    rg = np.random.default_rng(2); P, V = np.zeros((N9, 2)), np.zeros((N9, 2)); on = np.zeros(N9, bool); slow = np.zeros(N9, bool); land = np.zeros(N9, bool); st = np.zeros(N9, np.int64); still = np.zeros(N9, int); age = np.zeros(N9, int); hits = np.zeros((400000, 6)); nh = 0; n = 0; F, m, C, ev = [], [], [], []; done = 0; fi = 0; h = 1 / 240; top = PY + DY * ROW + 10
    while not done or fi / FPS < done + 2.3:
        for sb in range(4):
            t = fi / FPS + sb * h; want = min(N9, int(np.interp(t, [.0, 4, 16.5], [0, 190, N9])))
            if n < want: P[n] = CX + rg.uniform(-5, 5), 34; V[n] = rg.normal(0, 12), 120; on[n] = True; n += 1
            nh = step9(P, V, on, slow, st, n, h, t, hits, nh, 620.0, top, BO, DR)
        o = P[:n, 1] > top + 12; j = np.where(o & ~land[:n])[0]; v = np.hypot(*V[:n].T); still[:n] = np.where((v < 60) & o, still[:n] + 1, 0); age[:n] += o; new = ((still[:n] >= 3) | (age[:n] > 170)) & ~land[:n]; land[:n] |= new
        for i in np.where(new)[0]: ev.append((t, 0, abs(P[i, 0] - CX) / 480, (P[i, 0] - CX) / R, .7))
        slow[:n] = (still[:n] > 25) | (age[:n] > 260); F.append(P[:n].astype(np.float32).copy()); m.append(n); C.append(int(land.sum())); fi += 1
        if not done and land.sum() == N9: done = t
        if t > 45: j = np.where(~land)[0]; print("не легли", len(j), P[j[::8]].round(0).tolist()); break
    ev += [(x[0], 1, (x[2] - PY) / (DY * ROW), (x[1] - CX) / R, min(1, x[3] / 420)) for x in hits[:nh] if x[4] == 1] + [(done + .1, 9, 1, 0, 1)]; b = np.histogram(P[:, 0], BN, (X9, X9 + W9))[0]; print("по ячейкам", b.tolist(), "разброс", round(math.sqrt((b * (np.arange(BN) - 9) ** 2).sum() / N9), 2)); store(9, fi, done, ev, m=m, P=np.concatenate(F), cnt=C, bins=b)


class S9(Packed):
    def __init__(s):
        super().__init__(9); s.hud = hud(9, [[("WHERE", w_), ("WILL", w_)], [("1,650", r_), ("BALLS", w_)], [("LAND?", r_)]], "BALLS LANDED"); f = s.bg = s.hud.bg.copy()
        hoop(f, PIN9[:, 0], PIN9[:, 1], np.zeros(len(PIN9)), PIN9[:, 2], np.full((len(PIN9), 3), 235.0), np.ones(len(PIN9))); q = SEG9; line(f, q[:, :4], np.maximum(2.5, q[:, 4] * 2), np.array([[96, 104, 128]] * (BN - 1) + [[255, 255, 255]] * 5, float), np.ones(len(q))); s.c = calm(s.z["cnt"]); s.b = bumps(s.c); b = s.z["bins"]; sd = math.sqrt((b * (np.arange(BN) - 9) ** 2).sum() / N9); x = np.linspace(-9.5, 9.5, 120); y = N9 / sd / math.sqrt(2 * math.pi) * np.exp(-x ** 2 / 2 / sd ** 2); px = (2 * r9) ** 2 * .90 / BW; s.cv = np.c_[CX + x * BW, YB - y * px]

    def frame(s, i):
        f = s.bg.copy(); t = i / FPS; P, = s.at(i, "P"); n = len(P); c = B.hue_rgb((.55 + np.arange(n) / N9 * 1.45) % 1).astype(np.float32); B.splat(f, P[:, 0].astype(float), P[:, 1].astype(float), np.full(n, r9), c)
        if t > s.done + .15: k = int(np.clip((t - s.done - .15) / .9, 0, 1) * 119); S = np.c_[s.cv[:k], s.cv[1:k + 1]]; glow(f, S[::3], np.full(len(S[::3]), 16.0), np.full((len(S[::3]), 3), 255.0), np.full(len(S[::3]), .25)); line(f, S, np.full(k, 5.0), np.full((k, 3), 255.0), np.ones(k))
        s.hud.count(f, int(s.c[i]), s.b[i]); finale(f, t - s.done); return f


# ---------- 10. один убежал — трое вернулись ----------
N10 = 2100; r10 = 9.0; RH = 500.0; GAPW = .6; BO10 = .7


def hexa(a):
    p = np.array([[CX + RH * math.cos(a + k * math.pi / 3), CY + RH * math.sin(a + k * math.pi / 3)] for k in range(7)]); S = [(*p[k], *p[k + 1], 5.0) for k in range(1, 5)]; g = GAPW / 2; S += [(*(p[0] + (p[1] - p[0]) * g), *p[1], 5.0), (*p[5], *(p[0] + (p[5] - p[0]) * g), 5.0)]; return np.array(S)


def sim10(seed=16, w=2.5, goal=1000):
    rg = np.random.default_rng(int(seed)); M = 9000; P, V = np.zeros((M, 2)), np.zeros((M, 2)); on = np.zeros(M, bool); inn = np.zeros(M, bool); st = np.zeros(M, np.int64); hue = np.zeros(M); n = 1; on[0] = inn[0] = True; P[0] = CX, CY - 60; V[0] = 260, -260; hue[0] = .9; hits = np.zeros((600000, 6)); nh = 0; F, m, C, A, ev = [], [], [], [], []; done = 0; fi = 0; h = 1 / 240; esc = 0; queue = []; ap = RH * math.cos(math.pi / 6)
    while not done or fi / FPS < done + 1.9:
        for sb in range(4):
            t = fi / FPS + sb * h; a = 1.047 - w * 1.7 + w * t; big_ = n > 300; nh = pbd(P, V, np.full(M, r10), on, st, n, h, 0, 1150, np.array([0, 0, -1.0]), hexa(a), NOPIN, 4 if not big_ else 5, .3, 1e9 if n < 200 else 160, BO10 if n < 60 else .4, .9993 if n < 60 else .998, hits, nh, t, 100)
            d = P[:n] - (CX, CY); th = np.arctan2(d[:, 1], d[:, 0]) - a; th = np.mod(th, math.pi / 3) - math.pi / 6; o = np.hypot(*d.T) * np.cos(th) > ap + 8
            for i in np.where(o & inn[:n] & on[:n])[0]:
                inn[i] = False; esc += 1; ev.append((t, 0, (esc % 7) / 7, (P[i, 0] - CX) / R, .8))
                if not done: queue += [t + .02 + .03 * k for k in range(3)]
            if queue and queue[0] <= t and n < M - 3:
                q = queue.pop(0); g = rg.uniform(0, 6.283); P[n] = CX + rg.uniform(-16, 16), CY - 40 + rg.uniform(-16, 16); V[n] = 330 * math.cos(g), 330 * math.sin(g) - 120; on[n] = inn[n] = True; hue[n] = B.HUES[rg.integers(10)]; ev.append((t, 2, (n % 8) / 8, (P[n, 0] - CX) / R, .6)); n += 1
            on[:n] &= P[:n, 1] < 1130
            if not done and inn[:n].sum() >= goal: done = t
        j = np.where(on[:n])[0]; F.append(np.c_[P[j], j].astype(np.float32)); m.append(len(j)); C.append(int(inn.sum())); A.append(a); fi += 1
        if t > 40: break
    ev += [(x[0], 1, (x[5] % 8) / 8, (x[1] - CX) / R, min(1, x[3] / 900)) for x in hits[:nh] if x[3] > 130] + [(done, 9, 1, 0, 1)]; print("шаров по 2 с", C[::120], "зерно", seed); store(10, fi, done, ev, m=m, P=np.concatenate(F), hue=hue[:n], cnt=C, a=A)


class S10(Packed):
    def __init__(s): super().__init__(10); s.hud = hud(10, [[("IF ONE", w_), ("ESCAPES,", r_)], [("THREE", r_), ("COME", w_)], [("BACK", w_)]], "BALLS INSIDE"); s.c = calm(s.z["cnt"]); s.b = bumps(s.c); s.last = np.array([e[0] for e in s.z["ev"] if e[1] == 0])
    def frame(s, i):
        f = s.hud.bg.copy(); t = i / FPS; q, = s.at(i, "P"); q = q.astype(float); u = t / s.done; c = B.hue_rgb(np.array([(.70 + .45 * min(1, u)) % 1]))[0].astype(float); H_ = hexa(float(s.z["a"][i])); k = np.searchsorted(s.last, t, "right"); e = math.exp(-(t - s.last[k - 1]) / .15) if k else 0; c = c + (255 - c) * .55 * e; B.splat(f, q[:, 0], q[:, 1], np.full(len(q), r10), B.hue_rgb(s.z["hue"][q[:, 2].astype(int)])); m = len(H_); glow(f, H_[:, :4], np.full(m, 34.0), np.tile(c, (m, 1)), np.full(m, .35)); line(f, H_[:, :4], np.full(m, 11.0), np.tile(c, (m, 1)), np.ones(m)); line(f, H_[:, :4], np.full(m, 4.0), np.tile(c + (255 - c) * .6, (m, 1)), np.ones(m)); g = np.zeros((H, W)); s.hud.count(f, int(s.c[i]), s.b[i]); finale(f, t - s.done); return f


# ---------- 11. каждый шар растёт, пока не коснётся другого ----------
def sim11():
    rg = np.random.default_rng(21); X, Y, r0, v, t0, rf, tf = ([] for _ in range(7)); ev = []; N = 3300; act = []; t = .1; dt = 1 / 240; k = 0; Pn = np.zeros((N, 2)); Rn = np.zeros(N); n = 0; gone = 0; done = 0; F = []; rate = lambda t: np.interp(t, [0, 3, 9, 16, 21], [4, 9, 60, 260, 420])
    G = np.zeros(N); T0 = np.zeros(N); T1 = np.full(N, 1e9); live = np.zeros(N, bool); acc = 1.0; cap = np.zeros(N)
    while True:
        t += dt; acc += rate(t) * dt
        while acc >= 1 and n < N and t < 22.0:
            acc -= 1; best = None
            for _ in range(400):
                a, q = rg.uniform(0, 6.283), math.sqrt(rg.random()) * (R - 3); p = (CX + q * math.cos(a), CY + q * math.sin(a)); gap = min(R - q, (np.hypot(Pn[:n, 0] - p[0], Pn[:n, 1] - p[1]) - Rn[:n]).min() if n else 1e9)
                if gap > (2.6 if t > 9 else 14 if t > 3 else 40) and (best is None or gap > best[0]): best = (gap, p)
                if best and _ > (6 if t > 9 else 40): break
            if best is None: continue
            Pn[n] = best[1]; Rn[n] = .5; G[n] = np.interp(t, [0, 4, 10, 20], [70, 60, 45, 40]) * rg.uniform(.7, 1.3); cap[n] = np.interp(t, [0, 3, 8, 14, 20], [92, 62, 34, 20, 12]) * rg.uniform(.6, 1.1); T0[n] = t; live[n] = True; n += 1
        L = np.where(live[:n])[0]
        if len(L):
            Rn[L] += G[L] * dt; stop = Rn[L] >= cap[L]; d = np.hypot(Pn[L, None, 0] - Pn[None, :n, 0], Pn[L, None, 1] - Pn[None, :n, 1]) - Rn[None, :n]; d[np.arange(len(L)), L] = 1e9; g = np.minimum(d.min(1), R - 1 - np.hypot(Pn[L, 0] - CX, Pn[L, 1] - CY)); hit = g <= Rn[L]
            for q, i in enumerate(L):
                if hit[q] or stop[q]: Rn[i] = min(Rn[i], max(1.2, g[q])); live[i] = False; T1[i] = t; ev.append((t, 0, 1 - min(1, math.log(max(Rn[i], 3) / 3) / math.log(30)), (Pn[i, 0] - CX) / R, .55 + .45 * min(1, Rn[i] / 50)))
        if t > 22 and not live[:n].any(): break
    fill = (Rn[:n] ** 2).sum() / R ** 2; done = t + .1; print("шаров", n, "заполнено", round(fill, 3), "радиусы", np.percentile(Rn[:n], [0, 50, 90, 100]).round(1)); ev.append((done, 9, 1, 0, 1)); store(11, int((done + 1.7) * FPS), done, ev, P=Pn[:n], rf=Rn[:n], g=G[:n], t0=T0[:n], t1=T1[:n])


class S11(Packed):
    def __init__(s): super().__init__(11); s.hud = hud(11, [[("EVERY", w_), ("BALL", w_)], [("GROWS", r_), ("UNTIL", w_)], [("IT", w_), ("TOUCHES", r_)]], "BALLS"); s.bg = s.hud.bg.copy(); B.ring(s.bg); s.c = calm([int((s.z["t0"] <= i / FPS).sum()) for i in range(s.n)]); s.b = bumps(s.c); s.col = B.hue_rgb(np.interp(np.log(np.maximum(3, s.z["rf"])), np.log([3, 7, 15, 30, 60, 95]), [.60, .46, .33, .15, .06, .985 - 1]) % 1).astype(float)
    def frame(s, i):
        f = s.bg.copy(); t = i / FPS; z = s.z; j = np.where(z["t0"] <= t)[0]; r = np.minimum(z["rf"][j], .5 + z["g"][j] * (t - z["t0"][j])); r = np.where(t >= z["t1"][j], z["rf"][j], r); u = np.maximum(0, t - z["t1"][j]); w = np.where(t < z["t1"][j], .62, .62 * np.exp(-u / .22)); c = s.col[j]; c = c + (255 - c) * w[:, None]
        if t > s.done: d = np.hypot(*(z["P"][j] - (CX, CY)).T); c = c + (255 - c) * (.8 * np.exp(-((d - (t - s.done) * 620) / 70) ** 2))[:, None]
        B.splat(f, z["P"][j, 0], z["P"][j, 1], r, c.astype(np.float32)); s.hud.count(f, int(s.c[i]), s.b[i]); finale(f, t - s.done); return f


if __name__ == "__main__": main({7: sim7, 8: sim8, 9: sim9, 10: sim10, 11: sim11}, {7: S7, 8: S8, 9: S9, 10: S10, 11: S11})
