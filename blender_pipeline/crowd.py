"""crowd.py — уникальные NPC для уличных и комнатных сцен «Ценник над головой» (Blender 4.0, headless).

API:
  unique_crowd(n=14, area=(xmin, xmax, ymin, ymax), f0=1, f1=60, mood="laugh", seed=1,
               lanes=None, keep_clear=(-1.6, 1.6), hero_x=None) -> list[dict]
      Уличная толпа: часть идёт по полосам вдоль X, часть стоит (пары собеседников, телефоны, одиночки).
      lanes = [(y, dir), ...], dir = +1 (идёт в +X) или -1 (в -X). keep_clear = (y_lo, y_hi) — полоса
      героя, туда никто не попадает (с запасом 0.5). Все центры NPC в любой кадр: расстояние >= 1.8.
  crowd_in_room(seats, f0=1, f1=60, mood="laugh", seed=1) -> list[dict]
      seats = [(x, y, yaw_deg), ...]; сидящие (поза "sit").
  bystanders(points, f0=1, f1=60, mood="laugh", seed=1) -> list[dict]
      points = [(x, y) или (x, y, yaw_deg), ...]; стоящие. Без yaw смотрят на центр (0, 0).

mood: "laugh" (faces laugh/happy, половина указывает пальцем на героя) |
      "shock" (faces shocked/surprised, часть с hands_on_head).

Каждый элемент — dict персонажа из characters.make_r6 (+ 'kind', 'combo', 'price', 'price_style', 'n_objs').
Соглашения: персонаж смотрит на +Y; yaw_deg — поворот корня вокруг Z (0 = лицом к +Y).
Уникальность: кортеж (skin, accessory, prop, outfit) не повторяется внутри вызова; тексты ценников — тоже.
Аксессуары головы: mohawk/ponytail/cap_back/top_hat — процедурные; остальные — glb из public/models.
"""
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import characters as C  # noqa: E402
import render_core as rc  # noqa: E402
from characters import _attach, _glb_on_bone, _proc  # noqa: E402
from render_core import cyl, hexrgb, mat_plastic  # noqa: E402

FPS = rc.FPS
MIN_D = 1.8          # минимальная дистанция между центрами любых двух NPC в любой кадр
EDGE_M = 0.5         # запас от полосы героя
SPAWN_D = 1.9        # расстояние между собеседниками (> MIN_D)
SKIN_TONES = ["#f3cfa9", "#8d5a3b", "#ffd9b8", "#c58c5c", "#6b4630", "#f6d2b6", "#e0ac7e"]
ACCESSORIES = ("mohawk", "ponytail", "cap_back", "headphones", "glasses", "top_hat",
               "bucket_hat", "bun", "hair_short", "cap")
PROPS = ("backpack", "coffee", "briefcase", "skateboard")
OUTFITS = {  # стиль: [(основной цвет, акцент), ...]
    "plaid": [("#c0392b", "#f4f1ea"), ("#2e86ab", "#f4f1ea"), ("#3c6e47", "#1d1d1d"), ("#6d4c41", "#f4f1ea")],
    "denim": [("#3b5b8c", "#22385c"), ("#4a6fa5", "#2c4670")],
    "tracksuit": [("#e63946", "#ffffff"), ("#2a9d8f", "#ffffff"), ("#f4a261", "#ffffff"), ("#6a4c93", "#ffffff")],
    "suit": [("#1f2430", "#b11226"), ("#2b2f3a", "#1d3557"), ("#3a2e2a", "#2a9d8f"), ("#1c2a3a", "#b11226")],
    "hoodie": [("#5b5f97", "#ffd166"), ("#2d6a4f", "#06d6a0"), ("#bc4749", "#f4f1ea"), ("#495057", "#ff006e")],
}
PANTS = ["#334155", "#4b3f2f", "#2b2d42", "#7f8c8d", "#1b1b1f", "#8d6e63", "#5d6d7e"]
SHOES = ["#1f2937", "#f5f5f5", "#7c2d12", "#111827"]
HAIR = ["#2b1d14", "#6b4226", "#d9a441", "#111111", "#8a1c1c"]
MOHAWK = ["#ff006e", "#fb5607", "#3a86ff", "#8338ec", "#ffbe0b"]
HAT = ["#111418", "#2b2d42", "#5c1a1b", "#22311f"]
BAG = ["#2a9d8f", "#e76f51", "#264653", "#6d597a"]
PRICES = ["$3,400", "$19,000", "$74,500", "$210,000", "$8,900", "$41,200", "$125,000",
          "$56,300", "$2,750", "$99,000", "$310,000", "$15,600", "$67,800", "$480,000"]
