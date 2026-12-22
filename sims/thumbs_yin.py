"""Вторая обложка s2d02 для A/B-теста YouTube — на другой механике (№14 «Огонь против воды»), чтобы сравнивать разные картинки, а не мелочи.
Слева огненный моти против водяного «1 VS 1», справа тот же бой к концу: инь-ян ровно из 3 000 шаров, как в ролике. «WHO WINS?»
Запуск: python3 thumbs_yin.py  →  out/s2d02/thumb_yin.jpg и проверка в мелком размере thumb_yin_check.jpg"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import s2d02_fire as F
import trap_art as TA
from mochi_style import W, H, CX, CY
from thumbs_trap import C0, HW, OUT, RC, backdrop, fat, heap, mochi

FIRE, WATER = (255, 122, 40), (70, 160, 255); mul = lambda c, k: tuple(int(min(255, v * k)) for v in c)


def duo(a):
    """Он — огонёк, она — капелька: стоят нос к носу, между ними искры и облачко пара."""
    for sg, tint in ((-1, (1.0, .70, .42)), (1, (.52, .82, 1.06))):
        x, y, r = C0[0] + sg * 142, C0[1] + 60, 112; L = np.zeros_like(a); M = np.zeros((H, HW), np.float32); yy, xx = np.mgrid[0:H, 0:HW]; M = np.clip(r * 1.06 - np.hypot(xx - x, yy - y), 0, 1); L[:] = a; mochi(L, x, y, r, (-sg, .1)); q = np.clip(L * np.array(tint, np.float32), 0, 255); a[:] = a * (1 - M[..., None]) + q * M[..., None]
        h = Image.new("RGBA", (HW * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(h); F.hat(d, x * 2, (y - r - 2) * 2, 7.4 if sg < 0 else 6.4, sg < 0, 10); h = h.resize((HW, H), Image.LANCZOS); g = h.filter(ImageFilter.GaussianBlur(26)); TA.over(a, TA._rgba(g), 0, 0); TA.over(a, TA._rgba(h), 0, 0)
    rg = np.random.default_rng(3); L = Image.new("RGBA", (HW, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(60):
        f = i % 2; t = rg.uniform(-1.2, 1.2) + (math.pi if f else 0); q = rg.uniform(190, 420); x, y, r = C0[0] + q * math.cos(t), C0[1] + q * math.sin(t) * .95, rg.uniform(3, 9); d.ellipse((x - r, y - r, x + r, y + r), fill=(*(FIRE if f else WATER), int(rg.uniform(120, 255)))); d.ellipse((x - r * .5, y - r * .6, x, y - r * .1), fill=(255, 255, 255, 220))
    TA.over(a, TA._rgba(L), 0, 0)


def cover(count=3000):
    K = 3; half = []; rg = np.random.default_rng(8)
    for full in (0, 1):
        im = Image.new("RGBA", (HW * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x, y, q = C0[0] * K, C0[1] * K, RC * K; d.ellipse((x - q, y - q, x + q, y + q), fill=(0, 0, 0, 255), outline=(255, 255, 255), width=int(4.6 * K))
        a = backdrop(*((5, (255, 130, 90), (255, 110, 80)) if not full else (9, (110, 170, 255), (110, 140, 255))))
        if full:
            P, r = heap(count, lambda p: np.full(len(p), 9.0)); fire = F.yin((P - np.array(C0)) * (423.0 / RC) + np.array([CX, CY]), 0.0); print("шаров:", len(P), "огонь", int(fire.sum()), "вода", int((~fire).sum()))
            for (px, py), f in zip(P * K, fire):
                c = F.Sim.PAL[int(rg.integers(0, 3)) + (0 if f else 3)]; e = r * K; d.ellipse((px - e, py - e, px + e, py + e), fill=mul(c, .50)); e *= .90; d.ellipse((px - e, py - e, px + e, py + e), fill=c); d.ellipse((px - e * .66, py - e * .72, px + e * .22, py + e * .10), fill=mul(c, 1.28)); d.ellipse((px - e * .46, py - e * .56, px - e * .04, py - e * .18), fill=(255, 255, 255))
        TA.over(a, TA._rgba(im.resize((HW, H), Image.LANCZOS)), 0, 0)
        if not full: duo(a)
        half.append(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    im = Image.new("RGB", (W, H), (255, 255, 255)); im.paste(half[0], (0, 0)); im.paste(half[1], (W - HW, 0)); fat(im, C0[0], 32, "1 VS 1", 150, (255, 255, 255)); fat(im, W - C0[0], 32, "WHO WINS?", 150, (255, 219, 74)); return im


if __name__ == "__main__":
    im = cover(); im.save(OUT / "thumb_yin.jpg", quality=92); sh = Image.new("RGB", (900, 420), (15, 15, 15)); sh.paste(im.resize((640, 360), Image.LANCZOS), (10, 30)); sh.paste(im.resize((168, 94), Image.LANCZOS), (690, 30)); sh.paste(im.resize((120, 68), Image.LANCZOS), (690, 160)); sh.save(OUT / "thumb_yin_check.jpg", quality=85); print("готово")
