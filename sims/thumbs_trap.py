"""Обложка s2d02 (плоский 2D): чёрный фон, тонкий белый круг, внизу капкан LOVE TRAP — голова демона служит осью, на каждой челюсти по жёлтому
глазу. Слева один испуганный моти, справа — гора шаров радугой (нарисовано ровно 8 000, как в механике №1).
Запуск: python3 thumbs_trap.py ["1 TRILLION"]  →  out/s2d02/thumb_trap.jpg (1920×1080) и проверка в мелком размере thumb_trap_check.jpg"""
import colorsys, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.spatial import cKDTree
import trap_art as TA
from mochi_style import W, H, CX, CY
from sakura_branch import draw_branch, flower

HERE = Path(__file__).parent; OUT = HERE / "out" / "s2d02"; FAT = HERE / "fonts" / "LuckiestGuy-Regular.ttf"                 # Luckiest Guy, лицензия Apache 2.0
HW, C0, RC = 954, (477.0, 603.0), 464.0                                       # половина 1080p, центр и радиус круга
CE, CA = dict(ph=22.5, rho=396.0, er=47.0), dict(rho=366.0, r=69.0)             # на обложке глаза и голова-ось крупнее, чем в ролике
HUNGRY = dict(lid=.80, brow=1.0, gx=0.0, gy=-1.0, pup=.42)                     # глаза вверх на добычу, хитрый оскал
PANIC = dict(lid=1.0, brow=-1.0, gx=0.0, gy=0.0, dizzy=1.0, mouth=1.0)            # объелся: глаза-спирали


def heap(count, floor, seed=5, it=16, grains=15):
    """Ровно count равных шаров в круге над пастью: зёрна плотной укладки под разными углами, как в настоящей куче; стыки зёрен «залечены» — каждой точке поровну места."""
    rg = np.random.default_rng(seed); e = 1.5; g = np.stack(np.meshgrid(np.arange(0, HW, e), np.arange(100, 1080, e)), -1).reshape(-1, 2); c = np.array(C0); RB = RC + 3.0; inside = lambda p: (np.hypot(*(p - c).T) < RB) & (floor(p) > 0); g = g[inside(g)]; st = math.sqrt(2 * len(g) * e * e / math.sqrt(3) / count); G = g[rg.choice(len(g), grains, False)]; T0 = cKDTree(G); P = []
    for k in range(grains):                                                    # у каждого зерна своя решётка
        a = rg.uniform(0, math.pi / 3); u, v = np.meshgrid(np.arange(-130, 131), np.arange(-130, 131)); q = np.stack([(u + v * .5).ravel(), (v * math.sqrt(3) / 2).ravel()], 1) * st; q = q @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + G[k]; q = q[inside(q)]; P.append(q[T0.query(q)[1] == k])
    P = np.concatenate(P)
    while len(P) > count: P = np.delete(P, np.argmin(cKDTree(P).query(P, 2)[0][:, 1]), 0)          # лишние убираем там, где тесно
    while len(P) < count: P = np.vstack([P, g[np.argmax(cKDTree(P).query(g)[0])]])                 # недостающие — в самые большие дырки
    for k in range(it):
        i = cKDTree(P).query(g, workers=2)[1]; n = np.maximum(np.bincount(i, minlength=count), 1); P = np.stack([np.bincount(i, g[:, j], count) for j in (0, 1)], 1) / n[:, None]
    return P, st * .5


def afloor(p):
    """Сколько места от точки до капкана по ободку: дуги с десной, глаза на челюстях, голова-ось; выше концов дуг — до белого круга."""
    z = RC / 430.0; q = (p - np.array(C0)) / z; ph = np.degrees(np.arctan2(np.abs(q[:, 0]), q[:, 1])); g = np.linspace(0, 180, 361); lim = np.array([TA.RJ - 36 if a < 73 else TA.RJ - 28 + 50 * min(1, (a - 73) / 9) for a in g]); f = np.interp(ph, g, lim) - np.hypot(*q.T)
    f = np.minimum(f, np.hypot(q[:, 0], q[:, 1] - CA["rho"]) - CA["r"] - 5); e = TA.pol(CE["ph"], CE["rho"]); return np.minimum(f, np.hypot(np.abs(q[:, 0]) - e[0], q[:, 1] - e[1]) - CE["er"] * 1.5) * z


