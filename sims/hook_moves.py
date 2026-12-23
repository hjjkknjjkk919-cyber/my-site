"""Хореография хука s2d02: у КАЖДОЙ механики пара падает по-своему, с эмоциями (пожелание пользователя:
«могут на друг друга упасть, больше эмоций»). Координаты — в системе «пола»: u вдоль пола (вправо / вниз по склону),
v — высота точки касания над полом. Пол — дно круга радиуса floor или площадка land = (x, y[, наклон]).
К 1.25 с любой номер заканчивается позой «рядом на полу» (±DS) — дальше общий сценарий: 1.3 инструмент оживает,
лица «ах», 1.62 решимость, 1.95 уменьшаются до шариков игры. Третий персонаж (малыш) — в LAST["third"]."""
import math
from PIL import Image, ImageDraw, ImageFilter
from mochi_style import CX, CY, SUBPX, jelly_at, jelly_mochi, draw_heart, smooth, _bend_env

R0H = 40                    # радиус пары в хуке
DS = R0H * 0.95 + 4         # полурасстояние «рядом»
HT = 62                     # высота моти (чтобы встать на голову)
LAST = {"third": None}


def frame_map(u, v, floor, land):
    if land is None:
        a = math.pi / 2 - u / floor; bx, by = CX + floor * math.cos(a), CY + floor * math.sin(a); ux, uy = -math.cos(a), -math.sin(a)
        ang = -math.degrees(a - math.pi / 2)
    else:
        th = land[2] if len(land) > 2 else 0.0; bx, by = land[0] + u * math.cos(th), land[1] + u * math.sin(th); ux, uy = math.sin(th), -math.cos(th)
        ang = -math.degrees(th)
    return bx + ux * v, by + uy * v, ang


def _track(hv, kf):
    """kf: [(t, u, v), (t, u, v, mode[, h]), …]; mode — как добраться до этой точки: fall / rise / hop / slide / float / hold."""
    if hv < kf[0][0]: return None
    for i in range(1, len(kf)):
        t0, u0, v0 = kf[i - 1][:3]; t1, u1, v1, mode = kf[i][:4]; h = kf[i][4] if len(kf[i]) > 4 else 0.0
        if hv < t1:
            k = (hv - t0) / max(1e-6, t1 - t0)
            if mode == "fall": u = u0 + (u1 - u0) * k; v = v0 + (v1 - v0) * k * k; st = -0.22 * min(1, k * 1.5)
            elif mode == "rise": e = 1 - (1 - k) ** 2; u = u0 + (u1 - u0) * e; v = v0 + (v1 - v0) * e; st = -0.15 * (1 - k)
            elif mode == "hop": u = u0 + (u1 - u0) * k; v = v0 + (v1 - v0) * k + h * 4 * k * (1 - k); st = -0.12 * (1 - abs(2 * k - 1))
            elif mode == "float": e = smooth(k); u = u0 + (u1 - u0) * e + 30 * math.sin(k * 3 * math.pi) * (1 - k); v = v0 + (v1 - v0) * e; st = 0.0
            elif mode == "slide": e = smooth(k); u = u0 + (u1 - u0) * e; v = v0 + (v1 - v0) * e; st = 0.0
            else: u, v, st = u0, v0, 0.0
            return u, v, st, i, k
    return kf[-1][1], kf[-1][2], 0.0, len(kf), 1.0


def _landings(kf): return [kf[i][0] for i in range(1, len(kf)) if kf[i][3] in ("fall", "hop", "float")]


def _face(hv, faces, shock):
    if shock[0] <= hv < shock[1]: return "shock"
    if hv >= shock[1]: return "happy"
    f = "happy"
    for t, fc in faces:
        if hv >= t: f = fc
    return f


def _stars(d, x, y, t, a=255):
    for j in range(3):
        ph = t * 7 + j * 2.1; sx, sy = x + 30 * math.cos(ph), y - 8 + 9 * math.sin(ph); r_ = 7
        pts = [(sx + (r_ if q % 2 == 0 else r_ * 0.45) * math.cos(q * math.pi / 5 - math.pi / 2), sy + (r_ if q % 2 == 0 else r_ * 0.45) * math.sin(q * math.pi / 5 - math.pi / 2)) for q in range(10)]
        d.polygon(pts, fill=(255, 226, 110, int(a)))


