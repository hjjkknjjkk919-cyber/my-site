"""characters.py — персонажи конвейера «Ценник над головой» (Blender 4.0, headless).

Соглашения: единицы — студы (персонаж ≈ 6.5 ед.), ось Z вверх.
Персонаж смотрит на +Y (камера обычно на +Y, смотрит на −Y). Экран-вправо = −X.
R-рука = shoulder.R (x<0), L-рука = shoulder.L (x>0).

Иерархия объектов:
    char_root (Empty: положение и масштаб персонажа)
      └ armature (кости root, hips, torso, neck, head, shoulder.L/R, hip.L/R)
          └ меши частей (каждый привязан к своей кости, parent_type=BONE)
Все меши привязаны через matrix_parent_inverse = rest^-1, поэтому в покое мировые
координаты совпадают с координатами, заданными при построении.
"""
import math
import os
import sys
import wave

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_core as rc  # noqa: E402
from render_core import box, cyl, glb, hexrgb, link, mat_emission, mat_plastic  # noqa: E402

FPS = rc.FPS
HERE = os.path.dirname(os.path.abspath(__file__))
FACE_DIR = os.path.join(HERE, "faces")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
VOICE_WAV = "/home/user/my-site/public/price_v4/voice.wav"
SKINS = ("broke", "hustle", "boss")
EMOTIONS = ("tired", "panic", "scheming", "smug", "rich_eyes", "shocked",
            "happy", "laugh", "angry", "cry", "surprised", "npc")
VARIANTS = ("c", "o", "b")  # c = открытые глаза/закрытый рот, o = открытый рот, b = моргание
FACE_R = 0.735                    # открытый цилиндр лица чуть больше головы (0.70)
FACE_HALF_ARC = math.radians(60)  # фронтальная дуга 120°
HEAD_C = 4.74                     # центр головы по Z (Lego-минифигурка: ниже и шире, «бочонок»)
HEAD_H = 1.12
HEAD_R = 0.70
STYLE_HEX = {"red": "#ff3b30", "cyan": "#00F0FF", "gold": "#FFC640",
             "grey": "#9CA3AF", "green": "#34D399"}
DEFAULT_COLORS = {"skin": "#F5C48C", "shirt": "#3b82f6", "pants": "#334155", "shoe": "#1f2937"}

# имя кости: (голова, хвост, родитель) — покой, координаты в студах
BONES = {
    "root": ((0, 0, 0), (0, 0, 0.5), None),
    "hips": ((0, 0, 2.0), (0, 0, 2.5), "root"),
    "torso": ((0, 0, 2.0), (0, 0, 4.0), "hips"),
    "neck": ((0, 0, 4.05), (0, 0, 4.35), "torso"),
    "head": ((0, 0, 4.05), (0, 0, 5.0), "neck"),
    "shoulder.L": ((1.5, 0, 3.75), (1.5, 0, 2.75), "torso"),
    "shoulder.R": ((-1.5, 0, 3.75), (-1.5, 0, 2.75), "torso"),
    "hip.L": ((0.5, 0, 2.0), (0.5, 0, 1.0), "root"),
    "hip.R": ((-0.5, 0, 2.0), (-0.5, 0, 1.0), "root"),
}


# ───────────────────────────── привязка и скелет ─────────────────────────────
def _attach(obj, arm, bone):
    """Привязка к кости без смещения: мировая позиция сохраняется."""
    b = arm.data.bones[bone]
    # Blender цепляет ребёнка к ХВОСТУ кости; вращение кости идёт вокруг головы (сустава).
    tail_rest = b.matrix_local @ Matrix.Translation((0, b.length, 0))
    obj.parent = arm
    obj.parent_type = "BONE"
    obj.parent_bone = bone
    obj.matrix_parent_inverse = tail_rest.inverted()
    return obj


