"""Stick-race engine: continuous 60 FPS skeletal animation, particles, camera shake.

Every pose is solved per frame from keyframed segments (easing / Hermite / parabolas);
the particle list, motion-trail ring buffers and the damped camera shake are integrated
frame by frame with dt = 1/60 s. Rendering uses skia (antialiased paths, blur glow).
Storyboards (v1_iq.py, v2_hp.py, v3_luck.py) subclass Scene.
"""
import bisect
import json
import math
import os
import random
import subprocess

import skia

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1920, 1080, 60
DT = 1.0 / FPS
TRACKS = [(130, 330), (440, 640), (750, 950)]
X0, X1 = 300.0, 1600.0
MARGIN_X = 1650.0  # right edge of everything drawn before a track's finish door opens
PXU = (X1 - X0) / 100.0


def X(d):
    return X0 + PXU * d


# ---------------------------------------------------------------- easing / noise
def clamp(v, a=0.0, b=1.0):
    return a if v < a else (b if v > b else v)


def lerp(a, b, u):
    return a + (b - a) * u


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ein(u):
    u = clamp(u)
    return u ** 3


def eout(u):
    u = clamp(u)
    return 1 - (1 - u) ** 3


def ein2(u):
    u = clamp(u)
    return u * u


def eout2(u):
    u = clamp(u)
    return 1 - (1 - u) ** 2


def bounce(u):
    u = clamp(u)
    n, d = 7.5625, 2.75
    if u < 1 / d:
        return n * u * u
    if u < 2 / d:
        u -= 1.5 / d
        return n * u * u + 0.75
    if u < 2.5 / d:
        u -= 2.25 / d
        return n * u * u + 0.9375
    u -= 2.625 / d
    return n * u * u + 0.984375


def back(u):
    u = clamp(u)
    c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


EASE = dict(lin=clamp, s=smooth, i=ein, o=eout, i2=ein2, o2=eout2, b=bounce, bk=back)


def ease(name, u):
    if name.startswith('st'):  # 'st8': 8 steps, each moving during its first half
        n = int(name[2:])
        v = clamp(u) * n
        k = min(int(v), n - 1)
        return (k + smooth((v - k) / 0.5)) / n
    return EASE[name](u)


def hermite(p0, p1, m0, m1, u):
    u2, u3 = u * u, u * u * u
    return (2 * u3 - 3 * u2 + 1) * p0 + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * p1 + (u3 - u2) * m1


def hn(i):
    """Hash noise in [-1, 1]."""
    return ((math.sin(i * 12.9898 + 78.233) * 43758.5453) % 1.0) * 2.0 - 1.0


def wob(t, f, s=0.0):
    return 0.6 * math.sin(t * f * 6.2832 + s) + 0.4 * math.sin(t * f * 2.71 * 6.2832 + s * 1.7)


def integ(t, pieces):
    """Integral of a piecewise-constant rate: pieces = [(t_start, rate), ...]."""
    acc = 0.0
    for i, (ts, r) in enumerate(pieces):
        te = pieces[i + 1][0] if i + 1 < len(pieces) else 1e9
        if t <= ts:
            break
        acc += r * (min(t, te) - ts)
    return acc


# ---------------------------------------------------------------- colours / drawing
_cc = {}


def rgb(c):
    if isinstance(c, tuple):
        return c
    v = _cc.get(c)
    if v is None:
        h = c.lstrip('#')
        if len(h) == 3:
            h = ''.join(ch * 2 for ch in h)
        v = _cc[c] = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    return v


def col(c, a=1.0):
    r, g, b = rgb(c)
    return skia.Color(r, g, b, int(255 * clamp(a)))


def mix(c1, c2, u):
    a, b = rgb(c1), rgb(c2)
    return tuple(int(lerp(a[i], b[i], clamp(u))) for i in range(3))


_blur = {}


def paint(c, a=1.0, w=0.0, blur=0, add=False, cap=True):
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if w:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        if cap:
            p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        m = _blur.get(blur)
        if m is None:
            m = _blur[blur] = skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)
        p.setMaskFilter(m)
    if add:
        p.setBlendMode(skia.BlendMode.kPlus)
    return p


def line(cv, x0, y0, x1, y1, c, w, a=1.0, blur=0, add=False):
    cv.drawLine(x0, y0, x1, y1, paint(c, a, w, blur, add))


def path_of(pts, close=False):
    pa = skia.Path()
    pa.moveTo(*pts[0])
    for q in pts[1:]:
        pa.lineTo(*q)
    if close:
        pa.close()
    return pa


def poly(cv, pts, c, w=0.0, a=1.0, blur=0, add=False, close=False):
    cv.drawPath(path_of(pts, close), paint(c, a, w, blur, add))


def circ(cv, x, y, r, c, a=1.0, w=0.0, blur=0, add=False):
    cv.drawCircle(x, y, max(r, 0.1), paint(c, a, w, blur, add))


def rect(cv, x, y, w_, h_, c, a=1.0, w=0.0, r=0.0, blur=0, add=False):
    R = skia.Rect.MakeXYWH(x, y, w_, h_)
    p = paint(c, a, w, blur, add, cap=False)
    if r:
        cv.drawRRect(skia.RRect.MakeRectXY(R, r, r), p)
    else:
        cv.drawRect(R, p)


def oval(cv, x, y, rx, ry, c, a=1.0, w=0.0, blur=0, add=False):
    cv.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), paint(c, a, w, blur, add))


def radial(cv, x, y, r, c, a=1.0, add=True):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(x, y), max(r, 0.5), [col(c, a), col(c, 0.0)]))
    if add:
        p.setBlendMode(skia.BlendMode.kPlus)
    cv.drawCircle(x, y, max(r, 0.5), p)


def vgrad(cv, x, y, w_, h_, c0, a0, c1, a1):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, y), skia.Point(0, y + h_)], [col(c0, a0), col(c1, a1)]))
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w_, h_), p)


def star(cv, x, y, r, c, a=1.0, rot=0.0):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        an = rot + i * math.pi / 5 - math.pi / 2
        pts.append((x + rr * math.cos(an), y + rr * math.sin(an)))
    poly(cv, pts, c, 0, a, close=True)


def bolt(cv, x0, y0, x1, y1, seed, c, w=3.0, a=1.0, jag=14.0, n=9):
    pts = [(x0, y0)]
    for i in range(1, n):
        u = i / n
        pts.append((lerp(x0, x1, u) + jag * 0.4 * hn(seed + i * 3.1), lerp(y0, y1, u) + jag * hn(seed + i * 7.7)))
    pts.append((x1, y1))
    poly(cv, pts, c, w + 6, a * 0.5, blur=6, add=True)
    poly(cv, pts, c, w, a, add=True)
    poly(cv, pts, '#FFFFFF', w * 0.4, a)


FONT_FILES = dict(pop='BigShoulders-Bold.ttf', lab='Outfit-Bold.ttf', sym='DejaVuSans-Bold.ttf')
_tf, _fonts = {}, {}


def font(name, size):
    k = (name, round(size, 1))
    f = _fonts.get(k)
    if f is None:
        tf = _tf.get(name)
        if tf is None:
            tf = _tf[name] = skia.Typeface.MakeFromFile(os.path.join(HERE, 'fonts', FONT_FILES[name]))
        f = _fonts[k] = skia.Font(tf, size)
    return f


def text_w(s, name, size):
    return font(name, size).measureText(s)


def text(cv, s, x, y, size, c, name='pop', align='c', a=1.0, stroke=None, sw=0, rot=0.0, scale=1.0,
         add=False, blur=0):
    f = font(name, size)
    w = f.measureText(s)
    m = f.getMetrics()
    ox = {'c': -w / 2, 'l': 0.0, 'r': -w}[align]
    oy = -(m.fAscent + m.fDescent) / 2
    cv.save()
    cv.translate(x, y)
    if rot:
        cv.rotate(rot)
    if scale != 1.0:
        cv.scale(scale, scale)
    if stroke and sw:
        cv.drawString(s, ox, oy, f, paint(stroke, a, sw))
    cv.drawString(s, ox, oy, f, paint(c, a, 0, blur, add))
    cv.restore()
    return w


