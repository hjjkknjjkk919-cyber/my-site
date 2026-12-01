"""interiors — интерьеры в стиле Roblox/Lego для headless Blender 4.0 конвейера.

Каждая локация: fn(area, cam, ...) где area=(xmin, xmax, ymin, ymax) — клин видимости камеры (render_core.frame_area),
cam=(x, y, z). Строится ТОЛЬКО то, что попадает в area. Стена строится только если камера на её внутренней стороне.
Единицы — студы, Z вверх, персонаж ≈ 6.5, сиденье стула ≈ 0.5. Камера обычно на +Y, смотрит на −Y.

Модели берутся из public/models через render_core.glb (нативный масштаб, см. пробу размеров в отчёте).
"""
import math
import random

import bpy

import render_core as rc
from render_core import (box, cyl, plane, glb, inside, add_point, add_area, mat_plastic, mat_studs, mat_brick,
                         mat_glass, mat_emission, mat_marble, hexrgb)
from environments import tower, text3d

PENT_H = 22.0       # высота penthouse
ENTRANCE_H = 16.0   # высота холла с входной дверью
BED_TOP = 3.4       # верх нативной кровати glb bed (bbox z 0..3.4); лежащего героя ставить на z=BED_TOP

_CACHE = {}


def reset_cache():
    """Сбросить кэши после reset(): render_core.reset() удаляет данные, кэши материалов и glb становятся битыми."""
    _CACHE.clear()
    rc._MAT.clear()
    rc._GLB_CACHE.clear()


# ───────────────────────────── геометрические хелперы ─────────────────────────────
def _near(area, x, y, pad=3.0):
    return inside(area, x, y, pad)


def _clip(area, rect):
    x0, x1 = max(area[0], rect[0]), min(area[1], rect[1])
    y0, y1 = max(area[2], rect[2]), min(area[3], rect[3])
    return (x0, x1, y0, y1) if x0 < x1 and y0 < y1 else None


def _span(area, axis, lo, hi):
    """Протяжённость стены вдоль своей плоскости, обрезанная по area."""
    s0, s1 = (area[0], area[1]) if axis == "y" else (area[2], area[3])
    return max(lo, s0), min(hi, s1)


def _pos_in(area, axis, pos, pad=0.0):
    p0, p1 = (area[2], area[3]) if axis == "y" else (area[0], area[1])
    return p0 - pad <= pos <= p1 + pad


def _block(name, area, rect, z0, z1, mat, bevel=0.0):
    """Блок по прямоугольнику rect=(x0,x1,y0,y1), обрезанному по area."""
    c = _clip(area, rect)
    if c is None or z1 <= z0:
        return None
    h = z1 - z0
    return box(name, (c[1] - c[0], c[3] - c[2], h), ((c[0] + c[1]) / 2, (c[2] + c[3]) / 2, z0 + h / 2), mat, bevel=bevel)


def _floor(name, area, rect, z, mat):
    c = _clip(area, rect)
    if c is None:
        return None
    return plane(name, (c[1] - c[0], c[3] - c[2]), ((c[0] + c[1]) / 2, (c[2] + c[3]) / 2, z), mat)


def _slab(name, axis, pos, a, b, z0, z1, mat, thick=0.5):
    """Пластина на стене: axis 'y' — плоскость y=pos (протяжённость по X от a до b); axis 'x' — x=pos (по Y)."""
    h = z1 - z0
    if axis == "y":
        return box(name, (b - a, thick, h), ((a + b) / 2, pos, z0 + h / 2), mat, bevel=0)
    return box(name, (thick, b - a, h), (pos, (a + b) / 2, z0 + h / 2), mat, bevel=0)


def _wall(name, area, cam, axis, pos, lo, hi, z0, z1, inner, mat, thick=0.5):
    """Стена на плоскости pos. inner = знак комнатной нормали (+1/-1).
    Строится, только если камера с внутренней стороны и стена попадает в area."""
    cam_c = cam[1] if axis == "y" else cam[0]
    if (cam_c - pos) * inner <= 0 or not _pos_in(area, axis, pos, thick):
        return None
    a, b = _span(area, axis, lo, hi)
    if a >= b:
        return None
    return _slab(name, axis, pos, a, b, z0, z1, mat, thick)


def _shell(area, cam, rect, h, mat, skip=(), trim=None):
    """Стены прямоугольной комнаты rect=(x0,x1,y0,y1): back — y0 (дальняя), front — y1 (ближняя к камере)."""
    x0, x1, y0, y1 = rect
    specs = (("back", "y", y0, x0, x1, 1), ("front", "y", y1, x0, x1, -1),
             ("left", "x", x0, y0, y1, 1), ("right", "x", x1, y0, y1, -1))
    for k, ax, pos, lo, hi, inn in specs:
        if k in skip:
            continue
        _wall("wall_" + k, area, cam, ax, pos, lo, hi, 0.0, h, inn, mat)
        if trim is not None:
            _wall("trim_" + k, area, cam, ax, pos + inn * 0.4, lo, hi, 0.0, 0.8, inn, trim, thick=0.3)


