"""Подписка и лайк внутри «Удильщика» (приказ пользователя: «добавь но не так часто можно одну на на начале другую в середине третью в конце где нибудь»).
Размер, место под счётчиком и прыгающий шарик — как в «Акуле» и «Драконе» (s3_cta.py), рисунок — из самой сцены, звук нажатий свой.
  №3  (s35) — два куска калейдоскопа: цветные стёклышки; от удара стекло поворачивается и узор меняется;
  №14 (s33) — две тележки на квадратных колёсиках приезжают по своей волнистой дорожке; удар прижимает их к дороге, и краска заливает борт;
  №27 (s25) — табличка на удочке самого удильщика, она нарисована в сцене (s7_bigger.py).
  Из первой версии остались рисунки s30 (дощечка на пруду) и s06 (кожа хамелеона): этих сцен в ролике больше нет.
python3 s7_cta.py look → out/s2d07/cta_look.jpg;   сами вставки собирает s7_join.py"""
import math, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import s3_cta as A
from s3_cta import BH, BW, FPS, K, LEN, P, WHITE, X0, Y0, bead, canvas, dip, dot, ease, hit, like, mix, pill, word
from s3_base import HERE

OUT = HERE / "out" / "s2d07"; WHERE = {"s35": 5.20, "s33": 2.10}; HITS = {"s30": (1.24, 1.98), "s06": (1.22, 1.93), "s35": (1.24, 1.95), "s33": (1.32, 1.92)}      # файл сцены: с какой секунды идёт вставка (4 с); когда шарик нажимает
BIG, SMALL = (188.0, 122, 28), (353.0, 28, 28); YB = {"s30": 946.0, "s06": 985.0, "s35": 985.0, "s33": 958.0}; R = 10.0; WL, SPLASH = 963.0, .685             # кнопки: середина, полуширина, полувысота; WL — вода пруда


def bold(im, t, size, x, y, ink, a=1.0, w=1.6, rot=0.0):
    """Надпись с тёмным кантом: читается на любом рисунке."""
    m = word(t, size); b = Image.new("L", (m.width + 8 * K, m.height + 8 * K), 0); b.paste(m, (4 * K, 4 * K)); b = b.rotate(rot, Image.BICUBIC, expand=True) if rot else b; e = b.filter(ImageFilter.GaussianBlur(w * K * .7)).point(lambda v: min(255, v * 5)); o = (round((x - X0) * K - b.width / 2), round((y - Y0) * K - b.height / 2))
    for q, c in ((e, ink), (b, WHITE)): im.paste(Image.new("RGBA", b.size, (*c, 255)), o, q.point(lambda v: int(v * a)))


def yy(k, j, u):
    """Высота середины кнопки j: качка на воде, прогиб от своего удара и лёгкая волна от соседнего."""
    T = HITS[k]; own = dip(u - T[j]); s = 2.4 * math.sin(2.3 * u + 1.4 * j) if k == "s30" else 0.0; return YB[k] + s + own * (1.5 if k == "s30" else 1.0) + (.45 * dip(u - T[1 - j] - .20) if k == "s30" else 0.0)


@lru_cache(None)
def path(k): T = HITS[k]; X = [BIG[0], SMALL[0]]; g, vi, vo = {"s30": (1050, 330, 285), "s33": (1000, 296, 270)}.get(k, (1000, 325, 275)); return T, X, [yy(k, j, T[j]) - 28 - {"s30": 1, "s33": 1.4, "s35": 1.2}.get(k, .4) - R for j in (0, 1)], g, vi, vo, R, (X[1] - X[0]) / (T[1] - T[0])


# ---------- №3: дощечка и спил бревна на пруду ----------
WOOD, DARK, INK, RED = (178, 118, 66), (108, 64, 34), (24, 14, 12), (222, 38, 44); SEA = (12, 48, 80)


def drift(u): return -430 * (1 - ease(min(1, u / .95))) - 470 * ease(min(1, max(0, (u - 3.0) / 1.0))) ** 1.2      # приплыли слева и уплыли обратно