# ---------------------------------------------------------------- skeleton
HR, NECK, TORSO, UA, FA, TH, SH, LW = 13.0, 5.0, 40.0, 24.0, 22.0, 27.0, 27.0, 7.0
FIELDS = ('x', 'y', 'rot', 'lean', 'head', 'aL', 'eL', 'aR', 'eR', 'tL', 'kL', 'tR', 'kR', 'sx', 'sy', 'sc', 'al', 'pc',
          'pcx')
FEET = ('ftL', 'ftR', 'toL', 'toR')
BODY = FEET + ('knL', 'knR', 'haL', 'haR', 'elL', 'elR', 'hip', 'neck', 'sh')


class Pose:
    __slots__ = FIELDS + ('face', 'dir', 'gy')

    def __init__(self, **kw):
        self.x = self.y = self.rot = self.lean = self.head = self.pc = self.pcx = 0.0
        self.aL, self.eL, self.aR, self.eR = -8.0, 14.0, 8.0, 14.0
        self.tL, self.kL, self.tR, self.kR = 5.0, 4.0, -5.0, 4.0
        self.sx = self.sy = self.sc = self.al = 1.0
        self.face, self.dir, self.gy = 'n', 1, None
        for k, v in kw.items():
            setattr(self, k, v)


def blend(a, b, u):
    if u <= 0:
        return a
    if u >= 1:
        return b
    p = Pose()
    for f in FIELDS:
        setattr(p, f, lerp(getattr(a, f), getattr(b, f), u))
    p.rot = lerp(a.rot + 360.0 * round((b.rot - a.rot) / 360.0), b.rot, u)
    p.face = b.face if u > 0.5 else a.face
    p.dir, p.gy = b.dir, b.gy
    return p


def fk(p):
    """Forward kinematics: nested joints hip->neck->head, shoulder->elbow->hand, hip->knee->foot->toe.
    Elbows bend forward only (0..115 deg), knees 0..155 deg."""
    r = math.radians
    ln = r(p.lean)
    sl, cl = math.sin(ln), math.cos(ln)
    nk = (TORSO * sl, -TORSO * cl)
    hd = ln + r(p.head)
    sh_, ch_ = math.sin(hd), math.cos(hd)
    hc = (nk[0] + (NECK + HR) * sh_, nk[1] - (NECK + HR) * ch_)
    fw, up = (ch_, sh_), (sh_, -ch_)

    def hp(a, b):
        return (hc[0] + fw[0] * a + up[0] * b, hc[1] + fw[1] * a + up[1] * b)

    S = (nk[0] * 0.9, nk[1] * 0.9)
    pts = {'hip': (0.0, 0.0), 'neck': nk, 'head': hc, 'sh': S,
           'e1': hp(3.0, 2.5), 'e2': hp(8.5, 2.5), 'm': hp(7.0, -5.0), 'hu': hp(0.0, 1.0), 'hfw': hp(1.0, 0.0)}
    for s, a, e in (('L', p.aL, p.eL), ('R', p.aR, p.eR)):
        aa = r(a) + ln
        ee = aa + r(clamp(e, 0.0, 115.0))
        el = (S[0] + UA * math.sin(aa), S[1] + UA * math.cos(aa))
        pts['el' + s] = el
        pts['ha' + s] = (el[0] + FA * math.sin(ee), el[1] + FA * math.cos(ee))
    for s, t_, k in (('L', p.tL, p.kL), ('R', p.tR, p.kR)):
        tt = r(t_)
        ss = tt - r(clamp(k, 0.0, 155.0))
        kn = (TH * math.sin(tt), TH * math.cos(tt))
        ft = (kn[0] + SH * math.sin(ss), kn[1] + SH * math.cos(ss))
        pts['kn' + s] = kn
        pts['ft' + s] = ft
        pts['to' + s] = (ft[0] + 8 * math.cos(ss), ft[1] - 8 * math.sin(ss))
    rr = r(p.rot)
    cr, sr = math.cos(rr), math.sin(rr)
    sc, d, pc, px = p.sc, p.dir, p.pc, p.pcx
    gy = p.y if p.gy is None else p.gy
    sq = p.sx != 1.0 or p.sy != 1.0
    J = {}
    for k, (x, y) in pts.items():
        x = (x - px) * sc
        y = (y + pc) * sc
        xr = x * cr - y * sr
        yr = x * sr + y * cr - pc * sc
        X_, Y_ = p.x + xr * d, p.y + yr
        if sq:
            X_ = p.x + (X_ - p.x) * p.sx
            Y_ = gy + (Y_ - gy) * p.sy
        J[k] = (X_, Y_)
    J['hrx'], J['hry'] = HR * sc * p.sx, HR * sc * p.sy
    J['al'], J['face'], J['dir'], J['sc'], J['rot'] = p.al, p.face, d, sc, p.rot
    return J


def extent(J):
    xs = [J[k][0] for k in BODY + ('head',)]
    return min(xs) - J['hrx'], max(xs) + J['hrx']


def rest(p, g, keys=FEET, head=False):
    """Drop/lift the pose so its lowest key point touches the ground line g."""
    p.y = 0.0
    J = fk(p)
    m = max(J[k][1] for k in keys)
    if head:
        m = max(m, J['head'][1] + J['hry'])
    p.y = g - m - LW * 0.5
    return p


_hp = Pose()
rest(_hp, 0.0)
HIPH = -_hp.y


def rest_y(rot, g, pc=22.0):
    p = Pose(rot=rot, pc=pc, aL=10, eL=10, aR=-10, eR=10, tL=4, kL=6, tR=-4, kR=6)
    rest(p, g, BODY, head=True)
    return p.y


# ---------------------------------------------------------------- gaits
def _g(**k):
    return k


GAITS = {
    'walk':   _g(A=24, kmin=5, kamp=45, arm=24, eb=14, ea=26, lean=3, stride=92, vref=60, hd=-2),
    'stroll': _g(A=22, kmin=5, kamp=40, arm=0, eb=0, ea=0, lean=-5, stride=86, vref=40, hd=-6,
                 arms=(160, 112, 152, 112)),
    'run':    _g(A=36, kmin=8, kamp=80, arm=42, eb=75, ea=22, lean=10, stride=140, vref=110, lift=5, hd=-2),
    'sprint': _g(A=46, kmin=10, kamp=100, arm=60, eb=85, ea=18, lean=20, stride=180, vref=160, lift=9, hd=-2),
    'clumsy': _g(A=40, kmin=8, kamp=90, arm=70, eb=30, ea=60, lean=14, stride=150, vref=120, lift=7, hd=6, flail=1),
    'march':  _g(A=30, kmin=3, kamp=30, arm=44, eb=6, ea=10, lean=-2, stride=112, vref=70, hd=-8),
    'strut':  _g(A=26, kmin=5, kamp=38, arm=30, eb=28, ea=18, lean=-8, stride=100, vref=60, hd=-10, sway=4),
    'stomp':  _g(A=28, kmin=4, kamp=40, arm=30, eb=100, ea=10, lean=6, stride=96, vref=50, hd=10),
    'limp':   _g(A=26, kmin=4, kamp=50, arm=26, eb=40, ea=20, lean=8, stride=100, vref=70, hd=2, limp=1),
    'tiptoe': _g(A=16, kmin=22, kamp=60, arm=0, eb=0, ea=0, lean=-4, stride=56, vref=25, hd=-4,
                 arms=(95, 70, -55, 60), jit=0.4),
    'tremble': _g(A=18, kmin=25, kamp=45, arm=10, eb=105, ea=5, lean=6, stride=60, vref=35, hd=8,
                  arms=(40, 112, 30, 108), jit=1.6),
    'shaky':  _g(A=42, kmin=14, kamp=95, arm=55, eb=80, ea=20, lean=18, stride=170, vref=140, lift=7, hd=0, jit=1.2),
    'push':   _g(A=18, kmin=18, kamp=45, arm=0, eb=0, ea=0, lean=45, stride=64, vref=50, hd=-3, tb=12,
                 arms=(5, 96, 5, 96)),
    'carry':  _g(A=20, kmin=10, kamp=38, arm=0, eb=0, ea=0, lean=12, stride=72, vref=50, hd=4,
                 arms=(160, 112, 150, 112)),
    'duck':   _g(A=30, kmin=45, kamp=65, arm=30, eb=70, ea=20, lean=50, stride=110, vref=100, lift=2, hd=5, tb=18),
    'skid':   _g(A=6, kmin=6, kamp=12, arm=25, eb=60, ea=10, lean=-18, stride=220, vref=100, hd=6, tb=22,
                 arms=(70, 40, 60, 50)),
    'headbutt': _g(A=40, kmin=10, kamp=90, arm=30, eb=40, ea=20, lean=48, stride=150, vref=120, lift=4, hd=29,
                   arms=(-40, 30, -50, 30)),
    'crawl':  _g(A=0, kmin=0, kamp=0, arm=0, eb=0, ea=0, lean=0, stride=70, vref=60),
}


