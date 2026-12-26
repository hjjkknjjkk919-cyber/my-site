"""Малыш дракона в той же манере, что dragon_hd: круглый лоб, короткая морда, большой глаз, пушистая грива, рожки-пеньки. Когтей нет.
Baby(x, y, z, …).paint(слой RGBA, крупность, x0, y0) — голова; neck(…) — шея; hand(…) — лапка на краю скорлупы."""
import math
from functools import lru_cache
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
import dragon_hd as HD
from dragon_hd import A0, B0, NH, NW, PAL, S, c_, area, curve, dome, eye, gut, horn_, leaf, loop, off, ramp, scaly, stampg, tube

UP = [(-38, 14), (-47, -6), (-44, -29), (-29, -46), (-6, -53), (16, -49.5), (32, -38), (41, -24), (51, -17), (62, -17.5), (71, -13), (74, -4), (70, 4), (60, 7), (46, 6), (30, 8.5), (12, 11.5), (-8, 14.5), (-24, 17)]
LOW = [(-34, 9), (-10, 13.5), (12, 13), (32, 11), (50, 9.5), (62, 9.5), (67.5, 14), (63, 22), (48, 28), (24, 33), (-2, 36), (-26, 32), (-40, 21)]
EYE = (13.0, -17.0)


@lru_cache(4)
def head(pal):
    """Верх и нижняя челюсть малыша: цвет, прозрачность, наклон, блеск (как HD.head, но круглее и мягче)."""
    P = PAL[pal]; a, b = np.meshgrid(A0 + (np.arange(NW) + .5) / S, B0 + (np.arange(NH) + .5) / S); g1 = lambda v, s: gaussian_filter(v, s * S)
    def lay(G, m, C, Ht, gl, inkw=2.1):
        o = np.clip((inkw - distance_transform_edt(~m) / S) * S + .5, 0, 1); f = gaussian_filter(m.astype(np.float32), .8); gy, gx = np.gradient(g1(Ht, .16), 1 / S); q = np.sqrt(1 + gx ** 2 + gy ** 2); V = np.zeros((NH, NW, 7), np.float32); V[..., :3] = P["ink"] * (1 - f[..., None]) + np.clip(C, 0, 1.2) * f[..., None]; V[..., 3] = 1; V[..., 4] = -gx / q * f; V[..., 5] = -gy / q * f; V[..., 6] = gl * f; al = o[..., None]; G *= 1 - al; G += V * al
    def tooth(G, x, y, w, h, up):
        s = 1 if up else -1; q = np.vstack([curve([(x - w, y), (x - w * .7, y + s * h * .55), (x, y + s * h)], 14), curve([(x, y + s * h), (x + w * .7, y + s * h * .55), (x + w, y)], 14)]); m = area(q); lay(G, m, np.broadcast_to(c_(255, 252, 240), (NH, NW, 3)), dome(m, w * .8, w * .8), .5, 1.1)
    e, wj, sh, idn = scaly(a + .12 * b, b - .14 * a, 12.5, 11.0)
    def hide(top, low, fade):
        u = np.clip((b - top) / (low - top), 0, 1)[..., None]; C = P["back"] * np.clip(1 - u * 2.4, 0, 1) + P["skin"] * (1 - np.clip(1 - u * 2.4, 0, 1)); C = C * 1.05; k = fade[..., None]; rim = np.exp(-(e / .10) ** 2)[..., None]; C = C * (1 + (.22 * idn[..., None] - .11) * k) * (1 - .30 * sh[..., None] * k); return C * (1 - rim * k * .50) + P["gold"] * rim * k * .50, (np.exp(-(e / .16) ** 2) * -.45 + .4 * np.sqrt(np.maximum(0, 1 - wj * wj)) * .9) * fade
    low = np.zeros((NH, NW, 7), np.float32); m = area(loop(LOW)); lip = curve(LOW[1:6], 90); dl = off(lip); tooth(low, 53, 11, 2.6, 6.5, False); C, H1 = hide(6, 40, np.clip((30 - a) / 20, 0, 1) * np.clip((dl - 5) / 4, 0, 1)); bel = np.clip((b - 22.5 + .10 * a) / 5, 0, 1)[..., None]; C = C * (1 - bel) + P["belly"] * bel; g = np.clip((4.6 - dl) / 1.2, 0, 1); C = C * (1 - g[..., None]) + P["gold"] * g[..., None]; lay(low, m, C, dome(m, 13, 11) + H1 * (1 - bel[..., 0]) + 2.2 * np.exp(-((dl - 2.2) / 2.0) ** 2), .34 + .4 * g)
    up = np.zeros((NH, NW, 7), np.float32); m = area(loop(UP)); lip = curve(UP[12:], 110); dl = off(lip); tooth(up, 60, 5.2, 3.4, 9.0, True); tooth(up, 34, 7.0, 2.6, 5.5, True); fade = np.clip((34 - a) / 18, 0, 1) * np.clip((dl - 5.5) / 4, 0, 1) * np.clip((np.hypot(a - EYE[0], b - EYE[1]) - 25) / 6, 0, 1); C, H1 = hide(-54, 20, fade); nose = np.hypot((a - 62) * .9, (b + 7) * 1.1); u, v = a - 65.5, b + 7.5; nos = np.hypot((u * .8 + v * .6) * .7, (-u * .6 + v * .8) * 1.3)
    Ht = dome(m, 19, 17) + H1 + 3.4 * np.sqrt(np.maximum(0, 1 - (nose / 12) ** 2)) + 5.5 * np.exp(-((a - 2) / 15) ** 2 - ((b - 5) / 9) ** 2) - 3.4 * np.exp(-(nos / 3.0) ** 2) + 1.4 * np.exp(-((nos - 4.6) / 1.5) ** 2) + 2.4 * np.exp(-((dl - 2.4) / 2.2) ** 2); g = np.clip((4.8 - dl) / 1.2, 0, 1) * np.clip((a + 18) / 10, 0, 1); C = C * (1 - g[..., None]) + P["gold"] * g[..., None]; q = np.exp(-(nos / 2.5) ** 2)[..., None]; C = C * (1 - q) + P["ink"] * q
    q = (.62 * np.exp(-((a + 1) / 10.5) ** 2 - ((b - 5.5) / 5.5) ** 2))[..., None]; C = C * (1 - q) + c_(255, 150, 140) * q; q = np.exp(-(np.maximum(0, np.hypot(a - EYE[0], b - EYE[1]) - 22) / 3.0) ** 2)[..., None] * .5; C = C * (1 - q) + P["deep"] * q; lay(up, m, C, Ht, .32 + .35 * g); return up, low


