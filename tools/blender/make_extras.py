"""
Extra props and accessories for the RobloxPrice street scenes -> public/models/*.glb
(dog, bike, glasses, bucket_hat, headphones, granny_bun, cane, stroller, house, house2, fence, mailbox, bush)

Run headless:
  cd /home/user/my-site && blender -b --factory-startup --python tools/blender/make_extras.py

Units: 1 Blender unit = 1 Roblox stud. Blender Z-up (glTF export converts to Y-up).
Front = Blender -Y (becomes three.js +Z). Head accessories are built around the head centre (0,0,0).
Materials named "tint" are recolourable via <Model tint=...>; materials named "glass" get emissive at night.
Existing files are never overwritten: export() skips a name that is already on disk.
Deterministic: no randomness is used.
"""
import bpy
import bmesh
import math
import os
import traceback
from mathutils import Matrix, Vector, Euler

try:
    _HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _HERE = os.path.join(os.getcwd(), "tools", "blender")
ROOT = os.path.abspath(os.path.join(_HERE, "..", ".."))
OUT_DIR = os.path.join(ROOT, "public", "models")

PARTS = []
_MAT = {}


# ---------------------------------------------------------------- materials
def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _hex_lin(hexc):
    h = hexc.lstrip("#")
    return [_lin(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4)]


def MAT(hexc, metal=0.0, rough=0.5):
    key = (hexc, metal, rough)
    if key in _MAT:
        return _MAT[key]
    mat = bpy.data.materials.new("M_%s_%d" % (hexc.strip("#"), len(_MAT)))
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = tuple(_hex_lin(hexc)) + (1.0,)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    _MAT[key] = mat
    return mat


