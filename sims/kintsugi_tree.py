"""«Золотое дерево»: тарелка падает и бьётся 7 раз (2→4→…→128 осколков, настоящая 2D-физика pymunk), каждый раз золото
заливает трещины от точки удара вверх. Трещины — ветки: к 7-му разу из швов вырастает дерево, оно зацветает сакурой,
и в последний раз тарелка падает — и НЕ разбивается. Разбивает её радость двух моти: обрадовались → прыгнули → стол вздрогнул.
Всё считается заранее (bake), кадр — чистая функция номера, поэтому рендер идёт в 4 процесса.
Запуск: python3 kintsugi_tree.py info | stills t1,t2 <папка> | render <out.mp4>"""
import math, os, subprocess, sys
import cv2, numba as nb, numpy as np, pymunk
from functools import lru_cache
from pymunk.autogeometry import convex_decomposition
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from mochi_style import jelly_mochi, draw_heart, F_TXT

cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, 60
R = 345.0; BASE = 930.0; HC = np.array([960.0, BASE - R]); TABLE = 902                # центр целой тарелки, стол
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
    st, Ds, Gs = build_textures(); B = dict(tex=st, D=Ds, gold=Gs, pcs=[None], pos=[None], order=[None], hits=[]); B["crk"] = [None]
    for k in range(1, K + 1):
        pcs = cut(k, st[k - 1]); print(f"разбивание {k}: осколков {len(pcs)}", flush=True); rec = []; B["pcs"].append(pcs); B["pos"].append(simulate(k, pcs, rec)); B["hits"].append(rec)
        hgt = np.array([p["c"][1] for p in pcs]); o = np.argsort(-hgt); d = np.zeros(len(pcs)); d[o] = np.arange(len(pcs)) / max(1, len(pcs) - 1); B["order"].append(d)
        a = crack_mask(k, 3).astype(np.float32) / 255; c = st[k - 1].copy(); c[..., :3] = c[..., :3] * (1 - a[..., None] * .92) + np.array([250, 232, 200]) * .0; B["crk"].append(c)
    B["gsm"] = [None] + [cv2.resize(g, (TN // 8, TN // 8), interpolation=cv2.INTER_AREA) for g in Gs[1:]]
    B["Dsm"] = [None] + [cv2.resize(d, (TN // 8, TN // 8), interpolation=cv2.INTER_NEAREST) for d in Ds[1:]]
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
    v = d * rg.uniform(120, 900, (n, 1)) + rg.normal(0, 90, (n, 2)) + [0, -190]; ph = rg.uniform(0, 6.28, n); rest = BASE - 14 + rg.uniform(0, 1, n) ** 1.2 * 150; F = int((Z["end"] - Z["clang"]) * FPS) + 2; T = np.zeros((F, n, 3), np.float32); an = rg.uniform(0, 6.28, n); om = rg.normal(0, 3.2, n)
    dn = np.zeros(n, bool)
    for f in range(F):
        T[f] = np.c_[x, an]; t = f / FPS; dt = 1 / FPS; wind = np.c_[70 * np.sin(1.1 * t + ph * .3) + 55 * np.sin(3.1 * t + ph), 60 * np.cos(2.3 * t + ph)]
        a = (wind - v) * 2.1 + [0, 330]; v += a * dt; mv = ~dn; x[mv] += v[mv] * dt; an[mv] += om[mv] * dt; dn |= (x[:, 1] > rest) & (v[:, 1] > 0)
    B["pet"] = T; B["pets"] = np.c_[rg.uniform(.6, 1.15, n), rg.integers(0, 4, n)]
    m = 130; B["dz"] = np.c_[rg.uniform(Z["bloom"] + 1.2, Z["clang"] + 1.5, m), rg.uniform(-R, R, m), rg.uniform(-R * .9, 0, m), rg.uniform(0, 6.28, m), rg.uniform(60, 110, m), rg.uniform(.6, 1, m), rg.integers(0, 4, m)]


# ================= рисование =================
@nb.njit(cache=True, fastmath=True)
def blit(dst, tex, px, py, x, y, ang, sc, al, flat, fr, fg, fb):
    """Спрайт (предумноженный RGBA) с поворотом и масштабом, билинейно; flat>0 — силуэт одним цветом."""
    H_, W_, _ = dst.shape; h, w, _ = tex.shape; c, s = math.cos(ang), math.sin(ang); xs0 = 1e9; xs1 = -1e9; ys0 = 1e9; ys1 = -1e9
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
def wall(im, a, b, wash, win, wk, halo, hk):
    """Стена за один проход: градиент × бумага + свет окна + ореол."""
    H_, W_, _ = im.shape
    for j in range(H_):
        v = j / (H_ - 1); r0, g0, b0 = a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v, a[2] + (b[2] - a[2]) * v
        for i in range(W_):
            q = wash[j, i]; w = win[j, i] * wk; h = halo[j, i] * hk; im[j, i, 0] = r0 * q + w + 1.5 * h; im[j, i, 1] = g0 * q + .92 * w + 1.05 * h; im[j, i, 2] = b0 * q + .74 * w + .8 * h


@nb.njit(cache=True, fastmath=True)
def mul(im, m, s):
    for j in range(im.shape[0]):
        for i in range(im.shape[1]):
            q = m[j, i]
            if q > 0: q = 1 - s * q; im[j, i, 0] *= q; im[j, i, 1] *= q; im[j, i, 2] *= q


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


# утро → полдень → золотой час → закат → сумерки → синий час → ночь → ночь с золотым светом
SKY = np.array([[(252, 238, 222), (246, 212, 196)], [(240, 244, 234), (216, 230, 224)], [(255, 234, 186), (248, 196, 140)], [(252, 190, 156), (232, 130, 128)],
                [(196, 136, 172), (138, 90, 144)], [(118, 116, 182), (80, 72, 138)], [(66, 64, 122), (46, 42, 92)], [(60, 52, 112), (74, 50, 104)]], float)
WOOD = np.array([(214, 160, 116), (206, 164, 126), (214, 150, 92), (196, 112, 84), (138, 82, 92), (88, 66, 96), (56, 44, 74), (70, 50, 74)], float)


def pal(A, p): i = min(int(p), len(A) - 2); return A[i] + (A[i + 1] - A[i]) * (p - i)


@lru_cache(None)
def statics():
    rg = np.random.default_rng(1); n = sum(cv2.GaussianBlur(rg.normal(0, 1, (H, W)).astype(np.float32), (0, 0), s) * s * 2 for s in (1.2, 6)); wash = (n / n.std() * .012 + 1).astype(np.float32)
    for _ in range(260):                                                                       # волокна бумаги васи
        x, y, a, L = rg.uniform(0, W), rg.uniform(0, TABLE), rg.uniform(0, 3.14), rg.uniform(16, 60); cv2.line(wash, (int(x), int(y)), (int(x + L * math.cos(a)), int(y + L * math.sin(a))), 1.022, 1, cv2.LINE_AA)
    g = cv2.resize(rg.normal(0, 1, (150, 26)).astype(np.float32), (W, 260), interpolation=cv2.INTER_CUBIC)[:H - TABLE]; g += .7 * cv2.resize(rg.normal(0, 1, (400, 40)).astype(np.float32), (W, 400), interpolation=cv2.INTER_CUBIC)[:H - TABLE]; grain = 1 + .045 * g
    win = np.zeros((H, W * 2), np.float32)                                                      # свет сквозь сёдзи
    for i in range(4):
        for j in range(3): x, y = 300 + i * 190 + j * -62, 70 + j * 205; cv2.fillPoly(win, [np.array([(x, y), (x + 168, y - 34), (x + 110, y + 150), (x - 58, y + 184)], np.int32)], 1.0)
    win = cv2.GaussianBlur(win, (0, 0), 9); yy, xx = np.mgrid[0:H, 0:W]; vig = (1 - .30 * np.clip((np.hypot((xx - W / 2) / W, (yy - H / 2) / H) - .36) / .4, 0, 1) ** 1.6).astype(np.float32)
    return wash, grain.astype(np.float32), win, vig, rg.uniform(0, 1, (46, 4))


@lru_cache(None)
def font(s): return ImageFont.truetype(F_TXT, s)


@lru_cache(300)
def text(lines, dark, size, align="l"):
    """Строки (текст, золото?) → спрайт с мягкой тенью/сиянием, без плашек."""
    f = font(size); w = int(max(f.getlength(s) for s, _ in lines)) + 80; lh = int(size * 1.18); im = Image.new("RGBA", (w, lh * len(lines) + 80), (0, 0, 0, 0)); sh = im.copy(); d, e = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    for i, (s, g) in enumerate(lines):
        x = 40 if align == "l" else (w - f.getlength(s)) / 2; c = ((176, 112, 14) if dark else (255, 208, 96)) if g else ((44, 36, 66) if dark else (255, 246, 236))
        e.text((x, 40 + i * lh + (0 if dark else 3)), s, font=f, fill=(255, 255, 255, 150) if dark else (16, 8, 34, 190)); d.text((x, 40 + i * lh), s, font=f, fill=c)
    o = sh.filter(ImageFilter.GaussianBlur(9)); o.alpha_composite(im); return sprite(o)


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


BK = None; IM = np.zeros((H, W, 3), np.float32); OUT = np.zeros((H, W, 3), np.uint8); NOH = np.zeros((H, W), np.float32); NOISE = np.random.default_rng(6).normal(0, 1.3, (701, 701)).astype(np.float32); TMP = np.zeros((TN, TN, 4), np.float32)


def shadow(im, draws, p):
    """Мягкая тень на стене: силуэты в 1/4 размера, размытие, сдвиг от окна."""
    m = np.zeros((H // 4, W // 4, 3), np.float32)
    for tex, px, py, x, y, a in draws: blit(m, tex, px, py, (x + 30) / 4, (y + 26) / 4, a, 1 / TS / 4, 1.0, 1, 1., 1., 1.)
    m = cv2.resize(cv2.GaussianBlur(m[..., 0], (0, 0), 5), (W, H), interpolation=cv2.INTER_LINEAR); mul(im, m, .34 - .03 * p)


def frame(fi):
    t = fi / FPS; wash, grain, win, vig, motes = statics(); p = daylight(t); c, ph = phase(t); k = c["k"]; B = BK; night = float(np.clip((p - 3) / 3, 0, 1))
    im = IM; q = max(0.0, 1 - p / 4.2); ox = max(0, int(520 - 120 * p)); dy, an = plate_pose(t); hx, hy = HC[0], HC[1] + dy; g = NOH
    if night > 0: g = np.zeros((H // 8, W // 8), np.float32); cv2.circle(g, (int(hx / 8), int(hy / 8)), 48, 1.0, -1); g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 13), (W, H))          # ореол ночью
    a, b = pal(SKY, p); wall(im, a, b, wash, win[:, ox:ox + W], 34 * q, g, night * (26 + 20 * max(0, p - 6)))
    # --- что с тарелкой ---
    draws = []; glow = np.zeros((H // 8, W // 8, 3), np.float32); full = None; ga = 0.0; kg = k
    if ph == "air": full = B["tex"][k - 1]; kg = k - 1; ga = 1.0
    elif ph == "crack": reveal(B["tex"][k - 1], B["crk"][k], B["D"][k], B["D"][k], float(sm((t - c["imp"]) / (CRK[k - 1] * .86))) * 1.08, .02, 0.0, TMP); full = TMP; kg = k - 1; ga = 1.0
    elif ph in ("scatter", "gather"):
        pcs = B["pcs"][k]; P = B["pos"][k]
        if ph == "scatter": pose = P[min(len(P) - 1, int(round((t - c["sca"]) * FPS)))]
        else:
            E = P[-1]; T = GAT[k - 1]; sp = .52 if len(pcs) > 2 else .2; u = np.clip(((t - c["gat"]) / T - B["order"][k] * sp) / (1 - sp - .03), 0, 1); s = u ** 2.6; ho = np.array([HC + q_["c"] for q_ in pcs]); an_ = (E[:, 2] + np.pi) % (2 * np.pi) - np.pi
            d = ho - E[:, :2]; side = np.where(E[:, 0] < 960, -1, 1); arc = np.sin(np.pi * np.clip(u, 0, 1) ** 1.5); pose = np.c_[E[:, :2] + d * s[:, None] + np.c_[side * 46 * arc, -70 * arc], an_ * (1 - s)]
        draws = [(q_["tex"], q_["px"], q_["py"], float(o[0]), float(o[1]), float(o[2])) for q_, o in zip(pcs, pose)]
    elif ph == "flow": fr = ((t - c["flo"]) / FLO[k - 1]); fr = float(fr ** .9) * 1.12; full = None
    else: full = B["tex"][k]; ga = 1.0
    if ph == "flow":
        if B.get("asm_k") != k:                                                            # собранная из осколков тарелка — подложка потока
            A = np.zeros((TN, TN, 4), np.float32); tmp = np.zeros((TN, TN, 3), np.float32); al = B["tex"][0][..., 3]
            for q_ in B["pcs"][k]: x0, y0 = int(round(q_["c"][0] * TS + TC - q_["px"])), int(round(q_["c"][1] * TS + TC - q_["py"])); h_, w_ = q_["tex"].shape[:2]; r_ = tmp[y0:y0 + h_, x0:x0 + w_]; r_ *= 1 - q_["tex"][..., 3:]; r_ += q_["tex"][..., :3]
            A[..., :3] = tmp; A[..., 3] = al; B["asm"] = A; B["asm_k"] = k
        reveal(B["asm"], B["tex"][k], B["D"][k], B["gold"][k], fr, .03, 1.0, TMP); full = TMP
    if full is not None: draws = [(full, TC, TC, hx, hy, an)]
    shadow(im, draws, p)
    wd = pal(WOOD, p); tb = np.linspace(1.10, .74, H - TABLE, dtype=np.float32)[:, None] * grain; tb[:3] = 1.35
    tb = tb * (1 + np.exp(-((np.arange(W, dtype=np.float32) - 960) / 620) ** 2)[None] * np.float32(.10 + .1 * night)); im[TABLE:] = tb[..., None] * wd.astype(np.float32)
    sx = np.zeros((H - TABLE, W), np.float32)                                              # контактная тень на столе
    if full is not None: w_ = max(.25, 1 + dy / 520); cv2.ellipse(sx, (960, int(BASE - TABLE + 4)), (int(210 * w_), int(15 * w_)), 0, 0, 360, .55 * w_, -1)
    else:
        for tx, px, py, x, y, a_ in draws:
            if y > BASE - 150: r_ = int(min(120, .32 * max(tx.shape[:2]) / TS)) + 4; cv2.ellipse(sx, (int(x), int(BASE - TABLE + 5)), (r_, 7), 0, 0, 360, .4, -1)
    ms = mochis(t)
    for x, y, s, f, acc in ms: cv2.ellipse(sx, (int(x), int((BASE + 6 if ph != "end" else BASE + 6 + 44 * sm((t - Z['ok'] - .5) / 1.9)) - TABLE + 2)), (46, 9), 0, 0, 360, .42, -1)
    mul(im[TABLE:], cv2.GaussianBlur(sx, (0, 0), 6), 1.0)
    # --- осколки/тарелка: торец глиной, потом глазурь ---
    if full is None:
        for tx, px, py, x, y, a_ in draws: blit(im, tx, px, py, x + 2.0, y + 4.0, a_, 1 / TS, 1.0, 1, 206. - 70 * night, 176. - 62 * night, 146. - 40 * night)
    else: blit(im, full, TC, TC, hx + 1.5, hy + 5, an, 1 / TS, 1.0, 1, 92. - 40 * night, 112. - 50 * night, 150. - 50 * night)
    for tx, px, py, x, y, a_ in draws: blit(im, tx, px, py, x, y, a_, 1 / TS, 1.0, 0, 0., 0., 0.)
    if full is not None:                                                                   # свет от золота
        E = np.zeros((TN // 8, TN // 8, 4), np.float32)
        if ph == "flow":
            e = np.clip((fr - B["Dsm"][k]) / .03, 0, 1); hot = np.exp(-((fr - B["Dsm"][k]) / .12) ** 2) * e; g = B["gsm"][k] * (e * (.25 + .75 * night) + hot * 2.4)
            g = g + (B['gsm'][k] * (.2 + .8 * night) - g) * float(sm((fr - .98) / .14))                       # к концу потока — ровно тот же свет, что у готовой
            if k > 1: g = np.maximum(g, B["gsm"][k - 1] * (.2 + .7 * night) * float(sm((t - c["flo"]) / .3)))    # старые швы разгораются плавно
        elif kg > 0: g = B["gsm"][kg] * (.2 + .8 * night + (1.8 * math.exp(-(t - c["ok"]) * 4) * (1 - math.exp(-(t - c["ok"]) * 11)) if ph in ("hold", "end") and t >= c["ok"] else 0))
        else: g = None
        if ph == "crack" and g is not None: g = g * (1 - float(sm((t - c["imp"]) / (CRK[k - 1] * .95))))         # раскололась — свет гаснет
        if g is not None: E[..., 0], E[..., 1], E[..., 2] = 255 * g, 196 * g, 96 * g; E[..., 3] = g; blit(glow, np.minimum(E, [600, 500, 300, 1.]).astype(np.float32), TC / 8, TC / 8, hx / 8, hy / 8, an, 1 / TS, 1.0, 0, 0., 0., 0.); ga = 1.0
        if ph in ("hold", "end") or ph == "flow" and False:                                # блик пробегает по готовой тарелке
            q = (t - c["ok"]) / .55
            if 0 < q < 1:
                yy, xx = np.ogrid[0:H, 0:W]; L = (xx - 960) * .8 + (yy - HC[1]) * .6; m = np.exp(-((L - (-420 + 840 * q)) / 34) ** 2) * (np.hypot(xx - 960, yy - HC[1]) < R - 2); add1(im, m.astype(np.float32), 95 * math.sin(math.pi * q), 1., 1., 1.)
    # --- цветы ---
    if t > Z["bloom"]:
        ca, sa = math.cos(an), math.sin(an); fl = B["fl"]; bt = B["flt"]; n = int(np.searchsorted(bt, t)); gone = t >= Z["clang"]
        for i in range(n):
            x, y, s, r_, ci, stay = fl[i]
            if gone and not stay: continue
            q = min(1.0, (t - bt[i]) / .32); s = s * (1 + 2.2 * (q - 1) ** 3 + 1.2 * (q - 1) ** 2) * .56; s *= 1 + (.25 * math.exp(-(t - Z["clang"]) * 6) if gone else 0)
            if s > .03: blit(im, flower(int(ci)), 24., 24., hx + x * ca - y * sa, hy + x * sa + y * ca, r_ + an + .05 * math.sin(t * 2 + i), s, 1.0, 0, 0., 0., 0.)
        for t0, x, y, a_, vy, s, ci in B["dz"]:                                            # одиночные лепестки падают
            q = t - t0; yy_ = HC[1] + y + vy * q
            if q > 0 and yy_ < BASE + 90: blit(im, petal(int(ci)), 10., 10., HC[0] + x + 38 * math.sin(q * 1.7 + a_), yy_, a_ + 1.3 * math.sin(q * 2 + a_), s, min(1.0, q * 4), 0, 0., 0., 0.)
    # --- крошка и искры ---
    if ph in ("scatter", "gather") or (ph == "crack" and t > c["imp"]):
        rg = np.random.default_rng(700 + k); n = 26 + 22 * k; q = 0.0; tau = t - c["imp"]
        for j in range(min(int(tau * FPS), 200)): q += (slomo(k, max(0, j / FPS - CRK[k - 1])) if j / FPS > CRK[k - 1] else .22) / FPS
        va, vv, col = rg.uniform(-2.95, -.2, n), rg.uniform(180, 980, n), rg.integers(0, 3, n); x = 960 + rg.normal(0, 26, n) + np.cos(va) * vv * q; y = BASE - 4 + np.sin(va) * vv * q + .5 * 1700 * q * q; sz = rg.uniform(1.2, 3.8, n)
        for i in range(n):
            if y[i] < BASE + 4: cv2.circle(im, (int(x[i] * 8), int(y[i] * 8)), int(sz[i] * 8), [(236, 214, 184), (62, 94, 160), (244, 190, 80) if k > 1 else (120, 160, 200)][col[i]], -1, cv2.LINE_AA, 3)
    if ph in ("hold", "end", "air") and k <= K:
        c0 = c if ph != "air" else C[k - 2] if k > 1 else None
        if c0 is not None and 0 < t - c0["ok"] < .8:
            q = t - c0["ok"]; rg = np.random.default_rng(900 + c0["k"]); n = 16 + 10 * c0["k"]; a_ = rg.uniform(0, 6.28, n); r0 = R + rg.uniform(-10, 10, n); vv = rg.uniform(60, 260, n)
            for i in range(n): r_ = r0[i] + vv[i] * q * (1 - .4 * q); x, y = 960 + r_ * math.cos(a_[i]), HC[1] + r_ * math.sin(a_[i]) + 160 * q * q; s = 3.4 * (1 - q / .8); cv2.circle(im, (int(x * 8), int(y * 8)), int(s * 8), (255, 214, 110), -1, cv2.LINE_AA, 3); cv2.circle(glow, (int(x / 8), int(y / 8)), 1, (90, 66, 26), -1)
    if t >= Z["clang"]:                                                                    # кольцо звона
        for dl in (0, .13, .28):
            q = (t - Z["clang"] - dl) / .75
            if 0 < q < 1: ov = np.zeros((H // 2, W // 2), np.float32); cv2.circle(ov, (480, int(HC[1] / 2)), int((R + 720 * q ** .7) / 2), 1.0, max(1, int(9 * (1 - q))), cv2.LINE_AA); add1(im, cv2.resize(ov, (W, H)), 105 * (1 - q) ** 1.5, 1., .86, .6)
    for x, y, s, f, acc in ms: sp, ax, ay = mo(f, s, acc); blit(im, sp, ax, ay, x, y, 0., 1., 1., 0, 0., 0., 0.)
    if ph == "flow" or t > Z["clang"] + 1.9:                                               # сердечки
        t0 = c["flo"] + .3 if ph == "flow" else Z["clang"] + 1.9
        for j, (x, y, *_r) in enumerate(ms):
            q = ((t - t0 - .2 * j) % 1.1) / 1.0
            if t > t0 + .2 * j and q < 1: blit(im, heart(), 32., 32., x + 9 * math.sin(q * 7), y - 126 - 70 * q, 0., .34 + .16 * q, 1 - q, 0, 0., 0., 0.)
    if t >= Z["clang"]:
        P = B["pet"][min(len(B["pet"]) - 1, int(round((t - Z["clang"]) * FPS)))]; S_ = B["pets"]
        for i in range(len(P)): blit(im, petal(int(S_[i, 1])), 10., 10., float(P[i, 0]), float(P[i, 1]), float(P[i, 2]), float(S_[i, 0]), 1., 0, 0., 0., 0.)
    # --- пылинки в свете, свечение, отражение в столе ---
    for i, (mx, my, ms_, mp) in enumerate(motes): x = (mx * W + 26 * t * (ms_ - .3)) % W; y = (my * 880 + 22 * math.sin(t * .5 + mp * 9)) % 890; q = .35 + .3 * math.sin(t * 1.3 + mp * 20); r_ = 1.2 + 2 * ms_; x0, y0 = int(x), int(y); cv2.circle(glow, (x0 // 8, y0 // 8), 0, (60 * q, 46 * q, 24 * q), -1); im[max(0, y0 - 1):y0 + 2, max(0, x0 - 1):x0 + 2] += 60 * q
    gb = cv2.GaussianBlur(glow, (0, 0), 1.6) * .55 + cv2.GaussianBlur(glow, (0, 0), 7) * .9; add3(im, cv2.resize(gb, (W, H), interpolation=cv2.INTER_LINEAR), (.35 + .55 * night) * (1 - .55 * float(sm((t - Z['bloom']) / 3))))
    n = H - int(BASE) - 6; rf = im[int(BASE) + 4 - 1:int(BASE) + 4 - 1 - n:-1]; k_ = np.linspace(.26, .04, n, dtype=np.float32)[:, None, None]; y0 = int(BASE) + 6
    im[y0:y0 + n] = im[y0:y0 + n] * (1 - k_) + cv2.GaussianBlur(rf, (0, 0), 3.5) * k_ if t < Z["bloom"] else im[y0:y0 + n]
    z, cx, cy = camera(t); cx = np.clip(cx, W / 2 / z, W - W / 2 / z); cy = np.clip(cy, H / 2 / z, H - H / 2 / z)
    im = cv2.warpAffine(im, np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); scale(im, vig, 34 * (1 - (t - Z["clang"]) / .25) if Z["clang"] <= t < Z["clang"] + .25 else 0.0)
    hud(im, t, p); finish(im, NOISE, fi * 173 % 701, fi * 311 % 701, OUT); return OUT.copy()


def hud(im, t, p):
    dark = p < 3.35
    def put(lines, size, x, y, a, align="l", s=1.0):
        if a > .01: sp = text(tuple(lines), dark, size, align); px = 40. if align == "l" else sp.shape[1] / 2; blit(im, sp, px, 40., x, y, 0., s, float(a), 0, 0., 0., 0.)
    win = lambda a, b: float(sm((t - a) / .22) * (1 - sm((t - b) / .3)))
    c, ph = phase(t); n = 0
    for q in C:
        if t >= q["imp"] + .12: n = q["k"]; ti = q["imp"] + .12
    if t < Z["bloom"] - .1 and n: e = 1 + .22 * math.exp(-(t - ti) * 9); a = win(C[0]["imp"] + .12, Z["bloom"] - .4); put([(f"{2 ** n}", False)], 130, 250, 92, a, "c", e); put([("PIECES", False)], 30, 250, 244, a, "c"); put([(f"BREAK {n} / 7", True)], 30, 250, 288, a, "c")
    if t > Z["bloom"]: m = int(np.searchsorted(BK["flt"], t)); a = win(Z["bloom"], Z["land"] - .1); put([(f"{m:,}", False)], 130, 250, 92, a, "c"); put([("BLOSSOMS", True)], 30, 250, 244, a, "c")
    A, B_ = C[0], C[1]
    put([("What if every", False), ("crack turned", False), ("to gold?", True)], 54, 1450, 100, win(.05, A["flo"] + .9)); put([("It breaks.", False), ("It heals.", True)], 54, 1450, 120, win(B_["imp"], B_["ok"]))
    put([("Look at", False), ("the cracks…", True)], 54, 1450, 120, win(C[4]["flo"], C[5]["sca"] + .6)); put([("Every crack", False), ("was a branch.", True)], 54, 1450, 120, win(Z["bloom"] - .1, Z["land"] - .1)); put([("Now it", False), ("can't break.", True)], 54, 1450, 120, win(Z["clang"] + 1.0, TEND + 1))


# ================= звук =================
def audio(path):
    import sound_packs as S; from scipy.signal import fftconvolve; SR = S.SR; N = int((TEND + 1.5) * SR); dry = np.zeros((N, 2)); wet = np.zeros((N, 2)); mus = np.zeros((N, 2)); rg = np.random.default_rng(4)      # mus — музыка: на ударах приглушается
    def add(s, t, g, x=0.0, w=.3, m=False):
        i = int(t * SR)
        if i < 0 or i >= N: return
        s = s[:N - i]; l, r = math.cos((x + 1) * math.pi / 4), math.sin((x + 1) * math.pi / 4); q = np.c_[s * l, s * r] * g; (mus if m else dry)[i:i + len(s)] += q * (1 + w * .5 if m else 1)
        if not m: wet[i:i + len(s)] += q * w
    tt = lambda d: np.arange(int(d * SR)) / SR
    def clink(f, tau, sd): t = tt(min(.6, tau * 6)); r = np.random.default_rng(sd); return sum(a * np.sin(2 * np.pi * f * m * t + r.uniform(0, 6)) * np.exp(-t / (tau * q)) for m, a, q in ((1, 1, 1), (1.62, .6, .7), (2.41, .4, .5), (3.3, .22, .3))) * np.clip(t / .0008, 0, 1) / 2
    def shatter(k):
        L = 2.6 if k == K else 1.3; t = tt(L); o = S._hp(rg.normal(0, 1, len(t)), 1800) * np.exp(-t / .028) * .55 + S._bp(rg.normal(0, 1, len(t)), 400, 1500) * np.exp(-t / .05) * .5 + np.sin(2 * np.pi * (70 * t + 3.2 * (1 - np.exp(-t / .03)))) * np.exp(-t / .11) * .9
        for j in range(14 + 8 * k):
            d = rg.exponential(.05 + .012 * k + (.28 if k == K else 0)); i = int(d * SR); s = clink(math.exp(rg.uniform(math.log(1700), math.log(7600))), rg.uniform(.02, .10), j)
            if i < len(o) - 10: s = s[:len(o) - i]; o[i:i + len(s)] += s * rg.uniform(.1, .32) * math.exp(-d * 1.2)
        return o / np.abs(o).max()
    def whoosh(d, up=True): t = tt(d); n = rg.normal(0, 1, len(t)); e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2; return S._bp(n, 300, 1400 if up else 900) * e
    def thud(g=1): t = tt(.35); return (np.sin(2 * np.pi * (58 * t + 2.2 * (1 - np.exp(-t / .025)))) * np.exp(-t / .09) + S._lp(rg.normal(0, 1, len(t)), 500) * np.exp(-t / .02) * .6) * g
    CH = [(50, 57, 62, 66), (47, 54, 59, 66), (43, 55, 59, 62), (45, 57, 61, 64), (47, 54, 62, 66), (43, 55, 62, 67), (50, 57, 62, 66)]; PEN = [62, 64, 66, 69, 71]; sc = lambda i: PEN[i % 5] + 12 * (i // 5)
    # подклад: тихие аккорды, на каждом заживлении — новый
    ed = [0.0] + [c["flo"] for c in C[1:]] + [TEND + 1.0]
    for j, ch in enumerate(CH):
        a, b = ed[j], ed[j + 1] + .9; t = tt(b - a); e = np.clip(t / 1.2, 0, 1) * np.clip((b - a - t) / 1.1, 0, 1)
        for m in ch:
            for det, x in ((-.05, -.5), (.05, .5)): f = S.hz(m + det); add((np.sin(2 * np.pi * f * t + m) + .25 * np.sin(4 * np.pi * f * t)) * e * (1 + .18 * np.sin(2 * np.pi * .21 * t + m)), a, .0085 * (1 + .06 * j), x, .7, True)
    for c in C:
        k = c["k"]; n = len(BK["pcs"][k]); add(shatter(k), c["imp"], .92 + .02 * k, 0, .30)
        h = sorted(BK["hits"][k - 1], key=lambda q: -q[2])[:26 + 6 * k]
        for j, (t, x, J) in enumerate(h): add(clink(np.clip(5200 / (1 + J ** .30 * .35), 1100, 4600) * rg.uniform(.85, 1.2), .05, j), t, .26 * min(1.0, (J / 9000) ** .4) + .03, np.clip((x - 960) / 900, -.9, .9), .35)
        sp = .52 if n > 2 else .2; T = GAT[k - 1]; od = np.sort(BK["order"][k]); add(whoosh(T), c["gat"], .05, 0, .3)
        for j, d in enumerate(od):                                                         # щёлк-щёлк: каждый осколок встал на место, нота выше
            t = c["gat"] + T * (d * sp + 1 - sp - .03); q = j / max(1, n - 1); add(clink(1300 * 2 ** (1.5 * q), .018, j), t, .42 / n ** .33, rg.uniform(-.5, .5), .2)
            if n <= 16 or j % (n // 16) == 0: add(S.marimba(sc(int(q * 9)) + 12), t, .12, 0, .3, True)
        m = [5, 6, 8, 9, 10, 11, 19][k - 1]; F = c["ok"] - c["flo"]                                      # золото течёт: арфа вверх
        for j in range(m): add(S.harp(sc(j + (k - 1) // 2)), c["flo"] + F * (j / m) ** .9, .12 + .04 * j / m, -.5 + j / m, .55, True); add(S.crystal(sc(j + (k - 1) // 2) + 12), c["flo"] + F * (j / m) ** .9 + .03, .03, .5 - j / m, .7, True)
        add(S.bowl(CH[k - 1][0] + 12), c["ok"], .085, 0, .6, True); add(S.bell(CH[k - 1][3] + 12), c["ok"], .05, 0, .7, True)
        t0 = c["land"]; add(whoosh(.3), t0 - JMP, .08, 0, .2); add(thud(), t0, .38, 0, .15); add(whoosh(.7), t0 + .02, .10, 0, .3)
    for j in range(11):                                                                    # цветение: удвоения 1 → 1024
        t = float(BK["flt"][min(NB - 1, 2 ** j - 1)]); [add(S.kalimba10(sc(j) + d), t + e, .15, x, .6, True) for d, e, x in ((0, 0, -.3), (12, .09, .3))]
        for _ in range(min(26, 2 ** j)): add(clink(rg.uniform(2400, 5200), .012, int(rg.integers(99))), t + rg.uniform(0, .3), .012, rg.uniform(-.8, .8), .5)
    T = Z["clang"]; t = tt(1.2); r = S._bp(rg.normal(0, 1, len(t)), 200, 900) * (t / 1.2) ** 3 * np.clip((1.2 - t) / .05, 0, 1); add(r, T - 1.25, .12, 0, .4)
    for m, g in ((62, .34), (69, .20), (74, .22), (78, .14), (86, .07)): add(S.bowl(m), T, g * .8, 0, .8); add(S.bell(m), T + .01, g * .6, 0, .8)
    add(thud(), T, .30); wv = tt(3.2); add(S._bp(rg.normal(0, 1, len(wv)), 1500, 5000) * np.exp(-wv / .9) * np.clip(wv / .15, 0, 1), T + .05, .035, 0, .6)
    for j, m in enumerate((74, 78, 81, 86, 90)): add(S.harp(m), T + 1.0 + .16 * j, .17, -.4 + .2 * j, .7)
    ir = rg.normal(0, 1, (int(2.2 * SR), 2)) * np.exp(-tt(2.2) / .5)[:, None]; ir = np.c_[S._lp(ir[:, 0], 5200), S._lp(ir[:, 1], 5200)]; ir /= np.sqrt((ir ** 2).sum(0))
    mw = np.c_[fftconvolve(mus[:, 0], ir[:, 0])[:N], fftconvolve(mus[:, 1], ir[:, 1])[:N]] * .32 + mus; ax = np.arange(N) / SR; dk = np.ones(N)
    for c in C: q = ax - c["imp"]; dk = np.minimum(dk, np.where(q < 0, 1 - .75 * np.clip(1 + q / .06, 0, 1), .25 + .75 * np.clip((q - .5) / 1.1, 0, 1)))
    q = ax - Z["land"]; dk = np.minimum(dk, np.where((q > 0) & (ax < T + 1.0), np.clip(1 - q / 1.2, .06, 1), 1.0))          # перед последним ударом — почти тишина
    o = .40 * mw * dk[:, None] + dry + np.c_[fftconvolve(wet[:, 0], ir[:, 0])[:N], fftconvolve(wet[:, 1], ir[:, 1])[:N]] * .8; o = np.tanh(o * 1.15); n = int(TEND * SR); o = o[:n]; f = int(.5 * SR); o[-f:] *= np.linspace(1, 0, f)[:, None]
    from scipy.io import wavfile; wavfile.write(path, SR, (o / max(1e-9, np.abs(o).max()) * .92 * 32767).astype(np.int16))


def warm(): frame(int((C[1]["flo"] + .3) * FPS)); statics()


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
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-i", out + ".wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-15.5:TP=-2:LRA=11,alimiter=limit=0.8:level=false", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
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