def beads(im, P, r, K, seed=4):
    """Мелкие глянцевые шары: радуга сверху вниз, тёмные щели, блик."""
    d = ImageDraw.Draw(im); rg = np.random.default_rng(seed); y0, y1 = P[:, 1].min(), P[:, 1].max(); hue = np.interp((P[:, 1] - y0) / (y1 - y0), [0, .10, .22, .42, .60, .76, .90, 1], [.0, .055, .145, .34, .50, .63, .77, .86])
    for (x, y), h in zip(P * K, hue):
        q = r * K; c = lambda s, v: tuple(int(255 * u) for u in colorsys.hsv_to_rgb((h + rg.uniform(-.012, .012)) % 1, s, v)); d.ellipse((x - q, y - q, x + q, y + q), fill=c(.95, .50)); q *= .90; d.ellipse((x - q, y - q, x + q, y + q), fill=c(.84, .96)); d.ellipse((x - q * .66, y - q * .72, x + q * .22, y + q * .10), fill=c(.52, 1.0)); d.ellipse((x - q * .46, y - q * .56, x - q * .04, y - q * .18), fill=(255, 255, 255))


def fat(im, cx, y, s, size, col, gap=5):
    """Толстая надпись, как у ниши: каждая буква отдельно, чтобы не слипались; чёрный кант прерывает белый круг."""
    f = ImageFont.truetype(str(FAT), size); d = ImageDraw.Draw(im); w = [f.getlength(c) + gap for c in s]; x0 = cx - (sum(w) - gap) / 2; yb = y + size * .74
    for wd, c0 in ((int(size * .14), (0, 0, 0)), (1, col)):
        x = x0
        for c, q in zip(s, w): d.text((x, yb), c, font=f, fill=c0, anchor="ls", stroke_width=wd, stroke_fill=c0); x += q


def mochi(dst, x, y, r, look=(0, 1)):
    """Моти для обложки: тот же белый шарик, но глаза и рот крупнее, чтобы страх читался в ленте."""
    p = TA.Pad(x - r * 1.2, y - r * 1.2, x + r * 1.2, y + r * 1.2, (1, 0, 0), 2.5); ink = (52, 24, 56); lx, ly = look
    p.dot(x, y, r * 1.045, (120, 44, 104)); p.dot(x, y, r, (246, 188, 210)); p.dot(x - r * .03, y - r * .06, r * .95, (255, 226, 236)); p.dot(x - r * .07, y - r * .13, r * .84, (255, 242, 247)); p.dot(x - r * .42, y - r * .60, r * .20, (255, 255, 255), r * .11)
    for s in (-1, 1):
        ex, ey = x + (s * .37 + lx * .10) * r, y - .04 * r; p.dot(x + (s * .66 + lx * .08) * r, y + .30 * r, r * .17, (255, 160, 190), r * .10); p.dot(ex, ey, r * .285, ink, r * .325); p.dot(ex, ey, r * .245, (255, 255, 255), r * .285); p.dot(ex + lx * r * .10, ey + ly * r * .10, r * .105, ink); p.dot(ex + lx * r * .10 - r * .03, ey + ly * r * .10 - r * .035, r * .035, (255, 255, 255))
        p.line([(x + (s * .22 + lx * .10) * r, y - .54 * r), (x + (s * .56 + lx * .10) * r, y - .42 * r)], ink, r * .07)      # бровки домиком
    p.dot(x + lx * .10 * r, y + .47 * r, r * .17, ink, r * .21); p.dot(x + lx * .10 * r, y + .56 * r, r * .11, (255, 110, 140), r * .085); p.put(dst)


def arcs(dst, S, view, skip=36.0):
    """Капкан по ободку: дуги, клыки (кроме тех, что под глазами), глаз на каждой челюсти и голова демона — ось."""
    size = (dst.shape[1], dst.shape[0]); keep = TA.TEETH[:]; TA.TEETH[:] = [q for q in keep if q[0] > skip]; TA.jaw.cache_clear(); TA._H.clear()
    for layer in ("band", "teeth"):
        for side in (-1, 1): sp, ox = TA.jaw(side, layer); q = TA.warp(sp, ox, side, [0.0], view, size); q is not None and TA.over(dst, *q)
    TA.TEETH[:] = keep; TA.jaw.cache_clear(); TA._H.clear(); TA.jaw_eyes(dst, S, view, **CE); TA.axis(dst, S, view, **CA)


