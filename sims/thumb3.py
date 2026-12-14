"""Обложка v3: один круг с катаной в момент переполнения + подсвеченные цифры."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB").resize((1280, 720), Image.LANCZOS)
W, H = im.size
# старую подпись убираем, круг сдвигаем вправо, слева мягкая тень под цифры
d0 = ImageDraw.Draw(im); d0.rectangle((0, 80, 330, 560), fill=(0, 0, 0))
can = Image.new("RGB", (W, H), (0, 0, 0)); can.paste(im, (130, 0)); im = can
a = np.asarray(im).astype(float); x = np.arange(W)[None, :, None]
k = np.clip((x - 440) / 200.0, 0, 1) ** 1.3
im = Image.fromarray(np.clip(a * k, 0, 255).astype(np.uint8))
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
def glow_text(im, xy, txt, size, col, glow, rad=10, gain=1.0):
    f = ImageFont.truetype(FB, size); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text(xy, txt, font=f, fill=glow + (int(200 * gain),), stroke_width=4, stroke_fill=glow + (int(200 * gain),))
    lay = lay.filter(ImageFilter.GaussianBlur(rad)); im.paste(lay, (0, 0), lay)
    d2 = ImageDraw.Draw(im); d2.text(xy, txt, font=f, fill=col, stroke_width=3, stroke_fill=(10, 10, 14))
    return f
glow_text(im, (40, 150), "1 BALL", 70, (255, 255, 255), (255, 255, 255), 8, 0.35)
glow_text(im, (40, 250), "8,364", 150, (255, 236, 90), (255, 200, 40), 16, 0.6)
glow_text(im, (46, 420), "BALLS", 92, (255, 255, 255), (255, 80, 200), 12, 0.45)
im.save(out, quality=92)
