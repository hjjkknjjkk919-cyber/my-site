"""Страшная акула для s2d03 v4 (26.12.2026): оси, длина и толщина челюстей как в shark_art, поэтому физика прежняя, а рисунок новый.
draw(im, K, o, ang, look, full, z, skin) — вызывается как shark_art.draw. skin — кожа левой и правой челюсти: "dark" (чёрная акула из глубины) или "bone" (голый череп).
throat(...) — красная глотка: рисуется ПОД шарами."""
import math
import numpy as np
from PIL import ImageDraw
import shark_art as SA

L, HR, US, TK = SA.L, SA.HR, SA.T_ * SA.L, SA.THICK; TH = lambda u: float(np.interp(u, US, TK)); INK = (7, 8, 14)
BACK, FLANK, JOWL, RIM = (32, 44, 68), (60, 80, 113), (110, 133, 165), (160, 208, 242); GUM, GUM2, GUM3 = (184, 16, 46), (240, 60, 88), (104, 8, 30); EZ = 1.17
IV, IVS, MID, MIDS, FAR, FARS = (252, 252, 248), (180, 190, 214), (168, 182, 208), (118, 132, 162), (96, 108, 136), (68, 78, 104); B, S, C = (242, 234, 212), (194, 180, 148), (70, 54, 52)
mix = lambda a, b, t: tuple(int(p + (q - p) * t) for p, q in zip(a, b))


def sm(p, n=9, closed=False):
    """Плавная кривая через точки."""
    p = np.asarray(p, float); q = np.vstack([p[-1], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]; o += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.linspace(0, 1, n, endpoint=False)]
    return o if closed else o + [p[-1]]


class Rec:
    """Запись рисунка в местных координатах челюсти (u — к носу, v — внутрь пасти): на каждом кадре его остаётся только повернуть."""
    def __init__(s): s.o = []
    def poly(s, q, c): s.o.append((0, np.asarray(q, float), c, 0))
    def line(s, q, c, w): s.o.append((1, np.asarray(q, float), c, w))
    def dot(s, u, v, r, c): s.o.append((2, np.array([[u, v]], float), c, r))
    def shape(s, q, c, w=6.5, out=INK): s.o.append((3, np.asarray(q, float), out, w)); s.poly(q, c)
    def fang(s, u, h, w, lean, c, sh, out=5):
        a = sm([(u - w, -8), (u - w * .62 + lean * .22, h * .45), (u + lean, h)], 7); b = sm([(u + lean, h), (u + w * .40 + lean * .45, h * .45), (u + w, -8)], 7); s.shape(a + b[1:], c, out); s.poly(b + [(u + w * .18, -8)], sh)


def row(j, side, u0, u1, step, w, hs, lean, c, sh, out, collar=None):
    """Ряд клыков: у правой челюсти сдвиг на полшага, чтобы сомкнутая пасть закрывалась «молнией»; collar — десна у корня каждого зуба."""
    u, i = u0 + (0 if side < 0 else step / 2), 0 if side < 0 else 2
    while u < u1:
        k = 1 - .42 * max(0, u / L - .62) / .38; j.fang(u, hs[i % len(hs)] * k, w * (.90 + .20 * (hs[i % len(hs)] / max(hs))) * (.75 + .25 * k), lean, c, sh, out)
        if collar: q = w * 1.18; g = sm([(u - q, -10), (u - q * .72, 5), (u - q * .1, 11), (u + q * .66, 5), (u + q, -10)], 6); j.poly(g, collar[0]); j.line(g[3:-3], collar[1], 2.6)
        u += step; i += 1


