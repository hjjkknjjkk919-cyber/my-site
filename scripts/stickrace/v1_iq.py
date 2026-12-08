"""video_1_iq.mp4 — IQ 200 / IQ 130 / IQ 80. Winner: IQ 80. 28.0 s, 1680 frames."""
import math

import skia

from engine import (Scene, Actor, S, X, TRACKS, W, DT, clamp, lerp, smooth, eout, ein2, hn, integ, mix, line, poly,
                    circ, rect, radial, text, bolt, vgrad)
from props import (draw_wall, dizzy_stars, draw_laser_grid, draw_rocket, glasses, propeller_cap)

C = ['#00F0FF', '#B026FF', '#FF7A00']
WALL = X(15)
GA, GB = X(34), X(37.5)
DOOR = X(65)
BAR = X(58)
SPRING = X(85)
GLYPHS = ['π', '∑', '√', '∫', '∞', 'Δ']
EQS = ['∫ eˣ dx = eˣ + C', 'Σ 1/n² = π²/6', 'x = (−b ± √Δ) / 2a', 'e^iπ + 1 = 0', 'lock = 4·Δ − π', 'code ≈ 7 3 1 9']


def pct(t):
    if t < 15.5:
        return lerp(10, 75, clamp((t - 11.5) / 4.0))
    if t < 20.0:
        return lerp(75, 98, (t - 15.5) / 4.5)
    if t < 22.2:
        return lerp(98, 99.4, (t - 20.0) / 2.2)
    return 100.0


