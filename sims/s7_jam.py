"""s2d07 №7 «Пробка вокруг США»: один водитель тронул тормоз — и пробка выросла сама. Потом школьный автобус держит ровную скорость и убирает её. Откуда: Neon Clash VExo1T82HAM, «34 cars, 1 driver taps the brake», 1:14–1:31.
Своё: дорога идёт вокруг карты США, задние огни горят только у того, кто тормозит (видно, как волна бежит назад), и вторая половина — как пробку вылечить (настоящий опыт: одна ровно едущая машина гасит волну).
Карта: us-atlas (бюро переписи США, общественное достояние) → data/usa.npz.   python3 s7_jam.py sim | sheet [сек…] | ref <кадры> | render"""
import math, sys
from functools import lru_cache
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, HERE, W, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, dot, shine, stamp, plate, lay, pic

SPEC = dict(tag="s7_jam", ref="Neon Clash VExo1T82HAM, пробка из ничего на кольцевой, 1:14–1:31")
N, V0, T_, A_, B_, S0 = 38, 620.0, .10, 500.0, 1500.0, 9.0; LC, LB, WIDE = 40.0, 76.0, 46.0; TAP, BUS, END = 1.1, 7.9, 18.6; CX, CY = 1319.0, 545.0; STOP = 26.0
CARS = [(232, 60, 60), (70, 140, 255), (240, 240, 244), (60, 200, 120), (255, 140, 40), (180, 96, 240), (60, 206, 214), (255, 96, 160)]


@lru_cache(1)
def road(wide=962, off=33, clo=44, sig=9, ss=2):
    """Дорога: берег США отодвинут наружу и сглажен → точки через 1 px, очертания штатов на экране."""
    import cv2
    z = np.load(HERE / "data" / "usa.npz"); M = z["nation"].astype(float); lo, hi = M.min(0), M.max(0); k = wide / (hi[0] - lo[0]); to = lambda p: (np.asarray(p, float) - (lo + hi) / 2) * k + (CX, CY); m = np.zeros((1300 * ss, 2100 * ss), np.uint8); cv2.fillPoly(m, [np.round((to(M) + (0, 100)) * ss).astype(np.int32)], 255); el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(r * ss) + 1,) * 2)
    m = cv2.morphologyEx(cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, el(clo)), el(off)), cv2.MORPH_CLOSE, el(clo)); C = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(float) / ss - (0, 100)
    for _ in range(2): d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([C, C[:1]]), axis=0).T))]; s = np.linspace(0, d[-1], int(d[-1]), endpoint=False); Q = np.c_[np.interp(s, d, np.r_[C[:, 0], C[0, 0]]), np.interp(s, d, np.r_[C[:, 1], C[0, 1]])]; C = np.real(np.fft.ifft(np.fft.fft(Q, axis=0) * np.exp(-2 * (np.pi * np.fft.fftfreq(len(Q)) * sig) ** 2)[:, None], axis=0))
    return C[::-1], {str(n): to(z[f"s{i:02d}"]) for i, n in enumerate(z["names"])}, to


def albers(lon, lat):
    """Город → точка карты us-atlas (коническая проекция, как в файле)."""
    r = math.radians; s0 = math.sin(r(29.5)); n = (s0 + math.sin(r(45.5))) / 2; c = 1 + s0 * (2 * n - s0); r0 = math.sqrt(c) / n
    def p(l, f): q = math.sqrt(c - 2 * n * math.sin(f)) / n; return q * math.sin(n * l), r0 - q * math.cos(n * l)
    x, y = p(r(lon + 96), r(lat)); a, b = p(r(-.6), r(38.7)); return 487.5 + 1300 * (x - a), 305 - 1300 * (y - b)


