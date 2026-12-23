"""s2d03, сцены 12–17: рулетка, латунь, мыло, клавиши, пушистый шар, раскалённый шар. Запуск: python3 s3_c.py <k> sim|sheet|render"""
from s3_kit import *
from PIL import ImageFilter

PI2 = 2 * math.pi
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def smooth(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def panel(bg, k=.07, a=655, b=780): m = k + (1 - k) * smooth(a, b, XX); return (bg * m[..., None]).astype(np.float32)
def mixc(c0, c1, u): u = np.asarray(u)[..., None]; return np.array(c0, float) * (1 - u) + np.array(c1, float) * u
def noise(h, w, sx, sy, seed): g = np.random.default_rng(seed).random((max(2, int(h / sy)), max(2, int(w / sx)))); return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255


class BHud(B.Hud):
    """Тот же экран, но на цветном фоне и со знаком после числа."""
    def __init__(s, bg, no, rule, label, suf=""):
        s.x = 66; s.suf = suf
        for size in range(84, 40, -2):
            try: s.bg = bg.copy(); s.rows(f"{no:02d}", rule, label, size); return
            except AssertionError: pass
        raise ValueError(rule)
    def count(s, dst, v, bump=0.0):
        tx = f"{v:,}{s.suf}"; a = s.pic(tx, int(196 + 2 * round(12 * bump))); B.over(dst, a, s.x, int(s.cy + (s.pic(tx, 196).shape[0] - a.shape[0]) * .5))
    @staticmethod
    @B.lru_cache(400)
    def pic(tx, size): return B.text(tx, B.F2, size, B.YELLOW)


def rule(*rows):
    """«Слово *красное* слово» → строки из цветных кусков."""
    return [[(w.strip("*"), r_ if w.startswith("*") else w_) for w in row.split()] for row in rows]


class Parts:
    """Частицы без состояния: t0,x,y,vx,vy,g,жизнь,размер,цвет(3),вид (0 точка, 1 искра-черта, 2 дым/пар, 3 пузырь)."""
    def __init__(s, E): s.E = np.array(E, float).reshape(-1, 12); s.E = s.E[np.argsort(s.E[:, 0], kind='stable')]
    def draw(s, f, t, ox=0, oy=0, kinds=(0, 1, 2, 3)):
        E = s.E; i0 = np.searchsorted(E[:, 0], t - 4); i1 = np.searchsorted(E[:, 0], t, "right"); e = E[i0:i1]; u = t - e[:, 0]; e = e[(u < e[:, 6]) & np.isin(e[:, 11], kinds)]
        if not len(e): return
        u = t - e[:, 0]; q = u / e[:, 6]; x = e[:, 1] + e[:, 3] * u - ox; y = e[:, 2] + e[:, 4] * u + e[:, 5] * u * u / 2 - oy; C = e[:, 8:11]
        k = e[:, 11] == 2
        if k.any(): S = np.c_[x, y, x, y][k]; glow(f, S, (e[:, 7] * (1 + 2.2 * q))[k], C[k], (1 - q[k]) * np.minimum(1, q[k] * 6))
        k = e[:, 11] == 0
        if k.any(): B.splat(f, x[k], y[k], (e[:, 7] * np.sqrt(1 - q))[k], C[k].astype(np.float32))
        k = e[:, 11] == 1
        if k.any(): vy = e[:, 4] + e[:, 5] * u; line(f, np.c_[x, y, x - e[:, 3] * .022, y - vy * .022][k], (e[:, 7] * (1 - q * .5))[k], C[k], (1 - q * q)[k])
        k = e[:, 11] == 3
        if k.any(): r = (e[:, 7] * np.minimum(1, q * 8 + .3))[k]; a = np.minimum(1, (1 - q[k]) * 5); hoop(f, x[k], y[k], np.zeros(k.sum()), r, C[k], a * .22); hoop(f, x[k], y[k], r * .80, r, C[k], a * .85); hoop(f, x[k] - r * .35, y[k] - r * .35, np.zeros(k.sum()), r * .2, np.full((k.sum(), 3), 255.0), a)


# ---------- многоугольник вокруг круга: задан углами сторон ----------
@njit(cache=True)
def gon(dst, cx, cy, rho, N, a, tex, bev, bc, lx, ly):
    """N — углы внешних нормалей по возрастанию; tex — картинка с центром в центре; фаска bev цвета bc, освещена с (lx,ly)."""
    HH, WW = dst.shape[:2]; n = len(N); far = 0.0
    for i in range(n): g = (N[(i + 1) % n] - N[i]) % 6.283185307; far = max(far, rho / math.cos(min(1.5, g / 2)))
    th, tw = tex.shape[0] / 2, tex.shape[1] / 2
    for y in range(max(0, int(cy - far - 2)), min(HH, int(cy + far + 3))):
        for x in range(max(0, int(cx - far - 2)), min(WW, int(cx + far + 3))):
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy)
            if d > far + 1: continue
            sd = d - rho; j = 0
            if sd > -bev - 1:
                q = (math.atan2(dy, dx) - a) % 6.283185307; k = np.searchsorted(N, q); j = k % n; i = (k - 1) % n; c1, c2 = math.cos(q - N[i]), math.cos(q - N[j])
                if c1 > c2: j = i; c2 = c1
                sd = d * c2 - rho
            v = _c2(-sd)
            if v <= 0: continue
            ty, tx = min(tex.shape[0] - 1, max(0, int(dy + th))), min(tex.shape[1] - 1, max(0, int(dx + tw))); m = min(1.0, max(0.0, sd + bev + .5)); w = N[j] + a; sh = .62 + .62 * max(0.0, math.cos(w) * lx + math.sin(w) * ly) - .22 * max(0.0, -math.cos(w) * lx - math.sin(w) * ly)
            for c in range(3): z = tex[ty, tx, c] * (1 - m) + min(255.0, bc[c] * sh) * m; dst[y, x, c] += (z - dst[y, x, c]) * v


@njit(cache=True)
def _c2(d): return 0.0 if d <= -.5 else 1.0 if d >= .5 else d + .5


def corner(N, i): n = len(N); g = (N[(i + 1) % n] - N[i]) % PI2; return N[i] + g / 2, g
def verts(N, rho): g = np.diff(np.r_[N, N[0] + PI2]); m = N + g / 2; d = rho / np.cos(g / 2); return np.c_[d * np.cos(m), d * np.sin(m)], g
def cut(N, i): m, g = corner(N, i); return np.sort(np.r_[N, m % PI2])


@njit(cache=True)
def rigid(s, V, rho, G, S, h, g, mu, e, ends, drag):
    """Подшаг твёрдого многоугольника: s = x,y,vx,vy,угол,вращение; V — вершины; S — отрезки (твёрдые сверху по нормали). Возвращает вершину, отрезок и скорость первого удара."""
    s[3] += g * h; s[2] *= 1 - drag * h; s[3] *= 1 - drag * h * .2; s[5] *= 1 - drag * h; k2 = rho * rho * .55; bi, bs, bv = -1, -1, 0.0; ca, sa = math.cos(s[4]), math.sin(s[4]); n = len(V); far = 0.0
    for i in range(n): far = max(far, V[i, 0] ** 2 + V[i, 1] ** 2)
    far = math.sqrt(far); px, py = 0.0, 0.0
    for it in range(6):
        for q in range(len(S)):
            ax, ay, bx, by = S[q, 0], S[q, 1], S[q, 2], S[q, 3]
            if max(ax, bx) < s[0] - far or min(ax, bx) > s[0] + far or max(ay, by) < s[1] - far or min(ay, by) > s[1] + far: continue
            L = math.hypot(bx - ax, by - ay); tx, ty = (bx - ax) / L, (by - ay) / L; nx, ny = ty, -tx
            for i in range(n + (2 if ends else 0)):
                if i < n:
                    rx, ry = V[i, 0] * ca - V[i, 1] * sa, V[i, 0] * sa + V[i, 1] * ca; wx, wy = s[0] + rx - ax, s[1] + ry - ay; u = wx * tx + wy * ty; pen = -(wx * nx + wy * ny); mx, my = nx, ny
                    if u < 0 or u > L or pen < 0 or pen > 34: continue
                else:
                    ex, ey = (ax, ay) if i == n else (bx, by); rx, ry = ex - s[0], ey - s[1]; lx, ly = rx * ca + ry * sa, -rx * sa + ry * ca; m = -1e9; jj = 0
                    for j in range(len(G)):
                        z = lx * math.cos(G[j]) + ly * math.sin(G[j]) - rho
                        if z > m: m = z; jj = j
                    if m > 0 or m < -30: continue
                    pen = -m; w = G[jj] + s[4]; mx, my = -math.cos(w), -math.sin(w)
                vx, vy = s[2] - s[5] * ry, s[3] + s[5] * rx; vn = vx * mx + vy * my; rn = rx * my - ry * mx; kn = 1 + rn * rn / k2
                if vn < 0:
                    if it == 0 and -vn > bv and i < n: bi, bs, bv = i, q, -vn
                    J = -(1 + (e if vn < -60 else 0.0)) * vn / kn; s[2] += J * mx; s[3] += J * my; s[5] += rn * J / k2
                    ox, oy = -my, mx; vx, vy = s[2] - s[5] * ry, s[3] + s[5] * rx; vt = vx * ox + vy * oy; rt = rx * oy - ry * ox; F = -vt / (1 + rt * rt / k2); F = max(-mu * J, min(mu * J, F)); s[2] += F * ox; s[3] += F * oy; s[5] += rt * F / k2
                if it == 0 and pen > .2: px += mx * (pen - .2) * .25; py += my * (pen - .2) * .25
    s[0] += s[2] * h + max(-3.0, min(3.0, px)); s[1] += s[3] * h + max(-3.0, min(3.0, py)); s[4] += s[5] * h
    return bi, bs, bv


