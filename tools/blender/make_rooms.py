"""
Interior / location props (Roblox-like) -> public/models/*.glb
Helpers are copied from tools/blender/make_models.py (same primitives, same export).

Run headless:
  cd /home/user/my-site && blender -b --factory-startup --python tools/blender/make_rooms.py

Units: 1 Blender unit = 1 stud. Blender Z-up (glTF export converts to Y-up).
Front = Blender -Y (three.js +Z). Origin bottom-center, except chandelier (origin = top centre).
Deterministic: no randomness is used. Each model < 8k triangles.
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


def MAT(hexc, metal=0.0, rough=0.5, emit=None, estr=0.0):
    key = (hexc, metal, rough, emit, estr)
    if key in _MAT:
        return _MAT[key]
    mat = bpy.data.materials.new("M_%s_%d" % (hexc.strip("#"), len(_MAT)))
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = tuple(_hex_lin(hexc)) + (1.0,)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    if emit:
        bsdf.inputs["Emission Color"].default_value = tuple(_hex_lin(emit)) + (1.0,)
        bsdf.inputs["Emission Strength"].default_value = estr
    _MAT[key] = mat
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
    """Sweep of tapered cylinders along a polyline, with round joints."""
    bm = _bm(bm)
    for i in range(len(pts) - 1):
        cyl(pts[i], pts[i + 1], radii[i], radii[i + 1], seg=seg, bm=bm)
    if joints:
        for p, r in zip(pts, radii):
            sph((r, r, r), p, seg=seg, rings=max(4, seg // 2), bm=bm)
    return bm


def strip(A, B, bm=None):
    """Quad ribbon between two equal-length point lists."""
    bm = _bm(bm)
    va = [bm.verts.new(Vector(p)) for p in A]
    vb = [bm.verts.new(Vector(p)) for p in B]
    bm.verts.ensure_lookup_table()
    for i in range(len(A) - 1):
        bm.faces.new((va[i], va[i + 1], vb[i + 1], vb[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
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


def sym(pts):
    """Mirror points across the X-Z plane (y -> -y), keeping originals."""
    out = []
    for p in pts:
        out.append(p)
        out.append((p[0], -p[1], p[2]))
    return out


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
SOL = lambda t=0.03, off=0.0: ("SOLIDIFY", {"thickness": t, "offset": off})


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
    """Apply all modifiers, join every part into one object (one material per region)."""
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


def export(ob, fname):
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_DIR, fname), export_format="GLB",
                              use_selection=False, export_apply=True, export_yup=True)



# ================================================================ ROOM PROPS
CREAM = "#efe6d2"
GOLD = "#d4a53a"
WOODC = "#8a5a2b"
DWOOD = "#4a2e18"
RED = "#b1122b"


def NAMED(name, hexc, metal=0.0, rough=0.5, emit=None, estr=0.0):
    """Material with a fixed name: surfaces that get text/posters overlaid in three.js."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = tuple(_hex_lin(hexc)) + (1.0,)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    if emit:
        bsdf.inputs["Emission Color"].default_value = tuple(_hex_lin(emit)) + (1.0,)
        bsdf.inputs["Emission Strength"].default_value = estr
    return mat


def ring_pts(R, z, n):
    return [(R * math.cos(2 * math.pi * i / n), R * math.sin(2 * math.pi * i / n), z) for i in range(n)]


# ---------------------------------------------------------------- chandelier (origin = top centre)
def build_chandelier():
    G = MAT(GOLD, 1.0, 0.25)
    CR = MAT("#d7f0ff", 0.0, 0.05, "#a8e0ff", 0.3)
    BULB = MAT("#fff1b8", 0, 0.3, "#fff1b8", 5.0)
    gb = cyl((0, 0, 0), (0, 0, -0.5), 0.12, 0.12, seg=10)
    gb = cyl((0, 0, -0.5), (0, 0, -0.62), 0.42, 0.18, seg=14, bm=gb)
    bb = cb = None
    for z, R, n in ((-0.95, 0.7, 8), (-1.75, 1.2, 10), (-2.5, 1.5, 12)):
        pts = ring_pts(R, z, n)
        gb = tube(pts + [pts[0]], [0.05] * (n + 1), seg=6, bm=gb, joints=False)
        for k in range(8):  # spokes from the central axis to the ring
            a = 2 * math.pi * k / 8
            gb = cyl((0, 0, z + 0.2), (R * math.cos(a), R * math.sin(a), z), 0.04, 0.04, seg=6, bm=gb)
        for (x, y, _) in pts:
            bb = sph((0.12, 0.12, 0.14), (x, y, z + 0.02), seg=8, rings=5, bm=bb)
            cb = cyl((x, y, z - 0.08), (x, y, z - 0.42), 0.09, 0.02, seg=6, bm=cb)
    gb = cyl((0, 0, 0), (0, 0, -2.5), 0.05, 0.05, seg=6, bm=gb)
    P(gb, G, "chand_frame")
    P(bb, BULB, "chand_bulbs")
    P(cb, CR, "chand_crystals")


