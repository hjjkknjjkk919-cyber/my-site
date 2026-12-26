"""Подписка и лайк внутри «Дракона» (приказ пользователя 26.12.2026: «добавь но не так часто можно одну на на начале другую в середине третью в конце где нибудь»).
Размер, место под счётчиком и прыгающий шарик — как в «Акуле» (s3_cta.py), рисунок взят из самой сцены. Своего звука нет: каждое нажатие стоит на настоящем звуке сцены.
  3  (0:40) — витраж: удар превращает овал и круг в цветные стёкла в свинце, за шариком тянется белая линия полёта, как за большим;
  14 (4:08) — по рамкам ползут два маленьких дракона; удар — дракон вытягивается и кусает себя за хвост;
  24 (7:29) — две капли воды; удар — овал схватывается льдом и инеем, а лайк вырастает в снежинку этой же сцены, только вдесятеро меньше.
python3 s6_cta.py look s2d06_full_v2.mp4 → лист out/s2d06/cta_look.jpg;   python3 s6_cta.py put s2d06_full_v2.mp4 s2d06_full_v3.mp4 [сцены] → пересжаты только три куска по 250 кадров"""
import math, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import s3_cta as A
from s3_cta import BH, BW, FPS, K, P, WHITE, X0, Y0, bead, canvas, dip, ease, hit, like, mix, pill, rgb, text, word
from s3_base import HERE
from s4_join import STITCH
from s4_sound import chosen

OUT = HERE / "out" / "s2d06"; SCENE = {3: 2161, 14: 14376, 24: 26210}; LOCAL = {3: 250, 14: 500, 24: 750}; NOTE = {3: (1.417, 2.141), 14: (.969, 1.619), 24: (1.068, 1.732)}       # начало сцены, кадр сцены в начале вставки, звуки, на которых стоят нажатия
YB = 985.0; PILL = (188, 122, 28); LIKE = {3: (353, 28, 28), 14: (367, 28, 28), 24: (365, 28, 28)}; EDGE = {3: (29.2, 29.2), 14: (34.0, 33.4), 24: (29.2, 29.2)}       # насколько верх кнопки выше её середины


@lru_cache(None)
def path(k):
    z = A.data(k); n = z["hits"][:, 0] if k == 3 else z["cap"][:, 0] if k == 24 else None
    if k == 14: e = z["hits"]; e = e[(e[:, 0] < float(z["end"]) + .5) & (e[:, 4] > 6)]; n = e[chosen(np.c_[e[:, 0], e[:, 3]], .115), 0]
    n = n - LOCAL[k] / FPS; T = tuple(float(n[np.argmin(np.abs(n - v))]) for v in NOTE[k]); r = 10.0 if k == 3 else 9.5; X = (PILL[0], LIKE[k][0]); return T, list(X), [YB - q - r for q in EDGE[k]], 950, 320, 270, r, (X[1] - X[0]) / (T[1] - T[0])


def bold(im, t, size, x, y, a, ink, w=1.5):
    """Надпись с тёмным кантом: читается на цветном стекле и на льду."""
    m = word(t, size); b = Image.new("L", (m.width + 8 * K, m.height + 8 * K), 0); b.paste(m, (4 * K, 4 * K)); e = b.filter(ImageFilter.GaussianBlur(w * K * .7)).point(lambda v: min(255, v * 5)); o = (round((x - X0) * K - b.width / 2), round((y - Y0) * K - b.height / 2))
    for q, c in ((e, ink), (b, WHITE)): im.paste(Image.new("RGBA", b.size, (*c, 255)), o, q.point(lambda v: int(v * a)))


