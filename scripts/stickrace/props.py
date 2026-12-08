"""Shared animated props for the stick-race storyboards."""
import math

import skia

from engine import (X, TRACKS, clamp, lerp, smooth, eout, ein2, hn, mix, line, poly, circ, rect, oval, radial,
                    text, star, paint, path_of, head_axes, bolt, vgrad)


def draw_wall(cv, x, fl, h=150.0, w=20.0, ang=0.0, cracks=0.0, stub=None, c='#5d6066'):
    """Concrete wall; pivots around its bottom-right corner (falls forward with ang > 0)."""
    cv.save()
    cv.translate(x + w / 2, fl)
    cv.rotate(ang)
    hh = h if stub is None else stub
    if stub is None:
        rect(cv, -w, -hh, w, hh, c)
    else:
        pts = [(-w, 0), (-w, -hh), (-w * 0.7, -hh - 9), (-w * 0.45, -hh + 2), (-w * 0.2, -hh - 12), (0, -hh - 3), (0, 0)]
        poly(cv, pts, c, close=True)
    yy = -hh + 16
    while yy < -4:
        line(cv, -w, yy, 0, yy, '#45474c', 1.5)
        yy += 18
    rect(cv, -w, -hh, w, hh, '#8d9096', 1.0, w=2)
    if cracks > 0:
        n = int(2 + cracks * 4)
        for i in range(n):
            y0 = -hh * (0.25 + 0.6 * abs(hn(i * 1.7)))
            pts = [(-w, y0)]
            for j in range(1, 5):
                pts.append((-w + j * w / 4, y0 + 9 * hn(i * 5.1 + j)))
            poly(cv, pts, '#111214', 2.0, min(1.0, cracks * 1.5))
    cv.restore()


def dizzy_stars(cv, J, t, a=1.0, c='#FFE14D', n=3):
    hx, hy = J['head']
    for i in range(n):
        an = t * 6.0 + i * 2 * math.pi / n
        x, y = hx + 22 * math.cos(an), hy - 20 + 7 * math.sin(an)
        star(cv, x, y, 6 if math.sin(an) > 0 else 4.5, c, a * (1.0 if math.sin(an) > 0 else 0.6), an)


def draw_laser_grid(cv, xa, xb, fl, t, on=True, broken_t=None):
    tilt = 0.0
    if broken_t is not None and t >= broken_t:
        on = False
        tilt = 14 * eout((t - broken_t) / 0.4)
    for i, x in enumerate((xa, xb)):
        cv.save()
        cv.translate(x, fl)
        cv.rotate(-tilt if i == 0 else tilt * 0.7)
        rect(cv, -4, -104, 8, 104, '#3a3d44')
        rect(cv, -4, -104, 8, 104, '#6b707a', w=1.5)
        circ(cv, 0, -108, 4, '#FF2A2A' if on else '#401010', 1.0)
        if on:
            circ(cv, 0, -108, 9, '#FF2A2A', 0.5, blur=5, add=True)
        cv.restore()
    if on:
        for k, hg in enumerate((42, 66, 90)):
            y = fl - hg
            w = 2.4 + 1.5 * math.sin(t * 25 + k * 1.7)
            line(cv, xa, y, xb, y, '#FF2A2A', w + 9, 0.45, blur=6, add=True)
            line(cv, xa, y, xb, y, '#FF4A4A', w, 0.95, add=True)
            line(cv, xa, y, xb, y, '#FFD0D0', w * 0.35, 0.9)