def metal(size, base, seed=1, amp=.34):
    """Точёный металл: кольца резца и веер света."""
    y, x = np.mgrid[0:size, 0:size] - size / 2 + .5; r = np.hypot(x, y); th = np.arctan2(y, x); g = np.random.default_rng(seed); ring = np.interp(r, np.arange(size), np.convolve(g.random(size + 4), [.25, .5, .25, 0, 0], "same")[:size]); k = .74 + amp * (np.cos(2 * (th + 2.2)) ** 3) + .10 * np.cos(5 * th + 1) + (ring - .5) * .16; return np.clip(np.array(base)[None, None] * k[..., None], 0, 255).astype(np.float32)


class Chip:
    """Отколотый кусочек: летит, крутится, ложится на землю."""
    def __init__(s, pts, vx, vy, w, col): s.c = pts.mean(0); s.q = pts - s.c; s.v = np.array([vx, vy], float); s.w = w; s.a = 0.0; s.col = col; s.still = False
    def step(s, h, g, ground):
        if s.still: return
        s.v[1] += g * h; s.c = s.c + s.v * h; s.a += s.w * h; y, sl = ground(s.c[0]); d = max(1.5, np.abs(s.q[:, 1]).max() * .45)
        if s.c[1] > y - d: s.c[1] = y - d; vn = s.v[1]; s.v *= (.6, -.28); s.w *= .5; s.still = abs(vn) < 60; s.a = s.a if not s.still else round(s.a / math.pi) * math.pi + sl
    def poly(s): c, z = math.cos(s.a), math.sin(s.a); return s.c + s.q @ np.array([[c, z], [-z, c]])


# ---------- 12. рулетка сгибается от ударов ----------
TX, TY, TW = 1290.0, 935.0, 25.0; N12 = 45
PER = lambda k: .70 - .26 * ease(k / 24)
def sim12():
    ev, T, TH, L, Y, SQ = [], [0.0], [], [], [], []; t = .55; hit = []
    for k in range(N12): hit.append(t); t += PER(k)
    done = hit[-1]; n = int((done + 2.6) * FPS); g = lambda per: 8 * 1 / per ** 2
    for i in range(n):
        t = i / FPS; k = int(np.searchsorted(hit, t, "right")); th = 0.0
        if k: u = t - hit[k - 1]; th = 8 * (k - 1) + 8 * (1 - math.exp(-u / .035) * math.cos(u * 46)) + (0 if k < N12 else 0)
        TH.append(min(360.0, th) if k == N12 else th); L.append(1080 + 21 * (k - 1 + min(1, (t - hit[k - 1]) / .12) if k else 0))
        a, b = (hit[k - 1], hit[k]) if 0 < k < N12 else (hit[0] - .70, hit[0]) if k == 0 else (hit[-1] + .36 * int((t - hit[-1]) / .36), hit[-1] + .36 * (int((t - hit[-1]) / .36) + 1)); per = b - a; u = (t - a) / per; hh = 640 * per ** 2 * 1.02; Y.append(4 * hh * u * (1 - u)); SQ.append(math.exp(-min(t - a, b - t) / .018) if k or b - t < .1 else 0)
    ev = [(q, 0, k / (N12 - 1), 0, .7 + .3 * k / N12) for k, q in enumerate(hit)] + [(q + .02, 1, k / (N12 - 1), 0, .5) for k, q in enumerate(hit)] + [(done + .06, 9, 1, 0, 1)] + [(done + .36 * j, 0, 1, 0, .5) for j in range(1, 7)]; store(12, n, done, ev, th=TH, L=L, y=Y, sq=SQ, hit=hit)


@njit(cache=True)
def tape(dst, x0, y0, L, th, w, gl):
    """Лента: дуга длины L с углом th, низ в (x0,y0); деления каждые 10, крупные 100."""
    HH, WW = dst.shape[:2]; th = max(th, .004); Rr = L / th; cy = y0 - Rr
    for y in range(HH):
        for x in range(700, WW):
            dx, dy = x + .5 - x0, y + .5 - cy; d = math.hypot(dx, dy); e = d - Rr
            if abs(e) > w + 1: continue
            s = math.atan2(dx, dy) * Rr; o = abs(s) - L / 2; a = _c2(w - abs(e)) * _c2(-o)
            if a <= 0: continue
            q = .80 + .26 * (1 - abs(e + 6) / w); c0, c1, c2 = 255 * q, 205 * q, 40 * q
            if abs(e) > w - 3.0: c0, c1, c2 = 40.0, 34.0, 30.0
            else:
                m = abs((s + 5) % 10 - 5); big = abs((s + 50) % 100 - 50); md = abs((s + 25) % 50 - 25); ln = 26 if big < 2 else 17 if md < 2 else 10; mm = big if big < 2 else md if md < 2 else m; wd = 1.9 if big < 2 else 1.3 if md < 2 else .8
                k = _c2(wd - mm) * _c2(ln - (w - e)) if e > 0 or ln > w else 0.0
                c0 += (45 - c0) * k; c1 += (35 - c1) * k; c2 += (30 - c2) * k
            if L / 2 - abs(s) < 15: c0, c1, c2 = 205 * q, 212 * q, 225 * q
            c0 += (255 - c0) * gl; c1 += (255 - c1) * gl; c2 += (255 - c2) * gl
            dst[y, x, 0] += (c0 - dst[y, x, 0]) * a; dst[y, x, 1] += (c1 - dst[y, x, 1]) * a; dst[y, x, 2] += (c2 - dst[y, x, 2]) * a


class S12(Packed):
    def __init__(s):
        super().__init__(12); d = np.hypot(XX - TX, (YY - 470) * 1.1); bg = mixc((40, 118, 190), (10, 44, 92), smooth(0, 900, d)); im = Image.fromarray(bg.astype(np.uint8)); q = ImageDraw.Draw(im, "RGBA")
        for x in range(0, W, 40): q.line((x, 0, x, H), fill=(255, 255, 255, 34 if x % 200 == 90 % 200 or x % 200 == 0 else 15), width=2 if x % 200 == 0 else 1)
        for y in range(0, H, 40): q.line((0, y, W, y), fill=(255, 255, 255, 34 if y % 200 == 0 else 15), width=2 if y % 200 == 0 else 1)
        rr = (1080 + 21 * 45) / PI2; q.ellipse((TX - rr, TY - 2 * rr, TX + rr, TY), outline=(255, 255, 255, 70), width=3)
        for a in range(0, 360, 6): q.line([(TX + (rr + z) * math.cos(math.radians(a)), TY - rr + (rr + z) * math.sin(math.radians(a))) for z in (40, 56 if a % 30 else 66)], fill=(255, 255, 255, 80), width=2)
        q.polygon([(TX - 62, H), (TX - 34, TY + 26), (TX + 34, TY + 26), (TX + 62, H)], fill=(44, 50, 66)); q.polygon([(TX - 34, TY + 26), (TX - 26, TY + 26), (TX - 50, H), (TX - 62, H)], fill=(92, 100, 122)); q.rounded_rectangle((TX - 46, TY + 22, TX + 46, TY + 40), 8, fill=(120, 130, 152))
        s.hud = BHud(panel(np.asarray(im, np.float32)), 12, rule("EVERY *BOUNCE*", "BENDS IT *8°*", "WILL THE TAPE", "*CLOSE?*"), "DEGREES", "°"); s.c = np.minimum(360, 8 * np.searchsorted(s.z["hit"], np.arange(s.n) / FPS, "right")); s.b = bumps(s.c)
    def frame(s, i):
        f = s.hud.bg.copy(); t = i / FPS; z = s.z; th = math.radians(z["th"][i]); L = float(z["L"][i]); k = math.exp(-(t - s.done) / .25) if t > s.done else 0; Rr = L / max(th, .004)
        tape(f, TX, TY - TW + TW, L, th, TW, .6 * k)
        with Layer(f, 700, 0, W, H) as d:
            for v in range(-9, 10):
                q = v * 100
                if abs(q) > L / 2 - 26: continue
                a = q / Rr; r = Rr - 9; x, y = TX + r * math.sin(a), TY - Rr + r * math.cos(a)
                if y > -40: d.text(x, y, str(abs(v) * 10), 19, (40, 32, 28, 255), math.degrees(a), anchor="mm")
        e = float(z["sq"][i]); r = 40.0; y = TY - TW - r - float(z["y"][i]) + e * 4; glow1(f, TX, TY - TW - 2, TX, TY - TW - 2, 60, (-70, -70, -70), max(0, 1 - z["y"][i] / 160)); ball1(f, TX, y, r, (255, 74, 84))
        h = z["hit"]; j = np.searchsorted(h, t, "right")
        if j and t - h[j - 1] < .22:
            u = (t - h[j - 1]) / .22
            for q in range(8): a = -math.pi * (q + .5) / 8; seg1(f, TX + math.cos(a) * (50 + 50 * u), TY - TW - 6 + math.sin(a) * (26 + 60 * u), TX + math.cos(a) * (58 + 66 * u), TY - TW - 6 + math.sin(a) * (32 + 78 * u), 5, (255, 240, 180), 1 - u)
        s.hud.count(f, int(s.c[i]), s.b[i]); finale(f, t - s.done); return f


