"""Обложки сборника s2d08, 1280×720. Всё нарисованное есть в ролике: кадры — из его сцен, спящий Монстр — в конечной стене.
python3 s8_cover.py [1 2 3 4]   → out/s2d08/cover_<№>.jpg   |   python3 s8_cover.py sheet → out/s2d08/covers.jpg (все с номерами, рядом — как на телефоне)"""
import math, subprocess, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import maw_art as MA
import s3_base as B

W, H = 1280, 720; OUT = B.HERE / "out" / "s2d08"; YELLOW, WHITE, RED = (255, 219, 74), (255, 255, 255), (255, 66, 72); F1, F2 = str(B.F1), str(B.F2)
font = lru_cache(None)(lambda f, s: ImageFont.truetype(f, s))


def fat(im, xy, s, size, col, anchor="mm", edge=None, face=F1, rot=0.0, gap=0):
    """Толстая надпись с чёрным кантом — читается на телефоне."""
    e = int(size * .11) if edge is None else edge; f = font(face, size); w = int(f.getlength(s) + gap * len(s) + 4 * e + 40); h = int(size * 1.7 + 4 * e); q = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(q)
    d.text((w / 2, h / 2), s, font=f, fill=(0, 0, 0, 255), anchor="mm", stroke_width=e, stroke_fill=(0, 0, 0, 255)); d.text((w / 2, h / 2), s, font=f, fill=(*col, 255), anchor="mm"); b = q.getbbox(); q = q.crop(b); q = q.rotate(rot, Image.BICUBIC, expand=True) if rot else q
    x, y = xy; x -= q.width / 2 if anchor[0] == "m" else q.width if anchor[0] == "r" else 0; y -= q.height / 2; im.alpha_composite(q, (max(0, int(x)), max(0, int(y)))); return q.size


def still(key, u, x0=695, w=1080, h=1080, y0=0):
    """Кадр сцены в доле u её куска, только картинка (без надписи)."""
    import s8_mix as X
    f, _, a, b, _ = X.src(key); k = int(a + (b - a - 1) * u); r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, k / 60 - .004):.4f}", "-i", str(f), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; return Image.frombytes("RGB", (1920, 1080), r).crop((x0, y0, x0 + w, y0 + h))


def lids(im, k, c, Z, look=0):
    """Закрытые глаза: гладкое веко и дуга ресниц вниз."""
    d = ImageDraw.Draw(im)
    for s in (-1, 1):
        x, y = c[0] + s * math.sin(MA.EA) * MA.ER * Z, c[1] - math.cos(MA.EA) * MA.ER * Z; R = (MA.EYE + 2) * Z; dot = lambda r, col, dx=0, dy=0: d.ellipse(((x + dx - r) * k, (y + dy - r) * k, (x + dx + r) * k, (y + dy + r) * k), fill=col)
        dot(R + 17 * Z, MA.INK); dot(R + 12 * Z, MA.SK); dot(R * .30, MA.HI, -R * .38, -R * .52); q = R * .84; n = 26; P = [(x + q * math.cos(t), y + R * .10 + q * .62 * math.sin(t)) for t in np.linspace(math.radians(14), math.radians(166), n)]; d.line([(a * k, b * k) for a, b in P], fill=MA.INK, width=int(11 * Z * k), joint="curve"); [d.ellipse(((a - 5.5 * Z) * k, (b - 5.5 * Z) * k, (a + 5.5 * Z) * k, (b + 5.5 * Z) * k), fill=MA.INK) for a, b in (P[0], P[-1])]
        for t in (36, 72, 108, 144): t = math.radians(t); a, b = x + q * math.cos(t), y + R * .10 + q * .62 * math.sin(t); d.line((a * k, b * k, (a + 19 * Z * math.cos(t)) * k, (b + 19 * Z * math.sin(t)) * k), fill=MA.INK, width=int(7 * Z * k))