# ---------- сцена 3: витраж ----------
@lru_cache(None)
def window(big):
    """Стёкла одной кнопки: номер стекла в каждой точке, цвет, расстояние от места удара. Овал режет зигзаг полёта, круг — пять хорд, как у большого."""
    cx, hw, hh = PILL if big else LIKE[3]; w, h = 2 * (hw + 4), 2 * (hh + 4); to = lambda q: [((x - cx + w / 2) * K, (y + h / 2) * K) for x, y in q]; edge = lambda x, s: (x, s * math.sqrt(max(0, hh * hh - max(0, abs(x - cx) - (hw - hh)) ** 2))); ring = [pill(cx, 0, hw, hh, k / 400) for k in range(400)]
    if big:
        V = [edge(x, -1 if i % 2 == 0 else 1) for i, x in enumerate((87, 107, 134, 158, 188, 219, 241, 270, 290))]; mid = [(V[i][0] + V[i + 1][0]) / 2 for i in (0, 7)]
        L = [V[i:i + 3] for i in range(7)] + [[V[0]] + [p for p in reversed(ring) if p[0] < V[0][0] or (p[0] < V[1][0] and p[1] > 0)] + [V[1]], [V[8]] + [p for p in ring if p[0] > V[8][0] or (p[0] > V[7][0] and p[1] > 0)] + [V[7]]]; H = (.985, .70, .115, .80, .47, .955, .30, .60, .055)
    else:
        an = [math.radians(v) for v in (-82, -22, 58, 120, 204)]; V = [(cx + hh * math.cos(a), hh * math.sin(a)) for a in an]; L = [V] + [[(cx + hh * math.cos(a + (b - a) % (2 * math.pi) * j / 20), hh * math.sin(a + (b - a) % (2 * math.pi) * j / 20)) for j in range(21)] for a, b in zip(an, an[1:] + an[:1])]; H = (.955, .52, .30, .115, .70, .055)
    m = Image.new("L", (w * K, h * K), 255); d = ImageDraw.Draw(m)
    for i, q in enumerate(L): d.polygon(to(q), fill=i)
    for q in L: q = to(q); d.line([*q, q[0]], fill=255, width=round(2.6 * K), joint="curve")       # свинец
    inside = Image.new("L", m.size, 0); ImageDraw.Draw(inside).polygon(to(ring), fill=1); i = np.where(np.asarray(inside) > 0, np.asarray(m), 255); g = np.random.default_rng(8); tex = np.zeros(i.shape, np.float32)
    for c, a in ((5, .6), (14, .4)): tex += np.asarray(Image.fromarray((g.random((c, c * 3 if big else c)) * 255).astype(np.uint8)).resize(m.size, Image.BICUBIC), np.float32) / 255 * a
    c = np.array([rgb(h_) for h_ in H] + [(0, 0, 0)], np.float32)[np.where(i == 255, len(H), i)] * (.46 + .42 * tex)[..., None]; far = np.array([math.hypot(np.mean([p[0] for p in q]) - cx, np.mean([p[1] for p in q]) + hh) for q in L] + [0.0]); return np.where(i == 255, len(H), i), c, far, np.asarray(inside) > 0


def glass(u, i):
    im = canvas(); T = path(3)[0]
    for (cx, hw, hh), t in zip((PILL, LIKE[3]), T):
        w = u - t; on, y = w >= 0, YB + dip(w); o = P([pill(cx, y, hw, hh, k / 160) for k in range(161)])
        if on:
            n, c, far, ins = window(hw > hh); e = w - far / 620; g = np.where(e >= 0, np.minimum(1, .15 + e / .16), 0); g[-1] = 1; fl = np.where(e >= 0, np.maximum(0, 1 - e / .24) * .62, 0); fl[-1] = 0; q = c * g[n][..., None] + 255 * fl[n][..., None]; q = np.dstack([np.clip(q, 0, 255), ins * 255.0]).astype(np.uint8); im.alpha_composite(Image.fromarray(q), (round((cx - X0) * K - q.shape[1] / 2), round((y - Y0) * K - q.shape[0] / 2)))
        ImageDraw.Draw(im).line(o, fill=(*((255,) * 3 if on else (170,) * 3), 255), width=round(2.2 * K), joint="curve")
        if hw > hh: bold(im, "SUBSCRIBE", 33, cx, y + 1.5, 1.0 if on else .72, (14, 8, 20))
        else: like(im, cx, y, .30, w, WHITE if on else (184, 184, 184), edge=(20, 6, 16) if on else None)
    return im


