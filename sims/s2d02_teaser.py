"""Тизер в начало s2d02 (~3 с): быстрая нарезка самых зрелищных моментов будущих механик (экран забит шарами),
счётчик летит 2 → 1,000,000,000,000, сверху «1 BALL → 1 TRILLION?», в конце «LET'S START!» → резкий вход в катану.
Цель (пожелание пользователя): заинтересовать досмотреть дальнейшие механики. Собирается из готовых рендеров.
Запуск: python3 s2d02_teaser.py  →  out/s2d02/m00_teaser.mp4.v.mp4 + .wav"""
import math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import audio9d as A
from mochi_style import W, H, F_TXT, PINK, WHITE, GOLD, smooth, Transition, CoupleFinale

OUT = Path(__file__).parent / "out" / "s2d02"; FPS = 30
CLIPS = ["m03_blender", "m04_gear", "m05_road", "m06_geode", "m07_triangle", "m09_circle"]
NF, NLAST = 13, 26                                             # кадров на клип; последний длиннее — под «LET'S START!»
T_TR = 1.6 - 0.6 + Transition.R(2.06 + Transition.DL) + 0.5     # от люка до конца файла (DROP - XF + TDUR)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)


def frames(p, t, n):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(p), "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return [Image.frombytes("RGB", (W, H), raw[i * W * H * 3:(i + 1) * W * H * 3]) for i in range(len(raw) // (W * H * 3))]


def shadow_text(im, parts, size, cy, k=1.0):
    """Строка из кусков (текст, цвет) по центру, с мягкой тенью; k — масштаб «выпрыгивания»."""
    f = ImageFont.truetype(F_TXT, max(8, int(size * k))); d = ImageDraw.Draw(im)
    tw = sum(d.textlength(t, font=f) for t, _ in parts); x = W / 2 - tw / 2; y = cy - f.size * 0.6
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); xx = x
    for t, _ in parts: ds.text((xx, y + 5), t, font=f, fill=(6, 4, 16, 230)); xx += d.textlength(t, font=f)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2)))
    for t, c in parts: d.text((x, y), t, font=f, fill=c); x += d.textlength(t, font=f)


def main():
    seq = []
    for j, nm in enumerate(CLIPS):
        p = OUT / f"{nm}.mp4.v.mp4"; t = dur(p) - T_TR - CoupleFinale.HOLD - 0.75      # экран почти забит, пара ещё не нашлась
        seq += [(j, im) for im in frames(p, t, NLAST if j == len(CLIPS) - 1 else NF)]
    nt = len(seq); ncnt = nt - 18; cuts = [i for i in range(1, nt) if seq[i][0] != seq[i - 1][0]]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", str(OUT / "m00_teaser.mp4.v.mp4")], stdin=subprocess.PIPE)
    for i, (j, fr) in enumerate(seq):
        k0 = i - max([c for c in cuts if c <= i], default=0); zk = 1.0 + 0.05 * k0 / NF           # «наезд-толчок» в каждом клипе
        bw, bh = 1360 / zk, 765 / zk; cx, cy = 1240, 540                     # только сцена: колонку HUD механики обрезаем
        im = fr.resize((W, H), Image.LANCZOS, box=(cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)).convert("RGBA")
        im.alpha_composite(Image.new("RGBA", (W, H), (8, 4, 20, 70)))
        shadow_text(im, [("1 BALL → ", WHITE), ("1 TRILLION?", PINK)], 92, 118, 1 + 0.25 * (1 - smooth(i / 5)))
        q = smooth(min(1.0, i / ncnt)) if i < ncnt else 1.0; n = int(round(2 * (5e11) ** q)) if q < 1 else 10 ** 12
        shadow_text(im, [(f"{n:,}", GOLD if q >= 1 else WHITE)], 150, 830, 1 + (0.18 * (1 - smooth((i - ncnt) / 6)) if i >= ncnt else 0))
        shadow_text(im, [("BALLS", (255, 190, 212))], 40, 935)
        if i >= nt - 12: shadow_text(im, [("LET'S START!", PINK)], 120, 470, 1 + 0.4 * (1 - smooth((i - (nt - 12)) / 4)))
        fl = max([max(0.0, 1 - (i - c) / 3) for c in cuts if c <= i], default=0.0) * 0.5 + (0.9 * smooth((i - (nt - 3)) / 2) if i >= nt - 3 else 0)
        if fl > 0: im.alpha_composite(Image.new("RGBA", (W, H), (255, 246, 250, int(255 * min(1.0, fl)))))
        ff.stdin.write(im.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    sec = nt / FPS; ev = [(0.0, "boom", 0, 0.4, 0.5), (0.0, "whoosh", 0, 0.3, 0.8)]
    for m, c in enumerate(cuts):
        t = c / FPS; ev += [(t, "whoosh", (-1) ** m * 0.6, 0.3, 0.7), (t + 0.01, "hit", (-1) ** m * 0.4, 0.2, 0.2 + 0.13 * m), (t + 0.02, "pop", 0, 0.2, 0.6)]
    ev += [((nt - 12) / FPS, "chime", 0, 0.2, 1.0), ((nt - 11) / FPS, "tynk", 0, 0.1, 3), ((nt - 3) / FPS, "whoosh", 0, 0.2, 1.0)]
    A.set_pack(None); st = A.mix(sec + 0.05, ev)[: int(sec * A.SR)]
    tt = np.arange(len(st)) / A.SR; ph = 2 * np.pi * np.cumsum(180 * 2 ** (3 * tt / sec)) / A.SR       # подъём-«райзер» под счётчик
    rs = (np.sin(ph) * 0.5 + np.sin(2 * ph) * 0.2) * (tt / sec) ** 3 * 0.25; st = st * 0.75 + rs[:, None]
    st *= np.r_[np.ones(len(st) - 400), np.linspace(1, 0, 400)][:, None]; st = st / (np.abs(st).max() + 1e-9) * 0.7
    A.write_wav(str(OUT / "m00_teaser.mp4.wav"), st); print("teaser", round(sec, 2), "s,", len(cuts), "cuts")


if __name__ == "__main__":
    main()