def cap(im, k, c, Z):
    """Ночной колпак: сидит на макушке между глазами, кисточка свисает набок."""
    d = ImageDraw.Draw(im); top = c[1] - MA.MR * Z; T = lambda P: [((c[0] + x * Z) * k, (top + y * Z) * k) for x, y in P]
    def curve(P, n=24):
        P = np.array(P, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3]
    L, R_ = curve([(-104, 8), (-92, -120), (-10, -205), (150, -176)]), curve([(104, 8), (104, -70), (110, -110), (150, -176)]); B_ = np.r_[L, R_[::-1]]; d.polygon(T(B_), fill=(74, 92, 214)); q = Image.new("L", im.size, 0); ImageDraw.Draw(q).polygon(T(B_), fill=255); s = Image.new("RGBA", im.size, (0, 0, 0, 0)); e = ImageDraw.Draw(s)
    for y0 in (-54, -112, -168): e.line(T([(-160, y0 + 26), (170, y0 - 30)]), fill=(255, 219, 74, 255), width=int(17 * Z * k))
    im.paste(s, (0, 0), Image.fromarray((np.asarray(q, np.float32) * np.asarray(s)[..., 3] / 255).astype(np.uint8))); d = ImageDraw.Draw(im); d.line(T(np.r_[B_, B_[:1]]), fill=MA.INK, width=int(9 * Z * k), joint="curve")
    x0, y0, x1, y1 = (c[0] - 122 * Z) * k, (top - 14 * Z) * k, (c[0] + 122 * Z) * k, (top + 34 * Z) * k; d.rounded_rectangle((x0, y0, x1, y1), 24 * Z * k, fill=(240, 242, 255), outline=MA.INK, width=int(8 * Z * k)); x, y, r = (c[0] + 164 * Z) * k, (top - 162 * Z) * k, 33 * Z * k; d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 242, 255), outline=MA.INK, width=int(8 * Z * k))


@lru_cache(2)
def _scene():
    import s4_maw
    return s4_maw, s4_maw.Scene()


@lru_cache(8)
def base(w, h, cx, cy, R, full, K):
    """Глотка, шары и зубы без глаз: считается один раз. full — пасть полна радужных шаров, иначе шарик один."""
    M, S = _scene(); z = R / 486; k = K * z; f = np.zeros((h * K, w * K, 3), np.float32); f += np.asarray(Image.fromarray(np.clip(MA.throat(w, h, cx, cy, R / MA.MR), 0, 255).astype(np.uint8)).resize((w * K, h * K), Image.BILINEAR), np.float32)
    if full: i = int((S.done + .30) * 60); p, r, j = S.at(i); col = S.colors(i, p, j); q = (p - np.array(M.C)) * k + np.array([cx, cy]) * K; r = r * k
    else: q = np.array([[cx, cy + 20.0]]) * K; r = np.array([R * .105 * K]); col = B.hue_rgb(np.array([.55]))
    B.splat(f, q[:, 0].astype(float), q[:, 1].astype(float), np.asarray(r, float), np.asarray(col, np.float32)); im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert("RGBA"); y, x = np.mgrid[0:h * K, 0:w * K]; im.putalpha(Image.fromarray((np.clip(R * K + .5 - np.hypot(x + .5 - cx * K, y + .5 - cy * K), 0, 1) * 255).astype(np.uint8)))
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); MA.body(o, K, (cx, cy), R / MA.MR, MA.RHO * R / MA.MR, (), 0.0); return Image.alpha_composite(im, o)


def monster(w, h, cx, cy, R, full, eyes=None, hat=None, K=2, black=True):
    """Монстр радиуса R. eyes — (взгляд, веко, зрачок, выпучены) или None: спит; hat — на сколько колпак ещё не долетел до макушки (None — без колпака)."""
    im = base(w, h, cx, cy, R, full, K).copy(); Z = R / MA.MR
    if eyes is None: lids(im, K, (cx, cy), Z)
    else: MA.eyes(im, K, (cx, cy), Z, *eyes, 0.0)
    if hat is not None: cap(im, K, (cx, cy - hat), Z)
    if black: im = Image.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, 255)), im)
    return Image.fromarray(np.clip(B.premul(im, (w, h)) * 255 + .5, 0, 255).astype(np.uint8), "RGBA") if not black else im.resize((w, h), Image.LANCZOS)


def zzz(im, x, y, s, col=WHITE):
    """Z z z поднимаются и растут."""
    for i, (dx, dy, q, r) in enumerate(((0, 0, .50, -10), (.50, -.52, .74, 9), (1.22, -1.22, 1.06, -7))): fat(im, (x + dx * s, y + dy * s), "Z", int(s * q), col, rot=r)


