"""Звук стыков ролика s2d02 на движке sound_kit: заставки «НАЗВАНИЕ #N», тизер, триллион и колыбельная финального экрана.
Заставка: моти прыгает по буквам первыми нотами СЛЕДУЮЩЕЙ механики её же инструментом (она следом — терцией выше), соскальзывает, люк, «пуф».
Запуск: python3 s2d02_cards.py  →  out/s2d02/snd/card_<номер>.wav, end.wav, teaser.wav + замер"""
import json, math, sys
import numpy as np
from mochi_style import Transition
from sound_kit import SR, Track, air, harmony, loudness, report, save, tune
from s2d02_sound import HAB, OUT, TH as TH1, chomp
from s2d02_sound2 import TH as TH2
import s2d02_late as L

TDUR = L.TDUR; R = Transition.R; DL = Transition.DL
THEME = {1: TH1[1], 2: TH1["katana"], **{k + 1: TH1[k] for k in range(2, 11)}, **{L.num(q[0]): TH2[q[2]] for q in L.LATE}, 14: TH2[15]}               # номер в ролике → тема механики


def fade(o, a=.004, b=.5): n = int(a * SR); m = int(b * SR); o = o.copy(); o[:n] *= np.linspace(0, 1, n)[:, None]; o[-m:] *= (np.linspace(1, 0, m) ** 2)[:, None]; return o


def card(n):
    """Заставка механики n: 4.2 с + хвост."""
    th = THEME[n]; T = Track(TDUR + .7, seed=300 + n, room=th["room"]); inst = th["inst"]; ns = [m for m, _ in th["tune"] if m][:4]; dur = max(.6, th.get("dur", 1.0)); T.put(.02, air(.75, 900, 320, .7, n) * np.hanning(int(.75 * SR)), .10, -.3, .3, tag="воздух"); T.fol(.10, "paper", .10, -.4, -3, wet=.4, bright=.5)
    third = lambda m: m + (3 if (m - th["key"]) % 12 in ((2, 4, 7, 9, 11) if not th["minor"] else (0, 2, 5, 7, 9)) else 4)                                                # терция выше внутри лада
    for a, t in enumerate(Transition.T_LAND):
        for w, (dt, up, g, x) in enumerate(((0, False, .56, -.45), (DL, True, .34, -.30))):
            q = R(t + dt) + .012; m = third(ns[a]) if up else ns[a]; px = x + .42 * a; T.note(q, inst, m, g, px, wet=.45, dur=dur); T.fol(q - .004, "bounce", .15 - .05 * w, px, 3 + 2 * a + 3 * w, bright=.7); T.low(q, m, .26 - .10 * w, px, 60)
    t = R(1.58); T.note(t, inst, ns[3], .30, .5, wet=.45, dur=dur); T.fol(t, "bounce", .10, .5, 6); T.fol(R(1.62), "slime", .20, .6, 1, bright=.8)                                                                        # подпрыгнул на цифре и соскользнул
    c = harmony(th["tune"], th["bar"], th["key"], th["minor"], th.get("pickup", 0))[0]; lad = sorted({12 * o + v for o in range(3, 8) for v in c}); hi = [v for v in lad if v <= ns[0] + 12][-6:]
    for a, m in enumerate(reversed(hi)): T.note(R(1.76) + .052 * a, inst, m, .26 * (1 - a / 12), .62, wet=.5, dur=.55 * dur, tag="перелив")                                       # провалились: перелив вниз
    t = R(1.95 + DL); T.fol(t, "cork", .34, .62, -4, keep=True); T.low(t, c[0] + 36, .55, .3, 130); T.fol(t + .01, "hydro", .03, .6, 2, wet=.3, bright=.4); [T.note(t + .03 + .05 * a, inst, m, .20, .62 - .2 * a, wet=.65, dur=dur, tag="перелив") for a, m in enumerate(hi[-3:])]
    o = T.render(dict(живые=-7.0, реверб=-8.0), (.3, TDUR - .3)); return fade(o) * 10 ** (-3.8 / 20), T


