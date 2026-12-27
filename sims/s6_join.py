"""Склейка ролика s2d06 («Дракон»): каркас — s4_join.py, здесь только свои сцены и стыки.
python3 s6_join.py sheet 1 2 …            → out/s2d06/join_sheet.jpg (по шесть кадров стыка №k → №k+1)
python3 s6_join.py make s2d06_full_vN.mp4 → сжатый ролик целиком, уже без метаданных"""
import s4_join as J
import s6_bridge
import s6_seams as X
import s6_seams2 as Y
from s3_base import FPS, HERE

end = lambda c: (lambda S: S.n / FPS - c)
J.D, J.SEAMS, J.X, J.SOUND = HERE / "out" / "s2d06", HERE / "s6_seams.py", X, s6_bridge.sound
J.SC = [("s01", "s6_dragon", end(.42), (X.over, 25)), ("s02", "s6_egg", end(.05), (Y.snuff, 24)), ("s03", "s6_eyes", end(.05), (Y.duck, 26)), ("s04", "s6_neck", end(.05), (X.tumble, 22)), ("s05", "s6_holes", end(.05), (X.hole, 20)), ("s06", "s6_gems", end(.05), (X.spin, 22)), ("s07", "s6_clock", end(.42), (X.over, 25)),
        ("s08", "s6_gate", end(.05), (X.apart, 20)), ("s09", "s6_portal", end(.05), (X.drain, 24)), ("s10", "s6_hoop", end(.05), (X.static, 20)), ("s11", "s6_pause", end(.05), (X.blinds, 22)), ("s12", "s6_jars", end(.05), (X.rotor, 24)), ("s13", "s6_unmix", end(.05), (X.wink, 24)), ("s14", "s6_tail", end(.05), (X.curl, 24)),
        ("s15", "s6_cells", end(.05), (X.shove, 22)), ("s16", "s6_pi", end(.05), (X.fold, 18)), ("s17", "s6_angle", end(.05), (X.bud, 24)), ("s18", "s6_flail", end(.05), (X.dozen, 20)), ("s19", "s6_escape", end(.05), (X.pop, 20)), ("s20", "s6_three", end(0), None), ("s21", "s6_chaos", end(.05), (X.drop, 20)), ("s22", "s6_race", end(.05), (X.flag, 26)),
        ("s23", "s6_land", end(.05), (X.hexes, 26)), ("s24", "s6_snow", end(.05), (X.thaw, 24)), ("s25", "s6_birds", end(0), None)]
if __name__ == "__main__": J.run()
