"""Каркас чистых сцен s2d04, №5–№24 (план — S2D04_PLAN.md): белый круг, надпись, средний счётчик, запись кадров, лист сравнения с примером, командная строка.
Сцена — это sim() → out/s2d04/sNN.npz и класс от Fast с draw(f, i, t).   python3 s4_<сцена>.py sim | sheet [сек…] | ref <видео или .mhtml примера> | check | render"""
import io, math, subprocess, sys, time
from functools import lru_cache
import numpy as np
from numba import njit
from PIL import Image
import s3_base as B
from s3_base import FPS, H, HERE, RED, W, WHITE, YELLOW, hue_rgb, over, splat, text
from s4_kit import counter, ease, sheet

OUT = HERE / "out" / "s2d04"; CX, CY, RI = 1235.0, 540.0, 490.0; CC = np.array([CX, CY])


@njit(cache=True)
def cl(v): return 0.0 if v < 0 else 1.0 if v > 1 else v


@njit(cache=True)
def mixp(dst, y, x, r, g, b, a):
    if a > 0: dst[y, x, 0] += (r - dst[y, x, 0]) * a; dst[y, x, 1] += (g - dst[y, x, 1]) * a; dst[y, x, 2] += (b - dst[y, x, 2]) * a


@njit(cache=True)
def circle(dst, cx, cy, r, w, c, a=1.0, glow=.20, gw=22.0, back=0.0):
    """Белый круг: толщина w наружу от r, слабое свечение; back — насколько закрыть чёрным то, что внутри."""
    e = r + w + gw + 1
    for y in range(max(0, int(cy - e)), min(dst.shape[0], int(cy + e) + 1)):
        for x in range(max(0, int(cx - e)), min(dst.shape[1], int(cx + e) + 1)):
            d = math.hypot(x + .5 - cx, y + .5 - cy) - r
            if d > w + gw: continue
            if back and d < 1: mixp(dst, y, x, 0, 0, 0, back * cl(.5 - d))
            if d > -1: mixp(dst, y, x, c[0], c[1], c[2], a * (cl(d + .5) * cl(w - d + .5) + (glow * (1 - (d - w) / gw) ** 2 if d > w else 0.0)))


@njit(cache=True)
def disc(dst, X, Y, r0, r1, C, A):
    """Диски (r0 = 0) и кольца с гладким краем."""
    for i in range(len(X)):
        x, y, q = X[i], Y[i], r1[i]
        for py in range(max(0, int(y - q - 1)), min(dst.shape[0], int(y + q + 2))):
            for px in range(max(0, int(x - q - 1)), min(dst.shape[1], int(x + q + 2))):
                d = math.hypot(px + .5 - x, py + .5 - y); a = cl(q - d + .5) * (cl(d - r0[i] + .5) if r0[i] > 0 else 1.0) * A[i]
                if a > 0: mixp(dst, py, px, C[i, 0], C[i, 1], C[i, 2], a)


@njit(cache=True)
def shine(dst, x, y, r, c, a):
    """Мягкий свет вокруг точки (прибавляется)."""
    for py in range(max(0, int(y - r)), min(dst.shape[0], int(y + r) + 1)):
        for px in range(max(0, int(x - r)), min(dst.shape[1], int(x + r) + 1)):
            d = math.hypot(px + .5 - x, py + .5 - y) / r
            if d < 1:
                k = (1 - d) ** 2 * (1 - .5 * d) * a
                for q in range(3): dst[py, px, q] += c[q] * k