def dark(side):
    R = {k: Rec() for k in ("fin", "back", "body", "front")}; ou = [(u, -TH(u)) for u in US if u < L - 10]; tip = [(L - 2, -20), (L + 14, -7)]
    f = [(204, -56), (178, -94), (150, -116), (147, -103), (112, -131), (58, -145), (82, -122), (68, -113), (93, -100), (80, -88), (106, -60)]; j = R["fin"]; j.shape(f, BACK, 6); j.poly([(196, -58), (172, -90), (152, -104), (150, -92), (120, -114), (112, -92), (122, -64)], FLANK); j.line(f[:6], RIM, 4.2)
    j = R["back"]; row(j, side, 62, L - 20, 36, 9, (24, 31, 27), -4, FAR, FARS, 3.5); row(j, side, 82, L - 14, 40, 12, (44, 58, 50), -8, MID, MIDS, 4.5)
    j = R["body"]; body = [(0, 4), (L - 4, 4)] + tip[::-1] + ou[::-1]; j.shape(body, FLANK, 6.5); j.poly([(u, v * .60) for u, v in ou] + tip + ou[::-1], BACK); j.poly([(0, 4), (L - 6, 4)] + [(u, v * .27) for u, v in ou][::-1], JOWL)
    q = ou + tip; [j.line(q[a:a + 3], mix((78, 108, 144), RIM, (a / len(q)) ** .8), 5.2) for a in range(0, len(q) - 2, 2)]                    # холодный кант: в темноте видно только край
    for u in (108, 127, 146, 165): c = sm([(u, -17), (u - 9, -36), (u - 7, -TH(u) + 15)]); j.line(c, INK, 8.5); j.line(c[2:-2], (190, 24, 48), 3.4)          # жабры светятся изнутри
    if side < 0:
        for k in range(3): c = sm([(316 + k * 27, -60 + k * 6), (338 + k * 27, -37 + k * 3), (350 + k * 27, -16)]); j.line(c, INK, 9); j.line(c, (226, 128, 134), 4)          # старые шрамы
    else:
        c = sm([(300, -66), (330, -47), (372, -40), (424, -20)]); j.line(c, INK, 9); j.line(c, (226, 128, 134), 4); [j.line([c[a] + (-5, -9), c[a] + (5, 9)], INK, 5) for a in (5, 11, 17, 23)]
    rg = np.random.default_rng(5 + side); [j.dot(rg.uniform(404, 462), -rg.uniform(8, 26), 2.3, JOWL) for _ in range(9)]; j.poly([(26, 7), (L - 8, 7), (L + 2, 0), (L - 8, -9), (26, -9)], GUM); j.line([(40, -4), (L - 24, -4)], GUM3, 4)
    row(R["front"], side, 92, L - 8, 44, 16.5, (78, 104, 70, 112, 88), -17, IV, IVS, 5, (GUM, GUM2)); return R


def bone(side):
    R = {k: Rec() for k in ("fin", "back", "body", "front")}; j = R["fin"]
    web = [(206, -58), (178, -96), (150, -117), (143, -106), (112, -131), (60, -145), (84, -123), (72, -112), (98, -98), (86, -84), (112, -58)]; j.shape(web, (58, 52, 62), 6)          # плавник с рваной перепонкой: лучи внутри него, на пальцы не похоже
    for k, p in enumerate((((186, -58), (164, -88), (148, -110)), ((172, -56), (142, -96), (108, -124)), ((156, -54), (118, -92), (70, -138)), ((140, -52), (110, -78), (82, -109)))): j.line(sm(p), mix(S, B, k / 3), 6.5)
    for u in (62, 88, 114, 140): c = sm([(u, -14), (u - 16, -44), (u - 14, -80), (u + 4, -98)]); j.line(c, INK, 20); j.line(c, B, 11); j.line([(p[0] + 2.4, p[1]) for p in c[3:-3]], S, 3)
    j = R["back"]; row(j, side, 62, L - 20, 36, 9, (24, 31, 27), -4, (150, 134, 104), (112, 98, 76), 3.5); row(j, side, 82, L - 14, 40, 12, (44, 58, 50), -8, S, (150, 134, 104), 4.5)
    j = R["body"]; sk = sm([(150, -18), (170, -60), (206, -92), (250, -98), (300, -82), (346, -70), (402, -56), (450, -36), (L + 14, -9), (L - 6, 5), (380, 7), (260, 7), (170, 5)], 9, True); j.shape(sk, B, 7); j.poly(sm([(190, -10), (300, -12), (400, -10), (L, -8), (440, -26), (340, -38), (250, -20)], 8, True), S)
    j.shape([(0, 5), (200, 5), (200, -20), (120, -26), (0, -24)], B, 7); j.poly([(6, -10), (200, -8), (200, -20), (120, -26), (6, -24)], S)
    j.poly(sm([(194, -40), (206, -78), (240, -89), (278, -72), (286, -40), (262, -16), (220, -16)], 9, True), INK); j.poly(sm([(326, -48), (352, -58), (374, -44), (350, -30)], 8, True), INK); j.poly(sm([(410, -36), (430, -41), (438, -30), (420, -24)], 8, True), INK)
    for c in ([(300, -82), (309, -64), (301, -52)], [(392, -58), (385, -44), (396, -32)], [(180, -60), (192, -46), (184, -30)], [(446, -36), (453, -22)], [(316, -30), (330, -20), (352, -22)]): j.line(c, C, 3.6)
    row(R["front"], side, 92, L - 8, 44, 16.5, (78, 104, 70, 112, 88), -17, (255, 253, 244), (204, 192, 162), 5, (B, C)); return R


ART = {(s, k): f(s) for s in (-1, 1) for k, f in (("dark", dark), ("bone", bone))}