@lru_cache(None)
def grain(): g = np.random.default_rng(3); return [(g.uniform(-118, 60), g.uniform(-20, 23), g.uniform(30, 90), g.uniform(-1.4, 1.4)) for _ in range(15)]


def raft(u, i):
    im = canvas(); T = HITS["s30"]; dx = drift(u); water = Image.new("RGBA", im.size, (0, 0, 0, 0)); wd = ImageDraw.Draw(water)
    for j, (cx, hw, hh) in enumerate((BIG, SMALL)):                                  # круги по воде — под досками
        w = u - T[j]
        for e in (0, .16):
            q = (w - e) / .95
            if 0 < q < 1: rx, ry = hw + 210 * q, 5 + 17 * q; wd.arc((*P([(cx + dx - rx, WL + 6 - ry)])[0], *P([(cx + dx + rx, WL + 6 + ry)])[0]), 0, 360, fill=(150, 214, 255, int(200 * (1 - q) ** 1.5)), width=round(2.0 * K))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rectangle((0, round((WL + 1 - Y0) * K), im.width, im.height), fill=255); water.putalpha(ImageChops.multiply(water.split()[3], m)); im.alpha_composite(water); L = canvas(); d = ImageDraw.Draw(L)
    for j, (cx, hw, hh) in enumerate((BIG, SMALL)):
        w = u - T[j]; y = yy("s30", j, u); a = math.radians(1.3 * math.sin(1.9 * u + 2 * j) + (2.2 * math.exp(-w / .22) * math.sin(w * 17) if w > 0 else 0)) * (1 if j == 0 else 3); c, s = math.cos(a), math.sin(a); t = lambda q: P([(cx + dx + p * c - r * s, y + p * s + r * c) for p, r in q]); paint = 14 + 330 * ease(min(1, w / .42)) if w >= 0 else 0
        if j == 0:
            g = np.random.default_rng(1); E = [(-hw + 2, -hh + 5), (-hw + 10, -hh)] + [(p, -hh + g.uniform(-.8, 1.2)) for p in np.linspace(-hw + 24, hw - 24, 9)] + [(hw - 10, -hh), (hw - 2, -hh + 6), (hw, 0), (hw - 3, hh - 6), (hw - 12, hh)] + [(p, hh + g.uniform(-1.2, .8)) for p in np.linspace(hw - 24, -hw + 24, 9)] + [(-hw + 11, hh), (-hw + 2, hh - 6), (-hw, 0)]
            def face(base, low, line, d_): d_.polygon(t(E), fill=(*base, 255)); d_.polygon(t([(-hw + 3, 12), (hw - 3, 12), (hw - 4, hh - 5), (hw - 13, hh - 1), (-hw + 13, hh - 1), (-hw + 4, hh - 5)]), fill=(*low, 255)); [d_.line(t([(p, r), (p + l * .5, r + b), (min(hw - 8, p + l), r)]), fill=(*line, 255), width=round(1.5 * K), joint="curve") for p, r, l, b in grain()]
            face(WOOD, mix(WOOD, DARK, .45), mix(WOOD, DARK, .8), d)
            if w >= 0:                                                               # краска бежит от места удара
                q = canvas(); face(mix(RED, WHITE, .45 * hit(w)), mix(RED, (90, 6, 20), .45), mix(RED, (90, 6, 20), .75), ImageDraw.Draw(q)); m = Image.new("L", q.size, 0); x_, y_ = t([(0, -hh)])[0]; r_ = paint * K; ImageDraw.Draw(m).ellipse((x_ - r_, y_ - r_, x_ + r_, y_ + r_), fill=255); L.paste(q, (0, 0), ImageChops.multiply(m, q.split()[3])); d = ImageDraw.Draw(L)
            d.line([*t(E), *t(E)[:2]], fill=(*INK, 255), width=round(3.0 * K), joint="curve")
            for b in (-hw + 17, hw - 17):                                             # верёвки
                d.polygon(t([(b - 5, -hh - 3), (b + 5, -hh - 3), (b + 5, hh + 3), (b - 5, hh + 3)]), fill=(232, 206, 150, 255)); [d.line(t([(b - 5, r + 5), (b + 5, r)]), fill=(150, 112, 62, 255), width=round(1.4 * K)) for r in range(-26, 27, 8)]; q = t([(b - 5, -hh - 3), (b + 5, -hh - 3), (b + 5, hh + 3), (b - 5, hh + 3)]); d.line([*q, *q[:2]], fill=(*INK, 255), width=round(1.8 * K), joint="curve")
            bold(L, "SUBSCRIBE", 31, cx + dx, y + 1.0, INK, rot=-math.degrees(a))
        else:
            o = lambda r, col, x_=0.0, y_=0.0: dot(d, cx + dx + x_, y + y_, r, (*col, 255)); on = ease(min(1, max(0, w) / .16)) if w >= 0 else 0.0; body = mix((226, 180, 122), mix(RED, WHITE, .45 * hit(w)), on); o(hh + 1.6, INK); o(hh - .8, mix(DARK, (120, 18, 26), on)); o(hh - 5.2, body); [(o(r, mix(body, DARK, .42), .8, .6), o(r - 1.5, body, .8, .6)) for r in (19.0, 13.5, 8.0)]; [d.line(t([(hh * .55 * math.cos(b), hh * .55 * math.sin(b)), (hh * .80 * math.cos(b), hh * .80 * math.sin(b))]), fill=(*mix(body, DARK, .6), 255), width=round(1.5 * K)) for b in (.5, 2.2, 4.4)]; like(L, cx + dx, y, .30, w, WHITE, rot=a, edge=(*INK, 255))
    wave = [(x, WL + 1.6 * math.sin(x / 23 + 2.6 * u) + 1.0 * math.sin(x / 9 - 3.3 * u)) for x in range(-20, BW + 21, 5)]; m = Image.new("L", L.size, 0); ImageDraw.Draw(m).polygon(P([*wave, (BW + 20, BH + Y0 + 9), (-20, BH + Y0 + 9)]), fill=170); al = L.split()[3]; L.paste(Image.new("RGBA", L.size, (*SEA, 255)), (0, 0), ImageChops.multiply(m, al)); L.putalpha(al); im.alpha_composite(L); d = ImageDraw.Draw(im)
    for cx, hw, hh in (BIG, SMALL): q = [p for p in wave if cx + dx - hw - 9 <= p[0] <= cx + dx + hw + 9]; len(q) > 2 and d.line(P(q), fill=(176, 226, 255, 235), width=round(2.4 * K), joint="curve")      # пенка у бортов
    g = np.random.default_rng(9); w = u - T[1] - SPLASH; x_ = SMALL[0] + path("s30")[7] * SPLASH                      # шарик нырнул
    for q in ((w / .8, (w - .14) / .8) if w > 0 else ()): 0 < q < 1 and d.arc((*P([(x_ - 14 - 90 * q, WL + 4 - 2 - 11 * q)])[0], *P([(x_ + 14 + 90 * q, WL + 4 + 2 + 11 * q)])[0]), 0, 360, fill=(150, 214, 255, int(210 * (1 - q) ** 1.5)), width=round(2.0 * K))
    for x, vx, vy, r in zip(g.uniform(-1, 1, 11), g.uniform(-60, 60, 11), g.uniform(110, 290, 11), g.uniform(1.8, 4.2, 11)):
        yq = WL - vy * w + 450 * w * w
        if w > 0 and yq < WL + 3: dot(d, x_ + 8 * x + (vx + 40 * x) * w, yq, r, (164, 220, 255, 255))
    for j, (cx, hw, hh) in enumerate((BIG, SMALL)):
        w = u - T[j]
        for x, vx, vy, r in zip(g.uniform(-1, 1, 12), g.uniform(-50, 50, 12), g.uniform(110, 265, 12), g.uniform(1.8, 4.0, 12)):
            yq = WL - vy * w + 450 * w * w
            if w > 0 and yq < WL + 3: dot(d, cx + dx + x * hw + (vx + 70 * x) * w, yq, r, (164, 220, 255, 255))
    return im