# ---------------------------------------------------------------- classical column 1.6 x 1.6 x 14
def build_column():
    C = MAT(CREAM, 0, 0.6)
    G = MAT(GOLD, 1.0, 0.25)
    base = box((1.6, 1.6, 0.25), (0, 0, 0.125))
    base = box((1.4, 1.4, 0.2), (0, 0, 0.35), bm=base)
    P(base, C, "col_base", [BEV(0.04, 2)])
    P(cyl((0, 0, 0.45), (0, 0, 0.7), 0.6, 0.52, seg=20), G, "col_torus")
    shaft = cyl((0, 0, 0.7), (0, 0, 12.6), 0.52, 0.52, seg=20)
    P(shaft, C, "col_shaft")
    rb = None
    for i in range(16):  # flutes as raised ribs
        a = 2 * math.pi * i / 16
        rb = cyl((0.52 * math.cos(a), 0.52 * math.sin(a), 0.8), (0.52 * math.cos(a), 0.52 * math.sin(a), 12.5),
                 0.07, 0.07, seg=6, bm=rb)
    P(rb, C, "col_flutes")
    cap = cyl((0, 0, 12.6), (0, 0, 12.9), 0.62, 0.8, seg=20)
    cap = cyl((0, 0, 12.9), (0, 0, 13.1), 0.8, 0.8, seg=20, bm=cap)
    cap = box((1.6, 1.6, 0.3), (0, 0, 13.25), bm=cap)
    cap = box((1.6, 1.6, 0.25), (0, 0, 13.875), bm=cap)
    P(cap, G, "col_capital", [BEV(0.03, 2)])


# ---------------------------------------------------------------- red velvet theatre chair (seat 0.5)
def build_chair():
    V = MAT(RED, 0, 0.9)
    W = MAT("#3b2416", 0, 0.5)
    G = MAT(GOLD, 1.0, 0.25)
    P(box((1.4, 1.4, 0.2), (0, 0, 0.4)), V, "chair_seat", [BEV(0.06, 2)])
    P(box((1.4, 0.25, 1.4), (0, 0.58, 1.2)), V, "chair_back", [BEV(0.08, 2)])
    P(box((1.5, 0.05, 0.1), (0, 0.72, 1.9)), G, "chair_gold_top")
    ab = None
    for s in (-1, 1):
        ab = box((0.22, 1.2, 0.12), (s * 0.72, 0, 0.92), bm=ab)
        ab = box((0.2, 1.0, 0.5), (s * 0.72, 0, 0.6), bm=ab)
    P(ab, W, "chair_arms")
    lb = None
    for x in (-0.6, 0.6):
        for y in (-0.6, 0.6):
            lb = cyl((x, y, 0.0), (x, y, 0.3), 0.07, 0.07, seg=8, bm=lb)
    P(lb, W, "chair_legs")