def gait_amp(g, sp):
    if sp <= 3:
        return clamp(sp / 3.0 * 0.3, 0.0, 0.3)
    return clamp(0.3 + 0.7 * sp / g['vref'], 0.3, 1.2)


def jitter(p, t, j):
    p.x += j * 1.2 * math.sin(t * 71)
    p.lean += j * 2.0 * math.sin(t * 53 + 1)
    p.head += j * 3.0 * math.sin(t * 61 + 2)
    p.kL += j * 3.0 * math.sin(t * 67)
    p.kR += j * 3.0 * math.sin(t * 59 + 2)
    p.aL += j * 4.0 * math.sin(t * 47)
    p.aR += j * 4.0 * math.sin(t * 43 + 1)


# ---------------------------------------------------------------- pose modes
def m_gait(a, s, f, t, u, d):
    kind = s.kw.get('g', 'walk')
    g = GAITS[kind]
    vel = a.v[f]
    sp = abs(vel)
    ph = a.ph[f]
    amp = gait_amp(g, sp)
    p = Pose(x=X(d), dir=s.kw.get('dir', 1))
    if g.get('limp'):
        ph = ph + 0.45 * math.sin(ph)
    A = g['A'] * amp
    tb = g.get('tb', 0) * min(1.0, amp + 0.4)
    for side, off in (('L', 0.0), ('R', math.pi)):
        phi = ph + off
        th = A * math.sin(phi) + tb
        kk = g['kmin'] + g['kamp'] * amp * max(0.0, math.cos(phi + 0.35)) ** 1.2
        if g.get('limp') and side == 'L':
            kk *= 0.35
            th *= 0.8
        setattr(p, 't' + side, th)
        setattr(p, 'k' + side, kk)
        setattr(p, 'a' + side, -g['arm'] * amp * math.sin(phi))
        setattr(p, 'e' + side, g['eb'] + g['ea'] * max(0.0, -math.sin(phi)))
    arms = s.kw.get('arms', g.get('arms'))
    if arms:
        p.aL, p.eL = arms[0] + 4 * math.sin(ph), arms[1]
        p.aR, p.eR = arms[2] - 4 * math.sin(ph), arms[3]
    fwd = vel * p.dir
    p.lean = g['lean'] + (clamp((sp - 60) * 0.04, -2, 8) if fwd >= 0 else -10) + 2.5 * amp * math.sin(2 * ph)
    if g.get('limp'):
        p.lean += 7 * math.sin(ph)
    if g.get('sway'):
        p.lean += g['sway'] * math.sin(ph)
    if g.get('flail'):
        p.aL += 28 * math.sin(t * 9)
        p.aR += 28 * math.sin(t * 11 + 1)
        p.lean += 5 * math.sin(t * 6)
    p.head = -p.lean * 0.6 + g.get('hd', 0) + 2.0 * math.sin(2 * ph + 1)
    if s.kw.get('look'):
        p.head += 16 * math.sin(t * 1.9)
    rest(p, a.G(p.x, t))
    p.y -= g.get('lift', 0) * amp * (0.5 - 0.5 * math.cos(2 * ph - 0.6))
    if g.get('jit'):
        jitter(p, t, g['jit'])
    return p


def stand(x, t, dir_=1, seed=0.0):
    br = math.sin(t * 3.7 + seed)
    return Pose(x=x, dir=dir_, lean=1.5 + 1.2 * br, head=-1 + 1.5 * br,
                aL=-6 + 3 * br, eL=12 + 4 * br, aR=6 - 3 * br, eR=14 + 4 * br, tL=5, kL=4, tR=-5, kR=4)


