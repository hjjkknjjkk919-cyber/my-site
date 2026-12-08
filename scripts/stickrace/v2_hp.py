"""video_2_hp.mp4 — 100 HP / 50 HP / 1 HP. Winner: 1 HP. 27.0 s, 1620 frames."""
import math

import skia

from engine import (Scene, Actor, S, X, TRACKS, clamp, lerp, smooth, eout, ein2, hn, mix, line, poly, circ, rect,
                    radial, text)
from props import (draw_wall, dizzy_stars, piston_ext, draw_piston, draw_flames, draw_sawblade, hp_bar, banana)

C = ['#00E676', '#2979FF', '#FF1744']
RED = '#FF3B3B'
PIST = X(15)
FLAMES = [X(28), X(30.5), X(33)]
LASERS = [X(46), X(49), X(52)]
BLADES = [X(46), X(48.5), X(51)]
PRESS = X(40)
WALL80 = X(80)
BAN = X(94)
SLAMS = [[0.0] + [1.6 + 1.6 * k for k in range(16)], [1.35 + 1.6 * k for k in range(16)],
         [0.15 + 1.6 * k for k in range(16)]]
HP0 = [(0.0, 0.08, 80), (4.6, 6.6, 45), (10.1, 11.6, 35), (18.5, 18.8, 5), (23.62, 23.8, 0)]
HP1 = [(9.5, 9.7, 20), (11.2, 11.35, 0)]
ZAPS0 = (10.14, 10.86, 11.57)


def hp_at(start, keys, t):
    v = start
    for a, b, ve in keys:
        if t <= a:
            break
        if t >= b:
            v = ve
        else:
            v = lerp(v, ve, (t - a) / (b - a))
            break
    return v


