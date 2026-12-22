"""Конец ролика s2d02. Три последние 2.5D-сцены (сад, золотое дерево, солнечные часы; готовые файлы 60 к/с) в общем стиле: розовый «#NN»,
название, общий счётчик TOTAL, заставка к следующей. После часов та же ночь живёт дальше: «1,000,000,000,000» на воде и спокойный финальный
экран — созвездие пары играет колыбельную, капкан спит, есть места под две рекомендации и подписку.
Запуск: python3 s2d02_late.py garden|tree|sun|end [stills t1,t2,… лист.jpg]  →  out/s2d02/v3/mNN_*.mp4.v.mp4"""
import math, subprocess, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import trap_art as TA
from mochi_style import F_TXT, GOLD, H, PINK, W, WHITE, Transition, draw_heart, make_bg, smooth, total_count
from s2d02_sound2 import EvH, STAR, tune

HERE = Path(__file__).parent; OUT = HERE / "out"; V3 = OUT / "s2d02" / "v3"; FPS = 30; TDUR = Transition.R(2.06 + Transition.DL) + 0.5; XF = .6
#        ключ     файл сцены (60 к/с)                      события  название                    файл в ролике
LATE = [("garden", OUT / "garden" / "shadow_garden.mp4", 12, "SHADOW GARDEN", "garden"), ("tree", OUT / "kintsugi" / "golden_tree_sunset.mp4", 14, "GOLDEN TREE", "tree"), ("sun", OUT / "hourglass" / "sun_hourglass.mp4", 16, "SUN HOURGLASS", "sun")]
NUM = dict(garden=11, tree=12, sun=15, end=16)                               # номера в ролике: между деревом и часами — лёд (№13) и огонь против воды (№14)
NEXT = dict(garden=("GOLDEN TREE", 12, dict(look=12)), tree=("CRACKING ICE", 13, dict(look=16, palette="winter")), sun=None)          # что объявляет заставка в конце
V0, V1, VPRE = float(total_count(10, 2000, 2000)), 1e12, 6.2e11                       # TOTAL: чем кончилась №10, финал, с чего стартует финальный разгон
KEYS = [q[0] for q in LATE]
num = NUM.__getitem__
fname = lambda key: f"m{NUM[key]:02d}_{key}"
font = lru_cache(None)(lambda s: ImageFont.truetype(F_TXT, s))


def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)


def ends(j):
    """Счётчик TOTAL к концу механики номер j из последних (0 — конец №10)."""
    v = V0 * (V1 / V0) ** (j / len(LATE)) if j < len(LATE) else VPRE; return v if j == 0 else float("%.2g" % v)


def total_at(key, t, ev={}):
    e = ev.setdefault(key, EvH(LATE[KEYS.index(key)][2])); j = KEYS.index(key); a, b = (2.7e11 if key == "sun" else ends(j)), ends(j + 1); return a * (b / a) ** smooth(min(1.0, .06 * t / 3 + .94 * e.prog(t)))


# ---------------- надписи: слой с мягкой тенью → премультиплицированный float ----------------
def layer(w, h, fn, blur=14, k=.62):
    a = Image.new("RGBA", (w, h), (0, 0, 0, 0)); fn(ImageDraw.Draw(a)); s = Image.new("RGBA", (w, h), (8, 6, 18, 0)); s.putalpha(a.getchannel("A").filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(min(255, v * 2.2) * k))); s.alpha_composite(a); return TA._rgba(s)


def stroke(d, x, y, t, f, fill, cx=True):
    x = x - d.textlength(t, font=f) / 2 if cx else x; d.text((x, y + 3), t, font=f, fill=(10, 6, 22, 235), stroke_width=3, stroke_fill=(10, 6, 22, 235)); d.text((x, y), t, font=f, fill=fill)


@lru_cache(None)
def tag(n, name):
    """Одна строка над счётчиком сцены: розовая плашка «#11» и название."""
    def fn(d):
        f, g = font(34), font(42); a, b = d.textlength(f"#{n}", font=f) + 36, d.textlength(name, font=g); x = max(26, 252 - (a + 14 + b) / 2); d.rounded_rectangle((x, 22, x + a, 70), 24, fill=PINK + (255,)); d.text((x + 18, 24), f"#{n}", font=f, fill=WHITE); stroke(d, x + a + 14, 20, name, g, WHITE, False)
    return layer(600, 92, fn)


@lru_cache(4)
def total(v, size=52, cap="TOTAL IN THIS VIDEO"):
    s = f"{v:,}"; w, h = int(size * 11.6), int(size * 2.1) + 24
    def fn(d): stroke(d, w / 2, 12, s, font(size), GOLD); stroke(d, w / 2, 12 + size * 1.24, cap, font(max(24, int(size * .27))), (240, 220, 184))
    return layer(w, h, fn)


