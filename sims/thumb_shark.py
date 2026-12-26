"""Обложка s2d03 «акула»: 1 BALL | N BALLS, шаров нарисовано ровно N (число выбрал пользователь 26.12.2026: 6767, без запятой; раньше было 6,800).
python3 thumb_shark.py cover имя.jpg [dark|half|bone|blue] → out/s2d03/имя.jpg (blue — простая синяя акула из v3);   python3 thumb_shark.py sheet → три страшные кожи на одном листе out/s2d03/scary.jpg"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import shark_art as SA
import shark_dark as SD
from s3_base import hue_rgb, splat
from thumbs_jaws import OUT
from thumbs_trap import C0, FAT, H, HW, RC, W, beads, fat, heap

K, N = 3, 6767; O = (C0[0], 966.0); SKINS = {"dark": (("dark", "dark"), "Чёрная акула (в ролике v4)"), "half": (("dark", "bone"), "Половина морды — череп"), "bone": (("bone", "bone"), "Скелет"), "blue": (None, "Простая синяя")}


def floor(q):
    a = math.radians(SA.OPEN); x = np.abs(q[:, 0] - O[0]); y = O[1] - q[:, 1]; v = -x * math.cos(a) + y * math.sin(a)      # высота над внутренним краем челюсти
    return np.minimum(v - 30, np.hypot(x, y) - SA.HR - 12)


def half(full, pile, skin):
    im = Image.new("RGBA", (HW * K, H * K), (0, 0, 0, 255)); x, y, q = C0[0] * K, C0[1] * K, RC * K; skin and SD.throat(im, K, O); ImageDraw.Draw(im).ellipse((x - q, y - q, x + q, y + q), outline=(255, 255, 255), width=int(4.6 * K))
    if full: beads(im, *pile, K)
    SD.draw(im, K, O, SA.OPEN, (0, -1), full, 1.0, skin) if skin else SA.draw(im, K, O, SA.OPEN, (0, -1), full); a = np.asarray(im.resize((HW, H), Image.LANCZOS).convert("RGB"), np.float32).copy()
    if not full: splat(a, np.array([C0[0]]), np.array([470.0]), np.array([46.0]), hue_rgb([.055]))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def cover(name, skin="dark"):
    P, r = heap(N, floor); assert len(P) == N; im = Image.new("RGB", (W, H), (255, 255, 255)); [im.paste(half(k, (P, r), SKINS[skin][0]), ((W - HW) * k, 0)) for k in (0, 1)]
    fat(im, C0[0], 32, "1 BALL", 150, (255, 255, 255)); fat(im, W - C0[0], 34, f"{N} BALLS", 128, (255, 219, 74)); im.save(OUT / name, quality=92); print(name, "| шаров нарисовано:", len(P), "|", im.size); return im


def sheet():
    F, T = ImageFont.truetype(str(FAT), 40), ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22); w, h = 780, 439; sh = Image.new("RGB", (w, 3 * (h + 46)), (36, 36, 42)); d = ImageDraw.Draw(sh)
    for i, (k, (_, s)) in enumerate(q for q in SKINS.items() if q[1][0]): y = i * (h + 46); sh.paste(cover(f"scary_{k}.jpg", k).resize((w, h), Image.LANCZOS), (0, y + 46)); d.text((10, y + 5), str(i + 1), font=F, fill=(255, 219, 74)); d.text((48, y + 11), s, font=T, fill=(255, 255, 255))
    sh.save(OUT / "scary.jpg", quality=78)


if __name__ == "__main__": OUT.mkdir(parents=True, exist_ok=True); sheet() if sys.argv[1:] == ["sheet"] else cover(*sys.argv[2:])
