"""s2d07 №3 «50 штатов»: карта США разлетается, больший штат съедает меньшего и растёт ровно на его площадь, пока не останется один. Откуда: Flag Atlas JL_fpul40XI, «195 countries, 1 winner», 7:03–7:28.
Из примера: правило «больше съедает меньшего», живой счёт, один победитель. Своё: штаты в настоящих размерах (кв. мили), карта рассыпается с первого кадра, большие гонятся, маленькие убегают, таблица первых трёх. Контуры — us-atlas (Бюро переписи США, общественное достояние).
python3 s7_states.py search [от до] | sim [зерно] | sheet [сек…] | ref | check | render"""
import json, math, sys, time
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, HERE, RED, WHITE, YELLOW, GREY, DIM, Fast, Rec, main, circle, shape, line, say, rings, burst, hue_rgb, io, back, over, text

SPEC = dict(tag="s7_states", ref="Flag Atlas JL_fpul40XI, 195 стран, больший ест меньшего, 7:03–7:28")
AREA = dict(AK=665384, TX=268596, CA=163695, MT=147040, NM=121590, AZ=113990, NV=110572, CO=104094, OR=98379, WY=97813, MI=96714, MN=86936, UT=84897, ID=83569, KS=82278, NE=77348, SD=77116, WA=71298, ND=70698, OK=69899, MO=69707, FL=65758, WI=65496, GA=59425, IL=57914, IA=56273, NY=54555, NC=53819, AR=53179, AL=52420, LA=52378, MS=48432, PA=46054, OH=44826, VA=42775, TN=42144, KY=40408, IN=36420, ME=35380, SC=32020, WV=24230, MD=12406, HI=10932, MA=10554, VT=9616, NH=9349, NJ=8723, CT=5543, DE=2489, RI=1545)
NAME = dict(AK="Alaska", TX="Texas", CA="California", MT="Montana", NM="New Mexico", AZ="Arizona", NV="Nevada", CO="Colorado", OR="Oregon", WY="Wyoming", MI="Michigan", MN="Minnesota", UT="Utah", ID="Idaho", KS="Kansas", NE="Nebraska", SD="South Dakota", WA="Washington", ND="North Dakota", OK="Oklahoma", MO="Missouri", FL="Florida", WI="Wisconsin", GA="Georgia", IL="Illinois", IA="Iowa", NY="New York", NC="North Carolina", AR="Arkansas", AL="Alabama", LA="Louisiana", MS="Mississippi", PA="Pennsylvania", OH="Ohio", VA="Virginia", TN="Tennessee", KY="Kentucky", IN="Indiana", ME="Maine", SC="South Carolina", WV="West Virginia", MD="Maryland", HI="Hawaii", MA="Massachusetts", VT="Vermont", NH="New Hampshire", NJ="New Jersey", CT="Connecticut", DE="Delaware", RI="Rhode Island")
K = list(AREA); NS = len(K); A0 = np.array([AREA[k] for k in K], float); C0 = np.array([1235.0, 540.0]); RI_ = 490.0; PX = (.009, .070); MAP = .98; T0 = .50; CD = 1.2                     # PX — точек² на кв. милю в начале и в конце (все растут одинаково, чтобы круг не пустел); MAP — масштаб карты в первом кадре; T0 — через сколько после вылета из карты штат может есть; CD — сколько жуёт (в это время все от него отскакивают)


def area(q): x, y = q[:, 0], q[:, 1]; return .5 * float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())


def thin(q, n):
    """Контур из n точек через равные доли длины: хватает и для столкновений, и для рисунка."""
    q = np.vstack([q, q[:1]]) if np.hypot(*(q[0] - q[-1])) > 1e-6 else q; L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.linspace(0, L[-1], n + 1)[:-1]; return np.stack([np.interp(t, L, q[:, c]) for c in (0, 1)], 1)


