"""s2d07 №8 «Пиратский корабль»: качели с золотом на борту раскачиваются всё сильнее. Под каким углом высыплются монеты? Откуда: Pink aYovv2EMLtw, 7:30–8:04 (корабль-качели поднимается всё выше, счёт угла).
Своё: на борту 130 монет; закон маятника держит их в трюме до 90° (сила всё время прижимает к палубе), а чуть выше вертикали они сыплются разом; раскачивает колесо внизу, как на настоящем аттракционе.
python3 s7_ship.py sim [зерно] | sheet [сек…] | ref <кадры> | render"""
import math, sys
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, burst, line, dot, disc, shine, shape, plate, lay, stamp, pic, cl

SPEC = dict(tag="s7_ship", ref="Pink aYovv2EMLtw, корабль-качели, угол растёт с каждым махом, 7:30–8:04")
PX, PY, L = 1335.0, 492.0, 402.0; G = 2900.0; N, RC = 130, 10.2; END = 18.9; GY = 1046.0
AMP = [16, 27, 38, 48, 58, 67, 75, 83, 96, 112, 130, 152]                         # на сколько градусов поднимется каждый следующий мах; потом — полный оборот
HULL = np.array([(-256, 300), (-240, 372), (-200, 428), (-130, 458), (0, 468), (130, 458), (200, 428), (240, 372), (256, 300)], float)      # внутренняя сторона борта в осях корабля: (поперёк, вниз от оси)


@njit(cache=True)
def _seed(k): np.random.seed(k)


