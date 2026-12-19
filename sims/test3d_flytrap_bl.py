"""Тестовый кадр s2d02 №1 в честном 3D (Blender/bpy, Cycles CPU) + подпись и счётчик поверх (PIL).
Запуск: python3 test3d_flytrap_bl.py <scale 0..1> <samples> <out.jpg>"""
import math, sys
import numpy as np
import bpy, bmesh
from mathutils import Vector, Euler

SC = float(sys.argv[1]) if len(sys.argv) > 1 else 0.33
SPP = int(sys.argv[2]) if len(sys.argv) > 2 else 16
OUT = sys.argv[3] if len(sys.argv) > 3 else "out/s2d02/test3d_flytrap_bl.jpg"
RNG = np.random.default_rng(7)
RS = 4.0                                                      # радиус сферы

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.render.engine = "CYCLES"; scn.cycles.device = "CPU"; scn.cycles.samples = SPP; scn.cycles.use_denoising = True
scn.render.resolution_x, scn.render.resolution_y = int(1920 * SC), int(1080 * SC)
scn.view_settings.view_transform = "Standard"
scn.cycles.max_bounces = 8; scn.cycles.transmission_bounces = 8
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0


def mat(name, base, rough=0.35, sss=0.0, coat=0.0, emit=None, es=0.0, trans=0.0, ior=1.45, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*base, 1); p.inputs["Roughness"].default_value = rough
    p.inputs["Subsurface Weight"].default_value = sss; p.inputs["Coat Weight"].default_value = coat
    p.inputs["Transmission Weight"].default_value = trans; p.inputs["IOR"].default_value = ior
    if emit: p.inputs["Emission Color"].default_value = (*emit, 1); p.inputs["Emission Strength"].default_value = es
    return m


def srgb(c): return tuple((v / 255) ** 2.2 for v in c)


def obj_add(o, m=None):
    if m: o.data.materials.append(m)
    return o


# камера: сфера по центру кадра, радиус ≈ 430 px из 1080
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam); scn.camera = cam
CAM_EL = math.radians(0.7); CAM_D = 25.5; AIM = Vector((0, 0, 0))                 # камера спереди, как в первом тесте
def cam_at(dist):
    cam.location = AIM + Vector((0, -math.cos(CAM_EL), math.sin(CAM_EL))) * dist
    cam.rotation_euler = (AIM - cam.location).to_track_quat("-Z", "Y").to_euler()
cam_at(CAM_D); cam.data.lens = 50

# стеклянная сфера + неоновый френель-обод (градиент фиолет → циан снизу вверх)
bpy.ops.mesh.primitive_uv_sphere_add(radius=RS, segments=96, ring_count=48); g = bpy.context.object; bpy.ops.object.shade_smooth()
obj_add(g, mat("glass", (1, 1, 1), rough=0.0, trans=1.0, ior=1.02))
bpy.ops.mesh.primitive_uv_sphere_add(radius=RS * 1.012, segments=96, ring_count=48); rim = bpy.context.object; bpy.ops.object.shade_smooth()
m = bpy.data.materials.new("rim"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
for n in list(N): N.remove(n)
out = N.new("ShaderNodeOutputMaterial"); mix = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); em = N.new("ShaderNodeEmission")
lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.5; rp = N.new("ShaderNodeValToRGB")
rp.color_ramp.elements[0].position = 0.8; rp.color_ramp.elements[1].position = 0.97
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); mr = N.new("ShaderNodeMapRange"); cr = N.new("ShaderNodeValToRGB")
mr.inputs[1].default_value = -RS; mr.inputs[2].default_value = RS
cr.color_ramp.elements[0].color = (*srgb((191, 110, 255)), 1); cr.color_ramp.elements[1].color = (*srgb((60, 210, 255)), 1)
L.new(tc.outputs["Object"], sep.inputs[0]); L.new(sep.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], cr.inputs[0])
L.new(cr.outputs[0], em.inputs[0]); em.inputs[1].default_value = 7.0
L.new(lw.outputs["Facing"], rp.inputs[0]); L.new(rp.outputs[0], mix.inputs[0])
L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs[0])
m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
rim.data.materials.append(m)

# пол-отражение
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -RS - 0.02)); fl = bpy.context.object
obj_add(fl, mat("floor", srgb((8, 8, 14)), rough=0.18))

# свет: мягкий ключ сверху-слева + неоновые контровые
def light(kind, loc, energy, col, size=1.0):
    ld = bpy.data.lights.new(kind + str(loc), kind); ld.energy = energy; ld.color = col
    if kind == "AREA": ld.size = size
    lo = bpy.data.objects.new(ld.name, ld); scn.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return lo