def _empty(name, loc, scale=(1, 1, 1)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 0.5
    e.location = loc
    e.scale = scale
    return link(e)


def _make_armature(name, parent):
    ad = bpy.data.armatures.new(name + "_rig")
    arm = link(bpy.data.objects.new(name + "_rig", ad))
    arm.parent = parent
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for bn, (h, t, p) in BONES.items():
        eb = ad.edit_bones.new(bn)
        eb.head, eb.tail = h, t
        if p:
            eb.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.select_set(False)
    return arm


def _finish_bezier(ob):
    """Все ключи — BEZIER с авто-сглаживанием (как в render_core.camera_rig)."""
    ad = ob.animation_data
    if not ad or not ad.action:
        return
    for fc in ad.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


def make_r6(name, skin_colors=None, scale=1.0, height_var=1.0, loc=(0, 0, 0),
            hero=False, shirt_spec=(0.28, 0.0)):
    """R6-персонаж (Lego-голова). skin_colors: {'skin','shirt','pants','shoe'} (hex).
    shirt_spec = (roughness, metallic) для торса/рук. Возвращает dict-персонажа."""
    col = dict(DEFAULT_COLORS)
    col.update(skin_colors or {})
    root = _empty(name + "_root", loc, (scale, scale, scale * height_var))
    arm = _make_armature(name, root)
    ch = {"name": name, "root": root, "arm": arm, "hero": hero, "scale": scale,
          "height_var": height_var, "objs": [root, arm], "parts": {}, "faces": {},
          "emo_st": {}, "var_st": {}, "tags": [], "tag_parts": {}}

    skin = mat_plastic(col["skin"])
    shirt = mat_plastic(col["shirt"], rough=shirt_spec[0], metal=shirt_spec[1])
    pants = mat_plastic(col["pants"])
    shoe = mat_plastic(col["shoe"], rough=0.35)

    def add(o, bone, key=None):
        _attach(o, arm, bone)
        ch["objs"].append(o)
        if key:
            ch["parts"][key] = o
        return o

    for side, x in (("L", 0.5), ("R", -0.5)):          # ноги 1×2×1 + ботинки
        add(box(f"leg_{side}", (1, 1, 2), (x, 0, 1.0), pants), f"hip.{side}", f"leg_{side}")
        add(box(f"shoe_{side}", (1.1, 1.45, 0.5), (x, 0.2, 0.25), shoe), f"hip.{side}")
    add(box("torso", (2, 1, 2), (0, 0, 3.0), shirt), "torso", "torso")
    for side, x in (("L", 1.5), ("R", -1.5)):          # руки 1×2×1 + кисти
        bone = f"shoulder.{side}"
        add(box(f"arm_{side}", (1, 1, 2), (x, 0, 2.75), shirt), bone, f"arm_{side}")
        add(box(f"hand_{side}", (1, 1, 1), (x, 0, 1.25), skin), bone, f"hand_{side}")
    add(cyl("neck", 0.35, 0.3, (0, 0, 4.2), skin, verts=16), "neck", "neck")
    head = cyl("head", HEAD_R, HEAD_H, (0, 0, HEAD_C), skin, verts=40)
    bv = head.modifiers.new("Bevel", "BEVEL")  # мягкие ободки Lego-головы
    bv.width, bv.segments = 0.24, 6
    add(head, "head", "head")
    add(cyl("stud", 0.3, 0.16, (0, 0, HEAD_C + HEAD_H / 2 + 0.08), skin, verts=24), "head", "stud")

    _bake_faces(ch)  # лицо по умолчанию: npc (открытые глаза, закрытый рот)
    return ch


def make_npc(name, skin_colors=None, loc=(0, 0, 0), scale=1.0, height_var=1.0):
    """Классический NPC: R6 без аксессуаров, лицо npc."""
    return make_r6(name, skin_colors, scale=scale, height_var=height_var, loc=loc, hero=False)


def _keep(ch, o):
    ch["objs"].append(o)
    return o


# ───────────────────────────── 2D-лица ─────────────────────────────
_IMG_CACHE = {}


def _face_image(path):
    if path not in _IMG_CACHE:
        _IMG_CACHE[path] = bpy.data.images.load(path, check_existing=True)
    return _IMG_CACHE[path]


def _face_material(emo, var, hero):
    key = f"face_{emo}_{var}{'_h' if hero else ''}"
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    fname = f"{emo}_{var}" + ("_hero" if hero else "") + ".png"
    img = _face_image(os.path.join(FACE_DIR, fname))
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.3
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 0.25
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    m.blend_method = "BLEND"
    try:
        m.shadow_method = "NONE"
    except (AttributeError, TypeError):
        pass
    m.use_backface_culling = False
    return m


def _face_obj(ch, emo, var):
    """Один меш-сегмент лица (дуга 120°) на каждый используемый вариант."""
    key = (emo, var)
    if key in ch["faces"]:
        return ch["faces"][key]
    n = 48
    zb, zt = HEAD_C - HEAD_H / 2, HEAD_C + HEAD_H / 2
    verts, uvs = [], []
    for i in range(n + 1):
        th = -FACE_HALF_ARC + 2 * FACE_HALF_ARC * i / n
        x, y = FACE_R * math.sin(th), FACE_R * math.cos(th)
        verts += [(x, y, zb), (x, y, zt)]
    faces = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]
    me = bpy.data.meshes.new(f"face_{ch['name']}_{emo}_{var}")
    me.from_pydata(verts, [], faces)
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for loop in me.loops:  # u: +X (экран-влево) → 0; v: низ → 0, верх → 1
        vx, vy, vz = me.vertices[loop.vertex_index].co
        th = math.atan2(vx, vy)
        uv.data[loop.index].uv = (0.5 - th / (2 * FACE_HALF_ARC), (vz - zb) / (zt - zb))
    hero = ch["hero"]
    ob = bpy.data.objects.new(f"face_{ch['name']}_{emo}_{var}", me)
    rc.link(ob)
    ob.data.materials.append(_face_material(emo, var, hero))
    _attach(ob, ch["arm"], "head")
    ob.hide_render = True
    ch["objs"].append(ob)
    ch["faces"][key] = ob
    return ob


