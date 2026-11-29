"""
Procedural stylized Roblox-like models -> public/models/*.glb

Run headless:
  cd /home/user/my-site && blender -b --factory-startup --python tools/blender/make_models.py

Units: 1 Blender unit = 1 Roblox stud. Blender Z-up (glTF export converts to Y-up).
Front = Blender -Y. Deterministic: no randomness is used.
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


# ================================================================ HEAD ACCESSORIES
def build_beanie():
    K = MAT("#141418", 0, 0.9)
    C = MAT("#26262d", 0, 0.9)
    dome = cut(sph((0.71, 0.69, 0.67), (0, 0, 0.28), seg=32, rings=16), lambda co: co.z < 0.28)
    P(dome, K, "beanie_dome", [SOL(0.03, -1.0)])
    P(cyl((0, 0, 0.28), (0, 0, 0.48), 0.72, 0.72, seg=40), C, "beanie_cuff")
    rb = None
    for i in range(24):  # vertical rib grooves/ridges on the cuff
        a = 2 * math.pi * i / 24
        rb = box((0.035, 0.05, 0.2), (0.735 * math.cos(a), 0.715 * math.sin(a), 0.38), (0, 0, a), bm=rb)
    P(rb, C, "beanie_ribs")
    hb = None
    for s in (-1, 1):  # two curved, tapered horns
        pts, rad = [], []
        R, th_max, n = 0.45, 1.0, 6
        for i in range(n):
            t = i / (n - 1)
            th = th_max * t
            pts.append((s * (0.40 + R * (1 - math.cos(th))), 0.0, 0.72 + R * math.sin(th)))
            rad.append(0.12 + (0.03 - 0.12) * t)
        hb = tube(pts, rad, seg=10, bm=hb)
    P(hb, K, "beanie_horns")


def build_bangs():
    H = MAT("#231d2b", 0, 0.5)
    bh = None
    spikes = [(-0.52, -0.62, 0.15), (-0.32, -0.36, 0.19), (-0.12, -0.10, 0.24),
              (0.08, 0.12, 0.22), (0.28, 0.34, 0.20), (0.48, 0.56, 0.17)]
    for x0, xt, zt in spikes:
        xm = (x0 + xt) / 2
        bh = tube([(x0, -0.66, 0.34), (xm, -0.76, (0.34 + zt) / 2), (xt, -0.72, zt)],
                  [0.09, 0.06, 0.012], seg=8, bm=bh)
    for s in (-1, 1):  # short side locks
        bh = tube([(s * 0.62, -0.3, 0.36), (s * 0.68, -0.2, 0.22), (s * 0.70, -0.1, 0.08)],
                  [0.09, 0.07, 0.02], seg=8, bm=bh)
    P(bh, H, "bangs_locks")


def build_visor():
    V = MAT("#06424c", 0.3, 0.1)
    E = MAT("#00F0FF", 0.0, 0.2, "#00F0FF", 3.0)
    N = 24
    pm = math.radians(56)
    rx, ry = 0.76, 0.74

    def arc(z, sc=1.0):
        out = []
        for i in range(N + 1):
            phi = -pm + 2 * pm * i / N
            out.append((sc * rx * math.sin(phi), -sc * ry * math.cos(phi), z))
        return out

    P(strip(arc(0.46), arc(0.54)), V, "visor_band", [SOL(0.03, 0.0)])
    P(tube(arc(0.56, 1.03), [0.012] * (N + 1), seg=6, joints=False), E, "visor_neon_edge")


def build_crown():
    G = MAT("#ffc93c", 1.0, 0.2)
    RED = MAT("#e0164a", 0, 0.3, "#e0164a", 0.6)
    BLU = MAT("#1fb7ff", 0, 0.3, "#1fb7ff", 0.6)
    P(cyl((0, 0, 0), (0, 0, 0.32), 0.52, 0.52, seg=40, caps=False), G, "crown_band",
      [SOL(0.05, 0.0)])
    sp = None
    for k in range(5):
        a = 2 * math.pi * k / 5
        x, y = 0.5 * math.cos(a), 0.5 * math.sin(a)
        sp = cyl((x, y, 0.30), (x, y, 0.62), 0.11, 0.005, seg=12, bm=sp)
        sp = sph((0.045, 0.045, 0.045), (x, y, 0.64), seg=10, rings=6, bm=sp)
    P(sp, G, "crown_spikes")
    for k in range(5):  # faceted gems between spikes, alternating red / blue
        a = 2 * math.pi * k / 5 + math.pi / 5
        x, y = 0.545 * math.cos(a), 0.545 * math.sin(a)
        P(sph((0.07, 0.07, 0.09), (x, y, 0.16), (0, 0, a), seg=6, rings=4),
          RED if k % 2 == 0 else BLU, "crown_gem_%d" % k)


def cap_top():
    """Hair/cap shell covering the top and back of the head (height 0.24..0.76)."""
    bm = sph((0.70, 0.68, 0.27), (0, 0.03, 0.50), seg=32, rings=16)
    return cut(bm, lambda co: co.y < -0.2 and co.z < 0.42)


def build_hair_short():
    H = MAT("#4a3428", 0, 0.6)
    P(cap_top(), H, "hair_short_cap", [SOL(0.03, -1.0)])
    P(sph((0.5, 0.2, 0.16), (0.12, -0.5, 0.62), (0.45, 0, -0.25), seg=20, rings=10), H,
      "hair_short_fringe")


def build_hair_long():
    H = MAT("#4a3428", 0, 0.6)
    P(cap_top(), H, "hair_long_cap", [SOL(0.03, -1.0)])
    P(box((1.4, 0.4, 1.5), (0, 0.6, -0.15)), H, "hair_long_back", [BEV(0.08, 3), SUB])
    for s in (-1, 1):
        P(box((0.22, 0.9, 1.5), (s * 0.7, 0.2, -0.15)), H, "hair_long_side", [BEV(0.08, 3), SUB])


def build_cap():
    R = MAT("#d83b3b", 0, 0.5)
    P(cut(sph((0.68, 0.66, 0.40), (0, 0, 0.42), seg=32, rings=16), lambda co: co.z < 0.40),
      R, "cap_crown", [SOL(0.03, -1.0)])
    P(sph((0.05, 0.05, 0.05), (0, 0, 0.82), seg=8, rings=4), R, "cap_button")
    N, pm = 16, math.radians(70)
    inner, outer = [], []
    for i in range(N + 1):
        phi = -pm + 2 * pm * i / N
        inner.append((0.68 * math.sin(phi), -0.66 * math.cos(phi), 0.40))
        outer.append((1.2 * math.sin(phi), -1.15 * math.cos(phi), 0.36))
    P(strip(inner, outer), R, "cap_brim", [SOL(0.03, 0.0)])


# ================================================================ STREET PROPS
def build_car():
    BODY = MAT("#2f6fd6", 0.4, 0.3)
    GLASS = MAT("#1b2430", 0.6, 0.05)
    TIRE = MAT("#111111", 0, 0.8)
    SILV = MAT("#c8ccd2", 1.0, 0.2)
    HEAD = MAT("#fff3d6", 0, 0.3, "#fff3d6", 4.0)
    TAIL = MAT("#e01b24", 0, 0.3, "#e01b24", 0.8)
    BUMP = MAT("#222222", 0, 0.6)
    P(box((4.3, 2.0, 0.85), (0, 0, 0.775)), BODY, "car_lower", [BEV(0.22, 4), SUB])
    P(box((2.3, 1.8, 0.75), (-0.05, 0, 1.45)), GLASS, "car_cabin_glass", [BEV(0.2, 3), SUB])
    P(box((2.1, 1.84, 0.12), (-0.05, 0, 1.86)), BODY, "car_roof", [BEV(0.05, 2)])
    P(box((0.12, 1.9, 0.3), (2.2, 0, 0.5)), BUMP, "car_bumper_front")
    P(box((0.12, 1.9, 0.3), (-2.2, 0, 0.5)), BUMP, "car_bumper_rear")
    for s in (-1, 1):
        P(box((0.05, 0.4, 0.16), (2.2, s * 0.65, 0.85)), HEAD, "car_headlight")
        P(box((0.05, 0.4, 0.14), (-2.2, s * 0.65, 0.85)), TAIL, "car_taillight")
    tb = tr = hb = None
    for x in (-1.45, 1.45):
        for s in (-1, 1):
            y = s * 0.92
            tb = cyl((x, y - 0.1, 0.36), (x, y + 0.1, 0.36), 0.36, seg=20, bm=tb)
            hb = cyl((x, y + s * 0.1, 0.36), (x, y + s * 0.13, 0.36), 0.2, seg=16, bm=hb)
    P(tb, TIRE, "car_tires")
    P(hb, SILV, "car_hubcaps")


def build_sportscar():
    RED = MAT("#d61a2a", 0.5, 0.25)
    GLASS = MAT("#1b2430", 0.6, 0.05)
    TIRE = MAT("#111111", 0, 0.8)
    RIM = MAT("#c8ccd2", 1.0, 0.2)
    HEAD = MAT("#fff3d6", 0, 0.3, "#fff3d6", 4.0)
    TAIL = MAT("#e01b24", 0, 0.3, "#e01b24", 0.8)
    body_pts = sym([(2.5, 0.9, 0.22), (2.5, 0.8, 0.5), (0.8, 1.05, 0.82), (-1.4, 1.02, 0.86),
                    (-2.3, 0.95, 0.62), (-2.5, 0.85, 0.25), (0.0, 1.05, 0.2), (-1.0, 1.05, 0.2),
                    (1.8, 1.0, 0.2)])
    P(hull(body_pts), RED, "sport_body", [BEV(0.07, 2), SUB])
    canopy = sym([(0.6, 0.7, 0.82), (-0.6, 0.8, 1.22), (-1.4, 0.7, 0.82), (0.9, 0.6, 0.84)])
    P(hull(canopy), GLASS, "sport_canopy", [BEV(0.05, 2)])
    P(box((0.35, 1.7, 0.07), (-2.15, 0, 1.0)), RED, "sport_spoiler_wing")
    sp = None
    for s in (-1, 1):
        sp = cyl((-2.1, s * 0.55, 0.8), (-2.1, s * 0.55, 1.0), 0.04, seg=8, bm=sp)
    P(sp, RED, "sport_spoiler_posts")
    tb = hb = None
    for x in (-1.5, 1.5):
        for s in (-1, 1):
            y = s * 0.92
            tb = cyl((x, y - 0.17, 0.34), (x, y + 0.17, 0.34), 0.34, seg=20, bm=tb)
            hb = cyl((x, y + s * 0.17, 0.34), (x, y + s * 0.2, 0.34), 0.2, seg=16, bm=hb)
    P(tb, TIRE, "sport_tires")
    P(hb, RIM, "sport_rims")
    for s in (-1, 1):
        P(box((0.04, 0.5, 0.1), (2.5, s * 0.5, 0.45)), HEAD, "sport_headlight")
    P(box((0.04, 1.0, 0.07), (-2.46, 0, 0.6)), TAIL, "sport_taillight")


def build_tree():
    BARK = MAT("#6b4a2f", 0, 0.9)
    G1 = MAT("#4f9a3a", 0, 0.85)
    G2 = MAT("#5fb247", 0, 0.85)
    P(cyl((0, 0, 0), (0, 0, 3.4), 0.4, 0.28, seg=14), BARK, "tree_trunk")
    blobs = [((0, 0, 5.1), 1.9, G1), ((-1.0, 0.3, 4.3), 1.2, G1), ((1.1, -0.2, 4.4), 1.2, G2),
             ((0.2, -0.7, 5.6), 1.25, G2), ((-0.4, 0.7, 5.7), 1.25, G1)]
    for i, (loc, r, m) in enumerate(blobs):
        P(sph((r, r, r * 0.9), loc, seg=12, rings=7), m, "tree_blob_%d" % i, [SUB])


def build_bench():
    WOOD = MAT("#a8743f", 0, 0.6)
    IRON = MAT("#222222", 0.6, 0.4)
    wb = None
    for y in (-0.3, -0.1, 0.1, 0.3):  # seat slats
        wb = box((3.0, 0.17, 0.05), (0, y, 0.45), bm=wb)
    for z, y in ((0.72, 0.52), (0.95, 0.60)):  # two tilted backrest slats
        wb = box((3.0, 0.12, 0.18), (0, y, z), (-0.25, 0, 0), bm=wb)
    P(wb, WOOD, "bench_slats", [BEV(0.02, 2)])
    ib = None
    for s in (-1, 1):
        x = s * 1.4
        ib = tube([(x, -0.45, 0.02), (x, -0.42, 0.25), (x, -0.25, 0.42), (x, -0.2, 0.45)],
                  [0.04] * 4, seg=8, bm=ib)
        ib = tube([(x, 0.55, 0.02), (x, 0.6, 0.25), (x, 0.52, 0.45), (x, 0.52, 0.85)],
                  [0.04] * 4, seg=8, bm=ib)
        ib = tube([(s * 1.5, 0.5, 0.7), (s * 1.5, 0.1, 0.82), (s * 1.5, -0.4, 0.72)],
                  [0.045] * 3, seg=8, bm=ib)
    P(ib, IRON, "bench_iron")


def build_lamp():
    POLE = MAT("#2f3338", 0.6, 0.4)
    BULB = MAT("#ffd98a", 0, 0.3, "#ffd98a", 4.0)
    SHADE = MAT("#fff2cc", 0, 0.2, "#ffe6a8", 0.8)
    P(cyl((0, 0, 0), (0, 0, 0.3), 0.36, 0.36, seg=24), POLE, "lamp_plinth")
    P(cyl((0, 0, 0.3), (0, 0, 0.9), 0.3, 0.14, seg=20), POLE, "lamp_flare")
    P(cyl((0, 0, 0.9), (0, 0, 6.0), 0.13, 0.10, seg=16), POLE, "lamp_pole")
    arm = [(0, 0, 5.9), (0.05, 0, 6.35), (0.4, 0, 6.6), (0.85, 0, 6.6), (1.0, 0, 6.5)]
    P(tube(arm, [0.1, 0.09, 0.08, 0.07, 0.06], seg=10), POLE, "lamp_arm")
    P(cyl((1.0, 0, 6.0), (1.0, 0, 6.45), 0.26, 0.22, seg=20), SHADE, "lamp_shade")
    P(sph((0.14, 0.14, 0.14), (1.0, 0, 6.22), seg=12, rings=8), BULB, "lamp_bulb")
    P(cyl((1.0, 0, 6.45), (1.0, 0, 6.8), 0.36, 0.02, seg=20), POLE, "lamp_roof")


def build_hydrant():
    RED = MAT("#d62828", 0.1, 0.5)
    CHR = MAT("#9aa0a8", 1.0, 0.25)
    P(cyl((0, 0, 0.1), (0, 0, 0.8), 0.22, 0.22, seg=24), RED, "hyd_body")
    P(cyl((0, 0, 0), (0, 0, 0.1), 0.3, 0.3, seg=24), RED, "hyd_flange")
    P(cut(sph((0.25, 0.25, 0.22), (0, 0, 0.8), seg=24, rings=12), lambda co: co.z < 0.8),
      RED, "hyd_dome")
    P(cyl((0, 0, 1.0), (0, 0, 1.1), 0.13, 0.13, seg=20), RED, "hyd_cap")
    P(sph((0.03, 0.03, 0.03), (0, 0, 1.08), seg=8, rings=4), CHR, "hyd_cap_nut")
    nb = None
    for s in (-1, 1):
        nb = cyl((s * 0.22, 0, 0.55), (s * 0.42, 0, 0.55), 0.07, seg=14, bm=nb)
    P(nb, RED, "hyd_nozzles")
    cb = None
    for s in (-1, 1):
        cb = cyl((s * 0.42, 0, 0.55), (s * 0.46, 0, 0.55), 0.1, seg=14, bm=cb)
    P(cb, CHR, "hyd_nozzle_caps")
    # chain from the cap to the left nozzle, drooping on the front side
    A, B = (0.12, -0.2, 0.98), (0.3, -0.22, 0.62)
    chb = None
    for i in range(9):
        t = i / 8
        x = A[0] + (B[0] - A[0]) * t
        y = A[1] + (B[1] - A[1]) * t
        z = A[2] + (B[2] - A[2]) * t - 0.12 * math.sin(math.pi * t)
        chb = sph((0.024, 0.024, 0.024), (x, y, z), seg=6, rings=4, bm=chb)
    P(chb, CHR, "hyd_chain")


def build_bin():
    GRN = MAT("#2f6b46", 0.2, 0.5)
    DARK = MAT("#222222", 0.3, 0.4)
    P(cyl((0, 0, 0), (0, 0, 1.2), 0.38, 0.34, seg=28), GRN, "bin_body")
    P(cyl((0, 0, 0), (0, 0, 0.12), 0.42, 0.42, seg=28), DARK, "bin_base_ring")
    P(cyl((0, 0, 1.18), (0, 0, 1.25), 0.36, 0.36, seg=28), DARK, "bin_top_ring")
    P(cut(sph((0.4, 0.4, 0.4), (0, 0, 1.2), seg=28, rings=12), lambda co: co.z < 1.2),
      GRN, "bin_lid")
    P(box((0.36, 0.04, 0.05), (0, -0.36, 1.36)), DARK, "bin_slot")


# ================================================================ INTERIOR
def build_sofa():
    FAB = MAT("#2a9d8f", 0, 0.95)
    WOOD = MAT("#6b4a2f", 0, 0.6)
    pb = [BEV(0.12, 3)]
    P(box((5.0, 1.9, 0.5), (0, 0, 0.45)), FAB, "sofa_base", pb)
    for x in (-1.6, 0, 1.6):
        P(box((1.6, 1.6, 0.35), (x, 0.05, 0.875)), FAB, "sofa_seat", pb)
        P(box((1.6, 0.45, 1.2), (x, 0.72, 1.35)), FAB, "sofa_back", pb)
    P(box((5.0, 0.4, 2.0), (0, 0.8, 1.2)), FAB, "sofa_backframe", pb)
    for x in (-2.25, 2.25):
        P(box((0.5, 1.9, 1.0), (x, 0, 1.0)), FAB, "sofa_arm", pb)
    lb = None
    for x in (-2.3, 2.3):
        for y in (-0.75, 0.75):
            lb = cyl((x, y, 0.0), (x, y, 0.18), 0.08, seg=10, bm=lb)
    P(lb, WOOD, "sofa_legs")


def build_bed():
    WOOD = MAT("#2b2420", 0, 0.6)
    WHITE = MAT("#f4f4f2", 0, 0.7)
    PILLOW = MAT("#fafafa", 0, 0.8)
    GOLD = MAT("#d4a53a", 0, 0.7)
    P(box((6.4, 8.6, 0.8), (0, 0, 0.4)), WOOD, "bed_frame", [BEV(0.08, 2)])
    P(box((6.4, 0.4, 3.4), (0, 4.1, 1.7)), WOOD, "bed_headboard", [BEV(0.1, 2)])
    P(box((6.0, 8.0, 1.1), (0, -0.2, 1.35)), WHITE, "bed_mattress", [BEV(0.2, 3)])
    for x in (-1.5, 1.5):
        P(box((2.4, 1.2, 0.5), (x, 2.9, 2.05)), PILLOW, "bed_pillow", [BEV(0.25, 3)])
    P(box((6.3, 3.8, 0.25), (0, -2.4, 2.0)), GOLD, "bed_blanket", [BEV(0.05, 2)])
    P(cyl((-3.15, -0.6, 2.1), (3.15, -0.6, 2.1), 0.24, seg=18), GOLD, "bed_blanket_fold")


def build_fridge():
    WH = MAT("#f2f2f0", 0, 0.3)
    CHR = MAT("#c8ccd2", 1.0, 0.2)
    P(box((2.4, 2.0, 7.2), (0, 0, 3.6)), WH, "fridge_body", [BEV(0.12, 3)])
    P(box((2.36, 0.1, 3.2), (0, -1.05, 5.55)), WH, "fridge_freezer_door", [BEV(0.04, 2)])
    P(box((2.36, 0.1, 3.6), (0, -1.05, 2.05)), WH, "fridge_fridge_door", [BEV(0.04, 2)])
    hb = None
    for z0, z1 in ((4.5, 6.4), (1.0, 3.2)):
        hb = cyl((-0.9, -1.2, z0), (-0.9, -1.2, z1), 0.05, seg=12, bm=hb)
        for z in (z0, z1):
            hb = cyl((-0.9, -1.1, z), (-0.9, -1.18, z), 0.035, seg=8, bm=hb)
    P(hb, CHR, "fridge_handles")


# ================================================================ ANIMALS
def build_cat():
    OR = MAT("#f28c28", 0, 0.7)
    DOR = MAT("#c96a14", 0, 0.7)
    WHT = MAT("#fff7ee", 0, 0.6)
    EYE = MAT("#5fd35f", 0, 0.2)
    PUP = MAT("#0a0a0a", 0, 0.3)
    PINK = MAT("#ff8fa3", 0, 0.5)
    P(cut(sph((0.62, 0.58, 0.75), (0, 0, 0.75), seg=24, rings=14), lambda co: co.z < 0.02),
      OR, "cat_body", [SUB])
    P(sph((0.2, 0.2, 0.42), (0, -0.45, 0.72), seg=16, rings=8), WHT, "cat_chest", [SUB])
    P(sph((0.44, 0.41, 0.40), (0, -0.02, 1.42), seg=24, rings=14), OR, "cat_head", [SUB])
    for s in (-1, 1):
        P(cyl((s * 0.26, 0, 1.6), (s * 0.34, 0, 1.86), 0.16, 0.02, seg=12), OR, "cat_ear")
        P(sph((0.09, 0.04, 0.11), (s * 0.17, -0.38, 1.45), seg=12, rings=8), EYE, "cat_eye")
        P(sph((0.025, 0.02, 0.1), (s * 0.17, -0.41, 1.45), seg=8, rings=6), PUP, "cat_pupil")
        P(sph((0.17, 0.22, 0.12), (s * 0.2, -0.5, 0.12), seg=16, rings=8), OR, "cat_paw", [SUB])
        for z in (0.6, 0.9):  # stripes on the flanks
            P(sph((0.06, 0.14, 0.14), (s * 0.6, -0.1, z), seg=10, rings=6), DOR, "cat_stripe")
    for z, y in ((0.7, 0.45), (1.05, 0.45)):  # stripes on the back
        P(sph((0.3, 0.06, 0.16), (0, y + 0.1, z), seg=10, rings=6), DOR, "cat_back_stripe")
    P(sph((0.05, 0.03, 0.035), (0, -0.43, 1.34), seg=8, rings=6), PINK, "cat_nose")
    tb = tube([(0.45, 0.25, 0.08), (0.62, 0.0, 0.1), (0.6, -0.5, 0.1), (0.25, -0.75, 0.08),
               (-0.25, -0.75, 0.08), (-0.55, -0.55, 0.1)], [0.1] * 6, seg=8)
    P(tb, OR, "cat_tail")


def build_pigeon():
    GREY = MAT("#8d95a3", 0, 0.5)
    IRID = MAT("#4f7f6f", 0.2, 0.3)
    WTIP = MAT("#2a2f38", 0, 0.6)
    ORNG = MAT("#ff8c1a", 0, 0.3)
    BEAK = MAT("#3a3a3a", 0, 0.5)
    PINK = MAT("#ff8fa3", 0, 0.5)
    P(sph((0.26, 0.16, 0.18), (0, 0, 0.25), seg=16, rings=10), GREY, "pigeon_body", [SUB])
    P(sph((0.12, 0.1, 0.14), (0.2, 0, 0.38), seg=12, rings=8), IRID, "pigeon_neck", [SUB])
    P(sph((0.1, 0.1, 0.1), (0.3, 0, 0.44), seg=12, rings=8), GREY, "pigeon_head")
    P(cyl((0.37, 0, 0.43), (0.43, 0, 0.42), 0.035, 0.012, seg=8), BEAK, "pigeon_beak")
    for s in (-1, 1):
        P(sph((0.035, 0.035, 0.035), (0.33, s * 0.07, 0.47), seg=8, rings=6), ORNG, "pigeon_eye")
        P(sph((0.2, 0.05, 0.12), (-0.02, s * 0.15, 0.3), seg=12, rings=8), GREY, "pigeon_wing", [SUB])
        P(sph((0.1, 0.03, 0.05), (-0.2, s * 0.16, 0.28), seg=8, rings=6), WTIP, "pigeon_wingtip")
        P(cyl((0.0, s * 0.05, 0.0), (0.0, s * 0.05, 0.1), 0.015, seg=6), PINK, "pigeon_leg")
    P(box((0.2, 0.12, 0.03), (-0.36, 0, 0.23)), GREY, "pigeon_tail")


# ================================================================ MAIN
MODELS = [
    ("beanie", build_beanie), ("bangs", build_bangs), ("visor", build_visor),
    ("crown", build_crown), ("hair_short", build_hair_short), ("hair_long", build_hair_long),
    ("cap", build_cap),
    ("car", build_car), ("sportscar", build_sportscar), ("tree", build_tree),
    ("bench", build_bench), ("lamp", build_lamp), ("hydrant", build_hydrant), ("bin", build_bin),
    ("sofa", build_sofa), ("bed", build_bed), ("fridge", build_fridge),
    ("cat", build_cat), ("pigeon", build_pigeon),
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
            export(ob, name + ".glb")
            print("MODEL %s.glb dims=%.2fx%.2fx%.2f tris=%d" % (name, d.x, d.y, d.z, tris))
            done += 1
        except Exception as e:  # report and keep going so one bad model does not stop the rest
            print("Error in model %s: %s" % (name, e))
            traceback.print_exc()
    clear_scene()
    print("ALL DONE %d models" % done)


run()