# ---------- №14: кожа хамелеона ----------
@lru_cache(None)
def skin(big):
    """Капсула в коже: координаты, свет с чешуёй, узор спокойной кожи (настоящий, из сцены), пятна божьей коровки."""
    import s7_cham as S
    cx, hw, hh = BIG if big else SMALL; w, h = int(2 * (hw + 6)), int(2 * (hh + 6)); Y, X = (np.mgrid[0:h * K, 0:w * K].astype(np.float32) + .5) / K; X -= w / 2; Y -= h / 2; ex = X - np.clip(X, -(hw - hh), hw - hh); D = np.hypot(ex, Y); nx, ny = ex / hh * .9, Y / hh * .9; nz = np.sqrt(np.maximum(.05, 1 - nx * nx - ny * ny)); light = .50 + .62 * np.maximum(0, -.42 * nx - .62 * ny + .66 * nz)
    a, b = X / 5.2, Y / 4.6; b0 = np.floor(b); a = a + .5 * (b0 % 2); sc = np.hypot(a - np.floor(a) - .5, b - b0 - .5); light = light * (1.06 - .34 * np.clip(sc * 2 - .45, 0, 1)); F = S.field(0, 60 + big)[-1]; z = .42; i = np.clip(((X + hw + 30) / z / S.CELL).astype(int), 0, S.NS - 1); j = np.clip((Y / z / S.CELL + S.NT / 2).astype(int), 0, S.NT - 1); v = F[j, i]; q = np.clip((v - .55) * 4, 0, 1)[..., None]; u_ = np.clip((Y / z - 8) / 55, 0, 1)[..., None]; calm = np.array([92.0, 192, 66]) + np.array([-40.0, -62, 2]) * q + np.array([72.0, 34, 30]) * u_
    spots = [(-92, -17, 9), (-60, 21, 8), (-20, -23, 7), (24, 23, 8), (62, -22, 8), (96, 13, 9), (-108, 12, 6), (106, -13, 6)] if big else [(-17, -14, 7), (17, -13, 7), (-15, 17, 6.5), (17, 16, 7)]; m = np.zeros(X.shape, np.float32)
    for x, y, r in spots: m = np.maximum(m, np.clip((r - np.hypot(X - x, Y - y)) * 1.6 + .5, 0, 1))
    red = np.array([236.0, 38, 36]) * (1 - m[..., None]) + np.array([26.0, 10, 14]) * m[..., None]; return X, Y, D, light.astype(np.float32), calm.astype(np.float32), red.astype(np.float32)