def _bake_faces(ch):
    """Переключение лиц: по каждому изменению состояния (эмоция, вариант) — keyframe hide_render."""
    frames = sorted(set(ch["emo_st"]) | set(ch["var_st"]))
    if not frames:
        frames = [1]
    emo, var, prev = "npc", "c", None
    changes = []
    for f in frames:
        emo = ch["emo_st"].get(f, emo)
        var = ch["var_st"].get(f, var)
        if (emo, var) != prev:
            changes.append((f, emo, var))
            prev = (emo, var)
    for _, emo, var in changes:
        _face_obj(ch, emo, var)
    for ob in ch["faces"].values():
        ob.animation_data_clear() if ob.animation_data else None
    for f, emo, var in changes:
        for (e, v), ob in ch["faces"].items():
            ob.hide_render = not (e == emo and v == var)
            ob.keyframe_insert("hide_render", frame=f)
    for ob in ch["faces"].values():
        if ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def set_face_track(char, keys):
    """keys = [(frame, emotion), ...] — эмоция держится до следующего ключа."""
    for f, emo in sorted(keys):
        if emo not in EMOTIONS:
            raise ValueError(f"unknown emotion: {emo}")
        char["emo_st"][int(f)] = emo
    _bake_faces(char)


def apply_blink_and_lipsync(char, f0, f1, envelope, thr=0.18):
    """Моргание каждые 2.5 с (3 кадра закрыты) и открытый рот там, где envelope[f] > thr."""
    for f in range(int(f0), int(f1) + 1):
        rel = (f - f0) % 75
        if rel in (50, 51, 52):
            char["var_st"][f] = "b"
        elif f < len(envelope) and envelope[f] > thr:
            char["var_st"][f] = "o"
        else:
            char["var_st"][f] = "c"
    _bake_faces(char)


def voice_envelope(path_wav=VOICE_WAV, fps=FPS):
    """Per-frame RMS озвучки, нормализованный 0..1 (wave + numpy)."""
    with wave.open(path_wav, "rb") as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if sw == 1:
        a = (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128) / 128.0
    elif sw == 2:
        a = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    else:
        a = np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2147483648.0
    a = a.reshape(-1, ch).mean(axis=1)
    win = sr / fps
    n = int(len(a) / sr * fps)
    out = np.zeros(n)
    for i in range(n):
        seg = a[int(i * win):int((i + 1) * win)]
        out[i] = math.sqrt(float(np.mean(seg * seg))) if len(seg) else 0.0
    mx = float(out.max()) or 1.0
    return (out / mx).tolist()