light("AREA", (-7, -9, 9), 2600, (1, 0.96, 0.95), 6)
light("AREA", (-9, 4, 1), 1400, (0.75, 0.45, 1.0), 4)
light("AREA", (9, 4, 2), 1400, (0.3, 0.85, 1.0), 4)
light("POINT", (0, 0, -1.0), 260, (1.0, 0.55, 0.8))

PAL = [(255, 120, 200), (191, 110, 255), (90, 200, 250), (120, 240, 200), (255, 200, 120), (255, 150, 150), (160, 150, 255)]
BM = [mat(f"mochi{i}", srgb(c), rough=0.32, sss=0.25, coat=0.6) for i, c in enumerate(PAL)]
for m_ in BM: m_.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value = (0.4, 0.25, 0.25)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16); proto = bpy.context.object; bpy.ops.object.shade_smooth()
proto.hide_render = True; proto.hide_viewport = True


def ball(loc, r, ci, squash=0.92):
    o = proto.copy(); o.data = proto.data.copy(); o.data.materials.clear(); o.data.materials.append(BM[ci])
    o.hide_render = False; o.location = loc; o.scale = (r, r, r * squash); scn.collection.objects.link(o); return o


# ловушка: створка = половина приплюснутого эллипсоида, толщина Solidify, снаружи зелёная, внутри розовая
GREEN = mat("trap_out", srgb((60, 190, 90)), rough=0.4, sss=0.15, coat=0.4)
PINK = mat("trap_in", srgb((255, 80, 130)), rough=0.3, sss=0.4, coat=0.5, emit=srgb((255, 60, 120)), es=0.6)
LASH = mat("lash", srgb((170, 255, 160)), rough=0.3, emit=srgb((150, 255, 140)), es=2.5)
PX, PZ = -0.6, 0.35; LW, LD, LH = 1.95, 1.05, 0.62          # центр ловушки; средняя жилка вдоль оси X
OPEN, SHUT = 38.0, 90.0                                             # угол створки от плоского положения: открыта / сомкнута
TRAP = bpy.data.objects.new("trap", None); scn.collection.objects.link(TRAP)
TRAP.location = (PX, 0, PZ); TRAP.rotation_euler = (math.radians(52), math.radians(-10), math.radians(-8))