@njit(cache=True)
def play(L, U, secs, hero, bus):
    """Модель разумного водителя (IDM): скорость по зазору и по тому, как быстро он сокращается. x — передний бампер, машина i едет за i−1."""
    h = 1 / 240; n = int(secs * 60); ln = np.full(N, LC); ln[bus] = LB; gap = (L - ln.sum()) / N; x = np.zeros(N); lo, hi = 0.0, V0
    for i in range(1, N): x[i] = x[i - 1] - (ln[i - 1] + gap)
    for _ in range(50):
        m = (lo + hi) / 2
        if (S0 + m * T_) / math.sqrt(max(1e-9, 1 - (m / V0) ** 4)) < gap: lo = m
        else: hi = m
    ve = lo; v = np.full(N, ve); X = np.zeros((n, N)); V = np.zeros((n, N)); Q = np.zeros((n, N))
    for f in range(n):
        X[f] = x; V[f] = v
        for s_ in range(4):
            t = f / 60 + s_ * h; A = np.zeros(N)
            for i in range(N):
                j = (i - 1) % N; s = max(.5, x[j] - ln[j] - x[i] + (L if i == 0 else 0.0)); dv = v[i] - v[j]; ss = S0 + max(0.0, v[i] * T_ + v[i] * dv / (2 * math.sqrt(A_ * B_))); a = A_ * (1 - (v[i] / V0) ** 4 - (ss / s) ** 2)
                if i == bus and t > BUS:                                         # автобус: ровная скорость и большой запас впереди
                    want = U * ve; dm = min(0.0, -dv); c1, c2 = 16 + dm * dm / 4400, 60 + dm * dm / 1800; vl = min(max(v[j], 0.0), want); go = 0.0 if s <= c1 else vl * (s - c1) / (c2 - c1) if s < c2 * .75 else vl + (want - vl) * (s - c2 * .75) / (c2 * .6) if s < c2 * 1.35 else want
                    if s > 8: a = min(max((go - v[i]) * 14, -6 * B_), 2.2 * A_)
                if i == hero and TAP <= t < TAP + .45: a = -3.2 * ve / .45 if v[i] > 0 else 0.0
                A[i] = max(a, -9 * B_)
            for i in range(N): v[i] = max(0.0, v[i] + A[i] * h); x[i] += v[i] * h
        Q[f] = A
    return X, V, Q, ln, ve


def sim(U=.7, hero=19, bus=3, start=0.0):
    from scipy.ndimage import median_filter
    P, _, _ = road(); L = float(len(P)); X, V, A, ln, ve = play(L, U, END, int(hero), int(bus)); st = median_filter((V < STOP).sum(1).astype(float), 25); rec = Rec(); [rec.shot(cnt=c) for c in st]; z = np.flatnonzero(st > 0); rec.save(7, X=X, V=V, A=A, ln=ln, start=start, free=(z[-1] + 1) / FPS); print("длина дороги", L, "ровная скорость", round(ve), "стоит по секундам", st[::60].astype(int).tolist(), "последняя тронулась", round((z[-1] + 1) / 60, 2))