# ---------- 13. латунный треугольник катится и стачивается в колесо ----------
RB = 205.0; GX = np.arange(-2000, 26000, 40.0)
def slope13(x): return .10 + .46 * math.exp(-max(0, x) / 1500)
GY = np.r_[0, np.cumsum([slope13(x) * 40 for x in GX[:-1]])]
def gnd(x): return float(np.interp(x, GX, GY)), math.atan(slope13(x))


def sim13(w0=3.0, g=1500.0, drag=.10, seed=3):
    N = np.array([0.0, PI2 / 3, 2 * PI2 / 3]); rg = np.random.default_rng(int(seed)); al = gnd(0)[1]; a0 = al + math.pi / 2; N = np.sort((N + a0) % PI2); S = np.c_[GX[:-1], GY[:-1], GX[1:], GY[1:]]; y0 = gnd(0)[0]; s = np.array([-60 + RB * math.sin(al), y0 - RB * math.cos(al) - 150, 250.0, 0.0, -.5, w0]); V, G = verts(N, RB)
    F, Ns, m, ev, chips, CH, cm, C, sp = [], [], [], [], [], [], [], [], []; done = 0; h = 1 / 1920; fi = 0; cam = np.array(s[:2]); last = -9
    while not done or fi / FPS < done + 2.6:
        for sb in range(32):
            t = fi / FPS + sb * h; i, q, vn = rigid(s, V, RB, N, S, h, g, 1.2, .0, False, drag if len(N) > 20 else .02)
            if i >= 0 and len(N) < 360 and G[i] > .7 * G.max() and vn > 2:
                c_, z_ = math.cos(s[4]), math.sin(s[4]); Rm = np.array([[c_, z_], [-z_, c_]]); old = V[i] @ Rm + s[:2]; mm = corner(N, i)[0]; N2 = np.sort(np.r_[N, mm % PI2]); V2, G2 = verts(N2, RB); W2 = V2 @ Rm + s[:2]; j = np.argsort(np.hypot(*(W2 - old).T))[:2]; sz = math.sqrt(abs((W2[j[0]] - old)[0] * (W2[j[1]] - old)[1] - (W2[j[0]] - old)[1] * (W2[j[1]] - old)[0]) / 2 + 1); chips.append(Chip(np.array([old, W2[j[0]], W2[j[1]]]), s[2] * .35 + rg.uniform(-120, 60), -rg.uniform(120, 300) - vn * .12, rg.uniform(-7, 7), rg.uniform(.8, 1.15))); N, V, G = N2, V2, G2; ev.append((t, 0, min(1, math.log2(len(N) / 3) / 6.9), 0, min(1, .25 + sz / 70)))
                for _ in range(3): sp.append((t, *old, s[2] * .25 + rg.uniform(-380, 40), -rg.uniform(60, 460), 1300, rg.uniform(.25, .6), rg.uniform(2.5, 5), 255, 214, 110, 1))
                if len(N) == 360: done = t
            elif i >= 0 and vn > 90 and t - last > .05: last = t; ev.append((t, 1, 0, 0, min(1, vn / 700)))
        for c in chips[-160:]: c.step(1 / FPS, 1500, gnd)
        cam += (np.array([s[0], s[1]]) - cam) * (.10 if fi else 1); cam[0] = s[0]; p = [c.poly() for c in chips[-160:] if c.c[0] > s[0] - 1500]; F.append([*s, *cam]); Ns.append(N.copy()); m.append(len(N)); C.append(len(N)); CH += [np.r_[c.ravel(), k.col] for c, k in zip(p, [c for c in chips[-160:] if c.c[0] > s[0] - 1500])]; cm.append(len(p)); fi += 1
        if fi > 60 * 45: print("не дошло", len(N)); break
    print("сторон по 2 с", C[::120], "скорость", round(s[2])); store(13, fi, done, ev, m=m, N=np.concatenate(Ns), F=F, ch=np.array(CH), cm=cm, sp=np.array(sp))


class S13(Packed):
    def __init__(s):
        super().__init__(13); s.cx, s.cy = 1250, 520; bg = mixc((255, 190, 120), (214, 92, 96), smooth(0, 900, YY)); d = np.hypot(XX - 1480, YY - 250); bg = bg + (np.array((255, 240, 200)) - bg) * (np.exp(-(d / 330) ** 2) * .55 + (d < 92) * .4)[..., None]; s.bg0 = bg.astype(np.float32); s.tex = metal(int(RB * 4 + 8), (255, 204, 92)); s.pan = (.07 + .93 * smooth(655, 780, XX))[..., None].astype(np.float32); s.h0 = BHud(np.zeros((H, W, 3), np.float32), 13, rule("EVERY *BUMP*", "CHIPS A *CORNER*", "WILL IT BECOME", "A *WHEEL?*"), "SIDES"); s.c = s.z["m"]; s.b = bumps(s.c); s.co = np.r_[0, np.cumsum(s.z["cm"])]; s.p = Parts(s.z["sp"]); g = noise(512, 4096, 60, 3, 5); s.grain = np.tile(g * .5 + noise(512, 4096, 9, 2, 6) * .5, 1)
        r = np.random.default_rng(1); s.hills = [np.convolve(np.tile(r.random(64), 3), np.hanning(q) / np.hanning(q).sum(), "same")[64:128] for q in (9, 5)]
    def frame(s, i):
        t = i / FPS; x, y, vx, vy, a, w, qx, qy = s.z["F"][i]; f = s.bg0.copy(); ox, oy = qx - s.cx, qy - s.cy; X = np.arange(W) + ox
        for hl, k, y0, am, col in ((s.hills[0], .06, 560, 330, (190, 84, 104)), (s.hills[1], .14, 640, 380, (142, 62, 96))):
            u = (np.arange(W) + ox * k) / 260; j = np.floor(u).astype(int); e = u - j; e = e * e * (3 - 2 * e); top = y0 + am * (1 - (hl[j % 64] * (1 - e) + hl[(j + 1) % 64] * e)) - 100; f += (np.array(col, np.float32) - f) * np.clip(YY - top[None], 0, 1)[..., None]
        gy = np.interp(X, GX, GY) - oy; d = YY - gy[None].astype(np.float32); mk = np.clip(d + .5, 0, 1)[..., None]; g = s.grain[np.clip(d, 0, 511).astype(int), (X.astype(int) % 4096)[None]]; col = np.array((226, 196, 150), np.float32) * ((.62 + .42 * g) * (1 - .40 * np.clip(d / 420, 0, 1)) + .30 * np.exp(-np.maximum(d, 0) / 5))[..., None]; f += (col - f) * mk
        px, py = x - ox, y - oy; b, sl = gnd(x); glow(f, arr(px - 150, b - oy - 150 * math.tan(sl) + 12, px + 110, b - oy + 110 * math.tan(sl) + 12), np.array([46.0]), arr(-120, -110, -100), np.array([.8])); q = s.z["ch"][s.co[i]:s.co[i + 1]]
        with Layer(f, 600, 0, W, H) as L:
            for e in q:
                p = e[:6].reshape(3, 2) - (ox, oy); c = int(230 * e[6]); L.poly(p, (min(255, c + 15), int(c * .80), int(c * .36), 255), (110, 74, 22, 255), 1.5)
        N, = s.at(i, "N"); gon(f, px, py, RB, N, a, s.tex, 14.0, np.array([250.0, 205.0, 105.0]), -.55, -.83); hoop1(f, px, py, 68, 72, (120, 84, 30), .7); hoop1(f, px, py, 0, 68, (92, 62, 22), .55); s.p.draw(f, t, ox, oy); n = B.text(str(len(N)), B.F2, 78, (255, 246, 214)); B.over(f, n, int(px - n.shape[1] / 2), int(py - n.shape[0] / 2)); f = f * s.pan; hb = s.h0.bg[:, :700]; k = np.minimum(1, hb.max(2, keepdims=True) / 120); f[:, :700] = f[:, :700] * (1 - k) + hb; s.h0.count(f, int(s.c[i]), s.b[i]); finale(f, t - s.done); return f


