"""s2d04 №7 «Расчистит ли круг»: один шар лопает всё, чего коснулся, и должен очистить весь круг. Откуда: «Лазерный меч» 50qIQSMSgnk, 7-я механика, 3:00–3:19.
С кадров снято: радиус шара 0,133 радиуса круга, тяжесть ≈ 5,2 радиуса/с², отскок без потерь, верх расчищается последним, 100 % на 17-й секунде. Своё: расчищает он не картинку, а змею из №6 —
её бусины остались на местах, шар вырастает из её головы; задетая нить распускается на несколько бусин в обе стороны; надпись, капли вместо звона."""
import math
import numpy as np
from numba import njit
from s4_fast import *
from s4_snake import RB, RH, paint

SPEC = dict(tag="s4_07", ref="scratchpad/refv/50qIQSMSgnk")
RA = 66.0; GV = 5.2 * RI * 1.12; ZIP = 2; DZ = .022; TG = .22; TAIL = .62
def beads(): z = np.load(OUT / "s06.npz"); return z["B"], z["head"][-1, :2]


@njit(cache=True)
def run(x, y, vx, vy, B, link, T, pop, path, hits, every):
    """Полёт до T секунд. pop — когда лопнула каждая бусина. Возвращает, сколько осталось, миг последней и число ударов."""
    n = len(B); pop[:] = 1e9; h = 1 / 60 / every; nh = 0; left = n; last = 0.0
    for q in range(int(T * 60 * every)):
        t = q * h; r = RH + (RA - RH) * min(1.0, t / TG)
        if q % every == 0: path[q // every, 0], path[q // every, 1] = x, y
        vy += GV * h; x += vx * h; y += vy * h; dx, dy = x - CX, y - CY; d = math.hypot(dx, dy)
        if d > RI - r:
            nx, ny = dx / d, dy / d; b = vx * nx + vy * ny
            if b > 0:
                vx -= 2 * b * nx; vy -= 2 * b * ny
                if nh < len(hits): hits[nh, 0], hits[nh, 1], hits[nh, 2], hits[nh, 3], hits[nh, 4] = t, CX + nx * RI, CY + ny * RI, b, 1
                nh += 1
            x, y = CX + nx * (RI - r), CY + ny * (RI - r)
        if q % 2 == 0:
            rr = (r + RB * .55) ** 2
            for i in range(n):
                if pop[i] > 1e8 and (B[i, 0] - x) ** 2 + (B[i, 1] - y) ** 2 < rr:
                    pop[i] = t; left -= 1; last = max(last, t)
                    for sg in (-1, 1):                                          # нить распускается
                        k = i
                        for j in range(1, ZIP + 1):
                            if (sg > 0 and not link[k]) or (sg < 0 and not link[k - 1]): break
                            k += sg
                            if pop[k] < 1e8: break
                            pop[k] = t + j * DZ; left -= 1; last = max(last, t + j * DZ)
        if left == 0 and t > last + .9: break
    return left, last, nh


def links(B): d = np.hypot(*np.diff(B, axis=0).T); return np.r_[d < 27, False]
def start(k, p): r = np.random.default_rng(int(k)); a = r.uniform(-math.pi, 0); v = math.sqrt(2 * GV * (p[1] - (CY - RI + RA)) + 1e4) * r.uniform(1.0, 1.35) if p[1] > CY - RI + RA else r.uniform(500, 1400); v = max(v, 700); return p[0], p[1], v * math.cos(a), v * math.sin(a)


def one_try(k):
    B, p = beads(); pop = np.zeros(len(B)); left, last, nh = run(*start(k, p), B, links(B), 18.2, pop, np.zeros((1200, 2)), np.zeros((1, 5)), 6)
    if left: return None
    q = np.sort(pop); half = float((q < last * .5).mean()); return round(float(np.diff(q).max()), 2), round(last, 2), nh, round(half, 2), k


def search(N=20000):
    """Полная очистка на 17–18-й секунде, без долгих пустых пролётов: первым — запуск с самой короткой паузой между лопнувшими."""
    from multiprocessing import Pool
    with Pool(4) as p: r = [q for q in p.map(one_try, range(int(N)), 100) if q]
    print("полных", len(r)); r = sorted(q for q in r if 16.6 < q[1] < 18.0); print(len(r)); [print(q) for q in r[:8]]


SEED = 20403                                                                   # найдено search


def sim():
    B, p = beads(); pop = np.zeros(len(B)); path = np.zeros((1400, 2)); hits = np.zeros((400, 5)); left, last, nh = run(*start(SEED, p), B, links(B), 19.6, pop, path, hits, 6); n = int((last + TAIL) * 60); f = np.arange(n) / 60; done = np.searchsorted(np.sort(pop), f, "right") / len(B)
    np.savez(OUT / "s07.npz", cnt=np.floor(done * 100 + 1e-9), path=path[:n], pop=pop, hits=hits[:min(nh, 400)], done=last, B=B); print("осталось", left, "последняя", round(last, 2), "ударов", nh, "кадров", n, "=", n / 60)


class Scene(Fast):
    NO = 7; LABEL = "CLEARED"; EVERY = 3; fmt = staticmethod(lambda v: f"{v}%"); ROWS = [[("CAN ONE BALL", WHITE)], [("POP THE", WHITE)], [("WHOLE", RED), ("SNAKE?", WHITE)]]

    def setup(s):
        s.B, s.pop = s.z["B"], s.z["pop"]; s.C = paint(len(s.B)).astype(np.float32); s.base = np.zeros((H, W, 3), np.float32); circle(s.base, CX, CY, RI, 8.0, np.array(WHITE, float)); s.last(float(s.z["done"]) + .04, "ALL CLEAR"); r = np.random.default_rng(7); n = len(s.B)
        s.dv = np.stack([r.normal(0, 170, (n, 3)), r.normal(-150, 150, (n, 3))], 2); s.own = s.C.astype(float) * .7 + 76

    def draw(s, f, i, t):
        z = s.z; f += s.base; x, y = z["path"][i]; g = min(1.0, t / TG); g = 1 - (1 - g) ** 2; r = RH + (RA - RH) * g; done = float(z["done"]); a = s.pop > t
        splat(f, s.B[a, 0], s.B[a, 1], np.full(a.sum(), RB), s.C[a]); u = (t - s.pop) / .11; e = (u >= 0) & (u < 1)
        if e.any(): disc(f, s.B[e, 0], s.B[e, 1], RB * (.55 + .9 * u[e]), RB * (1.0 + .75 * u[e]), s.own[e], .9 * (1 - u[e]))
        u = t - s.pop; e = (u >= 0) & (u < .5)
        if e.any(): q = s.B[e][:, None] + s.dv[e] * u[e][:, None, None]; q[..., 1] += 900 * u[e][:, None] ** 2; c = np.repeat(s.own[e], 3, 0); q = q.reshape(-1, 2); w = np.repeat(4.6 * (1 - u[e] / .5), 3); m = np.hypot(*(q - CC).T) < RI - 3; disc(f, q[m, 0], q[m, 1], np.zeros(m.sum()), w[m], c[m], np.ones(m.sum()))
        for h in z["hits"]:                                                    # удар о круг: короткая дуга света
            u = t - h[0]
            if 0 <= u < .22: shine(f, h[1], h[2], 120 + 160 * u, np.array([255., 255, 255]), .55 * (1 - u / .22) ** 2)
        shine(f, x, y, r * 2.0, np.array([255., 250, 240]), .22); ball(f, x, y, r, (246, 244, 250))
        if g < 1: [dot(f, x + 5.5, y + 6.2 * sg, 3.4, (16, 18, 30), 1 - g) for sg in (-1, 1)]
        if t > done: u = t - done; circle(f, CX, CY, RI, 8.0, np.array([255., 255, 255]), 1.0, .20 + .55 * math.exp(-u / .20), 60.0)


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "search": search(*map(float, sys.argv[2:]))
    else: main(SPEC, sim, Scene, ((180.49, .5), (182.44, 2.4), (185.36, 6.0), (189.26, 9.0), (194.14, 13.0), (197.06, 16.2)), __file__)