def eye(im, x, y, u, r=13.0):
    """Глаз-башенка следит за шариком."""
    bx, by = A.ball_at("s06", u); d = ImageDraw.Draw(im); e = np.array([bx - x, by - y]); e = e / max(1e-6, np.hypot(*e)) * 4.2; dot(d, x, y, r + 1.8, (10, 13, 16, 255)); return d, e


def capsule(u, i):
    im = canvas(); T = HITS["s06"]
    for big, t in ((True, T[0]), (False, T[1])):
        cx, hw, hh = BIG if big else SMALL; X, Y, D, light, calm, red = skin(big); w = u - t; y = yy("s06", 0 if big else 1, u); tau = w - np.hypot(X, Y + hh) / 460; e = np.clip(tau * 14 + .5, 0, 1)[..., None] if w >= 0 else 0.0; c = (calm * (1 - e) + red * e) * light[..., None]
        if w >= 0: g = (np.exp(-(tau * 13) ** 2) * .72)[..., None]; c = c + (255 - c) * g
        k = np.clip((3.0 - (hh - D)) * 1.2, 0, 1)[..., None]; c = c * (1 - k) + np.array([10.0, 13, 16]) * k; al = np.clip((hh + .5 - D) * K / 2 + .5, 0, 1) * 255; q = np.dstack([np.clip(c, 0, 255), al]).astype(np.uint8); im.alpha_composite(Image.fromarray(q), (round((cx - X0) * K - q.shape[1] / 2), round((y - Y0) * K - q.shape[0] / 2)))
        if big:
            ex, ey, r = cx - hw + 21, y - 3, 12.5; d, v = eye(im, ex, ey, u, r); on = float(np.clip(w * 5 - .4, 0, 1)); base = mix((112, 206, 78), (240, 60, 52), on); [dot(d, ex + v[0] * f, ey + v[1] * f, r * z, (*mix(base, (10, 13, 16), k_), 255)) for f, z, k_ in ((0, 1.0, 0), (.25, .84, .22), (.4, .74, 0))]; dot(d, ex + v[0] * .9, ey + v[1] * .9, 5.4, (12, 12, 18, 255)); dot(d, ex + v[0] * .9 - 1.6, ey + v[1] * .9 - 1.9, 1.7, (255, 255, 255, 255)); bold(im, "SUBSCRIBE", 30, cx + 14, y + 1.2, (12, 14, 16))
        else: like(im, cx, y, .30, w, WHITE, edge=(12, 14, 16, 255))
    return im


