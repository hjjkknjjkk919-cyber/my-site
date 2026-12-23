"""Набор для сцен s2d03: физика шаров (круг, стенки, гвозди), гладкие фигуры прямо в кадр, события для звука, командная строка сцен."""
import math, sys, time
import numpy as np
from numba import njit
from PIL import Image, ImageDraw
import s3_base as B
from s3_base import CX, CY, FPS, H, OUT, R, W

NOSEG = np.zeros((0, 5)); NOPIN = np.zeros((0, 3))


@njit(cache=True)
def pbd(P, V, r, on, st, n, h, gx, gy, cir, segs, pins, its, mx, cap, rest, damp, hits, nh, t, thr):
    """Подшаг: падение, шары не проходят друг сквозь друга, круг держит изнутри, отрезки (x1,y1,x2,y2,полутолщина) и гвозди твёрдые. hits: t,x,y,скорость,вид,номер."""
    Q = P[:n].copy(); rm = 0.0
    for i in range(n):
        if on[i]: V[i, 0] += gx * h; V[i, 1] += gy * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h; rm = max(rm, r[i])
    cell = 2 * rm * 1.02 + 1e-6; x0, y0 = -200.0, -400.0; nx, ny = int(2400 / cell) + 2, int(1900 / cell) + 2; head = np.full(nx * ny, -1); nxt = np.full(n, -1); K = np.zeros(n, np.int64); N = np.zeros((n, 2))
    gi = np.zeros(n, np.int64)
    for i in range(n):
        if on[i]: gi[i] = min(nx - 1, max(0, int((P[i, 0] - x0) / cell))) + nx * min(ny - 1, max(0, int((P[i, 1] - y0) / cell))); nxt[i] = head[gi[i]]; head[gi[i]] = i
    for it in range(its):
        for i in range(n):
            if not on[i]: continue
            cx, cy = gi[i] % nx, gi[i] // nx
            for yy in range(max(0, cy - 1), min(ny, cy + 2)):
                for xx in range(max(0, cx - 1), min(nx, cx + 2)):
                    j = head[xx + nx * yy]
                    while j >= 0:
                        if j > i:
                            dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; s = r[i] + r[j]; d2 = dx * dx + dy * dy
                            if d2 < s * s: d = math.sqrt(d2) + 1e-6; q = min(mx * rm, .5 * (s - d)) / d; P[i, 0] -= dx * q; P[i, 1] -= dy * q; P[j, 0] += dx * q; P[j, 1] += dy * q
                        j = nxt[j]
        for i in range(n):
            if not on[i]: continue
            if cir[2] > 0:
                dx, dy = P[i, 0] - cir[0], P[i, 1] - cir[1]; d = math.hypot(dx, dy); lim = cir[2] - r[i] - 1
                if d > lim: P[i, 0] = cir[0] + dx / d * lim; P[i, 1] = cir[1] + dy / d * lim; K[i] = 1; N[i, 0], N[i, 1] = -dx / d, -dy / d
            for k in range(len(segs)):
                ax, ay, bx, by, w = segs[k]; ex, ey = bx - ax, by - ay; u = ((P[i, 0] - ax) * ex + (P[i, 1] - ay) * ey) / (ex * ex + ey * ey); u = min(1.0, max(0.0, u)); dx, dy = P[i, 0] - ax - u * ex, P[i, 1] - ay - u * ey; d = math.hypot(dx, dy); lim = r[i] + w
                if d < lim and d > 1e-9: P[i, 0] += dx / d * (lim - d); P[i, 1] += dy / d * (lim - d); K[i] = 2; N[i, 0], N[i, 1] = dx / d, dy / d
            for k in range(len(pins)):
                dx, dy = P[i, 0] - pins[k, 0], P[i, 1] - pins[k, 1]; lim = r[i] + pins[k, 2]
                if abs(dx) < lim and abs(dy) < lim:
                    d = math.hypot(dx, dy)
                    if d < lim: P[i, 0] += dx / d * (lim - d); P[i, 1] += dy / d * (lim - d); K[i] = 3; N[i, 0], N[i, 1] = dx / d, dy / d
    for i in range(n):
        if not on[i]: continue
        vx, vy = V[i, 0], V[i, 1]; V[i, 0] = (P[i, 0] - Q[i, 0]) / h * damp; V[i, 1] = (P[i, 1] - Q[i, 1]) / h * damp; dx, dy = V[i, 0] - vx, V[i, 1] - vy; d = math.hypot(dx, dy)
        if d > cap and not K[i]: V[i, 0] = vx + dx / d * cap; V[i, 1] = vy + dy / d * cap
        s = math.hypot(V[i, 0], V[i, 1])
        if s > 1900: V[i, 0] *= 1900 / s; V[i, 1] *= 1900 / s
        if K[i]:
            vn = -(vx * N[i, 0] + vy * N[i, 1])
            if vn > thr:
                V[i, 0] += N[i, 0] * vn * rest; V[i, 1] += N[i, 1] * vn * rest
                if st[i] == 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, P[i, 0], P[i, 1], vn, K[i], i; nh += 1
            st[i] = 6
        elif st[i] > 0: st[i] -= 1
    return nh


