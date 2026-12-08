"""video_3_luck.mp4 — CONNECTIONS / HARD WORK / PURE LUCK. Winner: PURE LUCK. 28.0 s, 1680 frames."""
import math

import skia

from engine import (Scene, Actor, S, Pose, X, TRACKS, PXU, HIPH, clamp, lerp, smooth, eout, ein2, back, hn, mix,
                    line, poly, circ, rect, radial, text, fk, vgrad)
from props import (dizzy_stars, crown, draw_portal, draw_mine, sack, pickaxe)

C = ['#FFD700', '#FFFFFF', '#FF7A00']
RAIL_END = X(70)
SLOT_L, SLOT_R = 668.0, 728.0
MINES1 = [44.0, 47.8, 51.7, 55.5]
MINES2 = [41.0, 44.5, 48.0, 51.5, 55.0]
PITL, PITR = X(65.2), X(71.5)
FL2 = TRACKS[2][1]
PITB = FL2 + 108.0
PORTAL_PIT = (X(69.8), PITB - 46.0)
PORTAL_EXIT = (X(96.0), TRACKS[1][1] - 62.0)
DIG_T0, DIG_N, DIG_DT = 9.8, 8, 0.65


def transit(a, s, f, t, u, d):
    k = clamp((t - 19.55) / 4.9)
    sc = lerp(0.3, 0.16, k)
    px, py = PORTAL_PIT
    return Pose(x=px + 3 * math.sin(t * 5), y=py + 20 * sc + 3 * math.cos(t * 4), rot=t * 520, pc=22, pcx=18, lean=38,
                head=34, aL=55, eL=112, aR=45, eR=108, tL=112, kL=150, tR=100, kR=146, sc=sc, al=0.85)


def bob(p, t, u):
    p.y += 3 * math.sin(t * 3)