# ───────────────────────────── анимация ─────────────────────────────
# Углы в градусах (rx, ry, rz). Руки: только вперёд/вверх, 0..115°. Локтей нет.
POSES = {
    "stand": {},
    "point": {"shoulder.R": (90, 0, 0), "head": (-4, 0, 0)},
    "cheer": {"shoulder.L": (115, 0, 0), "shoulder.R": (115, 0, 0), "head": (-8, 0, 0)},
    "shrug": {"shoulder.L": (30, 0, 0), "shoulder.R": (30, 0, 0), "neck": (0, 0, 0), "head": (-6, 0, 0)},
    "hands_on_head": {"shoulder.L": (110, 0, 0), "shoulder.R": (110, 0, 0), "head": (-10, 0, 0)},
    "think": {"shoulder.R": (100, 0, 0), "head": (6, 0, 0)},
    "carry": {"shoulder.L": (80, 0, 0), "shoulder.R": (80, 0, 0)},
    "sit": {"hip.L": (90, 0, 0), "hip.R": (90, 0, 0), "torso": (4, 0, 0)},
    "kneel": {"hip.L": (90, 0, 0), "hip.R": (4, 0, 0), "torso": (6, 0, 0)},
    "lean_forward": {"torso": (18, 0, 0), "head": (-8, 0, 0), "shoulder.L": (20, 0, 0), "shoulder.R": (20, 0, 0)},
    "hold_phone": {"shoulder.L": (105, 0, 0), "shoulder.R": (10, 0, 0), "head": (10, 0, 0)},
    "wave": {"shoulder.R": (115, 0, 0), "shoulder.L": (5, 0, 0)},
}
# вертикальный сдвиг корня (сидение/коленопреклонение), метры-студы в пространстве кости
POSE_ROOT_Z = {"sit": -1.0, "kneel": -0.85}


def _key_bone(ch, bone, frame, rot_deg=(0, 0, 0), loc=None, scale=None):
    pb = ch["arm"].pose.bones[bone]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = [math.radians(v) for v in rot_deg]
    pb.keyframe_insert("rotation_euler", frame=frame)
    if loc is not None:
        pb.location = loc
        pb.keyframe_insert("location", frame=frame)
    if scale is not None:
        pb.scale = scale
        pb.keyframe_insert("scale", frame=frame)


def pose(char, frame, name):
    """Ставит позу ключом в frame. Неуказанные кости — в ноль (покой)."""
    if name not in POSES:
        raise ValueError(f"unknown pose: {name}")
    spec = POSES[name]
    for bn in BONES:
        _key_bone(char, bn, frame, spec.get(bn, (0, 0, 0)))
    if name == "wave":  # маханье: кисть-рука качается в стороне
        for i, f in enumerate(range(frame, frame + 36, 6)):
            _key_bone(char, "shoulder.R", f, (115, 0, 12 if i % 2 == 0 else -12))
    z = POSE_ROOT_Z.get(name, 0.0)
    if z:
        pb = char["arm"].pose.bones["root"]
        pb.location = (0, 0, z)
        pb.keyframe_insert("location", frame=frame)
    _finish_bezier(char["arm"])
    return char


def walk_cycle(char, f0, f1, speed, start_loc, direction):
    """Ходьба: корень (Empty) едет от start_loc по direction со скоростью speed (студы/с),
    ноги и руки качаются в противофазе, корень-кость даёт лёгкий bob. Персонаж разворачивается
    лицом по direction. start_loc — мировые (x, y); direction — вектор (dx, dy)."""
    dx, dy = direction
    n = math.hypot(dx, dy) or 1.0
    dx, dy = dx / n, dy / n
    char["root"].rotation_euler = (0, 0, math.atan2(-dx, dy))
    char["root"].keyframe_insert("rotation_euler", frame=f0)
    dist = speed * (f1 - f0) / FPS
    char["root"].location = (start_loc[0], start_loc[1], 0.0)
    char["root"].keyframe_insert("location", frame=f0)
    char["root"].location = (start_loc[0] + dx * dist, start_loc[1] + dy * dist, 0.0)
    char["root"].keyframe_insert("location", frame=f1)
    period = 24.0  # кадров на полный цикл (~0.8 с)
    for f in range(int(f0), int(f1) + 1, 4):
        ph = 2 * math.pi * (f - f0) / period
        s = math.sin(ph)
        _key_bone(char, "hip.L", f, (26 * s, 0, 0))
        _key_bone(char, "hip.R", f, (-26 * s, 0, 0))
        _key_bone(char, "shoulder.L", f, (-18 * s, 0, 0))
        _key_bone(char, "shoulder.R", f, (18 * s, 0, 0))
        _key_bone(char, "root", f, (0, 0, 0), loc=(0, 0, 0.12 * abs(math.cos(ph))))
        _key_bone(char, "head", f, (0, 0, 0))
    _finish_bezier(char["arm"])
    _finish_bezier(char["root"])
    return char


