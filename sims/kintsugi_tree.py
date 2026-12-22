"""«Золотое дерево»: тарелка падает и бьётся 7 раз (2→4→…→128 осколков, настоящая 2D-физика pymunk), каждый раз золото
заливает трещины от точки удара вверх. Трещины — ветки: к 7-му разу из швов вырастает дерево, оно зацветает сакурой,
и в последний раз тарелка падает — и НЕ разбивается. Разбивает её радость двух моти: обрадовались → прыгнули → вода вздрогнула.
Фон (sea_sunset.py): солнце садится в зеркальную воду за тарелкой; у воды стоит самурай, и на каждое заживление приходит ещё один наш герой.
Всё считается заранее (bake), кадр — чистая функция номера, поэтому рендер идёт в 4 процесса.
Запуск: python3 kintsugi_tree.py info | stills t1,t2 <папка> | render <out.mp4>"""
import math, os, subprocess, sys
import cv2, numba as nb, numpy as np, pymunk
from functools import lru_cache
from pymunk.autogeometry import convex_decomposition
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from mochi_style import jelly_mochi, draw_heart, F_TXT
import sea_sunset as SS
from sea_sunset import dots, fig, YH

cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, 60
R = 345.0; BASE = 930.0; HC = np.array([960.0, BASE - R])                             # центр целой тарелки, линия воды под ней
TS = 2; TC = 710; TN = 2 * TC                                                         # текстура тарелки: 2 px на 1 px экрана
K = 7; G = 2600.0; MR = 62; MX = 470.0; NB = 1024
sm = lambda u: (lambda q: q * q * (3 - 2 * q))(np.clip(u, 0.0, 1.0))


# ================= дерево трещин =================
def tree(seed=int(os.environ.get('SEED', 28))):
    """Двоичное дерево глубины 7: корень — точка удара (низ), листья — на ободе. Ребро = (путь, пройдено_до, лист-набор)."""
    rg = np.random.default_rng(seed); B = np.array([6.0, 0.40 * R]); F = [0, .2, .36, .5, .63, .75, .87, 1.0]; edges = []
    def L(ph): d = np.array([math.sin(ph), -math.cos(ph)]); b = B @ d; return -b + math.sqrt(b * b - (B @ B - (R + 3) ** 2))
    def P(ph, f): return B + np.array([math.sin(ph), -math.cos(ph)]) * L(ph) * f
    def rough(a, b, amp, n):                                                          # излом: ломаная с мелким шумом
        q = np.linspace(0, 1, n + 1)[:, None]; p = a + (b - a) * q; t = b - a; nr = np.array([-t[1], t[0]])
        p[1:-1] += nr * rg.normal(0, amp, (n - 1, 1)); return p
    trunk = rough(np.array([0.0, R + 3]), B, 0.035, 5); tl = np.hypot(*np.diff(trunk, axis=0).T).sum()
    edges.append(dict(p=trunk, d0=0.0, d1=tl, dep=0, leaves=None))
    def rec(dep, a, b, ph, pos, dist):
        """→ (список листьев, представитель)"""
        if dep == K: return [rec.n], None
        m = a + (b - a) * rg.uniform(.43, .57); out = []
        for lo, hi in ((a, m), (m, b)):
            c = (lo + hi) / 2 + rg.uniform(-.12, .12) * (hi - lo); f0, f1 = F[dep], F[dep + 1] * (1 if dep == K - 1 else rg.uniform(.95, 1.05))
            q = np.linspace(0, 1, 6); pts = np.array([P(ph + (c - ph) * (u ** .8 if dep else 1), f0 + (f1 - f0) * u) for u in q]); pts[0] = pos
            t = pts[-1] - pts[0]; nr = np.array([-t[1], t[0]]); pts[1:-1] += nr * rg.normal(0, .035, (4, 1))
            ln = np.hypot(*np.diff(pts, axis=0).T).sum(); e = dict(p=pts, d0=dist, d1=dist + ln, dep=dep + 1); edges.append(e)
            if dep + 1 == K: e["leaves"] = [rec.n]; rec.n += 1
            else: e["leaves"] = rec(dep + 1, lo, hi, c, pts[-1], dist + ln)[0]
            out += e["leaves"]
        return out, None
    rec.n = 0; edges[0]["leaves"] = rec(0, -math.radians(112), math.radians(112), 0.0, B, tl)[0]
    # вложенные наборы листьев: 1, 3, 7, …, 127 (осколков 2, 4, 8, …, 128)
    rep = {}
    def reps(lo, hi): 
        if hi - lo == 1: rep[(lo, hi)] = lo; return lo
        m = (lo + hi) // 2; a, b = reps(lo, m), reps(m, hi); rep[(lo, hi)] = (b if hi == 64 else a if lo == 64 else a if rg.random() < .5 else b); return rep[(lo, hi)]     # первая трещина — через середину до верха
    reps(0, 128); sets = []
    skip = rep[(0, 64)] if rep[(0, 128)] == rep[(64, 128)] else rep[(64, 128)]
    for k in range(1, K + 1): n = 128 >> k; sets.append({rep[(j * n, (j + 1) * n)] for j in range(2 ** k)} - {skip})
    for e in edges: e["n"] = [len(sets[k] & set(e["leaves"])) for k in range(K)]
    dm = max(e["d1"] for e in edges)
    for e in edges: e["d0"] /= dm; e["d1"] /= dm
    return edges


EDGES = tree()


def width(n, k):
    """Толщина золотого шва (px): ствол толстеет с каждым разбиванием — дерево растёт."""
    return 0.0 if n == 0 else (1.4 + 1.55 * math.sqrt(n)) * (1 + 2.5 * math.exp(-(k - 1) / .95))


def T2(p): return np.round((np.asarray(p) * TS + TC) * 16).astype(np.int32)


# ================= текстуры =================
def plate_base():
    yy, xx = np.mgrid[0:TN, 0:TN].astype(np.float32); dx, dy = (xx - TC) / TS, (yy - TC) / TS; r = np.hypot(dx, dy); q = r / R
    rg = np.random.default_rng(3); c = np.zeros((TN, TN, 3), np.float32)
    lo, hi = np.array([20, 34, 78]), np.array([42, 74, 138]); m = np.clip(1 - np.hypot(dx + 90, dy + 120) / (1.5 * R), 0, 1)[..., None]; c[:] = lo + (hi - lo) * m
    n = cv2.GaussianBlur(rg.normal(0, 1, (TN, TN)).astype(np.float32), (0, 0), 40); n /= n.std(); c *= (1 + 0.05 * n)[..., None]     # глазурь неровная
    c *= (1 + 0.035 * np.sin(r * 0.42))[..., None]                                                                              # следы гончарного круга
    sp = np.zeros((TN, TN), np.float32)
    for _ in range(420): a, b = rg.uniform(0, 2 * math.pi), math.sqrt(rg.uniform(0, 1)) * R * TS; cv2.circle(sp, (int(TC + b * math.cos(a)), int(TC + b * math.sin(a))), int(rg.integers(1, 4)), float(rg.uniform(.15, .6)), -1, cv2.LINE_AA)
    c += sp[..., None] * np.array([120, 150, 190])
    for rr, w_, col, a in ((0.80, 1.6, (120, 165, 205), .55), (0.965, 9, (150, 196, 214), .8), (0.985, 3, (230, 244, 246), .9)):
        k = np.clip(1 - np.abs(r - rr * R) / w_, 0, 1)[..., None] * a; c = c * (1 - k) + np.array(col) * k
    well = np.clip((q - .78) / .04, 0, 1) * np.clip((.95 - q) / .1, 0, 1); c *= (1 + .16 * well * np.where(-dx - dy > 0, 1, -1))[..., None]      # бортик
    gl = np.exp(-(((dx + 150) * .8 + (dy + 185) * .6) ** 2 / 1500 + ((dx + 150) * -.6 + (dy + 185) * .8) ** 2 / 260)); c += gl[..., None] * 95
    return np.clip(c, 0, 255), np.clip((R - r) * TS + .5, 0, 1).astype(np.float32)