class Luck(Scene):
    name = 'video_3_luck'
    dur = 28.0
    end_t = 26.0
    end_text = "LIFE ISN'T FAIR."
    accent = C[2]
    colors = C
    labels = [('CONNECTIONS', C[0]), ('HARD WORK', C[1]), ('PURE LUCK', C[2])]

    def build(self):
        a0 = Actor('CONNECTIONS', 0, C[0], [
            S(0, 4.0, 'idle', 45, 62, v='vip', yo=-30, face='h', post=bob),
            S(4.0, 5.0, 'idle', 62, 70, v='vip', yo=-30, v0=4.25, v1=8, face='h', post=bob),
            S(5.0, 5.2, 'idle', 70, v='shock', yo=-30, face='w', post=bob),
            S(5.2, 7.0, 'rag', 70, 25, 'o2', h=100, r0=0, r1=-450, h0=HIPH + 30, face='x', trail=1, blend=0.04),
            S(7.0, 7.6, 'getup', 25, frm='sup', face='a'),
            S(7.6, 9.5, 'gait', 25, 35, g='stomp', v0=2, v1=2.5, face='a'),
            S(9.5, 15.0, 'gait', 35, 46, g='stomp', face='a'),
            S(15.0, 20.5, 'gait', 46, 60, g='march', face='a'),
            S(20.5, 24.5, 'gait', 60, 74, g='run', v0=2.5, v1=4, face='a'),
            S(24.5, 25.8, 'gait', 74, 78, g='run', v0=4, v1=0, face='w'),
            S(25.8, 28, 'idle', 78, v='angry', face='a'),
        ], seed=0.7)
        a1 = Actor('HARD WORK', 1, C[1], [
            S(0, 3.1, 'gait', 10, 24, g='push', face='a'),
            S(3.1, 3.25, 'idle', 24),
            S(3.25, 4.0, 'idle', 24, v='hoist', face='a'),
            S(4.0, 9.5, 'gait', 24, 38.5, g='carry', face='a'),
            S(9.5, 9.8, 'idle', 38.5, v='draw_pick'),
            S(DIG_T0, DIG_T0 + DIG_N * DIG_DT, 'dig', 38.5, 54, 'st%d' % DIG_N, face='a'),
            S(15.0, 20.5, 'gait', 54, 79, g='carry', face='a'),
            S(20.5, 21.2, 'gait', 79, 81.5, g='carry', v0=4.5, v1=0),
            S(21.2, 21.7, 'idle', 81.5, v='wipe', face='c'),
            S(21.7, 23.6, 'gait', 81.5, 92.6, g='sprint', v0=2, v1=4, face='a'),
            S(23.6, 24.56, 'idle', 92.6, v='reach', face='w'),
            S(24.56, 25.15, 'rag', 92.6, 90.8, 'o', h=18, r0=0, r1=-90, fl=0.4, face='x', blend=0.04),
            S(25.15, 28, 'lie', 90.8, rot=-90, face='x'),
        ], seed=1.9)
        self.s_bounce = S(16.15, 16.8, 'rag', 66.0, 68.4, y0a=PITB - HIPH, y1a=PITB - HIPH, h=40, r0=-10, r1=40,
                          fl=0.3, face='w')
        self.s_knock = S(16.8, 17.3, 'rag', 68.4, 67.0, y0a=PITB - HIPH, y1a=PITB - HIPH + 4, h=14, r0=40, r1=-10,
                         fl=0.4, face='d')
        a2 = Actor('PURE LUCK', 2, C[2], [
            S(0, 0.4, 'gait', 4, 5, g='stroll', face='c'),
            S(0.4, 0.5, 'rag', 5, 5.5, h=6, r0=0, r1=40, fl=0.3, face='w'),
            S(0.5, 2.6, 'roll', 5.5, 22, 'o2', r0=40, r1=760),
            S(2.6, 2.9, 'rag', 22, 23, h=26, r0=760, r1=720, fl=0.3, face='h'),
            S(2.9, 4.0, 'gait', 23, 26, g='walk', v0=3.5, v1=2.4, face='h'),
            S(4.0, 9.5, 'gait', 26, 39, g='stroll', face='c'),
            S(9.5, 11.0, 'gait', 39, 41, g='stroll', face='c'),
            S(11.0, 11.1, 'idle', 41, v='squat', face='c'),
            S(11.1, 14.2, 'gait', 41, 64, g='stroll', h=140, face='c'),
            S(14.2, 15.4, 'gait', 64, 65.2, g='stroll', face='c'),
            S(15.4, 16.15, 'rag', 65.2, 66.0, y0a=FL2 - HIPH, y1a=PITB - HIPH, ye='i2', h=0, r0=0, r1=-10, fl=0.6,
              face='w'),
            self.s_bounce, self.s_knock,
            S(17.3, 18.9, 'idle', 67.0, v='scratch'),
            S(18.9, 19.2, 'gait', 67.0, 69.0, g='stroll', face='h'),
            S(19.2, 19.55, 'roll', 69.0, 69.8, sc=(1, 0.35), al=(1, 0.8), noclamp=1, face='w'),
            S(19.55, 24.45, 'fn', 69.8, fn=transit, noclamp=1, face='w', blend=0.1),
            S(24.45, 24.56, 'roll', 96.0, 95.3, ti=1, r0=0, r1=-160, sc=(0.6, 1), face='w', blend=0, tp=1),
            S(24.56, 25.62, 'rag', 95.3, 95.4, ti=1, h=95, r0=-160, r1=200, h0=30, h1=40, fl=0.8, face='w', tuck=-1),
            S(25.62, 26.0, 'roll', 95.4, 101.5, ti=1, r0=200, r1=440),
            S(26.0, 28, 'lie', 101.5, ti=1, rot=450, face='h'),
        ], finish=25.7, seed=2.9)
        return [a0, a1, a2]

    def ground(self, ti, x, t):
        if ti == 2 and PITL < x < PITR:
            return PITB
        return TRACKS[ti][1]

    def floor_spans(self, ti, t):
        if ti == 1 and t < 3.3:
            return [(300.0, SLOT_L), (SLOT_R, 1600.0)]
        if ti == 2:
            return [(300.0, PITL), (PITR, 1600.0)]
        return [(300.0, 1600.0)]

    # ------------------------------------------------------------ events
    def events(self):
        P = self.P
        a2 = self.actors[2]
        a2.scene = self
        for _ in range(25):  # solve the bounce so the head lands exactly on the pit-wall button
            J = fk(a2.seg_pose(self.s_bounce, 0, self.s_bounce.t1 - 1e-6))
            err = J['head'][0] + J['hry'] - (PITR - 4)
            self.s_bounce.d1 -= err / PXU * 0.8
        self.s_knock.d0 = self.s_bounce.d1
        self.btn = (PITR - 3, J['head'][1])
        # pickaxe strikes / defuse times
        self.strikes = [DIG_T0 + (k + 0.75) * DIG_DT for k in range(DIG_N)]
        self.defuse = {}
        for m in MINES1:
            for k, ts in enumerate(self.strikes):
                tip = 38.5 + 15.5 * (k + 1) / DIG_N + 3.5
                if abs(tip - m) < 1.3:
                    self.defuse[m] = ts
                    break
        self.door_open = {1: 25.62}
        for t, ai, s, c, sz in ((0.3, 0, 'VIP PASS', C[0], 46), (0.42, 2, 'OOPS', C[2], 46),
                                (5.02, 0, 'PAYMENT DECLINED', '#FF3B3B', 40), (11.9, 2, '???', C[2], 50),
                                (23.75, 1, 'ALMOST...', C[1], 46), (25.85, 0, '?!', C[0], 50)):
            self.pop(t, ai, s, c, size=sz)
        self.badge(25.72, 1, '1ST', '#FF7A00', sub='PURE LUCK')
        for t, a in ((0.0, 10), (0.45, 3), (3.15, 7), (5.2, 10), (7.0, 7), (11.05, 5), (14.2, 2), (16.15, 5),
                     (16.8, 6), (17.5, 8), (21.2, 5), (24.45, 12), (24.56, 16), (25.7, 10)):
            self.shake(t, a)
        fl0, fl1 = TRACKS[0][1], TRACKS[1][1]
        self.flash(5.0, '#FF2A2A', 0.25, 0.8, RAIL_END, fl0 - 30, 140)
        self.flash(5.12, '#FF2A2A', 0.25, 0.8, RAIL_END, fl0 - 30, 140)
        self.flash(5.2, '#FFD700', 0.4, 0.9, RAIL_END, fl0 - 30, 200)
        self.flash(16.8, '#FF2A2A', 0.3, 0.9, self.btn[0], self.btn[1], 90)
        self.flash(17.5, '#00E5FF', 0.5, 0.9, PORTAL_PIT[0], PORTAL_PIT[1], 220)
        self.flash(24.45, '#00E5FF', 0.4, 0.55, PORTAL_EXIT[0], PORTAL_EXIT[1], 150)
        self.flash(24.56, '#FFFFFF', 0.25, 0.45, X(95.3), fl1 - 60, 110)
        self.flash(25.72, '#FFD54A', 0.5, 0.6, X(100), fl1 - 80, 260)
        for t, n, g, x in ((0.0, 'sub', 1.0, 960), (0.4, 'squeak', 0.6, X(5)), (3.15, 'thud', 0.9, SLOT_L),
                           (3.6, 'thud', 0.35, X(24)), (5.0, 'buzzer', 1.0, RAIL_END), (5.05, 'zap_s', 0.6, RAIL_END),
                           (5.2, 'snap', 0.9, RAIL_END), (5.25, 'whoosh', 0.5, RAIL_END), (7.0, 'thud', 0.8, X(25)),
                           (11.05, 'boing', 1.0, X(41)), (11.1, 'whoosh', 0.5, X(41)), (14.2, 'land', 0.4, X(64)),
                           (15.4, 'fall', 0.6, PITL), (16.15, 'boing', 0.7, X(66)), (16.8, 'bonk', 0.6, PITR),
                           (16.82, 'click', 0.7, PITR), (17.5, 'portal', 1.0, PORTAL_PIT[0]),
                           (19.2, 'whoosh', 0.7, PORTAL_PIT[0]), (21.2, 'thud', 0.8, X(81)),
                           (24.4, 'portal', 0.9, PORTAL_EXIT[0]), (24.56, 'bonk', 1.0, X(96.6)),
                           (24.6, 'thud', 0.6, X(96)), (25.15, 'thud', 0.7, X(94)), (25.72, 'crash', 0.8, X(100)),
                           (25.7, 'victory', 1.0, 960), (25.1, 'riser', 0.55, 960), (26.0, 'hit', 0.9, 960)):
            self.snd(t, n, g, x)
        for ts in self.strikes:
            self.snd(ts, 'clink', 0.6, X(45))
        for m, ts in self.defuse.items():
            self.snd(ts + 0.08, 'chirp', 0.5, X(m))
        for t0, t1, n, g in ((0.0, 5.2, 'hover', 0.35), (0.0, 3.1, 'scrape', 0.4), (0.5, 2.6, 'rumble', 0.4),
                             (4.0, 11.0, 'whistle', 0.32), (17.5, 24.45, 'portal_hum', 0.3)):
            self.bed(t0, t1, n, g)

        fl2 = FL2
        self.at(0.42, lambda J: P.emit(2, X(5), fl2 - 4, 10, 'dust', '#8a8a8a', spd=(30, 120), ang=(-180, 0),
                                       life=(0.3, 0.6), size=(4, 8), g=-10, drag=2))
        self.at(3.15, lambda J: P.emit(1, (SLOT_L + SLOT_R) / 2, fl1 - 4, 24, 'dust', '#9a9a9a', spd=(40, 220),
                                       ang=(-180, 0), life=(0.5, 1.0), size=(6, 11), g=-10, drag=2, jx=30))
        for tt in (5.0, 5.1):
            self.at(tt, lambda J: P.emit(0, J[0]['hip'][0], fl0 - 24, 18, 'spark', ['#FF2A2A', '#FFD700'],
                                         spd=(120, 380), ang=(0, 360), life=(0.15, 0.4), size=(2, 3), g=300, jx=30))
        self.at(5.2, lambda J: (P.emit(0, RAIL_END, fl0 - 24, 40, 'spark', ['#FFD700', '#FFFFFF'], spd=(150, 520),
                                       ang=(0, 360), life=(0.2, 0.6), size=(2, 3), g=400, jx=30),
                                P.emit(0, RAIL_END, fl0 - 24, 14, 'debris', '#FFD700', spd=(100, 300),
                                       ang=(-170, -10), life=(0.6, 1.1), size=(2, 4), g=800, floor=fl0 - 3)))
        self.at(7.0, lambda J: P.emit(0, X(25), fl0 - 4, 18, 'dust', '#8a8a8a', spd=(40, 180), ang=(-180, 0),
                                      life=(0.5, 0.9), size=(5, 10), g=-10, drag=2, jx=30))
        self.at(11.05, lambda J: (P.emit(2, X(41), fl2 - 8, 16, 'spark', '#FF5050', spd=(80, 260), ang=(-160, -20),
                                         life=(0.2, 0.4), size=(2, 3), g=400),
                                  P.emit(2, X(41), fl2 - 4, 12, 'dust', '#8a8a8a', spd=(30, 140), ang=(-180, 0),
                                         life=(0.4, 0.8), size=(5, 9), g=-10, drag=2)))
        self.at(14.2, lambda J: P.emit(2, X(64), fl2 - 4, 10, 'dust', '#8a8a8a', spd=(20, 100), ang=(-180, 0),
                                       life=(0.4, 0.8), size=(4, 8), g=-10, drag=2))
        self.at(16.15, lambda J: P.emit(2, X(66), PITB - 2, 16, 'dust', '#FF9AD2', spd=(30, 140), ang=(-180, 0),
                                        life=(0.4, 0.8), size=(4, 8), g=-10, drag=2))
        self.at(16.8, lambda J: P.emit(2, self.btn[0], self.btn[1], 20, 'spark', ['#FF2A2A', '#FFFFFF'],
                                       spd=(100, 320), ang=(100, 260), life=(0.2, 0.45), size=(2, 3), g=300))
        self.at(17.5, lambda J: P.emit(2, PORTAL_PIT[0], PORTAL_PIT[1], 40, 'ember', ['#00E5FF', '#FF7A00'],
                                       spd=(80, 300), ang=(0, 360), life=(0.4, 0.9), size=(2, 3), g=0, drag=1.5))
        self.at(19.3, lambda J: P.emit(2, PORTAL_PIT[0], PORTAL_PIT[1], 30, 'ember', ['#00E5FF', '#FF7A00'],
                                       spd=(60, 200), ang=(0, 360), life=(0.3, 0.7), size=(2, 3), g=0, drag=2))
        self.at(21.2, lambda J: P.emit(1, X(80.5), fl1 - 4, 18, 'dust', '#9a9a9a', spd=(40, 180), ang=(-180, 0),
                                       life=(0.5, 0.9), size=(5, 10), g=-10, drag=2))
        self.at(21.25, lambda J: P.emit(1, J[1]['head'][0], J[1]['head'][1] - 6, 14, 'sweat', '#BFF4FF',
                                        spd=(60, 180), ang=(-170, -10), life=(0.5, 0.9), size=(2, 3.5), g=600))
        self.at(24.45, lambda J: P.emit(1, PORTAL_EXIT[0], PORTAL_EXIT[1], 46, 'spark', ['#00E5FF', '#FF7A00',
                                                                                         '#FFFFFF'],
                                        spd=(150, 520), ang=(0, 360), life=(0.2, 0.6), size=(2, 3), g=100, jy=40))
        self.at(24.56, lambda J: (P.emit(1, X(95.0), fl1 - 60, 6, 'star', '#FFE14D', spd=(60, 160),
                                         ang=(180, 330), life=(0.5, 0.8), size=(5, 7), g=200),
                                  P.emit(1, X(95.0), fl1 - 60, 22, 'spark', '#FFFFFF', spd=(150, 400), ang=(0, 360),
                                         life=(0.15, 0.35), size=(2, 3), g=200)))
        self.at(25.72, lambda J: P.emit(1, X(100), fl1 - 80, 40, 'debris', ['#FFFFFF', '#FFD54A', '#FF7A00'],
                                        spd=(150, 520), ang=(-80, 60), life=(0.6, 1.2), size=(3, 6), g=700,
                                        floor=fl1 - 3, jy=50))
        self.at(25.72, lambda J: P.emit(1, 1785, TRACKS[1][0] + 70, 70, 'debris',
                                        ['#FF7A00', '#FFD700', '#FFFFFF', '#00E5FF'], spd=(150, 420),
                                        ang=(-170, -10), life=(1.0, 1.6), size=(3, 5), g=500, spin=12, jx=60))
        for m, ts in self.defuse.items():
            self.at(ts + 0.08, lambda J, m=m: P.emit(1, X(m), fl1 - 12, 14, 'spark', '#2EFF8A', spd=(60, 200),
                                                     ang=(-170, -10), life=(0.2, 0.4), size=(2, 3), g=300))

    # ------------------------------------------------------------ continuous emitters
    def emit(self, t, f, Js):
        P = self.P
        fl0, fl1 = TRACKS[0][1], TRACKS[1][1]
        if t < 5.2:
            hx = Js[0]['hip'][0]
            gy = fl0 - 18 + 3 * math.sin(t * 3)
            if f % 2 == 0:
                P.emit(0, hx + 26 * hn(f), gy + 4, 1, 'ember', ['#00E5FF', '#FFD700'], spd=(30, 90), ang=(70, 110),
                       life=(0.15, 0.3), size=(1.5, 2.5), g=0)
        elif f % 6 == 0:
            P.emit(0, RAIL_END + 30 * hn(f), fl0 - 8, 1, 'smoke', '#5a5a5a', spd=(10, 30), ang=(-110, -70),
                   life=(0.8, 1.3), size=(3, 6), g=-20)
        if f % 25 == 0:
            P.emit(0, RAIL_END, fl0 - 4, 3, 'spark', '#FFD700', spd=(60, 160), ang=(-160, -20), life=(0.1, 0.3),
                   size=(1.5, 2.5), g=400)
        if 4.0 <= t < 11.0 and f % 22 == 0:
            mx, my = Js[2]['m']
            P.emit(2, mx + 6, my - 4, 1, 'glyph', C[2], spd=(30, 60), ang=(-80, -50), life=(0.8, 1.2), size=(18, 22),
                   g=-10, txt=['♪', '♫'])
        if 17.5 <= t < 24.45 and f % 2 == 0:
            an = f * 0.7
            r = 40
            px, py = PORTAL_PIT
            P.emit(2, px + r * 0.5 * math.cos(an), py + r * math.sin(an), 1, 'ember', ['#00E5FF', '#FF7A00'],
                   spd=(40, 80), ang=(math.degrees(an) + 150, math.degrees(an) + 210), life=(0.3, 0.5),
                   size=(1.5, 2.5), g=0)
        if 24.4 <= t < 25.6 and f % 2 == 0:
            px, py = PORTAL_EXIT
            P.emit(1, px + 20 * hn(f), py + 50 * hn(f * 1.3), 1, 'ember', ['#00E5FF', '#FF7A00'], spd=(30, 90),
                   ang=(0, 360), life=(0.3, 0.5), size=(1.5, 2.5), g=0)
        if 7.6 <= t < 26.0 and f % 10 == 0:
            hx, hy = Js[0]['head']
            P.emit(0, hx, hy - 14, 1, 'smoke', '#d8d8d8', spd=(20, 60), ang=(-120, -60), life=(0.4, 0.7),
                   size=(3, 5), g=-40)
        if 4.0 <= t < 21.2 and f % 18 == 0:
            hx, hy = Js[1]['head']
            P.emit(1, hx - 6, hy - 6, 1, 'sweat', '#BFF4FF', spd=(40, 90), ang=(-160, -110), life=(0.4, 0.7),
                   size=(2, 3), g=500)
        for ts in self.strikes:
            if int(round(ts * 60)) == f:
                tx, ty = pickaxe_tip(Js[1])
                P.emit(1, tx, fl1 - 3, 10, 'debris', ['#6a5a40', '#8a7a5a'], spd=(80, 220), ang=(-160, -20),
                       life=(0.3, 0.6), size=(2, 3), g=900, floor=fl1 - 2)
                P.emit(1, tx, fl1 - 3, 6, 'spark', '#FFE14D', spd=(100, 250), ang=(-160, -20), life=(0.1, 0.25),
                       size=(1.5, 2.5), g=500)
        for ti in range(3):
            if f % 30 == ti * 9:
                P.emit(ti, X(100) + 14 * hn(f + ti), TRACKS[ti][1] - 30 - 120 * abs(hn(f * 0.7 + ti)), 1, 'ember',
                       mix(C[ti], '#FFFFFF', 0.4), spd=(5, 25), ang=(-120, -60), life=(0.8, 1.3), size=(1.5, 2.5),
                       g=-10)

    # ------------------------------------------------------------ props
    def back(self, cv, ti, t, f, Js):
        top, fl = TRACKS[ti]
        if ti == 0:
            off = (t * 140) % 40
            line(cv, X(0), fl - 3, RAIL_END, fl - 3, '#FFD700', 8, 0.35, blur=5)
            line(cv, X(0), fl - 3, RAIL_END, fl - 3, '#FFD700', 3, 0.9)
            x = X(0) + off
            while x < RAIL_END - 6:
                line(cv, x, fl - 3, x + 12, fl - 3, '#FFFFFF', 3, 0.8)
                x += 40
            poly(cv, [(RAIL_END - 4, fl - 7), (RAIL_END + 4, fl - 14), (RAIL_END + 2, fl - 3), (RAIL_END + 10, fl - 9),
                      (RAIL_END + 6, fl)], '#FFD700', 2, 0.9)
            text(cv, 'VIP TRACK', X(3), fl - 14, 13, '#FFD700', 'lab', align='l', a=0.6)
            if t >= 5.2:
                for side, sgn in ((-1, -1), (1, 1)):
                    u = clamp((t - 5.2) / 0.45)
                    x0 = RAIL_END + side * lerp(18, 34, u)
                    y0 = lerp(fl - 24, fl - 6, ein2(u))
                    cv.save()
                    cv.translate(x0, y0)
                    cv.rotate(sgn * 70 * eout(u))
                    rect(cv, -18, -6, 36, 12, '#8a7a2a', r=4)
                    rect(cv, -18, -6, 36, 12, '#FFD700', 0.6, w=1.5, r=4)
                    cv.restore()
        if ti == 1:
            self.block(cv, fl, t, Js)
        if ti in (1, 2):
            mines = MINES1 if ti == 1 else MINES2
            for k in range(int((56.5 - 38.0) / 1.0)):
                xx = X(38.0 + k)
                line(cv, xx, fl + 2, xx + 6, fl + 2, '#FF2A2A', 2, 0.35)
            text(cv, '☠', X(37.2), fl - 14, 16, '#FF5050', 'sym', a=0.8)
            for i, m in enumerate(mines):
                sq = 0.0
                if ti == 2 and m == 41.0 and t >= 11.0:
                    sq = 0.7 * smooth((t - 11.0) / 0.1) if t < 11.1 else 0.7 * math.exp(-6 * (t - 11.1)) * math.cos(
                        25 * (t - 11.1))
                draw_mine(cv, X(m), fl, t, phase=0.31 * i + 0.17 * ti,
                          defused=self.defuse.get(m) if ti == 1 else None, squash=sq)
        if ti == 2:
            self.pit(cv, fl, t)
        if ti == 1 and 24.35 <= t < 25.75:
            k = t - 24.35
            op = back(k / 0.18)
            cl = 1 - smooth((t - 25.4) / 0.3)
            draw_portal(cv, PORTAL_EXIT[0], PORTAL_EXIT[1], 24 * op * cl, 62 * op * cl, t)

    def block(self, cv, fl, t, Js):
        if t < 3.1:
            left = Js[1]['hip'][0] + 56
        else:
            left = SLOT_L
        top_y = fl - 80 + (80 * ein2((t - 3.1) / 0.2) if t >= 3.1 else 0.0)
        if top_y < fl:
            cv.save()
            cv.clipRect(skia.Rect.MakeLTRB(left - 2, 0, left + 62, fl))
            rect(cv, left, top_y, 60, 80, '#6d7076')
            rect(cv, left, top_y, 60, 80, '#9a9da3', w=2)
            line(cv, left + 6, top_y + 26, left + 54, top_y + 34, '#45474c', 2)
            line(cv, left + 10, top_y + 56, left + 50, top_y + 50, '#45474c', 2)
            cv.restore()
        else:
            rect(cv, SLOT_L, fl - 2, 60, 3, '#9a9da3')

    def pit(self, cv, fl, t):
        c = C[2]
        line(cv, PITL, fl, PITL, PITB + 14, c, 3, 0.6)
        line(cv, PITR, fl, PITR, PITB + 14, c, 3, 0.6)
        line(cv, PITL, PITB + 14, PITR, PITB + 14, c, 3, 0.6)
        sq = 0.0
        if 16.15 <= t < 16.6:
            sq = 0.5 * math.sin(math.pi * (t - 16.15) / 0.45)
        h = 14 * (1 - sq)
        rect(cv, PITL + 4, PITB + 14 - h, PITR - PITL - 8, h, '#FF3EA5', r=6)
        rect(cv, PITL + 4, PITB + 14 - h, PITR - PITL - 8, h, '#FFB3DA', 0.7, w=1.5, r=6)
        bx, by = self.btn
        on = t >= 16.8
        cc = '#00E5FF' if on else '#FF2A2A'
        pa = skia.Path()
        pa.addArc(skia.Rect.MakeLTRB(bx - 7, by - 7, bx + 7, by + 7), 90, 180)
        pa.close()
        cv.drawPath(pa, paint_(cc))
        radial(cv, bx, by, 16 + 3 * math.sin(t * 6), cc, 0.6)
        if 17.5 <= t < 24.75:
            op = eout((t - 17.5) / 0.3)
            cl = 1 - smooth((t - 24.45) / 0.3)
            draw_portal(cv, PORTAL_PIT[0], PORTAL_PIT[1], 18 * op * cl, 44 * op * cl, t)

    # ------------------------------------------------------------ attachments
    def extra(self, cv, ai, J, t, f, layer):
        if t >= self.end_t:
            return
        fl = TRACKS[self.actors[ai].track_at(t)][1]
        if ai == 0:
            if layer == 'back' and t < 5.2:
                hx = J['hip'][0]
                gy = fl - 30 + 3 * math.sin(t * 3)
                red = 5.0 <= t and int(t * 20) % 2 == 0
                cc = '#FF2A2A' if red else '#FFD700'
                radial(cv, hx, gy + 14, 34, '#00E5FF' if not red else '#FF2A2A', 0.5)
                rect(cv, hx - 40, gy, 80, 12, cc, 0.5, r=5, blur=6)
                rect(cv, hx - 40, gy, 80, 12, mix(cc, '#000000', 0.35), r=5)
                rect(cv, hx - 40, gy, 80, 12, cc, 1.0, w=2, r=5)
                text(cv, 'VIP', hx, gy + 6, 11, '#FFF6B0', 'lab')
            if layer == 'front':
                hx, hy = J['head']
                crown(cv, hx, hy - 34 + 3 * math.sin(t * 3), t, 0.95 if t < 5.2 else 0.75)
                if 7.0 <= t < 7.9:
                    dizzy_stars(cv, J, t, 1 - smooth((t - 7.5) / 0.4))
        elif ai == 1:
            if layer == 'front' and DIG_T0 - 0.2 <= t < 15.0:
                pickaxe(cv, J)
            if layer == 'back' or layer == 'front':
                pos = self.sack_pos(J, t)
                if pos and ((layer == 'back') == (3.4 <= t < 21.2)):
                    sack(cv, pos[0], pos[1], rot=pos[2])
        elif ai == 2 and layer == 'front' and 16.8 <= t < 17.8:
            dizzy_stars(cv, J, t, 1 - smooth((t - 17.4) / 0.4))

    def sack_pos(self, J, t):
        fl = TRACKS[1][1]
        if t < 3.25:
            left = J['hip'][0] + 56 if t < 3.1 else SLOT_L
            top_y = fl - 80 + (80 * ein2((t - 3.1) / 0.2) if t >= 3.1 else 0.0)
            return left + 30, top_y - 14, 0.0
        rest_x, rest_y = SLOT_L + 30, fl - 14
        hands = ((J['haL'][0] + J['haR'][0]) / 2, (J['haL'][1] + J['haR'][1]) / 2 - 6)
        backp = (J['neck'][0] - 16 * J['dir'], J['neck'][1] + 2)
        if t < 4.0:
            u = smooth(((t - 3.25) / 0.75 - 0.45) / 0.55)
            return lerp(rest_x, hands[0], u), lerp(rest_y, hands[1], u), 0.0
        if t < 9.5:
            return hands[0], hands[1], 0.0
        if t < 15.0:
            u = smooth((t - 9.5) / 0.3)
            return lerp(hands[0], backp[0], u), lerp(hands[1], backp[1], u), -20 * u
        if t < 21.2:
            u = smooth((t - 15.0) / 0.3)
            return lerp(backp[0], hands[0], u), lerp(backp[1], hands[1], u), -20 * (1 - u)
        u = clamp((t - 21.2) / 0.25)
        x0 = X(81.5) - 22
        return lerp(hands[0], x0, u), lerp(hands[1], fl - 15, ein2(u)), 30 * u


def paint_(c):
    from engine import paint
    return paint(c)


def pickaxe_tip(J):
    import math as m
    ex, ey = J['elR']
    hx, hy = J['haR']
    dx, dy = hx - ex, hy - ey
    L = m.hypot(dx, dy) or 1.0
    return hx + dx / L * 40, hy + dy / L * 40


SCENE = Luck
