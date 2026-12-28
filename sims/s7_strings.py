"""s2d07 №14 «Бой на нитках»: шесть шаров привязаны нитками к кругу. Удар о круг привязывает новую, каждое касание чужого шара рвёт одну (нитка тугая: шар от неё отскакивает); остался без ниток — вылетел. Откуда: Tranquil Tech ggBgslwJ5ro, 2:25–3:21.
Своё: на шаре — сколько ниток осталось, шары отскакивают от чужих ниток, с девятой секунды круг краснеет и новых ниток нет (sudden death), победитель разгоняется и один заплетает весь круг.
python3 s7_strings.py sim [зерно] | sheet [сек…] | ref <кадры> | render"""
import math, sys
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import streak, B, FPS, H, W, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, burst, dot, circle, hue_rgb, shape, disc, ball, chip, cl, mixp

SPEC = dict(tag="s7_strings", ref="Tranquil Tech ggBgslwJ5ro, шары на нитках: удар добавляет, чужой шар режет, 2:25–3:21")
CX, CY, R, N, RB = 1235.0, 540.0, 490.0, 6, 34.0; F0, PER, STOP = 16, 1, 9.0; V0 = 1150.0; TAIL = 3.5; MS = 6000
COL = np.array([(255, 74, 84), (255, 152, 46), (255, 224, 70), (84, 224, 110), (70, 156, 255), (186, 104, 255)], float); NAME = ("RED", "ORANGE", "YELLOW", "GREEN", "BLUE", "PURPLE")


@njit(cache=True)
def play(seed, secs, v0, per, f0, grow, rush, tail, RB=30.0, cutr=1.0, wide=.062, web=False, kick=True, stop=99.0):
    """→ P[кадр, шар], жив[кадр, шар], нитки (хозяин, угол, привязана, порвана, где порвана x, y, кто порвал), удары (t, x, y, кто, вид), вылеты, миг победы."""
    np.random.seed(seed); n = int(secs * 60); sub = 10; h = 1 / (60 * sub); P = np.zeros((N, 2)); V = np.zeros((N, 2)); on = np.ones(N, np.bool_); O = np.zeros((n, N, 2), np.float32); A = np.zeros((n, N), np.bool_); S = np.zeros((MS, 7)); m = 0; hits = np.zeros((4000, 5)); nh = 0; out = np.full(N, 99.0); cnt = np.zeros(N, np.int64); C = np.zeros((n, N), np.int64); sp = v0; win = 99.0; live = np.zeros(MS, np.int64); nl = 0; K = np.zeros(n, np.int64); cut = 0
    for i in range(N):
        a = 2 * math.pi * i / N - math.pi / 2 + .12; P[i, 0] = .50 * R * math.cos(a); P[i, 1] = .50 * R * math.sin(a); b = a + (np.random.random() - .5) * 2.0; V[i, 0] = v0 * math.cos(b); V[i, 1] = v0 * math.sin(b)
        for k in range(f0): S[m, 0] = i; S[m, 1] = 2 * math.pi * (k + i / N) / f0 if web else a + ((k + .5) / f0 - .5) * 2 * math.pi / N * .90; S[m, 2] = -1; S[m, 3] = 99; live[nl] = m; nl += 1; m += 1
        cnt[i] = f0
    for f in range(n):
        for i in range(N): O[f, i, 0] = P[i, 0]; O[f, i, 1] = P[i, 1]; A[f, i] = on[i]; C[f, i] = cnt[i]
        K[f] = cut
        if win < 90 and f / 60 > win + tail: return O[:f], A[:f], C[:f], K[:f], S[:m], hits[:nh], out, win
        for s in range(sub):
            t = f / 60 + s * h; q = sp * (1 + (rush - 1) * min(1.0, (t - win) / 1.0) if win < 90 else 1.0)
            for i in range(N):
                if on[i]: v = math.hypot(V[i, 0], V[i, 1]); V[i, 0] *= q / v; V[i, 1] *= q / v; P[i, 0] += V[i, 0] * h; P[i, 1] += V[i, 1] * h
            for i in range(N):
                for j in range(i + 1, N):
                    if not (on[i] and on[j]): continue
                    dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = math.hypot(dx, dy)
                    if d < 2 * RB:
                        ux, uy = dx / d, dy / d; w = (V[i, 0] - V[j, 0]) * ux + (V[i, 1] - V[j, 1]) * uy; e = RB - d / 2; P[i, 0] -= ux * e; P[i, 1] -= uy * e; P[j, 0] += ux * e; P[j, 1] += uy * e
                        if w > 0:
                            V[i, 0] -= w * ux; V[i, 1] -= w * uy; V[j, 0] += w * ux; V[j, 1] += w * uy
                            if nh < 4000: hits[nh] = np.array([t, P[i, 0] + ux * RB, P[i, 1] + uy * RB, i, 2.0]); nh += 1
            for i in range(N):
                if not on[i]: continue
                r = math.hypot(P[i, 0], P[i, 1])
                if r > R - RB:
                    ux, uy = P[i, 0] / r, P[i, 1] / r; w = V[i, 0] * ux + V[i, 1] * uy; P[i, 0] = ux * (R - RB); P[i, 1] = uy * (R - RB)
                    if w > 0:
                        V[i, 0] -= 2 * w * ux; V[i, 1] -= 2 * w * uy; b = math.atan2(uy, ux)
                        if nh < 4000: hits[nh] = np.array([t, ux * R, uy * R, i, 1.0]); nh += 1
                        for k in range(per if t < stop else 3 if win < 90 else 0):
                            if m < MS: S[m, 0] = i; S[m, 1] = b + (k - ((per if t < stop else 3) - 1) / 2) * wide; S[m, 2] = t; S[m, 3] = 99; live[nl] = m; nl += 1; m += 1; cnt[i] += 1
            c = 0
            for u in range(nl):                                                  # чужой шар задел нитку — она лопается там, где задел
                g = live[u]; o = int(S[g, 0]); ax, ay = R * math.cos(S[g, 1]), R * math.sin(S[g, 1]); bx, by = P[o, 0], P[o, 1]; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy); hit = -1
                for i in range(N):
                    if i == o or not on[i] or t - S[g, 2] < .10: continue
                    e = ((P[i, 0] - ax) * dx + (P[i, 1] - ay) * dy) / (L * L); e = 0.0 if e < 0 else 1.0 if e > 1 else e
                    if (1 - e) * L < 2 * RB + 4: continue                         # у самого хозяина — это столкновение шаров, а не порез
                    nx, ny = P[i, 0] - ax - dx * e, P[i, 1] - ay - dy * e; d = math.hypot(nx, ny)
                    if d > RB * cutr or d < 1e-9: continue
                    nx /= d; ny /= d; w = (V[i, 0] - e * V[o, 0]) * nx + (V[i, 1] - e * V[o, 1]) * ny          # нитка тугая: шар отскакивает, а она лопается — ровно одна за касание
                    if w < 0 or not kick:
                        if kick: V[i, 0] -= 2 * w * nx; V[i, 1] -= 2 * w * ny
                        hit = i; S[g, 3] = t; S[g, 4] = ax + dx * e; S[g, 5] = ay + dy * e; S[g, 6] = i; break
                if hit < 0: live[c] = g; c += 1
                else: cnt[o] -= 1; cut += 1
            nl = c
            if win > 90:
                for i in range(N):
                    if on[i] and cnt[i] == 0 and on.sum() > 1: on[i] = False; out[i] = t; sp *= grow
                if on.sum() == 1: win = t
    return O, A, C, K, S[:m], hits[:nh], out, win


