"""s2d04 №6 «Змея»: каждый удар — змея длиннее; заполнит ли круг. Откуда: «Цветок из Марио» R8zJs5A8s4Y, 6-я механика, 2:29–2:59 (та же есть в «Лазерном мече», 7:27–7:53).
С кадров снято: голова летит с тяжестью ≈ 4 радиуса/с², скорость ≈ 2,7–3 радиуса/с, отскакивает от круга и от собственного тела; тело — бусины, лежат твёрдо; дуги ложатся слоями снизу вверх;
последние секунды голова носится по пустотам и забивает их (у «Меча» 1 032 → 1 808 за 4 с). Своё: чётки с бледной бусиной через пять, надпись, звук чёток; полный круг достаётся следующей сцене — её шар его расчищает."""
import math
import numpy as np
from numba import njit
from s4_fast import *

SPEC = dict(tag="s4_06", ref="scratchpad/refv/R8zJs5A8s4Y")
RB, RH = 12.0, 16.0; STEP = 18.0; GV = 1980.0 * 1.15; V1 = 1120.0; CELL = 26.0; NG = 42; X0, Y0 = CX - NG * CELL / 2, CY - NG * CELL / 2; NB = 2200; TB = 13.2; TAIL = .95


@njit(cache=True)
def put(grid, cnt, B, k):
    i, j = int((B[k, 0] - X0) / CELL), int((B[k, 1] - Y0) / CELL); c = cnt[j, i]
    if c < 12: grid[j, i, c] = k; cnt[j, i] = c + 1


@njit(cache=True)
def close(grid, cnt, B, lo, hi, x, y, r):
    """Ближайшая бусина тела (номера lo…hi) ближе r: номер и расстояние."""
    i, j = int((x - X0) / CELL), int((y - Y0) / CELL); best, bd = -1, r; w = int(r / CELL) + 1
    for b in range(max(0, j - w), min(NG, j + w + 1)):
        for a in range(max(0, i - w), min(NG, i + w + 1)):
            for c in range(cnt[b, a]):
                k = grid[b, a, c]
                if lo <= k < hi:
                    d = math.hypot(B[k, 0] - x, B[k, 1] - y)
                    if d < bd: bd = d; best = k
    return best, bd


@njit(cache=True)
def fly(ang, x0, y0, T, B, head, state, hits):
    """Полёт: возвращает число бусин, ударов и миг, когда застряла (или T)."""
    grid = np.full((NG, NG, 12), -1, np.int32); cnt = np.zeros((NG, NG), np.int32); x, y = x0, y0; vx, vy = V1 * math.cos(ang), V1 * math.sin(ang); n = 0; s = 0.0; nh = 0; L = 9.0; h = 1 / 60 / 16; hot = 0; fr = 0; stuck = T; lastx, lasty, lastt = x, y, 0.0; near_ = 0
    B[0, 0], B[0, 1] = x, y; put(grid, cnt, B, 0); n = 1
    for q in range(int(T * 960)):
        t = q * h
        if q % 16 == 0: head[fr, 0], head[fr, 1], head[fr, 2], head[fr, 3] = x, y, vx, vy; state[fr, 0] = n; state[fr, 1] = min(L, n); state[fr, 2] = nh; fr += 1
        vy += GV * h; dx, dy = vx * h, vy * h; x += dx; y += dy; s += math.hypot(dx, dy); hit = False; nx = ny = 0.0
        d = math.hypot(x - CX, y - CY)
        if d > RI - RH: nx, ny = -(x - CX) / d, -(y - CY) / d; x += nx * (d - RI + RH); y += ny * (d - RI + RH); hit = True; kind = 1
        lo = max(0, n - int(L)); k, bd = close(grid, cnt, B, lo, n - 4, x, y, RH + RB * .86)
        if k >= 0 and bd > 1e-6: nx, ny = (x - B[k, 0]) / bd, (y - B[k, 1]) / bd; x += nx * (RH + RB * .86 - bd); y += ny * (RH + RB * .86 - bd); hit = True; kind = 2
        if hit:
            b = vx * nx + vy * ny
            if b < 0:
                vx -= 2 * b * nx; vy -= 2 * b * ny; v = math.hypot(vx, vy); w = max(.90 * v, V1 * .80); w = min(w, V1 * 1.25); vx *= w / v; vy *= w / v
                if hot <= 0 and nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4], hits[nh, 5] = t, x, y, -b, kind, n; nh += 1; L += 6 if nh < 5 else 9 if nh < 10 else 16
                hot = 24
        hot -= 1
        while s >= STEP and n < NB:
            s -= STEP; v = math.hypot(vx, vy); B[n, 0], B[n, 1] = x - vx / v * s, y - vy / v * s; put(grid, cnt, B, n); n += 1
        if math.hypot(x - lastx, y - lasty) > 90: lastx, lasty, lastt = x, y, t
        if t - lastt > .55 and stuck == T: stuck = t; break
    return n, nh, fr, stuck, x, y