TAG_STYLES = ("green", "grey", "gold")
DEFAULT_LANES = [(-4.6, +1), (-2.8, -1), (3.4, +1), (4.8, -1)]
MOODS = ("laugh", "shock")


# ───────────────────────────── утилиты ─────────────────────────────
def _check_mood(mood):
    if mood not in MOODS:
        raise ValueError(f"unknown mood: {mood} (нужен laugh или shock)")


def _yaw_to(x, y, tx, ty):
    """Угол корня, при котором персонаж (лицом к +Y) смотрит из (x,y) в (tx,ty)."""
    return math.atan2(-(tx - x), ty - y)


def _set_yaw(ch, f, yaw):
    ch["root"].rotation_euler = (0.0, 0.0, yaw)
    ch["root"].keyframe_insert("rotation_euler", frame=f)


def _track(ch, o):
    ch["objs"].append(o)
    return o


def _set_mat(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)


# ───────────────────────────── процедурная ткань (шейдер-ноды) ─────────────────────────────
_NC = [0]


def _new_mat(prefix, rough):
    _NC[0] += 1
    m = bpy.data.materials.new(f"crowd_{prefix}_{_NC[0]}")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf


def _val(nt, sock, v):
    """Число / hex-цвет / сокет → значение или связь."""
    if isinstance(v, str):
        r, g, b = hexrgb(v)
        sock.default_value = (r, g, b, 1.0)
    elif isinstance(v, (int, float)):
        sock.default_value = v
    else:
        nt.links.new(v, sock)


def _math(nt, op, a, b=None):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    _val(nt, n.inputs[0], a)
    if b is not None:
        _val(nt, n.inputs[1], b)
    return n.outputs[0]


def _mix(nt, fac, c1, c2):
    n = nt.nodes.new("ShaderNodeMixRGB")
    _val(nt, n.inputs[0], fac)
    _val(nt, n.inputs[1], c1)
    _val(nt, n.inputs[2], c2)
    return n.outputs["Color"]


def _obj_coords(nt):
    return nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]


def _xyz(nt, vec):
    s = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, s.inputs[0])
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def _mat_plaid(base, stripe):
    """Клетка: две пересекающиеся полосы (Wave по X и по Z), маска по порогу 0.8."""
    m, nt, bsdf = _new_mat("plaid", 0.7)
    c = _obj_coords(nt)
    masks = []
    for d in ("X", "Z"):
        w = nt.nodes.new("ShaderNodeTexWave")
        w.bands_direction = d
        w.inputs["Scale"].default_value = 7.0
        w.inputs["Distortion"].default_value = 0.0
        w.inputs["Detail"].default_value = 0.0
        nt.links.new(c, w.inputs["Vector"])
        masks.append(_math(nt, "GREATER_THAN", w.outputs["Fac"], 0.8))
    nt.links.new(_mix(nt, _math(nt, "MAXIMUM", masks[0], masks[1]), base, stripe), bsdf.inputs["Base Color"])
    return m


def _mat_denim(c1, c2):
    """Деним: шум двух синих оттенков (без эмиссии)."""
    m, nt, bsdf = _new_mat("denim", 0.75)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 45.0
    nz.inputs["Detail"].default_value = 8.0
    nt.links.new(_obj_coords(nt), nz.inputs["Vector"])
    nt.links.new(_mix(nt, nz.outputs["Fac"], c1, c2), bsdf.inputs["Base Color"])
    return m


def _mat_track(base, stripe, thr):
    """Олимпийка: основа + две белые боковые полосы (|x| > thr в локальных координатах)."""
    m, nt, bsdf = _new_mat("track", 0.45)
    x, _, _ = _xyz(nt, _obj_coords(nt))
    side = _math(nt, "GREATER_THAN", _math(nt, "ABSOLUTE", x), thr)
    nt.links.new(_mix(nt, side, base, stripe), bsdf.inputs["Base Color"])
    return m


