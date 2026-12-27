"""Удильщик в той же графике, что наша акула (27.12.2026: «в такой же графике как и наша акула, только по мрачнее и чтоб персонаж заслонял круг»).
Плоский рисунок: толстая тушь, 3–4 ровных тона, светлый кант, белые клыки в два тона, красные дёсны, огненный глаз. Вид строго сбоку, без объёма и бликов.
Меры: центр круга — (0, 0), радиус круга — 1, вниз — плюс. Чудовище рисуется ПОСЛЕ круга и закрывает его линию.
python3 angler_ink.py → out/s2d07/draft_kto.jpg (4 чудовища) и draft_kak.jpg (сколько круга закрывает, что на удочке)"""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
import shark_dark as SD
from s3_base import F1, HERE

OUT = HERE / "out" / "s2d07"; FT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
INK = (5, 6, 10); BACK, FLANK, JOWL, RIM = (17, 23, 37), (36, 48, 70), (62, 78, 104), (124, 168, 204)          # те же тона, что у акулы, темнее почти вдвое
GUM, GUM2, GUM3 = (146, 12, 36), (206, 44, 66), (70, 5, 20); IV, IVS = (232, 232, 224), (150, 158, 178); MID, MIDS, FAR = (120, 130, 152), (84, 94, 116), (66, 74, 94); DEEP, DEEP2 = (58, 5, 17), (26, 2, 9); GILL, SCAR = (190, 24, 48), (176, 92, 100); ORA = (255, 128, 44)


def cr(q, n=14, closed=False):
    """Гладкая линия через точки."""
    q = np.array(q, float); q = np.vstack([q[-1:], q, q[:2]]) if closed else np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.vstack(o + ([] if closed else [q[-2:-1]]))