class HP(Scene):
    name = 'video_2_hp'
    dur = 27.0
    end_t = 25.0
    end_text = 'SKILL ISSUE.'
    accent = C[2]
    colors = C
    labels = [('100 HP', C[0]), ('50 HP', C[1]), ('1 HP', C[2])]
    pulse_labels = (2,)

    def build(self):
        a0 = Actor('100 HP', 0, C[0], [
            S(0, 0.3, 'idle', 15, v='squash', face='a'),
            S(0.3, 3.5, 'gait', 15, 24, g='strut', v0=2, v1=3, face='h'),
            S(3.5, 8.0, 'gait', 24, 37, g='march', face='a'),
            S(8.0, 13.0, 'gait', 37, 58, g='march', face='a'),
            S(13.0, 18.0, 'gait', 58, 74.0, g='march', face='a'),
            S(18.0, 18.5, 'gait', 74.0, 74.9, g='headbutt', v0=3.2, v1=2.5, face='a'),
            S(18.5, 18.8, 'idle', 74.9, v='daze', face='x'),
            S(18.8, 22.5, 'gait', 74.9, 92.5, g='limp', face='d'),
            S(22.5, 23.0, 'gait', 92.5, 94, g='walk', v0=4, v1=2.5, arms=(-25, 20, 62, 4), face='h'),
            S(23.0, 23.65, 'rag', 94, 94.6, h=55, r0=0, r1=-270, fl=0.5, face='w'),
            S(23.65, 28, 'lie', 94.6, rot=-270, face='x'),
        ], seed=0.4)
        a1 = Actor('50 HP', 1, C[1], [
            S(0, 1.0, 'gait', 2, 10.4, g='sprint', v0=10, v1=8, face='a'),
            S(1.0, 1.35, 'gait', 10.4, 12.0, g='skid', v0=8, v1=0, face='w'),
            S(1.35, 4.0, 'idle', 12.0, v='watch'),
            S(4.0, 5.6, 'gait', 12.0, 23.7, g='sprint', v0=3, v1=8.5, face='a'),
            S(5.6, 7.1, 'gait', 23.7, 34.0, g='duck', v0=8.5, v1=7, face='w'),
            S(7.1, 9.2, 'gait', 34.0, 42.5, g='run', v0=7, v1=2.5, face='a'),
            S(9.2, 9.5, 'gait', 42.5, 44.9, g='sprint', v0=4, v1=10, face='a'),
            S(9.5, 9.8, 'rag', 44.9, 43.6, 'o', h=14, r0=0, r1=-20, fl=0.5, face='x', blend=0.04),
            S(9.8, 10.5, 'gait', 43.6, 40, g='run', v0=-7, v1=0, dir=-1, face='w'),
            S(10.5, 11.2, 'idle', 40, v='tremble', dir=-1, face='w'),
            S(11.2, 28, 'flat', 40, face='x', blend=0.03),
        ], seed=1.3)
        a2 = Actor('1 HP', 2, C[2], [
            S(0, 0.7, 'jump', 11, 6, 'o2', h=50, face='w'),
            S(0.7, 1.2, 'gait', 6, 4, g='tremble', v0=-5, v1=0, face='w'),
            S(1.2, 3.5, 'gait', 4, 13, g='tremble', v0=0, v1=2, face='w'),
            S(3.5, 4.55, 'idle', 13, v='tremble', face='w'),
            S(4.55, 4.85, 'rag', 13, 17.5, h=16, r0=0, r1=84, fl=0.2, face='w'),
            S(4.85, 8.0, 'crawl', 17.5, 34, face='w'),
            S(8.0, 8.4, 'getup', 34, frm='prone', face='w'),
            S(8.4, 13.0, 'gait', 34, 43.5, g='tiptoe', face='w'),
            S(13.0, 14.2, 'gait', 43.5, 44.8, 'o', g='tiptoe', face='w'),
            S(14.2, 14.4, 'idle', 44.8, v='tremble', face='w'),
            S(14.4, 16.0, 'rag', 44.8, 53.3, 's', h=105, r0=0, r1=360, fl=1.0, face='w', trail=1),
            S(16.0, 16.3, 'idle', 53.3, v='tremble', face='w'),
            S(16.3, 18.0, 'gait', 53.3, 66, g='shaky', v0=2, v1=5, face='w'),
            S(18.0, 22.5, 'gait', 66, 88.5, g='shaky', face='w'),
            S(22.5, 24.8, 'gait', 88.5, 96.0, g='shaky', v0=5, v1=3, face='w'),
            S(24.8, 25.5, 'gait', 96.0, 101, g='run', v0=3, v1=0, face='h'),
            S(25.5, 28, 'idle', 101, v='cheer', face='h'),
        ], finish=24.8, seed=2.6)
        return [a0, a1, a2]

    def floor_spans(self, ti, t):
        return [(300.0, 1600.0)]

    # ------------------------------------------------------------ events
    def events(self):
        P = self.P
        self.door_open = {2: 24.8}
        for t, ai, s, c, dx, dy, sz in (
                (0.06, 0, '-20 HP', RED, 74, 40, 40), (0.25, 0, 'EASY', C[0], 0, 0, 46),
                (1.38, 1, 'CLOSE!', C[1], 0, 0, 46), (4.9, 0, 'TANKING IT', C[0], 0, 0, 46),
                (5.3, 0, '-35 HP', RED, 74, 40, 40), (9.52, 1, '-30 HP', RED, 74, 40, 40),
                (10.2, 0, '-10 HP', RED, 74, 40, 40), (11.22, 1, '-20 HP • WASTED', RED, 0, 0, 44),
                (16.05, 2, 'HOW?!', C[2], 0, 0, 50), (18.52, 0, '-30 HP', RED, 74, 40, 40),
                (23.7, 0, '-999 HP', RED, 74, 40, 40), (24.0, 0, 'KO', '#FFD400', 0, 0, 58)):
            self.pop(t, ai, s, c, dx, dy, sz)
        self.badge(24.8, 2, '1ST', '#FFC400', sub='SURVIVED')
        for t, a in ((0.0, 18), (0.15, 4), (1.35, 6), (4.55, 3), (5.2, 4), (9.5, 9), (10.14, 3), (10.86, 3),
                     (11.57, 3), (11.2, 20), (14.25, 8), (16.0, 4), (18.5, 22), (23.65, 12), (24.8, 9)):
            self.shake(t, a)
        fl0, fl1, fl2 = TRACKS[0][1], TRACKS[1][1], TRACKS[2][1]
        self.flash(0.0, '#FFFFFF', 0.3, 0.7, PIST, fl0 - 120, 120)
        self.flash(9.5, '#FF2A2A', 0.35, 0.9, LASERS[0], fl1 - 70, 170)
        self.flash(11.2, '#FFFFFF', 0.3, 0.5, PRESS, fl1 - 20, 160)
        self.flash(18.5, '#FFFFFF', 0.35, 0.8, WALL80, fl0 - 90, 200)
        self.flash(24.8, '#FFD54A', 0.5, 0.6, X(100), fl2 - 80, 260)
        for t, n, g, x in ((0.0, 'sub', 1.0, 960), (0.0, 'clank', 1.0, PIST), (0.05, 'bonk', 0.5, PIST),
                           (1.0, 'scrape', 0.5, X(11)), (5.2, 'zap_s', 0.45, X(30)),
                           (9.5, 'zap', 0.9, LASERS[0]), (11.2, 'press', 1.0, PRESS), (11.24, 'squish', 0.8, PRESS),
                           (14.25, 'clank', 0.7, BLADES[1]), (14.45, 'whoosh', 0.6, X(47)), (16.0, 'land', 0.5, X(53)),
                           (18.5, 'crash', 1.0, WALL80), (18.5, 'boom_s', 0.5, WALL80), (23.0, 'squeak', 0.8, BAN),
                           (23.05, 'whoosh', 0.4, BAN), (23.65, 'thud', 0.9, X(95)), (24.0, 'ding', 0.8, X(95)),
                           (24.78, 'crash', 0.6, X(100)), (24.8, 'victory', 1.0, 960), (24.1, 'riser', 0.55, 960),
                           (25.0, 'hit', 0.9, 960)):
            self.snd(t, n, g, x)
        for t in ZAPS0:
            self.snd(t, 'zap_s', 0.6, X(48))
        for ti, sl in enumerate(SLAMS):
            for s_ in sl:
                if 0.1 < s_ < 25.0:
                    self.snd(s_, 'piston', 0.75 if (ti == 1 and s_ < 1.4) or (ti == 2 and s_ < 0.2) else 0.16, PIST)
        t = 0.0
        while t < 25.0:
            self.snd(t, 'heart', 0.22 + 0.1 * (t > 13.5 and t < 16.5), X(40))
            t += 0.62
        for t0, t1, n, g in ((0.0, 25.0, 'flame', 0.22), (0.0, 25.0, 'hum', 0.14), (4.6, 6.6, 'sizzle', 0.35),
                             (14.25, 25.0, 'saw', 0.18)):
            self.bed(t0, t1, n, g)

        self.at(0.0, lambda J: (P.emit(0, PIST, J[0]['head'][1] - 14, 26, 'spark', ['#FFE14D', '#FFFFFF'],
                                       spd=(150, 450), ang=(-170, -10), life=(0.2, 0.5), size=(2, 3), g=500, jx=18),
                                P.emit(0, PIST, J[0]['head'][1] - 14, 4, 'star', '#FFE14D', spd=(60, 150),
                                       ang=(-160, -20), life=(0.4, 0.7), size=(5, 7), g=200)))
        self.at(0.15, lambda J: P.emit(2, PIST, fl2 - 4, 16, 'dust', '#8a8a8a', spd=(40, 200), ang=(-180, 0),
                                       life=(0.4, 0.8), size=(5, 10), g=-10, drag=2, jx=16))
        self.at(1.35, lambda J: P.emit(1, PIST, fl1 - 4, 18, 'dust', '#8a8a8a', spd=(40, 220), ang=(-180, 0),
                                       life=(0.4, 0.8), size=(5, 10), g=-10, drag=2, jx=16))
        self.at(9.5, lambda J: P.emit(1, LASERS[0], J[1]['neck'][1], 40, 'spark', ['#FF2A2A', '#FFFFFF'],
                                      spd=(150, 500), ang=(100, 260), life=(0.2, 0.5), size=(2, 3), g=300, jy=30))
        for tz in ZAPS0:
            self.at(tz, lambda J: P.emit(0, J[0]['neck'][0], J[0]['neck'][1], 22, 'spark', ['#FF2A2A', '#FFFFFF'],
                                         spd=(120, 400), ang=(0, 360), life=(0.15, 0.4), size=(2, 3), g=300, jy=30))
        self.at(11.2, lambda J: (P.emit(1, PRESS, fl1 - 8, 30, 'dust', '#8a8a8a', spd=(60, 300), ang=(-180, 0),
                                        life=(0.5, 1.0), size=(6, 12), g=-10, drag=2, jx=30),
                                 P.emit(1, PRESS, fl1 - 10, 12, 'debris', '#6a6f78', spd=(100, 300), ang=(-170, -10),
                                        life=(0.5, 0.9), size=(2, 4), g=800, floor=fl1 - 3)))
        for i, bx in enumerate(BLADES):
            self.at(14.25 + 0.06 * i + 0.2, lambda J, bx=bx: P.emit(2, bx, fl2 - 4, 22, 'spark',
                                                                     ['#FFD27A', '#FFFFFF'], spd=(150, 480),
                                                                     ang=(-170, -10), life=(0.2, 0.5), size=(2, 3),
                                                                     g=600))
        self.at(16.0, lambda J: P.emit(2, X(53.3), fl2 - 4, 12, 'dust', '#8a8a8a', spd=(40, 150), ang=(-180, 0),
                                       life=(0.4, 0.8), size=(5, 9), g=-10, drag=2))
        self.at(18.5, lambda J: (P.emit(0, WALL80 - 6, fl0 - 90, 54, 'debris', ['#6d7076', '#55585e', '#8a8d93'],
                                        spd=(200, 600), ang=(-80, 40), life=(0.8, 1.5), size=(3, 7), g=900,
                                        floor=fl0 - 3, jy=50),
                                 P.emit(0, WALL80, fl0 - 80, 24, 'dust', '#8a8a8a', spd=(30, 160), ang=(-180, 0),
                                        life=(0.7, 1.3), size=(7, 13), g=-20, drag=1.5, jy=50),
                                 P.emit(0, WALL80 - 10, fl0 - 110, 18, 'spark', '#FFE14D', spd=(150, 400),
                                        ang=(120, 240), life=(0.2, 0.4), size=(2, 3), g=300)))
        self.at(23.65, lambda J: P.emit(0, X(95), fl0 - 4, 18, 'dust', '#8a8a8a', spd=(40, 180), ang=(-180, 0),
                                        life=(0.5, 0.9), size=(5, 10), g=-10, drag=2, jx=30))
        self.at(24.78, lambda J: P.emit(2, X(100), fl2 - 80, 40, 'debris', ['#FFFFFF', '#FFD54A', '#FF1744'],
                                        spd=(150, 520), ang=(-80, 60), life=(0.6, 1.2), size=(3, 6), g=700,
                                        floor=fl2 - 3, jy=50))
        self.at(24.82, lambda J: P.emit(2, 1785, TRACKS[2][0] + 70, 70, 'debris',
                                        ['#FF1744', '#00E676', '#2979FF', '#FFD54A', '#FFFFFF'], spd=(150, 420),
                                        ang=(-170, -10), life=(1.0, 1.6), size=(3, 5), g=500, spin=12, jx=60))

    # ------------------------------------------------------------ continuous emitters
    def emit(self, t, f, Js):
        P = self.P
        for ti in range(3):
            top, fl = TRACKS[ti]
            if f % 3 == ti:
                x = FLAMES[f % 3] + 8 * hn(f)
                P.emit(ti, x, top + 30 + (fl - 116 - top) * abs(hn(f * 0.37)), 1, 'ember', '#FFB040',
                       spd=(20, 90), ang=(60, 120), life=(0.3, 0.6), size=(1.5, 2.5), g=60)
            if f % 30 == ti * 9:
                P.emit(ti, X(100) + 14 * hn(f + ti), fl - 30 - 120 * abs(hn(f * 0.7 + ti)), 1, 'ember',
                       mix(C[ti], '#FFFFFF', 0.4), spd=(5, 25), ang=(-120, -60), life=(0.8, 1.3), size=(1.5, 2.5),
                       g=-10)
        if 4.6 <= t < 9.5:
            hx, hy = Js[0]['head']
            if f % 3 == 0:
                P.emit(0, hx, hy - 10, 1, 'smoke', '#1c1c1c', spd=(20, 60), ang=(-120, -60), life=(0.7, 1.2),
                       size=(5, 8), g=-40)
            if f % 4 == 0 and t < 6.8:
                P.emit(0, hx, hy, 2, 'ember', '#FF8A1E', spd=(40, 120), ang=(-160, -20), life=(0.2, 0.5),
                       size=(1.5, 2.5), g=-50)
        if 1.0 <= t < 1.35:
            fx, fy = Js[1]['ftR']
            P.emit(1, fx, TRACKS[1][1] - 3, 2, 'dust', '#9a9a9a', spd=(30, 120), ang=(-170, -120), life=(0.3, 0.6),
                   size=(4, 7), g=-10, drag=2)
        if t >= 11.3 and f % 8 == 0:
            P.emit(1, PRESS + 18 * hn(f), TRACKS[1][1] - 10, 1, 'smoke', '#8a8a8a', spd=(10, 40), ang=(-110, -70),
                   life=(1.2, 2.0), size=(4, 7), g=-20)
        if t >= 14.45:
            for i, bx in enumerate(BLADES):
                if f % 2 == i % 2:
                    P.emit(2, bx - 14, TRACKS[2][1] - 2, 1, 'spark', ['#FFD27A', '#FFFFFF'], spd=(150, 350),
                           ang=(190, 240), life=(0.1, 0.3), size=(1.5, 2.5), g=600)
        if t < 25.0 and f % 14 == 0:
            hx, hy = Js[2]['head']
            P.emit(2, hx - 8, hy - 6, 1, 'sweat', '#9FE8FF', spd=(40, 90), ang=(-150, -110), life=(0.4, 0.7),
                   size=(2, 3), g=500)
        if t >= 24.0 and f % 12 == 0:
            hx, hy = Js[0]['head']
            P.emit(0, hx, hy - 12, 1, 'smoke', '#6a6a6a', spd=(10, 40), ang=(-110, -70), life=(0.8, 1.2),
                   size=(3, 6), g=-30)

    # ------------------------------------------------------------ props
    def back(self, cv, ti, t, f, Js):
        top, fl = TRACKS[ti]
        # 15: piston press
        e = piston_ext(t, SLAMS[ti])
        stop = None
        if ti == 0 and t < 0.9:
            stop = Js[0]['head'][1] - Js[0]['hry'] - 3
        nxt = min([s_ for s_ in SLAMS[ti] if s_ > t] or [99])
        draw_piston(cv, PIST, top, fl, t, e, stop=stop, warn=1.0 if nxt - t < 0.4 else 0.0)
        # 30: overhead flamethrowers
        draw_flames(cv, FLAMES, top, fl - 86, t, k=ti)
        # 45: laser corridor / triple drop sawblades
        if ti < 2:
            hits = ZAPS0 if ti == 0 else (9.5,)
            for i, x in enumerate(LASERS):
                hit = (ti == 0 and abs(t - ZAPS0[i]) < 0.08) or (ti == 1 and i == 0 and abs(t - 9.5) < 0.08)
                rect(cv, x - 8, top + 2, 16, 12, '#3a3e46')
                rect(cv, x - 8, fl - 6, 16, 6, '#3a3e46')
                w = 2.6 + 1.6 * math.sin(t * 25 + i * 1.3) + (5 if hit else 0)
                line(cv, x, top + 14, x, fl - 6, '#FF2A2A', w + 10, 0.4, blur=7, add=True)
                line(cv, x, top + 14, x, fl - 6, '#FF4040', w, 0.95, add=True)
                line(cv, x, top + 14, x, fl - 6, '#FFFFFF' if hit else '#FFC8C8', w * 0.35, 0.9)
        else:
            circ(cv, X(45) + 8, fl - 3, 3, '#8a8f98')
            for i, bx in enumerate(BLADES):
                td = 14.25 + 0.06 * i
                hang = top + 42 + 3 * math.sin(t * 2 + i)
                y = hang if t < td else lerp(hang, fl - 4, ein2((t - td) / 0.2))
                if t < td + 0.2:
                    line(cv, bx, top, bx, y, '#6a6f78', 2)
                draw_sawblade(cv, bx, y, 21, 12.0 * t + i, clip_y=fl if t >= td + 0.15 else None)
        # 40: secondary ceiling press (middle)
        if ti == 1:
            if t < 11.05:
                yb = top + 40
            elif t < 11.2:
                yb = lerp(top + 40, fl - 12, ein2((t - 11.05) / 0.15))
            elif t < 12.5:
                yb = fl - 12
            else:
                yb = lerp(fl - 12, top + 40, smooth((t - 12.5) / 1.0))
            line(cv, PRESS - 22, top, PRESS - 22, yb - 30, '#7a808a', 4)
            line(cv, PRESS + 22, top, PRESS + 22, yb - 30, '#7a808a', 4)
            rect(cv, PRESS - 36, yb - 30, 72, 30, '#4a4f58', r=3)
            for k in range(6):
                line(cv, PRESS - 32 + k * 12, yb - 3, PRESS - 24 + k * 12, yb - 27, '#E8B800', 4, 0.75)
            rect(cv, PRESS - 36, yb - 30, 72, 30, '#a3aab4', w=2, r=3)
            if 10.4 <= t < 11.2 and int(t * 10) % 2 == 0:
                circ(cv, PRESS, top + 6, 5, '#FF2A2A')
                circ(cv, PRESS, top + 6, 12, '#FF2A2A', 0.5, blur=6, add=True)
        # 80: concrete wall
        if ti == 0:
            if t < 18.5:
                draw_wall(cv, WALL80, fl, cracks=0.2)
            else:
                draw_wall(cv, WALL80, fl, stub=9, c='#55585e')
        elif ti == 1:
            draw_wall(cv, WALL80, fl, cracks=0.2)
        # 94: banana peel (top)
        if ti == 0:
            if t < 23.0:
                banana(cv, BAN, fl - 3)
            else:
                u = clamp((t - 23.0) / 0.6)
                banana(cv, BAN - 70 * u, fl - 3 - 240 * u * (1 - u), 720 * u if u < 1 else 200)

    def extra(self, cv, ai, J, t, f, layer):
        if layer != 'front' or t >= self.end_t:
            return
        top = TRACKS[self.actors[ai].track_at(t)][0]
        if ai == 0:
            v = hp_at(100, HP0, t)
            hp_bar(cv, J, top, v, C[0], t, crit=0 < v <= 5.5)
            if 18.5 <= t < 19.6:
                dizzy_stars(cv, J, t, 1 - smooth((t - 19.2) / 0.4))
            if t >= 24.0:
                dizzy_stars(cv, J, t, 1.0, n=4)
        elif ai == 1:
            hp_bar(cv, J, top, hp_at(50, HP1, t), C[1], t)
        else:
            hp_bar(cv, J, top, 1, C[2], t, crit=True)


SCENE = HP