def _mat_suit_torso(suit, shirt, tie):
    """Костюм на торсе: белая рубашка-V на передней стороне (y>0) и галстук по центру."""
    m, nt, bsdf = _new_mat("suit", 0.45)
    x, y, z = _xyz(nt, _obj_coords(nt))
    ax = _math(nt, "ABSOLUTE", x)
    front = _math(nt, "GREATER_THAN", y, 0.0)
    w = _math(nt, "ADD", _math(nt, "MULTIPLY", z, 0.2), 0.3)          # ширина V: 0.5 вверху, 0.1 внизу
    vmask = _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", _math(nt, "SUBTRACT", ax, w), 0.0), front)
    tie_x = _math(nt, "LESS_THAN", ax, 0.07)
    tie_z = _math(nt, "GREATER_THAN", z, -0.8)
    tmask = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", tie_x, tie_z), front)
    nt.links.new(_mix(nt, tmask, _mix(nt, vmask, suit, shirt), tie), bsdf.inputs["Base Color"])
    return m


# ───────────────────────────── аксессуары и реквизит ─────────────────────────────
def _add_accessory(ch, kind, rng):
    arm = ch["arm"]
    if kind == "headphones":
        _glb_on_bone(ch, "headphones", "head", (0, 0, 5.05), 1.62)
    elif kind == "glasses":
        _glb_on_bone(ch, "glasses", "head", (0, 0.66, 4.98), 1.1)
    elif kind == "bucket_hat":
        _glb_on_bone(ch, "bucket_hat", "head", (0, 0, 5.4), 1.9)
    elif kind == "bun":
        _glb_on_bone(ch, "granny_bun", "head", (0, -0.2, 5.72), 0.75)
    elif kind == "hair_short":
        _glb_on_bone(ch, "hair_short", "head", (0, 0, 5.2), 1.55)
    elif kind == "cap":
        _glb_on_bone(ch, "cap", "head", (0, 0.1, 5.5), 1.45)
    elif kind == "cap_back":  # та же кепка, развёрнута на 180° вокруг Z (козырёк назад)
        _glb_on_bone(ch, "cap", "head", (0, -0.1, 5.5), 1.45, rot_z=math.pi)
    elif kind == "mohawk":
        _proc(ch, "mohawk", (0.26, 1.15, 0.75), (0, -0.05, 5.62), "head",
              mat_plastic(rng.choice(MOHAWK), rough=0.5), bevel=0.06)
    elif kind == "ponytail":  # хвост назад-вниз из затылка: ось цилиндра наклонена на (0, -0.83, -0.56)
        hair = mat_plastic(rng.choice(HAIR), rough=0.6)
        _track(ch, _attach(cyl("ponytail", 0.26, 1.0, (0, -0.85, 5.0), hair, verts=16,
                               rot=(math.pi / 2 + 0.6, 0, 0)), arm, "head"))
    elif kind == "top_hat":
        hat = mat_plastic(rng.choice(HAT), rough=0.35)
        _track(ch, _attach(cyl("top_hat", 0.5, 0.75, (0, 0, 5.84), hat, verts=24), arm, "head"))
        _track(ch, _attach(cyl("top_hat_brim", 0.8, 0.06, (0, 0, 5.5), hat, verts=24), arm, "head"))
    else:
        raise ValueError(f"unknown accessory: {kind}")