# ---------- 14. капли срезают углы мыла ----------
RS, SX, SY = 270.0, 1290.0, 590.0
def sim14(seed=2):
    rg = np.random.default_rng(int(seed)); N = np.sort(np.array([.3, .3 + PI2 / 4, .3 + PI2 / 2, .3 + PI2 * .75])); W0 = 1.7; g = 2600.0; F, Ns, m, ev, D, sp = [], [], [], [], [], []; t = a = 0.0; done = 0; fi = 0; cuts = []; NN = N.copy()
    h = 1 / 960; aa = lambda t: W0 * t - .5 * W0 * .8 * (1 - math.exp(-t / .8)) * 1.0
    while not done or fi / FPS < done + 2.4:
        for sb in range(16):
            t = fi / FPS + sb * h; a0, a1 = aa(t), aa(t + h); G = np.diff(np.r_[N, N[0] + PI2]); md = (N + G / 2 + a0) % PI2; st = a1 - a0; top = 1.5 * math.pi; k = np.where((top - md >= 0) & (top - md < st) & (G > .7 * G.max()))[0]
            if len(k) and len(N) < 360 and t > .55:
                i = int(k[0]); r = RS / math.cos(G[i] / 2); y = SY - r; sz = r - RS; N = cut(N, i); fall = math.sqrt(2 * (y + 60) / g); D.append((t, y, fall, max(5, 15 - 1.3 * math.log2(len(N))))); ev.append((t, 0, min(1, math.log2(len(N) / 4) / 6.5), 0, .35 + .65 * min(1, sz / 90)))
                for _ in range(3 if len(N) > 60 else 7): b = rg.uniform(-.9, .9) - math.pi / 2; v = rg.uniform(120, 420); sp.append((t, SX + rg.uniform(-6, 6), y, v * math.cos(b) * 1.3, v * math.sin(b), 1400, rg.uniform(.3, .7), rg.uniform(3, 7), 190, 226, 255, 0))
                for _ in range(2 if len(N) > 60 else 4): b = rg.uniform(-math.pi, 0); q = RS + rg.uniform(-4, 26); z = rg.uniform(7, 24); sp.append((t + rg.uniform(0, .15), SX + math.cos(b) * q, SY + math.sin(b) * q, rg.uniform(-34, 70), rg.uniform(-80, -20), -10, rg.uniform(1.4, 3.4), z, 255, 236, 250, 3))
                if len(N) == 360: done = t
        F.append(aa(fi / FPS)); Ns.append(N.copy()); m.append(len(N)); fi += 1
        if fi > 60 * 45: print("не дошло"); break
    print("сторон по 2 с", m[::120]); store(14, fi, done, ev, m=m, N=np.concatenate(Ns), a=F, D=np.array(D), sp=np.array(sp))


class S14(Packed):
    def __init__(s):
        super().__init__(14); q = 90; gx, gy = np.abs((XX + 20) % q - q / 2), np.abs((YY + 45) % q - q / 2); e = np.maximum(gx, gy); tid = np.floor((XX + 20) / q) * 7 + np.floor((YY + 45) / q) * 13; v = (np.sin(tid * 12.9898) * 43758.5453) % 1; c = mixc((108, 150, 214), (150, 128, 214), v); c = c * (.86 + .14 * np.clip(((XX + 20) % q + (YY + 45) % q) / q - .6, -1, 1) * -1)[..., None]; c = np.where((e > q / 2 - 3)[..., None], (74, 82, 140), c); li = np.exp(-(np.hypot(XX - 1500, YY - 200) / 800) ** 2); c = c * (.62 + .55 * li)[..., None]; s.hud = BHud(panel(c), 14, rule("EVERY *DROP*", "CUTS A *CORNER*", "WILL THE SOAP", "GET *ROUND?*"), "SIDES"); s.c = s.z["m"]; s.b = bumps(s.c); s.p = Parts(s.z["sp"])
        for r, k in ((RS * 1.5, .5), (RS * 1.25, .5)): glow1(s.hud.bg, SX + 26, SY + 40, SX + 26, SY + 40, r, (-90, -90, -80), k)
        z = int(RS * 3); y, x = np.mgrid[0:z, 0:z] - z / 2 + .5; r = np.hypot(x, y); lit = 1 - .14 * (x + y) / RS + .10 * np.exp(-(np.hypot(x + 95, y + 110) / 90) ** 2); s.tex = np.clip(np.array((255, 150, 178))[None, None] * lit[..., None], 0, 255).astype(np.float32); im = Image.new("RGBA", (880, 880), 0); d = ImageDraw.Draw(im)
        for o, col in ((4, (255, 214, 226, 200)), (0, (206, 98, 132, 255))): d.ellipse((90 + o, 90 + o, 790 + o, 790 + o), outline=col, width=12); d.text((440 + o, 440 + o), "SOAP", font=B.font(B.F1, 190), fill=col, anchor="mm")
        s.eng = im
    def frame(s, i):
        f = s.hud.bg.copy(); t = i / FPS; a = float(s.z["a"][i]); N, = s.at(i, "N"); gon(f, SX, SY, RS, N, a, s.tex, 26.0, np.array([255.0, 168.0, 192.0]), -.5, -.87); im = s.eng.rotate(-math.degrees(a), Image.BICUBIC).resize((440, 440), Image.LANCZOS); B.over(f, B.premul(im), int(SX - 220), int(SY - 220)); D = s.z["D"]; u = t - (D[:, 0] - D[:, 2]); k = (u > 0) & (t < D[:, 0]); y = -60 + 1300 * u[k] ** 2; r = D[k, 3]; n = k.sum()
        if n: line(f, np.c_[np.full(n, SX), y - r * 1.9, np.full(n, SX), y - r * .3], r * .9, np.full((n, 3), (170, 214, 255.0)), np.full(n, .9)); B.splat(f, np.full(n, SX), y, r, np.full((n, 3), (150, 206, 255), np.float32))
        s.p.draw(f, t); s.hud.count(f, int(s.c[i]), s.b[i]); finale(f, t - s.done); return f


# ---------- 15. стальной треугольник катится по клавишам ----------
RK = 74.0; X0, X1 = 790.0, 1850.0; NR = 6; KEYS = 8; SL = [.42, .36, .29, .24, .20, .17]; COL = B.hue_rgb(np.array([.98, .05, .11, .17, .33, .47, .58, .77])).astype(float)
def ramps():
    R_, y = [], 250.0
    for k in range(NR):
        s = SL[k]; d = 1 if k % 2 == 0 else -1; a = X0 + 6 if d > 0 else X1 - 6; ln = (X1 - X0) - (232 if k < NR - 1 else 30); b = a + d * ln; R_.append((a, y, b, y + s * ln, d)); y += s * ln + 250 - (SL[k + 1] * 60 if k < NR - 1 else 0)
    return R_
RAMP = ramps()
def key(k, j): a, y, b, z, d = RAMP[k]; u0, u1 = j / KEYS, (j + 1) / KEYS; return a + (b - a) * u0, y + (z - y) * u0, a + (b - a) * u1, y + (z - y) * u1