def body(col, L, w, kind):
    """Машина сверху, носом вправо, вдвое крупнее."""
    k = 8; im = Image.new("RGBA", (int((L + 6) * k), int((w + 6) * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = lambda a, b, c, e: [(a + 3) * k, (b + 3) * k, (c + 3) * k, (e + 3) * k]; dk = tuple(int(v * .62) for v in col); li = tuple(int(v + (255 - v) * .35) for v in col)
    if kind == "bus":
        d.rounded_rectangle(o(0, 0, L, w), 3.2 * k, (22, 22, 26)); d.rounded_rectangle(o(.8, .8, L - .8, w - .8), 2.8 * k, col); d.rounded_rectangle(o(L - 9, 2, L - 4.5, w - 2), 1.4 * k, (32, 40, 56)); d.rectangle(o(4, 4.2, L - 12, 5.2), (24, 24, 28)); d.rectangle(o(4, w - 5.2, L - 12, w - 4.2), (24, 24, 28)); d.rounded_rectangle(o(8, w / 2 - 3.6, 15, w / 2 + 3.6), 1 * k, (255, 244, 200)); d.rounded_rectangle(o(L - 24, w / 2 - 3.6, L - 17, w / 2 + 3.6), 1 * k, (255, 244, 200)); f = ImageFont.truetype(B.F2 if isinstance(B.F2, str) else str(B.F2), int(8.0 * k)); d.text(((3 + (15 + L - 24) / 2) * k, (3 + w / 2) * k), "SCHOOL", font=f, fill=(26, 26, 30), anchor="mm")
        for x in (3, L - 13): d.ellipse(o(x, 1.6, x + 2.4, 4), (255, 60, 50)); d.ellipse(o(x, w - 4, x + 2.4, w - 1.6), (255, 60, 50))
    else:
        d.rounded_rectangle(o(0, 0, L, w), 5.4 * k, (16, 16, 22)); d.rounded_rectangle(o(.8, .8, L - .8, w - .8), 4.8 * k, col); d.rounded_rectangle(o(7, 2.4, L - 9.5, w - 2.4), 3.6 * k, (28, 34, 48)); d.rounded_rectangle(o(12, 2.9, L - 16.5, w - 2.9), 2.4 * k, li if kind == 1 else col)
        if kind == 2: d.rectangle(o(1.5, w / 2 - 2.6, L - 1.5, w / 2 - .9), (250, 250, 250)); d.rectangle(o(1.5, w / 2 + .9, L - 1.5, w / 2 + 2.6), (250, 250, 250)); d.rounded_rectangle(o(7, 2.4, 12, w - 2.4), 2 * k, (28, 34, 48)); d.rounded_rectangle(o(L - 16.5, 2.4, L - 9.5, w - 2.4), 2 * k, (28, 34, 48))
        d.line([(3 + L - 8) * k, (3 + 3) * k, (3 + L - 2.5) * k, (3 + 4) * k], dk, int(.7 * k)); d.line([(3 + L - 8) * k, (3 + w - 3) * k, (3 + L - 2.5) * k, (3 + w - 4) * k], dk, int(.7 * k))
        for y in (1.6, w - 5.0): d.rounded_rectangle(o(L - 2.8, y, L - .6, y + 3.4), 1 * k, (255, 250, 210))
    im = im.resize((im.width * 2 // k, im.height * 2 // k), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; a = a.copy(); a[..., :3] *= a[..., 3:]; return a


@njit(cache=True)
def beam(f, x, y, c, s, reach, half, col, a):
    """Свет фар: короткий мягкий клин вперёд."""
    e = reach + 4
    for py in range(max(0, int(y - e)), min(f.shape[0], int(y + e) + 1)):
        for px in range(max(0, int(x - e)), min(f.shape[1], int(x + e) + 1)):
            dx, dy = px + .5 - x, py + .5 - y; u, v = dx * c + dy * s, -dx * s + dy * c
            if 0 < u < reach:
                q = abs(v) / (half + u * .30)
                if q < 1:
                    k = (1 - u / reach) ** 1.5 * (1 - q * q) * a
                    for j in range(3): f[py, px, j] += col[j] * k


class Scene(Fast):
    NO = 7; ROWS = [[("1 TAP ON THE BRAKE", WHITE)], [("= TRAFFIC JAM.", WHITE)], [("CAN 1 SCHOOL BUS", WHITE)], [("FIX IT?", RED)]]; LABEL = "CARS STOPPED"; SIZE = 74; EVERY = 6

    def setup(s):
        z = s.z; s.P, S, to = road(); s.T = np.gradient(np.r_[s.P[-9:], s.P, s.P[:9]], axis=0)[9:-9]; s.T = np.stack([np.convolve(np.r_[q[-12:], q, q[:12]], np.ones(25) / 25, "valid") for q in s.T.T], 1); s.L = len(s.P); q = np.random.default_rng(12); s.kind = q.integers(0, 3, N); c = np.arange(N) % len(CARS); s.col = q.permutation(c); s.hero, s.bus = 19, int(np.argmax(z["ln"])); s.last(float(z["free"]) + .12, "JAM GONE!")
        for i in range(1, N):
            if s.col[i] == s.col[i - 1]: s.col[i] = (s.col[i] + 3) % len(CARS)
        s.col[s.hero] = 0; s.spr = {(int(a), int(b)): body(CARS[a], LC, 19.0, int(b)) for a, b in set(zip(s.col.tolist(), s.kind.tolist()))}; s.sb = body((255, 190, 0), LB, 23.0, "bus")
        LAND_ = [(30, 78, 62), (34, 88, 68), (27, 70, 58), (38, 96, 70), (32, 82, 74)]; names = sorted(S)
        def paint(d, m, k):
            q = np.r_[s.P[::4], s.P[:4]]
            for w, c in ((WIDE + 7, (236, 238, 244)), (WIDE, (44, 46, 56))):
                d.line(m(q), c, int(w * k), joint="curve")
                for x, y in m(q): d.ellipse([x - w * k / 2 + 1, y - w * k / 2 + 1, x + w * k / 2 - 1, y + w * k / 2 - 1], fill=c)
            for j, n in enumerate(names): d.polygon(m(S[n]), fill=LAND_[(j * 3 + j // 7) % 5])
            for n in names: d.line(m(np.r_[S[n], S[n][:1]]), (14, 34, 32), int(1.6 * k), joint="curve")
            f = ImageFont.truetype(str(B.F2), int(19 * k)); g = ImageFont.truetype(str(B.F2), int(24 * k))
            for n, lo, la, dx, dy in (("LA", -118.2, 34.0, 20, -8), ("NYC", -74.0, 40.7, -26, -6), ("MIAMI", -80.3, 25.9, -2, 0), ("SEATTLE", -122.3, 47.6, 42, 2), ("CHICAGO", -87.7, 41.9, -44, 2), ("HOUSTON", -95.4, 29.8, 0, -18), ("LAS VEGAS", -115.1, 36.2, 0, -18), ("DENVER", -104.99, 39.74, 0, -18), ("ATLANTA", -84.4, 33.75, 0, -18)):
                if n == "MIAMI": continue
                x, y = to(albers(lo, la)); x, y = m([(x, y)])[0]; d.ellipse([x - 3.2 * k, y - 3.2 * k, x + 3.2 * k, y + 3.2 * k], fill=(255, 214, 90)); d.text((x + dx * k, y + dy * k), n, font=f, fill=(196, 222, 208), anchor="mm")
            x, y = m([to(albers(-82.8, 40.3))])[0]; d.text((x, y), "OHIO", font=g, fill=(255, 255, 255), anchor="mm"); x, y = m([to(albers(-99.3, 31.6))])[0]; d.text((x, y), "TEXAS", font=g, fill=(255, 255, 255), anchor="mm")
        s.map = plate(paint, (745, 130, W, 960), 3)

    def where(s, x): u = (x % s.L); j = int(u); k = u - j; p = s.P[j] * (1 - k) + s.P[(j + 1) % s.L] * k; q = s.T[j] * (1 - k) + s.T[(j + 1) % s.L] * k; return p, q / np.hypot(*q)

    def draw(s, f, i, t):
        z = s.z; lay(f, s.map); X, V, A, ln = z["X"][i] + float(z["start"]), z["V"][i], z["A"][i], z["ln"]; mid = [s.where(X[j] - ln[j] / 2) for j in range(N)]
        for j, (p, q) in enumerate(mid): beam(f, p[0] + q[0] * ln[j] * .48, p[1] + q[1] * ln[j] * .48, q[0], q[1], 34.0, 7.0, np.array([255, 236, 170.0]), .34)
        for j, (p, q) in enumerate(mid):
            br = float(np.clip(-A[j] / 520, 0, 1)); br = max(br, float(np.clip(1 - V[j] / 60, 0, 1))); r = math.atan2(q[1], q[0]); w = 23.0 if j == s.bus else 19.0
            if j == s.bus and t > BUS: k = .5 + .5 * math.sin(2 * math.pi * 1.6 * (t - BUS)); shine(f, p[0], p[1], 74.0, np.array([255, 200, 40.0]), .30 + .14 * k)
            if br > .02:
                for e in (-1, 1): bx, by = p[0] - q[0] * ln[j] * .49 - q[1] * e * w * .32, p[1] - q[1] * ln[j] * .49 + q[0] * e * w * .32; shine(f, bx, by, 24.0, np.array([255, 30, 20.0]), .85 * br)
            stamp(f, s.sb if j == s.bus else s.spr[(int(s.col[j]), int(s.kind[j]))], p[0], p[1], .5, 1.0, r)
            for e in (-1, 1): bx, by = p[0] - q[0] * (ln[j] * .5 - 1.6) - q[1] * e * w * .32, p[1] - q[1] * (ln[j] * .5 - 1.6) + q[0] * e * w * .32; dot(f, bx, by, 2.7, (150 + 105 * br, 24 + 40 * br, 24 + 30 * br), 1.0)
        p, q = mid[s.hero]; u = t - TAP
        if 0 <= u < 1.5: k = min(1, u / .1) * min(1, (1.5 - u) / .3); n = np.array([CX, CY]) - p; n = n / np.hypot(*n); say(f, "BRAKE!", p[0] + n[0] * 120, p[1] + n[1] * 96, 34, RED, k, "mm", 1); rings(f, p[0], p[1], u, 70, RED, .4, 6)
        p, q = mid[s.bus]; u = t - BUS
        if 0 <= u < 3.4: k = min(1, u / .12) * min(1, (3.4 - u) / .4); n = np.array([CX, CY]) - p; n = n / np.hypot(*n); say(f, "STEADY SPEED", p[0] + n[0] * 190, p[1] + n[1] * 118, 32, YELLOW, k, "mm", 1); rings(f, p[0], p[1], u, 110, YELLOW, .5, 7)


PAIRS = [(0, .8), (0, 3.0), (0, 6.0), (0, 11.0), (0, 17.6)]
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
