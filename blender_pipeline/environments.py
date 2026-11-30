"""environments — декорации, которые строятся ТОЛЬКО внутри area (клин видимости камеры плана).
Улица вдоль X: тротуар героя y∈[-6, 6], бордюр y=6.3, дорога y∈[6.5, 26] (4 полосы), дальний тротуар y∈[26, 32],
здания: ближний ряд фасадом к улице на y=-8..-30 (фасад смотрит на +Y), дальний ряд на y≥34 (фасад на −Y)."""
import math
import bpy
from render_core import (box, cyl, plane, glb, inside, mat_plastic, mat_studs, mat_brick, mat_glass, mat_emission,
                         mat_marble, hexrgb, link)

FLOOR = 10.5  # высота этажа (персонаж 6.5)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def text3d(txt, loc, size=1.6, color="#ffd34f", emit=3.0, rot=(math.pi / 2, 0, 0), extrude=0.06, align="CENTER"):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = txt
    try:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception:
        pass
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = "CENTER"
    o = link(bpy.data.objects.new("txt", cu))
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(mat_emission(color, emit) if emit else mat_plastic(color))
    return o


def _facing(cam_pos, normal_xy, center_xy):
    """Фасад виден, если камера с его лицевой стороны."""
    return (cam_pos[0] - center_xy[0]) * normal_xy[0] + (cam_pos[1] - center_xy[1]) * normal_xy[1] > 0


def _window_strip(name, origin, along, up, n_x, n_z, step_x, step_z, normal, night, frame_col):
    """Углублённый проём: тёмный откос (ниша), стекло с бликами, рама из 4 планок и подоконник; размножено Array."""
    nx, ny = normal
    ox, oy, oz = origin
    yaw = math.atan2(-nx, ny)
    fm = mat_plastic(frame_col, rough=0.5)
    off = lambda t: (ox + nx * t, oy + ny * t)
    parts = []
    x_, y_ = off(0.04)
    parts.append(box(name + "_niche", (3.2, 0.1, 4.4), (x_, y_, oz), mat_plastic("#2b2b30", rough=0.9), bevel=0.0, rot=(0, 0, yaw)))
    x_, y_ = off(0.1)
    parts.append(box(name + "_glass", (3.0, 0.04, 4.2), (x_, y_, oz), mat_glass(night_glow=1.8 if night else 0.0), bevel=0.0, rot=(0, 0, yaw)))
    x_, y_ = off(0.22)
    lx, ly = math.cos(yaw), math.sin(yaw)  # ось вдоль фасада
    for dx, dz, sx, sz in ((0, 2.2, 3.4, 0.22), (0, -2.2, 3.4, 0.22), (-1.6, 0, 0.22, 4.6), (1.6, 0, 0.22, 4.6), (0, 0.4, 3.0, 0.12)):
        parts.append(box(name + "_bar", (sx, 0.22, sz), (x_ + lx * dx, y_ + ly * dx, oz + dz), fm, bevel=0.03, rot=(0, 0, yaw)))
    x_, y_ = off(0.34)
    parts.append(box(name + "_sill", (3.8, 0.55, 0.26), (x_, y_, oz - 2.45), mat_plastic("#d9d2c4", rough=0.6), bevel=0.04, rot=(0, 0, yaw)))
    for o in parts:
        a1 = o.modifiers.new("ArrX", "ARRAY")
        a1.use_relative_offset = False
        a1.use_constant_offset = True
        a1.constant_offset_displace = (step_x, 0, 0)
        a1.count = n_x
        a2 = o.modifiers.new("ArrZ", "ARRAY")
        a2.use_relative_offset = False
        a2.use_constant_offset = True
        a2.constant_offset_displace = (0, 0, step_z)
        a2.count = n_z
    return parts


