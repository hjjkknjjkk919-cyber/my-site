"""s2d03, сцена 18: шары удваиваются, их цвета складываются в картинку; потом они высыпаются и остаётся конечная заставка. python3 s3_d.py 18 sim|sheet|render"""
from s3_kit import *

NB = 8192; RR = lambda k: 60.0 * 2.0 ** (-.275 * k) * .99; T1, DT = .9, 1.60; TPIC, TDROP, TEND = 25.4, 31.6, 49.0


def picture():
    """Своя акула-талисман на лучах: крупные пятна, видно и по шарикам."""
    Z = 1012; im = Image.new("RGB", (Z * 2, Z * 2)); d = ImageDraw.Draw(im); c = Z; S = lambda *p: [(c + x * 2, c + y * 2) for x, y in p]
    for k in range(20): a, b = k * math.pi / 10, (k + 1) * math.pi / 10; d.polygon([(c, c), (c + 3000 * math.cos(a), c + 3000 * math.sin(a)), (c + 3000 * math.cos(b), c + 3000 * math.sin(b))], fill=(255, 196, 40) if k % 2 else (255, 120, 40))
    el = lambda x, y, rx, ry, col: d.ellipse((c + (x - rx) * 2, c + (y - ry) * 2, c + (x + rx) * 2, c + (y + ry) * 2), fill=col); K, B1, B2, WT = (22, 24, 52), (40, 130, 236), (110, 196, 255), (255, 255, 255)
    d.polygon(S((-70, -250), (30, -470), (90, -250)), fill=K); d.polygon(S((-44, -250), (26, -424), (66, -250)), fill=B1)
    for g in (-1, 1): d.polygon(S((g * 250, 60), (g * 470, 250), (g * 230, 260)), fill=K); d.polygon(S((g * 250, 92), (g * 418, 236), (g * 230, 236)), fill=B1)
    el(0, 10, 345, 335, K); el(0, 10, 318, 308, B1); el(0, -120, 210, 120, B2); el(0, -96, 214, 110, B1); el(0, 150, 262, 170, WT)
    mouth = [(-230, 70)] + [(x, 70 + 34 * math.sin((x + 230) / 460 * math.pi)) for x in range(-230, 231, 20)] + [(230 * math.cos(a), 74 + 196 * math.sin(a)) for a in np.linspace(0, math.pi, 30)]; d.polygon(S(*mouth), fill=(150, 14, 44)); el(0, 226, 110, 46, (255, 92, 124))
    for k in range(7): x = -198 + k * 66; y = 72 + 34 * math.sin((x + 230) / 460 * math.pi); d.polygon(S((x - 33, y - 6), (x + 33, y - 6), (x, y + 74)), fill=WT)
    for g in (-1, 1): el(g * 150, -70, 82, 86, K); el(g * 150, -70, 64, 68, WT); el(g * 138, -62, 36, 42, K); el(g * 126, -80, 15, 15, WT); el(g * 26, 34, 11, 9, K)
    for g in (-1, 1): d.line(S((g * 246, -176), (g * 92, -134)), fill=K, width=56)
    return np.asarray(im.resize((Z, Z), Image.LANCZOS), np.float32)


def sim18(seed=4):
    rg = np.random.default_rng(int(seed)); P, V = np.zeros((NB, 2)), np.zeros((NB, 2)); on = np.zeros(NB, bool); st = np.zeros(NB, np.int64); lv = np.zeros(NB, int); r = np.zeros(NB); P[0] = CX + 40, 260; V[0] = 260, 0; on[0] = True; r[0] = RR(0); n = 1; born = np.full(NB, -9.0); plan = []; hits = np.zeros((400000, 6)); nh = 0; F, Rr_, m, ev, C = [], [], [], [], []; h = 1 / 240; fi = 0; gen = 0; cir = np.array([CX, CY, R]); tl = 0.0
    while fi / FPS < TDROP + 1.9:
        t0 = fi / FPS
        if gen < 13 and t0 >= T1 + gen * DT: k = n; w = min(.95, .12 + .09 * gen); tt = t0 + w * rg.random(k) ** .8; plan = sorted(zip(tt, rg.permutation(k))); gen += 1; tl = t0 + w
        while plan and plan[0][0] <= t0:
            t, i = plan.pop(0); lv[i] += 1; lv[n] = lv[i]; a = rg.uniform(0, PI2_); q = np.array([math.cos(a), math.sin(a)]); o = r[i] * .35; P[n] = P[i] + q * o; P[i] -= q * o; r[n] = r[i] = r[i] * .72; b = 150 if n < 600 else 60; V[n] = V[i] + q * b; V[i] -= q * b; V[i, 1] -= 60; on[n] = True; born[n] = born[i] = t0; ev.append((t, 0, gen / 13, (P[i, 0] - CX) / R, .5)); n += 1
        tg = RR(lv[:n].astype(float)); r[:n] += np.minimum(tg - r[:n], (tg * .28 + .02) / 9)
        amp = 900 * ease(t0 / 2) * (1 - ease((t0 - 20.8) / 1.6)); gx = amp * math.sin(t0 * 2.35); big_ = n > 400
        for sb in range(4 if n < 3000 else 3):
            hh = 1 / 240 if n < 3000 else 1 / 180; t = t0 + sb * hh
            if t0 >= TDROP: cir[2] = 0
            nh = pbd(P, V, r, on, st, n, hh, gx, 1500.0, cir, NOSEG, NOPIN, 4 if not big_ else 5, .28, 1e9 if n < 60 else 220 if t0 < TDROP else 1e9, .72 if n < 40 else .3, .9995 if n < 60 else .997 if t0 < 23 else .98 if t0 < TDROP else 1, hits, nh, t, 90)
        F.append((P[:n] * 16).astype(np.int16)); Rr_.append((r[:n] * 256).astype(np.uint16)); m.append(n); C.append(n); fi += 1
        if fi == int(TPIC * FPS): D = P[:n].copy()
    pic = picture(); q = np.clip((D - (CX, CY + 78)) / .90 + (506, 506), 0, 1011).astype(int); col = pic[q[:, 1], q[:, 0]]; ns = int(TEND * FPS); ev += [(x[0], 1, 0, (x[1] - CX) / R, min(1, x[3] / 900)) for x in hits[:nh] if x[0] < TDROP and x[3] > 160] + [(TPIC, 9, 1, 0, 1), (TDROP, 8, 1, 0, 1)]
    print("шаров", n, "удвоения кончились", round(tl, 2), "верх кучи", round(D[:, 1].min())); store(18, ns, TPIC, ev, m=m, P=np.concatenate(F), r=np.concatenate(Rr_), col=col, born=born, cnt=C)


