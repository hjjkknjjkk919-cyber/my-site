"""render_core — общий фундамент Blender-конвейера «Ценник над головой» (AAA).
Blender 4.0 (apt), без GPU: EEVEE через программный OpenGL (EGL_PLATFORM=surfaceless).
Единицы = «студы» Roblox (персонаж ≈ 6.5 ед.), ось Z вверх, улица идёт вдоль X, камера обычно с +Y... см. frame_area().

Главный принцип скорости: строим ТОЛЬКО то, что попадает в кадр. Каждая функция окружения принимает
area=(xmin, xmax, ymin, ymax) и пропускает всё, что вне неё; план считает area из своей камеры (frame_area)."""
import math
import bpy
import numpy as np
from mathutils import Vector

FPS = 30
W, H = 1080, 1920
FOCAL = 38.0
SENSOR_H = 36.0  # sensor_fit VERTICAL → вертикальный угол 2·atan(18/38) ≈ 50.6°


# ───────────────────────────── сцена и рендер ─────────────────────────────
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.objects):
        for x in list(c):
            c.remove(x)


def setup_render(fast=False):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.engine = "BLENDER_EEVEE"
    ee = sc.eevee
    ee.taa_render_samples = 8 if fast else 16
    ee.use_gtao = True
    ee.gtao_distance = 1.2
    ee.use_bloom = True
    ee.bloom_intensity = 0.04
    ee.bloom_threshold = 1.2
    ee.use_soft_shadows = True
    ee.shadow_cube_size = "2048" if fast else "4096"
    ee.shadow_cascade_size = "2048" if fast else "4096"
    ee.use_ssr = True  # отражения в мраморе/стекле
    ee.use_ssr_refraction = True
    ee.use_volumetric_lights = True
    ee.volumetric_tile_size = "8" if fast else "4"
    sc.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try:
            sc.view_settings.look = look
            break
        except TypeError:
            pass
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 93
    sc.render.film_transparent = False
    return sc


def render_range(path_prefix, f0, f1):
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.filepath = path_prefix
    sc.render.use_overwrite = False  # докат после перезапуска контейнера: готовые кадры пропускаются
    bpy.ops.render.render(animation=True)


# ───────────────────────────── мир и свет ─────────────────────────────
def world_day(sun_elev=24, sun_rot=210, strength=1.0):
    w = bpy.data.worlds.new("Day")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_elevation = math.radians(sun_elev)
    sky.sun_rotation = math.radians(sun_rot)
    sky.altitude = 200
    sky.air_density = 1.2
    sky.dust_density = 1.5
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.35 * strength
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sun = add_sun(sun_elev, sun_rot, energy=4.2, color=(1.0, 0.86, 0.68), angle=2.5)
    return sun


def world_night(fog=0.012):
    w = bpy.data.worlds.new("Night")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.012, 0.02, 0.05, 1)
    bg.inputs["Strength"].default_value = 1.0
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = fog
    vol.inputs["Color"].default_value = (0.45, 0.55, 0.85, 1)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    moon = add_sun(35, 150, energy=1.6, color=hexrgb("#3B82F6"), angle=1.0)  # холодный лунный контровой
    return moon


def add_sun(elev, rot, energy=4.0, color=(1, 1, 1), angle=2.0):
    d = bpy.data.lights.new("Sun", "SUN")
    d.energy = energy
    d.color = color
    d.angle = math.radians(angle)
    d.use_shadow = True
    o = bpy.data.objects.new("Sun", d)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (math.radians(90 - elev), 0, math.radians(rot))
    return o


def add_point(loc, color="#F59E0B", energy=600, radius=0.3, name="Pt"):
    d = bpy.data.lights.new(name, "POINT")
    d.energy = energy
    d.color = hexrgb(color)
    d.shadow_soft_size = radius
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def add_area(loc, rot, size=4, color="#ffffff", energy=400, name="Area"):
    d = bpy.data.lights.new(name, "AREA")
    d.size = size
    d.energy = energy
    d.color = hexrgb(color)
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    return o


# ───────────────────────────── материалы ─────────────────────────────
def hexrgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)  # sRGB → linear


_MAT = {}


