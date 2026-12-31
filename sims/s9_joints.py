"""Звук стыков ролика s2d09: каждый переход звучит материалом своей сцены (голоса s9_voice.py), ровно под движение картинки (s9_seams.py). Фона и мелодии нет.
python3 s9_joints.py          → громкость, центр и длина каждого перехода
python3 s9_joints.py listen   → out/s2d09/joints.wav: все подряд через секунду"""
import math, sys
import numpy as np
import s9_voice as V
from s3_sound import SR
from s7_bridge import line, warm

TOP = .135; rg = np.random.default_rng(9); U = rg.uniform
def cut(a, sec): n = int(sec * SR); a = np.asarray(a, float)[:n].copy(); m = min(len(a), int(.35 * n)); a[len(a) - m:] *= np.linspace(1, 0, m) ** 1.5; return a
def run(n, sec, fn, g0=.4, g1=.8, p=.8, t0=.0, side=.8): return [(float(t), fn(i / max(1, n - 1), i), g0 + (g1 - g0) * i / max(1, n - 1), side * math.sin(1.7 * i + .4)) for i, t in enumerate(line(n, sec, p, t0))]


def web(): return run(10, .40, lambda u, j: V.string(.2 + .7 * u, 1.0, j), .55, .95, .85, .01)                                                    # хорда за хордой
def bridge(): return [(float(t), V.pileball(float(U(0, .8)), j), float(U(.35, .85)), float(U(-.9, .9))) for j, t in enumerate(np.sort(rg.beta(1.6, 1.5, 26)) * .46)] + [(.0, cut(V.steelgroan(.6, 1), .35), .45, 0)]      # ферма рассыпалась
def dragon(): return [(.0, cut(V.fold(2), .30), .75, 0)] + run(8, .30, lambda u, j: V.corner(.2 + .6 * u, j), .4, .7, 1.0, .06)                          # гармошка
def net(): return [(.0, cut(V.ropesnap(), .30), .45, -.2), (.04, V.swell(.34, 180, 900, .70, 1.4), .85, 0)] + run(6, .16, lambda u, j: V.netball(.2 + .5 * u, j), .3, .6, 1.0, .22)
def knot(): return run(8, .34, lambda u, j: V.roperub(u, j), .45, .8, .75, .0, .5) + [(.40, cut(V.tightened(), .35), .85, 0)]                             # петля затянулась
def cuts(): return [(-.01, cut(V.slicesfly(), .55), .85, 0)] + run(7, .22, lambda u, j: V.sliceland(.3 + .5 * u, j), .35, .55, 1.0, .12)
def magnet(): return [(float(t), V.filing(float(U(0, .4)), j), .16 + .22 * j / 30, float(U(-.9, .9))) for j, t in enumerate(line(30, .38, .62, .01))] + [(.40, cut(V.magneton(.8), .30), .80, .2)]
def quake(): return [(.0, cut(V.groundshake(.75), .45), .95, 0)] + run(6, .26, lambda u, j: V.slab(.35 + .4 * u, j), .5, .8, 1.0, .05)                       # пласты поехали
def hilbert(): return run(26, .44, lambda u, j: V.crease(.1 + .8 * u, j), .35, .65, .9, .0) + [(.44, V.lightrun(.8), .6, .5)]
def wind(): return [(-.03, V.swell(.50, 170, 1500, .52, 1.3), 1.0, 0), (.10, V.swell(.32, 300, 1900, .5, 1.6), .45, .7)]
def scale(): return [(.0, cut(V.plankgroan(), .40), .80, -.2)] + [(float(t), V.pingpong(float(U(.1, .9)), j), float(U(.3, .7)), .2 + .6 * t / .46) for j, t in enumerate(np.sort(rg.beta(2.2, 1.2, 18)) * .46)]
def slit(): return run(9, .36, lambda u, j: V.framegate(0, j), .45, .75, .72, .0, .4) + [(.05, cut(V.gridslide(), .36), .55, .1)]
def rose(): return [(float(t), V.handshake(.15 + .75 * j / 23, j), .35 + .35 * j / 23, .8 * math.cos(1.9 * j)) for j, t in enumerate(line(24, .42, .9, .0))] + [(.43, V.allhands(20), .55, 0)]
def bolt(): return [(float(t), V.spit(float(U(.2, .9)), j), float(U(.4, .9)), float(U(-.7, .7))) for j, t in enumerate(np.sort(rg.beta(1.1, 1.8, 16)) * .34)] + [(.02, cut(V.thunder(1, 1), .60), .55, 0)]
def ai(): return run(9, .30, lambda u, j: V.balancing(.2 + .6 * u, j), .5, .8, .9, .0, .5) + [(.33, V.stickfall(.3, 2), .85, -.5), (.02, V.swell(.32, 140, 700, .6, 1.4), .5, .3)]
def honey(): return [(float(t), V.cellpop(.15 + .7 * j / 21, j), .35 + .30 * math.sin(math.pi * (j + 1) / 23), .85 * math.sin(2.2 * j)) for j, t in enumerate(line(22, .40, .85, .0))] + [(.42, V.honeydrop(.4, 1), .75, .1)]
def maze(): return run(14, .42, lambda u, j: V.footstep(1 - u), .45, .8, .9, .0, .7) + [(.02, V.fork(.3, 1), .5, 0)]
def slide(): return [(.0, cut(V.rollrun(.40, 2), .42), .85, -.3), (.40, cut(V.arrive(0), .30), .85, .6)]
def tricks(): return [(float(t), V.lineroll(float(.2 + .6 * (j % 5) / 4), j), .40 + .25 * (j % 3 == 0), -.8 + 1.6 * j / 26) for j, t in enumerate(line(27, .42, .95, .0))] + [(.42, V.lineend(3), .7, .6)]
def golf(): return [(.0, cut(V.holed(2), .40), .85, .4), (.06, V.swell(.36, 160, 800, .75, 1.3), .60, .2)]
def swing(): return run(11, .42, lambda u, j: V.swung(.15 + .7 * u, j), .45, .8, .9, .0, .7)
def slime(): return [(.03 + .11 * j, V.squish(.2 + .2 * j, j), .60 + .08 * j, .5 * (-1) ** j) for j in range(4)] + [(.0, cut(V.ooze(.5, 1), .45), .65, 0)]
def hearts(): return [(.075, V.heart(2, 0), .75, 0), (.215, V.heart(2, 1), 1.0, 0), (.26, V.swell(.24, 150, 700, .7, 1.4), .45, 0)]
def three(): return [(.02 + .11 * j, cut(V.starpass(.3 + .3 * j, j), .42), .55 + .1 * j, .6 * (j - 1)) for j in range(3)]
def table(): return run(12, .36, lambda u, j: V.wheel(int(1 + 6 * u), j), .40, .70, .85, .0, .6) + [(.38, cut(V.closing(1, 2), .50), .80, 0)]