def shapes():
    """Для каждого штата: контуры площади 1 вокруг центра масс, центр на карте, масштаб карты."""
    J = json.load(open(HERE / "models" / "us_states.json")); O = []
    for k in K:
        P = [np.array(v, float) for v in J[NAME[k]]]; P = sorted(P, key=lambda v: -abs(area(v)))[:5]; S = sum(abs(area(v)) for v in P); c = sum(abs(area(v)) * v.mean(0) for v in P) / S; z = math.sqrt(S); L = sum(np.hypot(*np.diff(v, axis=0).T).sum() for v in P); O.append(([(thin(v, max(10, int(150 * np.hypot(*np.diff(v, axis=0).T).sum() / L))) - c) / z for v in P], c, z))
    return O


SH = shapes(); CEN = np.array([o[1] for o in SH]); lo = np.array([-10.0, 20.0]); MID_ = np.array([487.0, 300.0]); ZM = np.array([o[2] for o in SH])
VX = np.zeros((NS, 170, 2)); NV_ = np.array([sum(len(v) for v in o[0]) for o in SH]); ENDS = [np.cumsum([len(v) for v in o[0]]) for o in SH]
for i, o in enumerate(SH): VX[i, :NV_[i]] = np.vstack(o[0])
RB_ = np.array([np.hypot(*VX[i, :NV_[i]].T).max() for i in range(NS)])


@njit(cache=True)
def inside(x, y, P, a, b):
    c = False; j = b - 1
    for i in range(a, b):
        if (P[i, 1] > y) != (P[j, 1] > y) and x < (P[j, 0] - P[i, 0]) * (y - P[i, 1]) / (P[j, 1] - P[i, 1]) + P[i, 0]: c = not c
        j = i
    return c


