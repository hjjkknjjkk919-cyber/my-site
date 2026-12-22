"""Фон «Закат на зеркальной воде» для симуляций: огромное солнце садится в море, вода — мелкое зеркало (как на пляже Титибугахама),
по ней от ударов бегут круги, у воды стоят наши люди (самурай и герои из heroes.py) с отражениями.
p — «время» 0..7: 0 золотой час → 6 солнце наполовину в воде → 7 сумерки со звёздами (светит уже то, что в центре сцены).
Sea().draw(im, t, p, events) — небо и вода в float32-кадр 1920×1080; People().draw(...) — люди. Проверка: python3 sea_sunset.py <out.jpg>"""
import math
import cv2, numba as nb, numpy as np
from functools import lru_cache
from PIL import Image

W, H, YH = 1920, 1080, 700                                  # YH — горизонт
SX, SR = 960.0, 430.0                                       # солнце: центр по x и радиус
D0 = 230.0                                                  # глубина «передней линии» (y = 930): 1 px на ней = 1 единица воды
sm = lambda u: (lambda q: q * q * (3 - 2 * q))(np.clip(u, 0.0, 1.0))

P = {k: np.array(v, np.float64) for k, v in dict(
    top=[(94, 98, 176), (96, 84, 166), (94, 72, 156), (90, 60, 146), (80, 50, 134), (60, 40, 116), (42, 32, 96), (18, 20, 62)],
    mid=[(253, 168, 122), (252, 150, 116), (248, 132, 110), (242, 112, 106), (226, 92, 106), (194, 72, 110), (146, 58, 116), (62, 42, 106)],
    hor=[(255, 208, 126), (255, 194, 112), (255, 176, 98), (255, 158, 86), (255, 138, 78), (252, 110, 72), (240, 92, 78), (160, 78, 116)],
    sunt=[(255, 250, 216), (255, 244, 196), (255, 235, 172), (255, 222, 146), (255, 206, 120), (255, 182, 96), (255, 152, 78), (255, 120, 64)],
    sunb=[(255, 210, 122), (255, 196, 108), (255, 180, 96), (255, 160, 82), (255, 136, 72), (250, 106, 64), (240, 80, 60), (220, 60, 56)],
    cld=[(196, 126, 154), (186, 112, 150), (172, 100, 144), (154, 84, 138), (132, 66, 128), (100, 50, 114), (70, 38, 100), (38, 28, 80)],
    cll=[(255, 222, 172), (255, 208, 156), (255, 190, 138), (255, 170, 118), (255, 148, 106), (255, 120, 98), (240, 96, 98), (122, 64, 120)],
    hilf=[(200, 124, 138), (186, 112, 134), (168, 98, 130), (146, 80, 122), (124, 64, 116), (92, 48, 102), (62, 36, 86), (32, 26, 68)],
    hiln=[(134, 78, 116), (124, 70, 112), (112, 60, 106), (98, 50, 98), (80, 40, 92), (58, 32, 80), (40, 26, 66), (20, 18, 48)],
    deep=[(104, 72, 124), (98, 66, 120), (92, 60, 114), (82, 52, 108), (70, 44, 100), (50, 34, 86), (34, 26, 70), (16, 16, 46)],
    tint=[(.94, .86, .84), (.92, .81, .80), (.88, .75, .76), (.82, .68, .72), (.74, .60, .68), (.64, .52, .64), (.55, .46, .62), (.54, .47, .66)],
    rim=[(255, 228, 174), (255, 216, 154), (255, 200, 132), (255, 180, 110), (255, 156, 94), (255, 132, 84), (255, 112, 80), (255, 200, 112)]).items()}
SUNY = [500, 520, 545, 575, 612, 656, 706, 1160]


def pal(k, p): A = P[k]; i = min(int(p), len(A) - 2); return A[i] + (A[i + 1] - A[i]) * (p - i)
def sun_y(p, S=SUNY): i = min(int(p), 6); return S[i] + (S[i + 1] - S[i]) * (p - i)