def m_idle(a, s, f, t, u, d):
    k = s.kw
    v = k.get('v', 'breathe')
    p = stand(X(d), t, k.get('dir', 1), a.seed)
    keys, hop = FEET, 0.0
    S, C = math.sin, math.cos
    if v == 'think':
        p.aR, p.eR = 35 + 3 * S(t * 2), 115
        p.head, p.lean = 10 + 4 * S(t * 1.3), 4
        tap = max(0.0, S(t * 9))
        p.tL, p.kL = 5 + 8 * tap, 4 + 16 * tap
    elif v == 'raise':
        q = smooth(u * 1.6)
        p.aR, p.eR = lerp(35, 172, q) + 3 * S(t * 30), lerp(115, 6, q)
        p.head, p.lean, p.aL, p.eL = lerp(10, -18, q), lerp(4, -4, q), -20, 20
    elif v == 'raised':
        p.aR, p.eR, p.head, p.lean, p.aL, p.eL = 172 + 3 * S(t * 30), 6, -18, -4, -20, 20
    elif v == 'lower':
        q = smooth(u)
        p.aR, p.eR, p.head, p.lean = lerp(172, 35, q), lerp(6, 115, q), lerp(-18, 10, q), lerp(-4, 4, q)
    elif v == 'write':
        p.aR, p.eR = 95 + 18 * S(t * 9), 40 + 25 * S(t * 13 + 1)
        p.aL, p.eL, p.head, p.lean = -30, 110, -12 + 3 * S(t * 5), 6
    elif v == 'dizzy':
        p.lean, p.rot, p.head = 8 * S(t * 4.4), 3 * S(t * 4.4 + 0.5), 14 * S(t * 3.1 + 1)
        p.aL, p.aR = 25 * S(t * 3), -25 * S(t * 3.3)
        p.tL, p.kL, p.tR, p.kR = 14, 18, 4, 18
    elif v == 'tremble':
        p.tL, p.kL, p.tR, p.kR = 22, 44, 12, 36
        p.aL, p.eL, p.aR, p.eR, p.lean, p.head = 40, 112, 30, 108, 8, 10
        jitter(p, t, 1.8)
    elif v == 'watch':
        beat = S(t * 2 * math.pi / 0.8)
        p.head, p.lean = -10 + 8 * beat, 10 + 3 * beat
        p.tL, p.kL, p.tR, p.kR = 22, 40, -14, 22
        p.aL, p.eL, p.aR, p.eR = 30, 90, 10, 80
    elif v == 'reach':
        p.lean, p.head = 26 + 2 * S(t * 7), -16
        p.aR, p.eR, p.aL, p.eL = 64 + 3 * S(t * 11), 3, -40, 25
        p.tL, p.kL, p.tR, p.kR = 22, 20, -26, 8
    elif v == 'bang':
        q = t * 13
        p.aL, p.eL = 62 + 18 * S(q), 60 - 45 * max(0.0, S(q))
        p.aR, p.eR = 62 + 18 * S(q + math.pi), 60 - 45 * max(0.0, S(q + math.pi))
        p.lean, p.head = 12 + 4 * S(q * 2), -6
        p.tL, p.kL, p.tR, p.kR = 14, 14, -12, 8
    elif v == 'scratch':
        p.aR, p.eR, p.head, p.aL, p.eL = 150, 104 + 8 * S(t * 20), 12, -10, 10
    elif v == 'lean_wall':
        p.lean = 20 + 2 * S(t * 2)
        p.aR, p.eR, p.aL, p.eL = 66, 25, -20, 60
        p.tL, p.kL, p.tR, p.kR = -4, 4, 14, 12
    elif v == 'stunned':
        p.aL, p.eL, p.aR, p.eR = 35 + 5 * S(t * 3), 30, -25, 40
        p.head, p.lean = -12 + 4 * S(t * 2), -6
    elif v == 'look':
        p.head, p.lean = 18 * S(t * 2.5), 2
    elif v == 'wipe':
        q = S(t * 9)
        p.aR, p.eR, p.head, p.lean, p.aL, p.eL = 125 + 12 * q, 112, -6 + 4 * q, -4, -10, 10
    elif v == 'cheer':
        p.aL, p.eL = 165 + 10 * S(t * 8), 10
        p.aR, p.eR = 160 + 10 * S(t * 8 + 2), 12
        p.head = -15
        hop = abs(S(t * 6)) * 14
    elif v == 'angry':
        st_ = max(0.0, S(t * 6))
        p.aR, p.eR, p.aL, p.eL = 120 + 18 * S(t * 17), 80, -25, 105
        p.lean, p.head = 6 + 3 * S(t * 8), 6
        p.tL, p.kL = 5 + 10 * st_, 4 + 25 * st_
    elif v == 'plant':
        p.lean, p.head = 32, -20
        p.tL, p.kL, p.tR, p.kR = 40, 70, 10, 50
        p.aR, p.eR, p.aL, p.eL = 48, 30 + 10 * S(t * 14), 20, 60
    elif v == 'vip':
        p.lean, p.head = -6, -14
        p.aR, p.eR, p.aL, p.eL = 150 + 12 * S(t * 7), 25, -35, 110
    elif v == 'shock':
        p.aL, p.eL, p.aR, p.eR = 150 + 20 * S(t * 19), 20, 140 + 20 * S(t * 17), 25
        p.head, p.lean = -10, -8
        jitter(p, t, 1.5)
    elif v == 'squat':
        p.tL, p.kL, p.tR, p.kR, p.lean = 40, 75, 34, 70, 20
        p.aL, p.eL, p.aR, p.eR = 160, 112, 152, 112
    elif v == 'sit':
        p.tL, p.kL, p.tR, p.kR = 88, 92, 80, 98
        p.aL, p.eL, p.aR, p.eR = -35, 10, -45, 15
        p.lean, p.head = -10 + 2 * S(t * 3), 10 * S(t * 2)
        keys = FEET + ('hip',)
    elif v == 'squash':
        pass
    elif v == 'hoist':
        bent = Pose(x=p.x, dir=p.dir, lean=62, head=-30, aL=-10, eL=30, aR=-20, eR=25, tL=50, kL=80, tR=30, kR=70)
        carry = Pose(x=p.x, dir=p.dir, lean=12, head=-4, aL=160, eL=112, aR=150, eR=112)
        p = blend(p, bent, smooth(u / 0.45)) if u < 0.45 else blend(bent, carry, smooth((u - 0.45) / 0.55))
    elif v == 'draw_pick':
        q = smooth(u)
        p.aR, p.eR = lerp(150, 45, q), lerp(112, 20, q)
        p.aL, p.eL = lerp(160, 35, q), lerp(112, 30, q)
        p.lean = lerp(12, 10, q)
    elif v == 'daze':
        p.lean, p.head, p.rot = 6 * S(t * 3.4), 12 * S(t * 2.6 + 1), 3 * S(t * 3.4)
        p.aL, p.aR = 20 * S(t * 3), -20 * S(t * 3.3)
    rest(p, a.G(p.x, t), keys)
    p.y -= hop
    if v == 'squash':
        q = eout(u)
        p.gy = a.G(p.x, t)
        p.sy, p.sx = lerp(0.78, 1.0, q), lerp(1.18, 1.0, q)
    return p


def m_rag(a, s, f, t, u, d):
    k = s.kw
    fl = k.get('fl', 1.0)
    r0, r1 = k.get('r0', 0.0), k.get('r1', -360.0)
    g0, g1 = a.G(X(s.d0), t), a.G(X(s.d1), t)
    y0 = k['y0a'] if 'y0a' in k else (g0 - k['h0'] if 'h0' in k else rest_y(r0, g0))
    y1 = k['y1a'] if 'y1a' in k else (g1 - k['h1'] if 'h1' in k else rest_y(r1, g1))
    y = lerp(y0, y1, ease(k.get('ye', 'lin'), u)) - 4 * k.get('h', 60) * u * (1 - u)
    rot = lerp(r0, r1, ease(k.get('re', 'lin'), u))
    S = math.sin
    p = Pose(x=X(d), y=y, rot=rot, pc=22, dir=k.get('dir', 1),
             lean=8 * S(t * 9), head=14 * S(t * 11 + 1),
             aL=130 + 45 * fl * S(t * 17), eL=50 + 45 * S(t * 13),
             aR=-110 + 45 * fl * S(t * 15 + 2), eR=55 + 45 * S(t * 12 + 1),
             tL=40 + 35 * fl * S(t * 14), kL=55 + 40 * S(t * 10),
             tR=-15 + 35 * fl * S(t * 16 + 1), kR=50 + 40 * S(t * 11 + 2))
    if k.get('tuck'):
        q = 1.0 if k['tuck'] < 0 else smooth((u - k['tuck']) / (1 - k['tuck']))
        tk = Pose(x=p.x, y=p.y, rot=p.rot, pc=22, pcx=18, dir=p.dir, lean=38, head=34, aL=55, eL=112, aR=45, eR=108,
                  tL=112, kL=150, tR=100, kR=146)
        p = blend(p, tk, q)
    return p


def m_lie(a, s, f, t, u, d):
    k = s.kw
    tw = k.get('tw', 1.0)
    t1 = tw * max(0.0, math.sin(t * 5.3 + a.seed)) ** 12
    t2 = tw * max(0.0, math.sin(t * 4.1 + 1 + a.seed)) ** 12
    p = Pose(x=X(d), rot=k.get('rot', 90), pc=22, dir=k.get('dir', 1),
             lean=2 * math.sin(t * 3), head=4 * math.sin(t * 1.7),
             aL=12 + 30 * t1, eL=10 + 20 * t1, aR=-8 + 40 * t2, eR=15,
             tL=6 + 10 * t2, kL=6 + 30 * t2, tR=-4, kR=8 + 25 * t1)
    if k.get('sup'):
        p.aL, p.eL, p.aR, p.eR = 172 + 4 * math.sin(t * 6), 4, 165 + 4 * math.sin(t * 7), 6
        p.tL, p.kL, p.tR, p.kR = 4 + 3 * math.sin(t * 8), 8, -3, 10
        p.head = -35
    rest(p, a.G(p.x, t), BODY, head=True)
    return p


def m_slide(a, s, f, t, u, d):
    s.kw.setdefault('sup', 1)
    s.kw.setdefault('tw', 0.0)
    p = m_lie(a, s, f, t, u, d)
    p.y += 1.5 * math.sin(t * 40)
    return p


def m_flat(a, s, f, t, u, d):
    t1 = max(0.0, math.sin(t * 5.3 + a.seed)) ** 10
    t2 = max(0.0, math.sin(t * 4.1 + 1 + a.seed)) ** 10
    p = Pose(x=X(d), lean=0, head=0, aL=95 + 14 * t1, eL=10 + 30 * t1, aR=-95 - 12 * t2, eR=10,
             tL=35 + 10 * t2, kL=5 + 20 * t2, tR=-35, kR=5)
    g = a.G(p.x, t)
    rest(p, g)
    p.gy = g
    p.sx, p.sy = 1.6, 0.17 + 0.015 * math.sin(t * 2.2)
    return p


