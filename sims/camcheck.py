"""Проверка камеры всех механик s2d02 без рендера и симуляции (секунды): python3 camcheck.py [номер …]
Гоняет камеру хука и первые кадры игры через тот же замок (autocam.Guard), что стоит в рендере, и проверяет финальный наезд
на пару. Любая ошибка — код выхода 1; сборка ролика (build_s2d02.py) и быстрый рендер (fast_render.py) без этого не идут."""
import importlib, math, sys
import numpy as np
import autocam
from mochi_style import W, H, C, CX, CY, PORTRAIT, CoupleFinale

MODS = {1: "s2d02_trap", "katana": "s2d02_katana", 2: "s2d02_press", 3: "s2d02_blender", 4: "s2d02_gear", 5: "s2d02_road", 6: "s2d02_geode",
        7: "s2d02_triangle", 8: "s2d02_polygon", 9: "s2d02_circle_hole", 10: "s2d02_climb", "ice": "s2d02_ice", "fire": "s2d02_fire"}


def finale(zmax, meet=None):
    """Финальный наезд: где бы пара ни встретилась (центр зажат в пределах кадра), оба остаются в кадре."""
    pts = [meet] if meet is not None else [(x, y) for x in (330, CX, 750) for y in (640, CY, 1240)] if PORTRAIT else [(x, y) for x in (640, CX, 1300) for y in (150, 540, H - 140)]
    for M in pts:
        x0, y0, w = autocam.rect(1 + zmax, np.array(M, float)); s = W / w; x, y = (M[0] - x0) * s, (M[1] - y0) * s
        if not (90 * s / 2 < x < W - 90 * s / 2 and 40 < y < H - 20): raise autocam.CameraFault(f"финал: пара у края кадра ({x:.0f}, {y:.0f}) при встрече в {M}")


def loop(shot, fps):
    """Shorts: после люка камера одним плавным наездом приходит ровно в первый кадр — без рывков, качелей и скачка на стыке петли."""
    p = autocam.FULL; n = int(math.ceil(autocam.LOOP * fps))
    for i in range(1, n + 1):
        u = i / fps; z, c = shot.loop(min(u, autocam.LOOP)) if u > autocam.LOOP_IN else (1.0, C); q = autocam.rect(max(1.0, z), c); s = W / q[2]
        if q[2] > p[2] + .5: raise autocam.CameraFault(f"петля: камера поехала назад (u={u:.2f})")
        if max(abs(q[0] - p[0]), abs(q[1] - p[1])) * s > 74: raise autocam.CameraFault(f"петля: рывок (u={u:.2f})")
        p = q
    if max(abs(a - b) for a, b in zip(p, shot.a)) > 1: raise autocam.CameraFault(f"петля не сошлась с первым кадром: {p} и {shot.a}")


def check(k, fps=30):
    m = importlib.import_module(MODS[k])
    if hasattr(m, "SPEC"):
        import s2d02_base as B; shot, g = B.make_shot(m); hv0, t0, poses = B.HV0, B.T0, lambda hv: B.hook_poses(m, hv); zmax, meet = 1.6, m.SPEC.get("meet")
    else: shot, hv0, t0, poses = m.SHOT, m.HV0, m.T0, m.hook_poses; g = autocam.Guard(str(k), shot, near=getattr(m, "NEAR", 62.0)); zmax, meet = 0.9, None
    for fi in range(int((t0 + 1.0) * fps)):
        vt = fi / fps; on = vt >= t0; hv = hv0 + vt / autocam.HS; z, c = shot.view(hv) if not on else (1.0, C)
        g.frame(hv, z, c, [] if on else poses(hv), autocam.hud_in(vt, t0), on)
    finale(zmax, meet)
    if PORTRAIT: loop(shot, fps)
    return g.done()


def main(ks=None):
    bad = 0
    for k in ks or MODS:
        try: print("OK ", check(k))
        except autocam.CameraFault as e: bad += 1; print("НЕТ", e)
    return bad


if __name__ == "__main__": sys.exit(1 if main([int(a) if a.isdigit() else a for a in sys.argv[1:]]) else 0)