def put(im, src, x, y, al=1.0, k=1.0):
    """Наложить слой на кадр uint8 (по центру x, y); k — масштаб."""
    if al <= .003: return
    if abs(k - 1) > .004: import cv2; src = cv2.resize(src, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
    h, w = src.shape[:2]; x0, y0 = int(round(x - w / 2)), int(round(y - h / 2)); a, b, c, d = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if a >= c or b >= d: return
    q = src[b - y0:d - y0, a - x0:c - x0] * al; r = im[b:d, a:c].astype(np.float32); im[b:d, a:c] = np.clip(r * (1 - q[..., 3:] / 255) + q[..., :3], 0, 255).astype(np.uint8)


class Enc:
    def __init__(s, out): s.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE); s.n = 0
    def add(s, a): s.p.stdin.write(np.ascontiguousarray(a).tobytes()); s.n += 1
    def close(s): s.p.stdin.close(); s.p.wait(); return s.n / FPS


def source(p, t0=0.0):
    """Кадры сцены 30 к/с."""
    f = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{t0:.3f}", "-i", str(p), "-vf", f"fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = f.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()


def hud(im, key, t, D):
    j = KEYS.index(key); a = smooth((t - .15) / .4); last = key == KEYS[-1]; a *= 1 if last else 1 - smooth((t - (D - XF - .25)) / .3); put(im, tag(num(key), LATE[j][3]), 300, 46, a * ((1 - smooth((t - D + .9) / .7)) if last else 1)); put(im, total(int(round(total_at(key, t)))), 262, 1003, a)


def scene(key, stills=None):
    """Готовая сцена + надписи + заставка следующей механики."""
    _, src, _, name, _ = LATE[KEYS.index(key)]; D = round(dur(src) * FPS) / FPS; nx = NEXT[key]; L = D - XF + TDUR if nx else D; N = int(round(L * FPS)); T = Transition(nx[0].split(), nx[1], make_bg(shogun=False, **nx[2])[0], pair=True) if nx else None
    def over(im, t):
        u = t - (D - XF)
        if T is None or u < 0: return im
        q = Image.fromarray(im).convert("RGBA") if u < .35 else Image.new("RGBA", (W, H), (0, 0, 0, 255)); T.draw(q, u); return np.asarray(q.convert("RGB"))
    if stills:
        o = []
        for t in stills: im = next(source(src, min(t, D - .04))); hud(im, key, t, D) if t < D else None; o.append(over(im, t))
        return o
    e = Enc(V3 / f"{fname(key)}.mp4.v.mp4"); im = None
    for fr in source(src):
        t = e.n / FPS
        if e.n >= min(N, round(D * FPS)): break
        hud(fr, key, t, D); im = fr; e.add(over(fr, t))
    while e.n < N: e.add(over(im, e.n / FPS))
    print(fname(key), round(e.close(), 2), "с")


# ---------------- триллион и финальный экран ----------------
END = 34.5; T_HIT, T_TRAP, T_OFF, T_LULL, BEAT = 2.7, 4.3, 8.3, 9.5, .5                       # удар счётчика, капкан выглянул, смена на финальный экран, колыбельная
BOX = ((130, 640, 750, 989), (1170, 640, 1790, 989)); SUB = (960, 770, 92)                    # места под рекомендации и подписку (элементы YouTube кладутся поверх)


def lullaby():
    """Ноты «Ты мигай, звезда ночная»: (время, нота MIDI, доли)."""
    t = T_LULL; o = []
    for m, d in tune(STAR, up=12): o.append((t, m, d)); t += d * BEAT
    return o


def spark(d, x, y, r, a, col=(255, 250, 230)):
    if r > .5: d.polygon([(x, y - r), (x + r * .13, y - r * .13), (x + r, y), (x + r * .13, y + r * .13), (x, y + r), (x - r * .13, y + r * .13), (x - r, y), (x - r * .13, y - r * .13)], fill=(*col, int(255 * a)))


@lru_cache(None)
def ask():
    def fn(d): f = font(50); a, b = "Which one was your favorite?  ", "#1 – #%d" % (NUM["end"] - 1); w = d.textlength(a + b, font=f); stroke(d, 600 - w / 2, 16, a, f, WHITE, False); stroke(d, 600 - w / 2 + d.textlength(a, font=f), 16, b, f, PINK, False)
    return layer(1200, 96, fn)


@lru_cache(None)
def started():
    def fn(d): f = font(46); a, b = "balls. ", "And it all started with one."; w = d.textlength(a + b, font=f); stroke(d, 500 - w / 2, 16, a, f, WHITE, False); stroke(d, 500 - w / 2 + d.textlength(a, font=f), 16, b, f, (255, 190, 212), False)
    return layer(1000, 90, fn)


