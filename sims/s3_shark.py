"""s2d03, сцена 1: акула. Каждый съеденный шар выходит двумя: 1 → 6 767 (приказ 26.12.2026: на обложке 6767, и в ролике ровно столько; в v3 было 6 800, до v2 — 8 192). Конец = картинка обложки.
Рисунок — shark_dark.py (v4, «более устрашающая»), прежний мультяшный — shark_art.py: из него осталась геометрия челюстей, поэтому физика та же. Другая кожа — строка SKIN.
python3 s3_shark.py sim | sheet [сек…] | check | render"""
import math, sys, time
import numpy as np
from numba import njit
from PIL import Image
import shark_art as SA
import shark_dark as SD
import s3_base as B
from s3_base import CX, CY, FPS, H, OUT, R, W

N, Z = 6767, R / 464.0; LAST = round(3400 * N / 8192); TAIL = 1800; LEN = 1226; OX, OY = CX, CY + 363 * Z; LJ, HR = SA.L * Z, SA.HR * Z; SUB = 4; G = 1500.0; OP = math.radians(SA.OPEN)
TC, TH, TO = .16, .25, .20                                                     # закрыть, жевать, открыть
BK = (np.maximum(SA.THICK, np.where(np.abs(SA.T_ * SA.L - 238) < 52, 42 + np.sqrt(np.maximum(0, 52.0 ** 2 - (SA.T_ * SA.L - 238) ** 2)), 0)) + 7) * Z     # толщина челюсти вдоль носа (спина, глаз)
SIM = OUT / "s01.npz"; SKIN = ("dark", "dark")                                   # кожа левой и правой челюсти: "dark" или "bone"