# ---------------------------------------------------------------- office desk 4 x 2 with monitor
def build_desk():
    WD = MAT("#9b6a3f", 0, 0.6)
    DK = MAT("#2a2d33", 0.2, 0.4)
    SC = MAT("#1d2a40", 0, 0.3, "#3a9cff", 1.5)
    KB = MAT("#e8e8ec", 0, 0.5)
    CRM = MAT("#f4efe2", 0, 0.8)
    P(box((4.0, 2.0, 0.2), (0, 0, 2.4)), WD, "desk_top", [BEV(0.03, 2)])
    lg = None
    for x in (-1.85, 1.85):
        for y in (-0.85, 0.85):
            lg = box((0.18, 0.18, 2.3), (x, y, 1.15), bm=lg)
    P(lg, WD, "desk_legs")
    P(box((1.3, 1.8, 2.1), (1.2, 0, 1.05)), WD, "desk_pedestal", [BEV(0.03, 2)])
    dr = None
    for z in (0.5, 1.2, 1.85):
        dr = box((1.1, 0.05, 0.55), (1.2, -0.92, z), bm=dr)
        dr = box((0.3, 0.06, 0.05), (1.2, -0.97, z + 0.22), bm=dr)
    P(dr, DK, "desk_drawers")
    P(box((0.6, 0.4, 0.03), (-0.6, 0.2, 2.52)), DK, "monitor_base")
    P(box((0.1, 0.1, 0.35), (-0.6, 0.2, 2.7)), DK, "monitor_neck")
    P(box((1.4, 0.08, 0.85), (-0.6, 0.2, 3.2)), DK, "monitor_body", [BEV(0.02, 1)])
    P(box((1.25, 0.02, 0.7), (-0.6, 0.13, 3.2)), SC, "monitor_screen")
    P(box((1.2, 0.4, 0.05), (-0.6, -0.5, 2.53)), KB, "keyboard", [BEV(0.02, 1)])
    P(box((0.1, 0.14, 0.03), (0.2, -0.5, 2.53)), KB, "mouse")
    P(box((0.5, 0.4, 0.05), (-1.5, -0.4, 2.53)), CRM, "papers")


# ---------------------------------------------------------------- office chair (seat 1.6)
def build_office_chair():
    BLK = MAT("#26282e", 0, 0.6)
    GRY = MAT("#6b7280", 0.6, 0.4)
    MESH = MAT("#3d4048", 0, 0.7)
    P(box((1.5, 1.5, 0.3), (0, 0, 1.45)), MESH, "ochair_seat", [BEV(0.08, 2)])
    P(box((1.4, 0.2, 1.8), (0, 0.7, 2.5)), MESH, "ochair_back", [BEV(0.07, 2)])
    P(box((0.2, 1.0, 0.1), (-0.8, 0, 2.1)), BLK, "ochair_arm_l")
    P(box((0.2, 1.0, 0.1), (0.8, 0, 2.1)), BLK, "ochair_arm_r")
    P(box((0.16, 0.2, 0.5), (-0.8, 0.1, 1.85)), GRY, "ochair_arm_support_l")
    P(box((0.16, 0.2, 0.5), (0.8, 0.1, 1.85)), GRY, "ochair_arm_support_r")
    P(cyl((0, 0, 0.5), (0, 0, 1.3), 0.08, 0.08, seg=10), GRY, "ochair_lift")
    star = None
    wh = None
    for k in range(5):
        a = 2 * math.pi * k / 5
        star = tube([(0, 0, 0.5), (0.9 * math.cos(a), 0.9 * math.sin(a), 0.12)], [0.07, 0.07],
                    seg=6, bm=star, joints=False)
        wh = sph((0.12, 0.12, 0.12), (0.9 * math.cos(a), 0.9 * math.sin(a), 0.12), seg=8, rings=5, bm=wh)
    P(star, GRY, "ochair_star")
    P(wh, BLK, "ochair_wheels")


