"""Обложка s2d09, №7 «Клубок»: две стороны (слова пользователя 31.12.2026 «2 стороны на обложку»). Слева настоящий первый кадр сцены 1, справа настоящий последний; числа — со счётчика сцены.
Шары и нитки стоят там же, где в кадре, но нарисованы толще: в ленте обложка шириной с палец, и тонкие линии рядом с чужими обложками теряются. Фон — та же сцена, сильно размыта и приглушена.
python3 s9_cover.py v2 → out/s2d09/s2d09_cover_v2.png (1920×1080), …_v2_1280.jpg, …_v2_small.jpg (как в ленте)"""
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from s9_draft import ANT, OUT, W, Y
from s9_kit import FPS, hues, segs, splat
from s9_web import K, Scene

CW, CH = 1920, 1080; X0 = 800; V = sys.argv[1] if len(sys.argv) > 1 else "v2"; S = Scene(); n0 = int(S.z["cnt"][0]); assert int(S.z["cnt"][-1]) == 0


def draw(t, w, size, cy, line, ball):
    """Состояние сцены в секунду t: фигура шириной size по середине стороны шириной w, центр на высоте cy. line, ball — толщина нитки и радиус шара."""
    X = S.z["X"][min(int(t * FPS), len(S.z["X"]) - 1)].astype(float); a, b = S.E.T; lo, hi = X.min(0), X.max(0); k = size / (hi[0] - lo[0]); X = (X - (lo + hi) / 2) * k + (w / 2, cy); u = t - S.T - .95; q = np.exp(-((S.r - (u % 1.15) * 11) / 1.1) ** 2) if u > 0 else np.zeros(len(X)); fl = .55 * max(0.0, u) ** 1.3; c = (q[a] + q[b]) / 2
    CB, CL = hues(.92 - .92 * S.r / K + fl), hues(.92 - .92 * (S.r[a] + S.r[b]) / 2 / K + fl); f = np.zeros((CH, CW, 3), np.float32); segs(f, np.hstack([X[a], X[b]]), line + .6 * line * c, CL + (255 - CL) * (.7 * c)[:, None], 1.0); splat(f, X[:, 0], X[:, 1], ball * (1 + .25 * q), (CB + (255 - CB) * (.6 * q)[:, None]).astype(np.float32)); f = np.clip(f[:, :w], 0, 255)
    g = cv2.GaussianBlur(cv2.warpAffine(f, np.float32([[1.7, 0, -.35 * w], [0, 1.7, -.7 * cy]]), (w, CH)), (0, 0), 28); return f + g * .20 * (1 - np.clip(f.max(2, keepdims=True) / 90, 0, 1))


def fit(t, room):
    """Самый крупный кегль, при котором надпись занимает не больше room точек."""
    z = 60
    while ImageFont.truetype(ANT, z + 1).getlength(t) + 22 <= room: z += 1
    return z


L = draw(.12, X0, 728, 636, 4.8, 15.0); R = draw(S.T + 2.45, CW - X0, 940, 636, 7.4, 16.5); im = Image.fromarray(np.hstack([L, R]).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.rectangle([X0 - 7, 0, X0 + 7, CH], fill=(245, 245, 245)); a, b = f"{n0:,} TANGLES", "0 TANGLES"; za, zb = min(132, fit(a, X0 - 44)), 172
for x, t, z, c in ((X0 / 2 - 2, a, za, W), ((X0 + CW) / 2 + 3, b, zb, Y)): d.text((x, 94), t, font=ImageFont.truetype(ANT, z), fill=c, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
im.save(OUT / f"s2d09_cover_{V}.png"); s = im.resize((1280, 720), Image.LANCZOS); s.save(OUT / f"s2d09_cover_{V}_1280.jpg", quality=95, subsampling=0); q = Image.new("RGB", (1200, 470), (15, 15, 15)); q.paste(im.resize((800, 450), Image.LANCZOS), (10, 10)); q.paste(im.resize((336, 189), Image.LANCZOS), (836, 10)); q.paste(im.resize((168, 94), Image.LANCZOS), (836, 220)); q.save(OUT / f"s2d09_cover_{V}_small.jpg", quality=80); print(n0, im.size, "кегль", za, zb)