def _add_prop(ch, kind, rng):
    arm = ch["arm"]
    if kind == "backpack":  # за спиной (y<0 у торса) + две лямки спереди
        _proc(ch, "backpack", (1.4, 0.5, 1.5), (0, -0.78, 3.0), "torso",
              mat_plastic(rng.choice(BAG), rough=0.7), bevel=0.12, key="prop")
        strap = mat_plastic("#1f2937", rough=0.6)
        for x in (-0.5, 0.5):
            _proc(ch, "strap", (0.22, 0.08, 1.2), (x, 0.54, 3.3), "torso", strap)
    elif kind == "coffee":  # стакан в правой руке: корпус, рукав, крышка — между ладонью и «пальцами» (спереди)
        _track(ch, _attach(cyl("cup", 0.26, 0.55, (-1.5, 0.5, 1.2), mat_plastic("#f5f5f5", rough=0.3),
                               verts=20), arm, "shoulder.R"))
        _track(ch, _attach(cyl("sleeve", 0.275, 0.24, (-1.5, 0.5, 1.12), mat_plastic("#8b5a2b", rough=0.8),
                               verts=20), arm, "shoulder.R"))
        _track(ch, _attach(cyl("lid", 0.27, 0.07, (-1.5, 0.5, 1.5), mat_plastic("#222222", rough=0.4),
                               verts=20), arm, "shoulder.R"))
    elif kind == "briefcase":
        _proc(ch, "case", (0.95, 0.42, 0.6), (-1.5, 0, 0.55), "shoulder.R",
              mat_plastic("#5c3d2e", rough=0.5), bevel=0.05)
        _proc(ch, "handle", (0.38, 0.12, 0.22), (-1.5, 0, 0.98), "shoulder.R",
              mat_plastic("#1f2937"), bevel=0.03)
    elif kind == "skateboard":  # доска прижата под рукой, четыре колеса снизу
        _proc(ch, "deck", (0.5, 2.0, 0.07), (-1.5, 0, 1.66), "shoulder.R",
              mat_plastic("#e76f51", rough=0.4), bevel=0.02)
        wheel = mat_plastic("#f8f9fa", rough=0.3)
        for y in (-0.8, 0.8):
            for x in (-1.7, -1.3):
                _track(ch, _attach(cyl("wheel", 0.13, 0.1, (x, y, 1.5), wheel, verts=16,
                                       rot=(0, math.pi / 2, 0)), arm, "shoulder.R"))
    else:
        raise ValueError(f"unknown prop: {kind}")


def _apply_outfit(ch, style, outfit, pants):
    base, acc = outfit
    P = ch["parts"]
    torso, arms, legs = P["torso"], (P["arm_L"], P["arm_R"]), (P["leg_L"], P["leg_R"])
    if style == "plaid":
        tm = am = _mat_plaid(base, acc)
        lm = mat_plastic(pants)
    elif style == "denim":
        tm = am = _mat_denim(base, acc)
        lm = mat_plastic(pants)
    elif style == "tracksuit":
        tm = _mat_track(base, acc, 0.8)          # боковые полосы торса
        am = lm = _mat_track(base, acc, 0.36)    # боковые полосы рук и ног
    elif style == "suit":
        tm = _mat_suit_torso(base, "#f5f5f5", acc)
        am = lm = mat_plastic(base, rough=0.45)
    elif style == "hoodie":
        tm = am = mat_plastic(base, rough=0.6)
        lm = mat_plastic(pants)
        # принт на груди: диск (без эмиссии), привязан к торсу
        _track(ch, _attach(cyl("print", 0.32, 0.04, (0, 0.53, 3.05), mat_plastic(acc, rough=0.5),
                               verts=24, rot=(math.pi / 2, 0, 0)), ch["arm"], "torso"))
    else:
        raise ValueError(f"unknown outfit style: {style}")
    _set_mat(torso, tm)
    for a in arms:
        _set_mat(a, am)
    for l in legs:
        _set_mat(l, lm)


# ───────────────────────────── сборка NPC ─────────────────────────────
def _faces(ch, mood, f0, f1, rng):
    if mood == "laugh":
        keys = [(f0, "laugh"), (f0 + rng.randint(18, 40), "happy")]
    else:
        keys = [(f0, "shocked"), (f0 + rng.randint(15, 35), "surprised")]
    C.set_face_track(ch, [(f, e) for f, e in keys if f <= f1])
    C.apply_blink_and_lipsync(ch, f0, f1, [])  # NPC: только моргание, рот не открывается


def _build(prefix, i, x, y, combo, rng, scene_f0):
    """Создаёт персонажа с уникальным набором: кожа, аксессуар, реквизит, одежда."""
    n0 = len(bpy.data.objects)
    style, outfit = combo["style"], combo["outfit"]
    pants = outfit[0] if style in ("suit", "tracksuit") else rng.choice(PANTS)
    ch = C.make_r6(f"{prefix}{i:02d}",
                   {"skin": combo["skin"], "shirt": outfit[0], "pants": pants, "shoe": rng.choice(SHOES)},
                   scale=1.0, height_var=rng.uniform(0.95, 1.05), loc=(x, y, 0.0))
    _apply_outfit(ch, style, outfit, pants)
    _add_accessory(ch, combo["acc"], rng)
    if combo["prop"] != "none":
        _add_prop(ch, combo["prop"], rng)
    ch["combo"] = (combo["skin"], combo["acc"], combo["prop"], (style, outfit))
    ch["_n0"] = n0
    return ch