def squash(char, frame, amount):
    """Squash & stretch корня: scale z = 1−a, xy = 1+a/2, возврат к 1 за 6 кадров."""
    a = float(amount)
    pb = char["arm"].pose.bones["root"]
    pb.scale = (1 + a / 2, 1 + a / 2, 1 - a)
    pb.keyframe_insert("scale", frame=frame)
    pb.scale = (1, 1, 1)
    pb.keyframe_insert("scale", frame=frame + 6)
    _finish_bezier(char["arm"])
    return char


def secondary_wobble(objs, f0, f1, amp_deg=6.0, period=20.0, decay=60.0):
    """Затухающее покачивание рогов/цепи/короны при ходьбе (вращение по X и Z)."""
    for ob in objs:
        base = tuple(ob.rotation_euler)
        for f in range(int(f0), int(f1) + 1, 2):
            t = f - f0
            k = math.exp(-t / decay) * amp_deg
            ob.rotation_euler = (base[0] + math.radians(k * math.sin(2 * math.pi * t / period)),
                                 base[1], base[2] + math.radians(0.5 * k * math.cos(2 * math.pi * t / period)))
            ob.keyframe_insert("rotation_euler", frame=f)
        _finish_bezier(ob)
    return objs


# ───────────────────────────── герой и аксессуары ─────────────────────────────
HERO_SKINS = {
    "broke": dict(skin="#F2C48F", shirt="#5f6f86", pants="#5a5f45", shoe="#eceff3", shirt_spec=(0.6, 0.0)),
    "hustle": dict(skin="#E9B98A", shirt="#121216", pants="#16161c", shoe="#f5f5f5", shirt_spec=(0.15, 0.3)),
    "boss": dict(skin="#F2C48F", shirt="#f5f1e6", pants="#f5f1e6", shoe="#f5f1e6", shirt_spec=(0.3, 0.0)),
}


def _fit_glb(name, inst, target):
    """Масштаб импортированной glb-модели под ширину target (по мировому bbox исходника)."""
    from mathutils import Vector
    bpy.context.view_layer.update()
    _, objs = rc._GLB_CACHE[name]
    vs = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    if not vs:
        return
    ext = max(max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3))
    k = target / ext if ext > 0 else 1.0
    inst.scale = (k, k, k)


def _glb_on_bone(ch, name, bone, loc, target, rot_z=0.0):
    inst = glb(name, loc=loc, rot_z=rot_z)
    _fit_glb(name, inst, target)
    _attach(inst, ch["arm"], bone)
    ch["objs"].append(inst)
    ch["parts"][name] = inst
    return inst


def _proc(ch, name, size, loc, bone, mat, bevel=0.035, key=None):
    o = box(name, size, loc, mat=mat, bevel=bevel)
    _attach(o, ch["arm"], bone)
    ch["objs"].append(o)
    if key:
        ch["parts"][key] = o
    return o


def _chain(ch, gold, n=14):
    """Цепь из n торов, лежит на груди: звенья в плоскости XZ и перпендикулярно (чередуются)."""
    for i in range(n):
        t = -0.65 + 1.3 * i / (n - 1)
        z = 3.55 - 0.22 * (t / 0.65) ** 2          # провис по груди
        rot = (math.pi / 2, 0, 0) if i % 2 == 0 else (0, math.pi / 2, 0)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.022,
                                         major_segments=16, minor_segments=8,
                                         location=(t, 0.56, z), rotation=rot)
        o = bpy.context.object
        o.name = f"chain_{i}"
        o.data.materials.append(gold)
        bpy.ops.object.shade_smooth()
        _attach(o, ch["arm"], "torso")
        ch["objs"].append(o)


