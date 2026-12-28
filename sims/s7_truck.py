"""s2d07 №18 «Трак-удильщик»: каждая раздавленная машина делает колёса больше. Хватит ли колеса, чтобы перекатиться через каньон? Откуда: 2D Physics _Pd3UC6_Kd4, 2:01–2:22 (монстр-трак давит фургоны, колёса растут).
Своё: кузов — наш удильщик с лампой; ряд американских машин от мини до школьного автобуса; кузова мнутся по колонкам от настоящей нагрузки; каньон 25 футов колесо в 30 футов переезжает, провалившись на глубину, которую даёт геометрия.
python3 s7_truck.py sim | sheet [сек…] | ref <кадры> | render"""
import math, sys
import cv2
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, HERE, OUT, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, burst, line, dot, shine, disc, io, cl, mixp, stamp, shape, box, chip

SPEC = dict(tag="s7_truck", ref="2D Physics _Pd3UC6_Kd4, каждая машина увеличивает колёса, 2:01–2:22")
FT = 16.0; GY = 902.0; G = 1750.0; R0, R1 = 44.0, 240.0; DX = 4.0; SX = 1268.0; END = 22.4                                     # пикселей в футе, дорога, тяжесть, радиус колеса в начале и в конце, шаг колонок, место трака на экране
#        вид        длина высота
CARS = [("mini", 176, 78), ("sedan", 238, 74), ("taxi", 240, 82), ("sport", 232, 60), ("police", 242, 82), ("pickup", 268, 84), ("wagon", 250, 80), ("van", 246, 104), ("ambulance", 292, 124), ("icecream", 300, 138), ("limo", 430, 76), ("rv", 420, 150), ("fire", 452, 146), ("bus", 568, 150)]
GROW = (R1 / R0) ** (1 / len(CARS)); GAP = 25 * FT
def wb(R): return max(212.0, 2.14 * R + 22)


def road():
    """Где стоят машины и где обрыв: начало каждой машины, начало каньона."""
    x = 640.0; X = []; r = R0
    for k, (_, l, h) in enumerate(CARS): X.append(x); r *= GROW; x += l + 96 + .30 * r
    return np.array(X), x + 330


def profile(kind, l, h):
    """Крыша машины по колонкам: капот ниже, кабина выше."""
    n = int(l / DX) + 1; u = np.linspace(0, 1, n); f = dict(mini=((0, .42), (.06, .52), (.26, .58), (.40, .98), (.80, 1), (.94, .62), (1, .45)), sedan=((0, .44), (.05, .56), (.27, .60), (.41, .98), (.66, 1), (.82, .64), (.97, .60), (1, .46)), taxi=((0, .42), (.05, .54), (.27, .58), (.40, .92), (.5, 1), (.66, .92), (.82, .62), (.97, .58), (1, .44)), sport=((0, .40), (.05, .54), (.34, .66), (.50, 1), (.64, 1), (.90, .74), (1, .56)), police=((0, .42), (.05, .54), (.27, .58), (.40, .90), (.46, 1), (.58, 1), (.66, .90), (.82, .62), (.97, .58), (1, .44)), pickup=((0, .46), (.05, .58), (.24, .62), (.34, 1), (.54, 1), (.57, .62), (.98, .62), (1, .5)), wagon=((0, .44), (.05, .56), (.26, .60), (.38, .98), (.93, 1), (1, .56)), van=((0, .52), (.05, .66), (.14, .70), (.26, 1), (.98, 1), (1, .9)), ambulance=((0, .46), (.05, .56), (.14, .60), (.24, .84), (.30, 1), (1, 1)), icecream=((0, .44), (.05, .54), (.12, .58), (.22, .80), (.27, .94), (1, .94)), limo=((0, .44), (.03, .56), (.15, .60), (.23, .98), (.80, 1), (.90, .64), (.99, .58), (1, .46)), rv=((0, .56), (.03, .74), (.07, .98), (1, 1)), fire=((0, .60), (.02, .78), (.05, .92), (.24, .96), (.27, .80), (.32, .86), (1, .86)), bus=((0, .52), (.02, .60), (.12, .63), (.17, .96), (.20, 1), (.98, 1), (1, .9)))[kind]; return h * np.interp(u, *np.array(f).T)


@njit(cache=True)
def drive(X0, L_, HP, off, xc, gap, R0_, grow, ncar, nf, sub, out, hs, ev):
    """Трак: два колеса, кузов на пружинах, мотор. Колонки машин сминаются, когда колесо давит сильнее, чем они держат."""
    h = 1.0 / (60 * sub); H_ = HP.copy(); R = R0_; tgt = R0_; vr = 0.0; k = 0; x, v = 330.0, 300.0; w = max(212.0, 2.14 * R + 22); yF = yR = GY - R; vF = vR = 0.0; yb = GY - R - .68 * R - 62; vb = 0.0; ph = 0.0; om = 0.0; an = 0.0; KT = 5200.0
    for f in range(nf):
        for s in range(sub):
            a = (tgt - R) * 160 - vr * 17; vr += a * h; R += vr * h; w = max(212.0, 2.14 * R + 22); mb = 1.0 * (1 + 1.6 * (R - R0_) / 196); mw = .42 * (R / R0_) ** 1.25; I = mb * (w * .42 + 60) ** 2 * .34; Fx = 0.0; FY = [0.0, 0.0]
            for q in range(2):
                cx, cy = (x + w / 2, yF) if q == 0 else (x - w / 2, yR); fx = fy = 0.0; j0, j1 = int((cx - R) / DX), int((cx + R) / DX) + 1
                for j in range(j0, j1 + 1):
                    gx = j * DX; dx = gx - cx
                    if abs(dx) >= R: continue
                    yb_ = cy + math.sqrt(R * R - dx * dx); top = GY if not (xc < gx < xc + gap) else GY + 900.0; car = -1; c = 0
                    for m in range(max(0, k - 3), min(ncar, k + 3)):
                        c_ = int(round((gx - X0[m]) / DX))
                        if 0 <= c_ < off[m + 1] - off[m]: car = m; c = off[m] + c_; break
                    if car >= 0: top -= H_[c]
                    p = yb_ - top
                    if p <= 0: continue
                    if car >= 0 and H_[c] > .13 * HP[c]:
                        e = 1 - H_[c] / HP[c]; sg = 10.0 * (.55 + 2.6 * e * e + 70 * max(0.0, e - .72) ** 2); lim = sg / (KT / 1000)
                        if p > lim: d = (p - lim) * .35; H_[c] = max(.13 * HP[c], H_[c] - d); p = lim
                        if ev[car, 0] < 0 and q == 0: ev[car, 0] = (f + s / sub) / 60
                    F = KT / 1000 * min(p, 26.0) * DX * (1 + .02 * R); nx, ny = -dx / R, -math.sqrt(1 - (dx / R) ** 2); fx += F * nx * (1.0 if car < 0 else .16); fy += F * ny
                if q == 0: fy -= 9.0 * mw * vF * (1 if fy < 0 else 0)
                else: fy -= 9.0 * mw * vR * (1 if fy < 0 else 0)
                Fx += fx; FY[q] = fy
            L0 = .68 * R + 62; ks = mb * 95.0; cs = mb * 5.6; aF, aR = yb + math.sin(ph) * w / 2, yb - math.sin(ph) * w / 2; vaF, vaR = vb + om * w / 2, vb - om * w / 2; sF = ks * (L0 + mb * G / (2 * ks) - (yF - aF)) - cs * (vF - vaF); sR = ks * (L0 + mb * G / (2 * ks) - (yR - aR)) - cs * (vR - vaR)
            vF += (G + (FY[0] + sF) / mw) * h; vR += (G + (FY[1] + sR) / mw) * h; vb += (G - (sF + sR) / mb) * h; om += ((-sF + sR) * w / 2 / I - 1.2 * om) * h; ph += om * h; yF += vF * h; yR += vR * h; yb += vb * h; M_ = mb + 2 * mw; go = 0.0 if x > xc + gap + 620 else 330.0 + 130.0 * (R - R0_) / 196; dr = (go - v) * 3.2; dr = max(-900.0, min(2300.0 if xc - w / 2 < x < xc + gap + w else 1050.0, dr)); v += (dr + Fx / M_) * h; v = max(v, 0.0); x += v * h; an += v / R * h
            if k < ncar and x + w / 2 > X0[k] + L_[k] - 6: ev[k, 1] = (f + s / sub) / 60; k += 1; tgt = R0_ * grow ** k
        out[f, 0] = x; out[f, 1] = v; out[f, 2] = R; out[f, 3] = yF; out[f, 4] = yR; out[f, 5] = yb; out[f, 6] = ph; out[f, 7] = an; out[f, 8] = w; out[f, 9] = vb; out[f, 10] = k; out[f, 11] = FY[0]; out[f, 12] = FY[1]; hs[f] = H_


