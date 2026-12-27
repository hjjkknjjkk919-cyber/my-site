"""s2d06, сцена 1 (как на обложке): дракон ползёт по кругу и глотает всё, что лежит на пути. Съел один шарик — из хвоста вылетели три. От еды он растёт,
и в конце догоняет собственный хвост.   python3 s6_dragon.py sim | sheet [сек…] | ref <раскадровка «Змеи»> | check | render"""
import math
import numpy as np
from numba import njit
import dragon_art as DA
import dragon_hd as HD
import real
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, OUT, RED, WHITE, near, Fast, Rec, main, circle, ease

SPEC = dict(tag="s6_dragon", ref="«Змея», сцена 1 (tooba, 9rIpGvxLe84), 0:00–0:24")
N = 3767; C = (1235.0, 540.0); RI = 492.0; R1 = 44.0; G = 2400.0; SUB = 10; NB = 170; BIN = 20.0; U = 2500.0; LOW = .45     # NB, BIN — где по телу едут проглоченные; U — как быстро
TAU = 2 * math.pi


@njit(cache=True)
def walls(P, R, on, n, cx, cy, RI, phi, Hp, L, lead, Hm, K, Nn, Sv, F, v, eat, ne, free, h, mxp):
    """Круг и спина дракона держат шары; что попало в пасть — съедено. Hp — высота спины через каждые 4 точки от шеи к хвосту, v — скорость дракона."""
    full = 2 * math.pi * RI
    for i in range(n):
        if not on[i]: continue
        dx, dy = P[i, 0] - cx, P[i, 1] - cy; q = math.hypot(dx, dy)
        if q < 60: continue
        r = R[i]; g = RI - q; need = r; s = up = 0.0; ux, uy = -dx / q, -dy / q; d = ((math.atan2(dy, dx) - phi) % (2 * math.pi)) * RI; kind = 1
        if d > full - lead: d -= full
        if d >= 0:
            if d < L: k = int(d / 4); a, b = Hp[k], Hp[min(k + 1, len(Hp) - 1)]; need = r + a + (b - a) * (d / 4 - k); s = (b - a) / 4; kind = 2; up = v * max(0.0, s); s = min(s, 0.0)                # бугор под кучей приподнимает её, а вперёд не гонит: соседи не пускают
        elif free:
            if g < Hm:
                if d > -lead * .52: on[i] = False; eat[ne] = i; ne += 1; continue
            else: need = r + Hm; kind = 2
        else: k = 1 + d / lead; need = r + Hp[0] * k * k * (3 - 2 * k); up = v * Hp[0] * 6 * k * (1 - k) / lead; kind = 2     # сытый дракон рот закрыл: морда приподнимает шары, вперёд не толкает — соседи не пускают
        if g < need:
            z = math.sqrt(1 + s * s); m = min(mxp, (need - g) / z); nx, ny = (ux + s * dy / q) / z, (uy - s * dx / q) / z; P[i, 0] += nx * m; P[i, 1] += ny * m; F[i] += m / h; K[i] = kind; Nn[i, 0], Nn[i, 1] = nx, ny
            if kind == 2: Sv[i, 0], Sv[i, 1] = (v * dy / q, -v * dx / q) if up == 0 else (ux * up, uy * up)
    return ne


@njit(cache=True)
def step(P, V, R, on, st, n, h, G, its, e, mu, cx, cy, RI, phi, Hp, L, lead, Hm, v, eat, free, hits, nh, t, ring):
    """Один подшаг честной физики (real.py)."""
    U, Q, K, N, S, F = np.zeros((n, 2)), np.zeros((n, 2)), np.zeros(n, np.int64), np.zeros((n, 2)), np.zeros((n, 2)), np.zeros(n); ne = 0; real.fall(P, V, U, Q, on, n, G, h); I, J, rm = near(P, R, on, n, .06); X = np.zeros(len(I))
    for _ in range(its):
        real.part(P, R, I, J, X, .9, .35 * rm)
        if ring: ne = walls(P, R, on, n, cx, cy, RI, phi, Hp, L, lead, Hm, K, N, S, F, v, eat, ne, free, h, 7.0)
    real.tempo(P, V, Q, on, n, h, 3200.0); nh = real.knock(P, V, U, R, I, J, X, e, 26.0, .05, hits, nh, t, 150.0); nh = real.bounce(P, V, U, on, st, n, N, S, K, F, e, 26.0, mu, hits, nh, t, 90.0); return ne, nh