# ---------- №3: стёклышки калейдоскопа ----------
@lru_cache(None)
def shards(big):
    """Капсула, выложенная треугольными стёклами: номер стекла в каждой точке, его тон и яркость, свет у края."""
    cx, hw, hh = BIG if big else SMALL; w, h = int(2 * (hw + 6)), int(2 * (hh + 6)); Y, X = (np.mgrid[0:h * K, 0:w * K].astype(np.float32) + .5) / K; X -= w / 2; Y -= h / 2; ex = X - np.clip(X, -(hw - hh), hw - hh); D = np.hypot(ex, Y); S = 25.5; v = 2 * (Y + 4) / (math.sqrt(3) * S); q = (X + 5) / S - v / 2; i, j = np.floor(q), np.floor(v); a, b = q - i, v - j; up = a + b < 1; e = np.minimum(np.minimum(np.where(up, a, 1 - a), np.where(up, b, 1 - b)), np.abs(1 - a - b)) * S * math.sqrt(3) / 2; n = i * 12.9898 + j * 78.233 + up * 37.719; h1, h2 = np.modf(np.abs(np.sin(n) * 43758.5453))[0], np.modf(np.abs(np.sin(n * 1.7 + 1) * 24634.6345))[0]; g = np.where(up, .80 + .30 * b, 1.08 - .30 * b); return D, e, h1, h2, g


def glasses(u, i):
    im = canvas(); T = HITS["s35"]
    for big, t in ((True, T[0]), (False, T[1])):
        cx, hw, hh = BIG if big else SMALL; D, e, h1, h2, g = shards(big); w = u - t; y = yy("s35", 0 if big else 1, u); turn = ease(min(1.0, max(0.0, w) / .55)) if w >= 0 else 0.0; H1 = (h1 + (.18 + .64 * h2) * turn) % 1; hue = (.47 + .53 * H1) % 1; p = np.stack([np.clip(np.abs((hue * 6 + o) % 6 - 3) - 1, 0, 1) for o in (0, 4, 2)], 2); c = (p * .72 + .12) * (.62 + .34 * h2)[..., None] * g[..., None] * 255; c = c + (255 - c) * (np.clip(1.5 - e, 0, 1) * .42)[..., None]; f = .62 * hit(w); c = c + (255 - c) * f
        c = c * (1 - .20 * np.clip((hh - 4 - D) / hh, 0, 1)[..., None] * (1 if big else .4)); k = np.clip((3.2 - (hh - D)) * 1.6, 0, 1)[..., None]; c = c * (1 - k) + np.array([246.0, 249, 255]) * k; al = np.clip((hh + .5 - D) * K / 2 + .5, 0, 1) * 255; q = np.dstack([np.clip(c, 0, 255), al]).astype(np.uint8); im.alpha_composite(Image.fromarray(q), (round((cx - X0) * K - q.shape[1] / 2), round((y - Y0) * K - q.shape[0] / 2)))
        if big: bold(im, "SUBSCRIBE", 32, cx, y + 1.2, (12, 16, 40), w=2.1)
        else: like(im, cx, y, .30, w, WHITE, edge=(12, 16, 40, 255))
    return im