@njit(cache=True)
def step(P, V, Rr, on, st, tag, n, r, a, da, h, t, bounce, damp, hits, nh, gr, BK, new, lc, kin, its):
    """Один подшаг: падение, шары не перекрываются, круг держит снаружи, челюсти — снизу. tag 1 — будет съеден в этом укусе."""
    sa, ca = math.sin(a), math.cos(a); Q = P[:n].copy(); cell = 2 * r * 1.02; x0, y0 = 700.0, 0.0; nx, ny = int(1080 / cell) + 3, int(1090 / cell) + 3
    VN = np.zeros(n); NX = np.zeros(n); NY = np.zeros(n); K = np.zeros(n, np.int64)
    for i in range(n):
        if on[i] and not kin[i]: V[i, 1] += G * gr[i] * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
    head = np.full(nx * ny, -1); nxt = np.full(n, -1)
    for i in range(n):
        if on[i]: c = min(nx - 1, max(0, int((P[i, 0] - x0) / cell))) + nx * min(ny - 1, max(0, int((P[i, 1] - y0) / cell))); nxt[i] = head[c]; head[c] = i
    mx = (.35 if n <= 600 else .25 if damp < .99 else .30 if da != 0 else .20) * r; cap = 1e9 if n <= 600 else 90.0      # в толпе шары расходятся мягко: выталкивание не превращается в рывок
    for it in range(its):
        for i in range(n):
            if not on[i]: continue
            cx, cy = min(nx - 1, max(0, int((P[i, 0] - x0) / cell))), min(ny - 1, max(0, int((P[i, 1] - y0) / cell)))
            for gy in range(max(0, cy - 1), min(ny, cy + 2)):
                for gx in range(max(0, cx - 1), min(nx, cx + 2)):
                    j = head[gx + nx * gy]
                    while j >= 0:
                        if j > i and not (kin[i] and kin[j]):
                            dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = Rr[i] + Rr[j]; d2 = dx * dx + dy * dy
                            if d2 < s * s:
                                d = math.sqrt(d2) + 1e-6; q = min(mx, .5 * (s - d)) / d; wi, wj = (0.0 if kin[i] else 2.0 if kin[j] else 1.0), (0.0 if kin[j] else 2.0 if kin[i] else 1.0); P[i, 0] -= dx * q * wi; P[i, 1] -= dy * q * wi; P[j, 0] += dx * q * wj; P[j, 1] += dy * q * wj
                        j = nxt[j]
        for i in range(n):
            if not on[i] or kin[i]: continue
            dx, dy = P[i, 0] - CX, P[i, 1] - CY; d = math.hypot(dx, dy); lim = R - Rr[i] - 1
            if d > lim: P[i, 0] = CX + dx / d * lim; P[i, 1] = CY + dy / d * lim; K[i] = 1; NX[i], NY[i] = -dx / d, -dy / d
            dx, dy = P[i, 0] - OX, P[i, 1] - OY; d = math.hypot(dx, dy); lim = HR + Rr[i] + 6
            if d < lim: q = min(lim - d, 2.5) / (d + 1e-6) if d < lim - 8 else (lim - d) / d; P[i, 0] += dx * q; P[i, 1] += dy * q; K[i] = 2; NX[i], NY[i] = dx / d, dy / d
            if tag[i]: continue                                                # его накроет челюсть: до этого он обычный шар, лежит и держит соседей
            s = 1.0 if P[i, 0] >= OX else -1.0; X, Y = abs(P[i, 0] - OX), OY - P[i, 1]; u, v = X * sa + Y * ca, -X * ca + Y * sa      # челюсть — твёрдое тело с обеих сторон: внутри лежат, снаружи скатываются
            if u <= 0 or u >= (LJ if new[i] else lc) + Rr[i]: continue
            bk = BK[min(79, int(u / LJ * 79))] + Rr[i]; inn, out, tip = Rr[i] + 7 - v, v + bk, lc + Rr[i] - u
            if new[i]:                                                         # только что вылетел из пасти: он внутри, челюсть расходится мимо него
                if a < OP - .02 or inn <= 0: continue
                out = tip = 1e9
            if inn <= 0 or out <= 0: continue
            K[i] = 2
            if tip < inn and tip < out: q = min(tip, 2.5); P[i, 0] += s * sa * q; P[i, 1] -= ca * q; NX[i], NY[i] = s * sa, -ca
            elif inn < out and a > .35: q = min(inn, 2.5) if v < Rr[i] * .3 else inn; P[i, 0] -= s * ca * q; P[i, 1] -= sa * q; NX[i], NY[i] = -s * ca, -sa
            else: q = min(out, 2.5); P[i, 0] += s * ca * q; P[i, 1] += sa * q; NX[i], NY[i] = s * ca, sa
    for i in range(n):
        if not on[i] or kin[i]: continue
        dx, dy = P[i, 0] - Q[i, 0], P[i, 1] - Q[i, 1]; d = math.hypot(dx, dy)
        if d > 11.0: P[i, 0] = Q[i, 0] + dx / d * 11.0; P[i, 1] = Q[i, 1] + dy / d * 11.0      # никто не прыгает: не дальше 44 px за кадр
        vx, vy = V[i, 0], V[i, 1]; V[i, 0] = (P[i, 0] - Q[i, 0]) / h * damp; V[i, 1] = (P[i, 1] - Q[i, 1]) / h * damp; dx, dy = V[i, 0] - vx, V[i, 1] - vy; d = math.hypot(dx, dy)
        if d > cap: V[i, 0] = vx + dx / d * cap; V[i, 1] = vy + dy / d * cap
        sp = math.hypot(V[i, 0], V[i, 1])
        if sp > 1700: V[i, 0] *= 1700 / sp; V[i, 1] *= 1700 / sp
        if K[i]:
            vn = -(vx * NX[i] + vy * NY[i])
            if vn > 90:
                V[i, 0] += NX[i] * vn * bounce; V[i, 1] += NY[i] * vn * bounce
                if st[i] == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, P[i, 0], P[i, 1], vn, float(K[i]); hits[nh, 5] = i; nh += 1
            st[i] = 6
        elif st[i] > 0: st[i] -= 1
    return nh


def area():
    y, x = np.mgrid[0:H, 0:W]; X, Y = np.abs(x - OX), OY - y; v = -X * math.cos(OP) + Y * math.sin(OP); return int(((np.hypot(x - CX, y - CY) < R) & (v > 7) & (np.hypot(X, Y) > HR + 6)).sum())


def pocket():
    y, x = np.mgrid[0:H, 0:W]; X, Y = np.abs(x - OX), OY - y; v = -X * math.cos(OP) + Y * math.sin(OP); u = X * math.sin(OP) + Y * math.cos(OP); return int(((np.hypot(x - CX, y - CY) < R) & (v < -np.interp(np.clip(u / LJ, 0, 1), SA.T_, BK)) & (np.hypot(X, Y) > HR + 6)).sum())