def _ceiling(area, cam, rect, h, mat):
    if cam[2] < h:  # потолок виден только снизу
        _floor("ceiling", area, rect, h, mat)


def _window(name, area, cam, axis, pos, lo, hi, z0, z1, inner, sky, frame):
    """Окно на внутренней стороне стены: светящееся небо, рама, импост. Строится только с видимой стороны."""
    cam_c = cam[1] if axis == "y" else cam[0]
    if (cam_c - pos) * inner <= 0 or not _pos_in(area, axis, pos, 1.0):
        return
    a, b = _span(area, axis, lo, hi)
    if a >= b:
        return
    p = pos + inner * 0.3
    _slab(name + "_sky", axis, p, a, b, z0, z1, sky, thick=0.1)
    q = p + inner * 0.05
    _slab(name + "_ft", axis, q, a - 0.2, b + 0.2, z1, z1 + 0.3, frame, thick=0.25)
    _slab(name + "_fb", axis, q, a - 0.2, b + 0.2, z0 - 0.3, z0, frame, thick=0.25)
    _slab(name + "_fl", axis, q, a - 0.2, a, z0 - 0.3, z1 + 0.3, frame, thick=0.25)
    _slab(name + "_fr", axis, q, b, b + 0.2, z0 - 0.3, z1 + 0.3, frame, thick=0.25)
    m = (a + b) / 2
    _slab(name + "_mu", axis, q, m - 0.12, m + 0.12, z0, z1, frame, thick=0.25)


def _tint(inst, mat):
    """Перекрасить glb-экземпляр (копии mesh, чтобы не трогать другие использования модели)."""
    for o in inst.children_recursive:
        if o.type == "MESH":
            o.data = o.data.copy()
            o.data.materials.clear()
            o.data.materials.append(mat)
    return inst


def _parquet():
    """Паркет: кирпичная текстура, вытянутая в доски (Brick Width — длина доски, Row Height — ширина)."""
    if "parquet" in _CACHE:
        return _CACHE["parquet"]
    m = bpy.data.materials.new("parquet")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.42
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (*hexrgb("#c48a50"), 1)
    br.inputs["Color2"].default_value = (*hexrgb("#b07440"), 1)
    br.inputs["Mortar"].default_value = (*hexrgb("#5a3519"), 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 4.0
    br.inputs["Row Height"].default_value = 0.5
    br.inputs["Mortar Size"].default_value = 0.025
    br.inputs["Bias"].default_value = 0.5
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], p.inputs["Base Color"])
    _CACHE["parquet"] = m
    return m


def _clear_glass(night=False):
    """Прозрачное стекло витрины (без металлического блика): transmission, чтобы видеть полки внутри."""
    k = ("clear_glass", night)
    if k in _CACHE:
        return _CACHE[k]
    m = bpy.data.materials.new(f"clear_glass_{int(night)}")
    m.use_nodes = True
    m.blend_method = "BLEND"  # прозрачность через альфу (EEVEE, Blender 4.0)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*hexrgb("#dff3ff"), 1)
    p.inputs["Metallic"].default_value = 0.0
    p.inputs["Roughness"].default_value = 0.05
    p.inputs["Alpha"].default_value = 0.18
    if night:
        p.inputs["Emission Color"].default_value = (*hexrgb("#F59E0B"), 1)
        p.inputs["Emission Strength"].default_value = 0.6
    _CACHE[k] = m
    return m


def _rot_x(v, th):
    """Поворот вектора вокруг оси X на угол th (радианы)."""
    x, y, z = v
    return (x, y * math.cos(th) - z * math.sin(th), y * math.sin(th) + z * math.cos(th))