def size(g): return .487 + .17 * g, 26.0 + 9.0 * g                                  # голова и полуширина тела. 27.12: «сделай первую сцену как в змейке» — голова 1/7…1/6 круга, как у змеи tooba; от еды дракон растёт


def sim(seed=8, v0=1700.0, v1=1400.0, start=212.0, mouth=84.0, r1=6.55, jet=1.0, save=1, last=1.9, pull=.42, at=122.0):
    """v0, v1 — с какой скоростью бежит сам (пустой и сытый); вниз по кругу его разгоняет вес, вверх — тормозит, проглоченная куча тоже тормозит."""
    rg = np.random.default_rng(int(seed)); pw = math.log(R1 / r1) / math.log(N); rad = lambda c: R1 * c ** -pw; MU = np.array([0, .10, 0.0])
    P, V = np.zeros((N, 2)), np.zeros((N, 2)); R, tb = np.zeros(N), np.full(N, -9.0); on = np.zeros(N, np.bool_); st = np.zeros(N, np.int64); hue = B.HUES[rg.integers(0, len(B.HUES), N)] + rg.normal(0, .008, N); hue[0] = .055; hits = np.zeros((2500000, 6)); nh = 0; eat = np.zeros(N, np.int64)
    on[0] = True; P[0] = (C[0] + 14, C[1] + 140); V[0] = (0, 0); n = 1; cnt = 1; eaten = 0; Q = []; rec = Rec(); bul = []; eats, births = [], []; phi = math.radians(start); cs = 1.0; Ls = 1.0; done = bite = rel = 0.0; gone = drop = 0.0; walk = 0.0; g = 0.0; h = 1 / FPS / SUB; Lf = 0.0; jaw = .6; quota = (N - 1) // 2; hunger = 0.0; v = v0
    for fi in range(int(30 * FPS)):
        t = fi / FPS; cs += (cnt - cs) * min(1, 9 / FPS); g += (math.log(max(1, cnt)) / math.log(N) - g) * min(1, 5 / FPS); zz, W_ = size(g); z = 2.05 * zz * 1.06; lead = DA.LH * z * .92
        full = TAU * RI; Lmax = full - lead * .56; Lg = 900 + (Lmax - 190 - 900) * g ** 1.5; L = Lg; vm = v0 + (v1 - v0) * g ** 2                              # чем больше съел, тем тяжелее бежит
        if done:                                                                # последний круг: хвост всё ближе, укус — внизу, где морда видна лучше всего (считаем по пройденному углу, а не по часам)
            if not Lf: Lf = (phi - math.radians(at)) % TAU; Lf += TAU if Lf < last else 0; ph0, L0 = phi, Lg
            u = (ph0 - phi) / Lf; L = L0 + (Lmax - L0) * ease(u)
        L = max(L, Ls) if fi else L; Ls = L
        if done and not bite and u >= 1 - .5 * v / RI / FPS / Lf: bite = t; vb = v
        if bite and not rel and t > bite + .80: rel = t; V[:n] += rg.normal(0, 60, (n, 2)); d = P[:n] - np.array(C); V[:n] += d / RI * 330
        if rel: gone = 1500 * (t - rel) + 5200 * (t - rel) ** 2; drop = G * (t - rel) ** 2 / 2                        # круга больше нет: дракон падает вместе с шарами и на лету удирает
        lf = 60 * float(ease((430 - (full - lead - L)) / 380) * ease((t - done) / .5)) if done else 0.0; D = DA.Dragon(C, RI, math.degrees(phi), L, W_, z, lift=lf); H0 = np.histogram([U * (t - a) for a, b, i in Q], bins=NB, range=(0, NB * BIN))[0] * math.pi * rad(cs) ** 2
        k = np.exp(-.5 * (np.arange(-4, 5) / 1.7) ** 2); b = np.convolve(H0, k / k.sum(), "same"); b = 34 * (1 - np.exp(-b / 900)); D.bul = lambda d, b=b: np.interp(np.asarray(d, float), (np.arange(NB) + .5) * BIN, b) * np.clip((L - np.asarray(d, float)) / 120, 0, 1); bul.append(b.astype(np.float32)); X = np.arange(0, L + 8, 4.0); Hp = np.maximum(D.top(X), 0); Hm = (84 + (mouth - 84) * min(1, g * 1.3)) * z
        for sb in range(SUB):
            ts = t + sb * h; A, E = phi - lead / RI, phi + L / RI; v += (-pull * G * (math.sin(E) - math.sin(A)) / (E - A) + (vm - v) / .75) * h      # вес тянет всё тело вдоль круга, лапы возвращают к своей скорости
            if bite: v = vb * max(0, 1 - (ts - bite) / .26)                      # поймал хвост: тяжёлый, встаёт не сразу
            walk += v * h / 46; phi -= v / RI * h
            while Q and Q[0][1] <= ts and not rel:                              # из хвоста: один превратился в три, вылетают назад и вверх фонтаном
                a, _, i = Q.pop(0); m = min(2, N - cnt); ids = [i] + list(range(n, n + m)); n += m; cnt += m; p = D.M(L - 6, 4); p = np.array(C) + (np.array([math.cos(phi + (L - 6) / RI), math.sin(phi + (L - 6) / RI)])) * (RI - 4); th = math.atan2(p[1] - C[1], p[0] - C[0]); T, I_ = np.array([-math.sin(th), math.cos(th)]), -np.array([math.cos(th), math.sin(th)])
                for q, j in enumerate(ids): u = rg.uniform(0, 1) if cnt > 30 else (q + .5) / 3; al = math.radians((18 + 62 * u) * (1 - LOW * float(ease((cnt / N - .3275) / .273)))); sp = jet * (560 + 160 * g + rg.uniform(-140, 260 + 420 * g)); P[j] = p + T * rg.uniform(0, 16) + I_ * (rad(cs) * .5 + rg.uniform(2, 14)); V[j] = (T * math.cos(al) + I_ * math.sin(al)) * sp; on[j] = True; tb[j] = ts; st[j] = 8
                births.append((ts, *p, i, len(ids)))
            R[:n] = rad(cs) * (1 - .66 * (1 - np.clip((ts - tb[:n]) / .24, 0, 1)) ** 2)
            ne, nh = step(P, V, R, on, st, n, h, G, 3 if n < 600 else 2, .52, MU, *C, RI, phi, Hp, L, lead, Hm, v, eat, eaten < quota and not bite, hits, nh, ts, not rel)
            for i in eat[:ne]:
                if eaten >= quota: on[i] = True; continue
                eaten += 1; Q.append((ts, ts + (L - 10) / U, int(i))); eats.append((ts, P[i, 0], P[i, 1], i)); hunger = ts; v -= v * min(.12, .55 * R[i] ** 2 * math.pi / (2 * W_ * L))                    # каждый шарик надо разогнать с места: полная пасть тормозит
        if cnt >= N and not done and not Q: done = t; print("все", N, "на", round(t, 2), "с")
        ah = 0.0                                                                # пасть: открыта, пока впереди еда; в толпе чавкает
        if n: dd = (np.arctan2(P[:n, 1] - C[1], P[:n, 0] - C[0]) - phi) % TAU * RI - full; hh = RI - np.hypot(*(P[:n] - np.array(C)).T); near_ = on[:n] & (dd > -lead - (260 if n > 12 else 420)) & (dd < -lead * .5) & (hh < Hm * (1 if n > 12 else 2.4)); ah = float(near_.any())
        chew = .5 + .5 * math.sin(2 * math.pi * 6.2 * t); tj = (.45 + .55 * chew if t - hunger < .12 and cnt > 40 else 1.0) if ah else .22; tj = 1.0 if done and not bite else .30 if bite else tj; jaw += (tj - jaw) * .34
        rec.shot(P[:n], R[:n], on[:n], cnt=cnt, phi=math.degrees(phi), L=L, W=W_, z=z, j=jaw, gone=gone, drop=drop, walk=walk, g=g, lift=lf)
        if fi % 30 == 0: print(f"{t:5.1f} с  шаров {cnt:5d}  съел {eaten:5d}  внутри {len(Q):4d}  длина {L / full * 360:4.0f}°  r {rad(cs):.1f}  дракон {v:5.0f} px/с", flush=True)
        if rel and (t > rel + 1.75 or not (on[:n] & (P[:n, 1] < 1100)).any()): break
    print(f"съедено первое на {eats[0][0]:.2f} с, все вышли {done:.2f}, укус {bite:.2f}, рывок {rel:.2f}, конец {t:.2f}, ударов {nh}")
    if not save: return
    rec.save(1, hue=hue, hits=hits[:nh], births=np.array(births), eats=np.array(eats), bulge=np.array(bul), done=done, bite=bite, rel=rel); real.honest(OUT / "s01.npz", G)