def _combos(rng, n):
    """n уникальных кортежей (skin, accessory, prop, outfit). Реквизита нет не более чем у двоих."""
    n_none = rng.randint(0, min(2, n))
    props = [rng.choice(PROPS) for _ in range(n - n_none)] + ["none"] * n_none
    rng.shuffle(props)
    seen, out = set(), []
    for i in range(n):
        for _ in range(2000):
            style = rng.choice(list(OUTFITS))
            c = {"skin": rng.choice(SKIN_TONES), "acc": rng.choice(ACCESSORIES), "prop": props[i],
                 "style": style, "outfit": rng.choice(OUTFITS[style])}
            key = (c["skin"], c["acc"], c["prop"], (c["style"], c["outfit"]))
            if key not in seen:
                break
        else:
            raise RuntimeError("crowd: не хватает уникальных комбинаций")
        seen.add(key)
        out.append(c)
    assert len(seen) == n, "crowd: дубликаты внешности"
    return out


def _prices(rng, n):
    """n уникальных ценников (текст, стиль). Никогда не «ПРОДАНО»."""
    pool = list(PRICES)
    rng.shuffle(pool)
    while len(pool) < n:
        cand = f"${rng.randint(1000, 999999):,}"
        if cand not in pool:
            pool.append(cand)
    styles = [TAG_STYLES[i % len(TAG_STYLES)] for i in range(n)]
    rng.shuffle(styles)
    return list(zip(pool[:n], styles))


def _choose_pose(sp, mood, rng, hero_x):
    """(yaw, поза) для стоящих/сидящих; для ходоков позу задаёт walk_cycle."""
    x, y = sp["x"], sp["y"]
    k = sp["kind"]
    if k == "pair":
        px, py = sp["partner"]
        return _yaw_to(x, y, px, py), "lean_forward"
    if k == "phone":
        return _yaw_to(x, y, x, 0.0), "hold_phone"
    if k == "sit":
        return sp["yaw"], "sit"
    if k == "bystander":
        yaw = sp["yaw"] if sp.get("yaw") is not None else _yaw_to(x, y, 0.0, 0.0)
        pose = "stand"
        if mood == "laugh" and rng.random() < 0.35:
            pose = "point"
        elif mood == "shock" and rng.random() < 0.4:
            pose = "hands_on_head"
        return yaw, pose
    # stand (уличный): половина смеющихся указывает на героя
    tx = hero_x if hero_x is not None else x
    pose = "stand"
    if mood == "laugh" and rng.random() < 0.5:
        pose = "point"
    elif mood == "shock" and rng.random() < 0.4:
        pose = "hands_on_head"
    return _yaw_to(x, y, tx, 0.0), pose


def _populate(specs, rng, mood, f0, f1, hero_x, prefix):
    n = len(specs)
    combos = _combos(rng, n)
    prices = _prices(rng, n)
    out = []
    for i, (sp, combo, (ptxt, pstyle)) in enumerate(zip(specs, combos, prices)):
        ch = _build(prefix, i, sp["x"], sp["y"], combo, rng, f0)
        ch["kind"] = sp["kind"]
        _faces(ch, mood, f0, f1, rng)
        if sp["kind"] == "walk":
            C.walk_cycle(ch, f0, f1, sp["v"] * FPS, (sp["x"], sp["y"]), (sp["d"], 0.0))
        else:
            yaw, pose = _choose_pose(sp, mood, rng, hero_x)
            _set_yaw(ch, f0, yaw)
            C.pose(ch, f0, pose)  # для "sit" POSE_ROOT_Z опускает корень сам
        C.price_tag(ch, ptxt, pstyle)
        ch["price"], ch["price_style"] = ptxt, pstyle
        ch["n_objs"] = len(bpy.data.objects) - ch.pop("_n0")
        out.append(ch)
    return out


# ───────────────────────────── размещение толпы ─────────────────────────────
def _pos(sp, t, f0, f1):
    if sp["kind"] == "walk":
        tt = min(max(t, f0), f1)
        return (sp["x"] + sp["d"] * sp["v"] * (tt - f0), sp["y"])
    return (sp["x"], sp["y"])