def _principled(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes["Principled BSDF"], m.node_tree


def mat_plastic(color, rough=0.28, sss=0.15, metal=0.0, emit=None, emit_str=0.0, key=None):
    """Винил/пластик Roblox: лёгкий SSS 0.15, roughness 0.28."""
    k = key or f"plastic:{color}:{rough}:{sss}:{metal}:{emit}:{emit_str}"
    if k in _MAT:
        return _MAT[k]
    m, p, _ = _principled(k)
    p.inputs["Base Color"].default_value = (*hexrgb(color), 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    for nm in ("Subsurface Weight", "Subsurface"):
        if nm in p.inputs:
            p.inputs[nm].default_value = sss
            break
    if "Subsurface Radius" in p.inputs:
        p.inputs["Subsurface Radius"].default_value = (0.2, 0.1, 0.06)
    if emit:
        for nm in ("Emission Color", "Emission"):
            if nm in p.inputs:
                p.inputs[nm].default_value = (*hexrgb(emit), 1)
                break
        p.inputs["Emission Strength"].default_value = emit_str
    _MAT[k] = m
    return m


def _studs_image(px=64):
    """Нормаль-карта одного шипа Roblox (тайл): круглый бугорок с мягким скатом."""
    if "studs_n" in bpy.data.images:
        return bpy.data.images["studs_n"]
    y, x = np.mgrid[0:px, 0:px] / px - 0.5
    r = np.sqrt(x * x + y * y)
    h = np.clip((0.33 - r) / 0.06, 0, 1)
    gy, gx = np.gradient(h)
    n = np.dstack([-gx * 6, -gy * 6, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    rgba = np.dstack([(n + 1) / 2, np.ones_like(h)]).astype(np.float32)
    img = bpy.data.images.new("studs_n", px, px, alpha=True, float_buffer=True)
    img.pixels.foreach_set(rgba[::-1].ravel())
    img.colorspace_settings.name = "Non-Color"
    img.pack()
    return img


def mat_studs(color, stud=1.0, rough=0.45, key=None):
    """Пол/тротуар с аккуратной сеткой шипов: 1 шип на 1 ед. (≈ размер стопы персонажа), а не «пупырышки-гиганты»."""
    k = key or f"studs:{color}:{stud}"
    if k in _MAT:
        return _MAT[k]
    m, p, nt = _principled(k)
    p.inputs["Base Color"].default_value = (*hexrgb(color), 1)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / stud, 1 / stud, 1)
    it = nt.nodes.new("ShaderNodeTexImage")
    it.image = _studs_image()
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], it.inputs["Vector"])
    nt.links.new(it.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    _MAT[k] = m
    return m


def mat_marble(base="#f2efe9", vein="#b9b2a6", rough=0.08, key=None):
    k = key or f"marble:{base}:{vein}"
    if k in _MAT:
        return _MAT[k]
    m, p, nt = _principled(k)
    p.inputs["Roughness"].default_value = rough
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.6
    nz.inputs["Detail"].default_value = 8
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 0.35
    wv.inputs["Distortion"].default_value = 9
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*hexrgb(vein), 1)
    ramp.color_ramp.elements[1].color = (*hexrgb(base), 1)
    ramp.color_ramp.elements[0].position = 0.42
    nt.links.new(nz.outputs["Fac"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    _MAT[k] = m
    return m


def mat_brick(c1="#a64b36", c2="#8e3e2c", mortar="#d8cfc2", scale=1.0, key=None):
    k = key or f"brick:{c1}:{c2}:{scale}"
    if k in _MAT:
        return _MAT[k]
    m, p, nt = _principled(k)
    p.inputs["Roughness"].default_value = 0.8
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (*hexrgb(c1), 1)
    br.inputs["Color2"].default_value = (*hexrgb(c2), 1)
    br.inputs["Mortar"].default_value = (*hexrgb(mortar), 1)
    br.inputs["Scale"].default_value = 1.6 / scale
    br.inputs["Mortar Size"].default_value = 0.015
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    _MAT[k] = m
    return m


def mat_glass(tint="#9fc6e8", rough=0.04, night_glow=0.0, key=None):
    """Стекло окон с бликами (SSR). night_glow > 0 — тёплый свет из окна."""
    k = key or f"glass:{tint}:{rough}:{night_glow}"
    if k in _MAT:
        return _MAT[k]
    m, p, _ = _principled(k)
    p.inputs["Base Color"].default_value = (*hexrgb(tint), 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = 0.6
    if night_glow > 0:
        for nm in ("Emission Color", "Emission"):
            if nm in p.inputs:
                p.inputs[nm].default_value = (*hexrgb("#F59E0B"), 1)
                break
        p.inputs["Emission Strength"].default_value = night_glow
    _MAT[k] = m
    return m


def mat_emission(color, strength=4.0, key=None):
    k = key or f"emit:{color}:{strength}"
    if k in _MAT:
        return _MAT[k]
    m = bpy.data.materials.new(k)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*hexrgb(color), 1)
    e.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs["Emission"], o.inputs["Surface"])
    _MAT[k] = m
    return m


# ───────────────────────────── геометрия ─────────────────────────────
def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def box(name, size, loc, mat=None, bevel=0.035, segs=3, rot=(0, 0, 0)):
    """Блок R6/реквизита с фаской (Bevel 0.035, 3 сегмента)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        md = o.modifiers.new("Bevel", "BEVEL")
        md.width = bevel
        md.segments = segs
        md.limit_method = "ANGLE"
    if mat:
        o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    o.data.use_auto_smooth = True
    return o


def cyl(name, r, h, loc, mat=None, verts=32, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    if mat:
        o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    o.data.use_auto_smooth = True
    return o


def plane(name, size, loc, mat=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        o.data.materials.append(mat)
    return o


GLB = "/home/user/my-site/public/models/"
_GLB_CACHE = {}


def glb(name, loc=(0, 0, 0), rot_z=0.0, scale=1.0):
    """Импорт модели из public/models (первый раз — импорт, далее — связанный дубликат, почти бесплатно)."""
    if name not in _GLB_CACHE:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=GLB + name + ".glb")
        objs = [o for o in bpy.data.objects if o not in before]
        root = bpy.data.objects.new(f"{name}_src", None)
        link(root)
        for o in objs:
            if o.parent is None:
                o.parent = root
        root.hide_render = True
        root.hide_viewport = True
        for o in objs:
            o.hide_render = True
        _GLB_CACHE[name] = (root, objs)
    root, objs = _GLB_CACHE[name]
    inst = bpy.data.objects.new(f"{name}_i", None)
    link(inst)
    inst.location = loc
    inst.rotation_euler = (0, 0, rot_z)
    inst.scale = (scale, scale, scale)
    for o in objs:
        d = o.copy()  # связанный дубликат: общий mesh
        d.hide_render = False
        link(d)
        if o.parent in objs:
            continue
        d.parent = inst
    return inst


# ───────────────────────────── кадр и камера ─────────────────────────────
def safe_dist(subject_h=7.6, frac=0.43):
    """Дистанция, при которой объект высотой subject_h занимает frac высоты кадра (38 мм, сенсор 36 по вертикали)."""
    vfov = 2 * math.atan((SENSOR_H / 2) / FOCAL)
    return subject_h / (frac * 2 * math.tan(vfov / 2))


def frame_area(cam_pos, look_at, depth=45.0, half_w=0.75, margin=6.0):
    """Ограничивающий прямоугольник клина видимости камеры (по XY) — строим окружение только внутри него."""
    cx, cy = cam_pos[0], cam_pos[1]
    dx, dy = look_at[0] - cx, look_at[1] - cy
    n = math.hypot(dx, dy) or 1
    dx, dy = dx / n, dy / n
    px, py = -dy, dx
    pts = [(cx, cy)]
    for t in (depth * 0.35, depth):
        w = t * half_w
        pts += [(cx + dx * t + px * w, cy + dy * t + py * w), (cx + dx * t - px * w, cy + dy * t - py * w)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs) - margin, max(xs) + margin, min(ys) - margin, max(ys) + margin)


def merge_areas(*areas):
    return (min(a[0] for a in areas), max(a[1] for a in areas), min(a[2] for a in areas), max(a[3] for a in areas))


def inside(area, x, y, pad=0.0):
    return area[0] - pad <= x <= area[1] + pad and area[2] - pad <= y <= area[3] + pad


def camera_rig(name, keys, focus_obj=None, fstop=2.8, noise=0.004, focal=FOCAL):
    """Кинокамера: keys = [(frame, (x,y,z) позиция, (x,y,z) точка взгляда), ...] — Безье с плавным разгоном/торможением,
    едва заметный шум «живого оператора» на цели, DOF f/2.8. Фокус — на focus_obj (можно перекидывать: rack_focus)."""
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(name)
    cd.lens = focal
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = SENSOR_H
    cd.clip_start, cd.clip_end = 0.1, 2000
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cam = link(bpy.data.objects.new(name, cd))
    tgt = link(bpy.data.objects.new(name + "_look", None))
    tr = cam.constraints.new("TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    for fr, pos, look in keys:
        cam.location = pos
        cam.keyframe_insert("location", frame=fr)
        tgt.location = look
        tgt.keyframe_insert("location", frame=fr)
    for ob in (cam, tgt):
        if ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.easing = "AUTO"
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    if noise > 0 and tgt.animation_data:
        for i, fc in enumerate(tgt.animation_data.action.fcurves):
            md = fc.modifiers.new("NOISE")
            md.scale = 40
            md.strength = noise * 60  # ≈0.004 рад покачивания на дистанции ~15 ед.
            md.phase = 7.3 * (i + 1)
    if focus_obj is not None:
        cd.dof.focus_object = focus_obj
    sc.camera = cam
    return cam, tgt


def rack_focus(cam, keys):
    """Перевод фокуса: keys = [(frame, distance), ...] (focus_object при этом снимается)."""
    cd = cam.data
    cd.dof.focus_object = None
    for fr, dist in keys:
        cd.dof.focus_distance = dist
        cd.dof.keyframe_insert("focus_distance", frame=fr)