def m_roll(a, s, f, t, u, d):
    k = s.kw
    rot = lerp(k.get('r0', 0.0), k.get('r1', 720.0), ease(k.get('re', 'lin'), u))
    p = Pose(x=X(d), rot=rot, pc=22, pcx=18, lean=38, head=34, aL=55, eL=112, aR=45, eR=108,
             tL=112, kL=150, tR=100, kR=146, dir=k.get('dir', 1))
    rest(p, a.G(p.x, t), BODY, head=True)
    return p


def m_getup(a, s, f, t, u, d):
    k = s.kw
    dr = k.get('dir', 1)
    g = a.G(X(d), t)
    lie = Pose(x=X(d), rot=90 if k.get('frm', 'prone') == 'prone' else -90, pc=22, dir=dr,
               aL=12, eL=10, aR=-8, eR=15, tL=6, kL=6, tR=-4, kR=8)
    rest(lie, g, BODY, head=True)
    cr = Pose(x=X(d), dir=dr, lean=38, head=-24, aL=40, eL=30, aR=28, eR=40, tL=78, kL=132, tR=60, kR=120)
    rest(cr, g)
    st_ = stand(X(d), t, dr, a.seed)
    rest(st_, g)
    p = blend(lie, cr, smooth(u / 0.55)) if u < 0.55 else blend(cr, st_, smooth((u - 0.55) / 0.45))
    if k.get('shake'):
        p.head += 24 * math.sin(t * 31) * smooth(u)
    return p


def m_jump(a, s, f, t, u, d):
    k = s.kw
    q = math.sin(math.pi * u)
    p = Pose(x=X(d), dir=k.get('dir', 1), lean=8 + 14 * q, head=-8,
             aL=50 + 100 * q, eL=30, aR=-20 + 80 * q, eR=40,
             tL=15 + 75 * q, kL=20 + 95 * q, tR=-8 + 55 * q, kR=25 + 80 * q)
    g0, g1 = a.G(X(s.d0), t), a.G(X(s.d1), t)
    p.y = lerp(g0, g1, u) - HIPH - 4 * k.get('h', 40) * u * (1 - u)
    return p


def m_rocket(a, s, f, t, u, d):
    S = math.sin
    p = Pose(x=X(d), lean=14 + 5 * S(t * 7), head=-14 + 4 * S(t * 9), aL=58, eL=28, aR=50, eR=34,
             tL=82, kL=96, tR=76, kR=100)
    p.y = a.G(p.x, t) - s.kw.get('alt', 48) + 3 * S(t * 23) + 2 * S(t * 37)
    p.rot = -3 + 4 * S(t * 5)
    return p


def m_crawl(a, s, f, t, u, d):
    ph = a.ph[f]
    S, C = math.sin, math.cos
    p = Pose(x=X(d), rot=86, pc=22, dir=s.kw.get('dir', 1), lean=0, head=-40 + 4 * S(ph),
             aL=150 + 25 * S(ph), eL=40 + 30 * max(0.0, C(ph)),
             aR=150 + 25 * S(ph + math.pi), eR=40 + 30 * max(0.0, C(ph + math.pi)),
             tL=8 + 14 * S(ph + math.pi), kL=20 + 35 * max(0.0, S(ph)),
             tR=8 + 14 * S(ph), kR=20 + 35 * max(0.0, S(ph + math.pi)))
    rest(p, a.G(p.x, t), BODY, head=True)
    return p


def dig_phase(s, u):
    n = int(s.e[2:])
    v = clamp(u) * n
    return 1.0 if u >= 1 else v - math.floor(v)


def m_dig(a, s, f, t, u, d):
    q = dig_phase(s, u)
    if q < 0.62:
        r = smooth((q - 0.1) / 0.52)
        arm, el = lerp(45, 172, r), lerp(20, 75, r)
    elif q < 0.75:
        r = ein((q - 0.62) / 0.13)
        arm, el = lerp(172, 52, r), lerp(75, 8, r)
    else:
        r = smooth((q - 0.75) / 0.25)
        arm, el = lerp(52, 45, r), lerp(8, 20, r)
    hit = max(0.0, math.sin(math.pi * clamp((q - 0.62) / 0.38)))
    step = max(0.0, math.sin(math.pi * min(q / 0.5, 1.0)))
    p = Pose(x=X(d), lean=10 + 22 * hit, head=-10 - 8 * hit, aR=arm, eR=el, aL=arm - 10, eL=el + 10,
             tL=8 + 18 * step, kL=8 + 30 * step, tR=-10, kR=6)
    rest(p, a.G(p.x, t))
    return p


def m_fn(a, s, f, t, u, d):
    return s.kw['fn'](a, s, f, t, u, d)


MODES = dict(gait=m_gait, idle=m_idle, rag=m_rag, lie=m_lie, slide=m_slide, flat=m_flat, roll=m_roll,
             getup=m_getup, jump=m_jump, rocket=m_rocket, crawl=m_crawl, dig=m_dig, fn=m_fn)
DEFAULT_FACE = dict(rag='w')


# ---------------------------------------------------------------- segments / actors
class Seg:
    def __init__(self, t0, t1, mode, d0, d1=None, e='lin', **kw):
        self.t0, self.t1, self.mode, self.d0 = t0, t1, mode, d0
        self.d1 = d0 if d1 is None else d1
        self.e, self.kw = e, kw

    def u(self, t):
        return clamp((t - self.t0) / max(1e-6, self.t1 - self.t0))

    def dpos(self, t):
        u = self.u(t)
        if 'v0' in self.kw or 'v1' in self.kw:
            T = self.t1 - self.t0
            return hermite(self.d0, self.d1, self.kw.get('v0', 0.0) * T, self.kw.get('v1', 0.0) * T, u)
        return lerp(self.d0, self.d1, ease(self.e, u))


S = Seg


class Actor:
    def __init__(self, name, ti, color, segs, finish=None, seed=0.0, **kw):
        self.name, self.ti, self.color = name, ti, color
        self.segs = sorted(segs, key=lambda s: s.t0)
        self.ts = [s.t0 for s in self.segs]
        self.finish, self.seed, self.kw = finish, seed, kw
        self.scene = None

    def seg_index(self, t):
        return max(0, bisect.bisect_right(self.ts, t + 1e-9) - 1)

    def seg_at(self, t):
        return self.segs[self.seg_index(t)]

    def track_at(self, t):
        return self.seg_at(t).kw.get('ti', self.ti)

    def G(self, x, t):
        return self.scene.ground(self.track_at(t), x, t)

    def prepare(self, scene, N):
        self.scene = scene
        self.d, self.v, self.ph, self.steps = [0.0] * N, [0.0] * N, [0.0] * N, []
        ph, prev = 0.0, None
        for f in range(N):
            t = f * DT
            s = self.seg_at(t)
            dd = s.dpos(t)
            self.d[f] = dd
            v = (s.dpos(t + DT) - dd) / DT if prev is None else (dd - prev) / DT
            v = 0.0 if s.kw.get('tp') else clamp(v * PXU, -1200.0, 1200.0)
            prev = dd
            self.v[f] = v
            if s.mode in ('gait', 'crawl'):
                g = GAITS[s.kw.get('g', 'walk')] if s.mode == 'gait' else GAITS['crawl']
                sp = abs(v)
                stride = g['stride'] * max(0.35, gait_amp(g, sp))
                old = ph
                ph += sp / stride * 2 * math.pi * DT
                q0 = math.floor((old - math.pi / 2) / math.pi)
                if sp > 8 and math.floor((ph - math.pi / 2) / math.pi) > q0:
                    self.steps.append((t, X(dd), s.kw.get('g', 'crawl'), self.track_at(t)))
            self.ph[f] = ph

    def seg_pose(self, s, f, t):
        u = s.u(t)
        d = s.dpos(t)
        k = s.kw
        p = MODES[s.mode](self, s, f, t, u, d)
        if 'h' in k and s.mode in ('gait', 'idle'):
            p.y -= 4 * k['h'] * u * (1 - u)
        if 'yo' in k:
            p.y += k['yo']
        if 'sc' in k:
            p.sc = lerp(k['sc'][0], k['sc'][1], u)
        if 'al' in k:
            p.al = lerp(k['al'][0], k['al'][1], u)
        if k.get('jit'):
            jitter(p, t, k['jit'])
        p.face = k.get('face', DEFAULT_FACE.get(s.mode, 'n'))
        if 'post' in k:
            k['post'](p, t, u)
        return p

    def pose_at(self, f):
        t = f * DT
        i = self.seg_index(t)
        s = self.segs[i]
        p = self.seg_pose(s, f, t)
        bl = s.kw.get('blend', 0.14)
        if i > 0 and bl > 0 and t - s.t0 < bl:
            pp = self.seg_pose(self.segs[i - 1], f, t)
            if pp.dir == p.dir:
                p = blend(pp, p, smooth((t - s.t0) / bl))
        if not s.kw.get('noclamp'):
            J = fk(p)
            g = self.G(p.x, t)
            m = max(max(J[q][1] for q in BODY), J['head'][1] + J['hry']) + LW * 0.5
            if m > g:
                p.y -= m - g
        return p

    def moving_fast(self, f):
        s = self.seg_at(f * DT)
        return s.kw.get('trail') or abs(self.v[f]) > 230 or s.mode in ('rag', 'roll')