def draw_rocket(cv, J, t, c, sputter=1.0):
    hx, hy = J['hip']
    cv.save()
    cv.translate(hx, hy + 17)
    cv.rotate(J['rot'] * 0.6)
    L = (34 + 16 * abs(math.sin(t * 31)) + 8 * math.sin(t * 17)) * sputter
    radial(cv, -52, 0, 26 + 10 * sputter, '#FF8A1E', 0.55 * sputter)
    poly(cv, [(-48, -8), (-48 - L, 0), (-48, 8)], '#FF6A00', 0, 0.85 * sputter, add=True)
    poly(cv, [(-48, -5), (-48 - L * 0.6, 0), (-48, 5)], '#FFE08A', 0, 0.9 * sputter, add=True)
    poly(cv, [(-40, -10), (-56, -22), (-30, -10)], mix(c, '#000000', 0.3), close=True)
    poly(cv, [(-40, 10), (-56, 22), (-30, 10)], mix(c, '#000000', 0.3), close=True)
    rect(cv, -48, -10, 80, 20, c, 1.0, r=8)
    poly(cv, [(30, -10), (52, 0), (30, 10)], '#E9D8FF', close=True)
    line(cv, -20, -10, -20, 10, '#FFFFFF', 3, 0.85)
    line(cv, -8, -10, -8, 10, '#FFFFFF', 3, 0.85)
    circ(cv, 12, 0, 5, '#20103A')
    circ(cv, 12, 0, 5, '#FFFFFF', 0.9, w=1.5)
    cv.restore()


def glasses(cv, J, c='#FFFFFF'):
    fw, up = head_axes(J)
    s = J['sc']
    (x1, y1), (x2, y2) = J['e1'], J['e2']
    circ(cv, x1, y1, 3.8 * s, c, J['al'], w=1.6 * s)
    circ(cv, x2, y2, 3.8 * s, c, J['al'], w=1.6 * s)
    line(cv, x1 - fw[0] * 3.8 * s, y1 - fw[1] * 3.8 * s, x1 - fw[0] * 9 * s, y1 - fw[1] * 9 * s, c, 1.6 * s, J['al'])


def propeller_cap(cv, J, t, c):
    fw, up = head_axes(J)
    hx, hy = J['head']
    s, r = J['sc'], J['hry']
    ang = math.degrees(math.atan2(up[0], -up[1]))
    cv.save()
    cv.translate(hx, hy)
    cv.rotate(ang)
    pa = skia.Path()
    pa.addArc(skia.Rect.MakeLTRB(-r - 1, -r - 3, r + 1, r - 1), 180, 180)
    pa.close()
    cv.drawPath(pa, paint(c, J['al']))
    brim = 1 if J['dir'] > 0 else -1
    line(cv, 0, -2, brim * (r + 9), -2, c, 3.5 * s, J['al'])
    line(cv, 0, -r - 2, 0, -r - 9, '#DDDDDD', 2 * s, J['al'])
    half = 13 * s * abs(math.cos(t * 26))
    line(cv, -half, -r - 10, half, -r - 10, '#FFE14D', 3 * s, J['al'])
    cv.restore()


def crown(cv, x, y, t, a=1.0):
    pts = [(-16, 8), (-18, -8), (-8, 0), (0, -12), (8, 0), (18, -8), (16, 8)]
    pts = [(x + px, y + py) for px, py in pts]
    poly(cv, pts, '#FFD700', 0, a * 0.5, blur=8, close=True)
    poly(cv, pts, '#FFD700', 0, a, close=True)
    poly(cv, pts, '#FFF6B0', 1.6, a, close=True)
    for px, cc in ((-8, '#FF2E63'), (0, '#2EC4FF'), (8, '#2EFF8A')):
        circ(cv, x + px, y + 3, 2.4, cc, a)


def piston_ext(t, slams):
    e = 0.0
    for s in slams:
        if s - 0.12 <= t < s:
            e = max(e, ein2((t - (s - 0.12)) / 0.12))
        elif s <= t < s + 0.18:
            e = 1.0
        elif s + 0.18 <= t < s + 0.85:
            e = max(e, 1 - smooth((t - s - 0.18) / 0.67))
    return e