class IQ(Scene):
    name = 'video_1_iq'
    dur = 28.0
    end_t = 26.0
    end_text = "DON'T OVERTHINK IT."
    accent = C[2]
    colors = C
    labels = [('IQ 200', C[0]), ('IQ 130', C[1]), ('IQ 80', C[2])]

    def build(self):
        a0 = Actor('IQ 200', 0, C[0], [
            S(0, 3, 'idle', 5, v='think'),
            S(3, 7, 'gait', 5, 14, 's', g='walk', arms=(-8, 14, 35, 115)),
            S(7, 7.5, 'idle', 14, v='think'),
            S(7.5, 8.08, 'idle', 14, v='raise'),
            S(8.08, 8.2, 'idle', 14, v='raised', al=(1, 0), sc=(1, 1.2)),
            S(8.2, 8.4, 'idle', 62, v='raised', al=(0, 1), sc=(1.2, 1), blend=0, tp=1),
            S(8.4, 9.2, 'idle', 62, v='lower'),
            S(9.2, 11.5, 'idle', 62, v='think'),
            S(11.5, 22.2, 'idle', 62, v='write', dir=-1),
            S(22.2, 22.45, 'jump', 62, 65, 's', h=16, face='h'),
            S(22.45, 24.0, 'gait', 65, 89, g='sprint', v0=6, v1=17, face='h'),
            S(24.0, 25.05, 'gait', 89, 96.8, g='skid', v0=15, v1=0, face='w'),
            S(25.05, 28, 'idle', 96.8, v='stunned', face='w'),
        ], seed=0.3)
        a1 = Actor('IQ 130', 1, C[1], [
            S(0, 3, 'rocket', 16, 34, face='h'),
            S(3, 5, 'rocket', 34, 58, v0=6, v1=18, face='w'),
            S(5, 6.8, 'rag', 58, 22, 'o2', h=95, r0=0, r1=-450, h0=48, face='x', trail=1, blend=0.05),
            S(6.8, 7.0, 'lie', 22, rot=-90, face='x'),
            S(7.0, 8.0, 'getup', 22, frm='sup', face='d'),
            S(8.0, 9.15, 'gait', 22, 32.5, g='sprint', v0=4, v1=9.2, face='a'),
            S(9.15, 9.7, 'jump', 32.5, 37.5, h=118, face='a'),
            S(9.7, 11.5, 'gait', 37.5, 52, g='sprint', v0=9.2, v1=8, face='a'),
            S(11.5, 12.8, 'gait', 52, 62.6, g='run', v0=8, v1=0),
            S(12.8, 13.6, 'idle', 62.6, v='plant'),
            S(13.6, 15.5, 'rag', 62.6, 30, 'o2', h=100, r0=0, r1=-810, face='x', trail=1, blend=0.04),
            S(15.5, 16.0, 'getup', 30, frm='sup', face='a'),
            S(16.0, 20.0, 'gait', 30, 56, g='limp', face='a'),
            S(20.0, 22.0, 'gait', 56, 62.4, g='run', v0=6.5, v1=0, face='a'),
            S(22.0, 28, 'idle', 62.4, v='bang', face='a'),
        ], seed=1.1)
        a2 = Actor('IQ 80', 2, C[2], [
            S(0, 1.4, 'gait', 2, 13.1, g='clumsy', v0=8, v1=8.6, face='h'),
            S(1.4, 2.2, 'rag', 13.1, 10, 'o', h=24, r0=0, r1=-90, fl=0.35, face='x', blend=0.05),
            S(2.2, 3.0, 'getup', 10, frm='sup', face='d', shake=1),
            S(3.0, 3.5, 'gait', 10, 12.4, g='walk', v0=2, v1=4.8),
            S(3.5, 3.9, 'gait', 12.4, 13.2, g='walk', arms=(30, 60, 25, 50)),
            S(3.9, 7.0, 'gait', 13.2, 28, g='walk', v0=2.5, v1=4.4, face='h'),
            S(7.0, 12.0, 'gait', 28, 33.5, g='walk', look=1),
            S(12.0, 12.35, 'rag', 33.5, 35, 'i2', h=10, r0=0, r1=90, fl=0.25, face='w'),
            S(12.35, 14.4, 'slide', 35, 43, 'o2'),
            S(14.4, 14.9, 'getup', 43, frm='prone'),
            S(14.9, 15.5, 'idle', 43, v='look'),
            S(15.5, 20.0, 'gait', 43, 62.4, g='stroll', face='h'),
            S(20.0, 20.4, 'idle', 62.4, v='scratch'),
            S(20.4, 20.9, 'idle', 62.4, v='lean_wall'),
            S(20.9, 21.2, 'idle', 62.4, v='stunned', face='w'),
            S(21.2, 24.4, 'gait', 62.4, 85, g='run', v0=3, v1=9, face='h'),
            S(24.4, 25.62, 'rag', 85, 97.0, h=128, r0=0, r1=360, h1=70, fl=0.6, face='w', trail=1, tuck=0.28,
              blend=0.06),
            S(25.62, 26.1, 'roll', 97.0, 102.5, r0=0, r1=420, v0=10, v1=2),
            S(26.1, 28, 'lie', 102.5, rot=450, face='h'),
        ], finish=25.7, seed=2.2)
        return [a0, a1, a2]

    def ground(self, ti, x, t):
        fl = TRACKS[ti][1]
        if ti == 2 and t >= 4.0:
            k = smooth((x - 499) / 10.0) * smooth((665 - x) / 10.0)
            return fl - 20 * k
        return fl

    # ------------------------------------------------------------ events
    def events(self):
        P = self.P
        self.door_open = {2: 25.66}
        pops = [(0.15, 0, 'CALCULATING...', C[0]), (0.3, 1, 'GENIUS!', C[1]), (1.42, 2, 'BONK', C[2]),
                (4.2, 1, 'TOO FAST!', C[1]), (5.02, 1, 'ZAPPED', '#FF3B3B'), (12.9, 1, 'HACKING', C[1]),
                (13.62, 1, 'ERROR', '#FF3B3B'), (13.5, 2, 'OH.', C[2]), (22.2, 0, 'EUREKA!', C[0]),
                (24.42, 2, 'BOING!', C[2]), (25.75, 0, 'WHAT?!', C[0])]
        for t, ai, s, c in pops:
            self.pop(t, ai, s, c)
        self.badge(25.7, 2, '1ST', '#FFC400')
        for t, a in ((0.0, 18), (1.4, 8), (4.05, 5), (5.0, 14), (6.8, 6), (8.2, 9), (9.7, 3), (12.3, 3),
                     (13.6, 26), (15.5, 6), (21.05, 3), (22.2, 4), (24.4, 7), (25.7, 18)):
            self.shake(t, a)
        self.flash(5.0, '#FF3030', 0.4, 0.9, BAR, TRACKS[1][1] - 60, 200)
        self.flash(8.2, '#00F0FF', 0.35, 1.0, X(14), TRACKS[0][1] - 70, 180)
        self.flash(8.2, '#00F0FF', 0.45, 1.0, X(62), TRACKS[0][1] - 70, 200)
        self.flash(13.6, '#FF7A1E', 0.7, 1.0, DOOR - 16, TRACKS[1][1] - 80, 300)
        self.flash(25.62, '#FFD54A', 0.5, 0.6, X(100), TRACKS[2][1] - 80, 260)
        # sound
        for t, n, g, x in ((0.0, 'sub', 1.0, 960), (0.0, 'crash', 0.9, WALL), (1.4, 'bonk', 0.9, WALL),
                           (1.75, 'thud', 0.5, X(11)), (4.05, 'thud', 0.8, WALL), (4.05, 'crash', 0.35, WALL),
                           (5.0, 'zap', 1.0, BAR), (5.05, 'boom_s', 0.6, BAR), (5.1, 'whoosh', 0.5, BAR),
                           (6.8, 'thud', 0.8, X(22)), (7.55, 'charge', 0.55, X(14)), (8.2, 'teleport', 0.9, X(40)),
                           (9.2, 'whoosh', 0.45, X(35)), (9.7, 'land', 0.5, X(37)), (12.3, 'thud', 0.5, X(35)),
                           (13.6, 'boom', 1.0, DOOR), (13.9, 'zap_s', 0.6, GA), (15.5, 'thud', 0.7, X(30)),
                           (21.05, 'thud', 0.5, DOOR), (22.2, 'chime', 0.8, X(62)), (22.25, 'slide_door', 0.6, DOOR),
                           (24.4, 'boing', 1.0, SPRING), (24.45, 'whoosh', 0.6, SPRING), (25.62, 'crash', 0.9, X(100)),
                           (25.7, 'victory', 1.0, 960), (25.1, 'riser', 0.55, 960), (26.0, 'hit', 0.9, 960)):
            self.snd(t, n, g, x)
        for k in range(8):
            self.snd(12.8 + 0.8 * (1 - 0.75 ** k) * 1.0, 'beep', 0.35, DOOR)
        for t0, t1, n, g in ((0.0, 5.0, 'rocket', 0.55), (0.0, 5.0, 'crackle', 0.25), (0.0, 26.0, 'hum', 0.18),
                             (11.6, 22.2, 'scribble', 0.22), (12.35, 14.4, 'slide', 0.4)):
            self.bed(t0, t1, n, g)

        fl0, fl1, fl2 = TRACKS[0][1], TRACKS[1][1], TRACKS[2][1]
        self.at(0.0, lambda J: (P.emit(1, WALL, fl1 - 80, 46, 'debris', ['#6d7076', '#55585e', '#8a8d93'],
                                       spd=(220, 620), ang=(-70, 25), life=(0.8, 1.6), size=(3, 7), g=900,
                                       floor=fl1 - 3, jy=40),
                                P.emit(1, WALL, fl1 - 60, 24, 'dust', '#8a8a8a', spd=(30, 160), ang=(-160, 20),
                                       life=(0.6, 1.2), size=(6, 12), g=-20, drag=1.5, jy=30)))
        self.at(1.4, lambda J: (P.emit(2, WALL - 12, J[2]['head'][1], 16, 'spark', '#FFE14D', spd=(150, 380),
                                       ang=(120, 240), life=(0.2, 0.4), size=(2, 3), g=300),
                                P.emit(2, WALL - 14, J[2]['head'][1], 5, 'star', '#FFE14D', spd=(60, 140),
                                       ang=(180, 300), life=(0.5, 0.8), size=(5, 7), g=200)))
        self.at(4.05, lambda J: P.emit(2, 580, fl2 - 6, 26, 'dust', '#8a8a8a', spd=(40, 220), ang=(-180, 0),
                                       life=(0.5, 1.1), size=(6, 12), g=-10, drag=2.0, jx=80))
        self.at(5.0, lambda J: (P.emit(1, BAR, fl1 - 60, 46, 'spark', ['#FF3030', '#FFFFFF', '#FF9090'],
                                       spd=(200, 600), ang=(0, 360), life=(0.2, 0.5), size=(2, 3.5), g=200, jy=40),
                                P.emit(1, BAR, fl1 - 50, 18, 'fire', '#FF8A1E', spd=(60, 200), ang=(0, 360),
                                       life=(0.3, 0.6), size=(6, 10), g=-80)))
        self.at(6.8, lambda J: P.emit(1, X(22), fl1 - 4, 18, 'dust', '#8a8a8a', spd=(40, 180), ang=(-180, 0),
                                      life=(0.5, 0.9), size=(5, 10), g=-10, drag=2, jx=30))
        for xx in (X(14), X(62)):
            self.at(8.2, lambda J, xx=xx: P.emit(0, xx, fl0 - 70, 34, 'spark', ['#00F0FF', '#FFFFFF'],
                                                 spd=(150, 520), ang=(0, 360), life=(0.2, 0.5), size=(2, 3), g=0,
                                                 jy=30))
        self.at(9.7, lambda J: P.emit(1, X(37.5), fl1 - 4, 12, 'dust', '#8a8a8a', spd=(40, 150), ang=(-180, 0),
                                      life=(0.4, 0.8), size=(5, 9), g=-10, drag=2))
        self.at(12.3, lambda J: P.emit(2, X(35), fl2 - 4, 14, 'dust', '#8a8a8a', spd=(40, 160), ang=(-180, 0),
                                       life=(0.4, 0.8), size=(5, 9), g=-10, drag=2))
        self.at(13.6, lambda J: (P.emit(1, DOOR - 16, fl1 - 90, 70, 'fire', '#FF8A1E', spd=(80, 420), ang=(0, 360),
                                        life=(0.4, 1.0), size=(8, 16), g=-120, drag=2.0, jy=20),
                                 P.emit(1, DOOR - 16, fl1 - 90, 46, 'spark', ['#FFD27A', '#FFFFFF'], spd=(300, 800),
                                        ang=(0, 360), life=(0.3, 0.7), size=(2, 3.5), g=400),
                                 P.emit(1, DOOR - 16, fl1 - 90, 26, 'debris', ['#3c434d', '#7d8794', '#2a2a2a'],
                                        spd=(200, 650), ang=(-170, 10), life=(0.8, 1.6), size=(3, 7), g=900,
                                        floor=fl1 - 3),
                                 P.emit(1, DOOR - 16, fl1 - 90, 22, 'smoke', '#3a3a3a', spd=(30, 120),
                                        ang=(-140, -40), life=(1.2, 2.0), size=(10, 16), g=-40, drag=1)))
        self.at(13.9, lambda J: P.emit(1, (GA + GB) / 2, fl1 - 66, 40, 'spark', ['#FF3030', '#FFFFFF'],
                                       spd=(150, 500), ang=(0, 360), life=(0.2, 0.6), size=(2, 3), g=300, jx=22,
                                       jy=30))
        self.at(15.5, lambda J: P.emit(1, X(30), fl1 - 4, 16, 'dust', '#8a8a8a', spd=(40, 180), ang=(-180, 0),
                                       life=(0.5, 0.9), size=(5, 10), g=-10, drag=2))
        self.at(21.05, lambda J: P.emit(2, DOOR - 22, fl2 - 4, 18, 'dust', '#a08a6a', spd=(40, 160),
                                        ang=(-180, 0), life=(0.5, 0.9), size=(5, 9), g=-10, drag=2))
        self.at(22.2, lambda J: P.emit(0, 1005, fl0 - 125, 26, 'glyph', C[0], spd=(80, 260), ang=(0, 360),
                                       life=(0.6, 1.1), size=(16, 24), g=60, txt=GLYPHS, jx=60, jy=40))
        self.at(24.4, lambda J: P.emit(2, SPRING, fl2 - 8, 14, 'spark', '#FFE14D', spd=(100, 300), ang=(-160, -20),
                                       life=(0.2, 0.4), size=(2, 3), g=500))
        self.at(25.62, lambda J: (P.emit(2, X(100), fl2 - 80, 40, 'debris', ['#FFFFFF', '#FFD54A', '#FF7A00'],
                                         spd=(150, 520), ang=(-80, 60), life=(0.6, 1.2), size=(3, 6), g=700,
                                         floor=fl2 - 3, jy=50),
                                  P.emit(2, X(100), fl2 - 80, 50, 'spark', ['#FFD54A', '#FFFFFF'], spd=(200, 650),
                                         ang=(0, 360), life=(0.3, 0.7), size=(2, 3), g=200, jy=50)))
        self.at(25.72, lambda J: P.emit(2, 1785, TRACKS[2][0] + 70, 70, 'debris',
                                        ['#FF7A00', '#00F0FF', '#B026FF', '#FFD54A', '#FFFFFF'], spd=(150, 420),
                                        ang=(-170, -10), life=(1.0, 1.6), size=(3, 5), g=500, spin=12, jx=60))

    # ------------------------------------------------------------ continuous emitters
    def emit(self, t, f, Js):
        P = self.P
        fl1 = TRACKS[1][1]
        if t < 5.0:
            hx, hy = Js[1]['hip']
            sp = 1.0 if t < 3.6 else (0.4 if int(t * 9) % 3 == 0 else 1.0)
            P.emit(1, hx - 54, hy + 17, 2 if sp > 0.5 else 0, 'spark', ['#FF8A1E', '#C77DFF', '#FFE08A'],
                   spd=(150, 300), ang=(168, 192), life=(0.12, 0.28), size=(2, 3), g=0)
            if f % 2 == 0:
                P.emit(1, hx - 56, hy + 17, 1 if sp > 0.5 else 3, 'smoke', '#5a4a6a' if sp > 0.5 else '#2a2a2a',
                       spd=(20, 70), ang=(150, 210), life=(0.5, 0.9), size=(5, 8), g=-30)
            if f % 5 == 0:
                P.emit(1, BAR + 20 * hn(f), fl1 - 20 - 90 * abs(hn(f * 1.3)), 2, 'spark', ['#FF3030', '#FFFFFF'],
                       spd=(80, 220), ang=(0, 360), life=(0.1, 0.25), size=(1.5, 2.5), g=100)
        else:
            wx, wy = self.wreck(t)
            if f % 5 == 0:
                P.emit(1, wx, wy - 6, 1, 'smoke', '#4a4a4a', spd=(10, 40), ang=(-110, -70), life=(1.0, 1.6),
                       size=(4, 7), g=-25)
            if f % 37 == 0:
                P.emit(1, BAR, fl1 - 30, 4, 'spark', '#FF5050', spd=(60, 180), ang=(-160, -20), life=(0.1, 0.3),
                       size=(1.5, 2.5), g=300)
        if 7.5 <= t < 8.2:
            hx, hy = Js[0]['haR']
            P.emit(0, hx, hy, 2, 'spark', ['#00F0FF', '#FFFFFF'], spd=(60, 200), ang=(0, 360), life=(0.1, 0.25),
                   size=(1.5, 2.5), g=0)
        if 11.6 <= t < 22.2 and f % 4 == 0:
            hx, hy = Js[0]['haR']
            P.emit(0, hx, hy, 1, 'spark', '#00F0FF', spd=(40, 120), ang=(0, 360), life=(0.15, 0.3), size=(1.5, 2), g=0)
        if 13.6 <= t < 17.0 and f % 3 == 0:
            P.emit(1, DOOR - 14 + 6 * hn(f), fl1 - 70, 1, 'smoke', '#3a3a3a', spd=(15, 50), ang=(-110, -70),
                   life=(1.0, 1.6), size=(6, 10), g=-30)
        if 16.0 <= t < 26.0 and f % 9 == 0:
            hx, hy = Js[1]['head']
            P.emit(1, hx, hy - 14, 1, 'smoke', '#d8d8d8', spd=(20, 60), ang=(-120, -60), life=(0.4, 0.7),
                   size=(3, 5), g=-40)
        if 12.35 <= t < 14.4 and f % 2 == 0:
            hx, hy = Js[2]['hip']
            P.emit(2, hx - 10, TRACKS[2][1] - 4, 1, 'dust', '#9a9a9a', spd=(20, 80), ang=(-180, -120),
                   life=(0.4, 0.7), size=(4, 7), g=-10, drag=2)
        for ti in range(3):
            if f % 41 == ti * 11 and not (ti == 1 and t > 13.9):
                P.emit(ti, lerp(GA, GB, 0.5 + 0.5 * hn(f)), TRACKS[ti][1] - (42, 66, 90)[f % 3], 2, 'spark',
                       '#FF6060', spd=(40, 120), ang=(0, 360), life=(0.1, 0.25), size=(1.5, 2), g=200)
            if f % 30 == ti * 9:
                P.emit(ti, X(100) + 14 * hn(f + ti), TRACKS[ti][1] - 30 - 120 * abs(hn(f * 0.7 + ti)), 1, 'ember',
                       mix(C[ti], '#FFFFFF', 0.4), spd=(5, 25), ang=(-120, -60), life=(0.8, 1.3), size=(1.5, 2.5),
                       g=-10)

    def wreck(self, t):
        fl1 = TRACKS[1][1]
        u = clamp((t - 5.0) / 0.45)
        return lerp(BAR - 12, BAR + 40, u), lerp(fl1 - 44, fl1 - 8, ein2(u))

    # ------------------------------------------------------------ props
    def back(self, cv, ti, t, f, Js):
        top, fl = TRACKS[ti]
        # 15: concrete wall
        if ti == 0:
            draw_wall(cv, WALL, fl, cracks=0.0)
        elif ti == 1:
            draw_wall(cv, WALL, fl, stub=34, c='#55585e')
        else:
            ang = 90 * ein2((t - 3.55) / 0.5) if t > 3.55 else 0.0
            if t < 4.05:
                draw_wall(cv, WALL, fl, ang=ang, cracks=1.0 if t > 1.4 else 0.25)
            else:
                draw_wall(cv, WALL, fl, ang=90, cracks=1.0)
        # 35: laser grid
        draw_laser_grid(cv, GA, GB, fl, t, broken_t=13.9 if ti == 1 else None)
        # 58: high-voltage barrier (middle)
        if ti == 1:
            self.barrier(cv, fl, t, f)
            if t >= 5.0:
                wx, wy = self.wreck(t)
                cv.save()
                cv.translate(wx, wy)
                cv.rotate(170 * eout((t - 5.0) / 0.5))
                rect(cv, -30, -7, 52, 14, mix(C[1], '#000000', 0.55), r=5)
                poly(cv, [(22, -7), (34, 0), (22, 7)], '#6a5a7a', close=True)
                line(cv, -24, -7, -8, 7, '#000000', 2, 0.8)
                cv.restore()
        # 65: steel door
        if not (ti == 2 and 21.0 <= t < 23.0):
            self.door(cv, ti, t, f)
        # 85: loose spring tile (bottom)
        if ti == 2:
            self.spring(cv, fl, t)
        # chalkboard + teleport bolt (top)
        if ti == 0:
            self.board(cv, fl, t)
            if 8.2 <= t < 8.42:
                a = 1 - (t - 8.2) / 0.22
                bolt(cv, X(14), fl - 72, X(62), fl - 72, int(t * 60) * 7.0, '#00F0FF', 4, a, jag=22, n=14)
                bolt(cv, X(14), fl - 60, X(62), fl - 84, int(t * 60) * 3.0 + 1, '#9ff8ff', 2, a * 0.7, jag=14, n=10)
        # explosion fireball (middle)
        if ti == 1 and 13.6 <= t < 14.6:
            k = (t - 13.6) / 1.0
            r = 30 + 130 * eout(k / 0.35)
            radial(cv, DOOR - 16, fl - 85, r, '#FF8A1E', 1.0 - k)
            radial(cv, DOOR - 16, fl - 85, r * 0.6, '#FFE9A8', (1.0 - k) * 0.9)

    def front(self, cv, ti, t, f, Js):
        if ti == 2 and 21.0 <= t < 23.0:
            self.door(cv, ti, t, f)

    def barrier(self, cv, fl, t, f):
        broken = t >= 5.05
        for i, sx in enumerate((-13, 13)):
            cv.save()
            cv.translate(BAR + sx, fl)
            cv.rotate((-18 if i == 0 else 11) * eout((t - 5.05) / 0.5) if broken else 0)
            rect(cv, -4, -124, 8, 124, '#2a1414' if broken else '#3a2020')
            rect(cv, -4, -124, 8, 124, '#FF3030', 0.4 if broken else 0.9, w=1.5)
            for k in range(4):
                circ(cv, 0, -112 + k * 26, 5, '#5a2020' if broken else '#FF3030', 0.9, w=2)
            cv.restore()
        if not broken:
            for k in range(3):
                seed = int(t * 30) * 5.0 + k * 17
                y0 = fl - 116 + 6 * hn(seed)
                bolt(cv, BAR - 9, y0 + 10 + 30 * abs(hn(seed + 1)), BAR + 9, y0 + 50 + 60 * abs(hn(seed + 2)), seed,
                     '#FF3030', 2.2, 0.9, jag=7, n=6)
                bolt(cv, BAR, fl - 120, BAR + 3 * hn(seed + 3), fl - 4, seed + 9, '#FF5050', 1.6, 0.6, jag=9, n=10)
            text(cv, '⚡', BAR, fl - 140, 20, '#FFD400', 'sym')

    def door(self, cv, ti, t, f):
        top, fl = TRACKS[ti]
        x0, w, h = DOOR - 11, 22.0, 156.0
        oy = -215 * smooth((t - 22.2) / 0.35) if (ti == 0 and t > 22.2) else 0.0
        rect(cv, x0 - 5, fl - h - 8, w + 10, 8, '#2a2e34')
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(x0 - 40, top, x0 + w + 40, fl + 1))
        rect(cv, x0, fl - h + oy, w, h, '#3c434d')
        rect(cv, x0, fl - h + oy, w, h, '#8a94a1', w=2)
        for k in range(6):
            circ(cv, x0 + 5, fl - h + 14 + k * 26 + oy, 1.8, '#aab3bf')
            circ(cv, x0 + w - 5, fl - h + 14 + k * 26 + oy, 1.8, '#aab3bf')
        for k in range(3):
            line(cv, x0 + 2, fl - 8 - k * 9 + oy, x0 + w - 2, fl - 14 - k * 9 + oy, '#E8B800', 3, 0.8)
        kx, ky = x0 - 10, fl - 98 + oy
        rect(cv, kx, ky, 10, 18, '#111316')
        rect(cv, kx, ky, 10, 18, '#7d8794', w=1.2)
        ok = ti == 0 and t >= 22.2
        led = '#2EFF8A' if ok else ('#FF2A2A' if int(t * 3) % 2 == 0 else '#601010')
        circ(cv, kx + 5, ky + 4, 2.2, led)
        cv.restore()
        if ti == 1:
            if 12.8 <= t < 13.6:
                rate = 3 + 22 * (t - 12.8) / 0.8
                on = int((t - 12.8) * rate) % 2 == 0
                rect(cv, kx - 8, ky + 4, 9, 9, '#802020')
                circ(cv, kx - 4, ky + 3, 2.5, '#FF2A2A' if on else '#400000')
                if on:
                    circ(cv, kx - 4, ky + 3, 10, '#FF2A2A', 0.6, blur=5, add=True)
            if t >= 13.6:
                radial(cv, x0 + 4, fl - 90, 46, '#000000', 0.85, add=False)
                line(cv, x0 - 2, fl - 112, x0 + 10, fl - 80, '#111111', 3)
        if ti == 2:
            k = ein2((t - 20.8) / 0.3) if t > 20.8 else 0.0
            ph = max(6.0, h * (1 - k))
            pw = 18 + 26 * k
            rect(cv, x0 - pw - 2, fl - ph, pw, ph, '#9c7a4c')
            rect(cv, x0 - pw - 2, fl - ph, pw, ph, '#c9a36a', w=1.5)
            if k < 0.5:
                cv.save()
                cv.translate(x0 - 11, fl - ph / 2)
                cv.rotate(-90)
                text(cv, 'STEEL :)', 0, 0, 15, '#4a3418', 'pop')
                cv.restore()
            elif k < 1.0 or True:
                text(cv, 'STEEL :)', x0 - pw / 2 - 2, fl - ph - 7, 11, '#c9a36a', 'pop', a=0.8 * k)

    def spring(self, cv, fl, t):
        k = t - 24.4
        lift = 0.0
        if k > 0:
            lift = max(-3.0, 34 * math.exp(-3.0 * k) * math.cos(17 * k))
        else:
            lift = 0.7 * math.sin(t * 19)
        top = fl - 6 - max(lift, 0)
        n = 7
        pts = [(SPRING + (6 if i % 2 else -6), lerp(fl, top + 6, i / n)) for i in range(n + 1)]
        if lift > 2:
            poly(cv, pts, '#c9d1da', 2.5)
        rect(cv, SPRING - 22, top - lift * 0 - 0, 44, 6, '#c8a24a', r=2)
        rect(cv, SPRING - 22, top, 44, 6, '#FFE08A', 0.8, w=1.2, r=2)

    def board(self, cv, fl, t):
        if not 11.5 <= t < 22.5:
            return
        k = t - 11.5
        ap = eout(k / 0.3)
        fade = 1 - smooth((t - 22.2) / 0.25) if t > 22.2 else 1.0
        a = ap * fade * (0.88 + 0.12 * math.sin(t * 41))
        x0, y0, w, h = 930.0, fl - 184.0, 152.0, 116.0
        cv.save()
        cv.translate(x0 + w, y0 + h * 0.6)
        cv.scale(ap, ap)
        cv.translate(-(x0 + w), -(y0 + h * 0.6))
        rect(cv, x0, y0, w, h, C[0], 0.09 * a)
        rect(cv, x0, y0, w, h, C[0], 0.5 * a, w=6, blur=6)
        rect(cv, x0, y0, w, h, C[0], 0.95 * a, w=1.8)
        for i in range(1, 6):
            line(cv, x0 + i * w / 6, y0, x0 + i * w / 6, y0 + h, C[0], 1, 0.12 * a)
        p = pct(t)
        text(cv, 'SOLVING: %d%%' % int(p), x0 + 8, y0 + 13, 17, '#FFFFFF', 'pop', align='l', a=a)
        rect(cv, x0 + 8, y0 + 24, (w - 16) * p / 100, 5, C[0], a)
        rect(cv, x0 + 8, y0 + 24, w - 16, 5, C[0], 0.5 * a, w=1)
        total = sum(len(e) for e in EQS)
        shown = int(total * clamp((p - 10) / 90.0) + (t * 30) % 3)
        yy = y0 + 42
        for e in EQS:
            if shown <= 0:
                break
            text(cv, e[:shown], x0 + 8, yy, 11.5, '#bff9ff', 'sym', align='l', a=a)
            shown -= len(e)
            yy += 13
        cv.restore()

    # ------------------------------------------------------------ attachments
    def extra(self, cv, ai, J, t, f, layer):
        if ai == 0:
            hx, hy = J['head']
            ang = integ(t, [(0, 1.8), (3, 3.6), (7, 2.5), (11.5, 5.5), (22.2, 3.0)])
            for k, g in enumerate(GLYPHS):
                an = ang + k * 2 * math.pi / 6
                fr = math.sin(an) > 0
                if fr != (layer == 'front'):
                    continue
                x, y = hx + 42 * math.cos(an), hy - 4 + 14 * math.sin(an)
                a = (0.95 if fr else 0.45) * J['al']
                sz = 19 if fr else 15
                text(cv, g, x, y, sz, C[0], 'sym', a=a * 0.6, blur=5)
                text(cv, g, x, y, sz, '#c9fcff' if fr else C[0], 'sym', a=a)
            if layer == 'front':
                glasses(cv, J)
        elif ai == 1:
            if layer == 'back' and t < 5.0:
                draw_rocket(cv, J, t, C[1], 0.45 if (t > 3.6 and int(t * 9) % 3 == 0) else 1.0)
            if layer == 'front' and 7.0 <= t < 8.6:
                dizzy_stars(cv, J, t, 1 - smooth((t - 8.2) / 0.4))
        elif ai == 2 and layer == 'front':
            propeller_cap(cv, J, t, C[2])
            if 2.0 <= t < 3.4:
                dizzy_stars(cv, J, t, 1 - smooth((t - 3.0) / 0.4))


SCENE = IQ