# ───────────────────────────── 1. гостиная + кухня ─────────────────────────────
def living_room(area, cam):
    R = (-11.0, 11.0, -9.0, 9.0)
    H = 14.0
    cream = mat_plastic("#f3e6cf", rough=0.7)
    wood = mat_plastic("#6b4a2e", rough=0.5)
    _floor("parquet", area, R, 0.0, _parquet())
    _shell(area, cam, R, H, cream, skip=("front",), trim=mat_plastic("#7a4b2a", rough=0.5))
    _ceiling(area, cam, R, H, cream)

    # окно с солнечным небом на задней стене
    _window("win_back", area, cam, "y", -9.0, 2.5, 8.5, 6.0, 12.0, 1,
            mat_emission("#bfe3ff", 2.2), mat_plastic("#f7f3ea", rough=0.5))
    if _near(area, 5.5, -6.0, 4):
        add_area((5.5, -6.0, 9.0), (math.pi / 4, 0, 0), size=5, color="#fff1d6", energy=220, name="sun_win")

    # книжный шкаф, ТВ на тумбе
    if _near(area, -7.5, -8.1, 3):
        glb("bookshelf", (-7.5, -8.1, 0))
    if _near(area, -1.0, -8.1, 4):
        box("tv_cabinet", (6.0, 1.4, 2.0), (-1.0, -8.1, 1.0), wood, bevel=0.05)
        box("tv", (5.2, 0.25, 3.0), (-1.0, -8.4, 3.5), mat_plastic("#15161a", rough=0.3), bevel=0.05)
        box("tv_screen", (4.8, 0.04, 2.6), (-1.0, -8.27, 3.5), mat_emission("#5b8cff", 0.6), bevel=0)

    # семейные фото на стене
    frame_w = mat_plastic("#5b3b26", rough=0.6)
    for i, (x, col) in enumerate(((-3.4, "#8fd3f4"), (-1.1, "#f6b26b"), (1.2, "#b4e197"))):
        if _near(area, x, -8.6, 2):
            box(f"photo_f{i}", (1.6, 0.15, 1.2), (x, -8.62, 9.2), frame_w, bevel=0.03)
            box(f"photo_i{i}", (1.3, 0.05, 0.9), (x, -8.52, 9.2), mat_plastic(col, rough=0.5), bevel=0)

    # торшер и тёплый свет
    if _near(area, -9.0, -3.5, 3):
        glb("lamp", (-9.0, -3.5, 0))
        add_point((-8.0, -3.5, 6.5), "#FFB347", 500, 0.5, name="lamp_light")

    # бирюзовый диван напротив ТВ, ковёр (дад и мама стоят на ковре по бокам)
    if _near(area, 0.0, -4.6, 4):
        _tint(glb("sofa", (0.0, -4.6, 0), rot_z=0.0), mat_plastic("#2a9d8f", rough=0.6))
    if _near(area, 0.0, -1.0, 5):
        glb("rug_round", (0.0, -1.0, 0), scale=1.6)

    # кухонный угол у правой стены: столешница, верхний шкаф, холодильник и кот с колбасой
    if _near(area, 9.4, -5.8, 4):
        box("counter", (2.6, 6.0, 3.2), (9.4, -5.8, 1.6), wood, bevel=0.04)
        box("counter_top", (2.8, 6.2, 0.3), (9.4, -5.8, 3.35), mat_plastic("#e9e2d2", rough=0.4), bevel=0.03)
        box("upper_cab", (1.2, 6.0, 2.6), (10.4, -5.8, 9.0), mat_plastic("#f4f0e6", rough=0.5), bevel=0.04)
    if _near(area, 9.4, -0.5, 4):
        glb("fridge", (9.4, -0.5, 0), rot_z=math.pi / 2)          # верх холодильника z=7.2 (нативно)
        glb("cat", (9.4, -0.5, 7.2), rot_z=math.pi / 2)
        cyl("sausage", 0.2, 1.1, (8.9, -0.5, 8.6), mat_plastic("#c2684a", rough=0.5), rot=(0, math.pi / 2, 0))

    # коробка доставки рядом с холодильником
    if _near(area, 9.3, 3.6, 3):
        box("delivery_box", (2.2, 2.2, 1.9), (9.3, 3.6, 0.95), mat_plastic("#c89a5e", rough=0.8), bevel=0.04)
        box("delivery_tape", (2.25, 0.5, 0.04), (9.3, 3.6, 1.92), mat_plastic("#e8d6a8", rough=0.6), bevel=0)

    if _near(area, -9.6, 3.0, 3):
        glb("plant", (-9.6, 3.0, 0))


# ───────────────────────────── 2. витрина магазина «СУХАРИКИ» ─────────────────────────────
_BAG_COLORS = ("#e63946", "#f4a261", "#2a9d8f", "#ffd166", "#118ab2", "#ef476f", "#06d6a0")


