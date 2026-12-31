"""s2d09: седьмой черновик обложки — готовая сцена «Клубок»: слева настоящий первый кадр, справа настоящий последний.   python3 s9_draft7.py → out/s2d09/plan_7.jpg"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from s9_draft import ANT, W, Y, OUT
from s9_kit import FPS
import s9_web
S = s9_web.Scene(); K = 2; CW, CH = 640, 360; X0 = 256


def grab(t, side, cx, cy, w): f = np.zeros((1080, 1920, 3), np.float32); S.draw(f, int(t * FPS), t); y0 = int(540 - side * cy); x0 = int(1330 - side * cx); return Image.fromarray(np.pad(f, ((400, 400), (400, 400), (0, 0))).clip(0, 255).astype(np.uint8)[y0 + 400:y0 + 400 + side, x0 + 400:x0 + 400 + int(side * w)])


im = Image.new("RGB", (CW * K, CH * K)); d = ImageDraw.Draw(im); h = CH * K
a = grab(.12, 1020, X0 / CH / 2, .56, X0 / CH).resize((X0 * K, h), Image.LANCZOS); b = grab(S.T + 2.45, 1130, (CW - X0) / CH / 2, .555, (CW - X0) / CH).resize(((CW - X0) * K, h), Image.LANCZOS); im.paste(a, (0, 0)); im.paste(b, (X0 * K, 0)); d.rectangle([X0 * K - 4, 0, X0 * K + 4, h], fill=W)
for x, t, z, c in ((X0 / 2, f"{int(S.z['cnt'][0]):,} TANGLES", 37, W), ((X0 + CW) / 2, "0 TANGLES", 50, Y)): d.text((x * K, 30 * K), t, font=ImageFont.truetype(ANT, z * K), fill=c, anchor="mm", stroke_width=4 * K, stroke_fill=(0, 0, 0))
im.save(OUT / "plan_7.jpg", quality=85); print(im.size)
