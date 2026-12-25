"""s2d06 №9 «Порталы»: упал в синий один — из оранжевого вышли двое, и так без конца. Откуда: «Satisfying Animations» CmA0fLeOTGQ, 9-я механика, 4:00–4:25.
С кадров снято: белый круг, синий портал внизу, оранжевый наверху сбоку, падают с тяжестью, 9 → 90 → 738 → 1,810 → 2,509, круг полон. Своё: порталы строго друг над другом, поэтому падение бесконечное и всё быстрее; радуга по времени рождения; круг полон — порталы захлопываются.
python3 s6_portal.py sim | sheet [сек…] | ref <раскадровка> | check | render"""
import math
import numpy as np
from numba import njit
from s6_kit import *            # noqa: F401,F403
from s6_kit import B, FPS, RED, WHITE, YELLOW, Fast, Rec, main, near, push, settle, splat, circle, ease, cl, mixp, hue_rgb, shine

SPEC = dict(tag="s6_portal", ref="Satisfying Animations CmA0fLeOTGQ, порталы, 4:00–4:25")
CX, CY, RI = 1235.0, 540.0, 486.0; N = 2048; BLUE, ORNG = np.array([54.0, 150, 255]), np.array([255.0, 140, 30]); PW = 92.0; PB = (CX, 1000.0); PO = (CX, 92.0)
RB = lambda c: float(np.interp(math.log2(max(c, 1)), [0, 4, 7, 9.5, 11], [25.0, 19.0, 14.0, 10.6, 9.75]))


@njit(cache=True)
def run(P, V, R, on, n, st, tj, t0, h, sub, it, g, hits, nh, inn, ni):
    """Чаша круга скатывает всех к синему порталу; кто прошёл его линию — отмечен (выйдет из оранжевого в том же кадре)."""
    for q in range(sub):
        t = t0 + q * h; Q = P[:n].copy(); K = np.zeros(n, np.int64); N_ = np.zeros((n, 2)); W_ = np.ones(n)
        for i in range(n): V[i, 1] += g * h; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
        I, J, rm = near(P, R, on, n, .25)
        for _ in range(it):
            push(P, R, I, J, 3.5, W_)
            for i in range(n):
                dx, dy = P[i, 0] - 1235.0, P[i, 1] - 540.0; d = math.hypot(dx, dy)
                if d > 486.0 - R[i] and not (abs(dx) < 92.0 - R[i] * .6 and dy > 0): P[i, 0] = 1235.0 + dx / d * (486.0 - R[i]); P[i, 1] = 540.0 + dy / d * (486.0 - R[i]); N_[i, 0] = -dx / d; N_[i, 1] = -dy / d; K[i] = 1
        nh = settle(P, V, Q, K, N_, on, st, n, h, .9996, .45, 14.0, 120.0, 1500.0, hits, nh, t, 80.0)
        for i in range(n):
            if P[i, 1] > 1018.0 and tj[i] >= 0: inn[ni, 0], inn[ni, 1], inn[ni, 2], inn[ni, 3], inn[ni, 4] = t, P[i, 0], V[i, 0], V[i, 1], i; ni += 1; tj[i] = -t - 1
    return nh, ni


def sim(seed=2, g=780.0, save=1):
    rg = np.random.default_rng(int(seed)); P, V = np.zeros((N + 2, 2)), np.zeros((N + 2, 2)); R = np.full(N + 2, 25.0); on = np.zeros(N + 2, np.bool_); st = np.zeros(N + 2, np.int64); tj = np.zeros(N + 2); hu = np.zeros(N + 2); hits = np.zeros((500000, 6)); nh = 0; inn = np.zeros((60000, 5)); ni = 0; rec = Rec(); n = 1; P[0] = CX - 8, 640; V[0] = 0, 900.0; on[0] = True; look = []; cs = 1.0; full = 0.0; outs = []; done = 0
    for fi in range(int(30 * FPS)):
        t = fi / FPS; cs += (n - cs) * min(1, 6 / FPS); R[:n] = RB(cs) * (1 + .05 * np.sin(np.arange(n) * 2.4)); rec.shot(P[:n], R[:n], on[:n], cnt=n); look.append(np.c_[hu[:n], t - np.abs(tj[:n])].astype(np.float32))
        nh, ni = run(P, V, R, on, n, st, tj, t, 1 / FPS / 5, 5, 4, g, hits, nh, inn, ni)
        for ti, x, vx, vy, i in inn[done:ni]:
            i = int(i); ids = [i] + ([n] if n < N else [])
            if len(ids) == 2: n += 1
            v = float(np.clip(vy, 260, 1080)); x0 = float(np.clip(x, CX - PW + 30, CX + PW - 30)); s = rg.choice([-1, 1])
            for q, j in enumerate(ids): o = s * (1 - 2 * q) * R[i] * .9 if len(ids) == 2 else 0.0; P[j] = np.clip(x0 + o, CX - PW + R[i], CX + PW - R[i]), PO[1] - 12 - rg.uniform(0, 26); V[j] = vx * .35 + (0 if n < 3 else s * (1 - 2 * q) * rg.uniform(40, 210) * (1 if n < 700 else 1.6)), v * rg.uniform(.92, 1.0); on[j] = True; tj[j] = t + 1e-4; hu[j] = (.985 + ti * .062 + q * .02) % 1; R[j] = R[i]; st[j] = 0
            outs.append((ti, x0, len(ids), n))
        done = ni
        if n >= N and not full: full = t
        if full and t > full + 1.35: break
    c = np.array([q["cnt"] for q in rec.rows]); print("2,4,…,2048 на", [round(float(np.argmax(c >= 2 ** k)) / FPS, 1) for k in range(1, 12)], "верх кучи", round(float(np.sort(P[:n, 1])[:30].mean())), "кадров", len(c))
    if save: rec.save(9, look=np.concatenate(look), hits=hits[:nh], outs=np.array(outs), full=full)