@njit(cache=True)
def _c(d): return 0.0 if d <= -.5 else 1.0 if d >= .5 else d + .5


@njit(cache=True)
def _mix(dst, y, x, col, a):
    for c in range(3): dst[y, x, c] += (col[c] - dst[y, x, c]) * a


@njit(cache=True)
def line(dst, S, w, C, A):
    """Отрезки с круглыми концами: S (x1,y1,x2,y2), толщина w, цвета C, прозрачности A."""
    HH, WW = dst.shape[:2]
    for k in range(len(S)):
        ax, ay, bx, by = S[k]; hw = w[k] / 2; ex, ey = bx - ax, by - ay; q = ex * ex + ey * ey + 1e-9
        for y in range(max(0, int(min(ay, by) - hw - 1)), min(HH, int(max(ay, by) + hw + 2))):
            for x in range(max(0, int(min(ax, bx) - hw - 1)), min(WW, int(max(ax, bx) + hw + 2))):
                u = ((x + .5 - ax) * ex + (y + .5 - ay) * ey) / q; u = min(1.0, max(0.0, u)); a = _c(hw - math.hypot(x + .5 - ax - u * ex, y + .5 - ay - u * ey)) * A[k] * min(1.0, w[k])
                if a > 0: _mix(dst, y, x, C[k], a)


@njit(cache=True)
def glow(dst, S, rad, C, A):
    """Свечение вокруг отрезка (или точки): прибавка света, гаснет к краю."""
    HH, WW = dst.shape[:2]
    for k in range(len(S)):
        ax, ay, bx, by = S[k]; g = rad[k]; ex, ey = bx - ax, by - ay; q = ex * ex + ey * ey + 1e-9
        for y in range(max(0, int(min(ay, by) - g)), min(HH, int(max(ay, by) + g + 1))):
            for x in range(max(0, int(min(ax, bx) - g)), min(WW, int(max(ax, bx) + g + 1))):
                u = ((x + .5 - ax) * ex + (y + .5 - ay) * ey) / q; u = min(1.0, max(0.0, u)); d = math.hypot(x + .5 - ax - u * ex, y + .5 - ay - u * ey) / g
                if d < 1:
                    a = (1 - d) ** 2 * (1 - .5 * d) * A[k]
                    for c in range(3): dst[y, x, c] += C[k, c] * a


@njit(cache=True)
def hoop(dst, X, Y, r0, r1, C, A):
    """Кольца (r0 внутри, r1 снаружи); r0 = 0 — диск."""
    HH, WW = dst.shape[:2]
    for i in range(len(X)):
        x, y, q = X[i], Y[i], r1[i]
        for py in range(max(0, int(y - q - 1)), min(HH, int(y + q + 2))):
            for px in range(max(0, int(x - q - 1)), min(WW, int(x + q + 2))):
                d = math.hypot(px + .5 - x, py + .5 - y); a = _c(q - d) * (_c(d - r0[i]) if r0[i] > 0 else 1.0) * A[i]
                if a > 0: _mix(dst, py, px, C[i], a)


arr = lambda *v: np.array(v, float).reshape(1, -1)
def seg1(f, x1, y1, x2, y2, w, col, a=1.0): line(f, arr(x1, y1, x2, y2), np.array([float(w)]), arr(*col), np.array([float(a)]))
def glow1(f, x1, y1, x2, y2, rad, col, a=1.0): glow(f, arr(x1, y1, x2, y2), np.array([float(rad)]), arr(*col), np.array([float(a)]))
def hoop1(f, x, y, r0, r1, col, a=1.0): hoop(f, np.array([float(x)]), np.array([float(y)]), np.array([float(r0)]), np.array([float(r1)]), arr(*col), np.array([float(a)]))
def ball1(f, x, y, r, col): B.splat(f, np.array([float(x)]), np.array([float(y)]), np.array([float(r)]), np.asarray(col, np.float32).reshape(1, 3))