# ---------------------------------------------------------------- bookshelf 4 x 1.4 x 6
def build_bookshelf():
    WD = MAT("#7a4d2a", 0, 0.6)
    cols = ["#e63946", "#f1c40f", "#2a9d8f", "#3a86ff", "#8338ec", "#ff7f11", "#06d6a0", "#fb5607"]
    P(box((0.2, 1.4, 6.0), (-1.9, 0, 3.0)), WD, "bs_side_l")
    P(box((0.2, 1.4, 6.0), (1.9, 0, 3.0)), WD, "bs_side_r")
    frame = box((4.0, 1.4, 0.2), (0, 0, 0.1))
    frame = box((4.0, 1.4, 0.2), (0, 0, 5.9), bm=frame)
    for zs in (1.25, 2.4, 3.55, 4.7):
        frame = box((3.6, 1.4, 0.12), (0, 0, zs), bm=frame)
    P(frame, WD, "bs_boards", [BEV(0.02, 1)])
    P(box((3.6, 0.1, 5.8), (0, 0.65, 3.0)), MAT("#5a3a20", 0, 0.7), "bs_back")
    comps = [(0.2, 1.19), (1.31, 2.34), (2.46, 3.49), (3.61, 4.64), (4.76, 5.8)]
    books = {}
    for k, (b, t) in enumerate(comps):
        x = -1.8
        i = 0
        while x < 1.8:
            w = (0.22, 0.28, 0.24, 0.32, 0.26)[(i * 3 + k) % 5]
            if x + w > 1.8:
                break
            if k == 4 and x > 0.5:  # top compartment: plant on the right
                break
            h = min((t - b) - 0.06, (t - b) * (0.72 + 0.1 * ((i * 3 + k) % 3)))
            c = cols[(i * 5 + k * 3) % len(cols)]
            books[c] = box((w, 0.95, h), (x + w / 2, 0, b + 0.03 + h / 2), bm=books.get(c))
            x += w + 0.01
            i += 1
    for c, bm in books.items():
        P(bm, MAT(c, 0, 0.6), "bs_book_" + c.strip("#"))
    POT = MAT("#c0623b", 0, 0.7)
    LEAF = MAT("#3f9a4a", 0, 0.85)
    P(cyl((1.2, 0, 4.8), (1.2, 0, 5.25), 0.3, 0.22, seg=12), POT, "bs_pot")
    lf = None
    for (x, y, z, r) in ((1.2, 0, 5.5, 0.35), (1.0, 0.2, 5.75, 0.3), (1.45, -0.2, 5.7, 0.32)):
        lf = sph((r, r, r * 0.8), (x, y, z), seg=8, rings=5, bm=lf)
    P(lf, LEAF, "bs_plant")


# ---------------------------------------------------------------- supermarket shelf 6 x 1.6 x 4.5
def build_shop_shelf():
    METAL = MAT("#c8ccd2", 0.5, 0.35)
    WH = MAT("#f4f4f2", 0, 0.5)
    cols = ["#ff3b48", "#ffd23a", "#36e27a", "#3a86ff", "#ff7f11", "#b56bff", "#ffffff", "#06d6a0", "#fb5607", "#00c2d1"]
    board = None
    for z in (0.1, 1.3, 2.5, 3.7, 4.42):
        board = box((6.0, 1.6, 0.12), (0, 0, z), bm=board)
    P(board, METAL, "shelf_boards")
    P(box((0.12, 1.6, 4.5), (-2.94, 0, 2.25)), METAL, "shelf_upright_l")
    P(box((0.12, 1.6, 4.5), (2.94, 0, 2.25)), METAL, "shelf_upright_r")
    P(box((6.0, 0.05, 4.5), (0, 0.78, 2.25)), WH, "shelf_back")
    levels = [0.1, 1.3, 2.5, 3.7]
    prods = {}
    for s, zb in enumerate(levels):
        z0 = zb + 0.06
        top = levels[s + 1] - 0.06 if s + 1 < len(levels) else 4.38
        hmax = top - z0 - 0.05
        x = -2.85
        i = 0
        while True:
            w = (0.42, 0.34, 0.5, 0.38, 0.46)[(i + s) % 5]
            if x + w > 2.85:
                break
            h = hmax * (0.55 + 0.45 * ((i * 7 + s * 3) % 4) / 3.0)
            c = cols[(i + s * 3) % len(cols)]
            prods[c] = box((w, 0.9, h), (x + w / 2, 0, z0 + h / 2), bm=prods.get(c))
            x += w + 0.03
            i += 1
    for c, bm in prods.items():
        P(bm, MAT(c, 0, 0.45), "shelf_item_" + c.strip("#"))