def layers(B, n):
    """Насколько ровно легло: доля клеток круга, до которых от тела не дальше 60 точек, и высота кучи."""
    g = np.mgrid[CX - 470:CX + 471:20, CY - 470:CY + 471:20].reshape(2, -1).T; g = g[np.hypot(*(g - CC).T) < 470]; d = np.sqrt(((g[:, None] - B[None, :n]) ** 2).sum(2)).min(1); return float((d < 60).mean()), float(np.percentile(B[:n, 1], 4))


def start(k): r = np.random.default_rng(int(k)); return r.uniform(0, 2 * math.pi), CX + r.uniform(-160, 160), CY - r.uniform(0, 200)


def one_try(k):
    B = np.zeros((NB, 2)); head = np.zeros((2000, 4)); st = np.zeros((2000, 3)); hits = np.zeros((4000, 6)); n, nh, fr, stuck, *_ = fly(*start(k), TB, B, head, st, hits)
    if stuck < TB: return None
    c, top = layers(B, n); early = np.searchsorted(st[:fr, 2], 5) / 60; return round(float(c - max(0, top - (CY - 380)) / 500 - .10 * max(0, early - 1.6)), 3), round(c, 3), round(top), n, nh, round(early, 2), k


def search(N=8000):
    """Запуск, где слои ложатся ровно и голова не застревает (зерно — номер запуска: полёт хаотичный, округлять нельзя)."""
    from multiprocessing import Pool
    with Pool(4) as p: r = [q for q in p.map(one_try, range(int(N)), 50) if q]
    r.sort(reverse=True); print(len(r), "без застреваний"); [print(q) for q in r[:6]]


SEED = 8122                                                                    # найдено search