def _fbm(h, w, by, bx, seed, octv=5, fall=.55):
    rg = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1.0
    for o in range(octv): out += a * cv2.resize(rg.normal(0, 1, (int(h / by * 2 ** o) + 3, int(w / bx * 2 ** o) + 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); a *= fall
    return out / out.std()


@nb.njit(cache=True, fastmath=True)
def _sky(out, dens, lit, stars, h1, h2, ox, sy, top, mid, hor, st, sb, cd, cl, hf, hn, star, YH, SX, SR, off=0):
    """Небо в половинном размере: градиент, сияние и диск солнца, облака с подсвеченным низом, звёзды, острова. off — запас строк выше кадра."""
    hh, ww, _ = out.shape; c = np.zeros(3)
    for j in range(hh):
        y = 2.0 * j - off; jj = j - off // 2; ab = 1.0
        if jj < 0: jj = -jj; ab = 1 - min(1.0, -y / 400)
        v = max(0.0, y / YH); q = min(1.0, v / .58); q = q * q * (3 - 2 * q); g2 = max(0.0, (v - .58) / .42); dk = .72 + .28 * ab
        for i in range(ww):
            x = 2.0 * i; r = math.hypot(x - SX, y - sy); gl = math.exp(-max(0.0, r - SR) / 210.0) * (.52 if sy < YH else .52 * max(0.0, 1 - (sy - YH) / 460.0)); a = SR - r; a = 0.0 if a < -1.5 else 1.0 if a > 1.5 else (a + 1.5) / 3
            vs = (y - (sy - SR)) / (2 * SR); vs = 0.0 if vs < 0 else 1.0 if vs > 1 else vs; vs = min(1.0, vs * 1.7)
            d = dens[jj, i + ox] * ab; l = min(1.0, lit[jj, i + ox] + gl * .75); s = stars[jj, i] * star * (1 - d)
            for k in range(3):
                b = top[k] * dk + (mid[k] - top[k] * dk) * q; b += (hor[k] - b) * g2; b += (sb[k] - b) * gl; b += s
                b += (st[k] + (sb[k] - st[k]) * vs - b) * a
                cc = cd[k] + (cl[k] - cd[k]) * l; b += (cc - b) * d * (.86 - .34 * a); c[k] = b
            if y > YH - h1[i]:
                w = min(1.0, (y - YH + h1[i]) / 2.5); f = .72 + .28 * (YH - y) / max(6.0, h1[i])
                for k in range(3): c[k] += (hf[k] * f + hor[k] * (1 - f) - c[k]) * w * (1 - .5 * a)
            if y > YH - h2[i]:
                w = min(1.0, (y - YH + h2[i]) / 2.5)
                for k in range(3): c[k] += (hn[k] - c[k]) * w
            for k in range(3): out[j, i, k] = c[k]


@nb.njit(cache=True, fastmath=True)
def ripples(out, ev, YH):
    """Круги по воде от ударов: смещение отражения (половинный размер); ev — строки (сколько секунд назад, x, y, сила)."""
    hh, ww = out.shape
    for j in range(hh):
        d = 2.0 * j + 1.5; Z = D0 / d; V = Z * 860
        for i in range(ww):
            X = (2.0 * i - 960) * Z; s = 0.0
            for e in range(ev.shape[0]):
                ta = ev[e, 0]; Z0 = D0 / (ev[e, 2] - YH); dx = X - (ev[e, 1] - 960) * Z0; dv = V - Z0 * 860; r = math.sqrt(dx * dx + dv * dv); c = 40 + 620 * ta; w = 60 + 110 * ta; q = (r - c) / w
                if -2.4 < q < 2.4: s += ev[e, 3] * math.exp(-q * q - ta * 1.15) * math.sin((r - c) * .075) / math.sqrt(1 + r / 520)
            out[j, i] = s


@nb.njit(cache=True, fastmath=True)
def _n(N, u, v):
    a = math.floor(u); b = math.floor(v); fu = u - a; fv = v - b; i = int(a) & 511; j = int(b) & 511; i1 = (i + 1) & 511; j1 = (j + 1) & 511
    return (N[j, i] * (1 - fu) + N[j, i1] * fu) * (1 - fv) + (N[j1, i] * (1 - fu) + N[j1, i1] * fu) * fv


@nb.njit(cache=True, fastmath=True)
def _water(im, N, t, dsp, deep, spec, sk, band, Q, YH, SX, mx, mz, Dn=0.0):
    """Вода: зеркало неба с плоской рябью (длинные гребни, у зрителя крупнее), у горизонта — штрихи волн, вдоль солнца — искры.
    Q — итоговое смещение отражения в пикселях (им же рябят отражения людей и предметов)."""
    hh, ww, _ = im.shape; AA = 2300.0; D = Dn if Dn > 0 else float(hh - YH); C0 = 20 * D * D / (AA * D0 * (5 + D * .045))
    for y in range(YH, hh):
        d = y - YH + 1.0; Z = D0 / d; am = min(1.0, d / 60.0); far = max(0.0, 1 - d / 95.0); rf = .95 - .22 * min(1.0, d / 330.0); A = 1.0 + d * .034; B = 5 + d * .13
        o = math.log2(C0 / (20 * d * d / (AA * D0 * (5 + d * .045)))); o0 = math.floor(o); f = o - o0; f = f * f * (3 - 2 * f); c0 = C0 / 2.0 ** o0; c1 = c0 / 2; nr = 1 / math.sqrt((1 - f) ** 2 + f * f); a0 = (o0 % 7) * 71.3; a1 = ((o0 + 1) % 7) * 71.3
        for x in range(ww):
            X = (x - 960) * Z + mx; V = Z * AA + mz; n = (_n(N, X * c0 + t * 5 + a0, V * c0 + t * 15 + a0 * 1.7) * (1 - f) + _n(N, X * c1 + t * 5 + a1, V * c1 + t * 15 + a1 * 1.7) * f) * nr; e = dsp[(y - YH) >> 1, x >> 1]
            q = n * am * A + e * B; Q[y - YH, x] = q; sy = YH - 1 - d * .965 + q * 1.9; sx = x + q * .8
            if sy < 0: sy = 0.0
            if sy > YH - 2: sy = YH - 2.0
            i = int(sx); i = 0 if i < 0 else ww - 1 if i > ww - 1 else i; j = int(sy); g_ = sy - j
            m = _n(N, x * .16 + t * 9, y * 31.7 + t * 2.4) * far; sh = 1 + .20 * m + .085 * n * am + .34 * e
            bx = (x - SX) / band; g = math.exp(-bx * bx); s = max(0.0, n * .8 + .35 * m + 1.6 * abs(e) - 1.02 + .26 * g) * g; s = min(1.0, s * 1.5) * sk + max(0.0, m - .55) * far * g * sk * 1.4 + max(0.0, e - .10) * .9
            for k in range(3): c = im[j, i, k] * (1 - g_) + im[j + 1, i, k] * g_; c = (c * rf + deep[k] * (1 - rf)) * sh; im[y, x, k] = c + (spec[k] - c) * min(1.0, s)


class Sea:
    def __init__(self, seed=5, yh=YH, sx=SX, sr=SR, suny=SUNY, pad=0):
        self.g = (yh, float(sx), float(sr)); self.suny = suny; YH_ = yh; h, w = yh // 2, W // 2; ww = w + 160; rg = np.random.default_rng(seed)
        f = _fbm(h, ww, 74, 300, seed, 6, .56); wx, wy = _fbm(h, ww, 90, 160, seed + 1, 3) * 16, _fbm(h, ww, 60, 160, seed + 2, 3) * 6; yy, xx = np.mgrid[0:h, 0:ww].astype(np.float32)
        f = cv2.remap(f, xx + wx, yy + wy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); v = yy / h
        d = sm((f - (.62 - .42 * np.exp(-((v - .42) / .22) ** 2))) / 1.15) * sm((.93 - v) / .18)
        g = _fbm(h, ww, 9, 210, seed + 3, 4, .6); d2 = sm((g - .75) / .8) * np.exp(-((v - .84) / .085) ** 2); d = np.maximum(d, d2 * .9).astype(np.float32); d = cv2.GaussianBlur(d, (0, 0), .8)
        up = np.vstack([d[6:], np.repeat(d[-1:], 6, 0)]); self.lit = np.clip((d - up) * 2.6 + .12 * _fbm(h, ww, 20, 60, seed + 4, 3), 0, 1).astype(np.float32); self.dens = d
        s = np.zeros((h, w), np.float32)
        for _ in range(420): s[int(rg.uniform(0, h * .86)), int(rg.uniform(0, w))] = rg.uniform(60, 255) * rg.uniform(.4, 1)
        self.stars = s; X = np.arange(w) * 2.0; n1 = _fbm(2, w, 2, 60, seed + 6, 5)[0]; n2 = _fbm(2, w, 2, 90, seed + 8, 5)[0]
        side = lambda a, b: np.clip((a - X) / b, 0, 1) ** .8 + np.clip((X - (W - a)) / b, 0, 1) ** .8
        self.h1 = (np.maximum(0, (54 + 15 * n1) * side(640, 420))).astype(np.float64); self.h2 = np.maximum(0, (25 + 10 * n2) * side(350, 260)).astype(np.float64)
        F = np.fft.fft2(rg.normal(0, 1, (512, 512))); k = np.hypot(*np.meshgrid(np.fft.fftfreq(512) * 512, np.fft.fftfreq(512) * 512)); n = np.fft.ifft2(F * np.exp(-((k - 26) / 15) ** 2)).real; self.N = (n / n.std() * .62).astype(np.float32)
        self.half = np.zeros((h, w, 3), np.float32); self.Q = np.zeros((H - YH_ + pad, W), np.float32); self.dsp = np.zeros(((H - YH_ + pad) // 2 + 1, W // 2), np.float32); self.halfp = np.zeros(((yh + pad) // 2, w, 3), np.float32) if pad else None

    def draw(self, im, t, p, ev=(), glow=None, gk=0.0, mx=0.0, mz=0.0, pad=0, tone=None):
        """im — кадр float32; ev — удары по воде (сколько секунд назад, x, y, сила); glow, gk — цвет и сила света из центра сцены (когда солнце село).
        pad — запас строк сверху и снизу (кадр выше обычного, для поворота мира); tone — матрица 3×3: другой закат из тех же красок."""
        YH, SX, SR = self.g; sy = sun_y(p, self.suny); c = {k: pal(k, p) if tone is None else np.clip(tone @ pal(k, p), 0, 255) for k in P}; ox = int(6 * t / 2) % 160; hf = self.halfp if pad else self.half
        _sky(hf, self.dens, self.lit, self.stars, self.h1, self.h2, ox, sy, c["top"], c["mid"], c["hor"], c["sunt"], c["sunb"], c["cld"], c["cll"], c["hilf"], c["hiln"], float(sm((p - 5.4) / 1.4)), *self.g, pad)
        dn = float(H - YH); YH += pad; im[:YH] = cv2.resize(hf, (W, YH), interpolation=cv2.INTER_LINEAR)
        ev = np.array([e for e in ev if 0 < e[0] < 3.0], np.float64).reshape(-1, 4)
        if len(ev): ripples(self.dsp, ev, YH)
        else: self.dsp[:] = 0
        up = float(np.clip((YH - pad + SR - sy) / (.6 * SR), 0, 1)); sp = c["sunt"] * up + (np.array(glow, float) if glow is not None else c["sunt"]) * (1 - up)
        _water(im, self.N, t, self.dsp, c["deep"], sp, .75 * up + gk * (1 - up), 1.09 * SR * up + 330.0 * (1 - up), self.Q, YH, SX, float(mx), float(mz), dn); return self.Q


# ================= люди =================
CW, CH, FX, FT = 1300, 1150, 760, 1120                       # холст фигуры и точка между ступнями


def _figures():
    """Готовые герои (heroes.py) и самурай (shogun.py) без изменений рисунка: стоят прямо, без тени к стене, ореола и снега."""
    import heroes as HR; from shogun import shogun_layer
    class Up(HR.Fig):
        kite = 0; glow = []
        def __init__(s_, W_, H_, fx=1690, foot=1074, s=1.0, lean=.15): super().__init__(W_, H_, fx - 1690 + FX, FT, s, 0.0); s_.mute = Up.kite == 2
        def poly(s_, *a, **k):
            if not s_.mute: super().poly(*a, **k)
        def line(s_, *a, **k):
            if not s_.mute: super().line(*a, **k)
        def ell(s_, x, y, rx, ry, col, *a, **k):
            if tuple(col) != (240, 244, 255): super().ell(x, y, rx, ry, col, *a, **k)          # снег на плечах здесь не нужен
        def hand_grip(s_, hx, hy, ux, uy, fn, **k):                                             # змей и леер — отдельно: они летают
            super().hand_grip(hx, hy, ux, uy, (lambda: None) if Up.kite else fn, **k)
            if Up.kite: s_.mute = Up.kite == 1; Up.hand = tuple(v / s_.K for v in s_.T(hx, hy))
        def finish(s_, **k): Up.glow = [(*(v / s_.K for v in s_.T(x, y)), r, c) for x, y, r, c in s_.glows]; return s_.L.resize((s_.W, s_.H), Image.LANCZOS)
    old, HR.Fig = HR.Fig, Up; out = {}
    try:
        out["samurai"] = (shogun_layer(CW, CH, fx=FX, foot=FT, s=.94, lean=0.0, raw=True), None)
        for nm, fn in (("umbrella", HR.girl_umbrella), ("lantern", HR.girl_lantern), ("maple", HR.boy_maple), ("elders", HR.grandparents)): Up.glow = []; im = fn(CW, CH); out[nm] = (im, Up.glow[0] if nm == "lantern" else None)
        Up.kite = 1; im = HR.boy_kite(CW, CH); out["boy"] = (im, Up.hand); Up.kite = 2; out["kite"] = (HR.boy_kite(CW, CH), None)
    finally: HR.Fig = old
    return out


@nb.njit(cache=True, fastmath=True)
def fig(dst, tex, rim, px, py, x, y, ang, sc, al, tr, tg, tb, rr, rg, rb, mirror, Q, fade, YH=700):
    """Фигура с оттенком времени суток и контровым светом. mirror>0 — отражение в воде относительно линии y=mirror (рябит вместе с водой: Q)."""
    H_, W_, _ = dst.shape; h, w, _ = tex.shape; c, s = math.cos(ang), math.sin(ang); xs0 = 1e9; xs1 = -1e9; ys0 = 1e9; ys1 = -1e9
    for u, v in ((-px, -py), (w - px, -py), (-px, h - py), (w - px, h - py)):
        X = x + (u * c - v * s) * sc; Y = y + (u * s + v * c) * sc; xs0 = min(xs0, X); xs1 = max(xs1, X); ys0 = min(ys0, Y); ys1 = max(ys1, Y)
    if mirror > 0: ys0, ys1 = max(mirror, 2 * mirror - ys1), 2 * mirror - ys0; xs0 -= 14; xs1 += 14
    ic, is_ = c / sc, s / sc
    for j in range(max(0, int(ys0)), min(H_, int(ys1) + 2)):
        Y = float(j); k = al
        if mirror > 0: Y = 2 * mirror - j; k = al * max(0.0, 1 - (j - mirror) / fade)
        if k <= 0: continue
        for i in range(max(0, int(xs0)), min(W_, int(xs1) + 2)):
            X = float(i)
            if mirror > 0: q = Q[j - YH, i] * min(1.0, (j - mirror) / 46); X += q * .9; Y = 2 * mirror - j + q * 1.2
            dx = X - x; dy = Y - y; u = dx * ic + dy * is_ + px; v = -dx * is_ + dy * ic + py
            if u < 0 or v < 0 or u >= w - 1 or v >= h - 1: continue
            a = int(u); b = int(v); fu = u - a; fv = v - b; w0 = (1 - fu) * (1 - fv); w1 = fu * (1 - fv); w2 = (1 - fu) * fv; w3 = fu * fv
            A = (tex[b, a, 3] * w0 + tex[b, a + 1, 3] * w1 + tex[b + 1, a, 3] * w2 + tex[b + 1, a + 1, 3] * w3) * k
            if A <= .003: continue
            R = (rim[b, a] * w0 + rim[b, a + 1] * w1 + rim[b + 1, a] * w2 + rim[b + 1, a + 1] * w3) * k; q = 1 - A
            r_ = (tex[b, a, 0] * w0 + tex[b, a + 1, 0] * w1 + tex[b + 1, a, 0] * w2 + tex[b + 1, a + 1, 0] * w3) * k * tr
            g_ = (tex[b, a, 1] * w0 + tex[b, a + 1, 1] * w1 + tex[b + 1, a, 1] * w2 + tex[b + 1, a + 1, 1] * w3) * k * tg
            b_ = (tex[b, a, 2] * w0 + tex[b, a + 1, 2] * w1 + tex[b + 1, a, 2] * w2 + tex[b + 1, a + 1, 2] * w3) * k * tb
            dst[j, i, 0] = dst[j, i, 0] * q + r_ * (1 - R) + rr * R; dst[j, i, 1] = dst[j, i, 1] * q + g_ * (1 - R) + rg * R; dst[j, i, 2] = dst[j, i, 2] * q + b_ * (1 - R) + rb * R


@nb.njit(cache=True, fastmath=True)
def dots(dst, x, y, r, c, a):
    """Гладкие точки (крошка, брызги, леер змея)."""
    H_, W_, n = dst.shape
    for i in range(len(x)):
        R = r[i] + 1
        for v in range(max(0, int(y[i] - R)), min(H_, int(y[i] + R) + 2)):
            for u in range(max(0, int(x[i] - R)), min(W_, int(x[i] + R) + 2)):
                q = r[i] + .5 - math.hypot(u - x[i], v - y[i]); q = (0.0 if q < 0 else 1.0 if q > 1 else q) * a[i]
                if q > 0:
                    for k in range(3): dst[v, u, k] += (c[i, k] - dst[v, u, k]) * q


#      имя,       x,    y,   масштаб, отзеркалить (слева смотрят вправо), после какого заживления приходит, откуда идёт (px), сколько идёт (с)
CAST = [("samurai", 1738, 880, .575, 0, 0, 0, 0), ("umbrella", 300, 868, .530, 1, 1, -520, 1.7), ("boy", 584, 792, .300, 1, 2, -680, 2.2), ("lantern", 1540, 850, .480, 0, 3, 520, 1.6), ("maple", 98, 844, .465, 1, 4, -360, 1.4), ("elders", 1342, 780, .262, 0, 5, 680, 2.2)]


class People:
    def __init__(self):
        self.s = {}; side = {q[0]: q[4] for q in CAST}; side["kite"] = 1
        for nm, (im, pt) in _figures().items():
            x0, y0, x1, y1 = im.getchannel("A").getbbox(); x0, y0, x1, y1 = x0 - 6, y0 - 6, min(CW, x1 + 6), min(CH, y1 + 6); a = np.asarray(im.crop((x0, y0, x1, y1)), np.float32).copy(); a[..., 3] /= 255; a[..., :3] *= a[..., 3:]; px, py = FX - x0, FT - y0
            if pt is not None: pt = (pt[0] - FX, pt[1] - FT)
            if side[nm]: a = a[:, ::-1]; px = a.shape[1] - 1 - px; pt = (-pt[0], pt[1]) if pt is not None else None
            a = np.ascontiguousarray(a); A = cv2.GaussianBlur(a[..., 3], (0, 0), 1.0); k = 9 if side[nm] else -9                 # свет от солнца — из центра кадра
            sh = np.zeros_like(A); sh[4:] = A[:-4]; sh = np.roll(sh, -k, 1); r = cv2.GaussianBlur(np.clip(A - sh, 0, 1), (0, 0), 1.3) * np.where(a[..., 3] > .5, 1, 0); self.s[nm] = (a, np.ascontiguousarray(r.astype(np.float32)), float(px), float(py), pt)

    def pose(self, i, t, arrive, hits, joy):
        """Поза «бумажной фигурки»: пришёл вприпрыжку → стоит и дышит → вздрагивает от ударов → в финале прыгает от радости."""
        nm, x, y, s, m, _, off, dur = CAST[i]; dy = 0.0; an = .006 * math.sin(t * 1.15 + i * 1.7); u = (t - arrive) / dur if arrive > 0 else 1.0; z = s / .5
        if u <= 0: return None
        if u < 1: q = float(1 - (1 - u) ** 1.7); n = 7 if z > .8 else 10; x += (1 - q) * off; dy -= 15 * z * abs(math.sin(q * math.pi * n)); an += .035 * math.sin(q * math.pi * n)
        for t0, k in hits:
            q = t - t0 - abs(x - 960) / 6500
            if 0 < q < 1.2: dy -= k * z * max(0.0, math.sin(min(1, q / .26) * math.pi)); an += (-1 if m else 1) * .0032 * k * math.exp(-q * 5) * (1 - math.exp(-q * 30))
        if joy is not None and 0 < t - joy < 3.2: q = t - joy; dy -= 30 * z * abs(math.sin(math.pi * (1.75 * q + i * .37))) * float(sm(q / .3) * sm((3.2 - q) / .7)); an += .03 * math.sin(q * 9 + i)
        return x, y, dy, an, s

    def draw(self, im, t, p, Q, arrive, hits=(), joy=None, glow=None, kite=(540, 168)):
        """arrive[j] — когда приходит человек с номером волны j (0 — стоит с первого кадра)."""
        T, R = pal("tint", p), pal("rim", p); R_ = [float(v) for v in R]
        L = sorted(((CAST[i][2], i, self.pose(i, t, arrive[CAST[i][5]], hits, joy)) for i in range(len(CAST))), key=lambda q: q[0]); lam = float(sm((p - 2.2) / 2.2))
        for mir in (1, 0):
            for y, i, q in L:
                if q is None: continue
                x, y, dy, an, s = q; a, r, px, py, pt = self.s[CAST[i][0]]; k = .62 if mir else 1.0; tt = [float(v) * (.86 if mir else 1) for v in T]
                if mir: cv2_shadow(im, x, y, s)
                fig(im, a, r, px, py, x, y + dy, an, s, k, *tt, *R_, float(y) if mir else 0.0, Q, 640.0 * s)
                if mir: continue
                if CAST[i][0] == "lantern" and glow is not None and pt is not None:                         # фонарик разгорается в сумерках
                    lx, ly = x + pt[0] * s, y + dy + pt[1] * s; g = 1.0 * lam * (1 + .07 * math.sin(t * 7) + .05 * math.sin(t * 17)); yy, xx = np.mgrid[0:glow.shape[0], 0:glow.shape[1]]; e = np.exp(-((xx - lx / 8) ** 2 + (yy - ly / 8) ** 2) / 9.0) + .5 * np.exp(-((xx - lx / 8) ** 2 + (yy - (2 * y - ly) / 8) ** 2 / 3) / 7.0); glow += (e * 150 * g)[..., None].astype(np.float32) * np.array([1, .62, .26], np.float32)
                if CAST[i][0] == "boy":                                                                     # змей: леер провисает, змей покачивается
                    hx, hy = x + pt[0] * s, y + dy + pt[1] * s; up = float(sm((t - arrive[CAST[i][5]] - .5) / 2.4)); kx = hx + (kite[0] + 26 * math.sin(t * .8) - hx) * up; ky = hy + (kite[1] + 15 * math.sin(t * 1.27) - hy) * up; n = 150; w = np.linspace(0, 1, n)
                    dots(im, hx + (kx - hx) * w, hy + (ky - hy) * w + 30 * up * np.sin(np.pi * w), np.full(n, .45), np.tile(np.array([[250., 240, 222]]), (n, 1)), np.full(n, .55))
                    ka, kr, kpx, kpy, _ = self.s["kite"]; w0, h0 = ka.shape[1], ka.shape[0]
                    if up > .02: fig(im, ka, kr, w0 / 2, 112.0, kx, ky, .16 * math.sin(t * 1.1) + .1, .36 * (.4 + .6 * up), 1.0, *[min(1.0, float(v) * 1.12) for v in T], *R_, 0.0, Q, 1.0)


def cv2_shadow(im, x, y, s):
    """Мягкое пятно контакта у ступней."""
    x0, x1, y0, y1 = int(x - 95 * s * 2), int(x + 95 * s * 2), int(y - 9), int(y + 11); X0, X1 = max(0, x0), min(W, x1)
    if X1 <= X0: return
    yy, xx = np.mgrid[y0:y1, X0:X1]; m = np.exp(-(((xx - x) / (72 * s * 1.6)) ** 2 + ((yy - y - 1) / 4.6) ** 2)); im[y0:y1, X0:X1] *= (1 - .42 * m)[..., None].astype(np.float32)


if __name__ == "__main__":
    import sys, time
    S, Q = Sea(), People(); o = []
    for p, n in ((0, 1), (1.5, 2), (3, 4), (4.5, 5), (6, 6), (7, 6)):
        im = np.zeros((H, W, 3), np.float32); gl = np.zeros((H // 8, W // 8, 3), np.float32); a = time.time(); d = S.draw(im, 4.0 + p, p, [(.42, 960, 930, 1.2)], (255, 196, 96), .5); b = time.time(); Q.draw(im, 4.0 + p, p, d, [0.0] + [.01 if j < n else 99. for j in range(1, 6)], glow=gl); im += cv2.resize(cv2.GaussianBlur(gl, (0, 0), 3), (W, H)); print(p, round((b - a) * 1000), round((time.time() - b) * 1000), "мс"); o.append(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((800, 450), Image.LANCZOS))
    s = Image.new("RGB", (1600, 1350)); [s.paste(q, (800 * (i % 2), 450 * (i // 2))) for i, q in enumerate(o)]; s.save(sys.argv[1], quality=86)