def jaw(side):
    """Створка-ракушка: четверть эллипсоида (z<=0, y по одну сторону шва). Вращается вокруг шва (ось X), как страница книжки.
    Снаружи выпуклая зелёная оболочка, внутри (Solidify-слой) розовая. Зубы по краю со сдвигом на полшага — смыкаются в замок."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * LW, v.co.y * LD, v.co.z * LH))
    g = lambda: bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=g(), plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_outer=True)            # оставляем низ (чаша)
    bmesh.ops.bisect_plane(bm, geom=g(), plane_co=(0, 0, 0), plane_no=(0, side, 0), clear_inner=True)         # и одну сторону шва
    me = bpy.data.meshes.new("jaw"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("jaw", me); scn.collection.objects.link(o); o.parent = TRAP
    for p in me.polygons: p.use_smooth = True
    me.materials.append(GREEN); me.materials.append(PINK)
    sd = o.modifiers.new("s", "SOLIDIFY"); sd.thickness = 0.1; sd.material_offset = 1; sd.offset = -1
    n_t = 22; ph = 0.5 if side > 0 else 0.0
    for i in range(n_t):                                              # зубы по дуге края (плоскость z=0), наружу по радиусу
        t = math.pi * (i + 0.5 + ph * 0.5) / (n_t + 0.5); x, y = LW * math.cos(t), side * LD * math.sin(t)
        if abs(x) > LW * 0.93: continue
        nrm = Vector((math.cos(t) / LW, side * math.sin(t) / LD, 0)).normalized()
        bpy.ops.mesh.primitive_cone_add(radius1=0.045, radius2=0.012, depth=0.46, vertices=10)
        c = bpy.context.object; c.data.materials.append(LASH); bpy.ops.object.shade_smooth()
        c.location = Vector((x, y, 0)) + nrm * 0.2; c.rotation_euler = nrm.to_track_quat("Z", "Y").to_euler(); c.parent = o
    for k in range(3):                                                # волоски-триггеры внутри — прячутся при закрытии
        bpy.ops.mesh.primitive_cone_add(radius1=0.025, radius2=0.006, depth=0.26, vertices=8)
        c = bpy.context.object; c.data.materials.append(LASH); c.parent = o
        c.location = ((k - 1) * 0.6, side * 0.45, -LH * 0.62); c.rotation_euler = (0, 0, 0)
    o.rotation_euler = (side * math.radians(OPEN), 0, 0)
    return o


def set_jaws(phi, frame=None):
    for o, sd in ((J1, 1), (J2, -1)):
        o.rotation_euler = (sd * math.radians(phi), 0, 0)
        if frame is not None: o.keyframe_insert("rotation_euler", frame=frame)


J1 = jaw(1); J2 = jaw(-1); BALLS = []
# стебель и листья
cu = bpy.data.curves.new("stem", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.17; cu.bevel_resolution = 6
sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
for bp, co in zip(sp.bezier_points, [(-0.4, 0.3, -RS + 0.15), (-0.9, 0.2, -2.0), (PX - 0.2, 0.15, PZ - 0.75)]):
    bp.co = co; bp.handle_left_type = bp.handle_right_type = "AUTO"
so = bpy.data.objects.new("stem", cu); scn.collection.objects.link(so); cu.materials.append(GREEN)
for s in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(-0.4 + s * 0.9, 0.4, -RS + 0.35)); lf = bpy.context.object; bpy.ops.object.shade_smooth()
    lf.scale = (1.1, 0.45, 0.14); lf.rotation_euler = (0, s * 0.35, 0); lf.data.materials.append(GREEN)

# шарик в пасти (внутри ловушки) + 3 новых вылетают + вспышка искр только в момент укуса
VIC = ball((0, 0, 0), 0.38, 0, squash=0.9); VIC.parent = TRAP; VIC.location = (0.3, 0, 0.32)
NEW = [ball((PX + 1.2 + dx, -0.9, PZ + 0.9 + dz), 0.24, k + 1) for k, (dx, dz) in enumerate(((0.6, 0.9), (1.5, 0.2), (0.0, 1.5)))]
SPK = mat("spark", (1, 1, 1), emit=(1.0, 0.85, 0.6), es=25); SPARKS = []
for _ in range(26):
    a_ = RNG.uniform(-0.3, math.pi + 0.3); Ln = RNG.uniform(0.35, 1.0); base = Vector((PX + 0.3, -0.8, PZ + 0.6))
    d = Vector((math.cos(a_), -0.25, math.sin(a_))).normalized()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=Ln * 0.5, vertices=6); c = bpy.context.object
    c.location = base + d * Ln; c.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); c.data.materials.append(SPK); SPARKS.append(c)

# шарики: куча снизу + летящие, не закрывают пасть
n = 0
while n < 330:
    p = RNG.uniform(-1, 1, 3) * (RS - 0.35)
    if np.linalg.norm(p) > RS - 0.35: continue
    if RNG.random() > (0.2 + 0.8 * (1 - (p[2] + RS) / (2 * RS))) ** 2: continue
    if -2.9 < p[0] < 1.8 and -1.0 < p[2] < 2.4 and p[1] < 1.5: continue
    BALLS.append(ball(tuple(p), RNG.uniform(0.15, 0.2), int(RNG.integers(len(PAL))))); n += 1


if len(sys.argv) > 4 and sys.argv[4] == "anim":                    # черновой 3-секундный тест: замер скорости
    import time, subprocess, os
    NF = int(sys.argv[5]) if len(sys.argv) > 5 else 90; scn.render.fps = 30; scn.frame_start, scn.frame_end = 1, NF
    CY_ = 75; ncy = max(1, NF // CY_); NEWS = []                     # цикл укуса каждые 2.5 с
    for k in range(ncy):
        o0 = k * CY_
        for f, ph in ((o0 + 1, OPEN), (o0 + 26, OPEN), (o0 + 33, SHUT), (o0 + 48, SHUT), (o0 + 60, OPEN)): set_jaws(ph, f)
        for f, sc in ((o0 + 1, 0.001), (o0 + 2, 0.6), (o0 + 10, 1.0), (o0 + 31, 1.0), (o0 + 33, 0.55), (o0 + 34, 0.001)):
            VIC.scale = (0.38 * sc, 0.38 * sc, 0.35 * sc); VIC.keyframe_insert("scale", frame=f)
        for c in SPARKS:
            for f, h in ((o0 + 1, True), (o0 + 33, False), (o0 + 39, True)): c.hide_render = h; c.keyframe_insert("hide_render", frame=f)
        for j in range(3):                                            # 3 новых шарика из пасти
            src = NEW[j] if k == 0 else ball((0, 0, 0), 0.24, int(RNG.integers(len(PAL))))
            ang = RNG.uniform(0.2, math.pi - 0.2); tgt = Vector((PX + 0.3 + 2.6 * math.cos(ang), -0.8 + RNG.uniform(-1, 1), PZ + 0.6 + 2.2 * math.sin(ang) * 0.8))
            if tgt.length > RS - 0.4: tgt = tgt.normalized() * (RS - 0.4)
            fall = Vector((tgt.x, tgt.y, -RS + 0.5 + RNG.uniform(0, 0.6)))
            if fall.length > RS - 0.3: fall = fall.normalized() * (RS - 0.3)
            src.scale = (0.001,) * 3; src.keyframe_insert("scale", frame=1); src.keyframe_insert("scale", frame=o0 + 59)
            src.location = Vector((PX + 0.3, -0.6, PZ + 0.5)); src.keyframe_insert("location", frame=o0 + 60)
            src.scale = (0.24, 0.24, 0.22); src.keyframe_insert("scale", frame=o0 + 60)
            src.location = tgt; src.keyframe_insert("location", frame=o0 + 72)
            src.location = fall; src.keyframe_insert("location", frame=min(NF, o0 + 72 + 40))
    for o in BALLS:                                                   # лёгкий дрейф + падение
        v = Vector(RNG.normal(0, 0.25, 3)); z0 = o.location.copy(); o.keyframe_insert("location", frame=1)
        o.location = z0 + v * 3 + Vector((0, 0, -0.6)); o.location.z = max(o.location.z, -RS + 0.35)
        if o.location.length > RS - 0.3: o.location = o.location.normalized() * (RS - 0.3)
        o.keyframe_insert("location", frame=NF)
    cam.keyframe_insert("location", frame=1); cam_at(CAM_D - 1.7); cam.keyframe_insert("location", frame=NF)
    d = "/tmp/claude-0/s/436718148641/scratchpad/anim/"; os.makedirs(d, exist_ok=True)
    scn.render.filepath = d + "f"; scn.render.image_settings.file_format = "PNG"
    if len(sys.argv) > 6:                                              # контакт-лист: только выбранные кадры
        from PIL import Image
        fr = [int(x) for x in sys.argv[6].split(",")]; ims = []
        for f in fr:
            scn.frame_set(f); scn.render.filepath = d + f"s{f:04d}.png"; bpy.ops.render.render(write_still=True); ims.append(Image.open(scn.render.filepath).convert("RGB"))
        w_, h_ = ims[0].size; sh = Image.new("RGB", (w_ * 2, h_ * 2))
        for i, im_ in enumerate(ims): sh.paste(im_, ((i % 2) * w_, (i // 2) * h_))
        sh.thumbnail((1200, 1200)); sh.save(OUT, quality=75); print(OUT); sys.exit(0)
    t0 = time.time(); bpy.ops.render.render(animation=True); dt = time.time() - t0
    print(f"TIME {dt:.1f}s for {NF} frames = {dt / NF:.2f} s/frame at {scn.render.resolution_x}x{scn.render.resolution_y}, {SPP} spp")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", d + "f%04d.png", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", OUT], check=True)
    print(OUT); sys.exit(0)

scn.render.filepath = "/tmp/claude-0/s/436718148641/scratchpad/bl_raw.png"
bpy.ops.render.render(write_still=True)

# 2D-слой: подпись, счётчик, шкала перегрузки — как в движке
from PIL import Image, ImageDraw, ImageFont
import s2d as S
im = Image.open(scn.render.filepath).convert("RGBA").resize((1920, 1080), Image.LANCZOS)
q = [["Every ball the ", ("FLYTRAP", "g"), " eats becomes 3"], ["Can it ", ("BURST", "y"), " the sphere?"]]
bg, tx = S.make_layers(q); im.alpha_composite(tx); d = ImageDraw.Draw(im); S.draw_hud(d, 431, "Balls", tx.hud_xy, 50)
bx, by = tx.hud_xy[0] - 150, tx.hud_xy[1] + 78; f = ImageFont.truetype(S.F_BOLD, 22); d.text((bx, by - 30), "OVERLOAD", font=f, fill=(200, 200, 210))
kx = np.linspace(0, 1, 300); cols = np.array([[52, 199, 89], [255, 204, 0], [255, 59, 48]]); seg = np.clip(kx * 2, 0, 2)
i0 = np.minimum(seg.astype(int), 1); fr = (seg - i0)[:, None]; rgb = cols[i0] * (1 - fr) + cols[i0 + 1] * fr
bar = np.zeros((22, 300, 4), np.uint8); bar[..., :3] = rgb[None].astype(np.uint8); bar[..., 3] = 255; bar[:, 192:, 3] = 40
im.alpha_composite(Image.fromarray(bar, "RGBA"), (bx, by)); d.rounded_rectangle((bx - 2, by - 2, bx + 302, by + 24), 6, outline=(255, 255, 255, 180), width=2)
im = im.convert("RGB"); im.save(OUT, quality=92); im.thumbnail((1200, 1200)); im.save(OUT.replace(".jpg", "_1200.jpg"), quality=75); print(OUT)