def gold_layer(k):
    """Золото состояния k (1..7): альфа, цвет (объёмный металл) и карта «когда зальёт» (0..1 от точки удара)."""
    a = np.zeros((TN, TN), np.uint8); D = np.full((TN, TN), 9.0, np.float32); es = sorted([e for e in EDGES if e["n"][k - 1]], key=lambda e: -e["d0"])
    for e in es:
        p = e["p"]; ln = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; ln = e["d0"] + (e["d1"] - e["d0"]) * ln / ln[-1]; w = max(width(e["n"][j], j + 1) for j in range(k)) if e["dep"] == 0 else width(e["n"][k - 1], k)          # ствол только толстеет
        for i in range(len(p) - 1):
            m = 5
            for j in range(m):
                u0, u1 = j / m, (j + 1) / m; A, B_ = p[i] + (p[i + 1] - p[i]) * u0, p[i] + (p[i + 1] - p[i]) * u1; q0, q1 = [tuple(int(v) for v in T2(z)) for z in (A, B_)]
                fl = 1 + (.55 * max(0, 1 - (i + u0) / 1.6) ** 2 if e["dep"] == 0 else 0)                                            # корневой раструб
                cv2.line(a, q0, q1, 255, max(1, int(round(w * TS * fl))), cv2.LINE_AA, 4); cv2.line(D, q0, q1, float(ln[i] + (ln[i + 1] - ln[i]) * u0), int(w * TS * fl + 10), cv2.LINE_8, 4)
    al = a.astype(np.float32) / 255; dt = cv2.distanceTransform((a > 127).astype(np.uint8), cv2.DIST_L2, 5); h = np.sqrt(np.minimum(dt, 14)) * 3.2
    h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 1.6); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, scale=.25), cv2.Sobel(h, cv2.CV_32F, 0, 1, scale=.25)
    nz = 1 / np.sqrt(1 + gx * gx + gy * gy); lit = np.clip((-gx * -.55 - gy * -.62 + .56) * nz, 0, 1); n = cv2.GaussianBlur(np.random.default_rng(k).normal(0, 1, (TN, TN)).astype(np.float32), (0, 0), 3); lit = np.clip(lit + .05 * n / n.std(), 0, 1)
    ramp = np.array([[104, 56, 10], [188, 122, 30], [236, 178, 62], [255, 222, 126], [255, 250, 214]], np.float32); x = lit * 4; i = np.minimum(x.astype(int), 3); f = (x - i)[..., None]
    return al, ramp[i] * (1 - f) + ramp[i + 1] * f, D


def crack_mask(k, w):
    a = np.zeros((TN, TN), np.uint8)
    for e in EDGES:
        if e["n"][k - 1]: cv2.polylines(a, [T2(e["p"]).reshape(-1, 1, 2)], False, 255, w, cv2.LINE_AA, 4)
    return a


def build_textures():
    base, disc = plate_base(); st = [np.dstack([base * disc[..., None], disc]).astype(np.float32)]; Ds, Gs = [None], [None]
    for k in range(1, K + 1):
        al, col, D = gold_layer(k); al = al * disc; c = base * (1 - al[..., None]) + col * al[..., None]
        sh = cv2.GaussianBlur(al, (0, 0), 5)[..., None] * (1 - al[..., None]); c = c * (1 - .45 * sh)                              # тень под валиком золота
        st.append(np.dstack([c * disc[..., None], disc]).astype(np.float32)); Ds.append(D); Gs.append(al)
    return st, Ds, Gs


def cut(k, tex):
    """Осколки разбивания k: связные куски тарелки между трещинами → спрайты, центры, выпуклые части."""
    line = np.zeros((TN, TN), np.uint8); disc = np.zeros((TN, TN), np.uint8); cv2.circle(disc, (TC, TC), int(R * TS), 255, -1)
    for e in EDGES:
        if e["n"][k - 1]: cv2.polylines(line, [T2(e["p"]).reshape(-1, 1, 2)], False, 255, 2, cv2.LINE_8, 4)
    n, lab, stt, _ = cv2.connectedComponentsWithStats(((disc > 0) & (line == 0)).astype(np.uint8), connectivity=4)
    keep = [i for i in range(1, n) if stt[i, 4] > 260]; seed = np.isin(lab, keep)
    from scipy.ndimage import distance_transform_edt
    idx = distance_transform_edt(~seed, return_distances=False, return_indices=True); lab = lab[idx[0], idx[1]]; lab[disc == 0] = 0
    out = []; clay = np.array([232, 208, 176], np.float32); crack = cv2.GaussianBlur(crack_mask(k, 10), (0, 0), .7).astype(np.float32) / 255
    for i in keep:
        m = (lab == i).astype(np.uint8); x, y, w, h = cv2.boundingRect(m); x0, y0, x1, y1 = max(0, x - 3), max(0, y - 3), min(TN, x + w + 3), min(TN, y + h + 3)
        mm = m[y0:y1, x0:x1]; af = cv2.GaussianBlur(mm.astype(np.float32), (0, 0), .8); af = np.minimum(af, tex[y0:y1, x0:x1, 3] + (mm == 0) * 0)
        rgb = tex[y0:y1, x0:x1, :3] / np.maximum(tex[y0:y1, x0:x1, 3:], 1e-3); e = crack[y0:y1, x0:x1, None] * .85; rgb = rgb * (1 - e) + clay * e
        ys, xs = np.nonzero(mm); cx, cy = xs.mean() + x0, ys.mean() + y0
        cs, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea); eps = 2.2 if w * h > 4000 else 1.2
        c = cv2.approxPolyDP(c, eps, True)[:, 0].astype(float); c = (c + [x0, y0] - [cx, cy]) / TS; hulls = []
        if len(c) >= 3:
            for o in (1, -1):
                try: hulls = [np.array(h_) for h_ in convex_decomposition([tuple(v) for v in np.r_[c, c[:1]][::o]], 0.5)]
                except Exception: hulls = []
                if hulls: break
        if not hulls: hulls = [c if len(c) >= 3 else np.array([[-2, -2], [2, -2], [2, 2], [-2, 2.0]])]
        out.append(dict(tex=np.ascontiguousarray(np.dstack([rgb * af[..., None], af]).astype(np.float32)), px=cx - x0, py=cy - y0, c=np.array([cx - TC, cy - TC]) / TS, hulls=hulls, area=len(xs) / TS ** 2))
    return sorted(out, key=lambda p: -p["area"])


# ================= раскадровка и физика =================
CRK = [.32, .30, .28, .26, .26, .26, .75]; SCA = [1.25, 1.35, 1.25, 1.15, 1.05, 1.05, 2.3]; GAT = [.80, .80, .80, .78, .76, .76, 1.25]
FLO = [1.15, .95, .85, .75, .70, .65, 1.7]; HOP = [.80, .84, .88, .96, 1.0, 1.08]; JMP = .42; BEAT = .10


def schedule():
    t = .55; C = []
    for k in range(K):
        c = dict(k=k + 1, imp=t); c["sca"] = t + CRK[k]; c["gat"] = c["sca"] + SCA[k]; c["flo"] = c["gat"] + GAT[k]; c["ok"] = c["flo"] + FLO[k]
        if k < K - 1: c["land"] = c["ok"] + BEAT + JMP; t = c["land"] + HOP[k]
        C.append(c)
    e = C[-1]; e["bloom"] = e["ok"] + .25; e["full"] = e["bloom"] + 3.3; e["land"] = e["full"] + .45 + JMP; e["up"] = .62; e["slow"] = 1.15
    e["clang"] = e["land"] + e["up"] + e["slow"]; e["end"] = e["clang"] + 4.2; return C


C = schedule(); TEND = C[-1]["end"]; Z = C[-1]


def slomo(k, tau):
    """Скорость времени осколков через tau секунд после раскола."""
    if k == K: return .045 + .955 * float(sm((tau - .75) / .55))
    return .10 + .90 * float(sm((tau - .10) / .30))


def simulate(k, pcs, rec):
    """Настоящая физика: осколки сталкиваются, катятся, сыплются на стол. → позы [кадр, осколок, (x, y, угол)]."""
    rg = np.random.default_rng(100 + k); s = pymunk.Space(); s.gravity = (0, G); s.iterations = 24; s.collision_slop = .4
    for a, b in (((-400, BASE), (2320, BASE)), ((60, -900), (60, BASE)), ((1860, -900), (1860, BASE))): g = pymunk.Segment(s.static_body, a, b, 6 if a[1] != b[1] else 0); g.friction = .7; g.elasticity = .28; s.add(g)
    for sg in (-1, 1): m = pymunk.Circle(s.static_body, MR * .92, (960 + sg * MX, BASE - MR * .8)); m.friction = .3; m.elasticity = .7; s.add(m)
    bs = []
    for i, p in enumerate(pcs):
        b = pymunk.Body(); b.position = tuple(HC + p["c"]); sh = []
        for h in p["hulls"]: q = pymunk.Poly(b, [tuple(v * .985) for v in h]); q.density = .001; q.friction = .55; q.elasticity = .24; q.filter = pymunk.ShapeFilter(group=i + 1); sh.append(q)
        s.add(b, *sh); d = HC + p["c"] - [960, BASE + 40]; d /= np.hypot(*d) + 1e-6
        v = d * rg.uniform(.65, 1.2) * (330 + 55 * k) + [0, -60 - 14 * k]; b.velocity = tuple(v); b.angular_velocity = float(rg.normal(0, 1.1 + .28 * k)); bs.append(b)
    now = [0.0]
    def hit(arb, sp, data):
        j = arb.total_impulse.length
        if arb.is_first_contact and j > 60 and arb.contact_point_set.points: rec.append((now[0], arb.contact_point_set.points[0].point_a.x, j))
    s.on_collision(None, None, post_solve=hit); F = int(round((C[k - 1]["gat"] - C[k - 1]["sca"]) * FPS)); P = np.zeros((F + 1, len(pcs), 3), np.float32)
    for f in range(F + 1):
        P[f] = [(b.position.x, b.position.y, b.angle) for b in bs]; now[0] = C[k - 1]["sca"] + f / FPS
        for _ in range(6): s.step(slomo(k, f / FPS) / FPS / 6)
    return P