# ---------------------------------------------------------------- cashier counter 4 long
def build_register():
    CNT = MAT("#e8dccb", 0, 0.5)
    DK = MAT("#2a2d33", 0.2, 0.4)
    ACC = MAT("#ff3b48", 0, 0.4)
    P(box((4.0, 1.4, 2.4), (0, 0, 1.2)), CNT, "counter_body", [BEV(0.04, 2)])
    P(box((4.2, 1.6, 0.2), (0, 0, 2.5)), MAT("#6b4420", 0, 0.5), "counter_top", [BEV(0.04, 2)])
    st = None
    for z in (0.6, 1.2, 1.8):
        st = box((4.0, 0.05, 0.12), (0, -0.73, z), bm=st)
    P(st, ACC, "counter_stripes")
    P(box((2.6, 1.0, 0.12), (-0.7, 0, 2.66)), DK, "conveyor_belt")
    rl = None
    for x in (-1.9, 0.5):
        rl = cyl((x, -0.5, 2.6), (x, 0.5, 2.6), 0.08, 0.08, seg=8, bm=rl)
    P(rl, MAT("#9aa0a8", 0.5, 0.3), "conveyor_rollers")
    P(box((1.0, 0.9, 0.25), (1.0, 0, 2.725)), MAT("#9aa0a8", 0.5, 0.3), "register_base")
    P(box((0.9, 0.08, 0.6), (1.0, 0.2, 3.25), (-0.35, 0, 0)), DK, "register_screen_frame")
    P(box((0.8, 0.02, 0.5), (1.0, 0.15, 3.25), (-0.35, 0, 0)),
      MAT("#1d2a40", 0.0, 0.3, "#3a9cff", 1.5), "register_screen")
    P(box((0.6, 0.3, 0.1), (1.0, -0.1, 2.95)), MAT("#f4efe2", 0, 0.5), "register_keys")


# ---------------------------------------------------------------- glass drinks fridge 2.4 x 1.6 x 5
def build_drinks_fridge():
    WH = MAT("#f2f2f0", 0, 0.3)
    CHR = MAT("#c8ccd2", 1.0, 0.25)
    LIGHT = MAT("#bfefff", 0, 0.3, "#bfefff", 2.0)
    P(box((0.15, 1.6, 5.0), (-1.125, 0, 2.5)), WH, "fridge_side_l")
    P(box((0.15, 1.6, 5.0), (1.125, 0, 2.5)), WH, "fridge_side_r")
    P(box((2.4, 1.6, 0.15), (0, 0, 4.925)), WH, "fridge_top", [BEV(0.03, 1)])
    P(box((2.4, 1.6, 0.3), (0, 0, 0.15)), MAT("#222222", 0.2, 0.5), "fridge_plinth")
    P(box((2.1, 0.05, 4.6), (0, 0.75, 2.5)), LIGHT, "fridge_inner_light")
    sh = None
    for z in (1.2, 2.5, 3.8):
        sh = box((2.1, 1.4, 0.06), (0, 0.0, z), bm=sh)
    P(sh, WH, "fridge_shelves")
    bot = {}
    palette = ["#2a9d8f", "#e63946", "#ffbe0b", "#3a86ff", "#f4f4f4"]
    n = 0
    for z in (1.26, 2.56, 3.86):
        for x in (-0.8, -0.4, 0.0, 0.4, 0.8):
            for y in (-0.35, 0.25):
                c = palette[n % len(palette)]
                bot[c] = cyl((x, y, z), (x, y, z + 0.55), 0.1, 0.1, seg=8, bm=bot.get(c))
                n += 1
    for c, bm in bot.items():
        P(bm, MAT(c, 0.1, 0.2), "fridge_bottle_" + c.strip("#"))
    P(box((0.12, 0.12, 4.6), (-1.14, -0.8, 2.5)), CHR, "fridge_frame_l")
    P(box((0.12, 0.12, 4.6), (1.14, -0.8, 2.5)), CHR, "fridge_frame_r")
    P(box((2.4, 0.12, 0.15), (0, -0.8, 4.85)), CHR, "fridge_frame_top")
    P(box((2.4, 0.12, 0.2), (0, -0.8, 0.3)), CHR, "fridge_frame_bottom")
    P(box((0.08, 0.1, 1.0), (0.98, -0.9, 2.5)), CHR, "fridge_handle")