def sim(seed=1027.0, v0=V0, f0=F0, grow=1.16, rush=1.8):
    O, A, C, K, S, hits, out, win = play(int(seed), 30.0, v0, PER, int(f0), grow, rush, TAIL, RB, 1.0, .062, False, True, STOP); rec = Rec(); [rec.shot(cnt=k) for k in K]; rec.save(14, X=O, on=A, C=C, S=S, hits=hits, out=out, win=win); print("вылеты", np.sort(out).round(2).tolist(), "победа", round(win, 2), NAME[int(np.argmax(out))], "порвано", int(K[-1]), "осталось", int(C[-1].max()))


@njit(cache=True)
def thread(dst, ax, ay, bx, by, w, c, a0, a1, amp, waves, phase, u1):
    """Нитка от A к B (доля u1 её длины) с волной поперёк: гладкий край, без двойной яркости."""
    dx, dy = (bx - ax), (by - ay); L = math.hypot(dx, dy)
    if L < 2 or u1 <= 0: return
    steep = abs(dy) > abs(dx); m = abs(dy) if steep else abs(dx); cs = m / L; k0 = ay if steep else ax; sg = (1.0 if dy > 0 else -1.0) if steep else (1.0 if dx > 0 else -1.0); n = int(m * u1) + 1; hw = w / 2
    for q in range(n):
        p = math.floor(k0) + sg * q; u = (p + .5 - k0) * sg / m
        if u < 0 or u > u1: continue
        o = amp * math.sin(math.pi * min(1.0, u / u1)) * math.sin(waves * u * L + phase) / cs; z = ((ax + dx * u) if steep else (ay + dy * u)) + o; al = a0 + (a1 - a0) * u; e = (hw + .5) / cs
        for y in range(int(math.floor(z - e)), int(z + e) + 1):
            v = cl(hw - abs(y + .5 - z) * cs + .5) * al
            if v <= 0: continue
            yy, xx = (int(p), y) if steep else (y, int(p))
            if 0 <= yy < dst.shape[0] and 0 <= xx < dst.shape[1]: mixp(dst, yy, xx, c[0], c[1], c[2], v)