def draw_piston(cv, x, top, fl, t, e, stop=None, w=40.0, warn=0.0):
    bottom = lerp(top + 46, fl, e)
    if stop is not None:
        bottom = min(bottom, stop)
    rect(cv, x - 38, top, 76, 20, '#2c2f35')
    rect(cv, x - 38, top, 76, 20, '#5c626c', w=1.5)
    for i in range(5):
        line(cv, x - 34 + i * 17, top + 20, x - 26 + i * 17, top + 4, '#E8B800', 3, 0.8)
    rect(cv, x - 7, top + 20, 14, bottom - 26 - top - 20, '#8b929c')
    line(cv, x - 3, top + 20, x - 3, bottom - 26, '#d8dde3', 2, 0.6)
    vib = 0.8 * math.sin(t * 60) if e < 0.05 else 0.0
    rect(cv, x - w / 2, bottom - 26 + vib, w, 26, '#5a5f68', r=3)
    rect(cv, x - w / 2, bottom - 26 + vib, w, 26, '#a3aab4', w=2, r=3)
    for i in range(4):
        line(cv, x - w / 2 + 6 + i * 10, bottom - 4 + vib, x - w / 2 + 12 + i * 10, bottom - 22 + vib, '#E8B800', 3, 0.7)
    lc = '#FF2A2A' if (warn > 0 and int(t * 10) % 2 == 0) else '#5a1010'
    circ(cv, x + 30, top + 10, 4, lc)
    if lc == '#FF2A2A':
        circ(cv, x + 30, top + 10, 10, '#FF2A2A', 0.5, blur=5, add=True)
    return bottom


def draw_flames(cv, xs, top, tip_y, t, k=0):
    line(cv, xs[0] - 24, top + 10, xs[-1] + 24, top + 10, '#4a4f58', 8)
    for i, x in enumerate(xs):
        rect(cv, x - 9, top + 10, 18, 16, '#3a3e46')
        rect(cv, x - 9, top + 10, 18, 16, '#7a808a', w=1.5)
        L = tip_y - (top + 26)
        n1 = 1 + 0.08 * math.sin(t * 37 + i * 2 + k) + 0.06 * math.sin(t * 23 + i)
        y0 = top + 26
        for ww, cc, aa, ll in ((30, '#FF2A00', 0.55, 1.0), (20, '#FF8A00', 0.75, 0.86), (10, '#FFE88A', 0.95, 0.62)):
            sway = 5 * math.sin(t * 13 + i * 1.3 + k)
            yy = y0 + L * ll * n1
            pts = [(x - ww / 2, y0), (x + sway - ww * 0.18, yy - 10), (x + sway, yy), (x + sway + ww * 0.18, yy - 10),
                   (x + ww / 2, y0)]
            poly(cv, pts, cc, 0, aa, close=True, add=True)
        radial(cv, x, y0 + L * 0.5, 44, '#FF5A00', 0.28)


def draw_sawblade(cv, x, y, r, ang, a=1.0, clip_y=None):
    if clip_y is not None:
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(x - r - 20, y - r - 20, x + r + 20, clip_y))
    pts = []
    for i in range(24):
        an = ang + i * math.pi / 12
        rr = r if i % 2 == 0 else r * 0.78
        pts.append((x + rr * math.cos(an), y + rr * math.sin(an)))
    poly(cv, pts, '#aab2bc', 0, a, close=True)
    poly(cv, pts, '#e8edf2', 1.5, a, close=True)
    circ(cv, x, y, r * 0.55, '#6c737d', a)
    for i in range(3):
        an = ang * 1.0 + i * 2.094
        line(cv, x + 4 * math.cos(an), y + 4 * math.sin(an), x + r * 0.5 * math.cos(an), y + r * 0.5 * math.sin(an),
             '#3a3f47', 3, a)
    circ(cv, x, y, 4, '#222', a)
    if clip_y is not None:
        cv.restore()


def draw_portal(cv, x, y, rx, ry, t, a=1.0, c1='#00E5FF', c2='#FF7A00'):
    if rx < 0.5 or a <= 0.01:
        return
    oval(cv, x, y, rx, ry, '#000000', a)
    radial(cv, x, y, max(rx, ry) * 1.25, c1, 0.25 * a)
    for i in range(7):
        k = i / 6.0
        an = t * (260 + 70 * i) * (1 if i % 2 else -1)
        cc = c1 if i % 2 else c2
        rr = skia.Rect.MakeLTRB(x - rx * (1 - 0.1 * k), y - ry * (1 - 0.1 * k), x + rx * (1 - 0.1 * k), y + ry * (1 - 0.1 * k))
        pa = skia.Path()
        pa.addArc(rr, an % 360, 150 + 50 * math.sin(t * 3 + i))
        cv.drawPath(pa, paint(cc, 0.45 * a, 7 - 0.6 * i, blur=4, add=True))
        cv.drawPath(pa, paint(cc, 0.9 * a, 2.5, add=True))
    oval(cv, x, y, rx * 0.45, ry * 0.45, '#FFFFFF', 0.25 * a, blur=6, add=True)