# ---------------------------------------------------------------- green blackboard 8 x 3.5
def build_blackboard():
    WOOD = MAT("#8a5a2b", 0, 0.6)
    TRAYM = MAT("#6b4420", 0, 0.6)
    CHALK = MAT("#f5f5f5", 0, 0.8)
    BOARD = NAMED("board", "#2f5d3a", 0, 0.9)
    P(box((8.0, 0.06, 3.5), (0, -0.03, 2.55)), BOARD, "board")
    fr = box((8.4, 0.2, 0.22), (0, 0, 4.41))
    fr = box((0.22, 0.2, 3.72), (-4.11, 0, 2.55), bm=fr)
    fr = box((0.22, 0.2, 3.72), (4.11, 0, 2.55), bm=fr)
    fr = box((8.4, 0.2, 0.2), (0, 0, 0.7), bm=fr)
    P(fr, WOOD, "board_frame", [BEV(0.03, 1)])
    P(box((8.0, 0.5, 0.14), (0, -0.25, 0.55)), TRAYM, "board_tray")
    ch = None
    for x in (-2.0, 0.0, 2.0):
        ch = box((0.25, 0.06, 0.06), (x, -0.4, 0.68), bm=ch)
    P(ch, CHALK, "board_chalk")


# ---------------------------------------------------------------- student desk + attached chair (seat 0.5)
def build_school_desk():
    WD = MAT("#c98f4d", 0, 0.6)
    IRON = MAT("#2f3338", 0.5, 0.4)
    SEAT = MAT("#3f7fd6", 0, 0.7)
    BOOK = MAT("#ffd23a", 0, 0.6)
    P(box((1.8, 1.0, 0.12), (0, -0.2, 1.1)), WD, "sdesk_top", [BEV(0.03, 2)])
    lg = None
    for x in (-0.8, 0.8):
        for y in (-0.65, 0.25):
            lg = box((0.12, 0.12, 1.04), (x, y, 0.52), bm=lg)
    P(lg, IRON, "sdesk_legs")
    P(box((0.5, 0.35, 0.05), (0.5, -0.2, 1.2)), BOOK, "sdesk_book")
    P(box((1.2, 1.2, 0.12), (0, 1.1, 0.44)), SEAT, "sdesk_seat", [BEV(0.03, 2)])
    P(box((1.2, 0.12, 0.9), (0, 1.75, 0.95)), SEAT, "sdesk_back", [BEV(0.03, 2)])
    cl = None
    for x in (-0.5, 0.5):
        for y in (0.6, 1.6):
            cl = box((0.1, 0.1, 0.38), (x, y, 0.19), bm=cl)
    P(cl, IRON, "sdesk_chair_legs")


# ---------------------------------------------------------------- potted plant ~3 tall
def build_plant():
    POT = MAT("#c0623b", 0, 0.7)
    SOIL = MAT("#3b2a1e", 0, 0.95)
    STEM = MAT("#2f7a3a", 0, 0.8)
    LEAF1 = MAT("#3f9a4a", 0, 0.85)
    LEAF2 = MAT("#5fbf5a", 0, 0.85)
    P(cyl((0, 0, 0), (0, 0, 1.0), 0.75, 0.55, seg=18), POT, "plant_pot")
    P(cyl((0, 0, 0.95), (0, 0, 1.15), 0.8, 0.8, seg=18), POT, "plant_rim")
    P(cyl((0, 0, 1.05), (0, 0, 1.1), 0.7, 0.7, seg=14), SOIL, "plant_soil")
    st = None
    l1 = l2 = None
    for k in range(12):
        a = 2 * math.pi * k / 12
        r = 0.85 if k % 2 == 0 else 0.6
        z = 2.0 + 0.9 * (k % 3)
        x, y = r * math.cos(a), r * math.sin(a)
        st = tube([(0, 0, 1.1), (x * 0.5, y * 0.5, 1.6), (x, y, z)], [0.06, 0.05, 0.04], seg=6, bm=st, joints=False)
        if k % 2 == 0:
            l1 = sph((0.75, 0.3, 0.45), (x, y, z), (0, 0, a), seg=8, rings=5, bm=l1)
        else:
            l2 = sph((0.6, 0.25, 0.4), (x, y, z + 0.1), (0, 0, a), seg=8, rings=5, bm=l2)
    P(st, STEM, "plant_stems")
    P(l1, LEAF1, "plant_leaves_a")
    P(l2, LEAF2, "plant_leaves_b")