def sim():
    X, xc = road(); P = [profile(*c) for c in CARS]; off = np.r_[0, np.cumsum([len(p) for p in P])]; n = int(END * FPS); out = np.zeros((n, 13)); hs = np.zeros((n, off[-1]), np.float32); ev = np.full((len(CARS), 2), -1.0); drive(X, np.array([c[1] for c in CARS], float), np.concatenate(P), off, xc, GAP, R0, GROW, len(CARS), n, 16, out, hs, ev)
    r = Rec(); [r.shot(cnt=int(round(2 * v / FT))) for v in out[:, 2]]; r.save(18, out=out, hs=hs.astype(np.float16), off=off, X0=X, ev=ev, xc=xc); print("машины", [(CARS[i][0], round(a, 2), round(b, 2)) for i, (a, b) in enumerate(ev)]); t = np.arange(n) / FPS; print("каньон с", round(xc), "переднее у края", t[np.argmax(out[:, 0] + out[:, 8] / 2 > xc)].round(2), "заднее за краем", t[np.argmax(out[:, 0] - out[:, 8] / 2 > xc + GAP)].round(2), "самое медленное над каньоном", out[(out[:, 0] + out[:, 8] / 2 > xc) & (out[:, 0] - out[:, 8] / 2 < xc + GAP), 1].min().round()); print("осталось высоты", [round(float(hs[-1, off[i]:off[i + 1]].mean() / P[i].mean()), 2) for i in range(len(P))], "R", out[-1, 2].round(1))


K = 4                                                                                # рисунок машин вчетверо крупнее, потом вдвое меньше