class Pad:
    def __init__(s, w, h, cx, cy, R, K=3): s.w, s.h, s.K, s.cx, s.cy, s.R = w, h, K, cx * K, cy * K, R * K; s.im = Image.new("RGB", (w * K, h * K), (0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.z, s.o = 1.0, np.zeros(2)
    def T(s, q): return np.atleast_2d(np.array(q, float)) * s.z + s.o
    def px(s, q): q = s.T(q); return [(s.cx + a * s.R, s.cy + b * s.R) for a, b in q]
    def poly(s, q, c): s.d.polygon(s.px(q), fill=c)
    def band(s, body, q, c):
        """Полоса тона строго внутри фигуры body."""
        m = Image.new("L", s.im.size, 0); ImageDraw.Draw(m).polygon(s.px(body), fill=255); n = Image.new("L", s.im.size, 0); ImageDraw.Draw(n).polygon(s.px(q), fill=255); s.im.paste(c, (0, 0), ImageChops.multiply(m, n))
    def gum(s, q, w=.030):
        """Десна сплошной полосой по губе, как у акулы."""
        s.line(q, INK, w + .020); s.line(q, GUM, w); s.line(np.array(q)[2:-2], GUM3, .006)
    def line(s, q, c, w, ends=True):
        p = s.px(q); v = max(1, round(w * s.R * s.z)); s.d.line(p, fill=c, width=v, joint="curve")
        if ends: [s.d.ellipse((x - v / 2, y - v / 2, x + v / 2, y + v / 2), fill=c) for x, y in (p[0], p[-1])]
    def shape(s, q, c, w=.013): p = s.px(q); s.d.line(p + p[:2], fill=INK, width=max(1, round(2 * w * s.R * s.z)), joint="curve"); s.d.polygon(p, fill=c)
    def dot(s, x, y, r, c, w=0): X, Y = s.px((x, y))[0]; r *= s.R * s.z; v = w * s.R * s.z; s.d.ellipse((X - r - v, Y - r - v, X + r + v, Y + r + v), fill=INK) if w else None; s.d.ellipse((X - r, Y - r, X + r, Y + r), fill=c)
    def ring(s): r, v = s.R, 5 * s.K * s.R / s.K / 464; s.d.ellipse((s.cx - r - v, s.cy - r - v, s.cx + r + v, s.cy + r + v), fill=(255, 255, 255)); s.d.ellipse((s.cx - r, s.cy - r, s.cx + r, s.cy + r), fill=(0, 0, 0))
    def ball(s, x, y, r=.050, c=ORA): k = 1 / s.z; s.dot(x, y, r * k, tuple(int(v * .72) for v in c), .008 * k); s.dot(x, y, r * .90 * k, c); s.dot(x - r * .30 * k, y - r * .34 * k, r * .30 * k, tuple(int(v + (255 - v) * .65) for v in c))
    def fang(s, b, d, L, w, bend=0.0, near=True, gum=True, c=None):
        """Кол в два тона с тушью; у корня — блестящая десна, как у акулы."""
        b, d = np.array(b, float), np.array(d, float); d /= np.hypot(*d); e = np.array([-d[1], d[0]]); e = e if e[0] > 0 else -e; t = np.linspace(-.06, 1, 12)[:, None]; m = b + d * L * t + e * bend * L * np.clip(t, 0, 1) ** 2; h = w * np.clip(1 - t, 0, 1.06) ** .92 * (1 + .18 * t); l, r = m - e * h, m + e * h; hi, lo = c or ((IV, IVS) if near else (MID, MIDS)); s.shape(np.vstack([l, r[::-1]]), hi, .010 if near else .007); s.poly(np.vstack([r, (m + e * h * .16)[::-1]]), lo)
        if gum and near: a = np.linspace(0, math.pi, 16); g = np.stack([np.cos(a) * w * 1.36, np.sin(a) * w * .74], 1); g = b + g[:, :1] * e + g[:, 1:] * d; s.line(g, INK, .010); s.poly(g, GUM); s.line(g[4:-5] - d * .012, GUM2, .008)
    def eye(s, x, y, r, look=(.6, .2), side=1): X, Y = s.px((x, y))[0]; keep = SD.BACK, SD.FLANK, SD.RIM; SD.BACK, SD.FLANK, SD.RIM = BACK, FLANK, RIM; SD.eye(s.d, X, Y, side, r * s.R * s.z / 46, look, 0, "dark"); SD.BACK, SD.FLANK, SD.RIM = keep
    def rim(s, q, w=.012, a=(56, 82, 112), b=None):
        """Холодный кант по краю: к морде светлее."""
        q = np.array(q); b = b or RIM; n = len(q)
        for k in range(0, n - 2, 2): t = (k / n) ** .9; s.line(q[k:k + 3], tuple(int(u + (v - u) * t) for u, v in zip(a, b)), w, False)
    def cut(s, q, c, w=.012): s.line(q, INK, w * 2.5); s.line(q, c, w)
    def stitch(s, q, c=SCAR, step=5, h=.026):
        """Старый шрам со швами."""
        q = cr(q); s.cut(q, c, .011)
        for k in range(3, len(q) - 3, step): t = q[k + 1] - q[k - 1]; t /= np.hypot(*t) + 1e-9; e = np.array([-t[1], t[0]]) * h; s.line([q[k] - e, q[k] + e], INK, .013)
    def rod(s, q, kind="fire", r=.066):
        """Удочка и то, что на ней: fire — огонёк, smile — с улыбкой."""
        q = cr(q); n = len(q); w = np.linspace(.040, .018, n); s.line(q, INK, .055)
        for k in range(0, n - 1): s.line(q[k:k + 2], FLANK if (k // 5) % 2 else BACK, w[k])
        s.line(q[4:] + (-.006, -.008), (74, 100, 130), .006); x, y = q[-1]; y += r * .92
        for v, c in ((r + .013, INK), (r, (170, 60, 10)), (r * .90, (244, 120, 20)), (r * .70, (255, 186, 52)), (r * .42, (255, 240, 176))): s.dot(x, y, v, c)
        s.poly([(x - r * .52, y - r * .84), (x + r * .52, y - r * .84), (x + r * .24, y - r * 1.36), (x - r * .24, y - r * 1.36)], BACK); s.line([(x - r * .56, y - r * .80), (x + r * .56, y - r * .80)], INK, .010)
        if kind == "smile":
            for a in (-1, 1): s.dot(x + a * r * .34, y - r * .14, r * .13, (84, 26, 2))
            s.line([(x + r * .52 * math.cos(t), y + r * .08 + r * .50 * math.sin(t)) for t in np.linspace(.1, 3.04, 16)], (84, 26, 2), r * .15)
    def out(s): return s.im.resize((s.w, s.h), Image.LANCZOS)


def lip(q, us, Ls): q = np.array(q); g = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; g /= g[-1]; return [(np.array([np.interp(u, g, q[:, k]) for k in (0, 1)]), u, L) for u, L in zip(us, Ls)]
def off(q, v): return np.array(q) + np.array(v)


def fin(s, q, rays=()):
    """Рваный плавник, как у акулы: два тона и кант."""
    s.shape(q, BACK, .011); c = np.mean(q, 0); s.poly([tuple(c + (np.array(p) - c) * .72 + (.010, .012)) for p in q], FLANK); [s.line(r, INK, .010) for r in rays]; s.line(q[:max(3, len(q) - 2)], (84, 118, 150), .008)


def bone(s, lure="fire", food=True):
    """1. Костяная голова: лоб в трещинах, жилы в углу рта, нижние колья выше носа."""
    back = cr([(-2.1, 1.05), (-1.72, .52), (-1.34, .16), (-1.02, -.08), (-.76, -.25), (-.54, -.36), (-.32, -.385), (-.12, -.30), (.04, -.15), (.14, .02)]); up = cr([(.14, .02), (.10, .10), (-.06, .115), (-.24, .15), (-.40, .22), (-.54, .33)]); lo = cr([(-.54, .33), (-.43, .46), (-.24, .56), (-.02, .60), (.20, .55), (.36, .43)]); chin = cr([(.36, .43), (.44, .50), (.43, .64), (.30, .80), (.08, .92), (-.18, 1.04), (-.48, 1.22), (-.86, 1.60)])
    for q in ([(-.98, -.10), (-1.14, -.30), (-1.02, -.27), (-1.05, -.46), (-.90, -.36), (-.84, -.56), (-.74, -.38), (-.62, -.54), (-.56, -.34)], [(-1.50, .30), (-1.72, .16), (-1.58, .14), (-1.66, -.04), (-1.46, .04), (-1.40, -.14), (-1.28, .10)]): fin(s, q)
    if lure: s.rod([(-.20, -.33), (-.14, -.56), (.10, -.69), (.36, -.60), (.48, -.38)], lure)
    s.poly(np.vstack([up, lo]), DEEP); s.poly([(-.50, .33), (-.18, .22), (.02, .30), (-.02, .46), (-.24, .50), (-.42, .43)], DEEP2)
    for b, u, L in lip(up, (.14, .36, .58), (.22, .17, .14)): s.fang(b, (-.05, 1), L, .036, .05, False)
    for b, u, L in lip(lo, (.36, .58, .78), (.18, .24, .20)): s.fang(b, (.10, -1), L, .036, -.05, False)
    for k in range(8): u = k / 7; a, b = np.array([-.52 + .18 * u, .31 - .08 * u]), np.array([-.51 + .24 * u, .36 + .18 * u]); s.cut(cr([a, (a + b) / 2 + (.032, 0), b]), GILL, .009)
    if food: s.ball(.00, .33); s.ball(-.17, .36, c=(70, 200, 250))
    jaw = np.vstack([lo, chin, [(-2.2, 1.7), (-1.5, .8), (-.8, .42)]]); s.shape(jaw, FLANK); s.band(jaw, np.vstack([lo, off(lo, (-.03, .085))[::-1]]), JOWL); s.band(jaw, np.vstack([chin, off(chin, (-.09, -.13))[::-1]]), BACK); s.rim(chin[::-1], .010, (30, 42, 60), (92, 128, 160)); [s.dot(x, y, .011, BACK) for x, y in ((.24, .66), (.32, .62), (.16, .72), (.27, .72), (.06, .76))]
    head = np.vstack([back, up, [(-.70, .42), (-1.2, .9), (-2.2, 1.7)]]); s.shape(head, FLANK); s.band(head, np.vstack([back, off(back, (-.04, .19))[::-1]]), BACK); s.band(head, np.vstack([up, off(up, (-.05, -.075))[::-1]]), JOWL); s.rim(back, .013)
    for x, y in ((-.80, .16), (-.90, .22), (-1.00, .28), (-1.10, .34)): s.cut(cr([(x + .05, y - .20), (x - .03, y), (x + .02, y + .24)]), GILL, .013)
    for q in ([(-.60, -.33), (-.56, -.20), (-.62, -.10), (-.57, .02)], [(-.62, -.10), (-.70, -.04)], [(-.10, -.28), (-.13, -.18), (-.07, -.10)], [(-.13, -.18), (-.20, -.15)]): s.line(cr(q), INK, .012)
    s.stitch([(-.44, .12), (-.30, .02), (-.12, .00), (.02, -.05)]); s.eye(-.335, -.135, .115)
    s.gum(up); s.gum(lo)
    for b, u, L in lip(up, (.055, .20, .35, .50, .65, .80, .92), (.21, .38, .18, .28, .13, .18, .08)): s.fang(b, (.06 - .30 * u, 1), L, .030 + .042 * L, .06)
    for b, u, L in lip(lo, (.10, .24, .39, .54, .69, .84, .965), (.10, .18, .13, .31, .18, .45, .27)): s.fang(b, (-.12 + .34 * u, -1), L, .030 + .042 * L, -.05)


def ball(s, lure="fire", food=True):
    """2. Круглый удильщик: видно всё тело, пасть смотрит вверх, шипы на спине, плавники."""
    s.z, s.o = 1.22, np.array([-.23, .05]); back = cr([(-.86, .34), (-.82, .06), (-.64, -.14), (-.40, -.23), (-.17, -.17), (.0, -.02)]); up = cr([(.0, -.02), (-.03, .05), (-.16, .10), (-.30, .19), (-.40, .30)]); lo = cr([(-.40, .30), (-.29, .42), (-.10, .47), (.10, .40), (.24, .22)]); chin = cr([(.24, .22), (.32, .32), (.29, .53), (.12, .73), (-.13, .85), (-.42, .87), (-.68, .76), (-.83, .56), (-.86, .34)])
    fin(s, [(-.78, .42), (-1.04, .16), (-1.00, .32), (-1.18, .30), (-1.04, .44), (-1.20, .56), (-1.02, .58), (-1.08, .76), (-.90, .64), (-.76, .60)], ([(-.80, .46), (-1.02, .36)], [(-.80, .52), (-1.04, .52)], [(-.80, .57), (-1.0, .66)]))
    for k in range(7): x = -.76 + .088 * k; y = -.02 - .19 * math.sin((k + .8) / 7.4 * 2.2); s.fang((x, y + .06), (-.55, -1), .19 + .06 * (k % 2), .030, 0, True, False, (JOWL, FLANK))
    if lure: s.rod([(-.13, -.14), (-.12, -.38), (.06, -.54), (.28, -.46), (.39, -.27)], lure, .058)
    s.poly(np.vstack([up, lo]), DEEP); s.poly([(-.36, .30), (-.14, .18), (.02, .20), (.0, .34), (-.16, .38)], DEEP2)
    for b, u, L in lip(up, (.25, .55), (.14, .12)): s.fang(b, (.1, 1), L, .030, 0, False)
    for b, u, L in lip(lo, (.42, .68), (.17, .19)): s.fang(b, (0, -1), L, .030, 0, False)
    if food: s.ball(-.01, .26); s.ball(-.18, .30, c=(70, 200, 250))
    bd = np.vstack([back, up, lo, chin]); s.shape(bd, FLANK); cc = np.array([-.33, .33]); s.band(bd, np.vstack([back, (cc + (back - cc) * .72 + (.02, -.01))[::-1]]), BACK); s.band(bd, np.vstack([chin, (cc + (chin - cc) * .74 + (-.03, -.02))[::-1]]), BACK); s.band(bd, np.vstack([lo, off(lo, (-.01, .075))[::-1]]), JOWL); s.band(bd, np.vstack([up, off(up, (-.05, -.060))[::-1]]), JOWL); s.rim(back, .012); s.rim(chin[8:][::-1], .009, (34, 48, 68), (92, 126, 158))
    for x in (-.50, -.57, -.64): s.cut(cr([(x + .03, .20), (x - .03, .32), (x + .02, .46)]), GILL, .012)
    fin(s, [(-.42, .52), (-.60, .50), (-.52, .57), (-.70, .62), (-.54, .65), (-.62, .76), (-.46, .70), (-.36, .62)], ([(-.42, .56), (-.56, .60)], [(-.40, .60), (-.52, .68)])); [s.dot(x, y, r, BACK) for x, y, r in ((-.10, .62, .018), (.02, .58, .013), (.10, .62, .016), (-.20, .72, .014), (.16, .50, .012), (-.05, .74, .012))]
    s.eye(-.27, -.030, .080)
    s.gum(up, .026); s.gum(lo, .026)
    for b, u, L in lip(up, (.06, .26, .46, .66, .85), (.24, .14, .20, .11, .12)): s.fang(b, (.10 - .2 * u, 1), L, .028 + .042 * L, .05)
    for b, u, L in lip(lo, (.12, .30, .48, .66, .83, .97), (.10, .19, .13, .30, .18, .34)): s.fang(b, (-.18 + .30 * u, -1), L, .028 + .042 * L, -.05)
    s.z, s.o = 1.0, np.zeros(2)


def maw(s, lure="fire", food=True):
    """3. Длинные челюсти, жилы, язык и щупальца поверх круга."""
    for q, w in (([(-.62, -.08), (-.84, -.30), (-.80, -.56), (-1.00, -.74), (-.92, -.98)], .085), ([(-.50, -.12), (-.62, -.36), (-.50, -.56), (-.62, -.78), (-.50, -.92)], .070), ([(-.86, .0), (-1.10, -.22), (-1.08, -.44), (-1.28, -.54)], .080), ([(-.60, .60), (-.74, .80), (-.56, .98), (-.30, 1.02), (-.14, 1.16)], .080), ([(-.44, .70), (-.40, .90), (-.10, 1.00), (.18, .98), (.36, 1.08)], .064)):
        q = cr(q); n = len(q); [s.line(q[k:k + 2], INK, w * (1 - .80 * k / n) + .026) for k in range(n - 1)]; [s.line(q[k:k + 2], FLANK if (k // 4) % 2 else BACK, w * (1 - .80 * k / n)) for k in range(n - 1)]; s.line(q[2:-6] + (-.010, -.006), (74, 100, 130), .007)
    back = cr([(-2.1, .72), (-1.62, .22), (-1.20, .0), (-.84, -.10), (-.60, -.19), (-.34, -.25), (-.06, -.21), (.20, -.09), (.44, .10)]); up = cr([(.44, .10), (.41, .17), (.20, .15), (-.06, .12), (-.30, .16), (-.52, .27)]); lo = cr([(-.52, .27), (-.41, .46), (-.22, .62), (.02, .72), (.24, .72), (.40, .61)]); chin = cr([(.40, .61), (.46, .70), (.36, .84), (.10, .91), (-.18, .88), (-.46, .80), (-.80, .80), (-1.2, .96), (-1.7, 1.5)])
    if lure: s.rod([(-.30, -.22), (-.24, -.46), (.04, -.60), (.34, -.55), (.50, -.36)], lure)
    s.poly(np.vstack([up, lo]), DEEP); s.poly([(-.46, .29), (-.10, .24), (.20, .28), (.16, .56), (-.14, .54), (-.34, .44)], DEEP2)
    for b, u, L in lip(up, (.2, .45, .68), (.12, .12, .1)): s.fang(b, (0, 1), L, .026, 0, False)
    for b, u, L in lip(lo, (.38, .58, .78), (.12, .14, .13)): s.fang(b, (0, -1), L, .026, 0, False)
    for k in range(10): u = k / 9; a, b = np.array([-.50 + .23 * u, .26 - .10 * u]), np.array([-.49 + .28 * u, .33 + .30 * u]); s.cut(cr([a, (a + b) / 2 + (.036, 0), b]), GILL, .009)
    t = cr([(-.36, .53), (-.10, .50), (.14, .43), (.36, .45), (.56, .34)]); n = len(t); [s.line(t[k:k + 2], INK, .085 * (1 - .75 * k / n) + .026) for k in range(n - 1)]; [s.line(t[k:k + 2], GUM, .085 * (1 - .75 * k / n)) for k in range(n - 1)]; s.line(t[3:-6] + (0, -.012), GUM2, .009)
    if food: s.ball(.58, .28); s.ball(.10, .33, c=(70, 200, 250))
    jaw = np.vstack([lo, chin, [(-2.2, 1.6), (-1.2, .6), (-.7, .40)]]); s.shape(jaw, FLANK); s.band(jaw, np.vstack([lo, off(lo, (-.02, .070))[::-1]]), JOWL); s.band(jaw, np.vstack([chin, off(chin, (-.06, -.10))[::-1]]), BACK); s.rim(chin[::-1], .010, (30, 42, 60), (92, 128, 160))
    head = np.vstack([back, up, [(-.70, .38), (-1.2, .62), (-2.2, 1.4)]]); s.shape(head, FLANK); s.band(head, np.vstack([back, off(back, (-.03, .15))[::-1]]), BACK); s.band(head, np.vstack([up, off(up, (-.03, -.060))[::-1]]), JOWL); s.rim(back, .013)
    for x, y in ((-.74, .16), (-.84, .20), (-.94, .25)): s.cut(cr([(x + .05, y - .17), (x - .03, y), (x + .02, y + .20)]), GILL, .013)
    for q in ([(-.60, -.17), (-.56, -.04), (-.62, .06)], [(.10, -.13), (.05, -.04), (.11, .04)], [(.05, -.04), (-.03, -.03)]): s.line(cr(q), INK, .012)
    s.stitch([(-.52, .13), (-.36, .05), (-.18, .05)]); s.eye(-.06, -.045, .072); s.dot(.37, .095, .012, INK)
    s.gum(up, .024); s.gum(lo, .024)
    for b, u, L in lip(up, (.045, .15, .26, .37, .49, .61, .73, .86), (.24, .12, .18, .11, .16, .10, .12, .08)): s.fang(b, (-.08, 1), L, .024 + .040 * L, .06)
    for b, u, L in lip(lo, (.16, .28, .40, .52, .64, .76, .88, .98), (.08, .12, .09, .16, .11, .22, .13, .30)): s.fang(b, (-.05, -1), L, .024 + .040 * L, -.06)


def pit(s, lure="fire", food=True):
    """4. Пасть-яма: круглый рот вверх, колья по всему краю, глаза гроздью."""
    c, a, b, t = np.array([-.20, .38]), .50, .225, math.radians(-24); u, v = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]); E = lambda k, w=1.0, h=None: c + u * a * w * math.cos(k) + v * b * (h or w) * math.sin(k)
    fin(s, [(-.92, .16), (-1.22, -.12), (-1.14, .06), (-1.36, .0), (-1.22, .18), (-1.46, .24), (-1.20, .36)]); fin(s, [(.40, .70), (.66, .74), (.54, .82), (.70, .94), (.50, .94), (.52, 1.10), (.34, .98)])
    if lure: s.rod([(-.86, .10), (-.80, -.24), (-.46, -.46), (-.08, -.42), (.08, -.22)], lure)
    body = cr([(-2.1, .9), (-1.6, .46), (-1.20, .20), (-.92, .08), (-.74, .16), (-.62, .30), (-.30, .52), (.10, .44), (.34, .20), (.46, .30), (.50, .52), (.42, .78), (.22, .98), (-.10, 1.16), (-.5, 1.6)]); s.shape(np.vstack([body, [(-2.2, 1.7)]]), FLANK); full = np.vstack([body, [(-2.2, 1.7)]]); s.band(full, np.vstack([body[:62], off(body[:62], (-.03, .17))[::-1]]), BACK); s.band(full, np.vstack([body[-62:], off(body[-62:], (-.12, -.07))[::-1]]), BACK); s.rim(body[:64], .012); s.rim(body[134:][::-1], .009, (34, 48, 68), (92, 126, 158))
    K = np.linspace(0, 2 * math.pi, 73); s.shape([E(k, 1.20, 1.42) for k in K], JOWL); [s.line([E(k, 1.03, 1.06), E(k, 1.18, 1.38)], FLANK, .012) for k in K[::3]]; s.shape([E(k) for k in K], GUM3); s.poly([E(k, .93, .88) for k in K], DEEP); s.poly([E(k, .74, .66) + v * .02 for k in K], DEEP2)
    for i, k in enumerate(np.linspace(math.pi, 2 * math.pi, 13)[1:-1]): q = E(k); s.fang(q, (c + v * .20 - q) * (.5, 1), .16 + .05 * (i % 2), .026, 0, False)
    if food: s.ball(*E(2.5, .45)); s.ball(*E(.6, .40), c=(70, 200, 250)); s.ball(*E(1.5, .30), c=(120, 230, 90))
    for i, k in enumerate(np.linspace(.02, math.pi - .02, 10)): q = E(k, 1.03, 1.08); s.fang(q, -v + u * .55 * math.cos(k), (.22, .40, .27)[i % 3], .030 + .030 * (.22, .40, .27)[i % 3], .06 * math.cos(k))
    for x, y, r in ((-.84, .40, .070), (-.70, .62, .054), (-.98, .60, .046), (-.50, .76, .066), (-.30, .90, .044), (-.10, .82, .058), (.14, .84, .046), (.30, .62, .062), (-.84, .80, .050), (-.60, .98, .046)): s.eye(x, y, r, (.4, -.5), 1)


def num(im, t, x=22, y=12, size=88): ImageDraw.Draw(im).text((x, y), t, font=ImageFont.truetype(str(F1), size), fill=(255, 219, 74), stroke_width=6, stroke_fill=(0, 0, 0))
def label(im, t, y, size, col=(236, 238, 240)): d = ImageDraw.Draw(im); f = ImageFont.truetype(FT, size); d.text((im.width / 2 - d.textlength(t, font=f) / 2, y), t, font=f, fill=col)
def tile(f, w, h, cx, cy, R, z=1.0, o=(0, 0), **kw): s = Pad(w, h, cx, cy, R); s.ring(); s.z, s.o = z, np.array(o, float); f(s, **kw); return s.out()


def sheet_who(n=760):
    S = Image.new("RGB", (2 * n + 10, 2 * (n + 62) + 10), (64, 68, 76))
    for k, (name, f) in enumerate((("Костяная голова", bone), ("Круглый, видно всё тело", ball), ("Длинные челюсти и щупальца", maw), ("Пасть-яма, много глаз", pit))):
        im = Image.new("RGB", (n, n + 62)); im.paste(tile(f, n, n, n * .565, n * .455, n * .405), (0, 0)); num(im, str(k + 1)); label(im, name, n + 4, 36); S.paste(im, ((k % 2) * (n + 10), (k // 2) * (n + 72)))
    return S


def sheet_how(n=500):
    Q = (("СКОЛЬКО КРУГА ЗАКРЫВАЕТ", (("А  угол", dict(z=.62, o=(-.42, .36))), ("Б  как твой красный контур", dict()), ("В  больше половины", dict(z=1.32, o=(.26, -.12))))), ("НА УДОЧКЕ", (("А  просто огонёк", dict()), ("Б  огонёк с улыбкой", dict(lure="smile")), ("В  ничего", dict(lure=None))))); hh = n + 112; S = Image.new("RGB", (3 * n, 2 * hh))
    for j, (t, R) in enumerate(Q):
        im = Image.new("RGB", (3 * n, hh)); label(im, t, 10, 40, (255, 219, 74))
        for i, (name, kw) in enumerate(R): c = Image.new("RGB", (n, n + 48)); c.paste(tile(bone, n, n, n * .565, n * .455, n * .405, **kw), (0, 0)); label(c, name, n + 4, 27); im.paste(c, (i * n, 62))
        ImageDraw.Draw(im).line([(0, hh - 2), (3 * n, hh - 2)], fill=(64, 68, 76), width=4); S.paste(im, (0, j * hh))
    return S


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); a, b = sheet_who(), sheet_how(); a.save(OUT / "draft_kto.jpg", quality=90); b.save(OUT / "draft_kak.jpg", quality=90); print(a.size, b.size)