class Scene(Fast):
    NO = 14; ROWS = [[("WALL: +1 STRING", WHITE)], [("TOUCH: -1", WHITE)], [("0 STRINGS = OUT", WHITE)], [("WHO ", WHITE), ("WINS?", RED)]]; LABEL = "STRINGS CUT"; SIZE = 78; EVERY = 3

    def setup(s): z = s.z; s.win = float(z["win"]); s.w = int(np.argmax(z["out"])); s.last(STOP, "SUDDEN DEATH!"); s.e0 = s.end; s.last(s.win + .10, NAME[s.w] + " WINS!"); s.e1 = s.end

    def draw(s, f, i, t):
        z = s.z; P = z["X"][i].astype(float) + (CX, CY); on, C, S, T0, T1 = z["on"][i], z["C"][i], z["S"], z["S"][:, 2], z["S"][:, 3]; s.end = s.e0 if t < s.win + .10 else s.e1; k = float(np.clip((t - STOP) / .15, 0, 1)); w = float(np.clip((t - s.win) / .2, 0, 1)); q = np.array(WHITE, float) + (np.array(RED, float) - WHITE) * k; q = q + (COL[s.w] - q) * w; circle(f, CX, CY, R, 8.0 + 5 * k * math.exp(-5 * max(0, t - STOP)), q); v = np.flatnonzero((T0 <= t) & (T1 > t - .42))
        for g in v:
            o = int(S[g, 0]); a = S[g, 1]; ax, ay = CX + R * math.cos(a), CY + R * math.sin(a); c = COL[o]; bx, by = P[o] if on[o] else z["X"][min(i, int(z["out"][o] * FPS)), o].astype(float) + (CX, CY); u = t - T1[g]
            if u < 0:
                e = t - T0[g]; new = max(0.0, 1 - e / .5) if e < .5 and T0[g] >= 0 else 0.0; d = c + (255 - c) * .75 * new ** 2; thread(f, ax, ay, bx, by, 2.4 + 1.4 * new, d, .86, .86, 7.0 * new, .020, 40 * e, 1.0); dot(f, ax, ay, 5.0, c)
            else:                                                                # порванная: обе половины отлетают к своим концам и скручиваются
                k = (1 - u / .42) ** 1.7; x, y = CX + S[g, 4], CY + S[g, 5]; am = 26 * (1 - k) * k ** .5 * 2; thread(f, ax, ay, ax + (x - ax) * 1.0, ay + (y - ay) * 1.0, 2.6, c, .9 * k, .9 * k, am, .055, 30 * u + g, k); thread(f, bx, by, x, y, 2.6, c, .9 * k, .9 * k, am, .055, 26 * u + 2 * g, k); q = max(0.0, 1 - u / .16); q > 0 and dot(f, x, y, 3 + 8 * q, (255, 255, 255), .8 * q); dot(f, ax, ay, 5.0 * k, c, k)
        for h in z["hits"]:
            u = t - h[0]
            if 0 <= u < .3: rings(f, CX + h[1], CY + h[2], u, 40 if h[4] == 1 else 30, COL[int(h[3])] if h[4] == 1 else WHITE, .3, 5)
        for j in range(N):
            e = t - z["out"][j]
            if on[j]:
                h_ = z["X"][max(0, i - 6):i + 1, j].astype(float) + (CX, CY); streak(f, h_, RB * .92, COL[j], .34)
                k = np.exp(-6 * (t - s.win)) if j == s.w and t > s.win else 0.0; big = (1.26 - .26 * k) if j == s.w and t > s.win else 1.0; r = RB * big * (1 + .22 * np.sin(18 * (t - s.win)) * np.exp(-5 * (t - s.win)) if j == s.w and t > s.win else 1.0); ball(f, P[j, 0], P[j, 1], r, COL[j]); v = str(int(C[j])); say(f, v, P[j, 0], P[j, 1] + 1, (34 if len(v) < 2 else 32 if len(v) < 3 else 27) * big, (18, 18, 26), 1.0, "mm", 2)
            elif 0 <= e < .75:
                x, y = z["X"][min(i, int(z["out"][j] * FPS)), j].astype(float) + (CX, CY); q = np.random.default_rng(j + 5); n = 30; an = q.uniform(0, 6.2832, n); sp = q.uniform(120, 620, n); D = (1 - np.exp(-3.2 * e)) / 3.2; k = np.clip(1 - e / .75, 0, 1); chip(f, x + np.cos(an) * sp * D, y + np.sin(an) * sp * D + 620 * e * e, an + 9 * e * q.choice((-1, 1), n), q.uniform(7, 19, n) * k ** .3, np.tile(COL[j], (n, 1)) * q.uniform(.75, 1.15, n)[:, None].clip(0, 1.1), np.full(n, min(1, 2 * k))); rings(f, x, y, e, 92, COL[j], .45, 8)


PAIRS = [(0, .3), (0, 3.0), (1, 9.0), (1, 14.0), (1, 19.0)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