def backdrop(seed, tint, edge, glow=0.0):
    """Фон половины: чистый чёрный (свечение пользователь попросил убрать; glow=1 — вернуть), ветки сакуры в углах и летящие лепестки."""
    yy, xx = np.mgrid[0:H, 0:HW].astype(np.float32); r = np.hypot(xx - C0[0], yy - C0[1]); out = np.clip((r - RC) / 10, 0, 1); g = np.exp(-np.clip(r - RC, 0, None) / 46) * .30 + .10 * np.exp(-np.clip(r - RC, 0, None) / 200); a = (g * out)[..., None] * np.array(tint, np.float32)
    for x in (0, HW): a += (np.exp(-(((xx - x) / 210) ** 2 + ((yy - 300) / 250) ** 2)) * .20 * out)[..., None] * np.array(edge, np.float32) + (np.exp(-(((xx - x) / 190) ** 2 + ((yy - 1000) / 210) ** 2)) * .18 * out)[..., None] * np.array(edge, np.float32)
    a *= glow; K = 2; rg = np.random.default_rng(seed); m = Image.fromarray((np.clip((r - RC - 4) / 14, 0, 1) * 255).astype(np.uint8))
    def put(lst, bloom, blur=0, al=1.0):
        l = Image.new("RGBA", (HW * K, H * K), (0, 0, 0, 0)); [draw_branch(l, rg, x * K, y * K, an, L * K, w * K, bloom) for x, y, an, L, w in lst]; l = l.resize((HW, H), Image.LANCZOS); l.putalpha(Image.fromarray((np.minimum(np.array(l.getchannel("A")), np.array(m)) * al).astype(np.uint8))); l = l.filter(ImageFilter.GaussianBlur(blur)) if blur else l; q = TA._rgba(l); dark = np.clip(1 - q[..., :3].max(-1) / 125, 0, 1) * q[..., 3] / 255; q[..., :3] += dark[..., None] * np.array([66, 34, 52], np.float32); TA.over(a, q, 0, 0)        # кору чуть светлее: видна на чёрном
    pi = math.pi; put([(-40, 520, -1.05, 470, 13), (HW + 40, 520, pi + 1.05, 470, 13), (-30, 180, .10, 230, 9), (HW + 30, 180, pi - .10, 230, 9), (-40, 800, .98, 330, 12), (HW + 40, 800, pi - .98, 330, 12)], 1.5)
    put([(-50, 1110, -.55, 300, 20), (HW + 50, 1110, pi + .55, 300, 20)], 1.6, 5, .85); l = Image.new("RGBA", (HW * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    for _ in range(26):                                                        # лепестки летят по углам
        x, y = rg.uniform(0, HW), rg.uniform(170, H)
        if math.hypot(x - C0[0], y - C0[1]) < RC + 16: continue
        q, t = rg.uniform(7, 13) * K, rg.uniform(0, pi); u = np.linspace(0, 2 * pi, 20); d.polygon([(x * K + q * math.cos(v) * math.cos(t) - q * .5 * math.sin(v) * math.sin(t), y * K + q * math.cos(v) * math.sin(t) + q * .5 * math.sin(v) * math.cos(t)) for v in u], fill=(255, 176, 206, 230))
    TA.over(a, TA._rgba(l.resize((HW, H), Image.LANCZOS)), 0, 0); return a


def cover(right="1 TRILLION", count=8000):
    K = 3; half = []; z = RC / 430.0; view = (z, CX - C0[0] / z, CY - C0[1] / z)
    for full in (0, 1):
        im = Image.new("RGBA", (HW * K, H * K), (0, 0, 0, 0)); x, y, q = C0[0] * K, C0[1] * K, RC * K; ImageDraw.Draw(im).ellipse((x - q, y - q, x + q, y + q), fill=(0, 0, 0, 255), outline=(255, 255, 255), width=int(4.6 * K))
        if full: P, r = heap(count, afloor); beads(im, P, r, K); print("шаров справа:", len(P))
        a = backdrop(*((5, (255, 120, 180), (190, 90, 255)) if not full else (9, (255, 150, 130), (255, 110, 170)))); TA.over(a, TA._rgba(im.resize((HW, H), Image.LANCZOS)), 0, 0); arcs(a, {**TA.REST, **(PANIC if full else HUNGRY)}, view)
        if not full: mochi(a, C0[0], 520, 40, (0, .8))
        half.append(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    im = Image.new("RGB", (W, H), (255, 255, 255)); im.paste(half[0], (0, 0)); im.paste(half[1], (W - HW, 0)); fat(im, C0[0], 32, "1 BALL", 150, (255, 255, 255)); size = 158
    while ImageFont.truetype(str(FAT), size).getlength(right) + 5 * len(right) > HW - 90: size -= 2
    fat(im, W - C0[0], 30, right, size, (255, 219, 74)); return im


if __name__ == "__main__":
    im = cover(*sys.argv[1:2]); im.save(OUT / "thumb_trap.jpg", quality=92); sh = Image.new("RGB", (900, 420), (15, 15, 15)); sh.paste(im.resize((640, 360), Image.LANCZOS), (10, 30)); sh.paste(im.resize((168, 94), Image.LANCZOS), (690, 30)); sh.paste(im.resize((120, 68), Image.LANCZOS), (690, 160)); sh.save(OUT / "thumb_trap_check.jpg", quality=85); print("готово")