def _run(d, ops, s, ang, o, K, z, gap):
    q = np.vstack([p for _, p, _, _ in ops]) * z - (0, gap * z); a = math.radians(ang); sa, ca = math.sin(a), math.cos(a); xy = np.stack([(o[0] + s * (q[:, 0] * sa - q[:, 1] * ca)) * K, (o[1] - q[:, 0] * ca - q[:, 1] * sa) * K], 1); i = 0
    for kind, p, c, w in ops:
        e = [tuple(v) for v in xy[i:i + len(p)]]; i += len(p)
        if kind == 0: d.polygon(e, fill=c)
        elif kind == 3: d.line(e + e[:2], fill=c, width=max(1, round(2 * w * K * z)), joint="curve")
        elif kind == 1: r = w * K * z / 2; d.line(e, fill=c, width=max(1, round(2 * r)), joint="curve"); [d.ellipse((x - r, y - r, x + r, y + r), fill=c) for x, y in (e[0], e[-1])]
        else: r = w * K * z; x, y = e[0]; d.ellipse((x - r, y - r, x + r, y + r), fill=c)


def eye(d, x, y, s, r, look, full, skin):
    """Глаз следит за добычей. Тёмная кожа: огненная радужка, щель-зрачок, злое веко; череп: уголёк в пустой глазнице."""
    dd = lambda cx, cy, q, c, qy=None: d.ellipse((x + (cx - q) * r, y + (cy - (qy or q)) * r, x + (cx + q) * r, y + (cy + (qy or q)) * r), fill=c); gx, gy = look[0] * 8, look[1] * 8
    if skin == "bone":
        k = .72 if full else 1
        for q, c in ((25, (110, 8, 10)), (19, (206, 26, 14)), (14, (255, 82, 30)), (7.5, (255, 200, 100))): dd(gx * 1.3, gy * 1.3, q * k, c)
        return
    dd(0, 0, 46, INK); dd(0, 0, 40, (20, 6, 10))
    for q, c in ((32, (170, 16, 12)), (29, (236, 48, 14)), (23, (255, 112, 24)), (15, (255, 190, 60))): dd(gx * .7, gy * .7, q, c)
    dd(gx, gy, 3.6 if full else 6.5, INK, 25); dd(gx - 11, gy - 9, 4.6, (255, 244, 220))
    for (a, b), up, c, w in ((((-38, -20) if full else (-25, 5)), 1, BACK, 7), ((31, 27), 0, FLANK, 5)):      # верхнее веко ниже к середине — злой взгляд; нижнее прижато
        P0, P1 = (s * math.sqrt(46 ** 2 - a * a), a), (-s * math.sqrt(46 ** 2 - b * b), b); t0, t1 = math.atan2(P0[1], P0[0]), math.atan2(P1[1], P1[0]); g = (t1 - t0) % (2 * math.pi); m = (t0 + g / 2) % (2 * math.pi); g = g if (math.sin(m) < 0) == bool(up) else g - 2 * math.pi
        arc = [(x + 46 * r * math.cos(t0 + g * k / 24), y + 46 * r * math.sin(t0 + g * k / 24)) for k in range(25)]; d.polygon(arc, fill=c); e = [(x + p[0] * r, y + p[1] * r) for p in (P0, P1)]; d.line(e, fill=INK, width=round(w * r))
        if up: d.line([(p[0], p[1] - 7 * r) for p in e], fill=RIM, width=max(1, round(3.4 * r)))


def draw(im, K, o, ang=SA.OPEN, look=(0, 1), full=0, z=1.0, skin=("dark", "dark")):
    d = ImageDraw.Draw(im); gap = 15.0 * (1 - min(1, ang / 25)); sides = ((-1, skin[0]), (1, skin[1]))
    for k in ("fin", "back", "body", "front"):
        for s, q in sides: _run(d, ART[s, q][k].o, s, ang, o, K, z, gap)
    x, y = o[0] * K, o[1] * K; r = K * z; dd = lambda q, c: d.ellipse((x - q * r, y - q * r, x + q * r, y + q * r), fill=c)
    if skin[0] == "bone": [dd(*v) for v in ((HR + 7, INK), (HR, B), (HR - 15, S), (27, INK), (15, (150, 16, 12)), (9, (255, 74, 30)))]
    else: [dd(*v) for v in ((HR + 7, INK), (HR, RIM), (HR - 4, FLANK), (HR - 17, BACK), (24, INK), (17, (128, 10, 32)))]
    for s, q in sides: (ex, ey), = SA.place(np.array([(SA.EYE[0] + 4, SA.EYE[1] - 2 - gap)]) * z, s, ang, o); eye(d, ex * K, ey * K, s, r * EZ, look, full, q)


def throat(im, K, o, ang=SA.OPEN, z=1.0, top=(168, 8, 32), far=300, n=26, clear=False):
    """Глотка: от оси вверх красный густо переходит в чёрный. Рисовать до шаров. clear — прозрачный слой для ролика, иначе — прямо по чёрному фону."""
    d = ImageDraw.Draw(im); P = lambda s, u: [(x * K, y * K) for x, y in SA.place([(u * z, 0)], s, ang, o)][0]
    for t in np.linspace(1, .04, n): d.polygon([(o[0] * K, o[1] * K), P(-1, far * t), P(1, far * t)], fill=(*top, int(255 * (1 - t) ** 1.35)) if clear else mix((0, 0, 0), top, (1 - t) ** 1.35))