def shop_window(area, cam, night=False):
    brick = mat_brick("#b5573c", "#9c4632", "#e6dccb", scale=1.0)
    wood = mat_plastic("#8a5a34", rough=0.5)
    frame = mat_plastic("#2a2f38", rough=0.4)
    glass = _clear_glass(night)

    _floor("sidewalk", area, (-30, 30, 0, 14), 0.0, mat_studs("#d6d0c4"))
    _floor("road", area, (-30, 30, 14.6, 40), 0.0, mat_plastic("#2f3237", rough=0.9))
    _block("curb", area, (-30, 30, 14.0, 14.6), 0.0, 0.35, mat_plastic("#9d978b", rough=0.8), bevel=0.04)

    # фасад с проёмом витрины (x −8…8, z 1.2…7.4)
    _block("fac_low", area, (-14, 14, -0.4, 0.0), 0.0, 1.2, brick)
    _block("fac_up", area, (-14, 14, -0.4, 0.0), 7.4, 16.0, brick)
    _block("fac_l", area, (-14, -8, -0.4, 0.0), 1.2, 7.4, brick)
    _block("fac_r", area, (8, 14, -0.4, 0.0), 1.2, 7.4, brick)

    # интерьер за стеклом: задняя стена, полки с пачками чипсов
    _block("shop_back", area, (-8, 8, -6.0, -5.6), 0.0, 8.0, mat_plastic("#f0e6d2", rough=0.8))
    _block("shop_floor", area, (-8, 8, -6.0, 0.0), 0.0, 0.1, mat_plastic("#b89a74", rough=0.5))
    rng = random.Random(11)
    for si, zs in enumerate((2.2, 4.2, 6.2)):
        _block(f"shelf{si}", area, (-7.8, 7.8, -5.6, -4.0), zs, zs + 0.2, wood)
        for j in range(10):
            x = -6.9 + j * 1.55
            col = _BAG_COLORS[rng.randrange(len(_BAG_COLORS))]
            if _near(area, x, -4.8, 1.0):
                box(f"bag{si}_{j}", (1.1, 0.5, 1.5), (x, -4.8, zs + 0.2 + 0.75), mat_plastic(col, rough=0.4), bevel=0.04)

    # стекло витрины, импост, подоконник
    _block("glass", area, (-8, 8, 0.0, 0.12), 1.2, 7.4, glass)
    _block("mullion", area, (-0.12, 0.12, 0.0, 0.25), 1.2, 7.4, frame)
    _block("sill", area, (-8.6, 8.6, 0.0, 0.7), 1.0, 1.2, mat_plastic("#d9d2c4", rough=0.6), bevel=0.03)

    # полосатый навес
    for i in range(8):
        x0 = -8.0 + i * 2.0
        if _near(area, x0 + 1.0, 1.2, 2.0):
            col = "#c0392b" if i % 2 == 0 else "#f5f5f0"
            box(f"awning{i}", (2.0, 2.2, 0.25), (x0 + 1.0, 1.1, 8.3), mat_plastic(col, rough=0.7),
                bevel=0.03, rot=(-0.25, 0, 0))

    # дверь справа (нативная модель door, 3×6.5)
    if _near(area, 10.0, 0.0, 4):
        glb("door", (10.0, 0.0, 0.0))

    # промо-вывеска «СУХАРИКИ $0.99»
    _block("sign_panel", area, (-9.5, 9.5, 0.0, 0.5), 11.0, 14.0, mat_plastic("#1d1d22", rough=0.4), bevel=0.05)
    if _near(area, -4.2, 0.5, 6):
        text3d("СУХАРИКИ", (-4.2, 0.6, 12.5), size=1.6, color="#e11d2e", emit=2.5,
               rot=(math.pi / 2, 0, math.pi), extrude=0.04)
    if _near(area, 5.0, 0.5, 6):
        text3d("$0.99", (5.0, 0.6, 12.5), size=1.6, color="#ffd34f", emit=3.0,
               rot=(math.pi / 2, 0, math.pi), extrude=0.04)

    # ценники на стекле
    for x, z, col in ((-6.4, 6.4, "#e11d2e"), (6.4, 6.4, "#ffd34f"), (-6.4, 2.2, "#ffd34f")):
        if _near(area, x, 0.2, 2):
            box("sticker", (1.6, 0.06, 0.9), (x, 0.12, z), mat_plastic(col, rough=0.4), bevel=0)
            text3d("0.99", (x, 0.2, z), size=0.55, color="#101010", emit=0,
                   rot=(math.pi / 2, 0, math.pi), extrude=0.02)

    # улица: фонарь, скамейка, урна
    if _near(area, -12, 4.5, 6):
        glb("lamp", (-12, 4.5, 0))
        if night:
            add_point((-11.0, 4.5, 6.4), "#F59E0B", 900, 0.4, name="street_lamp")
    if _near(area, 11, 4.5, 4):
        glb("bench", (11, 4.5, 0))
    if _near(area, -4.5, 3.0, 2):
        glb("bin", (-4.5, 3.0, 0))

    # тёплый свет внутри витрины
    if _near(area, 0, -2, 20):
        add_point((0.0, -2.5, 6.0), "#ffe2b0", 900 if night else 260, 1.0, name="shop_light")