def sim15(g=930.0, seed=1):
    N = np.sort(np.array([.2, .2 + PI2 / 3, .2 + 2 * PI2 / 3])); V, G = verts(N, RK); rg = np.random.default_rng(int(seed)); S = []; own = []
    for k in range(NR):
        a, y, b, z, d = RAMP[k]; S.append((a, y, b, z) if d > 0 else (b, z, a, y)); own.append(k)
    S += [(X0, RAMP[-1][3] + 900, X0, -900), (X1, -900, X1, RAMP[-1][3] + 900)]; S = np.array(S, float)
    for q in range(NR, NR + 2):                                                     # стенки: нормаль внутрь
        ax, ay, bx, by = S[q]; L = math.hypot(bx - ax, by - ay); nx = (by - ay) / L; inn = 1 if q == NR else -1
        if nx * inn < 0: S[q] = bx, by, ax, ay
    s = np.array([X0 + 150, 40.0, 60.0, 0.0, 0.0, 1.0]); F, Ns, m, ev, chips, CH, cm, K, sp = [], [], [], [], [], [], [], [], []; hitk = {}; done = 0; fi = 0; cam = 400.0; h = 1 / 1920; last = -9; lit = []
    fl = lambda x: (1e6, 0)
    while not done or fi / FPS < done + 2.0:
        for sb in range(32):
            t = fi / FPS + sb * h; i, q, vn = rigid(s, V, RK, N, S, h, g, .9, .12, True, .12)
            if i < 0: continue
            if q >= NR:
                if vn > 60 and t - last > .06: last = t; ev.append((t, 1, .2, (s[0] - CX) / R, min(1, vn / 500)))
                continue
            c_, z_ = math.cos(s[4]), math.sin(s[4]); Rm = np.array([[c_, z_], [-z_, c_]]); p = V[i] @ Rm + s[:2]; a, y, b, z, d = RAMP[q]; j = int(np.clip((p[0] - a) / (b - a) * KEYS, 0, KEYS - 1)); kk = q * KEYS + j
            if kk in hitk:
                if vn > 45 and t - hitk[kk] > .10: hitk[kk] = t; lit.append((t, kk)); ev.append((t, 0, j / 7, (p[0] - CX) / R, min(1, .25 + vn / 500)))
                continue
            hitk[kk] = t; lit.append((t, kk)); ev.append((t, 0, j / 7, (p[0] - CX) / R, min(1, .6 + vn / 500))); W1 = V @ Rm + s[:2]; dd = np.hypot(*(W1 - p).T) + (G < .7 * G.max()) * 1e3; i = int(np.argmin(dd)); old = W1[i]; mm = corner(N, i)[0]; N = np.sort(np.r_[N, mm % PI2]); V, G = verts(N, RK); W2 = V @ Rm + s[:2]; o = np.argsort(np.hypot(*(W2 - old).T))[:2]; chips.append([t, np.array([old, W2[o[0]], W2[o[1]]]), rg.uniform(-160, 160), -rg.uniform(160, 380), rg.uniform(-9, 9)])
            for _ in range(5): sp.append((t, *old, rg.uniform(-260, 260), -rg.uniform(60, 420), 1300, rg.uniform(.25, .6), rg.uniform(2.5, 4.5), 255, 240, 190, 1))
            if q == NR - 1 and j == KEYS - 1: done = t
        cam += (max(cam, s[1] + 30) - cam) * .045; F.append([*s, cam]); Ns.append(N.copy()); m.append(len(N)); fi += 1
        if fi > 60 * 45: print("застрял", s.round(1), len(N)); break
    print("сторон по 2 с", m[::120], "клавиш", len(hitk)); store(15, fi, done, ev, m=m, N=np.concatenate(Ns), F=F, sp=np.array(sp), lit=np.array(lit), ch=np.array([[c[0], *c[1].ravel(), *c[2:]] for c in chips]))


class S15(Packed):
    def __init__(s):
        super().__init__(15); hh = int(RAMP[-1][3] + 900); g = noise(hh, W, 500, 7, 3) * .6 + noise(hh, W, 120, 3, 4) * .4; pl = np.floor((np.arange(W) - 40) / 180); bg = np.array((92, 58, 128), np.float32)[None, None] * (.72 + .34 * g + .06 * np.sin(pl * 5)[None])[..., None]; bg *= np.where(np.abs((np.arange(W) - 40) % 180 - 90) > 87, .6, 1)[None, :, None]; im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA"); r = np.random.default_rng(5)
        for k in range(11):                                                          # листы с нотами на стене
            x, y = r.uniform(820, 1660), 60 + k * (hh - 100) / 11; d.rectangle((x, y, x + 170, y + 210), fill=(255, 240, 225, 38))
            for q in range(5): d.line((x + 14, y + 30 + q * 36, x + 156, y + 30 + q * 36), fill=(255, 255, 255, 40), width=2); z = x + 24 + r.uniform(0, 110); d.ellipse((z, y + 24 + q * 36, z + 16, y + 36 + q * 36), fill=(255, 255, 255, 60)); d.line((z + 15, y + 30 + q * 36, z + 15, y - 4 + q * 36), fill=(255, 255, 255, 60), width=2)
        for x in (X0 - 26, X1): d.rectangle((x, 0, x + 26, hh), fill=(214, 150, 84)); d.rectangle((x, 0, x + 5, hh), fill=(250, 196, 128)); d.rectangle((x + 21, 0, x + 26, hh), fill=(140, 88, 48))
        s.W0 = np.asarray(im, np.float32); s.pan = (.07 + .93 * smooth(655, 780, XX))[..., None].astype(np.float32); s.h0 = BHud(np.zeros((H, W, 3), np.float32), 15, rule("EVERY *KEY* STEALS", "A *CORNER* WILL IT", "PLAY THE *SCALE?*"), "SIDES"); s.c = s.z["m"]; s.b = bumps(s.c); s.tex = metal(int(RK * 4 + 8), (228, 234, 246), 2, .3); s.p = Parts(s.z["sp"])
    def frame(s, i):
        t = i / FPS; x, y, vx, vy, a, w, cam = s.z["F"][i]; oy = cam - 540; yy = max(0, oy); y0 = int(yy); e = yy - y0; f = (s.W0[y0:y0 + H] * (1 - e) + s.W0[y0 + 1:y0 + H + 1] * e) if y0 + H + 1 < len(s.W0) else s.W0[-H:].copy(); oy = yy; lit = s.z["lit"]; q = lit[lit[:, 0] <= t]; hot = np.zeros(NR * KEYS)
        for tt, k in q[-14:]: hot[int(k)] = max(hot[int(k)], math.exp(-(t - tt) / .22))
        if t > s.done: hot[-KEYS:] = np.maximum(hot[-KEYS:], [math.exp(-abs((t - s.done) * 9 - j) / 1.2) for j in range(KEYS)])
        with Layer(f, X0 - 4, 0, X1 + 4, H) as L:
            for k in range(NR):
                a_, y_, b_, z_, d = RAMP[k]
                if max(y_, z_) - oy < -80 or min(y_, z_) - oy > H + 80: continue
                L.poly([(a_, y_ - oy + 30), (b_, z_ - oy + 30), (b_, z_ - oy + 54), (a_, y_ - oy + 54)], (206, 142, 78, 255)); L.path([(a_, y_ - oy + 32), (b_, z_ - oy + 32)], (250, 200, 132, 255), 4)
                for j in range(KEYS):
                    p0, q0, p1, q1 = key(k, j); g = 4 * d; dy = 5 * hot[k * KEYS + j]; c = COL[j] + (255 - COL[j]) * .55 * hot[k * KEYS + j]; c = tuple(int(v) for v in c); sl = (q1 - q0) / (p1 - p0); P0, P1 = p0 + g, p1 - g; A = lambda px, up: (px, q0 + (px - p0) * sl - oy + up + dy * 0)
                    L.poly([A(P0, 0), A(P1, 0), A(P1, 32), A(P0, 32)], (*c, 255)); L.poly([A(P0, 0), A(P1, 0), A(P1, 8), A(P0, 8)], (*[min(255, int(v * .55 + 128)) for v in c], 255)); L.text((P0 + P1) / 2, A((P0 + P1) / 2, 0)[1] + 20, "CDEFGABC"[j], 20, (255, 255, 255, 235), -math.degrees(math.atan(sl)))
            for e in s.z["ch"]:
                u = t - e[0]
                if 0 < u < 1.6: p = e[1:7].reshape(3, 2); c = p.mean(0); th = e[9] * u; ro = np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]]); p = (p - c) @ ro + c + (e[7] * u, e[8] * u + 650 * u * u - oy); L.poly(p, (226, 232, 244, 255), (110, 118, 140, 255), 1.5)
        for k in np.where(hot > .06)[0]: p0, q0, p1, q1 = key(k // KEYS, k % KEYS); glow1(f, p0, q0 - oy + 8, p1, q1 - oy + 8, 90, COL[k % KEYS], .55 * hot[k])
        N, = s.at(i, "N"); glow1(f, x + 8, y - oy + 14, x + 8, y - oy + 14, RK * 1.5, (-60, -60, -60), .6); gon(f, x, y - oy, RK, N, a, s.tex, 7.0, np.array([232.0, 238.0, 250.0]), -.55, -.83)
        for g in range(3): b = a + g * PI2 / 3; hoop1(f, x + 34 * math.cos(b), y - oy + 34 * math.sin(b), 0, 9, (84, 92, 116))
        hoop1(f, x, y - oy, 0, 13, (84, 92, 116)); s.p.draw(f, t, 0, oy); f = f * s.pan; hb = s.h0.bg[:, :700]; k = np.minimum(1, hb.max(2, keepdims=True) / 120); f[:, :700] = f[:, :700] * (1 - k) + hb; s.h0.count(f, int(s.c[i]), s.b[i]); finale(f, t - s.done); return f


# ---------- 16. пушистый шар протискивается в дырки ----------
NP, RF = 96, 150.0; HOLE = [85, 74, 63, 52, 42, 34, 27, 20]; NH = len(HOLE); DY16 = 620.0; FX = 1290.0; Y16 = [560 + DY16 * k for k in range(NH)]; TH = 15.0; FLOOR = Y16[-1] + 640
@njit(cache=True)
def soft(P, V, h, g, A0, L0, Y, HW, floor, pull, top):
    n = len(P); Q = P.copy()
    for i in range(n): V[i, 1] += (g + pull) * h; P[i] += V[i] * h
    c = 0.0
    for it in range(14):
        for i in range(n):                                                         # кожа тянется, но не мнётся
            j = (i + 1) % n; dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = math.hypot(dx, dy) + 1e-9; k = .5 * (d - L0) / d * (.035 if d > L0 else .5); P[i, 0] += dx * k; P[i, 1] += dy * k; P[j, 0] -= dx * k; P[j, 1] -= dy * k
        for i in range(n):                                                         # гладкость
            a, b = (i - 1) % n, (i + 1) % n; mx, my = (P[a, 0] + P[b, 0]) / 2 - P[i, 0], (P[a, 1] + P[b, 1]) / 2 - P[i, 1]; P[i, 0] += mx * .025; P[i, 1] += my * .025
        A = 0.0; S = 0.0; N = np.zeros((n, 2))
        for i in range(n): a, b = (i - 1) % n, (i + 1) % n; A += P[i, 0] * P[b, 1] - P[b, 0] * P[i, 1]; N[i, 0], N[i, 1] = P[b, 1] - P[a, 1], P[a, 0] - P[b, 0]; S += N[i, 0] ** 2 + N[i, 1] ** 2
        A *= .5; k = 2 * (A0 - A) / S * .9
        for i in range(n): P[i, 0] += N[i, 0] * k; P[i, 1] += N[i, 1] * k
        for i in range(n):
            for q in range(len(Y)):
                dy = P[i, 1] - Y[q]
                if abs(dy) > 60: continue
                for s in (-1.0, 1.0):                                               # доска = отрезок с круглым концом
                    ex = FX + s * (HW[q] + 15.0); x = P[i, 0]; out = (x - ex) * s
                    if out > 0:
                        if abs(dy) < 15.0: P[i, 1] = Y[q] + (15.0 if (Q[i, 1] > Y[q]) else -15.0)
                    else:
                        d = math.hypot(x - ex, dy)
                        if d < 15.0 and d > 1e-9: P[i, 0] = ex + (x - ex) / d * 15.0; P[i, 1] = Y[q] + dy / d * 15.0
            if P[i, 1] > floor: P[i, 1] = floor; P[i, 0] = Q[i, 0] + (P[i, 0] - Q[i, 0]) * .3
        for i in range(n):                                                         # бока не проходят друг сквозь друга
            for j in range(i + 6, n):
                if i + n - j < 6: continue
                dx, dy = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]; d = dx * dx + dy * dy
                if d < 196 and d > 1e-9: d = math.sqrt(d); k = .5 * (14 - d) / d; P[i, 0] -= dx * k; P[i, 1] -= dy * k; P[j, 0] += dx * k; P[j, 1] += dy * k
    m = 0.0
    for i in range(n): V[i] = (P[i] - Q[i]) / h * .9985; m += V[i, 1]
    vx, vy = 0.0, 0.0
    for i in range(n): vx += V[i, 0] / n; vy += V[i, 1] / n
    for i in range(n): V[i, 0] += (vx - V[i, 0]) * .012 - vx * .02 - (P[i, 0] - FX) * 0; V[i, 1] += (vy - V[i, 1]) * .012; s = math.hypot(V[i, 0], V[i, 1]); V[i] *= min(1.0, top / (s + 1e-9))