@njit(cache=True)
def fill(dst, P, ends, c0, c1, a=1.0, sub=6):
    """Многоугольник (или несколько контуров: дырки по чётности) с гладким краем; цвет от c0 сверху к c1 снизу."""
    N = len(P); ya, yb = P[:, 1].min(), P[:, 1].max(); xa, xb = P[:, 0].min(), P[:, 0].max(); y0, y1 = max(0, int(math.floor(ya))), min(dst.shape[0], int(math.ceil(yb)) + 1); x0, x1 = max(0, int(math.floor(xa))), min(dst.shape[1], int(math.ceil(xb)) + 1)
    if x1 <= x0 or y1 <= y0: return
    nx = np.empty(N, np.int64); s = 0
    for e in ends:
        for i in range(s, e): nx[i] = i + 1 if i + 1 < e else s
        s = e
    cov = np.zeros(x1 - x0 + 1); X = np.empty(256)
    for y in range(y0, y1):
        cov[:] = 0; some = False
        for q in range(sub):
            yy = y + (q + .5) / sub; m = 0
            for i in range(N):
                u, v = P[i, 1], P[nx[i], 1]
                if (u <= yy) != (v <= yy) and m < 256: X[m] = P[i, 0] + (yy - u) / (v - u) * (P[nx[i], 0] - P[i, 0]); m += 1
            if m < 2: continue
            Z = np.sort(X[:m]); some = True
            for k in range(0, m - 1, 2):
                a0, a1 = max(Z[k] - x0, 0.0), min(Z[k + 1] - x0, float(x1 - x0))
                if a1 <= a0: continue
                i0, i1 = int(a0), int(a1)
                if i0 == i1: cov[i0] += (a1 - a0) / sub
                else:
                    cov[i0] += (i0 + 1 - a0) / sub; cov[i1] += (a1 - i1) / sub
                    for x in range(i0 + 1, i1): cov[x] += 1.0 / sub
        if some:
            t = (y - ya) / max(1e-6, yb - ya); r, g, b = c0[0] + (c1[0] - c0[0]) * t, c0[1] + (c1[1] - c0[1]) * t, c0[2] + (c1[2] - c0[2]) * t
            for x in range(x1 - x0):
                if cov[x] > 0: mixp(dst, y, x + x0, r, g, b, min(1.0, cov[x]) * a)


def shape(f, P, col, col2=None, a=1.0, ends=None): P = np.asarray(P, float); fill(f, P, np.array(ends if ends is not None else [len(P)]), np.array(col, float), np.array(col2 if col2 is not None else col, float), float(a))
def one(*v): return np.array(v, float).reshape(1, -1)
def dot(f, x, y, r, col, a=1.0, r0=0.0): disc(f, np.array([float(x)]), np.array([float(y)]), np.array([float(r0)]), np.array([float(r)]), one(*col), np.array([float(a)]))
def ball(f, x, y, r, col): splat(f, np.array([float(x)]), np.array([float(y)]), np.array([float(r)]), np.asarray(col, np.float32).reshape(1, 3))


def broken(f, u, seed=1, n=26, col=WHITE, push=620.0, up=240.0, g=1900.0, r=RI, w=8.0, a=1.0):
    """Круг лопнул: дуги разлетаются, крутятся и падают; u — сколько секунд прошло."""
    q = np.random.default_rng(seed); c = np.sort((np.arange(n) + q.uniform(-.32, .32, n)) * 2 * np.pi / n); e = np.r_[c[1:], c[0] + 2 * np.pi]
    for k in range(n):
        b = np.linspace(c[k] + .006, e[k] - .006, 9); m = (c[k] + e[k]) / 2; v = push * q.uniform(.55, 1.35); x, y = CX + r * math.cos(m) + v * math.cos(m) * u, CY + r * math.sin(m) + v * math.sin(m) * u - up * q.uniform(.4, 1.6) * u + g * u * u / 2; t = q.uniform(-7, 7) * u
        L = np.r_[np.c_[(r + w) * np.cos(b), (r + w) * np.sin(b)], np.c_[r * np.cos(b[::-1]), r * np.sin(b[::-1])]] - (r * math.cos(m), r * math.sin(m)); shape(f, np.c_[x + L[:, 0] * math.cos(t) - L[:, 1] * math.sin(t), y + L[:, 0] * math.sin(t) + L[:, 1] * math.cos(t)], col, a=a)