# ───────────────────────────── 3. площадь с голубиным автоматом ─────────────────────────────
def plaza(area, cam):
    P = (-30, 30, -22, 30)
    _floor("grass", area, (-90, 90, -90, 40), -0.02, mat_plastic("#7cb86a", rough=0.95))
    _floor("pavement", area, P, 0.0, mat_studs("#d6d0c4"))

    # фонтан
    if _near(area, -6, 9, 6):
        cyl("fountain_basin", 3.8, 1.0, (-6, 9, 0.5), mat_marble(rough=0.1))
        cyl("fountain_water", 3.4, 0.2, (-6, 9, 1.0), mat_glass("#5fb4e8", rough=0.05))
        cyl("fountain_jet", 0.35, 3.0, (-6, 9, 2.5), mat_glass("#9fd8ff", rough=0.05))

    # голубиный автомат: синий корпус 3×2×6.5, стеклянный фронт, пакетики, экран «$1»
    if _near(area, 4, -2, 4):
        box("vend_body", (3.0, 2.0, 6.5), (4.0, -2.0, 3.25), mat_plastic("#1e6fd9", rough=0.3), bevel=0.35, segs=4)
        box("vend_glass", (2.4, 0.08, 4.0), (4.0, -0.97, 3.4), mat_glass("#cfe9ff", rough=0.03))
        rng = random.Random(5)
        for r in range(3):
            for c in range(5):
                col = _BAG_COLORS[rng.randrange(len(_BAG_COLORS))]
                box(f"seed{r}{c}", (0.42, 0.22, 0.7), (2.9 + c * 0.5, -1.35, 2.2 + r * 1.2),
                    mat_plastic(col, rough=0.5), bevel=0.02)
        box("vend_screen", (2.0, 0.08, 0.9), (4.0, -0.97, 6.0), mat_emission("#6fd3ff", 3.0), bevel=0)
        text3d("$1", (4.0, -0.9, 6.0), size=0.8, color="#0b1a2a", emit=0,
               rot=(math.pi / 2, 0, math.pi), extrude=0.02)

    # стая голубей: 14 на земле и 5 в воздухе (z 3…7)
    rng = random.Random(7)
    ground = [(rng.uniform(-16, 16), rng.uniform(-12, 18), rng.uniform(0, 6.28)) for _ in range(14)]
    air = [(rng.uniform(-14, 14), rng.uniform(-10, 16), rng.uniform(3, 7), rng.uniform(0, 6.28)) for _ in range(5)]
    for x, y, a in ground:
        if _near(area, x, y, 1.0):
            glb("pigeon", (x, y, 0.0), rot_z=a)
    for x, y, z, a in air:
        if _near(area, x, y, 1.0):
            glb("pigeon", (x, y, z), rot_z=a)

    # скамейки, деревья, фонари
    for x, y, a in ((-12, 4, 0.0), (12, -6, math.pi / 2)):
        if _near(area, x, y, 3):
            glb("bench", (x, y, 0), rot_z=a)
    for x, y in ((-16, -8), (16, 6), (-14, 16), (16, 18)):
        if _near(area, x, y, 4):
            glb("tree", (x, y, 0))
    for x, y in ((-20, 0), (20, 0)):
        if _near(area, x, y, 3):
            glb("lamp", (x, y, 0), rot_z=math.pi / 2)

    # здания вокруг площади: дальний ряд у −Y (фасады к площади), боковые — у x=±48
    sky = (area[0] - 20, area[1] + 20, area[2] - 20, area[3] + 20)
    for i, (x, y, face, sign) in enumerate(((-26, -44, 1, "SHOP"), (0, -50, 1, "BANK"), (28, -44, 1, None),
                                             (-48, -16, 1, "CAFE"), (48, -18, 1, None))):
        tower(x, y, w=24, d=20, floors=8 + i % 3 * 2, style=i, face=face, sign=sign, night=False, cam=cam, area=sky)


# ───────────────────────────── 4. узкий кирпичный переулок ─────────────────────────────
def alley(area, cam, night=False):
    R = (-3.0, 3.0, -30.0, 24.0)
    k = 1.8 if night else 1.0
    brick = mat_brick()
    metal = mat_plastic("#3c4148", rough=0.5, metal=0.6)
    rng = random.Random(3)

    # мокрый асфальт и лужи (плоские зеркальные пятна)
    _floor("asphalt", area, R, 0.0, mat_plastic("#2a2c31", rough=0.22))
    for i in range(10):
        x, y = rng.uniform(-2.6, 2.6), rng.uniform(-28, 20)
        w = rng.uniform(1.2, 2.8)
        h = w * rng.uniform(0.6, 1.2)
        if _near(area, x, y, 1.0):
            plane(f"puddle{i}", (w, h), (x, y, 0.03), mat_glass("#16222e", rough=0.02))

    # кирпичные стены: левая (x=-3.5), правая (x=3.5), тупик (y=-30.5)
    _wall("alley_wl", area, cam, "x", -3.5, -30.5, 24.5, 0.0, 22.0, 1, brick, thick=1.0)
    _wall("alley_wr", area, cam, "x", 3.5, -30.5, 24.5, 0.0, 22.0, 1, brick, thick=1.0)
    _wall("alley_end", area, cam, "y", -30.5, -3.5, 3.5, 0.0, 22.0, 1, brick, thick=1.0)

    # пожарная лестница на левой стене: площадки, перила, ступени
    for z in (6.0, 12.0, 18.0):
        if _near(area, -2.2, 0, 6):
            box("fe_plat", (1.6, 4.0, 0.25), (-2.2, -0.5, z), metal, bevel=0)
            box("fe_rail", (0.1, 4.0, 1.0), (-1.45, -0.5, z + 0.6), metal, bevel=0)
    for i in range(12):
        y, z = -14.0 + i * 1.0, 0.4 + i * 0.5
        if _near(area, -2.3, y, 2):
            box("fe_step", (1.4, 0.9, 0.2), (-2.3, y, z), metal, bevel=0)

    # мусорный бак, ящики, трубы
    if _near(area, 1.6, -4.5, 3):
        box("dumpster", (3.2, 2.2, 2.4), (1.6, -4.5, 1.2), mat_plastic("#2f6b4f", rough=0.6), bevel=0.08)
        box("dumpster_lid", (3.3, 2.3, 0.15), (1.6, -4.5, 2.5), mat_plastic("#25563e", rough=0.6), bevel=0.03)
    if _near(area, -2.0, -10, 3):
        wood = mat_plastic("#9a6b3c", rough=0.8)
        box("crate0", (1.6, 1.6, 1.6), (-2.0, -10.0, 0.8), wood, bevel=0.05)
        box("crate1", (1.6, 1.6, 1.6), (-2.0, -10.0, 2.4), wood, bevel=0.05)
        box("crate2", (1.6, 1.6, 1.6), (-0.4, -9.2, 0.8), wood, bevel=0.05)
    if _near(area, -2.8, -8, 2):
        cyl("pipe_l", 0.22, 22.0, (-2.85, -8.0, 11.0), metal)
    if _near(area, 2.8, -16, 2):
        cyl("pipe_r", 0.22, 22.0, (2.85, -16.0, 11.0), metal)

    # неоновая вывеска «BAR» на кронштейне (читается с камеры)
    if _near(area, 0.8, -6.0, 5):
        box("neon_panel", (4.4, 0.2, 2.6), (0.8, -6.1, 12.0), mat_plastic("#1a0f1f", rough=0.5), bevel=0.04)
        text3d("BAR", (0.8, -5.95, 12.0), size=2.0, color="#ff3ea5", emit=8.0 * k,
               rot=(math.pi / 2, 0, math.pi), extrude=0.03)

    # тёплые и неоновые точечные источники
    if _near(area, 0.0, -6.0, 10):
        add_point((1.0, -6.0, 11.0), "#41f0ff", 500 * k, 0.8, name="neon_cyan")
        add_point((1.0, -6.0, 12.0), "#ff3ea5", 700 * k, 0.8, name="neon_pink")
        add_point((-1.2, -10.0, 6.0), "#ff8a3d", 600 * k, 0.6, name="alley_warm")
        add_point((0.5, 2.0, 9.0), "#ffb36b", 400 * k, 0.6, name="alley_warm2")


