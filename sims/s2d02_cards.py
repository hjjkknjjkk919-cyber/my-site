"""Звук стыков ролика s2d02 на движке sound_kit: заставки «НАЗВАНИЕ #N», тизер, триллион и колыбельная финального экрана.
Правило то же: нота звучит только от касания. Заставка: моти прыгает по буквам — каждое приземление выбивает ноту СЛЕДУЮЩЕЙ механики
её же стенкой (подружка следом — терцией выше), хлопает её же «поп»; соскальзывает, люк, «пуф».
Запуск: python3 s2d02_cards.py  →  out/s2d02/snd/card_<номер>.wav, end.wav;  python3 s2d02_cards.py teaser  →  teaser.wav; рядом .json с замером"""
import os; [os.environ.setdefault(q, "1") for q in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")]      # четыре механики сразу: иначе потоки душат друг друга
import math, sys, time
from types import SimpleNamespace as NS
import numpy as np
from mochi_style import Transition
from sound_kit import SR, Track, air, harmony, tune
from s2d02_sound import HAB, OUT, TH as TH1, chomp, finish
from s2d02_sound2 import TH as TH2
import s2d02_late as L

TDUR = L.TDUR; R = Transition.R; DL = Transition.DL; CUTS = [q / 30 for q in range(13, 92, 13)]; TSEC = 3.83                                                   # склейки тизера и его длина
THEME = {1: TH1[1], 2: TH1["katana"], **{k + 1: TH1[k] for k in range(2, 11)}, **{L.num(q[0]): TH2[q[2]] for q in L.LATE}, 14: TH2[15]}               # номер в ролике → тема механики


def fade(o, a=.004, b=.5): n = int(a * SR); m = int(b * SR); o = o.copy(); o[:n] *= np.linspace(0, 1, n)[:, None]; o[-m:] *= (np.linspace(1, 0, m) ** 2)[:, None]; return o


def card(n):
    """Заставка механики n: 4.2 с + хвост."""
    th = THEME[n]; T = Track(TDUR + .7, seed=300 + n, room=th["room"]); inst, pop = th["inst"], th["pop"]; ns = [m for m, _ in th["tune"] if m][:4]; hi_ = min(.5, th["tau"][1]); T.put(.02, air(.75, 900, 320, .7, n) * np.hanning(int(.75 * SR)), .06, -.3, .3, tag="воздух"); T.fol(.10, "paper", .07, -.4, -3, wet=.4, bright=.5)
    third = lambda m: m + (3 if (m - th["key"]) % 12 in ((2, 4, 7, 9, 11) if not th["minor"] else (0, 2, 5, 7, 9)) else 4)                                                # терция выше внутри лада
    lands = [R(t + dt) + .012 for t in Transition.T_LAND for dt in (0, DL)]
    for a, t in enumerate(Transition.T_LAND):
        for w, (dt, up, g, x) in enumerate(((0, False, 1.0, -.45), (DL, True, .72, -.30))): q = R(t + dt) + .012; m = third(ns[a]) if up else ns[a]; px = x + .42 * a; T.knock(q, inst, m, g, px, hi_, wet=.4); T.low(q, m, .30 - .12 * w, px, 60)
    s = sorted(lands)
    for a, (u, v) in enumerate(zip(s[1::2], s[2::2] + [R(1.58)])):               # между прыжками — хлопки этой механики: «поп», «поп-поп»
        for j, f in enumerate(((.5,), (.36, .68), (.5,))[a % 3]): (v - u) > .16 and T.pop(u + (v - u) * f, pop, .85 - .1 * j, .5 * (-1) ** (a + j), -2 + 3 * a + 3 * j)
    t = R(1.58); T.knock(t, inst, ns[3], .85, .5, hi_, wet=.4); T.low(t, ns[3], .28, .3, 70); T.fol(R(1.62) + .05, "slime", .16, .6, 1, bright=.8)                                       # подпрыгнул на цифре и соскользнул
    c = harmony(th["tune"], th["bar"], th["key"], th["minor"], th.get("pickup", 0))[0]; h = R(1.95 + DL); a0 = R(1.76) + .03
    for a in range(5): u = a0 + .072 * a; u < h - .05 and T.pop(u, pop, .80 - .06 * a, .62, 7 - 2.6 * a)                                                                               # провалились: «блоп-блоп» вниз
    T.fol(h, "cork", .24, .62, -4, keep=True); T.low(h, c[0] + 36, .6, .3, 140); [T.knock(h + .07 + .085 * a, inst, 12 * (ns[0] // 12) + (c[a] - ns[0]) % 12 + ns[0] % 12, .55 - .08 * a, .62 - .3 * a, hi_, wet=.5) for a in range(3)]                    # люк захлопнулся — стенка отозвалась аккордом
    o = T.render(None, (.3, TDUR - .3)); return fade(o) * 10 ** (-3.0 / 20), T


def teaser(cuts=CUTS, sec=TSEC):
    """Нарезка: на каждую склейку — хлоп капкана и нота «Хабанеры»; между склейками лопаются шарики, каждый раз больше и голосом другой механики."""
    T = Track(sec + .5, seed=77, room=1.4); ns = [m for m, _ in tune(HAB[0]) if m][: len(cuts) + 1]; ts = [0.0] + list(cuts); voice = ("рот", "клинок", "пупырка", "брызги", "пробка", "бутон", "наледь", "люк")
    for a, (t, m) in enumerate(zip(ts, ns)):
        k = a / max(1, len(ts) - 1); chomp(T, t + .012, .30 + .15 * k, m, False); T.low(t + .012, m, .35, 0, 120); T.knock(t + .014, "pizz", m, 1.15, .35 * (-1) ** a, .30, wet=.35); n = 2 + a // 2; z = (ts[a + 1] if a + 1 < len(ts) else sec) - t
        for j in range(n): T.pop(t + .105 + (min(z, .52) - .24) * j / max(1, n - 1), voice[a % 8], .92 + .05 * j / n, .7 * math.sin(j * 2.1 + a), -4 + a + 2 * j)
    t = ts[-1] + .56; T.breath(t, .12); T.low(t, 38, .85, 0, 220); [T.knock(t + .09 * a, "pizz", m, .9 - .08 * a, .3 * (-1) ** a, .30, wet=.45) for a, m in enumerate((69, 74, 77))]; return fade(T.render(None, (0, sec)), .003, .30) * 10 ** (-1.0 / 20), T


def ending():
    """Счётчик бежит: разряды стучат (вибрафон вверх) и хлопают; удар в триллион; капкан выглянул; потом колыбельная — вспыхнула звезда, прозвучала нота."""
    T = Track(L.END, seed=88, room=2.4); H_ = L.T_HIT; n = 20; V = (55, 60, 64, 67, 72, 76, 79, 84, 88, 91)
    for a in range(n):
        t = .15 + (H_ - .30) * (a / (n - 1)) ** .78; x = .5 * math.sin(a * 1.3)
        if a % 2 == 0: T.knock(t, "vibes", V[a // 2] - 5, .85 + .012 * a, x, .22, wet=.4); T.low(t, V[a // 2] - 5, .22, x, 70)
        else: T.pop(t, "зерно" if a < 9 else "рот", .80 + .015 * a, -x, -6 + .8 * a)
    T.breath(H_, .16); T.low(H_, 43, 1.0, 0, 320); T.fol(H_, "cork", .34, 0, -7, keep=True); T.fol(H_ + .01, "cup", .22, 0, 0, wet=.5, keep=True); T.fol(H_ + .02, "chime", .16, 0, 0, wet=.6, keep=True)
    for a, m in enumerate((55, 62, 67, 71, 74, 79, 83, 86, 91)): T.knock(H_ + .10 + .124 * a, "vibes", m, .95 - .03 * a, .6 * math.sin(a * 1.2), .5, wet=.5); T.pop(H_ + .162 + .124 * a, ("рот", "бутон", "пробка")[a % 3], .85 - .05 * a, -.7 * math.sin(a * 1.2), -5 + 1.8 * a)      # звёзды разлетаются: нота — хлопок
    t = L.T_TRAP; T.fol(t, "drop", .34, 0, -8, keep=True); T.fol(t + .05, "bounce", .24, 0, -5); T.low(t, 50, .5, 0, 120); T.pop(t + .20, "рот", .9, 0, 2)                       # капкан вынырнул: «плюх-боинг» и строчка «Хабанеры»
    q = 0.0
    for a, (m, d) in enumerate(tune(HAB[1].split(" | ")[0]) + tune(HAB[1].split(" | ")[1])[:3]): u = t + .55 + .40 * q; T.knock(u, "lovebox", m + 17, .85, .3 * (-1) ** a, .5, wet=.5); a % 2 and T.pop(u + .20, "рот", .60, -.4 * (-1) ** a, 3 + a); q += d
    for j, (t, m, d) in enumerate(L.lullaby()):                                 # колыбельная: вспыхнула звезда — стеклянная нота
        T.knock(t, "softglass", m, .80, .5 * math.sin(j * 1.9), .8, wet=.5)
        if j % 7 in (0, 2, 4): T.low(t, m, .24, 0, 90)
        if j % 7 == 6: T.pop(t + .5, "бутон", .45, -.5 * math.sin(j * 1.9), 4)
    o = T.render(dict(события=-4.0), (0, L.T_OFF)); q = np.interp(np.arange(len(o)) / SR, [0, L.T_OFF, L.T_LULL + 2, L.END - 1.6, L.END], [1, .95, .80, .66, 0]); return o * q[:, None], T


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); job = [a for a in sys.argv[1:] if a != "force"] or ["cards", "end", "teaser"]; ok = True; e = NS()
    if "cards" in job:
        for n in [int(a) for a in job if a.isdigit()] or range(2, L.NUM["end"]): a = time.time(); o, T = card(n); ok &= finish(f"card_{n}", o, T, e, (0, TDUR), time.time() - a)
    if "end" in job: a = time.time(); o, T = ending(); ok &= finish("end", o, T, e, (0, L.T_OFF), time.time() - a)
    if "teaser" in job: a = time.time(); o, T = teaser(); ok &= finish("teaser", o, T, e, (0, TSEC), time.time() - a)
    sys.exit(0 if ok else 1)
