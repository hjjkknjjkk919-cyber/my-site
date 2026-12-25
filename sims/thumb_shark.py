"""Обложка s2d03 «акула»: 1 BALL | N BALLS, шаров нарисовано ровно N (число выбрал пользователь 25.12.2026: 6,800).
python3 thumb_shark.py [сколько шаров] [имя.jpg] → out/s2d03/имя.jpg и лист проверки (закрытая пасть, мелкий размер)."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
import shark_art as SA
from s3_base import hue_rgb, splat
from thumbs_jaws import OUT
from thumbs_trap import C0, H, HW, RC, W, beads, fat, heap

K = 3; O = (C0[0], 966.0)


def floor(q):
    a = math.radians(SA.OPEN); x = np.abs(q[:, 0] - O[0]); y = O[1] - q[:, 1]; v = -x * math.cos(a) + y * math.sin(a)      # высота над внутренним краем челюсти
    return np.minimum(v - 30, np.hypot(x, y) - SA.HR - 12)


def half(full, pile, ang=SA.OPEN, prey=True):
    im = Image.new("RGBA", (HW * K, H * K), (0, 0, 0, 255)); x, y, q = C0[0] * K, C0[1] * K, RC * K; ImageDraw.Draw(im).ellipse((x - q, y - q, x + q, y + q), outline=(255, 255, 255), width=int(4.6 * K))
    if full: beads(im, *pile, K)
    SA.draw(im, K, O, ang, (0, -1), full); a = np.asarray(im.resize((HW, H), Image.LANCZOS).convert("RGB"), np.float32).copy()
    if prey and not full: splat(a, np.array([C0[0]]), np.array([470.0]), np.array([46.0]), hue_rgb([.055]))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 6800; name = sys.argv[2] if len(sys.argv) > 2 else "cover_shark.jpg"; OUT.mkdir(parents=True, exist_ok=True); P, r = heap(N, floor); assert len(P) == N; print("шаров нарисовано:", len(P))
    im = Image.new("RGB", (W, H), (255, 255, 255)); im.paste(half(0, None), (0, 0)); im.paste(half(1, (P, r)), (W - HW, 0)); fat(im, C0[0], 32, "1 BALL", 150, (255, 255, 255)); fat(im, W - C0[0], 34, f"{N:,} BALLS", 128, (255, 219, 74)); im.save(OUT / name, quality=92)
    sh = Image.new("RGB", (1200, 1010), (70, 70, 78)); sh.paste(im.resize((1200, 675), Image.LANCZOS), (0, 0)); [sh.paste(half(0, None, a, False).crop((0, 330, HW, H)).resize((400, 314), Image.LANCZOS), (i * 408, 685)) for i, a in enumerate((32, 0))]; sh.paste(im.resize((320, 180), Image.LANCZOS), (830, 690)); sh.paste(im.resize((168, 94), Image.LANCZOS), (830, 885)); sh.save(OUT / "shark_check.jpg", quality=82)