def _burst(d, x, y, q, col=(255, 250, 220)):
    for j in range(8):
        a = j * math.pi / 4; r1, r2 = 20 + 40 * q, 34 + 60 * q
        d.line([(x + r1 * math.cos(a), y + r1 * math.sin(a)), (x + r2 * math.cos(a), y + r2 * math.sin(a))], fill=col + (int(255 * (1 - q)),), width=4)


# ---------------- номера (по механикам) ----------------
def _style(name):
    S = dict(he=None, she=None, third=None, fx=[], hearts=(1.0, 1.3))
    if name == "stack":         # №2 пресс: она падает ему на голову, он сплющен «>_<», головокружение, она скатывается — смущение
        S["he"] = dict(kf=[(0.05, -12, 1300), (0.60, -12, 0, "fall"), (1.02, -12, 0, "hold"), (1.20, -DS, 0, "slide")],
                       faces=[(0, "happy"), (0.6, "look_r"), (0.82, "squish"), (0.98, "dizzy"), (1.18, "love_r")], squash=[(0.82, 0.5), (0.95, 0.3)])
        S["she"] = dict(kf=[(0.32, -12, 1400), (0.82, -12, HT, "fall"), (0.95, -6, HT, "hop", 26), (1.20, DS, 0, "hop", 50)],
                        faces=[(0, "joy"), (0.95, "blush"), (1.18, "love_l")])
        S["fx"] = [("stars", "he", 0.98, 1.22)]
    elif name == "bonk":        # №3 блендер: прилетают с двух сторон, лбами «бум», звёздочки, неловко ползут друг к другу
        for who, sg in (("he", -1), ("she", 1)):
            S[who] = dict(kf=[(0.05, sg * DS * 3.6, 1000), (0.47, sg * DS * 0.98, 300, "fall"), (0.78, sg * DS * 2.2, 0, "hop", 70),
                              (0.98, sg * DS * 1.4, 0, "hop", 26), (1.18, sg * DS, 0, "slide")],
                          faces=[(0, "joy"), (0.47, "squish"), (0.78, "dizzy"), (1.02, "look_r" if sg < 0 else "look_l"), (1.12, "love_r" if sg < 0 else "love_l")])
        S["fx"] = [("burst", (0, 330), 0.47, 0.62), ("stars", "he", 0.78, 1.04), ("stars", "she", 0.78, 1.04)]
    elif name == "catch":       # №4 шестерня: он внизу, она падает — он подпрыгивает и ловит её в воздухе, вместе приземляются
        S["he"] = dict(kf=[(0.05, 0, 1200), (0.55, 0, 0, "fall"), (0.66, 0, 0, "hold"), (0.78, 0, 130, "rise"), (1.0, -DS * 0.6, 0, "fall"), (1.18, -DS, 0, "slide")],
                       faces=[(0, "happy"), (0.55, "shock"), (0.78, "joy"), (1.02, "love_r")])
        S["she"] = dict(kf=[(0.25, 0, 1550), (0.78, 0, 130 + HT, "fall"), (1.0, DS * 0.6, 0, "fall"), (1.18, DS, 0, "slide")],
                        faces=[(0, "shock"), (0.78, "joy"), (1.02, "love_l")])
        S["fx"] = [("hearts_burst", (0, 130 + HT), 0.78, 1.15)]
    elif name == "tumble":      # №5 свадебная дорога: приземляются на склон, она кубарем катится вниз, он ахает, она смеётся
        S["he"] = dict(kf=[(0.05, -DS - 30, 1200), (0.55, -DS - 30, 0, "fall"), (0.95, -DS - 30, 0, "hold"), (1.18, -DS, 0, "slide")],
                       faces=[(0, "happy"), (0.55, "look_r"), (0.82, "shock"), (1.08, "love_r")])
        S["she"] = dict(kf=[(0.3, DS + 10, 1300), (0.8, DS + 10, 0, "fall"), (0.98, DS + 95, 0, "slide"), (1.2, DS, 0, "hop", 34)],
                        faces=[(0, "joy"), (0.8, "joy"), (0.98, "dizzy"), (1.1, "love_l")], spin=[(0.8, 0.98, -360)])
    elif name == "float":       # №6 геод: он плюхается, она плавно опускается как лепесток, покачиваясь; он влюблённо следит
        S["he"] = dict(kf=[(0.05, -DS, 1200), (0.5, -DS, 0, "fall")], faces=[(0, "happy"), (0.5, "love_r")])
        S["she"] = dict(kf=[(0.15, DS + 50, 820), (1.08, DS, 0, "float")], faces=[(0, "blush"), (1.08, "love_l")], soft=True)
        S["fx"] = [("petals", "she", 0.15, 1.1)]
    elif name == "baby":        # №7 треугольник: родители плюх, малыш прыгает по головам папы и мамы и садится между ними
        S["he"] = dict(kf=[(0.05, -DS, 1200), (0.5, -DS, 0, "fall")], faces=[(0, "happy"), (0.5, "look_r"), (0.82, "joy"), (1.06, "love_r")], squash=[(0.82, 0.32)])
        S["she"] = dict(kf=[(0.12, DS, 1200), (0.6, DS, 0, "fall")], faces=[(0, "happy"), (0.6, "look_l"), (1.0, "joy"), (1.1, "love_l")], squash=[(1.0, 0.3)])
        S["third"] = dict(kf=[(0.5, -DS, 1300), (0.82, -DS, HT, "fall"), (1.0, DS, HT, "hop", 70), (1.18, 0, 0, "hop", 46)],
                          faces=[(0, "joy"), (1.18, "happy")], r=0.55)
    elif name == "apex":        # №8 многоугольник: он приземляется на вершину и балансирует, она садится рядом — смеются
        S["he"] = dict(kf=[(0.05, 0, 1200), (0.5, 0, 0, "fall"), (0.95, 0, 0, "hold"), (1.15, -DS, 0, "slide")],
                       faces=[(0, "happy"), (0.5, "shock"), (0.95, "joy"), (1.12, "love_r")], wobble=[(0.5, 0.95, 24)])
        S["she"] = dict(kf=[(0.6, DS, 1300), (1.0, DS, 0, "fall")], faces=[(0, "joy"), (1.0, "blush"), (1.12, "love_l")], wobble=[(1.0, 1.3, 12)])
    elif name == "piggy":       # №9 круг: малыш с рюкзачком падает маме на голову, машет папе, спрыгивает между ними
        S["he"] = dict(kf=[(0.05, -DS, 1200), (0.5, -DS, 0, "fall")], faces=[(0, "happy"), (0.5, "look_r"), (0.9, "joy"), (1.1, "love_r")])
        S["she"] = dict(kf=[(0.15, DS, 1200), (0.6, DS, 0, "fall")], faces=[(0, "happy"), (0.6, "look_l"), (0.85, "squish"), (0.95, "joy"), (1.1, "love_l")], squash=[(0.85, 0.35)])
        S["third"] = dict(kf=[(0.55, DS, 1300), (0.85, DS, HT, "fall"), (1.05, DS, HT, "hold"), (1.22, 0, 0, "hop", 40)],
                          faces=[(0, "joy"), (0.85, "happy")], r=0.62, wave=(0.88, 1.05))
    elif name == "tower":       # №10 ступеньки: он → ему на голову она → ей на голову малыш; тянутся к лучу, башня рассыпается
        S["he"] = dict(kf=[(0.05, 0, 1200), (0.45, 0, 0, "fall"), (1.06, 0, 0, "hold"), (1.22, -DS, 0, "slide")],
                       faces=[(0, "happy"), (0.45, "joy"), (0.68, "squish"), (0.98, "dizzy"), (1.18, "love_r")], squash=[(0.68, 0.36), (0.9, 0.3)], wobble=[(0.9, 1.1, 10)])
        S["she"] = dict(kf=[(0.2, 0, 1300), (0.68, 0, HT, "fall"), (1.04, 0, HT, "hold"), (1.22, DS, 0, "hop", 34)],
                        faces=[(0, "joy"), (0.9, "squish"), (1.04, "shock"), (1.2, "love_l")], squash=[(0.9, 0.3)], wobble=[(0.9, 1.1, 14)])
        S["third"] = dict(kf=[(0.42, 0, 1400), (0.9, 0, 2 * HT - 6, "fall"), (1.02, 0, 2 * HT - 6, "hold"), (1.24, 0, 0, "hop", 60)],
                          faces=[(0, "joy"), (1.02, "shock"), (1.2, "happy")], r=0.58)
    elif name == "skate":       # №13 лёд: он плюхается и скользит, кружась; она скользит навстречу — врезались, обнялись
        S["he"] = dict(kf=[(0.05, -DS - 190, 1200), (0.50, -DS - 170, 0, "fall"), (0.96, -DS, 0, "slide")], spin=[(0.5, 0.96, 360)],
                       faces=[(0, "happy"), (0.5, "shock"), (0.96, "squish"), (1.06, "joy"), (1.14, "love_r")], squash=[(0.96, 0.34)])
        S["she"] = dict(kf=[(0.2, DS + 210, 1300), (0.64, DS + 180, 0, "fall"), (0.96, DS, 0, "slide")], spin=[(0.64, 0.96, -360)],
                        faces=[(0, "joy"), (0.64, "dizzy"), (0.96, "squish"), (1.08, "joy"), (1.14, "love_l")], squash=[(0.96, 0.34)])
        S["fx"] = [("burst", (0, 40), 0.96, 1.10), ("hearts_burst", (0, 60), 1.0, 1.3)]
    elif name == "steam":       # №14 огонь и вода: бегут навстречу, чмок — «пшш», облачко пара, оба краснеют
        for who, sg, dl in (("he", -1, 0.0), ("she", 1, 0.06)):
            S[who] = dict(kf=[(0.05 + dl, sg * DS * 3.9, 1100), (0.48 + dl, sg * DS * 3.0, 0, "fall"), (0.82, sg * DS * 0.94, 0, "hop", 66), (1.02, sg * DS * 1.5, 0, "hop", 24), (1.18, sg * DS, 0, "slide")],
                          faces=[(0, "joy"), (0.5 + dl, "look_r" if sg < 0 else "look_l"), (0.82, "squish"), (0.98, "blush"), (1.12, "love_r" if sg < 0 else "love_l")])
        S["fx"] = [("steam", (0, 70), 0.82, 1.36)]
    else:                       # классика: он, потом она — рядом, сердечки
        S["he"] = dict(kf=[(0.05, -DS, 1300), (0.6, -DS, 0, "fall")], faces=[(0, "happy"), (0.6, "look_r"), (0.95, "love_r")])
        S["she"] = dict(kf=[(0.3, DS, 1300), (0.85, DS, 0, "fall")], faces=[(0, "happy"), (0.85, "look_l"), (0.95, "love_l")])
    return S