# ---------------------------------------------------------------- particles
class Particles:
    """x += vx*dt; y += vy*dt; vy += gravity*dt; alpha -= decay*dt"""

    def __init__(self, seed=1):
        self.L = []
        self.R = random.Random(seed)

    def emit(self, ti, x, y, n=10, kind='spark', c='#FFFFFF', spd=(80, 320), ang=(0, 360), life=(0.3, 0.8),
             size=(2, 4), g=500.0, drag=0.0, vx0=0.0, vy0=0.0, spin=8.0, floor=None, txt=None, jx=2.0, jy=2.0):
        R = self.R
        cs = c if isinstance(c, list) else [c]
        for _ in range(int(n)):
            an = math.radians(R.uniform(*ang))
            v = R.uniform(*spd)
            life_ = R.uniform(*life)
            ch = txt[R.randrange(len(txt))] if txt else None
            self.L.append([x + R.uniform(-jx, jx), y + R.uniform(-jy, jy), math.cos(an) * v + vx0,
                           math.sin(an) * v + vy0, g, 1.0, 1.0 / life_, R.uniform(*size), kind,
                           cs[R.randrange(len(cs))], R.uniform(0, 6.28), R.uniform(-spin, spin), drag, ti, floor, ch])

    def step(self):
        keep = []
        for p in self.L:
            p[0] += p[2] * DT
            p[1] += p[3] * DT
            p[3] += p[4] * DT
            if p[12]:
                k = max(0.0, 1.0 - p[12] * DT)
                p[2] *= k
                p[3] *= k
            p[5] -= p[6] * DT
            p[10] += p[11] * DT
            fl = p[14]
            if fl is not None and p[1] > fl:
                p[1] = fl
                p[3] *= -0.3
                p[2] *= 0.6
                p[11] *= 0.5
            if p[5] > 0:
                keep.append(p)
        self.L = keep

    def draw(self, cv, ti):
        for p in self.L:
            if p[13] != ti:
                continue
            x, y, vx, vy, a, s, k, c = p[0], p[1], p[2], p[3], p[5], p[7], p[8], p[9]
            if k == 'spark':
                line(cv, x, y, x - vx * 0.022, y - vy * 0.022, c, s, a, add=True)
            elif k == 'ember':
                circ(cv, x, y, s * 2.2, c, a * 0.5, blur=3, add=True)
                circ(cv, x, y, s * 0.7, '#FFFFFF', a * 0.8, add=True)
            elif k == 'smoke':
                circ(cv, x, y, s * (1 + 2.4 * (1 - a)), c, 0.34 * a)
            elif k == 'dust':
                circ(cv, x, y, s * (1 + 1.6 * (1 - a)), c, 0.26 * a)
            elif k == 'fire':
                circ(cv, x, y, s * (0.6 + 0.8 * a), mix('#FFF1A8', '#FF3D00', 1 - a), a * 0.9, add=True)
            elif k == 'debris':
                cv.save()
                cv.translate(x, y)
                cv.rotate(math.degrees(p[10]))
                rect(cv, -s, -s * 0.6, 2 * s, 1.2 * s, c, a)
                cv.restore()
            elif k == 'star':
                star(cv, x, y, s, c, a, p[10])
            elif k == 'sweat':
                circ(cv, x, y, s * 1.8, c, a * 0.45, blur=3, add=True)
                oval(cv, x, y, s * 0.7, s, c, a)
            elif k == 'glyph':
                text(cv, p[15], x, y, s, c, 'sym', a=a, rot=math.degrees(p[10]) * 0.2)
            else:
                circ(cv, x, y, s, c, a, add=True)


# ---------------------------------------------------------------- actor drawing
CHAINS = (('hip', 'knL', 'ftL', 'toL'), ('sh', 'elL', 'haL'), ('hip', 'neck', 'head'),
          ('hip', 'knR', 'ftR', 'toR'), ('sh', 'elR', 'haR'))


def chain_path(J, ks):
    pa = skia.Path()
    pa.moveTo(*J[ks[0]])
    for k in ks[1:]:
        pa.lineTo(*J[k])
    return pa


def head_axes(J):
    hx, hy = J['head']
    s = max(J['sc'], 1e-3)
    fw = ((J['hfw'][0] - hx) / s, (J['hfw'][1] - hy) / s)
    up = ((J['hu'][0] - hx) / s, (J['hu'][1] - hy) / s)
    return fw, up


def draw_face(cv, J, al):
    fc = J['face']
    s = J['sc']
    if J['hry'] < 5:
        return
    fw, up = head_axes(J)
    wc = '#FFFFFF'
    for (ex, ey) in (J['e1'], J['e2']):
        if fc in ('n', 'a', 'w', 'h'):
            if fc == 'h':
                poly(cv, [(ex - fw[0] * 2.6 * s, ey - fw[1] * 2.6 * s), (ex + up[0] * 2.4 * s, ey + up[1] * 2.4 * s),
                          (ex + fw[0] * 2.6 * s, ey + fw[1] * 2.6 * s)], wc, 1.8 * s, al)
            else:
                circ(cv, ex, ey, (3.3 if fc == 'w' else 2.4) * s, wc, al)
        elif fc == 'c':
            line(cv, ex - fw[0] * 2.6 * s, ey - fw[1] * 2.6 * s, ex + fw[0] * 2.6 * s, ey + fw[1] * 2.6 * s, wc, 1.8 * s, al)
        elif fc == 'x':
            for sg in (1, -1):
                line(cv, ex - (fw[0] + sg * up[0]) * 2.2 * s, ey - (fw[1] + sg * up[1]) * 2.2 * s,
                     ex + (fw[0] + sg * up[0]) * 2.2 * s, ey + (fw[1] + sg * up[1]) * 2.2 * s, wc, 1.7 * s, al)
        elif fc == 'd':
            circ(cv, ex, ey, 2.6 * s, wc, al, w=1.3 * s)
    if fc == 'a':
        (x1, y1), (x2, y2) = J['e1'], J['e2']
        line(cv, x1 + up[0] * 5.5 * s - fw[0] * s, y1 + up[1] * 5.5 * s - fw[1] * s,
             x2 + up[0] * 3.2 * s + fw[0] * 2 * s, y2 + up[1] * 3.2 * s + fw[1] * 2 * s, wc, 1.8 * s, al)
    mx, my = J['m']
    if fc == 'w':
        oval(cv, mx, my, 2.2 * s, 2.8 * s, wc, al, w=1.4 * s)
    elif fc == 'h':
        line(cv, mx - fw[0] * 3 * s, my - fw[1] * 3 * s, mx + fw[0] * 2 * s + up[0] * 1.5 * s,
             my + fw[1] * 2 * s + up[1] * 1.5 * s, wc, 1.5 * s, al)


