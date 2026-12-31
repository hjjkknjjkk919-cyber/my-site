"""s2d09 «Кино в полосках»: на листе мешанина полос, но если двигать поверх него решётку, картинка оживает. Настоящий приём (омброцинема, 1896): лист собран из 5 кадров, решётка с щелями показывает их по очереди.
Три спрятанных кино: крутится шестерня из шестиугольника, прыгает мяч, летит птица.
python3 s9_slit.py sim | sheet | render"""
import math
import cv2
import numpy as np
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, W, MX, WHITE, RED, YELLOW, Fast, Rec, Log, main, segs, hues, io, dot, say, line

SPEC = dict(tag="s9_slit", idea="решётка оживляет полосы (омброцинема); слова пользователя «линии»")
P_ = 5; SW = 4; X0, X1, Y0, Y1 = 780, 1884, 62, 902; WW, HH = X1 - X0, Y1 - Y0; ONE = 6.4; IN0, IN1 = 1.5, 2.6; V = 36.0; YEL = (255, 219, 71); BG = [np.array(c, float) for c in ((14, 18, 40), (8, 30, 30), (30, 14, 40))]; BAR = np.array([40, 44, 58], np.float32); FG = [np.array(c, float) for c in ((255, 196, 60), (255, 112, 74), (110, 214, 255))]