@njit(cache=True)
def rbox(dst, cx, cy, hw, hh, rad, c0, c1, a=1.0, edge=0.0, ce=None, soft=.5):
    """Прямоугольник со скруглёнными углами: цвет от c0 сверху к c1 снизу, рамка edge внутрь цветом ce."""
    for y in range(max(0, int(cy - hh - 1)), min(dst.shape[0], int(cy + hh + 2))):
        k = cl((y + .5 - cy + hh) / (2 * hh)); r, g, b = c0[0] + (c1[0] - c0[0]) * k, c0[1] + (c1[1] - c0[1]) * k, c0[2] + (c1[2] - c0[2]) * k
        for x in range(max(0, int(cx - hw - 1)), min(dst.shape[1], int(cx + hw + 2))):
            qx, qy = abs(x + .5 - cx) - hw + rad, abs(y + .5 - cy) - hh + rad; d = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - rad; v = cl(.5 - d) if soft == .5 else cl(.5 - d / (2 * soft))
            if v <= 0: continue
            if edge > 0: e = cl(d + edge + .5); mixp(dst, y, x, r + (ce[0] - r) * e, g + (ce[1] - g) * e, b + (ce[2] - b) * e, v * a)
            else: mixp(dst, y, x, r, g, b, v * a)


def box(f, cx, cy, hw, hh, rad, col, col2=None, a=1.0, edge=0.0, ce=WHITE): rbox(f, float(cx), float(cy), float(hw), float(hh), float(rad), np.array(col, float), np.array(col2 if col2 is not None else col, float), float(a), float(edge), np.array(ce, float))


@njit(cache=True)
def chip(dst, X, Y, A, S, C, K):
    """Осколки — треугольники с гладким краем."""
    for i in range(len(X)):
        px = np.array([X[i] + S[i] * math.cos(A[i]), X[i] + S[i] * .62 * math.cos(A[i] + 2.3), X[i] + S[i] * .5 * math.cos(A[i] - 2.0)]); py = np.array([Y[i] + S[i] * math.sin(A[i]), Y[i] + S[i] * .62 * math.sin(A[i] + 2.3), Y[i] + S[i] * .5 * math.sin(A[i] - 2.0)])
        for y in range(max(0, int(py.min()) - 1), min(dst.shape[0], int(py.max()) + 2)):
            for x in range(max(0, int(px.min()) - 1), min(dst.shape[1], int(px.max()) + 2)):
                m = 9.0
                for q in range(3):
                    w = (q + 1) % 3; ex, ey = px[w] - px[q], py[w] - py[q]; m = min(m, ((x + .5 - px[q]) * -ey + (y + .5 - py[q]) * ex) / (math.hypot(ex, ey) + 1e-9))
                a = cl(m + .5) * K[i]
                if a > 0: mixp(dst, y, x, C[i, 0], C[i, 1], C[i, 2], a)


@njit(cache=True)
def aura(dst, cx, cy, hw, hh, rad, a, gw):
    """Слабое белое свечение снаружи скруглённой рамки."""
    for y in range(max(0, int(cy - hh - gw - 1)), min(dst.shape[0], int(cy + hh + gw + 2))):
        for x in range(max(0, int(cx - hw - gw - 1)), min(dst.shape[1], int(cx + hw + gw + 2))):
            qx, qy = abs(x + .5 - cx) - hw + rad, abs(y + .5 - cy) - hh + rad; d = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - rad
            if -.5 < d < gw: mixp(dst, y, x, 255, 255, 255, a * (1 - max(0.0, d) / gw) ** 2)