def draw_mine(cv, x, fl, t, phase=0.0, defused=None, squash=0.0, a=1.0):
    h = 9 * (1 - squash)
    pa = skia.Path()
    pa.addArc(skia.Rect.MakeLTRB(x - 11, fl - 2 * h, x + 11, fl), 180, 180)
    pa.close()
    cv.drawPath(pa, paint('#4a4e56', a))
    cv.drawPath(pa, paint('#8a9099', a, 1.5))
    line(cv, x - 14, fl - 1, x + 14, fl - 1, '#2a2d33', 3, a)
    if defused is not None and t >= defused:
        circ(cv, x, fl - h - 2, 3, '#2EFF8A', a)
        circ(cv, x, fl - h - 2, 8, '#2EFF8A', 0.4 * a, blur=4, add=True)
    else:
        on = (t * 1.25 + phase) % 1.0 < 0.35
        circ(cv, x, fl - h - 2, 3, '#FF2A2A' if on else '#5a1010', a)
        if on:
            circ(cv, x, fl - h - 2, 10, '#FF2A2A', 0.55 * a, blur=5, add=True)


def hp_bar(cv, J, top, hp, c, t, crit=False):
    hx, hy = J['head']
    y = max(top + 10, hy - J['hry'] - 26)
    x = hx - 36
    rect(cv, x - 2, y - 2, 76, 13, '#000000', 0.85, r=3)
    rect(cv, x, y, 72, 9, '#2a2a2a', r=2)
    fr = clamp(hp / 100.0)
    cc = c
    if crit or fr < 0.12:
        cc = '#FF1744' if int(t * 8) % 2 == 0 else '#FFFFFF'
    if fr > 0:
        rect(cv, x, y, 72 * fr, 9, cc, r=2)
        rect(cv, x, y, 72 * fr, 9, cc, 0.5, blur=5)
    rect(cv, x, y, 72, 9, '#FFFFFF', 0.6, w=1.2, r=2)
    text(cv, str(int(round(hp))), x + 84, y + 4.5, 15, '#FFFFFF', 'lab', a=0.9)


def banana(cv, x, y, rot=0.0, a=1.0):
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    pa = skia.Path()
    pa.moveTo(-16, 0)
    pa.quadTo(0, -10, 16, -2)
    pa.quadTo(4, -4, -16, 0)
    cv.drawPath(pa, paint('#FFE135', a))
    for sx in (-1, 1):
        line(cv, 0, -4, sx * 14, -9, '#FFE135', 4, a)
    line(cv, 15, -2, 19, -4, '#6b4a1a', 2.5, a)
    cv.restore()


def sack(cv, x, y, a=1.0, rot=0.0):
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    pa = skia.Path()
    pa.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-20, -15, 20, 15), 12, 12))
    cv.drawPath(pa, paint('#8a6a3c', a))
    cv.drawPath(pa, paint('#c49a5a', a, 2))
    line(cv, -6, -15, 6, -15, '#5a4220', 4, a)
    text(cv, '$', 0, 2, 16, '#3a2a10', 'sym', a=a)
    cv.restore()


def pickaxe(cv, J, a=1.0):
    ex, ey = J['elR']
    hx, hy = J['haR']
    dx, dy = hx - ex, hy - ey
    L = math.hypot(dx, dy) or 1.0
    dx, dy = dx / L, dy / L
    tx, ty = hx + dx * 40, hy + dy * 40
    line(cv, hx - dx * 8, hy - dy * 8, tx, ty, '#8a5a2a', 4, a)
    nx, ny = -dy, dx
    pa = skia.Path()
    pa.moveTo(tx + nx * 16, ty + ny * 16)
    pa.quadTo(tx + dx * 6, ty + dy * 6, tx - nx * 16, ty - ny * 16)
    cv.drawPath(pa, paint('#c9d1da', a, 4.5))
    return tx - nx * 16, ty - ny * 16
