"""s2d07 №18 «Трак-удильщик»: каждая раздавленная машина делает колёса больше. Хватит ли колеса, чтобы перекатиться через каньон? Откуда: 2D Physics _Pd3UC6_Kd4, 2:01–2:22 (монстр-трак давит фургоны, колёса растут).
Своё: кузов — наш удильщик с лампой; ряд американских машин от мини до школьного автобуса; кузова мнутся по колонкам от настоящей нагрузки; каньон 25 футов колесо в 30 футов переезжает, провалившись на глубину, которую даёт геометрия.
python3 s7_truck.py sim | sheet [сек…] | ref <кадры> | render"""
import math, sys
import cv2
import numpy as np
from numba import njit
from s7_kit import *            # noqa: F401,F403
from s7_kit import B, FPS, H, W, HERE, OUT, RED, WHITE, YELLOW, Fast, Rec, main, say, rings, burst, line, dot, shine, disc, io, cl, mixp, stamp, shape, box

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
    h = 1.0 / (60 * sub); H_ = HP.copy(); R = R0_; tgt = R0_; vr = 0.0; k = 0; x, v = 330.0, 300.0; w = max(212.0, 2.14 * R + 22); yF = yR = GY - R; vF = vR = 0.0; yb = GY - R - .55 * R - 60; vb = 0.0; ph = 0.0; om = 0.0; an = 0.0; KT = 5200.0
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
            L0 = .55 * R + 60; ks = mb * 95.0; cs = mb * 5.6; aF, aR = yb + math.sin(ph) * w / 2, yb - math.sin(ph) * w / 2; vaF, vaR = vb + om * w / 2, vb - om * w / 2; sF = ks * (L0 + mb * G / (2 * ks) - (yF - aF)) - cs * (vF - vaF); sR = ks * (L0 + mb * G / (2 * ks) - (yR - aR)) - cs * (vR - vaR)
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
        for u in cuts: bar(u + .016, u + .016 + 10 / l, v - 9, v - 6.4, trim if kind != "taxi" else dark)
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


if __name__ == "__main__":
    if sys.argv[1:2] == ["cars"]:
        A = [car(*c)[0] for c in CARS]; rows = [A[:5], A[5:9], A[9:12], A[12:]]; hh = max(a.shape[0] for a in A) + 24; f = np.zeros((hh * 4, 2300, 3), np.float32)
        for i, r in enumerate(rows):
            x = 20
            for a in r: y = hh * (i + 1) - a.shape[0] - 6; v = f[y:y + a.shape[0], x:x + a.shape[1]]; v[:] = v * (1 - a[:v.shape[0], :v.shape[1], 3:]) + a[:v.shape[0], :v.shape[1], :3] * 255; x += a.shape[1] + 24
        cv2.imwrite("/tmp/claude-0/s/436718148641/scratchpad/cars.jpg", np.clip(f, 0, 255).astype(np.uint8)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 85])
    else: sim()