def car(kind, l, h):
    """Машина сбоку, носом влево: кузов по той же линии крыши, что и физика → RGBA (premultiplied), вдвое крупнее экрана."""
    from PIL import Image, ImageDraw, ImageFont
    P = profile(kind, l, h); up = 7; im = Image.new("RGBA", ((l + 4) * K, (h + up) * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im); top = lambda u: float(np.interp(u * l / DX, np.arange(len(P)), P)); q = lambda u, y: ((u * l + 2) * K, (h + up - y) * K); ft = lambda f, s: ImageFont.truetype(str(f), int(s * K))
    base, dark, trim = dict(mini=((226, 46, 52), (128, 16, 28), (250, 250, 250)), sedan=((66, 132, 232), (24, 58, 132), (210, 226, 246)), taxi=((250, 198, 34), (158, 104, 8), (20, 20, 24)), sport=((132, 224, 48), (52, 112, 14), (18, 24, 16)), police=((244, 246, 250), (120, 128, 146), (20, 22, 30)), pickup=((38, 178, 172), (10, 88, 92), (236, 244, 244)), wagon=((214, 196, 160), (112, 92, 62), (142, 82, 38)), van=((250, 128, 40), (150, 62, 10), (250, 244, 226)), ambulance=((248, 248, 250), (140, 146, 160), (226, 40, 48)), icecream=((255, 236, 244), (176, 130, 152), (244, 96, 156)), limo=((240, 240, 246), (128, 130, 146), (30, 32, 40)), rv=((240, 226, 196), (140, 118, 84), (196, 84, 34)), fire=((222, 34, 34), (118, 8, 16), (252, 212, 70)), bus=((254, 188, 20), (160, 100, 4), (22, 20, 18)))[kind]
    U = np.linspace(0, 1, 160); low = .17 * h if h < 100 else 15; ln = [q(u, max(top(u) - (0 if .01 < u < .99 else 3), low + 2)) for u in U]; body = [q(.004, low)] + ln + [q(.996, low)]; m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(body, fill=255); g = np.linspace(1.10, .80, im.size[1])[:, None, None]; c = np.clip(np.array(base)[None, None] * g, 0, 255).repeat(im.size[0], 1).astype(np.uint8); im.paste(Image.fromarray(np.dstack([c, np.full(c.shape[:2], 255, np.uint8)])), (0, 0), m)
    big = h > 100; r = 13.5 if not big else 17.0; ax = dict(limo=(.105, .88), bus=(.17, .80), fire=(.15, .70, .80), rv=(.13, .72, .80), icecream=(.14, .80), ambulance=(.16, .80), van=(.17, .82), mini=(.17, .82), pickup=(.16, .80)).get(kind, (.165, .815))
    def glass(a, b, v0, ins=6.0, cuts=(), hi=None):
        uu = np.linspace(a, b, 60); t = [min(top(u) - ins, hi if hi else 1e9) for u in uu]; pts = [q(u, y) for u, y in zip(uu, t) if y > v0 + 3]
        if len(pts) < 3: return
        ua = [u for u, y in zip(uu, t) if y > v0 + 3]; poly = pts + [q(ua[-1], v0), q(ua[0], v0)]; d.polygon(poly, fill=(26, 38, 60, 255)); mk = Image.new("L", im.size, 0); ImageDraw.Draw(mk).polygon(poly, fill=255); sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); e = ImageDraw.Draw(sh); y1 = max(t)
        for z in np.arange(a - .1, b, 34 / l): e.polygon([q(z, v0 - 2), q(z + 9 / l, v0 - 2), q(z + (9 + (y1 - v0) * .7) / l, y1 + 2), q(z + (y1 - v0) * .7 / l, y1 + 2)], fill=(116, 176, 222, 215))
        im.paste(sh, (0, 0), Image.fromarray((np.asarray(mk) * (np.asarray(sh)[..., 3] / 255.0) * .62).astype(np.uint8))); d.line(poly + [poly[0]], fill=(*trim, 255) if kind in ("limo", "sedan", "pickup") else (14, 16, 24, 255), width=int(1.4 * K))
        for z in cuts: d.line([q(z, v0 - 1), q(z, top(z) - 2)], fill=(*base, 255), width=int(3.4 * K))
    seam = lambda u, a, b, w=1.2: d.line([q(u, a), q(u, b)], fill=(*dark, 255), width=int(w * K)); bar = lambda a, b, y0, y1, c: d.rectangle([*q(a, y1), *q(b, y0)], fill=(*c, 255)); txt = lambda s, u, y, z, c, f=B.F2: d.text(q(u, y), s, font=ft(f, z), fill=(*c, 255), anchor="mm")
    if kind in ("sedan", "taxi", "police", "mini", "sport", "wagon", "limo", "pickup"):
        a, b, cuts = dict(sedan=(.29, .81, (.53,)), taxi=(.29, .81, (.53,)), police=(.29, .81, (.53,)), mini=(.27, .93, (.55,)), sport=(.36, .80, (.60,)), wagon=(.28, .97, (.48, .70)), limo=(.16, .89, (.28, .38, .48, .58, .68, .78)), pickup=(.25, .55, ()))[kind]; v = .60 * h if kind != "sport" else .68 * h; keep = 74 if kind == "taxi" else 73 if kind == "police" else None; glass(a, b, v, 5.0, cuts, keep)
        for u in cuts: seam(u, low + 4, v - 1)
        for u in cuts:
            if kind != "police": bar(u + .016, u + .016 + 10 / l, v - 9, v - 6.4, trim if kind != "taxi" else dark)
    if kind == "mini": [bar(u, u + 5 / l, low, top(u + .01) - 1, trim) for u in (.10, .145)]; bar(.0, 1, low, low + 4, (30, 30, 36))
    if kind == "sedan": bar(.01, .99, .40 * h, .44 * h, trim)
    if kind == "taxi":
        for i in range(26): bar(.05 + i * .035, .05 + (i + 1) * .035, .36 * h, .43 * h, trim if i % 2 else (250, 250, 246)); bar(.05 + i * .035, .05 + (i + 1) * .035, .43 * h, .50 * h, trim if i % 2 == 0 else (250, 250, 246))
        d.rounded_rectangle([*q(.42, h - 1), *q(.60, h - 11)], 3 * K, fill=(252, 250, 230, 255), outline=(20, 20, 24, 255), width=K); txt("TAXI", .51, h - 6, 9, (20, 20, 24))
    if kind == "sport": bar(.02, .98, .30 * h, .36 * h, trim); d.polygon([q(.86, .76 * h), q(1.0, .98 * h), q(1.0, .88 * h), q(.90, .70 * h)], fill=(*trim, 255)); [d.ellipse([*q(u, 24), *q(u + 6 / l, 18)], fill=(20, 26, 18, 255)) for u in (.30, .335, .37)]
    if kind == "police": bar(.0, .29, low, .54 * h, trim); bar(.76, 1, low, .54 * h, trim); txt("POLICE", .525, .43 * h, 15, (24, 40, 110)); bar(.455, .52, h - 9, h - 1, (238, 40, 48)); bar(.52, .585, h - 9, h - 1, (50, 104, 250))
    if kind == "pickup": bar(.57, .99, .60 * h, .63 * h, (240, 246, 246)); seam(.57, low, .60 * h, 2); bar(.02, .98, .33 * h, .37 * h, trim); seam(.30, low + 3, .56 * h)
    if kind == "wagon": bar(.09, .95, .26 * h, .52 * h, trim); [d.line([q(.09, y), q(.95, y)], fill=(104, 54, 22, 255), width=K) for y in np.linspace(.29, .50, 5) * h]; d.rectangle([*q(.09, .52 * h), *q(.95, .26 * h)], outline=(236, 214, 170, 255), width=int(1.6 * K)); bar(.42, .92, h - 3, h - 1, (60, 50, 40)); seam(.48, low, .58 * h); seam(.70, low, .58 * h)
    if kind == "van":
        for y0, y1 in ((.0, .0),): pass
        mk = [q(.0, .50 * h)] + [q(u, max(top(u), .5 * h)) for u in U] + [q(1, .50 * h)]; d.polygon(mk, fill=(*trim, 255)); d.line([q(.0, .50 * h), q(1, .50 * h)], fill=(*dark, 255), width=int(1.6 * K)); glass(.13, .97, .60 * h, 11, (.30, .50, .73))
        for u, y, cc in ((.38, .32, (255, 238, 90)), (.56, .28, (255, 120, 180)), (.90, .34, (120, 220, 250)), (.68, .36, (255, 255, 255))):
            for k in range(6): a = k * math.pi / 3; x_, y_ = u * l + 6.2 * math.cos(a), y * h + 6.2 * math.sin(a); d.ellipse([(x_ + 2 - 3.6) * K, (h + up - y_ - 3.6) * K, (x_ + 2 + 3.6) * K, (h + up - y_ + 3.6) * K], fill=(*cc, 255))
            d.ellipse([(u * l + 2 - 3) * K, (h + up - y * h - 3) * K, (u * l + 2 + 3) * K, (h + up - y * h + 3) * K], fill=(250, 190, 30, 255))
    if kind == "ambulance":
        glass(.12, .30, .58 * h, 6, (.245,)); bar(.0, 1, .36 * h, .45 * h, trim); seam(.31, low, h - 4, 1.6); seam(.72, low, h - 6); txt("AMBULANCE", .53, .60 * h, 19, trim); txt("911", .86, .62 * h, 22, (30, 70, 190)); [bar(.33 + .16 * k, .33 + .16 * k + 13 / l, h - 7, h - 1, (240, 40, 48)) for k in range(5)]; bar(.44, .62, .72 * h, .88 * h, (26, 38, 60)); bar(.445, .53, .73 * h, .87 * h, (104, 160, 206))
    if kind == "icecream":
        glass(.10, .26, .55 * h, 6, ()); bar(.0, 1, low, .30 * h, trim); seam(.275, low, .92 * h, 1.6); a, b = .33, .66; bar(a, b, .48 * h, .76 * h, (54, 40, 66)); [d.polygon([q(a - .012 + (b - a + .024) * i / 9, .84 * h), q(a - .012 + (b - a + .024) * (i + 1) / 9, .84 * h), q(a - .02 + (b - a + .04) * (i + 1) / 9, .70 * h), q(a - .02 + (b - a + .04) * i / 9, .70 * h)], fill=(*(trim if i % 2 else (255, 255, 255)), 255)) for i in range(9)]; txt("ICE CREAM", .495, .385 * h, 17, (240, 70, 140)); u, y = .84, .40; d.polygon([q(u - .035, (y + .13) * h), q(u + .035, (y + .13) * h), q(u, (y - .16) * h + 6)], fill=(226, 160, 84, 255)); [d.ellipse([(u * l + 2 + o - s) * K, (h + up - yy * h - s) * K, (u * l + 2 + o + s) * K, (h + up - yy * h + s) * K], fill=(*c_, 255)) for o, yy, s, c_ in ((-6, .56, 9, (255, 150, 190)), (6, .56, 9, (150, 226, 210)), (0, .67, 9.5, (255, 240, 190)))]; d.ellipse([(u * l + 2 - 3) * K, (h + up - .76 * h - 3) * K, (u * l + 2 + 3) * K, (h + up - .76 * h + 3) * K], fill=(230, 30, 50, 255))
    if kind == "limo": bar(.01, .99, .38 * h, .42 * h, (188, 192, 206)); bar(.02, .98, .20 * h, .24 * h, (188, 192, 206))
    if kind == "rv":
        glass(.02, .125, .52 * h, 9, ()); [d.line([q(u, (.34 + .10 * math.sin(3.2 * u + o)) * h) for u in np.linspace(.02, .98, 50)], fill=(*c_, 255), width=int(w_ * K)) for o, c_, w_ in ((.0, trim, 9), (.28, (240, 150, 50), 6), (.5, (120, 60, 30), 3))]
        for a, b in ((.20, .32), (.48, .62), (.82, .94)): bar(a, b, .58 * h, .82 * h, (26, 38, 60)); d.polygon([q(a, .58 * h), q(a + .05, .58 * h), q(a + .085, .82 * h), q(a + .035, .82 * h)], fill=(110, 166, 210, 255)); d.rectangle([*q(a, .82 * h), *q(b, .58 * h)], outline=(110, 90, 66, 255), width=int(1.6 * K))
        d.rectangle([*q(.36, .84 * h), *q(.44, low + 2)], outline=(130, 108, 78, 255), width=int(1.8 * K)); bar(.375, .425, .62 * h, .78 * h, (40, 56, 84)); txt("ROAD TRIP", .73, .70 * h, 13, (150, 70, 30))
    if kind == "fire":
        glass(.02, .235, .56 * h, 12, (.115,)); bar(.0, 1, .30 * h, .40 * h, (250, 250, 250)); bar(.0, 1, .33 * h, .37 * h, trim); txt("FIRE DEPT", .50, .56 * h, 24, trim); d.line([q(.27, .82 * h), q(.99, .82 * h)], fill=(214, 220, 230, 255), width=int(3 * K)); d.line([q(.27, .74 * h), q(.99, .74 * h)], fill=(214, 220, 230, 255), width=int(3 * K)); [d.line([q(u, .74 * h), q(u, .82 * h)], fill=(214, 220, 230, 255), width=int(2 * K)) for u in np.arange(.28, .99, .028)]; bar(.09, .16, h * .96 - 8, h * .96 - 1, (70, 120, 250)); [bar(u, u + .055, .44 * h, .64 * h, (150, 156, 170)) for u in (.70, .765, .83, .895)]; seam(.25, low, .84 * h, 2)
    if kind == "bus":
        glass(.135, .19, .60 * h, 8, ())
        for k in range(9): a = .215 + .084 * k; d.rounded_rectangle([*q(a, .88 * h), *q(a + .068, .62 * h)], 2 * K, fill=(26, 38, 60, 255), outline=(14, 14, 18, 255), width=int(1.3 * K)); d.polygon([q(a + .008, .64 * h), q(a + .024, .64 * h), q(a + .044, .86 * h), q(a + .028, .86 * h)], fill=(112, 170, 214, 255))
        [bar(.0 if y < .4 else .19, 1, y * h, y * h + 2.6, trim) for y in (.24, .40, .56)]; txt("SCHOOL BUS", .58, .485 * h, 17, trim); x_, y_ = q(.262, .335 * h); d.regular_polygon((x_, y_, 9 * K), 8, 22.5, fill=(222, 30, 36, 255), outline=(255, 255, 255, 255)); d.text((x_, y_), "STOP", font=ft(B.F2, 6.5), fill=(255, 255, 255, 255), anchor="mm"); [d.ellipse([*q(u, h - 3), *q(u + 7 / l, h - 10)], fill=(240, 60, 40, 255)) for u in (.205, .965)]
    bar(.0, .012 + 5 / l, .36 * h if not big else .26 * h, (.36 * h if not big else .26 * h) + 9, (255, 246, 190)); bar(.988 - 4 / l, 1, .36 * h if not big else .26 * h, (.36 * h if not big else .26 * h) + 10, (236, 40, 40)); bar(.0, 1, low - 1, low + 3.2, (44, 48, 60)); bar(-.002, .02, low - 2, low + 6, (196, 202, 214)); bar(.98, 1.002, low - 2, low + 6, (196, 202, 214)); d.line(ln, fill=(*[int(v * .42) for v in dark], 255), width=int(2.2 * K), joint="curve")
    for u in ax: x_, y_ = u * l + 2, h + up - r; d.pieslice([(x_ - r - 4) * K, (y_ - r - 4) * K, (x_ + r + 4) * K, (y_ + r + 4) * K], 180, 360, fill=(14, 14, 20, 255)); [d.ellipse([(x_ - a) * K, (y_ - a) * K, (x_ + a) * K, (y_ + a) * K], fill=(*c_, 255)) for a, c_ in ((r, (16, 17, 22)), (r * .82, (44, 46, 56)), (r * .58, (200, 206, 218)), (r * .44, (120, 126, 142)), (r * .16, (228, 232, 240)))]
    a = np.asarray(im, np.float32) / 255; a[..., :3] *= a[..., 3:]; n_, m_ = a.shape[:2]; return a[:n_ // 2 * 2, :m_ // 2 * 2].reshape(n_ // 2, 2, m_ // 2, 2, 4).mean((1, 3)), P


def noise1(n, step, seed): rg = np.random.default_rng(seed); m = n // step + 3; k = rg.normal(0, 1, m); x = np.arange(n) / step; i = x.astype(int); u = x - i; u = u * u * (3 - 2 * u); return k[i] * (1 - u) + k[i + 1] * u


XA = -980                                                                            # с какого места нарисована земля


def ground(xc, w):
    """Дорога и красные скалы в разрезе; в каньоне — ступенчатые стены и тёмная даль. → цвет, прозрачность, даль."""
    h = H - int(GY); x = np.arange(w); y = np.arange(h)[:, None].astype(float); d = y + 7 * noise1(w, 260, 1) + 2.6 * noise1(w, 47, 2); C = np.array([(172, 72, 42), (208, 110, 62), (142, 52, 36), (226, 146, 88), (122, 44, 36), (186, 88, 52), (156, 60, 40), (214, 122, 72)], float); e = np.cumsum([0, 15, 26, 11, 30, 19, 34, 14, 40, 22, 60, 60]) + 14; b = np.zeros((h, w), int)
    for i, v in enumerate(e): b += d > v
    c = C[b % 8]; n = cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.3, sigmaY=.8); n /= n.std(); c = c * (1 + .075 * n)[..., None]; ed = np.abs(np.diff(b, axis=0, prepend=b[:1])) > 0; c[ed] *= .55; fade = np.clip(1.02 - y / h * .74, .2, 1)[..., None]; c = c * fade; far = c * .13
    road = y < 13; c = np.where(road[..., None], np.array([50, 52, 62.0]) * (1 + .05 * n[..., None]), c); c[:3] = (150, 154, 170); c[3:4] = (96, 100, 114); c[13:16] = (96, 72, 60)
    a = np.ones((h, w)); st = np.interp(y[:, 0], [0, 13, 14, 40, 41, 78, 79, 120, 121, 178], [0, 0, 5, 7, 15, 17, 25, 28, 38, 42]); q = 2.4 * noise1(h, 9, 8); L_, R_ = xc - XA - st + q, xc + GAP - XA + st + q; X = x[None] + .5; a *= 1 - np.clip(X - L_[:, None] + .5, 0, 1) * np.clip(R_[:, None] - X + .5, 0, 1); rim = np.exp(-np.minimum(np.abs(X - L_[:, None]), np.abs(X - R_[:, None])) / 5.0) * (y > 13); c += (np.array([255, 190, 130.0]) * fade - c) * (.55 * rim)[..., None]; far = far * np.clip(1 - y / h * .8, 0, 1)[..., None]
    return (c * a[..., None]).astype(np.float32), a.astype(np.float32), far.astype(np.float32)