# ---------- №14: тележки на квадратных колёсиках ----------
RW, AX = 10.0, 1004.0; PER = 2 * RW * math.asinh(1.0)                              # полусторона колеса, высота оси, шаг волны дороги


def tray(u, i):
    """Дорога — цепная линия, как в самой сцене: ось едет ровно, квадрат перекатывается с грани на грань."""
    im = canvas(); T = HITS["s33"]; dx = drift(u); L = canvas(); d = ImageDraw.Draw(L); xs = np.arange(-24, 500, 1.0); rel = (xs + PER / 2) % PER - PER / 2; ry = AX + RW * np.cosh(rel / RW); q = list(zip(xs, ry)); d.polygon(P([*q, (500, AX + 27), (-24, AX + 27)]), fill=(96, 22, 28, 255)); d.line(P(q), fill=(255, 98, 92, 255), width=round(3.0 * K), joint="curve"); m = np.clip((455 - (np.arange(L.width) + .5) / K) / 130, 0, 1) * min(1.0, u / .35, (LEN / FPS - u) / .35); a = np.asarray(L).copy(); a[..., 3] = (a[..., 3] * m[None]).astype(np.uint8); im.alpha_composite(Image.fromarray(a)); d = ImageDraw.Draw(im); INK_ = (10, 10, 16, 255)
    for j, ((cx, hw, hh), body) in enumerate(((BIG, (226, 40, 46)), (SMALL, (44, 122, 240)))):
        w = u - T[j]; y = yy("s33", j, u); cx = cx + dx; ax = (cx - hw + 26, cx + hw - 26) if j == 0 else (cx - 15, cx + 15)
        if j: d.line(P([(cx - hw - 4, AX - 13), (BIG[0] + dx + BIG[1] + 4, AX - 13)]), fill=(150, 156, 172, 255), width=round(3.4 * K))      # сцепка
        d.line(P([(ax[0], AX), (ax[1], AX)]), fill=(150, 156, 172, 255), width=round(3.0 * K))
        for x in ax:
            d.line(P([(x, AX), (x, y + 10)]), fill=(150, 156, 172, 255), width=round(4.0 * K)); n = math.floor((x + PER / 2) / PER); th = n * math.pi / 2 + math.atan(math.sinh((x - n * PER) / RW)); q = [(x + RW * math.sqrt(2) * math.cos(th + math.pi / 4 + p * math.pi / 2), AX + RW * math.sqrt(2) * math.sin(th + math.pi / 4 + p * math.pi / 2)) for p in range(4)]; d.polygon(P(q), fill=(*body, 255)); d.line([*P(q), *P(q)[:2]], fill=(*mix(body, WHITE, .55), 255), width=round(2.2 * K), joint="curve"); dot(d, x, AX, 2.4, (255, 255, 255, 255))
        box = lambda g_: (*P([(cx - hw + g_, y - hh + g_)])[0], *P([(cx + hw - g_, y + hh - g_)])[0]); r_ = (12 if j == 0 else 11) * K; d.rounded_rectangle(box(-1.4), r_ + 2, fill=(236, 239, 247, 255)); d.rounded_rectangle(box(2.2), r_ - 8, fill=(52, 56, 70, 255))
        if w >= 0:
            q = canvas(); qd = ImageDraw.Draw(q); qd.rounded_rectangle(box(2.2), r_ - 8, fill=(*mix(body, WHITE, .5 * hit(w)), 255)); M_ = Image.new("L", q.size, 0); rr = (12 + 330 * ease(min(1, w / .40))) * K; x_, y_ = P([(cx, y - hh)])[0]; ImageDraw.Draw(M_).ellipse((x_ - rr, y_ - rr, x_ + rr, y_ + rr), fill=255); im.paste(q, (0, 0), ImageChops.multiply(M_, q.split()[3])); d = ImageDraw.Draw(im)
        if j == 0: bold(im, "SUBSCRIBE", 31, cx, y + 1.0, INK_[:3])
        else: like(im, cx, y, .30, w, WHITE, edge=INK_)
        d = ImageDraw.Draw(im)
    return im