def sim16(g=1500.0):
    th = np.arange(NP) / NP * PI2 - math.pi / 2; P = np.c_[FX + RF * np.cos(th), 120 + RF * np.sin(th)]; V = np.zeros_like(P); L0 = 2 * RF * math.sin(math.pi / NP); A0 = .5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); Y = np.array(Y16); HW = np.array(HOLE) / 100 * RF; F, C, ev = [], [], []; done = 0; fi = 0; h = 1 / 480; nq = 0; cam = 400.0; tch = [0] * NH; pull = 0; land = 0; tq = 0
    while not done or fi / FPS < done + 2.2:
        for sb in range(8):
            t = fi / FPS + sb * h; soft(P, V, h, g, A0, L0, Y, HW, FLOOR, pull, 330.0 if nq < NH and tch[nq] else 1500.0)
        lo, hi = P[:, 1].max(), P[:, 1].min()
        if nq < NH:
            if not tch[nq] and lo > Y[nq] - 16: tch[nq] = 1; tq = t; ev.append((t, 0, nq / (NH - 1), 0, .8)); pull = 0
            if tch[nq]: pull = min(60000, (900 + 1500 * (nq > 5)) * max(0, t - tq - .3) ** 2 * (1 + nq * .6))
            if hi > Y[nq] + 8: ev.append((t, 1, nq / (NH - 1), 0, .9)); nq += 1; pull = 0
        elif not land and lo > FLOOR - 1: land = 1; ev.append((t, 2, 0, 0, 1)); done = t + .25
        cam += (max(cam, P[:, 1].mean() + 90) - cam) * .07; F.append(np.r_[P.ravel(), cam]); C.append(HOLE[min(NH - 1, nq)]); fi += 1
        if fi > 60 * 45: print("застрял на", nq); break
    ev.append((done, 9, 1, 0, 1)); print("пролезал", [round(e[0], 1) for e in ev if e[1] == 1]); store(16, fi, done, ev, F=F, cnt=C)