def mesas(seed, base, col, n, lo, hi, w=2800):
    """Столовые горы: ступени и пласты, лента повторяется."""
    rg = np.random.default_rng(seed); h = np.zeros(w); x = np.arange(w)
    for k in range(n): c, r, t = (k + rg.uniform(.1, .9)) * w / n, rg.uniform(110, 250), rg.uniform(lo, hi); d = np.abs((x - c + w / 2) % w - w / 2); h = np.maximum(h, t * np.interp(d, [0, r * .62, r * .70, r * .84, r * .88, r * 1.5], [1, 1, .74, .66, .40, 0]))
    h += base + 3 * np.abs(noise1(w, 23, seed)); hh = 420; y = hh - np.arange(hh)[:, None] - .5; a = np.clip(h[None] - y + .5, 0, 1); band = .82 + .18 * np.sin((y + 5 * noise1(w, 120, seed + 1)[None]) * .24) ** 2; sh = np.clip(.55 + .45 * y / (hi + base), 0, 1.1); return np.dstack([np.array(col, float)[None, None] * (band * sh)[..., None] * a[..., None], a]).astype(np.float32)


def tyre(n=512):
    """Колесо монстр-трака: грунтозацепы, буквы на боку, золотой диск, болты, середина под число."""
    from PIL import Image, ImageDraw, ImageFont
    k = 2; m = n * k; y, x = np.mgrid[:m, :m] + .5; x, y = (x - m / 2) / (m / 2), (y - m / 2) / (m / 2); r = np.hypot(x, y); t = np.arctan2(y, x); L_ = 24; u = (t / (2 * np.pi) * L_) % 1; lug = (u > .16) & (u < .74); R = np.where(lug, .985, .915); u2 = ((t + .55 * (r - .8)) / (2 * np.pi) * L_ + .5) % 1; c = np.zeros((m, m, 3)); c[:] = (30, 31, 38); c[(r > .915)] = (44, 46, 55); sh = (r > .775) & (r <= .915); c[sh & (u2 > .2) & (u2 < .66)] = (58, 60, 71); c[sh & ((u2 <= .2) | (u2 >= .66))] = (20, 21, 27); c[(np.abs(r - .775) < .006) | (np.abs(r - .60) < .005)] = (74, 77, 90); c[(r > .915) & (r > R - .018)] = (76, 79, 92)
    g = 1 + .35 * np.cos(t * 2 + 1.0); rim = (r < .56) & (r > .485); c[rim] = (np.array([255, 196, 52.0]) * np.clip(.62 + .34 * g[rim], .5, 1.15)[:, None]).clip(0, 255); c[(r <= .485)] = (24, 25, 32); sp = np.abs(((t / (2 * np.pi) * 8) % 1) - .5); a = (r <= .485) & (sp < .27) & (r > .2); c[a] = (np.array([224, 168, 40.0]) * (.70 + .30 * (1 - sp[a] / .27))[:, None]); c[(np.abs(r - .485) < .006)] = (90, 58, 8); c[r < .30] = (222, 226, 236); c[r < .268] = (16, 17, 22)
    for i in range(10): q = i * 2 * np.pi / 10; d = np.hypot(x - .355 * np.cos(q), y - .355 * np.sin(q)); c[d < .030] = (240, 242, 248); c[d < .016] = (110, 114, 128)
    im = Image.fromarray(np.dstack([c, np.clip((R - r) * m / 2 + .5, 0, 1) * 255]).astype(np.uint8)); f = ImageFont.truetype(str(B.F1), int(.125 * m))
    for w0, word in ((-np.pi / 2, "ANGLER"), (np.pi / 2, "ANGLER")):
        for i, ch in enumerate(word): q = w0 + (i - (len(word) - 1) / 2) * .235; g_ = Image.new("RGBA", (int(.2 * m),) * 2, (0, 0, 0, 0)); ImageDraw.Draw(g_).text((.1 * m, .1 * m), ch, font=f, fill=(236, 238, 246, 255), anchor="mm"); g_ = g_.rotate(-math.degrees(q + np.pi / 2), resample=Image.BICUBIC); im.alpha_composite(g_, (int(m / 2 + .688 * m / 2 * math.cos(q) - .1 * m), int(m / 2 + .688 * m / 2 * math.sin(q) - .1 * m)))
    a = np.asarray(im, np.float32) / 255; a[..., :3] *= a[..., 3:]; o = [a.reshape(n, k, n, k, 4).mean((1, 3))]
    while o[-1].shape[0] > 100: v = o[-1]; o.append(v.reshape(v.shape[0] // 2, 2, v.shape[1] // 2, 2, 4).mean((1, 3)))
    return o


ZF = .42


def fish_poses():
    """Удильщик-кузов в 14 положениях пасти и отдельно лампа на удочке (качается сама)."""
    import s7_angler as AF
    AF.FH = 1190; AF.maps = njit(AF.maps.py_func); F = AF.Fish(); A = AF.A

    def shot(fn):
        o = []
        for bg in (0.0, 255.0): g = np.full((1240, 1720, 3), bg, np.float32); fn(g); o.append(cv2.resize(g, None, fx=ZF, fy=ZF, interpolation=cv2.INTER_AREA))
        a = np.clip(1 - (o[1] - o[0]).mean(2) / 255, 0, 1); return np.dstack([np.clip(o[0], 0, 255) / 255, a]).astype(np.float32)
    def body(j):
        def fn(g): F.back(g, j, 0.0); b = lambda k: AF.lay(g, cv2.remap(F.L[k], *F.m, cv2.INTER_LINEAR), AF.FX, AF.FY); b("far"); b("skin"); AF.lay(g, F.turned("paw", 0.0, AF.PROOT), AF.FX, AF.FY); [AF.lay(g, F.turned(k, q, A.HINGE), AF.FX, AF.FY) for k, q in (("low", j), ("up", 0.0))]
        return fn
    J = np.linspace(0, 21, 14); P = [shot(body(float(j))) for j in J]; root = np.array([AF.CX, AF.CY]) + np.asarray(AF.LROOT, float) * AF.R; l = shot(lambda g: AF.lay(g, F.turned("lure", 0.0, AF.LROOT), AF.FX, AF.FY)); return J, P, l, root


@njit(cache=True)
def crushed(dst, art, X0, S, gy, h, P, l):
    """Машина, смятая по колонкам: рисунок сжат по высоте там, где прошло колесо, железо идёт складками."""
    n = len(P)
    for px in range(max(0, int(X0 - S) - 3), min(dst.shape[1], int(X0 - S + l) + 5)):
        gx = px + .5 + S - X0; q = min(max(gx / 4.0, 0.0), n - 1.001); i = int(q); u = q - i; hh = h[i] * (1 - u) + h[i + 1] * u; p = P[i] * (1 - u) + P[i + 1] * u; s = min(1.0, hh / p); e = 1 - s; hh += 2.6 * e * math.sin(i * 1.9 + 3 * math.sin(i * .7)); top = hh * (p + 5) / p
        for y in range(max(0, int(gy - top) - 1), min(dst.shape[0], int(gy) + 1)):
            v = (gy - y - .5) / hh * p
            if v < 0 or v > p + 6: continue
            ax = gx + 2 + 6.5 * e * math.sin(v * .33 + i * .8); ax = ax * 2 - .5; ay = art.shape[0] - v * 2 - .5; j, k = int(math.floor(ax)), int(math.floor(ay))
            if j < 0 or k < 0 or j >= art.shape[1] - 1 or k >= art.shape[0] - 1: continue
            fu, fv = ax - j, ay - k; w00, w01, w10, w11 = (1 - fu) * (1 - fv), fu * (1 - fv), (1 - fu) * fv, fu * fv; a = art[k, j, 3] * w00 + art[k, j + 1, 3] * w01 + art[k + 1, j, 3] * w10 + art[k + 1, j + 1, 3] * w11
            if a <= 0: continue
            fold = 1 + .34 * e * math.sin(i * 1.35 + v * .55); fold *= 1 - .22 * e
            for c in range(3): t = (art[k, j, c] * w00 + art[k, j + 1, c] * w01 + art[k + 1, j, c] * w10 + art[k + 1, j + 1, c] * w11) * 255 * fold; dst[y, px, c] = dst[y, px, c] * (1 - a) + min(255.0 * a, t)


class Scene(Fast):
    NO = 18; ROWS = [[("EVERY CAR IT", WHITE)], [("CRUSHES MAKES THE", WHITE)], [("WHEELS BIGGER. CAN IT", WHITE)], [("CROSS THE CANYON?", RED)]]; LABEL = "WHEEL, FEET"; SIZE = 58; EVERY = 4

    def setup(s):
        z = s.z; s.o, s.hs, s.off0, s.X0, s.ev, s.xc = z["out"], z["hs"], z["off"], z["X0"], z["ev"], float(z["xc"]); s.cars = [car(*c) for c in CARS]; s.gw = int(s.xc + GAP + 2700 - XA); s.gc, s.ga, s.gf = ground(s.xc, s.gw); s.m1 = mesas(3, 34, (92, 34, 40), 6, 90, 210); s.m2 = mesas(8, 14, (140, 54, 44), 5, 50, 130); s.ty = tyre(); s.J, s.fp, s.lure, s.root = fish_poses(); t = np.arange(len(s.o)) / FPS; k = int(np.argmax(s.o[:, 0] - s.o[:, 8] / 2 > s.xc + GAP)); s.done = k / FPS; s.last(s.done + .1, "YES! 30 BEATS 25!")
        rg = np.random.default_rng(2); y = np.arange(H)[:, None, None] / GY; s.sky = (np.array([74, 24, 40.0]) * np.clip((y - .42) / .58, 0, 1) ** 1.8 + np.array([96, 40, 14.0]) * np.clip((y - .74) / .26, 0, 1) ** 2.2).repeat(W, 1).astype(np.float32); n = 150; disc(s.sky, rg.uniform(0, W, n), rg.uniform(0, 640, n), np.zeros(n), rg.uniform(.6, 1.7, n), np.full((n, 3), 235.0), rg.uniform(.2, .8, n))
        a = np.gradient(s.o[:, 9]) * FPS; q = v = 0.0; sw = np.zeros(len(t)); ax = np.gradient(s.o[:, 1]) * FPS                                             # лампа — маятник: её качают толчки кузова
        for i in range(len(t)): v += (-46 * q - 2.6 * v - .010 * np.clip(ax[i], -2500, 2500) + .006 * np.clip(a[i], -4000, 4000)) / FPS; q += v / FPS; sw[i] = q
        s.sw = np.clip(sw, -.5, .5); jaw = 5 + 5 * np.clip(np.abs(s.o[:, 9]) / 260, 0, 1.6)
        for a_, b_ in s.ev:
            for w0 in (a_, b_): u = t - w0; jaw += np.where((u > -.16) & (u < 0), 9 * (u + .16) / .16, 0) + np.where((u >= 0) & (u < .10), 9 - 24 * u / .10, 0) + np.where((u >= .10) & (u < .30), -15 * (1 - (u - .10) / .20), 0)
        u = t - s.done; jaw += np.where(u > 0, 6 * np.sin(np.clip(u, 0, 1.2) / 1.2 * np.pi), 0); s.jaw = np.clip(np.convolve(np.pad(jaw, 2, mode="edge"), np.ones(5) / 5, "valid"), .2, 20.5)

    def strip(s, f, a, off, y0, k=1.0):
        w = a.shape[1]; o = off % w; i = int(o); u = o - i; c = (np.arange(W) + i) % w; b = a[:, c] * (1 - u) + a[:, (c + 1) % w] * u; g = f[y0:y0 + a.shape[0]]; b = b[:g.shape[0]]; g *= 1 - b[..., 3:]; g += b[..., :3] * k

    def wheel(s, f, x, y, R, an, num, dark=0.0):
        d = 2 * R / .985; k = 0
        while k + 1 < len(s.ty) and s.ty[k + 1].shape[0] >= d * .98: k += 1
        q = s.ty[k]; q = np.dstack([q[..., :3] * (1 - dark), q[..., 3]]).astype(np.float32) if dark else q; stamp(f, q, x, y, d / q.shape[0], 1.0, an)
        if num: line(f, [(x + .87 * R * math.cos(a), y + .87 * R * math.sin(a)) for a in np.linspace(3.5, 4.5, 14)], max(2.0, .05 * R), (190, 196, 214), .28, a0=.28); say(f, num, x, y, max(12, int(.30 * R)), YELLOW)

    def sign(s, f, x, y, w, h, rows, col, ink, post=1):
        if x < -w or x > W + w: return
        line(f, [(x, y), (x, GY)], 9, (120, 126, 140)) if post else None; box(f, x, y, w / 2, h / 2, 12, ink); box(f, x, y, w / 2 - 4, h / 2 - 4, 9, col)
        for r, z, dy in rows: say(f, r, x, y + dy, z, ink)

    def draw(s, f, i, t):
        o = s.o[i]; x, v, R, yF, yR, yb, ph, an, w = o[:9]; S = x - SX; f += s.sky; s.strip(f, s.m1, S * .10, int(GY) - 420); s.strip(f, s.m2, S * .22 + 900, int(GY) - 420); a = S - XA; j = int(a); u = a - j; h = H - int(GY); g = f[int(GY):]; g[:] = s.gf[:, j:j + W] * (1 - u) + s.gf[:, j + 1:j + 1 + W] * u; X = lambda q: q - S
        s.sign(f, X(470), 600, 250, 118, [("CANYON", 46, -24), ("25 FT WIDE", 38, 26)], (14, 112, 62), WHITE); s.sign(f, X(s.X0[6] - 60), 560, 150, 150, [("ROUTE", 26, -40), ("66", 74, 18)], (246, 246, 250), (20, 22, 30)); s.sign(f, X(s.xc - 560), 520, 230, 118, [("BRIDGE", 46, -24), ("OUT!", 46, 26)], (255, 140, 26), (22, 18, 14))
        for q, z in ((60, 1.0), (1900, .8), (3300, 1.15), (4700, .9), (6100, 1.1), (s.xc + GAP + 420, 1.2), (s.xc + GAP + 1100, .9)): s.cactus(f, X(q), z)
        n = str(int(round(2 * R / FT))); rx, fx = SX - w / 2, SX + w / 2; far = 14 + .05 * R; s.wheel(f, rx + far, yR - 5, R * .97, an + .4, "", .55); s.wheel(f, fx + far, yF - 5, R * .97, an + .9, "", .55); z = .235 + .135 * (R - R0) / (R1 - R0); c, sn = math.cos(ph), math.sin(ph); bh = 1000 * z; T = lambda a_, b_: (SX + a_ * c - b_ * sn, yb + a_ * sn + b_ * c); fy = .30 * bh; bar = (255, 146, 32)
        for (hx, hy), sx in (((rx, yR), -1), ((fx, yF), 1)):                       # подвеска: рычаги и пружина от оси к раме
            m = T(sx * w * .40, fy); e = T(sx * w * .20, fy)
            for p in (e, m): line(f, [p, (hx, hy)], 13, (40, 20, 8)); line(f, [p, (hx, hy)], 8, bar)
            top = np.array(T(sx * w * .33, fy - 26)); d = np.array([hx, hy]) - top; q = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9); r_ = 9 + .035 * R; pts = [top + d * k / 16 + q * r_ * (0 if k in (0, 16) else 1 if k % 2 else -1) for k in range(17)]; line(f, pts, 9, (24, 24, 30)); line(f, pts, 5.5, (236, 240, 250))
        s.pipes(f, T, z, t); k = float(np.interp(s.jaw[i], s.J, np.arange(len(s.J)))); a_ = min(int(k), len(s.J) - 2); mid = np.array([.5 * s.fp[0].shape[1], .5 * s.fp[0].shape[0]]) / ZF; core = np.array([852.0, 640.0]); D = lambda p: T(*((np.asarray(p) - core) * z)); lx, ly = D(s.root); b = s.sw[i]; q = (mid - s.root) * z; cb, sb = math.cos(ph + b), math.sin(ph + b); stamp(f, s.lure, lx + q[0] * cb - q[1] * sb, ly + q[0] * sb + q[1] * cb, z / ZF, 1.0, ph + b); mx, my = D(mid); pose = s.fp[a_] * np.float32(1 - (k - a_)) + s.fp[a_ + 1] * np.float32(k - a_) if k - a_ > .02 else s.fp[a_]; stamp(f, pose, mx, my, z / ZF, 1.0, ph)
        line(f, [T(-w * .42, fy), T(w * .42, fy)], 19, (40, 20, 8)); line(f, [T(-w * .42, fy), T(w * .42, fy)], 13, bar); line(f, [T(-w * .41, fy - 3), T(w * .41, fy - 3)], 3, (255, 214, 140), .9)
        s.wheel(f, rx, yR, R, an, n); s.wheel(f, fx, yF, R, an + .5, n)
        for k in range(len(CARS)):
            if -700 < X(s.X0[k]) < W + 20: a_, P = s.cars[k]; hh = s.hs[i, s.off0[k]:s.off0[k + 1]].astype(float); hh = np.convolve(np.pad(hh, 1, mode="edge"), (.25, .5, .25), "valid"); crushed(f, a_, float(s.X0[k]), float(S), float(GY) + 1, hh, P, float(CARS[k][1]))
        g *= 1 - (s.ga[:, j:j + W] * (1 - u) + s.ga[:, j + 1:j + 1 + W] * u)[..., None]; g += s.gc[:, j:j + W] * (1 - u) + s.gc[:, j + 1:j + 1 + W] * u; s.bits(f, X, t); a_, b_ = X(s.xc), X(s.xc + GAP)
        if a_ < W and b_ > 0: y = GY + 92; line(f, [(a_ + 16, y), (b_ - 16, y)], 4, YELLOW); [line(f, [(q + e * 18, y - 12), (q, y), (q + e * 18, y + 12)], 4, YELLOW) for q, e in ((a_ + 12, 1), (b_ - 12, -1))]; box(f, (a_ + b_) / 2, y, 66, 30, 8, (0, 0, 0)); say(f, "25 FT", (a_ + b_) / 2, y, 50, YELLOW)
        for a_, b_ in s.ev:                                                       # колёса подросли
            u = t - b_
            if 0 <= u < .5: [rings(f, x_, y_, u, R * 1.28, YELLOW, .5, 7) for x_, y_ in ((rx, yR), (fx, yF))]
        lx, ly = D(s.root + 0); tip = np.array([1540.0, 262.0]) - s.root; p = (lx + (tip[0] * cb - tip[1] * sb) * z, ly + (tip[0] * sb + tip[1] * cb) * z); shine(f, p[0], p[1], 300 * z + 40, np.array([255, 196, 84.0]), .34)

    def pipes(s, f, T, z, t):
        """Две выхлопные трубы за спиной; когда колёса растут — выстрел пламени."""
        for k, a in enumerate((-250, -330)):
            p = [T(a * z + 60 * z, 260 * z), T(a * z, 120 * z), T((a - 70) * z, -430 * z - 26 * k * z)]; line(f, p, 78 * z, (34, 36, 44)); line(f, p, 58 * z, (176, 182, 196)); line(f, [(x - 10 * z, y) for x, y in p], 14 * z, (246, 248, 252), .9); e = p[2]
            for _, b in s.ev:
                u = t - b
                if 0 <= u < .42: q = (1 - u / .42) ** .7; l = 330 * z * (.55 + .45 * math.sin(u * 60 + k)) * q; d = np.array(p[2]) - np.array(p[1]); d = d / np.hypot(*d); n = np.array([-d[1], d[0]]); [shape(f, [np.array(e) + n * r * 34 * z, np.array(e) + d * l * m * .55 + n * r * 52 * z, np.array(e) + d * l * m, np.array(e) + d * l * m * .55 - n * r * 52 * z, np.array(e) - n * r * 34 * z], c, None, q) for r, m, c in ((1, 1, (255, 96, 20)), (.7, .72, (255, 176, 40)), (.42, .46, (255, 246, 200)))]; shine(f, e[0] + d[0] * l * .4, e[1] + d[1] * l * .4, 150 * z + 70, np.array([255, 130, 40.0]), .5 * q)

    def cactus(s, f, x, z):
        if x < -90 or x > W + 90: return
        c, d = (28, 92, 62), (62, 146, 88); L_ = [[(0, 0), (0, -190)], [(0, -70), (-46, -78), (-50, -128)], [(0, -96), (44, -104), (48, -150)]]
        for P, w in zip(L_, (34, 24, 22)): P = [(x + a * z, GY + b * z) for a, b in P]; line(f, P, (w + 6) * z, (8, 34, 24)); line(f, P, w * z, c); line(f, [(a - w * z * .22, b) for a, b in P], 4 * z, d, .9)

    def bits(s, f, X, t):
        """Стёкла, хлопья краски и колпаки, вылетающие из-под колёс; пыль."""
        for k, (a, b) in enumerate(s.ev):
            l = CARS[k][1]; rg = np.random.default_rng(100 + k)
            for j in range(26 + int(l / 14)):
                fr = rg.uniform(0, 1); t0 = a + (b - a) * fr; u = t - t0; vx, vy, r, hue, sp = rg.uniform(-260, 420), rg.uniform(260, 860), rg.uniform(3.0, 8.5), rg.uniform(), rg.uniform(-14, 14)
                if not 0 < u < 1.5: continue
                x0 = s.X0[k] + l * fr; y0 = GY - .55 * CARS[k][2]; y = y0 - vy * u + 850 * u * u; col = (190, 226, 246) if hue < .45 else [(226, 46, 52), (66, 132, 232), (250, 198, 34), (132, 224, 48), (244, 246, 250), (38, 178, 172), (142, 82, 38), (250, 128, 40), (226, 40, 48), (244, 96, 156), (210, 212, 224), (196, 84, 34), (222, 34, 34), (254, 188, 20)][k]
                if y > GY - 3: continue
                chip(f, np.array([X(x0 + vx * u)]), np.array([y]), np.array([sp * u + hue * 6]), np.array([r * 1.6]), np.array([col], float), np.array([min(1.0, (1.5 - u) * 3)]))
            for j in range(2):                                                     # колпак катится прочь
                t0 = a + .10 + j * (b - a) * .7; u = t - t0; vx, vy = (-150 - 60 * j, 640 + 90 * j) if j else (330, 760)
                if 0 < u < 2.4:
                    x0, y0, g_ = s.X0[k] + l * (.16 if j == 0 else .82), GY - 24, 1700.0; y, vv, w_ = y0, vy, u; T_ = 2 * vv / g_
                    while w_ > T_ and vv > 60: w_ -= T_; vv *= .52; T_ = 2 * vv / g_
                    y = y0 - max(0.0, vv * w_ - g_ * w_ * w_ / 2) + 12; x_ = X(x0 + vx * u); q = min(1.0, (2.4 - u) * 3); dot(f, x_, y, 12, (30, 32, 40), q); dot(f, x_, y, 10.5, (206, 212, 224), q); dot(f, x_, y, 7, (128, 134, 150), q); dot(f, x_ + 4 * math.cos(9 * u), y + 4 * math.sin(9 * u), 2.6, (240, 244, 252), q)
        for k in range(int((t - .7) / .045), int(t / .045) + 1):
            u = t - k * .045; i = int(k * .045 * FPS)
            if k < 0 or not 0 <= u < .7: continue
            rg = np.random.default_rng(k + 7000); o = s.o[min(i, len(s.o) - 1)]; q = o[0] - o[8] / 2 - .35 * o[2]
            if s.xc - 10 < q < s.xc + GAP + 10: continue
            r = (10 + .13 * o[2]) * (.5 + 1.5 * u) * rg.uniform(.7, 1.3); dot(f, X(q) - rg.uniform(0, 60) * u, GY - r * .5 - 60 * u * rg.uniform(.3, 1), r, (176, 132, 106), .17 * (1 - u / .7))


PAIRS = [(0, 1.0), (0, 13.4)]
if __name__ == "__main__":
    if sys.argv[1:2] == ["cars"]:
        A = [car(*c)[0] for c in CARS]; rows = [A[:5], A[5:9], A[9:12], A[12:]]; hh = max(a.shape[0] for a in A) + 24; f = np.zeros((hh * 4, 2300, 3), np.float32)
        for i, r in enumerate(rows):
            x = 20
            for a in r: y = hh * (i + 1) - a.shape[0] - 6; v = f[y:y + a.shape[0], x:x + a.shape[1]]; v[:] = v * (1 - a[:v.shape[0], :v.shape[1], 3:]) + a[:v.shape[0], :v.shape[1], :3] * 255; x += a.shape[1] + 24
        cv2.imwrite("/tmp/claude-0/s/436718148641/scratchpad/cars.jpg", np.clip(f, 0, 255).astype(np.uint8)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 85])
    else: main(SPEC, sim, Scene, PAIRS, __file__)
