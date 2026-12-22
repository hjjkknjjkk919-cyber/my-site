"""Тизер в начало s2d02 (~3.8 с): капкан хлопает → самые зрелищные моменты будущих механик, счётчик летит 2 → 1,000,000,000,000,
сверху «1 BALL → 1 TRILLION?», в конце «LET'S START!». Каждая склейка — нота «Хабанеры» (s2d02_cards.teaser), дальше её подхватывает капкан №1.
Собирается из готовых рендеров. Запуск: python3 s2d02_teaser.py [stills лист.jpg]  →  out/s2d02/v3/m00_teaser.mp4.v.mp4 + out/s2d02/snd/teaser.wav"""
import subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from mochi_style import W, H, F_TXT, PINK, WHITE, GOLD, smooth, Transition, CoupleFinale

OUT = Path(__file__).parent / "out"; V3 = OUT / "s2d02" / "v3"; FPS = 30
T_TR = 1.6 - 0.6 + Transition.R(2.06 + Transition.DL) + 0.5     # от люка до конца файла (DROP - XF + TDUR)
SIDE, MID = (1240, 540, 1360), (960, 540, 1000)                   # кадр тизера: центр и ширина вырезки (без колонки счётчика)
#        файл, секунда (None — экран почти забит, пара ещё не нашлась), вырезка
CLIPS = [(V3 / "m01_trap.mp4.v.mp4", 14.60, (960, 690, 960)), (V3 / "m03_blender.mp4.v.mp4", None, SIDE), (V3 / "m14_fire.mp4.v.mp4", 20.35, (960, 540, 980)), (V3 / "m06_geode.mp4.v.mp4", None, SIDE), (V3 / "m13_ice.mp4.v.mp4", 13.97, (960, 540, 980)),
         (OUT / "hourglass" / "sun_hourglass.mp4", 21.35, MID), (OUT / "garden" / "shadow_garden.mp4", 18.9, (960, 700, 1340)), (OUT / "kintsugi" / "golden_tree_sunset.mp4", 39.8, (960, 540, 1700))]
NF, NLAST = 13, 24                                             # кадров на клип (13 к = восьмая «Хабанеры»); последний длиннее — под «LET'S START!»


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)


def frames(p, t, n):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(p), "-vf", f"fps={FPS}", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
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


def main(sheet=None):
    seq = []
    for j, (p, t, box) in enumerate(CLIPS):
        t = dur(p) - T_TR - CoupleFinale.HOLD - 0.75 if t is None else t
        seq += [(j, im) for im in frames(p, t, NLAST if j == len(CLIPS) - 1 else NF)]
    nt = len(seq); ncnt = nt - 18; cuts = [i for i in range(1, nt) if seq[i][0] != seq[i - 1][0]]; out = []
    ff = None if sheet else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                              "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", str(V3 / "m00_teaser.mp4.v.mp4")], stdin=subprocess.PIPE)
    for i, (j, fr) in enumerate(seq):
        if sheet and i not in [c + 5 for c in [0] + cuts] + [nt - 6]: continue
        k0 = i - max([c for c in cuts if c <= i], default=0); zk = 1.0 + 0.05 * k0 / NF           # «наезд-толчок» в каждом клипе
        cx, cy, bw = CLIPS[j][2]; bw /= zk; bh = bw * H / W; x0, y0 = min(max(cx - bw / 2, 0), W - bw), min(max(cy - bh / 2, 0), H - bh)
        im = fr.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + bw, y0 + bh)).convert("RGBA"); im.alpha_composite(Image.new("RGBA", (W, H), (8, 4, 20, 46)))
        shadow_text(im, [("1 BALL → ", WHITE), ("1 TRILLION?", PINK)], 92, 118, 1 + 0.25 * (1 - smooth(i / 5)))
        q = smooth(min(1.0, i / ncnt)) if i < ncnt else 1.0; n = int(round(2 * (5e11) ** q)) if q < 1 else 10 ** 12
        shadow_text(im, [(f"{n:,}", GOLD if q >= 1 else WHITE)], 150, 860, 1 + (0.18 * (1 - smooth((i - ncnt) / 6)) if i >= ncnt else 0))
        shadow_text(im, [("BALLS", (255, 190, 212))], 40, 965)
        if i >= nt - 12: shadow_text(im, [("LET'S START!", PINK)], 120, 470, 1 + 0.4 * (1 - smooth((i - (nt - 12)) / 4)))
        fl = max([max(0.0, 1 - (i - c) / 3) for c in cuts if c <= i], default=0.0) * 0.5 + (0.9 * smooth((i - (nt - 3)) / 2) if i >= nt - 3 else 0)
        if fl > 0: im.alpha_composite(Image.new("RGBA", (W, H), (255, 246, 250, int(255 * min(1.0, fl)))))
        if sheet: out.append(im.convert("RGB").resize((600, 338), Image.LANCZOS))
        else: ff.stdin.write(im.convert("RGB").tobytes())
    if sheet: o = Image.new("RGB", (1800, 338 * -(-len(out) // 3))); [o.paste(x, ((i % 3) * 600, (i // 3) * 338)) for i, x in enumerate(out)]; o.save(sheet, quality=82); return
    ff.stdin.close(); ff.wait(); import s2d02_cards as K
    from sound_kit import report, save
    st, _ = K.teaser([c / FPS for c in cuts], nt / FPS); save(K.OUT / "teaser.wav", st); print("тизер", round(nt / FPS, 2), "с, склеек", len(cuts), report(st))


if __name__ == "__main__":
    main(sys.argv[2] if len(sys.argv) > 2 else None)