# ---------------------------------------------------------------- white leather sofa 5.6 wide, gold legs
def build_sofa_lux():
    LEATHER = MAT("#f5f2ec", 0, 0.5)
    GOLDM = MAT(GOLD, 1.0, 0.25)
    pb = [BEV(0.12, 2)]
    P(box((5.6, 2.0, 0.5), (0, 0, 0.55)), LEATHER, "lux_base", pb)
    for x in (-1.9, 0, 1.9):
        P(box((1.8, 1.7, 0.35), (x, 0.05, 0.975)), LEATHER, "lux_seat", pb)
        P(box((1.8, 0.5, 1.3), (x, 0.75, 1.45)), LEATHER, "lux_back", pb)
    ab = None
    for x in (-2.7, 2.7):
        ab = box((0.6, 2.0, 1.2), (x, 0, 1.0), bm=ab)
    P(ab, LEATHER, "lux_arms", pb)
    P(box((5.6, 0.08, 0.12), (0, -1.04, 0.5)), GOLDM, "lux_trim")
    lg = None
    for x in (-2.4, 2.4):
        for y in (-0.8, 0.8):
            lg = cyl((x, y, 0.0), (x, y, 0.3), 0.09, 0.07, seg=10, bm=lg)
    P(lg, GOLDM, "lux_legs")


# ---------------------------------------------------------------- round patterned rug 6 diameter, flat
def build_rug():
    layers = [(3.0, RED), (2.75, GOLD), (2.5, CREAM), (2.2, RED), (1.9, "#2a9d8f"),
              (1.6, CREAM), (1.2, GOLD), (0.8, RED)]
    for i, (r, c) in enumerate(layers):
        z0 = 0.02 * i
        P(cyl((0, 0, z0), (0, 0, z0 + 0.03), r, r, seg=36), MAT(c, 0, 0.9), "rug_layer_%d" % i)
    dots = None
    for k in range(8):
        a = 2 * math.pi * k / 8
        dots = sph((0.18, 0.18, 0.05), (2.4 * math.cos(a), 2.4 * math.sin(a), 0.16), seg=8, rings=4, bm=dots)
    P(dots, MAT(GOLD, 1.0, 0.25), "rug_dots")


# ---------------------------------------------------------------- framed poster 2 x 3 (surface "poster")
def build_poster():
    FR = MAT("#2a2d33", 0, 0.4)
    POS = NAMED("poster", "#ffffff", 0, 0.6)
    P(box((2.3, 0.1, 3.3), (0, 0, 1.65)), FR, "poster_frame", [BEV(0.03, 2)])
    P(box((2.0, 0.04, 3.0), (0, -0.08, 1.65)), POS, "poster")


# ---------------------------------------------------------------- door 3 x 6.5 with frame
def build_door():
    TRIM = MAT("#f3eee3", 0, 0.6)
    LEAF = MAT("#8a4b2a", 0, 0.6)
    GOLDM = MAT(GOLD, 1.0, 0.25)
    P(box((0.2, 0.35, 6.5), (-1.4, 0, 3.25)), TRIM, "door_trim_l")
    P(box((0.2, 0.35, 6.5), (1.4, 0, 3.25)), TRIM, "door_trim_r")
    P(box((3.0, 0.35, 0.2), (0, 0, 6.4)), TRIM, "door_trim_top")
    P(box((2.6, 0.2, 6.2), (0, 0, 3.1)), LEAF, "door_leaf", [BEV(0.03, 2)])
    pn = box((1.9, 0.06, 2.0), (0, -0.14, 4.6))
    pn = box((1.9, 0.06, 2.2), (0, -0.14, 1.7), bm=pn)
    P(pn, MAT("#7a4020", 0, 0.6), "door_panels")
    P(box((0.1, 0.04, 0.5), (0.95, -0.12, 3.0)), GOLDM, "door_handle_plate")
    P(sph((0.12, 0.12, 0.12), (0.95, -0.2, 3.0), seg=10, rings=6), GOLDM, "door_knob")
    P(cyl((0, -0.1, 5.2), (0, -0.25, 5.2), 0.1, 0.1, seg=8), GOLDM, "door_peephole")


