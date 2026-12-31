"""Подписка и лайк в ролике s2d09 (приказ пользователя: «добавь но не так часто можно одну на на начале другую в середине третью в конце где нибудь»).
Размер, место под счётчиком и прыгающий шарик — как в прошлых роликах (s3_cta.py, s7_cta.py), рисунок — из самой сцены, звук нажатий свой.
  №3  (s10, бумажный дракон) — две оригами: полоска и квадрат из сложенной бумаги; от удара складки вспыхивают по очереди;
  №13 (s18, соты) — две соты: от удара их снизу заливает мёд;
  №24 (s16, сердца) — таблички с линией пульса: от удара по ней пробегает удар сердца.
python3 s9_cta.py look → out/s2d09/cta_look.jpg;   сами вставки собирает s9_join.py"""
import math, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageChops, ImageDraw
import s3_cta as A
import s7_cta as C
from s3_cta import BH, BW, FPS, K, LEN, P, WHITE, X0, Y0, bead, canvas, ease, hit, like, mix
from s7_cta import BIG, SMALL, R, bold
from s3_base import HERE

OUT = HERE / "out" / "s2d09"; WHERE = {"s10": 3.0, "s18": 5.6, "s16": 7.2}; HITS = {"s10": (1.24, 1.95), "s18": (1.30, 2.00), "s16": (1.20, 1.90)}; YB = 985.0; INK = (12, 14, 30)      # файл сцены: с какой секунды идёт вставка (4 с); когда шарик нажимает
yy = lambda k, j, u: YB + A.dip(u - HITS[k][j])


@lru_cache(None)
def path(k): T = HITS[k]; X = [BIG[0], SMALL[0]]; g, vi, vo = 1000, 325, 275; return T, X, [yy(k, j, T[j]) - 28 - .8 - R for j in (0, 1)], g, vi, vo, R, (X[1] - X[0]) / (T[1] - T[0])


def paper(u, i):
    """Оригами: полоска из треугольных складок с загнутыми углами и квадратик."""
    im = canvas(); T = HITS["s10"]
    for j, (cx, hw, hh) in enumerate((BIG, SMALL)):
        w = u - T[j]; y = yy("s10", j, u); d = ImageDraw.Draw(im); n = 8 if j == 0 else 2; base = (226, 44, 52) if j == 0 else (60, 126, 246); xs = np.linspace(-hw, hw, n + 1); d.polygon(P([(cx - hw - 3, y - hh - 3), (cx + hw - 9, y - hh - 3), (cx + hw + 3, y - hh + 9), (cx + hw + 3, y + hh + 3), (cx - hw + 9, y + hh + 3), (cx - hw - 3, y + hh - 9)]), fill=(250, 250, 255, 255))
        clip = Image.new("L", im.size, 0); ImageDraw.Draw(clip).polygon(P([(cx - hw, y - hh), (cx + hw - 11, y - hh), (cx + hw, y - hh + 11), (cx + hw, y + hh), (cx - hw + 11, y + hh), (cx - hw, y + hh - 11)]), fill=255); L = canvas(); q = ImageDraw.Draw(L)
        for b in range(n):
            f = hit(w - .035 * b) if w >= 0 else 0.0; x0, x1 = cx + xs[b], cx + xs[b + 1]; up = b % 2 == 0; a = mix(base, (0, 0, 0), .10 + .16 * up); c = mix(base, WHITE, .10 + .12 * (not up)); q.polygon(P([(x0, y - hh), (x1, y - hh), (x1, y + hh)] if up else [(x0, y - hh), (x1, y - hh), (x0, y + hh)]), fill=(*mix(c, WHITE, .55 * f), 255)); q.polygon(P([(x0, y - hh), (x1, y + hh), (x0, y + hh)] if up else [(x1, y - hh), (x1, y + hh), (x0, y + hh)]), fill=(*mix(a, WHITE, .55 * f), 255))
        im.paste(L, (0, 0), ImageChops.multiply(clip, L.split()[3])); d = ImageDraw.Draw(im); d.polygon(P([(cx + hw - 11, y - hh), (cx + hw, y - hh + 11), (cx + hw - 11, y - hh + 11)]), fill=(*mix(base, WHITE, .62), 255)); d.polygon(P([(cx - hw + 11, y + hh), (cx - hw, y + hh - 11), (cx - hw + 11, y + hh - 11)]), fill=(*mix(base, WHITE, .62), 255))
        if j == 0: bold(im, "SUBSCRIBE", 32, cx, y + 1.2, INK, w=2.1)
        else: like(im, cx, y, .30, w, WHITE, edge=(*INK, 255))
    return im