THEME = {"s35": glasses, "s33": tray}


def ball(k, u):
    x, y = A.ball_at(k, u)
    if not (-R - 40 < x < BW + R and Y0 - R < y < Y0 + BH + R): return None
    im = canvas(); d = ImageDraw.Draw(im); m = Image.new("L", im.size, 0)
    if k == "s30":
        bead(d, x, y, R, (255, 206, 58)); w = u - HITS[k][1]                          # упал в воду: ниже поверхности он уже синий
        if w > SPLASH: return None
        return im
    if k in ("s35", "s33"): bead(d, x, y, R, {"s35": (74, 226, 255), "s33": (255, 206, 58)}[k]); return im
    a = 5.2 * u; dot(d, x, y, R, (70, 6, 10, 255)); dot(d, x, y, R * .88, (238, 40, 38, 255))
    for q in (.4, 2.5, 4.6): dot(d, x + R * .50 * math.cos(q + a), y + R * .50 * math.sin(q + a), R * .24, (22, 8, 12, 255))
    dot(d, x - R * .28, y - R * .34, R * .20, WHITE); return im


def frame(a):
    """Кадр n вставки: RGBA с обычной прозрачностью, BW×BH."""
    k, n = a; A.path = path; u = n / FPS
    def flat(im): q = np.asarray(im, np.float32); al = q[..., 3:] / 255; return np.concatenate([q[..., :3] * al, al], 2).reshape(BH, K, BW, K, 4).mean((1, 3))
    q = flat(THEME[k](u, n)) * (1.0 if k in ("s30", "s33") else ease(A.fade(u))); b = ball(k, u)
    if b is not None: b = flat(b); q = b + q * (1 - b[..., 3:])
    al = q[..., 3:]; return np.concatenate([np.clip(q[..., :3] / np.maximum(al, 1e-6), 0, 255), al * 255], 2).round().astype(np.uint8)


def clip(k):
    """Вставка целиком: видео с прозрачностью, место и первый кадр в сцене."""
    o = OUT / f"cta_{k}.mov"; src = HERE / "s7_cta.py"
    if not o.exists() or o.stat().st_mtime < src.stat().st_mtime:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{BW}x{BH}", "-r", "60", "-i", "-", "-c:v", "qtrle", str(o)], stdin=subprocess.PIPE)
        with Pool(4) as x: [p.stdin.write(q.tobytes()) for q in x.imap(frame, [(k, n) for n in range(LEN)], 4)]
        p.stdin.close(); assert p.wait() == 0
    return o, X0, Y0, round(WHERE[k] * FPS)