def _pose(hv, M, floor, land, sh, sg, r_now, shock, drift=None):
    tr = _track(hv, M["kf"])
    if tr is None: return None
    u, v, st, _, _ = tr
    if hv >= 1.95: u = sg * (DS * (1 - sh) + 22 * sh); v = 0.0                   # общий финал хука: уменьшаются рядом
    land_ts = [t for t in _landings(M["kf"]) if t <= hv] + [t for t, _ in M.get("squash", []) if t <= hv]
    amp = {t: a for t, a in M.get("squash", [])}
    s = st
    if land_ts:
        tl = max(land_ts); s = (amp.get(tl, 0.16 if M.get("soft") else 0.38)) * _bend_env(hv - tl) if st == 0.0 else st
    if drift is not None: u += drift(hv)
    x, y, ang = frame_map(u, v, floor, land)
    for t0, t1, deg in M.get("spin", []):
        if t0 <= hv < t1: ang += deg * smooth((hv - t0) / (t1 - t0))
    for t0, t1, a in M.get("wobble", []):
        if t0 <= hv < t1: k = (hv - t0) / (t1 - t0); ang += a * math.sin(k * 5 * math.pi) * (1 - k)
    return x, y, ang, s, _face(hv, M["faces"], shock)


def pair_hook(im, hv, sim_R, style=None, floor=None, land=None, shock=(1.3, 1.62), drift=None):
    """Рисует пару (и малыша, если есть) в хуке по номеру style. Возвращает poses [(x, y, r, sg)] как draw_hook_pair."""
    S = _style(style); sh = smooth((hv - 1.95) / 0.3); r = R0H + (sim_R - R0H) * sh; poses = []; P = {}
    for who, sg, acc in (("he", -1, "tie"), ("she", 1, "bow")):
        ps = _pose(hv, S[who], floor, land, sh, sg, r, shock, drift)
        if ps is None: continue
        x, y, ang, s, face = ps; P[who] = (x, y)
        if SUBPX: jelly_at(im, x, y, r, s, face, ang, acc)
        else: sp, ax, ay = jelly_mochi(max(7, int(round(r))), s, face, ang, acc); im.alpha_composite(sp, (int(x - ax), int(y - ay)))
        poses.append((x, y, r, sg))
    LAST["third"] = None
    if S["third"] is not None:
        M = S["third"]; ps = _pose(hv, M, floor, land, sh, 0, r, (9.0, 9.0), drift)
        if ps is not None:
            x, y, ang, s, face = ps; wave = M.get("wave"); LAST["third"] = dict(x=x, y=y, ang=ang, s=s, face=face, r=r * M.get("r", 0.6),
                                                                              wave=bool(wave and wave[0] <= hv < wave[1]), hv=hv)
    d = ImageDraw.Draw(im, "RGBA")
    for fx in S["fx"]:
        kind, ref, t0, t1 = fx
        if not (t0 <= hv < t1): continue
        q = (hv - t0) / (t1 - t0)
        if kind == "stars" and ref in P: _stars(d, P[ref][0], P[ref][1] - 2 * R0H * 0.9, hv, 255 * min(1, (1 - q) * 3))
        elif kind == "burst": bx, by, _ = frame_map(ref[0], ref[1], floor, land); _burst(d, bx, by, q)
        elif kind == "hearts_burst":
            bx, by, _ = frame_map(ref[0], ref[1], floor, land)
            for j in range(6):
                a = -math.pi / 2 + (j - 2.5) * 0.45; rr = 30 + 110 * q; draw_heart(d, bx + rr * math.cos(a), by + rr * math.sin(a) - 30 * q, 7 + 2 * (j % 3), 255 * (1 - q))
        elif kind == "steam":                                             # облачко пара: мягкое, без дыр, поднимается и тает
            bx, by, _ = frame_map(ref[0], ref[1], floor, land); R_ = 150; C_ = Image.new("L", (2 * R_, 2 * R_), 0); c_ = ImageDraw.Draw(C_)
            for j in range(11):
                a = j * 2.4; o = 0.0 if j == 0 else .55 if j < 4 else 1.0; rr = (19 + 22 * q) * (1 - .03 * j); x_, y_ = R_ + o * (20 + 52 * q) * math.cos(a), R_ + o * (11 + 24 * q) * math.sin(a); c_.ellipse((x_ - rr, y_ - rr, x_ + rr, y_ + rr), fill=255)
            C_ = C_.filter(ImageFilter.GaussianBlur(4 + 7 * q)).point(lambda v: int(v * .92 * (1 - q) ** 1.1)); L_ = Image.new("RGBA", C_.size, (255, 250, 253, 0)); L_.putalpha(C_); im.alpha_composite(L_, (int(bx - R_), int(by - 96 * q - R_)))
        elif kind == "petals" and ref in P:
            for j in range(6):
                ph = hv * 2.2 + j * 1.05; px = P[ref][0] + 70 * math.sin(ph * 1.3 + j); py = P[ref][1] - 40 - 50 * math.cos(ph) - j * 6
                d.ellipse((px - 6, py - 3, px + 6, py + 3), fill=(255, 182, 206, int(200 * (1 - q))))
    lo, hi = S["hearts"]
    if len(poses) == 2:
        mx, my = (poses[0][0] + poses[1][0]) / 2, min(poses[0][1], poses[1][1])
        for j in range(3):
            t0 = lo + 0.12 * j
            if t0 < hv < min(t0 + 0.6, hi):
                q = (hv - t0) / 0.6; draw_heart(d, mx + 8 * math.sin(q * 6 + j * 2), my - 70 - 90 * q, 8 + 3 * j, 255 * (1 - q) ** 1.2)
    return poses