@njit(cache=True)
def play(seed, secs, amp, over, rest, mu):
    """Маятник, который внизу подкручивает колесо, и монеты в трюме. → θ, ω по кадрам, монеты x, y, угол, удары."""
    n = int(secs * 60); sub = 24; h = 1 / (60 * sub); th = -math.radians(9.0); om = 0.0; k = 0; TH = np.zeros(n); OM = np.zeros(n); P = np.zeros((N, 2)); V = np.zeros((N, 2)); a = np.zeros(N); w = np.zeros(N); O = np.zeros((n, N, 3), np.float32); m = len(HULL); boost = 0.0; push = np.zeros(n); hits = np.zeros((20000, 5)); nh = 0; out = np.full(N, 99.0); pk = np.zeros((40, 2)); npk = 0
    for i in range(N): r = i // 17; c = i % 17; x = (c - 8) * 2.10 * RC + (r % 2) * RC; y = 440.0 - r * 1.9 * RC - .0012 * x * x; P[i, 0] = PX + x * math.cos(th) - y * math.sin(th); P[i, 1] = PY + x * math.sin(th) + y * math.cos(th); a[i] = np.random.random() * 6.28
    cell = 2.2 * RC; nx, ny = int(1400 / cell) + 3, int(1400 / cell) + 3; head = np.empty(nx * ny, np.int64); nxt = np.empty(N, np.int64); last = np.zeros(N)
    for f in range(-90, n):
        if f >= 0:
            TH[f] = th; OM[f] = om; push[f] = boost
            for i in range(N): O[f, i, 0] = P[i, 0]; O[f, i, 1] = P[i, 1]; O[f, i, 2] = a[i]
        for s in range(sub):
            t = f / 60 + s * h; old = th
            if f >= 0:
                om += -(G / L) * math.sin(th) * h; e = th - 2 * math.pi * round(th / (2 * math.pi))
                if abs(e) < .20 and k < len(amp) + 1:                              # внизу колесо доводит скорость до нужной для следующего маха
                    A = math.radians(amp[k]) if k < len(amp) else math.pi; want = math.sqrt(2 * G / L * (1 - math.cos(A)) - 2 * G / L * (1 - math.cos(e))) if k < len(amp) else math.sqrt(2 * G / L * 2 * over - 2 * G / L * (1 - math.cos(e))); d = 1.0 if om > 0 else -1.0
                    if abs(om) < want: boost = want - abs(om); om += d * min(boost, 26.0 * h * max(1.0, want / 4)); 
                    else: boost = 0.0
                else: boost = 0.0
                pm = om; th += om * h
                if abs(th - 2 * math.pi * round(th / (2 * math.pi))) >= .20 and abs(e) < .20: k += 1
            c, q = math.cos(th), math.sin(th)
            for i in range(N): V[i, 1] += G * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h; a[i] += w[i] * h
            for i in range(N):                                                     # борт: ближайшая точка ломаной, стенка движется вместе с кораблём
                dx, dy = P[i, 0] - PX, P[i, 1] - PY; lx, ly = dx * c + dy * q, -dx * q + dy * c; bd = 1e9; bx = by = 0.0
                if abs(lx) < 300 and 262 < ly < 500:
                    for j in range(m - 1):
                        ax, ay, ex, ey = HULL[j, 0], HULL[j, 1], HULL[j + 1, 0] - HULL[j, 0], HULL[j + 1, 1] - HULL[j, 1]; u = ((lx - ax) * ex + (ly - ay) * ey) / (ex * ex + ey * ey); u = 0.0 if u < 0 else 1.0 if u > 1 else u; gx, gy = lx - ax - u * ex, ly - ay - u * ey; d = gx * gx + gy * gy
                        if d < bd: bd = d; bx, by = gx, gy
                    d = math.sqrt(bd)
                    if d < RC and d > 1e-6:
                        ux, uy = bx / d, by / d; NX, NY = ux * c - uy * q, ux * q + uy * c; P[i, 0] += NX * (RC - d); P[i, 1] += NY * (RC - d); cx, cy = P[i, 0] - NX * RC - PX, P[i, 1] - NY * RC - PY; wx, wy = -om * cy, om * cx; rx, ry = V[i, 0] - wx, V[i, 1] - wy; vn = rx * NX + ry * NY
                        if vn < 0:
                            tx, ty = -NY, NX; vt = rx * tx + ry * ty + w[i] * RC * 0; jn = -(1 + (rest if vn < -90 else 0.0)) * vn; jt = max(-mu * jn, min(mu * jn, -vt)); V[i, 0] += jn * NX + jt * tx; V[i, 1] += jn * NY + jt * ty; w[i] += (vt / RC - w[i]) * .2
                            if vn < -170 and f >= 0 and nh < 20000 and t - last[i] > .05: hits[nh, 0] = t; hits[nh, 1] = P[i, 0]; hits[nh, 2] = P[i, 1]; hits[nh, 3] = -vn; hits[nh, 4] = 1; nh += 1; last[i] = t
                if P[i, 1] > GY - RC:
                    P[i, 1] = GY - RC
                    if V[i, 1] > 0:
                        if V[i, 1] > 150 and nh < 20000 and t - last[i] > .05: hits[nh, 0] = t; hits[nh, 1] = P[i, 0]; hits[nh, 2] = GY; hits[nh, 3] = V[i, 1]; hits[nh, 4] = 2; nh += 1; last[i] = t
                        V[i, 1] *= -rest if V[i, 1] > 120 else 0.0; V[i, 0] *= .90; w[i] = V[i, 0] / RC
                if P[i, 0] < 765 + RC: P[i, 0] = 765 + RC; V[i, 0] = abs(V[i, 0]) * .4
                if P[i, 0] > 1912 - RC: P[i, 0] = 1912 - RC; V[i, 0] = -abs(V[i, 0]) * .4
                if out[i] > 90 and f >= 0 and (ly < 272 or abs(lx) > 290): out[i] = t
            head[:] = -1
            for i in range(N): b = min(ny - 1, max(0, int((P[i, 1] + 100) / cell))) * nx + min(nx - 1, max(0, int((P[i, 0] - 600) / cell))); nxt[i] = head[b]; head[b] = i
            for it in range(2):
                for i in range(N):
                    x0, y0 = min(nx - 1, max(0, int((P[i, 0] - 600) / cell))), min(ny - 1, max(0, int((P[i, 1] + 100) / cell)))
                    for yy in range(max(0, y0 - 1), min(ny, y0 + 2)):
                        for xx in range(max(0, x0 - 1), min(nx, x0 + 2)):
                            j = head[yy * nx + xx]
                            while j >= 0:
                                if j > i:
                                    dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = dx * dx + dy * dy
                                    if 1e-9 < d < 4 * RC * RC:
                                        d = math.sqrt(d); ux, uy = dx / d, dy / d; z = (2 * RC - d) * .5; P[i, 0] -= ux * z; P[i, 1] -= uy * z; P[j, 0] += ux * z; P[j, 1] += uy * z; rv = (V[j, 0] - V[i, 0]) * ux + (V[j, 1] - V[i, 1]) * uy
                                        if rv < 0:
                                            jn = -(1 + (rest * .8 if rv < -90 else 0.0)) * rv / 2; tx, ty = -uy, ux; rt = (V[j, 0] - V[i, 0]) * tx + (V[j, 1] - V[i, 1]) * ty; jt = max(-.25 * jn, min(.25 * jn, -rt / 2)); V[i, 0] -= jn * ux + jt * tx; V[i, 1] -= jn * uy + jt * ty; V[j, 0] += jn * ux + jt * tx; V[j, 1] += jn * uy + jt * ty
                                            if rv < -240 and f >= 0 and nh < 20000 and t - last[i] > .06: hits[nh, 0] = t; hits[nh, 1] = P[i, 0]; hits[nh, 2] = P[i, 1]; hits[nh, 3] = -rv; hits[nh, 4] = 3; nh += 1; last[i] = t
                                j = nxt[j]
    return TH, OM, O, hits[:nh], out, push


