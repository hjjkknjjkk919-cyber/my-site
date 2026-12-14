#!/usr/bin/env python3
"""Обложка v2: в каждой половине по два круга (катана + одиночный 3D-шар), слева старт, справа заполнено.
Кадры берутся из самого ролика. python3 sims/thumb2.py ep01 [число]"""
import io, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import neon, neonfx as FX
from engine import CX, CY, R0


def grab(path, ts):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(path), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert("RGB")


def disc(frame, size, big_ball=None):
    m = 46; box = (CX - R0 - m, CY - R0 - m, CX + R0 + m, CY + R0 + m); im = frame.crop(box).convert("RGBA")
    if big_ball:                                              # одиночный шар крупно, с ореолом
        c, pal = big_ball; s = 170; g = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        x, y = im.width / 2 + 60, im.height / 2 - 40; col = FX.PALS[pal][0]
        d.ellipse((x - 120, y - 120, x + 120, y + 120), fill=col + (90,)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
        sp = neon.sprite(c, s); im.alpha_composite(sp, (int(x - s / 2), int(y - s / 2)))
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).ellipse((4, 4, im.width - 4, im.height - 4), fill=255)
    im.putalpha(mask.filter(ImageFilter.GaussianBlur(3)))
    return im.resize((size, size), Image.LANCZOS)


def make(outdir, katana_mp4, ball_mp4, number, out="thumbnail.jpg", t_full=15.3, mech=27, t_ball=12.35):
    S = 2; TW, TH = 1280 * S, 720 * S
    th = Image.new("RGBA", (TW, TH), (4, 4, 6, 255))
    kat0, kat1 = grab(katana_mp4, 0.25), grab(katana_mp4, t_full)
    bal0, bal1 = grab(ball_mp4, 0.4), grab(ball_mp4, t_ball)
    for half, (k, b, boost) in enumerate(((kat0, bal0, (0, 0)), (kat1, bal1, None))):
        x0 = half * TW // 2
        th.alpha_composite(disc(k, 360 * S), (x0 + 16 * S, 140 * S))
        th.alpha_composite(disc(b, 300 * S, boost), (x0 + 322 * S, 395 * S))
    d = ImageDraw.Draw(th); f = ImageFont.truetype(neon.F_BLACK, 78 * S)
    for txt, x, col in (("2 BALLS", TW / 4, (255, 255, 255)), (f"{number:,} BALLS", 3 * TW / 4, (255, 210, 60))):
        tw = d.textlength(txt, font=f); d.text((x - tw / 2, 14 * S), txt, font=f, fill=col, stroke_width=6 * S, stroke_fill=(0, 0, 0))
    f2 = ImageFont.truetype(neon.F_BLACK, 44 * S); m = f"{mech} MECHANICS"
    for x0 in (0, TW // 2):
        for i, w in enumerate(m.split()):
            tw = d.textlength(w, font=f2); d.text((x0 + 170 * S - tw / 2, (560 + i * 52) * S), w, font=f2, fill=(255, 210, 60), stroke_width=5 * S, stroke_fill=(0, 0, 0))
    d.rectangle((TW / 2 - 5 * S, 0, TW / 2 + 5 * S, TH), fill=(255, 255, 255))
    th.convert("RGB").resize((1280, 720), Image.LANCZOS).save(Path(outdir) / out, quality=93)


if __name__ == "__main__":
    ep = sys.argv[1] if len(sys.argv) > 1 else "ep01"; n = int(sys.argv[2]) if len(sys.argv) > 2 else 8364
    od = HERE.parent / "out/sims" / ep
    make(od, od / "sim03.mp4", od / "sim02.mp4", n); print(od / "thumbnail.jpg")