class Baby:
    """x, y — середина черепа; z — размер (1 = 1 точка на единицу); ang — наклон морды (радианы, + вниз); left — смотрит влево; j — рот; lid — веко 0…1; look — куда глядит (вперёд, вниз)."""
    def __init__(s, x, y, z=1.5, ang=0.0, left=False, j=0.0, lid=.0, pup=.55, look=(0, 0), t=0.0, pal="ruby", big=0.0):
        s.z, s.j, s.lid, s.pup, s.look, s.t, s.pal, s.big = z, j, lid, pup, look, t, pal, big; s.m = -1.0 if left else 1.0; s.f = np.array([s.m * math.cos(ang), math.sin(ang)]); s.dn = np.array([-s.f[1], s.f[0]]) * s.m; s.o = np.array([x, y], float) - (s.f * -2 + s.dn * -12) * z
    def at(s, a, b): return s.o + (s.f * a + s.dn * b) * s.z
    def jaw(s, a, b): t = -.42 * s.j; x, y = a + 22, b - 12; return s.at(-22 + x * math.cos(t) + y * math.sin(t), 12 - x * math.sin(t) + y * math.cos(t))

    def paint(s, b, k, x0, y0):
        P = PAL[s.pal]; ink, m, hr = P["ink"], P["mane"], P["horn"]; rim = P["rim"] * .75; z, t = s.z, s.t; G, Lw = head(s.pal); at = lambda q: np.array([s.at(a, c) for a, c in q]); jw = lambda q: np.array([s.jaw(a, c) for a, c in q]); o = (s.o - (x0, y0)) * k
        def rope(q, R, C, w=2.6, gloss=.25, hair=0.0, flat=0.0): q = (np.asarray(q, float) - (x0, y0)) * k; tube(b, q[:, 0], q[:, 1], np.asarray(R, float) * k, np.asarray(C, np.float32), ink, w * k, gloss, hair, rim, flat)
        def lock(p, d, ln, r, C, ph, bend=.5, n=18):
            """Пушистая прядь: от точки p в сторону d (вперёд, вниз), завивается."""
            u = np.linspace(0, 1, n); d = np.array(d, float) / np.hypot(*d); e = np.array([-d[1], d[0]]); q = np.array(p) + d * ln * u[:, None] + e * (bend * ln * .45 * u ** 2 + ln * .07 * u * np.sin(t * 6.0 - 3 * u + ph))[:, None]; rope(at(q), leaf(n, r * z), ramp(n, *C), 2.2, .28, .16)
        dk = [c * .55 for c in m]; wag = math.sin(t * 6.3)
        for i, (p, d, ln, r) in enumerate((((-34, 16), (-1, .55), 34, 8), ((-41, 0), (-1, .15), 40, 9), ((-42, -16), (-1, -.20), 42, 9.5), ((-36, -31), (-1, -.62), 40, 9), ((-22, -44), (-.75, -1), 36, 8.5))): lock(p, d, ln, r, dk, i * 1.3, bend=-.5)
        for q, r in ((((6, -48), (4, -60), (-3, -70)), 5.4),): rope(at(curve(q, 14)), horn_(14, r * z, 1.0), ramp(14, *(c * .6 for c in hr)), 2.2, .4)                 # дальний рожок
        q = np.vstack([at([(-20, 12), (10, 9), (40, 5), (62, 3)]), jw([(64, 11), (40, 12), (10, 14), (-20, 12)])]); th = s.at(-12, 12); q = (q - (x0, y0)) * k; gut(b, q[:, 0], q[:, 1], (th[0] - x0) * k, (th[1] - y0) * k, 62 * z * k, 0.0)
        if s.j > .2: rope(jw(curve([(-6, 14), (18, 11 - 4 * s.j), (40, 10 - 7 * s.j), (54, 10 - 5 * s.j)], 16)), np.interp(np.linspace(0, 1, 16), [0, .7, 1], [6 * z, 5.4 * z, 2.2 * z]), ramp(16, P["tong"] * .6, P["tong"]), 2.0, .6, .1)
        stampg(b, Lw, S, A0, B0, o[0], o[1], float(s.f[0]), float(s.f[1]), z * k, -22.0, 12.0, -.42 * s.j, rim, .40, s.m)
        for i, (p, d, ln, r) in enumerate((((-32, 20), (-1, .7), 24, 6.5), ((-40, 6), (-1, .3), 30, 7.5), ((-42, -9), (-1, -.05), 32, 8), ((-39, -24), (-1, -.45), 32, 8), ((-29, -39), (-1, -.95), 30, 7.5))): lock(p, d, ln, r, m, i * 1.1 + .6, bend=-.55)
        stampg(b, G, S, A0, B0, o[0], o[1], float(s.f[0]), float(s.f[1]), z * k, 0.0, 0.0, 0.0, rim, .40, s.m)
        n = 18; ear = curve([(-20, -20), (-38, -34 + 2 * wag), (-58, -42 + 4 * wag), (-76, -40 + 7 * wag)], n); rope(at(ear), leaf(n, 13 * z, .42), ramp(n, P["skin"], P["back"], P["gold"]), 2.4, .3, 0, .3); rope(at(ear[2:-3] + (0, 1.6)), leaf(n - 5, 7.2 * z, .42), ramp(n - 5, m[0], m[1]), 1.0, .2, .2, .5)                 # большое ухо
        rope(at(curve([(-6, -47), (-11, -60), (-21, -70)], 14)), horn_(14, 6.6 * z, 1.2), ramp(14, *hr), 2.2, .45)                                              # ближний рожок
        for i, (p, d, ln, r) in enumerate((((10, -47), (-.35, -1), 20, 6), ((2, -49), (-.8, -1), 24, 6.5), ((18, -44), (.25, -1), 16, 5))): lock(p, d, ln, r, m, i * .9, bend=-.7, n=14)                          # чубчик
        e = s.at(*EYE); R = (20.5 + 1.8 * s.big) * z; eye(b, (e[0] - x0) * k, (e[1] - y0) * k, R * k, float(s.f[0]), float(s.f[1]), float(s.look[0]), float(s.look[1]), float(s.pup), float(max(0.0, s.lid)), 3.0 * k, ink, P["skin"], P["gold"], s.m)
        if s.lid > .9: c = curve([(EYE[0] - 19, EYE[1] + 3), (EYE[0] - 9, EYE[1] + 11.5), (EYE[0] + 5, EYE[1] + 12.5), (EYE[0] + 18, EYE[1] + 5)], 16); rope(at(c), leaf(16, 1.7 * z, .5), ramp(16, ink, ink), 1.0, 0, 0)                       # спит: дуга сомкнутых век
        lift = 4 * s.big; rope(at(curve([(33, -36 - lift), (22, -43 - lift), (8, -44.5 - lift), (-6, -40 - lift)], 14)), leaf(14, 3.6 * z, .45), ramp(14, P["gdark"], P["gold"], P["belly"]), 1.8, .5, .1)                          # бровка