def draw_actor(cv, J, c):
    al = J['al']
    if al <= 0.01:
        return
    w = LW * J['sc']
    far = mix(c, (0, 0, 0), 0.4)
    paths = [chain_path(J, ks) for ks in CHAINS]
    gp = paint(c, 0.4 * al, w + 7, blur=7)
    for pa in paths:
        cv.drawPath(pa, gp)
    pf, pn = paint(far, al, w), paint(c, al, w)
    cv.drawPath(paths[0], pf)
    cv.drawPath(paths[1], pf)
    cv.drawPath(paths[2], pn)
    cv.drawPath(paths[3], pn)
    hx, hy = J['head']
    rx, ry = J['hrx'], J['hry']
    R = skia.Rect.MakeLTRB(hx - rx, hy - ry, hx + rx, hy + ry)
    cv.drawOval(R, paint('#000000', al))
    cv.drawOval(R, paint(c, al, w * 0.8))
    draw_face(cv, J, al)
    cv.drawPath(paths[4], pn)


def draw_trail(cv, hist, c):
    n = len(hist)
    for i, J in enumerate(hist[:-1]):
        if i % 2:
            continue
        a = 0.24 * (i + 1) / n * J['al']
        p = paint(c, a, LW * 0.7 * J['sc'])
        for ks in CHAINS:
            cv.drawPath(chain_path(J, ks), p)
        hx, hy = J['head']
        oval(cv, hx, hy, J['hrx'], J['hry'], c, a, w=LW * 0.6 * J['sc'])


# ---------------------------------------------------------------- scene
class Scene:
    name = 'scene'
    dur = 28.0
    end_t = 26.0
    end_text = ''
    accent = '#FFFFFF'
    labels = []
    colors = []
    pulse_labels = ()

    def __init__(self):
        self.N = int(round(self.dur * FPS))
        self.P = Particles(7)
        self.pops, self.shakes, self.badges, self.sfx, self.beds = [], [], [], [], []
        self.bursts, self.flashes, self.door_open = [], [], {}
        self.actors = self.build()
        self.events()

    # --- authoring helpers
    def pop(self, t, ai, s, c, dx=0.0, dy=0.0, size=46, dur=0.9):
        self.pops.append((t, ai, s, c, dx, dy, size, dur))
        self.snd(t, 'pop', 0.22)

    def shake(self, t, amp):
        self.shakes.append((t, amp))

    def badge(self, t, ti, s, c, sub=None):
        self.badges.append((t, ti, s, c, sub))

    def snd(self, t, name, g=1.0, x=960.0):
        self.sfx.append((t, name, g, x))

    def bed(self, t0, t1, name, g=1.0):
        self.beds.append((t0, t1, name, g))

    def at(self, t, fn):
        self.bursts.append((int(round(t * FPS)), fn))

    def flash(self, t, c, dur=0.35, a=0.8, x=None, y=None, r=260.0, ti=None):
        self.flashes.append((t, c, dur, a, x, y, r, ti))

    # --- hooks for storyboards
    def build(self):
        return []

    def events(self):
        pass

    def ground(self, ti, x, t):
        return TRACKS[ti][1]

    def floor_spans(self, ti, t):
        return [(X0, X1)]

    def back(self, cv, ti, t, f, Js):
        pass

    def front(self, cv, ti, t, f, Js):
        pass

    def extra(self, cv, ai, J, t, f, layer):
        pass

    def emit(self, t, f, Js):
        pass

    # --- base drawing
    def clip_rect(self, ti, t=1e9, ox=0.0):
        top, fl = TRACKS[ti]
        y0 = 0 if ti == 0 else top - 55
        y1 = H if ti == 2 else fl + 55
        # the right margin opens with this track's door; -ox keeps the edge fixed on screen under camera shake
        x1 = W if t >= self.door_open.get(ti, 1e9) else MARGIN_X - ox
        return skia.Rect.MakeLTRB(0, y0, x1, y1)

    def draw_base(self, cv, ti, t):
        top, fl = TRACKS[ti]
        c = self.colors[ti]
        vgrad(cv, X0, fl - 70, X1 - X0, 70, c, 0.0, c, 0.09)
        for a_, b_ in self.floor_spans(ti, t):
            line(cv, a_, fl, b_, fl, c, 9, 0.3, blur=6)
            line(cv, a_, fl, b_, fl, c, 3, 0.9)
        y = fl - 150
        while y < fl - 4:
            line(cv, X0, y, X0, y + 7, '#FFFFFF', 2, 0.28)
            y += 14
        for v in (0, 25, 50, 75, 100):
            x = X(v)
            line(cv, x, fl + 7, x, fl + 13, '#FFFFFF', 2, 0.35)
            text(cv, str(v), x, fl + 24, 15, '#FFFFFF', 'lab', a=0.42)

    def draw_door(self, cv, ti, t):
        top, fl = TRACKS[ti]
        x, w, h = X1, 44.0, 168.0
        c = mix(self.colors[ti], '#FFFFFF', 0.45)
        pulse = 0.75 + 0.25 * math.sin(t * 5 + ti)
        ot = self.door_open.get(ti)
        opened = ot is not None and t >= ot
        k = eout((t - ot) / 0.3) if opened else 0.0
        rect(cv, x - w / 2, fl - h, w, h, c, 0.45 * pulse + 0.4 * k, w=10, blur=9)
        vgrad(cv, x - w / 2 + 3, fl - h + 3, w - 6, h - 3, c, 0.05 + 0.5 * k, c, 0.28 * pulse + 0.5 * k)
        pw = (w - 8) * (1 - 0.85 * k)
        rect(cv, x + w / 2 - 4 - pw, fl - h + 4, pw, h - 4, '#060606', 1.0)
        rect(cv, x + w / 2 - 4 - pw, fl - h + 4, pw, h - 4, c, 0.8, w=2)
        if pw > 10:
            circ(cv, x + w / 2 - 4 - pw + 7, fl - h * 0.48, 3, c, 0.9)
        rect(cv, x - w / 2, fl - h, w, h, c, 0.95, w=4)
        text(cv, 'FINISH', x, fl - h - 12, 14, c, 'lab', a=0.85)

    def draw_labels(self, cv, t):
        for ti, (s, c) in enumerate(self.labels):
            top, fl = TRACKS[ti]
            cy = (top + fl) / 2
            size = 50
            while text_w(s, 'lab', size) > 225:
                size -= 1
            sc, a = 1.0, 1.0
            if ti in self.pulse_labels:
                kk = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.6)
                sc, a = 1 + 0.07 * kk, 0.65 + 0.35 * kk
            text(cv, s, 260, cy, size, c, 'lab', align='r', a=0.55 * a, blur=8, scale=sc)
            wt = text(cv, s, 260, cy, size, c, 'lab', align='r', a=a, scale=sc)
            line(cv, 260 - wt, cy + size * 0.62, 260, cy + size * 0.62, c, 3, 0.5)

    def draw_pops(self, cv, t, Js):
        for i, (t0, ai, s, c, dx, dy, size, dur) in enumerate(self.pops):
            k = t - t0
            nxt = [p[0] for p in self.pops if p[1] == ai and p[4] == dx and p[5] == dy and t0 < p[0] < t0 + dur + 0.22]
            if nxt:
                dur = max(0.05, min(nxt) - t0 - 0.12)
            if not (0 <= k < dur + 0.12 + (0.1 if not nxt else 0.0)):
                continue
            a_ = self.actors[ai]
            top, fl = TRACKS[a_.track_at(t)]
            hx, hy = Js[ai]['head']
            w = text_w(s, 'pop', size)
            x = clamp(hx + dx, 290 + w / 2, X1 + 40 - w / 2)
            y = clamp(hy - 56 + dy - 10 * eout(k / dur), top + size * 0.42 + 4, fl - size * 0.42 - 4)
            sc = 0.3 + 0.7 * back(k / 0.16)
            fd = 0.12 if nxt else 0.22
            al = 1.0 if k < dur else max(0.0, 1 - (k - dur) / fd)
            rot = -5 + 4 * hn(i * 3.3)
            text(cv, s, x, y, size, c, 'pop', a=0.6 * al, rot=rot, scale=sc, blur=9)
            text(cv, s, x, y, size, c, 'pop', a=al, stroke='#000000', sw=9, rot=rot, scale=sc)

    def draw_badges(self, cv, t):
        for (t0, ti, s, c, sub) in self.badges:
            if t < t0:
                continue
            top, fl = TRACKS[ti]
            k = t - t0
            sc = 0.2 + 0.8 * back(k / 0.22)
            cv.save()
            cv.translate(1785, (top + fl) / 2 - 12)
            cv.scale(sc, sc)
            cv.rotate(-6 + 2 * math.sin(t * 3))
            rect(cv, -84, -42, 168, 84, c, 0.55, r=18, blur=14)
            rect(cv, -84, -42, 168, 84, c, 1.0, r=18)
            rect(cv, -84, -42, 168, 84, '#FFFFFF', 0.9, w=3, r=18)
            text(cv, s, 0, 0, 62, '#000000', 'lab')
            if sub:
                text(cv, sub, 0, 64, 28, c, 'pop', stroke='#000000', sw=7)
            cv.restore()

    def draw_flashes(self, cv, t):
        for (t0, c, dur, a, x, y, r, ti) in self.flashes:
            k = (t - t0) / dur
            if 0 <= k < 1 and x is not None:
                radial(cv, x, y, r * (0.6 + 0.6 * eout(k)), c, a * (1 - k))

    def draw_end(self, cv, t):
        """End card over the dimmed, still-animating race: confetti keeps every frame moving."""
        u = t - self.end_t
        s = self.end_text
        rect(cv, 0, 0, W, H, '#000000', 0.8 * eout(min(1.0, u / 0.45)))
        pal = [self.accent, '#FFFFFF'] + list(self.colors)
        for i in range(90):
            sp = 160 + 140 * (hn(i * 3.1) * 0.5 + 0.5)
            y = (hn(i * 7.7) * 0.5 + 0.5) * (H + 60) - 30 + sp * u
            y = (y + 30) % (H + 60) - 30
            x = (hn(i * 5.3) * 0.5 + 0.5) * W + 38 * math.sin(u * (1.3 + 0.9 * (hn(i) * 0.5 + 0.5)) + i)
            ang = u * (240 + 260 * hn(i * 2.3)) + 57 * i
            fw = 14 * abs(math.cos(u * (5 + 3 * hn(i * 4.1)) + i))
            cv.save()
            cv.translate(x, y)
            cv.rotate(ang)
            rect(cv, -max(fw, 2) / 2, -4, max(fw, 2), 8, pal[i % len(pal)], 0.85)
            cv.restore()
        size = 128
        while text_w(s, 'lab', size) > 1500:
            size -= 2
        z = 1.0 + 0.05 * u / 2.0
        text(cv, s, W / 2, H / 2, size, self.accent, 'lab', a=0.45, blur=18, scale=z)
        wt = text(cv, s, W / 2, H / 2, size, '#FFFFFF', 'lab', scale=z)
        ul = eout(min(1.0, u / 0.7)) * wt * z
        line(cv, W / 2 - ul / 2, H / 2 + size * 0.62, W / 2 + ul / 2, H / 2 + size * 0.62, self.accent, 7, 0.9)
        fa = 1 - eout(min(1.0, u / 0.55))
        if fa > 0:
            rect(cv, 0, 0, W, H, '#FFFFFF', fa)