def c1():
    """0:00 → 20:00: бодрый и спящий."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); w = W // 2 - 4; im.paste(monster(w, H, 318, 436, 262, False, ((0.0, .55), 0.0, .55, 1.0)), (0, 0)); im.paste(monster(w, H, 318, 436, 262, True, hat=0), (W - w, 0)); d = ImageDraw.Draw(im); d.rectangle((W // 2 - 4, 0, W // 2 + 3, H), fill=(255, 255, 255, 255)); fat(im, (108, 62), "0:00", 94, WHITE); fat(im, (W // 2 + 132, 62), "20:00", 94, YELLOW); zzz(im, W - 128, 150, 78); return im


GRID = (("paint", .98), ("sort", .55), ("m10", .93), ("star", .72), ("k06", .80), ("m17", .80))
def c2():
    """Шесть самых красивых кадров и крупно: сколько минут, сколько сцен (так у сборников ниши)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    for i, (k, u) in enumerate(GRID): q = still(k, u, 719, 1032, 1080).resize((344, 360), Image.LANCZOS); im.paste(q, ((i % 3) * 427 + (427 - 344) // 2, (i // 3) * 360))
    s = Image.new("L", (W, H), 0); ImageDraw.Draw(s).rectangle((0, 232, W, 488), fill=255); im = Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, s.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .86))); fat(im, (W // 2, 304), "20 MINUTES", 164, YELLOW); fat(im, (W // 2, 428), "60 SIMULATIONS", 116, WHITE); return im


def c3():
    """Один круг из 60 долек: каждая долька — кусочек своей сцены."""
    import s8_mix as X
    from concurrent.futures import ThreadPoolExecutor
    K = 2; R = 340 * K; cx, cy = 905 * K, 360 * K; im = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 255)); keys = X.ORDER
    U = dict(paint=.98, balloons=.5, popcorn=.6, rocket=.5, strings=.55, m07=.55, m02=.7, m11=.8, m23=.5, k02=.8, k05=.5, k10=.95, jaws=.8, m18=.6, train=.8, panes=.2, blackhole=.6, m24=.95, k07=.6, k08=.5, k01=.9, m22=.8, m04=.9, organ=.7, m09=.7)
    with ThreadPoolExecutor(3) as p: S = list(p.map(lambda k: still(k, U.get(k, .85), 715, 1040, 1080), keys))
    y, x = np.mgrid[0:H * K, 0:W * K]; d = np.hypot(x - cx, y - cy); a = (np.arctan2(y - cy, x - cx) + math.pi / 2) % (2 * math.pi); n = (a / (2 * math.pi) * 60).astype(int); out = np.asarray(im.convert("RGB")).copy()
    for i, q in enumerate(S):
        q = np.asarray(q.resize((int(R * 2 * 1040 / 1080), R * 2), Image.LANCZOS)); m = (n == i) & (d < R); yy, xx = np.nonzero(m); u, v = np.clip(xx - cx + q.shape[1] // 2, 0, q.shape[1] - 1), np.clip(yy - cy + R, 0, 2 * R - 1); out[yy, xx] = q[v, u]
    im = Image.fromarray(out).resize((W, H), Image.LANCZOS).convert("RGBA"); e = ImageDraw.Draw(im); e.ellipse((905 - 343, 17, 905 + 343, 703), outline=WHITE, width=6); fat(im, (292, 206), "60", 330, YELLOW, face=F2); fat(im, (292, 432), "IN 1", 170, WHITE); fat(im, (292, 588), "20 MINUTES", 86, RED); return im


def c4():
    """Спящий Монстр и ZZZ."""
    im = monster(W, H, 892, 420, 288, True, hat=0); zzz(im, 1112, 182, 100, YELLOW); fat(im, (300, 172), "60", 300, YELLOW, face=F2); fat(im, (300, 384), "SIMULATIONS", 96, WHITE); fat(im, (300, 498), "TO FALL", 96, WHITE); fat(im, (300, 604), "ASLEEP", 110, RED); return im


def sheet(ks=(1, 2, 3, 4)):
    S = Image.new("RGB", (1200, 2 * 390 + 10), (52, 52, 58)); d = ImageDraw.Draw(S)
    for i, k in enumerate(ks):
        im = Image.open(OUT / f"cover_{k}.jpg"); x, y = (i % 2) * 604, (i // 2) * 398; S.paste(im.resize((596, 335), Image.LANCZOS), (x, y)); d.text((x + 10, y + 340), f"№{k}", font=font(F1, 44), fill=YELLOW); S.paste(im.resize((168, 94), Image.LANCZOS).resize((84, 47), Image.LANCZOS), (x + 500, y + 340))
    S.save(OUT / "covers.jpg", quality=80)


if __name__ == "__main__":
    if sys.argv[1:] == ["sheet"]: sheet()
    else:
        for k in sys.argv[1:] or "1234": globals()[f"c{k}"]().convert("RGB").save(OUT / f"cover_{k}.jpg", quality=93); print("обложка", k, flush=True)
