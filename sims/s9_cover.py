"""Обложка s2d09, №7 «Клубок»: две стороны (слова пользователя 31.12.2026 «2 стороны на обложку»). Слева настоящий первый кадр сцены 1, справа настоящий последний; числа — со счётчика сцены. Фон — та же сцена, сильно размыта и приглушена.
python3 s9_cover.py → out/s2d09/s2d09_cover_v1.png (1920×1080), …_v1_1280.jpg, …_v1_small.jpg (как в ленте)"""
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from s9_draft import ANT, OUT, W, Y
from s9_kit import FPS
import s9_web

CW, CH = 1920, 1080; X0 = 800; V = sys.argv[1] if len(sys.argv) > 1 else "v1"


def field(S, t):
    """Рисунок сцены без надписей, вокруг большое чёрное поле."""
    f = np.zeros((1080, 1920, 3), np.float32); S.draw(f, int(t * FPS), t); return np.pad(f, ((500, 500), (500, 500), (0, 0)))


def side(F, box, w, h, cx, cy, back):
    """Кусок поля box по высоте, середина рисунка в точке cx, cy (доли места w×h); позади — он же, больше и размытый."""
    k = h / box; x0, y0 = 1330 + 500 - cx * w / k, 540 + 500 - cy * box; g = lambda z: cv2.warpAffine(F, np.float32([[k * z, 0, cx * w - (1330 + 500) * k * z], [0, k * z, cy * h - (540 + 500) * k * z]]), (w, h), flags=cv2.INTER_CUBIC if z == 1 else cv2.INTER_LINEAR); a = np.clip(g(1), 0, 255); b = cv2.GaussianBlur(np.clip(g(1.75), 0, 255), (0, 0), 26); return np.maximum(a, 0) + b * back * (1 - np.clip(a.max(2, keepdims=True) / 90, 0, 1))


S = s9_web.Scene(); n0 = int(S.z["cnt"][0]); assert int(S.z["cnt"][-1]) == 0
L = side(field(S, .12), 1000, X0, CH, .5, .565, .20); R = side(field(S, S.T + 2.45), 1096, CW - X0, CH, .5, .565, .16)
im = Image.fromarray(np.hstack([L, R]).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.rectangle([X0 - 7, 0, X0 + 7, CH], fill=(245, 245, 245))
for x, t, z, c in ((X0 / 2, f"{n0:,} TANGLES", 118, W), ((X0 + CW) / 2, "0 TANGLES", 150, Y)): d.text((x, 92), t, font=ImageFont.truetype(ANT, z), fill=c, anchor="mm", stroke_width=11, stroke_fill=(0, 0, 0))
im.save(OUT / f"s2d09_cover_{V}.png"); s = im.resize((1280, 720), Image.LANCZOS); s.save(OUT / f"s2d09_cover_{V}_1280.jpg", quality=95, subsampling=0); q = Image.new("RGB", (1200, 470), (15, 15, 15)); q.paste(im.resize((800, 450), Image.LANCZOS), (10, 10)); q.paste(im.resize((336, 189), Image.LANCZOS), (836, 10)); q.paste(im.resize((168, 94), Image.LANCZOS), (836, 220)); q.save(OUT / f"s2d09_cover_{V}_small.jpg", quality=80); print(n0, im.size)