# ---------- сцена 14: дракон ----------
def worm(im, y, box, s, L, z, lit, shut):
    """Маленький дракон на рамке box: s — где голова (px от верха по часовой стрелке), L — длина тела. Бусины, чешуя, шипы и голова — как у большого, z — во сколько раз меньше."""
    cx, hw, hh = box; per = 4 * (hw - hh) + 2 * math.pi * hh; at = lambda q: np.array(pill(cx, y, hw, hh, q / per)); d = ImageDraw.Draw(im); st = 3.3; N = int(L / st); r0 = 14.5 * z; B_ = []
    for k in range(N): q = s - st * k; p = at(q); e = at(q + .8) - at(q - .8); e = e / (np.hypot(*e) + 1e-9); a = min(1.0, max(.30, (N + 1 - k) / 9)); B_.append((p, e, np.array([e[1], -e[0]]), r0 * a, q, k))       # нормаль — наружу
    disc = lambda p, r, c: A.dot(d, p[0], p[1], r, (*c, 255)); poly = lambda q, c: d.polygon(P(q), fill=(*c, 255)); col = lambda q, k: tuple(mix(tuple(int(v * (.50 + .45 * lit(q)[0]) + 6) for v in rgb(.36 + .92 * k * st / per)), WHITE, lit(q)[1]))
    for p, e, n, r, q, k in reversed(B_): disc(p, r + .9, mix(col(q, k), (0, 0, 0), .72))
    p, e, n, r, q, k = B_[-1]; c = mix((150, 126, 60), (255, 214, 86), lit(q)[0]); poly([p - e * 7.5, p + e * 1.0 + n * 3.6, p - e * 1.2, p + e * 1.0 - n * 3.6], c)       # кончик хвоста
    for p, e, n, r, q, k in reversed(B_):
        c = col(q, k)
        if k % 5 == 3 and r > .8 * r0: poly([p + n * r * .5 + e * 2.6, p + n * (r + 3.0) - e * .8, p + n * r * .5 - e * 2.6], mix((96, 92, 70), (244, 236, 200), lit(q)[0]))
        disc(p, r, mix(c, (0, 0, 0), .34) if (k // 2) % 3 == 0 else c); disc(p + n * r * .40, r * .32, mix(c, WHITE, .55))
    p, e, n, r, q, k = B_[0]; f, w_ = lit(q); h = .56 + .44 * f; c0 = p + e * 1.5; H = lambda a, b: c0 + e * a * z * 1.12 + n * b * z * 1.12; sh = lambda c: mix(tuple(int(v * h) for v in c), WHITE, w_ * .6)
    for v in (-1, 1): poly([H(-6, 13 * v), H(-20, 25 * v), H(-46, 30 * v), H(-22, 17 * v), H(-16, 9 * v)], sh((255, 238, 196)))
    J = [(-24, 14), (-12, 21), (4, 22), (18, 15), (34, 13), (43, 7), (43, -7), (34, -13), (18, -15), (4, -22), (-12, -21), (-24, -14)]; poly([H(a * 1.10, b * 1.14) for a, b in J], sh((10, 66, 34))); poly([H(a, b) for a, b in J], sh((86, 236, 128)))
    for v in (-1, 1): disc(H(6, 12.5 * v), 8.6 * z * 1.12, sh((10, 66, 34))); disc(H(6, 12.5 * v), 7.2 * z * 1.12, sh((60, 196, 100) if shut else (255, 232, 70))); (None if shut else disc(H(8, 12.5 * v), 3.2 * z * 1.12, (18, 12, 26))); disc(H(36, 5.0 * v), 2.3 * z, sh((10, 66, 34)))


def dragon(u, i):
    im = canvas(); T = path(14)[0]
    for box, t, z, open_, ahead in ((PILL, T[0], .345, .36, 34.0), (LIKE[14], T[1], .305, .34, 24.0)):
        cx, hw, hh = box; w = u - t; on, y = w >= 0, YB + dip(w); per = 4 * (hw - hh) + 2 * math.pi * hh; gap = open_ * per; tail = 43 * z * 1.12 - 3.0; g = (gap - tail) * ease(min(1, max(0, w) / .34)); s = ahead + 46 * w + g; L = per - gap + g
        o = P([pill(cx, y, hw, hh, k / 160) for k in range(161)]); d = ImageDraw.Draw(im)
        if on: d.polygon(o, fill=(*mix((8, 60, 34), rgb(.36), .34 * hit(w)), int(150 + 70 * hit(w))))
        d.line(o, fill=(*((46, 96, 66) if on else (58, 66, 62)), 255), width=round(1.6 * K), joint="curve")
        def lit(q, w=w, per=per): far = abs((q + per / 2) % per - per / 2); e = w - far / 760; return (min(1.0, e / .10), .60 * math.exp(-e / .13)) if e >= 0 else (0.0, 0.0)
        worm(im, y, box, s, L, z, lit, .30 < w < .62)
        if hw > hh: bold(im, "SUBSCRIBE", 32, cx, y + 1.5, 1.0 if on else .72, (4, 26, 14))
        else: like(im, cx, y, .27, w, WHITE if on else (184, 184, 184), edge=(4, 30, 16) if on else None)
    return im


# ---------- сцена 24: лёд ----------
WATER = (92, 186, 255); ICE = lambda v: np.where(v[..., None] < .5, np.array([16.0, 74, 204]) + np.array([70.0, 112, 48]) * (v[..., None] * 2), np.array([86.0, 186, 252]) + np.array([158.0, 64, 3]) * (v[..., None] * 2 - 1))       # цвета льда сцены
SIZE = 46.0; STEPS = 40; BURST = 2.55       # радиус маленькой снежинки; сколько шагов роста запомнить; смена погоды в сцене


@lru_cache(None)
def flake():
    """Рост настоящей снежинки сцены, уменьшенный: STEPS картинок RGBA."""
    import s6_snow as S
    s = S.Scene(); s.setup() if not hasattr(s, "LI") else None; z = SIZE / 470; n = round(S.WF * z * K); R = []; tip = np.asarray(s.z["tip"]); lo, hi = 30.0, float(tip.max())
    for q in range(STEPS):
        i = int(np.searchsorted(tip, lo + (hi - lo) * q / (STEPS - 1))); i = min(i, len(tip) - 1); a, b = np.zeros((S.WF, S.WF, 3), np.float32), np.full((S.WF, S.WF, 3), 255, np.float32)
        for f in (a, b): S.ice(f, s.F, s.Q, s.LI, s.RG, s.TF, float(s.z["S"][i]) + 1.0, 1e6, 0, 0, -1e5, 74.0, 0.0)
        al = 1 - (b - a).mean(2) / 255; m = [np.asarray(Image.fromarray(v.astype(np.float32)).resize((n, n), Image.BOX)) for v in (*a.transpose(2, 0, 1), al * 255)]; w = np.maximum(m[3] / 255, 1e-3); R.append(Image.fromarray(np.dstack([np.clip(m[0] / w, 0, 255), np.clip(m[1] / w, 0, 255), np.clip(m[2] / w, 0, 255), np.clip(m[3], 0, 255)]).astype(np.uint8)))
    return R


@lru_cache(None)
def slab():
    """Лёд овала: когда схватится точка (px от места удара, край зубцами, как у луча), её светлота, маска; иголки инея на рамке."""
    cx, hw, hh = PILL; w, h = 2 * (hw + 3), 2 * (hh + 3); Y, X = (np.mgrid[0:h * K, 0:w * K] + .5) / K; X = X - w / 2; Y = Y - h / 2; ins = np.hypot(np.maximum(np.abs(X) - (hw - hh), 0), Y) <= hh; rib = ((np.abs(X) - np.abs(Y) * .577) / 13.0) % 1; F = np.abs(X) + .55 * (Y + hh) + 9 * np.abs(rib - .5)
    v = .20 + .24 * rib + .10 * (Y < 0) - .06 * Y / hh + .16 * np.exp(-(Y / 1.3) ** 2); g = np.random.default_rng(24); per = 4 * (hw - hh) + 2 * math.pi * hh; Q = []
    for s in np.arange(0, per, 4.3): s += g.uniform(-1.2, 1.2); Q.append((s / per, g.uniform(-.42, .42), float(g.choice([3.2, 4.6, 6.4, 9.0], p=[.34, .32, .22, .12]) * g.uniform(.85, 1.15))))
    return F, ICE(np.clip(v, 0, .62)), ins, Q


def snow(u, i):
    im = canvas(); T = path(24)[0]
    for (cx, hw, hh), t in zip((PILL, LIKE[24]), T):
        w = u - t; on, y = w >= 0, YB + dip(w); o = P([pill(cx, y, hw, hh, k / 160) for k in range(161)]); more = 1 - math.exp(-max(0, u - BURST) / .16) if u > BURST else 0.0; d = ImageDraw.Draw(im); wet = mix((0, 0, 0), WATER, .80)
        if hw > hh:
            d.polygon(o, fill=(18, 52, 92, 150)); d.line(o, fill=(*wet, 255), width=round(2.0 * K), joint="curve")
            if on:
                F, c, ins, Q = slab(); R = 178 * (1 - (1 - min(1, w / .62)) ** 2); a = ins & (F < R); k = np.exp(-np.maximum(R - F, 0) / 9.0) * .85 * max(0.0, 1 - w / .9) + .45 * hit(u - BURST, .12); q = np.dstack([c + (255 - c) * np.clip(k, 0, 1)[..., None], a * 255.0]).astype(np.uint8); im.alpha_composite(Image.fromarray(q), (round((cx - X0) * K - q.shape[1] / 2), round((y - Y0) * K - q.shape[0] / 2))); d = ImageDraw.Draw(im)
                for s, tilt, ln in Q:                                                       # иней: иголка с двумя боковыми веточками
                    x0, y0 = pill(cx, y, hw, hh, s); x1, y1 = pill(cx, y, hw, hh, s + .002); e = math.atan2(y1 - y0, x1 - x0); far = math.hypot(x0 - cx, y0 - y + hh); g = 1 - (1 - min(1, max(0, (w - far / 330) / .30))) ** 2
                    if g <= 0: continue
                    l = ln * g * (1 + .55 * more); b = e - math.pi / 2 + tilt; tip = (x0 + l * math.cos(b), y0 + l * math.sin(b)); n = (math.cos(b + math.pi / 2) * .95, math.sin(b + math.pi / 2) * .95); d.polygon(P([(x0 + n[0], y0 + n[1]), tip, (x0 - n[0], y0 - n[1])]), fill=(214, 240, 255, 255))
                    if ln > 5.5: m = (x0 + l * .45 * math.cos(b), y0 + l * .45 * math.sin(b)); [d.line(P([m, (m[0] + l * .42 * math.cos(b + v), m[1] + l * .42 * math.sin(b + v))]), fill=(176, 222, 255, 255), width=round(1.0 * K)) for v in (-1.05, 1.05)]
                ice = min(1, w / .5); d.line(o, fill=(*mix(wet, (232, 247, 255), ice), 255), width=round(2.0 * K), joint="curve")
            bold(im, "SUBSCRIBE", 33, cx, y + 1.5, 1.0 if on else .72, (8, 32, 86))
        else:
            gone = min(1.0, max(0.0, w / .30)); al = 1 - gone; d.polygon(o, fill=(18, 52, 92, int(150 * al))); d.line(o, fill=(*wet, int(255 * al)), width=round(2.0 * K), joint="curve")
            if on: g = .80 * (1 - (1 - min(1, w / .55)) ** 2) + .20 * more; q = flake()[min(STEPS - 1, int(g * (STEPS - 1) + .5))]; im.alpha_composite(q, (round((cx - X0) * K - q.width / 2), round((y - Y0) * K - q.height / 2)))
            like(im, cx, y, .30, w, WHITE if on else (184, 204, 220), edge=(8, 40, 110) if on else None)
    return im


SKIN = {3: (236, 240, 255), 14: (255, 206, 84), 24: (206, 234, 255)}


def ball(k, u):
    x, y = A.ball_at(k, u); T, X, Y, *_ = path(k); r = path(k)[6]
    if not (-r - 40 < x < BW + r and Y0 - r < y < Y0 + BH + r + 200): return None
    im = canvas(); d = ImageDraw.Draw(im)
    if k == 3 and u > T[0]: j = int(u > T[1]); a = .7 * (1 if not j else max(0.0, 1 - (u - T[1]) / .5)); d.line(P([(X[j], Y[j] + r), (x, y)]), fill=(255, 255, 255, int(255 * a)), width=round(1.6 * K))       # линия полёта от последнего удара, как в сцене
    bead(d, x, y, r, SKIN[k]); return im


def part(k): return next(iter(sorted(OUT.glob(f"p{k:02d}_*.mp4"))))
A.OUT = OUT; A.EXTRA = STITCH; A.START = {k: SCENE[k] + LOCAL[k] for k in SCENE}; A.t0 = lambda k: LOCAL[k] / FPS; A.path = path; A.THEME = {3: glass, 14: dragon, 24: snow}; A.ball = ball; A.master = lambda k, a: (part(k), LOCAL[k])

if __name__ == "__main__":
    if sys.argv[1] == "look": A.look(OUT / sys.argv[2])
    if sys.argv[1] == "put": A.put(OUT / sys.argv[2], OUT / sys.argv[3], [int(v) for v in sys.argv[4:]])
