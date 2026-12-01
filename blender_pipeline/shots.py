"""shots.py — ДЕКЛАРАТИВНЫЙ режиссёрский файл: каждый план описан строкой таблицы SPEC (место, свет, камера, кто в кадре,
лицо, поза, ходьба, ценник, реквизит), движок ниже сам строит кусок мира в зоне кадра, ставит персонажей и кинокамеру.
Запуск (через run_shots.py): blender -b --factory-startup -P shots.py -- <id> still|anim <out_prefix> '<shot_json>'
Кадры Blender = ГЛОБАЛЬНЫЕ кадры ролика (g0..g1). Персонажи смотрят на +Y, камера обычно со стороны +Y."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import render_core as rc  # noqa: E402
import environments as envm  # noqa: E402
import interiors as it  # noqa: E402
import characters as chs  # noqa: E402
import crowd as cr  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINES = json.load(open(os.path.join(ROOT, "src/data/v4_lines.json")))
B = [0 if i == 0 else round(t * 30) for i, t in enumerate(LINES["starts"])]
HEAD_Z = 4.74  # центр головы стоящего R6
_ENV = None


def env():
    global _ENV
    if _ENV is None:
        _ENV = chs.voice_envelope()
    return _ENV


# ───────────────────────────── персонажи ─────────────────────────────
LOOKS = {
    "arthur": {"skin": "#f3cfa9", "shirt": "#6b2659", "pants": "#2e2236", "shoe": "#111111"},
    "dad": {"skin": "#e9b98f", "shirt": "#3b6fb6", "pants": "#3a3a3a", "shoe": "#2b2b2b"},
    "mom": {"skin": "#f6d2b6", "shirt": "#e05a8a", "pants": "#4a3f6b", "shoe": "#2b2b2b"},
    "npc1": {"skin": "#c58c5c", "shirt": "#2e8b57", "pants": "#2f3e5c", "shoe": "#222222"},
    "npc2": {"skin": "#ffd9b8", "shirt": "#f2b632", "pants": "#6b4f2a", "shoe": "#222222"},
}
HAIR = {"arthur": ("hair_short", "#e8c86a"), "dad": ("hair_short", "#4a3428"), "mom": ("granny_bun", "#7a3b1d"),
        "npc1": ("cap", "#d83b3b"), "npc2": ("hair_short", "#2b1d14")}


_TAGS = []


def _face_tag_fix(tag):
    """Запоминаем табличку: после создания камеры ей ставится LOCKED_TRACK «лицом к камере, вертикально»."""
    if tag and tag.get("empty") is not None:
        _TAGS.append(tag["empty"])


def _tags_face_camera(cam):
    for e in _TAGS:
        c = e.constraints.new("LOCKED_TRACK")
        c.target = cam
        c.track_axis = "TRACK_Y"
        c.lock_axis = "LOCK_Z"


def make_cast(c, sh):
    """c — словарь участника. Возвращает (персонаж, ценник)."""
    g0, g1 = sh["g0"], sh["g1"]
    kind = c.get("kind", "hero")
    at = c.get("at", (0, 0))
    if kind == "hero":
        ch = chs.make_hero(c.get("skin", "broke"), loc=(at[0], at[1], c.get("z", 0)))
    else:
        ch = chs.make_r6(kind, LOOKS.get(kind), loc=(at[0], at[1], c.get("z", 0)), scale=c.get("scale", 1.0))
        hn = HAIR.get(kind)
        if hn:
            inst = chs._glb_on_bone(ch, hn[0], "head", (at[0], at[1] + 0.05, HEAD_Z + 0.35), 1.45)
            for o in inst.children_recursive:
                if o.type == "MESH":
                    for i, m in enumerate(o.data.materials):
                        mm = m.copy()
                        nd = mm.node_tree.nodes.get("Principled BSDF") if mm.use_nodes else None
                        if nd:
                            nd.inputs["Base Color"].default_value = (*rc.hexrgb(hn[1]), 1)
                        o.data.materials[i] = mm
        if c.get("donkey"):
            for o in it.donkey_cap((at[0], at[1], HEAD_Z + 0.45), s=1.0):
                chs._attach(o, ch["arm"], "head")
    ch["root"].rotation_euler[2] = math.radians(c.get("rot", 0))
    if c.get("lie"):  # лежит на кровати лицом вверх
        ch["root"].rotation_euler = (-math.pi / 2, 0, math.radians(c.get("rot", 0)))
    # лицо
    face = c.get("face", "npc" if kind != "hero" else "tired")
    track = [(g0, face)] if isinstance(face, str) else [(g0 + lf, e) for lf, e in face]
    chs.set_face_track(ch, track)
    if kind == "hero":
        chs.apply_blink_and_lipsync(ch, g0, g1, env())
    # поза / ходьба
    if c.get("walk"):
        x0, y0, dx, dy, sp = c["walk"]
        chs.walk_cycle(ch, g0, g1, sp, (x0, y0), (dx, dy))
    ps = c.get("pose")
    if ps:
        for lf, p in ([(0, ps)] if isinstance(ps, str) else ps):
            chs.pose(ch, g0 + lf, p)
    for lf, a in c.get("squash", []):
        chs.squash(ch, g0 + lf, a)
    # ценник
    tag = None
    if c.get("tag"):
        tag = chs.price_tag((at[0], at[1] - 1.5, c.get("z", 0) + 3.2) if c.get("lie") else ch, c["tag"][0], c["tag"][1])
        _face_tag_fix(tag)
        if c.get("retag"):
            lf, txt, st = c["retag"]
            tag = chs.retag(tag, g0 + lf, txt, st)
            _face_tag_fix(tag)
        if c.get("blink_tag"):
            chs.blink_tag(tag, g0, g1, 12)
    return ch, tag


# ───────────────────────────── камера ─────────────────────────────
def cam_keys(spec, sh):
    """spec = (kind, target(x,y[,z]), yaw_deg, move[, opts]); kind: wide|medium|close|xclose|low|high|insert."""
    kind, tgt, yaw, move = spec[:4]
    o = spec[4] if len(spec) > 4 else {}
    g0, g1 = sh["g0"], sh["g1"]
    if kind == "insert":  # явная позиция/взгляд
        p0, p1, l = o["pos"], o.get("pos1", o["pos"]), o["look"]
        return [(g0, p0, l), (g1, p1, o.get("look1", l))]
    tz = tgt[2] if len(tgt) > 2 else {"wide": 3.6, "medium": 3.8, "close": HEAD_Z, "xclose": HEAD_Z, "low": 4.4, "high": 2.0}[kind]
    d = o.get("dist", {"wide": 30.0, "medium": rc.safe_dist(), "close": 6.8, "xclose": 4.0, "low": 16.0, "high": 15.0}[kind])
    h = o.get("h", {"wide": 9.0, "medium": 5.2, "close": HEAD_Z + 0.6, "xclose": HEAD_Z + 0.3, "low": 1.2, "high": 17.0}[kind])
    T = (tgt[0], tgt[1], tz)

    def at(yaw_d, dd, hh):
        a = math.radians(yaw_d)
        return (T[0] + math.sin(a) * dd, T[1] + math.cos(a) * dd, hh)

    if move == "pull_out":
        p0, p1 = at(yaw, d * 0.94, h), at(yaw, d, h)
    elif move == "orbit":
        p0, p1 = at(yaw - 8, d, h), at(yaw + 8, d * 0.96, h)
    elif move == "crane":
        p0, p1 = at(yaw, d, h + 7), at(yaw, d * 0.95, h)
    else:  # push_in
        p0, p1 = at(yaw, d, h), at(yaw, d * 0.94, h)
    l1 = o.get("look1", T)
    return [(g0, p0, T), (g1, p1, l1)]


# ───────────────────────────── окружение ─────────────────────────────
def build_loc(name, area, cam, sh, s):
    night = s.get("light") in ("night", "alley_night")
    if name == "street":
        envm.street(area, cam, night=night, seed=sh["line"] + 1)
    elif name == "living_room":
        it.living_room(area, cam)
    elif name == "shop":
        it.shop_window(area, cam)
    elif name == "plaza":
        it.plaza(area, cam)
    elif name == "alley":
        it.alley(area, cam, night=s.get("light") == "alley")
    elif name == "classroom":
        it.classroom(area, cam)
    elif name == "penthouse":
        it.penthouse(area, cam, night=night, bolt=0.0)
    elif name == "door":
        it.entrance_door(area, cam, knock=0.0)
    elif name == "void":
        pass


def lights(s):
    L = s.get("light", "day")
    if L == "day":
        rc.world_day(sun_elev=28, sun_rot=210)
    elif L == "sunset":
        rc.world_day(sun_elev=9, sun_rot=245, strength=0.9)
    elif L == "alley":
        rc.world_night(fog=0.006)
        rc.add_point((3, 4, 7), "#ff4fd8", 900, 0.6)
        rc.add_point((-4, -3, 6), "#F59E0B", 700, 0.6)
        rc.add_area((0, 14, 9), (math.radians(65), 0, 0), 10, "#c9b8ff", 2200, "fill")
    elif L == "night":
        rc.world_night(fog=0.008)
        rc.add_area((0, 14, 10), (math.radians(65), 0, 0), 12, "#8fa8ff", 2600, "fill")
        rc.add_point((2, 6, 5), "#F59E0B", 500, 1.0, "warm")
    elif L == "black":
        w = bpy.data.worlds.new("Black")
        bpy.context.scene.world = w


# ───────────────────────────── реквизит ─────────────────────────────
def props(s, sh, cast):
    g0, g1 = sh["g0"], sh["g1"]
    for p in s.get("props", []):
        k = p[0]
        if k == "glb":
            rc.glb(p[1], p[2], rot_z=math.radians(p[3] if len(p) > 3 else 0), scale=p[4] if len(p) > 4 else 1.0)
        elif k == "books":  # шатающаяся башня учебников на руках
            ch = cast[p[1]][0]
            cols = ["#d83b3b", "#3f8fe0", "#4dbb6b", "#f2b632", "#a463d6"]
            objs = []
            for i, col in enumerate(cols):
                o = rc.box("book", (1.9, 1.4, 0.42), (ch["root"].location.x, ch["root"].location.y + 1.3, 2.0 + i * 0.4),
                           rc.mat_plastic(col), bevel=0.03, rot=(0, 0, 0.12 * ((i % 3) - 1)))
                chs._attach(o, ch["arm"], "torso")
                objs.append(o)
            chs.secondary_wobble(objs, g0, g1, amp_deg=7, period=18, decay=200)
        elif k == "bill":  # мятый доллар в поднятой руке
            o = rc.box("bill", (0.9, 0.05, 0.42), p[1], rc.mat_plastic("#9fd88a", rough=0.8), bevel=0.02, rot=(0.3, 0.4, 0.2))
        elif k == "phone":  # телефон с зелёной кнопкой и импульсом света
            rc.box("phone", (1.0, 0.12, 1.9), p[1], rc.mat_plastic("#16181d", rough=0.3, metal=0.4), bevel=0.06)
            btn = rc.box("btn", (0.6, 0.05, 0.3), (p[1][0], p[1][1] + 0.08, p[1][2] - 0.3), rc.mat_emission("#36E27A", 2.0), bevel=0.02)
            lt = rc.add_point((p[1][0], p[1][1] + 1.2, p[1][2]), "#36E27A", 0)
            for lf, e in ((0, 0), (8, 2500), (20, 300)):
                lt.data.energy = e
                lt.data.keyframe_insert("energy", frame=g0 + lf)
        elif k == "terminal":  # терминал: искры и чёрный дым
            x, y, z = p[1]
            rc.box("terminal", (0.8, 0.3, 1.3), (x, y, z), rc.mat_plastic("#22252c", rough=0.4), bevel=0.06)
            rc.box("term_scr", (0.6, 0.05, 0.5), (x, y + 0.17, z + 0.25), rc.mat_emission("#ff3b48", 3.0), bevel=0.0)
            for i in range(10):
                a = i * 0.63
                sp = rc.box("spark", (0.08, 0.08, 0.08), (x, y + 0.2, z + 0.3), rc.mat_emission("#ffd34f", 8), bevel=0.0)
                sp.keyframe_insert("location", frame=g0 + p[2])
                sp.location = (x + math.cos(a) * 1.6, y + 0.8 + (i % 3) * 0.3, z + 0.3 + math.sin(a) * 1.4)
                sp.keyframe_insert("location", frame=g0 + p[2] + 10)
            for i in range(6):
                sm = rc.cyl("smoke", 0.35, 0.7, (x, y, z + 0.8), rc.mat_plastic("#1b1b1f", rough=1.0), verts=12)
                sm.scale = (0.3, 0.3, 0.3)
                sm.keyframe_insert("scale", frame=g0 + p[2] + i * 3)
                sm.keyframe_insert("location", frame=g0 + p[2] + i * 3)
                sm.scale = (2.2, 2.2, 1.6)
                sm.location = (x + (i - 3) * 0.3, y, z + 3.5 + i * 0.4)
                sm.keyframe_insert("scale", frame=g0 + p[2] + i * 3 + 30)
                sm.keyframe_insert("location", frame=g0 + p[2] + i * 3 + 30)
        elif k == "mop":  # швабра в правой руке
            ch = cast[p[1]][0]
            st = rc.cyl("mop_stick", 0.08, 4.2, (ch["root"].location.x - 1.6, ch["root"].location.y + 1.0, 3.0), rc.mat_plastic("#c58a4b"), verts=10, rot=(0.5, 0, 0))
            hd = rc.box("mop_head", (1.2, 0.5, 0.4), (ch["root"].location.x - 1.6, ch["root"].location.y + 2.0, 1.1), rc.mat_plastic("#5fb7e8", rough=0.9), bevel=0.05)
            for o in (st, hd):
                chs._attach(o, ch["arm"], "shoulder.R")
        elif k == "pigeons":
            cx, cy, n = p[1], p[2], p[3]
            for i in range(n):
                a = i * 2.4
                r = 3 + (i % 4)
                o = rc.glb("pigeon", (cx + math.cos(a) * r, cy + math.sin(a) * r * 0.5, 0 if i % 2 else 3 + (i % 3)), rot_z=a)
                if i % 2 == 0:
                    o.keyframe_insert("location", frame=g0)
                    o.location.z += 2
                    o.location.x += 3
                    o.keyframe_insert("location", frame=g1)
        elif k == "eyes":  # пары красных глаз в тени
            x, y, z, lf = p[1], p[2], p[3], p[4]
            for dx in (-0.35, 0.35):
                e = rc.box("eye", (0.32, 0.05, 0.12), (x + dx, y, z), rc.mat_emission("#ff1020", 0.0), bevel=0.0)
                nd = e.data.materials[0].node_tree.nodes["Emission"]
                nd.inputs["Strength"].default_value = 0
                nd.inputs["Strength"].keyframe_insert("default_value", frame=g0 + lf)
                nd.inputs["Strength"].default_value = 12
                nd.inputs["Strength"].keyframe_insert("default_value", frame=g0 + lf + 12)
            rc.add_point((x, y + 1.0, z), "#ff1020", 120, 0.3)
        elif k == "briefcase":
            x, y, slide, op = p[1], p[2], p[3], p[4]
            objs = it.briefcase((x, y, 0), open=op)
            rc.add_point((x + 1.2, y + 2.5, 3.0), "#F59E0B", 1600, 0.5, "case_light")
            rc.add_area((x, y + 4, 5), (math.radians(50), 0, 0), 4, "#fff1d6", 900, "case_soft")
            root = objs[0] if objs else None
            if slide and root is not None:
                for o in objs:
                    if o.parent is None:
                        o.location.y -= slide
                        o.keyframe_insert("location", frame=g0)
                        o.location.y += slide
                        o.keyframe_insert("location", frame=g0 + 24)
        elif k == "flash":  # вспышка смены скина
            col, lf = p[1], p[2]
            lt = rc.add_point((0, 3, 5), col, 0, 2.0)
            for f, e in ((lf - 1, 0), (lf, 25000), (lf + 10, 0)):
                lt.data.energy = e
                lt.data.keyframe_insert("energy", frame=g0 + f)
        elif k == "bolt":  # молния за окном
            for lf in p[1]:
                lt = rc.add_area((0, -14, 12), (math.radians(90), 0, 0), 30, "#dfe8ff", 0)
                for f, e in ((lf - 1, 0), (lf, 60000), (lf + 4, 0)):
                    lt.data.energy = e
                    lt.data.keyframe_insert("energy", frame=g0 + f)
        elif k == "knock":  # тряска двери: двигаем все объекты двери (по имени)
            for o in bpy.data.objects:
                if "door" in o.name.lower() and o.type == "MESH":
                    base = o.location.y
                    for lf in p[1]:
                        o.location.y = base
                        o.keyframe_insert("location", frame=g0 + lf - 1)
                        o.location.y = base + 0.25
                        o.keyframe_insert("location", frame=g0 + lf)
                        o.location.y = base
                        o.keyframe_insert("location", frame=g0 + lf + 4)


# ───────────────────────────── таблица планов ─────────────────────────────
H = "hero"
BRK, HST, BOSS = "broke", "hustle", "boss"
T1, TOWN_A, TSELF, TBIL, TSOLD = ("$1", "red"), ("ВЛАДЕЛЕЦ: АРТУР", "red"), ("ВЛАДЕЛЕЦ: САМ СЕБЕ", "cyan"), ("$1,000,000,000", "gold"), ("ПРОДАНО!", "red")


def hero(skin=BRK, at=(0, 0), face="tired", tag=T1, **kw):
    return dict(kind=H, skin=skin, at=at, face=face, tag=tag, **kw)


SPEC = {
    # 0 — улица: в этом городе у каждого над головой цена; толпа смеётся над $1
    "0_0": dict(loc="street", cam=("wide", (0, 0), 32, "crane"), cast=[hero(walk=(-7, 0, 1, 0, 1.6), face="tired")], crowd="laugh"),
    "0_1": dict(loc="street", cam=("medium", (0, 0), -28, "push_in"), cast=[hero(face="tired")], crowd="laugh", rack=[(0, 22.0), (30, 18.0)]),
    "0_2": dict(loc="street", cam=("medium", (0, 0), 20, "orbit"), cast=[
        dict(kind="npc1", at=(-1.9, 0), rot=-90, face="smug", pose="point", tag=("$74,500", "green")),
        dict(kind="npc2", at=(1.9, 0), rot=90, face=[(0, "npc"), (18, "surprised")], tag=("$19,000", "green"), retag=(18, "ВЛАДЕЛЕЦ: ТОМ", "grey"))]),
    "0_3": dict(loc="street", cam=("close", (-1.9, 0), 40, "push_in"), cast=[dict(kind="npc1", at=(-1.9, 0), rot=-60, face="smug", pose="hold_phone")]),
    "0_4": dict(loc="street", cam=("wide", (0, 0), -30, "push_in"), cast=[hero(walk=(-4, 0, 1, 0, 1.5), face="cry")], crowd="laugh"),
    # 1 — гостиная: батя $50k, мама $100k, кот $3k на холодильнике
    "1_0": dict(loc="living_room", cam=("medium", (-3, 0), -10, "push_in"), cast=[dict(kind="dad", at=(-3, 0), face="happy", pose="wave", tag=("$50,000", "green"))]),
    "1_1": dict(loc="living_room", cam=("medium", (3, 0), 12, "push_in"), cast=[dict(kind="mom", at=(3, 0), face="laugh", tag=("$100,000", "green")),
                                                                               dict(kind="dad", at=(-3, 0), face="happy", tag=("$50,000", "green"))]),
    "1_2": dict(loc="living_room", cam=("insert", None, 0, "push_in", {"pos": (3.5, 15, 6.5), "pos1": (4.2, 13.6, 6.8), "look": (9.0, -0.5, 7.8)}),
                cast=[], tags=[((9.4, -0.5, 9.6), "$3,000", "green")], focus=(9.4, -0.5, 8.0)),
    "1_3": dict(loc="living_room", cam=("insert", None, 0, "push_in", {"pos": (6.8, 8.0, 9.0), "pos1": (7.2, 7.0, 8.9), "look": (9.4, -0.5, 8.2)}),
                cast=[], tags=[((9.4, -0.5, 9.6), "$3,000", "green")], focus=(9.4, -0.5, 8.0)),
    "1_4": dict(loc="living_room", cam=("insert", None, 0, "orbit", {"pos": (2.5, 12, 7.0), "pos1": (5.0, 12.5, 7.2), "look": (9.4, -0.5, 7.0)}),
                cast=[], tags=[((9.4, -0.5, 9.6), "$3,000", "green")], focus=(9.4, -0.5, 7.0)),
    "1_5": dict(loc="living_room", cam=("wide", (3, 0), -6, "pull_out", {"dist": 24}), cast=[
        dict(kind="dad", at=(-3, 0), face="surprised", tag=("$50,000", "green")), dict(kind="mom", at=(3, 0), face="surprised", tag=("$100,000", "green"))],
        tags=[((9.4, -0.5, 9.6), "$3,000", "green")]),
    # 2 — витрина «СУХАРИКИ $0.99»
    "2_0": dict(loc="shop", cam=("close", (0, 4), 0, "push_in"), cast=[hero(at=(0, 4), face="tired")]),
    "2_1": dict(loc="shop", cam=("medium", (0, 4), 18, "push_in"), cast=[hero(at=(0, 4), face="cry")]),
    "2_2": dict(loc="shop", cam=("insert", None, 0, "push_in", {"pos": (-2.0, 12, 6.0), "pos1": (-1.6, 10.5, 5.6), "look": (0, 0.2, 5.5)}),
                cast=[hero(at=(0, 4), face="cry")], rack=[(0, 11.0), (20, 7.0)]),
    # 3 — дорога в школу, мажор Артур и башня учебников
    "3_0": dict(loc="street", cam=("medium", (2, 0), -40, "push_in"), cast=[hero(walk=(-3, 0, 1, 0, 1.4), face="tired")], crowd="laugh"),
    "3_1": dict(loc="street", cam=("low", (0, 0), 15, "push_in"), cast=[dict(kind="arthur", at=(0, 0), face="smug", tag=("$500,000", "gold"))]),
    "3_2": dict(loc="street", cam=("medium", (0, 0), 25, "orbit"), cast=[
        dict(kind="arthur", at=(2.2, 0), rot=-90, face="laugh", pose="point", tag=("$500,000", "gold")),
        hero(at=(-2.0, 0), rot=60, face="panic", pose="carry", tag=TOWN_A)], props=[("books", 1)]),
    "3_3": dict(loc="street", cam=("medium", (1, 0), -35, "push_in"), cast=[hero(walk=(-3, 0, 1, 0, 1.2), face="panic", pose="carry", tag=TOWN_A)],
                props=[("books", 0)], crowd="laugh"),
    "3_4": dict(loc="street", cam=("close", (0, 0), 10, "push_in"), cast=[hero(face="panic", pose="carry", tag=TOWN_A)], props=[("books", 0)]),
    "3_5": dict(loc="street", cam=("close", (0, 0), -15, "push_in"), cast=[dict(kind="arthur", at=(0, 0), face="laugh", tag=("$500,000", "gold"))]),
    # 4 — площадь: мусорный бак, автомат с кормом, швабра против голубей
    "4_0": dict(loc="plaza", cam=("medium", (0, 1), 25, "push_in"), cast=[hero(at=(0, 1), face="panic", pose="kneel")], props=[("glb", "bin", (0.6, 2.6, 0))]),
    "4_1": dict(loc="plaza", cam=("insert", None, 0, "push_in", {"pos": (5.0, 6.0, 4.2), "pos1": (4.8, 5.0, 4.0), "look": (4.0, -2.0, 3.6)}), cast=[]),
    "4_2": dict(loc="plaza", cam=("medium", (1.5, 0), 12, "push_in"), cast=[hero(at=(0, 1), face="shocked", tag=T1, retag=(8, "ВЛАДЕЛЕЦ: АВТОМАТ", "red"))]),
    "4_3": dict(loc="plaza", cam=("wide", (0, 1), -20, "orbit", {"dist": 24}), cast=[hero(at=(0, 1), face="angry", pose="wave", tag=("ВЛАДЕЛЕЦ: АВТОМАТ", "red"))],
                props=[("mop", 0), ("pigeons", 0, 1, 14)]),
    "4_4": dict(loc="plaza", cam=("close", (0, 1), 20, "push_in"), cast=[hero(at=(0, 1), face="angry", pose="wave", tag=("ВЛАДЕЛЕЦ: АВТОМАТ", "red"))],
                props=[("mop", 0), ("pigeons", 0, 1, 10)]),
    # 5 — переулок, правила в телефоне (экран рисует Remotion поверх размытого фона)
    "5_0": dict(loc="alley", light="alley", cam=("medium", (0, 0), 15, "push_in", {"dist": 11}), cast=[hero(face="scheming", pose="hold_phone")]),
    "5_1": dict(loc="alley", light="alley", cam=("close", (0, 0), -10, "push_in"), cast=[hero(face="scheming", pose="hold_phone")]),
    "5_2": dict(loc="alley", light="alley", cam=("insert", None, 0, "push_in", {"pos": (0, 10, 4), "pos1": (0, 9, 4), "look": (0, -8, 4)}), cast=[], fstop=1.2, focus=(0, 9.5, 4)),
    "5_3": dict(loc="alley", light="alley", cam=("insert", None, 0, "push_in", {"pos": (0.5, 9, 4.2), "pos1": (0.3, 8, 4.1), "look": (0, -8, 4)}), cast=[], fstop=1.2, focus=(0, 8.5, 4)),
    "5_4": dict(loc="alley", light="alley", cam=("insert", None, 0, "push_in", {"pos": (-0.5, 8, 4.4), "pos1": (-0.3, 7, 4.3), "look": (0, -8, 4)}), cast=[], fstop=1.2, focus=(0, 7.5, 4)),
    # 6 — ценник $1, мятый бакс из кармана
    "6_0": dict(loc="alley", light="alley", cam=("low", (0, 0), 10, "push_in", {"dist": 11}), cast=[hero(face="tired")], rack=[(0, 10.0), (30, 10.6)]),
    "6_1": dict(loc="alley", light="alley", cam=("medium", (0, 0), -25, "push_in", {"dist": 11}), cast=[hero(face="surprised", pose="lean_forward")]),
    "6_2": dict(loc="alley", light="alley", cam=("insert", None, 0, "push_in", {"pos": (-0.8, 3.6, 5.6), "pos1": (-0.8, 3.1, 5.6), "look": (-1.2, 1.4, 5.6)}),
                cast=[hero(face="scheming", pose="wave")], props=[("bill", (-1.5, 1.2, 6.2))]),
    "6_3": dict(loc="alley", light="alley", cam=("xclose", (0, 0), 8, "push_in"), cast=[hero(face="scheming")]),
    # 7 — «Пик!» — нажатие кнопки покупки
    "7_0": dict(loc="alley", light="alley", cam=("insert", None, 0, "push_in", {"pos": (0.3, 4.0, 4.6), "pos1": (0.3, 3.4, 4.6), "look": (0, 1.2, 4.2)}),
                cast=[hero(face="happy", pose="hold_phone")], props=[("phone", (0, 1.4, 4.3))]),
    "7_1": dict(loc="alley", light="alley", cam=("close", (0, 0), 0, "push_in"), cast=[hero(face="happy", pose="hold_phone")], props=[("phone", (0.6, 1.4, 4.3))]),
    # 8 — бирюзовая вспышка → бомбер, «Владелец: сам себе»
    "8_0": dict(loc="street", light="sunset", cam=("medium", (0, 0), 15, "push_in"), cast=[hero(skin=HST, face="happy", pose="cheer", tag=TOWN_A, squash=[(12, 0.25)])],
                props=[("flash", "#00F0FF", 12)], crowd="shock"),
    "8_1": dict(loc="street", light="sunset", cam=("low", (0, 0), -20, "crane"), cast=[hero(skin=HST, face="smug", tag=TOWN_A)], crowd="shock"),
    "8_2": dict(loc="street", light="sunset", cam=("insert", None, 0, "push_in", {"pos": (0, 7.0, 7.6), "pos1": (0, 6.2, 7.5), "look": (0, 0, 7.3)}),
                cast=[hero(skin=HST, face="smug", tag=TOWN_A, retag=(1566 + 145 - 1566 - 85, "ВЛАДЕЛЕЦ: САМ СЕБЕ", "cyan"))]),
    "8_3": dict(loc="street", light="sunset", cam=("medium", (0, 0), -15, "push_in"), cast=[hero(skin=HST, face="laugh", pose="cheer", tag=TSELF)], crowd="shock"),
    # 9 — телефон: ползунок цены (UI — в Remotion поверх размытого фона)
    "9_0": dict(loc="street", light="sunset", cam=("medium", (0, 0), 20, "push_in"), cast=[hero(skin=HST, face="scheming", pose="hold_phone", tag=TSELF)], crowd="shock"),
    "9_1": dict(loc="street", light="sunset", cam=("insert", None, 0, "push_in", {"pos": (0, 9, 4.5), "pos1": (0, 8, 4.5), "look": (0, -20, 6)}), cast=[], fstop=1.2, focus=(0, 8.5, 4.5)),
    "9_2": dict(loc="street", light="sunset", cam=("insert", None, 0, "push_in", {"pos": (1, 8, 4.6), "pos1": (1, 7, 4.6), "look": (0, -20, 6)}), cast=[], fstop=1.2, focus=(1, 7.5, 4.6)),
    # 10 — Артур с терминалом: дым и искры
    "10_0": dict(loc="street", cam=("medium", (1, 0), -30, "push_in"), cast=[
        dict(kind="arthur", walk=(7, 0, -1, 0, 1.4), face="smug", tag=("$500,000", "gold")), hero(skin=HST, at=(-2.0, 0), rot=70, face="smug", tag=TBIL)], crowd="shock"),
    "10_1": dict(loc="street", cam=("medium", (0, 0), 0, "orbit"), cast=[
        dict(kind="arthur", at=(2.0, 0), rot=-90, face="smug", pose="point", tag=("$500,000", "gold")), hero(skin=HST, at=(-2.0, 0), rot=90, face="smug", tag=TBIL)],
        props=[("terminal", (0.4, 0, 3.7), 999)]),
    "10_2": dict(loc="street", cam=("insert", None, 0, "push_in", {"pos": (0.4, 4.2, 4.0), "pos1": (0.4, 3.5, 3.9), "look": (0.4, 0, 3.8)}), cast=[],
                 props=[("terminal", (0.4, 0, 3.7), 10)]),
    "10_3": dict(loc="street", cam=("close", (2.0, 0), -20, "push_in"), cast=[dict(kind="arthur", at=(2.0, 0), rot=-60, face="shocked", tag=("$500,000", "gold"))]),
    "10_4": dict(loc="street", cam=("medium", (-2, 0), 15, "push_in"), cast=[hero(skin=HST, at=(-2, 0), face="smug", tag=TBIL)], crowd="shock"),
    # 11 — ценник Артура $5, покупка, класс и ослиный колпак
    "11_0": dict(loc="street", cam=("medium", (0, 0), 25, "push_in"), cast=[
        hero(skin=HST, at=(-2.0, 0), rot=90, face="scheming", tag=TBIL), dict(kind="arthur", at=(2.0, 0), rot=-90, face="surprised", tag=("$5", "grey"))],
        rack=[(0, 18.0), (20, 20.0)]),
    "11_1": dict(loc="street", cam=("close", (2.0, 0), -10, "push_in"), cast=[dict(kind="arthur", at=(2.0, 0), face="cry", tag=("$5", "grey"), blink_tag=True)]),
    "11_2": dict(loc="street", cam=("medium", (0, 0), 0, "orbit"), cast=[
        hero(skin=HST, at=(-2.0, 0), rot=90, face="smug", pose="hold_phone", tag=TBIL), dict(kind="arthur", at=(2.0, 0), rot=-90, face="cry", tag=("$5", "grey"), retag=(10, "ВЛАДЕЛЕЦ: ОН", "grey"))]),
    "11_3": dict(loc="classroom", cam=("medium", (0, -1), 150, "push_in", {"dist": 12, "h": 7.5}), cast=[dict(kind="arthur", at=(0, -1), rot=180, face="cry", pose="sit", z=-0.6, donkey=True)],
                 room_crowd=[(-4, 1.2, 180), (4, 1.2, 180), (-4, 3.8, 180), (4, 3.8, 180)]),
    "11_4": dict(loc="classroom", cam=("close", (0, -1, 3.4), 180, "push_in"), cast=[dict(kind="arthur", at=(0, -1), rot=180, face="cry", pose="sit", z=-0.6, donkey=True)]),
    "11_5": dict(loc="classroom", cam=("medium", (1.5, 0), 160, "push_in", {"dist": 15}), cast=[
        hero(skin=HST, at=(3, 1.5), rot=200, face="smug", tag=TBIL), dict(kind="arthur", at=(0, -1), rot=180, face="cry", pose="sit", z=-0.6, donkey=True)],
        room_crowd=[(-4, 1.2, 180), (-4, 3.8, 180), (4, 3.8, 180)]),
    # 12 — золотой костюм, пентхаус, сон миллиардером
    "12_0": dict(loc="street", light="sunset", cam=("medium", (0, 0), 10, "push_in"), cast=[hero(skin=HST, face="smug", pose="cheer", tag=TBIL)], crowd="shock"),
    "12_1": dict(loc="street", light="sunset", cam=("low", (0, 0), -15, "crane"), cast=[hero(skin=BOSS, face="rich_eyes", pose="cheer", tag=TBIL, squash=[(2, 0.25)])],
                 props=[("flash", "#FFC93C", 2)], crowd="shock"),
    "12_2": dict(loc="penthouse", cam=("wide", (2, 1), 15, "pull_out", {"dist": 22}), cast=[hero(skin=BOSS, walk=(5, 2, -1, 0, 1.2), face="happy", tag=TBIL)]),
    "12_3": dict(loc="penthouse", cam=("high", (-6, -1), 20, "push_in", {"dist": 9, "h": 15}), cast=[hero(skin=BOSS, at=(-6, 0.5), z=it.BED_TOP + 0.6, lie=True, face="happy", tag=TBIL)]),
    # 13 — полночь, молния, «ПРОДАНО!»
    "13_0": dict(loc="penthouse", light="night", cam=("high", (-6, -1), -15, "push_in", {"dist": 9, "h": 15}),
                 cast=[hero(skin=BOSS, at=(-6, 0.5), z=it.BED_TOP + 0.6, lie=True, face="tired", tag=TBIL)], props=[("bolt", [14, 40])]),
    "13_1": dict(loc="penthouse", light="night", cam=("insert", None, 0, "push_in", {"pos": (-6, 6.5, 8.0), "pos1": (-6, 5.5, 7.8), "look": (-6, -1.0, 7.1)}),
                 cast=[hero(skin=BOSS, at=(-6, 0.5), z=it.BED_TOP + 0.6, lie=True, face="shocked", tag=TSOLD)], props=[("bolt", [10])]),
    "13_2": dict(loc="penthouse", light="night", cam=("medium", (-6, -1), 15, "push_in", {"dist": 15}),
                 cast=[hero(skin=BOSS, at=(-6, -1), z=it.BED_TOP - 1.0, face="shocked", pose="sit", tag=TSOLD, blink_tag=True)], props=[("bolt", [6])]),
    # 14 — три удара в дверь, кейс с миллиардом
    "14_0": dict(loc="door", light="night", focus=(0, 0, 4), cam=("insert", None, 0, "push_in", {"pos": (0, 13, 4.2), "pos1": (0, 12, 4.2), "look": (0, 0, 4.2)}), cast=[],
                 props=[("knock", [3, 9, 15])]),
    "14_1": dict(loc="door", light="night", cam=("close", (0, 5), 180, "push_in"), cast=[hero(skin=BOSS, at=(0, 5), rot=180, face="panic", tag=TSOLD, blink_tag=True)]),
    "14_2": dict(loc="door", light="night", focus=(0, 2.2, 0.5), cam=("insert", None, 0, "push_in", {"pos": (1.5, 7.5, 0.8), "pos1": (1.2, 6.8, 0.7), "look": (0, 1.5, 0.4)}), cast=[],
                 props=[("briefcase", 0, 2.2, 2.0, 0.0)]),
    "14_3": dict(loc="door", light="night", focus=(0, 2.2, 0.5), cam=("insert", None, 0, "push_in", {"pos": (0.8, 5.2, 2.2), "pos1": (0.6, 4.6, 2.1), "look": (0, 2.2, 0.5)}), cast=[],
                 props=[("briefcase", 0, 2.2, 0, 0.0)], tags=[((0, 2.2, 2.0), "$1,000,000,000", "gold")]),
    "14_4": dict(loc="door", light="night", focus=(0, 2.2, 0.5), cam=("insert", None, 0, "push_in", {"pos": (0.8, 5.0, 2.6), "pos1": (0.6, 4.4, 2.5), "look": (0, 2.2, 0.6)}), cast=[],
                 props=[("briefcase", 0, 2.2, 0, 1.0)]),
    # 15 — сверхкрупный шок, красные глаза во тьме
    "15_0": dict(loc="door", light="night", cam=("xclose", (0, 5), 0, "push_in"), cast=[hero(skin=BOSS, at=(0, 5), face="shocked", tag=TSOLD)]),
    "15_1": dict(loc="door", light="night", cam=("close", (0, 5), 15, "push_in", {"dist": 8}), cast=[hero(skin=BOSS, at=(0, 5), face="shocked", tag=TSOLD)],
                 props=[("eyes", -1.4, 0.8, 4.9, 6), ("eyes", 1.6, 0.6, 5.2, 14)]),
    "15_2": dict(loc="door", light="night", cam=("xclose", (0, 5), -8, "push_in", {"dist": 4.6}), cast=[hero(skin=BOSS, at=(0, 5), face="shocked", tag=TSOLD)],
                 props=[("eyes", -1.4, 0.8, 4.9, 0), ("eyes", 1.6, 0.6, 5.2, 0)]),
    "15_3": dict(loc="door", light="night", cam=("insert", None, 0, "push_in", {"pos": (0, 4.5, 5.0), "pos1": (0, 3.6, 5.0), "look": (0, 0.7, 5.0)}), cast=[],
                 props=[("eyes", -1.4, 0.8, 4.9, 0), ("eyes", 1.6, 0.6, 5.2, 0)], fstop=2.0),
    "15_4": dict(loc="void", light="black", cam=("insert", None, 0, "push_in", {"pos": (0, 10, 4), "look": (0, 0, 4)}), cast=[]),
}


# ───────────────────────────── сборка плана ─────────────────────────────
def build(sid, sh):
    s = SPEC[sid]
    lights(s)
    keys = cam_keys(s["cam"], sh)
    p0, p1, look = keys[0][1], keys[-1][1], keys[0][2]
    area = rc.merge_areas(rc.frame_area(p0, look, depth=70), rc.frame_area(p1, keys[-1][2], depth=70))
    build_loc(s["loc"], area, p0, sh, s)
    cast = [make_cast(c, sh) for c in s.get("cast", [])]
    for loc, txt, st in s.get("tags", []):
        _face_tag_fix(chs.price_tag(loc, txt, st))
    if s.get("crowd") and s["loc"] == "street":
        hx = cast[0][0]["root"].location.x if cast else 0.0
        cr.unique_crowd(14, area=(look[0] - 26, look[0] + 26, -6.0, -1.8), f0=sh["g0"], f1=sh["g1"], mood=s["crowd"], seed=sh["line"] * 7 + sh["k"],
                        lanes=[(-2.6, 1), (-4.0, -1), (-5.4, 1)], hero_x=hx)
    if s.get("room_crowd"):
        cr.crowd_in_room(s["room_crowd"], f0=sh["g0"], f1=sh["g1"], mood="laugh", seed=sh["line"] * 7 + sh["k"])
    props(s, sh, cast)
    # фокус
    fo = s.get("focus")
    if fo is None and cast:
        fo = (cast[0][0]["root"].location.x, cast[0][0]["root"].location.y, HEAD_Z)
    focus_obj = None
    if fo is not None:
        focus_obj = rc.link(bpy.data.objects.new("focus", None))
        focus_obj.location = fo
        if cast and s.get("focus") is None:  # фокус едет вместе с героем
            focus_obj.parent = cast[0][0]["root"]
            focus_obj.location = (0, 0, HEAD_Z)
    cam, _ = rc.camera_rig("Cam", keys, focus_obj=focus_obj, fstop=s.get("fstop", 2.8))
    _tags_face_camera(cam)
    if s.get("rack"):
        rc.rack_focus(cam, [(sh["g0"] + lf, dist) for lf, dist in s["rack"]])


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    sid, mode, prefix, sh = a[0], a[1], a[2], json.loads(a[3])
    rc.reset()
    it.reset_cache()
    rc.setup_render(fast=(mode == "still"))
    build(sid, sh)
    if mode == "still":
        f = (sh["g0"] + sh["g1"]) // 2
        rc.render_range(prefix, f, f)
    else:
        rc.render_range(prefix, sh["g0"], sh["g1"])