HOW = {f"s{n:02d}": f for n, f in {2: web, 3: scale, 4: magnet, 5: golf, 7: three, 8: maze, 9: rose, 10: dragon, 11: cuts, 12: swing, 13: net, 14: tricks, 15: wind, 16: hearts, 17: knot, 18: honey, 19: bolt, 20: bridge, 21: slit, 22: ai, 23: slide, 24: slime, 25: table, 26: hilbert, 28: quake}.items()}


def one(f):
    """Стык после сцены f: (с какой секунды от стыка, стерео)."""
    global rg, U
    rg = np.random.default_rng(909 + int(f[1:])); U = rg.uniform; E = HOW[f](); t0 = min(t for t, *_ in E); n = max(int((t - t0) * SR) + len(a) for t, a, *_ in E); o = np.zeros((n, 2))
    for t, a, g, x in E: i = int((t - t0) * SR); th = (x * .8 + 1) * math.pi / 4; o[i:i + len(a)] += np.outer(np.asarray(a, float) * g, (math.cos(th), math.sin(th)))
    o = np.stack([warm(c, 1.5) for c in o.T], 1); w = int(.05 * SR); e = np.sqrt(np.convolve((o ** 2).mean(1), np.ones(w) / w, "same")).max(); return float(t0), o * min(TOP / e, .40 / np.abs(o).max())


def sound(k):
    from s9_join import ORDER
    return one(ORDER[k - 1]) if ORDER[k - 1] in HOW else None


if __name__ == "__main__":
    R = np.zeros((SR * (len(HOW) + 1), 2))
    for k, f in enumerate(HOW, 1):
        t0, o = one(f); q = np.fft.rfftfreq(len(o), 1 / SR); p = np.abs(np.fft.rfft(o.mean(1))) ** 2; w = int(.05 * SR); e = np.sqrt(np.convolve((o ** 2).mean(1), np.ones(w) / w, "same")).max(); i = int((k - .5) * SR); m = min(len(o), len(R) - i); R[i:i + m] += o[:m]; print(f"{f} {HOW[f].__name__:8s} с {t0:+.2f} длина {len(o) / SR:.2f} пик {np.abs(o).max():.2f} сила {e:.3f} центр {(p * q).sum() / p.sum():.0f} Гц, выше 3 кГц {p[q > 3000].sum() / p.sum():.3f}")
    if "listen" in sys.argv: from sound_kit import save; from s3_base import HERE; save(HERE / "out" / "s2d09" / "joints.wav", R)