_LAMP = None
def end_frame(i):
    """Кадр i (30 к/с) продолжения: ночь часов + счётчик на воде → финальный экран."""
    import sun_hourglass as S
    q = i / FPS; f0 = int(round(S.TEND() * S.FPS)); im = S.frame(f0 + 2 * i); k = smooth((q - .15) / 1.15); v = VPRE * (V1 / VPRE) ** smooth(q / T_HIT) if q < T_HIT else V1; v = int(round(v)); h = q - T_HIT; off = 1 - smooth((q - T_OFF) / .7)
    if q < T_HIT:                                                              # счётчик съезжает из угла на середину воды и растёт
        sz = int(round((52 + 98 * k) / 2)) * 2; put(im, total(v, sz), 262 + 698 * k, 1003 - 223 * k)
    elif off > 0:
        z = 1 + .13 * math.exp(-7 * h) * math.cos(16 * h); put(im, total(v, 150, " "), 960, 780, off, z); put(im, started(), 960, 872, off * smooth((h - .35) / .5))
    a = np.asarray(im, np.float32).copy() if q > T_TRAP - .1 or 0 <= h < 1.6 else None
    if a is not None:
        if 0 <= h < .9: a += np.array([255, 214, 130], np.float32) * (.20 * (1 - h / .9) ** 2)                                      # тёплая вспышка от удара
        if q > T_TRAP - .1:                                                    # капкан выглядывает из воды; на финальном экране засыпает
            u = q - T_TRAP; y = 210 * (1 - (1 + 2.4 * (min(1, max(0, u / .55)) - 1) ** 3 + 1.4 * (min(1, max(0, u / .55)) - 1) ** 2)); nap = smooth((q - T_OFF - .4) / 1.2); st = dict(TA.REST); st.update(love=1 if nap < .5 else 0, lid=1.0 if nap < .5 else 0.0, brow=-.8 + .8 * nap, sq=(.22 * math.sin(q * 6) if nap < .5 else .10 * math.sin(q * 1.9)))
            TA.peek(a, st, (1.0, 0, 0), (960, 1026 + y), .80)
        im = np.clip(a, 0, 255).astype(np.uint8)
    p = Image.fromarray(im).convert("RGBA"); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if 0 <= h < 1.5:                                                           # звёзды разлетаются от числа
        g = np.random.default_rng(4)
        for _ in range(64): an = g.uniform(0, 6.283); sp = g.uniform(260, 900); e = 1 - (1 - min(1, h / 1.5)) ** 2.4; spark(d, 960 + math.cos(an) * (300 + sp * e), 780 + math.sin(an) * (60 + sp * .55 * e) + 90 * h * h, g.uniform(7, 20) * (1 - h / 1.5), .9 * (1 - h / 1.5), GOLD if g.random() < .6 else (255, 255, 255))
    on = smooth((q - T_OFF - .3) / .8)
    for j, (t, m, dd) in enumerate(lullaby()):                                 # нота колыбельной — вспышка звезды в созвездии пары
        w = (q - t) / 1.1
        if 0 <= w < 1: x, y = S.PS[(j * 7) % len(S.PS)]; spark(d, x, y, 34 * math.sin(math.pi * min(1, w * 1.0) ** .55), (1 - w) ** .7); d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 255, 255, int(255 * (1 - w))))
    if on > 0:
        for b in BOX: d.rounded_rectangle(b, 22, fill=(12, 8, 34, int(96 * on)), outline=(255, 236, 246, int(120 * on)), width=3)
        x, y, r = SUB; d.ellipse((x - r, y - r, x + r, y + r), fill=(12, 8, 34, int(80 * on)), outline=(255, 160, 196, int(170 * on)), width=3); draw_heart(d, x, y + 4, 62 + 4 * math.sin(q * 4), int(200 * on))
        for c in range(3):                                                     # «z z z» над спящим капканом
            w = (q * .45 + c / 3) % 1.0; q > T_OFF + 1.6 and d.text((1050 + 46 * w + 8 * math.sin(w * 9 + c), 985 - 96 * w), "z", font=font(24 + int(18 * w)), fill=(255, 232, 244, int(230 * math.sin(math.pi * w) * on)))
    p.alpha_composite(L); im = np.asarray(p.convert("RGB")).copy(); put(im, ask(), 960, 58, on); z = smooth((END - .05 - q) / 1.5)
    return im if z >= 1 else (im * z).astype(np.uint8)


def _end_job(i): return end_frame(i).tobytes()


def end(stills=None):
    import cv2, multiprocessing as mp, sun_hourglass as S
    cv2.setNumThreads(1); S.warm(); ask(), started()
    with mp.get_context("fork").Pool(4) as P:
        if stills: return [np.frombuffer(b, np.uint8).reshape(H, W, 3) for b in P.map(_end_job, [int(round(t * FPS)) for t in stills], chunksize=1)]
        e = Enc(V3 / f"{fname('end')}.mp4.v.mp4")
        for b in P.imap(_end_job, range(int(round(END * FPS))), chunksize=4): e.p.stdin.write(b); e.n += 1
        print(fname("end"), round(e.close(), 2), "с")


if __name__ == "__main__":
    key = sys.argv[1]; st = [float(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[2] == "stills" else None; r = end(st) if key == "end" else scene(key, st)
    if st: c = 3 if len(r) > 2 else len(r); w = 1800 // c; h = w * 9 // 16; o = Image.new("RGB", (w * c, h * -(-len(r) // c))); [o.paste(Image.fromarray(x).resize((w, h), Image.LANCZOS), ((i % c) * w, (i // c) * h)) for i, x in enumerate(r)]; o.save(sys.argv[4], quality=84); print(sys.argv[4], o.size)
