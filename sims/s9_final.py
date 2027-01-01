"""s2d09 «Последний салют»: ракеты чертят линии вверх и раскрываются фигурами, последние четыре пишут 2027. Искр ровно 2,027.
Настоящее: фигурные салюты делают так же — звёздочки уложены в ракете фигурой и разлетаются ей же; торможение о воздух и падение настоящие.
python3 s9_final.py sim | sheet | render"""
import math
import cv2
import numpy as np
import s7_kit
from s9_kit import *            # noqa: F401,F403
from s9_kit import B, FPS, H, W, MX, WHITE, RED, Fast, Rec, Log, main, segs, hues, io, splat, shine, line, text

SPEC = dict(tag="s9_final", idea="салют линиями, последний пишет 2027; последний ролик года")
KD = 2.6; G = 95.0; WL = 902.0; END = 17.0; YEL = (255, 219, 71)
SHOT = [(-.30, 1240, 430, 105, "ring2", .13), (.95, 1560, 370, 90, "star", .03), (2.45, 1090, 380, 120, "hex", .52), (3.85, 1530, 400, 135, "heart", .95), (5.15, 1120, 350, 150, "spiral", .30), (6.35, 1580, 380, 160, "snow", .48), (7.45, 1150, 410, 170, "ring3", .62), (8.45, 1500, 380, 177, "flower", .82)]
LAST = 10.75; DX = (934, 1198, 1462, 1726); ND = (230, 230, 230, 230)


def form(kind, n):
    """Куда летят звёздочки: точки фигуры радиусом 1."""
    u = np.arange(n) / n; a = 2 * math.pi * u
    edge = lambda V, m: (lambda V_: np.stack([np.interp(np.arange(m) / m * (len(V_) - 1), np.arange(len(V_)), V_[:, c]) for c in (0, 1)], 1))(np.vstack([V, V[:1]]))
    if kind == "ring2": k = n // 3; b = 2 * math.pi * np.arange(n - k) / (n - k); c = 2 * math.pi * np.arange(k) / k; return np.vstack([np.stack([np.cos(b), np.sin(b)], 1), .5 * np.stack([np.cos(c), np.sin(c)], 1)])
    if kind == "ring3": q = [n // 6, n // 3, n - n // 6 - n // 3]; return np.vstack([r * np.stack([np.cos(b := 2 * math.pi * np.arange(m) / m), np.sin(b)], 1) for r, m in zip((.34, .68, 1.0), q)])
    if kind == "star": v = np.arange(10) * math.pi / 5 - math.pi / 2; r = np.where(np.arange(10) % 2 == 0, 1.0, .42); return edge(np.stack([r * np.cos(v), r * np.sin(v)], 1), n)
    if kind == "hex": v = np.arange(6) * math.pi / 3; V = np.stack([np.cos(v), np.sin(v)], 1); k = n * 2 // 3; return np.vstack([edge(V, k), edge(V * .5, n - k)])
    if kind == "snow": g = [(r, 0) for r in np.linspace(.08, 1, 14)] + [(r + d * .5, s_ * d * .87) for r in (.36, .62) for s_ in (-1, 1) for d in (.11, .22, .33)]; g = np.array(g); P = np.vstack([np.stack([g[:, 0] * math.cos(b) - g[:, 1] * math.sin(b), g[:, 0] * math.sin(b) + g[:, 1] * math.cos(b)], 1) for b in np.arange(6) * math.pi / 3 + math.pi / 6]); k = n - len(P); c = 2 * math.pi * np.arange(k) / k; return np.vstack([P, .05 * np.stack([np.cos(c), np.sin(c)], 1)])
    if kind == "heart": x = 16 * np.sin(a) ** 3; y = -(13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)); return np.stack([x, y], 1) / 16
    if kind == "spiral": w = np.sqrt((np.arange(n) + .5) / n); v = 2.39996 * np.arange(n); return np.stack([w * np.cos(v), w * np.sin(v)], 1)
    r = .62 + .38 * np.cos(6 * a); return np.stack([r * np.cos(a), r * np.sin(a)], 1)


def digit(ch, n, wd=212.0):
    """Ровно n точек сеткой внутри цифры."""
    m = text(ch, B.F2, 470, WHITE)[..., -1]; m = m / m.max(); ys, xs = np.nonzero(m > .5); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); k = wd / (x1 - x0); lo, hi = 6.0, 40.0
    def grid(d):
        P = [(x + (j % 2) * d / 2, y) for j, y in enumerate(np.arange(y0 + d * .3 / k, y1, d * .866 / k)) for x in np.arange(x0 + d * .3 / k, x1, d / k)] if False else None; o = []
        for j, y in enumerate(np.arange(y0 * k + 6, y1 * k, d * .866)):
            for x in np.arange(x0 * k + 4 + (j % 2) * d / 2, x1 * k, d):
                v, u = int(y / k), int(x / k)
                if v < m.shape[0] and u < m.shape[1] and m[v, u] > .5: o.append((x, y))
        return np.array(o).reshape(-1, 2)
    for _ in range(40):
        d = (lo + hi) / 2
        if len(grid(d)) >= n: lo = d
        else: hi = d
    P = grid(lo); assert len(P) >= n; drop = np.random.default_rng(3).permutation(len(P))[: len(P) - n]; P = np.delete(P, drop, 0); return P - [(x0 + x1) / 2 * k, (y0 + y1) / 2 * k]