DL = float(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[1] == 'sim' else .02      # сколько насыпается в пасть перед предпоследним укусом
GP = .70                                                                       # в толпе у кончика носа есть проход вдоль стенки: шары перетекают из-под челюсти наверх


def sim(seed=6, out=SIM, end=23.0):
    rg = np.random.default_rng(seed); RF = math.sqrt((area() + pocket()) * .96 / (math.pi * N)); print('под челюстями места', pocket(), 'из', area()); pw = math.log(31 / RF) / math.log(N); rad = lambda n: 31 * n ** -pw; print("радиус в конце", round(RF, 2))
    P, V = np.zeros((N, 2)), np.zeros((N, 2)); on = np.zeros(N, np.bool_); st = np.zeros(N, np.int64); tag = np.zeros(N, np.bool_); hue = B.HUES[rg.integers(0, len(B.HUES), N)] + rg.normal(0, .008, N); hue[0] = .055
    P[0] = (CX - 60, CY - 330); V[0] = (150, 260); on[0] = True; gm, ones = np.ones(N), np.ones(N); fresh = np.zeros(N, bool); none = np.zeros(N, bool); kin = np.zeros(N, bool); q0, v0 = np.zeros((N, 2)), np.zeros((N, 2)); tk = -9.0; n = shown = 1; r = 31.0; hits = np.zeros((400000, 6)); nh = 0; bites = []; miss = []; eats = []; births = []; F = []; cnt = []; angs = []; next_ = 1.05; ph = 0; tb = 0.0; q = []; done = 0.0; h = 1 / FPS / SUB; a_ = OP; e_ = 0.0; th_, to_ = TH, TO; rf = 0.0
    gap = lambda k: np.interp(k, [0, 1, 4, 10, 14], [1.42, 1.38, 1.24, 1.10, 1.04])
    for fi in range(int(end * FPS)):
        for sb in range(SUB):
            t = fi / FPS + sb * h; a = OP
            if ph == 0 and t >= next_ and n < N:
                d = np.hypot(P[:n, 0] - OX, OY - P[:n, 1]); th = np.abs(np.arctan2(P[:n, 0] - OX, OY - P[:n, 1])); i = np.where((d < (LJ + r if n <= 1100 else LJ * .975)) & (th < OP + .02) & on[:n])[0]; i = np.where((d < LJ * 1.25 + 3.2 * r) & (th < OP + .16) & on[:n])[0] if n <= 1100 else i; wait = n <= 2600 and len(i) < (n if n <= 1100 else .97 * n) and t < next_ + (.95 if n <= 1100 else .25)
                if N - n < LAST: wait = len(i) < N - n + 90 and t < next_ + .9             # последний укус ждёт, пока в пасть насыплется ровно столько, сколько не хватает до N       # пока шаров мало, пасть ждёт, чтобы попались все: 1, 2, 4, 8…
            else: wait = True
            if not wait:
                ph = 1; tb = t; bites.append(t); tag[:] = False; miss.append(n - len(i))
                top = N - n if N - n < LAST or n < 3000 else N - n - TAIL              # предпоследний укус оставляет последнему не меньше TAIL шаров: финал не слабеет
                if len(i) > top: i = i[np.argsort(d[i])[:top]]
                tag[i] = True; mem = {}; e_ = 0.0; tr = np.hypot(P[:n, 0] - OX, OY - P[:n, 1]); R0 = tr.copy(); tr = tr * min(1.0, LJ * .86 / tr[i].max()); quota = top - len(i)
            if ph == 1:
                k = (t - tb) / TC; a = OP * (1 - min(1, k) ** 1.8); e = min(1, k); e = e * e * (3 - 2 * e); R_, T_ = np.hypot(P[:n, 0] - OX, OY - P[:n, 1]), np.arctan2(P[:n, 0] - OX, OY - P[:n, 1])
                w = np.where(on[:n] & ~tag[:n] & (R_ < LJ - r) & (np.abs(T_) < a) & (k > (.72 if n <= 1100 else .45)))[0][:quota]; tag[w] = True; quota -= len(w); tr[w] = R0[w] = R_[w]
                if n > 1100: w = np.where(tag[:n] & on[:n] & (R_ > LJ + 3))[0]; tag[w] = False; quota += len(w)      # вытолкнуло за кончик носа — не съеден, живёт дальше
                j = np.where(tag[:n] & on[:n])[0]; ro = R_[j]; ro = ro + (tr[j] - ro) * ((e - e_) / max(1e-6, 1 - e_)) if n <= 1100 else ro; e_ = e; lim = np.maximum(a - np.arcsin(np.minimum(1, (r + 7) / ro)), 0); th = T_[j]
                if n <= 16: th = np.clip(th, -lim, lim); gone = ro * math.sin(a) < r * 1.25      # мало шаров — челюсти сгребают их и давят, когда сомкнулись
                else: th = np.where(R0[j] > LJ - 12, np.clip(th, -lim, lim), th) if n <= 1100 else th; gone = ro * np.sin(a - np.abs(th)) < -r - 4                                    # много — челюсть накрывает шар собой, и только тогда его больше нет
                if n <= 1100: P[j, 0] = OX + ro * np.sin(th); P[j, 1] = OY - ro * np.cos(th); V[j] = 0
                for i in j[gone | (k >= 1)]: on[i] = False; mem[int(i)] = 1; eats.append((t, P[i, 0], P[i, 1], len(bites)))
                if k >= 1:
                    rest = int((on[:n] & ~tag[:n]).sum()); th_, to_ = ((.24, .34) if n + len(mem) == N else (.50, .34) if n < 3000 else (.40, .34)) if rest else (TH, TO); r_goal = rad(n + len(mem))
                if k >= 1: ph = 2; m = len(mem); q = sorted(mem); r_from = r
            if ph == 2:
                a = math.radians(4.5) * math.sin(math.pi * min(1, (t - tb - TC) / th_)) ** 2; r = r_from + (r_goal - r_from) * min(1, (t - tb - TC) / th_)
                if t - tb >= TC + th_: ph = 3; r = r_goal
            if ph == 3:
                k = min(1, (t - tb - TC - th_) / to_); a = OP * (.5 - .5 * math.cos(math.pi * k ** .75)); w = min(1.0, m / 40)
                if q:                                                          # как у крокодила: все разом, ровным круглым облаком посреди пасти, и плавно разлетаются
                    M = 2 * len(q); sp = max(r * np.interp(M, [2, 60, 1500, 3000, 4200], [2.2, 1.55, 1.30, 1.22, .92]), 1.0); kk = np.arange(M) + .5; d = sp * np.sqrt(kk); an = kk * 2.399963 + rg.uniform(0, 6.28); ex, ey = np.interp(M, [60, 600], [1.22, 1.03]) * d * np.cos(an), np.interp(M, [60, 600], [.86, 1.0]) * d * np.sin(an); 
                    if M <= 8: d = np.full(M, r * max(2.3, 1.35 / math.sin(math.pi / M))); an = np.arange(M) * 2 * math.pi / M + (.22 if M == 2 else math.pi / M + .12); ex, ey = 1.2 * d * np.cos(an), .9 * d * np.sin(an)
                    cy = OY - HR - 40 - max(120, min(ey.max() + 20, 330)); rmax = max(d.max(), 40); o_ = rg.permutation(M); own = np.r_[q, np.arange(n, n + len(q))]; n += len(q); q = []; fresh[:] = False; fresh[own] = True; tag[own] = False
                    for a_, j in zip(o_, own):
                        px, py = OX + ex[a_], cy + ey[a_]; dc = math.hypot(px - CX, py - CY); lim = R - r - 4
                        if dc > lim: px, py = CX + (px - CX) / dc * lim, CY + (py - CY) / dc * lim
                        nz = np.interp(M, [60, 1000], [14, 3]); w_ = np.interp(M, [2, 8, 200, 3000], [260, 400, 480, 260]); q0[j] = (px, py); v0[j] = (ex[a_] / rmax * w_ + rg.normal(0, nz), -np.interp(M, [2, 200, 3000], [430, 350, 270]) + ey[a_] / rmax * w_ * np.interp(M, [60, 600], [.6, .95]) + rg.normal(0, nz)); on[j] = True; st[j] = 8; kin[j] = True; tk = t; births.append((t, px, py, len(bites), j))
                if k >= 1 and not q:
                    ph = 0; next_ = t + DL if 3000 < n < N - LAST else max(t + .05, tb + gap(len(bites)) + (.42 if rest else 0))        # 3 800: кусает на лету, лишние ссыпаются мимо
                    if n == N: done = t
            Rr = np.full(N, r)
            late = done and t > done
            if kin.any():                                                      # вылет: из глотки наружу, не шире раствора челюстей
                j = np.where(kin)[0]; age = t - tk + h; v0[j, 1] += G * (1.0 if n < 1200 else 1.7) * h; q0[j] += v0[j] * h; w = q0[j] - (CX, CY); d = np.hypot(*w.T); q0[j] = (CX, CY) + w * np.minimum(1, (R - r - 3) / np.maximum(d, 1e-6))[:, None]
                k = min(1, age / .24); k = 1 - (1 - k) ** 2; m0 = np.array([OX, OY - 200.0]); w = m0 + (q0[j] - m0) * (.08 + .92 * k); ro = np.hypot(w[:, 0] - OX, OY - w[:, 1]); th = np.arctan2(w[:, 0] - OX, OY - w[:, 1])
                g = min(1.0, max(a - r / 150, .02) / max(np.percentile(np.abs(th), 97), .05)); e = min(1, max(0, (age - .10) / .18)); e = e * e * (3 - 2 * e); th *= g + (1 - g) * e; P[j, 0] = OX + ro * np.sin(th); P[j, 1] = OY - ro * np.cos(th); Rr[j] = r * (.45 + .55 * k)
                if age >= .28: V[j] = v0[j]; kin[j] = False; Rr[j] = r
            g_ = 1.0 if n < 1200 else .6 if late or (kin.any() and n == N) else 1.7
            act = on & ~tag if ph == 1 and n <= 1100 else on
            nh = step(P, V, Rr, act, st, tag, n, r, a, (a - a_) / h, h, t, .60 if n < 60 else .35 if n < 600 else .15, (.975 if late else .9985) if n > 600 else .9995, hits, nh, ones * g_, BK, fresh if ph in (0, 3) else none, LJ if n < 3000 else LJ * GP, kin, (16 if kin.any() else 10) if n == N else 4); a_ = a
        F.append((P[:n].astype(np.float32).copy(), on[:n].copy(), r, ph)); cnt.append(int(n)); angs.append(math.degrees(a))
        if done and t > done + 1.5 and fi + 1 >= LEN: break                    # длина сцены прежняя: время глав в описании не сдвигается
    m = [len(f[0]) for f in F]; np.savez(out, P=np.concatenate([f[0] for f in F]), on=np.concatenate([f[1] for f in F]), m=m, r=[f[2] for f in F], ph=[f[3] for f in F], cnt=cnt, ang=angs, hue=hue, hits=hits[:nh], eats=np.array(eats), births=np.array(births), bites=bites, done=done)
    print("зерно", seed, "готово", round(done, 2), "кадров", len(F), "укусов", len(bites), np.round(bites, 2), "мимо", miss, [cnt[min(len(cnt) - 1, int((b + .55) * FPS))] for b in bites], "готово", round(done, 2), "ударов", nh)


class Scene:
    def __init__(s):
        z = np.load(SIM); s.z = {k: z[k] for k in z.files}; s.bk = s.z['births']; s.off = np.r_[0, np.cumsum(s.z["m"])]; s.n = len(s.z["m"])
        s.hud = B.Hud("01", [[("EVERY BALL THE", B.WHITE)], [("SHARK EATS", SD.RIM)], [("COMES OUT AS", B.WHITE), ("2", B.RED)]], size=86); s.bg = s.hud.bg.copy(); B.ring(s.bg)
        c = np.array(s.z["cnt"], float); g = np.clip((np.log2(c) - 9.2) / 2.2, 0, 1); k = np.exp(-np.arange(40) / 9); s.mix = np.convolve(g, k / k.sum())[: s.n]
        c = s.z["cnt"]; v = c.copy()
        s.show = v; last, lc = v[0], -9
        for i in range(1, s.n):                                                 # цифры: до 64 — сразу итог укуса, дальше — раз в 4 кадра, без мельтешения
            if c[i] != last and i - lc >= 4: last, lc = c[i], i
            v[i] = last
        c = v.astype(float); hop = np.r_[0, np.diff(c) > 0]; b = 0; s.bump = [];
        for v in hop: b = min(1, b + .5) if v else b * .82; s.bump.append(b)
        lk = []
        for i in range(s.n):                                                    # глаза следят за добычей
            p, on = s.balls(i)[:2]; q = p[on].mean(0) if on.any() else np.array([OX, OY - 300]); v = q - (OX, OY - 60); lk.append(v / max(120, np.hypot(*v)))
        lk = np.array(lk); s.look = np.stack([np.convolve(np.pad(lk[:, j], 5, "edge"), np.ones(11) / 11, "valid") for j in (0, 1)], 1)

    def last_birth(s, t):                                                      # t — конец кадра: шар родился внутри кадра — он уже летит из пасти, а не вспыхивает облаком
        o = np.full(N, -np.inf); b = s.bk[(s.bk[:, 0] <= t + 1e-6) & (s.bk[:, 0] > t - .4)]; o[b[:, 4].astype(int)] = b[:, 0]; return o

    def balls(s, i): a, b = s.off[i], s.off[i + 1]; return s.z["P"][a:b], s.z["on"][a:b], float(s.z["r"][i])

    def colors(s, i, p, hue):
        y = np.interp(p[:, 1], [CY - R, CY - R + 60, CY - R + 170, CY - 160, CY + 20, CY + 160, CY + 260, CY + 370], [.0, .055, .145, .34, .50, .63, .77, .86]); d = (y - hue + .5) % 1 - .5; return B.hue_rgb((hue + d * s.mix[i]) % 1)

    def pos(s, i):
        """Где шары нарисованы: номера, точки, размер. Новые, пока вылетают, растут."""
        p, on, r = s.balls(i); j = np.where(on)[0]; q = p[j].astype(float); te = (i + 1) / FPS; age = te - s.last_birth(te)[j]; new = np.isfinite(age) & (age < .30); w = np.ones(len(j))
        if new.any(): k = np.clip(age[new] / .24, 0, 1); w[new] = .45 + .55 * (1 - (1 - k) ** 2)
        return j, q, r * w

    def frame(s, i):
        f = s.bg.copy(); j, q, rr = s.pos(i); ang = float(s.z["ang"][i]); lay = lambda box, fn: (lambda im: (fn(im, (OX - box[0], OY - box[1])), B.over(f, B.premul(im.reduce(2), (box[2] - box[0], box[3] - box[1])), box[0], box[1])))(Image.new("RGBA", ((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), (0, 0, 0, 0)))          # вчетверо крупнее: края не дрожат при повороте
        if ang > 6: lay((int(OX - 330), int(OY - 330), int(OX + 330), int(OY + 10)), lambda im, o: SD.throat(im, 4, o, ang, Z, clear=True))          # красная глотка — под шарами
        B.splat(f, q[:, 0], q[:, 1], rr, s.colors(i, q, s.z["hue"][j])); t = i / FPS; done = float(s.z["done"]); full = 0 < done < t + .02
        lay((int(OX - 520), int(OY - LJ - 30), int(OX + 520), H), lambda im, o: SD.draw(im, 4, o, ang, tuple(s.look[i]), 1 if full else 0, Z, SKIN))
        s.hud.count(f, int(s.show[i]), s.bump[i]); return f


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); t0 = time.time(); c = sys.argv[1]
    if c == "sim": sim(*([int(sys.argv[2]), OUT / f"seed{sys.argv[2]}.npz"] if len(sys.argv) > 2 else []))
    if c == "sheet":
        S = Scene(); ts = [float(v) for v in sys.argv[2:]] or list(np.linspace(0, S.n / FPS - .02, 20)); w, h = 1200 // 4, 169; im = Image.new("RGB", (1200, h * math.ceil(len(ts) / 4)))
        for a, t in enumerate(ts): im.paste(Image.fromarray(np.clip(S.frame(min(S.n - 1, int(t * FPS))), 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), (a % 4 * w, a // 4 * h))
        im.save(OUT / "s01_sheet.jpg", quality=78)
    if c == "check":                                                          # ни один шар не прыгает, не вспыхивает и не пропадает на открытом месте
        S = Scene(); old = None; jump = lost = born = 0; bad = []
        for i in range(S.n):
            j, q, _ = S.pos(i); X = np.full((N, 2), np.nan); X[j] = q
            if old is not None:
                d = np.hypot(*(X - old).T); a = math.radians(S.z["ang"][i]); u = np.hypot(old[:, 0] - OX, OY - old[:, 1]); v = -np.abs(old[:, 0] - OX) * math.cos(a) + (OY - old[:, 1]) * math.sin(a); r = float(S.z["r"][i]); ok = ~np.isnan(old[:, 0]); no = np.isnan(X[:, 0])
                J = int((d > 95).sum()); L = int((ok & no & ((v > 26 + r) | (u > LJ + 8))).sum()); Bn = int((~ok & ~no & (np.hypot(X[:, 0] - OX, X[:, 1] - OY) > LJ * .8)).sum()); jump += J; lost += L; born += Bn
                if J + L + Bn: bad.append((round(i / FPS, 2), J, L, Bn, round(float(np.nanmax(d)))))
            old = X
        print("прыжков", jump, "| пропало на открытом месте", lost, "| возникло вне пасти", born, bad[:40])
    if c == "render": S = Scene(); B.render(S, OUT / "s01_master.mp4", S.n)
    print(c, round(time.time() - t0, 1), "с")