# ───────────────────────────── 5. школьный класс ─────────────────────────────
def donkey_cap(loc, s=1.0):
    """Ослиный колпак: бумажный конус с двумя серыми фетровыми ушами. loc — центр основания конуса.
    Возвращает список объектов (для крепления на голову персонажа — перенести/parent'ить к голове)."""
    x, y, z = loc
    paper = mat_plastic("#f7f0dc", rough=0.8)
    felt = mat_plastic("#7b7b80", rough=1.0)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.9 * s, radius2=0.04 * s, depth=2.6 * s,
                                    location=(x, y, z + 1.3 * s))
    cone = bpy.context.object
    cone.name = "donkey_cone"
    cone.data.materials.append(paper)
    objs = [cone]
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=16, ring_count=8,
                                             location=(x + sx * 0.55 * s, y, z + 2.9 * s))
        ear = bpy.context.object
        ear.name = "donkey_ear"
        ear.scale = (0.3 * s, 0.18 * s, 1.1 * s)
        ear.rotation_euler = (0, sx * 0.5, 0)
        ear.data.materials.append(felt)
        objs.append(ear)
    return objs


def classroom(area, cam):
    R = (-11.0, 11.0, -12.0, 14.0)
    H = 12.0
    side = mat_plastic("#eef1ea", rough=0.7)
    mint = mat_plastic("#cfe8d8", rough=0.7)
    frame = mat_plastic("#f7f3ea", rough=0.5)
    _floor("classroom_floor", area, R, 0.0, mat_plastic("#c9bca4", rough=0.5))
    _shell(area, cam, R, H, side, skip=("back", "front"), trim=mat_plastic("#8a7a64", rough=0.6))
    _wall("wall_back", area, cam, "y", -12.0, -11.0, 11.0, 0.0, H, 1, mint)
    _ceiling(area, cam, R, H, side)

    # окна на боковых стенах
    sky = mat_emission("#bfe3ff", 2.0)
    _window("win_l", area, cam, "x", -11.0, -6.0, 10.0, 4.0, 10.0, 1, sky, frame)
    _window("win_r", area, cam, "x", 11.0, -6.0, 10.0, 4.0, 10.0, -1, sky, frame)

    # доска с «АЛГЕБРА» и плакаты
    if _near(area, 0, -11.8, 6):
        glb("blackboard", (0.0, -11.85, 0.0))
        text3d("АЛГЕБРА", (0.0, -11.7, 2.5), size=1.2, color="#f5f5f0", emit=0.8,
               rot=(math.pi / 2, 0, math.pi), extrude=0.01)
    for x in (-6.5, 6.5):
        if _near(area, x, -11.7, 3):
            glb("poster", (x, -11.7, 6.0))

    # учительский стол, стул, колпак на столе
    if _near(area, 0, -8.2, 4):
        glb("desk", (0.0, -8.2, 0.0))
        glb("office_chair", (0.0, -6.4, 0.0), rot_z=math.pi)
        donkey_cap((2.0, -8.2, 3.62), s=0.8)

    # ряды школьных парт (передний проход — для героя у (3, 1.5))
    rng = random.Random(9)
    notebook_cols = ("#d64541", "#2f6fd6", "#e8a33a", "#3aa76d")
    for y in (4.5, 7.5, 10.5):
        for x in (-6.0, -2.0, 2.0, 6.0):
            if _near(area, x, y, 2.5):
                glb("school_desk", (x, y, 0.0))
                box("notebook", (0.9, 0.7, 0.1), (x + 0.3, y + 0.3, 1.45),
                    mat_plastic(notebook_cols[rng.randrange(4)], rough=0.6), bevel=0.02)

    # маленькая парта и стул Артура (масштаб 0.6): стул (0,-1) — место Артура
    if _near(area, 0.0, -1.5, 3):
        glb("school_desk", (0.0, -2.6, 0.0), scale=0.6)
        glb("chair", (0.0, -1.0, 0.0), scale=0.6)
        box("tiny_notebook", (0.5, 0.4, 0.06), (0.0, -2.4, 0.9), mat_plastic("#2f6fd6", rough=0.6), bevel=0.01)