def poly_(m, P): cv2.fillPoly(m, [np.round(np.asarray(P, float) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
def disc_(m, x, y, r, v=255): cv2.circle(m, (round(x * 16), round(y * 16)), round(r * 16), v, -1, cv2.LINE_AA, 4)


def gear(q):
    m = np.zeros((HH, WW), np.uint8); cx, cy = WW / 2, HH / 2
    for x, y, r, n, d in ((cx - 170, cy + 40, 250, 12, 1), (cx + 246, cy - 150, 166.7, 8, -1)):
        a0 = d * q / P_ * 2 * math.pi / n + (math.pi / n * .9 if d < 0 else 0); z = []
        for k in range(n): b = a0 + 2 * math.pi * k / n; w = 2 * math.pi / n; z += [(x + rr * math.cos(b + f * w), y + rr * math.sin(b + f * w)) for rr, f in ((r - 26, -.30), (r + 26, -.17), (r + 26, .17), (r - 26, .30))]
        poly_(m, z); h = [(x + .52 * r * math.cos(a0 * 1.0 + math.pi / 3 * k), y + .52 * r * math.sin(a0 * 1.0 + math.pi / 3 * k)) for k in range(6)] if n == 12 else None
        if h: g = np.zeros_like(m); poly_(g, [(x + .56 * r * math.cos(a0 + math.pi / 6 * 0 + math.pi / 3 * k), y + .56 * r * math.sin(a0 + math.pi / 3 * k)) for k in range(6)]); m = np.where(g > 0, (m.astype(int) * (255 - g) // 255).astype(np.uint8), m)
        disc_(m, x, y, r * .20)
        if n == 8: [disc_(m, x + .56 * r * math.cos(a0 + math.pi / 4 * k), y + .56 * r * math.sin(a0 + math.pi / 4 * k), r * .13, 0) for k in range(8)]
    return m


def ball(q):
    m = np.zeros((HH, WW), np.uint8); u = q / P_; fl = HH - 70
    for x, r, o, h in ((250, 96, 0.0, 560), (WW / 2 + 10, 70, .5, 440), (WW - 230, 96, 0.0, 560)):
        v = (u + o) % 1; y = 4 * v * (1 - v) * h; s = 1 - .30 * max(0.0, 1 - y / 70); a = np.linspace(0, 2 * np.pi, 80); poly_(m, np.stack([x + r / s ** .7 * np.cos(a), fl - y - r * s + r * s * np.sin(a)], 1)); b = v * math.pi
        for k in (0, 1): c, d = math.cos(b + k * math.pi / 2), math.sin(b + k * math.pi / 2); cv2.line(m, (int(x - c * r * 1.2), int(fl - y - r * s - d * r * s * 1.2)), (int(x + c * r * 1.2), int(fl - y - r * s + d * r * s * 1.2)), 0, 15, cv2.LINE_AA)
    cv2.rectangle(m, (30, fl + 12), (WW - 30, fl + 40), 255, -1); return m


def bird(q):
    m = np.zeros((HH, WW), np.uint8)
    for x, y, k, o in ((WW * .54, HH * .60, 1.0, 0.0), (WW * .23, HH * .27, .52, .33), (WW * .84, HH * .25, .46, .66)):
        u = 2 * math.pi * (q / P_ + o); lift = math.cos(u); tip = math.cos(u - .9); y = y - 26 * k * math.sin(u); B = lambda pts: poly_(m, [(x + a * k, y + b * k) for a, b in pts])
        B([(-190, 6), (-110, -26), (20, -44), (120, -40), (176, -16), (236, 2), (176, 14), (110, 34), (0, 46), (-110, 26), (-250, 60), (-262, 10), (-250, -16)]); disc_(m, x + 142 * k, y - 14 * k, 40 * k)
        for z in (1, .80): s0, e0, w0 = (-76, -14), (-70 - 20 * z, -190 * lift * z), (-150 - 40 * z, -190 * lift * z - 170 * tip * z); B([(84, -20), (60, e0[1] * 1.0 - 34 * z), (w0[0] + 60, w0[1] - 14), (w0[0] - 60, w0[1] + 6), (e0[0] - 66, e0[1] + 40), (-110, 14)])
        disc_(m, x + 156 * k, y - 22 * k, 7 * k, 0)
    return m


def sim():
    F = int((3 * ONE) * FPS); rec = Rec(); L = Log(); [rec.shot(cnt=min(3, 1 + int(f / FPS / ONE)) if f / FPS % ONE > IN1 - .3 else int(f / FPS / ONE)) for f in range(F)]
    for k in range(3): L(k * ONE, 0, MX, 1, k); L(k * ONE + IN0, 1, X0, 1, k); [L(k * ONE + IN1 + j * SW / V, 2, X0 + (j * 97) % WW, 1, j % P_) for j in range(int((ONE - IN1) * V / SW))]
    rec.save(21, ev=L.arr())


class Scene(Fast):
    NO = 21; ROWS = [[("THESE LINES", WHITE)], [("HIDE A MOVIE.", YEL)], [("SLIDE THE GRID", WHITE)], [("AND WATCH.", RED)]]; LABEL = "MOVIES FOUND"; SIZE = 82; EVERY = 1

    def setup(s):
        s.I = []; ph = (np.arange(WW) // SW) % P_
        for g, b, c in zip((gear, ball, bird), BG, FG): M = np.stack([g(q) for q in range(P_)]).astype(np.float32) / 255; m = M[ph, :, np.arange(WW)].T[..., None]; s.I.append((b * (1 - m) + c * m).astype(np.float32))
        s.last(2 * ONE + IN1, "LINES CAN MOVE!"); s.x = np.arange(WW)

    def draw(s, f, i, t):
        k = min(2, int(t / ONE)); u = t - k * ONE; a = float(io(u / .16)); im = s.I[k]; off = V * max(0.0, u - IN0) ; edge = X0 + WW * 1.02 * float(io((u - IN0) / (IN1 - IN0))) if u > IN0 else -1.0;
        p = ((s.x + .5 - off) / SW) % P_; w = np.clip(np.minimum(p, 1.0 - p) * SW + .5, 0, 1); w = np.where(p < 1, w, np.clip((p - P_) * SW + .5, 0, 1)); g = np.where(s.x + X0 < edge, w, 1.0).astype(np.float32)[None, :, None]
        f[Y0:Y1, X0:X1] = (im * g + BAR * (1 - g)) * a
        if IN0 < u < IN1 + .1: x = min(X1, edge); line(f, [(x, Y0 - 14), (x, Y1 + 14)], 10, WHITE); dot(f, x, Y0 - 14, 15, WHITE); dot(f, x, Y1 + 14, 15, WHITE)
        for y in (Y0, Y1): line(f, [(X0, y), (X1, y)], 5, FG[k] * .8, a)
        say(f, "JUST STRIPES?" if u < IN0 + .3 else ("TWO GEARS!", "JUMPING BALLS!", "FLYING BIRDS!")[k], MX, 984, 60, WHITE if u < IN0 + .3 else YELLOW, a if u < IN0 + .3 else float(np.clip((u - IN1 - .2) / .2, 0, 1)))


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