def bake():
    st, Ds, Gs = build_textures(); B = dict(tex=st, D=Ds, gold=Gs, pcs=[None], pos=[None], order=[None], hits=[])
    for k in range(1, K + 1):
        pcs = cut(k, st[k - 1]); print(f"разбивание {k}: осколков {len(pcs)}", flush=True); rec = []; B["pcs"].append(pcs); B["pos"].append(simulate(k, pcs, rec)); B["hits"].append(rec)
        hgt = np.array([p["c"][1] for p in pcs]); o = np.argsort(-hgt); d = np.zeros(len(pcs)); d[o] = np.arange(len(pcs)) / max(1, len(pcs) - 1); B["order"].append(d)
    B["gsm"] = [None] + [cv2.resize(g, (TN // 8, TN // 8), interpolation=cv2.INTER_AREA) for g in Gs[1:]]
    B["Dsm"] = [None] + [cv2.resize(d, (TN // 8, TN // 8), interpolation=cv2.INTER_NEAREST) for d in Ds[1:]]
    B["csm"] = [None] + [cv2.resize(crack_mask(k, 7).astype(np.float32) / 255, (TN // 8, TN // 8), interpolation=cv2.INTER_AREA) for k in range(1, K + 1)]
    bake_bloom(B); return B


def bake_bloom(B):
    """Цветы: на ветках у обода и чуть за ним; лепестки последнего удара — частицы с ветром и сопротивлением воздуха."""
    rg = np.random.default_rng(8); es = [e for e in EDGES if e["dep"] >= 3 and e["n"][K - 1]]; w = np.array([(e["dep"] - 1.5) for e in es]); w /= w.sum(); P = []
    cl = [es[i] for i in rg.choice(len(es), 150, p=w)]
    while len(P) < NB:
        e = cl[int(rg.integers(len(cl)))]; u = rg.uniform(.25, 1) * (len(e["p"]) - 1); i = min(int(u), len(e["p"]) - 2); q = e["p"][i] + (e["p"][i + 1] - e["p"][i]) * (u - i)
        q = q * rg.uniform(1, 1.05) + rg.normal(0, 13, 2)
        if q[1] < R * .62: P.append((*q, rg.uniform(.62, 1.15), rg.uniform(0, 6.28), rg.integers(4), rg.random() < .42))
    P = np.array(P); o = np.argsort(np.hypot(P[:, 0], P[:, 1] - .3 * R) + rg.normal(0, 60, NB)); P = P[o]; j = int(np.argmin(np.hypot(P[:, 0] - 40, P[:, 1] + 120))); P[[0, j]] = P[[j, 0]]; B["fl"] = P
    B["flt"] = Z["bloom"] + (Z["full"] - Z["bloom"]) * np.log2(np.arange(NB) + 1) / math.log2(NB)
    src = np.repeat(P[P[:, 5] < .5], 3, axis=0); n = len(src); x = HC + src[:, :2] + rg.normal(0, 5, (n, 2)); d = src[:, :2] + [0, .3 * R]; d /= np.hypot(*d.T)[:, None] + 1e-6
    v = d * rg.uniform(120, 900, (n, 1)) + rg.normal(0, 90, (n, 2)) + [0, -190]; ph = rg.uniform(0, 6.28, n); rest = BASE - 60 + rg.uniform(0, 1, n) ** .9 * 200; F = int((Z["end"] - Z["clang"]) * FPS) + 2; T = np.zeros((F, n, 3), np.float32); an = rg.uniform(0, 6.28, n); om = rg.normal(0, 3.2, n)
    dn = np.zeros(n, bool)
    for f in range(F):
        T[f] = np.c_[x, an]; t = f / FPS; dt = 1 / FPS; wind = np.c_[70 * np.sin(1.1 * t + ph * .3) + 55 * np.sin(3.1 * t + ph), 60 * np.cos(2.3 * t + ph)]
        a = (wind - v) * 2.1 + [0, 330]; v += a * dt; mv = ~dn; x[mv] += v[mv] * dt; an[mv] += om[mv] * dt; dn |= (x[:, 1] > rest) & (v[:, 1] > 0)
        x[dn, 0] += (np.sign(x[dn, 0] - 960) * 9 + 5 * np.sin(1.3 * t + ph[dn])) * dt; x[dn, 1] += 2.2 * np.sin(2.1 * t + x[dn, 0] * .02) * dt          # легли на воду — покачиваются и расплываются
    B["pet"] = T; B["pets"] = np.c_[rg.uniform(.6, 1.15, n), rg.integers(0, 4, n)]
    m = 130; B["dz"] = np.c_[rg.uniform(Z["bloom"] + 1.2, Z["clang"] + 1.5, m), rg.uniform(-R, R, m), rg.uniform(-R * .9, 0, m), rg.uniform(0, 6.28, m), rg.uniform(60, 110, m), rg.uniform(.6, 1, m), rg.integers(0, 4, m)]


# ================= рисование =================
@nb.njit(cache=True, fastmath=True)
def blit(dst, tex, px, py, x, y, ang, sc, al, flat, fr, fg, fb):
    """Спрайт (предумноженный RGBA) с поворотом и масштабом, билинейно; flat>0 — силуэт одним цветом."""
    H_, W_, C_ = dst.shape; h, w, _ = tex.shape; c, s = math.cos(ang), math.sin(ang); xs0 = 1e9; xs1 = -1e9; ys0 = 1e9; ys1 = -1e9
    for u, v in ((-px, -py), (w - px, -py), (-px, h - py), (w - px, h - py)):
        X = x + (u * c - v * s) * sc; Y = y + (u * s + v * c) * sc; xs0 = min(xs0, X); xs1 = max(xs1, X); ys0 = min(ys0, Y); ys1 = max(ys1, Y)
    ic, is_ = c / sc, s / sc
    for j in range(max(0, int(ys0)), min(H_, int(ys1) + 2)):
        for i in range(max(0, int(xs0)), min(W_, int(xs1) + 2)):
            dx = i - x; dy = j - y; u = dx * ic + dy * is_ + px; v = -dx * is_ + dy * ic + py
            if u < 0 or v < 0 or u >= w - 1 or v >= h - 1: continue
            a = int(u); b = int(v); fu = u - a; fv = v - b; w0 = (1 - fu) * (1 - fv); w1 = fu * (1 - fv); w2 = (1 - fu) * fv; w3 = fu * fv
            A = (tex[b, a, 3] * w0 + tex[b, a + 1, 3] * w1 + tex[b + 1, a, 3] * w2 + tex[b + 1, a + 1, 3] * w3) * al
            if A <= .002: continue
            if flat > 0: r_, g_, b_ = fr * A, fg * A, fb * A
            else:
                r_ = (tex[b, a, 0] * w0 + tex[b, a + 1, 0] * w1 + tex[b + 1, a, 0] * w2 + tex[b + 1, a + 1, 0] * w3) * al
                g_ = (tex[b, a, 1] * w0 + tex[b, a + 1, 1] * w1 + tex[b + 1, a, 1] * w2 + tex[b + 1, a + 1, 1] * w3) * al
                b_ = (tex[b, a, 2] * w0 + tex[b, a + 1, 2] * w1 + tex[b + 1, a, 2] * w2 + tex[b + 1, a + 1, 2] * w3) * al
            q = 1 - A; dst[j, i, 0] = dst[j, i, 0] * q + r_; dst[j, i, 1] = dst[j, i, 1] * q + g_; dst[j, i, 2] = dst[j, i, 2] * q + b_
            if C_ == 4: dst[j, i, 3] = dst[j, i, 3] * q + A


@nb.njit(cache=True, fastmath=True)
def reveal(A, B_, D, gold, front, soft, hot, out):
    """Перетекание A→B по карте расстояния от точки удара; у кромки — раскалённое золото."""
    h, w, _ = A.shape
    for j in range(h):
        for i in range(w):
            k = (front - D[j, i]) / soft; k = 0. if k < 0 else 1. if k > 1 else k
            for c in range(4): out[j, i, c] = A[j, i, c] + (B_[j, i, c] - A[j, i, c]) * k
            if hot > 0 and k > 0:
                e = (front - D[j, i]) / .10
                if e < 3: g = hot * math.exp(-e * e) * gold[j, i] * out[j, i, 3]; out[j, i, 0] += (255 - out[j, i, 0]) * g; out[j, i, 1] += (244 - out[j, i, 1]) * g; out[j, i, 2] += (196 - out[j, i, 2]) * g


@nb.njit(cache=True, fastmath=True)
def comp(im, F, A4):
    """Слой предметов F (предумноженный RGBA) поверх кадра; A4 — его непрозрачность в 1/4 размера (для лучей)."""
    A4[:] = 0
    for j in range(im.shape[0]):
        for i in range(im.shape[1]):
            A = F[j, i, 3]
            if A > .002:
                q = 1 - A; A4[j >> 2, i >> 2] += A / 16
                for c in range(3): im[j, i, c] = im[j, i, c] * q + F[j, i, c]


@nb.njit(cache=True, fastmath=True)
def mirror(im, F, Q, base, k0, k1, tr, tg, tb):
    """Отражение слоя F в воде: ниже линии base, рябит вместе с водой (Q)."""
    H_, W_, _ = im.shape
    for j in range(int(base) + 2, H_):
        d = j - base; k = k0 + (k1 - k0) * min(1.0, d / 150); w = min(1.0, d / 46)
        for i in range(W_):
            q = Q[j - YH, i] * w; x = int(i + q * .9 + .5); y = 2 * base - j + q * 1.2; b = int(y); f = y - b
            if x < 0 or x >= W_ or b < 0 or b >= H_ - 1: continue
            A = (F[b, x, 3] * (1 - f) + F[b + 1, x, 3] * f) * k
            if A > .003: r_ = F[b, x, 0] * (1 - f) + F[b + 1, x, 0] * f; g_ = F[b, x, 1] * (1 - f) + F[b + 1, x, 1] * f; b_ = F[b, x, 2] * (1 - f) + F[b + 1, x, 2] * f; im[j, i, 0] = im[j, i, 0] * (1 - A) + r_ * k * tr; im[j, i, 1] = im[j, i, 1] * (1 - A) + g_ * k * tg; im[j, i, 2] = im[j, i, 2] * (1 - A) + b_ * k * tb


_y4, _x4 = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32); _y4, _x4 = _y4 * 4 + 1.5, _x4 * 4 + 1.5


def rays(A4, leak, sy):
    """Солнечные лучи: открытая часть диска (и щели между осколками) размазывается от центра солнца наружу."""
    d = np.clip((SS.SR - np.hypot(_x4 - SS.SX, _y4 - sy)) / 10, 0, 1) * (_y4 < YH); S = (d * (1 - A4) + leak).astype(np.float32); cx, cy = SS.SX / 4, min(sy, YH - 20) / 4
    for q in (.022, .044, .088, .176, .30): S = .5 * S + .5 * cv2.warpAffine(S, np.float32([[1 - q, 0, cx * q], [0, 1 - q, cy * q]]), (W // 4, H // 4), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    return S * (1 - .82 * d * (1 - A4))                                                      # сам диск не пересвечиваем


@nb.njit(cache=True, fastmath=True)
def add3(im, g, s):
    for j in range(im.shape[0]):
        for i in range(im.shape[1]):
            for c in range(3): im[j, i, c] += g[j, i, c] * s


@nb.njit(cache=True, fastmath=True)
def add1(im, g, s, r, q, b):
    for j in range(im.shape[0]):
        for i in range(im.shape[1]):
            v = g[j, i] * s
            if v > 0: im[j, i, 0] += v * r; im[j, i, 1] += v * q; im[j, i, 2] += v * b


@nb.njit(cache=True, fastmath=True)
def finish(im, noise, ox, oy, out):
    n = noise.shape[0]
    for j in range(im.shape[0]):
        for i in range(im.shape[1]):
            q = noise[(j // 2 + oy) % n, (i // 2 + ox) % n]
            for c in range(3): v = im[j, i, c] + q; out[j, i, c] = 0 if v < 0 else 255 if v > 255 else int(v)


@nb.njit(cache=True, fastmath=True)
def scale(im, m, k):
    for j in range(im.shape[0]):
        for i in range(im.shape[1]):
            q = m[j, i]
            for c in range(3): im[j, i, c] = im[j, i, c] * q + k


def sprite(im): a = np.asarray(im.convert("RGBA"), np.float32).copy(); a[..., 3] /= 255; a[..., :3] *= a[..., 3:]; return np.ascontiguousarray(a)


@lru_cache(None)
def flower(i):
    S = 96; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2; A, B_ = [((255, 188, 210), (242, 130, 174)), ((255, 212, 226), (248, 158, 192)), ((250, 164, 196), (228, 104, 156)), ((255, 228, 236), (250, 178, 204))][i]
    for j in range(5):
        a = -math.pi / 2 + j * 2 * math.pi / 5; pts = []
        for u in np.linspace(0, 2 * math.pi, 28): r = 14.5; px = 25 + r * 1.25 * math.cos(u) - (4 if abs(u) < .25 or abs(u - 2 * math.pi) < .25 else 0); py = r * .98 * math.sin(u); pts.append((c + px * math.cos(a) - py * math.sin(a), c + px * math.sin(a) + py * math.cos(a)))
        d.polygon(pts, fill=A + (255,), outline=B_ + (255,)); d.line([(c, c), (c + 22 * math.cos(a), c + 22 * math.sin(a))], fill=B_ + (255,), width=5)
    for j in range(8): a = j * math.pi / 4; d.line([(c, c), (c + 12 * math.cos(a), c + 12 * math.sin(a))], fill=(226, 90, 140, 255), width=1); d.ellipse((c + 12 * math.cos(a) - 2, c + 12 * math.sin(a) - 2, c + 12 * math.cos(a) + 2, c + 12 * math.sin(a) + 2), fill=(255, 214, 90, 255))
    return sprite(im.resize((48, 48), Image.LANCZOS))


@lru_cache(None)
def petal(i):
    im = Image.new("RGBA", (80, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im); A = [(255, 184, 208), (255, 206, 222), (248, 158, 194), (255, 226, 236)][i]
    d.polygon([(40 + 30 * math.cos(u) - (9 if abs(u) < .22 or abs(u - 2 * math.pi) < .22 else 0), 40 + 19 * math.sin(u) * (1 - .25 * math.cos(u) ** 3)) for u in np.linspace(0, 2 * math.pi, 40)], fill=A + (240,)); d.line([(16, 40), (46, 40)], fill=(246, 140, 180, 150), width=3)
    return sprite(im.resize((20, 20), Image.LANCZOS))


@lru_cache(None)
def mo(face, s, acc): im, ax, ay = jelly_mochi(MR, s, face, 0, acc, rnd=False); return sprite(im), float(ax), float(ay)


@lru_cache(None)
def heart(): im = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); draw_heart(ImageDraw.Draw(im), 32, 28, 24, 255); return sprite(im)


@lru_cache(None)
def statics():
    yy, xx = np.mgrid[0:H, 0:W]; vig = (1 - .22 * np.clip((np.hypot((xx - W / 2) / W, (yy - H / 2) / H) - .40) / .4, 0, 1) ** 1.6).astype(np.float32); return vig, np.random.default_rng(1).uniform(0, 1, (46, 4))


@lru_cache(None)
def stime(k):
    """Сколько «своего» времени прошло у осколков, брызг и кругов через j кадров после удара (замедление раскола)."""
    return np.cumsum([0.0] + [(slomo(k, j / FPS - CRK[k - 1]) if j / FPS > CRK[k - 1] else .22) / FPS for j in range(400)])


def since(k, tau): return float(np.interp(tau * FPS, np.arange(401), stime(k)))


@lru_cache(None)
def font(s): return ImageFont.truetype(F_TXT, s)


@lru_cache(300)
def text(lines, size, align="l"):
    """Строки (текст, золото?) → спрайт с мягкой тенью, без плашек."""
    f = font(size); w = int(max(f.getlength(s) for s, _ in lines)) + 80; lh = int(size * 1.18); im = Image.new("RGBA", (w, lh * len(lines) + 80), (0, 0, 0, 0)); sh = im.copy(); d, e = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    for i, (s, g) in enumerate(lines):
        x = 40 if align == "l" else (w - f.getlength(s)) / 2; c = (255, 222, 112) if g else (255, 249, 240)
        e.text((x, 40 + i * lh + 3), s, font=f, fill=(54, 14, 60, 235), stroke_width=3, stroke_fill=(54, 14, 60, 235)); d.text((x, 40 + i * lh), s, font=f, fill=c)
    o = sh.filter(ImageFilter.GaussianBlur(8)); o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3))); o.alpha_composite(im); return sprite(o)


def phase(t):
    for c in C:
        if t < c["imp"]: return c, "air"
        if t < c["sca"]: return c, "crack"
        if t < c["gat"]: return c, "scatter"
        if t < c["flo"]: return c, "gather"
        if t < c["ok"]: return c, "flow"
        if c["k"] < K and t < c["land"]: return c, "hold"
    return Z, "end"


def hop_y(T, u, spin=0): return -G * T * T / 8 * 4 * u * (1 - u), 2 * math.pi * spin * u


def plate_pose(t):
    """Сдвиг и угол целой тарелки."""
    c, ph = phase(t)
    if ph == "air":
        if c["k"] == 1: return -.5 * G * (.55 ** 2 - (.55 - (c["imp"] - t)) ** 2), .5 * (c["imp"] - t)
        T = HOP[c["k"] - 2]; return hop_y(T, 1 - (c["imp"] - t) / T, {4: 1, 5: -1, 6: 1, 7: -1}.get(c["k"], 0))
    if ph == "end" and Z["land"] <= t < Z["clang"]:
        T = 1.24; ta = t - Z["land"]; h = G * T * T / 8
        if ta < Z["up"]: u = .5 * ta / Z["up"]
        else: u = .5 + .5 * ((ta - Z["up"]) / Z["slow"]) ** 1.25                          # вниз — в замедлении: «сейчас разобьётся…»
        return -h * 4 * u * (1 - u), 0.0
    if ph == "end" and t >= Z["clang"]: q = t - Z["clang"]; return -34 * abs(math.sin(q * 9.5)) * math.exp(-q * 5.5), .035 * math.sin(q * 13) * math.exp(-q * 2.2)
    return 0.0, 0.0


def mochis(t):
    c, ph = phase(t); out = []; k = c["k"]; sad = "meh"
    for j, sg in enumerate((-1, 1)):
        lk = "_r" if sg < 0 else "_l"; x, y, s, f = 960 + sg * MX, BASE + 6, 0.0, "happy"
        if ph == "air":
            if k == 1: f = "shock" + lk if t > .12 else "joy"; q = t / .3; y -= 90 * max(0, 1 - q * q) if t < .3 else 0; s = .28 * math.exp(-(t - .3) * 9) if t >= .3 else -.08
            else: q = t - C[k - 2]["land"]; s = .36 * math.exp(-q * 9) * math.cos(q * 24); f = "joy" if q < .22 else "shock" + lk
        elif ph == "crack": q = (t - c["imp"]) / CRK[k - 1]; f = "squish"; y -= 34 * math.sin(math.pi * min(1, q)); s = -.08
        elif ph == "scatter": q = t - c["sca"]; f = "squish" if q < .35 else ("shock" + lk if q < .8 or k == K else sad); s = .22 * math.exp(-q * 8) if q > 0 else 0
        elif ph == "gather": f = "look" + lk
        elif ph == "flow": f = "love" + lk if t > c["flo"] + .25 else "look" + lk; s = .05 * math.sin((t - c["flo"]) * 9)
        elif ph == "hold": q = (t - c["ok"] - BEAT) / JMP; f = "joy"; y -= (120 + 18 * k) * 4 * q * (1 - q) if q > 0 else 0; s = -.12 if 0 < q < 1 else .18
        else:
            u = np.clip((t - Z["ok"] - .5) / 1.9, 0, 1); n = 5; fr = (u * n) % 1; xx = MX + (76 - MX) * ((int(u * n) + sm(fr)) / n if u < 1 else 1); x = 960 + sg * xx; y = BASE + 6 + 44 * sm(u); f = "joy" if u < 1 else "love" + lk
            if 0 < u < 1: y -= 52 * 4 * fr * (1 - fr); s = -.06
            q = (t - Z["land"] + JMP) / JMP
            if 0 < q < 1: y -= 200 * 4 * q * (1 - q); f = "joy"; s = -.12
            if t >= Z["land"]: q = t - Z["land"]; s = .36 * math.exp(-q * 9) * math.cos(q * 24); f = "joy" if q < .25 else "shock" + lk if q < 1.1 else "squish"; x += -sg * 10 * float(sm((q - 1.0) / .3))
            if t >= Z["clang"]: q = t - Z["clang"]; f = "squish" if q < .45 else "shock" + lk if q < .95 else "joy" if q < 1.9 else "love" + lk; s = .2 * math.exp(-q * 7); y -= 46 * abs(math.sin((q - .95) * 7)) if .95 < q < 1.85 else 0
        out.append((x, y, round(float(np.clip(s, -.3, .45)) * 50) / 50, f, "tie" if j == 0 else "bow"))
    return out


def daylight(t):
    p = 0.0
    for c in C: p += float(sm((t - c["flo"]) / (c["ok"] - c["flo"] + .5)))
    return p


def camera(t):
    z, x, y, sh = 1.03, 960.0, 540.0, 0.0
    for c in C:
        q = t - c["imp"]
        if 0 <= q < .7: sh += (9 + 1.6 * c["k"]) * math.exp(-q * 8)
        if c["k"] < K and 0 <= t - c["land"] < .4: sh += 6 * math.exp(-(t - c["land"]) * 12)
    c = Z; q = float(sm((t - c["imp"] + .1) / .6) * (1 - sm((t - c["sca"] - 1.0) / .7))); z += .12 * q; y += 40 * q
    q = float(sm((t - c["flo"]) / 1.6) * (1 - sm((t - Z["bloom"] - .4) / 2))); z += .07 * q; y += 20 * q
    q = float(sm((t - Z["land"] - Z["up"]) / .9) * (1 - sm((t - Z["clang"] - .15) / 1.4))); z += .15 * q; y += 90 * q
    if t >= Z["clang"]: sh += 12 * math.exp(-(t - Z["clang"]) * 8)
    return z, x + sh * math.sin(t * 91), y + sh * math.cos(t * 77)


BK = None; SEA = PPL = None
IM = np.zeros((H, W, 3), np.float32); FG = np.zeros((H, W, 4), np.float32); A4 = np.zeros((H // 4, W // 4), np.float32); OUT = np.zeros((H, W, 3), np.uint8); TMP = np.zeros((TN, TN, 4), np.float32)
NOISE = np.random.default_rng(6).normal(0, 1.3, (701, 701)).astype(np.float32); GOLD = (255., 196., 96.)
ARR = [0.0] + [c["flo"] for c in C[:5]]                                                    # люди: самурай с первого кадра, дальше по одному на каждое заживление
HITS = [(c["imp"], 9 + 1.5 * c["k"]) for c in C] + [(c["land"], 6.0) for c in C]


def cracked(k):
    """Собранная из осколков тарелка (подложка трещин и золота) и свет солнца в трещинах — считаются раз на разбивание."""
    B = BK
    if B.get("asm_k") != k:
        A = np.zeros((TN, TN, 4), np.float32); tmp = np.zeros((TN, TN, 3), np.float32)
        for q in B["pcs"][k]: x0, y0 = int(round(q["c"][0] * TS + TC - q["px"])), int(round(q["c"][1] * TS + TC - q["py"])); h, w = q["tex"].shape[:2]; r = tmp[y0:y0 + h, x0:x0 + w]; r *= 1 - q["tex"][..., 3:]; r += q["tex"][..., :3]
        A[..., :3] = tmp; A[..., 3] = B["tex"][0][..., 3]; m = crack_mask(k, 4).astype(np.float32)[..., None] / 255 * A[..., 3:]; col = np.minimum(SS.pal("sunt", k - 1.0) * 1.04, 255)
        L = np.dstack([m * col, m]).astype(np.float32); X = A.copy(); X[..., :3] = A[..., :3] * (1 - m) + L[..., :3]; B.update(asm=A, lin=np.ascontiguousarray(L), crk=X, asm_k=k)
    return B


def frame(fi):
    t = fi / FPS; vig, motes = statics(); p = daylight(t); c, ph = phase(t); k = c["k"]; B = BK; night = float(np.clip((p - 3) / 3, 0, 1)); im = IM; F = FG; F[:] = 0
    dy, an = plate_pose(t); hx, hy = HC[0], HC[1] + dy; glow = np.zeros((H // 8, W // 8, 3), np.float32); leak = np.zeros((H // 4, W // 4), np.float32); sy = SS.sun_y(p); T, sunc = SS.pal("tint", p), SS.pal("sunt", p); tn = [float(v) for v in T]; up = float(np.clip((YH + SS.SR - sy) / 200, 0, 1))
    # --- море, небо, люди ---
    ev = [(since(q["k"], t - q["imp"]) + .02, 960, BASE, 1.0 + .10 * q["k"]) for q in C if 0 < t - q["imp"] < 5] + [(t - q["land"], 960 + sg * (MX if q["k"] < K else 76), BASE + (6 if q["k"] < K else 50), .55) for q in C for sg in (-1, 1)] + [(t - Z["clang"] - d, 960, BASE, a) for d, a in ((0, 2.0), (.35, 1.1), (.75, .7))]
    gk = .95 * float(sm((p - 6.1) / .8)) * (1 + .8 * math.exp(-max(0, t - Z["clang"]) * 2.5) * (t >= Z["clang"])); Q = SEA.draw(im, t, p, ev, GOLD, gk); PPL.draw(im, t, p, Q, ARR, HITS, Z["clang"] + .35, glow)
    # --- что с тарелкой ---
    draws = []; full = None; kg = k; la = 0.0                                              # la — солнце в щелях, пока осколки не разошлись
    if ph == "air": full = B["tex"][k - 1]; kg = k - 1
    elif ph == "crack": cracked(k); fr = float(sm((t - c["imp"]) / (CRK[k - 1] * .86))) * 1.08; reveal(B["tex"][k - 1], B["crk"], B["D"][k], B["D"][k], fr, .02, 0.0, TMP); full = TMP; kg = k - 1
    elif ph in ("scatter", "gather"):
        pcs = B["pcs"][k]; P = B["pos"][k]
        if ph == "scatter": pose = P[min(len(P) - 1, int(round((t - c["sca"]) * FPS)))]; la = 1 - float(sm((t - c["sca"]) / (.30 if k == K else .10)))
        else:
            E = P[-1]; T_ = GAT[k - 1]; sp = .52 if len(pcs) > 2 else .2; u = np.clip(((t - c["gat"]) / T_ - B["order"][k] * sp) / (1 - sp - .03), 0, 1); s = u ** 2.6; ho = np.array([HC + q_["c"] for q_ in pcs]); an_ = (E[:, 2] + np.pi) % (2 * np.pi) - np.pi
            d = ho - E[:, :2]; side = np.where(E[:, 0] < 960, -1, 1); arc = np.sin(np.pi * np.clip(u, 0, 1) ** 1.5); pose = np.c_[E[:, :2] + d * s[:, None] + np.c_[side * 46 * arc, -70 * arc], an_ * (1 - s)]; la = float(sm((t - c["flo"] + .16) / .15))
        draws = [(q_["tex"], q_["px"], q_["py"], float(o[0]), float(o[1]), float(o[2])) for q_, o in zip(pcs, pose)]
    elif ph == "flow": cracked(k); fr = float(((t - c["flo"]) / FLO[k - 1]) ** .9) * 1.12; reveal(B["crk"], B["tex"][k], B["D"][k], B["gold"][k], fr, .03, 1.0, TMP); full = TMP
    else: full = B["tex"][k]
    if full is not None: draws = [(full, TC, TC, hx, hy, an)]
    # --- слой предметов: торец, солнечная кромка, глазурь ---
    rim = [float(v) for v in SS.pal("rim", p)]; cl = [(206., 176., 146.)[j] * (.35 + .65 * tn[j]) for j in range(3)]
    if full is None:
        for tx, px, py, x, y, a_ in draws: blit(F, tx, px, py, x + 1.5, y + 4.0, a_, 1 / TS, 1.0, 1, *cl); blit(F, tx, px, py, x - .4, y - 1.6, a_, 1 / TS, 1.0, 1, *rim)
    else: blit(F, full, TC, TC, hx, hy - .6, an, 1.007 / TS, 1.0, 1, *rim); blit(F, full, TC, TC, hx + 1.0, hy + 5, an, 1 / TS, 1.0, 1, 96 * tn[0], 104 * tn[1], 150 * tn[2])
    for tx, px, py, x, y, a_ in draws: blit(F, tx, px, py, x, y, a_, 1 / TS, 1.0, 0, 0., 0., 0.)
    if la > .01: cracked(k); blit(F, B["lin"], TC, TC, HC[0], HC[1], 0., 1 / TS, la, 0, 0., 0., 0.)
    # --- цветы ---
    if t > Z["bloom"]:
        ca, sa = math.cos(an), math.sin(an); fl = B["fl"]; bt = B["flt"]; n = int(np.searchsorted(bt, t)); gone = t >= Z["clang"]
        for i in range(n):
            x, y, s, r_, ci, stay = fl[i]
            if gone and not stay: continue
            q = min(1.0, (t - bt[i]) / .32); s = s * (1 + 2.2 * (q - 1) ** 3 + 1.2 * (q - 1) ** 2) * .56; s *= 1 + (.25 * math.exp(-(t - Z["clang"]) * 6) if gone else 0)
            if s > .03: blit(F, flower(int(ci)), 24., 24., hx + x * ca - y * sa, hy + x * sa + y * ca, r_ + an + .05 * math.sin(t * 2 + i), s, 1.0, 0, 0., 0., 0.)
        for t0, x, y, a_, vy, s, ci in B["dz"]:                                            # одиночные лепестки падают
            q = t - t0; yy_ = HC[1] + y + vy * q
            if q > 0 and yy_ < BASE + 4: blit(F, petal(int(ci)), 10., 10., HC[0] + x + 38 * math.sin(q * 1.7 + a_), yy_, a_ + 1.3 * math.sin(q * 2 + a_), s, min(1.0, q * 4), 0, 0., 0., 0.)
    mirror(im, F, Q, BASE + 1, .88, .56, .86 * tn[0] + .06, .86 * tn[1] + .06, .86 * tn[2] + .12); comp(im, F, A4)
    # --- свет от золота ---
    if full is not None:
        E = np.zeros((TN // 8, TN // 8, 4), np.float32); g = None
        if ph == "flow":
            e = np.clip((fr - B["Dsm"][k]) / .03, 0, 1); hot = np.exp(-((fr - B["Dsm"][k]) / .12) ** 2) * e; g = B["gsm"][k] * (e * (.25 + .75 * night) + hot * 2.4)
            g = g + (B['gsm'][k] * (.2 + .8 * night) - g) * float(sm((fr - .98) / .14))                       # к концу потока — ровно тот же свет, что у готовой
            if k > 1: g = np.maximum(g, B["gsm"][k - 1] * (.2 + .7 * night) * float(sm((t - c["flo"]) / .3)))    # старые швы разгораются плавно
        elif kg > 0: g = B["gsm"][kg] * (.2 + .8 * night + (1.8 * math.exp(-(t - c["ok"]) * 4) * (1 - math.exp(-(t - c["ok"]) * 11)) if ph in ("hold", "end") and t >= c["ok"] else 0))
        if ph == "crack" and g is not None: g = g * (1 - float(sm((t - c["imp"]) / (CRK[k - 1] * .95))))         # раскололась — свет гаснет
        if g is not None: E[..., 0], E[..., 1], E[..., 2] = 255 * g, 196 * g, 96 * g; E[..., 3] = g; blit(glow, np.minimum(E, [600, 500, 300, 1.]).astype(np.float32), TC / 8, TC / 8, hx / 8, hy / 8, an, 1 / TS, 1.0, 0, 0., 0., 0.)
        if ph in ("hold", "end"):                                                          # блик пробегает по готовой тарелке
            q = (t - c["ok"]) / .55
            if 0 < q < 1:
                yy, xx = np.ogrid[0:H, 0:W]; L = (xx - 960) * .8 + (yy - HC[1]) * .6; m = np.exp(-((L - (-420 + 840 * q)) / 34) ** 2) * (np.hypot(xx - 960, yy - HC[1]) < R - 2); add1(im, m.astype(np.float32), 95 * math.sin(math.pi * q), 1., 1., 1.)
    # --- лучи солнца: в щели между осколками ---
    lk = 0.0; rk = .16
    if ph == "crack": q = float(sm((t - c["imp"]) / CRK[k - 1])); lk = q; rk = .16 + .42 * q
    elif ph == "scatter": lk = la; rk = .16 + .42 * math.exp(-max(0.0, t - c["sca"] - (1.1 if k == K else .25)) * 2.2)
    elif ph in ("gather", "flow"): lk = la if ph == "gather" else max(0.0, 1 - fr); rk = .16 + .10 * lk
    if lk > .01 and up > 0: m = B["csm"][k] * (np.clip((fr - B["Dsm"][k]) / .04, 0, 1) if ph == "crack" else np.clip((B["Dsm"][k] - fr) / .04, 0, 1) if ph == "flow" else 1.0); m = m.astype(np.float32); blit(LK, np.dstack([m, m, m, m * 0 + 1]).astype(np.float32), TC / 8, TC / 8, HC[0] / 4, HC[1] / 4, 0., 2 / TS, 1.0, 0, 0., 0., 0.); leak = LK[..., 0] * min(1.0, lk) * .8; LK[:] = 0
    gl = cv2.resize(cv2.GaussianBlur(glow, (0, 0), 1.6) * .55 + cv2.GaussianBlur(glow, (0, 0), 7) * .9, (W // 4, H // 4), interpolation=cv2.INTER_LINEAR) * ((.34 + .44 * night) * (1 - .45 * float(sm((t - Z['bloom']) / 3))))
    b4 = int(BASE) // 4; n = H // 4 - b4; gl[b4:] += gl[b4 - n:b4][::-1] * np.linspace(.6, .25, n, dtype=np.float32)[:, None, None]                  # золото светится и в воде
    if up > 0: gl += rays(A4, leak, sy)[..., None] * (SS.pal("sunb", p) * .45 + sunc * .55).astype(np.float32) * (rk * up)
    # --- крошка, брызги и искры ---
    if ph in ("scatter", "gather") or (ph == "crack" and t > c["imp"]):
        rg = np.random.default_rng(700 + k); n = 26 + 22 * k; q = since(k, t - c["imp"])
        va, vv, col = rg.uniform(-2.95, -.2, n), rg.uniform(180, 980, n), rg.integers(0, 3, n); x = 960 + rg.normal(0, 26, n) + np.cos(va) * vv * q; y = BASE - 4 + np.sin(va) * vv * q + .5 * 1700 * q * q; sz = rg.uniform(1.2, 3.8, n); m = y < BASE + 4
        dots(im, x[m], y[m], sz[m], np.array([(236, 214, 184), (62, 94, 160), (255, 200, 90) if k > 1 else (120, 160, 200)], float)[col[m]], np.ones(m.sum()))
    drops(im, [(since(q["k"], t - q["imp"]), 960, BASE, 40 + 12 * q["k"], 1.0 + .05 * q["k"], q["k"]) for q in C if 0 < t - q["imp"] < 4] + [(t - q["land"], 960 + sg * (MX if q["k"] < K else 76), BASE + (6 if q["k"] < K else 50), 16, .55, 40 + q["k"] * 2 + (sg > 0)) for q in C for sg in (-1, 1)] + [(t - Z["clang"], 960, BASE, 150, 1.5, 99)], np.array(sunc) * up + np.array([255, 224, 170]) * (1 - up))
    if ph in ("hold", "end", "air") and k <= K:
        c0 = c if ph != "air" else C[k - 2] if k > 1 else None
        if c0 is not None and 0 < t - c0["ok"] < .8:
            q = t - c0["ok"]; rg = np.random.default_rng(900 + c0["k"]); n = 16 + 10 * c0["k"]; a_ = rg.uniform(0, 6.28, n); r0 = R + rg.uniform(-10, 10, n); vv = rg.uniform(60, 260, n); r_ = r0 + vv * q * (1 - .4 * q)
            dots(im, 960 + r_ * np.cos(a_), HC[1] + r_ * np.sin(a_) + 160 * q * q, np.full(n, 3.4 * (1 - q / .8)), np.tile(np.array([[255., 226, 130]]), (n, 1)), np.ones(n))
    if t >= Z["clang"]:                                                                    # кольцо звона
        for dl in (0, .13, .28):
            q = (t - Z["clang"] - dl) / .75
            if 0 < q < 1: ov = np.zeros((H // 2, W // 2), np.float32); cv2.circle(ov, (480, int(HC[1] / 2)), int((R + 720 * q ** .7) / 2), 1.0, max(1, int(5 * (1 - q))), cv2.LINE_AA); ov = ov * .7 + cv2.GaussianBlur(ov, (0, 0), 4) * 1.5; add1(im, cv2.resize(ov, (W, H)), 110 * (1 - q) ** 1.5, 1., .78, .42)
    # --- моти ---
    ms = mochis(t); g0 = BASE + 6 if ph != "end" else BASE + 6 + 44 * float(sm((t - Z['ok'] - .5) / 1.9)); tm = [.45 + .55 * v for v in tn]
    for x, y, s, f, acc in ms: sp, ax, ay = mo(f, s, acc); nr = np.zeros(sp.shape[:2], np.float32); fig(im, sp, nr, ax, ay, x, y, 0., 1., .62, *[v * .86 for v in tm], 0., 0., 0., float(g0), Q, 200.); fig(im, sp, nr, ax, ay, x, y, 0., 1., 1., *tm, 0., 0., 0., 0., Q, 1.)
    if ph == "flow" or t > Z["clang"] + 1.9:                                               # сердечки
        t0 = c["flo"] + .3 if ph == "flow" else Z["clang"] + 1.9
        for j, (x, y, *_r) in enumerate(ms):
            q = ((t - t0 - .2 * j) % 1.1) / 1.0
            if t > t0 + .2 * j and q < 1: blit(im, heart(), 32., 32., x + 9 * math.sin(q * 7), y - 126 - 70 * q, 0., .34 + .16 * q, 1 - q, 0, 0., 0., 0.)
    if t >= Z["clang"]:
        P = B["pet"][min(len(B["pet"]) - 1, int(round((t - Z["clang"]) * FPS)))]; S_ = B["pets"]
        for i in range(len(P)): blit(im, petal(int(S_[i, 1])), 10., 10., float(P[i, 0]), float(P[i, 1]), float(P[i, 2]), float(S_[i, 0]), 1., 0, 0., 0., 0.)
    # --- пылинки (ночью — светлячки), свет, камера ---
    q = .30 + .3 * np.sin(t * 1.3 + motes[:, 3] * 20); dots(im, (motes[:, 0] * W + 26 * t * (motes[:, 2] - .3)) % W, (motes[:, 1] * 880 + 22 * np.sin(t * .5 + motes[:, 3] * 9)) % 890, 1.0 + 1.3 * motes[:, 2], np.tile(np.array([[255., 236, 176]]), (len(motes), 1)), np.clip(q, 0, 1))
    add3(im, cv2.resize(gl, (W, H), interpolation=cv2.INTER_LINEAR), 1.0)
    z, cx, cy = camera(t); cx = np.clip(cx, W / 2 / z, W - W / 2 / z); cy = np.clip(cy, H / 2 / z, H - H / 2 / z)
    im = cv2.warpAffine(im, np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); scale(im, vig, 34 * (1 - (t - Z["clang"]) / .25) if Z["clang"] <= t < Z["clang"] + .25 else 0.0)
    hud(im, t, p); finish(im, NOISE, fi * 173 % 701, fi * 311 % 701, OUT); return OUT.copy()


LK = np.zeros((H // 4, W // 4, 3), np.float32)


def drops(im, ev, col):
    """Брызги: (сколько секунд назад, x, y, сколько, сила, зерно)."""
    for tau, x0, y0, n, s, sd in ev:
        if not 0 < tau < 1.3: continue
        rg = np.random.default_rng(300 + sd); a = rg.uniform(-2.75, -.39, n); v = rg.uniform(160, 760, n) * s; x = x0 + rg.normal(0, 30, n) + np.cos(a) * v * tau; y = y0 + np.sin(a) * v * 1.1 * tau + 850 * tau * tau; m = y < y0 + 3
        dots(im, x[m], y[m], rg.uniform(1.0, 3.4, n)[m] * (1 - .35 * tau), np.clip(col * rg.uniform(.82, 1.05, (n, 1)), 0, 255)[m], rg.uniform(.55, .95, n)[m])


def hud(im, t, p):
    def put(lines, size, x, y, a, align="l", s=1.0):
        if a > .01: sp = text(tuple(lines), size, align); px = 40. if align == "l" else sp.shape[1] / 2; blit(im, sp, px, 40., x, y, 0., s, float(a), 0, 0., 0., 0.)
    win = lambda a, b: float(sm((t - a) / .22) * (1 - sm((t - b) / .3)))
    c, ph = phase(t); n = 0
    for q in C:
        if t >= q["imp"] + .12: n = q["k"]; ti = q["imp"] + .12
    if t < Z["bloom"] - .1 and n: e = 1 + .22 * math.exp(-(t - ti) * 9); a = win(C[0]["imp"] + .12, Z["bloom"] - .4); put([(f"{2 ** n}", False)], 130, 250, 92, a, "c", e); put([("PIECES", False)], 30, 250, 244, a, "c"); put([(f"BREAK {n} / 7", True)], 30, 250, 288, a, "c")
    if t > Z["bloom"]: m = int(np.searchsorted(BK["flt"], t)); a = win(Z["bloom"], Z["land"] - .1); put([(f"{m:,}", False)], 130, 250, 92, a, "c"); put([("BLOSSOMS", True)], 30, 250, 244, a, "c")
    A, B_ = C[0], C[1]
    put([("What if every", False), ("crack turned", False), ("to gold?", True)], 54, 1450, 100, win(.05, A["flo"] + .9)); put([("It breaks.", False), ("It heals.", True)], 54, 1450, 120, win(B_["imp"], B_["ok"]))
    put([("Look at", False), ("the cracks…", True)], 54, 1450, 120, win(C[4]["flo"], C[5]["sca"] + .6)); put([("Every crack", False), ("was a branch.", True)], 54, 1450, 120, win(Z["bloom"] - .1, Z["land"] - .1)); put([("Now it", False), ("can't break.", True)], 54, 1450, 120, win(Z["clang"] + 1.0, TEND + 1))


# ================= звук: только ASMR-события, без фона =================
def audio(path):
    import asmr as A; from sound_packs import bowl, bell
    M = A.Mix(TEND); rg = np.random.default_rng(4); X = lambda x: float(np.clip((x - 960) / 900, -1, 1)); real = lambda k, q: np.interp(q, stime(k), np.arange(401) / FPS); PEN = [74, 76, 78, 81, 83]; sc = lambda i: PEN[i % 5] + 12 * (i // 5)
    def fly(t0, x0, n, s, sd, g, k=0):                                                     # каждая капля брызг падает обратно со своим «плинь» (та же случайность, что в drops)
        r = np.random.default_rng(300 + sd); a = r.uniform(-2.75, -.39, n); v = r.uniform(160, 760, n) * s; x = x0 + r.normal(0, 30, n); q = -np.sin(a) * v * 1.1 / 850; x = x + np.cos(a) * v * q; tt = real(k, q) if k else q
        for j in range(n): M.add(A.plip(round(rg.uniform(900, 2900), -2), .5, j % 6), t0 + tt[j], g * rg.uniform(.4, 1), X(x[j]), .22, "капля")
    for c in C:
        k = c["k"]; n = len(BK["pcs"][k]); t = c["imp"]
        M.add(A.ceramic(1.0, k), t, .80, 0, .22, "удар"); M.add(A.thump(92 - 4 * k, .06), t, .50, 0, .05, "удар"); M.add(A.crackle(CRK[k - 1] * .9, 9 + 9 * k, k), t + .012, .36, 0, .2, "треск"); M.add(A.splash(8 + 2 * k, 360, 2100, .13, k), t + .02, .26, 0, .2, "всплеск"); fly(t, 960, min(60, 40 + 12 * k), 1.0 + .05 * k, k, .075, k)
        h = sorted(BK["hits"][k - 1], key=lambda q: -q[2])[:46 + 16 * k]; J = h[0][2] if h else 1
        for j, (th, x, q) in enumerate(h): u = (q / J) ** .38; M.add(A.ceramic(round(min(1, .10 + .95 * u - .055 * k + .25 * (k < 3)), 1), j % 12), th, .05 + .30 * u, X(x), .22, "осколок")
        sp = .52 if n > 2 else .2; T = GAT[k - 1]
        for j, d in enumerate(np.sort(BK["order"][k])): q = j / max(1, n - 1); M.add(A.click(80 + int(20 * q), j % 5), c["gat"] + T * (d * sp + 1 - sp - .03), .52 / n ** .30, rg.uniform(-.6, .6), .15, "щелчок")
        F = FLO[k - 1]; m = int(F / .042)                                                   # золото течёт: бульки бегут вверх, на развилках — стекло
        for j in range(m): q = j / m; M.add(A.plip(round(260 * 2 ** (2.3 * q) * rg.uniform(.85, 1.2), -1), .7, j % 6), c["flo"] + F * q + rg.uniform(0, .02), .15 * (1 - .4 * q), .35 * math.sin(j * 1.9), .2, "золото")
        for j in range(2 + k): q = (j + .5) / (2 + k); M.add(A.glass(sc(j + (k - 1) // 2), j), c["flo"] + F * q, .085, -.5 + q, .4, "стекло")
        for d, g in ((0, .20), (12, .07)): M.add(A.glass(sc(k + 1) + d, k), c["ok"], g, 0, .5, "готово")
        for sg in (-1, 1):
            x = MX if k < K else 76; M.add(A.boop(57 + 2 * k + (5 if sg > 0 else 0)), c["land"] - JMP, .24, sg * x / 900, .1, "моти"); M.add(A.squish(k + (sg > 0)), c["land"], .30, sg * x / 900, .15, "моти"); M.add(A.splash(6, 500, 2300, .10, 60 + k + (sg > 0)), c["land"] + .01, .13, sg * x / 900, .2, "всплеск"); fly(c["land"], 960 + sg * x, 16, .55, 40 + k * 2 + (sg > 0), .05)
        M.add(A.fwip(210, 520, .13), c["land"] + .02, .10, 0, .1, "подскок")
    for i, (_, x, _y, s, _m, w, off, dur) in enumerate(SS.CAST):                           # люди идут по мелкой воде: «ток-плинь»
        n = 7 if s > .4 else 10
        for j in range(1, n + 1):
            if w: q = j / n; t = ARR[w] + dur * (1 - (1 - q) ** (1 / 1.7)); xx = X(x + (1 - q) * off); g = .10 * (s / .5) ** 1.3; M.add(A.wood(62 + 2 * w + (j % 2) * 3, j % 4), t, g, xx, .2, "шаг"); M.add(A.plip(round(rg.uniform(700, 1300), -1), .5, j % 6), t + .012, g * 1.1, xx, .25, "шаг")
        for j in range(1, 7): q = (j - i * .37) / 1.75; q > .1 and M.add(A.plip(round(rg.uniform(800, 1500), -1), .5, j % 6), Z["clang"] + .35 + q, .05 * s / .5, X(x), .25, "шаг")
    last = -9.0
    for i in range(NB):                                                                    # цветы: «поп-поп-поп», каждый раз выше
        t = float(BK["flt"][i])
        if t - last < .0125: continue
        last = t; q = math.log2(i + 1) / 10; f = 440 * 2 ** ((sc(int(q * 9 + rg.integers(0, 4))) - 81) / 12) * 1.15; M.add(A.pop(round(f), i % 9), t, .30 * (1 - .62 * q) * rg.uniform(.7, 1), BK["fl"][i, 0] / R * .8, .16, "цветок")
    T = Z["clang"]
    for a in (.42, .98, 1.40): M.add(A.thump(54, .10), Z["land"] + a, .50, 0, .05, "сердце"); M.add(A.thump(48, .09), Z["land"] + a + .17, .34, 0, .05, "сердце")
    for m, g in ((62, .30), (69, .16), (74, .16), (78, .09)): M.add(bowl(m) * np.linspace(1, 0, len(bowl(m))) ** 1.5, T, g, 0, .4, "звон")
    M.add(bell(74), T, .16, 0, .4, "звон"); M.add(A.thump(66, .10), T, .5, 0, .05, "звон"); M.add(A.splash(34, 260, 2400, .26, 9), T + .01, .34, 0, .25, "всплеск"); fly(T, 960, 90, 1.5, 99, .06)
    for j in range(60): M.add(A.pop(round(rg.uniform(700, 2100), -1), j % 9), T + .04 + rg.exponential(.35), .07, rg.uniform(-.9, .9), .2, "лепесток")
    for j, m in enumerate((74, 78, 81, 86, 90)): M.add(A.glass(m, j), T + 1.0 + .16 * j, .16, -.4 + .2 * j, .5, "стекло")
    n = M.save(path); print("звук:", ", ".join(f"{a} {b}" for a, b in n.items()), flush=True)


def warm():
    global SEA, PPL
    SEA, PPL = SS.Sea(), SS.People(); [frame(int(t * FPS)) for t in (C[1]["flo"] + .3, C[1]["sca"] + .3, C[1]["imp"] + .1, Z["clang"] + .3)]


def main():
    global BK
    for c in C: print({a: round(b, 2) for a, b in c.items()})
    print("длина", round(TEND, 2)); BK = bake()
    if sys.argv[1] == "info": return
    if sys.argv[1] == "audio": return audio(sys.argv[2])
    warm(); os.makedirs("out/kintsugi", exist_ok=True)
    if sys.argv[1] == "stills":
        ts = [float(v) for v in sys.argv[2].split(",")]; os.makedirs(sys.argv[3], exist_ok=True)
        def job(w): 
            for t in ts[w::4]: Image.fromarray(frame(int(round(t * FPS)))).save(f"{sys.argv[3]}/f_{t:05.2f}.jpg", quality=88)
        return fork(job)
    out = sys.argv[2]; N = int(TEND * FPS); M = 16; lim = [N * i // M for i in range(M + 1)]
    def job(w):
        if w == 0: audio(out + ".wav")
        for m in range(w, M, 4):
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-threads", "1", "-pix_fmt", "yuv420p", f"{out}.{m:02d}.mp4"], stdin=subprocess.PIPE)
            for f in range(lim[m], lim[m + 1]): ff.stdin.write(frame(f).tobytes())
            ff.stdin.close(); assert ff.wait() == 0
    fork(job); open(out + ".txt", "w").write("".join(f"file '{os.path.abspath(out)}.{m:02d}.mp4'\n" for m in range(M)))
    from asmr import mux; mux(["-f", "concat", "-safe", "0", "-i", out + ".txt"], out + ".wav", out)
    for m in range(M): os.remove(f"{out}.{m:02d}.mp4")
    os.remove(out + ".txt"); print(out)


def fork(job):
    ids = []
    for w in range(4):
        i = os.fork()
        if i == 0:
            try: job(w); os._exit(0)
            except BaseException: import traceback; traceback.print_exc(); os._exit(1)
        ids.append(i)
    if any([os.waitpid(i, 0)[1] for i in ids]): sys.exit("ошибка в процессе рендера")


if __name__ == "__main__": main()