@njit(cache=True)
def near(P, R, on, n, mg=.30):
    """Пары шаров, которые могут столкнуться за подшаг."""
    rm = 0.0
    for i in range(n):
        if on[i]: rm = max(rm, R[i])
    I, J, M = np.empty(n * 12 + 64, np.int32), np.empty(n * 12 + 64, np.int32), 0
    if rm == 0: return I[:0], J[:0], rm
    cell = 2 * rm * 1.02 + mg * rm; x0, y0 = -300.0, -1200.0; nx, ny = int(2600 / cell) + 2, int(3000 / cell) + 2; head = np.full(nx * ny, -1); nxt = np.full(n, -1); gi = np.zeros(n, np.int64)
    for i in range(n):
        if on[i]: gi[i] = min(nx - 1, max(0, int((P[i, 0] - x0) / cell))) + nx * min(ny - 1, max(0, int((P[i, 1] - y0) / cell))); nxt[i] = head[gi[i]]; head[gi[i]] = i
    for i in range(n):
        if not on[i]: continue
        cx, cy = gi[i] % nx, gi[i] // nx
        for yy in range(max(0, cy - 1), min(ny, cy + 2)):
            for xx in range(max(0, cx - 1), min(nx, cx + 2)):
                j = head[xx + nx * yy]
                while j >= 0:
                    if j > i:
                        dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = R[i] + R[j] + mg * rm
                        if dx * dx + dy * dy < s * s and M < len(I): I[M] = i; J[M] = j; M += 1
                    j = nxt[j]
    return I[:M], J[:M], rm


@njit(cache=True)
def push(P, R, I, J, mx, W_):
    """Один проход: шары не проходят друг сквозь друга; W_ — подвижность (0 — стоит намертво)."""
    for m in range(len(I)):
        i, j = I[m], J[m]; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = R[i] + R[j]; d2 = dx * dx + dy * dy; w = W_[i] + W_[j]
        if d2 < s * s and w > 0: d = math.sqrt(d2) + 1e-6; q = min(mx, s - d) / d / w; P[i, 0] -= dx * q * W_[i]; P[i, 1] -= dy * q * W_[i]; P[j, 0] += dx * q * W_[j]; P[j, 1] += dy * q * W_[j]


@njit(cache=True)
def settle(P, V, Q, K, N, on, st, n, h, damp, rest, far, cap, top, hits, nh, t, thr):
    """Скорости по итогам подшага, отскок от стенок (N — нормаль, K — вид стенки) и запись ударов: t, x, y, скорость, вид, номер."""
    for i in range(n):
        if not on[i]: continue
        dx, dy = P[i, 0] - Q[i, 0], P[i, 1] - Q[i, 1]; d = math.hypot(dx, dy)
        if d > far: P[i, 0] = Q[i, 0] + dx / d * far; P[i, 1] = Q[i, 1] + dy / d * far
        vx, vy = V[i, 0], V[i, 1]; V[i, 0] = (P[i, 0] - Q[i, 0]) / h * damp; V[i, 1] = (P[i, 1] - Q[i, 1]) / h * damp; dx, dy = V[i, 0] - vx, V[i, 1] - vy; d = math.hypot(dx, dy)
        if d > cap: V[i, 0] = vx + dx / d * cap; V[i, 1] = vy + dy / d * cap
        s = math.hypot(V[i, 0], V[i, 1])
        if s > top: V[i, 0] *= top / s; V[i, 1] *= top / s
        if K[i]:
            vn = -(vx * N[i, 0] + vy * N[i, 1])
            if vn > thr:
                V[i, 0] += N[i, 0] * vn * rest; V[i, 1] += N[i, 1] * vn * rest
                if st[i] == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], vn, K[i], i; nh += 1
            st[i] = 8
        elif st[i] > 0: st[i] -= 1
    return nh


def wobble(c, k=6):
    """Сколько раз число на экране дёрнулось туда-обратно за k кадров (проверка живых счётчиков: Луна, 29.12.2026, — 158 раз)."""
    d = np.sign(np.diff(np.round(np.asarray(c, float)))); i = np.nonzero(d)[0]; return int(((d[i[1:]] != d[i[:-1]]) & (i[1:] - i[:-1] <= k)).sum())