def sim(cap=0):
    B = np.zeros((NB, 2)); head = np.zeros((2000, 4)); st = np.zeros((2000, 3)); hits = np.zeros((4000, 6)); n, nh, fr, stuck, x, y = fly(*start(SEED), TB, B, head, st, hits); H_ = [tuple(q) for q in head[:fr]]; S_ = [tuple(q) for q in st[:fr]]; hits = list(hits[:nh]); assert stuck == TB
    g = np.mgrid[CX - 486:CX + 487:4, CY - 486:CY + 487:4].reshape(2, -1).T.astype(float); g = g[np.hypot(*(g - CC).T) < RI - RB + 1]; d = np.sqrt(np.min([((g[:, None] - B[None, a:a + 100]) ** 2).sum(2).min(1) for a in range(0, n, 100)], 0)); gap = 1.62 * RB; p = np.array([x, y]); v = head[fr - 1, 2:4] / np.hypot(*head[fr - 1, 2:4]); s = 0.0; t = fr / 60; pace = 1300.0; NN = n; fast = []
    while True:                                                                 # пустоты: голова мчится к ближайшей по ходу и забивает её
        h = d > gap
        if not h.any() or n >= NB - 2: break
        c = np.where(h)[0]; w = g[c] - p; l = np.hypot(*w.T) + 1e-6; cost = l * (1.45 - .45 * (w @ v) / l) - .25 * np.minimum(d[c], 30); k = c[np.argmin(cost)]; q = g[k]; l = float(np.hypot(*(q - p)))
        fast.append((l, q[0], q[1])); v = (q - p) / max(l, 1e-6); p = q.copy(); B[n] = q; n += 1; d = np.minimum(d, np.hypot(*(g - q).T))
    P = B[NN:n]; l = np.array([max(14, q[0]) for q in fast]); m = len(P); u = np.cumsum(l) / l.sum(); TT = 4.9; tm = TT * np.interp(u, np.linspace(0, 1, 50), np.linspace(0, 1, 50) ** .80)      # разгоняется к концу
    X = np.r_[[head[fr - 1, :2]], P]; tt = np.r_[0, tm]; f = 1
    while f / 60 < tt[-1]: k = np.searchsorted(tt, f / 60) - 1; a = (f / 60 - tt[k]) / max(1e-6, tt[k + 1] - tt[k]); q = X[k] + (X[k + 1] - X[k]) * a; w = X[k + 1] - X[k]; H_.append((*q, *w)); S_.append((NN + k, NN + k, nh)); f += 1
    done = len(H_) / 60
    for _ in range(int(TAIL * 60)): H_.append((*X[-1], 1, 0)); S_.append((n, n, nh))
    S_ = np.array(S_); H_ = np.array(H_); born = np.r_[np.interp(np.arange(NN), S_[:fr, 0], np.arange(fr) / 60), fr / 60 + tm]; OUT.mkdir(parents=True, exist_ok=True); np.savez(OUT / "s06.npz", B=B[:n], head=H_, laid=S_[:, 0], cnt=S_[:, 1], hits=np.array(hits), born=born, done=done, tb=fr / 60, NN=NN); print("бусин", NN, "→", n, "ударов", nh, "полон на", round(done, 2), "всего", len(H_) / 60)


def paint(n):
    """Цвета бусин: радуга вдоль тела, каждая пятая бледная."""
    c = hue_rgb((.93 + np.arange(n) / 210) % 1).astype(float); k = np.arange(n) % 5 == 0; c[k] = c[k] * .45 + 255 * .55; return c


class Scene(Fast):
    NO = 6; LABEL = "LENGTH"; EVERY = 3; ROWS = [[("EVERY BOUNCE", WHITE)], [("THE SNAKE", WHITE)], [("GROWS.", RED), ("CAN IT", WHITE)], [("FILL IT", WHITE), ("ALL?", RED)]]

    def setup(s): s.B = s.z["B"]; s.C = paint(len(s.B)).astype(np.float32); s.base = np.zeros((H, W, 3), np.float32); circle(s.base, CX, CY, RI, 8.0, np.array(WHITE, float)); s.last(float(s.z["done"]) + .04, "FULL CIRCLE"); s.ang = None

    def draw(s, f, i, t):
        z = s.z; f += s.base; n, vis = int(z["laid"][i]), int(z["cnt"][i]); a = max(0, n - vis); k = np.arange(a, n); age = np.clip((t - z["born"][k]) / .07, .35, 1); r = RB * age; done = float(z["done"]); x, y, vx, vy = z["head"][i]
        if t > done: e = t - done; w = np.hypot(*(s.B[k] - np.array([x, y])).T); p = np.clip(1 - np.abs(w - e * 1500) / 130, 0, 1); r = r * (1 + .16 * p)
        splat(f, s.B[k, 0], s.B[k, 1], r, s.C[k])
        if t < done + .05:
            shine(f, x, y, 70, np.array([255., 255, 255]), .34); dot(f, x, y, RH + 2, (12, 14, 24)); dot(f, x, y, RH, WHITE); v = math.hypot(vx, vy) + 1e-9; ux, uy = vx / v, vy / v
            for sg in (-1, 1): dot(f, x + ux * 5.5 - uy * 6.2 * sg, y + uy * 5.5 + ux * 6.2 * sg, 3.4, (16, 18, 30))


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "search": search(*map(float, sys.argv[2:]))
    else: main(SPEC, sim, Scene, ((151.36, 1.1), (162.4, 3.6), (167.1, 7.0), (171.8, 10.5), (176.5, 13.2), (177.2, 17.0)), __file__)