# ───────────────────────────── 6. пентхаус с панорамой ─────────────────────────────
def penthouse(area, cam, night=False, bolt=0.0):
    R = (-16.0, 16.0, -14.0, 14.0)
    H = PENT_H
    ivory = mat_plastic("#f4efe6", rough=0.6)
    gold = mat_plastic("#d4af37", rough=0.22, metal=1.0)
    glass = mat_glass("#a9d4f5", rough=0.02)
    blanket = mat_plastic("#d8c2a0", rough=0.9)

    _floor("penthouse_marble", area, R, 0.0, mat_marble(rough=0.08))
    _shell(area, cam, R, H, ivory, skip=("back", "front"), trim=gold)
    _ceiling(area, cam, R, H, ivory)

    # панорамные окна на −Y стене, золотые импосты, фрамуга
    _block("pane", area, (-16, 16, -14.25, -13.75), 0.0, 20.0, glass)
    _block("pane_top", area, (-16, 16, -14.0, -13.5), 20.0, H, ivory)
    for x in range(-16, 17, 4):
        _block(f"mullion{x}", area, (x - 0.2, x + 0.2, -14.3, -13.7), 0.0, 20.0, gold)

    # ночной мегаполис за окнами: башни далеко (y −40…−240), земля под ними
    sky = (area[0] - 40, area[1] + 40, -240.0, -40.0)
    towers = ((-90, -70), (-50, -120), (-10, -80), (30, -150), (70, -95),
              (110, -130), (-120, -160), (150, -180), (-30, -190))
    for i, (x, y) in enumerate(towers):
        tower(x, y, w=22, d=18, floors=8 + (i * 3) % 9, style=i, face=1, night=night, cam=cam, area=sky)
    _floor("city_ground", sky, (sky[0], sky[1], -240.0, -14.0), -0.5,
           mat_plastic("#131a2b" if night else "#7f8c9b", rough=0.9))

    # диван, журнальный столик (золотая ножка, мраморная столешница)
    if _near(area, 2.0, -6.0, 6):
        glb("sofa_lux", (2.0, -6.0, 0.0))
    if _near(area, 2.0, -2.5, 3):
        cyl("coffee_top", 2.0, 0.35, (2.0, -2.5, 1.2), mat_marble(base="#f5f2ec", vein="#c7b9a0", rough=0.08))
        cyl("coffee_leg", 0.3, 1.1, (2.0, -2.5, 0.55), gold)
        cyl("coffee_foot", 1.2, 0.2, (2.0, -2.5, 0.1), gold)

    # люстра (origin — точка крепления к потолку, модель уходит вниз на 2.9)
    if _near(area, 0.0, -3.0, 10):
        glb("chandelier", (0.0, -3.0, H))

    # king-кровать (нативный размер; верх 3.4) с пледом на ногах
    if _near(area, -6.0, -2.0, 6):
        glb("bed", (-6.0, -2.0, 0.0))
        box("blanket", (6.2, 4.2, 0.35), (-6.0, 0.9, BED_TOP + 0.1), blanket, bevel=0.1)

    if _near(area, -12, 10, 4):
        glb("plant", (-12, 10, 0))
    if _near(area, 12, -10, 4):
        glb("plant", (12, -10, 0))

    # свет: тёплый потолочный, ночью — холодная луна в окна, молния (bolt)
    if _near(area, 0.0, -14.0, 22):
        add_point((0.0, 0.0, 16.0), "#fff1dc", 500 if night else 900, 1.5, name="pent_ceiling")
        if night:
            moon = add_area((0.0, -30.0, 12.0), (math.pi / 2, 0, 0), size=60, color="#8fb4ff", energy=7000,
                            name="moon_win")
            moon.data.use_shadow = False  # луна светит сквозь стекло
        if bolt > 0:
            flash = add_area((0.0, -30.0, 12.0), (math.pi / 2, 0, 0), size=60, color="#ffffff",
                             energy=40000 * bolt, name="lightning")
            flash.data.use_shadow = False


