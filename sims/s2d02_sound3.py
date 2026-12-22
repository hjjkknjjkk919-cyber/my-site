"""Звук №13 «CRACKING ICE» и №14 «FIRE VS WATER» на том же движке, что №1–10: удары ведут мелодию, фонового шума нет.
События — python3 s2d02_events.py ice fire; звук — python3 s2d02_sound3.py [ice fire]  →  out/s2d02/snd/ice.wav, fire.wav + замер."""
import json, math, sys, time
import numpy as np
from s2d02_sound import Ev, OUT, boom, bridge, finale, hook, score, thin
from s2d02_sound2 import TH as TH2
from sound_kit import SR, Track, air, report, save

TH = dict(ice=dict(TH2[15]), fire=dict(TH2[13]))
HS = lambda e: (lambda hv: (hv - e.HV0) * __import__("autocam").HS)


def sizzle(sec, seed=1, k=1.0):
    """«Пшш»: капля упала на уголёк — короткое мягкое шипение без свиста."""
    n = int(sec * SR); u = np.linspace(0, 1, n); return air(sec, 3000 * k, 1300 * k, .8, seed)[:n] * np.exp(-5.0 * u) * np.minimum(1, u * sec / .006) * np.minimum(1, (1 - u) * 12)


def s_ice(T, e, th):
    """Озеро: каждый удар — хруст льдинки и стеклянная нота, трещины всё ниже; лёд «держится» — скрип всё чаще; слом — большой хруст и всплеск; дальше льдины звенят в воде."""
    cr, hit, fl = e.of("crack"), e.of("hit"), e.of("floe"); tc, tb = (float(e.t[e.of(q)[0]]) for q in ("crit", "crash")); rg = T.rg; now = score(T, e, th, np.sort(np.r_[cr, hit, fl]), until=e.done, gain=.54)
    for i in thin(e, cr, 9): t, x, q = e.t[i], e.x[i], e.prog(e.t[i]); T.fol(t, "ice", .20 + .10 * e.p[i], x, 4 - 8 * q, bright=.75); T.fol(t + .025, "tick", .08, x, 5 - 6 * q, bright=.7); T.low(t, now(t)[1], .18, x)
    for i in thin(e, hit[e.t[hit] < tc], 6): T.fol(e.t[i], "marble", .07, e.x[i], 3 + 3 * e.prog(e.t[i]), bright=.65)
    for t in np.arange(e.T0 + 1.2, tc, 1.35): x = float(rg.uniform(-.6, .6)); [T.fol(t + .09 * a, "drop", .10, x, -9 + 3 * a, bright=.5, wet=.45) for a in range(3)]                               # подо льдом проплыл карп: «буль-буль-буль»
    for a in range(11): t = tc + (tb - tc) * (a / 11) ** .72; T.fol(t, "ice", .15 + .022 * a, .7 * math.sin(a * 2.1), -5 + 1.0 * a, bright=.7); T.note(t + .004, "icebell", 72 + a, .16 + .014 * a, .5 * math.sin(a * 2.1), wet=.5, dur=.4, tag="рост")
    boom(T, e, th, now, tb, (("ice", .85, -7), ("plate", .42, -7), ("slime", .42, -7), ("chime", .12, 0)))
    for a in range(9): T.fol(tb + .10 + .085 * a, "drop", .34 - .025 * a, .6 * math.sin(a * 1.9), -8 + 1.7 * a, wet=.4); T.fol(tb + .06 + .07 * a, "ice", .30 - .028 * a, -.6 * math.sin(a * 1.7), -3 + a, bright=.8)       # брызги и осколки
    for i in thin(e, fl, 9): t, x, q = e.t[i], e.x[i], e.prog(e.t[i]); T.fol(t, "cup", .13, x, 1 + 4 * q, wet=.4, bright=.65); T.fol(t + .03, "drop", .13, x, -4 + 6 * q); T.low(t, now(t)[1], .16, x)
    for i in thin(e, hit[e.t[hit] > tb], 6): T.fol(e.t[i], "marble", .07, e.x[i], 2 + 4 * e.prog(e.t[i]), bright=.6)
    T.swarm(*e.rate(np.r_[cr, fl, hit]), th["bed"], .14, 3); V = HS(e)                                                                                                                       # хук: скользят по льду, врезались — первая трещина
    for hv, d, x in ((.52, .42, -.5), (.66, .28, .5)): T.put(max(0.0, V(hv)), air(d * 1.1, 1900, 700, .6, 5) * np.hanning(int(d * 1.1 * SR)), .16, x, .3, tag="воздух", keep=True)
    T.fol(V(.96), "wood", .30, 0, 3); T.fol(V(.96) + .01, "slime", .34, 0, 1); T.low(V(.96), 60, .5, 0, 90); T.fol(V(1.32), "ice", .55, 0, -4, keep=True); [T.fol(V(1.32) + .05 + .045 * a, "ice", .22 - .03 * a, .3 * (-1) ** a, 1 + 1.6 * a, bright=.8) for a in range(6)]
    k = np.linspace(0, 1, 14)                                                    # финал: круг замерзает — дорожка ледяных колокольчиков
    for a, u in enumerate(k): T.note(e.done + .25 + 1.05 * u, "icebell", 72 + (0, 3, 7, 12, 15, 19, 24)[a % 7], .15 * (1 - .4 * u), .8 * math.sin(a * 1.3), wet=.65, dur=.6, tag="перелив")
    return now