def hook_poses(hv, sim_R, style, floor=None, land=None, drift=None):
    """Те же позиции пары, что рисует pair_hook, но без картинки: [(x, y касания, r, sg)] — для проверки камеры."""
    S = _style(style); sh = smooth((hv - 1.95) / 0.3); r = R0H + (sim_R - R0H) * sh; out = []
    for who, sg in (("he", -1), ("she", 1)):
        ps = _pose(hv, S[who], floor, land, sh, sg, r, (1.3, 1.62), drift)
        if ps is not None: out.append((ps[0], ps[1], r, sg))
    return out


def enter_hv(style, floor, land, top, pad=1.2):
    """С какого hv начинать хук без пустых кадров: первый из пары уже целиком влетел в кадр (верх кадра — top)."""
    S = _style(style)
    for i in range(0, 130):
        hv = i * 0.01
        for who, sg in (("he", -1), ("she", 1)):
            ps = _pose(hv, S[who], floor, land, 0.0, sg, R0H, (1.3, 1.62))
            if ps is not None and ps[1] > top + pad * R0H * 2: return hv
    return 0.0


def hook_events(style):
    """Звуки хука из хореографии (время — в «хук-секундах» hv, как HOOK_EVENTS): старт падения, приземления, подскоки,
    «бум» лбами, звёздочки, сердечки. Звуки инструмента (после 1.25) остаются у механики."""
    S = _style(style); ev = []
    for who in ("he", "she", "third"):
        M = S[who]
        if M is None: continue
        kf = M["kf"]
        for i in range(1, len(kf)):
            t0, u0 = kf[i - 1][0], kf[i - 1][1]; t1, u1, v1, mode = kf[i][:4]; x = max(-1.0, min(1.0, u1 / 400))
            if mode == "fall" and kf[i - 1][2] > 400: ev.append((t0, "fall", max(-1.0, min(1.0, u0 / 400)), 0.5, 0.7))
            if mode == "fall": ev += [(t1, "thump", x, 0.2, 0.45 if who != "third" else 0.25), (t1, "pop", x, 0.1, 0.8)]
            elif mode == "hop": ev.append((t1, "pop", x, 0.15, 0.55))
            elif mode == "rise": ev.append((t0, "whoosh", x, 0.3, 0.5))
            elif mode == "float": ev += [(t0, "furin", x, 0.5, 0.5), (t1, "bubble", x, 0.2, 0.4)]
        for t, a in M.get("squash", []): ev.append((t, "slip", 0.0, 0.2, a))
    for kind, ref, t0, t1 in S["fx"]:
        if kind == "stars": ev += [(t0 + 0.02, "tynk", 0.0, 0.15, 1), (t0 + 0.14, "tynk", 0.1, 0.15, 2)]
        elif kind == "burst": ev += [(t0, "hit", 0.0, 0.1, 0.9), (t0, "thump", 0.0, 0.1, 0.6)]
        elif kind == "hearts_burst": ev.append((t0, "chime", 0.0, 0.2, 0.6))
    lo, hi = S["hearts"]; ev += [(lo + 0.12 * j, "bubble", 0.0, 0.3, 0.4 + 0.1 * j) for j in range(3)]
    return ev