def sim():
    X, V, T, C, A = [], [], [], [], []; L = Log(); q = np.random.default_rng(5); R_ = []
    for j, (t, x, y, n, kind, hue) in enumerate(SHOT):
        P = form(kind, n); s = 250.0 + 6 * j; X.append(np.tile((x, y), (n, 1))); V.append(P * s * KD * q.uniform(.985, 1.015, (n, 1))); T.append(np.full(n, t)); C.append(hues(hue + .22 * np.hypot(*P.T) + .05 * q.uniform(-1, 1, n))); A.append(np.full(n, 2.7)); R_.append((t - 1.05, x, y, t, hue)); L(max(0, t), 0, x, 1, n); (L(t - 1.05, 1, x) if t > 1.05 else None)
    for j, (x, n) in enumerate(zip(DX, ND)):
        P = digit("2027"[j], n); t = LAST + .16 * j; X.append(np.tile((x, 440.0), (n, 1))); V.append(P * KD); T.append(np.full(n, t)); C.append(hues(.02 + .86 * (x - 800 + P[:, 0]) / 1060)); A.append(np.full(n, 99.0)); R_.append((t - 1.15, x, 440.0, t, .13)); L(t, 2, x, 1, j); L(t - 1.15, 1, x)
    X, V, T, C, A = map(np.concatenate, (X, V, T, C, A)); assert len(X) == 2027, len(X); rec = Rec(); F = int(END * FPS); c = np.array([(T <= i / FPS).sum() for i in range(F)]); k = np.maximum.accumulate([c[max(0, i - 24)] + (c[i] - c[max(0, i - 24)]) * .5 for i in range(F)]).astype(int); k[-60:] = 2027
    print("искр", len(X), "линий цифр", sum(ND)); [rec.shot(cnt=int(v)) for v in k]; rec.save(27, X=X, V=V, T=T, C=C, A=A, R_=np.array(R_), ev=L.arr())


class Scene(Fast):
    NO = 27; ROWS = [[("THE FIRST FIREWORK", YEL)], [("OF THE YEAR.", WHITE)], [("WHAT WILL ALL", WHITE)], [("THE SPARKS WRITE?", RED)]]; LABEL = "SPARKS"; SIZE = 74; EVERY = 1

    def setup(s): s.last(LAST + 1.35, "HAPPY NEW YEAR!"); q = np.random.default_rng(2); s.ph = q.uniform(0, 6.28, 2027); s.st = np.stack([q.uniform(770, 1900, 70), q.uniform(20, WL - 60, 70)], 1)

    def pos(s, m, t): u = np.maximum(0, t - s.z["T"][m])[:, None]; e = (1 - np.exp(-KD * u)) / KD; P = s.z["X"][m] + s.z["V"][m] * e; d = s.z["A"][m] > 50; P[:, 1] += np.where(d, 9.0, G) * ((u[:, 0] - e[:, 0]) / KD * np.where(d, 1.2, 2.0)); return P

    def draw(s, f, i, t):
        splat(f, s.st[:, 0], s.st[:, 1], np.full(70, 1.6), np.full((70, 3), 120.0)); Z = s.z; u = t - Z["T"]; m = np.flatnonzero((u >= 0) & (u < Z["A"])); S, Wd, Cl = [], [], []
        if len(m):
            life = np.clip((Z["A"][m] - u[m]) / .9, 0, 1); d = Z["A"][m] > 50; tail = np.where(d, .5 * np.exp(-u[m] / .5), .62 * (.35 + .65 * life)); n = 7; Q = [s.pos(m, np.maximum(Z["T"][m], t - tail * k / n)) for k in range(n + 1)] if False else None
            pts = []
            for k in range(n + 1): tt = np.maximum(Z["T"][m], t - tail * k / n); w = np.maximum(0, tt - Z["T"][m])[:, None]; e = (1 - np.exp(-KD * w)) / KD; P = Z["X"][m] + Z["V"][m] * e; P[:, 1] += np.where(d, 9.0, G) * (w[:, 0] - e[:, 0]) / KD * np.where(d, 1.2, 2.0); pts.append(P)
            for k in range(n): g = (1 - k / n) ** 1.3; S.append(np.hstack([pts[k], pts[k + 1]])); Wd.append(np.full(len(m), 1.4 + 5.0 * g)); Cl.append(Z["C"][m] * (g * life)[:, None])
        for a, x, y, b, hue in Z["R_"]:
            if a <= t < b: v = np.linspace(max(0, t - .5 - a), t - a, 12) / (b - a); yy = WL + (y - WL) * (1 - (1 - v) ** 2); xx = x + 7 * np.sin(9 * v + x); S.append(np.stack([xx[:-1], yy[:-1], xx[1:], yy[1:]], 1)); Wd.append(np.linspace(1, 5, 11)); Cl.append(np.array([[255., 214, 130]]) * np.linspace(.05, 1, 11)[:, None])
        if S:
            S, Wd, Cl = np.vstack(S), np.concatenate(Wd), np.vstack(Cl); segs(f, S, Wd, Cl, 1.0, True); ref = S.copy(); ref[:, [1, 3]] = WL + 6 + (WL - ref[:, [1, 3]]) * .19; w = 5 * np.sin(ref[:, [1, 3]] * .35 + t * 3.0); ref[:, [0, 2]] += w; ok = ref[:, 1] > WL; segs(f, ref[ok], Wd[ok] * 1.1, Cl[ok] * .30, 1.0, True)
        for a, x, y, b, hue in Z["R_"]:
            if 0 <= t - b < .28: shine(f, x, y, 260.0, np.array([255., 236, 200]), .85 * (1 - (t - b) / .28) ** 2)
        if len(m): h = pts[0]; tw = np.where(d, .82 + .18 * np.sin(9 * t + s.ph[m]), 1.0); splat(f, h[:, 0], h[:, 1], np.where(d, 7.6, 7.0) * (.45 + .55 * life) * tw, (Z["C"][m] * .74 + 255 * .26) * (.25 + .75 * life)[:, None])
        line(f, [(772, WL), (1908, WL)], 3, (70, 78, 104))


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