@njit(cache=True)
def dots(f, X, Y, R, C):
    """Крошки: плоские точки без блика, чтобы не путались с шариками."""
    for i in range(len(X)):
        x0, y0, r = X[i], Y[i], R[i]
        for y in range(max(0, int(y0 - r - 1)), min(f.shape[0], int(y0 + r + 2))):
            for x in range(max(0, int(x0 - r - 1)), min(f.shape[1], int(x0 + r + 2))):
                a = min(1.0, r - math.hypot(x + .5 - x0, y + .5 - y0) + .5)
                if a > 0: f[y, x, 0] += (C[i, 0] - f[y, x, 0]) * a; f[y, x, 1] += (C[i, 1] - f[y, x, 1]) * a; f[y, x, 2] += (C[i, 2] - f[y, x, 2]) * a


class Scene(Fast):
    NO = 1; PAL = "ruby"; ROWS = [[("IT EATS", WHITE), ("1,", RED)], [("3", RED), ("COME OUT.", WHITE)], [("WILL IT BITE", WHITE)], [("ITS OWN", WHITE), ("TAIL?", RED)]]; SIZE = 86

    def setup(s):
        z = s.z; s.bite, s.rel = float(z["bite"]), float(z["rel"]); T = np.arange(s.n) / FPS; lg = np.log(z["cnt"]) / math.log(N); k = np.exp(-np.arange(40) / 9); s.mix = np.convolve(np.clip((np.log2(z["cnt"]) - 8.6) / 2.4, 0, 1), k / k.sum())[: s.n]
        sh = np.clip((T - s.bite) / .07, 0, 1) if s.bite else 0 * T; s.lid = np.interp(lg, [0, .5, .85, 1], [.40, .36, .26, .18]) * (1 - sh); s.big = np.interp(lg, [.6, 1], [0, .25]) * (1 - sh) + sh; s.pup = 1 - sh; w = z["walk"]; s.v = np.gradient(w) * 46 * FPS; e = z["eats"]; s.et, s.ei = e[:, 0], e[:, 3].astype(int); bl = np.exp(-((T[:, None] - np.array([2.62, 5.35, 8.9, 12.6])) / .055) ** 2).sum(1); s.lid = np.maximum(s.lid, bl * (1 - sh))                    # моргает четыре раза за сцену

    def colors(s, i, p, j): h = s.z["hue"][j]; y = np.interp(p[:, 1], C[1] + np.array([-400, -350, -250, -105, 30, 160, 260, 360]), [.0, .055, .145, .34, .50, .63, .77, .86]) if s.rel == 0 or i / FPS < s.rel else s.freeze(i, j); d = (y - h + .5) % 1 - .5; return B.hue_rgb((h + d * s.mix[i]) % 1)
    def freeze(s, i, j):
        if not hasattr(s, "y0"): k = int(s.rel * FPS) - 1; p, _, a = s.at(k); s.y0 = np.zeros(N); s.y0[a] = np.interp(p[:, 1], C[1] + np.array([-400, -350, -250, -105, 30, 160, 260, 360]), [.0, .055, .145, .34, .50, .63, .77, .86])
        return s.y0[j]

    def dragon(s, i, look=None):
        z = s.z; b = z["bulge"][i]; L = float(z["L"][i]); t = i / FPS; f = lambda d: np.interp(np.asarray(d, float), (np.arange(NB) + .5) * BIN, b) * np.clip((L - np.asarray(d, float)) / 120, 0, 1); sk = 5 * math.sin(2 * math.pi * 11 * t) * np.exp(-3 * (t - s.bite)) if s.bite and t > s.bite and not (s.rel and t > s.rel) else 0
        d = U * (t - s.et); return HD.Dragon((C[0], C[1] + float(z["drop"][i])), RI, float(z["phi"][i]) + sk * .12, L, float(z["W"][i]), float(z["z"][i]), float(z["j"][i]), float(s.lid[i]), float(s.pup[i]), look or ((.9, .1) if s.lid[i] > .05 else (0, 0)), float(s.big[i]), f, float(z["walk"][i]), float(z["gone"][i]), float(z["lift"][i]), pal=s.PAL, t=t, v=float(s.v[i]), hot=.9 * float(((d > -40) & (d < 260)).any()))

    def inside(s, i, D, r):
        """Проглоченные шары едут в янтарном животе к хвосту — ровно те, что съедены, и ровно столько же времени."""
        d = U * (i / FPS - s.et); k = np.nonzero((d > 0) & (d < D.L - 10))[0]; a = np.zeros((1080, 1920, 4), np.float32)
        if len(k): d = d[k]; T, B_ = D.top(d), D.low(d); r = float(r.max()) if len(r) else R1; h = B_ + r + np.modf(k * .6180339)[0] * np.maximum(0, .60 * (T - B_) - 2 * r); X = D.M(d, h); HD.balls4(a, X[:, 0], X[:, 1], np.full(len(k), r * .96), (s.colors(i, X, s.ei[k]) / 255).astype(np.float32))
        return a

    def crumbs(s, f, t):
        """Щёлкнул зубами — из пасти летят крошки цвета шарика и падают (как у змеи). В толпе — от каждого десятого, чтобы не рябило."""
        if not hasattr(s, "cr"):
            rg = np.random.default_rng(5); T, X, V, R, L, K = [], [], [], [], [], []; last = -9.0
            for q, x, y, j in s.z["eats"]:
                if q - last < .035: continue
                last = q; m = 7; u = np.array(C) - (x, y); u /= np.hypot(*u); a = math.atan2(u[1], u[0]) + rg.normal(0, .75, m); w = rg.uniform(160, 620, m); T += [q + .02] * m; X += [(x, y)] * m; V += list(np.stack([np.cos(a), np.sin(a)], 1) * w[:, None]); R += list(rg.uniform(2.2, 4.6, m)); L += list(rg.uniform(.30, .62, m)); c = B.hue_rgb([s.z["hue"][int(j)]])[0]; K += [c * .8 + 51 if k % 3 else np.array([255, 214, 110.0]) for k in range(m)]
            s.cr = [np.array(q, float) for q in (T, X, V, R, L, K)]
        T, X, V, R, L, K = s.cr; d = t - T; k = (d > 0) & (d < L)
        if k.any(): d = d[k]; p = X[k] + V[k] * d[:, None]; p[:, 1] += G * d * d / 2; dots(f, p[:, 0], p[:, 1], R[k] * (1 - (d / L[k]) ** 2) + .4, K[k])

    def panel(s, f, i, t): return super().panel(f, i, t + 1)                          # надпись и счётчик стоят с первого кадра: он же — картинка в ленте

    def draw(s, f, i, t):
        p, r, j = s.at(i)
        if not s.rel or t < s.rel: circle(f, *C, RI, 8.0, np.array(WHITE, float), 1.0)
        else: broken(f, t - s.rel, seed=3, r=RI, g=G)
        B.splat(f, p[:, 0], p[:, 1], r, s.colors(i, p, j)); D = s.dragon(i); D.paint(f, s.inside(i, D, r), (690, 0, 1920, 1080) if s.rel and t > s.rel else None); s.crumbs(f, t)


PAIRS = [(0, .02), (5, 2.35), (10, 7.05), (15, 13.2), (20, 17.4), (20, 19.9)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 489.0)