def tower(x, y, w=22, d=18, floors=8, style=0, face=+1, sign=None, night=False, cam=(0, 30, 8), area=None):
    """Нормальное здание: этажи с карнизами, углублённые окна с рамами и стеклом, витрина и вход на первом этаже,
    козырёк и вывеска, парапет и техника на крыше. face=+1 — фасад к +Y. Строим только видимые камере фасады."""
    if area and not inside(area, x, y, pad=max(w, d)):
        return
    Hh = FLOOR * floors + 4
    walls = [mat_brick(), mat_plastic("#e8dcc6", rough=0.75), mat_plastic("#9fb3c8", rough=0.35, metal=0.2), mat_brick("#c9b48e", "#b49f79", "#efe7d8")][style % 4]
    frame_col = ["#efe9dc", "#5b4636", "#2a2f38", "#7a2f2a"][style % 4]
    box("tower_body", (w, d, Hh), (x, y, Hh / 2), walls, bevel=0.08)
    fy = y + face * d / 2  # плоскость фасада
    n = (0.0, float(face))
    # окна главного фасада (если камера с его стороны) — с 2-го этажа
    if _facing(cam, n, (x, fy)):
        nwin = max(2, int((w - 4) // 5))
        step = (w - 4) / nwin
        _window_strip("win", (x - w / 2 + 2 + step / 2, fy, FLOOR * 1 + FLOOR / 2 + 0.6), None, None, nwin, floors - 1, step, FLOOR, n, night, frame_col)
        # межэтажные карнизы
        for k in range(1, floors + 1):
            box("cornice", (w + 0.6, 0.7, 0.45), (x, fy + face * 0.3, FLOOR * k), mat_plastic("#e9e2d2", rough=0.6), bevel=0.05)
        # первый этаж: витрина + вход + козырёк + вывеска
        box("shopfront", (w - 6, 0.25, 6.2), (x - 1.5, fy + face * 0.15, 3.6), mat_glass(night_glow=2.2 if night else 0.3), bevel=0.0)
        box("shop_frame", (w - 5.4, 0.45, 0.5), (x - 1.5, fy + face * 0.2, 6.9), mat_plastic("#2a2f38", rough=0.4), bevel=0.04)
        box("door", (3.2, 0.3, 6.8), (x + w / 2 - 3.2, fy + face * 0.2, 3.4), mat_plastic("#5a3a26", rough=0.5), bevel=0.05)
        box("awning", (w - 4, 2.6, 0.3), (x - 1.5, fy + face * 1.4, 8.0), mat_plastic(["#c0392b", "#1f6feb", "#2e8b57", "#d4a017"][style % 4], rough=0.7), bevel=0.06, rot=(face * 0.25, 0, 0))
        if sign:
            box("sign_panel", (9, 0.4, 2.6), (x - 1.5, fy + face * 0.35, 9.5), mat_plastic("#1d2a44" if sign == "BANK" else "#2a2a2e", rough=0.4), bevel=0.06)
            text3d(sign, (x - 1.5, fy + face * 0.62, 9.5), size=1.9, color="#ffd34f" if sign == "BANK" else "#ffffff", emit=6.0 if night else 2.5,
                   rot=(math.pi / 2, 0, math.pi if face > 0 else 0), extrude=0.03)
    # боковые фасады: только окна, если видны
    for sx in (-1, 1):
        nn = (float(sx), 0.0)
        cx = x + sx * w / 2
        if _facing(cam, nn, (cx, y)) and abs(cam[0] - cx) < 140:
            nwin = max(1, int((d - 4) // 5))
            step = (d - 4) / nwin
            parts = _window_strip("swin", (cx, y - d / 2 + 2 + step / 2, FLOOR * 1.5 + 0.6), None, None, nwin, floors - 1, step, FLOOR, nn, night, frame_col)
            for o in parts:  # массив вдоль Y для бокового фасада (объект повёрнут на 90°: локальный X = мировой Y)
                o.modifiers["ArrX"].constant_offset_displace = (step, 0, 0)
    # крыша: парапет, кондиционеры, бак
    box("parapet", (w + 0.4, d + 0.4, 1.2), (x, y, Hh + 0.6), mat_plastic("#d8d0c0", rough=0.7), bevel=0.06)
    box("roof", (w - 0.6, d - 0.6, 0.3), (x, y, Hh + 0.2), mat_plastic("#5b6168", rough=0.9), bevel=0.0)
    for i in range(3):
        box("ac", (2.4, 2.0, 1.6), (x - w / 3 + i * w / 3, y - d / 4, Hh + 1.1), mat_plastic("#c8ccd2", rough=0.4, metal=0.3), bevel=0.08)
    cyl("tank", 1.6, 3.0, (x + w / 3, y + d / 4, Hh + 2.0), mat_plastic("#8d6e4f", rough=0.8))


def street(area, cam, night=False, seed=1):
    """Кусок многополосной улицы внутри area: студ-тротуары, бордюры, 4-полосная дорога с разметкой, фонари,
    скамейки, урны, гидранты, деревья, припаркованные машины и два ряда нормальных зданий."""
    x0, x1, y0, y1 = area
    cx, ln = (x0 + x1) / 2, (x1 - x0)
    # тротуары, бордюры, дорога (только внутри area по X)
    if y0 < 6 and y1 > -6:
        plane("sidewalk", (ln, 12.5), (cx, 0, 0.0), mat_studs("#d6d0c4"))
    box("curb", (ln, 0.6, 0.35), (cx, 6.3, 0.17), mat_plastic("#9d978b", rough=0.8), bevel=0.04)
    if y1 > 6:
        plane("road", (ln, 19.6), (cx, 16.3, 0.01), mat_plastic("#2f3237", rough=0.9))
        for lane_y, col in ((11.2, "#f4f4f0"), (16.3, "#f2c230"), (21.4, "#f4f4f0")):
            k = int(x0 // 8) * 8
            while k < x1:
                box("mark", (3.6, 0.3, 0.02), (k, lane_y, 0.02), mat_plastic(col, rough=0.6), bevel=0.0)
                k += 8 if col != "#f2c230" else 4.5
        plane("sidewalk2", (ln, 6), (cx, 29, 0.0), mat_studs("#d6d0c4"))
    plane("ground", (ln + 40, 200), (cx, -60, -0.02), mat_plastic("#7cb86a", rough=0.95))
    # улица: реквизит каждые N единиц, только внутри area
    def each(step, off=0.0):
        k = math.floor((x0 - off) / step) * step + off
        while k <= x1:
            yield k
            k += step
    for k in each(24, 6):
        if abs(k) > 8:
            glb("lamp", (k, 5.2, 0), rot_z=math.pi / 2)
            if night:
                from render_core import add_point
                add_point((k, 5.2, 6.4), "#F59E0B", 900, 0.4)
    for k in each(36, 18):
        if abs(k) > 9:
            glb("bench", (k, -4.6, 0), rot_z=0)
    for k in each(30, 3):
        if abs(k) > 9:
            glb("tree", (k, -7.0, 0), scale=1.0)
    for k in each(48, 30):
        glb("bin", (k, 4.6, 0))
    for k in each(52, 12):
        glb("hydrant", (k, 5.0, 0))
    for i, k in enumerate(each(26, 9)):
        glb("car" if i % 3 else "sportscar", (k, 9.0, 0), rot_z=0)
    # здания: ближний ряд (фасад +Y) и дальний (фасад −Y), высоты разные
    signs = ["BANK", "SHOP", "CAFE", None, "SHOP", None, "CAFE", "BANK"]
    for i, k in enumerate(each(26, 0)):
        idx = int(k // 26) + seed
        tower(k, -19, w=24, d=20, floors=4 + (idx * 7) % 9, style=idx, face=+1, sign=signs[idx % len(signs)], night=night, cam=cam, area=area)
        if y1 > 30:
            tower(k + 13, 46, w=24, d=20, floors=6 + (idx * 5) % 12, style=idx + 1, face=-1, sign=signs[(idx + 3) % len(signs)], night=night, cam=cam, area=(area[0], area[1], area[2], 200))