def make_hero(skin="broke", loc=(0, 0, 0), scale=1.0, height_var=1.0):
    """Герой «Ценник»: скин broke | hustle | boss. Возвращает персонажа (ch) с ключами
    'parts' и (для boss) 'crown' — короной, которую можно анимировать отдельно."""
    if skin not in SKINS:
        raise ValueError(f"unknown skin: {skin}")
    sp = HERO_SKINS[skin]
    ch = make_r6(f"hero_{skin}", {k: sp[k] for k in ("skin", "shirt", "pants", "shoe")},
                 scale=scale, height_var=height_var, loc=loc, hero=True, shirt_spec=sp["shirt_spec"])
    ch["skin"] = skin
    arm = ch["arm"]

    # кроссовки: полоски шнурков (все скины)
    lace = mat_plastic("#2a2f3a", rough=0.5)
    for side, x in (("L", 0.5), ("R", -0.5)):
        for k in range(3):
            _proc(ch, f"lace_{side}{k}", (0.6, 0.07, 0.04), (x, 0.3 + 0.15 * k, 0.52), f"hip.{side}", lace)

    # аксессуары головы (все скины): шапка с рогами, чёлка, визор
    # шапка НАДЕТА: origin glb = центр головы, отворот (низ шапки) ложится на HEAD_C+0.28 — прямо над бровями,
    # купол обхватывает голову и закрывает шип; визор — на отвороте; чёлка выглядывает из-под отворота
    _glb_on_bone(ch, "beanie", "head", (0, 0, HEAD_C - 0.06), 1.8)
    _glb_on_bone(ch, "bangs", "head", (0.08, 0.66, HEAD_C + 0.12), 1.25)
    _proc(ch, "visor", (1.34, 0.14, 0.2), (0, 0.86, HEAD_C + 0.4), "head",
          mat_emission("#00F0FF", strength=3.0), bevel=0.05, key="visor")

    if skin == "broke":
        hoodie = mat_plastic(sp["shirt"], rough=0.6)
        _proc(ch, "hood", (1.4, 0.5, 1.1), (0, -0.6, 4.35), "neck", hoodie, bevel=0.12)
        _proc(ch, "patch", (0.5, 0.04, 0.5), (0.25, 0.52, 2.9), "torso", mat_plastic("#8b6b45", rough=0.8), key="patch")
        pock = mat_plastic(sp["pants"], rough=0.7)
        _proc(ch, "pocket_L", (0.12, 0.7, 0.8), (1.03, 0.0, 1.0), "hip.L", pock)
        _proc(ch, "pocket_R", (0.12, 0.7, 0.8), (-1.03, 0.0, 1.0), "hip.R", pock)
    elif skin == "hustle":
        neon = mat_emission("#00F0FF", strength=4.0)
        _proc(ch, "neon_collar", (2.0, 0.04, 0.06), (0, 0.52, 3.97), "torso", neon)
        for x in (-0.8, 0.8):
            _proc(ch, f"neon_chest_{x}", (0.06, 0.04, 1.6), (x, 0.52, 3.0), "torso", neon)
        for side, x in (("L", 1.5), ("R", -1.5)):
            _proc(ch, f"neon_arm_{side}", (0.08, 0.04, 1.8), (x, 0.52, 2.75), f"shoulder.{side}", neon)
        gold = mat_plastic("#FFC640", rough=0.2, metal=0.9)
        _chain(ch, gold, 14)
    elif skin == "boss":
        gold = mat_plastic("#FFC640", rough=0.16, metal=0.9)
        for x in (-0.92, 0.92):
            _proc(ch, f"lapel_{x}", (0.1, 0.04, 2.0), (x, 0.52, 2.9), "torso", gold)
        _proc(ch, "tie", (0.24, 0.06, 1.3), (0, 0.53, 3.0), "torso", gold, key="tie")
        _proc(ch, "tie_knot", (0.32, 0.1, 0.3), (0, 0.56, 3.7), "torso", gold)
        crown = glb("crown", loc=(0, 0, HEAD_C + HEAD_H / 2 + 0.35))  # плавает над головой, отдельный объект
        _fit_glb("crown", crown, 1.7)
        ruby = mat_plastic("#c1121f", rough=0.05, sss=0.4, emit="#ff2d55", emit_str=0.6)
        for gx, gz in ((-0.35, 0.15), (0.0, 0.2), (0.35, 0.15)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, segments=12, ring_count=8, location=(gx, -0.05, gz))
            g = bpy.context.object
            g.name = f"ruby_{gx}"
            g.data.materials.append(ruby)
            bpy.ops.object.shade_smooth()
            g.parent = crown
            g.matrix_parent_inverse = Matrix.Identity(4)
            ch["objs"].append(g)
        ch["crown"] = crown
        ch["objs"].append(crown)
    _bake_faces(ch)
    return ch


