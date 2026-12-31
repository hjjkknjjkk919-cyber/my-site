"""Склейка ролика s2d09 («Линии», последний ролик 2026 года): каркас — s4_join.py и s7_join.py, здесь свои сцены, порядок, номера, стыки и кнопки.
Номер на экране — место сцены в ролике, а не номер файла: впечатывается при склейке, сцены перерисовывать не нужно.
python3 s9_join.py sheet 1 2 …            → out/s2d09/join_sheet.jpg (по шесть кадров стыка №k → №k+1)
python3 s9_join.py numbers                → проверить, что место номера в сценах неподвижно
python3 s9_join.py order                  → место, начало и длина каждой сцены
python3 s9_join.py make s2d09_full_vN.mp4 → сжатый ролик целиком, уже без метаданных"""
import sys
import numpy as np
import s3_base as B
import s7_join as Q
import s9_seams as X
from s3_base import FPS, HERE
from s9_sound import CUT

J = Q.J; D = HERE / "out" / "s2d09"; end = lambda c: (lambda S: S.n / FPS - c)
ALL = dict(s02=("s9_web", X.chords, 28), s03=("s9_scale", X.tilt, 28), s04=("s9_magnet", X.filings, 26), s05=("s9_golf", X.cup, 26), s07=("s9_three", X.suns, 28), s08=("s9_maze", X.meander, 30), s09=("s9_rose", X.petals, 30), s10=("s9_dragon", X.fan, 24), s11=("s9_cuts", X.slices, 24), s12=("s9_swing", X.spiro, 30), s13=("s9_net", X.drop, 24), s14=("s9_tricks", X.hatch, 28), s15=("s9_wind", X.gust, 26),
           s16=("s9_hearts", X.beat, 30), s17=("s9_knot", X.noose, 26), s18=("s9_honey", X.honey, 28), s19=("s9_bolt", X.crackle, 22), s20=("s9_bridge", X.trusses, 28), s21=("s9_slit", X.slits, 24), s22=("s9_ai", X.shove, 24), s23=("s9_slide", X.slope, 26), s24=("s9_slime", X.slime, 26), s25=("s9_table", X.lissa, 28), s26=("s9_hilbert", X.oneline, 30), s27=("s9_final", None, 0), s28=("s9_quake", X.fault, 26))      # файл: модуль, свой переход, кадров
ORDER = "s02 s11 s14 s20 s10 s04 s22 s15 s26 s13 s09 s05 s23 s18 s24 s25 s21 s12 s19 s08 s28 s17 s16 s03 s07 s27".split()      # полный экран с первой секунды — вперёд (31.12: с пустого уходят в 1,6 раза быстрее); похожие (мосты и башни, сетка и весы, кривые) не рядом; звук соседей разный
assert sorted(ORDER) == sorted(ALL), "сцена потеряна или повторяется"
PLAN = [(f, ALL[f][0], 0.0 if f == ORDER[-1] else CUT.get(f, .05), *((None, 0) if f == ORDER[-1] else ALL[f][1:])) for f in ORDER]


def setup():
    """Свои сцены вместо сцен прошлого ролика во всём каркасе."""
    import s9_cta, s9_joints
    Q.D, Q.PLAN, Q.ORDER, Q.s7_cta = D, PLAN, ORDER, s9_cta; J.D, J.SEAMS, J.X, J.SOUND = D, HERE / "s9_seams.py", X, s9_joints.sound; J.SC = [(f, m, end(c), (h, n) if h else None) for f, m, c, h, n in PLAN]
    J.LID = lid; J.START = dict(s04=dict(crf=23.5, peak=34, norm=(93.0, 86.0)), s02=dict(crf=22, peak=40))


def lid(a, top=.86, w=144):
    """Ограничитель общей дорожки: где на стыке сложились хвост сцены, начало следующей и звук перехода, громкость на 3 мс прижата и за десятую секунды возвращается."""
    pk = np.maximum.reduceat(np.abs(a).max(1), np.arange(0, len(a), w)); g = np.minimum(1, top / np.maximum(pk, 1e-9)); g = np.minimum(np.minimum(g, np.r_[g[1:], 1]), np.r_[1, g[:-1]])
    for i in range(1, len(g)): g[i] = min(g[i], g[i - 1] + (1 - g[i - 1]) * .06)
    o = a * np.interp(np.arange(len(a)), (np.arange(len(g)) + .5) * w, g)[:, None]; print(f"общая дорожка: пик {pk.max():.2f} → {np.abs(o).max():.2f}, прижато {(g < .98).mean() * len(a) / 48000:.2f} с, больше всего на {-20 * np.log10(g.min()):.1f} дБ", flush=True); return o


def order():
    t = 0.0
    for k, (f, m, c, *_) in enumerate(PLAN, 1): n = len(np.load(D / f"{f}.npz")["cnt"]) / FPS - c; print(f"№{k:02d} {f} {m[3:]:8s} {int(t // 60)}:{t % 60:05.2f}  {n:.2f} с"); t += n
    print(f"всего {int(t // 60)}:{t % 60:05.2f}")


if __name__ == "__main__":
    if sys.argv[1] == "order": order()
    else: setup(); Q.numbers() if sys.argv[1] == "numbers" else J.run()