# ───────────────────────────── 7. вход в пентхаус (двойная дверь) ─────────────────────────────
def entrance_door(area, cam, knock=0.0):
    R = (-10.0, 10.0, 0.0, 14.0)
    H = ENTRANCE_H
    ivory = mat_plastic("#efe7d8", rough=0.6)
    marble = mat_marble(rough=0.08)
    gold = mat_plastic("#d4af37", rough=0.22, metal=1.0)
    wood = mat_plastic("#3b2418", rough=0.45)
    panel = mat_plastic("#4e3022", rough=0.45)
    k = max(0.0, min(1.0, knock))
    leaf_y = 0.25 + 0.4 * k          # центр створок по Y (knock сдвигает к +Y)
    front = leaf_y + 0.25            # лицевая плоскость створок

    _floor("entrance_marble", area, R, 0.0, marble)
    _shell(area, cam, R, H, ivory, skip=("back", "front"))
    _ceiling(area, cam, R, H, ivory)
    _wall("door_wall", area, cam, "y", -0.3, -10.0, 10.0, 0.0, H, 1, ivory, thick=0.6)

    # мраморная рама проёма
    _block("frame_top", area, (-5.8, 5.8, 0.0, 0.6), 11.3, 12.1, marble)
    _block("frame_l", area, (-5.8, -4.9, 0.0, 0.6), 0.0, 11.3, marble)
    _block("frame_r", area, (4.9, 5.8, 0.0, 0.6), 0.0, 11.3, marble)

    # тёплая полоска света в щели под дверями
    if _near(area, 0.0, 0.3, 6):
        box("door_gap_light", (9.6, 0.12, 0.22), (0.0, 0.3, 0.14), mat_emission("#F59E0B", 6.0), bevel=0)

    # створки: тёмное дерево, филёнки, золотые ручки
    for sx in (-1, 1):
        lx = sx * 2.5
        box(f"leaf{sx}", (4.6, 0.5, 11.0), (lx, leaf_y, 5.8), wood, bevel=0.03)
        for zc in (3.0, 8.6):
            box(f"panel{sx}_{zc}", (3.4, 0.08, 4.0), (lx, front + 0.04, zc), panel, bevel=0.02)
        cyl(f"handle{sx}", 0.13, 0.9, (sx * 0.6, front + 0.45, 5.8), gold, rot=(math.pi / 2, 0, 0))

    # консоль слева, мраморная столешница, золотые ножки, растение справа
    if _near(area, -7.8, 1.6, 4):
        box("console_top", (3.4, 1.0, 0.3), (-7.8, 1.6, 3.0), marble, bevel=0.03)
        for dx in (-1.5, 1.5):
            box("console_leg", (0.25, 0.25, 2.85), (-7.8 + dx, 1.6, 1.42), gold, bevel=0)
    if _near(area, 7.8, 2.5, 4):
        glb("plant", (7.8, 2.5, 0))

    # свет: люстра холла и тёплая лампа за дверью (тени выключены, свет «просачивается» сквозь стену)
    if _near(area, 0.0, 6.0, 10):
        add_point((0.0, 7.0, 13.0), "#fff1dc", 1200, 1.0, name="hall_light")
    leak = add_point((0.0, -1.2, 1.2), "#F59E0B", 400, 0.6, name="door_leak")
    leak.data.use_shadow = False


def briefcase(loc, open=0.0):
    """Чёрный жёсткий кейс: корпус 2.4×0.9×1.2, золотые уголки, ручка, табличка. open∈[0,1] — крышка откидывается
    на шарнире у заднего края (до ~109°), на корпусе видны пачки денег. Возвращает список объектов."""
    x, y, z = loc
    o = max(0.0, min(1.0, open))
    blk = mat_plastic("#111114", rough=0.3)
    gold = mat_plastic("#d4af37", rough=0.22, metal=1.0)
    cash = mat_plastic("#5f9b5a", rough=0.6)
    band = mat_plastic("#d9b44a", rough=0.4)
    objs = []
    objs.append(box("bc_body", (2.4, 0.9, 1.2), (x, y, z + 0.6), blk, bevel=0.05))
    for dx in (-1.1, 1.1):
        for dy in (-0.4, 0.4):
            objs.append(box("bc_corner", (0.22, 0.22, 1.24), (x + dx, y + dy, z + 0.6), gold, bevel=0))
    objs.append(box("bc_label", (0.8, 0.04, 0.35), (x, y - 0.47, z + 0.8), gold, bevel=0))
    for dx in (-0.35, 0.35) if o <= 0.02 else ():
        objs.append(box("bc_handle_post", (0.12, 0.12, 0.3), (x + dx, y, z + 1.35), gold, bevel=0))
    if o <= 0.02:
        objs.append(box("bc_handle", (0.9, 0.15, 0.2), (x, y, z + 1.6), gold, bevel=0.03))

    # крышка на шарнире (задний край y+0.45, верх корпуса z+1.2)
    a = o * 1.9
    lx, ly, lz = _rot_x((0.0, 0.45, 0.075), a)  # шарнир у дальнего от камеры края (−Y): крышка не закрывает деньги
    objs.append(box("bc_lid", (2.4, 0.9, 0.15), (x + lx, y - 0.45 + ly, z + 1.2 + lz), blk,
                    bevel=0.03, rot=(a, 0, 0)))

    # пачки денег на корпусе (видны при открытой крышке)
    if o > 0.02:
        for i in range(4):
            for j in range(2):
                for k in range(3):
                    cx = x - 0.9 + i * 0.6
                    cy = y - 0.2 + j * 0.4
                    objs.append(box("bc_cash", (0.5, 0.34, 0.1), (cx, cy, z + 1.2 + 0.05 + k * 0.1), cash, bevel=0))
                objs.append(box("bc_band", (0.52, 0.36, 0.03), (x - 0.9 + i * 0.6, y - 0.2 + j * 0.4, z + 1.2 + 0.15),
                                band, bevel=0))
    return objs