def neck(b, k, x0, y0, q, r0, r1, pal="ruby", n=20):
    """Шея: гладкая трубка с золотым животом спереди."""
    P = PAL[pal]; c = curve(q, n); R = np.linspace(r0, r1, n); d = np.gradient(c, axis=0); e = np.c_[d[:, 1], -d[:, 0]] / np.hypot(*d.T)[:, None]
    for p, r, C, w, g in ((c, R, ramp(n, P["skin"], P["deep"] * 1.4), 3.0, .3), (c + e * R[:, None] * .42, R * .52, ramp(n, P["belly"], P["bdark"]), 1.4, .25)): p = (p - (x0, y0)) * k; tube(b, p[:, 0], p[:, 1], r * k, C, P["ink"] if w > 2 else P["gdark"], w * k, g, 0.0, P["rim"] * .75, 0.0)


def arm(b, k, x0, y0, sh, w, z=1.0, left=False, pal="ruby"):
    """Лапка: плечо из-под подбородка, локоть кверху, ладонь лежит, три круглых пальца веером вперёд, без когтей."""
    P = PAL[pal]; m = -1 if left else 1; sh, w = np.array(sh, float), np.array(w, float); el = (sh + w) / 2 + (m * 10 * z, -20 * z)
    def rope(q, R, C, t=2.4): q = (np.asarray(q, float) - (x0, y0)) * k; tube(b, q[:, 0], q[:, 1], np.asarray(R, float) * z * k, np.asarray(C, np.float32), P["ink"], t * k, .45, 0.0, P["rim"] * .75, 0.0)
    rope(curve([sh, el, w], 14), np.interp(np.linspace(0, 1, 14), [0, .5, 1], [17, 14, 12.5]), ramp(14, P["deep"] * 1.5, P["skin"], P["skin"]))
    for a in (62.0, 12.0, 37.0): d = np.array([m * math.cos(math.radians(a)), math.sin(math.radians(a))]) * z; rope(curve([w + d * 3, w + d * 14, w + d * 25 + (0, 2)], 8), np.linspace(7.4, 6.2, 8), ramp(8, P["skin"], P["back"]))