@njit(cache=True)
def gate(dst, cx, cy, w, h, c, t, s, k):
    """Портал — плоский светящийся овал с вихрем: s — куда крутится, k — насколько открыт."""
    R_ = 1.75
    for y in range(max(0, int(cy - h * R_ - 3)), min(dst.shape[0], int(cy + h * R_ + 4))):
        for x in range(max(0, int(cx - w * 1.25 - 3)), min(dst.shape[1], int(cx + w * 1.25 + 4))):
            u, v = (x + .5 - cx) / (w * max(k, .02)), (y + .5 - cy) / h; d = math.hypot(u, v); a = math.atan2(v, u); z = .5 + .5 * math.sin(3 * a + 7 * d - s * t * 7.0); e = math.exp(-((d - 1) * h / 3.4) ** 2)
            if d < 1: f = .25 + .75 * d * d * (.55 + .45 * z); mixp(dst, y, x, c[0] * f, c[1] * f, c[2] * f, min(1.0, .96))
            elif d < R_: mixp(dst, y, x, c[0], c[1], c[2], .55 * (1 - (d - 1) / (R_ - 1)) ** 2 * k)
            mixp(dst, y, x, 255 * .55 + c[0] * .45, 255 * .55 + c[1] * .45, 255 * .55 + c[2] * .45, min(1.0, e))


class Scene(Fast):
    NO = 9; ROWS = [[("ENTER ", WHITE), ("1", RED)], [("EXIT ", WHITE), ("2", RED)], [("WILL THE FALL", WHITE)], [("EVER END?", WHITE)]]; LABEL = "BALLS"; SIZE = 90; EVERY = 4

    def setup(s): s.full = float(s.z["full"]); s.o = s.z["outs"]

    def draw(s, f, i, t):
        k = 1 - ease((t - s.full - .10) / .22) if s.full else 1.0; circle(f, CX, CY, RI, 8.0, np.array(WHITE, float), 1.0); a = np.linspace(math.pi / 2 - .182, math.pi / 2 + .182, 24)
        gate(f, *PO, PW, 17.0, ORNG, t, -1.0, k) if k > 0 else None; p, r, _ = s.at(i); q = s.z["look"][s.off[i]:s.off[i + 1]]; c = hue_rgb(q[:, 0]).astype(np.float32); w = np.exp(-np.maximum(q[:, 1], 0) / .09)[:, None].astype(np.float32) * .6; c = c * (1 - w) + ORNG.astype(np.float32) * w; m = p[:, 1] - r < 1012; splat(f, p[m, 0], p[m, 1], r[m], c[m])
        if k > 0: self_front(f, PB[0], PB[1] + 6, PW, 17.0, BLUE, t, k); top_front(f, PO[0], PO[1], PW, 17.0, ORNG, k)


@njit(cache=True)
def self_front(dst, cx, cy, w, h, c, t, k):
    """Синий портал: всё, что ниже его линии, скрыто, передний край светится поверх шаров."""
    for y in range(int(cy - 2 * h), min(dst.shape[0], int(cy + 60))):
        for x in range(int(cx - w * 1.25), int(cx + w * 1.25)):
            u, v = (x + .5 - cx) / (w * max(k, .02)), (y + .5 - cy) / h; d = math.hypot(u, v)
            if abs(u) < 1 and v > 0 and d > 1: mixp(dst, y, x, 0, 0, 0, 1.0)
            if d < 1: a = math.atan2(v, u); z = .5 + .5 * math.sin(3 * a + 7 * d + t * 7.0); f = .25 + .75 * d * d * (.55 + .45 * z); g = cl((v * h + 9) / 9); mixp(dst, y, x, c[0] * f, c[1] * f, c[2] * f, .94 * g + .30 * (1 - g))
            elif d < 1.75: mixp(dst, y, x, c[0], c[1], c[2], .50 * (1 - (d - 1) / .75) ** 2 * k)
            e = math.exp(-((d - 1) * h / 3.4) ** 2); mixp(dst, y, x, 140 + c[0] * .45, 140 + c[1] * .45, 140 + c[2] * .45, min(1.0, e))


@njit(cache=True)
def top_front(dst, cx, cy, w, h, c, k):
    """Дальняя кромка оранжевого портала поверх шаров: они появляются из овала, а не поверх него."""
    for y in range(max(0, int(cy - 3 * h)), int(cy + 1)):
        for x in range(int(cx - w * 1.02), int(cx + w * 1.02)):
            u, v = (x + .5 - cx) / (w * max(k, .02)), (y + .5 - cy) / h; d = math.hypot(u, v)
            if d >= 1 and abs(u) < 1: mixp(dst, y, x, 0, 0, 0, 1.0); g = .55 * (1 - min(1.0, (d - 1) / .75)) ** 2; mixp(dst, y, x, c[0], c[1], c[2], g)
            e = math.exp(-((d - 1) * h / 3.4) ** 2); mixp(dst, y, x, 140 + c[0] * .45, 140 + c[1] * .45, 140 + c[2] * .45, min(1.0, e))


PAIRS = [(241, .5), (245, 4.0), (249, 7.0), (254, 10.0), (259, 13.0), (263, 16.5)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__, 507.0)