class Layer:
    """Рисунок PIL в двойном размере на часть кадра: with Layer(f, x0,y0,x1,y1) as d: d.poly(...)"""
    def __init__(s, f, x0, y0, x1, y1): s.f, s.x0, s.y0 = f, int(x0), int(y0); s.w, s.h = int(x1) - s.x0, int(y1) - s.y0; s.im = Image.new("RGBA", (s.w * 2, s.h * 2), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def __enter__(s): return s
    def __exit__(s, *a): B.over(s.f, B.premul(s.im, (s.w, s.h)), s.x0, s.y0)
    def p(s, pts): return [((x - s.x0) * 2, (y - s.y0) * 2) for x, y in pts]
    def poly(s, pts, fill=None, line=None, w=0):
        q = s.p(pts)
        if fill: s.d.polygon(q, fill=fill)
        if line: s.d.line(q + q[:2], fill=line, width=int(2 * w), joint="curve")
    def path(s, pts, col, w): s.d.line(s.p(pts), fill=col, width=int(2 * w), joint="curve")
    def text(s, x, y, t, size, col, rot=0, face=B.F2, anchor="mm"):
        ft = B.font(face, int(size * 2))
        if not rot: s.d.text(((x - s.x0) * 2, (y - s.y0) * 2), t, font=ft, fill=col, anchor=anchor); return
        k = int(ft.getlength(t) + size * 3); im = Image.new("RGBA", (k, k), (*col[:3], 0)); ImageDraw.Draw(im).text((k / 2, k / 2), t, font=ft, fill=col, anchor="mm"); im = im.rotate(rot, Image.BICUBIC); s.im.alpha_composite(im, (max(0, int((x - s.x0) * 2 - k / 2)), max(0, int((y - s.y0) * 2 - k / 2))))


def hud(no, rule, label):
    """Правило самым крупным шрифтом, какой помещается слева от круга."""
    for size in range(84, 40, -2):
        try: return B.Hud(f"{no:02d}", rule, label, size)
        except AssertionError: pass
    raise ValueError(rule)


w_, r_ = B.WHITE, B.RED
ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, x)))
def bumps(c):
    """Счётчик подпрыгивает, когда растёт."""
    c = np.asarray(c, float); hop = np.r_[0, np.diff(c) != 0]; b, o = 0, []
    for v in hop: b = min(1, b + .5) if v else b * .82; o.append(b)
    return o
def calm(c, k=4):
    """Быстрые цифры: не чаще раза в k кадров, итог точный."""
    v = np.array(c).copy(); last, lc = v[0], -9
    for i in range(1, len(v)):
        if c[i] != last and (i - lc >= k or i == len(v) - 1): last, lc = c[i], i
        v[i] = last
    v[-10:] = c[-1]; return v
def finale(f, u):
    """Развязка: фон мягко светлеет и гаснет (u — секунды после развязки)."""
    if u > 0: k = min(1, u / .10) * math.exp(-max(0, u - .10) / .38) * .30; f += (255 - f) * k


class Packed:
    """Хранит кадры переменной длины одним файлом."""
    def __init__(s, k): z = np.load(OUT / f"s{k:02d}.npz"); s.z = {q: z[q] for q in z.files}; s.n = int(s.z["n"]); s.off = np.r_[0, np.cumsum(s.z["m"])] if "m" in s.z else None; s.done = float(s.z["done"]); s.no = k
    def at(s, i, *names): a, b = s.off[i], s.off[i + 1]; return [s.z[q][a:b] for q in names]


def store(k, n, done, ev, m=None, **a):
    """ev: (t, вид, высота 0..1, x −1..1, сила 0..1)"""
    if m is not None: a["m"] = m
    ev = np.array(sorted(ev), float).reshape(-1, 5); np.savez(OUT / f"s{k:02d}.npz", n=n, done=done, ev=ev, **a); print(f"сцена {k}: {n / FPS:.1f} с, развязка {done:.2f}, событий {len(ev)}", {q: (v.shape if hasattr(v, 'shape') else v) for q, v in a.items() if q in ("last",)})


def main(SIMS, SCENES):
    OUT.mkdir(parents=True, exist_ok=True); k, c = int(sys.argv[1]), sys.argv[2]; t0 = time.time()
    if c == "sim": SIMS[k](*map(float, sys.argv[3:]))
    if c == "sheet":
        S = SCENES[k](); ts = [float(v) for v in sys.argv[3:]] or list(np.linspace(.3, S.n / FPS - .1, 12)); im = Image.new("RGB", (1920, 270 * math.ceil(len(ts) / 4)))
        for a, t in enumerate(ts): im.paste(Image.fromarray(np.clip(S.frame(min(S.n - 1, int(t * FPS))), 0, 255).astype(np.uint8)).resize((480, 270), Image.LANCZOS), (a % 4 * 480, a // 4 * 270))
        im.save(OUT / f"s{k:02d}_sheet.jpg", quality=80); print("длина", S.n / FPS)
    if c == "render": S = SCENES[k](); B.render(S, OUT / f"s{k:02d}_master.mp4", S.n)
    print(k, c, round(time.time() - t0, 1), "с")