PI2_ = 2 * math.pi
class S18(Packed):
    def __init__(s):
        super().__init__(18); s.hud = hud(18, [[("THEY", w_), ("KEEP", w_)], [("DOUBLING.", r_)], [("WHAT", w_), ("ARE", w_), ("THEY", w_)], [("MAKING?", r_)]], "BALLS"); s.bg = s.hud.bg.copy(); B.ring(s.bg); s.nf = len(s.z["m"]); s.c = calm(s.z["cnt"]); s.b = bumps(s.c); s.no_ring = s.hud.bg.copy(); f = np.zeros((H, W, 3), np.float32); im = Image.new("RGBA", (W, H), 0); d = ImageDraw.Draw(im); F1, F2 = B.F1, B.F2
        def tx(x, y, t, size, col, face=F1, an="mm"): d.text((x, y), t, font=B.font(face, size), fill=(*col, 255), anchor=an)
        tx(960, 120, "WHAT DID THE BALLS MAKE?", 96, B.WHITE); tx(960, 222, "TELL ME IN THE COMMENTS", 58, B.YELLOW)
        for x in (90, 1130): d.rounded_rectangle((x, 380, x + 700, 380 + 394), 26, outline=(255, 255, 255, 255), width=6, fill=(20, 22, 30, 255))
        tx(440, 830, "NEXT VIDEO", 52, B.WHITE); tx(1480, 830, "ONE MORE", 52, B.WHITE); d.ellipse((960 - 118, 577 - 118, 960 + 118, 577 + 118), outline=(255, 66, 72, 255), width=8, fill=(20, 22, 30, 255)); tx(960, 744, "SUBSCRIBE", 44, B.RED); B.over(f, B.premul(im), 0, 0); s.end = f
        g = np.random.default_rng(7); s.ex = np.c_[g.uniform(20, W - 20, 90), g.uniform(-900, 1080, 90), g.uniform(8, 22, 90), g.uniform(60, 130, 90)]; s.ec = B.hue_rgb(B.HUES[g.integers(10, size=90)])
    def frame(s, i):
        t = i / FPS
        if i < s.nf:
            q, r = s.at(i, "P", "r"); n = len(q); q = q / 16.0; r = r / 256.0; f = s.bg.copy() if t < TDROP else s.no_ring.copy(); c = s.z["col"][:n].astype(float); w = np.exp(-np.maximum(0, t - s.z["born"][:n]) / .09) * (t >= s.z["born"][:n]); 
            if TPIC < t < TPIC + 2: d = np.hypot(q[:, 0] - CX, q[:, 1] - CY); w = np.maximum(w, .85 * np.exp(-((d - (t - TPIC) * 620) / 70) ** 2))
            w = w if n > 1 else w * 0; c = c + (255 - c) * (w * .65)[:, None]; B.splat(f, q[:, 0], q[:, 1], r, c.astype(np.float32)); s.hud.count(f, int(s.c[i]), s.b[i]); finale(f, t - TPIC)
            if t > TDROP + 1.1: k = ease((t - TDROP - 1.1) / .7); f = f * (1 - k) + s.endf(t) * k
            return f
        return s.endf(t)
    def endf(s, t):
        f = np.zeros((H, W, 3), np.float32); u = t - TDROP; y = (s.ex[:, 1] + s.ex[:, 3] * u) % 1240 - 80; B.splat(f, s.ex[:, 0], y, s.ex[:, 2], (s.ec * .42).astype(np.float32)); a = np.minimum(1, s.end.max(2, keepdims=True) / 18); return f * (1 - a) + s.end


if __name__ == "__main__": main({18: sim18}, {18: S18})