# ---------------------------------------------------------------- wooden podium with gold star
def build_podium():
    WD = MAT("#8a5a2b", 0, 0.6)
    GOLDM = MAT(GOLD, 1.0, 0.25)
    P(box((1.6, 1.2, 1.2), (0, 0, 0.6)), WD, "podium_body", [BEV(0.03, 2)])
    P(box((1.9, 1.5, 0.15), (0, 0, 1.275)), WD, "podium_top", [BEV(0.03, 2)])
    P(box((1.94, 1.54, 0.06), (0, 0, 1.38)), GOLDM, "podium_gold_lip")
    sbm = bmesh.new()
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        R = 0.38 if i % 2 == 0 else 0.16
        pts.append((R * math.cos(a), 0.7 + R * math.sin(a)))
    fv = [sbm.verts.new((x, -0.62, zz)) for (x, zz) in pts]
    bv = [sbm.verts.new((x, -0.56, zz)) for (x, zz) in pts]
    sbm.faces.new(fv)
    sbm.faces.new(bv[::-1])
    for i in range(10):
        j = (i + 1) % 10
        sbm.faces.new((fv[i], fv[j], bv[j], bv[i]))
    bmesh.ops.recalc_face_normals(sbm, faces=sbm.faces[:])
    P(sbm, GOLDM, "podium_star")


# ---------------------------------------------------------------- window flower box 2.4 wide
def build_flower_box():
    WD = MAT("#8a5a2b", 0, 0.6)
    SOIL = MAT("#3b2a1e", 0, 0.95)
    GRN = MAT("#3f9a4a", 0, 0.8)
    RED_F = MAT("#e63946", 0, 0.5)
    YEL_F = MAT("#ffd23a", 0, 0.5)
    P(box((2.4, 0.7, 0.6), (0, 0, 0.3)), WD, "fbox_body", [BEV(0.03, 2)])
    P(box((2.2, 0.6, 0.1), (0, 0, 0.65)), SOIL, "fbox_soil")
    st = lv = rf = yf = None
    for i in range(14):
        x = -1.0 + 2.0 * i / 13
        h = 1.05 + 0.08 * ((i * 3) % 2)
        st = cyl((x, 0, 0.65), (x, 0, h), 0.02, 0.02, seg=5, bm=st)
        lv = sph((0.14, 0.05, 0.07), (x + 0.08, 0, 0.9), seg=6, rings=4, bm=lv)
        if i % 2 == 0:
            rf = sph((0.12, 0.12, 0.12), (x, 0, h + 0.1), seg=8, rings=5, bm=rf)
        else:
            yf = sph((0.12, 0.12, 0.12), (x, 0, h + 0.1), seg=8, rings=5, bm=yf)
    P(st, GRN, "fbox_stems")
    P(lv, GRN, "fbox_leaves")
    P(rf, RED_F, "fbox_flowers_red")
    P(yf, YEL_F, "fbox_flowers_yellow")


ROOM_MODELS = [
    ("chandelier", build_chandelier), ("column", build_column), ("chair", build_chair),
    ("desk", build_desk), ("office_chair", build_office_chair), ("bookshelf", build_bookshelf),
    ("shop_shelf", build_shop_shelf), ("register", build_register), ("drinks_fridge", build_drinks_fridge),
    ("blackboard", build_blackboard), ("school_desk", build_school_desk), ("plant", build_plant),
    ("sofa_lux", build_sofa_lux), ("rug_round", build_rug), ("poster", build_poster),
    ("door", build_door), ("podium", build_podium), ("flower_box", build_flower_box),
]


def run_rooms():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    done = 0
    for name, fn in ROOM_MODELS:
        try:
            clear_scene()
            fn()
            ob = finish(name)
            me = ob.data
            me.calc_loop_triangles()
            tris = len(me.loop_triangles)
            d = ob.dimensions
            export(ob, name + ".glb")
            print("MODEL %s.glb dims=%.2fx%.2fx%.2f tris=%d" % (name, d.x, d.y, d.z, tris))
            done += 1
        except Exception as e:  # keep going so one bad model does not stop the rest
            print("Error in model %s: %s" % (name, e))
            traceback.print_exc()
    clear_scene()
    print("ALL DONE %d room models" % done)


run_rooms()