# ───────────────────────────── ценник (голографическая табличка) ─────────────────────────────
TAG_Z = 7.3  # высота центра таблички над землёй для стоящего персонажа


def _vis_keys(objs, states):
    """states = [(frame, visible)] — keyframe hide_render (константа, как у лиц)."""
    for ob in objs:
        for f, vis in states:
            ob.hide_render = not vis
            ob.keyframe_insert("hide_render", frame=f)
        if ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def _build_tag(target, text, style):
    """target: персонаж (dict) → табличка прикреплена к кости root над головой;
    tuple (x, y, z) → свободная табличка в мире. Плоскость таблички смотрит на +Y."""
    if style not in STYLE_HEX:
        raise ValueError(f"unknown style: {style}")
    col = STYLE_HEX[style]
    tag = _empty(f"PriceTag_{text}", (0, 0, TAG_Z) if isinstance(target, dict) else tuple(target))

    # текст: неон, Cyrillic-шрифт DejaVu; повёрнут так, что читается с +Y
    cu = bpy.data.curves.new(f"txt_{text}", "FONT")
    cu.body = text
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = 0.42
    cu.extrude = 0.03
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    to = bpy.data.objects.new(f"tag_text_{text}", cu)
    rc.link(to)
    to.data.materials.append(mat_emission(col, strength=6.0))
    bpy.context.view_layer.update()
    tw = to.dimensions.x or 0.45 * len(text)
    to.location = (0, 0.1, 0.0)
    to.rotation_euler = (math.pi / 2, 0, math.pi)

    w, h = max(2.6, tw + 0.9), 1.1
    slab = box(f"tag_slab_{text}", (w, 0.16, h), (0, 0, 0), mat_plastic("#0a0d14", rough=0.08, sss=0.0), bevel=0.07)
    em = mat_emission(col, strength=5.0)
    parts = [slab, to]
    parts.append(box("tag_bt", (w + 0.06, 0.05, 0.05), (0, 0.085, h / 2), em, bevel=0))
    parts.append(box("tag_bb", (w + 0.06, 0.05, 0.05), (0, 0.085, -h / 2), em, bevel=0))
    parts.append(box("tag_bl", (0.05, 0.05, h), (-w / 2, 0.085, 0), em, bevel=0))
    parts.append(box("tag_br", (0.05, 0.05, h), (w / 2, 0.085, 0), em, bevel=0))
    for p in parts:
        p.parent = tag
        p.matrix_parent_inverse = Matrix.Identity(4)

    ch = target if isinstance(target, dict) else None
    if ch is not None:
        _attach(tag, ch["arm"], "root")
        ch["objs"].append(tag)
        ch["tags"].append(tag)
    ch_objs = list(parts)
    return {"empty": tag, "parts": ch_objs, "char": ch, "loc": None if ch else tuple(target),
            "text": text, "style": style}


def price_tag(char_or_loc, text, style="cyan"):
    """Ценник над головой. char_or_loc: персонаж (прикрепляется к корню, не к голове) или (x,y,z)."""
    tag = _build_tag(char_or_loc, text, style)
    for p in tag["parts"]:
        if isinstance(char_or_loc, dict):
            char_or_loc["objs"].append(p)
    return tag


def retag(tag, frame, new_text, new_style):
    """Замена текста: старая табличка видна до frame, новая — с frame (hide_render-ключи)."""
    new = _build_tag(tag["char"] if tag["char"] else tag["loc"], new_text, new_style)
    _vis_keys(tag["parts"], [(1, True), (int(frame), False)])
    _vis_keys(new["parts"], [(1, False), (int(frame), True)])
    return new


def blink_tag(tag, f0, f1, period=12):
    """Мигание таблички: видна/скрыта по полупериоду period/2 между f0 и f1."""
    half = max(1, int(period) // 2)
    states = []
    k = 0
    f = int(f0)
    while f <= f1:
        states.append((f, k % 2 == 0))
        k += 1
        f = int(f0) + k * half
    states.append((int(f1) + 1, True))
    _vis_keys(tag["parts"], states)
    return tag