@njit(cache=True)
def run(X, V, TH, OM, A, on, VX, NV, RB, E0, n, h, p0, p1, zm, tr, cd, t0, cap, eat, out, hunt, flee, vmax, g0, g1, h0, h1, ri):
    """Полёт, погоня, стенка, укусы. eat: время, кто, кого, точка касания. out — запись по кадрам (через каждые 2 шага)."""
    m = len(X); ne = 0; S = zm.copy(); G = np.empty((m, VX.shape[1], 2)); full = np.full(m, -9.0)
    for s in range(n):
        t = s * h
        if s % 2 == 0:
            for i in range(m): out[s // 2, i, 0], out[s // 2, i, 1], out[s // 2, i, 2], out[s // 2, i, 3], out[s // 2, i, 4], out[s // 2, i, 5] = X[i, 0], X[i, 1], TH[i], A[i], on[i], S[i]
        px = p0 + (p1 - p0) * min(1.0, max(0.0, (t - g0) / (g1 - g0))); hungry = min(1.0, max(0.0, (t - h0) / (h1 - h0))); fast = 1 + .5 * hungry
        for i in range(m):
            if not on[i] or t < tr[i]: continue
            ax = ay = 0.0; b1 = b2 = 1e9; j1 = j2 = -1
            for j in range(m):
                if j == i or not on[j] or t < tr[j] + t0: continue
                d = math.hypot(X[j, 0] - X[i, 0], X[j, 1] - X[i, 1]) - .5 * (S[i] + S[j])
                if A[j] < A[i]:
                    if d < b1: b1 = d; j1 = j
                elif d < b2: b2 = d; j2 = j
            if t > tr[i] + t0:
                if j1 >= 0: d = math.hypot(X[j1, 0] - X[i, 0], X[j1, 1] - X[i, 1]) + 1e-6; ax += (X[j1, 0] - X[i, 0]) / d * hunt * hungry; ay += (X[j1, 1] - X[i, 1]) / d * hunt * hungry
                if j2 >= 0 and b2 < 150: d = math.hypot(X[j2, 0] - X[i, 0], X[j2, 1] - X[i, 1]) + 1e-6; q = flee * hungry * (1 - b2 / 150); ax -= (X[j2, 0] - X[i, 0]) / d * q; ay -= (X[j2, 1] - X[i, 1]) / d * q
            V[i, 0] += ax * h; V[i, 1] += ay * h; v = math.hypot(V[i, 0], V[i, 1]); vm = vmax * (A[i] / 60000.0) ** -.07 * fast
            if v > vm: k = 1 - min(1.0, 5 * h) * (1 - vm / v); V[i, 0] *= k; V[i, 1] *= k
            X[i, 0] += V[i, 0] * h; X[i, 1] += V[i, 1] * h; TH[i] += OM[i] * h; OM[i] *= 1 - .25 * h; c, w = math.cos(TH[i]), math.sin(TH[i]); far = 0.0; fx = fy = 0.0
            for q in range(NV[i]):
                x, y = VX[i, q, 0] * S[i], VX[i, q, 1] * S[i]; gx, gy = X[i, 0] + x * c - y * w, X[i, 1] + x * w + y * c; G[i, q, 0] = gx; G[i, q, 1] = gy; d = math.hypot(gx, gy)
                if d > far: far = d; fx = gx; fy = gy
            if far > ri:
                nx, ny = fx / far, fy / far; p = far - ri; X[i, 0] -= nx * p; X[i, 1] -= ny * p
                for q in range(NV[i]): G[i, q, 0] -= nx * p; G[i, q, 1] -= ny * p
                vn = V[i, 0] * nx + V[i, 1] * ny
                if vn > 0: V[i, 0] -= 1.75 * vn * nx; V[i, 1] -= 1.75 * vn * ny; r = (fx - X[i, 0]) * ny - (fy - X[i, 1]) * nx; OM[i] = max(-2.2, min(2.2, OM[i] - r / max(20.0, S[i]) * vn * .006))
        for i in range(m):
            if on[i] and t >= tr[i]: S[i] += (math.sqrt(A[i] * px) - S[i]) * min(1.0, (6 if t < tr[i] + 1 else 9) * h)
        for i in range(m):
            if not on[i] or t < tr[i] + t0: continue
            for j in range(i + 1, m):
                if not on[j] or not on[i] or t < tr[j] + t0: continue
                if math.hypot(X[j, 0] - X[i, 0], X[j, 1] - X[i, 1]) > RB[i] * S[i] + RB[j] * S[j]: continue
                hit = False; px_ = py_ = 0.0
                for a, b in ((i, j), (j, i)):
                    e0 = 0
                    for q in range(NV[a]):
                        x, y = G[a, q, 0], G[a, q, 1]
                        if math.hypot(x - X[b, 0], y - X[b, 1]) > RB[b] * S[b]: continue
                        s0 = 0
                        for e in range(8):
                            e1 = E0[b, e]
                            if e1 <= 0: break
                            if inside(x, y, G[b], s0, e1): hit = True; px_ = x; py_ = y; break
                            s0 = e1
                        if hit: break
                    if hit: break
                if hit:
                    a, b = (i, j) if A[i] >= A[j] else (j, i)
                    if t - full[a] < cd:                                                # рот занят: отскок
                        dx, dy = X[b, 0] - X[a, 0], X[b, 1] - X[a, 1]; d = math.hypot(dx, dy) + 1e-6; dx /= d; dy /= d; wa = A[b] / (A[a] + A[b]); vn = (V[b, 0] - V[a, 0]) * dx + (V[b, 1] - V[a, 1]) * dy; X[a, 0] -= dx * 1.5 * wa; X[a, 1] -= dy * 1.5 * wa; X[b, 0] += dx * 1.5 * (1 - wa); X[b, 1] += dy * 1.5 * (1 - wa)
                        if vn < 0: V[a, 0] += 1.9 * vn * dx * wa; V[a, 1] += 1.9 * vn * dy * wa; V[b, 0] -= 1.9 * vn * dx * (1 - wa); V[b, 1] -= 1.9 * vn * dy * (1 - wa)
                        continue
                    full[a] = t; f = A[b] / (A[a] + A[b]); V[a, 0] += (V[b, 0] - V[a, 0]) * f; V[a, 1] += (V[b, 1] - V[a, 1]) * f; A[a] += A[b]; on[b] = False; eat[ne, 0], eat[ne, 1], eat[ne, 2], eat[ne, 3], eat[ne, 4] = t, a, b, px_, py_; ne += 1
        if on.sum() <= 1 and s > cap: break
        if ne == m - 1 and cap > 1e8: return ne, s
        if ne == m - 1 and t > eat[ne - 1, 0] + 1.7: return ne, s
    return ne, n


def start(seed):
    """Карта в кадре: у каждого штата своё место; удар — и все летят от середины."""
    rg = np.random.default_rng(int(seed)); X = (CEN - MID_) * MAP; A = A0.copy(); d = X - (rg.uniform(-60, 60), rg.uniform(-40, 40)); r = np.hypot(*d.T); V = d / (r[:, None] + 30) * rg.uniform(120, 230, (NS, 1)) + rg.normal(0, 40, (NS, 2)); OM = rg.uniform(-.8, .8, NS); return X, V, np.zeros(NS), OM, A, np.ones(NS, np.bool_), .12 + r.max() / 260 - r / 260 + rg.uniform(0, .16, NS)


E0 = np.zeros((NS, 8), np.int64)
for i, e in enumerate(ENDS): E0[i, :len(e)] = e
PAR = dict(hunt=240.0, flee=170.0, vmax=80.0, p0=PX[0], p1=PX[1], cd=CD, g0=4.0, g1=18.0, h0=8.0, h1=18.0)


def play(seed, keep=False, sec=27.0):
    X, V, TH, OM, A, on, tr = start(seed); n = int(sec * 120); out = np.zeros((n // 2 + 1, NS, 6), np.float32); eat = np.zeros((NS, 5)); ne, s = run(X, V, TH, OM, A, on, VX, NV_, RB_, E0, n, 1 / 120, PAR["p0"], PAR["p1"], ZM * MAP, tr, PAR["cd"], T0, 1e9 if not keep else 1e7, eat, out, PAR["hunt"], PAR["flee"], PAR["vmax"], PAR["g0"], PAR["g1"], PAR["h0"], PAR["h1"], RI_); return eat[:ne], out[:s // 2], int(np.argmax(A * on))


def score(eat):
    """Темп: сколько осталось на 4, 8, 12 и 16-й секунде и когда решилось."""
    t = eat[:, 0]; left = lambda q: NS - int((t < q).sum()); return left(4), left(8), left(12), left(16), round(float(t[-1]), 1) if len(t) == NS - 1 else 99.0


def search(a=0, b=300):
    from collections import Counter
    t0 = time.time(); w = Counter(); L = []
    for sd in range(int(a), int(b)): e, _, k = play(sd); q = score(e); w[K[k]] += 1; L.append((sd, K[k], *q))
    T = np.array([v[6] for v in L]); print("побед:", w.most_common(12), "решилось, с:", np.percentile(T, [5, 50, 95]).round(1), "осталось на 4/8/12/16 с:", np.median([v[2:6] for v in L], 0), round(time.time() - t0, 1), "с"); g = [v for v in L if v[1] != "AK" and 15.5 < v[6] < 19.5]; print("не Аляска и вовремя:", g[:14]); return L


if __name__ == "__main__" and sys.argv[1] == "search": print("сумма площадей", int(A0.sum())); search(*sys.argv[2:4])


def sim(seed=864):
    e, o, w = play(seed, True); n = len(o); X = o[:, :, :2]; rec = Rec(); [rec.shot(cnt=int(o[i, :, 4].sum())) for i in range(n)]; _, _, _, _, _, _, tr = start(seed)
    rec.save(3, X=X, TH=o[:, :, 2], A=o[:, :, 3], on=o[:, :, 4] > .5, S=o[:, :, 5], eat=e, tr=tr, win=w); print("победил", K[w], "решилось", round(float(e[-1, 0]), 2), "осталось на 4/8/12/16:", score(e)); print("последние:", [(round(float(t), 1), K[int(a)], K[int(b)]) for t, a, b, *_ in e[-8:]])


class Scene(Fast):
    NO = 3; ROWS = [[("50 STATES.", WHITE)], [("THE BIGGER", WHITE)], [("EATS", RED), ("THE SMALLER.", WHITE)], [("WHO IS LAST?", WHITE)]]; LABEL = "STATES LEFT"; SIZE = 88; EVERY = 1

    def setup(s):
        z = s.z; h = (np.arange(NS) * .381966 + .02) % 1; s.C = np.array([hue_rgb(v) for v in h]) * .92; s.e = z["eat"]; s.dead = {int(b): (float(t), int(a), float(x), float(y)) for t, a, b, x, y in s.e}; s.ate = {}
        for t, a, b, x, y in s.e: s.ate.setdefault(int(a), []).append((float(t), int(b), float(x), float(y)))
        w = int(z["win"]); s.win = w; s.end = None; s.last(float(s.e[-1, 0]) + .12, NAME[K[w]].upper() + "!"); s.order = np.argsort(-A0)

    def poly(s, i, x, y, th, S): c, w = math.cos(th), math.sin(th); q = VX[i, :NV_[i]] * S; return np.stack([C0[0] + x + q[:, 0] * c - q[:, 1] * w, C0[1] + y + q[:, 0] * w + q[:, 1] * c], 1)

    def state(s, f, i, Q, col, a=1.0, edge=1.0, flash=0.0):
        c = col + (255 - col) * flash; shape(f, Q, c * 1.06, c * .72, a, ENDS[i]); p = 0
        for e in ENDS[i]: q = Q[p:e]; line(f, np.vstack([q, q[:1]]), 2.2, WHITE, .85 * a * edge) if len(q) > 8 or e == ENDS[i][0] else None; p = e

    def draw(s, f, i, t):
        z = s.z; X, TH, A, on, S = z["X"][i], z["TH"][i], z["A"][i], z["on"][i], z["S"][i]; circle(f, C0[0], C0[1], RI_, 7.0, np.array(WHITE, float), float(io(t / .5)))
        for b, (tb, a, x, y) in s.dead.items():                                           # съеденного втягивает в большого
            u = (t - tb) / .30
            if 0 <= u < 1:
                j = min(i, len(z["X"]) - 1); k = float(io(u)); f0 = int(tb * FPS); X0, Y0 = z["X"][max(0, f0)][b]; q = s.poly(b, X0 + (X[a, 0] - X0) * k, Y0 + (X[a, 1] - Y0) * k, float(z["TH"][max(0, f0)][b]) + 2.4 * k, float(z["S"][max(0, f0)][b]) * (1 - .94 * k ** 1.5)); s.state(f, b, q, s.C[b] + (s.C[a] - s.C[b]) * k * .7, 1.0, 1 - k)
        for b in s.order:
            if not on[b]: continue
            fl = 0.0; zz = 1.0
            for tb, *_ in s.ate.get(int(b), []):
                u = t - tb
                if 0 <= u < .6: fl = max(fl, .55 * (1 - u / .22) if u < .22 else 0.0); zz += .16 * math.exp(-7 * u) * math.sin(22 * u)
            Q = s.poly(b, X[b, 0], X[b, 1], TH[b], S[b] * zz); s.state(f, b, Q, s.C[b], flash=fl)
        for tb, a, b, x, y in s.e:
            u = t - tb
            if 0 <= u < .5: r = 30 + .55 * float(z["S"][int(tb * FPS)][int(b)]); rings(f, C0[0] + x, C0[1] + y, u, r, WHITE, .30, 5); burst(f, C0[0] + x, C0[1] + y, u, int(b), 14, 200 + 2.2 * r, s.C[int(b)], .45, 3 + r / 40, 500)
        for b in s.order[::-1]:                                                           # буквы: у крошечных рядом, у остальных посередине
            if not on[b] or t < z["tr"][b]: continue
            q = S[b]; sz = int(np.clip(q * .42, 17, 120)); y = C0[1] + X[b, 1] + (0 if q > 34 else -(.62 * q + 13)); say(f, K[b], C0[0] + X[b, 0], y, sz, WHITE, float(np.clip((t - z["tr"][b]) / .2, 0, 1)), stroke=max(2, sz // 14))
        top = [b for b in np.argsort(-A * on)[:3] if on[b]] if t > .5 else []
        for r, b in enumerate(top): say(f, f"{r + 1}", 1702, 62 + 46 * r, 34, GREY, at="lm"); say(f, NAME[K[b]].upper(), 1730, 62 + 46 * r, 34, tuple(s.C[b] + (255 - s.C[b]) * .25), at="lm")


PAIRS = [(424, .3), (429, 5.0), (434, 9.5), (440, 14.0), (446, 18.0)]
if __name__ == "__main__" and sys.argv[1] != "search": main(SPEC, sim, Scene, PAIRS, __file__, 500.0)