class S16(Packed):
    def __init__(s):
        super().__init__(16); hh = int(FLOOR + 700); s.hh = hh; y = np.arange(hh)[:, None] / hh; r = np.random.default_rng(4); im = Image.fromarray(np.repeat(np.clip(mixc((255, 206, 170), (150, 206, 232), y), 0, 255).astype(np.uint8), W, 1)); c = Image.new("RGBA", (W, hh), 0); d = ImageDraw.Draw(c)
        for k in range(26):
            x, q = r.uniform(740, W), k * hh / 26
            for b in range(5): z = r.uniform(40, 90); u, v = x + b * 52 - 100 + r.uniform(-14, 14), q + r.uniform(-16, 16); d.ellipse((u - z, v - z * .7, u + z, v + z * .7), fill=(255, 255, 255, 90))
        im.paste((255, 255, 255), (0, 0), c.getchannel('A').filter(ImageFilter.GaussianBlur(7))); s.W0 = np.asarray(im, np.float32); s.pan = (.07 + .93 * smooth(655, 780, XX))[..., None].astype(np.float32); s.h0 = BHud(np.zeros((H, W, 3), np.float32), 16, rule("EVERY *HOLE*", "IS *SMALLER*", "HOW SMALL", "CAN IT *GO?*"), "HOLE SIZE", "%"); s.c = s.z["cnt"]; s.b = bumps(s.c)
        g = np.random.default_rng(8); s.nh = 1500; s.ht = g.uniform(0, NP, s.nh); s.hl = g.uniform(16, 34, s.nh); s.ha = g.normal(0, .38, s.nh); s.hc = g.uniform(.70, 1.18, s.nh); s.ni = 2600; s.it = g.uniform(0, NP, s.ni); s.iu = np.sqrt(g.uniform(0, 1, s.ni)); s.ia = g.uniform(-.7, .7, s.ni) + math.pi / 2; s.ic = g.uniform(.72, 1.2, s.ni)
    def frame(s, i):
        t = i / FPS; q = s.z["F"][i]; P = q[:-1].reshape(-1, 2); oy = max(0.0, q[-1] - 540); y0 = int(oy * .6); e = oy * .6 - y0; f = s.W0[y0:y0 + H] * (1 - e) + s.W0[y0 + 1:y0 + H + 1] * e; P = P - (0, oy); pc = B.hue_rgb(np.array([.09, .16, .30, .43, .52, .61, .74, .90])).astype(float)
        for x in (810, 1770): seg1(f, x, -20, x, min(H + 20, FLOOR - oy), 18, (176, 122, 78)); seg1(f, x - 4, -20, x - 4, min(H + 20, FLOOR - oy), 5, (226, 176, 122))
        def planks(front):
            for k in range(NH):
                y = Y16[k] - oy
                if not -80 < y < H + 80: continue
                hw = HOLE[k] / 100 * RF + 15
                for g in (-1, 1):
                    a, b = FX + g * hw, FX + g * 500
                    if not front: seg1(f, a, y + 7, b, y + 7, 30, pc[k] * .55)
                    else: seg1(f, a, y, b, y, 28, pc[k]); seg1(f, a, y - 7, b, y - 7, 7, pc[k] + (255 - pc[k]) * .5)
        planks(False); glow1(f, *P.mean(0), *(P.mean(0) + (0, 20)), 190, (-40, -40, -40), .5); V = (P - (s.z["F"][max(0, i - 2)][:-1].reshape(-1, 2) - (0, max(0.0, s.z["F"][max(0, i - 2)][-1] - 540)))) if i > 1 else P * 0; pv = np.clip(V.mean(0) * -.035, -.7, .7)
        base = np.array((255, 84, 120.0)); X = np.roll(P, 0, 0); nx = np.roll(P, -1, 0) - np.roll(P, 1, 0); nr = np.c_[nx[:, 1], -nx[:, 0]]; nr /= np.hypot(*nr.T)[:, None] + 1e-9; at = lambda A, u: A[u.astype(int) % NP] * (1 - u % 1)[:, None] + A[(u.astype(int) + 1) % NP] * (u % 1)[:, None]
        p, n = at(P, s.ht), at(nr, s.ht); an = np.arctan2(n[:, 1], n[:, 0]) + s.ha + np.sin(t * 5 + s.ht) * .06; dr = np.c_[np.cos(an), np.sin(an)] + pv; tip = p + dr * s.hl[:, None]; y = np.clip(.72 - .42 * n[:, 1] * 1, .4, 1.15); col = np.clip(base * (s.hc * y)[:, None], 0, 255); ro = p - n * 6; line(f, np.c_[ro, tip], np.full(s.nh, 3.0), col, np.ones(s.nh))
        with Layer(f, 700, 0, W, H) as L: L.poly([tuple(v) for v in P], (224, 62, 100, 255))
        a, b = at(P, s.it), at(P, (NP - s.it) % NP); m = a * (1 - s.iu[:, None] * .5) + b * (s.iu[:, None] * .5); c = P.mean(0); ds = np.c_[np.cos(s.ia), np.sin(s.ia)] * 15; lt = np.clip(1.0 - .0030 * ((m[:, 0] - c[0]) * .6 + (m[:, 1] - c[1])), .55, 1.35); k = np.ones(s.ni, bool); line(f, np.c_[m - ds * .5, m + ds * .5][k], np.full(k.sum(), 2.6), np.clip(base * (s.ic * lt)[:, None], 0, 255)[k], np.full(k.sum(), .85))
        planks(True)
        if FLOOR - oy < H + 40: f[max(0, int(FLOOR - oy)):] = (126, 196, 120); seg1(f, 0, FLOOR - oy + 6, W, FLOOR - oy + 6, 12, (176, 230, 150))
        f = f * s.pan; hb = s.h0.bg[:, :700]; k = np.minimum(1, hb.max(2, keepdims=True) / 120); f[:, :700] = f[:, :700] * (1 - k) + hb; s.h0.count(f, int(s.c[i]), s.b[i]); finale(f, t - s.done); return f


# ---------- 17. раскалённый шар против шести слоёв ----------
LAY = [("ICE", 0, (176, 222, 250)), ("CHOCOLATE", 34, (104, 58, 34)), ("WAX", 60, (244, 226, 184)), ("WOOD", 300, (190, 124, 62)), ("ALUMINIUM", 660, (190, 198, 212)), ("GLASS", 720, (60, 150, 130))]
RH_, HX, P17, T17 = 56.0, 1290.0, 330.0, 118.0; LY = [330 + P17 * k for k in range(6)]; XL, XR = 850.0, 1730.0
def sim17():
    y, v, T = 60.0, 0.0, 1500.0; F, ev, sp, tr = [], [], [], [[] for _ in range(6)]; h = 1 / 480; fi = 0; done = 0; rg = np.random.default_rng(3); cam = 430.0; inside = [0] * 6; out = [0] * 6
    vm = [46, 40, 40, 25, 22, 13]; cool = [32, 26, 26, 25, 38, 23]; acc = 0; hiss = 0
    while not done or fi / FPS < done + 3.2:
        for sb in range(8):
            t = fi / FPS + sb * h; b = y + RH_; k = next((q for q in range(6) if LY[q] - 1 < b and y - RH_ * .2 < LY[q] + T17), -1)
            if k < 0: v += 1500 * h; T -= 9 * h
            else:
                if not inside[k]: inside[k] = t; ev.append((t, 0, k / 5, 0, min(1, .5 + v / 900)))
                hot = max(0.0, (T - LAY[k][1]) / (1500 - LAY[k][1])); vt = vm[k] * (.35 + .9 * hot)
                if k == 5: vt = 26 * max(0.0, (T - 600) / 160) ** 1.2; vt = min(vt, 40)
                if k < 5 and y > LY[k] + T17 - 20: vt = 400
                v += (vt - v) * min(1, 26 * h); T -= cool[k] * h * (1 if k < 5 else (T - 300) / 420 * 1.6)
            y += v * h
            for q in range(5):
                if inside[q] and not out[q] and y - RH_ * .2 > LY[q] + T17: out[q] = t; ev.append((t, 1, q / 5, 0, .8))
            if not done and inside[5] and (T < 612 or v < .8) and t > inside[5] + 3: done = t; ev.append((t, 9, 1, 0, 1))
        if k >= 0:
            if fi % 2 == 0: ev.append((t, 2, k / 5, 0, .3 + .7 * max(0, min(1, (T - 300) / 1200))))
            c = np.array(LAY[k][2]); a = rg.uniform(0, math.pi, 4); top = max(LY[k], y - RH_)
            if k == 0: sp += [(t, HX + rg.uniform(-60, 60), top, rg.uniform(-30, 30), -rg.uniform(60, 150), 0, rg.uniform(.7, 1.4), rg.uniform(20, 38), 44, 52, 60, 2) for _ in range(2)] + [(t, HX + rg.uniform(-50, 50), min(LY[k] + T17, y + 40), rg.uniform(-60, 60), rg.uniform(0, 80), 1200, .8, rg.uniform(4, 8), 150, 205, 250, 0)]
            if k in (1, 2) and fi % 3 == 0 and y + RH_ > LY[k] + T17 * .6: sp.append((t, HX + rg.uniform(-60, 60), LY[k] + T17, 0, 30, 900, 1.0, rg.uniform(7, 13), *c, 0))
            if k in (1, 2, 3) and fi % 4 == 0: sp.append((t, HX + rg.uniform(-60, 60), top, rg.uniform(-20, 20), -rg.uniform(60, 130), 0, 1.5, rg.uniform(20, 34), 62, 58, 58, 2))
            if k == 3: sp += [(t, HX + rg.uniform(-66, 66), top + 6, rg.uniform(-30, 30), -rg.uniform(120, 330), -200, rg.uniform(.25, .6), rg.uniform(14, 30), 255, rg.uniform(90, 170), 30, 2) for _ in range(3)] + [(t, HX + rg.uniform(-60, 60), top, rg.uniform(-240, 240), -rg.uniform(100, 460), 700, rg.uniform(.4, 1), 3, 255, 190, 90, 1)]
            if k == 4 and y + RH_ > LY[k] + T17 * .7 and fi % 2 == 0: sp.append((t, HX + rg.uniform(-62, 62), LY[k] + T17, rg.uniform(-40, 40), 40, 1200, .9, rg.uniform(5, 11), 255, 190, 120, 0))
            if k == 4: sp.append((t, HX + rg.uniform(-60, 60), top, rg.uniform(-300, 300), -rg.uniform(100, 420), 900, rg.uniform(.3, .8), 3, 255, 214, 140, 1))
            if k == 5 and fi % 5 == 0: sp.append((t, HX + rg.uniform(-30, 30), y - RH_, rg.uniform(-14, 14), -rg.uniform(50, 100), 0, 1.6, rg.uniform(16, 30), 60, 62, 70, 2))
        cam += (max(cam, min(y + 120, LY[-1] - 60)) - cam) * .03; F.append((y, T, cam)); fi += 1
        if fi > 60 * 60: print("долго", y, T); break
    print("вошёл", [round(q, 1) for q in inside], "вышел", [round(q, 1) for q in out], "градусов", round(T)); store(17, fi, done, ev, F=F, ins=inside, out=out, sp=np.array(sp))


