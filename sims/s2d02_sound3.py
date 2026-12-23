"""Звук «CRACKING ICE» (в ролике №14) на том же движке, что №1–10: шарик ударился о край озера — ледяной колокольчик на ноте «Щедрика»,
лёд треснул — «наледь» (хруст и хлопок). Фоновой музыки нет. Запуск: python3 s2d02_sound3.py  →  out/s2d02/snd/ice.wav + ice.json
(«FIRE VS WATER» из ролика убран, на новый движок не переведён: старый звук — в истории git.)"""
import os; [os.environ.setdefault(q, "1") for q in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")]      # четыре механики сразу: иначе потоки душат друг друга
import math, sys, time
import numpy as np
import autocam
from s2d02_sound import Ev, OUT, boom, bubbles, drop, finale, finish, hook, music, off
from s2d02_sound2 import TH as TH2
from sound_kit import SR, Track, air

TH = dict(ice=dict(TH2[15]))


def s_ice(T, e, th):
    """Озеро: удар о край — нота; трещина — хруст-хлопок, чем тоньше лёд, тем ниже; «держится» — скрип всё чаще; слом — большой хруст и всплеск; дальше хлопают льдины."""
    cr, fl = e.of("crack"), e.of("floe"); tc, tb = (float(e.t[e.of(q)[0]]) for q in ("crit", "crash")); hush = ((tc, tb + 1.0),)
    now = music(T, e, th, until=e.done, skip=hush); bubbles(T, e, th, now, np.sort(np.r_[cr, fl]), "наледь", until=e.done, skip=hush, sem=(3, -4))
    for i in fl[::3]:                                                           # после слома под льдиной вода: тихий «бульк» между нотами
        if off(T, e.t[i], .08) and min((abs(v - e.t[i]) for v in T.popt), default=9) > .07: T.fol(e.t[i], "drop", .07, e.x[i], -4 + 6 * e.prog(e.t[i]), bright=.7)
    for a in range(11): t = tc + (tb - tc) * (a / 11) ** .72; T.pop(t, "наледь", .60 + .03 * a, .7 * math.sin(a * 2.1), -6 + 1.1 * a)                                                   # лёд трещит всё чаще…
    boom(T, e, th, now, tb, (("ice", .85, -7), ("plate", .34, -7), ("slime", .30, -7), ("chime", .10, 0)))                                                                               # …и проваливается
    for a in range(6): T.fol(tb + .20 + .124 * a, "drop", .16 - .014 * a, .6 * math.sin(a * 1.9), -8 + 1.7 * a, wet=.4)                                                                   # брызги
    V = lambda hv: (hv - e.HV0) * autocam.HS                                    # хук: скользят по льду, врезались — первая трещина
    for hv, d, x in ((.52, .42, -.5), (.66, .28, .5)): T.put(max(0.0, V(hv)), air(d * 1.1, 1900, 700, .6, 5) * np.hanning(int(d * 1.1 * SR)), .10, x, .3, tag="воздух", keep=True)
    T.fol(V(.96), "wood", .24, 0, 3); T.low(V(.96), 60, .5, 0, 90); T.knock(V(.96) + .004, th["inst"], 84, .9, 0, .4); T.fol(V(1.32), "ice", .40, 0, -4, keep=True); [T.pop(V(1.32) + .07 + .062 * a, "наледь", .85 - .1 * a, .3 * (-1) ** a, 1 + 2 * a) for a in range(4)]; return now


def make(k="ice"):
    e, th = Ev(k), TH[k]; T = Track(e.end, seed=113, room=th["room"]); hook(T, e, k, th); now = s_ice(T, e, th); drop(T, e); finale(T, e, k, th, now); return T.render(th.get("aim"), (e.T0, e.done)), T, e


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); a = time.time(); o, T, e = make(); sys.exit(0 if finish("ice", o, T, e, (e.T0 + .1, e.done), time.time() - a) else 1)
