"""Звук сцен s2d03: фоновой музыки нет. Мелодий тоже нет (приказ пользователя 23.12.2026: без навязчивой узнаваемой музыки): удар о стенку — просто стук, высота от размера шара и места. У каждого съеденного и каждого вылетевшего шара свой звук.
python3 s3_sound.py 1 → out/s2d03/snd/s01.wav (+ .json с замером). Не прошёл барьер — файла нет."""
import hashlib, json, math, sys
import numpy as np
import s2d02_sound as S
from s3_base import CX, CY, OUT, R
from sound_kit import Track, report, save

SND = OUT / "snd"
TH = {1: dict(aim={"хлопки": 2.0}, inst=("bamboo", "waterglass"), room=.8, tau=(.07, .16))}      # чем звучат круг и челюсти, сколько звенит удар


class Ev:
    """События сцены в виде, который понимает движок: удары о стенку, рождения, счёт шаров."""
    ymid = 540.0

    def __init__(s, z):
        s.z = z; h = z["hits"]; s.wt, s.wx = h[:, 0], (h[:, 1] - CX) / R; s.wp = np.clip(h[:, 3] / np.percentile(h[:, 3], 90), .1, 1.2); b = z["births"]; s.bt, s.bx, s.by = b[:, 0], (b[:, 1] - CX) / R, b[:, 2]
        c = z["cnt"].astype(float); s.nt, s.n = np.arange(len(c)) / 60, c; s._lg = np.log(c) / math.log(c[-1]); s.T0, s.done, s.end = .2, float(z["done"]), len(c) / 60

    def prog(s, t): return float(np.interp(t, s.nt, s._lg))


PENTA = np.array([0, 3, 5, 7, 10])


def knocks(T, e, th, ok, until):
    """Стуки без мелодии: большой шар — ниже, маленький — выше, выше по кругу — тоже выше; случайный разброс, чтобы не сложился мотив. Когда ударов много, звучат сильные."""
    i = np.where(ok & (e.wt > .05) & (e.wt < until))[0]; rg = T.rg; last = -1.0; prev = None; n = 0; y = e.z["hits"][:, 2]; kd = e.z["hits"][:, 4]
    while len(i):
        a = i[0]; w = i[e.wt[i] < e.wt[a] + (.0 if e.wp[a] > .8 else .05)]; a = w[np.argmax(e.wp[w])] if len(w) else a; t = e.wt[a]; g = e.prog(t); s = 1.6 + 9.5 * g + 2.2 * (540 - y[a]) / 506 + rg.normal(0, 1.1); d = int(np.clip(round(s), 0, 15)); d = d + 1 if d == prev else d; prev = d
        T.knock(t, th["inst"][int(kd[a] == 2)], 50 + 12 * (d // 5) + int(PENTA[d % 5]), (.45 + .5 * min(1, e.wp[a])) * (1 - .25 * g), e.wx[a], float(np.interp(g, [0, 1], th["tau"][::-1]))); n += 1; i = i[e.wt[i] > t + rg.uniform(.06, .17) * (1 + .5 * g)]
    T.notes = n


def shark(T, e, th):
    z = e.z; E = z["eats"]; bt = z["bites"]; shut = bt + .17; ok = np.ones(len(e.wt), bool); B = z["births"][:, 3].astype(int); rg = T.rg
    for t in shut: ok &= (e.wt < t - .07) | (e.wt > t + .10)                      # пасть захлопывается — в этот миг слышно только её
    knocks(T, e, th, ok, e.done + .5)
    for k, t in enumerate(shut, 1):
        g = e.prog(t); S.chomp(T, t, .80 + .25 * g, 47, ratchet=k > 1); T.fol(t + .055, "ice", .10 + .05 * g, 0, -9, bright=.6)                       # щёлк-щёлк-щёлк — ХАП, костяной хруст
        i = np.where(E[:, 3] == k)[0]; T.crowd(E[i, 0] + rg.uniform(0, 1 / 240, len(i)), (E[i, 1] - CX) / R * .8, "наледь", -8 + 4 * g, g=.80, dark=5200)     # каждый съеденный хрустнул на зубах
        i = np.where(B == k)[0]; n = len(i); up = np.linspace(-6, 5, n) + 5 * g; c = S.solo(T, e, i, 9)                                                                # каждый вылетевший — свой «блоп», всё выше
        for y, u in enumerate(c): T.pop(e.bt[u], "рот", .95, e.bx[u] * 1.6 + .3 * (-1) ** y, float(up[u - i[0]]))
        q = ~np.isin(i, c); T.made += len(c); T.crowd(e.bt[i[q]] + rg.uniform(0, 1 / 240, int(q.sum())), np.clip(e.bx[i[q]] * 2.2, -1, 1), "рот", up[q], spread=3.0)
        T.fol(t + .16, "bounce", .10, 0, -5 + 6 * g)                             # распахнулась
    f = e.done + .55; T.low(f, 45, .7, 0, 170); T.fol(f, "gulp", .34, 0, -4, wet=.2, keep=True); T.fol(f + .55, "bounce", .16, 0, -7)       # объелась


def main(k):
    z = np.load(OUT / f"s{k:02d}.npz"); e, th = Ev(z), TH[k]; T = Track(e.end, seed=300 + k, room=th["room"]); T.born = len(z["births"]) + len(z["eats"]); {1: shark}[k](T, e, th); span = (.3, e.done); o = T.render(th.get("aim"), span)
    r = report(o, f"сцена {k}"); bad = S.gate(T, span); print(f"сцена {k}:", "; ".join(f"{q} {v}" for q, v in T.clear.items()), f"| звуков шаров {T.made} из {T.born}, стуков {T.notes} | {r['lufs']} LUFS, пик {r['tp']}, тихо {r['silence']}"); print("барьер:", bad or "пройден")
    if bad: return 1
    SND.mkdir(exist_ok=True); w = SND / f"s{k:02d}.wav"; save(w, o); w.with_suffix(".json").write_text(json.dumps(dict(r, clear=T.clear, born=T.born, popped=T.made, md5=hashlib.md5(w.read_bytes()).hexdigest()), ensure_ascii=False, default=float)); return 0


if __name__ == "__main__": sys.exit(main(int(sys.argv[1])))