class Rec:
    """Запись: толпа переменной длины (shot) и любые ряды по кадрам."""
    def __init__(s): s.F = []; s.rows = []
    def shot(s, P=None, R=None, on=None, **k):
        if P is not None: i = np.where(on)[0]; s.F.append((P[i].astype(np.float32), R[i].astype(np.float32), i.astype(np.int32)))
        s.rows.append(k)
    def save(s, no, **a):
        rows = {k: np.array([q[k] for q in s.rows], float) for k in s.rows[0]}
        if s.F: rows.update(P=np.concatenate([q[0] for q in s.F]), R=np.concatenate([q[1] for q in s.F]), I=np.concatenate([q[2] for q in s.F]), m=[len(q[0]) for q in s.F])
        if "cnt" in rows: w = wobble(rows["cnt"]); assert w <= 12, f"счётчик дрожит: {w} раз число вернулось назад быстрее чем за 0,1 с — считать событие только «насовсем» или взять медиану за 25 кадров"
        OUT.mkdir(parents=True, exist_ok=True); np.savez(OUT / f"s{no:02d}.npz", **rows, **a); print(f"№{no}: кадров {len(s.rows)} = {len(s.rows) / FPS:.2f} с")


@lru_cache(512)
def digits(v, size, col=YELLOW): return text(v, B.F2, size, col)


class Fast:
    """NO — номер, ROWS — надпись (строки из кусков), LABEL — подпись счётчика, END — (миг, слова) развязки или None."""
    NO = 0; ROWS = []; LABEL = "BALLS"; SIZE = 78; EVERY = 4; OPEN = False; gone = 0.0; fmt = staticmethod(lambda v: f"{v:,}")

    def __init__(s):
        z = np.load(OUT / f"s{s.NO:02d}.npz"); s.z = {k: z[k] for k in z.files}; c = s.z["cnt"]; s.n = len(c); s.off = np.r_[0, np.cumsum(s.z["m"].astype(int))] if "m" in s.z else None; s.end = None
        for size in range(s.SIZE, 44, -2):
            try: s.hud = B.Hud(f"{s.NO:02d}", s.ROWS, label=s.LABEL, size=size, dig=B.MID); break
            except AssertionError: pass
        s.show, s.bump = counter(np.round(c), s.EVERY); s.hx = 745; s.hb = s.hud.bg[:, :s.hx]; s.hm = s.hb.max(2, keepdims=True) / 255; s.setup()

    def setup(s): pass
    def at(s, i): a, b = s.off[i], s.off[i + 1]; return s.z["P"][a:b].astype(float), s.z["R"][a:b].astype(float), s.z["I"][a:b]
    def last(s, t, word): s.end = (t, text(word, B.F1, 54, RED))

    def panel(s, f, i, t):
        k = 1.0 if s.OPEN else ease((t - .10) / .14)
        if k <= 0: return f
        f[:, :s.hx] = f[:, :s.hx] * (1 - s.hm * k) + s.hb * k; b = s.bump[i]; v = s.fmt(int(s.show[i])); a = digits(v, int(B.MID + 2 * round(B.MID * .061 * b))); q = digits(v, B.MID).shape[0]; over(f, a * np.float32(k), s.hud.x, int(s.hud.cy + (q - a.shape[0]) * .5))
        if s.end and t > s.end[0]: e = min(1.0, (t - s.end[0]) / .12); over(f, s.end[1] * np.float32(e), s.hud.x, int(s.hud.cy + B.MID + 34 + 14 * (1 - e) ** 2))
        return f

    def frame(s, i, base=None): f = np.zeros((H, W, 3), np.float32) if base is None else base; s.draw(f, i, i / FPS); return s.panel(f, i, i / FPS)


def refimg(src, t, dur=None):
    """Кадр примера: из видео или из сохранённой раскадровки .mhtml (плитки 320×180 или 160×90, раз в ≈5 с)."""
    if "*" in str(src): import glob; F = sorted(glob.glob(str(src))); return Image.open(F[min(len(F) - 1, int(t))]).convert("RGB")      # от примера остались только кадры: t — номер кадра
    if str(src).endswith(".mhtml"): F = story(str(src)); return F[min(len(F) - 1, max(0, int(round(t / (dur / len(F))))))]
    q = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(src), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout; return Image.open(io.BytesIO(q)).convert("RGB")