# ---------------------------------------------------------------- render loop
def render(scene, out_path=None, stills=None, still_dir=None, stats_path=None):
    N = scene.N
    for a in scene.actors:
        a.prepare(scene, N)
    for a in scene.actors:  # the finish door bursts open on the frame the winner's body reaches it
        if a.finish is not None:
            for f in range(int((a.finish - 1.0) * FPS), N):
                if extent(fk(a.pose_at(f)))[1] >= X1:
                    scene.door_open[a.track_at(f * DT)] = f * DT
                    break
    first_open = min(scene.door_open.values(), default=1e9)
    sched = {}
    for fr, fn in scene.bursts:
        sched.setdefault(fr, []).append(fn)
    kicks = {}
    for (t, amp) in scene.shakes:
        fr = int(round(t * FPS))
        kicks[fr] = kicks.get(fr, 0.0) + amp
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    proc = None
    if out_path:
        proc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra',
                                 '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                                 '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out_path],
                                stdin=subprocess.PIPE)
    last = N if stills is None else max(stills) + 1
    amp = 0.0
    hist = [[] for _ in scene.actors]
    stats = []
    for f in range(last):
        t = f * DT
        amp = amp * 0.86 + kicks.get(f, 0.0)
        poses = [a.pose_at(f) for a in scene.actors]
        Js = [fk(p) for p in poses]
        for fn in sched.get(f, ()):
            fn(Js)
        scene.emit(t, f, Js)
        scene.P.step()
        for i, J in enumerate(Js):
            hist[i].append(J)
            if len(hist[i]) > 12:
                hist[i].pop(0)
        stats.append([round(extent(J)[1], 1) for J in Js])
        if stills is not None and f not in stills:
            continue
        cv.clear(skia.ColorBLACK)
        ox, oy = amp * hn(f * 1.37), amp * hn(f * 2.11 + 5.0)
        cv.save()
        cv.translate(ox, oy)
        for ti in range(3):
            cv.save()
            cv.clipRect(scene.clip_rect(ti, t, ox))
            scene.draw_base(cv, ti, t)
            scene.back(cv, ti, t, f, Js)
            scene.draw_door(cv, ti, t)
            for i, a in enumerate(scene.actors):
                if a.track_at(t) != ti:
                    continue
                if a.moving_fast(f) and len(hist[i]) > 2:
                    draw_trail(cv, hist[i], a.color)
                scene.extra(cv, i, Js[i], t, f, 'back')
                draw_actor(cv, Js[i], a.color)
                scene.extra(cv, i, Js[i], t, f, 'front')
            scene.front(cv, ti, t, f, Js)
            scene.P.draw(cv, ti)
            cv.restore()
        cv.save()
        if t < first_open:  # nothing enters the right margin before the first finish
            cv.clipRect(skia.Rect.MakeLTRB(-50, -50, MARGIN_X - ox, H + 50))
        scene.draw_flashes(cv, t)
        scene.draw_pops(cv, t, Js)
        cv.restore()
        scene.draw_badges(cv, t)
        cv.restore()
        scene.draw_labels(cv, t)
        if t >= scene.end_t:
            scene.draw_end(cv, t)
        img = surf.makeImageSnapshot()
        if proc:
            proc.stdin.write(img.toarray().tobytes())
        if stills is not None:
            img.save(os.path.join(still_dir, f'{scene.name}_{f:05d}.png'), skia.kPNG)
    if proc:
        proc.stdin.close()
        proc.wait()
    if stats_path:
        steps = [s for a in scene.actors for s in a.steps]
        json.dump({'maxx': stats, 'finish': [a.finish for a in scene.actors],
                   'names': [a.name for a in scene.actors], 'steps': steps}, open(stats_path, 'w'))
    return [s for a in scene.actors for s in a.steps]