def MATN(name, hexc, rough=0.7):
    """Named material (name is used by the JS side: 'tint' = recolourable walls, 'glass' = night glow)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = tuple(_hex_lin(hexc)) + (1.0,)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.0
    return mat


# ---------------------------------------------------------------- bmesh primitives
def _bm(bm):
    return bm if bm is not None else bmesh.new()


def TRS(loc=(0, 0, 0), rot=(0, 0, 0), scl=(1, 1, 1)):
    return (Matrix.Translation(Vector(loc))
            @ Euler(rot, "XYZ").to_matrix().to_4x4()
            @ Matrix.Diagonal((scl[0], scl[1], scl[2], 1.0)))


def box(size, loc=(0, 0, 0), rot=(0, 0, 0), bm=None):
    bm = _bm(bm)
    bmesh.ops.create_cube(bm, size=1.0, matrix=TRS(loc, rot, size))
    return bm


def sph(radii, loc=(0, 0, 0), rot=(0, 0, 0), seg=16, rings=8, bm=None):
    bm = _bm(bm)
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0,
                              matrix=TRS(loc, rot, radii))
    return bm


def cyl(p0, p1, r0, r1=None, seg=16, caps=True, bm=None):
    bm = _bm(bm)
    p0 = Vector(p0)
    p1 = Vector(p1)
    d = p1 - p0
    M = Matrix.Translation((p0 + p1) / 2) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg,
                          radius1=r0, radius2=(r0 if r1 is None else r1),
                          depth=d.length, matrix=M)
    return bm


def tube(pts, radii, seg=10, bm=None, joints=True):
    """Sweep of tapered cylinders along a polyline, with optional round joints."""
    bm = _bm(bm)
    for i in range(len(pts) - 1):
        cyl(pts[i], pts[i + 1], radii[i], radii[i + 1], seg=seg, bm=bm)
    if joints:
        for p, r in zip(pts, radii):
            sph((r, r, r), p, seg=seg, rings=max(4, seg // 2), bm=bm)
    return bm


def ring(c, r, u, v, tr, n=20, joints=False, bm=None):
    """Closed torus-like ring of radius r in the plane spanned by unit vectors u, v around centre c."""
    bm = _bm(bm)
    U, V, C = Vector(u), Vector(v), Vector(c)
    pts = [C + (U * math.cos(2 * math.pi * i / n) + V * math.sin(2 * math.pi * i / n)) * r for i in range(n)]
    for i in range(n):
        cyl(pts[i], pts[(i + 1) % n], tr, seg=8, bm=bm)
        if joints:
            sph((tr, tr, tr), pts[i], seg=8, rings=4, bm=bm)
    return bm


def hull(pts, bm=None):
    bm = _bm(bm)
    vs = [bm.verts.new(Vector(p)) for p in pts]
    bm.verts.ensure_lookup_table()
    bmesh.ops.convex_hull(bm, input=vs, use_existing_faces=False)
    return bm


def cut(bm, pred):
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if pred(v.co)], context="VERTS")
    return bm


# ---------------------------------------------------------------- objects / modifiers
def P(bm, mat, name, mods=()):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    for kind, kw in mods:
        m = ob.modifiers.new(kind.lower(), kind)
        for k, v in kw.items():
            setattr(m, k, v)
    PARTS.append(ob)
    return ob


BEV = lambda w=0.05, s=2: ("BEVEL", {"width": w, "segments": s})
SUB = ("SUBSURF", {"levels": 1, "render_levels": 1})


def apply_mods(ob):
    if not ob.modifiers:
        return
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    old = ob.data
    mats = [m for m in old.materials]
    me = bpy.data.meshes.new_from_object(ev)
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    ob.data = me
    ob.modifiers.clear()
    bpy.data.meshes.remove(old)


def finish(name):
    """Apply modifiers and join every part into one object (one material per part-group)."""
    for ob in PARTS:
        apply_mods(ob)
    verts, faces, fidx, mats = [], [], [], []
    for ob in PARTS:
        me = ob.data
        m = me.materials[0] if len(me.materials) else None
        if m not in mats:
            mats.append(m)
        mi = mats.index(m)
        base = len(verts)
        verts.extend([tuple(ob.matrix_world @ v.co) for v in me.vertices])
        for p in me.polygons:
            if len(p.vertices) < 3:
                continue
            faces.append([base + i for i in p.vertices])
            fidx.append(mi)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", fidx)
    for p in me.polygons:
        p.use_smooth = True
    me.update()
    for ob in PARTS:
        old = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(old)
    PARTS.clear()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)
    _MAT.clear()
    PARTS.clear()


def export(fname):
    path = os.path.join(OUT_DIR, fname)
    if os.path.exists(path):
        print("SKIP %s already exists, not overwritten" % fname)
        return
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB",
                              use_selection=False, export_apply=True, export_yup=True)


# ================================================================ CHARACTER EXTRAS
def build_dog():
    FUR = MAT("#d9a55a", 0, 0.7)
    EAR = MAT("#a86f30", 0, 0.7)
    BLK = MAT("#111111", 0, 0.4)
    RED = MAT("#d62828", 0, 0.5)
    P(sph((0.5, 0.26, 0.26), (0, 0, 0.68), seg=24, rings=12), FUR, "dog_body", [SUB])
    P(sph((0.26, 0.25, 0.27), (0.36, 0, 0.7), seg=20, rings=10), FUR, "dog_chest", [SUB])
    P(sph((0.25, 0.2, 0.22), (0.66, 0, 1.0), seg=20, rings=10), FUR, "dog_head", [SUB])
    P(sph((0.18, 0.12, 0.11), (0.9, 0, 0.93), seg=16, rings=8), FUR, "dog_snout", [SUB])
    P(sph((0.05, 0.05, 0.045), (1.1, 0, 0.99), seg=10, rings=6), BLK, "dog_nose")
    P(tube([(-0.5, 0, 0.8), (-0.66, 0, 0.96), (-0.72, 0, 1.14)], [0.065, 0.05, 0.04], seg=8), FUR, "dog_tail")
    P(ring((0.45, 0, 0.82), 0.22, (0, 1, 0), (0, 0, 1), 0.035, n=16), RED, "dog_collar")
    for s in (-1, 1):
        P(sph((0.035, 0.035, 0.035), (0.84, s * 0.1, 1.06), seg=8, rings=6), BLK, "dog_eye")
        P(sph((0.09, 0.04, 0.17), (0.56, s * 0.19, 0.85), seg=10, rings=6), EAR, "dog_ear", [SUB])
        for x in (0.36, -0.36):
            P(cyl((x, s * 0.16, 0.62), (x, s * 0.16, 0.07), 0.075, 0.065, seg=10), FUR, "dog_leg")
            P(sph((0.1, 0.09, 0.06), (x + 0.03, s * 0.16, 0.05), seg=10, rings=6), FUR, "dog_paw")


def build_bike():
    RED = MAT("#d62828", 0, 0.4)
    TIRE = MAT("#1a1a1a", 0, 0.8)
    RIM = MAT("#cfd3d8", 0.0, 0.3)
    BLK = MAT("#222222", 0, 0.5)
    WZ = 0.5  # wheel centre height
    for wx in (-1.1, 1.1):
        P(ring((wx, 0, WZ), 0.4, (1, 0, 0), (0, 0, 1), 0.07, n=20, joints=True), TIRE, "bike_tire")
        P(ring((wx, 0, WZ), 0.36, (1, 0, 0), (0, 0, 1), 0.02, n=20), RIM, "bike_rim")
        sp = None
        for i in range(12):
            a = 2 * math.pi * i / 12
            sp = cyl((wx, 0, WZ), (wx + 0.36 * math.cos(a), 0, WZ + 0.36 * math.sin(a)), 0.012, seg=4, bm=sp)
        P(sp, RIM, "bike_spokes")
        P(cyl((wx, -0.06, WZ), (wx, 0.06, WZ), 0.06, seg=10), BLK, "bike_hub")
    rear, front = (-1.1, 0, WZ), (1.1, 0, WZ)
    BB = (-0.15, 0, WZ)
    seat, head = (-0.55, 0, 1.85), (0.8, 0, 1.4)
    fr = None
    fr = tube([rear, BB], [0.04, 0.045], seg=8, bm=fr)           # chainstay
    fr = tube([BB, seat], [0.045, 0.045], seg=8, bm=fr)          # seat tube
    fr = tube([seat, head], [0.04, 0.04], seg=8, bm=fr)          # top tube
    fr = tube([BB, head], [0.045, 0.045], seg=8, bm=fr)          # down tube
    fr = tube([rear, seat], [0.03, 0.03], seg=8, bm=fr)          # seat stay
    fr = tube([(0.8, 0, 1.2), (0.8, 0, 1.5)], [0.05, 0.05], seg=8, bm=fr)  # head tube
    fr = tube([(0.8, 0, 1.2), front], [0.035, 0.035], seg=8, bm=fr)        # fork
    P(fr, RED, "bike_frame")
    P(cyl((-0.15, -0.1, WZ), (-0.15, 0.1, WZ), 0.09, seg=10), BLK, "bike_crank")
    P(tube([(0.8, 0, 1.5), (0.86, 0, 1.92)], [0.03, 0.03], seg=8), BLK, "bike_stem")
    P(tube([(0.82, -0.28, 1.95), (0.86, 0, 1.97), (0.82, 0.28, 1.95)], [0.03, 0.035, 0.03], seg=8), BLK, "bike_bars")
    P(sph((0.22, 0.07, 0.05), (-0.6, 0, 1.93), seg=10, rings=6), BLK, "bike_saddle")


def build_glasses():
    FR = MAT("#111111", 0, 0.4)
    LENS = MAT("#1d2633", 0, 0.15)
    for s in (-1, 1):
        cx = s * 0.3
        P(ring((cx, -0.62, 0.05), 0.2, (1, 0, 0), (0, 0, 1), 0.025, n=20, joints=False), FR, "glasses_rim")
        P(cyl((cx, -0.66, 0.05), (cx, -0.6, 0.05), 0.19, seg=20), LENS, "glasses_lens")
        P(tube([(s * 0.52, -0.62, 0.05), (s * 0.7, -0.2, 0.02), (s * 0.72, 0.5, 0.0)], [0.02, 0.02, 0.02], seg=6, joints=False),
          FR, "glasses_temple")
    P(tube([(-0.1, -0.62, 0.1), (0.1, -0.62, 0.1)], [0.02, 0.02], seg=6, joints=False), FR, "glasses_bridge")


def build_bucket_hat():
    HAT = MAT("#e9c46a", 0, 0.8)
    BAND = MAT("#b8862b", 0, 0.8)
    P(cyl((0, 0, 0.3), (0, 0, 0.78), 0.66, 0.6, seg=32), HAT, "hat_crown")
    P(cyl((0, 0, 0.28), (0, 0, 0.34), 0.98, 0.92, seg=32), HAT, "hat_brim")
    P(cyl((0, 0, 0.42), (0, 0, 0.5), 0.67, 0.67, seg=32), BAND, "hat_band")


def build_headphones():
    BAND = MAT("#222222", 0, 0.5)
    CUP = MAT("#e63946", 0, 0.5)
    arc = [(0.68 * math.cos(math.pi * i / 12), 0, 0.05 + 0.72 * math.sin(math.pi * i / 12)) for i in range(13)]
    P(tube(arc, [0.045] * 13, seg=8), BAND, "hp_band")
    for s in (-1, 1):
        P(cyl((s * 0.6, 0, 0), (s * 0.8, 0, 0), 0.27, seg=24), CUP, "hp_cup")
        P(cyl((s * 0.8, 0, 0), (s * 0.83, 0, 0), 0.2, seg=20), BAND, "hp_pad")


def build_granny_bun():
    HAIR = MAT("#cfcfcf", 0, 0.8)
    cap = cut(sph((0.67, 0.66, 0.52), (0, 0.04, 0.1), seg=32, rings=16), lambda co: co.z < 0.1)
    P(cap, HAIR, "granny_cap", [SUB])
    P(sph((0.26, 0.26, 0.26), (0, 0.5, 0.5), seg=16, rings=8), HAIR, "granny_bun")


def build_cane():
    WOOD = MAT("#8a5a2b", 0, 0.6)
    RUB = MAT("#222222", 0, 0.9)
    P(cyl((0, 0, 0.06), (0, 0, 2.2), 0.04, seg=10), WOOD, "cane_shaft")
    P(cyl((0, 0, 0), (0, 0, 0.06), 0.05, seg=10), RUB, "cane_tip")
    pts, rad = [], []
    for i in range(11):  # J-hook: from the shaft top, over the top, down the far side
        phi = math.pi - (math.pi * 1.5) * i / 10
        pts.append((0.18 + 0.18 * math.cos(phi), 0, 2.2 + 0.18 * math.sin(phi)))
        rad.append(0.035)
    P(tube(pts, rad, seg=10), WOOD, "cane_handle")


# ================================================================ PROPS
def build_stroller():
    FR = MAT("#3a3a3a", 0.0, 0.5)
    FAB = MAT("#a8d8ea", 0, 0.9)
    WH = MAT("#1f1f1f", 0, 0.8)
    fr = None
    for s in (-1, 1):
        fr = tube([(-1.0, s * 0.55, 0.25), (1.0, s * 0.55, 0.25)], [0.04, 0.04], seg=6, bm=fr, joints=False)
        fr = tube([(1.0, s * 0.55, 0.25), (1.2, s * 0.6, 1.2)], [0.04, 0.04], seg=6, bm=fr, joints=False)
        fr = tube([(-0.9, s * 0.55, 0.25), (-0.9, s * 0.55, 1.6)], [0.03, 0.03], seg=6, bm=fr, joints=False)
        fr = tube([(0.6, s * 0.55, 0.25), (0.6, s * 0.55, 1.5)], [0.03, 0.03], seg=6, bm=fr, joints=False)
    fr = tube([(1.2, -0.6, 1.2), (1.2, 0.6, 1.2)], [0.04, 0.04], seg=6, bm=fr, joints=False)
    P(fr, FR, "stroller_frame")
    P(box((1.3, 1.0, 0.5), (0, 0, 0.8)), FAB, "stroller_seat")
    P(cut(sph((1.0, 0.7, 0.5), (-0.2, 0, 1.9), seg=20, rings=10), lambda co: co.z < 1.65), FAB, "stroller_hood")
    for x in (-0.85, 0.85):
        for s in (-1, 1):
            P(cyl((x, s * 0.62 - 0.05, 0.22), (x, s * 0.62 + 0.05, 0.22), 0.2, seg=16), WH, "stroller_wheel")


def _window(c, axis, w, h, out, WHITE, GLASS):
    """Window = white frame + glass pane on a wall; c is the wall-face centre, out = +1/-1 outward."""
    fs = [w + 0.25, 0.14, h + 0.25]
    gs = [w, 0.08, h]
    if axis == 0:
        fs = [0.14, w + 0.25, h + 0.25]
        gs = [0.08, w, h]
    fc, gc = list(c), list(c)
    fc[axis] += out * 0.02
    gc[axis] += out * 0.07
    P(box(fs, tuple(fc)), WHITE, "win_frame")
    P(box(gs, tuple(gc)), GLASS, "win_glass")


def build_house():
    TINT = MATN("tint", "#f1e3c6", 0.8)
    WHITE = MAT("#ffffff", 0, 0.6)
    GLASS = MATN("glass", "#9fd8ff", 0.2)
    ROOF = MAT("#5b6670", 0, 0.7)
    DOOR = MAT("#2a9d8f", 0, 0.6)
    PORCH = MAT("#d8d2c4", 0, 0.8)
    BRICK = MAT("#a0522d", 0, 0.9)
    P(box((12, 10, 5.5), (0, 0, 2.75)), TINT, "house_walls")
    P(hull([(-6.6, 0, 9), (6.6, 0, 9), (-6.6, -5.6, 5.5), (6.6, -5.6, 5.5), (-6.6, 5.6, 5.5), (6.6, 5.6, 5.5)]), ROOF, "house_roof")
    P(box((0.9, 0.9, 4.0), (3.5, 2.5, 8.5)), BRICK, "house_chimney")
    P(box((1.0, 0.12, 2.6), (0, -5.06, 1.3)), DOOR, "house_door")
    for x in (-3.8, 3.8):
        _window((x, -5.0, 3.2), 1, 2.0, 2.0, -1, WHITE, GLASS)
    for s in (-1, 1):
        _window((s * 6.0, 0, 3.2), 0, 2.0, 2.0, s, WHITE, GLASS)
    # porch: floor, roof and two posts on the front (-Y) side
    P(box((4.0, 2.2, 0.3), (0, -6.1, 0.15)), PORCH, "house_porch")
    P(box((4.4, 2.6, 0.25), (0, -6.1, 3.1)), ROOF, "house_porch_roof")
    for x in (-1.7, 1.7):
        P(cyl((x, -7.0, 0.3), (x, -7.0, 3.0), 0.12, seg=10), WHITE, "house_post")


def build_house2():
    TINT = MATN("tint", "#f1e3c6", 0.8)
    WHITE = MAT("#ffffff", 0, 0.6)
    GLASS = MATN("glass", "#9fd8ff", 0.2)
    ROOF = MAT("#7a3b2e", 0, 0.7)
    GARAGE = MAT("#efe9dc", 0, 0.6)
    DOOR = MAT("#2a9d8f", 0, 0.6)
    BRICK = MAT("#a0522d", 0, 0.9)
    P(box((10, 9, 8), (0, 0, 4)), TINT, "house2_walls")
    P(hull([(-5.4, 0, 12), (5.4, 0, 12), (-5.4, -4.9, 8), (5.4, -4.9, 8), (-5.4, 4.9, 8), (5.4, 4.9, 8)]), ROOF, "house2_roof")
    P(box((0.8, 0.8, 4.0), (-3.6, 2.5, 10.5)), BRICK, "house2_chimney")
    P(box((2.6, 0.12, 2.4), (3.0, -4.56, 1.2)), GARAGE, "house2_garage")
    P(box((1.0, 0.12, 2.2), (0.0, -4.56, 1.1)), DOOR, "house2_door")
    _window((-3.0, -4.5, 2.8), 1, 1.6, 1.6, -1, WHITE, GLASS)
    for x in (-3.0, 0.0):
        _window((x, -4.5, 6.0), 1, 1.8, 1.8, -1, WHITE, GLASS)
    _window((-5.0, 0, 4.5), 0, 1.8, 1.8, -1, WHITE, GLASS)
    _window((5.0, 0, 4.5), 0, 1.8, 1.8, 1, WHITE, GLASS)


def build_fence():
    WHITE = MAT("#ffffff", 0, 0.6)
    fr = None
    for z in (0.3, 0.75):
        fr = box((4.0, 0.08, 0.08), (0, 0, z), bm=fr)
    P(fr, WHITE, "fence_rails")
    pk = None
    for i in range(9):
        x = -1.9 + i * 0.475
        pk = box((0.12, 0.06, 1.0), (x, 0, 0.5), bm=pk)
        pk = hull([(x - 0.06, -0.03, 1.0), (x + 0.06, -0.03, 1.0), (x - 0.06, 0.03, 1.0),
                   (x + 0.06, 0.03, 1.0), (x, 0, 1.1)], bm=pk)
    P(pk, WHITE, "fence_pickets")


def build_mailbox():
    POST = MAT("#5b5b5b", 0, 0.6)
    BLUE = MAT("#2d6cdf", 0, 0.5)
    RED = MAT("#d62828", 0, 0.5)
    P(cyl((0, 0, 0), (0, 0, 0.9), 0.05, seg=8), POST, "mail_post")
    P(box((0.6, 0.3, 0.32), (0, 0, 1.06)), BLUE, "mail_box", [BEV(0.04, 2)])
    P(box((0.03, 0.03, 0.4), (0.33, 0.1, 1.0)), POST, "mail_arm")
    P(box((0.03, 0.14, 0.16), (0.35, 0.1, 1.2)), RED, "mail_flag")


def build_bush():
    G1 = MAT("#3f8f3a", 0, 0.9)
    G2 = MAT("#2f7a32", 0, 0.9)
    P(sph((0.6, 0.55, 0.6), (0, 0, 0.6), seg=16, rings=8), G1, "bush_main")
    P(sph((0.45, 0.42, 0.42), (-0.35, 0.1, 0.42), seg=14, rings=7), G2, "bush_l")
    P(sph((0.45, 0.42, 0.42), (0.35, -0.1, 0.42), seg=14, rings=7), G1, "bush_r")
    P(sph((0.38, 0.35, 0.36), (0.1, 0.3, 0.36), seg=12, rings=6), G2, "bush_front")


# ================================================================ MAIN
MODELS = [
    ("dog", build_dog), ("bike", build_bike), ("glasses", build_glasses),
    ("bucket_hat", build_bucket_hat), ("headphones", build_headphones),
    ("granny_bun", build_granny_bun), ("cane", build_cane), ("stroller", build_stroller),
    ("house", build_house), ("house2", build_house2), ("fence", build_fence),
    ("mailbox", build_mailbox), ("bush", build_bush),
]


def run():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    done = 0
    for name, fn in MODELS:
        try:
            clear_scene()
            fn()
            ob = finish(name)
            me = ob.data
            me.calc_loop_triangles()
            tris = len(me.loop_triangles)
            d = ob.dimensions
            export(name + ".glb")
            print("MODEL %s.glb dims=%.2fx%.2fx%.2f tris=%d" % (name, d.x, d.y, d.z, tris))
            done += 1
        except Exception as e:  # report and keep going so one bad model does not stop the rest
            print("Error in model %s: %s" % (name, e))
            traceback.print_exc()
    clear_scene()
    print("ALL DONE %d models" % done)


run()