def teaser(cuts, sec, trap0=True):
    """Нарезка: на каждую склейку — нота «Хабанеры» и хлопок капкана; к концу — подъём."""
    T = Track(sec + .5, seed=77, room=1.6); ns = [m for m, _ in tune(HAB[0]) if m][: len(cuts) + 1]; ts = [0.0] + list(cuts)
    for a, (t, m) in enumerate(zip(ts, ns)):
        k = a / max(1, len(ts) - 1); T.note(t + .012, "pizz", m, .56, .35 * (-1) ** a, wet=.45); T.note(t + .012, "pizz", m - 12, .26, 0, wet=.35, tag="аккорд"); T.low(t + .012, m, .50 + .2 * k, 0, 110); T.fol(t + .012, "wood", .24 + .10 * k, 0, -6, bright=.6, keep=True); T.fol(t + .02, "cork", .22 + .1 * k, 0, -5)
        for j in range(3 + a): T.fol(t + .10 + .30 * j / (3 + a), "pop", .15, .7 * math.sin(j * 2.1 + a), -5 + a + 1.2 * j)
    g = np.arange(0, sec, .05); T.swarm(g, 30 + 190 * (g / sec) ** 2, "rice", .20, 2); t = ts[-1] + .42; T.breath(t + .02, .12)
    for a, m in enumerate((69, 74, 77, 81)): T.note(t + .03 + .045 * a, "pizz", m, .40, .3 * (-1) ** a, wet=.55, tag="перелив")
    T.low(t + .03, 38, .8, 0, 220); return fade(T.render(None, (0, sec)), .003, .35) * 10 ** (-1.5 / 20), T


def ending():
    """Счётчик бежит — бусины и вибрафон вверх; удар в триллион; капкан выглянул; потом колыбельная, по ноте на звезду."""
    T = Track(L.END, seed=88, room=2.6); H_ = L.T_HIT; n = 26
    for a in range(n):
        t = .15 + (H_ - .22) * (a / (n - 1)) ** .74; T.fol(t, "marble", .16 + .006 * a, .5 * math.sin(a * 1.3), -4 + .4 * a); a % 2 == 0 and T.note(t + .004, "vibes", (55, 60, 64, 67, 72, 76, 79, 84, 88, 91, 96, 100, 103)[a // 2] - 5, .20 + .012 * a, .5 * math.sin(a), wet=.5, dur=.5)
    g = np.arange(.1, H_, .05); T.swarm(g, 20 + 200 * (g / H_) ** 2, "sand", .20, 3); T.breath(H_, .16); T.low(H_, 43, 1.0, 0, 320); T.fol(H_, "cork", .40, 0, -7, keep=True); T.fol(H_ + .01, "cup", .30, 0, 0, wet=.6, keep=True); T.fol(H_ + .02, "chime", .30, 0, 0, wet=.6, keep=True)
    for a, m in enumerate((55, 62, 67, 71, 74, 79, 83, 86, 91)): T.note(H_ + .012 + .05 * a, "vibes", m, .46 * (1 - a / 22), .6 * math.sin(a * 1.2), wet=.6, tag="перелив"); T.note(H_ + .03 + .05 * a, "softglass", m + 12, .16, -.6 * math.sin(a * 1.2), wet=.65, tag="перелив")
    g = np.arange(H_, H_ + 2.2, .05); T.swarm(g, 240 * np.exp(-(g - H_) / .6), "sugar", .20, 5); t = L.T_TRAP                                                            # капкан вынырнул: «плюх-боинг», две ноты «Хабанеры»
    T.fol(t, "drop", .40, 0, -8, keep=True); T.fol(t + .05, "bounce", .30, 0, -5); T.low(t, 50, .5, 0, 120); T.note(t + .06, "jelly", 67, .26, 0, wet=.35, dur=.7, tag="рост")
    for a, (m, d) in enumerate(tune(HAB[1].split(" | ")[0]) + tune(HAB[1].split(" | ")[1])[:3]): T.note(t + .55 + .40 * sum(q for _, q in (tune(HAB[1].split(" | ")[0]) + tune(HAB[1].split(" | ")[1]))[:a]), "lovebox", m + 17, .34, .3 * (-1) ** a, wet=.6)
    for j, (t, m, d) in enumerate(L.lullaby()):                                 # колыбельная: стеклянный молоточек и вибрафон, на каждую ноту вспыхивает звезда
        T.note(t, "softglass", m, .42, .5 * math.sin(j * 1.9), wet=.6); T.fol(t, "drop", .05, .5 * math.sin(j * 1.9), 6, wet=.5)
        if j % 7 in (0, 2, 4): T.note(t, "vibes", m - (12 if j % 7 else 24), .26, 0, wet=.5, tag="аккорд"); T.low(t, m, .14, 0, 80)
    o = T.render(dict(живые=-9.0, реверб=-7.0, аккорды=-7.0), (0, L.T_OFF)); q = np.interp(np.arange(len(o)) / SR, [0, L.T_OFF, L.T_LULL + 2, L.END - 1.6, L.END], [1, .95, .72, .60, 0]); return o * q[:, None], T


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); job = sys.argv[1:] or ["cards", "end"]
    if "cards" in job:
        for n in [int(a) for a in job if a.isdigit()] or range(2, L.NUM["end"]): o, T = card(n); save(OUT / f"card_{n}.wav", o); print(json.dumps(report(o, f"заставка {n} {THEME[n]['name']}"), ensure_ascii=False), flush=True)
    if "end" in job: o, T = ending(); save(OUT / "end.wav", o); print(json.dumps(report(o, "концовка"), ensure_ascii=False), flush=True)