def sound(k):
    """Звук нажатий: [(секунда сцены, моно, громкость, сторона)]. Стёклышки: круглый «динь» и перебор граней; тележка: деревянный «ток», рессора и мелкий перестук колёс."""
    from s4_voice import hiss, mix as blend, modes
    from s6_voice import bend
    T = [WHERE[k] + t for t in HITS[k]]; o = []; g = np.random.default_rng(3)
    if k == "s35":
        for j, t in enumerate(T): o += [(t, blend(.62 * modes((988, 1319)[j], ((1, 1, .11), (2.41, .26, .04), (4.6, .07, .02)), .0012, .5), .60 * bend(250, 150, .010, .026, .12, att=.001, up=(1, .3, .1))), .17, -.55 + .2 * j)] + [(t + .045 + .034 * i, modes(1180 * 2 ** (g.uniform(-.2, .5)), ((1, 1, .014), (2.7, .3, .006)), .0006, .06), .050 - .004 * i, -.75 + .07 * i) for i in range(9 - 4 * j)]
        return o
    if k == "s33":
        for j, t in enumerate(T): o += [(t, blend(.85 * modes((236, 312)[j], ((1, 1, .034), (2.57, .42, .016), (4.95, .16, .007)), .0008, .18), .40 * hiss(320, 1500, .0050, .0004)), .22, -.55 + .2 * j), (t + .05, bend(150, 232 + 40 * j, .030, .040, .16, att=.005, up=(1, .4, .15)), .13, -.5 + .2 * j)]
        for v in np.arange(.10, 3.95, .001):                                         # колёсики шагают, пока тележка едет: по «ток» на каждую грань
            a, b = drift(v), drift(v + .001)
            if math.floor((188 + a) / PER) != math.floor((188 + b) / PER) and (not o or v + WHERE[k] - o[-1][0] > .030 or o[-1][2] > .1): o.append((v + WHERE[k], modes(g.uniform(470, 560), ((1, 1, .010), (2.57, .4, .005)), .0007, .05), .040, -.8 + .5 * min(1, v / .95) - .5 * max(0, v - 3)))
        return o
    if k == "s30":
        for j, t in enumerate(T): o += [(t, blend(.9 * modes((262, 344)[j], ((1, 1, .030), (2.6, .5, .014), (4.9, .2, .006)), .0007, .16), .35 * hiss(260, 1100, .0055, .0004)), .22, -.55 + .2 * j), (t + .035, bend(210, 520 + 90 * j, .030, .034, .15, att=.004, up=(1, .3, .1)), .15, -.5 + .2 * j)] + [(t + .16 + .055 * i + g.uniform(0, .02), bend(g.uniform(420, 640), g.uniform(800, 1100), .010, .012, .06, att=.001, up=(1, .2, .05)), .06 - .008 * i, g.uniform(-.8, -.1)) for i in range(5)]
        o.append((T[1] + SPLASH, bend(240, 640, .022, .036, .16, att=.002, up=(1, .2, .05)), .13, -.2))
    else:
        for j, t in enumerate(T): o += [(t, blend(bend(176, 330 + 60 * j, .018, .040, .17, att=.0012, up=(1, .45, .18)), .25 * hiss(260, 1200, .0060, .0004)), .22, -.55 + .2 * j)] + [(t + .030 + .021 * i, modes(520 + 55 * i + 120 * j, ((1, 1, .008), (2.3, .3, .004)), .0005, .04), .075 - .004 * i, -.7 + .05 * i) for i in range(12 - 5 * j)]
    return o


def look():
    s = Image.new("RGB", (1200, 2 * 2 * 175), (90, 90, 96)); M = {k: f"{k}_master.mp4" for k in THEME}; A.path = path
    for a, k in enumerate(THEME):
        T = HITS[k]
        for b, u in enumerate((.55, T[0] - .06, T[0] + .06, T[0] + .30, T[1] + .08, T[1] + .45, 3.0, 3.6)):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{WHERE[k] + round(u * FPS) / FPS - .004:.4f}", "-i", str(OUT / M[k]), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; f = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3)).convert("RGBA"); w = Image.new("RGBA", f.size, (0, 0, 0, 0)); w.paste(Image.fromarray(frame((k, round(u * FPS)))), (X0, Y0)); f = Image.alpha_composite(f, w); s.paste(f.convert("RGB").crop((0, 760, 590, 1080)).resize((298, 162), Image.LANCZOS), (b % 4 * 300, (2 * a + b // 4) * 175))
    s.save(OUT / "cta_look.jpg", quality=84); print(OUT / "cta_look.jpg")


if __name__ == "__main__": look()