hexa = lambda cx, y, hw, hh, g=0.0: [(cx - hw + g, y), (cx - hw + hh * .58 + g * .5, y - hh + g), (cx + hw - hh * .58 - g * .5, y - hh + g), (cx + hw - g, y), (cx + hw - hh * .58 - g * .5, y + hh - g), (cx - hw + hh * .58 + g * .5, y + hh - g)]


def comb(u, i):
    """Две соты: восковой край, внутри темно; от удара снизу поднимается мёд."""
    im = canvas(); T = HITS["s18"]
    for j, (cx, hw, hh) in enumerate((BIG, SMALL)):
        w = u - T[j]; y = yy("s18", j, u); hw, hh = hw + (6 if j == 0 else 5), hh + 2; d = ImageDraw.Draw(im); d.polygon(P(hexa(cx, y, hw, hh, -2.0)), fill=(255, 236, 170, 255)); d.polygon(P(hexa(cx, y, hw, hh, 1.0)), fill=(*mix((236, 160, 28), WHITE, .5 * hit(w)), 255)); d.polygon(P(hexa(cx, y, hw, hh, 5.0)), fill=(70, 34, 6, 255))
        if w >= 0:
            e = ease(min(1.0, w / .55)); top = y + hh - 5 - (2 * hh - 10) * e; xs = np.linspace(cx - hw, cx + hw, 60); wave = 3.0 * math.exp(-w / .5) * np.sin(xs / 11 - 14 * w); L = canvas(); ImageDraw.Draw(L).polygon(P([*zip(xs, top + wave), (cx + hw, y + hh), (cx - hw, y + hh)]), fill=(*mix((255, 176, 22), WHITE, .35 * hit(w)), 255)); m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(P(hexa(cx, y, hw, hh, 5.0)), fill=255); im.paste(L, (0, 0), ImageChops.multiply(m, L.split()[3])); d = ImageDraw.Draw(im); d.line(P([(cx - hw + hh * .75, y - hh + 9), (cx - hw + hh * .75 + (90 if j == 0 else 14), y - hh + 9)]), fill=(255, 240, 190, int(210 * e)), width=round(2.6 * K))
        if j == 0: bold(im, "SUBSCRIBE", 32, cx, y + 1.2, (60, 26, 4), w=2.1)
        else: like(im, cx, y, .30, w, WHITE, edge=(60, 26, 4, 255))
    return im


def pulse(u, i):
    """Таблички с линией пульса: удар шарика пускает по ней удар сердца."""
    im = canvas(); T = HITS["s16"]; d = ImageDraw.Draw(im); beat = lambda x, c: 17 * (math.exp(-((x - c) / 4.0) ** 2) - .55 * math.exp(-((x - c - 9) / 4.5) ** 2) - .30 * math.exp(-((x - c + 9) / 4.0) ** 2)); xs = np.arange(10, 470, 1.5); y0 = YB + 42; go = [(-60 + 620 * (u - t)) for t in T if u >= t]; m = np.clip(np.minimum((xs - 10) / 60, (470 - xs) / 90), 0, 1)
    ys = [y0 - sum(beat(x, BIG[0] + (SMALL[0] - BIG[0]) * k + g + 60) for k, g in enumerate(go)) for x in xs]
    for a, b, e in zip(zip(xs, ys), zip(xs[1:], ys[1:]), m): d.line(P([a, b]), fill=(255, 86, 110, int(235 * e)), width=round(3.2 * K))
    for j, (cx, hw, hh) in enumerate((BIG, SMALL)):
        w = u - T[j]; y = yy("s16", j, u); s = 1 + .07 * hit(w, .12); hw, hh = hw * s, hh * s; d = ImageDraw.Draw(im); box = lambda g: (*P([(cx - hw + g, y - hh + g)])[0], *P([(cx + hw - g, y + hh - g)])[0]); c = (222, 34, 66) if j == 0 else (255, 86, 110); d.rounded_rectangle(box(-2.4), 15 * K, fill=(255, 255, 255, 255)); d.rounded_rectangle(box(.8), 12.5 * K, fill=(*mix(c, WHITE, .5 * hit(w)), 255)); d.rounded_rectangle((*P([(cx - hw + 7, y - hh + 5)])[0], *P([(cx + hw - 7, y - hh + 11)])[0]), 3 * K, fill=(*mix(c, WHITE, .30), 255))
        if j == 0: bold(im, "SUBSCRIBE", 32, cx, y + 2.0, (70, 4, 20), w=2.1)
        else: like(im, cx, y + 1, .30, w, WHITE, edge=(70, 4, 20, 255))
    return im