def _plan(rng, n, area, lanes, corr, f0, f1):
    xmin, xmax, ymin, ymax = area
    lo, hi = corr
    bands = []
    if ymin + 0.3 < lo - EDGE_M:
        bands.append((ymin + 0.3, lo - EDGE_M))
    if ymax - 0.3 > hi + EDGE_M:
        bands.append((hi + EDGE_M, ymax - 0.3))
    lanes_ok = [(y, d) for y, d in lanes if ymin <= y <= ymax and not (lo - EDGE_M < y < hi + EDGE_M)]
    span = xmax - xmin
    frames = range(f0, f1 + 1)

    n_walk = round(n * 0.5) if lanes_ok else 0
    kinds = ["walk"] * n_walk
    left = n - n_walk
    while left > 0:
        if left >= 2 and rng.random() < 0.45:
            kinds.append("pair")
            left -= 2
        else:
            kinds.append("phone" if rng.random() < 0.6 else "stand")
            left -= 1

    def candidate(kind):
        if kind == "walk":
            y, d = rng.choice(lanes_ok)
            v = rng.uniform(0.04, 0.09)
            dist = v * (f1 - f0)
            if dist > span * 0.9:
                v = span * 0.9 / (f1 - f0)
                dist = v * (f1 - f0)
            sx = rng.uniform(xmin, xmax - dist) if d > 0 else rng.uniform(xmin + dist, xmax)
            return [{"kind": "walk", "x": sx, "y": y, "d": d, "v": v}]
        if not bands:
            return None
        b0, b1 = rng.choice(bands)
        y = rng.uniform(b0, b1)
        if kind == "pair":
            ax = rng.uniform(xmin + 1.0, xmax - 1.0 - SPAWN_D)
            return [{"kind": "pair", "x": ax, "y": y, "partner": (ax + SPAWN_D, y)},
                    {"kind": "pair", "x": ax + SPAWN_D, "y": y, "partner": (ax, y)}]
        return [{"kind": kind, "x": rng.uniform(xmin + 1.0, xmax - 1.0), "y": y}]

    placed, out = [], []  # placed: список траекторий (каждая — список позиций по кадрам)
    for kind in kinds:
        for _ in range(1000):
            group = candidate(kind)
            if group is None:
                continue
            trajs = [[_pos(s, t, f0, f1) for t in frames] for s in group]
            ok = True
            for tr in trajs:
                for x, y in tr:
                    if not (xmin <= x <= xmax and ymin <= y <= ymax):
                        ok = False
                        break
                    if lo - EDGE_M < y < hi + EDGE_M:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                for tr in trajs:
                    for other in placed:
                        if any(math.hypot(a[0] - b[0], a[1] - b[1]) < MIN_D for a, b in zip(tr, other)):
                            ok = False
                            break
                    if not ok:
                        break
            if ok:
                placed.extend(trajs)
                out.extend(group)
                break
        else:
            raise RuntimeError(f"crowd: не удалось разместить NPC ({kind}) — расширьте area")
    return out


# ───────────────────────────── публичный API ─────────────────────────────
def unique_crowd(n=14, area=(-12.0, 12.0, -6.0, 6.0), f0=1, f1=60, mood="laugh", seed=1,
                 lanes=None, keep_clear=(-1.6, 1.6), hero_x=None):
    """Уличная толпа из n уникальных NPC. Возвращает список dict-персонажей (см. модуль).
    keep_clear — полоса Y, которую держим свободной для героя (по умолчанию ±1.6, плюс запас 0.5)."""
    _check_mood(mood)
    rng = random.Random(seed)
    specs = _plan(rng, n, area, lanes or DEFAULT_LANES, keep_clear, f0, f1)
    return _populate(specs, rng, mood, f0, f1, hero_x, "crowd")


def crowd_in_room(seats, f0=1, f1=60, mood="laugh", seed=1):
    """Сидящие NPC: seats = [(x, y, yaw_deg), ...], поза sit."""
    _check_mood(mood)
    rng = random.Random(seed)
    specs = [{"kind": "sit", "x": x, "y": y, "yaw": math.radians(yaw)} for x, y, yaw in seats]
    return _populate(specs, rng, mood, f0, f1, None, "seat")


def bystanders(points, f0=1, f1=60, mood="laugh", seed=1):
    """Стоящие NPC в заданных точках: points = [(x, y) или (x, y, yaw_deg), ...]."""
    _check_mood(mood)
    rng = random.Random(seed)
    specs = []
    for p in points:
        yaw = math.radians(p[2]) if len(p) > 2 else None
        specs.append({"kind": "bystander", "x": p[0], "y": p[1], "yaw": yaw})
    return _populate(specs, rng, mood, f0, f1, None, "byst")