def heat(T):
    """Цвет стали по температуре."""
    return np.array([np.interp(T, [300, 550, 700, 900, 1100, 1300, 1500], c) for c in ([92, 104, 170, 246, 255, 255, 255], [96, 74, 34, 86, 150, 214, 244], [108, 78, 26, 22, 42, 110, 205])])


class S17(Packed):
    def __init__(s):
        super().__init__(17); hh = int(LY[-1] + 900); r = np.random.default_rng(2); X, Y = np.meshgrid(np.arange(W), np.arange(hh)); row = Y // 58; bx = (X + (row % 2) * 70) % 140; e = np.minimum(np.minimum(bx, 140 - bx), np.minimum(Y % 58, 58 - Y % 58)); bid = (row * 37 + ((X + (row % 2) * 70) // 140) * 11); v = (np.sin(bid * 12.9898) * 43758.5) % 1; k = (.72 + .5 * v) * np.clip(e / 5, .35, 1) * (.85 + .3 * noise(hh, W, 12, 12, 1)); s.W0 = np.clip(np.array((52, 46, 62))[None, None] * k[..., None], 0, 255).astype(np.float32); s.pan = (.07 + .93 * smooth(655, 780, XX))[..., None].astype(np.float32); s.h0 = BHud(np.zeros((H, W, 3), np.float32), 17, rule("*1,500°* BALL", "VS *6* LAYERS", "HOW *DEEP*", "WILL IT GO?"), "BALL", "°C"); s.c = calm([int(round(q[1] / 2) * 2) for q in s.z["F"]], 5); s.p = Parts(s.z["sp"]); s.lay = [s.slab(k) for k in range(6)]; s.jit = r.uniform(-1, 1, (6, 2, 64)); s.jit = np.array([[np.convolve(np.tile(q, 3), np.ones(5) / 5, "same")[64:128] for q in w] for w in s.jit])
        f = s.W0
        for x in (XL - 26, XR): f[:, int(x):int(x) + 26] = np.array((96, 100, 116)); f[:, int(x):int(x) + 5] = (150, 156, 174); f[:, int(x) + 20:int(x) + 26] = (54, 56, 68)
        for x in (XL - 13, XR + 13):
            for y in range(20, hh, 44): hoop1(f, x, y, 0, 6, (30, 30, 40))
    def slab(s, k):
        w, h = int(XR - XL), int(T17); nm, tm, c = LAY[k]; c = np.array(c, float); y, x = np.mgrid[0:h, 0:w]; g = noise(h, w, 90, 3, k + 1); q = {0: .88 + .2 * noise(h, w, 46, 30, 9), 1: .92 + .12 * noise(h, w, 80, 40, 2), 2: .94 + .08 * noise(h, w, 60, 50, 3), 3: .70 + .5 * noise(h, w, 260, 5, 4), 4: .86 + .24 * noise(h, w, 400, 1.6, 5), 5: .8 + .5 * np.clip(np.sin((x + y * 1.4) / 70), .6, 1) - .3}[k]
        if k == 1: q = q * np.where((np.abs(x % 110 - 55) > 51) | (np.abs(y % 59 - 29) > 26), .72, 1)
        if k == 0: q = q + .25 * (np.abs(noise(h, w, 70, 60, 31) - .5) < .012)
        im = c[None, None] * (q * np.interp(y, [0, 6, 14, h - 16, h], [1.35, 1.3, 1.02, .92, .6]))[..., None]; im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); dark = k in (0, 2, 4); tx = (40, 44, 60) if dark else (255, 240, 222); d.text((22, h / 2), f"{nm}", font=B.font(B.F1, 38), fill=tx, anchor="lm"); d.text((w - 22, h / 2), f"{tm}°C", font=B.font(B.F2, 38), fill=tx, anchor="rm"); return np.asarray(im, np.float32)
    def frame(s, i):
        t = i / FPS; y, T, cam = s.z["F"][i]; oy = max(0.0, cam - 540); y0 = int(oy); e = oy - y0; f = s.W0[y0:y0 + H] * (1 - e) + s.W0[y0 + 1:y0 + H + 1] * e; hc = heat(T); yb = y - oy; li = max(0, (T - 450) / 1050); glow1(f, HX, yb, HX, yb, 620, hc * .8, .55 * li)
        for k in range(6):
            top = LY[k] - oy
            if top > H - 2 or top + T17 < 2: continue
            im = s.lay[k]; h, w = im.shape[:2]; ys = np.arange(max(0, int(top) - 1), min(H, int(top + h + (90 if k == 5 else 2)))); xs = np.arange(w) + int(XL); hx = np.abs(xs - HX)[None]
            if k == 5:                                                               # стекло прогибается, не рвётся
                dp = max(0.0, y + RH_ - LY[5]); u = (xs - HX) / 150.0; sag = dp * .95 * np.exp(-u * u * (1.4 if dp > 30 else 2)); lb = sag * .72; v = (ys[:, None] + .5 - top - sag[None]) / np.maximum(20, (h - sag + lb))[None] * h; a = np.clip(v + .5, 0, 1) * np.clip(h - v + .5, 0, 1); src = im[np.clip(v, 0, h - 1).astype(int), np.arange(w)[None]]; r = np.hypot(xs[None] - HX, ys[:, None] - yb); src = src + np.maximum(0, hc * 1.1 - src * .3) * (np.exp(-np.maximum(0, r - RH_) / 60) * li * 1.4)[..., None]; a = a * .93
            else:
                v = ys[:, None] + .5 - top; a = np.clip(v + .5, 0, 1) * np.clip(h - v + .5, 0, 1); src = im[np.clip(v, 0, h - 1).astype(int), np.arange(w)[None]]
                if s.z["ins"][k] and t >= s.z["ins"][k]:
                    m = [16, 20, 24, 12, 10][k]; vb = min(1e9, y - LY[k]); dep = v[:, 0]; age = np.clip((vb - dep) / 46, 0, 1); ch = np.where(dep < vb, RH_ + 4 + m * age, np.sqrt(np.maximum(0, (RH_ + 4) ** 2 - np.minimum(RH_ + 4, dep - vb) ** 2))); ch = np.where((dep > vb) & (dep - vb >= RH_ + 4), -9, ch); jj = np.clip(dep / h * 50, 0, 63).astype(int); L_ = ch + s.jit[k, 0][jj] * 9 * age; R_ = ch + s.jit[k, 1][jj] * 9 * age; ed = np.where(xs[None] < HX, hx - L_[:, None], hx - R_[:, None]); a = a * np.clip(ed + .5, 0, 1); lt = max(0, 1 - (t - s.z["out"][k]) / 3.0) if s.z["out"][k] and t > s.z["out"][k] else 1
                    if k == 3: src = src * (1 - .85 * np.exp(-np.maximum(0, ed) / 16))[..., None]
                    wet = np.exp(-np.maximum(0, ed) / 9)[..., None]; src = src + (255 - src) * wet * (.45 if k < 3 else 0); gl = np.exp(-np.maximum(0, ed) / (30 if k == 4 else 13))[..., None] * lt * li ** .5; src = src + np.array((255, 120, 30)) * gl * (1.0 if k > 2 else .25)
                    if k < 4: src = src + np.array((255, 140, 50)) * (np.exp(-np.maximum(0, np.hypot(xs[None] - HX, ys[:, None] - yb) - RH_) / 50) * li * .5)[..., None]
            q = f[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]; q += (np.clip(src, 0, 255) - q) * a[..., None]
        glow1(f, HX, yb, HX, yb, RH_ * 2.6, hc, .55 * li); ball1(f, HX, yb, RH_, hc); hoop1(f, HX, yb, 0, RH_ - 5, hc + (255 - hc) * .35 * li, .5 * li); s.p.draw(f, t, 0, oy); f = f * s.pan; hb = s.h0.bg[:, :700]; k = np.minimum(1, hb.max(2, keepdims=True) / 120); f[:, :700] = f[:, :700] * (1 - k) + hb; s.h0.count(f, int(s.c[i])); finale(f, t - s.done); return np.clip(f, 0, 255)


if __name__ == "__main__": main({12: sim12, 13: sim13, 14: sim14, 15: sim15, 16: sim16, 17: sim17}, {12: S12, 13: S13, 14: S14, 15: S15, 16: S16, 17: S17})