@lru_cache(4)
def story(path):
    import email
    I = [Image.open(io.BytesIO(q.get_payload(decode=True))).convert("RGB") for q in email.message_from_bytes(open(path, "rb").read()).walk() if q.get_content_type().startswith("image/")]; a = I[0]; w, h = (320, 180) if a.width % 320 == 0 and a.height % 180 == 0 and 900 <= a.width <= 960 else (160, 90); return [s.crop((x, y, x + w, y + h)) for s in I for y in range(0, s.height - h + 1, h) for x in range(0, s.width - w + 1, w)]


def compare(S, src, pairs, tag, dur=None):
    """Лист сравнения: слева кадр примера, справа наш на той же стадии (без него замок refgate не пускает рендер)."""
    r = []
    for u, t in pairs: o = np.clip(S.frame(min(S.n - 1, int(t * FPS))), 0, 255).astype(np.uint8); r.append(np.hstack([np.asarray(v.convert("RGB").resize((420, 236), Image.LANCZOS)) for v in (refimg(src, u, dur), Image.fromarray(o))]))
    r += [np.zeros_like(r[0])] * (len(r) % 2); k = len(r) // 2; p = HERE / "out" / "refcheck" / f"{tag}_sheet.jpg"; p.parent.mkdir(parents=True, exist_ok=True); im = Image.fromarray(np.hstack([np.vstack(r[:k]), np.vstack(r[k:])])); im.resize((1200, round(1200 * im.height / im.width)), Image.LANCZOS).save(p, quality=80); print(p)


def smooth(S, lim=100.0):
    """Ни один шар не прыгает между кадрами."""
    if S.off is None: return
    N = int(S.z["I"].max()) + 1 if "I" in S.z else 4096; old = np.full((N, 2), np.nan); bad, top = [], 0.0
    for i in range(S.n):
        p, _, j = S.at(i); X = np.full((N, 2), np.nan); X[j] = p; d = np.hypot(*(X - old).T); ok = np.isfinite(d)
        if ok.any(): m = float(d[ok].max()); top = max(top, m); (m > lim) and bad.append((round(i / FPS, 2), int((d[ok] > lim).sum()), round(m)))
        old = X
    print("наибольший сдвиг за кадр", round(top), "прыжки:", bad[:12])


def begin(p, name, need=20.0):
    """Первая секунда готовой сцены: сколько экрана закрыто. С почти пустого начала уходят в 1,6 раза быстрее (замер 31.12), поэтому сцена узнаёт об этом сразу после рендера, а не при склейке."""
    import keep
    v = keep.first(str(p), 0.0); print(f"{name}: в первую секунду закрыто {v:.0f} % экрана", "" if v >= need else f"← МАЛО, нужно {need:.0f} %: крупнее первый предмет")


def main(spec, sim, Scene, pairs, file, dur=None):
    from rep import dead                                                             # комментарий в середине длинной строки выключает её хвост (пять раз): сцена с таким файлом не запускается
    hid = dead(file); assert not hid, ("за комментарием спрятан код", file, hid)
    c = sys.argv[1]; t0 = time.time(); OUT.mkdir(parents=True, exist_ok=True); name = f"s{Scene.NO:02d}" if Scene else ""
    if c == "sim": sim(*map(float, sys.argv[2:]))
    if c == "sheet": S = Scene(); ts = [float(v) for v in sys.argv[2:]]; sheet(S, ts or np.linspace(0, S.n / FPS - .05, 20), OUT / f"{name}_sheet.jpg", 4 if len(ts) != 1 else 1, 300 if len(ts) != 1 else 1200)
    if c == "ref": compare(Scene(), sys.argv[2], pairs, spec["tag"], dur)
    if c == "check": smooth(Scene())
    if c == "render": import refgate; refgate.check(spec, file); S = Scene(); B.render(S, OUT / f"{name}_master.mp4", S.n); subprocess.run([sys.executable, str(HERE / "still_ends.py"), str(OUT), name]); begin(OUT / f"{name}_master.mp4", name)      # не замерла ли последняя секунда, не пустая ли первая
    print(c, round(time.time() - t0, 1), "с")