THEME = {"s10": paper, "s18": comb, "s16": pulse}; BALL = {"s10": (255, 219, 71), "s18": (120, 232, 255), "s16": (255, 219, 71)}


def ball(k, u):
    x, y = A.ball_at(k, u)
    if not (-R - 40 < x < BW + R and Y0 - R < y < Y0 + BH + R): return None
    im = canvas(); bead(ImageDraw.Draw(im), x, y, R, BALL[k]); return im


def frame(a):
    """Кадр n вставки: RGBA с обычной прозрачностью, BW×BH."""
    k, n = a; A.path = path; u = n / FPS
    def flat(im): q = np.asarray(im, np.float32); al = q[..., 3:] / 255; return np.concatenate([q[..., :3] * al, al], 2).reshape(BH, K, BW, K, 4).mean((1, 3))
    q = flat(THEME[k](u, n)) * ease(A.fade(u)); b = ball(k, u)
    if b is not None: b = flat(b); q = b + q * (1 - b[..., 3:])
    al = q[..., 3:]; return np.concatenate([np.clip(q[..., :3] / np.maximum(al, 1e-6), 0, 255), al * 255], 2).round().astype(np.uint8)


def clip(k):
    """Вставка целиком: видео с прозрачностью, место и первый кадр в сцене."""
    o = OUT / f"cta_{k}.mov"; src = HERE / "s9_cta.py"
    if not o.exists() or o.stat().st_mtime < src.stat().st_mtime:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{BW}x{BH}", "-r", "60", "-i", "-", "-c:v", "qtrle", str(o)], stdin=subprocess.PIPE)
        with Pool(4) as x: [p.stdin.write(q.tobytes()) for q in x.imap(frame, [(k, n) for n in range(LEN)], 4)]
        p.stdin.close(); assert p.wait() == 0
    return o, X0, Y0, round(WHERE[k] * FPS)


def sound(k):
    """Звук нажатий: [(секунда сцены, моно, громкость, сторона)]: хруст бумажной складки; пузырёк и капля мёда; стук сердца."""
    import s9_voice as V
    from s4_voice import hiss, mix as blend, modes
    from s6_voice import bend
    T = [WHERE[k] + t for t in HITS[k]]; o = []; g = np.random.default_rng(9)
    for j, t in enumerate(T):
        if k == "s10": o += [(t, blend(.60 * hiss(500, 2400, .010, .0008), .75 * bend((210, 280)[j], (120, 160)[j], .010, .026, .12, att=.001, up=(1, .4, .15))), .20, -.55 + .2 * j)] + [(t + .035 * (i + 1), V.corner(.3 + .06 * i, i), .070 - .005 * i, -.75 + .07 * i) for i in range(7 - 5 * j)]
        if k == "s18": o += [(t, bend((240, 320)[j], (430, 560)[j], .018, .034, .16, att=.0015, up=(1, .35, .12)), .22, -.55 + .2 * j)] + [(t + .10 + .085 * i, V.honeydrop(.2 + .16 * i + .1 * j, i), .075, -.7 + .1 * i) for i in range(4 - 2 * j)]
        if k == "s16": o += [(t, V.heart(2, j), .26, -.5 + .2 * j), (t + .002, modes((392, 523)[j], ((1, 1, .06), (3.0, .2, .02)), .0012, .3), .08, -.5 + .2 * j)]
    return o


def look():
    s = Image.new("RGB", (1200, len(THEME) * 2 * 175), (90, 90, 96)); A.path = path
    for a, k in enumerate(THEME):
        T = HITS[k]
        for b, u in enumerate((.45, T[0] - .06, T[0] + .06, T[0] + .30, T[1] + .06, T[1] + .30, 2.9, 3.6)):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{WHERE[k] + round(u * FPS) / FPS - .004:.4f}", "-i", str(OUT / f"{k}_master.mp4"), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; f = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3)).convert("RGBA"); w = Image.new("RGBA", f.size, (0, 0, 0, 0)); w.paste(Image.fromarray(frame((k, round(u * FPS)))), (X0, Y0)); f = Image.alpha_composite(f, w); s.paste(f.convert("RGB").crop((0, 760, 590, 1080)).resize((298, 162), Image.LANCZOS), (b % 4 * 300, (2 * a + b // 4) * 175))
    s.save(OUT / "cta_look.jpg", quality=84); print(OUT / "cta_look.jpg")


if __name__ == "__main__": look()