def s_fire(T, e, th):
    """Огонь и вода: удар — щелчок уголька слева или капля справа и тихое «пшш»; пока ведёт огонь — теплее и ниже, вода отыгрывается — звонче; в конце тёплый выдох пара."""
    import s2d02_fire as F
    sp, hit = e.of("split"), e.of("hit"); now = score(T, e, th, np.sort(np.r_[sp, hit]), until=e.done, gain=.54); t1, t2 = e.T0 + F.T_FIRE + .4, e.T0 + F.T_YIN; rg = T.rg
    for n, i in enumerate(thin(e, sp, 9)):
        t, x, q = e.t[i], e.x[i], e.prog(e.t[i]); fire = t < t1 or (t > t2 and n % 2 == 0); s = -.35 if fire else .35
        if fire: T.fol(t, "cork", .20, x * .5 + s, -4 + 4 * q, bright=.7); T.fol(t + .012, "tick", .10, x * .5 + s, -5 + 4 * q, bright=.6)
        else: T.fol(t, "drop", .30, x * .5 + s, -5 + 8 * q); T.fol(t + .012, "pop", .13, x * .5 + s, 2 + 4 * q)
        T.low(t, now(t)[1], .20, x)
        if n % 2 == 0 or e.prog(t) < .4: T.put(t + .012, sizzle(.20, 7 + n % 5, .9 + .3 * q), .085, x * .5, .3, tag="пар")
    for i in thin(e, hit, 6): T.fol(e.t[i], "marble", .07, e.x[i], 0 + 5 * e.prog(e.t[i]), bright=.6)
    T.low(t1, now(t1)[2] + 36, .7, 0, 200); T.fol(t1, "hydro", .16, .2, -3, wet=.4, bright=.5, keep=True)                                                                                    # вода отыгрывается: волна капель вверх
    for a in range(12): T.fol(t1 + .05 + .05 * a, "drop", .30 - .012 * a, -.6 + .1 * a, -8 + 1.4 * a, wet=.35)
    for a, m in enumerate((65, 69, 72, 77, 81, 84)): T.note(t2 + .07 * a, "waterglass" if a % 2 else "ember", m, .24, .5 * (-1) ** a, wet=.55, tag="перелив")                                                        # начал складываться инь-ян
    T.swarm(*e.rate(np.r_[sp, hit]), th["bed"], .15, 1); boom(T, e, th, now, e.done, (("hydro", .22, -4), ("cork", .55, -6), ("slime", .30, -6), ("chime", .18, 0)))
    T.put(e.done + .03, sizzle(1.0, 3, .8), .16, 0, .4, prio=1.0, tag="пар", keep=True); V = HS(e)                                                                                             # тёплый «пшш» — ничья
    T.fol(V(.82), "kiss", .26, 0, 2, keep=True); T.put(V(.82) + .03, sizzle(.55, 9, 1.0), .22, 0, .35, prio=1.0, tag="пар", keep=True); T.low(V(.82), 53, .45, 0, 110)                      # хук: чмок — и облачко пара
    return now


def make(k):
    e, th = Ev(k), TH[k]; T = Track(e.end, seed=113 + (k == "fire"), room=th["room"]); hook(T, e, k, th); now = dict(ice=s_ice, fire=s_fire)[k](T, e, th); bridge(T, e, th); finale(T, e, k, th, now); return T.render(th.get("aim"), (e.T0, e.peak)), T, e


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for k in sys.argv[1:] or TH:
        a = time.time(); o, T, e = make(k); save(OUT / f"{k}.wav", o); print(json.dumps(report(o, f"№{k}"), ensure_ascii=False, default=float), f"нот мелодии {T.notes}, конец {e.end:.2f}, {time.time() - a:.0f} с\n    слой:", T.lv, "верх ×", T.crisp, flush=True)
