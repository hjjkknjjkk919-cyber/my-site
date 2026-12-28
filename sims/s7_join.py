"""Склейка ролика s2d07 («Удильщик»): каркас — s4_join.py, здесь свои сцены, порядок, номера и стыки.
Номер на экране — место сцены в ролике, а не номер файла: в готовые куски он впечатывается при склейке (PATCH), сцены перерисовывать не нужно.
python3 s7_join.py sheet 1 2 …            → out/s2d07/join_sheet.jpg (по шесть кадров стыка №k → №k+1)
python3 s7_join.py numbers                → проверить, что место номера в сценах неподвижно
python3 s7_join.py make s2d07_full_vN.mp4 → сжатый ролик целиком, уже без метаданных"""
import sys
import numpy as np
import s3_base as B
import s4_join as J
import s7_bridge
import s7_seams as X
from s3_base import FPS, H, HERE, W

D = HERE / "out" / "s2d07"; end = lambda c: (lambda S: S.n / FPS - c)
PLAN = [("s01g", "s7_grow", .04, X.chomp, 32), ("s19", "s7_moon", .05, X.swallow, 28), ("s30", "s7_ants", .05, X.wheel, 28), ("s18", "s7_truck", .05, X.twirl, 26), ("s28", "s7_galaxy", .05, X.star, 24), ("s03", "s7_states", .05, X.scroll, 26), ("s08", "s7_ship", .05, X.rings, 24), ("s23", "s7_circles", .05, X.unravel, 28), ("s02", "s7_stack", .05, X.meteor, 28),
        ("s15", "s7_loop", .05, X.rollin, 26), ("s21", "s7_drum", .05, X.squash, 24), ("s29", "s7_spring", .05, X.crumble, 28), ("s09", "s7_sand", .05, X.tongue, 26), ("s06", "s7_cham", .05, X.harp, 26), ("s14", "s7_strings", .05, X.shoal, 30), ("s10", "s7_school", .05, X.ink, 26), ("s16", "s7_marble", .05, X.topple, 26), ("s05", "s7_pins", .05, X.lights, 30),
        ("s07", "s7_jam", .05, X.wiper, 26), ("s22", "s7_leaf", .05, X.ripple, 28), ("s20", "s7_hanoi", .05, X.discs, 26), ("s13", "s7_drip", .05, X.pull, 26), ("s12", "s7_magnets", .05, X.tri, 26), ("s24", "s7_sparks", .60, X.gap, 24), ("s17", "s7_rails", .05, X.dive, 30), ("s25", "s7_bigger", 0.0, None, 0)]      # файл, модуль, за сколько до конца уже идёт следующая, переход, кадров
ORDER = [k for k, *_ in PLAN]
J.D, J.SEAMS, J.X, J.SOUND = D, HERE / "s7_seams.py", X, s7_bridge.sound; J.SC = [(f, m, end(c), (h, n) if h else None) for f, m, c, h, n in PLAN]


def renum(s, no):
    """Номер сцены на экране = место в ролике."""
    if s is None or not hasattr(s, "hud"): return
    for size in range(s.SIZE, 44, -2):
        try: s.hud = B.Hud(f"{no:02d}", s.ROWS, label=s.LABEL, size=size, dig=B.MID); break
        except AssertionError: pass
    s.hb = s.hud.bg[:, :s.hx]; s.hm = s.hb.max(2, keepdims=True) / 255


_load = J.load
def load(only=None): S, Q = _load(only); [renum(s, i + 1) for i, s in enumerate(S)]; return S, Q
J.load = load


def spot(s):
    """Где стоит номер: x, y, ширина, высота (чётные)."""
    size = next(z for z in range(s.SIZE, 44, -2) if fits(s, z)); y = 540 - (len(s.ROWS) * int(size * 1.18) + 204 + B.MID) // 2; return 60, (y - 6) // 2 * 2, 210, 74
def fits(s, z):
    try: B.Hud("00", s.ROWS, label=s.LABEL, size=z, dig=B.MID); return True
    except AssertionError: return False


if __name__ == "__main__": J.run()