def sim(seed=4.0, over=1.16, rest=.15, mu=.6):
    _seed(int(seed)); TH, OM, O, hits, out, push = play(int(seed), END, np.array(AMP, float), over, rest, mu); d = np.degrees(TH); pk = [i for i in range(1, len(d) - 1) if OM[i] * OM[i + 1] <= 0 and abs(d[i]) > 5]; t = np.arange(len(d)) / FPS; cur = np.maximum.accumulate(np.minimum(np.abs(d), 180)); rec = Rec(); [rec.shot(cnt=int(c)) for c in cur]
    q = np.sort(out[out < 90]); a = [int(round(np.abs(d[int(v * FPS)]))) for v in q[[0, len(q) // 10, len(q) // 2]]] if len(q) else []; print("вылетело к вершинам махов:", [(int(round(abs(d[i]))), int((out < i / FPS + .25).sum())) for i in pk]); print("махи:", [(round(i / FPS, 2), int(round(d[i]))) for i in pk], "высыпались", len(q), "первая/10%/половина: сек", q[[0, len(q) // 10, len(q) // 2]].round(2).tolist() if len(q) else [], "угол", a, "ударов", len(hits)); rec.save(8, th=TH, om=OM, X=O, hits=hits, out=out, push=push, pk=np.array(pk))


def coin():
    def paint(d, m, k): c = np.linspace(0, 2 * np.pi, 41); e = lambda r: np.c_[r * np.cos(c), r * np.sin(c)]; d.polygon(m(e(10.6)), (74, 40, 8)); d.polygon(m(e(9.4)), (236, 164, 28)); d.polygon(m(e(7.2)), (255, 206, 66)); a = np.arange(10) * np.pi / 5 - np.pi / 2; r = np.where(np.arange(10) % 2, 2.2, 5.2); d.polygon(m(np.c_[r * np.cos(a), r * np.sin(a)]), (206, 126, 18)); d.line(m([(-6.6 * math.cos(v), -6.6 * math.sin(v)) for v in np.linspace(.4, 1.3, 7)]), (255, 248, 200), int(1.6 * k))
    return pic(paint, (-14, -14, 14, 14), 6)[0]


class Scene(Fast):
    NO = 8; ROWS = [[("PIRATE SHIP,", WHITE)], [("130 COINS ABOARD.", WHITE)], [("AT WHAT ANGLE DO", WHITE)], [("THEY FALL OUT?", RED)]]; LABEL = "ANGLE, DEGREES"; SIZE = 72; EVERY = 1

    def setup(s):
        z = s.z; s.th, s.om, s.X, s.hits, s.out, s.push = (z[k] for k in ("th", "om", "X", "hits", "out", "push")); q = np.sort(s.out); s.fall = float(q[8]); s.last(s.fall + .15, "ABOVE 90!"); s.coin = coin(); wood, dark, lite, gold = (146, 84, 40), (84, 44, 24), (186, 116, 60), (255, 206, 66); O_ = HULL + np.array([(-14, -2), (-14, 8), (-10, 15), (-4, 18), (0, 18), (4, 18), (10, 15), (14, 8), (14, -2)])
        def back(d, m, k):
            for e in (-1, 1): d.line(m([(e * 22, 26), (e * 242, 304)]), (150, 160, 190), int(8 * k)); d.line(m([(e * 22, 26), (e * 120, 440)]), (104, 112, 140), int(5 * k))
            d.polygon(m(np.r_[HULL, [(256, 300), (-256, 300)]]), (46, 24, 18)); [d.line(m([(-w + 6, y), (w - 6, y)]), (62, 34, 24), int(3 * k)) for y in range(322, 462, 22) for w in [float(np.interp(y, HULL[:5, 1], -HULL[:5, 0]))]]
            d.line(m([(0, 462), (0, 118)]), dark, int(13 * k)); d.line(m([(0, 462), (0, 118)]), wood, int(8 * k)); S = lambda x: 24 * math.cos(math.pi * x / 170)
            for a in range(7): x0, x1 = -84 + a * 24, -84 + (a + 1) * 24; d.polygon(m([(x0, 160 + .06 * abs(x0)), (x1, 160 + .06 * abs(x1)), (x1 * 1.12, 292 + S(x1)), (x0 * 1.12, 292 + S(x0))]), (236, 232, 222) if a % 2 else (214, 52, 54))
            d.line(m([(-92, 160), (92, 160)]), wood, int(7 * k)); d.polygon(m([(0, 112), (0, 150), (62, 142), (56, 131), (62, 118)]), (16, 18, 26)); d.line(m([(0, 112), (62, 118), (56, 131), (62, 142), (0, 150)]), (120, 128, 150), int(2 * k))
            c = lambda x, y, r, col: d.ellipse([*m([(x - r, y - r)])[0], *m([(x + r, y + r)])[0]], fill=col); c(26, 129, 7, (244, 244, 248)); d.rectangle([*m([(22, 133)])[0], *m([(30, 139)])[0]], fill=(244, 244, 248)); c(23.4, 129, 1.8, (16, 18, 26)); c(28.6, 129, 1.8, (16, 18, 26))
        def front(d, m, k):
            d.polygon(m(np.r_[O_, HULL[::-1]]), wood); d.line(m(O_), dark, int(4 * k), joint="curve"); d.line(m(HULL), lite, int(4 * k), joint="curve")
            for j in range(1, len(O_) - 1): d.line(m([HULL[j], O_[j]]), dark, int(3 * k))
            for e in (-1, 1):                                                      # нос и корма с завитком, череп
                d.polygon(m([(e * 256, 300), (e * 270, 298), (e * 294, 244), (e * 278, 228), (e * 256, 250), (e * 240, 304)]), wood); d.line(m([(e * 270, 298), (e * 294, 244), (e * 278, 228), (e * 256, 250), (e * 240, 304)]), dark, int(4 * k), joint="curve"); x, y = e * 277, 236; c = lambda r, col, dx=0, dy=0: d.ellipse([*m([(x + dx - r, y + dy - r)])[0], *m([(x + dx + r, y + dy + r)])[0]], fill=col); c(17, dark); c(14.5, (246, 240, 224)); c(4.2, dark, -5, -1); c(4.2, dark, 5, -1); d.rectangle([*m([(x - 7, y + 9)])[0], *m([(x + 7, y + 18)])[0]], fill=(246, 240, 224)); [d.line(m([(x + v, y + 11), (x + v, y + 18)]), dark, int(1.6 * k)) for v in (-3, 0, 3)]
            for t in np.linspace(.06, .94, 13): j = t * (len(O_) - 1); a = int(j); p = O_[a] * (1 - j + a) + O_[min(a + 1, len(O_) - 1)] * (j - a); q = p * (1 - 9 / np.hypot(*p)); r = 4.6; d.ellipse([*m([(q[0] - r, q[1] - r)])[0], *m([(q[0] + r, q[1] + r)])[0]], fill=gold)
        s.back, s.front = pic(back, (-330, -20, 330, 520), 3), pic(front, (-330, 200, 330, 520), 3)
        def frame(d, m, k):
            for e in (-1, 1): d.line(m([(PX, PY), (PX + e * 262, GY)]), (52, 60, 86), int(20 * k)); d.line(m([(PX, PY), (PX + e * 262, GY)]), (92, 104, 142), int(12 * k)); d.line(m([(PX + e * 90, PY + 190), (PX - e * 176, PY + 372)]), (52, 60, 86), int(8 * k))
            d.line(m([(760, GY + 3), (1920, GY + 3)]), (120, 128, 150), int(5 * k)); d.rectangle([*m([(PX - 74, GY - 26)])[0], *m([(PX + 74, GY)])[0]], fill=(70, 78, 108))
        s.frm = plate(frame, (740, 440, W, 1080), 3); s.lamp = [(e, u) for e in (-1, 1) for u in np.linspace(.08, .94, 13)]

    def arc(s, f, t, i):
        """Дуга с отметками градусов: загорается до самого высокого маха."""
        m = float(np.abs(np.degrees(s.th[:i + 1])).max()); a = np.arange(0, 181, 5)
        for g in a:
            for e in (-1, 1):
                b = math.radians(g); r0, r1 = 500, (522 if g % 30 == 0 else 512); on = g <= m; c = ((255, 90, 80) if g > 90 else (255, 214, 71)) if on else (64, 70, 90); p = [(PX + e * r * math.sin(b), PY + r * math.cos(b)) for r in (r0, r1)]
                if g > 5 and all(8 < q[1] < GY - 30 for q in p): line(f, p, 5 if g % 30 == 0 else 3, c)
        for g in (30, 60, 90, 120):
            for e in (-1, 1): b = math.radians(g); x, y = PX + e * 548 * math.sin(b), PY + 548 * math.cos(b); 752 < x - 24 and x + 24 < W and say(f, f"{g}", x, y, 30, YELLOW if g <= m else (110, 118, 142))

    def draw(s, f, i, t):
        th = float(s.th[i]); s.arc(f, t, i); lay(f, s.frm); k = min(1.0, abs(float(s.push[i])) * 3); wx, wy = PX, GY - 44; spin = float(np.abs(s.om[:i + 1]).sum()) / 60 * 470 / 34
        dot(f, wx, wy, 34, (24, 26, 34)); dot(f, wx, wy, 34, (96, 104, 130), 1, 28); dot(f, wx, wy, 14, (150, 160, 190)); [line(f, [(wx + 14 * math.cos(spin + a), wy + 14 * math.sin(spin + a)), (wx + 28 * math.cos(spin + a), wy + 28 * math.sin(spin + a))], 5, (150, 160, 190)) for a in np.arange(5) * 2 * np.pi / 5]; k > .1 and shine(f, wx, wy - 20, 70.0, np.array([255, 190, 80.0]), .5 * k)
        for j, (e, u) in enumerate(s.lamp): on = (j + int(t * 7)) % 3 == 0 or t > s.fall; x, y = PX + e * 262 * u, PY + (GY - PY) * u; c = [(255, 90, 80), (255, 214, 71), (90, 170, 255)][j % 3]; on and shine(f, x, y, 20.0, np.array(c, float), .55); dot(f, x, y, 5, c if on else tuple(int(v * .35) for v in c))
        def place(q, a=1.0): img, cx, cy = q; c, n = math.cos(th), math.sin(th); stamp(f, img, PX + cx * c - cy * n, PY + cx * n + cy * c, 1.0, a, th)
        place(s.back); X = s.X[i]; order = np.argsort(X[:, 1])
        for j in order: stamp(f, s.coin, float(X[j, 0]), float(X[j, 1]), 1.0, 1.0, float(X[j, 2]))
        place(s.front); dot(f, PX, PY, 25, (40, 46, 66)); dot(f, PX, PY, 20, (255, 206, 66)); dot(f, PX, PY, 9, (40, 46, 66))
        for j in range(0, N, 5):                                                   # монеты иногда блестят
            u = (t * .9 + j * .137) % 1.6
            if u < .22: a = math.sin(math.pi * u / .22); x, y = float(X[j, 0]) - 3, float(X[j, 1]) - 3; line(f, [(x - 11 * a, y), (x + 11 * a, y)], 2.4, WHITE, a); line(f, [(x, y - 11 * a), (x, y + 11 * a)], 2.4, WHITE, a)


PAIRS = [(91, .12), (93, .45), (95, .75)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 115)
